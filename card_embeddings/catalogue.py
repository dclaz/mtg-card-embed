"""Deterministic public Scryfall catalogue for exploratory Phase 1 work.

This is a public, offline corpus.  It is not an RL release inventory and never
assigns engine face indices.  The pinned engine export remains authoritative for
``(card_def_id, face_idx)`` in Phase 5.
"""

from __future__ import annotations

import gzip
import json
import shutil
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from .canonical import (
    atomic_write_bytes,
    atomic_write_json,
    canonical_json_bytes,
    dump_jsonl,
    sha256_bytes,
    sha256_file,
)
from .errors import ValidationError
from .recipes import render_with_limit
from .sources import load_source_manifest

CATALOGUE_SCHEMA = "card_embeddings.public_catalogue/1.0"
FACE_SCHEMA = "card_embeddings.public_catalogue_face/1.0"
CATALOGUE_RECIPE = "structured_v1"
TOKEN_LAYOUTS = {"token", "double_faced_token"}
EMBLEM_LAYOUTS = {"emblem"}
NON_CARD_LAYOUTS = TOKEN_LAYOUTS | EMBLEM_LAYOUTS | {"art_series"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _iter_payload(path: Path) -> Iterator[dict[str, Any]]:
    """Detect gzip/plain and JSON-array/JSONL, then yield card objects."""
    with open(path, "rb") as probe:
        magic = probe.read(2)
    opener = gzip.open if magic == b"\x1f\x8b" else open
    with opener(path, "rt", encoding="utf-8") as handle:  # type: ignore[operator]
        first = handle.read(1)
        while first and first.isspace():
            first = handle.read(1)
        if first == "\ufeff":
            first = handle.read(1)
        if first == "[":
            # Scryfall currently serves JSONL, but do not assume it.  An array
            # payload is parsed as one document with a clear memory trade-off.
            handle.seek(0)
            payload = json.load(handle)
            if not isinstance(payload, list):
                raise ValidationError(f"{path}: JSON array payload is not a list")
            for item in payload:
                if not isinstance(item, dict):
                    raise ValidationError(f"{path}: array item is not a card object")
                yield item
            return
        handle.seek(0)
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValidationError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(item, dict):
                raise ValidationError(f"{path}:{line_number}: card is not an object")
            yield item


def _name_spans(rules: str, names: list[str]) -> list[list[int]]:
    raw = rules.encode("utf-8")
    spans: list[tuple[int, int]] = []
    for name in names:
        if not name:
            continue
        needle = name.encode("utf-8")
        start = 0
        while True:
            found = raw.find(needle, start)
            if found < 0:
                break
            spans.append((found, found + len(needle)))
            start = found + len(needle)
    merged: list[list[int]] = []
    for start, end in sorted(set(spans)):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def _component_kind(layout: str) -> str:
    if layout in TOKEN_LAYOUTS:
        return "token"
    if layout in EMBLEM_LAYOUTS:
        return "emblem"
    if layout == "art_series":
        return "art_series"
    return "card"


def _face_payload(
    *,
    card: dict[str, Any],
    face: dict[str, Any] | None,
    face_idx: int,
    source_id: str,
) -> dict[str, Any]:
    oracle_id = str(card.get("oracle_id", "")).strip()
    if not oracle_id:
        raise ValidationError("Scryfall record has no oracle_id")
    card_name = str(card.get("name", ""))
    face_name = str(face.get("name")) if face and face.get("name") else card_name
    rules = str(
        (face.get("oracle_text") if face is not None else card.get("oracle_text")) or ""
    )
    layout = str(card.get("layout", ""))
    component_kind = _component_kind(layout)
    metadata_fallbacks: list[str] = []
    type_line = str(
        (face.get("type_line") if face is not None else card.get("type_line")) or ""
    )
    if not type_line:
        card_type_line = str(card.get("type_line") or "")
        if card_type_line:
            type_line = card_type_line
            metadata_fallbacks.append("type_line_from_card_record")
        elif component_kind != "card":
            type_line = "Card"
            metadata_fallbacks.append("type_line_placeholder_for_noncard_component")
        else:
            raise ValidationError(f"{oracle_id}/{face_idx}: missing type_line")
    mana_cost = face.get("mana_cost") if face is not None else card.get("mana_cost")
    colour_identity = "".join(card.get("color_identity") or [])
    commander_eligible = (
        ("Legendary" in type_line and "Creature" in type_line)
        or "can be your commander" in str(card.get("oracle_text") or "")
        or "can be your commander" in rules
    )
    card_face: dict[str, Any] = {
        "canonical_rules": rules,
        "type_line": type_line,
        "mana_cost": mana_cost,
        "colour_identity": colour_identity,
        "commander_eligible": commander_eligible,
    }
    for field in ("power", "toughness", "loyalty", "defense"):
        value = face.get(field) if face is not None else card.get(field)
        if value is not None:
            card_face[field] = str(value)
    spans = _name_spans(rules, [face_name, card_name])
    if spans:
        card_face["self_reference_utf8_spans"] = spans

    result = render_with_limit(card_face, CATALOGUE_RECIPE)
    document = result.text
    if not document:
        raise ValidationError(f"{oracle_id}/{face_idx}: rendered document is empty")
    raw = document.encode("utf-8")
    legalities = card.get("legalities") or {}
    games = card.get("games") or []
    return {
        "schema_version": FACE_SCHEMA,
        "source_id": source_id,
        "oracle_id": oracle_id,
        "face_idx": face_idx,
        "face_key": f"oracle:{oracle_id}:{face_idx}",
        "card_name": card_name,
        "face_name": face_name,
        "layout": layout,
        "component_kind": component_kind,
        "metadata_fallbacks": metadata_fallbacks,
        "paper_available": "paper" in games,
        "commander_legal": legalities.get("commander") == "legal",
        "printing": {
            "scryfall_id": card.get("id"),
            "set": card.get("set"),
            "collector_number": card.get("collector_number"),
        },
        "face": card_face,
        "recipe": CATALOGUE_RECIPE,
        "omitted_blocks": list(result.omitted_blocks),
        "fallback_reasons": list(result.fallback_reasons),
        "document": document,
        "document_sha256": sha256_bytes(raw),
        "effective_bytes_sha256": sha256_bytes(raw),
        "effective_input_bytes": len(raw),
    }


def build_public_catalogue(
    *,
    archive_path: Path | str,
    source_id: str,
    source_sha256: str,
    out_dir: Path | str,
    max_bytes: int | None = None,
) -> dict[str, Any]:
    archive = Path(archive_path)
    if not archive.is_file():
        raise ValidationError(f"catalogue source does not exist: {archive}")
    actual_source_hash = sha256_file(archive)
    if actual_source_hash != source_sha256:
        raise ValidationError("catalogue source hash does not match the pinned manifest")

    faces: list[dict[str, Any]] = []
    seen: set[tuple[str, int]] = set()
    excluded = {"non_english": 0, "missing_oracle_id": 0}
    for card in _iter_payload(archive):
        if card.get("lang") not in {None, "en"}:
            excluded["non_english"] += 1
            continue
        if not card.get("oracle_id"):
            excluded["missing_oracle_id"] += 1
            continue
        card_faces = card.get("card_faces")
        if isinstance(card_faces, list) and card_faces:
            records = [
                _face_payload(card=card, face=face, face_idx=index, source_id=source_id)
                for index, face in enumerate(card_faces)
            ]
        else:
            records = [
                _face_payload(card=card, face=None, face_idx=0, source_id=source_id)
            ]
        for record in records:
            identity = (str(record["oracle_id"]), int(record["face_idx"]))
            if identity in seen:
                raise ValidationError(f"duplicate catalogue face key: {identity}")
            seen.add(identity)
            if max_bytes is not None and int(record["effective_input_bytes"]) > max_bytes:
                raise ValidationError(
                    f"{record['face_key']}: document exceeds {max_bytes} bytes"
                )
            faces.append(record)

    faces.sort(key=lambda item: (str(item["oracle_id"]), int(item["face_idx"])))
    payload = dump_jsonl(faces)
    counts = {
        "faces": len(faces),
        "unique_oracle_ids": len({str(item["oracle_id"]) for item in faces}),
        "card_faces": sum(1 for item in faces if item["component_kind"] == "card"),
        "token_faces": sum(1 for item in faces if item["component_kind"] == "token"),
        "emblem_faces": sum(1 for item in faces if item["component_kind"] == "emblem"),
        "art_series_faces": sum(
            1 for item in faces if item["component_kind"] == "art_series"
        ),
        "metadata_fallback_faces": sum(
            1 for item in faces if item.get("metadata_fallbacks")
        ),
        "paper_faces": sum(1 for item in faces if item["paper_available"]),
        "commander_legal_faces": sum(1 for item in faces if item["commander_legal"]),
    }
    core = {
        "schema_version": CATALOGUE_SCHEMA,
        "source_id": source_id,
        "source_sha256": actual_source_hash,
        "recipe": CATALOGUE_RECIPE,
        "counts": counts,
        "excluded": excluded,
        "files": {
            "faces.jsonl": {
                "sha256": sha256_bytes(payload),
                "bytes": len(payload),
            }
        },
    }
    catalogue_id = sha256_bytes(canonical_json_bytes(core))
    manifest = {
        **core,
        "catalogue_id": catalogue_id,
        "created_at_utc": utc_now(),
        "note": (
            "Public exploratory catalogue; not an RL release inventory and not "
            "keyed by engine card_def_id."
        ),
    }
    destination = Path(out_dir)
    if destination.exists():
        raise ValidationError(f"refusing to overwrite catalogue: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.parent / f".{destination.name}.tmp-{uuid.uuid4().hex}"
    temporary.mkdir(parents=True, exist_ok=False)
    try:
        atomic_write_bytes(temporary / "faces.jsonl", payload)
        atomic_write_json(temporary / "manifest.json", manifest)
        shutil.move(str(temporary), str(destination))
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    return manifest


def build_catalogue_from_manifest(
    *,
    source_manifest_path: Path | str,
    out_dir: Path | str,
    repo_root: Path | str,
    max_bytes: int | None = None,
) -> dict[str, Any]:
    manifest = load_source_manifest(source_manifest_path)
    source = next(
        (
            item
            for item in manifest["sources"]
            if item.get("kind") == "scryfall_oracle_cards"
        ),
        None,
    )
    if source is None:
        raise ValidationError("source manifest has no scryfall_oracle_cards source")
    archive = Path(source["path"])
    if not archive.is_absolute():
        archive = Path(repo_root) / archive
    return build_public_catalogue(
        archive_path=archive,
        source_id=str(source["source_id"]),
        source_sha256=str(source["sha256"]),
        out_dir=out_dir,
        max_bytes=max_bytes,
    )
