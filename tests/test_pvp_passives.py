"""The PvP kit's class passives (0.2.535): what the generic tooltip reader can't follow, modeled as the boss fights'
hand-written kits do: Prayer of Amplification's options (Cleric), Murderous Burst (Gladiator), Exploit Weakness's
+Attack and clones (Assassin) and Fire Mark (Sorcerer). And a "Critical Damage Boost" passive no longer counts as a
Damage Boost too."""
from dataclasses import replace

import pytest

from aion2calc.kit import generic
from aion2calc.kit.base import ClassData
from aion2calc.kit.common import ms
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim


def _skill(cd, name):
    return next(sid for sid, s in cd.skills.items() if s["name"] == name)


def _pvp(cls, build=None, duration=None):
    """The class's PvP kit and a simulator for it (its typical build unless ``build``, median gear); every hit the
    simulator deals is kept in ``hits`` as (name, flat, coef, mult)."""
    scenario = SCENARIOS["pvp"](f"{cls}_l45_global_median")
    if duration:
        scenario = replace(scenario, config=replace(scenario.config, duration=duration))
    _cd, _b, kit, stats = prepare(build or typical_build(cls), scenario)
    sim = Sim(stats.derived(), kit.actions, kit.policy, scenario.target, scenario.config, hooks=kit.hooks,
              cond_mods=kit.cond_mods)
    return kit, sim


def _capture(sim):
    hits = []
    sim.hit = lambda name, flat, coef, **kw: hits.append((name, flat, coef, kw.get("mult", 1.0)))
    return hits


def _attack(kit, sim, t, tags=(), element=None):
    for hook in kit.hooks:
        hook(sim, t, {"tags": tags, "source": "Attack", "element": element, "dmg": 1.0})


# ------------------------------------------------------------------------------------------ Prayer of Amplification
def _cleric(prayer_level):
    cd = ClassData("cleric")
    b = typical_build("cleric")
    b.stigmas = {**b.stigmas, _skill(cd, "Prayer of Amplification"): prayer_level}
    return cd, b


def test_prayer_of_amplification_brings_its_options_for_its_duration():
    """Level 20: +20 % Attack for 20 s, and its options for as long: +10 % PvP Damage Boost (level 5, the PvP part of
    "+20% PvE Damage Boost and +10% PvP Damage Boost"), Empyrean Lord's Grace's and Earth's Grace's stats half again
    (10 and 15) and +15 % Attack (20)."""
    cd, b = _cleric(20)
    kit, sim = _pvp("cleric", b)
    a = kit.actions["prayer_of_amplification"]
    a.on_cast(sim, a)
    levels = b.effective_levels(cd)
    grace = dict(generic.passive_stats(cd, _skill(cd, "Empyrean Lord's Grace"),
                                       levels.get(_skill(cd, "Empyrean Lord's Grace"), 1), pvp=True))
    earth = dict(generic.passive_stats(cd, _skill(cd, "Earth's Grace"), levels.get(_skill(cd, "Earth's Grace"), 1),
                                       pvp=True))
    assert set(grace) == {"crit", "double"} and set(earth) == {"crit_dmg", "accuracy"}
    assert sim.buffs["prayer_of_amplification"].stats == {"attack_pct": pytest.approx(0.20)}
    options = sim.buffs["prayer_of_amplification_options"]
    assert options.until == sim.buffs["prayer_of_amplification"].until == pytest.approx(20.0)
    assert options.stats == pytest.approx({"amp": 0.10, "attack_pct": 0.15, "crit": grace["crit"] / 2,
                                           "double": grace["double"] / 2, "crit_dmg": earth["crit_dmg"] / 2,
                                           "accuracy": earth["accuracy"] / 2})


def test_below_level_five_the_prayer_has_no_options():
    _cd, b = _cleric(4)
    kit, sim = _pvp("cleric", b)
    a = kit.actions["prayer_of_amplification"]
    a.on_cast(sim, a)
    assert "prayer_of_amplification" in sim.buffs and "prayer_of_amplification_options" not in sim.buffs


@pytest.mark.parametrize("prayer_level, factor", [(20, 1.5), (9, 1.0)])
def test_empyrean_lords_grace_hits_half_again_while_the_prayer_lasts(prayer_level, factor):
    """From level 10, "x1.5 [Empyrean Lord's Grace] effect for the duration": its hit too."""
    _cd, b = _cleric(prayer_level)
    kit, sim = _pvp("cleric", b)
    hits = _capture(sim)
    _attack(kit, sim, 0.0)                                          # no prayer yet
    sim.buff("prayer_of_amplification", 20.0, {}, t=0.5)
    _attack(kit, sim, 1.0)                                          # during it
    grace = [h for h in hits if h[0] == "Empyrean Lord's Grace"]
    assert len(grace) == 2
    assert grace[1][1] == pytest.approx(grace[0][1] * factor) and grace[1][2] == pytest.approx(grace[0][2] * factor)


# ------------------------------------------------------------------------------------------------- Murderous Burst
def test_murderous_burst_lands_at_five_menace_at_most_every_three_seconds():
    cd = ClassData("gladiator")
    kit, sim = _pvp("gladiator")
    hits = _capture(sim)
    sid = _skill(cd, "Murderous Burst")
    v = cd.vals(sid, max(1, kit.levels.get(sid, 1)))
    for i in range(5):                                              # five attacks, half a second apart
        _attack(kit, sim, i * 0.5)
    burst = [h for h in hits if h[0] == "Murderous Burst"]
    assert len(burst) == 1 and burst[0][1:3] == (pytest.approx(v[1][0]), pytest.approx(v[1][1] / 100))
    assert sim.buffs["murderous_burst"].stats == {"crit_dmg": pytest.approx(v[3] / 100)}
    assert sim.buffs["murderous_burst"].until == pytest.approx(2.0 + ms(v[4]))
    for i in range(5, 10):                                          # five more within 3 s of it: none
        _attack(kit, sim, i * 0.5)
    assert len([h for h in hits if h[0] == "Murderous Burst"]) == 1
    _attack(kit, sim, 5.0)                                          # the next attack 3 s after it: a burst
    assert len([h for h in hits if h[0] == "Murderous Burst"]) == 2
    _attack(kit, sim, 6.0, ("proc",))                               # a proc's own hit builds no Menace
    assert sim.kit_state["murderous_burst"]["menace"] == 0


# ------------------------------------------------------------------------------------------------ Exploit Weakness
def test_exploit_weakness_gives_attack_and_clones_on_a_critical_hit():
    """25 % chance of +15 % Attack for 10 s and 7 % of clones at level 20, each once a second; a clone proc hits as
    often as the recorded ones did (1.55 hits)."""
    cd = ClassData("assassin")
    b = typical_build("assassin")
    sid = _skill(cd, "Exploit Weakness")
    kit, sim = _pvp("assassin", b)
    hits = _capture(sim)
    v = cd.vals(sid, max(1, kit.levels.get(sid, 1)))
    for i in range(4):                                              # four Critical Hits a second apart: +Attack once
        _attack(kit, sim, float(i), ("crit",))
    assert sim.buffs["exploit_weakness"].stats == {"attack_pct": pytest.approx(v[2] / 100)}
    assert sim.buffs["exploit_weakness"].until == pytest.approx(3.0 + ms(v[3]))
    clones = round(1 / (v[4] / 100) + 0.5)                          # Critical Hits until the chance adds up to one
    for i in range(4, clones):
        _attack(kit, sim, float(i), ("crit",))
    clone = [h for h in hits if h[0] == "Exploit Weakness"]
    assert len(clone) == 1
    assert clone[0][1:3] == (pytest.approx(v[5][0] * 1.55), pytest.approx(v[5][1] / 100 * 1.55))


# ------------------------------------------------------------------------------------------------------- Fire Mark
def test_fire_mark_marks_the_target_and_blaze_can_be_pressed_then():
    cd = ClassData("sorcerer")
    kit, sim = _pvp("sorcerer")
    hits = _capture(sim)
    sid = _skill(cd, "Fire Mark")
    v = cd.vals(sid, max(1, kit.levels.get(sid, 1)))
    assert "fire_mark" in kit.actions["blaze"].requires
    _attack(kit, sim, 0.0, element="water")                         # not a Fire attack: no mark
    assert not sim.has_debuff("fire_mark", 0.0)
    _attack(kit, sim, 1.0, element="fire")                          # marks it for 5 s
    assert sim.debuffs["fire_mark"].until == pytest.approx(1.0 + ms(v[0]))
    for i in range(2, 2 + round(100 / v[1])):                       # 20 %: the fifth Fire hit on the mark
        _attack(kit, sim, float(i), element="fire")
    mark = [h for h in hits if h[0] == "Fire Mark"]
    assert len(mark) == 1 and mark[0][1:3] == (pytest.approx(v[2][0]), pytest.approx(v[2][1] / 100))


def test_the_sorcerer_presses_blaze_in_pvp_now():
    """Blaze needs a target afflicted with Fire Mark, which the PvP mode never applied before 0.2.535."""
    _kit, sim = _pvp("sorcerer", duration=60.0)
    res = sim.run()
    assert res.casts.get("blaze", 0) > 0 and res.damage_by.get("Fire Mark", 0) > 0


# -------------------------------------------------------------------------------- Critical Damage Boost, read once
@pytest.mark.parametrize("cls, passive", [("assassin", "Assault Stance"), ("ranger", "Hunter's Resolve"),
                                          ("cleric", "Earth's Grace"), ("chanter", "Wind's Promise")])
def test_a_critical_damage_boost_is_not_a_damage_boost_too(cls, passive):
    cd = ClassData(cls)
    stats = dict(generic.passive_stats(cd, _skill(cd, passive), 20, pvp=True))
    assert "crit_dmg" in stats and "amp_all" not in stats
