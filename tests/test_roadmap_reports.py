"""Roadmap reports (0.2.560, app/roadmap_reports.py): the on-screen notes a capture asks for and the hands-on test
reports, sent with Roadmap diagnostics' private upload, and both pages' forms."""
import base64
import json
import os
import sys
import zipfile

import pytest

from aion2calc.app import meter_runner as MR
from aion2calc.app import roadmap_diagnostics as RD
from aion2calc.app import roadmap_reports as RR

PNG = b"\x89PNG\r\n\x1a\n" + b"\0" * 32
JPEG = b"\xff\xd8\xff\xe0" + b"\0" * 32


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path / "home"))
    RD._ELIGIBILITY.clear()
    return tmp_path


def _settings(**values):
    from aion2calc.app.server import ui_settings
    from aion2calc.paths import write_user_json
    write_user_json({**ui_settings(), **values}, "ui.json")


# ------------------------------------------------------------------------------------------------- the definitions
def test_the_forms_are_defined_once_with_ids_the_server_takes():
    forms = RR.definitions()
    assert set(forms["prompts"]) <= set(RD.ITEMS)                        # each note answers a moment the capture notes
    assert set(forms["tests"]) == {"rtss", "cube-radar", "overlay", "arcana-sets"}
    assert set(RR._FILE_STEMS) == set(RR.TESTS) and all(k == v for k, v in RR._FILE_STEMS.items())
    assert all("settings" not in t for t in forms["tests"].values())     # which settings go is the app's business
    import re
    item = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")                         # the server's id rule (server 0.2.185)
    assert all(item.fullmatch(k) for k in forms["tests"])
    for form in [*forms["prompts"].values(), *forms["tests"].values()]:
        for field in form["fields"]:
            assert field["type"] in ("choice", "text", "number") and field["label"]
            assert field["type"] != "choice" or field["options"]


def test_answers_are_checked_against_their_fields():
    fields = RR.TESTS["arcana-sets"]["fields"]
    assert RR.clean_values(fields, {"set": "Primal Vigor", "two_full": "1,234", "four_full": "1290.5",
                                    "notes": "  two\n lines ", "extra": "dropped"}) == {
        "set": "Primal Vigor", "two_full": 1234, "four_full": 1290.5, "notes": "two lines"}
    with pytest.raises(ValueError, match="Set: one of Primal Vigor, Punishing Overture"):
        RR.clean_values(fields, {"set": "Other", "two_full": 1, "four_full": 2})
    with pytest.raises(ValueError, match="PvE Attack with 2 cards, full HP: a number"):
        RR.clean_values(fields, {"set": "Primal Vigor", "two_full": "lots", "four_full": 2})
    with pytest.raises(ValueError, match="PvE Attack with 4 cards, full HP: required"):
        RR.clean_values(fields, {"set": "Primal Vigor", "two_full": 1})
    assert len(RR.clean_values(RR.TESTS["rtss"]["fields"], {"position": "Right", "size": "Right",
                                                            "colour_tags": "Right", "notes": "x" * 999})["notes"]) == 300


# --------------------------------------------------------------------------------------------- the on-screen notes
def test_a_note_is_due_after_its_moment_until_answered():
    rows = [{"label": "abyss-corridor", "t_ms": 1000}, {"label": "arena", "t_ms": 1500}]
    due = RR.due(rows, [])
    assert [d["item"] for d in due] == ["abyss-corridor"] and due[0]["ask"].startswith("An Abyss Corridor run")
    assert RR.due(rows, [{"label": "artifact-ui", "t_ms": 1200}]) == []
    rows.append({"label": "teleport", "t_ms": 2000})
    rows.append({"label": "abyss-corridor", "t_ms": 3000})                   # a second run asks again
    assert [d["item"] for d in RR.due(rows, [{"label": "artifact-ui", "t_ms": 1200}])] == ["abyss-corridor", "teleport"]
    label, note, values = RR.note_for("teleport", {"name": "Ishalgen Kibelisk", "region": "Verteron"})
    assert (label, values) == ("kibelisk", {"name": "Ishalgen Kibelisk", "region": "Verteron"})
    assert note == "Kibelisk name: Ishalgen Kibelisk; Region: Verteron"
    with pytest.raises(ValueError):
        RR.note_for("arena", {})


def _start(runner):
    import time
    previous = runner.packet_capture_thread
    runner.start("a2tools", auto_port=True, scope="party")
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and (runner.packet_capture_thread in (None, previous)
                                           or runner.packet_capture_thread.ident is None):
        time.sleep(0.005)
    runner.packet_capture_thread.join(2)


def test_a_note_rides_in_the_capture_as_a_mark_with_its_values(home, monkeypatch):
    monkeypatch.setattr(MR, "capture_packets", lambda *args, **kwargs: None)
    monkeypatch.setattr(RD, "process_in_background", lambda: None)
    _settings(roadmap_diagnostics=True, meter_record_packets=False)
    r = MR.Runner()
    with pytest.raises(ValueError, match="Start a capture"):
        r.note_value("abyss-corridor", {"when": "At entry"})
    try:
        _start(r)
        monkeypatch.setattr(r, "recording_active", lambda: True)
        r.roadmap_rows.append({"kind": "roadmap", "label": "abyss-corridor", "t_ms": 1})
        assert [d["item"] for d in r.roadmap_due()] == ["abyss-corridor"]
        marks = r.note_value("abyss-corridor", {"when": "At entry", "holders": "Elyos 2, Asmodians 1",
                                                "abyss_points": "12,500"})
        assert marks[-1]["label"] == "artifact-ui" and marks[-1]["source"] == "roadmap"
        assert marks[-1]["values"] == {"when": "At entry", "holders": "Elyos 2, Asmodians 1", "abyss_points": 12500}
        assert r.roadmap_due() == []
        with pytest.raises(ValueError, match="Seen: required"):
            r.note_value("abyss-corridor", {"holders": "x"})
    finally:
        r.stop()
    with zipfile.ZipFile(r.diagnostic_export["file"]) as z:
        meta = json.loads(z.read("diagnostics.json"))
    assert [m.get("values") for m in meta["marks"] if m.get("label") == "artifact-ui"] == [
        {"when": "At entry", "holders": "Elyos 2, Asmodians 1", "abyss_points": 12500}]


# ------------------------------------------------------------------------------------------------- the test reports
def test_a_note_alone_gets_its_capture_uploaded(home, monkeypatch):
    """0.2.568: no moment recognised, Record TCP payloads off: the note still sends the capture."""
    sent = []
    monkeypatch.setattr(MR, "capture_packets", lambda *args, **kwargs: None)
    monkeypatch.setattr(RD, "process_in_background", lambda: sent.append(True))
    _settings(roadmap_diagnostics=True, meter_record_packets=False)
    r = MR.Runner()
    try:
        _start(r)
        monkeypatch.setattr(r, "recording_active", lambda: True)
        r.note_value("abyss-corridor", {"when": "At exit", "usage_time": "4:32 left, 5 keys"})
        assert r.roadmap_rows == []
    finally:
        r.stop()
    export = r.diagnostic_export
    assert export["roadmap"] == {"queued": True, "items": ["abyss-corridor"], "dropped": 0} and sent == [True]
    with zipfile.ZipFile(export["file"]) as z:
        assert b"4:32 left, 5 keys" in z.read("marks.jsonl")


def test_a_report_is_a_zip_with_its_answers_its_settings_and_the_screenshot(home):
    settings = {"rtss_enabled": True, "rtss_style": "tags", "overlay_scale": 1.2, "meter_record_packets": True}
    path = RR.build_report("rtss", {"position": "Right", "size": "Needs adjusting", "colour_tags": "Right",
                                    "notes": "a little smaller"},
                           "data:image/png;base64," + base64.b64encode(PNG).decode(), "0.2.560", settings=settings)
    assert path.parent == home / "home" / "diagnostics" and path.name.startswith("aion2calc-report-rtss-")
    with zipfile.ZipFile(path) as z:
        assert sorted(z.namelist()) == ["report.json", "screenshot.png", "settings.json"]
        report = json.loads(z.read("report.json"))
        assert json.loads(z.read("settings.json")) == {"rtss_enabled": True, "rtss_style": "tags"}   # the test's own
        assert z.read("screenshot.png") == PNG
    assert report["test"] == "rtss" and report["app_version"] == "0.2.560" and report["screenshot"] == "screenshot.png"
    assert report["values"] == {"position": "Right", "size": "Needs adjusting", "colour_tags": "Right",
                                "notes": "a little smaller"}
    arcana = RR.build_report("arcana-sets", {"set": "Primal Vigor", "two_full": 3000, "four_full": 3090},
                             base64.b64encode(JPEG).decode(), settings=settings)
    with zipfile.ZipFile(arcana) as z:
        assert sorted(z.namelist()) == ["report.json", "screenshot.jpg"]      # no settings concern it
    with pytest.raises(ValueError, match="needs a screenshot"):
        RR.build_report("overlay", {}, settings=settings)
    with pytest.raises(ValueError, match="PNG or JPEG"):
        RR.build_report("overlay", {}, base64.b64encode(b"GIF89a....").decode(), settings=settings)
    with pytest.raises(ValueError, match="didn't read"):
        RR.build_report("overlay", {}, "not base64 at all!", settings=settings)
    with pytest.raises(ValueError, match="over 8 MB"):
        RR.build_report("overlay", {}, base64.b64encode(PNG + b"\0" * RR.SCREENSHOT_LIMIT).decode(), settings=settings)
    with pytest.raises(ValueError, match="test is"):
        RR.build_report("nothing", {}, settings=settings)


def test_a_reports_settings_leave_out_what_stays_on_this_computer(home):
    _settings(overlay_always_visible=False, overlay_bg_set=True, meter_record_packets=True, roadmap_diagnostics=True)
    path = RR.build_report("overlay", {"missing": "Shugo keys"}, base64.b64encode(PNG).decode())
    with zipfile.ZipFile(path) as z:
        sent = json.loads(z.read("settings.json"))
    assert sent and all(k.startswith("overlay_") for k in sent) and sent["overlay_always_visible"] is False
    assert "overlay_bg_set" not in sent                                    # kept on this computer (LOCAL_ONLY)


def test_a_report_is_uploaded_as_the_servers_report_kind(home, monkeypatch):
    monkeypatch.setattr(RD, "_account", lambda: ("https://logs.test", "a2app_" + "x" * 43))
    monkeypatch.setattr(RD, "eligibility", lambda refresh=False: {"allowed": True, "role": "tester"})
    path = RR.build_report("arcana-sets", {"set": "Punishing Overture", "two_full": 1, "four_full": 2}, settings={})
    assert RD.queue_report(path, ["arcana-sets"], "0.2.560") == {"queued": True, "items": ["arcana-sets"], "dropped": 0}
    calls = []

    def upload(server, token, p, items, version, kind="capture"):
        calls.append((p.name, items, version, kind))
        return {"id": "cap_0123456789abcdef", "size": p.stat().st_size}
    assert RD.process(upload)["uploaded"] == 1
    assert calls == [(path.name, ["arcana-sets"], "0.2.560", "report")]
    assert not path.exists() and RD.status(True)["recent"][0]["kind"] == "report"


def test_the_status_carries_the_forms_and_what_the_capture_asks_for(home, monkeypatch):
    from aion2calc.app import server
    monkeypatch.setattr(RD, "eligibility", lambda refresh=False: {"allowed": False, "reason": "Sign in first"})
    _settings(roadmap_diagnostics=True)
    out = server._roadmap_status()
    assert out["forms"] == RR.definitions() and out["due"] == [] and out["capturing"] is False
    _settings(roadmap_diagnostics=False)
    assert server._roadmap_status()["enabled"] is False


# ---------------------------------------------------------------------------------------------- the native page
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def test_the_native_page_asks_the_same_questions(home, tmp_path):
    pytest.importorskip("PySide6")
    sys.path.insert(0, os.path.dirname(__file__))
    from test_native_meter import FakeApp, _page, _refused
    from test_native_overlay_toolbar import settle
    from PySide6.QtWidgets import QApplication, QComboBox, QLineEdit
    QApplication.instance() or QApplication([])
    status = {"enabled": True, "items": RD.ITEMS, "pending": 0, "recent": [], "forms": RR.definitions(),
              "capturing": True, "eligibility": {"allowed": True, "server": "https://logs.test", "role": "owner"},
              "due": [{"item": "teleport", "title": "The Kibelisk you arrived at", "ask": "You teleported.",
                       "at_ms": 5}]}
    shot = tmp_path / "overlay.png"
    shot.write_bytes(PNG)
    app = FakeApp({("GET", "/api/roadmap-diagnostics", None): status,
                   ("POST", "/api/roadmap-diagnostics", "note"): [{**status, "due": []},
                                                                  _refused("/api/roadmap-diagnostics", 400,
                                                                           "ValueError: Kibelisk name: required")],
                   ("POST", "/api/roadmap-diagnostics", "report"): {**status, "pending": 1}})
    page = _page(tmp_path, app)
    page.read_roadmap()
    settle(lambda: page.note_item.count() == 2)
    assert not page.roadmap_box.isHidden() and page.roadmap_due.text() == "Asked: You teleported."
    assert page.note_item.currentData() == "teleport"                               # the asked note comes first
    name = page.note_form.inputs["name"]
    assert isinstance(name, QLineEdit) and isinstance(page.note_form.inputs["region"], QComboBox)
    assert name.placeholderText() == ""
    page.note_item.setCurrentIndex(page.note_item.findData("abyss-corridor"))
    page._note_item_chosen(False)
    corridor = page.note_form.inputs                                                # examples of what to type
    assert corridor["holders"].placeholderText() == "e.g. left Elyos, middle Asmodian, right Elyos"
    assert corridor["usage_time"].placeholderText() == "e.g. 4:32 left, 5 keys"
    assert corridor["abyss_points"].placeholderText() == "a number"
    page.note_item.setCurrentIndex(page.note_item.findData("teleport"))
    page._note_item_chosen(False)
    name = page.note_form.inputs["name"]
    name.setText("Ishalgen Kibelisk")
    region = page.note_form.inputs["region"]
    region.setCurrentIndex(region.findData("Verteron"))
    page.save_note()
    settle(lambda: page.note_words.text() == "Note saved with the capture")
    assert app.sent("POST", "/api/roadmap-diagnostics")[-1][2] == {
        "action": "note", "item": "teleport", "values": {"name": "Ishalgen Kibelisk", "region": "Verteron"}}
    assert page.note_form.inputs["name"].text() == "" and page.roadmap_due.text() == ""
    page.save_note()
    settle(lambda: page.note_words.text().startswith("Not saved:"))
    assert page.note_words.text() == "Not saved: Kibelisk name: required"
    # a test report with its screenshot
    page.report_test.setCurrentIndex(page.report_test.findData("overlay"))
    page._report_test_chosen()
    assert not page.shot_row.isHidden() and page.shot_words.text() == "This report needs a screenshot."
    page.choose_screenshot = lambda: str(shot)
    page.pick_screenshot()
    page.report_form.inputs["missing"].setText("Shugo keys")
    page.send_report()
    settle(lambda: page.report_words.text() == "Report queued for upload")
    sent = app.sent("POST", "/api/roadmap-diagnostics")[-1][2]
    assert sent["action"] == "report" and sent["test"] == "overlay" and sent["values"] == {"missing": "Shugo keys"}
    assert base64.b64decode(sent["screenshot"]) == PNG
    assert "1 upload waiting" in page.roadmap_words.text()
