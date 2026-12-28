"""Roadmap diagnostics (0.2.559): an opt-in that records raw TCP and, when a capture holds one of the situations
the roadmap waits on, uploads it privately to the log server.

The roadmap's remaining protocol items wait on captures of particular moments (docs/COMBAT_ROADMAP.md, "Waiting on
the owner"). With **Roadmap diagnostics** on, every capture records raw TCP (as Record TCP payloads does), this
module's scanner marks those moments as they happen, and when the capture ends its diagnostic ZIP is uploaded to
the account's log server, where only accounts the server's operator approved may upload and nothing is published
(server 0.2.185). A capture the player saved an on-screen note in (roadmap_reports.py) is uploaded too, whether or
not the scanner recognised its moment (0.2.568). One with neither is not uploaded; its ZIP is deleted unless Record
TCP payloads is on too, which keeps every ZIP as before. What the app couldn't send before it closed is sent after
the next launch (0.2.568).

The moments:

* ``instance-entry`` -- an instance entered from the open world (how the game hands over to the instance's
  connection; Krao Cave from town is the one the roadmap names);
* ``abyss-corridor`` -- an Abyss Corridor run (maps 5040xx; what the Artifact UI shows waits on a matched record);
* ``arena`` -- an arena or battlefield match;
* ``open-world-party`` -- a party in the open world (the party list's layouts, members missing from the overlay);
* ``teleport`` -- a zone load in the open world (Kibelisk teleports: the map under the replay).

A raw capture holds other players' character names and the game's traffic. It goes only to the server the app is
signed in to, with the account's credential, and only when the account is approved there.
"""
from __future__ import annotations

import json
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ITEMS = {
    "instance-entry": "An instance entered from the open world",
    "abyss-corridor": "An Abyss Corridor run",
    "arena": "An arena or battlefield match",
    "open-world-party": "A party in the open world",
    "teleport": "A teleport in the open world",
}
#: The same moment of the same kind is marked again only after this long (a party stays a party).
COOLDOWN_MS = {"open-world-party": 30 * 60_000, "teleport": 60_000}
PER_CAPTURE = 200
CORRIDOR_MAPS = range(504000, 505000)       # the 23 October corridor runs were maps 504001 and 504002
QUEUE_FILE = "roadmap-uploads.json"
DONE_KEPT = 20
#: Captures waiting to upload (the account isn't approved yet, or the server can't be reached) are capped: past
#: either limit the oldest leaves the queue, its ZIP deleted unless Record TCP payloads keeps it.
MAX_PENDING = 10
MAX_PENDING_BYTES = 2 * 1024 ** 3
ELIGIBILITY_AGE = 300.0
_LOCK = threading.Lock()
_SENDING = threading.Lock()                  # one sender at a time: a second waits, then reads the queue afresh
_ELIGIBILITY: dict = {}


def _iso(ms: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(ms / 1000)) + f".{int(ms) % 1000:03d}Z"


class RoadmapScanner:
    """Per-capture state; ``observe`` returns the rows a packet's decoded state raised (``kind`` "roadmap")."""

    def __init__(self, per_capture: int = PER_CAPTURE):
        self.per_capture = per_capture
        self.raised = 0
        self.last: dict = {}
        self.context = None          # (map_id, instance id, open world) of the last packet
        self.epoch = None
        self.in_arena = False

    def _raise(self, out, item, key, now_ms, note):
        if self.raised >= self.per_capture:
            return
        cooldown = COOLDOWN_MS.get(item, 0)
        last = self.last.get((item, key))
        if last is not None and (not cooldown or now_ms - last < cooldown):
            return
        self.last[(item, key)] = now_ms
        self.raised += 1
        out.append({"kind": "roadmap", "status": "confirmed", "label": item, "source": "auto",
                    "note": ITEMS[item] + (f" ({note})" if note else ""), "at": _iso(now_ms), "t_ms": int(now_ms)})

    def observe(self, session, engine, events, timestamp_ms=None) -> list[dict]:
        from ..meter.a2parser.engine import OPEN_WORLD_MAPS
        now_ms = timestamp_ms if timestamp_ms is not None else int(time.time() * 1000)
        out: list[dict] = []
        map_id, instance = getattr(engine, "map_id", None), getattr(engine, "dungeon_id", None)
        open_world = bool(map_id) and map_id in OPEN_WORLD_MAPS and not instance
        epoch = getattr(session, "epoch", None)
        if self.context is not None and map_id:
            old_map, old_instance, old_open = self.context
            if old_open and instance and instance != old_instance:
                self._raise(out, "instance-entry", instance, now_ms, f"map {map_id}, instance {instance}")
            if map_id in CORRIDOR_MAPS and map_id != old_map:
                self._raise(out, "abyss-corridor", (map_id, epoch), now_ms, f"map {map_id}")
            if open_world and old_open and epoch is not None and self.epoch is not None and epoch != self.epoch:
                self._raise(out, "teleport", (map_id, epoch), now_ms, f"map {map_id}")
        in_arena = bool(getattr(engine, "arena_in_progress", lambda: False)())
        if in_arena and not self.in_arena:
            match = (getattr(engine, "arena", None) or {}).get("match")
            self._raise(out, "arena", match, now_ms, f"match {match}" if match is not None else "")
        self.in_arena = in_arena
        if open_world and len(getattr(engine, "roster", None) or {}) >= 2:
            self._raise(out, "open-world-party", map_id, now_ms, f"map {map_id}")
        if map_id:
            self.context = (map_id, instance, open_world)
        self.epoch = epoch
        return out


# --------------------------------------------------------------------------------------------- the server side
def _account():
    from ..combat.account import signed_in_account
    return signed_in_account()


def eligibility(refresh: bool = False) -> dict:
    """Whether this app's account may upload captures to its server, cached for five minutes:
    ``{"allowed", "role", "reason", "server", "max_bytes", "retention_days"}``."""
    found = _account()
    if not found:
        return {"allowed": False, "reason": "Sign in on the Account page first", "server": None}
    server, token = found
    now = time.monotonic()
    with _LOCK:
        cached = _ELIGIBILITY.get(server)
        if cached and not refresh and now - cached[0] < ELIGIBILITY_AGE:
            return dict(cached[1])
    from ..combat.account import SignedOut, _call
    try:
        out = _call(server, "GET", "/api/v1/diagnostics/eligibility", token=token, timeout=15)
        out = {"allowed": out.get("allowed") is True, "role": out.get("role"), "server": server,
               "max_bytes": out.get("max_bytes"), "retention_days": out.get("retention_days"),
               "reason": None if out.get("allowed") else
               "This account isn't approved for diagnostic uploads yet: the server's owner approves it"}
    except SignedOut:
        out = {"allowed": False, "reason": "Sign in again on the Account page", "server": server}
    except ValueError as exc:
        text = str(exc)
        if "no accounts yet" in text or "(404)" in text:
            text = "This log server doesn't take diagnostic captures yet (it needs server 0.2.185)"
        out = {"allowed": False, "reason": text, "server": server}
    with _LOCK:
        _ELIGIBILITY[server] = (now, out)
    return dict(out)


def _queue_path() -> Path:
    from ..paths import home
    folder = home() / "diagnostics"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / QUEUE_FILE


def _read_queue() -> dict:
    try:
        data = json.loads(_queue_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    return {"pending": [p for p in data.get("pending") or [] if isinstance(p, dict) and p.get("file")],
            "done": [d for d in data.get("done") or [] if isinstance(d, dict)][-DONE_KEPT:],
            "failed": [f for f in data.get("failed") or [] if isinstance(f, dict)][-DONE_KEPT:]}


def _write_queue(data: dict) -> None:
    path = _queue_path()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    tmp.replace(path)


def after_capture(export: dict | None, rows: list[dict], keep_local: bool, app_version: str = "",
                  marks: list[dict] | None = None) -> dict:
    """A capture ended with its diagnostic ZIP written (``export["file"]``): queue it for upload when it holds a
    roadmap moment or a saved on-screen note, else delete the ZIP unless Record TCP payloads keeps it. Returns what
    was done."""
    from .roadmap_reports import noted_items
    path = Path(str((export or {}).get("file") or ""))
    if not path.name or not path.is_file():
        return {"queued": False, "reason": "no diagnostic ZIP"}
    items = sorted({r["label"] for r in rows if r.get("kind") == "roadmap" and r.get("label") in ITEMS}
                   | set(noted_items(marks or [])))
    if not items:
        if not keep_local:
            path.unlink(missing_ok=True)
        return {"queued": False, "deleted": not keep_local, "reason": "no roadmap moment or note in this capture"}
    with _LOCK:
        data = _read_queue()
        if not any(p["file"] == str(path) for p in data["pending"]):
            data["pending"].append({"file": str(path), "items": items, "keep_local": bool(keep_local),
                                    "app_version": app_version, "added": time.time(), "tries": 0})
        dropped = _trim(data)
        _write_queue(data)
    return {"queued": True, "items": items, "dropped": dropped}


def queue_report(path: Path, items: list, app_version: str = "") -> dict:
    """A test report's ZIP (roadmap_reports.py) joins the upload queue as the server's ``report`` kind, and is
    deleted once it is sent."""
    with _LOCK:
        data = _read_queue()
        data["pending"].append({"file": str(path), "items": list(items), "keep_local": False, "kind": "report",
                                "app_version": app_version, "added": time.time(), "tries": 0})
        dropped = _trim(data)
        _write_queue(data)
    return {"queued": True, "items": list(items), "dropped": dropped}


def _size(entry: dict) -> int:
    try:
        return Path(entry["file"]).stat().st_size
    except OSError:
        return 0


def _trim(data: dict) -> int:
    """Keep the waiting captures within MAX_PENDING and MAX_PENDING_BYTES, dropping the oldest first (never the
    newest). A dropped capture's ZIP is deleted unless it is kept, and it is listed among the failed ones."""
    dropped = 0
    while len(data["pending"]) > 1 and (len(data["pending"]) > MAX_PENDING
                                        or sum(_size(e) for e in data["pending"]) > MAX_PENDING_BYTES):
        entry = data["pending"].pop(0)
        if not entry.get("keep_local"):
            Path(entry["file"]).unlink(missing_ok=True)
        data["failed"] = (data["failed"] + [{**entry, "error": "dropped: too many captures waiting to upload",
                                             "at": time.time()}])[-DONE_KEPT:]
        dropped += 1
    return dropped


def _upload(server: str, token: str, path: Path, items: list, app_version: str, kind: str = "capture") -> dict:
    from ..combat.share import discover
    try:
        known = (discover(server) or {}).get("diagnostics") or {}
    except Exception:
        known = {}
    url = known.get("upload_url") or server.rstrip("/") + "/api/v1/diagnostics/captures"
    info = json.dumps({"kind": kind if kind in ("capture", "report") else "capture", "items": items,
                       "app_version": app_version or ""})
    headers = {"User-Agent": "aion2calc", "Accept": "application/json", "Content-Type": "application/zip",
               "Content-Length": str(path.stat().st_size), "X-Account-Token": token, "X-Capture-Info": info}

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None
    with path.open("rb") as body:
        req = urllib.request.Request(url, body, headers, method="POST")
        with urllib.request.build_opener(NoRedirect).open(req, timeout=600) as response:
            return json.loads(response.read() or b"{}")


def process(upload=None) -> dict:
    """Upload the queued captures to the signed-in account's server, oldest first. A capture uploaded (or one the
    server already had) leaves the queue, and its ZIP is deleted unless it is kept; one refused for good (too big,
    not a ZIP) leaves the queue and its ZIP stays; anything else stays queued for the next try."""
    with _SENDING:
        return _process(upload or _upload)


def _process(upload) -> dict:
    found = _account()
    with _LOCK:
        data = _read_queue()
    if not data["pending"]:
        return {"uploaded": 0, "pending": 0}
    if not found:
        return {"uploaded": 0, "pending": len(data["pending"]), "reason": "Sign in on the Account page first"}
    allowed = eligibility()
    if not allowed.get("allowed"):
        return {"uploaded": 0, "pending": len(data["pending"]), "reason": allowed.get("reason")}
    server, token = found
    uploaded, kept, failed = 0, [], []
    for entry in data["pending"]:
        path = Path(entry["file"])
        if not path.is_file():
            continue                                  # deleted meanwhile: nothing to send
        try:
            out = upload(server, token, path, entry.get("items") or [], entry.get("app_version") or "",
                         entry.get("kind") or "capture")
        except urllib.error.HTTPError as exc:
            if exc.code in (400, 413):
                failed.append({**entry, "error": f"refused ({exc.code})", "at": time.time()})
                continue
            kept.append({**entry, "tries": int(entry.get("tries") or 0) + 1, "error": f"HTTP {exc.code}"})
            continue
        except (OSError, ValueError) as exc:
            kept.append({**entry, "tries": int(entry.get("tries") or 0) + 1, "error": str(exc)[:200]})
            continue
        uploaded += 1
        data["done"].append({"id": out.get("id"), "kind": entry.get("kind") or "capture",
                             "items": entry.get("items") or [], "size": out.get("size"),
                             "duplicate": bool(out.get("duplicate")), "at": time.time()})
        if not entry.get("keep_local"):
            path.unlink(missing_ok=True)
    with _LOCK:
        latest = _read_queue()
        handled = {e["file"] for e in data["pending"]}
        latest["pending"] = kept + [p for p in latest["pending"] if p["file"] not in handled]
        latest["done"] = (latest["done"] + [d for d in data["done"] if d not in latest["done"]])[-DONE_KEPT:]
        latest["failed"] = (latest["failed"] + failed)[-DONE_KEPT:]
        _write_queue(latest)
    return {"uploaded": uploaded, "pending": len(kept), "failed": len(failed)}


def process_in_background() -> threading.Thread:
    thread = threading.Thread(target=lambda: _quiet(process), name="roadmap-upload", daemon=True)
    thread.start()
    return thread


def send_waiting(enabled: bool) -> bool:
    """After launch: send what an earlier launch queued and couldn't send (the app closed first, the server was
    unreachable), while Roadmap diagnostics is still on. Returns whether anything was waiting."""
    if not enabled:
        return False
    with _LOCK:
        waiting = bool(_read_queue()["pending"])
    if waiting:
        process_in_background()
    return waiting


def _quiet(work):
    try:
        work()
    except Exception:            # an upload problem must never reach the capture
        pass


def status(enabled: bool) -> dict:
    """What the Live Meter page shows: on or off, whether the account may upload, the queue and recent uploads."""
    with _LOCK:
        data = _read_queue()
    out = {"enabled": bool(enabled), "items": ITEMS, "pending": len(data["pending"]),
           "recent": list(reversed(data["done"]))[:5]}
    if enabled:
        out["eligibility"] = eligibility()
    return out
