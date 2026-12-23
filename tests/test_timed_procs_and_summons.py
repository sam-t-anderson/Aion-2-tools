"""Flame Blessing and Noble Aura in the generic reading (0.2.538). It took both for a skill that hits once a cast:
Flame Blessing is a buff whose effect is a chance of extra Fire damage on each attack while it lasts ("Has a {0}%
chance to deal {1}-{2} extra Fire damage to enemies on landing an attack for {3}. Cooldown: {4}"), and Noble Aura a
summon that attacks every 2 s for 300 s ("Summons a Noble Aura ... that lasts for {0}. ... Aura Attack Cooldown: {3}").
Both bring their mechanics in their action, so the PvP mode and a boss kit that takes them from the generic reading
(the Spiritmaster's and the Cleric's) get them alike.

Supporting Fire (0.2.539) is an orb of the same kind: "Summons an orb that provides supporting fire for {0} ... The orb
has a {1}% chance to fire a shot dealing {2}-{3} Wind damage ... Firing Cooldown: {7}". It fires at the rate the
recorded orbs did (``generic.ORB_TRIGGERS_PER_S``), and the Ranger's boss kit now presses it."""
import pytest

from aion2calc.kit import generic
from aion2calc.kit.base import ClassData
from aion2calc.kit.common import ms
from aion2calc.kit.game_patches import pvp_damage
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim


def _sim(cls, stigmas, mode="boss"):
    cd = ClassData(cls)
    b = typical_build(cls)
    b.stigmas = {**b.stigmas, **{cd.by_name[n]["id"]: lv for n, lv in stigmas.items()}}
    scenario = SCENARIOS[mode](f"{cls}_l45_global_median")
    _cd, _b, kit, stats = prepare(b, scenario)
    sim = Sim(stats.derived(), kit.actions, kit.policy, scenario.target, scenario.config, hooks=kit.hooks,
              cond_mods=kit.cond_mods)
    hits = []
    real_hit = sim.hit

    def hit(name, flat, coef, **kw):
        hits.append((sim.t, name, flat, coef, kw))
        return real_hit(name, flat, coef, **kw)
    sim.hit = hit
    return cd, kit, sim, hits


def _cast(kit, sim, key):
    a = kit.actions[key]
    a.on_cast(sim, a)


def _attack(sim, t, tags=()):
    for hook in list(sim.hooks):
        hook(sim, t, {"tags": tags, "source": "Attack", "element": None, "dmg": 1.0})


# ---------------------------------------------------------------------------------------------- Flame Blessing
@pytest.mark.parametrize("mode", ["boss", "pvp"])
def test_flame_blessing_adds_its_extra_hit_while_it_lasts(mode):
    """Level 20: 50 % on each attack for 20 s, at most every 0.5 s ("-50% extra damage cooldown"); no hit on the cast."""
    cd, kit, sim, hits = _sim("spiritmaster", {"Flame Blessing": 20}, mode)
    sid = cd.by_name["Flame Blessing"]["id"]
    v = cd.vals(sid, 20)
    hooks_before = list(kit.hooks)
    _cast(kit, sim, "flame_blessing")
    assert not [h for h in hits if h[1] == "Flame Blessing"]                 # no hit of its own
    assert sim.buffs["flame_blessing"].until == pytest.approx(ms(v[3]))
    for i in range(8):                                                         # two attacks a second: four extra hits
        _attack(sim, i * 0.5)
    extra = [h for h in hits if h[1] == "Flame Blessing"]
    k = pvp_damage(cd, sid) if mode == "pvp" else 1.0
    assert len(extra) == 4
    assert extra[0][2:4] == (pytest.approx(v[1][0] * k), pytest.approx(v[1][1] / 100 * k))
    assert extra[0][4]["element"] == "fire" and extra[0][4]["tags"] == ("proc",)
    # a proc's, a burn's or a summon's hit doesn't set it off, and nothing after it ends
    for tags in (("proc",), ("dot",), ("pet",)):
        _attack(sim, 5.0, tags)
    _attack(sim, ms(v[3]) + 1.0)
    _attack(sim, ms(v[3]) + 2.0)
    assert len([h for h in hits if h[1] == "Flame Blessing"]) == 4
    # hooked into this simulation once, whatever the casts; the kit's own hooks untouched
    _cast(kit, sim, "flame_blessing")
    assert len(sim.hooks) == len(hooks_before) + 1 and kit.hooks == hooks_before


def test_flame_blessing_is_pressed_in_a_pvp_fight():
    """Its extra hits, many a cast (one hit a cast before 0.2.538)."""
    _cd, kit, sim, hits = _sim("spiritmaster", {"Flame Blessing": 20}, "pvp")
    res = sim.run()
    casts = res.casts.get("flame_blessing", 0)
    assert casts > 0 and len([h for h in hits if h[1] == "Flame Blessing"]) > 5 * casts


# --------------------------------------------------------------------------------------------------- Noble Aura
@pytest.mark.parametrize("level, every", [(19, 2.0), (20, 1.0)])
def test_noble_aura_attacks_on_its_own_while_it_is_out(level, every):
    """Every 2 s for 300 s, every 1 s from level 20 ("-1s Aura attack cooldown"), with +200 Critical Hit from 5."""
    cd, kit, sim, hits = _sim("cleric", {"Noble Aura": level})
    v = cd.vals(cd.by_name["Noble Aura"]["id"], level)
    _cast(kit, sim, "noble_aura")
    assert not hits                                                            # the cast summons, it doesn't hit
    sim._advance_to(10.0)
    aura = [h for h in hits if h[1] == "Noble Aura"]
    assert len(aura) == round(10.0 / every)
    assert aura[0][2:4] == (pytest.approx(v[1][0]), pytest.approx(v[1][1] / 100))
    assert aura[0][4]["tags"] == ("pet", "proc") and aura[0][4]["mods"] == {"crit": 200.0}
    assert aura[0][4]["element"] == "earth"
    # one aura at a time: not summoned again while it is out, and a cast renews it rather than adding one
    assert not sim.usable(kit.actions["noble_aura"])
    _cast(kit, sim, "noble_aura")
    hits.clear()
    sim._advance_to(20.0)
    assert len([h for h in hits if h[1] == "Noble Aura"]) == round(10.0 / every)
    # it leaves when its time is up
    hits.clear()
    sim._advance_to(10.0 + ms(v[0]) + 10.0)
    assert max(h[0] for h in hits if h[1] == "Noble Aura") <= 10.0 + ms(v[0]) + 1e-6


def test_noble_auras_attacks_dont_set_off_the_clerics_passives():
    """Its attacks are the summon's: Empyrean Lord's Grace, the Cleric's hit on landing an attack, doesn't take them."""
    _cd, kit, sim, hits = _sim("cleric", {"Noble Aura": 20}, "pvp")
    _cast(kit, sim, "noble_aura")
    sim._advance_to(10.0)
    assert [h for h in hits if h[1] == "Noble Aura"] and not [h for h in hits if h[1] == "Empyrean Lord's Grace"]


def test_noble_aura_takes_its_pvp_factor():
    cd, kit, sim, hits = _sim("cleric", {"Noble Aura": 15}, "pvp")
    sid = cd.by_name["Noble Aura"]["id"]
    _cast(kit, sim, "noble_aura")
    sim._advance_to(2.0)
    aura = next(h for h in hits if h[1] == "Noble Aura")
    assert aura[4]["tags"] == ("pet", "proc")                                  # the summon's attack
    assert aura[2] == pytest.approx(cd.vals(sid, 15)[1][0] * pvp_damage(cd, sid))
    assert pvp_damage(cd, sid) == pytest.approx(0.907 / 1.5, abs=0.001)        # the 23 December patch's +50 % is PvE's


def test_the_typical_clerics_boss_fight_has_its_aura():
    """The typical Cleric carries Noble Aura (level 1, metabot.gg's top players' pick): its attacks in a boss fight."""
    _cd, kit, sim, _hits = _sim("cleric", {})
    res = sim.run()
    assert res.casts.get("noble_aura", 0) >= 1 and res.damage_by.get("Noble Aura", 0) > 0
    assert generic.build_kit(typical_build("cleric"), ClassData("cleric")).actions["noble_aura"].requires == \
        ("!noble_aura",)


# ---------------------------------------------------------------------------------------------- Supporting Fire
@pytest.mark.parametrize("level, chance, lasts, cooldown", [(1, 0.25, 15.0, 90.0), (5, 0.5, 15.0, 90.0),
                                                           (10, 0.5, 30.0, 90.0), (20, 0.5, 30.0, 60.0)])
def test_supporting_fires_orb_fires_while_it_is_out(level, chance, lasts, cooldown):
    """Its options: +25 % activation chance from level 5, +15 s from 10, -30 s cooldown from 15, Critical Hit on its
    shots at 20. A shot every firing cooldown + 1 / (ORB_TRIGGERS_PER_S x chance) s; no hit on the cast."""
    cd, kit, sim, hits = _sim("ranger", {"Supporting Fire": level})
    sid = cd.by_name["Supporting Fire"]["id"]
    v = cd.vals(sid, level)
    assert kit.actions["supporting_fire"].cooldown == cooldown
    _cast(kit, sim, "supporting_fire")
    assert not hits                                                            # the cast summons, it doesn't hit
    every = ms(v[7]) + 1 / (generic.ORB_TRIGGERS_PER_S * chance)
    sim._advance_to(10.0)
    shots = [h for h in hits if h[1] == "Supporting Fire"]
    assert len(shots) == int(10.0 / every)
    assert shots[0][2:4] == (pytest.approx(v[2][0]), pytest.approx(v[2][1] / 100))
    assert shots[0][4]["element"] == "wind"
    assert shots[0][4]["tags"] == (("pet", "proc", "crit") if level >= 20 else ("pet", "proc"))
    # one orb at a time, and it leaves when its time is up
    assert not sim.usable(kit.actions["supporting_fire"])
    sim._advance_to(lasts + 5.0)
    assert max(h[0] for h in hits if h[1] == "Supporting Fire") <= lasts + 1e-6
    assert sim.usable(kit.actions["supporting_fire"]) or sim.ready.get("supporting_fire", 0.0) > sim.t


def test_the_orbs_rate_is_the_recorded_one():
    """The 30 s orbs (level 10 and up, so 50 %) fired 1.17 shots a second in the recorded fights, the slowest 15 s
    ones 0.87 to 0.99 (25 %, levels 1 to 4)."""
    rate = lambda chance: 1 / (0.5 + 1 / (generic.ORB_TRIGGERS_PER_S * chance))   # noqa: E731
    assert rate(0.5) == pytest.approx(1.17, abs=0.02)
    assert 0.8 < rate(0.25) < 0.9


def test_supporting_fires_shots_dont_set_off_the_rangers_passives():
    """Its shots are the orb's: the Ranger's hits on landing an attack don't take them."""
    _cd, kit, sim, hits = _sim("ranger", {"Supporting Fire": 20}, "pvp")
    _cast(kit, sim, "supporting_fire")
    sim._advance_to(10.0)
    assert len([h for h in hits if h[1] == "Supporting Fire"]) >= 10           # a shot every 0.85 s
    assert all(h[1] == "Supporting Fire" for h in hits)


def test_supporting_fire_takes_its_pvp_factor():
    cd, kit, sim, hits = _sim("ranger", {"Supporting Fire": 20}, "pvp")
    sid = cd.by_name["Supporting Fire"]["id"]
    _cast(kit, sim, "supporting_fire")
    sim._advance_to(2.0)
    shot = next(h for h in hits if h[1] == "Supporting Fire")
    assert shot[4]["tags"] == ("pet", "proc", "crit")                         # the orb's shot, not a hit of the cast
    assert shot[2] == pytest.approx(cd.vals(sid, 20)[2][0] * pvp_damage(cd, sid))
    assert pvp_damage(cd, sid) == pytest.approx(0.869, abs=0.001)


def test_the_rangers_boss_fight_presses_supporting_fire_and_griffon_arrow():
    """Both come before Tempest Shot, which is pressed whenever nothing else is ready: below it neither came up,
    Supporting Fire before 0.2.539 and Griffon Arrow before 0.2.540, when the tooltip reading took its burn. Ambush
    Kick and Ensnaring Trap stay below it, as no recorded Ranger pressed them."""
    _cd, kit, sim, _hits = _sim("ranger", {"Supporting Fire": 10, "Griffon Arrow": 10, "Ambush Kick": 1,
                                           "Ensnaring Trap": 1})
    pol = [p if isinstance(p, str) else p[0] for p in kit.policy]
    assert max(pol.index("supporting_fire"), pol.index("griffon_arrow")) < pol.index("tempest_shot")
    assert min(pol.index("ambush_kick"), pol.index("ensnaring_trap")) > pol.index("tempest_shot")
    res = sim.run()
    assert res.casts.get("supporting_fire", 0) >= 2 and res.casts.get("griffon_arrow", 0) >= 3
    assert res.damage_by.get("Supporting Fire", 0) > 0.03 * res.total
    assert res.damage_by.get("Griffon Arrow (Crimson Flames)", 0) > 0
