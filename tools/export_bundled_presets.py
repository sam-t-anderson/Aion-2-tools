"""Search the bundled presets of the classes named again, on the class data and kits as they are now.

The bundled presets are the builds the planner offers before a character is imported, the log review's optimum, the
Advice page's and a community server's canonical-preset seeds: the class comparison's PvE builds
(``results/compare/<class>``) and the PvP builds (``results/pvp/<class>``). A build names its specializations by their
text, so when a patch rewords one (the 25 November patch, a class moving to Season 2) the build no longer loads and is
searched again (0.2.520). Each is searched as it was made (0.2.384), with the point budgets and bonus skill levels it
was made with (the highest the community server's contributors had reported on 5 November 2026): the PvE build with two
optimizer iterations on the boss fight, the PvP build with the community comparison's three-candidate search. The class
comparison's index is written again from every class's build.

That search starts from the typical top player's build and can end in a weaker place than the build it replaces: the
Sorcerer's, searched with six stigma slots, came out 7.6 % under the build searched with five. ``--refine`` (0.2.567)
starts from the bundled build instead, with the same settings, and keeps it when nothing better turns up. ``--polish``
does that too, but only the search's last steps (the points left, the bonus levels, the effects and the priority), in a
few minutes a class: repeat it until a build stops gaining.

    PYTHONPATH=. python tools/export_bundled_presets.py chanter ranger assassin
    PYTHONPATH=. python tools/export_bundled_presets.py --refine sorcerer
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RESULTS = ROOT / "results"
REPORTED_ON = "5 November 2026"


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def pve(cls: str, refine: bool = False, iterations: int = 2) -> dict:
    """The class comparison's boss build, searched again with the budgets its build was made with: from the typical top
    build, or from the bundled one (``refine``: the result is never below it); ``iterations`` 0 only polishes it."""
    from aion2calc.report import build_from_summary, run_report
    old = _read(RESULTS / "compare" / cls / "build.json")
    budgets = old["budgets"]
    start = dict(zip(("initial_build", "initial_policy"), build_from_summary(old))) if refine else {}
    return run_report(cls, str(RESULTS / "compare" / cls), scenario_name="boss", iterations=iterations, verbose=False,
                      daev_budget=budgets["daevanion"], sp_budget=budgets["skill"], stigma_points=budgets["stigma"],
                      bonus_pool=old.get("bonus_allowance"), **start)


def pvp(cls: str, refine: bool = False, iterations: int = 1) -> dict:
    """The PvP build, searched again under the scoring policy its build was made with; ``refine`` optimizes the bundled
    one on the weighted objective instead (``iterations`` 0 only polishes it), and keeps it when that finds nothing
    better."""
    from aion2calc.app import community_comparison
    from aion2calc.canonical_presets import scoring_policy
    folder = RESULTS / "pvp" / cls
    old = _read(folder / "build.json")
    budgets = {key: old["budgets"][key] for key in ("skill", "stigma", "daevanion")}
    policy = scoring_policy(cls, "pvp", budgets, old["scoring_policy"].get("bonus"))
    if refine:
        winner = community_comparison.refine(cls, "pvp", policy, old, iterations=iterations)
        if winner["score"] <= old["score"] * (1 + 1e-6):
            return old
        winner["candidate_generation"]["selection"] = {
            "method": "Weighted-objective refinement of the bundled build; retain the better",
            "candidates": [{"objective": what, "score": item["score"], "dps": item["dps"]}
                           for what, item in (("bundled build", old), ("weighted", winner))]}
    else:
        winner = community_comparison.search(cls, "pvp", policy)
    winner["preset_source"] = "bundled-example"
    (folder / "build.json").write_text(json.dumps(winner, indent=1, ensure_ascii=False), encoding="utf-8")
    (folder / "README.md").write_text(pvp_readme(cls, winner), encoding="utf-8")
    return winner


def pvp_readme(cls: str, summary: dict) -> str:
    """A PvP build's README, as the bundled ones read (0.2.384)."""
    points = summary["budgets"]
    bonus = summary["scoring_policy"].get("bonus")
    placed = sum((summary["build"].get("bonus") or {}).values())
    levels = (f", and up to {bonus['levels']} bonus skill levels from gear rolls and arcana cards, at most "
              f"{bonus['per_skill']} on one skill (the build places {placed})" if bonus else "")
    return (f"# {cls.capitalize()} PvP comparison example\n\n"
            "Open this build in Planner to view skills, specialties, Daevanion nodes and hotbar. The frozen common "
            f"loadout uses {points['skill']} Skill, {points['stigma']} Stigma and {points['daevanion']} crystal "
            f"Daevanion points{levels}: the highest the community server's contributors had reported for the class "
            f"on {REPORTED_ON}. These are reported totals, not verified progression maxima.\n\n"
            f"Weighted modeled DPS: **{summary['score']:,.1f}**. Sustained player-target damage (180 seconds) and burst "
            "(30 seconds) each contribute 50%. One allocation is searched for each and the stronger is refined on the "
            "weighted objective, each search with one optimization iteration and calibration disabled; the best of the "
            "three is kept. Scores compare only the same class, mode and scoring scope.\n\n"
            "This stationary damage proxy does not validate PvP coefficients, dedicated progression, defensive skill "
            "use, crowd control, movement, opponent matchups or win rates. It is not proof of a global optimum. "
            "Personal gear, Genus and HP/skill reserves are excluded from the common comparison.\n")


def compare_index() -> str:
    """The class comparison's index, from every class's boss build."""
    from aion2calc.__main__ import compare_markdown
    rows, used = [], {}
    for path in sorted((RESULTS / "compare").glob("*/build.json")):
        summary, cls = _read(path), path.parent.name
        rows.append((cls, summary["dps"]["boss"], summary["baseline"]["community_optimized_rotation"],
                     (summary.get("kr_fidelity") or {}).get("overlap")))
        used[cls] = (summary["budgets"], summary.get("bonus_allowance"))
    rows.sort(key=lambda row: -row[1])
    return compare_markdown(rows, "boss", 2, used)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument("classes", nargs="+")
    parser.add_argument("--only", choices=("pve", "pvp"), help="search one of the two presets")
    parser.add_argument("--refine", action="store_true", help="start from the bundled build, not the typical top build")
    parser.add_argument("--polish", action="store_true", help="only the last steps of --refine, in a few minutes a class")
    args = parser.parse_args(argv)
    start = {"refine": args.refine or args.polish, **({"iterations": 0} if args.polish else {})}
    for cls in args.classes:
        if args.only != "pvp":
            t = time.time()
            summary = pve(cls, **start)
            print(f"{cls} boss: {summary['dps']['boss']:,.0f} DPS ({time.time() - t:.0f} s)", flush=True)
        if args.only != "pve":
            t = time.time()
            summary = pvp(cls, **start)
            print(f"{cls} pvp: {summary['score']:,.1f} weighted ({time.time() - t:.0f} s)", flush=True)
    (RESULTS / "compare" / "README.md").write_text(compare_index(), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
