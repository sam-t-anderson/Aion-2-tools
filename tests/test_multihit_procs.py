"""A proc never multi-hits (0.2.544).

The ten fight captures of the diagnostics archive, replayed through the meter, give every damage record's extra hits.
Passives' hits multi-hit on 7 of 12,944 records, Empyrean Lord's Grace aside (427 of 1,624, as the Clerics' pressed
hits); the stigma summons' attacks never (Noble Aura 0 of 602, Supporting Fire's orb 0 of 360), nor Flame Blessing's
extra hits (0 of 90), Enhanced Embers' and Frostbite's (0 of 331) or the theostones' (2 of 1,922). The Spirits' own
skills and basic attacks multi-hit as pressed hits do. Until 0.2.544 the damage model gave every direct hit the
Multi-Hit chance; a hit tagged "proc" now gets none, unless it is tagged "multihits" (``model.stats.MULTIHIT_PROCS``)."""
from dataclasses import replace

import pytest

from aion2calc.model.damage import HitContext, expected_hit
from aion2calc.model.stats import MULTI_HIT_ON_HIT, MULTIHIT_BONUS, MULTIHIT_FULL, MULTIHIT_PROCS
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim


def _derived(cls="gladiator", scenario="boss"):
    scen = SCENARIOS[scenario](f"{cls}_l45_global_median")
    _cd, _b, _kit, stats = prepare(typical_build(cls), scen)
    return stats.derived(), scen.target


@pytest.mark.parametrize("tags, takes_chance", [
    ((), True),                         # a pressed skill's hit
    (("pet",), True),                   # a Spirit's skill or basic attack
    (("proc",), False),                 # a passive's hit, an on-hit extra hit (Enhanced Embers, Flame Blessing)
    (("pet", "proc"), False),           # a stigma summon's attack (Noble Aura, Supporting Fire's orb)
    (("proc", "crit"), False),          # Raging Spell's certain critical hit
    (("proc", "multihits"), True),      # Empyrean Lord's Grace
])
def test_which_hits_take_the_multi_hit_chance(tags, takes_chance):
    d, target = _derived()
    none, half = replace(d, multihit=0.0), replace(d, multihit=0.5)
    ctx = HitContext(flat=1000.0, coef=1.0, element=None, tags=tags)
    ratio = expected_hit(half, {}, target, ctx) / expected_hit(none, {}, target, ctx)
    assert ratio == pytest.approx(1.0 + 0.5 * MULTIHIT_BONUS if takes_chance else 1.0)
    # a buff that lands every Multi-Hit whole (Zikel's Blessing, Bow of Blessing) gives a proc none either
    whole = expected_hit(half, {MULTIHIT_FULL: 1.0}, target, ctx) / expected_hit(none, {}, target, ctx)
    assert whole == pytest.approx(1.0 + 0.5 * MULTI_HIT_ON_HIT if takes_chance else 1.0)


def test_a_certain_multi_hit_stays_on_a_proc():
    """No kit tags a proc with a certain Multi-Hit today; should one, it keeps its four extra hits."""
    d, target = _derived()
    plain = expected_hit(replace(d, multihit=0.0), {}, target, HitContext(flat=1000.0, coef=1.0, tags=("proc",)))
    multi = expected_hit(replace(d, multihit=0.0), {}, target, HitContext(flat=1000.0, coef=1.0, tags=("proc", "multi")))
    assert multi == pytest.approx(plain * (1.0 + MULTI_HIT_ON_HIT))


def _per_hit(cls, multihit, scenario="boss"):
    scen = SCENARIOS[scenario](f"{cls}_l45_global_median")
    _cd, _b, kit, stats = prepare(typical_build(cls), scen)
    d = replace(stats.derived(), multihit=multihit)
    res = Sim(d, kit.actions, kit.policy, scen.target, scen.config, hooks=kit.hooks, cond_mods=kit.cond_mods).run()
    return {k: v / res.hits_by[k] for k, v in res.damage_by.items() if res.hits_by.get(k)}


@pytest.mark.parametrize("cls, procs, multi_hitting", [
    ("gladiator", ("Murderous Burst",), ("Rending Blow",)),
    ("spiritmaster", ("Consecutive Countercurrent",), ("Summon: Fire Spirit", "Fire Spirit (basic)")),
    ("cleric", ("Noble Aura",), ("Empyrean Lord's Grace",)),
    ("ranger", ("Supporting Fire",), ()),
])
def test_the_typical_builds_procs_dont_multi_hit(cls, procs, multi_hitting):
    """In each typical build's boss fight, a proc's hit is as large with a 50 % Multi-Hit chance as with none, where
    the pressed skills', the Spirits' and Empyrean Lord's Grace's grow."""
    none, half = _per_hit(cls, 0.0), _per_hit(cls, 0.5)
    for name in procs:
        assert name in none, name
        assert half[name] == pytest.approx(none[name]), name
    for name in multi_hitting:
        assert name in none, name
        assert half[name] > 1.03 * none[name], name


def test_empyrean_lords_grace_multi_hits_in_pvp_too():
    """The PvP mode reads it from its tooltip (kit.generic), and tags it as the boss kit does."""
    assert "Empyrean Lord's Grace" in MULTIHIT_PROCS
    none, half = _per_hit("cleric", 0.0, "pvp"), _per_hit("cleric", 0.5, "pvp")
    assert "Empyrean Lord's Grace" in none
    assert half["Empyrean Lord's Grace"] > 1.03 * none["Empyrean Lord's Grace"]
