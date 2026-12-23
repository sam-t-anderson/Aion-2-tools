"""The Sorcerer on Season 2 (the 16 December 2026 update, 0.2.527).

Hellfire grants Overheated for 7 s on use, and a Hellfire pressed while it is up deals 150 % more and removes it (a
Season 2 recording, 0.2.547: every press landed in its own Overheated until then); Bittercold Wind is a 1 s summon of 20 hits that together deal its tooltip's value; Winter's Shackles' level-8
option grants Winter's Fragments and Winter's Illusion deals 150 % more to a target with Frost; Glacial Smite deals
extra Water damage to a target with Frost; Cold Snap also strikes a target with Frostbite; Grace of Enhancement,
Vitality Evaporation, Lumiel's Space and The Depths deal Fire damage; Enhanced Embers deals 20 % more; Assault
Bombardment takes no cooldown reduction and casts 50 % faster.
"""
import json
from types import SimpleNamespace

import pytest

from aion2calc.kit import game_patches, sorcerer
from aion2calc.kit.base import ClassData
from aion2calc.paths import PKG_DATA
from aion2calc.run import prepare, simulate
from aion2calc.scenarios import SCENARIOS, typical_build

SID = sorcerer.SID
SCENARIO = "sorcerer_l45_global_median"


class _Sim:
    """A fight's clock, buffs, debuffs, hits, procs and cooldown cuts, for a kit's casts and hook on their own."""

    def __init__(self, procs=False):
        self.t, self.kit_state, self.buffs, self.debuffs, self.hits, self.dots = 0.0, {}, {}, {}, [], []
        self.cuts, self.resets, self.procs, self.chain, self.mp = [], [], [], {}, 2000.0
        self.proc_result = procs
        self.base = SimpleNamespace(flat_add=0.0, crit_stat=1000.0, combat_speed=0.0, mp_max=4000.0)
        self.cfg = SimpleNamespace(chain_window=3.0, duration=180.0)
        self.target = SimpleNamespace(hp_pct=lambda t, duration: 1.0, aoe_targets=1)

    def hit(self, source, flat, coef, **kwargs):
        if not source.endswith("(woven)"):
            self.hits.append(SimpleNamespace(source=source, flat=flat, coef=coef, mult=kwargs.get("mult", 1.0),
                                             n=kwargs.get("n", 1), spread=kwargs.get("spread", 0.0),
                                             tags=kwargs.get("tags", ()), element=kwargs.get("element")))

    def dot(self, *args, **kwargs):
        self.dots.append((args, kwargs))

    def buff(self, name, duration, stats=None, t=None):
        self.buffs[name] = ((self.t if t is None else t) + duration, dict(stats or {}))

    def debuff(self, name, duration, stats=None, t=None):
        self.debuffs[name] = ((self.t if t is None else t) + duration, dict(stats or {}))

    def has_buff(self, name, t=None):
        return name in self.buffs and self.buffs[name][0] > (self.t if t is None else t)

    def has_debuff(self, name, t=None):
        return name in self.debuffs and self.debuffs[name][0] > (self.t if t is None else t)

    def stat_mods(self, t):
        return {}

    def reduce_cd(self, group, seconds):
        self.cuts.append((group, seconds))

    def reset_cd(self, group):
        self.resets.append(group)

    def gain_mp(self, amount):
        self.mp += amount

    def proc(self, key, chance, icd, t):
        self.procs.append((key, chance, icd))
        return self.proc_result


def _kit(stigmas=None, specs=None):
    cd = ClassData("sorcerer")
    build = typical_build("sorcerer")
    build.stigmas = dict(stigmas or {})
    build.specs = {}
    for sid, chosen in (specs or {}).items():
        build.sp[sid], build.bonus[sid] = 10, 6
        build.specs[sid] = tuple(sid + 10 * n for n in chosen)
    return cd, prepare(build, SCENARIOS["boss"](SCENARIO))[2]


def _cast(kit, key, sim):
    kit.actions[key].on_cast(sim, kit.actions[key])
    return sim.hits[-1] if sim.hits else None


def test_the_bundled_class_data_is_season_2s():
    raw = json.loads((PKG_DATA / "global" / "classes" / "sorcerer.json").read_text(encoding="utf-8"))
    assert raw["season"] == 2 and "sorcerer" not in game_patches.BEFORE_SEASON_2
    cd = ClassData("sorcerer")
    assert "grants Overheated to the caster" in cd.skills[SID["HF"]]["tip"]
    assert "lasting for 1s" in cd.skills[SID["BW"]]["tip"] and set(cd.skills[SID["BW"]]["cd"]) == {20}
    assert "Slow or Frostbite" in cd.skills[SID["COLD_SNAP"]]["tip"]
    assert "extra Water damage to Frozen targets" in cd.skills[SID["GLACIAL"]]["tip"]
    assert cd.budget(45)["slots"] == 6                                 # the patch layer opens the fifth and sixth


def test_only_a_hellfire_pressed_in_an_earlier_ones_overheated_deals_more_and_removes_it():
    """A Season 2 Sorcerer's 73 recorded presses (0.2.547): a press without Overheated grants it for 7 s and lands at
    its base; one within those 7 s hits 2.6 times as hard and grants none, so the next lands at its base again. The
    kit took every press to land in the Overheated its own use grants."""
    _cd, kit = _kit()
    assert sorcerer.ASSUME["hellfire_heat"] == 2.5                       # "Increases damage by 150%"
    sim = _Sim()
    hit = _cast(kit, "hellfire_c1", sim)
    assert (hit.mult, hit.element) == (1.0, "fire") and sim.buffs["overheated"][0] == pytest.approx(7.0)
    sim.t = 6.0                                                          # within the 7 s: boosted, and it goes
    assert _cast(kit, "hellfire_c3", sim).mult == 2.5 and not sim.has_buff("overheated")
    sim.t = 12.0                                                         # 6 s on, but none is up: base, and a new one
    assert _cast(kit, "hellfire_c3", sim).mult == 1.0 and sim.buffs["overheated"][0] == pytest.approx(19.0)
    sim.t = 19.5                                                         # 7.5 s on: it ran out
    assert _cast(kit, "hellfire_c1", sim).mult == 1.0 and sim.has_buff("overheated")


def test_bittercold_wind_is_twenty_hits_in_a_second_dealing_the_tooltip_together():
    cd, kit = _kit()
    sim = _Sim()
    hit = _cast(kit, "bittercold_wind", sim)
    flat, coef = cd.vals(SID["BW"], kit.levels[SID["BW"]])[0]
    assert (hit.n, hit.spread, hit.mult, hit.element) == (20, 1.0, 1.0, "water")
    assert (hit.flat, hit.coef) == (pytest.approx(flat), pytest.approx(coef / 100.0))      # the total, not a hit's
    assert sim.cuts == []
    _cd, kit = _kit(specs={SID["BW"]: (1, 4, 5)})
    sim = _Sim()
    hit = _cast(kit, "bittercold_wind", sim)
    assert hit.mult == pytest.approx(1.2) and "crit" in hit.tags         # +20 % on one target; a Critical Hit
    assert sim.cuts == [("frost", 20.0)]                                  # -20 s Frost on use (1 s a hit before)


def test_winters_fragments_and_winters_illusion_on_a_target_with_frost():
    _cd, kit = _kit(specs={SID["SHACK"]: (3, 4)})
    sim = _Sim()
    _cast(kit, "winters_shackles", sim)
    shackles, illusion = sim.hits
    assert illusion.mult == 1.0 and illusion.flat == pytest.approx(shackles.flat * sorcerer.ASSUME["chain_followup_frac"])
    assert sim.buffs["winters_fragment"] == (pytest.approx(10.0), {"amp": 0.07, "water_amp": 0.07})
    sim = _Sim()
    sim.debuff("frost", 3.0)
    _cast(kit, "winters_shackles", sim)
    assert sim.hits[1].flat == pytest.approx(sim.hits[0].flat * sorcerer.ASSUME["chain_followup_frac"] * 2.5)


def test_glacial_smite_deals_its_extra_water_damage_to_a_target_with_frost():
    cd, kit = _kit(stigmas={SID["GLACIAL"]: 1})
    sim = _Sim()
    _cast(kit, "glacial_smite", sim)
    assert [h.source for h in sim.hits] == ["Glacial Smite"]
    sim.debuff("frost", 3.0)
    _cast(kit, "glacial_smite", sim)
    extra = cd.vals(SID["GLACIAL"], 1)[2]
    assert sim.hits[-1].source == "Glacial Smite (Frost)" and sim.hits[-1].flat == pytest.approx(extra[0])


def test_the_hook_cold_snap_on_frostbite_and_the_fire_passives():
    cd, kit = _kit(stigmas={SID["FIRE_WALL"]: 5})
    hook, sim = kit.hooks[0], _Sim(procs=True)
    sim.debuff("frostbite", 10.0)
    sim.debuff("embers", 10.0)
    hook(sim, 0.0, {"tags": (), "element": "water", "source": "Ice Chain"})
    by = {h.source: h for h in sim.hits}
    assert "Cold Snap" in by and by["Cold Snap"].element == "water"      # Frostbite, no Slow
    icd = next(i for key, _c, i in sim.procs if key == "cold_snap")
    assert icd == pytest.approx(1.0)                                      # its cooldown, not Chill's 5 s
    assert by["Grace of Enhancement"].element == by["Vitality Evaporation"].element == "fire"
    assert by["Fire Wall"].mult == pytest.approx(1.2)                     # Enhanced Embers, 20 % more


def test_lumiels_space_deals_fire_and_assault_bombardment_ignores_cooldown_reduction():
    _cd, kit = _kit(stigmas={SID["LUMIEL"]: 10, SID["ASSAULT"]: 1})
    sim = _Sim()
    _cast(kit, "lumiels_space", sim)
    assert [(h.source, h.element) for h in sim.hits] == [("Lumiel's Space", "fire"), ("The Depths", "fire")]
    action = kit.actions["assault_bombardment"]
    assert (action.affected_by_cdr, action.skill_speed, action.element) == (False, 0.5, None)


def test_in_a_boss_fight_bittercold_wind_and_hellfire_carry_their_season_2_weight():
    result = simulate(typical_build("sorcerer"), SCENARIOS["boss"](SCENARIO))
    total = sum(result.damage_by.values())
    assert 0.10 < result.damage_by["Bittercold Wind"] / total < 0.30
    assert result.uptime["overheated"] > 0 and result.casts["bittercold_wind"] >= 8
