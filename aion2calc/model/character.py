"""Assemble a character :class:`Stats` block from gear, titles, deity stats, Daevanion..."""
from __future__ import annotations

import re
from pathlib import Path

from .stats import Stats

DATA = Path(__file__).resolve().parent.parent / "data"

#: metabot / in-game stat labels -> (Stats field, scale).  Percent labels are
#: converted to fractions.  Defensive stats map to None (ignored for DPS).
LABEL_MAP = {
    "Attack": ("attack", 1), "Attack Bonus": ("attack", 1),
    "Critical Hit": ("crit", 1), "Critical Attack": ("crit_atk", 1),
    "Critical Damage Boost": ("crit_dmg", 0.01),
    "Accuracy": ("accuracy", 1), "Accuracy Bonus": ("accuracy", 1),
    "PvE Accuracy": ("pve_accuracy", 1), "PvP Accuracy": ("pvp_accuracy", 1),
    "Block": ("block", 1), "PvP Block": ("pvp_block", 1),
    "Damage Boost": ("amp_all", 0.01), "PvE Damage Boost": ("amp_pve", 0.01),
    "Boss Damage Boost": ("amp_boss", 0.01), "Weapon Damage Boost": ("weapon_amp", 0.01),
    "Perfect Chance": ("perfect", 0.01), "Double Chance": ("double", 0.01),
    "Multi-hit Chance": ("multihit", 0.01), "Combat Speed": ("combat_speed", 0.01),
    "Cooldown Reduction": ("cdr", 0.01), "Penetration": ("pen", 1),
    "PvP Damage Boost": ("amp_pvp", 0.01), "PvP Attack": ("pvp_atk", 1),
    "PvE Attack": ("pve_atk", 1), "Boss Attack": ("boss_atk", 1),
    "Front Attack": ("front_atk", 1), "Back Attack": ("back_atk", 1),
    "Front Attack Damage Boost": ("front_amp", 0.01), "Back Attack Damage Boost": ("back_amp", 0.01),
    "Front Attack Critical Hit": ("front_crit", 1), "Back Attack Critical Hit": ("back_crit", 1),
    "Might": ("might", 1), "Precision": ("precision", 1), "MP": ("mp_max", 1),
    "Attack increase": ("attack_pct", 0.01), "Natural MP Regen": ("mp_regen", 1 / 3),
    "Combat Natural MP Regen": ("mp_regen", 1 / 3),
}

#: Daevanion node stat keys (global client) -> (Stats field, scale)
DAEV_MAP = {
    "FixingDamage": ("attack", 1), "Critical": ("crit", 1),
    "CombatSpeed": ("combat_speed", 1e-4), "CoolTimeDecrease": ("cdr", 1e-4),
    "AmplifyAllDamage": ("amp_all", 1e-4), "AmplifyCriticalDamage": ("crit_dmg", 1e-4),
    "AdditionalHitRate": ("multihit", 1e-4), "MPMax": ("mp_max", 1),
    # survival (World PvP): +100 HP, +30 Defense, +5 Critical Hit Resist, +1.5% tolerances a node
    "HPMax": ("hp", 1), "Defense": ("defense", 1), "CriticalResist": ("crit_resist", 1),
    "DecreaseDamage": ("dmg_tol", 1e-4), "DecreaseCriticalDamage": ("crit_dmg_tol", 1e-4),
    "PvPDamageDefense": ("pvp_defense", 1), "PvPDecreaseDamage": ("pvp_tol", 1e-4),
    "PvPCriticalResist": ("pvp_crit_resist", 1),
    # the Ariel board (level 45, its own Daevanion Crystal: Ariel; 0.2.381): PvE and Boss Damage Boost (+1.5 % and
    # +1 % a node) and Attack (+3). Its PvE and Boss Defense, Damage Tolerance and Evasion change nothing the model
    # simulates (no incoming boss damage), so they are shown and not mapped.
    "PvEAmplifyDamage": ("amp_pve", 1e-4), "BossNpcAmplifyDamage": ("amp_boss", 1e-4),
    "PvEAddDamage": ("pve_atk", 1), "BossNpcAddDamage": ("boss_atk", 1),
    # Accuracy against monsters (Ariel) and players (Azphel): it lowers a boss's parries and counts against a
    # player's Block (0.2.387)
    "PvEAccuracy": ("pve_accuracy", 1), "PvPAccuracy": ("pvp_accuracy", 1),
    # the Azphel board's PvP damage (+3 PvP Attack, +1.5 % PvP Damage Boost a node) and PvP Evasion, which count
    # against players only, as Evasion does; its PvP Critical Hit has no field in the model (0.2.549)
    "PvPAddDamage": ("pvp_atk", 1), "PvPAmplifyDamage": ("amp_pvp", 1e-4), "PvPEvasion": ("evasion", 1),
    # the Marchutan board (Season 2, level 45, a crystal of its own): Accuracy, Weapon Damage Boost (+1.5 % a node)
    # and Block, with the Attack, Critical Hit, HP, Defense and Critical Hit Resist above (0.2.549). Its Iron Wall,
    # Restoration, maximum HP share and Weapon Damage Tolerance change nothing the model simulates.
    "Accuracy": ("accuracy", 1), "AmplifyWeaponDamage": ("weapon_amp", 1e-4), "Block": ("block", 1),
}

#: deity stat display names -> Stats field
DEITY_MAP = {"Destruction [Zikel]": "destruction", "Death [Triniel]": "death",
             "Wisdom [Lumiel]": "wisdom", "Justice [Nezekan]": "justice",
             "Time [Siel]": "time", "Illusion [Kaisinel]": "illusion",
             "Freedom [Vaizel]": "freedom", "Space [Israphel]": "space"}
PRIMARY_MAP = {"Might": "might", "Precision": "precision"}


def parse_bonus_text(text: str) -> dict:
    """'PvE Damage Boost +3%, Penetration +210' -> {'amp_pve': 0.03, 'pen': 210}"""
    out: dict[str, float] = {}
    for part in re.split(r",\s*", text or ""):
        m = re.match(r"(.+?)\s*\+([\d.]+)(%?)$", part.strip())
        if not m:
            continue
        label, val, pct = m.group(1).strip(), float(m.group(2)), m.group(3)
        if label not in LABEL_MAP:
            continue
        field, scale = LABEL_MAP[label]
        if pct and scale == 1:
            continue
        out[field] = out.get(field, 0.0) + val * scale
    return out


def daevanion_to_stats(raw: dict) -> dict:
    out: dict[str, float] = {}
    for k, v in raw.items():
        if k in DAEV_MAP:
            f, sc = DAEV_MAP[k]
            out[f] = out.get(f, 0.0) + v * sc
    return out


def load_loadout(name: str) -> dict:
    from ..paths import read_json
    return read_json("global", "loadouts", f"{name}.json")


def loadout_stats(loadout: dict) -> Stats:
    """Sum every component of a loadout JSON into a Stats block."""
    s = Stats(level=loadout.get("level", 45))
    for comp in loadout.get("components", []):
        stats = comp.get("stats", {})
        s.add({k: v for k, v in stats.items() if k != "skill_bonus"})
        if "skill_bonus" in stats:
            s.add({"skill_bonus": {int(k): v for k, v in stats["skill_bonus"].items()}})
    return s
