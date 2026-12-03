from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

from card_embeddings.canonical import canonical_json_bytes
from card_embeddings.engine import load_engine_export, render_engine_inventory
from card_embeddings.release import build_release_cache

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "fixtures" / "engine_export" / "engine_export.json"
DIM = 8


def _run(args, *, env_extra=None):
    env = os.environ.copy()
    for key in ("VOYAGE_API_KEY", "OPENROUTER_API_KEY", "HF_TOKEN"):
        env.pop(key, None)
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, "-m", "card_embeddings", *args],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


def _fixture_cache(tmp_path: Path):
    export = load_engine_export(EXPORT)
    inventory = render_engine_inventory(export)
    rows = []
    for item in inventory:
        digest = hashlib.sha256(item["document"].encode()).digest()
        values = np.frombuffer(digest, dtype=np.uint8).astype(np.float64) + 1
        vector = np.resize(values, DIM)
        vector /= np.linalg.norm(vector)
        rows.append(vector)
    out = tmp_path / "cache"
    build_release_cache(
        inventory=inventory,
        vectors=np.stack(rows),
        out_dir=out,
        encoder_manifest={"backend": "fixture", "config_hash": "f" * 64, "test_only": True},
        engine_export=export,
        recipe="structured_v1",
        namespace="fixture_release",
        test_only=True,
    )
    return out


def _bank(tmp_path: Path, *, split: str = "dev"):
    rows = []
    keys = [(1001, 0), (1002, 0), (1002, 1), (1003, 0), (1004, 0), (1005, 0)]
    for index in range(2):
        anchor, cand_a, cand_b = keys[index * 3 : index * 3 + 3]
        rows.append(
            {
                "schema_version": "1.1",
                "item_id": f"DEV-CLI-{index}",
                "split": split,
                "source_kind": "real_card",
                "facet": "trigger_event",
                "family_id": f"cli-family-{index}",
                "difficulty": "clean",
                "question": "Which candidate matches?",
                "answer_side": "A",
                "rationale": "Fixture-only CLI smoke row.",
                "tags": ["cli_smoke"],
                "used_for_selection": False,
                "anchor": {"key": {"kind": "engine_face", "id": str(anchor[0]), "face_idx": anchor[1], "source_id": "engine"}},
                "candidate_a": {"key": {"kind": "engine_face", "id": str(cand_a[0]), "face_idx": cand_a[1], "source_id": "engine"}},
                "candidate_b": {"key": {"kind": "engine_face", "id": str(cand_b[0]), "face_idx": cand_b[1], "source_id": "engine"}},
            }
        )
    path = tmp_path / f"{split}.jsonl"
    path.write_bytes(b"".join(canonical_json_bytes(row) + b"\n" for row in rows))
    return path


def test_evaluate_cli_scores_a_fixture_cache(tmp_path: Path) -> None:
    cache = _fixture_cache(tmp_path)
    bank = _bank(tmp_path)
    out = tmp_path / "eval"
    result = _run(
        [
            "evaluate",
            "--bank",
            str(bank),
            "--cache",
            str(cache),
            "--out",
            str(out),
            "--split",
            "dev",
            "--fixture-cache",
            "--bootstrap-resamples",
            "20",
            "--required-facets",
            "trigger_event",
        ]
    )
    assert result.returncode == 0, result.stderr
    assert (out / "item_scores.jsonl").is_file()
    summary = json.loads((out / "summary.json").read_text())
    assert summary["clean_item_count"] == 2
    assert summary["macro_clean"] in {0.0, 0.5, 1.0}
    assert summary["dataset_id"]


def test_confirmation_scoring_is_closed_without_a_lock(tmp_path: Path) -> None:
    cache = _fixture_cache(tmp_path)
    bank = _bank(tmp_path, split="confirm")
    result = _run(
        [
            "evaluate",
            "--bank",
            str(bank),
            "--cache",
            str(cache),
            "--out",
            str(tmp_path / "eval"),
            "--split",
            "confirm",
            "--fixture-cache",
        ]
    )
    assert result.returncode == 2
    assert "decision-lock.json" in result.stderr


def test_decision_lock_cli_writes_a_valid_lock(tmp_path: Path) -> None:
    raw = {
        "primary": {"arm_id": "voyage-4-large", "config_hash": "a" * 64, "test_only": False},
        "fallback": {"arm_id": "qwen-0.6b", "config_hash": "b" * 64, "test_only": False},
        "banks": {"dev": "c" * 64, "confirm": "d" * 64},
        "configs": {"primary": "a" * 64, "fallback": "b" * 64},
        "recipe": "structured_v1",
        "width": 512,
        "thresholds": {"confirm_pp": 5.0},
        "baselines": ["random", "tfidf_char"],
        "tie_priority": ["pinned_local", "smaller_width"],
        "serving_parity": {"normalization": "l2", "dtype": "float16"},
        "bootstrap_seed": 20261203,
    }
    source = tmp_path / "lock-input.json"
    source.write_bytes(canonical_json_bytes(raw) + b"\n")
    out = tmp_path / "decision-lock.json"
    result = _run(["decision-lock", "--input", str(source), "--out", str(out)])
    assert result.returncode == 0, result.stderr
    lock = json.loads(out.read_text())
    assert lock["status"] == "locked"
    assert len(lock["lock_hash"]) == 64
