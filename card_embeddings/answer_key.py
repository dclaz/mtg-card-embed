"""Answer-key JSON Schema plus the Phase 0 semantic/evidence validator."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError as JsonSchemaValidationError

from .canonical import canonical_json_bytes, load_json, sha256_bytes
from .errors import ValidationError
from .fixtures import FixtureCorpus

DEFAULT_SCHEMA_PATH = Path(__file__).resolve().parent.parent / "answer-key schema.json"
ROLE_NAMES = ("anchor", "candidate_a", "candidate_b")


def row_sha256(row: dict[str, Any]) -> str:
    return sha256_bytes(canonical_json_bytes(row))


def load_answer_key_schema(path: Path | str = DEFAULT_SCHEMA_PATH) -> dict[str, Any]:
    schema = load_json(path)
    if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        raise ValidationError("answer-key schema must declare Draft 2020-12")
    return schema


def validate_answer_key_rows(
    rows: Iterable[dict[str, Any]],
    corpus: FixtureCorpus,
    schema_path: Path | str = DEFAULT_SCHEMA_PATH,
) -> dict[str, Any]:
    """Validate fixture rows against the supplied schema and semantic contract."""
    schema = load_answer_key_schema(schema_path)
    validator = Draft202012Validator(schema)
    source_fields = corpus.source_fields()
    corpus_ids = corpus.by_id()

    checked: list[dict[str, Any]] = []
    seen_item_ids: set[str] = set()
    for line_number, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ValidationError(f"answer-key line {line_number} is not an object")
        try:
            validator.validate(row)
        except JsonSchemaValidationError as exc:
            path = "/".join(str(part) for part in exc.absolute_path) or "<root>"
            raise ValidationError(
                f"answer-key line {line_number} schema failure at {path}: {exc.message}"
            ) from exc

        item_id = row["item_id"]
        if item_id in seen_item_ids:
            raise ValidationError(f"duplicate answer-key item_id: {item_id}")
        seen_item_ids.add(item_id)
        if item_id.startswith("CAL-"):
            raise ValidationError("fixture bank must not reuse calibration item IDs")
        if row["source_kind"] != "authored_fixture":
            raise ValidationError(f"{item_id}: Phase 0 fixture bank requires authored rows")
        if row["split"] != "diagnostics":
            raise ValidationError(f"{item_id}: Phase 0 fixture bank uses the diagnostics split")
        if row["used_for_selection"] is not False:
            raise ValidationError(f"{item_id}: fixture rows may not be used for selection")

        role_keys: set[tuple[str, str, int]] = set()
        for role_name in ROLE_NAMES:
            role = row[role_name]
            key = role["key"]
            identity = (key["kind"], key["id"], int(key["face_idx"]))
            if identity in role_keys:
                raise ValidationError(f"{item_id}: roles must have distinct face identities")
            role_keys.add(identity)
            if key["kind"] != "authored_fixture":
                raise ValidationError(f"{item_id}/{role_name}: expected authored_fixture key")
            if key["source_id"] != corpus.source_id:
                raise ValidationError(f"{item_id}/{role_name}: source_id does not match corpus")
            if key["id"] not in corpus_ids:
                raise ValidationError(f"{item_id}/{role_name}: unknown corpus entity {key['id']}")
            if int(key["face_idx"]) != corpus_ids[key["id"]].face_idx:
                raise ValidationError(f"{item_id}/{role_name}: face_idx does not match corpus")

            for evidence in role["evidence"]:
                _validate_evidence(
                    item_id=item_id,
                    role_name=role_name,
                    role_key_id=str(key["id"]),
                    evidence=evidence,
                    source_id=corpus.source_id,
                    source_fields=source_fields,
                )

        anchor_value = row["anchor"]["normalized_value"]
        matching = [
            side
            for side, role_name in (("A", "candidate_a"), ("B", "candidate_b"))
            if row[role_name]["normalized_value"] == anchor_value
        ]
        if len(matching) != 1:
            raise ValidationError(
                f"{item_id}: expected exactly one candidate value equal to the anchor; "
                f"matching sides={matching}"
            )
        if row["answer_side"] != matching[0]:
            raise ValidationError(
                f"{item_id}: answer_side={row['answer_side']} does not name the unique "
                f"matching candidate {matching[0]}"
            )

        checked.append(
            {
                "item_id": item_id,
                "row_sha256": row_sha256(row),
                "answer_side": row["answer_side"],
            }
        )

    if not checked:
        raise ValidationError("fixture answer key is empty")
    return {
        "schema": "answer-key-validation/1.0",
        "item_count": len(checked),
        "items": checked,
    }


def _validate_evidence(
    *,
    item_id: str,
    role_name: str,
    evidence: dict[str, Any],
    source_id: str,
    source_fields: dict[str, dict[str, str]],
    role_key_id: str | None = None,
) -> None:
    where = f"{item_id}/{role_name}"
    if evidence["source_id"] != source_id:
        raise ValidationError(f"{where}: evidence source_id does not match corpus")
    if role_key_id is not None and evidence["entity_key"] != role_key_id:
        raise ValidationError(f"{where}: evidence entity_key does not match role key")
    fields = source_fields.get(str(evidence["entity_key"]))
    if fields is None or evidence["field"] not in fields:
        raise ValidationError(
            f"{where}: unknown source field {evidence['entity_key']}/{evidence['field']}"
        )

    field_bytes = fields[evidence["field"]].encode("utf-8")
    actual_hash = sha256_bytes(field_bytes)
    if actual_hash != evidence["raw_sha256"]:
        raise ValidationError(
            f"{where}: raw_sha256 mismatch (expected {actual_hash}, got "
            f"{evidence['raw_sha256']})"
        )

    start = int(evidence["span"]["start_byte"])
    end = int(evidence["span"]["end_byte"])
    if not (0 <= start < end <= len(field_bytes)):
        raise ValidationError(f"{where}: span [{start}, {end}) is outside the field bytes")
    try:
        excerpt = field_bytes[start:end].decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValidationError(f"{where}: span does not fall on UTF-8 boundaries") from exc
    if excerpt != evidence["excerpt"]:
        raise ValidationError(f"{where}: evidence excerpt does not match source span")


def validate_benchmark_rows(
    rows: Iterable[dict[str, Any]],
    sources: dict[str, dict[str, dict[str, str]]],
    schema_path: Path | str = DEFAULT_SCHEMA_PATH,
    *,
    expected_item_ids: Iterable[str] | None = None,
) -> dict[str, Any]:
    """Validate a real/benchmark bank against pinned source-field resolvers.

    ``sources`` maps ``source_id`` to ``{entity_key: {field: exact text}}``.
    Evidence may refer to a linked face or referenced object by a different
    entity key than the role's own key, as required for CAL-21/CAL-22.
    """
    schema = load_answer_key_schema(schema_path)
    validator = Draft202012Validator(schema)
    checked: list[dict[str, Any]] = []
    seen_item_ids: set[str] = set()

    for line_number, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ValidationError(f"answer-key line {line_number} is not an object")
        try:
            validator.validate(row)
        except JsonSchemaValidationError as exc:
            path = "/".join(str(part) for part in exc.absolute_path) or "<root>"
            raise ValidationError(
                f"answer-key line {line_number} schema failure at {path}: {exc.message}"
            ) from exc

        item_id = row["item_id"]
        if item_id in seen_item_ids:
            raise ValidationError(f"duplicate answer-key item_id: {item_id}")
        seen_item_ids.add(item_id)

        role_keys: set[tuple[str, str, int]] = set()
        for role_name in ROLE_NAMES:
            role = row[role_name]
            key = role["key"]
            identity = (key["kind"], key["id"], int(key["face_idx"]))
            if identity in role_keys:
                raise ValidationError(f"{item_id}: roles must have distinct face identities")
            role_keys.add(identity)

            source_id = str(key["source_id"])
            if source_id not in sources:
                raise ValidationError(
                    f"{item_id}/{role_name}: unknown source_id {source_id}"
                )
            for evidence in role["evidence"]:
                evidence_source_id = str(evidence["source_id"])
                if evidence_source_id not in sources:
                    raise ValidationError(
                        f"{item_id}/{role_name}: unknown evidence source_id "
                        f"{evidence_source_id}"
                    )
                _validate_evidence(
                    item_id=item_id,
                    role_name=role_name,
                    evidence=evidence,
                    source_id=evidence_source_id,
                    source_fields=sources[evidence_source_id],
                )

        anchor_value = row["anchor"]["normalized_value"]
        matching = [
            side
            for side, role_name in (("A", "candidate_a"), ("B", "candidate_b"))
            if row[role_name]["normalized_value"] == anchor_value
        ]
        if len(matching) != 1:
            raise ValidationError(
                f"{item_id}: expected exactly one candidate value equal to the anchor; "
                f"matching sides={matching}"
            )
        if row["answer_side"] != matching[0]:
            raise ValidationError(
                f"{item_id}: answer_side={row['answer_side']} does not name the unique "
                f"matching candidate {matching[0]}"
            )
        checked.append(
            {
                "item_id": item_id,
                "row_sha256": row_sha256(row),
                "answer_side": row["answer_side"],
            }
        )

    if not checked:
        raise ValidationError("benchmark answer key is empty")
    if expected_item_ids is not None:
        expected = {str(item) for item in expected_item_ids}
        actual = {item["item_id"] for item in checked}
        if actual != expected:
            missing = sorted(expected - actual)
            extra = sorted(actual - expected)
            raise ValidationError(
                f"bank item membership mismatch; missing={missing}, extra={extra}"
            )
    return {
        "schema": "answer-key-validation/1.0",
        "item_count": len(checked),
        "items": checked,
    }


def validate_bank_file(
    bank_path: Path | str,
    corpus: FixtureCorpus,
    schema_path: Path | str = DEFAULT_SCHEMA_PATH,
) -> dict[str, Any]:
    from .canonical import load_jsonl

    return validate_answer_key_rows(load_jsonl(bank_path), corpus, schema_path)
