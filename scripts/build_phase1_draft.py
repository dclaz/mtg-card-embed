"""Build the Phase 1 calibration draft from pinned sources.

This writes a *draft* bank only. It never creates approvals or a frozen manifest.
"""

from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SOURCE_MANIFEST = ROOT / "benchmark" / "source_manifest.json"
AUTHORED_SOURCE = ROOT / "benchmark" / "authored_calibration_source.json"
DRAFT_BANK = ROOT / "benchmark" / "calibration.draft.jsonl"
DRAFT_MANIFEST = ROOT / "benchmark" / "calibration.draft.manifest.json"
REVIEW_PACK = ROOT / "benchmark" / "review_pack.draft.md"

ALL_ITEMS = [f"CAL-{number:02d}" for number in range(1, 37)]
REAL_CARD_NAMES: dict[str, str] = {}


def _source_record(kind: str) -> dict[str, Any]:
    manifest = json.loads(SOURCE_MANIFEST.read_text())
    for source in manifest["sources"]:
        if source["kind"] == kind:
            return source
    raise SystemExit(f"missing pinned source kind: {kind}")


def _canonical_bytes(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


REAL_CASES: list[dict[str, Any]] = [
    {
        "item_id": "CAL-01",
        "facet": "trigger_event",
        "subfacet": "enters_vs_dies",
        "question": "Does it trigger when this creature enters?",
        "rationale": "The anchor and candidate A trigger when the creature enters; candidate B triggers when it dies.",
        "answer_side": "A",
        "anchor": ("Gallant Citizen", "enters"),
        "positive": ("Healer of the Glade", "enters"),
        "negative": ("Anodet Lurker", "dies"),
    },
    {
        "item_id": "CAL-02",
        "facet": "trigger_event",
        "subfacet": "cast_vs_enters",
        "question": "Does it trigger on casting an instant or sorcery?",
        "rationale": "The anchor and candidate B trigger on casting an instant or sorcery spell; candidate A triggers when the creature enters.",
        "answer_side": "B",
        "anchor": ("Young Pyromancer", "cast_instant_or_sorcery"),
        "positive": ("Eyes of the Watcher", "cast_instant_or_sorcery"),
        "negative": ("Sage's Row Savant", "permanent_enters"),
    },
    {
        "item_id": "CAL-03",
        "facet": "affected_player_set",
        "subfacet": "each_opponent_vs_target_opponent",
        "question": "Does it affect each opponent, with no target?",
        "rationale": "The anchor and candidate A affect each opponent; candidate B affects one targeted opponent.",
        "answer_side": "A",
        "anchor": ("Syndicate Heavy", "each_opponent"),
        "positive": ("Burglar Rat", "each_opponent"),
        "negative": ("Ravenous Rats", "target_opponent"),
    },
    {
        "item_id": "CAL-04",
        "facet": "affected_player_set",
        "subfacet": "each_player_vs_each_opponent",
        "question": "Does it affect each player, including you?",
        "rationale": "The anchor and candidate B affect each player; candidate A affects each opponent only.",
        "answer_side": "B",
        "anchor": ("Strongarm Tactics", "each_player"),
        "positive": ("Rabid Bloodsucker", "each_player"),
        "negative": ("Vampire Spawn", "each_opponent"),
    },
    {
        "item_id": "CAL-05",
        "facet": "source_zone",
        "subfacet": "graveyard_vs_battlefield_source",
        "question": "Does it return a card from your graveyard to your hand?",
        "rationale": "The anchor and candidate A return a card from the graveyard to a hand; candidate B returns a battlefield creature to its owner's hand.",
        "answer_side": "A",
        "anchor": ("Ritual of Restoration", "graveyard_to_hand"),
        "positive": ("Adun Oakenshield", "graveyard_to_hand"),
        "negative": ("Sunscape Master", "battlefield_to_hand"),
    },
    {
        "item_id": "CAL-06",
        "facet": "destination_zone",
        "subfacet": "graveyard_to_battlefield_vs_hand",
        "question": "Does the card go from the graveyard onto the battlefield?",
        "rationale": "The anchor and candidate B move a graveyard card to the battlefield; candidate A moves it to a hand.",
        "answer_side": "B",
        "anchor": ("Sister Hospitaller", "graveyard_to_battlefield"),
        "positive": ("Argivian Restoration", "graveyard_to_battlefield"),
        "negative": ("Reconstruction", "graveyard_to_hand"),
    },
    {
        "item_id": "CAL-07",
        "facet": "target_eligibility",
        "subfacet": "opponent_controlled_vs_controller_controlled",
        "question": "Is the target limited to what an opponent controls?",
        "rationale": "The anchor and candidate A target an object an opponent controls; candidate B targets an artifact or creature you control.",
        "answer_side": "A",
        "anchor": ("Ultima Weapon", "opponent_controls"),
        "positive": ("Fall of the First Civilization", "opponent_controls"),
        "negative": ("Against All Odds", "controller_controls"),
    },
    {
        "item_id": "CAL-08",
        "facet": "target_eligibility",
        "subfacet": "nonland_vs_any_permanent",
        "question": "Is the target limited to nonland permanents?",
        "rationale": "The anchor and candidate B require a nonland permanent; candidate A can exile any permanent, including a land.",
        "answer_side": "B",
        "anchor": ("Fate of the Sun-Cryst", "nonland_permanent"),
        "positive": ("Angel of Sanctions", "nonland_permanent"),
        "negative": ("Ashen Rider", "any_permanent"),
    },
    {
        "item_id": "CAL-09",
        "facet": "operation",
        "subfacet": "exile_vs_destroy",
        "question": "Is the removal exile?",
        "rationale": "The anchor and candidate A exile the target; candidate B destroys it.",
        "answer_side": "A",
        "anchor": ("Final Death", "exile"),
        "positive": ("Revoke Existence", "exile"),
        "negative": ("Disenchant", "destroy"),
    },
    {
        "item_id": "CAL-10",
        "facet": "operation",
        "subfacet": "draw_vs_mill",
        "question": "Is the action drawing?",
        "rationale": "The anchor and candidate B draw cards; candidate A mills cards.",
        "answer_side": "B",
        "anchor": ("Divination", "draw"),
        "positive": ("Lord of Change", "draw"),
        "negative": ("Necromancer's Assistant", "mill"),
    },
    {
        "item_id": "CAL-11",
        "facet": "duration",
        "subfacet": "current_turn_vs_next_turn",
        "question": "Does it expire at end of this turn?",
        "rationale": "The anchor and candidate A expire at end of turn; candidate B lasts until your next turn begins.",
        "answer_side": "A",
        "anchor": ("Bewilder", "end_of_turn"),
        "positive": ("Unnerving Assault", "end_of_turn"),
        "negative": ("V'Ger, the Intruder", "end_of_next_turn"),
    },
    {
        "item_id": "CAL-12",
        "facet": "duration",
        "subfacet": "while_condition_vs_fixed_expiry",
        "question": "Does it last while the source stays tapped or controlled?",
        "rationale": "The anchor and candidate B last while a stated source-based condition holds; candidate A ends at a fixed point (end of turn).",
        "answer_side": "B",
        "anchor": ("Flowstone Armor", "while_condition_holds"),
        "positive": ("There and Back Again", "while_condition_holds"),
        "negative": ("Nacatl Hunt-Pride", "end_of_turn"),
    },
]


CORE_AUTHORED_CASES: list[dict[str, Any]] = [
    {"item_id": "CAL-01", "facet": "trigger_event", "subfacet": "enters_vs_dies", "question": "Does it trigger when this creature enters?", "rationale": "The anchor and candidate A trigger when the creature enters; candidate B triggers when it dies.", "answer_side": "A", "values": ("enters", "enters", "dies")},
    {"item_id": "CAL-02", "facet": "trigger_event", "subfacet": "cast_vs_enters", "question": "Does it trigger on casting an instant or sorcery?", "rationale": "The anchor and candidate B trigger on casting an instant or sorcery spell; candidate A triggers when the creature enters.", "answer_side": "B", "values": ("cast_instant_or_sorcery", "permanent_enters", "cast_instant_or_sorcery")},
    {"item_id": "CAL-03", "facet": "affected_player_set", "subfacet": "each_opponent_vs_target_opponent", "question": "Does it affect each opponent, with no target?", "rationale": "The anchor and candidate A affect each opponent; candidate B affects one targeted opponent.", "answer_side": "A", "values": ("each_opponent", "each_opponent", "target_opponent")},
    {"item_id": "CAL-04", "facet": "affected_player_set", "subfacet": "each_player_vs_each_opponent", "question": "Does it affect each player, including you?", "rationale": "The anchor and candidate B affect each player; candidate A affects each opponent only.", "answer_side": "B", "values": ("each_player", "each_opponent", "each_player")},
    {"item_id": "CAL-05", "facet": "source_zone", "subfacet": "graveyard_vs_battlefield_source", "question": "Does it return a card from your graveyard to your hand?", "rationale": "The anchor and candidate A return a card from the graveyard to a hand; candidate B returns a battlefield creature to its owner's hand.", "answer_side": "A", "values": ("graveyard_to_hand", "graveyard_to_hand", "battlefield_to_hand")},
    {"item_id": "CAL-06", "facet": "destination_zone", "subfacet": "graveyard_to_battlefield_vs_hand", "question": "Does the card go from the graveyard onto the battlefield?", "rationale": "The anchor and candidate B move a graveyard card to the battlefield; candidate A moves it to a hand.", "answer_side": "B", "values": ("graveyard_to_battlefield", "graveyard_to_hand", "graveyard_to_battlefield")},
    {"item_id": "CAL-07", "facet": "target_eligibility", "subfacet": "opponent_controlled_vs_controller_controlled", "question": "Is the target limited to what an opponent controls?", "rationale": "The anchor and candidate A target an object an opponent controls; candidate B targets an artifact you control.", "answer_side": "A", "values": ("opponent_controls", "opponent_controls", "controller_controls")},
    {"item_id": "CAL-08", "facet": "target_eligibility", "subfacet": "nonland_vs_any_permanent", "question": "Is the target limited to nonland permanents?", "rationale": "The anchor and candidate B require a nonland permanent; candidate A can exile any permanent, including a land.", "answer_side": "B", "values": ("nonland_permanent", "any_permanent", "nonland_permanent")},
    {"item_id": "CAL-09", "facet": "operation", "subfacet": "exile_vs_destroy", "question": "Is the removal exile?", "rationale": "The anchor and candidate A exile the target; candidate B destroys it.", "answer_side": "A", "values": ("exile", "exile", "destroy")},
    {"item_id": "CAL-10", "facet": "operation", "subfacet": "draw_vs_mill", "question": "Is the action drawing?", "rationale": "The anchor and candidate B draw cards; candidate A mills cards.", "answer_side": "B", "values": ("draw", "mill", "draw")},
    {"item_id": "CAL-11", "facet": "duration", "subfacet": "current_turn_vs_next_turn", "question": "Does it expire at end of this turn?", "rationale": "The anchor and candidate A expire at end of turn; candidate B lasts until your next turn begins.", "answer_side": "A", "values": ("end_of_turn", "end_of_turn", "end_of_next_turn")},
    {"item_id": "CAL-12", "facet": "duration", "subfacet": "while_condition_vs_fixed_expiry", "question": "Does it last while the source stays tapped?", "rationale": "The anchor and candidate B last while a stated source-based condition holds; candidate A ends at a fixed point (end of turn).", "answer_side": "B", "values": ("while_condition_holds", "end_of_turn", "while_condition_holds")},
]


AUTHORED_CASES: list[dict[str, Any]] = [
    {
        "item_id": "CAL-13",
        "facet": "choice_actor",
        "subfacet": "sacrifice_chooser",
        "question": "Does the sacrificing player choose what's sacrificed?",
        "rationale": "The sacrificing player chooses in the anchor and candidate A; the effect's controller chooses in candidate B.",
        "answer_side": "A",
        "values": ("sacrificing_player_chooses", "sacrificing_player_chooses", "effect_controller_chooses"),
    },
    {
        "item_id": "CAL-14",
        "facet": "selection_mechanism",
        "subfacet": "affected_creature",
        "question": "Is the creature chosen without targeting?",
        "rationale": "The anchor and candidate B choose a creature without targeting it; candidate A explicitly targets it.",
        "answer_side": "B",
        "values": ("choose_without_target", "target", "choose_without_target"),
    },
    {
        "item_id": "CAL-15",
        "facet": "optionality",
        "subfacet": "optional_draw",
        "question": "Is the draw optional?",
        "rationale": "The anchor and candidate A make the draw optional; candidate B makes it mandatory.",
        "answer_side": "A",
        "values": ("optional", "optional", "mandatory"),
    },
    {
        "item_id": "CAL-16",
        "facet": "condition_timing",
        "subfacet": "intervening_condition",
        "question": "Is it an intervening-if (checked on trigger and on resolution)?",
        "rationale": "The anchor and candidate B place the condition on the triggered ability; candidate A checks it only on resolution.",
        "answer_side": "B",
        "values": ("intervening_condition", "resolution_condition", "intervening_condition"),
    },
    {
        "item_id": "CAL-17",
        "facet": "event_model",
        "subfacet": "replacement_vs_trigger",
        "question": "Is it a replacement effect?",
        "rationale": "The anchor and candidate A replace an event; candidate B triggers after the event.",
        "answer_side": "A",
        "values": ("replacement", "replacement", "triggered"),
    },
    {
        "item_id": "CAL-18",
        "facet": "functioning_zone",
        "subfacet": "graveyard_activation",
        "question": "Does the ability work from the graveyard?",
        "rationale": "The anchor and candidate B work from the graveyard; candidate A works on the battlefield.",
        "answer_side": "B",
        "values": ("graveyard_activation", "battlefield_activation", "graveyard_activation"),
    },
    {
        "item_id": "CAL-19",
        "facet": "cost_or_effect",
        "subfacet": "sacrifice_cost",
        "question": "Is sacrifice part of the cost, before the colon?",
        "rationale": "The anchor and candidate A sacrifice as an activation cost; candidate B sacrifices as an effect.",
        "answer_side": "A",
        "values": ("sacrifice_cost", "sacrifice_cost", "sacrifice_effect"),
    },
    {
        "item_id": "CAL-20",
        "facet": "variable_source",
        "subfacet": "x_chosen_on_cast",
        "question": "Is X chosen while casting?",
        "rationale": "The anchor and candidate B choose X during casting; candidate A counts X from the game state.",
        "answer_side": "B",
        "values": ("x_chosen_on_cast", "x_from_game_quantity", "x_chosen_on_cast"),
    },
    {
        "item_id": "CAL-21",
        "facet": "referenced_object_function",
        "subfacet": "token_sacrifice_to_draw",
        "question": "Does the created token sacrifice to draw?",
        "rationale": "The Clue definition and candidate A allow sacrifice to draw; candidate B's Lore token sacrifices for mana.",
        "answer_side": "A",
        "values": ("sacrifice_to_draw", "sacrifice_to_draw", "sacrifice_for_mana"),
        "extra_tags": ["token_definition_reviewer_only"],
    },
    {
        "item_id": "CAL-22",
        "facet": "linked_face_trigger",
        "subfacet": "attack_trigger",
        "question": "Does the back face trigger when you attack?",
        "rationale": "The anchor's and candidate B's back faces trigger when you attack; candidate A's back face triggers on casting a noncreature spell.",
        "answer_side": "B",
        "values": ("attack_trigger", "cast_trigger", "attack_trigger"),
        "extra_tags": ["requires_linked_face"],
    },
    {
        "item_id": "CAL-23",
        "facet": "trigger_origin",
        "subfacet": "command_zone_cast",
        "question": "Is it limited to casting from the command zone?",
        "rationale": "The anchor and candidate A restrict the cast to the command zone; candidate B can trigger from any zone.",
        "answer_side": "A",
        "values": ("command_zone_cast", "command_zone_cast", "any_zone_cast"),
    },
    {
        "item_id": "CAL-24",
        "facet": "duration",
        "subfacet": "next_turn_permission",
        "question": "Can you play it until the end of your next turn?",
        "rationale": "The anchor and candidate B expire at the end of the next turn; candidate A expires this turn.",
        "answer_side": "B",
        "values": ("end_of_next_turn", "end_of_current_turn", "end_of_next_turn"),
    },
]


ADDITIONAL_AUTHORED_CASES: list[dict[str, Any]] = [
    {"item_id": "CAL-25", "facet": "harm_type", "subfacet": "damage_vs_life_loss", "question": "Is the harm damage rather than life loss?", "rationale": "The anchor and candidate A deal damage; candidate B causes life loss.", "answer_side": "A", "values": ("damage", "damage", "life_loss")},
    {"item_id": "CAL-26", "facet": "entry_method", "subfacet": "cast_vs_put", "question": "Is the creature cast rather than put onto the battlefield?", "rationale": "The anchor and candidate B cast the creature; candidate A puts it directly onto the battlefield.", "answer_side": "B", "values": ("cast", "put_onto_battlefield", "cast")},
    {"item_id": "CAL-27", "facet": "effect_permanence", "subfacet": "counter_vs_temporary", "question": "Is the boost a permanent counter?", "rationale": "The anchor and candidate A use counters; candidate B's boost wears off at end of turn.", "answer_side": "A", "values": ("permanent_counter", "permanent_counter", "until_end_of_turn")},
    {"item_id": "CAL-28", "facet": "trigger_subject", "subfacet": "this_creature_vs_any", "question": "Does it trigger only when this creature attacks?", "rationale": "The anchor and candidate B trigger on this creature; candidate A triggers for any attacking creature you control.", "answer_side": "B", "values": ("this_creature", "any_creature_you_control", "this_creature")},
    {"item_id": "CAL-29", "facet": "ability_class", "subfacet": "mana_vs_nonmana", "question": "Is it a mana ability?", "rationale": "The anchor and candidate A add mana; candidate B adds no mana and uses the stack.", "answer_side": "A", "values": ("mana_ability", "mana_ability", "nonmana_ability")},
    {"item_id": "CAL-30", "facet": "counter_target", "subfacet": "spell_vs_ability", "question": "Does it counter a spell?", "rationale": "The anchor and candidate B counter spells; candidate A counters abilities.", "answer_side": "B", "values": ("spell", "ability", "spell")},
    {"item_id": "CAL-31", "facet": "return_controller", "subfacet": "owner_vs_you", "question": "Does it return under its owner's control?", "rationale": "The anchor and candidate A return under the owner's control; candidate B steals the creature.", "answer_side": "A", "values": ("owner_control", "owner_control", "your_control")},
    {"item_id": "CAL-32", "facet": "ability_type", "subfacet": "static_vs_triggered", "question": "Is it a static ability?", "rationale": "The anchor and candidate B are static; candidate A is a trigger that applies only briefly.", "answer_side": "B", "values": ("static", "triggered", "static")},
    {"item_id": "CAL-33", "facet": "keyword_equivalence", "subfacet": "menace_semantics", "question": "Does it mean menace, even if not named?", "rationale": "The anchor and candidate A use the same evasion rule; candidate B uses a different power restriction.", "answer_side": "A", "values": ("menace", "menace", "power_restriction"), "extra_tags": ["menace_reminder_omitted"]},
    {"item_id": "CAL-34", "facet": "cost_type", "subfacet": "additional_vs_alternative", "question": "Is it an additional cost?", "rationale": "The anchor and candidate B use additional costs; candidate A replaces the mana cost.", "answer_side": "B", "values": ("additional_cost", "alternative_cost", "additional_cost")},
    {"item_id": "CAL-35", "facet": "count_scope", "subfacet": "your_permanents_vs_all", "question": "Does it count only what you control?", "rationale": "The anchor and candidate A count only your permanents; candidate B counts opponents' permanents too.", "answer_side": "A", "values": ("you_control", "you_control", "all_players")},
    {"item_id": "CAL-36", "facet": "timing_restriction", "subfacet": "sorcery_vs_frequency", "question": "Is it limited to sorcery speed?", "rationale": "The anchor and candidate B use sorcery-speed timing; candidate A limits only how often.", "answer_side": "B", "values": ("sorcery_speed", "once_each_turn", "sorcery_speed")},
]

def _real_rows() -> list[dict[str, Any]]:
    source = _source_record("scryfall_oracle_cards")
    source_id = source["source_id"]
    archive = ROOT / source["path"]
    names = {
        name
        for case in REAL_CASES
        for name, _ in (case["anchor"], case["positive"], case["negative"])
    }
    by_name: dict[str, dict[str, Any]] = {}
    with gzip.open(archive, "rt", encoding="utf-8") as handle:
        for line in handle:
            card = json.loads(line)
            if card.get("name") in names and not card.get("card_faces"):
                by_name[card["name"]] = card
    missing = sorted(names - set(by_name))
    if missing:
        raise SystemExit(f"missing selected cards: {missing}")
    REAL_CARD_NAMES.clear()
    REAL_CARD_NAMES.update(
        {str(card["oracle_id"]): str(card["name"]) for card in by_name.values()}
    )

    rows: list[dict[str, Any]] = []
    for case in REAL_CASES:
        role_specs = {}
        for role, (name, value) in (
            ("anchor", case["anchor"]),
            ("positive", case["positive"]),
            ("negative", case["negative"]),
        ):
            card = by_name[name]
            text = str(card.get("oracle_text") or "")
            raw = text.encode("utf-8")
            role_specs[role] = {
                "key": {
                    "kind": "oracle_face",
                    "id": card["oracle_id"],
                    "face_idx": 0,
                    "source_id": source_id,
                },
                "normalized_value": value,
                "evidence": [
                    {
                        "evidence_type": "oracle_span",
                        "source_id": source_id,
                        "entity_key": card["oracle_id"],
                        "field": "oracle_text",
                        "raw_sha256": _sha256_bytes(raw),
                        "excerpt": text,
                        "span": {"start_byte": 0, "end_byte": len(raw)},
                    }
                ],
            }
        candidate_a = role_specs["positive"] if case["answer_side"] == "A" else role_specs["negative"]
        candidate_b = role_specs["negative"] if case["answer_side"] == "A" else role_specs["positive"]
        rows.append(
            {
                "schema_version": "1.1",
                "item_id": case["item_id"],
                "split": "calibration",
                "source_kind": "real_card",
                "facet": case["facet"],
                "subfacet": case["subfacet"],
                "family_id": f"scryfall_{case['item_id'].lower().replace('-', '_')}",
                "difficulty": "calibration",
                "question": case["question"],
                "answer_side": case["answer_side"],
                "rationale": case["rationale"],
                "tags": ["phase1_draft", case["facet"], *case.get("extra_tags", [])],
                "used_for_selection": False,
                "anchor": role_specs["anchor"],
                "candidate_a": candidate_a,
                "candidate_b": candidate_b,
            }
        )
    return rows


def _authored_rows() -> list[dict[str, Any]]:
    source = json.loads(AUTHORED_SOURCE.read_text())
    source_id = source["source_id"]
    entities = source["entities"]

    def evidence(entity_key: str, evidence_type: str) -> dict[str, Any]:
        text = str(entities[entity_key]["rules_text"])
        raw = text.encode("utf-8")
        return {
            "evidence_type": evidence_type,
            "source_id": source_id,
            "entity_key": entity_key,
            "field": "rules_text",
            "raw_sha256": _sha256_bytes(raw),
            "excerpt": text,
            "span": {"start_byte": 0, "end_byte": len(raw)},
        }

    rows: list[dict[str, Any]] = []
    for case in CORE_AUTHORED_CASES + AUTHORED_CASES + ADDITIONAL_AUTHORED_CASES:
        item = case["item_id"]
        role_values = {
            "anchor": case["values"][0],
            "candidate_a": case["values"][1],
            "candidate_b": case["values"][2],
        }
        roles: dict[str, Any] = {}
        for role_name in ("anchor", "candidate_a", "candidate_b"):
            key_entity = f"{item}/{role_name}"
            evidence_items = [evidence(key_entity, "authored_excerpt")]
            if item == "CAL-21" and role_name == "anchor":
                evidence_items.append(
                    evidence(f"{item}/anchor_token", "referenced_object")
                )
            if item == "CAL-22":
                evidence_items.append(
                    evidence(f"{item}/{role_name}_linked", "linked_face")
                )
            roles[role_name] = {
                "key": {
                    "kind": "authored_fixture",
                    "id": key_entity,
                    "face_idx": 0,
                    "source_id": source_id,
                },
                "normalized_value": role_values[role_name],
                "evidence": evidence_items,
            }
        rows.append(
            {
                "schema_version": "1.1",
                "item_id": item,
                "split": "calibration",
                "source_kind": "authored_fixture",
                "facet": case["facet"],
                "subfacet": case["subfacet"],
                "family_id": f"authored_{item.lower().replace('-', '_')}",
                "difficulty": "calibration",
                "question": case["question"],
                "answer_side": case["answer_side"],
                "rationale": case["rationale"],
                "tags": ["phase1_draft", case["facet"], *case.get("extra_tags", [])],
                "used_for_selection": False,
                "anchor": roles["anchor"],
                "candidate_a": roles["candidate_a"],
                "candidate_b": roles["candidate_b"],
            }
        )
    return rows


def _write_review_pack(rows: list[dict[str, Any]]) -> None:
    lines = [
        "# EMB-1 calibration review pack (draft)",
        "",
        "This is a score-blind review pack generated from the draft bank. It is not an approval record.",
        "Reviewers must resolve IDs, verify evidence spans and independently decide each case before",
        "consulting the proposed answer. Do not use embedding outputs for this review.",
        "",
    ]
    for row in rows:
        lines.extend(
            [
                f"## {row['item_id']} — {row['facet']} / {row.get('subfacet', '')}",
                "",
                f"**Question:** {row['question']}",
                "",
                f"**Source kind:** `{row['source_kind']}`  ",
                f"**Family:** `{row['family_id']}`  ",
                f"**Row SHA-256:** `{_sha256_bytes(_canonical_bytes(row))}`",
                "",
            ]
        )
        for role_name, label in (
            ("anchor", "Anchor"),
            ("candidate_a", "Candidate A"),
            ("candidate_b", "Candidate B"),
        ):
            role = row[role_name]
            key = role["key"]
            lines.append(f"### {label}")
            lines.append(
                f"- Key: `{key['kind']}:{key['id']}:{key['face_idx']}` "
                f"from `{key['source_id']}`"
            )
            if str(key["id"]) in REAL_CARD_NAMES:
                lines.append(f"- Card: {REAL_CARD_NAMES[str(key['id'])]}")
            lines.append(f"- Normalised value: `{role['normalized_value']}`")
            for evidence in role["evidence"]:
                lines.append(
                    f"- Evidence: `{evidence['evidence_type']}` "
                    f"`{evidence['entity_key']}/{evidence['field']}` "
                    f"[{evidence['span']['start_byte']}, {evidence['span']['end_byte']})"
                )
                lines.append("")
                lines.append("```text")
                lines.append(evidence["excerpt"])
                lines.append("```")
            lines.append("")
        lines.extend(
            [
                f"**Proposed answer:** `{row['answer_side']}`",
                "",
                f"**Proposed rationale:** {row['rationale']}",
                "",
                "**Independent reviewer verdict:** pending",
                "",
                "---",
                "",
            ]
        )
    REVIEW_PACK.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    rows = sorted(_authored_rows(), key=lambda row: row["item_id"])
    if [row["item_id"] for row in rows] != ALL_ITEMS:
        raise SystemExit("draft bank does not contain exactly CAL-01 through CAL-36")
    DRAFT_BANK.write_bytes(b"".join(_canonical_bytes(row) + b"\n" for row in rows))
    _write_review_pack(rows)
    manifest = {
        "schema_version": "1.0",
        "status": "draft_pending_human_review",
        "frozen": False,
        "item_count": len(rows),
        "items": [row["item_id"] for row in rows],
        "bank_sha256": _sha256_file(DRAFT_BANK),
        "review_pack_sha256": _sha256_file(REVIEW_PACK),
        "source_manifest_sha256": _sha256_file(SOURCE_MANIFEST),
        "authored_source_sha256": _sha256_file(AUTHORED_SOURCE),
        "note": "Draft only. Not approved, not frozen, and not eligible to open benchmark or confirmation gates.",
    }
    DRAFT_MANIFEST.write_bytes(_canonical_bytes(manifest) + b"\n")
    print(json.dumps({"ok": True, **manifest}, sort_keys=True))


if __name__ == "__main__":
    main()
