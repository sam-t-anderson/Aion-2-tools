"""The PvP option audit (0.2.536). The PvP mode reads every class's skills from their tooltips (``kit.generic``), and
698 of the eight classes' 896 skill options matched none of its wordings. It now reads the ones that change damage:
Season 2's "+50% Multi-Hit Chance on hit" and "Lands as a Critical Hit", "+20% skill speed", "+30% skill Critical
Hit", a buff's options while it lasts ("+10% PvE Damage Boost and +5% PvP Damage Boost", "+50% Multi-Hit chance",
"x1.5 [passive] effect" ...), the buffs its tooltip rules skipped (Combat Speed, Fire and Water Boost) and the toggled
party auras. The boss kits' generic fallback keeps the reading it was validated with."""
from dataclasses import replace

import pytest

from aion2calc.kit import generic
from aion2calc.kit.base import ClassData
from aion2calc.kit.common import ms
from aion2calc.model.stats import MULTIHIT_FULL
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim


def _id(cd, name):
    return cd.by_name[name]["id"]


def _build(cls, stigmas=None, specs=None):
    """The class's typical build with ``stigmas`` (name: level) equipped and ``specs`` (name: option texts) chosen,
    those skills raised high enough for their level-16 options."""
    cd = ClassData(cls)
    b = typical_build(cls)
    for name, level in (stigmas or {}).items():
        b.stigmas = {**b.stigmas, _id(cd, name): level}
    for name, texts in (specs or {}).items():
        sid = _id(cd, name)
        b.bonus = {**b.bonus, sid: 20}
        b.specs = {**b.specs, sid: tuple(x["id"] for x in cd.skills[sid]["specs"] if x["text"] in texts)}
    return cd, b


def _pvp(b, cls):
    """The PvP kit for ``b`` and a simulator for it; every hit it deals is kept as (name, kwargs)."""
    scenario = SCENARIOS["pvp"](f"{cls}_l45_global_median")
    scenario = replace(scenario, config=replace(scenario.config, duration=60.0))
    _cd, _b, kit, stats = prepare(b, scenario)
    sim = Sim(stats.derived(), kit.actions, kit.policy, scenario.target, scenario.config, hooks=kit.hooks,
              cond_mods=kit.cond_mods)
    hits = []
    sim.hit = lambda name, flat, coef, **kw: hits.append((name, flat, coef, kw))
    return kit, sim, hits


def _cast(kit, sim, key):
    a = kit.actions[key]
    a.on_cast(sim, a)


# ------------------------------------------------------------------------------------------------------ option texts
@pytest.mark.parametrize("text, pvp, stats", [
    ("+10% PvE Damage Boost and +5% PvP Damage Boost", True, {"amp": 0.05}),
    ("+10% PvE Damage Boost and +5% PvP Damage Boost", False, {"amp": 0.10}),
    ("+50% Multi-Hit chance", True, {"multihit": 0.50, MULTIHIT_FULL: 1.0}),
    ("+50% Multi-Hit Chance for duration", True, {"multihit": 0.50, MULTIHIT_FULL: 1.0}),
    ("+10% Multi-Hit Chance for duration", True, {"multihit": 0.10}),
    ("+5% Double Chance for the duration", True, {"double": 0.05}),
    ("+20% Critical Damage Boost for the duration", True, {"crit_dmg": 0.20}),
    ("+10% Perfect Chance", True, {"perfect": 0.10}),
    ("+10% Weapon Damage Boost for duration", True, {"weapon_amp": 0.10}),
    ("+10% additional Combat Speed", True, {"combat_speed": 0.10}),
    ("+15% additional Attack", True, {"attack_pct": 0.15}),
    ("+20% Caster Attack and +10% party member Attack", True, {"attack_pct": 0.20}),
    ("+200 Critical Hit", True, {"crit": 200.0}),
    ("+10% additional Fire and Water Boost", True, {"fire_amp": 0.10, "water_amp": 0.10}),
    # nothing the damage model has, or not a buff's
    ("+100 Accuracy", True, {}),
    ("Increases Move Speed by 20% for the duration", True, {}),
    ("+10% Attack reduction", True, {}),
    ("+300 skill Critical Hit", True, {}),
    ("x1.5 [Earth's Grace] effect for the duration", True, {}),
])
def test_a_buffs_option_texts(text, pvp, stats):
    assert generic.option_stats(text, pvp=pvp) == pytest.approx(stats)


# ------------------------------------------------------------------------------------- buffs the reader skipped
@pytest.mark.parametrize("cls, stigma, has", [
    ("gladiator", "Lunge Stance", {"combat_speed": 0.20, "double": 0.05}),          # + its level-5 option
    ("assassin", "Swift Contract", {"combat_speed": 0.30, "weapon_amp": 0.10}),     # + levels 5 and 20
    ("sorcerer", "Element Enhancement", {"fire_amp": 0.30, "water_amp": 0.30}),     # + level 20
    ("chanter", "Power of the Storm", {"combat_speed": 0.20, "crit": 200.0, "attack_pct": 0.20}),
])
def test_the_buffs_its_tooltip_rules_skipped_count_now(cls, stigma, has):
    cd, b = _build(cls, stigmas={stigma: 20})
    kit, sim, _hits = _pvp(b, cls)
    key = generic._key(stigma)
    _cast(kit, sim, key)
    buff = sim.buffs[key]
    assert {k: buff.stats[k] for k in has} == pytest.approx(has)
    assert buff.until == pytest.approx(20.0)                       # each lasts 20 s at level 20
    assert key in kit.policy


@pytest.mark.parametrize("cls, aura, has", [
    ("cleric", "Light of Protection", {"amp_pvp": 0.075, "perfect": 0.10}),
    ("chanter", "Undefeated Mantra", {"amp_pvp": 0.075, "crit": 100.0, "crit_dmg": 0.05, "perfect": 0.10}),
])
def test_a_party_aura_is_on_the_whole_fight_with_its_options(cls, aura, has):
    """A toggled aura without a duration (its PvP Damage Boost 7.5 % at level 20), as the boss kits take it."""
    cd, without = _build(cls)
    without.stigmas = {k: v for k, v in without.stigmas.items() if k != _id(cd, aura)}
    _cd, with_it = _build(cls, stigmas={aura: 20})
    before = generic.build_kit(without, cd, pvp=True).static
    after = generic.build_kit(with_it, cd, pvp=True).static
    assert {k: after.get(k, 0.0) - before.get(k, 0.0) for k in has} == pytest.approx(has)
    assert generic._key(aura) not in generic.build_kit(with_it, cd, pvp=True).actions


def test_a_buff_whose_options_are_all_that_is_modeled():
    """Battlefield Banner's own effect, Attack proportional to Defense, isn't modeled; its options are, for its
    duration."""
    cd, b = _build("templar", stigmas={"Battlefield Banner": 10})
    kit, sim, _hits = _pvp(b, "templar")
    _cast(kit, sim, "battlefield_banner")
    v = cd.vals(_id(cd, "Battlefield Banner"), 10)
    assert sim.buffs["battlefield_banner"].stats == pytest.approx({"multihit": 0.10, "weapon_amp": 0.10})
    assert sim.buffs["battlefield_banner"].until == pytest.approx(ms(v[0]))


def test_zikels_blessing_brings_its_options():
    cd, b = _build("gladiator", stigmas={"Zikel's Blessing": 15})
    kit, sim, _hits = _pvp(b, "gladiator")
    _cast(kit, sim, "zikel_s_blessing")
    assert sim.buffs["zikel_s_blessing"].stats == pytest.approx(
        {"attack_pct": 0.20, "amp": 0.05, "multihit": 0.50, MULTIHIT_FULL: 1.0})
    # the boss kits' generic fallback reads the options too since 0.2.537, the PvE Damage Boost (the Gladiator's boss
    # kit models Zikel's Blessing by hand)
    a = generic.build_kit(b, cd).actions["zikel_s_blessing"]
    defaults = dict(zip(a.on_cast.__code__.co_varnames[2:a.on_cast.__code__.co_argcount], a.on_cast.__defaults__))
    assert defaults["buff_stats"] == pytest.approx({"attack_pct": 0.20, "amp": 0.10, "multihit": 0.50,
                                                    MULTIHIT_FULL: 1.0})


# -------------------------------------------------------------------------------------------- a damage skill's
def test_multi_hit_chance_on_hit():
    _cd, b = _build("gladiator", specs={"Keen Strike": ["+50% Multi-Hit Chance on hit"]})
    kit, sim, hits = _pvp(b, "gladiator")
    _cast(kit, sim, "keen_strike")
    assert hits[0][3]["mods"] == {"multihit": 0.5}


@pytest.mark.parametrize("cls, skill, text, flat, share", [
    ("gladiator", "Overhead Slam", "+30% skill Critical Hit", 0.0, 0.30),
    ("cleric", "Condemnation", "+300 skill Critical Hit", 300.0, 0.0),
    ("assassin", "Savage Roar", "Increases skill Accuracy by 300 and skill Critical Hit by 30%", 0.0, 0.30),
])
def test_a_skills_own_critical_hit(cls, skill, text, flat, share):
    _cd, b = _build(cls, specs={skill: [text]})
    kit, sim, hits = _pvp(b, cls)
    _cast(kit, sim, generic._key(skill))
    assert hits[0][3]["mods"]["crit"] == pytest.approx(flat + share * sim.base.crit_stat)


def test_season_twos_lands_as_a_critical_hit_and_lower_case_skill_speed():
    _cd, b = _build("cleric", stigmas={"Power Burst": 10})
    kit, sim, hits = _pvp(b, "cleric")
    assert kit.actions["power_burst"].skill_speed == pytest.approx(0.20)       # "+20% skill speed", level 5
    _cast(kit, sim, "power_burst")
    assert "crit" in hits[0][3]["tags"]                                       # "Lands as a Critical Hit", level 10


def test_a_timed_buff_on_hit():
    _cd, b = _build("assassin", specs={"Shadowstrike": ["+20% caster Critical Damage Boost for 10s on hit"]})
    kit, sim, _hits = _pvp(b, "assassin")
    _cast(kit, sim, "shadowstrike")
    buff = sim.buffs["shadowstrike_crit_dmg"]
    assert buff.stats == {"crit_dmg": pytest.approx(0.20)} and buff.until == pytest.approx(10.0)


# ------------------------------------------------------------------------------------- "x1.5 [passive] effect"
def test_a_buff_raises_a_passives_stats_and_hit():
    """Guardian Blessing's level-15 option, "x1.5 [Wind's Promise] effect for the duration": Wind's Promise's Critical
    Damage Boost half again, and its extra hit half as large again, while it lasts."""
    cd, b = _build("chanter", stigmas={"Guardian Blessing": 15})
    kit, sim, hits = _pvp(b, "chanter")
    promise = dict(generic.passive_stats(cd, _id(cd, "Wind's Promise"), kit.levels.get(_id(cd, "Wind's Promise"), 1),
                                         pvp=True))
    assert kit.scales["Wind's Promise"] == [("guardian_blessing", 1.5)]
    _cast(kit, sim, "guardian_blessing")
    assert sim.buffs["guardian_blessing"].stats == pytest.approx({"crit_dmg": promise["crit_dmg"] / 2})

    def promise_hit(raised):
        sim.buffs.clear()
        sim.icd.clear()
        sim.proc_acc.clear()
        if raised:
            sim.buff("guardian_blessing", 120.0, {}, t=0.0)
        hits.clear()
        for i in range(40):                                        # Critical Hits until its chance adds up to a hit
            for hook in kit.hooks:
                hook(sim, float(i), {"tags": ("crit",), "source": "Attack", "element": None, "dmg": 1.0})
        return next(h for h in hits if h[0] == "Wind's Promise")
    plain, raised = promise_hit(False), promise_hit(True)
    assert raised[1] == pytest.approx(plain[1] * 1.5) and raised[2] == pytest.approx(plain[2] * 1.5)


def test_a_damage_skills_effect_raises_a_pvp_passive():
    """Wave Armor's level-15 option, "x1.5 [Murderous Burst] effect for the duration": while its effect lasts (its
    tooltip's "for {2}"), the PvP kit's Murderous Burst hits half as large again."""
    cd, b = _build("gladiator", stigmas={"Wave Armor": 15})
    kit, sim, hits = _pvp(b, "gladiator")
    assert ("wave_armor_effect", 1.5) in kit.scales["Murderous Burst"]

    def burst(raised):
        sim.kit_state.clear()
        sim.buffs.clear()
        if raised:
            sim.buff("wave_armor_effect", 17.0, {}, t=0.0)
        hits.clear()
        for i in range(5):
            for hook in kit.hooks:
                hook(sim, i * 0.5, {"tags": (), "source": "Attack", "element": None, "dmg": 1.0})
        return next(h for h in hits if h[0] == "Murderous Burst")
    plain, raised = burst(False), burst(True)
    assert raised[1] == pytest.approx(plain[1] * 1.5)
    # the boss kits' generic fallback raises it too since 0.2.537, for the Gladiator boss kit's own Murderous Burst
    assert ("wave_armor_effect", 1.5) in generic.build_kit(b, cd).scales["Murderous Burst"]


def test_a_buff_with_nothing_modeled_to_raise_is_not_pressed():
    """Second Skin raises Ironclad Defense, all defense: no PvP action for it."""
    _cd, b = _build("templar", stigmas={"Second Skin": 15})
    assert "second_skin" not in generic.build_kit(b, ClassData("templar"), pvp=True).actions
