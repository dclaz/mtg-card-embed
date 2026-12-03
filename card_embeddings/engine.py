"""Pinned engine-export validation and deterministic release-face rendering."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from .canonical import canonical_json_bytes, load_json, sha256_bytes
from .errors import ValidationError
from .recipes import render_with_limit

ENGINE_SCHEMA = "engine_card_export/1.0"
ENGINE_NAMESPACE = "engine"
FACE_KINDS = {"card", "token", "emblem", "generated", "reference"}
SUPPORT_LEVELS = {"full", "partial", "unsupported", "ref_only"}
KEY = tuple[int, int]


class EngineExportError(ValidationError):
    """The pinned engine export is missing or violates the release contract."""


@dataclass(frozen=True)
class EngineFace:
    card_def_id: int
    face_idx: int
    kind: str
    required: bool
    support: str
    face: dict[str, Any]
    oracle_id: str | None
    name: str | None

    @property
    def key(self) -> KEY:
        return (self.card_def_id, self.face_idx)


@dataclass(frozen=True)
class EngineExport:
    path: Path
    schema_id: str
    export_hash: str
    rules_cutoff: str
    scope: str
    faces: tuple[EngineFace, ...]
    split_exclusions: dict[str, tuple[int, ...]]
    linked_faces: tuple[tuple[KEY, KEY], ...]
    raw: dict[str, Any]

    @property
    def required_faces(self) -> tuple[EngineFace, ...]:
        return tuple(face for face in self.faces if face.required)


def _require_int(value: Any, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise EngineExportError(f"{label} must be an integer, got {value!r}")
    if value < 0:
        raise EngineExportError(f"{label} must be non-negative")
    return value


def _canonical_export_hash(raw: dict[str, Any]) -> str:
    payload = {key: value for key, value in raw.items() if key != "export_hash"}
    return sha256_bytes(canonical_json_bytes(payload))


def _face_from_record(
    *, card: dict[str, Any], face: dict[str, Any], position: str
) -> EngineFace:
    card_def_id = _require_int(card.get("card_def_id"), f"{position}.card_def_id")
    face_idx = _require_int(face.get("face_idx"), f"{position}.face_idx")
    kind = str(face.get("kind", "card"))
    if kind not in FACE_KINDS:
        raise EngineExportError(f"{position}: unsupported face kind {kind!r}")
    required = face.get("required", True)
    if not isinstance(required, bool):
        raise EngineExportError(f"{position}: required must be a boolean")
    support = str(face.get("support", "full"))
    if support not in SUPPORT_LEVELS:
        raise EngineExportError(f"{position}: unsupported support level {support!r}")
    if required and support in {"unsupported", "ref_only"}:
        raise EngineExportError(
            f"{position}: required face cannot be {support}"
        )
    if required:
        for field in ("canonical_rules", "type_line"):
            if field not in face:
                raise EngineExportError(f"{position}: required face is missing {field}")
    return EngineFace(
        card_def_id=card_def_id,
        face_idx=face_idx,
        kind=kind,
        required=required,
        support=support,
        face=dict(face),
        oracle_id=str(card["oracle_id"]) if card.get("oracle_id") is not None else None,
        name=str(card["name"]) if card.get("name") is not None else None,
    )


def load_engine_export(path: Path | str) -> EngineExport:
    source = Path(path)
    raw = load_json(source)
    if raw.get("schema_version") != ENGINE_SCHEMA:
        raise EngineExportError(f"{source}: unsupported engine export schema")
    schema_id = str(raw.get("schema_id", "")).strip()
    if not schema_id:
        raise EngineExportError(f"{source}: schema_id is required")
    rules_cutoff = str(raw.get("rules_cutoff", "")).strip()
    if not rules_cutoff:
        raise EngineExportError(f"{source}: rules_cutoff is required")
    scope = str(raw.get("scope", "")).strip()
    if not scope:
        raise EngineExportError(f"{source}: scope is required")

    cards = raw.get("cards")
    if not isinstance(cards, list) or not cards:
        raise EngineExportError(f"{source}: cards must be a non-empty list")

    faces: list[EngineFace] = []
    for card_index, card in enumerate(cards):
        if not isinstance(card, dict):
            raise EngineExportError(f"{source}: card {card_index} is not an object")
        card_faces = card.get("faces")
        if not isinstance(card_faces, list) or not card_faces:
            raise EngineExportError(f"{source}: card {card_index} has no faces")
        for face_index, face in enumerate(card_faces):
            if not isinstance(face, dict):
                raise EngineExportError(
                    f"{source}: card {card_index} face {face_index} is not an object"
                )
            faces.append(
                _face_from_record(
                    card=card,
                    face=face,
                    position=f"cards[{card_index}].faces[{face_index}]",
                )
            )

    keys = [face.key for face in faces]
    if len(set(keys)) != len(keys):
        raise EngineExportError(f"{source}: duplicate (card_def_id, face_idx) keys")
    key_set = set(keys)

    linked: list[tuple[KEY, KEY]] = []
    for item in raw.get("linked_faces", []):
        if not isinstance(item, dict):
            raise EngineExportError(f"{source}: linked_faces entry is not an object")
        front = item.get("front")
        back = item.get("back")
        if (
            not isinstance(front, list)
            or len(front) != 2
            or not isinstance(back, list)
            or len(back) != 2
        ):
            raise EngineExportError(f"{source}: linked face pair requires [id, idx] pairs")
        front_key = (
            _require_int(front[0], "linked front card_def_id"),
            _require_int(front[1], "linked front face_idx"),
        )
        back_key = (
            _require_int(back[0], "linked back card_def_id"),
            _require_int(back[1], "linked back face_idx"),
        )
        if front_key not in key_set or back_key not in key_set:
            raise EngineExportError(f"{source}: linked face pair references an unknown key")
        linked.append((front_key, back_key))

    split_exclusions_raw = raw.get("split_exclusions", {})
    if not isinstance(split_exclusions_raw, dict):
        raise EngineExportError(f"{source}: split_exclusions must be an object")
    split_exclusions: dict[str, tuple[int, ...]] = {}
    for name, values in split_exclusions_raw.items():
        if not isinstance(values, list):
            raise EngineExportError(f"{source}: split exclusion {name!r} must be a list")
        split_exclusions[str(name)] = tuple(
            sorted({_require_int(value, f"split exclusion {name}") for value in values})
        )

    computed_hash = _canonical_export_hash(raw)
    declared_hash = raw.get("export_hash")
    if declared_hash is not None and declared_hash != computed_hash:
        raise EngineExportError(
            f"{source}: declared export_hash does not match canonical export content"
        )

    return EngineExport(
        path=source,
        schema_id=schema_id,
        export_hash=computed_hash,
        rules_cutoff=rules_cutoff,
        scope=scope,
        faces=tuple(faces),
        split_exclusions=split_exclusions,
        linked_faces=tuple(linked),
        raw=raw,
    )


def render_engine_inventory(
    export: EngineExport,
    *,
    recipe: str = "structured_v1",
    max_bytes: int | None = None,
) -> list[dict[str, Any]]:
    """Render every required engine face into an explicit inventory."""
    inventory: list[dict[str, Any]] = []
    for row_index, engine_face in enumerate(export.required_faces):
        result = render_with_limit(engine_face.face, recipe, max_bytes=max_bytes)
        document = result.text
        if not document:
            raise EngineExportError(
                f"{engine_face.key}: rendered document is empty for recipe {recipe}"
            )
        raw = document.encode("utf-8")
        inventory.append(
            {
                "row_index": row_index,
                "card_def_id": engine_face.card_def_id,
                "face_idx": engine_face.face_idx,
                "face_key": f"engine:{engine_face.card_def_id}:{engine_face.face_idx}",
                "key": [engine_face.card_def_id, engine_face.face_idx],
                "kind": engine_face.kind,
                "support": engine_face.support,
                "oracle_id": engine_face.oracle_id,
                "name": engine_face.name,
                "recipe": recipe,
                "document": document,
                "document_sha256": sha256_bytes(raw),
                "effective_bytes_sha256": sha256_bytes(raw),
                "effective_input_bytes": len(raw),
                "omitted_blocks": list(result.omitted_blocks),
                "fallback_reasons": list(result.fallback_reasons),
            }
        )
    if not inventory:
        raise EngineExportError("engine export has no required faces")
    return inventory
