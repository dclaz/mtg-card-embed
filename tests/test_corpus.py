from __future__ import annotations

import json
from pathlib import Path

import pytest

from card_embeddings.canonical import canonical_json_bytes, load_jsonl, sha256_bytes
from card_embeddings.corpus import build_commander_corpus
from card_embeddings.errors import ValidationError


def _face(*, key, oracle, idx, doc, legal=True, kind="card", paper=True):
    return {
        "schema_version": "card_embeddings.public_catalogue_face/1.0",
        "source_id": "test",
        "oracle_id": oracle,
        "face_idx": idx,
        "face_key": key,
        "card_name": key,
        "face_name": key,
        "layout": "normal",
        "component_kind": kind,
        "paper_available": paper,
        "commander_legal": legal,
        "printing": {},
        "face": {},
        "recipe": "structured_v1",
        "omitted_blocks": [],
        "fallback_reasons": [],
        "document": doc,
        "document_sha256": sha256_bytes(doc.encode()),
        "effective_bytes_sha256": sha256_bytes(doc.encode()),
        "effective_input_bytes": len(doc.encode()),
    }


def _write_catalogue(path: Path, faces):
    path.mkdir()
    (path / "faces.jsonl").write_bytes(
        b"".join(canonical_json_bytes(row) + b"\n" for row in faces)
    )
    (path / "manifest.json").write_bytes(
        canonical_json_bytes({"catalogue_id": "cat-1"}) + b"\n"
    )


def test_corpus_filters_and_deduplicates_commander_cards(tmp_path: Path) -> None:
    catalogue = tmp_path / "catalogue"
    faces = [
        _face(key="a:0", oracle="a", idx=0, doc="DOC A"),
        _face(key="b:0", oracle="b", idx=0, doc="DOC A"),
        _face(key="c:0", oracle="c", idx=0, doc="DOC C"),
        _face(key="d:0", oracle="d", idx=0, doc="DOC D", legal=False),
        _face(key="e:0", oracle="e", idx=0, doc="DOC E", kind="token"),
        _face(key="f:0", oracle="f", idx=0, doc="DOC F", paper=False),
    ]
    _write_catalogue(catalogue, faces)
    out = tmp_path / "corpus"
    manifest = build_commander_corpus(catalogue_dir=catalogue, out_dir=out)
    docs = load_jsonl(out / "documents.jsonl")
    index = load_jsonl(out / "faces_index.jsonl")
    assert manifest["counts"] == {
        "faces": 4,
        "unique_documents": 3,
        "duplicate_faces": 1,
        "paper_faces": 3,
        "unique_oracle_ids": 4,
    }
    assert len(docs) == 3
    assert [row["face_key"] for row in index] == ["a:0", "b:0", "c:0", "f:0"]
    assert index[0]["row_index"] == index[1]["row_index"]


def test_corpus_paper_only_is_explicit(tmp_path: Path) -> None:
    catalogue = tmp_path / "catalogue"
    _write_catalogue(
        catalogue,
        [
            _face(key="a:0", oracle="a", idx=0, doc="DOC A"),
            _face(key="f:0", oracle="f", idx=0, doc="DOC F", paper=False),
        ],
    )
    out = tmp_path / "corpus"
    manifest = build_commander_corpus(
        catalogue_dir=catalogue, out_dir=out, include_paper_only=True
    )
    assert manifest["counts"]["faces"] == 1
    assert manifest["filter"]["paper_only"] is True


def test_corpus_refuses_overwrite(tmp_path: Path) -> None:
    catalogue = tmp_path / "catalogue"
    _write_catalogue(catalogue, [_face(key="a:0", oracle="a", idx=0, doc="DOC A")])
    out = tmp_path / "corpus"
    build_commander_corpus(catalogue_dir=catalogue, out_dir=out)
    with pytest.raises(ValidationError, match="refusing to overwrite"):
        build_commander_corpus(catalogue_dir=catalogue, out_dir=out)
