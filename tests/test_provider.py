from __future__ import annotations

import hashlib
import json
import urllib.error
from pathlib import Path

import numpy as np
import pytest

from card_embeddings.encoder import verify_vector_matrix
from card_embeddings.errors import ValidationError
from card_embeddings.provider import (
    AttemptLedger,
    BudgetExceeded,
    ProviderPermanentError,
    ProviderResponseError,
    ProviderTransientError,
    SpendCeiling,
    VoyageClient,
    VoyageConfig,
    estimate_tokens,
)


WIDTH = 8


def _vector(text: str, width: int = WIDTH) -> list[float]:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    values = np.frombuffer(digest, dtype=np.uint8).astype(np.float64) + 1.0
    vector = np.resize(values, width)
    vector /= np.linalg.norm(vector)
    return vector.astype(float).tolist()


class FakeTransport:
    def __init__(self, *, shuffle: bool = True, fail: Exception | None = None):
        self.calls: list[dict] = []
        self.shuffle = shuffle
        self.fail = fail
        self.usage = 0

    def __call__(self, url, headers, payload, timeout):
        self.calls.append(
            {"url": url, "headers": dict(headers), "payload": json.loads(json.dumps(payload)), "timeout": timeout}
        )
        if self.fail is not None:
            raise self.fail
        data = [
            {"index": index, "embedding": _vector(text)}
            for index, text in enumerate(payload["input"])
        ]
        if self.shuffle:
            data = list(reversed(data))
        self.usage += sum(len(text.encode("utf-8")) // 4 + 1 for text in payload["input"])
        return {
            "data": data,
            "model": payload["model"],
            "usage": {"total_tokens": self.usage},
            "route": "direct",
        }


def _client(tmp_path: Path, transport, *, max_tokens: int = 10_000, max_cost: float = 1.0):
    ceiling = SpendCeiling(
        max_tokens=max_tokens, max_cost_usd=max_cost, usd_per_million_tokens=100.0
    )
    ledger = AttemptLedger(tmp_path / "attempts.jsonl", ceiling)
    config = VoyageConfig(width=WIDTH, batch_size=4)
    return VoyageClient(config=config, ledger=ledger, api_key="test-key", transport=transport), ledger


def test_voyage_validates_order_width_and_records_verified_usage(tmp_path: Path) -> None:
    transport = FakeTransport()
    client, ledger = _client(tmp_path, transport)

    result = client.embed_documents(["alpha", "beta", "gamma"], attempt_id="a1")

    assert transport.calls[0]["headers"]["Authorization"] == "Bearer test-key"
    assert transport.calls[0]["payload"]["output_dimension"] == WIDTH
    assert transport.calls[0]["payload"]["truncation"] is False
    assert "input_type" not in transport.calls[0]["payload"]
    assert result.vectors.shape == (3, WIDTH)
    verify_vector_matrix(result.vectors, WIDTH)
    assert result.usage_total_tokens is not None
    summary = ledger.summary()
    assert summary["attempt_count"] == 1
    assert summary["charged_tokens"] == result.usage_total_tokens
    assert summary["remaining_tokens"] == 10_000 - result.usage_total_tokens


def test_voyage_rejects_width_mismatch_and_charges_reserved_estimate(tmp_path: Path) -> None:
    transport = FakeTransport()
    client, ledger = _client(tmp_path, transport)
    # A deliberately wrong response width must be rejected before use.
    bad = FakeTransport()

    def wrong_width(url, headers, payload, timeout):
        response = bad(url, headers, payload, timeout)
        response["data"][0]["embedding"] = response["data"][0]["embedding"][:-1]
        return response

    client._transport = wrong_width  # type: ignore[attr-defined]
    with pytest.raises(ProviderResponseError, match="width"):
        client.embed_documents(["alpha"], attempt_id="bad-width")
    summary = ledger.summary()
    assert summary["attempts"][0]["status"] == "unknown"
    assert summary["charged_tokens"] == estimate_tokens(["alpha"])


def test_voyage_rejects_duplicate_indices(tmp_path: Path) -> None:
    def duplicate(url, headers, payload, timeout):
        vector = _vector("alpha")
        return {"data": [{"index": 0, "embedding": vector}, {"index": 0, "embedding": vector}]}

    client, ledger = _client(tmp_path, duplicate)
    with pytest.raises(ProviderResponseError, match="duplicate response index"):
        client.embed_documents(["alpha", "beta"], attempt_id="dup")
    assert ledger.summary()["attempts"][0]["status"] == "unknown"


def test_budget_is_enforced_before_any_request(tmp_path: Path) -> None:
    transport = FakeTransport()
    client, _ = _client(tmp_path, transport, max_tokens=2)
    with pytest.raises(BudgetExceeded):
        client.embed_documents(["a much longer document"], attempt_id="over")
    assert transport.calls == []


def test_missing_key_fails_closed_without_a_ledger_reservation(tmp_path: Path) -> None:
    ceiling = SpendCeiling(max_tokens=100, max_cost_usd=1.0, usd_per_million_tokens=1.0)
    ledger = AttemptLedger(tmp_path / "attempts.jsonl", ceiling)
    client = VoyageClient(
        config=VoyageConfig(width=WIDTH),
        ledger=ledger,
        api_key="",
        transport=FakeTransport(),
    )
    with pytest.raises(ValidationError, match="VOYAGE_API_KEY"):
        client.embed_documents(["alpha"], attempt_id="no-key")
    assert ledger.summary()["attempt_count"] == 0


def test_timeout_reserves_the_estimate_and_retry_is_a_new_attempt(tmp_path: Path) -> None:
    transport = FakeTransport(fail=TimeoutError("timed out"))
    client, ledger = _client(tmp_path, transport)
    with pytest.raises(ProviderTransientError):
        client.embed_documents(["alpha"], attempt_id="timeout-1")
    summary = ledger.summary()
    assert summary["attempts"][0]["status"] == "unknown"
    assert summary["charged_tokens"] == estimate_tokens(["alpha"])

    # A retry is a new, separately budgeted attempt, even with the same input.
    with pytest.raises(ProviderTransientError):
        client.embed_documents(["alpha"], attempt_id="timeout-2")
    summary = ledger.summary()
    assert summary["attempt_count"] == 2
    assert summary["charged_tokens"] == 2 * estimate_tokens(["alpha"])


def test_permanent_http_error_is_not_retryable(tmp_path: Path) -> None:
    error = urllib.error.HTTPError(
        "https://api.voyageai.com/v1/embeddings", 400, "bad request", None, None
    )
    client, ledger = _client(tmp_path, FakeTransport(fail=error))
    with pytest.raises(ProviderPermanentError):
        client.embed_documents(["alpha"], attempt_id="bad")
    assert ledger.summary()["attempts"][0]["status"] == "failed"


def test_duplicate_attempt_id_is_rejected(tmp_path: Path) -> None:
    transport = FakeTransport()
    client, ledger = _client(tmp_path, transport)
    client.embed_documents(["alpha"], attempt_id="same")
    with pytest.raises(ValidationError, match="already exists"):
        client.embed_documents(["alpha"], attempt_id="same")


def test_malformed_transport_payload_settles_as_unknown(tmp_path: Path) -> None:
    from card_embeddings.provider import ProviderResponseError

    def malformed(url, headers, payload, timeout):
        raise ProviderResponseError("bad JSON")

    client, ledger = _client(tmp_path, malformed)
    with pytest.raises(ProviderResponseError):
        client.embed_documents(["alpha"], attempt_id="malformed")
    assert ledger.summary()["attempts"][0]["status"] == "unknown"


def test_openrouter_client_requests_dimensions_and_records_per_model_price(tmp_path: Path) -> None:
    from card_embeddings.provider import OpenRouterClient, OpenRouterConfig

    transport = FakeTransport()
    ceiling = SpendCeiling(max_tokens=100_000, max_cost_usd=1.0, usd_per_million_tokens=1.0)
    ledger = AttemptLedger(tmp_path / "ledger.jsonl", ceiling)
    config = OpenRouterConfig(
        model="openai/text-embedding-3-small",
        width=WIDTH,
        batch_size=4,
        price_per_million_tokens=0.02,
    )
    client = OpenRouterClient(config=config, ledger=ledger, api_key="or-key", transport=transport)
    result = client.embed_documents(["alpha", "beta"], attempt_id="or-1")
    assert transport.calls[0]["payload"]["dimensions"] == WIDTH
    assert transport.calls[0]["payload"]["model"] == "openai/text-embedding-3-small"
    assert result.vectors.shape == (2, WIDTH)
    attempt = ledger.summary()["attempts"][0]
    assert attempt["provider"] == "openrouter"
    assert attempt["model"] == "openai/text-embedding-3-small"
    assert attempt["usd_per_million_tokens"] == 0.02
    assert ledger.summary()["charged_cost_usd"] == pytest.approx(
        result.usage_total_tokens * 0.02 / 1_000_000
    )


def test_ledger_enforces_one_global_cost_ceiling_across_models(tmp_path: Path) -> None:
    from card_embeddings.provider import OpenRouterClient, OpenRouterConfig

    transport = FakeTransport()
    ceiling = SpendCeiling(max_tokens=100_000, max_cost_usd=0.000000001, usd_per_million_tokens=1.0)
    ledger = AttemptLedger(tmp_path / "ledger.jsonl", ceiling)
    config = OpenRouterConfig(
        model="google/gemini-embedding-2", width=WIDTH, price_per_million_tokens=0.20
    )
    client = OpenRouterClient(config=config, ledger=ledger, api_key="or-key", transport=transport)
    with pytest.raises(BudgetExceeded):
        client.embed_documents(["a sufficiently long document to exceed the tiny cap"], attempt_id="x")


def test_openrouter_provider_pinning_is_explicit(tmp_path: Path) -> None:
    from card_embeddings.provider import OpenRouterClient, OpenRouterConfig

    def pinned_transport(url, headers, payload, timeout):
        vector = _vector("alpha")
        return {
            "data": [{"index": 0, "embedding": vector}],
            "model": payload["model"],
            "provider": "DeepInfra",
            "usage": {"total_tokens": 2},
        }

    transport = type("T", (), {"calls": []})()
    def record(url, headers, payload, timeout):
        transport.calls.append({"url": url, "headers": headers, "payload": payload, "timeout": timeout})
        return pinned_transport(url, headers, payload, timeout)
    ceiling = SpendCeiling(max_tokens=100_000, max_cost_usd=1.0, usd_per_million_tokens=1.0)
    ledger = AttemptLedger(tmp_path / "ledger.jsonl", ceiling)
    config = OpenRouterConfig(
        model="qwen/qwen3-embedding-8b",
        width=WIDTH,
        price_per_million_tokens=0.01,
        provider_only=("DeepInfra",),
        allow_fallbacks=False,
    )
    client = OpenRouterClient(config=config, ledger=ledger, api_key="or-key", transport=record)
    client.embed_documents(["alpha"], attempt_id="pinned")
    assert transport.calls[0]["payload"]["provider"] == {
        "only": ["DeepInfra"],
        "allow_fallbacks": False,
    }


def test_openrouter_rejects_unexpected_upstream_route(tmp_path: Path) -> None:
    from card_embeddings.provider import OpenRouterClient, OpenRouterConfig, ProviderResponseError

    def wrong_route(url, headers, payload, timeout):
        vector = _vector("alpha")
        return {
            "data": [{"index": 0, "embedding": vector}],
            "model": payload["model"],
            "provider": "SomeOtherProvider",
            "usage": {"total_tokens": 3},
        }

    ceiling = SpendCeiling(max_tokens=1000, max_cost_usd=1.0, usd_per_million_tokens=1.0)
    ledger = AttemptLedger(tmp_path / "ledger.jsonl", ceiling)
    config = OpenRouterConfig(
        model="qwen/qwen3-embedding-8b",
        width=WIDTH,
        provider_only=("DeepInfra",),
        allow_fallbacks=False,
    )
    client = OpenRouterClient(config=config, ledger=ledger, api_key="k", transport=wrong_route)
    with pytest.raises(ProviderResponseError, match="routed to"):
        client.embed_documents(["alpha"], attempt_id="wrong-route")
    assert ledger.summary()["attempts"][0]["status"] == "unknown"
