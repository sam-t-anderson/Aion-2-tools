"""Game patches the class data's source has not caught up with, applied to the class data however it was read (0.2.515).

The class data comes from metabot.gg. The app ships a copy (``data/global/classes``), and its launch sync writes a
newer copy of each class into the user's data folder, which every reader prefers (``paths.data_file``). The 25
November 2026 patch was applied to the shipped copy in 0.2.510, but on 28 November metabot.gg still showed the client
from before it, so the sync's copy undid the patch wherever it had run: every class four stigma slots (the fifth
stigma of an imported character dropped, the optimizer searching four), Bow of Blessing's cooldown 2 min, Element
Unification's Critical Damage a fifth of the patch's (the kit takes one stack since 0.2.510, the data still a stack
of five) and the old option texts.

``apply`` makes each of the patch's changes to the data read, from either copy, where the data still holds the value
from before the patch, and only there: the shipped copy already holds them, and a source that has caught up with the
patch is left as it is. Each change is the value the shipped copy took in 0.2.510.
"""
from __future__ import annotations

#: The 25 November 2026 patch: "You will now be able to equip up to 5 Stigma Skills". The notes do not say at which
#: level the fifth slot opens; the shipped data opens it at 45, the level cap (0.2.510).
STIGMA_SLOT_LEVELS_BEFORE = [22, 27, 32, 37]
FIFTH_STIGMA_SLOT = 45

#: (class, skill id): the changes to the skill, each ``(field, before, after)``. ``spec`` is an option's text, ``cd``
#: every level's cooldown, ``vals`` the first value of every level, ``tip`` the description.
SKILL_CHANGES = {
    ("ranger", 14090000): [("spec", "+5% Perfect Chance for the duration",                  # Marking Shot, Lv 8
                            "+10% Perfect Chance for the duration")],
    ("ranger", 14220000): [("cd", 120, 90)],                                                 # Bow of Blessing
    ("chanter", 18040000): [("spec", "Ignores Block and Evasion and lands as Multi-Hit",     # Incandescent Blow, Lv 16
                             "Lands as Multi-Hit")],
    ("chanter", 18290000): [("spec", "Ignores Block and Evasion and lands as a Critical Hit",  # Spinning Strike, Lv 16
                             "Lands as a Critical Hit")],
    ("spiritmaster", 16010000): [("spec", "+2% Attack on landing [Earth Tremor] (Up to 5 stacks)",   # Cold Shock, Lv 12
                                  "+10% Attack on landing [Earth Tremor]")],
    # Element Unification: one stack of five times a stack's Critical Damage (5.5% at level 1, +0.5% a level)
    ("spiritmaster", 16780000): [("vals", 1.1, 5), ("tip", " Stacks up to 5 times.", "")],
}


def _skill(raw: dict, sid: int) -> dict | None:
    return next((s for s in raw.get("skills") or [] if isinstance(s, dict) and s.get("id") == sid), None)


def _stigma_slots(raw: dict) -> None:
    levels = raw.get("stigma_slot_levels")
    if levels != STIGMA_SLOT_LEVELS_BEFORE:
        return
    raw["stigma_slot_levels"] = levels + [FIFTH_STIGMA_SLOT]
    for row in raw.get("budget") or []:
        if isinstance(row, dict) and isinstance(row.get("level"), int) and row["level"] >= FIFTH_STIGMA_SLOT:
            row["slots"] = sum(1 for level in raw["stigma_slot_levels"] if level <= row["level"])


def _change(skill: dict, field: str, before, after) -> None:
    if field == "spec":
        for spec in skill.get("specs") or []:
            if isinstance(spec, dict) and spec.get("text") == before:
                spec["text"] = after
    elif field == "cd":
        cd = skill.get("cd")
        if isinstance(cd, list) and cd and all(value == before for value in cd):
            skill["cd"] = [after] * len(cd)
    elif field == "vals":
        vals = skill.get("vals")
        if isinstance(vals, list) and vals and isinstance(vals[0], list) and vals[0] and vals[0][0] == before:
            skill["vals"] = [[round(row[0] * after, 4), *row[1:]] if isinstance(row, list) and row else row
                             for row in vals]
    elif field == "tip":
        if isinstance(skill.get("tip"), str):
            skill["tip"] = skill["tip"].replace(before, after)


def apply(raw: dict) -> dict:
    """``raw`` (one class's data, changed in place and returned) with the patch's changes it does not hold yet."""
    if not isinstance(raw, dict):
        return raw
    _stigma_slots(raw)
    for (cls, sid), changes in SKILL_CHANGES.items():
        skill = _skill(raw, sid) if raw.get("class") in (cls, None) else None
        if skill is not None:
            for field, before, after in changes:
                _change(skill, field, before, after)
    return raw
