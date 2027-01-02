# Methodology, sources and assumptions

This guide explains how build recommendations are calculated and how recorded combat evidence is interpreted. Start with the model's data and budgets, then follow the calculation and optimization steps. The final sections cover telemetry and its limits.

For controls and setup, see the [app guide](app.md) and [user guide](user-guide.md). Version-by-version changes are in [Releases](https://github.com/sam-t-anderson/Aion-2-tools/releases).

## Contents

- [Data sources and model scope](#data-sources-and-model-scope)
- [Character budgets and legal allocations](#character-budgets-and-legal-allocations)
- [Damage calculation](#damage-calculation)
- [Simulation and scenarios](#simulation-and-scenarios)
- [Optimization and macro planning](#optimization-and-macro-planning)
- [Experimental PvP model](#experimental-pvp-model)
- [Canonical preset comparison policy](#canonical-preset-comparison-policy)
- [Manual Genus Insight](#manual-genus-insight)
- [Damage optimization with an HP reserve](#damage-optimization-with-an-hp-reserve)
- [Assumptions and limitations](#assumptions-and-limitations)
- [Validation and sensitivity](#validation-and-sensitivity)
- [Combat-log evidence](#combat-log-evidence)
- [Estimated buff contribution (0.2.307)](#estimated-buff-contribution-02307)
- [Effective healing and overheal (0.2.307)](#effective-healing-and-overheal-02307)
- [Installation, identity and live rate evidence](#installation-identity-and-live-rate-evidence)
- [Encounter catalog and boss roles](#encounter-catalog-and-boss-roles)
- [Capture-driver counters](#capture-driver-counters)
- [Archive boundaries and retention](#archive-boundaries-and-retention)
- [The Brawler (0.2.390)](#the-brawler-02390)

## Data sources and model scope

The bundled model targets the global level-45 dataset. It is a versioned data snapshot, not a guarantee that every coefficient matches the latest regional live build. Korean data fills specified gaps; region and source differences remain relevant.

* **Primary data source = the global client**, as published by
  [metabot.gg](https://metabot.gg/en/aion-2), which reads the global client's
  skill, Daevanion, item, title and stat tables.  The global client differs from
  the current Korean live service (e.g. Sorcerer *Blaze* is `198 + 193.2% Attack`
  at Lv 1 globally; Flame Arrow's 4th specialization is "+5% Fire Damage Boost
  on Pyroclasm" globally but "Fire Mark" in KR; Daevanion stat nodes are
  `Crit +5 / Attack +3 / corners +1.5%` globally vs `+10 / +5 / +2.5–5%` in KR).
* **Korean data is used only where the global client is silent**:
  per-skill hit counts (gamers4.life skill records), the damage-formula
  research (Taiwanese Bahamut / Inven tests run in KR Season 1), and the
  top-player training-dummy logs on [A2DIL](https://a2dil.com) for validation.

## Character budgets and legal allocations

Budgets constrain a particular optimization, not the maximum progression available in the game. Official profiles can omit unspent points, so imported allocated points are a lower bound. Enter the actual in-game total before optimizing. Community observations distinguish profile spend from user-entered totals and do not establish a game maximum.

| Resource | Value | Source |
|---|---|---|
| Skill points | 203 is the example level-based budget; additional progression grants points. Configurable (`--skill-points`); use the character's in-game spent + unspent total | metabot (client Exp table), official profiles |
| Skill level price | Lv 2–4: 1, Lv 5–7: 2, Lv 8–10: 4 (21 per skill to Lv 10) | metabot (skill acquire table) |
| Skill level cap from points | 10; Daevanion +4 max per skill (4 nodes per skill) | metabot / Inven |
| Arcana skill rolls | (grade base + enhancement level) random skill levels per arcana — Rare 2, Legend 3, Unique 4 base, +1 per enhancement (Unique +5 = 9); repeats stack up to +4 per skill. Chalice (any skill), Parchment and Compass (two halves of the active skills) roll actives; Bell and Mirror roll passives; Season 2's sixth slot, Scales, any skill, and its cards carry two deity stats at +10 each where the others carry one at +20 ([below](#character-budgets-and-legal-allocations)) | official item data (`/api/gameconst/item`, character equipment) + metabot pools (`data/global/arcana_skill_pools.json`) |
| Accessory skill rolls | Unique accessories (e.g. Aulamus/Gartua) roll up to 4 passive skills at +1 from a 10-skill pool | official item data, metabot pools |
| Specialization slots | 1 at skill Lv 8, 2 at Lv 12, 3 at Lv 20; options unlock at 8/12/16 | client data |
| Highest active skill level at 45 | 10 SP + 4 Daevanion nodes + arcana rolls. A Unique +5 Parchment spreads 9 levels over six core actives, so the Lv 16 options (Pyroclasm reset, Wish −10 s, Blaze → Wish, Hellfire −15 s) are reachable with good rolls; a level-45 profile with only Rare arcana already shows Lv 15 actives | official profiles, derived |
| Stigma points | 30 is the example budget including the third Ascension reward; additional progression can increase it. Configurable (`--stigma-points`) | metabot, official profiles |
| Stigma level price | Lv 1–5: 1, 6–10: 2, 11–15: 4, 16–20: 8 (75 to Lv 20) | metabot |
| Stigma slots | 5 (Lv 22/27/32/37, and 45: the fifth since the 25 November 2026 patch, whose notes do not give its level) | client data; [the patch notes](#the-25-november-2026-patch-02510) |
| Daevanion Crystal points | **360** is the example PvE budget, including level, dungeon, quest and other progression sources; it is configurable and is not a verified maximum | metabot board guide; the global top-player "most common" board spends 351 |
| Daevanion boards | Nezekan (134), Zikel (134), Vaizel (134), Triniel (168) share the crystal pool; Ariel (232, PvE) and Azphel (232, PvP) open at level 45 and each use their own currency, Daevanion Crystal: Ariel and Daevanion Crystal: Azphel | client data |
| Daevanion boards since Season 2 | Marchutan (232) after Azphel, at level 45, on a crystal of its own; no budget is reported for it, so the search re-places the points a build holds there ([below](#character-budgets-and-legal-allocations)) | client data |
| Daevanion Crystal: Ariel | The character's own total (its profile's spend, or the total entered); class optimizations take the highest total the server reports, else none. Its own budget (`--ariel-points`) | official profiles, server progression |

**The Ariel board (0.2.381).** The global client's 4 November 2026 data adds a sixth board to every class, board x5 between
Triniel and Azphel: Ariel, the PvE counterpart of Azphel's PvP board. It opens at level 45 and is paid with Daevanion
Crystal: Ariel; its 152 nodes cost 232 points (104 at 1, 24 at 2, 16 at 3, 8 at 4) and raise no skill. Filled, it gives
PvE Damage Boost +6 %, Boss Damage Boost +4 %, PvE Attack +72, Boss Attack +72 and Critical Hit +40, with Critical Hit
Resist +40, HP +400, MP +200, and PvE and Boss Defense +720, PvE and Boss Damage Tolerance +6 % and +4 %, PvE Accuracy
and Evasion +120. The model counts the damage stats (Boss Damage Boost in the Damage Boost bucket with PvE Damage Boost,
Boss Attack with PvE Attack); the defenses, tolerances, accuracy and evasion change nothing it simulates (no boss
damage taken, no hit chance) and are shown only. The whole board raises a typical Sorcerer's boss DPS by over 5 %.

Its points are a budget of their own (`Build.ariel_cost`; `daevanion_cost` counts the four crystal boards only). The
optimizer places them on the Ariel board alone, after the crystal boards and skill points are solved, valuing each
node by the build's stat weights (`Optimizer(ariel_budget=...)`, 30 s of HiGHS, past which it gains about 2 % of the
board's worth). Without an Ariel budget a build's Ariel nodes stay as they are, and nodes on boards the search does
not allocate (Azphel's) are now kept: the search used to return the crystal boards' nodes only, dropping an imported
character's others. An imported character's Ariel budget is the crystal its profile shows spent, or the total typed on
My Character; a class optimization in the planner takes the field's value, else the highest total the server reports
for the class (servers before aion2logs 0.2.166 report none, and then none is spent). Community comparisons keep their
skill, stigma and Daevanion budgets and the four crystal boards: a submitted build leaves its Ariel and Azphel nodes,
and clients before 0.2.381 would refuse a scope with a fourth budget.

**The Marchutan board and the Azphel board's PvP damage (0.2.549).** Season 2 (16 December 2026) adds a seventh board to
every class, after Azphel: Marchutan, at level 45 and on a crystal of its own, 152 nodes for 232 points like Ariel's and
Azphel's. Its stats serve PvE and PvP alike. Filled, it gives Attack +66, Critical Hit +105, Accuracy +105 and Weapon
Damage Boost +6 % (four +1.5 % nodes), with Block +105, Critical Hit Resist +105, Defense +660, HP +1,600 and Weapon
Damage Tolerance +6 %, and four kinds of node the model has nothing for (Iron Wall, Restoration and the two that ignore
them, and a share of maximum HP). An imported character's Marchutan nodes were already counted, but only their Attack
and Critical Hit: the node map (`model.character.DAEV_MAP`) had no Accuracy, Weapon Damage Boost or Block. It has them
now, and the whole board raises a typical Sorcerer's boss DPS by about 10 %. The Azphel board's PvP Attack (+72), PvP
Damage Boost (+6 %) and PvP Evasion (+72) weren't mapped either, though its PvP Accuracy has been since 0.2.387; they
count now, against players only (+11 % PvP DPS for the whole board); its PvP Critical Hit (+120) has no field in the
model yet. No source reports how much Marchutan crystal players have, so the board has no budget of its own: the
search re-places the points a build already holds there (an imported character's), on the build's stat weights, as it
does an Ariel budget (`Optimizer._other_boards`), and a build without Marchutan nodes gets none. The bundled builds
hold no Marchutan or Azphel nodes, so their numbers don't change.

**Season 2's arcana: Scales and three new sets (0.2.550).** Season 2 (16 December 2026) adds a sixth arcana slot,
Scales, and three sets beside Vigor and Magic: Punishment, Protection and Indomitability, each with a card for every
slot. A Unique card of the first five slots carries one deity stat at +20, as before; the sets share them (a Chalice is
Time [Siel] in Vigor, Protection and Indomitability and Space [Israphel] in Magic and Punishment). A Scales card carries
two at +10 each: Destruction and Destiny (Punishment), Justice and Life (Protection), Life and Destruction
(Indomitability). Scales rolls any of the class's skills, as Chalice does. The app now has the slot everywhere it
listed five: an imported sixth card, which the official page names "Arcana6", goes to it; its skill pool and its
deity stats count in the arcana advice (`opt.gear.ARCANA`, `plan.arcana`); the paper doll, the advice's arcana
cards and the build workspace show it. The sets' 2- and 4-piece bonuses weren't modelled in 0.2.550 (below).

**Arcana set bonuses (0.2.552).** Two and four cards of one set (named by the word after "of": "Chalice of Vigor")
give its bonuses. The damage ones now count (`model.arcana_sets`): Primal Vigor's +60 PvE Attack at 2 pieces and +150
at 4, and Punishing Overture's +100 PvE Attack and +5 % Boss Damage Boost at 4, each "when HP is 70 % or more", which
the model takes as all of a boss fight (it takes no damage). Magic Armor's, Protected Soul's and Indomitable
Dedication's bonuses (MP restores, defences, Restoration, a shield, PvP Damage Tolerance, Critical Hit Resist) and
Punishing Overture's 2-piece PvE Damage Tolerance change nothing the model simulates. No guide says whether a 4-piece
bonus adds to the 2-piece one (21 December 2026: NC's Purple Lounge guide and three community ones list the two tiers,
one guide gives +210 and then says it isn't a sum), so the model takes the 4-piece one in place of the 2-piece one
(`TIERS_ADD`, False), at most 60 PvE Attack short of the other reading; an in-game check settles it (the roadmap). An
imported character's loadout carries them as a component of their own; the gear planner rebuilds it whenever it swaps
a card, and the arcana advice adds to each variant what it does to the sets (`plan.arcana.set_value`: a card that
breaks a 4-piece set loses its bonus, one that completes it gains it).

**A character below level 45 (0.2.322).** The optimizer holds a character to what its level
gives: the stigma slots its level opens (22/27/32/37), filled only as far as the stigma points go
since a stigma costs a point at level 1; each skill trained with points no higher than its `need`
levels allow (Vicious Strike 10 needs character level 25); the boards its level opens (Nezekan 12,
Zikel 20, Vaizel 30, Triniel 40); and that level's base stats. A skill not learned yet (`unlock`,
up to level 25) is left out of the kit. The optimizer used to give every character four slots,
level-45 base stats and every board, and a level-24 Templar with no stigma points stopped with "No
feasible stigma allocation". Characters below level 45 share no point totals or builds with the
community: the server compares each class at the highest totals reported, and a level-24
character's totals were the only Templar report.

Daevanion connectivity rule (same as the in-game window and both public
planners): a node can be taken only if it touches the board centre or another
taken node orthogonally.

## Damage calculation

Expected damage of one hit (implemented in `aion2calc/model/damage.py`):

```
Attack     = (all "Attack"/"Attack Bonus" + weapon roll) × (1 + Attack increase%)
base       = Attack × skill coefficient + skill flat + PvE/Boss Attack + Penetration/10
boost      = 1 + (Damage Boost + PvE Damage Boost + Boss Damage Boost + buffs) − target Damage Tolerance
element    = 1 + Fire/Water Attack%                      (separate multiplier)
vulnerable = 1 + "damage taken from the caster" debuffs   (separate multiplier)
weapon     = 1 + 0.66 × Weapon Damage Boost
crit       = 1 + P(crit) × (0.5 + Critical Damage Boost)   (+ Critical Attack on crit)
double     = Double (Smite) = ×2 ; Perfect = max weapon roll ; Double and Perfect never stack
multi-hit  = 1 + P(multi-hit) × 0.11 ; a certain Multi-Hit ("Multi-Hit on hit", "lands as Multi-Hit") = ×1.20
             (every Multi-Hit during Zikel's Blessing Lv 15 and Bow of Blessing Lv 5: × (1 + P × 0.20))
position   : a direct hit lands from the front, from behind or from the side, in the target's shares;
             Front/Back Attack (flat), Front/Back Attack Damage Boost (its own multiplier) and
             Front/Back Attack Critical Hit (added Critical Hit) count only on hits from their side
DoT ticks  : no defense, no position, no crit/double/perfect/multi-hit
```

Sources: Taiwanese Bahamut research translated on Inven
([902](https://www.inven.co.kr/board/aion2/6444/902),
[909](https://www.inven.co.kr/board/aion2/6444/909),
[1431](https://www.inven.co.kr/board/aion2/6444/1431)), the Inven Double-chance
article ([news 312835](https://www.inven.co.kr/webzine/news/?news=312835&site=aion2)),
and the community DPS calculator
[aion2ssow](https://bongbong99999-debug.github.io/aion2ssow/) (weapon-boost 66 %
efficiency, crit curve capped at 80 %; its multi-hit 12.5 % gave way to the recorded values in 0.2.382).

* **Skill value = coefficient × Attack + flat** — the coefficient is constant
  across skill levels; only the flat part grows (TW tests, confirmed by the
  global tables).
* **Tooltip totals**: for multi-hit skills the tooltip number is the total of
  all hits (`SkillUIMinDmgsum`); the simulator splits it evenly.  This is the
  only reading that reproduces the KR log ratios between Firestorm fireballs,
  Hellfire and Blaze.
* **Crit chance** `= 1.0461 / (1 + e^(−0.006 (Crit − 1024.5)))`, capped at 80 % in
  the model (fit to dummy tests: 1048 → 56 %, 1220 → 80 %, 1326 → 90 %;
  [Inven](https://www.inven.co.kr/board/aion2/6444/909)).  The cap never binds at
  launch.  At global-launch crit values (~400–700) the fit is an extrapolation and
  gives 3–15 % — the largest single uncertainty for crit-related advice (see [Assumptions and limitations](#assumptions-and-limitations)).
  Recorded boss fights crit more than the curve gives at the players' profile
  Critical Hit: about 200 more Critical Hit than the profile shows, or a flatter
  curve, would explain them, and the profile leaves out Genus Insight and
  Pantheon ([checked 17 October](open-investigations.md#hit-positions-crit-and-the-remaining-genus-lines-17-october)).
  The curve is kept; learning from your own fights shifts it per class.
* **Front / Back Attack Critical Hit** add Critical Hit on hits from their side
  and are assumed to scale with Critical Hit increase, Precision and Death like
  Critical Hit itself.
* **Multi-Hit**: a Multi-Hit lands one to four extra hits inside the hit's own record, each about 5 %
  of the hit: one from the Multi-Hit chance lands 2.14 on average, 11 %; a certain one (the
  *Multi-Hit on hit* and *lands as Multi-Hit* options) always four, 20 %, with no chance on top
  ([measured from the recordings](#multi-hit-from-the-recordings-02382)). Damage over time never multi-hits.
* **Primary and deity stats**: +0.1 % per point to each of their effects in the
  global client (metabot "Stats explained"; KR later raised deity stats to
  0.2 %).  Might/Destruction → Attack %, Precision/Death → Crit %, Wisdom →
  Double + MP cost, Justice → Perfect, Time → Combat Speed, Illusion → Cooldown.
* **Parry (Block)**: a hit from the front or the side is parried (−50 %) with
  the chance the target's Block exceeds the attacker's Accuracy by, 0.1 % a
  point and at most half the hits ([Block against Accuracy](#block-against-accuracy-02387));
  a boss parries each class at its recorded rate, less 0.1 % a point of
  Accuracy above its typical build's ([Parries against Accuracy](#parries-against-accuracy-02386)).
  Hits from behind are never parried (none of 6,573 recorded boss hits from
  behind was), nor are guaranteed crits and "ignores Block and Evasion" skills
  (since the 25 November 2026 patch the Chanter's Incandescent Blow, Bursting
  Blow and Spinning Strike no longer ignore them; [0.2.510](#the-25-november-2026-patch-02510)).

## Simulation and scenarios

`aion2calc/sim/engine.py` is a deterministic, expected-value, event-driven
simulator.  Skills are `Action`s with an on-cast callback; the kit decides what
they do (hits, DoTs, buffs, debuffs, cooldown resets/reductions, MP).  Procs
with a chance and an internal cooldown use an accumulator so their long-run
rate is exact without randomness.  Action time = base time / (1 + Combat Speed
+ skill speed) + latency (30 ms).  Optional tick quantization (262.5 ms server
tick, visible in A2DIL logs) is available but off by default because base
animation times are not known precisely enough for breakpoints to be
meaningful.

Fight scenarios (`aion2calc/scenarios.py`):

* **boss** (default objective): 180 s, 30 % Damage Tolerance (TW measured
  ~30 % on a Season-1 conquest boss), HP falling linearly (matters for
  HP-threshold passives), three 8 s stagger windows.  Each class's direct hits
  land from the front, from behind and from the side in its recorded shares
  (`BOSS_POSITIONS` in `sim/engine.py`; from the front / from behind: Assassin
  12 / 70 %, Chanter 22 / 55 %, Cleric 27 / 24 %, Gladiator 31 / 51 %, Ranger
  34 / 35 %, Sorcerer 43 / 30 %, Spiritmaster 29 / 34 %, Templar 48 / 31 %;
  54 characters' boss hits in the archived logs and captures,
  [findings](open-investigations.md#hit-positions-crit-and-the-remaining-genus-lines-17-october)).
* **dummy**: 180 s, 10 % Damage Tolerance (TW measurement), 100 % HP, every hit
  from the front.

## Kit knob calibration against real logs

Every damage *number* a hand-written kit uses is read from the global client's
skill tables.  The only free parameters are the handful of values the client
never exposes — animation/recovery lengths (`TIMING`) and chain fractions,
proc/break uptimes and pet windows (`ASSUME`) — collected in each kit so they
can be audited and calibrated.  `aion2calc/calibrate.py` (CLI: `python -m
aion2calc calibrate [cls] [--capture LOG] [--tune]`) measures how well a kit's
simulated per-skill damage-share distribution matches real logs, and can fit
those knobs to them.

Ground truth is the public KR A2DIL aggregate training-dummy share distribution
(`data/kr/a2dil/<cls>.json`), and/or the player's own A2Parser capture (any
saved `.a2log.json`, or an A2DIL / AbyssLogs reference).  The KR logs run at a
higher level with specializations and skills the global build does not have, so
a share of their damage can never be matched; `calibrate` reports that
unreachable mass, the reachable ceiling (`1 − unreachable`) and a `fidelity`
ratio (`overlap / ceiling`) so the score is read against what is achievable, not
against 100 %.  Fidelity is a diagnostic for the class kit, not a target.

Tuning is a bounded coordinate descent: only float knobs move, each within a
multiple of its authored value (probabilities/fractions/uptimes also clamp to
`[0, 1]`); integer mechanics (stack counts, knockdown uses) and boolean
mechanic flags are never touched, so the fit never invents a game rule.  It is
evaluated against the tool's optimized rotation (frozen once) and reports
suggested values rather than rewriting the kits — the KR gains are modest and
come mostly from slowing fillers to match KR's higher-level rotation, so the
remaining divergence is structural and the honest path is calibrating against
the player's own captures.  Since 0.2.307 most `TIMING` values are measured
(below), so a tuned `TIMING` suggestion points at a modelling gap, not at a
better action time.

### Measured action times (0.2.307)

`TIMING` was estimated until 0.2.307. It is now measured, for every key the
recordings time well, from the press sequences in the diagnostic captures (26 players
with 50 or more presses). A press is counted the way the log review
counts casts (`combat/actions.pressed`).

* **A skill's action time** is the median time from its press to that player's
  next press (gaps up to 1.5 s), plus the basic-attack steps woven in after it
  (next point), less the simulator's 30 ms latency, times 1.082 (the typical
  build's 8.2 % Combat Speed) for the value at 0 % Combat Speed. The players'
  own Combat Speed is not recorded. `calibrate.kit_action_time` does the
  conversion, and `calibrate --timings` suggests values the same way.
* **Basic attacks are woven between skills.** Every class but the Cleric presses
  a step of its three-step basic-attack chain (Keen → Rupture → Wrathful Strike,
  Flame Arrow → Burst → Pyroclasm and so on) between two skills and cancels it
  after 0.10–0.16 s; pressed back to back, the steps take 0.3–1.2 s each. A kit
  filler that stands for the basic chain takes the chain's own cadence: Gladiator
  Keen Strike 0.40, Sorcerer Flame Arrow 0.73, Chanter Onslaught 0.94, and the
  Assassin's Quick Slice, which lands all three steps in one cast, 1.93. A woven
  step's time goes to the skill it follows (0–0.15 s; Rending Blow 0.05 s on
  average); since 0.2.309 its damage is modelled too
  ([woven basic attacks](#woven-basic-attacks-02309)). The basic chain as a whole
  is 2.8 % of the Gladiator's KR damage, about 14 % of the Assassin's and 12 % of
  the Chanter's.
* **Charged skills count their charge:** the extra time into the press over the
  previous skill's usual gap, plus the release (Ranger Deadshot 0.72, Cleric Bolt
  1.56). The Sorcerer's Hellfire charge keeps its estimate, because the charge
  level is not recorded.
* **A chain step is its own press.** Where a kit folds a chain hit into its
  parent action, the parent also carries the chain press's measured time when
  the build takes the chain: Upward Strike 0.15 at Overhead Slam's chain chance,
  Tempest Arrow 0.24, Bursting Blow 0.82 every second Incandescent Blow,
  Piercing Strike 0.57. The Cleric's Discharge procs without a spec, so it is
  charged at its chance (0.80).
* **Thresholds.** A value needs 15 or more presses by at least two players, or
  20 or more where one player made nearly all of a class's presses (Cleric,
  Spiritmaster).
  Everything else keeps its estimate: the whole Templar kit (one player, at most
  18 presses a skill; measured since 0.2.315, see [The Templar from the log server's uploads](#the-templar-from-the-log-servers-uploads-02315)), Judgment Thunder (not pressed in the captures), Snipe and Cold Shock (only
  ever woven), and skills with too few presses. The Gladiator's "Remove
  cooldown" Overhead Slam cycle (`ASSUME`) is measured too: never under about
  1 s (10th percentile 0.97 s), not the ~0.65 s estimated from a 0.2.254 parse.

Effect on the calibration (optimized rotation, typical build, 180 s dummy). The
own-capture overlap compares the simulated damage shares with the captured
players' boss fights (the same captures the timings came from):

| Class | KR fidelity, before → after | Own-capture overlap, before → after |
|---|---|---|
| Assassin | 0.151 → 0.514 | 0.19 → 0.58 (4 fights) |
| Cleric | 0.417 → 0.433 | 0.50 → 0.52 (4) |
| Chanter | 0.868 → 0.871 | 0.55 → 0.53 (5) |
| Gladiator | 0.361 → 0.346 | 0.31 → 0.30 (7) |
| Sorcerer | 0.719 → 0.688 | 0.68 → 0.66 (5) |
| Ranger | 0.731 → 0.697 | no exported fight |
| Spiritmaster | 0.440 → 0.409 | 0.48 → 0.44 (2) |
| Templar | 0.177, unchanged | — |

The measured skills are faster than the estimates, so the simulation casts more
and the extra time goes to each class's filler. That exposed what the slow
estimates had absorbed: the Spiritmaster's Dimensional Control, Elemental Fusion
and summon presses (about a quarter of a recorded Spiritmaster's active time),
Smashing Blow (a free filler, although the game opens it only after Rending
Blow), the Cleric's Thunder and Lightning step and the damage of woven basic
attacks. 0.2.309 models them (next two sections). Re-fitting `ASSUME` to win the
fidelity back only pushed knobs to their bounds (for example halving the
parse-measured Assassin combo fractions), so it was not done.

### Kit gaps from the measured action times (0.2.309)

Measured from the same diagnostic captures, now with the pets' recorded casts
and hits, the recording player's MP readings and the boss fights' damage.

* **Spiritmaster: the summon cycle.** The recorded Spiritmasters press their four
  summons on cooldown (16–19 a minute, 0.24 a press). A summon's Spirit uses its
  skill about 0.3 s after the press (the skill the meter credits to the summon),
  and the Fire and Earth Spirits stay and use it again on the 3 s Spirit Skill
  Cooldown: per summon, 1.8 more uses for the Fire Spirit, 1.35 for Earth, 0.5
  for Wind and 0.15 for Water, with 0.85–3.3 basic attacks at about a tenth of
  the skill hit. Every Spirit skill opens Dimensional Control for about a second
  (97 % of the recorded presses come within 1 s of one) and adds an element; four
  grant Four Elements, which Elemental Fusion spends. Both are presses now (0.36
  and 0.34) instead of firing on their own, with their "Extra damage after 3s"
  specializations at the recorded size (0.36 and 0.24 of the hit), Elemental
  Fusion's 25 % regain and the Ancient Spirit's outright grants. The Ancient
  Spirit attacks through its 30 s (21 basic attacks, its skill every seventh)
  instead of casting every 3 s, Spirit's Descent procs on the caster's hits for
  10 s after a summon (30 s after the Ancient Spirit), and the caster's procs no
  longer fire on the Spirits' hits. A dummy-optimized rotation presses
  Dimensional Control about 33 times a minute: an attentive player's rate. The
  recorded players press it 15–18 times (they catch 75–83 % of the windows a
  summon opens but a third of the others) and KR's top players about 21.
* **Gladiator: Smashing Blow.** Smashing Blow follows 85–94 % of the recorded
  Rending Blows, at most 2.9 s later, and almost never comes without one, so it
  now needs Rending Blow's chain window. It restores no MP of its own: in the
  recording player's MP readings Rending Blow costs 94 and every basic-attack
  step returns 140–180, so the flat restore Smashing Blow carried is gone and the
  basic chain pressed on its own (Keen Strike → Rupture Strike → Wrathful
  Strike, one step a press) is the filler. Keen Strike's specializations ride its
  own step: on every press, the bundled build's "−1s Ruinous Blow cooldown on
  hit" had Ruinous Blow cast 4 times a minute for 48 % of the damage; the recorded
  Gladiators cast it 2.2–2.6 times, the model now 2.3.
* **Cleric: Thunder and Lightning.** The Cleric's basic chain is Earth's
  Retribution → Thunder and Lightning → Discharge. Thunder and Lightning follows
  88 % of the recorded Earth's Retributions at 1.09–1.16 times its damage (0.55
  a press). Condemnation's cooldown reset on a critical hit and Multi-Hit, and
  Chain of Torment's longer and faster damage over time are modelled too, since
  every top KR Cleric takes them; the reset follows the modelled crit chance,
  which for the median loadout is low (5 %).
* **Saved priority lists.** A kit can name essential actions (the Spiritmaster's
  summons, Dimensional Control and Elemental Fusion). A saved list with none of
  them was made before they existed, so the planner, the log review and the
  bundled results put them in front when they replay it; an older optimization
  keeps its pets.

Effect on the calibration (optimized rotation, typical build, 180 s dummy; boss
DPS of the bundled optimized build as the planner replays it):

| Class | KR fidelity | Own-capture overlap | Boss DPS |
|---|---|---|---|
| Spiritmaster | 0.409 → 0.753 | 0.44 → 0.73 (2 fights) | 12,977 → 14,325 |
| Gladiator | 0.346 → 0.462 | 0.30 → 0.45 (7) | 21,640 → 17,389 |
| Cleric | 0.433 → 0.446 | 0.52 → 0.52 (4) | 6,880 → 7,129 |
| Assassin | 0.514 → 0.495 | 0.58 → 0.56 (4) | 6,413 → 6,741 |
| Chanter | 0.871 → 0.841 | 0.53 → 0.50 (5) | 8,652 → 9,424 |
| Sorcerer | 0.688 → 0.686 | 0.66 → 0.70 (5) | 19,400 → 19,541 |
| Ranger | 0.697 → 0.629 | no exported fight | 10,035 → 10,095 |
| Templar | 0.177, unchanged | — | 10,968, unchanged |

The woven steps cost the Assassin, Chanter and Ranger some fidelity partly by
construction: basic-chain steps 2 and 3 are not catalog skills, so the KR side
drops them from its ceiling while the simulated side loses that share (taking
them out restores 0.01–0.02). The Ranger also presses Snipe on its own less,
because the woven steps return MP for Tempest Shot; that is the recorded
Rangers' pattern (Tempest Shot 63 a minute, Snipe on its own about 4), not
KR's.

### Woven basic attacks (0.2.309)

The measured action times already hold the woven steps' time, so the kits add
their damage and MP (`kit.common.add_weave`): after each press, the steps
recorded after that skill (15 or more presses), and after any other press the
median of the class's per-skill rates. The rate accumulates and each whole step
lands as one hit, so per-hit bonuses count once a step, and the steps are dealt
in their recorded mix (about 40 / 32 / 28 % for steps 1, 2 and 3). A step deals
its recorded damage per press against the first step, and restores the first
step's MP (the Gladiator's MP readings show every step returning at least that).

| Class | Woven steps after the main presses | Any other press | Steps 2 and 3 vs step 1 |
|---|---|---|---|
| Gladiator | Rending Blow 0.22, Smashing Blow 0.25, Overhead Slam 0.10 (+ Upward Strike 0.01), Ruinous Blow 0.13, Crushing Wave 0.53 (0.2.319; 0.38, 0.36, 0.17 + 0.12, 0 and 0.73 before) | 0.10 | 1.17, 1.60 |
| Assassin | Savage Roar 0.66, Insignia Explosion 0.04 | 0.04 | 1.49, 1.14 |
| Chanter | Incandescent Blow 0.72 (+ Bursting Blow 0.55), Dark Crush 0.50 (+ Piercing Strike 0.25), Rushing Smash 0.21 (0.2.319; 0.64 + 0.51, 0.43 + 0.16 and 0.07 before) | 0.09 | 1.19, 1.67 |
| Sorcerer | Ice Chain 0.39, Blaze 0.03, Firestorm 0.04 | 0.04 | 1.10, 1.40 |
| Ranger | Tempest Shot 0.32, Marking Shot 0.12 | 0.05 | 1.25, 1.45 (the others' average; no exported Ranger fight) |
| Spiritmaster | Combustion 0.34, Dimensional Control 0.09, summons 0–0.03 | 0.02 | 1.29, 1.45 |

The Cleric weaves almost nothing (8 steps in 873 presses), so its kit does not
weave; the Templar's does since 0.2.315 ([The Templar from the log server's uploads](#the-templar-from-the-log-servers-uploads-02315)). Steps after a Dodge (up to
40 % of a class's woven steps) are left out with the Dodge.

### The Cleric's Condemnation build (0.2.310)

Online Cleric guides build the class's damage around Condemnation, and the archived server logs and the
recorded Cleric show why. Earth Punishment's first specialization (stigma level 5) reads "[Condemnation]
lands as a Critical Hit on targets afflicted with [Earth Punishment]", and Condemnation's level-12
specialization resets its cooldown on a critical hit, so while Earth Punishment lasts Condemnation is pressed
back to back.

* **Guides.** A KR Inven PvE guide (16 April 2026) ranks Condemnation first (30 %+ of the damage, Judgment
  Thunder below 20 %, from over 50 % before Earth Punishment), takes Judgment Thunder to 16 for its extra
  Divine Punishment, Bolt's Skill Speed and +20 %, Earth's Retribution's specializations 2 and 3, Divine
  Aura's attacking speed and +3 s, and Chain of Torment's 2 and 4, with Light of Protection, Earth
  Punishment and Prayer of Amplification as the core stigmas. An older Inven guide (January 2026) already
  prefers Condemnation 20 to Judgment Thunder 20 "because of Earth Punishment". The global guides on
  GamesFuze, GAMES.GG and Mobalytics (October 2026) agree on Condemnation with Chain of Torment and
  Earth Punishment; PixelNitro (September 2026) still calls Judgment Thunder a core investment.
* **Server logs.** 92 % of the Condemnations landing within 2 s of an Earth Punishment tick crit (510 of
  554), against 21 % otherwise (159 of 769). Six of the 13 Clerics whose damage the logs hold carry Earth
  Punishment and five press Condemnation inside its windows (23–38 % of their damage); the other seven play
  the older Judgment Thunder build (26–45 % with Divine Punishment). Where the logs carry the chosen
  specializations (damage-over-time skill ids), nine of the 13 take Chain of Torment's 2 and 4, and most
  Divine Aura casts tick 13 times (both of its damage specializations).
* **The recorded Cleric** carries Earth Punishment at stigma level 15 or more and presses Condemnation 0.59
  times a second inside the windows, against 0.10 outside, in chains of 2.7 presses 0.51 s apart, broken by
  Dodges, heals and debuff refreshes.

The kit models Earth Punishment's hit and damage over time (the listed amount over 10 s, 20 s at level 20;
the logs show ten ticks of a tenth of the hit), Earth's Blessing (+10 % Double Chance from level 10, +10 %
Attack from 15) and the guaranteed crit; Condemnation's +12 %; Chain of Torment's PvE Damage Tolerance
reduction (5 %, +10 % with its specialization; it lowers the target's tolerance, never below zero); Divine
Aura's ticks (6, 8, 10 and 13 a cast for none, the speed, the duration and both specializations, as the
logs show, each a fifth of the listed damage); Bolt's Skill Speed, +20 % and crit; Debilitating Mark's
faster ticks; Prayer of Amplification's listed duration and specializations; and Light of Protection as an
aura left on (the recorded Cleric pressed it twice in 16 minutes). The optimizer now picks the guides'
build: Earth Punishment, Prayer of Amplification and Light of Protection, Condemnation's reset, Chain of
Torment's 2 and 4, Divine Aura's speed and duration and Bolt's speed and +20 %. The bundled Cleric build
reaches 16,342 boss DPS, Condemnation 47 % of it. Taking each new effect away from it:

| Without | Boss DPS |
|---|---|
| Earth Punishment's crit (stigma level 4) | −32 % (Condemnation 13.7 a minute instead of 37) |
| Condemnation's cooldown reset | −26 % |
| Chain of Torment's +10 % tolerance reduction | −7.5 % |
| Prayer of Amplification's Damage Boost | −7.2 % |
| Divine Aura's speed and duration | −5.6 % |
| Bolt's +20 % | −1.3 % |

This was a ceiling for a Cleric who does nothing but damage: the model fits about 19 Condemnations into a
10 s window, the recorded Cleric about 6 (up to 14) around its heals, and the server-log Clerics' median
boss DPS is 4,930 (the other classes' 7,600–13,600). Since 0.2.317 the boss scenario takes the heals'
recorded share of the time ([The Cleric's heals and basic chain](#the-clerics-heals-and-basic-chain-02317)).

### World PvP (0.2.310)

`--scenario pvp_world` (and **Optimize World PvP** in the app) optimizes for large fights. The damage side
is the PvP kit with three additions read from the tooltips: how many enemies a skill hits ("up to N
enemies"), how far it reaches ("a target within X m", else its radius around the caster) and its hard crowd
control (Stun, Knockdown, Airborne, Fear, Sleep, Frost: chance × duration, with the chosen specializations'
extra chance and duration; conditional clauses are left out). The objective is

    score = world DPS × (1 − exp(−x)),   x = ln 2 × (EHP / typical EHP) × (1.5 / attackers) / (1 − controlled)

| Assumption | Value |
|---|---|
| Enemies an area skill reaches | 3 |
| No enemy within reach | the last 3 s of every 10 s; only skills reaching 10 m or more can be used then |
| Players hitting you at once | 3 on a melee class (Gladiator, Templar, Assassin, Chanter), 1.5 on a ranged one |
| Typical build | survives half the fight when played by a ranged class without crowd control |
| Crowd control | takes away its share of the attackers' time, at most 50 % |
| Reference attacker | your class's typical build, a 200 % Attack + 1,000 hit |

Effective HP is HP over the share of the reference hit you take through the damage formula (Defense,
Critical Hit Resist, Critical Damage Tolerance, Damage Tolerance and PvP Damage Tolerance). The class base
comes from the class data; without recorded gear the loadout gets the median level-45 gear survival stats of
58 official profiles in the archived logs (`data/global/survival_medians.json`: about 4,400 HP and 7,100
Defense, plus Constitution, Life and Dexterity points). The board solver values HP, Defense and Critical Hit
Resist nodes by the survival they add; damage stats by their DPS times the share survived.

With these assumptions a melee class values survival more than a ranged one (a typical melee build survives
about 30 % of the fight, so each point of effective HP adds more), crowd control pays through survival, and
melee classes keep their gap closers and ranged skills for the out-of-reach windows. The Gladiator's World
PvP build takes Assault Strike, Fracturing Rush, Wrath Wave and Blade Toss, Mocking Blade's and Ankle Slice's
Knockdown specializations, every HP node and most Defense nodes (HP is its best stat); the Sorcerer's
leans on its area skills and takes every HP node too. Since 0.2.386 every class's defensive skills, its heals,
the crowd control it takes, Status Effect Resist and Evasion count too
([0.2.386](#every-classs-defensives-in-world-pvp-02386)), and Block since [0.2.387](#block-against-accuracy-02387);
movement and player reactions are not modelled.
These are assumptions, not measurements, and are shown with every result.

### Bundled builds regenerated (0.2.311)

The bundled optimized builds (`results/compare/<class>`, the Sorcerer example in `results/sorcerer_l45` and
its variants) feed the planner, the log review's comparison with the optimum, the Advice page and the
server's canonical-preset seeds. Except the Cleric's (0.2.310), they were made before the measured action
times (0.2.307), the hit positions (0.2.308) and the kit gaps closed in 0.2.309 and 0.2.310. Every
consumer replays a saved build under the current model, so none of them used stale damage numbers, but the
builds themselves were no longer what the optimizer finds. 0.2.311 re-optimizes them with the comparison
settings: 203 skill points, 30 stigma points, 360 Daevanion points, the class's median global loadout and 2
optimizer iterations (3 for the Sorcerer example). Modeled boss DPS, and the KR share overlap of the new
build's dummy shares:

| Class | Old build, replayed | New build | Typical build | Gain | KR share overlap |
|---|---:|---:|---:|---:|---:|
| Sorcerer | 19,602 | 21,507 | 18,873 | +14.0 % | 71 % |
| Gladiator | 17,389 | 19,473 | 16,679 | +16.7 % | 29 % |
| Spiritmaster | 14,325 | 16,032 | 14,781 | +8.5 % | 47 % |
| Templar | 10,968 | 15,700 | 14,309 | +9.7 % | 12 % |
| Ranger | 10,095 | 12,175 | 10,701 | +13.8 % | 61 % |
| Chanter | 9,424 | 11,872 | 10,760 | +10.3 % | 35 % |
| Assassin | 6,741 | 9,346 | 8,009 | +16.7 % | 41 % |
| Cleric | 16,342 (0.2.310) | unchanged | 12,411 | +31.7 % | 71 % |

The Sorcerer example reaches 21,722 on median gear, 22,756 with 383 skill points and 31,547 on the
first-month upgrade gear.

The old Templar build replayed below its own typical build, the clearest sign of a stale optimum. Its new
build is the least certain one: its simulated damage shares overlap the Korean dummy logs least (12 %; the
typical build's 0.177 in the 0.2.309 table), so the kit's shares, not only its numbers, still differ from
real Templars. 0.2.315 measures the kit from five recorded Templars and fixes those shares ([The Templar from the log server's uploads](#the-templar-from-the-log-servers-uploads-02315)).

The integer program that buys Daevanion nodes and skill points stops at 120 s, and PuLP reports the best
board found by then as optimal. For most classes that board spends the whole budget. The Spiritmaster's
first solve stopped with only 195 of its 360 points spent, even with the machine to itself, and the
regenerated build fell to 12,687, below its typical build. The solver now spends what a stopped solve
left: it takes the cheapest connected path to the untaken node that adds the most value per point (stat
nodes by their stat value, skill-level nodes by their skill curve's next level, never past the curve's
end) until nothing affordable adds value. An optimal board has no such path and comes back unchanged. On
the 195-point board the step adds 165 points, and boss DPS rises from 12,687 to 15,246; the Spiritmaster
build above comes from the optimizer with this step.

Bundled PvP examples (`results/pvp`) are re-scored under the current evaluator: seven of eight score exactly
as when they were made (the PvP model has not changed for them). The Assassin's old allocation scores 8,249
(7,946 when made); a fresh search with the same two-search procedure finds 8,809 and replaces it.

The canonical preset model version moves to 0.3.6 without an evaluator change. A server keeps a comparison
scope's winner until the scope changes, so the new scope makes it re-seed from its stored winners and these
builds; a community winner that scores higher stays the winner.

### The Templar from the log server's uploads (0.2.315)

Until 0.2.315 one Templar had been recorded, too few presses to time, so the Templar kit kept its
estimates. Uploads from meter 0.2.306 or later carry every party member's casts. Four on the log
server hold five global Templars: 2,935 presses and 25 boss fights. A fifth upload was a second copy
of another's recording part and is left out (see [archive boundaries](#archive-boundaries-and-retention)).
What they show, and what the kit does about it:

* **The basic-attack chain is woven, never pressed on its own.** A Vicious Strike, Decisive Strike or
  Desperate Strike step comes about 0.10 s before the next skill (620 woven steps); pressed back to
  back, the chain made 14 steps in all, about 0.54 s a step. The kit dealt all three steps in one
  0.8 s action, which outdamaged every other press, so the optimized rotation pressed nothing else:
  its Judgment share was 0 %, against 21 % in the recorded fights and 42 % in the KR logs. The chain
  is now one step a press, like the Gladiator's (the 0.55 s step time was an estimate from those 14
  steps; since 0.2.317 it is 0.46 s, measured from 26 steps by six Templars), and its steps are woven
  after each press at the recorded rate: Pummel 0.53, Punishing
  Strike 0.49, Shield Rush 0.26, Poach 0.24, Judgment 0.19, Punishment 0.17 and any other press 0.17.
  The steps come in their recorded mix (38 / 33 / 29 %) at 1.18 and 1.41 times Vicious Strike a press
  (0.2.256's parse had 1.20 and 1.54).
* **Pummel is three strikes, and Punishing Strike is its chain press.** Every recorded Pummel lands
  three hits on a boss about 0.1 s apart. Each is 0.46–0.48 of a plain Vicious Strike (the four
  Templars with enough of both), close to the third of the tooltip that three strikes imply, so the
  tooltip is the damage of the whole press.
  Punishing Strike (skill 12060000) is 14 % of the recorded Templars' damage and 21 % of the KR
  logs'; the client data names it only in Pummel's specializations. 96 % of its presses come within
  3 s of a Pummel, often with Judgment, Shield Smite or Warding Strike pressed in between. Its plain
  hits are 3.52 times one of Pummel's strikes (3.50–3.58 across the five Templars), 1.17 times a
  whole Pummel. It is now a press that needs Pummel's chain window and spends it. Pummel also costs
  its 120 MP (96 with its first specialization), which the kit had left out. No recorded Templar has
  Pummel at 16, where "[Punishing Strike] grants extra damage on hit" unlocks, so that
  specialization adds the kits' usual 30 % for an "extra damage" that names no number.
* **Judgment windows.** 94 % of the Judgments after a trigger come within 2 s of Shield Smite,
  Warding Strike, Shield Rush or Doom Shield, and 99 % within 3 s. The windows now come from the
  tooltips: 2 s, and 3 s for Doom Shield. The kit described Doom Shield's Judgment trigger and
  knockdown but never applied them; it does now. Recorded Templars press Judgment in 59 % of the
  windows; the model uses every one.
* **Punishment is charged fully.** Its hits are 16–18 times a plain Vicious Strike, which only the
  full charge reaches. The charge takes 0.95 s before the 0.50 s release, so its action time is 1.56
  (the estimate was 1.20).
* **A specialization mix-up.** "−2s [Warding Strike] cooldown on hit" is Vicious Strike's fourth
  specialization. The kit had given it to the second, which absorbs HP.

Action times at 0 % Combat Speed, by the rules of [measured action times](#measured-action-times-02307)
(median press-to-next-press time up to 1.5 s plus the steps woven after it, less the 30 ms latency,
times the typical build's 1.082):

| Skill | Presses (players) | Measured | `TIMING` | Before |
|---|---:|---:|---:|---:|
| Pummel | 544 (5) | 0.613 s | 0.63 | 0.90 |
| Punishing Strike | 495 (5) | 0.557 s | 0.57 | — |
| Judgment | 258 (5) | 0.549 s | 0.56 | 0.70 |
| Shield Smite | 136 (4) | 0.348 s | 0.34 | 0.90 |
| Warding Strike | 97 (5) | 0.352 s | 0.35 | 1.00 |
| Annihilate | 72 (5) | 0.350 s | 0.35 | 1.00 |
| Shield Rush | 43 (5) | 0.326 s | 0.32 | 0.90 |
| Debilitating Smash | 36 (3) | 0.519 s | 0.53 | 0.90 |
| Punishment | 42 (5) | 0.95 s charge + 0.52 s | 1.56 | 1.20 |
| Doom Shield | 57 (4) | 0.352 s | 0.35 | 1.00 |
| Taunt | 56 (4) | 0.601 s | 0.62 | 1.00 |
| Other stigmas, pooled | 144 (5) | 0.409 s | 0.41 | 1.00 |
| Poach | 34 (4) | 0.494 s | 0.50 | generic |
| Vicious Strike, one step | 14 steps (4) | 0.541 s | 0.55 | 0.80 for all three |

Effect on the calibration (optimized rotation, typical build, 180 s dummy) and on the bundled build
(boss DPS as the planner replays it; the share overlap is with the 25 recorded boss fights, the
catalog skills only, and in brackets by name with Punishing Strike and the chain steps counted):

| | Before | After |
|---|---:|---:|
| KR fidelity | 0.177 | 0.543 |
| Own-capture overlap | 0.17 (0.27) | 0.54 (0.64) |
| Bundled build, boss DPS | 15,700 (8,386 under the new kit) | 14,785 (typical build 13,029) |
| Bundled build, KR share overlap | 12 % | 44 % |

The bundled build is re-optimized with the [0.2.311 settings](#bundled-builds-regenerated-02311). Its
boss shares are Punishing Strike 18 %, Judgment 17 %, Pummel 16 %, the woven steps 15 %, Punishment 9 %
and Annihilate 9 %, against 14, 21, 13, 15, 10 and 6 % in the recorded boss fights. The KR logs' larger
Judgment share needs Judgment's cooldown removal (its level-16 specialization, taken by every KR
Templar), which the typical build behind the fidelity number does not have. Still estimated: the MP
that steps 2 and 3 restore (none of the recorded Templars made the recording, so their MP readings
are not in the logs; 0.2.317's uploads have none either), and Threatening Blow, which no recorded
Templar took. The step time is measured since 0.2.317: pressed back to back, six Templars made 26
steps, a median 0.452 s apart (quartiles 0.42 and 0.56), so `TIMING["vicious_strike"]` moves from 0.55
to 0.46. The bundled build never presses the chain on its own, so it stays at 14,785; the typical
build's KR fidelity moves from 0.543 to 0.540 and the own-capture overlap from 0.53 to 0.52 (34
fights). The canonical preset model version moves to 0.3.7, so a server re-seeds the comparison scopes from
its stored winners and the regenerated builds under the new kit.

### The Cleric's heals and basic chain (0.2.317)

Until 0.2.317 the Cleric kit left heals out, so its modelled boss DPS was a ceiling for a Cleric who
never heals. The log server's uploads from meter 0.2.306 or later hold 61 boss fights of 14 Clerics
(128.5 minutes, all expedition bosses; a fight several party members uploaded counts once). What they
show:

* **Heals take about a tenth of a Cleric's pressing time.** The Clerics press a heal (Healing Light,
  Light of Regeneration, Radiant Recovery, now and then Absolution or Benevolence) 4.6 times a minute:
  587 presses; the median fight 4.45 a minute, the quartiles 1.3 and 7.6. Counting each press as
  holding the time to the next one (up to 1.5 s), heals take 9.5 % of the Clerics' pressing time (the
  Chanters' 2.5 %, the Templars' 0.5 %, the other classes' none), dodges 13 % and the support skills
  (Light of Protection, Yustiel's Power, Defiance, Salvation, resurrection) 3 %. A heal press takes
  0.45 s by the rules of [measured action times](#measured-action-times-02307) (475 presses). The
  Clerics heal as often inside Earth Punishment's windows (4.3 a minute) as outside them (3.7).
* **Every class spends 28–43 % of a boss fight not pressing anything** (the Cleric 39 %), and dodges
  take 8–23 % of its pressing time. The model has neither for any class, so its DPS is a rotation's,
  not a whole fight's.
* **The windows hold fewer Condemnations by the players' choice.** The Clerics who play the build
  (their Condemnations crit 80 % of the time or more inside the windows; 78 windows) press
  Condemnation 0.57 times a second while Chain of Torment is up, and press Judgment Thunder there
  224 times against Condemnation's 326, though a Condemnation there deals 11,863 a press against
  Judgment Thunder's 8,586 with Divine Punishment, in a shorter action. The reset does not hold them
  back: a Condemnation's hit lands 0.35 s after the press, inside its 0.52 s action, and the quickest
  tenth of the back-to-back presses after a critical hit are 0.57 s apart.
* **Earth's Retribution is never pressed twice running.** Of 880 presses followed by another within
  3 s, none was Earth's Retribution again, and with no Thunder and Lightning between them two were
  always 3.15 s or more apart (169 pairs): while its chain window is open, the basic chain sits on
  Thunder and Lightning. The kit allowed the repeat, so the build re-optimized with heals, which has
  Earth's Retribution's "−7s [Bolt] cooldown on landing [Discharge]", pressed it back to back and left
  Thunder and Lightning out.

The kit now spreads the heals' time over every other press in a boss fight: 4.6 a minute at 0.45 s,
3.4 % of the time at the typical build's Combat Speed, so each press takes 1/(1 − 0.034) as long
(`Action.heal`, `Target.party_damage`). That is what a heal at an unknown moment costs on average:
heals pressed on a fixed schedule moved the bundled build's DPS by 2.5 % depending on whether they fell
inside an Earth Punishment window, which the optimizer could have exploited. A training dummy deals no
damage, so there the Cleric never heals, and the KR fidelity (scored on a dummy) does not move.
`ASSUME["heals_per_minute"] = 0` gives back a Cleric doing nothing but damage. Earth's Retribution now
waits while its chain window is open, until Thunder and Lightning spends it or it lapses; the old
bundled build's rotation already alternated the two and is unaffected.

| | Before | After |
|---|---:|---:|
| Bundled build, boss DPS | 16,342 | 15,671 replayed, 15,937 re-optimized |
| Typical build, boss DPS (optimized rotation) | 12,411 | 12,137 |
| Condemnations per Earth Punishment window, bundled build | 11.4 | 11.7 (the recorded build: 4.2) |
| Bundled build, KR share overlap | 71 % | 72 % |

The re-optimized build (the [0.2.311 settings](#bundled-builds-regenerated-02311)) keeps its skills
and stigmas and changes three specializations and the Daevanion board (38 nodes out, 37 in): Earth's
Retribution's +20 % Discharge chance instead of +50 % Multi-Hit, and a stun the model gives no effect
on Bolt and on Debilitating Mark, in place of Bolt's +30 % Skill Speed (0.6 % lower here: the faster
charge shifts the rotation) and Debilitating Mark's MP (the Cleric's MP never runs short). The canonical preset model
version moves to 0.3.8, so a server re-seeds the comparison scopes from its stored winners and the
regenerated build.

### The Gladiator and the Chanter from the log server's uploads (0.2.319)

The log server's uploads from meter 0.2.306 or later and the nine logs of 18 October hold, with cast
records, 45 boss fights of 7 Gladiators (115 minutes) and 175 boss fights of 14 Chanters (348 minutes);
a fight several party members uploaded counts once. Two Gladiators and two Chanters made recordings,
so their MP readings are there too (103 and 230 fights), and the uploads carry each player's official
profile. The kits are measured against them as the Templar's was in 0.2.315, per press and on bosses:

* **Damage a press.** A hit's damage without its critical, double or perfect roll ("plain"), times
  the hits a press: the ratio of two skills' values cancels the player's gear and the boss's
  defences. With the profile's Attack and skill levels, the same ratio can be set against the two
  skills' tooltips.
* **Two records, one tooltip.** Overhead Slam, Rending Blow, Smashing Blow, Leaping Slam, Incandescent
  Blow and Onslaught land each press as two equal records within 0.25 s. Both are damage: on 169 bosses
  with HP readings the recorded damage matches the HP lost (median ratio 1.000) whatever share the
  second records make of it (5–25 %). Together they deal the tooltip once: at each player's own level
  and Attack, Rending Blow lands 0.93 and Leaping Slam 0.87 of its tooltip for Overhead Slam's 1.00, and
  the Chanter's skills 0.89–1.14 for Incandescent Blow's. The 0.2.254 parse that set Upward Strike at
  2.09 times Overhead Slam counted one of Overhead Slam's two records.
* **Certain crits.** Four Gladiators' Overhead Slams crit every time ("Critical Hit on hit"), and
  the two of them with its chain crit on every Upward Strike too; 16 of 20 Chanters' Dark Crushes crit
  every time, and so do the Piercing Strikes of those with the chain, and two Chanters' Spinning Strikes
  ("lands as a Critical Hit"). No Gladiator's Ruinous Blow crits every time, so its "+30% Skill
  Critical Hit" is now 30 % more Critical Hit for that skill, not a certain crit.
* **MP.** In the recording players' readings a press changes MP by the same amount every time, and
  over the fights the MP gained and spent balance (the Gladiators 4,362 and 4,387 a minute, the
  Chanters 3,145 and 3,192).

The Gladiator:

| | Recorded | Kit before | Kit now |
|---|---|---|---|
| An Upward Strike press, against an Overhead Slam press | 1.08 | 2.09 | 1.08 |
| Upward Strike after Overhead Slam, with the chain taken | 89–97 % | 50 % | 90 % |
| A Smashing Blow press, against an Overhead Slam press | 0.47 | 0.54 | 0.47 |
| A Ruinous Blow press | 1.33 of its tooltip for Overhead Slam's 1.00 | three strikes | one strike (1.3 with the extra-damage spec) |
| Rage Burst's hit | 0.24 of its tooltip, as above | the tooltip | 0.25 |
| A basic-chain step | 0.65 of Keen Strike's tooltip, as above | the tooltip | 0.65 |
| Destructive Impulse on a boss | none in 115 minutes, nor in the KR dummy logs | half the hits (1 s apart) | none |
| MP a press | Rending Blow and Smashing Blow −93, Overhead Slam and Upward Strike +50, a basic step +180 | Rending Blow −96, Smashing Blow and Overhead Slam 0, a step +120 | as recorded |
| Steps woven after Rending Blow, Smashing Blow, Overhead Slam | 0.22, 0.25, 0.10 | 0.38, 0.36, 0.17 | as recorded |

The two Gladiators with "Remove cooldown" send no cooldown for Overhead Slam and press it 0.95–0.98 s
apart at the 10th percentile, as the kit's 1 s cycle has it. Smashing Blow now comes before Rending
Blow in the default priority: it is there only in Rending Blow's chain window and costs the same MP.

The Chanter:

| | Recorded | Kit before | Kit now |
|---|---|---|---|
| Incandescent Blow | no cooldown, 12.9 a minute, a median 1.6 s apart | every 6 s at most, no MP cost | its MP cost only |
| Bursting Blow after Incandescent Blow | 84–97 % for every Chanter: the skill's own chain | every 2nd, with a specialization | 90 % |
| A Bursting Blow press, against an Incandescent Blow press | 1.19, MP −95 like Incandescent Blow | 2.23, free | 1.19, the same MP |
| Piercing Strike after Dark Crush, with the chain taken | 92 %, 1.52 times a Dark Crush press | always, 1.65 | 92 %, 1.52 |
| Dark Crush with "Removes [Dark Crush] cooldown" | 0.6 s apart in a window, 13–19 a minute | its 5 s cooldown | back to back in a window |
| Marchutan's Wrath | opens Dark Crush for 3 s (its tooltip) | did not | does |
| Wind's Promise | 7.1 hits a minute; the Chanters crit about 20 % | its 50 % of a 60 % crit rate | its 50 % of the hit's own crit chance |
| Raging Spell on a boss | 2.0 a minute, 98.8 % of them crits | half the hits (1 s apart) | about 2 a minute, crits |
| Heals | Recuperation 1.2 a minute, 0.56 s a press | none | as the Cleric's (`Action.heal`) |
| Undefeated Mantra | 0.1 presses a minute: a toggled aura, its tooltip gives no duration | a 10 s buff re-pressed every 5 s, a tenth of the fight | pressed once |
| Steps woven after Incandescent Blow (with Bursting Blow's), Dark Crush | 1.22, 0.50 | 0.64 (+0.26 with the spec), 0.43 | as recorded |

Spinning Strike's specializations count too: −5 s (its game cooldown is 24.5 s), up to +20 % on fewer
targets and the certain crit; so do Incandescent Blow's −20 % MP and up to +12 % on fewer targets, and
Impactful Crush's +30 % Skill Speed.

Effect on the calibration (optimized rotation, typical build, 180 s dummy, as before), on the overlap
with the recorded boss fights (the catalog skills only, and by name with the chain and basic steps
counted) and on the bundled builds (boss DPS as the planner replays them):

| | Gladiator, before → after | Chanter, before → after |
|---|---:|---:|
| KR fidelity | 0.462 → 0.516 | 0.841 → 0.534 |
| Own-capture overlap, catalog skills (182 and 270 fights) | 0.425 → 0.432 | 0.474 → 0.402 |
| Overlap by name, typical build on the dummy | 0.594 → 0.608 | 0.523 → 0.702 |
| Overlap by name, typical build with its best specializations in a boss fight | 0.408 → 0.719 | 0.628 → 0.738 |
| Bundled build, boss DPS | 19,473 → 13,017 replayed, 13,063 re-optimized | 11,872 → 13,485 replayed, 20,469 re-optimized |

Bursting Blow, a fifth of the recorded Chanters' damage, is not a catalog skill, so neither the
catalog overlap nor the KR fidelity can count it; and the KR dummy logs press Incandescent Blow far
less (6 % of their damage) and put 43 % on skills the global data lacks. By name the model now matches
the recorded Chanters much better. The model still presses more than any player: every class spends
28–43 % of a recorded boss fight pressing nothing ([The Cleric's heals and basic
chain](#the-clerics-heals-and-basic-chain-02317)), and the bundled builds press Rending Blow 50 times a
minute where the recorded Gladiators press it 20, and Incandescent Blow 40 where the Chanters press it
13; over the 180 s fight the Chanter's starting MP pays for the difference. Still estimated: Murderous
Burst's rate (8.8 a minute in the recorded boss fights, about 19 in the model at the 0.2.254 dummy
parse's one per 3 s), and Ankle Slice, Heat Wave Blow, Wave Blow and Tremor Crush, which the recorded
players rarely press. The canonical preset model version moves to 0.3.9, so
a server re-seeds the comparison scopes from its stored winners and the regenerated builds.

### The Templar guide checked against the recorded Templars (0.2.320)

A Templar guide (the transcript of a video, supplied with this release) gives the specializations,
stigmas, passives and macro it plays for boss damage. The bundled build disagreed with most of them:
it took neither of the guide's two must-take stigmas, spent its specializations on MP and pressed no
Warding Strike. Each difference was checked against the tooltips and the log server's uploads: the
official profiles of 12 Templars (their stigmas and skill levels; a profile lists no specializations)
and 29 boss fights of 7 Templars with casts.

* **Taunt and Noble Armor.** The kit counted Taunt's hit only, and Noble Armor only raised HP. From
  stigma level 5 Taunt's Shrink lowers the target's PvE Damage Tolerance by 10 % for 15 s (20 s at 20,
  and 5 s off Taunt's cooldown at 15). Noble Armor multiplies Insulting Roar's Attack (from level 10)
  and Fury (from 15) by 1.5 for its 120 s. 9 of the 12 Templars equip Noble Armor and 5 Taunt.
* **Fury's block buff.** Fury gives the Templar and the party a PvE Damage Boost on Block for 20 s. It
  is up 33 % of a boss fight on the Templars (29 fights) and 29 % on the party members recording
  beside one (31 fights, 9 Templars). The model counts it at 30 % in a boss fight. A training dummy
  never attacks, so there it never counts.
* **Shield Rush only after a dodge.** Its tooltip makes it usable only "after using [Dodge] or while
  flying". The Templars press it 0.93 times a minute of boss fight (against 4.5 dodges), and the model
  pressed it on cooldown, 6.3 times. It now comes no oftener than recorded.
* **Annihilate on a boss.** Its third specialization, "+100% damage to targets with Incapacitated
  Immunity", applies to a dungeon boss. A plain Annihilate hit on a boss equals 14–19 plain Pummel
  strikes in 12 of 18 Templar boss fights, and 8–10 in 4: twice as much for most Templars. Against the
  tooltips at each player's own levels and Attack, Annihilate delivers 1.89 times what Pummel does (5
  fights with a profile, all single hits). Annihilate's tooltip also gives it "a 5% chance to trigger
  when attacking a target with Incapacitated Immunity", and 30 % of the recorded Annihilates (104
  presses) follow no stun of the Templar's own in the 4 s before. The model keeps Annihilate behind
  the Templar's own stuns, which already let it press Annihilate 6.3 times a minute against the
  recorded 1.7. With the specialization it doubles the hit in a boss fight
  (`ASSUME["boss_incap_immune"]`) but not on a dummy.
* **Punishment's damage over time.** Its second specialization ticks 6 times on each target a press
  hits, 0.5 s apart over 3 s. Each tick is 0.076 of the press's plain hit (44 presses in the 11 boss
  fights of Templars who take it), and no tick crits. In those fights it adds 29 % to Punishment's
  damage. The kit left it out.
* **Judgment's "Extra damage on hit"** delivers 1.29 times its tooltip against Pummel (9 fights), as
  the kit's 30 % for an unquantified "extra damage" has it.
* **A woven Vicious Strike is a Vicious Strike.** Its +50 % Multi-Hit and its −2 s Warding Strike
  cooldown now apply to the woven first steps too, and Pummel's "−1s [Punishment] cooldown on hit" is
  applied. The kit described both and applied neither.
* **MP.** The model's Templar ran out of MP: its lowest reading in a boss fight was 95 of 4,700. So
  the optimizer took Vicious Strike's +20 % MP restored and Shield Smite's free cast, and pressed no
  Warding Strike: added to that build it cost 3 % of the boss DPS. The guide takes neither
  specialization. No Templar has made a recording, so no Templar MP readings exist. The Templar's MP
  layout is the Gladiator's: a basic step whose tooltip says "Restores 100 MP", the same +20 % and −20
  % MP specializations and the same Daevanion MP nodes. The recording Gladiators' readings rise 150 a
  step ([0.2.319](#the-gladiator-and-the-chanter-from-the-log-servers-uploads-02319)), so the
  Templar's step now restores 150 (`ASSUME["step_mp"]`; it was the tooltip's 100). This was an
  inference until a Templar recorded; a level-27 Templar's readings confirm it
  ([0.2.323](#the-templars-mp-from-a-recorded-templar-02323)).

The guide, the recorded Templars and the bundled build (two specialization slots below skill level 20):

| | Guide | Recorded Templars | Bundled build before | Bundled build now |
|---|---|---|---|---|
| Stigmas | Taunt and Noble Armor; Battlefield Banner, Shield of Protection or Doom Shield | equipped: Doom Shield 9 of 12, Noble Armor 9, Battlefield Banner 7, Empyrean Lord's Punishment 6, Taunt 5, Nezekan's Shield 4, Shield of Protection 3, Executing Blade 1 | Assault Fury 5, Doom Shield 10, Executing Blade 7, Battlefield Banner 1 | Taunt 5, Noble Armor 10, Executing Blade 7, Comrade in Arms 1 |
| Vicious Strike | 3, 4 | level 14 (median) | 1, 2 | 1, 3 |
| Pummel | 3, 4 | 14 | 1, 3 | 3, 4 |
| Judgment | 3, 4 (3, 5 at 16) | 15 | 3, 4 | 3, 4 |
| Punishment | 2, 3 | 14 | 1, 3 | 2, 3 |
| Annihilate | 3, 4 | 14 | 1, 4 | 3, 4 |
| Shield Smite | 3, 4 | 13 | 2 | 2 |
| Warding Strike | 1, 3; pressed in the macro | 13.5; 2.1 presses a minute | 2; 2 presses a minute | 1; 2.7 presses a minute |
| Shield Rush | 2, 4; only after a dodge | 0.93 presses a minute | 1, 4; 6.3 a minute | none; 1 a minute |
| Damage passives | Fury, Insulting Roar, Punishing Benediction, Impact Hit | | the same four, Fury 7 | the same four |

Effect on the calibration (optimized rotation, typical build, 180 s dummy) and on the bundled build:

| | Before | After |
|---|---:|---:|
| KR fidelity | 0.540 | 0.516 |
| Own-capture overlap (51 fights) | 0.525 | 0.537 |
| Typical build, optimized rotation, boss DPS | 13,029 | 16,903 |
| Bundled build, boss DPS | 14,785 (14,749 under the new kit) | 20,293 |
| Bundled build, KR share overlap | 44 % | 39 % |

Switched off one at a time on the new build, Annihilate's +100 % on a boss is worth 6.3 % of its boss
DPS, Punishment's damage over time 5.7 %, Taunt's Shrink 5.3 %, the 150 MP a step 4.9 %, Fury's block
buff 3.4 % and Noble Armor's ×1.5 2.9 %. The old build barely moves (it gains Fury's block buff and
loses its six Shield Rushes a minute). The KR fidelity falls because the KR dummy logs put 42 % of
their damage on Judgment with its cooldown removed, and capping Shield Rush takes Judgment windows
from the typical build, which has no "Remove cooldown".

What still differs from the guide:

* **Judgment's share.** The guide puts Judgment at 35–40 % of a Templar's damage from level 16, where
  "Remove cooldown" unlocks. The bundled build has Judgment at 14 and puts 9.9 % on it. The same build
  with Judgment at 16 and its third and fifth specializations, pressed first as in the guide's macro,
  puts 34.5 % on Judgment. At 20 with all three it puts 44.7 %, against 42 % in the KR logs.
* **The last two stigmas.** Within the build's 30 stigma points Noble Armor 15 (35 points) is out of
  reach. The optimizer fills the other two slots with Executing Blade (1 of the 12 recorded Templars
  equips it) and Comrade in Arms at level 1, a defensive stigma. Doom Shield, Shield of Protection or
  Battlefield Banner in their place cost 0.3–1.3 % of the modelled boss DPS. Banner's own effect
  ("Increases Attack proportional to Defense") gives no number and is left out. Shield of Protection's
  guaranteed Block feeds Fury's block buff, which the model counts at its recorded uptime whatever the
  stigmas.
* **Vicious Strike's and Shield Smite's MP specializations.** The bundled build presses Annihilate 6.3
  times a minute (recorded: 1.7), Punishment 3.7 (1.1) and Pummel 37 (12): its main skills 1.6 to 3.7
  times as often as the recorded Templars, as for every class ([The Cleric's heals and basic
  chain](#the-clerics-heals-and-basic-chain-02317)). That much pressing needs the MP.
* **Not modelled:** Shield Smite's "50% chance to trigger [Debilitating Smash]", Debilitating Smash's
  −25 % Defense (the guide notes that bosses have almost none; the model gives them none) and
  Annihilate's 5 % trigger on an immune target.

The canonical preset model version moves to 0.3.10, so a server re-seeds the comparison scopes from its
stored winners and the regenerated builds under the new kit.

### The Templar's MP from a recorded Templar (0.2.323)

The first Templar MP readings come from a level-27 Templar's diagnostic recording (19 October, MP up to
1,911): its MP record (`00 8d`) against its casts.

| | Recorded | Kit before | Kit now |
|---|---|---|---|
| Pummel | −119 a press (120 MP) | 120 MP (96 with its first specialization) | unchanged |
| Punishing Strike | −119 a press | no cost | Pummel's cost |
| A basic-chain step | +150 | +150 (the Gladiators' readings, 0.2.320) | unchanged |
| Regeneration in combat | +50 about every 7.5 s (6.7 a second); out of combat +250 a second | 6.7 a second (`BASE_MP_REGEN`, assumed) | unchanged: now measured |

Punishing Strike is Pummel's key pressed again while Pummel's chain is open, and the game charges it as
it charges Pummel. For the same reason Pummel cannot repeat while its chain is open, which the kit had
allowed: with Punishing Strike costing MP, the optimizer pressed 155 Pummels and no Punishing Strike in a
three-minute fight (19,520 modelled DPS), a rotation no player can press (16,914 once Pummel waits for its
chain). Pummel now needs its chain closed (`requires=("!pummel_chain",)`), as Earth's Retribution has since
[0.2.317](#the-clerics-heals-and-basic-chain-02317), and so does the Gladiator's Rending Blow, whose bundled
build already follows every Rending Blow with Smashing Blow and scores the same 13,063. Re-optimized under both rules (boss, two iterations), the bundled build models 19,418 DPS (20,293 with the free step) and the typical top build 15,572 (16,903): the gain grows from +20.1 % to +24.7 %, and the share overlap with the Korean dummy logs from 39 % to 43 % (Punishing Strike 12.9 % of the damage, Pummel 11.0 %). The canonical preset model version moves to 0.3.11.

### The Templar measured again, and its shields (0.2.355)

The log server now holds 970 boss fights by 72 global Templars from meters 0.2.320 to 0.2.354, against the 25
behind [0.2.315](#the-templar-from-the-log-servers-uploads-02315). Each fight counts once however many party
members uploaded it. They were measured by 0.2.315's rules: a press's gap to the same player's next press, up
to 1.5 s, plus the basic-chain steps woven after it.

* **The rules reproduce 0.2.315.** Measured the same way, the 15–17 October uploads behind 0.2.315 (26 fights,
  six Templars) give Pummel 0.614 s (0.2.315: 0.613), Punishing Strike 0.559 (0.557), Judgment 0.549 (0.549)
  and Shield Smite 0.349 (0.348). A woven step comes 0.102 s before the next skill (about 0.10), and the lone
  chain step takes 0.452 s (0.452).
* **The newer fights are slower because of who plays, not because of a patch.** Pooled, the newer fights read
  6–9 % slower (Pummel 0.664 s). One Templar made 41 % of the presses, and the players' own times run from
  0.57 to 0.96 s for Pummel. The one Templar recorded in both periods presses as fast as before (48
  newer fights: Pummel 0.584 s, Judgment 0.519), so nothing in the game slowed down. The fastest quarter of
  the players' own times (players with 10 or more timed presses of the skill) reproduces the kit's action
  times within 0.03 s:

| Skill | Templars | Fastest quarter | Median player | Pooled | `TIMING` |
|---|---:|---:|---:|---:|---:|
| Pummel | 65 | 0.64 | 0.69 | 0.69 | 0.63 |
| Punishing Strike | 64 | 0.57 | 0.60 | 0.63 | 0.57 |
| Judgment | 61 | 0.56 | 0.58 | 0.61 | 0.56 |
| Shield Smite | 61 | 0.35 | 0.36 | 0.37 | 0.34 |
| Warding Strike | 52 | 0.34 | 0.36 | 0.38 | 0.35 |
| Annihilate | 44 | 0.35 | 0.39 | 0.39 | 0.35 |
| Taunt | 27 | 0.60 | 0.66 | 0.67 | 0.62 |
| Debilitating Smash | 24 | 0.53 | 0.57 | 0.59 | 0.53 |
| Shield Rush | 26 | 0.31 | 0.36 | 0.35 | 0.32 |
| Doom Shield | 21 | 0.32 | 0.36 | 0.36 | 0.35 |
| Poach | 32 | 0.43 | 0.50 | 0.46 | 0.50 → 0.43 |

  Values are as `TIMING` gives them, at 0 % Combat Speed (`calibrate.kit_action_time`).
* **Poach is faster than the kit had it.** Its 0.50 came from 34 presses by four Templars (0.494 s). The same
  uploads now give 0.43, and so does the newer fights' fastest quarter. That quarter moves with how many
  presses a player needs (0.36–0.43; bootstrap 10–90 %: 0.36–0.44), but no reading reaches the old 0.50.
  `TIMING["poach"]` is now 0.43. The bundled Templar build never presses Poach, so its 19,418 DPS stands; the
  typical build's KR fidelity moves from 0.521 to 0.511. The canonical preset model version moves to 0.3.13.
* **More woven steps, rates kept.** The newer fights weave a basic step after Judgment 0.35 times a press
  (0.19 in 0.2.315) and after Shield Smite, Warding Strike and Annihilate 0.07 times (0.00–0.02). The kit
  keeps 0.2.315's rates, which come from the same fights as the action times that hold the steps' time.
* **The shields are their tooltips.** A Templar's shield arrives as a heal of its size, so the party HP
  feed's maximum HP measures it (newer and older fights together):
  * Poach's level-12 specialization, "10% Max HP Protective Shield": 10.0 % of the Templar's maximum HP
    (1,181 shields by 28 Templars; 80 % within 9.4–10.6 %, the spread being maximum HP changing under Noble
    Armor).
  * Doom Shield's "{4}% Max HP" (5): 5.0 % (1,101 shields by 38 Templars, effect 12070007).
  * Guarding Seal's "{0}% of Max HP": 26–34 % (582 shields by 52 Templars, by skill level: 21 % at level 1
    plus 1 % a level).
  * Nezekan's Shield's "{0}% of Max HP ... to the caster and nearby party members": a share of each
    recipient's own maximum HP, not the caster's. In one recorded fight three of its five shields were
    exactly 43.0 % of their recipient's maximum HP (the caster's 9,432 of 21,937) and two 46–47 %, by the
    recipients' last maximum readings.
  * Defiance's "Restores 20% HP on using [Defiance]": mostly 24–29 % of maximum HP (335 restores by 24
    Templars), with the healing increases the Templar carries.

  The survival and World PvP models still leave shields out; where they add them, the client data's
  percentages hold. A fifth of what the Templars were recorded healing was not HP at all
  ([Stamina and MP restores](#stamina-and-mp-restores-are-not-healing-02355)).

### Not pressing and dodging: a whole fight's DPS (0.2.363)

A kit's DPS is a rotation's: every second of the fight is spent pressing. Recorded boss fights are not. From the
log server's public PvE uploads with cast records (631 logs, 2,407 boss fights of a minute or more, meters
0.2.306 and later), each player's time was split by [0.2.317](#the-clerics-heals-and-basic-chain-02317)'s rules:
a press holds the time to the player's next press, up to 1.5 s (*pressing*); the dodges the rotation panel
counts hold their listed time (*dodging*); heal presses are the Cleric's heal share, already in its kit; the rest
of the fight is *idle* — walking, waiting out a mechanic, dead, or out of range.

| Class | Players | Pressing | Idle | Dodging | Heals | Not pressing + dodging |
|---|---:|---:|---:|---:|---:|---:|
| Assassin | 1,008 | 69.9 % | 30.1 % | 8.8 % | — | 39.0 % |
| Chanter | 2,151 | 69.6 % | 30.4 % | 9.6 % | 0.1 % | 40.0 % |
| Cleric | 1,825 | 72.3 % | 27.7 % | 5.7 % | 1.6 % | 33.3 % |
| Gladiator | 1,223 | 71.3 % | 28.7 % | 9.6 % | — | 38.2 % |
| Ranger | 866 | 73.1 % | 26.9 % | 6.3 % | — | 33.1 % |
| Sorcerer | 977 | 71.4 % | 28.6 % | 6.2 % | — | 34.8 % |
| Spiritmaster | 633 | 74.7 % | 25.3 % | 5.2 % | — | 30.5 % |
| Templar | 1,217 | 71.3 % | 28.7 % | 8.1 % | 0.3 % | 36.8 % |

Shares are of the fight's duration, averaged over the players of the class (a player counts once per fight;
the middle half of the players' idle shares runs from 16–21 % to 40–45 %). The last column is
`sim.engine.FIGHT_INACTIVE`.

The simulator's `whole_fight` setting stretches every action of a boss scenario by the class's share, the way
the heal share already does for the Cleric: an action's time becomes its own divided by
1 − heal share − inactive share. Fillers are pressed less, cooldown skills keep their cadence, so the whole
fight's DPS falls by less than the share itself (a Gladiator's or Sorcerer's by a quarter to a third). Results
and reports show it as **Whole fight** beside the rotation's DPS; the optimizer still ranks builds and
rotations by the rotation's DPS, which is what gear and priorities change. The training dummy never stretches
(nobody dodges a dummy), the share is capped at 60 %, and a kit whose skill ids name no class gets none. It is
an average: a player who never leaves the boss beats it, a fight with long mechanics falls below it.

### Shields in the survival models (0.2.363)

The World PvP survival and `assess` count a shield as the HP it absorbs. A damage press that shields carries its
share of maximum HP (`Action.absorb`: Doom Shield 5 % a cast, Poach's level-12 specialization 10 % a press),
summed over the rotation into `SimResult.absorb_share`; the defensive skills that deal no damage are
`kit.templar.defensive_absorb_share`: Guarding Seal (21 % at level 1 plus 1 % a level, once a 60 s cooldown, the
most it can give since it needs the Templar below half HP) and Nezekan's Shield (41 % at stigma level 1, 45 % at
5, once a 60 s cooldown, the caster's own share, only when equipped). The shares are the tooltips', which the
recordings measure ([the Templar measured again](#the-templar-measured-again-and-its-shields-02355)). Effective HP
becomes HP plus the shielded HP, both divided by the damage-taken ratio, so a shield counts for as much as the HP
it stands in for under the steady pressure the model assumes; a shield that lapses unspent (Nezekan's lasts 3 s)
would count for less, so the model is an upper bound for it. No other class has a shield modelled.

### Chain, variant and combo skills, and known catalog gaps

metabot's build-planner page exposes 35 skills per class. Several real skills
are **not** in that list: the game logs them under their own skill id, but
metabot only names them inside a parent skill's specialization text — a chain
(`Adds [X] Chain Skill`), an "on landing [X]" variant, or an unlisted basic-combo
step. A generic reading can only simulate what is in the catalog, and a
hand-written kit that models a parent skill directly used to *drop* that parent's
chain/variant entirely (the generic chain reader only fires for skills the kit
leaves to it). So these skills were invisible to the optimizer, which both
undervalued DPS and over-weighted the fillers that expanded to fill the idle
time the missing skills should have occupied.

Community level-45 training-dummy and raid parses (A2Parser captures) measure each
such skill's coefficient as a ratio to a modelled parent (non-crit damage per hit,
which cancels crit-rate and gear). The ratios drive the per-class knobs added in
0.2.256:

| Class | Added / fixed from parses | Measured ratio |
| --- | --- | --- |
| all | `Adds [X] Chain Skill` finishers (generic + kit `chain_frac`) | 1.5x base (was 0.60/0.85; measured 1.38–2.1) |
| Chanter | Piercing Strike (Dark Crush chain), Bursting Blow (Incandescent Blow variant) | 1.65x, 2.23x (1.52x and 1.19x a press, after 92 % and 90 % of the presses, from 14 recorded Chanters, 0.2.319) |
| Cleric | Divine Punishment (Judgment Thunder companion), Discharge coefficient | 1.09x, 1.5x |
| Assassin | Quick Slice basic combo (Swift + Breaking Slice); Savage Roar demoted to a cadenced upkeep skill | 0.67x, 0.76x |
| Templar | Vicious Strike combo (Decisive + Desperate Strike) | 1.20x, 1.54x (1.18x, 1.41x a press from five recorded Templars, 0.2.315) |

**Still flagged for a gear-matched capture** (measured ratios recorded in the kit
notes / `ASSUME` for when one is available, not yet modelled):

* **Templar** — modelled since 0.2.315: Punishing Strike is Pummel's chain press and
  Pummel's tooltip is the damage of three strikes ([The Templar from the log server's uploads](#the-templar-from-the-log-servers-uploads-02315)).
  Since 0.2.320 a basic step restores 150 MP, measured for a Templar since 0.2.323, and Punishing
  Strike costs Pummel's MP ([The Templar's MP from a recorded Templar](#the-templars-mp-from-a-recorded-templar-02323)).
* **Assassin** — Savage Smash (~6%, 3.3x Quick Slice) and Savage Back Kick (~6%,
  1.45x), and Heart Gore's cadence (under-cast vs parses).
* **Spiritmaster** — the Spirits' cadence is measured per summon from two
  players' boss fights (0.2.309). The KR logs (a dummy, higher levels) show far
  larger Spirit basic-attack and Ancient Spirit shares, and the model presses
  Dimensional Control at an attentive player's rate.
* **Cleric** — since 0.2.310 the Condemnation crits come from Earth Punishment
  (see *The Cleric's Condemnation build*), and the optimizer suggests the build
  the guides and five of the 13 server-log Clerics play; the other eight lean on
  Judgment Thunder (27 % of the server-log Clerics' damage with Divine
  Punishment, close to the model's 30 %). Since 0.2.317 its heals take their
  recorded share of a boss fight (see *The Cleric's heals and basic chain*).
* **Sorcerer** — Burst / Pyroclasm / Cold Wave are partly covered by the Flame
  Arrow chain multipliers; a dedicated capture would refine them.
* **Gladiator** — the MP economy is measured since 0.2.319 from two recording
  Gladiators' readings: Rending Blow and Smashing Blow cost the same, Overhead Slam
  and Upward Strike restore 50 a press and a basic step 180 with its specialization
  (150 without; [The Gladiator and the
  Chanter from the log server's uploads](#the-gladiator-and-the-chanter-from-the-log-servers-uploads-02319)).
* DoT ticks already modelled as their parent skill (Debilitating Mark, Chain of
  Torment, Poison) and consumable **theostone** procs are intentionally not
  class-skill damage.

As always this is a diagnostic, not a target: the honest path for any single
character is calibrating against that player's own captures.

### The Assassin from the log server's uploads (0.2.368)

One global Assassin's ten recordings on the log server hold 51 boss fights, 78.8 minutes of boss time, 39 of
them kills (Ultimate Berk, Black Smoke Murute, Red Spark Ignus, Kromede's Desire, Neglected Gadioton, Enhanced
Harcon and Zikel's Apparition the most). The player reported the kit's suggestions and its estimate as wrong,
and they were: the kit had the class at 55,077 boss DPS with Heart Gore at 7.7 % of the damage, where the
recordings pool to 53,852 DPS with Heart Gore at 28.8 %, and it knew nothing of what makes that rotation work.
Each fight counts once however many party members uploaded it; a press is a cluster of the skill's hits less
than 0.3 s apart (the cast records hold every key press, held keys included, and are no use for cadence).

**What the recordings show.**

* **Crits.** 68 % of the hits crit and 77 % of the damage, but not evenly: 50 % of the hits outside a stagger
  and 89–98 % inside one, for every skill alike (Heart Gore 96 %, Ambush 96 %, Insignia Explosion 89 %,
  Exploit Weakness 98 %; Flash Slice, used off the stagger, 50 %). A staggered boss takes critical hits. The
  engine now lands every hit inside a stagger window as a crit, for every class (`Target.stagger_crit`); the
  boss scenario's three 8 s windows are 13 % of its 180 s.
* **Heart Gore** is 28.8 % of the damage, 5,403 hits. Inside an Illusive Clone window its presses come 0.56 s
  apart (median; q1 0.50, at the player's 31 % Combat Speed), outside 1.99 s (q1 0.61, q3 5.25, its cooldown
  being 5 s): its Lv 16 option resets the cooldown on a crit, and Illusive Clone removes it. The kit presses it
  again after `heart_gore_recast` (0.73 s at 0 % Combat Speed) when it is reset, and otherwise waits the
  expected time, a crit's share of the recast and the rest of the cooldown, so the stat weights stay smooth.
  Heart Gore crit as often as the other skills, so the Lv 8 "+20 % Critical Hit when less targets hit" either
  was not taken or does not show on a boss; the kit keeps the tooltip. *Since [0.2.383](#illusive-clones-echo-of-a-fifth-02383):
  a seventh of this damage is Illusive Clone's echoes of a fifth, recorded under Heart Gore's id; without them Heart
  Gore is 24.0 % of the same Assassin's damage, where it reads 27.9 % with them.*
* **Illusive Clone**: 99 windows, 18.0 s long (median; its Lv 20 duration is 20 s), starting 46 s apart (q1 40,
  q3 52) against its 90 s cooldown less the player's 11.1 % Cooldown Reduction, 80 s. The clone's own hits
  ("Illusive Clone", 2,005 of them, 4.2 % of the damage) are 7 % of the damage dealt inside its window in
  every window (median 0.07, q1 0.06, q3 0.07), where the tooltip says 20 %: the kit echoes the measured 7 %
  (`clone_echo`). Its Lv 20 "50 % chance to deal extra damage on Critical Hit" is the Clone Attack hits, 0.8 %
  of the damage inside the window (`clone_attack_echo`). *Since [0.2.383](#illusive-clones-echo-of-a-fifth-02383):
  the tooltip's 20 % is the echo of a fifth of every active skill's hit, which the recordings credit to each skill;
  the kit deals it as the clone's, and the clone's own hits stay `clone_echo` (0.072 of the damage besides the
  clone's).* *Corrected in [0.2.387](#the-28-october-patch-illusive-clone-60-s-heightened-sixth-sense-and-base-hp-02387):
  the global patch of 28 October 2026 cut the cooldown to 60 s, and this Assassin's uploads begin on 28 October, so the
  windows came 46 s apart against 60 s less 11.1 %, 53 s, not 80 s; the bundled data had kept the 90 s.*
* **Why the clone comes back every 46 s: Storm Rampage.** Usable only on a staggered boss, it landed 26.7 hits
  a cast (59 casts, a 3.7 s train, 99 % crits) with its Lv 12 *Multi-Hit on hit*, and its Lv 16 option takes
  *−1 s all skill cooldowns on hit*: 27 s off every cooldown per stagger. Fights held 0, 1, 2 or 3 casts (17,
  15, 13 and 6 fights); a second cast came 12 s after the first, never inside the same stagger. Each hit is
  0.22 of a Heart Gore hit where the tooltip's value stands at 0.69 of one (the other skills' hits match their
  tooltips: Ambush 1.11 against 1.19 recorded, Triniel's Dagger 2.19 against 2.2, Savage Roar 0.68 against
  0.65, Determination 0.34 against 0.31), so the kit lands each hit at 0.32 of the tooltip (`storm_rampage_hit`),
  13.4 hits a cast and twice that with Multi-Hit, once a stagger. Its damage is 1.8 % of the recorded total;
  its cooldown pull is the point. The same pull shows on Triniel's Dagger (presses 37.4 s apart against its
  40 s) and Savage Fang (47.9 s against 53.4 s). *Since [0.2.380](#storm-rampage-and-flame-scattershot-from-the-recordings-02380):
  the hits of a fifth that doubled the count are Illusive Clone's, on every active skill; Storm Rampage lands 19 hits a
  stagger at 0.16 of the tooltip.* *Corrected in [0.2.387](#the-28-october-patch-illusive-clone-60-s-heightened-sixth-sense-and-base-hp-02387):
  against the 53 s the clone's cooldown was in these fights (60 s since 28 October, less 11.1 %), it came back about
  7 s early in the median, not 34 s, so Storm Rampage's pull (with Triniel's Dagger's tenth) accounts for far less
  than this section put on it; a pull takes at most what is left of the cooldown when it lands.*
* **Triniel's Dagger Lv 10** takes a tenth off every cooldown on hit (`Sim.reduce_cds_by_share`), **Swift
  Contract Lv 10 and 15** raise Rear Smite and Assault Stance by half for its duration; the player ranks
  Illusive Clone 20, Triniel's Dagger 10, Swift Contract 15 and Savage Fang 15 in that order, and the stigma
  search now agrees with the first three (below).
* **Savage Roar's chain.** The chain records open Savage Back Kick after Savage Roar (567 chains) and Savage
  Smash after the Back Kick (548); a Savage Fang opens nothing. Per Roar press (505): 3.65 Back Kick hits at
  0.30 of a Roar hit and 1.58 Smash hits at 0.71, together 1.10 and 1.12 times the Roar's damage, the Back Kick
  0.40 s after the Roar's hit, the Smash 0.79 s after that and the next skill 0.34 s later. The Roar is pressed
  once per 8 s of boss time, in bursts 2.3 s apart. The kit's Roar carries both steps and their time (1.5 s at
  0 % Combat Speed on top of the Roar's 0.63) on an 8 s cadence (`roar_chain`, `savage_roar_cadence`); the
  chain the kit had after Savage Fang is gone.
* **Exploit Weakness's clones**: 4,249 hits named after the passive, 2.5 % of the damage, in bursts of one to
  four (mean 1.55), each 0.11 of a Heart Gore hit, as its tooltip says (a {4} % chance on a crit, once a
  second, "up to 5 clones" each dealing {5}); 3,091 of them inside Illusive Clone windows, whose Lv 15 option
  raises the passive by half. The kit procs them on crits (`exploit_clone_hits`).
* **Determination**: 14 hits a minute at 0.31 of a Heart Gore hit, 1.7 %. **Insignia Explosion**: 851 presses
  3.5 s apart (its 10 s cooldown less 3 s at Lv 16, less 1 s per Quick Slice hit at Quick Slice's Lv 12, less
  the stagger pulls), 1.84 hits a press, 20.8 % of the damage, each hit 2.49 of a Heart Gore hit against 3.04
  for five Insignia stacks.

**What the kit makes of it now.** The same character imported and scored as the app scores it (its levels,
the best legal specializations for them, an optimized rotation), against the recordings:

| | Recorded (51 fights) | Model (the character as it is) |
|---|---|---|
| Boss DPS | 53,852 pooled; 56,967 the median fight; the best pulls 78,000–83,000 | 85,168 (the rotation) |
| Critical hits | 50 % of the hits outside a stagger, 89–98 % inside | 46.5 % chance; every hit in a stagger |
| Heart Gore | 28.8 % | 25.1 % |
| Insignia Explosion | 20.8 % | 16.2 % |
| Quick, Swift and Breaking Slice | 17.9 % | 12.5 % |
| Savage Roar with Savage Back Kick and Savage Smash | 6.5 % | 5.4 % |
| Illusive Clone (and its Clone Attack) | 4.2 % (1.1 %) | 3.4 % (0.4 %) |
| Ambush | 3.9 % | 4.0 % |
| Ambush Stance | 3.4 % | 5.8 % |
| Exploit Weakness's clones | 2.5 % | 0.9 % |
| Triniel's Dagger | 2.0 % | 3.1 % |
| Storm Rampage | 1.8 % | 3.7 % |
| Determination | 1.7 % | 3.1 % |
| Flash Slice | 1.4 % | 2.2 % |
| Savage Fang | 1.2 % | 1.4 % |
| Shadowstrike | 1.0 % | 1.7 % |
| Whirlwind Slice, Infiltrate's Dark Strike | not pressed | 3.9 %, 2.8 % |

*Corrected in [0.2.383](#illusive-clones-echo-of-a-fifth-02383): each active skill's recorded share above holds
Illusive Clone's echoes of a fifth, a tenth to a seventh of the skill's damage. Counted as the clone's, the same
Assassin's fights read Heart Gore 24.0 %, Insignia Explosion 17.9 %, the basic chain 15.8 % and Illusive Clone 13.6 %;
the table there corrects every row and gives the model with the echo.*

Before 0.2.368 the same character read 55,077 DPS with Heart Gore at 7.7 %, Illusive Clone, Storm Rampage,
the Savage Roar chain, Exploit Weakness's clones and Determination absent, and a crit chance of 46.5 % on
every hit.

The model's rotation is a 180 s boss fight pressed without pause; the recorded fights are 93 s long on average
with the class's recorded share of not pressing and dodging. The optimizer's build for the same character reads
94,340 DPS for the rotation (+10.8 % over the character as it is) and 65,380 whole fight; the recordings' pooled
53,852 sits 18 % under that whole-fight figure, and the player's best pulls, 78,000–83,000 DPS with two short
ones above 120,000, near the rotation's.

**The suggestions.** Heart Gore's Lv 8, 12 and 16 options, Storm Rampage's Lv 12 and 16 and Shadow Fall's
Lv 8 cooldown option are now chosen by the model on its own, as the player suggested. The player's other picks
(Defiance's Lv 8 options, Flash Slice's second use and range, Infiltrate's Stamina and range) change nothing the
model simulates, so they show as *either*: since 0.2.368 a specialization is marked recommended only when the
build simulates less damage without it (`kit.specialties.free_marks`). The stigma search stopped at level 15
and, for a character with more than 75 stigma points, found no pattern that spent them and left the seed in
place: the player saw 30 of 268 points spent on the least-picked stigmas. It now reaches level 20
(`opt.pipeline.stigma_patterns`) and, for this character's 168 points, spends them on Illusive Clone 16, Swift Contract 20, Triniel's Dagger 10 and Savage Fang 15 (the player runs 20, 15, 12 and 15; the model values Illusive Clone's last four levels, 2.5 s of duration and the 0.8 % Clone Attack, below Swift Contract's Lv 20 Combat Speed). *Since [0.2.383](#illusive-clones-echo-of-a-fifth-02383) the echo doubles what the clone is worth, and its levels 16 to 20 add twice what the same points add to Savage Fang, so the search keeps it at 20, with Swift Contract 20.*

### The stagger skills from the recordings (0.2.379)

Every class has a skill usable only on a staggered boss, with no cooldown: the Gladiator's Sword Aura Rampage, the
Templar's Flash Rampage, the Ranger's Arrow Scattershot, the Spiritmaster's Rapid Scattershot, the Cleric's Lightning
Strike Scattershot and the Chanter's Gust Rampage, besides the Sorcerer's Flame Scattershot and the Assassin's Storm
Rampage. The generic reading takes a damage skill with no cooldown for a filler, and the class kits leave the generic
fillers out (`kit.common.fallback_to_generic`), so none of the six was simulated, and the optimizer could not value
their Lv 16 option, *−1 s all skill cooldowns on hit*. They are measured from the diagnostic captures, whose
break-gauge readings place each stagger, and from the archived log-server uploads, which carry each player's official
profile (skill levels and Attack). A fight counts once however many party members uploaded it, and so does each
player's train of hits in it.

**What the recordings show.**

* **A press is four hits, and a stagger one train of presses.** The cast records show one record a press (two for the
  Templar's), its four hits 0.15 s apart, and the next press 0.50–0.63 s later (the median for
  each class). A press cut short by the next one, or by the end of the stagger, lands fewer: 3.4–4.0 hits a press
  (the Spiritmaster's one capture misses most of its hits). The gauge's breaks last 5.1–5.7 s. The players press the
  skill from 1.1–2.5 s into a break (the median for each class), once their opening skills are out, back to back until
  the gauge refills (the last hit within 0.15 s of the refill). The press under way when it refills still lands its
  hits, at about half (no longer critical). Of the 59 breaks in the captures with a player of these classes who pressed
  the skill in the fight, 55 had it pressed.
* **No Multi-Hit.** Every hit of the Assassins who took Storm Rampage's Lv 12 *Multi-Hit on hit* carries a small
  extra hit, about a fifth of a hit; 2 of the six classes' 5,387 hits in their trains are that small, so no recorded
  player took it. The kits model the option from its text: every hit a Multi-Hit (+12.5 % in the damage model).
  *Corrected in [0.2.380](#storm-rampage-and-flame-scattershot-from-the-recordings-02380): the hits of a fifth are
  Illusive Clone's, a Multi-Hit's extra hits are inside the hit's own record, and players of four of these classes took
  the option.*
* **Each hit's share of the tooltip.** The method of the [Gladiator and Chanter calibration](#the-gladiator-and-the-chanter-from-the-log-servers-uploads-02319):
  a plain critical hit of the stagger skill against one of the same player's, from the same side of the same boss,
  set against the two skills' tooltips at the player's own levels and Attack. The reference is the skill each kit is
  calibrated against, dealt at its own tooltip: an Overhead Slam press, a plain Vicious Strike, Snipe, Cold Shock,
  Earth's Retribution, and an Incandescent Blow or Onslaught press. The share solved for is the one with which the
  damage model, adding its per-hit additions (PvE and Boss Attack, Penetration, Critical Attack; 17–41 % of a stagger
  hit here), reproduces the recorded ratio. A Pummel strike measured the same way against a plain Vicious Strike comes
  to 0.34 of Pummel's tooltip, the third its three strikes imply. Each class's value weights its (player, side) pairs by
  the smaller of the two hit counts. Pooled over 15 players a hit is 0.23 of the tooltip; the tooltip split evenly over
  a press's four hits, as the generic reading deals it, would be 0.25. The players with a profile are few (one to five a
  class), and the reference skills differ among themselves by about a fifth, so the per-class shares are rough.
* **Woven steps.** 0.1–0.7 basic-chain steps come inside or right after a train (the Gladiator's 2.3). The kits count
  them as steps woven after it ([woven basic attacks](#woven-basic-attacks-02309)), all but the Cleric's, which weaves
  nothing.

**What the kits do now.** Each class kit has the skill as one action a stagger (`kit.common.add_stagger_skill`): the
recorded hits a stagger, each the measured share of the tooltip, over the hits' recorded time at the typical build's
Combat Speed (`calibrate.kit_action_time`). It is usable only in a stagger window and comes back only after the
window's 8 s, whatever cooldowns its own hits or other skills take off; it is first in each kit's priority. Its options
act as their texts say: *Multi-Hit on hit* makes every hit a Multi-Hit, *−1 s all skill cooldowns on hit* takes a
second off every other cooldown at each hit, and *Restores 120 MP* restores it a press (a hit for the Templar's and the
Ranger's, whose text adds "on hit"). The shield and the mobile option change nothing the model simulates, so they show
as *either*. The extra hits of a Multi-Hit take no second off: nothing recorded says whether they would (they are
inside the hit's own record, [0.2.380](#storm-rampage-and-flame-scattershot-from-the-recordings-02380)).

| Class | Skill | Players (staggers) | Hits a stagger | Time a hit | `TIMING` | A hit, of the tooltip (reference; players) | Damage share, recorded / model |
|---|---|---:|---:|---:|---:|---|---:|
| Gladiator | Sword Aura Rampage | 7 (39) | 14.3 | 0.174 s | 2.66 | 0.22 (Overhead Slam; 1) | 3.4 % / 2.4 % |
| Templar | Flash Rampage | 3 (36) | 21.2 | 0.143 s | 3.25 | 0.27 (Vicious Strike; 1) | 5.5 % / 4.9 % |
| Ranger | Arrow Scattershot | 4 (25) | 18.2 | 0.128 s | 2.49 | 0.16 (Snipe; 2) | 3.1 % / 2.2 % |
| Spiritmaster | Rapid Scattershot | 6 (46) | 16.5 | 0.154 s | 2.72 | 0.23 (Cold Shock; 5) | 3.8 % / 2.4 % |
| Cleric | Lightning Strike Scattershot | 13 (80) | 22.8 | 0.147 s | 3.59 | 0.26 (Earth's Retribution; 2) | 6.4 % / 6.6 % |
| Chanter | Gust Rampage | 11 (50) | 19.5 | 0.147 s | 3.07 | 0.21 (Incandescent Blow, Onslaught; 4) | 4.2 % / 3.4 % |

*Time a hit* is the mean gap between the train's hits, which the kit's action takes as many times as it has hits
(`TIMING`, seconds at 0 % Combat Speed). The recorded share is the skill's share of its users' damage on the
staggered boss in the fights they pressed it; the model's is the typical build's with the skill at the recorded
players' median level (5, 14, 12, 14, 12 and 13, rounded down) and no option, in the 180 s boss scenario under the
kit's own priority. The Gladiator's players pressed it in 10 of their 13 breaks in the captures, the Templar's in 13 of 14, the
other classes' in every one (no Ranger made a capture). The model presses it in each of the boss scenario's three
windows.

**The cooldown effect.** With the skill at 16 and Multi-Hit, its cooldown effect raises the typical builds' boss DPS
by 1.9–6.4 % under their kits' own priority (Chanter 1.9, Spiritmaster 2.5, Ranger 2.7, Cleric 2.8, Templar 5.8,
Gladiator 6.4 %). Each class's effect is a [linked-effects](#supporting-effects-that-act-on-each-others-cooldowns-02376)
group of its own, and the search now takes it: a typical Gladiator with Sword Aura Rampage at 16, holding its shield
and mobile options, moves to its MP option and the cooldown effect, 6.4 % above. Where MP holds a class back (the
Chanter's Incandescent Blow, the Templar's Pummel) the MP option can be worth more than Multi-Hit.

**Not changed then.** Storm Rampage and Flame Scattershot kept their models. Measured the same way against Heart Gore,
the five recorded Assassins' Storm Rampage hits came to 0.15–0.24 of the tooltip, where the kit had 0.32
([0.2.368](#the-assassin-from-the-log-servers-uploads-02368)). The Sorcerer kit pressed Flame Scattershot through a
stagger, 44 hits a window under its own priority, where the recorded Sorcerers land 23.3 (10 players, 40 staggers).
Both are modelled as the six since 0.2.380 ([below](#storm-rampage-and-flame-scattershot-from-the-recordings-02380)).

### Storm Rampage and Flame Scattershot from the recordings (0.2.380)

0.2.379 left the Assassin's Storm Rampage and the Sorcerer's Flame Scattershot on their own models, and both
overvalued the skill and its Lv 16 option, *−1 s all skill cooldowns on hit*. The Sorcerer kit had Flame Scattershot
as a 0.59 s press of four hits with no limit in a stagger: under its own priority it pressed it 11 times a window, 44
hits, and its option would take a second off every cooldown at each of them. The Assassin kit landed 13.4 hits a stagger
at 0.32 of the tooltip and doubled them with the Lv 12 *Multi-Hit on hit*, the option counting the doubled hits too.
Both are now measured as the six were, from the same archive (the captures' break-gauge windows and cast records, the
uploads' official profiles), each fight, and each player's train in it, counted once.

**What the recordings show.**

* **Hits a stagger.** The recorded Sorcerers (10 players, 40 staggers) land 23.3 hits a stagger, 0.148 s apart on
  average: a cast record, one a press, every 0.644 s (the median), 3.8 hits each. The Assassins (6 players, 95
  staggers) land 19.0, 0.182 s apart. One of them, with 56 of the staggers, lands one hit a cast record, two records
  about every half second, 14.2 hits a stagger; the others about four a record, 18–31 a stagger. The trains start
  1.2 s and 1.4 s into the breaks (the median), which last 5.1–5.7 s, and run to the refill.
* **The hits of a fifth are Illusive Clone's.** Inside an Illusive Clone window every hit of an Assassin's active
  skills is followed by a hit of 0.20 of it, under the skill's own id: about half of the plain critical hits of Heart
  Gore, Quick, Swift and Breaking Slice, Insignia Explosion and Storm Rampage inside the windows are that size (42–55 %,
  both captured Assassins), and almost none outside them; the passives' hits (Exploit Weakness, Ambush Stance,
  Determination, Poison) never are. 0.20 is the clone's tooltip share. A Storm Rampage train has them on every hit when
  it lies in a clone window and on none when it does not. 0.2.368 counted them as Storm Rampage hits (26.7 a cast,
  halved to 13.4 for Multi-Hit), and 0.2.379 took them for the Lv 12 Multi-Hit. Every count and ratio below leaves
  them out. In the clone's windows they are 10–12 % of the damage, besides the clone's own hits (7.5–7.9 %, Clone Attack
  included), which are all the kit's clone echoes (`clone_echo`, `clone_attack_echo`); the echo of a fifth is not
  modelled yet. *Since [0.2.383](#illusive-clones-echo-of-a-fifth-02383) it is: one echo to every active skill's hit,
  the Savage Roar chain's too, 14 % of the damage in the windows, and the clone's own hits and Clone Attack 6.5–6.9 %.*
* **A Multi-Hit is inside the hit's record.** The game sends a Multi-Hit's extra hits (one to four) inside the hit's
  own record, each a tenth of its total, and the a2log exports keep the total as one hit. The raw skill id names the
  options a hit was dealt with (`meter.a2parser.lookup.decode_spec_flags`): both captured Assassins, two of the three
  captured Sorcerers and players of four of the six other classes (Gladiator, Ranger, Cleric, Chanter) took the stagger
  skill's Lv 12 *Multi-Hit on hit*, and every hit of theirs carries four extra hits. Against the same player's hits of
  the same skill without a Multi-Hit, on the same boss and side, within 3 s (the same buffs), a hit with one, two,
  three or four extra hits is 1.05, 1.10, 1.16 and 1.20 times as large, critical or not (1,217 hits of 15–23 skills in
  eight captures): about 5 % an extra hit. *Multi-Hit on hit* is worth 20 % a hit, where the damage model gives a
  certain Multi-Hit 12.5 %. *Since [0.2.382](#multi-hit-from-the-recordings-02382) the damage model gives every certain
  Multi-Hit the 20 %.*
* **Each hit's share of the tooltip,** measured as 0.2.379 did, the clone's echoes left out of both skills: Storm
  Rampage against Heart Gore 0.16 (5 players, 0.11–0.17); compared inside the same staggers (the same buffs), the hits
  of the player with the most staggers come to 0.19. Flame Scattershot against Blaze 0.21 and against Firestorm's first
  fireball (a fifth of its tooltip; the others grow with its Lv 16 option) 0.20, together 0.21 (7 players, 0.13–0.38,
  the median 0.15); the Sorcerers' sides are pooled, their hits on each side of a boss being few. Flame Arrow, whose
  first step the kit deals at its tooltip, would give 0.26. The per-hit additions are 16–54 % of a stagger hit here.
  With the clone's echoes in, the Assassins' shares read 0.15–0.38 (0.27). A player with Multi-Hit on the stagger
  skill and not on the reference reads a fifth high; the Assassin with most of the weight has it on both.
* **Woven steps.** The Sorcerers press 0.33 basic-chain steps inside or right after a train (0.15 a press in the kit
  before), the Assassins 2.24 (half of the trains none).

**What the kits do now.** Both kits have the skill as the other six have it (`kit.common.add_stagger_skill`): one
action a stagger, first in the priority, the recorded hits over their recorded time, each hit the measured share.
Flame Scattershot's hits are Fire, as before (`element`). Its MP option restores 120 MP a press for the Sorcerer and a
hit for the Assassin, whose text adds "on hit".

| Class | Skill | Players (staggers) | Hits a stagger | Time a hit | `TIMING` | A hit, of the tooltip (reference; players) | Damage share, recorded / model |
|---|---|---:|---:|---:|---:|---|---:|
| Assassin | Storm Rampage | 6 (95) | 19.0 | 0.182 s | 3.71 | 0.16 (Heart Gore; 5) | 2.6 % / 3.3 % |
| Sorcerer | Flame Scattershot | 10 (40) | 23.3 | 0.148 s | 3.69 | 0.21 (Blaze, Firestorm; 7) | 3.9 % / 3.3 % |

The columns are as in 0.2.379's table; the recorded players' median level is 16 and 14. Before, the Sorcerer kit
pressed Flame Scattershot 33 times in the boss scenario's three windows (132 hits, 6.8 % of the damage) and the
Assassin kit's Storm Rampage was 3.9 % (13 hits a stagger at 0.32 of the tooltip). The bundled builds are not
regenerated: the Sorcerer's, replayed in the boss scenario, reads 21,641 DPS where it read 22,199 (69 Flame Scattershot
hits where it had 120), and the Assassin's has no Storm Rampage in its priority.

**Multi-Hit on every class's stagger skill.** The helper is shared, so every class's *Multi-Hit on hit* now adds the
measured 20 % to each hit (`kit.common.MULTI_HIT_ON_HIT`; since 0.2.382 the damage model's
`model.stats.MULTI_HIT_ON_HIT`), where 0.2.379 gave the six 12.5 %; Storm Rampage's no
longer doubles its hits. With the skill at 16 it adds 0.5–1.4 % to the typical builds' boss DPS (0.3–0.8 % before for
the six, 4.5 % for the Assassin's doubled hits), and the MP option still beats it for the Chanter (+3.8 %) and the
Templar (+1.8 %). Its extra hits take no second off: they are inside the hit's record, and *on hit* counts records.

**The cooldown effect.** With the skill at 16 and Multi-Hit, the Lv 16 option takes 23 s off every cooldown each
stagger for the Sorcerer and 19 s for the Assassin, and raises the typical builds' boss DPS by 5.8 % and 2.5 % under
the kits' own priority. The Assassin's old model took 27 s a stagger (2.9 %); the Sorcerer's a second at each hit of
as many presses as its priority left room for, 40 hits in the boss scenario's three windows once the option brought
the other skills back sooner (6.6 %). The six others' are unchanged within 0.1 point. Each is a
[linked-effects](#supporting-effects-that-act-on-each-others-cooldowns-02376) group of its own, and the search takes it.

**Still open.** Illusive Clone's echo of a fifth (10–12 % of the damage in its windows, which the kit leaves out;
modelled since [0.2.383](#illusive-clones-echo-of-a-fifth-02383), and 14 % measured again).
*Multi-Hit on hit* on other skills (Heart Gore, Blaze, Hellfire and the rest) and the Multi-Hit chance stay at the
damage model's 12.5 %. The six classes' shares from 0.2.379 include players who took Multi-Hit on the stagger skill,
whose hits read a fifth high where the reference skill has none; the uploads keep only a skill's family, so a profiled
player's options are unknown. *Measured in [0.2.382](#multi-hit-from-the-recordings-02382): every certain Multi-Hit
is worth the 20 % in the damage model, and one from the Multi-Hit chance 11 %.*

### Multi-Hit from the recordings (0.2.382)

0.2.380 measured what a Multi-Hit adds and gave the stagger skills' *Multi-Hit on hit* the measured 20 % through a
factor of their own. Every other certain Multi-Hit (*Multi-Hit on hit* on Heart Gore, Blaze, Drill Dart, Condemnation
and the rest; *lands as Multi-Hit* on Hellfire, Deadshot, Ankle Slice and the rest) and the Multi-Hit chance stayed at
the community calculators' 12.5 % a Multi-Hit (documented as up to four extra hits worth 10 % each), which is what one
to four extra hits at 5 % each would give if every count were as likely. The eight fight captures of the diagnostics
archive, replayed through the meter (`meter.a2parser.engine.MeterEngine`, each with its summary's `server_port`), give
every hit's extra hits (`multi_hit_count`, `multi_hit_damage`) and the options it was dealt with (the raw skill id,
`meter.a2parser.lookup.decode_spec_flags`); their cast records give each player's buffs.

**What the recordings show.**

* **The size of a Multi-Hit.** Each extra hit is a tenth of the record's total, every one of them to the damage point.
  Against the same player's hits of the same skill without a Multi-Hit, on the same boss, from the same side and with
  the same hit flags (critical, Double, Perfect and the rest), at least two of them within 1.5 s, a hit with one, two,
  three or four extra hits is 1.05, 1.11, 1.16 and 1.21 times as large (2,340 hits); with any one within 3 s, 1.05,
  1.11, 1.16 and 1.22 (6,447 hits of 94 skills). The same comparison of hits without a Multi-Hit against each other
  reads 1.000, and critical hits read as the others, as in 0.2.380's 1.05, 1.10, 1.16 and 1.20: about 5 % an extra
  hit. A certain Multi-Hit lands four: 4,336 of the 4,391 hits dealt with *Multi-Hit on hit* or *lands as Multi-Hit*.
  So do the options two kits did not read as a certain Multi-Hit: Drill Dart's *Multi-Hit on hit* on 190 of 193 hits
  (the Ranger kit gave it +50 % Multi-Hit chance), Incandescent Blow's *lands as Multi-Hit* on 147 of 148 and on 77 of
  77 of its chain skill Bursting Blow's, Rushing Smash's on 15 of 15, Heat Wave Blow's on 7 of 7 and Wave Blow's
  *Multi-Hit on hit* on 44 of 44 (the Chanter kit read none of them).
* **How many extra hits the Multi-Hit chance lands.** The hits of skills whose options include no Multi-Hit, outside
  the buffs below: one, two, three or four extra hits 41.6, 23.9, 13.6 and 20.9 % of the time (9,122 Multi-Hits in
  35,634 hits), 2.14 on average; the dungeon captures alone, where every party member's casts are in view, 42.0,
  24.0, 13.7 and 20.3 %. How often a player multi-hits (0.18–0.33 of their pressed hits for most) does not move it:
  2.08–2.19 extra hits on average from the lowest band to the highest but three players' 2.61. The *+50 % Multi-Hit
  on hit* options raise the share of hits with a Multi-Hit from 0.26 to 0.79 (1,668 hits) and land the same counts
  (38.8, 24.2, 15.8 and 21.2 %). With the measured sizes a Multi-Hit from the chance adds 11.2 % (10.8 % with
  0.2.380's sizes, 10.7 % at 5 % an extra hit), not 12.5 %.
* **Zikel's Blessing and Bow of Blessing make every Multi-Hit whole.** While the Gladiator's Zikel's Blessing with its
  Lv 15 *+50 % Multi-Hit chance* or the Ranger's Bow of Blessing with its Lv 5 *+50 % Multi-Hit Chance for duration*
  lasts, the caster multi-hits 0.46 more often than outside it (0.31–0.56 by player), and 915 of the 916 Multi-Hits in
  them land four extra hits (Zikel's Blessing in two captures, Bow of Blessing in three). A stigma's cast names how
  many of its options its level has opened (Zikel's Blessing at 15–19 casts as 11250030, Bow of Blessing at 10–14 as
  14220020), as the kits take it (a stigma's options open with its level): Zikel's Blessing cast below 15 leaves the
  Multi-Hits as they are (0.28 of 1,783 hits, one to four extra hits), at 15 and up 241 of 241 land four. Battlefield
  Banner's *+10 % Multi-Hit Chance* shows too few hits to tell (seven Multi-Hits in its windows, one of four).
* **What multi-hits.** Pressed skills, their chain steps, the basic chain, damaging stigmas and the summons' attacks.
  Damage over time never does (0 of 14,675 ticks), nor do passives' hits (5 of 11,861, the Cleric's Empyrean Lord's
  Grace aside at 26 %), theostones (2 of 1,751), or Illusive Clone's echoes and the auras among the stigmas (Noble
  Aura, Supporting Fire). Chain steps take their first skill's options: Swift and Breaking Slice with Quick Slice's
  *+50 % Multi-Hit* multi-hit on 0.80–0.83 of their hits, Resonance and Bolt Crush with Onslaught's on 0.78–0.81.

**What the model does now.** `model.damage.expected_hit` values a certain Multi-Hit (the `"multi"` tag, which every kit
gives *Multi-Hit on hit* and *lands as Multi-Hit*) at the four extra hits, +20 % with no Multi-Hit chance on top
(`model.stats.MULTI_HIT_ON_HIT`, moved from `kit.common`), and a Multi-Hit from the chance at 11 %
(`MULTIHIT_BONUS`, was 12.5 %); the *+50 % Multi-Hit* options add 0.5 to the chance as before. The stagger skills'
*Multi-Hit on hit* (`kit.common.add_stagger_skill`) needs no factor of its own. Drill Dart's *Multi-Hit on hit* is now a
certain Multi-Hit, and the Chanter kit reads its options: *lands as Multi-Hit* on Incandescent Blow (and the Bursting
Blow it folds in), Rushing Smash and Heat Wave Blow, *Multi-Hit on hit* on Wave Blow and *+50 % Multi-Hit* on Tremor
Crush. Zikel's Blessing from Lv 15 and Bow of Blessing from Lv 5 add 0.5 to the chance for the buff's own duration
(10 s and 0.5 s a level: 17 s at 15, 20 s at 20; the kits keep 20 s for the buffs' other stats) and value every
Multi-Hit in it at the four (`MULTIHIT_FULL`); neither option was modelled before. Battlefield Banner keeps its +10 % at
11 % a Multi-Hit. Every direct hit still takes the chance, the passives', theostones' and echoes' that never multi-hit
too: 0.6 % of their damage at the typical builds' 5.5 % Multi-Hit chance. Since 0.2.544 a proc's hit takes none
([below](#multi-hit-on-procs-02544)).

**The optimizer's choices.** Each bundled class build in its boss scenario, under its own rotation, with every legal
combination of the options of each skill that has a Multi-Hit option (the optimizer's coordinate step over one skill):

| Skill | Best with the Multi-Hit option against the best without, 0.2.380 / now | The best combination |
|---|---:|---|
| Heart Gore (Assassin) | +1.03 % / +1.67 % | *Multi-Hit on hit* and *+20 % Critical Hit* on one target, both times |
| Blaze (Sorcerer) | +0.68 % / +1.19 % | *Multi-Hit on hit* and *Delayed Damage*, both times |
| Hellfire (Sorcerer) | −0.73 % / +0.22 % | now *lands as Multi-Hit* and its Fire DoT, where it was *+30 % Skill Speed* and the DoT |
| Deadshot (Ranger) | +1.50 % / +2.45 % | *lands as Multi-Hit* and *+30 % Skill Speed*, both times |
| Ankle Slice (Gladiator) | +0.56 % / +0.91 % | *lands as Multi-Hit* and *Ankle Smash*, both times |
| Drill Dart (Ranger) | +0.40 % / +1.23 % | *Multi-Hit on hit* and *+20 % Skill Speed*, both times (read as +50 % Multi-Hit chance before) |

The *+50 % Multi-Hit* options lose 0.02–0.12 points and every choice stays: Quick Slice's, Whirlwind Slice's, Insignia
Explosion's, Burst Arrow's, Jointstrike: Curse's and Dimensional Control's are taken, Keen Strike's, Vicious Strike's,
Annihilate's, Flame Arrow's, Suppressing Arrow's and Earth's Retribution's are not. The Chanter's options open at Lv 8
to 16, above the bundled and typical builds' levels (Incandescent Blow 14, the others 1–6): raised to 16, Incandescent
Blow's *lands as Multi-Hit* adds 10.9 % to the bundled Chanter's boss DPS (22,725 to 25,204), where it added nothing.
Zikel's Blessing at 15 adds 2.5 % to the bundled Gladiator's (13,607 to 13,948) and Bow of Blessing at 5 adds 1.2 % to
the bundled Ranger's (13,041 to 13,204), where their levels changed nothing before. The level and stigma searches take
these. The typical Ranger's Bow of Blessing at 7 holds the Multi-Hit option: its boss DPS reads 10,374 where it read
10,207 (+1.6 %); the other typical builds move 0.05–0.1 % down.

The bundled builds are not regenerated. Replayed in the boss scenario: Ranger 12,824 to 13,041 DPS (+1.7 %), Sorcerer
21,641 to 21,748 (+0.5 %), Assassin 10,225 to 10,260 (+0.3 %), Gladiator 13,570 to 13,607 (+0.3 %), Spiritmaster
−0.15 %, Templar, Cleric and Chanter −0.1 % or less. A new run would change the Sorcerer's Hellfire options, the
Gladiator's and Ranger's stigma levels and likely the Chanter's Incandescent Blow level.

**Still open.** The passives', theostones' and echoes' hits never multi-hit, and the model gives them the chance
(until 0.2.544: [Multi-Hit on procs](#multi-hit-on-procs-02544); the model has no theostone hits, and an echo takes
its share of the hit it copies). The
recorded players multi-hit on 0.26 of their pressed hits, where the typical builds' gear gives a 5.5 % chance; the
profiles hold Multi-Hit chance on Daevanion nodes (+1.5 % and +4.5 %) and on item lines the typical loadouts may not
all hold. Battlefield Banner's +10 %: too few hits in its windows. Chain steps take their first skill's options (the
*+50 % Multi-Hit* of Quick Slice and Onslaught on their chain steps above, and every chain step's raw id names its
first skill's options), where the kits give a basic chain's *+50 % Multi-Hit* to its first step only.

### Illusive Clone's echo of a fifth (0.2.383)

Illusive Clone's tooltip says it "deals 20 % of damage dealt as extra damage" for its duration. 0.2.368 took the
clone's own hits ("Illusive Clone", 7 % of the damage in its windows) for that effect, and the kit echoed 7 % of every
hit. 0.2.380 found a hit of a fifth after each of an active skill's hits inside the clone's windows, recorded under
the skill's own id, and left those hits out of every count without modelling them. They are the tooltip's 20 %, and
the kit now deals them as the clone's damage. Measured from the two captured Assassins (the 19 and 20 October
captures) and from the Assassin 0.2.368 measured, whose profile reproduces that section's 46.5 % crit chance, 11.1 %
Cooldown Reduction and 31 % Combat Speed: its own uploads to the log server from 28 October to 1 November hold 196 boss
fights (179 kills, 336 minutes) and 423 clone windows, each fight counted once over the uploads. The 20 October
capture's Assassin is the same character.

**What the recordings show.**

* **One echo a hit, a fifth of it.** A window runs from the clone's first own hit, or the first echo before it, to the
  last of either: 17.7 s the median, where its Lv 20 duration is 20 s. An echo is a hit of the same skill under 0.4 of
  the skill's typical hit of the same kind (critical or not, a Double halved). Inside the windows every active skill's
  hit has one:
  * Heart Gore 9,972 echoes for 9,978 hits, Quick, Swift and Breaking Slice 21,962 for 21,940, and Storm Rampage
    1,834 for 1,837.
  * Insignia Explosion, Ambush, Savage Fang, Flash Slice, Shadow Fall and Infiltrate 1.01–1.07 a hit.
  * Savage Roar, Savage Back Kick, Savage Smash, Triniel's Dagger and Shadowstrike 1.1–1.2. These have small hits of
    their own; 0–4 % of the active skills' hits outside the windows are that small.

  An echo of Heart Gore, a slice or Storm Rampage is 0.198–0.201 of its hit's damage (0.20 the median window, q1 0.19,
  q3 0.21). Paired with its hit in the captures (2,025 pairs), it comes 0.155 s later (median) at 0.1998 of it (q1
  0.195, q3 0.204). It is critical when its hit is (2,022 of the 2,025), and it rolls its own Double (12.7 % after a
  plain hit, 13.3 % after a Double) and its own Perfect, so it deals a fifth of the hit's expected damage. The woven
  basic steps are slice hits, and the Savage Roar chain echoes like the rest (0.2.380 saw no echoes there, on few hits).
* **Never on a passive.** Inside the windows there are 24,803 Exploit Weakness, Ambush Stance, Determination and Poison
  hits. Only 22 of them follow a hit of the same skill by 0.05–0.4 s at a fifth of it, all Exploit Weakness, whose
  clones strike in bursts. The clone's own hits, Clone Attack and the Theostones have none.
* **The clone's share of its windows: 21 %.** Inside the windows the echoes are 14.4 % of the damage, the clone's own
  hits 5.7 % and Clone Attack 0.7 %: 20.8 % in all (the 19 and 20 October captures read 21.2 % and 20.9 %). Against
  the damage the windows hold besides the clone's, the own hits are 0.072 (0.071 the median window, q1 0.065, q3 0.080;
  0.076 and 0.077 captured) and Clone Attack 0.009 (0.007 and 0.011 captured). The echoes are 9.7 % of all the damage;
  the windows hold two thirds of it. 0.2.380's 10–12 % paired each echo with a hit near a fifth of it. An echo rolls
  its own damage, so pairing misses the echoes outside the band (a quarter of the slices'): these windows read 13 %
  echoes and 19.5–19.9 % in all that way.
* **Clone Attack is not the clone's alone.** 22–28 Clone Attack hits land a minute inside the windows and 4–8 outside
  them, 14–27 % of its damage outside. The kit keeps it as Illusive Clone's Lv 20 effect, inside the windows.
* **Storm Rampage.** 44 % of the recorded Storm Rampage hits lie in a window, and those carry the echo.

**What the kit does now.** While the clone lasts, every hit of an active skill is followed by the tooltip's share of
it, a fifth at every level, counted as the clone's (`Sim.echo` with `skip=("proc", "dot")`). That includes the woven
steps', Storm Rampage's and the chain steps' hits; procs and damage-over-time ticks are left out. The clone's own hits
stay an echo of every hit (`clone_echo`, 0.072 against the damage besides the clone's, where it was 0.07 against all
the damage), and so does Clone Attack (`clone_attack_echo`, 0.009, was 0.008). The game records the echo under the
skill's id, so wherever the model is compared with recorded shares, the echo counts with its skill
(`SimResult.as_recorded`). Those are the per-skill factors learned from a player's own fights, a fight against the
optimal rotation, and the KR and own-capture fidelity; the model's own breakdown counts the echo as the clone's.

| | Recorded | Model before | Model now |
|---|---:|---:|---:|
| The clone's share of the damage in its windows | 20.8 % (captures 21.2 %, 20.9 %) | 6.5–7.2 % | 19.6–19.9 % |
| The echoes of a fifth | 14.4 % (14.6 %, 14.0 %) | none | 13.4–13.8 % |
| The clone's own hits; Clone Attack | 5.7 %; 0.7 % | | 5.8 %; 0.7 % |

The model's figures are the typical build's in the 180 s boss scenario under the kit's own priority: Illusive Clone at
its Lv 9, at 20 with Swift Contract 15, Triniel's Dagger 10 and Savage Fang 15, and that again with Storm Rampage at 16.
The kit's passives are a larger share of its damage than recorded (for the recorded Assassin's own profile below,
Ambush Stance 5.3 % against 3.4 % and Determination 2.9 % against 1.8 %), so less of the windows' damage is echoed:
that is the remaining point. With the echo, the typical build's boss DPS rises 4.0 % with Illusive Clone at 9 and
5.8 % at 20 (8.2 % with Storm Rampage at 16). With Storm Rampage at 16 the clone comes back in the boss scenario after
each train, whose hits pull its cooldown in, so the model's trains carry no echo.

**0.2.368's comparison, corrected.** 0.2.368 compared the recorded per-skill shares, each skill's echoes included,
with the model's. The table below counts the echoes as the clone's, from the Assassin's 196 fights; pooled as 0.2.368
pooled them, those fights read within a point of its 51 (in brackets). The model scores the same character's profile
from 1 November as the app scores it: 168 stigma points, Illusive Clone 20, Swift Contract 15, Triniel's Dagger 12 and
Savage Fang 15. With 0.2.368's code that profile reads 87,271 boss DPS, where 0.2.368's import read 85,168.

| | Recorded, pooled (0.2.368's 51 fights) | Recorded, the echoes as the clone's | Model without the echo (0.2.382) | Model now |
|---|---:|---:|---:|---:|
| Boss DPS | 48,635 (53,852) | | 89,199 (the rotation) | 98,057 (the rotation) |
| Heart Gore | 27.9 % (28.8 %) | 24.0 % | 27.9 % | 25.4 % |
| Insignia Explosion | 20.1 % (20.8 %) | 17.9 % | 13.4 % | 12.3 % |
| Quick, Swift and Breaking Slice | 17.9 % (17.9 %) | 15.8 % | 11.5 % | 11.5 % |
| Savage Roar with Savage Back Kick and Savage Smash | 7.2 % (6.5 %) | 7.1 % | 6.6 % | 5.8 % |
| Illusive Clone (and its Clone Attack) | 3.9 % (4.2 %), 0.6 % (1.1 %) | 13.6 %, 0.6 % | 3.7 %, 0.4 % | 11.9 %, 0.4 % |
| Ambush | 3.9 % (3.9 %) | 3.5 % | 3.4 % | 3.6 % |
| Ambush Stance | 3.4 % (3.4 %) | 3.4 % | 6.1 % | 5.3 % |
| Exploit Weakness's clones | 2.3 % (2.5 %) | 2.3 % | 0.9 % | 0.8 % |
| Triniel's Dagger | 2.1 % (2.0 %) | 1.9 % | 2.8 % | 2.6 % |
| Storm Rampage | 1.6 % (1.8 %) | 1.5 % | 1.8 % | 1.6 % |
| Determination | 1.8 % (1.7 %) | 1.8 % | 3.4 % | 2.9 % |
| Flash Slice | 1.4 % (1.4 %) | 1.2 % | 1.7 % | 1.6 % |
| Savage Fang | 1.2 % (1.2 %) | 1.0 % | 1.5 % | 1.2 % |
| Shadowstrike | 1.0 % (1.0 %) | 0.9 % | 1.9 % | 1.7 % |
| Whirlwind Slice, Infiltrate's Dark Strike | not pressed | | 4.1 %, 3.0 % | 3.3 %, 2.6 % |

A seventh of Heart Gore's 28.8 % was echoes: without them it reads 24.0 %, against the model's 25.4 % (27.9 % without
the echo). The clone's share rises from about 4 % to 12–14 % on both sides. As before, Insignia Explosion and the basic
chain stay under the recordings and the passives over them.

**The stigma search.** For the same character's 168 points, the search without the echo (0.2.382) chooses Illusive
Clone 20, Swift Contract 20, Triniel's Dagger 10 and Savage Fang 3 (99,166 boss DPS, 11.2 % over the character as it
is). With the echo it chooses Illusive Clone 20, Swift Contract 20, Triniel's Dagger 10 and Smoke Bomb 3 (104,749,
6.8 % over 98,057). Scored again, each pattern's rotation searched from two starting priorities (one pattern moves by
up to a percent between them):
* The echo doubles what the clone is worth: at 15, in place of Assault Ambush 15, it adds 25.9 % where it added 11.9 %.
* Its levels 16 to 20 add 4.9 % where they added 2.1 %: the 8.6 s of windows they add carry the echo. The same 40
  points add 2.5 % to Savage Fang (3 to 16; 2.1 % without the echo). Without the echo the two tied, and Illusive
  Clone 16 with Savage Fang 15 read 1.0 % over the search's choice; with it, the search's choice is the best pattern.
* The player's Illusive Clone 20, Swift Contract 15, Triniel's Dagger 12 and Savage Fang 15 read 2.2 % under the best
  pattern (3.4 % without the echo): Swift Contract 20 is worth more than Triniel's Dagger's and Savage Fang's levels.

**Still open.** The passives' and Insignia Explosion's shares above. Whether an echo counts as a hit for "on hit"
effects (Storm Rampage's Lv 16 cooldown pull, the passives' procs): the kit counts it for none. Clone Attack's hits
outside the windows. The bundled builds in `results/compare/` are not regenerated. The bundled Assassin spends its 30
stigma points on Swift Contract, Throw Shadowblade, Smoke Bomb and Triniel's Dagger, with no Illusive Clone, so it reads
the same 10,260 boss DPS with and without the echo; its stigma search ran without the echo. *Regenerated in
[0.2.384](#bundled-presets-from-the-highest-reported-budgets-02384): the bundled Assassin now takes Illusive Clone at 20
(26,845 boss DPS at the Assassin's reported budgets).*

### Bundled presets from the highest reported budgets (0.2.384)

The bundled builds are the presets the planner offers before a character is imported: the class comparison's PvE
builds (`results/compare/<class>`; the Sorcerer's PvE preset is the Sorcerer example in `results/sorcerer_l45`) and
the PvP builds (`results/pvp/<class>`). They also feed the log review's comparison with the optimum, the Advice page
and a community server's canonical-preset seeds. They had two problems. They were last searched before 0.2.379, so
they were no longer what the optimizer finds: since then every class's stagger skill is simulated
([0.2.379](#the-stagger-skills-from-the-recordings-02379),
[0.2.380](#storm-rampage-and-flame-scattershot-from-the-recordings-02380)), Multi-Hit is valued as recorded with the
options two kits missed ([0.2.382](#multi-hit-from-the-recordings-02382)) and Illusive Clone deals its echo of a
fifth ([0.2.383](#illusive-clones-echo-of-a-fifth-02383)). And they were made with the launch's example budgets, 203
skill, 30 stigma and 360 Daevanion points with no bonus skill levels, while players have reported far more to the
community server: up to 300 stigma points, 438 Daevanion points and 90 bonus skill levels from gear rolls and arcana
cards.

0.2.384 searches every preset again with its class's highest reported budgets: the skill, stigma and Daevanion points
and the bonus-level allowance the server's comparison policy for the class lists
([canonical preset comparison policy](#canonical-preset-comparison-policy)), as `optimize` and `compare` take them with
`--reported-budgets`. The totals pool every report for the class, so a preset is made for the most any player of the
class has been seen to have; a character's own optimization still uses its own points. The search places the bonus
levels and the preset names the skills to put them on (`build.bonus`). As before, each class has its median global
loadout, 2 optimizer iterations (3 for the Sorcerer example) and the four crystal boards; no report carries an Ariel
total yet, so the Ariel board stays empty. The budgets on 5 November 2026, from optimization submissions (not unique
characters):

| Class | Skill | Stigma | Daevanion | Bonus levels (most on one skill) | Submissions |
|---|---:|---:|---:|---:|---:|
| Assassin | 383 | 268 | 438 | 52 (6) | 25 |
| Chanter | 383 | 300 | 416 | 76 (13) | 21 |
| Cleric | 383 | 116 | 412 | 43 (5) | 51 |
| Gladiator | 383 | 260 | 416 | 90 (14) | 18 |
| Ranger | 383 | 276 | 415 | 59 (7) | 9 |
| Sorcerer | 383 | 188 | 417 | 50 (6) | 5 |
| Spiritmaster | 347 | 50 | 305 | none reported | 2 |
| Templar | 383 | 300 | 416 | 70 (9) | 25 |

The budgets differ with what has been reported. The Spiritmaster's come from two submissions, include no bonus levels
and hold fewer Daevanion points than the launch's 360: its preset has fewer than before until more Spiritmasters
report.

**The typical build at a larger budget.** The typical top build each PvE build is compared with kept the top players'
average stigma levels, about 30 points, whatever the budget; at 116 to 300 stigma points it left most of them unspent,
and the Sorcerer example read 51 % over it. Given more points than the averages take, `typical_build` now spends them
as it spends skill points, the most-levelled stigma first, up to level 20 (30 points or fewer change nothing). It gets
the same bonus levels as the build it is compared with, so *gain* is what the allocation and the rotation add. Its
Daevanion board stays the most-picked nodes (336 to 367 points, the Spiritmaster's 292 of its 305), short of the
reported budgets.

Boss DPS under 0.2.384's model, against each class's build searched with the launch's budgets under the same model:

| Build | Skill / stigma / Daevanion | Bonus levels placed (most on one skill) | At 203 / 30 / 360 | New build | Change | Typical build | Gain over typical | KR share overlap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Sorcerer | 383 / 188 / 417 | 50 of 50 (6) | 21,778 | 49,658 | +128.0 % | 44,920 | +10.5 % | 78 % |
| Chanter | 383 / 300 / 416 | 64 of 76 (13) | 22,515 | 37,594 | +67.0 % | 35,550 | +5.7 % | 40 % |
| Templar | 383 / 300 / 416 | 70 of 70 (9) | 20,356 | 35,686 | +75.3 % | 31,666 | +12.7 % | 66 % |
| Gladiator | 383 / 260 / 416 | 77 of 90 (14) | 13,992 | 31,875 | +127.8 % | 30,562 | +4.3 % | 43 % |
| Cleric | 383 / 116 / 412 | 43 of 43 (5) | 17,050 | 29,700 | +74.2 % | 19,286 | +54.0 % | 78 % |
| Assassin | 383 / 268 / 438 | 52 of 52 (6) | 12,097 | 26,845 | +121.9 % | 20,916 | +28.3 % | 59 % |
| Ranger | 383 / 276 / 415 | 59 of 59 (7) | 13,047 | 20,048 | +53.7 % | 17,243 | +16.3 % | 61 % |
| Spiritmaster | 347 / 50 / 305 | — | 16,910 | 17,205 | +1.7 % | 15,859 | +8.5 % | 47 % |
| Sorcerer example | 383 / 188 / 417 | 50 of 50 (6) | 22,190 | 49,658 | +123.8 % | 44,920 | +10.5 % | 78 % |
| Sorcerer example, geared | 383 / 188 / 417 | — | 33,225 | 43,793 | +31.8 % | 37,722 | +16.1 % | 70 % |

*At 203 / 30 / 360* is the class's build searched with the launch's budgets (0.2.384's first regeneration, never
released). *Typical build* is the class's typical top build at the same points and bonus levels with its rotation
optimized, as the comparison index lists it. *KR share overlap* rose for six of the eight classes (Templar 43 % to
66 %, Cleric 73 % to 78 %): the shares of builds at these budgets are closer to the Korean dummy logs' than those at
the launch's budgets were. The Sorcerer example on upgrade gear (`results/sorcerer_l45_geared`) has the Sorcerer's
reported points but no bonus pool, since its five Unique arcana carry 20 skill levels of their own: it reads 11.8 %
under the median-gear preset on a boss and 5.2 % over it on the dummy. The 383-point Sorcerer example
(`results/sorcerer_l45_full_sp`) keeps the launch's 30 stigma and 360 Daevanion points and is not searched again; its
`DIFF.md` now shows what the reported stigma, Daevanion and bonus levels add to it.

**What changed.** The points buy whole stigmas and the bonus levels lift skills past 14, to the level-20 effects:

* The Templar and the Chanter raise all four stigmas to 20, the Gladiator, the Ranger and the Assassin three, the
  Sorcerer two (Element Enhancement and Fire Wall) and the Cleric one (Earth Punishment). The Gladiator's Zikel's
  Blessing passes 15, where its *+50 % Multi-Hit chance* makes every Multi-Hit whole while it lasts; the Templar takes
  Empyrean Lord's Punishment in place of Executing Blade.
* Level-20 effects that remove or cut a cooldown lead several builds: the Templar's Judgment at 23 with *Remove
  cooldown* (52 % of its boss damage), the Gladiator's Overhead Slam at 24 with *Remove cooldown* (35 %), the
  Chanter's Dark Crush with *Removes [Dark Crush] cooldown*, the Assassin's Heart Gore with *Resets [Heart Gore]
  cooldown on landing a Critical Hit*, and the Sorcerer's Wish of Concentration at 20 with *-10 s all skill
  cooldowns*, the linked effect out of reach on median gear at 203 skill points
  ([0.2.376](#supporting-effects-that-act-on-each-others-cooldowns-02376)).
* Options that were out of the launch budget's reach are taken: the Chanter's Incandescent Blow at 24 *lands as
  Multi-Hit*, the Cleric's Condemnation at 19 adds *Multi-Hit on hit* (56 % of its damage), the Ranger's Drill Dart
  *activates one extra time*, and the Assassin trains Storm Rampage to 16 with *Multi-Hit on hit*.
* The Spiritmaster, with 347 skill, 50 stigma and 305 Daevanion points, raises Summon: Ancient Spirit to 16 and
  changes little else (+1.7 %).

**PvP.** The PvP presets come from the community comparison's own search (`community_comparison.search`) under a
version-2 policy with the same budgets: a sustained and a burst search, then the stronger refined on the weighted
objective, as a community server runs it. Weighted modeled DPS (half sustained, half burst), against the previous PvP
builds replayed under 0.2.384's model:

| Class | Score at 203 / 30 / 360 | New score | Change | Sustained DPS | Burst DPS |
|---|---:|---:|---:|---:|---:|
| Assassin | 8,843 | 14,230 | +60.9 % | 12,699 | 15,762 |
| Chanter | 13,094 | 30,646 | +134.0 % | 30,259 | 31,032 |
| Cleric | 5,470 | 8,063 | +47.4 % | 6,289 | 9,837 |
| Gladiator | 6,372 | 17,486 | +174.4 % | 16,215 | 18,758 |
| Ranger | 6,628 | 12,806 | +93.2 % | 11,854 | 13,759 |
| Sorcerer | 7,514 | 10,486 | +39.5 % | 7,164 | 13,807 |
| Spiritmaster | 16,498 | 48,410 | +193.4 % | 47,911 | 48,909 |
| Templar | 7,829 | 15,427 | +97.1 % | 14,800 | 16,055 |

The Spiritmaster's PvP gain is not the budgets: in the generic PvP model all its damage comes from Elemental Fusion,
and the search now takes its *Changes to Charge Skill, dealing up to 200 % more damage*. The previous build with that
option scores 49,494 at 203 / 30 / 360, more than the new one at the Spiritmaster's 305 Daevanion points. The
previous Templar PvP build did not pass validation under 0.2.383's code: reading a saved priority added the PvE kit's
essential actions to it, and the Templar's Punishing Strike is not in the PvP kit. A PvP build's priority now keeps to
the PvP kit (`build_from_summary`, `presets.parse`); the Templar's replayed score above is with that fix.

The canonical preset model version stays 0.3.13. The community server's policies carry a game-data fingerprint
different from this client's, so the app's own community comparison refuses to run against it until the server's
client is updated; a scope change then makes the server re-seed from its stored winners and these presets.

### Heal amounts from the recorded heals (0.2.386)

**A heal restores its tooltip's value at the skill's level times (1 + Attack / 2,000).** Each healer's recorded
heals on the log server were set against the tooltip's mid value at the healer's own skill level (the official
profile's, which the uploads carry), with the healer's Attack as the app's import of the same profile computes it
(Genus Insight, pets and buffs are not on the profile):

* the ratio is the same for two heals of one healer (Radiant Recovery's over Healing Light's 0.91–1.12 for 30
  Clerics), so a heal scales by a multiplier of the healer, not by an added value;
* the multiplier grows with Attack: 1 + Attack / 1,914 over 68 Cleric rows (Healing Light, Radiant Recovery,
  Absolution; recorded over predicted 0.96–1.06 between the quartiles), 1 + Attack / 1,993 over 38 Chanter rows
  (Recuperation). `kit/healing.py` uses the round 2,000 both sit on.

The game reports what a heal restored, at most the HP its target was missing, so a heal over time's recorded ticks
sit below the formula (Light of Regeneration's median at 0.55–0.70 of it) while their tenth largest match it
(6,843 recorded against 6,440 predicted, 8,431 against 8,274). What healers do in a boss fight is therefore kept as
recorded: per heal skill, the recorded healing over the healer's predicted full value of one application, in
applications a minute, pooled over 335 Cleric-minutes and 334 Chanter-minutes of boss fights in 20 recordings
(6 November 2026; a fight several party members uploaded counts once):

| Class | Heal | Full-value applications a minute | On the caster |
|---|---|---:|---:|
| Cleric | Light of Regeneration (a tick every 2 s for 30 s on everyone in range) | 59.1 | 20 % |
| Cleric | Radiant Benediction (passive, a heal on landing an attack, once in 5 s) | 36.4 | 20 % |
| Cleric | Radiant Recovery | 15.2 | 20 % |
| Cleric | Healing Light (the caster and the party member lowest on HP) | 11.5 | 50 % |
| Cleric | Benevolence (stigma, when slotted) | 32.3 | 20 % |
| Cleric | Absolution (stigma, when slotted) | 1.0 | 20 % |
| Chanter | Recuperation (a heal, then a tick every 2 s for 8 s) | 32.0 | 1/6 |

A healer build's modelled healing is these rates times its own heal values: its skill levels and its Attack. The
report and My Character show it beside the recorded Healing share (HPS in a boss fight, the top heals and the
Attack multiplier); World PvP counts the part that heals the caster. A different party, a different fight or more
damage taken change both the rate and how much lands on missing HP. The other classes' heals are their potions and
a few self-heals ([World PvP](#every-classs-defensives-in-world-pvp-02386)).

*Light of Regeneration's and Recuperation's rates in this table counted heal records that held a heal over time's
whole pool when it was cast and then what was left of it at each tick
([0.2.399](#heals-over-time-and-shields-what-they-took-credited-to-the-caster-02399)); what the paragraph above reads
as ticks capped by missing HP is that sequence. Since [0.2.401](#heal-rates-from-what-the-heals-over-time-took-02401)
they count what the ticks took, 6.3 and 20.4; the other rates stand.*

### The Assassin's Flash Slice and Storm Slice (0.2.386)

**Flash Slice's level-12 specialization gives two presses a cooldown.** Its "+1 consecutive use" reads "Can be used
up to 2 consecutive times" in the client's tooltip. The recorded Assassin who took it pressed Flash Slice a second
time within a second 22 times in 124 gaps between presses (within 4 s 35 times), where the 10 s cooldown alone
allows none. The simulation's `Action.uses` lets a cooldown hold several presses: the cooldown runs from the first,
and the rest stay pressable until it ends. The player-target kits read every "+N consecutive use" option the same
way. Since 0.2.557 the boss kits do too for the three damage skills they had left at one press: the Assassin's
Ambush (level 16, "+2 consecutive uses": three presses) and the Ranger's Marking Shot (level 12) and Explosion
Trap (level 16, "+1 consecutive use" each: two). Ruinous Blow, Heart Gore, Judgment and Ground Smash already
counted theirs; the options left are on heals and defensive skills, which change no damage.

**Storm Slice is Defiance's level-8 chain.** It is not in the bundled client data; aion2.gg's read of the EU/NA
client 2.0.10.0 and aion2.app's of 28 October 2026 agree at all 40 levels: 518 + 133 % of Attack at level 1
(1,320 at 10, 1,899 at 20, 2,936 at 40) to up to 4 enemies within 4 m and a 3 s Stun, instant, no MP, open for
3 s after Defiance, with its own cooldown of 120 s at level 1 and 2 s less a level, twice Defiance's (a Korean patch
of 3 December 2025 tied it to Defiance's level). Defiance can only be pressed while crowd-controlled, so Storm Slice
is an action of the player-target kits (`kit.assassin.storm_slice`), pressed once its own cooldown allows, every
other Defiance: at Defiance level 10 it adds 0.6 % to a typical Assassin's duel DPS and 1.6 % in World PvP, plus 6 s
of Stun on every enemy it reaches. A boss gives Defiance no opening, and none of the log server's boss fights shows
a Storm Slice hit. Whether cooldown reduction shortens it, and its animation lock, are not known.

### Every class's defensives in World PvP (0.2.386)

World PvP ([0.2.310](#world-pvp-02310)) counted the Templar's shields and nothing else from any class's skills.
`kit/defensives.py` now reads every class's defensive skills from their tooltips at the build's levels:

* **Always on**: the passives' HP, Max HP, Defense, Critical Hit Resist and PvP Damage Tolerance (Enhance Health,
  Survival Stance, Blessing of Life, Heightened Sixth Sense, Vigilant Eye, Warm Benediction, Immortal Veil, Robe of
  Cold, Spirit Protection, Ironclad Defense, Attack Preparation), and the auras the Chanter and the Cleric leave on
  (Undefeated Mantra, Light of Protection).
* **Timed**, for the share of the fight they are up, pressed on cooldown: Second Skin, Arctic Armor, Mother
  Nature's Breath, Yustiel's Power, Enhance: Spirit's Benediction, Warding Strike's Warding, Leaping Slam's and
  Tenaciousness's tolerance, Noble Armor's Max HP, Jointstrike: Curse's 10 % less damage. Effects that trigger when
  struck (Block Pain), when crowd-controlled (Survival Willpower, Defiance's specialization) or below half HP (the
  Noble Protective Shield) count once a cooldown, as the pressure assumed keeps you struck, controlled and low:
  the rule Guarding Seal has followed since 0.2.363, so these are the most they can give.
* **Shields** count as the HP they absorb, once a cooldown (Steel Barrier, Impeding Authority, Yustiel's Power,
  Divine Barrier) or on every press that carries one: Doom Shield, Poach's, Grapple's, Ambush Kick's and Siphon's.
  The player-target kits had none of these, so the Templar's Doom Shield and Poach shields never reached World PvP
  although its note said they did; they do now (`opt.world.world_kit`).
* **Heals** count as the HP they restore: the healers' own share of their heals
  ([above](#heal-amounts-from-the-recorded-heals-02386)), Warding Strike's, Blood Absorption's, Sprint Mantra's,
  Spirit Communion's, the Wind Spirit's, Noble Armor's, Defiance's specialization's and the heals at 10 % HP
  (Revitalization Contract), at their tooltips' values, and the lifesteal options at their recorded share of
  maximum HP. A healer's heal presses take their recorded share of the fight (Cleric 3.5 %, Chanter 1.1 %).
* **Immunity** (Salvation, Tenaciousness, Hibernation) counts as the damage it keeps off and the crowd control it
  stops.

**The recorded self-heals bear the tooltips out.** In 219 recordings of the log server's boss fights (October and
November 2026; a fight several players uploaded counts once), each class's own heals, shields recorded as heals
among them, against what the tooltips say:

| Effect | Recorded | Tooltip |
|---|---|---|
| Doom Shield, Poach's specialization | 5.0 %, 10.0 % of maximum HP (medians) | 5 %, 10 % |
| Steel Barrier | 20.6 % median, 30 % at the tenth largest; 1.3 a minute | 16 % at level 1 to 35 % at 20; every 60 s |
| Guarding Seal | 31 % median, 0.4 a minute | 21 % plus 1 % a level, once a minute below half HP |
| Divine Barrier (Protection Circle) | 4.4 % median; 3.5 a minute on the Chanter | 3.1–5 %, every 10 stacks (the recorded rate is used) |
| Revitalization Contract | 44–55 % median by class, 0.2–0.3 a minute | 35 % at level 1 to 54 % at 20, at most once a minute |
| Defiance's "Restores 20 % HP" | 22 % median, 0.1–0.3 a minute | 20 % |
| Blood Absorption | 23.4 heals a minute (each two records 0.08 s apart: the flat part and the Max HP part) by 74 Gladiators | 50 % a landed attack, once a second: 30 a minute at most |
| Sprint Mantra (the Chanter's own) | 9.3 a minute at 1.4 % of maximum HP | 15 % a landed attack, once a second: 9 a minute |
| "Absorbs 500, 500% HP" (the Rampage and Scattershot options) | 5.3–5.4 % of maximum HP (medians, every class) | the unit is not stated |
| "Absorbs 70, 70% HP" (Quick Slice's, Onslaught's, Snipe's chains) | 0.7 % | |

So an "Absorbs N" option restores N hundredths of a percent of maximum HP a press (`lifesteal_share`), settling the
unit the client leaves out. Heals at full HP leave no record, which is why the boss-fight rates sit at or below
what the tooltips allow; under World PvP's pressure they fire as often as the tooltips allow.

**Crowd control you take.** Each attacker lands the hard crowd control a typical PvP rotation inflicts: 8.6 s a
minute, the mean of the eight classes' typical builds on one target (0 for the Cleric to 20 for the Templar). Status
Effect Resist (Survival Willpower's and Revitalization Contract's 17–55 %, the profile's own) lowers what lands, as
does Evasion. Defiance, pressed when controlled once its cooldown allows, cuts one short (half of a 2.5 s control
saved) and keeps it off for its Tenacity's 5 s (7 with its specialization), as the immunity stigmas do for theirs.
You act only while not controlled: `score = world DPS × survived × (1 − controlled) × (1 − healing time)`. No source
found a general diminishing-return rule for crowd control; the immunity skills share a 30 s lockout.

**Evasion.** A Taiwanese duel test (12 pairings of 60–150 swings, 21 May 2026) measured 0.055–0.067 % evaded a point
of Evasion above the attacker's Accuracy, up to 50 %; the global client's text caps Evasion at 30 %. The model
evades 0.06 % a point up to 30 %, with Evasion and Accuracy as gear, boards, Genus lines and skills add them (the
characters' base values are not on the profile and are taken as equal), so a typical build evades nothing and
Evasion lines and stigmas count once they rise above the attacker's Accuracy. An evaded hit deals no damage and
lands no crowd control.

**Not modelled.** Block: a shield block (Templar, Cleric) and a weapon block (every class) each top out at 50 % by
the client's text and players' reports, but how fast the chance falls with the attacker's Accuracy is disputed and
what a block removes "varies by gear grade" with no published numbers; the heals on Block and on Evasion are listed
and not counted. Options that multiply a passive for a while ("x1.5 [Ironclad Defense]"), death prevention (Barrier
Spell), Arctic Armor's damage split to MP, movement and player reactions are not modelled either. *Since
[0.2.387](#block-against-accuracy-02387) Block counts: one roll, 0.1 % a point of Block (raised by Dexterity and
Space, plus PvP Block) above the attacker's Accuracy and PvP Accuracy, at most half, each blocked hit halved; a shield
user's second roll, the cut by gear grade and the heals on Block stay out.*

**What it changes.** The typical builds score as before relative to themselves (the reference is the typical build
with its own defensives over the same fight), but defensive levels, specializations and stigmas now count. On a
typical build: Survival Stance +5 levels +7 % for the Gladiator, Survival Willpower +5 levels +6 %, Steel Barrier at
stigma level 10 +21 % for the Sorcerer, Impeding Authority +13 % for the Chanter, Defiance at level 10 with its
20 % HP specialization +31 % for the Assassin (with Storm Slice instead, +7 %). The World PvP stigma search now takes
the defensive stigmas the damage searches leave out.

### Parries against Accuracy (0.2.386)

A boss parries hits from the front and the side, never from behind: in eight captures of October 2026, parried
direct hits by class, out of the hits that were not from behind:

| Class | Parried | Players |
|---|---:|---:|
| Assassin | 1.81 % of 3,656 | most at 0, one at 9.2 % |
| Chanter | 0.04 % of 7,118 | all at 0 |
| Cleric | 0.12 % of 5,123 | all at 0 |
| Gladiator | 0.04 % of 16,152 | one at 0.26 % |
| Ranger | 0.95 % of 7,124 | 0–1.5 % |
| Sorcerer | 1.04 % of 5,696 | one at 4.1 % |
| Spiritmaster | 3.53 % of 2,268 | one at 9.9 % |
| Templar | 0.60 % of 3,162 | 0 |

A parried hit deals half (0.41–0.49 of the same skill's unparried hits in the same captures). Most players are
never parried and a few often, as a threshold would make it: players report the Accuracy that ends parries for each
tier of content (about 700–800 for global Transcendence stage 4), and estimate the chance falls 0.067–0.10
percentage points a point of Accuracy short of it. The boss scenario now parries each class's hits from the front
and side at its recorded rate, at the Accuracy of its typical build on median gear, less 0.067 percentage points
for each point of Accuracy above that (`sim.engine.BOSS_PARRY`, `PARRY_PER_ACCURACY`): the typical builds lose
0–0.9 % of their boss DPS (the Spiritmaster 0.9 %, the Sorcerer, Ranger and Assassin about 0.25 %), and +40
Accuracy wins back 0.7 % for a Spiritmaster and nothing for a Chanter. Misses are not modelled: no record decodes
one, and the developers said every attack connects unless evaded, blocked or parried. *Since
[0.2.387](#block-against-accuracy-02387) the chance falls 0.10 points a point, the slope a Korean test measured
against a Transcendence 10 boss; the recorded rates hold at the typical builds' Accuracy as before, and +40 Accuracy
wins back 0.9 % for a Spiritmaster (the Sorcerer's 0.3 % and the Chanter's nothing do not move).*

### Genus Insight lines and costs (0.2.386)

* **Grade chances verified.** NC publishes Genus Insight's probabilities for the Korean service
  (probability.plaync.com, data version 20261103203502); its grade table by Insight level matches the bundled one at
  every level, as does aion2.tools' global datamine.
* **Line pools verified for global.** Korea's line table is a different one (Damage Boost in slots 3 and 9, other
  ranges); the global pools the app uses agree with aion2.tools' datamine on 2,048 of 2,062 rows and every line the
  in-game observation records fits them (14 of them are impossible under Korea's). The other 14 rows, the Special
  genus's Rare percentage lines in slots 4 and 7, roll 0.25–0.75 %: aion2.tools shows the raw 25–75, which the
  bundled 0.3–0.8 had rounded. They are corrected.
* **Costs.** An analysis costs 4 Soul Crystals and 1,000 Kinah a rolled slot, plus a fee for locked slots (8, 16, 36,
  76, 156, 236, 316 or 396 Soul Crystals and 250 Kinah a fee crystal for 1–8 locks), and gives 100 Insight EXP a
  rolled slot (`plan.genus.analysis_cost`). Every in-game total found fits: the bundled observation's 28 / 7,000
  (7 slots), 24 / 6,000 (6) and the Special board's 248 / 62,000 (3 rolled slots and 6 locks), Space4Games' 80 /
  20,000 (5 slots, 4 locked) and mmoexp's 172 / 43,000 (9 slots, 5 locked). Insight levels take 500, 1,500, 3,000,
  5,000, 10,000, 20,000, 40,000, 70,000 and 100,000 EXP.
* **Max Attack raises the top of the weapon's roll**: the client's text reads "Max Attack of the weapon. Perfect
  scales with Max Attack", and labels the weapon's base range and each enchant step "Max Attack". A Korean test
  measured a removed 50 Max Attack at −0.87 % against −1.46 % for 50 Attack Bonus. It now adds to the weapon's
  maximum: half its value on an average hit, all of it on a Perfect one.
* **The accuracy lines are scored** against the boss's parries ([above](#parries-against-accuracy-02386)): Accuracy
  Bonus, PvE Accuracy (against monsters only) and the genus Accuracy lines.
* **Power Shard Damage Bonus stays unscored**: by the client's text it only adds to the damage of Power Shards
  (consumables of +5 % or +10 % damage, one spent an attack), and no record the meter reads says when a Power Shard
  was used: the bit the decoder had named for one is a block that took the whole hit
  ([open investigations](open-investigations.md#the-decoders-names-for-bits-0x20-and-0x40-10-november-02408)).

### Estimated time-to-enrage (0.2.386)

The live meter's target card carries the boss's enrage timer and the seconds left before it
(`meter/enrage.py`, `data/global/boss_enrage.json`): 72 entries by 353 NPC codes, seconds from the pull. The dungeon
final bosses enrage at 300 s (metabot.gg's read of the global client, build 0.0.4387.0, and guides agree),
Conquest Hard at 240 s (the official patch notes of 21 and 28 October 2026), the raids at 480–600 s; Exploration
tiers and mini-bosses have none. In 4,040 boss attempts on the log server, split into single pulls at the boss's
HP resets (the server joins a failed pull to the next, so some "kills" read 328–602 s), no boss with a timer was
killed more than about 2 s after it, and five timers are seen in fights that failed just after them with the boss
nearly dead (Ultimate Berk Hard at 248 and 260 s, Transcendent Bakarma Hard at 246 and 258 s, Divine Auldor, Talisra
of the Void at stages 3 and 4).
The countdown runs on the target's fight clock, the time-to-kill's, and the overlay shows it beside the
time-to-kill, red when the kill estimate runs past it or the boss has enraged. Most wipes before the timer are a
boss's HP checks (Berk's stagger check at half HP), not the enrage.

### The 28 October patch: Illusive Clone 60 s, Heightened Sixth Sense and base HP (0.2.387)

The bundled class data still gave the Assassin's Illusive Clone a 90 s cooldown. The global patch of 28 October 2026
cut it, as the official notes say: the en-us update board's *[Notice] Patch Notes | Oct. 27 (PDT) / Oct. 28 (CET)*
([aion2.plaync.com](https://aion2.plaync.com/en-us/board/update/view?articleId=6ae19668577e8c01355e0210), posted
28 October 06:30 UTC), *Class Changes*:

* **Illusive Clone**: "The base cooldown will be reduced from 90 seconds to 60 seconds."
* **Heightened Sixth Sense**: "The HP effect will be increased. (1,000 / 2,000 / 4,000)" at levels 5, 10 and 20.
* **Base HP at level 45**, every class: Gladiator and Templar 4,702 → 6,202, the other six 4,702 → 5,702.

The notes of 4 November and its hotfix change no class. metabot.gg reads the global client (build 0.0.4387.0,
updated for the 4 November patch): its Illusive Clone page gives 60 s at every level from 1 to 40, and its class
build pages, read by the repository's own scraper (`scrape.metabot.class_data`, what `python -m aion2calc refresh`
writes), differ from the bundled files in these numbers only:

| | Bundled (90 s data) | Client (metabot, 7 November) |
|---|---|---|
| Illusive Clone `cd`, levels 1–40 | 90 | 60 |
| Heightened Sixth Sense's HP (`vals[i][1]`) | 150 a level: 750 / 1,500 / 3,000 at 5 / 10 / 20 | 200 a level: 1,000 / 2,000 / 4,000 |
| `base_stats` HP, every class | 100 at level 1 … 4,702 at 45 … 11,000 at 100 | Gladiator and Templar 133 … 6,202 … 12,500; the rest 122 … 5,702 … 12,000 |

Those fields were taken from the scraper's output (`aion2calc/data/global/classes/*.json`); Defense and Attack did not
move. The rest of a full refresh was left out: the top players' usage statistics (`top_players`, `preset`), which
change daily, and the wording of a few tooltips (no numbers). The app's launch-time sync still writes the whole page
into the user data overlay, which every reader prefers.

**What it changes.** With 60 s the typical Assassin's boss DPS rises 2.1 % (8,892 → 9,082; Illusive Clone at its
Lv 9), and the bundled Assassin preset's (Illusive Clone 20) 5.9 % in the boss scenario (26,845 → 28,430) and 9.4 % on
the dummy (25,531 → 27,941). That preset was searched with 90 s and is not searched again here: its README and
`build.json` still give 26,845. The base HP and Heightened Sixth Sense's HP count in World PvP's effective HP (the
passive's since [0.2.386](#every-classs-defensives-in-world-pvp-02386)), not in damage. Every class's data fingerprint
moves, so the community comparison's server re-scores once its client is updated.

**The recordings, read again.** The Assassin of [0.2.368](#the-assassin-from-the-log-servers-uploads-02368) and
[0.2.383](#illusive-clones-echo-of-a-fifth-02383) uploaded from 28 October, after the patch: its Illusive Clone
windows, 46 s apart (q1 40, q3 52), compare with 60 s less its 11.1 % Cooldown Reduction, 53 s, not the 80 s 0.2.368
took from the bundled 90 s. The clone came back about 7 s early in the median, not 34 s; Storm Rampage's pull (a second
off every cooldown a hit) and Triniel's Dagger's tenth account for that. In the boss scenario a pull now takes all
that is left of the cooldown when the first train lands: the clone comes back right after it, 12 s early, where with
90 s it came back 19 s early (the kit's test, `test_storm_rampage_fires_in_the_stagger_windows_and_pulls_every_cooldown_in`).

### Block against Accuracy (0.2.387)

[0.2.386](#parries-against-accuracy-02386) made a boss parry each class's hits at its recorded rate, lowered by
Accuracy at 0.067 points a point (the low end of the community's estimates), and left a player's own Block out of
World PvP, since how fast the chance falls with Accuracy was disputed. Korean players' tests settle it:

* **0.1 % a point.** Against a Transcendence 10 boss, 600 hits a setting from the front, +199 Accuracy (756 → 955)
  landed 19.7 % more hits unparried, +72 6.9 % and +59 6.1 % ("명중 100당 약 10%";
  [game.savetip.co.kr](https://game.savetip.co.kr/aion2-accuracy-efficiency-guide/), 28 July 2026). A Block of about
  1,100, the threshold players report for that tier, and 0.1 points a point give 19.9, 7.2 and 5.9 %; 0.067 would
  give 13, 5 and 4.
* **At most half the hits.** "최소 50%의 공격은 적중" (at least half the attacks hit, however high the Block; the same
  page) and "명중이 0일때에도 명중률은 50%" ([Inven, "명중학 개론"](https://www.inven.co.kr/board/aion2/6444/846),
  19 December 2025).
* **Half the damage, never from behind**, as the captures show: "막기 발생 시: 데미지가 50% 반감" (savetip; a critical,
  Double or Perfect hit is still one) and "정면에서만 발동 … 후방은 막기가 발동하지 않음" (Inven).
* **What moves it**, by metabot's glossary of the client (build 0.0.4387.0): Block "Increases Parry Chance and Shield
  Block Chance" and is "Affected by target's Accuracy and Block Penetration"; PvP Block does the same against
  players; PvE Accuracy and PvP Accuracy add to Accuracy against monsters and against players; Dexterity and Space
  [Israphel] raise Block by 0.1 % a point.

**What the model does now.**

* **One slope.** `PARRY_PER_ACCURACY` is 0.1 points for a boss's recorded parries against Accuracy and for Block
  against Accuracy alike, up to `PARRY_CAP`, 50 %. The recorded rates hold at the typical builds' Accuracy, so the
  typical builds' boss DPS does not move; a build with more Accuracy is parried less, +40 winning back 0.9 % for a
  Spiritmaster where it won back 0.7 %.
* **A Block of its own.** A target with a Block (`Target.block`) parries hits from the front and the side with
  `model.damage.block_chance`, (Block − Accuracy) × 0.1 %, between 0 and 50 %, each for half; never from behind, never
  a guaranteed crit. A player in World PvP has one; `python -m aion2calc simulate --target-block` gives one to a boss
  in place of the class's recorded rate (about 1,100 for Korea's Transcendence 10, 700–800 for global Transcendence
  stage 4, as players report): against 1,100 the typical Templar, at 426 Accuracy, loses 15 %.
* **Accuracy by target.** Accuracy (raised by Freedom) plus PvE Accuracy against monsters, as since 0.2.386, plus PvP
  Accuracy against players; the Ariel board's PvE Accuracy and the Azphel board's PvP Accuracy are now read, and
  PvE and PvP Accuracy, Block and PvP Block from gear and titles.
* **World PvP.** Your Block, raised by Dexterity's and Space's 0.1 % a point, plus PvP Block, against the reference
  attacker's Accuracy and PvP Accuracy: the hits that land are parried with that chance, so effective HP rises by
  1 / (1 − ½ × the chance), a third at the cap, beside the share Evasion keeps off. The passives that add Block
  (Crossguard, Empyrean Lords' Benediction) count with it. The typical builds carry no Block above the reference
  Accuracy, so their scores do not move; an imported character's Block counts.
* **Genus Insight's Block lines** say why they score no damage: Block counts against an attacker's Accuracy, and no
  source gives monsters' Accuracy.

**Still open.** A shield user's second roll (a shield block, then a weapon block, each up to 50 % by the client's
text and players' reports; one calculator claims shield users block twice as often, its page unreadable); how the cut
varies with gear grade (metabot says it does; the tests found half on bosses); the Perfect Block Korea added in March,
from any side; the heals on Block, which need how often the attackers hit; monsters' Accuracy, so Block cannot score
against them; and the official profile's PvP Block id, read as `PvPBlock` after the boards' `PvPAccuracy`.

### Heal rates from what the heals over time took (0.2.401)

[0.2.386](#heal-amounts-from-the-recorded-heals-02386) measured how often healers heal from the log server's heal
records, and until [0.2.399](#heals-over-time-and-shields-what-they-took-credited-to-the-caster-02399) a meter
recorded a heal over time as a heal of its whole pool when it was cast and then, at each tick, a heal of what was
left of it. Light of Regeneration's 59.1 full-value applications a minute and Recuperation's 32.0 counted that
sequence. What 0.2.386 read as ticks capped by the HP their targets were missing (a median of 0.55–0.70 of the
formula, the tenth largest at it) was the pool and what was left of it.

**What the stored records hold.** Within one pool the records step down by whole ticks: a cast of N ticks takes the
pool divided by N, rounded down, every 2 s from 2 s after it is cast, and leaves the remainder, below N. So the drop
from one record of a pool to the next is what the ticks between them took, including ticks whose own records were
lost. The 15 and 20 October captures, replayed through the 0.2.398 decoder (as the old meters recorded them) and the
0.2.399 decoder, and the 6 November logs below show the details:

* **Light of Regeneration**, fifteen ticks over 30 s: its pool is the formula's value. Over 1,796 pools whose
  application the logs hold, the pool over the tooltip's mid value × (1 + Attack / 2,000) has a median of 1.04
  (quartiles 0.95–1.13). The tooltip's range, which reads "every 2s", is the whole pool. Its "+20 % amount healed
  when HP is 50 % or less" applies a second pool beside the first (the skill's effect 12) under the same skill id,
  and each tick takes from one of the two.
* **Recuperation**: its heal and its "+5 % HP restored" are heals of their own under 18120000, and its heal over time
  is a pool of 4 ticks, 6 with "+4s healing duration", whose option shows in the pool's skill id. With "+1 consecutive
  use and Heal over Time can stack up to 2 times", two pools of one caster run on one target. Its tooltip's "Restores
  {3} HP every 2s for 8s" is the whole pool, not a tick: 1,001 four-tick pools hold a median 0.95 of it × the
  multiplier. `kit/healing.py` keeps 0.2.386's unit (the heal and four times {3}, over five), in which the rate is
  measured.
* **Benevolence**'s ticks are recorded one by one with their own amounts: of 1,271 runs of three records 2 s apart, 2
  stepped down evenly. Neither its records nor the instant heals' were misread. The sample holds no record of
  Absolution's heal over time (its level-20 option).
* **Edge cases.** None of the 341 pools of the two captures that took a tick ends empty, so none lost a tick to the
  old meters' dropping of a zero amount. A pool's application is missing from a fight when it was cast before the
  fight's first hit, which the meter leaves out of the fight; nine in ten of the pools whose first record is already
  a tick start in the fight's first 30 s.

**The rebuild.** Each (caster, target, skill id) chain of a fight's records is read in order, and each record goes
to the open pool it continues, else it opens one:

* a pool whose tick is known takes a record a whole number of its ticks below it, no more ticks than the 2 s slots
  since its last record;
* a pool seen once takes a record a whole number of 2 s slots later when the drop is its first record divided by N,
  rounded down (that record was the application; Light of Regeneration's second pool can wait several slots for
  its first tick); or, 2 s later, when both records' remainders are below N and the pool holds fewer than N ticks
  (that record was already a tick).

A pool healed the sum of its drops, plus one tick when its first record was already a tick, which is what a 0.2.399
meter records of that tick. A record that nothing continues healed nothing: an application as the fight ended, or
Light of Regeneration's second pool left unused. Under Recuperation's own id 18120000, such a record is its heal or
its "+5 % HP restored" and counts as recorded. On the captures' 0.2.398 exports the rebuild gives what the 0.2.399
decoder records:

| Capture | Heal | Recorded | 0.2.399 decoder | Rebuilt |
|---|---|---:|---:|---:|
| 20 October | Light of Regeneration | 7,056,085 | 665,116 | 665,025 |
| 20 October | Recuperation | 928,593 | 363,231 | 363,231 |
| 15 October | Light of Regeneration | 4,781,518 | 525,266 | 530,665 |
| 15 October | Recuperation | 513,860 | 197,913 | 196,130 |

The 15 October differences are ticks the capture lost, which the drops show and the decoder cannot count (+1.0 %),
and pools seen in one record (−0.9 %). The instant heals match exactly.

**The sample.** 0.2.386 names 20 recordings of 6 November 2026. The log server holds 28 public uploads of that day
(UTC) with a Cleric's or a Chanter's final or mini-boss fights and the healer's official profile. 20 of them come
from the two meters then current, 0.2.384 and 0.2.385, and are taken here as its sample; the other 8 come from 0.2.371
and 0.2.376. Counted as 0.2.386 describes (each healer's boss fights, a fight several party members uploaded counted
once), they hold 199 Cleric-minutes (14 Clerics) and 115 Chanter-minutes (18 Chanters), where 0.2.386 gives 335 and
334; how it counted its minutes is not recorded. Their recorded heals give its rates within 6 % for five of the seven
heals. In them the rebuild keeps 10.5 % of Light of Regeneration's recorded healing (12.9 million of 122.6 million,
in 2,293 pools) and 65.8 % of Recuperation's (6.9 million of 10.5 million, 5.0 million of it its instant heals).
Weighted as the rates are, per healer and fight:

| Heal | 0.2.386 | Recorded, the 20 logs | Rebuilt, the 20 logs | Kept | 0.2.401 |
|---|---:|---:|---:|---:|---:|
| Light of Regeneration | 59.1 | 56.4 | 6.0 | 10.6 % | **6.3** |
| Recuperation | 32.0 | 30.3 | 19.3 | 63.6 % | **20.4** |
| Radiant Benediction | 36.4 | 34.4 | 34.4 | 100 % | 36.4 |
| Radiant Recovery | 15.2 | 14.4 | 14.4 | 100 % | 15.2 |
| Healing Light | 11.5 | 9.1 | 9.1 | 100 % | 11.5 |
| Benevolence (when slotted) | 32.3 | 32.5 | 32.5 | 100 % | 32.3 |
| Absolution (when slotted) | 1.0 | 1.8 | 1.8 | 100 % | 1.0 |

**The rates.** The old meters misread how much a heal over time healed, not how often or how long the healers
healed. So each heal over time takes 0.2.386's rate times the share of its recorded healing the rebuild keeps in
these logs, and the instant heals keep their rates. The share holds steady where the rate does not:

* Light of Regeneration: 0.106 (0.103–0.109 over 2,000 resamplings of the 20 logs by log; 0.105 for all 28 uploads
  of the day, 0.107 with the uploads to 06:00 on 7 November).
* Recuperation: 0.636 (0.604–0.665; 0.59 for the others).
* The rebuilt rates themselves range 5.2–6.7 and 15.7–22.1 a minute over the same resamplings.

Light of Regeneration's 6.3 full heals a minute is about 1.3 casts a minute on five players, within the 10 a
minute its 30 s cooldown allows on five; 59.1 was not.

The caster's shares stay the tooltip's: the rebuild leaves the share of the healing on the caster where it was
(Light of Regeneration 24.2 % recorded, 24.1 % rebuilt; Recuperation 22.6 % and 22.7 %).

**What it changes.**

* The typical Cleric on median gear heals 115,039 a minute in a boss fight (1,917 HPS), not 400,859 (6,681). Light
  of Regeneration is 30 % of it, not 80 %, after Radiant Recovery's 33 %.
* The typical Chanter heals 29,310 a minute (488 HPS), not 45,976 (766).
* World PvP counts the part that heals the caster. Over its 3-minute fight that is 81,835 HP for the typical Cleric,
  not 253,327: its effective HP is 141,732, not 395,350, and its own heals are 85 % of it, not 95 %. For the Chanter
  it is 14,655, not 22,988: effective HP 72,027, not 85,668, with its own heals 33 % of it, not 44 %.
* The typical builds still score 1 against themselves; a Cleric's or Chanter's heals now weigh less against its
  other defensives.

## Optimization and macro planning

`aion2calc/opt/pipeline.py` alternates, accepting only improvements:

1. **Specializations** – coordinate descent over every legal combination per
   skill at the current levels.
2. **Rotation** – hill climbing over priority lists (relocate / drop / add
   entries, Hellfire charge level, filler choice, optional "wait for Delayed
   Explosion" and "inside Element Enhancement" conditions), several restarts.
3. **Stigmas** – all 4-of-N damage stigmas, then every stigma-level pattern that
   uses the configured stigma budget for the best sets.
4. **Per-skill level curves** – DPS as a function of each skill's effective
   level (best specialization at each level), plus **stat weights** by finite
   differences.
5. **Daevanion + skill points** – one integer program (PuLP with the
   in-process HiGHS solver): node choices with flow-based connectivity per
   board, the Daevanion budget, the skill-point budget with the real price table,
   and ordered "level ≥ k" indicators so specialization breakpoints
   (non-concave value jumps) are handled exactly.  The solve stops after
   120 s and often gets there, returning the best allocation found so far,
   which on a busy machine could leave much of the board unspent.  So it
   starts from the current allocation, completed first: unspent points go
   along the cheapest connected path (by node cost) to the node worth most per
   point (stat nodes by their stat weights, skill nodes by the next level's
   gain on the skill's curve, never past its end), and the skill points are
   retrained for that board (an exact knapsack over the SP budget), until
   neither adds value.  The result is never worth less to the program than
   that start, and the solver's own result is completed the same way; points
   nothing of modeled value can use then go on nodes with no modeled effect
   (defensive stats in PvE), as skill points still left after step 6 go to
   DPS-neutral levels.  The log says when the solve stopped at its time
   limit, with the remaining gap to the solver's bound on the best allocation.
6. **Skill-point polish** – after the last iteration, a local search with the
   full simulator moves 1–2 skill levels between skills (or spends left-over
   points) while any move gains DPS.  It catches interactions that the
   separable level curves of step 5 cannot see (one skill's level changing
   another skill's value, spec slots opening at Lv 8/12).

Every step is scored on the full fight of the chosen scenario, so the
numbers in the log are directly comparable.  The stat weights, the curves and
the program are re-computed each iteration around the current build, and a
reallocation is accepted only if the full simulation confirms it.

The in-game **Skill Macro** plan (`opt/macro.py`) is simulated as the game runs it: holding the macro key presses
the hotbar keys on its lines in order and loops, manual presses come first, and the basic auto-attack, on the left
mouse button held beside it, fires whenever nothing on the macro can be cast. A hotbar key holds up to four skills,
and the macro casts them from first to last, each that can be cast, skipping one that cannot, before it moves to the
next line, and each key is on one line (the editor takes 20): held, the macro cycles through its lines, so every key
comes round again each cycle (0.2.388, below; a key had sat on several lines so that its skills were tried more
often).

**Each key on one line (0.2.388).** The player holds the macro key and the macro cycles through its lines, so every
key comes round again each cycle. From 0.2.376 to 0.2.387 the search could put a key on several lines so that its
skills were tried more often (the bundled Assassin's first key sat on six of its twelve lines); the planner now keeps
each key on its first line (macro model 6), and a chain step whose parent is on the macro has no line of its own. A
macro saved under model 5 shows each key once and no estimate until optimized again. The bundled PvE builds' macros,
planned again, play this share of the ideal priority list (before: as last planned, under 0.2.384's model):

| Class | Keys on several lines | Each key once | One skill per line |
|---|---:|---:|---:|
| Assassin | 95.0 % (5 keys, 12 lines) | 91.9 % (5 keys) | 81.6 % |
| Chanter | 85.5 % (5 keys, 11 lines) | 78.4 % (3 keys) | 94.4 % |
| Cleric | 91.3 % (3 keys, 5 lines) | 90.8 % (3 keys) | 71.8 % |
| Gladiator | 90.8 % (5 keys, 8 lines) | 83.0 % (4 keys) | 70.9 % |
| Ranger | 98.6 % (3 keys, 4 lines) | 98.6 % (4 keys) | 86.2 % |
| Sorcerer | 96.4 % (4 keys, 8 lines) | 96.6 % (3 keys) | 95.6 % |
| Spiritmaster | 96.2 % (4 keys, 7 lines) | 94.9 % (4 keys) | 81.5 % |
| Templar | 93.2 % (3 keys, 6 lines) | 92.1 % (3 keys) | 95.8 % |

The Chanter and the Gladiator lose the most: their top skills came round two or three times a cycle. The layout of
one skill per line keeps more skills on manual keys, which the simulation presses on cooldown, so it reads higher
where the keys read lower.

**A key's skills in order (0.2.377).** From 0.2.371 to 0.2.376 the simulation had a key cast only the first of its
skills that was ready, as a priority list, before the macro moved to the next line; the game's macro casts them all,
first to last (macro model 5). A key on the line straight after its own then looked as if it cast more of its skills,
where the game's macro finds them cooling down: a Sorcerer's suggested macro put Cold Storm, Firestorm and Frost on one
key on lines 2 and 3. The planner keeps no key on two lines in a row, the loop's last and first included: the second line
finds the key's skills cooling down, and one without a cooldown, such as the Chanter's Incandescent Blow, runs again
anyway each time the held macro comes back to its key (0.2.378; 0.2.377 still kept such a key twice). The simulation
had drawn a line's worth of priority from such a pair, which the game's macro would not give, and kept the Cleric's
one key on five lines in a row. A macro saved under model 4 keeps its lines and shows no estimate until optimized again.

**Hotbar keys (0.2.371).** Before, every line held one skill. The planner searches keys: each skill of the priority
list on one key or on a manual key (never on two keys), a no-cooldown filler only last on a key, charge skills manual,
and another skill manual only with a cooldown of 30 s or more. The basic attack stays on the held left mouse button,
and the macro may also give it lines of its own, never shared with other skills: such a line presses it on its turn
even while another skill is ready, as the one-skill-per-line layouts did, which a geared Sorcerer short of MP needs
(Flame Arrow restores it). A layout scores its simulated DPS less 0.5 % for each such manual key and 0.05 % for each
line past the first, so the macro stays easy to set up. The search starts from the priority list in keys of three,
from keys that put one of the top four skills first on the first key, and from the one-skill-per-line layouts. From
each of them in turn, best first, it moves, reorders and merges keys and lines (it also repeated keys until 0.2.388)
while that improves, within 2,500 simulations in all (15–110 s on the test machine). The one-skill-per-line
layout is kept as the alternative. On the bundled builds the macros play this share of the ideal priority list (an
ideal list is a rotation optimizer's, which a macro can beat), with keys as the game's macro casts them and, for
comparison, as the 0.2.371–0.2.376 simulation had them:

| Class | One skill per line | Hotbar keys | Keys as priority lists (0.2.371) |
|---|---:|---:|---:|
| Assassin | 98.3 % | 103.1 % | 102.8 % |
| Chanter | 91.7 % | 94.3 % | 98.7 % |
| Cleric | 75.9 % | 89.7 % | 97.5 % |
| Gladiator | 93.5 % | 97.9 % | 99.3 % |
| Ranger | 80.6 % | 98.0 % | 98.4 % |
| Sorcerer | 90.3 % | 99.2 % | 100.0 % |
| Spiritmaster | 80.2 % | 97.7 % | 98.2 % |
| Templar | 95.9 % | 101.0 % | 101.5 % |

The Templar's macro is four keys on six lines, each of the first two keys pressed twice a round: Shield Rush, Shield
Smite, Noble Armor and Judgment; Taunt, Annihilate and Warding Strike; Executing Blade and Pummel; Doom Shield.
*Since 0.2.388 the bundled Templar's macro is three keys on three lines: Empyrean Lord's Punishment, Noble Armor,
Poach and Taunt; Shield Smite, Shield Rush and Warding Strike; Judgment, Debilitating Smash, Annihilate and Doom
Shield.*
Punishment is charged by hand. A chain step has no key of its own: a macro step for it is its parent added again, and
the parent's key presses the chain step while the chain is open and the parent otherwise, so the simulation presses
whichever the key would for a step of either (0.2.323; a step for the chain step had pressed nothing until another
step opened the chain); since 0.2.388 a chain step whose parent is on the macro has no line of its own, which would
be the parent's key a second time. Skills requiring charge
are kept on manual keys because the game macro only taps them; the macro is not assumed to hold a charge. The
suggested macro binding is Right-click; the app does not change game bindings.

### Example baseline

Reports compare against a snapshot of tracked global level-45 player
statistics from metabot.gg: each skill at its average
level (minus the levels the most-picked Daevanion nodes give, fitted to 203
SP in this example), the four most-picked damage stigmas at their average levels (fitted to 30
points) and the most-picked Daevanion nodes.  Specializations are not
published, so the baseline gets the best legal specs for its levels.  It is
shown with the default priority and with the same rotation optimizer.

## Experimental PvP model

My Character provides separate PvE and PvP damage actions. PvP uses the generic class kit against a stationary neutral player proxy, excludes PvE/boss stat buckets and learned PvE skill/proc/critical calibration, and assesses sustained (180 seconds) and burst (30 seconds) damage. Saved results retain this model description. It does not optimize dedicated PvP progression, defensive skill use, crowd control, movement or opponent-specific defenses, and its skill coefficients are not validated PvP coefficients. PvP output is excluded from PvE community preset submission.

The optional HP reserve below also applies to PvP, but it is a manual incoming-pressure constraint, not a simulation of an optimized opponent or a competitive win probability.

### Season 2's one-mode damage changes (0.2.532)

The 16 December 2026 update (Season 2) changed many skills' damage in PvE only ("PvE damage will be increased by
approximately 50%"), a few in PvP only, and Judgment, Burst Arrow and Winter's Shackles in each mode by its own amount.
A tooltip carries one value, the PvE one, so from each class's move to Season 2 (0.2.518–0.2.529) until 0.2.532 the
PvP mode read the PvE value: the Spiritmaster's Elemental Fusion 35 % low, the Cleric's skills up to 60 % high. Since
0.2.532 the PvP mode multiplies those skills' tooltip damage by their PvP factor (`kit.game_patches.SEASON_2_PVP_DAMAGE`):
the skill's coefficient before Season 2 (the class data of v0.2.515) over Season 2's, one ratio at levels 10 to 20,
times the notes' own PvP change where they give one. The ratios match the notes' changes (Condemnation 0.652 for
"+50 %", Elemental Fusion 1.587 for "-35 %", Divine Aura 0.626 for "+60 %"); where they don't quite (Burst Arrow's PvE
"+100 %" is 2.24 times in the data, Winter's Shackles' "+250 %" 3.72 times), the data's is taken.

| Class | Skills (PvP factor) |
|---|---|
| Gladiator | Keen Strike 0.769, Rending Blow 0.833, Rush Strike 0.5, Ruinous Blow 0.833 |
| Templar | Judgment 0.821 (PvE +30 %, PvP +10 %) |
| Assassin | Quick Slice 0.909, Savage Fang 0.833, Triniel's Dagger 0.769 |
| Ranger | Tempest Shot 1.334, Drill Dart 0.769, Arrow Scattershot 0.7 (PvP −30 % only), Burst Arrow 0.58 (PvE ×2.24, PvP +30 %), Deadshot 0.76, Explosive Arrow 0.555, Supporting Fire 0.869 |
| Sorcerer | Firestorm 0.833, Blaze 0.833, Winter's Shackles 0.283 (PvE ×3.72, PvP +5 %), Frost Burst 1.15 (PvP +15 % only) |
| Spiritmaster | Elemental Fusion 1.587 |
| Chanter | Incandescent Blow 0.907, Dark Crush 0.89, Spinning Strike 0.826, Wind's Promise 0.833 |
| Cleric | Earth's Retribution 0.656, Judgment Thunder 0.825, Divine Aura 0.626, Condemnation 0.652, Bolt 0.758, Empyrean Lord's Grace 0.667, Noble Aura 0.907 |

A chain step or a companion strike the notes name with its skill (Thunder and Lightning, Discharge, Divine Punishment,
Breaking Slice) has no skill of its own in the class data; the generic kit reads it from its skill's values, so it takes
its skill's factor. A change "in both modes" (Overhead Slam's halving, Savage Roar's +10 %, Grace of Enhancement's
+50 %) is in the tooltip already and has none. Left out: the notes' PvE changes to an option or a scaling the generic
kit doesn't read (Insignia Explosion's per-Insignia scaling, Fire Wall's Embers bonus, Elemental Fusion's level-8
delayed damage). Empyrean Lord's Grace's hit, whose tooltip the generic kit didn't read as a proc until 0.2.534
([below](#passive-damage-procs-the-pvp-mode-didnt-read-02534)), takes its factor since then. A future balance patch
that changes these skills again in one mode would need the table measured again.

The bundled PvP builds, searched again at their reported budgets (weighted PvP DPS). The Spiritmaster's comes back to its level before Season 2 (48,410.1) and the Cleric's to about its own (8,062.8), the two classes whose PvE-only changes were largest:

| Class | Before | Now |
|---|---:|---:|
| Gladiator | 20,470.6 | 18,315.6 |
| Templar | 16,504.8 | 14,563.3 |
| Assassin | 17,211.6 | 17,187.7 |
| Ranger | 15,905.1 | 13,412.8 |
| Sorcerer | 14,256.9 | 12,283.6 |
| Spiritmaster | 30,902.8 | 48,473.8 |
| Cleric | 11,416.7 | 8,047.0 |
| Chanter | 30,483.5 | 27,444.1 |

### Passive damage procs the PvP mode didn't read (0.2.534)

The PvP mode reads a passive's hit from its tooltip; the boss fights' hand-written kits model each class's passives
themselves. Until 0.2.534 it knew two wordings, "Has a {0}% chance to deal {1}-{2} ... damage ... Cooldown: {3}" and
"Deals {0}-{1} (extra) damage", so four passives' hits counted in no PvP number:

| Class | Passive | Tooltip | Read as |
|---|---|---|---|
| Cleric | Empyrean Lord's Grace | "... and deals {2}-{3} Earth damage on landing an attack on a target. Cooldown: {4}" | every attack, once a second, at 0.667 of the tooltip (Season 2 raised its PvE damage by half, 0.2.532) |
| Sorcerer | Vitality Evaporation | "Deals {0}-{1} Fire damage on hit if the target's HP is above {2}%. Cooldown: {3}" | every attack, once a second, while the target's HP is above the tooltip's share: always against the player proxy, whose HP stays full as the training dummy's does |
| Spiritmaster | Corrode | "... with a {1}% chance to deal {2}-{3} Wind damage on landing a Critical Hit. Cooldown: 1s" | a 50 % chance on a Critical Hit, once a second |
| Spiritmaster | Consecutive Countercurrent | "Has a {0}% chance to deal {1}-{2} Water extra damage on landing an attack on a target that is taking Damage over Time. Cooldown: 1s" | a 50 % chance on half the attacks (the generic kit's reading of a Damage over Time condition), once a second |

The reader now takes an element named with the damage, a cooldown written out in seconds, and a "deals" inside a
sentence when "on landing an attack" or "on hit" follows its damage (`kit.generic._PROC_CHANCE`, `_PROC_CERTAIN`).
Every other passive of the eight classes reads as before, each class's typical build compared in both modes. A
"deals" without those words stays out: the Gladiator's Murderous Burst deals its damage when Menace reaches 5 stacks,
not on each hit. The passives whose hits need state the generic kit doesn't keep (the Assassin's Exploit Weakness
clones, the Gladiator's Murderous Burst, the Sorcerer's Fire Mark) and Prayer of Amplification's options came to the
PvP mode in 0.2.535 ([below](#passives-and-options-the-pvp-kit-models-by-hand-02535)).

The three classes' bundled PvP builds, searched again at their reported budgets (weighted PvP DPS). The new
hits are 15.1 % of the Cleric's PvP damage, 13.2 % of the Sorcerer's (whose search now takes Vitality
Evaporation from level 13 to 20) and 1.1 % of the Spiritmaster's, whose damage is nearly all Elemental Fusion:

| Class | Before | Now |
|---|---:|---:|
| Sorcerer | 12,283.6 | 14,764.8 |
| Spiritmaster | 48,473.8 | 49,039.0 |
| Cleric | 8,047.0 | 9,301.6 |

### Passives and options the PvP kit models by hand (0.2.535)

A few passives and one stigma's options do what the generic kit's tooltip reader can't follow. The boss fights'
hand-written kits model them; since 0.2.535 the PvP kit (`kit.pvp`) does too, the same way:

| Class | Passive or option | PvP since 0.2.535 |
|---|---|---|
| Cleric | Prayer of Amplification's options | for the prayer's duration (20 s at level 20, on a 60 s cooldown), besides its +20 % Attack: +10 % PvP Damage Boost from level 5 (the PvP part of "+20% PvE Damage Boost and +10% PvP Damage Boost"), Empyrean Lord's Grace's Critical Hit and Double Chance and its hit half again from 10, Earth's Grace's Critical Damage Boost and Accuracy half again from 15, +15 % Attack from 20 |
| Gladiator | Murderous Burst | a Menace stack an attack; at five, its hit and its Critical Damage Boost for 3 s, at most once every 3 s as the recorded Gladiators' were (`kit.gladiator`'s `murderous_icd`); up to 4 enemies in World PvP |
| Assassin | Exploit Weakness | on a Critical Hit, its chance of +Attack (25 % for +15 % Attack for 10 s at level 20, once a second) and its clones (7 %, once a second, 1.55 hits a proc as the recorded clones landed). The boss kit takes the +Attack as up 80 % of a fight; the PvP kit follows the chance. The clones' Insignias aren't modeled in PvP, nor Insignia Explosion's count |
| Sorcerer | Fire Mark | a Fire attack marks the target for 5 s; Fire damage on a marked target has a 20 % chance of extra Fire damage, once a second. Blaze, which needs "a target afflicted with Fire Mark", couldn't be pressed in PvP before: no hit marked the target |

**A Critical Damage Boost read twice.** The passive reader's Damage Boost rule (`kit.generic.PASSIVE_STATS`) also
matched the "Damage Boost by {0}%" of "Critical Damage Boost by {0}%", so four passives' Critical Damage Boost counted
a second time as a Damage Boost of the same size in every PvP number: the Assassin's Assault Stance (19 % at the
typical build's level), the Ranger's Hunter's Resolve (19 %), the Cleric's Earth's Grace (17 %) and the Chanter's Wind's
Promise (14.8 %). The rule now skips it. Every other passive's stats read as before, each class's typical build
compared in both modes. Boss fights didn't use these readings.

**Still not read in PvP.** The generic kit reads a skill option by a list of wordings, and 698 of the eight classes'
896 option texts match none. Most are defensive or crowd control, but some add damage: Zikel's Blessing's "+10% PvE
Damage Boost and +5% PvP Damage Boost" (level 10), Illusive Clone's "+20% Critical Damage Boost for the duration" (10)
and "x1.5 [Exploit Weakness] effect for the duration" (15), Bow of Blessing's "+20% Critical Damage Boost for the
duration" (15), Tenaciousness's "+20% Attack" (15). A build that equips those stigmas reads lower in PvP than it
plays. 0.2.536 reads those ([the PvP option audit](#the-pvp-option-audit-02536)).

The six classes' bundled PvP builds, searched again at their reported budgets (weighted PvP DPS). The Gladiator
gains Murderous Burst (7.2 % of its PvP damage, the search taking it from level 13 to 20) and its Critical Damage
Boost; the Sorcerer presses Blaze (30.8 %) and lands Fire Mark (2.5 %); the Cleric's Empyrean Lord's Grace goes from
15.1 % to 17.8 % with the prayer's options, about what Earth's Grace's false Damage Boost took away; the Assassin's
clones are 0.4 %, and it, the Ranger and the Chanter lose their false Damage Boost:

| Class | Before | Now |
|---|---:|---:|
| Gladiator | 18,315.6 | 20,879.2 |
| Assassin | 17,187.7 | 14,930.1 |
| Ranger | 13,412.8 | 10,852.2 |
| Sorcerer | 14,764.8 | 16,921.2 |
| Cleric | 9,301.6 | 9,257.5 |
| Chanter | 27,444.1 | 23,662.8 |

### The PvP option audit (0.2.536)

The PvP mode reads each skill's options by a list of wordings (`kit.generic`), and 698 of the eight classes' 896
option texts matched none. Most are defensive or crowd control; the audit went through the ones that change damage
and reads them now, in PvP:

| Wording | Read as | For example |
|---|---|---|
| "+50% Multi-Hit Chance on hit", or "+50% Multi-Hit Chance" on a damage skill | +50 % Multi-Hit chance on its hits, as "+50% Multi-Hit on hit" was | Keen Strike, Annihilate, Burst Arrow, Earth's Retribution (level 8) |
| "Lands as a Critical Hit", "Lands as a Multi-Hit" | a certain Critical Hit, a certain Multi-Hit (the rules took the lower-case "lands as" only) | Power Burst (10), Bolt (16), Fracturing Blow (15) |
| "+20% skill speed" | +20 % Skill Speed (the rule took "Skill Speed" only) | Savage Roar, Ruinous Blow, Siphon, Power Burst |
| "+30% skill Critical Hit", "+300 skill Critical Hit", "+200 Aura Critical Hit", "skill Critical Hit by 30%" | that share of the Critical Hit stat, or that much, more on the skill's hits, as the boss kits' `skill_crit` | Overhead Slam, Judgment, Quick Slice (12), Condemnation (12), Savage Roar (16), Noble Aura (5) |
| "+20% caster Critical Damage Boost for 10s on hit", "+20% caster's Attack for 5s" | the caster's buff for that time (Attack, Critical Damage Boost, Combat Speed, Double Chance, Perfect Chance; Attack "on hit" only before) | Shadowstrike (8), Assault Terror (5) |
| a buff's "+10% PvE Damage Boost and +5% PvP Damage Boost", "+50% Multi-Hit chance", "+5% Double Chance for the duration", "+20% Critical Damage Boost", "+10% Perfect Chance", "+10% Weapon Damage Boost", "+10% additional Combat Speed", "+15% additional Attack", "+200 Critical Hit", "+10% additional Fire and Water Boost" | that stat while the buff lasts (`kit.generic.option_stats`, on the boss kits' `STIGMA_SPEC_STATS`); "+50% Multi-Hit chance" also lands every Multi-Hit whole, as the recorded Zikel's Blessing and Bow of Blessing did (0.2.382) | Zikel's Blessing (10, 15), Bow of Blessing (5, 15, 20), Vaizel's Authority (5), Tempest's Call (10, 15, 20), Prayer of Amplification (5, 20) |
| a buff's "x1.5 [passive] effect (for the duration)" | while it lasts, the passive's stats half again and its hit, or the PvP kit's hook for it, half as large again (`Kit.scales`); a damage skill's lasts its tooltip's "for {n}"; a passive with nothing modeled to raise makes no buff | Prayer of Amplification (10, 15), Guardian Blessing (15), Swift Contract (10, 15), Element Enhancement (10, 15), Wave Armor (15, Murderous Burst), Illusive Clone (15, Exploit Weakness) |

Some buffs weren't modeled at all, as the tooltip rules took a buff's Attack, Damage Boost and Critical Hit only: Lunge
Stance's and Swift Contract's Combat Speed, Power of the Storm's (its "reduces skill cooldowns" isn't modeled), and
Element Enhancement's Fire and Water Boost are buffs now, with their options; Battlefield Banner's options are its
buff, as its own "Attack proportional to Defense" isn't modeled. Light of Protection and Undefeated Mantra, toggled
party auras without a duration, are on the whole fight with their options, as the boss kits take them: +7.5 % PvP
Damage Boost at level 20. Prayer of Amplification's options, the PvP kit's own code in 0.2.535, are this reading
now, with the same stats.

The boss kits' generic fallback, the reading a hand-written kit takes for a skill it doesn't model, kept the rules it
was validated with in 0.2.536, and reads these since 0.2.537 ([below](#the-boss-kits-fallback-reads-the-options-too-02537)).
Still not
read in PvP (596 of the 896): Accuracy (the model takes a hit's from the character only), effects on the enemy (its
Attack, Combat Speed, Stamina, MP), options that need a state the generic kit doesn't keep (Furor stacks, Stealth,
Inspiration, Impact-type statuses, Damage over Time ticks, back attacks, a cooldown reset on a Critical Hit),
"Remove cooldown", extra strikes and area changes, and the summons' options.

The eight classes' bundled PvP builds, searched again at their reported budgets (weighted PvP DPS). The searches
equip the buffs the PvP mode reads for the first time: Lunge Stance and Wave Armor (Gladiator), Battlefield Banner
(Templar), Swift Contract (Assassin), Bow of Blessing at level 20 (Ranger), Element Enhancement (Sorcerer), Light of
Protection (Cleric), Undefeated Mantra, Guardian Blessing and Power of the Storm at 20 (Chanter: Guardian Blessing's
120 s on its 120 s cooldown keeps Wind's Promise half again all fight). The middle column is the old build under
the new readings, its own priority list unchanged:

| Class | Before | Old build, new readings | Searched again |
|---|---:|---:|---:|
| Gladiator | 20,879.2 | 21,813.9 | 26,182.3 |
| Templar | 14,563.3 | 14,703.0 | 15,375.7 |
| Assassin | 14,930.1 | 14,930.1 | 18,724.3 |
| Ranger | 10,852.2 | 12,108.9 | 12,949.4 |
| Sorcerer | 16,921.2 | 16,921.2 | 23,798.7 |
| Spiritmaster | 49,039.0 | 49,039.0 | 49,287.2 |
| Cleric | 9,257.5 | 9,347.0 | 11,599.2 |
| Chanter | 23,662.8 | 25,069.0 | 38,353.8 |

### The boss kits' fallback reads the options too (0.2.537)

A hand-written boss kit takes a skill it doesn't model from the generic tooltip reading
(`kit.common.fallback_to_generic`), and since 0.2.537 that reading has the option audit's rules in boss mode too.
With every stigma equipped and every option chosen, five fallback skills carry options they read:

| Class | Fallback skill | Its options, read since 0.2.537 |
|---|---|---|
| Gladiator | Wave Armor | "x1.5 [Experienced Counterstrike]" and "x1.5 [Murderous Burst] effect for the duration" (levels 10 and 15), for its Damage over Time's time |
| Gladiator | Tenaciousness | "+20% Attack" (15), for its tooltip's first duration; its own immunity and Damage Tolerance aren't modeled |
| Spiritmaster | Flame Blessing | "+100 Critical Hit" and "+10% Critical Damage Boost" (10 and 15), for its tooltip's "for {3}" |
| Cleric | Noble Aura | "+200 Aura Critical Hit" (5), on its hits |
| Chanter | Guardian Blessing | "x1.5 [Wind's Promise] effect for the duration" (15), for its 120 s on a 120 s cooldown |

A passive a fallback buff raises is raised as the boss kit models it. Boss mode reads a Front or Back Attack Damage
Boost into its own bucket (`front_amp`, `back_amp`, as `kit.gladiator` takes Experienced Counterstrike), where the PvP
mode keeps it a Damage Boost. A passive the boss kit hooks itself takes the fallback buff's factor from the scales
`fallback_to_generic` returns: the Gladiator's Murderous Burst under Wave Armor, the Chanter's Wind's Promise under
Guardian Blessing. A damage skill's stat options count for its tooltip's duration as its "x1.5" options did, so in PvP
too Marking Shot's "+10% Perfect Chance for the duration" (level 8) lasts its 10 s.

Fallback skills keep their place just before the filler, so the default priority presses a fallback buff only when
nothing else is ready; the optimizer's priority search moves it up where it pays. Every class's typical build at its
default levels and its bundled boss build as stored simulate to the same DPS as before: their fallback skills are below
their options' levels, or never pressed in their priority. The generic reading took Flame Blessing and Noble Aura for
one hit a cast until 0.2.538 ([below](#flame-blessing-and-noble-aura-in-the-generic-reading-02538)).

The bundled builds of the classes these options reach, searched again: the Chanter's boss build takes Guardian
Blessing at level 15 in Barrier Spell's place and presses it first, Wind's Promise 10.1 % of its damage against
6.8 %: 45,258 boss DPS against 42,510, and its typical top build at the reported budgets 33,439 against 31,919. The
Gladiator's, the Cleric's and the Spiritmaster's searches found nothing better that these options make, and their
builds are kept. The Ranger's PvP build, with Marking Shot's option, reads 12,957.7 weighted PvP DPS against
12,949.4.

### Flame Blessing and Noble Aura in the generic reading (0.2.538)

The generic reading took two stigmas for a skill that hits once a cast; since 0.2.538 it reads what their tooltips say.
Each brings its mechanics in its own action, so the PvP mode and the boss kits that take them from the generic reading
(the Spiritmaster's, the Cleric's) get them alike:

* *Flame Blessing* (Spiritmaster): "Has a {0}% chance to deal {1}-{2} extra Fire damage to enemies on landing an attack
  for {3}. Cooldown: {4}". A buff for its time (20 s at level 20, on a 60 s cooldown), and while it lasts each of the
  caster's attacks has its chance of the extra Fire hit, once its cooldown allows (1 s, 0.5 s with the level-20 "-50%
  extra damage cooldown"); a proc's, a burn's or a summon's hit doesn't set it off. Its "+100 Critical Hit" and "+10%
  Critical Damage Boost" (levels 10 and 15) are the buff's. The extra hit is hooked into the simulation by the buff's
  action on its first cast (`kit.generic._hook_timed_proc`), so a boss kit that takes only the action gets it.
* *Noble Aura* (Cleric): "Summons a Noble Aura near the caster that lasts for {0}. The Aura follows the caster and
  attacks their target together. Deals {1}-{2} Earth damage to a target within 20m. Aura Attack Cooldown: {3}". A
  summon that attacks every 2 s for 300 s (every 1 s from level 20, "-1s Aura attack cooldown"), one at a time: it isn't
  summoned again while it's out (`kit.generic._summon`). Its attacks are the summon's, so the Cleric's on-hit passives
  (Empyrean Lord's Grace) don't take them, and its "+200 Aura Critical Hit" (level 5) is on each; in PvP it takes Season
  2's PvP factor, 0.907. Its damage against Debilitating Mark's and Incapacitated Immunity's targets (levels 10 and 15)
  isn't read.

The typical Cleric, whose stigmas follow metabot.gg's top players' picks, carries Noble Aura at level 1: its boss fight
goes from 9,623 to 10,702 DPS. The typical Spiritmaster's Flame Blessing, at level 1 and last in its priority, isn't
pressed in a boss fight, which doesn't change. The Ranger's Supporting Fire, an orb with a chance of a shot for its time,
is worded otherwise and read as one hit a cast until 0.2.539 ([below](#supporting-fires-orb-02539)).

The two classes' bundled builds, searched again. The Cleric's boss build takes Noble Aura at level 20, 16.2 % of its
damage: 30,755 boss DPS against 29,050, and its typical top build at the reported budgets 26,872 against 24,996. Its
PvP build takes Noble Aura at 20 too, 31 % of its damage: 14,642.8 weighted PvP DPS against 11,599.2. The
Spiritmaster's PvP build takes Flame Blessing at 16: 50,410.5 against 49,287.2, of which the same build reads
49,930.2 without the change, Flame Blessing's share being small (0.6 %). Its boss build's search found nothing from
Flame Blessing, and the build is kept.

### Supporting Fire's orb (0.2.539)

The Ranger's Supporting Fire summons an orb that shoots on its own while it is out: "Summons an orb that provides
supporting fire for {0} near the caster. The orb has a {1}% chance to fire a shot dealing {2}-{3} Wind damage and
absorbing {4}% HP. ... Firing Cooldown: {7}". The generic reading took it for one hit a cast until 0.2.539. It is now a
summon, as Noble Aura is (`kit.generic._summon`): 15 s, 30 s with the level-10 "+15s duration", on a 90 s cooldown (60 s
with the level-15 option), one orb at a time. Its chance is 25 %, 50 % with the level-5 "+25% activation chance".

**How often it fires.** The rate comes from the recordings, as the simulation's own hits come sparser than the game's
skill and passive events. The archived fights hold 46 orbs of recorded Rangers with five shots or more, each shot
logged as a cast of the stigma. The 14 that fired for 20 s or more are level 10 and up, so their chance is 50 %:

* they fired 1.17 shots a second (median; 0.90 to 1.31);
* their gaps were the 0.5 s firing cooldown (the median of the 14 orbs' shortest gaps is 0.496 s) plus a wait;
* that wait fits 5.7 chances a second (`generic.ORB_TRIGGERS_PER_S`). The caster's own skill presses and passives'
  procs logged while the orbs were out come to the same, 5.7 a second (median of the 14). That doesn't count chain
  steps, which the log names apart from the skills, or potions and items.

So an orb fires every 0.5 + 1 / (5.7 × chance) s: 1.18 shots a second at 50 %, and 0.83 at 25 %, where the slowest of
the 15 s orbs fired 0.87 to 0.99.

**Its shots** deal the tooltip's Wind damage. They are the orb's, so the Ranger's on-hit passives don't take them, and
with the level-20 "Critical Hit on hit" each lands as a Critical Hit. In PvP they take Season 2's PvP factor, 0.869.

**Checked against the recordings' damage.** Rangers whose orbs lasted 30 s had 5.5 % of their damage from it (median
of 5 player-fights, up to 11 %), and the 15 s orbs 2.9 % (7). The typical build's orb at level 10 is 5.7 % of its boss
fight, at levels 1 and 5 1.7 % and 2.7 %.

**The Ranger's boss kit now presses it.** The kit reads Supporting Fire from its tooltip
(`kit.common.fallback_to_generic`), which puts it just before the kit's filler, Snipe. Tempest Shot has no cooldown and
comes before it, so it is always ready, and Supporting Fire never came up in a boss fight. The recorded Rangers press it,
in 18 of 22 player-fights of 60 s or more, so the kit now takes it before Tempest Shot (`kit.ranger.PRESSED_FALLBACKS`).
The typical Ranger carries it at level 1: its boss fight goes from 14,505 to 14,733 DPS, the orb 1.7 % of its damage,
and its dummy fight from 16,526 to 16,716.

The kit's other stigmas read from tooltips stay below Tempest Shot. No recorded Ranger pressed Ambush Kick or Ensnaring
Trap. Griffon Arrow, pressed in 12 of the 22, waited for its burn until 0.2.540, when the tooltip reading took damage
over time ([below](#damage-over-time-in-the-tooltip-reading-02540)): its Crimson Flames deal half its hit's value over
10 s (20 s from level 10, ticking twice as often at level 20). The Rangers who pressed it had 10.8 % of their damage
from it (median of 7 player-fights). Its hit alone was worth less than the Tempest Shots it costs at the typical
build's level 1 (14,613 DPS pressing it, against 14,733).

Three other kits had an always-ready core above the skills they read from tooltips, so those skills didn't come up in
the default priority either: the Spiritmaster's Combustion above Flame Blessing and Jointstrike: Corrode, the
Chanter's Incandescent Blow above Guardian Blessing after its first use, and the Gladiator's Rending Blow and Smashing
Blow, one of the two always ready, above Crushing Wave, Wave Armor and Tenaciousness and the kit's own damage stigmas.
The Gladiator keeps its crowd-control skills there on purpose, Crushing Wave among them, as a recorded dummy fight
skipped them. 0.2.542 moves the ones the recorded players press above the core
([below](#the-default-priority-presses-what-players-press-02542)).

The Ranger's bundled builds, searched again:

* *Boss build:* Supporting Fire at level 20, 8.3 % of its damage, with Ambush Kick at 10 in Ensnaring Trap's place and
  Vaizel's Authority at 15 (17): 41,946 boss DPS against 39,535. The same build reads 38,552 on the code before. Its
  priority puts the orb first, and the search found pressing Ambush Kick pays a little (0.7 % of the damage).
* *The class comparison's typical top build* at the reported budgets carries Supporting Fire and Griffon Arrow at level
  20, with the optimized build's bonus levels: 29,707 DPS against 26,806 with its rotation optimized, and 28,724 against
  26,314 in its default priority.
* *PvP build:* Supporting Fire at 20 too, 19.9 % of its damage, with Explosive Arrow at 15 (17) and Ensnaring Trap at 10
  (20): 16,422.1 weighted PvP DPS against 12,957.7. The same build reads 12,290.7 on the code before. The orb's rate
  is the boss fights' measure; no PvP recording checks it.

### Damage over time in the tooltip reading (0.2.540)

The PvP mode reads every skill from its tooltip, and the boss kits read the skills they don't model by hand the same
way (`kit.common.fallback_to_generic`). Until 0.2.540 that reading had no damage over time: a burn, bleed or poison
counted for nothing in PvP, and a skill a boss kit read from its tooltip (Griffon Arrow, Cursed Cloud, Jointstrike:
Corrode) lost its own. It now reads every such clause in the data (`kit.generic.dot_of`), twelve skills of five classes:

| Class | Skill | Wording |
|---|---|---|
| Assassin | Apply Poison (passive) | "a {0}% chance to ... inflict Poison for {4} on landing an attack. Poison deals {5}~{6} Damage over Time every 1s" |
| Ranger | Drill Dart | "Inflicts Bleed on targets, dealing {2}-{3} Fire damage every 1s and ... for {6}" |
| Ranger | Griffon Arrow | "Inflicts Crimson Flames for {2}. Crimson Flames: Takes {3}-{4} Fire Damage over Time every 1s" |
| Sorcerer | Fire Wall, Cold Storm | "Embers: Deals {3}-{4} Fire Damage over Time every {5} for {2}", and Frostbite the same way |
| Spiritmaster | Jointstrike: Curse, Cursed Cloud, Jointstrike: Corrode | "deals {2}-{3} Fire Damage over Time every 1s for {4}"; Corrode's time from "inflicting Corrode for {2}" |
| Cleric | Chain of Torment, Debilitating Mark, Earth Punishment, Voice of Doom | "deals {4} Damage over Time every {5} for {6}", "{2} damage every {3} for {4}" |

**What a tick is.** The tooltip's value is the burn's total over the tooltip's time, spread evenly over its ticks, as
the client's other multi-hit values are ([Tooltip totals](#damage-calculation)). The hand-written kits read it that way
(Drill Dart's Bleed, Chain of Torment's and Debilitating Mark's, Earth Punishment's, Curse, Apply Poison), and the
recorded ticks confirm it: a tenth of the total a second for a 10 s burn.

* *Drill Dart's Bleed* ticks 249 at the median of the recordings. The typical build's kit gives 352; the whole value
  every second would be six times that.
* *Griffon Arrow's Crimson Flames* tick about 380. At level 20 and 3,500 Attack a tenth of the total is about 430, and
  the whole value about 4,300.
* *Fire Wall's Embers and Cold Storm's Frostbite* tick 566 and 457 at the median. The Sorcerer's kit dealt them whole
  every second, about 3,700 and 2,600 at the typical build's gear: ten times the recorded ticks. Their recorded shares
  are 0.2 % and 0.3 % of the Sorcerers' damage (0.1 to 1.7 %), where the bundled boss build had Embers at 4.6 %. The kit
  now deals a tenth a tick too: 524 and 418 at the typical build's gear. Enhanced Embers' and Enhanced Frostbite's
  extra hit, about one a second while the burn lasts, stays the whole value: the recorded hits after the wall and the
  storm are that size (about 4,000 to 5,000 and 3,200 to 3,700), as the kit already had them.

**Options.** Some options add ticks of the same size: "+10s Damage over Time duration", "+3s Damage over Time", and a
burn's own, such as "+2s Bleed duration", "+10s Corrode effect duration", "+10s Frostbite duration" and Earth
Punishment's "+10s [Earth Punishment] and [Earth's Blessing] duration". A summon's "summoning duration" doesn't.
"-50% Damage over Time intervals" and "reduces Damage over Time interval by 50%" make the ticks come twice as often at
the same size. The recorded ticks of Chain of Torment, Debilitating Mark and Griffon Arrow at those options show this
(every 0.5 s, about the size of the 1 s ticks), and the Cleric's kit already had it. The Ranger's kit instead spreads
Drill Dart's Bleed over its longer time with "+2s Bleed duration", and keeps that reading.

**Passives on a burning target.** Concentrated Fire (Ranger) and Consecutive Countercurrent (Spiritmaster) deal their
hit "to a target taking Damage over Time". The PvP mode took that as half the attacks; it now checks for a burn on the
target, so a rotation that applies none gets neither.

**Not read.** Wave Armor's "Deals {0}-{1} Damage over Time to up to 4 enemies within 3m of the caster for {2}" names no
interval and stays one hit (until 0.2.545, [below](#burns-and-options-with-no-number-02545)). Options with no number
aren't read: "Fire Damage over Time for 10s on hit" (Hellfire) and "Inflicts Damage over Time to target on hit"
(Punishment), which the boss kits model by hand. Nor are the burns' riders: "Damage over Time amount increases when
targets move", and Enhanced Crimson Flames' extra damage (modelled from the recordings in 0.2.545). A burn's ticks
don't crit or Multi-Hit, as the simulation's damage over time never does.

**What it changes.**

* *Boss fights.* The typical Sorcerer's boss fight goes from 14,887 to 13,703 DPS: Embers and Frostbite were 5.1 % and
  4.4 % of it, and are 0.9 % and 0.8 %. The Ranger's kit presses Griffon Arrow before Tempest Shot, as the recorded
  Rangers do (`kit.ranger.PRESSED_FALLBACKS`). From level 10 its hit and burn add damage: 14,823 DPS at level 10 and
  15,059 at 20, against 14,733 without it. At the typical build's level 1 they cost a little: 14,687. No other class's
  typical or bundled boss DPS changes; the Spiritmaster's Cursed Cloud and Jointstrike: Corrode stay below Combustion
  in its default priority.
* *The bundled boss builds.* The Sorcerer's, as stored, reads 74,000 DPS with the fix (78,525 before). Searched again,
  it takes Soul Freeze in Assault Bombardment's place and reads 78,108. That build reads 82,959 on the code before, so
  its gain over the old build is the search's, not the fix's. The class comparison's typical Sorcerer reads 54,130
  against 50,875: it takes the bundled build's bonus skill levels, which the new search places differently (Robe of
  Earth and Wish of Concentration among them). The Ranger's boss build doesn't change with the fix; it carries no
  Griffon Arrow. Re-evaluated so its typical top build, which carries Griffon Arrow at level 20, reads the burn, it is
  polished a little on the way: 42,303 DPS against 41,946, the same on the code before. Its typical top build reads
  30,176 against 29,707.
* *PvP*, weighted DPS of the bundled builds:

| Class | Before | Now | |
|---|---:|---:|---|
| Assassin | 18,724.3 | 19,322.9 | the same build: Apply Poison |
| Ranger | 16,422.1 | 17,006.7 | searched again (the old build reads 16,984.1, the new one 16,406.8 on the code before): Drill Dart's Bleed, and Concentrated Fire while it bleeds |
| Sorcerer | 23,798.7 | 24,261.1 | searched again: Fire Wall at 20, its Embers 1.9 % of the damage (23,536.5 on the code before) |
| Spiritmaster | 50,410.5 | 50,136.7 | the same build: it applies no burn, so Consecutive Countercurrent no longer lands |
| Cleric | 14,642.8 | 16,322.9 | searched again: Earth Punishment and Voice of Doom at 5, Debilitating Mark's and Chain of Torment's burns 10 % of the damage (13,722.0 on the code before) |

The Assassin's and Spiritmaster's searches found nothing better than their stored builds, which are kept and read as
the code now reads them. No PvP recording checks the burns' values in PvP; they are the boss fights' measure.

The Sorcerer's example in `results/sorcerer_l45`, which the planner and the log review show for the Sorcerer before an
import, kept the class comparison's boss build from before this version, and the numbers it was saved with (78,525 boss
DPS, about 74,000 with the fix), until 0.2.541 made it the class comparison's boss build again: 78,108 boss DPS, with
Hellfire as its one manual key and four macro keys.

### The default priority presses what players press (0.2.542)

Each kit's default priority ends in an always-ready core, and nothing below it comes up:

* Tempest Shot for the Ranger;
* Combustion for the Spiritmaster;
* Incandescent Blow with Onslaught for the Chanter;
* for the Gladiator, Rending Blow and the Smashing Blow of its chain, one of the two always ready.

`kit.common.fallback_to_generic` puts the skills a kit reads from tooltips just before its filler, below that core. The
Gladiator's kit also listed its own damage stigmas after its core. So none of these skills was pressed in a default
rotation. The optimizer's priority search could move them up, but the default priority is what the typical builds, an
imported character's current rotation and the class comparison's typical top build play.

`kit.common.press_before` now moves a kit's cooldown skills above its core where the recorded players press them. The
counts are presses of each skill in the archived recordings' boss fights of 60 s or more; a skill's ticks and chain,
which the log names as casts, count once.

| Class | Moved above the core | Recorded presses | Left below |
|---|---|---|---|
| Gladiator | Its damage stigmas: Lifestealing Blade, Assault Strike, Forced Restraint, Wrath Wave, Fracturing Rush, Blade Toss | Lifestealing Blade in 9 of 60 player-fights, on its cooldown; no recorded Gladiator carried the others | Tenaciousness (32 of 60, see below); Wave Armor (none); Crushing Wave and the other crowd-control skills (5 of 60) |
| Spiritmaster | Flame Blessing; Jointstrike: Corrode from 0.2.543 ([below](#jointstrike-corrode-02543)) | 7 and 8 of 13 | Cursed Cloud, Cry of Terror, Seize Magic (none) |
| Chanter | Guardian Blessing (a buff from level 15, its Wind's Promise option) | 4 of 49, on its cooldown | |
| Ranger | Supporting Fire and Griffon Arrow ([0.2.539](#supporting-fires-orb-02539), [0.2.540](#damage-over-time-in-the-tooltip-reading-02540)) | 18 and 12 of 22 | Ambush Kick, Ensnaring Trap (none) |

Two of the skills recorded players press stayed below:

* *Tenaciousness* makes the Gladiator immune to damage for 3 s. Its level-15 +20 % Attack lasts those 3 s and doesn't
  pay for the press (−0.3 % at level 20), so it is pressed for survival, which a DPS rotation doesn't value.
* *Jointstrike: Corrode*'s reading lacked the Spirit's joint attack and "Increases damage taken from the Spirit by
  10%", both of which the Spiritmaster kit needed to model. Without them it cost 1.8 to 2.8 % of the typical build's
  damage when pressed. 0.2.543 models both and presses it ([below](#jointstrike-corrode-02543)).

Each moved skill, pressed, in the typical build with it in place:

* *Gladiator*: Lifestealing Blade adds 1.7 % at level 1 (the typical build's) and 2.4 % at 20; the other damage
  stigmas 0.2 to 1.5 %.
* *Spiritmaster*: Flame Blessing adds 0.2 % at level 1, 3.0 % at 10 and 6.1 % at 20.
* *Chanter*: Guardian Blessing adds 3.0 % at levels 15 and 20, pressed every 120 s where it came up once a fight.

The typical builds: the Gladiator's boss fight goes from 11,976 to 12,176 DPS and the Spiritmaster's from 15,822 to
15,855; no other class's changes.

The bundled boss builds don't change: their optimized priorities already pressed these skills. Searched again, the
Gladiator's and the Spiritmaster's searches found better builds (33,231 DPS against 32,824, and 25,814 against
25,125), but each reads the same on the code before. Those gains are the search's, not this change's, so the stored
builds are kept. The Chanter's search found none better (45,221 against 45,258).

What changes is each class page's typical top build played with the default priority. The class comparison's typical
column doesn't use it; it takes that build with its rotation optimized. The Gladiator's goes from 30,414 to 30,715, the
Chanter's from 26,977 to 28,469 (Guardian Blessing on its cooldown), and the Spiritmaster's stays at 18,029. These are
computed as the report computes them, which reproduces the stored values on the code before. The optimized rotation's
search starts from the default priority, so the Chanter's typical column moved too, which 0.2.543 corrects
([below](#jointstrike-corrode-02543)).

### Jointstrike: Corrode (0.2.543)

Until 0.2.543 the Spiritmaster's kit read Jointstrike: Corrode from its tooltip (`kit.common.fallback_to_generic`). The
reading took its hit and, from 0.2.540, Corrode's burn, but neither the Spirit's joint attack nor Corrode's "Increases
damage taken from the Spirit by 10%". Pressed, it cost damage, so the default priority left it below Combustion
([above](#the-default-priority-presses-what-players-press-02542)), though the recorded Spiritmasters press it in 8 of
their 13 boss fights.

The kit now models it (`kit.spiritmaster._corrode`):

* *Its hit*, Fire, at the tooltip's value.
* *Corrode's burn*: the tooltip's total over 20 s, a tick a second. Level 20's "+10s Corrode effect duration" adds ten
  ticks. The recorded burns tick a second apart for about 20 s.
* *The Spirits' hits take more*: every hit of a Spirit (its skills and basic attacks, the joint attacks, the Ancient
  Spirit's) deals 10 % more while Corrode lasts, 25 % from level 5 ("+15% extra damage taken from Spirit during
  Corrode"). The damage model adds it to the target's damage taken for the Spirits' hits only (`vuln_pet`).
* *The joint attack* of the Spirit present, valued as Jointstrike: Destructive Attack's, lands on the corroded target,
  so it takes the bonus too.
* *A press takes 0.35 s*, measured as the kit's other action times are
  ([Measured action times](#measured-action-times-02307)): the median time from a press to the player's next press is
  0.351 s over 27 recorded presses by 8 Spiritmasters in 3 boss fights. Pooled the same way, Jointstrike: Curse's
  presses give 0.45 s, against the 0.46 s the kit has had since 0.2.307. Before, the press took the 1.00 s the kit
  estimates for its other stigmas.

The recordings show the bonus, loosely: the Spirits' skill hits that land inside Corrode's 20 s are 1.14 to 1.40 times
those outside it (median non-critical hits of three Spirits' skills). Other buffs overlap Corrode's windows, so this
doesn't measure the 10 % or the 25 %.

The default priority presses it on its cooldown just before the summons, after Dimensional Control and Elemental
Fusion, so the Spirits' skills on arrival land inside it. Pressed there, the typical build (15,855 boss DPS without it)
gains at every level, where pressing it later in the priority does less:

| Corrode's level | 1 (the typical build's) | 5 | 10 | 20 |
|---|---|---|---|---|
| Before the summons (0.2.543) | 15,875 | 16,264 | 16,295 | 16,684 |
| Before Jointstrike: Curse | 15,855 | 16,221 | 16,248 | 16,622 |
| Before Combustion | 15,839 | 16,179 | 16,204 | 16,633 |

(0.2.543 gave this table, and the typical build's 15,867 below, as measured before the joint attack landed on the
corroded target; corrected in 0.2.544.)

**What it changes.** Only the Spiritmaster's boss numbers; every other class's typical and bundled boss DPS, and the
Spiritmaster's PvP build (50,136.7), read as before. The PvP mode reads Corrode from its tooltip as it did.

* *The typical build*: 15,855 to 15,875 boss DPS.
* *The bundled boss build*, searched again, takes Corrode at level 7 (1 before) and the Ancient Spirit at 15 (16),
  and presses Corrode after Elemental Fusion, before the Fire Spirit's summon: 27,098 boss DPS against 25,125. Corrode's
  hit, burn and joint attack are 1.7 % of its damage, and the Spirits' hits 41.0 % (37.8 % in the old build). The same
  build reads 24,828 on the code before, below the old build, so the gain is this change's.
* *The class page's typical top build*: 18,667 boss DPS with the default priority (18,029 before) and 19,543 with its
  rotation optimized, the figure the class comparison shows.

**The class comparison's typical column, corrected.** That column is the typical top build with its rotation
optimized, a search that starts from the kit's default priority, so it moves when the kit or that priority does. Two
classes' stored figures weren't recomputed when theirs moved:

* *Spiritmaster*: 18,668 is the 0.2.537 figure. Flame Blessing's timed proc (0.2.538) made it 18,873, and the burns
  (0.2.540) 18,848, on the code before this change. With Corrode it reads 19,543 (22,518 on the dummy).
* *Chanter*: 33,439 is the 0.2.541 figure. 0.2.542's default priority, with Guardian Blessing on its cooldown, starts
  the search elsewhere, and it finds 33,255 (37,272 on the dummy). The Chanter's bundled build is +36.1 % over it
  (+35.3 % before).

Every other class's stored figures reproduce exactly on this code, as do all eight classes' bundled builds.

### Multi-Hit on procs (0.2.544)

0.2.382 found that passives', theostones' and echoes' hits never multi-hit, but left the model giving every direct hit
the Multi-Hit chance ([Multi-Hit from the recordings](#multi-hit-from-the-recordings-02382)). The kits have since
tagged more hits as procs (`"proc"`): Flame Blessing's and Enhanced Embers' and Frostbite's extra hits, and the
attacks of the summons read from tooltips (Noble Aura and Supporting Fire's orb, `kit.generic._summon`).

**What the recordings show.** The ten fight captures of the diagnostics archive, replayed through the meter, give
every damage record with its extra hits. An attacker's class comes from its own skills' ids, a summon's from its owner
(`engine.summon_owners`):

| Hits | Records | With a Multi-Hit |
|---|---:|---:|
| Pressed skills and their chain steps | 67,765 | 37 % |
| Passives', Empyrean Lord's Grace aside | 12,944 | 7 |
| Empyrean Lord's Grace | 1,624 | 427 (26 %) |
| Noble Aura | 602 | 0 |
| Supporting Fire's orb | 360 | 0 |
| Flame Blessing's extra hits | 90 | 0 |
| Enhanced Embers' and Frostbite's extra hits | 331 | 0 |
| Fire Wall's own hits while it stands | 343 | 14 % |
| The Spirits' skills | 1,086 | 25 % |
| The Spirits' basic attacks | 885 | 23 % |
| Theostones | 1,922 | 2 |
| Damage over time | 16,405 | 0 |

Enhanced Embers' and Frostbite's hits are recorded under Fire Wall's and Cold Storm's own ids: these are the ones after
the wall is gone, or after the storm's first hit, which nothing else deals. Fire Wall's own hits while it stands,
its first among them, multi-hit as the Sorcerers' pressed hits do.

The Water and Wind Spirits also send records under a second family of ids (16990002, 16990003, named basic attacks
too), 890 of them in the captures, 2 with extra hits. They are not damage. Each lands on the Spiritmaster, one for
each of the Spirit's basic attacks that lands on an enemy (the Wind Spirit's 61 for 61 and 34 for 34, the Water
Spirit's 19 for 21 and 9 for 9 in two captures). These are the summons' tooltips' restores, "each time an attack
lands":

* *The Wind Spirit* "restores 1.5% of the Spiritmaster's HP". Its records read 68 to 258, by the player.
* *The Water Spirit* restores MP. Its records read 20 in every capture.

The game sends these restores in the layout of a damage record. The meter's fights leave them out (none in a replayed
capture's nine fights, as in the archive's 0.2.307 exports), and the kit counts none of them as damage, rightly.
(0.2.544 first described them as Spirit hits the kit doesn't model; corrected the same day.)

**What the model does now.** `model.damage.expected_hit` gives a hit tagged `"proc"` no Multi-Hit chance, the
buffs' that land every Multi-Hit whole included. That covers every passive's hit in the kits, the generic reading's
procs, Flame Blessing's and Enhanced Embers' and Frostbite's extra hits, and Noble Aura's and the orb's attacks.
Empyrean Lord's Grace is tagged `"multihits"` (`model.stats.MULTIHIT_PROCS`) and keeps the chance, in the Cleric kit
and in the PvP mode's reading alike. A certain Multi-Hit (`"multi"`) stays as it was. The Spiritmaster's Spirits are
summons of their own (`"pet"`, not `"proc"`) and keep the chance, as recorded. The Brawler's procs, which no recording
shows, are taken as the other classes' passives.

**What it changes.** Every class reads a little lower. The Ranger drops most: its Supporting Fire orb and its
passives had the Multi-Hit chance, and inside Bow of Blessing they also had its whole Multi-Hits. Next is the Gladiator,
whose Murderous Burst had Zikel's Blessing's.

| Class | Typical build, boss DPS | Bundled boss build | Bundled PvP build (weighted) |
|---|---|---|---|
| Gladiator | 12,176 → 12,169 | 32,824 → 32,734 (−0.27 %) | 26,182.3 → 26,069.8 (−0.43 %) |
| Templar | 13,281 → 13,273 | 44,018 → 44,002 | 15,375.7 → 15,367.8 |
| Assassin | 11,983 → 11,974 | 33,496 → 33,481 | 19,322.9 → 19,317.4 |
| Ranger | 14,687 → 14,572 (−0.79 %) | 42,303 → 41,778 (−1.24 %) | 17,006.7 → 16,564.7 (−2.60 %) |
| Sorcerer | 13,703 → 13,692 | 78,108 → 78,043 | 24,261.1 → 24,240.3 |
| Spiritmaster | 15,875 → 15,867 | 27,098 → 27,097 | 50,136.7 → 50,132.9 |
| Cleric | 10,702 → 10,695 | 30,755 → 30,725 | 16,322.9 → 16,297.1 |
| Chanter | 12,998 → 12,992 | 45,258 → 45,230 | 38,353.8 → 38,324.9 |

The bundled builds are re-evaluated as they stand: the same builds and priorities, with every number as this code
reads it, the class comparison's typical column included (the Ranger's 29,725, against 30,176). Searched again, the
Ranger's builds find nothing better: its boss build 41,091 against the stored build's 41,778, its PvP build 16,515.9
against 16,564.7.
The Sorcerer example (`results/sorcerer_l45`) follows the class comparison's Sorcerer build again (78,043).

### Burns and options with no number (0.2.545)

The tooltip reading skipped three damage effects because their tooltips give no number or no interval:

* *Wave Armor* (Gladiator): "Deals {0}-{1} Damage over Time to up to 4 enemies within 3m of the caster for {2}". With no
  interval, the reading took its value for one hit on the cast. It's now a burn of that total over its time (10 s,
  20 s at level 20). It ticks once a second (`kit.generic.DOT_DEFAULT_EVERY`), as all twelve burns the tooltips do time
  tick. No recorded Gladiator pressed it. Its ticks ignore the boss's Defense, as every burn's do, where the hit's
  small flat value lost much of itself to it. Pressed before the typical build's core, it deals 0.91 % of the damage at
  level 1 (0.49 % as a hit) and 1.46 % at level 20 (0.65 %). Its options for its time (Experienced Counterstrike's and
  Murderous Burst's x1.5) and its press stay as they were: a skill whose only damage is its burn is a damage skill.
* *Enhanced Crimson Flames*, Griffon Arrow's level 15 (Ranger): "Extra damage when hit while afflicted with Crimson
  Flames". One recorded Ranger had it, over 10 of its burns. While the burn lasted, each of the Ranger's hits landed
  an extra Griffon Arrow hit: 242 in all, a median 0.64 s apart (tenth percentile 0.51 s). A median one was 6.84 of the
  burn's ticks, a tick a tenth of the burn's tooltip value, and 3 of the 242 multi-hit. The reading now lands one on
  each of the caster's hits while its burn lasts: 0.68 of the burn's tooltip value, at most one every 0.64 s, as a
  proc (`ENHANCED_DOT_FRAC`, `ENHANCED_DOT_ICD`). The arrow's own hit, which lays the burn, doesn't set one off. In the
  recorded Ranger's fights the extra hits were 14.1 % of its damage in the 21 s after each arrow, about 6 to 7 % over
  a fight with an arrow every 45 s. The typical Ranger's, with the arrow at level 15, read 7.7 % of its damage.
* *Deadshot*'s level 16 (Ranger): "Extra damage on landing [Deadshot]". The kits value an "extra damage" option with
  no number at 30 % (Burst Arrow's, Ruinous Blow's, Pummel's). Deadshot's had been left out of the Ranger kit, and of
  the PvP mode's reading, whose rule read "Extra damage on hit" only.

Three other options read as extra damage but aren't. The Brawler's Time Bomb (level 15) and Discharge Energy (level
20) change where the hit lands: at the caster, or around the target. Judgment's and Dark Crush's need an Impact-type
status, which a boss doesn't take.

**What it changes.**

* *The typical builds* don't change: none carries Griffon Arrow at 15 or Deadshot's level-16 option, or presses Wave
  Armor in its default priority. With the arrow at 15 or 20, the typical Ranger reads 15,959 and 16,256 boss DPS,
  against 14,730 and 14,943 on the code before. Its Enhanced Crimson Flames are then 7.7 and 8.1 % of its damage.
* *The Ranger's bundled builds*, searched again, take Griffon Arrow at 20. The boss build reads 42,954 DPS (41,778
  before) and the PvP build 18,486.3 (16,564.7). The same builds read 38,714 and 16,262.3 on the code before, below the
  old builds, so their gains are this change's. The class comparison's typical Ranger takes the new build's bonus
  skill levels: 37,406 with its rotation optimized (29,725 before), so the bundled build leads it by 14.8 % (40.5 %).
* *The Gladiator's builds* are re-evaluated as they stand. Its searches found better builds (boss 33,207, PvP
  26,416.6), but those also read higher on the code before (33,109 and 26,334.8, against the stored 32,734 and
  26,069.8), so those gains are the search's. The boss build reads as before: its priority doesn't reach Wave Armor.
  The PvP build, which presses it, reads 26,093.0 (26,069.8).

### Bundled builds searched again (0.2.546)

A model change's search keeps a better build only when the change is what makes it better. A build that also reads
higher on the code before is the search's own find, and waits for a refresh of its own. 0.2.545's searches found two
such builds for the Gladiator. This refresh takes them, and searches the Spiritmaster's boss and PvP builds again on
the same code.

* *Gladiator, boss*: 33,207 DPS (32,734 before). Wave Armor goes to level 20 (15) and is pressed early in the priority,
  for its burn ([above](#burns-and-options-with-no-number-02545)) and for its x1.5 Experienced Counterstrike and
  Murderous Burst over its 20 s. Lifestealing Blade goes to level 15 (20). The skill points move to Aerial Snare and
  Ankle Slice (level 20 each) from Sword Aura Rampage (5). The class comparison's typical Gladiator takes the new
  build's bonus skill levels and reads 31,939 with its rotation optimized (31,948 before), so the bundled build leads
  it by 4.0 % (2.5 % before).
* *Gladiator, PvP*: 26,416.6 (26,093.0 before). Wave Armor at 19 (16), Fracturing Rush at 10 (15).
* *Spiritmaster*: searched again, its builds find nothing better (boss 26,789 DPS against the stored 27,096, PvP
  49,912.6 against 50,132.9), so they stay.

### Personal multi-scenario optimization

Personal character search can use its primary scenario or an equal-weight pair within the same mode. Frozen gear, Genus lines, point budgets and HP/trained-skill reserves are shared across scenarios. Current-build specialties and priority are evaluated with the same selected objective before comparison. Full weighted simulations score specialty/stigma choices, skill curves and priority changes; weighted finite-difference slopes guide approximate board proposals before full-score acceptance. Results preserve both component DPS and combined modeled DPS. Higher combined damage does not guarantee higher primary damage, survivability or PvP win probability. Ancillary skill-share, macro and sensitivity views remain primary-scenario views.

## Canonical preset comparison policy

Community comparison policies, generation and server evaluation use bundled class, hit-profile and common-loadout data. Local synchronized copies continue to supply personal planning. Their loader caches are separated, and comparison scope is restored after each call; user settings and storage remain available. Actual model/data mismatches still reject submission and identify the differing policy fields.

The versioned canonical preset evaluator compares allocations within one class, combat mode and scoring scope. It uses a common median loadout and, on a server with budget reports, the highest skill, stigma and crystal-board Daevanion points and bonus skill levels its contributors reported for the class (policy version 2); without reports, fixed example budgets of 203 Skill, 30 Stigma and 360 crystal-board Daevanion points (version 1). These are comparison resources, not verified game maxima. Over-budget submissions need a separate optimization under these resources; they are not silently trimmed into a different build.

PvE weights the 180-second boss and dummy damage scenarios equally. PvP weights the 180-second stationary player proxy and 30-second burst proxy equally. The score is the arithmetic mean of the two modeled DPS values, not a percentile, user rating or win probability. Personal gear, Genus, HP reserves and trained skill constraints are not shared comparison inputs. Learned calibration is disabled.

Bundled PvP examples come from the community comparison's own search (`community_comparison.search`, 0.2.384) under a version-2 policy with the class's highest reported budgets: separate sustained and burst allocation searches, then the stronger refined on the weighted objective, each with one optimization iteration and personal calibration disabled. All three allocations are reevaluated with the same weighted objective, and only the strongest is published per class. Search objective, iteration count, score components and frozen common loadout are retained. This three-candidate search does not establish global optimality.

The scope fingerprints the scoring-model revision (separate from capture/UI application versions), class data, hit profiles, common loadout, budgets, durations and weights. A different scope requires reevaluation. The best eligible evaluated candidate can become canonical; that does not establish a global optimum or a competitive PvP build. Mode-scoped storage records one current winner per comparison scope. Planner synchronizes bounded, validated common-loadout snapshots from the configured server and labels cached comparisons separately from examples. The server owns scoring; clients display its components and policy rather than substituting a score from a different local model.

### Weighted contribution search

Anonymous common-loadout contributions start with independent searches for each mode's two scenarios, then refine the better seed against their equally weighted modeled DPS. Skill/specialty/stigma comparisons, point polishing and priority search use both full-duration simulations. Crystal-board proposals use weighted separable skill curves and finite-difference stat weights; timing slopes retain the existing per-scenario rotation approximation. Full weighted evaluation accepts or rejects the proposal. The final candidates are independently scored under the same policy and the best is retained, including either original seed.

The saved contribution records search revision, objectives and candidate scores. A changed scoring scope or search revision regenerates it. This local search does not establish a global optimum. Personal optimizations and their HP/skill reserves are separate. Experimental PvP remains a damage proxy; weighted damage is not a survivability or win-probability score.

## Manual Genus Insight

Character optimization reads the saved inventory's manual Genus analysis lines by default. Both the current-build score and optimized build use the same frozen loadout component, including comparison scenarios and baseline builds. The official character import is unchanged; it does not supply Genus allocations. Saved reports retain levels, slots, values, mode, assumed mix and excluded effects.

PvE scales genus-specific stat lines by a user-assumed enemy mix (equal Cogni/Fera/Natura/Varian by default). This is a weighted-stat approximation: nonlinear effects are not simulated separately for each enemy genus. PvP includes supported general damage stats and excludes genus-specific effects because their applicability to players is unverified. Unsupported effects, defensive lines and owned collection effects contribute no modeled benefit.

Optimization holds rolls fixed while selecting other allocations. Reported line contributions remove one line from the final build using its existing rotation; contributions are conditional and not additive. They do not represent reroll probabilities, costs or guaranteed obtainable replacements. Genus-dependent personal builds are not submitted to common-loadout presets.

### Genus coverage and candidate evaluation

Advice and character optimization share effect validation and mode/primary-stat filters. Advice includes saved modeled Genus stats in its base loadout. Per-line contributions remove one modeled line without changing rotation; unsupported/defensive effects have no damage estimate. Single-slot candidates replace the old line in an unlocked catalog damage slot; missing target lines require an explicit empty-slot assumption. No synthetic tenth slot, additive candidate total, ownership, reroll cost or defensive equivalence is inferred. Five-genus coverage retains missing levels/lines distinctly from zero and known locked slots.

Point budget provenance separates observed allocations, selected available totals and assumed unspent balances. Current profile allocations, saved user totals and level-based examples do not establish maximum progression or available unspent points. Personal saved results retain these assumptions alongside the Genus snapshot.

## Recorded combat pressure

Encounter insights use normalized retained effects. For each friendly source/recipient and metric, a rolling window finds the greatest gross amount over 1, 3 and 5 seconds, including both endpoints; equal maxima keep the earliest ending window. Window starts are clipped to encounter start or the latest recorded actor death. Effects exactly at that actor's death timestamp are excluded from windows because same-time ordering is unknown. Missing death markers can join lives; missing packets or attribution can understate amounts. Incoming ability totals include all retained in-range damage, including death-time effects, and do not infer killing blows or avoidability.

Incoming windows report recorded healing received separately, without subtraction or effective-healing claims. Imported buff intervals are clipped and unioned per recipient/buff; overlapping damage includes that recipient's own outgoing effects in half-open intervals `[start, end)`. Pets remain separate, and overlapping buffs can each contain the same damage. This establishes temporal overlap rather than causal buff contribution. Each detailed section is capped at 100 rows before display filters and exposes omissions. Evidence coverage reports retained counts and unsupported protocol fields; zero records do not prove absence. Derived summaries do not change ranking eligibility, comparisons or optimizer learning.

## Damage optimization with an HP reserve

My Character → **Survivability** preserves the character's imported flat **HPMax** contribution from the four optimized crystal boards by default. The existing DPS objective stays primary inside the set of allocations meeting this floor. Skill, stigma and Daevanion budgets and board connectivity remain enforced. A stricter minimum can trade some modeled DPS for more crystal HP. Disable preservation and leave the minimum/scenarios empty to use the previous damage-only objective. This is an HP-node constraint, not a full survival simulator.

Optional scenarios describe one hit followed by sustained pressure. Enter current in-game maximum HP and up to eight encounter/opponent assumptions: **hit damage after mitigation + max(0, incoming DPS − assumed sustained HPS) × seconds + positive HP reserve**. The largest requirement sets the floor. HPS never absorbs the initial hit. Estimated total HP is entered current HP plus the flat node-HP change; percentage modifiers and passive/gear changes are not modeled. Headroom is a scenario proxy, not verified effective HP, guaranteed survival or win probability. Confirm final HP in game.

Settings persist per selected character in this browser. Saved Results/build JSON/Markdown retain assumptions and the assessment. Infeasible requests report an error without publishing a lower-HP fallback. Solver limits can prevent finding an allocation even when one exists. Damage-only stat priorities, baseline comparisons and Gear & Advice do not validate survival; constrained builds are not submitted as community damage presets.

PvP supports a manual multi-opponent **incoming-pressure** envelope, not optimized opponent-build combat. Next modeling work: resolve official current/historical opponent gear with provenance; evaluate outgoing damage and adverse matchups; include verified defensive skill, CC, mobility and coefficient rules before scoring them. Those metrics are explicitly unavailable here. Mitigation and tactical coefficients are not inferred from these manual scenarios.


### Timed pressure assumptions

Personal incoming-pressure scenarios can include up to eight named defensive, control or movement windows. All percentages and timings are user assumptions. Within the scenario window, each interval uses `incoming DPS × (1 − strongest active reduction) − active healing HPS`. The running ongoing deficit is floored at zero; its maximum determines the pressure component of the HP requirement. Interval boundaries include all reduction and healing starts and ends. The initial burst is added separately and is never reduced by these windows. Overlaps do not add or multiply reductions.

Results retain a reference with identical healing and no added reductions. This is sensitivity analysis, not a calibrated tactical model: skill availability, casts, cooldowns, immunity, chance of control/avoidance and outgoing damage opportunity costs are not inferred. Optional linked skills/effects are unioned with personal reserves at optimizer construction and validated against the same budgets and effect-slot limits. Stricter trained minimums win; effect sets are unioned. Stigma links keep their slots equipped. No link is dropped because its window has zero duration or lies outside the scenario. This guarantees allocation availability, not the assumed pressure reduction or successful use. An additional no-reduction scenario can constrain the same build for failed execution or immune opponents.

Optional **assumed effective cooldown** checks reuse of a linked skill within each scenario. Blank means unknown, not verified available; zero imposes no reuse gap. All skills start ready. Positive-duration, positive-reduction windows count as activations; entries sharing the same start count once. The largest entered cooldown for that skill applies when assumptions differ. Reuse before that cooldown is rejected. Scenarios are alternative encounters and are checked separately. Saved Results and Markdown retain starts, the shortest reuse gap and the assessment. These are user-entered effective values: review them after gear or cooldown-reduction changes. Charges, resets and shared cooldown groups are not modeled. Explicit outgoing action-time assumptions are entered separately.

### Timed optimized-opponent pressure

Final optimized results retain complete expected hit times and damage for both evaluated damage scenarios. Recording these traces is disabled during the optimizer's repeated scoring evaluations and does not change the damage objective. Imported traces are bounded to 50,000 hits, validated for finite chronological values and matching duration/total/DPS, and rejected rather than truncated. They are user-supplied model evidence, not authenticated combat telemetry.

The timed opponent import selects a fixed-length greatest gross-damage window before applying the user's healing/pressure reductions. Its hits are instantaneous; simultaneous hits are summed, continuous healing reduces accumulated deficits without banking excess, and reduction intervals are half-open. The strongest overlapping reduction applies to each timed hit and any additional continuous pressure. A separate manual initial hit is added independently. The maximum deficit plus the positive HP reserve defines the required HP proxy. Up to eight scenarios contribute independent constraints; their largest requirement sets the crystal-board HP floor. This is not a worst-case search over every tactical alignment, stochastic critical outcome or opponent response. Legacy average-pressure imports remain explicitly available.

### Outgoing action-time assumptions

Personal PvE and PvP optimization accepts up to eight explicit pauses for defense or movement. Enter starts (0–3600 seconds) and durations (0–120 seconds) on one fight’s outgoing rotation clock. Each damage scenario applies the schedule once, clipped to its duration; overlaps use their union. A schedule covering an entire scenario is rejected. Incoming pressure scenarios have independent clocks and are never automatically copied.

The simulator chooses actions that finish before each pause and waits through it. Previously scheduled hits, DoTs and pet damage still resolve, and cooldowns and regeneration continue. Candidate builds, rotation search, stat weights, macros and the current-character comparison use this schedule. Community damage references remain unpaused; they are not equivalent tactical comparisons. Saved Results, exports and reconstructed reports preserve the assumptions.

Optionally link each outgoing pause to a catalog active skill or stigma and a supporting effect. Linked minimums merge with incoming-window links and separate reserves: the strictest trained level wins and effects are unioned within the same point and slot budgets. Passives cannot be outgoing action links. Zero-duration and clipped-out entries still retain their requested allocation; only positive-duration windows starting before a damage scenario ends count as assumed uses in that scenario.

An optional **assumed effective cooldown** checks the spacing of those uses independently for each outgoing damage scenario. Blank remains unknown; zero imposes no gap. Same-start entries represent one assumed use; the largest entered cooldown for a skill applies, including assumptions on clipped-out entries. Reuse before that assumed cooldown is rejected. Saved Results and Markdown retain linked requirements, per-scenario starts, shortest reuse gap and unknown/satisfied status. Incoming pressure clocks stay independent. Reuse checks alone do not alter offensive cooldown availability. **Reserve cooldown in rotation** opts into an explicit exclusion for each linked positive-duration use before the scenario ends; an entered cooldown is required. Matching uses share the kit's explicit cooldown groups. Offensive casts are held if their modeled cooldown or the entered assumption (whichever is larger) would overlap the upcoming use. The group is excluded from the use start until the entered cooldown expires afterward. Reset hooks do not shorten that fixed exclusion. Conflicting assumed uses in an explicit shared group are rejected. Same-start uses in a group count once with the largest entered cooldown.

Saved current/optimized results and Markdown identify matched action keys/groups or **no matching modeled action**. Missing kit actions are not treated as a successfully reserved cooldown. Cross-skill hooks and resource readiness are not verified; an exclusion is not proof of tactical availability. These exclusions do not execute the tactical skill, consume MP, apply damage/shields/CC, establish success or discover unrecorded shared groups and charges. Old schedules default to no rotation reservation; explicit unavailability windows still apply.

These pauses model unavailable offensive time, not an actual defensive skill: tactical MP, cooldowns, shields, crowd-control success and movement outcomes still need verified rules. Empty schedules preserve the default damage model.

### Trained skill and stigma reserves

My Character → **Retain trained skills and equipped stigmas** optionally sets minimum purchasable levels for active/passive skills and currently equipped stigmas. A reserved stigma stays equipped. The optimizer maximizes modeled damage within these floors and the point/slot budgets; infeasible requests produce an error. Settings persist per character and apply to both PvE and PvP. Saved Results, build JSON and Markdown retain the minimum and selected levels. These personal builds are excluded from community damage preset comparisons.

Skill minimums apply to trained levels. Reserved supporting effects additionally constrain effective levels for their catalog unlocks and selection slots. The joint allocation can fund these with trained points, fixed gear bonuses and connected Daevanion nodes within the same budgets. Other specialties and bonuses may change. A feasible seed is required before searching damage; the final allocation and point-polishing moves must preserve the required effective levels. Infeasible or unconfirmed solver allocations are rejected without an unconstrained fallback. Use utility skills manually when absent from the suggested rotation. Reserving a defensive or movement skill does not simulate its tactical use, CC, shields, opponent defenses or win probability; damage baselines remain unconstrained references, while personal stat priorities use the selected scenarios and explicit outgoing pauses.

## Assumptions and limitations

The model does not reproduce movement or boss mechanics, complete party interactions (optional buffs can be supplied via `Scenario.buffs`), verified opponent-specific PvP combat, verified per-genus pet combat interactions, Power Shards, or content beyond its modeled level range. An HP-node reserve does not fill these gaps.

| Item | Value | Where |
|---|---|---|
| Base animation times | measured from recorded casts where enough presses exist (Flame Arrow step 0.73 s, Blaze 0.33 s, Firestorm 0.56 s, Hellfire release 0.56 s); the Hellfire charge (0.5 s per level) and a few rarely pressed skills are estimates — see *Measured action times* | `kit/sorcerer.py: TIMING` |
| Flame Arrow chain multipliers | 1.00 / 1.12 / 1.33 (A2DIL share ratios) | `ASSUME` |
| Blaze "delayed damage" size | 30 % of the main hit | `ASSUME` |
| Hellfire "Fire DoT" size | 25 % of the hit over 10 s | `ASSUME` |
| Enhanced Embers / Frostbite | one extra hit of the whole Embers/Frostbite value per landed attack, 1 s ICD: the size of the recorded hits after the wall and the storm (a burn's tick is a tenth of that value, [0.2.540](#damage-over-time-in-the-tooltip-reading-02540)) | `ASSUME` |
| Base MP at 45 | 2,500 (+gear, +Robe of Earth %) | `run.py` |
| Gear rolls | expected value of each item's random roll pool | loadout JSON |
| Loadouts | `*_l45_global_median` = most common gear of top tracked global players; `sorcerer_l45_geared` = first-month upgrade target (Rupture Tome +10, Bakarma Guard +10, Aulamus +10, Abyssal Bracelets +10, Unbound by Genus + Empty Closet, 5 Unique arcana +5) | `data/global/loadouts/` |
| Crit curve at low crit | TW logistic, extrapolated below its measured range | `model/stats.py` |

The report's **sensitivity** section perturbs every animation time by up to
±25 % and re-optimizes the rotation; a small loss for the fixed recommendation
means it is robust to these unknowns.

## Validation and sensitivity

The following are historical Sorcerer comparison examples for the bundled dataset, not a current guarantee for every class, build, gear set or encounter.

* Simulated Sorcerer damage shares match the A2DIL top-KR dummy logs closely
  (Hellfire ~20 %, Fire Wall ~15 %, Cold Storm ~10–12 %, Blaze ~11–14 %,
  Firestorm ~8–10 %, Flame Arrow chain ~7 %, Delayed Explosion ~1.6–2 %).
* The optimizer's stigma pick matches the global top-player majority
  (Element Enhancement, Fire Wall, Delayed Explosion, Cold Storm — metabot).
* The global "most common" Daevanion board spends 351 of the 360 points.

## Combat-log evidence

Combat review describes retained observations separately from simulated expectations. Recorded effects are not proof of cast starts, complete capture or authenticated game results. Missing telemetry remains unavailable. Linked pets retain their source IDs when totals are grouped with their owner.

See the [user guide](user-guide.md) for matched comparison cohorts, ranking eligibility, privacy and review controls.

## Estimated buff contribution (0.2.307)

The log review's **Buff contribution** tab splits each player's damage the way rDPS does (an idea
FFLogs popularised): the part of their hits that came from other players' damage buffs and debuffs
moves to whoever cast them. *Buff-adjusted DPS* is a player's DPS without what others gave; *rDPS*
adds back what their own buffs gave others, so the party's total is unchanged. It is an estimate and
is **never used for rankings or parse percentiles**; it stays that way until the check below agrees
with the estimate across enough fights. `aion2calc/combat/contribution.py` computes it.

**Recorded:** each credited effect's window, who applied it and who it was on (live meter 0.2.306 or
later), and every hit inside those windows.

**Estimated:**

* **Which buffs.** Only those whose effect on damage is a known number in the boost formula: the PvE
  Damage Boost auras Undefeated Mantra and Light of Protection (10.5–22.5% by level; they do not
  stack with each other, so the stronger applies), the party PvE Damage Boost on block from Fury and
  Experienced Counterstrike (likewise exclusive), and the enemy PvE Damage Tolerance cuts from Chain
  of Torment (5% at every level) and Earth's Promise (5.4% upward by level; not while Chain of Torment
  is up). One buff from several casters applies once and its credit is shared. Defense cuts (Blade
  Toss, Debilitate, Defense Break, Executing Blade, Fracturing Blow) need the boss's Defense, and
  Combat Speed buffs (Power of the Storm) change how many hits land, so neither is credited.
* **How big.** The value at the caster's skill level, from the official profile uploaded with the log
  when it lists the skill, else (for a stigma aura) from the effect record, else the typical top
  player's level. The effect record's level is inferred, not a published rule. An effect id is the
  skill variant × 10 plus a stack digit, and a stigma aura's variant carries the level band it has
  reached (`x1` = levels 5–9 … `x4` = 20–24, taken at the band's middle). In the diagnostic captures
  the digit took several values across 17 casters, followed combat power where that is known (three
  casters), differed between one player's stigmas, and matched the level implied by Power of the
  Storm's duration; in the log server's uploads it held the level the caster's profile lists in 36 of
  37 cases. A passive's variant does not carry its level (0.2.319): Fury's was `01` for casters whose
  profiles list levels 6–17, Experienced Counterstrike's `07` for levels 9–16 and Earth's Promise's
  `01` for levels 12–16, so a passive takes the profile's level or the typical one.
* **How much of a hit it made.** The boost bucket is additive (`1 + B + X − tolerance`, see
  [Damage calculation](#damage-calculation)), so a +X% buff made `X / (1 + B + X − tolerance)` of a hit
  landed with it. `B`, the player's other damage boosts, is not recorded: it is the typical build's for
  their class (0.07–0.26). Each uploader's own `B`, computed from their official profile, gives nearly
  the same estimate (below). The Damage Tolerance is 30% against a boss and 10% otherwise, the
  optimizer's scenario values. A player's own buff on themselves is their own damage. Pet hits are not
  adjusted, because whether party buffs reach pets is not known.

**The check.** For each credited buff group, the same player's *plain* hits with one skill on one
target (no critical, double, perfect or periodic damage, and none during a break window, which
multiplies everyone's damage) with only that group up are compared with those landed with no credited
buff up, and the measured gain is set against the gain the estimate predicts for the same hits. The
target is part of the comparison since 0.2.319: a skill's hits on a boss and on its adds differ in
Defense and Damage Tolerance. One fight rarely holds enough hits without a buff, so
`python -m aion2calc calibrate --buffs <logs or folders>` pools many.

On the supplied captures:

* **Party PvE Damage Boost on block** (Experienced Counterstrike, at the level 7 its effect id was
  then read as) measured **+6.7%** against **+8.5%** estimated, over 345 hits with it and 1,122
  without (Vakron).
* **The auras** are not settled. A Transcendent Bakarma fight agreed (+22% measured, +17% estimated)
  on only 33 hits. Four Deus Research Base fights measured +5.5% against +24% (502 hits with an aura,
  66 without), but their unbuffed hits fall in a few short windows of the fight, so a phase effect
  cannot be ruled out.

On the log server's uploads (0.2.315: 14 fights with a comparison in nine logs from meter 0.2.306 or
later):

* **The auras** measured **+8.9%** against **+16.5%** estimated, pooled over 44 player-skill pairs
  with 1,148 hits with an aura and 520 without. The fights scatter from −6% to +31% (one of them
  +195% on 11 hits), and only three come within a few points of the estimate. With the Deus fights
  above, the estimate is about twice what the auras measure. A larger share of other damage boosts
  in the same additive bucket than the typical build's would shrink each aura's part in this way;
  the uploads do not record those boosts.
* **The block buff** and **the tolerance cut** have one fight each (−3.7% against +10.6% on 38
  hits; −5.0% against +12.0% on 217).

0.2.317 re-ran the check on the 42 uploads from meter 0.2.306 or later (26 fights with a comparison):

* **The auras** measured **+5.6%** against **+16.2%** estimated, over 25 fights, 70 player-skill
  pairs, 2,349 hits with an aura and 849 without: about a third of the estimate. Boss hits alone give
  the same (+5.1% against +17.1%, 17 fights), so the mix of boss and add targets (30 % and 10 %
  Damage Tolerance) is not the cause. The uploaded official profiles list the players' primary and
  deity stats but not their damage boosts, so the typical build's boost bucket stays the leading
  suspect.
* **The block buff** still has one fight, **the tolerance cut** two (−1.8% against +11.8%, 282 hits).

0.2.319 re-ran it on 100 logs: the 91 uploads from meter 0.2.306 or later and the nine logs of 18
October (world and field bosses in the Abyss), each fight counted once however many party members
uploaded it.

* **The boost bucket is not the cause.** With each player's own `B`, computed from the official
  profile uploaded with the log as the character import reads it (equipment with its rolls, Daevanion
  boards, skills; 5,648 of 5,743 comparisons had one), the auras' estimate moved from +20.6% to
  +20.2%. Six classes' median own `B` is within 0.02 of the typical build's; the Assassins' is higher
  (0.43 against 0.26) and the Chanters' lower (0.14 against 0.19).
* **Undefeated Mantra agrees.** Comparing a skill's hits on the same target only, and the two auras
  apart, the Mantra measured **+20.6%** against **+21.7%** estimated (24 fights, 179 comparisons,
  7,284 hits with it and 2,436 without): +23.3% against +22.7% in the 18 October logs and +12.7%
  against +17.3% in the older uploads. The same-target comparison alone moved the older uploads' auras
  from +5.6% to +9.7% (against +16.9%), and all the logs' from +17.1% to +19.8% (against +21.5%).
* **Light of Protection** measured −5.3% against +14.8%, in six fights from the older uploads with
  only 57 hits without it. Its tooltip is the Mantra's, so more fights are needed before reading
  anything into it.
* **The block buff** measured **+7.3%** against **+12.6%** (nine fights, 1,924 hits with it and 3,555
  without), Fury and Experienced Counterstrike alike. Its windows last the 20 s the tooltip gives and
  its casters' levels come from their profiles, so neither explains the gap.
* **The tolerance cut** still has two fights (−1.8% against +11.8%).
* **Fight phases still weigh.** The per-fight results scatter from −28% to +195%. Around a window's
  edge (no other window within 10 s), the same skill's hits on the same target step up at the start
  and down at the end, by 10–30%. Far from any edge, hits inside and outside the windows differed by
  nothing in the older uploads and by +25% in the 18 October logs, so a whole fight mixes the aura
  with openers and bursts. In the 18 October logs the damage rose about 2 s before a recorded start
  and fell about 1 s after the end. Leaving out unbuffed hits within 3 s of a window, in case the
  records' edges lag, raised the 18 October logs to +34.1% against +22.8% and left the older uploads
  five fights, so the check does not.

Until the block buff and Light of Protection agree too, the tab says it is an estimate and rankings
use recorded DPS only.

## Effective healing and overheal (0.2.307)

The game reports how much a heal restored, not how much of it was overheal, so encounter insights
derive that from the party HP feed (`aion2calc/combat/healing.py`). The server sends each party
member's HP after every change. The members' maximum HP comes with it, and the recording player's
from their own record on entering a zone.

* **Instant heals.** A heal on a player restores at most the HP they are missing, so its effective
  part is `min(amount, maximum HP − HP before)` and the rest is overheal. HP before is the target's
  last reading from an earlier read than the heal, plus the effective part of heals already counted
  in the same read. Each player's last reading from before the fight is kept for heals early in it.
  A heal with no earlier reading or no known maximum is counted as *No reading*, never guessed.
* **Heals over time and shields are not measured.**
  * A heal over time ("restores … HP every 1s for 14s") seemed to arrive as one record carrying its
    whole amount, while the HP feed rises tick by tick. Light of Regeneration's ~6,000 rose ~418 per
    tick, and it was 68% of the recorded healing in the 15 October capture. Its records were read wrong
    until 0.2.399: [below](#heals-over-time-and-shields-what-they-took-credited-to-the-caster-02399).
  * Some shields arrive as healing of the shield's size ("a Protective Shield that blocks damage";
    Impeding Authority) and restore no HP.
  * Both are listed apart: a shield's absorb by its record's own mark (0.2.399), else by the skill
    descriptions. Potions, which have none, count as healing over time: their next readings rose far
    less than their amounts.
* **The check.** For each read that healed a player, the target's HP after it (their last reading in
  that read, else the next within a second) should equal the HP before plus the read's effective
  healing. In the 15 October capture, 256 reads matched in full and 22 matched topped up to maximum
  HP. 168 had other changes in between (damage, ticks of other heals). Read in arrival order, 215
  heals raised HP by exactly their amount and 18 stopped at maximum HP.

Pets and enemies are not covered. Shield absorption is decoded since 0.2.399 (below), but an absorb
restores no HP, so the HP feed has nothing to check it against.

### Heals over time and shields: what they took, credited to the caster (0.2.399)

A heal over time and a shield each hold an HP pool, and the game reports the pool in `05 38` records
that carry the effect's instance (the number the game gives the effect on its target). Effect type
`09` applies it: its actor is the caster and its amount the whole pool or the shield's size. Type
`0b` updates it: its amount is what is left, and a varint after it what the update took. A tick
names its caster as the actor; a shield's absorb names the attacker whose hit it took. The decoder
read the amount, what was left, as the heal and the actor as the healer, and counted the application
as a heal too. So each tick of a heal over time counted what was left of it, and an absorb counted
what was left of the shield for the attacker: in PvP your shields were the opponent's healing on
you, and theirs yours on them.

The reading, from four archived captures with raw TCP (the 15 and 20 October dungeon runs, the
21 October Abyss recording and the 31 October arena matches; 28,705 updates):

* **What the update took.** For one effect (its target, instance and effect number), the amount before
  an update less the varint after the amount is the amount the update leaves, in 5,288 of 5,297
  updates of three of the captures; each of the other nine differs by a whole number of its own
  takes, ticks the capture lost.
* **HP rises by what the ticks took.** In 1,854 reads of three captures where the target's HP was read
  before and after with no damage between, it rose by the sum of what the read's ticks took, and in
  none by their amounts. Light of Regeneration's 5,946 heals 396 a tick, 15 ticks, with 6 left.
* **The application restores nothing.** 1,122 of the 1,319 applications of three captures came with no
  HP record in their read (the game sends HP only when it changes), and Warding Strike's "immediately restores" arrives
  as a heal record of its own beside its application.
* **Who cast it.** Of the 27,205 updates whose application was seen, 24,014 name the caster, every one
  of a heal over time's effect (Light of Regeneration, Recuperation, Absolution, Warding Strike,
  Spirit's Benediction, potions and others); 3,163 name someone else, every one of a shield's effect
  (Guarding Seal, Poach's shield, Doom Shield, Nezekan's Shield, Grapple, the Chanter's Impeding
  Authority and Protection Circle, the Cleric's Prayer of Concentration and Yustiel's Power, Steel
  Barrier's shield, Siphon), and no shield's effect names its caster; the other 28 are another
  healer's ticks of Recuperation and Spirit's Benediction under an instance someone else applied.
  Steel Barrier holds both: its effect 11 is a shield, its effect 14 a heal over time. Only 800 of the
  3,163 absorbs came in the same read as a hit by their actor on that target: in the Abyss
  recording's crowd most came with no hit of their actor's decoded near them.
* **No absorb is an HP change.** 494 of 509 absorbs of three captures came with no HP record in their
  read: the shield took the hit.

So since 0.2.399 an update is the heal of what it took (`parser._pool_update`), credited to the caster
the effect's application named (`parser.PoolCasters`, kept across reads and cleared with the zone,
whose entity ids it holds); the application is no heal. An update naming that caster is a tick, and
its effect is then known to tick. One naming someone else is an absorb, the caster's, unless its
effect is known to tick and its actor struck no hit on the target in the same read: then it is the
other healer's tick, theirs, and an absorb teaches that its skill absorbs. With no application seen
(cast before the recording, or out of view), an update by an actor that struck the target in the same
read, or of a skill known to absorb whose effect is not known to tick, is an absorb whose caster no
record names, and counts for no one; any other names its caster, as a tick does. A capture starts
knowing the eight shields of the Templar, Cleric and Chanter above (Guarding Seal, Poach, Doom Shield,
Nezekan's Shield, Impeding Authority, Protection Circle, Prayer of Concentration, Yustiel's Power) and
learns the rest from their first absorb. On the four captures, those rules call every update of a
shield's effect an absorb and every update of a heal over time's a tick of its own caster. The update
follows the read's other records, so the hit of a fight's first absorb is already in the fight.

**Stored logs.** A log recorded before 0.2.399 holds the absorbs as heals by the attacker of what was
left of the shield, and nothing in it names the caster. In a PvP fight a heal between the two sides
(the party and its summons, an enemy and its summons) is therefore nobody's: the review leaves it out
of both sides' healing and says how many there were, and a stored log read by the app or a log server
of 0.2.399 drops them with a count (`combat.healing.unattributed_heals`, the segment's
`unattributed_heals`). In a public log of nine PvP fights, eight of them Arena of Solitude matches (9 November), a Templar's
Nezekan's Shield, Poach, Guarding Seal and Doom Shield made 925 such records naming the opponents, each
one below the record before it of the same shield on the Templar, and the opponents' shields 287 more
under the Templar's name. Its heals over time counted what was left of them at each tick: since
[0.2.404](#heals-over-time-in-older-logs-rebuilt-when-read-02404) they are rebuilt into what each tick took
when the log is read.

**What it changes.** Replayed, the 20 October dungeon run's Cleric heals 2.6 million where the meter
recorded 9.2 million: Light of Regeneration 665,116, not 7.1 million. Its Chanter heals 593,003, not
1.6 million. Heals the game sends whole (Healing Light, Radiant Recovery, Radiant Benediction) do not
change. In the 31 October arena matches the Templar's shields took 101,797 of the opponents' damage,
which the meter had recorded as 930,063 of the opponents' healing on the Templar. The heal rates of
[0.2.386](#heal-amounts-from-the-recorded-heals-02386) were measured from records of the older meters;
[0.2.401](#heal-rates-from-what-the-heals-over-time-took-02401) re-measures them from what the ticks took.

### Heals over time in older logs, rebuilt when read (0.2.404)

A log recorded before 0.2.399 holds each heal over time as its pool when it was cast and then, at each tick, what was
left of it ([above](#heals-over-time-and-shields-what-they-took-credited-to-the-caster-02399)). Since 0.2.404 such a log
is rebuilt when it is read, into what a meter of 0.2.399 or later records: each tick as the HP it took from the pool.
The rebuild (`combat.healing.heals_over_time`) runs when the app reviews a saved log or a recording's parts together, in
My Character's healing share, and wherever a log server reads with this client (`combat.unnamed.relabel`). The stored
log is never changed.

**Which logs.** Those whose `capture_quality` names this client's decoder and a meter version before 0.2.399. A log
naming no version and a log of 0.2.399 or later are read as they are. A recording's parts reviewed together are each
rebuilt by their own meter's version before they are combined. A rebuilt segment carries
`heals_over_time`, which the a2log validator keeps (`records` rebuilt, `amount` as recorded, `rebuilt`, `skills`), so
a log read again, or saved and read again, is rebuilt once.

**Which heals.** The ticking pools the 15, 20, 21 and 31 October captures' `05 38` records hold, each losing
`pool // N` a tick on its own clock, one tick after it is cast (`healing.HEALS_OVER_TIME`):

| Heal | Ticks a cast | Every | Pool ids |
|---|---:|---|---|
| Light of Regeneration | 15 | 2 s | all; its "+20 % amount healed when HP is 50 % or less" adds a second pool, and each tick takes from one of the two |
| Recuperation | 4, or 6 with "+4s healing duration" (option 3) | 2 s | all; its heal and "+5 % HP restored" carry 18120000 too, so a lone record there is kept |
| Absolution | 5 | 2 s | its level-20 option 4 only ("Restores 1.5% HP every 2s for 10s") |
| Warding Strike | 5 | 2 s | its option 3 only ("Heal over Time during Warding") |
| Enhance: Spirit's Benediction | 10 | 1 s | 16190000; a lone record is kept (option 1 heals on cast) |
| Life Potion, Superior Life Potion | 5 | 2 s | two pools a use |

Shields are not rebuilt: an absorb's record names the attacker, not the caster. Benevolence's ticks and every
instant heal were recorded whole. Steel Barrier's and Hibernation's pools, whose tooltips restore Stamina and a share
of Max HP, are left too.

**The rule** is the one the heal rates were measured with
([0.2.401](#heal-rates-from-what-the-heals-over-time-took-02401)), with each family's tick clock:

- Each (source, target, skill id) chain of a fight's records is read in time order.
- Each record goes to the open pool it continues, else it opens one. A pool whose tick is known takes a record a
  whole number of its ticks below it, no more than the tick slots since its last record. A pool seen once takes a
  record whose drop is its first record // N (that record was the application), or, one slot later, a record that
  leaves both remainders below N with fewer than N ticks in the pool (that record was already a tick, the pool
  cast before the fight).
- A record that continues a pool becomes a heal of its drop: the ticks since the record before, including ticks whose
  own records were lost. A pool's first record becomes one tick when it was already a tick, and nothing when it was
  the cast.
- A lone record is left out (a pool cast as the fight ended, Light of Regeneration's second pool unused), or kept
  where it is the skill's instant heal.

The rebuild then recomputes what the log says of its heals: the encounter insights' effective healing and the death
recaps.

**Checked** against the 0.2.399 decoder on the four captures. Each capture's 0.2.398 export was read through
`relabel`, family by family, and set against the 0.2.399 export:

- Light of Regeneration: −0.01 % and +1.03 % (the latter ticks the capture lost, which the drops show);
- Recuperation: 0.00 %, −0.90 % and +1.73 %;
- Warding Strike: 0.00 %, +1.82 % and 0.00 %;
- the potions: 0.00 % in six of seven cases, +0.44 % in the seventh;
- the instant heals: unchanged.

A pool that divides evenly ends in a type `0a` record that neither decoder counts, so both leave out that last tick
([open](open-investigations.md#heals-over-time-and-shields-in-the-05-38-records-the-caster-and-what-each-update-took-9-november-0399)).

**What it changes.** In the 86 logs uploaded to the log server from 6 November to 06:00 on 7 November that name an
older meter, 815 segments and 148,468 records were rebuilt, and the players' recorded healing reads 233 million, not
624 million:

| Heal | Kept |
|---|---:|
| Light of Regeneration | 10.8 % |
| Enhance: Spirit's Benediction | 19.9 % |
| Life Potion | 31.3 % |
| Superior Life Potion | 29.1 % |
| Recuperation, with its instant heals | 60.7 % |
| Warding Strike, with its instant heal | 62.0 % |
| Absolution, with its instant heal | 86.9 % |

The rest moves only through the earlier repairs (Stamina and MP restores, a PvP fight's heals between the sides). So
a Cleric's HPS, the healing tables and the HPS standings that read such a log come down to what was healed. The review
says how many records it rebuilt, and its effective-healing note says the log's shields still read high.

### Stamina and MP restores are not healing (0.2.355)

The game sends a skill's Stamina and MP restores in the layout of an HP restore: the self-targeted `04 38`
record a heal on oneself uses. The record carries the restore's effect number (the skill times 100 plus the
effect's index; Defiance's Stamina restore is its effect 13, its HP restore effect 14) and no field that names
the resource, and Stamina comes in hundredths. The meter recorded all of them as healing:

| Skill | Its text | Recorded as |
|---|---|---|
| Defiance (every class) | "Restores 1,000 Stamina on using [Defiance]" | a heal of 100,000 beside its 20 % HP restore |
| Shield Rush, Infiltrate, Rush Strike, Tremor Crush | "Restores 300 Stamina on hit" | 30,000 |
| Steel Barrier | "restores {4} Stamina when the effect ends" | 30,000 |
| Benevolence | "Restores 200 Stamina every 5s" | 20,000 |
| Shield of Protection, Focused Block, Focused Defense, Evasion Stance | "Restores {1} MP and Stamina once on Block" | the MP as it is and the Stamina in hundredths: 150 and 15,000, 200 and 20,000 |
| Rending Blow (its Smashing Blow) | "Restores 50 MP on landing a Critical Hit" | 50 |
| Absorb Essence | "restores {1} MP on landing an attack" | 25–100 |

A heal record whose amount is exactly the Stamina (in hundredths) or MP its own skill's description or
specializations name, at any of the skill's levels, is a restore (`lookup.restored_resource`). The MP case is
confirmed in the recorded Gladiator's MP readings: Rending Blow's critical hits raise MP a median 50 (673 hits),
its other hits cost 93. Since 0.2.355 the decoder leaves restores out, so the live meter, the overlay, the
exported recording and the review no longer count them. Every stored recording loses them when it is loaded
(`healing.drop_restores`, in the same pass as the "???" labels), and the log server indexes from that pass, so
its healing totals and HPS standings re-index without them.

In the 20 October capture this takes 1.37 million of 13.48 million recorded healing (10 %): three Defiance
Stamina restores, 22 Infiltrates, 7 Tremor Crushes, 9 Focused Blocks and 979 Smashing Blows; no other record
changed. In the log server's Templar fights it is 19 % of everything the Templars were recorded healing (Shield
Rush 5.8 million, Defiance 5.7 million, Shield of Protection 4.4 million over 995 fights).

The basic chain's later steps carry a restore of their own that no description names: the Chanter's
Resonance Crush about 195, the Ranger's Rapid Fire about 120, the Assassin's Breaking and Swift Slice about 29.
They stay healing until a recording settles what they are
([open investigations](open-investigations.md#restores-the-game-sends-as-heals-30-october-stamina-and-mp-are-no-longer-healing-02355)).

## Installation, identity and live rate evidence

Live Meter discovers Steam libraries and registered Windows/PURPLE game installations, then reads the first four **Product version** components of the selected executable for comparison groups across launchers. The engine file version and launcher build IDs are diagnostic evidence only. Installation paths are not exported. Recorded home server IDs are matched against official regional metadata; the installation language does not establish a physical region.

A meter of 0.2.66 or earlier recorded only the Steam launcher's build id (`build:steam:<app>:<build>`, shown as *Legacy build N · Steam*), a comparison group of its own. Since 0.2.355 such a build joins its Product version's group when the pair is known: from the diagnostic captures and uploads (four builds bundled), or learned by a log server from any newer upload that records both the build and the Product version (log server 0.2.148, which indexes the build's logs again when it learns a pair). A build seen with two Product versions maps to neither. When its log cache makes room, the app no longer uploads part by part a recording an older meter made weeks before (`share.stale_part`: a meter before 0.2.290, which could cut a recording into hundreds of parts of a few seconds, and a part saved a week or more before). Four such recordings, by meters 0.2.59 to 0.2.209, reached the log server as some 450 public logs on 29 and 30 October; log server 0.2.148 lists such parts unlisted.

Numeric Product version suffixes after the fourth component are diagnostic revisions and share a metric group. For example, `2.0.6.0.2026100701` groups as `2.0.6.0`; `2.0.7.0` stays separate. The full executable version remains recorded. Server derived indexes normalize historical product-version keys without rewriting uploaded files; other cohort requirements remain unchanged.

The executable's ProductVersion resource is stamped by the launcher, so a Steam and a PURPLE install of the same patch can disagree on it. The shipped Unreal content packages are identical on both, so Live Meter also records a launcher-independent **content fingerprint**: the sha256 of the sorted `(name, size)` list of the `.pak`/`.utoc`/`.ucas` files under `Aion2/Content/Paks` (name+size, not a full-file hash, since the packages are gigabytes; the fingerprint still changes on any content patch). `python -m aion2calc install-version` prints every version signal for each detected install and, when two or more are present (e.g. Steam and PURPLE), reports which signal agrees across them — identifying the shared game-version key by observation rather than assumption. The content fingerprint is currently recorded as diagnostic evidence alongside the Product-version cohort; promoting it to the authoritative comparison group is gated on confirming, on real dual-launcher installs, that it agrees where the Product version does not.

Recorded map/instance IDs identify known open-world categories, Fire Temple Arena and available dungeon names. Unmapped content, difficulty, build and match outcomes remain unknown. Detection provenance is visible in shared log review. Opponents without their own server ID are not assigned your server.

The local player comes from the game: its own record, which a zone load sends, or since 0.2.323 its MP record, which the game sends for the local player only (all 1,854 MP records of two long recordings, seven game servers and a dungeon run, were the self record's actor). A meter started inside a zone has no self record until the next load, so the MP record names the local actor meanwhile, and an identity carried over from a capture stopped in another zone gives way after two MP records in a row name another actor. A self record from the game replaces either. Nearby damage, class or name similarity never decide who you are.

Live DPS uses the recorded damage interval and pauses after two seconds without damage while capture continues. Healing after the last damage does not extend the live damage interval. Actual new damage resumes it. Saved logs preserve the full event interval, including healing/deaths, so report rates can differ from the live rate. This does not establish a kill or match result.

Unknown difficulty is not guessed from boss damage or observed current HP. Build-specific maximum-HP signatures and corroborating evidence require independently labeled collection and validation before automatic inference. Current installation evidence is never applied retrospectively to historical logs.

## Event forecasts and boss observations

Event schedules are a bundled, dated community snapshot with source, review date and explicit conflicting rift reports. Region and Korean matching group are selected by the user. Recurrences are resolved in IANA schedule time zones, then displayed in device-local time. Global reset forecasts use UTC; regional reset forecasts use their specified local clock. The horizon includes the previous day and eight upcoming calendar days; nonexistent daylight-saving wall times are omitted and ambiguous repeated times retain both real instants. Countdown calculations use the device clock and refresh after backgrounding. No build applicability, maintenance override or actual event activation is inferred.

Recorded boss history is independent of event forecasts. Existing NPC IDs, engagement, defeat markers, recorder-clock timestamps and submitted context determine observation groups. Up to 20 observations per group are retained in the response after exact indexed duplicate removal; omissions and scan/group limits remain explicit. Public reads exclude active moderation holds as well as non-public/deleted logs. Different perspectives can still duplicate a fight. Source-log links identify the recorded encounter, not verified kill credit. Schedules are not mapped to NPC IDs by name, and no physical server/channel, respawn estimate or live availability is inferred.

## Encounter catalog and boss roles

Live Meter fills difficulty only when the recorded PvE instance ID has an explicit difficulty in the bundled dungeon table. It does not infer difficulty from ID suffixes, damage, names or gear. Manual difficulty overrides remain available and their source is recorded. Content categories without a known mapping still require confirmation. Missing unique launcher build evidence stays unavailable.

Combat review on desktop and Pages includes **Mapping coverage** with recorded map/instance IDs, a catalog revision, unresolved NPC types and enemy references missing their type. **Export mapping report** downloads this bounded ID report without character names or raw traffic. Diagnostic ZIPs include current-view catalog coverage as well; the full combat log contains coverage per retained encounter. A supplied creature name does not automatically become a trusted catalog entry.

Reports keep at most 100 unresolved IDs per encounter and show omitted counts. Entity references and effects are counts of retained evidence, not kills; player opponents and owned pets are excluded from NPC coverage. A missing type cannot be resolved from an actor ID, which changes between instances. An unmapped ID means absent from the installed catalog, not proof of new content.

Boss progression requires catalog-confirmed bosses and observed engagement, excluding players, linked pets, dummies and known non-bosses. The broad catalog flag does not distinguish every miniboss from a major or world boss; that role distinction remains incomplete.

## Capture-driver counters

Live Meter capture diagnostics and shared combat-review quality panels show received packets, capture-buffer drops and interface/driver drops when the active Npcap/libpcap backend provides statistics. Unsupported backends are labeled unavailable; partial adapter coverage is labeled. Counters are retained in saved/exported logs and diagnostic ZIPs, including the final sample after capture stops and cumulative evidence across capture restarts in a retained session.

A positive reported drop counter conservatively makes the recording unranked. It does not identify which game effects were lost: counters cover the capture handle and may include other traffic. Zero does not prove loss-free capture, and missing counters are not zero. These counts must not be added to TCP discards to estimate unique lost game packets. Native capture backends without a libpcap handle remain usable, with driver statistics unavailable. Other capture-quality rules remain in effect; driver support alone neither grants eligibility nor blocks older logs.

Statistics are sampled before capture, in that adapter's packet callback and after its thread exits. Optional statistics failures do not interrupt packet decoding. See the [libpcap counter documentation](https://www.tcpdump.org/manpages/pcap_stats.3pcap.html) for platform-specific meanings and availability.

## Archive boundaries and retention

Live capture automatically saves a numbered archive part before the current history reaches its effect, telemetry, encounter or observed-party identity budget. Each part has a shared archive ID and appears separately in **Combat Logs**. Capture continues with the same decoder and current identity context; the live meter and its export/upload buttons cover the current part. Open an earlier part from Combat Logs to review or upload it. There is no fixed total part count or automatic deletion; available disk space is the practical storage limit. The recent list shows the newest 100 files; Saved Parts paginates the archive, and older files can also be imported.

A storage boundary is not a boss kill, instance finish or arena result. Parts crossing a storage boundary are conservatively unranked, and a continued run does not inherit observed entry. Parts are not automatically stitched into a combined report. Saved Parts supports a batch queue that uploads each part as an independent report. A failed rollover save stops capture visibly and retains the in-memory history instead of clearing it. Periodic recovery is still every 15 seconds; abrupt termination can lose newer unsaved effects.

Per-file format/validation limits still apply. In unusually large All-observed rosters, a part can exceed the 64-player validation limit; the app reports a save error rather than silently clearing it. Party/Self scope is recommended. This is automatic bounded-part archival, not an unlimited single JSON document. Raw TCP diagnostics remain a separate opt-in recording.

Implementation: rollover is checked between decoded packet batches at 100,000 retained effects, 20,000 telemetry samples, 100 conservative candidate encounter boundaries or 48 observed party actor references. Saves use atomic replacement and fsync before releasing the old part. Thresholds leave headroom for normal packet batches. Counters remain conservative cumulative capture evidence across parts. No live TCP stream is reopened, historical identity epochs are not merged, and recorded pet links remain available.

## Active damage time for combat metrics

DPS uses the same clock for every recorded player in an encounter. Starting at the first outgoing hit, count one-second buckets containing any outgoing player or linked-pet damage. Empty buckets do not count. A minimum one second prevents division by zero for a single hit. Graph bars and their trailing average remain rates over elapsed encounter time, so they can differ from the active-time DPS summary.

DPS holds during a pause and resumes with the existing damage totals and active seconds. If a player dies while others keep damaging, active seconds continue for everyone and that player's DPS falls without resetting. Automatic inactivity splits require at least 120 seconds since the last outgoing hit; manual splits and map/mode boundaries are independent. Normal gaps between skills can leave empty buckets too, so active-time DPS can exceed an elapsed-time DPS calculation. This measures recorded damage activity, not verified combat state or time spent pressing skills.

Optimizer analysis retains original elapsed hit times, buff windows and encounter duration for cooldown and uptime modeling. Active-time DPS is a combat-meter/report measure; it does not compress optimizer inputs.

## Capture shutdown evidence

Stopping intake does not mean queued payloads have already been decoded. The worker drains its ordered queue for up to five seconds after observing the stop signal, consuming final transport statistics before saving. A failed decoder call or an exceeded drain budget can still leave discarded payloads; those counts keep the report incomplete. A currently executing decoder call cannot be preempted by that budget. Successfully drained payloads do not count as loss.

`capture_errors` is the legacy combined count of processing/capture errors and abandoned queue payloads. New logs also record `decoder_errors`, `shutdown_discarded_payloads` and `shutdown_drained_payloads`. These counters overlap; they are not independent packet-loss totals. A capture-adapter shutdown that has not finished blocks replacement/clearing and delays final archival until Stop succeeds. Previously exported logs cannot recover discarded payloads or distinguish the causes inside a legacy combined count.

## Navigating long-recording parts

Archive part discovery matches the submitted archive ID and sorts by part number, with pagination. Local views search locally saved files. Shared views expose public, available uploads only; hidden or removed siblings are not counted. A token authorizing the current private log is not forwarded when opening another part.

Matching archive IDs are not verified provenance: users can supply or copy metadata, and duplicate part numbers or gaps can occur. Each part retains its own timing, totals, quality and ranking status. Storage flags describe a saved boundary or checkpoint, not encounter completion. Verified continuity, combined reports and entry/completion reconstruction remain separate work.

### Submitted archive sequence evidence

New live archives retain a per-part random token, the preceding closed storage part's token and final decoded-record counter, a first/last sequence range, retained record count and first/last identity context. The sequence increments for retained damage/healing effects across storage continuation. Clearing the session starts a new archive; restarting capture or observing identity-context changes advances context. Checkpoint saves retain their token and can extend their range. A predecessor is advanced only after its atomic disk save succeeds.

These are submitted consistency checks, not signatures or proof of packet continuity. Counters cover decoded effects before scope filtering; undecoded/lost packets and capture downtime cannot be ruled out by adjacent counters. Multiple uploads for the same part are ambiguous even when their tokens match. Only available local files or current public, unmoderated uploads are compared, including neighbors outside the current page. Missing/private/held predecessors are unavailable. No report merging, quality inheritance or retrospective completion is performed.


## Connected recording review

Combined review validates stopped source documents and requires one submitted recording ID, one capture scope, consecutive unique part numbers/tokens, closed predecessors, exact adjacent retained-record sequences, nondecreasing identity contexts and ordered non-overlapping encounter timestamps. Sequence continuity describes decoded records before filtering, not packet continuity or authenticity. Missing/contradictory chains are rejected; source logs remain unchanged. Actor references are namespaced by part, except player totals with a recorded region/server/database-ID identity. Names alone never join players. Source fights/run boundaries remain separate and differing profile snapshots are not pooled into a historical build. Output retains bounded source descriptors, cleaned-document SHA-256 fingerprints and record/context ranges; its derived summaries honor combat-mode filters.

Combined output remains explicitly unranked and non-contributing, including after validation/import/export. Capture counters are maxima of submitted cumulative values; source files provide the individual evidence. No original quality verdict, observed entry, completion, missing effect or cross-part boss attempt is inherited. Review uses at most 32 parts/64 MiB of source JSON and the existing aggregate player/encounter/effect bounds, with errors rather than truncation. Server reconstruction accepts public available source parts only; private view credentials do not grant access to siblings. Combining descriptive review is separate from reconstructing a verified complete run.


New capture-only run provenance contains a stable random token and origin record sequence, observed entry timestamp where supplied, and configured final-boss ID/completion timestamp where observed. Rollover preserves this ledger independently of each part's incomplete entry/quality flags. Descriptive combined run timing requires consistent context/origin, an origin within the selected record range, an entry before the selected combat, and a matching catalog-boss death marker at the recorded completion time in the same instance. Missing or conflicting provenance yields unavailable timing; it does not modify source segment flags or grant ranking eligibility. Older parts cannot be assigned this provenance retroactively.

## Encounter context from catalog records

Context derivation uses stable recorded NPC, map and instance IDs. Explicit community NPC categories map Dungeon to expedition, Transcendence to transcendence, Nightmare to nightmare, Ascension Trial to ascension and Raid to sanctuary. Tier normalization maps Exploration and Conquest labels to the existing difficulty groups; stage/level and named tiers remain distinct. No map suffix, NPC name, damage amount or HP value is used as a classifier.

A recorded instance's NPC records must agree before their shared category/tier is used. Participating NPC records can resolve an otherwise ambiguous tier. Map/NPC candidates never populate a missing recorded instance ID or establish run entry; quality remains unranked without that recorded instance. Conflicts block ranking. Multiple tiers without an exact match leave difficulty unavailable. Submitted manual metadata is preserved and displayed separately from recomputed catalog evidence.

Catalog context is derived again on validation and during server indexing/review. Uploaded context verdicts are not trusted. The server refreshes derived comparison indexes after this rule change while retaining original files, profile snapshots and upload credentials. Its HP signature inventory keeps launcher namespace, classification basis and candidate instance separate; independent difficulty labels and scaling rules are still required before calibrating an HP-based classifier.

## Allocation drafts and reference profiles

The Build workspace checks an allocation against a bundled class catalog and user-entered budgets. Connectivity uses the board's orthogonal grid paths from its start node. Effective skill levels add trained, entered bonus and selected board contributions; supporting-effect slots and individual unlocks are checked separately. These checks do not establish current-build legality, ownership, combat viability or optimizer quality. PvE/PvP labels alone do not change tactical scores.

Saved character profiles are read-only evidence from their recorded fetch time, not necessarily the encounter's historical equipment. Imported optimizer scores and stats remain reference values after edits. Official total skill levels are not enough to recover all trained/gear/board allocations and are not silently converted into editable allocations. Export is blocked on listed catalog errors; local saving may retain an invalid draft for later correction.

## Crafting probabilities and external maps

Crafting uses a source-attributed recipe graph with exact recipe/item references, ingredients, mastery/faction gates, output quantities, listed fees and combo rates. Rates divide the source's 10,000-point values by 10,000. The source does not establish general success, failure refunds, combo quantity/replacement semantics or modifier coefficients. User effective rates are assumptions; missing success data is not replaced with 100%.

Crafted-output stat previews use the publisher's detailed item record with an exact numeric ID match inside the same namespace. Base stats, cumulative bonuses for a selected enhancement and possible random-roll ranges are shown separately. The preview adds only the listed enhancement bonus to base stats; random rolls and breakthrough bonuses are excluded. Display units follow the publisher's explicit formatting metadata; unknown stat IDs remain raw. A missing stat table is unavailable data, not proof that an item has no effect. Source retrieval time does not verify applicability to the installed Product version or region.

For N completed, independent checks with a constant assumed combo probability p, expected triggers are Np and probability of at least one is 1−(1−p)^N. Seeded Bernoulli examples illustrate this assumption, not game RNG or guaranteed outputs. Material expansion uses only explicit source-linked same-faction recipes without combo outcomes, rounds each branch separately and rejects cycles or excessive expansion. Owned amounts subtract only from final material rows. Historical/current-build applicability is not inferred from retrieval time.

Interactive maps run in the publisher's supported embed mode in a sandboxed cross-origin frame. Application data and tokens are not passed to it. External marker positions never become capture positions, NPC mappings, region evidence or encounter classification inputs. Source asset references retain their publisher namespace rather than asserting cross-catalog numeric-ID equivalence.

## Edited build evaluation

Standalone drafts can supply manual per-component stat contributions and Genus lines to the existing damage simulator. Class base stats, selected board stats and passive effects are added separately; source profile totals and prior optimizer scores are not recomputed. Gear skill bonuses are represented once in draft bonus levels. The evaluator validates allocations against catalog gates/paths and entered budgets, then runs fixed-duration boss/dummy or experimental player-target/burst scenarios with the default class priority. It does not search allocations, supporting effects or rotation.

Responses record evaluator version, calibration, input hash, modeled DPS/ability shares and Genus coverage. This hash identifies submitted model inputs, not authentic game equipment. Unsupported defensive and collection effects remain unsupported. Edited drafts do not become public samples or canonical presets. Percentage inputs use fractions, and bounded finite inputs limit request work rather than establish game caps.

Draft scoring currently supports level 45, matching the model's base-resource assumptions. Lower-level allocation drafts remain editable and exportable; no lower-level score is supplied.

Draft evaluation excludes learned personal/community calibration and records neutral proc-rate, critical-midpoint and skill-multiplier parameters. Desktop and server serialize this model context against their other model calculations.


## Automatic NPC troubleshooting evidence

New live-session logs and diagnostic exports retain bounded numeric spawn-decoder observations without enabling TCP payload recording. Each identity epoch includes scan/candidate counters, omitted-observation counts and up to 128 recognized spawn observations (32 epochs maximum), with actor ID, timestamp, opcode, decoded NPC code or missing-type-marker status. Scan counts include outer and decompressed scans and are not unique packet counts. Evidence is validated on import and upload; packet bytes, text and connection addresses are excluded. A missing observation does not prove no packet arrived, particularly after truncation or an unsupported opcode. This helps diagnose missing NPC links but cannot reconstruct an unfamiliar packet format; optional raw capture can still be needed. Historical logs do not gain missing evidence retroactively.

The user confirmed continuous capture, cleanup, partial runs and character imports work again. Ascension missing NPC-type identities remain a new pending report; catalog boss portraits already exist. Responding production packages were verified as server 0.2.65 and analyzer 0.2.115 before this update.


## Genus target values

Optimizer results and Gear & Advice show catalog upper-range targets even when only levels are entered. PvE targets cover the catalog's genus Damage Boost slots with saved-line comparison, unlock level and assumed enemy-share ordering. Levels do not supply rolled values. Targets are aspirations, not expected reroll outcomes; current-version legality, odds, costs and defensive tradeoffs remain unverified. Other slot ranges, Special and numeric PvP targets are unavailable from the supported catalog. Saved lines remain unchanged.

## Unnamed entities, arena matches and a boss fight's stray pieces (0.2.355)

**"???".** The game names some NPCs "???" in every language: a boss's invisible summons, flags and timers, and a class's ground effects (a Sorcerer's Bittercold Wind, Fire Wall and Cold Storm are summons of their own). The community catalog lists them so, and the name supplement has no name for them either; it records their NPC type (Summon or Monster, 573 codes). A recording labels a player's summon by the skill it struck with most (its skill, or its family's when the tables lack the rank), and any other "???" by its type: *Unnamed summon* or *Unnamed NPC*. Nothing is named from a guess. The labels are applied when a log is exported, read by the app's history and read by the log server; the stored upload never changes (`aion2calc.combat.unnamed`).

**Arena matches against players the capture could not name.** Players with no identity record are known only by the class skills they strike with (0.2.354). They did not make a fight PvP, so an arena match against them was typed unverified PvE on the arena's own map. A fight on a confirmed arena map (60, the Fire Temple Arena, or 61) where such players struck the party is now typed `pvp_arena`, with the evidence named; the live meter counts them as players in its PvP decision, and older recordings are retyped when read.

**A boss fight's stray pieces.** Two pieces split off a boss fight in recordings of 0.2.354 or earlier, and they are joined to it when a log is read (`aion2calc.combat.rejoin`, repairs version 2):
* the boss's opening blow: a segment with no party damage, at most 5 s long, that starts up to 5 s before the fight and holds only that fight's engaged bosses striking;
* blows after the kill: a segment with no party damage that starts within the resume window after the fight ends and holds only blows from enemies that died in it (Ultimate Berk, Furious Feruk).

A piece keeps its index, marked `continued_in` with the kind of piece, and the log review says what it was. In the meter, a dead enemy's blow no longer opens a fight.

**Run timing.** A completed run is timed when its first segment starts after its entry and the party's last damaging hit falls by its recorded end, each within a millisecond of clock rounding (a segment's millisecond start plus its float duration rounds a fraction of a microsecond off). What a recording holds after the final kill (the boss's death record a moment later, a mechanic still striking the party, heals) no longer stops a run from being timed; a party hit after the recorded end still does. A stretch between bosses with no party damage no longer counts against the run's capture quality.

## A final boss recorded as a player (0.2.375)

**The meter.** A name read for an entity no longer outranks its spawn record: an entity whose spawn record names a catalog NPC is exported as that NPC, by the catalog's name, unless it struck with a player's own class skill (`CombatSession._spawned_npc`). After a wipe and an in-place revive, a final boss at 28 million HP had been exported as a player with a two-letter name read for its entity: its fight had no boss and no kill and was named after one of its adds, and the run's last attempt at the boss was the wipe before it, though the meter had finished the run on that boss's death.

**Recordings already made.** When a log is read (`aion2calc.combat.rejoin`, repairs version 3, `final_boss_typed`), a segment whose run record names its final boss and the moment it died (`recording_run.final_boss_id`, `finished_at`) has that boss typed again: the one entity with no NPC type, owner or player identity that the party struck and that has a death record within 2 ms of the finish (the meter stamps both from the one death sample). Nothing else identifies it, no name, health or damage pattern; when the instant names no entity, or two, nothing changes. The segment takes the boss as its headline and its kill, and the run analysis finds the kill.

## Supporting effects that act on each other's cooldowns (0.2.376)

**Linked effects.** An effect whose text shortens or resets a named skill's cooldown ("-3s [Wish of Concentration] cooldown on hit", "Reset [Blaze] cooldown on landing [Pyroclasm]") or every skill's ("-10s all skill cooldowns") links its skill to the named one (`Optimizer._spec_links`); linked skills form groups (a Sorcerer's Flame Arrow, Blaze and Wish of Concentration; Firestorm and Hellfire; Bittercold Wind, Frost and Frost Burst; Ice Chain and Winter's Shackles; Flame Scattershot alone). Every class has some.

**Why one skill at a time missed them.** `optimize_specs` changes one skill's effects at a time under the priority list searched for the effects it had. A linked effect pays off through another skill's cooldown, and the rotation that uses it differs: on a Sorcerer's own levels, Wish's -10 s alone scored 6 % below the effects kept under the old rotation (2 % above under its own), Blaze's -3 s to Wish 3 % below, and the two together 15 % above with a rotation searched for them.

**The search** (`optimize_linked_specs`). For each group, every combination of its skills' effects that adds a linking effect (each skill's four best on their own) is scored under the current rotation; the best two within 90 % of the build's own score have their rotation searched again (no restarts), and one is kept only when it beats the build as it is. It runs after each iteration's rotation search, before the stigmas and the skill levels are chosen, in the final pass and in the current build's evaluation. The level curves try a skill's linking effects with a linked skill's (fixed rotation).

**Effects a skill's level keeps closed** (`_linked_probe_terms`). The level curves judge one skill at a time, so a level that opens effects paying off only together never shows a gain there. For each group with a linking effect its skill's level keeps closed, a probe raises the closed skills for free to the levels that open them, chooses their best effects there and searches the group's linking effects with their own rotation (the best candidate only). The gain over the probe without them, under the old rotation or the searched one (what the rotation gains alone is not theirs), goes to the skill-point and Daevanion program as a joint term: a yes/no variable worth the gain, allowed only when every closed skill reaches its level (`daev_opt.solve(joint=...)`); those skills keep their level curves even when flat. A probe is searched once per group and closed levels, and not at all when a closed level is out of reach (`_level_reach`: trained to its cap, every level node on the open boards, its gear levels and the bonus pool's most on one skill). At a median Sorcerer's budget (203 skill points), Wish of Concentration and Blaze raised to 16 gained 4 % with their best effects alone and 9 % with their linking effects, but 16 is out of reach there: 10 trained levels and the 4 level nodes on the boards make 14, and the geared preset's gear adds one. A character whose gear raises Wish of Concentration has it in reach.

**Every class.** The search reads each class's effect texts, so it runs for every class, and it can only value an effect the class's simulation models. These are (0.2.377): the Gladiator's Keen Strike (-1 s Ruinous Blow), the Templar's Vicious Strike (-2 s Warding Strike) and Pummel (-1 s Punishment), the Assassin's Quick Slice (-1 s Insignia Explosion), Savage Roar (-1 s Shadowstrike) and Storm Rampage (-1 s every cooldown), the Ranger's Snipe (-1 s Deadshot), the Sorcerer's eight, the Cleric's Earth's Retribution (-7 s Bolt) and the Chanter's Onslaught (-1 s Spinning Strike). Since 0.2.379 they include the -1 s to every cooldown of the Gladiator's Sword Aura Rampage, the Templar's Flash Rampage, the Ranger's Arrow Scattershot, the Spiritmaster's Rapid Scattershot, the Cleric's Lightning Strike Scattershot and the Chanter's Gust Rampage, each a group of its own. These skills, usable only on a staggered boss, were not in those classes' simulations at all: the tooltip reading takes a skill with no cooldown for a filler, and the class kits keep their own. They are now modelled from recorded fights, one train of presses a stagger at the recorded hits ([The stagger skills from the recordings](#the-stagger-skills-from-the-recordings-02379)), and the search takes the effect. The Sorcerer's Flame Scattershot and the Assassin's Storm Rampage were modelled before; since 0.2.380 they are modelled the same way, one train a stagger at the recorded hits ([Storm Rampage and Flame Scattershot from the recordings](#storm-rampage-and-flame-scattershot-from-the-recordings-02380)), so their option takes 23 s and 19 s off every cooldown a stagger, not 44 s and 27 s.

**A character's own build.** Optimizing an imported character starts from its own build and rotation (with its linked effects), and the starting build is kept when the search ends below it.

## The Brawler (0.2.390)

**The class.** The ninth class, 권성 in Korea and 拳星 in Taiwan, came out there with the Chapter 1 update in July 2026. The game calls it the Fighter: className `Fighter`, class id 12, and character ids 45–48 (light male, light female, dark male, dark female) in the official Taiwanese site's class and character lists (`tw.ncsoft.com/aion2/api/gameinfo/classes` and `/pcdata`, read 8 November 2026). The global site's lists have no Brawler yet. It fights in melee with fists. Its attacks build Rage, and Rampage spends Rage every second while it lasts: in Rampage, combat speed, front damage boost, PvE and PvP damage boost and PvE damage tolerance rise, and most of its skills become Rampage variants with ids of their own (the official Taiwanese guidebook, 拳星技能, updated 14 October 2026). The global client's cost fields fit: no Brawler skill costs MP, where every other class has skills that do. Rampage costs 100 of the class's own resource (`ap`, Rage by the guidebook) and Full Force 1; the guidebook says Full Force spends all the Rage there is.

**What the global client has.** The global client carries the class's 35 skills (ids 19010000–19800000: 12 active, 10 passive and 13 stigmas), each with its level limit, cooldown, specialization slots and chain steps, but no names, descriptions or values. DBAion2, which reads the client, shows `???` for every text (`dbaion2.ru/data-en/skills.json`, class `Fighter`, read 8 November 2026), and metabot.gg has no page for the class. Its cooldowns there: Whirlwind 20 s, Ground Smash 15 s, Rampage 10 s, Ascending Blow 30 s, Sweeping Kick, Exploding Fist and Chain Fist 10 s, Shoulder Tackle 20 s, Defiance 60 s; among the stigmas Ferocity and Phantom 90 s, Pulverize 60 s, Unstoppable 180 s. Nothing about its damage can be read for the global game yet. The skill names come from the meter's catalog (the community parser's tables, in every language the meter has): Flurry and its chain Torrent and Beatdown, Roundhouse, Cross Hook and Haymaker, Ascending Blow [Rampage], and the rest.

**What the calculator does with it.**

- *The meter.* A Brawler's skills (ids 19xxxxxx) and character ids 45–48 name the class `brawler`, in the overlay, the logs and the uploads (`lookup.class_key_of`). Before 0.2.390 the meter wrote the game's own name, and a log took "Fighter" for no class at all.
- *The colours.* Every class palette and the overlay have a Brawler colour, and Settings keeps one.
- *Importing a Brawler.* Once the class is out globally, importing a Brawler says the calculator does not model it yet; it raised an error before.
- *The Korean reference.* The bundled `data/kr/a2dil/brawler.json` holds the top 10 Brawler training-dummy minutes on A2DIL (8 November 2026). They spend 80–100 % of the minute in Rampage, 98 % in the median run. Ascending Blow [Rampage] deals 16 % of the damage, Phantom 15 %, Chain Fist [Rampage] 14 % and Exploding Fist [Rampage] 10 %. Eight of the ten struck the dummy from the front (95–99 % of their hits), one from behind and one from the side, so they say nothing of a boss fight's positions. A Brawler's log is compared with it by the meter's skill names (`analyze.vs_top`), and a log that names no class is a Brawler's by its skills' ids.
- *Not modelled.* There is no class data, kit or bundled build: the class picker does not list the Brawler and the optimizer does not take it. metabot.gg shows the class since December 2026 (read 18 December), so `python -m aion2calc refresh --only brawler` writes its class data, and the data-driven kit (`kit/generic.py`) can simulate its tooltips. Rage and Rampage need a kit of their own, as the other classes' bespoke mechanics have. Until the calculator models it, the launch sync leaves the class out (0.2.516, `a2log.UNMODELLED_CLASSES`), and a refresh skips it while metabot.gg shows no page for it (`metabot.UPCOMING`).
- *Since 0.2.530* the calculator scores imported Brawlers on a kit of its own, and the class picker still leaves the Brawler out: [The Brawler on Season 2 (0.2.530)](#the-brawler-on-season-2-02530).

## The 25 November 2026 patch (0.2.510)

The global patch notes of 25 November 2026 (aion2.plaync.com, *[Notice] Patch Notes | Nov. 25*), applied to the
bundled class data (`data/global/classes`, and the build catalog made from it) and to the kits. A refresh of the class
data from a source that has not caught up with the patch would undo them; `tests/test_patch_2026_11_25.py` says so.

* **A fifth stigma slot.** "You will now be able to equip up to 5 Stigma Skills": every class's level-45 budget opens
  five slots (`stigma_slot_levels` 22/27/32/37/45). The notes do not say at which level the fifth opens; the level cap,
  where every optimization runs, is the one level it certainly is open. The stigma search tries the fifth slot empty
  too: 30 points spread over five stigmas can do less than over four (a typical Sorcerer: 12,880 boss DPS with five,
  13,255 with four, which it keeps), while a Ranger's best five beat its best four (11,158 against 10,843). Its level
  patterns are made unordered (`stigma_patterns`, the same patterns): the ordered product of five slots took two
  seconds before every search. The typical build wears as many stigmas as the top players' picks add up to: four,
  as their statistics are from before the patch, so a fifth most-picked stigma would only stand in for what they will
  wear in the fifth slot; five once the statistics show it.
* **Ranger.** Marking Shot's Lv 8 option gives +10 % Perfect Chance while Precision lasts (+5 % before), and Bow of
  Blessing's cooldown is 1 min 30 s (2 min). The typical Ranger's boss DPS rises 1.4 % (Bow of Blessing nearly all of
  it: Marking Shot's option adds 0.04 %).
* **Chanter.** Incandescent Blow's Lv 16 option, which its chain Bursting Blow carries, now "Lands as Multi-Hit" and
  Spinning Strike's "Lands as a Critical Hit": neither ignores Block and Evasion any more. A boss parries the blows
  then as the Chanter's other front and side hits, at the class's recorded 0.04 % (−0.01 % boss DPS); against a Block
  of 1,100 (`simulate --target-block 1100`) a Chanter with the option loses 6.3 %. Spinning Strike's certain Critical
  Hit stays unparried, as every certain Critical Hit is here: whether the game parries one the recordings do not say
  yet, and the notes taking "ignores Block and Evasion" away from a skill that keeps landing as a Critical Hit suggest
  it may.
* **Spiritmaster.** Element Unification gives 5.5 % Critical Damage at level 1 and 0.5 % more a level, in one stack
  (1.1 % and 0.1 %, up to five stacks, before): the five stacks the model held come to the same, so its boss DPS does
  not move. Cold Shock's Lv 12 option gives +10 % Attack on landing Earth Tremor in one stack (+2 % a stack, up to
  five) which buff removal no longer takes: the same at full stacks, and not modelled, now or before: the data gives
  the buff no duration.
* **Templar.** Judgment's PvP damage falls about 5 %, and its Lv 8 options' PvP bonuses about 10 %: PvP only, given
  as approximate, so the boss model is unchanged and the experimental PvP model keeps the class data's values until
  a refresh brings the client's own.
* **Not modelled.** The new daily dungeon (Crobakhi's Secret Depository, its entries shared with the Daeva Bio-Research
  Base and Odylium Repository; the meter names it once the catalog has its instance), the new Stigma Shard sources and
  purchase limits (50 more shards: the stigma budget stays the one entered, 30 at level 45 from levels and Ascension),
  Transcendence season missions' Sync Stones (12 a week, from 3), the Abyss Corridor, the World Market and Exchange
  and their 20 % tax, Negative Kina, the events and the shop.

## The 23 December 2026 patch (0.2.563)

The global [patch notes of 23 December 2026](https://aion2.plaync.com/en-us/board/update/view?articleId=6b2b7f80792f576aeb6565a1).
Hours after the maintenance metabot.gg, the class data's source, showed the fifth stigma slot of November but neither the
sixth nor any of the damage changes, so `kit.game_patches` makes them on the class data as it is read, from the shipped
copy or the launch sync's, wherever a skill still holds its value from before; a source that has caught up is left
alone.

* **A sixth stigma slot.** "You will now be able to equip up to 6 Stigma skills", with no level given. It opens at 45
  here, as the fifth does. Of 101 profiles looked up the same afternoon, none below level 45 had more than four stigmas
  equipped and 16 of the 56 at 45 had five; none showed six yet. The typical build keeps to five: its top players'
  picks are from before the patch.
* **The Sorcerer's, the Cleric's and the Brawler's PvE damage**, by the notes' percentages: Hellfire and Bittercold Wind
  −20 %, Frost +20 %, Delayed Explosion +10 %, Flame Arrow, Burst and Pyroclasm +5 %; Noble Aura +50 %; Full Force
  −15 %, Ground Smash +20 %, Roundhouse, Cross Hook and Haymaker +10 %. A tooltip carries the PvE value, so the PvP mode
  divides the change out again, on top of [Season 2's factors](#season-2s-one-mode-damage-changes-02532).
* **Martial Spirit.** Exploding Fist and Ascending Blow deal 120 % more in it, not 150 %, in both modes. The kit reads
  the number from their tooltips.
* **The Spirits' Combat Speed.** "Summoned spirits will now inherit 130% of their summoner's Combat Speed." The kit
  counts a Spirit's attacks as the recordings had them, all from before the patch. What a Spirit does after its
  arrival's skill is now worth (1 + 1.3 c) / (1 + c) times as much, for the caster's Combat Speed c. **An assumption:**
  the notes don't say what share the Spirits had before, and it is taken as 100 %. If it was less, the gain is larger.
* **PvP damage halved.** "PVP damage will be reduced by ~50%", for every class: a PvP target takes half of every hit and
  tick (`Target.damage_taken`). It moves no build against another, but a PvP score from before the patch reads twice as
  high as the same build's now, so the community comparison's model version is 0.3.15 and its scopes start again.
* **Dying Dramata's Nest** has its [Frenzy timers](#season-2s-dungeons-their-last-bosses-and-frenzy-timers-02517).
* **Not modelled.** Recuperation's base healing +50 %, until a source shows its values; the Chanter's heals only take
  time in the model. Debilitating Smash's fix (it now activates on a block, as its tooltip said) changes nothing: the kit
  presses it on cooldown. The new Heroic gear (Ancient Spirit, Noble and Horned Dragon Lord, Celestial and Demonic
  Dragon Lord), its Transfer Crafting and the Substance Morph recipes wait for a source with their stats and recipes.

**The stigma search over six slots.** The search scores every set of stigmas at one level pattern and then hands the
points out among the six best sets. It simulated every assignment of every level pattern: 2,196 for four slots at 73
points, 47,460 for five, and 1.4 million for six at 168. Since 0.2.563 it measures each stigma of a set at each level
with the others as they are, simulates the 24 allocations those gains rate best together (`best_allocations`), and goes
on from the best of them until no set improves, four rounds at most. That takes about 200 simulations a set. Where there
are at most 4,000 assignments it still simulates them all first. The patterns leave out allocations that spend the points
between their steps, so the new search also finds better levels than all of them did, for a typical build at 50 points
in five slots:

| | Every assignment (3,810 simulations) | Now (1,200) |
|---|---:|---:|
| Cleric | 13,802 | 13,911 |
| Gladiator | 12,220 | 12,711 |

The slots past the fourth are tried empty too, as the fifth was: six stigmas, then five, then four. For a looked-up Brawler
with 73 points the whole search is 9,514 simulations in 114 s on four cores; with five slots it was 51,658, about ten
minutes.

**What it moves.** The bundled boss builds, the same skills and points before and after:

| Class | Before | Now | Of it, the patch |
|---|---:|---:|---:|
| Sorcerer | 63,316 | 59,415 | −8.4 % |
| Cleric | 30,725 | 33,073 | +7.6 % |
| Spiritmaster | 27,096 | 27,243 | +0.5 % |

The Sorcerer's keeps its build with a priority searched again, which wins back 2.4 %. The other classes' boss numbers are
the same to the last digit, and every bundled PvP build scores half of what it did. The builds were still the ones
searched with five slots until [0.2.567](#bundled-builds-searched-with-six-stigmas-02567).

### Bundled builds searched with six stigmas (0.2.567)

Every bundled build is searched again with the sixth slot, at the points and bonus skill levels it had
(`tools/export_bundled_presets.py`). A search from the typical top build can end below the build it replaces (the
Sorcerer's boss build came out 7.6 % under it), so the tool can now start from the bundled build (`--refine`), or only
take a search's last steps from it (`--polish`). Each build below is the best of a search from the typical build, one from
the best build so far, and polishing until a pass gained nothing.

**The bonus levels were not all placed.** The levels gear rolls and arcana cards add are first spent on each skill's level
curve, then moved on full simulations (`Optimizer.polish_bonus`). That step stopped after four single levels, whether it
placed them or moved them. The Templar's PvP search left 28 of its 70 levels over and got four of them placed; a Chanter's
moves each still gained 0.5 % when it stopped. Now what is left over is placed first, by the run of levels that gains most
per level (`spend_remaining_bonus`), and the moves go on until none gains. The community comparison's search takes the same
steps.

| Class | Boss, before | Boss, now | | Stigmas | PvP, before | PvP, now | | Stigmas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Assassin | 35,430 | 35,893 | +1.3 % | 6 | 9,658.7 | 9,678.4 | +0.2 % | 5 |
| Chanter | 45,230 | 51,785 | +14.5 % | 5 | 19,162.5 | 20,671.9 | +7.9 % | 4 |
| Cleric | 33,073 | 33,912 | +2.5 % | 4 | 8,148.8 | 8,148.8 | – | 5 |
| Gladiator | 33,207 | 37,424 | +12.7 % | 4 | 13,208.3 | 14,955.0 | +13.2 % | 6 |
| Ranger | 42,954 | 43,193 | +0.6 % | 4 | 9,243.2 | 9,539.7 | +3.2 % | 6 |
| Sorcerer | 59,415 | 60,396 | +1.7 % | 4 | 12,120.0 | 12,120.0 | – | 4 |
| Spiritmaster | 27,243 | 27,340 | +0.4 % | 4 | 25,066.5 | 25,153.1 | +0.3 % | 4 |
| Templar | 44,002 | 45,746 | +4.0 % | 6 | 7,683.9 | 7,799.5 | +1.5 % | 5 |

Four of the sixteen use the sixth slot. The others do more with their points in fewer stigmas at higher levels.

**Read the Chanter's and the Gladiator's gains with care.** Most of them are bonus levels gathered on fewer skills: the
Chanter's boss build has 13 on each of four skills and the Gladiator's 14 on each of four, where both had mostly 6. The
allowance is the most levels any contributor reported in total and the most any reported on one skill, and the search may
reach the second on several skills at once, which no report shows. The typical top build of the class comparison gets
the same bonus levels, and gains with them (the Gladiator's reads 36,174, 31,939 before), so the lead over it is the fairer
number: 3.5 % for the Gladiator (4.0 % before), 36.8 % for the Chanter (36.1 %). The Sorcerer's example
(`results/sorcerer_l45`) is the class comparison's build again (63,316 when it was last copied, before the patch).

## Bosses above 100 million HP and Corroded Decontamination Facility's final boss (0.2.514)

**The HP feed's ceiling.** An NPC's HP reaches the meter in two records: its spawn record (`40 36`, `41 36`), which
carries its NPC code and, as varints, its HP and maximum HP (`scan_spawn_metadata`), and the HP feed: `00 8d`, the
entity, `02 01 00` and the HP as the low half of a u64 whose high half is zero (`scan_hp_updates`). The feed is found by
its shape, and records of other data take that shape too: in the fourteen diagnostic captures, nine readings of 4.03
to 4.25 billion HP (in the 11, 15, 19 and 21 October ones), each for an enemy whose spawn record gave it at most
63,000 HP or that had none. So the feed was taken only up to 100,000,000 HP (`HP_FEED_CEILING`), more than the dungeons' bosses had. The 25 November
raid's bosses have more: Corroded Decontamination Facility's Black Blood Blatt 171,460,800 HP and Terminator Bargott
244,944,000. In the raid's public uploads (app 0.2.510) no reading of either falls between 100 million and full: in the
fight that killed Bargott, the first reading after the spawn's full one was 99,969,473 (40.8 %), 285 s in, after about
142 million damage; Black Blood Blatt's was 99,926,270. Watcher Kaira, the Abyss's world boss, has 931,500,000 HP: the
21 October recording's 3,139 feed readings of it, from 914,987,802 down to 100,015,365, were all dropped.

**What it cost.** The overlay held such a boss at full until it fell below 100 million, and a fight's HP graph began
there. The meter tells a wipe by the boss's HP: once the whole party is dead it needs a reading of the boss above zero
(`CombatSession._check_boss_wipe`), and a boss back at full after a pause in the party's damage is a reset
(`_major_below`). So attempts that wiped while the boss was above 100 million ran on as one fight: one upload holds three
attempts at Bargott, each at a new entity, as one fight of 1,323 s; and the best HP left at such a wipe was unknown.

**Since 0.2.514** a feed reading above the ceiling counts when it is no more than the maximum HP the entity's own spawn
record reported (`MeterEngine._reported_max_hp`). The bosses' readings all are; none of the records of other data is:
each is far above the maximum of the enemy it names (17,540 to 63,000 HP), or names one with no spawn record. Replayed
through 0.2.512 and this version, twelve of the fourteen diagnostic captures read the same, and the other two, the 21
and 23 October recordings of Watcher Kaira, gain 3,139 and 912 readings of it, between 100,015,365 and 914,987,802
HP: every other HP reading, and every split, kill and run, is the same. A boss whose spawn record the meter did not
see (a meter started in the middle of the fight) is read from 100 million down, as before: the 11 October recording's
1,283 readings of about 409 million, for an enemy whose spawn record it never caught, stay out. A log recorded before holds no readings above 100 million: its HP graph begins there, and
a wipe above it stays unseen.

**Corroded Decontamination Facility's final boss.** The curated final-boss table (`dungeon_final_bosses.json`) took the
instance's highest boss code, the Surveillance Device (2301216), for its final boss. The party fights it first, and in
some runs again later: six public runs ended at its death, five of them after a fight of 72 to 88 s, the first of the
run, and five of the recordings go on in the same instance, four to Devouring Klawfly (and Klaw and Black Blood Blatt
after it), one to Terminator Bargott (2301208). The runs recorded through to Bargott go Devouring Klawfly, Klaw, Black
Blood Blatt, then Bargott, and the party leaves the instance after Bargott's death. So Terminator Bargott is the final
boss: a run there goes on past the Surveillance Device and completes at Bargott's death. A run recorded before that ended
at the Surveillance Device keeps its record, and the run analysis gives it *The run ended at a boss that is not this
dungeon's final boss*, as for the two dungeons corrected in 0.2.372. The log server sorts a boss's fights by the same
table, so until its analyzer takes this version's, its pages count Terminator Bargott as one of the raid's mini-bosses
(which Community Combat Logs hide unless asked) and the Surveillance Device as its final boss.

## The 25 November patch on the class data the launch sync writes (0.2.515)

**What went wrong.** The patch's changes (above) were made to the bundled class data, `data/global/classes`. The
app's launch sync writes metabot.gg's copy of each class page into the user data overlay whenever the page changes or
the copy is a day old (`db.sync._classes`), and every reader prefers the overlay (`paths.data_file`). On 28 November
metabot.gg still showed the client from before the patch, for every class: stigma slot levels 22, 27, 32 and 37 and
four slots at level 45, Marking Shot's +5 %, Bow of Blessing's 120 s, the Chanter's Lv 16 options that ignore Block
and Evasion, Cold Shock's +2 % a stack and Element Unification's 1.1 % at level 1, a stack of five. So wherever the
sync had run since 0.2.510, the overlay undid the patch:

* **My Character.** The import keeps a character's equipped stigmas up to its level's slots (`sources.character`), so
  of five it kept the four at the highest levels, and the optimizer's stigma search filled four slots.
* **Element Unification.** Since 0.2.510 the Spiritmaster kit takes it as one stack, the patch's one of five times the
  old value; with the old value it counted a fifth of the Critical Damage (1.1 % at level 1 instead of 5.5 %). The
  typical Spiritmaster's boss DPS read 12,124 instead of 12,345 (−1.8 %).
* **Bow of Blessing.** Its 2 min cooldown came back: the typical Ranger's boss DPS read 10,348 instead of 10,499, the
  patch's 1.4 % undone.

**Since 0.2.515** the class loader makes the patch's changes to the data it reads, from either copy
(`kit.game_patches`): each where the data still holds the value from before the patch, and only there. The fifth slot
level (45) is added to slot levels that are the old four, and the level-45 budget's slots become the slot levels it
reaches, as in every shipped budget row; each skill's cooldowns, values, option texts and description change only
from the old value to the new. The bundled copy already holds every change, and a source that has caught up, even
another way (a fifth slot at another level, another cooldown), is left as it is: the overlay rules again once its
source holds the patch. With metabot.gg's copy as it stood on 28 November in the overlay, the loader now reads the
bundled data exactly, for all eight classes (`tests/test_synced_class_data_patch.py`), and the two typical builds above
read 12,345 and 10,499 again.

## metabot.gg refusing the launch sync, and Season 2's class data (0.2.516)

**What went wrong.** From 12 November 2026 metabot.gg answered every page request of the scraper (`scrape.http.fetch`)
with HTTP 403. The requests called themselves Chrome (`Mozilla/5.0 … Chrome/124.0 Safari/537.36`), and the site
refuses a page request that does from a program; its pictures and sitemaps still answered. So from then on the launch
sync read no class, build, Daevanion, category, item or title page (each an error in the sync's state), and the daily
asset refresh took the skill icons from its snapshot (`tools/refresh_assets.py`). A player's class data stayed the copy
their last sync before 12 November wrote, which the 25 November patch layer mends (above).

**Since 0.2.516** each page request names the app: `aion2calc/<version> (+https://github.com/sam-t-anderson/Aion-2-tools)`.
Read on 18 December 2026 with a name of that form, metabot.gg's class, build, Daevanion, category, item and title pages
answered where Chrome's name drew 403, and gamers4.life, A2DIL and DBAion2, which the scrapers also read, answered it
too. Python's own name is no way out: gamers4.life refuses `Python-urllib`. The official site's JSON and the pictures
still go with a browser's name (`fetch_json`, `fetch_bytes`), which they answer. metabot.gg's `robots.txt` allows the
pages the app reads.

**What the sync reads again.** Read the same day through the sync's own parsers: every class page passes the sync's
checks; equipment pages read their stats (no equipment page has changed since 12 November: the 1,935 item pages that
have are skins, chests and the like); the title listing reads 629 titles and passes its check.

**Season 2 waits for the kits.** metabot.gg shows the 16 December update (Season 2). Each class still has its 35
skills under the same ids, but 20 to 29 of them have new values: Bow of Blessing's cooldown is 1 min, as the patch
notes say; the Chanter's Sprint Mantra is Tempest's Call, under the same id; Spirit's Descent raises Element Damage
Boost for 10 s when a spirit is summoned, where it was a 50 % chance of extra damage; Apply Poison has three values
more, ahead of its duration. The Daevanion boards changed too, and the stigma slot levels are still 22, 27, 32 and 37,
to which the patch layer adds the fifth at 45. The kits play each class as it was before Season 2: on Season 2's
values two of them stop with an error, and the other six read 4 to 41 % higher, on mechanics they do not play (Frenzy,
the new Judgment chain, Heat and Chill, Tempest's Call and the rest). The optimizer's best boss build with the class's median
level-45 loadout, on the bundled data and on metabot.gg's copy of 18 December in the data folder:

| Class | Bundled data | Season 2's values |
|---|---|---|
| Gladiator | 13,949 | 17,879 (+28 %) |
| Templar | 20,263 | 28,636 (+41 %) |
| Assassin | 12,334 | stops: Apply Poison's values moved by three, and the kit reads a damage pair as the proc's cooldown |
| Ranger | 13,099 | 15,714 (+20 %) |
| Sorcerer | 20,544 | 27,875 (+36 %) |
| Spiritmaster | 16,550 | stops: the kit reads Spirit's Descent as the old damage proc |
| Cleric | 17,078 | 22,360 (+31 %) |
| Chanter | 22,465 | 23,283 (+4 %) |

A value that moved without changing its kind would not stop a kit but be read as another: the Assassin's kit would
take Apply Poison's new 25 % (HP Potion Recovery) for the poison's duration in seconds. So the sync leaves the class
pages of every class in `BEFORE_SEASON_2` alone (in `kit.game_patches` since 0.2.518), all eight then, and a player
keeps the class data they have. A class leaves the set with the update that brings its kit to Season 2, and the sync
then writes metabot.gg's copy for it.

**The Brawler.** metabot.gg lists the Brawler's class page too (read 18 December). The sync leaves it out
(then `a2log.UNMODELLED_CLASSES`): written to the data folder, it would join the class picker on the data-driven kit,
without the Rage and Rampage it plays by ([The Brawler](#the-brawler-02390)). Since 0.2.530 the sync reads it for imported Brawlers, which the calculator scores on a kit of its own ([The Brawler on Season 2](#the-brawler-on-season-2-02530)).

## Season 2's dungeons: their last bosses and Frenzy timers (0.2.517)

**Final bosses.** The final-boss table (`meter/a2parser/data/dungeon_final_bosses.json`) takes a dungeon's highest boss
code for its last boss unless a correction says otherwise, and for both of Season 2's new dungeons (16 December 2026)
that code is a boss the party fights before the last:

* *Cradle of Nihility* (600121–600123: Exploration, Normal and Hard). The highest code is Solemn Valkan's. The one
  public run since the update (Hard, 17 December) kills Multiverse Veltiras, then Solemn Valkan, then pulls Afflicted
  Bakarma twice without a kill and kills it on the third pull, all in the same tier. metabot.gg's page for the dungeon,
  read from the game client, gives the same order and calls Afflicted Bakarma the final boss ("defeat it to complete
  the run"). The patch notes limit revives on Hard "during the final boss fight", and the dungeon's weapons and
  accessories are the Afflicted Bakarma Set.
* *Submerged Life Temple* (610010–610013). The highest code is Singing Ellyde's. No run has been uploaded yet;
  metabot.gg's page gives Deep Sea Pydeon, then Singing Ellyde, then Submerged Emon, the final boss.

Wherever metabot.gg's dungeon pages and the uploads have both shown a dungeon's last boss, they agree: Vakron and
Terminator Bargott, both corrections of the highest-code rule. Its boss index, one boss a dungeon, agrees with the table
for 13 dungeons and differs for three: these two and Azure Breath Island, where it names Awakened Alturadon and the
table Expanding Xyrepe. That dungeon isn't in the global game yet (no upload, no notice), so it is left as it is.

Until 0.2.517 a run of either new dungeon ended at its second boss's death and was timed to it, and the last boss's
pulls made a run of their own. The log server tells final bosses from mini-bosses by the same table, in the app release
it pins (0.2.397), so its Community Combat Logs take Afflicted Bakarma for a mini-boss and hide its fights by default
until the pin moves to a release with this table.

**Frenzy timers** (`data/global/boss_enrage.json`, the live overlay's time to enrage). The patch notes give Cradle of
Nihility 5 min on Normal and 4 min on Hard; the table had 5 min for both, from metabot.gg's read of the client before
the dungeon came to the global game, and Hard is now 240 s. Submerged Life Temple's 5 min on every stage, which the table
had, is now the patch notes' as well. Exploration tiers and the bosses before the last have no timer, as elsewhere.
Ludra on Easy has no Frenzy timer since the update. Until 0.2.570 this page said that Easy, Normal and Hard share an
instance and Eternal Ludra's code, which is wrong: each has its own
([below](#the-ludra-raid-on-easy-and-hard-02570)).

The table's other entries were read again from the metabot.gg boss pages they came from (18 December). All match
but Terminator Bargott, left as it is: its page now says 10:00 where the table has 480 s, and its raid, Corroded
Decontamination Facility, left the game with the update. Decaying Durvati, the last boss of Dying Dramata's Nest, came
to the global game with the [23 December patch](https://aion2.plaync.com/en-us/board/update/view?articleId=6b2b7f80792f576aeb6565a1),
whose notes give a Frenzy timer of 5 min on Normal and 4 min on Hard. The table had 5 min for both, so Hard is now 240 s
(0.2.563).

**Stages and time limits.** Global's Submerged Life Temple has three stages (the patch notes) and the catalog four
tiers (610010–610013), all mapped: a tier that doesn't occur never matters. Deus Research Base and Shattered Arkanis
went from four Transcendence stages to two. No run since the update shows which of their catalog tiers and boss codes
the two stages use, so their labels stay as they were, and every tier keeps its final boss. Transcendence's longer time
limit (30 min to 1 h) changes nothing in the app, which keeps no time limit.

## The Chanter on Season 2 (0.2.518)

**How a class moves to Season 2.** Season 2's class data changed most skills' values and how a tooltip's values are
laid out, so a kit reads either the data from before it or Season 2's. The classes whose kits read the data from before
it are `kit.game_patches.BEFORE_SEASON_2`; the Chanter is the first to leave it. For a class that has left it:

* the bundled data (`data/global/classes/<class>.json`) is metabot.gg's copy, stamped `"season": 2`
  (`python -m aion2calc refresh --only <class>`, which skips a class still held back and stamps the rest);
* the launch sync reads the class page again and stamps the copy it writes;
* the class loader (`kit.base._load_class`) reads the bundled copy in place of a copy in the user's data folder
  without the stamp: the sync wrote those before 12 November, with Sprint Mantra and the old layout, and a player
  whose sync can't run keeps one;
* the build catalog (`tools/export_build_catalog.py`) applies the 25 November patch layer as the loader does, since
  Season 2's data still has the four stigma slot levels from before that patch;
* its bundled presets are searched again (`tools/export_bundled_presets.py <class>`), as they name their
  specializations by their text ([0.2.520](#the-bundled-presets-load-again-02520));
* an elemental class's kit tags its hits with their skills' elements (`ClassData.element`) and its element buffs set
  `elem_amp` or `<element>_amp` ([0.2.524](#season-2s-elements-02524)).

**The Chanter's changes**, from the 16 December patch notes and the class's tooltips:

* *Tempest's Call* (stigma), in Sprint Mantra's place and under its id: +10 % Attack for its tooltip's duration (10 s
  at stigma level 1 to 22.5 s at 25), every 45 s. Its options switch on with the stigma's level and count while it
  lasts: +10 % Perfect Chance (10), +10 % Weapon Damage Boost (15) and +10 % more Attack (20). Sprint Mantra's heal
  on landing an attack left the defensive model with it.
* *Dark Crush*'s Lv 8 option reads "+200 skill Critical Hit" (it was "Critical Hit on hit", a certain Critical Hit on
  Dark Crush and Piercing Strike); the kit adds 200 Critical Hit to both hits.
* *Undefeated Mantra*: 5.5 % PvE Damage Boost at level 1 (10.5 % before; the data). Its options, on by themselves at
  stigma levels 5, 10 and 20, now count while it is up: +100 Critical Hit, +5 % Critical Damage Boost, +10 % Perfect
  Chance. None of its options counted before.
* *The Dark Crush windows*: Season 2 writes them in the tooltips (2 s after Impactful Crush and Spinning Strike, 3 s
  after Marchutan's Wrath), where they were values. The kit fell back on its 2 s for the first two, and Marchutan's
  Wrath opened no window: it reads the tooltips' numbers now.
* *Assault Shock*, as every class's Assault skill: "Unaffected by cooldown reduction effects from skills", and 50 %
  faster (the patch notes).
* *Gust Rampage*'s Lv 16 option: "-0.5s Mastery skill cooldowns on hit", where it was "-1s all skill cooldowns on
  hit". The game names no Mastery skill; the kit takes the class's active skills, not its stigmas, the only part of
  "all skills" the wording can narrow to (`kit.common.add_stagger_skill`). The optimizer's linked-effect search reads
  the new wording too.
* The damage values come with the data: Incandescent Blow and Bursting Blow about 10 % more, Dark Crush and Piercing
  Strike 20 %, Spinning Strike (2,347 to 2,840 at level 1) and Wind's Promise about 20 %.

**Not modelled.** Accuracy a skill or a buff adds (Incandescent Blow's Lv 8 option "+200 Accuracy while using skill",
Tempest's Call's level-5 option): the damage model takes the Accuracy against a boss's parry from the character's
stats only. Heat Wave Blow's tooltip now reads "Triggers on Block"; the patch notes don't list it, and its old tooltip
already tied it to Block, so the kit plays it as before. Power of the Storm, which the patch notes change only for the
party (Combat Speed 20 % to 10 %), keeps the kit's 20 s of Combat Speed against its tooltip's 10 s and its cooldown
reduction, which the simulation has no timed form of: both are as before Season 2.

**What it gives.** The optimizer's best boss build with the median level-45 loadout: 22,465 DPS on the data from before
Season 2, 23,283 on Season 2's values with the kit before this version, 24,427 now. It takes Undefeated Mantra at 12 and
leaves Tempest's Call out; in the typical build (the top players' picks, Tempest's Call at 12) Tempest's Call adds
1.4 %. Undefeated Mantra's lower value also moves the combat logs' buff credit: a Chanter's Mantra at level 22 counts
16 % (21 % before), from the class data, for a fight recorded before Season 2 too.

## The Assassin on Season 2 (0.2.519)

The second class to leave `kit.game_patches.BEFORE_SEASON_2`, the same way as the Chanter (above). On Season 2's values
its kit before this version stopped with an error: Apply Poison's tooltip has three more values ahead of the Poison's
duration (Incoming Heal, HP Potion Recovery and HP absorption cuts). The kit now reads that tooltip's values by kind
(the first time is the duration, the first pair the damage, the last time the cooldown), and follows the 16 December
patch notes and the Season 2 tooltips:

* *The Insignias are the Assassin's own*, up to five, each gain renewing them for 15 s (Exploit Weakness's tooltip;
  10 s before). Savage Back Kick, the step of Savage Roar's chain, gains one a press ("100% chance to grant 1
  Insignia on hit": the kit takes one a press, though the step lands about four hits); Savage Fang gains five on use;
  Shadowstep's level-10 option one on use; each Exploit Weakness clone proc one. Savage Roar, Ambush's, Heart Gore's
  and Shadow Fall's options engrave none any more. Insignia Explosion (5 s, 100 MP) spends them and hits for the
  count it spends, its tooltip's damage for one to five (110, 130, 176, 200 and 250 % of its base, as the notes say),
  is pressed whenever one is up, and keeps two with its level-8 option; spending five at once resets Heart Gore's
  cooldown. Before, the kit took every explosion at five.
* *Bloodlust*, the notes' Killing Intent: Ambush (15 s) gives it on use for 7 s, as does Savage Fang's level-5
  option; up to three stacks, each +2 % Double Chance (Ambush's tooltip), the duration renewed by each.
* *Heart Gore*: three casts a cooldown (the tooltip's "up to 3 consecutive times"), two more with its level-16
  option (it reset the cooldown on a crit); 80 % more damage while Bloodlust lasts; its level-8 option +30 % on a
  Back Attack (it engraved an Insignia). Illusive Clone no longer removes its cooldown. **The cooldown is the kit's
  reading:** Season 2's class data (metabot.gg's and DBAion2's alike) gives no cooldown for the two skills whose base
  casts several times in a row, Heart Gore and the Templar's Judgment, while the notes give Judgment's (5 s to 7 s)
  and change only Heart Gore's casts; the kit keeps Heart Gore's 5 s (`ASSUME["heart_gore_cooldown"]`). Its level-8
  option "Critical Hit on targets inflicted with Impact-type status" is left out: the kit tracks no Impact on a boss.
* *The options*: Quick Slice's level 12 "+30% skill Critical Hit" (it took 1 s off Insignia Explosion) and level 16
  "Ignores Block and Evasion" (a certain Critical Hit too before), on the combo's three hits; Savage Roar's level 16
  "+300 skill Accuracy and +30% skill Critical Hit" (the Accuracy left out, as for the Chanter); Ambush's level 8 and
  Triniel's Dagger's level 10 "+20% additional Back Attack damage increase" (Ambush engraved two Insignias,
  Triniel's Dagger took a tenth off every cooldown); Triniel's Dagger's level 15 "-15s cooldown"; Swift Contract's
  level 5 "+10% Weapon Damage Boost for the duration" (an MP cost cut). Assault Ambush takes no cooldown reduction
  and casts 50 % faster, as every class's Assault skill; Storm Rampage's level-16 option takes 0.5 s off the active
  skills' cooldowns, not Illusive Clone's.
* *Savage Smash*, the second step of Savage Roar's chain, is gone; the chain's time is taken as half of the two
  steps' (0.75 s, an estimate). The defensive model: Shadowstep's +200 Evasion lasts 3 s (10 s before), and Evasion
  Contract's option adds +100 Critical Hit Resist.

**What it gives.** The optimizer's best boss build with the median level-45 loadout: 12,334 DPS on the data from
before Season 2; on Season 2's values the kit before this version stopped with an error; 16,730 now. Heart Gore is
41 % of it (114 casts in the 180 s fight: three a cooldown, and Savage Fang's five Insignias reset it), Insignia
Explosion 15 %. No Season 2 Assassin fight has been uploaded to compare it with; the measured values (the action
times, Heart Gore's 28 % share before Season 2) are from the recordings before it.

## The bundled presets load again (0.2.520)

The bundled presets are the class comparison's boss builds (`results/compare/<class>`), the PvP builds
(`results/pvp/<class>`) and the Sorcerer's example (`results/sorcerer_l45`): what the planner offers before a character
is imported, the log review's optimum, the Advice page's and a community server's canonical-preset seeds
([0.2.384](#bundled-presets-from-the-highest-reported-budgets-02384)). They name each specialization by its text, and
three classes' texts changed under them:

* the 25 November patch ([0.2.510](#the-25-november-2026-patch-02510)) reworded the Chanter's Incandescent Blow ("Ignores
  Block and Evasion and lands as Multi-Hit" to "Lands as Multi-Hit") and Spinning Strike ("Ignores Block and Evasion and
  lands as a Critical Hit" to "Lands as a Critical Hit"), and raised the Ranger's Marking Shot option from +5 % to +10 %
  Perfect Chance;
* Season 2 changed most of the Assassin's ([0.2.519](#the-assassin-on-season-2-02519)).

So since 0.2.510 the Chanter's and the Ranger's presets, and since 0.2.519 the Assassin's, didn't load: the planner
stopped with "Unknown specialty for <skill>", and a community server's seeding refused them ("unknown
specialization"). The checks loaded only the Sorcerer's, the Spiritmaster's and the Gladiator's presets.

`tools/export_bundled_presets.py <class> ...` searches a class's two presets again the way 0.2.384 made them, with the
point budgets and bonus skill levels each was made with (the highest the community server's contributors had reported
on 5 November 2026): the boss build with two optimizer iterations (`report.run_report`), the PvP build with the
community comparison's three-candidate search (`app.community_comparison.search`). It writes the class comparison's
index again from every class's build. A class whose data changes has its presets searched again with it (the list in
[The Chanter on Season 2](#the-chanter-on-season-2-02518)), and `tests/test_bundled_presets_load.py` loads every
preset as the planner and a community server read it.

**The typical top build's Daevanion nodes.** Searching the presets again showed a fault in the class data too. Since the
16 December update, metabot.gg's class build pages name the most common build's Daevanion nodes by a text row
(`"daevanion":"$157"`, the row holding the text elsewhere in the page), and the scraper (`scrape.metabot.class_data`)
kept the reference. On Season 2's data, which the Chanter's and the Assassin's kits read since 0.2.518 and 0.2.519,
their typical top builds had no Daevanion nodes: on a boss the Chanter's read 8,311 DPS in place of 12,998, the
Assassin's 7,639 in place of 11,983. The typical build is what a report and the class comparison compare with, where
the combat logs' buff credit takes the typical damage boost from (`combat.contribution`), and where `calibrate` takes
the typical Combat Speed from. The scraper now reads a `"$<id>"` string that points at
a text row as that row's text (`scrape.rsc.resolve_text_refs`; a text row has no line end, and its length says where it
stops). The Chanter's and the Assassin's bundled data are read again from the same pages: only the Daevanion nodes
change, 283 and 288 of them. Six of the nine classes' Season 2 pages name the nodes this way. The optimizer's search
doesn't start from them, so the best builds in 0.2.518 and 0.2.519 are unchanged.

| Class | Boss DPS (0.2.384) | Boss DPS now | Typical top build now | PvP weighted (0.2.384) | PvP weighted now |
|---|---:|---:|---:|---:|---:|
| Chanter | 37,594 | 42,510 | 31,919 | 30,645.8 | 30,483.5 |
| Ranger | 20,048 | 21,779 | 17,334 | 12,806.5 | 13,197.7 |
| Assassin | 26,845 | 33,496 | 31,632 | 14,230.5 | 17,211.6 |

The earlier numbers are the presets' own, on the data before the changes; those builds no longer load. The boss
numbers rise with the changes (Season 2 for the Chanter and the Assassin), and the class comparison's index moves with
them.

## The Gladiator on Season 2 (0.2.521)

The third class to leave `kit.game_patches.BEFORE_SEASON_2`. Its kit before this version ran on Season 2's values but
read them the old way: Ruinous Blow's Furor values as Prepare for Battle's (20 % PvE Damage Boost and 3 Critical Hit
for 20 s), and Overhead Slam's level-12 and level-16 options as a certain Critical Hit and the removal of its cooldown.
The kit now follows the 16 December patch notes and the Season 2 tooltips:

* *Furor*, the patch notes' Frenzy: Mocking Blade and Rush Strike grant it for 5 s on hit, Ruinous Blow for 10 s
  (in Prepare for Battle's place) and Rage Burst for 5 s. Each stack is +20 % PvE Damage Boost and +3 % Front Attack
  Damage Boost, up to two, the values and times read from each skill's tooltip. A grant adds a stack and renews the
  time; the game doesn't say whether a shorter grant cuts a longer one short, and the kit doesn't.
* *Overhead Slam* (and its Upward Strike chain): the cooldown is gone and the damage halved (the data: 44 % of its
  value before), and it now "activates while Furor is active". A boss is immune to Knockdown, so on a boss Furor is
  what lets it be pressed: the kit gates it on Furor. With no cooldown the kit keeps the ~1 s cycle the recordings
  showed when the "Remove cooldown" option took it away before (`ASSUME["overhead_spam_cd"]`). Its level-12 option
  is "+30% skill Critical Hit" (a certain Critical Hit before): 30 % more of the Critical Hit stat on both hits. Its
  level-16 option is "Extra damage on 2 stacks of Furor" (it removed the cooldown), with no number: the kit takes 30 %
  on both hits while two stacks last, the value it already takes for Ruinous Blow's "Extra damage on hit".
* *Keeping Furor up.* Pressed on cooldown, the four grants overlap and Furor lasts about half the fight on the
  calibration build. A player renews it instead, so Rush Strike and Mocking Blade wait while Furor has more than 1 s
  left (`ASSUME["furor_refresh"]`): it then lasts 74-77 % of a 120-300 s fight on that build, 90 % on the optimizer's,
  and the calibration build deals 10 % more. Waiting 0.5 s or 2 s instead gives results within 1 % of each other.
* *Ruinous Blow*: 40 s and 100 MP (45 s and 250 MP), 20 % more damage. Its level-8 option is "+1 consecutive use" (it
  was +30 % skill Critical Hit), two presses a cooldown; the notes' charge times "(40s / 20s)" don't say how the two
  presses share it, so both come in the one 40 s cooldown here. Rending Blow's level-16 option takes 1 s off its
  cooldown on hit (it restored MP on a Critical Hit).
* *MP*: Mocking Blade restores 100 MP and Aerial Snare 150 instead of costing 200 and 150; Rending Blow costs 50 (120),
  and so Smashing Blow, which costs what it costs in the recordings.
* *Smashing Blow*, which has no coefficient of its own, was measured as 0.47 of an Overhead Slam press (0.2.319). The
  notes halve Overhead Slam and raise Rending Blow and Smashing Blow by about 20 %, so the kit measures it against
  Rending Blow's tooltip now: 1.05 of it, what the 0.47 was at the same skill levels on the data before Season 2
  (1.04-1.06 at levels 10-20; `ASSUME["smashing_frac"]`).
* *Rage Burst*: +10 % PvE Damage Boost for 10 s as before, Wounded for 20 s (10 s), and Furor. Its level-20 option
  adds a 10 % PvE Damage Tolerance cut to Wounded (it added 10 % PvE Damage Boost to the buff).
* *The other options*: Keen Strike's level-12 option takes 1 s off Aerial Snare's cooldown (Ruinous Blow's before);
  Leaping Slam's level-8 option cuts Impact-type Resist (it gave Prepare for Battle for 3 s); Sword Aura Rampage's
  level-16 option takes 0.5 s off the active skills' cooldowns (`kit.common.add_stagger_skill`, as for the Chanter).
  Assault Strike takes no cooldown reduction and casts 50 % faster, as every class's Assault skill. The rest come with
  the data: Keen Strike's chain about 30 % more damage, Rush Strike 100 %, Zikel's Blessing a 60 s cooldown (120 s).

**The meter.** The decoder tells an MP or Stamina restore from healing by the amount the skill's own text names
([0.2.355](#stamina-and-mp-restores-are-not-healing-02355)), read from the class data. Season 2's text names Mocking
Blade's 100 MP and Aerial Snare's 150, and no longer Rending Blow's level-16 option's 50 MP (Smashing Blow's records)
or Heart Gore's 100 MP (the Assassin, 0.2.519): those two stay known for the recordings made before it
(`meter.a2parser.lookup.BEFORE_SEASON_2_MP`).

**Not modelled.** Focused Block's level-15 option grants Furor for 10 s on a Parry: the kit plays no Parry against a
boss. Experienced Counterstrike's PvE Damage Boost for the party on a Block (0.4 % at level 1, 5.4 % before) was not
modelled before either; its Front Attack Damage Boost is unchanged.

**What it gives.** The optimizer's best boss build with the median level-45 loadout: 13,949 DPS on the data from before
Season 2, 17,879 on Season 2's values with the kit before this version, 18,683 now. Overhead Slam and Upward Strike
are 36 % of it (146 Overhead Slams in the 180 s fight), Ruinous Blow 19 %, Rending Blow and Smashing Blow 19 %. The
bundled presets, whose specializations Season 2 reworded, are searched again
([0.2.520](#the-bundled-presets-load-again-02520)): 32,824 boss DPS at the reported budgets (31,875 before) and 20,470.6
weighted PvP (17,486.5). No Season 2 Gladiator fight has been uploaded to compare it with; the measured values (the
action times, Upward Strike's 1.08 of an Overhead Slam press, the basic chain) are from the recordings before it.

## The Templar on Season 2 (0.2.522)

The fourth class to leave `kit.game_patches.BEFORE_SEASON_2`. Its kit before this version ran on Season 2's values but
pressed Judgment with no cooldown at all (Season 2's data gives none for a skill its base presses several times in a
row) and read Punishment's first damage value as an uncharged press. The kit now follows the 16 December patch notes and
the Season 2 tooltips:

* *Judgment*: up to three presses a cooldown (the tooltip's "Can be used up to 3 consecutive times"), five with its
  level-16 option, on a 7 s cooldown (the notes: 5 s before; `ASSUME["judgment_cooldown"]`), and 30 % more damage
  (the data). It still needs a window: Shield Smite and Doom Shield open one for 5 s (2 s and 3 s before) and reset its
  cooldown, a fresh set of presses; Warding Strike and Shield Rush open it no more. Shield Smite's cooldown is 7 s (10
  s), its level-12 option a Stun chance (it took 2 s off the cooldown).
* *Judgment's options*: level 8, "Deals extra damage on consecutive use", where the notes give "25-100 % based on the
  number of consecutive uses" within 3 s: the kit takes 25 % a press after the first, so +25 % and +50 % for the
  second and third and +100 % for a fifth (`ASSUME["judgment_chain_bonus"]`, a reading). Level 12, "+30% skill
  Critical Hit" (a certain Critical Hit before). Level 16, two more presses and Power of Judgment for 10 s after three
  consecutive presses: +20 % Attack and +10 % Front Attack Damage Boost, the notes' numbers (it removed the cooldown
  before). The level-8 option on an Impact-type status is left out: the kit tracks no Impact on a boss.
* *Doom Shield* (45 s, 30 s before) waits while a Judgment window still has presses left: its reset then gives a fresh
  set rather than throwing the rest away. Pressed on cooldown it lost 5 of 89 Judgments in a 180 s boss fight of the
  typical build with it; waiting, the build deals 2.4 % more (2.6 % over 300 s).
* *Punishment* is an instant press (it was charged, three levels): the tooltip's one damage value, and its press is the
  recorded charged press less its 0.95 s charge (0.61 s; no Season 2 Templar has been recorded). Its level-8 option is
  "+50% Multi-Hit Chance on hit" (+30 % skill speed before).
* *Punishing Strike*, which has no coefficient of its own: 1.05 of a Pummel press, the 1.17 measured (0.2.315) less
  the notes' "PvE damage reduced by approximately 10%" (`ASSUME["punishing_frac"]`).
* *The rest*: Vicious Strike's level-12 option takes 1 s off Warding Strike's cooldown (2 s); Warding Strike's
  cooldown is 45 s (30 s); Assault Fury takes no cooldown reduction and casts 50 % faster, as every class's Assault
  skill; Flash Rampage's level-16 option takes 0.5 s off the active skills' cooldowns (`kit.common.add_stagger_skill`).
  Fury's PvE Damage Boost on Block is 0.5 % at level 1 (5.5 %), from the data.
* *The defensive model*: Warding Strike's tooltip lost the Judgment trigger's time, so Warding's PvP Damage Tolerance
  is its seventh value, where the model read the eighth and would have found nothing.

**Not modelled.** Shield of Protection's level-15 option resets Judgment and opens it for 5 s on a Block: the kit plays
no Block against a boss.

**What it gives.** The optimizer's best boss build with the median level-45 loadout: 20,263 DPS on the data from before
Season 2, 28,636 on Season 2's values with the kit before this version (Judgment 68 % of it, pressed with no
cooldown), 21,053 now. Judgment is 37 % of it, 93 presses in the 180 s fight: three in each of the 31 windows its
26 Shield Smites and 5 Doom Shields open. At the reported budgets of the bundled presets, searched again
([0.2.520](#the-bundled-presets-load-again-02520)), Judgment reaches its level-16 option, five presses a window, and is
57 % of 44,018 boss DPS (35,686 before); 16,504.8 weighted PvP (15,427.2). The level-8 option's reading carries much of
that: its five presses average 1.5 times a plain one. No Season 2 Templar fight has been uploaded to compare it with;
the measured values (the action times, Punishing Strike's share, the basic chain) are from the recordings before it.

## Season 2's elements (0.2.524)

Season 2 makes elements count for four classes. The notes give more of the Sorcerer's, the Spiritmaster's and the
Cleric's skills an element ("Elemental damage will be applied to the ... attack skills": the Spiritmaster gains 16, the
Sorcerer and the Cleric a few each; the Ranger's arrows had theirs already), and the Ranger (Precision, Barrage,
Resonance), the Spiritmaster (Spirit's Descent, Elemental Fusion's option) and the Cleric (Radiant Benediction) buffs
that raise **All Element Damage Boost**. The damage model knew two elements, Fire and Water, from the Sorcerer's Element
Enhancement.

* *A skill's element is its tooltip's*: "deals X Wind damage", "X Water extra damage", "extra Fire damage", "X Fire
  Damage over Time" (`kit.base.tooltip_element`, `ClassData.element`). The parser agrees with every skill in the
  notes' lists that the global client has; two names in them (the Sorcerer's "The Depths", the Spiritmaster's "Curse of
  Despair") are no skill of the global client, and Spirit's Descent's tooltip describes its buff, no damage.
* *The element multiplier*: an elemental hit takes its own element's Boost (`fire_amp` ... `earth_amp`: Element
  Enhancement's Fire and Water Boost, Winter's Fragment's Water Element Boost) and All Element Damage Boost
  (`elem_amp`) in the one element multiplier, as the model took Element Enhancement's Boost before; a hit of no element
  (the melee classes', every Assault skill's) takes neither. One element's Damage Boost (`amp_fire`, Pyroclasm's) and
  the damage it takes from the caster (`vuln_fire`) work for all four. The game doesn't say how All Element Damage Boost
  stacks with an element's own Boost; the model adds them, a reading.
* *Which hits carry it*: a kit tags its own hits, as the Sorcerer's (Fire, Water) and the Cleric's (Earth) do. The
  shared parts, the generic kit (a skill a kit doesn't model, and its proc passives) and the stagger skills, give a
  skill's hits its tooltip's element on Season 2's class data (`ClassData.damage_element`), and none on the data from
  before it: the Ranger, the Sorcerer, the Spiritmaster and the Cleric, which read that data until their own updates,
  keep the numbers they have, and each gets its skills' elements with its Season 2 update. No class's numbers change
  with this version: the four classes on Season 2's data have no elemental skill.

## The Ranger on Season 2 (0.2.525)

The fifth class to leave `kit.game_patches.BEFORE_SEASON_2`, and the first elemental one on
[Season 2's elements](#season-2s-elements-02524). Its arrows deal the element their tooltips name: Wind (Snipe, Tempest
Shot, Marking Shot, Gale Arrow, Burst Arrow, Suppressing Arrow, Deadshot, Arrow Scattershot, every stigma but Explosive
Arrow, and the proc passives), Fire (Drill Dart and its Bleed, Explosive Arrow) and Earth (Snare Shot, Explosion Trap).
The kit before this version ran on Season 2's values with none of the new mechanics: Burst Arrow waited for a Slow, and
nothing raised All Element Damage Boost. It now follows the 16 December patch notes and the Season 2 tooltips:

* *Precision* (Marking Shot, 10 s; 15 s with its level-8 option): +5 % All Element Damage Boost, the tooltip's fifth
  value, besides its +300 Critical Hit. Deadshot still deals 35 % more in it.
* *Burst Arrow* is usable while Precision is up (on a Slowed or Rooted target before) and grants *Inspiration*, the
  notes' Resonance: +20 % All Element Damage Boost for 5 s, 7 s with its level-16 option (a 25 % chance to reset its
  cooldown before). Its level-12 option is "Extra damage on hit" with no number: 30 %, as the other kits take such an
  option (`ASSUME["extra_damage_frac"]`, a reading).
* *Explosive Arrow* (stigma) waits for Inspiration. In it, it deals 50 % more (100 % from stigma level 10) and opens
  Arrow Scattershot for its tooltip's 3 s, stagger or not. Level 5 takes 20 s off its cooldown, level 20 half of what is
  left of it on a hit in Inspiration (it dealt 20 % more on a Slowed or Rooted target before).
* *Arrow Scattershot* outside a stagger: one train of presses in each window Explosive Arrow opens (its own action,
  `arrow_scattershot_window`; the recorded train, 18.2 hits in 2.49 s at 0 % Combat Speed, fits in the 3 s). It is the
  same skill on the same key, so a macro or a hotbar holds it once: the window press is a chain step of the stagger
  action (`Action.chain_of`), which the macro's Arrow Scattershot key presses while the window is open. Each hit adds a
  *Barrage* stack, +1 % All Element Damage Boost for 5 s, up to 10. Its level-16 option takes 0.5 s off the active
  skills' cooldowns a hit (`kit.common.add_stagger_skill`, the "Mastery skills" reading of
  [0.2.518](#the-chanter-on-season-2-02518); 1 s off every cooldown before).
* *Drill Dart's Bleed* lasts its tooltip's 6 s, 8 s with its level-8 option (Season 2 put two reductions ahead of the
  time in the tooltip, where the kit read it). *Snare Shot's Slow*, which Rooting Eye's proc needs, lasts 3 s (5 s), 5 s
  with its level-16 option; Snare Shot no longer opens Burst Arrow.
* *Stigmas*: Bow of Blessing's cooldown is 60 s (90 s since the 25 November patch). Vaizel's Authority from level 15
  multiplies Hunter's Resolve, a Critical Damage Boost, by 1.5 (Hunter's Soul before, which the kit left out). Assault
  Smite takes no cooldown reduction and casts 50 % faster, as every class's Assault skill.
* *A fix from before Season 2*: Vaizel's Authority and Bow of Blessing last their tooltip's time at the stigma's level,
  10 s at level 1 and 0.5 s more a level (15.5 s at the typical build's level 12). The kit gave both 20 s at every
  level, though the recorded Rangers' Multi-Hits had shown Bow of Blessing's own time
  ([0.2.382](#multi-hit-from-the-recordings-02382)). The Gladiator's kit still gives Zikel's Blessing's other stats 20 s.
* *The defensive model*: Ambush Kick's stigma-level-10 option is a second of Stealth, where it was a 10 % shield.

**Not modelled**, as before Season 2: Marking Shot's level-12 option (a second press), and Vaizel's Authority's
level-10 (Focused Eye's effect ×1.5) and level-20 (a cooldown cut on a Critical Hit) options.

**What it gives.** The optimizer's best boss build with the median level-45 loadout: 13,099 DPS on the data from before
Season 2, 15,714 on Season 2's values with the kit before this version, 17,924 now. Deadshot is 17 % of it, Tempest
Shot 13 %, Burst Arrow 11 %, Drill Dart and Explosive Arrow 10 % each and Arrow Scattershot 4 %; Precision is up the
whole fight, Inspiration 36 % of it and Barrage 38 %, and each of the 7 Explosive Arrows opens a window the kit presses
Arrow Scattershot in. At the reported budgets of the bundled presets, searched again, the boss build reaches 39,535 DPS
(21,779 before), 15,905.1 weighted PvP (13,197.7). The boss build's jump is Season 2's combination at high stigma levels:
Explosive Arrow at level 20 halves its cooldown in Inspiration (13 presses in 180 s), each opens a window, and each
window's train, with Arrow Scattershot's level-16 option, takes about 9 s off every active skill (Burst Arrow, Marking
Shot and Gale Arrow 22 presses each). It rests on the "Mastery skills" reading and on a whole train in each window. No
Season 2 Ranger fight has been uploaded to compare it with; the measured values (the action times, Arrow Scattershot's
train, the basic chain) are from the recordings before it.

## The Sorcerer on Season 2 (0.2.527)

The sixth class to leave `kit.game_patches.BEFORE_SEASON_2`. Its kit would have misread Season 2's data in two places:
Cold Snap's cooldown, which Season 2's tooltip puts after Chill's time, and Bittercold Wind's damage (below). The kit
now follows the 16 December patch notes and the Season 2 tooltips:

* *Hellfire*: its use grants Overheated for 7 s, and it deals 150 % more while Overheated is active; a press while
  Overheated is still up removes it. The kit took it that every press lands in the Overheated its own use grants:
  2.5 times (`ASSUME["hellfire_heat"]`, a reading), on a base the data lowers by about 20 %. A Season 2 recording
  showed it wrong in 0.2.547: only a press within an earlier press's Overheated gains it
  ([below](#hellfires-overheated-from-a-season-2-recording-02547)). The other reading, only a
  second press within 7 s gaining it, which a 30 to 45 s cooldown hardly allows, would leave Hellfire about 20 % weaker
  than before Season 2, a cut the notes don't announce. The archived fidelity comparison with the top Korean dummy
  logs (the Korean client got Season 2 in January 2026) had Hellfire at 21.4 % of the damage against 8.6 % in the kit
  before, about the 2.5 times the reading gives, if Korea's Hellfire changed the same way.
* *Bittercold Wind*: a 1 s summon of 20 hits whatever the Combat Speed, which together deal the tooltip's value, on a
  20 s cooldown. Season 2's tooltip value is 5.58 times the one before it, while the notes say the hits and the
  damage stay as they were. The recordings settle it: before Season 2 a Bittercold Wind summon landed 13 to 18 hits
  (most 18), each about 2,300 damage beside the same player's Blaze at about 9,000 and Ice Chain at about 5,600 (seven
  fights of two players): 0.42 of the old tooltip at the typical build, about 0.28 of it before crits and boosts,
  which is the new tooltip's twentieth. The kit before took the old tooltip for the whole cast's damage over 7 hits,
  about a fifth of what a cast dealt, as the Korean logs' share had shown (14.3 % against the kit's 5.2 %). Its level-8
  option is "Up to +20% damage when less targets are hit" (+1 s summon before): +20 % on a boss; its level-16 option
  takes 20 s off Frost's cooldown on use (1 s a hit before).
* *Winter's Shackles*: a 45 s cooldown (40 s), and 3.7 times its damage before in the data. Its level-8 option grants
  Winter's Fragments for 10 s: +7 % PvE Damage Boost and +7 % Water Element Boost (and +3.5 % PvP), the notes' numbers
  (+20 % PvE Damage Boost for 5 s before). *Winter's Illusion*, its chain, keeps its measured 1.5 times a Winter's
  Shackles hit, so it rises with it (the notes: +250 % PvE damage), and deals 150 % more to a target with Frost
  (`ASSUME["illusion_vs_frost"]`). Whether the data's raise is Winter's Shackles' own, or Winter's Illusion's shown on
  its parent, no recording can tell yet.
* *Glacial Smite* deals its tooltip's extra Water damage to a target with Frost (the tooltip's "Frozen"). *Cold Snap*
  also strikes a target with Frostbite (Cold Storm's), deals Water damage and inflicts Chill, which lowers Frost
  Resist, nothing a boss's damage uses; its cooldown is the tooltip's last time value.
* *Elements*: Grace of Enhancement (+50 % damage in the data), Vitality Evaporation, Lumiel's Space and The Depths deal
  Fire damage, Soul Freeze and Cold Snap Water, as their tooltips say.
* *The rest*: Enhanced Embers deals 20 % more (`ASSUME["embers_bonus"]`); Fire Wall's and Cold Storm's summons are
  usable while moving and unaffected by Combat Speed, as the kit already played them; Assault Bombardment takes no
  cooldown reduction and casts 50 % faster, as every class's Assault skill; Firestorm and Blaze deal about 20 % more,
  from the data; Flame Scattershot's level-16 option takes 0.5 s off the active skills' cooldowns a hit
  (`kit.common.add_stagger_skill`; 1 s off every cooldown before).

**Not modelled**: Frost Burst's and Winter's Illusion's PvP damage changes (+15 %, +5 %), which the data doesn't carry.

**What it gives.** The optimizer's best boss build with the median level-45 loadout: 20,544 DPS on the data and kit from
before Season 2, 34,719 now. Hellfire is 33 % of it (18 % before), twelve charged presses each in its own Overheated (up
43 % of the fight), Bittercold Wind 16 % (8 %) and Winter's Illusion 5 %; Winter's Fragments is up 25 % of the fight.
Much of the rise rests on the Hellfire reading: with Hellfire at its base the same presses would be about 13 % of the
damage and the build about a fifth lower. The typical build reads 14,887 (12,285 before; Season 2's typical build wears
five stigmas, Delayed Explosion the most levelled), 5 % of it from Overheated, since its default priority presses
Hellfire uncharged. At the reported budgets of the bundled presets, searched again (the class comparison's boss build,
also the Sorcerer's example in `results/sorcerer_l45`, and the PvP build): 78,525 boss DPS (49,658 before), Hellfire
38 % of it in 21 charged presses, Firestorm's level-12 option cutting its cooldown; 14,256.9 weighted PvP (10,485.9). No
Season 2 Sorcerer fight has been uploaded to compare it with; the measured values (the action times, Flame Scattershot's
train, the basic chain, Winter's Illusion's share) are from the recordings before it.

### Hellfire's Overheated, from a Season 2 recording (0.2.547)

The first public upload with a Sorcerer since Season 2 (a party of seven in one of its new dungeons: five boss fights
and two others) settles how Overheated works. The Sorcerer pressed Hellfire 73 times, each a charged press of two hits.
Read by the notes' rule, where a press without Overheated grants it for 7 s and a press while it is up removes it,
17 presses came while it was up. Their plain hits (no Critical Hit, Perfect or Double) are 2.61 times the other
presses' by median (250,076 against 95,854 damage; 13 and 43 hits), and the two groups don't overlap: the smallest
boosted plain hit (159,357) is above the largest other one (140,477). So the press that grants Overheated lands at its
base, the next press within 7 s deals 150 % more and grants none, and the press after that lands at its base again
(one came 6.6 s after a boosted press, at its base). The kit took every press to land in its own Overheated; it now
boosts a press only while an earlier press's Overheated is up, and removes it then (`kit.sorcerer`,
`ASSUME["hellfire_heat"]` stays 2.5). Overheated raises Hellfire alone: the player's other skills hit as hard inside
it as outside (by median, Firestorm 1.10 times, Blaze 1.17, Fire Wall 1.00, Cold Storm 0.93).

Presses within 7 s of each other are common because Firestorm's level-12 option takes 2 s off Hellfire's 45 s
cooldown for each fireball: the recorded Sorcerer pressed Hellfire every 8.7 s by median, 19 of 68 gaps under 7 s.
Hellfire's base looks right: its recorded hits at their base are 6.3 times the same player's Blaze hits, against about
5.8 from the kit's values at levels 16 to 20. The recording's Hellfire is 37 to 45 % of the player's damage in its five
boss fights, a fire build (Blaze 15 to 20 %, Fire Wall 6 to 10 %) unlike the bundled build, which also leans on
Bittercold Wind. The Korean dummy logs' Hellfire share (21.4 %), which 0.2.527 read as every press boosted, comes from
other builds pressing faster (24 hits a minute). This is one player's fight; more Season 2 Sorcerer fights should
confirm it ([roadmap](COMBAT_ROADMAP.md#-outstanding--still-to-build-or-verify)).

**What it gives.** Hellfire is now a quarter of the bundled boss build's damage, not two fifths: the build (the class
comparison's, also the Sorcerer's example in `results/sorcerer_l45`) reads 63,316 boss DPS against 78,043, with Hellfire
25 % of it (39 %) in 20 charged presses, 3 of them in Overheated. A new search found nothing better (56,793), so the
build stays, re-evaluated. The class comparison's typical top build reads 41,888 (54,113), and the typical build's
default priority 12,936 (13,692). The PvP mode doesn't read Overheated, so the PvP numbers don't change. Against the
Korean dummy logs the typical build's shares overlap less (58 % against 67 %: Hellfire 9.5 % against their 21.4 %), as
expected of a build that presses Hellfire far less often than those players (uncharged, 5 times in its three-minute boss
fight, where they land 24 Hellfire hits a minute).

## The Spiritmaster on Season 2 (0.2.528)

The seventh class to leave `kit.game_patches.BEFORE_SEASON_2`. Its kit would have misread Season 2's data in three
places: Spirit's Descent's tooltip, now an All Element Damage Boost, which the kit read as a proc's damage (it raised an
error); Jointstrike: Curse's joint attack, whose values Season 2 moved two places on; and Dimensional Control, which no
longer waits for a Spirit skill. The kit now follows the 16 December patch notes and the Season 2 tooltips:

* *The summons* come back every 10 s (15 s); the Water Spirit restores 40 MP (20), which the kit doesn't count.
* *Dimensional Control*: no Spirit skill needed, a 30 s cooldown (pressed in the second after a Spirit skill before),
  Wind damage, a 10 s Slow, and on use the Spirits' Combat Speed doubled for 7 s, 9 s with its level-8 option ("Extra
  damage after 3s" before). The kit doubles what a Spirit does in it: a skill use that comes while it lasts counts
  twice, with its element for Four Elements, and a basic attack that lands in it twice; the Ancient Spirit swings
  twice as often. Its level-8 Multi-Hit option is "+300 skill Accuracy", its level-16 Root a Seal.
* *Spirit's Descent*: 10 s on any summon, the Ancient Spirit's too (30 s before), All Element Damage Boost: 5.3 % at
  level 1 and 0.3 % a level (11 % at 20), from the data. A Spirit comes every 2.5 s, so it is up almost all the time.
  While it is, Elemental Fusion deals 100 % more, its delayed damage too (`ASSUME["fusion_descent"]`), and Element
  Unification's Critical Damage Boost counts 1.5 times.
* *Elemental Fusion*: about 35 % less PvE damage in the data, and its level-8 option's delayed damage 10 % less:
  0.216 of the hit (0.24 measured).
* *Spirit Revitalization* takes 1 s off the Ancient Spirit's cooldown only, on a 21 % chance at level 1 and 1 % more a
  level, once a second; it took time off every Spirit's before, which the kit didn't count. The Ancient Spirit's
  level-10 option takes 30 s off its cooldown (1.5 times Spirit's Descent before).
* *The joint attacks* (Jointstrike: Curse, Jointstrike: Destructive Attack) list one value a Spirit; the kit takes the
  one of the Spirit present, the Ancient Spirit while it stays, else the Spirit summoned last, at the place its tooltip
  names it. The kit before took the Water Spirit's from a fixed place; for Jointstrike: Destructive Attack that place
  held the Fire Spirit's value.
* *Elements*, as the tooltips say: Fire (Soul's Cry, Elemental Fusion, Magic Block), Wind (Jointstrike: Curse and
  its Curse, Dimensional Control, Corrode, Siphon), Earth (Jointstrike: Destructive Attack, the Ancient Spirit) and
  Water (Consecutive Countercurrent); the Spirits' own hits keep their elements.
* *The rest*: Assault Terror takes no cooldown reduction and casts 50 % faster, as every class's Assault skill;
  Rapid Scattershot's level-16 option takes 0.5 s off the active skills' cooldowns a hit
  (`kit.common.add_stagger_skill`).

**Not modelled**, as before Season 2: Elemental Fusion's level-8 "+10% all Element Boost on hit" and its level-12
charged press. Nor the healing and status changes (Jointstrike: Curse's, Jointstrike: Corrode's), which a boss's damage
doesn't use.

**What it gives.** The optimizer's best boss build with the median level-45 loadout: 16,550 DPS on the data and kit from
before Season 2, 23,815 now. Elemental Fusion is 29 % of it with its delayed damage, 63 presses all during Spirit's
Descent (up the whole fight), Combustion 19 % and the Spirits' skills and attacks 29 %; Dimensional Control's haste is
up 34 % of the fight, and the Ancient Spirit comes 5 times (3 before), its level-10 option and Spirit Revitalization
taking time off its cooldown. The typical build reads 15,822 (12,345 before). At the reported budgets of the bundled
presets, searched again: 25,125 boss DPS (17,205 before) and 30,902.8 weighted PvP (48,410.1). The PvP build falls
because the PvP mode, the generic player-target kit of every class (`kit/pvp.py`), reads the tooltips, which since
Season 2 carry the PvE value where the notes change PvE damage only: Elemental Fusion's 35 % cut, which a player
shouldn't take, is most of it; giving the PvP mode the PvP values is a change of its own, for every class. No Season 2
Spiritmaster fight has been uploaded to compare it with; the pet cadence is the one measured before it.

## The Cleric on Season 2 (0.2.529)

The eighth and last class to leave `kit.game_patches.BEFORE_SEASON_2`, which is now empty. On Season 2's data the kit
from before ran, but on rules the game no longer has: Condemnation usable while Chain of Torment's damage over time is
on the target, a certain crit on Earth Punishment's targets and its cooldown reset on a crit, the Condemnation build of
*The Cleric's Condemnation build (0.2.310)*. The kit now follows the 16 December patch notes and the Season 2 tooltips:

* *Condemnation* is usable for 3 s after Chain of Torment and 2 s after Debilitating Mark, the times their tooltips
  give ("[Condemnation] becomes available for 3s on skill use"); a window already open longer stays. Its level-12
  option is +300 skill Critical Hit (its cooldown reset on a Critical Hit before) and its level-16 option removes its
  cooldown (a certain Multi-Hit before), so with it Condemnation is pressed back to back through each window. Without
  it, on its 3 s cooldown, a window holds one: the kit holds Debilitating Mark while Condemnation's cooldown would
  outlast the 2 s it opens. Pressed as soon as it was ready, right after the Condemnation Chain of Torment opened,
  half of Debilitating Mark's windows went unused: 18 Condemnations in the typical build's three minutes, 26 held.
  That is a player's choice rather than a rule, and a macro, which presses a skill as soon as it is ready, doesn't
  make it.
* *Earth Punishment*'s level-5 option halves its damage over time's interval, the same ticks twice as often
  (Condemnation's certain crit on its targets before).
* *Radiant Benediction*, on landing an attack, gives All Element Damage Boost for 10 s on a 10 s cooldown: 0.3 % a
  level, from the data, up the whole fight.
* *Damage*: Earth's Retribution and its chain, Condemnation and Empyrean Lord's Grace about 50 % more PvE damage,
  Divine Aura 60 %, Bolt 30 %, Judgment Thunder and Divine Punishment 20 % and Noble Aura 10 %, all in the data (the
  kit's chain steps are shares of Earth's Retribution and Judgment Thunder, so they follow). Light of Protection's PvE
  Damage Boost is 5.5 % at level 1 and 0.5 % a level, 11 % at the typical build's level 12 (16 % before).
* *Elements*, as the tooltips say: Earth (Earth's Retribution, Chain of Torment, Condemnation, Divine Aura, Earth
  Punishment, Noble Aura, Empyrean Lord's Grace, Root, Power Burst, Voice of Doom) and Wind (Judgment Thunder, Bolt,
  Debilitating Mark, Lightning Strike Scattershot). Thunder and Lightning, Discharge and Divine Punishment, which have
  no tooltip of their own, take their chain's element; Assault Mark's tooltip names none. The damage over time of
  Chain of Torment, Debilitating Mark and Earth Punishment is their skill's.
* *The rest*: Debilitating Mark's animation is 30 % faster; Assault Mark takes no cooldown reduction and casts 50 %
  faster, as every class's Assault skill; Lightning Strike Scattershot's level-12 option now reads "Lands as a
  Multi-Hit" ("Multi-Hit on hit" before; `kit.common.add_stagger_skill` reads both), and its level-16 option takes
  0.5 s off the active skills' cooldowns a hit.

**Not modelled**: the heals' changes (Healing Light and Radiant Recovery used at once, Radiant Recovery's cooldown
option, Healing Enhancement's Heal Boost, Salvation's Incoming Heal), Heal Block's and Voice of Doom's heal and HP
absorption cuts, and Assault Mark's Defense and All Element Tolerance, none of which a boss's damage uses; the heals
keep the measured rate of *The Cleric's heals and basic chain (0.2.317)*. Those two sections describe the game before
Season 2.

**What it gives.** The optimizer's best boss build with the median level-45 loadout: 17,078 DPS on the data and kit
from before Season 2, 17,328 now, with the same stigmas and option picks (Earth Punishment 10, Prayer of Amplification
5, Light of Protection 7, Power Burst; Condemnation's second and fourth options, now +12 % and +300 skill Critical
Hit). Condemnation is 12 % of it, 27
presses (46 % and 110 before), and the rest's higher damage makes up for it: Bolt 19 %, Divine Aura 14 %, Empyrean
Lord's Grace 11 %, Judgment Thunder with Divine Punishment 17 %; Radiant Benediction is up 97 % of the fight. That
loadout's Condemnation reaches level 14 (10 trained, 4 from the Daevanion board), short of its no-cooldown option: at
16 the typical build with it reads 12,886 against 9,860 with the Critical Hit option alone, Condemnation 94 presses and
42 % of the damage. The typical build reads 9,623 (7,934 before); its stigmas follow the top players' picks that
metabot.gg lists, which since Season 2 are Light of Protection, Noble Aura, Prayer of Amplification, Yustiel's Power
and Salvation, with Earth Punishment no longer among them. At the reported budgets of the bundled presets, searched
again: 29,050 boss DPS (29,700 before) and 11,416.7 weighted PvP (8,062.8). With the reported bonus skill levels
Condemnation reaches its no-cooldown option, which the boss build takes with the +300 Critical Hit one: 96 presses, 30 %
of its damage. The PvP build rises because the PvP mode reads the tooltips, which carry the PvE values where the notes
change PvE damage only (*The Spiritmaster on Season 2 (0.2.528)*), and the notes raise only the Cleric's PvE damage.
None of the archived recordings is from Season 2, so none checks these readings yet.

## The Brawler on Season 2 (0.2.530)

**What changed.** metabot.gg has shown the Brawler's class page since the 16 December update (read 18 December): its 35
skills with names, tooltips and values at every level. The calculator now scores a Brawler imported from its official
profile, on a kit of its own (`kit/brawler.py`), and the launch sync and a refresh read the page with the eight
classes'. metabot.gg tracks no Brawler players yet, though: the page's top-player picks, gear and enchant lists are
empty. So there is no median gear for a default loadout, no typical build and no reported point budgets for a bundled
build. The class picker, the planner's build drafts, the bundled builds and the class comparison leave the Brawler out
(`a2log.IMPORT_ONLY_CLASSES`, which replaces `UNMODELLED_CLASSES`), and an imported Brawler's report has no typical top
build to compare with (`scenarios.has_typical_build`). The import says that its numbers rest on the tooltips and the
Korean runs.

*Since 0.2.551* the data decides instead (`scenarios.import_only`): once the launch sync reads top-player picks on the
Brawler's page and makes its median loadout from them, the class picker lists it, the planner plans it from that
loadout and its typical build, and an imported Brawler's report compares with that build, with no new release. Its
bundled builds and its row in the class comparison come with a release that searches them, at the point budgets the
server reports for Brawlers by then; until that release the planner's build drafts (the build workspace's catalog, made
from the bundled class data) still leave it out. On 21 December metabot.gg's leaderboards had indexed two level-45
Brawlers in NA East, and no other public source lists the picks the typical build needs (skill and stigma levels,
Daevanion nodes, gear by slot): a published analysis of the 26 strongest gives their stigmas and arcana but no skill
levels or boards.

**What the kit rests on.** No global Brawler fight has been recorded. Its values are the Season 2 tooltips'; its rhythm
comes from the top ten Korean training-dummy runs on A2DIL (a minute each, read 19 December 2026), whose per-hit
timelines give:

* *Rampage* up 98.7 % of the minute in the median run (79.6–100 %). The kit presses it first and keeps it up the whole
  fight; Rage itself is not counted. The global Brawler may not keep it up as long: the runs press Exploding Fist,
  whose 300 Rage feeds Rampage, every 3.2 s and Ascending Blow every 5.5 s (median), where the global client gives both
  a 10 s cooldown. The Korean version differs there, and the kit uses the global cooldowns.
* *The basic chains.* A Roundhouse chain step takes two server ticks, and beside 70 % of them a step of Flurry's chain
  lands in the same tick (34.4 Roundhouse and 24.0 Flurry chains a minute). Per hit, Roundhouse, Cross Hook and Haymaker
  deal 0.36, 0.67 and 0.71 of the run's mean hit in 3, 2 and 2 hits, and Flurry, Torrent and Beatdown 0.22, 0.31 and
  0.38: the follow-ups' presses are 1.24 and 1.31 times Roundhouse's and 0.94 and 1.15 times Flurry's. Roundhouse's
  press against Flurry's, 1.64, is the tooltips' 75 % against 45.6 %, so the Korean and global values agree there.
* *Action times*: 0.57 s at 0 % Combat Speed for a Roundhouse step with its Flurry step and 0.33 s for every other
  press, the runs' cycles (0.45 and 0.26 s) at the global median gear's 8.2 % Combat Speed and Rampage's 18.8 %. Their
  players' own Combat Speed isn't shown; more would make these longer.
* *Exploding Fist [Rampage]* lands two hits a press. *Ascending Blow*'s hits are 12.7 times a Roundhouse step's, what its
  tooltip gives in Martial Spirit (+150 %): the players hold it for Martial Spirit, which the kit does (Ground Smash then
  waits for the next Ascending Blow). Exploding Fist's hits aren't, so the kit presses it when ready.
* *Chain Fist [Rampage]* comes every 1.5 s, about once a Roundhouse chain: Roundhouse's hits take 1 s each off its
  cooldown in Rampage (2 s with Roundhouse's level-16 option, which all ten runs take).

*Typhoon Flurry*, the stagger skill (the dummy is never staggered), takes the median of the eight other classes'
recorded stagger trains (19.25 hits over 3.16 s, each 0.215 of the tooltip), each hit taking 1 s off Exploding Fist's
and Ascending Blow's cooldowns, as its tooltip says (`kit.common.add_stagger_skill`'s `cuts`).

**What it models.** Rampage's Combat Speed, Front Attack Damage Boost and PvE Damage Boost, its options' +5 % PvE
Damage Boost and +5 % Double Chance, and its level-16 option's Martial Spirit on use; Rampage Boost's Attack in
Rampage. The chains and Chain Fist's cooldown; Martial Spirit (3 s from Ground Smash, +150 % for Ascending Blow and
Exploding Fist). Chain Fist's options (+20 % on a Front Attack, a certain Critical Hit in Rampage), Roundhouse's,
Flurry's (+50 % Multi-Hit Chance, +30 % skill Critical Hit, its Critical Damage Boost stacks, which its chain keeps at
five), Ascending Blow's, Exploding Fist's (+10 % Front Attack Damage Boost) and Ground Smash's (a second use). The
options "+50 % damage to targets with Incapacitated Immunity" apply to a dungeon boss, as the Templar's Annihilate
does (0.2.320). The stigmas: Ferocity's PvE Damage Boost (+100 Critical Hit from level 10, Rampage Boost ×1.5 from
15), Phantom's clones (a 15 % chance a hit, +10 % from level 5, each clone its tooltip's hit), Pulverize's two strikes
every eighth counted hit (fifth from level 10; a hit counted at most every 0.5 s), Full Force at its tooltip's lowest
damage (it rises 50 % for each 10 % of the Rage it spends, which the kit doesn't count) and the other damage stigmas
from their tooltips. The passives: Dominance, Impact Hit, Shatter Frontline (its Accuracy and Critical Hit, and a 25 %
chance of extra damage on a Front Attack, once a second), Lightweight (extra damage once a second on a target at half
its HP or more) and Impact Blow (the same on a Staggered target). In the boss scenario every Brawler hit lands from the
front, as no recorded shares exist (the Korean runs hit the dummy 95–99 % from the front), and no parry rate applies.

**Not modelled.** Sweeping Kick and Focused Block, which work on Blocking the boss's attacks (the Korean runs press
Sweeping Kick 2.3 times a minute, 2.9 % of their damage); Shoulder Tackle, whose damage comes after a Dodge or in flight
as the Templar's Shield Rush's does, and which the runs never press; Whirlwind's single-target option; Rage, and Full
Force's rise with it; Defiance, the defences and the healing.

**What it gives.** A test build (level-10 skills; Phantom 15, Pulverize and Ferocity 10) on the training dummy overlaps
the Korean runs' damage shares by 79 %, their Rampage variants and chain steps counted as the skills they belong to
(`report.kr_share_overlap`; without that, 73 % of their damage read as skills missing from the global client). Its
shares: Exploding Fist 15 %, Ascending Blow 14 %, Chain Fist 10 %, the Roundhouse chain 25 %, Flurry's 9 %, Phantom 7 %
and the passives' procs 12 %; the runs': Ascending Blow 16 %, Phantom 15 %, Chain Fist 14 %, Exploding Fist 10 %, the
Roundhouse chain 20 % and Flurry's 7 %. The character optimizer runs on an imported Brawler as on any class.

## Zikel's Blessing and Lunge Stance last their tooltip's time (0.2.533)

The Gladiator kit gave its two buff stigmas a fixed +20 % for a fixed 20 s, whatever their level, as the Ranger kit
did Vaizel's Authority and Bow of Blessing until 0.2.525. Both tooltips give +20 % (Zikel's Blessing's Attack,
Lunge Stance's Combat Speed) for a time that grows with the stigma's level: 10 s at level 1, 12 s at 5, 14.5 s at 10,
17 s at 15 and 20 s at 20, on a 60 s cooldown. The kit now reads the share and the time from the tooltip
(`kit.gladiator._stigma_buff`); Zikel's Blessing's level-10 PvE Damage Boost and level-15 Multi-Hits come with it as
before, the Multi-Hits already for the buff's own time.

A build with either stigma below level 20 reads lower: the typical build, whose Zikel's Blessing is at level 12
(15.5 s, up 32 % of a boss fight against 39.5 %), goes from 12,175 to 11,976 boss DPS. The bundled builds and the
class comparison's typical build at the reported budgets carry Zikel's Blessing at level 20, so they don't change.
Still not modelled: Zikel's Blessing's +100 Accuracy (a buff's Accuracy doesn't reach the parry chance, and the
recorded Gladiators are parried 0.04 % of the time) and Lunge Stance's options (its Double Chance, its ×1.5 Identify
Weakness and its cooldown cut).

## The Ludra raid on Easy and Hard (0.2.570)

Abyssal Forge: Ludra is three instances, one a difficulty, each with its own copy of the raid's 22 NPCs:

| Difficulty | Instance | Rahu, Ketu, the Central Reactor, Eternal Ludra | Frenzy timer |
| --- | --- | --- | --- |
| Easy (Exploration) | 600081 | 2301030, 2301031, 2301032, 2301038 | none |
| Normal (Conquest) | 600082 | 2301006, 2301007, 2301008, 2301014 | 10 min |
| Hard (Conquest [Hard]) | 600083 | 2300282, 2300283, 2300284, 2300290 | 10 min |

The community catalog the meter reads has Normal only. A fight on Hard or Easy was recorded as "Combat 1", "Combat 2" and
so on, without a boss, a dungeon or the raid type: among the 100 public uploads listed on 2 January 2027, 51 fights carry
Hard's instance and 2 carry Easy's, and none has a name.

**Evidence.** DBAion2's tables of 30 December 2026 give the three instances their difficulties and list the 22 NPCs three
times in the same order, with the same names, levels and grades. The internal names of the raid's stones carry the
difficulty: `M_PD_ReforgedAbyss_Hard_AbyssStone_01` (2300291), `M_PD_ReforgedAbyss_AbyssStone_01` (2301015) and
`M_PD_ReforgedAbyss_Easy_AbyssStone_01` (2301039). Two public uploads of 21 December fight Hard's Central Reactor, Ketu and
Eternal Ludra in instance 600083. No recording shows an Easy boss yet, so Easy's codes rest on DBAion2 alone. The timers
are metabot.gg's for the raid, 10:00 on Normal and on Hard; no recorded pull has shown Hard's yet.

**How they are added.** `meter/a2parser/data/npc_additions.json` holds rows the catalog lacks, apart from its generated
tables. A row names the same NPC on another difficulty and takes over its name in every language, its boss flag, category
and portrait; the dungeon and the tier are its own. Whatever the catalog has for a code wins, so a catalog that gains these
rows replaces them. Normal's bosses get their tier the same way, so the raid's difficulty is told apart on all three.

**The name list.** The NPC names of `catalog-supplement.json` are DBAion2's of 30 December too: 97 more, event traders,
ordinary monsters and internal names for the most part. Its dungeon names stay those of 30 October but for Ludra's two
rows. The new table files other dungeons' Transcendence ids under Krao Cave, Submerged Life Temple's first tier (610010)
and Mirror of Scarlet Desire's (610020) among them, and taking it whole would also renumber the stages of the dungeons it
took them from.

**Recorded fights.** A log saved in the app before this version stays as it was recorded. An upload keeps its fights'
titles and results too, but the log server works out the dungeon, type and difficulty from the recorded ids, and fills
those in once its analyzer moves to this version (checked with its code on the two uploads above).
