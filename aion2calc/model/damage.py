"""Expected damage of a single hit.

Formula (community-verified pieces, see docs/methodology.md)::

    Attack      = (Attack bonuses + weapon roll) x (1 + Attack increase%)
    base        = Attack x coefficient + skill flat + PvE/Boss Attack + Pen/10 - Defense/10
    boost       = 1 + (Damage Boost + PvE Boost + Boss Boost + buffs) - target Damage Tolerance
                  (less Damage Tolerance reductions on the target, never below 0)
    element     = 1 + the hit's element's Boost + All Element Damage Boost   (multiplicative; elemental hits only)
    vulnerable  = 1 + "damage taken from caster" debuffs (multiplicative)
    weapon      = 1 + 0.66 x max(Weapon Damage Boost - target tolerance, 0)
    crit        = 1 + P(crit) x (0.5 + Crit Damage Boost)   [+ Critical Attack flat on crit]
    double      = Double (Smite) doubles damage; Perfect uses max weapon roll; they are exclusive
    multi-hit   = 1 + P(multi) x 0.11; a certain Multi-Hit ("multi" tag) x 1.20, as is every Multi-Hit
                  while a buff lands them whole ("multihit_full"); none on a proc ("proc" tag: passives,
                  on-hit extra hits, a stigma summon's attacks) but the ones tagged "multihits"

A direct hit lands from the front, from behind or from the side, in the target's shares (each
class's recorded mix on bosses). Front / Back Attack add flat damage, Front / Back Attack Damage
Boost is its own multiplier and Front / Back Attack Critical Hit adds Critical Hit, each on hits
from its side only; a hit from behind is never parried. The expected hit is the share-weighted sum.

Damage-over-time ticks ignore defense and position and never crit / double / perfect / multi-hit.
A proc's hit never multi-hits (0.2.544, model.stats.MULTIHIT_PROCS), a summon's own attacks (the Spirits') do.
"""
from __future__ import annotations

from dataclasses import dataclass

from .stats import (CRIT_BASE, MULTI_HIT_ON_HIT, MULTIHIT_BONUS, MULTIHIT_FULL, PEN_FLAT, WEAPON_AMP_EFF,
                    Derived, crit_chance)


@dataclass
class HitContext:
    flat: float
    coef: float
    element: str | None = None
    tags: tuple = ()
    mult: float = 1.0


def block_chance(block: float, accuracy: float) -> float:
    """The chance a direct hit from the front or side is blocked, a shield block or a parry, as one roll:
    PARRY_PER_ACCURACY a point of the target's Block above the attacker's Accuracy, at most PARRY_CAP (0.2.387,
    docs/methodology.md "Block against Accuracy"). The game records the two apart (a hit's modifier bits 0x01 and
    0x02, counted apart since 0.2.407); a shield user's second roll is not modelled."""
    from ..sim.engine import PARRY_CAP, PARRY_PER_ACCURACY
    return max(0.0, min(PARRY_CAP, PARRY_PER_ACCURACY * (float(block) - float(accuracy))))


def parry_chance(d: Derived, target) -> float:
    """The chance a direct hit from the front or side is parried: with the target's own Block (a player's, or one
    given to a boss), its chance against the attacker's Accuracy (:func:`block_chance`); on a boss the class's
    recorded chance less PARRY_PER_ACCURACY for each point of Accuracy above its typical build's; else the target's
    fixed chance."""
    if getattr(target, "block", 0.0) > 0:
        return max(target.parry, block_chance(target.block, d.accuracy))
    if getattr(target, "class_parry", False) and d.parry_rate > 0:
        from ..sim.engine import PARRY_CAP, PARRY_PER_ACCURACY
        return max(0.0, min(PARRY_CAP, d.parry_rate - PARRY_PER_ACCURACY * (d.accuracy - d.parry_accuracy)))
    return target.parry


def _positions(d: Derived, target) -> tuple[float, float]:
    """(front, back) shares of direct hits: the class's recorded mix when the target asks for it."""
    if getattr(target, "class_positions", False) and d.positions:
        return d.positions
    return target.hit_positions()


def crit_probability(d: Derived, target, extra: float = 0.0) -> float:
    """Chance a direct hit crits, over the hit positions (Front / Back Attack Critical Hit apply
    to hits from their side)."""
    front, back = _positions(d, target)
    midpoint = 1024.52 if getattr(target, "is_player", False) else None
    stat = d.crit_stat + extra
    p = crit_chance(stat, target.crit_resist, midpoint=midpoint)
    side = 1.0 - front - back
    total = side * p
    for share, bonus in ((front, d.front_crit), (back, d.back_crit)):
        if share > 0.0:
            total += share * (crit_chance(stat + bonus, target.crit_resist, midpoint=midpoint) if bonus else p)
    return total


def expected_hit(d: Derived, mods: dict, target, ctx: HitContext) -> float:
    g = mods.get
    atk_pct = d.atk_pct + g("attack_pct", 0.0)
    atk_flat = d.atk_flat + g("attack", 0.0)
    w_avg = 0.5 * (d.weapon_min + d.weapon_max)
    a_avg = (atk_flat + w_avg) * (1 + atk_pct)
    a_max = (atk_flat + d.weapon_max) * (1 + atk_pct)

    dot = "dot" in ctx.tags
    add = d.flat_add + g("flat_add", 0.0)
    base_avg = a_avg * ctx.coef + ctx.flat + add
    base_max = a_max * ctx.coef + ctx.flat + add

    el = ctx.element
    boost_add = d.amp + g("amp", 0.0)
    if el:
        boost_add += g(f"amp_{el}", 0.0)           # one element's Damage Boost (Pyroclasm's "+5% Fire Damage Boost")
    tolerance = max(0.0, target.tolerance - g("tol_red", 0.0))
    boost = max(0.1, 1.0 + boost_add - tolerance)
    # An elemental hit (Fire, Water, Wind or Earth) takes its own element's Boost (Element Enhancement's Fire and
    # Water Boost, Winter's Fragment's Water Element Boost) and, since Season 2, the All Element Damage Boost the
    # Ranger's, the Spiritmaster's and the Cleric's buffs give, in the one element multiplier; a hit of no element
    # takes neither (0.2.524).
    elem = 1.0
    if el:
        elem += getattr(d, f"{el}_amp", 0.0) + g(f"{el}_amp", 0.0) + getattr(d, "elem_amp", 0.0) + g("elem_amp", 0.0)
    taken = getattr(target, "damage_taken", 1.0)      # PvP damage lands for about half since 23 December 2026 (0.2.563)
    vuln = 1.0 + g("vuln", 0.0)
    if el:
        vuln += g(f"vuln_{el}", 0.0)
    if "pet" in ctx.tags:
        vuln += g("vuln_pet", 0.0)          # "damage taken from the Spirit" (Jointstrike: Corrode's Corrode, 0.2.543)
    if dot:
        return base_avg * boost * elem * vuln * ctx.mult * taken

    # penetration is already credited through flat_add (+Pen/10)
    cut = target.defense * PEN_FLAT if target.defense > 0 else 0.0
    weapon = 1.0 + WEAPON_AMP_EFF * max(d.weapon_amp + g("weapon_amp", 0.0) - target.weapon_tol, 0.0)
    guaranteed = "crit" in ctx.tags
    crit_stat = d.crit_stat + g("crit", 0.0)
    midpoint = 1024.52 if getattr(target, "is_player", False) else None
    crit_mult = CRIT_BASE + d.crit_dmg + g("crit_dmg", 0.0) - target.crit_dmg_tol
    crit_flat = d.crit_atk * (1.0 + crit_mult)
    p_d = min(1.0, max(0.0, d.double + g("double", 0.0) - target.double_resist))
    p_p = min(1.0, max(0.0, d.perfect + g("perfect", 0.0)))
    # a certain Multi-Hit lands four extra hits (+20 %); one from the Multi-Hit chance one to four (+11 % on
    # average), four while a buff makes them whole. A proc never multi-hits in the recordings, Empyrean Lord's
    # Grace aside ("multihits"; 0.2.544)
    if "multi" in ctx.tags:
        p_m = 1.0
    elif "proc" in ctx.tags and "multihits" not in ctx.tags:
        p_m = 0.0
    else:
        p_m = min(1.0, d.multihit + g("multihit", 0.0))
    m_bonus = MULTI_HIT_ON_HIT if "multi" in ctx.tags or g(MULTIHIT_FULL, 0.0) > 0.0 else MULTIHIT_BONUS
    w_avg_roll = (1 - p_d) * (1 - p_p) + 2.0 * p_d     # Double doubles the average roll
    w_max_roll = (1 - p_d) * p_p                        # Perfect uses the maximum roll
    parry = 0.0
    chance = parry_chance(d, target)
    if chance > 0 and not guaranteed and "noparry" not in ctx.tags:
        parry = 0.5 * chance

    # Front / Back Attack Damage Boost is its own multiplicative bucket (it does not share the
    # Damage Boost bucket). Each position's hit is (roll x crit + Critical Attack) x its bucket.
    front, back = _positions(d, target)
    p_plain = None
    total = 0.0
    for share, flat, amp, crit_add, parried in (
            (front, d.front_atk, d.front_amp + g("front_amp", 0.0), d.front_crit, True),
            (back, d.back_atk, d.back_amp + g("back_amp", 0.0), d.back_crit, False),
            (1.0 - front - back, 0.0, 0.0, 0.0, True)):
        if share <= 0.0:
            continue
        lo, hi = base_avg + flat, base_max + flat
        if cut:
            lo, hi = max(1.0, lo - cut), max(1.0, hi - cut)
        if guaranteed:
            p_c = 1.0
        elif crit_add:
            p_c = crit_chance(crit_stat + crit_add, target.crit_resist, midpoint=midpoint)
        else:
            if p_plain is None:
                p_plain = crit_chance(crit_stat, target.crit_resist, midpoint=midpoint)
            p_c = p_plain
        hit = ((w_avg_roll * lo + w_max_roll * hi) * (1 + p_c * crit_mult) + p_c * crit_flat) * (1.0 + amp)
        if parried and parry:
            hit *= 1.0 - parry
        total += share * hit
    return total * boost * elem * vuln * weapon * (1 + p_m * m_bonus) * ctx.mult * taken
