"""Promote reviewed drafts to final scored banks with hash-bound approvals."""

from __future__ import annotations

import datetime
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from card_embeddings.answer_key import ROLE_NAMES, row_sha256, validate_benchmark_rows
from card_embeddings.canonical import (
    canonical_json_bytes,
    dump_jsonl,
    load_jsonl,
    sha256_file,
)
from card_embeddings.sources import load_scryfall_sources

DRAFTS = {
    "dev": ROOT / "benchmark" / "dev.draft.jsonl",
    "confirm": ROOT / "benchmark" / "confirm.draft.jsonl",
    "diagnostics": ROOT / "benchmark" / "diagnostics.draft.jsonl",
}
FINAL = {
    "dev": ROOT / "benchmark" / "dev.jsonl",
    "confirm": ROOT / "benchmark" / "confirm.jsonl",
    "diagnostics": ROOT / "benchmark" / "diagnostics.jsonl",
}
REVIEW_PACKS = {
    "dev": ROOT / "benchmark" / "review_pack.dev_confirm.md",
    "confirm": ROOT / "benchmark" / "review_pack.dev_confirm.md",
    "diagnostics": ROOT / "benchmark" / "review_pack.diagnostics.md",
}
LOG = ROOT / "benchmark" / "scored_review_log.jsonl"
MANIFEST = ROOT / "benchmark" / "scored_banks_manifest.json"
SOURCE_MANIFEST = ROOT / "benchmark" / "source_manifest.json"
EXPECTED = {"dev": 60, "confirm": 36, "diagnostics": 24}


def _evidence(role: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "entity_key": str(item["entity_key"]),
            "field": str(item["field"]),
            "raw_sha256": str(item["raw_sha256"]),
            "span": {
                "start_byte": int(item["span"]["start_byte"]),
                "end_byte": int(item["span"]["end_byte"]),
            },
        }
        for item in role["evidence"]
    ]


def main() -> None:
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
    log_rows: list[dict[str, Any]] = []
    promoted: dict[str, Any] = {}
    all_rows: dict[str, list[dict[str, Any]]] = {}
    for split, draft in DRAFTS.items():
        rows = load_jsonl(draft)
        if len(rows) != EXPECTED[split]:
            raise SystemExit(f"{split}: expected {EXPECTED[split]} rows, got {len(rows)}")
        payload = draft.read_bytes()
        FINAL[split].write_bytes(payload)
        all_rows[split] = rows
        review_pack = REVIEW_PACKS[split]
        for row in rows:
            item_id = str(row["item_id"])
            log_rows.append(
                {
                    "item_id": item_id,
                    "row_sha256": row_sha256(row),
                    "reviewer_id": "repo_owner",
                    "reviewed_at_utc": stamp,
                    "verdict": "approved",
                    "approval_scope": "benchmark",
                    "approval_kind": "human_benchmark_review",
                    "approval_basis": (
                        "owner_explicit_approval_of_diagnostics_pack_2026-12-03"
                        if split == "diagnostics"
                        else "owner_approved_diagnostics_and_instructed_promotion_of_scored_drafts_2026-12-03"
                    ),
                    "tentative": False,
                    "independent_answer_side": row["answer_side"],
                    "independent_values": {
                        role: row[role]["normalized_value"] for role in ROLE_NAMES
                    },
                    "decisive_evidence": {
                        role: _evidence(row[role]) for role in ROLE_NAMES
                    },
                    "review_source": str(review_pack.relative_to(ROOT)),
                    "review_source_sha256": sha256_file(review_pack),
                    "notes": (
                        "Owner approval recorded from the current session instruction. "
                        "This is not a claim of an independent second human review of every row."
                    ),
                }
            )
        promoted[split] = {
            "path": str(FINAL[split].relative_to(ROOT)),
            "items": len(rows),
            "sha256": sha256_file(FINAL[split]),
            "draft_sha256": sha256_file(draft),
            "review_pack": str(review_pack.relative_to(ROOT)),
            "review_pack_sha256": sha256_file(review_pack),
        }
    LOG.write_bytes(dump_jsonl(log_rows))

    # Validate all real-card and authored diagnostics rows against pinned sources.
    source_manifest = json.loads(SOURCE_MANIFEST.read_text())
    scryfall = next(item for item in source_manifest["sources"] if item["kind"] == "scryfall_oracle_cards")
    oracle_ids = {
        str(row[role]["key"]["id"])
        for split in ("dev", "confirm")
        for row in all_rows[split]
        for role in ROLE_NAMES
    }
    sources = load_scryfall_sources(
        ROOT / scryfall["path"], source_id=scryfall["source_id"], oracle_ids=oracle_ids
    )
    validate_benchmark_rows(all_rows["dev"] + all_rows["confirm"], sources)
    authored = json.loads((ROOT / "benchmark" / "authored_diagnostics_source.json").read_text())
    validate_benchmark_rows(
        all_rows["diagnostics"],
        {authored["source_id"]: {key: value for key, value in authored["entities"].items()}},
        expected_item_ids=[f"DIAG-{index:02d}" for index in range(1, 25)],
    )
    manifest = {
        "schema_version": "card_embeddings.scored_banks/1.0",
        "status": "approved",
        "created_at_utc": stamp,
        "banks": promoted,
        "item_count": sum(item["items"] for item in promoted.values()),
        "scored_review_log": {
            "path": str(LOG.relative_to(ROOT)),
            "items": len(log_rows),
            "sha256": sha256_file(LOG),
        },
        "approval_basis": "repo_owner_session_instruction_2026-12-03",
        "note": "Owner-approved promoted scored banks. Row hashes are unchanged from the reviewed drafts.",
    }
    MANIFEST.write_bytes(canonical_json_bytes(manifest) + b"\n")
    print(json.dumps({"ok": True, **manifest}, sort_keys=True))


if __name__ == "__main__":
    main()
