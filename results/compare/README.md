# Class comparison (boss, each class's reported budgets, 2 optimizer iterations per class)

Each class is optimized on its own median global loadout with the highest skill, stigma and Daevanion points and bonus skill levels (gear rolls and arcana cards) its players have reported to the community server: reports, not verified game caps. The planner's bundled presets, offered before a character is imported, are made this way; a character's own optimization uses its own points. The budgets differ by class, so the DPS columns also compare different resources. **Gain** (optimized vs the typical top global build of that class with the same points and bonus levels, same rotation optimizer) is the reliable number. Every class has a hand-written kit (see `aion2calc/kit/`) that models its chains, crowd-control combos, pet and damage-amp buffs, with action times measured from recorded fights where captures exist; the kits' fidelity is shown as the share overlap with Korean A2DIL dummy logs where available. **This is not a class tier list**: absolute numbers depend on each kit's audited assumptions (pet cadence, boss-break uptime, DoT spread) and assume a player doing nothing but damage, but for the Cleric's and the Chanter's heals at their recorded rates in a boss fight.

| Class | Optimized DPS | Typical top build DPS | Gain | KR share overlap | Skill / stigma / Daevanion points | Bonus levels (most on one skill) | Report |
|---|---:|---:|---:|---:|---:|---:|---|
| sorcerer | 60,396 | 38,090 | +58.6% | 75% | 383 / 188 / 417 | 50 (6) | [sorcerer](sorcerer/README.md) |
| chanter | 51,785 | 37,862 | +36.8% | 40% | 383 / 300 / 416 | 76 (13) | [chanter](chanter/README.md) |
| templar | 45,746 | 41,419 | +10.4% | 64% | 383 / 300 / 416 | 70 (9) | [templar](templar/README.md) |
| ranger | 43,193 | 37,371 | +15.6% | 71% | 383 / 276 / 415 | 59 (7) | [ranger](ranger/README.md) |
| gladiator | 37,424 | 36,174 | +3.5% | 44% | 383 / 260 / 416 | 90 (14) | [gladiator](gladiator/README.md) |
| assassin | 35,893 | 32,925 | +9.0% | 69% | 383 / 268 / 438 | 52 (6) | [assassin](assassin/README.md) |
| cleric | 33,912 | 27,352 | +24.0% | 55% | 383 / 116 / 412 | 43 (5) | [cleric](cleric/README.md) |
| spiritmaster | 27,340 | 19,606 | +39.4% | 43% | 347 / 50 / 305 | none reported | [spiritmaster](spiritmaster/README.md) |

The Cleric's boss number includes its heals at the recorded Clerics' rate (4.6 a minute, about 3.4 % of the fight), recorded before Season 2. Since Season 2 Condemnation comes in the windows Chain of Torment and Debilitating Mark open (0.2.529); no recorded Season 2 fight checks it yet.

The Chanter's boss number includes its heals at the recorded Chanters' rate (1.2 a minute, about 1 % of the fight).
