from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from card_embeddings.answer_key import row_sha256
from card_embeddings.canonical import load_jsonl
from card_embeddings.errors import GateClosed
from card_embeddings.gates import (
    approval_from_review_log,
    gate_decision,
    open_benchmark_gate,
)

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "benchmark" / "calibration.jsonl"
REVIEWS = ROOT / "benchmark" / "review_log.jsonl"


def test_tentative_review_log_cannot_become_an_approval() -> None:
    rows = load_jsonl(BANK)
    reviews = copy.deepcopy(load_jsonl(REVIEWS))
    for review in reviews:
        review["tentative"] = True
        review["approval_kind"] = "human_benchmark_review"
    with pytest.raises(GateClosed, match="tentative"):
        approval_from_review_log(rows=rows, reviews=reviews)


def test_final_review_log_builds_a_gate_approval() -> None:
    rows = load_jsonl(BANK)
    reviews = load_jsonl(REVIEWS)
    approval = approval_from_review_log(rows=rows, reviews=reviews)
    assert approval["status"] == "approved"
    assert len(approval["approved_item_ids"]) == 36
    assert gate_decision(
        gate="benchmark", approvals=approval,
        required_item_ids=approval["approved_item_ids"],
    ).allowed is True


def test_final_review_log_builds_a_gate_approval() -> None:
    rows = load_jsonl(BANK)
    reviews = copy.deepcopy(load_jsonl(REVIEWS))
    for review in reviews:
        review["tentative"] = False
        review["approval_kind"] = "human_benchmark_review"
        review["row_sha256"] = row_sha256(
            next(row for row in rows if row["item_id"] == review["item_id"])
        )
    approval = approval_from_review_log(rows=rows, reviews=reviews)
    assert approval["status"] == "approved"
    assert len(approval["approved_item_ids"]) == 36
    decision = gate_decision(
        gate="benchmark",
        approvals=approval,
        required_item_ids=approval["approved_item_ids"],
    )
    assert decision.allowed is True
    open_benchmark_gate(approvals=approval, required_item_ids=approval["approved_item_ids"])


def test_stale_or_non_human_review_rows_are_rejected() -> None:
    rows = load_jsonl(BANK)
    reviews = copy.deepcopy(load_jsonl(REVIEWS))
    for review in reviews:
        review["tentative"] = False
        review["approval_kind"] = "human_benchmark_review"
        review["row_sha256"] = row_sha256(
            next(row for row in rows if row["item_id"] == review["item_id"])
        )
    bad = copy.deepcopy(reviews)
    bad[0]["row_sha256"] = "0" * 64
    with pytest.raises(GateClosed, match="stale"):
        approval_from_review_log(rows=rows, reviews=bad)

    bad = copy.deepcopy(reviews)
    bad[0]["tentative"] = True
    with pytest.raises(GateClosed, match="tentative"):
        approval_from_review_log(rows=rows, reviews=bad)
