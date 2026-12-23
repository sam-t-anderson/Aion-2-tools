"""The Ranger on Season 2 (the 16 December 2026 update, 0.2.525).

Precision adds 5 % All Element Damage Boost. Burst Arrow is usable while Precision is up (on a Slowed or Rooted target
before) and grants Inspiration, +20 % All Element Damage Boost for 5 s (7 s with its level-16 option), in which
Explosive Arrow hits 50 % harder (100 % from stigma level 10) and opens Arrow Scattershot for 3 s outside a stagger.
Each Arrow Scattershot hit adds a Barrage stack, +1 % All Element Damage Boost for 5 s, up to 10. The arrows are the
Wind, Fire and Earth damage their tooltips name. Bow of Blessing's cooldown is 60 s; Vaizel's Authority from stigma
level 15 multiplies Hunter's Resolve (Hunter's Soul before); Assault Smite takes no cooldown reduction and is faster;
Ambush Kick's stigma-level-10 shield is a second of Stealth.
"""
import json
from types import SimpleNamespace

import pytest

from aion2calc.kit import defensives as D
from aion2calc.kit import game_patches, ranger
from aion2calc.kit.base import ClassData
from aion2calc.kit.common import ms
from aion2calc.opt.macro import MacroPolicy
from aion2calc.paths import PKG_DATA
from aion2calc.run import prepare, simulate
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim

SID = ranger.SID
SCENARIO = "ranger_l45_global_median"


class _Sim:
    """A fight's clock, kit state, buffs, debuffs, hits and damage over time, and cooldown cuts, for a kit's casts on
    their own."""

    def __init__(self, remaining=0.0):
        self.t, self.kit_state, self.buffs, self.debuffs, self.hits, self.dots = 0.0, {}, {}, {}, [], []
        self.cuts, self.mp, self.remaining = [], 0.0, remaining
        self.base = SimpleNamespace(flat_add=0.0, crit_stat=1000.0, combat_speed=0.0)
        self.cfg = SimpleNamespace(chain_window=3.0)

    def hit(self, source, flat, coef, **kwargs):
        if not source.endswith("(woven)"):
            self.hits.append(SimpleNamespace(source=source, mult=kwargs.get("mult", 1.0), mods=kwargs.get("mods"),
                                             tags=kwargs.get("tags", ()), element=kwargs.get("element")))

    def dot(self, key, source, flat, coef, tick, duration, **kwargs):
        self.dots.append(SimpleNamespace(key=key, source=source, duration=duration, element=kwargs.get("element")))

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

    def remaining_cd(self, group):
        return self.remaining

    def gain_mp(self, amount):
        self.mp += amount

    def proc(self, key, chance, icd, t):
        return False


def _kit(stigmas=None, specs=None):
    cd = ClassData("ranger")
    build = typical_build("ranger")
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
    raw = json.loads((PKG_DATA / "global" / "classes" / "ranger.json").read_text(encoding="utf-8"))
    assert raw["season"] == 2 and "ranger" not in game_patches.BEFORE_SEASON_2
    cd = ClassData("ranger")
    assert "all Element Damage Boost by {4}%" in cd.skills[SID["MARK"]]["tip"]
    assert "while Precision is active" in cd.skills[SID["BURST"]]["tip"]
    assert "grants Barrage" in cd.skills[SID["SCATTER"]]["tip"]
    assert "while Inspiration is active" in cd.skills[SID["EXPLOSIVE"]]["tip"]
    assert set(cd.skills[SID["BOWBLESS"]]["cd"]) == {60}              # 90 s before (120 s before 25 November)
    assert cd.budget(45)["slots"] == 6                                 # the patch layer opens the fifth and sixth


def test_precision_adds_all_element_damage_boost():
    _cd, kit = _kit()
    sim = _Sim()
    assert _cast(kit, "marking_shot", sim).element == "wind"
    assert sim.buffs["precision"] == (pytest.approx(10.0), {"crit": 300.0, "elem_amp": pytest.approx(0.05)})
    _cd, kit = _kit(specs={SID["MARK"]: (1, 3)})
    sim = _Sim()
    _cast(kit, "marking_shot", sim)
    until, stats = sim.buffs["precision"]
    assert until == pytest.approx(15.0) and stats["perfect"] == pytest.approx(0.10)


def test_burst_arrow_needs_precision_and_grants_inspiration():
    _cd, kit = _kit()
    assert kit.actions["burst_arrow"].requires == ("precision",)       # a Slowed or Rooted target before
    sim = _Sim()
    hit = _cast(kit, "burst_arrow", sim)
    assert (hit.mult, hit.element) == (1.0, "wind")
    assert sim.buffs["inspiration"] == (pytest.approx(5.0), {"elem_amp": pytest.approx(0.20)})
    _cd, kit = _kit(specs={SID["BURST"]: (2, 4, 5)})
    sim = _Sim()
    hit = _cast(kit, "burst_arrow", sim)
    assert hit.mult == pytest.approx(1.0 + ranger.ASSUME["extra_damage_frac"]) and hit.mods == {"multihit": 0.5}
    assert sim.buffs["inspiration"][0] == pytest.approx(7.0)            # +2 s with its level-16 option


def test_explosive_arrow_waits_for_inspiration_hits_harder_in_it_and_opens_arrow_scattershot():
    cd, kit = _kit(stigmas={SID["EXPLOSIVE"]: 1})
    action = kit.actions["explosive"]
    assert action.requires == ("inspiration",) and action.cooldown == pytest.approx(cd.cd(SID["EXPLOSIVE"], 1))
    sim = _Sim()
    assert _cast(kit, "explosive", sim).mult == 1.0 and "scattershot_window" not in sim.buffs
    sim.buff("inspiration", 5.0, {"elem_amp": 0.20})
    hit = _cast(kit, "explosive", sim)
    assert (hit.mult, hit.element) == (pytest.approx(1.5), "fire")
    assert sim.buffs["scattershot_window"][0] == pytest.approx(3.0) and sim.cuts == []

    cd, kit = _kit(stigmas={SID["EXPLOSIVE"]: 20})
    assert kit.actions["explosive"].cooldown == pytest.approx(cd.cd(SID["EXPLOSIVE"], 20) - 20.0)   # level 5
    sim = _Sim(remaining=24.0)
    sim.buff("inspiration", 5.0, {"elem_amp": 0.20})
    hit = _cast(kit, "explosive", sim)
    assert hit.mult == pytest.approx(2.0) and "crit" in hit.tags      # levels 10 and 15
    assert sim.cuts == [("explosive", pytest.approx(12.0))]            # level 20: half the cooldown left


def test_arrow_scattershots_window_press_spends_the_window():
    _cd, kit = _kit(stigmas={SID["EXPLOSIVE"]: 1})
    window, stagger = kit.actions["arrow_scattershot_window"], kit.actions["arrow_scattershot"]
    assert window.requires == ("scattershot_window",) and window.cooldown == 0.0
    assert stagger.requires == ("stagger",) and (window.name, window.cast) == (stagger.name, stagger.cast)
    assert window.chain_of == "arrow_scattershot"                      # the same skill on the same key
    sim = _Sim()
    sim.buff("scattershot_window", 3.0)
    hit = _cast(kit, "arrow_scattershot_window", sim)
    assert (hit.source, hit.element) == ("Arrow Scattershot", "wind") and not sim.has_buff("scattershot_window")
    _cd, kit = _kit()                                                   # no Explosive Arrow: no window to press in
    assert "arrow_scattershot_window" not in kit.actions


def test_arrow_scattershot_hits_stack_barrage_to_ten():
    _cd, kit = _kit()
    hook, sim = kit.hooks[0], _Sim()
    for i in range(12):
        hook(sim, 0.1 * i, {"source": "Arrow Scattershot", "tags": ()})
        n = min(10, i + 1)
        assert sim.buffs["barrage"] == (pytest.approx(0.1 * i + 5.0), {"elem_amp": pytest.approx(0.01 * n)})
    hook(sim, 1.2, {"source": "Snipe", "tags": ()})                     # another skill's hit adds none
    hook(sim, 1.2, {"source": "Arrow Scattershot", "tags": ("dot",)})
    assert sim.kit_state["barrage"] == (10, pytest.approx(6.1))
    hook(sim, 7.0, {"source": "Arrow Scattershot", "tags": ()})          # after it ran out: one stack again
    assert sim.buffs["barrage"][1] == {"elem_amp": pytest.approx(0.01)}


def test_drill_darts_bleed_and_snare_shots_slow_last_their_tooltips_times():
    _cd, kit = _kit()
    sim = _Sim()
    assert _cast(kit, "drill_dart", sim).element == "fire"
    assert (sim.dots[0].duration, sim.dots[0].element) == (pytest.approx(6.0), "fire")
    assert _cast(kit, "snare_shot", sim).element == "earth"
    assert sim.debuffs["slow"][0] == pytest.approx(3.0)                 # 5 s before Season 2
    _cd, kit = _kit(specs={SID["DRILL"]: (2,), SID["SNARE"]: (5,)})
    sim = _Sim()
    _cast(kit, "drill_dart", sim)
    _cast(kit, "snare_shot", sim)
    assert sim.dots[0].duration == pytest.approx(8.0) and sim.debuffs["slow"][0] == pytest.approx(5.0)


def test_vaizels_authority_and_bow_of_blessing_last_their_tooltips_time():
    cd, kit = _kit(stigmas={SID["VAIZEL"]: 15, SID["BOWBLESS"]: 12})
    sim = _Sim()
    _cast(kit, "vaizel", sim)
    _cast(kit, "bowbless", sim)
    hres = cd.vals(SID["HRESOLVE"], kit.levels[SID["HRESOLVE"]])[0] / 100.0
    assert sim.buffs["vaizel"] == (pytest.approx(ms(cd.vals(SID["VAIZEL"], 15)[1])),
                                   {"attack_pct": pytest.approx(0.20), "crit_dmg": pytest.approx(0.5 * hres)})
    assert sim.buffs["vaizel"][0] == pytest.approx(17.0) and hres > 0
    assert sim.buffs["bowbless"][0] == pytest.approx(ms(cd.vals(SID["BOWBLESS"], 12)[2])) == pytest.approx(15.5)
    assert kit.actions["bowbless"].cooldown == pytest.approx(60.0)


def test_assault_smite_ignores_cooldown_reduction_and_is_faster():
    _cd, kit = _kit(stigmas={SID["ASMITE"]: 5})
    action = kit.actions["asmite"]
    assert (action.affected_by_cdr, action.skill_speed) == (False, 0.5)
    sim = _Sim()
    assert _cast(kit, "asmite", sim).element == "wind" and sim.buffs["assault_smite"][1] == {"attack_pct": 0.20}


def test_ambush_kick_grants_no_shield_any_more():
    build = typical_build("ranger")
    build.stigmas = {SID["AKICK"]: 10}
    rows = D.defensives("ranger", build, 180.0).rows
    assert not any(r["skill_id"] == SID["AKICK"] for r in rows)
    assert "Stealth" in next(s["text"] for s in ClassData("ranger").skills[SID["AKICK"]]["specs"]
                             if s["id"] == SID["AKICK"] + 20)


def test_in_a_boss_fight_explosive_arrow_comes_in_inspiration_and_opens_one_window_press():
    build = typical_build("ranger")
    result = simulate(build, SCENARIOS["boss"](SCENARIO))
    explosive, window = result.casts["explosive"], result.casts["arrow_scattershot_window"]
    assert explosive >= 3 and explosive - 1 <= window <= explosive
    assert result.casts["burst_arrow"] >= 8


def test_a_macro_presses_the_window_with_arrow_scattershots_own_key():
    """The window press is Arrow Scattershot again: no macro line or hotbar key of its own, and the macro's Arrow
    Scattershot key presses it while the window is open (``Action.chain_of``)."""
    scenario = SCENARIOS["boss"](SCENARIO)
    _cd, _build, kit, stats = prepare(typical_build("ranger"), scenario)
    lines = [("burst_arrow", "explosive", "arrow_scattershot", "gale_arrow"), ("bowbless", "marking_shot", "tempest_shot"),
             ("drill_dart", "snare_shot", "suppressing_arrow"), ("explosion_trap", "supporting_fire", "griffon_arrow")]
    policy = MacroPolicy(["deadshot"], [tuple(k for k in line if k in kit.actions) for line in lines], fallback="snipe")
    result = Sim(stats.derived(), kit.actions, policy, scenario.target, scenario.config, hooks=kit.hooks,
                 cond_mods=kit.cond_mods).run()
    assert result.casts.get("arrow_scattershot_window", 0) >= result.casts["explosive"] - 1 >= 2
    assert result.casts["arrow_scattershot"] == 3                         # and a train in each stagger still
