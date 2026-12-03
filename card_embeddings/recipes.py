"""Deterministic recipe rendering for EMB-1 face documents.

The renderer consumes explicit face data and never fetches sources or calls a
model. Extra enrichment inputs are optional and only affect ``enriched_v1`` or
the optional engine-semantics recipe.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field
from typing import Any, Sequence

from .errors import ValidationError

GAME_LINE = "GAME: Magic: The Gathering"
BASE_RECIPES = ("oracle_only_v1", "structured_v1", "rules_type_v1", "enriched_v1")
SEMANTICS_RECIPE = "structured_engine_semantics_v1"
ALL_RECIPES = (*BASE_RECIPES, SEMANTICS_RECIPE)


class UnsupportedFace(ValidationError):
    """The requested recipe cannot represent this face."""


class OverLimit(ValidationError):
    """The rendered document exceeds the provider limit without a safe fallback."""


@dataclass(frozen=True)
class RenderResult:
    recipe: str
    text: str
    omitted_blocks: tuple[str, ...] = ()
    fallback_reasons: tuple[str, ...] = field(default_factory=tuple)

    @property
    def utf8_bytes(self) -> bytes:
        return self.text.encode("utf-8")

    @property
    def byte_length(self) -> int:
        return len(self.utf8_bytes)


def normalize_text(value: str, *, label: str = "text") -> str:
    """Normalise a field to NFC/LF with no trailing spaces or edge blank lines."""
    if not isinstance(value, str):
        raise ValidationError(f"{label} must be a string")
    if value.startswith("\ufeff"):
        value = value.lstrip("\ufeff")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = unicodedata.normalize("NFC", value)
    lines = [line.rstrip(" \t") for line in value.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def _replace_self_references(face: dict[str, Any], rules: str) -> str:
    spans = face.get("self_reference_utf8_spans") or []
    if not spans:
        return rules
    raw = rules.encode("utf-8")
    ranges: list[tuple[int, int]] = []
    for span in spans:
        start, end = int(span[0]), int(span[1])
        if not (0 <= start < end <= len(raw)):
            raise ValidationError(f"invalid self-reference span {span}")
        raw[start:end].decode("utf-8")
        ranges.append((start, end))
    for start, end in sorted(ranges, reverse=True):
        raw = raw[:start] + b"CARDNAME" + raw[end:]
    return raw.decode("utf-8")


def _rules_text(face: dict[str, Any]) -> str:
    if "canonical_rules" not in face:
        raise UnsupportedFace("face is missing canonical_rules")
    rules = _replace_self_references(face, str(face["canonical_rules"]))
    return normalize_text(rules, label="canonical_rules")


def _type_line(face: dict[str, Any]) -> str:
    if "type_line" not in face:
        raise UnsupportedFace("face is missing type_line")
    type_line = normalize_text(str(face["type_line"]), label="type_line")
    if not type_line:
        raise UnsupportedFace("face has an empty type_line")
    return type_line


def _mana_cost(face: dict[str, Any]) -> str:
    if "mana_cost" not in face:
        raise UnsupportedFace("face is missing mana_cost")
    value = face["mana_cost"]
    if value is None:
        return "none"
    text = normalize_text(str(value), label="mana_cost")
    if not text:
        return "none"
    return text


def _stats_line(face: dict[str, Any]) -> str | None:
    power_present = "power" in face and face["power"] is not None
    toughness_present = "toughness" in face and face["toughness"] is not None
    if power_present or toughness_present:
        if not (power_present and toughness_present):
            raise UnsupportedFace("power and toughness must be supplied together")
        return f"POWER/TOUGHNESS: {face['power']}/{face['toughness']}"
    if face.get("loyalty") is not None:
        return f"LOYALTY: {face['loyalty']}"
    if face.get("defense") is not None:
        return f"DEFENSE: {face['defense']}"
    return None


def _commander_line(face: dict[str, Any]) -> str | None:
    if "colour_identity" not in face and "commander_eligible" not in face:
        return None
    colour = normalize_text(str(face.get("colour_identity") or ""), label="colour_identity")
    colour = colour or "colourless"
    eligible = bool(face.get("commander_eligible", False))
    return (
        f"COMMANDER: colour identity {colour}; "
        f"{'can' if eligible else 'cannot'} be your commander"
    )


def _metadata_lines(face: dict[str, Any]) -> list[str]:
    lines = [
        f"MANA COST: {_mana_cost(face)}",
        f"TYPE: {_type_line(face)}",
    ]
    stats = _stats_line(face)
    if stats is not None:
        lines.append(stats)
    commander = _commander_line(face)
    if commander is not None:
        lines.append(commander)
    return lines


def _rules_block(
    face: dict[str, Any], *, include_zone_headings: bool = True
) -> str | None:
    sections = face.get("rules_sections") if include_zone_headings else None
    if sections:
        rendered: list[str] = []
        seen_zones: set[str] = set()
        for section in sections:
            if not isinstance(section, dict):
                raise ValidationError("rules_sections entries must be objects")
            zone = normalize_text(str(section.get("zone", "")), label="zone")
            text = normalize_text(str(section.get("text", "")), label="section text")
            if not text:
                continue
            if zone in seen_zones:
                raise ValidationError(f"duplicate functioning zone heading: {zone}")
            seen_zones.add(zone)
            if zone:
                rendered.append(f"{zone}:")
            rendered.append(text)
        if rendered:
            return "RULES TEXT:\n" + "\n".join(rendered)
    rules = _rules_text(face)
    if not rules:
        return None
    return "RULES TEXT:\n" + rules


def _keyword_block(face: dict[str, Any]) -> str | None:
    glosses = face.get("keyword_glosses") or []
    if not isinstance(glosses, Sequence) or isinstance(glosses, (str, bytes)):
        raise ValidationError("keyword_glosses must be a list")
    lines: list[str] = []
    for item in glosses:
        if isinstance(item, str):
            text = normalize_text(item, label="keyword gloss")
            if text:
                lines.append(text)
            continue
        if not isinstance(item, dict):
            raise ValidationError("keyword_glosses entries must be strings or objects")
        keyword = normalize_text(str(item.get("keyword", "")), label="keyword")
        gloss = normalize_text(str(item.get("gloss", "")), label="keyword gloss")
        if not keyword or not gloss:
            raise ValidationError("keyword gloss requires keyword and gloss")
        lines.append(f"{keyword}: {gloss}")
    if not lines:
        return None
    return "KEYWORDS:\n" + "\n".join(lines)


def _referenced_object_block(face: dict[str, Any]) -> str | None:
    objects = face.get("referenced_objects") or []
    if not isinstance(objects, Sequence) or isinstance(objects, (str, bytes)):
        raise ValidationError("referenced_objects must be a list")
    if len(objects) > 3:
        raise ValidationError("enriched_v1 accepts at most three referenced objects")
    lines: list[str] = []
    seen: set[str] = set()
    for item in objects:
        if not isinstance(item, dict):
            raise ValidationError("referenced_objects entries must be objects")
        name = normalize_text(str(item.get("name", "")), label="referenced object name")
        type_line = normalize_text(
            str(item.get("type_line", "")), label="referenced object type"
        )
        rules = normalize_text(str(item.get("rules_text", "")), label="referenced rules")
        if not name or not type_line or not rules:
            raise ValidationError("referenced object requires name, type_line and rules_text")
        if name in seen:
            raise ValidationError(f"duplicate referenced object: {name}")
        seen.add(name)
        lines.append(f"{name}: {type_line}. {rules}")
    if not lines:
        return None
    return "REFERENCED OBJECTS:\n" + "\n".join(lines)


def _compose(blocks: Sequence[str | None]) -> str:
    nonempty = [block for block in blocks if block]
    if not nonempty:
        return ""
    text = "\n\n".join(nonempty) + "\n"
    normalized = unicodedata.normalize("NFC", text)
    if normalized != text:
        raise ValidationError("rendered document is not NFC")
    return normalized


def _render_no_limit(
    face: dict[str, Any],
    recipe: str,
    *,
    include_keywords: bool = True,
    include_referenced_objects: bool = True,
    include_zone_headings: bool = True,
) -> str:
    rules = _rules_block(face, include_zone_headings=False)
    if recipe == "oracle_only_v1":
        only = _rules_text(face)
        if not only:
            raise UnsupportedFace("oracle_only_v1 does not support rules-less faces")
        return _compose([only])
    if recipe == "structured_v1":
        return _compose([GAME_LINE, "\n".join(_metadata_lines(face)), rules])
    if recipe == "rules_type_v1":
        return _compose([f"TYPE: {_type_line(face)}", rules])
    if recipe == "enriched_v1":
        rules = _rules_block(face, include_zone_headings=include_zone_headings)
        keywords = _keyword_block(face) if include_keywords else None
        referenced = _referenced_object_block(face) if include_referenced_objects else None
        return _compose(
            [GAME_LINE, "\n".join(_metadata_lines(face)), rules, keywords, referenced]
        )
    raise ValidationError(f"unknown base recipe: {recipe}")


def render_base_recipe(face: dict[str, Any], recipe: str) -> str:
    if recipe not in BASE_RECIPES:
        raise ValidationError(f"not a base recipe: {recipe}")
    return _render_no_limit(face, recipe)


def render_with_limit(
    face: dict[str, Any],
    recipe: str,
    *,
    max_bytes: int | None = None,
    semantics_summary: dict[str, Any] | None = None,
) -> RenderResult:
    """Render a face, applying safe block fallbacks before failing on length."""
    if recipe not in ALL_RECIPES:
        raise ValidationError(f"unknown recipe: {recipe}")
    if max_bytes is not None and max_bytes <= 0:
        raise ValidationError("max_bytes must be positive")

    omitted: list[str] = []
    reasons: list[str] = []

    if recipe == SEMANTICS_RECIPE:
        base = _render_no_limit(face, "structured_v1")
        block = None
        if semantics_summary is not None:
            from .semantics import render_engine_semantics_block

            block, reason = render_engine_semantics_block(semantics_summary)
            if reason:
                reasons.append(reason)
        else:
            reasons.append("engine summary absent")
        full = _compose([base.rstrip("\n"), block]) if block else base
        if max_bytes is None or len(full.encode("utf-8")) <= max_bytes:
            return RenderResult(recipe=recipe, text=full, fallback_reasons=tuple(reasons))
        if len(base.encode("utf-8")) <= max_bytes:
            return RenderResult(
                recipe=recipe,
                text=base,
                omitted_blocks=("ENGINE SEMANTICS",),
                fallback_reasons=tuple(reasons) + ("engine semantics exceeded limit",),
            )
        raise OverLimit("structured base exceeds the provider limit")

    if recipe == "enriched_v1":
        variants = [
            (True, True, True, ()),
            (True, False, True, ("REFERENCED OBJECTS",)),
            (False, False, True, ("REFERENCED OBJECTS", "KEYWORDS")),
            (False, False, False, ("REFERENCED OBJECTS", "KEYWORDS", "zone headings")),
        ]
        for include_keywords, include_refs, include_zones, omitted_blocks in variants:
            text = _render_no_limit(
                face,
                recipe,
                include_keywords=include_keywords,
                include_referenced_objects=include_refs,
                include_zone_headings=include_zones,
            )
            if max_bytes is None or len(text.encode("utf-8")) <= max_bytes:
                fallback = () if not omitted_blocks else ("enriched block fallback",)
                return RenderResult(
                    recipe=recipe,
                    text=text,
                    omitted_blocks=omitted_blocks,
                    fallback_reasons=fallback,
                )
        raise OverLimit("enriched_v1 base rules exceed the provider limit")

    text = _render_no_limit(face, recipe)
    if max_bytes is not None and len(text.encode("utf-8")) > max_bytes:
        raise OverLimit(f"{recipe} exceeds the provider limit")
    return RenderResult(recipe=recipe, text=text)
