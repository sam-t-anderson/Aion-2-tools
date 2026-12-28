"""Roadmap diagnostics (0.2.559, app/roadmap_diagnostics.py): an opt-in that records raw TCP, notes the moments the
roadmap waits on, and uploads only the captures holding one, privately, to the account's log server."""
import json
import time
import urllib.error
import zipfile
from types import SimpleNamespace

import pytest

from aion2calc.app import meter_runner as MR
from aion2calc.app import roadmap_diagnostics as RD

ABYSS = 20                        # an open-world map (engine.OBSERVED_OPEN_WORLD_MAPS)


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path / "home"))
    RD._ELIGIBILITY.clear()
    return tmp_path


def _settings(**values):
    from aion2calc.app.server import ui_settings
    from aion2calc.paths import write_user_json
    write_user_json({**ui_settings(), **values}, "ui.json")


def _engine(map_id, instance=0, roster=(), arena=False):
    match = {"match": 7, "result": None, "map": map_id} if arena else None
    return SimpleNamespace(map_id=map_id, dungeon_id=instance, roster={n: {} for n in roster}, arena=match,
                           arena_in_progress=lambda: arena)


def _zip(path, text="capture"):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("capture-summary.txt", text)
    return path


# ------------------------------------------------------------------------------------------------------ the scanner
def test_the_scanner_notes_each_roadmap_moment_once():
    scan, session = RD.RoadmapScanner(), SimpleNamespace(epoch=1)
    seen = lambda engine, t: [r["label"] for r in scan.observe(session, engine, [], t)]
    assert seen(_engine(ABYSS), 1_000) == []                                   # the first packet: nothing to compare
    assert seen(_engine(ABYSS, roster=("A", "B")), 2_000) == ["open-world-party"]
    assert seen(_engine(ABYSS, roster=("A", "B")), 3_000) == []                # a party stays a party
    session.epoch = 2
    assert seen(_engine(ABYSS), 4_000) == ["teleport"]                         # a zone load in the open world
    assert seen(_engine(600_001, instance=600_001), 5_000) == ["instance-entry"]
    assert seen(_engine(600_001, instance=600_001), 6_000) == []
    assert seen(_engine(504_001, instance=504_001), 7_000) == ["abyss-corridor"]   # entered from an instance: no entry
    assert seen(_engine(9_001, arena=True), 8_000) == ["arena"]
    assert seen(_engine(9_001, arena=True), 9_000) == []
    session.epoch = 3
    assert seen(_engine(ABYSS, roster=("A", "B")), 31 * 60_000) == ["open-world-party"]   # half an hour on
    rows = scan.observe(session, _engine(600_002, instance=600_002), [], 31 * 60_000 + 1)
    assert rows[0]["kind"] == "roadmap" and rows[0]["source"] == "auto" and rows[0]["at"].endswith("Z")
    assert rows[0]["note"] == "An instance entered from the open world (map 600002, instance 600002)"


def test_the_scanner_stops_at_its_cap():
    scan, session = RD.RoadmapScanner(per_capture=2), SimpleNamespace(epoch=0)
    for t in range(10):
        session.epoch = t
        scan.observe(session, _engine(ABYSS), [], t * 120_000)
    assert scan.raised == 2


# -------------------------------------------------------------------------------------------- the capture's end
def test_only_a_capture_holding_a_moment_is_queued_and_the_rest_deleted(home):
    plain = _zip(home / "plain.zip")
    assert RD.after_capture({"file": str(plain)}, [], keep_local=False)["queued"] is False
    assert not plain.exists()                                                 # Record TCP payloads off: not kept
    kept = _zip(home / "kept.zip")
    RD.after_capture({"file": str(kept)}, [], keep_local=True)
    assert kept.exists()                                                      # Record TCP payloads on: kept as before
    held = _zip(home / "held.zip")
    rows = [{"kind": "roadmap", "label": "arena"}, {"kind": "roadmap", "label": "teleport"},
            {"kind": "mark", "label": "shield"}]
    out = RD.after_capture({"file": str(held)}, rows, keep_local=False, app_version="0.2.559")
    assert out == {"queued": True, "items": ["arena", "teleport"], "dropped": 0}
    queue = json.loads((home / "home" / "diagnostics" / RD.QUEUE_FILE).read_text())
    assert [p["file"] for p in queue["pending"]] == [str(held)] and queue["pending"][0]["app_version"] == "0.2.559"


def test_a_saved_note_uploads_the_capture_whatever_the_scanner_saw(home):
    """0.2.568: the reworked corridor can sit on a map the scanner doesn't know, and the note says it happened."""
    note = {"kind": "mark", "label": "artifact-ui", "source": "roadmap", "values": {"when": "At entry"}}
    noted = _zip(home / "noted.zip")
    out = RD.after_capture({"file": str(noted)}, [], keep_local=False, marks=[note])
    assert out == {"queued": True, "items": ["abyss-corridor"], "dropped": 0} and noted.exists()
    both = _zip(home / "both.zip")                                             # beside a moment, each item once
    rows = [{"kind": "roadmap", "label": "abyss-corridor"}, {"kind": "roadmap", "label": "arena"}]
    kibelisk = {"kind": "mark", "label": "kibelisk", "source": "roadmap", "values": {"name": "Ishalgen"}}
    assert RD.after_capture({"file": str(both)}, rows, keep_local=False, marks=[note, note, kibelisk])["items"] == [
        "abyss-corridor", "arena", "teleport"]
    plain = _zip(home / "plain.zip")                                           # an ordinary mark is no such note
    marks = [{"kind": "mark", "label": "shield", "source": "button"},
             {"kind": "mark", "label": "artifact-ui", "source": "button"}]
    assert RD.after_capture({"file": str(plain)}, [], keep_local=False, marks=marks)["queued"] is False
    assert not plain.exists()


def test_what_waited_when_the_app_closed_is_sent_after_the_next_launch(home, monkeypatch):
    sent = []
    monkeypatch.setattr(RD, "process_in_background", lambda: sent.append(True))
    assert RD.send_waiting(True) is False and not sent                         # nothing waits
    RD.after_capture({"file": str(_zip(home / "w.zip"))}, [{"kind": "roadmap", "label": "arena"}], keep_local=False)
    assert RD.send_waiting(False) is False and not sent                        # turned off since: nothing leaves
    assert RD.send_waiting(True) is True and sent == [True]


def test_two_senders_never_send_the_same_capture(home, monkeypatch):
    import threading
    monkeypatch.setattr(RD, "_account", lambda: ("https://logs.test", "token"))
    monkeypatch.setattr(RD, "eligibility", lambda refresh=False: {"allowed": True})
    path = _zip(home / "once.zip")
    RD.after_capture({"file": str(path)}, [{"kind": "roadmap", "label": "arena"}], keep_local=False)
    inside, go, sent = threading.Event(), threading.Event(), []

    def upload(server, token, p, items, version, kind="capture"):
        sent.append(p)
        inside.set()
        assert go.wait(5)
        return {"id": "dc_1", "size": 1}
    first = threading.Thread(target=RD.process, args=(upload,))
    second = threading.Thread(target=RD.process, args=(upload,))
    first.start()
    assert inside.wait(5)
    second.start()
    second.join(0.3)
    assert second.is_alive()                                                   # it waits for the first
    go.set()
    first.join(5), second.join(5)
    assert sent == [path] and not path.exists() and RD.status(False)["pending"] == 0


def test_captures_waiting_to_upload_are_capped_oldest_first(home, monkeypatch):
    monkeypatch.setattr(RD, "MAX_PENDING", 3)
    rows = [{"kind": "roadmap", "label": "arena"}]
    zips = [_zip(home / f"c{i}.zip") for i in range(4)]
    for z in zips[:3]:
        assert RD.after_capture({"file": str(z)}, rows, keep_local=False)["dropped"] == 0
    kept = _zip(home / "kept.zip")
    monkeypatch.setattr(RD, "MAX_PENDING", 4)
    RD.after_capture({"file": str(kept)}, rows, keep_local=True)              # four waiting: within the cap
    monkeypatch.setattr(RD, "MAX_PENDING", 3)
    assert RD.after_capture({"file": str(zips[3])}, rows, keep_local=False)["dropped"] == 2
    queue = json.loads((home / "home" / "diagnostics" / RD.QUEUE_FILE).read_text())
    assert [p["file"] for p in queue["pending"]] == [str(zips[2]), str(kept), str(zips[3])]
    assert not zips[0].exists() and not zips[1].exists()                      # the oldest two dropped, ZIPs deleted
    assert [f["file"] for f in queue["failed"]] == [str(zips[0]), str(zips[1])]
    assert all(f["error"].startswith("dropped") for f in queue["failed"])
    monkeypatch.setattr(RD, "MAX_PENDING", 10)
    monkeypatch.setattr(RD, "MAX_PENDING_BYTES", 1)                           # by size: the newest always stays
    big = _zip(home / "big.zip")
    assert RD.after_capture({"file": str(big)}, rows, keep_local=False)["dropped"] == 3
    queue = json.loads((home / "home" / "diagnostics" / RD.QUEUE_FILE).read_text())
    assert [p["file"] for p in queue["pending"]] == [str(big)] and kept.exists()   # a kept ZIP isn't deleted


def test_the_queue_uploads_to_the_signed_in_server_and_keeps_what_failed(home, monkeypatch):
    monkeypatch.setattr(RD, "_account", lambda: ("https://logs.test", "a2app_" + "x" * 43))
    monkeypatch.setattr(RD, "eligibility", lambda refresh=False: {"allowed": True, "role": "tester"})
    files = [_zip(home / f"{name}.zip", name) for name in ("sent", "big", "offline")]
    for path in files:
        RD.after_capture({"file": str(path)}, [{"kind": "roadmap", "label": "arena"}], keep_local=False)
    calls = []

    def upload(server, token, path, items, version, kind="capture"):
        calls.append((server, path.name, items))
        if path.name == "big.zip":
            raise urllib.error.HTTPError("u", 413, "too big", {}, None)
        if path.name == "offline.zip":
            raise OSError("no route")
        return {"id": "cap_0123456789abcdef", "size": path.stat().st_size, "duplicate": False}
    out = RD.process(upload)
    assert out == {"uploaded": 1, "pending": 1, "failed": 1}
    assert calls[0] == ("https://logs.test", "sent.zip", ["arena"])
    assert not files[0].exists() and files[1].exists() and files[2].exists()   # sent: deleted; refused: kept
    status = RD.status(True)
    assert status["pending"] == 1 and status["recent"][0]["id"] == "cap_0123456789abcdef"
    assert RD.process(lambda *a: {"id": "cap_fedcba9876543210"})["uploaded"] == 1
    assert RD.status(False)["pending"] == 0 and "eligibility" not in RD.status(False)


def test_nothing_is_sent_without_an_approved_signed_in_account(home, monkeypatch):
    path = _zip(home / "held.zip")
    RD.after_capture({"file": str(path)}, [{"kind": "roadmap", "label": "arena"}], keep_local=False)
    sent = []
    monkeypatch.setattr(RD, "_account", lambda: None)
    assert RD.process(lambda *a: sent.append(a))["reason"] == "Sign in on the Account page first"
    monkeypatch.setattr(RD, "_account", lambda: ("https://logs.test", "a2app_" + "x" * 43))
    monkeypatch.setattr(RD, "eligibility", lambda refresh=False: {"allowed": False, "reason": "not approved"})
    assert RD.process(lambda *a: sent.append(a))["reason"] == "not approved"
    assert sent == [] and path.exists()


def test_eligibility_reads_the_server_and_says_why_not(home, monkeypatch):
    from aion2calc.combat import account
    monkeypatch.setattr(RD, "_account", lambda: None)
    assert RD.eligibility()["reason"] == "Sign in on the Account page first"
    monkeypatch.setattr(RD, "_account", lambda: ("https://logs.test", "a2app_" + "x" * 43))
    answers = iter([{"allowed": True, "role": "owner", "max_bytes": 1, "retention_days": 60},
                    {"allowed": False, "role": None}, ValueError("The server refused (404)"),
                    account.SignedOut("ended")])

    def call(server, method, path, body=None, token=None, timeout=30):
        assert (server, method, path, token) == ("https://logs.test", "GET", "/api/v1/diagnostics/eligibility",
                                                 "a2app_" + "x" * 43)
        answer = next(answers)
        if isinstance(answer, Exception):
            raise answer
        return answer
    monkeypatch.setattr(account, "_call", call)
    assert RD.eligibility() == {"allowed": True, "role": "owner", "server": "https://logs.test", "max_bytes": 1,
                                "retention_days": 60, "reason": None}
    assert RD.eligibility()["allowed"] is True                               # cached
    assert "approves it" in RD.eligibility(refresh=True)["reason"]
    assert "needs server 0.2.185" in RD.eligibility(refresh=True)["reason"]
    assert RD.eligibility(refresh=True)["reason"] == "Sign in again on the Account page"


# ---------------------------------------------------------------------------------------- the meter runner and app
@pytest.fixture
def switches(monkeypatch):
    seen = []
    monkeypatch.setattr(MR, "capture_packets", lambda *args, **kwargs: seen.append(args[7]))
    return seen


def _start(runner):
    previous = runner.packet_capture_thread
    runner.start("a2tools", auto_port=True, scope="party")
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and (runner.packet_capture_thread in (None, previous)
                                           or runner.packet_capture_thread.ident is None):
        time.sleep(0.005)
    runner.packet_capture_thread.join(2)


def test_the_option_records_and_a_capture_with_a_moment_is_queued_at_its_end(home, switches, monkeypatch):
    sent = []
    monkeypatch.setattr(RD, "process_in_background", lambda: sent.append(True))
    _settings(roadmap_diagnostics=True, meter_record_packets=False)
    r = MR.Runner()
    try:
        _start(r)
        assert r.recorder is not None and switches[-1].recorder is r.recorder     # records without Record TCP payloads
        assert isinstance(r.roadmap, RD.RoadmapScanner)
        r.roadmap_rows.append({"kind": "roadmap", "label": "abyss-corridor", "note": "An Abyss Corridor run",
                               "at": "2026-12-21T10:00:00.000Z", "t_ms": 1})
    finally:
        r.stop()
    export = r.diagnostic_export
    assert export["roadmap"] == {"queued": True, "items": ["abyss-corridor"], "dropped": 0} and sent == [True]
    with zipfile.ZipFile(export["file"]) as z:
        meta = json.loads(z.read("diagnostics.json"))
    assert [row["label"] for row in meta["roadmap"]] == ["abyss-corridor"]
    # without a moment the ZIP goes, unless Record TCP payloads keeps it
    r2 = MR.Runner()
    try:
        _start(r2)
    finally:
        r2.stop()
    from pathlib import Path
    assert r2.diagnostic_export["roadmap"]["queued"] is False and not Path(r2.diagnostic_export["file"]).exists()


def test_the_option_off_changes_nothing(home, switches):
    _settings(roadmap_diagnostics=False, meter_record_packets=False)
    r = MR.Runner()
    try:
        _start(r)
        assert r.recorder is None and r.roadmap is None
    finally:
        r.stop()
    assert "roadmap" not in (r.diagnostic_export or {})


def test_the_setting_is_kept_on_this_computer():
    from aion2calc.app.server import ui_settings
    from aion2calc.app.settings_backup import LOCAL_ONLY
    assert "roadmap_diagnostics" in LOCAL_ONLY
    assert ui_settings().get("roadmap_diagnostics") is False


def test_the_option_stays_on_between_launches_until_it_is_turned_off(home):
    """Read back by a separate process, as the next launch would."""
    import os
    import subprocess
    import sys
    read = ("from aion2calc.app.meter_runner import Runner as R; "
            "print(R._roadmap_setting(), R._record_packets_setting())")

    def next_launch():
        return subprocess.run([sys.executable, "-c", read], env=dict(os.environ), capture_output=True, text=True,
                              timeout=60, check=True).stdout.strip()
    _settings(roadmap_diagnostics=True, meter_record_packets=False)
    assert next_launch() == "True True"
    _settings(roadmap_diagnostics=False, meter_record_packets=False)
    assert next_launch() == "False False"


def test_the_status_line_reads_the_same_in_the_native_page():
    from aion2calc.gui import live_meter as lm
    off = lm.roadmap_words({"enabled": False, "items": RD.ITEMS})
    assert off.startswith("Off. Turned on, it records raw TCP") and "an abyss corridor run" in off
    on = lm.roadmap_words({"enabled": True, "pending": 2, "eligibility": {"allowed": True, "server": "https://logs.test",
                                                                           "role": "owner"},
                           "recent": [{"at": 0, "items": ["arena"]}]})
    assert on.startswith("Uploading to https://logs.test as owner · 2 uploads waiting · last sent ")
    assert on.endswith("(arena).")
    assert lm.roadmap_words({"enabled": True, "eligibility": {"allowed": False, "reason": "Sign in first"}}) == \
        "Not uploading: Sign in first."
