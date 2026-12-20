"""Flame Blessing and Noble Aura in the generic reading (0.2.538). It took both for a skill that hits once a cast:
Flame Blessing is a buff whose effect is a chance of extra Fire damage on each attack while it lasts ("Has a {0}%
chance to deal {1}-{2} extra Fire damage to enemies on landing an attack for {3}. Cooldown: {4}"), and Noble Aura a
summon that attacks every 2 s for 300 s ("Summons a Noble Aura ... that lasts for {0}. ... Aura Attack Cooldown: {3}").
Both bring their mechanics in their action, so the PvP mode and a boss kit that takes them from the generic reading
(the Spiritmaster's and the Cleric's) get them alike."""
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
    assert pvp_damage(cd, sid) == pytest.approx(0.907, abs=0.001)


def test_the_typical_clerics_boss_fight_has_its_aura():
    """The typical Cleric carries Noble Aura (level 1, metabot.gg's top players' pick): its attacks in a boss fight."""
    _cd, kit, sim, _hits = _sim("cleric", {})
    res = sim.run()
    assert res.casts.get("noble_aura", 0) >= 1 and res.damage_by.get("Noble Aura", 0) > 0
    assert generic.build_kit(typical_build("cleric"), ClassData("cleric")).actions["noble_aura"].requires == \
        ("!noble_aura",)
