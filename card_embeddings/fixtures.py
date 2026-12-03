"""Checked-in fixture corpus loading and deterministic ``structured_v1`` rendering."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .canonical import load_json, load_jsonl, sha256_bytes, sha256_text
from .errors import ValidationError

FIXTURE_NAMESPACE = "fixture"
TEST_ONLY_PROVENANCE = "test_only"
PRODUCTION_NAMESPACE = "production"
PRODUCTION_PROVENANCE = "production"


@dataclass(frozen=True)
class FaceRecord:
    key: dict[str, Any]
    display_name: str
    face: dict[str, Any]

    @property
    def entity_key(self) -> str:
        return str(self.key["id"])

    @property
    def face_idx(self) -> int:
        return int(self.key["face_idx"])


@dataclass(frozen=True)
class FixtureCorpus:
    source_id: str
    namespace: str
    provenance: str
    faces: tuple[FaceRecord, ...]

    def by_id(self) -> dict[str, FaceRecord]:
        return {face.entity_key: face for face in self.faces}

    def source_fields(self) -> dict[str, dict[str, str]]:
        """Resolve ``(entity_key, field)`` source bytes for answer-key validation."""
        fields: dict[str, dict[str, str]] = {}
        for face in self.faces:
            rules = str(face.face["canonical_rules"])
            fields[face.entity_key] = {
                "rules_text": rules,
                "type_line": str(face.face.get("type_line", "")),
                "mana_cost": str(face.face.get("mana_cost", "")),
            }
        return fields


def face_key_string(key: dict[str, Any]) -> str:
    """Stable test-namespace key. Production uses the numeric engine contract."""
    return f"{key['kind']}:{key['id']}:{int(key['face_idx'])}"


def load_corpus(path: Path | str) -> FixtureCorpus:
    raw = load_json(path)
    if raw.get("namespace") != FIXTURE_NAMESPACE:
        raise ValidationError("fixture corpus must declare namespace='fixture'")
    if raw.get("provenance") != TEST_ONLY_PROVENANCE:
        raise ValidationError("fixture corpus must declare provenance='test_only'")
    source_id = raw.get("source_id")
    if not isinstance(source_id, str) or not source_id:
        raise ValidationError("fixture corpus requires a non-empty source_id")

    faces: list[FaceRecord] = []
    seen: set[tuple[str, str, int]] = set()
    for index, item in enumerate(raw.get("faces", [])):
        if not isinstance(item, dict):
            raise ValidationError(f"corpus face {index} is not an object")
        key = item.get("key")
        face = item.get("face")
        if not isinstance(key, dict) or not isinstance(face, dict):
            raise ValidationError(f"corpus face {index} requires key and face objects")
        if key.get("source_id") != source_id:
            raise ValidationError(
                f"corpus face {index} key source_id must equal corpus source_id"
            )
        if key.get("kind") != "authored_fixture":
            raise ValidationError("Phase 0 fixture keys must be authored_fixture")
        identity = (str(key.get("kind")), str(key.get("id")), int(key.get("face_idx", -1)))
        if identity in seen:
            raise ValidationError(f"duplicate fixture face key: {identity}")
        seen.add(identity)
        for required in ("canonical_rules", "type_line"):
            if required not in face:
                raise ValidationError(f"corpus face {key.get('id')} missing {required}")
        faces.append(
            FaceRecord(
                key=dict(key),
                display_name=str(item.get("display_name", key.get("id"))),
                face=dict(face),
            )
        )
    if not faces:
        raise ValidationError("fixture corpus contains no faces")
    return FixtureCorpus(
        source_id=source_id,
        namespace=str(raw["namespace"]),
        provenance=str(raw["provenance"]),
        faces=tuple(faces),
    )


def render_structured_v1(face: dict[str, Any]) -> str:
    """Render one authored face using the shared ``structured_v1`` renderer."""
    if not str(face.get("canonical_rules", "")).strip():
        raise ValidationError("Phase 0 fixtures must contain rules text")
    from .recipes import render_base_recipe

    return render_base_recipe(face, "structured_v1")


def render_inventory(corpus: FixtureCorpus) -> list[dict[str, Any]]:
    """Return the ordered effective-input inventory used by encoding and scoring."""
    inventory: list[dict[str, Any]] = []
    for row_index, record in enumerate(corpus.faces):
        document = render_structured_v1(record.face)
        effective_bytes = document.encode("utf-8")
        inventory.append(
            {
                "row_index": row_index,
                "face_key": face_key_string(record.key),
                "key": record.key,
                "document": document,
                "document_sha256": sha256_text(document),
                "effective_bytes_sha256": sha256_bytes(effective_bytes),
                "effective_input_bytes": len(effective_bytes),
            }
        )
    if len({row["face_key"] for row in inventory}) != len(inventory):
        raise ValidationError("rendered inventory contains duplicate face keys")
    return inventory


def load_question_bank(path: Path | str) -> list[dict[str, Any]]:
    return load_jsonl(path)
