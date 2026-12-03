from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from card_embeddings.answer_key import DEFAULT_SCHEMA_PATH
from card_embeddings.canonical import (
    canonical_json_bytes,
    load_jsonl,
    sha256_file,
)
from card_embeddings.phase1 import audit_phase1, write_phase1_report

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / "benchmark"


def _copy_benchmark(tmp_path: Path) -> Path:
    destination = tmp_path / "benchmark"
    shutil.copytree(BENCHMARK, destination)
    return destination


def test_current_calibration_audit_is_truthfully_blocked() -> None:
    report = audit_phase1(
        benchmark_dir=BENCHMARK,
        schema_path=DEFAULT_SCHEMA_PATH,
        repo_root=ROOT,
    )
    assert report["checkpoint"] == "C1"
    assert report["status"] == "blocked"
    assert report["tentative"] is True
    assert report["item_count"] == 36
    assert report["review"]["tentative_approvals"] == 36
    assert report["review"]["final_human_approvals"] == 0
    assert report["render_evidence"]["defects"] == 0
    assert report["render_evidence"]["rendered"] == 108
    assert report["render_evidence"]["reviewer_only"] == 4
    assert any("not final independent human approvals" in b for b in report["blockers"])
    assert any("dev.jsonl" in b for b in report["blockers"])
    assert any("confirm.jsonl" in b for b in report["blockers"])


def test_audit_detects_a_tampered_bank_hash(tmp_path: Path) -> None:
    benchmark = _copy_benchmark(tmp_path)
    rows = load_jsonl(benchmark / "calibration.jsonl")
    rows[0]["rationale"] = rows[0]["rationale"] + " tampered"
    (benchmark / "calibration.jsonl").write_bytes(
        b"".join(canonical_json_bytes(row) + b"\n" for row in rows)
    )
    report = audit_phase1(
        benchmark_dir=benchmark, schema_path=DEFAULT_SCHEMA_PATH, repo_root=ROOT
    )
    assert report["status"] == "blocked"
    assert any("calibration bank hash mismatch" in b for b in report["blockers"])
    assert any("row_sha256 is not bound" in b for b in report["blockers"])


def test_final_human_approval_is_recognised_but_still_requires_scored_banks(
    tmp_path: Path,
) -> None:
    benchmark = _copy_benchmark(tmp_path)
    reviews = load_jsonl(benchmark / "review_log.jsonl")
    for review in reviews:
        review["tentative"] = False
        review["approval_kind"] = "human_benchmark_review"
    (benchmark / "review_log.jsonl").write_bytes(
        b"".join(canonical_json_bytes(row) + b"\n" for row in reviews)
    )
    manifest = json.loads((benchmark / "manifest.json").read_text())
    manifest["status"] = "approved"
    manifest["review_log"]["sha256"] = sha256_file(benchmark / "review_log.jsonl")
    (benchmark / "manifest.json").write_bytes(canonical_json_bytes(manifest) + b"\n")

    report = audit_phase1(
        benchmark_dir=benchmark, schema_path=DEFAULT_SCHEMA_PATH, repo_root=ROOT
    )
    assert report["review"]["final_human_approvals"] == 36
    assert report["review"]["tentative_approvals"] == 0
    assert report["status"] == "blocked"
    assert not any("not final independent human approvals" in b for b in report["blockers"])
    assert any("dev.jsonl" in b for b in report["blockers"])


def test_empty_scored_banks_do_not_open_c1(tmp_path: Path) -> None:
    benchmark = _copy_benchmark(tmp_path)
    (benchmark / "dev.jsonl").write_text("")
    (benchmark / "confirm.jsonl").write_text("")
    (benchmark / "diagnostics.jsonl").write_text("")
    report = audit_phase1(
        benchmark_dir=benchmark, schema_path=DEFAULT_SCHEMA_PATH, repo_root=ROOT
    )
    assert report["status"] == "blocked"
    assert sum("split bank is empty" in b for b in report["blockers"]) == 3
    assert report["splits"]["scored_banks_present"] is True


def test_write_report_separates_render_evidence(tmp_path: Path) -> None:
    report = audit_phase1(
        benchmark_dir=BENCHMARK, schema_path=DEFAULT_SCHEMA_PATH, repo_root=ROOT
    )
    out = tmp_path / "audit.json"
    evidence = tmp_path / "render_evidence.jsonl"
    write_phase1_report(report=report, out_path=out, render_evidence_path=evidence)
    public = json.loads(out.read_text())
    assert "_render_records" not in public
    records = load_jsonl(evidence)
    assert len(records) == report["render_evidence"]["record_count"]
    assert {record["status"] for record in records} == {
        "rendered",
        "not_applicable",
        "evidence_not_rendered",
    }


def test_audit_require_passed_fails_closed() -> None:
    from card_embeddings.errors import ValidationError

    with pytest.raises(ValidationError, match="C1 has not passed"):
        audit_phase1(
            benchmark_dir=BENCHMARK,
            schema_path=DEFAULT_SCHEMA_PATH,
            repo_root=ROOT,
            require_passed=True,
        )
