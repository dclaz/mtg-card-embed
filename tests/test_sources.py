from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from card_embeddings.errors import ValidationError
from card_embeddings.sources import (
    fetch_source,
    load_source_manifest,
    pin_local_file,
    write_source_manifest,
)


def test_pin_local_source_records_size_hash_and_provenance(tmp_path: Path) -> None:
    source = tmp_path / "oracle-cards.json"
    payload = b'{"object":"list"}\n'
    source.write_bytes(payload)
    record = pin_local_file(
        source,
        source_id="scryfall_oracle_test",
        kind="scryfall_oracle",
        url="https://example.invalid/bulk/oracle-cards",
        retrieved_at_utc="2026-01-02T03:04:05Z",
        provider_timestamp="2026-01-02T00:00:00Z",
    )
    assert record["byte_count"] == len(payload)
    assert record["sha256"] == hashlib.sha256(payload).hexdigest()
    assert record["retrieved_at_utc"] == "2026-01-02T03:04:05Z"
    assert record["provider_timestamp"] == "2026-01-02T00:00:00Z"

    manifest_path = tmp_path / "source_manifest.json"
    write_source_manifest(manifest_path, [record])
    manifest = load_source_manifest(manifest_path)
    assert manifest["sources"] == [record]
    assert manifest["schema_version"] == "card_embeddings.source_manifest/1.0"

    with pytest.raises(ValidationError, match="duplicate source_id"):
        write_source_manifest(manifest_path, [record, record])


def test_fetch_source_can_use_an_explicit_file_url(tmp_path: Path) -> None:
    source = tmp_path / "keywords.json"
    source.write_text('{"data":{}}\n', encoding="utf-8")
    destination = tmp_path / "downloads" / "keywords.json"
    record = fetch_source(
        source.as_uri(),
        destination,
        source_id="mtgjson_keywords_test",
        kind="mtgjson_keywords",
        retrieved_at_utc="2026-02-03T04:05:06Z",
    )
    assert destination.read_bytes() == source.read_bytes()
    assert record["sha256"] == hashlib.sha256(destination.read_bytes()).hexdigest()
    assert record["url"] == source.as_uri()
