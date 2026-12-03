"""Public-text provider canaries (Phase 2 / C2).

A canary run encodes the same approved public documents in two independent
tranches, validates response indexing/width/numerics, and checks repeatability.
No benchmark text or labels are used.
"""

from __future__ import annotations

import io
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from .canonical import (
    atomic_write_bytes,
    atomic_write_json,
    canonical_json_bytes,
    load_json,
    sha256_bytes,
)
from .errors import ValidationError
from .provider import (
    AttemptLedger,
    SpendCeiling,
    VoyageClient,
    VoyageConfig,
    estimate_tokens,
)

CANARY_SCHEMA = "card_embeddings.public_canary_pack/1.0"
REPORT_SCHEMA = "card_embeddings.canary_report/1.0"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True)
class CanaryInput:
    canary_id: str
    entity_key: str
    name: str
    document: str
    document_sha256: str
    effective_bytes_sha256: str


@dataclass(frozen=True)
class CanaryPack:
    path: Path
    source_id: str
    source_sha256: str
    recipe: str
    repeat_cosine_min: float
    inputs: tuple[CanaryInput, ...]

    @property
    def documents(self) -> list[str]:
        return [item.document for item in self.inputs]


def load_canary_pack(path: Path | str) -> CanaryPack:
    source = Path(path)
    raw = load_json(source)
    if raw.get("schema_version") != CANARY_SCHEMA:
        raise ValidationError(f"{source}: unsupported canary schema")
    if raw.get("scope") != "public_non_benchmark":
        raise ValidationError(f"{source}: canary scope must be public_non_benchmark")
    if raw.get("benchmark_input") is not False:
        raise ValidationError(f"{source}: canaries must not be benchmark inputs")
    if raw.get("contains_benchmark_labels") is not False:
        raise ValidationError(f"{source}: canaries must not contain benchmark labels")
    inputs = raw.get("inputs")
    if not isinstance(inputs, list) or not 8 <= len(inputs) <= 16:
        raise ValidationError(f"{source}: canaries require 8-16 inputs")
    parsed: list[CanaryInput] = []
    seen_ids: set[str] = set()
    seen_keys: set[str] = set()
    for item in inputs:
        if not isinstance(item, dict):
            raise ValidationError(f"{source}: canary input is not an object")
        canary_id = str(item.get("canary_id", ""))
        entity_key = str(item.get("entity_key", ""))
        document = str(item.get("document", ""))
        if not canary_id or canary_id in seen_ids:
            raise ValidationError(f"{source}: duplicate or empty canary_id {canary_id!r}")
        if not entity_key or entity_key in seen_keys:
            raise ValidationError(f"{source}: duplicate or empty entity_key {entity_key!r}")
        if not document:
            raise ValidationError(f"{source}: {canary_id} has an empty document")
        if sha256_bytes(document.encode("utf-8")) != item.get("effective_bytes_sha256"):
            raise ValidationError(f"{source}: {canary_id} effective byte hash mismatch")
        seen_ids.add(canary_id)
        seen_keys.add(entity_key)
        parsed.append(
            CanaryInput(
                canary_id=canary_id,
                entity_key=entity_key,
                name=str(item.get("name", canary_id)),
                document=document,
                document_sha256=str(item.get("document_sha256", "")),
                effective_bytes_sha256=str(item["effective_bytes_sha256"]),
            )
        )
    cosine_min = float(raw.get("repeat_cosine_min", 0.9999))
    if not 0.0 < cosine_min <= 1.0:
        raise ValidationError(f"{source}: repeat_cosine_min must be in (0, 1]")
    return CanaryPack(
        path=source,
        source_id=str(raw.get("source_id", "")),
        source_sha256=str(raw.get("source_sha256", "")),
        recipe=str(raw.get("recipe", "")),
        repeat_cosine_min=cosine_min,
        inputs=tuple(parsed),
    )


def _batches(items: Sequence[CanaryInput], size: int) -> list[list[CanaryInput]]:
    if size <= 0:
        raise ValidationError("batch size must be positive")
    return [list(items[start : start + size]) for start in range(0, len(items), size)]


def dry_run_canary(
    *,
    pack: CanaryPack,
    config: VoyageConfig,
    ceiling: SpendCeiling,
    tranches: int = 2,
) -> dict[str, Any]:
    if tranches < 2:
        raise ValidationError("a canary run requires at least two tranches")
    batches = _batches(pack.inputs, config.batch_size)
    per_tranche_tokens = sum(estimate_tokens([item.document for item in batch]) for batch in batches)
    total_tokens = per_tranche_tokens * tranches
    total_cost = ceiling.cost_for(total_tokens)
    return {
        "schema_version": "card_embeddings.canary_dry_run/1.0",
        "status": "dry_run",
        "network_requests_made": 0,
        "config": config.manifest(),
        "pack": str(pack.path),
        "pack_sha256": sha256_bytes(pack.path.read_bytes()),
        "input_count": len(pack.inputs),
        "tranches": tranches,
        "batch_size": config.batch_size,
        "batch_count_per_tranche": len(batches),
        "estimated_tokens_per_tranche": per_tranche_tokens,
        "estimated_total_tokens": total_tokens,
        "estimated_total_cost_usd": total_cost,
        "within_token_ceiling": total_tokens <= ceiling.max_tokens,
        "within_cost_ceiling": total_cost <= ceiling.max_cost_usd,
        "note": "No request is made unless --enable-live and explicit ceilings are supplied.",
    }


def _npy_bytes(vectors: np.ndarray) -> bytes:
    buffer = io.BytesIO()
    np.save(buffer, np.ascontiguousarray(vectors, dtype="<f4"), allow_pickle=False)
    return buffer.getvalue()


def _cosine(left: np.ndarray, right: np.ndarray) -> float:
    denominator = float(np.linalg.norm(left) * np.linalg.norm(right))
    if denominator == 0.0:
        raise ValidationError("cannot compare an all-zero canary vector")
    return float(np.dot(left, right) / denominator)


def run_canary(
    *,
    pack: CanaryPack,
    config: VoyageConfig,
    client: VoyageClient,
    out_dir: Path | str,
    tranches: int = 2,
    repeat_cosine_min: float | None = None,
    run_id: str | None = None,
) -> dict[str, Any]:
    if tranches < 2:
        raise ValidationError("a canary run requires at least two tranches")
    destination = Path(out_dir)
    if destination.exists():
        raise ValidationError(f"refusing to overwrite canary artefacts: {destination}")
    minimum = pack.repeat_cosine_min if repeat_cosine_min is None else repeat_cosine_min
    if not 0.0 < minimum <= 1.0:
        raise ValidationError("repeat_cosine_min must be in (0, 1]")
    run_id = run_id or "canary-" + sha256_bytes(
        canonical_json_bytes(
            {
                "pack": sha256_bytes(pack.path.read_bytes()),
                "config": config.config_hash,
                "started_at_utc": utc_now(),
            }
        )
    )[:16]

    batches = _batches(pack.inputs, config.batch_size)
    tranche_vectors: list[np.ndarray] = []
    tranche_records: list[dict[str, Any]] = []
    started = time.monotonic()
    for tranche_index in range(tranches):
        rows: list[np.ndarray] = []
        records: list[dict[str, Any]] = []
        for batch_index, batch in enumerate(batches):
            attempt_id = f"{run_id}-t{tranche_index + 1}-b{batch_index + 1}"
            documents = [item.document for item in batch]
            expected_hashes = tuple(
                sha256_bytes(document.encode("utf-8")) for document in documents
            )
            result = client.embed_documents(documents, attempt_id=attempt_id)
            if result.request_hashes != expected_hashes:
                raise ValidationError(f"{attempt_id}: provider input hash binding mismatch")
            rows.append(result.vectors)
            records.append(
                {
                    "attempt_id": attempt_id,
                    "batch_index": batch_index,
                    "row_start": batch_index * config.batch_size,
                    "row_count": len(batch),
                    "response_sha256": result.response_sha256,
                    "model": result.model,
                    "usage_total_tokens": result.usage_total_tokens,
                }
            )
        matrix = np.concatenate(rows, axis=0) if rows else np.zeros((0, config.width))
        if matrix.shape != (len(pack.inputs), config.width):
            raise ValidationError(
                f"tranche {tranche_index + 1} shape {matrix.shape} is not "
                f"({len(pack.inputs)}, {config.width})"
            )
        if not np.all(np.isfinite(matrix)):
            raise ValidationError(f"tranche {tranche_index + 1} contains non-finite values")
        tranche_vectors.append(matrix.astype(np.float32, copy=False))
        tranche_records.append({"tranche": tranche_index + 1, "batches": records})

    per_document: list[dict[str, Any]] = []
    reference = tranche_vectors[0]
    failed = False
    for index, item in enumerate(pack.inputs):
        cosines = [
            _cosine(reference[index], vectors[index])
            for vectors in tranche_vectors[1:]
        ]
        observed_min = min(cosines) if cosines else 0.0
        passed = observed_min >= minimum
        failed = failed or not passed
        per_document.append(
            {
                "canary_id": item.canary_id,
                "entity_key": item.entity_key,
                "repeat_cosine": cosines,
                "min_repeat_cosine": observed_min,
                "passed": passed,
            }
        )

    elapsed = time.monotonic() - started
    report = {
        "schema_version": REPORT_SCHEMA,
        "run_id": run_id,
        "status": "failed" if failed else "passed",
        "checkpoint": "C2",
        "config": config.manifest(),
        "pack": str(pack.path),
        "pack_sha256": sha256_bytes(pack.path.read_bytes()),
        "input_count": len(pack.inputs),
        "tranches": tranches,
        "batch_size": config.batch_size,
        "repeat_cosine_min": minimum,
        "min_observed_repeat_cosine": min(
            item["min_repeat_cosine"] for item in per_document
        ),
        "per_document": per_document,
        "tranche_batches": tranche_records,
        "ledger": client.ledger.summary(),
        "elapsed_seconds": elapsed,
        "completed_at_utc": utc_now(),
        "network_requests_made": sum(
            len(tranche["batches"]) for tranche in tranche_records
        ),
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.mkdir(parents=True, exist_ok=False)
    atomic_write_bytes(destination / "canary_vectors.npy", _npy_bytes(tranche_vectors[0]))
    atomic_write_json(destination / "canary_report.json", report)
    return report
