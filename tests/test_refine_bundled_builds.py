"""tools/export_bundled_presets.py --refine (0.2.565): a bundled build searched again from itself, and kept when nothing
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

    def refine(cls, mode, policy, seed):
        assert (cls, mode, seed) == (CLS, "pvp", old)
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
