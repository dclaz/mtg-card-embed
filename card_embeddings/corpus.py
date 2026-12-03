"""Filtered public corpus construction for exploratory embedding runs."""

from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path
from typing import Any

from .canonical import (
    atomic_write_bytes,
    atomic_write_json,
    canonical_json_bytes,
    dump_jsonl,
    load_jsonl,
    sha256_bytes,
    sha256_file,
)
from .errors import ValidationError

CORPUS_SCHEMA = "card_embeddings.commander_corpus/1.0"


def build_commander_corpus(
    *,
    catalogue_dir: Path | str,
    out_dir: Path | str,
    include_paper_only: bool = False,
) -> dict[str, Any]:
    """Filter commander-legal card faces and deduplicate effective documents.

    The corpus is public and engine-independent.  A face index maps every
    commander-legal card face to one unique document row.
    """
    catalogue = Path(catalogue_dir)
    faces_path = catalogue / "faces.jsonl"
    manifest_path = catalogue / "manifest.json"
    if not faces_path.is_file() or not manifest_path.is_file():
        raise ValidationError(f"catalogue is incomplete: {catalogue}")
    catalogue_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source_faces = load_jsonl(faces_path)

    selected: list[dict[str, Any]] = []
    for row in source_faces:
        if row.get("component_kind") != "card" or row.get("commander_legal") is not True:
            continue
        if include_paper_only and row.get("paper_available") is not True:
            continue
        selected.append(row)
    selected.sort(key=lambda row: (str(row["oracle_id"]), int(row["face_idx"])))
    if not selected:
        raise ValidationError("commander filter selected no card faces")

    documents_by_hash: dict[str, dict[str, Any]] = {}
    unique_documents: list[dict[str, Any]] = []
    face_rows: list[dict[str, Any]] = []
    for row in selected:
        document = str(row["document"])
        raw = document.encode("utf-8")
        digest = sha256_bytes(raw)
        if digest != row["effective_bytes_sha256"]:
            raise ValidationError(f"{row['face_key']}: document hash mismatch")
        if digest not in documents_by_hash:
            documents_by_hash[digest] = {
                "row_index": len(unique_documents),
                "document": document,
                "document_sha256": digest,
                "effective_bytes_sha256": digest,
                "effective_input_bytes": len(raw),
            }
            unique_documents.append(documents_by_hash[digest])
        face_rows.append(
            {
                "face_key": str(row["face_key"]),
                "oracle_id": str(row["oracle_id"]),
                "face_idx": int(row["face_idx"]),
                "card_name": row.get("card_name"),
                "face_name": row.get("face_name"),
                "paper_available": bool(row.get("paper_available")),
                "commander_legal": True,
                "document_sha256": digest,
                "row_index": int(documents_by_hash[digest]["row_index"]),
            }
        )
    if len({row["face_key"] for row in face_rows}) != len(face_rows):
        raise ValidationError("filtered corpus contains duplicate face keys")

    documents_payload = dump_jsonl(unique_documents)
    faces_payload = dump_jsonl(face_rows)
    core = {
        "schema_version": CORPUS_SCHEMA,
        "catalogue_id": catalogue_manifest.get("catalogue_id"),
        "catalogue_faces_sha256": sha256_file(faces_path),
        "filter": {
            "component_kind": "card",
            "commander_legal": True,
            "paper_only": include_paper_only,
        },
        "counts": {
            "faces": len(face_rows),
            "unique_documents": len(unique_documents),
            "duplicate_faces": len(face_rows) - len(unique_documents),
            "paper_faces": sum(1 for row in face_rows if row["paper_available"]),
            "unique_oracle_ids": len({row["oracle_id"] for row in face_rows}),
        },
        "files": {
            "documents.jsonl": {
                "sha256": sha256_bytes(documents_payload),
                "bytes": len(documents_payload),
            },
            "faces_index.jsonl": {
                "sha256": sha256_bytes(faces_payload),
                "bytes": len(faces_payload),
            },
        },
    }
    corpus_id = sha256_bytes(canonical_json_bytes(core))
    manifest = {
        **core,
        "corpus_id": corpus_id,
        "note": "Public commander-legal card corpus; not an engine-keyed RL release inventory.",
    }
    destination = Path(out_dir)
    if destination.exists():
        raise ValidationError(f"refusing to overwrite corpus: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.parent / f".{destination.name}.tmp-{uuid.uuid4().hex}"
    temporary.mkdir(parents=True, exist_ok=False)
    try:
        atomic_write_bytes(temporary / "documents.jsonl", documents_payload)
        atomic_write_bytes(temporary / "faces_index.jsonl", faces_payload)
        atomic_write_json(temporary / "manifest.json", manifest)
        shutil.move(str(temporary), str(destination))
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    return manifest
