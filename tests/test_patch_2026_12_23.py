"""The 23 December 2026 patch of the global game (0.2.563).

https://aion2.plaync.com/en-us/board/update/view?articleId=6b2b7f80792f576aeb6565a1: a sixth stigma slot, PvE damage
changes to the Sorcerer, the Cleric and the Brawler, Martial Spirit's 120 %, the Spirits' 130 % of the caster's Combat
Speed, PvP damage down by about half, and Dying Dramata's Nest with its Frenzy timers. metabot.gg showed none of it
hours later, so ``kit.game_patches`` makes the changes to the class data until it does.
"""
import copy
import itertools
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from aion2calc.kit import game_patches
from aion2calc.kit.base import ClassData, stigma_points_to_reach
from aion2calc.model.damage import HitContext, expected_hit
from aion2calc.opt import pipeline
from aion2calc.opt.pipeline import Optimizer, assignments, best_allocations, stigma_patterns
from aion2calc.run import prepare
from aion2calc.scenarios import SCENARIOS, typical_build
from aion2calc.sim.engine import Sim, Target

ROOT = Path(__file__).resolve().parents[1]
CLASSES = ("assassin", "brawler", "chanter", "cleric", "gladiator", "ranger", "sorcerer", "spiritmaster", "templar")


def _shipped(cls):
    return json.loads((ROOT / "aion2calc" / "data" / "global" / "classes" / f"{cls}.json").read_text(encoding="utf-8"))


def _pairs(row):
    return [v for v in row if isinstance(v, list)]


@pytest.mark.parametrize("cls", CLASSES)
def test_six_stigma_slots_from_either_copy_of_the_class_data(cls):
    for levels in ([22, 27, 32, 37], [22, 27, 32, 37, 45]):               # the shipped copy, and metabot.gg's that day
        raw = _shipped(cls)
        raw["stigma_slot_levels"] = list(levels)
        game_patches.apply(raw)
        assert raw["stigma_slot_levels"] == [22, 27, 32, 37, 45, 45]
        assert {r["level"]: r["slots"] for r in raw["budget"] if r["level"] in (37, 44, 45)} == {37: 4, 44: 4, 45: 6}
        assert game_patches.apply(copy.deepcopy(raw)) == raw              # applied once
    caught_up = _shipped(cls)
    caught_up["stigma_slot_levels"] = [22, 27, 32, 37, 40, 45]
    assert game_patches.apply(caught_up)["stigma_slot_levels"] == [22, 27, 32, 37, 40, 45]


@pytest.mark.parametrize("key", sorted(game_patches.DECEMBER_23_PVE))
def test_the_pve_changes_apply_to_every_damage_value_once(key):
    cls, sid = key
    before, factor = game_patches.DECEMBER_23_PVE[key]
    raw = _shipped(cls)
    old = {s["id"]: copy.deepcopy(s) for s in raw["skills"]}[sid]
    assert _pairs(old["vals"][9])[0][0] == before                         # the shipped copy is from before the patch
    game_patches.apply(raw)
    new = {s["id"]: s for s in raw["skills"]}[sid]
    for was, now in zip(old["vals"], new["vals"]):
        assert [v for v in now if not isinstance(v, list)] == [v for v in was if not isinstance(v, list)]
        for (flat, coef), (flat2, coef2) in zip(_pairs(was), _pairs(now)):
            assert flat2 == round(flat * factor) and coef2 == pytest.approx(coef * factor, abs=1e-4)
    again = copy.deepcopy(raw)
    assert game_patches.apply(again) == raw                               # a source that caught up is left alone
    # the change is PvE's: the PvP mode divides it out of the tooltip's value
    cd = ClassData(cls)
    season2 = game_patches.SEASON_2_PVP_DAMAGE.get(cls, {}).get(sid, 1.0)
    assert game_patches.pvp_damage(cd, sid) * factor == pytest.approx(season2)


def test_the_notes_changes():
    by = {(ClassData(c).skills[sid]["name"]): f for (c, sid), (_, f) in game_patches.DECEMBER_23_PVE.items()}
    assert by == {"Hellfire": 0.80, "Bittercold Wind": 0.80, "Frost": 1.20, "Delayed Explosion": 1.10, "Flame Arrow": 1.05,
                  "Noble Aura": 1.50, "Full Force": 0.85, "Ground Smash": 1.20, "Roundhouse": 1.10}
    assert "Heal Boost" not in ClassData("chanter").skills[18160000]["tip"]
    brawler = ClassData("brawler")
    from aion2calc.kit.brawler import martial_spirit
    for sid in (19200000, 19160000):
        assert "150%" not in brawler.skills[sid]["tip"] and martial_spirit(brawler, sid) == pytest.approx(2.2)


def test_pvp_damage_is_halved_and_pve_is_not():
    for name in ("pvp", "pvp_burst", "pvp_world"):
        assert SCENARIOS[name]("sorcerer_l45_global_median").target.damage_taken == game_patches.PVP_DAMAGE == 0.5
    for name in ("boss", "dummy"):
        assert SCENARIOS[name]("sorcerer_l45_global_median").target.damage_taken == 1.0
    _cd, _b, _kit, stats = prepare(typical_build("sorcerer"), SCENARIOS["pvp"]("sorcerer_l45_global_median"))
    whole, half = (Target(tolerance=0, is_boss=False, is_player=True, damage_taken=k) for k in (1.0, 0.5))
    for tags in ((), ("dot",)):
        ctx = HitContext(flat=500, coef=1.2, element="fire", tags=tags)
        assert expected_hit(stats.derived(), {}, half, ctx) == pytest.approx(0.5 * expected_hit(stats.derived(), {}, whole, ctx))


def test_the_spirits_act_faster_with_the_casters_combat_speed(monkeypatch):
    from aion2calc.kit import spiritmaster

    def pets(share):
        monkeypatch.setitem(spiritmaster.ASSUME, "spirit_speed_share", share)
        scen = SCENARIOS["boss"]("spiritmaster_l45_global_median")
        _cd, _b, kit, stats = prepare(typical_build("spiritmaster"), scen)
        res = Sim(stats.derived(), kit.actions, pipeline.materialize(kit.policy), scen.target, scen.config,
                  hooks=kit.hooks, cond_mods=kit.cond_mods).run()
        return stats.derived().combat_speed, res.dps, dict(res.casts), res.damage_by
    speed, dps, casts, before = pets(1.0)
    _, faster, casts2, after = pets(1.3)
    assert speed > 0 and casts2 == casts and faster > dps                 # the same rotation, more from the Spirits
    pace = (1 + 1.3 * speed) / (1 + speed)
    basic = [k for k in before if k.endswith("Spirit (basic)")]
    assert basic and all(after[k] / before[k] == pytest.approx(pace, abs=0.02) for k in basic)
    summoned = [k for k in before if k.startswith("Summon: ")]           # the arrival's own skill doesn't come faster
    assert summoned and all(1.0 < after[k] / before[k] < pace + 0.02 for k in summoned)
    assert {k for k in after if after[k] != pytest.approx(before[k])} <= set(basic) | set(summoned)


def test_dying_dramatas_nest_has_the_notes_frenzy_timers():
    rows = json.loads((ROOT / "aion2calc" / "data" / "global" / "boss_enrage.json").read_text(encoding="utf-8"))["bosses"]
    nest = {r["difficulty"]: r for r in rows if r["dungeon"] == "Dying Dramata's Nest"}
    assert {k: r["enrage_s"] for k, r in nest.items()} == {"Conquest (normal)": 300, "Conquest [Hard]": 240}
    assert all("6b2b7f80792f576aeb6565a1" in r["source"] for r in nest.values())


def test_the_typical_build_keeps_to_the_slots_its_top_players_had():
    """The shipped statistics are from before the patch, when nobody could equip a sixth stigma."""
    for cls in CLASSES:
        if cls != "brawler":
            assert len(typical_build(cls).stigmas) <= 5, cls


# ---------------------------------------------------------------------------------------- the search over six slots
def test_the_best_allocations_are_the_best_of_every_one():
    curves = [{1: 0.0, 5: 3.0, 10: 5.0, 15: 5.5}, {1: 0.0, 5: 1.0, 10: 9.0}, {1: 0.0, 3: 4.0, 10: 4.5}]
    legal = sorted(((sum(c[level] for c, level in zip(curves, p)), p) for p in itertools.product(*curves)
                    if sum(map(stigma_points_to_reach, p)) <= 30), reverse=True)
    assert best_allocations(curves, 30, 8) == [p for _, p in legal[:8]]
    assert best_allocations(curves, 2, 8) == []                           # three stigmas cost three points
    assert assignments((10, 10, 5, 1)) == 12 and assignments((5, 5, 5)) == 1


def test_six_slots_are_searched_without_trying_every_assignment(monkeypatch):
    """Six slots at 168 points have 1.4 million assignments of the top six sets; the search simulates a few thousand
    and finds the levels a made-up class with known gains is best at."""
    worth = {sid: 1.0 + i / 10 for i, sid in enumerate(range(1, 7))}
    simulated = []

    def score(levels):                                                    # each stigma's gain, and one pair's link
        gain = sum(worth[sid] * level ** 0.7 for sid, level in levels.items())
        return 1000 + gain + (3.0 if levels[1] >= 10 and levels[2] >= 10 else 0.0)

    def pmap(fn, items, *args, **kwargs):
        simulated.extend(items)
        return [(job, score(dict(zip(*job)))) for job in items]
    monkeypatch.setattr(pipeline, "_pmap", pmap)
    monkeypatch.setitem(pipeline._CTX, "stigma", None)
    build = SimpleNamespace(stigmas={}, copy=lambda: SimpleNamespace(stigmas={}))
    opt = SimpleNamespace(min_stigmas={}, stigma_points=50, log=lambda message: None)
    opt._distribute_stigma = lambda ids, levels: Optimizer._distribute_stigma(opt, ids, levels)
    combo, patterns = tuple(worth), stigma_patterns(6, 50)
    first = max(patterns, key=lambda p: (p.count(10), -p.count(1)))        # as the search starts
    found, value = Optimizer._search_stigma_levels(opt, build, {combo: first}, build, 0.0)
    every = max(score(dict(zip(combo, p))) for pattern in patterns for p in set(itertools.permutations(pattern)))
    assert value >= every and value == score(found.stigmas)
    assert sum(map(stigma_points_to_reach, found.stigmas.values())) <= 50
    assert len(simulated) < 600 < sum(map(assignments, patterns))
