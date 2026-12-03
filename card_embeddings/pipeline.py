"""Offline fixture pipeline orchestration."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .answer_key import DEFAULT_SCHEMA_PATH, validate_answer_key_rows
from .cache import encode_fixture_cache, inventory_digest, publish_test_cache
from .canonical import atomic_write_bytes, atomic_write_json, dump_jsonl, sha256_file
from .encoder import DEFAULT_WIDTH, EncoderConfig
from .fixtures import load_corpus, load_question_bank, render_inventory
from .scoring import score_test_bank


def prepare_fixture_corpus(
    *,
    corpus_path: Path | str,
    out_dir: Path | str,
) -> list[dict[str, Any]]:
    corpus = load_corpus(corpus_path)
    inventory = render_inventory(corpus)
    destination = Path(out_dir)
    destination.mkdir(parents=True, exist_ok=True)
    rows = [
        {
            "row_index": item["row_index"],
            "face_key": item["face_key"],
            "key": item["key"],
            "document": item["document"],
            "document_sha256": item["document_sha256"],
            "effective_bytes_sha256": item["effective_bytes_sha256"],
            "effective_input_bytes": item["effective_input_bytes"],
        }
        for item in inventory
    ]
    atomic_write_bytes(destination / "effective_inputs.jsonl", dump_jsonl(rows))
    atomic_write_json(
        destination / "render_manifest.json",
        {
            "schema_version": "card_embeddings.fixture_render/1.0",
            "namespace": corpus.namespace,
            "provenance": corpus.provenance,
            "test_only": True,
            "source_id": corpus.source_id,
            "inventory_sha256": inventory_digest(inventory),
            "row_count": len(inventory),
            "face_keys": [item["face_key"] for item in inventory],
        },
    )
    return inventory


def run_fixture_pipeline(
    *,
    corpus_path: Path | str,
    bank_path: Path | str,
    work_dir: Path | str,
    schema_path: Path | str = DEFAULT_SCHEMA_PATH,
    width: int = DEFAULT_WIDTH,
    shard_size: int = 4,
    batch_size: int = 4,
    interrupt_after_commit: int | None = None,
) -> dict[str, Any]:
    """Render, validate, encode, publish, and score the small fixture corpus."""
    work = Path(work_dir)
    work.mkdir(parents=True, exist_ok=True)

    corpus = load_corpus(corpus_path)
    rows = load_question_bank(bank_path)
    validation = validate_answer_key_rows(rows, corpus, schema_path)
    atomic_write_json(work / "validation.json", validation)

    inventory = prepare_fixture_corpus(corpus_path=corpus_path, out_dir=work / "render")
    config = EncoderConfig(width=width)
    encode_report = encode_fixture_cache(
        cache_dir=work / "cache",
        inventory=inventory,
        config=config,
        shard_size=shard_size,
        batch_size=batch_size,
        interrupt_after_commit=interrupt_after_commit,
    )

    published_dir = work / "published"
    publish_manifest = publish_test_cache(
        cache_dir=work / "cache",
        out_dir=published_dir,
        inventory=inventory,
        config=config,
        shard_size=shard_size,
    )
    score_summary = score_test_bank(
        rows=rows,
        cache_dir=published_dir,
        out_dir=work / "scores",
    )
    summary = {
        "schema_version": "card_embeddings.fixture_run/1.0",
        "namespace": corpus.namespace,
        "provenance": corpus.provenance,
        "test_only": True,
        "source_id": corpus.source_id,
        "corpus_sha256": sha256_file(corpus_path),
        "bank_sha256": sha256_file(bank_path),
        "inventory_sha256": inventory_digest(inventory),
        "encoder": config.manifest(),
        "encode_report": encode_report,
        "publish_manifest": publish_manifest,
        "score_summary": score_summary,
    }
    atomic_write_json(work / "run_summary.json", summary)
    return {
        "work_dir": work,
        "inventory": inventory,
        "validation": validation,
        "encode_report": encode_report,
        "publish_manifest": publish_manifest,
        "score_summary": score_summary,
        "published_dir": published_dir,
    }
