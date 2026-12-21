"""Assassin kit built from the global client's skill tables.

The Assassin is a crit-and-position class, and the generic tooltip model sees
none of what makes it work.  This kit encodes:

* **Back-attack positioning.**  The Assassin fights behind the boss, so Rear
  Smite's Back Attack Boost, Ambush's +30% and Triniel's Dagger's +30% apply
  (tunable via :data:`ASSUME` ``back_attack``).
* **The Insignia combo system.**  Since Season 2 (0.2.519) the Insignias are the Assassin's own, up to five for
  15 s: Savage Back Kick (Savage Roar's chain) gains one a press, Savage Fang five on use, Shadowstep's level-10
  option one, each Exploit Weakness clone one. Insignia Explosion spends them and hits for the count it spends
  (110 % of its base at one, 250 % at five); five at once reset Heart Gore's cooldown.
* **Bloodlust** (Season 2): Ambush and Savage Fang's level-5 option give it for 7 s, up to three stacks of +2 % Double
  Chance; Heart Gore deals 80 % more while it lasts.
* **Crit payoffs.**  Exploit Weakness (+Critical Hit, +Attack proc) and Assault
  Stance (+Critical Damage) feed Heart Gore, the crit-triggered hit, three casts a cooldown since Season 2.
* **Apply Poison** damage-over-time and the **Ambush Stance** on-move proc.
* Self crowd control (Shadowstrike stun) gating **Shadow Fall**.
* **Illusive Clone**: its tooltip's share of every active skill's hit echoed as the clone's damage, besides the
  clone's own hits (it no longer removes Heart Gore's cooldown since Season 2).

Every damage number comes from ``data/global/classes/assassin.json``; only the
things the client does not expose live in :data:`TIMING` / :data:`ASSUME`.
"""
from __future__ import annotations

import re

from ..sim.engine import Action
from .base import Build, ClassData
from ..model.damage import crit_probability
from .common import Kit, add_stagger_skill, add_weave, fallback_to_generic, ms, spec_options  # noqa: F401

__all__ = ["build_kit", "spec_options"]

SID = dict(
    QS=13010000, ROAR=13100000, SSTRIKE=13070000, AMBUSH=13060000, HGORE=13350000,
    STORM=13340000, WHIRL=13210000, FLASH=13050000, INFIL=13360000, SFALL=13220000,
    INSIG=13130000, DEFI=13260000,
    SIXTH=13710000, EXPLOIT=13720000, POISON=13730000, REAR=13740000, ASTANCE=13750000,
    IMPACT=13760000, AMBSTANCE=13770000, DEFBREAK=13780000, REVITAL=13790000, DETERM=13800000,
    EVASIONC=13370000, SWALK=13180000, SFANG=13270000, AAMBUSH=13700000, SWIFT=13390000,
    TSHADOW=13020000, SSTEP=13140000, SMOKE=13250000, TRINIEL=13300000, AERIAL=13230000,
    EVASIONS=13080000, ICLONE=13310000,
)

#: Action time in seconds at 0% Combat Speed.  Measured (0.2.307) from the recorded casts of four
#: global Assassins (docs/methodology.md "Measured action times"); ``quick_slice`` is the whole
#: Quick -> Breaking -> Swift Slice combo pressed on its own (~0.6 s a step), since the kit lands all
#: three hits in one cast.  Whirlwind Slice, Flash Slice and Shadow Fall keep their estimates (too
#: few recorded presses).
TIMING = {
    "quick_slice": 1.93, "savage_roar": 0.63, "shadowstrike": 0.26, "ambush": 0.40,
    "heart_gore": 0.35, "whirlwind_slice": 0.85, "flash_slice": 0.85, "infiltrate": 0.85,
    "shadow_fall": 0.95, "insignia_explosion": 0.42, "chain_followup": 0.50, "stigma": 0.31,
    "storm_rampage": 3.71,        # the presses of a stagger, 19.0 hits at 0.182 s each (0.2.380; docs/methodology.md
                                  #   "Storm Rampage and Flame Scattershot from the recordings"; 4.8 before)
    "roar_chain": 0.75,           # Savage Back Kick pressed after Savage Roar. Back Kick then Savage Smash took 1.5 s
                                  #   (1.13 s recorded at 31 % Combat Speed from the Roar's hit to the Smash's, 0.2.368);
                                  #   Season 2 removed Savage Smash, and the kit takes half of that (0.2.519, an estimate)
}

ASSUME = {
    "back_attack": True,          # Assassin is positioned behind the boss
    "back_mult": 1.30,            # +30% from behind (Ambush, Triniel's Dagger)
    "boss_breakable": True,       # self-stun gates Shadow Fall
    "insignia_duration": 15.0,    # an Insignia's seconds when no tooltip gives them (Season 2: 15 s, 10 s before)
    "heart_gore_cooldown": 5.0,   # Season 2's data gives no cooldown for a skill its base lets cast several times (Heart
                                  #   Gore, the Templar's Judgment); the patch notes change Heart Gore's casts (one to
                                  #   three), not its cooldown, which was 5 s (0.2.519)
    "exploit_attack_uptime": 0.80,  # Exploit Weakness's +Attack proc on crit, averaged
    "chain_frac": 1.5,            # Dark Strike (Infiltrate chain); community parses put detected
                                  #   chains at ~1.4-1.9x, so 1.5 (was 0.85) class-wide
    # Measured (0.2.368) from one global Assassin's 51 recorded boss fights on the log server, 79 minutes of boss
    # time (docs/methodology.md "The Assassin from the log server's uploads"):
    "roar_chain": ((0.30, 3.65),),
                                  # Savage Back Kick, the chain step after Savage Roar: its hit against one Savage Roar
                                  #   hit, and its hits per Savage Roar cast (Savage Smash, 0.71 and 1.58, went with
                                  #   Season 2)
    # Storm Rampage, usable only on a staggered boss: pressed back to back once the opening skills are out, one train
    # of presses a stagger (0.2.380; 6 Assassins, 95 staggers, every fight counted once over its uploads):
    "storm_rampage_hits": 19.0,   # hits a stagger; the hits of a fifth that follow each one inside an Illusive Clone
                                  #   window are the clone's (13.4 hits a channel, doubled with Multi-Hit, before)
    "storm_rampage_hit": 0.16,    # each hit against the tooltip's value, measured against a Heart Gore hit (0.32 before,
                                  #   from hits that counted the clone's; the tooltip split over a press's four hits
                                  #   would be 0.25)
    # Illusive Clone (0.2.383; docs/methodology.md "Illusive Clone's echo of a fifth"): its tooltip's 20 % is an echo of
    # each active skill's hit, which the kit takes from the tooltip; the clone's own hits and Clone Attack are these two,
    # each against the damage the clone's windows hold besides the clone's (one recorded Assassin's 423 windows):
    "clone_echo": 0.072,          # the clone's own hits ("Illusive Clone"): 7.2 % (0.071 the median window, q1 0.065,
                                  #   q3 0.080; 0.076 and 0.077 for the two captured Assassins; "7 % of the damage", 0.2.368)
    "clone_attack_echo": 0.009,   # Illusive Clone Lv 20 "50% chance to deal extra damage on Critical Hit": the Clone
                                  #   Attack hits, 0.9 % (0.007 and 0.011 captured); 14-27 % of their damage lands
                                  #   outside the windows, which the kit leaves out
    "exploit_clone_hits": 1.55,   # hits per Exploit Weakness clone proc (bursts of one to four)
    # Quick Slice basic-attack combo, measured from a community L45 assassin parse (0.2.256):
    "swift_frac": 0.67,           # Quick Slice -> Swift Slice combo step (~0.67x the base)
    "breaking_frac": 0.76,        # Quick Slice -> Breaking Slice combo step (~0.76x the base)
    "savage_roar_cadence": 8.0,   # one Savage Roar press per 8 s of boss time (in bursts 2.3 s apart): it opens its
                                  #   chain, which gains an Insignia since Season 2, and is not the filler (0.2.368)
}

#: The basic-attack chain's three steps (name, share of the woven steps, damage per press against
#: the first step), the woven steps after each press and after any press recorded too rarely (the
#: median of the per-skill rates), from the recorded fights (0.2.309; docs/methodology.md "Woven
#: basic attacks").
WEAVE = {
    "steps": (("Quick Slice", 0.37, 1.00), ("Swift Slice", 0.30, 1.49), ("Breaking Slice", 0.33, 1.14)),
    "after": {"savage_roar": 0.66, "insignia_explosion": 0.04, "heart_gore": 0.02, "ambush": 0.0,
              "shadowstrike": 0.04, "infiltrate": 0.11, "triniel": 0.06,
              "storm_rampage": 2.24},     # inside or right after a train of Storm Rampage presses (0.2.380)
    "per_press": 0.04,
}


#: Storm Slice (13330000), the chain skill Defiance's level-8 specialization adds. It is not in the bundled client
#: data; aion2.gg's read of the EU/NA client 2.0.10.0 and aion2.app's of 28 October 2026 agree at every level:
#: the flat damage below (by Defiance's level) plus 133 % of Attack to up to 4 enemies within 4 m and a 3 s Stun,
#: instant, no MP, open for 3 s after Defiance, its own cooldown 120 s at level 1 and 2 s less a level (twice
#: Defiance's). docs/methodology.md "The Assassin's Flash Slice and Storm Slice".
STORM_SLICE_FLAT = (518, 616, 714, 811, 909, 1027, 1125, 1197, 1248, 1320, 1392, 1464, 1536, 1588, 1639, 1691,
                    1743, 1795, 1847, 1899, 1951, 2002, 2054, 2106, 2158, 2210, 2262, 2314, 2366, 2417, 2469, 2521,
                    2573, 2625, 2677, 2729, 2781, 2832, 2884, 2936)
STORM_SLICE_COEF = 1.33
STORM_SLICE_SID = 13330000


def storm_slice(build: Build, cd: ClassData, cast: float = 0.5) -> Action | None:
    """Storm Slice as an action, when the build takes Defiance's level-8 specialization; None otherwise.

    Defiance can be pressed only while crowd-controlled, so the chain belongs to the player-target kits, whose
    opponents control you at least once a Defiance cooldown (``opt.world``'s incoming crowd control); a boss fight
    gives it no opening, and none of the log server's boss fights shows a Storm Slice hit. It is pressed once its
    own cooldown allows, every other Defiance."""
    sid = SID["DEFI"]
    level = build.effective_levels(cd).get(sid, 0)
    spec = next((x for x in cd.skills[sid].get("specs") or () if x["id"] == sid + 10), None)
    if spec is None or (sid + 10) not in set(build.specs.get(sid, ())) or level < spec["unlock"]:
        return None
    flat = float(STORM_SLICE_FLAT[min(level, len(STORM_SLICE_FLAT)) - 1])
    cooldown = max(1.0, 120.0 - 2.0 * (level - 1))

    def on_cast(sim, a):
        k = min(a.targets, sim.target.aoe_targets) if sim.target.aoe_targets > 1 else 1
        sim.control(a.control * k)
        sim.hit("Storm Slice", flat, STORM_SLICE_COEF, mult=float(k))

    return Action("storm_slice", "Storm Slice", STORM_SLICE_SID, cast, cooldown=cooldown, affected_by_cdr=False,
                  targets=4, reach=4.0, control=3.0, on_cast=on_cast)


def _spec_text(cd: ClassData, sid: int, idx: int) -> str:
    return next((x.get("text") or "" for x in cd.skills[sid].get("specs") or [] if x["id"] == sid + 10 * idx), "")


def build_kit(build: Build, cd: ClassData, filler: str = "quick_slice") -> Kit:
    L = build.effective_levels(cd)
    specs = {sid: set(v) for sid, v in build.specs.items()}

    def lv(key):
        return L.get(SID[key], 0)

    def has(key, idx):
        sid = SID[key]
        if (sid + 10 * idx) not in specs.get(sid, set()):
            return False
        spec = next((s for s in cd.skills[sid]["specs"] if s["id"] == sid + 10 * idx), None)
        return spec is not None and spec["unlock"] <= L.get(sid, 1)

    def stig(key):
        return SID[key] in build.stigmas

    def st(key, threshold):
        return stig(key) and build.stigmas[SID[key]] >= threshold

    def dmg(key, idx=0):
        v = cd.vals(SID[key], max(1, lv(key)))
        f, c = v[idx]
        return float(f), float(c) / 100.0

    back = ASSUME["back_mult"] if ASSUME["back_attack"] else 1.0

    A: dict[str, Action] = {}
    notes: list[str] = []
    static: dict[str, float] = {}

    def add_static(key, mapping):
        if lv(key) <= 0:
            return
        v = cd.vals(SID[key], lv(key))
        for idx, (field, scale) in mapping.items():
            if idx < len(v) and isinstance(v[idx], (int, float)):
                static[field] = static.get(field, 0.0) + v[idx] * scale

    add_static("EXPLOIT", {0: ("crit", 1.0)})            # +Critical Hit
    add_static("ASTANCE", {0: ("crit_dmg", 0.01)})       # +Critical Damage Boost
    add_static("IMPACT", {1: ("double", 0.01)})
    # Rear Smite: Back Attack Boost + PvE Boost (the Assassin is behind the boss)
    if lv("REAR") > 0:
        rv = cd.vals(SID["REAR"], lv("REAR"))
        static["amp_pve"] = static.get("amp_pve", 0.0) + \
            (rv[0] / 100.0 if ASSUME["back_attack"] else 0.0) + rv[1] / 100.0
    # Exploit Weakness: chance for +Attack% on crit, averaged over its high uptime
    exploit_pct = 0.0
    ec_chance = ec_f = ec_c = 0.0
    ec_icd = 1.0
    if lv("EXPLOIT") > 0:
        ev = cd.vals(SID["EXPLOIT"], lv("EXPLOIT"))
        exploit_pct = (ev[2] / 100.0) * ASSUME["exploit_attack_uptime"]
        static["attack_pct"] = static.get("attack_pct", 0.0) + exploit_pct
        # "{4}% chance to summon up to 5 clones on landing a Critical Hit", each hitting for {5}, once a second;
        # the recorded clones were 2.5 % of the damage
        ec_chance, ec_icd = float(ev[4]) / 100.0, ms(ev[8]) if len(ev) > 8 else 1.0
        ec_f, ec_c = float(ev[5][0]), float(ev[5][1]) / 100.0
    # Determination (passive): extra damage on landing an attack while the target is below its HP threshold,
    # once per its own cooldown; the recorded Assassin's boss fights put it at 1.8% of the damage.
    de_f = de_c = de_win = 0.0
    de_icd = 1.0
    if lv("DETERM") > 0:
        dv = cd.vals(SID["DETERM"], lv("DETERM"))
        de_f, de_c = float(dv[0][0]), float(dv[0][1]) / 100.0
        de_win, de_icd = float(dv[2]) / 100.0, ms(dv[3]) if len(dv) > 3 else 1.0

    # The Insignias (Season 2: the Assassin's own, up to five, each gain renewing them for 15 s, the duration Exploit
    # Weakness's tooltip gives its clones' Insignia) and Bloodlust (Ambush's tooltip: 7 s, up to three stacks, +2 %
    # Double Chance a stack, renewed by each gain). Both are counted in the simulation's kit state; the "insignia" buff
    # lets Insignia Explosion be pressed while any is up (0.2.519).
    ins_dur = ASSUME["insignia_duration"]
    if lv("EXPLOIT") > 0 and len(ev) > 7 and isinstance(ev[7], dict):
        ins_dur = ms(ev[7])

    def insignias(sim):
        count, until = sim.kit_state.get("insignia", (0, 0.0))
        return count if until > sim.t else 0

    def gain_insignias(sim, n):
        sim.kit_state["insignia"] = (min(5, insignias(sim) + n), sim.t + ins_dur)
        sim.buff("insignia", ins_dur)

    def spend_insignias(sim, keep):
        n = insignias(sim)
        left = min(n, keep)
        sim.kit_state["insignia"] = (left, sim.kit_state["insignia"][1] if left else sim.t)
        if not left:
            sim.buff("insignia", 0.0)
        return n

    bv = cd.vals(SID["AMBUSH"], max(1, lv("AMBUSH")))
    bl = (ms(bv[2]), float(bv[3]) / 100.0) if len(bv) > 3 and isinstance(bv[2], dict) else None
    bl_tip = cd.skills[SID["AMBUSH"]].get("tip") or ""
    bl_max = int(m.group(1)) if (m := re.search(r"Up to (\d+) Bloodlust stacks", bl_tip)) else 3

    def bloodlust(sim, seconds=None):
        if bl is None:
            return
        stacks, until = sim.kit_state.get("bloodlust", (0, 0.0))
        stacks = min(bl_max, (stacks if until > sim.t else 0) + 1)
        lasts = bl[0] if seconds is None else seconds
        sim.kit_state["bloodlust"] = (stacks, sim.t + lasts)
        sim.buff("bloodlust", lasts, {"double": bl[1] * stacks})

    # Apply Poison DoT + Ambush Stance on-move proc (hooks) -------------------
    po_f = po_c = po_ticks = 0.0
    po_chance = po_icd = 0.0
    if lv("POISON") > 0:
        pv = cd.vals(SID["POISON"], lv("POISON"))
        # its chance first, then the Poison's duration (the first time), its damage (the first pair) and the cooldown
        # (the last time): Season 2 put three values ahead of the duration (Potion and HP absorption cuts; 0.2.519)
        times = [ms(x) for x in pv if isinstance(x, dict)]
        pair = next(x for x in pv if isinstance(x, list))
        po_chance, po_icd = float(pv[0]) / 100.0, times[-1]
        dur = times[0]
        po_ticks = max(1.0, dur)       # one tick per second
        # the client lists the value as the total over the duration; spread per tick
        po_f, po_c = float(pair[0]) / po_ticks, float(pair[1]) / 100.0 / po_ticks
        po_dur = dur
    am_chance = am_f = am_c = am_icd = 0.0
    if lv("AMBSTANCE") > 0:
        av = cd.vals(SID["AMBSTANCE"], lv("AMBSTANCE"))
        am_chance, am_icd = float(av[0]) / 100.0, ms(av[3])
        am_f, am_c = float(av[1][0]), float(av[1][1]) / 100.0

    def hook(sim, t, info):
        if "proc" in info["tags"] or "dot" in info["tags"]:
            return
        if po_f and sim.proc("apply_poison", po_chance, po_icd, t):
            sim.dot("apply_poison", "Apply Poison", po_f, po_c, 1.0, po_dur)
        if am_f and sim.proc("ambush_stance", am_chance, am_icd, t):
            sim.hit("Ambush Stance", am_f, am_c, tags=("proc",))
        if de_f and sim.target.hp_pct(t, sim.cfg.duration) <= de_win and sim.proc("determination", 1.0, de_icd, t):
            sim.hit("Determination", de_f, de_c, tags=("proc",))
        if ec_f:                  # Exploit Weakness's clones on a crit; Illusive Clone Lv 15 raises their chance by half
            staggered = sim.target.stagger_crit and any(s <= t < e for s, e in sim.target.stagger_windows)
            p = 1.0 if staggered else crit_probability(sim.base, sim.target, extra=sim.stat_mods(t).get("crit", 0.0))
            boost = 1.5 if st("ICLONE", 15) and sim.has_buff("illusive_clone") else 1.0
            if sim.proc("exploit_clones", ec_chance * boost * p, ec_icd, t):
                k = ASSUME["exploit_clone_hits"]
                sim.hit("Exploit Weakness", ec_f * k, ec_c * k, n=2, tags=("proc",))
                gain_insignias(sim, 1)    # "each clone ... grants 1 Insignia": one a proc (Season 2)

    # ----------------------------------------------------------------- actives
    qs_f, qs_c = dmg("QS")

    def skill_crit(sim, share):
        """An option's "+N% skill Critical Hit": N % more of the Critical Hit stat on the skill's hits."""
        return {"crit": share * (sim.base.crit_stat + sim.stat_mods(sim.t).get("crit", 0.0))}

    def qs_cast(sim, a):
        # Season 2: Lv 16 "Ignores Block and Evasion" (a certain Critical Hit as well before), Lv 12 "+30% skill
        # Critical Hit" (it took 1 s off Insignia Explosion's cooldown before), on the combo's three hits (0.2.519)
        tags = ("noparry",) if has("QS", 5) else ()
        mods = dict(skill_crit(sim, 0.30)) if has("QS", 4) else {}
        if has("QS", 3):
            mods["multihit"] = 0.5
        sim.hit("Quick Slice", qs_f, qs_c, tags=tags, mods=mods or None)
        # Quick Slice is the first step of the melee combo string; Swift Slice and
        # Breaking Slice follow from it (together ~13% of real damage, previously dropped).
        sw = ASSUME["swift_frac"]
        br = ASSUME["breaking_frac"]
        crit = skill_crit(sim, 0.30) if has("QS", 4) else None
        sim.hit("Swift Slice", qs_f * sw, qs_c * sw, tags=tags, mods=crit)
        sim.hit("Breaking Slice", qs_f * br, qs_c * br, tags=tags, mods=crit)
        sim.gain_mp(100 * (1.2 if has("QS", 1) else 1.0))
    A["quick_slice"] = Action("quick_slice", "Quick Slice", SID["QS"], TIMING["quick_slice"],
                              on_cast=qs_cast, is_filler=True)

    ro_f, ro_c = dmg("ROAR")

    def roar_cast(sim, a):
        # Season 2: Lv 16 "+300 skill Accuracy and +30% skill Critical Hit" (the Accuracy is left out: the model takes
        # Accuracy from the character's stats only); Lv 8 gains an Insignia only on a player (0.2.519)
        crit = skill_crit(sim, 0.30) if has("ROAR", 5) else None
        sim.hit("Savage Roar", ro_f, ro_c, mods=crit)
        if has("ROAR", 4):
            sim.reduce_cd("shadowstrike", 1.0)
        # its chain, Savage Back Kick, pressed after it (recorded 0.4 s after the Roar): its hit is its ratio of a Roar
        # hit, the per-hit flat add (Penetration) included on both sides; since Season 2 it gains an Insignia, and
        # Savage Smash, the second step, is gone
        add = sim.base.flat_add + sim.stat_mods(sim.t).get("flat_add", 0.0)
        for (ratio, n), name, delay in zip(ASSUME["roar_chain"], ("Savage Back Kick",), (0.4,)):
            sim.hit(name, (ratio * (ro_f + add) - add) * n, ro_c * ratio * n, n=max(1, round(n)), delay=delay, spread=0.3,
                    mods=crit)
        gain_insignias(sim, 1)
    # Savage Roar opens its chain, whose Savage Back Kick gains the Insignia; the recorded Assassin pressed it once per
    # 8 s of boss time (in bursts 2.3 s apart), so it keeps a cadence rather than being the filler (Quick Slice's combo is).
    A["savage_roar"] = Action("savage_roar", "Savage Roar", SID["ROAR"], TIMING["savage_roar"] + TIMING["roar_chain"],
                              cooldown=ASSUME["savage_roar_cadence"],
                              skill_speed=0.2 if has("ROAR", 2) else 0.0, on_cast=roar_cast)

    # Ambush (Back attack bonus). Season 2: Bloodlust on use, and its Lv 8 option "+20% additional Back Attack damage
    # increase" where it engraved two Insignias (0.2.519)
    am2_f, am2_c = dmg("AMBUSH")
    am_back = back + (0.20 if has("AMBUSH", 1) and ASSUME["back_attack"] else 0.0)

    def ambush_cast(sim, a):
        sim.hit("Ambush", am2_f, am2_c, mult=am_back)
        bloodlust(sim)
    # Its level-16 option "+2 consecutive uses" makes three presses a cooldown, as the player-target kit and the
    # tooltip reading already count it (0.2.557); each press is a hit and a Bloodlust stack.
    A["ambush"] = Action("ambush", "Ambush", SID["AMBUSH"], TIMING["ambush"],
                         cooldown=cd.cd(SID["AMBUSH"], lv("AMBUSH")), mp=cd.mp(SID["AMBUSH"], lv("AMBUSH")),
                         uses=3 if has("AMBUSH", 5) else 1, on_cast=ambush_cast)

    # Heart Gore (crit-triggered). Before Season 2 the recorded Assassin pressed it 19.5 times a minute for 28 % of the
    # damage (0.2.368): its Lv 16 effect reset the cooldown on a crit, and Illusive Clone removed it. Season 2 (0.2.519):
    # three casts a cooldown ("Can be used up to 3 consecutive times"; Lv 16 "+2 consecutive uses"), 80 % more damage
    # while Bloodlust lasts, Lv 8 "+30% damage on landing a Back Attack"; an Insignia Explosion spending five
    # Insignias resets the cooldown. The cooldown is 5 s (``heart_gore_cooldown``: Season 2's data gives none). Lv 8
    # "Critical Hit on targets inflicted with Impact-type status" is left out: the kit tracks no Impact on the boss.
    hg_f, hg_c = dmg("HGORE")
    hg_tip = cd.skills[SID["HGORE"]].get("tip") or ""
    hg_casts = int(m.group(1)) if (m := re.search(r"up to (\d+) consecutive times", hg_tip)) else 1
    if has("HGORE", 5) and (m := re.fullmatch(r"\+(\d+) consecutive uses?", _spec_text(cd, SID["HGORE"], 5).strip())):
        hg_casts += int(m.group(1))
    hg_lust = 1.0 + float(m.group(1)) / 100.0 if (m := re.search(r"Deals (\d+)% more damage while Bloodlust", hg_tip)) else 1.0
    hg_back = 1.30 if has("HGORE", 2) and ASSUME["back_attack"] else 1.0

    def hgore_cast(sim, a):
        tags = ("multi",) if has("HGORE", 4) else ()
        mult = hg_back * (hg_lust if sim.has_buff("bloodlust") else 1.0)
        sim.hit("Heart Gore", hg_f, hg_c, mult=mult, tags=tags)
        sim.gain_mp(100)
    A["heart_gore"] = Action("heart_gore", "Heart Gore", SID["HGORE"], TIMING["heart_gore"],
                             cooldown=cd.cd(SID["HGORE"], lv("HGORE")) or ASSUME["heart_gore_cooldown"],
                             uses=hg_casts, on_cast=hgore_cast)

    # Shadowstrike (Stun -> gates Shadow Fall; +Critical Damage buff)
    sk_f, sk_c = dmg("SSTRIKE")

    def sstrike_cast(sim, a):
        sim.hit("Shadowstrike", sk_f, sk_c, mult=back)
        if has("SSTRIKE", 2):
            sim.buff("shadowstrike_cd", 10.0, {"crit_dmg": 0.20})
        if ASSUME["boss_breakable"]:
            sim.debuff("incap", 3.0 + (1.0 if has("SSTRIKE", 1) else 0.0))
    A["shadowstrike"] = Action("shadowstrike", "Shadowstrike", SID["SSTRIKE"], TIMING["shadowstrike"],
                               cooldown=cd.cd(SID["SSTRIKE"], lv("SSTRIKE")), mp=cd.mp(SID["SSTRIKE"], lv("SSTRIKE")),
                               on_cast=sstrike_cast)

    # Whirlwind Slice
    wh_f, wh_c = dmg("WHIRL")

    def whirl_cast(sim, a):
        mods = {"multihit": 0.5} if has("WHIRL", 1) else None
        sim.hit("Whirlwind Slice", wh_f, wh_c, mods=mods)
    A["whirlwind_slice"] = Action("whirlwind_slice", "Whirlwind Slice", SID["WHIRL"], TIMING["whirlwind_slice"],
                                  cooldown=cd.cd(SID["WHIRL"], lv("WHIRL")), on_cast=whirl_cast)

    # Flash Slice. Its level-12 specialization "+1 consecutive use" makes two presses a cooldown: the recorded
    # Assassin who took it pressed it a second time within a second 22 times in 124 gaps (and within 4 s 35 times),
    # where its 10 s cooldown alone allows none (docs/methodology.md "The Assassin's Flash Slice and Storm Slice").
    fl_f, fl_c = dmg("FLASH")
    A["flash_slice"] = Action("flash_slice", "Flash Slice", SID["FLASH"], TIMING["flash_slice"],
                              cooldown=cd.cd(SID["FLASH"], lv("FLASH")), mp=cd.mp(SID["FLASH"], lv("FLASH")),
                              uses=2 if has("FLASH", 4) else 1,
                              on_cast=lambda sim, a: sim.hit("Flash Slice", fl_f, fl_c))

    # Infiltrate (Back; Dark Strike chain)
    inf_f, inf_c = dmg("INFIL")

    def infil_cast(sim, a):
        sim.hit("Infiltrate", inf_f, inf_c, mult=back)
        if has("INFIL", 4):
            k = ASSUME["chain_frac"]
            sim.hit("Dark Strike", inf_f * k, inf_c * k, mult=back, delay=TIMING["chain_followup"])
    A["infiltrate"] = Action("infiltrate", "Infiltrate", SID["INFIL"], TIMING["infiltrate"],
                             cooldown=cd.cd(SID["INFIL"], lv("INFIL")), on_cast=infil_cast)

    # Shadow Fall (needs Stun)
    sf_f, sf_c = dmg("SFALL")
    sf_cd = cd.cd(SID["SFALL"], lv("SFALL")) - (5 if has("SFALL", 3) else 0)

    def sfall_cast(sim, a):
        sim.hit("Shadow Fall", sf_f, sf_c)      # its Lv 8 option is "+10m range" since Season 2 (it engraved three)
    A["shadow_fall"] = Action("shadow_fall", "Shadow Fall", SID["SFALL"], TIMING["shadow_fall"],
                              cooldown=sf_cd, mp=cd.mp(SID["SFALL"], lv("SFALL")),
                              requires=("incap",), on_cast=sfall_cast)

    # Storm Rampage, usable only on a staggered boss: one train of presses a stagger (0.2.380), as every class's stagger
    # skill. Its Lv 16 option takes a second off every cooldown at each hit (Illusive Clone came back every 46 s against
    # its 53 s cooldown: 60 s since the global patch of 28 October 2026, less the recorded Assassin's 11.1 % Cooldown
    # Reduction; 0.2.368 compared it with the 90 s before); its Lv 12 Multi-Hit lands four extra hits inside each hit's
    # record, not the hits of a fifth that follow each one inside an Illusive Clone window (the clone's, as on every
    # skill)
    add_stagger_skill(A, build, cd, L, SID["STORM"], "storm_rampage", hits=ASSUME["storm_rampage_hits"],
                      hit=ASSUME["storm_rampage_hit"], cast=TIMING["storm_rampage"])

    # Insignia Explosion: spends the Assassin's Insignias and hits for the count it spends, its tooltip's damage for one
    # to five (v[3], v[6], ... v[15]); Lv 8 keeps two of them; five at once reset Heart Gore's cooldown (Season 2), and it
    # is pressed whenever one is up and its cooldown (5 s since Season 2, Lv 16 "-2s cooldown") allows (0.2.519)
    iv = cd.vals(SID["INSIG"], max(1, lv("INSIG")))
    ins_keep = 2 if has("INSIG", 3) else 0
    ins_cut = float(m.group(1)) if has("INSIG", 5) and (m := re.search(r"-(\d+)s cooldown", _spec_text(cd, SID["INSIG"], 5))) else 0.0
    ins_resets = "Resets [Heart Gore] cooldown when 5 Insignias are consumed" in (cd.skills[SID["INSIG"]].get("tip") or "")

    def ins_damage(n):
        idx = 3 + 3 * (n - 1)
        return (float(iv[idx][0]), float(iv[idx][1]) / 100.0) if 0 < n and idx < len(iv) else dmg("INSIG")

    def insig_cast(sim, a):
        n = spend_insignias(sim, ins_keep)
        f, c = ins_damage(max(1, n))
        mods = {"multihit": 0.5} if has("INSIG", 2) else None
        sim.hit("Insignia Explosion", f, c, mods=mods)
        if n >= 5 and ins_resets:
            sim.reset_cd("heart_gore")
    A["insignia_explosion"] = Action("insignia_explosion", "Insignia Explosion", SID["INSIG"],
                                     TIMING["insignia_explosion"],
                                     cooldown=cd.cd(SID["INSIG"], lv("INSIG")) - ins_cut,
                                     mp=cd.mp(SID["INSIG"], lv("INSIG")), requires=("insignia",), on_cast=insig_cast)

    # ------------------------------------------------------------- stigmas
    # Illusive Clone: for its duration the clone "deals 20% of damage dealt as extra damage" (until Season 2 Heart Gore
    # had no cooldown meanwhile too): every hit of an active skill is followed by a hit of a fifth of it (0.2.383; recorded 0.16 s after its
    # hit at 0.20 of it, one to a hit, the woven basic steps', Storm Rampage's and the Savage Roar chain's too), never a
    # passive's proc or a damage-over-time tick. The game records the echo under the skill's own id; the model counts
    # it as the clone's (``as_source`` keeps the recorded attribution for comparisons with recorded fights).
    # The clone's own hits come on top (``clone_echo``); Lv 10 adds Critical Damage Boost, Lv 15 raises Exploit
    # Weakness's effects by half, Lv 20 adds the Clone Attack hits on crits (``clone_attack_echo``).
    if stig("ICLONE"):
        iv = cd.vals(SID["ICLONE"], build.stigmas[SID["ICLONE"]])
        ic_share, ic_dur = float(iv[0]) / 100.0, ms(iv[1])

        def iclone_cast(sim, a):
            stats = {}
            if st("ICLONE", 10):
                stats["crit_dmg"] = 0.20
            if st("ICLONE", 15) and exploit_pct:
                stats["attack_pct"] = exploit_pct * 0.5
            sim.buff("illusive_clone", ic_dur, stats)
            sim.echo("Illusive Clone", ic_share, ic_dur, skip=("proc", "dot"), key="illusive_clone_share", as_source=True)
            sim.echo("Illusive Clone", ASSUME["clone_echo"], ic_dur)
            if st("ICLONE", 20):
                sim.echo("Clone Attack", ASSUME["clone_attack_echo"], ic_dur)
        A["illusive_clone"] = Action("illusive_clone", cd.skills[SID["ICLONE"]]["name"], SID["ICLONE"], TIMING["stigma"],
                                     cooldown=cd.cd(SID["ICLONE"], build.stigmas[SID["ICLONE"]]),
                                     mp=cd.mp(SID["ICLONE"], build.stigmas[SID["ICLONE"]]), on_cast=iclone_cast)
    _build_stigmas(A, build, cd, stig, st, back, notes, lv, gain_insignias, bloodlust)

    policy = _policy(A, filler)
    fallback_to_generic(A, policy, build, cd, notes)
    add_weave(A, WEAVE, qs_f, qs_c, mp=100 * (1.2 if has("QS", 1) else 1.0), skip=("quick_slice",))
    return Kit(actions=A, hooks=[hook], cond_mods=[], static=static, policy=policy,
               filler=filler, notes=notes, levels=L)


def _build_stigmas(A, build, cd, stig, st, back, notes, lv, gain_insignias, bloodlust):
    def sdmg(key):
        v = cd.vals(SID[key], build.stigmas[SID[key]])
        f, c = v[0]
        return float(f), float(c) / 100.0

    # Swift Contract: +Combat Speed buff; its Lv 10 and 15 effects raise two passives by half for the duration, and since
    # Season 2 its Lv 5 one gives +10 % Weapon Damage Boost (it cut the MP cost before; 0.2.519)
    if stig("SWIFT"):
        sv = cd.vals(SID["SWIFT"], build.stigmas[SID["SWIFT"]])
        stats = {"combat_speed": sv[0] / 100.0 + (0.10 if st("SWIFT", 20) else 0.0)}
        if st("SWIFT", 5) and "Weapon Damage Boost" in _spec_text(cd, SID["SWIFT"], 1):
            stats["weapon_amp"] = 0.10
        if st("SWIFT", 10) and lv("REAR") > 0:          # "x1.5 [Rear Smite] effect": its Back Attack and PvE Boost
            rv = cd.vals(SID["REAR"], lv("REAR"))
            stats["amp"] = 0.5 * ((rv[0] / 100.0 if ASSUME["back_attack"] else 0.0) + rv[1] / 100.0)
        if st("SWIFT", 15) and lv("ASTANCE") > 0:       # "x1.5 [Assault Stance] effect": its Critical Damage Boost
            stats["crit_dmg"] = 0.5 * cd.vals(SID["ASTANCE"], lv("ASTANCE"))[0] / 100.0
        A["swift"] = Action("swift", cd.skills[SID["SWIFT"]]["name"], SID["SWIFT"], TIMING["stigma"],
                            cooldown=cd.cd(SID["SWIFT"], build.stigmas[SID["SWIFT"]]),
                            on_cast=lambda sim, a, s=stats: sim.buff("swift", ms(sv[1]) if isinstance(sv[1], dict) else 20.0,
                                                                     dict(s)))

    # Season 2 (0.2.519): Savage Fang gains five Insignias on use (it engraved them on the target) and its Lv 5 option
    # gives Bloodlust for 7 s; Shadowstep's Lv 10 option gains one Insignia on use (it engraved five); Triniel's Dagger's
    # Lv 10 option is "+20% additional Back Attack damage increase" (it took 10 % off every cooldown on hit) and its Lv 15
    # "-15s cooldown"; Assault Ambush takes no cooldown reduction and casts 50 % faster (every class's Assault skill).
    for key in ("TRINIEL", "SFANG", "SMOKE", "AAMBUSH", "SSTEP", "TSHADOW", "AERIAL"):
        if not stig(key):
            continue
        akey = key.lower()
        f, c = sdmg(key)
        behind = back if key in ("TRINIEL",) else 1.0
        if key == "TRINIEL" and st("TRINIEL", 10) and ASSUME["back_attack"] and "Back Attack" in _spec_text(cd, SID[key], 2):
            behind += 0.20
        cooldown = cd.cd(SID[key], build.stigmas[SID[key]])
        if key == "TRINIEL" and st("TRINIEL", 15) and _spec_text(cd, SID[key], 3).strip() == "-15s cooldown":
            cooldown -= 15.0
        assault = key == "AAMBUSH" and "Unaffected by cooldown reduction" in (cd.skills[SID[key]].get("tip") or "")

        def nuke(sim, a, key=key, f=f, c=c, behind=behind):
            tags = ()
            if (key == "SFANG" and st("SFANG", 20)) or (key == "TSHADOW" and st("TSHADOW", 15)):
                tags = ("crit",)
            sim.hit(a.name, f, c, mult=behind, tags=tags)
            if key == "SFANG":
                gain_insignias(sim, 5)
                if st("SFANG", 5):
                    bloodlust(sim, 7.0)
            elif key == "SSTEP" and st("SSTEP", 10):
                gain_insignias(sim, 1)
            if key == "SFANG" and st("SFANG", 15):
                sim.buff("savage_fang", 10.0, {"amp": 0.10})
            elif key == "AAMBUSH" and st("AAMBUSH", 5):
                sim.buff("assault_ambush", 5.0, {"attack_pct": 0.20})
        A[akey] = Action(akey, cd.skills[SID[key]]["name"], SID[key], TIMING["stigma"], cooldown=cooldown,
                         mp=cd.mp(SID[key], build.stigmas[SID[key]]), on_cast=nuke,
                         affected_by_cdr=not assault, skill_speed=0.5 if assault else 0.0)


def _policy(actions: dict, filler: str) -> list:
    order = ["storm_rampage", "illusive_clone", "swift", "sfang", "aambush", "triniel", "smoke", "sstep", "tshadow", "aerial",
             "shadowstrike", "shadow_fall", "insignia_explosion", "ambush", "heart_gore",
             "infiltrate", "whirlwind_slice", "flash_slice", "savage_roar"]
    pol = [k for k in order if k in actions]
    pol.append(filler)
    return pol
