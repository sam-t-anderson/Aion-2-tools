"""Templar kit built from the global client's skill tables.

What the tooltip-driven generic kit misses for a Templar, and this kit adds:

* **Judgment windows (Season 2).**  Shield Smite and Doom Shield reset Judgment's
  cooldown and *trigger* it for the time their tooltips give (5 s); Judgment,
  three presses a 7 s cooldown (five with its level-16 option), is the
  Templar's primary nuke, fired in those windows rather than freely or never.
  Its options add damage on consecutive presses and Power of Judgment.
* **Pummel and Punishing Strike.**  Pummel lands three strikes and opens its
  chain press, Punishing Strike, which the client data does not list: per press
  it is measured from recorded fights.
* **The basic-attack chain** (Vicious Strike -> Decisive Strike -> Desperate
  Strike) one step a press when pressed on its own, and woven between skills
  the way the recorded Templars play it.
* **Executor.**  Punishment (an instant press since Season 2) grants +PvE Damage
  Boost for 20s — a high-uptime amp buff the generic kit cannot see.
* **Self crowd control gating Annihilate.**  Shield Smite / Shield Rush stun
  the target (Doom Shield knocks it down); Annihilate is only usable then.
* **The on-hit passives** Punishing Benediction (bonus-damage proc) and
  Insulting Roar (+Attack on a front attack, effectively permanent: about half a
  Templar's recorded boss hits land from the front), plus Fury's front-attack
  boost and, in a boss fight, its PvE Damage Boost on Block.
* **The support stigmas** (0.2.320): Taunt's Shrink lowers the target's PvE
  Damage Tolerance from stigma level 5, Noble Armor multiplies Insulting Roar
  (level 10) and Fury (level 15) by 1.5, and Battlefield Banner's
  specializations add Multi-Hit and Weapon Damage Boost.
* **Two specializations measured from the recordings** (0.2.320): Annihilate's
  "+100% damage to targets with Incapacitated Immunity" applies to a dungeon
  boss, and Punishment's damage over time ticks six times in 3 s.

Every damage number is read from ``data/global/classes/templar.json``; only the
things the client does not expose live in :data:`TIMING` / :data:`ASSUME`.
"""
from __future__ import annotations

import re

from ..sim.engine import Action
from .base import Build, ClassData
from .common import Kit, add_stagger_skill, add_weave, fallback_to_generic, ms, spec_options  # noqa: F401

__all__ = ["build_kit", "spec_options"]

SID = dict(
    VIC=12010000, PUM=12040000, POACH=12130000, SMITE=12100000, JUDG=12240000,
    FLASH=12340000, DEBIL=12270000, WARD=12350000, SRUSH=12430000, ANNI=12300000,
    PUNISH=12090000, DEFI=12260000,
    EHP=12710000, WSHIELD=12720000, PBEN=12730000, IRON=12740000, GSEAL=12750000,
    IMPACT=12760000, ROAR=12770000, FURY=12780000, SURVWILL=12790000, BPAIN=12800000,
    SECOND=12190000, GRAPPLE=12220000, ELP=12310000, NEZ=12320000, AFURY=12700000,
    DOOM=12070000, BANNER=12450000, SPROT=12110000, NOBLE=12230000, EXEC=12410000, TAUNT=12120000,
)
PUNISHING_STRIKE = 12060000     # Pummel's chain press; the client data names it only in Pummel's specs

#: Action time of each skill in seconds at 0% Combat Speed (not in the client
#: data).  Measured (0.2.315) from the recorded casts of five global Templars in
#: the log server's uploads: the median time from a press to that player's next
#: press (gaps up to 1.5 s) plus the basic-attack steps woven in after it, less
#: the 30 ms latency, at the typical build's Combat Speed — see
#: docs/methodology.md "Measured action times".  ``vicious_strike`` is a step of
#: the basic-attack chain pressed on its own: the recorded Templars weave the
#: chain between skills, and pressed it on its own for 26 steps by six Templars
#: (0.2.317; 0.45 s a step, 0.54 s from the first 14), ``punishing_strike`` the
#: Pummel chain press, ``punishment`` its release: Season 2 made it an instant
#: press, and the recorded full charge and release took 1.56 s, 0.95 s of it the
#: charge (0.2.521),
#: ``doom`` and ``taunt`` those stigmas and ``stigma`` the other stigma presses
#: pooled.  ``chain_followup`` is the chain hit's delay, not an action time.  Measured again
#: (0.2.355) from 72 Templars in 970 boss fights: the fastest quarter of the players' own times
#: reproduces these within 0.03 s, except ``poach`` (0.43, was 0.50).
TIMING = {
    "vicious_strike": 0.46, "pummel": 0.63, "punishing_strike": 0.57, "shield_smite": 0.34,
    "judgment": 0.56, "debilitating_smash": 0.53, "warding_strike": 0.35, "shield_rush": 0.32,
    "annihilate": 0.35, "punishment": 0.61, "chain_followup": 0.55, "stigma": 0.41,
    "doom": 0.35, "taunt": 0.62, "poach": 0.43,
    "flash_rampage": 3.25,        # the presses of a stagger, 21.2 hits at 0.143 s each (0.2.379; docs/methodology.md
                                  #   "The stagger skills from the recordings")
}

ASSUME = {
    "boss_breakable": True,       # training boss can be stunned/knocked down (gates Annihilate)
    "boss_incap_immune": True,    # a dungeon boss has Incapacitated Immunity (Annihilate's third spec; 0.2.320)
    "judgment_window": 2.0,       # seconds Judgment stays usable after a trigger whose tooltip gives no number
    # Judgment since Season 2 (0.2.521): the patch notes give its cooldown, 7 s (5 s before), which the data leaves
    # out for a skill its base presses several times in a row, as the Assassin's Heart Gore; consecutive presses
    # count within 3 s ("The consecutive cast window is 3s"); the level-8 option's "additional damage of 25-100 %
    # based on the number of consecutive uses" is taken as 25 % a press after the first, at most 100 % (the fifth);
    # Power of Judgment (level 16, after three consecutive presses): +20 % Attack and +10 % Front Attack Damage
    # Boost for 10 s, the notes' numbers.
    "judgment_cooldown": 7.0,
    "judgment_chain_window": 3.0,
    "judgment_chain_bonus": 0.25,
    "power_of_judgment": (10.0, {"attack_pct": 0.20, "front_amp": 0.10}),
    "chain_frac": 1.5,            # Threatening Blow (Vicious Strike chain); community parses put
                                  #   detected chains at ~1.4-1.9x, so 1.5 (was 0.85) class-wide
    "punishing_frac": 1.05,       # Punishing Strike per press vs Pummel's (three strikes): 1.17 measured (0.2.315;
                                  #   3.52x one strike in plain boss hits, 3.50-3.58 across five Templars), less the
                                  #   patch notes' "PvE damage reduced by approximately 10%" for Season 2 (0.2.521)
    "extra_damage_frac": 0.30,    # "Extra damage on hit" specs that give no number
    # Fury's "+PvE Damage Boost ... for the caster and party members on Block" (20 s): up 29% of a boss fight on the
    # party members recording beside a Templar (31 fights, 9 Templars) and 33% on the Templars (29 fights; 0.2.320).
    # A training dummy never attacks, so there it is never up.
    "fury_block_uptime": 0.30,
    # Shield Rush only "after using [Dodge] or while flying": the recorded Templars press it 0.93 times a minute of
    # boss fight, against 4.5 dodges (29 fights, 0.2.320), so the model presses it no oftener.
    "shield_rush_per_minute": 0.93,
    # MP a basic-chain step restores. Its tooltip says 100, as the Gladiator's Keen Strike does; the recording
    # Gladiators' readings rise 150 a step (180 with the same +20% specialization; 0.2.319), so the Templar took
    # that value (0.2.320). A level-27 Templar's own readings confirm it (0.2.323): a Vicious Strike step +150, and
    # +199 with a 50 regeneration tick in between; the other steps sat at full MP.
    "step_mp": 150,
    # Punishment's second specialization, "Inflicts Damage over Time to target on hit": in the 11 recorded boss fights of
    # Templars who take it, every press puts 6 ticks on each target it hits, 0.5 s apart over 3 s, each 0.076 of the
    # press's plain hit (44 presses), and no tick crits (0.2.320).
    "punish_dot_tick": 0.076,
    # Flash Rampage, usable only on a staggered boss: pressed back to back once the opening skills are out, one train
    # of presses a stagger (0.2.379; 3 Templars, 36 staggers, every fight counted once over its uploads):
    "flash_rampage_hits": 21.2,   # hits a stagger (four a press, 0.15 s apart)
    "flash_rampage_hit": 0.27,    # each hit against the tooltip's value, measured against a plain Vicious Strike (the
                                  #   tooltip split evenly over a press's four hits would be 0.25)
}

#: The basic-attack chain's three steps (name, share of the woven steps, damage per press against
#: Vicious Strike), the woven steps after each press and after any press recorded too rarely (the
#: median of the per-skill rates), from the recorded Templars (0.2.315; docs/methodology.md
#: "Woven basic attacks").  Each step restores ``ASSUME["step_mp"]``, as the other classes' steps
#: do (no recorded Templar made the recording, so their MP readings are not in the logs).
WEAVE = {
    "steps": (("Vicious Strike", 0.38, 1.00), ("Decisive Strike", 0.33, 1.18), ("Desperate Strike", 0.29, 1.41)),
    "after": {"pummel": 0.53, "punishing_strike": 0.49, "judgment": 0.19, "shield_rush": 0.26, "poach": 0.24,
              "punishment": 0.17, "taunt": 0.07, "debilitating_smash": 0.03, "shield_smite": 0.01,
              "warding_strike": 0.02, "doom": 0.02, "annihilate": 0.0, "flash_rampage": 0.11},
    "per_press": 0.17,
}


def build_kit(build: Build, cd: ClassData, filler: str = "vicious_strike") -> Kit:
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

    add_static("PBEN", {0: ("crit", 1.0)})               # Punishing Benediction: +Critical Hit
    roar_atk = float(cd.vals(SID["ROAR"], lv("ROAR"))[1]) / 100.0 if lv("ROAR") > 0 else 0.0
    fury_v = cd.vals(SID["FURY"], lv("FURY")) if lv("FURY") > 0 else None
    fury_front, fury_pve = (float(fury_v[0]) / 100.0, float(fury_v[1]) / 100.0) if fury_v else (0.0, 0.0)
    add_static("IMPACT", {1: ("double", 0.01)})
    add_static("FURY", {0: ("front_amp", 0.01)})          # Front Attack Damage Boost (its own bucket)
    # Insulting Roar: +Attack% on a front attack with a short internal cooldown that is
    # shorter than the buff; with about half the Templar's boss hits from the front
    # (recorded), it is effectively always up.
    add_static("ROAR", {1: ("attack_pct", 0.01)})

    # Punishing Benediction proc: chance to deal extra damage on landing an attack (icd 1s)
    pb_chance = pb_f = pb_c = pb_icd = 0.0
    if lv("PBEN") > 0:
        pv = cd.vals(SID["PBEN"], lv("PBEN"))
        pb_chance, pb_icd = float(pv[1]) / 100.0, ms(pv[4])
        pb_f, pb_c = float(pv[2][0]), float(pv[2][1]) / 100.0

    noble_fury = st("NOBLE", 15)

    def fury_block(sim, t):
        # Fury's PvE Damage Boost on Block, at its recorded uptime, where the boss attacks (not on a dummy);
        # x1.5 while Noble Armor (stigma level 15) lasts.
        if not fury_pve or not sim.target.party_damage:
            return {}
        k = 1.5 if noble_fury and sim.has_buff("noble_armor", t) else 1.0
        return {"amp": fury_pve * ASSUME["fury_block_uptime"] * k}

    def hook(sim, t, info):
        if "proc" in info["tags"] or "dot" in info["tags"]:
            return
        if pb_f and sim.proc("punishing_benediction", pb_chance, pb_icd, t):
            sim.hit("Punishing Benediction", pb_f, pb_c, tags=("proc",))

    # ----------------------------------------------------------------- actives
    # The basic-attack chain pressed on its own (the filler): Vicious Strike -> Decisive Strike ->
    # Desperate Strike, one step a press, each restoring MP. Vicious Strike's specs (Multi-Hit,
    # Warding Strike's cooldown, the Threatening Blow chain) ride its own step. The kit used to
    # deal all three steps in one 0.8 s action, which outdamaged every other skill: the optimized
    # rotation pressed nothing else and never fired Judgment.
    vi_f, vi_c = dmg("VIC")
    vic_mp = ASSUME["step_mp"] * (1.2 if has("VIC", 1) else 1.0)
    vic_ward = _spec_seconds(cd, SID["VIC"], 4, r"-(\d+(?:\.\d+)?)s \[Warding Strike\] cooldown", 1.0)

    def vic_cast(sim, a):
        step, last = sim.chain.get("vicious", (0, -99.0))
        if sim.t - last > sim.cfg.chain_window:
            step = 0
        step = step % len(WEAVE["steps"]) + 1
        sim.chain["vicious"] = (step, sim.t)
        name, _, ratio = WEAVE["steps"][step - 1]
        mods = {"multihit": 0.5} if step == 1 and has("VIC", 3) else None
        sim.hit(name, vi_f * ratio, vi_c * ratio, mods=mods)
        sim.gain_mp(vic_mp)
        if step == 1 and has("VIC", 4):
            sim.reduce_cd("warding_strike", vic_ward)
        if step == 1 and has("VIC", 5):
            k = ASSUME["chain_frac"]
            sim.hit("Threatening Blow", vi_f * k, vi_c * k, delay=TIMING["chain_followup"])
    A["vicious_strike"] = Action("vicious_strike", "Vicious Strike", SID["VIC"], TIMING["vicious_strike"],
                                 on_cast=vic_cast, is_filler=True)

    # Pummel: three strikes for the tooltip's damage (the recorded presses land three hits on a
    # boss 0.1 s apart), opening Punishing Strike. It costs MP (20% less with its first spec).
    pu_f, pu_c = dmg("PUM")
    pu_mult = 1.12 if has("PUM", 3) else 1.0
    pum_mp = cd.mp(SID["PUM"], lv("PUM")) * (0.8 if has("PUM", 1) else 1.0)

    def pummel_cast(sim, a):
        sim.hit("Pummel", pu_f, pu_c, mult=pu_mult)
        sim.buff("pummel_chain", sim.cfg.chain_window)
        if has("PUM", 4):                             # "-1s [Punishment] cooldown on hit"
            sim.reduce_cd("punishment", 1.0)
    # While its chain is open Pummel's key presses Punishing Strike, so Pummel comes back only after that
    # step or once the window lapses (as the Cleric's Earth's Retribution, 0.2.317). The model pressed
    # Pummel back to back: once Punishing Strike cost MP (0.2.323) the optimizer dropped it for Pummels
    # alone, which no player can press.
    A["pummel"] = Action("pummel", "Pummel", SID["PUM"], TIMING["pummel"], mp=pum_mp,
                         on_cast=pummel_cast, is_filler=True, requires=("!pummel_chain",))

    # Punishing Strike: Pummel's chain press, 14% of the recorded Templars' damage and 21% of the KR
    # logs'. 96% of the recorded ones come within 3 s of a Pummel, often with Judgment, Shield Smite
    # or Warding Strike pressed in between. The client data does not list it, so it deals its
    # measured share of Pummel; Pummel's fifth spec adds damage it does not quantify. It costs what
    # Pummel costs: a recording Templar's MP fell 119 at each Pummel and each Punishing Strike
    # alike (0.2.323; Pummel lists 120).
    ps_mult = pu_mult * ASSUME["punishing_frac"] * (1.0 + ASSUME["extra_damage_frac"] if has("PUM", 5) else 1.0)

    def punishing_cast(sim, a):
        sim.buff("pummel_chain", 0.0)                 # spent
        sim.hit("Punishing Strike", pu_f, pu_c, mult=ps_mult)
    A["punishing_strike"] = Action("punishing_strike", "Punishing Strike", PUNISHING_STRIKE,
                                   TIMING["punishing_strike"], mp=pum_mp, requires=("pummel_chain",),
                                   on_cast=punishing_cast, chain_of="pummel")

    # Judgment (primary nuke; usable in the window the trigger skills open). Season 2 (0.2.521): up to three presses
    # a cooldown, the tooltip's "up to 3 consecutive times" (five with the level-16 option's "+2 consecutive use"), on
    # the notes' 7 s cooldown; the level-8 option adds damage on each consecutive press (it added 30 % to every
    # press), the level-12 one +30 % skill Critical Hit (a certain Critical Hit before), and the level-16 one Power of
    # Judgment after three consecutive presses (it removed the cooldown before). The level-8 option on an Impact-type
    # status is left out: the kit tracks no Impact on a boss.
    ju_f, ju_c = dmg("JUDG")
    ju_cd = cd.cd(SID["JUDG"], lv("JUDG")) or ASSUME["judgment_cooldown"]
    ju_uses = _consecutive_uses(cd, SID["JUDG"]) + (_spec_count(cd, SID["JUDG"], 5) if has("JUDG", 5) else 0)
    pj_time, pj_stats = ASSUME["power_of_judgment"]

    def judg_cast(sim, a):
        n, last = sim.kit_state.get("judgment_chain", (0, -99.0))
        n = n + 1 if sim.t - last <= ASSUME["judgment_chain_window"] else 1
        sim.kit_state["judgment_chain"] = (n, sim.t)
        pressed = sim.kit_state.get("judgment_presses", 0) + 1
        sim.kit_state["judgment_presses"] = pressed
        if pressed >= ju_uses:                          # the window's presses are spent: Doom Shield may reset it
            sim.buff("judgment_open", 0.0)
        mods = _skill_crit(sim, 0.30) if has("JUDG", 4) else None
        mult = 1.0 + min(1.0, ASSUME["judgment_chain_bonus"] * (n - 1)) if has("JUDG", 3) else 1.0
        sim.hit("Judgment", ju_f, ju_c, mult=mult, mods=mods)
        if has("JUDG", 5) and n == 3:
            sim.buff("power_of_judgment", pj_time, dict(pj_stats))
    A["judgment"] = Action("judgment", "Judgment", SID["JUDG"], TIMING["judgment"],
                           cooldown=ju_cd, requires=("judgment",), on_cast=judg_cast, uses=ju_uses)

    def trigger_judgment(sim, sid, level):
        """A trigger skill opens Judgment's window for its tooltip's time and, since Season 2, resets its cooldown
        (Shield Smite and Doom Shield); Warding Strike and Shield Rush trigger it no more."""
        window, resets = _judgment_trigger(cd, sid, level)
        if window is None:
            return
        if resets:
            sim.reset_cd("judgment")
            sim.kit_state["judgment_chain"] = (0, -99.0)
            sim.kit_state["judgment_presses"] = 0
            sim.buff("judgment_open", window)
        sim.buff("judgment", window)

    # Shield Smite (Stun -> gates Annihilate; triggers Judgment; Debilitating Smash)
    ss_f, ss_c = dmg("SMITE")
    ss_cd = cd.cd(SID["SMITE"], lv("SMITE"))       # 7 s since Season 2; its level-12 option no longer cuts it

    def smite_cast(sim, a):
        sim.hit("Shield Smite", ss_f, ss_c)
        if ASSUME["boss_breakable"]:
            sim.debuff("incap", 3.0 + (1.0 if has("SMITE", 1) else 0.0))
        trigger_judgment(sim, SID["SMITE"], lv("SMITE"))
    A["shield_smite"] = Action("shield_smite", "Shield Smite", SID["SMITE"], TIMING["shield_smite"],
                               cooldown=ss_cd, mp=cd.mp(SID["SMITE"], lv("SMITE")), on_cast=smite_cast)

    # Debilitating Smash (Defense-down; solid cooldown nuke)
    de_f, de_c = dmg("DEBIL")

    def debil_cast(sim, a):
        tags = ("multi", "noparry") if has("DEBIL", 4) else ()
        sim.hit("Debilitating Smash", de_f, de_c, tags=tags)
    A["debilitating_smash"] = Action("debilitating_smash", "Debilitating Smash", SID["DEBIL"],
                                     TIMING["debilitating_smash"], cooldown=cd.cd(SID["DEBIL"], lv("DEBIL")),
                                     on_cast=debil_cast)

    # Warding Strike (triggers Judgment)
    wa_f, wa_c = dmg("WARD")
    wa_cd = cd.cd(SID["WARD"], lv("WARD")) - (5 if has("WARD", 1) else 0)

    def ward_cast(sim, a):
        sim.hit("Warding Strike", wa_f, wa_c)
        trigger_judgment(sim, SID["WARD"], lv("WARD"))
    A["warding_strike"] = Action("warding_strike", "Warding Strike", SID["WARD"], TIMING["warding_strike"],
                                 cooldown=wa_cd, mp=cd.mp(SID["WARD"], lv("WARD")), on_cast=ward_cast)

    # Shield Rush (Stun; triggers Judgment)
    sr_f, sr_c = dmg("SRUSH")
    sr_cd = cd.cd(SID["SRUSH"], lv("SRUSH")) - (10 if has("SRUSH", 4) else 0)
    sr_dodge = 60.0 / ASSUME["shield_rush_per_minute"]      # only after a Dodge: no oftener than recorded

    def srush_cast(sim, a):
        sim.hit("Shield Rush", sr_f, sr_c)
        if ASSUME["boss_breakable"]:
            sim.debuff("incap", 3.0)
        trigger_judgment(sim, SID["SRUSH"], lv("SRUSH"))
    A["shield_rush"] = Action("shield_rush", "Shield Rush", SID["SRUSH"], TIMING["shield_rush"],
                              cooldown=max(sr_cd, sr_dodge), affected_by_cdr=sr_cd >= sr_dodge, on_cast=srush_cast)

    # Annihilate (only while the target is stunned/knocked down)
    an_f, an_c = dmg("ANNI")
    an_cd = cd.cd(SID["ANNI"], lv("ANNI")) - (10 if has("ANNI", 4) else 0)

    # "+100% damage to targets with Incapacitated Immunity" (its third spec): a dungeon boss has it. The recorded plain
    # Annihilate hits on bosses are 14-19 plain Pummel strikes in 12 of 18 Templar boss fights and 8-10 in 4 (0.2.320).
    # A training dummy is taken not to have it.
    an_immune = 2.0 if has("ANNI", 3) else 1.0

    def anni_cast(sim, a):
        mods = {"multihit": 0.5} if has("ANNI", 1) else None
        immune = ASSUME["boss_incap_immune"] and sim.target.party_damage
        sim.hit("Annihilate", an_f, an_c, mods=mods, mult=an_immune if immune else 1.0)
    A["annihilate"] = Action("annihilate", "Annihilate", SID["ANNI"], TIMING["annihilate"],
                             cooldown=an_cd, mp=cd.mp(SID["ANNI"], lv("ANNI")),
                             requires=("incap",), on_cast=anni_cast)

    # Punishment (nuke + Executor amp buff): an instant press since Season 2, where it was charged (three levels),
    # with one damage value; its level-8 option is "+50% Multi-Hit Chance on hit" (+30 % skill speed before)
    pv = cd.vals(SID["PUNISH"], max(1, lv("PUNISH")))
    pn_f, pn_c = float(pv[0][0]), float(pv[0][1]) / 100.0
    ex_amp = float(pv[4]) / 100.0 if len(pv) > 4 and isinstance(pv[4], (int, float)) else 0.20

    pn_dot = ASSUME["punish_dot_tick"] if has("PUNISH", 2) else 0.0

    def punish_cast(sim, a):
        tags = ("crit",) if has("PUNISH", 5) else ()
        sim.hit("Punishment", pn_f, pn_c, tags=tags, mods={"multihit": 0.5} if has("PUNISH", 3) else None)
        if pn_dot:
            sim.dot("punishment_dot", "Punishment (DoT)", pn_f * pn_dot, pn_c * pn_dot, 0.5, 3.0)
        sim.buff("executor", ms(pv[2]) if isinstance(pv[2], dict) else 20.0, {"amp": ex_amp})
    A["punishment"] = Action("punishment", "Punishment", SID["PUNISH"], TIMING["punishment"],
                             cooldown=cd.cd(SID["PUNISH"], lv("PUNISH")), mp=cd.mp(SID["PUNISH"], lv("PUNISH")),
                             on_cast=punish_cast)

    # ------------------------------------------------------------- stigmas
    _build_stigmas(A, build, cd, stig, st, notes, roar_atk=roar_atk, fury_front=fury_front)
    # Flash Rampage: only on a staggered boss, one train of presses a stagger
    add_stagger_skill(A, build, cd, L, SID["FLASH"], "flash_rampage", hits=ASSUME["flash_rampage_hits"],
                      hit=ASSUME["flash_rampage_hit"], cast=TIMING["flash_rampage"])

    policy = _policy(A, filler)
    fallback_to_generic(A, policy, build, cd, notes, timing=TIMING)
    # Shields as their tooltips state them and the recordings measure them (methodology: the Templar measured
    # again, 0.2.355): Poach's level-12 specialization "10% Max HP Protective Shield" (10.0 % of maximum HP over
    # 1,181 shields) rides the Poach press; Nezekan's Shield and Guarding Seal, which deal no damage and so have
    # no action here, are ``defensive_absorb_share`` below. The survival models (``opt.world``) read them all.
    for action in A.values():
        if action.skill_id == SID["POACH"] and has("POACH", 4):
            action.absorb = 0.10
    # A woven Vicious Strike is a Vicious Strike: its "+50% Multi-Hit Chance on hit" and "-1s [Warding Strike]
    # cooldown on hit" (-2 s before Season 2) ride along (the kit used to apply them only to the chain pressed on its
    # own).
    add_weave(A, WEAVE, vi_f, vi_c, mp=vic_mp, skip=("vicious_strike",),
              step_mods={0: {"multihit": 0.5}} if has("VIC", 3) else None,
              on_step=(lambda sim, i: sim.reduce_cd("warding_strike", vic_ward) if i == 0 else None) if has("VIC", 4) else None)
    # A saved priority list from before Punishing Strike existed would never press it.
    return Kit(actions=A, hooks=[hook], cond_mods=[fury_block], static=static, policy=policy,
               filler=filler, notes=notes, levels=L, essential=("punishing_strike",))


def _judgment_trigger(cd: ClassData, sid: int, level: int) -> tuple[float | None, bool]:
    """How long a trigger skill opens Judgment, from its tooltip ("triggers [Judgment] for {n}": the duration that
    placeholder names, 5 s on Shield Smite and Doom Shield since Season 2, 2-3 s before), None when it triggers
    Judgment no more (Warding Strike and Shield Rush since Season 2); and whether it "Resets [Judgment] cooldown"."""
    tip = cd.skills[sid].get("tip") or ""
    m = re.search(r"[Tt]riggers \[Judgment\] for \{(\d+)\}", tip)
    if not m:
        return None, False
    v = cd.vals(sid, max(1, level)) or []
    i = int(m.group(1))
    window = ms(v[i]) if 0 <= i < len(v) and isinstance(v[i], dict) else ASSUME["judgment_window"]
    return window, "Resets [Judgment] cooldown" in tip


def _consecutive_uses(cd: ClassData, sid: int) -> int:
    """The presses a cooldown allows, from the tooltip's "Can be used up to N consecutive times" (1 without it)."""
    m = re.search(r"up to (\d+) consecutive times", cd.skills[sid].get("tip") or "")
    return int(m.group(1)) if m else 1


def _spec_text(cd: ClassData, sid: int, idx: int) -> str:
    spec = next((s for s in cd.skills[sid].get("specs") or [] if s["id"] == sid + 10 * idx), None)
    return (spec or {}).get("text") or ""


def _spec_count(cd: ClassData, sid: int, idx: int) -> int:
    """The presses an option adds ("+2 consecutive use")."""
    m = re.search(r"\+(\d+) consecutive use", _spec_text(cd, sid, idx))
    return int(m.group(1)) if m else 0


def _spec_seconds(cd: ClassData, sid: int, idx: int, pattern: str, default: float) -> float:
    m = re.search(pattern, _spec_text(cd, sid, idx))
    return float(m.group(1)) if m else default


def _skill_crit(sim, share: float) -> dict:
    """An option's "+N% skill Critical Hit": N % more of the Critical Hit stat on the skill's hits."""
    return {"crit": share * (sim.base.crit_stat + sim.stat_mods(sim.t).get("crit", 0.0))}


def _build_stigmas(A, build, cd, stig, st, notes, *, roar_atk=0.0, fury_front=0.0):
    """Stigma actions. A stigma's specializations come with its level (5 / 10 / 15 / 20), not by choice."""
    def sdmg(key):
        v = cd.vals(SID[key], build.stigmas[SID[key]])
        f, c = v[0]
        return float(f), float(c) / 100.0

    if stig("DOOM"):
        dv = cd.vals(SID["DOOM"], build.stigmas[SID["DOOM"]])
        doom_down = ms(dv[3]) if len(dv) > 3 and isinstance(dv[3], dict) else 3.0
        doom_window, doom_resets = _judgment_trigger(cd, SID["DOOM"], build.stigmas[SID["DOOM"]])
    if stig("TAUNT"):
        tv = cd.vals(SID["TAUNT"], build.stigmas[SID["TAUNT"]])
        shrink = (ms(tv[2]) if len(tv) > 2 and isinstance(tv[2], dict) else 15.0) + (5.0 if st("TAUNT", 20) else 0.0)
    for key in ("EXEC", "DOOM", "ELP", "AFURY", "GRAPPLE", "TAUNT"):
        if not stig(key):
            continue
        akey = key.lower()
        f, c = sdmg(key)

        def nuke(sim, a, key=key, f=f, c=c):
            tags = ("crit",) if (key == "EXEC" and st("EXEC", 15)) else ()
            mult = 1.20 if key == "EXEC" else 1.0        # Executing Blade: +dmg vs Impact status
            sim.hit(a.name, f, c, mult=mult, tags=tags)
            if key == "ELP" and st("ELP", 15):
                sim.buff("elp_boost", 10.0, {"amp": 0.10})
            elif key == "AFURY" and st("AFURY", 5):
                sim.buff("assault_fury", 5.0, {"attack_pct": 0.20})
            elif key == "DOOM":
                # Doom Shield knocks the target down (gating Annihilate) and triggers Judgment, as
                # its tooltip says; the kit described both but never applied them. Since Season 2 it
                # also resets Judgment's cooldown, and the window is 5 s (3 s).
                if ASSUME["boss_breakable"]:
                    sim.debuff("incap", doom_down)
                if doom_resets:
                    sim.reset_cd("judgment")
                    sim.kit_state["judgment_chain"] = (0, -99.0)
                    sim.kit_state["judgment_presses"] = 0
                    sim.buff("judgment_open", doom_window or 0.0)
                if doom_window is not None:
                    sim.buff("judgment", doom_window)
                if st("DOOM", 5):
                    sim.reset_cd("annihilate")
            elif key == "TAUNT" and st("TAUNT", 5):
                # Shrink from stigma level 5: "Adds 10% PvE Damage Tolerance reduction" for its 15 s (20 s at 20)
                sim.debuff("shrink", shrink, {"tol_red": 0.10})
        cooldown = cd.cd(SID[key], build.stigmas[SID[key]]) - (5.0 if key == "TAUNT" and st("TAUNT", 15) else 0.0)
        # Doom Shield's "{4}% Max HP" shield on hit: 5 % at every level, 1,101 recorded shields agree (0.2.355).
        absorb = 0.0
        if key == "DOOM":
            doom_vals = cd.vals(SID["DOOM"], build.stigmas[SID["DOOM"]])
            absorb = float(doom_vals[4]) / 100 if len(doom_vals) > 4 and isinstance(doom_vals[4], (int, float)) else 0.05
        # Assault Fury: cooldown reduction no longer applies and its skill speed is 50 % higher (Season 2)
        assault = key == "AFURY"
        # Doom Shield waits while a Judgment window still has presses left: its reset then gives a fresh set of
        # presses rather than throwing the rest away (Season 2, 0.2.522)
        hold = ("!judgment_open",) if key == "DOOM" and doom_resets else ()
        A[akey] = Action(akey, cd.skills[SID[key]]["name"], SID[key], TIMING.get(akey, TIMING["stigma"]),
                         cooldown=cooldown, mp=cd.mp(SID[key], build.stigmas[SID[key]]), on_cast=nuke, absorb=absorb,
                         affected_by_cdr=not assault, skill_speed=0.5 if assault else 0.0, requires=hold)

    if stig("NOBLE"):
        # Noble Armor: x1.5 Insulting Roar for its 120 s from stigma level 10, x1.5 Fury from 15 (Fury's block
        # buff reads the buff in build_kit). The kit modelled neither; nine of twelve recorded Templars equip it.
        lvl = build.stigmas[SID["NOBLE"]]
        nv = cd.vals(SID["NOBLE"], lvl)
        stats = {}
        if st("NOBLE", 10) and roar_atk:
            stats["attack_pct"] = 0.5 * roar_atk
        if st("NOBLE", 15) and fury_front:
            stats["front_amp"] = 0.5 * fury_front
        dur = ms(nv[1]) if len(nv) > 1 and isinstance(nv[1], dict) else 120.0
        A["noble"] = Action("noble", cd.skills[SID["NOBLE"]]["name"], SID["NOBLE"], TIMING["stigma"],
                            cooldown=cd.cd(SID["NOBLE"], lvl), mp=cd.mp(SID["NOBLE"], lvl),
                            on_cast=lambda sim, a, dur=dur, stats=stats: sim.buff("noble_armor", dur, stats))

    if stig("BANNER"):
        # Battlefield Banner: its own "Attack proportional to Defense" (and +20% of it at stigma level 15) gives no
        # number and is left out; its +10% Multi-Hit (level 5) and +10% Weapon Damage Boost (level 10) last as long.
        lvl = build.stigmas[SID["BANNER"]]
        bv = cd.vals(SID["BANNER"], lvl)
        dur = ms(bv[0]) if bv and isinstance(bv[0], dict) else 10.0
        stats = {}
        if st("BANNER", 5):
            stats["multihit"] = 0.10
        if st("BANNER", 10):
            stats["weapon_amp"] = 0.10
        A["banner"] = Action("banner", cd.skills[SID["BANNER"]]["name"], SID["BANNER"], TIMING["stigma"],
                             cooldown=cd.cd(SID["BANNER"], lvl) - (30.0 if st("BANNER", 20) else 0.0),
                             mp=cd.mp(SID["BANNER"], lvl),
                             on_cast=lambda sim, a, dur=dur, stats=stats: sim.buff("battlefield_banner", dur, stats))


def _policy(actions: dict, filler: str) -> list:
    order = ["flash_rampage", "noble", "punishment", "banner", "exec", "elp", "doom", "afury", "grapple", "taunt",
             "shield_smite", "shield_rush", "warding_strike", "annihilate", "judgment",
             "debilitating_smash", "punishing_strike", "pummel"]
    pol = [k for k in order if k in actions]
    pol.append(filler)
    return pol


def defensive_absorb_share(build: Build, duration: float) -> float:
    """The shields the Templar's defensive skills grant over a fight of ``duration`` seconds, in shares of its
    maximum HP, for the survival models (``opt.world``), which press every defensive on cooldown under the
    pressure they assume:

    * Guarding Seal (passive): "blocks damage equaling {0}% of Max HP for 30 s when HP is 50% or less,
      cooldown 60 s" (21 % at level 1 plus 1 % a level; 582 recorded shields of 26-34 % by 52 Templars,
      0.2.355). A fight that never drops the Templar below half HP gets none of it, so this is the most it
      can absorb.
    * Nezekan's Shield (stigma, no damage): "{0}% of Max HP" to the caster and nearby party members for 3 s,
      cooldown 60 s (41 % at stigma level 1, 45 % at 5); the caster's own share is counted, pressed once a
      cooldown, and only when the build equips the stigma.

    Doom Shield's and Poach's shields ride their damage presses (``Action.absorb``) and are not counted here."""
    cd = ClassData("templar")
    total = 0.0
    if duration <= 0:
        return 0.0
    level = build.effective_levels(cd).get(SID["GSEAL"], 0)
    if level > 0:
        vals = cd.vals(SID["GSEAL"], level) or []
        share = float(vals[0]) / 100 if vals and isinstance(vals[0], (int, float)) else 0.21
        cooldown = ms(vals[2]) if len(vals) > 2 and isinstance(vals[2], dict) else 60.0
        total += share * max(1, int(-(-duration // max(cooldown, 1.0))))      # ceil: one a cooldown window
    nez = build.stigmas.get(SID["NEZ"], 0)
    if nez > 0:
        vals = cd.vals(SID["NEZ"], nez) or []
        share = float(vals[0]) / 100 if vals and isinstance(vals[0], (int, float)) else 0.41
        cooldown = cd.cd(SID["NEZ"], nez) or 60.0
        total += share * max(1, int(-(-duration // max(cooldown, 1.0))))
    return total
