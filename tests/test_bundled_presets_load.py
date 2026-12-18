"""Every bundled preset loads (0.2.520).

The bundled presets, the class comparison's boss builds (``results/compare``), the PvP builds (``results/pvp``) and the
Sorcerer's example (``results/sorcerer_l45``), are what the planner offers before a character is imported, the log
review's optimum and a community server's canonical-preset seeds. They name their specializations by their text. The
25 November patch reworded some of the Chanter's and the Ranger's, and Season 2 the Assassin's, so those presets stopped
loading in the planner ("Unknown specialty") and on a community server ("unknown specialization") until they were
searched again (``tools/export_bundled_presets.py``). A class whose data changes has its presets searched again with it.
"""
import json
from pathlib import Path

import pytest

from aion2calc.canonical_presets import candidate, evaluate, scoring_policy
from aion2calc.gui import builds

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "aion2calc" / "app" / "static" / "build-catalog.json").read_text(encoding="utf-8"))
PRESETS = (sorted((ROOT / "results").glob("compare/*/build.json")) + sorted((ROOT / "results").glob("pvp/*/build.json"))
           + [ROOT / "results" / "sorcerer_l45" / "build.json"])


def test_every_class_has_its_presets():
    names = {f"{path.parent.parent.name}/{path.parent.name}" for path in PRESETS}
    for cls in ("gladiator", "templar", "assassin", "chanter", "sorcerer", "ranger", "spiritmaster", "cleric"):
        assert {f"compare/{cls}", f"pvp/{cls}"} <= names


@pytest.mark.parametrize("path", PRESETS, ids=lambda path: f"{path.parent.parent.name}/{path.parent.name}")
def test_a_bundled_preset_loads_in_the_planner_and_on_a_community_server(path):
    summary = json.loads(path.read_text(encoding="utf-8"))
    builds.from_summary(CATALOG, summary)                       # the planner's reading (its web page's, ported)
    mode = "pvp" if summary.get("mode") == "pvp" else "pve"
    budgets = {key: summary["budgets"][key] for key in ("skill", "stigma", "daevanion")}
    allowance = summary["scoring_policy"].get("bonus") if mode == "pvp" else summary.get("bonus_allowance")
    scored = evaluate(candidate(summary, scoring_policy(summary["class"], mode, budgets, allowance)), budgets, allowance)
    assert scored["score"] > 0
