"""Tiny cached HTTP fetcher used by every scraper.

Pages are cached on disk (``cache`` in the user folder, see
:func:`aion2calc.paths.home`, or ``$AION2CALC_CACHE``) so a full refresh can be
re-run offline and so the sites are not hammered.  Proxies and CA bundles are
taken from the usual environment variables by ``urllib``.
"""
from __future__ import annotations

import hashlib
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .. import __version__

#: The app's own name, sent with every page :func:`fetch` reads (0.2.516). Since 12 November 2026 metabot.gg has
#: answered a page request that calls itself Chrome with HTTP 403 (its pictures and sitemaps still answer), which
#: stopped the launch sync's class data, items and titles and the asset refresh's class pages. It answers a client
#: that names itself, and so do gamers4.life, A2DIL and DBAion2; Python's own name is no way out, as gamers4.life
#: refuses ``Python-urllib``.
APP_UA = f"aion2calc/{__version__} (+https://github.com/sam-t-anderson/Aion-2-tools)"
#: A browser's name, still sent with the official site's JSON (:func:`fetch_json`) and pictures (:func:`fetch_bytes`).
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")



def cache_dir() -> Path:
    if os.environ.get("AION2CALC_CACHE"):
        return Path(os.environ["AION2CALC_CACHE"])
    from ..paths import home
    return home() / "cache"

_last_request = 0.0
_lock = threading.Lock()


class NotFound(RuntimeError):
    """The server answered 4xx (page renamed or removed); not worth retrying."""


def _throttle(delay: float) -> None:
    global _last_request
    with _lock:
        wait = delay - (time.time() - _last_request)
        if wait > 0:
            time.sleep(wait)
        _last_request = time.time()


def _get(url: str, headers: dict, timeout: float = 60) -> bytes:
    req = urllib.request.Request(url, headers=headers)
    last_err: Exception | None = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as err:
            if 400 <= err.code < 500 and err.code != 429:
                raise NotFound(f"{err.code} for {url}") from err
            last_err = err
        except Exception as err:  # network hiccups: back off and retry
            last_err = err
        time.sleep(2 ** (attempt + 1))
    raise RuntimeError(f"fetch failed for {url}: {last_err}")


def fetch(url: str, *, max_age: float = 7 * 86400, delay: float = 0.4,
          referer: str | None = None, cache: bool = True) -> str:
    """Return the body of ``url`` as text, using the on-disk cache when fresh.

    ``cache=False`` skips writing the page to disk (bulk syncs parse and drop).
    """
    key = hashlib.sha1(url.encode()).hexdigest()
    path = cache_dir() / f"{key}.html"
    if cache and path.exists() and time.time() - path.stat().st_mtime < max_age:
        return path.read_text(encoding="utf-8", errors="replace")
    _throttle(delay)
    headers = {"User-Agent": APP_UA, "Accept-Language": "en-US,en;q=0.9"}
    if referer:
        headers["Referer"] = referer
    body = _get(url, headers).decode("utf-8", errors="replace")
    if cache:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    return body


def fetch_json(url: str, params: dict | None = None, *, referer: str | None = None,
               delay: float = 0.3, headers: dict | None = None):
    """GET a JSON API (official site); never cached on disk."""
    if params:
        url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(
            {k: v for k, v in params.items() if v is not None})
    _throttle(delay)
    h = {"User-Agent": UA, "Accept": "application/json", **(headers or {})}
    if referer:
        h["Referer"] = referer
    return json.loads(_get(url, h, timeout=30).decode("utf-8", errors="replace"))


def fetch_bytes(url: str, *, max_age: float = 30 * 86400, observe=None) -> bytes | None:
    """Binary variant of :func:`fetch`; optional observer receives outcome/status only."""
    def emit(outcome, status=None):
        if observe:
            try:
                observe(outcome, status)
            except Exception:
                pass  # diagnostics must never prevent an image from loading
    key = hashlib.sha1(url.encode()).hexdigest()
    path = cache_dir() / f"{key}.bin"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and time.time() - path.stat().st_mtime < max_age:
        data = path.read_bytes()
        emit("cache_hit")
        return data
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
                status = getattr(resp, "status", None)
            path.write_bytes(data)
            emit("http_success" if data else "empty_body", status)
            return data
        except urllib.error.HTTPError as exc:
            emit("http_error", exc.code)
            time.sleep(1 + attempt)
        except Exception:
            emit("fetch_error")
            time.sleep(1 + attempt)
    return None
