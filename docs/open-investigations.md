# Open investigations

Findings from issues investigated against the **live server's real uploaded logs** (pulled via the
public API) and the server source. Each entry records what was found, what was fixed, and what
remains gated on inputs outside the client (chiefly capture packet loss). Complements the
high-level gated items in [the roadmap](COMBAT_ROADMAP.md).

## Ranked logs showing 0 — a real bug (fixed 0.2.268) plus genuine capture loss

Running the real gate (`aion2calc/combat/quality.py` `assess()`) over 40 recent public uploads
(630 segments) returned **0 eligible**. Two reasons fired on nearly everything, and both were
**whole-session facts applied to every fight**:

- `storage_boundary` (**100%** of segments) — set on every rolled-over archive part *and its
  continuation* (`meter_runner.py:536,560`), so any session long enough to roll storage over (all
  of them) marked every fight, even fights wholly captured inside one part. Clean 0-drop captures
  were flagged too.
- `capture_loss` (**97.6%**) — `pcap_dropped`/`pcap_if_dropped` are **cumulative since capture
  start**, so one early buffer overflow unranked every later fight (the identical drop count was
  stamped on 17 different logs). **0.2.292:** the recorder places each loss in time and stamps every fight with the losses inside its own window (`capture_loss` per segment) and each continuation part with its counter baseline (`part_baseline`); the gate charges a fight only with those, and the log server derives the baseline from the previous part for older uploads. The whole-session reading remains only for single-part uploads from older clients.

**Fixed (0.2.268).** `assess()` now attributes both per fight: a self-contained fight (its own
start observed *and* its own verified end — a kill or a cleanly completed run) is no longer gated
by a part-edge boundary, and dropped packets use a fraction budget (like the 0.2.258 frame-skip
budget). A genuinely truncated fight, or a materially lossy capture, is still gated. The server
re-derives eligibility on reindex (`reports.index_log` → `assess`), so server **0.2.87** bumps the
pin and `REPORT_INDEX_VERSION` to re-rank the existing corpus, not just new uploads.

**Remaining blocker is NOT a gate bug — it is capture packet loss.** In the sampled corpus every
actual boss kill came from a session that dropped **26–51% of its packets** (kernel/pcap buffer
overflow — the capturing PC can't keep up with AION 2's traffic). A parse built on half the packets
is unreliable and correctly stays unranked. Populating the leaderboard depends on reducing that
loss at capture time (larger pcap buffer / capture-path performance), not on further gate changes.

## Logs page split into tabs — endpoints already existed (shipped)

**Correction to the earlier note here:** it previously said the open server "lacks the
leaderboard/progression/speed endpoints." That was wrong — it was written without the server repo
attached. The server already serves **all five** tab endpoints, live:

| Tab | Endpoint |
| --- | --- |
| Community combat logs | `/api/v1/logs` (one row per encounter, from each log's `contexts[]`) |
| Completed-run speed | `/api/v1/run-leaderboard` |
| Boss progression | `/api/v1/encounter-progression` |
| Class performance | `/api/v1/stats`, `/api/v1/stats/<class>` |
| Highest observed build points | `/api/v1/progression` |

So this was a **client-only** build: `site/logs.html` + `site/logs.js` now render the five tabs
defensively through `A2.api`. The Completed-run speed tab (and the DPS leaderboard) read empty
until the 0.2.268 ranking fix propagates and clean runs qualify — the same root cause as ranked=0.

## Enemy NPC types — the skill-provenance reclassification is detrimental; do NOT ship it

Verified against the real logs. Across 432 PvE segments there are 302 untyped enemies (`mob_code:
None`); across 198 PvP segments there are **0** (every PvP "enemy" is correctly `is_player: True`),
so the "player falsely flagged as enemy" case the fix targeted **does not occur** in practice.

The proposed fix — reclassify a mob_code-less actor as a player if it cast a skill
`job_from_skill` maps to a class — was tested on the real logs: **8 untyped enemies cast a
player-job skill, and all 8 are real mobs** (e.g. `Enemy #502` → mapped to "Chanter" yet it *took
85,649 damage from a party member*). Shipping it would flip real mobs into the player DPS tables
and corrupt rankings. **Decision: do not ship it.** NPCs share skill IDs with player classes, so
skill provenance is not a safe signal.

### Why the mobs stay "unidentified" — it is capture loss, not a catalog gap

The self-healing pipeline (unknown-ids beacon → server ranks the gap → upstream publishes the name
→ asset refresh pulls it in) fills **names for codes we captured**. Classifying the real logs:

- **2641** enemies are typed **and named** (we have the code; the catalog has the name).
- **0** enemies have a code but no catalog name — so there is **nothing for self-healing to do**;
  the catalog has no gaps for the content being played.
- **302** enemies have **no `mob_code` at all** — these are the "unidentified" ones. **292 of 302
  (97%) are in sessions that dropped ≥20% of packets**; the other ~10 are open-world mobs already
  present when capture began.

An actor with no `mob_code` never had its spawn packet captured, so there is no code to look a name
up by — self-healing cannot invent one. The fix is the same as for ranked=0: **capture the spawn
packets by reducing packet loss.** (Open-world mobs engaged without witnessing their spawn are an
inherent limit; a future option is decoding a non-spawn packet that carries actor→mobCode, gated on
protocol evidence.) Hand-filling names would also fight the asset-refresh auto-merge.

## Catalog references audit (0.2.292) — what was filled, what stays data-gated

Cross-checked the bundled tables against each other (`dungeon_final_bosses.json`, `i18n/dungeons`,
`i18n/npcs`, `i18n/npc-portraits`, `data/global/titles.json`):

- **Final-boss codes without an NPC record or name: 0.** Codes the catalog flags non-boss: 0.
- **Named dungeon tiers without a curated final boss: 19 → 2.** The upstream catalog attributes no
  NPC to these tiers, so nothing could be curated. Every curated entry follows one pattern (the
  same boss name, boss flag and three-digit code suffix across a dungeon's tiers; 0 exceptions over
  100 entries), so 17 tiers now take their sibling tiers' final boss under every such code
  (`derived_final_bosses`, provenance per entry; curated wins). Citadel of the Fallen Daeva
  600151–600153 have no curated sibling and stay unmapped until a capture shows the boss.
- **Instances with a curated final boss but no dungeon name: 61 → 60.** Their NPC records exist
  upstream (3–4 bosses each, e.g. 610020–610023 "Kromede's Desolation", 910011–910016 "Divided
  Aponos"), the dungeon-name table does not list them. Upstream main (`2b9f9d65`) named one
  (610044 "Dying Dramata's Nest"); the rest are data-gated on upstream. Names are never inferred
  from boss names. Since 0.2.294 such a run is labelled by its curated final boss, `<Final boss>
  (instance N)`, with the zone source saying it is a derived label (the catalog names the boss,
  not the instance); the exact dungeon name replaces it the moment upstream adds one. `python -m
  aion2calc catalog-gaps` exports this list, the unmapped tiers and any unbacked boss codes with
  the catalog source revision for reporting upstream.
- **Boss NPCs without portrait art: 91 of 1,412** (1,321 have art) — the community portrait
  fallback pipeline covers these behind the curated table; no bundled change.
- **Titles: 509 records, stats absent in the bundle by design** — `db/sync.py` fetches each
  title's details into the user copy on launch.
- **Enemy NPC types:** unchanged — see the section above (the skill-provenance reclassification is
  detrimental and is not shipped; untyped enemies are capture loss, not a catalog gap).

## Identity after a Kibelisk teleport — the 19 October recording shows every load re-identified (0.2.323); a name-based re-bind ships since 0.2.300

Reported: after a **Kibelisk** teleport (Altgard's and Verteron's fast-travel points, a teleport within the same map) the overlay did not re-acquire the local player. Every diagnostic capture supplied so far was checked for one (eleven captures, 10–15 October, replayed through the real engine with a timeline of zone-state and identity packets):

- A **zone load** always sends the self zone-transition record (`23 36`, entity 0, with the destination coordinates) and, within about a second, the local-player record (`33 36`: actor id, name, server, class, level). The engine resets identities on the first and re-identifies from the second. Three captures show this six, three and two times; identity never stayed missing.
- **In-instance actor-id changes without any zone packet** (Krao Cave, four times in ten minutes — revives or in-instance teleports) each came with a fresh `33 36` record, and identity followed every time.
- Two captures carried no `33 36` record at all because they started after login with no zone load (identity is acquired only from a zone load or the typed character name — the documented limit).
- **No capture contains a Kibelisk teleport in the open world** (the only open-world time, map 1110, ends shortly after the load). The hypothesis therefore stays unverified: a same-map teleport most likely sends the `23 36` transition (which resets the identities) but **no** new `33 36` record, so nothing re-identifies the player until the next zone load.

The raw records also showed that `23 36` frames whose varint is not 0 are JSON text from another program's traffic on the same interface (`"#6203", "damage": …`), not game records — harmless for the zone logic, which keys on entity 0, and skipped by the value probe.

**What ships (0.2.300):** the engine keeps the game-verified local name across a zone reset and, when no self record follows, re-binds the local player to the one actor that carries that name again (names are unique per server; exactly one match, summons excluded, never a guess), the same rule the typed character name already uses; a self record from the game still replaces it. A capture **spanning a Kibelisk teleport with raw TCP recording on** is what confirms the packet sequence; with one, the probe (`python -m aion2calc probe`) and the zone timeline can pin the exact record, and the reset can be refined if the game does send something at a teleport.

**The 19 October recording, with raw TCP, settles it.** Two hours on seven game connections (each change of server opens a new one), it loads a zone 33 times, 14 of them on the map it was already on, as Kibelisk teleports do. Every load sent the `23 36` transition and, within 86 ms, the local-player record; the meter re-identified the player after every one, and the unnamed damage left over was other players' and monsters'. Where the overlay still lost the recording player, the cause was a meter started inside a zone, which no teleport fixes until the next load: see [the 19 October recordings](#the-19-october-recordings-02323).

**An 18 October recording (0.2.316) held identity across 41 identity epochs, without raw TCP.** It ran two and a half hours, then six minutes more: transcendence and dungeon runs, the open world and the Abyss's field bosses, in nine archive parts. It spans 41 identity epochs, each opened by a zone reset, and consecutive epochs on one map (three in a row on map 1110, two on map 20) are what same-map teleports such as Kibelisk's make. The recording player was identified in every segment of every epoch, and no unnamed player actor dealt its damage. Record TCP payloads was ticked, yet both captures recorded nothing: they started from the launch-time start or the overlay's Start, and those (and the Start/Stop hotkey) ignored the box until 0.2.318. So which record re-identified the player after each teleport, a fresh `33 36` or the name re-bind, stays unconfirmed.

## Krao Cave entries, 4–6 November: a zone load lost at the change of connection (0.2.385)

Reported: players left unidentified, mainly in the Krao Cave expedition. Three uploads from one recorder (game 2.0.10.0, client 0.2.380 and 0.2.384) show it in the first part of each run, until the first wipe:

- The recorder is exported as "Player #N" with its class and server, while its name sits on a second actor id in the same identity epoch that never acts. No zone reset came at the entry: the map stayed the open world's in one run, and the instance id stayed unknown in the other two.
- The other members are unnamed for most of it and their hits were dropped as out of scope (3,343 to 11,868 effects per archive part, against 580 in the session's first part). The fights are unranked ("identity unverified").
- One trash fight in another recorder's upload (client 0.2.371) shows the same. The earlier unnamed recorders in Krao Cave (before 4 November) are the documented limit of a meter started inside a zone: no server, and the rest of the party named.

**The cause.** Entering an instance moves the game to a new connection, usually on another server: in the 10 and 19 October recordings each of the ten changes of connection went to another host, the old connection's last packet 0.04–0.14 s before the new one's first. The new connection opens with the zone load: the map record 2 s in, then the zone transition and the self record 6.8 s in (19 October). The flow detector ignored every other connection until it saw the old one close or the old one had been idle 5 s. Since 0.2.288 the kernel filter passed only the old server's host and port plus handshakes, so the 5 s rule ran only when another program's handshake got through. In the 19 October recording the filter reopened at each change, so the old connection's close was seen.

Replaying that recording through the live capture path (the real detector, reassembler, engine and session) with the close unseen and another program's handshake every 10 s reproduces the uploads:

- the open-world epoch runs on into the instance with the map unchanged;
- the MP record moves the recorder to its new actor 56 s later, without a name;
- the recorder is exported unnamed with its class and server;
- the next revive names everyone again.

**What ships (0.2.385).**

1. The kernel filter narrows to the game's server port on any host. The detector keeps a connection to that port from its first packet, and hands over when the old connection closes, or goes quiet for a second while the new one sends three marker packets, or idles five seconds. The same replays now read every zone load whatever the close and handshake timing: 19 October with handshakes every 1, 10 and 60 s, and 10 October across all its changes of connection.
2. An MP record that moves the local player to a new actor inside a zone carries the name and class from the previous actor when a record identified it, never from a cast guess.
3. In a group instance, an unnamed actor that struck only with player class skills counts as a party member when the party list holds more members of its class than there are named actors of theirs fighting since it first struck. Across the four recordings with group instances it counted only real members: at the 10 October start inside Krao Cave, the four members whose ids are named in the next epoch; and in that next epoch the party's second Ranger, whose name never came.

Fixes 2 and 3 also hold when a zone load is missed anyway. Replaying the 19 October entry with the 0.2.384 capture path (handshakes every 10 s, so the zone load still goes by), the recorder keeps its name and server, the four other members' damage is credited, and the party's second Cleric, a healer whose name never came, is listed as "Player #N" with its class.

**Unverified.** Why the old connection's close was not seen at those entries: 2.0.10.0 may close it later, or that machine may see few handshakes. No 2.0.10.0 recording with raw TCP exists yet; one spanning a Krao Cave entry would show the change of connection. Logs now count the detector's handovers (`capture_quality.flow_handovers`).

## Observed field-boss feed and the open-world map ids (0.2.298)

The live kill feed placed every Altgard field-boss kill on map **1110** (one on **1100**, the base map), which fixes Altgard's open-world ids; Verteron is taken as the paired numbering of the bundled open-world map table (1000 / 1010 / 1011) until an Elyos kill confirms it. Three bosses the community reference lists in both zones under one name (Silent Dartan, Soul Ruler Kashapa, High Commander Lagta) are told apart by that map; the kill's map is the primary faction signal for every boss, so names the catalog and the reference spell differently still land in the right zone. The probe also found a periodic record (`1c 92`, u32 at offset 12) that carries the current map id alongside the server id at offset 6 — unverified beyond one capture, noted here as a lead.

## Server-record census of the diagnostic captures (protocol-variant leads)

A census of the server-to-client records in two captures (the 15 October instance run, 439,482 records over 744 opcodes; the 11 October arena-and-open-world session, 8,751 records over 198 opcodes), as a map for the value probe. The decoder reads damage (`04 38`), damage and healing over time (`05 38`), the identity records (`33 36`, `44 36`, `45 36`), the zone state (`21 36`, `23 36`), spawns and deaths (`40 36`, `41 36`, `42 36`), the roster and the HP feed (`00 8d`, `1b 92`). The first version of this table listed `04 38` as undecoded; it is the damage record. The decode in the next section identified most of the other frequent records.

| Opcode | Records (instance / open world) | Meaning (see the next section) |
| --- | --- | --- |
| `02 38` | 121,637 / 388 | skill cast |
| `06 38` | 106,855 / 353 | cast end |
| `04 38` | 66,365 / 557 | damage (decoded since the first meter) |
| `2b 38` | 40,969 / 559 | effect instance added (buffs, debuffs, crowd control) |
| `00 36` | 19,762 / 3,583 | server clock |
| `1d 37` | 16,198 / 264 | undecoded |
| `00 8d` | 14,130 / 587 | HP feed (decoded) plus resource-like and countdown subtypes (probe targets) |
| `1c 92` | 1,776 / 55 | carries the **server id** (offset 6) and the **current map id** (offset 12): a periodic status record, per the probe (one capture; unverified) |
| `45 36` | 0 / 28 | the large roster/identity record seen in the open world |
| `84 56`, `34 36`, `2d 92`, `03 36`, `4e 36`, `3a 36` | open world only | records the instance run never sent: open-world candidates for the probe |

## Combat records decoded from the diagnostic captures (17 October)

The eight distinct diagnostic captures with raw TCP recording (10–15 October; an instance run, Vakron, Krao Cave, arena and open-world sessions) were replayed through the real decoder. The decoded damage, heal, spawn and identity events served as anchors for the undecoded records: which actor, which target, which skill, and when. The client-to-server direction is encrypted (more than 23,000 distinct leading byte pairs in one capture), so everything below is the server's broadcast. The evidence is internal consistency — timing, pairing, fixed values — repeated across captures and game builds, not an in-game label; the names come from the bundled skill table, so they still want a look in the game before the app presents them as verified.

| Record | Layout after the opcode | Meaning | Evidence |
| --- | --- | --- | --- |
| `02 38` | actor · `00` · skill (u32) · sequence (u8) · kind (u8: 2 = at a target, 0 = self or proc) · target · facing (f32) · target x/y/z (f32, kind 2) · … · cooldown (varint ms, the last field) | **skill cast** | In seven of eight captures, 92–100% of decoded hits follow a cast of the same skill family by the same actor within 4 s (median 98 ms), against 0–50% with the casts shifted by 30 s. The player casts never followed by damage are buffs, heals and utility (Sprint Mantra, Light of Protection, Protection Circle, Undefeated Mantra, Dodge). Per exact skill id, 80% of re-casts come no earlier than 97% of the last field and the median re-cast lands at 1.03× it (Leaping Slam 13.6 s, Rage Burst 27.2 s, Ruinous Blow 40.9 s, Zikel's Blessing 109 s): a cooldown. |
| `06 38` | actor · skill (u32) · sequence · flag | **cast end** — sent for the local player and NPCs, not for other players | Same actor, skill and sequence as the cast. Start to end is stable per skill (Smashing Blow 319 ms, Overhead Slam 310 ms, Upward Strike 142 ms, Keen Strike 79 ms; procs 0). |
| `18 38` / `19 38` | skill (u32) · `01` · chain skill (u32) / `01` · chain skill | **chain window opened / closed** (local player) | The pairs are the class chains: Keen Strike → Rupture Strike, Rending Blow → Smashing Blow, Overhead Slam → Upward Strike. |
| `0e 92` / `1a 92` | target · `01` · effect (u32) / target · effect | **party buff added / removed**; effect = skill variant × 10 + stack | 15 October: 2,058 adds, 2,049 removes, 2,029 paired. Across captures 92–100% of adds follow a cast of the same skill within 1.5 s, by the class that owns it (the Chanter's Mantras and Protection Circle, the Cleric's Light of Regeneration). Durations are fixed per buff: Rage Burst 10.0 s, Ruinous Blow 20.0 s, Lunge Stance 18.5 s, Recuperation 12.0 s. |
| `2b 38` / `2c 38` | target · `13` · instance (varint) · effect (u32) · duration (u64 ms; all ones = permanent) · time (u64) · source · … · skill (u32) · … · x/y/z (f32) / target · count · (`00` · instance · reason) × count | **effect instance added / removed**, for any entity in range — enemies included | The duration field equals the time to an "expired" (reason 1) removal on three captures. On enemies: Forced Fall 3000 → 3.02 s, Overhead Slam 3000 → 3.06 s, Ice Chain 5000 → 5.00 s, Debilitating Mark 10000 → 10.01 s, Drill Dart 6000 → 6.00 s. On players: Experienced Counterstrike 20000 → 20.05 s, Ambush Stance 10000 → 10.01 s. |
| `05 e0` | boss · `03` · `01` · maximum (u32) · current (u32) · state | **boss break (stagger) gauge** | 99–100% of the gauge's drops share a read with a hit on that boss, and each skill takes a fixed amount (Rending Blow 2, Overhead Slam 5, Condemnation 7, Debilitating Mark 10, Rage Burst 20, Ruinous Blow 25; some hits 1.5×). Maxima differ by boss: 1200 (Vakron, Gelcos, Nazmun), 750 (the Krao Cave bosses), 317 (Transcendent Bakarma), 240, 150. Near zero the gauge stays down 5.1–6.7 s and refills; party damage in the ten seconds after a break was 1.2–2.1× the ten seconds before. |
| `09 38` | actor · `00` · skill (u32) · sequence · kind (2) · target · facing · position — the `02 38` layout | **an NPC's skill cast** (NPCs send `02 38` too) | 345 in the 15 October capture, every one aimed at a target. A boss's casts carry its named abilities (Nazmun: Ultra Laser, Trap Install, Reaction Speed Test; Transcendent Bakarma: Swipe, Subspace Dominion). Recorded per fight for catalog bosses since 0.2.307. |
| `2e 37`, `3c 37` | entity · skill · positions and direction | dodge rolls and boss charges; skill-driven leaps and dashes (Leaping Slam, Rushing Smash, Infiltrate) | Samples only. |
| `1a 37`, `1b 37`, `1c 37`, `2f 37` | entity · x/y/z (f32), with a heading on `2f 37` | position and movement updates for players and NPCs | Samples only; units and map transforms unverified. Decoded and measured since: [movement for encounter replay](#movement-for-encounter-replay-27-october); in each log's `movement` since 0.2.350. |
| `00 36` | u64 | server clock in epoch milliseconds, about every 50 ms | The values track the capture clock. |
| `00 8d` | entity · subtype · value (u32) | `02 01 00` is the decoded HP feed (party members included). `01 01 01` is the recording player's **MP**, the only player's the game sends. `01 01 03` and `01 01 06` count down by 500 and 750 per update | MP drops by each MP-costing skill's listed cost: Combustion 120 → a median drop of 119 (18 casts), Curse 80 → 79, Summon: Fire Spirit 150 → 149, Ruinous Blow 250 → 246. It rises by +50 regeneration ticks and with MP-restoring skills. Recorded per fight since 0.2.307. The other two subtypes are probe targets. The HP is the low half of a u64 whose high half is zero; a reading above 100,000,000 counts only up to the maximum HP of the entity's spawn record, as records of other data take this shape too (0.2.514, [bosses above 100 million HP](methodology.md#bosses-above-100-million-hp-and-corroded-decontamination-facilitys-final-boss-02514)). |
| `33 36` | the recording player's own record, sent on entering a zone: … `01` · HP · maximum HP (varints, equal on entry) · maximum MP (u32), about 200 bytes in | the recording player's **maximum HP and MP** (the HP feed carries neither for them) | Found in five captures; in the three with HP and MP readings to compare, they matched the player's highest readings (23,467 / 3,077; 22,022 / 3,035; 6,610 / 1,816). Read since 0.2.307. |
| `4a 36`, `4b 36` | local player · (stat id, value) × n / player · count · (stat id, signed delta) × n | stat lists and signed stat changes | Unverified. |

**Limits.** The 11 October crowd capture (194 players, a busy capture) matched only 35% of hits to a cast: the casts of distant players were missing (a median 9.4 s since that actor's previous cast), so cast coverage holds for the party and nearby players, not for a crowd. Party buffs (`0e 92`) cover party members only; `2b 38` covers everything in range, including effects re-sent as entities come into view.

**What it enables** (the roadmap tracks these): a cast timeline and rotation per player; real cast/lock times and cooldowns for the optimizer's kits and a skill-cooldown overlay; chain usage; buff and debuff uptime with sources; crowd control landed and how long it held; each player's break-gauge contribution and the break windows; dodges and leaps; NPC casts for a boss-ability timeline. **Still undecoded:** shield absorption, interrupts, misses, mitigation, the unit and map transform of positions, and PvP rounds. MP and overheal (of instant heals) were added in 0.2.307 (below).

**Built into 0.2.306, and what building it showed.**

- **Effect instances are re-sent and reused.** Of 41,246 timed effect applications in the 15 October capture, only 1,252 have a removal within their duration (plus 1.5 s), 29,376 have no removal at all (the client expires them itself), and 10,617 see another application on the same target and instance before any removal. Those are refreshes — a Chanter Mantra is re-sent every second on its instance; an Ice Chain slow on Nazmun was re-applied 13 times in 29 s and expired 5 s after the last — or the instance number reused for a different effect. Only one removal came later than its duration with nothing in between. The meter therefore keeps one row per held effect, extended by each refresh from the same source, and ends a row at the next application on its instance; a removal belongs to the latest application before it.
- **Skill families.** A family zeroes a skill id's last four digits, but the class system actions share the `xx00` family: Dodge (`11000100`) and the Gladiator weapon equip (`11000000`) are different actions. They stay whole.
- **The listed Stagger Gauge Damage matches the gauge.** For 53 of 55 skills seen alone in a read, the drop equals the "N Stagger Gauge Damage" in the bundled skill description; the review splits a drop shared by several hits by those values.
- **Cast lock and next press agree.** For the recording player, the time from a cast to its cast end matches the median time to the next press while chaining (Rending Blow 0.34 s against the kit's 0.55 s, Overhead Slam 0.35 s against 0.45 s), so the game sends the cast end as the next action starts. Players cancel animations: the fastest tenth of next presses are shorter still. `calibrate --timings` reports both.

**Measured into the kits' action times (0.2.307).** The full press sequences of the 26 players with 50 or more presses (Templar: one player; five Templars in the log server's uploads gave its kit in 0.2.315, see [the methodology](methodology.md#the-templar-from-the-log-servers-uploads-02315)) gave the kits' `TIMING`. How each value was derived, and what it did to the calibration, is in [the methodology](methodology.md#measured-action-times-02307). What the sequences showed:

- **Basic attacks are woven.** Every class but the Cleric presses one step of its three-step basic-attack chain between two skills and cancels it 0.10–0.16 s later: a skill, not another step, followed 893 of the Gladiators' 1,005 steps and 403 of the Assassins' 504. Pressed back to back, the steps take 0.3–1.2 s each. The weave is 7–13% of a player's active time; dodges take another 8–14%.
- **Chain steps are separate presses.** Upward Strike, Bursting Blow, Piercing Strike, Tempest Arrow and Discharge each have their own press and time. Smashing Blow follows Rending Blow nearly one for one (627 and 579 presses), as the chain window records say.
- **Charged skills record the release.** Deadshot and Bolt are recorded when released, about 0.15 s and 0.57 s before the next press; the charge shows as extra time before the press (Deadshot 0.55 s, Bolt 0.90 s).
- **"Remove cooldown" Overhead Slam is not spammable.** With the spec, Overhead Slams never came less than about 1 s apart (10th percentile 0.97 s, median 1.18 s, 223 intervals). The 0.2.254 estimate was ~0.65 s.
- **Some presses land as two records (0.2.319).** Overhead Slam, Rending Blow, Smashing Blow, Leaping Slam, Incandescent Blow and Onslaught land each press as two equal records within 0.25 s. Both are damage, not one hit decoded twice: on 169 bosses with HP readings the recorded damage matches the HP lost (median 1.000) however large the second records' share (5–25 %). Together they deal the tooltip once, so a hit-based ratio against these skills counts half a press ([methodology](methodology.md#the-gladiator-and-the-chanter-from-the-log-servers-uploads-02319)).

**Effect ids carry the caster's skill level, and the buff contribution's first check (0.2.307).** The estimated buff contribution in the log review ([method](methodology.md#estimated-buff-contribution-02307)) needs each buff's size, which depends on its caster's skill level. The packets carry no level field, but the effect id (skill variant × 10 + a stack digit) varies with it:

- Undefeated Mantra's ids end `11`, `21`, `31` or `41` across 9 Chanters, and Light of Protection's end `11`, `21` or `31` across 8 Clerics. Where the caster's combat power is known (three of them), the higher digit goes with the higher combat power. One Chanter's Undefeated Mantra shows `41` while their Sprint Mantra shows `21`, so it is per skill, not per class or build.
- Power of the Storm, whose duration grows with its level, ran 12.0 s (level 5) with digit `1`: the digit counts the level thresholds reached (5, 10, 15, 20).
- Passive effects carry the level itself: Robe of Cold showed `07` with the 3.5 s duration of level 7–8, Experienced Counterstrike `07`, Fury `01`. **Not so (0.2.319):** in the log server's uploads Fury's id was `01` for casters whose official profiles list levels 6–17, Experienced Counterstrike's `07` for levels 9–16 and Earth's Promise's `01` for levels 12–16, so a passive's id names the skill, not its level. The stigma auras' bands held the profile's level in 36 of 37 cases.

The check compares the same player's same-skill plain hits (outside break windows, and since 0.2.319 on the same target) with only one credited buff group up against none up:

- The party PvE Damage Boost on block (Experienced Counterstrike at level 7) measured +6.7% against +8.5% estimated, over 1,467 hits (Vakron).
- The auras are open. A Transcendent Bakarma fight agreed (+22% against +17%) on only 33 hits. Four Deus Research Base fights measured +5.5% against +24%, but their 66 unbuffed hits fall in a few short windows of each fight.

`calibrate --buffs` pools more fights. The estimate stays out of rankings until they agree.

**Built into 0.2.307: MP, effective healing and boss casts, and what stays gated.**

- **MP.** The recording player's MP readings (above) are kept per fight. The review shows where MP started and ended, its lowest, MP spent and restored, and the time below a fifth of the maximum. Other players' MP is never sent.
- **Effective healing and overheal** ([method](methodology.md#effective-healing-and-overheal-02307)).
  - An instant heal restores at most the HP its target is missing, read from the party HP feed.
  - Heals over time cannot be measured that way: one record carries the whole amount, and the HP feed rises tick by tick. Light of Regeneration's records of ~6,000 raised HP by ~418 at the next reading, and it was 68% of the recorded healing in the 15 October capture.
  - Impeding Authority's shield arrives as a heal of the shield's size.
  - So heals over time and shields are listed apart. For instant heals, 256 reads matched the HP feed in full and 22 matched topped up to the maximum; 168 had damage or other heals' ticks in between.
- **Boss casts.** Catalog bosses' `02 38` and `09 38` casts are kept per fight, with their targets. The review groups them by skill and lists each cast in order. Most boss skills have no name in the bundled tables.
- **Still gated:**
  - *Interrupts.* Cast ends carry a flag: 0 on instant casts and procs, and on the NPC casts that end at once; 12 on the recording player's ordinary cast ends; and rarely 2, 3, 15 or 33. Flag 3 also ends summoned spirits' basic attacks with nothing landing on the spirit, so it does not mean "interrupted by crowd control".
  - *Misses.* None of the 13,048 decoded hits on enemies or 501 on players carried zero damage, so a miss or evasion travels in a record the decoder does not read yet.
  - *Shield absorption and mitigation.* Neither is in the decoded records.
  - *Movement.* Position updates arrive for party players (thousands per capture), but their units and map transforms are unverified. Dodges and skill leaps already appear in the rotation as casts.

## Genus Insight advice checked against the model and the recorded boss fights (17 October)

A Genus Insight guide for the global client (a video transcript) was compared with the planner's per-slot roll targets — each line at the midpoint of its best grade, on each class's optimized build, in the boss scenario with an even genus mix — and with the three recorded boss sessions in the diagnostic captures (15 player-fights, one to four players per class).

**Where the model agrees with the guide.**

- *Roll slot 4 first.* The best slot-4 line is worth 2.5–3.4% (PvE Damage Boost at 3%); no other slot's best line is worth more than 1.6%.
- *PvE Damage Boost equals Damage Boost.* They share the additive boost bucket, so a point of either is worth the same; PvE Damage Boost ranks first only because it rolls higher (2–4% against 1.5–3%).
- *Slots 1 and 5: PvE Attack and Boss Attack over Attack Bonus.* PvE Attack, Boss Attack and Penetration (+15, +15, +150, all flat damage in the model) beat Attack Bonus (+12, which scales with Attack % and the skill coefficient) for six classes. The Templar and Chanter are the exceptions: their higher Attack % and coefficients put Attack Bonus slightly ahead.
- *Critical Damage Boost only for crit-heavy classes.* It is worth most to the Gladiator (1.0% against 0.2–0.5% for the others), still well below PvE Damage Boost.
- *Natura: Multi-hit and Perfect Chance are bait.* Multi-hit is worth 0.16–0.28%, Perfect Chance less.
- *Special: Double Chance.* Double Chance, Damage Boost and Front Attack Damage Boost are within 0.3% of each other.

**Where it differs, and why.**

- *Fera's Weapon Damage Boost.* The model treats it as an independent multiplier too, but at the community calculator's 66% efficiency, so it is worth 1.2–1.4%: third behind PvE Damage Boost and Damage Boost.
- *Varian: front/back over PvE Damage Boost.* Per point, Front or Back Attack Damage Boost (its own multiplier) is worth 5–7% more than PvE Damage Boost. The boss's 30% tolerance keeps the additive bucket near 1, so additive boosts dilute little. Since PvE Damage Boost rolls higher, it still wins at matching grades; front/back overtakes it only from about 2.8%.
- *Accuracy over crit.* The model treats Accuracy as a threshold it assumes is met, so it scores no accuracy line.

**What the recorded boss fights show.** The hit record carries a position byte (1 = from behind, 2 = from the front, otherwise the side), the parry bit and the crit type. The model's crit rate is the hit-weighted crit chance inside the boss simulation, kit buffs and guaranteed crits included.

| Class | Players | Boss hits | Crit, recorded | Crit, model | Parried | From behind | From the front |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Assassin | 1 | 2,115 | 62.6% | 26.3% | 0% | 77.4% | 15.0% |
| Chanter | 2 | 1,477 | 30.9% | 14.4% | 0% | 58.8% | 18.9% |
| Cleric | 1 | 835 | 29.7% | 9.5% | 0% | 64.6% | 23.0% |
| Gladiator | 4 | 4,241 | 49.8% | 33.8% | 0.07% | 32.4% | 47.6% |
| Ranger | 1 | 1,499 | 39.4% | 28.8% | 0.60% | 36.6% | 43.3% |
| Sorcerer | 2 | 1,988 | 23.5% | 23.1% | 2.36% | 40.5% | 39.4% |
| Spiritmaster | 2 | 1,457 | 21.1% | 20.7% | 3.77% | 53.9% | 24.8% |
| Templar | 1 | 172 | 8.7% | 18.2% | 1.16% | 8.7% | 53.5% |

- **Position.** The boss scenario counted every hit as frontal (until 0.2.308), so the model credited Front Attack lines on every hit and Back Attack lines on none. The flat Back Attack stat (`back_atk`, also the official profile's `BackFixingDamage`) does not reach the damage formula at all. In the recordings, 15–54% of a class's boss hits came from the front and 9–77% from behind.
  - Weighted by those shares, Front and Back Attack Damage Boost fall to 0.2–1.6%. That is below Damage Boost and Double Chance for every class, the Assassin included.
  - A Back Attack line in slot 1 or 5 would be worth about a third of a percent to the Assassin, against 0.64% for PvE Attack. The model also adds PvE Attack to damage-over-time ticks.
- **Parries.** A parried hit loses half its damage.
  - Bosses parried 0–0.6% of the Assassin's, Chanter's, Cleric's, Gladiator's and Ranger's hits, 2.4% of the Sorcerers' and 3.8% of the Spiritmasters' (5.2% for one).
  - Accuracy that removed every parry would be worth up to about 1.2–1.9% to those casters and next to nothing to the others.
  - Misses are not decoded, so how much evasion costs is unknown.
- **Crit.**
  - Recorded boss crit rates reach 51–63% (three Gladiators, the Assassin), so a hard 50% cap on every hit is not supported. A cap on the stat's own share cannot be ruled out.
  - The model's crit rate matches the Sorcerers and Spiritmasters within a point. It is 11–36 points low for the Gladiators, Ranger, Chanters, Cleric and Assassin, and above the one Templar, who was tanking.
  - The recorded players' crit stats are unknown, so this is a lead, not a fit. Where the curve runs low, Critical Hit and Critical Damage Boost lines are undervalued.

**Follow-ups:** the positional mix, Back Attack and the Front/Back Attack Critical Hit lines are in the model since 0.2.308; the crit curve, Max Attack, Power Shard Damage Bonus and the accuracy lines were checked against the archived logs ([checked 17 October](#hit-positions-crit-and-the-remaining-genus-lines-17-october)). Since 0.2.386 Max Attack raises the top of the weapon roll and the accuracy lines are scored against each class's recorded parries ([methodology](methodology.md#parries-against-accuracy-02386)); the crit curve stays, checked against a 10,000-hit test ([7 November](#combat-formulas-from-the-web-7-november)).

## Hit positions, crit and the remaining Genus lines (17 October)

The follow-ups above were checked against the private diagnostics archive: the diagnostic captures and the sharing-server logs downloaded during past investigations. The hit record's position byte (1 = from behind, 2 = from the front) and its crit and parry bits reach the logs as each hit's `back`, `front` and `crit` flags. Players' official profiles are stored with their uploads.

**Where hits land on bosses.** The mean, over characters with 500 or more direct boss hits, of each character's own shares. One row per character: the logs' row when a character is in both sources. Old exports without front flags were left out.

| Class | Characters | Boss hits | From the front | From behind | Side or none |
| --- | ---: | ---: | ---: | ---: | ---: |
| Assassin | 6 | 32,775 | 11.7% | 69.7% | 18.6% |
| Chanter | 7 | 10,150 | 22.3% | 55.4% | 22.4% |
| Cleric | 13 | 24,098 | 27.2% | 23.7% | 49.1% |
| Gladiator | 4 | 26,834 | 30.5% | 50.5% | 19.0% |
| Ranger | 8 | 19,090 | 34.1% | 34.8% | 31.1% |
| Sorcerer | 5 | 7,117 | 43.3% | 29.5% | 27.2% |
| Spiritmaster | 8 | 19,260 | 29.0% | 34.4% | 36.6% |
| Templar | 3 | 7,615 | 47.8% | 30.9% | 21.3% |

- Characters vary: the four Gladiators ranged from 10% to 61% from the front, the Templars from 37% to 68%.
- The last column also holds hits whose record carries no position (the short record layout). Except for the Gladiators', they crit far less (5–26% against 22–65% for the same class's front and back hits), so some of them are probably hits that cannot crit.

**Parries come only from the front and the side.** In the captures, none of 6,573 boss hits from behind was parried (nor 1,706 on other enemies). From the front 79 of 4,694 were (1.7%), from the side 37 of 2,517. The casters took most of them: 5.1% of the Sorcerers' and 8.6% of the Spiritmasters' front hits.

**Crit by position.** Within the same skill and player, hits from behind crit more often than hits from the front, by 4–13 points, for the Assassin, Chanter, Cleric, Ranger and Spiritmaster (30 of 38 players). They do not for the Gladiators (0 of 2) or Templars (2 of 4), and the Sorcerers' front hits crit 4 points more. A game-wide bonus for hits from behind would show for every class. Players' own Back Attack Critical Hit lines (Genus Insight, 20–40 each) fit the spread better. So no built-in bonus is modeled, but the lines themselves are.

**The crit curve.**

- *The data.* 55 players in the logs had a ready official profile and 100 or more direct boss hits. 35 of them are level 45, have 200 or more front and back hits, and get no crit buff from their kit in the simulation: Assassin 6, Chanter 7, Cleric 11, Spiritmaster 8, Templar 3. For each of them the profile was imported and its Critical Hit compared with their recorded crit rate on front and back hits.
- *The finding.* Every one of the 35 crits more than the curve predicts. To reconcile the curve, they would need 196 more Critical Hit than their profiles show (hit-weighted median; range 23–374). Their Genus Insight lines and Pantheon allocations are not in the official profile. Genus Insight alone offers Critical Hit (15–30) and Front/Back Attack Critical Hit (20–40) in three slots of each genus.
- *A flatter curve fits too.* The missing amount shrinks as the profile's Critical Hit rises (weighted r = −0.42). A refit with nothing missing has a slope of 0.0044 and its midpoint at 865. It gives 17% at 500 Critical Hit (4% now) and 56% at 900 (34% now), and fits these players slightly better (weighted squared error 103 against 133 ×10⁻⁴). But it puts 72% at 1048, where the dummy measurement behind the current curve found 56%.
- *Kept.* The data cannot separate crit the profile does not show from the curve's shape, so the curve stays. [Learning from your fights](planner.md#learning-from-your-fights) already shifts the curve per class from your own recorded crit, by up to ±250 Critical Hit, which absorbs what the profile misses. A fit needs players whose Genus Insight lines are entered as well as recorded.

**The lines that stay unscored.** The planner now says why for each of them.

- *Max Attack* (slots 1 and 5): no official profile stat carries it, and no record shows its effect. The item catalog uses "Max Attack" for a weapon's whole damage range ("206–229") and for its enchant steps. Two readings give different advice:
  - as the top of the weapon roll, a +15 line is worth 0.32–0.35%, below Attack Bonus +12 (0.46–0.52%) and PvE Attack +15 for every class;
  - as flat Attack it is worth 0.58–0.65%, the best slot-1 and slot-5 line for the Chanter, Gladiator and Templar.
- *Power Shard Damage Bonus* (slots 3, 6 and 9; also a gear stat): Power Shards are not simulated. The hit record has a power-shard bit, but none of the 18,247 decoded direct hits in the captures carried it, so nothing measures the bonus. *(Since 0.2.408: that bit, 0x40, is a block that took the whole hit, and no record the meter reads marks a Power Shard; [below](#the-decoders-names-for-bits-0x20-and-0x40-10-november-02408).)*
- *PvE Accuracy and Accuracy Bonus.* Parries cost half a hit and only touch front and side hits. Bosses parried under 1% of most classes' hits and 2.4–3.8% of the casters'. Misses are not decoded, and how Accuracy lowers either rate is not known. The lines stay unscored rather than credited with a guess.

**In the model since 0.2.308.**

- *Positions.* The boss scenario lands each class's direct hits in the shares above (rounded). Front and Back Attack add flat damage, Front and Back Attack Damage Boost is its own multiplier, and Front and Back Attack Critical Hit add Critical Hit, each only on hits from its side. A hit from behind is never parried. The training dummy keeps every hit in front. Damage over time has no position.
- *The effect.* Boss DPS falls 3.7% for the Gladiator and 2.1% for the Templar, whose kits carry a Front Attack Damage Boost passive that used to apply to every hit. The other classes' median builds have no positional stats and do not move.
- *Genus roll targets now.* Each line is valued at the midpoint of its best grade, with an even genus mix:
  - Slot 4: PvE Damage Boost (2.5–3.4%) beats Back Attack Damage Boost (0.5–1.5%) and Front Attack Damage Boost (0.3–1.1%) for every class.
  - Slots 1 and 5: Back Attack is worth 0.11–0.29% and Front Attack 0.05–0.31%, against 0.36–0.86% for PvE Attack.
  - Slots 3, 6 and 9: Back Attack Critical Hit comes close to Critical Hit only for the Assassin (1.44% against 1.53%).

## Cleric builds: online guides against the server logs (18 October)

Six Cleric guides (KR Inven, April and January 2026; GamesFuze, GAMES.GG and Mobalytics, October 2026;
PixelNitro, September 2026) were compared with the 13 Clerics in the archived sharing-server logs and the
recorded Cleric. Shipped in 0.2.310 ([methodology](methodology.md#the-clerics-condemnation-build-02310)).

- **Same build, where the logs show it.** The guides build around Condemnation with Earth Punishment, whose
  first specialization makes every Condemnation on its target crit, and Condemnation's cooldown reset on a
  critical hit. In the logs 92% of Condemnations within 2 s of an Earth Punishment tick crit (510 of 554)
  against 21% otherwise (159 of 769). Five of the 13 Clerics play this build (Condemnation 23–38% of their
  damage) and so does the recorded Cleric (Earth Punishment at stigma level 15 or more, Condemnation 0.59 a
  second inside its windows against 0.10 outside). The guides' specializations match the ones the logs carry:
  Chain of Torment's 2 and 4 for nine of the 13, and Divine Aura's speed and duration (13 ticks a cast) for
  most of them.
- **Different from the guides:** seven of the 13 carry no Earth Punishment (one tried it briefly) and lean on
  Judgment Thunder with Divine Punishment (26–45% of their damage), the build the KR guide calls weaker
  since Earth Punishment (Judgment Thunder was over 50% of the damage before it). They are why the logs
  show Judgment Thunder for every Cleric.
- **Different from the model before 0.2.310:** it never modelled Earth Punishment's crit or several Cleric
  specializations, so its suggested Cleric build took the first two specializations of each skill and
  Judgment Thunder carried 30% of its damage. It now suggests the guides' build.
- *Answered in 0.2.317:* how much of a fight a Cleric spends healing. In 61 boss fights of 14 Clerics on the
  log server a heal comes 4.6 times a minute at 0.45 s a press, inside Earth Punishment's windows as often as
  outside them, and the boss scenario now spreads that time over the other presses (3.4 %). The windows'
  smaller Condemnation count is the players' choice: they press Judgment Thunder there too, for less damage a
  press ([methodology](methodology.md#the-clerics-heals-and-basic-chain-02317)).

## Kit gaps from the recorded casts, pets and MP (18 October)

The four kit gaps the measured action times exposed (Spiritmaster presses, Smashing Blow, the Cleric's Thunder and Lightning, woven basic attacks) were measured from the diagnostic captures and closed in 0.2.309 ([methodology](methodology.md#kit-gaps-from-the-measured-action-times-02309)). What the records showed, and what stays open:

- **The Spirits cast on their own records.** Each pet's skill uses arrive as casts from the pet, so a summon's Spirit can be followed through its life: it uses its skill about 0.3 s after the summon press, and the Fire and Earth Spirits keep using it on the 3 s Spirit Skill Cooldown for several seconds while Water and Wind rarely do. Several Spirits are out at once. The meter credits the summon's own skill to the summon and leaves the Spirits' other skills on their own rows, as the KR logs do.
- **Dimensional Control is a reaction, not a rotation slot.** 97% of its presses come within 1 s of a Spirit skill. The recorded players press it after 75–83% of the summons but after a third of the Spirits' other skills, though they had the time (they pressed Combustion instead); the model presses it whenever a window is open.
- **MP readings settle the Gladiator's sustain.** In the recording player's MP feed, Rending Blow costs 94 and every basic-attack step returns 140–180; Smashing Blow returns nothing of its own (the +50 that sometimes follows it is Rending Blow's "Restores 50 MP on landing a Critical Hit").
- **Two Cleric builds, and Judgment Thunder stays.** The recorded Cleric and all ten KR logs press Earth's Retribution → Thunder and Lightning → Discharge and Condemnation (30–43% of the recorded damage, 53% of KR's), never Judgment Thunder. The archived sharing-server logs disagree: all 13 Clerics whose damage they hold press Judgment Thunder, and with its Divine Punishment companion it is 27% of their pooled damage (19–45% per player), close to the 30% the kit takes from a 0.2.256 community parse, so the kit keeps it. They split into two builds by Condemnation's crit rate: eight crit with Condemnation 0–38% of the time for 0.5–27% of their damage and lean on Judgment Thunder (26–45%), while five crit with it 65–88% of the time for 23–38% of their damage, like the recorded Cleric (62–87%), with Judgment Thunder at 19–26%. Their other skills crit 7–31% of the time, and the median loadout's modelled crit chance is 5%. *Answered in 0.2.310:* the crit comes from Earth Punishment ([below](#cleric-builds-online-guides-against-the-server-logs-18-october)).
- **The KR metric cannot credit basic-chain steps 2 and 3.** They have KR codes but no global catalog entry, so the KR side drops them from its ceiling while the simulated side loses that share; adding the woven steps costs the Assassin, Chanter and Ranger 0.01–0.02 of fidelity by construction. Steps after a Dodge (up to 40% of a class's woven steps) are left out with the Dodge.

## Classification review of recent uploads (16 October): one real defect, the rest data-gated

The 51 newest public logs on the live server (889 encounter contexts, 15–16 October, all Live Meter sessions) tabulated by instance, difficulty, encounter type and boss role:

- **Difficulty is set on 78 %** of contexts (expedition normal / exploration / hard, transcendence stage 1 / 3, ascension hard / extreme, nightmare level 1). The 22 % without one are open-world combat (`pve_open_world` field bosses and `pve_unverified` trash on instance 0, which have no difficulty) plus nine nightmare contexts whose tier the catalog does not carry — data-gated.
- **Encounter types:** expedition 427, transcendence 229, open world 99, unverified 90, ascension 23, nightmare 21. `pve_unverified` is open-world combat with no boss and no instance (labelled *Combat N*): by design, not a gap.
- **Instance runs typed from the boss while the instance id was 0** (33 transcendence, 22 expedition, 18 ascension, 12 nightmare contexts): captures that began mid-instance, classified by the catalog's boss identity, as intended.
- **The defect:** 14 contexts carried an instance id (600092 Ferocious Horn Den, 600068) *and* an open-world type with a field-boss role — Watchdog Kwapo, Necromancer Duanka, Ferocious Horn Nuakum, trash pulls. In the recorder's own log the first segments after entering an instance read `map 1110, instance 600092, pve_open_world` (source *Recorded map ID + bundled open-world map table*) and the later ones `map 600092, expedition`: the instance-entry record arrived before the map record, so the open-world map id was stale, and the classifier typed those pulls open world (with a conflict note and no zone). **Fixed in 0.2.300:** a recorded instance id that the catalog knows wins over an open-world map id, the zone source says the map had not updated at entry, and the evidence carries `stale_map`. Older uploads reclassify on re-import or a server re-index with the pinned analyzer. The default-scope kill feed never listed these bosses (they are not on the field-boss list), so the observed timers were not affected; the `scope=all` feed was.
- **Ranking eligibility** is 29 of 889 contexts (expedition 21, transcendence 8), one per completed boss kill with clean capture — consistent with the per-run expectation; nothing here points at the gate.
- **Protocol variants:** no new identity, spawn or roster layout appeared in the eleven captures; the identity records were the known `33 36` / `44 36` / `45 36`, the zone state `21 36` / `23 36`. The census above lists the undecoded records by frequency for the probe.


## PvP in the recent uploads: what kind, the dungeon fragments and the missing party (19 October)

The log server listed 39 logs as PvP on 19 October (34 of them from one uploader, recorded with clients
0.2.255–0.2.317). Read segment by segment, with the counts only:

- **13 of the 39 hold PvP only inside dungeons and raids** (Krao Cave, Ferocious Horn Den, a transcendence
  and a nightmare instance): hundreds of fragments of a second to a few seconds, the segmentation storm older
  clients produced when one hit was misread. Only the party is inside a group instance, so since 0.2.320 a
  PvP flag there is typed by the instance (with a stale open-world map id too), and those logs leave the PvP
  lists when the server re-indexes.
- **The other 26 are open-world PvP**, 134 segments in the Abyss (map 20) and 22 in Altgard (map 1110),
  plus 29 on two maps nothing identifies: map 62 (17 segments of one recording, up to 7 allies and 10 enemy
  players, with spider mobs about) and map 320024. Since 0.2.320 open-world PvP is named by its zone.
- **No arena or battlefield fight was uploaded.** Arenas are recognised on maps 60 and 61 (user-confirmed
  captures); no battlefield map is identified. The type vocabulary already carries `pvp_battleground`, shown
  as *Battlefield*.
- **The missing party.** Outside a dungeon the meter keeps the effects of the players in the game's party
  list (`02 97`). No segment recorded on map 20 has ever held a party list longer than the recording
  player, in PvP or PvE, across the 105 uploads checked; in Altgard the list does decode
  (one recording holds a complete six- and seven-player list after a dungeon run). A list decoded before a
  zone load is carried across it, so a party formed before entering the Abyss would have shown. The archived
  diagnostic captures hold party lists from dungeon parties only (party names of 14 and 20 bytes, a dungeon
  id, five members), and the 18 October diagnostic ZIPs, the Abyss sessions, recorded no raw TCP and end
  with `roster_entries = 0`. Which of the decoder's checks an Abyss party list fails (an empty party name,
  more than 12 members, another opcode), or whether those sessions were solo, needs a capture with **Record
  TCP payloads** on while in a party in the Abyss, and one of an arena and a battlefield match (the arena's came on 31
  October: [the arena's own records](#the-arenas-own-records-31-october-rounds-kill-credit-and-the-match-result-02361)).
- **Shown meanwhile:** the Party column marks a count made without the party list with *?* (it counts the
  players recorded); the overlay cannot tell a solo player from an undecoded party, so it says nothing.

## The 19 October recordings (0.2.323)

Three diagnostic recordings with raw TCP: eight seconds of HTTPS (a download, no game traffic); two hours over three characters on seven game connections (Krao Cave 600001, the 600092 dungeon twice, the nightmare 200003, a field boss, the open world 1110); and a minute of a level-27 Templar in the open world. They are archived in the diagnostics repository with name-free summaries.

**The overlay without its recorder: a meter started inside a zone.** Reported the next day: the live overlay showed everyone in the party but the recording player. Replays of the recordings had never shown it, because they fed every stream straight to the engine, while the live meter first finds the game's connection (`CombatFlowDetector`: 12 marker records within 3 s, at least 2.5 s after the first) and drops a new connection's packets until then. Replaying through that detector, as the live callback receives the rows, the two-hour recording's seven connection changes all kept the player: each new connection's zone load and self record came 3–4 s after the detector had found it. Starting the replay inside a zone instead, as an app opened or restarted for an update does, left the player unidentified until the next zone load: 33, 85, 224, 296 and 430 s after five of six starts (the sixth saw no fight in its ten minutes), with 22–84 % of the player's hits uncredited in the four that fought first, while the roster and spawn records named the party. An 11 October capture that started inside a zone shows the same: its recorder dealt the most damage, unnamed, for 107 s. The self record (`33 36`) comes only with a zone load. The MP record (`00 8d`, entity, `01 01 01`, u32) is sent for the local player only: all 908 in the two-hour recording and all 946 in the 15 October run were the self record's actor, and in the two captures that started inside a zone every MP record named the one actor with the most cast-end records (`06 38`, sent for the local player and NPCs). Since 0.2.323 the engine takes the local player from the MP record when no self record named one, and moves an identity that no longer fits (adopted from a capture stopped in another zone) after two MP records in a row name another actor. A self record still replaces it. In the same replays the player is found 2.5 s after the start whenever MP changes (that is, in combat), and 99.9 % of their hits are credited.

**Odyle Energy.** Decoded in 0.2.327 from this recording and the 20 October one ([below](#odyle-energy-and-the-bundle-every-zone-load-sends-21-october-02327)): what these notes read as the varint 51591 is counter 60000001, and its two values are the 840 and the bonus of 50 noted in game.

**The Templar's MP.** The first Templar readings (level 27, MP up to 1,911): Pummel and Punishing Strike each cost 120 (the readings fell 119 at each press), a basic-chain step restores 150, and MP regenerates 50 about every 7.5 s in combat and 250 a second out of it. The kit had inferred the 150 from the Gladiators' readings in 0.2.320 and charged Punishing Strike nothing; it now costs what Pummel costs ([methodology](methodology.md#the-templars-mp-from-a-recorded-templar-02323)).

**Cooldowns.** The cast record's last field is the cooldown after the caster's reduction: across the two-hour recording's eight classes a skill listed at 10 s reads 9.25 s (Insignia Explosion, Ambush) and one at 5 s 4.6 s (Heart Gore, Drill Dart); a specialization shortens some further (Rage Burst 27.05 s against 45 s listed, Rush Strike 9.6 s against 20 s). Players re-press most skills within a median 1.0–1.6 times the decoded cooldown; skills a proc resets come back sooner (Condemnation at a median 0.35 of it).

**Break gauge.** Maxima: 1,200 for the bosses of the 600092 dungeon and of Krao Cave 600001, 240 for Ultimate Berk (480 twice), 150 for the nightmare's bosses and a field boss. The gauge never reads 0: a broken boss's last reading is 0.7–5.0 % of its maximum (60 of 1,200 at most) and the next is a refill 5.5–7.8 s later (median 5.6–6.8 s per boss; one 34 s gap is a boss left alone). The log review counted a break from 5 % or less, so the highest reading was on its edge; since 0.2.323 it counts one from 8 % or less.

**Buffs and debuffs.** Every effect added in the recordings (`2b 38`) maps to a named skill or buff.

**The client's direction.** What the client sends is encrypted. The engine parsed it like the server's records whenever both directions reached it (fixed-port capture and every replay): a byte run that happened to frame as a record named a map, six maps that do not exist in a two-hour replay, and could have reset the zone. Since 0.2.323 only the round trip is read from it. Automatic port detection, the default, passes the server's direction alone and was not affected.


## Party sizes in the logs: solo fights and blank party-list slots (20 October, 0.2.323)

Most of 20 October's logs showed their party as "1?" and some as "3?". From the log server's public list (120 logs, contexts counted by day and type) and the two-hour 19 October recording:

- **Solo fights have no party list.** The game sends the party list (`02 97`) only to a player in a party: the two-hour recording has none until its party formed, and the solo Templar recording has none. Every solo fight was therefore exported with an incomplete roster. On 20 October the open-world (39), Nightmare (14) and unverified (18) fights had no party size, while 23 of 28 expedition fights did.
- **The list cannot tell solo from a party by its absence.** While in a party the list came in bursts (forming, entering a dungeon) and then up to seven minutes apart (416 s inside Krao Cave, 229 s in the open world). No other record appears only in a party: no opcode counted per minute across solo and party stretches was absent while solo.
- **What 0.2.323 does:** a PvE fight with no party list counts as a party of one when nobody else is in it. Every actor that hit, healed or was hit is the player, one of its pets, an NPC the game named, or an enemy the player hit or was hit by, and no other actor hit the fight's enemies while it lasted. With no party list every effect is kept, so other players' hits are in the session even though the fight leaves them out. In the Templar recording's one fight, five named players hit the same monsters, so it stays unknown, correctly. Log server 0.2.118 applies a narrower reading to the stored logs: a fight in a dungeon, Nightmare or Transcendence instance (only the party can be inside) with one member and nobody else recorded.
- **Blank party-list slots.** Some lists leave a member's slot all zeros (no database id, no name). Slots read in the two-hour recording: 170 lists held all five members, 14 lacked slot 5, 7 lacked slot 4 and 7 lacked slots 3 and 5. The recording player was always listed. The decoder stopped one member short and called the list incomplete, the source of the "3?" rows. None of the 112 members left out of such a list hit anything within 20 s of it. None fought before a later list named them again: 91 never fought again in the recording, and the other 21 next fought about 83 minutes later. Since 0.2.323 a list whose unread slots are all blank is complete. Replaying the recording through the meter and the export with and without that rule gave the same party verdict for every fight and the same total damage (127,526,203).


## Odyle Energy, and the bundle every zone load sends (21 October, 0.2.327)

Two diagnostic recordings with raw TCP from 20 October: 39 minutes (the 600092 dungeon, its cube claimed after Ferocious Horn Nuakum, then two runs of 600022) and six seconds of HTTPS with a short game connection. With the two-hour 19 October recording (three characters) they decode Odyle Energy. They also show why the counter table had been hard to find: the framing lost it at most zone loads.

**The counter.** Odyle Energy is counter 60000001, the bytes `01 87 93 03` that the 19 October notes read as the varint 51591. A counter entry is a flags byte, the u32 id and the values the flags name, each a varint: `04` the regular value, `08` the bonus. A value left out is 0.
- **The table** (`0b 61`) lists the character's counters on entering the world and at every zone load. Odyle Energy's entry is followed by counter 60000002's, which the decoder requires.
- **The update** (`0c 61`) comes when a counter changes. It holds a kind byte, the entry, then, for kind 0, a reason byte (`02` a gain, `03` a spend); for kind 1, a byte and the u32 amount gained.

**What the recordings show:**
- **19 October, first character:** 120 + 20 at login, 135 after the 15 regenerated at 01:00 UTC, 55 after Krao Cave's cube.
- **19 October, second character:** 135 + 30 at login and 55 + 30 after the first 600092 cube. A bonus of 20 (kind 1) made 55 + 50, and the second cube left 0 + 25 (55 regular, then 25 bonus). Two bonuses of 10 made 0 + 45.
- **19 October, the Templar:** 840 + 50 at login, the values noted in game.
- **20 October:** 145 at the start (40 + 105, from the first update), 160 after the 15 regenerated at 04:00 UTC (sent 22:01 local), and 0 + 80 after the cube claimed after Nuakum. The tables at the next two zone loads read 0 + 80.
- **The 225 → 145 noted after a dungeon run** is the total, regular plus bonus (120 + 105 → 40 + 105), of a claim made before the recording started. With the 15 regenerated and the cube after Nuakum it went 145 → 160 → 80.

**The rules they follow:**
- **Regeneration:** the regular value gains 15 every three hours, sent within about a minute after 01:00 and 04:00 UTC in these recordings.
- **Cube cost:** each of the four cubes claimed (Krao Cave and 600092) cost 80, the regular value first and then the bonus.
- **Bonus:** gains of 10 and 20 came as kind-1 updates.
- **Since 0.2.327:** the meter shows the reading on the overlay and the Live Meter page (Settings → Live meter overlay, on by default).

**Why the table was lost.** Each zone load sends one bundle of 13–18 KB, about 40 KB unpacked and holding a single `83 56` record, over several TCP segments. The framing waited for an incomplete frame only up to 16 KB. Past that it took the length for corruption and resynchronised byte by byte inside the bundle. That lost the bundle, misframed the next one (which holds the counter table and the zone's other records) and read the misframed bytes as records until it found a frame boundary again. Since 0.2.327 a frame longer than 16 KB is awaited when it starts like a bundle, with `ff ff` and an unpacked size of at most 1 MB. Framing then yields the same records as waiting for every frame.
- **Records recovered, 19 October** (two hours, five such bundles): 2,584 records (900,249 → 902,499). Among them are 1,133 server-clock records, 146 effects, 41 casts, 41 HP or MP readings and 206 records with the damage opcode that the damage decoder reads as no hit. The misframing had produced 334 records that do not exist.
- **Records recovered, 20 October** (two such bundles): 399 records (326,083 → 326,387), seven of them party lists, none of them damage. 95 records that do not exist are gone.
- **Zone loads now noticed on time.** On 19 October the old framing noticed the 600092 entries' map 11.6 and 5.5 minutes late and the returns to the open world (1110) 2.6 and 2.7 minutes late. It missed one character's login and the second 600092 entry's reset. On 20 October it missed the first 600022 entry and noticed that map 4.8 minutes late.
- **Fights.** Replayed through the meter and the export, every recording keeps its total damage (127,526,203 and 93,985,160) and its hits. What changes is where fights split at a zone load and which map they carry:
  - Watchdog Kwapo's second fight now starts at 01:50:57 UTC rather than with two open-world hits 52 s before the entry.
  - Black Smoke Murute's first fight starts at 04:18:04 UTC rather than with four hits 86 s before the entry.
  - Three trash segments after leaving 600092 are filed under the open world rather than the dungeon.
- **Still open:** the map record of a zone load arrives about five seconds before the zone reset. The open-world fight that ends at a dungeon entry, those two and four hits, therefore takes the dungeon's map.

### The Shugo Festival keys, and the rest of the counter table (23 October, 0.2.329)

The 0.2.327 decoder read only Odyle Energy's entry and required counter 60000002's after it. With two more flag bits, `01` and `02` (a u64 first and second value; Kinah is counter 3 and uses them), the whole table parses to its end: a varint count (73 in the 19 and 20 October recordings), then the entries. Since 0.2.329 the meter keeps every counter the game sends (id, the two values and the time), so a counter can be identified from a recording without a new decoder.

**Counter 4 was taken for the Shugo Festival Reward Keys** (corrected in 0.2.332: it is the Nightmare tickets, and the keys are counter 1, [below](#shugo-keys-are-counter-1-nightmare-tickets-counter-4-24-october-02332)), identified from the 19 October recording by its spend pattern alone. The first character's table read (3, 2) at each of its zone loads; then, 02:54 to 03:02 UTC, five kind-0 updates with the reason `03` (a spend) a minute or two apart took it (2, 2) → (1, 2) → (0, 2) → (0, 1) → (0, 0), the first value spent before the second, with no zone load between them: claims made where the character stood, not entries. The second character read (0, 0) at 01:18 UTC, a minute after the first read (3, 2), gained one second-value key at 02:05:45 (a kind-1 update, amount 1) and spent it at 02:09:36; the Templar read (2, 0) at its login. So the count is the character's, two values of which the first is spent first: the festival's reward board as the guides describe it, one key per claimed reward, the daily keys before the bonus ones. The 20 October recording's table read (0, 0). No in-game number was noted for these recordings, so the identification rests on the pattern; the first reading compared against the festival window confirms or corrects it (the id is one constant, `SHUGO_KEYS_ID`).

**The other counters.** Ids 60000002 onwards hold small first values (14 or fewer) and look like dungeon-entry counts: in the 20 October recording one of them went 4 → 3 between two runs of the same dungeon. Counter 3 holds the Kinah-sized pair. Neither is shown yet.

## Watcher Kaira, 21 October: the storm before the boss, and the party list still missing (23 October, 0.2.329)

A twenty-minute diagnostic recording with raw TCP from the Abyss (map 20), supplied for the PvP party count and the party's other players: a Gladiator at Watcher Kaira, striking the other faction's players and the NPCs around the boss in turn before it, then the boss itself (killed after nine minutes; 2,172 hits of the recording player's own).

**The storm.** Replayed with 0.2.328 the recording holds 74 segments: the boss fight (in two parts), three fights before it and one after, and 68 pieces between 04:58:56 and 04:59:53 UTC, 54 of them a second or less, PvP and PvE in turn, one to three hits each (79 hits in all). Every one of them is cut by the recording player's own hit: a Gladiator's area skill strikes the enemy players and the NPCs beside them in the same cast, a fraction of a second apart, and the 0.2.318 rule (only your own hits decide what you are fighting) made each hit of the other kind a new encounter and reset the overlay. The boss fight itself held, because a live catalog boss keeps the player hits inside it (0.2.305).
- **Since 0.2.329** your hits of both kinds within five seconds of each other are one fight (`MIXED_KIND_WINDOW_MS`): a fight changes kind only once your hits have been of the new kind alone for that long, and a hit on a catalog boss still starts the boss fight at once, whatever you struck just before. Replayed, the recording holds six segments: the three fights before the boss (85 s of PvP, 17 s of PvE and 88 s of PvP), the boss fight in its two parts as before, and the trash after it; every hit and all the damage are still there (3,036 hits, the same total).

**The party.** No segment holds a party list because the recording holds none: not one `02 97` record in twenty minutes, where the 19 October dungeon recording's list repeats every ten seconds or so for as long as the party exists (01:41–01:59 UTC, 300 bytes each, five members). The recording player was in a party all the same (three other members, the user named two of them), so an open-world party travels in other records. Found by the members' character ids, which the legion roster in the recording (44 entries, sent twice when a window was opened) gave with their names:
- **The member status record** (`1c 92`, 73 bytes with a ten-byte legion name): 795 of them in twenty minutes, every two seconds or so for each of the three other members and for nobody else (not the recording player, not the legion mates who were not in the party). Its body is the member's character (an 8-byte database id, the server in its top 16 bits, as in the `02 97` roster), the roster's class code (20 the Assassin, 36 the Chanter, 12 the Templar; 8 the recording player's Gladiator in the legion roster), the map id (20), two u32 fields, the position (three floats), the level (45), a u32, a u32 (2575 and 2598: a gear figure), the legion name, a u32, a byte, a u64 that grew through the fight (127,918: Abyss points, most likely) and a byte. No name and no entity.
- **The party HP feed** (`1b 92`, the HP record the healing figures already use): in twenty minutes it named exactly three entities, the three members, 696 records, and never the recording player, an enemy or a bystander.
- **The pairing.** Both come in batches in the party's slot order: the HP records of the members in view, then every member's status. A batch with an HP record for each member pairs them by position (`H(Templar) H(Chanter) H(Assassin) S(Templar) S(Chanter) S(Assassin)` is the commonest full pattern); a member out of view leaves a shorter run of HP records, which the position cannot pair. The name comes from the entity, by the zone's spawn and name records.
- **Since 0.2.329** the engine builds the roster from these when no party list has come: the paired members by name, with the status's class and level, plus the named entities of the HP feed not paired yet; a member whose status stops for thirty seconds has left. Replayed, the recording's log holds the party of four (the Gladiator recording, a Chanter, an Assassin and a Templar) with their classes from the status records, four party members on the boss fight where the earlier replay had one, and the members' hits in view kept: 3,037 hits and 13,905,144 damage against 3,036 and 13,844,814 with the recording player alone (the members fought mostly out of the client's view, so their share is small). The party reads as fully resolved only in the stretches where a full batch had paired every member.
- **Still wanted:** a recording in which the party is formed while recording, for the record a join sends (the three members here were in the party before the recording began), and one of an arena and a battlefield match.

**Who fought.** Replayed with every observed player kept (the *all* scope), the recording holds 334 players; 106 of them struck Kaira during the first part of the fight and 92 during the second: Sorcerers, Clerics, Spiritmasters, Rangers, Assassins and Templars, and one Gladiator, the recording player. Under the party filter the log keeps that Gladiator alone, since no party list named anyone else; the kill itself reaches the field-boss feed either way.

## Shugo keys are counter 1, Nightmare tickets counter 4 (24 October, 0.2.332)

The owner's festival window showed about 21 + 5 Shugo keys where the app read 12 (4 + 8), so the counter 0.2.329 had chosen from a spend pattern was another one. Every counter table and update in the thirteen raw recordings (10 to 23 October), walked with the decoder's own entry reader, settles it:

| Counter | 10 Oct | 11 Oct | 19 Oct (three characters) | 20 Oct | 23 Oct | Updates seen |
|---|---|---|---|---|---|---|
| 1 | (19, 2) | (21, 2) | (21, 5), (21, 5), (21, 5) | (20, 5) | (21, 5) | none |
| 4 | (0, 0) | (2, 0) | (3, 2), (0, 0), (2, 0) | (0, 0) | (4, 8) | spent one at a time, gained one at a time |

Counter 1 holds the festival window's numbers and reads the same for all three characters of the 19 October recording: an account's count. It never changed inside a recording, which is why no spend pattern ever pointed at it. Counter 4 differs between the characters and is spent and gained one at a time; the owner identifies it as the Nightmare tickets. Since 0.2.332 the Shugo line reads counter 1 and a Nightmare tickets line reads counter 4, under it; both sit under the Odyle line and above the identity line on the overlay. The remaining counters are unchanged from the 23 October notes: ids 60000002 onwards are small per-dungeon counts, 3 is Kinah, 7 (32, 0), 9 and 13 (25200000, 0) and 10, 12, 14, 15 (14, 0) are constant across recordings, 8 moved 7 → 3 → 5 and 11 reads (2, 0).

## The overlay's bare header at launch, 23 October: the page without its script (0.2.331)

Reported twice: the meter overlay opened as its header, metric pills and pet option with nothing under them (0.2.329), and again after 0.2.330, with the Hidden Cube radar's window showing the same meter header instead of the radar, and neither window closing with the app. 0.2.330 had fixed a real but different fault, a startup read of the radar's state before its declaration, which only a host with the bridge in place before the page's script could hit; pywebview's WebView2 backend injects its bridge once the navigation has completed, so the native host never did. The evidence was in the overlay log the 23 October capture carried, the watchdog's own numbers: at one launch the meter window and the radar's window armed their blank detection on captures with an identical 0.7008 share of host-coloured pixels, the bare page at its first 340×120 size in both; at another, the radar's window read 0.0000 (its page styled, its background photo drawn) while the meter's read 0.7008 again. Only a page whose script never ran leaves the radar's window with the meter's header, since the script applies the radar view before anything else. The screenshot's two identical meter headers were the meter's window and the radar's.

The cause is the app server's listen backlog. The server speaks HTTP/1.0, so every request is a TCP connection of its own; a page load opens six at once for its stylesheet and scripts; since 0.2.329 two overlay pages load together at launch, when the app is busiest (the launch-time sync, the capture starting at 1.6 s, the radar's listener); and the Python server's default backlog holds five. On Windows a connection that finds the backlog full is refused at once, and a browser does not fetch a refused script again. 0.2.331 raises the backlog to 128 and adds two guards: the page reloads itself when it has finished loading without its script or stylesheet and writes why to `logs/overlay.log`, at most three times, and the watchdog reloads a page whose script never reached the end of its startup, twice a process, a minute apart. The page's error reporter now runs before anything else, so the next startup fault is logged rather than inferred.

The overlays outliving the app had two parts. The app's window-close path stopped the capture and closed the overlays in one block, so a capture stop that raised (a join that times out while a long recording saves) skipped the close; and an overlay only polled the app's address to notice the app was gone, so an app launched again within twelve seconds answered the poll and the old overlays lived on beside the new launch's own. The overlays now close first on every quit path, each step on its own, and each overlay process holds a handle on the app's process and ends within two seconds of it, whatever answers on the port.

## The Abyss Corridor, 23 October: the records the artifact's instance sends (0.2.330)

A ten-minute recording with raw TCP, from the Abyss: Watcher Kaira killed (199 s, 77 attackers across all eight classes, map 20), then two **Abyss Corridor** runs (the instanced PvE area entered at an artifact after a siege; maps 504002 and 504001, 143 s and 137 s, one to three players, no boss), each followed by a short return to the open Abyss. The replay through 0.2.329 gives seven segments: the Kaira kill, the two corridor runs as unverified PvE and four scraps of open-world combat (one hit, 43 s, two hits, 7 s). Neither corridor map is in the catalog yet; the segments carry the map ids. ([The capture is archived in the diagnostics repository.](https://github.com/sam-t-anderson/Aion-2-tools-diagnostics))

**What the corridor sends that the open world does not.** Four opcodes appear only inside the two runs, of which three are general records seen in the dungeon captures too: `52 8d` (a 3-byte entity id, 72 events, on this capture's and the 19 October capture's kills alike), `21 56` (11 bytes, four here, 91 in the dungeon recording) and `82 e2` (36 bytes, once, at the first entry: it carries a party member's name with two ids — a join or an entry notice). The fourth, `73 e2` (9 bytes, once a second), is new: a u32 at bytes 1–4 that rose from 146,137 to 166,077 across the first run and from 166,204 to 187,225 across the second — about 155 a second, every tick between 112 and 168, no reset between the runs — and that the 21 October Abyss recording also carried, 18 times during the Kaira fight, rising from 139,811 to 140,083 at under 5 a second. It accrues with activity in the Abyss, thirty times faster inside the corridor, and never while in a dungeon (the 19 October recording has none): a points total, Abyss Points or something scored like them, sent while it changes.

**Two companions.** `24 e3` (71 bytes every ten seconds in the corridor, rarely outside) names an activity (20044; the 21 October recording also has 20045) with two u32 counters that keep a difference of 150,000 and grow with the same activity — 60 per ten seconds in the corridor, 0.24 a second during Kaira, frozen at 50,000 / 150,000 in the dungeon recording — a millisecond timestamp, and three ids (200150, 200151, 199400) with small state bytes that differ between recordings: a weekly progress or reward track, capped. `a9 ff` (16 bytes, once a second in the corridor, a few times elsewhere) holds a u32 over a constant 2,000,000: 45,306 at the start, 45,360 after the Kaira fight, unchanged through both corridor runs.

**What this does not give yet.** The HUD's Artifact UI shows which faction holds each artifact and the corridor usage time left (patch notes of 26 August 2026). No record in the recording changed when a corridor run ended, none carries three per-artifact holder states that could be told from the activity record above, and the per-second total rises rather than counting down, so none of these is the artifact status or the usage time by itself. The hotkey waits on a matched value.

- **Still wanted:** the numbers on screen during a corridor run, noted with the time — the Artifact UI's holders and usage time at entry and at exit, and the character window's Abyss Points before and after — in a recording with raw TCP on. With them the value probe can confirm `73 e2` as the points total (it would show the same rise) and find the usage time where it changes, and the overlay can show both.

## Movement for encounter replay (27 October)

The a2log format already had a slot for replay positions (`positions`: time, entity, and x and y normalized to the arena) and the combat review a **Recorded movement replay** panel that plays them, but no decoder filled the slot. Since 0.2.350 each log carries the decoded positions in world coordinates instead (`movement`, see the end of this section). Two recordings with raw TCP were walked for movement with the client's own framing: the 20 October dungeon run (a party of five, eight boss fights in 600092 and 600022, 39 minutes) and the 23 October Abyss recording (Watcher Kaira with 77 attackers, then two corridor runs).

**The recording player's own movement is not in the traffic.** What the client sends is encrypted: 64,422 records carry 40,996 distinct leading byte pairs. A 10-byte record goes out about every 50 ms and 30- and 40-byte ones about every 105 ms, which is where its movement would be. The server does not send it back: of the 35,819 `1d 37` movement updates in the dungeon run, 23 name the recording player, and of the 4,160 `1a 37`, 16.

A search that does not rely on whose ID a record names confirms it. Around each of the recording player's 1,890 stamps in the dungeon run (the effects they apply, below), every float triple at every byte offset of every record within 300 ms was compared with where the stamp puts them: 100,699 server records and 3,796 of the client's. Within 200 units, the only server records are the effect records (`2b 38`, and `2a 38`, not decoded yet, which carries a position as well: 780 of them lead with the recording player), casts (`02 38`), the player's own `3c 37` landings, and a few dozen movement records, nearly all of party members standing next to them (`1a`, `1b` and `1c 37`, `1c 92`). The client's records hold no readable position at all. The server sends each player the others' movement, so a party member's recording of the same fight holds the recording player's: merging recordings of one fight is what fills the gap.

**Everyone else's movement is in the server's records,** in one coordinate frame: X and Y on the ground, Z up (a fast mover crosses the map at a constant Z). Entities that move between fixes cover a median 413 units a second, which fits centimetres.

| Record | After the entity id | What it is | How often |
|---|---|---|---|
| `1c 37` | flags (one byte, or two when the first is odd: all 7,307), X, Y, Z (f32), heading (u16, 65536 = 360°) twice, and a byte after one-byte flags | a moving entity's position | about once a second each; 7,307 in the run |
| `1a 37`, `1b 37` | two bytes, X, Y, Z, heading (once on `1a`, twice on `1b`) | a position when a move starts or ends | 4,160 and 4,043 |
| `1d 37` | flags, a byte, one to three bytes, heading twice | the movement update between positions | 0.17 per interval between two positions while the entity stands still, 3.9 while it moves; 35,819 |
| `2f 37` | a byte, X, Y, Z, a direction (three floats: a unit vector, or zero), a float (226 to 65,229) and sometimes a byte | a fast mover's position every 50 ms (about 2,000 units a second) | 2,386, for 34 entities |
| `3c 37` | a byte, X, Y, Z, heading (f32, degrees), `00 00 01`, the skill (u32), a float and a byte | where a movement skill lands: Leaping Slam, Ruinous Blow, Rush Strike, Ankle Slice | 1,288 in the Abyss recording, 310 of them the recording player's |
| `41 36` | among the spawn fields: X, Y, Z, heading (f32, degrees) | where an entity appears | once per entity |
| `1c 92` | the member status of 0.2.329: X, Y, Z at bytes 24–35 | each other party member every two seconds, in view or not | 2,893 |

The heading that ends `1c 37` and `1d 37` is the direction of travel between consecutive positions: within a median 3° on `1c 37` and 9° on `1d 37` (81% and 78% within 30°). The one to three bytes before it on `1d 37` are not decoded yet; the speed is the likely candidate.

**The recording player's position from what the server does send.** Three records stamp it:
- The effect record (`2b 38`) carries its **applier's** position, not its target's: a median 89 units from the applier's own movement records against 1,003 from the target's (10,480 and 4,604 pairs). So every buff and debuff the recording player applies stamps where they stand: 154–386 times in each of the eight boss fights of the run, and 468 times at Kaira.
- The cast record (`02 38`, at a target) carries the target's position: others aimed 85 casts at the recording player, and the 52 that came within half a second of one of the player's own stamps agree with it within a median 9 units. Every cast at a boss stamps the boss the same way.
- `3c 37` gives the landing point of the player's own leaps and dashes, and `1a`, `1c` and `1d 37` name the player now and then.

**How much each fight has** (the eight boss fights of the run, then Kaira):
- *Each other party member:* 55–672 positions and 115–1,349 `1d 37` updates a fight. The longest gap without any position is 0.7–54 s; an entity standing still sends nothing.
- *The boss:* 5–323 positions. A boss that does not move sends none for up to two minutes; its spawn position and the casts aimed at it place it.
- *The recording player:* 3–27 positions and 154–386 stamps a fight, with gaps of 7–51 s while they apply nothing and nobody targets them.
- *Kaira, in the open world:* 181 of the 316 entities casting player skills have at least one position (a median of five); the recording player has 22 positions and 468 stamps in 199 s.

**What 0.2.350 records.**
1. The decoder reads `1c`, `1a`, `1b`, `2f` and `3c 37`, `41 36` and the `1c 92` position, with the heading where the record has one (`scan_positions`).
2. It stamps an effect's applier and a targeted cast's target with the record's position. Some targeted casts carry a direction there instead: x and y a unit vector times 100, and z zero. That was 830 of the 13,464 targeted casts in the dungeon run, all of them each class's basic skill family, and no skill sent both kinds. Those are left out.
3. The meter keeps each entity's positions, at most one every 250 ms; the start and stop of a move, a landing and a spawn are always kept. It keeps them for the party, their pets, catalog bosses and anything the party hit, packed into 31 bytes each.
4. Each fight's a2log segment gets them as `movement`: t, entity, X, Y and Z in game units, the record they came from (`src`) and the heading. Every entity also gets the last place known in the ten seconds before the fight, at t = 0. Replayed through the meter, the run's eight boss fights hold 1,235–2,756 positions each, 79–206 of them the recording player's.
5. The replay panel draws them north up. It frames the fight on the bosses' ground, so a player back at a respawn point is drawn faded at its edge. Between two positions at most 6 s apart a token moves in a straight line; otherwise it waits where it was last seen, fading after 8 s.

6. Since log server 0.2.144 and the app's 0.2.351, the review merges a fight's movement with the other public uploads of it. The clocks are set by the hits both recordings hold once each, and each player's path comes from the recording that holds their own movement records. A party member's upload gives the recording player their path.

Still open:
- `1d 37`'s middle bytes, which would place moving entities ten times a second.
- The map transform: a fight's own extent needs none, but showing the map under it does.
- Floors (Z).

The scripts are archived in the diagnostics repository under `scripts/movement/`.

## The map under the replay (30 October): no confirmed transform (0.2.355)

The replay draws each fight's recorded positions on a blank arena. Drawing the game's map under them needs two things: map imagery, and a transform from the game's world coordinates to that imagery.

**Imagery.** The AION 2 Interactive Map (tc-imba; the source the Maps page's routes credit) serves the world maps as 1,024-pixel tiles: Verteron and Altgard as 8×8 (an 8,192-pixel map each), the starter maps as 4×4 and 5×5, and three Abyss maps. Its CC BY-NC 4.0 licence covers its `public/data` (markers, regions); the tiles are the game's own map textures. No source publishes maps of the dungeons, where most boss fights are.

**Transform.** The source places its markers in its own 8,192-pixel space (north-west origin) and records no game coordinates, and no other source found publishes the game's world-to-map relation. Map 1110 is Verteron (its Gartua is the Isle of Eternity's field boss). The 19 October recording (`meter-20261019-210717-4e91a8`) has 15 zone loads on 1110, 14 of them Kibelisk teleports. Its recording player's positions are stamps (the effects they apply, the casts aimed at them; their own movement is encrypted, [above](#movement-for-encounter-replay-27-october)), so the first position after a teleport is where they stood a little later, not the arrival itself. Fitted against Verteron's 61 teleport markers allowing a scale, axis swaps and flips and an offset, several candidates match 7 or 8 of the 15 within 25 pixels. The best by eye (axes swapped, about 0.0087 pixels a unit) puts the recorded tracks on land and several arrival clusters on teleports, and Gartua's fight about 300 pixels from the Isle of Eternity's label. But a public High Commander Lagta fight lands about 2,000 pixels from the Red Forest that `field-bosses.json` gives it, an entry not yet checked in game. None is confirmed, so nothing is drawn.

**What settles it.** A short capture with raw TCP recording on, teleporting to four named Kibelisks in Verteron and four in Altgard, with their names noted in order. Arrivals at known markers fix each map's scale, orientation and offset exactly, and every further fight on those maps checks them.

## Restores the game sends as heals (30 October): Stamina and MP are no longer healing (0.2.355)

Measuring the Templar's shields from the log server's uploads turned up heal records far larger than any
Templar's maximum HP: 100,000 from Defiance, 30,000 from Shield Rush. In the 20 October recording's raw records
(`meter-20261020-223222-9dd47a`) each one is a self-targeted `04 38` record, the layout of a heal on oneself. Its
modifier block carries the effect number (the skill times 100 plus the effect's index: Defiance's Stamina
restore is effect 13, its HP restore effect 14), and nothing in the record names the resource. Stamina comes in
hundredths. So the resource can only be read from the skill's own text: a heal whose amount is exactly the
Stamina (in hundredths) or MP the skill's description or specializations name, at any level, is a restore, and
since 0.2.355 the decoder leaves it out ([methodology](methodology.md#stamina-and-mp-restores-are-not-healing-02355)).
The recorded Gladiator's MP readings confirm the MP case: Rending Blow's critical hits raise MP a median 50 (673
hits), its other hits cost 93.

**Still open.** The basic chain's later steps carry a restore of their own that no description names: the
Chanter's Resonance Crush about 195 (98–219), the Ranger's Rapid Fire about 120, the Assassin's Breaking Slice
and Swift Slice about 29, and the Templar's Warding Shield (64–743, about 2 % of maximum HP). They stay healing.
The 19 October recording has eight of the Chanter's Resonance Crush hits with MP readings around them, too few
to tell MP from HP.

**What settles it.** A recording with raw TCP on, made on a Chanter, a Ranger or an Assassin pressing the basic
chain against a training dummy at full HP: the recording player's MP readings then show whether the step's
restore lands in MP, and their HP, already full, cannot take it.

## The arena's own records, 31 October: rounds, kill credit and the match result (0.2.361)

The 31 October recording (`meter-20261031-211525-6690e1`, 20 minutes with raw TCP) holds six one-against-one arena
matches entered from Altgard, three on map 61 and three on map 60 (the Fire Temple Arena), by a level-45 Templar:
two won 3–0 and four lost 0–3, the arena rating going 1530 → 1560 → 1525 → 1552 → 1521 → 1494 → 1466. The six
opponents were of five classes from five servers, of both factions. The arena sends its own records for all of it:

| Record | When | What it holds |
|---|---|---|
| `19 e3` | as a match opens, right after the arena's zone load | the match number (u32, rising: 16,945,373 to 16,945,641 that evening), two codes (22 and 8 on map 61, 11 and 7 on map 60) and the fighters: each one's slot, rating, character id (the database id with the home server in its top 16 bits, as the party records carry it), name, class (the roster's class code), faction (1 Elyos, 2 Asmodian), level, and arena wins and losses this season. All six consume their bytes exactly |
| `25 e3` | as a round ends | the winner's character id, then the loser's |
| `28 e3` | with the last round's record, to the recording player | a code (2 on map 61, 1 on map 60), the recording player's rating after the match, the result (3 a win, 2 a loss), their character id and the rounds they won and lost |
| `26 e3` | at each round's end | a scoreboard (each fighter's id, the round and the lives left); its byte layout is not settled and nothing reads it |
| `00 61`, `1b e3`–`1d e3` | before the first round | the preparation and fight windows (a 600-second fight window) and the countdown; nothing reads them |
| `2e 92` / `2f 92` | on entering / at the end | the arena's map events, named: `Impetusium_Arena_MapEvent` on map 61, `Fire_Temple_Arena_MapEvent` on map 60 |

**Map 61 is the Impetusium Arena.** Its map event is named after Impetusium (the plaza in Altgard the matches were
entered from), as map 60's is after the Fire Temple, whose name was confirmed from a result screenshot. The label
was *Arena (map 61)* until now. Since 0.2.362 a log saved with the old label reads the new name too:
`PVP_MAPS[61]["formerly"]` lists it, and `combat.unnamed.relabel` (the log server's reads and re-index) and the
app's opening of a saved recording replace it. The saved files are unchanged.

**The rounds are the deaths.** At each of the twelve rounds the recording player lost, their HP read 0 within 0.2
seconds of the round's record; at each of the six they won, the opponent's death came at the same moment. So a
round's result is a death and its winner the killer. Before, the logs had no killer for any death, and one of a
lost match's three deaths was missing altogether.

**What cut the matches.** After every round the recording player lost, the game brought them back with a zone load
on the same arena map (`21 36` naming the map again, then `23 36`). That load kept every actor id, but the meter
reset its zone there: a match lost 0–3 became two or three fights (13 for the six matches, the won ones whole) and
the opponent lost their name, which the game sends once as the match opens (and again only when the *opponent*
comes back). In one match a Cleric's summon held long enough to count as a major enemy, so the death of another
summon cut the match like a boss kill.

**The opponent's summons.** The Cleric's (NPC 2920650) and a Ranger's struck the recording player with their
owner's class skills, and the game sent an owner link for one of four. Each one showed as another player on the
other side.

**Since 0.2.361** the meter reads `19 e3`, `25 e3` and `28 e3` (`parser.scan_arena`):
- A zone load during a match, on the match's map, after the arena's own zone load and before the result, is a
  round's restart, not a new zone. A match is one fight, and the opponent keeps their name.
- Each fighter is bound to its actor by the name the game gave it. The roster gives the opponent their class, and
  an unnamed actor striking with one fighter's class skills is that fighter's summon. In an arena match the boss
  logic stays out.
- The fight's log segment carries the match (`arena`: the match number, the fighters, each round's winner and
  loser, and the recording player's result, score and rating). Each round's loser has a death marker that names
  the winner, made at the round's end when the meter saw none.
- The combat review shows the match: the result, the rating change, the fighters and the rounds.

Replayed through 0.2.361, the recording gives six arena fights, one per match, with all 18 rounds and 18 deaths,
every one naming its killer, and the opponents named with their class and server.

**Still open.** A team arena: every match here was one against one, so how a team match records its sides and
rounds is unseen (the roster's slot is the only field that could hold a side). The reported 0–3 arena loss stays
as it was uploaded: a log keeps no raw records to read again. A battlefield, and the record a party join sends,
are still unseen.

## From the archived captures and the public logs, 1 November (0.2.363)

The three archived captures with raw TCP recording (15, 19 and 20 October) were read again for the items the
roadmap kept data-gated, and the log server's 631 public PvE logs (2,407 boss fights of a minute or more with
cast records) were downloaded for the measurements. What each gave, and what it did not:

### `1d 37` is a movement step: the middle bytes

After the entity id: a flags byte (bit 1 x, bit 2 y, bit 3 z present; bit 5 moving), a state byte, one signed
byte per present axis — the distance in game units since the entity's previous movement record — then the
heading twice as a u16 (65,536 = 360°). The flags predicted the record's length in all 35,819 records; the
steps between two fixes sum to the fixes' displacement (median ratio 1.12, quartiles 1.01–1.17, n = 5,483),
and their direction is within 9° (median) of the heading the fixes give (n = 28,111). Since 0.2.363 the engine
adds each step with an axis to the entity's last fix as a `delta` position (nothing until a fix exists; a step
with no axis adds nothing), so a track has points between fixes.

### Boss casts carry their aim and the caster's facing, and no record carries an effect's shape

All 2,100 NPC casts (`09 38`) in the three captures carry an aim position and 1,805 (86 %) a facing. The aim is
the target's own place in most casts (within 50 game units of the target's last fix in 1,390 of the 1,683 with
one, 83 %), the caster's own for an effect around itself, and 250 units or more from the target in about a
tenth — placed on the ground or aimed elsewhere. The facing is `atan2(dy, dx)` in degrees, 0° along +x,
counter-clockwise: for casts aimed 150 units or more from the caster it lies within 15° of the direction to the
aim in 84 % (n = 231; players' casts 89 % of 19,570). A telegraph record was looked for: in the 400 ms after a
cast only three records in the three captures held the aim's x and y bytes (two `2a 38`, one `1b 37`), so no
record names an effect's shape or radius. Since 0.2.363 the a2log's `npc_casts` rows keep `pos` and `facing`
and the replay draws the aim point, the facing and a ring on the caster ([user guide](user-guide.md#raid-plan-publishing-and-playback));
the area itself is measured from where the hits landed since 0.2.365 ([below](#boss-skill-areas-measured-from-the-public-recordings-1-november-02365)). Enemies and pets that first appear during a fight are ringed where they
appeared, from their first movement record.

### The break gauge and the effect durations against the tooltips

The gauge drop a hit causes, split by the hitting skills' listed *Stagger Gauge Damage*, matches the tooltip's
figure for 56 of the 62 skills the captures' gauge records hold; the other six do not, and the captures do not
say why. Effect durations agree with the tooltips wherever a tooltip states one. The in-game glance the roadmap
asked for is no longer needed for the names and timings.

### One game version across launchers

Steam's executable carries ProductVersion 2.0.9.0.2026102801 (namespace `aion2:product`); the in-game settings
screen shows 2.0.9.0 — its first four components. PURPLE's launcher record carries the same version as
`2.0.9-Rev…`, padded to 2.0.9.0. `install-version` compares installs by this core first (`builds.game_version`),
by the content fingerprint second. A PURPLE install's path is still the Windows uninstall entry's.

### Map 200003 is the Nightmare hub; the Citadel's tiers have their final boss

The catalog files 300 boss NPCs under instance 200003: 30 names at Level 1–10. Fights there are recorded with
instance id 0 on map 200003, so the meter matches the hub by its map, names it *Nightmare* with the boss's level
as the difficulty, and ends the run at the stage's boss. DBAion2's dungeon table names Citadel of the Fallen
Daeva tiers 600151–600153 (exploration, normal, hard); the catalog's Basilus the False rows sit under
600144–600146 (codes 2301603, 2301703, 2301723), and metabot.gg's dungeon page names him the Citadel's final
boss at the same three difficulties. The derived final-boss table maps the DBAion2 tiers to those codes with the
source, and 600144–600146 are named *Citadel of the Fallen Daeva* from the curated zone table. The upstream
catalog (its clone at `bd878f6c`) has the same NPC and dungeon tables as the bundled copy: no new names or
portraits to take.

### Not pressing and dodging, measured over every public boss fight

Each class spends 30–40 % of a recorded boss fight pressing nothing or pressing Dodge (the table and the rules are
in [methodology](methodology.md#not-pressing-and-dodging-a-whole-fights-dps-02363)); since 0.2.363 a whole
fight's DPS is shown beside the rotation's.

### The buff contribution check, pooled over 945 fights

The same-target comparison the log server computes for each fight (hits with the buff against hits without it),
pooled: the PvE Damage Boost auras measure +19.2 % against +20.2 % credited (808 fights, 4,968 pairs); the
party boost on block measures +5.2 % against +12.2 % (189 fights, 1,814 pairs); the Damage Tolerance cuts
measure +4.2 % against +7.6 % (40 fights, 220 pairs). The auras hold within a point; the block buff and the
tolerance cuts are credited at about twice what the comparison measures, so the estimate stays out of rankings
and the review keeps showing each fight's own check beside it.

### Recorded crit rates by class; no crit curve from the public logs

None of the 631 public logs carries a profile's Critical Hit stat (the shared a2log holds no profile stats), so
the crit curve cannot be fitted from the server's logs; it still needs players whose Genus lines are known.
What the logs do give, the recorded boss crit rate (median over players with 300 or more boss hits): Assassin
47 % (n = 78), Chanter 38 % (193), Cleric 17 % (215), Gladiator 53 % (93), Ranger 35 % (140), Sorcerer 27 %
(117), Spiritmaster 31 % (101), Templar 25 % (88). Parry and miss rates against Accuracy stay unmeasurable:
the captures hold no zero-damage or miss records.

### Field-boss respawns: the observed feed against the reference

The log server's boss-kill feed (48-hour windows) gives Silent Dartan, Kashapa and Gartua gaps of 12.0 h between
distinct kills — the same for all three, the cadence of the same parties' daily kills rather than a respawn
rule — so the feed cannot verify the reference's 180, 360 and 720 minutes. Executor Kaira's kills sit on map
20 (Lower Reshanta), so the Siel's Wings bosses need no map of their own. No record names the channel a kill was
on; the server is recorded. Verteron's open-world ids are still unconfirmed: no Elyos kill has been recorded.

### Feeds, Abyss zones, crafting rules and gear rolls

* The official community API serves only the notice and update boards, and Steam's news feed for the game
  duplicates the notice board: no further official feed to add.
* Chaotic Reshanta Middle, Reshanta Surface (Chaotic Upper Reshanta) and the Abyss Rift Zone are staged in
  `meter.context.STAGED_ZONES` with their Korean-service sources, not shown until a recorded kill or map id
  places one on the global servers.
* Crafting: the official guide pages and the community wikis agree on two gauges, no refund of a failed craft's
  materials and combination crafts that upgrade an item; none publishes the success formula, so the bundled
  community-measured rates stand.
* Gear rolls: Game8/GameWith-style item pages list each item's roll ranges by grade for the current version and
  are the source for a current-build legality check; nothing is wired yet. The Max Attack line and the Power
  Shard Damage Bonus have no source still.


## Combat formulas from the web (7 November)

What the combat formulas look like by the Korean patch notes, the global client's text and the community's tests,
where the archived recordings cannot say (Korean and Taiwanese sources read in their own language). What shipped
from it is in the methodology's 0.2.386 sections; the rest is here until a source or a recording settles it.

**Shipped in 0.2.386.** Evasion against Accuracy (a Taiwanese duel test, 12 pairings: 0.055–0.067 % evaded a point
of Evasion above Accuracy, up to 50 %; the global client says 30 %, so the model caps it there); Defiance's break and
Tenacity (5 s, 7 s with its specialization, 60 s cooldown less a second a level, unaffected by cooldown reduction;
it does not remove Root or Paralysis); parries cost half a hit and never come from behind (the captures agree:
none of 6,573 boss hits from behind was parried); the parry chance falls 0.067–0.10 points a point of Accuracy
short of a content tier's threshold (players report about 1,100 Accuracy for Korea's Transcendence 10, 700–800 for
global Transcendence stage 4). No general diminishing return on crowd control was found; Tenaciousness, Salvation
and Barrier Spell share a 30 s lockout.

**Shipped in 0.2.387.** Illusive Clone's cooldown, 60 s since the global patch of 28 October as the official notes
say (it was a data-to-check item here), and Block against Accuracy at 0.1 % a point, which also sets how Accuracy
lowers a boss's parries (methodology, "The 28 October patch" and "Block against Accuracy").

**Korean rules not confirmed for global.** The Korean patch notes set, against players:

- critical hits at ×1.25 and Double at ×1.5 (14 January 2026), where the model uses +50 % and ×2;
- a 20 % floor on the boost-minus-tolerance multiplier (29 April 2026), where the model floors it at 10 %;
- an 80 % cap on what Damage Tolerance takes off (1 July 2026).

The global client's text shows older caps in places (Evasion at 30 % where Korea's and Taiwan's say 50 %), so global
may run different rules; a recorded PvP fight with known stats on both sides would show which.

**Not settled.**

- *Block*: a shield block (Templar and Cleric) is rolled first, then a weapon block, each topping out at 50 % by the
  client's text and players' reports. The weapon roll is modelled since 0.2.387 at 10 % a hundred points of Block
  above the attacker's Accuracy, which a Korean test of 600 hits a setting measured against a boss (methodology,
  "Block against Accuracy"); the shield's second roll ("50 % at a 400-point gap" by one claim, untested) is not.
  What a block removes "varies by gear grade" and no number is published (the tests found half on bosses). A
  Perfect Block (Korea, since 25 March 2026) can come from any side.
- *Status Effect Chance against Resist*: early Korean posts assumed base + chance − resist, later observations
  (a Stun landing against 180 % resist) point to base × (1 + chance − resist). Resist above 100 % is not immunity.
- *PvP crit*: several Korean and Taiwanese players say a hit cannot crit while Critical Hit is at most the target's
  Critical Hit Resist, and the chance rises about 10 % a hundred points above it, from 100-hit spot checks only.
- *PvP Defense*: claims range from Defense / 10 to / 100.
- *Level gap*: Taiwanese tests measured −5 % damage a level up to five levels above you, then about −1 % a level,
  with crit and Accuracy lowered too; how it applies to bosses shown at levels 70–76 is not known.
- *PvE Attack*: a Korean controlled test finds it adds PvE Attack × the skill's coefficient, not a flat amount as
  the model does.

**The crit curve checks out.** The logistic came from a Taiwanese post's three 100-hit dummy points; a Korean
10,000-hit dummy test at 1,301 Critical Hit measured 91 % (the curve gives 88 % before its cap), the 80 % cap is
official in Korea (a description fix of 1 July 2026), and boss fights on a Korean meter plateau at about 81 %
(500–800 hits each). The curve stays; on it a Fire Temple boss implies about 450 Critical Hit Resist.

**Data to check.** metabot.gg names other final bosses than the dungeon catalog for
Cradle of Nihility (Afflicted Bakarma, not Solemn Valkan), Azure Breath Island (Awakened Alturadon, not Expanding
Xyrepe) and Submerged Life Temple (Submerged Emon, not Singing Ellyde); there are no public logs of these dungeons
to check against.

## The Brawler for the global release (8 November)

The Brawler (the client's Fighter) is recognised since 0.2.390 (methodology, "The Brawler"). **Status, 19 December
(0.2.530):** metabot.gg has had its values since the global release, and the calculator scores imported Brawlers on a
kit built from them and the Korean dummy runs (methodology, "The Brawler on Season 2"). Still open: recordings of a
global Brawler fight, for its action times, Rampage's uptime with the global Rage sources, its boss hit positions,
parry rate and idle share; Blocking (Sweeping Kick, Focused Block); metabot.gg's top Brawler players, for a class
picker entry, a typical build and bundled builds; and the class icon. What the global release had to settle, as
written on 8 November:

- **Its skills' values.** The global client has the class's 35 skills without names, descriptions or values
  (DBAion2 shows `???`), and metabot.gg has no page for it. When it does, `python -m aion2calc refresh --only brawler`
  writes the class data, and the bundled Korean reference (`data/kr/a2dil/brawler.json`) checks the result. No
  Korean or Taiwanese source checked publishes the values a level: the official guidebooks describe each skill
  without numbers, and the Korean guides (Inven, cielui.com) give rotations, cooldown targets and usage shares.
  The same goes for gamers4.life, which reads the global client.
- **Rage and Rampage.** How fast Rage builds, what Rampage costs a second, and what each Rampage variant changes
  over its normal skill need a kit of their own. The Korean dummy minutes stay in Rampage 80–100 % of the time.
- **Base stats and the Daevanion boards.** The global client has the class's six boards (DBAion2's Daevanion data
  lists them); its base HP, Defense and Attack a level are not published anywhere checked.
- **Recorded fights.** Its boss hit positions, parry rate and idle share (`BOSS_POSITIONS`, `BOSS_PARRY`,
  `FIGHT_INACTIVE`) come from recordings, as the other classes' did; there are none of a global Brawler yet.
- **The class icon.** The overlay and the logs draw the class icons metabot.gg publishes; the Brawler has none there
  yet, so it shows its colour without an icon.

## Boss skill areas measured from the public recordings, 1 November (0.2.365)

**What was looked for outside the game.** No published source gives the shape or reach of a boss's skills. metabot.gg's monster pages (the global client's data) list each boss's skills with their names, cast times, the status effects they apply and the telegraph's warning time, nothing about an area, and its skill pages carry the same fields; the Korean fan databases and the dungeon guides that were checked describe mechanics in words without sizes, and the official site publishes none. The game's own records carry a cast's aim point and the caster's facing but no telegraph record (above), so the area has to be measured from where the hits landed.

**How it is measured** (`aion2calc/combat/aoe.py`, `python -m aion2calc aoe-shapes`). For every boss cast in a recording that dealt damage within 5 s and before the caster's next cast, each party member's position at the moment the damage landed is taken — interpolated between movement fixes at most 6 s apart, else the last fix within 4 s — with whether that player was hit: the distance from the cast's aim point and from the caster, the angle off the caster's facing (the cast's own, else the heading in the movement record, else the direction to an aim 100 units or more away) and the distances along and across that facing. A skill's samples are pooled over its casts and recordings and six shapes are fitted — single target, a circle around the caster, a circle around the aim, a cone from the caster, a line along the facing, a ring around the caster — by the balanced accuracy of *inside the shape* against *was hit* over a grid of sizes; the simplest shape wins unless a more complex one beats it by 0.03, and ties go to the smallest size. The shapes around the caster are fitted twice, from where it stood at the cast and from where it stood when the hits landed — a leap or a charge lands elsewhere, and in a sample of two recordings the caster was over a metre from its cast position by the first hit in 17 % of casts, over 5 m in 12 % — and the hit-time anchor is kept when it fits better by 0.01 (the catalog says so, and the replay draws the shape there). A shape counts as *measured* with 8+ casts, 12+ hit and 12+ unhit samples and accuracy 0.85+, as *tentative* at 4+, 6+, 6+ and 0.75+; a skill whose hits reached the whole party wherever it stood is *everyone*, one with enough samples that no shape separates is *unclear*. `--write` regenerates the catalog the replay draws (`app/static/aoe-shapes.json`, shipped with the app and the Pages site) and the table in [docs/generated/aoe-shapes.md](generated/aoe-shapes.md); sizes are game units, about 100 to a metre (melee hits land at 250–300).

**What the public recordings gave.** The log server's 247 newest public boss recordings with movement (26 October to 1 November; 15,732 casts with damage by 61 bosses, 485 boss skills): **88 skills measured and 80 tentative** (63 circles around the caster, 31 circles around the aim, 34 cones, 5 lines, 19 rings, 13 single-target), 3 raid-wide, 55 unclear and 262 with too little evidence; 143 shapes are in the catalog. Among them:

- **Atiel — Attack:** a circle of 6.8 m around the caster (from where it stood when the hits landed); 33 casts, accuracy 0.90, caster moved in 76% of them.
- **Black Smoke Murute — Ground Impact:** a circle of 6.5 m around the caster; 97 casts, accuracy 0.91, caster moved in 0% of them.
- **Black Smoke Murute — Attack:** a circle of 5.5 m around the aim; 151 casts, accuracy 0.90, caster moved in 1% of them.
- **Divine Auldor — Attack:** a circle of 4.1 m around the aim; 47 casts, accuracy 0.95, caster moved in 0% of them.
- **Ferocious Horn Nuakum — Skill 1001450:** a 180° cone 11 m long (from where it stood when the hits landed); 69 casts, accuracy 0.86, caster moved in 3% of them.
- **Gelcos — Attack:** a 240° cone 21 m long; 14 casts, accuracy 0.96, caster moved in 0% of them.
- **Enhanced Harcon — Light of Ruin:** a line 16 m long and 8.0 m wide; 41 casts, accuracy 0.87, caster moved in 0% of them.
- **Nazmun — Ultra Laser:** a line 21 m long and 6.0 m wide; 34 casts, accuracy 0.90, caster moved in 0% of them.
- **Neglected Gadioton — Krao Aura:** a ring from 8.8 m to 18 m around the caster; 31 casts, accuracy 0.90, caster moved in 3% of them.
- **Thamon — Attack:** hit the whole party wherever it stood (12 casts, 4.75 hits a cast): a raid-wide effect, nothing to draw.
- **Guardian Captain Raur — Skill 1504452:** unclear after 365 casts (366 hit, 1047 unhit positions): no shape separates them (best circle aim at 0.72), so it is not drawn.

**Limits.** A hit is attributed to the last cast before it, so a skill with a long travel or a lingering ground effect leans to *unclear* or to a larger circle; the recording player's own position is coarse (the effects they apply and the casts aimed at them), so a fight recorded by one player gives few samples per cast and the fights merged from several uploads give the cleanest shapes; a shape is a bound on where hits landed, not the game's drawn telegraph, so a 120° cone may be a 90° warning plus players stepping in late, and a boss whose movement record lags its leap can still be drawn a step behind; the plain *Attack* (skill id 1600000) is kept per boss because its reach differs by boss. A labelled capture — **Mark this moment** as a warning appears on the ground — ties a measured shape to its telegraph and would settle the last point; the catalog is refreshed as recordings accumulate.

## A boss's adds and clones in the recordings, 9 November (0.2.394)

The 0.2.393 replay drew Ferocious Horn Nuakum's clone only where it struck a player, taking it for an add the game sends no position of. The two Ferocious Horn Den captures of 19 and 20 October say otherwise: the decoder reads every spawn, cast and position of the boss's summons, and the meter dropped them before they reached the log.

- **What the traffic holds.** In the 20 October run the clone (mob 2920604) spawns 220 times under 214 entity ids. Each lives about 1.1 s: it appears (`41 36`), casts 1802012 at once and again 1.1 s later, both aimed at itself, so each cast record places it (within a unit of its spawn), and it is gone; no movement record names it. Its 440 casts and 660 positions, the 52 casts and 147 positions of 2920601 (which moves: `2f 37`, `3c 37`, `1a 37`) and the 216 casts and 298 positions of Condensed Energy (2920605) were all decoded. The 19 October recording, three Nuakum fights, holds 1,360 clone casts from 674 spawns.
- **Why the logs held none.** The meter kept an NPC's casts only for catalog bosses, and positions only for bosses and the enemies the party had hit. The party hit no clone in these fights, and the clones struck it seldom (15 of the 213 in the 20 October fight), so that fight's log listed the 21 of Nuakum's summons that took part in a hit, with none of their casts and none of their positions. The three 19 October fights listed 13, 9 and 13, with no cast and three positions in all.
- **What 0.2.394 records.** An NPC that spawns within 100 m of a catalog boss being fought, or strikes the party or casts at it during the fight, is the boss's add or clone from then on. Its casts (with their aim and facing) and positions are kept like the boss's and exported in the boss's fights only; a fight without a boss lists none. Players, their summons and catalog bosses are never adds. In the October runs the clones spawned up to 70 m from Nuakum (a median of 26–29 m) and up to 56 m from Kromede's Desire, helpers such as 2920657, 2920735 and 2920739 at the boss itself, and the dungeons' other NPCs came into view 50–120 m away. A fight lists at most 2,000 entities, the a2log's limit, with the adds after everyone the party fought; past the a2log's 20,000 casts a fight, the bosses' casts are kept first, then those of the adds that struck the party.
- **After.** Replayed through 0.2.394, the 20 October Nuakum fight exports 706 casts and 558 positions of the boss's summons (213 clones, with 438 casts and 438 positions). The three 19 October fights export 733, 678 and 648 of the summons' casts, plus 153 and 183 of the helpers at the boss in the first two, and 601, 574 and 545 positions. Over both recordings the boss fights' NPC casts go from 1,668 to 6,889 and their movement rows from 43,738 to 49,610, and the exports grow by 2–4 %. The fights without a boss export what they did, except a two-second one that gained four positions of an add of the boss fight before it, which struck in it. The a2log validator, the log server's included, keeps all of it.
- **Their areas.** Log server 0.2.172 already measures the casts of a boss's other NPCs from their own positions (`aoe_motion.npc_cast_samples`), so the uploads of 0.2.394 give 1802012 and the other adds' skills their measured areas as they accumulate, with no server change. The review's **Boss casts** list counts the adds' skills by kind (the clones as one row, with how many cast) after the bosses' own, and keeps its casts in order to the bosses'; the website's review follows once the log server's pinned analyzer moves to 0.2.394.

The counts come from replaying each capture through the meter's decoder and session, before and after the change, and counting the decoded and exported rows by mob code.

## PvP in the public logs of 29 October to 9 November: an arena roster before its map, the team arenas, Upper Reshanta and mixed fights (0.2.395)

A user reported PvP missing from their fights, and team arena and battlefield matches missing from the PvP logs. The
public logs of the recording player and of their party members (Live Meter logs of 29 October to 9 November) show:

- **An arena match whose roster came before its map (fixed in 0.2.395).** A log of nine one-against-one matches of
  9 November: one match's roster came while the meter still held the map the player queued on (Altgard, 1110), and the
  match's first round was fought before the arena's map record (map 60) came. The engine kept the queueing map as the
  match's and took the arena's map record for leaving it, so the rest of the match lost its fighters (the opponent had no
  name or class), its rounds, kill credit and result, and its first round was typed open-world PvP in Altgard, carrying
  the match. The match now moves to the arena's map when that comes first after its roster (`engine._note_map`), a fight on
  either map inside the match's span is the match's (`session._arena_match`), and such a fight is typed Arena.
- **Team arenas.** Fights of a party of five against five on maps 60 and 61 (a party member's recording of 29 October) are
  typed Arena, but with no arena record: the team match's roster, rounds and result are still unseen (the one-against-one
  records are `19 e3`, `25 e3` and `28 e3`). The overlay's arena mode follows such a match by its map and its players. A
  recording with **Record TCP payloads** on through a team match would let its records be read.
- **Map 23 is Upper Reshanta (0.2.395).** Three party members' recordings of 4–7 November fought on map 23, entered from
  and left for the Abyss (map 20): long fights against Abyss NPCs (Abyss Swarm, Abyss Klaw, Chandala Drakan troopers and
  scouts, Undying Guard, Renegade Daeva, Makarah Krall) with players of the other faction now and then. A player named it
  Upper Reshanta, the Abyss's upper layer (staged as *Reshanta Surface* in `context.STAGED_ZONES`), so it is open world
  now (`engine.OBSERVED_OPEN_WORLD_MAPS`): its fights are typed open-world PvP or PvE named *Upper Reshanta*, where they
  were *Other PvP* and *PvE unverified*, and a stored log is re-typed as it is read (`context.enrich`). No battlefield
  fight was found in the public logs.
- **Mixed open-world fights (0.2.395).** A party's 380-second fight in the Abyss of 4 November, against mobs while players
  of the other faction dealt 98% of the damage the party took, was typed open-world PvE: a fight was PvE or PvP by your
  own hits, which went to mobs and players within seconds of each other (`MIXED_KIND_WINDOW_MS`). A player's rule now
  decides an open-world fight's kind (`session._open_world_kind`): one with a player's hit in it, either way, is PvP unless
  it struck a field or world boss (a catalog boss), whose fight is PvE, and one against mobs alone is PvE. Fights are cut
  as before, and only a fight's real players are its opponents. Log server 0.2.174 leaves the Abyss's fights against mobs
  alone out of its log lists.
- **Maps 510027, 510028 and 510033** are instanced PvE events (Drakan air raiders and their captain, Grandios and its
  spirits); one raider was taken for a player once, a fight typed *Other PvP* of 13 seconds.

## Heals over time and shields in the `05 38` records: the caster, and what each update took (9 November, 0.2.399)

A user reported that in PvP their party's own shields counted as the opponent's healing. In a public log of nine PvP
fights, eight of them Arena of Solitude matches (9 November, a Templar recording), 925 heal records on the Templar named an opponent as their
source, every one with a Templar skill (Nezekan's Shield, Poach, Guarding Seal and Doom Shield's effect 12070007); in
the third fight 121 records, 810,328 in all, named the Ranger, 108 of them at the instant of one of the Ranger's hits.
The review's opponent view had left them out of the opponent's healing since 0.2.397, crediting them to no one.

**What the records hold.** A heal over time and a shield each hold an HP pool, and both are reported in `05 38`
records: target, effect type (u8), actor, the effect's instance (a varint the decoder had skipped), the effect number
(u32: the skill times 100 plus the effect's index), an amount and, for an update, a varint more, then the skill that
applied it (u32). Type `09` applies the effect: its actor is the caster, its amount the whole pool or the shield's size.
Type `0b` updates it: its amount is what is left, the varint after it what this update took. A tick of a heal over time
names its caster; a shield's absorb names the attacker whose hit it took. Type `0a`, with what was left, ends a pool
(and is a damage over time's tick, of its own amount, for the damage-over-time skills). The `2b 38` effect records
seldom carry these instance numbers, so they name no caster here. Read from the 15, 20, 21 and 31 October captures with
raw TCP (28,705 updates; a census that skips the compressed bundles, which needs `lz4`, sees a tenth of them in the
21 October recording):

- **Each update's varint is what it took.** For one effect (target, instance and effect number), the amount before an
  update less its varint is the amount it leaves in 5,288 of 5,297 updates of three captures; each of the other nine
  differs by a whole number of its own takes, ticks the capture lost.
- **HP rises by what the ticks took**, in 1,854 reads of three captures with the target's HP read before and after and
  no damage between, and by their amounts in none. Light of Regeneration's 5,946 heals 396 a tick for 15 ticks and
  leaves 6. An application changes no HP (1,122 of 1,319 came with no HP record in their read), nor does an absorb
  (494 of 509 came with none: the shield took the hit).
- **Who cast it.** Of the 27,205 updates whose application was seen, 24,014 name the caster, every one of a heal over
  time's effect (19 effects: Light of Regeneration, Recuperation, Absolution, Warding Strike, Spirit's Benediction,
  potions and others), and 3,163 name another actor, every one of a shield's effect (13 effects: Guarding Seal, Poach's
  shield, Doom Shield, Nezekan's Shield, Grapple, Impeding Authority, the Chanter's Protection Circle, Prayer of
  Concentration, Yustiel's Power, Steel Barrier's shield, Siphon). No shield's effect names its caster. The other 28
  are another healer's ticks of Recuperation and Spirit's Benediction under an instance someone else applied, in the
  crowd at Watcher Kaira. One skill can hold both: Steel Barrier's effect 11 is a shield, its effect 14 ticks. Only 800
  of the 3,163 absorbs came in the same read as a hit by their actor on the target; in the Abyss crowd most came with
  no hit of their actor's decoded near them.
- **The stored log reads the same.** Each of its 925 records on the Templar is below the record before it of the same
  shield on the Templar: what was left after each hit. The opponents' shields absorbing the Templar's hits are 287 more
  records, the other way round, credited to the Templar: 1,551,474 in two fights against Templars and one against a
  Chanter, whose Protection Circle they are.

**What it did.** The meter counted each application as a heal of the whole pool and each update as a heal of what was
left, by the actor. A heal over time counted its pool, then what was left at each tick, about ten times what it healed;
a shield's absorbs counted what was left for the attacker. So in PvP your shields were the opponent's healing on you and
theirs your healing on them, and in PvE a shield's absorbs were the NPC's healing, which no review credits.

**Since 0.2.399** an update is the heal of what it took, credited to the caster its application named (`parser.PoolCasters`,
`parser._pool_update`), and an absorb is marked as one (`absorb` on the log's heal event: no HP restored). The application
is no heal. An update naming the caster is a tick, and its effect is then known to tick; one naming someone else is the
caster's absorb, unless its effect is known to tick and no hit of that actor's on the target came in the same read: then
another healer's tick, theirs. With no application seen, an update by an actor that struck the target in the same read,
or of a skill known to absorb (eight seeded from these captures, the rest learned from their first absorb) whose effect
is not known to tick, is an absorb with no caster; any other is its actor's tick. On the four captures that calls every
update of a shield's effect an absorb and every update of a heal over time's a tick of its own caster. Replayed: in the
arena capture the Templar's shields took 101,797 of the opponents' damage, which the meter had recorded as 930,063 of the
opponents' healing on the Templar; in the 20 October dungeon run the Cleric heals 2.6 million, not 9.2 million (Light of
Regeneration 665,116, not 7.1 million) and the Chanter 593,003, not 1.6 million.

**Stored logs** cannot be fixed: an absorb's record never named the shield's caster. A heal between the two sides of a
PvP fight is nobody's: the review leaves it out of both sides and says how many there were, and a log read by the app or a
0.2.399 log server drops them and keeps the count (`combat.healing.unattributed_heals`). Their heals over time read high
until 0.2.404, which rebuilds them into what each tick took when the log is read
([methodology](methodology.md#heals-over-time-in-older-logs-rebuilt-when-read-02404)).

*Doom Shield's phantom hit, left open here, is gone since 0.2.400: a hit's record names the shields that absorbed it,
and the decoder no longer reads them as hits ([next section](#a-hit-a-shield-absorbed-the-shields-its-record-names-9-november-02400)).*

**Still open.**
- *The healers' rates* ([methodology, 0.2.386](methodology.md#heal-amounts-from-the-recorded-heals-02386)) were measured from
  the older meters' heal records, where a heal over time's ticks counted what was left of it (Light of Regeneration's
  59.1 full-value applications a minute among them). *Re-measured in 0.2.401* from the same stored logs, each pool's
  records differenced into what its ticks took: Light of Regeneration 6.3, Recuperation 20.4, the instant heals and
  Benevolence unchanged ([methodology](methodology.md#heal-rates-from-what-the-heals-over-time-took-02401)). Since
  0.2.404 the stored logs themselves are repaired the same way when read
  ([methodology](methodology.md#heals-over-time-in-older-logs-rebuilt-when-read-02404)).
- *A pool's last tick when it divides evenly.* A heal over time whose pool is a whole number of its ticks (Absolution's
  1.5 % of maximum HP five times, a Life Potion's first pool of 2,095, five of 419) has no update that leaves nothing.
  In the four captures, the pools that reached their last tick that way ended as follows:
  - Recuperation: 199 of 289 with a type `0a` record carrying that tick, 2 s after the last update;
  - Light of Regeneration: 13 of 23;
  - Absolution: 19 of 25;
  - potions (148) and Warding Strike (18): never.

  On a party player below full HP, HP rose by exactly that `0a` in 11 of the 24 reads that show it, where it rises by
  an ordinary tick in 39 %. So the `0a` looks like the last tick. No decoder counts it as a heal: neither the old meters
  nor 0.2.399. A log of 0.2.399 or later and an older log rebuilt when read both leave it out, so Absolution's heal over
  time reads four of its five ticks. Whether a potion's last tick heals with no record is not known.
- Effect type `01` came twice in the arena capture, a Warding Strike with actor 0 and nothing after its amount; the
  decoder keeps reading it as a heal of its amount, as before. A team arena's records are unseen.

## A hit a shield absorbed: the shields its record names (9 November, 0.2.400)

The section above left open why a hit Doom Shield absorbed decoded as one more hit of 12,039. A hit's `04 38` record
names the shields that absorbed it, and the decoder read them as Multi-Hits. Read from the 15, 20, 21 and 31
October captures (raw TCP, with `lz4` for the compressed bundles):

- **Bit 0x40 of the switch.** The switch is the varint after a hit's target: its low four bits are the layout, bit 0x20
  says the record carries Multi-Hits (a count and each hit), and bit 0x40 that a shield absorbed the hit. After the hit's
  values and its Multi-Hits the record then names the shields: a count (one byte) and each one's effect number (u32, the
  skill times 100 plus the effect's index, as in the `05 38` records), before the two bytes that end a hit's record
  (`01 00`, `02 00`, `03 00` and the HP the hit drained). All 1,209 hits with the bit read directly (of layouts 4 and 6;
  more are read from inside other records) name one shield, 48 of them two or three, every one an effect the `05 38`
  records show absorbing, and end there: 1,195 with a first byte of 1 to 7, 14 of 8 to 39. None of the other 58,497
  names one. In the arena capture 286 of its 346 came in the same read as a named shield's absorb of the hit's whole
  damage.
- **What the decoder read.** With no Multi-Hits, it took the shields' count for a hit count and the first shield's
  leading bytes, as a varint, for a hit, kept when it fell in the Multi-Hit's range (50 up to the larger of 500,000 and
  the hit's damage). A hit smaller than that counted it on top; a larger one had it carved out of its damage as a
  Multi-Hit. The shields the hits name, and what their numbers read as:

  | Shield | Effect number | Read as |
  |---|---:|---:|
  | Doom Shield (Templar) | 1,207,000,711 | 12,039; with a second shield after it 21,240 |
  | Grapple (Templar) | 1,222,000,021 | 7,829 |
  | Guarding Seal (Templar) | 1,275,000,111 / 1,275,000,121 | 47 / 57 |
  | Poach's shield (Templar) | 1,213,004,021 | 1,260,661 |
  | Nezekan's Shield (Templar) | 1,232,000,021 / 031 / 041 | 21 / 31 / 41 |
  | Steel Barrier (Sorcerer) | 1,516,001,011 to 1,516,004,011 | 11,123 to 12,587 |
  | Siphon (Elementalist) | 1,606,003,011 | 67 |
  | Yustiel's Power (Cleric) | 1,742,001,011 | 115 |
  | Prayer of Concentration (Cleric) | 1,777,000,111 | 221,949,743 |
  | Impeding Authority (Chanter) | 1,824,000,011 / 1,824,001,011 / 1,824,003,011 | 11 / 1,523 / 2,499 |
  | Protection Circle (Chanter) | 1,873,000,211 / 1,873,000,311 | 19 / 119 |
  | Ambush Kick (Ranger), one hit in the Abyss | 1,412,002,711 | 14,743 |

- **Before and after.** Each capture replayed through 0.2.399 and 0.2.400 (the meter engine and session): every hit
  that changes names shields and loses what the decoder read of them, and no other hit or heal changes.

  | Capture | Hits counted too high | Damage no hit dealt | Multi-Hits carved out of a hit |
  |---|---|---:|---:|
  | 31 October, six arena matches by a Templar | 59: Doom Shield 54, Protection Circle 5 | 650,701 | 10 |
  | 20 October, a dungeon run with a Templar | 41: Doom Shield 36 (4 with a second shield), Yustiel's Power 5 | 470,783 | 31 |
  | 21 October, the Abyss | 71: Steel Barrier 28, Doom Shield 19, Protection Circle 11, Grapple 7, Yustiel's Power 2, Siphon 2, Impeding Authority 1, Ambush Kick 1 | 637,327 | 34 |
  | 15 October, a dungeon run | none | 0 | 3 |

  In the arena recording's review the Templar's damage taken drops by 14 to 35 % in five of the six matches (in the
  first from 513,367 to 332,782), and the Templar's damage on the Chanter by 595. In the 20 October run the party's
  damage taken drops in nine of the boss fights, by up to 44 %. The Abyss's are hits outside the party: its review does
  not change. 0.2.399's count of 49 was of pairs of a hit and Doom Shield's absorb of its damage in the same read; they
  are 47 hits (where a read holds two absorbs of the same amount, its hits count twice), and 7 more name Doom Shield
  with no absorb in their read.

**Since 0.2.400** the decoder's Multi-Hit parse stops where the shields begin (`parser.ABSORBED_BY`,
`parser._shields_at`): with no Multi-Hits the shields' count is no hit count, nor is it one after a value the decoder
skips, and no hit is read where they begin. A hit's damage is what it dealt; its Multi-Hits before the shields are read as
before. A log holds a hit's total only, so a log recorded before 0.2.400 keeps these hits as they were.

*The hits whose values began with two zeros, left open here, are read since 0.2.402: the field after a hit's modifiers
can take two bytes, and it is what the hit lost before it reached HP
([next section](#what-a-hit-took-off-hp-the-field-after-its-modifiers-9-november-02402)).*

*The rest of a hit a shield absorbed, also left open here, is read since 0.2.403: the strict walk reads the shields and
the record past them
([below](#the-rest-of-a-hit-a-shield-absorbed-the-strict-walk-reads-the-shields-9-november-02403)).*

## What a hit took off HP: the field after its modifiers (9 November, 0.2.402)

The section above left open 172 hits whose values began with two zeros, which the decoder read with the power scalar as
their damage. The zeros came from a field it read as one byte. Read from the 15, 20, 21 and 31 October captures:

- **The field.** In a layout-6 hit, the modifiers (one byte) are followed by a varint, then the direction (one byte),
  the hit's own effect number (u32), a u32 (1 in most hits), the power scalar and the hit's value. The decoder skipped
  ten bytes as if the varint were one, which lands on the u32's last byte: the one leading 0 it already read past. From
  128 on the varint takes two bytes, and the values began with a second 0. Of the 38,279 layout-6 hits read directly, it
  takes one byte in all 38,107 with one leading 0, and two in all 172 with two.
- **What it holds.** It is 0 unless the modifiers have bit 0x20 (the bit the decoder names Smite), and non-zero in 317
  hits. When no shield took the hit it is a fifth of the hit's value: 147 of the 151 two-byte ones at 0.200, the
  one-byte ones as near as rounding allows. The target's HP drops by the value less it. In 201 reads where a target's HP
  readings bracket only that read's hits (98 with a two-byte field, 103 with one byte), the drop equals the hits with the
  field taken off, and in none with the value whole; 109 more match neither. With a shield on the hit (25 hits) it is a
  smaller share, 0.05 to 0.18, which no HP reading can check.
- **What it did.** For the hits whose field took two bytes the decoder took the power scalar (10,000 for a monster,
  9,000 to 17,060 for a player) for the damage, and read the direction from the field's second byte: 120 of them came
  out from behind or from the front when the record said otherwise. A hit whose field took one byte counted its whole
  value, the field more than it took off HP.
- **Before and after.** Each capture replayed through 0.2.401 and 0.2.402: every hit that changes has bit 0x20 and a
  field. It drops to its value less the field (two bytes) or by the field (one byte), and nothing else changes.

  | Capture | Two-byte field: hits, damage removed | One-byte field: hits, damage removed | Directions corrected |
  |---|---:|---:|---:|
  | 31 October, six arena matches by a Templar | 21, 239,203 | 36, 2,349 | 17 |
  | 20 October, a dungeon run | 62, 441,312 | 8, 678 | 42 |
  | 21 October, the Abyss | 50, 573,904 | 106, 5,635 | 35 |
  | 15 October, a dungeon run | 40, 222,944 | none | 26 |

  In the arena recording's review the Templar's damage drops in five of the six matches, by up to 48 % (against the
  Ranger, 84,509 to 44,238), and their damage taken by up to 15 %. In the 20 October run the party's damage taken drops
  by 5 to 24 % in nine of the boss fights, its damage dealt not at all.

**Since 0.2.402** the decoder reads the field when the modifiers have bit 0x20 (`parser.LOST_BEFORE_HP`), reads the
direction and the values after it, and counts the hit's value less it. The hit's multi-hits stay as recorded, and the
main hit carries the loss. A log holds a hit's total only, so a log recorded before 0.2.402 keeps these hits as they were.

*What takes the fifth, left open here, is settled since 0.2.406: it is no loss but the target's Regeneration, which
gives back a fifth of what got past the target's shields, so the hit counts whole and the fifth is the target's heal
([below](#a-hit-regeneration-answered-the-fifth-is-the-hp-it-gave-back-10-november-02406)). Layouts 5 and 7 stay
open there.*

## The rest of a hit a shield absorbed: the strict walk reads the shields (9 November, 0.2.403)

0.2.400 left the shields to the fallback read of a hit's record, which stopped at them. Two things were lost. The
fallback drops the Multi-Hits under 50, and with switch bits 0x10 and 0x20 together it takes the Multi-Hits' count for
a field. And stopping at the shields, it never reached the record's end, where `03 00` and an amount carry the HP the hit
drained, as on any other hit.

**Since 0.2.403** the strict walk (`parser._hit_tail`) reads the shields after a hit's Multi-Hits and ends the record
after them (`parser._shields_end`), and the fallback, where it still reads a hit with them, goes on past them too.
Replayed through 0.2.402 and 0.2.403, every change is one of these, and no hit's total changes:

| Capture | Hits a shield absorbed that now carry their Multi-Hits | Drains read past the shields |
|---|---:|---|
| 31 October, six arena matches by a Templar | 68 | 10: 167 three times and 178 once (one skill, whose other hits drain 167 and 178 too), 1 HP six times |
| 21 October, the Abyss | 100 | 9: 152 once (its skill's other hits drain 152 and 192), 1 HP eight times |
| 20 and 15 October, the dungeon runs | none | none |

- **The Multi-Hits are what a Multi-Hit is**, a tenth of the hit ([methodology](methodology.md#multi-hit-from-the-recordings-02382)):
  147 of the 168 at 0.09 to 0.11 of their hit, 16 hits under 100 with a tenth rounded down to a whole HP, and 5 on hits
  whose total the decoder already took from their power scalar (the next item), whose totals stay as they were.
- **A drain of 1 HP** comes from a hit a shield took whole. Where the same skills hit with no shield they drain 26 to
  223, as if a drain were a share of the HP a hit takes, and at least 1. The HP feed cannot check a drain either way: the drains
  the decoder read before show in the attacker's HP in 7 of 331 windows between readings.

*A critical hit of 25 or less, left open here, counts its value since 0.2.405
([next section](#a-critical-hit-of-25-or-less-the-first-value-is-the-power-scalar-9-november-02405)).*

## A critical hit of 25 or less: the first value is the power scalar (9 November, 0.2.405)

The section above left open a rule of `parse_damage_packet`'s, `first_is_damage`: a critical layout-6 hit whose second
value was 25 or less had its first value taken for its damage, and its second value for the start of its multi-hits.
Read from the 15, 20, 21 and 31 October captures, the rule was never right:

- **The first value is the power scalar.** In all 298 such hits read directly, the first value is 10,000 to 17,250, the
  power scalars of the 933 hits that are not critical and have a value of 25 or less too, which the decoder reads as
  the small value (9,000 to 17,250). The small value is 1 in 141 of the 298.
- **The second is the hit.** Where a target's HP readings bracket the read, its HP drop equals the hits with the small
  value in 204 reads and with the decoded one in none. All 51 absorbs of a shield on these hits took the small value.
- **The fight's totals bear it out.** In the arena capture, a fighter's damage taken now comes to about the HP the feed
  shows them losing plus the healing they received, as it does for the fighters the rule never touched: the Templar in
  the match against the Assassin took 146,602 (104,143 lost, 46,391 healed), where 0.2.404 counted 476,029, and in the
  first match 18,939 (12,376 lost), where it counted 320,537.

**Since 0.2.405** the decoder reads a critical hit's values as any hit's: the power scalar, then the hit. Replayed
through 0.2.404 and 0.2.405, every change is such a hit, now counting its value with its power scalar recorded:

| Capture | Hits | Damage removed |
|---|---:|---:|
| 31 October, six arena matches by a Templar | 80 | 1,011,256 |
| 21 October, the Abyss | 235 (17 of them read from inside other records) | 3,206,076 |
| 20 and 15 October, the dungeon runs | none | 0 |

In the arena recording's review the Templar's damage taken drops in four of the six matches, by up to 94 % (the first
match, 320,537 to 18,939), and their damage dealt in the first by 43 %. One of the Abyss hits read from inside another
record is malformed past its own effect number (its u32 after it reads 4,065,329,277, where every hit read directly has 1 to 5): it
read 2,802 before and 3 now, and neither can be trusted. A log holds a hit's total only, so a log recorded before 0.2.405
keeps these hits as they were.

## A hit Regeneration answered: the fifth is the HP it gave back (10 November, 0.2.406)

The 0.2.402 section left open what takes a fifth off a hit before HP, why it takes less of a hit a shield is on, and
how layouts 5 and 7 carry it. Read from all fourteen archived captures with payloads (the four used so far and ten
more, of 10 to 23 October): 640 of the 82,712 layout-6 hits read directly have modifier bit 0x20, 523 with a field.

- **It is the target's Regeneration, which gives part of a hit back as HP.**
  - *The target's.* No hit on a monster has the bit (63,811 hits; the five that seemed to are on one entity that cast
    class skills too, a player). Monsters' hits on players have it 8.9 to 11.7 % of the time for every class but the
    Elementalist (1.4 %), and players' hits on players 1.9 to 6.6 %, as an attacker's Regeneration Penetration would
    make it.
  - *No reduction.* The modifiers carry the target's other procs as bits of their own, and each that reduces a hit
    reduces its value (the table below). A hit with bit 0x20 keeps its whole value, a median 1.00 of its attacker's
    plain hits of the skill, and carries the fifth beside it.
  - *Not Endurance.* The Templar's Ironclad Defense raises Endurance. Bit 0x10 is on 21 % of monsters' hits on Templars
    (17 % of players') and 0.9 to 10.1 % on the other classes; bit 0x20 on 8.9 % of monsters' hits on Templars.
  - *The client's text*, in metabot's glossary of it: Endurance "Reduces Damage by half"; Regeneration "Recovers a
    portion of Damage as HP", its chance raised by Life [Yustiel] and lowered by the attacker's Regeneration
    Penetration (Death [Triniel], Genus Insight's slot 4). The portion is not published; the captures give a fifth.
  - *No other record* carries it: the reads of 507 of the 523 hits with a fifth hold no heal on the target, those of
    the other 16 only other heals.
- **A fifth of what got past the shields.** The field is `value // 5` in all 473 hits no shield took part of, and
  `(value - what the hit's shields took) // 5` in 49 of the 50 that one did (the 50th shares its shield's absorbs in
  its read with another hit): a hit of 6,046 that Protection Circle took 1,056 of carries 998. Of the 117 hits with the
  bit and a field of 0, 68 were under 5 HP, and the shields took the other 49 whole (12 of them by absorbs their read
  shares with other hits). So the share the 0.2.402 section found on hits a shield was on, 0.05 to 0.18, is a fifth of
  a part. With a block or Endurance on the hit as well, the value is already halved and the fifth is of that: 49 of
  the 473 are such hits.
- **Layouts 5 and 7: none in the archive.** No `04 38` record framed directly in the fourteen captures has layout 5 or
  7 (81,945 have layout 4 and 83,199 layout 6). 261 records read as layout 5 or 7
  only when re-read from inside other records, none a hit (skill ids and damage types no hit has), and the decoder keeps
  none of them. The decoder's skips, 12 and 14 bytes where layouts 4 and 6 take 8 and 10 (from the upstream parser),
  say the layout's low bit adds four bytes: if so, layout 7 carries the modifiers and the field, and layout 5 neither,
  though the decoder reads modifiers and a direction for layout 5 too.

| Bit | The target's proc | Monsters' hits on players with it | Its value, of the same skill's plain hits |
|---|---|---|---|
| 0x01 | Shield block | Templar 31.9 %, Cleric 14.2 %, no other class | median 0.46 (93 hits) |
| 0x02 | Parry (`SpecialDamage.PARRY`) | Gladiator 22.8 %, Templar 21.7 %, Chanter 19.0 %, Cleric 8.9 % | median 0.45 (431) |
| 0x10 | Endurance | Templar 20.7 %, Assassin 10.1 %, the others 0.9 to 4.5 % | median 0.50 (208) |
| 0x40 | The block took all of it (only with 0x01 or 0x02; `SpecialDamage.FULL_BLOCK` since 0.2.408) | Templar 10.4 %, Cleric, Chanter, Gladiator 3 to 4 % | 1 HP in all 172 |
| 0x20 | Regeneration (`SpecialDamage.REGENERATION` since 0.2.408) | 8.9 to 11.7 %, the Elementalist 1.4 % | median 1.00 (171), the fifth beside it |

**Since 0.2.406** the hit counts its whole value, and what Regeneration gave back is the target's heal on itself
(`parser.REGENERATION`; `lookup.REGENERATION_SKILL`, a code of the meter's own named *Regeneration*, since no skill of
the game's casts it), as a shield's absorb is its caster's beside the whole hit. A hit read from inside another record
brings its heal with it, and the review's effective healing counts the heal in full: it gives back part of what the
same read's hit took, whatever the reading before showed. The target's HP drop is as before. Where its readings bracket
a read with such a heal, the drop equals the read's hits less its heals, Regeneration's included, in 311 reads, and in
none the hits less the other heals or the hits alone (54 have something else in between). Replayed through 0.2.405 and
0.2.406, every change is such a hit, now counting its fifth, and its target's heal of the fifth:

| Capture | Hits counted whole | Damage restored, and the targets' Regeneration healing |
|---|---:|---:|
| 31 October, six arena matches by a Templar | 57 | 7,592 |
| 23 October, the Abyss | 4 | 1,481 |
| 21 October, the Abyss | 156 (6 read from inside other records) | 25,660 |
| 20 October, a dungeon run | 70 | 44,090 |
| 19 October, two hours on three characters | 110 | 68,684 |
| 15 October, a dungeon run | 40 | 39,761 |
| 12 October, Vakron | 5 | 6,079 |
| 11 October, Transcendent Bakarma | 3 | 2,170 |
| 11 October, no party fight decoded | 84 | 8,462 |
| the other five captures | none | 0 |

A log holds a hit's total only, so a log recorded before 0.2.406 keeps these hits as they were (since 0.2.402 less the
fifth), with no Regeneration.

**Still open.**
- *Layouts 5 and 7*, as above: a recording with such a hit would settle them.
- *Hits with no position.* Every proc bit, the attacker's Perfect and Double included, is about three to six times as
  common on hits whose direction byte is 0 as on hits from the front or behind: bit 0x20 on 25 % of those on players
  against 4.4 %, Perfect on 60 % of those on monsters against 14 %. Why is not known.
*The decoder's names for bits 0x20 and 0x40 (Smite and Power Shard), left here, are fixed since 0.2.408
([below](#the-decoders-names-for-bits-0x20-and-0x40-10-november-02408)).*

*The shield blocks and Endurance, left uncounted here, are read and counted since 0.2.407
([next section](#shield-blocks-and-endurance-read-and-counted-10-november-02407)).*

## Shield blocks and Endurance, read and counted (10 November, 0.2.407)

The section above found the target's shield block (modifier bit 0x01) and Endurance (bit 0x10) among a hit's bits,
each about half the hit, and left them uncounted. The meter read the parry (0x02) alone, so a Templar's or a Cleric's
shield blocks were missing from the hits they turned, and Endurance was not read at all.

**Since 0.2.407** the decoder reads both (`parser.SHIELD_BLOCK`, `parser.ENDURANCE`; `SpecialDamage.SHIELD_BLOCK`,
`SpecialDamage.ENDURANCE`), and the meter counts them where it counts parries:

- a skill's stats (`SkillStats.shield_blocks` and `.endurance`, exported as `shieldBlock` and `endurance` beside
  `parry`);
- the share of a player's hits a target turned so (`shield_block` and `endurance` beside `parry` in the live view's
  row);
- the hits a player took (`incoming.shield_blocks` and `incoming.endurance` beside `incoming.parries`), which the
  overlay's player panel and the live meter's Defense panel show.

The candidate marks no longer offer such a hit as unexplained mitigation, nor measure a skill's usual hit with it. No
damage changes: a hit's value is already the cut one. The block model's note that the game records a shield block as a
parry (`model.damage.block_chance`) is corrected; the model still rolls Block once. Replayed through 0.2.406 and
0.2.407, every change is a hit gaining one of the two flags where its record has the bit:

| Capture | Shield blocks | Endurance |
|---|---:|---:|
| 31 October, six arena matches by a Templar | 51 (45 on the Templar) | 220 (216 on the Templar) |
| 23 October, the Abyss | 15 | 17 |
| 21 October, the Abyss | 199 | 184 |
| 20 October, a dungeon run | 116 (115 on its Templar) | 106 |
| 19 October, two hours on three characters | 60 | 48 |
| 19 October, a Templar for a minute | 1 | 0 |
| 15 October, a dungeon run | 6 | 17 |
| 12 October, Vakron | 0 | 2 |
| 11 October, Transcendent Bakarma | 1 | 0 |
| 11 October, no party fight decoded | 7 | 53 |
| 10 October, Krao Cave | 0 | 2 |
| the other three captures | 0 | 0 |

In the arena recording the Templar took 1,368 hits: the meter counted the 40 they parried, and now also the 45 they
blocked with their shield and the 216 their Endurance halved. No directly read hit on a monster has either bit. Two
hits on an NPC in the 21 October recording, read from inside other records, do, with modifier bytes that look misread:
one carries both Double and Perfect, which never stack.

## The decoder's names for bits 0x20 and 0x40 (10 November, 0.2.408)

The decoder named two of a hit's modifier bits, from the upstream parser, for what they are not: bit 0x20 Smite and
bit 0x40 Power Shard. Read from the fourteen captures ([the table above](#a-hit-regeneration-answered-the-fifth-is-the-hp-it-gave-back-10-november-02406)):

- **Bit 0x20 is the target's Regeneration**, which gives back a fifth of what got past the shields, carried after the
  modifiers. Double, bit 0x08, is the Smite: a median 1.99 of the same skill's plain hits, the ×2 the methodology
  models.
- **Bit 0x40 is a block that took the whole hit.** All 172 hits read directly with it come with a parry (0x02) or a
  shield block (0x01), count 1 HP, and none came from behind.

**Since 0.2.408** they are `SpecialDamage.REGENERATION` and `SpecialDamage.FULL_BLOCK` (`parser.REGENERATION`,
`parser.FULL_BLOCK`). Neither reaches a log or the review, so no number changes. Replayed through 0.2.407 and 0.2.408,
every read of the fourteen captures is the same but for the two names: 647 hits' Regeneration and 175 hits' full
block. The bit the 17 October section took for a Power Shard's is this one, so no record the meter reads marks a Power
Shard. The planner's reason for leaving Power Shard Damage Bonus unscored says so now, where it said no recorded hit
had used one. The archive's reference scripts that count hit flags (`scripts/genusvid/hitflags.py` and
`summarize_flags.py`, `scripts/positions/posflags.py`) use the old names.
