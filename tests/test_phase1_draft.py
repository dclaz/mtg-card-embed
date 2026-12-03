from __future__ import annotations

import json
from pathlib import Path

from card_embeddings.answer_key import row_sha256, validate_benchmark_rows
from card_embeddings.canonical import load_jsonl, sha256_file
from card_embeddings.sources import load_authored_sources

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "benchmark" / "calibration.draft.jsonl"
DRAFT_MANIFEST = ROOT / "benchmark" / "calibration.draft.manifest.json"
REVIEW_PACK = ROOT / "benchmark" / "review_pack.draft.md"
REVIEW_PACK_1 = ROOT / "benchmark" / "review_pack.1.md"
REVIEWED_PACK = ROOT / "benchmark" / "review_pack.1.reviewed.md"
AMENDMENTS = ROOT / "benchmark" / "review_amendments.json"
SOURCE_MANIFEST = ROOT / "benchmark" / "source_manifest.json"
REVIEW_LOG = ROOT / "benchmark" / "review_log.jsonl"
CALIBRATION = ROOT / "benchmark" / "calibration.jsonl"
FROZEN_MANIFEST = ROOT / "benchmark" / "manifest.json"
AUTHORED_SOURCE = ROOT / "benchmark" / "authored_calibration_source.json"
ALL_ITEMS = [f"CAL-{number:02d}" for number in range(1, 37)]


def _sources(rows):
    manifest = json.loads(SOURCE_MANIFEST.read_text())
    by_kind = {source["kind"]: source for source in manifest["sources"]}
    scryfall = by_kind["scryfall_oracle_cards"]
    assert sha256_file(ROOT / scryfall["path"]) == scryfall["sha256"]
    authored = by_kind["authored_fixture_bank"]
    assert sha256_file(ROOT / authored["path"]) == authored["sha256"]

    # Calibration v2 is entirely authored. The Scryfall pin remains in the
    # manifest for corpus work, but calibration rows must not cite it.
    return load_authored_sources(AUTHORED_SOURCE)


def test_calibration_draft_validates_against_pinned_sources() -> None:
    rows = load_jsonl(BANK)
    report = validate_benchmark_rows(
        rows,
        _sources(rows),
        expected_item_ids=ALL_ITEMS,
    )
    assert report["item_count"] == 36
    assert [item["item_id"] for item in report["items"]] == ALL_ITEMS
    assert sum(row["source_kind"] == "real_card" for row in rows) == 0
    assert sum(row["source_kind"] == "authored_fixture" for row in rows) == 36
    assert all(row["split"] == "calibration" for row in rows)
    assert all(row["difficulty"] == "calibration" for row in rows)
    assert all(row["used_for_selection"] is False for row in rows)

    by_id = {row["item_id"]: row for row in rows}
    cal_21_types = {
        evidence["evidence_type"]
        for role in ("anchor", "candidate_b")
        for evidence in by_id["CAL-21"][role]["evidence"]
    }
    assert "referenced_object" in cal_21_types
    cal_22_types = {
        evidence["evidence_type"]
        for role in ("anchor", "candidate_a", "candidate_b")
        for evidence in by_id["CAL-22"][role]["evidence"]
    }
    assert "linked_face" in cal_22_types


def test_calibration_draft_manifest_is_explicitly_not_frozen() -> None:
    manifest = json.loads(DRAFT_MANIFEST.read_text())
    assert manifest["status"] == "draft_pending_human_review"
    assert manifest["frozen"] is False
    assert "not eligible to open" in manifest["note"]
    assert manifest["item_count"] == 36
    assert manifest["items"] == ALL_ITEMS
    assert manifest["bank_sha256"] == sha256_file(BANK)
    assert manifest["source_manifest_sha256"] == sha256_file(SOURCE_MANIFEST)
    assert manifest["authored_source_sha256"] == sha256_file(AUTHORED_SOURCE)
    assert manifest["review_pack_sha256"] == sha256_file(REVIEW_PACK)
    review_pack = REVIEW_PACK.read_text()
    assert "This is a score-blind review pack" in review_pack
    assert all(f"## {item_id}" in review_pack for item_id in ALL_ITEMS)
    assert "## Supplemental review items" not in review_pack
    assert "**Independent reviewer verdict:** pending" in review_pack

def test_clean_review_pack_1_is_all_36_cases_with_hash_binding() -> None:
    pack = REVIEW_PACK_1.read_text()
    rows = load_jsonl(BANK)
    assert pack.count("### CAL-") == 36
    assert "### DIAG-" not in pack
    assert "Practice examples" not in pack
    assert "## Calibration cases: CAL-01–CAL-36" in pack
    assert "The Clue definition and candidate A allow sacrifice to draw; candidate B's Lore token sacrifices for mana." in pack
    assert "create a colorless artifact token named Lore with \"{1}, Sacrifice this token: Add one mana of any color.\"" in pack
    for row in rows:
        assert f"**Row SHA-256:** `{row_sha256(row)}`" in pack
        assert f"| {row['item_id']} | {row['answer_side']} |" in pack

def test_final_review_log_and_frozen_bank_are_bound_to_current_rows() -> None:
    rows = load_jsonl(CALIBRATION)
    log = load_jsonl(REVIEW_LOG)
    manifest = json.loads(FROZEN_MANIFEST.read_text())
    assert len(rows) == 36
    assert len(log) == 36
    assert manifest["status"] == "approved"
    assert manifest["frozen"] is True
    assert manifest["calibration"]["sha256"] == sha256_file(CALIBRATION)
    assert manifest["review_log"]["sha256"] == sha256_file(REVIEW_LOG)
    assert manifest["approval"]["review_source_sha256"] == sha256_file(REVIEWED_PACK)
    assert manifest["approval"]["amendments_sha256"] == sha256_file(AMENDMENTS)
    amendments = json.loads(AMENDMENTS.read_text())
    assert len(amendments["resolutions"]) == 3
    by_id = {row["item_id"]: row for row in rows}
    assert "token_definition_reviewer_only" in by_id["CAL-21"]["tags"]
    assert "requires_linked_face" in by_id["CAL-22"]["tags"]
    assert "menace_reminder_omitted" in by_id["CAL-33"]["tags"]
    assert "\u2019" not in CALIBRATION.read_text()
    for entry in log:
        row = by_id[entry["item_id"]]
        assert entry["row_sha256"] == row_sha256(row)
        assert entry["verdict"] == "approved"
        assert entry["independent_answer_side"] == row["answer_side"]
        assert entry["tentative"] is False
        assert entry["approval_kind"] == "human_benchmark_review"
        assert entry["amendments_sha256"] == sha256_file(AMENDMENTS)
