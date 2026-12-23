"""The Spiritmaster on Season 2 (the 16 December 2026 update, 0.2.528).

The summons come back every 10 s. Dimensional Control needs no Spirit skill and, on a 30 s cooldown, doubles the
Spirits' Combat Speed for 7 s. Spirit's Descent, 10 s on any summon, is All Element Damage Boost (5.3 % at level 1,
+0.3 % a level), doubles Elemental Fusion (its delayed damage too) and multiplies Element Unification by 1.5. Spirit
Revitalization shortens only the Ancient Spirit's cooldown; the Ancient Spirit's level-10 option takes 30 s off it.
The joint attacks are the Spirit's present, at their tooltips' places, and the skills deal their tooltips' elements;
Assault Terror takes no cooldown reduction and casts 50 % faster.
"""
import json
from types import SimpleNamespace

import pytest

from aion2calc.kit import game_patches, spiritmaster
from aion2calc.kit.base import ClassData
from aion2calc.paths import PKG_DATA
from aion2calc.run import prepare, simulate
from aion2calc.scenarios import SCENARIOS, typical_build

SID = spiritmaster.SID
SCENARIO = "spiritmaster_l45_global_median"


class _Sim:
    """A fight's clock, kit state, buffs, debuffs, hits and cooldown cuts, for a kit's casts and hook on their own; a
    scheduled event within a second runs at once."""

    def __init__(self, procs=False, actions=()):
        self.t, self.kit_state, self.buffs, self.debuffs, self.hits, self.dots = 0.0, {}, {}, {}, [], []
        self.cuts, self.mp, self.proc_result, self.actions = [], 0.0, procs, {k: None for k in actions}
        self.base = SimpleNamespace(flat_add=0.0, crit_stat=1000.0, combat_speed=0.0)
        self.cfg = SimpleNamespace(chain_window=3.0)

    def hit(self, source, flat, coef, **kwargs):
        if not source.endswith("(woven)"):
            self.hits.append(SimpleNamespace(source=source, flat=flat, coef=coef, mult=kwargs.get("mult", 1.0),
                                             element=kwargs.get("element"), tags=kwargs.get("tags", ())))

    def dot(self, *args, **kwargs):
        self.dots.append((args, kwargs))

    def buff(self, name, duration, stats=None, t=None):
        self.buffs[name] = SimpleNamespace(until=(self.t if t is None else t) + duration, stats=dict(stats or {}))

    def debuff(self, name, duration, stats=None, t=None):
        self.debuffs[name] = SimpleNamespace(until=(self.t if t is None else t) + duration, stats=dict(stats or {}))

    def has_buff(self, name, t=None):
        return name in self.buffs and self.buffs[name].until > (self.t if t is None else t)

    def has_debuff(self, name, t=None):
        return name in self.debuffs and self.debuffs[name].until > (self.t if t is None else t)

    def stat_mods(self, t):
        return {}

    def schedule(self, t, fn):
        if t <= self.t + 1.0:                  # the arrivals; the later skill uses and basic attacks are not run
            fn()

    def reduce_cd(self, group, seconds):
        self.cuts.append((group, seconds))

    def gain_mp(self, amount):
        self.mp += amount

    def proc(self, key, chance, icd, t):
        return self.proc_result


def _kit(stigmas=None, specs=None):
    cd = ClassData("spiritmaster")
    build = typical_build("spiritmaster")
    build.stigmas = dict(stigmas or {})
    build.specs = {}
    for sid, chosen in (specs or {}).items():
        build.sp[sid], build.bonus[sid] = 10, 6
        build.specs[sid] = tuple(sid + 10 * n for n in chosen)
    return cd, prepare(build, SCENARIOS["boss"](SCENARIO))[2]


def _cast(kit, key, sim):
    kit.actions[key].on_cast(sim, kit.actions[key])


def test_the_bundled_class_data_is_season_2s():
    raw = json.loads((PKG_DATA / "global" / "classes" / "spiritmaster.json").read_text(encoding="utf-8"))
    assert raw["season"] == 2 and "spiritmaster" not in game_patches.BEFORE_SEASON_2
    cd = ClassData("spiritmaster")
    for key in ("FIRESP", "WATERSP", "EARTHSP", "WINDSP"):
        assert set(cd.skills[SID[key]]["cd"]) == {10}                    # 15 s before
    assert set(cd.skills[SID["DIMCTRL"]]["cd"]) == {30} and "Spirit's Combat Speed" in cd.skills[SID["DIMCTRL"]]["tip"]
    assert "all Element Damage Boost" in cd.skills[SID["SDESCENT"]]["tip"]
    assert cd.budget(45)["slots"] == 6                                 # the patch layer opens the fifth and sixth


def test_dimensional_control_is_a_press_that_hastens_the_spirits():
    _cd, kit = _kit()
    action = kit.actions["dimensional_control"]
    assert action.requires == () and action.cooldown == pytest.approx(30.0)
    sim = _Sim()
    _cast(kit, "dimensional_control", sim)
    assert sim.hits[0].element == "wind" and sim.buffs["spirit_haste"].until == pytest.approx(7.0) and sim.mp == 100
    _cd, kit = _kit(specs={SID["DIMCTRL"]: (2,)})
    sim = _Sim()
    _cast(kit, "dimensional_control", sim)
    assert sim.buffs["spirit_haste"].until == pytest.approx(9.0)          # its level-8 option: +2 s


def test_a_summon_grants_spirits_descent_all_element_damage_boost():
    cd, kit = _kit()
    sim = _Sim()
    _cast(kit, "summon_fire", sim)
    share = cd.vals(SID["SDESCENT"], kit.levels[SID["SDESCENT"]])[0] / 100.0
    eunify = cd.vals(SID["EUNIFY"], kit.levels[SID["EUNIFY"]])[0] / 100.0
    descent = sim.buffs["spirit_descent"]
    assert descent.until == pytest.approx(10.0) and share >= 0.053
    assert descent.stats == {"elem_amp": pytest.approx(share), "crit_dmg": pytest.approx(0.5 * eunify)}


def test_elemental_fusion_doubles_during_spirits_descent():
    _cd, kit = _kit(specs={SID["FUSION"]: (2,)})
    sim = _Sim()
    _cast(kit, "elemental_fusion", sim)
    assert [(h.mult, h.element) for h in sim.hits] == [(1.0, "fire"), (1.0, "fire")]
    assert sim.hits[1].flat == pytest.approx(sim.hits[0].flat * 0.216)   # its delayed damage, 10 % less
    sim = _Sim()
    sim.buff("spirit_descent", 10.0)
    _cast(kit, "elemental_fusion", sim)
    assert [h.mult for h in sim.hits] == [2.0, 2.0]


def test_the_joint_attacks_are_the_spirit_presents():
    cd, kit = _kit(stigmas={SID["JDESTRUCT"]: 1})
    jv = cd.vals(SID["CURSE"], kit.levels[SID["CURSE"]])
    sim = _Sim()
    _cast(kit, "summon_fire", sim)
    _cast(kit, "jointstrike_curse", sim)
    curse, joint = (h for h in sim.hits if h.source.startswith("Jointstrike: Curse"))
    assert curse.element == "wind" and joint.element == "fire" and joint.flat == pytest.approx(jv[7][0])
    _cast(kit, "summon_water", sim)
    _cast(kit, "jdestruct", sim)
    dv = cd.vals(SID["JDESTRUCT"], 1)
    hit, joint = sim.hits[-2:]
    assert (hit.element, joint.element, joint.flat) == ("earth", "water", pytest.approx(dv[4][0]))   # Water's place


def test_spirit_revitalization_and_the_ancient_spirit():
    cd, kit = _kit(stigmas={SID["ANCIENT"]: 10})
    action = kit.actions["ancient_spirit"]
    assert action.cooldown == pytest.approx(cd.cd(SID["ANCIENT"], 10) - 30.0)     # its level-10 option since Season 2
    sim = _Sim(procs=True, actions=("ancient_spirit",))
    kit.hooks[0](sim, 0.0, {"tags": (), "source": "Cold Shock"})
    rv = cd.vals(SID["SREVITAL"], kit.levels[SID["SREVITAL"]])
    assert ("ancient_spirit", pytest.approx(rv[1]["ms"] / 1000.0)) in sim.cuts
    sim = _Sim()
    _cast(kit, "ancient_spirit", sim)
    assert sim.buffs["spirit_descent"].until == pytest.approx(10.0)        # 30 s before Season 2
    assert sim.hits[0].element == "earth"
    _cast(kit, "jointstrike_curse", sim)                                   # it joins while it stays
    assert sim.hits[-1].element == "earth" and sim.hits[-1].source == "Jointstrike: Curse (Spirit)"


def test_assault_terror_ignores_cooldown_reduction_and_is_faster():
    _cd, kit = _kit(stigmas={SID["ATERROR"]: 5})
    action = kit.actions["aterror"]
    assert (action.affected_by_cdr, action.skill_speed) == (False, 0.5)


def test_in_a_boss_fight_spirits_descent_stays_up_and_fusion_doubles():
    result = simulate(typical_build("spiritmaster"), SCENARIOS["boss"](SCENARIO))
    assert result.uptime["spirit_descent"] > 0.9 and 0.2 < result.uptime["spirit_haste"] < 0.35
    assert 5 <= result.casts["dimensional_control"] <= 7
