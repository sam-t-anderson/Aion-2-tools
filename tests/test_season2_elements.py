"""Season 2's elements (0.2.524).

Season 2 (the 16 December 2026 update) gives more of the Sorcerer's, the Spiritmaster's and the Cleric's skills an
element, and the Ranger, the Spiritmaster and the Cleric buffs that raise All Element Damage Boost. The damage model
handled Fire and Water only: an elemental hit now takes its own element's Boost (Fire, Water, Wind or Earth) and All
Element Damage Boost in the one element multiplier, and a hit of no element neither. A skill's element is its
tooltip's; the shared kit parts (the generic kit, the stagger skills) give it to a class's hits on Season 2's class
data, and the classes that read the data from before it keep the elements their kits set.
"""
from types import SimpleNamespace

import pytest

from aion2calc.kit import generic
from aion2calc.kit.base import ClassData, tooltip_element
from aion2calc.kit.common import add_stagger_skill
from aion2calc.model.damage import HitContext, expected_hit
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build


def test_a_tooltip_names_its_damages_element():
    assert tooltip_element("Deals <chat_combat>{0}-{1}</> Wind damage to a target within 20m.") == "wind"
    assert tooltip_element("Has a {0}% chance to deal <chat_combat>{1}-{2}</> Water extra damage on landing") == "water"
    assert tooltip_element("Has a {0}% chance to deal <chat_combat>{1}-{2}</> extra Fire damage to enemies") == "fire"
    assert tooltip_element("deals <chat_combat>{2}-{3}</> Fire Damage over Time for {4}") == "fire"
    assert tooltip_element("Deals <chat_combat>{0}-{1}</> Earth damage. Fire: <chat_combat>{2}-{3}</> Fire AoE damage") == "earth"
    assert tooltip_element("Deals <chat_combat>{0}-{1}</> damage to a target within 4m.") is None
    assert tooltip_element("Increase all Element Damage Boost by <chat_combat>{0}%</> for {1}") is None


def test_a_skills_element_comes_with_season_2s_data_only():
    ranger, cleric, gladiator = ClassData("ranger"), ClassData("cleric"), ClassData("gladiator")
    assert ranger.element(14020000) == "wind" and ranger.element(14050000) == "fire"       # Snipe, Drill Dart
    assert cleric.element(17010000) == "earth" and cleric.element(17040000) == "wind"      # Earth's Retribution, Judgment Thunder
    assert gladiator.element(11020000) is None                                             # Keen Strike: melee
    assert ranger.season == 2 and ranger.damage_element(14020000) == "wind"
    ranger.raw = {k: v for k, v in ranger.raw.items() if k != "season"}     # a copy from before Season 2 (0.2.525)
    assert ranger.season == 1 and ranger.damage_element(14020000) is None   # a kit on the data before it tags its own
    assert ClassData("gladiator").season == 2 and ClassData("gladiator").damage_element(11020000) is None


@pytest.fixture(scope="module")
def ranger_hit():
    scenario = SCENARIOS["boss"]("ranger_l45_global_median")
    _, _, _, stats = prepare(typical_build("ranger"), scenario)
    d = stats.derived()

    def hit(element=None, mods=None, dot=False):
        ctx = HitContext(flat=1000.0, coef=1.0, element=element, tags=("dot",) if dot else ())
        return expected_hit(d, dict(mods or {}), scenario.target, ctx)
    return hit


def test_an_elemental_hit_takes_its_elements_boost_and_all_element_damage_boost(ranger_hit):
    for dot in (True, False):
        for element in ("fire", "water", "wind", "earth"):
            plain = ranger_hit(element, dot=dot)
            assert ranger_hit(element, {"elem_amp": 0.20}, dot=dot) == pytest.approx(1.2 * plain)
            assert ranger_hit(element, {f"{element}_amp": 0.10, "elem_amp": 0.05}, dot=dot) == pytest.approx(1.15 * plain)
            assert ranger_hit(element, {f"vuln_{element}": 0.10}, dot=dot) == pytest.approx(1.1 * plain)
        assert ranger_hit(None, {"elem_amp": 0.20, "wind_amp": 0.10}, dot=dot) == pytest.approx(ranger_hit(None, dot=dot))
        assert ranger_hit("fire", {"wind_amp": 0.10}, dot=dot) == pytest.approx(ranger_hit("fire", dot=dot))
        assert ranger_hit("earth", {"amp_earth": 0.10}, dot=dot) > ranger_hit("earth", dot=dot)   # its Damage Boost
        assert ranger_hit("wind", {"amp_earth": 0.10}, dot=dot) == pytest.approx(ranger_hit("wind", dot=dot))


class _Sim:
    def __init__(self):
        self.t, self.hits = 0.0, []
        self.target = SimpleNamespace(aoe_targets=1)
        self.base = SimpleNamespace(combat_speed=0.0)

    def hit(self, source, flat, coef, **kwargs):
        self.hits.append((source, kwargs.get("element")))

    def stat_mods(self, t):
        return {}

    def __getattr__(self, name):                  # control, reduce_cd, reset_cd, debuff, buff: not read here
        return lambda *args, **kwargs: None


def test_the_generic_kit_and_a_stagger_skill_give_hits_their_element_on_season_2s_data():
    build = typical_build("ranger")
    for season, element in ((1, None), (2, "wind")):
        cd = ClassData("ranger")
        cd.raw = dict(cd.raw, season=season)
        kit = generic.build_kit(build, cd)
        sim = _Sim()
        snipe = next(a for a in kit.actions.values() if a.skill_id == 14020000)
        snipe.on_cast(sim, snipe)
        assert sim.hits and all(el == element for _, el in sim.hits), season
        A = {}
        action = add_stagger_skill(A, build, cd, build.effective_levels(cd), 14330000, "arrow_scattershot",
                                   hits=10.0, hit=0.25, cast=2.0)                         # Arrow Scattershot: Wind
        assert action is not None and action.element == element
