from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from card_embeddings.canonical import canonical_json_bytes
from card_embeddings.canary import dry_run_canary, load_canary_pack, run_canary
from card_embeddings.errors import ValidationError
from card_embeddings.provider import AttemptLedger, SpendCeiling, VoyageClient, VoyageConfig

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "benchmark" / "public_canaries.json"
WIDTH = 12


def _vector(text: str, *, offset: int = 0) -> list[float]:
    digest = hashlib.sha256((text + str(offset)).encode("utf-8")).digest()
    values = np.frombuffer(digest * 2, dtype=np.uint8).astype(np.float64) + 1.0
    vector = np.resize(values, WIDTH)
    vector /= np.linalg.norm(vector)
    return vector.astype(float).tolist()


class CanaryTransport:
    def __init__(self, *, drift: bool = False):
        self.calls = 0
        self.drift = drift

    def __call__(self, url, headers, payload, timeout):
        self.calls += 1
        offset = 1 if self.drift and self.calls > 1 else 0
        data = [
            {"index": index, "embedding": _vector(text, offset=offset)}
            for index, text in enumerate(payload["input"])
        ]
        data = list(reversed(data))
        return {
            "data": data,
            "model": payload["model"],
            "usage": {"total_tokens": 100},
        }


def _client(tmp_path: Path, transport, *, batch_size: int = 12):
    ceiling = SpendCeiling(max_tokens=100_000, max_cost_usd=1.0, usd_per_million_tokens=1.0)
    ledger = AttemptLedger(tmp_path / "ledger.jsonl", ceiling)
    config = VoyageConfig(width=WIDTH, batch_size=batch_size)
    return VoyageClient(config=config, ledger=ledger, api_key="test", transport=transport)


def test_public_canary_pack_is_non_benchmark_and_hashed() -> None:
    pack = load_canary_pack(PACK)
    assert 8 <= len(pack.inputs) <= 16
    assert pack.recipe == "structured_v1"
    assert pack.repeat_cosine_min == 0.9999
    assert all(item.document for item in pack.inputs)


def test_dry_run_makes_no_request(tmp_path: Path) -> None:
    pack = load_canary_pack(PACK)
    transport = CanaryTransport()
    client = _client(tmp_path, transport)
    report = dry_run_canary(
        pack=pack,
        config=client.config,
        ceiling=client.ledger.ceiling,
        tranches=2,
    )
    assert report["status"] == "dry_run"
    assert report["network_requests_made"] == 0
    assert report["estimated_total_tokens"] > 0
    assert transport.calls == 0


def test_repeatable_canary_passes(tmp_path: Path) -> None:
    pack = load_canary_pack(PACK)
    client = _client(tmp_path, CanaryTransport())
    report = run_canary(
        pack=pack,
        config=client.config,
        client=client,
        out_dir=tmp_path / "run",
        tranches=2,
    )
    assert report["status"] == "passed"
    assert report["network_requests_made"] == 2
    assert report["min_observed_repeat_cosine"] >= 0.9999
    assert (tmp_path / "run" / "canary_vectors.npy").is_file()
    assert (tmp_path / "run" / "canary_report.json").is_file()
    assert report["ledger"]["charged_tokens"] == 200


def test_drifting_canary_fails(tmp_path: Path) -> None:
    pack = load_canary_pack(PACK)
    client = _client(tmp_path, CanaryTransport(drift=True))
    report = run_canary(
        pack=pack,
        config=client.config,
        client=client,
        out_dir=tmp_path / "run",
        tranches=2,
    )
    assert report["status"] == "failed"
    assert report["min_observed_repeat_cosine"] < 0.9999


def test_canary_refuses_to_overwrite(tmp_path: Path) -> None:
    pack = load_canary_pack(PACK)
    client = _client(tmp_path, CanaryTransport())
    run_canary(pack=pack, config=client.config, client=client, out_dir=tmp_path / "run")
    with pytest.raises(ValidationError, match="refusing to overwrite"):
        run_canary(pack=pack, config=client.config, client=client, out_dir=tmp_path / "run")


def test_canary_pack_rejects_benchmark_labels(tmp_path: Path) -> None:
    raw = json.loads(PACK.read_text())
    raw["contains_benchmark_labels"] = True
    bad = tmp_path / "bad.json"
    bad.write_bytes(canonical_json_bytes(raw) + b"\n")
    with pytest.raises(ValidationError, match="benchmark labels"):
        load_canary_pack(bad)

    raw = json.loads(PACK.read_text())
    raw["inputs"][0]["document"] = raw["inputs"][0]["document"] + "tampered"
    raw["inputs"][0]["effective_bytes_sha256"] = "0" * 64
    bad.write_bytes(canonical_json_bytes(raw) + b"\n")
    with pytest.raises(ValidationError, match="hash mismatch"):
        load_canary_pack(bad)


def test_tranche_indexing_is_preserved(tmp_path: Path) -> None:
    pack = load_canary_pack(PACK)
    client = _client(tmp_path, CanaryTransport(), batch_size=5)
    report = run_canary(
        pack=pack,
        config=client.config,
        client=client,
        out_dir=tmp_path / "run",
        tranches=2,
    )
    assert report["status"] == "passed"
    # 12 docs at batch size 5 = 3 batches per tranche, 6 requests total.
    assert report["network_requests_made"] == 6
