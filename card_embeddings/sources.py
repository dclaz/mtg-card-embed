"""Pinned source-file provenance for Phase 1 corpus preparation.

Network access only happens when the explicit ``fetch`` command is invoked. The
offline test suite exercises local-file pinning and never contacts a provider.
"""

from __future__ import annotations

import gzip
import json
import os
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .canonical import atomic_write_json, load_json, sha256_file
from .errors import ValidationError

SOURCE_SCHEMA = "card_embeddings.source_manifest/1.0"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def pin_local_file(
    path: Path | str,
    *,
    source_id: str,
    kind: str,
    url: str,
    retrieved_at_utc: str | None = None,
    provider_timestamp: str | None = None,
    content_type: str | None = None,
    content_encoding: str | None = None,
    note: str | None = None,
) -> dict[str, Any]:
    """Record size and SHA-256 for an already-present source archive."""
    source_path = Path(path)
    if not source_path.is_file():
        raise ValidationError(f"source file does not exist: {source_path}")
    if not source_id or not kind or not url:
        raise ValidationError("source pin requires source_id, kind and url")
    record: dict[str, Any] = {
        "source_id": source_id,
        "kind": kind,
        "url": url,
        "path": str(source_path),
        "byte_count": source_path.stat().st_size,
        "sha256": sha256_file(source_path),
        "retrieved_at_utc": retrieved_at_utc or utc_now(),
        "provider_timestamp": provider_timestamp,
        "content_type": content_type,
        "content_encoding": content_encoding,
        "note": note,
    }
    return record


def fetch_source(
    url: str,
    destination: Path | str,
    *,
    source_id: str,
    kind: str,
    provider_timestamp: str | None = None,
    retrieved_at_utc: str | None = None,
    timeout_seconds: float = 120.0,
    chunk_size: int = 1024 * 1024,
) -> dict[str, Any]:
    """Download one explicitly requested source URL, streaming to disk."""
    if not url.startswith(("https://", "http://", "file://")):
        raise ValidationError("source URL must use http(s):// or file://")
    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{target.name}.download-", dir=target.parent
    )
    os.close(fd)
    temporary = Path(temporary_name)
    content_type: str | None = None
    content_encoding: str | None = None
    try:
        with urllib.request.urlopen(url, timeout=timeout_seconds) as response:
            content_type = response.headers.get("Content-Type")
            content_encoding = response.headers.get("Content-Encoding")
            with open(temporary, "wb") as handle:
                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    handle.write(chunk)
                handle.flush()
                os.fsync(handle.fileno())
        os.replace(temporary, target)
    finally:
        if temporary.exists():
            temporary.unlink()
    return pin_local_file(
        target,
        source_id=source_id,
        kind=kind,
        url=url,
        retrieved_at_utc=retrieved_at_utc,
        provider_timestamp=provider_timestamp,
        content_type=content_type,
        content_encoding=content_encoding,
    )


def load_source_manifest(path: Path | str) -> dict[str, Any]:
    manifest = load_json(path)
    if manifest.get("schema_version") != SOURCE_SCHEMA:
        raise ValidationError("unsupported source manifest schema")
    if not isinstance(manifest.get("sources"), list):
        raise ValidationError("source manifest requires a sources list")
    return manifest


def write_source_manifest(path: Path | str, sources: list[dict[str, Any]]) -> None:
    seen: set[str] = set()
    for source in sources:
        source_id = source.get("source_id")
        if not source_id:
            raise ValidationError("source record requires source_id")
        if source_id in seen:
            raise ValidationError(f"duplicate source_id: {source_id}")
        seen.add(source_id)
        if len(str(source.get("sha256", ""))) != 64:
            raise ValidationError(f"{source_id}: invalid sha256")
    atomic_write_json(
        path,
        {
            "schema_version": SOURCE_SCHEMA,
            "sources": sources,
        },
    )


def load_authored_sources(path: Path | str) -> dict[str, dict[str, dict[str, str]]]:
    """Load an authored fixture source bank keyed by source_id/entity/field."""
    raw = load_json(path)
    source_id = raw.get("source_id")
    entities = raw.get("entities")
    if not isinstance(source_id, str) or not source_id:
        raise ValidationError("authored source bank requires source_id")
    if not isinstance(entities, dict) or not entities:
        raise ValidationError("authored source bank requires non-empty entities")
    resolved: dict[str, dict[str, str]] = {}
    for entity_key, fields in entities.items():
        if not isinstance(fields, dict):
            raise ValidationError(f"{entity_key}: authored fields must be an object")
        resolved[str(entity_key)] = {
            str(field): str(value) for field, value in fields.items()
        }
    return {source_id: resolved}


def load_scryfall_sources(
    archive_path: Path | str,
    *,
    source_id: str,
    oracle_ids: set[str] | None = None,
) -> dict[str, dict[str, dict[str, str]]]:
    """Resolve selected Scryfall Oracle records from a pinned JSONL(.gz) archive."""
    path = Path(archive_path)
    if not path.is_file():
        raise ValidationError(f"Scryfall archive does not exist: {path}")
    opener = gzip.open if path.suffix == ".gz" else open
    found: dict[str, dict[str, str]] = {}
    with opener(path, "rt", encoding="utf-8") as handle:  # type: ignore[operator]
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                card = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValidationError(
                    f"{path}:{line_number}: invalid JSON: {exc}"
                ) from exc
            oracle_id = card.get("oracle_id")
            if not oracle_id:
                continue
            if oracle_ids is not None and oracle_id not in oracle_ids:
                continue
            if card.get("card_faces"):
                # Phase 1 draft rows use normal single-faced cards only.
                continue
            fields = {
                "name": str(card.get("name", "")),
                "oracle_text": str(card.get("oracle_text") or ""),
                "type_line": str(card.get("type_line", "")),
                "mana_cost": str(card.get("mana_cost") or ""),
            }
            found[str(oracle_id)] = fields
    if oracle_ids is not None:
        missing = sorted(oracle_ids - set(found))
        if missing:
            raise ValidationError(f"missing Scryfall oracle_id(s): {missing[:5]}")
    return {source_id: found}
