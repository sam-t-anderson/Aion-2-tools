"""Run the full optimization for a class and write a report folder.

    python -m aion2calc optimize sorcerer --out results/sorcerer_l45
"""
from __future__ import annotations

import copy
import json
import random
import time
from dataclasses import replace
from pathlib import Path

from .kit.base import ARIEL, CRYSTAL_BOARDS, ClassData
from .opt.macro import MODEL_VERSION, describe_plan, plan_macro
from .opt.pipeline import Optimizer
from .opt.rotation import describe, materialize, optimize_rotation
from .render.boards import render_boards
from .render.links import (gamers4life_build_url, gamers4life_daevanion_url, metabot_build_url,
                           metabot_daevanion_url)
from .run import kit_module, prepare
from .scenarios import SCENARIOS, comparison_scenario, has_typical_build, typical_build
from .sim.engine import Sim


def _sim(build, scenario, policy, *, record_damage=False, whole_fight=False):
    cd, b, kit, stats = prepare(build, scenario)
    pol = [e for e in policy if (e[0] if isinstance(e, tuple) else e) in kit.actions]
    sim = Sim(stats.derived(), kit.actions, materialize(pol), scenario.target,
              replace(scenario.config, record_damage=record_damage, whole_fight=whole_fight),
              hooks=kit.hooks, cond_mods=kit.cond_mods)
    return sim.run(), kit, stats


#: Skill rolls per arcana = base (by grade) + enhancement level; a skill rolled
#: again gains another level, up to the pool's cap (official item data).
ARCANA_BASE_ROLLS = {"Common": 1, "Rare": 2, "Legend": 3, "Unique": 4}


def arcana_roll_values(cls, build, scenario, policy, samples: int = 400, seed: int = 11) -> dict:
    """Per arcana slot: DPS value of each skill in its pool at +1..+cap, and the
    expected gain of a Unique arcana at +0 (4 rolls) and +5 (9 rolls)."""
    from .paths import data_file
    path = data_file("global", "arcana_skill_pools.json")
    if not path.exists():
        return {}
    pools = json.loads(path.read_text(encoding="utf-8"))
    cd = ClassData(cls)
    opt = Optimizer(cls, scenario, verbose=False)
    base = opt.evaluate(build, policy)
    gain_cache: dict = {}

    def gains(name, cap):
        if name not in gain_cache:
            sk = cd.by_name.get(name)
            dps = opt.level_gains(build, policy, sk["id"], cap) if sk else [base] * cap
            gain_cache[name] = [100 * (v / base - 1) for v in dps]
        return gain_cache[name]

    rng = random.Random(seed)
    out = {}
    for slug, by_cls in sorted(pools.items()):
        slot = slug.split("-of-")[0]
        if slot in out or cls not in by_cls:
            continue                      # Vigor/Magic variants share the pool
        pool = by_cls[cls]
        cap = pool.get("max_level") or 4
        names = pool["skills"]
        weights = [pool["chances"].get(n, 1 / len(names)) for n in names]
        table = {n: gains(n, cap) for n in names}

        def expected(rolls):
            tot = 0.0
            for _ in range(samples):
                lv: dict = {}
                for n in rng.choices(names, weights, k=rolls):
                    lv[n] = min(cap, lv.get(n, 0) + 1)
                tot += sum(table[n][v - 1] for n, v in lv.items())
            return tot / samples
        out[slot] = {"variants": sorted(x for x in pools if x.startswith(slot + "-of-")),
                     "cap": cap, "skills": table,
                     "expected_unique_0": expected(ARCANA_BASE_ROLLS["Unique"]),
                     "expected_unique_5": expected(ARCANA_BASE_ROLLS["Unique"] + 5)}
    return out


def kr_share_overlap(cls: str, shares: dict) -> dict | None:
    """Overlap (0-1) between simulated damage shares and KR A2DIL top dummy logs.

    KR runs at higher levels with more skills/specializations, so 100% is not
    expected; it is a fidelity indicator for the class kit, not a target.
    """
    from .paths import data_file
    path = data_file("kr", "a2dil", f"{cls}.json")
    if not path.exists():
        return None
    cd = ClassData(cls)
    from .combat.a2log import IMPORT_ONLY_CLASSES
    alias = getattr(kit_module(cls), "SKILL_OF", {}) if cls in IMPORT_ONLY_CLASSES else {}

    def global_id(code):
        # the Brawler's Korean runs name its Rampage variants and chain steps by ids its class data doesn't hold:
        # each counts as the skill it belongs to (0.2.530)
        if cls in IMPORT_ONLY_CLASSES and code not in cd.skills:
            from .meter.a2parser.lookup import has_skill, skill_name
            if has_skill(code):
                name = skill_name(code).replace(" [Rampage]", "")
                hit = cd.by_name.get(alias.get(name, name))
                if hit:
                    return hit["id"]
        return code
    kr: dict = {}
    for v in json.loads(path.read_text(encoding="utf-8"))["skills"].values():
        if v["code"]:
            code = global_id(v["code"])
            kr[code] = kr.get(code, 0.0) + v["mean_share"]
    tot = sum(kr.values()) or 1.0
    kr = {k: v / tot for k, v in kr.items()}
    sim: dict = {}
    for name, v in shares.items():
        base = name.split(" (")[0]
        base = alias.get(base, base)
        s = cd.by_name.get(base) or next((x for n, x in cd.by_name.items() if base.startswith(n)), None)
        if s:
            sim[s["id"]] = sim.get(s["id"], 0.0) + v
    missing = sum(v for k, v in kr.items() if k not in cd.skills)
    return {"overlap": sum(min(sim.get(k, 0.0), kr.get(k, 0.0)) for k in set(sim) | set(kr)),
            "kr_share_not_in_global_data": missing}


def _board_images(cd, build, comm, out: Path, daev_budget: int) -> None:
    cls = cd.cls
    dv = cd.daevanion_levels(build.daevanion)
    board_lines = ["## Skill levels from nodes"]
    board_lines += [f"{cd.skills[k]['name']}: +{v}" for k, v in sorted(dv.items(), key=lambda kv: -kv[1])]
    board_lines += ["", "## Stats from nodes"]
    raw = cd.daevanion_stats(build.daevanion)
    labels = cd.raw.get("stat_labels", {})
    for k, v in sorted(raw.items(), key=lambda kv: -kv[1]):
        rule_pct = k in ("CombatSpeed", "CoolTimeDecrease", "AmplifyAllDamage", "AmplifyCriticalDamage",
                         "AdditionalHitRate", "DecreaseDamage", "DecreaseCriticalDamage", "AdditionalHitResistRate",
                         "PvEAmplifyDamage", "BossNpcAmplifyDamage", "PvEDecreaseDamage", "BossNpcDecreaseDamage",
                         "PvPAmplifyDamage", "PvPDecreaseDamage", "AmplifyWeaponDamage", "DecreaseWeaponDamage")
        board_lines.append(f"{labels.get(k, k)}: +{v / 100:.1f}%" if rule_pct else f"{labels.get(k, k)}: +{v:g}")
    render_boards(cd, build.daevanion, str(out / "images" / "daevanion_optimized.png"),
                  f"{cls.capitalize()} L45 (global) — optimized Daevanion ({build.daevanion_cost(cd)}/{daev_budget} pts)",
                  summary_lines=board_lines, budget=daev_budget)
    if build.ariel_cost(cd):            # the Ariel board, on its own crystal (0.2.381)
        render_boards(cd, build.daevanion, str(out / "images" / "daevanion_ariel.png"),
                      f"{cls.capitalize()} L45 (global) — Ariel board ({build.ariel_cost(cd)} Daevanion Crystal: Ariel)",
                      boards=(ARIEL,), summary_lines=board_lines)
    if comm is None:                    # no typical build to draw (the Brawler, 0.2.530)
        return
    comm_crystal = {n for n in comm.daevanion if cd.node_index[n][0]["name"] in CRYSTAL_BOARDS}
    render_boards(cd, comm_crystal, str(out / "images" / "daevanion_community.png"),
                  f"{cls.capitalize()} L45 — most common global top-player Daevanion (metabot, aggregate)",
                  summary_lines=["## Note", "Aggregate of the most-picked nodes", "(not one player's board)"])


def _build_card(cd, summary: dict, build, policy, out: Path) -> None:
    """Planner-style build card from a summary (also used by ``render``)."""
    try:
        from .model.character import load_loadout, loadout_stats
        from .render.buildcard import render_build_card
        cls, scen_name = summary["class"], summary["scenario"]
        loadout = summary.get("loadout") or f"{cls}_l45_global_median"
        lo = summary.get("loadout_snapshot") or load_loadout(loadout)
        _, bg, kit, _ = prepare(build, SCENARIOS[scen_name](lo))
        eff = bg.effective_levels(cd)
        dv = cd.daevanion_levels(build.daevanion)
        gear = loadout_stats(lo).skill_bonus

        def skill_rows(kind):
            rows = []
            for sid, sk in cd.skills.items():
                if sk["kind"] != kind:
                    continue
                rows.append({"id": sid, "name": sk["name"], "sp": build.sp.get(sid, 1), "daev": dv.get(sid, 0),
                             "gear": gear.get(sid, 0) + build.bonus.get(sid, 0), "eff": eff.get(sid, 1),
                             "specs": [{"id": x, "text": _spec_text(cd, sid, x)} for x in build.specs.get(sid, ())]})
            return sorted(rows, key=lambda r: (-r["eff"], r["name"]))

        stig_rows = [{"id": sid, "name": cd.skills[sid]["name"], "level": lv,
                      "specs": [x["text"] for x in cd.skills[sid]["specs"] if x["unlock"] <= lv]}
                     for sid, lv in build.stigmas.items()]
        notes = {"sync_de": "wait for Delayed Explosion", "in_ee": "inside Element Enhancement",
                 "mp_hi": "only at MP >= 60%"}
        pr = []
        for e in policy:
            k = e[0] if isinstance(e, tuple) else e
            if k not in kit.actions:
                continue
            a = kit.actions[k]
            note = notes.get(e[1], "") if isinstance(e, tuple) else ("filler" if a.is_filler else "")
            # a chain step has no icon or key of its own: its parent's, pressed again while the chain is open
            parent = kit.actions.get(a.chain_of) if a.chain_of else None
            pr.append({"id": (parent or a).skill_id, "label": a.name,
                       "note": f"{parent.name}'s chain" if parent else note})
        names = {k: a.name for k, a in kit.actions.items()}
        chained = {k: kit.actions[a.chain_of].name for k, a in kit.actions.items() if a.chain_of in kit.actions}

        def named(entry, how):
            k = entry.split(" [")[0]
            return names.get(k, entry) + (f" ({how.format(chained[k])})" if k in chained else "")
        st, dps, base, m = summary["stats"], summary["dps"], summary["baseline"], summary["macro"]
        other = next(k for k in dps if k != scen_name)
        stat_lines = [f"Attack (avg / max roll): {st['attack_avg']:.0f} / {st['attack_max']:.0f}",
                      f"Critical Hit: {st['crit_stat']:.0f}  ->  {100 * st['crit_chance_vs_target']:.1f}% crit",
                      f"Double (Smite): {100 * st['double']:.1f}%   Perfect: {100 * st['perfect']:.1f}%",
                      f"Multi-hit: {100 * st['multihit']:.1f}%   Weapon Dmg Boost: {100 * st['weapon_amp']:.0f}%",
                      f"Damage Boost bucket: {100 * st['boost_bucket']:.1f}%",
                      f"Combat Speed: {100 * st['combat_speed']:.1f}%   Cooldown Red.: {100 * st['cdr']:.1f}%",
                      f"DPS  {scen_name}: {dps[scen_name]:,.0f}   {other}: {dps[other]:,.0f}",
                      (f"vs typical top build: {100 * (dps[scen_name] / base['community_optimized_rotation'] - 1):+.1f}%"
                       + (" (unpaused reference)" if summary.get("action_timing") else " (same rotation optimizer)"))
                      if base else "vs typical top build: none for this class yet",
                      f"macro execution: {100 * m['dps_macro'] / m['dps_priority']:.1f}% of ideal priority"]
        links = summary["links"]
        render_build_card(
            str(out / "images" / "build_card.png"),
            title=f"{cls.capitalize()} · Level {summary.get('level') or 45} · Global client data",
            subtitle=f"Optimized for: {scen_name} · Daevanion {build.daevanion_cost(cd)}/{summary['daevanion_budget']}"
                     f" · SP {build.sp_spent()}/{summary.get('budgets', {}).get('skill', 203)}"
                     f" · Stigma {build.stigma_spent()}/{summary.get('budgets', {}).get('stigma', 30)}"
                     f" · Gear: {lo.get('name', loadout).split(' - ')[-1]}",
            skills=skill_rows("active"), passives=skill_rows("passive"), stigmas=stig_rows, priority=pr,
            macro={"steps": [" › ".join(named(y, "{0} again") for y in (x if isinstance(x, list) else [x]))
                             for x in m["steps"]],
                   "manual": [named(x, "{0}'s chain") for x in m["manual"]],
                   "note": ("Hold the macro key; press the manual skills when they come off cooldown."
                            if m["manual"] else "Hold the macro key all fight; steps on cooldown are skipped.")},
            stat_lines=stat_lines, weights=summary["weights"],
            shares=list(summary["shares"].items()), gear=_gear_lines(lo),
            links=[f"{k}: {v[:118]}{'…' if len(v) > 118 else ''}" for k, v in links.items()])
    except Exception as err:  # images are a bonus; never fail the report on them
        print("build card failed:", err)


def build_from_summary(summary: dict):
    """Rebuild ``(Build, policy)`` from a ``build.json`` summary."""
    from .kit.base import Build
    cls = summary["class"]
    cd = ClassData(cls)
    byname = cd.by_name
    data = summary["build"]
    b = Build(cls, int(summary.get("level") or 45))
    b.sp = {byname[k]["id"]: v for k, v in data["sp"].items()}
    b.stigmas = {byname[k]["id"]: v for k, v in data["stigmas"].items()}
    b.specs = {byname[k]["id"]: tuple(x["id"] for x in byname[k]["specs"] if x["text"] in v)
               for k, v in data["specs"].items()}
    b.daevanion = set(data["daevanion_nodes"])
    # bonus levels from gear rolls and arcana cards a community preset names (0.2.328); a personal
    # build carries its own in the loadout's "Gear skill rolls" component instead
    b.bonus = {byname[k]["id"]: v for k, v in (data.get("bonus") or {}).items() if k in byname}
    policy = [e if " [" not in e else (e.split(" [")[0], e.split(" [")[1][:-1]) for e in summary["policy"]]
    from .opt.rotation import with_essentials
    from .kit.common import learned_only
    # a PvP build's priority was searched with the PvP kit: the PvE kit's essential actions (the Templar's Punishing
    # Strike) are not in it and would make the priority invalid there (0.2.384)
    pvp = str(summary.get("scenario", "")).startswith("pvp")
    return b, with_essentials(policy, learned_only(kit_module(cls, pvp=pvp).build_kit(b, cd), cd, b.level))


def rerender(out_dir: str) -> str:
    """Rewrite README.md from build.json (fills fields added after the run)."""
    from .model.character import load_loadout
    from .report_md import write_markdown
    path = Path(out_dir) / "build.json"
    summary = json.loads(path.read_text(encoding="utf-8"))
    cls = summary["class"]
    loadout = summary.get("loadout") or f"{cls}_l45_global_median"
    summary["loadout"] = loadout
    lo = summary.get("loadout_snapshot") or load_loadout(loadout)
    build, policy = build_from_summary(summary)
    from .opt.survival import with_action_timing
    def saved_scenario(name):
        return with_action_timing(SCENARIOS[name](lo), summary.get("survival"))
    (Path(out_dir) / "images").mkdir(parents=True, exist_ok=True)
    if "crit_sensitivity" not in summary:
        summary["crit_sensitivity"] = crit_sensitivity(build, saved_scenario(summary["scenario"]), policy)
        path.write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    if ("kr_fidelity" not in summary or "arcana_rolls" not in summary
            or summary.get("macro", {}).get("model_version") != MODEL_VERSION):
        dummy = saved_scenario("dummy")
        scen = saved_scenario(summary["scenario"])
        summary.setdefault("kr_fidelity", kr_share_overlap(cls, _sim(build, dummy, policy)[0].recorded_shares()))
        summary.setdefault("arcana_rolls", arcana_roll_values(cls, build, saved_scenario(summary["scenario"]), policy))
        summary.pop("arcana_skill_values", None)
        if summary.get("macro", {}).get("model_version") != MODEL_VERSION:
            _, _, kit, stats = prepare(build, scen)
            mp = plan_macro(stats.derived(), kit, policy, scen.target, scen.config)
            summary["macro"] = describe_plan(mp)
        path.write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    _board_images(ClassData(cls), build, typical_build(cls) if has_typical_build(cls) else None, Path(out_dir),
                  summary["daevanion_budget"])
    _build_card(ClassData(cls), summary, build, policy, Path(out_dir))
    return write_markdown(summary, out_dir, extra={
        "gear_lines": _gear_lines(lo), "weapon_compare": summary.get("weapon_compare"),
        "loadout_name": lo.get("name", loadout)})


def crit_sensitivity(build, scenario, policy, midpoint: float = 700.0) -> dict:
    """How the Crit advice moves if launch crit chance is higher than the fitted curve says."""
    from .model import stats as st
    from .opt.statweights import stat_weights
    _, _, kit, stats = prepare(build, scenario)
    d = stats.derived()
    rows = {}
    old = st.CRIT_X0
    for name, x0 in (("fit", old), ("alt", midpoint)):
        st.set_crit_midpoint(x0)
        w = stat_weights(stats, kit, policy, scenario.target, scenario.config)
        crit = next(x for x in w if x["stat"] == "crit")
        rows[name] = {"midpoint": x0, "crit_chance": st.crit_chance(d.crit_stat, scenario.target.crit_resist),
                      "crit_gain_pct": crit["pct"], "crit_rank": [x["stat"] for x in w].index("crit") + 1}
    st.set_crit_midpoint(old)
    return rows


def _spec_text(cd, sid, spid):
    return next((x["text"] for x in cd.skills[sid]["specs"] if x["id"] == spid), str(spid))


def sensitivity(build, scenario, policy, samples: int = 12, spread: float = 0.25, seed: int = 3):
    """Randomly perturb every action time by up to +-spread and compare the fixed policy
    against a re-optimized one: small losses mean the recommendation is robust."""
    rng = random.Random(seed)
    mod = kit_module(build.cls, pvp=scenario.target.is_player)
    base_timing = dict(getattr(mod, "TIMING", {}))
    out = []
    try:
        for _ in range(samples):
            if base_timing:
                for k, v in base_timing.items():
                    mod.TIMING[k] = v * (1 + rng.uniform(-spread, spread))
            cd, b, kit, stats = prepare(build, scenario)
            fixed = Sim(stats.derived(), kit.actions, materialize(policy), scenario.target,
                        scenario.config, hooks=kit.hooks, cond_mods=kit.cond_mods).run().dps
            r = optimize_rotation(stats.derived(), kit, scenario.target, scenario.config,
                                  start=[e for e in policy if not kit.actions[e[0] if isinstance(e, tuple) else e].is_filler],
                                  restarts=0, max_passes=3)
            out.append({"fixed": fixed, "reoptimized": r.dps, "loss_pct": 100 * (1 - fixed / r.dps) if r.dps > 0 else None})
    finally:
        if base_timing:
            mod.TIMING.update(base_timing)
    return out


def run_report(cls: str, out_dir: str, scenario_name: str = "boss", daev_budget: int = 360,
               iterations: int = 3, loadout: str | None = None, verbose: bool = True,
               sp_budget: int | None = None, stigma_points: int | None = None,
               current: object | None = None, progress=None, survival=None, loadout_snapshot: dict | None = None, skill_reserves=None, genus=None, objective="primary", progression=None,
               level: int = 45, initial_build=None, initial_policy: list | None = None,
               ariel_budget: int | None = None, bonus_pool: dict | None = None) -> dict:
    """``current``: a Build (e.g. an imported character) to evaluate and diff against.
    ``ariel_budget``: the Daevanion Crystal: Ariel the search may place on the Ariel board (0.2.381); ``None`` keeps
    the starting build's Ariel nodes as they are.
    ``bonus_pool``: bonus skill levels from gear rolls and arcana cards the search may place itself
    (``{"levels", "per_skill"}``, the most the community server's contributors reported; the bundled presets, 0.2.384).
    The build names where they go, and the typical top build it is compared with gets the same levels.
    ``progress``: optional callback(str) for live phase updates (the app streams these to the UI).
    ``level``: the character's level, which gates its stigma slots, skill levels and boards.
    ``initial_build`` / ``initial_policy``: where the search starts (an imported character's own build and
    rotation, 0.2.376); the result is never below it."""
    t0 = time.time()
    out = Path(out_dir)
    (out / "images").mkdir(parents=True, exist_ok=True)
    loadout = loadout or f"{cls}_l45_global_median"
    from .model.character import load_loadout
    frozen_loadout = copy.deepcopy(loadout_snapshot) if loadout_snapshot is not None else load_loadout(loadout)
    from .opt.genus import apply as apply_genus
    frozen_loadout = apply_genus(frozen_loadout, genus)
    scen = SCENARIOS[scenario_name](frozen_loadout)
    other_name = comparison_scenario(scenario_name)
    other = SCENARIOS[other_name](frozen_loadout)
    from .opt.survival import with_action_timing, action_timing_summary
    baseline_scen, baseline_other = scen, other
    scen, other = with_action_timing(scen, survival), with_action_timing(other, survival)
    cd = ClassData(cls)

    from .opt.weighted import optimizer_for, objective_summary
    opt = optimizer_for(cls, scen, other, objective, daev_budget=daev_budget, verbose=verbose, sp_budget=sp_budget,
                        stigma_points=stigma_points, progress=progress, survival=survival, skill_reserves=skill_reserves,
                        level=level, ariel_budget=ariel_budget, **({"bonus_pool": bonus_pool} if bonus_pool else {}))
    skill_reserves = opt.skill_reserves
    opt.log("Damage objective: " + objective + "; HP and trained-skill reserves remain enforced")
    res = opt.run(iterations=iterations, initial_build=initial_build, initial_policy=initial_policy)
    build, policy = res.build, res.policy

    # baseline: the typical top global build (live statistics) with the best legal
    # specs for its levels, played with the default priority and with an optimized rotation; none for a class whose
    # top players metabot.gg doesn't track (the Brawler, 0.2.530)
    comm = naive = comm_rot = comm_other = None
    if has_typical_build(cls):
        opt.log("Report: scoring the typical top-player build at the same budgets, for comparison")
        comm = typical_build(cls, sp_budget=opt.sp_budget, stigma_points=opt.stigma_points, level=level,
                             daev_budget=daev_budget)
    if comm is not None and bonus_pool:
        # the same bonus levels from gear rolls and arcana cards (none past a skill's last level): the gain is what
        # the allocation and the rotation add
        reach = opt._with_gear(comm).effective_levels(cd)
        comm.bonus = {sid: n for sid, n in ((sid, min(v, (cd.skills[sid].get("max") or 40) - reach.get(sid, 1)))
                                            for sid, v in build.bonus.items()) if n > 0}
    if comm is not None:
        baseline_opt = (optimizer_for(cls, baseline_scen, baseline_other, objective, verbose=False, level=level)
                        if (skill_reserves or {}).get("specs") or (survival or {}).get("action_windows") else opt)
        comm = baseline_opt.optimize_specs(comm, list(kit_module(cls, pvp=scen.target.is_player).build_kit(baseline_opt._with_gear(comm), cd).policy))
        cd_, cb, ckit, cstats = prepare(comm, baseline_scen)
        naive = Sim(cstats.derived(), ckit.actions, ckit.policy, baseline_scen.target, baseline_scen.config,
                    hooks=ckit.hooks, cond_mods=ckit.cond_mods).run()
        comm_rot = optimize_rotation(cstats.derived(), ckit, baseline_scen.target, baseline_scen.config, restarts=2)

    final, kit, stats = _sim(build, scen, policy, record_damage=True)
    final_other, _, _ = _sim(build, other, policy, record_damage=True)
    if comm is not None:
        comm_other, _, _ = _sim(comm, baseline_other, comm_rot.policy)
    # The same rotation stretched over the share of a boss fight the class's recorded players spend pressing
    # nothing or dodging (sim.engine.FIGHT_INACTIVE): a whole fight's DPS beside the rotation's, for the fight
    # scenario of the two that has the party taking damage.
    fight_name = scenario_name if scen.target.party_damage else other_name if other.target.party_damage else None
    fight = _sim(build, scen if fight_name == scenario_name else other, policy, whole_fight=True)[0] if fight_name else None
    if (survival or {}).get("action_windows") and (final.dps <= 0 or final_other.dps <= 0):
        raise ValueError("No outgoing damage fits the action-time schedule; shorten or move the pauses")
    d = stats.derived()
    opt.log("Report: planning the macro and measuring sensitivity")
    macro = plan_macro(d, kit, policy, scen.target, scen.config)
    sens = sensitivity(build, scen, policy, samples=8)

    eff = opt._with_gear(build).effective_levels(cd)
    from .kit.specialties import describe as describe_specialties

    timeline = [(round(t, 2), k) for t, k in final.timeline if t < 30]
    links = {
        "metabot_build": metabot_build_url(cd, build),
        "metabot_daevanion": metabot_daevanion_url(cd, build.daevanion),
        "gamers4life_daevanion": gamers4life_daevanion_url(cls, build.daevanion),
        "gamers4life_build": gamers4life_build_url(cls, build),
    }
    from .model.stats import crit_chance
    stat_summary = {
        "attack_avg": d.attack(), "attack_max": d.attack(perfect=True),
        "crit_stat": d.crit_stat, "crit_chance_vs_target": crit_chance(d.crit_stat, scen.target.crit_resist, midpoint=1024.52 if scen.target.is_player else None),
        "double": d.double, "perfect": d.perfect, "multihit": d.multihit, "boost_bucket": d.amp,
        "weapon_amp": d.weapon_amp, "combat_speed": d.combat_speed, "cdr": d.cdr,
        "accuracy": d.accuracy, "mp_max": d.mp_max,
    }
    summary = {
        "class": cls, "level": level, "scenario": scenario_name, "daevanion_budget": daev_budget,
        "progression": copy.deepcopy(progression),
        "budgets": {"skill": opt.sp_budget, "stigma": opt.stigma_points, "daevanion": daev_budget,
                    **({"ariel": ariel_budget} if ariel_budget is not None else {})},
        **({"bonus_allowance": dict(bonus_pool)} if bonus_pool else {}),
        "dps": {scenario_name: final.dps, other_name: final_other.dps},
        "whole_fight": ({"scenario": fight_name, "dps": fight.dps, "inactive_share": fight.inactive_share,
                         "note": "The rotation stretched over the share of a recorded boss fight the class's players spend "
                                 "pressing nothing or dodging (the public uploads of the log server, 1 November 2026); "
                                 "the optimizer's objective stays the rotation's DPS."}
                        if fight is not None else None),
        "damage_traces": {name: {"version": 1, "duration_s": result.duration, "total": result.total,
                                  "events": result.damage_events}
                          for name, result in ((scenario_name, final), (other_name, final_other))},
        "baseline": ({"community_naive": naive.dps, "community_optimized_rotation": comm_rot.dps,
                      "community_other_scenario": comm_other.dps} if comm is not None else None),
        "build": {"sp": {cd.skills[k]["name"]: v for k, v in sorted(build.sp.items())},
                  "sp_spent": build.sp_spent(), "stigma_spent": build.stigma_spent(),
                  "sp_unspent": max(0, opt.sp_budget - build.sp_spent()),
                  "stigmas": {cd.skills[k]["name"]: v for k, v in build.stigmas.items()},
                  "specs": {cd.skills[k]["name"]: [_spec_text(cd, k, x) for x in v]
                            for k, v in build.specs.items() if v},
                  "daevanion_nodes": sorted(build.daevanion),
                  "daevanion_cost": build.daevanion_cost(cd), "ariel_cost": build.ariel_cost(cd),
                  # bonus levels from gear rolls and arcana cards the build names (a bonus pool's placement)
                  **({"bonus": {cd.skills[k]["name"]: v for k, v in sorted(build.bonus.items()) if v > 0}}
                     if any(v > 0 for v in build.bonus.values()) else {}),
                  "effective_levels": {cd.skills[k]["name"]: v for k, v in eff.items() if v > 1},
                  "specialties": describe_specialties(cd,opt._with_gear(build))},
        "policy": describe(policy),
        "macro": describe_plan(macro),
        "shares": final.shares(), "casts": final.casts, "uptime": final.uptime,
        "opener": timeline, "weights": res.weights, "stats": stat_summary,
        "sensitivity": sens, "links": links, "history": res.history,
        "runtime_s": time.time() - t0,
    }
    from .kit.healing import modelled_healing
    healing = modelled_healing(cls, opt._with_gear(build), cd, d)
    if healing is not None:
        # a healer's modelled healing a minute in a boss fight (0.2.386): its heals at this build's levels and Attack
        summary["healing"] = healing
    summary["objective"] = objective_summary(objective, scenario_name, other_name, summary["dps"],
                                             {scenario_name: scen.config.duration, other_name: other.config.duration})
    from .opt.gear import per_unit
    wc = weapon_compare(build, scen, policy, per_unit(res.weights))
    summary["weapon_compare"] = wc
    summary["loadout"] = loadout
    from .model.character import load_loadout
    summary["loadout_snapshot"] = frozen_loadout
    from .opt.genus import assess as assess_genus
    if genus and genus["enabled"] and progress:
        progress("Scoring saved Genus line contributions on the final build")
    summary["genus"] = assess_genus(genus, build, scen, policy)
    if summary["genus"] is not None:
        from .opt.genus import roll_targets_for
        if progress:
            progress("Genus Insight: scoring what each slot can roll on the final build")
        summary["genus"]["roll_targets"] = roll_targets_for(genus, build, scen, policy)
    from .opt.survival import assessment
    summary["survival"] = assessment(cd, build, survival)
    summary["action_timing"] = action_timing_summary(survival, {scenario_name: scen, other_name: other}, {scenario_name: final, other_name: final_other})
    from .opt.reserves import describe as describe_reserves
    summary["skill_reserves"] = describe_reserves(cd, opt._with_gear(build), skill_reserves)
    opt.log("Report: valuing arcana rolls and critical hit")
    summary["arcana_rolls"] = arcana_roll_values(cls, build, scen, policy)
    summary["crit_sensitivity"] = None if scenario_name.startswith("pvp") else crit_sensitivity(build, scen, policy)
    summary["kr_fidelity"] = (None if scenario_name.startswith("pvp") else      # shares as the logs credit them
                              kr_share_overlap(cls, final_other.recorded_shares() if scenario_name == "boss"
                                               else final.recorded_shares()))
    if scenario_name.startswith("pvp"):
        from .scenarios import PVP_NOTE
        summary["model_note"] = PVP_NOTE
    from .opt.world import is_world
    if is_world(scen):
        from .opt.world import assess as assess_world
        if progress:
            progress("World PvP: scoring survival and crowd control on the final build")
        world = assess_world(cls, build, scen, policy)
        typical = assess_world(cls, comm, baseline_scen, comm_rot.policy) if comm is not None else None
        summary["world_pvp"] = {**world, "typical_build": {k: typical[k] for k in
                                                           ("score", "dps", "alive_share", "acting_share", "effective_hp",
                                                            "control_s_per_min", "controlled_self")} if typical else None}
        summary["objective"] = {"kind": "world", "weights": {scenario_name: 1.0}, "components": {scenario_name: world["dps"]},
                                "score": world["score"], "durations": {scenario_name: scen.config.duration},
                                "label": "World PvP score (DPS x share of the fight survived x share not controlled)",
                                "note": world["note"]}
        summary["model_note"] = world["note"]
    (out / "build.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")

    # ---- images
    opt.log("Report: drawing the build images")
    _board_images(cd, build, comm, out, daev_budget)
    _build_card(cd, summary, build, policy, out)
    from .report_md import write_markdown
    from .model.character import load_loadout
    write_markdown(summary, str(out), extra={"gear_lines": _gear_lines(frozen_loadout), "weapon_compare": wc,
                                             "loadout_name": frozen_loadout.get("name", loadout)})
    if verbose:
        print(f"report written to {out} in {time.time() - t0:.0f}s")
    return summary


def _roll_expectation(item: dict, n_rolls: int, best: int = 0, pu: dict | None = None) -> dict:
    """Expected stats from an item's random rolls (or the ``best`` most valuable ones)."""
    import re as _re
    from .model.character import LABEL_MAP
    pool = []
    for r in item.get("random", []):
        if r["stat"] not in LABEL_MAP:
            continue
        field, scale = LABEL_MAP[r["stat"]]
        nums = [float(x.replace(",", "")) for x in _re.findall(r"[\d,.]+", r["range"])]
        if not nums:
            continue
        pct = "%" in r["range"]
        if pct and scale == 1:
            continue
        ch = float(r["chance"].rstrip("%") or 0) / 100
        pool.append((field, sum(nums) / len(nums) * scale, ch))
    out: dict[str, float] = {}
    if best and pu:
        pool.sort(key=lambda x: -pu.get(x[0], 0.0) * x[1])
        for field, val, _ in pool[:best]:
            out[field] = out.get(field, 0.0) + val
        return out
    tot = sum(ch for _, _, ch in pool) or 1.0
    for field, val, ch in pool:
        out[field] = out.get(field, 0.0) + n_rolls * val * ch / tot
    return out


def weapon_compare(build, scenario, policy, pu) -> list[dict]:
    import copy
    from .model.character import load_loadout
    from .paths import read_json
    items = read_json("global", "items.json")
    base_lo = load_loadout(scenario.loadout) if isinstance(scenario.loadout, str) else scenario.loadout
    main = next((c for c in base_lo["components"] if c["slot"] == "Main hand"), None)
    if build.cls != "sorcerer" or main is None:   # weapon tables below are spellbooks
        return []
    variants = [(f"{main['item']} (this loadout)", None)]
    rt = items.get("rupture-tome", {})
    lg = items.get("ludras-grimoire", {})
    if rt:
        core = {"weapon_min": 248 + 60, "weapon_max": 276 + 60, "crit": 100, "accuracy": 100}
        variants.append(("Rupture Tome +10, average rolls", {**core, **_roll_expectation(rt, 4)}))
        variants.append(("Rupture Tome +10, 3 best rolls", {**core, **_roll_expectation(rt, 4, best=3, pu=pu)}))
    if lg:
        core = {"weapon_min": 473 + 110, "weapon_max": 525 + 110, "crit": 100, "accuracy": 100}
        variants.append(("Ludra's Grimoire +10, average rolls", {**core, **_roll_expectation(lg, 3)}))
        variants.append(("Ludra's Grimoire +10, 3 best rolls", {**core, **_roll_expectation(lg, 3, best=3, pu=pu)}))
    rows, base = [], None
    for name, stats in variants:
        lo = copy.deepcopy(base_lo)
        if stats:
            for comp in lo["components"]:
                if comp["slot"] == "Main hand":
                    comp["stats"] = stats
                    comp["item"] = name
        sc = replace(scenario, loadout=lo)
        r, _, _ = _sim(build, sc, policy)
        if base is None:
            base = r.dps
        rows.append({"name": name, "dps": r.dps, "gain": r.dps / base - 1, "stats": stats})
    return rows


def _gear_lines(loadout: str | dict) -> list[str]:
    from .model.character import load_loadout
    lo = load_loadout(loadout) if isinstance(loadout, str) else loadout
    return [f"{c['slot']}: {c['item']}" for c in lo.get("components", [])]
