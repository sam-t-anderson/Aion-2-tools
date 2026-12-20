"""Data-driven kit for any class.

It reads the global skill table and turns tooltips / specialization texts into
simulator actions with a set of regular expressions.  It covers the mechanics
that move DPS the most (damage, cooldown changes, resets, skill speed,
guaranteed crits / multi-hits, damage and attack buffs, on-hit procs) and
ignores pure utility.  Class-specific kits (e.g. ``sorcerer.py``) override it
where a class has bespoke interactions.
"""
from __future__ import annotations

import re

from ..sim.engine import Action
from .base import Build, ClassData, spec_slots
from .game_patches import pvp_damage
from ..model.stats import MULTIHIT_FULL, MULTIHIT_PROCS
from .common import STIGMA_SPEC_STATS
from .sorcerer import Kit

DEFAULT_CAST = 0.95
BUFF_CAST = 0.60
FILLER_CAST = 0.80
CHAIN_FRAC = 1.5           # a chain follow-up ("Adds [X] Chain Skill") vs the base hit. These are
                           # finishers, not weak taps: community L45 parses (0.2.256) measured
                           # chanter Piercing Strike 1.65x Dark Crush, sorcerer Winter's Illusion
                           # 1.86x Winter's Shackles, ranger Shackling Arrow 1.38x Snare Shot and a
                           # Gladiator chain 2.1x — mean ~1.7. 1.5 is a conservative class-agnostic
                           # value (the old 0.60/0.85 placeholders dropped most of a chain's damage).
EXTRA_FRAC = 0.30          # an "Extra damage on hit" spec that gives no number
#: Griffon Arrow's level-15 "Enhanced Crimson Flames - Extra damage when hit while afflicted with Crimson Flames"
#: (0.2.545), as one recorded Ranger with it shows (242 extra hits over 10 of its burns): while the burn lasts, a hit of
#: the caster's lands an extra hit of 0.68 of the burn's tooltip value (the median, 6.84 of its ticks, a tick a tenth of
#: the value), at most one every 0.64 s (the median gap between them; tenth percentile 0.51 s), never a Multi-Hit
#: (3 of 242).
ENHANCED_DOT_FRAC = 0.68
ENHANCED_DOT_ICD = 0.64
#: A burn whose tooltip names no interval (Wave Armor's "Deals {0}-{1} Damage over Time to up to 4 enemies within 3m of
#: the caster for {2}") ticks once a second, as every burn the tooltips time does (0.2.545).
DOT_DEFAULT_EVERY = 1.0

#: A passive's damage proc as its tooltip words it: a chance ("Has a {0}% chance to deal {1}-{2} extra Wind damage ...
#: Cooldown: {3}") or a certain hit ("Deals {0}-{1} Fire damage on hit ...", "... and deals {2}-{3} Earth damage on
#: landing an attack"). The damage can name its element, and the cooldown can be written out ("Cooldown: 1s"); before
#: 0.2.534 either kept a passive's hit out of the PvP mode (Empyrean Lord's Grace, Vitality Evaporation, Corrode,
#: Consecutive Countercurrent). A "deals" inside a sentence counts only on landing an attack or a hit: Murderous
#: Burst's "Removes Menace at 5 stacks and deals" is every fifth hit's, not a proc.
_COOLDOWN = r"Cooldown: (?:\{(\d+)\}|(\d+(?:\.\d+)?)s\b)"
_PROC_DAMAGE = r"\{(\d+)\}-\{\d+\} (?:extra )?(?:(?:Fire|Water|Earth|Wind) )?(?:extra )?damage"
_PROC_CHANCE = re.compile(r"\{(\d+)\}% chance to (?:deal|inflict) \{(\d+)\}-\{\d+\}.*?" + _COOLDOWN, re.S)
_PROC_CERTAIN = re.compile(r"\bDeals " + _PROC_DAMAGE
                           + r"|\bdeals " + _PROC_DAMAGE + r" on (?:landing an attack|hit)\b")
_PROC_COOLDOWN = re.compile(_COOLDOWN)

#: A buff skill's option that adds a stat while the buff lasts (``option_stats``, 0.2.536): the boss kits' stigma reading
#: (``kit.common.STIGMA_SPEC_STATS``) and the wordings it doesn't take; "for (the) duration" may follow any of them.
_OPTION_DURATION = re.compile(r"\s+for (?:the )?duration$")
_OPTION_STATS = (
    (re.compile(r"\+(\d+(?:\.\d+)?)% (?:additional )?Combat Speed"), "combat_speed", 0.01),
    (re.compile(r"\+(\d+(?:\.\d+)?)% Multi-Hit [Cc]hance"), "multihit", 0.01),
    (re.compile(r"\+(\d+(?:\.\d+)?)% [Cc]aster(?:'s)? Attack(?: and \+\d+% party member Attack)?"), "attack_pct", 0.01),
)
#: A buff skill's own stat beyond Attack, Damage Boost and Critical Hit, "for {n}" (0.2.536): Lunge Stance's and Swift
#: Contract's Combat Speed, Power of the Storm's, Element Enhancement's Fire and Water Boost.
_BUFF_TOOLTIP_STATS = ((r"Combat Speed by \{(\d+)\}%", "combat_speed", 0.01), (r"Fire Boost by \{(\d+)\}%", "fire_amp", 0.01),
                       (r"Water Boost by \{(\d+)\}%", "water_amp", 0.01))
#: The passives the kits model with their own hooks, the PvP kit's (``kit.pvp``) and the boss kits' (Murderous Burst's
#: in ``kit.gladiator``): a buff's "x1.5 [passive] effect" raises them too (``Kit.scales``).
HOOKED_PASSIVES = frozenset({"Murderous Burst", "Exploit Weakness", "Fire Mark"})
#: A buff whose effect is a chance of an extra hit on each attack while it lasts (0.2.538): "Has a {0}% chance to deal
#: {1}-{2} extra Fire damage to enemies on landing an attack for {3}. Cooldown: {4}" (Flame Blessing).
_TIMED_PROC = re.compile(r"\{(\d+)\}% chance to (?:deal|inflict) \{\d+\}-\{\d+\}[^.]*?on landing an attack for \{(\d+)\}")
#: An orb that, while it lasts, has a chance to fire a shot as the caster attacks (0.2.539): "Summons an orb that provides
#: supporting fire for {0} near the caster. The orb has a {1}% chance to fire a shot dealing {2}-{3} Wind damage ...
#: Firing Cooldown: {7}" (Supporting Fire).
_ORB = re.compile(r"[Ss]ummons .*? for \{(\d+)\}.*?has a \{(\d+)\}% chance to fire a shot dealing \{\d+\}-\{\d+\}", re.S)
#: How often an orb gets its chance to fire, from the recorded orbs whose chance is known: the 30 s ones (level 10 and
#: up, so 50 %) fired 1.17 shots a second (median of 14 summons, 0.90 to 1.31), each shot the 0.5 s firing cooldown
#: after the last plus a wait that fits 5.7 chances a second. So an orb fires every ``cooldown + 1 / (5.7 x chance)``
#: s: 1.18 shots a second at 50 % and 0.83 at 25 %, where the slowest recorded 15 s orbs fired 0.87 to 0.99. The
#: simulation's own hits come sparser than the game's skill and passive events, so the orb fires at this rate.
ORB_TRIGGERS_PER_S = 5.7
#: A summon that attacks on its own while it lasts (0.2.538): "Summons a Noble Aura near the caster that lasts for {0}.
#: ... Deals {1}-{2} Earth damage to a target within 20m. Aura Attack Cooldown: {3}" (Noble Aura).
_SUMMON = re.compile(r"[Ss]ummons .*? that lasts for \{(\d+)\}.*?Attack Cooldown: \{(\d+)\}", re.S)
#: Damage over time (0.2.540): "deals {a}-{b} Fire Damage over Time every {i} for {d}" and its other wordings, "{a}
#: damage every {i} for {d}" (Earth Punishment, Voice of Doom), "Inflicts Bleed on targets, dealing {a}-{b} Fire damage
#: every 1s and ... for {d}" (Drill Dart), "Inflicts Crimson Flames for {d}. Crimson Flames: Takes {a}-{b} Fire Damage
#: over Time every 1s" (Griffon Arrow) and "inflict Poison for {d} ... Poison deals {a}~{b} Damage over Time every 1s"
#: (Apply Poison). The tooltip reading had none before.
_DOT = re.compile(r"\{(\d+)\}(?:[-~]\{\d+\})? (?:(Fire|Water|Wind|Earth) )?(?:Damage over Time|damage) every "
                  r"(?:\{(\d+)\}|(\d+(?:\.\d+)?)s)")
_DOT_UNTIMED = re.compile(r"\{(\d+)\}(?:[-~]\{\d+\})? (?:(Fire|Water|Wind|Earth) )?Damage over Time\b(?! every)")
_DOT_FOR = re.compile(r"\bfor \{(\d+)\}")
_DOT_INFLICT = re.compile(r"\b[Ii]nflict(?:s|ing)? ([A-Z][\w' ]*?) for \{(\d+)\}")
_DOT_STATUS = re.compile(r"(?:^|[.|]\s*)([A-Z][\w' ]*?): (?:Deals|Takes|Increases)")
_DOT_NAMED = re.compile(r"\b[Ii]nflict(?:s|ing)? ([A-Z][\w']*(?: [A-Z][\w']*)*)")
#: A skill option's buff on the caster for a number of seconds: "+20% caster Critical Damage Boost for 10s on hit".
_SELF_BUFF = {"Attack": "attack_pct", "Critical Damage Boost": "crit_dmg", "Combat Speed": "combat_speed",
              "Double Chance": "double", "Perfect Chance": "perfect"}


def option_stats(text: str, *, pvp: bool = False) -> dict[str, float]:
    """The stats a buff skill's option gives while the buff lasts, from its text (0.2.536); {} for one that gives none
    the damage model has (Accuracy, Move Speed, healing, crowd control). "+50% Multi-Hit chance" also lands every
    Multi-Hit whole, as Zikel's Blessing's and Bow of Blessing's did in the recordings (0.2.382)."""
    text = _OPTION_DURATION.sub("", text.strip())
    if m := re.fullmatch(r"\+(\d+(?:\.\d+)?)% PvE Damage Boost and \+(\d+(?:\.\d+)?)% PvP Damage Boost", text):
        return {"amp": float(m.group(2 if pvp else 1)) / 100}
    if m := re.fullmatch(r"\+(\d+(?:\.\d+)?)% additional Fire and Water Boost", text):
        return {"fire_amp": float(m.group(1)) / 100, "water_amp": float(m.group(1)) / 100}
    for pattern, stat, scale in STIGMA_SPEC_STATS + _OPTION_STATS:
        if m := pattern.fullmatch(text):
            out = {stat: float(m.group(1)) * scale}
            if stat == "multihit" and float(m.group(1)) == 50:
                out[MULTIHIT_FULL] = 1.0
            return out
    return {}


def _ms(v) -> float:
    return v["ms"] / 1000.0 if isinstance(v, dict) and "ms" in v else float(v)


def _key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def _damage_pairs(vals):
    return [v for v in (vals or []) if isinstance(v, list) and len(v) == 2
            and all(isinstance(x, (int, float)) for x in v)]


PASSIVE_STATS = [
    (r"PvE Damage Boost by \{(\d+)\}%", "amp_pve", 0.01),
    # (not a "Critical Damage Boost": until 0.2.535 Assault Stance, Hunter's Resolve, Earth's Grace and Wind's Promise
    # also counted as a Damage Boost of the same size in PvP)
    (r"(?<!PvE )(?<!PvP )(?<!Critical )Damage Boost by \{(\d+)\}%", "amp_all", 0.01),
    (r"Critical Damage Boost by \{(\d+)\}%", "crit_dmg", 0.01),
    (r"Critical Hit by \{(\d+)\}", "crit", 1),
    (r"Double Chance by \{(\d+)\}%", "double", 0.01),
    (r"Perfect Chance by \{(\d+)\}%", "perfect", 0.01),
    (r"Accuracy by \{(\d+)\}", "accuracy", 1),
    (r"Multi-hit Chance by \{(\d+)\}%", "multihit", 0.01),
    (r"Combat Speed by \{(\d+)\}%", "combat_speed", 0.01),
]
#: Boss mode's positional Damage Boosts (``passive_stats``, 0.2.537): the boss kits' ``front_amp`` and ``back_amp``.
_POSITIONAL_STATS = [(r"Front Attack Damage Boost by \{(\d+)\}%", "front_amp", 0.01),
                     (r"Back Attack Damage Boost by \{(\d+)\}%", "back_amp", 0.01)]
CONDITIONAL_PASSIVE = re.compile(r"\bwhen\b|\bfor \{\d+\}|on Block|on Evasion|after", re.I)

#: Crowd control that stops a player acting (World PvP credits it); Root, Slow, Knock Back, Blind and
#: Seal do not count.
HARD_CC = ("Stun", "Knockdown", "Airborne", "Fear", "Sleep", "Frost")
_CC = "|".join(HARD_CC)
#: a crowd-control clause that only applies in a state the simulation does not track
_CC_CONDITION = re.compile(r"NPC|on Evasion|on Block|after using|while |when removing|on hitting a target", re.I)


def targets_of(tip: str, vals=()) -> int:
    """Enemies one cast can hit ("up to N enemies", N written out or a tooltip value); 1 when none."""
    m = re.search(r"up to (\d+) enemies", tip)
    if m:
        return int(m.group(1))
    m = re.search(r"up to \{(\d+)\} enemies", tip)
    if m and int(m.group(1)) < len(vals) and isinstance(vals[int(m.group(1))], (int, float)):
        return max(1, int(vals[int(m.group(1))]))
    return 1


def reach_of(tip: str) -> float | None:
    """How far from the caster the skill reaches: its target range, else its radius around the caster."""
    n = r"(\d+(?:\.\d+)?)m"
    m = re.search(rf"target(?: [A-Za-z']+){{0,3}}? within {n}", tip) or re.search(rf"within {n}", tip) \
        or re.search(rf"(?:Rushes|Moves|Leaps) (?:forward )?{n}", tip)
    return float(m.group(1)) if m else None


def control_of(name: str, tip: str, vals, spec_texts) -> float:
    """Expected seconds of hard crowd control on each enemy hit, per cast: the tooltip's own Stun /
    Knockdown / Airborne / Fear / Sleep / Frost at its chance and duration, with the chosen
    specializations' extra duration and chance. Conditional clauses are left out."""
    def val(i):
        i = int(i)
        return vals[i] if i < len(vals) else None
    cc: dict[str, list] = {}
    for clause in re.split(r"(?<=[.])\s+|, and |;", tip):
        m = re.search(rf"[Ii]nflict(?:s|ing)? ({_CC})(?: on (?:the )?targets?)? for \{{(\d+)\}}", clause)
        if not m or _CC_CONDITION.search(clause):
            continue
        dur = val(m.group(2))
        if not isinstance(dur, (dict, int, float)):
            continue
        mc = re.search(r"\{(\d+)\}% chance", clause)
        chance = val(mc.group(1)) / 100.0 if mc and isinstance(val(mc.group(1)), (int, float)) else 1.0
        cc[m.group(1)] = [chance, _ms(dur)]
    for t in spec_texts:
        if m := re.search(rf"^\+(\d+)s (?:\[.+?\] )?({_CC}) duration", t):
            if m.group(2) in cc:
                cc[m.group(2)][1] += float(m.group(1))
        elif m := re.search(rf"^\+(\d+)% (?:\[.+?\] )?(?:additional )?(?:PC target )?({_CC}) Chance", t):
            if m.group(2) in cc:
                cc[m.group(2)][0] = min(1.0, cc[m.group(2)][0] + float(m.group(1)) / 100)
        elif m := re.search(rf"^(?:Has a )?(\d+)% chance to (?:rotate and )?inflict ({_CC})(?: on the target)? for (\d+)s(.*)$", t):
            tail = m.group(4)
            other = re.search(r"\[(.+?)\]", tail)
            if _CC_CONDITION.search(tail) or "afflicted with" in tail or (other and other.group(1) != name):
                continue
            chance, dur = float(m.group(1)) / 100, float(m.group(3))
            cur = cc.get(m.group(2))
            cc[m.group(2)] = [min(1.0, (cur[0] if cur else 0.0) + chance * (1 - (cur[0] if cur else 0.0))),
                              max(dur, cur[1] if cur else 0.0)]
    return sum(chance * dur for chance, dur in cc.values())


def _target_bonus(more: float, less: float, k: int) -> float:
    """The "+N% damage when more / less targets hit" factor at ``k`` targets, relative to the single-target
    value the kit applies: the more-targets bonus grows to its full size at 4 targets, the less-targets
    bonus shrinks to nothing there (linear in between)."""
    if k <= 1 or not (more or less):
        return 1.0
    frac = (min(k, 4) - 1) / 3
    return ((1 + more * (0.25 + 0.75 * frac)) / (1 + more * 0.25)) * ((1 + less * (1 - frac)) / (1 + less))


def dot_of(tip: str, v) -> dict | None:
    """A skill's damage over time from its tooltip (0.2.540), or None. The tooltip's value is the total over the
    tooltip's time (``SkillUIMinDmgsum``), spread evenly over its ticks, as the hand-written kits read it (Drill Dart's
    Bleed, Chain of Torment's, Curse, Apply Poison) and as the recorded ticks show: a tenth of the total a second for a
    10 s burn (Griffon Arrow's Crimson Flames, Fire Wall's Embers, Earth Punishment). Its time is the clause's own
    "for {d}", else that of the status it inflicts ("Inflicts Crimson Flames for {2}"). Returns ``{"tick": [flat,
    coef %], "every": s, "lasts": s, "element", "status", "index"}``; its options change "every" and "lasts" with the
    tick kept (``dot_option``)."""
    m = _DOT.search(tip) or _DOT_UNTIMED.search(tip)
    if not m:
        return None
    ai = int(m.group(1))
    pair = v[ai] if ai < len(v) else None
    if not (isinstance(pair, list) and len(pair) == 2 and all(isinstance(x, (int, float)) for x in pair)):
        return None
    if m.re is _DOT_UNTIMED:
        every = DOT_DEFAULT_EVERY                     # no interval in the tooltip (0.2.545)
    elif m.group(3) is not None:
        iv = v[int(m.group(3))] if int(m.group(3)) < len(v) else None
        if not (isinstance(iv, dict) and "ms" in iv):
            return None
        every = _ms(iv)
    else:
        every = float(m.group(4))
    end = tip.find(".", m.end())
    mf = _DOT_FOR.search(tip[m.end(): end if end >= 0 else len(tip)])
    inflicted = list(_DOT_INFLICT.finditer(tip[:m.start()]))
    di = int(mf.group(1)) if mf else int(inflicted[-1].group(2)) if inflicted else None
    if di is None or di >= len(v) or not (isinstance(v[di], dict) and "ms" in v[di]):
        return None
    lasts = _ms(v[di])
    if lasts <= 0 or every <= 0:
        return None
    named = list(_DOT_STATUS.finditer(tip[:m.start()])) or list(_DOT_NAMED.finditer(tip[:m.start()]))
    status = named[-1].group(1) if named else "DoT"
    share = every / lasts
    return {"tick": [pair[0] * share, pair[1] * share], "every": every, "lasts": lasts,
            "element": m.group(2).lower() if m.group(2) else None, "status": status, "index": ai,
            "total": [float(pair[0]), float(pair[1])]}


def dot_option(dot: dict, text: str, name: str = "") -> bool:
    """A damage-over-time option of skill ``name``, applied to ``dot`` (0.2.540). "+10s Damage over Time duration",
    "+3s Damage over Time", the status's own ("+2s Bleed duration", "+10s Corrode effect duration", "+10s Frostbite
    duration") and the skill's ("+10s [Earth Punishment] and [Earth's Blessing] duration", not a summon's "summoning
    duration") add ticks of the same size. "-50% Damage over Time intervals" and "reduces Damage over Time interval by
    50%" make them come twice as often, as the recorded ticks of Chain of Torment, Debilitating Mark and Griffon Arrow
    at those options show (every 0.5 s, of the size they are every 1 s)."""
    if m := (re.fullmatch(r"\+(\d+(?:\.\d+)?)s (.+?)(?: effect)? duration", text)
             or re.fullmatch(r"\+(\d+(?:\.\d+)?)s (Damage over Time)", text)):
        what = m.group(2)
        if what in ("Damage over Time", dot["status"]) or (f"[{name}]" in what and "summoning" not in what):
            dot["lasts"] += float(m.group(1))
            return True
        return False
    if m := (re.fullmatch(r"-(\d+)% Damage over Time intervals?", text)
             or re.search(r"reduces Damage over Time interval by (\d+)%", text)):
        dot["every"] *= 1 - float(m.group(1)) / 100
        return True
    return False


def build_kit(build: Build, cd: ClassData, filler: str | None = None, *, pvp: bool = False) -> Kit:
    """The kit read from the class's tooltips. Its ``scales`` map a passive's name to the buffs that raise its effect
    while they last ("x1.5 [Empyrean Lord's Grace] effect for the duration"): (the buff's key, the factor) each, for
    the passive's hit here and for the PvP kit's own passive hooks (``kit.pvp``), 0.2.536."""
    boost_kind = "PvP" if pvp else "PvE"

    def boost_match(text):
        return (re.search(rf"{boost_kind} Damage Boost by \{{(\d+)\}}%", text)
                or re.search(r"(?<!PvE )(?<!PvP )(?<!Critical )Damage Boost by \{(\d+)\}%", text))

    L = build.effective_levels(cd)
    specs = {sid: set(v) for sid, v in build.specs.items()}
    name_to_key = {s["name"]: _key(s["name"]) for s in cd.skills.values()}
    A: dict[str, Action] = {}
    static: dict[str, float] = {}
    procs = []
    dot_procs = []                    # a chance of damage over time on landing an attack (Apply Poison, 0.2.540)
    scales: dict[str, list[tuple[str, float]]] = {}
    notes = []

    def chosen(sid):
        s = cd.skills[sid]
        return [x for x in s.get("specs", []) if x["id"] in specs.get(sid, set())
                and x["unlock"] <= L.get(sid, 1)]

    # ---------------------------------------------------------------- passives
    for sid, s in cd.skills.items():
        if s["kind"] != "passive":
            continue
        v = cd.vals(sid, max(1, L.get(sid, 1))) or []
        tip = re.sub(r"<[^>]+>", "", s.get("tip", ""))
        for field, value in passive_stats(cd, sid, L.get(sid, 1), pvp=pvp):
            static[field] = static.get(field, 0.0) + value
        cond = _proc_condition(tip, v)
        k = pvp_damage(cd, sid) if pvp else 1.0       # Season 2's one-mode changes (kit.game_patches, 0.2.532)
        m = _PROC_CHANCE.search(tip)
        if m:
            ci, di = int(m.group(1)), int(m.group(2))
            if di < len(v) and isinstance(v[di], list):
                icd = _proc_cooldown(m.group(3), m.group(4), v)
                procs.append((s["name"], v[ci] / 100.0, [x * k for x in v[di]], icd, cond, cd.damage_element(sid)))
        elif (m := _PROC_CERTAIN.search(tip)) and _damage_pairs(v):
            di = int(m.group(1) or m.group(2))
            pair = v[di] if di < len(v) and isinstance(v[di], list) else _damage_pairs(v)[0]
            m2 = _PROC_COOLDOWN.search(tip)
            icd = _proc_cooldown(m2.group(1), m2.group(2), v) if m2 else 1.0
            procs.append((s["name"], 1.0, [x * k for x in pair], icd, cond, cd.damage_element(sid)))
        elif (dot := dot_of(tip, v)) and (mc := re.search(r"\{(\d+)\}% chance to [^.]*?on landing an attack", tip)) \
                and int(mc.group(1)) < len(v) and isinstance(v[int(mc.group(1))], (int, float)):
            m2 = _PROC_COOLDOWN.search(tip, mc.end())
            dot["tick"] = [x * k for x in dot["tick"]]
            dot["element"] = dot["element"] or cd.damage_element(sid)
            dot_procs.append((s["name"], v[int(mc.group(1))] / 100.0, dot,
                              _proc_cooldown(m2.group(1), m2.group(2), v) if m2 else 1.0, cond))

    def amplified(amplify, buff_key):
        """A buff's "xN [passive] effect" options while it lasts (0.2.536): the passive's stats N - 1 times over (a
        Damage Boost as the buff's), and its hit or PvP hook N times as large (``scales``), for a passive with
        something modeled to raise. Returns the stats and whether any passive was raised."""
        stats, raised_any = {}, False
        for passive, factor in amplify:
            psid = (cd.by_name.get(passive) or {}).get("id")
            if psid is None or cd.skills[psid]["kind"] != "passive":
                continue
            raised = passive_stats(cd, psid, L.get(psid, 1), pvp=pvp)
            for field, value in raised:
                field = "amp" if field in ("amp_all", "amp_pvp", "amp_pve") else field
                stats[field] = stats.get(field, 0.0) + (factor - 1) * value
            if raised or any(p[0] == passive for p in procs) or passive in HOOKED_PASSIVES:
                scales.setdefault(passive, []).append((buff_key, factor))
                raised_any = True
        return stats, raised_any

    # ----------------------------------------------------------------- actives
    fillers = []
    utility: set = set()
    apply_dur_by: dict[str, float] = {}
    for sid, s in cd.skills.items():
        if s["kind"] not in ("active", "stigma"):
            continue
        if s["kind"] == "stigma" and sid not in build.stigmas:
            continue
        lvl = build.stigmas[sid] if s["kind"] == "stigma" else max(1, L.get(sid, 1))
        v = cd.vals(sid, lvl) or []
        tip = re.sub(r"<[^>]+>", "", s.get("tip", ""))
        pairs = _damage_pairs(v) if re.search(r"damage", tip, re.I) else []
        if pvp and pairs:
            k = pvp_damage(cd, sid)                    # Season 2's one-mode changes (kit.game_patches, 0.2.532)
            pairs = [[f * k, c * k] for f, c in pairs]
        # its damage over time (0.2.540), with Season 2's PvP factor in PvP as its hit; a skill whose only damage is
        # its damage over time has no hit of its own
        dot = dot_of(tip, v) if pairs else None
        if dot:
            if pvp:
                dot["tick"] = [x * pvp_damage(cd, sid) for x in dot["tick"]]
                dot["total"] = [x * pvp_damage(cd, sid) for x in dot["total"]]
            dot["element"] = dot["element"] or cd.damage_element(sid)
            if dot["index"] == next(i for i, x in enumerate(v) if isinstance(x, list) and len(x) == 2):
                pairs = []
        # 0.2.538: a buff whose effect is an extra hit on each attack (Flame Blessing), and a summon that attacks on its
        # own (Noble Aura): no hit of their own on the cast, which the reading took them for before
        timed_proc = summon = enhanced = None
        if pairs and (mtp := _TIMED_PROC.search(tip)) and int(mtp.group(1)) < len(v):
            m2 = _PROC_COOLDOWN.search(tip, mtp.end())
            timed_proc = {"chance": float(v[int(mtp.group(1))]) / 100, "dmg": pairs[0],
                          "icd": _proc_cooldown(m2.group(1), m2.group(2), v) if m2 else 1.0}
            pairs = []
        elif pairs and (mo := _ORB.search(tip)) and max(int(mo.group(1)), int(mo.group(2))) < len(v):
            # an orb (Supporting Fire, 0.2.539): a summon whose shots come at the recorded rate (ORB_TRIGGERS_PER_S)
            m2 = _PROC_COOLDOWN.search(tip, mo.end())
            summon = {"lasts": _ms(v[int(mo.group(1))]), "chance": float(v[int(mo.group(2))]) / 100, "dmg": pairs[0],
                      "icd": _proc_cooldown(m2.group(1), m2.group(2), v) if m2 else 1.0}
            pairs = []
        elif pairs and (msu := _SUMMON.search(tip)) and max(int(msu.group(1)), int(msu.group(2))) < len(v):
            summon = {"lasts": _ms(v[int(msu.group(1))]), "every": _ms(v[int(msu.group(2))]), "dmg": pairs[0]}
            pairs = []
        cdv = cd.cd(sid, lvl)
        mp = cd.mp(sid, lvl)
        key = name_to_key[s["name"]]
        cast = DEFAULT_CAST
        mult, skill_speed, tags = 1.0, 0.0, []
        on_hit_cd, on_cast_cd, resets, buffs = [], [], [], []
        dur_buff = None
        chain = False
        uses = 1                              # "+N consecutive use(s)": presses one cooldown allows
        more = less = 0.0
        crit_share = crit_flat = 0.0          # "+30% skill Critical Hit", "+300 skill Critical Hit" (0.2.536)
        amplify, opt_stats, timed = [], {}, False
        if s["kind"] == "stigma":
            active_specs = [x["text"] for x in s.get("specs", []) if x["unlock"] <= lvl]
        else:
            active_specs = [x["text"] for x in chosen(sid)]
        for t in active_specs:
            if m := re.match(r"-(\d+)s cooldown$", t):
                cdv = max(0.0, cdv - float(m.group(1)))
            elif m := re.search(r"-(\d+)s \[(.+?)\] cooldown(.*)$", t):
                target = name_to_key.get(m.group(2), _key(m.group(2)))
                if "on hit" in m.group(3) or "per" in m.group(3):
                    on_hit_cd.append((target, float(m.group(1))))
                elif target == key:
                    cdv = max(0.0, cdv - float(m.group(1)))
                else:
                    on_cast_cd.append((target, float(m.group(1))))
            elif m := re.search(r"-(\d+)s all skill cooldowns(.*)$", t):
                (on_hit_cd if "on hit" in m.group(2) else on_cast_cd).append(("all", float(m.group(1))))
            elif timed_proc and (m := re.fullmatch(r"-(\d+)% extra damage cooldown", t)):
                timed_proc["icd"] *= 1 - float(m.group(1)) / 100          # Flame Blessing's level 20
            elif summon and (m := re.fullmatch(r"-(\d+(?:\.\d+)?)s Aura attack cooldown", t)):
                summon["every"] = max(0.5, summon["every"] - float(m.group(1)))   # Noble Aura's level 20
            elif summon and "chance" in summon and (m := re.fullmatch(r"\+(\d+)% activation chance", t)):
                summon["chance"] += float(m.group(1)) / 100                  # Supporting Fire's level 5
            elif summon and "chance" in summon and (m := re.fullmatch(r"\+(\d+)s duration", t)):
                summon["lasts"] += float(m.group(1))                           # Supporting Fire's level 10
            elif dot and (me := re.fullmatch(r"Enhanced (.+?) - Extra damage when hit while afflicted with (.+)", t)) \
                    and me.group(1) == me.group(2) == dot["status"]:
                enhanced = {"frac": ENHANCED_DOT_FRAC, "icd": ENHANCED_DOT_ICD}   # Griffon Arrow's level 15 (0.2.545)
            elif dot and dot_option(dot, t, s["name"]):
                pass                                   # its damage over time's time and interval (0.2.540)
            elif m := re.search(r"Reset \[(.+?)\] cooldown", t):
                resets.append(name_to_key.get(m.group(1), _key(m.group(1))))
            elif m := re.search(r"\+(\d+)% Skill Speed", t, re.I):
                skill_speed += float(m.group(1)) / 100
            elif re.search(r"Critical Hit on hit|lands as a? ?Critical Hit", t, re.I):
                tags.append("crit")
            elif re.search(r"Multi-Hit on hit|lands as a? ?Multi-Hit", t, re.I) and not t.startswith("+"):
                tags.append("multi")
            elif m := re.match(r"\+(\d+)% Multi-Hit (?:Chance )?on hit", t, re.I):
                tags.append(f"mh{m.group(1)}")
            # the option audit's readings (0.2.536 in PvP, the boss kits' generic fallback too since 0.2.537)
            elif pairs and (m := re.fullmatch(r"\+(\d+)% Multi-Hit Chance", t, re.I)):
                tags.append(f"mh{m.group(1)}")        # Season 2's wording on a damage skill, "on hit" left out
            elif m := re.fullmatch(r"\+(\d+)% skill Critical Hit", t):
                crit_share += float(m.group(1)) / 100   # that share more of the Critical Hit stat on its hits
            elif m := re.fullmatch(r"\+(\d+) (?:[Ss]kill|Aura) Critical Hit", t):
                crit_flat += float(m.group(1))
            elif m := re.search(r"skill Critical Hit by (\d+)%", t):
                crit_share += float(m.group(1)) / 100
            elif m := re.search(r"Up to \+(\d+)% damage when more targets hit", t):
                mult *= 1 + float(m.group(1)) / 400   # single target: first quarter
                more += float(m.group(1)) / 100
            elif m := re.search(r"up to \+?(\d+)% (?:more )?damage when less targets", t, re.I):
                mult *= 1 + float(m.group(1)) / 100
                less += float(m.group(1)) / 100
            elif m := re.search(r"\+(\d+)% damage", t):
                mult *= 1 + float(m.group(1)) / 100
            elif m := re.search(r"(\d+)% more damage", t, re.I):
                mult *= 1 + float(m.group(1)) / 100
            elif m := re.match(r"\+(\d+) consecutive uses?", t):
                uses += int(m.group(1))               # Flash Slice's level-12 "+1": two presses a cooldown
            elif re.search(r"[Aa]dds \[.+?\] Chain Skill", t):
                chain = True                          # a follow-up hit the generic model otherwise drops
            elif re.search(r"[Ee]xtra damage on hit", t) or t == f"Extra damage on landing [{s['name']}]":
                mult *= 1 + EXTRA_FRAC                 # "Extra damage on hit": size not in the client data (Deadshot's
                #                                        "Extra damage on landing [Deadshot]" too, 0.2.545)
            elif m := re.search(r"-(\d+)% MP (?:Cost|consumed)", t):
                mp *= 1 - float(m.group(1)) / 100
            elif m := re.search(r"\+(\d+)% (?:[Cc]aster(?:'s)? )?(Attack|Critical Damage Boost|Combat Speed|Double Chance|"
                                r"Perfect Chance) for (\d+)s", t):
                buffs.append((_SELF_BUFF[m.group(2)], float(m.group(1)) / 100, float(m.group(3))))
            elif m := re.search(rf"\+(\d+)% {boost_kind} Damage Boost.*?for (\d+)s", t):
                buffs.append(("amp", float(m.group(1)) / 100, float(m.group(2))))
            elif m := re.fullmatch(r"x(\d+(?:\.\d+)?) \[(.+?)\] effect(?: for the duration)?", t):
                amplify.append((m.group(2), float(m.group(1))))
            elif opt := option_stats(t, pvp=pvp):
                for field, value in opt.items():
                    opt_stats[field] = opt_stats.get(field, 0.0) + value
        if summon and "chance" in summon:
            summon["every"] = summon["icd"] + 1 / (ORB_TRIGGERS_PER_S * summon["chance"])
        # buff skills: "Increases ... Attack by {0}% ... for {n}"
        buff_stats = {}
        if not pairs and not dot:              # a burn of its own (Wave Armor's, 0.2.545) makes a damage skill
            m = re.search(r"Attack by \{(\d+)\}%", tip)
            md = re.search(r"for \{(\d+)\}", tip)
            if m and md:
                buff_stats["attack_pct"] = v[int(m.group(1))] / 100
                dur_buff = _ms(v[int(md.group(1))])
            m = boost_match(tip)
            if m and md:
                buff_stats["amp"] = v[int(m.group(1))] / 100
                dur_buff = _ms(v[int(md.group(1))])
            m = re.search(r"Critical Hit by \{(\d+)\}", tip)
            if m and md:
                buff_stats["crit"] = v[int(m.group(1))]
                dur_buff = _ms(v[int(md.group(1))])
            for pat, field, scale in _BUFF_TOOLTIP_STATS:
                m = re.search(pat, tip)
                if m and md and int(m.group(1)) < len(v) and isinstance(v[int(m.group(1))], (int, float)):
                    buff_stats[field] = buff_stats.get(field, 0.0) + v[int(m.group(1))] * scale
                    dur_buff = _ms(v[int(md.group(1))])
            aura = re.search(rf"{boost_kind} Damage Boost and {boost_kind} Damage Tolerance by \{{(\d+)\}}%", tip)
            if aura and not md and int(aura.group(1)) < len(v):
                # a toggled party aura without a duration (Light of Protection, Undefeated Mantra): on the whole
                # fight with its options, as the boss kits take it (0.2.536)
                amp_field = "amp_pvp" if pvp else "amp_pve"
                static[amp_field] = static.get(amp_field, 0.0) + v[int(aura.group(1))] / 100
                for field, value in opt_stats.items():
                    field = amp_field if field == "amp" else field
                    static[field] = static.get(field, 0.0) + value
                continue
            if md and int(md.group(1)) < len(v) and (buff_stats or opt_stats or amplify or timed_proc or summon):
                # its options for as long as it lasts, and each "xN [passive] effect" while it lasts: the passive's
                # stats N times over and its hit N times as large (``scales``), 0.2.536
                dur_buff = summon["lasts"] if summon else _ms(v[int(md.group(1))])
                for field, value in opt_stats.items():
                    buff_stats[field] = buff_stats.get(field, 0.0) + value
                raised, timed = amplified(amplify, key)
                for field, value in raised.items():
                    buff_stats[field] = buff_stats.get(field, 0.0) + value
                timed = timed or bool(buff_stats) or bool(timed_proc) or bool(summon)
            if not buff_stats and not timed and not control_of(s["name"], tip, v, active_specs):
                continue      # utility skill: not part of a DPS rotation
            cast = BUFF_CAST
        effect = None
        mde = re.search(r"for \{(\d+)\}", tip) if (pairs or dot) and (amplify or opt_stats) else None
        if mde and int(mde.group(1)) < len(v) and isinstance(v[int(mde.group(1))], dict):
            # a damage skill's options for as long as its effect lasts, the tooltip's "for {n}": its "xN [passive]
            # effect for the duration" (Wave Armor's Murderous Burst), and since 0.2.537 its stat options (Flame
            # Blessing's "+100 Critical Hit")
            raised, any_raised = amplified(amplify, f"{key}_effect")
            for field, value in opt_stats.items():
                raised[field] = raised.get(field, 0.0) + value
            if any_raised or raised:
                effect = (f"{key}_effect", _ms(v[int(mde.group(1))]), raised)
        hits = cd.hits(sid, 1)
        is_filler = s["kind"] == "active" and cdv <= 0 and bool(pairs)
        if is_filler:
            cast = FILLER_CAST
            fillers.append(key)
        stag = "afflicted with Stagger" in tip
        requires = ("stagger",) if stag else ()
        mreq = re.search(r"afflicted with ([A-Z][\w' :]+?)(?= within| and|,|\.|$)", tip)
        if mreq and mreq.group(1) in name_to_key and mreq.group(1) != s["name"]:
            requires = requires + (name_to_key[mreq.group(1)],)
        if summon:
            requires = requires + ("!" + key,)        # not summoned again while it is out: a cast only renews it
        if pairs:
            mb = re.search(rf"increases the caster's (?:{boost_kind} )?Damage Boost by \{{(\d+)\}}%.*?for \{{(\d+)\}}", tip)
            if mb and int(mb.group(1)) < len(v) and int(mb.group(2)) < len(v):
                buffs.append(("amp", v[int(mb.group(1))] / 100, _ms(v[int(mb.group(2))])))
            ma = re.search(r"increases the caster's Attack by \{(\d+)\}%.*?for \{(\d+)\}", tip)
            if ma and int(ma.group(1)) < len(v) and int(ma.group(2)) < len(v):
                buffs.append(("attack_pct", v[int(ma.group(1))] / 100, _ms(v[int(ma.group(2))])))
        apply_dur = next((_ms(x) for x in v if isinstance(x, dict) and "ms" in x), 10.0)
        dmg = pairs[0] if pairs else None

        def on_cast(sim, a, dmg=dmg, hits=hits, mult=mult, tags=tuple(tags), on_hit_cd=tuple(on_hit_cd),
                    resets=tuple(resets), buffs=tuple(buffs), buff_stats=buff_stats, dur_buff=dur_buff,
                    on_cast_cd=tuple(on_cast_cd), chain=chain, more=more, less=less, el=cd.damage_element(sid),
                    crit_share=crit_share, crit_flat=crit_flat, timed=timed, effect=effect, timed_proc=timed_proc,
                    summon=summon, dot=dot, enhanced=enhanced):
            # World PvP: an area skill lands on every enemy it reaches (the scenario's count, at most the
            # tooltip's); damage and crowd control count once per enemy hit
            k = min(a.targets, sim.target.aoe_targets) if sim.target.aoe_targets > 1 else 1
            if k > 1:
                mult *= k * _target_bonus(more, less, k)
            if a.control:
                sim.control(a.control * k)
            for g, sec in on_cast_cd:
                if g != a.key:
                    sim.reduce_cd(g, sec)
            mods = None
            htags = tuple(t for t in tags if not t.startswith("mh"))
            for t in tags:
                if t.startswith("mh"):
                    mods = {"multihit": float(t[2:]) / 100}
            if crit_share or crit_flat:
                mods = dict(mods or {})
                mods["crit"] = crit_flat + crit_share * (sim.base.crit_stat + sim.stat_mods(sim.t).get("crit", 0.0))
            if dmg:
                def each(sim, t, i):
                    for g, sec in on_hit_cd:
                        if g != a.key:
                            sim.reduce_cd(g, sec)
                sim.hit(a.name, dmg[0], dmg[1] / 100.0, n=hits, spread=0.3 * (hits - 1), element=el,
                        mult=mult, tags=htags, mods=mods, on_each=each if on_hit_cd else None)
                if chain:
                    sim.hit(f"{a.name} (chain)", dmg[0] * CHAIN_FRAC, dmg[1] / 100.0 * CHAIN_FRAC, element=el,
                            mult=mult, tags=htags, delay=0.55)
            if dot:
                sim.dot(f"{a.key}_dot", f"{a.name} ({dot['status']})", dot["tick"][0] * k, dot["tick"][1] / 100.0 * k,
                        dot["every"], dot["lasts"], element=dot["element"])
                if enhanced:
                    _hook_enhanced_dot(sim, a.key, a.name, dot, enhanced)
            for g in resets:
                sim.reset_cd(g)
            sim.debuff(a.key, apply_dur_by.get(a.key, 10.0))
            for field, val, dur in buffs:
                sim.buff(f"{a.key}_{field}", dur, {field: val})
            if (buff_stats or timed) and dur_buff:
                sim.buff(a.key, dur_buff, buff_stats)
            if effect:
                sim.buff(effect[0], effect[1], dict(effect[2]))
            if timed_proc:
                _hook_timed_proc(sim, a.key, a.name, timed_proc, el)
            if summon:
                # an orb's "Critical Hit on hit" (Supporting Fire's level 20) is on its shots
                _summon(sim, a.key, a.name, summon, el, crit_flat, tuple(t for t in htags if t in ("crit", "multi")))
        apply_dur_by[key] = apply_dur
        A[key] = Action(key, s["name"], sid, cast, cooldown=cdv, mp=mp, requires=requires,
                        skill_speed=skill_speed, on_cast=on_cast, is_filler=is_filler,
                        requires_charge=bool(re.search(r"\bCharge (?:Levels|Skill)\b", tip)
                                             or any("Changes to Charge Skill" in t for t in active_specs)),
                        targets=targets_of(tip, v), reach=reach_of(tip), uses=uses,
                        control=control_of(s["name"], tip, v, active_specs))
        if not pairs and not buff_stats and not timed and not dot:
            utility.add(key)                  # crowd control only: offered to the rotation search, not the default

    def hook(sim, t, info):
        if "proc" in info["tags"] or "dot" in info["tags"]:
            return
        for name, chance, dot, icd, cond in dot_procs:
            p = chance * _cond_factor(sim, t, info, cond)
            if p > 0 and sim.proc(name, p, icd, t):
                sim.dot(_key(name), name, dot["tick"][0], dot["tick"][1] / 100.0, dot["every"], dot["lasts"],
                        element=dot["element"])
        for name, chance, (f, c), icd, cond, el in procs:
            p = chance * _cond_factor(sim, t, info, cond)
            if p > 0 and sim.proc(name, p, icd, t):
                m = scale_of(scales, name, sim, t)
                sim.hit(name, f * m, c / 100.0 * m, tags=("proc", "multihits") if name in MULTIHIT_PROCS else ("proc",),
                        element=el)

    order = sorted((k for k, a in A.items() if not a.is_filler and k not in utility),
                   key=lambda k: (A[k].cooldown == 0, -A[k].cooldown))
    filler_key = filler if filler in A else (fillers[0] if fillers else None)
    policy = order + ([filler_key] if filler_key else [])
    notes.append("generic kit: tooltip/spec text parsed automatically; verify class-specific interactions")
    return Kit(actions=A, hooks=[hook], cond_mods=[], static=static, policy=policy, scales=scales,
               filler=filler_key, notes=notes, levels=L)


def passive_stats(cd: ClassData, sid: int, level: int, *, pvp: bool = False) -> list[tuple[str, float]]:
    """The stats a passive gives the caster at all times, (field, value) in the tooltip's order: the first sentence's,
    unless a condition starts it ("when ...", "for {n}"). A passive counts from level 1 (``level`` below that)."""
    v = cd.vals(sid, max(1, level)) or []
    first_sentence = re.sub(r"<[^>]+>", "", cd.skills[sid].get("tip", "")).split(".")[0]
    out = []
    if not CONDITIONAL_PASSIVE.search(first_sentence):
        # boss mode: a Front or Back Attack Damage Boost is its own bucket, as the boss kits take it (0.2.537); PvP
        # keeps it a Damage Boost, the player proxy's position not modeled
        rules = PASSIVE_STATS if pvp else _POSITIONAL_STATS + PASSIVE_STATS
        for pat, field, sc in rules:
            if pvp and field == "amp_pve":
                pat, field = pat.replace("PvE", "PvP"), "amp_pvp"
            if not pvp and field == "amp_all":
                pat = r"(?<!Front Attack )(?<!Back Attack )" + pat
            for m in re.finditer(pat, first_sentence):
                idx = int(m.group(1))
                if idx < len(v) and isinstance(v[idx], (int, float)):
                    out.append((field, v[idx] * sc))
    return out


def _hook_timed_proc(sim, key: str, name: str, proc: dict, element) -> None:
    """A buff's extra hit while it lasts (Flame Blessing, 0.2.538), hooked into this simulation once. The skill's
    action brings it, so a boss kit that takes the skill from the generic reading gets it too; the simulation's hook
    list is copied, never the kit's own changed. A proc's, a burn's or a summon's hit doesn't set it off."""
    flag = f"{key}_timed_proc"
    if sim.kit_state.get(flag):
        return
    sim.kit_state[flag] = True

    def hook(sim, t, info):
        if {"proc", "dot", "pet"} & set(info["tags"]) or not sim.has_buff(key, t):
            return
        if sim.proc(flag, proc["chance"], proc["icd"], t):
            flat, coef = proc["dmg"]
            sim.hit(name, flat, coef / 100.0, element=element, tags=("proc",))
    sim.hooks = list(sim.hooks) + [hook]


def _hook_enhanced_dot(sim, key: str, name: str, dot: dict, enhanced: dict) -> None:
    """A burn's "Enhanced <burn> - Extra damage when hit while afflicted with <burn>" (Griffon Arrow's level 15,
    0.2.545), hooked into this simulation once: while the burn is on the target, a hit of the caster's lands an extra
    hit of ``ENHANCED_DOT_FRAC`` of the burn's tooltip value, at most one every ``ENHANCED_DOT_ICD`` seconds. It is a
    proc: no Multi-Hit, and no other proc or burn sets it off."""
    flag = f"{key}_enhanced_dot"
    if sim.kit_state.get(flag):
        return
    sim.kit_state[flag] = True
    burn, (flat, coef) = f"{key}_dot", dot["total"]
    source = f"{name} (Enhanced {dot['status']})"

    def hook(sim, t, info):
        if {"proc", "dot", "pet"} & set(info["tags"]) or not sim.has_debuff(burn, t):
            return
        if sim.proc(flag, 1.0, enhanced["icd"], t):
            sim.hit(source, flat * enhanced["frac"], coef / 100.0 * enhanced["frac"], element=dot["element"],
                    tags=("proc",))
    sim.hooks = list(sim.hooks) + [hook]


def _summon(sim, key: str, name: str, summon: dict, element, crit: float, tags: tuple = ()) -> None:
    """A summon that attacks every ``summon["every"]`` seconds for ``summon["lasts"]`` (Noble Aura, 0.2.538, and
    Supporting Fire's orb, 0.2.539, which fires at the recorded rate, ``ORB_TRIGGERS_PER_S``), one at a time: a cast
    while it is out renews it. Its attacks are the summon's ("pet"), so the caster's on-hit passives don't take them
    ("proc"); Noble Aura's "+200 Aura Critical Hit" is on each, and ``tags`` too (the orb's "Critical Hit on hit")."""
    state = sim.kit_state.setdefault(f"{key}_summon", {"until": 0.0, "out": False})
    state["until"] = sim.t + summon["lasts"]
    if state["out"]:
        return
    state["out"] = True
    flat, coef = summon["dmg"]
    mods = {"crit": crit} if crit else None

    def attack():
        if sim.t > state["until"] + 1e-9:
            state["out"] = False
            return
        sim.hit(name, flat, coef / 100.0, element=element, tags=("pet", "proc") + tags, mods=mods)
        sim.schedule(sim.t + summon["every"], attack)
    sim.schedule(sim.t + summon["every"], attack)


def scale_of(scales: dict, name: str, sim, t: float) -> float:
    """The factor the buffs up at ``t`` put on passive ``name``'s effect (a kit's ``scales``), 1 without one."""
    factor = 1.0
    for key, k in scales.get(name, ()):
        if sim.has_buff(key, t):
            factor *= k
    return factor


def _proc_cooldown(index, seconds, v) -> float:
    """A proc's cooldown from its tooltip: a value ("Cooldown: {3}") or written out ("Cooldown: 1s"); 1 s otherwise."""
    if index is not None:
        return _ms(v[int(index)]) if int(index) < len(v) else 1.0
    return float(seconds) if seconds is not None else 1.0


def _proc_condition(tip: str, v) -> tuple:
    if re.search(r"on (?:landing )?a Critical Hit", tip):
        return ("crit",)
    if re.search(r"afflicted with Stagger", tip):
        return ("stagger",)
    m = re.search(r"target with \{(\d+)\}% HP or less", tip)
    if m and int(m.group(1)) < len(v):
        return ("hp_below", v[int(m.group(1))])
    m = re.search(r"HP is (?:above|more than) \{(\d+)\}%", tip)
    if m and int(m.group(1)) < len(v):
        return ("hp_above", v[int(m.group(1))])
    if re.search(r"target (?:that is )?taking Damage over Time", tip):
        return ("dot",)                       # since 0.2.540 the reading has the damage over time (half of it before)
    if re.search(r"when using skills that rush|afflicted with Slow or Root", tip):
        return ("partial", 0.5)
    return ()


def _cond_factor(sim, t, info, cond) -> float:
    if not cond:
        return 1.0
    kind = cond[0]
    if kind == "crit":
        from ..model.damage import crit_probability
        if "crit" in info["tags"]:
            return 1.0
        return crit_probability(sim.base, sim.target)
    if kind == "stagger":
        return 1.0 if any(s <= t < e for s, e in sim.target.stagger_windows) else 0.0
    hp = sim.target.hp_pct(t, sim.cfg.duration) * 100
    if kind == "hp_below":
        return 1.0 if hp <= cond[1] else 0.0
    if kind == "hp_above":
        return 1.0 if hp > cond[1] else 0.0
    if kind == "partial":
        return cond[1]
    if kind == "dot":
        return 1.0 if any(d["until"] > t + 1e-9 for d in sim.dots.values()) else 0.0
    return 1.0


def spec_options(cd: ClassData, build: Build) -> dict[int, list[tuple]]:
    from itertools import combinations
    L = build.effective_levels(cd)
    out = {}
    for sid, s in cd.skills.items():
        if s["kind"] != "active" or not s.get("specs"):
            continue
        lvl = L.get(sid, 1)
        avail = [x["id"] for x in s["specs"] if x["unlock"] <= lvl]
        k = min(spec_slots(lvl), len(avail))
        out[sid] = [tuple(c) for c in combinations(avail, k)] if k > 0 else [()]
    return out
