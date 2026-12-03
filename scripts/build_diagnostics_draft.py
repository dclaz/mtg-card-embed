"""Build the 24 synthetic diagnostics drafts for human review."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from card_embeddings.answer_key import row_sha256, validate_benchmark_rows
from card_embeddings.canonical import canonical_json_bytes, dump_jsonl, sha256_bytes, sha256_file
from card_embeddings.sources import load_authored_sources

OUT = ROOT / "benchmark" / "diagnostics.draft.jsonl"
SOURCE = ROOT / "benchmark" / "authored_diagnostics_source.json"
PACK = ROOT / "benchmark" / "review_pack.diagnostics.md"
MANIFEST = ROOT / "benchmark" / "diagnostics.draft.manifest.json"
SOURCE_ID = "authored_diagnostics_v1"

QUESTIONS = {
    "trigger_event": "Which candidate shares the anchor's trigger event?",
    "affected_player_set": "Which candidate affects the same player set as the anchor?",
    "zone": "Which candidate uses the same source or destination zone as the anchor?",
    "target_eligibility": "Which candidate has the same targeting restriction as the anchor?",
    "operation": "Which candidate performs the same operation as the anchor?",
    "duration": "Which candidate has the same duration as the anchor?",
}

CASES: list[dict[str, Any]] = [
    # trigger_event
    {"facet":"trigger_event","values":("enters","dies"),"anchor":"When this creature enters, draw a card.","positive":"Whenever this creature enters, you draw a card.","negative":"When this creature dies, draw a card."},
    {"facet":"trigger_event","values":("attacks","blocks"),"anchor":"Whenever this creature attacks, it gets +1/+0 until end of turn.","positive":"This creature gets +1/+0 until end of turn whenever it attacks.","negative":"Whenever this creature blocks, it gets +1/+0 until end of turn."},
    {"facet":"trigger_event","values":("casts","enters"),"anchor":"Whenever you cast an instant or sorcery spell, scry 1.","positive":"Whenever you cast an instant or sorcery spell, look at the top card of your library.","negative":"When this creature enters, scry 1."},
    {"facet":"trigger_event","values":("upkeep","end_step"),"anchor":"At the beginning of your upkeep, draw a card.","positive":"At the beginning of your upkeep, you draw a card.","negative":"At the beginning of your end step, draw a card."},
    # affected_player_set
    {"facet":"affected_player_set","values":("each_opponent","target_opponent"),"anchor":"Each opponent loses 1 life.","positive":"Every opponent loses 1 life.","negative":"Target opponent loses 1 life."},
    {"facet":"affected_player_set","values":("each_player","each_opponent"),"anchor":"Each player draws a card.","positive":"Every player draws a card.","negative":"Each opponent draws a card."},
    {"facet":"affected_player_set","values":("target_player","target_opponent"),"anchor":"Target player draws a card.","positive":"Target player draws one card.","negative":"Target opponent draws a card."},
    {"facet":"affected_player_set","values":("each_opponent","each_player"),"anchor":"Each opponent discards a card.","positive":"Every opponent discards a card.","negative":"Each player discards a card."},
    # zone
    {"facet":"zone","values":("from_graveyard_to_hand","from_graveyard_to_battlefield"),"anchor":"Return target creature card from your graveyard to your hand.","positive":"Put target creature card from your graveyard into your hand.","negative":"Return target creature card from your graveyard to the battlefield."},
    {"facet":"zone","values":("from_graveyard_to_battlefield","from_graveyard_to_hand"),"anchor":"Return target creature card from your graveyard to the battlefield.","positive":"Put target creature card from your graveyard onto the battlefield.","negative":"Return target creature card from your graveyard to your hand."},
    {"facet":"zone","values":("from_exile_to_graveyard","from_exile_to_hand"),"anchor":"Put target card from exile into its owner's graveyard.","positive":"Move target exiled card to its owner's graveyard.","negative":"Put target card from exile into its owner's hand."},
    {"facet":"zone","values":("from_library_to_hand","from_graveyard_to_hand"),"anchor":"Search your library for a card, reveal it, and put it into your hand.","positive":"Search your library for a card and put it into your hand.","negative":"Return target creature card from your graveyard to your hand."},
    # target_eligibility
    {"facet":"target_eligibility","values":("nonland_permanent","any_permanent"),"anchor":"Destroy target nonland permanent.","positive":"Destroy target permanent that isn't a land.","negative":"Destroy target permanent."},
    {"facet":"target_eligibility","values":("opponent_controls","you_control"),"anchor":"Destroy target creature an opponent controls.","positive":"Destroy target creature you don't control.","negative":"Destroy target creature you control."},
    {"facet":"target_eligibility","values":("creature","artifact_or_enchantment"),"anchor":"Exile target creature.","positive":"Exile a target creature.","negative":"Exile target artifact or enchantment."},
    {"facet":"target_eligibility","values":("creature","any_permanent"),"anchor":"Tap target creature.","positive":"Tap a target creature.","negative":"Tap target permanent."},
    # operation
    {"facet":"operation","values":("exile","destroy"),"anchor":"Exile target creature.","positive":"Exile target creature.","negative":"Destroy target creature."},
    {"facet":"operation","values":("draw","mill"),"anchor":"Draw two cards.","positive":"Draw two cards.","negative":"Mill two cards."},
    {"facet":"operation","values":("damage","lose_life"),"anchor":"This spell deals 2 damage to target player.","positive":"This spell deals 2 damage to target player.","negative":"Target player loses 2 life."},
    {"facet":"operation","values":("destroy","return"),"anchor":"Destroy target artifact.","positive":"Destroy target artifact.","negative":"Return target artifact to its owner's hand."},
    # duration
    {"facet":"duration","values":("end_of_turn","next_turn"),"anchor":"Target creature gets +2/+2 until end of turn.","positive":"Target creature gets +2/+2 until the end of this turn.","negative":"Target creature gets +2/+2 until your next turn."},
    {"facet":"duration","values":("while_condition","end_of_turn"),"anchor":"Target creature gets +2/+2 for as long as you control an artifact.","positive":"Target creature gets +2/+2 while you control an artifact.","negative":"Target creature gets +2/+2 until end of turn."},
    {"facet":"duration","values":("end_of_next_turn","end_of_turn"),"anchor":"You may play the exiled card until the end of your next turn.","positive":"You may play the exiled card until your next turn ends.","negative":"You may play the exiled card this turn."},
    {"facet":"duration","values":("end_of_combat","end_of_turn"),"anchor":"Target creature gets +2/+2 until end of combat.","positive":"Target creature gets +2/+2 until combat ends.","negative":"Target creature gets +2/+2 until end of turn."},
]


def main() -> None:
    entities: dict[str, dict[str, str]] = {}
    rows: list[dict[str, Any]] = []
    for index, case in enumerate(CASES, start=1):
        item_id = f"DIAG-{index:02d}"
        roles: dict[str, Any] = {}
        for role_name in ("anchor", "candidate_a", "candidate_b"):
            entity = f"{item_id}/{role_name}"
            text = case["anchor"] if role_name == "anchor" else case["positive"] if role_name == "candidate_a" else case["negative"]
            entities[entity] = {"rules_text": text}
            raw = text.encode("utf-8")
            roles[role_name] = {
                "key": {"kind": "authored_fixture", "id": entity, "face_idx": 0, "source_id": SOURCE_ID},
                "normalized_value": case["values"][0] if role_name in {"anchor", "candidate_a"} else case["values"][1],
                "evidence": [{
                    "evidence_type": "authored_excerpt",
                    "source_id": SOURCE_ID,
                    "entity_key": entity,
                    "field": "rules_text",
                    "raw_sha256": sha256_bytes(raw),
                    "excerpt": text,
                    "span": {"start_byte": 0, "end_byte": len(raw)},
                }],
            }
        answer_side = "A" if index % 2 else "B"
        candidate_a = roles["candidate_a"] if answer_side == "A" else roles["candidate_b"]
        candidate_b = roles["candidate_b"] if answer_side == "A" else roles["candidate_a"]
        rows.append({
            "schema_version": "1.1",
            "item_id": item_id,
            "split": "diagnostics",
            "source_kind": "authored_fixture",
            "facet": case["facet"],
            "family_id": f"diag_{case['facet']}_{index:02d}",
            "difficulty": "diagnostic",
            "question": QUESTIONS[case["facet"]],
            "answer_side": answer_side,
            "rationale": f"The anchor and the matching candidate share {case['values'][0]}; the other candidate uses {case['values'][1]}.",
            "tags": ["draft", "diagnostics", case["facet"]],
            "used_for_selection": False,
            "anchor": roles["anchor"],
            "candidate_a": candidate_a,
            "candidate_b": candidate_b,
        })
    source_payload = {
        "schema_version": "card_embeddings.authored_source/1.0",
        "source_id": SOURCE_ID,
        "namespace": "benchmark",
        "provenance": "authored_fixture",
        "description": "Authored diagnostics draft; not an approval record.",
        "entities": entities,
    }
    SOURCE.write_bytes(canonical_json_bytes(source_payload) + b"\n")
    report = validate_benchmark_rows(
        rows,
        load_authored_sources(SOURCE),
        expected_item_ids=[f"DIAG-{i:02d}" for i in range(1, 25)],
    )
    if report["item_count"] != 24:
        raise SystemExit("diagnostics count is not 24")
    OUT.write_bytes(dump_jsonl(rows))
    lines = ["# EMB-1 diagnostics review pack (draft)", "", "Synthetic minimal pairs for human review; not approved.", ""]
    for row in rows:
        lines += [
            f"## {row['item_id']} — {row['facet']}",
            "",
            f"**Question:** {row['question']}",
            f"**Row SHA-256:** `{row_sha256(row)}`",
            "",
        ]
        for role_name, label in (("anchor","Anchor"),("candidate_a","Candidate A"),("candidate_b","Candidate B")):
            lines += [f"### {label}", "", "```text", row[role_name]["evidence"][0]["excerpt"], "```", ""]
        lines += [f"**Proposed answer:** `{row['answer_side']}`", f"**Proposed rationale:** {row['rationale']}", "", "---", ""]
    PACK.write_text("\n".join(lines), encoding="utf-8")
    manifest = {
        "schema_version": "card_embeddings.diagnostics_draft/1.0",
        "status": "draft_pending_human_review",
        "item_count": len(rows),
        "diagnostics_sha256": sha256_file(OUT),
        "source_sha256": sha256_file(SOURCE),
        "review_pack_sha256": sha256_file(PACK),
        "note": "Synthetic diagnostics draft only; not approved and not a scored bank.",
    }
    MANIFEST.write_bytes(canonical_json_bytes(manifest) + b"\n")
    print(json.dumps({"ok": True, **manifest}, sort_keys=True))


if __name__ == "__main__":
    main()
