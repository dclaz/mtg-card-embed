"""Immutable fp16 release cache, numeric face index, and offline loader.

This module owns the release *format* only.  Building a real production cache
still requires a pinned engine export and a verified encoder configuration.
"""

from __future__ import annotations

import io
import json
import os
import shutil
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
    sha256_bytes,
    sha256_file,
)
from .engine import EngineExport, EngineExportError
from .errors import ArtifactMismatch, ValidationError

RELEASE_SCHEMA = "card_embeddings.release_cache/1.0"
PRODUCTION_NAMESPACE = "production"
FIXTURE_RELEASE_NAMESPACE = "fixture_release"
PRODUCTION_PROVENANCE = "production"
FIXTURE_RELEASE_PROVENANCE = "fixture_release"
SERVING_DIM_DEFAULT = 512


class UnknownFaceKey(ValidationError):
    """A requested engine face key is not in the release index."""


def _npy_bytes(array: np.ndarray) -> bytes:
    buffer = io.BytesIO()
    np.save(buffer, array, allow_pickle=False)
    return buffer.getvalue()


def _normalize_rows(vectors: np.ndarray) -> np.ndarray:
    matrix = np.asarray(vectors, dtype=np.float64)
    if matrix.ndim != 2:
        raise ValidationError("vectors must be a two-dimensional matrix")
    norms = np.linalg.norm(matrix, axis=1)
    if np.any(norms == 0.0) or not np.all(np.isfinite(norms)):
        raise ValidationError("cannot normalize an all-zero or non-finite vector")
    return (matrix / norms[:, None]).astype(np.float32)


def _unique_document_rows(
    inventory: Sequence[dict[str, Any]],
) -> tuple[list[int], list[int]]:
    """Return first-occurrence unique inventory indices and a row map by position."""
    unique_indices: list[int] = []
    row_map: list[int] = []
    by_hash: dict[str, int] = {}
    for position, item in enumerate(inventory):
        digest = str(item["effective_bytes_sha256"])
        if digest not in by_hash:
            by_hash[digest] = len(unique_indices)
            unique_indices.append(position)
        row_map.append(by_hash[digest])
    return unique_indices, row_map


def _dataset_id(core: dict[str, Any]) -> str:
    return sha256_bytes(canonical_json_bytes(core))


def build_release_cache(
    *,
    inventory: Sequence[dict[str, Any]],
    vectors: np.ndarray,
    out_dir: Path | str,
    encoder_manifest: dict[str, Any],
    engine_export: EngineExport,
    recipe: str,
    namespace: str = PRODUCTION_NAMESPACE,
    normalize_serving: bool = True,
    test_only: bool = False,
    serving_dim: int | None = None,
) -> dict[str, Any]:
    """Validate inputs and atomically publish an immutable release-format cache."""
    if namespace not in {PRODUCTION_NAMESPACE, FIXTURE_RELEASE_NAMESPACE}:
        raise ValidationError(f"unknown release namespace: {namespace}")
    if namespace == PRODUCTION_NAMESPACE and test_only:
        raise ValidationError("production release cannot use test_only artifacts")
    if bool(encoder_manifest.get("test_only")) != bool(test_only):
        raise ValidationError("test_only flag must match the encoder manifest")
    if not inventory:
        raise ValidationError("cannot publish an empty inventory")
    expected_indices = [int(item["row_index"]) for item in inventory]
    if expected_indices != list(range(len(inventory))):
        raise ValidationError("inventory row indices must be contiguous from zero")
    inventory_keys = [(int(item["key"][0]), int(item["key"][1])) for item in inventory]
    if len(set(inventory_keys)) != len(inventory):
        raise ValidationError("inventory contains duplicate engine face keys")
    required_keys = [face.key for face in engine_export.required_faces]
    if set(inventory_keys) != set(required_keys):
        missing = sorted(set(required_keys) - set(inventory_keys))
        extra = sorted(set(inventory_keys) - set(required_keys))
        raise ValidationError(
            "inventory must cover exactly the required engine faces; "
            f"missing={missing[:5]}, extra={extra[:5]}"
        )
    for item in inventory:
        if str(item["document_sha256"]) != str(item["effective_bytes_sha256"]):
            raise ValidationError(
                f"{item['key']}: document and effective-input hashes must match"
            )

    matrix = np.asarray(vectors, dtype=np.float64)
    if matrix.ndim != 2 or matrix.shape[0] != len(inventory):
        raise ValidationError("vector matrix rows do not match the inventory")
    width = int(matrix.shape[1])
    if serving_dim is not None and serving_dim != width:
        raise ValidationError("serving_dim must match the supplied vector width")
    if not np.all(np.isfinite(matrix)):
        raise ValidationError("vector matrix contains non-finite values")
    if np.any(np.linalg.norm(matrix, axis=1) == 0.0):
        raise ValidationError("vector matrix contains an all-zero row")
    if normalize_serving:
        matrix = _normalize_rows(matrix)
    unique_indices, row_map = _unique_document_rows(inventory)

    unique_vectors = matrix[unique_indices].astype("<f2")
    if not np.all(np.isfinite(unique_vectors.astype(np.float32))):
        raise ValidationError("fp16 serving vectors contain non-finite values")
    if np.any(np.linalg.norm(unique_vectors.astype(np.float64), axis=1) == 0.0):
        raise ValidationError("fp16 serving vectors contain an all-zero row")

    index_rows = sorted(
        (
            int(item["key"][0]),
            int(item["key"][1]),
            int(row_map[position]),
        )
        for position, item in enumerate(inventory)
    )
    index_array = np.asarray(index_rows, dtype="<i8")
    if index_array.shape != (len(inventory), 3):
        raise ValidationError("face index has the wrong shape")
    keys = [(row[0], row[1]) for row in index_rows]
    if keys != sorted(keys) or len(set(keys)) != len(keys):
        raise ValidationError("face index is not sorted and unique")

    vectors_payload = _npy_bytes(np.ascontiguousarray(unique_vectors, dtype="<f2"))
    index_payload = _npy_bytes(index_array)
    audit_rows = []
    for position, item in enumerate(inventory):
        audit_rows.append(
            {
                "card_def_id": int(item["key"][0]),
                "face_idx": int(item["key"][1]),
                "oracle_id": item.get("oracle_id"),
                "name": item.get("name"),
                "kind": item.get("kind"),
                "support": item.get("support"),
                "document_sha256": str(item["document_sha256"]),
                "effective_bytes_sha256": str(item["effective_bytes_sha256"]),
                "document_bytes": int(item["effective_input_bytes"]),
                "row_index": int(row_map[position]),
            }
        )
    audit_payload = dump_jsonl(audit_rows)

    core = {
        "schema_version": RELEASE_SCHEMA,
        "namespace": namespace,
        "provenance": (
            PRODUCTION_PROVENANCE
            if namespace == PRODUCTION_NAMESPACE
            else FIXTURE_RELEASE_PROVENANCE
        ),
        "test_only": test_only,
        "engine": {
            "schema_id": engine_export.schema_id,
            "export_hash": engine_export.export_hash,
            "rules_cutoff": engine_export.rules_cutoff,
            "scope": engine_export.scope,
            "required_face_count": len(inventory),
            "split_exclusions": {
                name: list(values) for name, values in engine_export.split_exclusions.items()
            },
            "linked_faces": [
                {"front": list(front), "back": list(back)}
                for front, back in engine_export.linked_faces
            ],
        },
        "encoder": encoder_manifest,
        "recipe": recipe,
        "serving": {
            "dim": width,
            "dtype": "float16",
            "normalization": "l2" if normalize_serving else "none",
            "source_width": width,
        },
        "shape": [int(unique_vectors.shape[0]), width],
        "face_index_shape": [int(index_array.shape[0]), 3],
        "counts": {
            "required_faces": len(inventory),
            "unique_documents": len(unique_indices),
            "duplicate_faces": len(inventory) - len(unique_indices),
        },
        "face_keys": [list(key) for key in keys],
        "files": {
            "face_vectors.npy": sha256_bytes(vectors_payload),
            "face_index.npy": sha256_bytes(index_payload),
            "face_audit.jsonl": sha256_bytes(audit_payload),
        },
    }
    dataset_id = _dataset_id(core)
    manifest = {**core, "dataset_id": dataset_id}

    destination = Path(out_dir)
    if destination.exists():
        raise ValidationError(f"refusing to overwrite published cache: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.parent / f".{destination.name}.tmp-{uuid.uuid4().hex}"
    temporary.mkdir(parents=True, exist_ok=False)
    try:
        atomic_write_bytes(temporary / "face_vectors.npy", vectors_payload)
        atomic_write_bytes(temporary / "face_index.npy", index_payload)
        atomic_write_bytes(temporary / "face_audit.jsonl", audit_payload)
        atomic_write_json(temporary / "manifest.json", manifest)
        os.replace(temporary, destination)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    return manifest


class ReleaseCache:
    def __init__(
        self,
        *,
        path: Path,
        manifest: dict[str, Any],
        vectors: np.ndarray,
        index: np.ndarray,
    ) -> None:
        self.path = path
        self.manifest = manifest
        self.vectors = vectors
        self.index = index
        self._rows: dict[tuple[int, int], int] = {
            (int(row[0]), int(row[1])): int(row[2]) for row in index
        }

    @property
    def dataset_id(self) -> str:
        return str(self.manifest["dataset_id"])

    def lookup_faces(
        self,
        card_def_ids: Sequence[int],
        face_indices: Sequence[int],
    ) -> np.ndarray:
        ids = [int(value) for value in card_def_ids]
        faces = [int(value) for value in face_indices]
        if len(ids) != len(faces):
            raise ValidationError("card_def_ids and face_indices must have equal length")
        missing = [key for key in zip(ids, faces) if key not in self._rows]
        if missing:
            sample = missing[:5]
            raise UnknownFaceKey(f"unknown engine face key(s): {sample}")
        if not ids:
            return np.zeros((0, self.vectors.shape[1]), dtype=self.vectors.dtype)
        rows = [self._rows[key] for key in zip(ids, faces)]
        return np.stack([self.vectors[row] for row in rows])

    def lookup_pairs(self, pairs: Sequence[tuple[int, int]]) -> np.ndarray:
        return self.lookup_faces(
            [pair[0] for pair in pairs], [pair[1] for pair in pairs]
        )


def open_cache(
    path: Path | str,
    *,
    expected_engine_hash: str | None = None,
    expected_dataset_id: str | None = None,
    require_production: bool = True,
) -> ReleaseCache:
    cache_path = Path(path)
    manifest_path = cache_path / "manifest.json"
    if not manifest_path.is_file():
        raise ArtifactMismatch(f"{cache_path}: missing manifest")
    manifest = load_json(manifest_path)
    if manifest.get("schema_version") != RELEASE_SCHEMA:
        raise ArtifactMismatch(f"{cache_path}: unsupported release schema")
    namespace = manifest.get("namespace")
    if namespace not in {PRODUCTION_NAMESPACE, FIXTURE_RELEASE_NAMESPACE}:
        raise ArtifactMismatch(f"{cache_path}: unknown release namespace")
    if require_production and namespace != PRODUCTION_NAMESPACE:
        raise ArtifactMismatch(f"{cache_path}: not a production release")
    expected_provenance = (
        PRODUCTION_PROVENANCE
        if namespace == PRODUCTION_NAMESPACE
        else FIXTURE_RELEASE_PROVENANCE
    )
    if manifest.get("provenance") != expected_provenance:
        raise ArtifactMismatch(f"{cache_path}: provenance does not match namespace")
    if namespace == PRODUCTION_NAMESPACE and manifest.get("test_only") is not False:
        raise ArtifactMismatch(f"{cache_path}: production release is marked test_only")
    if expected_engine_hash is not None:
        actual_engine_hash = manifest.get("engine", {}).get("export_hash")
        if actual_engine_hash != expected_engine_hash:
            raise ArtifactMismatch(f"{cache_path}: engine export hash mismatch")
    core = {key: value for key, value in manifest.items() if key != "dataset_id"}
    computed_dataset_id = sha256_bytes(canonical_json_bytes(core))
    if manifest.get("dataset_id") != computed_dataset_id:
        raise ArtifactMismatch(f"{cache_path}: dataset ID does not match manifest content")
    if expected_dataset_id is not None and manifest.get("dataset_id") != expected_dataset_id:
        raise ArtifactMismatch(f"{cache_path}: dataset ID mismatch")

    files = manifest.get("files", {})
    for filename in ("face_vectors.npy", "face_index.npy", "face_audit.jsonl"):
        file_path = cache_path / filename
        if not file_path.is_file():
            raise ArtifactMismatch(f"{cache_path}: missing {filename}")
        if sha256_file(file_path) != files.get(filename):
            raise ArtifactMismatch(f"{cache_path}: {filename} checksum mismatch")

    vectors = np.load(cache_path / "face_vectors.npy", mmap_mode="r", allow_pickle=False)
    index = np.load(cache_path / "face_index.npy", mmap_mode="r", allow_pickle=False)
    if vectors.dtype != np.dtype("<f2"):
        raise ArtifactMismatch(f"{cache_path}: vectors must be little-endian float16")
    if index.dtype != np.dtype("<i8"):
        raise ArtifactMismatch(f"{cache_path}: index must be little-endian int64")
    shape = tuple(int(value) for value in manifest["shape"])
    if vectors.shape != shape:
        raise ArtifactMismatch(f"{cache_path}: vector shape mismatch")
    if int(manifest.get("serving", {}).get("dim", -1)) != vectors.shape[1]:
        raise ArtifactMismatch(f"{cache_path}: serving dimension does not match vectors")
    if manifest.get("serving", {}).get("dtype") != "float16":
        raise ArtifactMismatch(f"{cache_path}: serving dtype must be float16")
    if index.shape != tuple(int(value) for value in manifest["face_index_shape"]):
        raise ArtifactMismatch(f"{cache_path}: index shape mismatch")
    if index.ndim != 2 or index.shape[1] != 3:
        raise ArtifactMismatch(f"{cache_path}: index must have three columns")
    keys = [(int(row[0]), int(row[1])) for row in index]
    if keys != sorted(keys) or len(set(keys)) != len(keys):
        raise ArtifactMismatch(f"{cache_path}: index keys are not sorted and unique")
    if len(keys) != int(manifest["counts"]["required_faces"]):
        raise ArtifactMismatch(f"{cache_path}: required face count mismatch")
    if any(int(row[2]) < 0 or int(row[2]) >= vectors.shape[0] for row in index):
        raise ArtifactMismatch(f"{cache_path}: index row is outside the vector matrix")
    if [list(key) for key in keys] != manifest.get("face_keys"):
        raise ArtifactMismatch(f"{cache_path}: manifest face key order mismatch")
    dense = np.asarray(vectors)
    if not np.all(np.isfinite(dense.astype(np.float32))):
        raise ArtifactMismatch(f"{cache_path}: vectors contain non-finite values")
    if np.any(np.linalg.norm(dense.astype(np.float64), axis=1) == 0.0):
        raise ArtifactMismatch(f"{cache_path}: vectors contain an all-zero row")
    return ReleaseCache(path=cache_path, manifest=manifest, vectors=vectors, index=index)


def verify_release(
    path: Path | str,
    *,
    expected_engine_hash: str | None = None,
    expected_dataset_id: str | None = None,
) -> dict[str, Any]:
    cache = open_cache(
        path,
        expected_engine_hash=expected_engine_hash,
        expected_dataset_id=expected_dataset_id,
        require_production=True,
    )
    return {
        "schema_version": cache.manifest["schema_version"],
        "namespace": cache.manifest["namespace"],
        "dataset_id": cache.dataset_id,
        "engine_export_hash": cache.manifest["engine"]["export_hash"],
        "rules_cutoff": cache.manifest["engine"]["rules_cutoff"],
        "recipe": cache.manifest["recipe"],
        "shape": list(cache.vectors.shape),
        "face_index_shape": list(cache.index.shape),
        "counts": cache.manifest["counts"],
        "dtype": str(cache.vectors.dtype),
    }
