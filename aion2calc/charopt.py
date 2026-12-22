"""Optimize a real character: import it, score it as-is, find the best build for
the same gear and point budgets, and write the difference.

    python -m aion2calc character "Name" --server Zikel --optimize
"""
from __future__ import annotations

import copy
import json
import time
from pathlib import Path

from .kit.base import ARIEL, CRYSTAL_BOARDS, ClassData
from .opt.rotation import describe
from .paths import write_user_json
from .run import prepare
from .scenarios import SCENARIOS, comparison_scenario
from .sources import official
from .sources.character import ImportedCharacter, from_profile


def find(name: str, region: str = "nae", server: str | int | None = None) -> list[dict]:
    hits = official.search(name, region=region)
    exact = [h for h in hits if h["name"].lower() == name.lower()] or hits
    if server is not None:
        s = str(server).lower()
        exact = [h for h in exact if str(h["server_id"]) == s or (h["server"] or "").lower() == s]
    return sorted(exact, key=lambda h: -(h["level"] or 0))


def import_character(character_id: str, server_id: int, region: str = "nae", progress=None,
                     use_cache: float = 0) -> ImportedCharacter:
    ch = official.fetch_character(character_id, server_id, region, progress=progress, use_cache=use_cache)
    imp = from_profile(ch)
    write_user_json(imp.loadout, "global", "loadouts", f"{imp.loadout_name()}.json")
    snapshot(imp)
    return imp


def snapshot(imp: ImportedCharacter) -> int:
    """Keep what the character has equipped now, so later fights can be matched to it."""
    from .db import store
    b = imp.build
    data = {"loadout": imp.loadout, "loadout_name": imp.loadout_name(), "level": imp.level,
            "combat_power": imp.combat_power, "server": imp.server,
            "build": {"sp": {str(k): v for k, v in b.sp.items()}, "stigmas": {str(k): v for k, v in b.stigmas.items()},
                      "daevanion": sorted(b.daevanion)},
            "equipment": [{"slot": r["slot"], "name": r["name"], "enchant": r.get("enchant")}
                          for r in imp.systems.get("equipment", []) + imp.systems.get("arcana", [])]}
    return store.put_snapshot(store.connect(), imp.key, imp.name, imp.cls, data)


def level_cap(cls: str) -> int:
    return int(ClassData(cls).raw.get("level_cap", 45))


def at_level_cap(imp: ImportedCharacter) -> bool:
    """The community's point totals and presets describe characters at the level cap: a lower
    character's totals and builds say nothing about them, so they are not shared."""
    return imp.build.level >= level_cap(imp.cls)


def crystal_cost(cd: ClassData, nodes) -> int:
    return sum(cd.node_index[n][1]["cost"] for n in nodes
               if n in cd.node_index and cd.node_index[n][0]["name"] in CRYSTAL_BOARDS)


def ariel_cost(cd: ClassData, nodes) -> int:
    """Daevanion Crystal: Ariel spent on the Ariel board (0.2.381)."""
    return sum(cd.node_index[n][1]["cost"] for n in nodes
               if n in cd.node_index and cd.node_index[n][0]["name"] == ARIEL)


#: the point totals a player entered for a character, above what its profile shows spent (0.2.371). Until then
#: every optimization saved the page's three totals to ``character-points.json``, and the page had raised them to
#: the community's highest reported totals for the class: the optimizer then spent points the character did not
#: have. That file is no longer read.
ENTERED_POINTS = "character-budgets.json"


def spent_of(imp: ImportedCharacter) -> dict:
    """The points the character's profile shows spent: skill, stigma, Daevanion Crystal (the four crystal boards) and
    Daevanion Crystal: Ariel (the Ariel board, 0.2.381)."""
    cd = ClassData(imp.cls)
    return {"skill": imp.build.sp_spent(), "stigma": imp.build.stigma_spent(),
            "daevanion": crystal_cost(cd, imp.build.daevanion), "ariel": ariel_cost(cd, imp.build.daevanion)}


def budgets_of(imp: ImportedCharacter) -> dict:
    """The points the character has, as its profile shows them spent, or the total the player entered for it. A
    profile that shows no stigma point spent has its level's stigma points, so the optimizer still fills the
    stigma slots (0.2.561)."""
    result = spent_of(imp)
    if result["stigma"] == 0:
        result["stigma"] = ClassData(imp.cls).budget(imp.build.level)["stigma"]
    from .paths import read_json
    try:
        saved = read_json(ENTERED_POINTS).get(imp.key, {})
        for key in result:
            if isinstance(saved.get(key), int) and not isinstance(saved[key], bool) and 0 <= saved[key] <= 10000:
                result[key] = max(result[key], saved[key])
    except (OSError, ValueError):
        pass
    return result


def remember_entered(key: str, budgets: dict, spent: dict) -> None:
    """Keep for the character's next run the totals above what its profile shows spent: unspent points the player
    entered. A total equal to the spent points is the profile's own and is not kept, so the next profile counts."""
    from .paths import read_json
    try:
        saved = read_json(ENTERED_POINTS)
    except (OSError, ValueError):
        saved = {}
    entered = {k: budgets[k] for k in spent if budgets.get(k, 0) > spent[k]}
    if entered:
        saved[key] = entered
    else:
        saved.pop(key, None)
    write_user_json(saved, ENTERED_POINTS)


def progression_of(imp, budgets, *, entered=()):
    """Explain resource assumptions without promoting them to progression maxima."""
    spent = spent_of(imp)
    try:
        from .paths import read_json
        saved = read_json(ENTERED_POINTS).get(imp.key, {})
    except (OSError, ValueError):
        saved = {}
    rows = []
    for key in spent:
        saved_value = saved.get(key)
        valid_saved = type(saved_value) is int and 0 <= saved_value <= 10000
        source = ("Entered for this optimization" if key in entered else
                  "Saved user total / observed minimum" if valid_saved and saved_value >= budgets[key] else
                  "Observed allocation minimum" if budgets[key] == spent[key] else
                  "Level-based example / observed minimum" if key not in ("daevanion", "ariel") else "Minimum optimizer budget")
        rows.append({"resource": key, "observed_spent": spent[key], "available_assumption": budgets[key],
                     "assumed_unspent": max(0, budgets[key]-spent[key]), "source": source, "verified_maximum": None})
    return {"resources": rows, "note": "Official profiles provide allocations, not verified unspent totals or progression maxima. Remaining points are the selected budget minus observed spend; confirm total points in game. Genus levels are recorded separately and do not grant these point budgets."}


def evaluate_current(imp: ImportedCharacter, scenario_name: str = "boss", genus: dict | None = None, objective="primary", survival=None,
                     progress=None, keep: dict | None = None) -> dict:
    """The character as it is (best legal specs for its levels, optimized rotation).

    It takes a minute or more in the app, which runs it serially, so ``progress`` hears each step. ``keep``, when
    given, receives the evaluated ``build`` and ``policy`` (the optimization's starting point, 0.2.376)."""
    say = progress or (lambda msg: None)
    cls = imp.cls
    from .opt.genus import apply as apply_genus
    frozen_loadout = apply_genus(imp.loadout, genus)
    scen = SCENARIOS[scenario_name](frozen_loadout)
    other_name = comparison_scenario(scenario_name)
    other = SCENARIOS[other_name](frozen_loadout)
    from .opt.survival import with_action_timing, action_timing_summary
    scen, other = with_action_timing(scen, survival), with_action_timing(other, survival)
    b = imp.build.copy()
    b.bonus = {}                       # gear skill rolls come from the loadout
    bud = budgets_of(imp)
    from .opt.weighted import optimizer_for, objective_summary
    opt = optimizer_for(cls, scen, other, objective, verbose=False, sp_budget=bud["skill"],
                        stigma_points=bud["stigma"], daev_budget=bud["daevanion"], level=b.level)
    from .run import kit_module
    policy = list(kit_module(cls, pvp=scen.target.is_player).build_kit(opt._with_gear(b), opt.cd).policy)
    say("Current build: choosing the best supporting effects for its skill levels")
    b = opt.optimize_specs(b, policy)
    say("Current build: searching its best rotation")
    policy, dps, res = opt.optimize_rotation(b, policy)
    # Effects that act on each other's cooldowns are tried together, each with its own rotation (0.2.376): judged one
    # skill at a time, a Sorcerer's Wish of Concentration and Blaze cooldown effects never were.
    say("Current build: trying the supporting effects that shorten other skills' cooldowns together")
    b, policy = opt.optimize_linked_specs(b, policy)
    if keep is not None:
        keep.update(build=b.copy(), policy=list(policy))
    cd, bg, kit, stats = prepare(b, scen)
    from .report import _sim
    res_other, _, _ = _sim(b, other, policy)
    # Weighted rotation returns a composite scalar, not the primary DPS.
    res, _, _ = _sim(b, scen, policy)
    dps = res.dps
    if (survival or {}).get("action_windows") and (dps <= 0 or res_other.dps <= 0):
        raise ValueError("No outgoing damage fits the action-time schedule; shorten or move the pauses")
    d = stats.derived()
    from .model.stats import crit_chance
    eff = bg.effective_levels(cd)
    from .kit.specialties import describe as describe_specialties
    say("Current build: calculating its stat priority")
    return {
        "class": cls, "loadout": imp.loadout_name(), "loadout_snapshot": frozen_loadout, "scenario": scenario_name, "kind": "current",
        "character": {"name": imp.name, "server": imp.server, "level": imp.level,
                      "combat_power": imp.combat_power, "warnings": imp.warnings},
        "dps": {scenario_name: dps, other_name: res_other.dps},
        "objective": objective_summary(objective, scenario_name, other_name,
                                       {scenario_name: dps, other_name: res_other.dps},
                                       {scenario_name: scen.config.duration, other_name: other.config.duration}),
        "action_timing": action_timing_summary(survival, {scenario_name: scen, other_name: other}, {scenario_name: res, other_name: res_other}),
        "budgets": bud, "progression": progression_of(imp, bud),
        "stats": {"attack_avg": d.attack(), "crit_stat": d.crit_stat,
                  "crit_chance_vs_target": crit_chance(d.crit_stat, scen.target.crit_resist, midpoint=1024.52 if scen.target.is_player else None),
                  "cdr": d.cdr, "combat_speed": d.combat_speed, "boost_bucket": d.amp,
                  "double": d.double, "perfect": d.perfect, "multihit": d.multihit, "weapon_amp": d.weapon_amp},
        "build": {"sp": {cd.skills[k]["name"]: v for k, v in sorted(b.sp.items())},
                  "sp_spent": b.sp_spent(), "stigma_spent": b.stigma_spent(),
                  "stigmas": {cd.skills[k]["name"]: v for k, v in b.stigmas.items()},
                  "specs": {cd.skills[k]["name"]: [x["text"] for x in cd.skills[k]["specs"] if x["id"] in v]
                            for k, v in b.specs.items() if v},
                  "daevanion_nodes": sorted(b.daevanion),
                  "daevanion_cost": crystal_cost(cd, b.daevanion), "ariel_cost": ariel_cost(cd, b.daevanion),
                  "effective_levels": {cd.skills[k]["name"]: v for k, v in eff.items() if v > 1},
                  "specialties": describe_specialties(cd,bg)},
        "policy": describe(policy),
        "policy_raw": [list(e) if isinstance(e, tuple) else e for e in policy],
        "weights": opt._stat_weights(b, policy, final=True),
        "shares": res.shares(),
        "systems": imp.systems, "genus": copy.deepcopy(genus),
    }


def optimize_character(imp: ImportedCharacter, out_dir: str, iterations: int = 2,
                       scenario_name: str = "boss", progress=None, budgets: dict | None = None, survival: dict | None = None, skill_reserves: dict | None = None, genus: dict | None = None, objective="primary") -> dict:
    from .diff import write_diff
    from .report import run_report
    out = Path(out_dir)
    t0 = time.time()
    from .opt.survival import prepare as prepare_survival
    survival_plan = prepare_survival(ClassData(imp.cls), imp.build, survival)
    if survival_plan and progress:
        progress(f"HP reserve: maximize damage while retaining at least {survival_plan['minimum_node_hp']:,.0f} flat crystal-board HP")
    from .plan import inventory as INV
    from .opt.genus import prepare as prepare_genus
    inv = INV.load(INV.profile_name(imp.cls, imp.loadout_name()), imp.cls)
    genus_plan = prepare_genus(inv.get("genus", {}), "pvp" if scenario_name.startswith("pvp") else "pve", genus)
    if progress:
        progress(f"Genus Insight: {len(genus_plan['lines'])} saved lines; {genus_plan['mode'].upper()} damage model")
    start: dict = {}
    cur = evaluate_current(imp, scenario_name, genus_plan, objective, survival_plan, progress=progress, keep=start)
    (out / "current").mkdir(parents=True, exist_ok=True)
    bud = dict(cur["budgets"])
    spent_now = spent_of(imp)
    for key, value in (budgets or {}).items():
        if key not in bud or isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 10000:
            raise ValueError("Point budgets must be whole numbers from 0 to 10000")
        if value < spent_now[key]:
            raise ValueError(f"{key} total cannot be lower than the {spent_now[key]} points already spent")
        bud[key] = value
    if budgets:
        remember_entered(imp.key, bud, spent_now)
    from .opt.reserves import prepare as prepare_reserves, include_survival
    from .model.character import loadout_stats
    reserve_plan = prepare_reserves(ClassData(imp.cls), skill_reserves, bud, loadout_stats(imp.loadout).skill_bonus)
    reserve_plan = include_survival(ClassData(imp.cls), reserve_plan, survival_plan, bud, loadout_stats(imp.loadout).skill_bonus)
    if reserve_plan and progress:
        progress(f"Retaining trained minimums for {sum(len(reserve_plan[k]) for k in ('sp', 'stigmas'))} skills/stigmas")
    cur["budgets"] = bud
    cur["progression"] = progression_of(imp, bud, entered=budgets or {})
    (out / "current" / "build.json").write_text(json.dumps(cur, indent=1, default=str), encoding="utf-8")
    best = run_report(imp.cls, str(out), scenario_name=scenario_name, daev_budget=bud["daevanion"],
                      iterations=iterations, loadout=imp.loadout_name(), sp_budget=bud["skill"],
                      stigma_points=bud["stigma"], progress=progress, survival=survival_plan, loadout_snapshot=imp.loadout, skill_reserves=reserve_plan, genus=genus_plan, objective=objective, progression=cur["progression"],
                      level=imp.build.level, initial_build=start.get("build"), initial_policy=start.get("policy"),
                      ariel_budget=bud.get("ariel", spent_now["ariel"]))
    write_diff(str(out / "current"), str(out), str(out / "DIFF.md"))
    current_score, optimized_score = cur["objective"]["score"], best["objective"]["score"]
    gain = optimized_score / current_score - 1 if current_score > 0 else None
    summary = {"character": cur["character"], "current_dps": cur["dps"], "optimized_dps": best["dps"],
               "gain": gain, "scenario": scenario_name,
               "objective": {**best["objective"], "current_score": current_score, "gain": gain}, "genus": best.get("genus"), "survival": best.get("survival"), "action_timing": best.get("action_timing"), "skill_reserves": best.get("skill_reserves"), "budgets": bud, "seconds": time.time() - t0}
    (out / "character.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    return summary
