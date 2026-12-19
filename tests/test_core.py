import base64
import json

import pytest

from aion2calc.kit.base import (Build, ClassData, sp_to_reach, spec_slots,
                                stigma_points_to_reach)
from aion2calc.opt.pipeline import _pmap
from aion2calc.model.damage import HitContext, expected_hit
from aion2calc.model.stats import Stats, crit_chance
from aion2calc.sim.engine import Action, Sim, SimConfig, Target


def test_point_costs_match_client_tables():
    assert sp_to_reach(10) == 21          # Lv 2-4: 1, 5-7: 2, 8-10: 4
    assert sp_to_reach(7) == 9
    assert stigma_points_to_reach(20) == 75
    assert stigma_points_to_reach(10) == 15
    assert [spec_slots(l) for l in (7, 8, 11, 12, 19, 20)] == [0, 1, 1, 2, 2, 3]


def test_optimizer_map_reports_incremental_serial_progress():
    updates = []
    result = _pmap(lambda value: value * value, range(5), workers=1,
                   progress=lambda done, total: updates.append((done, total)))
    assert result == [0, 1, 4, 9, 16]
    assert updates == [(1, 5), (2, 5), (3, 5), (4, 5), (5, 5)]


def test_crit_curve_matches_community_points():
    # TW measurements: 1048 -> 56%, 1220 -> 80% (capped), 1326 -> 90% (capped at 80%)
    assert crit_chance(1048) == pytest.approx(0.56, abs=0.03)
    assert crit_chance(1220) == pytest.approx(0.80, abs=0.01)
    assert crit_chance(2000) == 0.80


def _derived(**kw):
    s = Stats(weapon_min=100, weapon_max=100, attack=900)
    s.add(kw)
    return s.derived()


def test_expected_hit_plain():
    d = _derived()
    t = Target(tolerance=0.0)
    # Attack 1000, 50% coefficient + 100 flat, no crit stat -> crit chance ~0
    dmg = expected_hit(d, {}, t, HitContext(flat=100, coef=0.5))
    assert dmg == pytest.approx(600 * (1 + crit_chance(0) * 0.5), rel=1e-6)


def test_double_and_perfect_are_exclusive_and_dot_ignores_them():
    d = _derived(double=1.0, perfect=1.0)
    t = Target(tolerance=0.0)
    direct = expected_hit(d, {}, t, HitContext(flat=0, coef=1.0, tags=("crit",)))
    # double always -> 2x, crit guaranteed -> 1.5x ; perfect cannot stack with double
    assert direct == pytest.approx(1000 * 2 * 1.5, rel=1e-6)
    dot = expected_hit(d, {}, t, HitContext(flat=0, coef=1.0, tags=("dot",)))
    assert dot == pytest.approx(1000, rel=1e-6)


def test_multi_hit_is_worth_its_recorded_extra_hits():
    """0.2.382: a certain Multi-Hit (the "multi" tag: "Multi-Hit on hit", "lands as Multi-Hit") lands four extra hits,
    +20 %, whatever the Multi-Hit chance; one from the chance lands one to four, +11 % on average; while a buff makes
    every Multi-Hit whole ("multihit_full": Zikel's and Bow of Blessing) each is worth the four. DoT never multi-hits."""
    from aion2calc.model.stats import MULTI_HIT_ON_HIT, MULTIHIT_BONUS, MULTIHIT_FULL
    assert (MULTI_HIT_ON_HIT, MULTIHIT_BONUS) == (0.20, 0.11)
    t = Target(tolerance=0.0)
    hit = lambda d, mods=None, tags=(): expected_hit(d, mods or {}, t, HitContext(flat=0, coef=1.0, tags=tags))
    none, some = _derived(), _derived(multihit=0.3)
    assert hit(some) / hit(none) == pytest.approx(1 + 0.3 * 0.11, rel=1e-9)
    assert hit(some, {"multihit": 0.5}) / hit(none) == pytest.approx(1 + 0.8 * 0.11, rel=1e-9)
    assert hit(none, tags=("multi",)) / hit(none) == pytest.approx(1.20, rel=1e-9)
    assert hit(some, tags=("multi",)) / hit(none) == pytest.approx(1.20, rel=1e-9)      # no chance on top
    full = {"multihit": 0.5, MULTIHIT_FULL: 1.0}
    assert hit(some, full) / hit(none) == pytest.approx(1 + 0.8 * 0.20, rel=1e-9)
    assert hit(some, {"multihit": 0.9, MULTIHIT_FULL: 1.0}) / hit(none) == pytest.approx(1.20, rel=1e-9)  # capped
    dot = lambda d, mods=None: expected_hit(d, mods or {}, t, HitContext(flat=0, coef=1.0, tags=("dot", "multi")))
    assert dot(some, full) == pytest.approx(dot(none), rel=1e-9) == pytest.approx(1000, rel=1e-9)


def test_boost_bucket_is_additive_and_element_multiplicative():
    d = _derived(amp_pve=0.2, amp_all=0.1, fire_amp=0.2)
    t = Target(tolerance=0.1)
    fire = expected_hit(d, {}, t, HitContext(flat=0, coef=1.0, element="fire", tags=("dot",)))
    assert fire == pytest.approx(1000 * (1 + 0.3 - 0.1) * 1.2, rel=1e-6)


def _toy_actions():
    def nuke(sim, a):
        sim.hit("Nuke", 0, 1.0)

    def poke(sim, a):
        sim.hit("Poke", 0, 0.2)

    def burn(sim, a):
        sim.dot("burn", "Burn", 0, 0.1, 1.0, 5.0)
    return {
        "nuke": Action("nuke", "Nuke", 1, 1.0, cooldown=10.0, on_cast=nuke),
        "burn": Action("burn", "Burn", 2, 1.0, cooldown=30.0, on_cast=burn),
        "poke": Action("poke", "Poke", 3, 1.0, on_cast=poke, is_filler=True),
    }


def test_engine_respects_cooldowns_and_ticks_dots():
    d = _derived()
    sim = Sim(d, _toy_actions(), ["nuke", "burn", "poke"], Target(tolerance=0.0),
              SimConfig(duration=30.0, latency=0.0))
    r = sim.run()
    assert r.casts["nuke"] == 3            # t = 0, 10, 20
    assert r.casts["burn"] == 1
    assert r.hits_by["Burn"] == 5          # 5 ticks of 1 s
    assert r.idle == 0.0


def test_combat_speed_shortens_actions():
    slow = Sim(_derived(), _toy_actions(), ["poke"], Target(), SimConfig(duration=20.0, latency=0.0)).run()
    fast = Sim(_derived(combat_speed=1.0), _toy_actions(), ["poke"], Target(),
               SimConfig(duration=20.0, latency=0.0)).run()
    assert fast.casts["poke"] == pytest.approx(2 * slow.casts["poke"], abs=1)


@pytest.fixture(scope="module")
def sorc():
    return ClassData("sorcerer")


def test_sorcerer_data_loaded(sorc):
    assert sorc.budget(45)["skill"] == 203
    assert sorc.budget(45)["stigma"] == 29
    assert {b["name"] for b in sorc.boards} >= {"Nezekan", "Zikel", "Vaizel", "Triniel"}
    from aion2calc.kit.base import CRYSTAL_BOARDS
    crystal = sum(n["cost"] for b in sorc.boards if b["name"] in CRYSTAL_BOARDS for n in b["nodes"])
    assert crystal == 570                  # 134 * 3 + 168
    # the level-45 boards on crystals of their own, in the game's order (Ariel since 0.2.381, Season 2's Marchutan since
    # 0.2.527): 232 points each
    assert [b["name"] for b in sorc.boards] == ["Nezekan", "Zikel", "Vaizel", "Triniel", "Ariel", "Azphel", "Marchutan"]
    for name in ("Ariel", "Azphel", "Marchutan"):
        board = next(b for b in sorc.boards if b["name"] == name)
        assert board["needLevel"] == 45 and sum(n["cost"] for n in board["nodes"]) == 232


def test_daevanion_program_respects_budget_and_connectivity(sorc):
    from aion2calc.opt import daevanion as dv
    values = {nid: 1.0 for nid, (b, n) in sorc.node_index.items() if n["type"] == "Stat"}
    sol = dv.solve(sorc, {}, values, daev_budget=40, sp_budget=0, time_limit=60)
    assert sol["daev_cost"] <= 40
    assert dv.connected(sorc, sol["nodes"])
    assert len(sol["nodes"]) >= 30         # cheap Common nodes are worth 1 each


def test_daevanion_fill_spends_what_a_stopped_solve_left(sorc):
    from aion2calc.opt import daevanion as dv
    values = {nid: 1.0 for nid, (b, n) in sorc.node_index.items() if n["type"] == "Stat"}
    sid = next(n["skillId"] for b in sorc.boards if b["name"] in dv.CRYSTAL_BOARDS for n in b["nodes"]
               if n.get("skillId"))
    curves = {sid: [0.0, 0.0, 5.0, 10.0]}            # two more levels are worth it; the curve ends at 3
    nodes, value = dv.fill_unspent(sorc, set(), values, curves, {sid: 1}, {}, 40)
    cost = sum(sorc.node_index[n][1]["cost"] for n in nodes)
    assert 37 <= cost <= 40 and dv.connected(sorc, nodes) and value > 0
    assert sum(1 for n in nodes if sorc.node_index[n][1].get("skillId") == sid) <= 2
    # a spent budget, or nothing worth taking, leaves the board as it is
    assert dv.fill_unspent(sorc, nodes, values, curves, {sid: 1}, {}, cost) == (nodes, 0.0)
    assert dv.fill_unspent(sorc, set(), {}, {}, {}, {}, 40) == (set(), 0.0)


def test_links_round_trip(sorc):
    from aion2calc.render.links import gamers4life_daevanion_url, metabot_daevanion_hash
    nodes = {610034, 610035}
    url = gamers4life_daevanion_url("sorcerer", nodes)
    b = url.split("?b=")[1]
    payload = json.loads(base64.urlsafe_b64decode(b + "=" * (-len(b) % 4)))
    assert payload == {"c": "sorcerer", "d": sorted(nodes)}
    h = metabot_daevanion_hash(sorc, nodes)
    board_id, idx = h.split("-")
    board = next(x for x in sorc.boards if str(x["id"]) == board_id)
    decoded = {board["nodes"][int(i, 36)]["id"] for i in idx.split(".")}
    assert decoded == nodes


def test_sorcerer_kit_mechanics(sorc):
    from aion2calc.kit.sorcerer import SID
    from aion2calc.run import Scenario, simulate
    b = Build("sorcerer", sp={SID["FA"]: 10, SID["BLAZE"]: 10})
    b.bonus = {SID["FA"]: 6, SID["BLAZE"]: 6}          # level 16 -> spec 5 available
    b.specs = {SID["FA"]: (SID["FA"] + 50,)}           # Pyroclasm resets Blaze
    base = simulate(Build("sorcerer", sp={SID["FA"]: 10, SID["BLAZE"]: 10}), Scenario(),
                    policy=["blaze", "flame_arrow"])
    reset = simulate(b, Scenario(), policy=["blaze", "flame_arrow"])
    assert reset.casts["blaze"] > base.casts["blaze"]
    assert base.casts["blaze"] > 0                      # Fire Mark from Flame Arrow enables Blaze


@pytest.mark.parametrize("cls", ["gladiator", "templar", "assassin", "ranger",
                                 "sorcerer", "spiritmaster", "cleric", "chanter"])
def test_every_class_simulates(cls):
    """The same pipeline runs for any class: community build -> kit -> simulation."""
    from aion2calc.run import simulate
    from aion2calc.scenarios import SCENARIOS, typical_build
    b = typical_build(cls)
    assert b.validate(ClassData(cls)) == []
    res = simulate(b, SCENARIOS["boss"](f"{cls}_l45_global_median"))
    assert res.dps > 1000
    assert sum(res.casts.values()) > 30


@pytest.mark.parametrize("cls", ["gladiator", "templar", "assassin", "ranger",
                                 "sorcerer", "spiritmaster", "cleric", "chanter"])
def test_every_class_has_a_hand_written_kit(cls):
    """Each class dispatches to its own hand-written kit, not the generic model."""
    from aion2calc.run import kit_module
    assert kit_module(cls).__name__ == f"aion2calc.kit.{cls}"
    # a hand-written kit models bespoke skills by hand; only unmodeled ones carry
    # the generic "simulated from its tooltip" note, so most skills are not generic.
    from aion2calc.scenarios import typical_build
    kit = kit_module(cls).build_kit(typical_build(cls), ClassData(cls))
    generic_notes = [n for n in kit.notes if "simulated from its tooltip" in n]
    assert len(generic_notes) < len(kit.actions)


def test_arcana_pools_by_slot():
    """Chalice/Parchment/Compass roll actives, Bell/Mirror passives (official guide)."""
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / "aion2calc" / "data" / "global" / "arcana_skill_pools.json"
    pools = json.loads(path.read_text(encoding="utf-8"))
    sorc = ClassData("sorcerer")
    kinds = lambda slug: {sorc.by_name[n]["kind"] for n in pools[slug]["sorcerer"]["skills"]}
    assert kinds("mirror-of-magic") == {"passive"} and kinds("bell-of-vigor") == {"passive"}
    assert kinds("parchment-of-magic") == {"active"} and kinds("compass-of-vigor") == {"active"}
    assert pools["parchment-of-magic"]["sorcerer"]["max_level"] == 4


def test_crit_midpoint_option():
    from aion2calc.model import stats as st
    base = st.crit_chance(512)
    st.set_crit_midpoint(700)
    try:
        assert st.crit_chance(512) > 4 * base
    finally:
        st.set_crit_midpoint(1024.52)
    assert abs(st.crit_chance(512) - base) < 1e-12


def test_stat_weights_tolerate_foreign_policy_entries():
    """A policy can name actions of a stigma the current kit no longer has."""
    from aion2calc.opt.statweights import stat_weights
    from aion2calc.run import Scenario, prepare
    from aion2calc.sim.engine import SimConfig
    scen = Scenario(config=SimConfig(duration=20.0))
    _, _, kit, stats = prepare(Build("sorcerer", sp={15210000: 10}), scen)
    pol = ["not_a_skill", ("also_missing", "mp_hi")] + list(kit.policy)
    w = stat_weights(stats, kit, pol, scen.target, scen.config)
    assert any(x["stat"] == "cdr" for x in w)


def test_calibration_gaps_and_side_effect_free_tune():
    """gaps() scores a kit against the KR logs; tune() suggests bounded knobs
    without mutating the kit module."""
    from aion2calc import calibrate as C
    from aion2calc.run import kit_module
    from aion2calc.scenarios import typical_build
    fast = kit_module("sorcerer").build_kit(typical_build("sorcerer"), ClassData("sorcerer")).policy
    g = C.gaps("sorcerer", policy=fast)                         # default priority keeps the test fast
    assert 0.0 <= g["overlap"] <= 1.0 and 0.0 < g["ceiling"] <= 1.0
    assert g["gaps"] and {"skill", "sim", "kr", "delta"} <= set(g["gaps"][0])
    mod = kit_module("sorcerer")
    before = {name: dict(getattr(mod, name)) for name in ("TIMING", "ASSUME")}
    t = C.tune("sorcerer", rounds=1, grid=3)
    assert t["overlap_after"] >= t["overlap_before"] - 1e-9     # never makes the fit worse
    for name, snap in before.items():
        assert getattr(mod, name) == snap                       # tune leaves the kit untouched


def test_calibration_consumes_a_saved_capture(tmp_path):
    """A saved a2log (what the meter writes) feeds the same comparison as the KR logs."""
    from aion2calc import calibrate as C
    from aion2calc.meter import Meter, replay_source
    from pathlib import Path
    demo = Path(__file__).resolve().parent.parent / "aion2calc" / "meter" / "demo_session.jsonl"
    m = Meter()
    for ev in replay_source(demo):
        m.add(ev)
    tmp = tmp_path / "capture.a2log.json"
    tmp.write_text(json.dumps(m.to_a2log(title="Capture")), encoding="utf-8")
    cls, target = C.capture_target(str(tmp))
    assert cls == "sorcerer" and target and all(v >= 0 for v in target.values())
    r = C.from_capture(str(tmp))
    assert r["class"] == "sorcerer" and "vs_sim" in r

    mt = C.measured_timings(str(tmp))
    assert mt["class"] == "sorcerer" and "error" not in mt
    assert all({"skill", "count", "min", "median"} <= set(s) for s in mt["skills"])
    assert all(s["min"] <= s["median"] and s["count"] >= 4 for s in mt["skills"])  # measured, well-formed
