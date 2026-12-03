"""Resumable public embedding store with batch cache and atomic publication."""

from __future__ import annotations

import io
import json
import os
import random
import shutil
import time
import uuid
from pathlib import Path
from typing import Any, Sequence

import numpy as np

from .canonical import (
    atomic_write_bytes,
    atomic_write_json,
    canonical_json_bytes,
    dump_jsonl,
    load_json,
    load_jsonl,
    sha256_bytes,
    sha256_file,
)
from .errors import ArtifactMismatch, ValidationError
from .provider import (
    AttemptLedger,
    OpenRouterClient,
    ProviderPermanentError,
    ProviderTransientError,
    VoyageClient,
)

STORE_SCHEMA = "card_embeddings.public_embeddings/1.0"
SHARD_SCHEMA = "card_embeddings.public_embedding_shard/1.0"
BATCH_SCHEMA = "card_embeddings.public_embedding_batch/1.0"
DTYPE = "<f4"


def _npy_bytes(array: np.ndarray) -> bytes:
    buffer = io.BytesIO()
    np.save(buffer, array, allow_pickle=False)
    return buffer.getvalue()


def _load_npy(path: Path) -> np.ndarray:
    return np.load(path, allow_pickle=False)


def _validate_vectors(vectors: np.ndarray, width: int, label: str) -> None:
    if vectors.ndim != 2 or vectors.shape[1] != width:
        raise ArtifactMismatch(f"{label}: expected width {width}, got {vectors.shape}")
    if vectors.dtype != np.dtype(DTYPE):
        raise ArtifactMismatch(f"{label}: expected float32, got {vectors.dtype}")
    if not np.all(np.isfinite(vectors)):
        raise ArtifactMismatch(f"{label}: non-finite values")
    if np.any(np.linalg.norm(vectors.astype(np.float64), axis=1) == 0.0):
        raise ArtifactMismatch(f"{label}: all-zero row")


def _document_hashes(documents: Sequence[dict[str, Any]]) -> list[str]:
    return [str(item["effective_bytes_sha256"]) for item in documents]


def _batch_key(config_hash: str, documents: Sequence[dict[str, Any]]) -> str:
    return sha256_bytes(
        canonical_json_bytes(
            {
                "schema_version": BATCH_SCHEMA,
                "config_hash": config_hash,
                "documents": _document_hashes(documents),
            }
        )
    )


def _batch_dir(work: Path, key: str) -> Path:
    return work / "batch_cache" / key[:2] / key


def _load_batch_cache(
    *, work: Path, key: str, documents: Sequence[dict[str, Any]], config: Any
) -> np.ndarray | None:
    directory = _batch_dir(work, key)
    manifest_path = directory / "manifest.json"
    vectors_path = directory / "vectors.npy"
    if not manifest_path.is_file() or not vectors_path.is_file():
        return None
    try:
        manifest = load_json(manifest_path)
        if manifest.get("schema_version") != BATCH_SCHEMA:
            return None
        if manifest.get("config_hash") != config.config_hash:
            return None
        if manifest.get("width") != config.width:
            return None
        if manifest.get("documents") != _document_hashes(documents):
            return None
        payload = vectors_path.read_bytes()
        if manifest.get("vectors_sha256") != sha256_bytes(payload):
            return None
        vectors = np.load(io.BytesIO(payload), allow_pickle=False)
        _validate_vectors(vectors, config.width, f"batch {key[:8]}")
        return vectors
    except Exception:  # noqa: BLE001 - a bad cache entry is rebuilt
        return None


def _write_batch_cache(
    *,
    work: Path,
    key: str,
    documents: Sequence[dict[str, Any]],
    config: Any,
    vectors: np.ndarray,
    result: Any,
) -> None:
    destination = _batch_dir(work, key)
    if destination.exists():
        shutil.rmtree(destination)
    temporary = destination.parent / f".{destination.name}.tmp-{uuid.uuid4().hex}"
    temporary.mkdir(parents=True, exist_ok=False)
    try:
        payload = _npy_bytes(np.ascontiguousarray(vectors, dtype=DTYPE))
        atomic_write_bytes(temporary / "vectors.npy", payload)
        atomic_write_json(
            temporary / "manifest.json",
            {
                "schema_version": BATCH_SCHEMA,
                "provider": config.to_dict().get("backend"),
                "model": config.model,
                "width": config.width,
                "config_hash": config.config_hash,
                "documents": _document_hashes(documents),
                "vectors_sha256": sha256_bytes(payload),
                "shape": [int(vectors.shape[0]), int(vectors.shape[1])],
                "dtype": DTYPE,
                "usage_total_tokens": result.usage_total_tokens,
                "response_sha256": result.response_sha256,
                "provider_metadata": result.provider_metadata,
                "created_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            },
        )
        os.replace(temporary, destination)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)


def _embed_batch_with_retry(
    *,
    client: Any,
    documents: Sequence[dict[str, Any]],
    attempt_prefix: str,
    max_retries: int,
    retry_base_seconds: float,
) -> Any:
    texts = [str(item["document"]) for item in documents]
    last_error: Exception | None = None
    for retry in range(max_retries):
        attempt_id = f"{attempt_prefix}-r{retry}"
        try:
            return client.embed_documents(texts, attempt_id=attempt_id)
        except ProviderTransientError as exc:
            last_error = exc
            if retry + 1 >= max_retries:
                break
            delay = min(60.0, retry_base_seconds * (2**retry))
            delay *= 1.0 + random.random() * 0.25
            time.sleep(delay)
        except ProviderPermanentError:
            raise
    raise ProviderTransientError(
        f"batch failed after {max_retries} attempts: {last_error}"
    )


def _chunk(items: Sequence[Any], size: int) -> list[list[Any]]:
    if size <= 0:
        raise ValidationError("chunk size must be positive")
    return [list(items[start : start + size]) for start in range(0, len(items), size)]


def _shard_manifest(
    *,
    shard_index: int,
    row_start: int,
    documents: Sequence[dict[str, Any]],
    config: Any,
    corpus_id: str,
    payload: bytes,
) -> dict[str, Any]:
    return {
        "schema_version": SHARD_SCHEMA,
        "provider": config.to_dict().get("backend"),
        "model": config.model,
        "width": config.width,
        "config_hash": config.config_hash,
        "corpus_id": corpus_id,
        "shard_index": shard_index,
        "row_start": row_start,
        "row_count": len(documents),
        "documents": _document_hashes(documents),
        "vectors_file": "vectors.npy",
        "vectors_sha256": sha256_bytes(payload),
        "bytes": len(payload),
        "dtype": DTYPE,
        "shape": [len(documents), config.width],
    }


def _validate_shard(
    *,
    shard_dir: Path,
    shard_index: int,
    row_start: int,
    documents: Sequence[dict[str, Any]],
    config: Any,
    corpus_id: str,
) -> np.ndarray:
    manifest_path = shard_dir / "manifest.json"
    vectors_path = shard_dir / "vectors.npy"
    if not manifest_path.is_file() or not vectors_path.is_file():
        raise ArtifactMismatch(f"{shard_dir}: incomplete shard")
    manifest = load_json(manifest_path)
    if manifest.get("schema_version") != SHARD_SCHEMA:
        raise ArtifactMismatch(f"{shard_dir}: wrong shard schema")
    if manifest.get("config_hash") != config.config_hash:
        raise ArtifactMismatch(f"{shard_dir}: config hash mismatch")
    if manifest.get("corpus_id") != corpus_id:
        raise ArtifactMismatch(f"{shard_dir}: corpus id mismatch")
    if manifest.get("shard_index") != shard_index or manifest.get("row_start") != row_start:
        raise ArtifactMismatch(f"{shard_dir}: shard position mismatch")
    if manifest.get("documents") != _document_hashes(documents):
        raise ArtifactMismatch(f"{shard_dir}: document binding mismatch")
    if manifest.get("width") != config.width:
        raise ArtifactMismatch(f"{shard_dir}: width mismatch")
    payload = vectors_path.read_bytes()
    if manifest.get("bytes") != len(payload):
        raise ArtifactMismatch(f"{shard_dir}: byte length mismatch")
    if manifest.get("vectors_sha256") != sha256_bytes(payload):
        raise ArtifactMismatch(f"{shard_dir}: checksum mismatch")
    vectors = np.load(io.BytesIO(payload), allow_pickle=False)
    if vectors.shape != (len(documents), config.width):
        raise ArtifactMismatch(f"{shard_dir}: shape mismatch")
    _validate_vectors(vectors, config.width, str(shard_dir))
    return vectors


def _load_corpus(corpus_dir: Path) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], bytes, bytes]:
    manifest_path = corpus_dir / "manifest.json"
    documents_path = corpus_dir / "documents.jsonl"
    faces_path = corpus_dir / "faces_index.jsonl"
    if not all(path.is_file() for path in (manifest_path, documents_path, faces_path)):
        raise ValidationError(f"corpus is incomplete: {corpus_dir}")
    manifest = load_json(manifest_path)
    documents_bytes = documents_path.read_bytes()
    faces_bytes = faces_path.read_bytes()
    if manifest.get("files", {}).get("documents.jsonl", {}).get("sha256") != sha256_bytes(
        documents_bytes
    ):
        raise ValidationError("corpus documents checksum mismatch")
    if manifest.get("files", {}).get("faces_index.jsonl", {}).get("sha256") != sha256_bytes(
        faces_bytes
    ):
        raise ValidationError("corpus faces checksum mismatch")
    documents = load_jsonl(documents_path)
    faces = load_jsonl(faces_path)
    indices = [int(item["row_index"]) for item in documents]
    if indices != list(range(len(documents))):
        raise ValidationError("corpus document row indices must be contiguous")
    doc_hashes = {str(item["effective_bytes_sha256"]) for item in documents}
    for face in faces:
        if int(face["row_index"]) >= len(documents):
            raise ValidationError(f"face row outside corpus: {face['face_key']}")
        if str(face["document_sha256"]) not in doc_hashes:
            raise ValidationError(f"face document hash absent from corpus: {face['face_key']}")
    return manifest, documents, faces, documents_bytes, faces_bytes


def _ledger_for_config(ledger_path: Path, config_hash: str) -> dict[str, Any]:
    journal = AttemptLedger(ledger_path, _dummy_ceiling())
    summary = journal.summary()
    attempts = [
        attempt for attempt in summary["attempts"] if attempt.get("config_hash") == config_hash
    ]
    return {
        "path": str(ledger_path),
        "config_hash": config_hash,
        "attempt_count": len(attempts),
        "charged_tokens": sum(int(item["charged_tokens"]) for item in attempts),
        "charged_cost_usd": sum(float(item["charged_cost_usd"]) for item in attempts),
        "attempts": attempts,
    }


def _dummy_ceiling() -> Any:
    from .provider import SpendCeiling

    return SpendCeiling(max_tokens=10**12, max_cost_usd=10**12, usd_per_million_tokens=0.0)


def run_embedding_job(
    *,
    corpus_dir: Path | str,
    out_dir: Path | str,
    config: Any,
    client: VoyageClient | OpenRouterClient,
    ledger: AttemptLedger,
    batch_size: int,
    shard_size: int = 256,
    max_retries: int = 5,
    retry_base_seconds: float = 2.0,
    canary_report: Path | str | None = None,
) -> dict[str, Any]:
    corpus_path = Path(corpus_dir)
    destination = Path(out_dir)
    if destination.exists():
        raise ValidationError(f"refusing to overwrite published embeddings: {destination}")
    corpus_manifest, documents, faces, documents_bytes, faces_bytes = _load_corpus(corpus_path)
    corpus_id = str(corpus_manifest["corpus_id"])
    work = destination.parent / f".{destination.name}.work"
    work.mkdir(parents=True, exist_ok=True)
    committed_root = work / "committed"
    staging_root = work / "staging"
    committed_root.mkdir(exist_ok=True)
    staging_root.mkdir(exist_ok=True)

    shards = _chunk(documents, shard_size)
    arrays: list[np.ndarray] = []
    shard_records: list[dict[str, Any]] = []
    rebuilt = 0
    reused = 0
    row_start = 0
    total_shards = len(shards)
    for shard_index, shard_docs in enumerate(shards):
        shard_name = f"shard-{shard_index:06d}"
        committed = committed_root / shard_name
        if committed.exists():
            try:
                vectors = _validate_shard(
                    shard_dir=committed,
                    shard_index=shard_index,
                    row_start=row_start,
                    documents=shard_docs,
                    config=config,
                    corpus_id=corpus_id,
                )
                arrays.append(vectors)
                shard_records.append(
                    {
                        "shard_index": shard_index,
                        "row_start": row_start,
                        "row_count": len(shard_docs),
                        "reused": True,
                        "vectors_sha256": sha256_bytes((committed / "vectors.npy").read_bytes()),
                    }
                )
                reused += 1
                row_start += len(shard_docs)
                continue
            except ArtifactMismatch:
                quarantine = work / "quarantine" / f"{shard_name}-{uuid.uuid4().hex}"
                quarantine.parent.mkdir(parents=True, exist_ok=True)
                os.replace(committed, quarantine)

        batch_vectors: list[np.ndarray] = []
        for batch_index, batch_docs in enumerate(_chunk(shard_docs, batch_size)):
            key = _batch_key(config.config_hash, batch_docs)
            cached = _load_batch_cache(work=work, key=key, documents=batch_docs, config=config)
            if cached is not None:
                batch_vectors.append(cached)
                continue
            attempt_prefix = (
                f"embed-{config.config_hash[:10]}-s{shard_index:06d}-b{batch_index:03d}"
            )
            result = _embed_batch_with_retry(
                client=client,
                documents=batch_docs,
                attempt_prefix=attempt_prefix,
                max_retries=max_retries,
                retry_base_seconds=retry_base_seconds,
            )
            if result.vectors.shape != (len(batch_docs), config.width):
                raise ValidationError("provider returned the wrong batch shape")
            _write_batch_cache(
                work=work,
                key=key,
                documents=batch_docs,
                config=config,
                vectors=result.vectors,
                result=result,
            )
            batch_vectors.append(result.vectors)
        shard_vectors = np.concatenate(batch_vectors, axis=0).astype("<f4", copy=False)
        _validate_vectors(shard_vectors, config.width, f"shard {shard_index}")
        payload = _npy_bytes(np.ascontiguousarray(shard_vectors, dtype=DTYPE))
        stage = staging_root / f"{shard_name}-{uuid.uuid4().hex}"
        stage.mkdir(parents=True, exist_ok=False)
        atomic_write_bytes(stage / "vectors.npy", payload)
        atomic_write_json(
            stage / "manifest.json",
            _shard_manifest(
                shard_index=shard_index,
                row_start=row_start,
                documents=shard_docs,
                config=config,
                corpus_id=corpus_id,
                payload=payload,
            ),
        )
        _validate_shard(
            shard_dir=stage,
            shard_index=shard_index,
            row_start=row_start,
            documents=shard_docs,
            config=config,
            corpus_id=corpus_id,
        )
        os.replace(stage, committed)
        arrays.append(shard_vectors)
        shard_records.append(
            {
                "shard_index": shard_index,
                "row_start": row_start,
                "row_count": len(shard_docs),
                "reused": False,
                "vectors_sha256": sha256_bytes(payload),
            }
        )
        rebuilt += 1
        row_start += len(shard_docs)
        print(
            f"[embed] shard {shard_index + 1}/{total_shards} committed "
            f"({len(shard_docs)} docs)",
            flush=True,
        )

    if row_start != len(documents):
        raise ValidationError("shard coverage does not match the corpus")
    vectors = np.concatenate(arrays, axis=0).astype("<f4", copy=False)
    _validate_vectors(vectors, config.width, "final matrix")
    if vectors.shape != (len(documents), config.width):
        raise ValidationError("final vector matrix shape mismatch")

    ledger_report = _ledger_for_config(ledger.path, config.config_hash)
    canary_parity = None
    if canary_report is not None:
        canary_parity = _canary_parity(
            out_vectors=vectors,
            documents=documents,
            canary_report=Path(canary_report),
        )

    vectors_payload = _npy_bytes(np.ascontiguousarray(vectors, dtype=DTYPE))
    files = {
        "face_vectors.npy": {
            "sha256": sha256_bytes(vectors_payload),
            "bytes": len(vectors_payload),
        },
        "documents.jsonl": {
            "sha256": sha256_bytes(documents_bytes),
            "bytes": len(documents_bytes),
        },
        "faces_index.jsonl": {
            "sha256": sha256_bytes(faces_bytes),
            "bytes": len(faces_bytes),
        },
    }
    core = {
        "schema_version": STORE_SCHEMA,
        "provider": config.to_dict().get("backend"),
        "model": config.model,
        "width": config.width,
        "encoder": config.manifest(),
        "corpus": {
            "corpus_id": corpus_id,
            "manifest_sha256": sha256_file(corpus_path / "manifest.json"),
            "documents_sha256": sha256_bytes(documents_bytes),
            "faces_sha256": sha256_bytes(faces_bytes),
        },
        "counts": {
            "unique_documents": len(documents),
            "faces": len(faces),
            "shards": len(shards),
            "rebuilt_shards": rebuilt,
            "reused_shards": reused,
        },
        "serving": {
            "dtype": "float32",
            "width": config.width,
            "normalization": "provider_default",
        },
        "shape": [int(vectors.shape[0]), int(vectors.shape[1])],
        "files": files,
        "shards": shard_records,
        "canary_parity": canary_parity,
    }
    embedding_id = sha256_bytes(canonical_json_bytes(core))
    manifest = {
        **core,
        "embedding_id": embedding_id,
        "created_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "ledger": ledger_report,
    }

    temporary = destination.parent / f".{destination.name}.tmp-{uuid.uuid4().hex}"
    temporary.mkdir(parents=True, exist_ok=False)
    try:
        atomic_write_bytes(temporary / "face_vectors.npy", vectors_payload)
        atomic_write_bytes(temporary / "documents.jsonl", documents_bytes)
        atomic_write_bytes(temporary / "faces_index.jsonl", faces_bytes)
        atomic_write_json(temporary / "manifest.json", manifest)
        os.replace(temporary, destination)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    return manifest


def _canary_parity(
    *,
    out_vectors: np.ndarray,
    documents: Sequence[dict[str, Any]],
    canary_report: Path,
) -> dict[str, Any]:
    report = load_json(canary_report)
    if report.get("status") != "passed":
        raise ValidationError("canary report did not pass")
    vector_path = canary_report.parent / "canary_vectors.npy"
    if not vector_path.is_file():
        raise ValidationError(f"canary vectors are missing: {vector_path}")
    canary_vectors = _load_npy(vector_path)
    pack_path = Path(str(report["pack"]))
    pack = load_json(pack_path)
    inputs = pack["inputs"]
    if canary_vectors.shape[0] != len(inputs):
        raise ValidationError("canary vector count does not match the pack")
    by_hash = {str(item["effective_bytes_sha256"]): int(item["row_index"]) for item in documents}
    comparisons = []
    for index, item in enumerate(inputs):
        digest = str(item["effective_bytes_sha256"])
        if digest not in by_hash:
            continue
        row = by_hash[digest]
        a = out_vectors[row].astype(np.float64)
        b = canary_vectors[index].astype(np.float64)
        cosine = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
        comparisons.append(
            {
                "canary_id": item["canary_id"],
                "row_index": row,
                "cosine": cosine,
                "passed": cosine >= float(pack.get("repeat_cosine_min", 0.9999)),
            }
        )
    if not comparisons:
        raise ValidationError("no canary document appears in the embedding corpus")
    return {
        "canary_report": str(canary_report),
        "canary_report_sha256": sha256_file(canary_report),
        "comparison_count": len(comparisons),
        "min_cosine": min(item["cosine"] for item in comparisons),
        "passed": all(item["passed"] for item in comparisons),
        "comparisons": comparisons,
    }


def verify_public_embeddings(
    path: Path | str, *, strict_canary_parity: bool = False
) -> dict[str, Any]:
    root = Path(path)
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        raise ArtifactMismatch(f"{root}: missing manifest")
    manifest = load_json(manifest_path)
    if manifest.get("schema_version") != STORE_SCHEMA:
        raise ArtifactMismatch(f"{root}: wrong store schema")
    for filename, expected in manifest.get("files", {}).items():
        file_path = root / filename
        if not file_path.is_file():
            raise ArtifactMismatch(f"{root}: missing {filename}")
        if sha256_file(file_path) != expected.get("sha256"):
            raise ArtifactMismatch(f"{root}: {filename} checksum mismatch")
    vectors = np.load(root / "face_vectors.npy", mmap_mode="r", allow_pickle=False)
    if vectors.dtype != np.dtype(DTYPE):
        raise ArtifactMismatch(f"{root}: vectors are not float32")
    if list(vectors.shape) != manifest.get("shape"):
        raise ArtifactMismatch(f"{root}: vector shape mismatch")
    _validate_vectors(np.asarray(vectors), int(manifest["width"]), str(root))
    documents = load_jsonl(root / "documents.jsonl")
    faces = load_jsonl(root / "faces_index.jsonl")
    if len(documents) != vectors.shape[0]:
        raise ArtifactMismatch(f"{root}: document count mismatch")
    if len(faces) != manifest.get("counts", {}).get("faces"):
        raise ArtifactMismatch(f"{root}: face count mismatch")
    hashes = {str(item["effective_bytes_sha256"]) for item in documents}
    for face in faces:
        if int(face["row_index"]) >= vectors.shape[0]:
            raise ArtifactMismatch(f"{root}: face row out of bounds")
        if str(face["document_sha256"]) not in hashes:
            raise ArtifactMismatch(f"{root}: face document hash missing")
    parity = manifest.get("canary_parity")
    warnings: list[str] = []
    if parity is not None and not parity.get("passed"):
        message = (
            f"{root}: canary parity min cosine {parity.get('min_cosine')} "
            "is below the strict tolerance"
        )
        if strict_canary_parity:
            raise ArtifactMismatch(message)
        warnings.append(message)
    return {
        "warnings": warnings,
        "schema_version": manifest["schema_version"],
        "embedding_id": manifest["embedding_id"],
        "provider": manifest["provider"],
        "model": manifest["model"],
        "width": manifest["width"],
        "shape": list(vectors.shape),
        "faces": len(faces),
        "unique_documents": len(documents),
        "dtype": str(vectors.dtype),
        "canary_parity": parity,
        "ledger": {
            key: manifest.get("ledger", {}).get(key)
            for key in ("attempt_count", "charged_tokens", "charged_cost_usd")
        },
    }


def dry_run_embedding_job(
    *,
    corpus_dir: Path | str,
    config: Any,
    batch_size: int,
    shard_size: int,
) -> dict[str, Any]:
    from .provider import estimate_tokens

    corpus_path = Path(corpus_dir)
    manifest, documents, faces, documents_bytes, faces_bytes = _load_corpus(corpus_path)
    tokens = sum(estimate_tokens([str(item["document"])]) for item in documents)
    batches = sum(len(_chunk(shard, batch_size)) for shard in _chunk(documents, shard_size))
    price = float(config.to_dict().get("price_per_million_tokens", 0.0))
    return {
        "status": "dry_run",
        "network_requests_made": 0,
        "corpus_id": manifest.get("corpus_id"),
        "unique_documents": len(documents),
        "faces": len(faces),
        "width": config.width,
        "provider": config.to_dict().get("backend"),
        "model": config.model,
        "batch_size": batch_size,
        "shard_size": shard_size,
        "estimated_requests": batches,
        "estimated_tokens": tokens,
        "usd_per_million_tokens": price,
        "estimated_cost_usd": tokens * price / 1_000_000.0,
        "config_hash": config.config_hash,
    }
