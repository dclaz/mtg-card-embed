"""Deterministic, CPU-only ``test_only`` encoder."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any, Iterable, Sequence

import numpy as np

from .canonical import canonical_json_bytes, sha256_bytes
from .errors import ValidationError

TEST_ONLY_BACKEND = "test_only"
TEST_ONLY_ALGORITHM = "sha256-char3-ngram-v1"
DEFAULT_WIDTH = 64


@dataclass(frozen=True)
class EncoderConfig:
    backend: str = TEST_ONLY_BACKEND
    algorithm: str = TEST_ONLY_ALGORITHM
    width: int = DEFAULT_WIDTH
    normalize: bool = True
    test_only: bool = True

    def __post_init__(self) -> None:
        if self.backend != TEST_ONLY_BACKEND:
            raise ValidationError("Phase 0 only implements the test_only backend")
        if self.test_only is not True:
            raise ValidationError("test encoder must be explicitly marked test_only")
        if self.width <= 0:
            raise ValidationError("encoder width must be positive")

    def to_dict(self) -> dict[str, Any]:
        return {
            "backend": self.backend,
            "algorithm": self.algorithm,
            "width": self.width,
            "normalize": self.normalize,
            "test_only": self.test_only,
        }

    @property
    def config_hash(self) -> str:
        return sha256_bytes(canonical_json_bytes(self.to_dict()))

    def manifest(self) -> dict[str, Any]:
        return {
            "encoder_id": f"{self.backend}.{self.algorithm}.{self.width}d",
            "config": self.to_dict(),
            "config_hash": self.config_hash,
            "test_only": True,
        }


@dataclass(frozen=True)
class EncodedRows:
    row_indices: tuple[int, ...]
    vectors: np.ndarray

    def __post_init__(self) -> None:
        expected = (len(self.row_indices), self.vectors.shape[1] if self.vectors.ndim == 2 else -1)
        if self.vectors.shape != expected:
            raise ValidationError(
                f"encoded shape {self.vectors.shape} does not match row indices {expected}"
            )

    def by_row_index(self) -> dict[int, np.ndarray]:
        return {
            row_index: self.vectors[index]
            for index, row_index in enumerate(self.row_indices)
        }


def _domain(config: EncoderConfig) -> bytes:
    return b"card_embeddings/test_only/encoder/v1\x00" + canonical_json_bytes(
        config.to_dict()
    ) + b"\x00"


def encode_bytes(data: bytes, config: EncoderConfig) -> np.ndarray:
    """Encode exact effective input bytes into a deterministic finite vector."""
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("encode_bytes requires bytes")
    payload = bytes(data)
    if not payload:
        raise ValidationError("refusing to encode empty effective input bytes")

    domain = _domain(config)
    vector = np.zeros(config.width, dtype=np.float64)

    # Character trigram random indexing makes similar byte strings similar while
    # remaining fully deterministic. No Python hash() or RNG is involved.
    if len(payload) < 3:
        grams = [payload]
    else:
        grams = [payload[start : start + 3] for start in range(len(payload) - 2)]
    for gram in grams:
        digest = hashlib.sha256(
            domain + b"gram\x00" + len(gram).to_bytes(4, "big") + gram
        ).digest()
        index = int.from_bytes(digest[:4], "big") % config.width
        vector[index] += 1.0 if digest[4] & 1 else -1.0

    # A whole-input term guarantees that every byte participates and makes it
    # impossible for a constant-zero vector to slip through on tiny inputs.
    seed = hashlib.sha256(domain + b"seed\x00" + payload).digest()
    for index in range(config.width):
        expanded = hashlib.sha256(seed + index.to_bytes(4, "big")).digest()
        noise = int.from_bytes(expanded[:4], "big") / 0xFFFFFFFF - 0.5
        vector[index] += noise * 0.05

    norm = float(np.linalg.norm(vector))
    if not np.isfinite(norm) or norm == 0.0:
        vector[0] = 1.0
        norm = 1.0
    if config.normalize:
        vector = vector / norm
    result = vector.astype(np.float32)
    if result.shape != (config.width,):
        raise ValidationError("test encoder produced the wrong width")
    if not np.all(np.isfinite(result)):
        raise ValidationError("test encoder produced non-finite values")
    if not np.any(result != 0):
        raise ValidationError("test encoder produced an all-zero vector")
    return result


def encode_rows(
    rows: Sequence[dict[str, Any]],
    config: EncoderConfig,
    *,
    batch_size: int = 4,
) -> EncodedRows:
    """Encode rows in batches while preserving the caller's explicit row indices."""
    if batch_size <= 0:
        raise ValidationError("batch_size must be positive")
    row_indices = [int(row["row_index"]) for row in rows]
    if len(set(row_indices)) != len(row_indices):
        raise ValidationError("duplicate row_index in encode batch")
    vectors: list[np.ndarray] = []
    for start in range(0, len(rows), batch_size):
        batch = rows[start : start + batch_size]
        for row in batch:
            data = row.get("effective_bytes")
            if data is None:
                document = row.get("document")
                if not isinstance(document, str):
                    raise ValidationError("encode row requires effective_bytes or document")
                data = document.encode("utf-8")
            vectors.append(encode_bytes(bytes(data), config))
    if not vectors:
        return EncodedRows(row_indices=tuple(), vectors=np.zeros((0, config.width), np.float32))
    return EncodedRows(
        row_indices=tuple(row_indices),
        vectors=np.stack(vectors).astype(np.float32, copy=False),
    )


def encode_inventory(
    inventory: Sequence[dict[str, Any]],
    config: EncoderConfig,
    *,
    batch_size: int = 4,
) -> EncodedRows:
    rows: list[dict[str, Any]] = []
    for item in inventory:
        document = item["document"]
        rows.append(
            {
                "row_index": int(item["row_index"]),
                "effective_bytes": document.encode("utf-8"),
            }
        )
    return encode_rows(rows, config, batch_size=batch_size)


def vector_bytes(vectors: np.ndarray) -> bytes:
    """Canonical little-endian float32 bytes used for shard checksums."""
    array = np.ascontiguousarray(vectors, dtype="<f4")
    return array.tobytes(order="C")


def verify_vector_matrix(vectors: np.ndarray, width: int) -> None:
    if vectors.ndim != 2 or vectors.shape[1] != width:
        raise ValidationError(f"expected vector matrix with width {width}")
    if not np.all(np.isfinite(vectors)):
        raise ValidationError("vector matrix contains non-finite values")
    if np.any(np.linalg.norm(vectors.astype(np.float64), axis=1) == 0.0):
        raise ValidationError("vector matrix contains an all-zero row")
