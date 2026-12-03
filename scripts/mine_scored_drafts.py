"""Mine real-card dev/confirm drafts from the pinned Scryfall snapshot.

These are drafts for human review. The script never writes final `dev.jsonl` or
`confirm.jsonl`, and never creates approvals.
"""

from __future__ import annotations

import gzip
import json
import random
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from card_embeddings.canonical import (
    canonical_json_bytes,
    dump_jsonl,
    sha256_bytes,
    sha256_file,
)
from card_embeddings.answer_key import row_sha256, validate_benchmark_rows
from card_embeddings.sources import load_scryfall_sources

SOURCE_MANIFEST = ROOT / "benchmark" / "source_manifest.json"
OUT_DEV = ROOT / "benchmark" / "dev.draft.jsonl"
OUT_CONFIRM = ROOT / "benchmark" / "confirm.draft.jsonl"
OUT_MANIFEST = ROOT / "benchmark" / "scored_drafts_manifest.json"
OUT_PACK = ROOT / "benchmark" / "review_pack.dev_confirm.md"
SEED = 20261203

FACETS = (
    "trigger_event",
    "affected_player_set",
    "zone",
    "target_eligibility",
    "operation",
    "duration",
)
QUESTIONS = {
    "trigger_event": "Which candidate shares the anchor's trigger event?",
    "affected_player_set": "Which candidate affects the same player set as the anchor?",
    "zone": "Which candidate uses the same source or destination zone as the anchor?",
    "target_eligibility": "Which candidate has the same targeting restriction as the anchor?",
    "operation": "Which candidate performs the same operation as the anchor?",
    "duration": "Which candidate has the same duration as the anchor?",
}
VALUE_LABELS = {
    "enters": "enters the battlefield", "dies": "dies", "attacks": "attacks",
    "casts": "casts a spell", "leaves_battlefield": "leaves the battlefield",
    "upkeep": "upkeep", "end_step": "end step",
    "each_opponent": "each opponent", "each_player": "each player",
    "target_opponent": "one target opponent", "target_player": "one target player",
    "from_graveyard": "from the graveyard", "to_graveyard": "to the graveyard",
    "from_battlefield": "from the battlefield", "to_battlefield": "to the battlefield",
    "from_exile": "from exile", "to_hand": "to a hand", "from_library": "from the library",
    "target_creature": "target creature", "target_nonland": "target nonland permanent",
    "target_permanent": "target permanent", "target_artifact_enchantment": "target artifact or enchantment",
    "opponent_controls": "controlled by an opponent", "you_control": "controlled by you",
    "destroy": "destroy", "exile": "exile", "draw": "draw", "mill": "mill",
    "discard": "discard", "sacrifice": "sacrifice", "counter": "counter",
    "return": "return", "tap": "tap", "untap": "untap", "damage": "damage",
    "lose_life": "life loss", "create": "create", "put_counter": "put a counter",
    "end_of_turn": "until end of turn", "next_turn": "until your next turn",
    "end_of_next_turn": "until the end of your next turn", "while_condition": "for as long as a condition holds",
    "this_turn": "this turn", "end_of_combat": "until end of combat",
}
PATTERNS = {
    "trigger_event": {
        "enters": r"\b(?:when|whenever)\b[^.]*\benter(?:s|ed|ing)?\b",
        "dies": r"\b(?:when|whenever)\b[^.]*\bdie(?:s|d)?\b",
        "attacks": r"\b(?:when|whenever)\b[^.]*\battack(?:s|ed|ing)?\b",
        "casts": r"\b(?:when|whenever)\b[^.]*\bcast(?:s|ing)?\b[^.]*\bspell\b",
        "leaves_battlefield": r"\b(?:when|whenever)\b[^.]*\bleav(?:es|ing) the battlefield\b",
        "upkeep": r"\bat the beginning of (?:your|each player's|the) upkeep\b",
        "end_step": r"\bat the beginning of (?:your|each player's|the) end step\b",
    },
    "affected_player_set": {
        "each_opponent": r"\beach opponent\b",
        "each_player": r"\beach player\b",
        "target_opponent": r"\btarget opponent\b",
        "target_player": r"\btarget player\b",
    },
    "zone": {
        "from_graveyard": r"\bfrom (?:your|a|their|his or her) graveyard\b",
        "to_graveyard": r"\binto (?:your|a|their|his or her) graveyard\b",
        "from_battlefield": r"\bfrom the battlefield\b",
        "to_battlefield": r"\bonto the battlefield\b|\bto the battlefield\b",
        "from_exile": r"\bfrom exile\b",
        "to_hand": r"\binto (?:your|a|their|his or her) hand\b",
        "from_library": r"\bfrom (?:your|a|their|his or her) library\b",
    },
    "target_eligibility": {
        "target_creature": r"\btarget creature\b",
        "target_nonland": r"\btarget nonland permanent\b",
        "target_permanent": r"\btarget permanent\b",
        "target_artifact_enchantment": r"\btarget artifact or enchantment\b",
        "opponent_controls": r"\btarget (?:creature|permanent|artifact|enchantment)[^.]*\b(?:an opponent controls|you don't control)\b",
        "you_control": r"\btarget (?:creature|permanent|artifact|enchantment)[^.]*\byou control\b",
    },
    "operation": {
        "destroy": r"\bdestroy(?:s|ed|ing)?\b", "exile": r"\bexil(?:e|es|ed|ing)\b", "draw": r"\bdraw(?:s|ing|n)?\b",
        "mill": r"\bmill(?:s|ed|ing)?\b", "discard": r"\bdiscard(?:s|ed|ing)?\b", "sacrifice": r"\bsacrific(?:e|es|ed|ing)\b",
        "counter": r"\bcounter(?:s|ed|ing)? target\b", "return": r"\breturn(?:s|ed|ing)?\b", "tap": r"\btap(?:s|ped|ping)?\b",
        "untap": r"\buntap(?:s|ped|ping)?\b", "damage": r"\bdeals? \w+ damage\b",
        "lose_life": r"\blos(?:e|es|ing) \w+ life\b", "create": r"\bcreat(?:e|es|ed|ing)\b",
        "put_counter": r"\bput(?:s|ting)?\b[^.]*\bcounter",
    },
    "duration": {
        "end_of_turn": r"\buntil end of turn\b", "next_turn": r"\buntil your next turn\b",
        "end_of_next_turn": r"\buntil the end of your next turn\b|\buntil end of your next turn\b",
        "while_condition": r"\bfor as long as\b", "this_turn": r"\bthis turn\b",
        "end_of_combat": r"\buntil end of combat\b",
    },
}
PRIORITY = {
    "trigger_event": ["enters", "dies", "attacks", "casts", "leaves_battlefield", "upkeep", "end_step"],
    "affected_player_set": ["each_opponent", "each_player", "target_opponent", "target_player"],
    "zone": ["from_graveyard", "to_graveyard", "from_battlefield", "to_battlefield", "from_exile", "to_hand", "from_library"],
    "target_eligibility": ["target_creature", "target_nonland", "target_permanent", "target_artifact_enchantment", "opponent_controls", "you_control"],
    "operation": ["destroy", "exile", "draw", "mill", "discard", "sacrifice", "counter", "return", "tap", "untap", "damage", "lose_life", "create", "put_counter"],
    "duration": ["end_of_turn", "next_turn", "end_of_next_turn", "while_condition", "this_turn", "end_of_combat"],
}


@dataclass(frozen=True)
class Card:
    oracle_id: str
    name: str
    text: str
    type_line: str
    cmc: float
    values: dict[str, tuple[str, ...]]
    primary: dict[str, str | None]
    type_category: str


def _matches(patterns: dict[str, str], text: str) -> tuple[str, ...]:
    return tuple(
        value for value, pattern in patterns.items() if re.search(pattern, text, re.IGNORECASE)
    )


def _type_category(type_line: str) -> str:
    for category in (
        "Creature", "Instant", "Sorcery", "Enchantment", "Artifact",
        "Planeswalker", "Land", "Battle",
    ):
        if category in type_line:
            return category
    return "Other"


def load_cards() -> tuple[list[Card], str]:
    manifest = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    source = next(item for item in manifest["sources"] if item["kind"] == "scryfall_oracle_cards")
    archive = ROOT / source["path"]
    cards: list[Card] = []
    with gzip.open(archive, "rt", encoding="utf-8") as handle:
        for line in handle:
            card = json.loads(line)
            if card.get("lang") not in {None, "en"}:
                continue
            if card.get("card_faces") or card.get("object") != "card":
                continue
            if card.get("layout") in {"token", "double_faced_token", "emblem", "art_series"}:
                continue
            text = str(card.get("oracle_text") or "")
            type_line = str(card.get("type_line") or "")
            legalities = card.get("legalities") or {}
            if not text or not type_line or legalities.get("commander") != "legal":
                continue
            if "paper" not in (card.get("games") or []):
                continue
            values = {facet: _matches(PATTERNS[facet], text) for facet in FACETS}
            primary = {
                facet: next(
                    (value for value in PRIORITY[facet] if value in values[facet]),
                    None,
                )
                for facet in FACETS
            }
            cards.append(
                Card(
                    oracle_id=str(card["oracle_id"]),
                    name=str(card["name"]),
                    text=text,
                    type_line=type_line,
                    cmc=float(card.get("cmc") or 0.0),
                    values=values,
                    primary=primary,
                    type_category=_type_category(type_line),
                )
            )
    return cards, str(source["source_id"])


def _pool(cards: list[Card], facet: str, value: str) -> list[Card]:
    return [card for card in cards if card.values[facet] == (value,)]


def _other_values(facet: str, value: str) -> list[str]:
    return [item for item in PATTERNS[facet] if item != value]


def _compatible(card: Card, anchor: Card, facet: str) -> bool:
    if card.type_category != anchor.type_category:
        return False
    if facet != "operation" and card.primary["operation"] != anchor.primary["operation"]:
        return False
    if facet != "trigger_event" and card.primary["trigger_event"] != anchor.primary["trigger_event"]:
        return False
    return True


def _select_triple(
    *,
    cards: list[Card],
    facet: str,
    rng: random.Random,
    used: set[str],
    difficulty: str,
) -> tuple[Card, Card, Card, str, str, str] | None:
    values = [value for value in PATTERNS[facet] if len(_pool(cards, facet, value)) >= 3]
    rng.shuffle(values)
    for value in values:
        same = [card for card in _pool(cards, facet, value) if card.oracle_id not in used]
        rng.shuffle(same)
        if len(same) < 2:
            continue
        for anchor in same[:30]:
            strict_positives = [
                card for card in same
                if card.oracle_id != anchor.oracle_id
                and card.text != anchor.text
                and _compatible(card, anchor, facet)
            ]
            relaxed_positives = [
                card for card in same
                if card.oracle_id != anchor.oracle_id
                and card.text != anchor.text
                and card.type_category == anchor.type_category
            ]
            positives = strict_positives or relaxed_positives
            if not positives:
                continue
            positive = rng.choice(positives)
            positive_mode = "strict" if strict_positives else "relaxed"
            strict_negatives = []
            relaxed_negatives = []
            trade_negatives = []
            for other in _other_values(facet, value):
                for card in _pool(cards, facet, other):
                    if card.oracle_id in used or card.oracle_id in {anchor.oracle_id, positive.oracle_id}:
                        continue
                    if card.text in {anchor.text, positive.text}:
                        continue
                    if _compatible(card, anchor, facet):
                        strict_negatives.append(card)
                    elif card.type_category == anchor.type_category:
                        relaxed_negatives.append(card)
                    else:
                        trade_negatives.append(card)
            if difficulty == "clean":
                negatives = strict_negatives or relaxed_negatives
                negative_mode = "strict" if strict_negatives else "relaxed"
            else:
                negatives = trade_negatives or relaxed_negatives
                negative_mode = "trade_off"
            if not negatives:
                continue
            negative = rng.choice(negatives)
            other_value = negative.values[facet][0]
            mode = f"{positive_mode}_{negative_mode}"
            return anchor, positive, negative, value, other_value, mode
    return None


def _row(
    *,
    item_id: str,
    split: str,
    facet: str,
    difficulty: str,
    anchor: Card,
    positive: Card,
    negative: Card,
    value: str,
    other_value: str,
    selection_mode: str,
    source_id: str,
    rng: random.Random,
    used_for_selection: bool,
) -> dict[str, Any]:
    def role(card: Card) -> dict[str, Any]:
        raw = card.text.encode("utf-8")
        return {
            "key": {
                "kind": "oracle_face",
                "id": card.oracle_id,
                "face_idx": 0,
                "source_id": source_id,
            },
            "normalized_value": value if card is not negative else other_value,
            "evidence": [
                {
                    "evidence_type": "oracle_span",
                    "source_id": source_id,
                    "entity_key": card.oracle_id,
                    "field": "oracle_text",
                    "raw_sha256": sha256_bytes(raw),
                    "excerpt": card.text,
                    "span": {"start_byte": 0, "end_byte": len(raw)},
                }
            ],
        }

    answer_side = "A" if rng.random() < 0.5 else "B"
    candidate_a = role(positive) if answer_side == "A" else role(negative)
    candidate_b = role(negative) if answer_side == "A" else role(positive)
    return {
        "schema_version": "1.1",
        "item_id": item_id,
        "split": split,
        "source_kind": "real_card",
        "facet": facet,
        "subfacet": value,
        "family_id": f"mined_{split}_{facet}_{item_id.split('-')[-1]}",
        "difficulty": difficulty,
        "question": QUESTIONS[facet],
        "answer_side": answer_side,
        "rationale": (
            f"The anchor and candidate {answer_side} both match {VALUE_LABELS.get(value, value)}; "
            f"the other candidate instead matches {VALUE_LABELS.get(other_value, other_value)}."
        ),
        "tags": ["draft", "mined", split, facet, f"value_{value}", selection_mode],
        "used_for_selection": used_for_selection,
        "anchor": role(anchor),
        "candidate_a": candidate_a,
        "candidate_b": candidate_b,
    }


def mine_split(
    *,
    cards: list[Card],
    split: str,
    clean_per_facet: int,
    trade_per_facet: int,
    source_id: str,
    seed: int,
    used: set[str],
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    rows: list[dict[str, Any]] = []
    for facet_index, facet in enumerate(FACETS, start=1):
        for index in range(clean_per_facet + trade_per_facet):
            difficulty = "clean" if index < clean_per_facet else "trade_off"
            selected = _select_triple(
                cards=cards, facet=facet, rng=rng, used=used, difficulty=difficulty
            )
            if selected is None:
                raise SystemExit(f"could not fill {split}/{facet}/{difficulty} row {index}")
            anchor, positive, negative, value, other_value, selection_mode = selected
            used.update({anchor.oracle_id, positive.oracle_id, negative.oracle_id})
            prefix = "DEV" if split == "dev" else "CONF"
            item_id = f"{prefix}-{facet_index:02d}-{index + 1:02d}"
            rows.append(
                _row(
                    item_id=item_id,
                    split=split,
                    facet=facet,
                    difficulty=difficulty,
                    anchor=anchor,
                    positive=positive,
                    negative=negative,
                    value=value,
                    other_value=other_value,
                    selection_mode=selection_mode,
                    source_id=source_id,
                    rng=rng,
                    used_for_selection=True,
                )
            )
    return rows


def write_pack(rows: list[dict[str, Any]]) -> None:
    lines = [
        "# EMB-1 scored-bank review pack (draft)",
        "",
        "This is a deterministic mining draft, not an approval record. Reviewers must",
        "verify the proposed answer against the full card text and the cited property.",
        "Do not use embedding scores for this review.",
        "",
    ]
    for row in rows:
        lines.extend(
            [
                f"## {row['item_id']} — {row['facet']} / {row['difficulty']}",
                "",
                f"**Question:** {row['question']}",
                f"**Split:** `{row['split']}`  ",
                f"**Family:** `{row['family_id']}`  ",
                f"**Row SHA-256:** `{row_sha256(row)}`",
                "",
            ]
        )
        for role_name, label in (("anchor", "Anchor"), ("candidate_a", "Candidate A"), ("candidate_b", "Candidate B")):
            role = row[role_name]
            lines.append(f"### {label}")
            lines.append(f"- Normalized value: `{role['normalized_value']}`")
            lines.append("")
            lines.append("```text")
            lines.append(role["evidence"][0]["excerpt"])
            lines.append("```")
            lines.append("")
        lines.extend(
            [
                f"**Proposed answer:** `{row['answer_side']}`",
                f"**Proposed rationale:** {row['rationale']}",
                "",
                "---",
                "",
            ]
        )
    OUT_PACK.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    cards, source_id = load_cards()
    used: set[str] = set()
    dev = mine_split(
        cards=cards, split="dev", clean_per_facet=8, trade_per_facet=2,
        source_id=source_id, seed=SEED, used=used,
    )
    confirm = mine_split(
        cards=cards, split="confirm", clean_per_facet=5, trade_per_facet=1,
        source_id=source_id, seed=SEED + 1, used=used,
    )
    rows = dev + confirm
    sources = load_scryfall_sources(
        ROOT / next(
            item["path"] for item in json.loads(SOURCE_MANIFEST.read_text())["sources"]
            if item["kind"] == "scryfall_oracle_cards"
        ),
        source_id=source_id,
        oracle_ids={
            str(row[role]["key"]["id"])
            for row in rows
            for role in ("anchor", "candidate_a", "candidate_b")
        },
    )
    report = validate_benchmark_rows(rows, sources)
    if report["item_count"] != 96:
        raise SystemExit(f"expected 96 rows, got {report['item_count']}")
    OUT_DEV.write_bytes(dump_jsonl(dev))
    OUT_CONFIRM.write_bytes(dump_jsonl(confirm))
    write_pack(rows)
    manifest = {
        "schema_version": "card_embeddings.scored_drafts/1.0",
        "status": "draft_pending_human_review",
        "item_count": len(rows),
        "dev_count": len(dev),
        "confirm_count": len(confirm),
        "dev_sha256": sha256_file(OUT_DEV),
        "confirm_sha256": sha256_file(OUT_CONFIRM),
        "review_pack_sha256": sha256_file(OUT_PACK),
        "source_manifest_sha256": sha256_file(SOURCE_MANIFEST),
        "source_id": source_id,
        "note": "Machine-mined drafts only. Not approved, not frozen, not usable for scoring until human review.",
    }
    OUT_MANIFEST.write_bytes(canonical_json_bytes(manifest) + b"\n")
    print(json.dumps({"ok": True, **manifest}, sort_keys=True))


if __name__ == "__main__":
    main()
