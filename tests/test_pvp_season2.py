"""The PvP mode on Season 2's data (0.2.532): the update changed some skills' damage in one mode only, mostly PvE, and
the tooltips carry the PvE value, so the PvP mode (the generic player-target kit of every class) multiplies those
skills' tooltip damage by their value before Season 2 over the one after, times the notes' own PvP change
(``kit.game_patches.SEASON_2_PVP_DAMAGE``)."""
import pytest

from aion2calc.kit import game_patches, generic
from aion2calc.kit.base import ClassData
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim


def test_every_listed_skill_is_a_damage_skill_of_its_class():
    assert set(game_patches.SEASON_2_PVP_DAMAGE) == {"gladiator", "templar", "assassin", "ranger", "sorcerer",
                                                     "spiritmaster", "cleric", "chanter"}
    for cls, table in game_patches.SEASON_2_PVP_DAMAGE.items():
        cd = ClassData(cls)
        for sid, k in table.items():
            assert sid in cd.skills and "damage" in (cd.skills[sid].get("tip") or "").lower(), (cls, sid)
            assert 0.25 < k < 1.6, (cls, sid)


def test_the_notes_changes_as_the_factors_read_them():
    t = game_patches.SEASON_2_PVP_DAMAGE
    assert t["spiritmaster"][16300000] == pytest.approx(1 / 0.63, rel=0.01)     # Elemental Fusion: PvE -35 %
    assert t["cleric"][17350000] == pytest.approx(1 / 1.5, rel=0.03)            # Condemnation: PvE +50 %
    assert t["templar"][12240000] == pytest.approx(1.10 / 1.34, rel=0.01)       # Judgment: PvE +30 %, PvP +10 %
    assert t["ranger"][14330000] == pytest.approx(0.70)                         # Arrow Scattershot: PvP -30 % only
    assert t["sorcerer"][15220000] == pytest.approx(1.15)                       # Frost Burst: PvP +15 % only
    assert 11170000 not in t["gladiator"]                    # Overhead Slam's halving is both modes': no factor


def test_the_factor_is_one_elsewhere_and_on_the_data_from_before_season_2():
    cd = ClassData("cleric")
    assert game_patches.pvp_damage(cd, 17350000) == pytest.approx(0.652)
    assert game_patches.pvp_damage(cd, 17070000) == 1.0                       # Chain of Torment: unchanged
    old = type("Old", (), {"cls": "cleric", "season": 1})()
    assert game_patches.pvp_damage(old, 17350000) == 1.0                      # both modes' value before Season 2
    assert game_patches.pvp_damage(ClassData("brawler"), 19160000) == 1.0


def _cast(cls, key, mode, monkeypatch=None, factor=None):
    """What one cast of ``key`` passes to the hits, on the class's typical build and median gear, in ``mode``."""
    if factor is not None:
        monkeypatch.setattr(generic, "pvp_damage", lambda cd, sid: factor)
    scenario = SCENARIOS[mode](f"{cls}_l45_global_median")
    _cd, _b, kit, stats = prepare(typical_build(cls), scenario)
    sim = Sim(stats.derived(), kit.actions, kit.policy, scenario.target, scenario.config, hooks=kit.hooks,
              cond_mods=kit.cond_mods)
    hits = []
    sim.hit = lambda name, flat, coef, **kw: hits.append((name, flat, coef))
    kit.actions[key].on_cast(sim, kit.actions[key])
    return hits[0], kit, sim, hits


@pytest.mark.parametrize("cls, key, sid", [("spiritmaster", "elemental_fusion", 16300000),
                                            ("cleric", "condemnation", 17350000), ("templar", "judgment", 12240000),
                                            ("ranger", "explosive_arrow", 14360000)])
def test_the_pvp_kit_reads_those_skills_at_their_pvp_value(monkeypatch, cls, key, sid):
    (_n, flat, coef), *_ = _cast(cls, key, "pvp")
    (_n, flat1, coef1), *_ = _cast(cls, key, "pvp", monkeypatch, factor=1.0)       # the tooltip as it reads
    k = game_patches.SEASON_2_PVP_DAMAGE[cls][sid]
    assert (flat, coef) == (pytest.approx(flat1 * k), pytest.approx(coef1 * k))


def test_a_passive_proc_takes_its_factor_too(monkeypatch):
    """Wind's Promise, the Chanter's extra damage on a Critical Hit: PvE +20 % in Season 2. (The Cleric's Empyrean
    Lord's Grace takes its factor too since the generic kit reads it, 0.2.534: tests/test_generic_procs.py.)"""
    def proc_hit(factor=None):
        if factor is not None:
            monkeypatch.setattr(generic, "pvp_damage", lambda cd, sid: factor)
        _first, kit, sim, hits = _cast("chanter", "incandescent_blow", "pvp")
        for i in range(40):                                   # until the proc's chance adds up to a hit
            for hook in kit.hooks:
                hook(sim, float(i), {"tags": (), "source": "Incandescent Blow", "element": None, "dmg": 1.0})
        return next(h for h in hits if h[0] == "Wind's Promise")
    _n, flat, coef = proc_hit()
    _n, flat1, coef1 = proc_hit(1.0)
    k = game_patches.SEASON_2_PVP_DAMAGE["chanter"][18800000]
    assert (flat, coef) == (pytest.approx(flat1 * k), pytest.approx(coef1 * k))


def test_the_boss_fight_reads_the_tooltip_as_it_is():
    (_n, flat, coef), *_ = _cast("cleric", "condemnation", "boss")
    v = ClassData("cleric").vals(17350000, typical_build("cleric").effective_levels(ClassData("cleric"))[17350000])
    assert (flat, coef) == (pytest.approx(v[0][0]), pytest.approx(v[0][1] / 100))
