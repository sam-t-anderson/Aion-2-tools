"""Local app server (standard library only).

    python -m aion2calc app          # opens http://127.0.0.1:8765

On launch it starts the database sync in the background (new items, skills,
classes), serves the game-styled UI from ``app/static`` and a small JSON API.
Long jobs (optimizing a character) run in worker threads; the UI polls them.
"""
from __future__ import annotations

import hashlib
import html
from functools import wraps
import ipaddress
import json
import mimetypes
import os
import re
import threading
import time
import traceback
import urllib.parse
import urllib.request
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from ..paths import home, list_names, logs_dir, results_dir
from . import views

STATIC = Path(__file__).resolve().parent / "static"
mimetypes.add_type("font/woff2", ".woff2")
ICON_HOSTS = ("metabot.gg", "assets.playnccdn.com", "profileimg.plaync.com", "a2dil.com")
# aion2hub.com's item icons by id: the Pantheon decorations' pictures, which the native interface reads through the
# icon cache (0.2.445; the web page loads them itself). Nothing else of that site.
AION2HUB_ICON = re.compile(r"/api/icon/items/[0-9]{1,12}")


def icon_allowed(u: str) -> bool:
    """Whether the icon cache fetches an address: a picture on one of the icon hosts, or an aion2hub.com item icon."""
    parsed = urllib.parse.urlparse(u)
    host = parsed.hostname or ""
    if host == "aion2hub.com":
        return (parsed.scheme == "https" and parsed.port is None and not parsed.query and not parsed.fragment
                and not parsed.username and bool(AION2HUB_ICON.fullmatch(parsed.path)))
    return any(host == h or host.endswith("." + h) for h in ICON_HOSTS)


def bundled_icon(u: str) -> Path | None:
    """The copy of an icon the app ships, named for its address by tools/export_game_assets.py, or None. The class data
    names skill icons by metabot.gg's image resizer, whose ``src`` is that address."""
    parsed = urllib.parse.urlparse(u)
    if parsed.hostname == "metabot.gg" and parsed.path == "/api/image":
        u = urllib.parse.parse_qs(parsed.query).get("src", [u])[0]
    f = STATIC / "game-assets" / (hashlib.sha256(u.encode()).hexdigest()[:24] + ".webp")
    return f if f.is_file() else None


SYNC = {"sync": None, "thread": None}
JOBS: dict[str, dict] = {}
_jobs_lock = threading.RLock()
_MODEL_LOCK = threading.RLock()
_COMPARISON_JOBS: dict[tuple[str, str], str] = {}


def _model_action(fn):
    @wraps(fn)
    def run(*args, **kwargs):
        acquired = _MODEL_LOCK.acquire(blocking=False)
        if not acquired and kwargs.get("log"):
            kwargs["log"]("Waiting for another model calculation to finish")
        if not acquired:
            _MODEL_LOCK.acquire()
        try:
            return fn(*args, **kwargs)
        finally:
            _MODEL_LOCK.release()
    return run


# ----------------------------------------------------------------------- jobs
def start_job(kind: str, fn, *args, **kwargs) -> str:
    jid = uuid.uuid4().hex[:12]
    job = {"id": jid, "kind": kind, "status": "running", "started": time.time(), "log": [], "result": None}
    with _jobs_lock:
        JOBS[jid] = job

    def run():
        try:
            job["result"] = fn(*args, log=job["log"].append, **kwargs)
            if kind in ("optimize-character", "optimize-class", "advice"):
                from .history import capture
                try:
                    job["history_id"] = capture(kind, job["result"])
                except (OSError, ValueError) as exc:
                    job["log"].append("Result completed, but could not save history: " + str(exc))
            job["status"] = "done"
        except Exception as err:
            job["status"] = "error"
            job["error"] = f"{type(err).__name__}: {err}"
            job["log"].append(traceback.format_exc())
        job["finished"] = time.time()

    threading.Thread(target=run, daemon=True, name=f"job-{kind}").start()
    return jid


def start_asset_reindex():
    from ..db.assets import reindex
    with _jobs_lock:
        for job in JOBS.values():
            if job["kind"] == "asset-reindex" and job["status"] == "running":
                return job["id"]
        return start_job("asset-reindex", reindex)


def start_sync(force: bool = False, budget_s: float | None = 900) -> None:
    from ..db.sync import Sync
    cur = SYNC.get("sync")
    if cur and cur.state.running:
        return
    s = Sync(force=force, budget_s=budget_s)
    SYNC["sync"], SYNC["thread"] = s, s.start_background()


# -------------------------------------------------------------------- actions
_PRIORITY_JOBS: dict[str, str] = {}

@_model_action
def _priority_job(summary, log):
    from .stat_priority import for_summary
    log("Calculating weighted upgrade gains with the saved rotation")
    return for_summary(summary)

def build_view_at(path):
    summary = _summary_at(path)
    job_id = None
    if not summary.get("weights"):
        key = hashlib.sha256(json.dumps(summary, sort_keys=True, default=str).encode()).hexdigest()
        with _jobs_lock:
            job_id = _PRIORITY_JOBS.get(key)
            job = JOBS.get(job_id, {})
            if job.get("status") == "done":
                summary = {**summary, "weights":job["result"]}
                job_id = None
            elif not job:
                job_id = start_job("stat-priority", _priority_job, summary)
                _PRIORITY_JOBS[key] = job_id
    view = views.build_view(summary)
    if job_id:
        view["weight_job"] = job_id
    return view


def _summary_at(path: str) -> dict:
    if path.startswith("community-v2:"):
        from ..combat.preset_sync import cached_presets
        for row in cached_presets():
            if path == f"community-v2:{row['class']}:{row['mode']}":
                return {**row["build"], "preset_checked_at": row["checked_at"], "preset_source": "community"}
        raise FileNotFoundError(path)
    if path.startswith("community:"):
        from ..paths import read_json
        cls = path.partition(":")[2]
        if cls not in list_names("global", "classes"):
            raise FileNotFoundError(path)
        return read_json("community_presets", f"{cls}.json")["build"]
    p = Path(path) / "build.json"
    if not any(p.resolve().is_relative_to(r.resolve()) for r in views.result_roots()) or not p.exists():
        raise FileNotFoundError(path)
    return json.loads(p.read_text(encoding="utf-8"))


@_model_action
def act_character_import(body: dict, log) -> dict:
    from ..charopt import evaluate_current, import_character
    log("importing from the official site")
    imp = import_character(body["character_id"], int(body["server_id"]), body.get("region", "nae"),
                           progress=log, use_cache=float(body.get("cache", 0)))
    log("scoring the build as it is")
    ev = evaluate_current(imp, progress=log)
    _contribute_character_points(body, imp, ev, log)
    return views.character_view(imp, ev)


def _skill_bonus_observation(imp) -> dict:
    """The bonus skill levels the collected character's gear carries, for the point observation:
    ``{"gear": {skill name: levels}, "arcana": {skill name: levels}}`` from the skill options rolled on its
    equipment and the options of its arcana cards (the official profile lists both per item). The server
    keeps the highest total and the most on one skill per class, so community presets can place that
    many (0.2.328). Only names of the class's known non-stigma skills; never an item, name or id."""
    from ..kit.base import ClassData
    cd = ClassData(imp.cls)
    out = {"gear": {}, "arcana": {}}
    systems = getattr(imp, "systems", None) or {}
    for key, rows in (("gear", systems.get("equipment") or []), ("arcana", systems.get("arcana") or [])):
        for row in rows:
            for entry in (row.get("skills") or []) if isinstance(row, dict) else []:
                try:
                    name, level = entry[0], int(entry[1])
                except (TypeError, ValueError, IndexError):
                    continue
                skill = cd.by_name.get(name)
                if skill and skill["kind"] != "stigma" and level > 0:
                    out[key][skill["name"]] = out[key].get(skill["name"], 0) + level
    return {k: v for k, v in out.items() if v}


def _point_observation(body: dict, imp, points: dict, source: str) -> dict:
    """The anonymous ``/api/v1/progression`` body: class, region, game version, the point totals and,
    since 0.2.328, the bonus skill levels the character's gear rolls and arcana cards give."""
    observation = {"class": imp.cls, "region": body.get("region", ""), "game_patch": body.get("game_patch", ""),
                   "points": {k: points[k] for k in ("skill", "stigma", "daevanion")}, "source": source}
    if type(points.get("ariel")) is int and 0 <= points["ariel"] <= 10000:
        # the Ariel board's Daevanion Crystal: Ariel (0.2.381); servers before it take the three totals and ignore it
        observation["points"]["ariel"] = points["ariel"]
    bonus = _skill_bonus_observation(imp)
    if bonus:
        observation["skill_bonus"] = bonus
    return observation


def _contribute_character_points(body: dict, imp, ev: dict, log) -> None:
    """Share the collected character's observed point allocations with the community
    "highest observed build points", on by default (``community_contribute_character``).

    Collecting a character in the My Character tab previously submitted nothing — only
    running an Optimize did — so a user who just imported never appeared in the server's
    observed totals. This sends the same anonymous ``profile_lower_bound`` observation an
    optimize would (class, region, game version and the skill/stigma/Daevanion points the
    profile has spent, plus the skill levels its gear rolls and arcana cards give; no name,
    character id, IP or build detail). Best-effort: a missing server, an opt-out, or any
    failure just means nothing is sent, and it never raises."""
    try:
        if ui_settings().get("community_contribute_character", True) is False:
            return
        from ..charopt import at_level_cap
        if not at_level_cap(imp):
            return
        points = ev.get("budgets") if isinstance(ev, dict) else None
        if not isinstance(points, dict) or any(
                type(points.get(k)) is not int or not 0 <= points[k] <= 10000
                for k in ("skill", "stigma", "daevanion")):
            return
        from ..combat import share
        if not str(share.effective().get("url") or "").strip():
            return
        share.community_request("/api/v1/progression", _point_observation(body, imp, points, "profile_lower_bound"))
        log("Shared your build's point totals and gear skill levels with the community (anonymous).")
    except Exception as exc:   # a community beacon must never break collecting a character
        log("Could not share point totals: " + str(exc))


#: optimization modes -> scenario (World PvP: several players, survival-weighted; ``opt.world``)
MODES = {"pve": "boss", "pvp": "pvp", "world": "pvp_world"}


@_model_action
def act_character_optimize(body: dict, log) -> dict:
    from ..charopt import import_character, optimize_character
    mode = body.get("mode", "pve")
    if mode not in MODES:
        raise ValueError("Choose PvE, PvP or World PvP optimization")
    scenario = MODES[mode]
    objective = body.get("objective", "primary")
    if objective not in ("primary", "balanced"):
        raise ValueError("Choose primary or balanced damage optimization")
    imp = import_character(body["character_id"], int(body["server_id"]), body.get("region", "nae"),
                           progress=log, use_cache=3600)
    out = results_dir() / "characters" / imp.loadout_name()[5:]
    if mode == "pvp":
        out = out / "pvp"
        from ..scenarios import PVP_NOTE
        log(PVP_NOTE)
    elif mode == "world":
        out = out / "world_pvp"
        from ..opt.world import note
        log(note())
    log(f"optimizing {mode.upper()} under the same resources (writes {out})")
    # One pass by default keeps the in-app optimize responsive (serial, no process pool when packaged);
    # the big gains are in pass 1 plus the final polish. The CLI can pass more for an exhaustive search.
    summ = optimize_character(imp, str(out), iterations=int(body.get("iterations", 1)), scenario_name=scenario, progress=log, budgets=body.get("budgets"), survival=body.get("survival", {"preserve_hp": True}), skill_reserves=body.get("skill_reserves"), genus=body.get("genus"), objective=objective)
    best = json.loads((out / "build.json").read_text(encoding="utf-8"))
    cur = json.loads((out / "current" / "build.json").read_text(encoding="utf-8"))
    from ..combat import share
    from ..charopt import at_level_cap, level_cap
    if not at_level_cap(imp):
        # The community's point totals and presets are for characters at the level cap; a lower
        # character's would set the class's comparison budgets (the highest reported) on their own.
        cap = level_cap(imp.cls)
        log(f"Point totals are shared only from level-{cap} characters; not submitted.")
        points = {"skipped": f"below level {cap}"}
        preset = {"submitted": False, "reason": f"only level-{cap} builds are compared"}
    else:
        log("Submitting anonymous point observations…")
        try:
            points = share.community_request("/api/v1/progression", _point_observation(
                body, imp, summ["budgets"], "user_reported" if body.get("budgets") else "profile_lower_bound"))
            log("Community point observations updated.")
        except Exception as exc:
            points = {"error": str(exc)}
            log("Could not submit point observations: " + str(exc))
        from ..combat.preset_sync import submit as submit_canonical
        preset = submit_canonical(best)
        if preset is None:
            preset = share.submit_preset(best)
    if preset.get("submitted"):
        log("Community preset updated." if preset.get("accepted") else preset.get("reason", "Current community preset retained."))
    elif preset.get("reason"):
        log("community preset was not submitted: " + preset["reason"])
    return {"summary": summ, "optimized": views.build_view(best), "current_build": cur["build"],
            "path": str(out), "diff": (out / "DIFF.md").read_text(encoding="utf-8"), "preset": preset, "point_observation": points}


def start_comparison(body: dict) -> str:
    from ..canonical_presets import scoring_policy
    cls, mode = body.get("class"), body.get("mode")
    scoring_policy(cls, mode)  # Reject unknown input before queuing a worker.
    key = (cls, mode)
    with _jobs_lock:
        previous = _COMPARISON_JOBS.get(key)
        if previous and JOBS.get(previous, {}).get("status") == "running":
            return previous
        jid = start_job("community-comparison", act_community_comparison, {"class": cls, "mode": mode})
        _COMPARISON_JOBS[key] = jid
        return jid


@_model_action
def act_community_comparison(body: dict, log) -> dict:
    from .community_comparison import generate
    from ..combat.preset_sync import submit
    summary, reused = generate(body["class"], body["mode"], progress=log)
    log("Common comparison saved; submitting anonymous allocations")
    submission = submit(summary)
    if submission is None:
        submission = {"submitted": False, "reason": "The configured server does not support mode-specific common comparisons"}
    log(submission.get("reason") or ("Community preset updated" if submission.get("accepted") else "Current community preset retained"))
    return {"class": body["class"], "mode": body["mode"], "score": summary["score"],
            "dps": summary["dps"], "model": summary["evaluation"]["model"],
            "reused": reused, "submission": submission}


def act_preset_refresh(body: dict, log) -> dict:
    from ..combat.preset_sync import sync, cached_presets
    log("Checking community presets")
    started = time.time()
    changed = sync()
    rows = cached_presets()
    checked = bool(rows) and max(row["checked_at"] for row in rows) >= started
    return {"changed": changed, "checked": checked}


def _class_point_budgets(body: dict) -> dict:
    """The skill, stigma, Daevanion and Ariel budgets of a class optimization: the body's, else the highest totals the
    server reports for the class. The Ariel board's Daevanion Crystal: Ariel (0.2.381) is optional: without the body's
    or a server-reported total, none is spent."""
    from ..combat.share import community_request
    fields = {"skill": "skill_points", "stigma": "stigma_points", "daevanion": "daevanion"}
    result = {key: body.get(field) for key, field in fields.items()}
    ariel = body.get("ariel")
    missing = any(value is None for value in result.values())
    if missing or ariel is None:
        query = urllib.parse.urlencode({"class": body["class"]})
        try:
            observations = community_request("/api/v1/progression?" + query).get("observations", [])
        except Exception:
            if missing:
                raise
            observations = []
        rows = [r for r in observations if r.get("class_name") == body["class"]
                and all(type(r.get(k)) is int and 0 <= r[k] <= 10000 for k in fields)]
        if missing:
            if not rows:
                raise ValueError("No server-reported resources available; supply skill, stigma and Daevanion budgets explicitly")
            for key in result:
                if result[key] is None:
                    result[key] = max(row[key] for row in rows)
        if ariel is None:
            ariel = max((r["ariel"] for r in rows if type(r.get("ariel")) is int and 0 <= r["ariel"] <= 10000), default=0)
    result["ariel"] = ariel
    if any(type(value) is not int or not 0 <= value <= 10000 for value in result.values()):
        raise ValueError("Point budgets must be integers from 0 to 10000")
    return result


@_model_action
def act_optimize_class(body: dict, log) -> dict:
    from ..report import run_report
    cls = body["class"]
    mode = body.get("mode", "pve")
    if mode not in MODES:
        raise ValueError("Choose PvE, PvP or World PvP optimization")
    scenario = MODES[mode]
    out = results_dir() / (body.get("out") or {"pvp": f"{cls}_l45_pvp", "world": f"{cls}_l45_world_pvp"}.get(mode, f"{cls}_l45"))
    if not out.resolve().is_relative_to(results_dir().resolve()):
        raise ValueError("out must stay inside the results folder")
    points = _class_point_budgets(body)
    log(f"optimizing {cls} (this takes several minutes)")
    run_report(cls, str(out), scenario_name=scenario, iterations=int(body.get("iterations", 2)), loadout=body.get("loadout"),
               sp_budget=points["skill"], stigma_points=points["stigma"],
               daev_budget=points["daevanion"], ariel_budget=points["ariel"], verbose=False, progress=log)
    summary = _summary_at(str(out))
    from ..combat.preset_sync import submit as submit_canonical
    from ..combat.share import submit_preset
    log("Submitting eligible anonymous allocations for common-loadout comparison")
    submission = submit_canonical(summary)
    if submission is None:
        submission = submit_preset(summary)
    return {**views.build_view(summary), "preset_submission": submission}


@_model_action
def encounter_view(enc_id: int) -> dict:
    from ..combat.analyze import analyze, vs_optimal, vs_top
    from ..db import store
    enc = store.encounter(store.connect(), enc_id)
    if not enc:
        raise FileNotFoundError(enc_id)
    a = analyze(enc)
    try:
        a["vs_optimal"] = vs_optimal(enc)
    except Exception as err:
        a["vs_optimal"] = {"error": str(err)}
    try:
        a["vs_top"] = vs_top(enc)
    except Exception as err:
        a["vs_top"] = {"error": str(err)}
    a["id"] = enc_id
    from ..combat.logs import path_of
    f = path_of(enc_id)
    a["file"] = str(f) if f else None
    return a


@_model_action
def act_encounter_import(body: dict, log) -> dict:
    from ..combat import adapters, logs
    player = body.get("player") or None
    if body.get("ref"):
        log("reading the log")
        enc = adapters.load(body["ref"].strip(), player=player)
    elif body.get("text"):
        enc = adapters.from_text(body["text"], name=body.get("name"), player=player)
    else:
        raise ValueError("send a log link (ref) or file contents (text)")
    eid, path = logs.save(enc)
    log(f"saved to {path}")
    try:
        from .. import learn
        learn.update(eid)
        if enc.get("meta", {}).get("learning_excluded"):
            log("Partial capture saved for review; excluded from optimizer calibration.")
    except Exception as err:                  # learning never blocks an import
        log(f"not used for calibration: {err}")
    log("analyzing")
    return encounter_view(eid)


_UPDATE: dict = {}
#: the latest published release of the app (GitHub's public API, no account needed)
RELEASES_API = "https://api.github.com/repos/sam-t-anderson/Aion-2-tools/releases/latest"
#: A successful release check is trusted this long.
UPDATE_MAX_AGE_S = 3600
#: A failed one (no network yet right after Windows starts, GitHub unreachable or rate-limited) is
#: retried this soon -- it used to read as "up to date" for six hours, so the update prompt never came.
UPDATE_RETRY_S = 120
#: A freshly opened app window re-checks once the last check is this old, so reopening the app from
#: the tray (the same process) or a quick restart sees a release published while it was running.
UPDATE_FRESH_S = 600
#: The Settings "Check now" button re-checks at most this often.
UPDATE_FORCE_S = 15


def update_info(wait: bool = False, fresh: bool = False, force: bool = False) -> dict | None:
    """A newer release of the app, checked in the background so a slow or unreachable network
    never holds up the page (see the ``UPDATE_*`` intervals; one check runs at a time)."""
    now = time.time()
    running = _UPDATE.get("thread")
    if _UPDATE.get("running") and running is not None:
        if wait:
            running.join(8)               # a check already under way: let a waiting caller see it end
        return _UPDATE.get("info")
    age = now - _UPDATE.get("at", 0)
    due = (age >= (UPDATE_MAX_AGE_S if _UPDATE.get("ok") else UPDATE_RETRY_S)
           or fresh and age >= UPDATE_FRESH_S or force and age >= UPDATE_FORCE_S)
    if due:
        t = threading.Thread(target=_check_update, daemon=True)
        _UPDATE.update(at=now, running=True, thread=t)
        t.start()
        if wait:
            t.join()
    return _UPDATE.get("info")


def _update_module():
    from .. import update
    return update


def apply_update_on_close() -> bool:
    """As the app exits: install the update downloaded in the background once it has closed, unless the player
    turned "Update when the app closes" off (0.2.353). Never raises."""
    try:
        return _update_module().apply_on_close(ui_settings().get("update_on_close", True) is not False)
    except Exception:                     # noqa: BLE001 - the app is closing either way
        traceback.print_exc()
        return False


def update_state() -> dict:
    """What the last release check found, for the page: still checking, when it finished, and why
    it failed (a failed check is not "up to date")."""
    return {"checking": bool(_UPDATE.get("running")), "checked_at": _UPDATE.get("checked_at"),
            "error": _UPDATE.get("error")}


def _check_update() -> None:
    info, error = None, None
    try:
        from .. import __version__
        req = urllib.request.Request(RELEASES_API, headers={"Accept": "application/vnd.github+json",
                                                            "User-Agent": f"aion2calc/{__version__}"})
        with urllib.request.urlopen(req, timeout=5) as r:
            rel = json.load(r)
        version = str(rel.get("tag_name") or "").lstrip("v")
        if version and _vt(version) > _vt(__version__):
            info = {"version": version, "url": rel.get("html_url")}
            from .. import update
            update.poke(version)          # a release newer than the one downloading or waiting: download that one
    except Exception as exc:   # noqa: BLE001 - offline or rate-limited: retried soon, never raised
        error = f"{type(exc).__name__}: {exc}"[:200]
    finally:
        # A failed check keeps what an earlier one found: a network blip must not hide an update.
        _UPDATE.update(info=_UPDATE.get("info") if error else info, ok=error is None, error=error,
                       checked_at=time.time(), running=False)


def _vt(v: str) -> tuple:
    return tuple(int(x) for x in str(v).split(".")[:3] if x.isdigit())


def _imported(key: str):
    from ..db import store
    from ..sources.character import from_profile
    ch = store.character(store.connect(), key)
    if not ch:
        raise FileNotFoundError(f"character {key} is not imported")
    return from_profile(ch)


def character_faction(key) -> str | None:
    """``"elyos"`` or ``"asmodian"`` for an imported character, from its official profile; None when
    unknown (the titles a screen read finds tell it then)."""
    if not key:
        return None
    try:
        return _imported(str(key)).systems.get("faction")
    except Exception:  # noqa: BLE001 - not imported, or an old profile: the title pages tell the faction
        return None


def _inventory(key: str) -> tuple:
    from ..plan import inventory as INV
    imp = _imported(key)
    inv = INV.from_character(imp)
    INV.save(inv)
    return imp, inv


@_model_action
def act_advice(body: dict, log) -> dict:
    from ..plan.advisor import advise, folder, write_markdown
    imp, inv = _inventory(body["character"])
    adv = advise(imp, inv, progress=log, genus_mix=body.get("genus_mix"))
    adv["inventory_snapshot"] = {"genus": inv.get("genus", {})}
    adv["file"] = str(write_markdown(adv, folder(imp)))
    return json.loads(json.dumps(adv, default=str))


def inventory_post(path: str, body: dict) -> dict:
    from ..plan import inventory as INV
    imp, inv = _inventory(body["character"])
    if path.endswith("/add"):
        INV.add(inv, body["slug"], body.get("enchant") or 0, body.get("rolls") or None,
                body.get("skills") or [], body.get("note"), strict=True)
    elif path.endswith("/update"):
        INV.update(inv, body.get("id"), body.get("enchant"), body.get("rolls"), body.get("skills"), body.get("note"))
    elif path.endswith("/remove"):
        INV.remove(inv, body["id"])
    elif path.endswith("/genus"):
        from ..plan.genus import validate_state
        inv["genus"] = validate_state(body.get("genus", {}))
    elif path.endswith("/titles"):
        inv["titles_owned"] = [t.strip() for t in body.get("titles") or [] if t and t.strip()]
    INV.save(inv)
    return inv


def _discord_done_page(out: dict) -> bytes:
    """What the browser shows when Discord's sign-in comes back to the app."""
    status = out.get("status")
    if status == "approved":
        name = (out.get("account") or {}).get("name") or ""
        text = f"Signed in with Discord{' as ' + name if name else ''}. Return to Aion 2 Calc; you can close this tab."
    elif status == "pending":
        text = "Discord has not confirmed this sign-in yet. Return to Aion 2 Calc, which keeps waiting."
    elif status == "expired":
        text = "No Discord sign-in is waiting in Aion 2 Calc. Start it again from the app's Account page."
    else:
        text = out.get("error") or "The Discord sign-in ended. Start it again from the app's Account page."
    return ("<!doctype html><html lang=\"en\"><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width\">"
            "<title>Aion 2 Calc</title><body style=\"font:16px system-ui,sans-serif;margin:3em auto;max-width:36em;padding:0 1em\">"
            f"<h1 style=\"font-size:1.3em\">Aion 2 Calc</h1><p>{html.escape(text)}</p></body></html>").encode("utf-8")


# --------------------------------------------------------------------- server
# The overlay's background modes and its animated row effects (0.2.364): the card as always, the top portion
# only (header, metric buttons, the target panel and its bars, the Odyle, Shugo and Nightmare lines), or none
# (the rows, bars and text alone over the game). The effects are drawn by overlay.css; "none" turns one off.
OVERLAY_BG_MODES = ("card", "top", "none")
OVERLAY_COSMETICS = ("none", "gold", "rainbow", "ember", "frost", "aether", "starlight")
# The actions the app takes only for its own interface: a request must come from this computer and name the app's own
# address in ``Origin``, as its web pages do in a browser and the native windows do through ``AppApi.post(origin=True)``
# (an application screenshot; the storage maintenance's cleans).
ORIGIN_ONLY = ("/api/screenshot", "/api/maintenance")


class Handler(BaseHTTPRequestHandler):
    server_version = "aion2calc"

    def log_message(self, fmt, *args):  # quiet console
        pass

    def _send(self, code: int, body: bytes, ctype: str = "application/json", cache: int = 0):
        # A content type can be derived from a request-controlled filename/URL suffix;
        # accept only a well-formed MIME token so no CR/LF can split the response header.
        if not re.fullmatch(r"[\w.+-]+/[\w.+-]+(?:;[\w.+= -]+)?", ctype or ""):
            ctype = "application/octet-stream"
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        if cache:
            self.send_header("Cache-Control", f"max-age={cache}")
        else:
            self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code: int = 200):
        self._send(code, json.dumps(obj, default=str, ensure_ascii=False).encode("utf-8"))

    def _body(self) -> dict:
        n = int(self.headers.get("Content-Length") or 0)
        # the two requests that carry a picture: an app screenshot, a game screenshot to read (screenread)
        if self.path.split("?", 1)[0] in ("/api/screenshot", "/api/screen-read") and not 0 <= n <= 28 * 1024 * 1024:
            raise ValueError("The request exceeds 28 MiB.")
        # a roadmap test report can carry a screenshot of up to 8 MB (roadmap_reports.py)
        if self.path.split("?", 1)[0] == "/api/roadmap-diagnostics" and not 0 <= n <= 12 * 1024 * 1024:
            raise ValueError("The request exceeds 12 MiB.")
        return json.loads(self.rfile.read(n) or b"{}") if n else {}

    def _refusal(self) -> str | None:
        """Why a request from a web page on another site is refused, or None to serve the request.

        Any page open in the player's browser can send requests to this port (and the browser sends a POST
        without asking first, if it looks like a form), so a site could otherwise change the settings,
        swap the log server or quit the app. A browser names the page's site in ``Origin``: the app's own
        pages are served (the same address as ``Host``), and so are programs that are not browsers, which
        send no ``Origin`` (the overlay and launcher, the smoke test). ``Host`` must be this computer's own
        name, localhost or an IP address: a site that points its own domain name at 127.0.0.1 would pass
        the ``Origin`` check as its own address (DNS rebinding) and then read the answers too."""
        host = self.headers.get("Host")
        if host is not None:
            try:
                name = urllib.parse.urlsplit("//" + host).hostname or ""
                if name != "localhost":
                    ipaddress.ip_address(name)
            except ValueError:
                return "This request requires the local application origin (it named another host)."
        origin = self.headers.get("Origin")
        if origin is not None and (host is None or urllib.parse.urlsplit(origin).netloc.lower() != host.lower()):
            return "This request requires the local application origin."
        return None

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(url.query).items()}
        refusal = self._refusal()
        if refusal:
            return self._json({"error": f"PermissionError: {refusal}"}, 403)
        try:
            self.route_get(url.path, q)
        except FileNotFoundError:
            self._json({"error": "not found"}, 404)
        except PermissionError as err:
            self._json({"error": f"PermissionError: {err}"}, 403)
        except Exception as err:
            self._json({"error": f"{type(err).__name__}: {err}"}, 500)

    def do_POST(self):
        url = urllib.parse.urlparse(self.path)
        refusal = self._refusal()
        if refusal:                      # refused unread: HTTP/1.0 closes the connection after the answer
            return self._json({"error": f"PermissionError: {refusal}"}, 403)
        try:
            self.route_post(url.path, self._body())
        except PermissionError as err:
            self._json({"error": f"PermissionError: {err}"}, 403)
        except Exception as err:
            self._json({"error": f"{type(err).__name__}: {err}"}, 500)

    # ---------------------------------------------------------------- GET
    def route_get(self, path: str, q: dict):
        if path in ("/", "/index.html"):
            return self._page("index.html")
        if path == "/overlay":
            # The Pet Tracker window (?view=pets) has a page of its own; every other view is the meter overlay's.
            return self._page("pet-overlay.html" if q.get("view") == "pets" else "overlay.html")
        if path == "/overlay-background":
            # The user's chosen overlay background photo, stored locally (never in ui.json).
            for name in ("overlay-background.png", "overlay-background.jpg"):
                f = home() / name
                if f.exists():
                    return self._send(200, f.read_bytes(),
                                      "image/png" if name.endswith(".png") else "image/jpeg", cache=60)
            return self._send(404, b"", "text/plain")
        if path == "/overlay-event-sound":
            # The user's custom event-notification sound, stored locally (never in ui.json).
            for name, ctype in (("overlay-event-sound.mp3", "audio/mpeg"), ("overlay-event-sound.ogg", "audio/ogg"),
                                ("overlay-event-sound.wav", "audio/wav"), ("overlay-event-sound.webm", "audio/webm")):
                f = home() / name
                if f.exists():
                    return self._send(200, f.read_bytes(), ctype, cache=60)
            return self._send(404, b"", "text/plain")
        if path == "/static/aoe-shapes.json":
            # the measured boss skill areas: the log server's nightly catalog when it is newer than the bundled one (0.2.366)
            from . import aoe_catalog
            return self._send(200, aoe_catalog.current_bytes(), "application/json; charset=utf-8")
        if path.startswith("/static/"):
            return self._static(path[len("/static/"):])
        if path == "/api/status":
            from ..db.sync import status
            s = SYNC.get("sync")
            from .. import __version__
            return self._json({"sync": s.state.as_dict() if s else None, "db": status(), "home": str(home()),
                               "app": "aion2calc", "version": __version__, "pid": os.getpid(),
                               "update": update_info(fresh=bool(q.get("fresh"))), "update_state": update_state(),
                               "update_prompt": ui_settings().get("auto_update", True),
                               # the quiet update (0.2.353): its download, and whether it installs as the app closes
                               "update_download": _update_module().background_state(),
                               "update_on_close": ui_settings().get("update_on_close", True) is not False})
        if path == "/api/assets":
            from ..db.assets import report
            from .image_health import report as image_report
            data = report()
            data["desktop_image_proxy"] = image_report()
            return self._json(data)
        if path == "/api/classes":
            # the class picker: not a class scored only for imported characters (the Brawler, 0.2.530) while it has
            # no median gear or typical build to plan with; it joins once the sync brings its top players (0.2.551)
            from ..scenarios import import_only
            return self._json([c for c in list_names("global", "classes") if not import_only(c)])
        if path == "/api/history":
            from .history import discover_legacy, recent, path as history_path
            if q.get("id"):
                from ..combat.unnamed import relabel     # what a meter of 0.2.354 or earlier saved as "???"
                return self._json(relabel(json.loads(history_path(q["id"]).read_text(encoding="utf-8"))))
            discover_legacy()
            return self._json(recent())
        if path == "/api/planner/presets":
            return self._json(views.planner_presets())
        if path == "/api/results":
            return self._json(views.list_results())
        if path == "/api/build":
            return self._json(build_view_at(q["path"]))
        if path == "/api/character/search":
            from ..sources import official
            return self._json(official.search(q["name"], region=q.get("region", "nae")))
        if path == "/api/characters":
            from ..db import store
            return self._json(store.characters(store.connect()))
        if path == "/api/encounters":
            from ..db import store
            return self._json(store.encounters(store.connect(), q.get("class")))
        if path == "/api/community":
            from ..combat.share import community_request
            return self._json(community_request(q.get("path", "")))
        if path == "/api/gathering":
            # The Gathering page (Game): what this computer recorded, from the local gathering log
            from ..combat import gathering
            return self._json({**gathering.summary(), "sharing": gathering.enabled()})
        if path == "/api/account/discord-done":
            # Discord's sign-in comes back here, in the player's browser on this computer (account.discord_start)
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Discord sign-in returns only to the computer running the app")
            from ..combat import account
            return self._send(200, _discord_done_page(account.discord_finish(q.get("a2handoff"), q.get("a2error"))),
                              "text/html; charset=utf-8")
        if path == "/api/sessions/reconstruction":
            from ..combat.sessions import reconstruct
            return self._json(reconstruct(q.get("file", ""), int(q.get("first", 1)), int(q.get("last", 1))))
        if path == "/api/sessions":
            from ..combat.sessions import recent, recent_page, path as session_path
            if q.get("fingerprint"):
                return self._json({"fingerprint": hashlib.sha256(session_path(q["fingerprint"]).read_bytes()).hexdigest()})
            if q.get("file"):
                # A recording an earlier app saved is shown under the zone names the catalog uses now, and one a
                # meter before 0.2.399 saved with its heals over time as what each tick took (0.2.404).
                from ..combat.unnamed import rebuild_heals, rename_zones
                doc = rename_zones(json.loads(session_path(q["file"]).read_text(encoding="utf-8")))
                rebuild_heals(doc)
                return self._json(doc)
            if q.get("paged"):
                return self._json(recent_page(int(q.get("offset", 0)), int(q.get("limit", 25)), q.get("archive", "")))
            return self._json(recent())
        if path == "/api/meter/log":
            from .meter_runner import runner
            return self._json(runner().review_log())
        if path == "/api/inventory":
            return self._json(_inventory(q["character"])[1])
        if path == "/api/advice/last":
            from ..plan.advisor import last
            return self._json(last(*_inventory(q["character"])))
        if path == "/api/ui":
            return self._json(ui_settings())
        if path == "/api/interface":
            # What the interfaces keep (0.2.482): the browser's storage and the native window's, for this computer only.
            if not self._local():
                raise PermissionError("the interfaces' data is read only on the computer running the app")
            from .interface_store import values
            return self._json({"values": values()})
        if path == "/api/update":
            from .. import __version__
            from .. import update
            return self._json({"current": __version__, "info": update.available(), "kind": update.install_kind()})
        if path == "/api/patch-notes":           # what's new: once after an update, or this version's on request
            from . import patch_notes
            return self._json(patch_notes.pending(force=bool(q.get("force"))))
        if path == "/api/npcap":
            from . import npcap
            return self._json(npcap.status())
        if path == "/api/capture/setup":
            from . import capture_setup
            return self._json(capture_setup.status())
        if path == "/api/overlay/commands":
            # Fast one-shot command channel for the overlay (hotkey-driven). Tiny and uncached
            # (_send marks JSON no-store) so the overlay sees a bumped counter within its poll
            # interval. Until 0.2.330 this passed a keyword _json does not take and answered 500
            # on every poll, so Open overlay never reloaded an overlay that was already open.
            return self._json(dict(OVERLAY_COMMANDS))
        if path == "/api/meter/installations":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Game installations are available only on this computer")
            from ..meter.metadata import installation_options
            return self._json(installation_options())
        if path == "/api/meter/interfaces":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("capture interfaces are available only on this computer")
            from ..meter.a2parser.capture import interface_details
            rows = interface_details()
            return self._json({"interfaces": [row["name"] for row in rows], "devices": rows})
        if path == "/api/upload-queue":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Upload recovery is local to this computer")
            from ..combat import upload_queue
            return self._json(upload_queue.load())
        if path == "/api/log-ownership":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Private upload credentials are local to this computer")
            from ..combat.ownership import entries
            return self._json(entries())
        if path == "/api/identity-claims":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Identity credentials are local to this computer")
            from ..combat.identity import entries
            return self._json(entries())
        if path == "/api/account":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("The account is managed on the computer running the app")
            from ..combat import account
            return self._json(account.status())
        if path == "/api/logserver":
            from ..combat import share
            st = share.effective()
            return self._json({k: v for k, v in st.items() if k != "key"} | {"has_key": bool(st.get("key"))})
        if path == "/api/plans/saved":
            return self._json(saved_plans())
        if path == "/api/plans/bosses":
            from ..combat.share import plan_request
            return self._json(plan_request(bosses=True))
        if path == "/api/plans":
            from ..combat.share import plan_request
            return self._json(plan_request(plan_id=q.get("id"), boss=q.get("boss"), npc=q.get("npc")))
        if path == "/api/meter/diagnostics":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("diagnostics are available only on this computer")
            name = q.get("name", "")
            folder = (home() / "diagnostics").resolve()
            target = folder / name
            if (not name.startswith("meter-") or not name.endswith(".zip")
                    or Path(name).name != name or target.resolve().parent != folder or not target.is_file()):
                raise FileNotFoundError(name)
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition", f'attachment; filename="{name}"')
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
            return
        if path == "/api/logserver/check":
            # Probe the server from this computer (not the browser): no CORS or https/http limits, and it
            # tests the path uploads actually use, so the answer is honest.
            from ..combat import share
            url = q.get("url") or share.effective().get("url") or ""
            if not url:
                return self._json({"ok": False, "detail": "no log server is set"})
            try:
                info = share.discover(url)
                return self._json({"ok": True, "name": info.get("name"),
                                   "auth_required": bool((info.get("auth") or {}).get("required")),
                                   "software": {k:v for k,v in (info.get("software") or {}).items()
                                                if k in ("server", "analyzer") and isinstance(v,str) and len(v)<80}})
            except Exception as err:           # noqa: BLE001 - report the reason to the user
                return self._json({"ok": False, "url": url, "detail": f"{type(err).__name__}: {err}"})
        if path == "/api/calibration":
            from .. import learn
            cal = learn.calibration(q.get("class", ""))
            return self._json({"calibration": cal, "summary": learn.summary(cal)})
        if path == "/api/maintenance":
            from ..maintenance import inventory
            return self._json(inventory())
        if path == "/api/logs":
            return self._json({"folder": str(logs_dir()), "files": len(list(logs_dir().glob("*.json")))})
        if path.startswith("/api/encounters/"):
            return self._json(encounter_view(int(path.rsplit("/", 1)[1])))
        if path == "/api/items":
            from ..db import store
            return self._json(store.items(store.connect(), q.get("category"), q.get("class"), q.get("search"),
                                          int(q.get("limit", 200))))
        if path.startswith("/api/items/") and path.endswith("/options"):
            # What the Gear page's item panel may set on a catalog item for a class.
            from ..db import store
            from ..plan import inventory as INV
            it = store.item(store.connect(), path[len("/api/items/"):-len("/options")])
            if not it:
                raise FileNotFoundError(path)
            return self._json(INV.options(it, q.get("class") or None))
        if path.startswith("/api/items/"):
            from ..db import store
            return self._json(store.item(store.connect(), path.rsplit("/", 1)[1]) or {})
        if path.startswith("/api/jobs/"):
            job = JOBS.get(path.rsplit("/", 1)[1])
            if not job:
                raise FileNotFoundError
            return self._json({k: v for k, v in job.items() if k != "log"} | {"log": job["log"][-12:]})
        if path == "/api/rtss":
            return self._json(rtss_state())
        if path == "/api/pettracker":
            from . import pettracker
            return self._json(pettracker.service().state(collection=q.get("collection") == "1"))
        if path.startswith("/api/pettracker/portrait/") and path.endswith(".png"):
            return self._pettracker_portrait(path[len("/api/pettracker/portrait/"):-len(".png")])
        if path == "/api/radar":
            return self._json(radar_state())
        if path == "/api/screen-read":
            from ..screenread import service
            try:
                since = int(q.get("since") or 0)
            except ValueError:
                since = 0
            return self._json(service.status(since))
        if path == "/api/screen-read/titles":
            from ..screenread import service
            return self._json(service.title_summary(faction=character_faction(q.get("character"))))
        if path == "/api/meter":
            from .meter_runner import runner
            current = runner()
            try:
                overlay = q.get("view") == "latest"
                return self._json(current.status(follow_latest=overlay, compact=overlay))
            except Exception as exc:
                current.record_status_failure(exc)
                raise
        if path == "/api/roadmap-diagnostics":
            # Roadmap diagnostics (0.2.559): on or off, whether the account may upload, the queue and recent uploads
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Diagnostic uploads are managed on this computer")
            return self._json(_roadmap_status())
        if path == "/api/meter/marks":
            # the marks and candidates of this capture, and whether marking is on (diagnostic recording enabled, 0.2.366)
            from .meter_runner import runner
            r = runner()
            return self._json({"marks": [dict(m) for m in r.marks], "labels": list(r.MARK_LABELS),
                               "enabled": r.marking_enabled(), "recording": r.recording_active()})
        if path == "/api/meter/player":
            # The overlay's player panel (0.2.364): one player of the live view in depth, by the row key the
            # snapshot gave; null when the view no longer holds that player.
            from .meter_runner import runner
            key = str(q.get("key") or "")
            if not key or len(key) > 64:
                raise ValueError("key names a player row of the live view")
            return self._json({"player": runner().player_detail(key, follow_latest=q.get("view") == "latest")})
        if path == "/api/icon":
            return self._icon(q.get("u", ""))
        raise FileNotFoundError(path)

    # --------------------------------------------------------------- POST
    def route_post(self, path: str, body: dict):
        if path in ORIGIN_ONLY:
            port = self.server.server_address[1]
            allowed = {f"http://127.0.0.1:{port}", f"http://localhost:{port}", f"http://[::1]:{port}"}
            if self.client_address[0] not in ("127.0.0.1", "::1") or self.headers.get("Origin") not in allowed:
                raise PermissionError("This action requires the local application origin.")
            if path == "/api/screenshot":
                from .screenshots import save
                return self._json(save(body))
            if body.get("action") == "caches":
                from ..maintenance import clean_caches
                return self._json(clean_caches())
            if body.get("action") == "updates":
                from ..update import cleanup_updates
                return self._json(cleanup_updates())
            raise ValueError("Choose caches or updates cleanup.")
        if path == "/api/upload-queue":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Upload recovery is local to this computer")
            from ..combat import upload_queue
            return self._json(upload_queue.save(body))
        if path == "/api/log-ownership":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Private upload credentials are local to this computer")
            from ..combat import ownership
            action = body.get("action")
            if action == "import":
                return self._json(ownership.merge(body.get("owners")))
            row = ownership.clean(body.get("owner"))
            if action == "forget":
                return self._json(ownership.forget(row["server"],row["id"]))
            return self._json(ownership.request(row,action,body.get("visibility"),body.get("statement")))
        if path == "/api/pettracker":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Pet Tracker is controlled only on the computer running the app")
            from .pettracker import PetTrackerError
            try:
                return self._json(pettracker_control(body))
            except (PetTrackerError, TimeoutError) as err:     # Pet Tracker's own words, e.g. "Pin limit reached…"
                return self._json({"error": str(err)}, 400)
        if path == "/api/radar":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("the Hidden Cube radar listens on this computer only")
            return self._json(radar_control(body))
        if path == "/api/screen-read":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("the game screen is read on this computer only")
            from ..screenread import service
            return self._json(service.control(body, faction=character_faction(body.get("character"))))
        if path == "/api/history":
            from .history import save
            return self._json({"id": save(body)})
        if path == "/api/sessions/share":
            from ..combat.sessions import path as session_path
            from ..combat.share import upload, effective
            raw = session_path(body["file"]).read_bytes()
            if body.get("fingerprint") and hashlib.sha256(raw).hexdigest() != body["fingerprint"]:
                raise ValueError("File changed since fingerprint verification; clear the queue and review it again.")
            doc = json.loads(raw)
            if body.get("completed_only"):
                from .meter_runner import runner
                current = runner()
                with current.lock:
                    active = current.running and current.session_file == body["file"]
                # A checkpoint saved while capture was still running is superseded by the later,
                # fuller save of the same part; uploading it creates a duplicate log on the server
                # for the same (archive id, part). ``capture_active`` is that signal. The part's
                # ``archive.closed`` flag is not: the final part of a recording saved by
                # 0.2.252-0.2.283 was left un-closed, and refusing it blocked sharing finished runs.
                if active or doc.get("meta", {}).get("capture_active") is True:
                    raise ValueError("Active or unfinished checkpoints are excluded from batch upload; stop capture or review and publish this part individually.")
                settings = effective()
                if body.get("server") != settings.get("url"):
                    raise ValueError("Upload server changed. Start a new batch with the intended server.")
                return self._json(upload(doc, url=settings["url"], key=settings.get("key"), visibility=body.get("visibility"), request_id=body.get("request_id")))
            return self._json(upload(doc, visibility=body.get("visibility")))
        if path == "/api/community":
            from ..combat.share import community_request
            return self._json(community_request(body.get("path", ""), body.get("body")))
        if path == "/api/sessions":
            from ..combat.sessions import save
            from ..combat.a2log import validate
            doc = validate(body["log"])
            save(doc, body["file"])
            return self._json(doc)
        if path == "/api/plans":
            from ..combat.share import plan_request
            return self._json(plan_request(body.get("plan"), body.get("visibility", "unlisted"), body.get("id"), body.get("owner")))
        if path == "/api/plans/saved":
            return self._json(save_plans(body.get("plans")))
        if path == "/api/assets/reindex":
            return self._json({"job": start_asset_reindex()})
        if path == "/api/sync":
            start_sync(force=bool(body.get("force")), budget_s=body.get("budget", 900))
            return self._json({"ok": True})
        if path == "/api/character/profile":
            from ..sources.profile_snapshot import lookup
            return self._json(lookup(body.get("player") or {},body.get("region")))
        if path == "/api/build/evaluate":
            from ..build_drafts import evaluate
            if not _MODEL_LOCK.acquire(blocking=False):
                raise ValueError("Another model calculation is running; try evaluation again when it finishes")
            try:
                return self._json(evaluate(body))
            finally:
                _MODEL_LOCK.release()
        if path == "/api/character/import":
            return self._json({"job": start_job("import", act_character_import, body)})
        if path == "/api/character/opponent-pressure":
            from ..opt.survival import opponent_pressure
            return self._json(opponent_pressure(body.get("result"), body.get("metric"), body.get("scale"), body.get("window_s"), body.get("method", "average")))
        if path == "/api/character/pressure":
            from ..opt.survival import recorded_pressure
            return self._json(recorded_pressure(body.get("log"), body.get("segment"), body.get("target"), body.get("window_s", 5)))
        if path == "/api/character/optimize":
            return self._json({"job": start_job("optimize-character", act_character_optimize, body)})
        if path == "/api/planner/presets/contribute":
            return self._json({"job": start_comparison(body)})
        if path == "/api/planner/presets/refresh":
            return self._json({"job": start_job("preset-refresh", act_preset_refresh, body)})
        if path == "/api/optimize":
            return self._json({"job": start_job("optimize-class", act_optimize_class, body)})
        if path == "/api/encounters/import":
            return self._json({"job": start_job("encounter", act_encounter_import, body)})
        if path == "/api/log-ownership":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Private upload credentials are local to this computer")
            from ..combat.ownership import entries
            return self._json(entries())
        if path == "/api/account":
            return self._account(body)
        if path == "/api/identity-claims":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Identity credentials are local to this computer")
            from ..combat import account, identity
            if body.get("action") != "replace":
                raise ValueError("Unknown identity action")
            saved = identity.replace(body.get("claims"))
            account.attach_claims_quietly()      # a claim joins the signed-in account at once
            return self._json(saved)
        if path == "/api/logserver":
            from ..combat import share
            st = share.dismiss_visibility_notice() if body.get("action") == "notice-seen" else \
                share.save_settings(body.get("url"), body.get("key"), body.get("visibility"))
            return self._json({k: v for k, v in st.items() if k != "key"} | {"has_key": bool(st.get("key"))})
        if path == "/api/overlay":
            from .overlay_launch import launch, close, close_view
            if body.get("action") == "hide" and body.get("view") == "pets":
                # The Pet Tracker window's Hide turns its setting off, so Settings and the hotkey agree with it,
                # and puts back Pet Tracker's own overlay if the window had hidden it.
                from ..paths import write_user_json
                cur = ui_settings()
                cur["pettracker_overlay"] = False
                write_user_json(cur, "ui.json")
                close_view("pets")
                pettracker_sync()
                return self._json({"hidden": True})
            if body.get("action") == "hide":
                # The meter overlay's Hide closes every overlay window; a companion window's Hide (the
                # Party-DPS overlay, the radar's window) closes that window alone.
                view = body.get("view")
                close_view(view) if isinstance(view, str) and view in ("party", "radar", "players") else close()
                return self._json({"hidden": True})
            port = self.server.server_address[1]
            # Open overlay while it is open asks the overlay to reload its page (a blank one comes back).
            return self._json(launch(f"http://127.0.0.1:{port}/overlay", reload_if_open=True))
        if path == "/api/overlay/health":
            # The overlay page's own errors, into the overlay log beside the watchdog's notes.
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("the overlay log is written only on this computer")
            return self._json(overlay_health_note(body))
        if path.startswith("/api/encounters/") and path.endswith("/share"):
            from ..combat import share
            return self._json(share.share_encounter(int(path.split("/")[3]), visibility=body.get("visibility")))
        if path == "/api/advice":
            return self._json({"job": start_job("advice", act_advice, body)})
        if path.startswith("/api/inventory/"):
            return self._json(inventory_post(path, body))
        if path == "/api/overlay/background":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("the overlay background is set only on the computer running the app")
            return self._json(set_overlay_background(body))
        if path == "/api/overlay/event-sound":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("the overlay event sound is set only on the computer running the app")
            return self._json(set_overlay_event_sound(body))
        if path == "/api/meter/decoder":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Decoder files can only be imported on this computer")
            from ..meter.decoder import import_decoder
            return self._json(import_decoder(body.get("name", ""), body.get("source", "")))
        if path == "/api/roadmap-diagnostics":
            # Roadmap diagnostics (0.2.559): check the account again, or send the queued captures now
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Diagnostic uploads are managed on this computer")
            from . import roadmap_diagnostics as RD
            action = body.get("action")
            if action == "check":
                RD.eligibility(refresh=True)
            elif action == "send":
                RD.process_in_background()
            elif action == "note":
                # Roadmap reports (0.2.560): what the game showed for a moment this capture noted
                from .meter_runner import runner
                runner().note_value(str(body.get("item") or ""), body.get("values"))
            elif action == "report":
                # Roadmap reports (0.2.560): a hands-on test's result, queued for the private upload
                from .. import __version__
                from .roadmap_reports import build_report
                test = str(body.get("test") or "")
                path = build_report(test, body.get("values"), body.get("screenshot"), app_version=__version__)
                RD.queue_report(path, [test], app_version=__version__)
                RD.process_in_background()
            else:
                raise ValueError("action is check, send, note or report")
            return self._json(_roadmap_status())
        if path == "/api/meter":
            from .meter_runner import runner
            r = runner()
            action = body.get("action")
            if action == "start":
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    raise PermissionError("Packet capture runs only on this computer")
                if body.get("record_packets") is not None and type(body["record_packets"]) is not bool:
                    raise ValueError("record_packets must be true or false")
                return self._json(r.start(body.get("source", "a2tools"), path=body.get("path"),
                                          speed=body.get("speed", 1.0), decoder=body.get("decoder"),
                                          iface=body.get("iface"), host=body.get("host"), port=body.get("port"),
                                          auto_port=body.get("auto_port", body.get("source", "a2tools") == "a2tools"),
                                          record_packets=body.get("record_packets"),   # none: the saved setting
                                          character_name=body.get("character_name"),
                                          scope=body.get("scope", "auto"), segment_gap=body.get("segment_gap", 120),
                                          automatic_splits=body.get("automatic_splits", True),
                                          auto_finish=body.get("auto_finish",True), final_boss_ids=body.get("final_boss_ids",[]),
                                          target_mode=body.get("target_mode", "bossTargets")))
            if action == "installation":
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    raise PermissionError("Game installation selection is local to this computer")
                return self._json(r.select_installation(body.get("id", "")))
            if action == "install-path":
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    raise PermissionError("Game installation selection is local to this computer")
                return self._json(r.set_installation_path(body.get("path", ""), remove=bool(body.get("remove"))))
            if action == "view":
                return self._json(r.configure_view(body))
            if action == "finish-run":
                return self._json(r.finish_run())
            if action == "retry-region":
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    raise PermissionError("Region detection runs only on this computer")
                return self._json(r.retry_region())
            if action == "mark":
                # A labelled moment (0.2.365): the Live Meter page's Mark button; the hotkey marks through the launcher.
                label = body.get("label")
                if label is not None and not isinstance(label, str):
                    raise ValueError("label must be text")
                if label and label not in r.MARK_LABELS:
                    raise ValueError("label must be one of " + ", ".join(r.MARK_LABELS))
                if body.get("note") is not None and not isinstance(body.get("note"), str):
                    raise ValueError("note must be text")
                if not r.marking_enabled():
                    raise ValueError("Tick Record TCP payloads first: a mark is only useful with the payloads it points at")
                return self._json({"marks": r.mark(label or "other", body.get("note") or "", source="button")})
            if action == "decide":
                # a candidate mark confirmed or dismissed (0.2.366)
                mark_id, accept = body.get("id"), body.get("accept")
                if type(mark_id) is not int or not isinstance(accept, bool):
                    raise ValueError("id must be a whole number and accept true or false")
                label = body.get("label")
                if label is not None and (not isinstance(label, str) or label not in r.MARK_LABELS):
                    raise ValueError("label must be one of " + ", ".join(r.MARK_LABELS))
                if body.get("note") is not None and not isinstance(body.get("note"), str):
                    raise ValueError("note must be text")
                return self._json({"marks": r.decide_mark(mark_id, accept, label, body.get("note"))})
            if action == "relabel":
                label = body.get("label")
                if label is not None and (not isinstance(label, str) or label not in r.MARK_LABELS):
                    raise ValueError("label must be one of " + ", ".join(r.MARK_LABELS))
                if body.get("note") is not None and not isinstance(body.get("note"), str):
                    raise ValueError("note must be text")
                index = body.get("index", -1)
                if type(index) is not int:
                    raise ValueError("index must be a whole number")
                return self._json({"marks": r.relabel(index, label, body.get("note"))})
            if action == "split":
                return self._json(r.split_now())
            if action == "clear":
                return self._json(r.clear_session())
            if action == "stop":
                r.stop()
                # Keep the overlay up when the meter stops (it still shows the last
                # fight's numbers and its own Start button). Only close it with the
                # meter when the user opted into that (overlay_close_on_stop), and
                # never when Stop was pressed on the overlay itself — clicking Stop
                # there must not make the overlay vanish under the cursor.
                if ui_settings().get("overlay_close_on_stop") and not body.get("from_overlay"):
                    from .overlay_launch import close as close_overlay
                    close_overlay()
                # The Live Meter page runs the automatic upload itself (so it can show progress and
                # the shared link); a Stop from the overlay or its hotkey has no page to do that,
                # so the app sends every recording of this launch that is not on the server yet.
                if body.get("from_overlay"):
                    r.upload_pending_async("stop")
                return self._json(r.status())
            if action == "diagnostics-folder":
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    raise PermissionError("diagnostics folders open only on this computer")
                from ..meter.diagnostics import open_folder
                return self._json(open_folder())
            if action == "diagnostics":
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    raise PermissionError("diagnostics run only on this computer")
                return self._json(r.export_diagnostics())
            if action == "save":
                if not r.has_data():
                    raise ValueError("nothing to save yet")
                return self._json(act_encounter_import({"text": json.dumps(r.to_a2log(title=body.get("title"))),
                                                        "name": body.get("title") or "Live meter session"}, log=lambda *a: None))
            if action == "export":
                if not r.has_data():
                    raise ValueError("nothing to export yet")
                stamp = time.strftime("%Y%m%d-%H%M%S")
                path = logs_dir() / f"live-meter-{stamp}.a2log.json"
                path.write_text(json.dumps(r.to_a2log(title=body.get("title")), ensure_ascii=False, indent=2) + "\n",
                                encoding="utf-8")
                return self._json({"file": str(path)})
            if action == "upload":
                if not r.has_data() and not r.pending_uploads():
                    raise ValueError("nothing to upload yet")
                def upload_snapshot(*, log):
                    # The current session first (capture can continue; an open part is superseded
                    # by the final upload), then every earlier part of this launch that is not on
                    # the server yet -- rolled-over parts and sessions a previous Stop could not
                    # send -- each as its own document, linked under one recording by archive id.
                    log("Preparing a copy of the session; capture can continue.")
                    result = r.upload_pending(log=log, include_live=True, visibility=body.get("visibility"))
                    if result["failed"] and not result["uploaded"]:
                        raise RuntimeError(result["results"][0].get("error") or "upload failed")
                    if result["failed"]:
                        log(f"Uploaded, but {result['failed']} recording(s) could not be sent; "
                            f"they will upload with the next attempt.")
                    return result
                return self._json({"job": start_job("meter-upload", upload_snapshot)})
            if action == "screenshot":
                raise ValueError("Use Application screenshot in the app to render its full page; desktop capture is disabled.")
            raise ValueError("action must be start, stop, diagnostics, save, export, upload or screenshot")
        if path == "/api/ping":
            PING["at"] = time.time()
            return self._json({"ok": True})
        if path == "/api/interface":
            if not self._local():
                raise PermissionError("the interfaces' data is kept only from the computer running the app")
            from .interface_store import update
            return self._json(update(body.get("set")))
        if path == "/api/ui":
            from ..paths import write_user_json
            cur = ui_settings()
            if "overlay_on_start" in body:
                if type(body["overlay_on_start"]) is not bool:
                    raise ValueError("Show overlay when starting must be true or false")
                cur["overlay_on_start"] = body["overlay_on_start"]
            def _is_hex(v):
                return isinstance(v, str) and len(v) == 7 and v[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in v[1:])
            if "overlay_text_colors" in body:
                colors = body["overlay_text_colors"]
                # Any subset of the known overlay text elements, each a six-digit hex.
                if (not isinstance(colors, dict)
                        or not set(colors) <= {"rate", "total", "name", "header", "target", "hp", "ttk",
                                               "label", "also", "ping", "identity"}
                        or any(not _is_hex(value) for value in colors.values())):
                    raise ValueError("Overlay text colors must be six-digit hex colors for rate, total, name, "
                                     "header, target, hp, ttk, label, also, ping or identity")
                cur["overlay_text_colors"] = {k: v.lower() for k, v in colors.items()}
            if "overlay_text_fonts" in body:
                spec = body["overlay_text_fonts"]
                elements = {"rate", "total", "name", "header", "target", "hp", "ttk",
                            "label", "also", "ping", "identity"}
                fonts = ("", "Segoe UI", "Arial", "Verdana", "Georgia", "Trebuchet MS", "Consolas", "Tahoma")
                if not isinstance(spec, dict) or not set(spec) <= elements:
                    raise ValueError("overlay_text_fonts keys must be known overlay text elements")
                cleaned = {}
                for key, value in spec.items():
                    if not isinstance(value, dict) or not set(value) <= {"family", "scale", "weight"}:
                        raise ValueError("Each overlay_text_fonts entry may set family, scale and/or weight")
                    entry = {}
                    if "family" in value:
                        if value["family"] not in fonts:
                            raise ValueError("overlay_text_fonts family must be one of the available fonts")
                        if value["family"]:
                            entry["family"] = value["family"]
                    for prop, lo, hi in (("scale", 80, 160), ("weight", 400, 800)):
                        if prop in value and value[prop] is not None:
                            if type(value[prop]) is not int or not (lo <= value[prop] <= hi):
                                raise ValueError(f"overlay_text_fonts {prop} must be an integer {lo}-{hi}")
                            entry[prop] = value[prop]
                    if entry:                       # drop a fully-cleared element entirely
                        cleaned[key] = entry
                cur["overlay_text_fonts"] = cleaned
            if "overlay_halo_color" in body:
                if not _is_hex(body["overlay_halo_color"]):
                    raise ValueError("overlay_halo_color must be a six-digit hex color")
                cur["overlay_halo_color"] = body["overlay_halo_color"].lower()
            if "overlay_glow_color" in body:
                if not _is_hex(body["overlay_glow_color"]):
                    raise ValueError("overlay_glow_color must be a six-digit hex color")
                cur["overlay_glow_color"] = body["overlay_glow_color"].lower()
            if "overlay_hp_color" in body:
                if not _is_hex(body["overlay_hp_color"]):
                    raise ValueError("overlay_hp_color must be a six-digit hex color")
                cur["overlay_hp_color"] = body["overlay_hp_color"].lower()
            if "overlay_ttk_color" in body:
                if not _is_hex(body["overlay_ttk_color"]):
                    raise ValueError("overlay_ttk_color must be a six-digit hex color")
                cur["overlay_ttk_color"] = body["overlay_ttk_color"].lower()
            if "overlay_outline_color" in body:
                if not _is_hex(body["overlay_outline_color"]):
                    raise ValueError("overlay_outline_color must be a six-digit hex color")
                cur["overlay_outline_color"] = body["overlay_outline_color"].lower()
            if "overlay_presets" in body:
                from .settings_backup import clean_presets
                cur["overlay_presets"] = clean_presets(body["overlay_presets"])
            if "combat_colors" in body:
                from .settings_backup import clean_class_colors
                cur["combat_colors"] = clean_class_colors(body["combat_colors"])
            if "overlay_font_family" in body:
                fonts = ("", "Segoe UI", "Arial", "Verdana", "Georgia", "Trebuchet MS", "Consolas", "Tahoma")
                if body["overlay_font_family"] not in fonts:
                    raise ValueError("overlay_font_family must be one of the available fonts")
                cur["overlay_font_family"] = body["overlay_font_family"]
            if "overlay_name_mode" in body:
                if body["overlay_name_mode"] not in ("name", "class_number", "number"):
                    raise ValueError("overlay_name_mode must be name, class_number or number")
                cur["overlay_name_mode"] = body["overlay_name_mode"]
            if "overlay_bar_style" in body:
                if body["overlay_bar_style"] not in ("flat", "gradient"):
                    raise ValueError("overlay_bar_style must be flat or gradient")
                cur["overlay_bar_style"] = body["overlay_bar_style"]
            # The overlay's look (0.2.364): what carries the card's background, and the animated effect on your
            # own row and on the top row (free for everyone; the overlay's stylesheet draws them).
            if "overlay_bg_mode" in body:
                if body["overlay_bg_mode"] not in OVERLAY_BG_MODES:
                    raise ValueError("overlay_bg_mode must be card, top or none")
                cur["overlay_bg_mode"] = body["overlay_bg_mode"]
            for flag in ("overlay_me_cosmetic", "overlay_top_cosmetic"):
                if flag in body:
                    if body[flag] not in OVERLAY_COSMETICS:
                        raise ValueError(f"{flag} must be one of {', '.join(OVERLAY_COSMETICS)}")
                    cur[flag] = body[flag]
            if "overlay_cooldowns_position" in body:
                if body["overlay_cooldowns_position"] not in ("bottom", "top"):
                    raise ValueError("overlay_cooldowns_position must be bottom or top")
                cur["overlay_cooldowns_position"] = body["overlay_cooldowns_position"]
            if "overlay_text_autocontrast" in body:
                if body["overlay_text_autocontrast"] not in ("off", "blend", "luminance"):
                    raise ValueError("overlay_text_autocontrast must be off, blend or luminance")
                cur["overlay_text_autocontrast"] = body["overlay_text_autocontrast"]
            _ui_bool_flags = ("tray_on_close", "interface_native", "overlay_show_contribution", "overlay_show_target",
                              "overlay_show_deaths", "overlay_show_enemy_hp", "overlay_show_ttk",
                              "overlay_show_cooldowns", "overlay_show_break_gauge", "overlay_show_odyle",
                              "overlay_show_shugo_keys", "overlay_show_nightmare_tickets", "overlay_show_weekly_runs", "character_auto_open", "character_auto_refresh",
                              "meter_reset_after_battle", "meter_reset_on_boss_start", "meter_show_dummy_parse", "overlay_show_combat_power",
                              "overlay_only_in_combat", "overlay_auto_expand", "overlay_boss_only", "overlay_pvp_only",
                              "overlay_arena_mode", "overlay_arena_all3", "overlay_players_enabled",
                              "overlay_resizable", "overlay_snap_edge", "overlay_expand_up",
                              "overlay_glow", "overlay_long_names_scroll", "overlay_party_enabled",
                              "meter_save_records", "overlay_dps_interpolate", "overlay_show_fps",
                              "overlay_always_visible", "overlay_remember_position", "overlay_click_through",
                              "overlay_hover_interact", "overlay_close_on_stop",
                              "overlay_text_outline", "overlay_bar_rounded", "overlay_class_color_names",
                              "overlay_color_cycle", "overlay_text_halo", "overlay_text_retro", "overlay_show_community_rank", "overlay_show_events", "overlay_show_field_bosses", "overlay_events_sound", "community_heartbeat", "overlay_row_stripes", "overlay_class_swatch", "overlay_compact_rows", "overlay_rank_numbers", "overlay_highlight_me", "overlay_dps_graph", "overlay_open_on_app_start", "overlay_plan_autoplay", "meter_auto_upload", "meter_catch_up_uploads", "meter_upload_per_fight", "meter_upload_before_prune", "meter_report_boss_kills", "meter_report_enemy_hp", "share_gathering", "meter_autostart", "community_contribute_character", "meter_show_server_name", "overlay_live_community_rank", "meter_report_diagnostics", "meter_record_packets", "rtss_enabled", "radar_enabled",
                              "pettracker_enabled", "pettracker_overlay", "update_on_close", "performance_mode",
                              "roadmap_diagnostics")
            for flag in _ui_bool_flags:
                if flag in body and type(body[flag]) is not bool:
                    raise ValueError(f"{flag} must be true or false")
            _ui_int_ranges = (("meter_reset_delay", 1, 120), ("meter_max_records", 1, 500),
                              ("meter_dummy_record_seconds", 5, 3600),
                              ("app_text_scale", 70, 150),                 # the app's text size, in percent
                              ("meter_log_cache_mb", 0, 1048576),   # 0 disables pruning; up to 1 TiB

                              ("overlay_max_players", 1, 24), ("overlay_width", 260, 800),
                              ("overlay_height", 0, 800),
                              ("overlay_row_height", 14, 48), ("overlay_font_scale", 80, 160),
                              ("overlay_font_weight", 400, 800), ("overlay_bg_opacity", 0, 100),
                              ("overlay_bg_zoom", 50, 200), ("overlay_bg_darken", 0, 100),
                              ("overlay_interpolate_ms", 50, 1000),
                              ("overlay_cooldowns_min_s", 1, 120), ("overlay_cooldowns_max", 1, 16),
                              ("rtss_rows", 1, 24), ("rtss_interval_ms", 100, 5000),
                              ("radar_sensitivity", 1, 10),
                              # Remembered overlay screen positions (per overlay). Wide
                              # bounds cover multi-monitor layouts (can be negative).
                              ("overlay_pos_x", -30000, 30000), ("overlay_pos_y", -30000, 30000),
                              ("overlay_party_pos_x", -30000, 30000), ("overlay_party_pos_y", -30000, 30000),
                              ("overlay_radar_pos_x", -30000, 30000), ("overlay_radar_pos_y", -30000, 30000),
                              ("overlay_pets_pos_x", -30000, 30000), ("overlay_pets_pos_y", -30000, 30000),
                              ("overlay_players_pos_x", -30000, 30000), ("overlay_players_pos_y", -30000, 30000))
            for key, lo, hi in _ui_int_ranges:
                if key in body:
                    if not isinstance(body[key], int) or isinstance(body[key], bool) or not lo <= body[key] <= hi:
                        raise ValueError(f"{key} must be a whole number from {lo} to {hi}")
            for key in ("event_region", "event_group"):   # Timers-page region, mirrored for the overlay
                if key in body and not (isinstance(body[key], str) and len(body[key]) <= 32):
                    raise ValueError(f"{key} must be a short string")
            from .settings_backup import APP_PAGES
            for key, allowed in (("rtss_metric", ("dps", "hps", "dtps")), ("rtss_style", ("plain", "colored")),
                                 ("app_default_page", APP_PAGES), ("pettracker_overlay_style", ("app", "pettracker")),
                                 ("overlay_arena_layout", ("stacked", "compact", "versus")),
                                 ("overlay_players_style", ("list", "grid")), ("news_region", ("global", "kr", "tw"))):
                if key in body and body[key] not in allowed:
                    raise ValueError(f"{key} must be one of " + ", ".join(allowed))
            if "pettracker_path" in body:
                # A folder holding Pet Tracker (a portable copy); empty looks in its installers' folders.
                import ntpath
                import posixpath
                folder = body["pettracker_path"]
                if not isinstance(folder, str) or len(folder) > 260 or "\x00" in folder or (
                        folder.strip() and not (ntpath.isabs(folder.strip()) or posixpath.isabs(folder.strip()))):
                    raise ValueError("pettracker_path must be empty or a full folder path")
                cur["pettracker_path"] = folder.strip()
            if "hotkeys" in body:
                from . import hotkeys as _hotkeys
                cur["hotkeys"] = _hotkeys.clean_hotkeys(body["hotkeys"])
            # Remembered monitor layout for each overlay (machine-specific; restores the
            # position by the monitor layout). A list of [left, top, width, height] rects.
            for key in ("overlay_pos_layout", "overlay_party_pos_layout", "overlay_radar_pos_layout", "overlay_pets_pos_layout",
                        "overlay_players_pos_layout"):
                if key in body:
                    layout = body[key]
                    if not (isinstance(layout, list) and len(layout) <= 16 and all(
                            isinstance(m, list) and len(m) == 4
                            and all(isinstance(v, int) and not isinstance(v, bool) and -30000 <= v <= 30000 for v in m)
                            and m[2] > 0 and m[3] > 0 for m in layout)):
                        raise ValueError(f"{key} must be a list of [left, top, width, height] monitor rectangles")
                    cur[key] = layout
            cur.update({k: v for k, v in body.items() if k in ("app_window", "auto_update",
                                                               "event_region", "event_group", "rtss_metric", "rtss_style",
                                                               "app_default_page", "pettracker_overlay_style",
                                                               "overlay_arena_layout", "overlay_players_style", "news_region",
                                                               *(k for k, _, _ in _ui_int_ranges), *_ui_bool_flags)})
            if "interface_native" in body:        # chosen, not the default written back: kept from now on
                cur["interface_native_chosen"] = True
            write_user_json(cur, "ui.json")
            if any(k.startswith("rtss_") for k in body):
                try:
                    rtss_sync()
                except Exception:
                    traceback.print_exc()
            if any(k.startswith("radar_") for k in body):
                try:
                    radar_sync()
                except Exception:
                    traceback.print_exc()
            if any(k in body for k in ("pettracker_enabled", "pettracker_overlay", "pettracker_overlay_style", "pettracker_path")):
                pettracker_sync()                      # the worker and the Pet Tracker window follow their settings
            if "overlay_party_enabled" in body or "overlay_players_enabled" in body:
                # the Party-DPS window and the player cards window follow their settings while the overlay is open
                try:
                    from .overlay_launch import sync_companions
                    sync_companions()
                except Exception:
                    traceback.print_exc()
            if any(k.startswith("meter_") or k in ("overlay_boss_only", "overlay_pvp_only") for k in body):
                try:
                    from .meter_runner import runner
                    runner().apply_record_settings()
                except Exception:
                    pass
            return self._json(cur)
        if path == "/api/ui/export":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("settings export runs only on the computer running the app")
            from .settings_backup import export_settings
            return self._json(export_settings())
        if path == "/api/ui/import":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("settings import runs only on the computer running the app")
            from .settings_backup import import_settings
            result = import_settings(body.get("document", body))
            imported = result["imported"]
            # what follows its settings follows the imported ones too, as after a change in Settings
            for prefix, sync in (("rtss_", rtss_sync), ("radar_", radar_sync), ("pettracker_", pettracker_sync)):
                if any(k.startswith(prefix) for k in imported):
                    try:
                        sync()
                    except Exception:
                        traceback.print_exc()
            return self._json(result)
        if path == "/api/patch-notes":           # the player closed what's new: it does not show again
            if body.get("action") != "seen":
                raise ValueError('patch notes action must be "seen"')
            from . import patch_notes
            patch_notes.mark_seen()
            return self._json({"seen": patch_notes.__version__})
        if path == "/api/update/check":           # Settings "Check now": re-check the latest release
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("update checks run only on the computer running the app")
            update_info(wait=True, force=True)
            _update_module().poke()
            return self._json({"update": _UPDATE.get("info"), "update_state": update_state()})
        if path == "/api/update":                 # manual "Install update now" (localhost only)
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("updates run only on the computer running the app")
            from .. import update
            status = update.install_ready()       # the update downloaded in the background, else the newest now
            if status == "launching":
                schedule_shutdown(upload=False)   # exit promptly for the installer helper
            return self._json({"status": status})
        if path == "/api/npcap":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("Npcap setup runs only on the computer running the app")
            if body.get("action") != "install":
                raise ValueError('Npcap action must be "install"')
            from . import npcap
            return self._json(npcap.begin_install())
        if path == "/api/capture/setup":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("capture setup runs only on the computer running the app")
            if body.get("action") != "install":
                raise ValueError('capture setup action must be "install"')
            from . import capture_setup
            return self._json(capture_setup.begin_install())
        if path == "/api/open":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("folders open only on the computer running the app")
            from ..combat.logs import open_folder
            target = {"data": home(), "logs": logs_dir(), "results": results_dir()}.get(body.get("what"), home())
            return self._json({"folder": str(open_folder(target))})
        if path == "/api/quit":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("only the computer running the app can stop it")
            schedule_shutdown()
            return self._json({"stopping": True})
        if path == "/api/logs/open":
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                raise PermissionError("the logs folder opens only on the computer running the app")
            from ..combat.logs import open_folder
            return self._json({"folder": str(open_folder())})
        raise FileNotFoundError(path)

    def _account(self, body: dict):
        """The optional account (combat/account.py): this app's pages ask, the module holds the credential."""
        if self.client_address[0] not in ("127.0.0.1", "::1"):
            raise PermissionError("The account is managed on the computer running the app")
        from ..combat import account
        action = body.get("action")
        work = {"register": lambda: account.register(body.get("name")),
                "link": lambda: account.link(body.get("code")),
                "recover": account.recover,
                "discord-start": lambda: account.discord_start(
                    f"http://127.0.0.1:{self.server.server_address[1]}/api/account/discord-done"),
                "discord-poll": account.discord_poll,
                "sync": account.sync,
                "website": lambda: account.open_website(body.get("page") or "account.html"),
                "signout": account.signout,
                "request": lambda: account.request(body.get("method"), body.get("path"), body.get("body"))}.get(action)
        if work is None:
            raise ValueError("Unknown account action")
        try:
            return self._json(work())
        except account.SignedOut as err:
            return self._json({"error": str(err), "signed_out": True}, 401)
        except ValueError as err:
            return self._json({"error": str(err)}, 400)

    # -------------------------------------------------------------- files
    def _local(self) -> bool:
        return self.client_address[0] in ("127.0.0.1", "::1")

    def _page(self, rel: str):
        """A page of the web interface; on this computer, with the interfaces' data before its first script
        (0.2.482), so the page finds in its storage what the app keeps."""
        if not self._local():
            return self._static(rel)
        from .interface_store import page_with_store
        html = (STATIC / rel).read_text(encoding="utf-8")
        self._send(200, page_with_store(html).encode("utf-8"), "text/html; charset=utf-8")

    def _static(self, rel: str):
        from ..paths import within
        try:   # realpath + commonpath containment: the request cannot escape STATIC
            p = within(STATIC, rel)
        except ValueError:
            raise FileNotFoundError(rel)
        if not p.is_file():
            raise FileNotFoundError(rel)
        ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        self._send(200, p.read_bytes(), ctype)

    def _pettracker_portrait(self, pet: str):
        """A pet's portrait from the installed Pet Tracker (it ships them; Aion 2 Calc does not)."""
        from . import pettracker
        if not pet.isdigit() or len(pet) > 9:
            raise FileNotFoundError(pet)
        svc = pettracker.service()
        path = pettracker.portrait_path(int(pet), svc.install(), svc.roots())
        if path is None:
            raise FileNotFoundError(pet)
        self._send(200, path.read_bytes(), "image/png", cache=3600)

    def _icon(self, u: str):
        """An icon from the app's own copies (0.2.569), else fetched once and cached, so the UI keeps working offline."""
        from .image_health import record
        host = urllib.parse.urlparse(u).hostname or ""
        if not icon_allowed(u):
            raise FileNotFoundError(u)
        bundled = bundled_icon(u)
        if bundled:
            return self._send(200, bundled.read_bytes(), "image/webp", cache=86400 * 7)
        cache = home() / "icons"
        cache.mkdir(exist_ok=True)
        f = cache / (hashlib.sha1(u.encode()).hexdigest() + Path(urllib.parse.urlparse(u).path).suffix)
        if not f.exists():
            from ..scrape.http import fetch_bytes
            data = fetch_bytes(u, observe=lambda outcome, status: record(host, outcome, status))
            if not data:
                raise FileNotFoundError(u)
            f.write_bytes(data)
        else:
            record(host, "cache_hit")
        self._send(200, f.read_bytes(), mimetypes.guess_type(f.name)[0] or "image/png", cache=86400 * 7)


HTTPD: dict = {}
PING: dict = {"at": time.time()}
APP_WINDOW: dict = {}
TRAY: dict = {}   # the launcher stores a running collapse-to-tray icon here, so a
# programmatic shutdown (Quit / update) can stop it and let the process exit.

# One-shot commands for the overlay process, delivered over its fast command poll
# (see /api/overlay/commands). A global hotkey fires in the launcher process and can't
# reach the separate overlay window directly, so it bumps a counter here; the overlay
# acts each time a counter increases. "lock" toggles the screenshot freeze — which needs
# this channel because a locked overlay stops its meter poll, so the 10s settings sync
# can't reach it to unlock.
OVERLAY_COMMANDS: dict = {"lock_seq": 0, "reload_seq": 0}


def pulse_overlay_lock() -> None:
    """Ask the overlay to toggle its screenshot lock on its next command poll."""
    OVERLAY_COMMANDS["lock_seq"] = OVERLAY_COMMANDS.get("lock_seq", 0) + 1


_OVERLAY_NOTES: list = []   # when the page's error reports arrived, to keep them to 60 an hour


def overlay_health_note(body: dict) -> dict:
    """Write one line the overlay page reported (a script error, an unhandled rejection) to
    ``logs/overlay.log``, so a fault that shows only after hours is on record next to the watchdog's
    own notes. Bounded: 512 characters a line, 60 lines an hour."""
    import time as _time
    from ..overlay_health import OverlayLog
    from ..paths import logs_dir
    now = _time.time()
    _OVERLAY_NOTES[:] = [t for t in _OVERLAY_NOTES if now - t < 3600]
    if len(_OVERLAY_NOTES) >= 60:
        return {"written": False, "reason": "limit"}
    kind = str(body.get("kind") or "note")[:32].replace("\n", " ")
    message = str(body.get("message") or "")[:512].replace("\n", " ")
    _OVERLAY_NOTES.append(now)
    OverlayLog(logs_dir() / "overlay.log", "overlay page").write(f"{kind}: {message}")
    return {"written": True}


def _auto_upload_on_quit() -> None:
    """On quit / window close, upload every recording of this launch that is not on the
    configured server yet -- the just-stopped session and any earlier part a Stop could not
    send (on by default, the same ``meter_auto_upload`` setting as Stop). Bounded and
    best-effort: a slow or failing upload can never hold up or break shutdown; what is left
    over is sent at the next launch."""
    if not ui_settings().get("meter_auto_upload", True):
        return
    from .meter_runner import Runner, runner
    r = runner()

    def _do():
        try:
            r.upload_pending(include_live=True, budget_s=Runner.QUIT_UPLOAD_BUDGET_S, automatic=True)
        except Exception:
            traceback.print_exc()
    worker = threading.Thread(target=_do, daemon=True, name="quit-upload")
    worker.start()
    worker.join(timeout=Runner.QUIT_UPLOAD_BUDGET_S + 5)   # bounded so quit/close never feels hung


_RTSS = None
_RTSS_LOCK = threading.Lock()


def rtss_pusher():
    """The one RTSS pusher: it draws the latest meter snapshot (the overlay's view) inside the game
    through RivaTuner Statistics Server while Settings → In-game (RTSS) is on."""
    global _RTSS
    with _RTSS_LOCK:
        if _RTSS is None:
            from . import rtss
            from .meter_runner import runner
            _RTSS = rtss.Pusher(lambda: runner().status(follow_latest=True, compact=True), ui_settings)
        return _RTSS


def rtss_sync(stop: bool = False) -> None:
    """Start or stop the RTSS pusher to match the setting (Windows only; a no-op elsewhere)."""
    from . import rtss
    if not rtss.supported():
        return
    pusher = rtss_pusher()
    if stop or not ui_settings().get("rtss_enabled"):
        pusher.stop()
    else:
        pusher.start()


def rtss_state() -> dict:
    from . import rtss
    state = dict(rtss_pusher().state) if _RTSS is not None or rtss.supported() else {"enabled": False, "connected": False}
    state.update({"supported": rtss.supported(), "setting": bool(ui_settings().get("rtss_enabled"))})
    state.pop("last_text", None)
    return state


_RADAR = None
_RADAR_LOCK = threading.Lock()


def cube_radar():
    """The one Hidden Cube radar: it listens to the game's sound while Settings → Hidden Cube radar is
    on, or while it learns the cube's sound (``radar.py``)."""
    global _RADAR
    with _RADAR_LOCK:
        if _RADAR is None:
            from . import radar
            from ..paths import home
            _RADAR = radar.Radar(home() / radar.PROFILE)
        return _RADAR


def radar_sync(stop: bool = False) -> None:
    """Start or stop listening to match the setting (Windows only; a no-op elsewhere), and open or close
    the radar's own overlay window with it while the meter overlay is open."""
    from . import radar
    if not stop:
        try:
            from .overlay_launch import sync_companions
            sync_companions()
        except Exception:
            traceback.print_exc()
    if not radar.supported() or (stop and _RADAR is None):
        return
    ui = ui_settings()
    cube_radar().configure(bool(ui.get("radar_enabled")) and not stop, ui.get("radar_sensitivity"))


def radar_state() -> dict:
    state = cube_radar().state()
    state["setting"] = bool(ui_settings().get("radar_enabled"))
    return state


def radar_control(body: dict) -> dict:
    """``{"action": "learn", "kind": "background" | "cube" | "other"}`` (a cube sample ``"facing"`` it,
    ``"ahead"``, the default, or ``"behind"``; ``"countdown"``, the seconds before it listens: 5 by
    default, 0 from the hotkeys pressed in the game), ``{"action": "forget", "sample": id}``,
    ``{"action": "cancel"}`` or ``{"action": "clear"}``; returns the radar's state."""
    from . import radar
    action = body.get("action")
    if action not in ("learn", "forget", "cancel", "clear"):
        raise ValueError("action must be learn, forget, cancel or clear")
    if action == "learn":
        if body.get("kind") not in radar.LEARN_S:
            raise ValueError("kind must be background, cube or other")
        facing = body.get("facing", "ahead")
        if facing not in radar.FACINGS:
            raise ValueError("facing must be ahead or behind")
        countdown = body.get("countdown", radar.COUNTDOWN_S)
        if isinstance(countdown, bool) or not isinstance(countdown, (int, float)) or not 0 <= countdown <= 30:
            raise ValueError("countdown must be 0 to 30 seconds")
        if not radar.supported():
            raise ValueError("The Hidden Cube radar listens to Windows' sound output; it runs on Windows only.")
        cube_radar().learn(body["kind"], delay=float(countdown), facing=facing)
    elif action == "forget":
        if not isinstance(body.get("sample"), str) or not cube_radar().forget(body["sample"]):
            raise ValueError("no such sample")
    elif action == "cancel":
        cube_radar().cancel()
    else:
        cube_radar().clear()
    return radar_state()


def _app_base() -> str | None:
    server = HTTPD.get("server")
    return f"http://127.0.0.1:{server.server_address[1]}" if server is not None else None


def pettracker_sync() -> None:
    """Settings → Pet Tracker, applied at launch, on a change and from its hotkey. Turned on, Pet Tracker's
    capture is started if it does not run yet (before the player logs in, so the collection syncs), and its
    overlay opens as chosen: in Aion 2 Calc's own window (``view=pets``), or as Pet Tracker's own window, which
    is otherwise hidden while Aion 2 Calc's window is open (``Service.follow_overlay``). Turned off, what this
    app did to Pet Tracker is put back. Starting programs and talking to the pipe can take a moment, so this
    runs off the request thread."""
    def run():
        try:
            from . import overlay_launch, pettracker
            ui = ui_settings()
            enabled = ui.get("pettracker_enabled") is True
            svc = pettracker.service()
            svc.configure(enabled, ui.get("pettracker_path") or "")
            wanted = enabled and ui.get("pettracker_overlay") is True
            ours = wanted and ui.get("pettracker_overlay_style", "app") != "pettracker"
            base = _app_base()
            if base:
                overlay_launch.sync_pets(base + "/overlay?view=pets", ours)
            if not enabled:
                svc.shutdown()
                return
            if svc.ensure_worker() in ("started", "waiting"):
                svc.wait_ready(10)
            try:
                svc.follow_overlay(ours, wanted and not ours)
            except (pettracker.PetTrackerError, TimeoutError, OSError):
                pass                      # its capture is still starting; the window catches up on the next change
        except Exception:
            traceback.print_exc()
    threading.Thread(target=run, daemon=True, name="pettracker-sync").start()


def pettracker_control(body: dict) -> dict:
    """Settings → Pet Tracker, its page and its overlay window: ``{"action": ...}``, one of ``install``
    (download Pet Tracker's installer, verify it against its publisher's signed release and start it),
    ``start`` (its capture), ``open`` (Pet Tracker's own window: finder, maps, merchant list, settings),
    ``mode`` (``"value"``: ``Recent`` or ``Nearby``), ``hide_maxed`` (``"value"``: true/false), ``pin``
    (``"pet"``, ``"value"``: true pins, false unpins), ``goal`` (``"pet"``, ``"rank"``: 1 to 3, or null to
    clear), ``link`` (``"character"``: the character Pet Tracker detected, linked to its one account, as Pet
    Tracker's own Link character button does; Pet Tracker checks the name and backs up first), ``reset_session``
    or ``update`` (the update notice's button: Pet Tracker's own updater installs it, so its window is opened
    for it; ``"message"`` says what to do next). Returns what ``GET /api/pettracker`` returns (with the whole
    collection when ``"collection"`` is true)."""
    from . import pettracker, pettracker_setup
    svc = pettracker.service()
    action, collection, message = body.get("action"), body.get("collection") is True, ""

    def pet_id():
        pet = body.get("pet")
        if not isinstance(pet, int) or isinstance(pet, bool) or not 0 < pet < 1_000_000_000:
            raise ValueError("pet must be a pet id")
        return pet
    if action == "install":
        pettracker_setup.begin_install()
    elif action == "start":
        svc.ensure_worker()
    elif action == "open":
        svc.launch_app()
    elif action == "mode":
        if body.get("value") not in ("Recent", "Nearby"):
            raise ValueError("value must be Recent or Nearby")
        svc.patch(TrackerMode=body["value"])
    elif action == "hide_maxed":
        if type(body.get("value")) is not bool:
            raise ValueError("value must be true or false")
        svc.patch(HideMaxed=body["value"])
    elif action == "pin":
        if type(body.get("value")) is not bool:
            raise ValueError("value must be true or false")
        svc.send({"Action": "pin" if body["value"] else "unpin", "PetId": pet_id()})
    elif action == "goal":
        rank = body.get("rank")
        if rank is not None and (not isinstance(rank, int) or isinstance(rank, bool) or not 1 <= rank <= 3):
            raise ValueError("rank must be 1, 2, 3 or null")
        svc.send({"Action": "farming-goal", "PetId": pet_id(), "TargetRank": rank})
    elif action == "reset_session":
        svc.send({"Action": "reset-farming"})
    elif action == "link":
        view = svc.fetch(max_age=0)
        link = pettracker.link_needed(view) if view is not None else None
        if link is None or link["key"] is None or body.get("character") != link["character"]:
            raise pettracker.PetTrackerError("Open Pet Tracker's Settings → Account → Manage accounts to link this character.")
        svc.send({"Action": "link", "Key": link["key"], "Name": link["character"]})
    elif action == "update":
        message = svc.open_for_update()
    else:
        raise ValueError("action must be install, start, open, mode, hide_maxed, pin, goal, link, reset_session or update")
    state = svc.state(collection=collection)
    if message:
        state["message"] = message
    return state


def schedule_shutdown(upload: bool = True) -> None:
    """Let the response finish, stop capture, close native windows, then stop serving.

    ``upload`` controls the best-effort auto-upload of the running session on the way
    out; the update path passes ``upload=False`` so applying an update exits promptly
    (the installer helper waits only ~30s for this process to exit)."""
    HTTPD["closing"] = True
    def stop():
        time.sleep(0.5)
        from . import overlay_launch
        from .meter_runner import runner
        from .windows import close_app_browser
        r = runner()
        try:
            rtss_sync(stop=True)      # take the text out of the game before the meter stops
        except Exception:
            pass
        try:
            radar_sync(stop=True)
        except Exception:
            pass
        # The overlay windows go first: closing the app's window, stopping the capture and the quit
        # upload can take many seconds, and the overlays have nothing to show meanwhile (0.2.331).
        try:
            overlay_launch.close()
        except Exception:
            traceback.print_exc()
        try:
            from . import pettracker
            pettracker.service().shutdown()   # a capture this app started saves and stops, unless Pet Tracker's window uses it
        except Exception:
            traceback.print_exc()
        for close in (close_app_browser, r.stop):
            try:
                close()
            except Exception:
                traceback.print_exc()
        # Whether or not capture was still running: a Stop from the overlay may still be
        # uploading, an earlier upload may have failed, and a part already on the server is
        # recognised by its recording key, so nothing is sent twice.
        if upload:
            try:
                _auto_upload_on_quit()
            except Exception:
                traceback.print_exc()
        proc = APP_WINDOW.get("process")
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()
            except OSError:
                pass
        if HTTPD.get("server"):
            HTTPD["server"].shutdown()
        # Collapse-to-tray keeps the process alive on the main thread (icon.run()),
        # so a programmatic Quit/update must stop the tray too or the process never
        # exits — which hung the auto-updater until a manual tray Quit.
        icon = TRAY.get("icon")
        if icon is not None:
            try:
                icon.stop()
            except Exception:
                traceback.print_exc()
    threading.Thread(target=stop, daemon=True, name="desktop-shutdown").start()


SAVED_PLANS_FILE = "raid_plans.json"
SAVED_PLANS_MAX = 500                    # plans kept for the overlay
SAVED_PLANS_BYTES = 32 * 1024 * 1024     # a plan with imported movement can run to a few MiB


def saved_plans() -> dict:
    """The Raid Planner's saved plans as the app last received them (0.2.371). The planner keeps its plans in the
    browser's storage, which the overlay's own window cannot read; each save there sends the whole set here,
    and the overlay's plan view reads it back."""
    from ..paths import user_data
    try:
        doc = json.loads((user_data() / SAVED_PLANS_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        doc = {}
    plans = doc.get("plans") if isinstance(doc, dict) else None
    return {"plans": plans if isinstance(plans, dict) else {}, "updated": doc.get("updated") if isinstance(doc, dict) else None}


def save_plans(plans) -> dict:
    """Keep the planner's whole set of saved plans (ids to a2plan documents), replacing the last copy."""
    from ..paths import write_user_json
    if not isinstance(plans, dict) or not all(isinstance(k, str) and 0 < len(k) <= 64 and isinstance(v, dict)
                                              for k, v in plans.items()):
        raise ValueError("plans must map plan ids to plans")
    if len(plans) > SAVED_PLANS_MAX:
        raise ValueError(f"The overlay keeps at most {SAVED_PLANS_MAX} plans.")
    if len(json.dumps(plans, ensure_ascii=False).encode("utf-8")) > SAVED_PLANS_BYTES:
        raise ValueError("The saved plans exceed 32 MiB.")
    updated = time.time()
    write_user_json({"plans": plans, "updated": updated}, SAVED_PLANS_FILE)
    return {"ok": True, "count": len(plans), "updated": updated}


def _roadmap_status() -> dict:
    """Roadmap diagnostics' status (0.2.559) with the report forms and the notes this capture waits on (0.2.560)."""
    from .meter_runner import runner
    from .roadmap_diagnostics import status
    from .roadmap_reports import definitions
    enabled = ui_settings().get("roadmap_diagnostics") is True
    r = runner()
    out = status(enabled)
    out["forms"] = definitions()
    out["capturing"] = bool(enabled and r.recording_active())
    out["due"] = r.roadmap_due() if enabled else []
    return out


def ui_settings() -> dict:
    from ..paths import data_file, read_json
    defaults = {"app_window": True, "interface_native": True, "auto_update": True, "update_on_close": True, "overlay_on_start": True, "tray_on_close": False,
                "overlay_open_on_app_start": True,
                # The app's text size (percent of the shipped size) and the page it opens on (0.2.329).
                "app_text_scale": 100, "app_default_page": "meter",
                # Performance mode (Settings → General), for a low-spec PC: the live reading once a second,
                # the overlay without its smooth ticking and drawn effects, movement kept once a second.
                "performance_mode": False,
                # My Character: open the character you opened last when the page opens, and whether that
                # refreshes it from the official site or shows the last snapshot (both off by default).
                "character_auto_open": False, "character_auto_refresh": False,
                "community_heartbeat": True,
                "overlay_show_contribution": True, "overlay_show_target": True,
                "overlay_show_deaths": True, "overlay_show_enemy_hp": False, "overlay_show_ttk": False,
                # Skill-cooldown strip and boss break-gauge bar (both off by default).
                "overlay_show_cooldowns": False, "overlay_cooldowns_min_s": 3, "overlay_cooldowns_max": 8,
                "overlay_cooldowns_position": "bottom", "overlay_show_break_gauge": False,
                # Your Odyle Energy, Shugo Keys and Nightmare tickets on the overlay and the Live Meter page (on by default).
                "overlay_show_odyle": True, "overlay_show_shugo_keys": True, "overlay_show_nightmare_tickets": True,
                "overlay_show_weekly_runs": True,
                "meter_reset_after_battle": False, "meter_reset_on_boss_start": True, "meter_reset_delay": 5, "meter_max_records": 20,
                "meter_show_dummy_parse": True, "meter_dummy_record_seconds": 60,
                "overlay_show_combat_power": True, "overlay_show_community_rank": False, "overlay_live_community_rank": False,
                "overlay_show_events": True, "overlay_show_field_bosses": True, "overlay_events_sound": False, "overlay_events_sound_set": False,
                # The region/group the Timers page picked, mirrored here so the separate overlay
                # window (which does not share the Timers page's localStorage) can read it.
                "event_region": "", "event_group": "",
                "news_region": "global",       # the native News page's region (the web page keeps its own, 0.2.427)
                # In-game text through RivaTuner Statistics Server (Windows; off by default).
                "rtss_enabled": False, "rtss_rows": 5, "rtss_metric": "dps", "rtss_style": "plain", "rtss_interval_ms": 500,
                # The Hidden Cube radar: listens to the game's sound for a cube's jingle (Windows; off by default).
                "radar_enabled": False, "radar_sensitivity": 5,
                # Pet Tracker, 0Fox2Give's separate program (Settings → Pet Tracker; Windows): off until turned on.
                # "app" draws its overlay in Aion 2 Calc's own window; "pettracker" shows Pet Tracker's window.
                "pettracker_enabled": False, "pettracker_overlay": False, "pettracker_overlay_style": "app",
                "pettracker_path": "",
                "overlay_max_players": 8, "overlay_width": 340, "overlay_height": 0, "overlay_row_height": 22,
                "overlay_only_in_combat": False, "overlay_auto_expand": False,
                # The overlay's damage filters (0.2.390): only the damage dealt to bosses, mini-bosses, field and
                # world bosses; only the damage dealt to other players. Both on keep both. Off by default.
                "overlay_boss_only": False, "overlay_pvp_only": False,
                # Arena mode (0.2.395, on by default): in the Arena of Solitude, the Arena of Cooperation and a
                # battlefield the overlay shows your DPS, damage taken and HPS at once and the opponent's (or your
                # target's) card, in the layout picked (stacked, compact or versus); "All 3 for party" gives every
                # party member the three. The player cards window lists every player of the match (off by default),
                # as a list or a grid.
                "overlay_arena_mode": True, "overlay_arena_layout": "compact", "overlay_arena_all3": False,
                "overlay_players_enabled": False, "overlay_players_style": "list",
                # Visual group (all inert by default so the overlay looks unchanged until enabled).
                "overlay_resizable": False, "overlay_snap_edge": False, "overlay_expand_up": False,
                "overlay_always_visible": True, "overlay_remember_position": True,
                "overlay_click_through": False, "overlay_hover_interact": False, "overlay_close_on_stop": False,
                "overlay_font_scale": 100, "overlay_font_weight": 600, "overlay_font_family": "",
                "overlay_text_fonts": {}, "overlay_text_halo": False, "overlay_halo_color": "#e8cf8e",
                "overlay_text_retro": False,
                "overlay_glow": False, "overlay_glow_color": "#e8cf8e", "overlay_hp_color": "#e05a5a",
                "overlay_ttk_color": "#8fb3d0",
                "overlay_text_outline": False, "overlay_outline_color": "#000000",
                "overlay_bar_style": "flat", "overlay_bar_rounded": False, "overlay_class_color_names": False,
                "overlay_bg_mode": "card", "overlay_me_cosmetic": "none", "overlay_top_cosmetic": "none",
                "overlay_color_cycle": False, "overlay_row_stripes": False, "overlay_class_swatch": False, "overlay_compact_rows": False, "overlay_rank_numbers": False, "overlay_highlight_me": False, "overlay_dps_graph": False,
                "overlay_bg_opacity": 100, "overlay_bg_zoom": 100, "overlay_bg_darken": 20, "overlay_bg_set": False,
                "overlay_text_autocontrast": "off",
                "overlay_long_names_scroll": False, "overlay_party_enabled": False,
                "meter_save_records": True, "meter_auto_upload": True, "meter_catch_up_uploads": True, "meter_upload_per_fight": True, "meter_upload_before_prune": True, "meter_report_boss_kills": True,
                "meter_report_enemy_hp": True, "meter_report_diagnostics": True, "overlay_plan_autoplay": True,
                # Share gathering and drop data (combat/gathering.py): on by default; anonymous unless the app is
                # signed in to an account, when the character goes along for the account's own Gathering page.
                "share_gathering": True,
                "meter_autostart": True, "meter_log_cache_mb": 1024, "community_contribute_character": True,
                # Record TCP payloads (Live Meter page): every capture records raw TCP while it is on,
                # however it was started. Off by default, and kept out of settings backups.
                "meter_record_packets": False,
                # Roadmap diagnostics (0.2.559): record raw TCP and upload the captures holding a roadmap moment,
                # privately, to the account's server (approved testers). Off by default, kept out of backups.
                "roadmap_diagnostics": False,
                "meter_show_server_name": False,
                "overlay_name_mode": "name",
                "overlay_dps_interpolate": True, "overlay_interpolate_ms": 200, "overlay_show_fps": False,
                "overlay_presets": [], "hotkeys": {}}
    saved = read_json("ui.json") if data_file("ui.json").exists() else {}
    # The native interface is the default since 0.2.426. Every save writes the whole of the settings, so a file from
    # before holds the old default (off) as if it were chosen: a saved value counts only once it was chosen
    # (``interface_native_chosen``), and the new default stands for everyone else.
    if isinstance(saved, dict) and saved.get("interface_native_chosen") is not True:
        saved = {k: v for k, v in saved.items() if k != "interface_native"}
    return {**defaults, **saved}


def set_overlay_background(body: dict) -> dict:
    """Store (or clear) the user's overlay background photo as a local file, and
    record whether one is set in ui.json. The image is never put in ui.json or the
    settings backup — only a flag, so a backup file stays small and shareable."""
    import base64
    from ..paths import home, write_user_json
    png, jpg = home() / "overlay-background.png", home() / "overlay-background.jpg"
    if body.get("clear"):
        for f in (png, jpg):
            f.unlink(missing_ok=True)
        cur = ui_settings(); cur["overlay_bg_set"] = False; write_user_json(cur, "ui.json")
        return {"overlay_bg_set": False}
    data = body.get("data") or ""
    if not isinstance(data, str) or not data.startswith("data:image/"):
        raise ValueError("Provide a PNG or JPEG image")
    header, _, b64 = data.partition(",")
    kind = "png" if "image/png" in header else "jpeg" if ("image/jpeg" in header or "image/jpg" in header) else None
    if kind is None or not b64:
        raise ValueError("The background must be a PNG or JPEG image")
    try:
        raw = base64.b64decode(b64, validate=True)
    except Exception:
        raise ValueError("The image could not be decoded")
    if len(raw) > 8 * 1024 * 1024:
        raise ValueError("The background image must be 8 MB or smaller")
    target, other = (png, jpg) if kind == "png" else (jpg, png)
    other.unlink(missing_ok=True)
    target.write_bytes(raw)
    cur = ui_settings(); cur["overlay_bg_set"] = True; write_user_json(cur, "ui.json")
    return {"overlay_bg_set": True}


def set_overlay_event_sound(body: dict) -> dict:
    """Store (or clear) the user's custom overlay event-notification sound as a local
    file, recording only a flag in ui.json (never the audio itself, so a settings
    backup stays small and shareable). Without a custom sound the overlay plays a
    short built-in chime."""
    import base64
    from ..paths import home, write_user_json
    exts = {"audio/mpeg": "mp3", "audio/mp3": "mp3", "audio/ogg": "ogg",
            "audio/wav": "wav", "audio/x-wav": "wav", "audio/webm": "webm"}
    files = [home() / ("overlay-event-sound." + e) for e in ("mp3", "ogg", "wav", "webm")]
    if body.get("clear"):
        for f in files:
            f.unlink(missing_ok=True)
        cur = ui_settings(); cur["overlay_events_sound_set"] = False; write_user_json(cur, "ui.json")
        return {"overlay_events_sound_set": False}
    data = body.get("data") or ""
    if not isinstance(data, str) or not data.startswith("data:audio/"):
        raise ValueError("Provide an audio file (MP3, OGG, WAV or WebM)")
    header, _, b64 = data.partition(",")
    ext = exts.get(header[5:].split(";")[0])        # strip "data:" then take the mime type
    if not ext or not b64:
        raise ValueError("The sound must be an MP3, OGG, WAV or WebM audio file")
    try:
        raw = base64.b64decode(b64, validate=True)
    except Exception:
        raise ValueError("The audio could not be decoded")
    if len(raw) > 1024 * 1024:
        raise ValueError("The sound must be 1 MB or smaller — keep it short (about 2 seconds)")
    for f in files:
        f.unlink(missing_ok=True)
    (home() / ("overlay-event-sound." + ext)).write_bytes(raw)
    cur = ui_settings(); cur["overlay_events_sound_set"] = True; write_user_json(cur, "ui.json")
    return {"overlay_events_sound_set": True}


class AppServer(ThreadingHTTPServer):
    """The app's HTTP server: a thread a connection, daemon threads, and a listen backlog that holds the
    bursts of short connections the app's own pages make. The handler speaks HTTP/1.0, so every request is
    a connection of its own: a page load opens six at once for its stylesheet and scripts, and the overlay
    windows poll several times a second. socketserver's default backlog of five was enough until the radar's
    window opened beside the meter overlay at launch (0.2.329), two pages loading at the moment the app is
    busiest: on Windows a connection that finds the backlog full is refused outright, a refused script is
    never retried, and the window showed the page without its script, the meter's header and nothing under
    it (0.2.331)."""
    daemon_threads = True
    request_queue_size = 128


def make_server(host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    from . import patch_notes
    patch_notes.started()                 # before this launch writes app_url.txt: was this an update or a new install?
    httpd = AppServer((host, port), Handler)
    HTTPD["server"] = httpd
    HTTPD["closing"] = False
    return httpd


def serve(port: int = 8765, open_browser: bool = True, sync: bool = True, host: str = "127.0.0.1",
          httpd: ThreadingHTTPServer | None = None, open_overlay: bool = True):
    if sync:
        start_sync()
    # This is independent of the game-data sync: it is fast, optional, and never delays the UI.
    from ..combat.share import sync_presets
    if sync:
        threading.Thread(target=sync_presets, daemon=True, name="community-preset-sync").start()
        from ..combat.preset_sync import sync as sync_canonical
        threading.Thread(target=sync_canonical, daemon=True, name="canonical-preset-sync").start()
    httpd = httpd or make_server(host, port)
    host, port = httpd.server_address[:2]
    url = f"http://{host}:{port}/"
    try:                                      # record the live URL so `python -m aion2calc.overlay` can find the app
        (home() / "app_url.txt").write_text(url, encoding="utf-8")
    except Exception:
        pass
    try:
        from ..combat.logs import backfill
        backfill()
    except Exception as err:                  # the app still works without the files
        print("could not write the logs folder:", err)
    print(f"aion2calc app on {url}  (Ctrl+C to stop)")
    print(f"data folder: {home()}   combat logs: {logs_dir()}")
    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    # Recordings the previous launch could not send (quit ran out of time, the server was
    # unreachable) are uploaded shortly after launch, newest first and bounded, when automatic
    # uploads and the catch-up setting are on (the runner checks both). Only on a real
    # user-facing launch, like the overlay and the meter below.
    if open_overlay:
        def _catch_up_uploads():
            try:
                from .meter_runner import Runner, runner
                runner().upload_pending_async("launch", include_live=False, catch_up_days=Runner.CATCH_UP_DAYS,
                                              limit=Runner.CATCH_UP_LIMIT)
            except Exception:
                pass
        threading.Timer(20.0, _catch_up_uploads).start()

        def _send_waiting_diagnostics():      # Roadmap diagnostics' queue (0.2.568), while the option is on
            try:
                from .roadmap_diagnostics import send_waiting
                send_waiting(ui_settings().get("roadmap_diagnostics") is True)
            except Exception:
                pass
        threading.Timer(25.0, _send_waiting_diagnostics).start()
    # Open the transparent overlay alongside the app on launch (on by default). It
    # waits for the game and still follows the AION 2 window when that appears. Only
    # on a real user-facing launch — never a headless/render/CI server — and a no-op
    # where the native overlay (pywebview) is not available.
    if open_overlay and ui_settings().get("overlay_open_on_app_start", True):
        def _overlay_on_app_start():
            try:
                from . import overlay_launch
                if overlay_launch.available():
                    overlay_launch.launch(f"http://{host}:{port}/overlay")
            except Exception:
                pass
        threading.Timer(1.2, _overlay_on_app_start).start()
    # Start the live meter automatically on launch (on by default), so the app and
    # overlay show data without pressing Start — Start/Stop then just pauses/resumes.
    # Best-effort and only on a real user-facing launch (same guard as the overlay),
    # and only when packet capture is actually available, so a missing Npcap/libpcap
    # never surfaces a launch-time error; the user can still press Start to be walked
    # through installing it. Built-in a2tools engine, auto-detected port, remembered
    # Players scope default.
    try:
        rtss_sync()    # resume drawing inside the game when the setting is on
    except Exception:
        traceback.print_exc()
    try:
        radar_sync()   # and listening for Hidden Cubes
    except Exception:
        traceback.print_exc()
    if open_overlay:
        pettracker_sync()   # Pet Tracker's capture, before the player logs in, and its window
    if open_overlay and ui_settings().get("meter_autostart", True):
        def _meter_on_app_start():
            try:
                from . import capture_setup
                from .meter_runner import runner
                r = runner()
                if r.running or (r.thread and r.thread.is_alive()):
                    return
                state = capture_setup.status()
                if not (state.get("supported") and state.get("installed")):
                    return
                r.start("a2tools", auto_port=True, scope="party")
            except Exception:
                pass    # auto-start is best-effort; Start always remains available
        threading.Timer(1.6, _meter_on_app_start).start()
    # Trim the logs folder to the user's cache cap once at launch too, so an
    # already-oversized folder is cleaned even before the next capture saves.
    def _prune_logs_on_start():
        try:
            cap_mb = ui_settings().get("meter_log_cache_mb", 1024)
            if isinstance(cap_mb, int) and not isinstance(cap_mb, bool) and cap_mb > 0:
                from ..combat.sessions import prune_logs
                from .meter_runner import upload_evictor
                prune_logs(cap_mb * 1024 * 1024, evict=upload_evictor())
        except Exception:
            pass
    threading.Timer(2.0, _prune_logs_on_start).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        # The overlay windows close first and on their own: the capture's stop can take seconds (the
        # final save, a join that times out) or fail, and until 0.2.331 a failure there skipped the
        # close and left the overlays on screen after the app had gone.
        try:
            from . import overlay_launch
            overlay_launch.close()
        except Exception:
            pass
        try:
            from .meter_runner import runner
            runner().stop()
        except Exception:
            pass
        httpd.server_close()
