"""Build the clean human-review pack with an answer key at the end."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "benchmark" / "calibration.draft.jsonl"
OUTPUT = ROOT / "benchmark" / "review_pack.1.md"


def row_sha256(row: dict[str, Any]) -> str:
    payload = json.dumps(
        row,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()

ROLE_LABELS = {
    "anchor": "Anchor",
    "candidate_a": "Candidate A",
    "candidate_b": "Candidate B",
}


def _load_rows() -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in BANK.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _evidence_label(row: dict[str, Any], role_name: str, index: int) -> str:
    evidence = row[role_name]["evidence"][index]
    kind = evidence["evidence_type"]
    if row["item_id"] == "CAL-21" and kind == "referenced_object":
        return "Token definition"
    if kind == "linked_face":
        return "Linked face"
    if kind == "referenced_object":
        return "Referenced object"
    return "Additional evidence"


def _write_role(lines: list[str], row: dict[str, Any], role_name: str) -> None:
    lines.extend([f"**{ROLE_LABELS[role_name]}**", ""])
    for index, evidence in enumerate(row[role_name]["evidence"]):
        if index > 0:
            lines.extend([f"**{_evidence_label(row, role_name, index)}:**", ""])
        lines.extend(["```text", evidence["excerpt"], "```", ""])


def build() -> None:
    rows = _load_rows()
    if [row["item_id"] for row in rows] != [f"CAL-{n:02d}" for n in range(1, 37)]:
        raise SystemExit("review pack requires CAL-01 through CAL-36 in order")

    lines = [
        "# EMB-1 calibration review pack",
        "",
        "Choose which candidate matches the anchor on the property in the question. "
        "Record your answer before opening the answer key at the end. Use the text shown, "
        "not embedding scores. This pack is review material, not a sign-off record.",
        "",
        "Each case shows its current row SHA-256 so an approval can be bound to the exact revision.",
        "",
        "## Calibration cases: CAL-01–CAL-36",
        "",
    ]

    for row in rows:
        lines.extend(
            [
                f"### {row['item_id']}",
                "",
                f"**Facet:** `{row['facet']}`  ",
                f"**Row SHA-256:** `{row_sha256(row)}`",
                "",
                f"**Question:** {row['question']}",
                "",
            ]
        )
        for role_name in ("anchor", "candidate_a", "candidate_b"):
            _write_role(lines, row, role_name)
        lines.extend(["**Your answer:** ____", "", "---", ""])

    lines.extend(
        [
            "## Answer key",
            "",
            "| Case | Answer | Why |",
            "|---|:---:|---|",
        ]
    )
    for row in rows:
        rationale = str(row["rationale"]).replace("|", "\\|")
        lines.append(f"| {row['item_id']} | {row['answer_side']} | {rationale} |")
    lines.extend(
        [
            "",
            "## Hash binding",
            "",
            "The answer key is valid only for the row hashes shown above. "
            "Any answer, evidence or wording change requires regenerating this pack and a fresh review.",
            "",
        ]
    )
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    build()
