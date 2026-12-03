"""Phase 1 benchmark audit and freeze gate.

The audit is deliberately conservative: a tentative or tool-assisted review can
make the bank structurally valid, but it can never make C1 pass.  C1 additionally
requires independent human approval and the frozen development/confirmation
banks, neither of which this module invents.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError as JsonSchemaValidationError

from .answer_key import ROLE_NAMES, load_answer_key_schema, validate_benchmark_rows
from .canonical import (
    atomic_write_bytes,
    canonical_json_bytes,
    dump_jsonl,
    load_json,
    load_jsonl,
    sha256_bytes,
    sha256_file,
)
from .errors import ValidationError
from .recipes import render_base_recipe
from .sources import load_authored_sources, load_source_manifest

CALIBRATION_ITEMS = tuple(f"CAL-{number:02d}" for number in range(1, 37))
SCORED_SPLITS = ("dev", "confirm")
OPTIONAL_SPLIT_FILES = ("dev.jsonl", "confirm.jsonl", "diagnostics.jsonl")
EXPECTED_SPLIT_COUNTS = {"dev": 60, "confirm": 36, "diagnostics": 24}
EXPECTED_FACET_QUOTAS = {
    "dev": {"clean": 8, "trade_off": 2},
    "confirm": {"clean": 5, "trade_off": 1},
    "diagnostics": {"clean": 4},
}
FINAL_APPROVAL_KIND = "human_benchmark_review"
RENDER_RECIPE = "oracle_only_v1"
RENDER_RECIPE_CONFIG_ID = "oracle_only_v1:base"


def _canonical(value: Any) -> bytes:
    return canonical_json_bytes(value)


def _require_file(path: Path, label: str, blockers: list[str]) -> bool:
    if path.is_file():
        return True
    blockers.append(f"{label} is missing: {path}")
    return False


def _resolve_manifest_path(root: Path, value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else root / path


def _check_hash(
    path: Path,
    expected: str | None,
    label: str,
    blockers: list[str],
) -> str | None:
    if not path.is_file():
        blockers.append(f"{label} is missing: {path}")
        return None
    actual = sha256_file(path)
    if expected is not None and actual != expected:
        blockers.append(
            f"{label} hash mismatch: expected {expected}, found {actual}"
        )
    return actual


def _evidence_binding(role: dict[str, Any]) -> list[dict[str, Any]]:
    bound: list[dict[str, Any]] = []
    for item in role.get("evidence", []):
        bound.append(
            {
                "entity_key": str(item.get("entity_key")),
                "field": str(item.get("field")),
                "raw_sha256": str(item.get("raw_sha256")),
                "span": {
                    "start_byte": int(item.get("span", {}).get("start_byte", -1)),
                    "end_byte": int(item.get("span", {}).get("end_byte", -1)),
                },
            }
        )
    return sorted(bound, key=lambda item: canonical_json_bytes(item))


def _review_evidence_binding(review: dict[str, Any], role_name: str) -> list[dict[str, Any]]:
    bound: list[dict[str, Any]] = []
    for item in review.get("decisive_evidence", {}).get(role_name, []):
        bound.append(
            {
                "entity_key": str(item.get("entity_key")),
                "field": str(item.get("field")),
                "raw_sha256": str(item.get("raw_sha256")),
                "span": {
                    "start_byte": int(item.get("span", {}).get("start_byte", -1)),
                    "end_byte": int(item.get("span", {}).get("end_byte", -1)),
                },
            }
        )
    return sorted(bound, key=lambda item: canonical_json_bytes(item))


def _audit_review_log(
    *,
    rows: list[dict[str, Any]],
    reviews: list[dict[str, Any]],
    bank_hash: str,
    amendments_sha256: str | None,
    review_source_sha256: str | None,
    blockers: list[str],
) -> dict[str, Any]:
    by_id = {str(row["item_id"]): row for row in rows}
    seen: dict[str, dict[str, Any]] = {}
    for line_number, review in enumerate(reviews, start=1):
        item_id = str(review.get("item_id", ""))
        if item_id not in by_id:
            blockers.append(f"review log line {line_number}: unknown item_id {item_id!r}")
            continue
        if item_id in seen:
            blockers.append(f"review log line {line_number}: duplicate review for {item_id}")
            continue
        seen[item_id] = review

    missing = sorted(set(by_id) - set(seen))
    if missing:
        blockers.append(f"review log is missing items: {missing}")

    final_approvals = 0
    tentative_approvals = 0
    for item_id, review in seen.items():
        row = by_id[item_id]
        prefix = f"{item_id}/review"
        if review.get("verdict") != "approved":
            blockers.append(f"{prefix}: verdict is not approved")
        if review.get("tentative") is True:
            tentative_approvals += 1
        elif review.get("approval_kind") != FINAL_APPROVAL_KIND:
            blockers.append(
                f"{prefix}: final approval requires approval_kind={FINAL_APPROVAL_KIND!r}"
            )
        else:
            final_approvals += 1
        if str(review.get("reviewer_id", "")).strip() == "":
            blockers.append(f"{prefix}: reviewer_id is empty")
        if review.get("approval_scope") != "benchmark":
            blockers.append(f"{prefix}: approval_scope must be 'benchmark'")
        if review.get("row_sha256") != sha256_bytes(_canonical(row)):
            blockers.append(f"{prefix}: row_sha256 is not bound to the current row")
        if review.get("independent_answer_side") != row["answer_side"]:
            blockers.append(f"{prefix}: independent answer side does not match the key")
        independent_values = review.get("independent_values", {})
        for role_name in ROLE_NAMES:
            if independent_values.get(role_name) != row[role_name]["normalized_value"]:
                blockers.append(
                    f"{prefix}: independent value for {role_name} does not match the key"
                )
            if _review_evidence_binding(review, role_name) != _evidence_binding(row[role_name]):
                blockers.append(
                    f"{prefix}: decisive evidence for {role_name} does not match the row"
                )
        if review.get("review_source_sha256") != review_source_sha256:
            blockers.append(f"{prefix}: review source hash mismatch")
        if review.get("reviewed_at_utc") is None:
            blockers.append(f"{prefix}: reviewed_at_utc is missing")
        if review.get("amendments_sha256") != amendments_sha256:
            blockers.append(f"{prefix}: amendments hash mismatch")

    return {
        "review_count": len(reviews),
        "unique_reviewed_items": len(seen),
        "tentative_approvals": tentative_approvals,
        "final_human_approvals": final_approvals,
        "bank_sha256": bank_hash,
    }


def _structural_split_check(
    *,
    rows: list[dict[str, Any]],
    filename: str,
    schema_path: Path | str,
    blockers: list[str],
) -> None:
    schema = load_answer_key_schema(schema_path)
    validator = Draft202012Validator(schema)
    seen_ids: set[str] = set()
    for line_number, row in enumerate(rows, start=2):
        item_id = str(row.get("item_id", ""))
        if item_id in seen_ids:
            blockers.append(f"{filename}:{line_number}: duplicate item_id {item_id!r}")
        seen_ids.add(item_id)
        try:
            validator.validate(row)
        except JsonSchemaValidationError as exc:
            path = "/".join(str(part) for part in exc.absolute_path) or "<root>"
            blockers.append(
                f"{filename}/{item_id}: schema failure at {path}: {exc.message}"
            )
            continue
        identities: set[tuple[str, str, int]] = set()
        for role_name in ROLE_NAMES:
            key = row[role_name]["key"]
            identity = (str(key["kind"]), str(key["id"]), int(key["face_idx"]))
            if identity in identities:
                blockers.append(f"{filename}/{item_id}: roles are not distinct")
            identities.add(identity)
        anchor_value = row["anchor"]["normalized_value"]
        matching = [
            side
            for side, role_name in (("A", "candidate_a"), ("B", "candidate_b"))
            if row[role_name]["normalized_value"] == anchor_value
        ]
        if len(matching) != 1 or row["answer_side"] != matching[0]:
            blockers.append(
                f"{filename}/{item_id}: exactly one candidate must equal the anchor "
                "and answer_side must name it"
            )


def _audit_scored_reviews(
    *, benchmark_dir: Path, rows_by_split: dict[str, list[dict[str, Any]]], blockers: list[str]
) -> dict[str, Any]:
    """Scored splits need their own human approvals before C1 can pass."""
    path = benchmark_dir / "scored_review_log.jsonl"
    if not path.is_file():
        blockers.append(
            "scored review log is missing: benchmark/scored_review_log.jsonl"
        )
        return {"path": str(path), "present": False, "approved_rows": 0, "required_rows": 0}
    reviews = load_jsonl(path)
    by_id = {str(review.get("item_id")): review for review in reviews}
    required_rows = [
        row
        for split in SCORED_SPLITS
        for row in rows_by_split.get(split, [])
    ]
    approved_rows = 0
    for row in required_rows:
        item_id = str(row.get("item_id"))
        review = by_id.get(item_id)
        if review is None:
            blockers.append(f"scored review log is missing {item_id}")
            continue
        if review.get("verdict") != "approved":
            blockers.append(f"scored review {item_id}: verdict is not approved")
            continue
        if review.get("tentative") is True or review.get("approval_kind") != FINAL_APPROVAL_KIND:
            blockers.append(f"scored review {item_id}: not a final human approval")
            continue
        if review.get("row_sha256") != sha256_bytes(_canonical(row)):
            blockers.append(f"scored review {item_id}: row hash is stale")
            continue
        if review.get("independent_answer_side") != row["answer_side"]:
            blockers.append(f"scored review {item_id}: independent answer differs")
            continue
        approved_rows += 1
    return {
        "path": str(path),
        "present": True,
        "review_count": len(reviews),
        "required_rows": len(required_rows),
        "approved_rows": approved_rows,
    }


def _audit_split_isolation(
    *,
    benchmark_dir: Path,
    calibration_rows: list[dict[str, Any]],
    schema_path: Path | str,
    blockers: list[str],
) -> dict[str, Any]:
    calibration_keys: set[tuple[str, str, int]] = set()
    calibration_families: set[str] = set()
    for row in calibration_rows:
        calibration_families.add(str(row["family_id"]))
        for role_name in ROLE_NAMES:
            key = row[role_name]["key"]
            calibration_keys.add(
                (str(key["kind"]), str(key["id"]), int(key["face_idx"]))
            )

    present: dict[str, int] = {}
    rows_by_split: dict[str, list[dict[str, Any]]] = {}
    overlap_keys: list[str] = []
    overlap_families: list[str] = []
    all_item_ids: set[str] = {str(row["item_id"]) for row in calibration_rows}
    for filename in OPTIONAL_SPLIT_FILES:
        path = benchmark_dir / filename
        if not path.is_file():
            blockers.append(f"split bank is missing: {path}")
            continue
        rows = load_jsonl(path)
        present[filename] = len(rows)
        expected_split = {
            "dev.jsonl": "dev",
            "confirm.jsonl": "confirm",
            "diagnostics.jsonl": "diagnostics",
        }[filename]
        rows_by_split[expected_split] = rows
        _structural_split_check(
            rows=rows, filename=filename, schema_path=schema_path, blockers=blockers
        )
        for row in rows:
            item_id = str(row.get("item_id", ""))
            if item_id in all_item_ids:
                blockers.append(f"{filename}: item_id {item_id!r} appears in another split")
            all_item_ids.add(item_id)
        expected_count = EXPECTED_SPLIT_COUNTS[expected_split]
        if not rows:
            blockers.append(f"{filename}: split bank is empty")
        elif len(rows) != expected_count:
            blockers.append(
                f"{filename}: expected {expected_count} rows, found {len(rows)}"
            )
        else:
            by_facet: dict[str, dict[str, int]] = {}
            for row in rows:
                facet = str(row.get("facet", ""))
                difficulty = str(row.get("difficulty", ""))
                by_facet.setdefault(facet, {})
                by_facet[facet][difficulty] = by_facet[facet].get(difficulty, 0) + 1
            quotas = EXPECTED_FACET_QUOTAS[expected_split]
            for facet, counts in sorted(by_facet.items()):
                for difficulty, expected_per_facet in quotas.items():
                    if counts.get(difficulty, 0) != expected_per_facet:
                        blockers.append(
                            f"{filename}/{facet}: expected {expected_per_facet} "
                            f"{difficulty} rows, found {counts.get(difficulty, 0)}"
                        )
        for row in rows:
            item_id = str(row.get("item_id", ""))
            if row.get("split") != expected_split:
                blockers.append(
                    f"{filename}/{item_id}: split={row.get('split')!r}, expected {expected_split!r}"
                )
            if row.get("used_for_selection") is True and expected_split == "confirm":
                blockers.append(f"{filename}/{item_id}: confirmation rows cannot be used for selection")
            if str(row.get("family_id")) in calibration_families:
                overlap_families.append(f"{filename}/{item_id}")
            for role_name in ROLE_NAMES:
                key = row[role_name]["key"]
                identity = (str(key["kind"]), str(key["id"]), int(key["face_idx"]))
                if identity in calibration_keys:
                    overlap_keys.append(f"{filename}/{item_id}/{role_name}")

    if overlap_keys:
        blockers.append(
            f"calibration role keys leak into other splits: {overlap_keys[:5]}"
        )
    if overlap_families:
        blockers.append(
            f"calibration families leak into other splits: {overlap_families[:5]}"
        )

    scored_present = all((benchmark_dir / f"{split}.jsonl").is_file() for split in SCORED_SPLITS)
    review_report = _audit_scored_reviews(
        benchmark_dir=benchmark_dir, rows_by_split=rows_by_split, blockers=blockers
    )
    return {
        "split_files": present,
        "scored_banks_present": scored_present,
        "role_key_overlaps": overlap_keys,
        "family_overlaps": overlap_families,
        "scored_reviews": review_report,
    }


def _render_evidence(
    rows: Iterable[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Check that each decisive excerpt survives the base ``oracle_only_v1`` recipe.

    Calibration v2 rows are authored excerpts with no face metadata, so
    ``structured_v1`` is not applicable and is reported as such rather than as a
    defect.  Linked-face and referenced-object evidence is reviewer-only by policy
    and is recorded as ``evidence_not_rendered`` without changing the key.
    """
    records: list[dict[str, Any]] = []
    for row in rows:
        item_id = str(row["item_id"])
        row_hash = sha256_bytes(_canonical(row))
        for role_name in ROLE_NAMES:
            role = row[role_name]
            for evidence_index, evidence in enumerate(role.get("evidence", [])):
                evidence_type = str(evidence.get("evidence_type"))
                excerpt = str(evidence.get("excerpt", ""))
                base = {
                    "item_id": item_id,
                    "row_sha256": row_hash,
                    "recipe": RENDER_RECIPE,
                    "recipe_config_id": RENDER_RECIPE_CONFIG_ID,
                    "role": role_name,
                    "evidence_index": evidence_index,
                    "evidence_type": evidence_type,
                }
                if evidence_type in {"referenced_object", "linked_face"}:
                    records.append(
                        {
                            **base,
                            "status": "evidence_not_rendered",
                            "reason": "context evidence is reviewer-only for base recipes",
                        }
                    )
                    continue
                try:
                    document = render_base_recipe(
                        {"canonical_rules": excerpt, "type_line": "Unknown"},
                        RENDER_RECIPE,
                    )
                except ValidationError as exc:
                    records.append(
                        {
                            **base,
                            "status": "render_defect",
                            "reason": str(exc),
                        }
                    )
                    continue
                status = "rendered" if excerpt in document else "render_defect"
                record = {
                    **base,
                    "status": status,
                    "document_sha256": sha256_bytes(document.encode("utf-8")),
                }
                if status != "rendered":
                    record["reason"] = "decisive excerpt is absent from the rendered document"
                records.append(record)
                records.append(
                    {
                        **base,
                        "recipe": "structured_v1",
                        "recipe_config_id": "structured_v1:base",
                        "status": "not_applicable",
                        "reason": "authored calibration excerpt has no face metadata for structured_v1",
                    }
                )
    return records


def audit_phase1(
    *,
    benchmark_dir: Path | str,
    schema_path: Path | str,
    repo_root: Path | str | None = None,
    require_passed: bool = False,
) -> dict[str, Any]:
    """Audit the frozen calibration bank and report the truthful C1 status."""
    directory = Path(benchmark_dir)
    root = Path(repo_root) if repo_root is not None else directory.parent
    blockers: list[str] = []

    manifest_path = directory / "manifest.json"
    bank_path = directory / "calibration.jsonl"
    review_path = directory / "review_log.jsonl"
    source_manifest_path = directory / "source_manifest.json"
    authored_path = directory / "authored_calibration_source.json"

    if not _require_file(manifest_path, "benchmark manifest", blockers):
        return _report(directory, blockers, require_passed)
    manifest = load_json(manifest_path)

    if manifest.get("schema_version") != "1.0":
        blockers.append("benchmark manifest schema_version must be '1.0'")
    if manifest.get("frozen") is not True:
        blockers.append("benchmark manifest is not frozen")
    calibration_meta = manifest.get("calibration", {})
    if calibration_meta.get("item_count") != len(CALIBRATION_ITEMS):
        blockers.append("benchmark manifest calibration item_count must be 36")
    if calibration_meta.get("items") != list(CALIBRATION_ITEMS):
        blockers.append("benchmark manifest calibration item list must be CAL-01..CAL-36")
    if manifest.get("approval", {}).get("answers_agree") != len(CALIBRATION_ITEMS):
        blockers.append("benchmark manifest approval.answers_agree must be 36")
    if manifest.get("status") != "tentative_approved":
        if manifest.get("status") != "approved":
            blockers.append(f"unexpected benchmark status: {manifest.get('status')!r}")

    calibration_section = manifest.get("calibration", {})
    expected_bank_hash = calibration_section.get("sha256")
    bank_hash = _check_hash(bank_path, expected_bank_hash, "calibration bank", blockers)
    review_hash = _check_hash(
        review_path,
        manifest.get("review_log", {}).get("sha256"),
        "review log",
        blockers,
    )
    source_hash = _check_hash(
        source_manifest_path,
        manifest.get("source_manifest_sha256"),
        "source manifest",
        blockers,
    )
    authored_hash = _check_hash(
        authored_path,
        manifest.get("authored_source_sha256"),
        "authored source bank",
        blockers,
    )

    approval = manifest.get("approval", {})
    for key, filename in (
        ("review_source_sha256", "review_pack.1.reviewed.md"),
        ("amendments_sha256", "review_amendments.json"),
    ):
        expected = approval.get(key)
        _check_hash(directory / filename, expected, filename, blockers)

    if not bank_path.is_file():
        return _report(directory, blockers, require_passed)

    rows = load_jsonl(bank_path)
    actual_ids = [str(row.get("item_id", "")) for row in rows]
    if actual_ids != list(CALIBRATION_ITEMS):
        blockers.append(
            "calibration bank must contain exactly CAL-01 through CAL-36 in order"
        )
    if len(set(actual_ids)) != len(actual_ids):
        blockers.append("calibration bank contains duplicate item IDs")
    if any(row.get("split") != "calibration" for row in rows):
        blockers.append("calibration bank contains a non-calibration split row")
    if any(row.get("used_for_selection") is not False for row in rows):
        blockers.append("calibration rows may not be used for selection")
    if any(row.get("source_kind") != "authored_fixture" for row in rows):
        blockers.append("calibration v2 rows must be authored fixtures")

    source_manifest = load_source_manifest(source_manifest_path)
    source_file_hashes: dict[str, str] = {}
    for source in source_manifest["sources"]:
        path = _resolve_manifest_path(root, str(source["path"]))
        if not path.is_file():
            # The Scryfall snapshot is intentionally ignored by git; it is not a
            # calibration input, so a missing archive is a warning, not a blocker.
            if source.get("kind") == "scryfall_oracle_cards":
                source_file_hashes[str(source["source_id"])] = "missing_ignored_source"
                continue
            blockers.append(f"pinned source is missing: {path}")
            continue
        actual = sha256_file(path)
        if actual != source.get("sha256"):
            blockers.append(f"pinned source hash mismatch: {path}")
        source_file_hashes[str(source["source_id"])] = actual

    try:
        sources = load_authored_sources(authored_path)
        validation = validate_benchmark_rows(
            rows,
            sources,
            schema_path,
            expected_item_ids=CALIBRATION_ITEMS,
        )
        validation_error = None
    except (ValidationError, ValueError) as exc:
        validation = None
        validation_error = str(exc)
        blockers.append(f"semantic validation failed: {exc}")

    reviews = load_jsonl(review_path) if review_path.is_file() else []
    amendments_sha = (
        sha256_file(directory / "review_amendments.json")
        if (directory / "review_amendments.json").is_file()
        else None
    )
    review_report = _audit_review_log(
        rows=rows,
        reviews=reviews,
        bank_hash=bank_hash or "",
        amendments_sha256=amendments_sha,
        review_source_sha256=(
            sha256_file(directory / "review_pack.1.reviewed.md")
            if (directory / "review_pack.1.reviewed.md").is_file()
            else None
        ),
        blockers=blockers,
    )

    split_report = _audit_split_isolation(
        benchmark_dir=directory,
        calibration_rows=rows,
        schema_path=schema_path,
        blockers=blockers,
    )

    render_records = _render_evidence(rows)
    render_defects = [item for item in render_records if item["status"] == "render_defect"]
    if render_defects:
        blockers.append(
            f"{len(render_defects)} decisive evidence excerpts failed rendering"
        )

    # C1 requires independent human approval plus all scored banks.  A tentative
    # tool-assisted log is structurally useful but never sufficient.
    final_approval = (
        review_report["final_human_approvals"] == len(CALIBRATION_ITEMS)
        and review_report["tentative_approvals"] == 0
        and manifest.get("status") == "approved"
    )
    if not final_approval:
        blockers.append(
            "calibration approvals are not final independent human approvals"
        )
    if not split_report["scored_banks_present"]:
        blockers.append("development and confirmation banks are not both present")

    passed = final_approval and split_report["scored_banks_present"] and not blockers

    report = {
        "schema_version": "card_embeddings.phase1_audit/1.0",
        "checkpoint": "C1",
        "status": "passed" if passed else "blocked",
        "tentative": not final_approval,
        "item_count": len(rows),
        "items": actual_ids,
        "manifest_status": manifest.get("status"),
        "approval_kind": approval.get("kind"),
        "bank_sha256": bank_hash,
        "review_log_sha256": review_hash,
        "source_manifest_sha256": source_hash,
        "authored_source_sha256": authored_hash,
        "source_files": source_file_hashes,
        "validation": validation,
        "validation_error": validation_error,
        "review": review_report,
        "splits": split_report,
        "render_evidence": {
            "recipe": RENDER_RECIPE,
            "record_count": len(render_records),
            "rendered": sum(1 for item in render_records if item["status"] == "rendered"),
            "reviewer_only": sum(
                1 for item in render_records if item["status"] == "evidence_not_rendered"
            ),
            "not_applicable": sum(
                1 for item in render_records if item["status"] == "not_applicable"
            ),
            "defects": len(render_defects),
        },
        "blockers": blockers,
        "next_allowed_action": (
            "C1 is blocked; do not run benchmark encoding or benchmark scoring."
            if not passed
            else "C1 passed; record the evidence and proceed to the gated Phase 2/3 steps."
        ),
    }
    report["_render_records"] = render_records
    if require_passed and not passed:
        raise ValidationError("C1 has not passed: " + "; ".join(blockers))
    return report


def _report(
    directory: Path,
    blockers: list[str],
    require_passed: bool,
) -> dict[str, Any]:
    report = {
        "schema_version": "card_embeddings.phase1_audit/1.0",
        "checkpoint": "C1",
        "status": "blocked",
        "tentative": True,
        "benchmark_dir": str(directory),
        "blockers": blockers,
        "next_allowed_action": "C1 is blocked; do not run benchmark encoding or benchmark scoring.",
        "_render_records": [],
    }
    if require_passed:
        raise ValidationError("C1 has not passed: " + "; ".join(blockers))
    return report


def write_phase1_report(
    *,
    report: dict[str, Any],
    out_path: Path | str,
    render_evidence_path: Path | str | None = None,
) -> None:
    """Write the audit report and bind the exact ``render_evidence.jsonl`` bytes."""
    public = {key: value for key, value in report.items() if not key.startswith("_")}
    if render_evidence_path is not None:
        records = report.get("_render_records", [])
        payload = dump_jsonl(records)
        evidence_path = Path(render_evidence_path)
        atomic_write_bytes(evidence_path, payload)
        public = dict(public)
        public["render_evidence"] = {
            **public["render_evidence"],
            "path": str(evidence_path),
            "sha256": sha256_bytes(payload),
        }
    atomic_write_bytes(Path(out_path), canonical_json_bytes(public) + b"\n")
