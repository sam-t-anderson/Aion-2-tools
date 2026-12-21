"""Jointstrike: Corrode in the Spiritmaster's boss kit (0.2.543).

Until 0.2.543 the kit read it from its tooltip, which took its hit and burn but not the Spirit's joint attack or
Corrode's "Increases damage taken from the Spirit by 10%", and the default rotation never pressed it. The kit now
models all four; its Spirits' hits take the bonus (``vuln_pet``) while Corrode lasts, and the default rotation
presses it just before the summons."""
import pytest

from aion2calc.kit import spiritmaster
from aion2calc.kit.base import ClassData
from aion2calc.model.damage import HitContext, expected_hit
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim

CORRODE = 16150000


def _kit(level, extra=None):
    cd = ClassData("spiritmaster")
    b = typical_build("spiritmaster")
    b.stigmas = {**b.stigmas, CORRODE: level, **(extra or {})}
    scenario = SCENARIOS["boss"]("spiritmaster_l45_global_median")
    _cd, _b, kit, stats = prepare(b, scenario)
    sim = Sim(stats.derived(), kit.actions, kit.policy, scenario.target, scenario.config, hooks=kit.hooks,
              cond_mods=kit.cond_mods)
    return cd, kit, sim


@pytest.mark.parametrize("level, taken, lasts", [
    (1, 0.10, 20.0), (4, 0.10, 20.0),                 # the tooltip's 10 % for 20 s
    (5, 0.25, 20.0), (19, 0.25, 20.0),                # level 5: "+15% extra damage taken from Spirit during Corrode"
    (20, 0.25, 30.0),                                 # level 20: "+10s Corrode effect duration"
])
def test_corrode_raises_the_spirits_damage_for_its_time_and_burns(level, taken, lasts):
    cd, kit, sim = _kit(level)
    act = kit.actions["jointstrike_corrode"]
    act.on_cast(sim, act)
    bonus = sim.debuffs["jointstrike_corrode_spirit"]
    assert bonus.stats == {"vuln_pet": pytest.approx(taken)} and bonus.until == pytest.approx(lasts)
    burn = sim.dots["jointstrike_corrode"]
    v = cd.vals(CORRODE, level)
    assert burn["until"] == pytest.approx(lasts) and burn["interval"] == 1.0 and burn["element"] == "fire"
    # the tooltip's total over its 20 s, a tick a second; level 20's extra 10 s are ticks more
    assert burn["flat"] == pytest.approx(float(v[3][0]) / 20.0)
    assert burn["coef"] == pytest.approx(float(v[3][1]) / 100.0 / 20.0)


def test_the_spirits_hits_alone_take_corrode():
    _cd, _kit_, sim = _kit(5)
    with_corrode = {"vuln_pet": 0.25}
    for tags in ((), ("dot",)):                       # the Spiritmaster's own hits and burns: unchanged
        ctx = HitContext(flat=1000.0, coef=1.0, element="fire", tags=tags)
        assert expected_hit(sim.base, with_corrode, sim.target, ctx) == expected_hit(sim.base, {}, sim.target, ctx)
    spirit = HitContext(flat=1000.0, coef=1.0, element="fire", tags=("pet",))
    assert (expected_hit(sim.base, with_corrode, sim.target, spirit)
            == pytest.approx(1.25 * expected_hit(sim.base, {}, sim.target, spirit)))


def test_the_spirit_joins_in_on_the_corroded_target():
    """The joint hit of the Spirit present, as Jointstrike: Destructive Attack's, lands after Corrode is applied."""
    cd, kit, sim = _kit(5)
    act = kit.actions["jointstrike_corrode"]
    act.on_cast(sim, act)
    f, c, element = spiritmaster._joints(cd, CORRODE, cd.vals(CORRODE, 5))["Water"]   # the Water Spirit's before any summon
    ctx = HitContext(flat=f, coef=c, element=element, tags=("pet",))
    assert sim.damage_by["Jointstrike: Corrode (Spirit)"] == pytest.approx(
        expected_hit(sim.base, sim.stat_mods(0.0), sim.target, ctx))
    assert sim.stat_mods(0.0).get("vuln_pet") == pytest.approx(0.25)
    assert sim.damage_by["Jointstrike: Corrode"] > 0


def test_corrode_is_the_kits_own_and_pressed_before_the_summons():
    _cd, kit, sim = _kit(10)
    assert not any("Jointstrike: Corrode" in n for n in kit.notes if "tooltip" in n)    # no longer read from it
    pol = [p if isinstance(p, str) else p[0] for p in kit.policy]
    assert pol.index("elemental_fusion") < pol.index("jointstrike_corrode") < pol.index("summon_fire")
    assert kit.actions["jointstrike_corrode"].cast == spiritmaster.TIMING["jointstrike_corrode"] == 0.35
    res = sim.run()
    assert res.casts.get("jointstrike_corrode", 0) >= 4               # on its 45 s cooldown
    for source in ("Jointstrike: Corrode", "Jointstrike: Corrode (Corrode)", "Jointstrike: Corrode (Spirit)"):
        assert res.damage_by.get(source, 0) > 0, source


def test_corrode_raises_the_spirits_damage_in_a_boss_fight():
    """Level 5's 25 % against level 1's 10 %: the Spirits' damage (the summons, their basic attacks and the Ancient
    Spirit) rises with Corrode's bonus, the rest of the rotation alike."""
    def spirits(level):
        _cd, _kit_, sim = _kit(level)
        res = sim.run()
        return sum(v for k, v in res.damage_by.items() if "Spirit" in k and not k.startswith("Jointstrike"))
    assert spirits(5) > 1.04 * spirits(1)
