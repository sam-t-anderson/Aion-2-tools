"""The Templar on Season 2 (the 16 December 2026 update, 0.2.522).

Judgment is pressed up to three times a cooldown (five with its level-16 option), on the patch notes' 7 s cooldown, in
the 5 s window Shield Smite and Doom Shield open, both also resetting its cooldown; Warding Strike and Shield Rush
trigger it no more. Its options add damage on consecutive presses, +30 % skill Critical Hit and Power of Judgment.
Punishment is an instant press; Punishing Strike deals about 10 % less; Vicious Strike's option takes 1 s off Warding
Strike's cooldown (2 s before); Assault Fury takes no cooldown reduction and casts 50 % faster.
"""
import json
from types import SimpleNamespace

import pytest

from aion2calc.kit import defensives as D
from aion2calc.kit import game_patches, templar
from aion2calc.kit.base import ClassData
from aion2calc.paths import PKG_DATA
from aion2calc.run import prepare, simulate
from aion2calc.scenarios import SCENARIOS, typical_build

SID = templar.SID


class _Sim:
    """A fight's clock, kit state, buffs, debuffs, hits, cooldown resets and cuts, for a kit's casts on their own."""

    def __init__(self):
        self.t, self.kit_state, self.buffs, self.debuffs, self.hits = 0.0, {}, {}, {}, []
        self.resets, self.cuts, self.chain, self.mp = [], [], {}, 0.0
        self.base = SimpleNamespace(flat_add=0.0, crit_stat=1000.0, combat_speed=0.0)
        self.cfg = SimpleNamespace(chain_window=3.0)

    def hit(self, source, flat, coef, **kwargs):
        if not source.endswith("(woven)"):
            self.hits.append((source, kwargs.get("mult", 1.0), kwargs.get("mods"), kwargs.get("tags", ())))

    def buff(self, name, duration, stats=None, t=None):
        self.buffs[name] = (self.t + duration, dict(stats or {}))

    def debuff(self, name, duration, stats=None, t=None):
        self.debuffs[name] = (self.t + duration, dict(stats or {}))

    def has_buff(self, name, t=None):
        return name in self.buffs and self.buffs[name][0] > self.t

    def stat_mods(self, t):
        return {}

    def reset_cd(self, group):
        self.resets.append(group)

    def reduce_cd(self, group, seconds):
        self.cuts.append((group, seconds))

    def gain_mp(self, amount):
        self.mp += amount

    def dot(self, *args, **kwargs):
        pass

    def proc(self, key, chance, icd, t):
        return True


def _kit(stigmas=None, specs=None):
    cd = ClassData("templar")
    build = typical_build("templar")
    build.stigmas = dict(stigmas or {})
    build.specs = {}
    for sid, chosen in (specs or {}).items():
        build.sp[sid], build.bonus[sid] = 10, 6
        build.specs[sid] = tuple(sid + 10 * n for n in chosen)
    return cd, prepare(build, SCENARIOS["boss"]("templar_l45_global_median"))[2]


def _cast(kit, key, sim):
    kit.actions[key].on_cast(sim, kit.actions[key])


def test_the_bundled_class_data_is_season_2s():
    raw = json.loads((PKG_DATA / "global" / "classes" / "templar.json").read_text(encoding="utf-8"))
    assert raw["season"] == 2 and "templar" not in game_patches.BEFORE_SEASON_2
    cd = ClassData("templar")
    assert not any(cd.skills[SID["JUDG"]]["cd"]) and "up to 3 consecutive times" in cd.skills[SID["JUDG"]]["tip"]
    assert set(cd.skills[SID["SMITE"]]["cd"]) == {7} and set(cd.skills[SID["WARD"]]["cd"]) == {45}
    punishment = cd.vals(SID["PUNISH"], 1)
    assert punishment[0] == punishment[1] and "Charge" not in cd.skills[SID["PUNISH"]]["tip"]
    assert cd.budget(45)["slots"] == 6                                 # the patch layer opens the fifth and sixth


def test_judgment_takes_three_presses_a_cooldown_and_five_with_its_option():
    _cd, kit = _kit()
    judgment = kit.actions["judgment"]
    assert (judgment.cooldown, judgment.uses, judgment.requires) == (templar.ASSUME["judgment_cooldown"], 3, ("judgment",))
    assert templar.ASSUME["judgment_cooldown"] == 7.0                   # the patch notes: 5 s to 7 s
    _cd, kit = _kit(specs={SID["JUDG"]: (5,)})
    assert kit.actions["judgment"].uses == 5


def test_shield_smite_and_doom_shield_open_judgment_and_reset_it_and_the_others_no_more():
    _cd, kit = _kit(stigmas={SID["DOOM"]: 6})
    for key in ("shield_smite", "doom"):
        sim = _Sim()
        _cast(kit, key, sim)
        assert sim.buffs["judgment"][0] == pytest.approx(5.0) and sim.resets[0] == "judgment", key
    for key in ("warding_strike", "shield_rush"):
        sim = _Sim()
        _cast(kit, key, sim)
        assert "judgment" not in sim.buffs and sim.resets == [], key


def test_consecutive_judgments_hit_harder_and_three_grant_power_of_judgment():
    _cd, kit = _kit(specs={SID["JUDG"]: (3, 4, 5)})
    sim = _Sim()
    for _ in range(5):
        _cast(kit, "judgment", sim)
        sim.t += 0.6
    assert [h[1] for h in sim.hits] == pytest.approx([1.0, 1.25, 1.5, 1.75, 2.0])    # 25-100 %
    assert all(h[2] == {"crit": pytest.approx(300.0)} and "crit" not in h[3] for h in sim.hits)   # +30 %, not certain
    until, stats = sim.buffs["power_of_judgment"]
    assert until == pytest.approx(1.2 + 10.0) and stats == {"attack_pct": 0.20, "front_amp": 0.10}   # at the third
    sim.t += 3.5                                                          # past the 3 s window: the count starts again
    _cast(kit, "judgment", sim)
    assert sim.hits[-1][1] == 1.0
    _cast(kit, "shield_smite", sim)                                       # a reset starts the count again too
    _cast(kit, "judgment", sim)
    assert sim.hits[-1][1] == 1.0


def test_punishment_is_an_instant_press_and_its_option_multi_hit():
    _cd, kit = _kit(specs={SID["PUNISH"]: (3,)})
    action = kit.actions["punishment"]
    assert not action.requires_charge and action.cast == templar.TIMING["punishment"] == pytest.approx(0.61)
    assert action.skill_speed == 0.0
    sim = _Sim()
    _cast(kit, "punishment", sim)
    assert sim.hits[0][2] == {"multihit": 0.5} and "executor" in sim.buffs


def test_punishing_strike_vicious_strike_and_assault_fury():
    assert templar.ASSUME["punishing_frac"] == pytest.approx(1.05)        # 1.17 measured, less the notes' 10 %
    _cd, kit = _kit(stigmas={SID["AFURY"]: 5}, specs={SID["VIC"]: (4,)})
    sim = _Sim()
    _cast(kit, "vicious_strike", sim)
    assert sim.cuts == [("warding_strike", 1.0)]                          # -1 s (-2 s before Season 2)
    assert (kit.actions["afury"].affected_by_cdr, kit.actions["afury"].skill_speed) == (False, 0.5)


def test_warding_strikes_pvp_damage_tolerance_reads_at_its_season_2_place():
    build = typical_build("templar")
    rows = [r for r in D.defensives("templar", build, 180.0).rows if r["effect"] == "Warding Strike: Warding"]
    assert rows and rows[0]["value"] == pytest.approx(0.10)              # "PvP Damage Tolerance by {6}%": 10 %


def test_doom_shield_waits_for_a_judgment_windows_last_press():
    """Doom Shield's reset gives a fresh set of Judgment presses, so it waits while a window still has presses left:
    pressed in the middle of a Shield Smite window it would throw the rest away (5 of 89 Judgments in a 180 s boss
    fight of the typical build with Doom Shield)."""
    _cd, kit = _kit(stigmas={SID["DOOM"]: 6})
    assert kit.actions["doom"].requires == ("!judgment_open",)
    sim = _Sim()
    _cast(kit, "shield_smite", sim)
    assert sim.has_buff("judgment_open")
    for _ in range(2):
        _cast(kit, "judgment", sim)
    assert sim.has_buff("judgment_open")
    _cast(kit, "judgment", sim)                                           # the third: the window's presses are spent
    assert not sim.has_buff("judgment_open") and sim.has_buff("judgment")


def test_in_a_boss_fight_judgment_comes_about_three_a_window():
    build = typical_build("templar")
    build.stigmas[SID["DOOM"]] = 6
    result = simulate(build, SCENARIOS["boss"]("templar_l45_global_median"))
    windows = result.casts["shield_smite"] + result.casts["doom"]
    assert 2.8 * windows <= result.casts["judgment"] <= 3 * windows
