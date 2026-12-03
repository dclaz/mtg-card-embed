from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from card_embeddings.recipes import (
    OverLimit,
    UnsupportedFace,
    normalize_text,
    render_base_recipe,
    render_with_limit,
)

ROOT = Path(__file__).resolve().parents[1]
SEM_01 = ROOT / "fixtures" / "recipes" / "sem_01.json"


def base_face(**overrides):
    face = {
        "mana_cost": "{1}{G}",
        "type_line": "Creature - Elf",
        "power": "1",
        "toughness": "1",
        "colour_identity": "G",
        "commander_eligible": False,
        "canonical_rules": "When CARDNAME enters, draw a card.",
    }
    face.update(overrides)
    return face


def test_normalize_text_lf_nfc_and_no_trailing_spaces() -> None:
    assert normalize_text("  First line  \r\nSecond\t\r\n\r\n") == "  First line\nSecond"
    assert normalize_text("\ufeffCafé\r\n") == "Café"


def test_structured_oracle_and_rules_type_recipes() -> None:
    face = base_face()
    structured = render_base_recipe(face, "structured_v1")
    assert structured == (
        "GAME: Magic: The Gathering\n"
        "\n"
        "MANA COST: {1}{G}\n"
        "TYPE: Creature - Elf\n"
        "POWER/TOUGHNESS: 1/1\n"
        "COMMANDER: colour identity G; cannot be your commander\n"
        "\n"
        "RULES TEXT:\n"
        "When CARDNAME enters, draw a card.\n"
    )
    assert render_base_recipe(face, "oracle_only_v1") == (
        "When CARDNAME enters, draw a card.\n"
    )
    assert render_base_recipe(face, "rules_type_v1") == (
        "TYPE: Creature - Elf\n"
        "\n"
        "RULES TEXT:\n"
        "When CARDNAME enters, draw a card.\n"
    )


def test_no_mana_cost_is_none_not_zero_and_variable_stats_are_preserved() -> None:
    face = {
        "mana_cost": None,
        "type_line": "Land",
        "colour_identity": "G",
        "commander_eligible": False,
        "canonical_rules": "Add {G}.",
    }
    text = render_base_recipe(face, "structured_v1")
    assert "MANA COST: none\n" in text
    assert "{0}" not in text

    variable = base_face(power="*", toughness="*")
    assert "POWER/TOUGHNESS: */*\n" in render_base_recipe(variable, "structured_v1")
    loyalty = base_face()
    loyalty.pop("power")
    loyalty.pop("toughness")
    loyalty["loyalty"] = "3"
    assert "LOYALTY: 3\n" in render_base_recipe(loyalty, "structured_v1")


def test_rules_less_faces_are_structural_but_unsupported_in_oracle_only() -> None:
    face = base_face(canonical_rules="", power=None, toughness=None)
    face.pop("power")
    face.pop("toughness")
    structured = render_base_recipe(face, "structured_v1")
    assert structured == (
        "GAME: Magic: The Gathering\n"
        "\n"
        "MANA COST: {1}{G}\n"
        "TYPE: Creature - Elf\n"
        "COMMANDER: colour identity G; cannot be your commander\n"
    )
    assert "RULES TEXT:" not in structured
    with pytest.raises(UnsupportedFace):
        render_base_recipe(face, "oracle_only_v1")


def test_self_references_are_replaced_but_external_references_are_kept() -> None:
    face = base_face(
        canonical_rules="Whenever Fixture Elf attacks, destroy target artifact.",
        self_reference_utf8_spans=[[9, 20]],
    )
    text = render_base_recipe(face, "oracle_only_v1")
    assert text == "Whenever CARDNAME attacks, destroy target artifact.\n"
    assert "artifact" in text


def test_enriched_missing_enrichment_equals_structured() -> None:
    face = base_face()
    assert render_base_recipe(face, "enriched_v1") == render_base_recipe(
        face, "structured_v1"
    )


def test_enriched_zone_keyword_and_referenced_object_blocks() -> None:
    face = {
        "mana_cost": "{2}{G}",
        "type_line": "Creature - Elf Druid",
        "power": "2",
        "toughness": "2",
        "colour_identity": "G",
        "commander_eligible": False,
        "canonical_rules": "When CARDNAME enters, create a Treasure token.",
        "rules_sections": [
            {
                "zone": "ON THE BATTLEFIELD",
                "text": "When CARDNAME enters, create a Treasure token.",
            },
            {"zone": "FROM THE GRAVEYARD", "text": "Flashback {4}{G}"},
        ],
        "keyword_glosses": [
            {
                "keyword": "Flashback {4}{G}",
                "gloss": "You may cast this card from your graveyard by paying its flashback cost rather than its mana cost.",
            }
        ],
        "referenced_objects": [
            {
                "name": "Treasure token",
                "type_line": "Artifact - Treasure",
                "rules_text": "{T}, Sacrifice this: Add one mana of any color.",
            }
        ],
    }
    text = render_base_recipe(face, "enriched_v1")
    assert text == (
        "GAME: Magic: The Gathering\n"
        "\n"
        "MANA COST: {2}{G}\n"
        "TYPE: Creature - Elf Druid\n"
        "POWER/TOUGHNESS: 2/2\n"
        "COMMANDER: colour identity G; cannot be your commander\n"
        "\n"
        "RULES TEXT:\n"
        "ON THE BATTLEFIELD:\n"
        "When CARDNAME enters, create a Treasure token.\n"
        "FROM THE GRAVEYARD:\n"
        "Flashback {4}{G}\n"
        "\n"
        "KEYWORDS:\n"
        "Flashback {4}{G}: You may cast this card from your graveyard by paying its flashback cost rather than its mana cost.\n"
        "\n"
        "REFERENCED OBJECTS:\n"
        "Treasure token: Artifact - Treasure. {T}, Sacrifice this: Add one mana of any color.\n"
    )


def test_enriched_length_fallback_removes_optional_blocks_in_order() -> None:
    face = {
        "mana_cost": "{2}{G}",
        "type_line": "Creature - Elf Druid",
        "power": "2",
        "toughness": "2",
        "colour_identity": "G",
        "commander_eligible": False,
        "canonical_rules": "When CARDNAME enters, draw a card.",
        "rules_sections": [
            {"zone": "ON THE BATTLEFIELD", "text": "When CARDNAME enters, draw a card."}
        ],
        "keyword_glosses": [{"keyword": "Reach", "gloss": "This creature can block flying creatures."}],
        "referenced_objects": [
            {"name": "Treasure token", "type_line": "Artifact - Treasure", "rules_text": "{T}: Add one mana of any color."}
        ],
    }
    full = render_base_recipe(face, "enriched_v1")
    no_refs_face = copy.deepcopy(face)
    no_refs_face.pop("referenced_objects")
    no_refs = render_base_recipe(no_refs_face, "enriched_v1")
    no_keywords_face = copy.deepcopy(no_refs_face)
    no_keywords_face.pop("keyword_glosses")
    no_keywords = render_base_recipe(no_keywords_face, "enriched_v1")
    base = render_base_recipe(face, "structured_v1")

    assert len(full.encode()) > len(no_refs.encode()) > len(no_keywords.encode()) > len(base.encode())

    result = render_with_limit(face, "enriched_v1", max_bytes=len(no_refs.encode()))
    assert result.text == no_refs
    assert "REFERENCED OBJECTS" in result.omitted_blocks

    result = render_with_limit(face, "enriched_v1", max_bytes=len(no_keywords.encode()))
    assert result.text == no_keywords
    assert set(result.omitted_blocks) == {"REFERENCED OBJECTS", "KEYWORDS"}

    result = render_with_limit(face, "enriched_v1", max_bytes=len(base.encode()))
    assert result.text == base
    assert "zone headings" in result.omitted_blocks

    with pytest.raises(OverLimit):
        render_with_limit(face, "enriched_v1", max_bytes=len(base.encode()) - 1)


def test_sem_01_verified_summary_and_fallback_variants() -> None:
    fixture = json.loads(SEM_01.read_text())
    face = fixture["face"]
    summary = fixture["summary"]
    expected = fixture["expected"]
    assert hashlib.sha256(face["canonical_rules"].encode()).hexdigest() == fixture[
        "canonical_rules_sha256"
    ]

    structured = render_base_recipe(face, "structured_v1")
    assert structured == expected["structured_v1"]
    full = render_with_limit(
        face, "structured_engine_semantics_v1", semantics_summary=summary
    )
    assert full.text == expected["structured_engine_semantics_v1"]
    assert full.fallback_reasons == ()

    absent = render_with_limit(
        face, "structured_engine_semantics_v1", semantics_summary=None
    )
    assert absent.text == expected["without_verified_summary"]
    assert "ENGINE SEMANTICS:" not in absent.text
    assert absent.fallback_reasons == ("engine summary absent",)

    partial_summary = copy.deepcopy(summary)
    partial_summary["coverage"] = "partial"
    partial = render_with_limit(
        face, "structured_engine_semantics_v1", semantics_summary=partial_summary
    )
    assert partial.text == expected["without_verified_summary"]
    assert partial.fallback_reasons == ("partial summary omitted",)

    unsupported_summary = copy.deepcopy(summary)
    unsupported_summary["coverage"] = "unsupported"
    unsupported_summary["unsupported_reason"] = "missing qualifier"
    unsupported_summary["facts"] = {}
    unsupported = render_with_limit(
        face, "structured_engine_semantics_v1", semantics_summary=unsupported_summary
    )
    assert unsupported.text == expected["without_verified_summary"]
    assert "unsupported summary omitted" in unsupported.fallback_reasons[0]

    # The no-summary path is byte-identical to the base recipe, including LF count.
    assert hashlib.sha256(absent.text.encode()).hexdigest() == hashlib.sha256(
        structured.encode()
    ).hexdigest()
    assert absent.text.endswith("\n") and not absent.text.endswith("\n\n")


def test_semantics_length_fallback_drops_the_whole_block() -> None:
    fixture = json.loads(SEM_01.read_text())
    face = fixture["face"]
    structured = fixture["expected"]["structured_v1"]
    result = render_with_limit(
        face,
        "structured_engine_semantics_v1",
        semantics_summary=fixture["summary"],
        max_bytes=len(structured.encode()),
    )
    assert result.text == structured
    assert result.omitted_blocks == ("ENGINE SEMANTICS",)
    assert "engine semantics exceeded limit" in result.fallback_reasons

    with pytest.raises(OverLimit):
        render_with_limit(
            face,
            "structured_engine_semantics_v1",
            semantics_summary=fixture["summary"],
            max_bytes=len(structured.encode()) - 1,
        )


def test_render_hash_is_repeatable_when_input_mapping_order_changes() -> None:
    face = base_face()
    shuffled = dict(reversed(list(face.items())))
    assert hashlib.sha256(
        render_base_recipe(face, "structured_v1").encode()
    ).hexdigest() == hashlib.sha256(
        render_base_recipe(shuffled, "structured_v1").encode()
    ).hexdigest()
