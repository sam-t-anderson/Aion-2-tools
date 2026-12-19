"""Experimental player-target kit using mode-specific generic skill data.

The generic kit reads each class's skills from their tooltips (``kit.generic``). A few passives and one stigma's
options do what a tooltip reader can't follow; the boss fights' hand-written kits model them, and since 0.2.535 this
kit does too, the same way:

* the Cleric's Prayer of Amplification options, for the prayer's duration: +10 % PvP Damage Boost from level 5,
  Empyrean Lord's Grace's effect half again from 10 (its Critical Hit and Double Chance, and its hit through the
  generic kit's ``proc_scale``), Earth's Grace's half again from 15, +15 % Attack from 20 (``kit.cleric``);
* the Gladiator's Murderous Burst: a Menace stack an attack, and at five its hit and its Critical Damage Boost, at most
  once every 3 s as the recorded Gladiators' were (``kit.gladiator``);
* the Assassin's Exploit Weakness on a Critical Hit: its chance of +Attack, and its clones' hits (``kit.assassin``;
  the Insignias the clones grant aren't modeled in PvP, nor is Insignia Explosion's count);
* the Sorcerer's Fire Mark: a Fire attack marks the target, and Fire damage on a marked target can deal extra Fire
  damage (``kit.sorcerer``). Blaze, which needs a marked target, can be pressed in PvP since.
"""
from __future__ import annotations

import re
from dataclasses import replace

from .common import ms
from .game_patches import pvp_damage
from .generic import _cond_factor, _key, build_kit as generic_build_kit, passive_stats
from .generic import spec_options as generic_spec_options


def spec_options(cd, build):
    return generic_spec_options(cd, build)


def build_kit(build, cd, filler=None):
    prayer = _prayer_of_amplification(build, cd) if build.cls == "cleric" else None
    scale = None
    if prayer and "Empyrean Lord's Grace" in prayer["factors"]:
        k, key = prayer["factors"]["Empyrean Lord's Grace"], prayer["key"]
        scale = {"Empyrean Lord's Grace": lambda sim, t, k=k, key=key: k if sim.has_buff(key, t) else 1.0}
    kit = generic_build_kit(build, cd, filler=filler, pvp=True, proc_scale=scale)
    if build.cls == "assassin":
        # Defiance's level-8 chain, Storm Slice: Defiance breaks the crowd control players land (kit.assassin)
        from .assassin import storm_slice
        action = storm_slice(build, cd)
        if action is not None:
            kit.actions[action.key] = action
            kit.policy = [action.key] + [e for e in kit.policy if e != action.key]
        _exploit_weakness(build, cd, kit)
    elif build.cls == "cleric" and prayer and prayer["key"] in kit.actions:
        a = kit.actions[prayer["key"]]

        def on_cast(sim, act, cast=a.on_cast, stats=prayer["stats"], seconds=prayer["seconds"]):
            cast(sim, act)
            if stats:
                sim.buff(f"{act.key}_options", seconds, dict(stats))
        kit.actions[a.key] = replace(a, on_cast=on_cast)
    elif build.cls == "gladiator":
        _murderous_burst(build, cd, kit)
    elif build.cls == "sorcerer":
        _fire_mark(build, cd, kit)
    return kit


def _skill(cd, name):
    """The class's skill named ``name``; None when it has none."""
    return next((sid for sid, s in cd.skills.items() if s["name"] == name), None)


def _passive(cd, kit, name):
    """A passive's id and its values at the kit's level (from level 1, as the generic kit reads passives)."""
    sid = _skill(cd, name)
    return (sid, cd.vals(sid, max(1, kit.levels.get(sid, 1))) or []) if sid is not None else (None, [])


def _prayer_of_amplification(build, cd):
    """Prayer of Amplification's options at its equipped level, read from their text as the Cleric's boss kit takes
    them: the action key the generic kit gives it, its duration, the stats its options add for that duration (the PvP
    part of "+20% PvE Damage Boost and +10% PvP Damage Boost", "+15% additional Attack", and half again of each
    "x1.5 [Grace] effect for the duration" Grace's stats), and each Grace's factor. None when it isn't equipped."""
    sid = _skill(cd, "Prayer of Amplification")
    if sid is None or sid not in build.stigmas:
        return None
    level, skill = build.stigmas[sid], cd.skills[sid]
    v = cd.vals(sid, level) or []
    md = re.search(r"for \{(\d+)\}", re.sub(r"<[^>]+>", "", skill.get("tip", "")))
    seconds = ms(v[int(md.group(1))]) if md and int(md.group(1)) < len(v) else 10.0
    levels = build.effective_levels(cd)
    stats, factors = {}, {}
    for option in skill.get("specs", []):
        if option["unlock"] > level:
            continue
        text = option["text"]
        if m := re.search(r"\+(\d+)% PvP Damage Boost", text):
            stats["amp"] = stats.get("amp", 0.0) + float(m.group(1)) / 100
        elif m := re.search(r"\+(\d+)% additional Attack", text):
            stats["attack_pct"] = stats.get("attack_pct", 0.0) + float(m.group(1)) / 100
        elif m := re.search(r"x([\d.]+) \[(.+?)\] effect for the duration", text):
            factor, grace = float(m.group(1)), _skill(cd, m.group(2))
            factors[m.group(2)] = factor
            if grace is not None:
                for field, value in passive_stats(cd, grace, levels.get(grace, 1), pvp=True):
                    stats[field] = stats.get(field, 0.0) + (factor - 1) * value
    return {"key": _key(skill["name"]), "seconds": seconds, "stats": stats, "factors": factors}


def _murderous_burst(build, cd, kit):
    """Murderous Burst: "Grants a stack of Menace ... when landing an attack. Removes Menace at 5 stacks and deals
    {1}-{2} damage to up to 4 enemies ... and increases the caster's Critical Damage Boost by {3}% for {4}"."""
    from .gladiator import ASSUME
    sid, v = _passive(cd, kit, "Murderous Burst")
    if sid is None or len(v) < 5 or not isinstance(v[1], list):
        return
    k = pvp_damage(cd, sid)
    flat, coef = float(v[1][0]) * k, float(v[1][1]) / 100.0 * k
    crit_dmg, seconds = float(v[3]) / 100.0, ms(v[4])

    def hook(sim, t, info):
        if "proc" in info["tags"] or "dot" in info["tags"]:
            return
        state = sim.kit_state.setdefault("murderous_burst", {"menace": 0, "last": -1e9})
        state["menace"] += 1
        if state["menace"] >= ASSUME["murderous_stacks"] and t - state["last"] >= ASSUME["murderous_icd"]:
            state["menace"], state["last"] = 0, t
            n = min(4, sim.target.aoe_targets) if sim.target.aoe_targets > 1 else 1      # "up to 4 enemies"
            sim.hit("Murderous Burst", flat, coef, mult=n, element=cd.damage_element(sid), tags=("proc",))
            sim.buff("murderous_burst", seconds, {"crit_dmg": crit_dmg}, t=t)
    kit.hooks.append(hook)


def _exploit_weakness(build, cd, kit):
    """Exploit Weakness: "Has a {1}% chance to increase Attack by {2}% for {3} and a {4}% chance to summon up to 5
    clones on landing a Critical Hit. Each clone deals {5}-{6} damage ... Clone Cooldown: {8} Attack Increase Cooldown:
    {9}". Its Critical Hit is the generic kit's; a clone proc hits as often as the recorded ones did."""
    from .assassin import ASSUME
    sid, v = _passive(cd, kit, "Exploit Weakness")
    if sid is None or len(v) < 10 or not isinstance(v[5], list):
        return
    k = pvp_damage(cd, sid)
    attack_chance, attack, attack_for, attack_cd = float(v[1]) / 100, float(v[2]) / 100, ms(v[3]), ms(v[9])
    clone_chance, clone_cd, hits = float(v[4]) / 100, ms(v[8]), ASSUME["exploit_clone_hits"]
    flat, coef = float(v[5][0]) * k * hits, float(v[5][1]) / 100.0 * k * hits

    def hook(sim, t, info):
        if "proc" in info["tags"] or "dot" in info["tags"]:
            return
        crit = _cond_factor(sim, t, info, ("crit",))
        if sim.proc("exploit_attack", attack_chance * crit, attack_cd, t):
            sim.buff("exploit_weakness", attack_for, {"attack_pct": attack}, t=t)
        if sim.proc("exploit_clones", clone_chance * crit, clone_cd, t):
            sim.hit("Exploit Weakness", flat, coef, n=2, element=cd.damage_element(sid), tags=("proc",))
    kit.hooks.append(hook)


def _fire_mark(build, cd, kit):
    """Fire Mark: "Inflicts Fire Mark for {0} on landing a Fire attack. Fire Mark: Has a {1}% chance to take {2}-{3}
    extra Fire damage when taking Fire damage while afflicted with Fire Mark. Cooldown: {4}". The mark is the
    "fire_mark" debuff the generic kit's Blaze needs ("a target afflicted with Fire Mark")."""
    sid, v = _passive(cd, kit, "Fire Mark")
    if sid is None or len(v) < 5 or not isinstance(v[2], list):
        return
    k = pvp_damage(cd, sid)
    lasts, chance, cooldown = ms(v[0]), float(v[1]) / 100, ms(v[4])
    flat, coef = float(v[2][0]) * k, float(v[2][1]) / 100.0 * k

    def hook(sim, t, info):
        if "proc" in info["tags"] or info.get("element") != "fire":
            return
        if sim.has_debuff("fire_mark", t) and sim.proc("fire_mark", chance, cooldown, t):
            sim.hit("Fire Mark", flat, coef, element="fire", tags=("proc",))
        if "dot" not in info["tags"]:                      # a Fire attack marks the target; a burn's tick doesn't
            sim.debuff("fire_mark", lasts, t=t)
    kit.hooks.append(hook)
