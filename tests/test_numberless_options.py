"""The damage the tooltips give no number or interval for (0.2.545).

* *Wave Armor* (Gladiator): "Deals {0}-{1} Damage over Time to up to 4 enemies within 3m of the caster for {2}", with
  no interval. It ticks once a second, as every burn the tooltips time does (``kit.generic.DOT_DEFAULT_EVERY``); the
  reading took its value for one hit on the cast before.
* *Griffon Arrow*'s level 15 (Ranger): "Enhanced Crimson Flames - Extra damage when hit while afflicted with Crimson
  Flames". As one recorded Ranger with it shows: while the burn lasts, the caster's hits each land an extra hit of
  0.68 of the burn's tooltip value, at most one every 0.64 s, never a Multi-Hit.
* *Deadshot*'s level 16 (Ranger): "Extra damage on landing [Deadshot]", +30 % as the kits take every option that
  gives no number (Burst Arrow's, Ruinous Blow's)."""
import re
from dataclasses import replace

import pytest

from aion2calc.kit import generic
from aion2calc.kit.base import ClassData
from aion2calc.model.damage import HitContext, expected_hit
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim

ENHANCED = "Griffon Arrow (Enhanced Crimson Flames)"


def _tip(cd, sid):
    return re.sub(r"<[^>]+>", "", cd.skills[sid].get("tip") or "")


def _sim(cls, stigmas, mode, build=None):
    cd = ClassData(cls)
    b = build or typical_build(cls)
    b.stigmas = {**b.stigmas, **{cd.by_name[n]["id"]: lv for n, lv in stigmas.items()}}
    scenario = SCENARIOS[mode](f"{cls}_l45_global_median")
    _cd, _b, kit, stats = prepare(b, scenario)
    sim = Sim(stats.derived(), kit.actions, kit.policy, scenario.target, scenario.config, hooks=kit.hooks,
              cond_mods=kit.cond_mods)
    return cd, kit, sim


@pytest.mark.parametrize("level, lasts", [(1, 10.0), (20, 20.0)])
def test_wave_armors_burn_ticks_once_a_second(level, lasts):
    cd = ClassData("gladiator")
    sid = cd.by_name["Wave Armor"]["id"]
    v = cd.vals(sid, level)
    dot = generic.dot_of(_tip(cd, sid), v)
    assert dot["every"] == generic.DOT_DEFAULT_EVERY == 1.0 and dot["lasts"] == lasts
    assert dot["total"] == [float(v[0][0]), float(v[0][1])]
    assert dot["tick"] == pytest.approx([v[0][0] / lasts, v[0][1] / lasts])   # the total over its ticks


@pytest.mark.parametrize("mode", ["pvp", "boss"])
@pytest.mark.parametrize("level", [1, 20])
def test_wave_armor_burns_and_has_no_hit_of_its_own(mode, level):
    """The PvP mode reads it from its tooltip, and so does the Gladiator's boss kit, which doesn't model it by hand.
    At level 1, with no options, it stays a damage skill (a burn of its own), not a utility one."""
    _cd, kit, sim = _sim("gladiator", {"Wave Armor": level}, mode)
    act = kit.actions["wave_armor"]
    act.on_cast(sim, act)
    assert "wave_armor_dot" in sim.dots and sim.dots["wave_armor_dot"]["interval"] == 1.0
    assert sim.damage_by.get("Wave Armor", 0.0) == 0.0             # nothing lands on the cast
    res = Sim(sim.base, kit.actions, ["wave_armor"], sim.target, sim.cfg, hooks=kit.hooks,
              cond_mods=kit.cond_mods).run()
    assert res.damage_by.get("Wave Armor (DoT)", 0.0) > 0


def _griffon(level, mode="pvp"):
    _cd, kit, sim = _sim("ranger", {"Griffon Arrow": level}, mode)
    act = kit.actions["griffon_arrow"]
    act.on_cast(sim, act)
    return kit, sim


def test_enhanced_crimson_flames_lands_on_hits_while_the_burn_lasts():
    kit, sim = _griffon(15)
    strike = lambda t: (setattr(sim, "t", t), sim.hit("Strike", 100.0, 0.1))      # noqa: E731 - a direct hit at t
    assert ENHANCED not in sim.hits_by                    # the arrow's own hit lands before its burn: none
    strike(0.3)
    assert sim.hits_by.get(ENHANCED, 0) == 1
    strike(0.5)                                           # 0.2 s after the last: none
    assert sim.hits_by.get(ENHANCED, 0) == 1
    strike(1.0)
    assert sim.hits_by.get(ENHANCED, 0) == 2
    sim.t = 2.0
    sim.hit("Proc", 100.0, 0.1, tags=("proc",))           # a proc's or a burn's hit doesn't set it off
    assert sim.hits_by.get(ENHANCED, 0) == 2
    strike(30.0)                                          # the burn is out (20 s at level 15, its level-10 option's +10 s)
    assert sim.hits_by.get(ENHANCED, 0) == 2


def test_enhanced_crimson_flames_size_and_level():
    """0.68 of the burn's tooltip value a hit, as a proc (no Multi-Hit); none below level 15."""
    kit, sim = _griffon(15)
    cd = ClassData("ranger")
    sid = cd.by_name["Griffon Arrow"]["id"]
    total = generic.dot_of(_tip(cd, sid), cd.vals(sid, 15))["total"]
    sim.hits_by.clear()
    sim.damage_by.clear()
    sim.t = 1.0
    mods = sim.stat_mods(1.0)
    sim.hit("Strike", 100.0, 0.1)
    expected = expected_hit(sim.base, mods, sim.target, HitContext(
        flat=total[0] * generic.ENHANCED_DOT_FRAC, coef=total[1] / 100.0 * generic.ENHANCED_DOT_FRAC,
        element="fire", tags=("proc",)))
    assert sim.damage_by[ENHANCED] == pytest.approx(expected)
    # no Multi-Hit on it: the same with a 50 % Multi-Hit chance
    multi = expected_hit(replace(sim.base, multihit=0.5), mods, sim.target, HitContext(
        flat=total[0] * generic.ENHANCED_DOT_FRAC, coef=total[1] / 100.0 * generic.ENHANCED_DOT_FRAC,
        element="fire", tags=("proc",)))
    assert multi == pytest.approx(expected)
    _kit14, sim14 = _griffon(14)
    sim14.t = 1.0
    sim14.hit("Strike", 100.0, 0.1)
    assert ENHANCED not in sim14.damage_by


def test_enhanced_crimson_flames_in_a_boss_fight():
    """The Ranger's boss kit reads Griffon Arrow from its tooltip and presses it: at level 15 its extra hits come on
    the Ranger's hits while it burns, a few a second at most."""
    res = {lv: _sim("ranger", {"Griffon Arrow": lv}, "boss")[2].run() for lv in (14, 15)}
    assert ENHANCED not in res[14].damage_by
    n, casts = res[15].hits_by[ENHANCED], res[15].casts["griffon_arrow"]
    assert 0 < n <= casts * (20.0 / generic.ENHANCED_DOT_ICD + 1)    # a 20 s burn a cast at level 15
    assert res[15].total > res[14].total


def _deadshot_build(option):
    cd = ClassData("ranger")
    sid = cd.by_name["Deadshot"]["id"]
    b = typical_build("ranger")
    b.sp = {**b.sp, sid: 10}
    b.bonus = {**b.bonus, sid: 6}                          # level 16: its fifth option opens
    b.specs = {**b.specs, sid: (sid + 50,) if option else ()}
    return b


@pytest.mark.parametrize("mode", ["boss", "pvp"])
def test_deadshots_level_16_extra_damage(mode):
    hits = {}
    for option in (False, True):
        _cd, kit, sim = _sim("ranger", {}, mode, build=_deadshot_build(option))
        act = kit.actions["deadshot"]
        sim.t = 0.0
        act.on_cast(sim, act)
        hits[option] = sim.damage_by["Deadshot"]
    assert hits[True] == pytest.approx(hits[False] * (1.0 + generic.EXTRA_FRAC))
