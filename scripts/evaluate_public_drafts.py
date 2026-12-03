"""Provisional dev-draft evaluation across published public embedding stores."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from card_embeddings.canonical import canonical_json_bytes, dump_jsonl, load_jsonl, sha256_file
from card_embeddings.evaluation import paired_compare, score_rows, summarize_scores

BANK = ROOT / "benchmark" / "dev.draft.jsonl"
OUT = ROOT / "benchmark" / "provisional_dev_scores.json"
ITEMS_OUT = ROOT / "benchmark" / "provisional_dev_item_scores.jsonl"
FACETS = (
    "trigger_event",
    "affected_player_set",
    "zone",
    "target_eligibility",
    "operation",
    "duration",
)
STORES = [
    ("voyage-4-large", 1024, ROOT / "artifacts/embeddings/voyage_voyage-4-large_1024d"),
    ("openai/text-embedding-3-small", 1024, ROOT / "artifacts/embeddings/openrouter_openai_text-embedding-3-small_1024d"),
    ("qwen/qwen3-embedding-8b", 1024, ROOT / "artifacts/embeddings/openrouter_qwen_qwen3-embedding-8b_1024d"),
    ("google/gemini-embedding-2", 1024, ROOT / "artifacts/embeddings/openrouter_google_gemini-embedding-2_1024d"),
    ("voyage-4-large", 256, ROOT / "artifacts/embeddings/voyage_voyage-4-large_256d"),
    ("openai/text-embedding-3-small", 256, ROOT / "artifacts/embeddings/openrouter_openai_text-embedding-3-small_256d"),
    ("qwen/qwen3-embedding-8b", 256, ROOT / "artifacts/embeddings/openrouter_qwen_qwen3-embedding-8b_256d"),
    ("google/gemini-embedding-2", 256, ROOT / "artifacts/embeddings/openrouter_google_gemini-embedding-2_256d"),
]


class PublicStoreLookup:
    def __init__(self, path: Path) -> None:
        self.vectors = np.load(path / "face_vectors.npy", mmap_mode="r", allow_pickle=False)
        self.rows: dict[tuple[str, str, int], int] = {}
        for row in map(json.loads, open(path / "faces_index.jsonl", encoding="utf-8")):
            face_key = str(row["face_key"])
            _, oracle_id, face_idx = face_key.split(":", 2)
            self.rows[("oracle_face", oracle_id, int(face_idx))] = int(row["row_index"])

    def lookup_pairs(self, pairs):
        missing = [pair for pair in pairs if pair not in self.rows]
        if missing:
            raise KeyError(missing[:5])
        return np.stack([self.vectors[self.rows[pair]] for pair in pairs])


def main() -> None:
    rows = load_jsonl(BANK)
    results = []
    all_items = []
    score_maps: dict[tuple[str, int], dict[str, Any]] = {}
    for model, width, store_path in STORES:
        lookup = PublicStoreLookup(store_path)
        scores = score_rows(rows, lookup)
        summary = summarize_scores(
            scores,
            required_facets=FACETS,
            bootstrap_seed=20261203,
            bootstrap_resamples=10_000,
        )
        score_maps[(model, width)] = {item.item_id: item for item in scores}
        results.append(
            {
                "model": model,
                "width": width,
                "store": str(store_path.relative_to(ROOT)),
                "macro_clean": summary["macro_clean"],
                "accuracy_clean": summary["accuracy_clean"],
                "wins": summary["wins"],
                "ties": summary["ties"],
                "losses": summary["losses"],
                "bootstrap_low": summary["bootstrap"]["low"],
                "bootstrap_high": summary["bootstrap"]["high"],
                "facet_means": summary["facet_means"],
            }
        )
        for item in scores:
            row = item.to_dict()
            row.update({"model": model, "width": width})
            all_items.append(row)
    results.sort(key=lambda item: (-item["macro_clean"], item["width"]))
    width_pairs = {}
    for model in sorted({item["model"] for item in results}):
        a = list(score_maps[(model, 256)].values())
        b = list(score_maps[(model, 1024)].values())
        width_pairs[model] = paired_compare(
            a, b, required_facets=FACETS, bootstrap_seed=20261203, bootstrap_resamples=10_000
        )
    report = {
        "schema_version": "card_embeddings.provisional_dev/1.0",
        "status": "provisional",
        "bank": str(BANK.relative_to(ROOT)),
        "bank_sha256": sha256_file(BANK),
        "bank_status": "draft_pending_human_review",
        "not_a_decision": True,
        "note": (
            "Provisional only. The dev bank is machine-mined and unreviewed. "
            "These scores must not be used for a decision lock or release selection."
        ),
        "bootstrap_seed": 20261203,
        "bootstrap_resamples": 10_000,
        "results": results,
        "width_comparisons": width_pairs,
    }
    OUT.write_bytes(canonical_json_bytes(report) + b"\n")
    ITEMS_OUT.write_bytes(dump_jsonl(all_items))
    print(json.dumps({"ok": True, "out": str(OUT), "results": results}, sort_keys=True))


if __name__ == "__main__":
    main()
