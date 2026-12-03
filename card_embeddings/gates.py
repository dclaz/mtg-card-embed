"""Review and confirmation gates that fixture approvals can never open."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from .answer_key import ROLE_NAMES, row_sha256
from .errors import GateClosed, ValidationError
from .fixtures import PRODUCTION_NAMESPACE


@dataclass(frozen=True)
class GateDecision:
    gate: str
    allowed: bool
    reason: str


def _as_approvals(approvals: Any) -> list[dict[str, Any]]:
    if approvals is None:
        return []
    if isinstance(approvals, dict):
        return [approvals]
    return [item for item in approvals if isinstance(item, dict)]


def gate_decision(
    *,
    gate: str,
    approvals: Any,
    required_item_ids: Iterable[str] = (),
    decision_lock: dict[str, Any] | None = None,
) -> GateDecision:
    if gate not in {"benchmark", "confirmation"}:
        raise ValueError(f"unknown gate: {gate}")

    required = {str(item) for item in required_item_ids}
    for approval in _as_approvals(approvals):
        if approval.get("approval_scope") != "benchmark":
            continue
        if approval.get("approval_kind") != "human_benchmark_review":
            continue
        if approval.get("namespace") != PRODUCTION_NAMESPACE:
            continue
        if approval.get("status") != "approved":
            continue
        approved_ids = {str(item) for item in approval.get("approved_item_ids", [])}
        if required and not required.issubset(approved_ids):
            continue
        if gate == "confirmation":
            if not isinstance(decision_lock, dict):
                continue
            if decision_lock.get("status") != "locked":
                continue
            if decision_lock.get("approval_scope") != "benchmark":
                continue
        return GateDecision(gate=gate, allowed=True, reason="required approvals present")

    return GateDecision(
        gate=gate,
        allowed=False,
        reason=(
            "fixture/test_only approval cannot satisfy the live benchmark or "
            "confirmation gate"
        ),
    )


def approval_from_review_log(
    *,
    rows: Iterable[dict[str, Any]],
    reviews: Iterable[dict[str, Any]],
    namespace: str = PRODUCTION_NAMESPACE,
) -> dict[str, Any]:
    """Convert final, hash-bound human reviews into a gate approval record.

    Tentative or tool-assisted reviews are rejected.  This function never
    manufactures an approval; it only reformats reviews that already satisfy
    the plan's final-human-approval contract.
    """
    row_list = list(rows)
    if not row_list:
        raise ValidationError("cannot build an approval from an empty bank")
    review_by_id: dict[str, dict[str, Any]] = {}
    for review in reviews:
        if not isinstance(review, dict):
            raise ValidationError("review log entries must be objects")
        item_id = str(review.get("item_id", ""))
        if item_id in review_by_id:
            raise ValidationError(f"duplicate review for {item_id!r}")
        review_by_id[item_id] = review

    approved_ids: list[str] = []
    row_hashes: dict[str, str] = {}
    reviewers: set[str] = set()
    for row in row_list:
        item_id = str(row["item_id"])
        review = review_by_id.get(item_id)
        if review is None:
            raise GateClosed(f"missing review for {item_id}")
        if review.get("verdict") != "approved":
            raise GateClosed(f"{item_id}: verdict is not approved")
        if review.get("tentative") is True:
            raise GateClosed(f"{item_id}: tentative review cannot open the gate")
        if review.get("approval_kind") != "human_benchmark_review":
            raise GateClosed(f"{item_id}: review is not a final human approval")
        expected_hash = row_sha256(row)
        if review.get("row_sha256") != expected_hash:
            raise GateClosed(f"{item_id}: review row hash is stale")
        if review.get("independent_answer_side") != row["answer_side"]:
            raise GateClosed(f"{item_id}: independent answer side differs")
        independent_values = review.get("independent_values", {})
        for role_name in ROLE_NAMES:
            if independent_values.get(role_name) != row[role_name]["normalized_value"]:
                raise GateClosed(f"{item_id}: independent value for {role_name} differs")
        reviewer = str(review.get("reviewer_id", "")).strip()
        if not reviewer:
            raise GateClosed(f"{item_id}: reviewer_id is empty")
        reviewers.add(reviewer)
        approved_ids.append(item_id)
        row_hashes[item_id] = expected_hash

    return {
        "approval_scope": "benchmark",
        "approval_kind": "human_benchmark_review",
        "namespace": namespace,
        "status": "approved",
        "approved_item_ids": approved_ids,
        "row_hashes": row_hashes,
        "reviewers": sorted(reviewers),
    }


def open_benchmark_gate(
    *,
    approvals: Any,
    required_item_ids: Iterable[str] = (),
) -> GateDecision:
    decision = gate_decision(
        gate="benchmark", approvals=approvals, required_item_ids=required_item_ids
    )
    if not decision.allowed:
        raise GateClosed(decision.reason)
    return decision


def open_confirmation_gate(
    *,
    approvals: Any,
    required_item_ids: Iterable[str] = (),
    decision_lock: dict[str, Any] | None = None,
) -> GateDecision:
    decision = gate_decision(
        gate="confirmation",
        approvals=approvals,
        required_item_ids=required_item_ids,
        decision_lock=decision_lock,
    )
    if not decision.allowed:
        raise GateClosed(decision.reason)
    return decision
