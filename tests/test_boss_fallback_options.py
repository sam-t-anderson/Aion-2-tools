"""The boss kits' generic fallback reads the option audit's rules (0.2.537). A hand-written boss kit takes a skill it
doesn't model from the generic tooltip reading (``kit.common.fallback_to_generic``); since 0.2.536 the PvP mode read
the options that reading missed, and the boss kits' fallback now does too: Wave Armor's "x1.5 [Experienced
Counterstrike]" and "x1.5 [Murderous Burst]" (Gladiator), Guardian Blessing's "x1.5 [Wind's Promise]" (Chanter),
Flame Blessing's "+100 Critical Hit" and "+10% Critical Damage Boost" for its duration (Spiritmaster), Noble Aura's
"+200 Aura Critical Hit" (Cleric), Tenaciousness's "+20% Attack" (Gladiator). A raised passive the boss kit models
itself is raised in its own bucket (Experienced Counterstrike's Front Attack Damage Boost) and its own hook (Murderous
Burst, Wind's Promise)."""
import pytest

from aion2calc.kit import generic
from aion2calc.kit.base import ClassData
from aion2calc.kit.common import ms
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim


def _boss(cls, stigmas):
    """The class's boss kit for its typical build with ``stigmas`` (name: level) equipped, and a simulator; every hit
    it deals is kept as (name, flat, coef, kwargs)."""
    cd = ClassData(cls)
    b = typical_build(cls)
    b.stigmas = {**b.stigmas, **{cd.by_name[n]["id"]: lv for n, lv in stigmas.items()}}
    scenario = SCENARIOS["boss"](f"{cls}_l45_global_median")
    _cd, _b, kit, stats = prepare(b, scenario)
    sim = Sim(stats.derived(), kit.actions, kit.policy, scenario.target, scenario.config, hooks=kit.hooks,
              cond_mods=kit.cond_mods)
    hits = []
    sim.hit = lambda name, flat, coef, **kw: hits.append((name, flat, coef, kw))
    return cd, b, kit, sim, hits


def _cast(kit, sim, key):
    a = kit.actions[key]
    a.on_cast(sim, a)


def _attacks(kit, sim, times, tags=()):
    for t in times:
        for hook in kit.hooks:
            hook(sim, t, {"tags": tags, "source": "Attack", "element": None, "dmg": 1.0})


def test_wave_armor_raises_the_gladiators_front_attack_boost_and_murderous_burst():
    cd, b, kit, sim, hits = _boss("gladiator", {"Wave Armor": 15})
    assert "wave_armor" in kit.actions                                   # the boss kit's fallback reading
    counter = cd.by_name["Experienced Counterstrike"]["id"]
    front = dict(generic.passive_stats(cd, counter, b.effective_levels(cd).get(counter, 1)))["front_amp"]
    _cast(kit, sim, "wave_armor")
    effect = sim.buffs["wave_armor_effect"]
    assert effect.stats == pytest.approx({"front_amp": front / 2})        # its own bucket, half again
    assert effect.until == pytest.approx(ms(cd.vals(cd.by_name["Wave Armor"]["id"], 15)[2]))

    def burst(raised):
        sim.kit_state.clear()
        sim.buffs.clear()
        if raised:
            sim.buff("wave_armor_effect", 17.0, {}, t=0.0)
        hits.clear()
        _attacks(kit, sim, [i * 0.5 for i in range(5)])
        return next(h for h in hits if h[0] == "Murderous Burst"), sim.buffs["murderous_burst"].stats["crit_dmg"]
    (plain, plain_cd), (raised, raised_cd) = burst(False), burst(True)
    assert raised[1] == pytest.approx(plain[1] * 1.5) and raised_cd == pytest.approx(plain_cd * 1.5)


def test_guardian_blessing_raises_the_chanters_winds_promise():
    cd, b, kit, sim, hits = _boss("chanter", {"Guardian Blessing": 15})
    promise = cd.by_name["Wind's Promise"]["id"]
    crit_dmg = dict(generic.passive_stats(cd, promise, b.effective_levels(cd).get(promise, 1)))["crit_dmg"]
    _cast(kit, sim, "guardian_blessing")
    assert sim.buffs["guardian_blessing"].stats == pytest.approx({"crit_dmg": crit_dmg / 2})

    def promise_hit(raised):
        sim.buffs.clear()
        sim.icd.clear()
        sim.proc_acc.clear()
        if raised:
            sim.buff("guardian_blessing", 120.0, {}, t=0.0)
        hits.clear()
        _attacks(kit, sim, [float(i) for i in range(40)], ("crit",))
        return next(h for h in hits if h[0] == "Wind's Promise")
    plain, raised = promise_hit(False), promise_hit(True)
    assert raised[1] == pytest.approx(plain[1] * 1.5) and raised[2] == pytest.approx(plain[2] * 1.5)


def test_flame_blessings_options_last_its_duration():
    """Its buff since 0.2.538, Flame Blessing being a buff with an extra hit (tests/test_timed_procs_and_summons.py)."""
    cd, _b, kit, sim, _hits = _boss("spiritmaster", {"Flame Blessing": 15})
    _cast(kit, sim, "flame_blessing")
    buff = sim.buffs["flame_blessing"]
    assert buff.stats == pytest.approx({"crit": 100.0, "crit_dmg": 0.10})
    assert buff.until == pytest.approx(ms(cd.vals(cd.by_name["Flame Blessing"]["id"], 15)[3]))


def test_noble_auras_own_critical_hit():
    """On its summon's attacks since 0.2.538 (tests/test_timed_procs_and_summons.py)."""
    _cd, _b, kit, sim, hits = _boss("cleric", {"Noble Aura": 5})
    _cast(kit, sim, "noble_aura")
    sim._advance_to(3.0)
    assert hits and all(h[3]["mods"]["crit"] == pytest.approx(200.0) for h in hits)


def test_tenaciousness_attack_option():
    """Its own effect (immunity, Damage Tolerance) isn't modeled; "+20% Attack" is, for its tooltip's first duration."""
    cd, _b, kit, sim, _hits = _boss("gladiator", {"Tenaciousness": 15})
    _cast(kit, sim, "tenaciousness")
    assert sim.buffs["tenaciousness"].stats == pytest.approx({"attack_pct": 0.20})


@pytest.mark.parametrize("cls, passive, boss, pvp", [
    ("gladiator", "Experienced Counterstrike", {"front_amp"}, {"amp_all"}),
    ("assassin", "Rear Smite", {"back_amp", "amp_pve"}, {"amp_all", "amp_pvp"}),
])
def test_a_positional_damage_boost_is_its_own_bucket_in_boss_mode(cls, passive, boss, pvp):
    """The boss kits take a Front or Back Attack Damage Boost in its own bucket; the PvP mode keeps it a Damage
    Boost, the player proxy's position not modeled."""
    cd = ClassData(cls)
    sid = cd.by_name[passive]["id"]
    assert {f for f, _v in generic.passive_stats(cd, sid, 20)} == boss
    assert {f for f, _v in generic.passive_stats(cd, sid, 20, pvp=True)} == pvp
