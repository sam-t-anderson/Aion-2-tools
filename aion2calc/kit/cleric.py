"""Cleric kit built from the global client's skill tables.

The Cleric is a healer that deals damage through a debuff-gated rotation, and
the generic model does not see the gating or the buffs.  This kit adds:

* **Chain of Torment and Debilitating Mark -> Condemnation.**  Since Season 2 (the
  16 December 2026 update, 0.2.529) Condemnation, a 3s-cooldown nuke, is usable for
  3s after Chain of Torment and 2s after Debilitating Mark, as their tooltips say
  (while Chain of Torment's damage-over-time was on the target before); its
  level-16 option removes its cooldown (a certain Multi-Hit before), so it is
  pressed back to back in each window, and its level-12 option is +300 skill
  Critical Hit (a cooldown reset on a critical hit before).  Without the level-16
  option Debilitating Mark waits until Condemnation's cooldown ends within the
  window it opens, so each of the two skills is worth a Condemnation.
* **The basic chain.**  Earth's Retribution, then Thunder and Lightning (0.2.309;
  pressed after 88% of Earth's Retributions in the recorded fights), and
  Discharge, the chain follow-up.
* **Divine Aura** (a strong cooldown delivered over its duration) and charged
  **Bolt**.
* **Light of Protection** (a party aura left on: +PvE Damage Boost), Prayer of
  Amplification (+Attack, and +PvE Damage Boost from stigma level 5) and Earth
  Punishment (its damage-over-time interval halved from stigma level 5 since
  Season 2, Condemnation crits on its targets before), plus the Empyrean Lord's
  Grace on-hit rider, the Earth's Grace / Empyrean Lord's Grace crit stats and,
  since Season 2, Radiant Benediction's All Element Damage Boost on a hit.
* **Elements** (Season 2).  Each attack deals the element its tooltip names, Earth
  or Wind, which All Element Damage Boost raises; Thunder and Lightning and Divine
  Punishment, with no tooltip of their own, take their chain's.  Debilitating
  Mark's animation is 30% faster, and Assault Mark takes no cooldown reduction
  and is 50% faster.

Heals carry no damage, so no priority list holds them, but since 0.2.317 they
take the Cleric's time in a boss fight: the recorded Clerics' heal rate
(:data:`ASSUME` ``heals_per_minute``, ``0`` for a Cleric doing nothing but
damage) at a heal's action time, spread over every other press.  A training
dummy deals no damage, so there the Cleric never heals.  Every damage number
comes from ``data/global/classes/cleric.json``; only values the client does not
expose live in :data:`TIMING` / :data:`ASSUME`.
"""
from __future__ import annotations

import re

from ..sim.engine import Action
from .base import Build, ClassData
from .common import Kit, add_stagger_skill, fallback_to_generic, ms, spec_options  # noqa: F401

__all__ = ["build_kit", "spec_options"]

SID = dict(
    RETRIB=17010000, JUDGMENT=17040000, DMARK=17080000, DAURA=17150000, TORMENT=17070000,
    SCATTER=17370000, CONDEMN=17350000, BOLT=17060000, DEFI=17240000, HEALLIGHT=17100000,
    WARM=17710000, ELBEN=17720000, ELGRACE=17730000, HEALENH=17740000, IMMORTAL=17750000,
    HEALBLK=17760000, PRAYERCONC=17770000, EGRACE=17780000, SURVWILL=17790000, RADBEN=17800000,
    VOICE=17300000, EPUNISH=None, POWERBURST=None, ASSAULTMARK=None, PRAYAMP=None,
    LIGHTPROT=None, ROOTST=None,
)

#: Action time in seconds at 0% Combat Speed.  Measured (0.2.307, Thunder and Lightning 0.2.309) from
#: one recorded global Cleric's casts (docs/methodology.md "Measured action times"); ``bolt`` is its
#: charge plus the release, and ``discharge`` the Earth's Retribution chain press, charged to Earth's
#: Retribution at the chain's chance.  Judgment Thunder keeps its estimate (not pressed in the captures).
#: ``heal`` is a heal press (0.2.317), the same measure pooled over the heals of 14 Clerics in the log
#: server's uploads (475 presses followed by another within 1.5 s).
TIMING = {
    "earths_retribution": 0.62, "judgment_thunder": 0.85, "chain_of_torment": 0.64,
    "condemnation": 0.52, "debilitating_mark": 0.81, "divine_aura": 0.57, "bolt": 1.56,
    "chain_followup": 0.55, "stigma": 0.71, "discharge": 0.80, "thunder_and_lightning": 0.55,
    "heal": 0.45,
    "lightning_strike_scattershot": 3.59,   # the presses of a stagger, 22.8 hits at 0.147 s each (0.2.379;
                                            #   docs/methodology.md "The stagger skills from the recordings")
}

ASSUME = {
    "bolt_charge": 3,
    "divine_aura_ticks": 5,       # the aura's listed damage is its total, delivered over 5s
    "crit_rate": 0.60,
    "chain_frac": 1.5,            # Discharge (Earth's Retribution chain); community L45 parses put
                                  #   detected chains at ~1.4-1.9x, so 1.5 (was 0.85) class-wide
    "discharge_chance": 0.5,      # Earth's Retribution -> Discharge chain trigger
    "thunder_frac": 1.12,         # Thunder and Lightning (the basic chain's second step, no client
                                  #   coefficient) per press vs Earth's Retribution — recorded 1.09-1.16
    # Divine Punishment is Judgment Thunder's companion strike (fires "on landing"; the idx5 spec
    # fires it an extra time). A community L45 parse put it ~1.09x Judgment per hit and ~= its total
    # (~11% of damage); it was dropped entirely because the hand cast bypassed the generic reader.
    "divine_punishment_frac": 1.09,
    "judgment_cadence": 2.2,      # Judgment Thunder is a heavy swing used on a cadence, not pure spam
    # Divine Aura ticks every 0.8 s (0.6 s with "+50% attacking speed") through its 5 s (8 s with "+3s
    # duration"), the first one period after the cast: 6, 8, 10 and 13 ticks a cast, as the archived server
    # logs show for the four spec mixes. Each tick is a fifth of the listed damage (0.30-0.47 of a
    # Condemnation hit recorded, 0.31 modelled at the typical levels).
    "divine_aura_period": 0.8,
    "divine_aura_period_fast": 0.6,
    # Heal presses (Healing Light, Light of Regeneration, Radiant Recovery, now and then Absolution or
    # Benevolence) a minute of boss fight: 587 in 128.5 minutes of 61 recorded fights (0.2.317; the median
    # fight 4.45, quartiles 1.3-7.6), as often inside Earth Punishment's windows as outside them.
    "heals_per_minute": 4.6,
    # Lightning Strike Scattershot, usable only on a staggered boss: pressed back to back once the opening skills are
    # out, one train of presses a stagger (0.2.379; 13 Clerics, 80 staggers, every fight counted once over its uploads):
    "lightning_strike_scattershot_hits": 22.8,   # hits a stagger (four a press, 0.15 s apart)
    "lightning_strike_scattershot_hit": 0.26,    # each hit against the tooltip's value, measured against Earth's
                                                 #   Retribution (the tooltip split evenly over a press's four hits
                                                 #   would be 0.25)
}

# stigma skills resolved by name (ids vary; look them up from the class data)
_STIG_NAMES = {
    "VOICE": "Voice of Doom", "EPUNISH": "Earth Punishment", "POWERBURST": "Power Burst",
    "ASSAULTMARK": "Assault Mark", "PRAYAMP": "Prayer of Amplification",
    "LIGHTPROT": "Light of Protection", "ROOTST": "Root",
}


def build_kit(build: Build, cd: ClassData, filler: str = "earths_retribution") -> Kit:
    # resolve stigma ids by name (robust to id drift)
    for key, name in _STIG_NAMES.items():
        s = cd.by_name.get(name)
        SID[key] = s["id"] if s else None

    L = build.effective_levels(cd)
    specs = {sid: set(v) for sid, v in build.specs.items()}

    def lv(key):
        sid = SID.get(key)
        return L.get(sid, 0) if sid else 0

    def has(key, idx):
        sid = SID[key]
        if sid is None or (sid + 10 * idx) not in specs.get(sid, set()):
            return False
        spec = next((s for s in cd.skills[sid]["specs"] if s["id"] == sid + 10 * idx), None)
        return spec is not None and spec["unlock"] <= L.get(sid, 1)

    def stig(key):
        sid = SID.get(key)
        return sid is not None and sid in build.stigmas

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
        added: dict[str, float] = {}
        if lv(key) <= 0:
            return added
        v = cd.vals(SID[key], lv(key))
        for idx, (field, scale) in mapping.items():
            if idx < len(v) and isinstance(v[idx], (int, float)):
                static[field] = static.get(field, 0.0) + v[idx] * scale
                added[field] = v[idx] * scale
        return added

    # kept per passive: Prayer of Amplification's specializations raise each by half while it lasts
    graces = {"ELGRACE": add_static("ELGRACE", {0: ("crit", 1.0), 1: ("double", 0.01)}),
              "EGRACE": add_static("EGRACE", {0: ("crit_dmg", 0.01), 1: ("accuracy", 1.0)})}

    # Empyrean Lord's Grace on-hit extra damage (icd 1s)
    elg = None
    if lv("ELGRACE") > 0:
        v = cd.vals(SID["ELGRACE"], lv("ELGRACE"))
        elg = (float(v[2][0]), float(v[2][1]) / 100.0, ms(v[4]) if len(v) > 4 else 1.0)

    # Prayer of Amplification at stigma level 10: "x1.5 [Empyrean Lord's Grace] effect for the duration"
    elg_amp = st("PRAYAMP", 10)
    # Radiant Benediction since Season 2: a hit gives the caster All Element Damage Boost for 10 s, on a 10 s cooldown
    rb = cd.vals(SID["RADBEN"], lv("RADBEN")) if lv("RADBEN") > 0 else []
    radiant = float(rb[2]) / 100.0 if len(rb) > 2 and isinstance(rb[2], (int, float)) else 0.0

    def hook(sim, t, info):
        if "proc" in info["tags"] or "dot" in info["tags"]:
            return
        if elg and sim.proc("empyrean_grace", 1.0, elg[2], t):
            k = 1.5 if elg_amp and sim.has_buff("prayamp", t) else 1.0
            # a proc that multi-hits like a pressed skill (model.stats.MULTIHIT_PROCS)
            sim.hit("Empyrean Lord's Grace", elg[0] * k, elg[1] * k, element=cd.damage_element(SID["ELGRACE"]),
                    tags=("proc", "multihits"))
        if radiant and sim.proc("radiant_benediction", 1.0, 10.0, t):
            sim.buff("radiant_benediction", 10.0, {"elem_amp": radiant}, t=t)

    # ----------------------------------------------------------------- actives
    re_f, re_c = dmg("RETRIB")
    discharge_chance = ASSUME["discharge_chance"] + (0.20 if has("RETRIB", 2) else 0.0)

    def retrib_cast(sim, a):
        mods = {"multihit": 0.5} if has("RETRIB", 3) else None
        sim.hit("Earth's Retribution", re_f, re_c, element="earth", mods=mods)
        sim.gain_mp(110 * (1.2 if has("RETRIB", 1) else 1.0))
        sim.buff("retribution_chain", sim.cfg.chain_window)
        if sim.proc("discharge", discharge_chance, 0.0, sim.t):
            k = ASSUME["chain_frac"]
            sim.hit("Discharge", re_f * k, re_c * k, element="earth", delay=TIMING["chain_followup"])
            if has("RETRIB", 4):
                sim.reduce_cd("bolt", 7.0)
    # Discharge is its own press; the kit folds it into Earth's Retribution, so its time is too. While its
    # chain window is open the basic chain sits on Thunder and Lightning, so Earth's Retribution comes back
    # only after that step or once the window lapses (0.2.317: in the uploads never twice in a row in 880
    # presses, and 3.15 s or more apart, never less, with no Thunder and Lightning between).
    A["earths_retribution"] = Action("earths_retribution", "Earth's Retribution", SID["RETRIB"],
                                     TIMING["earths_retribution"] + discharge_chance * TIMING["discharge"],
                                     element="earth", on_cast=retrib_cast, is_filler=True,
                                     requires=("!retribution_chain",))

    # Thunder and Lightning: the basic chain's second step, pressed right after Earth's Retribution.
    # Not in the skill table, so its size is measured against Earth's Retribution.
    tl = ASSUME["thunder_frac"]

    # Since Season 2 the Cleric's attack skills deal elemental damage; the chain's steps take Earth's Retribution's
    # element, as Discharge always has (Thunder and Lightning has no tooltip of its own in the skill table)
    tl_el = cd.damage_element(SID["RETRIB"])

    def thunder_cast(sim, a):
        sim.buff("retribution_chain", 0.0)            # spent
        sim.hit("Thunder and Lightning", re_f * tl, re_c * tl, element=tl_el)
    A["thunder_and_lightning"] = Action("thunder_and_lightning", "Thunder and Lightning", 17020000,
                                        TIMING["thunder_and_lightning"], requires=("retribution_chain",),
                                        on_cast=thunder_cast, chain_of="earths_retribution")

    ju_f, ju_c = dmg("JUDGMENT")
    dp_frac = ASSUME["divine_punishment_frac"]
    ju_el = cd.damage_element(SID["JUDGMENT"])        # Wind (Season 2's tooltip), its Divine Punishment's too

    def judg_cast(sim, a):
        sim.hit("Judgment Thunder", ju_f, ju_c, element=ju_el, mult=1.12 if has("JUDGMENT", 2) else 1.0)
        # Divine Punishment rides every Judgment Thunder (idx5 fires it an extra time).
        n = 2 if has("JUDGMENT", 5) else 1
        sim.hit("Divine Punishment", ju_f * dp_frac, ju_c * dp_frac, element=ju_el, n=n, spread=0.2 * (n - 1))
    A["judgment_thunder"] = Action("judgment_thunder", "Judgment Thunder", SID["JUDGMENT"],
                                   TIMING["judgment_thunder"], cooldown=ASSUME["judgment_cadence"],
                                   affected_by_cdr=False, on_cast=judg_cast, is_filler=True)

    # Chain of Torment (DoT debuff -> gates Condemnation)
    tv = cd.vals(SID["TORMENT"], max(1, lv("TORMENT")))
    to_f, to_c = float(tv[0][0]), float(tv[0][1]) / 100.0
    to_dur = ms(tv[6]) if len(tv) > 6 and isinstance(tv[6], dict) else 10.0
    tdot_f = float(tv[4][0]) / max(1.0, to_dur)
    tdot_c = float(tv[4][1]) / 100.0 / max(1.0, to_dur) if isinstance(tv[4][1], (int, float)) else 0.0

    to_dur += 3.0 if has("TORMENT", 2) else 0.0           # +3s Damage over Time
    to_every = 0.5 if has("TORMENT", 5) else 1.0          # Damage over Time interval -50%
    # "Reduces enemy PvE Damage Tolerance by {2}%" while it lasts, +10% with the level-12 specialization
    to_tol = (float(tv[2]) if len(tv) > 2 and isinstance(tv[2], (int, float)) else 0.0) / 100.0 \
        + (0.10 if has("TORMENT", 4) else 0.0)
    torment_window = _condemnation_window(cd, SID["TORMENT"])            # 3 s since Season 2
    to_el = cd.damage_element(SID["TORMENT"])                             # its damage over time's too (Season 2)

    def torment_cast(sim, a):
        sim.hit("Chain of Torment", to_f, to_c, element="earth", tags=("noparry",) if has("TORMENT", 5) else ())
        sim.dot("torment", "Chain of Torment (DoT)", tdot_f, tdot_c, to_every, to_dur, element=to_el)
        if torment_window:
            _open_condemnation(sim, torment_window)
        if to_tol:
            sim.debuff("torment_tolerance", to_dur, {"tol_red": to_tol})
    A["chain_of_torment"] = Action("chain_of_torment", "Chain of Torment", SID["TORMENT"],
                                   TIMING["chain_of_torment"], cooldown=cd.cd(SID["TORMENT"], lv("TORMENT")),
                                   mp=cd.mp(SID["TORMENT"], lv("TORMENT")), element="earth", on_cast=torment_cast)

    # Condemnation: usable for the time Chain of Torment and Debilitating Mark open it on use (Season 2; while
    # Chain of Torment's damage-over-time was on the target before). Its level-12 option is +300 skill Critical Hit
    # and its level-16 option removes its cooldown (a cooldown reset on a Critical Hit, and a certain Multi-Hit,
    # before)
    co_f, co_c = dmg("CONDEMN")
    co_mods = {"crit": 300.0} if has("CONDEMN", 4) else None
    dm_window = _condemnation_window(cd, SID["DMARK"])     # 2 s since Season 2

    def condemn_cast(sim, a):
        sim.hit("Condemnation", co_f, co_c, element="earth", mods=co_mods,
                mult=1.12 if has("CONDEMN", 2) else 1.0)       # "Up to +12% damage when less targets hit"
        if has("CONDEMN", 1):
            sim.gain_mp(100)
        # Debilitating Mark waits until Condemnation's cooldown ends within the window it opens: pressed right after
        # a Condemnation, its window would close before Condemnation is back (without the level-16 option)
        hold = sim.remaining_cd("condemnation") - dm_window if dm_window else 0.0
        if hold > 0:
            sim.buff("condemnation_cooling", hold)
    A["condemnation"] = Action("condemnation", "Condemnation", SID["CONDEMN"], TIMING["condemnation"],
                               cooldown=0.0 if has("CONDEMN", 5) else cd.cd(SID["CONDEMN"], lv("CONDEMN")),
                               element="earth", requires=("condemnation_window",), on_cast=condemn_cast)

    # Debilitating Mark (DoT)
    dv = cd.vals(SID["DMARK"], max(1, lv("DMARK")))
    dm_f, dm_c = float(dv[0][0]), float(dv[0][1]) / 100.0
    dm_dur = ms(dv[6]) if len(dv) > 6 and isinstance(dv[6], dict) else 10.0
    dmdot_f = float(dv[4][0]) / max(1.0, dm_dur)
    dmdot_c = float(dv[4][1]) / 100.0 / max(1.0, dm_dur) if isinstance(dv[4][1], (int, float)) else 0.0

    dm_every = 0.5 if has("DMARK", 5) else 1.0            # Damage over Time interval -50%
    dm_el = cd.damage_element(SID["DMARK"])                # Wind (Season 2's tooltip)

    def dmark_cast(sim, a):
        sim.hit("Debilitating Mark", dm_f, dm_c, element=dm_el)
        sim.dot("debil_mark", "Debilitating Mark (DoT)", dmdot_f, dmdot_c, dm_every, dm_dur, element=dm_el)
        if has("DMARK", 1):
            sim.gain_mp(150)
        if dm_window:
            _open_condemnation(sim, dm_window)
    # its animation 30 % faster since Season 2; held while Condemnation would not be back within its window
    A["debilitating_mark"] = Action("debilitating_mark", "Debilitating Mark", SID["DMARK"],
                                    TIMING["debilitating_mark"], cooldown=cd.cd(SID["DMARK"], lv("DMARK")),
                                    mp=0.0 if has("DMARK", 1) else cd.mp(SID["DMARK"], lv("DMARK")),
                                    skill_speed=0.3 if cd.season >= 2 else 0.0, on_cast=dmark_cast,
                                    requires=("!condemnation_cooling",))

    # Divine Aura (strong cooldown; ticks of a fifth of the listed damage through its duration)
    av = cd.vals(SID["DAURA"], max(1, lv("DAURA")))
    da_f, da_c = float(av[0][0]), float(av[0][1]) / 100.0
    da_every = ASSUME["divine_aura_period_fast" if has("DAURA", 3) else "divine_aura_period"]
    da_n = int((5.0 + (3.0 if has("DAURA", 4) else 0.0)) / da_every + 1e-9)
    da_k = da_n / ASSUME["divine_aura_ticks"]
    A["divine_aura"] = Action("divine_aura", "Divine Aura", SID["DAURA"], TIMING["divine_aura"],
                              cooldown=cd.cd(SID["DAURA"], lv("DAURA")) - (10.0 if has("DAURA", 5) else 0.0),
                              on_cast=lambda sim, a: sim.hit("Divine Aura", da_f * da_k, da_c * da_k,
                                                            element="earth", n=da_n, delay=da_every,
                                                            spread=da_every * (da_n - 1)))

    # Bolt (charge nuke)
    bv = cd.vals(SID["BOLT"], max(1, lv("BOLT")))
    b_idx = 1 if ASSUME["bolt_charge"] >= 3 else 0
    bo_f, bo_c = float(bv[b_idx][0]), float(bv[b_idx][1]) / 100.0
    # specializations: +30% Skill Speed, "Up to +20% damage when less targets hit", "Critical Hit on hit"
    bo_mult = 1.2 if has("BOLT", 4) else 1.0
    bo_tags = ("crit",) if has("BOLT", 5) else ()
    A["bolt"] = Action("bolt", "Bolt", SID["BOLT"], TIMING["bolt"] / (1.3 if has("BOLT", 3) else 1.0),
                       cooldown=cd.cd(SID["BOLT"], lv("BOLT")), mp=cd.mp(SID["BOLT"], lv("BOLT")),
                       on_cast=lambda sim, a: sim.hit("Bolt", bo_f, bo_c, element=cd.damage_element(SID["BOLT"]),
                                                      mult=bo_mult, tags=bo_tags),
                       requires_charge=True, charge_level=3)

    # ------------------------------------------------------------- stigmas
    _build_stigmas(A, build, cd, SID, stig, st, graces, static)

    # Heals: no damage, in a fight whose party takes damage (the boss scenario, not the dummy) their time at
    # the recorded rate is spread over every other press (sim.engine.Action.heal). Their MP is left out: the
    # Cleric's MP never runs short (Earth's Retribution restores 110 a press).
    if ASSUME["heals_per_minute"] > 0:
        A["heals"] = Action("heals", "Heals", SID["HEALLIGHT"], TIMING["heal"],
                            cooldown=60.0 / ASSUME["heals_per_minute"], affected_by_cdr=False, heal=True)
    # Lightning Strike Scattershot: only on a staggered boss, one train of presses a stagger
    add_stagger_skill(A, build, cd, L, SID["SCATTER"], "lightning_strike_scattershot",
                      hits=ASSUME["lightning_strike_scattershot_hits"], hit=ASSUME["lightning_strike_scattershot_hit"],
                      cast=TIMING["lightning_strike_scattershot"])

    policy = _policy(A, filler)
    fallback_to_generic(A, policy, build, cd, notes)
    return Kit(actions=A, hooks=[hook], cond_mods=[], static=static, policy=policy,
               filler=filler, notes=notes, levels=L)


def _build_stigmas(A, build, cd, SID, stig, st, graces, static):
    """Stigma actions. A stigma's specializations come with its level (5 / 10 / 15 / 20), not by choice."""
    def sdmg(key):
        v = cd.vals(SID[key], build.stigmas[SID[key]])
        f, c = v[0]
        return float(f), float(c) / 100.0

    # Light of Protection: a party aura switched on and left on (the recorded Cleric pressed it twice in
    # 16 minutes), so its +PvE Damage Boost is permanent; level 20 adds +10% Perfect Chance
    if stig("LIGHTPROT"):
        lv = cd.vals(SID["LIGHTPROT"], build.stigmas[SID["LIGHTPROT"]])
        static["amp_pve"] = static.get("amp_pve", 0.0) + lv[0] / 100.0
        if st("LIGHTPROT", 20):
            static["perfect"] = static.get("perfect", 0.0) + 0.10
    # Prayer of Amplification: +Attack% for its listed duration (10 s, 14.5 s at level 10); level 5 adds +20%
    # PvE Damage Boost, 10 and 15 raise Empyrean Lord's Grace and Earth's Grace by half, 20 adds +15% Attack
    if stig("PRAYAMP"):
        pv = cd.vals(SID["PRAYAMP"], build.stigmas[SID["PRAYAMP"]])
        pa = {"attack_pct": pv[0] / 100.0 + (0.15 if st("PRAYAMP", 20) else 0.0)}
        if st("PRAYAMP", 5):
            pa["amp"] = 0.20
        for key, level in (("ELGRACE", 10), ("EGRACE", 15)):
            if st("PRAYAMP", level):
                for field, v in graces.get(key, {}).items():
                    pa[field] = pa.get(field, 0.0) + 0.5 * v
        pdur = ms(pv[1]) if len(pv) > 1 and isinstance(pv[1], dict) else 10.0
        A["prayamp"] = Action("prayamp", cd.skills[SID["PRAYAMP"]]["name"], SID["PRAYAMP"], TIMING["stigma"],
                             cooldown=cd.cd(SID["PRAYAMP"], build.stigmas[SID["PRAYAMP"]]),
                             on_cast=lambda sim, a, s=pa, d=pdur: sim.buff("prayamp", d, dict(s)))

    # Earth Punishment: its hit, then its listed Damage over Time as a total over the duration (the archived
    # server logs show ten ticks of a tenth of the hit), and [Earth's Blessing] on the caster: +10% Double
    # Chance from level 10, +10% Attack from 15, both +10 s from 20. From level 5 its ticks come twice as often
    # since Season 2 ("-50% Damage over Time intervals"; Condemnation crit on its targets before).
    if stig("EPUNISH"):
        elv = build.stigmas[SID["EPUNISH"]]
        ev = cd.vals(SID["EPUNISH"], elv)
        ep_f, ep_c = float(ev[0][0]), float(ev[0][1]) / 100.0
        every = ms(ev[3]) if isinstance(ev[3], dict) else 1.0
        base_dur = ms(ev[4]) if isinstance(ev[4], dict) else 10.0
        dur = base_dur + (10.0 if elv >= 20 else 0.0)
        tick_f, tick_c = float(ev[2][0]) * every / base_dur, float(ev[2][1]) / 100.0 * every / base_dur
        if elv >= 5:
            every *= 0.5
        bless = {k: v for k, v, need in (("double", 0.10, 10), ("attack_pct", 0.10, 15)) if elv >= need}

        def ep_cast(sim, a):
            sim.hit(a.name, ep_f, ep_c, element="earth")
            sim.dot("epunish", "Earth Punishment (DoT)", tick_f, tick_c, every, dur, element="earth")
            if bless:
                sim.buff("earths_blessing", dur, dict(bless))
        A["epunish"] = Action("epunish", cd.skills[SID["EPUNISH"]]["name"], SID["EPUNISH"], TIMING["stigma"],
                              cooldown=cd.cd(SID["EPUNISH"], elv), mp=cd.mp(SID["EPUNISH"], elv),
                              element="earth", on_cast=ep_cast)

    for key in ("VOICE", "POWERBURST", "ROOTST", "ASSAULTMARK"):
        if not stig(key):
            continue
        akey = key.lower()
        f, c = sdmg(key)
        el = cd.damage_element(SID[key]) if cd.season >= 2 else "earth"     # Assault Mark: none (Season 2)
        # Assault Mark: cooldown reduction no longer applies and its skill speed is 50 % higher (Season 2)
        assault = key == "ASSAULTMARK" and cd.season >= 2
        A[akey] = Action(akey, cd.skills[SID[key]]["name"], SID[key], TIMING["stigma"],
                         cooldown=cd.cd(SID[key], build.stigmas[SID[key]]),
                         mp=cd.mp(SID[key], build.stigmas[SID[key]]),
                         element=el, affected_by_cdr=not assault, skill_speed=0.5 if assault else 0.0,
                         on_cast=lambda sim, a, f=f, c=c, el=el: sim.hit(a.name, f, c, element=el))


def _condemnation_window(cd: ClassData, sid: int) -> float:
    """How long a skill's use makes Condemnation usable, as its tooltip says ("[Condemnation] becomes available for 3s
    on skill use", Season 2); 0 without it."""
    m = re.search(r"\[Condemnation\] becomes available for (\d+(?:\.\d+)?)s", cd.skills[sid].get("tip") or "")
    return float(m.group(1)) if m else 0.0


def _open_condemnation(sim, seconds: float) -> None:
    """Condemnation usable for ``seconds`` from now, or longer if a window is already open that long."""
    cur = sim.buffs.get("condemnation_window")
    if cur is None or cur.until < sim.t + seconds:
        sim.buff("condemnation_window", seconds)


def _policy(actions: dict, filler: str) -> list:
    order = ["lightning_strike_scattershot", "prayamp", "bolt", "divine_aura", "voice", "epunish", "powerburst",
             "rootst", "assaultmark", "chain_of_torment", "condemnation", "debilitating_mark",
             "thunder_and_lightning", "judgment_thunder"]
    pol = [k for k in order if k in actions]
    pol.append(filler)
    return pol
