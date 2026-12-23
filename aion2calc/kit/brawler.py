"""Brawler kit built from the global client's skill tables (0.2.530).

The Brawler, the client's Fighter, fights in melee with fists. Its attacks build Rage, and Rampage spends Rage every
second while it lasts: in Rampage its Combat Speed, Front Attack Damage Boost and PvE Damage Boost rise and its skills
turn into their Rampage variants. The class came out in the global game with Season 2 (the 16 December 2026 update).
No global Brawler fight has been recorded yet, so the kit's rhythm comes from the top ten Korean training-dummy runs on
A2DIL (read 19 December 2026; docs/methodology.md "The Brawler on Season 2") and every value from the Season 2
tooltips. metabot.gg tracks no Brawler players yet, so the calculator scores imported Brawlers only (no median gear,
typical build or bundled build). This kit adds:

* **Rampage**, pressed first and kept up the whole fight, as the Korean runs keep it up (98.7 % of the minute in the
  median run, 80-100 %): its Combat Speed, Front Attack Damage Boost and PvE Damage Boost, its options' PvE Damage
  Boost and Double Chance, and Rampage Boost's Attack in Rampage. Rage itself is not counted.
* **The basic chains.**  Roundhouse, Cross Hook and Haymaker (3, 2 and 2 hits; the two follow-ups 1.24 and 1.31
  times Roundhouse's press, from the Korean runs), each hit taking 1 s (2 s with Roundhouse's level-16 option) off
  Chain Fist's cooldown in Rampage. Beside 70 % of those steps the Korean runs land a step of Flurry's chain (Flurry,
  Torrent, Beatdown) in the same server tick, and the kit adds them so.
* **Martial Spirit.**  Ground Smash, and Rampage's level-16 option on use, grant it for 3 s; Ascending Blow and
  Exploding Fist deal 120 % more in it (150 % before the 23 December 2026 patch; read from their tooltips). Ascending Blow waits for it and Ground Smash for Ascending Blow; Exploding
  Fist, which feeds Rampage's Rage, is pressed when ready.
* **Chain Fist** in Rampage, usable without a Critical Hit, its cooldown cut by Roundhouse's hits.
* **Typhoon Flurry**, the stagger skill, each hit taking 1 s off Exploding Fist's and Ascending Blow's cooldowns.
* **The stigmas.**  Ferocity's PvE Damage Boost, Phantom's clones, Pulverize's strikes every eighth hit, Full Force at
  its tooltip's lowest damage (it rises with the Rage it spends, which the kit doesn't count), and the other damage
  stigmas from their tooltips.
* **The passives.**  Dominance, Rampage Boost, Impact Hit, Shatter Frontline (with its extra damage on a Front
  Attack), Lightweight (on a target at half its HP or more) and Impact Blow (on a Staggered target).

Not modelled: Sweeping Kick and Focused Block, which work on Blocking the boss's attacks; Shoulder Tackle, which
deals its damage after a Dodge or in flight (as the Templar's Shield Rush) and which the Korean runs never press;
Whirlwind's single-target option; and the class's healing, Rage and defences.
"""
from __future__ import annotations

import re

from ..sim.engine import Action
from .base import Build, ClassData
from .common import Kit, add_stagger_skill, fallback_to_generic, ms, spec_options  # noqa: F401

__all__ = ["build_kit", "spec_options"]

SID = dict(
    FLURRY=19010000, ROUNDHOUSE=19040000, WHIRLWIND=19070000, SMASH=19090000, RAMPAGE=19130000,
    ASCEND=19160000, SWEEP=19170000, EXPLODE=19200000, TACKLE=19230000, TYPHOON=19250000, CHAIN=19420000,
    DEFIANCE=19450000,
    FEROCITY=19280000, CLEAVE=19290000, QUAKE=19300000, PULVERIZE=19310000, SEVER=19320000, PHANTOM=19330000,
    FBLOCK=19350000, UNSTOPPABLE=19360000, FULLFORCE=19370000, ASSAULT=19380000, DISCHARGE=19390000,
    TIMEBOMB=19400000, FLASH=19460000,
    HOLD=19710000, FRONTLINE=19720000, MENTAL=19730000, DOMINANCE=19740000, RBOOST=19750000, IMPACTHIT=19760000,
    MRAGE=19770000, IMPACTBLOW=19780000, REVITAL=19790000, LIGHTWEIGHT=19800000,
)

#: Action time in seconds at 0% Combat Speed. No global Brawler fight is recorded; the top Korean dummy runs (A2DIL,
#: 10 runs) take two server ticks (0.53 s) for a Roundhouse chain step with its Flurry step and one tick (0.26 s) for
#: each other press, and their cycles fit 0.45 and 0.26 s; taken at the global median gear's 8.2 % Combat Speed and
#: Rampage's 18.8 %, as their own Combat Speed isn't shown (more would make these longer).
TIMING = {
    "chain_step": 0.57,           # a Roundhouse chain step, with the Flurry step beside it
    "press": 0.33,                # every other press: Chain Fist, Exploding Fist, Ascending Blow, Ground Smash, ...
    "typhoon_flurry": 3.16,       # the presses of a stagger: the median of the eight other classes' recorded trains
}

ASSUME = {
    # each step's press against the tooltip of the chain's first skill, and its hits (the Korean runs' per-hit damage:
    # Roundhouse 0.36, Cross Hook 0.67 and Haymaker 0.71 of their mean hit, Flurry, Torrent and Beatdown 0.22, 0.31 and
    # 0.38; Roundhouse's press against Flurry's, 1.64, matches the tooltips' 75 % and 45.6 %)
    "roundhouse_steps": (1.0, 1.24, 1.31),
    "roundhouse_hits": (3, 2, 2),
    "flurry_steps": (1.0, 0.94, 1.15),
    "flurry_hits": (3, 2, 2),
    "flurry_share": 0.70,         # Flurry chains a Roundhouse chain: 24.0 and 34.4 a minute in the Korean runs
    "exploding_fist_hits": 2,     # Exploding Fist [Rampage] lands two hits a press in the Korean runs
    "boss_incap_immune": True,    # a dungeon boss has Incapacitated Immunity (as the Templar kit's Annihilate, 0.2.320)
    "typhoon_flurry_hits": 19.25,  # hits a stagger: the median of the eight other classes' recorded trains (14.3-23.3)
    "typhoon_flurry_hit": 0.215,   # each hit against the tooltip's value: their median (0.16-0.27)
}

CHAIN_NAMES = {"roundhouse": ("Roundhouse", "Cross Hook", "Haymaker"), "flurry": ("Flurry", "Torrent", "Beatdown")}
#: the chain steps and Whirlwind's chain skill by the skill they belong to, which the class data lists (for comparing
#: with the Korean runs, whose Rampage variants and chain steps have ids of their own; ``report.kr_share_overlap``)
SKILL_OF = {"Cross Hook": "Roundhouse", "Haymaker": "Roundhouse", "Torrent": "Flurry", "Beatdown": "Flurry",
            "Phantom Kick": "Whirlwind"}

_FIGHT = 1e9                      # Rampage, once pressed, lasts the fight


def martial_spirit(cd: ClassData, sid: int) -> float:
    """What a skill's damage is multiplied by in Martial Spirit: "Increases damage by 120% while Martial Spirit is active"
    (150 % before the 23 December 2026 patch)."""
    tip = re.sub(r"<[^>]*>", "", cd.skills[sid].get("tip") or "")
    m = re.search(r"Increases damage by (\d+(?:\.\d+)?)% while Martial Spirit", tip)
    return 1.0 + (float(m.group(1)) if m else 120.0) / 100.0


def build_kit(build: Build, cd: ClassData, filler: str = "roundhouse") -> Kit:
    L = build.effective_levels(cd)
    specs = {sid: set(v) for sid, v in build.specs.items()}

    def lv(key):
        return L.get(SID[key], 0)

    def has(key, idx):
        sid = SID[key]
        if sid + 10 * idx not in specs.get(sid, set()):
            return False
        spec = next((s for s in cd.skills[sid].get("specs") or [] if s["id"] == sid + 10 * idx), None)
        return spec is not None and spec["unlock"] <= L.get(sid, 1)

    def stig(key):
        return SID[key] in build.stigmas

    def st(key, threshold):
        return stig(key) and build.stigmas[SID[key]] >= threshold

    def vals(key):
        level = build.stigmas[SID[key]] if stig(key) else lv(key)
        return cd.vals(SID[key], max(1, level)) or []

    def pair(v, idx):
        f, c = v[idx]
        return float(f), float(c) / 100.0

    def skill_crit(sim, share):
        """An option's "+N% skill Critical Hit": N % more of the Critical Hit stat on the skill's hits."""
        return {"crit": share * (sim.base.crit_stat + sim.stat_mods(sim.t).get("crit", 0.0))}

    def boss_immune(sim):
        return ASSUME["boss_incap_immune"] and sim.target.party_damage

    A: dict[str, Action] = {}
    notes: list[str] = []
    static: dict[str, float] = {}

    # ----------------------------------------------------------------- passives
    dom = vals("DOMINANCE") if lv("DOMINANCE") > 0 else []
    dominance = {"front_amp": float(dom[0]) / 100.0, "amp_pve": float(dom[1]) / 100.0} if len(dom) > 1 else {}
    for k, v in dominance.items():
        static[k] = static.get(k, 0.0) + v
    ih = vals("IMPACTHIT") if lv("IMPACTHIT") > 0 else []
    if len(ih) > 1:
        static["double"] = static.get("double", 0.0) + float(ih[1]) / 100.0
    sf = vals("FRONTLINE") if lv("FRONTLINE") > 0 else []
    frontline = None
    if len(sf) > 5:
        static["accuracy"] = static.get("accuracy", 0.0) + float(sf[0])
        static["crit"] = static.get("crit", 0.0) + float(sf[1])
        frontline = (float(sf[2]) / 100.0, *pair(sf, 3), ms(sf[5]))
    lw = vals("LIGHTWEIGHT") if lv("LIGHTWEIGHT") > 0 else []
    lightweight = (*pair(lw, 0), ms(lw[2])) if len(lw) > 2 else None
    ib = vals("IMPACTBLOW") if lv("IMPACTBLOW") > 0 else []
    impact_blow = (*pair(ib, 0), ms(ib[2])) if len(ib) > 2 else None
    rb = vals("RBOOST") if lv("RBOOST") > 0 else []
    rampage_attack = float(rb[2]) / 100.0 if len(rb) > 2 else 0.0

    # ----------------------------------------------------------------- Rampage
    rv = vals("RAMPAGE")
    rampage = {"combat_speed": float(rv[0]) / 100.0, "front_amp": float(rv[1]) / 100.0,
               "amp": float(rv[2]) / 100.0} if len(rv) > 2 else {}
    if rampage and has("RAMPAGE", 1):
        rampage["amp"] += 0.05                     # "+5% PvE Damage Boost and +2.5% PvP Damage Boost increase"
    if rampage and has("RAMPAGE", 3):
        rampage["double"] = 0.05
    if rampage_attack:
        rampage["attack_pct"] = rampage_attack     # Rampage Boost's Attack in Rampage
    sm = vals("SMASH") if lv("SMASH") > 0 else []
    spirit_s = ms(sm[5]) if len(sm) > 5 and isinstance(sm[5], dict) else 3.0     # Martial Spirit's time

    def rampage_cast(sim, a):
        sim.buff("rampage", _FIGHT, dict(rampage))
        if has("RAMPAGE", 5):
            sim.buff("martial_spirit", 3.0)        # "Grants Martial Spirit for 3s on use"
    A["rampage"] = Action("rampage", "Rampage", SID["RAMPAGE"], TIMING["press"], cooldown=cd.cd(SID["RAMPAGE"], lv("RAMPAGE")),
                          requires=("!rampage",), on_cast=rampage_cast)

    # ----------------------------------------------------------------- hooks
    ph = vals("PHANTOM") if stig("PHANTOM") else []
    phantom = None
    if len(ph) > 2:
        phantom = (float(ph[0]) / 100.0 + (0.10 if st("PHANTOM", 5) else 0.0), *pair(ph, 2))
    pv = vals("PULVERIZE") if stig("PULVERIZE") else []
    pulverize = None
    if len(pv) > 3:
        pf, pc = pair(pv, 0)
        k = 1.2 if st("PULVERIZE", 20) else 1.0
        pulverize = (pf * k, pc * k, 5 if st("PULVERIZE", 10) else 8, ms(pv[3]))

    def hook(sim, t, info):
        if "proc" in info["tags"] or "dot" in info["tags"]:
            return
        if phantom and sim.has_buff("phantom", t) and sim.proc("phantom_clone", phantom[0], 0.0, t):
            sim.hit("Phantom", phantom[1], phantom[2], tags=("proc",))
        if pulverize and sim.has_buff("pulverize", t):
            count, last = sim.kit_state.get("pulverize", (0, -1e9))
            if t - last >= pulverize[3] - 1e-9:            # "Hit Stacking Cooldown"
                count += 1
                if count >= pulverize[2]:
                    sim.hit("Pulverize", pulverize[0], pulverize[1], n=2, tags=("proc",))
                    count = 0
                sim.kit_state["pulverize"] = (count, t)
        boost = 1.5 if pulverize and st("PULVERIZE", 15) and sim.has_buff("pulverize", t) else 1.0
        if frontline:
            front = sim.target.hit_positions("brawler")[0]
            if sim.proc("shatter_frontline", frontline[0] * front, frontline[3], t):
                sim.hit("Shatter Frontline", frontline[1] * boost, frontline[2] * boost, tags=("proc",))
        if lightweight and sim.target.hp_pct(t, sim.cfg.duration) >= 0.5 and \
                sim.proc("lightweight", 1.0, lightweight[2], t):
            sim.hit("Lightweight", lightweight[0], lightweight[1], tags=("proc",))
        if impact_blow and any(s <= t < e for s, e in sim.target.stagger_windows) and \
                sim.proc("impact_blow", 1.0, impact_blow[2], t):
            sim.hit("Impact Blow", impact_blow[0], impact_blow[1], tags=("proc",))

    # ----------------------------------------------------------------- the basic chains
    rh_f, rh_c = pair(vals("ROUNDHOUSE"), 0)
    rr = vals("ROUNDHOUSE")
    rh_cut = (ms(rr[2]) if len(rr) > 2 and isinstance(rr[2], dict) else 1.0) + (1.0 if has("ROUNDHOUSE", 5) else 0.0)
    rh_mult = 1.12 if has("ROUNDHOUSE", 2) else 1.0          # "Up to +12% damage when less targets hit"
    fl_f, fl_c = pair(vals("FLURRY"), 0)
    fury = has("FLURRY", 5)                                  # +3% Critical Damage Boost for 10 s a hit, 5 stacks
    share = ASSUME["flurry_share"]

    def chain_step(step):
        def cast(sim, a):
            k = ASSUME["roundhouse_steps"][step] * rh_mult
            n = ASSUME["roundhouse_hits"][step]
            sim.hit(CHAIN_NAMES["roundhouse"][step], rh_f * k, rh_c * k, n=n, spread=0.2,
                    mods=skill_crit(sim, 0.10) if has("ROUNDHOUSE", 3) else None)
            fk = ASSUME["flurry_steps"][step] * share
            fn = max(1, round(ASSUME["flurry_hits"][step] * share))
            fmods = {}
            if has("FLURRY", 3):
                fmods["multihit"] = 0.5
            if has("FLURRY", 4):
                fmods.update(skill_crit(sim, 0.30))
            sim.hit(CHAIN_NAMES["flurry"][step], fl_f * fk, fl_c * fk, n=fn, spread=0.2, mods=fmods or None)
            if fury:
                sim.buff("flurry_fury", 10.0, {"crit_dmg": 0.15})
            if sim.has_buff("rampage"):
                sim.reduce_cd("chain_fist", rh_cut * n)
            sim.buff("chain_1", sim.cfg.chain_window if step == 0 else 0.0)
            sim.buff("chain_2", sim.cfg.chain_window if step == 1 else 0.0)
        return cast
    speed = 0.2 if has("ROUNDHOUSE", 4) else 0.0                # "+20% Skill Speed"
    A["roundhouse"] = Action("roundhouse", "Roundhouse", SID["ROUNDHOUSE"], TIMING["chain_step"], skill_speed=speed,
                             requires=("!chain_1", "!chain_2"), on_cast=chain_step(0), is_filler=True)
    A["cross_hook"] = Action("cross_hook", "Cross Hook", 19050000, TIMING["chain_step"], skill_speed=speed,
                             requires=("chain_1",), on_cast=chain_step(1), chain_of="roundhouse")
    A["haymaker"] = Action("haymaker", "Haymaker", 19060000, TIMING["chain_step"], skill_speed=speed,
                           requires=("chain_2",), on_cast=chain_step(2), chain_of="roundhouse")

    # ----------------------------------------------------------------- Martial Spirit and its skills
    if sm:
        gs_f, gs_c = pair(sm, 6) if len(sm) > 7 else pair(sm, 0)

        def smash_cast(sim, a):
            sim.hit("Ground Smash", gs_f, gs_c)
            sim.buff("martial_spirit", spirit_s)
        A["ground_smash"] = Action("ground_smash", "Ground Smash", SID["SMASH"], TIMING["press"],
                                   cooldown=cd.cd(SID["SMASH"], lv("SMASH")), uses=2 if has("SMASH", 5) else 1,
                                   skill_speed=0.3 if has("SMASH", 2) else 0.0, requires=("!ascend_cooling",),
                                   on_cast=smash_cast)

    ab = vals("ASCEND") if lv("ASCEND") > 0 else []
    if ab:
        ab_f, ab_c = pair(ab, 4)                              # Ascending Blow [Rampage], an instant press
        ab_mult = (1.2 if has("ASCEND", 4) else 1.0)          # "Up to +20% damage when less targets hit"
        ab_spirit = martial_spirit(cd, SID["ASCEND"])

        def ascend_cast(sim, a):
            k = ab_mult * (ab_spirit if sim.has_buff("martial_spirit") else 1.0)
            if has("ASCEND", 5) and boss_immune(sim):
                k *= 1.5                                      # "+50% damage to targets with Incapacitated Immunity"
            sim.hit("Ascending Blow", ab_f, ab_c, mult=k, mods=skill_crit(sim, 0.20) if has("ASCEND", 2) else None)
            hold = sim.remaining_cd("ascending_blow") - spirit_s
            if hold > 0:                                      # Ground Smash waits for the next Ascending Blow
                sim.buff("ascend_cooling", hold)
        A["ascending_blow"] = Action("ascending_blow", "Ascending Blow", SID["ASCEND"], TIMING["press"],
                                     cooldown=cd.cd(SID["ASCEND"], lv("ASCEND")),
                                     requires=("martial_spirit",) if sm or has("RAMPAGE", 5) else (),
                                     on_cast=ascend_cast)

    ef = vals("EXPLODE") if lv("EXPLODE") > 0 else []
    if ef:
        ef_f, ef_c = pair(ef, 2)                              # Exploding Fist [Rampage], an instant press
        ef_spirit = martial_spirit(cd, SID["EXPLODE"])

        def explode_cast(sim, a):
            k = ef_spirit if sim.has_buff("martial_spirit") else 1.0
            if has("EXPLODE", 5) and boss_immune(sim):
                k *= 1.5
            sim.hit("Exploding Fist", ef_f, ef_c, n=ASSUME["exploding_fist_hits"], spread=0.2, mult=k,
                    tags=("noparry",) if has("EXPLODE", 4) else ())
            if has("EXPLODE", 2):
                sim.buff("exploding_front", 10.0, {"front_amp": 0.10})
        A["exploding_fist"] = Action("exploding_fist", "Exploding Fist", SID["EXPLODE"], TIMING["press"],
                                     cooldown=cd.cd(SID["EXPLODE"], lv("EXPLODE")), on_cast=explode_cast)

    cf = vals("CHAIN") if lv("CHAIN") > 0 else []
    if cf:
        cf_f, cf_c = pair(cf, 3) if len(cf) > 4 else pair(cf, 0)    # Chain Fist [Rampage]: no Critical Hit needed

        def chain_fist_cast(sim, a):
            mods = {"front_amp": 0.20} if has("CHAIN", 3) else None   # "+20% damage on landing Front Attack"
            crit = has("CHAIN", 5) and sim.has_buff("rampage")        # "Critical Hit on hit while in [Rampage]"
            sim.hit("Chain Fist", cf_f, cf_c, mods=mods, tags=("crit",) if crit else ())
        A["chain_fist"] = Action("chain_fist", "Chain Fist", SID["CHAIN"], TIMING["press"],
                                 cooldown=cd.cd(SID["CHAIN"], lv("CHAIN")), skill_speed=0.2 if has("CHAIN", 4) else 0.0,
                                 on_cast=chain_fist_cast)

    ww = vals("WHIRLWIND") if lv("WHIRLWIND") > 0 else []
    if len(ww) > 5:
        ww_f, ww_c = pair(ww, 2)
        pk_f, pk_c = pair(ww, 4)
        ww_tags = ("noparry",) if has("WHIRLWIND", 5) else ()

        def whirl_cast(sim, a):
            sim.hit("Whirlwind", ww_f, ww_c, tags=ww_tags)
            sim.buff("phantom_kick", 5.0)                         # "Triggers Chain Skill [Phantom Kick] ... for 5s"

        def kick_cast(sim, a):
            sim.buff("phantom_kick", 0.0)
            sim.hit("Phantom Kick", pk_f, pk_c, tags=ww_tags)
        A["whirlwind"] = Action("whirlwind", "Whirlwind", SID["WHIRLWIND"], TIMING["press"],
                                cooldown=cd.cd(SID["WHIRLWIND"], lv("WHIRLWIND")), on_cast=whirl_cast)
        A["phantom_kick"] = Action("phantom_kick", "Phantom Kick", 19220000, TIMING["press"],
                                   requires=("phantom_kick",), on_cast=kick_cast, chain_of="whirlwind")

    # ----------------------------------------------------------------- stigmas
    if stig("FEROCITY"):
        fv = vals("FEROCITY")
        buff = {"amp": float(fv[1]) / 100.0}
        if st("FEROCITY", 10):
            buff["crit"] = 100.0
        if st("FEROCITY", 15) and rampage_attack:
            buff["attack_pct"] = 0.5 * rampage_attack             # "x1.5 [Rampage Boost] effect for the duration"
        dur = ms(fv[3]) if len(fv) > 3 and isinstance(fv[3], dict) else 20.0
        A["ferocity"] = Action("ferocity", "Ferocity", SID["FEROCITY"], TIMING["press"],
                               cooldown=cd.cd(SID["FEROCITY"], build.stigmas[SID["FEROCITY"]])
                               - (30.0 if st("FEROCITY", 20) else 0.0),
                               on_cast=lambda sim, a, b=buff, d=dur: sim.buff("ferocity", d, dict(b)))
    if phantom:
        pbuff = {}
        if st("PHANTOM", 10):
            pbuff["double"] = 0.07
        if st("PHANTOM", 15):
            pbuff.update({k: 0.5 * v for k, v in dominance.items() if k == "front_amp"})
            if "amp_pve" in dominance:
                pbuff["amp"] = 0.5 * dominance["amp_pve"]         # "x1.5 [Dominance] effect for the duration"
        pdur = ms(ph[1]) if isinstance(ph[1], dict) else 10.0
        A["phantom"] = Action("phantom", "Phantom", SID["PHANTOM"], TIMING["press"],
                              cooldown=cd.cd(SID["PHANTOM"], build.stigmas[SID["PHANTOM"]])
                              - (30.0 if st("PHANTOM", 20) else 0.0),
                              on_cast=lambda sim, a, b=pbuff, d=pdur: sim.buff("phantom", d, dict(b)))
    if pulverize:
        pdur = ms(pv[2]) + (5.0 if st("PULVERIZE", 5) else 0.0)

        def pulverize_cast(sim, a, d=pdur):
            sim.kit_state["pulverize"] = (0, -1e9)
            sim.buff("pulverize", d)
        A["pulverize"] = Action("pulverize", "Pulverize", SID["PULVERIZE"], TIMING["press"],
                                cooldown=cd.cd(SID["PULVERIZE"], build.stigmas[SID["PULVERIZE"]]),
                                on_cast=pulverize_cast)
    if stig("FULLFORCE"):
        ff_f, ff_c = pair(vals("FULLFORCE"), 0)       # the lowest value: it rises with the Rage spent, not counted
        ff_crit = st("FULLFORCE", 10)

        def full_force_cast(sim, a):
            crit = ff_crit and sim.has_buff("rampage")    # "Lands as a Critical Hit while in [Rampage]"
            sim.hit("Full Force", ff_f, ff_c, tags=("crit",) if crit else ())
        A["full_force"] = Action("full_force", "Full Force", SID["FULLFORCE"], TIMING["press"],
                                 cooldown=cd.cd(SID["FULLFORCE"], build.stigmas[SID["FULLFORCE"]])
                                 - (30.0 if st("FULLFORCE", 15) else 0.0), on_cast=full_force_cast)

    # Typhoon Flurry: only on a staggered boss, one train of presses a stagger; each hit takes 1 s off Exploding Fist's
    # and Ascending Blow's cooldowns ("Reduces [Exploding Fist] and [Ascending Blow] cooldown by 1s on hit")
    tip = cd.skills[SID["TYPHOON"]].get("tip") or ""
    m = re.search(r"cooldown by (\d+(?:\.\d+)?)s on hit", tip)
    cut = float(m.group(1)) if m else 0.0
    add_stagger_skill(A, build, cd, L, SID["TYPHOON"], "typhoon_flurry", hits=ASSUME["typhoon_flurry_hits"],
                      hit=ASSUME["typhoon_flurry_hit"], cast=TIMING["typhoon_flurry"],
                      cuts={"exploding_fist": cut, "ascending_blow": cut} if cut else None)

    policy = [k for k in ("rampage", "typhoon_flurry", "ferocity", "phantom", "pulverize", "ground_smash",
                          "ascending_blow", "exploding_fist", "chain_fist", "full_force", "whirlwind", "phantom_kick",
                          "haymaker", "cross_hook") if k in A]
    policy.append(filler)
    # the generic reading for the damage stigmas the kit doesn't write out; not for the skills it leaves out on purpose
    left_out = {SID[k] for k in ("SWEEP", "TACKLE", "DEFIANCE", "FBLOCK", "UNSTOPPABLE")}
    timing = {re.sub(r"[^a-z]+", "_", cd.skills[sid]["name"].lower()).strip("_"): TIMING["press"]
              for sid in build.stigmas if sid in cd.skills}
    fallback_to_generic(A, policy, build, cd, notes, exclude=left_out, timing=timing)
    return Kit(actions=A, hooks=[hook], cond_mods=[], static=static, policy=policy,
               filler=filler, notes=notes, levels=L)
