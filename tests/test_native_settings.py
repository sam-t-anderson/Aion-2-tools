"""The native Settings page (0.2.414; as the web page draws it since 0.2.475, a part at a time).

The page's tabs and rows are pages/settings.js's (``aion2calc/gui/settings_words``, and since 0.2.480 the overlay's
look in ``aion2calc/gui/settings_looks``): each row's words, its controls saving their settings through the app's
``/api/ui`` as the web page's do, and its actions asking the app what the web page asks it. The rows not drawn yet
(``aion2calc/gui/settings_schema``) open the web page. Off screen, over a made-up app.
"""
import io
import json
import os
import sys
import threading
import time
import urllib.error

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6.QtCore import QCoreApplication, QEvent, QSettings  # noqa: E402
from PySide6.QtWidgets import QApplication, QLabel, QPushButton  # noqa: E402

from aion2calc.app import server  # noqa: E402
from aion2calc.gui import chime  # noqa: E402
from aion2calc.gui import image_health  # noqa: E402
from aion2calc.gui import settings_looks as looks  # noqa: E402
from aion2calc.gui import settings_words as sw  # noqa: E402
from aion2calc.gui import theme  # noqa: E402
from aion2calc.gui.result_windows import GridTable  # noqa: E402
from aion2calc.gui.settings_page import PatchNotes, SettingsPage  # noqa: E402
from aion2calc.gui.settings_schema import GROUPS, ROWS  # noqa: E402
from aion2calc.gui.window import MainWindow, scale_text  # noqa: E402
from test_native_overlay_toolbar import settle  # noqa: E402

#: The controls drawn as the web page draws them (App & data since 0.2.475, Meter and Server since 0.2.476) and the
#: settings they save, as the web page's handlers save them.
SYSTEM_KEYS = ("interface_native", "app_window", "app_text_scale", "performance_mode", "app_default_page",
               "character_auto_open", "character_auto_refresh", "tray_on_close", "auto_update", "update_on_close")
RECORD_KEYS = tuple(key for key, *_rest in sw.RECORD_CHECKS) + tuple(sw.RECORD_NUMBERS) + ("meter_log_cache_mb",)
SERVER_KEYS = ("community_heartbeat", "community_contribute_character")
PET_KEYS = ("pettracker_enabled", "pettracker_overlay", "pettracker_overlay_style", "pettracker_path")


def _described(items):
    """The settings a row described in settings_words saves (0.2.478)."""
    keys = []
    for item in items:
        if item[0] == "check":
            keys.append(item[1])
        elif item[0] == "row":
            keys += [control[1] for control in item[1]]
        elif item[0] == "check-number":
            keys += [item[1][1], item[2][1]]
    return tuple(keys)


OVERLAY_KEYS = _described(sw.LIVE_OVERLAY) + _described(sw.RTSS) + _described(sw.LAYOUT)
RADAR_KEYS = ("radar_enabled", "radar_sensitivity", "hotkeys")
LOOK_KEYS = (("overlay_text_colors", "overlay_font_family", "overlay_font_scale", "overlay_font_weight")
             + tuple(item[1] for item in looks.FONT_LINE + looks.EFFECTS)
             + ("overlay_text_fonts",) + tuple(key for key, *_rest in looks.BG_NUMBERS)
             + ("overlay_text_autocontrast", "overlay_presets"))
DRAWN_KEYS = SYSTEM_KEYS + RECORD_KEYS + SERVER_KEYS + PET_KEYS + OVERLAY_KEYS + RADAR_KEYS + LOOK_KEYS + ("combat_colors",)
DRAWN_GROUPS = ("system", "meter", "server", "pettracker", "overlay")
#: The rows drawn in the tabs still partly on the web page (0.2.481).
DRAWN_ROWS = (("appearance", "Combat class colors"), ("backup", "Settings backup"), ("appearance", "Theme"),
              ("appearance", "Accent colour"), ("backup", "Customization profiles"))
T0 = 1700000000
STATUS = {"home": "/data/aion2calc", "version": "0.2.475", "db": {"items": 12345, "last_sync": {"at": T0}},
          "update": None, "update_state": {"checked_at": T0}, "update_download": {}}
NEWER = {**STATUS, "update": {"version": "0.2.476", "url": "https://example.invalid/release"},
         "update_download": {"state": "ready"}}
NOTES = {"version": "0.2.475", "all": "https://example.invalid/releases", "show": True, "notes": [
    {"version": "0.2.475", "title": "Settings in the native interface", "html": "<p>App &amp; data is native.</p>"},
    {"version": "0.2.474", "title": "An upload's log", "html": "<ul><li>Review</li></ul>"}]}
MAINTENANCE = {"note": "Managed files only.", "external_web_cache": True, "truncated": False, "groups": [
    {"category": "Web cache", "files": 12, "bytes": 3 * 1048576, "oldest_days": 9, "eligible_files": 4,
     "eligible_bytes": 1048576},
    {"category": "Updates", "files": 3, "bytes": 157286400, "oldest_days": 40, "eligible_files": 1,
     "eligible_bytes": 52428800}]}


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def _windows_closed():
    """Each test's windows are closed and deleted while Qt's application exists, as in test_native_interface.py:
    a window left for Python to collect at exit crashed the process on its way out."""
    yield
    app = QApplication.instance()
    if app is None:
        return
    for widget in app.topLevelWidgets():
        widget.close()
        widget.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    QCoreApplication.processEvents()


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path / "home"))
    return tmp_path


def _refused(path, status, message):
    return urllib.error.HTTPError("http://127.0.0.1:9" + path, status, "refused", {},
                                  io.BytesIO(json.dumps({"error": message}).encode()))


class FakeApp:
    """The app's local API as the page asks it: ``answers`` maps ``(method, path, action)`` to what the app says (a
    dict; an exception it raises; or a list of either, given in turn). Unknown requests are not found. Like the app, it
    refuses the actions it takes only for its own interface (``server.ORIGIN_ONLY``) when they do not name its address."""

    def __init__(self, answers=None):
        self.answers = {key: list(value) if isinstance(value, list) else value for key, value in (answers or {}).items()}
        self.calls = []
        self.posted = []

    def _answer(self, method, path, body):
        key = (method, path, (body or {}).get("action") if method == "POST" else None)
        self.calls.append((method, path, body))
        if key not in self.answers:
            raise _refused(path, 404, "not found")
        found = self.answers[key]
        if isinstance(found, list):
            found = found.pop(0) if len(found) > 1 else found[0]
        if isinstance(found, BaseException):
            raise found
        return json.loads(json.dumps(found))

    def get(self, path, timeout=None):
        return self._answer("GET", path, None)

    def get_bytes(self, path, timeout=None):
        raise _refused(path, 404, "not found")

    def post(self, path, payload, timeout=None, origin=False):
        self.posted.append((path, origin))
        if path in server.ORIGIN_ONLY and not origin:
            raise _refused(path, 403, "PermissionError: This action requires the local application origin.")
        return self._answer("POST", path, payload)

    def sent(self, method=None, path=None):
        return [(m, p, b) for m, p, b in self.calls if (method is None or m == method) and (path is None or p == path)]


def _store(tmp_path):
    return QSettings(str(tmp_path / "interface.ini"), QSettings.IniFormat)


def _answers(more=None):
    answers = {("GET", "/api/status", None): STATUS, ("GET", "/api/logserver", None): {"url": "https://logs.example"},
               ("GET", "/api/ui", None): server.ui_settings(), ("POST", "/api/ui", None): {"ok": True}}
    answers.update(more or {})
    return answers


def _page(tmp_path, app=None, **kwargs):
    kwargs.setdefault("store", _store(tmp_path))
    page = SettingsPage(app, kwargs.pop("open_web", lambda page: None), **kwargs)
    page.resize(1200, 900)
    page.show()
    if page.job is not None:
        page.job.interval_ms = 10
    QCoreApplication.processEvents()
    return page


def _shown(widget, kind=QLabel):
    QCoreApplication.processEvents()
    QCoreApplication.sendPostedEvents()
    return [w for w in widget.findChildren(kind) if w.isVisibleTo(widget)]


def _texts(widget):
    return [label.text() for label in _shown(widget)]


def _button(widget, words, index=0):
    return [b for b in _shown(widget, QPushButton) if b.text() == words][index]


def _row(page, title):
    return next(row for row in page.rows if row.title == title)


# ------------------------------------------------------------------ the rows drawn, and those still on the web page
def test_the_drawn_rows_save_the_apps_settings_and_the_others_open_the_web_page(home):
    defaults = server.ui_settings()
    assert ROWS == ()                 # every row drawn natively since 0.2.485
    assert {row.group for row in ROWS} <= {key for key, _title in GROUPS} - set(DRAWN_GROUPS)
    assert [key for key, _title in GROUPS] == [key for key, _title in sw.TABS]
    for key in DRAWN_KEYS:     # the drawn rows' saves; the text's and the classes' colours are their own until chosen
        assert key in defaults or key in ("overlay_text_colors", "combat_colors"), key
    assert len(DRAWN_KEYS) == len(set(DRAWN_KEYS))                                     # one control each
    for key, (_words, _unit, low, high, shown) in {**sw.RECORD_NUMBERS, "meter_log_cache_mb": sw.LOG_CACHE}.items():
        assert low <= defaults[key] <= high and low <= shown <= high, key
    for key, _words, low, high, shown, _rule in looks.BG_NUMBERS:
        assert low <= defaults[key] <= high and low <= shown <= high, key
    drawn = {r for r in sw.ROW_ORDER if r[0] in DRAWN_GROUPS or r in DRAWN_ROWS}
    assert len(OVERLAY_KEYS) == len(set(OVERLAY_KEYS)) == 62                 # 24 + 5 + 33, one each
    on_the_web = {(row.group, row.title) for row in ROWS}
    assert on_the_web | drawn == set(sw.ROW_ORDER) and not on_the_web & drawn and len(sw.ROW_ORDER) == 39


def test_the_page_shows_the_settings_without_saving_them_back(qapp, home):
    page = _page(home)
    ui = {**server.ui_settings(), "overlay_show_weekly_runs": False, "overlay_width": 420, "overlay_bg_mode": "top",
          "app_text_scale": 120, "interface_native": False, "tray_on_close": 1, "app_default_page": "account"}
    page.apply(ui)
    assert page.saved == []
    assert page.controls["overlay_show_weekly_runs"].box.isChecked() is False
    assert page.controls["overlay_show_odyle"].box.isChecked() is True
    assert page.controls["overlay_width"].value() == 420
    assert page.controls["overlay_bg_mode"].currentData() == "top"
    assert page.controls["app_text_scale"].currentData() == 120
    assert not page.controls["interface_native"].box.isChecked() and page.controls["tray_on_close"].box.isChecked()
    assert page.controls["app_window"].box.isChecked() and not page.controls["performance_mode"].box.isChecked()
    assert page.controls["app_default_page"].currentData() == "meter"                 # none of them: the first


def test_each_control_saves_its_setting(qapp, home):
    page = _page(home)
    page.apply(server.ui_settings())
    page.controls["overlay_show_weekly_runs"].box.setChecked(False)
    page.controls["overlay_show_weekly_runs"].label.mousePressEvent(None)            # the label toggles it too
    choice = page.controls["overlay_bg_mode"]
    choice.setCurrentIndex(choice.findData("none"))
    page.controls["app_text_scale"].setCurrentIndex(page.controls["app_text_scale"].findData(90))
    assert page.saved == [("overlay_show_weekly_runs", False), ("overlay_show_weekly_runs", True),
                          ("overlay_bg_mode", "none"), ("app_text_scale", 90)]
    page.controls["overlay_font_scale"].setValue(120)                    # a number: saved once typed and left, or stepped
    assert page.saved[4:] == [("overlay_font_scale", 120)] and page.look_messages["font"].text() == "Saved"


def test_the_tabs_and_the_rows_on_the_web(qapp, home):
    opened = []
    store = _store(home)
    page = _page(home, open_web=opened.append, store=store)
    assert [b.text() for b in _shown(page, QPushButton)][:7] == [words.replace("&", "&&") for _key, words in sw.TABS]
    assert page.tab == "appearance" and [r.title for r in page.rows if r.isVisibleTo(page)] == [
        "Theme", "Accent colour", "Combat class colors"]
    page.tab_buttons["overlay"].click()
    shown = [r for r in page.rows if r.isVisibleTo(page)]
    assert {r.group for r in shown} == {"overlay"} and shown[0].title == "Live meter overlay"
    assert page.tab_buttons["overlay"].property("on") is True and page.tab_buttons["system"].property("on") is False
    assert store.value(sw.TAB_KEY) == "overlay"
    again = _page(home, store=store)                                                   # the tab chosen last, kept
    assert again.tab == "overlay"
    store.setValue(sw.TAB_KEY, "nowhere")
    assert _page(home, store=store).tab == "appearance"
    assert not [b for b in page.findChildren(QPushButton) if b.text() == "Open the web Settings page"]
    assert opened == []
    page.show_tab("system")
    assert page.language.isVisibleTo(page) and page.language.currentData() == "en"
    assert [page.language.itemText(i) for i in range(page.language.count())] == [
        "English", "Deutsch", "Français", "Español", "Português (Brasil)", "日本語"]


def test_a_narrow_page_puts_each_rows_name_above_it(qapp, home):
    page = _page(home)
    page.show_tab("system")
    row = _row(page, "Native interface")
    assert row.line.direction() == row.line.Direction.LeftToRight and row.name.width() == 200
    page.resize(800, 900)
    QCoreApplication.processEvents()
    assert row.line.direction() == row.line.Direction.TopToBottom


# ------------------------------------------------------------------ App & data (0.2.475)
def test_app_and_data_as_the_web_page_draws_it(qapp, home):
    app = FakeApp(_answers())
    page = _page(home, app)
    page.show_tab("system")
    settle(lambda: page.home.text() == "/data/aion2calc" and page.ui)
    assert [r.title for r in page.rows if r.isVisibleTo(page)] == [title for group, title in sw.ROW_ORDER
                                                                   if group == "system"]
    assert {(m, p) for m, p, _b in app.calls} == {("GET", "/api/status"), ("GET", "/api/logserver"), ("GET", "/api/ui"),
                                                   ("GET", "/api/pettracker"),           # Pet Tracker's (0.2.477)
                                                   ("GET", "/api/rtss"),                 # RTSS's (0.2.478)
                                                   ("GET", "/api/radar")}                # the radar's (0.2.479)
    texts = _texts(page)
    for words in (sw.NATIVE, sw.NATIVE_NOTE, sw.APP_WINDOW, sw.APP_WINDOW_NOTE, sw.TEXT_LABEL, sw.TEXT_NOTE,
                  sw.TEXT_NATIVE, sw.PERFORMANCE_NOTE, sw.LANGUAGE_NOTE, sw.LAUNCH_LABEL, sw.LAUNCH_NOTE,
                  sw.CHARACTER_NOTE, sw.TRAY, "/data/aion2calc", sw.MAINTENANCE_NOTE, sw.AUTO_UPDATE,
                  sw.UPDATE_ON_CLOSE, sw.UPDATES_NOTE, "Aion 2 Calc 0.2.475", sw.PATCH_NOTE, sw.AUTHOR):
        assert words in texts, words
    assert f"12,345 items · last update {sw.when(T0 * 1000)}" in texts
    assert f"· up to date (checked {sw.when(T0 * 1000)[11:]})" in texts
    assert any(t.startswith(sw.PERFORMANCE) and sw.OFF_BY_DEFAULT in t for t in texts)
    assert any(t.startswith(sw.CHARACTER_REFRESH) and sw.CHARACTER_REFRESH_DEFAULT in t for t in texts)
    assert not any("discord.gg" in t or "Join the" in t for t in texts)          # no Discord server to join
    assert any(sw.PATCH_NOTES_URL in t and sw.ALL_NOTES in t for t in texts)
    assert sw.NATIVE_NOTE.startswith("On by default since 0.2.426. Every page is native: the meter overlay")
    assert "Raid Planner, Build Planner" in sw.NATIVE_NOTE and "web interface" not in sw.NATIVE_NOTE
    pages = page.controls["app_default_page"]
    assert [pages.itemText(i) for i in range(pages.count())][:3] == ["Live Meter", "Combat Logs", "Raid Planner"]
    assert pages.count() == 16 and pages.findData("account") < 0
    sizes = page.controls["app_text_scale"]
    assert [sizes.itemText(i) for i in range(sizes.count())] == [f"{p}%" for p in (70, 80, 90, 100, 110, 120, 130, 140, 150)]
    # each control saves its setting, then says so; the tray's applies on the next launch
    page.controls["interface_native"].box.setChecked(False)
    settle(lambda: app.sent("POST", "/api/ui"))
    assert app.sent("POST", "/api/ui")[-1][2] == {"interface_native": False}
    settle(lambda: page.toast.isVisible() and page.toast.text() == "Saved")
    page.controls["tray_on_close"].box.setChecked(True)
    settle(lambda: page.toast.text() == sw.SAVED_NEXT_LAUNCH)
    page.controls["app_default_page"].setCurrentIndex(pages.findData("gear"))
    page.controls["app_text_scale"].setCurrentIndex(sizes.findData(130))
    page.controls["character_auto_refresh"].label.mousePressEvent(None)
    settle(lambda: len(app.sent("POST", "/api/ui")) == 5)
    assert [b for _m, _p, b in app.sent("POST", "/api/ui")][2:] == [
        {"app_default_page": "gear"}, {"app_text_scale": 130}, {"character_auto_refresh": True}]
    # a save the app refuses says why (the web page says nothing)
    app.answers[("POST", "/api/ui", None)] = _refused("/api/ui", 400, "ValueError: not a setting")
    page.controls["auto_update"].box.setChecked(False)
    settle(lambda: page.toast.text() == "Could not save it: ValueError: not a setting")
    # shown again: read again, as the web page reads it each time it opens
    page.hide()
    page.show()
    settle(lambda: len(app.sent("GET", "/api/status")) == 2)


def test_your_data_and_the_game_database(qapp, home, tmp_path):
    image_health.retry()
    saved = []
    app = FakeApp(_answers({("POST", "/api/open", None): [{"ok": True}, _refused("/api/open", 400, "No file manager")],
                              ("POST", "/api/sync", None): {"ok": True},
                              ("POST", "/api/assets/reindex", None): {"job": "j1"},
                              ("GET", "/api/jobs/j1", None): [{"status": "running", "log": ["Profiles 1 of 2"]},
                                                              {"status": "done", "result": {"profiles": 2, "references": 1500,
                                                                                            "skipped": 3}}],
                              ("GET", "/api/assets", None): {"items": {"total": 10}}}))
    target = tmp_path / "coverage.json"
    page = _page(home, app, save_file=lambda name: (saved.append(name), str(target))[1])
    page.show_tab("system")
    settle(lambda: page.home.text())
    # each folder opened by the app; a refusal said
    _button(page, "Open folder").click()
    _button(page, "Combat logs").click()
    settle(lambda: len(app.sent("POST", "/api/open")) == 2)
    assert [b for _m, _p, b in app.sent("POST", "/api/open")] == [{"what": "data"}, {"what": "logs"}]
    settle(lambda: page.toast.text() == "No file manager")
    assert _button(page, "Advice && results")                        # a button writes "&" as "&&"
    # the game database checked
    _button(page, sw.CHECK_NOW).click()
    settle(lambda: page.toast.text() == sw.SYNCING)
    assert app.sent("POST", "/api/sync")[0][2] == {}
    # the cached icons re-indexed as a job: its progress, then what it did
    page.reindex()
    assert not page.reindex_button.isEnabled() and page.asset_message.text() in (sw.REINDEXING, "Profiles 1 of 2")
    settle(lambda: page.asset_message.text().startswith("Re-indexed"))
    assert page.asset_message.text() == ("Re-indexed 2 profiles · 1,500 references examined · 3 skipped. Reopen the "
                                         "affected view to reload icons.")
    assert page.reindex_button.isEnabled() and page.toast.text() == sw.REINDEXED_TOAST
    # the image coverage: the app's report with this window's picture failures, saved where asked
    image_health.failed("https://metabot.gg/web/aion2/skills/11010000.webp")
    image_health.failed("https://metabot.gg/web/aion2/skills/11010000.webp")
    image_health.failed("http://127.0.0.1:9/static/x.png")                            # not a public host: not kept
    page.export_images()
    settle(lambda: page.asset_message.text().startswith("Image coverage saved"))
    assert saved == [sw.IMAGES_FILE] and page.asset_message.text() == f"Image coverage saved: {target}"
    report = json.loads(target.read_text())
    assert report["items"] == {"total": 10} and report["browser_images"]["version"] == 2
    [failure] = report["browser_images"]["failures"]
    assert failure["host"] == "metabot.gg" and failure["count"] == 2 and failure["skill_id"] == "11010000"
    assert failure["references"] == [{"namespace": "metabot", "kind": "skill", "id": "11010000"}]
    # Retry images: the failures forgotten, each reader told
    told = []

    class Reader:
        def retry_pictures(self):
            told.append(True)
    reader = Reader()
    image_health.watch(reader)
    _button(page, sw.RETRY_IMAGES).click()
    assert page.asset_message.text() == sw.RETRIED and told == [True] and image_health.report()["failures"] == []


def test_storage_maintenance(qapp, home):
    app = FakeApp(_answers({("GET", "/api/maintenance", None): MAINTENANCE,
                              ("POST", "/api/maintenance", "caches"): {"deleted": 4, "skipped": 1},
                              ("POST", "/api/maintenance", "updates"): _refused("/api/maintenance", 400, "Busy")}))
    page = _page(home, app)
    page.show_tab("system")
    _button(page, sw.INSPECT).click()
    settle(lambda: page.findChildren(GridTable))
    texts = _texts(page)
    assert "Managed files only." in texts and sw.EXTERNAL_CACHE in texts and sw.SCAN_LIMIT not in texts
    assert [t for t in texts if t in ("WEB CACHE", "Web cache", "12", "3.00", "9", "4 files / 1.00 MiB")] == [
        "Web cache", "12", "3.00", "9", "4 files / 1.00 MiB"]
    assert "1 files / 50.00 MiB" in texts and "150.00" in texts
    assert [w.upper() for w in sw.MAINTENANCE_COLUMNS] == [t for t in texts if t in [w.upper() for w in sw.MAINTENANCE_COLUMNS]]
    _button(page, sw.CLEAN_CACHE).click()
    assert page.storage_message.text() == sw.CLEANING and not page.clean_buttons["caches"].isEnabled()
    settle(lambda: page.storage_message.text().startswith("Removed"))
    assert page.storage_message.text() == "Removed 4 files; 1 changed, active, locked or uninspectable files preserved."
    assert page.clean_buttons["caches"].isEnabled()
    settle(lambda: len(app.sent("GET", "/api/maintenance")) == 2)                     # inspected again
    _button(page, sw.CLEAN_UPDATES).click()
    settle(lambda: page.storage_message.text() == "Busy")
    assert page.clean_buttons["updates"].isEnabled()
    assert all(origin for path, origin in app.posted if path == "/api/maintenance")


def test_storage_maintenance_cleans_through_the_app_itself(qapp, home):
    """The app removes files only for its own interface: a clean must name the app's address (``Origin``) as the web
    page's browser does. Until 0.2.511 the native page named none, and the app refused every clean with
    "PermissionError: This action requires the local application origin."."""
    from aion2calc.gui.api import AppApi
    cache = home / "home" / "cache"
    cache.mkdir(parents=True)
    stale = cache / ("ab" * 20 + ".html")                                 # a cached web response, ten days old
    stale.write_text("<p>old</p>", encoding="utf-8")
    os.utime(stale, (time.time() - 10 * 86400,) * 2)
    srv = server.make_server("127.0.0.1", 0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        page = _page(home, AppApi(f"http://127.0.0.1:{srv.server_address[1]}/", timeout=60))
        page.show_tab("system")
        _button(page, sw.CLEAN_CACHE).click()
        settle(lambda: page.storage_message.text() != sw.CLEANING, timeout=60)
        assert page.storage_message.text() == "Removed 1 files; 0 changed, active, locked or uninspectable files preserved."
        assert not stale.exists()
    finally:
        srv.shutdown()
        srv.server_close()


def test_the_version_its_check_and_its_update(qapp, home):
    app = FakeApp(_answers({("POST", "/api/update/check", None): [{"update_state": {"error": "no network"}},
                                                                  {"update": {"version": "0.2.476"}}],
                              ("POST", "/api/update", None): [{"status": "download-failed"}, {"status": "odd-state"},
                                                             {"status": "launching"}]}))
    page = _page(home, app)
    page.show_tab("system")
    settle(lambda: page.check_button is not None and page.status)
    # up to date: checked again on request, a failed check said as such
    page.check_button.click()
    assert page.update_state.text() == sw.CHECKING and not page.check_button.isEnabled()
    settle(lambda: "could not check" in page.update_state.text())
    assert page.update_state.text() == "· could not check for updates (no network); trying again shortly"
    # a release is out: the page read again, with Update now and the release's notes
    app.answers[("GET", "/api/status", None)] = NEWER
    page.check_button.click()
    settle(lambda: page.update_button is not None)
    texts = _texts(page)
    assert "· version 0.2.476 downloaded" in texts and any("https://example.invalid/release" in t for t in texts)
    page.update_button.click()
    assert page.update_message.text() == sw.OPENING_INSTALLER and not page.update_button.isEnabled()
    settle(lambda: page.update_message.text() == "download failed")
    assert page.update_button.isEnabled()
    page.update_button.click()
    settle(lambda: page.update_message.text() == "odd-state")
    page.update_button.click()                                                          # the installer opens: the page goes
    settle(lambda: sw.CLOSING in [label.text() for label in page.findChildren(QLabel)])


def test_the_patch_notes_and_quitting(qapp, home):
    links, quits, asked = [], [], []
    answers = [False, True]
    app = FakeApp(_answers({("GET", "/api/patch-notes?force=1", None): [NOTES, {**NOTES, "notes": []}],
                              ("POST", "/api/quit", None): {"ok": True}}))
    page = _page(home, app, open_link=links.append, quit_app=lambda: quits.append(True),
                 confirm=lambda words: (asked.append(words), answers.pop(0))[1])
    page.show_tab("system")
    _button(page, sw.WHATS_NEW).click()
    settle(lambda: page.notes_dialog is not None and page.notes_dialog.isVisible())
    dialog = page.notes_dialog
    assert isinstance(dialog, PatchNotes) and dialog.windowTitle() == "What's new in Aion 2 Calc 0.2.475"
    html = dialog.body.toHtml()
    assert "Settings in the native interface" in html and "App &amp; data is native." in html and "Review" in html
    assert html.index("0.2.475") < html.index("0.2.474")                              # newest first
    dialog.close_button.click()
    assert not dialog.isVisible() and not app.sent("POST", "/api/patch-notes")       # Settings' notes: nothing to record
    _button(page, sw.WHATS_NEW).click()
    settle(lambda: page.notes_message.text() == sw.NO_NOTES)
    # the app stopped once asked, then this window closed
    _button(page, sw.QUIT).click()
    assert asked == [sw.ASK_QUIT] and not app.sent("POST", "/api/quit") and quits == []
    _button(page, sw.QUIT).click()
    settle(lambda: quits)
    assert app.sent("POST", "/api/quit")[0][2] == {}


# ------------------------------------------------------------------ Meter and Server (0.2.476)
def test_combat_records_as_the_web_page_draws_it(qapp, home):
    app = FakeApp(_answers({("GET", "/api/ui", None): {**server.ui_settings(), "meter_reset_after_battle": True,
                                                        "meter_auto_upload": False, "meter_reset_delay": "7",
                                                        "meter_max_records": None, "meter_log_cache_mb": 0}}))
    page = _page(home, app)
    page.show_tab("meter")
    settle(lambda: page.ui)
    assert [r.title for r in page.rows if r.isVisibleTo(page)] == ["Combat records"]
    row = _row(page, "Combat records")
    texts = _texts(row)
    for _key, words, _muted, _on, _saved in sw.RECORD_CHECKS:
        assert any(t.startswith(words.replace("&", "&amp;")) or t == words for t in texts), words
    for note in (sw.LOG_CACHE_NOTE, sw.PRUNE_NOTE, sw.PER_FIGHT_NOTE, sw.BOSS_KILLS_NOTE, sw.ENEMY_HP_NOTE,
                 sw.GATHERING_NOTE, sw.DIAGNOSTICS_NOTE, sw.RECORDS_NOTE):
        assert note in texts, note
    for words in ("Reset delay", "Keep up to", "past combats", "Keep the logs folder under", "MB",
                  "Training-dummy parse window"):
        assert words in texts, words
    # shown by the web page's rules: on unless false, on only when true; a number the app has none of, its default
    checked = {key: page.controls[key].box.isChecked() for key, *_rest in sw.RECORD_CHECKS}
    assert checked["meter_reset_after_battle"] and not checked["meter_auto_upload"] and checked["meter_upload_per_fight"]
    assert not checked["meter_show_server_name"]
    assert page.controls["meter_reset_delay"].value() == 7 and page.controls["meter_max_records"].value() == 20
    assert page.controls["meter_log_cache_mb"].value() == 0 and page.controls["meter_dummy_record_seconds"].value() == 60
    assert page.controls["meter_log_cache_mb"].singleStep() == 128
    # each checkbox saves its setting and says what the web page says
    page.controls["meter_save_records"].box.setChecked(False)
    settle(lambda: page.toast.text() == "Saved · applies to the next capture")
    page.controls["meter_autostart"].box.setChecked(False)
    settle(lambda: page.toast.text() == sw.SAVED_NEXT_LAUNCH)
    page.controls["share_gathering"].label.mousePressEvent(None)
    settle(lambda: page.toast.text() == "Saved" and len(app.sent("POST", "/api/ui")) == 3)
    assert [b for _m, _p, b in app.sent("POST", "/api/ui")] == [{"meter_save_records": False}, {"meter_autostart": False},
                                                                {"share_gathering": False}]
    # a number saved once typed and left, or stepped; said beside them
    delay = page.controls["meter_reset_delay"]
    assert not delay.keyboardTracking() and (delay.minimum(), delay.maximum()) == (1, 120)
    delay.setValue(12)
    settle(lambda: page.records_message.text() == "Saved")
    assert app.sent("POST", "/api/ui")[-1][2] == {"meter_reset_delay": 12}
    page.controls["meter_dummy_record_seconds"].setValue(90)
    settle(lambda: app.sent("POST", "/api/ui")[-1][2] == {"meter_dummy_record_seconds": 90})
    app.answers[("POST", "/api/ui", None)] = _refused("/api/ui", 400, "ValueError: busy")
    page.controls["meter_max_records"].setValue(30)
    settle(lambda: page.records_message.text() == "ValueError: busy")
    app.answers[("POST", "/api/ui", None)] = {"ok": True}
    # the logs folder's cap: saved, then said for a moment; 0 turns auto-delete off
    cache = page.controls["meter_log_cache_mb"]
    cache.setValue(2048)
    settle(lambda: page.log_cache_message.text() == "Saved · logs kept under 2048 MB")
    assert app.sent("POST", "/api/ui")[-1][2] == {"meter_log_cache_mb": 2048} and page._log_cache_clear.isActive()
    page._log_cache_clear.timeout.emit()
    assert page.log_cache_message.text() == ""
    cache.setValue(0)
    settle(lambda: page.log_cache_message.text() == "Saved · auto-delete off")
    # shown again: the values set from the app without saving them back
    sent = len(app.sent("POST", "/api/ui"))
    page.apply(server.ui_settings())
    assert len(app.sent("POST", "/api/ui")) == sent


def test_the_log_server_and_community_stats(qapp, home):
    default = {"url": "https://logs.example", "is_default": True, "has_key": False, "visibility": "unlisted"}
    app = FakeApp(_answers({("GET", "/api/logserver", None): default,
                            ("POST", "/api/logserver", None): [{"url": "https://mine.example"}, {"url": "https://mine.example"},
                                                              _refused("/api/logserver", 400, "Enter an https address")],
                            ("GET", "/api/logserver/check", None): [
                                {"ok": True, "name": "A&B logs", "software": {"server": "1.4", "analyzer": "2.0"}},
                                {"ok": False, "detail": "timed out"},
                                {"ok": True, "software": {}},
                                {"ok": False},
                                _refused("/api/logserver/check", 500, "Probe failed")]}))
    page = _page(home, app)
    page.show_tab("server")
    settle(lambda: page.server)
    assert [r.title for r in page.rows if r.isVisibleTo(page)] == ["Log server", "Community stats"]
    # the community default in use: its address as the hint, the field empty, and the line saying so
    assert page.server_url.text() == "" and page.server_url.placeholderText() == "https://logs.example (default)"
    assert page.server_key.placeholderText() == "upload key (optional)" and page.server_key.echoMode() == page.server_key.EchoMode.Password
    assert page.server_visibility.currentData() == "unlisted" and page.server_default.isVisibleTo(page)
    assert [page.server_visibility.itemText(i) for i in range(4)] == ["public", "unlisted", "legion only", "private"]
    assert page.server_visibility.toolTip() == sw.VISIBILITY_TIP
    # saved, then probed from this computer: reachable with its name and versions, else why not
    page.server_url.setText("https://mine.example")
    page.server_key.setText("s3cret")
    page.server_visibility.setCurrentIndex(page.server_visibility.findData("private"))
    page.server_save.click()
    settle(lambda: page.server_message.text().startswith("saved · server reachable"))
    assert app.sent("POST", "/api/logserver")[0][2] == {"url": "https://mine.example", "key": "s3cret", "visibility": "private"}
    assert page.server_message.text() == "saved · server reachable — A&B logs · server 1.4 · analyzer 2.0"
    page.server_key.setText("")
    page.server_save.click()
    settle(lambda: page.server_message.text() == "saved · can't reach the server (timed out)")
    assert app.sent("POST", "/api/logserver")[1][2]["key"] is None                     # no key typed: none sent
    page.server_save.click()                                                           # refused: said, nothing checked
    settle(lambda: page.toast.text() == "Could not save it: Enter an https address")
    # the saved server checked
    page.server_check_button.click()
    assert page.server_message.text() == sw.CHECKING_SERVER and not page.server_check_button.isEnabled()
    settle(lambda: page.server_message.text() == "Server reachable · runtime versions not reported by this server")
    assert page.server_check_button.isEnabled()
    page.server_check_button.click()
    settle(lambda: page.server_message.text() == "Check failed: unavailable")
    page.server_check_button.click()
    settle(lambda: page.server_message.text() == "Probe failed")
    # a server of your own: its address, its key saved, no default line
    page.apply_server({"url": "https://mine.example", "has_key": True, "visibility": "legion"})
    assert page.server_url.text() == "https://mine.example" and page.server_key.placeholderText() == "key saved"
    assert page.server_visibility.currentData() == "legion" and not page.server_default.isVisibleTo(page)
    # Community stats
    row = _row(page, "Community stats")
    assert all(w in _texts(row) for w in (sw.HEARTBEAT, sw.HEARTBEAT_NOTE, sw.CONTRIBUTE, sw.CONTRIBUTE_NOTE))
    assert page.controls["community_heartbeat"].box.isChecked()
    page.controls["community_contribute_character"].box.setChecked(False)
    settle(lambda: app.sent("POST", "/api/ui") and app.sent("POST", "/api/ui")[-1][2] == {"community_contribute_character": False})


# ------------------------------------------------------------------ Pet Tracker (0.2.477)
PT_INSTALLING = {"supported": True, "installed": None, "setup": {"status": "downloading", "version": "2.0"}}
PT_INSTALLED = {"supported": True, "installed": {"version": "1.9", "folder": "C:/Pet Tracker"}, "enabled": True,
                "connected": True, "status": "Live", "character": "TestSorc",
                "update": {"available": True, "latest": "2.0", "installed": "1.9"}}


def test_the_pet_tracker_tab(qapp, home):
    opened = []
    app = FakeApp(_answers({("GET", "/api/ui", None): {**server.ui_settings(), "pettracker_overlay": True,
                                                        "pettracker_overlay_style": "pettracker",
                                                        "pettracker_path": "D:/PT portable"},
                            ("GET", "/api/pettracker", None): [PT_INSTALLING, PT_INSTALLED],
                            ("POST", "/api/pettracker", "update"): [{**PT_INSTALLED, "message": "Pet Tracker is updating."},
                                                                    {"error": "Pet Tracker did not answer"}],
                            ("POST", "/api/pettracker", "install"): _refused("/api/pettracker", 400, "No signed release")}))
    page = _page(home, app, open_page=opened.append)
    page.show_tab("pettracker")
    assert [r.title for r in page.rows if r.isVisibleTo(page)] == ["Pet Tracker", "Use Pet Tracker", "Pet Tracker overlay",
                                                                  "Pet Tracker folder"]
    # not installed, its install under way: the button waits, the install says what it does, read again in 2 s
    settle(lambda: sw.NOT_INSTALLED in _texts(page))
    texts = _texts(page)
    assert "Downloading Pet Tracker 2.0…" in texts and sw.PET_INSTALL_NOTE in texts
    assert not _button(page, sw.INSTALL_PETS).isEnabled() and page.pet_timer.isActive()
    assert page.pet_timer.interval() == 2000
    page.pet_timer.timeout.emit()
    settle(lambda: any(t.startswith("Installed: version 1.9") for t in _texts(page)))
    assert "Installed: version 1.9, in C:/Pet Tracker. TestSorc · Live" in _texts(page) and not page.pet_timer.isActive()
    assert "Pet Tracker 2.0 is available (you have 1.9)." in _texts(page)
    # the update: Pet Tracker's words, then its state read again; a refusal said
    _button(page, "Update Pet Tracker").click()
    settle(lambda: page.pet_note.text() == "Pet Tracker is updating.")
    settle(lambda: len(app.sent("GET", "/api/pettracker")) == 3)
    _button(page, "Update Pet Tracker").click()
    settle(lambda: page.pet_note.text() == "Pet Tracker did not answer")
    # the intro's link: the Pet Tracker page, in the window
    intro = next(label for label in _shown(page) if label.text().startswith(sw.PET_INTRO.replace("'", "&#x27;")) or
                 sw.PET_PAGE in label.text())
    intro.linkActivated.emit("pets")
    assert opened == ["pets"]
    # the settings shown as the web page reads them, and saved
    assert not page.controls["pettracker_enabled"].box.isChecked() and page.controls["pettracker_overlay"].box.isChecked()
    assert page.controls["pettracker_overlay_style"].currentData() == "pettracker"
    assert page.pet_folder.text() == "D:/PT portable" and page.pet_folder.placeholderText() == sw.PET_FOLDER_HINT
    for words in (sw.USE_PETS_NOTE, sw.PET_OVERLAY_NOTE, sw.PET_FOLDER_NOTE):
        assert words in _texts(page), words
    page.controls["pettracker_enabled"].box.setChecked(True)                           # saved, then Pet Tracker read again
    settle(lambda: page.toast.text() == "Saved" and page.pet_timer.isActive())
    assert page.pet_timer.interval() == sw.PET_ENABLED_READ_MS
    page.controls["pettracker_overlay_style"].setCurrentIndex(0)
    settle(lambda: app.sent("POST", "/api/ui")[-1][2] == {"pettracker_overlay_style": "app"})
    page.pet_folder.setText("  E:/PT  ")
    _button(page, sw.SAVE).click()
    settle(lambda: page.pet_folder_message.text() == "Saved")
    assert app.sent("POST", "/api/ui")[-1][2] == {"pettracker_path": "E:/PT"}
    app.answers[("POST", "/api/ui", None)] = _refused("/api/ui", 400, "ValueError: no such folder")
    _button(page, sw.SAVE).click()
    settle(lambda: page.pet_folder_message.text() == "ValueError: no such folder")


def test_pet_tracker_elsewhere_and_not_installed(qapp, home):
    app = FakeApp(_answers({("GET", "/api/pettracker", None): [{"supported": False},
                                                              {"supported": True, "installed": None, "setup": {}}],
                            ("POST", "/api/pettracker", "install"): _refused("/api/pettracker", 400, "No signed release")}))
    page = _page(home, app)
    page.show_tab("pettracker")
    settle(lambda: sw.PETS_UNSUPPORTED in _texts(page))
    page.read_pets()
    settle(lambda: sw.NOT_INSTALLED in _texts(page))
    assert _button(page, sw.INSTALL_PETS).isEnabled() and not page.pet_timer.isActive()
    _button(page, sw.INSTALL_PETS).click()                                             # refused: said in its place
    settle(lambda: "No signed release" in _texts(page))


# ------------------------------------------------------------------ Overlay, first part (0.2.478)
def test_the_live_meter_overlay_and_rtss(qapp, home, tmp_path, monkeypatch):
    sound = tmp_path / "chime.ogg"
    sound.write_bytes(b"OggS" + b"\0" * 60)
    big = tmp_path / "long.wav"
    big.write_bytes(b"\0" * (1024 * 1024 + 1))
    chosen = [str(big), str(sound), ""]
    app = FakeApp(_answers({("GET", "/api/ui", None): {**server.ui_settings(), "overlay_close_on_stop": True,
                                                        "overlay_show_target": False, "overlay_cooldowns_min_s": "x",
                                                        "overlay_cooldowns_max": 0, "overlay_cooldowns_position": "top",
                                                        "overlay_events_sound_set": True, "rtss_metric": "nope",
                                                        "rtss_interval_ms": 250},
                            ("GET", "/api/rtss", None): [{"supported": True, "enabled": False},
                                                         {"supported": True, "enabled": True, "connected": True, "slot": 3,
                                                          "version": "2.21", "updates": 42}],
                            ("POST", "/api/overlay/event-sound", None): [{"overlay_events_sound_set": True},
                                                                         {"overlay_events_sound_set": False}]}))
    page = _page(home, app)
    page.choose_sound = lambda: chosen.pop(0)
    page.show_tab("overlay")
    settle(lambda: page.ui and page.rtss_message.text() == "Off.")
    texts = _texts(page)
    for item in sw.LIVE_OVERLAY + sw.RTSS:
        if item[0] == "note":
            assert item[1] in texts, item[1]
    assert sw.SOUND_NATIVE in texts
    # Test plays the overlay's chime, your WAV when you uploaded one, never the system's alert (0.2.513)
    played, beeps = [], []
    monkeypatch.setattr(chime, "play", lambda custom_sound=False, home=None: played.append(custom_sound))
    monkeypatch.setattr(QApplication, "beep", staticmethod(lambda: beeps.append(1)))
    _button(page, sw.SOUND_TEST).click()
    assert played == [True] and beeps == []
    # shown by the web page's rules
    assert page.controls["overlay_close_on_stop"].box.isChecked() and not page.controls["overlay_show_target"].box.isChecked()
    assert page.controls["overlay_show_contribution"].box.isChecked() and not page.controls["overlay_show_ttk"].box.isChecked()
    assert page.controls["overlay_cooldowns_min_s"].value() == 3 and page.controls["overlay_cooldowns_max"].value() == 1
    assert page.controls["overlay_cooldowns_position"].currentData() == "top"
    assert page.controls["rtss_metric"].currentData() == "dps" and page.controls["rtss_interval_ms"].value() == 250
    assert page.controls["rtss_interval_ms"].singleStep() == 50 and page.sound_message.text() == sw.SOUND_SET
    assert page.controls["overlay_show_odyle"].toolTip().startswith("The game's own count")
    # each saved with what the web page says
    page.controls["overlay_open_on_app_start"].box.setChecked(False)
    settle(lambda: page.toast.text() == sw.SAVED_NEXT_LAUNCH)
    page.controls["overlay_cooldowns_max"].setValue(12)
    settle(lambda: app.sent("POST", "/api/ui")[-1][2] == {"overlay_cooldowns_max": 12} and page.toast.text() == "Saved")
    page.controls["rtss_style"].setCurrentIndex(1)
    settle(lambda: app.sent("POST", "/api/ui")[-1][2] == {"rtss_style": "colored"})
    # Show overlay when starting: a refusal puts it back and says so
    app.answers[("POST", "/api/ui", None)] = _refused("/api/ui", 400, "busy")
    page.controls["overlay_on_start"].box.setChecked(False)
    settle(lambda: page.toast.text() == "Could not save overlay preference: busy")
    assert page.controls["overlay_on_start"].box.isChecked() and len(app.sent("POST", "/api/ui")) == 4   # not sent again
    app.answers[("POST", "/api/ui", None)] = {"ok": True}
    # RTSS: saved, then its state read again 800 ms later
    page.controls["rtss_enabled"].box.setChecked(True)
    settle(lambda: page.rtss_timer.isActive())
    assert page.rtss_timer.interval() == sw.RTSS_READ_MS
    page.rtss_timer.timeout.emit()
    settle(lambda: page.rtss_message.text() == "Drawing in RTSS OSD slot 3 (shared memory v2.21, 42 updates).")
    app.answers[("GET", "/api/rtss", None)] = _refused("/api/rtss", 500, "gone")
    page.read_rtss()
    settle(lambda: page.rtss_message.text() == sw.RTSS_UNAVAILABLE)
    # the event sound: too big, then uploaded as a data address, then the built-in chime again
    _button(page, sw.SOUND_UPLOAD).click()
    assert page.sound_message.text() == sw.SOUND_TOO_BIG and not app.sent("POST", "/api/overlay/event-sound")
    _button(page, sw.SOUND_UPLOAD).click()
    settle(lambda: page.sound_message.text() == sw.SOUND_SAVED)
    data = app.sent("POST", "/api/overlay/event-sound")[0][2]["data"]
    import base64
    assert data.startswith("data:audio/ogg;base64,") and base64.b64decode(data.partition(",")[2]) == sound.read_bytes()
    _button(page, sw.SOUND_UPLOAD).click()                                             # nothing chosen: nothing sent
    _button(page, sw.SOUND_DEFAULT).click()
    settle(lambda: page.sound_message.text() == sw.SOUND_CLEARED)
    assert app.sent("POST", "/api/overlay/event-sound")[-1][2] == {"clear": True}
    assert len(app.sent("POST", "/api/overlay/event-sound")) == 2


def test_the_streaming_address_and_the_overlay_layout(qapp, home):
    app = FakeApp(_answers({("GET", "/api/ui", None): {**server.ui_settings(), "overlay_max_players": 0,
                                                        "overlay_height": None, "overlay_name_mode": "number",
                                                        "overlay_me_cosmetic": "aether", "overlay_always_visible": False}}))
    app.base = "http://127.0.0.1:9123/"
    page = _page(home, app)
    page.show_tab("overlay")
    settle(lambda: page.ui)
    # the overlay's address for a browser source, copied and said for 2 s; the notes as the web page words them
    assert page.stream_url.text() == "http://127.0.0.1:9123/overlay" and page.stream_url.isReadOnly()
    _button(page, sw.STREAM_COPY).click()
    assert QApplication.clipboard().text() == "http://127.0.0.1:9123/overlay"
    assert page.stream_message.text() == sw.STREAM_COPIED and page._stream_clear.isActive()
    page._stream_clear.timeout.emit()
    assert page.stream_message.text() == ""
    assert any("<b>OBS / Streamlabs Browser Source</b>" in t for t in _texts(page))
    # the layout: a number the app has none of, its default; the lists; the checkboxes' rules
    assert page.controls["overlay_max_players"].value() == 8 and page.controls["overlay_height"].value() == 0
    assert page.controls["overlay_name_mode"].currentData() == "number"
    assert page.controls["overlay_me_cosmetic"].currentData() == "aether"
    assert [page.controls["overlay_top_cosmetic"].itemText(i) for i in range(7)][:2] == ["None", "Gold: a turning gold frame and a diamond"]
    assert not page.controls["overlay_always_visible"].box.isChecked() and page.controls["overlay_remember_position"].box.isChecked()
    assert page.controls["overlay_hover_interact"].contentsMargins().left() == 22
    # the numbers checked and said beside their row; the interval inside its checkbox's line
    page.controls["overlay_width"].setValue(400)
    settle(lambda: page.number_messages["layout"].text() == "Saved")
    assert app.sent("POST", "/api/ui")[-1][2] == {"overlay_width": 400}
    page.controls["overlay_interpolate_ms"].setValue(150)
    settle(lambda: app.sent("POST", "/api/ui")[-1][2] == {"overlay_interpolate_ms": 150})
    app.answers[("POST", "/api/ui", None)] = _refused("/api/ui", 400, "ValueError: too wide")
    page.controls["overlay_width"].setValue(500)
    settle(lambda: page.number_messages["layout"].text() == "ValueError: too wide")
    app.answers[("POST", "/api/ui", None)] = {"ok": True}
    # each checkbox with what the web page says once saved
    page.controls["overlay_click_through"].box.setChecked(True)
    settle(lambda: page.toast.text() == sw.SAVED_OPEN_OVERLAY)
    page.controls["overlay_snap_edge"].box.setChecked(True)
    settle(lambda: page.toast.text() == sw.SAVED_RELAUNCH_OVERLAY)
    page.controls["overlay_bar_style"].setCurrentIndex(1)
    settle(lambda: app.sent("POST", "/api/ui")[-1][2] == {"overlay_bar_style": "gradient"})


# ------------------------------------------------------------------ Overlay: the radar and the hotkeys (0.2.479)
RADAR_READY = {"supported": True, "setting": True, "enabled": True, "listening": True, "ready": True, "heard": True,
               "direction": "ahead", "proximity": 0.9, "match": 0.5,
               "model": {"cubes": 2, "backgrounds": 1, "front_back": "learned"},
               "samples": [{"id": "s1", "kind": "background", "at": "2026-11-22T01:02:03"},
                           {"id": "s2", "kind": "cube", "level_db": 0, "notes": True}]}


def test_the_hidden_cube_radar(qapp, home):
    asked, answers = [], [False, True]
    app = FakeApp(_answers({("GET", "/api/ui", None): {**server.ui_settings(), "radar_sensitivity": 11,
                                                        "hotkeys": {"radar_learn_cube": "Alt+F2", "radar_learn_other": ""}},
                            ("GET", "/api/radar", None): [{"supported": True, "setting": False, "model": {}},
                                                          {"supported": True, "learning": {"kind": "background",
                                                                                           "phase": "countdown", "seconds": 4.2}},
                                                          RADAR_READY],
                            ("POST", "/api/radar", "learn"): {"ok": True},
                            ("POST", "/api/radar", "clear"): {"error": "The radar is learning"},
                            ("POST", "/api/radar", "forget"): {"ok": True}}))
    page = _page(home, app, confirm=lambda words: (asked.append(words), answers.pop(0))[1])
    # read twice a second while the tab shows it: the test takes the poll's turns itself, so that a slow run (CI's, with
    # coverage) is not read again between its steps by the page's own timer
    assert page.radar_poll.isActive() and page.radar_poll.interval() == 500
    page.radar_poll.stop()
    page.show_tab("overlay")
    settle(lambda: page.ui and page.radar_message.text().startswith("Nothing learned yet"))
    assert page.radar_message.text() == "Nothing learned yet: step 1, then step 2. Off."
    assert page.radar_slider.value() == 5 and not page.controls["radar_enabled"].box.isChecked()   # 11: none of 1 to 10
    # the notes name each step's key: a default, one changed, one cleared (its button then)
    notes = page.radar_notes.text()
    assert "<b>Ctrl+1</b> where no cube" in notes and "<b>Alt+F2</b> facing a Hidden Cube" in notes
    assert "<b>Ctrl+3</b> from where" in notes and "The “not a cube” button while" in notes
    page.radar_poll.timeout.emit()                                                      # the poll's turn
    settle(lambda: page.radar_message.text() == "Learning the background in 5 s: switch to the game.")
    assert page.radar_cancel.isVisibleTo(page)
    page.show_tab("system")                                                             # not shown: not read
    reads = len(app.sent("GET", "/api/radar"))
    page.radar_poll.timeout.emit()
    QCoreApplication.processEvents()
    assert len(app.sent("GET", "/api/radar")) == reads
    page.show_tab("overlay")
    page.radar_poll.timeout.emit()
    settle(lambda: page.radar_message.text().startswith("Learned 2 cube samples"))
    assert page.radar_message.text() == ("Learned 2 cube samples, 1 background sample. It tells ahead from behind. Hearing "
                                         "a cube ahead, right here (match 50 %).")
    assert not page.radar_cancel.isVisibleTo(page) and page.radar_samples_box.isVisibleTo(page)
    assert "• Background · 2026-11-22 01:02:03" in _texts(page) and "• Cube, facing it · the loudest · with its notes" in _texts(page)
    forget = [b for b in _shown(page, QPushButton) if b.text() == sw.RADAR_FORGET]
    page.radar_poll.timeout.emit()                                                      # the same samples: kept as drawn
    settle(lambda: len(app.sent("GET", "/api/radar")) == reads + 2)
    assert [b for b in _shown(page, QPushButton) if b.text() == sw.RADAR_FORGET] == forget
    forget[1].click()
    settle(lambda: app.sent("POST", "/api/radar"))
    assert app.sent("POST", "/api/radar")[0][2] == {"action": "forget", "sample": "s2"}
    # a learn step asked, then read again; Forget every sample once asked, and the app's refusal said
    _button(page, "3. Learn the cube behind you").click()
    settle(lambda: len(app.sent("POST", "/api/radar")) == 2)
    assert app.sent("POST", "/api/radar")[1][2] == {"action": "learn", "kind": "cube", "facing": "behind"}
    _button(page, sw.RADAR_CLEAR).click()
    assert asked == [sw.RADAR_ASK_CLEAR] and len(app.sent("POST", "/api/radar")) == 2
    _button(page, sw.RADAR_CLEAR).click()
    settle(lambda: page.toast.text() == "The radar is learning")
    # the radar on, then read again 400 ms later; the sensitivity once let go
    page.controls["radar_enabled"].box.setChecked(True)
    settle(lambda: page.radar_timer.isActive())
    assert page.radar_timer.interval() == sw.RADAR_ENABLED_READ_MS
    page.radar_slider.setValue(8)
    settle(lambda: app.sent("POST", "/api/ui")[-1][2] == {"radar_sensitivity": 8})
    page.radar_poll.stop()


def test_the_hotkeys(qapp, home):
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QKeyEvent
    from aion2calc.gui.settings_page import key_combo
    app = FakeApp(_answers({("GET", "/api/ui", None): {**server.ui_settings(), "hotkeys": {"toggle_overlay": "Ctrl+Shift+O",
                                                                                           "radar_learn_cube": ""}}}))
    page = _page(home, app)
    page.show_tab("overlay")
    settle(lambda: page.ui)
    fields = page.hotkey_fields
    assert list(fields) == [action for action, _words in sw.HOTKEY_ACTIONS] and len(fields) == 20
    assert fields["toggle_overlay"].text() == "Ctrl+Shift+O" and fields["radar_learn_background"].text() == "Ctrl+1"
    assert fields["radar_learn_cube"].text() == "" and fields["quit"].placeholderText() == sw.HOTKEY_HINT
    assert sw.HOTKEYS_RADAR_NOTE in _texts(page) and any("<strong>Save hotkeys</strong>" in t for t in _texts(page))
    # keys pressed in a field, named as the web page names them
    field = fields["clear_meter"]
    for key, mods, text in ((Qt.Key_Control, Qt.ControlModifier, ""), (Qt.Key_M, Qt.ControlModifier | Qt.ShiftModifier, "\r")):
        field.keyPressEvent(QKeyEvent(QEvent.KeyPress, key, mods, text))
    assert field.text() == "Ctrl+Shift+M"
    field.event(QKeyEvent(QEvent.KeyPress, Qt.Key_Tab, Qt.AltModifier, "\t"))
    assert field.text() == "Alt+Tab"
    assert key_combo(Qt.Key_F13, Qt.NoModifier) == "F13" and key_combo(Qt.Key_Escape, Qt.MetaModifier) == "Win+Esc"
    assert key_combo(Qt.Key_Exclam, Qt.ShiftModifier, "!") == "Shift+!" and key_combo(Qt.Key_1, Qt.ControlModifier) == "Ctrl+1"
    assert key_combo(Qt.Key_Shift, Qt.ShiftModifier) is None and key_combo(Qt.Key_VolumeUp, Qt.NoModifier) is None
    # Clear, then saved together: the learn steps even when cleared; a combo bound twice said, nothing sent
    _button(page, sw.HOTKEY_CLEAR, 0).click()
    assert fields["toggle_overlay"].text() == ""
    fields["toggle_meter"].setText("Ctrl+1")
    _button(page, sw.HOTKEYS_SAVE).click()
    assert page.hotkeys_message.text() == "Ctrl+1 is bound to two actions; give each action its own keys."
    assert not app.sent("POST", "/api/ui")
    fields["toggle_meter"].setText("F9")
    _button(page, sw.HOTKEYS_SAVE).click()
    settle(lambda: page.hotkeys_message.text() == "Saved")
    assert app.sent("POST", "/api/ui")[-1][2] == {"hotkeys": {
        "toggle_meter": "F9", "clear_meter": "Alt+Tab", "radar_learn_background": "Ctrl+1", "radar_learn_cube": "",
        "radar_learn_cube_behind": "Ctrl+3", "radar_learn_other": "Ctrl+4"}}
    app.answers[("POST", "/api/ui", None)] = _refused("/api/ui", 400, "ValueError: Unknown hotkey action")
    _button(page, sw.HOTKEYS_SAVE).click()
    settle(lambda: page.hotkeys_message.text() == "ValueError: Unknown hotkey action")
    page.radar_poll.stop()


# ------------------------------------------------------------------ Overlay: the look (0.2.480)
def _colours(*chosen):
    """A colour dialog answering, in turn, each colour given (None: cancelled); and what it was asked."""
    from PySide6.QtGui import QColor
    answers, asked = [QColor(colour) if colour else None for colour in chosen], []

    def ask(start, words):
        asked.append((start, words))
        return answers.pop(0)
    return ask, asked


def _drawn_again(page, before):
    """The page drawn again from the app's settings (``apply`` replaces what it read)."""
    settle(lambda: page.ui is not before)


def test_the_overlay_colours_and_fonts(qapp, home):
    app = FakeApp(_answers({("GET", "/api/ui", None): {
        **server.ui_settings(), "overlay_text_colors": {"rate": "#AABBCC", "total": "teal", "ping": "#12345"},
        "overlay_font_family": "Comic Sans", "overlay_font_scale": 0, "overlay_font_weight": 650, "overlay_glow": "yes",
        "overlay_glow_color": "#ABCDEF", "overlay_hp_color": None, "overlay_text_outline": True}}))
    page = _page(home, app)
    page.ask_colour, asked = _colours("#102030", "#aabbcc", None, "#405060")
    page.show_tab("overlay")
    settle(lambda: page.ui)
    colours = page.text_colours
    assert list(colours) == [element for element, _words in looks.TEXT_COLOURS]
    # shown by the web page's rules: a hex colour of the app's (in lower case), else the overlay's own
    assert colours["rate"].value == "#aabbcc" and colours["total"].value == "#f1d27c" and colours["ping"].value == "#e9edf1"
    assert colours["identity"].value == looks.TEXT_DEFAULTS["identity"] and colours["rate"].accessibleName() == "Rate text"
    assert page.font_family.currentText() == looks.DEFAULT_FONT                      # none of the fonts: the first
    assert page.controls["overlay_font_scale"].value() == 100 and page.font_weight.currentData() == 400
    assert not page.controls["overlay_glow"].box.isChecked() and page.controls["overlay_text_outline"].box.isChecked()
    assert page.controls["overlay_glow_color"].value == "#abcdef" and page.controls["overlay_hp_color"].value == "#e05a5a"
    assert page.controls["overlay_text_outline"].toolTip() == looks.OUTLINE_TIP
    assert looks.COLOURS_NOTE in _texts(page) and page.saved == []
    # a colour chosen: saved with the others chosen, said in its row; the texts left alone keep the overlay's own
    colours["header"].click()
    assert asked == [("#e8cf8e", "Header")] and page.look_messages["colour"].text() == looks.SAVING
    settle(lambda: page.look_messages["colour"].text() == "Saved")
    first = {"rate": "#aabbcc", "header": "#102030"}
    assert app.sent("POST", "/api/ui") == [("POST", "/api/ui", {"overlay_text_colors": first})]
    colours["rate"].click()                                                            # the same colour: no change
    colours["rate"].click()                                                            # cancelled
    assert len(app.sent("POST", "/api/ui")) == 1
    # Reset text colors: every text the overlay's own again, and none kept
    _button(page, looks.COLOURS_RESET).click()
    settle(lambda: len(app.sent("POST", "/api/ui")) == 2)
    assert app.sent("POST", "/api/ui")[-1][2] == {"overlay_text_colors": {}}
    assert {element: pick.value for element, pick in colours.items()} == looks.TEXT_DEFAULTS
    # the font, its size and weight, the checkboxes and colours: each saved and said where the fonts are
    page.font_family.setCurrentIndex(page.font_family.findData("Consolas"))
    assert page.look_messages["font"].text() == looks.SAVING
    settle(lambda: page.look_messages["font"].text() == "Saved")
    page.font_weight.setCurrentIndex(page.font_weight.findData(800))
    page.controls["overlay_font_scale"].setValue(130)
    page.controls["overlay_color_cycle"].box.setChecked(True)
    page.controls["overlay_outline_color"].click()
    settle(lambda: len(app.sent("POST", "/api/ui")) == 7)
    assert [body for _m, _p, body in app.sent("POST", "/api/ui")[2:]] == [
        {"overlay_font_family": "Consolas"}, {"overlay_font_weight": 800}, {"overlay_font_scale": 130},
        {"overlay_color_cycle": True}, {"overlay_outline_color": "#405060"}]
    # a refusal said in its row
    app.answers[("POST", "/api/ui", None)] = _refused("/api/ui", 400, "ValueError: overlay_font_weight must be 400-800")
    page.font_weight.setCurrentIndex(0)
    settle(lambda: page.look_messages["font"].text() == "ValueError: overlay_font_weight must be 400-800")
    page.radar_poll.stop()


def test_the_text_effects_and_each_elements_font(qapp, home):
    fonts = {"rate": {"family": "Arial", "scale": 120}, "name": {"weight": 650}, "ttk": {"family": "Papyrus", "weight": 700}}
    app = FakeApp(_answers({("GET", "/api/ui", None): {**server.ui_settings(), "overlay_text_fonts": fonts,
                                                        "overlay_text_halo": True}}))
    page = _page(home, app)
    page.ask_colour, _asked = _colours("#00ff00")
    page.show_tab("overlay")
    settle(lambda: page.ui)
    assert page.controls["overlay_text_halo"].box.isChecked() and not page.controls["overlay_text_retro"].box.isChecked()
    assert page.controls["overlay_text_retro"].toolTip() == looks.RETRO_TIP and looks.ELEMENTS_NOTE in _texts(page)
    shown = lambda: (page.element_family.currentText(), page.element_size.text(), page.element_weight.currentText())
    # the first element's own font, then another's: shown, nothing saved; a font or weight none of the list's: none
    assert [page.element.itemText(i) for i in range(page.element.count())] == [words for _v, words in looks.ELEMENTS]
    assert page.element.currentData() == "rate" and shown() == ("Arial", "120", looks.AUTO)
    page.element.setCurrentIndex(page.element.findData("name"))
    assert shown() == (looks.INHERIT, looks.AUTO_SIZE, "") and page.element_weight.currentIndex() == -1
    page.element.setCurrentIndex(page.element.findData("ttk"))
    assert page.element_family.currentIndex() == -1 and page.element_weight.currentData() == 700
    assert not app.sent("POST", "/api/ui")
    # an element's size, weight and font: its entry saved, every element's sent
    page.element.setCurrentIndex(page.element.findData("hp"))
    page.element_size.setValue(140)
    assert page.look_messages["element"].text() == looks.SAVING
    settle(lambda: page.look_messages["element"].text() == "Saved")
    assert app.sent("POST", "/api/ui") == [("POST", "/api/ui", {"overlay_text_fonts": {**fonts, "hp": {"scale": 140}}})]
    page.element_weight.setCurrentIndex(page.element_weight.findData(500))
    page.element_family.setCurrentIndex(page.element_family.findData("Georgia"))
    settle(lambda: len(app.sent("POST", "/api/ui")) == 3)
    assert app.sent("POST", "/api/ui")[-1][2]["overlay_text_fonts"]["hp"] == {"family": "Georgia", "scale": 140, "weight": 500}
    # Reset element: its fields emptied and the element left out
    _button(page, looks.ELEMENT_RESET).click()
    settle(lambda: len(app.sent("POST", "/api/ui")) == 4)
    assert app.sent("POST", "/api/ui")[-1][2] == {"overlay_text_fonts": fonts} and shown() == (looks.INHERIT, "auto", "Auto")
    # a size stepped down to auto: none kept
    page.element.setCurrentIndex(page.element.findData("rate"))
    page.element_size.setValue(80)
    page.element_size.stepDown()
    settle(lambda: len(app.sent("POST", "/api/ui")) == 6)
    assert app.sent("POST", "/api/ui")[-1][2]["overlay_text_fonts"]["rate"] == {"family": "Arial"}
    # the effects: said where the fonts are
    page.controls["overlay_text_retro"].box.setChecked(True)
    page.controls["overlay_halo_color"].click()
    settle(lambda: len(app.sent("POST", "/api/ui")) == 8 and page.look_messages["font"].text() == "Saved")
    assert [body for _m, _p, body in app.sent("POST", "/api/ui")[6:]] == [{"overlay_text_retro": True},
                                                                       {"overlay_halo_color": "#00ff00"}]
    # the page shown again: its words afresh, the first element's font
    before = page.ui
    page.start()
    assert page.look_messages["element"].text() == "" and page.look_messages["font"].text() == ""
    _drawn_again(page, before)
    assert page.element.currentData() == "rate" and shown() == ("Arial", "120", "Auto")
    page.radar_poll.stop()


def test_the_overlay_background(qapp, home, tmp_path):
    import base64
    png, jpeg, big = tmp_path / "card.PNG", tmp_path / "card.jpeg", tmp_path / "huge.jpg"
    png.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\0" * 40)
    jpeg.write_bytes(b"\xff\xd8\xff" + b"\0" * 20)
    big.write_bytes(b"\0" * (8 * 1024 * 1024 + 1))
    chosen = [str(big), str(png), str(jpeg), ""]
    app = FakeApp(_answers({("GET", "/api/ui", None): {**server.ui_settings(), "overlay_bg_set": True, "overlay_bg_opacity": 0,
                                                        "overlay_bg_zoom": 0, "overlay_bg_darken": None,
                                                        "overlay_text_autocontrast": "nope"},
                            ("POST", "/api/overlay/background", None): [
                                {"overlay_bg_set": True},
                                _refused("/api/overlay/background", 400, "ValueError: The image could not be decoded"),
                                {"overlay_bg_set": False}]}))
    page = _page(home, app)
    page.choose_image = lambda: chosen.pop(0)
    page.show_tab("overlay")
    settle(lambda: page.ui)
    words = page.look_messages["background"]
    # shown by the web page's rules: ``v ?? d`` keeps a 0, ``Number(v) || d`` does not
    assert words.text() == looks.BG_SET and page.controls["overlay_text_autocontrast"].currentData() == "off"
    assert [page.controls[key].value() for key, *_rest in looks.BG_NUMBERS] == [0, 100, 20]
    assert any("<strong>Auto-contrast</strong>" in t and "<code>mix-blend-mode</code>" in t for t in _texts(page))
    # a number saved, then said, with no Saving… first
    page.controls["overlay_bg_zoom"].setValue(150)
    assert words.text() == looks.BG_SET
    settle(lambda: words.text() == "Saved")
    assert app.sent("POST", "/api/ui") == [("POST", "/api/ui", {"overlay_bg_zoom": 150})]
    # an image: too big refused; a PNG and a JPEG sent as data addresses; nothing chosen, nothing sent
    _button(page, looks.BG_CHOOSE).click()
    assert words.text() == looks.BG_TOO_BIG and not app.sent("POST", "/api/overlay/background")
    _button(page, looks.BG_CHOOSE).click()
    assert words.text() == looks.BG_UPLOADING
    settle(lambda: words.text() == looks.BG_UPLOADED)
    data = app.sent("POST", "/api/overlay/background")[0][2]["data"]
    assert data.startswith("data:image/png;base64,") and base64.b64decode(data.partition(",")[2]) == png.read_bytes()
    _button(page, looks.BG_CHOOSE).click()
    settle(lambda: words.text() == "ValueError: The image could not be decoded")
    assert app.sent("POST", "/api/overlay/background")[1][2]["data"].startswith("data:image/jpeg;base64,")
    _button(page, looks.BG_CHOOSE).click()
    _button(page, looks.BG_REMOVE).click()
    settle(lambda: words.text() == looks.BG_REMOVED)
    assert app.sent("POST", "/api/overlay/background")[2:] == [("POST", "/api/overlay/background", {"clear": True})]
    # auto-contrast saved, and said
    box = page.controls["overlay_text_autocontrast"]
    box.setCurrentIndex(box.findData("luminance"))
    settle(lambda: app.sent("POST", "/api/ui")[-1][2] == {"overlay_text_autocontrast": "luminance"}
           and page.toast.text() == "Saved")
    page.radar_poll.stop()


def test_the_look_presets(qapp, home):
    mine = {"name": "Mine", "settings": {"overlay_glow": True, "overlay_font_scale": 120}}
    night = {"name": "Night", "settings": {"overlay_bg_darken": 60}}
    empty = {"name": "Empty", "settings": None}
    ui = {**server.ui_settings(), "overlay_presets": [mine, night, empty], "overlay_glow": True,
          "overlay_glow_color": "#123456"}
    app = FakeApp(_answers({("GET", "/api/ui", None): ui}))
    asked, answers = [], []

    def ask(question, text=""):
        asked.append((question, text))
        return answers.pop(0)
    page = _page(home, app)
    page.ask_text = ask
    page.show_tab("overlay")
    settle(lambda: page.ui)
    box, message = page.preset_box, page.look_messages["preset"]
    row = next(r for r in page.rows if r.title == "Overlay look presets")            # its own Apply, not a palette's
    # the starter presets, then yours, each group's name in bold and not to be chosen; the first chosen
    items = [(box.itemText(i), box.itemData(i), box.model().item(i).isEnabled()) for i in range(box.count())]
    assert len(looks.bundled()) == 17 and items[:2] == [(looks.STARTER, None, False),
                                                        ("  Default (gold)", "b::Default (gold)", True)]
    assert items[18:] == [(looks.SAVED_PRESETS, None, False), ("  Mine", "s::Mine", True), ("  Night", "s::Night", True),
                          ("  Empty", "s::Empty", True)]
    assert box.model().item(0).font().bold() and box.currentIndex() == 1 and message.text() == ""
    assert any("<strong>Copy share code</strong>" in t for t in _texts(page))
    # a preset chosen: what it looks like, or that it is yours
    box.setCurrentIndex(box.findData("b::Neon"))
    assert message.text() == looks.described()["Neon"]
    box.setCurrentIndex(box.findData("s::Night"))
    assert message.text() == looks.YOURS
    # Apply: its settings saved, said, then the page drawn again from the app's; one with none is not found
    box.setCurrentIndex(box.findData("s::Empty"))
    _button(row, looks.APPLY).click()
    assert message.text() == looks.NOT_FOUND and not app.sent("POST", "/api/ui")
    box.setCurrentIndex(box.findData("b::Ember"))
    _button(row, looks.APPLY).click()
    assert message.text() == looks.APPLYING
    before = page.ui
    settle(lambda: page.toast.text() == looks.APPLIED)
    assert app.sent("POST", "/api/ui") == [("POST", "/api/ui", looks.bundled()["Ember"])]
    _drawn_again(page, before)
    assert message.text() == "" and box.currentIndex() == 1
    # Save current look as…: the look the app has now, under the name asked for; one of the same name replaced
    answers += [None, "  " + "x" * 39 + "😀 ", "  mine  "]
    _button(page, looks.SAVE_AS).click()                                              # cancelled: nothing
    _button(page, looks.SAVE_AS).click()                                              # 41 of JavaScript's characters
    assert message.text() == looks.NAME_TOO_LONG and asked[:2] == [(looks.NAME_IT, ""), (looks.NAME_IT, "")]
    before = page.ui
    _button(page, looks.SAVE_AS).click()
    assert message.text() == looks.SAVING
    settle(lambda: page.toast.text() == looks.SAVED_IT)
    saved = app.sent("POST", "/api/ui")[-1][2]["overlay_presets"]
    assert [p["name"] for p in saved] == ["Night", "Empty", "mine"] and saved[2]["settings"] == looks.look_of(ui)
    assert saved[2]["settings"]["overlay_glow_color"] == "#123456" and "overlay_presets" not in saved[2]["settings"]
    _drawn_again(page, before)
    # Delete: a starter preset cannot be; a saved one is
    _button(page, looks.DELETE).click()
    assert message.text() == looks.PICK_SAVED
    box.setCurrentIndex(box.findData("s::Night"))
    before = page.ui
    _button(page, looks.DELETE).click()
    assert message.text() == looks.DELETING
    settle(lambda: page.toast.text() == looks.DELETED)
    assert app.sent("POST", "/api/ui")[-1][2] == {"overlay_presets": [mine, empty]}
    _drawn_again(page, before)
    # Copy share code: the chosen preset's, or with none to copy the look the app has now
    box.setCurrentIndex(box.findData("b::Tournament"))
    _button(page, looks.COPY).click()
    assert message.text() == looks.COPIED
    code = QApplication.clipboard().text()
    assert code.startswith("A2P1:") and looks.decode_preset(code) == {"name": "Tournament",
                                                                       "settings": looks.bundled()["Tournament"]}
    box.setCurrentIndex(box.findData("s::Empty"))
    message.setText("")
    _button(page, looks.COPY).click()
    settle(lambda: message.text() == looks.COPIED)
    assert looks.decode_preset(QApplication.clipboard().text()) == {"name": looks.MY_LOOK, "settings": looks.look_of(ui)}
    # Paste a shared code…: not a code said; a code saved under the name asked for, its own offered
    shared = looks.encode_preset("From a friend", {"overlay_glow": False, "not_a_look": 1})
    answers += [" ", "A2P1:not base64!", shared, None, shared, "Friend's"]
    _button(page, looks.PASTE).click()                                                # nothing pasted: nothing
    _button(page, looks.PASTE).click()
    assert message.text() == looks.NOT_A_CODE
    _button(page, looks.PASTE).click()                                                # its name not wanted: nothing
    assert asked[-1] == (looks.SAVE_SHARED_AS, "From a friend")
    before = page.ui
    _button(page, looks.PASTE).click()
    settle(lambda: page.toast.text() == looks.SHARED_SAVED)
    assert app.sent("POST", "/api/ui")[-1][2] == {"overlay_presets": [mine, night, empty, {
        "name": "Friend's", "settings": {"overlay_glow": False}}]}
    _drawn_again(page, before)
    # the app refusing: said in the row
    app.answers[("POST", "/api/ui", None)] = _refused("/api/ui", 400, "ValueError: each overlay preset needs a name")
    answers += [shared, "Again"]
    _button(page, looks.PASTE).click()
    settle(lambda: message.text() == "Could not save: ValueError: each overlay preset needs a name")
    app.answers[("POST", "/api/ui", None)] = _refused("/api/ui", 400, "ValueError: each overlay preset needs a name")
    answers += ["Late"]
    _button(page, looks.SAVE_AS).click()
    settle(lambda: message.text() == "ValueError: each overlay preset needs a name")
    page.radar_poll.stop()


def test_the_page_starts_afresh_as_the_web_page_draws_itself_again(qapp, home):
    app = FakeApp(_answers({("POST", "/api/maintenance", "inspect"): MAINTENANCE}))
    page = _page(home, app)
    settle(lambda: page.ui)
    page.hotkeys_message.setText("Saved")
    page.records_message.setText("Enter a whole number from 1 to 120.")
    page.look_messages["preset"].setText(looks.YOURS)
    page.maintenance_box.addWidget(QLabel("a table"))
    page.start()
    assert page.hotkeys_message.text() == page.records_message.text() == page.look_messages["preset"].text() == ""
    assert page.maintenance_box.count() == 0
    page.radar_poll.stop()


def test_the_settings_words():
    assert sw.chosen_tab("pettracker") == "pettracker" and sw.chosen_tab(None) == "appearance"
    assert sw.text_scale({"app_text_scale": "120abc"}) == 120 and sw.text_scale({}) == 100
    assert sw.text_scale({"app_text_scale": 105}) == 70 and sw.text_scale({"app_text_scale": 0}) == 100
    assert sw.launch_page({"app_default_page": "maps"}) == "maps" and sw.launch_page({"app_default_page": ""}) == "meter"
    assert sw.database_line({"db": {}}) == "— items · last update never"
    assert sw.database_line({"db": {"items": 3, "last_sync": {"other": 1}}}) == "3 items · last update —"
    assert sw.update_state_text(None) == "· up to date" and sw.update_state_text({"checking": True}) == sw.CHECKING
    assert sw.version({"version": "1", "update": {"version": "2", "url": "u"}})["update"]["words"] == "· version 2 available"
    assert sw.install_words("launch-failed").startswith("The installer helper did not start.")
    assert sw.cleaned({"deleted": 0}) == "Removed 0 files; 0 changed, active, locked or uninspectable files preserved."
    assert sw.maintenance({})["rows"] == [] and sw.maintenance({"groups": [{"bytes": "x"}]})["rows"][0][2] == "NaN"
    notes = sw.patch_notes({"version": "9", "notes": [{"title": "T", "version": "9", "html": "<p>x</p>"}]})
    assert notes["title"] == "What's new in Aion 2 Calc 9" and notes["notes"][0]["html"] == "<p>x</p>"
    # Meter and Server (0.2.476)
    assert sw.record_number({"meter_reset_delay": 0}, "meter_reset_delay") == 5 and sw.record_number({}, "meter_max_records") == 20
    assert sw.log_cache({"meter_log_cache_mb": None}) == 0 and sw.log_cache({"meter_log_cache_mb": "x"}) == 1024
    assert sw.number_check("500", 1, 120) == (None, "Enter a whole number from 1 to 120.") and sw.number_check(7, 1, 120) == (7, "")
    assert sw.log_cache_value(2_000_000) == 1048576 and sw.log_cache_value(-3) == 0 and sw.log_cache_value("127.5") == 128
    assert sw.server_form({})["placeholder"] == sw.SERVER_PLACEHOLDER and sw.server_form({})["visibility"] == "public"
    assert sw.server_versions({"software": {"analyzer": "2"}}) == " · server not reported · analyzer 2"
    assert sw.saved_check({"ok": True}) == "saved · server reachable · runtime versions not reported by this server"
    assert sw.server_check({"ok": False, "detail": "refused"}) == "Check failed: refused"
    # Pet Tracker (0.2.477)
    assert sw.pet_status({})["text"] == sw.PETS_UNSUPPORTED
    started = sw.pet_status({"supported": True, "setup": {"status": "started"}})
    assert started["install"] is True and started["busy"] and started["setup"].startswith("Pet Tracker's installer is running")
    assert sw.pet_status({"supported": True, "installed": {"folder": "X"}})["text"].startswith("Installed, in X. ")
    # Overlay, first part (0.2.478)
    assert sw.shown_number({"overlay_width": "0"}, "overlay_width", 340, "or") == 340
    assert sw.shown_number({"rtss_rows": 0}, "rtss_rows", 5, "finite") == 0 and sw.shown_number({}, "rtss_rows", 5, "finite") == 5
    assert sw.clamped("300", 1, 120, 3) == 120 and sw.clamped("", 1, 120, 3) == 3 and sw.clamped("0", 1, 16, 8) == 8
    assert sw.rtss_status({"supported": True, "enabled": True, "error": "RTSS is not running"}) == "RTSS is not running"
    assert sw.rtss_status({"supported": True, "enabled": True}) == "Waiting for RTSS…" and sw.rtss_status({}).endswith("Windows only.")
    assert sw.stream_url("https://host.example:8443/x/") == "https://host.example:8443/overlay"
    # the radar and the hotkeys (0.2.479)
    assert sw.radar_sensitivity({"radar_sensitivity": "7"}) == 7 and sw.radar_sensitivity({"radar_sensitivity": 2.5}) == 5
    assert sw.radar_status({"supported": True, "error": "no audio device", "model": {}}).endswith("Not listening: no audio device.")
    assert sw.radar_status({"supported": True, "learning": {"kind": "other", "seconds": 2.1}}) == (
        "Listening to a sound that is not a cube… 3 s left.")
    stereo = {"supported": True, "ready": True, "model": {"cubes": 1}, "channels": 2}
    assert sw.radar_learned(stereo) == ("Learned 1 cube sample, no background (step 1 improves it). Learn it behind you too "
                                        "(step 3) to tell ahead from behind.")
    assert sw.radar_sample({"kind": "other", "alike": True}) == "Not a cube · sounds the same as the cube, so it is not used"
    assert sw.hotkeys_to_save({"quit": " ", "radar_learn_other": " "}) == ({"radar_learn_other": ""}, "")


# ------------------------------------------------------------------ Appearance and Profiles & backup (0.2.481)
def test_the_combat_class_colours(qapp, home):
    from aion2calc.gui import combat_review as cw
    app = FakeApp(_answers({("GET", "/api/ui", None): {**server.ui_settings(),
                                                        "combat_colors": {"enabled": False, "colors": {"ranger": "#11AA33"}}}}))
    page = _page(home, app)
    page.ask_colour, asked = _colours("#445566")
    settle(lambda: page.ui)
    panel = page.class_colours                                                       # Appearance, the first tab
    assert panel.isVisibleTo(page) and not panel.enabled.isChecked() and panel.palette.currentIndex() == 0
    assert panel.colours["ranger"] == "#11aa33" and panel.colours["cleric"] == "#ffffff"      # in lower case, as a picker
    # among the overlay's settings the same colours, a class left alone in the overlay's own tint (0.2.566)
    bars = page.bar_colours
    assert bars.colours == {**theme.CLASS_COLORS, "ranger": "#11aa33"} and not bars.isVisibleTo(page)
    # a class's colour chosen: it alone is kept with the one chosen before, class colours on so that it shows; nothing said
    panel.swatches["cleric"].click()
    settle(lambda: app.sent("POST", "/api/ui"))
    sent = app.sent("POST", "/api/ui")[0][2]["combat_colors"]
    assert asked == [("#ffffff", "cleric colour")] and page.toast.text() == ""
    assert sent == {"enabled": True, "colors": {"ranger": "#11aa33", "cleric": "#445566"}}
    assert bars.colours == {**theme.CLASS_COLORS, "ranger": "#11aa33", "cleric": "#445566"} and bars.enabled.isChecked()
    # a palette: chosen, nothing saved; applied, class colours on with its colours
    panel.palette.setCurrentIndex(1)
    assert len(app.sent("POST", "/api/ui")) == 1
    _button(panel, "Apply").click()
    settle(lambda: len(app.sent("POST", "/api/ui")) == 2)
    sent = app.sent("POST", "/api/ui")[1][2]["combat_colors"]
    palette = cw.PALETTES[panel.palette.currentData()]
    assert sent["enabled"] is True and all(sent["colors"][cls] == colour for cls, colour in palette.items()
                                           if cls in sent["colors"])
    # Reset: the review's own colours, nothing kept, and the palette list as a panel drawn afresh has it
    _button(panel, cw.RESET_COLOURS).click()
    settle(lambda: len(app.sent("POST", "/api/ui")) == 3)
    assert app.sent("POST", "/api/ui")[2][2] == {"combat_colors": {}} and panel.palette.currentIndex() == 0
    # the app refusing: said, as the page says a save it could not make
    app.answers[("POST", "/api/ui", None)] = _refused("/api/ui", 400, "ValueError: combat_colors must be an object")
    panel.enabled.setChecked(False)                                                   # on again since Reset
    settle(lambda: page.toast.text() == "Could not save it: ValueError: combat_colors must be an object")
    # the page shown again: the app's preference, and the palette list as a fresh panel has it
    before = page.ui
    page.start()
    _drawn_again(page, before)
    assert not panel.enabled.isChecked() and panel.palette.currentIndex() == 0 and panel.colours["ranger"] == "#11aa33"
    page.radar_poll.stop()


def test_the_settings_backup(qapp, home, tmp_path):
    good = tmp_path / "backup.json"
    good.write_bytes(b"\xef\xbb\xbf" + json.dumps({"format": "a backup", "settings": {"overlay_font_scale": 110.0,
                                                                                       "tray_on_close": True}}).encode())
    broken = tmp_path / "broken.json"
    broken.write_text("{not json", encoding="utf-8")
    chosen = ["", str(broken), str(good), str(good)]
    saved_to = "/data/aion2calc-settings-20261122-030000.json"
    app = FakeApp(_answers({("POST", "/api/ui/export", None): [{"file": saved_to, "settings": {}},
                                                               _refused("/api/ui/export", 500, "OSError: no room")],
                            ("POST", "/api/ui/import", None): [
                                {"imported": ["overlay_font_scale", "tray_on_close"], "settings": {}},
                                _refused("/api/ui/import", 400, "ValueError: No recognised settings to import")]}))
    page = _page(home, app)
    page.choose_backup = lambda: chosen.pop(0)
    page.show_tab("backup")
    settle(lambda: page.ui)
    words = page.backup_message
    assert sw.BACKUP_NOTE in _texts(page) and words.text() == ""
    # Export: the button waits, then where the file went is said; a refusal said
    _button(page, sw.BACKUP_EXPORT).click()
    assert words.text() == sw.EXPORTING and not page.backup_export.isEnabled()
    settle(lambda: words.text() == "Saved to " + saved_to)
    assert page.backup_export.isEnabled() and app.sent("POST", "/api/ui/export")[0][2] == {}
    _button(page, sw.BACKUP_EXPORT).click()
    settle(lambda: words.text() == "OSError: no room")
    assert page.backup_export.isEnabled()
    # Import: nothing chosen, nothing; a file that is not JSON said in Python's words, nothing sent
    _button(page, sw.BACKUP_IMPORT).click()
    assert words.text() == "OSError: no room"
    _button(page, sw.BACKUP_IMPORT).click()
    assert words.text().startswith("Could not import: Expecting property name") and not app.sent("POST", "/api/ui/import")
    # a file read as a browser reads it (its byte-order mark off, 110.0 a whole number), imported, then the page drawn
    # again, saying what was imported
    before = page.ui
    _button(page, sw.BACKUP_IMPORT).click()
    assert words.text() == sw.IMPORTING
    _drawn_again(page, before)
    document = app.sent("POST", "/api/ui/import")[0][2]["document"]
    assert document == {"format": "a backup", "settings": {"overlay_font_scale": 110, "tray_on_close": True}}
    assert type(document["settings"]["overlay_font_scale"]) is int
    assert words.text() == "Imported: overlay_font_scale, tray_on_close. Reopen the overlay to apply."
    _button(page, sw.BACKUP_IMPORT).click()
    settle(lambda: words.text() == "Could not import: ValueError: No recognised settings to import")
    page.radar_poll.stop()


def test_the_look_words():
    import base64
    import re
    from aion2calc.app import settings_backup
    from test_settings_backup import _extract_bundled_presets
    # the web page's own constants, read from its script: the presets as the backup's test reads them, a description
    # for each, the keys a preset carries as the backup takes them, and the pickers' colours as the page's
    assert looks.bundled() == _extract_bundled_presets() and list(looks.described()) == list(looks.bundled())
    assert set(looks.visual_keys()) == set(settings_backup._VISUAL_KEYS) and len(looks.visual_keys()) == 34
    script = open(looks.SETTINGS_JS, encoding="utf-8").read()
    defaults = looks.js_literal(script, re.search(r"const OVERLAY_TEXT_DEFAULTS\s*=\s*", script).end())[0]
    assert defaults == looks.TEXT_DEFAULTS and list(defaults) == [element for element, _w in looks.TEXT_COLOURS]
    for name, settings in looks.bundled().items():                         # each starter preset is one the app takes
        assert settings_backup.clean_presets([{"name": name, "settings": settings}])[0]["settings"].keys() == settings.keys()
    # the literals as a script writes them
    text = """{a: 1, 'b c': "d\\"e\\u00e9", // a note
        f: [true, false, null, -2.5e1,], /* more */ g: {}, }; rest"""
    value, end = looks.js_literal(text)
    assert value == {"a": 1, "b c": 'd"eé', "f": [True, False, None, -25.0], "g": {}} and text[end:] == "; rest"
    for broken in ("{a 1}", "{a: 1", "[1 2]", "'open", "{a: undefined}"):
        with pytest.raises(ValueError):
            looks.js_literal(broken)
    # the values shown
    assert looks.hex_colour("#ABCDEF", "#000000") == "#abcdef" and looks.hex_colour("#abcdef\n", "#000000") == "#000000"
    assert looks.hex_colour(123456, "#111111") == "#111111"
    assert looks.font_weight({"overlay_font_weight": "700"}) == 700 and looks.font_weight({"overlay_font_weight": 0}) == 600
    assert looks.font_weight({"overlay_font_weight": 650}) == 400                     # none of the list's: its first
    assert looks.font_weight({}) == 600 and looks.font_family({"overlay_font_family": None}) == ""
    assert looks.element_shown({"rate": {"scale": "120", "weight": 600.0}}, "rate") == ("", None, 600.0)
    assert looks.element_shown({"rate": "x"}, "rate") == ("", None, None) and looks.element_entry("", None, None) == {}
    assert sw.shown_number({"overlay_bg_opacity": 0}, "overlay_bg_opacity", 100, "nullish") == 0
    assert sw.shown_number({"overlay_bg_opacity": "x"}, "overlay_bg_opacity", 100, "nullish") == 100
    assert looks.autocontrast({"overlay_text_autocontrast": ""}) == "off" and looks.bg_message({}) == looks.BG_NONE
    # the presets
    ui = {"overlay_presets": [{"name": "Mine", "settings": {"overlay_glow": True}}, "junk"]}
    assert looks.preset_groups(ui)[1] == (looks.SAVED_PRESETS, [("s::Mine", "Mine"), ("s::", "")])
    assert looks.preset_settings("s::Mine", ui) == {"overlay_glow": True} and looks.preset_settings("b::Nope", ui) is None
    assert looks.preset_said("b::Nope") == "" and looks.preset_said("s::Mine") == looks.YOURS
    assert looks.with_preset(ui, "MINE", {}) == ["junk", {"name": "MINE", "settings": {}}]      # one of the same name, any case
    assert looks.without_preset(ui, "Mine") == ["junk"]
    # the share codes: the web page's JSON, a whole number without its .0, the name in JavaScript's characters
    assert looks.js_json({"a": 1.0, "b": [0.5, None, True], "c": "é\n"}) == '{"a":1,"b":[0.5,null,true],"c":"é\\n"}'
    assert looks.js_json("\ud83d") == '"\\ud83d"'
    code = looks.encode_preset("Neon ✨", {"overlay_font_scale": 110})
    assert base64.b64decode(code[5:]) == '{"name":"Neon ✨","settings":{"overlay_font_scale":110}}'.encode("utf-8")
    assert looks.decode_preset(code) == {"name": "Neon ✨", "settings": {"overlay_font_scale": 110}}
    raw = base64.b64encode(b'\xef\xbb\xbf' + ('{"name":"' + "x" * 39 + '😀","settings":{"overlay_font_scale":1.2e2}}').encode())
    assert looks.decode_preset(" \n" + raw.decode().rstrip("=") + "\t") == {"name": "x" * 39,
                                                                           "settings": {"overlay_font_scale": 120}}
    named = lambda name: base64.b64encode(json.dumps({"name": name, "settings": {"overlay_glow": 1}}).encode()).decode()
    assert looks.decode_preset(named(""))["name"] == looks.SHARED
    for bad in ("", "A2P1:", "A2P1:abc", "%%%", base64.b64encode(b"[1]").decode(), base64.b64encode(b"NaN").decode(),
                base64.b64encode(b'{"name":1,"settings":{}}').decode(),
                base64.b64encode(b'{"name":"a","settings":"x"}').decode(),
                base64.b64encode(b'{"name":"a","settings":["overlay_glow"]}').decode(),
                base64.b64encode(b'{"name":"a","settings":{"other":1}}').decode()):
        with pytest.raises(ValueError):
            looks.decode_preset(bad)
    assert looks.js_trim("\ufeff a \u3000") == "a" and looks.js_trim(None) == ""
    assert looks.js_units("a😀") == 3 and looks.js_slice("ab😀c", 3) == "ab" and looks.js_slice("ab😀c", 4) == "ab😀"


def test_the_image_failures_kept_as_the_web_page_keeps_them():
    image_health.retry()
    for n in range(image_health.LIMIT + 3):
        image_health.failed(f"https://assets.playnccdn.com/icon/{n}.png")
    image_health.failed("https://user:pw@metabot.gg/x.webp")                          # a credential in it: not kept
    image_health.failed("https://metabot.gg:8443/x.webp")
    report = image_health.report()
    assert len(report["failures"]) == image_health.LIMIT and report["evicted_resources"] == 3
    assert report["failures"][0]["host"] == "assets.playnccdn.com" and report["failures"][0]["skill_id"] is None
    assert report["scope"].startswith("This window's lifetime")
    image_health.retry()
    assert image_health.report()["failures"] == [] and image_health.report()["evicted_resources"] == 0


# ------------------------------------------------------------------ the window
def test_the_window_draws_settings_natively(qapp, home):
    window = MainWindow(None, "http://127.0.0.1:8765/", page="settings")
    assert isinstance(window.page("settings"), SettingsPage)
    assert window.pages.currentWidget() is window.page("settings")


def test_whats_new_once_after_an_update(qapp, home):
    app = FakeApp({("POST", "/api/patch-notes", "seen"): {"seen": "0.2.475"}})
    window = MainWindow(None, "http://127.0.0.1:8765/", page="settings")
    window.api = app
    window._notes_read("notes", {**NOTES, "show": False})                              # seen already: nothing shown
    assert getattr(window, "notes_dialog", None) is None
    window._notes_read("notes", NOTES)
    dialog = window.notes_dialog
    assert dialog.isVisible() and dialog.windowTitle() == "What's new in Aion 2 Calc 0.2.475"
    dialog.close_button.click()
    settle(lambda: app.sent("POST", "/api/patch-notes"))
    assert app.sent("POST", "/api/patch-notes") == [("POST", "/api/patch-notes", {"action": "seen"})]


def test_the_window_opens_at_the_text_size(monkeypatch):
    monkeypatch.delenv("QT_SCALE_FACTOR", raising=False)
    scale_text(FakeApp({("GET", "/api/ui", None): {"app_text_scale": 120}}))
    assert os.environ["QT_SCALE_FACTOR"] == "1.2"
    monkeypatch.setenv("QT_SCALE_FACTOR", "2")                                         # set by hand: left as it is
    scale_text(FakeApp({("GET", "/api/ui", None): {"app_text_scale": 80}}))
    assert os.environ["QT_SCALE_FACTOR"] == "2"
    monkeypatch.delenv("QT_SCALE_FACTOR")
    scale_text(FakeApp({("GET", "/api/ui", None): {"app_text_scale": 100}}))           # the size it ships with: none
    scale_text(FakeApp())                                                               # the app not answering: none
    assert "QT_SCALE_FACTOR" not in os.environ
    scale_text(FakeApp(), {"app_text_scale": 90})                                      # the settings already read
    assert os.environ["QT_SCALE_FACTOR"] == "0.9"


def test_the_window_opens_on_the_page_chosen(qapp, monkeypatch):
    from aion2calc.gui import i18n, interface, theme
    from aion2calc.gui import window as native_window
    # Settings → App & data → Page at launch; the page the address names wins (the tray's Settings)
    assert native_window.first_page("", {"app_default_page": "raid"}) == "raid"
    assert native_window.first_page("/settings", {"app_default_page": "raid"}) == "settings"
    assert native_window.first_page("", {"app_default_page": "account"}) == "meter"      # not one to open on
    assert native_window.first_page("", {}) == native_window.first_page("", {"app_default_page": None}) == "meter"
    assert native_window.ui_settings(FakeApp({("GET", "/api/ui", None): {"app_default_page": "news"}})) == {
        "app_default_page": "news"}
    assert native_window.ui_settings(FakeApp()) == {} and native_window.ui_settings(FakeApp({("GET", "/api/ui", None): ["x"]})) == {}
    # the window started on it, the settings read once
    opened, read = [], []

    class Window:
        def __init__(self, api, base, page, parent_process):
            opened.append((base, page))

        def show(self):
            pass

        def start(self):
            pass
    monkeypatch.setattr(native_window, "MainWindow", Window)
    monkeypatch.setattr(native_window, "ui_settings", lambda api: read.append(api.base) or {"app_default_page": "raid"})
    monkeypatch.setattr(native_window, "_follow_the_computer", lambda app: None)
    monkeypatch.setattr(interface, "_shared", interface._Shared())
    monkeypatch.setattr(interface, "connect", lambda api, old=None: None)
    monkeypatch.setattr(QApplication, "exec", lambda self: 0)
    monkeypatch.setattr(sys, "excepthook", sys.excepthook)                # the window's error hooks let go after
    monkeypatch.setattr(threading, "excepthook", threading.excepthook)
    try:
        assert native_window.main(["--url", "http://127.0.0.1:9/"]) == 0
        assert native_window.main(["--url", "http://127.0.0.1:9/#/settings"]) == 0
    finally:
        i18n.uninstall()
        theme.apply_look("dark")
    assert opened == [("http://127.0.0.1:9/", "raid"), ("http://127.0.0.1:9/", "settings")]
    assert read == ["http://127.0.0.1:9/"] * 2
