"""Ranger kit built from the global client's skill tables.

What the generic tooltip model misses for a Ranger, and this kit adds:

* **Precision.**  Marking Shot grants Precision (+Critical Hit and, since
  Season 2, +5% All Element Damage Boost for 10s); Deadshot hits 35% harder while
  it is up, and Burst Arrow can be used only then.
* **Inspiration and Barrage (Season 2).**  Burst Arrow grants Inspiration (+20%
  All Element Damage Boost for 5s), in which Explosive Arrow hits 50% harder and
  opens a 3s window for Arrow Scattershot; each Arrow Scattershot hit adds a
  Barrage stack (+1% All Element Damage Boost, up to 10, for 5s). The Ranger's
  arrows are Wind, Fire and Earth damage, as their tooltips name.
* **Gale.**  Gale Arrow grants +Combat Speed and +PvE Damage Boost (its
  cooldown roughly equal to its duration, so near-permanent).
* **Charged Deadshot** at full charge.
* **Bleed** (Drill Dart) damage-over-time and the on-hit / on-crit proc passives
  Concentrated Fire, Rooting Eye, Melee Fire and Hunter's Soul, which a Ranger
  keeps feeding by holding a damage-over-time and a Slow on the target.

Every damage number comes from ``data/global/classes/ranger.json``; only the
things the client does not expose live in :data:`TIMING` / :data:`ASSUME`.
"""
from __future__ import annotations

import re
from dataclasses import replace

from ..model.stats import MULTIHIT_FULL
from ..sim.engine import Action
from .base import Build, ClassData
from .common import Kit, add_stagger_skill, add_weave, fallback_to_generic, ms, press_before, spec_options  # noqa: F401

__all__ = ["build_kit", "spec_options"]

SID = dict(
    SNIPE=14020000, TEMPEST=14340000, SNARE=14130000, MARK=14090000, DRILL=14050000,
    SCATTER=14330000, GALE=14110000, TRAP=14170000, BURST=14080000, SUPPRESS=14070000,
    DEADSHOT=14010000, DEFI=14260000,
    VIGIL=14710000, CONCFIRE=14720000, WINDVIG=14730000, FOCUSEYE=14740000, HRESOLVE=14750000,
    UNYIELD=14760000, ROOTEYE=14770000, MELEEFIRE=14780000, REVITAL=14790000, HSOUL=14800000,
    EXPLOSIVE=14360000, ILLUSORY=14150000, ASTORM=14270000, VAIZEL=14310000, STEALTH=14190000,
    ASMITE=14700000, SUPPFIRE=14380000, BOWBLESS=14220000, SEALING=14160000, AKICK=14120000,
)

#: Action time in seconds at 0% Combat Speed.  Measured (0.2.307) from the recorded casts of four
#: global Rangers (docs/methodology.md "Measured action times"); ``deadshot`` is its charge plus the
#: release, ``tempest_arrow`` the Snipe chain press (charged to Snipe when the chain is taken).  Snipe
#: keeps its estimate (the captures only weave it between skills, never press it on its own), as does
#: Explosion Trap (not recorded).
TIMING = {
    "snipe": 0.80, "tempest_shot": 0.51, "snare_shot": 0.35, "marking_shot": 0.58,
    "drill_dart": 0.31, "gale_arrow": 0.36, "explosion_trap": 0.90, "burst_arrow": 0.40,
    "suppressing_arrow": 0.63, "deadshot": 0.72, "chain_followup": 0.50, "stigma": 0.35,
    "tempest_arrow": 0.24,
    "arrow_scattershot": 2.49,    # the presses of a stagger, 18.2 hits at 0.128 s each (0.2.379; docs/methodology.md
                                  #   "The stagger skills from the recordings")
}

ASSUME = {
    "precision_uptime": True,     # Marking Shot keeps Precision up for Deadshot's +35%
    "extra_damage_frac": 0.30,    # "Extra damage on hit" options that give no number (Burst Arrow's since Season 2), as
                                  # the other kits take them
    "deadshot_charge": 3,         # assume full charge
    "crit_rate": 0.60,            # for on-crit proc passives (expected-value gate)
    "chain_frac": 1.5,            # Tempest Arrow (Snipe chain); community L45 parses put detected
                                  #   chains at ~1.4-1.9x (ranger Shackling Arrow 1.38x), so 1.5 (was 0.85)
    # Arrow Scattershot, usable only on a staggered boss: pressed back to back once the opening skills are out, one
    # train of presses a stagger (0.2.379; 4 Rangers, 25 staggers, every fight counted once over its uploads):
    "arrow_scattershot_hits": 18.2,    # hits a stagger (four a press, 0.15 s apart)
    "arrow_scattershot_hit": 0.16,     # each hit against the tooltip's value, measured against Snipe (the tooltip
                                       #   split evenly over a press's four hits would be 0.25)
}

#: The basic-attack chain's three steps (name, share of the woven steps, damage per press against
#: the first step), the woven steps after each press and after any press recorded too rarely (the
#: median of the per-skill rates), from the recorded fights (0.2.309; docs/methodology.md "Woven
#: basic attacks"). No Ranger fight is exported,
#: so the steps' damage is the five recorded classes' average (1.25x and 1.45x the first step).
WEAVE = {
    "steps": (("Snipe", 0.39, 1.00), ("Rapid Fire", 0.33, 1.25), ("Spiral Arrow", 0.28, 1.45)),
    "after": {"tempest_shot": 0.32, "drill_dart": 0.03, "marking_shot": 0.12, "deadshot": 0.09, "gale_arrow": 0.03,
              "snare_shot": 0.04, "burst_arrow": 0.0, "suppressing_arrow": 0.06, "arrow_scattershot": 0.32},
    "per_press": 0.05,
}

#: Stigmas this kit reads from their tooltips (``fallback_to_generic``) that the recorded Rangers press: the rotation
#: takes them before Tempest Shot. Supporting Fire since 0.2.539 (pressed in 18 of 22 recorded boss fights), Griffon
#: Arrow since 0.2.540 (12 of 22), when the tooltip reading took its burn, Crimson Flames.
PRESSED_FALLBACKS = ("supporting_fire", "griffon_arrow")


def build_kit(build: Build, cd: ClassData, filler: str = "snipe") -> Kit:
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

    def el(key):
        """The element of a skill's hits, its tooltip's (Season 2's data; 0.2.524)."""
        return cd.damage_element(SID[key])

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

    add_static("FOCUSEYE", {0: ("accuracy", 1.0), 1: ("amp_pve", 0.01), 3: ("double", 0.01)})
    add_static("HRESOLVE", {0: ("crit_dmg", 0.01)})

    # proc passives (hooks): on-hit, on-DoT-target, on-slow-target, on-crit ------
    def proc_def(key, chance_idx, dmg_idx, icd_idx):
        if lv(key) <= 0:
            return None
        v = cd.vals(SID[key], lv(key))
        return (float(v[chance_idx]) / 100.0, float(v[dmg_idx][0]), float(v[dmg_idx][1]) / 100.0, ms(v[icd_idx]))
    conc = proc_def("CONCFIRE", 0, 1, 3)       # vs a target taking DoT
    root = proc_def("ROOTEYE", 0, 1, 3)        # vs a Slowed/Rooted target
    melee = proc_def("MELEEFIRE", 0, 1, 4)     # on any hit
    hsoul = proc_def("HSOUL", 0, 1, 3)         # on a Critical Hit

    # Barrage (Season 2): each Arrow Scattershot hit adds a stack of All Element Damage Boost for 5s, up to 10
    scatter = cd.skills.get(SID["SCATTER"]) or {}
    barrage = _barrage(cd, lv("SCATTER")) if lv("SCATTER") > 0 else None

    def hook(sim, t, info):
        if barrage and info["source"] == scatter.get("name") and "dot" not in info["tags"]:
            n, until = sim.kit_state.get("barrage", (0, 0.0))
            n = min(barrage[2], (n if until > t else 0) + 1)
            sim.kit_state["barrage"] = (n, t + barrage[0])
            sim.buff("barrage", barrage[0], {"elem_amp": barrage[1] * n}, t=t)
        if "proc" in info["tags"] or "dot" in info["tags"]:
            return
        if melee and sim.proc("melee_fire", melee[0], melee[3], t):
            sim.hit("Melee Fire", melee[1], melee[2], tags=("proc",), element=el("MELEEFIRE"))
        if conc and sim.has_debuff("bleed", t) and sim.proc("concentrated_fire", conc[0], conc[3], t):
            sim.hit("Concentrated Fire", conc[1], conc[2], tags=("proc",), element=el("CONCFIRE"))
        if root and sim.has_debuff("slow", t) and sim.proc("rooting_eye", root[0], root[3], t):
            sim.hit("Rooting Eye", root[1], root[2], tags=("proc",), element=el("ROOTEYE"))
        if hsoul and sim.proc("hunters_soul", hsoul[0] * ASSUME["crit_rate"], hsoul[3], t):
            sim.hit("Hunter's Soul", hsoul[1], hsoul[2], tags=("proc",), element=el("HSOUL"))

    # ----------------------------------------------------------------- actives
    sn_f, sn_c = dmg("SNIPE")

    def snipe_cast(sim, a):
        mods = {"multihit": 0.5} if has("SNIPE", 3) else None
        sim.hit("Snipe", sn_f, sn_c, mods=mods, element=el("SNIPE"))
        sim.gain_mp(120 * (1.2 if has("SNIPE", 1) else 1.0))
        if has("SNIPE", 4):
            sim.reduce_cd("deadshot", 1.0)
        if has("SNIPE", 5):
            k = ASSUME["chain_frac"]
            sim.hit("Tempest Arrow", sn_f * k, sn_c * k, delay=TIMING["chain_followup"], element=el("SNIPE"))
    sn_t = TIMING["snipe"] + (TIMING["tempest_arrow"] if has("SNIPE", 5) else 0.0)   # the chain is its own press
    A["snipe"] = Action("snipe", "Snipe", SID["SNIPE"], sn_t, on_cast=snipe_cast, is_filler=True)

    te_f, te_c = dmg("TEMPEST")

    def tempest_cast(sim, a):
        sim.hit("Tempest Shot", te_f, te_c, mult=1.12 if has("TEMPEST", 3) else 1.0, element=el("TEMPEST"))
    A["tempest_shot"] = Action("tempest_shot", "Tempest Shot", SID["TEMPEST"], TIMING["tempest_shot"],
                               skill_speed=0.2 if has("TEMPEST", 5) else 0.0, on_cast=tempest_cast, is_filler=True)

    # Marking Shot (grants Precision: +Critical Hit, and since Season 2 +All Element Damage Boost)
    mk_f, mk_c = dmg("MARK")
    mkv = cd.vals(SID["MARK"], max(1, lv("MARK")))
    prec_crit = float(mkv[3]) if len(mkv) > 3 and isinstance(mkv[3], (int, float)) else 300.0
    prec_elem = _tooltip_share(cd, SID["MARK"], mkv, r"all Element Damage Boost by \{(\d+)\}%")
    prec_dur = (ms(mkv[2]) if isinstance(mkv[2], dict) else 10.0) + (5.0 if has("MARK", 3) else 0.0)

    def mark_cast(sim, a):
        tags = ("crit", "noparry") if has("MARK", 5) else ()
        sim.hit("Marking Shot", mk_f, mk_c, tags=tags, element=el("MARK"))
        stats = {"crit": prec_crit}
        if prec_elem:
            stats["elem_amp"] = prec_elem
        if has("MARK", 1):
            stats["perfect"] = 0.10       # +10% Perfect Chance while it lasts (+5% before the 25 November 2026 patch)
        sim.buff("precision", prec_dur, stats)
    # Its level-12 option "+1 consecutive use": two presses a cooldown, as the player-target kit counts it (0.2.557)
    A["marking_shot"] = Action("marking_shot", "Marking Shot", SID["MARK"], TIMING["marking_shot"],
                               cooldown=cd.cd(SID["MARK"], lv("MARK")), mp=cd.mp(SID["MARK"], lv("MARK")),
                               uses=2 if has("MARK", 4) else 1, on_cast=mark_cast)

    # Gale Arrow (grants Gale: +Combat Speed, +PvE Damage Boost)
    ga_f, ga_c = dmg("GALE")
    gav = cd.vals(SID["GALE"], max(1, lv("GALE")))
    gale_spd = float(gav[3]) / 100.0 if len(gav) > 3 and isinstance(gav[3], (int, float)) else 0.07
    gale_amp = float(gav[4]) / 100.0 if len(gav) > 4 and isinstance(gav[4], (int, float)) else 0.07
    gale_dur = (ms(gav[2]) if isinstance(gav[2], dict) else 10.0) + (5.0 if has("GALE", 1) else 0.0)
    gale_cd = cd.cd(SID["GALE"], lv("GALE")) - (10 if has("GALE", 5) else 0)

    def gale_cast(sim, a):
        sim.hit("Gale Arrow", ga_f, ga_c, element=el("GALE"))
        sim.buff("gale", gale_dur, {"combat_speed": gale_spd, "amp": gale_amp})
    A["gale_arrow"] = Action("gale_arrow", "Gale Arrow", SID["GALE"], TIMING["gale_arrow"],
                             cooldown=gale_cd, mp=cd.mp(SID["GALE"], lv("GALE")), on_cast=gale_cast)

    # Drill Dart (Bleed DoT)
    dr_f, dr_c = dmg("DRILL")
    drv = cd.vals(SID["DRILL"], max(1, lv("DRILL")))
    # the Bleed's time: the tooltip's only time value (Season 2 put its Incoming Heal and HP absorption cuts ahead of it)
    bleed_dur = (next((ms(x) for x in drv if isinstance(x, dict)), 6.0)) + (2.0 if has("DRILL", 2) else 0.0)
    bl_f = float(drv[2][0]) / max(1.0, bleed_dur)      # client value is the total; spread per tick
    bl_c = float(drv[2][1]) / 100.0 / max(1.0, bleed_dur)

    def drill_cast(sim, a):
        n = 2 if has("DRILL", 5) else 1
        # Lv 12 "Multi-Hit on hit": a certain Multi-Hit, four extra hits (190 of 193 recorded hits with it; 0.2.382),
        # not +50 % Multi-Hit chance
        tags = ("multi",) if has("DRILL", 4) else ()
        sim.hit("Drill Dart", dr_f, dr_c, n=n, spread=0.2 * (n - 1), tags=tags, element=el("DRILL"))
        sim.dot("bleed", "Drill Dart (Bleed)", bl_f, bl_c, 1.0, bleed_dur, element=el("DRILL"))
    A["drill_dart"] = Action("drill_dart", "Drill Dart", SID["DRILL"], TIMING["drill_dart"],
                             cooldown=cd.cd(SID["DRILL"], lv("DRILL")),
                             skill_speed=0.2 if has("DRILL", 3) else 0.0, on_cast=drill_cast)

    # Snare Shot (Slow, which Rooting Eye's proc needs: 3 s since Season 2, 5 s before; it no longer gates Burst Arrow)
    sr_f, sr_c = dmg("SNARE")
    srv = cd.vals(SID["SNARE"], max(1, lv("SNARE"))) or []
    slow_dur = next((ms(x) for x in srv if isinstance(x, dict)), 3.0) + (2.0 if has("SNARE", 5) else 0.0)

    def snare_cast(sim, a):
        sim.hit("Snare Shot", sr_f, sr_c, element=el("SNARE"))
        sim.debuff("slow", slow_dur)
    A["snare_shot"] = Action("snare_shot", "Snare Shot", SID["SNARE"], TIMING["snare_shot"],
                             cooldown=cd.cd(SID["SNARE"], lv("SNARE")),
                             skill_speed=0.2 if has("SNARE", 2) else 0.0,
                             mp=cd.mp(SID["SNARE"], lv("SNARE")), on_cast=snare_cast)

    # Burst Arrow: since Season 2 usable while Precision is up (on a Slowed or Rooted target before), and it grants
    # Inspiration (the patch notes' Resonance: +20% All Element Damage Boost for 5s, 7s with its level-16 option, which
    # reset its cooldown on a 25% chance before); its level-12 option is "Extra damage on hit" (up to 20% on fewer
    # targets before)
    bu_f, bu_c = dmg("BURST")
    buv = cd.vals(SID["BURST"], max(1, lv("BURST"))) or []
    insp_elem = _tooltip_share(cd, SID["BURST"], buv, r"Inspiration: Increases all Element Damage Boost by \{(\d+)\}%")
    insp_dur = next((ms(x) for x in buv if isinstance(x, dict)), 5.0) + (2.0 if has("BURST", 5) else 0.0)

    def burst_cast(sim, a):
        mods = {"multihit": 0.5} if has("BURST", 2) else None
        sim.hit("Burst Arrow", bu_f, bu_c, mult=1.0 + ASSUME["extra_damage_frac"] if has("BURST", 4) else 1.0,
                mods=mods, element=el("BURST"))
        if insp_elem:
            sim.buff("inspiration", insp_dur, {"elem_amp": insp_elem})
    A["burst_arrow"] = Action("burst_arrow", "Burst Arrow", SID["BURST"], TIMING["burst_arrow"],
                              cooldown=cd.cd(SID["BURST"], lv("BURST")), requires=("precision",), on_cast=burst_cast)

    # Suppressing Arrow
    su_f, su_c = dmg("SUPPRESS")

    def suppress_cast(sim, a):
        mods = {"multihit": 0.5} if has("SUPPRESS", 1) else None
        sim.hit("Suppressing Arrow", su_f, su_c, mods=mods, element=el("SUPPRESS"))
    A["suppressing_arrow"] = Action("suppressing_arrow", "Suppressing Arrow", SID["SUPPRESS"],
                                   TIMING["suppressing_arrow"], cooldown=cd.cd(SID["SUPPRESS"], lv("SUPPRESS")),
                                   skill_speed=0.2 if has("SUPPRESS", 3) else 0.0, on_cast=suppress_cast)

    # Explosion Trap
    tr_f, tr_c = dmg("TRAP")
    # Its level-16 option "+1 consecutive use": two traps a cooldown, as the player-target kit counts it (0.2.557)
    A["explosion_trap"] = Action("explosion_trap", "Explosion Trap", SID["TRAP"], TIMING["explosion_trap"],
                                 cooldown=cd.cd(SID["TRAP"], lv("TRAP")), mp=cd.mp(SID["TRAP"], lv("TRAP")),
                                 uses=2 if has("TRAP", 5) else 1,
                                 on_cast=lambda sim, a: sim.hit("Explosion Trap", tr_f, tr_c, element=el("TRAP")))

    # Deadshot (charge nuke; +35% with Precision)
    dv = cd.vals(SID["DEADSHOT"], max(1, lv("DEADSHOT")))
    ds_idx = 1 if ASSUME["deadshot_charge"] >= 3 else 0
    ds_f, ds_c = float(dv[ds_idx][0]), float(dv[ds_idx][1]) / 100.0

    # its level 16, "Extra damage on landing [Deadshot]", as the kit takes the options that give no number (0.2.545)
    ds_extra = 1.0 + ASSUME["extra_damage_frac"] if has("DEADSHOT", 5) else 1.0

    def deadshot_cast(sim, a):
        mult = (1.35 if sim.has_buff("precision") else 1.0) * ds_extra
        tags = ("multi",) if has("DEADSHOT", 4) else ()
        sim.hit("Deadshot", ds_f, ds_c, mult=mult, tags=tags, element=el("DEADSHOT"))
    A["deadshot"] = Action("deadshot", "Deadshot", SID["DEADSHOT"], TIMING["deadshot"],
                           cooldown=cd.cd(SID["DEADSHOT"], lv("DEADSHOT")),
                           mp=0.0 if has("DEADSHOT", 1) else cd.mp(SID["DEADSHOT"], lv("DEADSHOT")),
                           skill_speed=0.3 if has("DEADSHOT", 2) else 0.0,
                           on_cast=deadshot_cast, requires_charge=True, charge_level=3)

    # ------------------------------------------------------------- stigmas
    hres = cd.vals(SID["HRESOLVE"], lv("HRESOLVE")) if lv("HRESOLVE") > 0 else None
    hres_cd = float(hres[0]) / 100.0 if hres and isinstance(hres[0], (int, float)) else 0.0
    _build_stigmas(A, build, cd, stig, st, notes, el=el, hres_crit_dmg=hres_cd)
    # Arrow Scattershot: only on a staggered boss, one train of presses a stagger
    scattershot = add_stagger_skill(A, build, cd, L, SID["SCATTER"], "arrow_scattershot",
                                    hits=ASSUME["arrow_scattershot_hits"], hit=ASSUME["arrow_scattershot_hit"],
                                    cast=TIMING["arrow_scattershot"])
    if scattershot is not None and "explosive" in A:
        # Season 2: Explosive Arrow pressed in Inspiration opens Arrow Scattershot for 3 s outside a stagger too; the
        # train of presses fits in it, and the press spends the window. The same skill on the same key: a macro or a
        # hotbar holds it once, as a chain step is pressed with its parent's key (``Action.chain_of``)
        def window_cast(sim, a, press=scattershot.on_cast):
            sim.buff("scattershot_window", 0.0)
            press(sim, a)
        A["arrow_scattershot_window"] = replace(scattershot, key="arrow_scattershot_window", cooldown=0.0,
                                                requires=("scattershot_window",), on_cast=window_cast,
                                                chain_of="arrow_scattershot")

    policy = _policy(A, filler)
    fallback_to_generic(A, policy, build, cd, notes)
    # Supporting Fire and Griffon Arrow, read from their tooltips, come before Tempest Shot, which is pressed whenever
    # nothing else is ready: below it they never came up, and the recorded Rangers press both (``PRESSED_FALLBACKS``).
    # Ambush Kick and Ensnaring Trap stay below it, as no recorded Ranger pressed either.
    press_before(policy, PRESSED_FALLBACKS, "tempest_shot")
    add_weave(A, WEAVE, sn_f, sn_c, mp=120 * (1.2 if has("SNIPE", 1) else 1.0), skip=("snipe",), element=el("SNIPE"))
    return Kit(actions=A, hooks=[hook], cond_mods=[], static=static, policy=policy,
               filler=filler, notes=notes, levels=L)


def _build_stigmas(A, build, cd, stig, st, notes, *, el=lambda key: None, hres_crit_dmg=0.0):
    def sdmg(key):
        v = cd.vals(SID[key], build.stigmas[SID[key]])
        f, c = v[0]
        return float(f), float(c) / 100.0

    # Vaizel's Authority: +Attack%; from stigma level 15 x1.5 Hunter's Resolve (its Critical Damage Boost) while it
    # lasts, since Season 2 (x1.5 Hunter's Soul before, which the kit left out). Bow of Blessing: +Critical Hit. Both
    # last their tooltip's time at the stigma's level, 10 s at level 1 to 20 s at level 20 (20 s at every level before
    # 0.2.525)
    if stig("VAIZEL"):
        vv = cd.vals(SID["VAIZEL"], build.stigmas[SID["VAIZEL"]])
        vstats = {"attack_pct": vv[0] / 100.0}
        if st("VAIZEL", 15) and hres_crit_dmg:
            vstats["crit_dmg"] = 0.5 * hres_crit_dmg
        vdur = next((ms(x) for x in vv if isinstance(x, dict)), 20.0)
        A["vaizel"] = Action("vaizel", cd.skills[SID["VAIZEL"]]["name"], SID["VAIZEL"], TIMING["stigma"],
                            cooldown=cd.cd(SID["VAIZEL"], build.stigmas[SID["VAIZEL"]]),
                            on_cast=lambda sim, a, s=vstats, d=vdur: sim.buff("vaizel", d, dict(s)))
    if stig("BOWBLESS"):
        bv = cd.vals(SID["BOWBLESS"], build.stigmas[SID["BOWBLESS"]])
        stats = {"crit": float(bv[0])}
        if st("BOWBLESS", 15):
            stats["crit_dmg"] = 0.20
        bdur = ms(bv[-1]) if isinstance(bv[-1], dict) else 20.0
        # Lv 5: +50% Multi-Hit Chance, and while it lasts every Multi-Hit lands all four extra hits (0.2.382, the
        # recorded Rangers' Multi-Hits in it), for the buff's own duration
        multi = (bdur, {"multihit": 0.5, MULTIHIT_FULL: 1.0}) if st("BOWBLESS", 5) else None

        def bowbless(sim, a, s=stats, multi=multi, d=bdur):
            sim.buff("bowbless", d, s)
            if multi:
                sim.buff("bowbless_multihit", multi[0], dict(multi[1]))
        A["bowbless"] = Action("bowbless", cd.skills[SID["BOWBLESS"]]["name"], SID["BOWBLESS"], TIMING["stigma"],
                              cooldown=cd.cd(SID["BOWBLESS"], build.stigmas[SID["BOWBLESS"]]),
                              on_cast=bowbless)

    # Explosive Arrow since Season 2: 50% more in Inspiration (50% more again at stigma level 10), where it opens Arrow
    # Scattershot for its tooltip's 3 s; level 5 takes 20 s off its cooldown, level 20 halves it on a hit in
    # Inspiration (it hit 20% harder on a Slowed or Rooted target before). It waits for Inspiration.
    ex_window = 0.0
    if stig("EXPLOSIVE"):
        ev = cd.vals(SID["EXPLOSIVE"], build.stigmas[SID["EXPLOSIVE"]]) or []
        ex_window = next((ms(x) for x in ev if isinstance(x, dict)), 3.0)
    for key in ("EXPLOSIVE", "ASTORM", "ILLUSORY", "SEALING", "ASMITE"):
        if not stig(key):
            continue
        akey = key.lower()
        f, c = sdmg(key)
        cooldown = cd.cd(SID[key], build.stigmas[SID[key]]) - (20.0 if key == "EXPLOSIVE" and st("EXPLOSIVE", 5) else 0.0)

        def nuke(sim, a, key=key, f=f, c=c, cooldown=cooldown):
            tags = ("crit",) if (key == "EXPLOSIVE" and st("EXPLOSIVE", 15)) else ()
            mult = 1.0
            if key == "EXPLOSIVE" and sim.has_buff("inspiration"):
                mult += 0.50 + (0.50 if st("EXPLOSIVE", 10) else 0.0)
                sim.buff("scattershot_window", ex_window)
                if st("EXPLOSIVE", 20):
                    sim.reduce_cd(a.key, 0.5 * sim.remaining_cd(a.key))
            sim.hit(a.name, f, c, mult=mult, tags=tags, element=el(key))
            if key == "ASMITE" and st("ASMITE", 5):
                sim.buff("assault_smite", 5.0, {"attack_pct": 0.20})
        # Assault Smite: cooldown reduction no longer applies and its skill speed is 50 % higher (Season 2)
        assault = key == "ASMITE"
        A[akey] = Action(akey, cd.skills[SID[key]]["name"], SID[key], TIMING["stigma"], cooldown=cooldown,
                         mp=cd.mp(SID[key], build.stigmas[SID[key]]), on_cast=nuke,
                         requires=("inspiration",) if key == "EXPLOSIVE" else (),
                         affected_by_cdr=not assault, skill_speed=0.5 if assault else 0.0)


def _barrage(cd: ClassData, level: int):
    """(seconds, All Element Damage Boost a stack, most stacks) of the Barrage Arrow Scattershot grants on hit, from its
    tooltip (Season 2); None when it names none."""
    tip = cd.skills[SID["SCATTER"]].get("tip") or ""
    grant = re.search(r"grants Barrage for \{(\d+)\}", tip)
    share = re.search(r"Barrage: Increases all Element Damage Boost by \{(\d+)\}% \(Up to (\d+) stacks\)", tip)
    v = cd.vals(SID["SCATTER"], max(1, level)) or []
    try:
        return ms(v[int(grant.group(1))]), float(v[int(share.group(1))]) / 100.0, int(share.group(2))
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        return None


def _tooltip_share(cd: ClassData, sid: int, vals: list, pattern: str) -> float:
    """A percentage a tooltip names by a placeholder (``pattern`` captures its index), as a share; 0 when it names
    none."""
    m = re.search(pattern, cd.skills[sid].get("tip") or "")
    try:
        return float(vals[int(m.group(1))]) / 100.0 if m else 0.0
    except (IndexError, TypeError, ValueError):
        return 0.0


def _policy(actions: dict, filler: str) -> list:
    # Season 2: Burst Arrow right after Marking Shot (it needs Precision and grants Inspiration), then Explosive Arrow
    # (it waits for Inspiration and opens Arrow Scattershot's window, whose press comes next)
    order = ["arrow_scattershot", "vaizel", "bowbless", "marking_shot", "burst_arrow", "explosive",
             "arrow_scattershot_window", "gale_arrow", "astorm", "illusory", "sealing", "asmite", "deadshot",
             "drill_dart", "snare_shot", "suppressing_arrow", "explosion_trap", "tempest_shot"]
    pol = [k for k in order if k in actions]
    pol.append(filler)
    return pol
