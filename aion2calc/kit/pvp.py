"""Experimental player-target kit using mode-specific generic skill data.

The generic kit reads each class's skills and their options from their tooltips (``kit.generic``); a buff's options
count while it lasts, Prayer of Amplification's included (0.2.535 here, the generic reading since 0.2.536). A few
passives do what a tooltip reader can't follow; the boss fights' hand-written kits model them, and since 0.2.535 this
kit does too, the same way, raised while a buff's "x1.5 [passive] effect" lasts (``Kit.scales``, 0.2.536):

* the Gladiator's Murderous Burst: a Menace stack an attack, and at five its hit and its Critical Damage Boost, at most
  once every 3 s as the recorded Gladiators' were (``kit.gladiator``);
* the Assassin's Exploit Weakness on a Critical Hit: its chance of +Attack, and its clones' hits (``kit.assassin``;
  the Insignias the clones grant aren't modeled in PvP, nor is Insignia Explosion's count);
* the Sorcerer's Fire Mark: a Fire attack marks the target, and Fire damage on a marked target can deal extra Fire
  damage (``kit.sorcerer``). Blaze, which needs a marked target, can be pressed in PvP since.
"""
from __future__ import annotations

from .common import ms
from .game_patches import pvp_damage
from .generic import _cond_factor, build_kit as generic_build_kit, scale_of, spec_options as generic_spec_options


def spec_options(cd, build):
    return generic_spec_options(cd, build)


def build_kit(build, cd, filler=None):
    kit = generic_build_kit(build, cd, filler=filler, pvp=True)
    if build.cls == "assassin":
        # Defiance's level-8 chain, Storm Slice: Defiance breaks the crowd control players land (kit.assassin)
        from .assassin import storm_slice
        action = storm_slice(build, cd)
        if action is not None:
            kit.actions[action.key] = action
            kit.policy = [action.key] + [e for e in kit.policy if e != action.key]
        _exploit_weakness(build, cd, kit)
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
            k = scale_of(kit.scales, "Murderous Burst", sim, t)                 # Wave Armor's level-15 option
            sim.hit("Murderous Burst", flat * k, coef * k, mult=n, element=cd.damage_element(sid), tags=("proc",))
            sim.buff("murderous_burst", seconds, {"crit_dmg": crit_dmg * k}, t=t)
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
        k = scale_of(kit.scales, "Exploit Weakness", sim, t)                    # Illusive Clone's level-15 option
        if sim.proc("exploit_attack", attack_chance * crit, attack_cd, t):
            sim.buff("exploit_weakness", attack_for, {"attack_pct": attack * k}, t=t)
        if sim.proc("exploit_clones", clone_chance * crit, clone_cd, t):
            sim.hit("Exploit Weakness", flat * k, coef * k, n=2, element=cd.damage_element(sid), tags=("proc",))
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
