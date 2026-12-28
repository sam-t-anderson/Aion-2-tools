"""Roadmap reports (0.2.560): what only a player can see, sent with Roadmap diagnostics' private upload.

Roadmap diagnostics (roadmap_diagnostics.py) records the captures the roadmap waits on, but some items need what
is on the screen or what a player tried by hand (docs/COMBAT_ROADMAP.md, "Waiting on the owner"):

* **On-screen notes** belong to a capture: the Artifact UI's numbers and the Abyss Points in an Abyss Corridor run,
  the name of the Kibelisk a teleport arrived at. When the capture notes the matching moment the Live Meter page
  asks for them; a note is a mark with its values, on the capture's clock, so it travels in the capture's
  ``marks.jsonl`` and the capture's upload.
* **Test reports** stand alone: the RTSS and Hidden Cube radar live tests, an overlay screenshot with the overlay's
  settings, the arcana set check. A report is a small ZIP (``report.json``, the settings the test concerns, an
  optional screenshot) queued and uploaded like a capture, as the server's ``report`` kind.

Both pages (web and native) build their forms from ``definitions()``, so the fields are defined once here.
"""
from __future__ import annotations

import base64
import binascii
import json
import platform
import time
import zipfile
from pathlib import Path

CHOICE, TEXT, NUMBER = "choice", "text", "number"
TEXT_LIMIT = 300
SCREENSHOT_LIMIT = 8 * 1024 * 1024

#: On-screen notes, by the roadmap moment that asks for them (roadmap_diagnostics.ITEMS).
PROMPTS = {
    "abyss-corridor": {
        "label": "artifact-ui",
        "title": "The Artifact UI and your Abyss Points",
        "ask": "An Abyss Corridor run started: note the Artifact UI's numbers and your Abyss Points now, and again "
               "at the exit.",
        "fields": [
            {"id": "when", "label": "Seen", "type": CHOICE, "options": ["At entry", "At exit", "During the run"],
             "required": True},
            {"id": "holders", "label": "Who holds each artifact in the Artifact UI", "type": TEXT,
             "hint": "left Elyos, middle Asmodian, right Elyos"},
            # "usage_time" since 0.2.560; the 16 December rework gave the corridors a five-minute limit and keys
            {"id": "usage_time", "label": "Corridor time and keys shown, if any", "type": TEXT,
             "hint": "4:32 left, 5 keys"},
            {"id": "abyss_points", "label": "Abyss Points (character window)", "type": NUMBER},
        ],
    },
    "teleport": {
        "label": "kibelisk",
        "title": "The Kibelisk you arrived at",
        "ask": "You teleported: if it was to a Kibelisk, note its name.",
        "fields": [
            {"id": "name", "label": "Kibelisk name", "type": TEXT, "required": True},
            {"id": "region", "label": "Region", "type": CHOICE, "options": ["Verteron", "Altgard", "Other"]},
        ],
    },
}

_RATING = ["Right", "Needs adjusting", "Didn't work"]

#: The hands-on tests, each with the settings its report carries (by key prefix) and whether it takes a screenshot.
TESTS = {
    "rtss": {
        "title": "RTSS live test (Settings → In-game (RTSS), Windows)",
        "settings": ("rtss_",),
        "screenshot": "optional",
        "fields": [
            {"id": "position", "label": "Position", "type": CHOICE, "options": _RATING, "required": True},
            {"id": "size", "label": "Size", "type": CHOICE, "options": _RATING, "required": True},
            {"id": "colour_tags", "label": "Colour tags", "type": CHOICE, "options": _RATING, "required": True},
            {"id": "notes", "label": "What to change", "type": TEXT},
        ],
    },
    "cube-radar": {
        "title": "Hidden Cube radar live test (Settings → Overlay → Hidden Cube radar, Windows)",
        "settings": ("radar_",),
        "screenshot": "optional",
        "fields": [
            {"id": "ahead_behind", "label": "Tells a cube ahead from one behind", "type": CHOICE,
             "options": ["Yes", "Sometimes", "No"], "required": True},
            {"id": "range", "label": "How far off it hears a cube", "type": TEXT},
            {"id": "feather", "label": "A feather still passes for a cube after Ctrl+4", "type": CHOICE,
             "options": ["No", "Sometimes", "Yes"]},
            {"id": "sensitivity", "label": "The sensitivity that works", "type": TEXT},
            {"id": "notes", "label": "Notes (what the status line said)", "type": TEXT},
        ],
    },
    "overlay": {
        "title": "Overlay screenshot (any background mode)",
        "settings": ("overlay_",),
        "screenshot": "required",
        "fields": [
            {"id": "missing", "label": "A line the game sent that's missing", "type": TEXT},
            {"id": "differs", "label": "What still differs from what you want", "type": TEXT},
        ],
    },
    "arcana-sets": {
        "title": "Arcana set bonuses (character window)",
        "settings": (),
        "screenshot": "optional",
        "fields": [
            {"id": "set", "label": "Set", "type": CHOICE, "options": ["Primal Vigor", "Punishing Overture"],
             "required": True},
            {"id": "two_full", "label": "PvE Attack with 2 cards, full HP", "type": NUMBER, "required": True},
            {"id": "four_full", "label": "PvE Attack with 4 cards, full HP", "type": NUMBER, "required": True},
            {"id": "four_low", "label": "PvE Attack with 4 cards, HP under 70 %", "type": NUMBER},
            {"id": "notes", "label": "Notes", "type": TEXT},
        ],
    },
}


#: Each test's own name for its report file, so a file name holds only the app's words, never the request's.
_FILE_STEMS = {"rtss": "rtss", "cube-radar": "cube-radar", "overlay": "overlay", "arcana-sets": "arcana-sets"}


def definitions() -> dict:
    """What both pages build their forms from."""
    return {"prompts": PROMPTS, "tests": {k: {key: v for key, v in t.items() if key != "settings"}
                                          for k, t in TESTS.items()}}


def clean_values(fields: list[dict], values) -> dict:
    """The form's answers, checked against its fields: a choice is one of its options, a number reads as one, text
    is one line of up to 300 characters, and a required field is answered. Unknown fields are left out."""
    if not isinstance(values, dict):
        raise ValueError("values are the form's answers")
    out: dict = {}
    for field in fields:
        raw = values.get(field["id"])
        text = " ".join(str(raw).split())[:TEXT_LIMIT] if raw is not None and not isinstance(raw, bool) else ""
        if not text:
            if field.get("required"):
                raise ValueError(f"{field['label']}: required")
            continue
        if field["type"] == CHOICE:
            if text not in field["options"]:
                raise ValueError(f"{field['label']}: one of {', '.join(field['options'])}")
            out[field["id"]] = text
        elif field["type"] == NUMBER:
            try:
                number = float(text.replace(",", ""))
            except ValueError:
                raise ValueError(f"{field['label']}: a number") from None
            if number != number or abs(number) > 1e12:
                raise ValueError(f"{field['label']}: a number")
            out[field["id"]] = int(number) if number.is_integer() else number
        else:
            out[field["id"]] = text
    return out


def note_for(item: str, values) -> tuple[str, str, dict]:
    """An on-screen note's mark: (label, note, values) for the moment ``item`` asked for."""
    prompt = PROMPTS.get(item)
    if prompt is None:
        raise ValueError("item is " + " or ".join(PROMPTS))
    clean = clean_values(prompt["fields"], values)
    labels = {f["id"]: f["label"] for f in prompt["fields"]}
    note = "; ".join(f"{labels[k]}: {v}" for k, v in clean.items())[:200]
    return prompt["label"], note, clean


def noted_items(marks: list[dict]) -> list[str]:
    """The items a capture holds a saved on-screen note for (0.2.568): the note says the moment happened, whether
    or not the scanner recognised it (a reworked corridor can sit on a map it doesn't know)."""
    labels = {prompt["label"]: item for item, prompt in PROMPTS.items()}
    return sorted({labels[m["label"]] for m in marks
                   if m.get("source") == "roadmap" and m.get("values") and m.get("label") in labels})


def due(rows: list[dict], marks: list[dict]) -> list[dict]:
    """The prompts a capture is waiting on: each item with a prompt whose latest moment has no note after it."""
    out = []
    for item, prompt in PROMPTS.items():
        raised = [r for r in rows if r.get("label") == item]
        if not raised:
            continue
        last = max(int(r.get("t_ms") or 0) for r in raised)
        answered = any(m.get("label") == prompt["label"] and int(m.get("t_ms") or 0) >= last for m in marks)
        if not answered:
            out.append({"item": item, "title": prompt["title"], "ask": prompt["ask"], "at_ms": last})
    return out


def _screenshot(data) -> tuple[str, bytes] | None:
    """A screenshot sent as a data URL or plain base64: PNG or JPEG, up to 8 MB."""
    if not data:
        return None
    text = str(data)
    if text.startswith("data:"):
        text = text.split(",", 1)[-1]
    try:
        raw = base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("the screenshot didn't read") from None
    if len(raw) > SCREENSHOT_LIMIT:
        raise ValueError("the screenshot is over 8 MB")
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "screenshot.png", raw
    if raw.startswith(b"\xff\xd8\xff"):
        return "screenshot.jpg", raw
    raise ValueError("the screenshot is a PNG or JPEG image")


def build_report(test: str, values, screenshot=None, app_version: str = "", settings: dict | None = None) -> Path:
    """Write a test report's ZIP into the diagnostics folder and return its path."""
    spec = TESTS.get(test)
    stem = _FILE_STEMS.get(test)
    if spec is None or stem is None:
        raise ValueError("test is " + ", ".join(TESTS))
    clean = clean_values(spec["fields"], values)
    shot = _screenshot(screenshot)
    if spec["screenshot"] == "required" and shot is None:
        raise ValueError("this report needs a screenshot")
    if settings is None:
        from .server import ui_settings
        from .settings_backup import backed_up
        settings = backed_up(ui_settings())
    chosen = {k: v for k, v in settings.items() if spec["settings"] and k.startswith(spec["settings"])}
    from ..paths import home
    folder = home() / "diagnostics"
    folder.mkdir(parents=True, exist_ok=True)
    now = time.time()
    stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime(now))
    path = folder / f"aion2calc-report-{stem}-{stamp}.zip"
    n = 1
    while path.exists():
        n += 1
        path = folder / f"aion2calc-report-{stem}-{stamp}-{n}.zip"
    document = {"format": "aion2calc-roadmap-report", "version": 1, "test": stem, "title": spec["title"],
                "values": clean, "app_version": app_version,
                "platform": f"{platform.system()} {platform.release()}".strip(),
                "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)),
                "screenshot": shot[0] if shot else None, "settings": sorted(chosen)}
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("report.json", json.dumps(document, ensure_ascii=False, indent=2) + "\n")
        if spec["settings"]:
            z.writestr("settings.json", json.dumps(chosen, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
        if shot:
            z.writestr(shot[0], shot[1])
    return path
