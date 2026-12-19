"""metabot.gg refused the app's page requests from 12 November 2026 (0.2.516).

The downloader (``scrape.http.fetch``) called itself Chrome, and since 12 November metabot.gg has answered a page request
that does, from a program, with HTTP 403: the launch sync read no class data, items or titles, and the asset refresh no
class pages. Every page request now names the app.

What the sync reads again is the game as it is since the 16 December update, Season 2, which the kits do not read yet
(the Assassin's stops with an error on it). So the sync keeps the class data a player has for a class whose kit reads
the data from before Season 2, and leaves out a class the calculator does not model: the Brawler, whose page metabot.gg
lists since December.
"""
import json
import urllib.request

import pytest

from aion2calc import __version__
from aion2calc.scrape import http


class _Page:
    def __init__(self, body: bytes):
        self.body = body

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


@pytest.fixture()
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("AION2CALC_HOME", str(tmp_path / "home"))
    monkeypatch.setenv("AION2CALC_CACHE", str(tmp_path / "cache"))
    from aion2calc.db import store
    monkeypatch.setattr(store, "SEED", tmp_path / "no-seed.json.gz")
    store._local.__dict__.clear()
    yield tmp_path / "home"
    store._local.__dict__.clear()


def test_a_page_request_names_the_app_not_a_browser(home, monkeypatch):
    sent = []
    monkeypatch.setattr(urllib.request, "urlopen", lambda request, timeout=60: sent.append(request) or _Page(b"<html/>"))
    monkeypatch.setattr(http, "_throttle", lambda delay: None)
    assert http.fetch("https://metabot.gg/en/aion-2/classes/gladiator", cache=False) == "<html/>"
    agent = sent[0].get_header("User-agent")
    assert agent == f"aion2calc/{__version__} (+https://github.com/sam-t-anderson/Aion-2-tools)"
    # metabot.gg refuses a program that calls itself a browser, gamers4.life one that gives Python's own name
    assert not any(word in agent for word in ("Mozilla", "Chrome", "Safari", "Python-urllib"))


@pytest.fixture()
def pages(home, monkeypatch):
    """metabot.gg's sitemap as on 18 December 2026, with every class page, the Brawler's too; ``read`` lists the class
    pages the sync reads, each answering with the shipped copy."""
    from aion2calc.paths import PKG_DATA
    from aion2calc.scrape import metabot
    read = []

    def class_data(cls, fresh=False):
        read.append(cls)
        return json.loads((PKG_DATA / "global" / "classes" / f"{cls}.json").read_text(encoding="utf-8"))
    monkeypatch.setattr(metabot, "class_data", class_data)
    listed = {f"{metabot.BASE}/classes/{cls}": "2026-12-17T00:00:00Z" for cls in metabot.CLASSES + ["brawler"]}
    return listed, read


def _sync_classes(tmp_path, listed):
    from aion2calc.db import store, sync
    db = tmp_path / "s.db"
    return sync.Sync(db_path=db)._classes(store.connect(db), listed)


def test_the_sync_keeps_the_class_data_a_player_has_while_the_kits_read_the_data_before_season_2(pages, tmp_path,
                                                                                                  monkeypatch):
    from aion2calc.db import sync
    from aion2calc.paths import user_data
    from aion2calc.scrape import metabot
    listed, read = pages
    # a class whose kit reads the data from before Season 2, as the Cleric's did until 0.2.529 (none since)
    monkeypatch.setattr(sync, "BEFORE_SEASON_2", frozenset({"cleric"}))
    # the classes whose kits read Season 2 (the Chanter's from 0.2.518, the Gladiator's from 0.2.521, ...), the Brawler
    # with them since 0.2.530
    released = sorted((set(metabot.CLASSES) | {"brawler"}) - sync.BEFORE_SEASON_2)
    assert {"chanter", "gladiator"} <= set(released) and sync.BEFORE_SEASON_2 < set(metabot.CLASSES)
    assert _sync_classes(tmp_path, listed) == read == released
    folder = user_data() / "global" / "classes"
    assert sorted(p.name for p in folder.iterdir()) == [f"{cls}.json" for cls in released]
    assert json.loads((folder / "chanter.json").read_text(encoding="utf-8"))["season"] == 2   # what the loader reads


def test_every_class_the_calculator_scores_takes_metabots_copy_and_an_unknown_one_stays_out(pages, tmp_path):
    from aion2calc.db import sync
    from aion2calc.paths import user_data
    from aion2calc.scrape import metabot
    listed, read = pages
    assert not sync.BEFORE_SEASON_2                         # the Cleric's kit was the last to move (0.2.529)
    # the Brawler's page is read since 0.2.530, for imported Brawlers; a class page the calculator doesn't know isn't
    listed = {**listed, f"{metabot.BASE}/classes/bard": "2026-12-17T00:00:00Z"}
    released = sorted(metabot.CLASSES + ["brawler"])
    assert _sync_classes(tmp_path, listed) == read == released
    assert sorted(p.name for p in (user_data() / "global" / "classes").iterdir()) == [f"{cls}.json" for cls in released]
