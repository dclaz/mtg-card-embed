"""Frozen-vector benchmark scoring and the decision-lock contract (Phase 3)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping, Protocol, Sequence

import numpy as np

from .canonical import (
    atomic_write_bytes,
    atomic_write_json,
    canonical_json_bytes,
    dump_jsonl,
    load_json,
    sha256_bytes,
    sha256_file,
)
from .errors import ValidationError

NEAR_TIE_EPSILON = 1e-6
DEFAULT_BOOTSTRAP_SEED = 20261203
DEFAULT_BOOTSTRAP_RESAMPLES = 10_000
DEFAULT_DECISION_THRESHOLD_PP = 5.0
REQUIRED_FACETS = (
    "trigger_event",
    "affected_player_set",
    "zone",
    "target_eligibility",
    "operation",
    "duration",
)
LOCK_SCHEMA = "card_embeddings.decision_lock/1.0"
LOCK_REQUIRED_KEYS = (
    "schema_version",
    "status",
    "approval_scope",
    "primary",
    "fallback",
    "banks",
    "configs",
    "recipe",
    "width",
    "thresholds",
    "baselines",
    "tie_priority",
    "serving_parity",
    "bootstrap_seed",
)


class Lookup(Protocol):
    def lookup_pairs(self, pairs: Sequence[tuple[int, int]]) -> np.ndarray: ...


@dataclass(frozen=True)
class ItemScore:
    item_id: str
    split: str
    facet: str
    family_id: str
    difficulty: str
    answer_side: str
    cosine_anchor_positive: float
    cosine_anchor_negative: float
    gap: float
    gap_score: float
    supported: bool
    score: float
    tie: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "item_id": self.item_id,
            "split": self.split,
            "facet": self.facet,
            "family_id": self.family_id,
            "difficulty": self.difficulty,
            "answer_side": self.answer_side,
            "cosine_anchor_positive": self.cosine_anchor_positive,
            "cosine_anchor_negative": self.cosine_anchor_negative,
            "gap": self.gap,
            "gap_score": self.gap_score,
            "supported": self.supported,
            "score": self.score,
            "tie": self.tie,
        }


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _role_key(role: Mapping[str, Any]) -> Any:
    """Return an engine numeric key or a public string key, never a guess."""
    key = role.get("key")
    if not isinstance(key, Mapping):
        raise ValidationError("scoring role is missing a key object")
    kind = key.get("kind")
    try:
        face_idx = int(key["face_idx"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValidationError(f"invalid face_idx in key: {key!r}") from exc
    if face_idx < 0:
        raise ValidationError(f"negative face_idx in key: {key!r}")
    if kind == "engine_face":
        try:
            card_def_id = int(key["id"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValidationError(f"invalid engine card_def_id: {key!r}") from exc
        if card_def_id < 0:
            raise ValidationError(f"negative engine card_def_id: {key!r}")
        return (card_def_id, face_idx)
    if kind in {"oracle_face", "authored_fixture"}:
        return (str(kind), str(key["id"]), face_idx)
    raise ValidationError(f"unsupported scoring key kind: {kind!r}")


def _lookup_batch(lookup: Any, pairs: Sequence[Any]) -> np.ndarray:
    if hasattr(lookup, "lookup_pairs"):
        return np.asarray(lookup.lookup_pairs(list(pairs)), dtype=np.float32)
    if callable(lookup):
        return np.asarray(lookup(list(pairs)), dtype=np.float32)
    if isinstance(lookup, Mapping):
        return np.stack([np.asarray(lookup[pair], dtype=np.float32) for pair in pairs])
    raise ValidationError("lookup must provide lookup_pairs(), be callable, or be a mapping")


def _cosine(left: np.ndarray, right: np.ndarray) -> float:
    a = np.asarray(left, dtype=np.float32)
    b = np.asarray(right, dtype=np.float32)
    denominator = np.float32(np.linalg.norm(a) * np.linalg.norm(b))
    if denominator == 0:
        raise ValidationError("cannot score an all-zero vector")
    return float(np.float32(np.dot(a, b) / denominator))


def score_rows(
    rows: Sequence[Mapping[str, Any]],
    lookup: Any,
    *,
    support: Mapping[str, bool] | None = None,
) -> list[ItemScore]:
    """Score frozen anchor/positive/negative triplets in FP32."""
    if not rows:
        raise ValidationError("scoring bank is empty")
    pair_sequence: list[Any] = []
    for row in rows:
        for role_name in ("anchor", "candidate_a", "candidate_b"):
            pair_sequence.append(_role_key(row[role_name]))
    vectors = _lookup_batch(lookup, pair_sequence)
    if vectors.shape[0] != len(pair_sequence):
        raise ValidationError("lookup returned the wrong number of vectors")

    scores: list[ItemScore] = []
    for index, row in enumerate(rows):
        anchor = vectors[index * 3]
        candidate_a = vectors[index * 3 + 1]
        candidate_b = vectors[index * 3 + 2]
        if row["answer_side"] == "A":
            positive, negative = candidate_a, candidate_b
        elif row["answer_side"] == "B":
            positive, negative = candidate_b, candidate_a
        else:
            raise ValidationError(f"{row.get('item_id')}: invalid answer_side")
        cosine_positive = _cosine(anchor, positive)
        cosine_negative = _cosine(anchor, negative)
        gap = float(np.float32(cosine_positive - cosine_negative))
        if abs(gap) <= NEAR_TIE_EPSILON:
            gap_score = 0.5
            tie = True
        else:
            gap_score = 1.0 if gap > 0 else 0.0
            tie = False
        item_id = str(row["item_id"])
        is_supported = True if support is None else bool(support.get(item_id, True))
        scores.append(
            ItemScore(
                item_id=item_id,
                split=str(row["split"]),
                facet=str(row["facet"]),
                family_id=str(row["family_id"]),
                difficulty=str(row["difficulty"]),
                answer_side=str(row["answer_side"]),
                cosine_anchor_positive=cosine_positive,
                cosine_anchor_negative=cosine_negative,
                gap=gap,
                gap_score=gap_score,
                supported=is_supported,
                score=gap_score if is_supported else 0.0,
                tie=tie,
            )
        )
    return scores


def _facet_means(
    scores: Sequence[ItemScore],
    *,
    clean_only: bool = True,
    supported_only: bool = False,
) -> dict[str, float]:
    by_facet: dict[str, list[float]] = {}
    for item in scores:
        if clean_only and item.difficulty != "clean":
            continue
        if supported_only and not item.supported:
            continue
        by_facet.setdefault(item.facet, []).append(item.score)
    return {facet: float(np.mean(values)) for facet, values in sorted(by_facet.items())}


def _macro(means: Mapping[str, float], required_facets: Sequence[str] | None) -> float:
    if required_facets:
        missing = [facet for facet in required_facets if facet not in means]
        if missing:
            raise ValidationError(f"missing required facet(s): {missing}")
        values = [means[facet] for facet in required_facets]
    else:
        values = list(means.values())
    if not values:
        raise ValidationError("cannot compute a macro average over no facets")
    return float(np.mean(values))


def summarize_scores(
    scores: Sequence[ItemScore],
    *,
    required_facets: Sequence[str] | None = REQUIRED_FACETS,
    bootstrap_seed: int = DEFAULT_BOOTSTRAP_SEED,
    bootstrap_resamples: int = DEFAULT_BOOTSTRAP_RESAMPLES,
) -> dict[str, Any]:
    if not scores:
        raise ValidationError("cannot summarize no scores")
    clean = [item for item in scores if item.difficulty == "clean"]
    supported_clean = [item for item in clean if item.supported]
    facet_means = _facet_means(scores, clean_only=True, supported_only=False)
    facet_means_supported = _facet_means(scores, clean_only=True, supported_only=True)
    required = tuple(required_facets) if required_facets else None
    macro = _macro(facet_means, required)
    macro_supported = (
        _macro(facet_means_supported, required)
        if facet_means_supported
        and (required is None or all(facet in facet_means_supported for facet in required))
        else None
    )
    gaps = [item.gap for item in clean]
    wins = sum(1 for item in clean if item.gap_score == 1.0)
    losses = sum(1 for item in clean if item.gap_score == 0.0)
    ties = sum(1 for item in clean if item.gap_score == 0.5)
    return {
        "item_count": len(scores),
        "clean_item_count": len(clean),
        "supported_clean_count": len(supported_clean),
        "unsupported_clean_count": len(clean) - len(supported_clean),
        "accuracy_all": float(np.mean([item.score for item in scores])),
        "accuracy_clean": float(np.mean([item.score for item in clean])) if clean else None,
        "macro_clean": macro,
        "macro_clean_supported": macro_supported,
        "facet_means": facet_means,
        "facet_means_supported": facet_means_supported,
        "wins": wins,
        "ties": ties,
        "losses": losses,
        "near_ties": sum(1 for item in clean if item.tie),
        "gap_p10": float(np.percentile(gaps, 10)) if gaps else None,
        "gap_median": float(np.median(gaps)) if gaps else None,
        "gap_p90": float(np.percentile(gaps, 90)) if gaps else None,
        "bootstrap": bootstrap_macro(
            clean,
            required_facets=required,
            seed=bootstrap_seed,
            resamples=bootstrap_resamples,
        ),
        "leave_one_family_out": leave_one_family_out(clean, required_facets=required),
    }


def _resample_facets(
    clean: Sequence[ItemScore],
    families: Sequence[str],
    indices_by_family: Mapping[str, list[int]],
    rng: np.random.Generator,
    required_facets: Sequence[str] | None,
) -> dict[str, float] | None:
    chosen = rng.choice(families, size=len(families), replace=True)
    selected: list[ItemScore] = []
    for family in chosen:
        for index in indices_by_family[str(family)]:
            selected.append(clean[index])
    means = _facet_means(selected, clean_only=True, supported_only=False)
    if required_facets and any(facet not in means for facet in required_facets):
        return None
    return means


def bootstrap_macro(
    clean: Sequence[ItemScore],
    *,
    required_facets: Sequence[str] | None,
    seed: int,
    resamples: int,
) -> dict[str, Any] | None:
    if not clean or resamples <= 0:
        return None
    families = sorted({item.family_id for item in clean})
    indices_by_family: dict[str, list[int]] = {family: [] for family in families}
    for index, item in enumerate(clean):
        indices_by_family[item.family_id].append(index)
    rng = np.random.default_rng(seed)
    values: list[float] = []
    attempts = 0
    while len(values) < resamples:
        attempts += 1
        if attempts > resamples * 20:
            raise ValidationError("bootstrap could not draw a replicate covering every facet")
        means = _resample_facets(clean, families, indices_by_family, rng, required_facets)
        if means is None:
            continue
        values.append(_macro(means, required_facets))
    array = np.asarray(values, dtype=np.float64)
    return {
        "seed": seed,
        "resamples": resamples,
        "family_count": len(families),
        "mean": float(array.mean()),
        "low": float(np.percentile(array, 2.5)),
        "high": float(np.percentile(array, 97.5)),
    }


def leave_one_family_out(
    clean: Sequence[ItemScore],
    *,
    required_facets: Sequence[str] | None,
) -> dict[str, Any]:
    families = sorted({item.family_id for item in clean})
    values: dict[str, float] = {}
    for family in families:
        remaining = [item for item in clean if item.family_id != family]
        means = _facet_means(remaining, clean_only=True, supported_only=False)
        if required_facets and any(facet not in means for facet in required_facets):
            continue
        values[family] = _macro(means, required_facets)
    return {
        "families": families,
        "values": values,
        "min": min(values.values()) if values else None,
        "max": max(values.values()) if values else None,
    }


def paired_compare(
    primary: Sequence[ItemScore],
    fallback: Sequence[ItemScore],
    *,
    required_facets: Sequence[str] | None = REQUIRED_FACETS,
    bootstrap_seed: int = DEFAULT_BOOTSTRAP_SEED,
    bootstrap_resamples: int = DEFAULT_BOOTSTRAP_RESAMPLES,
) -> dict[str, Any]:
    primary_by_id = {item.item_id: item for item in primary}
    fallback_by_id = {item.item_id: item for item in fallback}
    if set(primary_by_id) != set(fallback_by_id):
        raise ValidationError("paired comparison requires the same item IDs")
    item_ids = sorted(primary_by_id)
    deltas = {
        item_id: primary_by_id[item_id].score - fallback_by_id[item_id].score
        for item_id in item_ids
    }
    clean_ids = [
        item_id for item_id in item_ids if primary_by_id[item_id].difficulty == "clean"
    ]
    facet_deltas: dict[str, list[float]] = {}
    for item_id in clean_ids:
        facet = primary_by_id[item_id].facet
        facet_deltas.setdefault(facet, []).append(deltas[item_id])
    facet_delta_means = {
        facet: float(np.mean(values)) for facet, values in sorted(facet_deltas.items())
    }
    required = tuple(required_facets) if required_facets else None
    primary_macro = _macro(
        _facet_means([primary_by_id[key] for key in clean_ids], clean_only=True),
        required,
    )
    fallback_macro = _macro(
        _facet_means([fallback_by_id[key] for key in clean_ids], clean_only=True),
        required,
    )
    delta_macro = primary_macro - fallback_macro

    # Paired cluster bootstrap over the same resampled families for both arms.
    families = sorted({primary_by_id[key].family_id for key in clean_ids})
    indices_by_family: dict[str, list[str]] = {family: [] for family in families}
    for item_id in clean_ids:
        indices_by_family[primary_by_id[item_id].family_id].append(item_id)
    rng = np.random.default_rng(bootstrap_seed)
    values: list[float] = []
    attempts = 0
    while len(values) < bootstrap_resamples:
        attempts += 1
        if attempts > bootstrap_resamples * 20:
            raise ValidationError("paired bootstrap could not cover every facet")
        chosen = rng.choice(families, size=len(families), replace=True)
        selected_ids: list[str] = []
        for family in chosen:
            selected_ids.extend(indices_by_family[str(family)])
        p_means = _facet_means([primary_by_id[key] for key in selected_ids], clean_only=True)
        f_means = _facet_means([fallback_by_id[key] for key in selected_ids], clean_only=True)
        if required and (
            any(facet not in p_means for facet in required)
            or any(facet not in f_means for facet in required)
        ):
            continue
        values.append(_macro(p_means, required) - _macro(f_means, required))
    array = np.asarray(values, dtype=np.float64)

    positive_families = sorted(
        {
            primary_by_id[item_id].family_id
            for item_id in clean_ids
            if deltas[item_id] > 0
        }
    )
    return {
        "item_count": len(item_ids),
        "clean_item_count": len(clean_ids),
        "primary_macro_clean": primary_macro,
        "fallback_macro_clean": fallback_macro,
        "delta_macro_clean": delta_macro,
        "delta_pp": delta_macro * 100.0,
        "facet_deltas": facet_delta_means,
        "wins": sum(1 for value in deltas.values() if value > 0),
        "ties": sum(1 for value in deltas.values() if value == 0),
        "losses": sum(1 for value in deltas.values() if value < 0),
        "positive_families": positive_families,
        "positive_family_count": len(positive_families),
        "bootstrap": {
            "seed": bootstrap_seed,
            "resamples": bootstrap_resamples,
            "low": float(np.percentile(array, 2.5)),
            "high": float(np.percentile(array, 97.5)),
            "mean": float(array.mean()),
            "includes_zero": bool(np.percentile(array, 2.5) <= 0.0 <= np.percentile(array, 97.5)),
        },
    }


def classify_confirmation(
    comparison: Mapping[str, Any],
    *,
    threshold_pp: float = DEFAULT_DECISION_THRESHOLD_PP,
) -> dict[str, Any]:
    threshold = threshold_pp / 100.0
    delta = float(comparison["delta_macro_clean"])
    facet_deltas = {
        facet: float(value) for facet, value in comparison["facet_deltas"].items()
    }
    critical = sorted(
        facet for facet, value in facet_deltas.items() if value < -threshold
    )
    family_count = int(comparison["positive_family_count"])
    if delta > threshold and family_count >= 2 and not critical:
        verdict = "primary_win"
    elif delta < -threshold or critical:
        verdict = "primary_loss"
    else:
        verdict = "practical_tie"
    return {
        "verdict": verdict,
        "threshold_pp": threshold_pp,
        "delta_pp": delta * 100.0,
        "critical_slice_regressions": critical,
        "positive_family_count": family_count,
        "uncertainty_includes_zero": comparison["bootstrap"]["includes_zero"],
    }


def sign_flip_check(
    full_precision: Sequence[ItemScore],
    serving: Sequence[ItemScore],
) -> dict[str, Any]:
    if {item.item_id for item in full_precision} != {item.item_id for item in serving}:
        raise ValidationError("sign-flip check requires the same item IDs")
    serving_by_id = {item.item_id: item for item in serving}
    flips = []
    for item in full_precision:
        other = serving_by_id[item.item_id]
        if (item.gap > 0) != (other.gap > 0) and not (item.tie or other.tie):
            flips.append(item.item_id)
    return {"flip_count": len(flips), "flipped_items": sorted(flips)}


def _validate_hash(value: Any, label: str) -> str:
    text = str(value)
    if len(text) != 64 or any(character not in "0123456789abcdef" for character in text):
        raise ValidationError(f"{label} must be a lowercase SHA-256 hex digest")
    return text


def build_decision_lock(
    *,
    primary: Mapping[str, Any],
    fallback: Mapping[str, Any],
    banks: Mapping[str, str],
    configs: Mapping[str, str],
    recipe: str,
    width: int,
    thresholds: Mapping[str, Any],
    baselines: Sequence[str],
    tie_priority: Sequence[str],
    serving_parity: Mapping[str, Any],
    bootstrap_seed: int,
    locked_at_utc: str | None = None,
) -> dict[str, Any]:
    """Build a lock from caller-supplied, already-reviewed values. No defaults."""
    if not primary or not fallback:
        raise ValidationError("decision lock requires a primary and a fallback")
    if width <= 0:
        raise ValidationError("decision lock width must be positive")
    if not recipe:
        raise ValidationError("decision lock recipe is required")
    if not banks:
        raise ValidationError("decision lock requires bank hashes")
    if not configs:
        raise ValidationError("decision lock requires configuration hashes")
    if not baselines:
        raise ValidationError("decision lock requires the baseline list")
    if not tie_priority:
        raise ValidationError("decision lock requires the tie-priority order")
    for label, value in banks.items():
        _validate_hash(value, f"bank hash {label}")
    for label, value in configs.items():
        _validate_hash(value, f"config hash {label}")
    for arm_name, arm in (("primary", primary), ("fallback", fallback)):
        if arm.get("test_only") is True:
            raise ValidationError(f"{arm_name} cannot be a test_only arm")
        if "arm_id" not in arm or "config_hash" not in arm:
            raise ValidationError(f"{arm_name} requires arm_id and config_hash")
        _validate_hash(arm["config_hash"], f"{arm_name} config_hash")
    lock = {
        "schema_version": LOCK_SCHEMA,
        "status": "locked",
        "approval_scope": "benchmark",
        "locked_at_utc": locked_at_utc or utc_now(),
        "primary": dict(primary),
        "fallback": dict(fallback),
        "banks": dict(banks),
        "configs": dict(configs),
        "recipe": recipe,
        "width": int(width),
        "thresholds": dict(thresholds),
        "baselines": list(baselines),
        "tie_priority": list(tie_priority),
        "serving_parity": dict(serving_parity),
        "bootstrap_seed": int(bootstrap_seed),
    }
    lock["lock_hash"] = sha256_bytes(canonical_json_bytes(lock))
    return lock


def validate_decision_lock(
    lock: Mapping[str, Any],
    *,
    expected_bank_hashes: Mapping[str, str] | None = None,
    expected_config_hashes: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    for key in LOCK_REQUIRED_KEYS:
        if key not in lock:
            raise ValidationError(f"decision lock is missing {key}")
    if lock.get("schema_version") != LOCK_SCHEMA:
        raise ValidationError("decision lock has the wrong schema")
    if lock.get("status") != "locked":
        raise ValidationError("decision lock is not locked")
    if lock.get("approval_scope") != "benchmark":
        raise ValidationError("decision lock must be scoped to the benchmark")
    expected_hash = sha256_bytes(
        canonical_json_bytes({key: value for key, value in lock.items() if key != "lock_hash"})
    )
    if lock.get("lock_hash") != expected_hash:
        raise ValidationError("decision lock hash does not match its contents")
    if expected_bank_hashes is not None:
        for label, expected in expected_bank_hashes.items():
            if lock.get("banks", {}).get(label) != expected:
                raise ValidationError(f"decision lock bank hash mismatch: {label}")
    if expected_config_hashes is not None:
        for label, expected in expected_config_hashes.items():
            if lock.get("configs", {}).get(label) != expected:
                raise ValidationError(f"decision lock config hash mismatch: {label}")
    for arm_name in ("primary", "fallback"):
        if lock[arm_name].get("test_only") is True:
            raise ValidationError(f"{arm_name} cannot be test_only")
    return {
        "status": "locked",
        "lock_hash": lock["lock_hash"],
        "primary_arm": lock["primary"].get("arm_id"),
        "fallback_arm": lock["fallback"].get("arm_id"),
        "bank_count": len(lock.get("banks", {})),
        "config_count": len(lock.get("configs", {})),
    }


def write_decision_lock(path: Path | str, lock: Mapping[str, Any]) -> None:
    validate_decision_lock(lock)
    atomic_write_bytes(Path(path), canonical_json_bytes(lock) + b"\n")


def load_decision_lock(
    path: Path | str,
    *,
    expected_bank_hashes: Mapping[str, str] | None = None,
    expected_config_hashes: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    lock = load_json(path)
    validate_decision_lock(
        lock,
        expected_bank_hashes=expected_bank_hashes,
        expected_config_hashes=expected_config_hashes,
    )
    return lock


def write_evaluation(
    *,
    out_dir: Path | str,
    scores: Sequence[ItemScore],
    summary: Mapping[str, Any],
    bank_path: Path | str,
    cache_manifest: Mapping[str, Any],
) -> None:
    destination = Path(out_dir)
    if destination.exists():
        raise ValidationError(f"refusing to overwrite evaluation output: {destination}")
    destination.mkdir(parents=True, exist_ok=False)
    atomic_write_bytes(destination / "item_scores.jsonl", dump_jsonl([item.to_dict() for item in scores]))
    atomic_write_json(
        destination / "summary.json",
        {
            "schema_version": "card_embeddings.evaluation/1.0",
            "bank": str(bank_path),
            "bank_sha256": sha256_file(bank_path),
            "dataset_id": cache_manifest.get("dataset_id"),
            "engine_export_hash": cache_manifest.get("engine", {}).get("export_hash"),
            **summary,
        },
    )
