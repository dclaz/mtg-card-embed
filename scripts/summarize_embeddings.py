"""Verify all published public embedding stores and write a compact summary."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from card_embeddings.canonical import canonical_json_bytes, sha256_file
from card_embeddings.embedding_store import verify_public_embeddings

STORES = [
    ("voyage-4-large", 1024, "artifacts/embeddings/voyage_voyage-4-large_1024d"),
    ("openai/text-embedding-3-small", 1024, "artifacts/embeddings/openrouter_openai_text-embedding-3-small_1024d"),
    ("qwen/qwen3-embedding-8b", 1024, "artifacts/embeddings/openrouter_qwen_qwen3-embedding-8b_1024d"),
    ("google/gemini-embedding-2", 1024, "artifacts/embeddings/openrouter_google_gemini-embedding-2_1024d"),
    ("voyage-4-large", 256, "artifacts/embeddings/voyage_voyage-4-large_256d"),
    ("openai/text-embedding-3-small", 256, "artifacts/embeddings/openrouter_openai_text-embedding-3-small_256d"),
    ("qwen/qwen3-embedding-8b", 256, "artifacts/embeddings/openrouter_qwen_qwen3-embedding-8b_256d"),
    ("google/gemini-embedding-2", 256, "artifacts/embeddings/openrouter_google_gemini-embedding-2_256d"),
]
OUT = ROOT / "benchmark" / "embeddings_summary.json"


def main() -> None:
    stores = []
    total_cost = 0.0
    total_attempts = 0
    corpus_id = None
    for model, width, relative in STORES:
        path = ROOT / relative
        report = verify_public_embeddings(path)
        manifest = json.loads((path / "manifest.json").read_text())
        corpus_id = manifest["corpus"]["corpus_id"]
        parity = report.get("canary_parity") or {}
        ledger = report.get("ledger") or {}
        cost = float(ledger.get("charged_cost_usd") or 0.0)
        total_cost += cost
        total_attempts += int(ledger.get("attempt_count") or 0)
        stores.append(
            {
                "provider": manifest["provider"],
                "model": model,
                "width": width,
                "path": relative,
                "embedding_id": report["embedding_id"],
                "shape": report["shape"],
                "faces": report["faces"],
                "unique_documents": report["unique_documents"],
                "dtype": report["dtype"],
                "manifest_sha256": sha256_file(path / "manifest.json"),
                "face_vectors_sha256": manifest["files"]["face_vectors.npy"]["sha256"],
                "canary_parity_passed": parity.get("passed"),
                "canary_parity_min_cosine": parity.get("min_cosine"),
                "canary_comparison_count": parity.get("comparison_count"),
                "canary_parity_warnings": report.get("warnings", []),
                "selection_eligible": bool(parity.get("passed")) and not report.get("warnings"),
                "charged_tokens": ledger.get("charged_tokens"),
                "charged_cost_usd": cost,
                "attempt_count": ledger.get("attempt_count"),
            }
        )
    summary = {
        "schema_version": "card_embeddings.embeddings_summary/1.0",
        "created_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "corpus_id": corpus_id,
        "widths": sorted({store["width"] for store in stores}),
        "stores": stores,
        "totals": {
            "stores": len(stores),
            "models": len({store["model"] for store in stores}),
            "attempts": total_attempts,
            "charged_cost_usd": total_cost,
            "budget_usd": 20.0,
        },
        "notes": [
            "Voyage used the direct API; OpenRouter models used pinned single-provider routes with fallbacks disabled.",
            "Qwen required pinning to DeepInfra; unpinned runs mixed Nebius, DeepInfra and PrimeIntellect and failed repeatability.",
            "All four models returned true 256D vectors; no fallback width was required.",
            "One early Voyage canary drifted; the rerun was bit-identical. Both reports are retained under artifacts/canaries/.",
            "Bulk canary parity has one outlier each for Voyage 1024D (Pacifism, 0.99715) and OpenAI 1024D (Murder, 0.99966); 256D parity passed for all four.",
            "Stores with any parity warning are marked selection_eligible=false pending a stricter rerun.",
        ],
    }
    OUT.write_bytes(canonical_json_bytes(summary) + b"\n")
    print(json.dumps({"ok": True, "out": str(OUT), **summary}, sort_keys=True))


if __name__ == "__main__":
    main()
