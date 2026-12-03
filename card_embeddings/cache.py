"""Atomic test-only shard staging, resume, publication, and fixture lookup."""

from __future__ import annotations

import io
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
    load_json,
    sha256_bytes,
    sha256_file,
)
from .encoder import (
    EncoderConfig,
    TEST_ONLY_ALGORITHM,
    TEST_ONLY_BACKEND,
    encode_inventory,
    vector_bytes,
    verify_vector_matrix,
)
from .errors import ArtifactMismatch, Phase0Unavailable, SimulatedInterruption, TestArtifactRejected, ValidationError
from .fixtures import (
    FIXTURE_NAMESPACE,
    PRODUCTION_NAMESPACE,
    PRODUCTION_PROVENANCE,
    TEST_ONLY_PROVENANCE,
    face_key_string,
)

SHARD_SCHEMA = "card_embeddings.test_shard/1.0"
CACHE_SCHEMA = "card_embeddings.fixture_cache/1.0"
DTYPE = "<f4"


def inventory_digest(inventory: Sequence[dict[str, Any]]) -> str:
    return sha256_bytes(canonical_json_bytes(_inventory_binding(inventory)))


def _inventory_binding(inventory: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "row_index": int(item["row_index"]),
            "face_key": str(item["face_key"]),
            "document_sha256": str(item["document_sha256"]),
            "effective_bytes_sha256": str(item["effective_bytes_sha256"]),
            "effective_input_bytes": int(item["effective_input_bytes"]),
        }
        for item in inventory
    ]


def _chunk_inventory(
    inventory: Sequence[dict[str, Any]], shard_size: int
) -> list[list[dict[str, Any]]]:
    if shard_size <= 0:
        raise ValidationError("shard_size must be positive")
    return [list(inventory[start : start + shard_size]) for start in range(0, len(inventory), shard_size)]


def _expected_inputs(items: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "row_index": int(item["row_index"]),
            "face_key": str(item["face_key"]),
            "document_sha256": str(item["document_sha256"]),
            "effective_bytes_sha256": str(item["effective_bytes_sha256"]),
            "effective_input_bytes": int(item["effective_input_bytes"]),
        }
        for item in items
    ]


def _expected_shard_manifest(
    *,
    shard_index: int,
    items: Sequence[dict[str, Any]],
    config: EncoderConfig,
    total_inventory_sha256: str,
    content_sha256: str,
    content_bytes: int,
) -> dict[str, Any]:
    expected_inputs = _expected_inputs(items)
    return {
        "schema_version": SHARD_SCHEMA,
        "namespace": FIXTURE_NAMESPACE,
        "provenance": TEST_ONLY_PROVENANCE,
        "shard_index": shard_index,
        "encoder": config.manifest(),
        "width": config.width,
        "dtype": DTYPE,
        "rows": len(items),
        "expected_row_indices": [int(item["row_index"]) for item in items],
        "inputs": expected_inputs,
        "input_binding_sha256": sha256_bytes(canonical_json_bytes(expected_inputs)),
        "inventory_sha256": total_inventory_sha256,
        "content_sha256": content_sha256,
        "content_bytes": content_bytes,
        "test_only": True,
    }


def _write_stage(
    *,
    stage_dir: Path,
    shard_index: int,
    items: Sequence[dict[str, Any]],
    encoded_vectors: np.ndarray,
    config: EncoderConfig,
    total_inventory_sha256: str,
) -> dict[str, Any]:
    stage_dir.mkdir(parents=True, exist_ok=False)
    payload = vector_bytes(encoded_vectors)
    manifest = _expected_shard_manifest(
        shard_index=shard_index,
        items=items,
        config=config,
        total_inventory_sha256=total_inventory_sha256,
        content_sha256=sha256_bytes(payload),
        content_bytes=len(payload),
    )
    atomic_write_bytes(stage_dir / "vectors.f32", payload)
    atomic_write_json(stage_dir / "manifest.json", manifest)
    return manifest


def _validate_shard(
    shard_dir: Path,
    *,
    shard_index: int,
    items: Sequence[dict[str, Any]],
    config: EncoderConfig,
    total_inventory_sha256: str,
) -> dict[str, Any]:
    manifest_path = shard_dir / "manifest.json"
    vectors_path = shard_dir / "vectors.f32"
    if not manifest_path.is_file() or not vectors_path.is_file():
        raise ArtifactMismatch(f"{shard_dir}: shard is incomplete")
    try:
        manifest = load_json(manifest_path)
    except Exception as exc:  # noqa: BLE001 - invalid JSON is a shard mismatch
        raise ArtifactMismatch(f"{shard_dir}: invalid shard manifest: {exc}") from exc
    if not isinstance(manifest, dict):
        raise ArtifactMismatch(f"{shard_dir}: shard manifest is not an object")

    if manifest.get("schema_version") != SHARD_SCHEMA:
        raise ArtifactMismatch(f"{shard_dir}: wrong shard schema")
    if manifest.get("namespace") != FIXTURE_NAMESPACE:
        raise ArtifactMismatch(f"{shard_dir}: wrong namespace")
    if manifest.get("provenance") != TEST_ONLY_PROVENANCE or manifest.get("test_only") is not True:
        raise ArtifactMismatch(f"{shard_dir}: shard is not test_only fixture data")
    if manifest.get("encoder", {}).get("config_hash") != config.config_hash:
        raise ArtifactMismatch(f"{shard_dir}: encoder configuration hash mismatch")
    if manifest.get("encoder", {}).get("test_only") is not True:
        raise ArtifactMismatch(f"{shard_dir}: encoder manifest is not test_only")
    if manifest.get("width") != config.width or manifest.get("dtype") != DTYPE:
        raise ArtifactMismatch(f"{shard_dir}: width/dtype mismatch")
    if manifest.get("shard_index") != shard_index:
        raise ArtifactMismatch(f"{shard_dir}: shard index mismatch")
    if manifest.get("rows") != len(items):
        raise ArtifactMismatch(f"{shard_dir}: row count mismatch")
    if manifest.get("inventory_sha256") != total_inventory_sha256:
        raise ArtifactMismatch(f"{shard_dir}: inventory hash mismatch")

    expected_inputs = _expected_inputs(items)
    if manifest.get("expected_row_indices") != [int(item["row_index"]) for item in items]:
        raise ArtifactMismatch(f"{shard_dir}: expected row indices mismatch")
    if manifest.get("inputs") != expected_inputs:
        raise ArtifactMismatch(f"{shard_dir}: input binding mismatch")
    if manifest.get("input_binding_sha256") != sha256_bytes(
        canonical_json_bytes(expected_inputs)
    ):
        raise ArtifactMismatch(f"{shard_dir}: input binding checksum mismatch")

    payload = vectors_path.read_bytes()
    if manifest.get("content_bytes") != len(payload):
        raise ArtifactMismatch(f"{shard_dir}: content length mismatch")
    if manifest.get("content_sha256") != sha256_bytes(payload):
        raise ArtifactMismatch(f"{shard_dir}: content checksum mismatch")
    expected_size = len(items) * config.width * 4
    if len(payload) != expected_size:
        raise ArtifactMismatch(f"{shard_dir}: vector byte length mismatch")
    vectors = np.frombuffer(payload, dtype=DTYPE).reshape(len(items), config.width)
    if not np.all(np.isfinite(vectors)):
        raise ArtifactMismatch(f"{shard_dir}: non-finite vector")
    if np.any(np.linalg.norm(vectors.astype(np.float64), axis=1) == 0.0):
        raise ArtifactMismatch(f"{shard_dir}: all-zero vector row")
    return manifest


def _scan_staged_shards(stage_root: Path) -> dict[int, list[Path]]:
    found: dict[int, list[Path]] = {}
    if not stage_root.is_dir():
        return found
    for path in stage_root.iterdir():
        if not path.is_dir() or not path.name.startswith("shard-"):
            continue
        manifest_path = path / "manifest.json"
        index: int | None = None
        if manifest_path.is_file():
            try:
                index = int(load_json(manifest_path)["shard_index"])
            except Exception:  # noqa: BLE001 - malformed stage is still stale
                index = None
        if index is None:
            try:
                index = int(path.name.split("-")[1])
            except (IndexError, ValueError):
                continue
        found.setdefault(index, []).append(path)
    return found


def _quarantine(shard_dir: Path, quarantine_root: Path) -> Path:
    quarantine_root.mkdir(parents=True, exist_ok=True)
    destination = quarantine_root / f"{shard_dir.name}-{uuid.uuid4().hex}"
    os.replace(shard_dir, destination)
    return destination


def encode_fixture_cache(
    *,
    cache_dir: Path | str,
    inventory: Sequence[dict[str, Any]],
    config: EncoderConfig,
    shard_size: int = 4,
    interrupt_after_commit: int | None = None,
    batch_size: int = 4,
) -> dict[str, Any]:
    """Stage, validate, and atomically commit fixture shards with resume support."""
    if config.test_only is not True:
        raise ValidationError("fixture cache requires a test_only encoder")
    cache_path = Path(cache_dir)
    committed_root = cache_path / "committed"
    staging_root = cache_path / "staging"
    quarantine_root = cache_path / "quarantine"
    committed_root.mkdir(parents=True, exist_ok=True)
    staging_root.mkdir(parents=True, exist_ok=True)

    inventory = list(inventory)
    if not inventory:
        raise ValidationError("cannot encode an empty inventory")
    expected_indices = [int(item["row_index"]) for item in inventory]
    if expected_indices != list(range(len(inventory))):
        raise ValidationError("fixture inventory row indices must be contiguous from zero")

    total_inventory_sha256 = inventory_digest(inventory)
    shards = _chunk_inventory(inventory, shard_size)
    staged_before = _scan_staged_shards(staging_root)
    reused: list[int] = []
    rebuilt: list[int] = []
    rejected: list[dict[str, Any]] = []
    committed_this_run = 0

    for shard_index, items in enumerate(shards):
        shard_name = f"shard-{shard_index:06d}"
        committed_dir = committed_root / shard_name
        if committed_dir.exists():
            try:
                _validate_shard(
                    committed_dir,
                    shard_index=shard_index,
                    items=items,
                    config=config,
                    total_inventory_sha256=total_inventory_sha256,
                )
                reused.append(shard_index)
                continue
            except ArtifactMismatch as exc:
                rejected.append({"shard_index": shard_index, "reason": str(exc)})
                _quarantine(committed_dir, quarantine_root)

        encoded = encode_inventory(items, config, batch_size=batch_size)
        verify_vector_matrix(encoded.vectors, config.width)
        stage_dir = staging_root / f"{shard_name}-{uuid.uuid4().hex}"
        manifest = _write_stage(
            stage_dir=stage_dir,
            shard_index=shard_index,
            items=items,
            encoded_vectors=encoded.vectors,
            config=config,
            total_inventory_sha256=total_inventory_sha256,
        )
        _validate_shard(
            stage_dir,
            shard_index=shard_index,
            items=items,
            config=config,
            total_inventory_sha256=total_inventory_sha256,
        )

        if (
            interrupt_after_commit is not None
            and committed_this_run >= interrupt_after_commit
        ):
            report = {
                "schema_version": "card_embeddings.encode_interrupt/1.0",
                "reason": "test hook: staged shard left uncommitted",
                "committed_this_run": committed_this_run,
                "staged_shard_index": shard_index,
                "staged_shard": stage_dir.name,
                "reused_shards": reused,
                "rebuilt_shards": rebuilt,
                "rejected_shards": rejected,
            }
            atomic_write_json(cache_path / "interrupt_report.json", report)
            raise SimulatedInterruption(report["reason"])

        os.replace(stage_dir, committed_dir)
        committed_this_run += 1
        rebuilt.append(shard_index)

    # Staged directories are never input to a later run; they are discarded only
    # after every expected shard has a valid committed copy.
    ignored_staged = sorted(staged_before)
    for paths in staged_before.values():
        for path in paths:
            if path.exists():
                shutil.rmtree(path)

    report = {
        "schema_version": "card_embeddings.encode_report/1.0",
        "namespace": FIXTURE_NAMESPACE,
        "provenance": TEST_ONLY_PROVENANCE,
        "test_only": True,
        "encoder": config.manifest(),
        "width": config.width,
        "shard_size": shard_size,
        "inventory_sha256": total_inventory_sha256,
        "expected_row_indices": expected_indices,
        "shard_count": len(shards),
        "reused_shards": reused,
        "rebuilt_shards": rebuilt,
        "rejected_shards": rejected,
        "staged_ignored_shards": ignored_staged,
    }
    atomic_write_json(cache_path / "encode_report.json", report)
    return report


def _validated_committed_shards(
    *,
    cache_dir: Path | str,
    inventory: Sequence[dict[str, Any]],
    config: EncoderConfig,
    shard_size: int,
) -> tuple[list[dict[str, Any]], list[np.ndarray]]:
    cache_path = Path(cache_dir)
    total_inventory_sha256 = inventory_digest(inventory)
    shards = _chunk_inventory(inventory, shard_size)
    manifests: list[dict[str, Any]] = []
    arrays: list[np.ndarray] = []
    for shard_index, items in enumerate(shards):
        shard_dir = cache_path / "committed" / f"shard-{shard_index:06d}"
        manifest = _validate_shard(
            shard_dir,
            shard_index=shard_index,
            items=items,
            config=config,
            total_inventory_sha256=total_inventory_sha256,
        )
        payload = (shard_dir / "vectors.f32").read_bytes()
        arrays.append(np.frombuffer(payload, dtype=DTYPE).reshape(len(items), config.width))
        manifests.append(manifest)
    return manifests, arrays


def _npy_bytes(vectors: np.ndarray) -> bytes:
    buffer = io.BytesIO()
    np.save(buffer, np.ascontiguousarray(vectors, dtype="<f4"), allow_pickle=False)
    return buffer.getvalue()


def publish_test_cache(
    *,
    cache_dir: Path | str,
    out_dir: Path | str,
    inventory: Sequence[dict[str, Any]],
    config: EncoderConfig,
    shard_size: int = 4,
) -> dict[str, Any]:
    """Validate every shard, then atomically publish a fixture-namespace cache."""
    if config.test_only is not True:
        raise ValidationError("test publication requires a test_only encoder")
    destination = Path(out_dir)
    if destination.exists():
        raise ValidationError(f"refusing to overwrite published cache: {destination}")

    manifests, arrays = _validated_committed_shards(
        cache_dir=cache_dir,
        inventory=inventory,
        config=config,
        shard_size=shard_size,
    )
    all_vectors = np.concatenate(arrays, axis=0) if arrays else np.zeros((0, config.width))
    # Reorder defensively by explicit row_index rather than shard adjacency.
    order = [int(item["row_index"]) for item in inventory]
    by_row = {row: all_vectors[index] for index, row in enumerate(order)}
    vectors = np.stack([by_row[row] for row in sorted(by_row)]).astype("<f4", copy=False)
    verify_vector_matrix(vectors, config.width)

    face_index = [
        {
            "face_key": str(item["face_key"]),
            "row_index": int(item["row_index"]),
            "key": item["key"],
            "document_sha256": str(item["document_sha256"]),
            "effective_bytes_sha256": str(item["effective_bytes_sha256"]),
        }
        for item in sorted(inventory, key=lambda item: int(item["row_index"]))
    ]

    temporary = destination.parent / f".{destination.name}.tmp-{uuid.uuid4().hex}"
    temporary.mkdir(parents=True, exist_ok=False)
    try:
        vectors_payload = _npy_bytes(vectors)
        index_payload = canonical_json_bytes(face_index) + b"\n"
        atomic_write_bytes(temporary / "face_vectors.npy", vectors_payload)
        atomic_write_bytes(temporary / "face_index.json", index_payload)
        manifest = {
            "schema_version": CACHE_SCHEMA,
            "namespace": FIXTURE_NAMESPACE,
            "provenance": TEST_ONLY_PROVENANCE,
            "test_only": True,
            "encoder": config.manifest(),
            "inventory_sha256": inventory_digest(inventory),
            "width": config.width,
            "dtype": DTYPE,
            "shape": [int(vectors.shape[0]), int(vectors.shape[1])],
            "face_keys": [item["face_key"] for item in face_index],
            "vectors_file": "face_vectors.npy",
            "vectors_sha256": sha256_bytes(vectors_payload),
            "index_file": "face_index.json",
            "index_sha256": sha256_bytes(index_payload),
            "shards": [
                {
                    "shard_index": shard_index,
                    "content_sha256": item["content_sha256"],
                    "manifest_sha256": sha256_bytes(canonical_json_bytes(item)),
                }
                for shard_index, item in enumerate(manifests)
            ],
        }
        atomic_write_json(temporary / "manifest.json", manifest)
        os.replace(temporary, destination)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    return manifest


def _committed_manifests(cache_dir: Path | str) -> list[dict[str, Any]]:
    manifests: list[dict[str, Any]] = []
    root_manifest = Path(cache_dir) / "manifest.json"
    if root_manifest.is_file():
        manifests.append(load_json(root_manifest))
    committed_root = Path(cache_dir) / "committed"
    if committed_root.is_dir():
        for shard_dir in sorted(committed_root.iterdir()):
            manifest_path = shard_dir / "manifest.json"
            if manifest_path.is_file():
                manifests.append(load_json(manifest_path))
    return manifests


def publish_production(cache_dir: Path | str, out_dir: Path | str) -> dict[str, Any]:
    """Production publication entry point. Phase 0 rejects all test artefacts."""
    manifests = _committed_manifests(cache_dir)
    if not manifests:
        raise ArtifactMismatch("no cache or committed shard manifest found")
    if any(
        manifest.get("test_only") is True
        or manifest.get("provenance") == TEST_ONLY_PROVENANCE
        or manifest.get("namespace") != PRODUCTION_NAMESPACE
        or manifest.get("provenance") != PRODUCTION_PROVENANCE
        for manifest in manifests
    ):
        raise TestArtifactRejected(
            "production publication rejected test_only fixture artefacts before writing"
        )
    raise Phase0Unavailable("production publication is outside Phase 0")


def publish_cache(
    *,
    cache_dir: Path | str,
    out_dir: Path | str,
    namespace: str,
    inventory: Sequence[dict[str, Any]] | None = None,
    config: EncoderConfig | None = None,
    shard_size: int = 4,
) -> dict[str, Any]:
    if namespace == "test":
        if inventory is None or config is None:
            raise ValidationError("test publication requires inventory and encoder config")
        return publish_test_cache(
            cache_dir=cache_dir,
            out_dir=out_dir,
            inventory=inventory,
            config=config,
            shard_size=shard_size,
        )
    if namespace == "production":
        return publish_production(cache_dir, out_dir)
    raise ValidationError(f"unknown publication namespace: {namespace}")


class TestCache:
    def __init__(
        self,
        *,
        path: Path,
        manifest: dict[str, Any],
        vectors: np.ndarray,
        index: list[dict[str, Any]],
    ) -> None:
        self.path = path
        self.manifest = manifest
        self.vectors = vectors
        self.index = index
        self._key_to_row = {str(item["face_key"]): int(item["row_index"]) for item in index}

    def lookup_face_keys(self, face_keys: Sequence[str | dict[str, Any]]) -> np.ndarray:
        keys = [key if isinstance(key, str) else face_key_string(key) for key in face_keys]
        missing = [key for key in keys if key not in self._key_to_row]
        if missing:
            raise ArtifactMismatch(f"unknown face key(s): {missing[:5]}")
        if not keys:
            return np.zeros((0, self.vectors.shape[1]), dtype="<f4")
        rows = [self._key_to_row[key] for key in keys]
        return np.stack([self.vectors[row] for row in rows]).astype("<f4", copy=False)


def open_test_cache(path: Path | str) -> TestCache:
    cache_path = Path(path)
    manifest_path = cache_path / "manifest.json"
    if not manifest_path.is_file():
        raise ArtifactMismatch(f"{cache_path}: missing cache manifest")
    manifest = load_json(manifest_path)
    if manifest.get("schema_version") != CACHE_SCHEMA:
        raise ArtifactMismatch(f"{cache_path}: unsupported cache schema")
    if manifest.get("namespace") != FIXTURE_NAMESPACE:
        raise ArtifactMismatch(f"{cache_path}: not a fixture-namespace cache")
    if manifest.get("provenance") != TEST_ONLY_PROVENANCE or manifest.get("test_only") is not True:
        raise ArtifactMismatch(f"{cache_path}: cache is not marked test_only")
    if manifest.get("encoder", {}).get("test_only") is not True:
        raise ArtifactMismatch(f"{cache_path}: encoder is not marked test_only")
    if manifest.get("encoder", {}).get("config", {}).get("backend") != TEST_ONLY_BACKEND:
        raise ArtifactMismatch(f"{cache_path}: unexpected encoder backend")
    if manifest.get("encoder", {}).get("config", {}).get("algorithm") != TEST_ONLY_ALGORITHM:
        raise ArtifactMismatch(f"{cache_path}: unexpected encoder algorithm")

    vectors_path = cache_path / str(manifest["vectors_file"])
    index_path = cache_path / str(manifest["index_file"])
    if sha256_file(vectors_path) != manifest.get("vectors_sha256"):
        raise ArtifactMismatch(f"{cache_path}: vector file checksum mismatch")
    if sha256_file(index_path) != manifest.get("index_sha256"):
        raise ArtifactMismatch(f"{cache_path}: index file checksum mismatch")
    vectors = np.load(vectors_path, mmap_mode="r", allow_pickle=False)
    expected_shape = tuple(int(value) for value in manifest["shape"])
    if vectors.shape != expected_shape or vectors.dtype != np.dtype(DTYPE):
        raise ArtifactMismatch(f"{cache_path}: shape/dtype mismatch")
    verify_vector_matrix(np.asarray(vectors), int(manifest["width"]))
    index = load_json(index_path)
    rows = [int(item["row_index"]) for item in index]
    if rows != list(range(len(index))):
        raise ArtifactMismatch(f"{cache_path}: index row order is not contiguous")
    keys = [str(item["face_key"]) for item in index]
    if len(set(keys)) != len(keys):
        raise ArtifactMismatch(f"{cache_path}: duplicate face keys in index")
    return TestCache(path=cache_path, manifest=manifest, vectors=vectors, index=index)


def verify_test_cache(path: Path | str) -> dict[str, Any]:
    cache = open_test_cache(path)
    return {
        "schema_version": cache.manifest["schema_version"],
        "namespace": cache.manifest["namespace"],
        "provenance": cache.manifest["provenance"],
        "test_only": cache.manifest["test_only"],
        "width": cache.manifest["width"],
        "shape": list(cache.manifest["shape"]),
        "face_count": len(cache.index),
        "vectors_sha256": cache.manifest["vectors_sha256"],
        "index_sha256": cache.manifest["index_sha256"],
    }
