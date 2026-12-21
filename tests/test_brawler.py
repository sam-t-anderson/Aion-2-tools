"""The Brawler, the client's Fighter (0.2.390): out in Korea and Taiwan, and globally since Season 2 (16 December
2026). The meter, the logs, the character import and the class colours know it; the Korean training-dummy reference is
bundled; since 0.2.530 the calculator scores imported Brawlers on a kit of its own, without a class picker entry, as
metabot.gg tracks no Brawler players yet (docs/methodology.md, "The Brawler on Season 2"). The kit's tests are in
``test_brawler_kit``."""
import json
from pathlib import Path

import pytest

from aion2calc.combat import a2log, adapters, analyze
from aion2calc.meter.a2parser.lookup import class_key_of, job_from_roster, job_from_skill, skill_name
from aion2calc.meter.session import CombatSession
from aion2calc.sources import official

ROOT = Path(__file__).resolve().parents[1]
ASCENDING_RAMPAGE, CHAIN_FIST_RAMPAGE, FLURRY = 19150000, 19430000, 19010000


def test_the_game_names_it_the_fighter_and_every_part_keys_it_brawler():
    assert job_from_skill(ASCENDING_RAMPAGE) == job_from_skill(FLURRY) == "Fighter"
    # the official Taiwanese pcData: 45-48 are the Brawler's light/dark, male/female; 37-44 are no class
    assert [job_from_roster(code) for code in (36, 44, 45, 48, 49)] == ["Chanter", None, "Fighter", "Fighter", None]
    assert class_key_of("Fighter") == "brawler" and class_key_of("Elementalist") == "spiritmaster"
    assert class_key_of("Chanter") == "chanter" and class_key_of(None) is None and class_key_of("") is None
    assert CombatSession._actor(7, "Someone", "Fighter")["class"] == "brawler"
    assert official.CLASS_KEYS["Fighter"] == "brawler" and official.search_class(46) == "brawler"
    assert [a2log.class_key(c) for c in ("Fighter", "fighter", "brawler", "Elementalist", "bard")] == \
        ["brawler", "brawler", "brawler", "spiritmaster", None]


def test_a_recorded_brawler_keeps_its_class_through_the_log():
    """The meter wrote the game's own job name, and a log dropped "Fighter" as no class."""
    from aion2calc.meter import Meter, replay_source
    meter = Meter()
    for event in replay_source(ROOT / "aion2calc" / "meter" / "demo_session.jsonl"):
        meter.add(event)
    doc = meter.to_a2log(title="Demo")
    doc["players"][0]["class"] = "Fighter"
    assert a2log.validate(doc)["players"][0]["class"] == "brawler"


def test_an_imported_brawler_is_scored_with_a_note_and_stays_out_of_the_class_picker():
    from aion2calc.app.server import Handler
    from aion2calc.sources.character import from_profile
    imp = from_profile({"profile": {"className": "Fighter", "characterName": "Tester", "characterLevel": 45}})
    assert imp.cls == "brawler" and any("No global Brawler fight" in w for w in imp.warnings)
    sent = []
    handler = Handler.__new__(Handler)                # the class picker's list, without a server
    handler._json = sent.append
    handler.route_get("/api/classes", {})
    assert "cleric" in sent[0] and "brawler" not in sent[0]
    catalog = json.loads((ROOT / "aion2calc" / "app" / "static" / "build-catalog.json").read_text(encoding="utf-8"))
    assert "brawler" not in catalog["classes"]                    # no planner drafts without a typical build


def test_the_korean_reference_is_bundled_and_a_brawler_log_compares_with_it():
    ref = json.loads((ROOT / "aion2calc" / "data" / "kr" / "a2dil" / "brawler.json").read_text(encoding="utf-8"))
    assert ref["class"] == "brawler" and ref["records"] == 10
    shares = {v["code"]: v["mean_share"] for v in ref["skills"].values() if v["code"]}
    assert shares[ASCENDING_RAMPAGE] > 0.1 and shares[CHAIN_FIST_RAMPAGE] > 0.1      # the Rampage variants lead
    assert sum(v["mean_share"] for v in ref["skills"].values()) == pytest.approx(1.0, abs=0.01)
    # a log with no class named is a Brawler's by its skills' prefix, and is named in English by the meter's catalog
    enc = adapters.normalize({"meta": {"duration": 10.0},
                              "hits": [{"t": i, "skill_id": ASCENDING_RAMPAGE if i % 2 else CHAIN_FIST_RAMPAGE,
                                        "skill": "승천타[폭주]", "damage": 1000.0} for i in range(10)]})
    assert enc["meta"]["class"] == "brawler"
    assert {h["skill"] for h in enc["hits"]} == {skill_name(ASCENDING_RAMPAGE), skill_name(CHAIN_FIST_RAMPAGE)}
    rows = {r["skill"]: r for r in analyze.vs_top(enc)["rows"]}
    top = rows[skill_name(ASCENDING_RAMPAGE)]
    assert top["share"] == pytest.approx(0.5) and top["top_share"] == pytest.approx(shares[ASCENDING_RAMPAGE])


def test_a_refresh_reads_the_brawler_with_the_eight_and_skips_an_upcoming_class(monkeypatch, tmp_path):
    from aion2calc.scrape import a2dil, metabot, refresh
    from aion2calc.scrape.http import NotFound
    read = []
    monkeypatch.setattr(metabot, "class_data", lambda cls, fresh=False: read.append(cls) or {"class": cls, "skills": []})
    monkeypatch.setattr(refresh, "DATA", tmp_path)
    refresh.refresh(skip_kr=True)
    assert read == metabot.CLASSES + ["brawler"] and metabot.UPCOMING == []
    assert json.loads((tmp_path / "global" / "classes" / "brawler.json").read_text(encoding="utf-8"))["season"] == 2

    def missing(cls, fresh=False):
        raise NotFound(f"404 for {cls}")
    monkeypatch.setattr(metabot, "class_data", missing)
    monkeypatch.setattr(metabot, "UPCOMING", ["brawler"])       # a class metabot.gg has no page for yet is skipped
    monkeypatch.setattr(a2dil, "class_summary", lambda cls: {"class": cls, "records": 0, "skills": {}, "raw": []})
    (tmp_path / "global" / "classes" / "brawler.json").unlink()
    refresh.refresh(only="brawler")
    assert not (tmp_path / "global" / "classes" / "brawler.json").exists()
    assert json.loads((tmp_path / "kr" / "a2dil" / "brawler.json").read_text(encoding="utf-8"))["class"] == "brawler"
    with pytest.raises(NotFound):                    # a released class missing from metabot is still an error
        refresh.refresh(only="chanter", skip_kr=True)


def test_the_brawler_joins_the_planner_once_the_sync_brings_its_top_players(tmp_path, monkeypatch):
    """Until 0.2.551 the Brawler stayed out of the class picker and the typical-build comparison whatever its data said.
    Now its data decides: with top players' picks and the median loadout the launch sync makes from them, it plans,
    and an imported Brawler's note no longer says it has no typical build to compare with."""
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path))
    from aion2calc.app.server import Handler
    from aion2calc.kit.base import ClassData, clear_caches
    from aion2calc.loadouts import make_loadout
    from aion2calc.paths import PKG_DATA, write_user_json
    from aion2calc.scenarios import has_typical_build, import_only, typical_build
    from aion2calc.sources.character import from_profile

    def classes():
        sent = []
        handler = Handler.__new__(Handler)
        handler._json = sent.append
        handler.route_get("/api/classes", {})
        return sent[0]

    clear_caches()
    try:
        assert import_only("brawler") and not import_only("cleric") and "brawler" not in classes()
        raw = json.loads((PKG_DATA / "global" / "classes" / "brawler.json").read_text(encoding="utf-8"))
        raw["top_players"] = {"tracked": 120.0, "skills": {"Chain Fist": {"avg_level": 18.0},
                                                         "Exploding Fist": {"avg_level": 20.0}},
                              "passives": {}, "stigmas": {"Ferocity": {"pick": 100.0, "avg_level": 15.0},
                                                          "Phantom": {"pick": 100.0, "avg_level": 12.0}}}
        write_user_json(raw, "global", "classes", "brawler.json")
        clear_caches()
        assert has_typical_build("brawler") and import_only("brawler")      # the sync hasn't made its loadout yet
        make_loadout("brawler", user=True)
        assert not import_only("brawler") and "brawler" in classes()
        build = typical_build("brawler")
        assert {ClassData("brawler").skills[sid]["name"] for sid in build.stigmas} == {"Ferocity", "Phantom"}
        imp = from_profile({"profile": {"className": "Fighter", "characterName": "Tester", "characterLevel": 45}})
        note = next(w for w in imp.warnings if "No global Brawler fight" in w)
        assert "no typical top build" not in note
    finally:
        clear_caches()
