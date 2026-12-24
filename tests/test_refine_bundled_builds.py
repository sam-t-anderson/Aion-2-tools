"""tools/export_bundled_presets.py --refine (0.2.567): a bundled build searched again from itself, and kept when nothing
better turns up. The search from the typical top build ended 7.6 % under the bundled Sorcerer's when stigma slots became six."""
import copy
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import export_bundled_presets as export  # noqa: E402
from aion2calc.app import community_comparison  # noqa: E402
from aion2calc.canonical_presets import scoring_policy  # noqa: E402

CLS = "gladiator"


def _bundled():
    return json.loads((ROOT / "results" / "pvp" / CLS / "build.json").read_text(encoding="utf-8"))


def test_the_refinement_starts_from_the_build_it_is_given(monkeypatch):
    """With an optimizer that hands its start back, the refined build is the bundled one and scores what it stores."""
    from aion2calc.opt.weighted import WeightedOptimizer
    seen = {}

    def run(self, iterations, initial_build, initial_policy):
        seen.update(iterations=iterations, slots=self.stigma_slots, points=self.stigma_points)
        return SimpleNamespace(build=initial_build, policy=initial_policy)
    monkeypatch.setattr(WeightedOptimizer, "run", run)
    old = _bundled()
    policy = scoring_policy(CLS, "pvp", {k: old["budgets"][k] for k in ("skill", "stigma", "daevanion")},
                            old["scoring_policy"].get("bonus"))
    refined = community_comparison.refine(CLS, "pvp", policy, old)
    assert refined["score"] == pytest.approx(old["score"], rel=1e-9)
    assert refined["build"]["stigmas"] == old["build"]["stigmas"]
    assert refined["candidate_generation"] == {"objective": "weighted", "iterations": 1, "calibration": "disabled"}
    assert seen == {"iterations": 1, "slots": 6, "points": old["budgets"]["stigma"]}


@pytest.mark.parametrize("gain", (0.0, 0.05))
def test_a_refined_pvp_build_replaces_the_bundled_one_only_when_it_is_better(tmp_path, monkeypatch, gain):
    folder = tmp_path / "pvp" / CLS
    folder.mkdir(parents=True)
    old = _bundled()
    (folder / "build.json").write_text(json.dumps(old), encoding="utf-8")
    monkeypatch.setattr(export, "RESULTS", tmp_path)

    def refine(cls, mode, policy, seed, iterations):
        assert (cls, mode, seed, iterations) == (CLS, "pvp", old, 1)
        found = copy.deepcopy(old)
        found["score"] *= 1 + gain
        found["candidate_generation"] = {"objective": "weighted", "iterations": 1, "calibration": "disabled"}
        return found
    monkeypatch.setattr(community_comparison, "refine", refine)
    kept = export.pvp(CLS, refine=True)
    stored = json.loads((folder / "build.json").read_text(encoding="utf-8"))
    assert stored == json.loads(json.dumps(kept))
    if not gain:
        assert stored == old and not (folder / "README.md").exists()
    else:
        assert stored["score"] == pytest.approx(old["score"] * 1.05) and stored["preset_source"] == "bundled-example"
        listed = stored["candidate_generation"]["selection"]["candidates"]
        assert [(c["objective"], c["score"]) for c in listed] == [("bundled build", old["score"]), ("weighted", stored["score"])]


def test_a_refined_boss_build_starts_from_the_bundled_one(monkeypatch):
    import aion2calc.report as report
    seen = {}
    monkeypatch.setattr(report, "run_report", lambda *a, **k: seen.update(k) or {})
    export.pve(CLS)
    assert "initial_build" not in seen and seen["iterations"] == 2
    export.pve(CLS, refine=True)
    old = json.loads((ROOT / "results" / "compare" / CLS / "build.json").read_text(encoding="utf-8"))
    build, policy = report.build_from_summary(old)
    assert seen["initial_build"] == build and seen["initial_policy"] == policy
    assert seen["stigma_points"] == old["budgets"]["stigma"] and seen["bonus_pool"] == old.get("bonus_allowance")


def test_polish_only_takes_the_last_steps(monkeypatch, tmp_path):
    """--polish starts from the bundled build with no search iteration (0.2.567)."""
    seen = []
    monkeypatch.setattr(export, "pve", lambda cls, **k: seen.append(("pve", k)) or {"dps": {"boss": 1.0}})
    monkeypatch.setattr(export, "pvp", lambda cls, **k: seen.append(("pvp", k)) or {"score": 1.0})
    (tmp_path / "compare").mkdir()
    monkeypatch.setattr(export, "RESULTS", tmp_path)
    monkeypatch.setattr(export, "compare_index", lambda: "")
    export.main([CLS, "--polish"])
    export.main([CLS, "--refine", "--only", "pve"])
    export.main([CLS, "--only", "pvp"])
    assert seen == [("pve", {"refine": True, "iterations": 0}), ("pvp", {"refine": True, "iterations": 0}),
                    ("pve", {"refine": True}), ("pvp", {"refine": False})]


def test_the_bonus_levels_left_over_are_all_placed_while_they_gain(monkeypatch):
    """The program left the Templar's PvP build 28 of its 70 bonus levels, and the polish placed four (0.2.567). A toy
    evaluator: each level of three skills gains, one of them only from its third level on, and the rest gain nothing."""
    from aion2calc.opt import pipeline
    from aion2calc.scenarios import SCENARIOS
    monkeypatch.setattr(pipeline, "_pmap", lambda fn, items, ctx=None, **_: (pipeline._CTX.update(ctx or {}),
                                                                              [fn(x) for x in items])[1])
    opt = pipeline.Optimizer("gladiator", SCENARIOS["boss"]("gladiator_l45_global_median"), verbose=False,
                             bonus_pool={"levels": 14, "per_skill": 6})
    build = opt.initial_build()
    build.bonus = dict(opt.gear_bonus)
    a, b, c = sorted(sid for sid, s in opt.cd.skills.items() if s["kind"] == "passive")[:3]
    worth = {a: lambda n: 10.0 * n, b: lambda n: 4.0 * n, c: lambda n: 21.0 * max(0, n - 2)}
    value = lambda x: 1000.0 + sum(f(x.bonus.get(sid, 0)) for sid, f in worth.items())
    monkeypatch.setattr(opt, "evaluate", lambda x, policy, *_a, **_k: value(x))
    monkeypatch.setattr(opt, "_respec", lambda x, policy, crossed: (x, value(x)))
    placed = opt._placed_bonus(opt.spend_remaining_bonus(build, []))
    assert placed == {a: 6, b: 2, c: 6}                       # c's run of six first, though its first two gain nothing
    opt.bonus_pool = {"levels": 40, "per_skill": 6}
    assert opt._placed_bonus(opt.spend_remaining_bonus(build, [])) == {a: 6, b: 6, c: 6}     # none on what gains nothing
    # a full pool on the skill worth least: moved level by level until no move gains, not four at most
    opt.bonus_pool = {"levels": 6, "per_skill": 6}
    build.bonus = {**opt.gear_bonus, b: opt.gear_bonus.get(b, 0) + 6}
    assert opt._placed_bonus(opt.polish_bonus(build, [])) == {a: 6}
