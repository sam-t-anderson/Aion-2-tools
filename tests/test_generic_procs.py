"""The generic kit's passive damage procs (0.2.534). The PvP mode, every class's generic player-target kit, reads a
passive's hit from its tooltip. Until 0.2.534 it read two wordings only ("Has a {0}% chance to deal {1}-{2} ...
Cooldown: {3}" and "Deals {0}-{1} (extra) damage"), which kept four passives' hits out of every PvP number: the
Cleric's Empyrean Lord's Grace ("... and deals {2}-{3} Earth damage on landing an attack"), the Sorcerer's Vitality
Evaporation ("Deals {0}-{1} Fire damage on hit ..."), and the Spiritmaster's Corrode and Consecutive Countercurrent
("Cooldown: 1s"). The boss fights' hand-written kits had all four already."""
import pytest

from aion2calc.kit import game_patches
from aion2calc.kit.base import ClassData
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim


def _hits(cls, times, tags=()):
    """The proc hits the class's PvP kit (its typical build, median gear) lands for an attack landing at each of
    ``times``, with the attack's ``tags``; and the kit."""
    scenario = SCENARIOS["pvp"](f"{cls}_l45_global_median")
    _cd, _b, kit, stats = prepare(typical_build(cls), scenario)
    sim = Sim(stats.derived(), kit.actions, kit.policy, scenario.target, scenario.config, hooks=kit.hooks,
              cond_mods=kit.cond_mods)
    hits = []
    sim.hit = lambda name, flat, coef, **kw: hits.append((name, flat, coef, kw.get("element")))
    for t in times:
        for hook in kit.hooks:
            hook(sim, t, {"tags": tags, "source": "Attack", "element": None, "dmg": 1.0})
    return hits, kit


def _damage(cd, kit, sid):
    """The skill's damage pair (flat, coefficient %) at the kit's level, and its PvP factor."""
    v = cd.vals(sid, max(1, kit.levels.get(sid, 1)))
    return next(x for x in v if isinstance(x, list)), game_patches.pvp_damage(cd, sid)


def test_empyrean_lords_grace_hits_once_a_second_in_pvp():
    """Its Earth hit on every attack, once a second ("Cooldown: {4}"), at its PvP value: Season 2 raised its PvE damage
    by half (0.667 of the tooltip, 0.2.532)."""
    cd = ClassData("cleric")
    hits, kit = _hits("cleric", [i * 0.25 for i in range(9)])           # an attack every 0.25 s for 2 s
    grace = [h for h in hits if h[0] == "Empyrean Lord's Grace"]
    (flat, coef), k = _damage(cd, kit, 17730000)
    assert k == pytest.approx(0.667, abs=0.001)
    assert len(grace) == 3                                                 # at 0, 1 and 2 s
    assert all(h[1:] == (pytest.approx(flat * k), pytest.approx(coef * k / 100), "earth") for h in grace)
    # a proc's own hit doesn't set it off
    hits, _kit = _hits("cleric", [0.0, 1.0], ("proc",))
    assert hits == []


@pytest.mark.parametrize("cls, name, sid, tags, times, landed", [
    # certain, once a second; the player proxy's HP stays full, as the training dummy's does, so "HP is above {2}%"
    # holds (70 % at level 1, 51 % at 20)
    ("sorcerer", "Vitality Evaporation", 15800000, (), [0.0, 0.5, 1.0], 2),
    # a 50 % chance on a Critical Hit, once a second ("Cooldown: 1s")
    ("spiritmaster", "Corrode", 16740000, ("crit",), [0.0, 1.0, 2.0, 3.0], 2),
])
def test_the_other_passives_worded_that_way_hit_too(cls, name, sid, tags, times, landed):
    cd = ClassData(cls)
    hits, kit = _hits(cls, times, tags)
    mine = [h for h in hits if h[0] == name]
    (flat, coef), k = _damage(cd, kit, sid)
    assert len(mine) == landed
    assert mine[0][1:] == (pytest.approx(flat * k), pytest.approx(coef * k / 100), cd.damage_element(sid))


def test_a_hit_on_a_target_taking_damage_over_time_needs_one():
    """Consecutive Countercurrent's 50 % chance "on landing an attack on a target that is taking Damage over Time":
    since 0.2.540 the tooltip reading has damage over time, so it lands only while one is on the target (the generic
    kit took it as half the hits before)."""
    cd = ClassData("spiritmaster")
    hits, kit = _hits("spiritmaster", [0.0, 1.0, 2.0, 3.0])
    assert not [h for h in hits if h[0] == "Consecutive Countercurrent"]
    scenario = SCENARIOS["pvp"]("spiritmaster_l45_global_median")
    _cd, _b, kit, stats = prepare(typical_build("spiritmaster"), scenario)
    sim = Sim(stats.derived(), kit.actions, kit.policy, scenario.target, scenario.config, hooks=kit.hooks,
              cond_mods=kit.cond_mods)
    hits = []
    sim.dot("curse", "Curse", 1.0, 0.0, 1.0, 10.0)                       # any damage over time on the target
    sim.hit = lambda name, flat, coef, **kw: hits.append((name, flat, coef, kw.get("element")))
    for t in (0.0, 1.0, 2.0, 3.0):
        for hook in kit.hooks:
            hook(sim, t, {"tags": (), "source": "Attack", "element": None, "dmg": 1.0})
    mine = [h for h in hits if h[0] == "Consecutive Countercurrent"]
    (flat, coef), k = _damage(cd, kit, 16800000)
    assert len(mine) == 2                                                  # 50 %, once a second
    assert mine[0][1:] == (pytest.approx(flat * k), pytest.approx(coef * k / 100), "water")


def test_a_hit_on_every_fifth_attack_is_not_a_proc():
    """Murderous Burst deals its damage when Menace reaches 5 stacks ("Removes Menace at 5 stacks and deals {1}-{2}
    damage to up to 4 enemies"), not on each hit: the generic kit doesn't read it as a proc, and the PvP kit lands it
    on the fifth attack (0.2.535, tests/test_pvp_passives.py)."""
    hits, _kit = _hits("gladiator", [float(i) for i in range(4)], ("crit",))
    assert "Murderous Burst" not in {h[0] for h in hits}
    hits, _kit = _hits("gladiator", [float(i) for i in range(5)], ("crit",))
    assert [h[0] for h in hits].count("Murderous Burst") == 1
