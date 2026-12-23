# Command line and development

The desktop app ([install.md](install.md)) is all most people need. This page is
the command-line interface and the developer workflow, for contributors and for
scripted/batch runs.

## From source

```bash
git clone https://github.com/sam-t-anderson/Aion-2-tools && cd Aion-2-tools
pip install -e ".[dev]"
python -m aion2calc app        # the same app in your browser at http://127.0.0.1:8765
```

## CLI

```bash
# optimize a class and write results/<class>_l45/ (report, build.json, images)
python -m aion2calc optimize sorcerer
python -m aion2calc optimize gladiator --scenario dummy --daevanion 300
# with 120 Daevanion Crystal: Ariel to place on the level-45 Ariel board (default: none)
python -m aion2calc optimize sorcerer --ariel-points 120
# with the highest skill, stigma and Daevanion points and bonus skill levels the community server reports for the
# class (how the bundled presets are made)
python -m aion2calc optimize sorcerer --reported-budgets
# World PvP (experimental): area skills on several players, survival and crowd control weighed in
python -m aion2calc optimize gladiator --scenario pvp_world --out results/gladiator_l45_world_pvp

# simulate the typical top global build, or a saved optimized build
python -m aion2calc simulate ranger
python -m aion2calc simulate sorcerer --build results/sorcerer_l45/build.json

# optimize with another loadout and diff the two results
python -m aion2calc optimize sorcerer --loadout sorcerer_l45_geared --out results/sorcerer_l45_geared
python -m aion2calc diff results/sorcerer_l45 results/sorcerer_l45_geared

# optimize several classes with identical settings and rank them (writes results/compare/README.md)
python -m aion2calc compare sorcerer ranger assassin gladiator
# each class with its own highest reported budgets, as the bundled class comparison is made
python -m aion2calc compare gladiator templar assassin ranger sorcerer spiritmaster cleric chanter --reported-budgets

# import and optimize a real character (official AION 2 site, global regions)
python -m aion2calc character "Name" --server Zikel --optimize

# analyze a combat log against the optimal rotation: AbyssLogs link, A2DIL link, a live-meter session (.a2log.json: the recording player's biggest fight), JSON or CSV
python -m aion2calc analyze https://abysslogs.com/e/<id>
python -m aion2calc analyze https://abysslogs.com/e/<id> --player "Name"   # one player of a party log

# show or open the folder where every analyzed log is saved
python -m aion2calc logs --open

# operator self-check: install, updater (CI-gated), paths, log server and catalog
python -m aion2calc doctor            # add --offline to skip network checks, --json for the raw report

# show each detected install's version signals and, across Steam + PURPLE, the shared game-version key
python -m aion2calc install-version          # add --json for raw evidence and the signal comparison
python -m aion2calc install-version --add-path "C:\Program Files (x86)\NC\AION 2"   # add an install folder auto-detection missed
python -m aion2calc install-version --remove-path "C:\Program Files (x86)\NC\AION 2"  # remove a manual install folder

# check how closely each class kit matches real logs, and suggest tuned TIMING/ASSUME knobs
python -m aion2calc calibrate                       # every class vs the KR aggregate, worst fidelity first
python -m aion2calc calibrate gladiator --tune      # per-skill share gaps + suggested knob values
python -m aion2calc calibrate --capture fight.a2log.json --tune   # calibrate against your own capture
python -m aion2calc calibrate --capture fight.a2log.json --timings # measure skill cadence + pet swing periods; recordings
                                                                   # from 0.2.306 add each skill's cooldown, cast lock and
                                                                   # time to the next press, beside the kit's TIMING and the
                                                                   # same press as a TIMING value, with suggested values
python -m aion2calc calibrate --buffs logs/                          # check the estimated buff contribution (log review) against
                                                                   # saved logs: measured gain in plain hits while each credited
                                                                   # buff group was up, against the estimate (pools all files)

# aggregate the NPC decoder evidence across uploaded logs (candidate NPC type IDs, packet variants, missing art)
python -m aion2calc npc-evidence                     # from the configured community log server
python -m aion2calc npc-evidence ./logs              # from local a2log files or a folder of them

# group the same boss defeat recorded by several party members into one distinct defeat
python -m aion2calc defeats                           # from the community log server
python -m aion2calc defeats ./logs                    # from your own saved a2log files or a folder of them

# measure the shape of boss skills from who stood where when each cast's hits landed: a circle around the aim or
# the caster, a cone or a line along the caster's facing, or a ring (the replay draws the catalog this writes)
python -m aion2calc aoe-shapes                        # the newest 100 public logs of the configured log server
python -m aion2calc aoe-shapes ./logs --all           # your own saved a2log files or a folder of them; --all lists
                                                   # the skills without enough evidence too
python -m aion2calc aoe-shapes --logs 400 --write     # refresh app/static/aoe-shapes.json and docs/generated/aoe-shapes.md

# gear / arcana / pantheon / genus / rotation advice for a character, and its inventory
python -m aion2calc advise "Name" --server Zikel
python -m aion2calc inventory "Name"                                  # the inventory: equipped items and the ones you added
python -m aion2calc inventory "Name" --options aulamus-ring           # what the item can take: enchant limit, roll pool with
                                                                   # ranges, skill options for the character's class
python -m aion2calc inventory "Name" --add aulamus-ring --enchant 8 --roll "Critical Hit=35" --roll "Attack=24" \
                                     --skill Hellfire --note warehouse   # checked against the catalog, as the Gear page does
python -m aion2calc inventory "Name" --edit <id> --enchant 12 --roll "Critical Hit=39"   # the given rolls replace the entry's;
                                                                   # --no-rolls forgets them, --no-skills the options, --note "" the note
python -m aion2calc inventory "Name" --remove <id>

# share a saved fight on a log server (open a2log format) and print the link
python -m aion2calc share 12 --server https://logs.example.com --key a2l_...

# update the local game database (also runs automatically when the app starts)
python -m aion2calc sync

# re-scrape the bundled data (developers; global client via metabot.gg, KR via gamers4.life / A2DIL)
python -m aion2calc refresh
```

Classes: `gladiator templar assassin ranger sorcerer spiritmaster cleric chanter`.

The installed desktop app also takes `--port` (default 8765), `--no-browser` and
`--no-sync` (skip the launch-time database update).

## Encounter catalog refresh

The enemy and dungeon tables come from the community [A2Tools parser](https://github.com/taengu/A2Tools-DPS-Meter). Refresh them independently of item/skill database sync:

```bash
python -m aion2calc catalog-refresh --revision FULL_40_CHARACTER_COMMIT_SHA --out catalog-staging
```

Use a reviewed upstream commit and a new output directory. The command downloads only NPC/dungeon JSON from that commit, validates IDs and row types, rejects duplicate keys and mismatched locale ID sets, and stages all 14 localized tables. It leaves installed mappings intact.

`catalog-audit.json` lists added, removed and changed ID counts per table, with up to 100 changes per table and omitted counts. Review the staged tables for complete changes, especially boss/dummy flags, dungeon links and difficulty. `catalog-source.json` records the upstream commit, check date, record counts, normalized table SHA-256 hashes and original download hashes.

For a release, copy the reviewed `i18n/npcs` and `i18n/dungeons` directories and `catalog-source.json` into `aion2calc/meter/a2parser/data/`, then submit the diff through CI.

### Catalog gaps

```bash
python -m aion2calc catalog-gaps                 # summary on screen
python -m aion2calc catalog-gaps --out gaps.json # the full lists, for reporting upstream
```

Lists what the bundled catalog cannot name, read from the bundled tables and the curated final-boss table only: named dungeon tiers with no curated or derived final boss (a clear there cannot auto-complete until a capture shows the boss), instances with a curated final boss but no dungeon name (reports label these `<Final boss> (instance N)`, marked derived, and this is the list to send upstream), and final-boss codes without a backing NPC record. An instance the name supplement (below) names is marked with that name. The report carries the installed catalog revision and the upstream source commit. No name is ever inferred. Keep source attribution and license obligations. Mapping coverage shows the source commit on desktop and Pages for new reports; older logs may lack this metadata. A community source revision does not establish its applicable game Build ID. No build association, missing portrait, difficulty or miniboss role is invented.

### Name supplement

```bash
python -m aion2calc catalog-supplement --out staged-supplement
```

The community catalog lists the monsters a DPS meter meets. Recordings also hold friendly and neutral NPCs (guards fighting beside the party, merchants, objects) and instances it has no name for (later Transcendence tiers, the Ascension trials, the daily dungeons). Since 0.2.354 the app bundles a name supplement for them, `catalog-supplement.json`, taken from DBAion2's English NPC and dungeon tables (dbaion2.ru): for each id the community catalog has no row for, its name, the NPC's type (Citizen, Etc, ...) or the dungeon's content type and difficulty label. Names only: boss flags, categories, tiers, difficulties and dungeon links stay the community catalog's, and a community row always wins. Since 0.2.355 it also carries the NPC type, without a name, of the codes the community catalog names "???" (573 summons, flags and timers), so a recording labels them *Unnamed summon* or *Unnamed NPC*. The supplement names an NPC or a zone that would otherwise show as a number, and the catalog coverage no longer counts an id it names as unresolved.

The command downloads the two tables, checks their shape (it stops if a row is not the one reviewed), and stages `catalog-supplement.json` with an audit, `catalog-supplement-audit.json`, of the ids added, removed and renamed against the bundled copy, into a new directory. It never overwrites one. Review the audit, then copy the file into `aion2calc/meter/a2parser/data/` for a release.

### Item names

```bash
python -m aion2calc item-names --out staged-item-names
```

The gathering tracker (0.2.358, **Game → Gathering**) records items by number: what a gather gave and what a dungeon's reward cube held. The app bundles `item-names.json` to name them, taken from DBAion2's English item table (dbaion2.ru): each item's name, the game's category (`GATHERRESOURCE` a gathered material, `CRAFTRESOURCE` a crafting material, `CURRENCY`, ...) and grade (Common, Rare, Epic, Unique, ...). The category decides which items count as crafting materials on the Gathering page. Names only: no stat, price or drop data comes from it.

The command downloads the table, checks its shape (it stops if a row is not the one reviewed), and stages `item-names.json` with an audit, `item-names-audit.json`, of the ids added, removed and renamed against the bundled copy, into a new directory. It never overwrites one. Review the audit, then copy the file into `aion2calc/meter/a2parser/data/` for a release.

## Value probe (diagnostic captures)

```bash
python -m aion2calc probe meter-20261015-195911-d72a0e.zip --know 19:59:30=37:cubes --know 20:04:10=38 --know 20:06:00=39
python -m aion2calc probe tcp-payloads.jsonl --know +2:10=412 --know +9:40=433 --window 30 --out probe.json
```

Which undecoded record carries a number you can see in the game: hidden cubes collected, Odyle Energy, a quest or entry counter. Export diagnostics from the Live Meter with *raw TCP recording* on, note the values you see and when (the clock time, an ISO time, epoch seconds, or `+M:SS` after the capture started), and the probe searches every server record near those moments for a field that held exactly those numbers as a byte, a 16- or 32-bit little-endian integer or a varint, then checks how that field behaved across the whole capture. It prints the candidates ranked by evidence (observations matched, agreement of the field's latest value with each observation, how many distinct values the field took, how many records carry it), with a verdict: **strong** (every observation matched, at least three different values, full agreement), **plausible**, or **weak**. Two different values are the minimum for a finding; three or more spread over the session are far better, and a short window (the default is ±20 s) keeps chance matches down.

The probe is read-only and bounded: it never changes the decoder, uses no network, and writes nothing unless `--out` is given. A candidate becomes a decoder rule only after a second, independent capture (another session, other values) confirms the same opcode, offset and encoding, and the record's other fields have been read well enough to know what the number means; the finding then goes into the parser with a test built from the capture. Rows from another program's text protocol on the same interface are skipped; the game server is taken to be the lower, fixed port of a flow (`--server-port` overrides).

## Farming-route catalog

```bash
git clone --depth 1 https://github.com/aion2-interactive-map/aion2-interactive-map /tmp/a2map
python -m aion2calc routes-build --source /tmp/a2map/public/data --revision $(git -C /tmp/a2map rev-parse HEAD)
```

Rebuilds `aion2calc/app/static/farming-routes.json`, the catalog the Maps page (app and website) renders beside the embedded map. Waypoints come only from a source whose terms allow reuse — today the AION 2 Interactive Map's marker data (CC BY-NC 4.0, credited in the catalog with the commit used); the loop order (nearest-neighbour plus 2-opt, starting near a teleport) is computed and labelled as computed. Zones the source does not cover, and gathering or mob routes nobody publishes under reuse terms, carry guide links only and say so. Review the diff before a release: the catalog is bundled and copied to the website.

## Testing

```bash
python -m pytest -q
```

Every push runs the tests and the app in a browser and builds the app on Linux
([CI](../.github/workflows/ci.yml)). A push to a branch builds it on Windows and macOS too only when it changes the
packaging, and runs the Windows desktop check and the site check only when it changes what they look at; a push to
`main` builds on all three, and raising the version there publishes a release. To run every check on a branch, run
the workflow by hand on it (Actions → CI → Run workflow). A run keeps its builds for 3 days (Actions → the run →
Artifacts); a release keeps its own in the GitHub release.

A release needs the Windows and the Linux build. When GitHub has no Mac free it cancels the macOS build after about 15
minutes, and since 0.2.564 the release goes out without it, with a line in its notes
([`tools/release_builds.py`](../tools/release_builds.py)). [*macOS download*](../.github/workflows/mac-release.yml) then
asks for that build again every three hours (or by hand: Actions → macOS download → Run workflow) until a Mac has run it,
and the Release job adds the download, its checksum and the notes. A macOS build that ran and failed still holds the
release back, and is not run again on its own.

## Building the desktop app locally

```bash
python -m pip install . pyinstaller
pyinstaller packaging/aion2calc.spec --noconfirm     # -> dist/aion2calc/ (and dist/aion2calc.app on macOS)
dist/aion2calc/aion2calc --smoke-test                # prints each check, exit code 0 when all pass
```

With `AION2CALC_SMOKE_HTTPS` set to an address, the smoke test also makes one request there through the
app's certificate check ([`aion2calc/tls.py`](../aion2calc/tls.py)). CI's builds set it to the update
check's address, so a build that cannot verify GitHub's certificate fails before it is released.

The Windows installer needs [Inno Setup 6](https://jrsoftware.org/isdl.php):

```bat
"%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" /DAppVersion=0.2.2 packaging\windows\aion2calc.iss
```

An update sets the installed copy (`aion2calc.exe` and `_internal`) aside in `_previous` just before
it copies the new files, puts it back if the update does not finish and deletes it once the new copy is
in place. CI installs the built installer, updates over it, and then makes an update fail at its last
step by holding `unins000.exe` open. Each time it checks that the installed app passes `--smoke-test`.
`/NOLAUNCH` keeps a scripted install from starting the app afterwards.

PuLP's bundled CBC solver runs on Windows and Linux. On macOS, PuLP ships only an Intel CBC, so the
app uses HiGHS instead (the `highspy` package, installed automatically on macOS).

## Releasing

1. Raise `__version__` in `aion2calc/__init__.py`; `pyproject.toml` reads the version from there.
2. Merge to `main`. CI builds, tests and publishes release `v<version>` (a merge that keeps the
   version builds and tests but publishes nothing). To publish without changing `main`, push a tag:
   `git tag v0.2.3 && git push origin v0.2.3`.

Signing the Windows build: [code-signing.md](code-signing.md).

### Presetting the log server for new users

Set the repository variable `A2LOGS_PUBLIC_URL` (**Settings → Secrets and variables → Actions →
Variables**) to the address of the log server your players share fights to, for example
`https://logs.example.com`. Every build then ships a `client.json`, and new users start with that
server selected. A `client.json` placed next to `aion2calc.exe` does the same for one copy:

```json
{"logserver_url": "https://logs.example.com", "visibility": "unlisted"}
```

`"key": "a2l_..."` may be added for people you trust to upload. The preset is used only when the
user has not chosen a server yet.

## Adding or refining a class

Each class needs a loadout in `aion2calc/data/global/loadouts/<class>_l45_global_median.json`
(`python -c "from aion2calc.loadouts import make_all; make_all()"` regenerates all eight
from the live top-player data). `kit/generic.py` works for every class straight from the data. For
best fidelity, copy `kit/sorcerer.py` to `kit/<class>.py` and encode the class's special interactions
(chains, resets, conditional skills); `run.kit_module` picks it up automatically.

## How it works

| Layer | Module | What it does |
|---|---|---|
| Data | `aion2calc/scrape/*`, `aion2calc/data/` | metabot.gg (global client: skills per level, specs, budgets, Daevanion boards, items, titles, live top-player stats), gamers4.life (KR hit counts), A2DIL (KR dummy logs) |
| Model | `model/stats.py`, `model/damage.py` | stat aggregation, crit/double/perfect/multi-hit, damage-boost buckets, elemental and vulnerability multipliers |
| Kits | `kit/sorcerer.py`, `kit/generic.py` | skills as simulator actions; the Sorcerer kit encodes every interaction by hand, the generic kit parses tooltips and spec texts for any class |
| Simulator | `sim/engine.py` | deterministic expected-value event simulation (buffs, debuffs, DoTs, chains, resets, MP, procs with internal cooldowns, combat speed) |
| Optimizers | `opt/rotation.py`, `opt/pipeline.py`, `opt/daevanion.py`, `opt/statweights.py`, `opt/macro.py`, `opt/gear.py` | rotation search, specs, stigmas, per-skill level curves, joint Daevanion + skill-point integer program, stat weights, macro plan, gear advice |
| Output | `report.py`, `report_md.py`, `diff.py`, `render/*` | build.json, Markdown report, board images, build card, planner links, result diffs |
| Database | `db/store.py`, `db/sync.py`, `paths.py` | SQLite catalog + history, launch-time sync from sitemaps, user data overlay |
| Characters | `sources/official.py`, `sources/character.py`, `charopt.py` | official profile import → build + loadout → score as-is → optimize → diff |
| Combat logs | `combat/adapters.py`, `combat/abysslogs.py`, `combat/a2log.py`, `combat/analyze.py`, `combat/logs.py`, `combat/live.py` | log formats and AbyssLogs import, breakdown, comparison with the optimum and top logs, the logs folder, live-source interface |
| Planners | `plan/*` | inventory, best set, goal gear, upgrade path, arcana, pantheon, genus insight, advice |
| Learning | `learn.py` | fights matched to equipped-gear snapshots; calibration of crit curve, rates and skill damage |
| App | `app/server.py`, `app/views.py`, `app/static/*` | local server (stdlib) and the game-styled UI: `app.js` holds what every page shares, `pages/*.js` one page each |
| Desktop app | `launcher.py`, `packaging/*` | app window, single instance, smoke test; PyInstaller and Inno Setup builds |

Formulas, sources, and every assumption: [methodology.md](methodology.md).
