"""The Cleric on Season 2 (the 16 December 2026 update, 0.2.529).

Condemnation is usable for 3 s after Chain of Torment and 2 s after Debilitating Mark, as their tooltips say (while
Chain of Torment's damage over time was on the target before). Its level-12 option is +300 skill Critical Hit (a
cooldown reset on a Critical Hit before) and its level-16 option removes its cooldown (a certain Multi-Hit before);
without that option Debilitating Mark waits until Condemnation's cooldown ends within the window it opens. Earth
Punishment's level-5 option halves its damage over time's interval (Condemnation crit on its targets before), Radiant
Benediction adds All Element Damage Boost for 10 s on a hit, and the attacks deal the Earth and Wind damage their
tooltips name. Debilitating Mark is 30 % faster; Assault Mark takes no cooldown reduction and is 50 % faster.
"""
import json
from types import SimpleNamespace

import pytest

from aion2calc.kit import game_patches
from aion2calc.kit.base import ClassData
from aion2calc.paths import PKG_DATA
from aion2calc.run import prepare, simulate
from aion2calc.scenarios import SCENARIOS, typical_build

SCENARIO = "cleric_l45_global_median"
RETRIB, JUDGMENT, BOLT, TORMENT, DMARK, CONDEMN = 17010000, 17040000, 17060000, 17070000, 17080000, 17350000
SCATTER, EPUNISH, ASSAULT, RADBEN = 17370000, 17400000, 17700000, 17800000


class _Sim:
    """A fight's clock, buffs, debuffs, hits, damage over time and Condemnation's cooldown, for a kit's casts on their
    own. Buffs keep the engine's shape (``until`` and ``stats``)."""

    def __init__(self, remaining=0.0, procs=False):
        self.t, self.buffs, self.debuffs, self.hits, self.dots, self.mp = 0.0, {}, {}, [], [], 0.0
        self.remaining, self.procs, self.kit_state = remaining, procs, {}
        self.base = SimpleNamespace(flat_add=0.0, crit_stat=1000.0, combat_speed=0.0)
        self.cfg = SimpleNamespace(chain_window=3.0)

    def hit(self, source, flat, coef, **kwargs):
        self.hits.append(SimpleNamespace(source=source, element=kwargs.get("element"), mods=kwargs.get("mods"),
                                         tags=kwargs.get("tags", ())))

    def dot(self, key, source, flat, coef, tick, duration, **kwargs):
        self.dots.append(SimpleNamespace(source=source, tick=tick, duration=duration, element=kwargs.get("element")))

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

    def remaining_cd(self, group):
        return self.remaining                  # the engine sets a press's cooldown before its on_cast runs

    def reduce_cd(self, group, seconds):
        pass

    def gain_mp(self, amount):
        self.mp += amount

    def proc(self, key, chance, icd, t):
        return self.procs


def _build(stigmas=None, specs=None):
    build = typical_build("cleric")
    if stigmas is not None:
        build.stigmas = dict(stigmas)
    build.specs = {}
    for sid, chosen in (specs or {}).items():
        build.sp[sid], build.bonus[sid] = 10, 6            # level 16: every option open
        build.specs[sid] = tuple(sid + 10 * n for n in chosen)
    return build


def _kit(stigmas=None, specs=None):
    return prepare(_build(stigmas, specs), SCENARIOS["boss"](SCENARIO))[2]


def _cast(kit, key, sim):
    kit.actions[key].on_cast(sim, kit.actions[key])
    return sim.hits[-1] if sim.hits else None


def test_the_bundled_class_data_is_season_2s():
    raw = json.loads((PKG_DATA / "global" / "classes" / "cleric.json").read_text(encoding="utf-8"))
    assert raw["season"] == 2 and not game_patches.BEFORE_SEASON_2            # the last class to move
    cd = ClassData("cleric")
    assert "[Condemnation] becomes available for 3s on skill use" in cd.skills[TORMENT]["tip"]
    assert "[Condemnation] becomes available for 2s on skill use" in cd.skills[DMARK]["tip"]
    assert "increases all Element Damage Boost for the caster" in cd.skills[RADBEN]["tip"]
    assert [s["text"] for s in cd.skills[CONDEMN]["specs"]][3:] == ["+300 skill Critical Hit", "Remove cooldown"]
    assert cd.skills[EPUNISH]["specs"][0]["text"] == "-50% Damage over Time intervals"
    assert (cd.vals(RADBEN, 1)[2], cd.vals(RADBEN, 10)[2]) == (pytest.approx(0.3), pytest.approx(3.0))


def test_condemnation_opens_for_the_time_its_two_skills_tooltips_say():
    kit = _kit()
    assert kit.actions["condemnation"].requires == ("condemnation_window",)      # ("torment",) before
    sim = _Sim()
    _cast(kit, "chain_of_torment", sim)
    assert sim.buffs["condemnation_window"].until == pytest.approx(3.0)
    sim.t = 0.5
    _cast(kit, "debilitating_mark", sim)                    # a shorter window leaves the longer one open
    assert sim.buffs["condemnation_window"].until == pytest.approx(3.0)
    sim.t = 2.0
    _cast(kit, "debilitating_mark", sim)
    assert sim.buffs["condemnation_window"].until == pytest.approx(4.0)


def test_condemnations_options_are_skill_critical_hit_and_no_cooldown():
    cd = ClassData("cleric")
    plain = _kit()
    hit = _cast(plain, "condemnation", _Sim())
    assert (hit.element, hit.mods, hit.tags) == ("earth", None, ())
    assert plain.actions["condemnation"].cooldown == pytest.approx(cd.cd(CONDEMN, 14)) == pytest.approx(3.0)
    both = _kit(specs={CONDEMN: (4, 5)})
    hit = _cast(both, "condemnation", _Sim())
    assert hit.mods == {"crit": 300.0} and hit.tags == ()              # no certain Multi-Hit any more
    assert both.actions["condemnation"].cooldown == 0.0


def test_debilitating_mark_waits_until_condemnation_is_back_within_its_window():
    kit = _kit()
    action = kit.actions["debilitating_mark"]
    assert action.requires == ("!condemnation_cooling",) and action.skill_speed == pytest.approx(0.3)
    sim = _Sim(remaining=3.0)                               # a Condemnation just pressed: 3 s to go
    _cast(kit, "condemnation", sim)
    assert sim.buffs["condemnation_cooling"].until == pytest.approx(1.0)      # its cooldown less the 2 s window
    sim = _Sim(remaining=1.5)                               # back within the window: no wait
    _cast(kit, "condemnation", sim)
    assert "condemnation_cooling" not in sim.buffs


@pytest.mark.parametrize("specs, per_opener", [({}, 1), ({CONDEMN: (4, 5)}, 3)])
def test_in_a_boss_fight_condemnation_comes_in_its_windows(specs, per_opener):
    result = simulate(_build(specs=specs), SCENARIOS["boss"](SCENARIO))
    openers = [(t, 3.0 if key == "chain_of_torment" else 2.0) for t, key in result.timeline
               if key in ("chain_of_torment", "debilitating_mark")]
    pressed = [t for t, key in result.timeline if key == "condemnation"]
    assert pressed and all(any(o <= t <= o + w + 1e-6 for o, w in openers) for t in pressed)
    # one Condemnation for each opener on its 3 s cooldown (the fight's last ones may end first; pressed as soon as
    # each skill is ready, half of Debilitating Mark's windows went unused), back to back without it
    assert len(pressed) >= per_opener * len(openers) - 2


def test_earth_punishment_ticks_every_half_second_from_level_5():
    for level, tick in ((4, 1.0), (5, 0.5)):
        sim = _Sim()
        hit = _cast(_kit(stigmas={EPUNISH: level}), "epunish", sim)
        assert (hit.element, sim.dots[0].element, sim.dots[0].tick) == ("earth", "earth", tick), level
        assert "crit" not in hit.tags


def test_radiant_benediction_adds_all_element_damage_boost_for_10_s_on_a_hit():
    kit = _kit()
    level = typical_build("cleric").effective_levels(ClassData("cleric"))[RADBEN]
    sim = _Sim(procs=True)
    sim.t = 4.0
    kit.hooks[0](sim, 4.0, {"tags": (), "source": "Condemnation"})
    assert sim.buffs["radiant_benediction"].until == pytest.approx(14.0)
    assert sim.buffs["radiant_benediction"].stats == {"elem_amp": pytest.approx(0.003 * level)}
    assert [(h.source, h.element) for h in sim.hits] == [("Empyrean Lord's Grace", "earth")]
    sim = _Sim(procs=True)
    kit.hooks[0](sim, 4.0, {"tags": ("dot",), "source": "Chain of Torment (DoT)"})   # damage over time lands none
    assert not sim.buffs and not sim.hits


def test_the_attacks_deal_the_elements_their_tooltips_name():
    kit = _kit(stigmas={EPUNISH: 5, ASSAULT: 1})
    expected = {"earths_retribution": "earth", "thunder_and_lightning": "earth", "judgment_thunder": "wind",
                "bolt": "wind", "chain_of_torment": "earth", "condemnation": "earth", "debilitating_mark": "wind",
                "divine_aura": "earth", "epunish": "earth", "assaultmark": None}
    for key, element in expected.items():
        sim = _Sim(procs=True)                               # Earth's Retribution's Discharge too
        _cast(kit, key, sim)
        assert sim.hits and {h.element for h in sim.hits} | {d.element for d in sim.dots} == {element}, key
    assert {h.source for h in sim.hits} == {"Assault Mark"}
    judgment = _Sim()
    _cast(kit, "judgment_thunder", judgment)
    assert [h.source for h in judgment.hits] == ["Judgment Thunder", "Divine Punishment"]
    assert kit.actions["lightning_strike_scattershot"].element == "wind"


def test_assault_mark_takes_no_cooldown_reduction_and_is_faster():
    action = _kit(stigmas={ASSAULT: 1}).actions["assaultmark"]
    assert (action.affected_by_cdr, action.skill_speed) == (False, 0.5)


def test_lightning_strike_scattershots_multi_hit_option_reads_season_2s_wording():
    cd = ClassData("cleric")
    assert next(s["text"] for s in cd.skills[SCATTER]["specs"] if s["id"] == SCATTER + 40) == "Lands as a Multi-Hit"
    sim = _Sim()
    kit = _kit(specs={SCATTER: (4,)})
    kit.actions["lightning_strike_scattershot"].on_cast(sim, kit.actions["lightning_strike_scattershot"])
    assert sim.hits[-1].tags == ("multi",) and sim.hits[-1].element == "wind"
