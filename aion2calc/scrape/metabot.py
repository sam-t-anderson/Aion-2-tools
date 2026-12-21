"""Scraper for metabot.gg's AION 2 pages.

metabot reads the **global** game client, so it is the primary source for
global-launch values: skill coefficients per level, specializations, skill and
stigma point budgets, Daevanion boards, item stats, titles, and live usage
statistics of the top tracked level-45 characters per class.
"""
from __future__ import annotations

import re

from .http import fetch
from .rsc import find_object, flight, resolve_text_refs, text_lines

BASE = "https://metabot.gg/en/aion-2"
CLASSES = ["gladiator", "templar", "assassin", "ranger",
           "sorcerer", "spiritmaster", "cleric", "chanter"]
#: classes a refresh skips while metabot shows no page for them; none since metabot.gg showed the Brawler's
#: (December 2026), which a refresh reads with the calculator's eight (``a2log.IMPORT_ONLY_CLASSES``, 0.2.530)
UPCOMING: list[str] = []
#: The grade words an item page shows under its name. Season 2 (16 December 2026) brought Heroic, the grade above
#: Unique: a page that showed it read as no grade and no category until 0.2.548, so its item fitted no slot.
ITEM_GRADES = frozenset({"Common", "Rare", "Legend", "Unique", "Epic", "Heroic", "Mythic", "Special"})
#: The grade words of the titles listing; its Heroic titles were left out until 0.2.548.
TITLE_GRADES = frozenset({"Common", "Rare", "Epic", "Unique", "Heroic", "Legend", "Legendary", "Mythic", "Special"})


def class_data(cls: str, fresh: bool = False) -> dict:
    """Skills, budgets, Daevanion boards and base stats for one class (``fresh`` skips the page cache)."""
    age = 0 if fresh else 7 * 86400
    build_data = flight(fetch(f"{BASE}/classes/{cls}/build", max_age=age))
    build = resolve_text_refs(find_object(build_data, '{"skills":[{"id":'), build_data)
    daev_data = flight(fetch(f"{BASE}/daevanion/{cls}", max_age=age))
    daev = resolve_text_refs(find_object(daev_data, '{"boards":['), daev_data)
    class_page = flight(fetch(f"{BASE}/classes/{cls}", max_age=age))
    base_stats = _base_stats(class_page)
    return {
        "class": cls,
        "source": f"{BASE}/classes/{cls}/build",
        "skills": build["skills"],
        "budget": build["budget"],
        "level_cap": build["levelCap"],
        "spec_slots": build["specSlots"],
        "stigma_slot_levels": build["stigmaSlotLevels"],
        "daevanion_map": build["daevanionMap"],
        "preset": build.get("preset"),
        "boards": daev["boards"],
        "stat_labels": daev.get("statLabels", {}),
        "base_stats": base_stats,
        "top_players": parse_top_players(text_lines(build_data), cls),
    }


def _base_stats(data: str) -> dict:
    i = data.find('"children":"Level"')
    if i < 0:
        return {}
    seg = data[i: i + 12000]
    pat = (r'\["\$","tr","\d+",\{"children":\[\["\$","th","0",\{"scope":"row",'
           r'[^}]*"children":"(?:Lv\.\s*)?(\d+)"\}\],'
           r'\["\$","td","1",\{[^}]*"children":"([\d,]+)"\}\],'
           r'\["\$","td","2",\{[^}]*"children":"([\d,]+)"\}\],'
           r'\["\$","td","3",\{[^}]*"children":"([\d,]+)"\}\]')
    out = {}
    for lvl, hp, dfn, atk in re.findall(pat, seg):
        out[lvl] = {"hp": int(hp.replace(",", "")), "defense": int(dfn.replace(",", "")),
                    "attack": int(atk.replace(",", ""))}
    return out


_PCT = re.compile(r"^([\d.]+)%$")
_NUM = re.compile(r"^[\d,]+$")


def _num(s: str) -> float:
    return float(s.replace(",", "").replace("%", "").replace("+", ""))


def parse_top_players(lines: list[str], cls: str) -> dict:
    """Turn the 'What top <Class> players run' section into structured data."""
    title = cls.capitalize()
    try:
        start = lines.index(f"What top {title} players run")
    except ValueError:
        return {}
    L = lines[start:]
    out: dict = {"skills": {}, "passives": {}, "stigmas": {}, "skill_nodes": {},
                 "gear": {}, "enchant": {}, "arcana": {}, "titles": {}, "wings": [],
                 "pets": [], "primary_stats": {}, "deity_stats": {}}

    def after(label, default=None):
        try:
            return L[L.index(label) + 1]
        except ValueError:
            return default

    for key, label in [("tracked", "Top players tracked"), ("median_cp", "Median combat power"),
                       ("top10_cp", "Top 10% from"), ("avg_item_level", "Avg. item level")]:
        v = after(label)
        if v and _NUM.match(v):
            out[key] = _num(v)

    def triples(i, stop_words):
        res = []
        while i + 2 < len(L) and L[i] not in stop_words:
            name, pct, extra = L[i], L[i + 1], L[i + 2]
            if _PCT.match(pct):
                res.append((name, _num(pct), extra))
                i += 3
            else:
                i += 1
        return res, i

    def lv(extra):
        m = re.search(r"(\d+(?:\.\d+)?)", extra)
        return float(m.group(1)) if m else None

    if "Active skills on the bar" in L:
        i = L.index("Active skills on the bar") + 1
        res, i = triples(i, {"Passive skills"})
        out["skills"] = {n: {"pick": p, "avg_level": lv(x)} for n, p, x in res}
        res, i = triples(i + 1, {"Load the most common build in the planner"})
        out["passives"] = {n: {"pick": p, "avg_level": lv(x)} for n, p, x in res}
    head = f"Most used {title} stigmas"
    if head in L:
        i = L.index(head) + 3
        res, _ = triples(i, {f"Daevanion picks of top {title} players"})
        out["stigmas"] = {n: {"pick": p, "avg_level": lv(x)} for n, p, x in res}
    if "Most picked skill nodes" in L:
        i = L.index("Most picked skill nodes") + 1
        while i + 1 < len(L) and _PCT.match(L[i + 1]):
            out["skill_nodes"][L[i]] = _num(L[i + 1])
            i += 2
    slots = ["Main hand", "Off-hand", "Helmet", "Shoulders", "Chest", "Legs", "Gloves",
             "Boots", "Cape", "Necklace", "Earring", "Ring", "Bracelet", "Belt", "Amulet", "Rune"]
    gear_head = f"Most used {title} gear by slot"
    if gear_head in L:
        i = L.index(gear_head) + 3
        end = L.index("Enchant levels by slot") if "Enchant levels by slot" in L else len(L)
        cur = None
        while i < end:
            if L[i] in slots:
                cur = L[i]
                out["gear"][cur] = []
                i += 1
                continue
            if cur and i + 2 < end and _PCT.match(L[i + 1]):
                out["gear"][cur].append({"item": L[i], "pick": _num(L[i + 1]),
                                         "avg_enchant": lv(L[i + 2])})
                i += 3
            else:
                i += 1
        i = end + 3
        while i + 2 < len(L) and L[i] != "Arcana by slot":
            if L[i] in slots and L[i + 1].startswith("avg."):
                out["enchant"][L[i]] = {"avg": lv(L[i + 1]), "mode": L[i + 2]}
                i += 3
            else:
                i += 1
    if "Arcana by slot" in L:
        i = L.index("Arcana by slot") + 2
        cur = None
        while i < len(L) and L[i] != "Titles, wings and pets":
            if L[i].startswith("Arcana slot"):
                cur = L[i]
                out["arcana"][cur] = []
                i += 1
            elif cur and i + 2 < len(L) and _PCT.match(L[i + 1]):
                out["arcana"][cur].append({"item": L[i], "pick": _num(L[i + 1]),
                                           "avg_enchant": lv(L[i + 2])})
                i += 3
            else:
                i += 1
    for tslot in ["Attack title", "Defense title", "Other title"]:
        if tslot in L:
            i = L.index(tslot) + 1
            res = []
            while i + 1 < len(L) and _PCT.match(L[i + 1]):
                res.append({"title": L[i], "pick": _num(L[i + 1])})
                i += 2
            out["titles"][tslot] = res
    for sec, key in [("Wings", "wings"), ("Pets", "pets")]:
        if sec in L:
            i = L.index(sec) + 1
            while i + 2 < len(L) and _PCT.match(L[i + 1]):
                out[key].append({"name": L[i], "pick": _num(L[i + 1]), "extra": L[i + 2]})
                i += 3
    for sec, key, stop in [("Primary stats", "primary_stats", "Deity stats"),
                           ("Deity stats", "deity_stats", f"Top 10 {title} players")]:
        if sec in L:
            i = L.index(sec) + 1
            while i + 1 < len(L) and L[i] != stop:
                try:
                    out[key][L[i]] = float(L[i + 1])
                    i += 2
                except ValueError:
                    i += 1
    return out


#: An item page's facts as its structured description gives them: "<Name> is a <Grade> <Category> in AION 2 with item
#: level N, usable from character level M. It can be enhanced to +K". Season 2's pages (December 2026) dropped the
#: facts table the reader took them from: until 0.2.548 an item read since then had no category, no levels and no
#: enhance cap, so a planner offered it at +0 only.
_FACTS = re.compile(r" is an? (\w+) (.+?) in AION 2 with item level (\d+), usable from character level (\d+)\."
                    r"(?: It can be enhanced to \+(\d+))?")
#: the class a weapon category belongs to, which the facts table named
_WEAPON_CLASS = {"Greatsword": "Gladiator", "Longsword": "Templar", "Dagger": "Assassin", "Bow": "Ranger",
                 "Spellbook": "Sorcerer", "Orb": "Spiritmaster", "Mace": "Cleric", "Staff": "Chanter"}


def description_facts(item: dict) -> dict:
    """The facts table an item page no longer has, from its description: Category, Item Level, Required Level, Max
    enhance (the description's cap, then in brackets the enhancement table's last step where Amplified Enhancement
    goes past it: "+15 (+20)", as the table read) and a weapon's Class. Empty when the description has none (a
    material, a theostone)."""
    m = _FACTS.search(item.get("description") or "")
    if not m:
        return {}
    _grade, category, level, required, cap = m.groups()
    meta = {"Category": category, "Item Level": level, "Required Level": required}
    if cap and int(cap):                     # an arcana card's "+0": the table gave none, and the planners take +5
        steps = len(item.get("enchant") or [])
        meta["Max enhance"] = f"+{cap}" + (f" (+{steps})" if steps > int(cap) else "")
    if category in _WEAPON_CLASS:
        meta["Class"] = _WEAPON_CLASS[category]
    return meta


def _described(lines: list[str]) -> dict:
    """The page's name, icon and description, from its structured data."""
    ld = next((x for x in lines if x.startswith('{"@context"') and '"Thing"' in x), None)
    if ld:
        import json as _json
        try:
            j = _json.loads(ld)
            return {"name": j.get("name"), "icon": j.get("image"), "description": j.get("description")}
        except ValueError:
            pass
    return {}


def item(slug: str, cache: bool = True) -> dict:
    """Fixed stats, random stat pool and enchant table of a global item."""
    lines = text_lines(flight(fetch(f"{BASE}/items/{slug}", cache=cache)))
    out = _parse_item(lines, slug)
    if not out["meta"]:
        out["meta"] = description_facts({**out, **_described(lines)})
    return out


def item_full(slug: str, cache: bool = False) -> dict:
    """Everything the planner database stores about one item page."""
    html = fetch(f"{BASE}/items/{slug}", cache=cache)
    lines = text_lines(flight(html))
    out = _parse_item(lines, slug)
    out["skill_pools"] = _skill_pools(lines)
    sb = next((k for k, x in enumerate(lines) if x.endswith(" set bonus")), None)
    if sb is not None:
        bonuses = {}
        for k in range(sb, min(sb + 40, len(lines) - 1)):
            m = re.fullmatch(r"(\d+) pieces?", lines[k])
            if m:
                bonuses[int(m.group(1))] = lines[k + 1]
        out["set"] = {"name": lines[sb][: -len(" set bonus")], "bonuses": bonuses}
    out.update(_described(lines))
    if not out["meta"]:
        out["meta"] = description_facts(out)
    name = out.get("name")
    if name and name in lines:
        i = lines.index(name)
        head = lines[i:i + 8]
        out["grade"] = next((x for x in head if x in ITEM_GRADES), None)
        lvl = next((x for x in head if x.startswith("Item Level ")), None)
        out["item_level"] = int(lvl.split()[-1]) if lvl and lvl.split()[-1].isdigit() else None
        if out["grade"]:
            gi = head.index(out["grade"])
            out["category"] = head[gi + 1] if gi + 1 < len(head) and not head[gi + 1].startswith("Item Level") \
                else out["meta"].get("Category")
    if not out.get("category"):
        out["category"] = out["meta"].get("Category")
    return out


def category_slugs(category: str) -> list[str]:
    """Item slugs listed on a metabot category page (weapons, armor, accessories, arcana, godstones)."""
    h = fetch(f"{BASE}/{category}", max_age=86400)
    return sorted(set(re.findall(r'/en/aion-2/items/([a-z0-9-]+)', h)))


def sitemap(name: str) -> dict[str, str]:
    """{english url: lastmod} from one metabot sitemap."""
    sm = fetch(f"https://metabot.gg/sitemaps/{name}.xml", max_age=3600)
    return {u: m for u, m in re.findall(r"<url>\s*<loc>([^<]+)</loc>(?:\s*<lastmod>([^<]+)</lastmod>)?", sm)
            if "/en/" in u}


def _parse_item(lines: list[str], slug: str) -> dict:
    out: dict = {"slug": slug, "fixed": {}, "random": [], "enchant": [], "meta": {}}
    try:
        i = next(k for k, s in enumerate(lines) if s.startswith("Fixed stats come with every copy"))
    except StopIteration:
        return out
    # meta block (grade, category, item level, ...) precedes "Stats": label, value pairs that start with the
    # category. Since the site's Next.js 16 pages (late October 2026) the block sits a few hundred lines above the
    # stats, so it is found by its shape; an older page keeps it within the 40 lines before them.
    keys = ("Category", "Item Level", "Required Level", "Max enhance", "Class")
    block = next((k for k in range(i - 1) if lines[k] == "Category" and lines[k + 2] == "Item Level"), None)
    if block is not None:
        while block + 1 < i and lines[block] in keys + ("Grade", "Trading"):
            if lines[block] in keys:
                out["meta"][lines[block]] = lines[block + 1]
            block += 2
    else:
        j = max(0, i - 40)
        meta = lines[j:i]
        for key in keys:
            if key in meta:
                out["meta"][key] = meta[meta.index(key) + 1]
    k = i + 1
    stops = ("Attack range", "Sockets", "Random stats", "Enhancement levels", "Random skill options",
             "Similar items", "Pieces")
    while k + 1 < len(lines) and not lines[k].startswith(stops) \
            and not lines[k].endswith("used by top players") and not lines[k].endswith("set bonus"):
        name, val = lines[k], lines[k + 1]
        if re.match(r"^[+\-]?[\d,.]+(%|–[\d,.]+)?$", val) or re.match(r"^[\d,]+–[\d,]+$", val):
            out["fixed"][name] = val
            k += 2
            if k < len(lines) and "of the best" in lines[k]:
                k += 1
        else:
            k += 1
    if "Roll chance" in lines[k:k + 40]:
        k = lines.index("Roll chance", k) + 1
        while k + 2 < len(lines) and re.match(r"^[+\-]", lines[k + 1]):
            out["random"].append({"stat": lines[k], "range": lines[k + 1], "chance": lines[k + 2]})
            k += 3
    for m, s in enumerate(lines):
        if re.match(r"^\+\d+\s*→\s*\+\d+$", s):         # the page puts no-break spaces around the arrow
            s = re.sub(r"\s*→\s*", " → ", s)
            if any(e["step"] == s for e in out["enchant"]):
                break                                    # a second table (PvP enhancement) starts over at +0
            # the stat line follows the cost columns; find the first line with a stat label
            for t in lines[m + 1:m + 14]:
                if re.search(r"(Attack|Defense|HP|Penetration|Damage|Tolerance|Boost)", t) \
                        and not t.startswith("Enhance Stone"):
                    out["enchant"].append({"step": s, "stats": t})
                    break
    return out


def titles(fresh: bool = False) -> list[dict]:
    return parse_titles(text_lines(flight(fetch(f"{BASE}/titles", max_age=0 if fresh else 7 * 86400))))


TITLE_ROLES = {"Offensive": "Attack", "Defensive": "Defense"}
TITLE_ROLE_WORDS = ("Offensive", "Defensive", "Utility")


def parse_titles(lines: list[str]) -> list[dict]:
    """The titles listing's rows: name, grade and faction, then the bonus when equipped and the bonus owning it
    adds to the collection. Since late October 2026 the table has a Role column (Offensive, Defensive, Utility, or
    a dash) between the faction and the bonuses: a reading that took the cells in their old places stored the role
    as the equip bonus and the equip bonus as the owned one, and lost the owned bonus (0.2.371). A page whose rows
    mostly carry a role word there has the column, and its rows are read one cell further on."""
    grades = TITLE_GRADES
    facs = {"Both factions", "Elyos", "Asmodian"}
    starts = [i for i in range(len(lines) - 4) if lines[i + 1] in grades and lines[i + 2] in facs]
    with_role = 2 * sum(lines[i + 3] in TITLE_ROLE_WORDS for i in starts) > len(starts)
    out, seen = [], set()
    for i in starts:
        key = (lines[i], lines[i + 2])
        at = i + 4 if with_role else i + 3                 # the equip bonus; the owned bonus follows it
        if key in seen or at + 1 >= len(lines):
            continue
        seen.add(key)
        row = {"name": lines[i], "grade": lines[i + 1], "faction": lines[i + 2],
               "equip": lines[at], "owned": lines[at + 1]}
        if with_role and lines[i + 3] in TITLE_ROLE_WORDS:
            row["role"] = lines[i + 3]
            row["slot"] = TITLE_ROLES.get(lines[i + 3], "Etc")
        out.append(row)
    return out


def titles_problem(rows: list[dict]) -> str | None:
    """Why a parsed titles listing must not replace the stored one, or None. Too few rows means the page did not
    read; a role word where a bonus belongs means its columns moved again."""
    if len(rows) < 50:
        return f"the titles page read as {len(rows)} titles"
    moved = [t["name"] for t in rows if t.get("equip") in TITLE_ROLE_WORDS or t.get("owned") in TITLE_ROLE_WORDS]
    if moved:
        return f"{len(moved)} titles read a role where a bonus belongs ({moved[0]} first)"
    bonus = [t for t in rows if t.get("equip") not in (None, "", "—", "-")]
    if bonus and sum(bool(re.search(r"[+-]\s?\d", t["equip"])) for t in bonus) < 0.9 * len(bonus):
        return "most titles' equip bonuses read without a value"
    return None


def title_detail(slug: str, cache: bool = True) -> dict:
    """One title page: its equip slot (Attack / Defense / Etc), category and how to earn it."""
    lines = text_lines(flight(fetch(f"{BASE}/titles/{slug}", max_age=30 * 86400 if cache else 0, cache=cache)))
    out = {"slug": slug}
    for key, field in (("Category", "category"), ("Role", "role"), ("How to earn", "how"), ("Source", "source")):
        idx = [i for i, x in enumerate(lines[:-1]) if x == key]
        if idx:                                  # the title's own field is the last one (menus come first)
            out[field] = lines[idx[-1] + 1]
    if out.get("role") not in ("Offensive", "Defensive", "Utility"):
        out.pop("role", None)                    # no role on the page: the planner infers the slot from the stats
    else:
        out["slot"] = TITLE_ROLES.get(out["role"], "Etc")
    m = next((x for x in lines if x.startswith("You earn it by") or "You earn it by" in x), None)
    if m:
        out["earn"] = m[m.find("You earn it by"):][:300]
    return out


#: what follows the last class's pool on an item page: the old page's next section, the new page's app banner. Until
#: 0.2.371 only "Similar items" ended a pool, and the last class's skills ran on over the rest of the page.
POOL_ENDS = ("Similar items", "Enhancement rates", "MetaBot Desktop")


def _skill_pools(lines: list[str]) -> dict:
    """Parse an item page's "Random skill options" table: {class: {max_level, chance, skills}}."""
    out: dict = {}
    try:
        i = lines.index("Random skill options")
    except ValueError:
        return out
    from ..combat.a2log import IMPORT_ONLY_CLASSES
    names = {c.capitalize(): c for c in (*CLASSES, *IMPORT_ONLY_CLASSES)}
    names["Spiritmaster"] = "spiritmaster"

    def header(j):
        """A class's section starts at its name over its "N skills" line. A class this list doesn't know (the
        Brawler's until 0.2.548) still ends the section before it, rather than reading as that one's skills."""
        return j + 1 < len(lines) and re.match(r"\d+ skills?\b", lines[j + 1]) is not None and len(lines[j]) < 40

    k = i + 1
    while k < len(lines) and not lines[k].startswith(POOL_ENDS):
        if lines[k] in names and k + 1 < len(lines) and "skills" in lines[k + 1]:
            cls = names[lines[k]]
            head = " ".join(lines[k + 1:k + 4])
            m = re.search(r"up to Lv\. (\d+)", head)
            ch = re.search(r"([\d.]+)% each", head)
            j = k + 1
            while j < len(lines) and not lines[j].startswith("up to Lv."):
                j += 1
            skills, chances = [], {}
            j += 1
            while j < len(lines) and lines[j] not in names and not header(j) and not lines[j].startswith(POOL_ENDS):
                pc = re.fullmatch(r"([\d.]+)%", lines[j])
                if pc and skills:                      # per-skill chance follows the skill name
                    chances[skills[-1]] = float(pc.group(1)) / 100
                elif re.search(r"[A-Za-z]", lines[j]):  # a separator ("◆", " · ") is no skill
                    skills.append(lines[j])
                j += 1
            even = float(ch.group(1)) / 100 if ch else (1 / len(skills) if skills else None)
            out[cls] = {"max_level": int(m.group(1)) if m else None,
                        "chances": {sk: chances.get(sk, even) for sk in skills}, "skills": skills}
            k = j
        else:
            k += 1
    return out


def item_skill_pools(slug: str) -> dict:
    """Random skill option pools of one item (arcana, accessories)."""
    return _skill_pools(text_lines(flight(fetch(f"{BASE}/items/{slug}"))))


#: The six arcana slots: Chalice and Scales (Season 2's, 16 December 2026) roll any of the class's skills, Parchment
#: and Compass its active skills, Bell and Mirror its passives (the pools below say so).
ARCANA_SLOTS = ("chalice", "parchment", "compass", "bell", "mirror", "scales")


def arcana_skill_pools() -> dict:
    """{arcana slug: {class: pool}} for every Unique arcana found in the sitemap (the one English sitemap since late
    October 2026: the one read before lists no pages, so a refresh wrote no pools)."""
    from ..db.sync import SITEMAPS
    slugs = [u.rsplit("/items/", 1)[1] for name in SITEMAPS for u in sitemap(name) if "/items/" in u]
    arc = sorted(x for x in slugs if re.fullmatch(r"(%s)-of-[a-z]+" % "|".join(ARCANA_SLOTS), x))
    return {slug: item_skill_pools(slug) for slug in arc}
