"""Season 2's dungeons (the 16 December 2026 update, 0.2.517).

Cradle of Nihility (an Expedition: Exploration, Normal and Hard) and Submerged Life Temple (Transcendence) came with
Season 2. The final-boss table took each one's highest boss code for its last boss, Solemn Valkan and Singing Ellyde,
but the party fights both before Afflicted Bakarma and Submerged Emon: a run ended a boss early, and the last boss
started a run of its own. The order is the one public run's (Cradle of Nihility on Hard) and metabot.gg's dungeon
pages', read from the game client. The patch notes give the Frenzy timers: Cradle of Nihility 5 min on Normal and
4 min on Hard, Submerged Life Temple 5 min on every stage, and none any more for Ludra on Easy.
"""
import pytest

from aion2calc.meter.a2parser.engine import MeterEngine
from aion2calc.meter.a2parser.lookup import dungeon_final_bosses, npc_info
from aion2calc.meter.a2parser.models import DamageEvent
from aion2calc.meter.enrage import enrage_timer
from aion2calc.meter.session import CombatSession

#: tier -> its bosses' codes in the order the party fights them, the final boss last
CRADLE = {600121: (2301302, 2301303, 2301301),       # Multiverse Veltiras, Solemn Valkan, Afflicted Bakarma
          600122: (2311302, 2311303, 2311301),
          600123: (2321302, 2321303, 2321301)}
TEMPLE = {610010: (2301502, 2301503, 2301501),       # Deep Sea Pydeon, Singing Ellyde, Submerged Emon
          610011: (2300001, 2300002, 2300000),
          610012: (2300016, 2300017, 2300015),
          610013: (2300031, 2300032, 2300030)}
PATCH_NOTES = "6b224500b91033e0fd9468f2"
ME = 5001


@pytest.mark.parametrize("dungeon, order", list(CRADLE.items()) + list(TEMPLE.items()))
def test_the_boss_fought_last_is_the_final_boss(dungeon, order):
    assert dungeon_final_bosses(dungeon) == frozenset({order[-1]})
    for code in order:
        assert npc_info(code).get("isBoss") is True and npc_info(code).get("dungeonId") == dungeon
    assert {npc_info(code)["name"] for code in order[-1:]} <= {"Afflicted Bakarma", "Submerged Emon"}


def _hit(target, t):
    return DamageEvent(actor_id=ME, target_id=target, skill_code=15210000, damage=500_000, timestamp_ms=t)


@pytest.mark.parametrize("dungeon", [600123, 610013])
def test_a_run_ends_at_the_last_boss_not_at_the_highest_code(dungeon):
    """Cradle of Nihility on Hard in the order of the one public run (Multiverse Veltiras, Solemn Valkan, Afflicted
    Bakarma), and Submerged Life Temple in metabot.gg's (Deep Sea Pydeon, Singing Ellyde, Submerged Emon). Until 0.2.517
    the run ended at the second boss's death, and the last boss's pulls made a run of their own."""
    order = {**CRADLE, **TEMPLE}[dungeon]
    s = CombatSession()
    s.pvp = False
    engine = MeterEngine()
    engine.map_id = engine.dungeon_id = dungeon
    engine.last_zone_reset_ms = None
    engine.local_player_id = ME
    engine.names = {ME: "Me"}
    engine.roster = {"Me": {}}
    first = s.run
    engine.spawn_info = {9001 + i: {"mobCode": code} for i, code in enumerate(order)}
    for i, start in enumerate((100_000, 400_000, 900_000)):
        entity = 9001 + i
        engine.telemetry = [{"entity": entity, "kind": "hp", "current": 500, "max": 1000, "timestamp_ms": start + 1_000},
                            {"entity": entity, "kind": "death", "timestamp_ms": start + 80_000}]
        s.observe(engine, [_hit(entity, start), _hit(entity, start + 79_000)], timestamp_ms=start + 80_000)
        run = s.runs[s.run]
        if i < 2:
            assert not run.get("complete") and run.get("end_reason") != "configured_final_boss_death", order[i]
    assert run.get("end_reason") == "configured_final_boss_death"
    assert run.get("recorded_final_boss") == order[-1] and run.get("complete") is True
    assert s.run == first and list(s.runs) == [first]                           # one run, from the first boss to the last


def test_the_frenzy_timers_are_the_patch_notes():
    normal, hard = enrage_timer(CRADLE[600122][-1]), enrage_timer(CRADLE[600123][-1])
    assert (normal["enrage_s"], hard["enrage_s"]) == (300, 240)                  # 5 min on Normal, 4 min on Hard
    assert enrage_timer(CRADLE[600121][-1]) is None                              # Exploration has none
    temple = [enrage_timer(order[-1]) for order in TEMPLE.values()]
    assert [t["enrage_s"] for t in temple] == [300] * 4 and {t["boss"] for t in temple} == {"Submerged Emon"}
    for timer in [normal, hard] + temple:
        assert timer["confidence"] == "high (source)" and PATCH_NOTES in timer["source"]
    for order in list(CRADLE.values()) + list(TEMPLE.values()):
        assert all(enrage_timer(code) is None for code in order[:-1])            # the bosses before the last: none
    ludra = enrage_timer(2301014)
    assert ludra["enrage_s"] == 600 and "no Frenzy timer" in ludra["note"] and enrage_timer(2301038) is None   # Easy
