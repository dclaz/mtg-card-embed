from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from card_embeddings.canonical import canonical_json_bytes
from card_embeddings.errors import ValidationError
from card_embeddings.evaluation import (
    DEFAULT_BOOTSTRAP_SEED,
    ItemScore,
    build_decision_lock,
    classify_confirmation,
    load_decision_lock,
    paired_compare,
    score_rows,
    sign_flip_check,
    summarize_scores,
    validate_decision_lock,
    write_decision_lock,
    write_evaluation,
)

FACETS = (
    "trigger_event",
    "affected_player_set",
    "zone",
    "target_eligibility",
    "operation",
    "duration",
)
POS = np.array([1.0, 0.0], dtype=np.float32)
NEG = np.array([0.0, 1.0], dtype=np.float32)


def make_rows(*, wrong_items=(), tie_items=()):
    rows = []
    lookup = {}
    for facet_index, facet in enumerate(FACETS):
        for item_index in range(2):
            item_id = f"DEV-{facet}-{item_index}"
            anchor_id = (facet_index * 10 + item_index) * 3
            rows.append(
                {
                    "item_id": item_id,
                    "split": "dev",
                    "source_kind": "real_card",
                    "facet": facet,
                    "family_id": f"family-{facet}-{item_index}",
                    "difficulty": "clean",
                    "answer_side": "A",
                    "anchor": {
                        "key": {"kind": "engine_face", "id": str(anchor_id), "face_idx": 0, "source_id": "engine"}
                    },
                    "candidate_a": {
                        "key": {"kind": "engine_face", "id": str(anchor_id + 1), "face_idx": 0, "source_id": "engine"}
                    },
                    "candidate_b": {
                        "key": {"kind": "engine_face", "id": str(anchor_id + 2), "face_idx": 0, "source_id": "engine"}
                    },
                }
            )
            lookup[(anchor_id, 0)] = np.array([1.0, 0.0], dtype=np.float32)
            wrong = item_id in wrong_items
            tie = item_id in tie_items
            if tie:
                lookup[(anchor_id + 1, 0)] = POS.copy()
                lookup[(anchor_id + 2, 0)] = POS.copy()
            elif wrong:
                lookup[(anchor_id + 1, 0)] = NEG.copy()
                lookup[(anchor_id + 2, 0)] = POS.copy()
            else:
                lookup[(anchor_id + 1, 0)] = POS.copy()
                lookup[(anchor_id + 2, 0)] = NEG.copy()
    return rows, lookup


def test_gap_scoring_and_half_credit() -> None:
    rows, lookup = make_rows(wrong_items={"DEV-zone-0"}, tie_items={"DEV-duration-0"})
    scores = {item.item_id: item for item in score_rows(rows, lookup)}
    assert scores["DEV-trigger_event-0"].score == 1.0
    assert scores["DEV-trigger_event-0"].gap == 1.0
    assert scores["DEV-zone-0"].score == 0.0
    assert scores["DEV-zone-0"].gap == -1.0
    assert scores["DEV-duration-0"].score == 0.5
    assert scores["DEV-duration-0"].tie is True

    unsupported = score_rows(rows, lookup, support={"DEV-trigger_event-0": False})
    assert unsupported[0].supported is False
    assert unsupported[0].score == 0.0
    assert unsupported[0].gap_score == 1.0


def test_macro_and_family_bootstrap_are_deterministic() -> None:
    rows, lookup = make_rows(wrong_items={"DEV-zone-0", "DEV-zone-1"})
    scores = score_rows(rows, lookup)
    summary = summarize_scores(scores, bootstrap_seed=7, bootstrap_resamples=200)
    assert summary["clean_item_count"] == 12
    assert summary["facet_means"]["zone"] == 0.0
    assert summary["macro_clean"] == pytest.approx(5 / 6)
    assert summary["wins"] == 10 and summary["losses"] == 2
    assert summary["bootstrap"]["seed"] == 7
    assert summary["bootstrap"]["resamples"] == 200
    assert summary["bootstrap"]["low"] <= summary["bootstrap"]["high"]

    again = summarize_scores(scores, bootstrap_seed=7, bootstrap_resamples=200)
    assert again["bootstrap"] == summary["bootstrap"]


def test_leave_one_family_out_reports_span() -> None:
    rows, lookup = make_rows()
    summary = summarize_scores(
        score_rows(rows, lookup), bootstrap_resamples=50
    )
    loo = summary["leave_one_family_out"]
    assert len(loo["families"]) == 12
    assert loo["min"] == 1.0 and loo["max"] == 1.0


def test_paired_compare_detects_a_two_family_win() -> None:
    rows, lookup = make_rows()
    primary = score_rows(rows, lookup)
    fallback_rows, fallback_lookup = make_rows(wrong_items={"DEV-zone-0", "DEV-zone-1"})
    fallback = score_rows(rows, fallback_lookup)
    comparison = paired_compare(
        primary,
        fallback,
        bootstrap_seed=11,
        bootstrap_resamples=200,
    )
    assert comparison["delta_macro_clean"] == pytest.approx(1 / 6)
    assert comparison["positive_family_count"] == 2
    decision = classify_confirmation(comparison)
    assert decision["verdict"] == "primary_win"
    assert decision["critical_slice_regressions"] == []


def test_one_family_lead_is_only_a_practical_tie() -> None:
    rows, _ = make_rows()
    _, lookup = make_rows()
    primary = score_rows(rows, lookup)
    _, fallback_lookup = make_rows(wrong_items={"DEV-zone-0"})
    fallback = score_rows(rows, fallback_lookup)
    comparison = paired_compare(primary, fallback, bootstrap_resamples=100)
    assert comparison["positive_family_count"] == 1
    assert classify_confirmation(comparison)["verdict"] == "practical_tie"


def test_critical_slice_regression_blocks_a_larger_overall_lead() -> None:
    rows, _ = make_rows()
    _, primary_lookup = make_rows(wrong_items={"DEV-zone-0", "DEV-zone-1"})
    _, fallback_lookup = make_rows(
        wrong_items={
            "DEV-trigger_event-0",
            "DEV-trigger_event-1",
            "DEV-operation-0",
            "DEV-operation-1",
        }
    )
    primary = score_rows(rows, primary_lookup)
    fallback = score_rows(rows, fallback_lookup)
    comparison = paired_compare(primary, fallback, bootstrap_resamples=100)
    assert comparison["delta_macro_clean"] > 0.05
    assert comparison["positive_family_count"] >= 2
    assert comparison["facet_deltas"]["zone"] == -1.0
    decision = classify_confirmation(comparison)
    assert decision["verdict"] == "primary_loss"
    assert "zone" in decision["critical_slice_regressions"]


def test_sign_flip_check_reports_rank_changes() -> None:
    rows, lookup = make_rows()
    full = score_rows(rows, lookup)
    serving_lookup = dict(lookup)
    anchor_key = (0, 0)
    serving_lookup[(1, 0)] = np.array([-1.0, 0.0], dtype=np.float32)
    serving = score_rows(rows, serving_lookup)
    result = sign_flip_check(full, serving)
    assert result["flip_count"] == 1
    assert result["flipped_items"] == ["DEV-trigger_event-0"]


def test_decision_lock_roundtrip_and_hash_binding(tmp_path: Path) -> None:
    lock = build_decision_lock(
        primary={"arm_id": "voyage-4-large", "config_hash": "a" * 64, "test_only": False},
        fallback={"arm_id": "qwen-0.6b", "config_hash": "b" * 64, "test_only": False},
        banks={"dev": "c" * 64, "confirm": "d" * 64},
        configs={"primary": "a" * 64, "fallback": "b" * 64},
        recipe="structured_v1",
        width=512,
        thresholds={"substitute_pp": 5.0, "confirm_pp": 5.0},
        baselines=["random", "tfidf_word", "tfidf_char"],
        tie_priority=["pinned_local", "smaller_width", "lower_cost", "stable_config"],
        serving_parity={"normalization": "l2", "dtype": "float16"},
        bootstrap_seed=DEFAULT_BOOTSTRAP_SEED,
    )
    path = tmp_path / "decision-lock.json"
    write_decision_lock(path, lock)
    loaded = load_decision_lock(
        path,
        expected_bank_hashes={"dev": "c" * 64},
        expected_config_hashes={"primary": "a" * 64},
    )
    assert loaded["status"] == "locked"
    assert validate_decision_lock(loaded)["lock_hash"] == loaded["lock_hash"]

    with pytest.raises(ValidationError, match="bank hash mismatch"):
        load_decision_lock(path, expected_bank_hashes={"dev": "e" * 64})

    raw = json.loads(path.read_text())
    raw["width"] = 256
    path.write_bytes(canonical_json_bytes(raw) + b"\n")
    with pytest.raises(ValidationError, match="lock hash"):
        load_decision_lock(path)


def test_decision_lock_rejects_test_only_arms() -> None:
    with pytest.raises(ValidationError, match="test_only"):
        build_decision_lock(
            primary={"arm_id": "fixture", "config_hash": "a" * 64, "test_only": True},
            fallback={"arm_id": "fixture2", "config_hash": "b" * 64, "test_only": False},
            banks={"dev": "c" * 64},
            configs={"primary": "a" * 64},
            recipe="structured_v1",
            width=512,
            thresholds={},
            baselines=["random"],
            tie_priority=["local"],
            serving_parity={},
            bootstrap_seed=1,
        )


def test_write_evaluation_separates_scores_and_summary(tmp_path: Path) -> None:
    rows, lookup = make_rows()
    scores = score_rows(rows, lookup)
    summary = summarize_scores(scores, bootstrap_resamples=20)
    bank = tmp_path / "dev.jsonl"
    bank.write_bytes(b"".join(canonical_json_bytes(row) + b"\n" for row in rows))
    out = tmp_path / "eval"
    write_evaluation(
        out_dir=out,
        scores=scores,
        summary=summary,
        bank_path=bank,
        cache_manifest={"dataset_id": "dataset", "engine": {"export_hash": "engine"}},
    )
    assert (out / "item_scores.jsonl").is_file()
    written = json.loads((out / "summary.json").read_text())
    assert written["dataset_id"] == "dataset"
    assert written["macro_clean"] == 1.0


def test_public_string_keys_are_supported_for_provisional_dev() -> None:
    rows, lookup = make_rows()
    public_rows = []
    public_lookup = {}
    for row in rows:
        clone = json.loads(json.dumps(row))
        for role_name in ("anchor", "candidate_a", "candidate_b"):
            key = clone[role_name]["key"]
            original = (int(key["id"]), int(key["face_idx"]))
            key["kind"] = "oracle_face"
            key["id"] = f"public-{original[0]}"
            public_lookup[("oracle_face", key["id"], original[1])] = lookup[original]
        public_rows.append(clone)
    scores = score_rows(public_rows, public_lookup)
    assert all(item.score == 1.0 for item in scores)
