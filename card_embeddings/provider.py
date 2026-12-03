"""Hosted provider integration with an explicit, persistent spend ledger.

Only the direct Voyage embeddings route is implemented.  There is no automatic
provider or route fallback.  Live requests require an explicit enable flag, an
API key in the environment, and token/cost ceilings supplied by the caller.
"""

from __future__ import annotations

import json
import math
import os
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Sequence

import numpy as np

from .canonical import (
    canonical_json_bytes,
    load_jsonl,
    sha256_bytes,
    sha256_text,
)
from .errors import CardEmbeddingsError, ValidationError
from .encoder import verify_vector_matrix

VOYAGE_ENDPOINT = "https://api.voyageai.com/v1/embeddings"
VOYAGE_MODEL = "voyage-4-large"
DEFAULT_WIDTH = 512
MAX_INPUT_BYTES = 120_000


class BudgetExceeded(CardEmbeddingsError):
    """A request would exceed the caller-declared token or cost ceiling."""


class ProviderTransientError(CardEmbeddingsError):
    """A retryable provider failure; a retry is a new budgeted attempt."""


class ProviderPermanentError(CardEmbeddingsError):
    """A non-retryable provider failure."""


class ProviderResponseError(CardEmbeddingsError):
    """A response was malformed, misindexed, or numerically invalid."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def estimate_tokens(texts: Sequence[str]) -> int:
    """Conservative pre-request token estimate (at most three UTF-8 bytes/token)."""
    total = 0
    for text in texts:
        raw = str(text).encode("utf-8")
        total += max(1, math.ceil(len(raw) / 3)) + 2
    return total


@dataclass(frozen=True)
class VoyageConfig:
    model: str = VOYAGE_MODEL
    width: int = DEFAULT_WIDTH
    input_type: str | None = None
    truncation: bool = False
    output_dtype: str = "float"
    batch_size: int = 8
    timeout_seconds: float = 60.0
    endpoint: str = VOYAGE_ENDPOINT
    route: str = "direct"
    wrapper: str = "symmetric-v1"
    price_per_million_tokens: float = 0.12

    def __post_init__(self) -> None:
        if self.price_per_million_tokens < 0:
            raise ValidationError("Voyage price cannot be negative")
        if not self.model.strip():
            raise ValidationError("Voyage model must be explicit")
        if self.width <= 0:
            raise ValidationError("Voyage width must be positive")
        if self.input_type is not None:
            raise ValidationError("the symmetric card screen requires input_type=null")
        if self.truncation is not False:
            raise ValidationError("Voyage truncation must be explicitly disabled")
        if self.output_dtype != "float":
            raise ValidationError("Voyage output_dtype must be 'float'")
        if self.batch_size <= 0:
            raise ValidationError("batch_size must be positive")
        if self.route != "direct":
            raise ValidationError("only the direct Voyage route is supported")

    def to_dict(self) -> dict[str, Any]:
        return {
            "backend": "voyage",
            "route": self.route,
            "endpoint": self.endpoint,
            "model": self.model,
            "width": self.width,
            "input_type": self.input_type,
            "truncation": self.truncation,
            "output_dtype": self.output_dtype,
            "batch_size": self.batch_size,
            "wrapper": self.wrapper,
            "price_per_million_tokens": self.price_per_million_tokens,
            "test_only": False,
        }

    @property
    def config_hash(self) -> str:
        return sha256_bytes(canonical_json_bytes(self.to_dict()))

    def manifest(self) -> dict[str, Any]:
        return {
            "encoder_id": f"voyage.{self.model}.{self.width}d.{self.wrapper}",
            "config": self.to_dict(),
            "config_hash": self.config_hash,
            "test_only": False,
        }


OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/embeddings"


@dataclass(frozen=True)
class OpenRouterConfig:
    model: str
    width: int
    batch_size: int = 32
    timeout_seconds: float = 120.0
    endpoint: str = OPENROUTER_ENDPOINT
    route: str = "openrouter"
    wrapper: str = "symmetric-v1"
    encoding_format: str = "float"
    price_per_million_tokens: float = 0.0
    request_dimensions: bool = True
    provider_only: tuple[str, ...] | None = None
    allow_fallbacks: bool = True

    def __post_init__(self) -> None:
        if not self.model.strip():
            raise ValidationError("OpenRouter model must be explicit")
        if self.width <= 0:
            raise ValidationError("OpenRouter width must be positive")
        if self.batch_size <= 0:
            raise ValidationError("batch_size must be positive")
        if self.route != "openrouter":
            raise ValidationError("only the OpenRouter route is supported in this adapter")
        if self.encoding_format not in {"float", "base64"}:
            raise ValidationError("unsupported OpenRouter encoding_format")
        if self.price_per_million_tokens < 0:
            raise ValidationError("OpenRouter price cannot be negative")
        if self.provider_only is not None:
            if not self.provider_only or any(not str(name).strip() for name in self.provider_only):
                raise ValidationError("provider_only must be a non-empty provider list")

    def to_dict(self) -> dict[str, Any]:
        return {
            "backend": "openrouter",
            "route": self.route,
            "endpoint": self.endpoint,
            "model": self.model,
            "width": self.width,
            "batch_size": self.batch_size,
            "encoding_format": self.encoding_format,
            "request_dimensions": self.request_dimensions,
            "provider_only": list(self.provider_only) if self.provider_only else None,
            "allow_fallbacks": self.allow_fallbacks,
            "wrapper": self.wrapper,
            "price_per_million_tokens": self.price_per_million_tokens,
            "test_only": False,
        }

    @property
    def config_hash(self) -> str:
        return sha256_bytes(canonical_json_bytes(self.to_dict()))

    def manifest(self) -> dict[str, Any]:
        return {
            "encoder_id": f"openrouter.{self.model}.{self.width}d.{self.wrapper}",
            "config": self.to_dict(),
            "config_hash": self.config_hash,
            "test_only": False,
        }


@dataclass(frozen=True)
class SpendCeiling:
    max_tokens: int
    max_cost_usd: float
    usd_per_million_tokens: float

    def __post_init__(self) -> None:
        if self.max_tokens <= 0:
            raise ValidationError("max_tokens must be positive")
        if self.max_cost_usd <= 0:
            raise ValidationError("max_cost_usd must be positive")
        if self.usd_per_million_tokens < 0:
            raise ValidationError("usd_per_million_tokens cannot be negative")

    def cost_for(self, tokens: int, usd_per_million_tokens: float | None = None) -> float:
        price = (
            self.usd_per_million_tokens
            if usd_per_million_tokens is None
            else usd_per_million_tokens
        )
        return (tokens / 1_000_000.0) * price


class AttemptLedger:
    """Append-only attempt ledger that survives process restarts.

    A ``reserve`` event is persisted and fsynced before a network request.  A
    timeout or crash leaves the reserved estimate charged; only verified usage
    from a successful response can reduce the charge to the actual token count.
    """

    def __init__(self, path: Path | str, ceiling: SpendCeiling) -> None:
        self.path = Path(path)
        self.ceiling = ceiling
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def events(self) -> list[dict[str, Any]]:
        if not self.path.is_file():
            return []
        return load_jsonl(self.path)

    def _append(self, event: dict[str, Any]) -> None:
        payload = canonical_json_bytes(event) + b"\n"
        with open(self.path, "ab") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())

    def summary(self) -> dict[str, Any]:
        events = self.events()
        reservations: dict[str, dict[str, Any]] = {}
        settlements: dict[str, dict[str, Any]] = {}
        for event in events:
            attempt_id = str(event.get("attempt_id", ""))
            if event.get("event") == "reserve":
                reservations[attempt_id] = event
            elif event.get("event") == "settle":
                settlements[attempt_id] = event
            else:
                raise ValidationError(f"unknown ledger event: {event.get('event')!r}")

        charged_tokens = 0
        charged_cost = 0.0
        attempts: list[dict[str, Any]] = []
        for attempt_id, reservation in reservations.items():
            reserved_tokens = int(reservation["reserved_tokens"])
            settlement = settlements.get(attempt_id)
            if (
                settlement is not None
                and settlement.get("status") == "succeeded"
                and settlement.get("actual_tokens") is not None
            ):
                tokens = int(settlement["actual_tokens"])
            else:
                tokens = reserved_tokens
            attempt_price = float(
                reservation.get(
                    "usd_per_million_tokens", self.ceiling.usd_per_million_tokens
                )
            )
            cost = (
                float(settlement["actual_cost_usd"])
                if settlement is not None and settlement.get("actual_cost_usd") is not None
                else self.ceiling.cost_for(tokens, attempt_price)
            )
            charged_tokens += tokens
            charged_cost += cost
            attempts.append(
                {
                    "attempt_id": attempt_id,
                    "config_hash": reservation.get("config_hash"),
                    "provider": reservation.get("provider"),
                    "model": reservation.get("model"),
                    "requested_width": reservation.get("requested_width"),
                    "usd_per_million_tokens": attempt_price,
                    "reserved_tokens": reserved_tokens,
                    "charged_tokens": tokens,
                    "charged_cost_usd": cost,
                    "status": settlement.get("status") if settlement else "reserved",
                }
            )

        return {
            "schema_version": "card_embeddings.provider_ledger/1.0",
            "path": str(self.path),
            "max_tokens": self.ceiling.max_tokens,
            "max_cost_usd": self.ceiling.max_cost_usd,
            "usd_per_million_tokens": self.ceiling.usd_per_million_tokens,
            "attempt_count": len(attempts),
            "charged_tokens": charged_tokens,
            "charged_cost_usd": charged_cost,
            "remaining_tokens": self.ceiling.max_tokens - charged_tokens,
            "remaining_cost_usd": self.ceiling.max_cost_usd - charged_cost,
            "attempts": attempts,
        }

    def reserve(
        self,
        *,
        attempt_id: str,
        texts: Sequence[str],
        config: Any,
        usd_per_million_tokens: float | None = None,
        provider: str | None = None,
        model: str | None = None,
        requested_width: int | None = None,
    ) -> int:
        if not attempt_id:
            raise ValidationError("attempt_id is required")
        if any(event.get("attempt_id") == attempt_id for event in self.events()):
            raise ValidationError(f"attempt_id already exists: {attempt_id}")
        reserved = estimate_tokens(texts)
        price = (
            self.ceiling.usd_per_million_tokens
            if usd_per_million_tokens is None
            else float(usd_per_million_tokens)
        )
        if price < 0:
            raise ValidationError("usd_per_million_tokens cannot be negative")
        summary = self.summary()
        if summary["charged_tokens"] + reserved > self.ceiling.max_tokens:
            raise BudgetExceeded(
                f"request would exceed token ceiling: {summary['charged_tokens']} + "
                f"{reserved} > {self.ceiling.max_tokens}"
            )
        projected_cost = summary["charged_cost_usd"] + self.ceiling.cost_for(reserved, price)
        if projected_cost > self.ceiling.max_cost_usd + 1e-12:
            raise BudgetExceeded(
                f"request would exceed cost ceiling: {projected_cost:.6f} > "
                f"{self.ceiling.max_cost_usd:.6f}"
            )
        self._append(
            {
                "event": "reserve",
                "attempt_id": attempt_id,
                "reserved_tokens": reserved,
                "reserved_cost_usd": self.ceiling.cost_for(reserved, price),
                "usd_per_million_tokens": price,
                "provider": provider,
                "model": model,
                "requested_width": requested_width,
                "document_count": len(texts),
                "input_sha256": sha256_bytes(
                    canonical_json_bytes([sha256_text(text) for text in texts])
                ),
                "config_hash": config.config_hash,
                "created_at_utc": utc_now(),
            }
        )
        return reserved

    def settle(
        self,
        *,
        attempt_id: str,
        status: str,
        actual_tokens: int | None = None,
        actual_cost_usd: float | None = None,
        response_sha256: str | None = None,
        provider_metadata: dict[str, Any] | None = None,
    ) -> None:
        if status not in {"succeeded", "succeeded_usage_missing", "unknown", "failed"}:
            raise ValidationError(f"invalid settlement status: {status}")
        if actual_tokens is not None and actual_tokens < 0:
            raise ValidationError("actual_tokens cannot be negative")
        self._append(
            {
                "event": "settle",
                "attempt_id": attempt_id,
                "status": status,
                "actual_tokens": actual_tokens,
                "actual_cost_usd": actual_cost_usd,
                "response_sha256": response_sha256,
                "provider_metadata": provider_metadata or {},
                "finished_at_utc": utc_now(),
            }
        )


Transport = Callable[[str, dict[str, str], dict[str, Any], float], dict[str, Any]]


def _urllib_transport(
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any],
    timeout: float,
) -> dict[str, Any]:
    try:
        request = urllib.request.Request(
            url,
            data=canonical_json_bytes(payload),
            headers=headers,
            method="POST",
        )
    except ValueError:
        # Never echo an Authorization header or its value.
        raise ProviderPermanentError("invalid provider request headers") from None
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
    except urllib.error.HTTPError:
        raise
    except (urllib.error.URLError, TimeoutError, OSError):
        raise
    try:
        parsed = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProviderResponseError(f"provider returned invalid JSON: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ProviderResponseError("provider response must be a JSON object")
    return parsed


@dataclass(frozen=True)
class EmbeddingBatch:
    vectors: np.ndarray
    model: str
    usage_total_tokens: int | None
    request_hashes: tuple[str, ...]
    response_sha256: str
    provider_metadata: dict[str, Any] = field(default_factory=dict)


def validate_embedding_response(
    response: dict[str, Any],
    documents: Sequence[str],
    width: int,
    *,
    expected_model: str | None = None,
) -> EmbeddingBatch:
    data = response.get("data")
    if not isinstance(data, list):
        raise ProviderResponseError("provider response has no data list")
    if len(data) != len(documents):
        raise ProviderResponseError(
            f"provider returned {len(data)} vectors for {len(documents)} documents"
        )

    rows: dict[int, list[float]] = {}
    for position, item in enumerate(data):
        if not isinstance(item, dict):
            raise ProviderResponseError(f"response item {position} is not an object")
        index = item.get("index")
        if not isinstance(index, int) or isinstance(index, bool):
            raise ProviderResponseError(f"response item {position} has no integer index")
        if index in rows:
            raise ProviderResponseError(f"duplicate response index: {index}")
        embedding = item.get("embedding")
        if not isinstance(embedding, list):
            raise ProviderResponseError(f"response item {index} has no embedding list")
        if len(embedding) != width:
            raise ProviderResponseError(
                f"response item {index} width {len(embedding)} != {width}"
            )
        rows[index] = embedding

    if sorted(rows) != list(range(len(documents))):
        raise ProviderResponseError(
            f"response indices do not cover 0..{len(documents) - 1}"
        )
    vectors = np.asarray(
        [rows[index] for index in range(len(documents))], dtype=np.float32
    )
    if vectors.shape != (len(documents), width):
        raise ProviderResponseError("provider vector matrix has the wrong shape")
    verify_vector_matrix(vectors, width)

    usage = response.get("usage")
    total_tokens: int | None = None
    if isinstance(usage, dict) and isinstance(usage.get("total_tokens"), int):
        total_tokens = int(usage["total_tokens"])
        if total_tokens < 0:
            raise ProviderResponseError("provider usage total_tokens is negative")
    model = response.get("model")
    if not isinstance(model, str) or not model.strip():
        model = expected_model or "unknown"
    metadata = {
        key: response[key]
        for key in ("model", "usage", "id", "route", "provider")
        if key in response
    }
    return EmbeddingBatch(
        vectors=vectors,
        model=model,
        usage_total_tokens=total_tokens,
        request_hashes=tuple(sha256_text(text) for text in documents),
        response_sha256=sha256_bytes(canonical_json_bytes(response)),
        provider_metadata=metadata,
    )


class VoyageClient:
    def __init__(
        self,
        *,
        config: VoyageConfig,
        ledger: AttemptLedger,
        api_key: str | None = None,
        transport: Transport | None = None,
    ) -> None:
        self.config = config
        self.ledger = ledger
        self._api_key = api_key if api_key is not None else os.environ.get("VOYAGE_API_KEY")
        self._transport = transport or _urllib_transport

    def _key(self) -> str:
        key = (self._api_key or "").strip()
        if not key:
            raise ValidationError("VOYAGE_API_KEY is not set; live requests fail closed")
        return key

    def embed_documents(self, texts: Sequence[str], *, attempt_id: str) -> EmbeddingBatch:
        documents = [str(text) for text in texts]
        if not documents:
            raise ValidationError("refusing to embed an empty document batch")
        for index, text in enumerate(documents):
            if not text:
                raise ValidationError(f"document {index} is empty")
            if len(text.encode("utf-8")) > MAX_INPUT_BYTES:
                raise ValidationError(
                    f"document {index} exceeds {MAX_INPUT_BYTES} UTF-8 bytes"
                )

        api_key = self._key()
        reserved = self.ledger.reserve(
            attempt_id=attempt_id,
            texts=documents,
            config=self.config,
            usd_per_million_tokens=self.config.price_per_million_tokens,
            provider="voyage",
            model=self.config.model,
            requested_width=self.config.width,
        )
        payload: dict[str, Any] = {
            "input": documents,
            "model": self.config.model,
            "truncation": self.config.truncation,
            "output_dtype": self.config.output_dtype,
            "output_dimension": self.config.width,
        }
        if self.config.input_type is not None:
            payload["input_type"] = self.config.input_type
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        try:
            response = self._transport(
                self.config.endpoint, headers, payload, self.config.timeout_seconds
            )
        except ProviderTransientError:
            self.ledger.settle(attempt_id=attempt_id, status="unknown")
            raise
        except urllib.error.HTTPError as exc:
            if exc.code == 429 or 500 <= exc.code < 600:
                self.ledger.settle(attempt_id=attempt_id, status="unknown")
                raise ProviderTransientError(
                    f"transient Voyage HTTP status {exc.code}"
                ) from exc
            self.ledger.settle(attempt_id=attempt_id, status="failed")
            raise ProviderPermanentError(
                f"permanent Voyage HTTP status {exc.code}"
            ) from exc
        except (TimeoutError, urllib.error.URLError) as exc:
            self.ledger.settle(attempt_id=attempt_id, status="unknown")
            raise ProviderTransientError(f"transient Voyage failure: {exc}") from exc
        except ProviderResponseError:
            self.ledger.settle(attempt_id=attempt_id, status="unknown")
            raise
        except ProviderPermanentError:
            self.ledger.settle(attempt_id=attempt_id, status="failed")
            raise

        try:
            batch = self._validate_response(response, documents)
        except ProviderResponseError:
            # A malformed response has unknown billing provenance.
            self.ledger.settle(attempt_id=attempt_id, status="unknown")
            raise

        usage = batch.usage_total_tokens
        self.ledger.settle(
            attempt_id=attempt_id,
            status="succeeded" if usage is not None else "succeeded_usage_missing",
            actual_tokens=usage if usage is not None else reserved,
            response_sha256=batch.response_sha256,
            provider_metadata=batch.provider_metadata,
        )
        return batch

    def _validate_response(
        self, response: dict[str, Any], documents: Sequence[str]
    ) -> EmbeddingBatch:
        return validate_embedding_response(
            response, documents, self.config.width, expected_model=self.config.model
        )


class OpenRouterClient:
    def __init__(
        self,
        *,
        config: OpenRouterConfig,
        ledger: AttemptLedger,
        api_key: str | None = None,
        transport: Transport | None = None,
    ) -> None:
        self.config = config
        self.ledger = ledger
        self._api_key = api_key if api_key is not None else os.environ.get("OPENROUTER_API_KEY")
        self._transport = transport or _urllib_transport

    def _key(self) -> str:
        key = (self._api_key or "").strip()
        if not key:
            raise ValidationError("OPENROUTER_API_KEY is not set; live requests fail closed")
        return key

    def embed_documents(self, texts: Sequence[str], *, attempt_id: str) -> EmbeddingBatch:
        documents = [str(text) for text in texts]
        if not documents:
            raise ValidationError("refusing to embed an empty document batch")
        for index, text in enumerate(documents):
            if not text:
                raise ValidationError(f"document {index} is empty")
            if len(text.encode("utf-8")) > MAX_INPUT_BYTES:
                raise ValidationError(
                    f"document {index} exceeds {MAX_INPUT_BYTES} UTF-8 bytes"
                )
        api_key = self._key()
        reserved = self.ledger.reserve(
            attempt_id=attempt_id,
            texts=documents,
            config=self.config,
            usd_per_million_tokens=self.config.price_per_million_tokens,
            provider="openrouter",
            model=self.config.model,
            requested_width=self.config.width,
        )
        payload: dict[str, Any] = {
            "model": self.config.model,
            "input": documents,
            "encoding_format": self.config.encoding_format,
        }
        if self.config.request_dimensions:
            payload["dimensions"] = self.config.width
        if self.config.provider_only is not None or not self.config.allow_fallbacks:
            preferences: dict[str, Any] = {
                "allow_fallbacks": self.config.allow_fallbacks,
            }
            if self.config.provider_only is not None:
                preferences["only"] = list(self.config.provider_only)
            payload["provider"] = preferences
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        try:
            response = self._transport(
                self.config.endpoint, headers, payload, self.config.timeout_seconds
            )
        except ProviderTransientError:
            self.ledger.settle(attempt_id=attempt_id, status="unknown")
            raise
        except urllib.error.HTTPError as exc:
            if exc.code == 429 or 500 <= exc.code < 600:
                self.ledger.settle(attempt_id=attempt_id, status="unknown")
                raise ProviderTransientError(
                    f"transient OpenRouter HTTP status {exc.code}"
                ) from exc
            self.ledger.settle(attempt_id=attempt_id, status="failed")
            raise ProviderPermanentError(
                f"permanent OpenRouter HTTP status {exc.code}"
            ) from exc
        except (TimeoutError, urllib.error.URLError) as exc:
            self.ledger.settle(attempt_id=attempt_id, status="unknown")
            raise ProviderTransientError(f"transient OpenRouter failure: {exc}") from exc
        except ProviderResponseError:
            self.ledger.settle(attempt_id=attempt_id, status="unknown")
            raise
        except ProviderPermanentError:
            self.ledger.settle(attempt_id=attempt_id, status="failed")
            raise

        try:
            batch = validate_embedding_response(
                response,
                documents,
                self.config.width,
                expected_model=self.config.model,
            )
            if self.config.provider_only is not None:
                served_by = batch.provider_metadata.get("provider")
                if served_by not in self.config.provider_only:
                    raise ProviderResponseError(
                        f"OpenRouter routed to {served_by!r}, expected one of "
                        f"{list(self.config.provider_only)!r}"
                    )
        except ProviderResponseError:
            self.ledger.settle(attempt_id=attempt_id, status="unknown")
            raise

        usage = batch.usage_total_tokens
        self.ledger.settle(
            attempt_id=attempt_id,
            status="succeeded" if usage is not None else "succeeded_usage_missing",
            actual_tokens=usage if usage is not None else reserved,
            response_sha256=batch.response_sha256,
            provider_metadata=batch.provider_metadata,
        )
        return batch
