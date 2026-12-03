"""Test scoring and the guarded benchmark-scoring entry point."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

import numpy as np

from .canonical import atomic_write_bytes, atomic_write_json, dump_jsonl, load_json
from .cache import open_test_cache
from .errors import ArtifactMismatch, Phase0Unavailable, TestArtifactRejected, ValidationError
from .fixtures import PRODUCTION_NAMESPACE, PRODUCTION_PROVENANCE, TEST_ONLY_PROVENANCE

NEAR_TIE_EPSILON = 1e-6


def _cosine(left: np.ndarray, right: np.ndarray) -> float:
    a = np.asarray(left, dtype=np.float32)
    b = np.asarray(right, dtype=np.float32)
    denominator = np.float32(np.linalg.norm(a) * np.linalg.norm(b))
    if denominator == 0:
        raise ValidationError("cannot score an all-zero vector")
    return float(np.float32(np.dot(a, b) / denominator))


def _score_row(row: dict[str, Any], vectors: np.ndarray) -> dict[str, Any]:
    if row["answer_side"] == "A":
        positive, negative = vectors[1], vectors[2]
    elif row["answer_side"] == "B":
        positive, negative = vectors[2], vectors[1]
    else:
        raise ValidationError(f"{row.get('item_id')}: invalid answer_side")
    anchor = vectors[0]
    cosine_positive = _cosine(anchor, positive)
    cosine_negative = _cosine(anchor, negative)
    gap = float(np.float32(cosine_positive - cosine_negative))
    if abs(gap) <= NEAR_TIE_EPSILON:
        score = 0.5
        tie = True
    else:
        score = 1.0 if gap > 0 else 0.0
        tie = False
    return {
        "item_id": row["item_id"],
        "split": row["split"],
        "facet": row["facet"],
        "answer_side": row["answer_side"],
        "cosine_anchor_positive": cosine_positive,
        "cosine_anchor_negative": cosine_negative,
        "gap": gap,
        "tie": tie,
        "score": score,
        "correct": score == 1.0,
        "half_credit": score == 0.5,
    }


def score_test_bank(
    *,
    rows: Iterable[dict[str, Any]],
    cache_dir: Path | str,
    out_dir: Path | str,
) -> dict[str, Any]:
    """Explicit test-only scoring path for the fixture question bank."""
    rows = list(rows)
    if not rows:
        raise ValidationError("fixture scoring bank is empty")
    for row in rows:
        if row.get("source_kind") != "authored_fixture":
            raise ValidationError("test scoring only accepts authored fixture rows")
        if row.get("split") != "diagnostics":
            raise ValidationError("test scoring only accepts the fixture diagnostics split")

    cache = open_test_cache(cache_dir)
    item_scores: list[dict[str, Any]] = []
    for row in rows:
        keys = [row["anchor"]["key"], row["candidate_a"]["key"], row["candidate_b"]["key"]]
        vectors = cache.lookup_face_keys(keys)
        item_scores.append(_score_row(row, vectors))

    destination = Path(out_dir)
    destination.mkdir(parents=True, exist_ok=False)
    scores_payload = dump_jsonl(item_scores)
    gaps = [item["gap"] for item in item_scores]
    summary = {
        "schema_version": "card_embeddings.fixture_scores/1.0",
        "namespace": "fixture",
        "provenance": "test_only",
        "test_only": True,
        "item_count": len(item_scores),
        "accuracy": sum(item["score"] for item in item_scores) / len(item_scores),
        "near_ties": sum(1 for item in item_scores if item["tie"]),
        "mean_gap": float(np.mean(gaps)),
        "items": [
            {
                "item_id": item["item_id"],
                "score": item["score"],
                "gap": item["gap"],
                "tie": item["tie"],
            }
            for item in item_scores
        ],
    }
    atomic_write_bytes(destination / "scores.jsonl", scores_payload)
    atomic_write_json(destination / "score_summary.json", summary)
    return summary


def _read_cache_manifest(cache_dir: Path | str) -> dict[str, Any]:
    cache_path = Path(cache_dir)
    manifest_path = cache_path / "manifest.json"
    if manifest_path.is_file():
        return load_json(manifest_path)
    committed_root = cache_path / "committed"
    if committed_root.is_dir():
        for shard_dir in sorted(committed_root.iterdir()):
            shard_manifest = shard_dir / "manifest.json"
            if shard_manifest.is_file():
                return load_json(shard_manifest)
    raise ArtifactMismatch(f"{cache_path}: no cache manifest found")


def score_benchmark(
    *,
    bank_path: Path | str,
    cache_dir: Path | str,
    out_dir: Path | str,
    approvals: Any = None,
    decision_lock: Any = None,
) -> dict[str, Any]:
    """Actual benchmark entry point; rejects fixture artefacts before reading rows."""
    manifest = _read_cache_manifest(cache_dir)
    if (
        manifest.get("test_only") is True
        or manifest.get("provenance") == TEST_ONLY_PROVENANCE
        or manifest.get("namespace") != PRODUCTION_NAMESPACE
        or manifest.get("provenance") != PRODUCTION_PROVENANCE
    ):
        raise TestArtifactRejected(
            "benchmark scoring rejected test_only fixture artefacts before scoring"
        )
    # No production bank or cache is assembled in Phase 0. Do not silently invent one.
    raise Phase0Unavailable(
        "benchmark scoring requires frozen benchmark inputs and a production cache (Phase 1+)"
    )
