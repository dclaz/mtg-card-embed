from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from card_embeddings.canonical import canonical_json_bytes, load_jsonl, sha256_bytes
from card_embeddings.embedding_store import (
    run_embedding_job,
    verify_public_embeddings,
)
from card_embeddings.errors import ValidationError
from card_embeddings.provider import AttemptLedger, SpendCeiling, VoyageClient, VoyageConfig

WIDTH = 6


class StoreTransport:
    def __init__(self):
        self.calls = 0

    def __call__(self, url, headers, payload, timeout):
        self.calls += 1
        data = []
        for index, text in enumerate(payload["input"]):
            digest = hashlib.sha256(text.encode()).digest()
            values = np.frombuffer(digest, dtype=np.uint8).astype(np.float64) + 1.0
            vector = np.resize(values, WIDTH)
            vector /= np.linalg.norm(vector)
            data.append({"index": index, "embedding": vector.tolist()})
        return {
            "data": list(reversed(data)),
            "model": payload["model"],
            "usage": {"total_tokens": sum(len(t) // 4 + 1 for t in payload["input"])},
        }


def _write_corpus(path: Path, count: int = 7):
    path.mkdir()
    docs = []
    faces = []
    for index in range(count):
        document = f"GAME: Magic: The Gathering\n\nRULES TEXT:\nFixture document {index}.\n"
        raw = document.encode()
        digest = sha256_bytes(raw)
        docs.append(
            {
                "row_index": index,
                "document": document,
                "document_sha256": digest,
                "effective_bytes_sha256": digest,
                "effective_input_bytes": len(raw),
            }
        )
        faces.append(
            {
                "face_key": f"oracle:fixture-{index}:0",
                "oracle_id": f"fixture-{index}",
                "face_idx": 0,
                "card_name": f"Fixture {index}",
                "face_name": f"Fixture {index}",
                "paper_available": True,
                "commander_legal": True,
                "document_sha256": digest,
                "row_index": index,
            }
        )
    docs_payload = b"".join(canonical_json_bytes(row) + b"\n" for row in docs)
    faces_payload = b"".join(canonical_json_bytes(row) + b"\n" for row in faces)
    (path / "documents.jsonl").write_bytes(docs_payload)
    (path / "faces_index.jsonl").write_bytes(faces_payload)
    (path / "manifest.json").write_bytes(
        canonical_json_bytes(
            {
                "schema_version": "card_embeddings.commander_corpus/1.0",
                "corpus_id": "corpus-fixture",
                "files": {
                    "documents.jsonl": {"sha256": sha256_bytes(docs_payload)},
                    "faces_index.jsonl": {"sha256": sha256_bytes(faces_payload)},
                },
            }
        )
        + b"\n"
    )


def _client(tmp_path: Path, transport: StoreTransport):
    ceiling = SpendCeiling(max_tokens=1_000_000, max_cost_usd=10.0, usd_per_million_tokens=10.0)
    ledger = AttemptLedger(tmp_path / "ledger.jsonl", ceiling)
    config = VoyageConfig(model="fixture-model", width=WIDTH, batch_size=3, price_per_million_tokens=10.0)
    return VoyageClient(config=config, ledger=ledger, api_key="test", transport=transport), ledger, config


def test_embedding_job_publishes_and_verifies(tmp_path: Path) -> None:
    corpus = tmp_path / "corpus"
    _write_corpus(corpus)
    transport = StoreTransport()
    client, ledger, config = _client(tmp_path, transport)
    manifest = run_embedding_job(
        corpus_dir=corpus,
        out_dir=tmp_path / "embeddings",
        config=config,
        client=client,
        ledger=ledger,
        batch_size=3,
        shard_size=4,
    )
    assert manifest["counts"]["unique_documents"] == 7
    assert manifest["counts"]["shards"] == 2
    assert manifest["counts"]["rebuilt_shards"] == 2
    assert manifest["shape"] == [7, WIDTH]
    assert manifest["ledger"]["attempt_count"] == 3
    report = verify_public_embeddings(tmp_path / "embeddings")
    assert report["shape"] == [7, WIDTH]
    assert report["faces"] == 7


def test_embedding_job_reuses_committed_shards(tmp_path: Path) -> None:
    corpus = tmp_path / "corpus"
    _write_corpus(corpus)
    transport = StoreTransport()
    client, ledger, config = _client(tmp_path, transport)
    run_embedding_job(
        corpus_dir=corpus,
        out_dir=tmp_path / "embeddings",
        config=config,
        client=client,
        ledger=ledger,
        batch_size=3,
        shard_size=4,
    )
    calls = transport.calls
    import shutil

    shutil.rmtree(tmp_path / "embeddings")
    manifest = run_embedding_job(
        corpus_dir=corpus,
        out_dir=tmp_path / "embeddings",
        config=config,
        client=client,
        ledger=ledger,
        batch_size=3,
        shard_size=4,
    )
    assert manifest["counts"]["reused_shards"] == 2
    assert manifest["counts"]["rebuilt_shards"] == 0
    assert transport.calls == calls


def test_embedding_job_reuses_batch_cache_after_shard_loss(tmp_path: Path) -> None:
    corpus = tmp_path / "corpus"
    _write_corpus(corpus)
    transport = StoreTransport()
    client, ledger, config = _client(tmp_path, transport)
    run_embedding_job(
        corpus_dir=corpus,
        out_dir=tmp_path / "embeddings",
        config=config,
        client=client,
        ledger=ledger,
        batch_size=3,
        shard_size=4,
    )
    calls = transport.calls
    import shutil

    shutil.rmtree(tmp_path / "embeddings")
    work = tmp_path / ".embeddings.work"
    shutil.rmtree(work / "committed")
    (work / "committed").mkdir()
    manifest = run_embedding_job(
        corpus_dir=corpus,
        out_dir=tmp_path / "embeddings",
        config=config,
        client=client,
        ledger=ledger,
        batch_size=3,
        shard_size=4,
    )
    assert manifest["counts"]["rebuilt_shards"] == 2
    assert transport.calls == calls


def test_embedding_job_refuses_overwrite(tmp_path: Path) -> None:
    corpus = tmp_path / "corpus"
    _write_corpus(corpus)
    client, ledger, config = _client(tmp_path, StoreTransport())
    run_embedding_job(
        corpus_dir=corpus,
        out_dir=tmp_path / "embeddings",
        config=config,
        client=client,
        ledger=ledger,
        batch_size=3,
        shard_size=4,
    )
    with pytest.raises(ValidationError, match="refusing to overwrite"):
        run_embedding_job(
            corpus_dir=corpus,
            out_dir=tmp_path / "embeddings",
            config=config,
            client=client,
            ledger=ledger,
            batch_size=3,
            shard_size=4,
        )
