"""Damage over time in the tooltip reading (0.2.540). The PvP mode reads every skill from its tooltip, and the boss
kits read the skills they don't model by hand the same way; until 0.2.540 that reading had no damage over time.

The tooltip's value is the total over the tooltip's time, spread evenly over its ticks (``kit.generic.dot_of``), as
the hand-written kits read it (Drill Dart's Bleed, Chain of Torment's, Curse, Apply Poison) and the recorded ticks
show: a tenth of the total a second for a 10 s burn. The Sorcerer's kit dealt Fire Wall's Embers and Cold Storm's
Frostbite whole every second, ten times the recorded ticks."""
import re

import pytest

from aion2calc.kit import generic
from aion2calc.kit.base import ClassData
from aion2calc.kit.common import ms
from aion2calc.kit.game_patches import pvp_damage
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim

CLASSES = ("gladiator", "templar", "assassin", "ranger", "sorcerer", "spiritmaster", "cleric", "chanter", "brawler")


def _tip(cd, sid):
    return re.sub(r"<[^>]+>", "", cd.skills[sid].get("tip") or "")


def _reading(cls, name, level, options=()):
    """The skill's damage over time at ``level``, with the option texts ``options`` applied as the kit applies them."""
    cd = ClassData(cls)
    sid = cd.by_name[name]["id"]
    dot = generic.dot_of(_tip(cd, sid), cd.vals(sid, level))
    for text in options:
        assert generic.dot_option(dot, text, name)
    return cd, sid, dot


def _sim(cls, stigmas, mode):
    cd = ClassData(cls)
    b = typical_build(cls)
    b.stigmas = {**b.stigmas, **{cd.by_name[n]["id"]: lv for n, lv in stigmas.items()}}
    scenario = SCENARIOS[mode](f"{cls}_l45_global_median")
    _cd, _b, kit, stats = prepare(b, scenario)
    sim = Sim(stats.derived(), kit.actions, kit.policy, scenario.target, scenario.config, hooks=kit.hooks,
              cond_mods=kit.cond_mods)
    return cd, kit, sim


@pytest.mark.parametrize("cls, name, level, options, every, lasts, status, element", [
    # "Inflicts Crimson Flames for {2}. Crimson Flames: Takes {3}-{4} Fire Damage over Time every 1s."
    ("ranger", "Griffon Arrow", 1, (), 1.0, 10.0, "Crimson Flames", "fire"),
    ("ranger", "Griffon Arrow", 20, ("+10s Damage over Time duration", "-50% Damage over Time intervals"),
     0.5, 20.0, "Crimson Flames", "fire"),
    # "Inflicts Bleed on targets, dealing {2}-{3} Fire damage every 1s and reducing ... for {6}."
    ("ranger", "Drill Dart", 10, ("+2s Bleed duration",), 1.0, 8.0, "Bleed", "fire"),
    # "... and {2} damage every {3} for {4}."
    ("cleric", "Earth Punishment", 20,
     ("-50% Damage over Time intervals", "+10s [Earth Punishment] and [Earth's Blessing] duration"),
     0.5, 20.0, "DoT", None),
    # "Deals {2} damage every {3} and reduces ... for {6}."
    ("cleric", "Voice of Doom", 1, (), 1.0, 20.0, "DoT", None),
    # "... deals {4} Damage over Time every {5} for {6}."
    ("cleric", "Chain of Torment", 16,
     ("+3s Damage over Time", "Ignores Block and Evasion and reduces Damage over Time interval by 50%"),
     0.5, 13.0, "DoT", None),
    # "Frostbite: Deals {2}-{3} Water Damage over Time every {4} for {5}."
    ("sorcerer", "Cold Storm", 20, ("+10s Frostbite duration",), 1.0, 20.0, "Frostbite", "water"),
    # "inflicting Corrode for {2}. ... Corrode: ... deals {3}-{4} Fire Damage over Time every 1s."
    ("spiritmaster", "Jointstrike: Corrode", 20, ("+10s Corrode effect duration",), 1.0, 30.0, "Corrode", "fire"),
    ("spiritmaster", "Jointstrike: Curse", 10, ("+2s Curse duration",), 1.0, 7.0, "Curse", "wind"),
])
def test_each_wording_is_read(cls, name, level, options, every, lasts, status, element):
    """A tick is the tooltip's total spread over the tooltip's own time; the options add ticks of that size, or make
    them come twice as often."""
    cd, sid, base = _reading(cls, name, level)
    _cd, _sid, dot = _reading(cls, name, level, options)
    total = cd.vals(sid, level)[dot["index"]]
    share = base["every"] / base["lasts"]
    assert dot["tick"] == [pytest.approx(total[0] * share), pytest.approx(total[1] * share)]
    assert (dot["every"], dot["lasts"], dot["status"], dot["element"]) == (every, lasts, status, element)


def test_a_summons_longer_time_is_not_its_burns():
    """Cold Storm's "+3s [Cold Storm] summoning duration" is the storm's, not Frostbite's."""
    _cd, _sid, dot = _reading("sorcerer", "Cold Storm", 15)
    assert not generic.dot_option(dot, "+3s [Cold Storm] summoning duration", "Cold Storm")
    assert dot["lasts"] == 10.0


def test_every_damage_over_time_in_the_data_is_read():
    """Every tooltip with damage every so many seconds, in every class, has its reading. Wave Armor's "Deals {0}-{1}
    Damage over Time to up to 4 enemies within 3m of the caster for {2}" names no interval: it stayed a hit until
    0.2.545, and now ticks once a second as the others (tests/test_numberless_options.py)."""
    read, unread = set(), set()
    for cls in CLASSES:
        cd = ClassData(cls)
        for sid, s in cd.skills.items():
            tip = _tip(cd, sid)
            if re.search(r"(?:Damage over Time|damage) every", tip):
                (read if generic.dot_of(tip, cd.vals(sid, 1)) else unread).add(s["name"])
    assert not unread
    assert read == {"Apply Poison", "Debilitating Mark", "Chain of Torment", "Earth Punishment", "Voice of Doom",
                    "Drill Dart", "Griffon Arrow", "Cold Storm", "Fire Wall", "Jointstrike: Curse", "Cursed Cloud",
                    "Jointstrike: Corrode"}
    assert {generic.dot_of(_tip(cd, sid), cd.vals(sid, 1))["every"] for cd, sid in (
        (c, s) for cls in CLASSES for c in (ClassData(cls),) for s, sk in c.skills.items()
        if sk["name"] in read)} == {generic.DOT_DEFAULT_EVERY}            # every timed burn ticks once a second
    cd = ClassData("gladiator")
    sid = cd.by_name["Wave Armor"]["id"]
    assert generic.dot_of(_tip(cd, sid), cd.vals(sid, 20))["every"] == generic.DOT_DEFAULT_EVERY


def test_a_casts_burn_ticks_in_pvp():
    """Griffon Arrow at 20 in PvP: its hit, then Crimson Flames every 0.5 s for 20 s, a tenth of its total each, at
    its PvP factor, as the simulation's damage over time (no crit, no Multi-Hit)."""
    cd, kit, sim = _sim("ranger", {"Griffon Arrow": 20}, "pvp")
    sid = cd.by_name["Griffon Arrow"]["id"]
    landed = []
    real = sim._land

    def land(t, source, flat, coef, element, tags, mult, extra=None):
        landed.append((t, source, flat, coef, element, tuple(tags)))
        return real(t, source, flat, coef, element, tags, mult, extra)
    sim._land = land
    a = kit.actions["griffon_arrow"]
    a.on_cast(sim, a)
    sim._advance_to(25.0)
    ticks = [x for x in landed if x[1] == "Griffon Arrow (Crimson Flames)"]
    v = cd.vals(sid, kit.levels.get(sid, 20))
    k = pvp_damage(cd, sid)
    assert len(ticks) == 40
    assert ticks[0][0] == pytest.approx(0.5) and ticks[-1][0] == pytest.approx(20.0)
    assert ticks[0][2:4] == (pytest.approx(v[3][0] / 10 * k), pytest.approx(v[3][1] / 100 / 10 * k))
    assert ticks[0][4:] == ("fire", ("dot",))
    assert [x for x in landed if x[1] == "Griffon Arrow"]                  # and its hit


def test_apply_poison_poisons_in_pvp():
    """The Assassin's passive: a 15 % chance on landing an attack, once a second at most, of Poison for 10 s, a
    tenth of its total a second, as the hand-written boss kit reads it. The PvP mode had none of it before."""
    cd, kit, sim = _sim("assassin", {}, "pvp")
    sid = cd.by_name["Apply Poison"]["id"]
    for i in range(7):                                         # 15 % an attack: the seventh brings it past one
        for hook in kit.hooks:
            hook(sim, float(i), {"tags": (), "source": "Attack", "element": None, "dmg": 1.0})
        assert ("apply_poison" in sim.dots) == (i == 6)
    v = cd.vals(sid, kit.levels.get(sid, 1))
    k = pvp_damage(cd, sid)
    poison = sim.dots["apply_poison"]
    assert poison["until"] == pytest.approx(sim.t + ms(v[4])) and poison["interval"] == 1.0
    assert (poison["flat"], poison["coef"]) == (pytest.approx(v[5][0] / 10 * k), pytest.approx(v[5][1] / 100 / 10 * k))


@pytest.mark.parametrize("name, key, dot_key, value, time, every", [
    # "Embers: Deals {3}-{4} Fire Damage over Time every {5} for {2}."
    ("Fire Wall", "fire_wall", "embers", 3, 2, 5),
    # "Frostbite: Deals {2}-{3} Water Damage over Time every {4} for {5}."
    ("Cold Storm", "cold_storm", "frostbite", 2, 5, 4),
])
def test_the_sorcerers_burns_tick_a_tenth_of_their_value(name, key, dot_key, value, time, every):
    """The tooltip's Embers and Frostbite values are totals over their 10 s: a tenth a tick, which is what the recorded
    ticks are (566 and 457 at the median, where the kit dealt about 3,700 and 2,600 before 0.2.540). The extra hit of
    Enhanced Embers and Enhanced Frostbite stays one whole value, the size of the recorded extra hits."""
    cd, kit, sim = _sim("sorcerer", {name: 10}, "boss")
    sid = cd.by_name[name]["id"]
    v = cd.vals(sid, 10)
    a = kit.actions[key]
    a.on_cast(sim, a)
    share = ms(v[every]) / ms(v[time])
    burn = sim.dots[dot_key]
    assert (burn["flat"], burn["coef"]) == (pytest.approx(v[value][0] * share), pytest.approx(v[value][1] / 100 * share))
    hits = []
    sim.hit = lambda n, flat, coef, **kw: hits.append((n, flat, coef))
    for hook in kit.hooks:
        hook(sim, sim.t + 0.1, {"tags": (), "source": "Attack", "element": None, "dmg": 1.0})
    extra = [h for h in hits if h[0] == name]
    assert extra and extra[0][1:] == (pytest.approx(v[value][0]), pytest.approx(v[value][1] / 100))
