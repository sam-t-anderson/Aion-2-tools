"""Gear, title, arcana and enchant recommendations driven by simulated stat weights."""
from __future__ import annotations

import re
from pathlib import Path

from ..model.character import LABEL_MAP, parse_bonus_text

DATA = Path(__file__).resolve().parent.parent / "data"

#: Arcana slots and the deity stats of their sets' Unique cards (global client, Season 2): each choice lists the sets
#: that carry it and its (stat, points). Season 2 (16 December 2026) adds the Punishment, Protection and Indomitability
#: sets beside Vigor and Magic, and the Scales slot, whose cards carry two deity stats at +10 each (0.2.550).
ARCANA = {
    "Chalice / Grail": {"Vigor, Protection or Indomitability": (("time", 20),),
                        "Magic or Punishment": (("space", 20),)},
    "Parchment": {"Vigor or Protection": (("life", 20),), "Magic, Punishment or Indomitability": (("destiny", 20),)},
    "Compass": {"Vigor, Protection or Indomitability": (("freedom", 20),), "Magic or Punishment": (("death", 20),)},
    "Bell": {"Vigor, Protection or Indomitability": (("justice", 20),), "Magic or Punishment": (("destruction", 20),)},
    "Mirror": {"Vigor or Protection": (("illusion", 20),), "Magic, Punishment or Indomitability": (("wisdom", 20),)},
    "Scales": {"Punishment": (("destruction", 10), ("destiny", 10)), "Protection": (("justice", 10), ("life", 10)),
               "Indomitability": (("life", 10), ("destruction", 10))},
}


def arcana_stats_text(pairs) -> str:
    """A choice's deity stats as text: "Time +20", or "Destruction +10, Destiny +10"."""
    return ", ".join(f"{stat.capitalize()} +{points}" for stat, points in pairs)


def per_unit(weights: list[dict]) -> dict[str, float]:
    pu = {w["stat"]: w["per_unit"] for w in weights}
    pu.setdefault("amp_all", pu.get("amp_pve", pu.get("amp_pvp", 0.0)))
    pu.setdefault("amp_boss", pu.get("amp_pve", 0.0))
    pu.setdefault("front_atk", pu.get("pve_atk", pu.get("pvp_atk", 0.0)))
    pu.setdefault("precision", pu.get("death", 0.0))
    pu.setdefault("weapon_min", pu.get("attack", 0.0) / 2)
    for k in ("accuracy", "freedom", "space", "life", "destiny"):
        pu.setdefault(k, 0.0)
    pu.setdefault("attack_pct", pu.get("might", 0.0) * 1000)
    return pu


def value_of(stats: dict, pu: dict) -> float:
    return sum(pu.get(k, 0.0) * v for k, v in stats.items())


def _avg_range(text: str) -> tuple[float, bool]:
    nums = [float(x.replace(",", "")) for x in re.findall(r"[\d,.]+", text)]
    pct = "%" in text
    return (sum(nums) / len(nums) if nums else 0.0), pct


def roll_priorities(pu: dict, items: dict | None = None) -> dict[str, list[dict]]:
    from ..paths import read_json
    items = items or read_json("global", "items.json")
    out = {}
    for slug, it in items.items():
        rows = []
        for r in it.get("random", []):
            if r["stat"] not in LABEL_MAP:
                continue
            field, scale = LABEL_MAP[r["stat"]]
            if field in ("block", "pvp_block"):         # survival in World PvP, never damage (0.2.387)
                continue
            avg, pct = _avg_range(r["range"])
            if pct and scale == 1:
                continue
            v = pu.get(field, 0.0) * avg * scale
            rows.append({"stat": r["stat"], "range": r["range"], "chance": r["chance"], "dps": v})
        rows.sort(key=lambda x: -x["dps"])
        if rows:
            out[slug] = rows
    return out


def title_ranking(pu: dict, titles: list | None = None, top: int = 12) -> list[dict]:
    from ..plan.titles import titles_data
    titles = titles or titles_data()
    rows = []
    for t in titles:
        st = parse_bonus_text(t["equip"])
        v = value_of(st, pu)
        if v > 0:
            rows.append({**t, "dps": v})
    rows.sort(key=lambda x: -x["dps"])
    seen, out = set(), []
    for r in rows:
        if r["name"] in seen:
            continue
        seen.add(r["name"])
        out.append(r)
        if len(out) >= top:
            break
    return out


def arcana_choice(pu: dict) -> dict[str, dict]:
    out = {}
    for slot, variants in ARCANA.items():
        scored = {name: sum(pu.get(stat, 0.0) * pts for stat, pts in pairs) for name, pairs in variants.items()}
        best = max(scored, key=scored.get)
        tie = len(set(round(v, 9) for v in scored.values())) == 1
        out[slot] = {"pick": best, "stat": ", ".join(stat for stat, _ in variants[best]), "dps": scored, "tie": tie,
                     "stats": arcana_stats_text(variants[best])}
    return out


def enchant_value(pu: dict) -> list[dict]:
    """DPS of one enchant level per slot (global enchant tables)."""
    rows = [
        {"slot": "Weapon (Spiritforged / Rupture)", "per_level": {"weapon_min": 5.5, "weapon_max": 5.5}},
        {"slot": "Guard (off-hand)", "per_level": {"attack": 5}},
        {"slot": "Necklace / Earrings / Rings (Aulamus)", "per_level": {"attack": 4}},
        {"slot": "Bracelets", "per_level": {"attack": 3}},
        {"slot": "Revelation Amulet", "per_level": {"pen": 30}},
        {"slot": "Armor pieces", "per_level": {}},
    ]
    for r in rows:
        r["dps"] = value_of(r["per_level"], pu)
    rows.sort(key=lambda x: -x["dps"])
    return rows
