"""Launch-time database sync: discover new and changed game data, no hard-coded lists.

How it finds things
    * metabot.gg sitemaps list every class, skill, item, title and wing page with
      a last-modified date; a page is fetched again only when that date moves.
    * the equipment universe is whatever metabot's category pages list
      (weapons, armor, accessories, arcana, theostones), so new items appear
      automatically.
    * classes are discovered from the sitemap: the calculator's eight and the
      classes it scores for imported characters (``a2log.IMPORT_ONLY_CLASSES``,
      the Brawler since 0.2.530); a class whose kit reads the data from before
      Season 2 keeps its copy (``BEFORE_SEASON_2``).

What it writes
    * items into the SQLite catalog (``db/store.py``)
    * class data, titles, arcana pools, the compact item reference and median
      loadouts into the user data overlay (``paths.py``), which every reader
      prefers over the bundled copies.

The sync is resumable and time-boxed (``budget_s``): whatever is not done in
one launch continues on the next.  ``python -m aion2calc sync`` runs it by hand.
"""
from __future__ import annotations

import re
import threading
import time
import traceback
from dataclasses import dataclass, field

from ..combat.a2log import IMPORT_ONLY_CLASSES
from ..kit.base import valid_base_stats
from ..kit.game_patches import BEFORE_SEASON_2, SEASON
from ..paths import read_json, write_user_json
from ..scrape import metabot
from ..scrape.http import NotFound
from . import store

EQUIP_CATEGORIES = ("weapons", "armor", "accessories", "arcana", "godstones")
CLASS_MAX_AGE = 86400          # re-read class pages at most daily unless the sitemap moved
UNREAD_ITEMS_STOP = 5          # item pages in a row that read as nothing: the layout changed, stop for this launch
SITEMAPS = ("aion-2-en",)      # one English sitemap since late October 2026, every page with its last change
#: the sitemaps before that; their names now return the site's sitemap index, which lists no pages
LEGACY_SITEMAPS = ("aion-2", "aion-2-items-1", "aion-2-collections")


def no_stats(entry: dict) -> bool:
    """No fixed or random stats, no enchant steps and no facts (theostones and materials have none of these)."""
    return not (entry.get("fixed") or entry.get("random") or entry.get("enchant") or entry.get("meta"))


def empty_item(item: dict) -> bool:
    """An item record with nothing read from its page: no name besides having no stats. A theostone has a name."""
    return no_stats(item) and not item.get("name")


def heroic_unread(item: dict) -> bool:
    """A Heroic item stored with no grade: the page's grade word, new with Season 2, was unknown until 0.2.548, so
    the item had no category either and fitted no slot. Its page is read again."""
    return not item.get("grade") and " is a Heroic " in (item.get("description") or "")


def misread_pools(item: dict) -> bool:
    """Skill pools that read the next class's section as skills: once metabot.gg listed the Brawler (December 2026),
    every page read before 0.2.548 put its "5 skills · 20% each" and "up to Lv. 4" lines and its skills in the
    Chanter's pool. Its page is read again."""
    return any(re.match(r"\d+ skills?\b|up to Lv\.", s) for pool in (item.get("skill_pools") or {}).values()
               for s in pool.get("skills") or [])


def _page_text(name: str) -> bool:
    """A pool entry that is page text, not a skill: a separator ("◆") or the heading after the table."""
    return not re.search(r"[A-Za-z]", name) or name.startswith(metabot.POOL_ENDS)


def clean_pools(item: dict) -> bool:
    """Drop page text from an item's skill pools in place (True if anything went). An even chance a skill, which
    counted the separator as a skill, is spread over the skills again."""
    changed = False
    for pool in (item.get("skill_pools") or {}).values():
        skills = pool.get("skills") or []
        keep = [x for x in skills if not _page_text(x)]
        if len(keep) == len(skills):
            continue
        chances = {k: v for k, v in (pool.get("chances") or {}).items() if not _page_text(k)}
        values = set(chances.values())
        if keep and len(values) == 1 and abs(sum(chances.values()) - 1) > 0.02:
            chances = {k: 1 / len(keep) for k in chances}
        pool["skills"], pool["chances"] = keep, chances
        changed = True
    return changed


@dataclass
class SyncState:
    phase: str = "idle"
    done: int = 0
    total: int = 0
    message: str = ""
    started: float = 0.0
    finished: float = 0.0
    running: bool = False
    errors: list = field(default_factory=list)
    changed: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {k: getattr(self, k) for k in self.__dataclass_fields__}


class Sync:
    def __init__(self, force: bool = False, budget_s: float | None = None, delay: float = 0.25,
                 log=None, db_path=None):
        self.force = force
        self.budget_s = budget_s
        self.delay = delay
        self.log = log or (lambda msg: None)
        self.db_path = db_path
        self.state = SyncState()
        self.repaired_items: list[str] = []      # items the repair changed in place, for the files made from them

    # ----------------------------------------------------------------- utils
    def _say(self, phase: str, msg: str = "", done: int | None = None, total: int | None = None):
        self.state.phase = phase
        self.state.message = msg
        if done is not None:
            self.state.done = done
        if total is not None:
            self.state.total = total
        self.log(f"[sync] {phase}: {msg}")

    def _out_of_time(self) -> bool:
        return bool(self.budget_s) and time.time() - self.state.started > self.budget_s

    # ------------------------------------------------------------------- run
    def run(self) -> SyncState:
        st = self.state
        st.running, st.started, st.errors, st.changed = True, time.time(), [], {}
        conn = None
        try:
            conn = store.connect(self.db_path)
            self._repair(conn)
            pages = self._sitemaps(conn)
            changed_classes = self._classes(conn, pages)
            changed_items = self._items(conn, pages)
            self._collections(conn, pages, changed_items + self.repaired_items)
            if changed_classes:
                self._say("loadouts", f"regenerating median loadouts for {len(changed_classes)} classes")
                from ..loadouts import make_all
                try:
                    make_all(changed_classes, user=True, verbose=False)
                except Exception as err:  # loadouts are derived data; keep the old ones
                    st.errors.append(f"loadouts: {err}")
            from ..kit.base import clear_caches
            clear_caches()
            store.set_meta(conn, "last_sync", {"at": time.time(), "changed": st.changed,
                                               "complete": not self._out_of_time()})
            self._say("done", "complete" if not self._out_of_time() else "time budget reached; resumes next launch")
        except Exception as err:  # never crash the app because a site changed
            st.errors.append(f"{type(err).__name__}: {err}")
            self.log(traceback.format_exc())
            self._say("error", str(err))
        finally:
            # A failed phase must never leave a cached connection holding a writer lock.
            if conn is not None and conn.in_transaction:
                conn.rollback()
            st.running, st.finished = False, time.time()
        return st

    def start_background(self) -> threading.Thread:
        t = threading.Thread(target=self.run, name="aion2calc-sync", daemon=True)
        t.start()
        return t

    # -------------------------------------------------------------- phases
    def _repair(self, conn) -> None:
        """Undo what syncs stored while metabot's pages read wrong (fixed in 0.2.371), before anything is fetched:
        titles one column off (the listing gained a Role column, see ``plan.titles.shifted``), and items with no
        stats (once the site moved to Next.js 16 every page read as its URL, and each new or changed item was stored
        empty). Titles are put back in place; an empty item takes the shipped seed's copy, or goes, and either way is
        fetched again; the gear reference's empty entries take the shipped ones."""
        import gzip
        import json
        from ..paths import PKG_DATA, user_data
        from ..plan.titles import repaired, shifted
        try:
            if (user_data() / "global" / "titles.json").exists():
                titles = read_json("global", "titles.json")
                moved = sum(shifted(t) for t in titles)
                if moved:
                    write_user_json(repaired(titles), "global", "titles.json")
                    self.state.changed["titles_repaired"] = moved
            blank = [slug for slug, data in conn.execute("SELECT slug, data FROM items") if empty_item(json.loads(data))]
            if blank:
                seed = {r["data"]["slug"]: r for r in json.loads(gzip.decompress(store.SEED.read_bytes()))}
                with conn:
                    for slug in blank:
                        if slug in seed and not empty_item(seed[slug]["data"]):
                            store.upsert_item(conn, seed[slug]["data"], seed[slug].get("lastmod"))
                        else:
                            conn.execute("DELETE FROM items WHERE slug=?", (slug,))
                self.state.changed["items_repaired"] = len(blank)
            if (user_data() / "global" / "items.json").exists():
                ref = read_json("global", "items.json")
                shipped = json.loads((PKG_DATA / "global" / "items.json").read_text(encoding="utf-8"))
                gone = [slug for slug, entry in ref.items() if no_stats(entry) and not no_stats(shipped.get(slug) or {})]
                if gone:
                    ref.update({slug: shipped[slug] for slug in gone})
                    write_user_json(ref, "global", "items.json")
                    self.state.changed["item_reference_repaired"] = len(gone)
            self._repair_season_2(conn)
        except Exception as err:                 # a repair that cannot run leaves the data as it was
            self.state.errors.append(f"repair: {type(err).__name__}: {err}")

    def _repair_season_2(self, conn) -> None:
        """What syncs stored while metabot's Season 2 pages read wrong (fixed in 0.2.548): Heroic items without a grade
        or a category and skill pools holding the Brawler's section are fetched again; separators in a pool go in
        place, and an item stored without its facts (category, levels, enhance cap) takes them from its description;
        titles without a Heroic one are read again, as the listing's Heroic titles were left out."""
        import json
        from ..paths import user_data
        again, cleaned = [], []
        for slug, data, lastmod in conn.execute("SELECT slug, data, lastmod FROM items").fetchall():
            item = json.loads(data)
            if heroic_unread(item) or misread_pools(item):
                again.append(slug)
                continue
            changed = clean_pools(item)
            if not item.get("meta") and metabot.description_facts(item):
                # the facts table Season 2's pages dropped, from the stored description: no fetch
                item["meta"] = metabot.description_facts(item)
                item["category"] = item.get("category") or item["meta"]["Category"]
                item["item_level"] = item.get("item_level") or int(item["meta"]["Item Level"])
                changed = True
            if changed:
                cleaned.append((slug, item, lastmod))
        if again:
            with conn:
                conn.executemany("UPDATE items SET lastmod=NULL WHERE slug=?", [(s,) for s in again])
            self.state.changed["items_read_again"] = len(again)
        if cleaned:
            with conn:
                for _slug, item, lastmod in cleaned:
                    store.upsert_item(conn, item, lastmod)
            self.repaired_items = [slug for slug, _, _ in cleaned]
            self.state.changed["items_repaired_in_place"] = len(cleaned)
        if (user_data() / "global" / "titles.json").exists():
            if not any(t.get("grade") == "Heroic" for t in read_json("global", "titles.json")):
                with conn:
                    conn.execute("UPDATE pages SET fetched_at=0 WHERE url=?", (f"{metabot.BASE}/titles",))

    def _sitemaps(self, conn) -> dict[str, str]:
        self._say("sitemaps", "reading metabot sitemaps")
        pages: dict[str, str] = {}
        for names in (SITEMAPS, LEGACY_SITEMAPS):
            for name in names:
                try:
                    pages.update(metabot.sitemap(name))
                except Exception as err:
                    self.state.errors.append(f"sitemap {name}: {err}")
            if pages:
                break
        if not pages:
            self.state.errors.append("sitemaps: no pages listed; changed items and new titles wait for a launch "
                                     "that can read them")
        for url, lastmod in pages.items():
            kind, _, slug = url.split("/en/aion-2/")[-1].partition("/")
            conn.execute("INSERT INTO pages(url, kind, slug, lastmod) VALUES (?,?,?,?) "
                         "ON CONFLICT(url) DO UPDATE SET lastmod=excluded.lastmod", (url, kind, slug, lastmod))
        conn.commit()
        self.state.changed["pages_known"] = len(pages)
        return pages

    def _fetched_lastmod(self, conn, url: str):
        row = conn.execute("SELECT fetched_lastmod, fetched_at FROM pages WHERE url=?", (url,)).fetchone()
        return (row[0], row[1] or 0) if row else (None, 0)

    def _mark(self, conn, url: str, lastmod: str | None, status: str = "ok"):
        # Commit before another page is fetched: network requests can take minutes.
        with conn:
            conn.execute("INSERT INTO pages(url, fetched_lastmod, fetched_at, status) VALUES (?,?,?,?) "
                         "ON CONFLICT(url) DO UPDATE SET fetched_lastmod=excluded.fetched_lastmod, "
                         "fetched_at=excluded.fetched_at, status=excluded.status",
                         (url, lastmod, time.time(), status))

    def _classes(self, conn, pages: dict[str, str]) -> list[str]:
        urls = {u: m for u, m in pages.items() if re.fullmatch(r".*/en/aion-2/classes/[a-z]+", u)}
        listed = sorted(u.rsplit("/", 1)[-1] for u in urls) or list(metabot.CLASSES)
        # Read: the calculator's classes and those it scores for imported characters (the Brawler since 0.2.530; a
        # class metabot.gg lists that the calculator doesn't know is left out, 0.2.516). Left out too: a class whose kit
        # reads the data from before Season 2, which keeps the copy it has.
        known = set(metabot.CLASSES) | set(IMPORT_ONLY_CLASSES)
        found = [c for c in listed if c in known and c not in BEFORE_SEASON_2]
        changed = []
        self._say("classes", f"{len(found)} classes", 0, len(found))
        for i, cls in enumerate(found):
            url = f"{metabot.BASE}/classes/{cls}"
            lastmod = urls.get(url)
            seen, at = self._fetched_lastmod(conn, url)
            stale = time.time() - at > CLASS_MAX_AGE
            if not (self.force or seen != lastmod or stale):
                continue
            if self._out_of_time():
                break
            self._say("classes", f"reading {cls}", i, len(found))
            try:
                data = metabot.class_data(cls, fresh=True)
                if len(data.get("skills", [])) < 10 or len(data.get("boards", [])) < 4:
                    raise ValueError("page layout changed (too few skills or boards); keeping old data")
                if not valid_base_stats(data.get("base_stats"), data.get("level_cap", 45)):
                    raise ValueError("incomplete base-stat table; keeping previous class data")
                data["season"] = SEASON      # what the class loader reads for a kit on Season 2
                write_user_json(data, "global", "classes", f"{cls}.json")
                self._mark(conn, url, lastmod)
                changed.append(cls)
            except Exception as err:
                self.state.errors.append(f"class {cls}: {err}")
        conn.commit()
        self.state.changed["classes"] = changed
        return changed

    def _items(self, conn, pages: dict[str, str]) -> list[str]:
        slugs: set[str] = set()
        for cat in EQUIP_CATEGORIES:
            try:
                slugs |= set(metabot.category_slugs(cat))
            except Exception as err:
                self.state.errors.append(f"category {cat}: {err}")
        have = {r[0]: r[1] for r in conn.execute("SELECT slug, lastmod FROM items")}
        todo = []
        for slug in sorted(slugs):
            lastmod = pages.get(f"{metabot.BASE}/items/{slug}")
            if self.force or slug not in have or (lastmod and have[slug] != lastmod):
                todo.append((slug, lastmod))
        self._say("items", f"{len(todo)} new or changed of {len(slugs)}", 0, len(todo))
        changed, unread = [], 0
        for i, (slug, lastmod) in enumerate(todo):
            if self._out_of_time():
                break
            try:
                it = metabot.item_full(slug, cache=False)
                if empty_item(it):
                    # A page that reads as nothing is a layout the parser does not know, not an item without
                    # stats: storing it blanked the item until 0.2.371. Keep the stored copy; after a few in a
                    # row the layout has changed, and the rest waits for the next launch.
                    unread += 1
                    if unread >= UNREAD_ITEMS_STOP:
                        self.state.errors.append(f"items: {unread} item pages in a row read without stats; the page "
                                                 "layout changed, keeping the stored items")
                        break
                    continue
                unread = 0
                with conn:
                    store.upsert_item(conn, it, lastmod)
                changed.append(slug)
            except NotFound:
                pass
            except Exception as err:
                self.state.errors.append(f"item {slug}: {err}")
            self._say("items", slug, i + 1, len(todo))
        conn.commit()
        self.state.changed["items"] = len(changed)
        self.state.changed["items_total"] = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        return changed

    def _collections(self, conn, pages: dict[str, str], changed_items: list[str]) -> None:
        # arcana pools come straight from the catalog: no extra requests
        if any(re.match(r"(%s)-of-" % "|".join(metabot.ARCANA_SLOTS), s) for s in changed_items) or self.force:
            pools = {}
            for r in conn.execute("SELECT slug, data FROM items WHERE category IN "
                                  "('Chalice','Parchment','Compass','Bell','Mirror','Scales')"):
                if re.fullmatch(r"(%s)-of-[a-z]+" % "|".join(metabot.ARCANA_SLOTS), r[0]):
                    import json
                    p = json.loads(r[1]).get("skill_pools")
                    if p:
                        pools[r[0]] = p
            if pools:
                write_user_json(pools, "global", "arcana_skill_pools.json")
                self.state.changed["arcana_pools"] = len(pools)
        # compact reference used by the gear advice: refresh from the catalog
        if changed_items:
            import json
            ref = read_json("global", "items.json")
            for slug in list(ref):
                row = conn.execute("SELECT data FROM items WHERE slug=?", (slug,)).fetchone()
                if row:
                    d = json.loads(row[0])
                    ref[slug] = {k: d.get(k) for k in ("slug", "fixed", "random", "enchant", "meta")}
            write_user_json(ref, "global", "items.json")
        # titles: one listing page, refetched when its sitemap entry moves
        url = f"{metabot.BASE}/titles"
        lastmod = pages.get(url)
        seen, at = self._fetched_lastmod(conn, url)
        if self.force or seen != lastmod or time.time() - at > 7 * 86400:
            try:
                titles = metabot.titles(fresh=True)
                problem = metabot.titles_problem(titles)
                if problem:                              # never replace the list with one that read wrong
                    raise ValueError(f"{problem}; keeping the stored titles")
                from ..plan.titles import titles_data
                old = {t["name"]: t for t in titles_data()}
                for t in titles:                     # keep the per-title details already known
                    for k in ("slug", "slot", "role", "category", "how", "earn", "source"):
                        if k in old.get(t["name"], {}):
                            t.setdefault(k, old[t["name"]][k])
                write_user_json(titles, "global", "titles.json")
                self._mark(conn, url, lastmod)
                self.state.changed["titles"] = len(titles)
            except Exception as err:
                self.state.errors.append(f"titles: {err}")
        self._title_details(conn, pages)
        conn.commit()

    def _title_details(self, conn, pages: dict[str, str]) -> None:
        """Equip slot and how-to-earn of titles that are new or whose page changed."""
        import re as _re
        titles = read_json("global", "titles.json")
        urls = {u.rsplit("/", 1)[1]: (u, m) for u, m in pages.items() if "/titles/" in u}
        n = 0
        for t in titles:
            if self._out_of_time():
                break
            slug = t.get("slug") or _re.sub(r"[^a-z0-9]+", "-", t["name"].lower().replace("'", "")).strip("-")
            if slug not in urls:
                continue
            url, lastmod = urls[slug]
            seen, _ = self._fetched_lastmod(conn, url)
            known = bool(t.get("slot") and t.get("category"))   # the listing gives a new title its slot, not the rest
            if known and seen == lastmod and not self.force:
                continue
            if known and seen is None and not self.force:
                self._mark(conn, url, lastmod)           # details came with the bundled data
                continue
            try:
                d = metabot.title_detail(slug, cache=False)
                t.update({k: v for k, v in d.items() if k in ("slug", "slot", "role", "category", "how", "earn",
                                                              "source")})
                self._mark(conn, url, lastmod)
                n += 1
            except Exception as err:
                self.state.errors.append(f"title {slug}: {err}")
        if n:
            write_user_json(titles, "global", "titles.json")
            self.state.changed["title_details"] = n


def status(db_path=None) -> dict:
    conn = store.connect(db_path)
    return {"last_sync": store.get_meta(conn, "last_sync"),
            "items": conn.execute("SELECT COUNT(*) FROM items").fetchone()[0],
            "categories": store.categories(conn)[:30],
            "characters": conn.execute("SELECT COUNT(*) FROM characters").fetchone()[0],
            "encounters": conn.execute("SELECT COUNT(*) FROM encounters").fetchone()[0]}
