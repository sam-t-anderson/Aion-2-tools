"""Abyssal Forge: Ludra on Easy, Normal and Hard (0.2.570): three instances with their own NPC codes.

The community catalog has Normal's alone, so a Hard run was recorded as "Combat 1", "Combat 2" and so on, with no boss,
dungeon or raid type. ``npc_additions.json`` adds the other two as the same NPCs under their own codes."""
import json
import pathlib

import pytest

from aion2calc.combat import catalog
from aion2calc.meter.a2parser import lookup
from aion2calc.meter.a2parser.engine import MeterEngine
from aion2calc.meter.a2parser.lookup import dungeon_final_bosses, npc_info, supplement_dungeon
from aion2calc.meter.a2parser.models import DamageEvent
from aion2calc.meter.context import classify
from aion2calc.meter.enrage import enrage_timer
from aion2calc.meter.session import CombatSession

DATA = pathlib.Path(lookup.__file__).parent / "data"
#: Each difficulty's instance and its bosses: Isolation Specialist Rahu, Abyssal Wings Ketu, the Central Abyss Fusion
#: Reactor and Eternal Ludra.
RAID = {"easy": (600081, (2301030, 2301031, 2301032, 2301038)),
        "normal": (600082, (2301006, 2301007, 2301008, 2301014)),
        "hard": (600083, (2300282, 2300283, 2300284, 2300290))}


@pytest.mark.parametrize("difficulty", RAID)
def test_every_difficulty_is_the_raid_with_its_own_bosses(difficulty):
    instance, bosses = RAID[difficulty]
    assert [npc_info(code)["name"] for code in bosses] == [
        "Isolation Specialist Rahu", "Abyssal Wings Ketu", "Central Abyss Fusion Reactor", "Eternal Ludra"]
    for code, normal in zip(bosses, RAID["normal"][1]):
        info = npc_info(code)
        assert info["isBoss"] is True and info["dungeonId"] == instance and info["icon"] == npc_info(normal)["icon"]
        got = classify(instance, instance, False, [{"id": "e", "kind": "enemy", "mob_code": code}])
        assert (got["zone"], got["encounter_type"], got["difficulty"]) == ("Abyssal Forge: Ludra", "sanctuary", difficulty)
        assert got["classification"]["status"] == "catalog_match" and not got["classification"]["conflicts"]
    assert dungeon_final_bosses(instance) == frozenset({bosses[-1]})


def test_killing_hard_ludra_completes_the_run_and_an_earlier_boss_does_not():
    instance, bosses = RAID["hard"]
    for code, complete in ((bosses[1], False), (bosses[-1], True)):
        session, engine = CombatSession(), MeterEngine()
        session.pvp = False
        engine.map_id = engine.dungeon_id = instance
        engine.last_zone_reset_ms, engine.local_player_id = None, 5001
        engine.names, engine.roster = {5001: "Me"}, {"Me": {}}
        engine.spawn_info = {9001: {"mobCode": code}}
        engine.telemetry = [{"entity": 9001, "kind": "hp", "current": 500, "max": 1000, "timestamp_ms": 101000},
                            {"entity": 9001, "kind": "death", "timestamp_ms": 105000}]
        hits = [DamageEvent(actor_id=5001, target_id=9001, skill_code=15210000, damage=500, timestamp_ms=t) for t in (100000, 104000)]
        session.observe(engine, hits, timestamp_ms=105000)
        assert bool(session.runs[session.run].get("complete")) is complete


def test_normal_and_hard_have_the_ten_minute_frenzy_timer_and_easy_none():
    timers = {difficulty: enrage_timer(bosses[-1]) for difficulty, (_, bosses) in RAID.items()}
    assert timers["easy"] is None                                  # removed by the 16 December 2026 update
    assert timers["normal"]["enrage_s"] == timers["hard"]["enrage_s"] == 600
    assert all(enrage_timer(code) is None for _, bosses in RAID.values() for code in bosses[:-1])


def test_the_raids_other_npcs_are_named_and_are_no_bosses():
    for code in (2300277, 2301025):
        assert npc_info(code)["name"] == "Ludra Follower Drakan" and not npc_info(code)["isBoss"]
        assert not any(npc_info(code).get(key) for key in ("dungeonId", "tier", "supplement"))
    # every language the catalog has names Hard's Ludra as it does Normal's
    for path in sorted((DATA / "i18n" / "npcs").glob("*.json")):
        assert npc_info(2300290, path.stem)["name"] == npc_info(2301014, path.stem)["name"], path.stem


def test_the_additions_leave_the_catalog_as_its_source_published_it():
    added = lookup._npc_additions()
    raw = lookup.catalog_table("npcs", "en")
    assert len(added) == 48 and "2300290" not in raw and "tier" not in raw["2301014"]
    for code, row in added.items():
        assert set(row) <= {"like", "dungeonId", "tier"} and (str(row["like"]) in raw if "like" in row else code in raw)
    assert catalog.source()["english_tables_match_source"] is True


def test_a_catalog_that_gains_a_row_replaces_the_added_one(monkeypatch):
    rows = {"1": {"name": "Ludra", "isBoss": True, "dungeonId": 10, "tier": "Normal"}, "2": {"name": "Ludra the Second", "dungeonId": 30}}
    monkeypatch.setattr(lookup, "catalog_table", lambda category, locale: rows if category == "npcs" else {})
    monkeypatch.setattr(lookup, "_npc_additions", lambda: {
        "2": {"like": 1, "dungeonId": 20, "tier": "Hard"}, "3": {"like": 1, "dungeonId": 20, "tier": "Hard"}, "4": {"like": 9}})
    merged = lookup._table.__wrapped__("npcs", "en")
    assert merged["2"] == {"name": "Ludra the Second", "isBoss": True, "dungeonId": 30, "tier": "Hard"}
    assert merged["3"] == {"name": "Ludra", "isBoss": True, "dungeonId": 20, "tier": "Hard"}
    assert "4" not in merged and rows["2"] == {"name": "Ludra the Second", "dungeonId": 30}   # no name, no row; the source untouched


def test_the_name_lists_dungeon_rows_keep_what_the_recordings_show():
    """DBAion2's table of 30 December 2026 files other dungeons' ids under Krao Cave; only Ludra's two rows come from it."""
    assert supplement_dungeon(610010)["name"] == "Submerged Life Temple"
    assert supplement_dungeon(610020)["name"] == "Mirror of Scarlet Desire"
    assert lookup.dungeon_label(600081)["difficulty_name"] == "Exploration"
    assert lookup.dungeon_label(600083)["difficulty_name"] == "Conquest [Hard]"
    doc = json.loads((DATA / "catalog-supplement.json").read_text(encoding="utf-8"))
    assert not {"610014", "610051"} & doc["dungeons"].keys()
    assert npc_info(2680060)["name"] == "High Commander Nahid"     # a name the refreshed NPC list brought
