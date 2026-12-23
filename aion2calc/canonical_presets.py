"""Mode-scoped common-loadout preset scoring, independent of client-reported DPS.

The server owns the policy. Budget observations are not a game maximum and do
not silently change this comparison's resources. These scores compare builds
within a class, mode and scope; they are not player rankings or win rates.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math

from .kit.base import ClassData
from .model.character import load_loadout
from .opt.bonus import trim, valid_pool
from .paths import list_names, bundled_model_data
from .presets import BUDGETS, InvalidPreset, candidate as legacy_candidate, parse

MODEL_VERSION = "0.3.15"  # Bump for evaluator/model changes, not capture/UI releases.
# 0.3.0: hand-written kits for all eight classes (was sorcerer only) — see aion2calc/kit/.
# Changes every class's modeled rotation, so the server re-scores all presets under it.
# 0.3.3: kit action times measured from recorded casts (0.2.307) and each class's recorded
# hit positions on bosses (0.2.308).
# 0.3.4: the Spiritmaster's summon cycle, Smashing Blow after Rending Blow, the Cleric's Thunder
# and Lightning and woven basic attacks (0.2.309).
# 0.3.5: the Cleric's Earth Punishment crits and specializations; target Damage Tolerance
# reductions in the damage formula (0.2.310).
# 0.3.6: no evaluator change. The bundled builds were regenerated under the 0.3.5 model (0.2.311);
# a server keeps a scope's winner until the scope changes, so the new scope makes it re-seed
# from the stored winners and the regenerated builds.
# 0.3.7: the Templar kit measured from five recorded Templars (0.2.315): Punishing Strike as
# Pummel's chain press, the basic-attack chain one step a press and woven, Doom Shield's
# Judgment window, measured action times; the bundled Templar build is regenerated.
# 0.3.8: a Cleric's heals take their recorded share of a boss fight, Earth's Retribution is never
# pressed twice running, and the Templar's lone basic-chain step is measured (0.2.317); the
# bundled Cleric build is regenerated.
# 0.3.9: the Gladiator and Chanter kits measured from the log server's uploads (0.2.319): per-press
# chain values and rates, certain-crit specializations, the recorded MP economy, Incandescent Blow
# limited by its MP with Bursting Blow as its own chain, the Chanter's heals; the bundled Gladiator and
# Chanter builds are regenerated.
# 0.3.10: the Templar's support stigmas and passives from their tooltips (0.2.320): Taunt's Shrink, Noble
# Armor's x1.5 Insulting Roar and Fury, Fury's PvE Damage Boost on Block in a boss fight, Battlefield
# Banner's specializations, Pummel's Punishment cooldown cut, woven Vicious Strikes carrying its
# specializations and Shield Rush only after the recorded dodges; from the recordings, Annihilate's +100% on
# a boss and Punishment's damage over time, and the Gladiator's measured MP a basic step; the bundled
# Templar build is regenerated.
# 0.3.12: bonus skill levels from gear rolls and arcana cards (0.2.328). A policy can carry the highest
# bonus levels the server's contributors reported (``bonus``: the total and the most on one skill); a
# preset then names the skills to put them on (``build.bonus``), so skills pass level 14 and reach the
# fifth supporting effect (16) and the third slot (20). A build's own levels are still trained with points.
# 0.3.13: the Templar's Poach action time measured again from 72 recorded Templars (0.2.355): 0.43 s,
# was 0.50. The bundled Templar build never presses it, so it is unchanged.
# 0.3.14 (0.2.558): the evaluator changes since 0.2.355, which kept 0.3.13: the stagger skills, Multi-Hit (and none
# on procs and summon hits, 0.2.544), Illusive Clone and the boss parries; Season 2's data and kits for every class
# (0.2.518-0.2.530), its element damage (0.2.523), its PvE-only changes kept out of PvP (0.2.532), the options and
# damage over time read from tooltips (0.2.535-0.2.545), and the boss kits' consecutive uses (0.2.557). Each
# class's data fingerprint changed with Season 2 too, so a scope opened since then is opened again once.
# 0.3.15 (0.2.563): the 23 December 2026 patch: PvP damage halved, so a PvP score from before it reads twice as high as
# the same build's now; a sixth stigma slot, the Sorcerer's, the Cleric's and the Brawler's PvE damage changes and the
# Spirits' share of Combat Speed; and a stigma search that finds better levels for five and six slots.
VERSION = 2
POLICY_VERSION = 1
MODES = {"pve": ("boss", "dummy"), "pvp": ("pvp", "pvp_burst")}
NOTE = ("Common-loadout damage comparison with fixed example budgets, not verified progression maxima. "
        "Each scenario contributes 50% of modeled DPS. Scores compare only the same class, mode and scope. "
        "Personal gear, Genus lines, HP reserves and trained skill constraints are not comparison inputs. "
        "The canonical build is the best evaluated eligible candidate, not proof of a global optimum.")


def _digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


@bundled_model_data
def _context(cls: str, mode: str, budgets: dict | None = None, bonus: dict | None = None):
    """``bonus`` = the bonus-level allowance ``{"levels", "per_skill"}`` the server observed for the class
    (gear rolls and arcana cards); None scores builds with no bonus levels, as before 0.3.12."""
    if not isinstance(cls, str) or cls not in list_names("global", "classes"):
        raise InvalidPreset("unknown class")
    if not isinstance(mode, str) or mode not in MODES:
        raise InvalidPreset("choose pve or pvp")
    observed = budgets is not None or bonus is not None
    budgets = dict(BUDGETS) if budgets is None else budgets
    if (not isinstance(budgets, dict) or set(budgets) != set(BUDGETS)
            or any(type(v) is not int or not 0 <= v <= 10000 for v in budgets.values())):
        raise InvalidPreset("invalid comparison point budgets")
    if bonus is not None and not valid_pool(bonus):
        raise InvalidPreset("invalid comparison bonus-level allowance")
    cd = ClassData(cls)
    loadout_name = f"{cls}_l45_global_median"
    lo = copy.deepcopy(load_loadout(loadout_name))
    policy = {"version": 2 if observed else POLICY_VERSION, "model": MODEL_VERSION, "class": cls, "mode": mode,
              "budgets": dict(budgets), "loadout": loadout_name,
              "loadout_fingerprint": _digest(lo),
              "data_fingerprint": _digest({"class": cd.raw, "hit_profiles": cd.hit_profiles}),
              "score_kind": "weighted_modeled_dps", "weights": {s: .5 for s in MODES[mode]},
              "durations": {s: 30 if s == "pvp_burst" else 180 for s in MODES[mode]},
              "calibration": "disabled", "note": NOTE}
    if bonus is not None:
        policy["bonus"] = dict(bonus)
    if observed:
        policy["note"] = ("Common-loadout comparison using the highest server-reported resources for this class, "
                          "pooled across available region/build contexts. Reports and allocated lower bounds are not verified game caps. "
                          + ("Bonus skill levels from gear rolls and arcana cards are allowed up to the highest reported total and per-skill count; "
                             "a preset names the skills to put them on. " if bonus is not None else "")
                          + "Each scenario contributes 50% of modeled DPS. Scores compare only the same class, mode and scope. "
                          "Personal gear, Genus and survival constraints are excluded. Best evaluated eligible candidate, not proof of a global optimum.")
    if mode == "pvp":
        from .scenarios import PVP_NOTE
        policy["model_note"] = PVP_NOTE
    policy["scope"] = _digest(policy)
    return policy, lo


def scoring_policy(cls: str, mode: str, budgets: dict | None = None, bonus: dict | None = None) -> dict:
    """Publish the exact comparison scope without exposing local inventory."""
    return _context(cls, mode, budgets, bonus)[0]


def candidate_bonus(cls: str, summary: dict, allowance: dict | None) -> dict:
    """The bonus levels a candidate carries, by skill name: the summary's own (``build.bonus``), else
    the skill rolls of its loadout snapshot (a personal build's gear and arcana), cut to the policy's
    allowance; none without an allowance."""
    data = summary.get("build") or {}
    bonus = {k: v for k, v in data.get("bonus", {}).items()} if isinstance(data.get("bonus"), dict) else {}
    if not bonus and allowance:
        cd = ClassData(cls)
        snapshot = summary.get("loadout_snapshot")
        for comp in (snapshot.get("components") or []) if isinstance(snapshot, dict) else []:
            rolls = ((comp.get("stats") or {}) if isinstance(comp, dict) else {}).get("skill_bonus") or {}
            for sid, lv in rolls.items() if isinstance(rolls, dict) else []:
                s = cd.skills.get(int(sid)) if str(sid).isdigit() else None
                if s and s["kind"] != "stigma" and type(lv) is int and lv > 0:
                    bonus[s["name"]] = bonus.get(s["name"], 0) + lv
    return trim(bonus, allowance)


@bundled_model_data
def candidate(summary: dict, policy: dict | None = None) -> dict:
    """Only allocations and priority leave the source character's report."""
    if not isinstance(summary, dict):
        raise InvalidPreset("missing build summary")
    if summary.get("survival") or summary.get("skill_reserves") or (summary.get("genus") or {}).get("stats"):
        raise InvalidPreset("personal constraints or Genus allocations require a separate common-loadout optimization")
    scenario = summary.get("scenario", "boss")
    if scenario not in ("boss", "dummy", "pvp", "pvp_burst"):
        raise InvalidPreset("unsupported preset scenario")
    mode = "pvp" if scenario.startswith("pvp") else "pve"
    cls = summary.get("class")
    policy = policy or scoring_policy(cls, mode)
    if not isinstance(policy, dict):
        raise InvalidPreset("missing preset scoring policy")
    if policy.get("class") != cls or policy.get("mode") != mode or not isinstance(policy.get("scope"), str):
        raise InvalidPreset("preset policy does not match class and mode")
    if cls not in list_names("global", "classes"):
        raise InvalidPreset("unknown class")
    build = legacy_candidate(summary)["build"]
    build["scenario"] = MODES[mode][0]
    bonus = candidate_bonus(cls, summary, policy.get("bonus"))
    if bonus:
        build["build"]["bonus"] = bonus
    else:
        build["build"].pop("bonus", None)
    return {"format": "a2preset", "version": VERSION, "class": cls, "mode": mode,
            "scope": policy["scope"], "build": build}


@bundled_model_data
def evaluate(document: dict, budgets: dict | None = None, bonus: dict | None = None) -> dict:
    """Recompute the weighted score using only the server's current policy."""
    from .learn import uncalibrated
    if not isinstance(document, dict) or document.get("format") != "a2preset" or document.get("version") != VERSION:
        raise InvalidPreset("not an a2preset v2 document")
    cls, mode = document.get("class"), document.get("mode")
    policy, lo = _context(cls, mode, budgets, bonus)
    if document.get("scope") != policy["scope"]:
        raise InvalidPreset("preset scoring scope changed; fetch the current policy and resubmit")
    with uncalibrated():
        return _evaluate(document, policy, lo)


def _evaluate(document: dict, policy: dict, lo: dict) -> dict:
    from .model.stats import crit_chance
    from .opt.rotation import describe
    from .report import _sim, _spec_text
    from .run import prepare
    from .scenarios import SCENARIOS
    from .kit.specialties import describe as describe_specialties

    primary, secondary = MODES[policy["mode"]]
    legacy = {"format": "a2preset", "version": 1, "class": document["class"], "build": document.get("build")}
    build, rotation = parse(legacy, scenario_name=primary, loadout_snapshot=lo, budgets=policy["budgets"],
                            bonus=policy.get("bonus"))
    scen = SCENARIOS[primary](lo)
    first, _, _ = _sim(build, scen, rotation)
    second, _, _ = _sim(build, SCENARIOS[secondary](lo), rotation)
    dps = {primary: first.dps, secondary: second.dps}
    if any(not math.isfinite(x) or x <= 0 for x in dps.values()):
        raise InvalidPreset("preset produces no finite damage in one or more comparison scenarios")
    score = sum(policy["weights"][s] * x for s, x in dps.items())
    cd, geared, _, stats = prepare(build, scen)
    d = stats.derived()
    return {"class": build.cls, "level": 45, "mode": policy["mode"], "scenario": primary,
            "loadout": policy["loadout"], "loadout_snapshot": copy.deepcopy(lo),
            "budgets": dict(policy["budgets"]), "daevanion_budget": policy["budgets"]["daevanion"],
            "dps": dps, "score": score, "scoring_policy": copy.deepcopy(policy),
            "model_note": policy.get("model_note"),
            "build": {"sp": {cd.skills[k]["name"]: v for k, v in build.sp.items()},
                      "stigmas": {cd.skills[k]["name"]: v for k, v in build.stigmas.items()},
                      "specs": {cd.skills[k]["name"]: [_spec_text(cd, k, x) for x in v] for k, v in build.specs.items()},
                      "daevanion_nodes": sorted(build.daevanion), "sp_spent": build.sp_spent(),
                      "stigma_spent": build.stigma_spent(), "daevanion_cost": build.daevanion_cost(cd),
                      "bonus": {cd.skills[k]["name"]: v for k, v in sorted(build.bonus.items()) if v > 0},
                      "effective_levels": {cd.skills[k]["name"]: v for k, v in geared.effective_levels(cd).items()},
                      "specialties": describe_specialties(cd, geared)},
            "policy": describe(rotation), "shares": first.shares(),
            "opener": [(round(t, 2), k) for t, k in first.timeline if t < 30],
            "stats": {"attack_avg": d.attack(), "crit_stat": d.crit_stat,
                      "crit_chance_vs_target": crit_chance(d.crit_stat, scen.target.crit_resist,
                                                       midpoint=1024.52 if scen.target.is_player else None),
                      "cdr": d.cdr, "combat_speed": d.combat_speed, "boost_bucket": d.amp,
                      "double": d.double, "perfect": d.perfect, "multihit": d.multihit, "weapon_amp": d.weapon_amp},
            "evaluation": {"model": MODEL_VERSION, "scope": policy["scope"], "policy_version": policy["version"]}}
