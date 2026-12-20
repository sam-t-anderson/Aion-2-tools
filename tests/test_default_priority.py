"""The default priority presses the cooldown skills the recorded players press (0.2.542).

Each kit's default priority ends in an always-ready core: Tempest Shot (Ranger), Combustion (Spiritmaster), Incandescent
Blow with Onslaught (Chanter), and Rending Blow with the Smashing Blow of its chain, one of the two always ready
(Gladiator). Nothing below the core comes up, which kept some skills out of every default rotation: the skills the
boss kits read from their tooltips, which ``fallback_to_generic`` puts just before the kit's filler, and the
Gladiator's own damage stigmas, listed after the core. ``kit.common.press_before`` moves the ones the recorded players
press above the core."""
import pytest

from aion2calc.kit.base import ClassData
from aion2calc.kit.common import press_before
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim


def test_press_before_moves_the_skills_above_the_core_in_their_order():
    policy = ["buff", "nuke", "core", "a", "b", "filler"]
    press_before(policy, ("b", "a", "missing"), "core")
    assert policy == ["buff", "nuke", "b", "a", "core", "filler"]
    press_before(policy, ("core",), "core")                       # the core itself stays where it is
    assert policy == ["buff", "nuke", "b", "a", "core", "filler"]
    unchanged = ["a", "b"]
    press_before(unchanged, ("b",), "no core")                      # nothing moves without the core
    assert unchanged == ["a", "b"]


def _fight(cls, stigmas):
    cd = ClassData(cls)
    b = typical_build(cls)
    b.stigmas = {**b.stigmas, **{cd.by_name[n]["id"]: lv for n, lv in stigmas.items()}}
    scenario = SCENARIOS["boss"](f"{cls}_l45_global_median")
    _cd, _b, kit, stats = prepare(b, scenario)
    res = Sim(stats.derived(), kit.actions, kit.policy, scenario.target, scenario.config, hooks=kit.hooks,
              cond_mods=kit.cond_mods).run()
    return [p if isinstance(p, str) else p[0] for p in kit.policy], res


@pytest.mark.parametrize("cls, stigmas, core, pressed, below", [
    # the Gladiator's damage stigmas, on their cooldowns (Lifestealing Blade is the typical build's); Tenaciousness,
    # pressed by the recorded Gladiators for its invincibility, and Wave Armor stay below
    ("gladiator", {"Lifestealing Blade": 10, "Assault Strike": 10, "Tenaciousness": 20, "Wave Armor": 20},
     "overhead_slam", ("lifesteal", "assault"), ("tenaciousness", "wave_armor")),
    # Flame Blessing, and Jointstrike: Corrode, the kit's own since 0.2.543 (pressed before the summons); Cursed
    # Cloud below
    ("spiritmaster", {"Flame Blessing": 10, "Jointstrike: Corrode": 10, "Cursed Cloud": 10},
     "combustion", ("flame_blessing", "jointstrike_corrode"), ("cursed_cloud",)),
    # Guardian Blessing (a buff from level 15, its Wind's Promise option), on its cooldown
    ("chanter", {"Guardian Blessing": 15}, "incandescent_blow", ("guardian_blessing",), ()),
])
def test_the_pressed_skills_come_before_the_core(cls, stigmas, core, pressed, below):
    pol, res = _fight(cls, stigmas)
    assert all(pol.index(k) < pol.index(core) for k in pressed)
    assert all(pol.index(k) > pol.index(core) for k in below)
    for key in pressed:
        assert res.casts.get(key, 0) >= 2, key                   # on its cooldown, not once at the start or never
    assert all(res.casts.get(k, 0) == 0 for k in below)


def test_the_typical_gladiator_presses_lifestealing_blade():
    """The typical build carries it at level 1: three presses a boss fight, where it had none."""
    _pol, res = _fight("gladiator", {})
    assert res.casts.get("lifesteal", 0) == 3 and res.damage_by.get("Lifestealing Blade", 0) > 0
