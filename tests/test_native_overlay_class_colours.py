"""The overlay draws each class in the colour chosen for it in Settings (0.2.566), and a colour chosen for one class or
one text leaves the others as they were.

The native overlay read none of the class colours until then: its bars kept the built-in tints whatever was chosen, where
the web overlay's (``barColor``) took them. Off screen, on the browser tests' meter answers.
"""
import json
import os
import shutil
import subprocess
import sys

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6")

from PySide6.QtCore import QCoreApplication, QEvent  # noqa: E402
from PySide6.QtGui import QColor  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from aion2calc.gui import arena, combat_records as cr, combat_review as cw, theme  # noqa: E402
from aion2calc.gui.overlay import MeterOverlay, _key, panel_reading  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "browser"))
from test_browser_overlay_look import fight  # noqa: E402

STATIC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "aion2calc", "app", "static")


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def _windows_closed():
    yield
    app = QApplication.instance()
    if app is None:
        return
    for widget in app.topLevelWidgets():
        widget.close()
        widget.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    QCoreApplication.processEvents()


def _overlay(**ui):
    window = MeterOverlay()
    window.apply_ui({"overlay_width": 340, **ui})
    window.apply_meter(fight())                    # a sorcerer, a ranger and a cleric
    return window


def _bars(window):
    return [row.color.name() for row in window.rows if not row.isHidden()]


TINTS = [theme.CLASS_COLORS[cls] for cls in ("sorcerer", "ranger", "cleric")]


def test_the_bars_take_the_class_colours_chosen(qapp):
    window = _overlay()
    assert _bars(window) == TINTS                                             # none chosen: the overlay's own tints
    # one class chosen while the overlay is open: its bar alone changes, at the next look at the settings
    window.apply_ui({"overlay_width": 340, "combat_colors": {"enabled": True, "colors": {"ranger": "#FF00AA"}}})
    assert _bars(window) == [TINTS[0], "#ff00aa", TINTS[2]]
    # drawn so, not only noted: the row's left end is the colour chosen, not the tint
    row = [r for r in window.rows if not r.isHidden()][1]
    row.set_live(row.rate, 1.0)
    chosen, tint = QColor("#ff00aa"), QColor(TINTS[1])
    seen = row.grab().toImage().pixelColor(row.width() // 2, row.height() - 5)
    assert abs(seen.hue() - chosen.hue()) < 12 < abs(seen.hue() - tint.hue())
    # a palette: every class its colour; class colours off: gold for all, as in the review; Reset: the tints again
    window.apply_ui({"overlay_width": 340, "combat_colors": {"enabled": True, "colors": dict(cw.PALETTES["Vivid"])}})
    assert _bars(window) == [cw.PALETTES["Vivid"][cls] for cls in ("sorcerer", "ranger", "cleric")]
    window.apply_ui({"overlay_width": 340, "combat_colors": {"enabled": False, "colors": {"ranger": "#ff00aa"}}})
    assert _bars(window) == [cr.GOLD] * 3
    window.apply_ui({"overlay_width": 340, "combat_colors": {}})
    assert _bars(window) == TINTS


def test_the_player_panel_and_the_versus_graph_take_them_too(qapp):
    colours = {"enabled": True, "colors": {"sorcerer": "#ff00aa"}}
    snap = fight()["snapshot"]
    player = snap["players"][0]
    assert panel_reading(snap, player, [], None, "x", False, colours)["color"] == "#ff00aa"
    assert panel_reading(snap, player, [], None, "x", False)["color"] == TINTS[0]
    window = _overlay(combat_colors=colours, overlay_dps_graph=True)
    drawn = []
    window.panel.set_spark = lambda points, colour: drawn.append(colour)
    window.open_detail(_key(player))
    window.apply_meter(fight())
    assert drawn and set(drawn) == {"#ff00aa"}                                # its DPS trend under the skills
    match = {"kind": "solitude", "you": "a", "opponent": "b", "fighters": [
        {"key": "a", "name": "Testme", "class": "Sorcerer", "self": True, "dps": 5, "dtps": 4, "hps": 0},
        {"key": "b", "name": "Testfoe", "class": "Cleric", "dps": 4, "dtps": 5, "hps": 1}]}
    tugs = [item for item in arena.body(match, [], lambda _p: False, "versus", "dps", False, colours) if item[0] == "tug"]
    assert tugs and all(item[4:] == ("#ff00aa", TINTS[2]) for item in tugs)


def test_a_colour_that_is_none_leaves_the_tint(qapp):
    for bad in ("red", "#12345", 7, None, ["#112233"]):
        assert theme.class_color("Ranger", {"colors": {"ranger": bad}}) == TINTS[1]
    for none in (None, [], "x", {"colors": None}, {"colors": []}):
        assert theme.class_color("ranger", none) == TINTS[1]
    assert theme.class_color("", {"enabled": True}) == theme.FALLBACK_CLASS_COLOR


#: Preferences and the choices in them: a save of one class; an older version's, which kept all nine whenever one
#: changed; a palette's, one of whose colours is the review's own; the review's own whole.
CHOICES = [
    ({"colors": {"cleric": "#FFFFFF"}}, {"cleric": "#ffffff"}),
    ({"enabled": True, "colors": {**cr.CLASS_COLOURS, "ranger": "#123456"}}, {"ranger": "#123456"}),
    ({"enabled": True, "colors": dict(cw.PALETTES["High contrast"])}, cw.PALETTES["High contrast"]),
    ({"enabled": True, "colors": dict(cr.CLASS_COLOURS)}, {}),
    ({"colors": {"ranger": "red", "monk": "#123456"}}, {}),
    ({}, {}),
]


@pytest.mark.parametrize("preference, chosen", CHOICES)
def test_what_was_chosen_in_a_saved_preference(preference, chosen):
    assert theme.chosen_class_colors(preference) == chosen


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_the_web_pages_read_the_same_choices():
    script = ("const kept={};global.window=global;global.localStorage={getItem:k=>kept[k]??null,setItem(){},removeItem(){}};"
              "global.document={addEventListener(){},querySelector:()=>null,createElement:()=>({})};"
              f"require({json.dumps(os.path.join(STATIC, 'combat-review.js'))});"
              f"console.log(JSON.stringify({json.dumps([p for p, _c in CHOICES])}.map(p=>A2CombatReview.chosenColors(p))))")
    out = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    assert json.loads(out.stdout) == [chosen for _p, chosen in CHOICES]


def _contrast(a: str, b: str) -> float:
    """WCAG 2's contrast ratio of two colours."""
    def light(colour):
        channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    high, low = sorted((light(a), light(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def test_selected_tabs_and_main_buttons_follow_the_accent():
    """They were gold whatever accent was chosen; each accent now has its own, legible in both themes."""
    seen = set()
    for shown in ("dark", "light"):
        for accent in theme.ACCENTS:
            c = theme.palette(shown, accent)
            seen.add((accent, c["on_a"], c["on_b"], c["primary_a"], c["primary_b"], c["primary_fg"]))
            assert min(_contrast("#10131a", c["on_a"]), _contrast("#10131a", c["on_b"])) >= 4.5, accent
            assert min(_contrast(c["primary_fg"], c["primary_a"]), _contrast(c["primary_fg"], c["primary_b"])) >= 4.5, accent
    assert len(seen) == len(theme.ACCENTS) and len({fills[1:] for fills in seen}) == len(theme.ACCENTS)
    before = dict(theme.LOOK)
    try:
        theme.apply_look("dark", "azure")
        from aion2calc.gui.settings_page import STYLE
        azure = theme.palette("dark", "azure")
        assert azure["primary_a"] in theme.primary_button() and azure["on_a"] in str(STYLE)
        assert "#ecd79f" not in str(STYLE)
    finally:
        theme.apply_look(before["theme"], before["accent"])
