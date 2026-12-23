# Aion 2 Calc user guide

[Back to the project](../README.md) · [Install and update](install.md) · [App guide](app.md)

Detailed usage and limitations for the current application. Version-by-version changes belong in [Releases](https://github.com/sam-t-anderson/Aion-2-tools/releases).

## Skill specialties

**Optimize PvE build → Skills** shows recommended specialty numbers, descriptions and effect unlock levels. **Gear & Advice → Skill specialties** shows recommendations for your imported equipped build, all effect requirements and the next unlock, even without combat logs. Effective levels include training, Daevanion and gear. Stigma effects activate automatically. The official profile does not disclose selected specialties, so these are recommendations rather than confirmed current choices. An effect marked *either* (0.2.368) adds nothing to the simulated damage (a shield, a resource, range): it only fills the slot, and the choice is yours. Recalculate after changing gear or points. New saved advice retains its specialty snapshot; older snapshots require recalculation for this panel.

## Reporting a shared combat log

Open a shared log in Combat Logs, the website, or its server link and expand **Report this shared log**. Choose a reason, describe the concern, and keep the receipt. Reports are private requests for human review; they do not automatically hide logs or establish wrongdoing. Do not include credentials or unnecessary personal details.

If your upload is quarantined, **My uploads → Refresh** shows the moderator's reason. Shared links and visibility changes pause; your original credential still allows desktop review and deletion. A released upload stays private until you publish it again. To dispute it, open **Appeal this hold** under the upload, explain in a few sentences and send it; you can appeal each hold once, and the decision and the moderator's note appear there after the next **Refresh**. A character name does not prove ownership of a log or character. Reporting requires a server with report support.

## Npcap installation on Windows

Choose **Install Npcap** in Live Meter to download the current official installer. Windows asks for administrator approval through its normal UAC prompt; approve it to run the installer. Cancelling or denying approval leaves Npcap uninstalled and the app explains how to retry. Npcap is installed separately, not bundled.

Checking installation reads the registered Npcap service and does not elevate the application. An installed driver does not guarantee capture access: if Npcap was installed with administrator-only access, capture may require administrator permissions. If registration cannot be read, the app reports an unknown state instead of asking you to reinstall blindly.

## My uploads and privacy

Open **Combat Logs → My uploads** on desktop or **Logs → My uploads** on the website. New desktop uploads automatically save a separate private credential. Click **Refresh** to check the original server, then change visibility, rotate a private link, or delete the uploaded copy. Your local combat file remains after server deletion.

Uploads are **public** by default (since 0.2.323), so your fights appear in the community logs and count in the rankings: the Stop, quit, per-fight and before-delete uploads, the live rank refresh and the **Upload** button all use the visibility chosen in **Settings → Log server**. Installs that still had the old default, unlisted, were switched to public once, with a message in the app; a visibility chosen after that, or **Private**, is kept.

- **Public:** listed; eligible samples contribute to community comparisons.
- **Unlisted:** anyone with the link can view; not listed or ranked publicly. Legacy anonymous calibration may contribute.
- **Private:** requires its secret view link or owner credential; excluded from public comparisons and calibration. Rotating the link revokes the previous private view link. Changing back to Private creates a new link.

Use **Export private credentials** and **Import private backup** to move management access between desktop, browsers and devices. Keep the backup private: it permits viewing private logs, privacy changes and deletion. Credentials are outside public a2log exports. Desktop stores them with your user data; website storage belongs to that browser and site. Desktop management requires selecting the upload's original share server in Settings. Importing credentials does not contact a server until you use its controls.

Older uploads can be recovered with the server address, upload ID and original delete token (the `token` in the original delete URL). A shared upload key, character name or view link cannot recover management access. If the original credential is lost, it cannot be recovered by the app. Upload ownership does not verify ownership of any recorded character. Making a log private or deleting it cannot recall previously downloaded copies or old cached responses.

## Encounter insights

In combat review, enable **Encounter insights** to see healer → recipient totals, observed ability effects and the first 20 effects per player/pet. Player and pet filters apply; pets keep their source labels. These are recorded effects, not casts or a recommended rotation. Healing totals do not establish effective healing or overheal.

Imported buff windows show merged, encounter-clipped duration and uptime; live buff coverage and buff casters remain unavailable. Boss HP milestones show the first observed sample at or below 75%, 50%, 25% and zero when boss identity and maximum HP are recorded. They do not infer named mechanics or exact transitions. Late captures may show several thresholds simultaneously.

Each section retains up to 100 rows per encounter, with omissions and missing healing attribution shown. Filters apply after those limits. Use Events for retained underlying effects. Older local files gain insights when reopened with the updated application; shared archives require an updated sharing server.

## Abilities and skills

Below the players, **Abilities and skills** has four tabs (0.2.357), opening on the first:
- **Ability contribution**: the 20 largest player and ability totals of the chosen measure (damage done, damage taken or healing) as bars, at the page's own text size.
- **Abilities**: every ability with its effects, amount, share, per second, average, minimum and maximum.
- **Skills**: each player's casts per skill, the average gap, the cooldown the game sent, cooldown usage, cast time and first and last cast (fights recorded since 0.2.306).
- **Cast timeline**: each player's skill presses across the fight.

**Hide** closes the section. The Player filter above applies to every tab.

## Casts, buffs and break gauge

Fights the live meter records from 0.2.306 also carry each skill cast, buff and debuff, chain window and break-gauge reading, and from 0.2.307 your MP and the bosses' casts. Below the tables, **Casts, buffs and break gauge** has six tabs: **Rotation** (casts per minute, procs, dodges, chain follow rate and your MP; each skill's casts and the cast timeline are under *Abilities and skills*), **Buffs & debuffs** (uptime and who gave each), **Crowd control** (what your party landed, by state, and how long it held; in PvP also what opponents landed on your party), **Break gauge** (each player's share of the gauge drained, the breaks and the damage dealt during them), **Boss casts** (what each boss cast, when and at whom) and **Buff contribution** (an estimated buff-adjusted DPS and rDPS split: what other players' buffs added to each player and what each player's buffs added to others; never used for rankings or parses). Encounter insights add effective healing and overheal for instant heals on players. [The app guide](app.md#casts-buffs-and-break-gauge) explains each column and its limits.

## Death recaps and character trends

Choose **Death recaps** in combat review to see recorded incoming damage, received healing and HP samples in the ten seconds before an explicit player death marker. Open a recap for relative event times and sources. The last incoming hit is an observation, not a confirmed killing blow. Equal timestamps do not establish event order; missing recipients, HP or death markers remain unavailable. Pet deaths are separate from owner deaths.

Recaps use the selected encounter's history and include every recorded incoming source regardless of enemy/graph filters. Split boundaries or a previous death can shorten the window. Sessions show up to 200 recaps, with the last 200 effects and HP samples per window; omitted counts are shown and window totals include omitted effects. No defensive, mitigation, avoidable-damage or cause-of-death conclusions are invented.

In **Combat Logs → Personal records**, search a character by server and name or database ID to open **Character consistency and trends**. Desktop and Pages show matched completed-boss public recordings, rate history, median/range, population standard deviation, median absolute deviation and relative variation. Variation requires five recordings; recent-five versus preceding-five medians require ten. Dataset caps suppress variation/trend claims. History is ordered by upload receipt, not verified fight time.

Only eligible public completed-boss captures enter these trends; private/unlisted logs and unranked wipes/partial captures are excluded. Rates match boss, class, category, build, difficulty, party size and instance. Gear, teammates and fight length can still differ, so a rate change does not prove improved play. Healing effects are not verified effective healing; damage taken is descriptive. Missing death markers never establish a deathless run.

## Matched comparisons and percentiles

Combat review shows **Current standings (same build)** and **At upload (reconstructed)**. Player comparisons match boss, class, category, build, difficulty, observed party size and instance. Community browsing and Pages leaderboards include party-size filters; ranks apply within the matching cohort. Class summaries and personal bests also separate party sizes and instances.

Percentiles require at least 10 eligible public samples and five distinct characters, or five distinct parties for run speed. Smaller samples retain descriptive ranks and distributions with coverage warnings; capped datasets and unknown party/instance metadata have no formal percentile. Ties share a midrank percentile. Local/private comparisons are labeled provisional and never enter public samples. Healing depends on demand, and damage taken is not a better-performance score.

Historical standings are reconstructed from currently public retained uploads received by the viewed log's upload time. Deletions, visibility changes and policy updates can change that reconstruction. Current standings use the log's build; they never silently compare it with a newer build. Upload-time gear is not proof of encounter-time equipment, so gear-adjusted comparisons remain unavailable. These are community samples, not the entire game population.

## Run timing and boss progression

Desktop, Pages and shared logs show each run's recorded span, combined encounter intervals and gaps between fights. The boss tables show recorded attempts, kills, observed wipes, unknown outcomes, first recorded clear, best observed wipe HP and recovery time. Unresolved manual chunks of the same boss actor count as one recorded attempt.

Public **Completed-run speed** compares eligible elapsed times within the same instance, boss route, build, difficulty and party size. Each row names the run's bosses in order, its encounter type and difficulty, and its rank among those runs ("1 of 3"). Entry-to-final-boss timing requires capture to observe an open-world-to-instance transition and configured final-boss death, with a complete stable identified party and capture evidence. Starting inside an instance or finishing manually does not qualify. Missing deaths do not imply a wipe; missing HP is unavailable. These are community recordings, not official or authenticated game results. Encounter time measures recorded intervals, not action uptime. The Server standing of a run compares it with runs that included a player from the party's verified home world. When the party comes from several worlds, that is the recording player's world, and the standing says so.

## Multiple runs in one capture

Capture can stay running across encounters and runs. **Finish run** closes the current run; the next damage starts another without clearing earlier fights. Map or dungeon-ID changes separate runs and label their completion as unverified. Desktop and Pages review have a **Run** selector; a single uploaded a2log retains the run boundaries and all included encounter splits.

For automatic final-boss completion, open **Advanced capture**, enter verified final-boss NPC type IDs before Start and leave **Finish on configured final-boss death** enabled. Completion requires a recorded death of that boss, recorded damage against it and a matching dungeon ID. The bundled NPC tables identify bosses but do not identify which boss is final; no final-boss rule is guessed from NPC ordering. PvP arenas/battlegrounds currently use **Finish run** or map/instance transitions until match-end packets are verified.

Known open-world maps receive separate PvE/PvP open-world categories; unresolved sources use **PvE · Unverified source** or **PvP · Unverified / other** unless you supply a category. Damage involving an identified opponent outside Self/Party scope is grouped separately as PvP; unknown actors are never assumed to be opponents. Arenas are recognised by map; no battlefield map is identified yet. Long captures roll over into saved archive parts before retained-history limits are reached. See [Long live sessions](#long-live-sessions) for storage boundaries and per-file limits.

## Recovered advice

Saved Results restores the same interactive Gear & Advice panels from legacy `advice.json` files, including previously recovered text entries. Reports with only an `ADVICE.md` file remain readable as text because they lack the structured data needed for equipment and other controls. No advice calculation is rerun during recovery.

## Character builds in combat logs

Click a character name in a combat log to view their saved official equipment, skills, stigmas and other available build details. This includes identified PvP opponents on desktop and GitHub Pages. Uploaded logs request fresh public profiles from the official character service; completed snapshots stay with that historical log.

The profile shows when the upload arrived and when the lookup completed. It represents gear reported around upload time, which may differ from gear used in the encounter. Missing names/server identity, ambiguous matches and unavailable official responses are shown explicitly. Older logs have no historical snapshot. Desktop can fetch a clearly labelled current profile preview without replacing the historical build.

## Example: Sorcerer, level 45 global

The optimized Sorcerer build (boss DPS 21,722 on median launch gear, 31,547 on upgrade gear), with its
arcana, stigmas, priority list, macro, stat priority, build card and Daevanion boards, is in
[`example/sorcerer_l45_global`](../example/sorcerer_l45_global/README.md).

## Install

**Players:** download the app from the
[Releases page](https://github.com/sam-t-anderson/Aion-2-tools/releases/latest). On Windows, run
`aion2calc-setup-<version>.exe` and start **Aion 2 Calc** from the Start menu; portable builds for
Windows and Linux are there too. No Python and no command line needed. The app follows your
computer's light or dark mode. Details and updating: [`docs/install.md`](install.md).

| Dark | Light |
|---|---|
| ![Dark theme](screenshots/app_dark.png) | ![Light theme](screenshots/app_light.png) |

## The app

* **Build Planner**: each optimized build is laid out like the in-game windows (skills with numbered spec
  chips, stigma, Daevanion boards, equipment, arcana, titles and wings, macro). Below each window is
  a "stats from this system" summary, a copy-as-text button, and a slot to pin your own in-game
  screenshot next to it.
* **My Character**: import any character from the official AION 2 site. You get its gear, rolls,
  manastones, arcana skill rolls, Daevanion and skill levels, a DPS score as it is, and one click to
  optimize it with the same gear and points.
* **Combat Logs**: paste an [AbyssLogs](https://abysslogs.com) share link (or an A2DIL link, or a
  JSON/CSV file) for an AionFlex-style breakdown: per-skill share, casts, crit/double/perfect
  rates, cooldown use, timeline, buffs, idle time. It compares the log with the optimal rotation and
  specializations for that build and with top-player logs. Every log is also saved as a file in the
  logs folder.
* **Gear & Advice**: what to wear from your inventory, goal gear per slot and an upgrade path,
  arcana (variant, skill options to chase, keep or replace), titles (per slot, and which to collect),
  pantheon (deity stats by value),
  genus insight (which lines to reroll, which genus to level) and what your fights show, all ranked
  by simulated DPS gain, shown as game-style windows with the game's icons. Fights you import are
  matched to the gear you wore and calibrate the model
  ([details](planner.md)). On Windows, your Genus Insight lines and the titles you own can be read
  from the game's screen instead of typed ([how](app.md#reading-genus-insight-and-titles-from-the-game)).
* **Live Meter**: capture the game connection with the included A2Tools packet engine. It starts in
  **Live Capture** mode with the built-in encoder, automatic interface and game-host detection, and
  port `50349`. Windows users can choose **Download and install Npcap** in setup or approve the
  prompt when starting Live Capture; the app fetches the current official installer, which must be
  installed in WinPcap-compatible mode. Save a fight to Combat Logs, export its open `a2log` JSON,
  upload it through the configured log server, take a screenshot, or open the transparent overlay.
  The overlay stays above and follows the Aion 2 game window when it is available.
* **Raid planner**: plan a boss fight on a visual map. Drop player, enemy, marker and AoE tokens,
  then scrub a **timelapse** slider and drag each token to where it should be at that moment — the
  planner fills in the movement in between. Lay out **party buffs** on the timeline, overlay a saved
  combat log to compare the plan with the real run, and save, export or share plans as a code.
* **Share**: upload any saved fight to a log server in the open a2log format and get a link anyone
  can open.
* **Database**: updates itself on every launch from the live sources. New items, skills or classes
  need no code changes.
* **Settings**: light, dark or follow-the-computer theme, the data folder, the log server for
  sharing, updates.

Everything the app saves (game database, synced data, combat logs, your optimizations) goes in one
folder: `%LOCALAPPDATA%\aion2calc` on Windows (`C:\Users\<you>\AppData\Local\aion2calc`), or
`~/.aion2calc` on Linux. Combat logs are in its `logs` subfolder.

Details: [`docs/app.md`](app.md).

### Live Capture, overlays and optimized presets

Windows setup selects **Download and install Npcap for Live Capture** by default. It downloads the current official installer separately; finish Npcap setup with **WinPcap API-compatible Mode** selected, then restart Aion 2 Calc. Scapy and LZ4 are included in desktop packages. Source installations need the dependencies in `pyproject.toml`; the native Windows overlay additionally requires pywebview and WebView2. Linux requires libpcap and capture permissions. The app offers capture setup when needed.

**Live Meter → Live Capture → Start** uses the built-in decoder, all available adapters in **Auto**, host **any**, and automatic game-port detection. Enter combat to establish a recognized game flow. Packet and event counters distinguish adapter/permission problems from unrecognized protocol traffic. Disable detection to use a known fixed port (initial value `50349`). Stop cancels recording and retains the last result for export; Quit closes capture and the overlay. Custom decoders are trusted Python `.py` imports whose code executes when capture starts.

**On a low-spec PC** (a Windows 10 laptop, an older processor or graphics card), turn on **Settings → App & data → Performance mode**. The meter, the overlay and the app keep every reading and update it less often: the live reading once a second, the overlay polling every second and holding still in between (no live-ticking numbers, FPS readout or moving effects), and the app's pages without animation. See [the app guide](app.md#settings).

The overlay can open with the app (Settings → Overlay → "Open the overlay when the app starts", on by default) so it's ready at launch, or only when you start the meter ("Show overlay when starting the live meter") — both are independent.

Two overlay readouts are off by default: a **strip of your skills on cooldown**, counting down from the cooldown the game sent with each cast (your cooldown reduction included; choose the shortest cooldown shown, the number of icons and whether it sits below the meter or above the player rows), and the current target's **break gauge** on the boss card. See [the app guide](app.md#skill-cooldowns-and-the-break-gauge).

**Arena mode** (the overlay's Options, on by default) changes the overlay in the Arena of Solitude, the Arena of Cooperation and a battlefield. It shows your DPS, damage taken and HPS at once, with a card on top: your opponent's in a one-against-one match, your current target's in a team match. The card gives their name, server and faction, HP, class and level, their arena rating from the game's arena roster, and their combat power. The game gives the combat power and gear score of your own party only, so an opponent's combat power is looked up once on the official character service by name and server, in the background; a name two characters share on a server gets none, and an opponent's gear score stays unknown. Pick the layout in Options: **Compact** (one row per fighter with the three side by side, the default), **Stacked** (a section for each) or **Versus** (you against the opponent, each metric a tug-of-war bar). In a team match your three come first, then the party in the metric the overlay's chip picks; **All 3 for party** (off by default) gives every party member the three. The fight clock names the match and, one against one, the rounds won and lost. The arenas are known by their maps (the Fire Temple Arena and the Impetusium Arena) and the game's arena records; no battlefield's map is known yet, so PvP on an instanced map that is neither an arena nor a dungeon counts as a battlefield. **Player cards window** (off by default) opens a second overlay window with a card for every player of the match, allies then enemies: server, combat power, gear score, arena rating, HP and the damage they have dealt, dead players faded, as a **List** or a **Grid**. Its Hide closes that window alone.

The **Hidden Cube radar** (Settings → Overlay, Windows, off by default) shows on the overlay where a Hidden Cube is around you and how near, from the jingle it plays. Teach it in samples, with the game's 3D audio on: **Ctrl+1** where no cube can be heard (in a few places), **Ctrl+2** facing a cube (beside it, then farther off), **Ctrl+3** with your back to it, so it can tell ahead from behind, and **Ctrl+4** for a sound it takes for a cube, such as an Empyrean Trace feather. Until it can tell ahead from behind it shows both places the cube can be. It listens to what Windows plays, in memory, and records and uploads nothing. See [the app guide](app.md#hidden-cube-radar).

**Streaming to Discord or OBS.** Settings → Overlay → **Streaming (OBS / Discord)** gives the overlay's browser-source URL (`http://127.0.0.1:<port>/overlay`) with a copy button. Add it as an **OBS/Streamlabs Browser Source** — it renders transparent — composite it over your game scene, and stream that scene to Discord so the overlay appears on stream. To use Discord **Go Live** on its own, share your **whole screen** rather than just the game window, so the always-on-top overlay is captured. A game-window-only share will not include the overlay: it is a separate always-on-top window, not part of the game's rendered frame, so a per-window capture never contains it (the same reason most meter overlays don't appear in window captures). The app deliberately does not inject into the game process to force the overlay into a window capture, because injecting into an online game client risks an anti-cheat ban. The single overlay attaches to the AION 2 process on Windows, preserves its dragged offset, and remains available while waiting for the game. Tabs and the opacity slider are interactive; controls do not initiate dragging. Exclusive fullscreen behavior depends on the game and Windows compositor. The header buttons are **Lock** (freeze for a screenshot; the overlay then neither moves nor updates until you press it again), **New** (start a fresh encounter — the next combat event begins a new split, the same as **Split now** in the app, so you can reset between pulls without alt-tabbing), **Copy** (copy the current view as text) and **Hide**.

### Overlay look and look presets

**Settings → Overlay → Player bar colors** (0.2.566) sets the color of each class's bar. **Overlay layout** and **Overlay colors & fonts** control the rest of the overlay's appearance: rank numbers before each name (with the top three places tinted gold/silver/bronze), compact rows (per-second rate only), a class-colour swatch before each name, class-coloured names, zebra striping, a flat or gradient bar fill with optional rounded corners, a crisp text outline, a slow colour-cycle, and **Highlight my own row** (an accent bar on your own row, matched to your re-acquired identity so it follows you across teleports and instance changes). The **You:** line shows your live standing on the current metric (for example `You: Nyx · #2 of 8`). With **Live-ticking DPS numbers** on, the bar fills also ease smoothly between polls instead of snapping. **Show a live DPS/HPS graph** adds a sparkline of the party total over the current fight (following the active metric tab, labelled with the current and peak value and reset when a new fight starts); every point is a real reading taken each refresh, so nothing is interpolated or invented. With that graph enabled, clicking a player's row (which shows their per-skill breakdown) also adds a small sparkline of **that player's** DPS trend over the fight, above their skills. All of these ride the settings backup.

**A player's details, the background and row effects.** Click a player's name on the overlay (or focus it and press Enter) to open their panel under the rows: total damage, DPS, contribution, combat time, hits and the parry, crit, front, back, perfect and double shares as tiles, their top skills with an icon and a bar each, and the buffs on them with each one's uptime, applications and whether they cast it themselves. The close button or a second click puts it away; a click anywhere on the row opens the same panel (0.2.368). **Background** (Settings → Overlay layout) chooses what carries the dark card: the whole card, the top portion only (header, metric pills, boss panel, Odyle lines) or none, the rows keeping a pill of their own. **My row's effect** and **Top row's effect** add an animated effect (a gold frame and diamond, a rainbow name, ember, frost, aether or starlight) to your own row and the top row; they are free for everyone and hold still in performance mode or with reduced motion. See [the app guide](app.md#a-players-details-the-background-and-row-effects).

**Settings → Overlay look presets** saves a whole look you can reapply or share. Starter presets include Default, High contrast, Neon, Minimal, Midnight blue, Ember, Aurora, Sunset, the accent-matched looks **Crimson**, **Emerald**, **Azure**, **Amethyst** and **Rose** (each matching the app accent of the same name), and the showcase looks **Streamer**, **Tournament** and **Compact raid** (which wire up rank numbers, swatches, striping and highlight-my-row together). **Save current look as…** stores your own; **Copy share code** turns a preset into a short code to send a friend, and **Paste a shared code** saves one they sent you. Only overlay look settings travel in a preset or code — never your log server, upload key, background image or any personal data — and imported presets and codes are re-validated before they are saved.

**Skills hotbar** shows suggested bindings. **Macro & rotation** shows numbered macro steps with matching keys and 10 ms delays. Charged skills are manual: hold their own key and release after charging. The optimizer fills all legally reachable skill-point allocations; points can remain only when no further purchasable level fits.

After optimization, eligible anonymous builds can improve the class presets used by the Build Planner. Updated presets are cached for offline use. Character identity and private equipment are not submitted with these build suggestions.

A new version downloads quietly while the app runs (0.2.353); no window pops up:
- A small bar at the bottom left shows the download's progress, then **Update ready: version X** with **Update now** and **Update when the app closes**.
- **Update now** closes the app and opens the installer, as before.
- **Update when the app closes** is ticked unless you untick it. With it ticked, closing the app (Quit, the tray's Quit or the window) installs the update quietly, and the app does not start again until you open it. Untick it to wait for **Update now** instead.
- A version released while the app runs replaces the waiting one, so the newest version is what installs, never the versions in between.
- The native window (0.2.493) shows the same bar at its bottom left, and names a newer version in its header when nothing downloads it (a copy run from source, the background download turned off, or a download that failed), as the web page's header does (under the language choice until 0.2.494).

The same two choices are in Settings → App & data → **Updates**: **download new versions in the background** (on by default; off, the header only names a newer version) and **install a downloaded update when the app closes**. Settings → **Version** has **Update now** and **Check now**.

**Update now** without a downloaded update fetches the newest release first (several versions behind, it goes straight to the newest), then validates the installer, starts a detached helper, closes the app and opens the installer after the process exits. Updates preserve user data. If the helper fails, its log is in the data folder's `updates` directory. Linux and portable archives are staged for manual replacement.

After an update, **What's new** opens once over the first page with the new version's release notes (and those of any versions skipped). Close it and it does not come back. Settings → App & data → **Patch notes** opens this version's notes again and links to every version's notes on GitHub.

### Raid plan publishing and playback

In **Raid Planner**, choose **Visibility** beside **Publish plan**: **Public** lists the plan in Browse plans; **Unlisted** shares it only by link; **Private** requires the secret link. The desktop uses the server and upload key from Settings. Publishing saves an owner credential on this device. **Update published plan** changes the same link; **Publish new copy** creates a separate plan. Keep a **Private ownership backup** to edit from another device. Import that backup through Import file. A revision conflict requires Refresh published plan before trying again; export local edits first. Clearing browser data without a backup loses editing access.

Combat logs recorded since 0.2.350 hold where the party, their pets and the bosses were during each fight. The review's **Recorded movement replay** plays them from above, north up, with **Play/Pause**, **Rewind**, a **Speed** choice and a scrub bar:
- **Speed (0.2.393).** 1× plays the fight in real seconds; choose 0.25×, 0.5×, 2×, 4× or 8× to slow it down or speed it up. The choice is remembered on this computer or browser.
- Bosses are drawn largest in red, players in their class colour, pets and summons small in their owner's colour, a boss's adds and clones a little larger in the boss's red (0.2.393), other enemies small and grey, and the recording player with a dashed ring.
- **Whose side a summon is on (0.2.393).** A summon follows its owner: a party Spiritmaster's spirits or a Cleric's Divine Aura are drawn as pets in their owner's colour and are never listed as enemies that appeared (until 0.2.392 the cast list named every summon of the party as an enemy that *appeared*). An enemy player's summons in PvP are drawn and listed with the enemies, and a boss's adds stay enemies. A summon the recording did not link to an owner is placed by what it did — the class of its skills, striking the enemy side or healing the party — and stays a summon of neither side when nothing tells.
- A token fades when its last known position is more than 8 seconds old, or when it is outside the fight area (for example a player back at a respawn point). **It leaves the replay (0.2.393)** once unseen for 20 seconds — a summon that expired or an add that died sends no last word — or a minute for a player or a boss, who stay in the fight while they stand still; it shows again when seen again.
- **Deaths and revives (0.2.393).** A player who dies shows a ✕ where they fell, their token greyed until they are revived, and a ring when they are. Both are listed beside the map with their times and ticked on the slider; the key's **Death** entry hides them.
- **Adds and clones (0.2.393).** An enemy of a boss fight that is no one's summon and struck the party is the boss's add or clone: drawn in the boss's red and named *Clone* when the game data gives it no name (or by the name the community catalog has for it). Where one struck a player — such as the clone Ferocious Horn Nuakum leaps with, which strikes a player far from the boss — the replay rings the player where they stood and lists the hit, for example *Clone hit* a player and their class. The key's **Boss add or clone** entry hides the adds and **Struck by an add or a boss's clone** the hits. **Their casts and positions (0.2.394).** The meter records a boss's adds and clones as it does the boss: an NPC that spawns within 100 m of a catalog boss being fought, or strikes the party or casts at it during the fight, has its casts (with their aim and the caster's facing) and its positions kept. The game sends no movement of Nuakum's clone, but its spawn and each of its casts place it, so the replay draws every clone where it appeared and lists its casts with the boss's, and the log server can measure the areas of the adds' skills from where they were. Until 0.2.393 the meter kept the casts of catalog bosses only and the positions of bosses and of the enemies the party hit: a Nuakum fight recorded on 20 October now exports 706 casts and 558 positions of its adds and clones that were left out. The review's **Boss casts** list counts the adds' skills after the bosses', one row per kind of add with how many of them cast it, and keeps its casts in order to the bosses' own. An enemy fought without a boss is recorded as before.
- A boss fight shows its **Arena** (0.2.353): the ground the fight covered with room to spare, sized from where everyone stood. Choose **Circle** or **Square**; the choice is remembered.
- The **Key** below the replay (0.2.353) shows what each kind of token is, then the fight's players by name in their class colours (only the classes when there are more than 12). Untick an entry to hide it on the replay: the boss, pets, other enemies, the movement trails, the arena or any player. **Show all** brings them back. Hidden tokens come hidden into a plan made with **Open in Raid Planner**.
- The game never sends a player their own movement. The recording player is placed by the effects they apply and the casts aimed at them, so their path is coarser than the others'. A party member's recording of the same fight holds theirs.
- **Why everyone moved (0.2.363).** A boss's cast is ringed on the caster for 2.5 seconds, with a marker where it was aimed — the target's place, the caster's own for an effect around itself, or the ground — joined to the caster by a dashed line, and a wedge for the way the caster faced. An enemy that first appears during the fight (an add, or a summon of the other side) is ringed where it appeared for 3 seconds. Both are listed in the **Casts and events** list beside the map (below it on a phone), from the start of the fight with each one's time: the list keeps its size, marks what has happened as the replay plays and scrolls to keep the latest in view, and a click on a row moves the replay to it (0.2.372; before, a *Now:* strip under the slider grew with each cast and pushed the replay down the page). The slider carries a tick at each, and the key's **Boss cast** and **Appeared** entries hide them. The game sends no shape or size for an effect, so the marker is the aim point only. Recordings made before 0.2.363 show a cast without its aim and facing.
- **Measured areas (0.2.365).** Where the public recordings have shown a skill's shape — who stood where when its hits landed, over many casts — the replay draws that area where the cast happened: a circle around the aim or around the caster, a cone or a line along the caster's facing, or a ring, shaded red and fading with the cast (for the longer of 1.5 seconds and the measured delay to its first hit plus one). Hover it for the shape, its size in metres (about 100 game units to a metre), how many casts it was measured from and how well the shape tells the hit from the unhit; the **Casts and events** list names the shape beside the cast. The key's **Measured area of a boss skill** entry hides them. The shapes come from a catalog the app ships (`aoe-shapes.json`, listed in [the measured shapes](generated/aoe-shapes.md)); a skill not in it shows the aim point only. Since 0.2.366 the log server re-measures its whole public corpus every night and serves the result: the app fetches it from your configured log server once a day and draws the newer of the two catalogs, the website asks the log server first, so the shapes keep improving as recordings accumulate without an app update. **Dashes, trails and wedges (0.2.393).** Log server 0.2.172 also measures a boss that charges through the party, a trail it leaves behind and wedges with safe ground between them: the replay draws a dash along the boss's recorded path from the cast for the measured time, as wide as measured with round ends; a trail along that path, each part staying the measured time after the boss passed it; and the wedges round the way the boss faced at the cast, leaving the safe gaps between them clear. They are drawn instead of the skill's older shape, the list names them, the key's **Measured area** entries explain and hide them, and **Open in Raid Planner** takes a dash or trail as a line and each wedge as a cone. A catalog from an older log server draws as before.

On a log from the log server (log server 0.2.144 or later), the replay merges the movement of the other public uploads of the same fight, matched by their identical hits. When the log server has matched another upload to the fight, the review says *Also recorded by …* above the capture-quality notes, with a button to open it, and the replay merges it on its own (0.2.356); otherwise **Add other recordings of this fight** asks the log server to look:
- Each player's path comes from the recording that holds their own movement, so a party member's upload gives the recording player their real path.
- Each recording's clock is set by the hits both recordings hold.
- The note lists each recording with its clock offset and the positions it gave, or why it was left out. A token's tooltip names the recording a position came from.

Logs recorded before 0.2.350 have no movement of their own, but on a log from the log server **Add other recordings of this fight** still brings in a newer recording's. **Open in Raid Planner** (desktop and Pages) turns the replay into a new local editable plan, its positions scaled to the fight's arena. The planner opens on that plan (the desktop since 0.2.363, the website since 0.2.372, where it used to open on *My first plan*): an untouched starter plan gives way to it, and a plan you have worked on is asked about first — keep it in the planner's Plan list and open the replay, discard it and open the replay, or cancel. The planner also reopens on the plan you last had open rather than the newest.
- The plan brings the boss's measured areas (0.2.372): each cast whose shape is known becomes an AoE token of that shape and size where the replay drew it — a circle, a ring, or a cone or line along the boss's facing — on the map for as long as the replay shows it. The key's **Boss cast** and **Measured area** entries leave them out when unticked.
- A token is on the map only while it was recorded (0.2.372): one that appears during the fight comes on at its first position, and one that faded on the replay leaves the map 8 seconds after its last, such as a summon like Divine Aura or a player who left. Before, each stayed at its first or last position for the whole plan.

The Raid Planner imports recorded movement itself (0.2.353): under **Import recorded movement**, choose a saved recording (the app) or paste a combat log's link or ID (Pages), then one of its fights. The fight becomes a new plan in which each player, pet and enemy moves as it did. **Import file** takes a recording file (`.a2log.json`) too.

**Shown on the map** in the Raid Planner hides tokens by kind (players, enemies, markers, AoE zones) or one by one under **Each token**; a selected token has **Shown on the map** too. A hidden token keeps its place and movement in the plan and stays hidden when the plan is played here, in the overlay or by whoever opens it.

Shared `/p/<id>` pages support **Play/Pause**, **Rewind**, playback speed and a timeline scrub bar with moving tokens and active buffs.

Live Meter uses one yellow **Start** / red **Stop** button. Under **Advanced capture → Capture diagnostics**, tick **Record TCP payloads**, enter combat, then stop. The box is remembered, and while it is ticked every capture records, whether it was started here, from the overlay, by hotkey or at launch; ticked during a capture, it records from that moment. The diagnostic ZIP saves automatically; the recorded payload count, saved path and ZIP download link remain visible. Use Export capture diagnostics for a manual archive. The Windows copy is also saved under `%LOCALAPPDATA%\aion2calc\diagnostics`; ordinary application logs do not contain TCP payloads. Export does not require decoded combat events.

**Labelled moments (0.2.365).** With **Record TCP payloads** ticked, the same panel shows **Mark this moment** (since 0.2.366 the controls are hidden without it, and the **Mark moment** hotkey does nothing, because a mark is only useful with the payloads it points at): choose what you just saw — a shield absorbed a hit, a cast was interrupted, an attack missed or was evaded, damage was reduced, a heal over time ticked, a PvP team or round changed, a boss mechanic, or other — add a note and press **Mark**. The **Mark moment** hotkey (Settings → Hotkeys) marks the moment without leaving the game; **Label the latest** gives the newest mark its label and note afterwards. The last marks show under the buttons with their time on the capture's clock, the boss and the fight time. They are saved in the diagnostic ZIP (`marks.jsonl`) and in the recording's metadata; nothing else is sent anywhere. [The app guide](app.md#labelled-moments-collecting-the-evidence-the-roadmap-waits-on) says what to mark for each item.

**Candidate moments (0.2.366).** While a capture records raw TCP, the app also watches for moments that look like one of those items and lists them as candidates under the marks, each with the reason it was offered: a hit on a player with a shield up whose HP did not move, a boss cast that ended well short of its usual length right after a party member's effect on the caster, a boss skill that dealt damage on earlier casts and none on this one, a hit far below that skill's usual on that player (a decoded parry is not offered), a heal over time ticking in a steady rhythm, and a boss skill that hit three or more party members at once. **Confirm** makes a candidate an ordinary mark, as the suggested label or the one you pick; **Dismiss** keeps it as dismissed in the diagnostics, since a pattern that was not the thing is worth knowing too. Candidates are suggestions, not evidence: your confirmation is the label that counts. At most 40 are offered per fight.

TCP diagnostics record the entire session to disk with no record-count or size cap. Available disk space is the limit; the UI shows recording size and write errors. Long sessions take longer to compress on Stop or export. Export during capture takes a fixed snapshot while recording continues. Raw `tcp-session-*.jsonl` files stay recoverable after a crash or failed export; successful stopped-session exports remove their raw temporary copy. ZIPs remain until you delete them. Raw traffic can contain character names and network addresses; review before sharing. This changes raw diagnostic retention, not the separate decoded combat-history limits.


## Community combat review

Combat Logs shows recent full sessions and the public community browser. Live sessions checkpoint every 15 seconds and save again on Stop. After a forced close, open the entry marked **unfinished checkpoint** to review or export the retained data. Capture restarts as a new session; up to the last 15 seconds plus disk-write time can be lost. Check **Capture diagnostics** for save errors. Snapshots use the selected Party / Self / All filter. Filter by encounter type, boss, difficulty, build and region. Add missing classification using **Encounter metadata for comparisons** when opening a local session. Unknown metadata remains visible but cannot produce meaningful rankings.

Class summaries show DPS distributions, median, quartiles, range and sample counts for each matching encounter. Server and region ranks require recorded identity metadata; World means public submissions to this community, not every player worldwide. Personal records search by character name and server ID, or database character ID and server ID.

**Capture quality** explains whether an encounter qualifies for community rankings. Eligibility requires an identified boss observed at full health at the start, its observed death, participating player names/classes/servers, build and difficulty, and supported capture evidence without known loss. PvP has no difficulty. Since 0.2.396 an arena match recorded whole is ranked: the arena entry seen, and every round and the match's result in the game's own records. Other PvP (open-world fights, an arena fight that began after the first round or ended before the result), older logs, partial pulls and unverified encounters remain viewable and uploadable but unranked. Personal history keeps those recordings; personal-best records and class statistics use eligible encounters. Passing these checks is not proof that every packet was captured or that an upload is authentic.

Since 0.2.354 (log server 0.2.147) these checks read a fight as follows:
- **Only the bosses the party fought count.** A boss-flagged copy or bystander the party never struck (Atiel's copies, Vakron's Thorn Vines) neither needs to be seen at full health nor to die.
- **A boss first read after the pull.** Boss HP packets are sparse, and the opening burst can land before the first reading. A boss first read below full in the opening 30 seconds still started whole when that reading plus the party's recorded damage to it before it reaches full health. Damage from outside the party is not recorded, so this can only fall short, never pass a boss that was already hurt.
- **A map that is itself the instance** (Nightmare, the Ascension trials, where the game sends no separate instance id) counts as the instance when the run's entry was recorded and the bosses belong to that map.
- **A boss fight the meter cut in two.** Before 0.2.354 the meter could cut a fight in progress when an elite left behind mid-dungeon healed back to full out of combat, which it read as a wipe: a first half without the kill and a second without the start, neither rankable. The meter no longer cuts there. For recordings already uploaded, the log server joins the halves whenever it reads the log (the upload itself is not changed) and ranks the whole fight once, as the second half. The first half keeps its encounter, unranked, with a note and a link to the whole fight.

Matching public uploads of the same fight count once per player. Detection requires at least 20 matching outgoing damage records, player names/servers, NPC targets, and closely matching encounter timestamps and duration. Different actor IDs and packet timing can match; incomplete or ambiguous captures may remain separate. Original uploads are retained. Capture loss counters apply conservatively to the retained session, including history/telemetry limits; they can leave later encounters unranked until a fresh session is started.

Compare multiple local or public logs by choosing the encounter and each same-class player explicitly. Paste the other log's ID or its link (the website's log page or the log server's `/l/` link); a link that names an encounter opens the comparison at it (0.2.357). Scores are recorded DPS, not adjusted for gear or capture completeness.

**One fight from every recording of it** (log server 0.2.149, app and website 0.2.357). When the log server has matched other party members' public uploads to the fight, **Combine all N recordings of this fight** beside *Also recorded by …* reviews the fight with each recording's records combined. Each client holds what only it saw (its player's heals, buffs, casts, chain windows and MP, and what another client's packet loss dropped), so the combined fight is fuller than any one recording:
- Each record moves onto this recording's clock by the hit both recordings hold nearest to it in time.
- A hit or an effect with an amount (a heal, damage taken, a death) is added when this recording holds none like it within a second, so nothing counts twice.
- Each character's casts, buffs and debuffs, chain windows and HP or MP readings come from the recording holding most of them.
- Records naming an enemy that appears several times, or a player this recording did not see, stay out. A character its holder hides comes only from the holder's own uploads.

The note above the fight lists each recording, its clock offset and what it added, or why it was left out. **Back to this recording only** returns to the upload as it was, and so does choosing another encounter. Rankings, leaderboards and statistics keep reading each upload on its own.

On the website's **Class stats** page, a class's details show its healing per second too (log server 0.2.149): the median, top 25%, top 10% and best, with how many of the fights include any healing. It is each player's healing over the fight's length (the HPS standings' measure) over the same fights as the page's DPS figures: every PvE fight of 20 seconds or more, not only the ranked boss fights of the standings, so its best can be far above the standings' best. The overview by class stays on DPS.

## Build points

**My Character** displays points spent and the optimization budget. Official profiles may omit unspent points. Enter the total from your in-game window (spent + unspent) for Skill, Stigma and PvE Daevanion before **Optimize PvE build**. Imported spend is a lower bound; it is not a verified character maximum. Planner budgets are configurable, including Daevanion. The bundled 203 / 30 / 360 preset describes an example simulation, not the total available to every character. Gear skill levels and PvP Daevanion points are separate from these budgets.

## Saved optimizations and advice

**Saved Results** reopens completed character/class optimizations and advice after restarting. Export a result JSON and import it on another installation. The latest older build and advice files are recovered automatically when available; overwritten historical files cannot be reconstructed. Advice is a snapshot from that run, so regenerate it when your gear or game data changes.

After character optimization, anonymous point observations update the community's highest observed totals by class, region, build and source. Only characters at level 45 send them; a lower character is optimized at its own level. View these under Combat Logs. User-entered totals and allocated profile lower bounds are labelled separately; neither establishes the game's maximum.

## PvE and PvP optimization

**My Character** offers **Optimize PvE build** and **Optimize PvP damage (experimental)**. PvP results save separately and can be reopened through Saved Results. They cannot replace community PvE presets.

The experimental PvP mode compares a 180-second sustained damage proxy and a 30-second burst assessment against a stationary neutral player target. It excludes PvE/boss bonuses and learned PvE calibration. It does not yet model verified PvP skill coefficients, opponent gear/mitigation, movement, crowd control, survivability or win chance. Existing character point budgets apply; dedicated PvP progression is not yet optimized.

Live Meter buttons show progress and completion/error feedback. Export confirmations show the saved file path; diagnostic exports also offer a download link. Buttons are disabled while their request is running.

### Preserve HP while optimizing

My Character → **Survivability** preserves current flat crystal-board HP by default. Set a higher minimum or add optional incoming-damage scenarios, then optimize for damage within that reserve. Results show the HP reserve and assumed headroom. This does not simulate defensive skills, CC, movement or PvP wins; verify HP in game. Personal constrained builds stay local, and Gear & Advice remains damage-based.

Combat Logs separates Saved Parts, My Uploads and Community Combat Logs. Previously imported characters can be refreshed from My Character, and recovered build titles retain available character identity and PvE/PvP mode. Macro instructions suggest right-click.

## PvP logs and leaderboards

A fight is PvP when your own side hits a player (a hit you take from a player joins the current encounter). In the open world (the Abyss, Upper Reshanta and the faction zones) a fight with a player in it, struck by your side or striking it, is PvP even with mobs about, unless it includes a field or world boss: a field or world boss's fight is PvE, and so is a fight against mobs alone, which the log server's lists leave out in the Abyss (log server 0.2.174). Its type comes from the recorded map: **Open world** in the Abyss and the faction zones, named by the zone (Abyss, Upper Reshanta, Altgard, Verteron); **Arena** on the two arena maps identified so far (the Fire Temple Arena and the Impetusium Arena); **Battlefield** once a battlefield's map is identified from a recording (none yet); **Other PvP** on any other map. Only your party is inside a dungeon or a raid, so a PvP flag there is typed by the dungeon instead (0.2.320: older clients split dungeon fights into short "PvP" fragments). Use **Self** or **Party** scope. Capture preserves observed player combat, healing and death markers; known NPC damage and unidentified opponents are excluded from PvP session grouping. Start before entering the encounter so identity packets can be observed. Opponent names/classes appear only when decoded.

**Party members in PvP.** The meter keeps your party's effects, and outside a dungeon the party comes from the game's party list. No recording made in the Abyss has decoded that list yet, so a fight there holds your own damage only, and the Party column marks such a count with **?** (it counts the players recorded, which can be fewer than the party). To help fix it, tick **Record TCP payloads** on the Live Meter page, record a few minutes in a party in the Abyss (or a battlefield match), then Stop and share the diagnostics ZIP.

New captures record the selected executable’s full Product version automatically. Add verified arena/encounter and difficulty/ruleset metadata to saved logs where needed. Community Combat Logs and Pages leaderboards separate PvP from PvE, with DPS, HPS and damage-taken rate selections. Damage-taken rate is a recorded amount, not a higher-is-better performance grade. Healing or deaths with no matching marker remain unavailable in community statistics. Table, timeline, events, graph, splits, pets and replay controls use the same supported event data as PvE.

**Arena matches** (0.2.361) are read from the game's own arena records. A match is one encounter however many rounds it took. Its review opens with the result, the score, your rating before and after, the fighters (class, server, faction and rating) and each round's winner and loser. Each round's loser has a death marker naming the winner. This holds for the one-against-one matches recorded so far.

**An opponent's side of the fight.** In a PvP encounter the review's **Player** menu lists the opponents under *Opponents*. Choose one to read the fight from their side, the way a party member's view reads it:
- The table shows their damage done (DPS on their own active seconds), damage taken, healing and deaths. The graph, the timeline and Events show their records, the graph with their HP.
- A card above it names whom they struck and who struck them, and lists what the recording holds of them.
- *Abilities and skills* lists the skills they hit with. Its **Skills** and **Cast timeline** tabs and the **Rotation** tab show their casts (0.2.398): each skill's presses, the cooldown the game sent and cooldown usage, and every press across the fight with its target.
- **Buffs & debuffs** lists the effects on them and theirs on others. **Crowd control** lists what they landed on your party and what your party landed on them.
- **Death recaps** covers their deaths and the deaths of your party they struck in.

Since 0.2.398 the live meter records an opponent's casts beside your party's: when they cast, the skill, its target and the cooldown the game sent with it. The game sends how long a cast locks its caster for the recording player only, so an opponent's casts have no cast time. Their summons' casts are not recorded, and your party's own Rotation and cast timeline stay your party's. A log recorded before 0.2.398 has none of an opponent's casts, and neither does a recording in which the game never named the opponent: there their Skills, Cast timeline and Rotation read *not recorded*, like anything else the log does not hold of them. A shield's absorbs are the healing of whoever cast it, yours or theirs (0.2.399). In a log recorded before 0.2.399 they are heal records between the two sides, your shields as the opponent's heals on you and theirs as yours on them, of what was left of the shield: they count for no one, with a note saying how many there were. Your own **Crowd control** tab lists what opponents landed on you. A log analyzed by an older app or sharing server says so there instead.

Battlefield objectives and scores, kill credit outside an arena match, team assignments outside the observed party, and movement not present in the log are not inferred. Entering a PvP area does not by itself make a recording PvP. A battlefield capture is still needed to confirm battlefield coverage.

Official desktop builds use the configured community upload key for the default server. You do not need to enter it manually. A custom server may require its own key in Settings; a personal key takes precedence. If an upload reports an upload-key 401, install the latest release and retry; custom servers may require their own key.

### Choosing a game installation

In Live Meter, under **Advanced capture**, **Game installation → Refresh installations** lists Steam library manifests and recognized Windows game registrations. Select the copy you play if several are installed; Advanced capture opens by itself while that choice is needed. Auto chooses only when one copy is found. The choice is stored locally and takes effect at capture start. A missing selected installation stays unavailable until you choose another; a launcher installation without a recognized game registration may not appear.

Save or export retained combat, stop capture, then clear the session before changing the installation. Restarting live capture with retained combat keeps that session's installed-version evidence. New captures use the selected executable’s first four Product version components for comparisons across Steam and PURPLE; engine file versions and launcher IDs do not substitute for it. Current installation evidence is never assigned to historical logs. Region resolves automatically from the recorded home-server ID and official server metadata. Classification corrections belong to completed saved logs, per encounter or recorded run. Other actors retain their own recorded identities.

## Long live sessions

Open-world All observed captures count participating identities for storage rollover, rather than unrelated nearby names. Archive parts normally roll over before 64 identities; the bounded log format permits up to 1,024 to accommodate a busy packet batch. All observed actors do not establish a party roster or ranked eligibility.

Live capture automatically saves a numbered archive part before the current history reaches its effect, telemetry, encounter or observed-party identity budget. Each part has a shared archive ID and appears separately in **Combat Logs**. Capture continues with the same decoder and current identity context; the live meter and its export/upload buttons cover the current part. Open an earlier part from Combat Logs to review or upload it. There is no fixed total part count or automatic deletion; available disk space is the practical storage limit. The recent list shows the newest 100 files; older parts remain in the user logs folder and can be imported.

A storage boundary is not a boss kill, instance finish or arena result. Parts crossing a storage boundary are conservatively unranked, and a continued run does not inherit observed entry. Parts are not automatically stitched into a combined report or uploaded as a batch. A failed rollover save stops capture visibly and retains the in-memory history instead of clearing it. Periodic recovery is still every 15 seconds; abrupt termination can lose newer unsaved effects.

Per-file format/validation limits still apply. In unusually large All-observed rosters, a part can exceed the 64-player validation limit; the app reports a save error rather than silently clearing it. Party/Self scope is recommended. This is automatic bounded-part archival, not an unlimited single JSON document. Raw TCP diagnostics remain a separate opt-in recording.

## Review and upload saved parts

**Combat Logs → Saved parts** browses local files in pages of 25, including files older than the newest 100. Open a part to review it, filter the current page by encounter type, name or archive ID, and select up to 100 saved files across pages. Choose Public, Unlisted or Private, then **Upload selected / retry remaining**. The default is Unlisted. Each file creates an independent report; archive parts are not stitched into one timeline or combined score.

The same queue is available on the Pages **Logs** page: choose saved a2log v1 JSON files (up to 50 MiB each), review locally and select the parts to upload. Uploads use the community server configured for the site or the visitor's saved Raid Planner server settings. Reading a file does not upload it. The browser compresses uploads when CompressionStream is available; server size/rate limits still apply.

The queue shows progress, uploaded report links, errors and ownership-save warnings for each file. Cancel stops before the next upload; an in-flight request can finish. Successful entries are skipped when retrying within the same queue. Network/authentication/rate-limit failures stop the queue with remaining files pending. A lost response can be ambiguous. Updated clients save request IDs before sending each file; updated servers reuse matching accepted requests instead of creating a duplicate. Older servers and uncertain requests created before request IDs were saved can still duplicate. Clearing the queue deliberately starts fresh request IDs; reloading or navigating away preserves saved recovery metadata. Saved ownership credentials remain under My uploads. Navigating away stops before the next request, not necessarily the current one.

Active or unfinished checkpoints are excluded from batch upload; stop capture first. An unfinished crash-recovery checkpoint can still be reviewed and published individually as partial evidence. Local pagination is a live file listing: concurrent new checkpoints can shift page boundaries, so selection is tracked by filename and should be reviewed before upload. Filters apply to the current page, not every file on disk. Changing server/visibility requires clearing the queue; desktop requests reject a server change during a batch.

**Export upload results** saves a manifest of selected files, archive/part labels, statuses and report IDs. Public/unlisted links may be included, so unlisted links should be shared deliberately. Private links, upload keys and ownership credentials are excluded. Keep using My uploads → Export private credentials for an ownership backup. A manifest is a list of outcomes, not a combined combat log, permanent privacy snapshot or automatic import/resume credential.

### Reviewing a log

Open a log to see its own detail page, then use **Back to combat logs** to return to history. Switch between Table, Timeline and Events.

**Enemy encounters** lists one row per enemy name (0.2.357): a boss the game registered several times, or an add that spawned again and again, is one row with its count (×4), its creature types, the damage they took and the time they were seen; **Filter** narrows the review to all of them. Bosses come first, then by damage taken. *Unnamed summon* and *Unnamed NPC* are entities the game data gives no name, labelled by their kind: mostly what a boss summons for its attacks. Those the party never struck are folded under one line that says how often they struck the party; open it to list them. Rate graphs offer live-style bars/average or player series; timeline windows show skill icons with hover/click details and time navigation. Only recorded effects are shown. Website local-file previews must be reopened after a refresh.

### Resume uploads

**Combat Logs → Saved parts → Restore saved queue** restores the last queue saved on this computer. On Pages, it restores the last queue in this browser/site storage; reselect the original JSON files before resuming. Recovery metadata is saved after selections and before/after each request. Keep only one active queue per computer/browser; concurrent windows are not coordinated. A local-storage or disk write failure stops further uploads.

**Export recovery file** / **Import recovery file** moves a queue checkpoint between launches or computers. It stores filenames, titles, SHA-256 fingerprints, original server/visibility, statuses and report IDs. It does not include combat documents, upload keys, owner credentials or private links. Select the same server and supply any required key through ordinary settings. Keep **My uploads → Export private credentials** as a separate ownership backup. The older results manifest is for reporting outcomes, not recovery.

The file fingerprint must match before a successful entry is skipped or another request is sent. A changed file stops the queue; remove it or clear/review a new queue. A missing file must be restored or removed. Pages can reattach uniquely named files after copying; fingerprints still verify content. Recovery files are user-editable local records, not authenticated server receipts or upload ownership.

Requests interrupted during upload restore as **unknown**. Check **My uploads**/the original server before checking the explicit uncertain-retry option. The server may already have accepted a request even if the response was lost. On an updated server, the same saved request ID, upload-key identity (or anonymous scope), normalized content and visibility reuse its report; older servers or legacy uncertain requests without a prior ID can still duplicate. Known successful uploads are skipped, but matching request IDs support durable server duplicate prevention on updated servers. No automatic upload starts when restoring or importing. Private report links must be reopened through My uploads, since recovery files intentionally omit them. Clearing a queue also clears its saved checkpoint, without deleting logs or uploads.

### Request retry receipts

Saved-part recovery files include random request IDs, which are not ownership credentials. A matching retry on a supporting server returns the accepted report ID, with a link only when its current visibility permits it. Private links and management tokens are not reissued. Use the original My Uploads entry or ownership backup; if the first response and credentials were lost, retry alone cannot recover management access. Conflicting content/visibility stops with HTTP 409; a deleted original stops with HTTP 410. Review before clearing the queue and deliberately creating a new request. Changing upload-key identity uses a separate request scope. Separate manually started queues and live-meter uploads are not deduplicated by this feature.

## Build workspace

Open **Builds** in the desktop app or website to create a local PvE/PvP allocation draft. A saved character profile in log review has **Open saved character in Builds**, with a return link to its log. Character reference shows recorded stats, equipment slots, skill icons, pets/wings and boards; the full supplied profile remains available as JSON.

Drafts support trained skill/passive levels, bonus levels, supporting effects, stigma levels and connected Daevanion paths. Enter the point budgets appropriate to the character. The editor checks the bundled catalog's level gates, effect unlocks, slot limits, board paths and entered budgets. Its defaults are example progression assumptions, not verified ownership or current game-build rules.

Import an exported official profile as a read-only reference, an optimizer `build.json` as allocations, or an `.a2build.json` draft. **Load current community preset** copies the server's current evaluated allocation. Editing does not rerun the optimizer or recalculate source stats, DPS or survivability. Profile totals are not automatically converted to trained points.

Save up to ten drafts / 2 MiB in this browser, or export a draft that passes the listed checks. References may contain character information. Nothing is uploaded automatically; browser storage can be cleared and unsaved edits are lost when leaving the page. The draft format is for this workspace, not a simulator configuration. Return URLs can carry private-log view access; these tokens are not stored in draft source metadata.

## Timeline display and application storage

Timeline rows have **Hide** and **Collapse** controls. Open **Player timeline visibility** to restore individual rows, **Show all**, or **Expand all**. These are encounter-scoped display preferences; they do not change graph/table totals or saved events.

**Application screenshot** in the header renders the current page from top to bottom into the local screenshots folder. The Live Meter screenshot button uses the same renderer. It includes application content below the fold, excludes other monitors/windows, and does not use desktop capture. Collapsed sections and internally scrolling panels keep their current display state. Very large pages are scaled within PNG limits or require shorter visible sections. This DOM renderer may differ slightly from the browser and may omit unavailable/cross-origin images. Password inputs are blanked in the render. The native window's header has the same button (0.2.494): it saves the window with the page shown whole, its header (without the button) and navigation included, scaled within the same PNG limits; a panel that scrolls inside the page keeps what it shows, and password fields are drawn empty.

Settings → **Storage maintenance** inspects managed cache/update files before cleanup. Disposable web/comparison cache older than seven days and images older than thirty days can be removed. Images may need downloading again. Unknown files, symlinks/junctions, external cache locations, credentials, imports, results, logs, diagnostics and upload receipts are preserved. Each folder scan is bounded and reports truncation.

Updater maintenance retains two recognized release packages, helpers for seven days, and at least the latest five helper logs plus all logs from the last thirty days. Active helper processes are excluded; inability to inspect Windows processes preserves legacy helpers. New helpers remove their own script/readiness marker after completing. Partial downloads remain because another app may be writing them. Cleanup also runs at launch.

## Gathering and dungeon drops

**Game → Gathering** (0.2.358) lists what you gathered and what dungeon reward cubes gave you, with everyone's drop rates beside them. Keep the Live Meter running while you play: it records each gather and each claimed reward cube, in or out of combat.

- **Gathering** shows each kind of node with how often it gave each grade, how many a gather gave, and how often a gather came up a better grade or failed. Each is named after the material it gives, then says whether it is a **dungeon node** or an **open-world node**, and **Found in** lists where it was gathered. Some materials come from more than one kind of node: Odyle has a dungeon node and an open-world node, so it has two cards (0.2.360).
- **Dungeon materials** shows, for each dungeon, how often its reward cubes held each crafting material (Refining Stones, Wrathful Wills, Egos and Minds, ...) and how many. Tick **Show every drop** for Kina, Enhance Stones and equipment too.
- **Your log** lists every record, newest first.

**Everyone** shows the drop rates from every player who shares; **This computer** shows only yours. The website's **Gathering** page shows everyone's rates too, and, when you sign in with the account your desktop app is signed in to, your own records.

*Share gathering and drop data* (**Settings → Live meter**, on by default) sends your records with an anonymous key. Your character's name goes along only while the app is signed in, so your account's page can list it; nobody else sees it, and the drop rates never name anyone. Turn it off and your records stay on this computer.

Not recorded yet: loot that drops on the ground from monsters, other players' gathers, and anything gathered while the meter is off.

## Maps and crafting

**Maps** embeds the provider-supported InteractiveMap.app viewer for Verteron, Altgard, Poeta and Ishalgen. The provider's page is heavy (10–14 MB, with its own advertising and tracking scripts), so it loads only when you press **Load the interactive map**; tick **Load the map automatically** to skip the button on this computer or browser. Use its marker filters, zoom and route controls, or **Open provider** if embedding/storage restrictions prevent use. Shugo.GG/A2DB links provide additional regional references. This online view does not transfer application profiles, combat logs or credentials; account/checklist state and data belong to the provider. It does not classify encounters or verify marker/build applicability. The app's own window, the default interface, shows Maps' heat map and farming routes but not the interactive map (since 0.2.512): it cannot show the provider's page, so the map is only on the web interface's Maps page.

**Crafting** provides a dated Gamers4Life recipe snapshot with profession/faction search, mastery gates, materials, normal/combo product icons and listed fees. Enter the number of planned completed crafts. Optionally expand source-linked same-faction intermediates without combo outcomes. Each branch rounds to whole crafts; surplus is not credited. Owned quantities subtract from final material rows only. Export the plan as JSON.

Source combo rates use its 10,000-point scale. The effective combo rate can be overridden as an explicit assumption; no modifier formula is claimed. Expected combo checks and probability of at least one assume independent, constant-rate completed-craft checks. A repeatable seeded scenario illustrates variation. General success/failure/refund rules, combo output quantities/replacement behavior and current-build/region applicability are unavailable, so the tool does not promise final item yields or guaranteed material requirements.

Recipe data loads offline; source images and maps require connectivity. Missing images keep item names/IDs. Image-failure exports preserve the Gamers4Life catalog namespace instead of equating these IDs with an official or NPC namespace. Refresh the bounded recipe snapshot with `python tools/export_crafting_catalog.py` and review its source hash/schema before release.

