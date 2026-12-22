"""Turn an official character profile into an aion2calc Build + loadout.

* skill levels: the profile shows totals; skill points = total − Daevanion
  levels − gear skill rolls (arcana, accessories, armor)
* stigmas: the slotted ones (``equip == 1``) at their levels
* Daevanion: every open node (official node ids equal the planner's)
* stats: every equipped item's main stats (with enchant extras), random rolls
  and manastones; titles; wings; primary/deity totals from the profile
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from ..kit.base import Build, ClassData, stigma_points_to_reach
from ..model.character import LABEL_MAP, parse_bonus_text
from ..combat.a2log import IMPORT_ONLY_CLASSES
from .official import CLASS_KEYS, key_of

#: official stat id -> (Stats field, scale for plain numbers); "%" values divide by 100
OFFICIAL_IDS = {
    "FixingDamage": ("attack", 1), "Critical": ("crit", 1), "CriticalDamage": ("crit_atk", 1),
    "AmplifyCriticalDamage": ("crit_dmg", 0.01), "AmplifyAllDamage": ("amp_all", 0.01),
    "PvEAmplifyDamage": ("amp_pve", 0.01), "BossAmplifyDamage": ("amp_boss", 0.01),
    "AmplifyWeaponDamage": ("weapon_amp", 0.01), "Perfect": ("perfect", 0.01), "Hard": ("double", 0.01),
    "DefensePierce": ("pen", 1), "CombatSpeed": ("combat_speed", 0.01), "CoolTimeDecrease": ("cdr", 0.01),
    "AdditionalHitRate": ("multihit", 0.01), "WeaponAccuracy": ("accuracy", 1), "Accuracy": ("accuracy", 1),
    "MPMax": ("mp_max", 1), "PvEFixingDamage": ("pve_atk", 1), "BossFixingDamage": ("boss_atk", 1),
    "FrontFixingDamage": ("front_atk", 1), "BackFixingDamage": ("back_atk", 1),
    # survival (World PvP); percentages arrive as "8.7%" and are read as fractions
    "HPMax": ("hp", 1), "ArmorDefense": ("defense", 1), "DefenseRatio": ("defense_pct", 0.01),
    "CriticalResist": ("crit_resist", 1), "DecreaseCriticalDamage": ("crit_dmg_tol", 0.01),
    "DecreaseDamage": ("dmg_tol", 0.01), "PvPDecreaseDamage": ("pvp_tol", 0.01),
    "PvPDamageDefense": ("pvp_defense", 1), "PvPCriticalResist": ("pvp_crit_resist", 1),
    "Block": ("block", 1), "Evasion": ("evasion", 1), "ArmorEvasion": ("evasion", 1),
    "AbnormalResistance": ("cc_resist", 0.01),
    # Block against Accuracy (0.2.387): the Accuracy that counts against monsters and against players (the Daevanion
    # boards' ids), and Block against players (PvP Block's id read by the same naming)
    "PvEAccuracy": ("pve_accuracy", 1), "PvPAccuracy": ("pvp_accuracy", 1), "PvPBlock": ("pvp_block", 1),
}
#: primary/deity totals on the profile (they already include gear and arcana)
PROFILE_STATS = {"STR": "might", "AGI": "precision", "Justice": "justice", "Freedom": "freedom",
                 "Illusion": "illusion", "Time": "time", "Destruction": "destruction", "Death": "death",
                 "Wisdom": "wisdom", "CON": "constitution", "DEX": "dexterity", "Life": "life",
                 "Space": "space"}
#: these ids are part of the profile totals; counting them on items would double count
SKIP_ON_ITEMS = {"STR", "DEX", "INT", "CON", "AGI", "WIS", "Justice", "Freedom", "Illusion", "Life", "Time",
                 "Destruction", "Death", "Wisdom", "Destiny", "Space"}
#: The Pantheon deity stats the official profile reports. Node allocations and
#: collection effects are in no supported source, but each deity's total and its
#: self-describing effect strings are, so they are recorded from the profile.
DEITY_TYPES = {"Justice", "Freedom", "Illusion", "Life", "Time", "Destruction", "Death", "Wisdom", "Destiny", "Space"}
#: Each Pantheon effect category's deity proper name, as the in-game Pantheon
#: screen labels it ("Justice [Nezekan]"). Transcribed from the live Global
#: client's Pantheon UI (2026-10-10); the official character API carries only
#: the effect-category totals, not these names. "Destruction" is in DEITY_TYPES
#: from the API but was not present on the observed Pantheon board, so its deity
#: name is left unrecorded rather than guessed.
DEITY_NAMES = {"Illusion": "Kaisinel", "Life": "Yustiel", "Wisdom": "Lumiel", "Destiny": "Marchutan",
               "Freedom": "Vaizel", "Death": "Triniel", "Space": "Israphel", "Justice": "Nezekan", "Time": "Siel"}
#: effect phrases that move outgoing damage; everything else (HP, MP, Defense,
#: Block, Move Speed, Regeneration, Endurance, any Resist/Reduction) is survival
#: or utility and is recorded but never added to the damage model.
_DAMAGE_EFFECTS = ("attack", "perfect chance", "critical hit", "critical damage", "penetration", "accuracy",
                   "damage boost", "damage amplification", "damage increase")


def _deity_effect(text: str) -> dict:
    """One deity effect string ('Attack increase +0.5%') -> recorded effect row."""
    value, pct = _num(text)
    low = text.lower()
    damage = any(k in low for k in _DAMAGE_EFFECTS) and "resist" not in low and "reduction" not in low
    return {"text": text, "value": value, "percent": pct, "damage_relevant": damage}
WINGS = {"Ultimate Daeva Wings": {"accuracy": 40, "pen": 500}}
OWNED_TITLES_ESTIMATE = {"crit": 20, "accuracy": 30, "attack": 4}


def _num(v) -> tuple[float, bool]:
    s = str(v or "0")
    pct = "%" in s
    m = re.search(r"-?[\d,]*\.?\d+", s)
    return (float(m.group(0).replace(",", "")) if m else 0.0), pct


def stat_of(entry: dict) -> dict:
    """One official stat entry -> {field: value} (empty when it does not affect damage)."""
    sid, name = entry.get("id"), entry.get("name", "")
    if sid in SKIP_ON_ITEMS:
        return {}
    val, pct = _num(entry.get("value"))
    extra, _ = _num(entry.get("extra"))
    val += extra
    if sid in OFFICIAL_IDS:
        field, scale = OFFICIAL_IDS[sid]
    elif name in LABEL_MAP:
        field, scale = LABEL_MAP[name]
    else:
        return {}
    if pct:
        return {field: val / 100}
    return {field: val * scale}


@dataclass
class ImportedCharacter:
    key: str
    cls: str
    name: str
    server: str
    level: int
    combat_power: int
    build: Build
    loadout: dict
    systems: dict
    warnings: list = field(default_factory=list)

    def loadout_name(self) -> str:
        return "char_" + re.sub(r"[^a-z0-9]+", "_", f"{self.name}_{self.server}".lower()).strip("_")


def _add(dst: dict, src: dict) -> None:
    for k, v in src.items():
        dst[k] = dst.get(k, 0) + v


def faction_of(profile: dict) -> str | None:
    """``"elyos"`` / ``"asmodian"`` from the official profile's race fields, else None."""
    for key in ("raceName", "race", "raceType", "faction"):
        value = str(profile.get(key) or "").strip().casefold()
        if value.startswith("asmo"):
            return "asmodian"
        if value.startswith("ely"):
            return "elyos"
    return None


def from_profile(ch: dict) -> ImportedCharacter:
    p = ch["profile"]
    cls = CLASS_KEYS.get(p.get("className"), (p.get("className") or "").lower())
    cd = ClassData(cls)
    warnings = []
    if cls in IMPORT_ONLY_CLASSES:
        # the Brawler since 0.2.530: its kit reads the Season 2 tooltips and the Korean training-dummy runs, and it has
        # a typical top build to compare with once metabot.gg lists its top players (0.2.551)
        from ..scenarios import has_typical_build
        warnings.append("No global Brawler fight has been recorded yet: its scores come from the Season 2 tooltips and "
                        "the top Korean training-dummy runs"
                        + ("." if has_typical_build(cls) else ", and have no typical top build to compare with."))
    if cd.raw.get("base_stats_source") == "bundled fallback":
        warnings.append("Synced base stats were incomplete; scoring uses the bundled class base-stat table.")
    comps, systems = [], {"equipment": [], "arcana": [], "manastones": [], "titles": [], "skills": [],
                          "stigmas": [], "daevanion": {}, "pet": None, "wings": None, "profile_stats": {},
                          "deities": [], "faction": faction_of(p)}
    gear_bonus: dict[int, int] = {}

    for e in (ch.get("equipment") or {}).get("equipmentList", []):
        it = ch.get("items", {}).get(str(e["slotPos"])) or e
        slot = e.get("slotPosName", "")
        st: dict = {}
        for m in it.get("mainStats") or []:
            if m.get("id") == "WeaponFixingDamage" and slot == "MainHand":
                lo, _ = _num(m.get("minValue") or m.get("value"))
                hi, _ = _num(m.get("value"))
                ex, _ = _num(m.get("extra"))
                _add(st, {"weapon_min": lo, "weapon_max": hi + ex})
            elif m.get("id") == "WeaponFixingDamage":
                v, _ = _num(m.get("value"))
                ex, _ = _num(m.get("extra"))
                _add(st, {"attack": v + ex})
            else:
                _add(st, stat_of(m))
        rolls = [s for s in it.get("subStats") or []]
        for s in rolls:
            _add(st, stat_of(s))
        stones = it.get("magicStoneStat") or []
        for s in stones:
            _add(st, stat_of(s))
            systems["manastones"].append({"slot": slot, "name": s.get("name"), "value": s.get("value"),
                                          "grade": s.get("grade"), "icon": s.get("icon")})
        deity: dict = {}                    # counted in the profile totals; kept per item for gear swaps
        for x in (it.get("mainStats") or []) + rolls + stones:
            if x.get("id") in PROFILE_STATS:
                _add(deity, {PROFILE_STATS[x["id"]]: _num(x.get("value"))[0] + _num(x.get("extra"))[0]})
        skills = [(x.get("name"), x.get("level", 1), x.get("id")) for x in it.get("subSkills") or []]
        for nm, lv, sid in skills:
            sk = cd.by_name.get(nm)
            if sk:
                gear_bonus[sk["id"]] = gear_bonus.get(sk["id"], 0) + lv
        row = {"slot": slot, "slot_pos": e.get("slotPos"), "id": e.get("id"), "name": e.get("name"),
               "grade": e.get("grade"), "enchant": e.get("enchantLevel"), "icon": e.get("icon"),
               # the item's main stats as the official page lists them, deity stats included (an arcana card's
               # "Time [Siel] +20" arrives as id "Time"): Gear & Advice shows a card's own (0.2.389)
               "main_stats": [{k: m.get(k) for k in ("id", "name", "value", "extra") if m.get(k) not in (None, "")}
                              for m in it.get("mainStats") or [] if isinstance(m, dict)],
               "stats": st, "rolls": [(s.get("name"), s.get("value")) for s in rolls],
               "manastones": [(s.get("name"), s.get("value")) for s in stones],
               "theostones": [g.get("name") for g in it.get("godStoneStat") or []],
               "skills": [(nm, lv) for nm, lv, _ in skills], "deity": deity, "error": it.get("error")}
        (systems["arcana"] if slot.startswith("Arcana") else systems["equipment"]).append(row)
        if it.get("error"):
            warnings.append(f"{slot}: item details unavailable ({it['error'][:60]})")
        comps.append({"slot": slot, "item": f"{e.get('name')} +{e.get('enchantLevel', 0)}", "stats": st,
                      "item_id": e.get("id"), "item_region": ch.get("region"), "slot_pos": e.get("slotPos"), "icon": e.get("icon"),
                      "grade": e.get("grade"), "enchant": e.get("enchantLevel"),
                      "visual_source": "Official imported equipment"})
    # the arcana cards' set bonuses (0.2.552): a component of their own, which the planner rebuilds as cards change
    from ..model.arcana_sets import component as set_component
    sets = set_component(row["name"] for row in systems["arcana"])
    if sets:
        comps.append(sets)

    # titles (equipped bonus) + an estimate for the collection bonus of owned titles
    for t in (ch.get("title") or {}).get("titleList", []):
        if not t.get("name"):
            continue
        st = {}
        for d in t.get("equipStatList") or []:
            _add(st, parse_bonus_text(d.get("desc", "")))
        systems["titles"].append({"slot": t.get("equipCategory"), "name": t.get("name"), "grade": t.get("grade"),
                                  "equip": [d.get("desc") for d in t.get("equipStatList") or []], "stats": st})
        comps.append({"slot": f"Title ({t.get('equipCategory')})", "item": t["name"], "stats": st})
    comps.append({"slot": "Owned titles", "item": "collection bonus (estimate)", "stats": OWNED_TITLES_ESTIMATE})
    warnings.append("owned-title collection bonus is estimated (the profile lists only equipped titles)")

    pw = ch.get("petwing") or {}
    wing = (pw.get("wing") or {}).get("name")
    systems["wings"], systems["pet"] = pw.get("wing"), pw.get("pet")
    if wing:
        st = WINGS.get(wing, {})
        if not st:
            warnings.append(f"wing stats unknown for {wing}; not counted")
        comps.append({"slot": "Wings", "item": wing, "stats": st})

    prof = {}
    for s in (ch.get("stat") or {}).get("statList", []):
        systems["profile_stats"][s.get("type")] = {"name": s.get("name"), "value": s.get("value"),
                                                   "effects": s.get("statSecondList")}
        if s.get("type") in DEITY_TYPES:
            effects = [_deity_effect(t) for t in (s.get("statSecondList") or []) if isinstance(t, str)]
            systems["deities"].append({"type": s.get("type"), "deity": DEITY_NAMES.get(s.get("type")),
                                       "name": s.get("name"), "value": s.get("value"), "effects": effects,
                                       "damage_relevant": any(e["damage_relevant"] for e in effects)})
        if s.get("type") in PROFILE_STATS:
            prof[PROFILE_STATS[s["type"]]] = s.get("value", 0)
    comps.append({"slot": "Primary/deity stats", "item": "official profile totals", "stats": prof})
    if systems["deities"]:
        # Source-attributed Pantheon context from the profile's own effect strings;
        # the damage model uses the mapped deity totals above, so this is not re-added.
        warnings.append(f"Pantheon: recorded {len(systems['deities'])} deity stats and their effects from the "
                        "profile. Deity node allocations and collection effects are not in a supported source.")
    if gear_bonus:
        comps.append({"slot": "Gear skill rolls", "item": "arcana, accessories and armor skill options",
                      "stats": {"skill_bonus": {str(k): v for k, v in gear_bonus.items()}}})

    # Daevanion nodes and the levels they give
    nodes = set()
    for bid, det in (ch.get("daevanion_detail") or {}).items():
        open_nodes = [n["nodeId"] for n in det.get("nodeList", []) if n.get("open")]
        nodes |= {n for n in open_nodes if n in cd.node_index}
        systems["daevanion"][bid] = {"open": len(open_nodes),
                                     "stats": [x.get("desc") for x in det.get("openStatEffectList") or []],
                                     "skills": [x.get("desc") for x in det.get("openSkillEffectList") or []]}
    unknown = sum(1 for det in (ch.get("daevanion_detail") or {}).values()
                  for n in det.get("nodeList", []) if n.get("open") and n["nodeId"] not in cd.node_index)
    if unknown:
        warnings.append(f"{unknown} open Daevanion nodes are not in the planner data (sync may be behind)")
    dv = cd.daevanion_levels(nodes)

    b = Build(cls, level=p.get("characterLevel", 45))
    b.daevanion = nodes
    stig, levelled = [], []
    for s in (ch.get("skill") or {}).get("skillList", []):
        sk = cd.skills.get(s.get("id")) or cd.by_name.get(s.get("name"))
        total = s.get("skillLevel") or 0
        systems["skills"].append({"id": s.get("id"), "name": s.get("name"), "category": s.get("category"),
                                  "level": total, "slotted": bool(s.get("equip")), "icon": s.get("icon")})
        if not sk:
            if total:
                warnings.append(f"skill not in planner data: {s.get('name')}")
            continue
        if s.get("category") == "Dp":
            if s.get("equip") and total > 0:
                stig.append((sk["id"], total))
            elif total > 0:
                levelled.append((sk["id"], total))
            continue
        if total <= 0:
            continue
        sp = total - dv.get(sk["id"], 0) - gear_bonus.get(sk["id"], 0)
        if sp > 1:
            b.sp[sk["id"]] = max(1, min(sk.get("buyMax", 10), sp))
    slots = cd.budget(b.level)["slots"]
    if not stig and levelled:
        # Some profiles mark none of their stigmas as equipped, though several are levelled (a Brawler seen on
        # 22 December 2026; other profiles of every class mark theirs): the highest levelled are taken as the ones
        # in use, so the stigma points they cost still count (0.2.561)
        stig = levelled
        warnings.append(f"the profile marks no stigma as equipped: the {min(slots, len(levelled))} highest-levelled "
                        "are taken as the ones in use")
    b.stigmas = dict(sorted(stig, key=lambda kv: -kv[1])[:slots])
    systems["stigmas"] = [{"id": k, "name": cd.skills[k]["name"], "level": v} for k, v in b.stigmas.items()]
    lvl_sp = cd.budget(b.level)["skill"]
    if b.sp_spent() > lvl_sp:
        warnings.append(f"{b.sp_spent()} skill points spent: {lvl_sp} from levels + {b.sp_spent() - lvl_sp} "
                        "from Wisdom Stones (Empyrean Traces); the optimizer uses the same total")
    if b.stigma_spent() > cd.budget(b.level)["stigma"] + 1:
        warnings.append(f"stigma levels cost {b.stigma_spent()} points (> budget)")

    loadout = {"name": f"{p.get('characterName')} ({p.get('serverName')}) - official profile",
               "level": p.get("characterLevel", 45),
               "notes": ["Imported from the official AION 2 character page.", *warnings],
               "components": comps}
    imp = ImportedCharacter(
        key=key_of(ch.get("region", "nae"), p.get("serverId"), p.get("characterId")), cls=cls,
        name=p.get("characterName"), server=p.get("serverName"), level=p.get("characterLevel"),
        combat_power=p.get("combatPower"), build=b, loadout=loadout, systems=systems, warnings=warnings)
    systems["summary"] = {"sp_spent": b.sp_spent(), "stigma_spent": b.stigma_spent(),
                          "daevanion_cost": b.daevanion_cost(cd), "stigma_cost_check": stigma_points_to_reach}
    systems["summary"].pop("stigma_cost_check")
    return imp
