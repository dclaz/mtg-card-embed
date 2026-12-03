"""Build the deterministic public, non-benchmark canary pack from Scryfall.

The canaries are ordinary public card texts used only to smoke-test a provider.
They are explicitly excluded from benchmark construction.
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from card_embeddings.canonical import (
    canonical_json_bytes,
    sha256_bytes,
    sha256_file,
    sha256_text,
)
from card_embeddings.recipes import render_base_recipe

SOURCE_MANIFEST = ROOT / "benchmark" / "source_manifest.json"
OUT = ROOT / "benchmark" / "public_canaries.json"

CARD_NAMES = [
    "Sol Ring",
    "Llanowar Elves",
    "Cultivate",
    "Divination",
    "Murder",
    "Counterspell",
    "Rampant Growth",
    "Wrath of God",
    "Lightning Bolt",
    "Giant Growth",
    "Pacifism",
    "Cancel",
]


def _canonical(value: Any) -> bytes:
    return canonical_json_bytes(value)


def _face(card: dict[str, Any]) -> dict[str, Any]:
    rules = str(card.get("oracle_text") or "")
    raw = rules.encode("utf-8")
    name = str(card["name"])
    spans: list[list[int]] = []
    start = 0
    needle = name.encode("utf-8")
    while True:
        found = raw.find(needle, start)
        if found < 0:
            break
        spans.append([found, found + len(needle)])
        start = found + len(needle)
    face: dict[str, Any] = {
        "canonical_rules": rules,
        "type_line": str(card["type_line"]),
        "mana_cost": card.get("mana_cost"),
        "colour_identity": "".join(card.get("color_identity") or []),
        "commander_eligible": (
            ("Legendary" in str(card.get("type_line", "")) and "Creature" in str(card.get("type_line", "")))
            or "can be your commander" in rules
        ),
    }
    if spans:
        face["self_reference_utf8_spans"] = spans
    for field in ("power", "toughness", "loyalty", "defense"):
        if card.get(field) is not None:
            face[field] = str(card[field])
    return face


def main() -> None:
    manifest = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    source = next(
        item for item in manifest["sources"] if item["kind"] == "scryfall_oracle_cards"
    )
    archive = ROOT / source["path"]
    if sha256_file(archive) != source["sha256"]:
        raise SystemExit("pinned Scryfall archive hash does not match the manifest")

    wanted = set(CARD_NAMES)
    found: dict[str, dict[str, Any]] = {}
    with gzip.open(archive, "rt", encoding="utf-8") as handle:
        for line in handle:
            card = json.loads(line)
            if (
                card.get("name") in wanted
                and card.get("object") == "card"
                and not card.get("card_faces")
                and card.get("layout") not in {"token", "emblem", "double_faced_token", "art_series"}
            ):
                if card["name"] in found:
                    raise SystemExit(f"duplicate oracle record for {card['name']}")
                found[card["name"]] = card
    missing = sorted(wanted - set(found))
    if missing:
        raise SystemExit(f"missing canary cards: {missing}")

    inputs: list[dict[str, Any]] = []
    for index, name in enumerate(CARD_NAMES, start=1):
        card = found[name]
        face = _face(card)
        document = render_base_recipe(face, "structured_v1")
        inputs.append(
            {
                "canary_id": f"CANARY-{index:02d}",
                "entity_key": str(card["oracle_id"]),
                "name": name,
                "document": document,
                "document_sha256": sha256_text(document),
                "effective_bytes_sha256": sha256_bytes(document.encode("utf-8")),
                "source_field": "oracle_text",
                "source_field_sha256": sha256_text(str(card.get("oracle_text") or "")),
            }
        )

    pack = {
        "schema_version": "card_embeddings.public_canary_pack/1.0",
        "scope": "public_non_benchmark",
        "benchmark_input": False,
        "contains_benchmark_labels": False,
        "source_id": source["source_id"],
        "source_sha256": source["sha256"],
        "recipe": "structured_v1",
        "encoder_wrapper": "symmetric-v1",
        "repeat_cosine_min": 0.9999,
        "note": (
            "Ordinary public card text for a provider smoke test. Excluded from all "
            "benchmark, development, confirmation and RL split construction."
        ),
        "inputs": inputs,
    }
    OUT.write_bytes(_canonical(pack) + b"\n")
    print(json.dumps({"ok": True, "out": str(OUT), "count": len(inputs)}, sort_keys=True))


if __name__ == "__main__":
    main()
