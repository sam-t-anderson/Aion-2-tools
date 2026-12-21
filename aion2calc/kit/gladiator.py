"""Gladiator kit built from the global client's skill tables.

Every damage number comes from ``data/global/classes/gladiator.json`` at the
build's effective level.  What the tooltip-driven generic kit cannot see — and
what this kit adds — is the melee structure that actually produces a
Gladiator's damage:

* **Furor gates Overhead Slam (Season 2).**  Mocking Blade, Rush Strike,
  Ruinous Blow and Rage Burst each grant Furor (+PvE Damage Boost and +Front
  Attack Damage Boost a stack, up to two), and Overhead Slam, its cooldown gone,
  is usable on a boss only while Furor lasts.  Aerial Snare still needs a
  knocked-down target (see :data:`ASSUME` ``boss_breakable``).
* **Chain skills.**  Keen Strike -> Reckless Strike, Overhead Slam -> Upward
  Strike, Ankle Slice -> Ankle Smash, Aerial Snare -> Forced Fall.  The generic
  kit ignores every chain follow-up; they are a large slice of melee damage.
* **Damage-amp buffs with real uptime.**  Furor, Zikel's Blessing (+Attack%),
  Rage Burst (+PvE Boost, and its Wounded's PvE Damage Tolerance cut at level
  20), Lunge Stance (+Combat Speed).
* **The on-hit passives** Murderous Burst (5-stack burst + Critical Damage
  Boost) and Destructive Impulse (flat extra vs Stagger/Impact).

Anything this kit does not model falls back to the generic tooltip reading, so
new content is still simulated.  Numbers the client does not expose live in
:data:`TIMING` and :data:`ASSUME` so they are easy to audit and to tune against
real combat-log captures.
"""
from __future__ import annotations

import re

from ..model.stats import MULTIHIT_FULL
from ..sim.engine import Action
from .base import Build, ClassData
from .common import Kit, add_stagger_skill, add_weave, fallback_to_generic, ms, spec_options  # noqa: F401 (spec_options is the module API)
from .generic import scale_of

__all__ = ["build_kit", "spec_options"]

SID = dict(
    KEEN=11020000, REND=11010000, LEAP=11190000, MOCK=11290000, OVER=11170000,
    SAR=11280000, ANKLE=11200000, CRUSH=11050000, RUSH=11360000, AERIAL=11300000,
    RUIN=11100000, DEFI=11260000,
    # passives
    SURV=11710000, PROT=11720000, BLOOD=11730000, IDENT=11740000, ATKPREP=11750000,
    IMPACT=11760000, DESTIMP=11770000, EXPCOUNTER=11780000, SURVWILL=11790000, MURDER=11800000,
    # stigmas
    BLADETOSS=11080000, FORCEDREST=11430000, WRATHWAVE=11240000, LUNGE=11400000,
    TENAC=11380000, ASSAULT=11700000, FRACRUSH=11450000, ZIKEL=11250000,
    LIFESTEAL=11340000, RAGE=11390000, FOCUSBLOCK=11110000, WAVEARMOR=11410000, ARMORBAL=11130000,
)

#: Action time of each skill in seconds at 0% Combat Speed (not in the client
#: data).  Measured (0.2.307) from the recorded casts of six global Gladiators:
#: the median time from a press to that player's next press (gaps up to 1.5 s)
#: plus the basic-attack steps woven in after it, less the 30 ms latency, at the
#: typical build's Combat Speed — see docs/methodology.md "Measured action
#: times".  ``keen_strike`` is a step of the basic-attack chain pressed on its
#: own, ``basic_combo`` Smashing Blow, ``upward_strike`` the Overhead Slam chain
#: press (charged to Overhead Slam when the chain is taken) and ``stigma`` the
#: stigma presses pooled.
#: ``chain_followup`` is the chain hit's delay, not an action time.
TIMING = {
    "keen_strike": 0.40, "rending_blow": 0.45, "leaping_slam": 0.47, "mocking_blade": 0.89,
    "overhead_slam": 0.40, "ankle_slice": 0.94, "crushing_wave": 0.93, "rush_strike": 0.54,
    "aerial_snare": 0.78, "ruinous_blow": 0.40, "chain_followup": 0.30, "stigma": 0.19,
    "basic_combo": 0.42, "upward_strike": 0.15,
    "sword_aura_rampage": 2.66,   # the presses of a stagger, 14.3 hits at 0.174 s each (0.2.379; docs/methodology.md
                                  #   "The stagger skills from the recordings")
}

#: Effects the tooltips leave out (assumptions; several were calibrated to a real
#: Gladiator dummy parse in 0.2.254 and re-measured on the log server's uploads in
#: 0.2.319 — see docs/methodology.md).  The skills below with no client coefficient
#: (Upward Strike and Smashing Blow) are measured relative to an Overhead Slam press.
#: Overhead Slam, Rending Blow and Smashing Blow land each press as two equal records
#: (together the tooltip once), so per-press ratios are the ones that hold.
ASSUME = {
    "boss_breakable": True,       # training boss stays knocked down, so Aerial Snare is available (Overhead Slam was
                                  # too before Season 2; since then Furor gates it on a boss)
    "furor_refresh": 1.0,         # Rush Strike and Mocking Blade wait while Furor has more than this many seconds
                                  # left, so they renew it rather than overlap the other grants (Season 2, 0.2.521):
                                  # on the calibration build Furor then lasts 74-77 % of a 120-300 s fight, not
                                  # 47-50 %, and the build deals 10 % more (0.5-2 s all within 1 % of each other)
    "chain_frac": 0.60,           # a generic chain follow-up vs the base hit (chains with no measured value)
    "upward_frac": 1.08,          # an Upward Strike press vs an Overhead Slam press, crits aside — measured
                                  # (0.2.319: 1.08 in the uploads; the 0.2.254 parse's 2.09 set it against one of
                                  # Overhead Slam's two records)
    "upward_chance": 0.90,        # Upward Strike follows ~90% of Overhead Slams once the chain is taken (0.2.319: 0.89
                                  # and 0.97 for the two uploaders with the most presses; 0.50 before)
    "overhead_spam_cd": 1.00,     # effective Overhead Slam cycle with no cooldown (Season 2 removed its base one;
                                  # before, the "Remove cooldown" specialization did) — recorded casts (0.2.307):
                                  # never under ~1 s apart (10th percentile 0.97 s, median 1.18 s, 223 intervals);
                                  # the uploaders with the spec sent no cooldown and pressed it 0.95-0.98 s apart at
                                  # the 10th percentile (0.2.319)
    "smashing_frac": 1.05,        # a Smashing Blow press vs Rending Blow's tooltip, crits aside: measured as 0.47 of
                                  # an Overhead Slam press (0.2.319 uploads), which is 1.04-1.06 of Rending Blow's
                                  # tooltip at the same skill levels on the data before Season 2. Season 2 halved
                                  # Overhead Slam and raised Rending Blow and Smashing Blow by about 20 %, so the hit
                                  # now follows Rending Blow (0.2.521)
    "ruinous_hits": 1,            # Ruinous Blow lands its tooltip once a press: 1.33 of it against Overhead Slam's
                                  # 1.00 at the uploaders' own levels and Attack (0.2.319), as one hit with the
                                  # extra-damage spec's +30% makes; its smaller follow-up record is part of that
                                  # (3 strikes before)
    "skill_crit": 0.30,           # "+30% skill Critical Hit": 30% more Critical Hit for that skill, not a certain
                                  # crit — no uploader's Ruinous Blow crit every time with it (0.2.319); Overhead
                                  # Slam's level-12 specialization since Season 2
    "murderous_icd": 3.0,         # Murderous Burst internal cooldown (parse: ~1 proc / 3s)
    "stagger_uptime": 0.0,        # share of time the boss carries Stagger/Impact (Destructive Impulse): no Destructive
                                  # Impulse hit landed on a boss in 115 minutes of the uploads' boss fights, nor in
                                  # the KR dummy logs; it lands on adds (0.2.319; 0.50 before)
    "murderous_stacks": 5,        # attacks to trigger Murderous Burst
    "extra_damage_frac": 0.30,    # "Extra damage on hit" specs that give no number (Ruinous Blow's, and Overhead
                                  # Slam's "Extra damage on 2 stacks of Furor" since Season 2)
    "rage_frac": 0.25,            # Rage Burst's hit against its tooltip, relative to Overhead Slam's (0.2.319 uploads:
                                  # 0.24 at the uploaders' own levels, 0.25 at the typical ones)
    "keen_frac": 0.65,            # the basic chain's steps against Keen Strike's tooltip, relative to Overhead Slam's
                                  # (0.2.319 uploads: 0.65 at the uploaders' own levels, 0.61 at the typical ones)
    # MP the recording Gladiators' readings show (0.2.319, two players, 103 fights): Rending Blow and Smashing
    # Blow cost the same (-93 each, Rending Blow's tooltip 120 less its -20% specialization), Overhead Slam and
    # Upward Strike restore 50 a press, and a basic-chain step 180 (with its +20% specialization; the
    # tooltip says 100). Over the fights the MP gained and spent balance (4,362 and 4,387 a minute).
    "overhead_mp": 50,
    "step_mp": 150,
    # Sword Aura Rampage, usable only on a staggered boss: pressed back to back once the opening skills are out, one
    # train of presses a stagger (0.2.379; 7 Gladiators, 39 staggers, every fight counted once over its uploads):
    "sword_aura_rampage_hits": 14.3,   # hits a stagger (four a press, 0.15 s apart)
    "sword_aura_rampage_hit": 0.22,    # each hit against the tooltip's value, measured against an Overhead Slam press
                                       #   (the tooltip split evenly over a press's four hits would be 0.25)
}

#: The basic-attack chain's three steps (name, share of the woven steps, damage per press against
#: Keen Strike), the woven steps after each press and after any press recorded too rarely (the
#: median of the per-skill rates), from the recorded fights (0.2.309; the main presses re-measured on
#: 45 boss fights in the log server's uploads in 0.2.319; docs/methodology.md "Woven basic
#: attacks").  Every step restores MP: the recorded MP reading rises 140-180 a step, Keen Strike's
#: tooltip says 100.
WEAVE = {
    "steps": (("Keen Strike", 0.40, 1.00), ("Rupture Strike", 0.32, 1.17), ("Wrathful Strike", 0.28, 1.60)),
    "after": {"rending_blow": 0.22, "basic_combo": 0.25, "overhead_slam": 0.10, "leaping_slam": 0.06,
              "ruinous_blow": 0.13, "rage": 0.01, "crushing_wave": 0.53, "mocking_blade": 0.41, "lunge": 0.05,
              "rush_strike": 0.10, "zikel": 0.0, "aerial_snare": 0.0, "ankle_slice": 1.06,
              "sword_aura_rampage": 2.32},
    "per_press": 0.10,
}


def build_kit(build: Build, cd: ClassData, filler: str = "keen_strike") -> Kit:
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

    # ---------------------------------------------------------------- passives
    static: dict[str, float] = {}

    def add_static(key, mapping):
        if lv(key) <= 0:
            return
        v = cd.vals(SID[key], lv(key))
        for idx, (field, scale) in mapping.items():
            if idx < len(v) and isinstance(v[idx], (int, float)):
                static[field] = static.get(field, 0.0) + v[idx] * scale

    add_static("IDENT", {0: ("crit", 1.0), 1: ("perfect", 0.01)})
    add_static("ATKPREP", {0: ("amp_pve", 0.01), 3: ("accuracy", 1.0)})
    add_static("IMPACT", {1: ("double", 0.01)})
    add_static("EXPCOUNTER", {0: ("front_amp", 0.01)})  # Front Attack Damage Boost (its own bucket)

    # on-hit passives ------------------------------------------------- hooks
    di_f = di_c = 0.0
    if lv("DESTIMP") > 0:
        di = cd.vals(SID["DESTIMP"], lv("DESTIMP"))
        di_f, di_c = float(di[0][0]), float(di[0][1]) / 100.0
    mb_f = mb_c = mb_cd = 0.0
    # Wave Armor, a skill this kit takes from the generic reading: its level-15 "x1.5 [Murderous Burst] effect for the
    # duration" (0.2.537), filled in by fallback_to_generic below
    fallback_scales: dict = {}
    if lv("MURDER") > 0:
        mv = cd.vals(SID["MURDER"], lv("MURDER"))
        mb_f, mb_c, mb_cd = float(mv[1][0]), float(mv[1][1]) / 100.0, mv[3] / 100.0

    def hook(sim, t, info):
        state = sim.kit_state.setdefault("gladiator", {"menace": 0})
        if "proc" in info["tags"] or "dot" in info["tags"]:
            return
        # Destructive Impulse: extra damage while the target carries Stagger/Impact.
        # Modeled as an on-hit rider with a ~1s internal cooldown (the client lists
        # no per-hit cooldown; a per-hit rider at this coefficient is implausibly
        # large), gated by how often the boss actually carries the status.
        if di_f and sim.proc("destructive_impulse", ASSUME["stagger_uptime"], 1.0, t):
            sim.hit("Destructive Impulse", di_f, di_c, tags=("proc",))
        # Murderous Burst: a stack per attack; at 5 stacks a burst and a Critical Damage
        # buff. A real parse bursts ~once every 3s (not once per 5 of this model's dense
        # attacks), so an internal cooldown gates it to the measured rate.
        if mb_f:
            state["menace"] += 1
            if state["menace"] >= ASSUME["murderous_stacks"] and t - state.get("mb_last", -1e9) >= ASSUME["murderous_icd"]:
                state["menace"] = 0
                state["mb_last"] = t
                k = scale_of(fallback_scales, "Murderous Burst", sim, t)
                sim.hit("Murderous Burst", mb_f * k, mb_c * k, tags=("proc",))
                sim.buff("murderous_burst", 3.0, {"crit_dmg": mb_cd * k})

    # ------------------------------------------------------------------ Furor
    # Season 2: Mocking Blade, Rush Strike, Ruinous Blow and Rage Burst grant Furor (PvE Damage Boost and Front
    # Attack Damage Boost a stack, up to two), and Overhead Slam is usable on a boss only while it lasts. A grant
    # adds a stack; the client doesn't say whether a shorter grant cuts a longer one short, so it doesn't here.
    # Rush Strike and Mocking Blade wait for Furor's last second (ASSUME "furor_refresh").
    def furor(sim):
        n, until = sim.kit_state.get("furor", (0, 0.0))
        return n if until > sim.t + 1e-9 else 0

    def gain_furor(sim, grant):
        if grant is None:
            return
        seconds, stats, most = grant
        n = min(most, furor(sim) + 1)
        _, until = sim.kit_state.get("furor", (0, 0.0))
        until = max(until if until > sim.t else 0.0, sim.t + seconds)
        sim.kit_state["furor"] = (n, until)
        sim.buff("furor", until - sim.t, {k: v * n for k, v in stats.items()})
        sim.buff("furor_held", max(0.0, until - sim.t - ASSUME["furor_refresh"]))

    def furor_of(key, level=None):
        return _furor(cd, SID[key], lv(key) if level is None else level)

    # ----------------------------------------------------------------- actives
    # The basic-attack chain pressed on its own (the filler): Keen Strike -> Rupture Strike ->
    # Wrathful Strike, one step a press, each restoring MP. Keen Strike's specs (4 targets, Reckless
    # Strike chain) ride its own step.
    ke_f, ke_c = dmg("KEEN")
    kb_f, kb_c = ke_f * ASSUME["keen_frac"], ke_c * ASSUME["keen_frac"]     # the steps as recorded
    keen_mp = ASSUME["step_mp"] * (1.2 if has("KEEN", 1) else 1.0)

    def keen_cast(sim, a):
        step, last = sim.chain.get("keen", (0, -99.0))
        if sim.t - last > sim.cfg.chain_window:
            step = 0
        step = step % len(WEAVE["steps"]) + 1
        sim.chain["keen"] = (step, sim.t)
        name, _, ratio = WEAVE["steps"][step - 1]
        mods = {"multihit": 0.5} if step == 1 and has("KEEN", 3) else None
        sim.hit(name, kb_f * ratio, kb_c * ratio, mods=mods)
        sim.gain_mp(keen_mp)
        if step == 1 and has("KEEN", 4):                # Season 2: Aerial Snare's cooldown (Ruinous Blow's before)
            sim.reduce_cd("aerial_snare", 1.0)
        if step == 1 and has("KEEN", 5):        # Reckless Strike chain
            k = ASSUME["chain_frac"]
            sim.hit("Reckless Strike", ke_f * k, ke_c * k, delay=TIMING["chain_followup"])
    A["keen_strike"] = Action("keen_strike", "Keen Strike", SID["KEEN"], TIMING["keen_strike"],
                              on_cast=keen_cast, is_filler=True)

    # Rending Blow (Stagger-gauge builder, strong single-target coef); Smashing Blow follows it
    re_f, re_c = dmg("REND")

    def rend_cast(sim, a):
        sim.hit("Rending Blow", re_f, re_c, mult=1.12 if has("REND", 4) else 1.0)
        sim.buff("rending_chain", sim.cfg.chain_window)
        if has("REND", 5):                              # Season 2: -1 s Ruinous Blow's cooldown on hit
            sim.reduce_cd("ruinous_blow", 1.0)
    rend_mp = cd.mp(SID["REND"], lv("REND")) * (0.8 if has("REND", 1) else 1.0)
    # While its chain is open Rending Blow's key presses Smashing Blow, so Rending Blow comes back only after
    # that step or once the window lapses (as the Templar's Pummel, 0.2.323).
    A["rending_blow"] = Action("rending_blow", "Rending Blow", SID["REND"], TIMING["rending_blow"],
                               mp=rend_mp, on_cast=rend_cast, requires=("!rending_chain",))

    # Leaping Slam (gap closer; its level-8 specialization cuts Impact-type Resist since Season 2, no damage)
    ls_f, ls_c = dmg("LEAP")

    def leap_cast(sim, a):
        sim.hit("Leaping Slam", ls_f, ls_c)
    A["leaping_slam"] = Action("leaping_slam", "Leaping Slam", SID["LEAP"], TIMING["leaping_slam"],
                               cooldown=cd.cd(SID["LEAP"], lv("LEAP")), on_cast=leap_cast)

    # Mocking Blade (Knockdown; since Season 2 it grants Furor and restores MP instead of costing it)
    mo_f, mo_c = dmg("MOCK")
    kd_dur = 3.0 + (1.0 if has("MOCK", 4) else 0.0)
    mo_furor, mo_mp = furor_of("MOCK"), _restores_mp(cd, SID["MOCK"])

    def mock_cast(sim, a):
        n = 3 if has("MOCK", 3) else 1
        tags = ("multi", "noparry") if has("MOCK", 5) else ()
        sim.hit("Mocking Blade", mo_f, mo_c, n=n, spread=0.3 * (n - 1), tags=tags)
        gain_furor(sim, mo_furor)
        sim.gain_mp(mo_mp)
        if ASSUME["boss_breakable"]:
            sim.debuff("knockdown", kd_dur)
    A["mocking_blade"] = Action("mocking_blade", "Mocking Blade", SID["MOCK"], TIMING["mocking_blade"],
                                cooldown=cd.cd(SID["MOCK"], lv("MOCK")), mp=cd.mp(SID["MOCK"], lv("MOCK")),
                                on_cast=mock_cast, requires=("!furor_held",) if mo_furor else ())

    # Overhead Slam (the core single-target spam; its Upward Strike chain is the top damage source). Season 2
    # removed its cooldown and halved its damage, and on a boss, which Knockdown doesn't land on, it is usable
    # only while Furor lasts. With no cooldown it still doesn't repeat faster than ~1 s in the recorded casts,
    # with Upward Strike (1.08x an Overhead Slam press, following ~90% of them) the biggest hit in the rotation.
    # The level-12 "+30% skill Critical Hit" and the level-16 extra damage on two Furor stacks are Season 2's;
    # both count on Upward Strike as well, as the patch notes list the two skills together.
    ov_f, ov_c = dmg("OVER")
    ov_cd = cd.cd(SID["OVER"], lv("OVER")) or ASSUME["overhead_spam_cd"]
    gated = () if ASSUME["boss_breakable"] else ("knockdown",)
    ov_gate = ("furor",) if furor_of("RUIN") else gated

    def over_cast(sim, a):
        mods = _skill_crit(sim, ASSUME["skill_crit"]) if has("OVER", 4) else None
        mult = 1.0 + ASSUME["extra_damage_frac"] if has("OVER", 5) and furor(sim) >= 2 else 1.0
        sim.hit("Overhead Slam", ov_f, ov_c, mult=mult, mods=mods)
        sim.gain_mp(ASSUME["overhead_mp"])
        if has("OVER", 3) and sim.proc("upward_strike", ASSUME["upward_chance"], 0.0, sim.t):
            k = ASSUME["upward_frac"]
            sim.hit("Upward Strike", ov_f * k, ov_c * k, delay=TIMING["chain_followup"], mult=mult, mods=mods)
            sim.gain_mp(ASSUME["overhead_mp"])
    # Upward Strike is its own press; the kit folds it into Overhead Slam, so its time is too.
    ov_t = TIMING["overhead_slam"] + (ASSUME["upward_chance"] * TIMING["upward_strike"] if has("OVER", 3) else 0.0)
    A["overhead_slam"] = Action("overhead_slam", "Overhead Slam", SID["OVER"], ov_t,
                                cooldown=ov_cd, requires=ov_gate, on_cast=over_cast)

    # Ankle Slice (4 targets, Root; Ankle Smash chain)
    an_f, an_c = dmg("ANKLE")

    def ankle_cast(sim, a):
        tags = ("multi", "noparry") if has("ANKLE", 4) else ()
        sim.hit("Ankle Slice", an_f, an_c, tags=tags)
        if has("ANKLE", 2):
            k = ASSUME["chain_frac"]
            sim.hit("Ankle Smash", an_f * k, an_c * k, delay=TIMING["chain_followup"])
    A["ankle_slice"] = Action("ankle_slice", "Ankle Slice", SID["ANKLE"], TIMING["ankle_slice"],
                              cooldown=cd.cd(SID["ANKLE"], lv("ANKLE")), on_cast=ankle_cast)

    # Rush Strike (gap closer; Knockdown on NPC; grants Furor since Season 2)
    ru_f, ru_c = dmg("RUSH")
    rush_cd = cd.cd(SID["RUSH"], lv("RUSH")) - (10 if has("RUSH", 4) else 0)
    ru_furor = furor_of("RUSH")

    def rush_cast(sim, a):
        sim.hit("Rush Strike", ru_f, ru_c)
        gain_furor(sim, ru_furor)
        if ASSUME["boss_breakable"]:
            sim.debuff("knockdown", 3.0)
    A["rush_strike"] = Action("rush_strike", "Rush Strike", SID["RUSH"], TIMING["rush_strike"],
                              cooldown=rush_cd, on_cast=rush_cast, requires=("!furor_held",) if ru_furor else ())

    # Aerial Snare (needs Knockdown; Airborne; Forced Fall chain; restores MP since Season 2, cost it before)
    ae_f, ae_c = dmg("AERIAL")
    ae_cd = cd.cd(SID["AERIAL"], lv("AERIAL")) * (0.5 if has("AERIAL", 5) else 1.0)
    ae_mp = _restores_mp(cd, SID["AERIAL"])

    def aerial_cast(sim, a):
        tags = ("multi",) if has("AERIAL", 1) else ()
        sim.hit("Aerial Snare", ae_f, ae_c, tags=tags)
        sim.gain_mp(ae_mp)
        if has("AERIAL", 4):
            k = ASSUME["chain_frac"]
            sim.hit("Forced Fall", ae_f * k, ae_c * k, delay=TIMING["chain_followup"])
    A["aerial_snare"] = Action("aerial_snare", "Aerial Snare", SID["AERIAL"], TIMING["aerial_snare"],
                               cooldown=ae_cd, mp=cd.mp(SID["AERIAL"], lv("AERIAL")),
                               requires=gated, on_cast=aerial_cast)

    # Smashing Blow: Rending Blow's follow-up, pressed within a few seconds of it (recorded after
    # 85-94% of Rending Blows, never more than 2.9 s later, and almost never without one). It has no
    # client coefficient, so it is measured against Rending Blow's tooltip (see ASSUME "smashing_frac"); ~14% of
    # real damage before Season 2. It costs what Rending Blow costs (the recorded MP readings, 0.2.319).
    sb_f, sb_c = re_f * ASSUME["smashing_frac"], re_c * ASSUME["smashing_frac"]

    def smash_cast(sim, a):
        sim.buff("rending_chain", 0.0)                # spent
        sim.hit("Smashing Blow", sb_f, sb_c)
    A["basic_combo"] = Action("basic_combo", "Smashing Blow", 11420000, TIMING["basic_combo"], mp=rend_mp,
                              requires=("rending_chain",), on_cast=smash_cast, chain_of="rending_blow")

    # Ruinous Blow (biggest hit; grants Furor since Season 2, Prepare for Battle before). Its level-8 "+1
    # consecutive use" (Season 2; "+30% Skill Critical Hit" before) gives two presses a cooldown: the patch notes'
    # charge times (40 s / 20 s) don't say how the two share it, so both come in the one cooldown here.
    rb_f, rb_c = dmg("RUIN")
    rb_speed = 0.20 if has("RUIN", 1) else 0.0
    rb_furor = furor_of("RUIN")

    def ruin_cast(sim, a):
        tags = ("multi", "noparry") if has("RUIN", 5) else ()
        extra = 1.0 + ASSUME["extra_damage_frac"] if has("RUIN", 4) else 1.0
        # n splits one hit's damage, so mult restores each strike to the full coef (one strike since 0.2.319).
        hits = ASSUME["ruinous_hits"]
        sim.hit("Ruinous Blow", rb_f, rb_c, n=hits, spread=0.3, mult=extra * hits, tags=tags)
        gain_furor(sim, rb_furor)
    A["ruinous_blow"] = Action("ruinous_blow", "Ruinous Blow", SID["RUIN"], TIMING["ruinous_blow"],
                               cooldown=cd.cd(SID["RUIN"], lv("RUIN")), mp=cd.mp(SID["RUIN"], lv("RUIN")),
                               skill_speed=rb_speed, on_cast=ruin_cast, uses=2 if has("RUIN", 3) else 1)

    # ------------------------------------------------------------- stigmas
    _build_stigmas(A, build, cd, stig, st, notes, gain_furor)
    # Sword Aura Rampage: only on a staggered boss, one train of presses a stagger
    add_stagger_skill(A, build, cd, L, SID["SAR"], "sword_aura_rampage", hits=ASSUME["sword_aura_rampage_hits"],
                      hit=ASSUME["sword_aura_rampage_hit"], cast=TIMING["sword_aura_rampage"])

    policy = _policy(A, filler)
    fallback_scales.update(fallback_to_generic(A, policy, build, cd, notes, timing=TIMING))
    # Upward Strike is folded into Overhead Slam, so the steps woven after it are too.
    weave = dict(WEAVE, after=dict(WEAVE["after"]))
    if has("OVER", 3):
        weave["after"]["overhead_slam"] += ASSUME["upward_chance"] * 0.01
    add_weave(A, weave, kb_f, kb_c, mp=keen_mp, skip=("keen_strike",))
    return Kit(actions=A, hooks=[hook], cond_mods=[], static=static, policy=policy,
               filler=filler, notes=notes, levels=L)


_FUROR_GRANT = re.compile(r"[Ff]uror for \{(\d+)\}")
_FUROR_STATS = re.compile(r"Furor: Increases PvE Damage Boost by \{(\d+)\}%, PvP Damage Boost by \{(\d+)\}%, "
                          r"and Front Attack Damage Boost by \{(\d+)\}%\. Up to (\d+) stacks")


def _furor(cd: ClassData, sid: int, level: int):
    """(seconds, stats a stack, most stacks) of the Furor a skill grants, read from its tooltip (Season 2); None
    when the skill grants none."""
    tip = cd.skills[sid].get("tip") or ""
    grant, stats = _FUROR_GRANT.search(tip), _FUROR_STATS.search(tip)
    v = cd.vals(sid, max(1, level)) or []
    if not grant or not stats:
        return None
    try:
        return (ms(v[int(grant.group(1))]),
                {"amp": float(v[int(stats.group(1))]) / 100.0, "front_amp": float(v[int(stats.group(3))]) / 100.0},
                int(stats.group(4)))
    except (IndexError, KeyError, TypeError, ValueError):
        return None


def _restores_mp(cd: ClassData, sid: int) -> float:
    """The MP a skill's tooltip says it restores ("Restores 100 MP."; Mocking Blade and Aerial Snare since Season 2)."""
    m = re.search(r"Restores (\d+) MP", cd.skills[sid].get("tip") or "")
    return float(m.group(1)) if m else 0.0


def _skill_crit(sim, share: float) -> dict:
    """An option's "+N% skill Critical Hit": N % more of the Critical Hit stat on the skill's hits."""
    return {"crit": share * (sim.base.crit_stat + sim.stat_mods(sim.t).get("crit", 0.0))}


def _rage_burst(cd: ClassData, level: int) -> dict:
    """Rage Burst's buff and Wounded, read by the tooltip's placeholders: its PvE Damage Boost (share) for its time,
    and Wounded's time (Season 2 moved the values; 10 % for 10 s before and after)."""
    tip = cd.skills[SID["RAGE"]].get("tip") or ""
    v = cd.vals(SID["RAGE"], max(1, level)) or []
    out = {"amp": 0.10, "seconds": 10.0, "wounded": 10.0}
    m = re.search(r"PvE Damage Boost by \{(\d+)\}% and PvP Damage Boost by \{\d+\}% for \{(\d+)\}", tip)
    w = re.search(r"Wounded for \{(\d+)\}", tip)
    try:
        if m:
            out["amp"], out["seconds"] = float(v[int(m.group(1))]) / 100.0, ms(v[int(m.group(2))])
        if w:
            out["wounded"] = ms(v[int(w.group(1))])
    except (IndexError, KeyError, TypeError, ValueError):
        pass
    return out


#: Equipped buff stigmas modeled by hand: the stat each gives, the tooltip's words for it, and the value and time taken
#: when the tooltip doesn't hold them. Both last their tooltip's time, 10 s at stigma level 1 to 20 s at 20 (0.2.533;
#: a fixed 20 s before, as the Ranger's Vaizel's Authority and Bow of Blessing did until 0.2.525).
_STIGMA_BUFF = {
    "ZIKEL": ("attack_pct", "Attack", 0.20, 20.0),            # Zikel's Blessing: Attack
    "LUNGE": ("combat_speed", "Combat Speed", 0.20, 20.0),    # Lunge Stance: Combat Speed
}


def _stigma_buff(cd: ClassData, sid: int, level: int, words: str, value: float, seconds: float) -> tuple:
    """A buff stigma's share and time at its level, read by its tooltip's placeholders ("Increases the caster's Attack
    by {0}% ... for {2}"); ``value`` and ``seconds`` where it doesn't name them."""
    tip = re.sub(r"<[^>]+>", "", cd.skills[sid].get("tip") or "")
    v = cd.vals(sid, max(1, level)) or []
    m = re.search(re.escape(words) + r" by \{(\d+)\}%", tip)
    if m and int(m.group(1)) < len(v) and isinstance(v[int(m.group(1))], (int, float)):
        value = float(v[int(m.group(1))]) / 100.0
    m = re.search(r" for \{(\d+)\}", tip)
    if m and int(m.group(1)) < len(v) and isinstance(v[int(m.group(1))], dict):
        seconds = ms(v[int(m.group(1))])
    return value, seconds


def _build_stigmas(A, build, cd, stig, st, notes, gain_furor=None):
    def sdmg(key):
        v = cd.vals(SID[key], build.stigmas[SID[key]])
        f, c = v[0]
        return float(f), float(c) / 100.0

    # pure buff stigmas
    for key, (stat, words, value, seconds) in _STIGMA_BUFF.items():
        if not stig(key):
            continue
        akey = key.lower()
        share, dur = _stigma_buff(cd, SID[key], build.stigmas[SID[key]], words, value, seconds)
        extra = {stat: share}
        if key == "ZIKEL" and st("ZIKEL", 10):
            extra["amp"] = extra.get("amp", 0.0) + 0.10     # +10% PvE Damage Boost
        # Zikel's Blessing Lv 15: +50% Multi-Hit chance, and while it lasts every Multi-Hit lands all four extra hits
        # (0.2.382, the recorded Gladiators' Multi-Hits in it), for the buff's own duration
        multi = None
        if key == "ZIKEL" and st("ZIKEL", 15):
            v = cd.vals(SID[key], build.stigmas[SID[key]]) or []
            multi = (ms(v[-1]) if v and isinstance(v[-1], dict) else dur, {"multihit": 0.5, MULTIHIT_FULL: 1.0})

        def on_cast(sim, a, s=extra, d=dur, multi=multi):
            sim.buff(a.key, d, s)
            if multi:
                sim.buff(f"{a.key}_multihit", multi[0], dict(multi[1]))
        A[akey] = Action(akey, cd.skills[SID[key]]["name"], SID[key], TIMING["stigma"],
                         cooldown=cd.cd(SID[key], build.stigmas[SID[key]]),
                         mp=cd.mp(SID[key], build.stigmas[SID[key]]),
                         on_cast=on_cast)

    # damage stigmas (with the notable rider each one carries)
    for key in ("RAGE", "LIFESTEAL", "WRATHWAVE", "FORCEDREST", "ASSAULT", "FRACRUSH", "BLADETOSS"):
        if not stig(key):
            continue
        akey = key.lower()
        f, c = sdmg(key)
        rage = furor = None
        if key == "RAGE":                               # its hit lands a quarter of the tooltip (0.2.319)
            f, c = f * ASSUME["rage_frac"], c * ASSUME["rage_frac"]
            rage, furor = _rage_burst(cd, build.stigmas[SID[key]]), _furor(cd, SID[key], build.stigmas[SID[key]])

        def nuke(sim, a, key=key, f=f, c=c, rage=rage, furor=furor):
            sim.hit(a.name, f, c)
            if key == "RAGE":
                # Season 2: its level-20 option cuts the target's PvE Damage Tolerance by 10 % for Wounded's time
                # (it added 10 % PvE Damage Boost to the caster's buff before), and it grants Furor
                sim.buff("rage_burst", rage["seconds"], {"amp": rage["amp"]})
                if st("RAGE", 20):
                    sim.debuff("wounded", rage["wounded"], {"tol_red": 0.10})
                if gain_furor is not None:
                    gain_furor(sim, furor)
            elif key == "ASSAULT" and st("ASSAULT", 5):
                sim.buff("assault_strike", 5.0, {"attack_pct": 0.20})
        # Assault Strike: cooldown reduction no longer applies and its skill speed is 50 % higher (Season 2)
        assault = key == "ASSAULT"
        A[akey] = Action(akey, cd.skills[SID[key]]["name"], SID[key], TIMING["stigma"],
                         cooldown=cd.cd(SID[key], build.stigmas[SID[key]]),
                         mp=cd.mp(SID[key], build.stigmas[SID[key]]), on_cast=nuke,
                         affected_by_cdr=not assault, skill_speed=0.5 if assault else 0.0)


def _policy(actions: dict, filler: str) -> list:
    # Sword Aura Rampage first: it is there only in a stagger window, once (0.2.379).
    # Buffs, then the Ruinous Blow nuke and Rage Burst, then Rush Strike and Mocking Blade: since Season 2 these
    # four grant the Furor that Overhead Slam needs, and the two gap-closers restore or cost no MP and hit hard, so
    # they come back on cooldown. Then the damage stigmas, on their cooldowns: below the core they never came up
    # (before 0.2.542), Rending Blow and Smashing Blow being always ready one or the other, and the recorded
    # Gladiators who carry Lifestealing Blade press it on its cooldown. Then the Overhead Slam + Upward Strike core
    # and Rending Blow with the Smashing Blow that follows it (the highest-frequency damage skills in a real parse;
    # Smashing Blow first, as it is only there in Rending Blow's chain window and costs the same MP). The basic
    # chain comes next: it is the Gladiator's MP engine (every step restores MP), so it must out-prioritise the
    # low-damage crowd-control skills left — otherwise, when Rending Blow has drained MP, the engine would cast a
    # non-restoring CC skill instead and the rotation would starve. A real dummy parse skipped those skills
    # before Season 2, so they stay below the always-available filler.
    damage = ["sword_aura_rampage", "zikel", "lunge", "ruinous_blow", "rage", "rush_strike", "mocking_blade",
              "lifesteal", "assault", "forcedrest", "wrathwave", "fracrush", "bladetoss",
              "overhead_slam", "basic_combo", "rending_blow"]
    cc = ["aerial_snare", "leaping_slam", "ankle_slice", "crushing_wave"]
    pol = [k for k in damage if k in actions]
    if filler in actions:
        pol.append(filler)                       # the MP-restoring basic chain, above the CC skills
    pol += [k for k in cc if k in actions and k != filler]
    return pol
