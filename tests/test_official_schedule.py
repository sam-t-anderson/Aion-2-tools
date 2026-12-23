"""The bundled event schedule against the official update notes (0.2.554).

Korea and Taiwan's update notes of 11 November 2026 removed the Siege Bosses that followed the Artifact Siege
(Executors Kaira, Argo and Tamasa in the lower layer; Dramos, Dukar and Malaka in the middle one), moved the siege to
Guardian General Nahma's time on its same days (Wednesday and Saturday), and cut Watcher Kaira's lower-layer spawns to
01:00, 09:00, 13:00 and 21:00 (from every four hours from 01:00). The notes of 23 December move the siege and Nahma,
on the same days, from 22:00 (Korea's three groups 22:00, 22:30 and 23:00) to 21:20 (Korea 21:20, 21:40 and 22:00;
0.2.562). The Global notes of 4 November keep the siege on Thursdays and
Saturdays at 21:00 with its bosses at 21:30."""
import datetime as dt
import json
import os

from aion2calc.gui import events, timers

STATIC = os.path.join(os.path.dirname(__file__), "..", "aion2calc", "app", "static")
CATALOG = json.load(open(os.path.join(STATIC, "event-schedules.json"), encoding="utf-8"))
FIELD = json.load(open(os.path.join(STATIC, "field-bosses.json"), encoding="utf-8"))
NOW = dt.datetime(2026, 12, 21, 12, tzinfo=dt.timezone.utc).timestamp() * 1000      # a Monday


def _ids(region, group=""):
    return [event["id"] for event, _zone in events.resolve_events(CATALOG, region, group)]


def _utc(*args):
    return dt.datetime(*args, tzinfo=dt.timezone.utc).timestamp() * 1000


def test_korea_and_taiwan_have_no_siege_bosses_and_the_global_servers_keep_them():
    for group in ("", "1", "2", "3"):
        assert "siege-bosses" not in _ids("kr", group) and "siege-bosses" not in _ids("tw", group)
    assert "siege-bosses" not in [item["event"]["id"] for item in timers.prepare(CATALOG, "kr", "2", NOW)]
    assert "siege-bosses" not in [item["event"]["id"] for item in timers.prepare(CATALOG, "tw", "", NOW)]
    for region in ("na-east", "na-west", "eu", "sa", "asia"):
        assert "siege-bosses" in _ids(region)
    bosses = {e["id"]: e for e in CATALOG["events"]}["siege-bosses"]
    assert (bosses["days"], bosses["hours"], bosses["minute"]) == ([4, 6], [21], 30)    # Global, 4 November


def test_the_siege_starts_at_nahmas_time():
    kr = CATALOG["overrides"]["kr"]
    assert kr["siege"]["days"] == [3, 6]                                             # Wednesday and Saturday
    assert kr["siege"]["group_times"] == kr["nahma"]["group_times"] == ["21:20", "21:40", "22:00"]
    for group, hour, minute in (("1", 21, 20), ("2", 21, 40), ("3", 22, 0)):
        siege = next(item for item in timers.prepare(CATALOG, "kr", group, NOW) if item["event"]["id"] == "siege")
        # Wednesday 23 December, Korean time (UTC+9)
        assert _utc(2026, 12, 23, hour - 9, minute) in siege["times"]
        nahma = next(item for item in timers.prepare(CATALOG, "kr", group, NOW) if item["event"]["id"] == "nahma")
        assert _utc(2026, 12, 25, hour - 9, minute) in nahma["times"]                # Friday 25 December
    siege = next(item for item in timers.prepare(CATALOG, "tw", "", NOW) if item["event"]["id"] == "siege")
    assert timers.schedule_line(siege, "") == "Wed, Sat · 21:20 · Asia/Taipei"
    assert _utc(2026, 12, 23, 13, 20) in siege["times"]                             # 21:20 in Taipei (UTC+8)
    nahma = next(item for item in timers.prepare(CATALOG, "tw", "", NOW) if item["event"]["id"] == "nahma")
    assert timers.schedule_line(nahma, "") == "Sun, Fri · 21:20 · Asia/Taipei"        # the days are the notes' too


def test_watcher_kaira_spawns_four_times_a_day_in_korea_and_taiwan():
    for region, offset in (("kr", 9), ("tw", 8)):
        kaira = next(item for item in timers.prepare(CATALOG, region, "1", NOW) if item["event"]["id"] == "kaira")
        assert kaira["event"]["hours"] == [1, 9, 13, 21]
        day = [t for t in kaira["times"] if _utc(2026, 12, 22, -offset + 24) > t >= _utc(2026, 12, 22) - offset * 3600_000]
        assert len(day) == 4
    assert {e["id"]: e for e in CATALOG["events"]}["kaira"]["hours"] == [1, 4, 7, 10, 13, 16, 19, 22]   # Global, unchanged


def test_the_schedule_names_its_official_sources_and_is_checked():
    sources = {(s["region"], event): s for s in CATALOG["official_sources"] for event in s["covers"]}
    korea, taiwan = "https://aion2.plaync.com/ko-kr/board/update/view?articleId=", "https://tw.ncsoft.com/aion2/board/update/view?articleId="
    for event, date, kr, tw in (("kaira", "2026-11-11", "6af370b8", "6af393e0"), ("siege", "2026-12-23", "6b2acfb8", "6b2af9b1"),
                                ("nahma", "2026-12-23", "6b2acfb8", "6b2af9b1")):
        assert sources[("kr", event)]["url"].startswith(korea + kr) and sources[("kr", event)]["date"] == date
        assert sources[("tw", event)]["url"].startswith(taiwan + tw) and sources[("tw", event)]["date"] == date
    assert sources[("global", "siege")]["date"] == "2026-11-04"
    assert CATALOG["checked_at"] == "2026-12-23" and CATALOG["review_after"] > CATALOG["checked_at"]
    assert "their official update notes of 11 November and 23 December 2026" in CATALOG["note"]


def test_the_field_boss_schedules_stay_global_and_fit_the_fera_bot():
    """The Fera Discord bot (Global servers only) shows a scheduled boss's text as its timing, cut at 120 characters
    (``gamedata.parse``). 0.2.554 added Korea's and Taiwan's times there, which ran past the cut and don't apply to
    Global servers; those regions' times are on the Timers page's cards instead (0.2.556)."""
    for boss in FIELD["bosses"]:
        if boss["faction"] == "abyss" or boss.get("respawn_minutes") is None:
            assert boss["schedule"].startswith("Global: ") and len(boss["schedule"]) <= 120, boss["name"]
            assert "Korea" not in boss["schedule"] and "Taiwan" not in boss["schedule"], boss["name"]
    by = {(b["name"], b["faction"]): b for b in FIELD["bosses"]}
    for name in ("Executor Tamasa", "Executor Argo", "Executor Kaira"):
        assert by[(name, "abyss")]["schedule"].startswith("Global: Thu and Sat 21:30 server time")


def test_argo_the_spirit_king_is_a_global_card_at_half_past_ten():
    """The Global notes of 4 November: Argo, the Spirit King spawns daily at 10:30 and 22:30 server time (0.2.555).
    Korea's and Taiwan's notes give no time for him, so the card is Global only; it counts down to the spawn and,
    with no window in the notes, never shows him as up."""
    for region in ("na-east", "na-west", "eu", "sa", "asia"):
        assert "argo" in _ids(region)
    for region in ("kr", "tw"):
        assert "argo" not in _ids(region, "1")
        assert "argo" not in [item["event"]["id"] for item in timers.prepare(CATALOG, region, "1", NOW)]
    argo = next(item for item in timers.prepare(CATALOG, "eu", "", NOW) if item["event"]["id"] == "argo")
    assert timers.schedule_line(argo, "") == "Daily · 10:30, 22:30 · Europe/Berlin"
    assert _utc(2026, 12, 22, 9, 30) in argo["times"] and _utc(2026, 12, 22, 21, 30) in argo["times"]   # CET is UTC+1
    assert argo["event"]["duration_minutes"] == 0
    (state,) = [s for s in events.upcoming(CATALOG, "eu", "", _utc(2026, 12, 22, 9, 31)) if s["id"] == "argo"]
    assert not state["active"] and state["next"] == _utc(2026, 12, 22, 21, 30)
    assert "argo" in {s["region"]: s for s in CATALOG["official_sources"]}["global"]["covers"]


def test_an_event_limited_to_some_regions_is_left_out_of_the_others():
    catalog = {"version": 1, "regions": [{"id": "a", "timezone": "UTC"}, {"id": "b", "timezone": "UTC"}],
               "overrides": {}, "events": [{"id": "x", "name": "X", "hours": [1], "minute": 0, "duration_minutes": 5,
                                            "regions": ["a"]},
                                           {"id": "y", "name": "Y", "hours": [2], "minute": 0, "duration_minutes": 5}]}
    assert [e["id"] for e, _ in events.resolve_events(catalog, "a", "")] == ["x", "y"]
    assert [e["id"] for e, _ in events.resolve_events(catalog, "b", "")] == ["y"]
    assert [item["event"]["id"] for item in timers.prepare(catalog, "b", "", NOW)] == ["y"]


def test_koreas_group_picker_names_each_groups_time():
    assert [timers.group_label(CATALOG, n) for n in ("1", "2", "3")] == [
        "Group 1 · 21:20", "Group 2 · 21:40", "Group 3 · 22:00"]
    assert timers.group_label({"overrides": {}}, "2") == "Group 2"


def test_a_card_from_official_notes_says_so():
    def note(region, event_id, group="1"):
        item = next(i for i in timers.prepare(CATALOG, region, group, NOW) if i["event"]["id"] == event_id)
        return timers.forecast_note(item["event"])
    for region, event_id in (("eu", "siege"), ("eu", "siege-bosses"), ("eu", "argo"), ("kr", "siege"), ("kr", "nahma"),
                             ("kr", "kaira"), ("tw", "siege"), ("tw", "nahma"), ("tw", "kaira")):
        assert note(region, event_id) == "Official schedule — not live status.", (region, event_id)
    for region, event_id in (("eu", "kaira"), ("eu", "nahma"), ("eu", "festival"), ("tw", "festival")):
        assert note(region, event_id) == "Community forecast — not live status.", (region, event_id)
    assert note("eu", "rift").startswith("Conflicting community reports")
