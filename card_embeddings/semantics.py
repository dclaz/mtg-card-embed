"""Optional engine-semantics block rendering from verified typed summaries."""

from __future__ import annotations

from typing import Any

_COUNT_WORDS = {
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
}
_SUBJECTS = {
    "self": "this creature",
    "self_or_another_creature": "this creature or another creature",
    "another_creature": "another creature",
    "you": "you",
}
_CHOOSERS = {
    "ability_controller": "the ability's controller",
    "controller": "the controller",
    "you": "you",
}
_RECIPIENTS = {
    "target_0": "the target",
    "target_player": "the target player",
    "ability_controller": "the ability's controller",
    "controller": "the controller",
    "each_opponent": "each opponent",
    "each_player": "each player",
}
_EVENTS = {
    "dies": "dies",
    "enters": "enters",
    "attacks": "attacks",
    "blocks": "blocks",
    "leaves_the_battlefield": "leaves the battlefield",
}


def _period(text: str) -> str:
    text = text.strip()
    if not text:
        return text
    return text if text.endswith((".", "!", "?")) else text + "."


def _count(value: Any) -> str:
    try:
        number = int(value)
    except (TypeError, ValueError):
        return str(value)
    return _COUNT_WORDS.get(number, str(number))


def _subject(value: Any) -> str:
    text = str(value)
    return _SUBJECTS.get(text, text.replace("_", " "))


def _chooser(value: Any) -> str:
    text = str(value)
    return _CHOOSERS.get(text, text.replace("_", " "))


def _recipient(value: Any) -> str:
    text = str(value)
    return _RECIPIENTS.get(text, text.replace("_", " "))


def _trigger_line(trigger: Any) -> str | None:
    if trigger is None:
        return None
    if isinstance(trigger, str):
        return _period(normalize_semantics_text(trigger))
    if not isinstance(trigger, dict):
        return None
    event = trigger.get("event")
    if not event:
        return None
    event_text = _EVENTS.get(str(event), str(event).replace("_", " "))
    subject = trigger.get("subject")
    if subject:
        return _period(f"{_subject(subject)} {event_text}")
    return _period(event_text)


def _target_line(targets: Any) -> str | None:
    if not targets:
        return None
    if not isinstance(targets, list):
        return None
    pieces: list[str] = []
    for target in targets:
        if not isinstance(target, dict):
            return None
        domain = str(target.get("domain", "")).replace("_", " ")
        count = _count(target.get("count", 1))
        chooser = target.get("chooser")
        if not domain:
            return None
        if chooser:
            pieces.append(f"{count} {domain}, chosen by {_chooser(chooser)}")
        else:
            pieces.append(f"{count} {domain}")
    return _period(" and ".join(pieces))


def _effect_phrase(effect: dict[str, Any]) -> str | None:
    operation = effect.get("operation")
    recipient = _recipient(effect.get("recipient", "the affected object"))
    amount = effect.get("amount")
    count = effect.get("count", amount)
    if operation == "lose_life":
        return f"{recipient} loses {amount} life"
    if operation == "gain_life":
        return f"{recipient} gains {amount} life"
    if operation == "draw":
        unit = "card" if str(count) == "1" else "cards"
        return f"{recipient} draws {count} {unit}"
    if operation == "discard":
        unit = "card" if str(count) == "1" else "cards"
        return f"{recipient} discards {count} {unit}"
    if operation == "mill":
        unit = "card" if str(count) == "1" else "cards"
        return f"{recipient} mills {count} {unit}"
    return None


def _effects_line(effects: Any) -> str | None:
    if not effects:
        return None
    if not isinstance(effects, list):
        return None
    phrases: list[str] = []
    for effect in effects:
        if not isinstance(effect, dict):
            return None
        phrase = _effect_phrase(effect)
        if phrase is None:
            return None
        phrases.append(phrase)
    return _period("; then ".join(phrases))


def normalize_semantics_text(value: str) -> str:
    # Kept local so the semantics renderer has no dependency on the base recipe
    # module's richer normalisation machinery.
    return " ".join(value.replace("\r", "\n").split())


def _generic_line(label: str, value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, list):
        pieces = [normalize_semantics_text(str(item)) for item in value if str(item).strip()]
        if not pieces:
            return None
        return _period(f"{label}: " + "; ".join(pieces))
    text = normalize_semantics_text(str(value))
    if not text:
        return None
    return _period(f"{label}: {text}")


def render_engine_semantics_block(
    summary: dict[str, Any] | None,
) -> tuple[str | None, str | None]:
    """Return ``(block, omission_reason)`` for one typed summary."""
    if summary is None:
        return None, "engine summary absent"
    if not isinstance(summary, dict):
        return None, "engine summary is not an object"

    coverage = summary.get("coverage")
    if coverage == "partial":
        return None, "partial summary omitted"
    if coverage == "unsupported":
        reason = summary.get("unsupported_reason")
        suffix = f": {reason}" if reason else ""
        return None, f"unsupported summary omitted{suffix}"
    if coverage != "verified":
        return None, f"unrecognised summary coverage omitted: {coverage!r}"

    facts = summary.get("facts")
    if not isinstance(facts, dict):
        return None, "verified summary has no facts object"

    lines: list[str] = []
    kind = facts.get("kind")
    if kind:
        lines.append(_period(f"Ability: {normalize_semantics_text(str(kind))}"))
    zones = _generic_line("Zones", facts.get("zones"))
    if zones:
        lines.append(zones)
    trigger = _trigger_line(facts.get("trigger"))
    if trigger:
        lines.append(f"Trigger: {trigger}")
    conditions = _generic_line("Conditions", facts.get("conditions"))
    if conditions:
        lines.append(conditions)
    choice = _generic_line("Choice", facts.get("choice"))
    if choice:
        lines.append(choice)
    target = _target_line(facts.get("targets"))
    if target:
        lines.append(f"Target: {target}")
    scope = _generic_line("Scope", facts.get("scope"))
    if scope:
        lines.append(scope)
    costs = _generic_line("Costs", facts.get("costs"))
    if costs:
        lines.append(costs)
    effects = _effects_line(facts.get("effects"))
    if effects:
        lines.append(f"Effects: {effects}")

    if not lines:
        return None, "verified summary has no renderable facts"
    return "ENGINE SEMANTICS:\n" + "\n".join(lines), None
