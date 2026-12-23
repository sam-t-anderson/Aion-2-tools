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

The 23 December 2026 patch (0.2.563) came the same way: hours after it metabot.gg showed the fifth stigma slot but not
the sixth, and none of its damage changes. Its values are the official notes' percentages of the values before it
(https://aion2.plaync.com/en-us/board/update/view?articleId=6b2b7f80792f576aeb6565a1).
"""
from __future__ import annotations

#: The 25 November 2026 patch: "You will now be able to equip up to 5 Stigma Skills". The notes do not say at which
#: level the fifth slot opens; the shipped data opens it at 45, the level cap (0.2.510).
STIGMA_SLOT_LEVELS_BEFORE = [22, 27, 32, 37]
FIFTH_STIGMA_SLOT = 45
#: The 23 December 2026 patch: "You will now be able to equip up to 6 Stigma skills", again without a level. It opens at
#: the level cap here, as the fifth does: hours after the patch, no profile looked up below level 45 had more than four
#: stigmas equipped, and 16 of 56 at 45 had five (0.2.563).
SIXTH_STIGMA_SLOT = 45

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
    # The 23 December 2026 patch: in Martial Spirit Exploding Fist and Ascending Blow deal 120 % more, not 150 %, and
    # Tempest's Call no longer takes Heal Boost away
    ("brawler", 19200000): [("tip", "damage by 150% while Martial Spirit", "damage by 120% while Martial Spirit")],
    ("brawler", 19160000): [("tip", "damage by 150% while Martial Spirit", "damage by 120% while Martial Spirit")],
    ("brawler", 19090000): [("tip", "[Ascending Blow] damage by 150%", "[Ascending Blow] damage by 120%")],
    ("chanter", 18160000): [("tip", " and changes Heal Boost to 0% for ", " for ")],
}

#: The 23 December 2026 patch's PvE damage changes, (class, skill id): (the skill's damage at level 10 before the patch,
#: the notes' change). ``apply`` multiplies every damage value of the skill by the change where level 10 still reads the
#: value from before. A chain step has no skill of its own in the class data and is read from its skill's values, and
#: the notes change each chain as one: Flame Arrow, Burst and Pyroclasm +5 %, Roundhouse, Cross Hook and Haymaker +10 %.
DECEMBER_23_PVE = {
    ("sorcerer", 15060000): (4538, 0.80),        # Hellfire
    ("sorcerer", 15280000): (9724, 0.80),        # Bittercold Wind
    ("sorcerer", 15150000): (871, 1.20),         # Frost
    ("sorcerer", 15320000): (2276, 1.10),        # Delayed Explosion
    ("sorcerer", 15210000): (447, 1.05),         # Flame Arrow, Burst, Pyroclasm
    ("cleric", 17440000): (1068, 1.50),          # Noble Aura
    ("brawler", 19370000): (4646, 0.85),         # Full Force
    ("brawler", 19090000): (1431, 1.20),         # Ground Smash
    ("brawler", 19040000): (543, 1.10),          # Roundhouse, Cross Hook, Haymaker
}

#: The same patch: "PVP damage will be reduced by ~50%", every class's. The PvP scenarios' target takes this share of
#: a hit (``sim.engine.Target.damage_taken``).
PVP_DAMAGE = 0.5


def _skill(raw: dict, sid: int) -> dict | None:
    return next((s for s in raw.get("skills") or [] if isinstance(s, dict) and s.get("id") == sid), None)


def _stigma_slots(raw: dict) -> None:
    five = STIGMA_SLOT_LEVELS_BEFORE + [FIFTH_STIGMA_SLOT]
    if raw.get("stigma_slot_levels") not in (STIGMA_SLOT_LEVELS_BEFORE, five):
        return
    raw["stigma_slot_levels"] = five + [SIXTH_STIGMA_SLOT]
    raw["picked_with_slots"] = len(five)          # this copy's top players picked before the sixth slot (typical_build)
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


def _pve_damage(skill: dict, before: float, factor: float) -> None:
    """Every damage value ([flat, percent of Attack]) of a skill times ``factor``, where level 10 still reads ``before``."""
    vals = skill.get("vals")
    if not isinstance(vals, list) or len(vals) < 10 or not isinstance(vals[9], list):
        return
    first = next((v for v in vals[9] if isinstance(v, list) and v), None)
    if first is None or first[0] != before:
        return
    skill["vals"] = [[[round(v[0] * factor), *(round(x * factor, 4) for x in v[1:])] if isinstance(v, list) and v else v
                      for v in row] if isinstance(row, list) else row for row in vals]


def apply(raw: dict) -> dict:
    """``raw`` (one class's data, changed in place and returned) with the patches' changes it does not hold yet."""
    if not isinstance(raw, dict):
        return raw
    _stigma_slots(raw)
    for (cls, sid), changes in SKILL_CHANGES.items():
        skill = _skill(raw, sid) if raw.get("class") in (cls, None) else None
        if skill is not None:
            for field, before, after in changes:
                _change(skill, field, before, after)
    for (cls, sid), (before, factor) in DECEMBER_23_PVE.items():
        skill = _skill(raw, sid) if raw.get("class") in (cls, None) else None
        if skill is not None:
            _pve_damage(skill, before, factor)
    return raw


#: Season 2 (the 16 December 2026 update) changed most skills' values and how a tooltip's values are laid out (Apply
#: Poison has three more ahead of its duration, Spirit's Descent became another effect, Tempest's Call took Sprint
#: Mantra's place), so a kit reads either the class data from before it or Season 2's (0.2.518). The class data the
#: app ships and the launch sync writes for a class whose kit reads Season 2's carries ``"season": 2``.
SEASON = 2
#: Classes whose kits read the class data from before Season 2. metabot.gg shows Season 2's values since the update;
#: on them the Assassin's and the Spiritmaster's kits stop with an error, and the others' best boss builds read 4 to 41 %
#: higher, on mechanics the kits do not play (0.2.516). The launch sync leaves their class pages alone. A class leaves
#: this set with the update that brings its kit to Season 2; its bundled data is Season 2's from then on, and the class
#: loader reads it in place of a copy in the user's data folder from before Season 2 (no ``season``). Empty since the
#: Cleric's (0.2.529): every modelled class's kit reads Season 2's.
BEFORE_SEASON_2 = frozenset()


#: Season 2 changed some skills' damage in one mode only, mostly PvE ("PvE damage will be increased by approximately
#: 50%"), and the tooltips carry the PvE value. The PvP mode, the generic player-target kit of every class
#: (``kit/pvp.py``), multiplies those skills' tooltip damage by this since 0.2.532: the skill's coefficient before
#: Season 2 (the class data of v0.2.515) over Season 2's, one ratio at every level from 10, times the notes' own PvP
#: change where they give one. A chain step or a companion strike with no skill of its own in the class data is read
#: from its skill's values in the generic kit, so it takes its skill's factor.
SEASON_2_PVP_DAMAGE: dict[str, dict[int, float]] = {
    # Keen Strike 0.769, Rending Blow 0.833, Rush Strike 0.5, Ruinous Blow 0.833 (Overhead Slam's halving is both modes')
    "gladiator": {11020000: 0.769, 11010000: 0.833, 11360000: 0.5, 11100000: 0.833},
    # Judgment: PvE +30 % (0.746) and PvP +10 %
    "templar": {12240000: 0.821},
    # Quick Slice 0.909, Savage Fang 0.833, Triniel's Dagger 0.769 (Savage Roar's +10 % is both modes')
    "assassin": {13010000: 0.909, 13270000: 0.833, 13300000: 0.769},
    # Tempest Shot 1.334, Drill Dart 0.769, Arrow Scattershot PvP -30 %, Burst Arrow PvE 0.446 and PvP +30 %, Deadshot
    # 0.76, Explosive Arrow 0.555, Supporting Fire 0.869
    "ranger": {14340000: 1.334, 14050000: 0.769, 14330000: 0.7, 14080000: 0.58, 14010000: 0.76, 14360000: 0.555,
               14380000: 0.869},
    # Firestorm 0.833, Blaze 0.833, Winter's Shackles PvE 0.269 and PvP +5 %, Frost Burst PvP +15 %
    "sorcerer": {15040000: 0.833, 15050000: 0.833, 15110000: 0.283, 15220000: 1.15},
    # Elemental Fusion: PvE -35 %
    "spiritmaster": {16300000: 1.587},
    # Incandescent Blow 0.907, Dark Crush 0.89, Spinning Strike 0.826, Wind's Promise 0.833
    "chanter": {18040000: 0.907, 18100000: 0.89, 18290000: 0.826, 18800000: 0.833},
    # Earth's Retribution 0.656, Judgment Thunder 0.825, Divine Aura 0.626, Condemnation 0.652, Bolt 0.758, Empyrean
    # Lord's Grace 0.667, Noble Aura 0.907
    "cleric": {17010000: 0.656, 17040000: 0.825, 17150000: 0.626, 17350000: 0.652, 17060000: 0.758, 17730000: 0.667,
               17440000: 0.907},
}


def pvp_damage(cd, sid: int) -> float:
    """What a skill's tooltip damage is multiplied by in the PvP mode (``SEASON_2_PVP_DAMAGE``; 1 for the rest, and for
    class data from before Season 2, whose tooltips carry both modes' value). The 23 December patch's PvE changes are
    in the tooltip's value and not in the skill's PvP damage, so they are divided out."""
    if cd.season < SEASON:
        return 1.0
    return SEASON_2_PVP_DAMAGE.get(cd.cls, {}).get(sid, 1.0) / DECEMBER_23_PVE.get((cd.cls, sid), (0, 1.0))[1]


def season_of(raw: dict) -> int:
    """The season a class's data is from: its ``season`` stamp, 1 without one."""
    season = raw.get("season") if isinstance(raw, dict) else None
    return season if type(season) is int and season > 0 else 1
