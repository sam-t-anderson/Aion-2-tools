"""Arcana set bonuses (0.2.552).

Arcana cards come in sets, named by the word after "of" ("Chalice of Vigor", "Scales of Punishment"). Wearing two and
four cards of one set gives its bonuses, as each card's page lists them:

* Primal Vigor (Vigor): +60 PvE Attack at 2 pieces, +150 at 4, "when HP is 70% or more";
* Punishing Overture (Punishment, Season 2): +5% PvE Damage Tolerance at 2, and at 4 "+100 PvE Attack, +5% Boss Damage
  Boost when HP is 70% or more";
* Magic Armor (Magic), Protected Soul (Protection) and Indomitable Dedication (Indomitability, Season 2): MP restores,
  defences, Restoration, a shield, PvP Damage Tolerance and Critical Hit Resist, which nothing the model simulates uses.

Two readings are open, and no guide settles them (21 December 2026):

* whether a 4-piece bonus adds to the 2-piece one (+210 PvE Attack for four Vigor cards) or replaces it (+150):
  :data:`TIERS_ADD`, False until an in-game check (the character window's PvE Attack with 2 and with 4 Vigor cards)
  says otherwise; the larger reading is 60 PvE Attack more;
* how much of a boss fight a player spends at 70% HP or more: the model takes all of it, as it takes no damage.
"""
from __future__ import annotations

import re

#: whether a set's 4-piece bonus adds to its 2-piece bonus; False: the 4-piece one replaces it
TIERS_ADD = False

#: each set's name, and the damage stats its bonuses give at a number of pieces (Stats fields; PvE only)
SETS: dict[str, dict] = {
    "Vigor": {"name": "Primal Vigor", 2: {"pve_atk": 60.0}, 4: {"pve_atk": 150.0}},
    "Punishment": {"name": "Punishing Overture", 4: {"pve_atk": 100.0, "amp_boss": 0.05}},
    "Magic": {"name": "Magic Armor"},
    "Protection": {"name": "Protected Soul"},
    "Indomitability": {"name": "Indomitable Dedication"},
}

#: the component a loadout carries the bonuses in
COMPONENT = "Arcana set bonuses"

_SET_WORD = re.compile(r"\bof (\w+)\s*$")


def set_of(name) -> str | None:
    """The set an arcana card belongs to, by its name: "Chalice of Vigor" -> "Vigor"; None for no known set."""
    m = _SET_WORD.search(str(name or ""))
    return m.group(1) if m and m.group(1) in SETS else None


def bonuses(names) -> tuple[dict, list[str]]:
    """The damage stats the sets of these card names give, and a line for each bonus that counts
    ("Primal Vigor (4): PvE Attack +150")."""
    counts: dict[str, int] = {}
    for name in names:
        s = set_of(name)
        if s:
            counts[s] = counts.get(s, 0) + 1
    stats: dict = {}
    lines = []
    for s, n in sorted(counts.items()):
        tiers = sorted(t for t in SETS[s] if isinstance(t, int) and t <= n)
        if not tiers:
            continue
        for tier in (tiers if TIERS_ADD else tiers[-1:]):
            for k, v in SETS[s][tier].items():
                stats[k] = stats.get(k, 0.0) + v
            words = ", ".join(f"{_LABELS[k]} +{v:g}" if k != "amp_boss" else f"{_LABELS[k]} +{100 * v:g}%"
                              for k, v in SETS[s][tier].items())
            lines.append(f"{SETS[s]['name']} ({tier}): {words}")
    return stats, lines


def component(names) -> dict | None:
    """The loadout component of these cards' set bonuses, or None when they give none."""
    stats, lines = bonuses(names)
    if not stats:
        return None
    return {"slot": COMPONENT, "item": "; ".join(lines), "stats": stats,
            "source": "the cards' set bonuses, at 70% HP or more"}


def with_component(components: list, names) -> list:
    """``components`` with the set-bonus component replaced by the one these card names give (or removed)."""
    out = [c for c in components if c.get("slot") != COMPONENT]
    comp = component(names)
    return out + [comp] if comp else out


_LABELS = {"pve_atk": "PvE Attack", "amp_boss": "Boss Damage Boost"}
