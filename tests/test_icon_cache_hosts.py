"""The app's icon cache (``/api/icon``) fetches only pictures from its icon hosts, and of aion2hub.com only the item
icons by id that the Pantheon decorations' pictures are (0.2.445: the native interface reads them through it)."""
import json
import urllib.parse

import pytest

from aion2calc.app import server
from aion2calc.app.server import icon_allowed
from aion2calc.paths import PKG_DATA


@pytest.mark.parametrize("url, allowed", [
    ("https://aion2hub.com/api/icon/items/123", True),
    ("https://metabot.gg/web/aion2/items/a.webp", True),
    ("https://assets.playnccdn.com/x.png", True),
    ("https://aion2hub.com/api/icon/items/123?size=2", False),          # nothing but the item's id
    ("https://aion2hub.com/api/icon/items/123#x", False),
    ("https://aion2hub.com/api/icon/items/1234567890123", False),
    ("https://aion2hub.com/api/icon/items/12a", False),
    ("https://aion2hub.com/", False),
    ("https://aion2hub.com/api/characters/1", False),
    ("http://aion2hub.com/api/icon/items/123", False),
    ("https://aion2hub.com:8443/api/icon/items/123", False),
    ("https://user@aion2hub.com/api/icon/items/123", False),
    ("https://cdn.aion2hub.com/api/icon/items/123", False),
    ("https://aion2hub.com.example/api/icon/items/123", False),
    ("https://example.com/x.png", False),
    ("", False),
])
def test_the_icon_cache_fetches_only_its_hosts_pictures(url, allowed):
    assert icon_allowed(url) is allowed


@pytest.fixture
def icons(monkeypatch, tmp_path):
    """Ask for an icon as ``/api/icon`` does: what was answered, and the addresses asked of the network."""
    asked, sent = [], []
    monkeypatch.setattr(server, "home", lambda: tmp_path)
    monkeypatch.setattr("aion2calc.scrape.http.fetch_bytes", lambda u, observe=None: asked.append(u) or b"fetched")
    handler = server.Handler.__new__(server.Handler)
    monkeypatch.setattr(handler, "_send", lambda code, data, kind, cache=0: sent.append((code, data, kind)), raising=False)
    return handler._icon, asked, sent


def test_an_icon_the_app_ships_is_not_asked_of_its_site(icons):
    # Until 0.2.569 the desktop app asked metabot.gg for every icon, though it ships most of them.
    ask, asked, sent = icons
    shipped = json.loads((server.STATIC / "game-assets.json").read_text(encoding="utf-8"))["assets"]
    urls = [next(u for u in shipped if "metabot.gg/web/aion2/" + kind in u) for kind in ("items/", "skills/", "classes/")]
    for url in urls:
        ask(url)
    ask("https://metabot.gg/api/image?src=" + urllib.parse.quote(urls[1], safe="") + "&w=64&q=75")   # the class data's form
    assert asked == []
    assert sent == [(200, (server.STATIC / shipped[url]).read_bytes(), "image/webp") for url in [*urls, urls[1]]]


def test_the_bundled_classes_skill_icons_are_shipped():
    for path in sorted((PKG_DATA / "global" / "classes").glob("*.json")):
        skills = json.loads(path.read_text(encoding="utf-8"))["skills"]
        icons = [s["icon"] if s["icon"].startswith("http") else "https://metabot.gg" + s["icon"] for s in skills if s.get("icon")]
        assert icons and all(server.bundled_icon(u) for u in icons), path.stem


def test_an_icon_the_app_lacks_is_fetched_once_and_a_strange_address_never(icons):
    ask, asked, sent = icons
    url = "https://metabot.gg/web/aion2/items/not_in_the_app.webp"
    ask(url)
    ask(url)
    assert asked == [url] and [row[1] for row in sent] == [b"fetched", b"fetched"]
    with pytest.raises(FileNotFoundError):
        ask("https://example.com/x.png")
    assert asked == [url] and len(sent) == 2
