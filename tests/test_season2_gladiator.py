"""The Gladiator on Season 2 (the 16 December 2026 update, 0.2.521).

Season 2 gave the Gladiator Furor (the patch notes' "Frenzy"): Mocking Blade, Rush Strike, Ruinous Blow and Rage Burst
grant it, each stack +20 % PvE Damage Boost and +3 % Front Attack Damage Boost, up to two, and Overhead Slam, its
cooldown removed and its damage halved, is usable on a boss only while it lasts. Ruinous Blow lost Prepare for Battle,
Mocking Blade and Aerial Snare restore MP instead of costing it, and several specializations changed.
"""
import json
from types import SimpleNamespace

import pytest

from aion2calc.kit import game_patches
from aion2calc.kit.base import ClassData
from aion2calc.kit.gladiator import ASSUME
from aion2calc.paths import PKG_DATA
from aion2calc.run import prepare, simulate
from aion2calc.scenarios import SCENARIOS, typical_build

KEEN, REND, MOCK, OVER, RUSH, AERIAL, RUIN, RAGE, ASSAULT = (
    11020000, 11010000, 11290000, 11170000, 11360000, 11300000, 11100000, 11390000, 11700000)


class _Sim:
    """A fight's clock, kit state, buffs, debuffs, hits, cooldown cuts and MP, for a kit's casts on their own."""

    def __init__(self):
        self.t, self.kit_state, self.buffs, self.debuffs, self.hits = 0.0, {}, {}, {}, []
        self.mp, self.chain, self.cuts = 0.0, {}, []
        self.base = SimpleNamespace(flat_add=0.0, crit_stat=1000.0, combat_speed=0.0)
        self.cfg = SimpleNamespace(chain_window=3.0)

    def hit(self, source, flat, coef, **kwargs):
        if not source.endswith("(woven)"):
            self.hits.append((source, flat, coef, kwargs.get("mult", 1.0), kwargs.get("mods")))

    def buff(self, name, duration, stats=None, t=None):
        self.buffs[name] = (self.t + duration, dict(stats or {}))

    def debuff(self, name, duration, stats=None, t=None):
        self.debuffs[name] = (self.t + duration, dict(stats or {}))

    def has_buff(self, name, t=None):
        return name in self.buffs and self.buffs[name][0] > self.t

    def stat_mods(self, t):
        return {}

    def reduce_cd(self, group, seconds):
        self.cuts.append((group, seconds))

    def gain_mp(self, amount):
        self.mp += amount

    def proc(self, key, chance, icd, t):
        return True


def _kit(stigmas=None, specs=None):
    cd = ClassData("gladiator")
    build = typical_build("gladiator")
    build.stigmas = dict(stigmas or {})
    build.specs = {}
    for sid, chosen in (specs or {}).items():
        build.sp[sid], build.bonus[sid] = 10, 6
        build.specs[sid] = tuple(sid + 10 * n for n in chosen)
    return cd, prepare(build, SCENARIOS["boss"]("gladiator_l45_global_median"))[2]


def _cast(kit, key, sim):
    kit.actions[key].on_cast(sim, kit.actions[key])


def test_the_bundled_class_data_is_season_2s():
    raw = json.loads((PKG_DATA / "global" / "classes" / "gladiator.json").read_text(encoding="utf-8"))
    assert raw["season"] == 2 and "gladiator" not in game_patches.BEFORE_SEASON_2
    cd = ClassData("gladiator")
    assert not any(cd.skills[OVER]["cd"]) and set(cd.skills[RUIN]["cd"]) == {40}    # Overhead Slam has no cooldown
    assert set(cd.skills[MOCK]["mp"]) == {0} and set(cd.skills[REND]["mp"]) == {50}
    assert "Furor" in cd.skills[RUIN]["tip"] and "Prepare for Battle" not in cd.skills[RUIN]["tip"]
    assert cd.budget(45)["slots"] == 6                                 # the patch layer opens the fifth and sixth


def test_four_skills_grant_furor_as_their_tooltips_say():
    _cd, kit = _kit(stigmas={RAGE: 5})
    for key, seconds in (("mocking_blade", 5.0), ("rush_strike", 5.0), ("ruinous_blow", 10.0), ("rage", 5.0)):
        sim = _Sim()
        _cast(kit, key, sim)
        assert sim.buffs["furor"] == (pytest.approx(seconds), {"amp": pytest.approx(0.20), "front_amp": pytest.approx(0.03)})


def test_furor_stacks_to_two_and_a_shorter_grant_keeps_the_longer_time():
    _cd, kit = _kit()
    sim = _Sim()
    _cast(kit, "ruinous_blow", sim)                                     # 10 s
    sim.t = 2.0
    _cast(kit, "rush_strike", sim)                                      # 5 s, and a second stack
    assert sim.buffs["furor"] == (pytest.approx(10.0), {"amp": pytest.approx(0.40), "front_amp": pytest.approx(0.06)})
    _cast(kit, "mocking_blade", sim)
    assert sim.buffs["furor"][1] == {"amp": pytest.approx(0.40), "front_amp": pytest.approx(0.06)}     # two at most
    sim.t = 10.0
    assert not sim.has_buff("furor")
    _cast(kit, "rush_strike", sim)
    assert sim.buffs["furor"] == (pytest.approx(15.0), {"amp": pytest.approx(0.20), "front_amp": pytest.approx(0.03)})


def test_overhead_slam_has_no_cooldown_but_its_measured_cycle_and_needs_furor():
    _cd, kit = _kit()
    assert kit.actions["overhead_slam"].requires == ("furor",)
    assert kit.actions["overhead_slam"].cooldown == ASSUME["overhead_spam_cd"] == 1.0
    scenario = SCENARIOS["boss"]("gladiator_l45_global_median")
    build = typical_build("gladiator")
    alone = simulate(build, scenario, policy=["overhead_slam", "keen_strike"])
    assert alone.casts.get("overhead_slam", 0) == 0                    # nothing grants Furor
    with_furor = simulate(build, scenario, policy=["ruinous_blow", "rush_strike", "overhead_slam", "keen_strike"])
    assert with_furor.casts["overhead_slam"] > 0


def test_overhead_slams_options_add_skill_critical_hit_and_extra_damage_on_two_furor_stacks():
    _cd, kit = _kit(specs={OVER: (3, 4, 5)})
    sim = _Sim()
    _cast(kit, "ruinous_blow", sim)
    _cast(kit, "overhead_slam", sim)
    (_, _, _, mult, mods), (name, _, _, chained, chained_mods) = sim.hits[-2:]
    assert name == "Upward Strike" and mult == chained == 1.0
    assert mods == chained_mods == {"crit": pytest.approx(300.0)}       # 30 % more Critical Hit, not a certain crit
    _cast(kit, "rush_strike", sim)                                      # a second stack
    _cast(kit, "overhead_slam", sim)
    assert [h[3] for h in sim.hits[-2:]] == [pytest.approx(1.0 + ASSUME["extra_damage_frac"])] * 2


def test_ruinous_blow_lost_prepare_for_battle_and_its_option_gives_a_second_press():
    _cd, plain = _kit()
    _cd, kit = _kit(specs={RUIN: (3,), REND: (5,), KEEN: (4,)})
    assert plain.actions["ruinous_blow"].uses == 1 and kit.actions["ruinous_blow"].uses == 2
    sim = _Sim()
    _cast(kit, "ruinous_blow", sim)
    assert "furor" in sim.buffs and "prepare_for_battle" not in sim.buffs
    _cast(kit, "rending_blow", sim)                                     # Lv 16: -1 s Ruinous Blow's cooldown
    _cast(kit, "keen_strike", sim)                                      # Lv 12: -1 s Aerial Snare's (Ruinous Blow's before)
    assert sim.cuts == [("ruinous_blow", 1.0), ("aerial_snare", 1.0)]


def test_mocking_blade_and_aerial_snare_restore_mp():
    _cd, kit = _kit()
    assert kit.actions["mocking_blade"].mp == kit.actions["aerial_snare"].mp == 0
    sim = _Sim()
    _cast(kit, "mocking_blade", sim)
    assert sim.mp == 100
    _cast(kit, "aerial_snare", sim)
    assert sim.mp == 250


def test_rage_burst_cuts_pve_damage_tolerance_at_level_20_and_grants_furor():
    _cd, kit = _kit(stigmas={RAGE: 20})
    sim = _Sim()
    _cast(kit, "rage", sim)
    assert sim.buffs["rage_burst"] == (pytest.approx(10.0), {"amp": pytest.approx(0.10)})
    assert sim.debuffs["wounded"] == (pytest.approx(20.0), {"tol_red": 0.10}) and "furor" in sim.buffs
    _cd, kit = _kit(stigmas={RAGE: 15})
    sim = _Sim()
    _cast(kit, "rage", sim)
    assert "wounded" not in sim.debuffs and sim.buffs["rage_burst"][1] == {"amp": pytest.approx(0.10)}  # +10 % before


def test_assault_strike_ignores_cooldown_reduction_and_is_faster():
    _cd, kit = _kit(stigmas={ASSAULT: 5})
    assert (kit.actions["assault"].affected_by_cdr, kit.actions["assault"].skill_speed) == (False, 0.5)


def test_smashing_blow_follows_rending_blows_tooltip():
    cd, kit = _kit()
    sim = _Sim()
    _cast(kit, "basic_combo", sim)
    f, c = cd.vals(REND, kit.levels[REND])[0]
    assert sim.hits[-1][:3] == ("Smashing Blow", pytest.approx(f * ASSUME["smashing_frac"]),
                                pytest.approx(c / 100 * ASSUME["smashing_frac"]))


def test_rush_strike_and_mocking_blade_wait_for_furors_last_second():
    _cd, kit = _kit()
    assert kit.actions["rush_strike"].requires == kit.actions["mocking_blade"].requires == ("!furor_held",)
    sim = _Sim()
    _cast(kit, "ruinous_blow", sim)
    assert sim.buffs["furor_held"][0] == pytest.approx(10.0 - ASSUME["furor_refresh"])
    result = simulate(typical_build("gladiator"), SCENARIOS["boss"]("gladiator_l45_global_median"))
    assert result.uptime["furor"] > 0.7


@pytest.mark.parametrize("level, seconds", [(1, 10.0), (10, 14.5), (12, 15.5), (20, 20.0)])
def test_zikels_blessing_and_lunge_stance_last_their_tooltips_time(level, seconds):
    """+20 % Attack and +20 % Combat Speed for 10 s at stigma level 1 to 20 s at 20, as the tooltips say (a fixed 20 s
    before 0.2.533); Zikel's Blessing's level-10 PvE Damage Boost and level-15 Multi-Hits come with it."""
    ZIKEL, LUNGE = 11250000, 11400000
    _cd, kit = _kit(stigmas={ZIKEL: level, LUNGE: level})
    sim = _Sim()
    _cast(kit, "zikel", sim)
    _cast(kit, "lunge", sim)
    until, stats = sim.buffs["zikel"]
    assert until == pytest.approx(seconds) and stats["attack_pct"] == pytest.approx(0.20)
    assert ("amp" in stats) == (level >= 10)
    assert ("zikel_multihit" in sim.buffs) == (level >= 15)
    assert sim.buffs["lunge"] == (pytest.approx(seconds), {"combat_speed": pytest.approx(0.20)})
