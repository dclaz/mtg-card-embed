from __future__ import annotations

import gzip
import json
from pathlib import Path

import pytest

from card_embeddings.catalogue import build_public_catalogue
from card_embeddings.canonical import canonical_json_bytes, load_jsonl, sha256_file
from card_embeddings.errors import ValidationError

ROOT = Path(__file__).resolve().parents[1]


def _cards():
    return [
        {
            "object": "card",
            "oracle_id": "oracle-normal",
            "id": "print-normal",
            "name": "Test Elf",
            "lang": "en",
            "layout": "normal",
            "mana_cost": "{1}{G}",
            "type_line": "Creature — Elf",
            "oracle_text": "When Test Elf enters, draw a card.",
            "power": "1",
            "toughness": "1",
            "color_identity": ["G"],
            "games": ["paper", "mtgo"],
            "legalities": {"commander": "legal"},
            "set": "tst",
            "collector_number": "1",
        },
        {
            "object": "card",
            "oracle_id": "oracle-dfc",
            "id": "print-dfc",
            "name": "Front // Back",
            "lang": "en",
            "layout": "transform",
            "color_identity": ["G"],
            "games": ["paper"],
            "legalities": {"commander": "legal"},
            "set": "tst",
            "collector_number": "2",
            "card_faces": [
                {
                    "name": "Front",
                    "mana_cost": "",
                    "type_line": "Land",
                    "oracle_text": "{T}: Add {G}.",
                },
                {
                    "name": "Back",
                    "mana_cost": "{1}{G}",
                    "type_line": "Creature — Plant",
                    "oracle_text": "Whenever you attack, create a Food token.",
                    "power": "1",
                    "toughness": "1",
                },
            ],
        },
        {
            "object": "card",
            "oracle_id": "oracle-token",
            "id": "print-token",
            "name": "Treasure",
            "lang": "en",
            "layout": "token",
            "mana_cost": "",
            "type_line": "Artifact — Treasure",
            "oracle_text": "{T}, Sacrifice this token: Add one mana of any color.",
            "color_identity": [],
            "games": ["paper"],
            "legalities": {"commander": "not_legal"},
            "set": "tst",
            "collector_number": "3",
        },
        {
            "object": "card",
            "oracle_id": "oracle-es",
            "id": "print-es",
            "name": "Carta",
            "lang": "es",
            "layout": "normal",
            "mana_cost": "{R}",
            "type_line": "Instant",
            "oracle_text": "Haz 1 punto de daño.",
            "color_identity": ["R"],
            "games": ["paper"],
            "legalities": {"commander": "legal"},
            "set": "tst",
            "collector_number": "4",
        },
    ]


def _write_gzip(path: Path) -> None:
    with gzip.open(path, "wt", encoding="utf-8") as handle:
        for card in _cards():
            handle.write(json.dumps(card, ensure_ascii=False) + "\n")


def test_catalogue_builds_normal_dfc_and_token_faces(tmp_path: Path) -> None:
    archive = tmp_path / "cards.jsonl.gz"
    _write_gzip(archive)
    out = tmp_path / "catalogue"
    manifest = build_public_catalogue(
        archive_path=archive,
        source_id="scryfall_test",
        source_sha256=sha256_file(archive),
        out_dir=out,
    )
    rows = load_jsonl(out / "faces.jsonl")
    assert [row["face_key"] for row in rows] == [
        "oracle:oracle-dfc:0",
        "oracle:oracle-dfc:1",
        "oracle:oracle-normal:0",
        "oracle:oracle-token:0",
    ]
    by_key = {row["face_key"]: row for row in rows}
    assert by_key["oracle:oracle-dfc:0"]["face_idx"] == 0
    assert by_key["oracle:oracle-dfc:1"]["face_idx"] == 1
    assert "Whenever you attack" in by_key["oracle:oracle-dfc:1"]["document"]
    assert by_key["oracle:oracle-token:0"]["component_kind"] == "token"
    assert by_key["oracle:oracle-token:0"]["commander_legal"] is False
    assert by_key["oracle:oracle-normal:0"]["paper_available"] is True
    assert by_key["oracle:oracle-normal:0"]["face"]["colour_identity"] == "G"
    assert manifest["counts"]["faces"] == 4
    assert manifest["counts"]["unique_oracle_ids"] == 3
    assert manifest["counts"]["token_faces"] == 1
    assert manifest["excluded"]["non_english"] == 1
    assert manifest["catalogue_id"] == json.loads((out / "manifest.json").read_text())["catalogue_id"]


def test_catalogue_is_deterministic_and_refuses_overwrite(tmp_path: Path) -> None:
    archive = tmp_path / "cards.jsonl.gz"
    _write_gzip(archive)
    first = build_public_catalogue(
        archive_path=archive,
        source_id="scryfall_test",
        source_sha256=sha256_file(archive),
        out_dir=tmp_path / "first",
    )
    second = build_public_catalogue(
        archive_path=archive,
        source_id="scryfall_test",
        source_sha256=sha256_file(archive),
        out_dir=tmp_path / "second",
    )
    assert first["catalogue_id"] == second["catalogue_id"]
    assert (tmp_path / "first" / "faces.jsonl").read_bytes() == (
        tmp_path / "second" / "faces.jsonl"
    ).read_bytes()
    with pytest.raises(ValidationError, match="refusing to overwrite"):
        build_public_catalogue(
            archive_path=archive,
            source_id="scryfall_test",
            source_sha256=sha256_file(archive),
            out_dir=tmp_path / "first",
        )


def test_catalogue_detects_plain_json_array(tmp_path: Path) -> None:
    archive = tmp_path / "cards.json"
    archive.write_text(json.dumps(_cards()[:1]), encoding="utf-8")
    out = tmp_path / "catalogue"
    manifest = build_public_catalogue(
        archive_path=archive,
        source_id="scryfall_test",
        source_sha256=sha256_file(archive),
        out_dir=out,
    )
    assert manifest["counts"]["faces"] == 1


def test_catalogue_rejects_a_source_hash_mismatch(tmp_path: Path) -> None:
    archive = tmp_path / "cards.jsonl.gz"
    _write_gzip(archive)
    with pytest.raises(ValidationError, match="source hash"):
        build_public_catalogue(
            archive_path=archive,
            source_id="scryfall_test",
            source_sha256="0" * 64,
            out_dir=tmp_path / "catalogue",
        )
