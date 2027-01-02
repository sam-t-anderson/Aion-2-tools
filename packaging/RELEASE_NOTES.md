## The Ludra raid on Hard and Easy (0.2.570)

**The Live Meter now recognizes Abyssal Forge: Ludra on Hard and Easy.** It only knew Normal, so fights on the other two were recorded as "Combat 1", "Combat 2" and so on, with no boss or dungeon name.

- **Bosses, dungeon and difficulty are named** on all three, and killing Eternal Ludra completes the run.
- **Hard has its 10-minute Frenzy timer.** Easy has none, as in the game.
- **97 more NPC names,** mostly event traders and ordinary monsters.

Fights you recorded earlier stay as they were saved.

## Game icons come with the app (0.2.569)

**Items, skills and classes show the icons the app ships with,** instead of asking metabot.gg for each one the first time you see it. They appear sooner, and also when you're offline or the site is down.

- **Season 2's item icons are included:** 185 more items have their icon in the app, such as the Afflicted Bakarma and Ancient Spirit gear.
- **Small icons look smoother.** Large pictures drawn small, such as gear icons, had jagged edges.
- **An icon the app doesn't have** is still fetched once and kept, as before.

## Notes in Roadmap diagnostics always reach the server (0.2.568)

**A capture you saved a note in is now always uploaded.** With Roadmap diagnostics on (Live Meter → Advanced capture → Capture diagnostics), the app used to upload a capture only when it recognized the situation itself. A corridor run on a map it doesn't know could be deleted, along with your note.

- **Closing the app no longer strands an upload.** A capture still waiting when you quit is sent shortly after the next launch, as long as the option is on.
- **The note boxes show an example of what to type,** and the corridor one asks for the time and keys the reworked corridors use. Leave a box empty if the game doesn't show it.

The option stays on between launches until you turn it off, as before. It still works only for accounts the log server's owner approved.

## Better bundled builds, searched with six stigmas (0.2.567)

**The builds the planner offers before you import a character have been searched again with the 23 December patch's six stigma slots.** 14 of the 16 got better.

| Class | Boss | PvP |
|---|---:|---:|
| Assassin | +1.3% | +0.2% |
| Chanter | +14.5% | +7.9% |
| Cleric | +2.5% | no change |
| Gladiator | +12.7% | +13.2% |
| Ranger | +0.6% | +3.2% |
| Sorcerer | +1.7% | no change |
| Spiritmaster | +0.4% | +0.3% |
| Templar | +4.0% | +1.5% |

- **Six stigmas aren't always best.** Only the Assassin's and Templar's boss builds and the Gladiator's and Ranger's PvP builds use all six. The others do more damage with their points in four or five.
- **Bonus skill levels are used fully.** The search stopped placing and moving the levels from gear rolls and arcana cards after four steps, so some builds left levels unspent or on the wrong skills. The community comparison's search has the same fix.
- **The Chanter's and Gladiator's gains are on the optimistic side.** Most of them come from putting 13 or 14 bonus levels, the most any player has reported on one skill, on several skills at once. The typical build they're compared with gets the same levels, so the lead over it hardly changed: 3.5% for the Gladiator's boss build and 36.8% for the Chanter's.

An imported character's own optimization isn't affected: it uses the bonus levels your gear really has.

## The overlay's bars take the colors you choose (0.2.566)

**The meter overlay now draws each class in the color you chose for it.** The native overlay, the default since 0.2.426, ignored the class colors in Settings, so its bars kept their built-in colors whatever you picked. Its bars, emblem rings, class-colored names, player panel and graphs now follow your choice, within a few seconds while the overlay is open.

- **Easier to find:** Settings → Overlay has a new **Player bar colors** section. It shows the colors the overlay really draws. The same colors are still under Appearance → Combat class colors, and also color the combat log review.
- **Only what you choose changes.** Choosing one class's color used to save a color for all nine, and choosing one overlay text's color did the same for every other text. The ones you left alone now stay as they were.
- **Choosing a class's color turns "Use class colors" on,** so the choice always shows.
- **Reset text colors** replaces "Reset number colors". It puts every overlay text back to its own color, not just the numbers. If your overlay's texts changed color when you once picked a single one, this undoes it.
- **The accent color** (Settings → Appearance) now also reaches selected tabs and main buttons, which stayed gold.

If you had already chosen class colors, the overlay starts using them with this version. **Reset class colors** brings back its own.

## Windows and Linux only (0.2.565)

**The app no longer has a macOS version.** It could never be developed or tested on a Mac. GitHub also had no Mac free to build it on since 22 December, which kept three releases from coming out.

- **On a Mac:** 0.2.560 was the last release with a macOS download, and [it stays available](https://github.com/sam-t-anderson/Aion-2-tools/releases/tag/v0.2.560). It gets no more updates, though it may still tell you about new versions. The website and the community logs work in any browser as before.
- **0.2.564's macOS download,** which its notes said would follow, isn't coming.
- **On Windows and Linux** nothing changes.

## Releases no longer wait for a Mac (0.2.564)

**This release also brings what 0.2.561, 0.2.562 and 0.2.563 were to bring.** They never came out: GitHub had no Mac free to build them, and a release needed every build.

- **From 0.2.563:** the Global game's 23 December patch, with a sixth stigma slot, the class changes, halved PvP damage and Dying Dramata's Nest's enrage timers.
- **From 0.2.562:** Korea's and Taiwan's new Artifact Siege and Guardian General Nahma times.
- **From 0.2.561:** a character whose profile marks no stigma as equipped keeps its stigmas, and the optimizer recommends some.

[The full notes for each](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/packaging/RELEASE_NOTES.md) are in the repository.

**New in this version:**

- **Windows and Linux releases go out when GitHub has no Mac free.** The macOS download is added to the same release once a Mac has built it, and the release's notes say so until then.
- **On a Mac, an update is offered once its download is there.**

## The 23 December patch: a sixth stigma, class changes and halved PvP damage (0.2.563)

**The app follows the Global game's [23 December patch notes](https://aion2.plaync.com/en-us/board/update/view?articleId=6b2b7f80792f576aeb6565a1).** Its class data source hadn't caught up with the patch hours after it, so the app applies the changes itself until it does.

- **Six stigma slots.** My Character keeps a sixth equipped stigma, and the planner and the optimizer fill six slots at level 45.
- **Class changes in the boss calculations:**
  - **Sorcerer:** Hellfire and Bittercold Wind −20%; Frost +20%; Delayed Explosion +10%; Flame Arrow, Burst and Pyroclasm +5%.
  - **Cleric:** Noble Aura +50%.
  - **Brawler:** Full Force −15%; Ground Smash +20%; Roundhouse, Cross Hook and Haymaker +10%; Martial Spirit's bonus to Exploding Fist and Ascending Blow is 120%, was 150%.
  - **Spiritmaster:** the Spirits gain more from your Combat Speed.
- **PvP numbers are about half what they were**, because the patch halves PvP damage. Which build is better doesn't change. The community comparisons start again, so old scores aren't ranked against new ones.
- **Dying Dramata's Nest:** the overlay's enrage timer for Decaying Durvati is 5 minutes on Normal and 4 minutes on Hard.
- **A faster stigma search that finds better levels.** For a Brawler with 73 stigma points it took about ten minutes with five slots, and now takes about two with six. In two tests at the same points it also found better levels, worth 0.8% and 4% more DPS.

## Korea's and Taiwan's new siege and Nahma times (0.2.562)

**The Artifact Siege and Guardian General Nahma start earlier in Korea and Taiwan since the 23 December patch**, on the same days as before. The Timers page, the website and the overlay's event strip follow the [Korean](https://aion2.plaync.com/ko-kr/board/update/view?articleId=6b2acfb8792f576aeb65654b) and [Taiwanese](https://tw.ncsoft.com/aion2/board/update/view?articleId=6b2af9b15afb1398135183f4) update notes.

- **Taiwan:** 21:20, was 22:00.
- **Korea:** 21:20, 21:40 or 22:00 by matching group, was 22:00, 22:30 or 23:00. The same patch re-matched the servers, so check the group picker against the notes' table.
- **Taiwan's Nahma card now says _Official schedule_:** the notes give his days (Friday and Sunday) as well as his time.
- **The Global servers' times are unchanged.**

## A character whose profile marks no stigma gets its stigmas back (0.2.561)

**My Character kept no stigma for a character whose official profile marks none of its stigmas as equipped, and the optimizer then recommended none.** A Brawler's profile showed five levelled stigmas with none marked as equipped. The import keeps only the marked ones, so it kept none. The optimizer sets the stigma points to what the profile shows spent, so it found none and skipped the stigma search.

- **The import now takes the highest-levelled stigmas** (as many as the character has slots) when the profile marks none, and says so among the import's notes. A profile that marks its stigmas is read as before.
- **A character whose profile shows no stigma point spent gets its level's stigma points** in the optimizer, so the stigma search runs and recommends stigmas.

## Roadmap diagnostics asks for what only you can see (0.2.560)

**With Roadmap diagnostics on, the Live Meter page now asks for the on-screen values the roadmap waits on, and has a report form for each hands-on test.** Both go to the log server the same private way as the captures.

- **Notes during a capture.** When a capture notes an Abyss Corridor run, the page asks for the Artifact UI's holders and corridor usage time and your Abyss Points (at entry and at the exit); after a teleport, for the Kibelisk's name. A note is saved with the capture, on its clock.
- **Test reports.** The RTSS live test, the Hidden Cube radar live test, an overlay screenshot and the arcana set check each have their own short form. A report carries your answers, the settings the test concerns (no folders or account details) and an optional screenshot (the overlay report needs one).
- **The same on both pages:** the web page and the native app ask the same questions.
- **The status line counts uploads waiting,** captures and reports together.

## Roadmap diagnostics: captures the roadmap waits on, recorded and sent for you (0.2.559)

**A new opt-in under Live Meter → Advanced capture → Capture diagnostics records the situations the roadmap still waits on and sends those captures to the log server, privately.** Several open items need a raw capture of a particular situation, and remembering to record at the right moment is the hard part.

- **Off until you tick it, and kept on this computer only.** It records the game's raw traffic, which holds other players' character names.
- **While it is on, every capture records raw TCP** and the app notes, as they happen: an instance entered from the open world, an Abyss Corridor run, an arena or battlefield match, a party in the open world and an open-world teleport.
- **When the capture stops, one holding any of them is uploaded** to the log server you're signed in to, with your account. A capture holding none isn't uploaded, and its ZIP is deleted unless Record TCP payloads is on too.
- **Only accounts the server's operator approved can upload.** The page says whether yours is. On the server, captures are never published, only the operator reads them, and they are deleted after 60 days.
- **Captures waiting to upload are capped** at 10, or 2 GB, the oldest dropped first.

## The community comparisons' model version catches up (0.2.558)

**The community build comparisons now say which model scored them.** Each comparison names the model version it was scored with. That stayed 0.3.13, from 0.2.355, though the model has changed a lot since: the stagger skills, Multi-Hit, Illusive Clone and the boss parries, Season 2's data and kits for every class with its element damage, the PvP values, the tooltip options and damage over time, and now the boss kits' extra presses. It's 0.3.14 now.

- **The comparisons start fresh once,** with their winners scored under today's model. They would have anyway: the log server's move to a Season 2 analyzer changes every class's data fingerprint. With the version moved before that deploy, the reset happens once, not twice.
- **The bundled PvP builds are the same builds with the same scores,** now labelled with the new model.

## Ambush, Marking Shot and Explosion Trap's extra presses count in boss fights (0.2.557)

**Three skill options that let you press a skill again before its cooldown starts now count in boss fights.** The PvP mode already counted them, but the boss calculations pressed these skills once a cooldown whatever the option said.

- **The Assassin's Ambush:** its level-16 option "+2 consecutive uses" gives three presses a cooldown, each a hit and a Bloodlust stack.
- **The Ranger's Marking Shot** (level-12 option) **and Explosion Trap** (level-16 option): "+1 consecutive use" each, so two presses a cooldown.
- **The Assassin's bundled boss build now takes Ambush at level 20 with its option:** 35,430 boss DPS, up from 33,481. On the previous code the same build scores 33,906, so most of the gain comes from the extra presses. The class comparison's typical Assassin goes from 31,617 to 32,336.
- **The Ranger's bundled build is unchanged.** It doesn't take either option, and pressing Marking Shot a second time doesn't pay in the model: the second press pushes out stronger skills, so the optimizer leaves the option out.
- **Your own character:** if you took one of these options, its extra presses now count in your boss numbers too.

## The field-boss texts fit the Fera bot again (0.2.556)

**0.2.554 made five Abyss bosses' schedule texts too long for the Fera Discord bot.** The bot reads the field-boss reference this app publishes, shows each scheduled boss's text as its timing, and cuts the text at 120 characters. The texts of Watcher Kaira and the three Executors had grown Korean and Taiwanese times, which ran past that limit and don't apply to the bot's Global servers. Argo, the Spirit King's text was 123 characters.

- **The texts are Global-only again,** each 120 characters or fewer: Watcher Kaira and the Executors as before 0.2.554, and Argo's shortened.
- **Korea's and Taiwan's times are unchanged** on the Timers page's cards, where 0.2.554 put them.
- **A test now holds the texts to Global-only and 120 characters.**

## A timer for Argo, the Spirit King, and Korea's group times in the picker (0.2.555)

- **Argo, the Spirit King on the Global servers.** The Timers page and the overlay's event strip now count down to his spawns, daily at 10:30 and 22:30 server time, as the official Global notes of 4 November give them. Before, the times only appeared in the field-boss list. The card shows no window, since the notes say when he spawns but not for how long. Korea and Taiwan get no card, because their notes give no time for him.
- **Korea's group picker names each group's time:** "Group 1 · 22:00", "Group 2 · 22:30", "Group 3 · 23:00". It's then easier to match the time the update notes' table gives your server.
- **Official or community.** A card whose times come from official notes now says *Official schedule*, the rest *Community forecast*.
  - Official: the Global siege and its bosses, and Argo; Korea's and Taiwan's siege and Watcher Kaira; Korea's Guardian General Nahma.
  - Community: the rifts, the Shugo Festival, Dimensional Invasion, the Global Watcher Kaira and Nahma, and Taiwan's Nahma, whose days the notes don't give.

## Korea's and Taiwan's siege and Watcher Kaira times follow the official notes (0.2.554)

**The Timers page and the overlay's event strip now show Korea's and Taiwan's Abyss schedule as their official update notes of 11 November give it.** The bundled schedule still had the times from before that update.

- **Artifact Siege:** it starts at Guardian General Nahma's time on Wednesdays and Saturdays. That's 22:00 in Taiwan (was 21:30). In Korea it's 22:00, 22:30 or 23:00 by matching group (was 21:20, 21:50 or 22:20).
- **Siege Bosses:** gone in Korea and Taiwan. The Executors and the middle layer's bosses that came after the siege were removed, so their card no longer shows there.
- **Watcher Kaira:** spawns at 01:00, 09:00, 13:00 and 21:00 in Korea and Taiwan. The app had every four hours from 00:00, an hour off even before the update.
- **Korea's matching group:** groups 1, 2 and 3 in the app are the three times. The official tables number 21 groups, which take turns at these times and change with each server re-match, so choose the time that week's update notes list for your server.
- **The Global servers are unchanged.** Their siege runs Thursdays and Saturdays at 21:00, with its bosses at 21:30, as in the Global notes of 4 November. The 16 December Abyss Corridor rework, in every region, changes how the corridor is entered and used, not when.
- **The field-boss reference** notes that Korea and Taiwan removed the Executors, and gives Watcher Kaira's Korean and Taiwanese times.

## Mixed runs keep one encounter type (0.2.553)

**A run whose fights have different encounter types is now always filed under the same one.** Such a run is, for example, an open-world stretch with both PvP and PvE fights, or a Nightmare run with a fight the app couldn't verify. These runs are never ranked, but each is still filed under one type, and that type was picked at random. The log server could move a run between PvP and PvE open world, or between Nightmare and unverified, every time it restarted.

- **Now:** the run takes the type most of its fights share, or its earliest fight's on a tie.
- **Rankings don't change:** these runs stay unranked, as before.
- **Checked on 100 recent public uploads:** before the fix, 13 of them filed at least one run differently depending on the restart. After it, every restart files them the same.

## Arcana set bonuses count (0.2.552)

**Your arcana set bonuses now count toward your damage.** Wearing two or four cards of one set gives that set's bonuses, which the app had ignored.

- **What counts:** Primal Vigor (+60 PvE Attack at 2 cards, +150 at 4) and Punishing Overture (+100 PvE Attack and +5% Boss Damage Boost at 4), each "while HP is 70% or more". The app treats that condition as met for a whole boss fight. The other sets' bonuses are defensive, so they don't change damage.
- **Gear & Advice** counts the sets too. Swapping a card that breaks a four-card set loses its bonus, and the arcana advice weighs that against the card's deity stat.
- **Only your own character's numbers change.** The bundled builds and the class comparison carry no arcana cards.
- **Not yet confirmed:** whether the 4-card bonus adds to the 2-card one. The app assumes it replaces it, so four Vigor cards give +150 PvE Attack rather than +210. If your character window shows otherwise, tell us and it's a one-line change.

## The Brawler joins the planner as soon as its top players are tracked (0.2.551)

**The Brawler no longer waits for an app update to join the planner.** It was left out of the class picker whatever the data said. Now, as soon as metabot.gg lists top Brawler players and the app's launch sync has read them:

- **The Brawler appears in the class picker,** planned from its median gear and its top players' typical build.
- **An imported Brawler's report** compares with that typical build too.
- **Its bundled builds and its row in the class comparison** still come in a release, once they've been searched.

On 21 December, metabot.gg had indexed only two level-45 Brawlers in NA East. No other public source lists the skill levels, Daevanion nodes and gear the typical build needs, so this is how the app will pick them up when they appear.

## The Scales arcana slot and Season 2's arcana sets (0.2.550)

**The app now has Season 2's sixth arcana slot, Scales.** Before, an imported Scales card stayed in a slot the planners never read.

- **Your Scales card** now shows on My Character, in Gear & Advice's paper doll and arcana cards, and in the build workspace. Its skill options count toward your bonus skill levels.
- **Its two deity stats both count.** A Scales card carries two at +10 each (Punishment: Destruction and Destiny; Protection: Justice and Life; Indomitability: Life and Destruction), where the other slots' cards carry one at +20. The app showed and counted only the first.
- **The arcana advice** now recommends a variant for all six slots and names Season 2's sets: a Chalice's Time comes in Vigor, Protection or Indomitability, its Space in Magic or Punishment.
- **The slot text was out of date:** Chalice rolls any skill, not only actives. Scales does too.
- **Not modelled yet:** the sets' 2- and 4-piece bonuses, such as Primal Vigor's +150 PvE Attack and Punishing Overture's +5% Boss Damage Boost, which apply only while HP is 70% or more.

## The Marchutan board counts in full, and the Azphel board's PvP damage (0.2.549)

**An imported character's Marchutan board now counts in full.** Season 2 added a seventh Daevanion board, Marchutan, which opens at level 45 and takes a crystal of its own. The app counted only its Attack and Critical Hit and dropped its Accuracy, Weapon Damage Boost and Block.

- **The whole board** raises a typical Sorcerer's boss DPS by about 10%. Weapon Damage Boost is the biggest part: four +1.5% nodes.
- **The optimizer now places your Marchutan points too.** Nothing reports how many Marchutan crystals players have, so it spends the points your character already has on that board, in the best places for your build, instead of leaving those nodes where they are. A build with no Marchutan nodes gets none.
- **The Azphel board's PvP damage counts too:** its PvP Attack, PvP Damage Boost and PvP Evasion count against players. The whole board adds about 11% to PvP DPS. Its PvP Critical Hit doesn't count yet.
- **The bundled builds don't change.** None of them has Marchutan or Azphel nodes.

## Season 2's Heroic items, Heroic titles and the Brawler's skill options (0.2.548)

**The gear planners offer Season 2's Heroic gear.** Season 2 brought a new item grade above Unique, Heroic. The app didn't recognise it on metabot.gg's item pages, so every Heroic item (the new level-45 gear, item levels 110 to 126) was stored with no grade and no slot, and the gear planners never offered it.

- **Heroic titles** were left out of the title list for the same reason. They're read now.
- **The Chanter's skill options were mixed with the Brawler's.** metabot.gg's item pages added a Brawler section to their skill-option tables, and the app read it as more of the Chanter's skills. The Brawler now gets its own pools, and a separator ("◆") no longer counts as a skill.
- **Items read since Season 2 had no category, item level or enhance cap.** metabot.gg's item pages dropped the facts table these came from, so the planners offered such an item at +0 only. They now come from each page's description, which gives the same facts: checked against all 2,024 items that had both, they match exactly.
- **On the first launch of 0.2.548** the database sync reads those Heroic item pages and the titles list again. It fills in the missing facts and removes the separators from the skill options it already stored, without fetching anything. Your other stored items aren't fetched again.
- **The bundled item catalog** (what a new install starts from, and the web build workspace's items) now includes Season 2's items: 2,374 items, 293 of them new, 95 of those Heroic.
- **The bundled arcana skill pools** now include the Brawler and Season 2's three new arcana sets: Indomitability, Protection and Punishment.

## Hellfire's Overheated as a Season 2 recording shows it (0.2.547)

**Only a Hellfire pressed while an earlier one's Overheated is up deals 150% more, and that press uses up the Overheated.** The app had boosted every Hellfire, which overstated the Sorcerer. The first public Season 2 Sorcerer fight settles it.

- **What the recording shows:** of 73 Hellfire presses, the 17 made while an earlier press's Overheated was up (it lasts 7 seconds) hit 2.6 times harder. The press that grants Overheated lands at its base, and so does the press after a boosted one. Other skills don't hit harder during Overheated.
- **The Sorcerer reads lower:**

  | Build | Before | Now |
  |---|---:|---:|
  | Bundled boss build (also the Sorcerer example) | 78,043 | 63,316 |
  | Class comparison's typical top build | 54,113 | 41,888 |
  | Typical build, default priority | 13,692 | 12,936 |

  Hellfire drops from 39% to 25% of the bundled build's damage. A new search found no better build, so the bundled build stays with its numbers updated. PvP numbers don't change.
- **The example's macro is re-planned:** key 2 holds Fire Wall, Element Enhancement and Bittercold Wind; key 3 Frost, Winter's Shackles, Cold Storm and Wish of Concentration; key 4 Blaze and Firestorm; key 5 Delayed Explosion, Frost Burst and Flame Scattershot.
- **The roadmap** now lists what to re-measure once more Season 2 fights are recorded: the Spiritmaster's Spirits' basic attacks, Hellfire's Overheated with more players, and the Brawler's kit. It also lists the arcana set bonuses, which wait on an in-game check.

## Better bundled builds for the Gladiator (0.2.546)

**The Gladiator's bundled builds are the best the optimizer now finds.** The searches run for 0.2.545 found better Gladiator builds. Since they weren't better because of that release's changes, they were left for this one.

- **Boss build:** 33,207 DPS, up from 32,734. Wave Armor goes to level 20 and is pressed early, for its burn and its ×1.5 Experienced Counterstrike and Murderous Burst. Lifestealing Blade drops to level 15. In the class comparison, the bundled build now leads the typical Gladiator build by 4.0% (2.5%).
- **PvP build:** 26,416.6, up from 26,093.0, with Wave Armor at level 19 and Fracturing Rush at level 10.
- **The Spiritmaster's builds were searched again too;** nothing better turned up, so they stay.

## Wave Armor's burn, Enhanced Crimson Flames and Deadshot's level 16 (0.2.545)

**Three damage effects the tooltips give no number for now count.**

- **Wave Armor (Gladiator)** is a burn over its 10 seconds (20 at level 20), ticking once a second like every other burn in the game data. The calculator took it for a single hit. A burn's ticks ignore the boss's Defense, so it now deals about twice what it did when pressed.
- **Enhanced Crimson Flames (Griffon Arrow at level 15, Ranger):** while the burn is on the target, each of the Ranger's hits adds an extra hit, sized and timed from a recorded Ranger who had it: 0.68 of the burn's value, at most once every 0.64 seconds. A Ranger with the arrow at level 15 or higher gains about 8% boss DPS.
- **Deadshot's level 16 (Ranger):** "Extra damage on landing [Deadshot]" now counts at +30%, as the calculator values the other options that give no number.
- **The Ranger's bundled builds now take Griffon Arrow at level 20:** the boss build reads 42,954 DPS (41,778) and the PvP build 18,486.3 (16,564.7). In the class comparison, the typical Ranger build reads 37,406 (29,725), so the bundled build's lead drops from 40.5% to 14.8%.
- **The Gladiator's bundled builds are unchanged** apart from their numbers: its PvP build, which presses Wave Armor, reads 26,093.0 (26,069.8).

## Passive procs no longer multi-hit (0.2.544)

**Procs no longer get the Multi-Hit chance.** In recorded fights, passives' hits and on-hit extra hits never multi-hit, and neither do the attacks of the stigma summons Noble Aura and Supporting Fire's orb. The calculator still gave them all the Multi-Hit chance, so it counted them slightly high.

- **Still multi-hit:** the Cleric's Empyrean Lord's Grace (26% of its recorded hits, like the Clerics' own skills), and the Spiritmaster's Spirits, whose skills and basic attacks multi-hit as often as pressed skills.
- **Every class reads a little lower.** The Ranger drops most: its bundled boss build goes from 42,303 to 41,778 DPS (−1.2%) and its PvP build from 17,006.7 to 16,564.7 (−2.6%), because Supporting Fire's orb and its passives had Bow of Blessing's Multi-Hits too. The Gladiator's builds drop 0.3–0.4%, every other class's under 0.2%.
- **The bundled builds are the same builds,** with their numbers recomputed. New searches for the Ranger's boss and PvP builds found nothing better.
- **Correction to 0.2.543:** with Jointstrike: Corrode the typical Spiritmaster read 15,875 boss DPS, not 15,867, and up to +5.2% at level 20, not +5.0%. Those two figures were measured before Corrode's last change, which lands the Spirit's joint attack after Corrode takes hold.

## The Spiritmaster's Jointstrike: Corrode counts what it does for the Spirits (0.2.543)

**Jointstrike: Corrode now counts its effect on the Spirits, and boss fights press it.** Before, the calculator counted only its hit and burn, so pressing it looked like a loss and the default rotation skipped it, though recorded Spiritmasters press it in most boss fights.

- **The Spirits hit harder while Corrode lasts:** 10% more, 25% from level 5, for 20 seconds (30 from level 20). The Spirit's joint attack counts too.
- **It's pressed just before the summons,** so the Spirits' first skills land inside it. Its press time is now 0.35 seconds, measured from recorded fights, in place of a 1-second estimate.
- **The typical Spiritmaster** goes from 15,855 to 15,867 boss DPS with Corrode at its level 1, and gains up to 5.0% at level 20.
- **The bundled boss build** now takes Corrode at level 7: 27,098 DPS, up from 25,125.
- **The class comparison's typical builds:** the Spiritmaster's reads 19,543 (18,668 before). The Chanter's is corrected to 33,255 (33,439): 0.2.542 changed its default rotation, which that figure's rotation search starts from, but the figure wasn't recomputed. The Spiritmaster's had gone stale the same way since 0.2.538.

## Boss fights press the cooldown skills players press (0.2.542)

**Some skills were never used in the calculator's default boss rotation, because a skill that's always ready sat above them.** They're now pressed on their cooldowns, where recorded players press them. The default rotation is what the typical builds, a character's current rotation and the class comparison's typical builds use; the optimizer finds its own order.

- **Gladiator:** its damage stigmas, such as Lifestealing Blade. The typical Gladiator's boss DPS goes from 11,976 to 12,176.
- **Spiritmaster:** Flame Blessing, from +0.2% at level 1 to +6.1% at level 20.
- **Chanter:** Guardian Blessing, every 120 seconds instead of once a fight (+3.0%).
- **The bundled builds don't change:** the optimizer's own rotations already pressed these skills. In each class page's default rotation, the typical builds read higher: the Gladiator's 30,715 (30,414) and the Chanter's 28,469 (26,977).
- **Still left out:** Tenaciousness, which players press for its invincibility, something a damage rotation doesn't value; and Jointstrike: Corrode, whose Spirit attack and Spirit damage bonus aren't modelled yet.

## The Sorcerer example matches the class comparison again (0.2.541)

**The Sorcerer example the planner and the log review show before you import a character now uses the class comparison's current boss build.** It still had the build from before 0.2.540, with numbers that counted Fire Wall's and Cold Storm's burns ten times over.

- **Its numbers:** 78,108 boss DPS (78,525 before), with Soul Freeze in place of Assault Bombardment.
- **Its rotation:** Hellfire is the one manual key, held to a level-3 charge, and four macro keys hold the rest.

## Burns, bleeds and poisons count everywhere (0.2.540)

**Damage over time now counts in PvP, and the Sorcerer's Fire Wall and Cold Storm burns are fixed in boss fights.**

- **What was missing:** the PvP mode reads every skill from its tooltip, and boss fights read some skills the same way. That reading counted no damage over time at all. It now counts the burns of 12 skills: Drill Dart's Bleed and Griffon Arrow's Crimson Flames (Ranger), Fire Wall and Cold Storm (Sorcerer), Jointstrike: Curse, Cursed Cloud and Jointstrike: Corrode (Spiritmaster), Chain of Torment, Debilitating Mark, Earth Punishment and Voice of Doom (Cleric), and Apply Poison (Assassin).
- **How a burn counts:** the tooltip's number is the burn's total, spread over its ticks. A 10-second burn deals a tenth of it every second, which is what recorded fights show. Options that lengthen a burn add ticks; options that halve its interval make it tick twice as often.
- **Passives that need a burning target,** Concentrated Fire (Ranger) and Consecutive Countercurrent (Spiritmaster), now fire only while a burn is on the target. PvP used to count them on half your attacks.
- **The Sorcerer's Fire Wall and Cold Storm burns were ten times too strong in boss fights:** each tick dealt the burn's whole total. The typical Sorcerer's boss DPS goes from 14,887 to 13,703. Enhanced Embers' and Enhanced Frostbite's extra hits don't change; recorded fights show them at the size the calculator already used.
- **Boss fights now press Griffon Arrow,** as recorded Rangers do, now that its burn counts.
- **The bundled builds:**
  - **Sorcerer, boss:** searched again, 78,108 DPS (78,525 before; the old build reads 74,000 with the fix).
  - **Ranger, boss:** 42,303 DPS, with the same stigmas as before (41,946).
  - **PvP, weighted DPS:** Assassin 19,322.9 (18,724.3), Ranger 17,006.7 (16,422.1), Sorcerer 24,261.1 (23,798.7), Spiritmaster 50,136.7 (50,410.5), Cleric 16,322.9 (14,642.8). The Cleric's PvP build now uses Earth Punishment and Voice of Doom, and the Sorcerer's Fire Wall.
- **Still not counted:** Wave Armor's damage over time (its tooltip gives no interval), and options without a number, such as Griffon Arrow's Enhanced Crimson Flames.

## Supporting Fire fires its orb's shots (0.2.539)

**The Ranger's Supporting Fire now works as its tooltip says, and boss fights use it.** It was counted as a single hit per use, and boss fights never used it at all.

- **The orb:** for its 15 seconds (30 from level 10), it fires Wind shots at the rate recorded Rangers' orbs did: about 0.8 shots a second at its 25% chance, and 1.2 at 50% (level 5 and up). From level 20 every shot is a Critical Hit. Its shots don't set off your on-hit passives. This applies in boss fights and in PvP.
- **Boss fights now press it.** It sat behind Tempest Shot, which is always ready, so it never came up. Recorded Rangers press it in most boss fights.
- **The typical Ranger** carries it at level 1: boss DPS goes from 14,505 to 14,733.
- **The Ranger's bundled builds now use Supporting Fire at level 20:** 41,946 boss DPS, up from 39,535, and 16,422.1 weighted PvP DPS, up from 12,957.7. The class comparison's typical Ranger build reads 29,707, up from 26,806.
- **Not yet counted: Griffon Arrow's burn.** The calculator doesn't read damage over time from tooltips yet, so only Griffon Arrow's first hit counts, and boss fights still don't press it by default.

## Flame Blessing and Noble Aura work as their tooltips say (0.2.538)

**Two stigmas were counted as a single hit per use, and now work as their tooltips describe.** Both changes apply in boss fights and PvP.

- **Flame Blessing (Spiritmaster):** a buff that, for its duration, gives each of your attacks a chance to deal extra Fire damage. Its level-20 option halves the time between those hits. Its Critical Hit options count while the buff lasts.
- **Noble Aura (Cleric):** a summon that attacks your target every 2 seconds for 5 minutes, or every second from level 20. Its "+200 Aura Critical Hit" applies to each attack. Its attacks don't set off your on-hit passives, and it isn't summoned again while it's out.
- **The typical Cleric** carries Noble Aura, as top players do: boss DPS goes from 9,623 to 10,702.

- **The Cleric's bundled builds now use Noble Aura:** 30,755 boss DPS, up from 29,050, and 14,642.8 weighted PvP DPS, up from 11,599.2. The class comparison's typical Cleric build reads 26,872, up from 24,996.
- **The Spiritmaster's bundled PvP build now uses Flame Blessing:** 50,410.5 weighted PvP DPS, up from 49,287.2. Part of that gain comes from the re-optimization rather than from Flame Blessing.

## Boss fights read the skill options the PvP mode learned (0.2.537)

**Skills a class's boss calculation doesn't model by hand now count their options too.** Those skills are read from their tooltips, the same way the PvP mode reads every skill, and that reading now takes the options 0.2.536 taught the PvP mode.

- **Skills affected:** Wave Armor's ×1.5 Experienced Counterstrike and Murderous Burst (Gladiator), Tenaciousness's +20 % Attack, Flame Blessing's Critical Hit options (Spiritmaster), Noble Aura's +200 Critical Hit (Cleric), and Guardian Blessing's ×1.5 Wind's Promise (Chanter).
- **Raised the way the boss calculation models them:** Experienced Counterstrike as a Front Attack Damage Boost, and Murderous Burst's and Wind's Promise's hits through their own code.
- **Most numbers unchanged:** the bundled boss builds as saved, and each class's typical build at its default levels, give the same DPS. Those builds have these skills below their options' levels or never use them.
- **The Chanter:** re-optimized, its bundled boss build now uses Guardian Blessing: 45,258 boss DPS, up from 42,510. The class comparison's typical Chanter build, at the reported skill budgets, has Guardian Blessing at level 15 and reads 33,439, up from 31,919. Re-optimizing the Gladiator's, Cleric's and Spiritmaster's boss builds found nothing better from these options.
- **In PvP,** Marking Shot's "+10% Perfect Chance for the duration" now counts for its 10 seconds. The Ranger's PvP build reads 12,957.7 weighted PvP DPS, up from 12,949.4.

## PvP reads the skill options it missed (0.2.536)

**The PvP mode now counts the skill options and buffs that change damage which it didn't read before.** It reads options from their wording, and Season 2's wording often didn't match. Boss numbers don't change.

- **Skill options:** "+50% Multi-Hit Chance on hit", "Lands as a Critical Hit", "+20% skill speed", "+30% skill Critical Hit" and "+300 skill Critical Hit", and timed buffs such as Shadowstrike's "+20% caster Critical Damage Boost for 10s".
- **Buff options, while the buff lasts:** for example Zikel's Blessing's +5 % PvP Damage Boost and full Multi-Hits, Bow of Blessing's, Illusive Clone's and Tempest's Call's, and every "x1.5 [passive] effect", such as Guardian Blessing's Wind's Promise or Wave Armor's Murderous Burst.
- **Buffs PvP left out entirely:** Lunge Stance, Swift Contract, Power of the Storm and Element Enhancement. Light of Protection and Undefeated Mantra now count as always-on auras (+7.5 % PvP Damage Boost at level 20).
- **Still not counted in PvP:** options that need something the PvP mode doesn't track, such as Furor stacks, Stealth, Inspiration, Impact-type statuses, damage over time and back attacks. Also "Remove cooldown", extra strikes, area changes, the summons' options, Accuracy, and effects on the enemy.
- **The eight classes' bundled PvP builds are searched again** (weighted PvP DPS below). Most of the gain comes from the buffs they can now use: for example, the Chanter's PvP build now takes Undefeated Mantra, Guardian Blessing and Power of the Storm, and the Sorcerer's takes Element Enhancement.

| Class | Before | Now |
|---|---:|---:|
| Gladiator | 20,879.2 | 26,182.3 |
| Templar | 14,563.3 | 15,375.7 |
| Assassin | 14,930.1 | 18,724.3 |
| Ranger | 10,852.2 | 12,949.4 |
| Sorcerer | 16,921.2 | 23,798.7 |
| Spiritmaster | 49,039.0 | 49,287.2 |
| Cleric | 9,257.5 | 11,599.2 |
| Chanter | 23,662.8 | 38,353.8 |

## PvP models four more passives, and stops overcounting Critical Damage Boost (0.2.535)

**The PvP mode now models four class effects it had left out.** The boss fights already modelled them.

- **Cleric, Prayer of Amplification's options:** for the prayer's duration, +10 % PvP Damage Boost (level 5), Empyrean Lord's Grace half again, its hit included (level 10), Earth's Grace half again (level 15) and +15 % Attack (level 20).
- **Gladiator, Murderous Burst:** its hit and Critical Damage Boost at five Menace stacks.
- **Assassin, Exploit Weakness:** its chance of +Attack and its clones on a Critical Hit.
- **Sorcerer, Fire Mark:** Fire attacks mark the target, and Fire damage on a marked target can deal extra Fire damage. **Blaze can now be used in PvP:** it needs a marked target, and nothing marked one before.

**PvP numbers were too high for four classes.** Four passives' Critical Damage Boost also counted as a general Damage Boost of the same size: the Assassin's Assault Stance, the Ranger's Hunter's Resolve, the Cleric's Earth's Grace and the Chanter's Wind's Promise (15 to 19 % at typical levels). Boss numbers were not affected.

- **Still missing from PvP:** some stigma options that add damage, such as Zikel's Blessing's +5 % PvP Damage Boost and Illusive Clone's +20 % Critical Damage Boost. The PvP mode doesn't read them yet.
- **The six classes' bundled PvP builds are searched again** (weighted PvP DPS below).

| Class | Before | Now |
|---|---:|---:|
| Gladiator | 18,315.6 | 20,879.2 |
| Assassin | 17,187.7 | 14,930.1 |
| Ranger | 13,412.8 | 10,852.2 |
| Sorcerer | 14,764.8 | 16,921.2 |
| Cleric | 9,301.6 | 9,257.5 |
| Chanter | 27,444.1 | 23,662.8 |

## PvP counts four passives' hits it had missed (0.2.534)

**The PvP numbers now count the hits of four passives they had always left out:** the Cleric's Empyrean Lord's Grace, the Sorcerer's Vitality Evaporation, and the Spiritmaster's Corrode and Consecutive Countercurrent. Their tooltips are worded in ways the PvP mode didn't recognise.

- **Boss numbers don't change:** the boss fights already counted all four.
- **Empyrean Lord's Grace in PvP:** an Earth hit on every attack, once a second, at two-thirds of its tooltip, since Season 2 raised only its PvE damage.
- **Vitality Evaporation in PvP:** it counts while the target's HP is above its threshold (70 % at level 1, down to 51 % at level 20), and the PvP mode's stand-in target always is, as the training dummy is. In a real fight it stops once your opponent drops below that.
- **Not counted in PvP yet:** Prayer of Amplification's level-10 option, which raises Empyrean Lord's Grace by half while it lasts.
- **The three classes' bundled PvP builds are searched again** (weighted PvP DPS below).

| Class | Before | Now |
|---|---:|---:|
| Sorcerer | 12,283.6 | 14,764.8 |
| Spiritmaster | 48,473.8 | 49,039.0 |
| Cleric | 8,047.0 | 9,301.6 |

## Zikel's Blessing and Lunge Stance last their tooltip's time (0.2.533)

**The Gladiator's Zikel's Blessing and Lunge Stance now last as long as their tooltips say.** The app gave both a fixed 20 seconds at any stigma level. Their tooltips give 10 seconds at level 1, rising to 20 seconds at level 20.

- **A build with either stigma below level 20 reads lower:** the typical Gladiator, with Zikel's Blessing at level 12 (15.5 seconds), goes from 12,175 to 11,976 boss DPS.
- **The bundled builds don't change:** they have Zikel's Blessing at level 20 already.

## PvP numbers use PvP damage again (0.2.532)

**The PvP mode now uses each skill's PvP damage.** Season 2 changed many skills' damage in PvE only, and a tooltip shows the PvE value. Since each class moved to Season 2, the app's PvP mode had read those PvE values, so PvP numbers were off: the Spiritmaster's Elemental Fusion counted 35 % low, and the Cleric's main skills up to 60 % high.

- **What changed:** for every skill the 16 December notes changed in one mode only, the PvP mode now takes its value from before Season 2, or the notes' own PvP change where they give one. Judgment, Burst Arrow and Winter's Shackles have their own PvP changes; Arrow Scattershot and Frost Burst changed in PvP only.
- **Which skills:** 31 skills across the eight classes; the methodology lists each with its factor.
- **The bundled PvP builds are searched again:** the Spiritmaster's is back to its level before Season 2, and the Cleric's close to its own (weighted PvP DPS below).
- **PvE numbers don't change.**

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

## Windows releases are no longer code-signed (0.2.531)

**The Windows installer and the app are no longer code-signed.** The code-signing service was stopped, so releases go out unsigned. No release had gone out since 0.2.515, because signing failed; this one carries everything merged since then.

- **Installing:** Windows SmartScreen may say "Windows protected your PC". Choose **More info**, then **Run anyway**.
- **Smart App Control:** with Windows 11's Smart App Control on, Windows blocks the app outright, so it can't be installed.
- **Checking a download:** compare its SHA-256 with the one in these notes or in `SHA256SUMS.txt`. The app's own updates check this for you, as before.

**Also in this release** (the notes of each are in the app's release notes):
- **Season 2 for every class:** the Chanter, Assassin, Gladiator, Templar, Ranger, Sorcerer, Spiritmaster and Cleric now use Season 2's values (0.2.518–0.2.529), with Season 2's elements in the damage model (0.2.524).
- **Imported Brawlers are scored** on My Character (0.2.530).
- **Season 2's dungeons:** their last bosses and Frenzy timers (0.2.517).
- **The database sync reads metabot.gg again** (0.2.516), and the bundled builds load again (0.2.520).
- **No more links to a Discord server** (0.2.526).

## Imported Brawlers are scored (0.2.530)

**You can now import a Brawler on My Character.** Its current build is scored, and the optimizer finds the best build for its gear and points, as for the other classes. Until now, importing a Brawler only said the class wasn't modelled.

- **What the model is built from:** the Brawler's Season 2 skill values from metabot.gg, and the top ten Korean training-dummy runs for how the class plays. Rampage stays up the whole fight, the Roundhouse and Flurry chains fill in, Chain Fist comes round after Roundhouse's hits, and Ascending Blow is saved for Martial Spirit.
- **Not yet checked against the global game:** no global Brawler fight has been recorded, and the page says so.
- **No typical build to compare with:** metabot.gg tracks no Brawler players yet. An imported Brawler's results have no typical top build beside them, and the class picker, the bundled builds and the class comparison still leave the Brawler out.
- **Not modelled yet:** Sweeping Kick and Focused Block, which need the boss's attacks to Block; Shoulder Tackle, which hits after a Dodge; Rage itself, so Full Force counts at its lowest damage; and the class's defences and healing.
- **Kept up to date:** the launch sync now updates the Brawler's class data.

## The Cleric on Season 2 (0.2.529)

**The Cleric's calculations now use Season 2's values**, the eighth and last class the calculator models. The model follows the 16 December patch notes:

- **Condemnation** is usable for 3 seconds after Chain of Torment and 2 seconds after Debilitating Mark, no longer while Chain of Torment's damage lasts. Its level-12 option is +300 skill Critical Hit, and its level-16 option removes its cooldown, so with it Condemnation is pressed back to back while a window lasts.
- **Without the level-16 option**, Condemnation's 3-second cooldown allows one press a window. The app then holds Debilitating Mark until Condemnation will be back before that skill's window closes. That's what a player does by hand; a macro, which presses each skill as soon as it's ready, doesn't.
- **Earth Punishment** no longer makes Condemnation crit. Its level-5 option makes its damage over time tick twice as often.
- **Radiant Benediction** adds All Element Damage Boost (0.3 % a level) for 10 seconds on landing an attack, so it's up almost all the time.
- **Damage:** Earth's Retribution and its chain, Condemnation and Empyrean Lord's Grace deal about 50 % more, Divine Aura 60 %, Bolt 30 %, Judgment Thunder and Divine Punishment 20 % and Noble Aura 10 %, all from the data. Light of Protection gives 5 points less PvE Damage Boost.
- **Elements and smaller changes:** the attacks deal the Earth or Wind damage their tooltips name. Debilitating Mark's animation is 30 % faster, and Assault Mark takes no cooldown reduction and casts 50 % faster.

The optimizer's best boss build for the median level-45 loadout reads 17,328 DPS, about the same as before Season 2 (17,078). Condemnation falls from 46 % of it to 12 %, and the other skills' higher damage makes up for it. That loadout's Condemnation is level 14, short of the no-cooldown option at 16; at 16 with that option, the typical build reads about 30 % higher. No recorded Season 2 Cleric fight is available yet to check these numbers against.

The Cleric's bundled builds in the planner are searched again on Season 2's data: 29,050 boss DPS (29,700 before) and 11,416.7 PvP (8,062.8). With the bonus skill levels players have reported, the boss build reaches Condemnation's no-cooldown option. The PvP number rises because the app's PvP model reads the skills' PvE values, and Season 2 raised only the Cleric's PvE damage; a fix to the PvP model for every class is still to come.

Every class the calculator models now reads Season 2's data, so the launch sync keeps all of their class data up to date from metabot.gg again.

## The Spiritmaster on Season 2 (0.2.528)

**The Spiritmaster's calculations now use Season 2's values**, the seventh class. The model follows the 16 December patch notes:

- **Summons** come back every 10 seconds instead of 15.
- **Dimensional Control** no longer waits for a Spirit's skill: it has a 30-second cooldown, and using it doubles your Spirits' Combat Speed for 7 seconds (9 with its level-8 option). The app counts what a Spirit does in that time twice.
- **Spirit's Descent** is now All Element Damage Boost (5.3 % at level 1, up to 11 %) for 10 seconds after any summon, so it is up almost all the time. While it lasts, Elemental Fusion deals double damage and Element Unification's Critical Damage Boost counts 1.5 times.
- **Elemental Fusion** deals about 35 % less on its own, as the data has it, before that doubling.
- **Spirit Revitalization** now shortens only the Ancient Spirit's cooldown, and the Ancient Spirit's level-10 option takes 30 seconds off it.
- **Joint attacks** (Jointstrike: Curse, Jointstrike: Destructive Attack) now use the values of the Spirit actually present. The app used to take a fixed one, and for Destructive Attack it was the Fire Spirit's value counted as the Water Spirit's.
- **Elements and smaller changes:** the skills deal the Fire, Wind, Earth or Water damage their tooltips name. Assault Terror takes no cooldown reduction and casts 50 % faster.

The optimizer's best boss build for the median level-45 loadout reads 23,815 DPS, 44 % above the same search before Season 2 (16,550). Elemental Fusion makes up 29 % of it. No Season 2 Spiritmaster fight has been uploaded yet to check it against.

The Spiritmaster's bundled builds in the planner are searched again on Season 2's data: 25,125 boss DPS (17,205 before) and 30,902.8 PvP (48,410.1). The PvP number falls because the app's PvP model reads the skills' PvE values, and Season 2 cut Elemental Fusion's PvE damage only; a fix to the PvP model for every class is still to come.

## The Sorcerer on Season 2 (0.2.527)

**The Sorcerer's calculations now use Season 2's values**, the sixth class. The model follows the 16 December patch notes:

- **Hellfire** grants Overheated for 7 seconds and deals 150 % more while it lasts. The app takes it that every Hellfire lands in the Overheated its own use grants, on a base about 20 % lower than before. The game doesn't say so outright; Korean players' logs fit it.
- **Bittercold Wind** is a 1-second summon of 20 hits that together deal its tooltip's damage. Its level-8 option adds 20 % damage on a single target, and its level-16 option takes 20 seconds off Frost's cooldown.
- **Winter's Shackles** has a 45-second cooldown, and its level-8 option grants Winter's Fragments: +7 % PvE Damage Boost and +7 % Water Element Boost for 10 seconds. Winter's Illusion deals 150 % more to a target with Frost.
- **Glacial Smite** deals extra Water damage to a target with Frost, and **Cold Snap** also triggers on Frostbite.
- **Elements:** Grace of Enhancement, Vitality Evaporation, Lumiel's Space and The Depths deal Fire damage.
- **Smaller changes:** Firestorm, Blaze and Grace of Enhancement deal more, from the data. Enhanced Embers deals 20 % more. Assault Bombardment takes no cooldown reduction and casts 50 % faster.
- **A fix from before Season 2:** the app counted Bittercold Wind at about a fifth of its damage. Recorded fights show each hit dealing about what the new tooltip gives it.

The optimizer's best boss build for the median level-45 loadout reads 34,719 DPS, against 20,544 before Season 2. Hellfire makes up a third of it, so most of the rise depends on the Overheated reading; with the other reading the build would read about a fifth lower. No Season 2 Sorcerer fight has been uploaded yet to check it against.

The Sorcerer's bundled builds in the planner are searched again on Season 2's data: 78,525 boss DPS (49,658 before) and 14,256.9 PvP (10,485.9).

## No more links to a Discord server (0.2.526)

**The app and the website no longer link to the Discord server.** Gone from the app, in both the native window and the web interface: the Discord button in the header, the welcome card's "Join the Discord" link and Settings → Community. The website's pages no longer have a Discord link in their menu or the home page's footer, and the README, the contributing guide, the code of conduct and the accessibility page point to GitHub instead. The security policy keeps GitHub's private vulnerability reports as the way to reach the maintainers.

Signing in with Discord, the Fera Discord bot and streaming the overlay to Discord work as before.

## The Ranger on Season 2 (0.2.525)

**The Ranger's calculations now use Season 2's values**, the fifth class and the first whose damage has an element. The model follows the 16 December patch notes:

- **Elements:** the Ranger's arrows deal the Wind, Fire or Earth damage their tooltips name, so All Element Damage Boost now raises them.
- **Precision** (Marking Shot) adds +5 % All Element Damage Boost. **Burst Arrow** is used while Precision is up, no longer on a Slowed target, and grants **Inspiration**: +20 % All Element Damage Boost for 5 seconds, 7 with its level-16 option.
- **Explosive Arrow** waits for Inspiration. In it, it deals 50 % more (100 % from stigma level 10) and opens Arrow Scattershot for 3 seconds even without a stagger, and the app presses it then.
- **Barrage:** each Arrow Scattershot hit adds +1 % All Element Damage Boost for 5 seconds, up to 10 stacks.
- **Smaller changes:** Bow of Blessing has a 60-second cooldown. Vaizel's Authority at stigma level 15 multiplies Hunter's Resolve's Critical Damage Boost. Assault Smite takes no cooldown reduction and casts 50 % faster. Snare Shot's Slow lasts 3 seconds. Ambush Kick's stigma-level-10 option grants Stealth instead of a shield.
- **A fix from before Season 2:** Vaizel's Authority and Bow of Blessing lasted 20 seconds at every stigma level. They now last their tooltip's time: 10 seconds at level 1, up to 20 at level 20.

The optimizer's best boss build for the median level-45 loadout reads 17,924 DPS, 37 % above the same search before Season 2 (13,099). Deadshot, Tempest Shot and Burst Arrow make up 41 % of it. No Season 2 Ranger fight has been uploaded yet to check it against.

The Ranger's bundled builds in the planner are searched again on Season 2's data: 39,535 boss DPS (21,779 before) and 15,905.1 PvP (13,197.7). The boss build's jump comes from its high stigma levels: Explosive Arrow at level 20 is pressed 13 times in a 3-minute fight, and each of its Arrow Scattershot windows, with Arrow Scattershot's level-16 option, takes about 9 seconds off every active skill. That option's "Mastery skills" are taken to be the active skills, which the game doesn't confirm.

## Season 2's elements in the damage model (0.2.524)

**The damage model now handles all four elements, ready for the elemental classes' Season 2 updates.** Season 2 gives more of the Sorcerer's, Spiritmaster's and Cleric's skills an element, and gives the Ranger, Spiritmaster and Cleric buffs that raise All Element Damage Boost:

- **Skill elements** are now read from the tooltips: Fire, Water, Wind or Earth.
- **The damage multiplier:** an elemental hit gets its own element's boost plus All Element Damage Boost. A hit with no element, such as the melee classes', gets neither.

No class's numbers change yet. The Ranger, Sorcerer, Spiritmaster and Cleric switch this on with their own Season 2 updates.

## Fewer GitHub Actions minutes (0.2.523)

**The repository's automated checks use far fewer GitHub Actions minutes.** Nothing in the app changes.

- **Branch pushes** build the app on Linux only. They build on Windows and macOS too only when they change the packaging (a macOS minute counts ten times, a Windows one twice). The Windows desktop check and the site check run only when a push changes what they look at.
- **Pushes to main** build on all three systems for the release, and no longer repeat the desktop and site checks their branch ran.
- **The asset refresh** runs weekly, on Thursdays, instead of daily and after every data change. It no longer stops on a conflict between its own collections.

## The Templar on Season 2 (0.2.522)

**The Templar's calculations now use Season 2's values.** The model follows the 16 December patch notes:

- **Judgment** can be pressed three times per cooldown, on a 7-second cooldown, and does about 30 % more damage. Shield Smite and Doom Shield open it for 5 seconds and reset its cooldown. Warding Strike and Shield Rush no longer open it.
- **Judgment's options:** the level-8 option adds damage to each consecutive press. The notes give 25–100 %, which the app takes as 25 % more per press after the first. The level-12 option is +30 % skill Critical Hit (no longer a certain Critical Hit). The level-16 option adds two presses, and Power of Judgment after three in a row: +20 % Attack and +10 % Front Attack Damage Boost for 10 seconds.
- **Doom Shield** waits until a Judgment window's presses are spent, so its reset gives a fresh set instead of wasting the rest. That is about 2.4 % more damage.
- **Punishment** is an instant press now, no longer charged. Its level-8 option gives +50 % Multi-Hit Chance.
- **Smaller changes:** Shield Smite has a 7-second cooldown and Warding Strike a 45-second one. Punishing Strike does about 10 % less. Vicious Strike's option takes 1 second off Warding Strike's cooldown. Assault Fury takes no cooldown reduction and casts 50 % faster.

The optimizer's best boss build for the median level-45 loadout reads 21,053 DPS, 4 % above the same search before Season 2 (20,263). Judgment makes up 37 % of it. No Season 2 Templar fight has been uploaded yet to check it against.

The Templar's bundled builds in the planner are searched again on Season 2's data: 44,018 boss DPS (35,686 before), with Judgment's level-16 option, and 16,504.8 PvP (15,427.2).

## The Gladiator on Season 2 (0.2.521)

**The Gladiator's calculations now use Season 2's values**, the third class after the Chanter and the Assassin. The model follows the 16 December patch notes:

- **Furor** (the patch notes' Frenzy): Mocking Blade, Rush Strike and Rage Burst grant it for 5 seconds on hit, and Ruinous Blow for 10 seconds in place of Prepare for Battle. Each stack gives +20 % PvE Damage Boost and +3 % Front Attack Damage Boost, up to two stacks.
- **Overhead Slam** has no cooldown now and deals about half its damage before. On a boss you can press it only while Furor lasts, so the app does the same. Rush Strike and Mocking Blade wait for Furor's last second to renew it, as a player keeping it up would.
- **Overhead Slam's options:** the level-12 option gives +30 % skill Critical Hit, no longer a certain Critical Hit. The level-16 option adds damage while you have two Furor stacks; the game gives no number, so the app takes 30 %.
- **Ruinous Blow** has a 40-second cooldown and costs 100 MP. Its level-8 option gives a second press per cooldown, and Rending Blow's level-16 option takes 1 second off its cooldown on hit.
- **MP:** Mocking Blade restores 100 MP and Aerial Snare 150, where both cost MP before. Rending Blow and Smashing Blow cost 50.
- **Rage Burst's** level-20 option now cuts the boss's PvE Damage Tolerance by 10 % for Wounded's 20 seconds. Assault Strike takes no cooldown reduction and casts 50 % faster.
- **Damage changes** come with the data: Keen Strike's chain does about 30 % more, Rending Blow and Ruinous Blow about 20 % more, and Rush Strike double. Zikel's Blessing has a 60-second cooldown.
- **The live meter** no longer counts Mocking Blade's and Aerial Snare's MP restores as healing. Rending Blow's and Heart Gore's old MP restores are still left out of fights recorded before Season 2.

The optimizer's best boss build for the median level-45 loadout reads 18,683 DPS, 34 % above the same search before Season 2 (13,949). Overhead Slam and Upward Strike make up 36 % of it. No Season 2 Gladiator fight has been uploaded yet to check it against.

The Gladiator's bundled builds in the planner are searched again on Season 2's data, since their option wording changed: 32,824 boss DPS (31,875 before) and 20,470.6 PvP (17,486.5).

## The bundled builds load again, and the typical builds keep their Daevanion nodes (0.2.520)

**The planner's bundled builds for the Chanter, Ranger and Assassin load again.** These are the builds offered before you import a character, and they name each skill option by its wording. The 25 November patch reworded some of the Chanter's and the Ranger's options, and Season 2 the Assassin's, so loading one stopped with "Unknown specialty" (since 0.2.510, and 0.2.519 for the Assassin). Each class's boss and PvP builds are searched again on the current data, with the same point budgets as before:

- **Chanter:** 42,510 boss DPS (37,594 before) and 30,483.5 PvP.
- **Ranger:** 21,779 boss DPS (20,048 before) and 13,197.7 PvP.
- **Assassin:** 33,496 boss DPS (26,845 before) and 17,211.6 PvP.

**The typical top build of a Season 2 class had no Daevanion nodes.** metabot.gg's pages now give the most common build's Daevanion nodes by reference, and the app stored the reference instead of the nodes. The Chanter's and the Assassin's typical builds therefore read about a third low on a boss (8,311 DPS for the Chanter where 12,998 is right). That is the build reports and the class comparison compare yours with, and the combat logs' buff credit uses it too. The app now reads the nodes for every class, and the Chanter's and the Assassin's data are read again.

## The Assassin on Season 2 (0.2.519)

**The Assassin's calculations now use Season 2's values**, the second class after the Chanter. They had stopped with an error on them, so the app had kept the data from before Season 2. The model follows the 16 December patch notes:

- **Insignias are your own now.** Savage Back Kick (Savage Roar's chain) gains one, Savage Fang five, each Exploit Weakness clone one, and Shadowstep's level-10 option one, up to five for 15 seconds. Insignia Explosion, on a 5-second cooldown, spends them and hits for the count it spends (110 % of its base for one, 250 % for five). Five at once reset Heart Gore's cooldown.
- **Bloodlust**, the patch notes' Killing Intent: Ambush (15-second cooldown) gives it for 7 seconds, up to three stacks of +2 % Double Chance, and so does Savage Fang's level-5 option. Heart Gore deals 80 % more while it lasts.
- **Heart Gore** can be cast three times in a row (five with its level-16 option, which used to reset it on a crit). Illusive Clone no longer removes its cooldown. The app keeps its 5-second cooldown: Season 2's data gives none for a skill cast several times in a row, and the patch notes change only its casts.
- **The options:** Quick Slice gives +30 % skill Critical Hit and ignores Block and Evasion (no certain Critical Hit any more); Savage Roar's last option gives +30 % skill Critical Hit; Ambush and Triniel's Dagger add 20 % to their Back Attack bonus; Heart Gore gains 30 % on a Back Attack; Triniel's Dagger's level-15 option takes 15 seconds off its cooldown; Swift Contract gives +10 % Weapon Damage Boost; Assault Ambush takes no cooldown reduction and casts 50 % faster.
- **Savage Smash is gone** from Savage Roar's chain.

The optimizer's best boss build for the median level-45 loadout reads 16,730 DPS, 36 % above the same search before Season 2 (12,334). Heart Gore is 41 % of it and Insignia Explosion 15 %. No Season 2 Assassin fight has been uploaded yet to check it against.

## The Chanter on Season 2 (0.2.518)

**The Chanter's calculations now use Season 2's values**, the first class to. The app ships the class's data as metabot.gg shows it since the 16 December update, and the database sync keeps it up to date again (since 0.2.516 it had kept the data from before Season 2). The model follows the patch notes:

- **Tempest's Call**, in Sprint Mantra's place: +10 % Attack for 10 s (22.5 s at stigma level 25) every 45 s, and with stigma levels 10, 15 and 20 its options: +10 % Perfect Chance, +10 % Weapon Damage Boost and another +10 % Attack.
- **Dark Crush's Lv 8 option** gives Dark Crush and Piercing Strike +200 Critical Hit, where they were certain Critical Hits.
- **Undefeated Mantra** gives 5.5 % PvE Damage Boost at level 1 (10.5 % before), and its options now count: +100 Critical Hit, +5 % Critical Damage Boost and +10 % Perfect Chance at stigma levels 5, 10 and 20.
- **Marchutan's Wrath** opens Dark Crush for 3 s again: Season 2 moved the window into the tooltip's text, where the app didn't read it.
- **Assault Shock** takes no cooldown reduction and casts 50 % faster.
- **Gust Rampage's Lv 16 option** takes 0.5 s off the Chanter's active skills' cooldowns with each hit, where it took 1 s off every cooldown.
- **The damage values** come with the data: Incandescent Blow about 10 % more, Dark Crush, Spinning Strike and Wind's Promise about 20 % more.

The optimizer's best boss build for the median level-45 loadout reads 24,427 DPS, 8.7 % above the same search before Season 2 (22,465). The Chanter's new Marchutan Daevanion board shows in the planner; the optimizer keeps its nodes as they are, as it does Azphel's.

## Season 2's dungeons: their last bosses and Frenzy timers (0.2.517)

**A Cradle of Nihility run now ends at Afflicted Bakarma's death**, where it ended at Solemn Valkan's, the second of its three bosses. The meter took Valkan for the last boss, so the run was timed to it and the Afflicted Bakarma fight started a run of its own. **Submerged Life Temple** likewise now ends at Submerged Emon, its last boss in the game's data, where it ended at Singing Ellyde.

**Frenzy timers from the patch notes.** The overlay's time to enrage now counts 4 minutes for Afflicted Bakarma on Cradle of Nihility Hard and 5 minutes on Normal, and 5 minutes for Submerged Emon on every stage. Ludra on Easy has no Frenzy timer since the update, but the meter can't tell Easy from Normal or Hard there, so the overlay still shows the 10-minute timer on Easy.

## The database sync reads metabot.gg again (0.2.516)

**The app's database sync at launch reads metabot.gg again.** Since 12 November metabot.gg has refused its requests ("403 Forbidden"), because the app called itself a Chrome browser, which the site refuses from a program. So the item catalog, the titles and the class data stopped updating. The app now names itself, and the sync catches up with the items and titles over a launch or two.

**Class data waits for Season 2.** metabot.gg now shows the 16 December update, and the app still plays every class the way it played before Season 2. With Season 2's values, the Assassin's and the Spiritmaster's calculations stop with an error, and the other classes read 4–41 % higher on mechanics the app doesn't play yet. So the sync keeps the class data you have, and each class takes Season 2's values with the update that brings that class up to Season 2.

**The Brawler stays out of the class picker.** metabot.gg now lists it, but the app doesn't model its Rage and Rampage yet.

## The fifth stigma on My Character, and the 25 November patch kept (0.2.515)

**My Character now keeps a looked-up character's fifth stigma, and its optimizer fills five stigma slots**, where both stopped at four. The patch's fifth slot (0.2.510) was in the app's own copy of the class data, but the database sync at launch writes metabot.gg's copy into your data folder, the app reads that copy first, and metabot.gg still shows the game from before the patch. So on every computer the sync had run on, the patch was undone:
- every class had four stigma slots: a character's fifth equipped stigma was dropped, and the optimizer searched four;
- a Spiritmaster's Element Unification gave 1.1 % Critical Damage instead of 5.5 %, so Spiritmaster results read about 1.8 % low;
- Bow of Blessing's cooldown went back to 2 minutes, taking back the Ranger's 1.4 %;
- the changed options showed their old words.

The app now makes the patch's changes to the class data whichever copy it reads, wherever that copy still holds the value from before the patch, and leaves a copy that has caught up as it is. Look the character up again, or run the optimization again, to see five.

## Bosses with more than 100 million HP, and Corroded Decontamination Facility's last boss (0.2.514)

**The live meter now follows Terminator Bargott's HP from the pull**, where the overlay held the boss at full until it was below 41 %. The meter took HP readings only up to 100 million, and the 25 November raid's bosses have more: Black Blood Blatt 171,460,800 HP, Terminator Bargott 244,944,000. The overlay's boss HP and time to kill, the fight's HP graph and an attempt's progress now follow them from the start.

**A wipe on them now ends the attempt.** The meter tells a wipe by the boss's HP (the whole party dead while the boss has HP left, or the boss back at full after a pause), and it had none above 100 million, so attempts that wiped there ran on as one fight: one recording holds three attempts at Bargott as one fight of 22 minutes.

Watcher Kaira, at 931.5 million HP, is read from full too, where the meter saw only the last 11 % of its HP. A reading counts up to the HP the boss's own spawn record gives it, so a record of other data that only looks like an HP reading stays out. Logs recorded before hold no readings above 100 million.

**A Corroded Decontamination Facility run now ends at Terminator Bargott's death**, where it ended at the Surveillance Device's: the raid's first boss, which the meter took for its last. The run goes on through Devouring Klawfly, Klaw and Black Blood Blatt and completes, timed, when Bargott dies. A run recorded before that ended at the Surveillance Device is no longer taken for a timed clear.

## The event chime instead of the Windows ding (0.2.513)

**With *Play a sound when an event notification appears* on, the app's own overlay now plays the event chime, not Windows' "ding".** Qt, which draws the app's windows, comes without audio, so the native overlay and its Party window rang the system's alert, Windows' *Default Beep*, each time a new event entered the event strip. That was a ding every so often, sounding like an error, and twice when both windows were open. On Windows they now play the same short two-note chime as the web overlay, or your own sound when it is a WAV file (MP3, OGG and WebM play the built-in chime there). A new event chimes once, whichever window shows it first. *Test* beside the setting plays what the overlay will. Turn the setting off for no sound at all.

## Maps without the interactive map in the app's window (0.2.512)

**The app's own window no longer shows Maps' Interactive maps.** It couldn't show the provider's map (InteractiveMap.app) itself, so all it had was a choice of map and **Open provider**, which opened the map in your browser. Showing it in the app would take either a separate window or a web engine that adds about 150–200 MB to the download. Maps now holds the Abyss PvP heat map and the farming routes, which open on Verteron as before. The web interface's Maps page still embeds the interactive map.

## Storage maintenance cleans from the app's window (0.2.511)

**Settings → Storage maintenance's Clean old disposable cache and Clean old update files now work in the app's own window**, where each answered "PermissionError: This action requires the local application origin." and removed nothing. The app removes files only when asked from its own interface, which a web page shows by naming the app's address, as a browser does for it; the window's request named none. It now names it, as the window's own screenshot already did. **Inspect cache / updates** was never affected.

## The 25 November patch in the calculator (0.2.510)

**The build calculator and optimizer now follow the 25 November 2026 patch notes:**
- **A fifth stigma.** Every class can equip five stigmas at level 45 (the notes don't say at which level the fifth slot opens; the app opens it at 45). An optimization tries five stigmas, and four with the fifth slot empty, and keeps whichever does more: with 30 stigma points four still do more for some classes (a typical Sorcerer), five for others (a typical Ranger).
- **Ranger:** Marking Shot's Lv 8 option gives +10 % Perfect Chance, and Bow of Blessing's cooldown is 1 min 30 s. A typical Ranger's boss DPS rises 1.4 %.
- **Chanter:** the Lv 16 options of Incandescent Blow (and Bursting Blow) and Spinning Strike no longer ignore Block and Evasion. Against bosses this changes almost nothing, as they rarely parry a Chanter; against a high Block, a Chanter with Incandescent Blow's option loses about 6 %.
- **Spiritmaster:** Element Unification's Critical Damage comes in one stack of five times the value, the same as its five stacks before, so results don't change. Cold Shock's Lv 12 option shows its new +10 % Attack.
- **Templar:** Judgment's lower PvP damage is given only as approximate and touches PvP alone, so boss results are unchanged.
- The skills' option texts on the Builds page follow the patch.

The patch's other changes (the new daily dungeon, more Stigma Shards, more Sync Stones, the World Market and Exchange, Negative Kina, the events) are nothing the app calculates.

## Pages that fit the window, the PvP map at its size, and the theme changed in place (0.2.509)

**The app's pages now fit the window's width**, where a log's review ran far off the window's right side:
- **A log's review**, and the Live Meter's review of the session under the meter: the graph's series buttons (one for each player's and enemy's damage, healing and damage taken) are laid out on as many lines as the window needs, as on the web page. On one line, a raid's log of a hundred players made the page some 40,000 pixels wide. The review's tabs and choices wrap the same way when the window is narrow.
- **Combat Logs' community filters** and an analyzed encounter's party wrap too; at 1,280 pixels wide the filters made the page wider than the window.
- **The Raid Planner's map** leaves room for the page's scroll bar, where the page was 16 pixels wider than the window it opens in.

**The Abyss PvP heat map is drawn at the Abyss's own size**, where it was a thin strip across the page. A few squares of ground recorded far off on the map's middle line (players' positions as they load in, as it seems) made it ten times wider than it is. Patches of three squares or fewer, lying apart with no PvP and no boss in them, are now left out of what the map shows, on the app's page and on the web page.

**Choosing a light, dark or computer theme, an accent or a language now changes the window you have open**, where another window opened in its place and this one closed, as though the app had opened again. The window stays where it is, maximized or not, on the page it shows.

## Every choice named for a screen reader (0.2.508)

**A screen reader now says what each choice in the app's own windows is for**, as on the web pages: News' **News region** and **Show**, Timers' **Game region**, **Korean matching group**, **Game server** and **Faction**, the overlay's options and its windows' **Opacity**, and the logs shown while a calculation runs. Until now these said only their value.

## Sharp pictures on a scaled screen (0.2.507)

**The app's own windows now draw their pictures sharp on a scaled screen**, where Windows' display scaling (125 % or 150 %, common on laptops) or a larger **Size of the app's text** blew them up blurred: the logo in the header and on the Build Planner, items on Crafting and in the Database, a build's and a log's pictures, featured encounters' portraits, the parse card's emblems and skill icons, the Pet Tracker's portraits and the pictures of saved results and of Settings.

## The Live Meter page's skill pictures drawn once (0.2.506)

**The Live Meter page no longer fills up memory with copies of the same picture during a fight.** Its parse card is drawn again with each reading, and a skill without art of its own drew its placeholder picture anew each time, which Qt kept until its picture cache was full (in a test where every skill had no art, about 20 MB after an hour of readings). The placeholder is now drawn once for each size.

## Opening the app again brings its window forward (0.2.505)

**Opening the app while its window is open now brings that window forward**, where it opened a second window beside it: the tray's **Open Aion 2 Calc**, the **Open the app window** hotkey, and starting the app again. The **Open the Settings page** hotkey brings it forward on Settings.
- A minimized window comes back at its size, maximized if it was.
- A window that is closing (after **Quit**, or as the app closes for an update) is left to close, and a new one opens.

## The app's window opens where you left it (0.2.504)

**The app's window now opens where you left it**: at the size and place it had, on the same screen, and maximized if it was. Until now it always opened at its first size wherever Windows put it.
- The place is kept a moment after you move or resize the window, and at once as it closes.
- If that screen is no longer connected, the window opens on one that is.
- Changing the language or the theme while the window is maximized no longer leaves it as large as the screen when you restore it.

## The native windows' errors on record (0.2.503)

**An error in one of the app's own windows is now written to `logs/native.log`** in the app's data folder, with where it happened, and **Export capture diagnostics** includes that log. The installed app has no console, so until now such an error went unseen: a button just did nothing, and nothing said why.
- Each window says which it was: the app's window, the overlay, or one of the overlay's other windows.
- The log is kept under a megabyte, as the overlay's own log is.

## The app's icon in the tray too (0.2.502)

**The tray icon is now the app's logo**, the same icon its windows and taskbar button show, where it was a small gold mark of its own. If the logo cannot be read, the tray falls back to that mark.

## The app's icon on its native windows (0.2.501)

**The app's window now shows the app's icon in its title bar and on the taskbar**, where it showed a placeholder. The native window did not take the icon from the app's program file, as the web interface's window did; it now sets the app's logo itself, and so do the overlay's windows and every dialog they open.

## Links open in the app's window, and community comparisons generated there (0.2.500)

**A link on one of the window's pages to another page of the app now opens that page in the window**, at the place the web interface would open it. Until now only a log's review and an analyzed encounter did; every other such link opened the web interface, though the window draws every page.
- Timers' **Browse combat logs →**, and the claim on the Account page, which opens Combat Logs on **My Character Identities**.
- The Pet Genus window's **My Character** and **Gear & Advice**.
- A featured encounter's page, a tab of the Account page and the legion it opens, and any other page, each where the web interface opens it.

**A result's community comparison is generated in the window too.** Under the Overview's **Contribute a community comparison**, **Generate community comparison** calculates a separate example of the result's class and mode with common gear and the server's published point budgets, and submits its anonymous allocations, as on the web page:
- the calculation's progress as it goes, then the comparison saved, its modeled DPS and what the server made of it;
- **Resubmit saved comparison** once one is saved;
- it goes on while another page or result is shown, and each result of the same class and mode shows it.

## The PvP player cards window in the native interface (0.2.499)

**The player cards window of an arena or battlefield match is now the app's own window, as the meter overlay is.** Until now it was a web page in a window of its own; it looks as it did. With it, every overlay window is drawn by the app.
- Its head names the match and how many players each side has.
- The allies, then the enemies, most DPS first, as a list or side by side (**Player cards: Grid** in the overlay's options): each card with the class's emblem, the name, the server and *you* on your own, the combat power, gear score and arena rating, *dead*, the HP bar and the damage dealt.
- **Lock** and **Hide** (which closes this window alone), its own place, and the overlay's look and opacity.

## The Pet Tracker window in the native interface (0.2.498)

**The Pet Tracker window is now the app's own window, as the meter overlay is.** Until now it was a web page in a window of its own; it looks as it did.
- Pet Tracker's status, **Recent** and **Nearby**, **Hide maxed**, and your pets with their portraits, ranks, souls, families, notices, bars and pins, in Pet Tracker's accent colour and compact rows when those are on.
- The character Pet Tracker waits to link to its account, with its **Link** button.
- Its own **Lock**, **Hide** (which turns the window's setting off) and opacity, and its own place, first below the meter overlay's.
- The PvP player cards window is still a web page for now.

## The overlay's Party-DPS and radar windows in the native interface (0.2.497)

**The overlay's Party-DPS window and the Hidden Cube radar's window are now the app's own windows, as the meter overlay is.** Until now each was a web page in a window of its own; they look as they did.
- **Party-DPS window**: the party's DPS, HPS, damage taken a second and total damage, with the events strip and the live graph when those are on, and Lock, New, Hide and Start/Stop.
- **Hidden Cube radar**: where the cube's jingle comes from on a circle around you and how near it is, with Lock and Hide.
- Each keeps its own place, shows and hides with the game, lets clicks through to it, takes the overlay's colours, fonts, effects and background, and locks with the screenshot hotkey. The party window shares the meter overlay's opacity; the radar's window keeps its own.
- The Pet Tracker window and the PvP player cards window are still web pages for now.

## The native pages keep your choices with the web pages' (0.2.496)

**What you choose on these pages is now kept in one place for the app's window and its web pages, so each shows the same choice.**
- **News**: the region. The window kept its own as one of the app's settings; it now keeps the web page's, and reads its old one only where neither has chosen a region.
- **Timers**: the region and matching group, and now also the field-boss server and faction, which the window did not keep before.
- **Gathering**: the tab shown last (Gathering, Dungeon materials or Your log).
- **Maps**: the Abyss PvP heat map's square size and matchup.
- **Account → Top parses**: the page size (25, 50 or 100), which the window kept only until it closed.

## The native window opens on the page chosen in Settings (0.2.495)

**Settings → App & data → Page at launch now applies to the app's own window too.** The window opens on that page when the app starts, and when the tray icon or the Open-app hotkey brings it back, as the web interface does; until now it always opened on the Live Meter. The tray's **Settings** still opens on Settings.
- With **Performance mode** on, the header's database dot holds still while the database updates, as the web page stops its animations; the check box applies at once.

## The web pages' header in the native window (0.2.494)

**The app's own window now has the web pages' header across its top.**
- **The game database**: its items, or its update and how far it is while it runs, with the web page's dot (green, red after errors, pulsing while it updates).
- **The account**: **Sign in**, or your account's name with My logs, Top parses, Legions, Sign-in & security, **Approve a website sign-in**, **Open the website signed in** and **Sign out**, from any page. The Account page no longer has a Sign out beside the name: the header's menu has it, as on the web page.
- **Application screenshot** saves the window with the page shown whole, below the fold too, among the app's screenshots, as the web page's button does.
- The Discord, the language, the theme button (◐ follow the computer, ☀ light, ☾ dark) and **Quit**, which stops the app once asked, as the web page's does. A newer version where nothing downloads it is named here too, no longer under the language choice.
- On a narrow window the header takes two lines, as the web page's top bar does.

## The quiet update in the native window (0.2.493)

**The app's own window now shows a new version as the web pages do.**
- A small bar at the window's bottom left shows the new version's download, then **Update ready: version …** with **Update now** (the app closes and the installer opens) and **Update when the app closes**, as on the web pages.
- Where nothing downloads it (a copy run from source, the background download turned off, or a download that failed), the window names the newer version under the language choice, a link to its release page.
- The window asks the app as the web pages' header does: for a fresh release check when it opens, then every 20 seconds, each second while an update downloads.

## Raid Planner in the native interface, last part (0.2.492)

**The app's window now draws the whole Raid Planner, and a log's movement replay opens in it: every page is native.**
- **Compare with a fight:** choose one of your saved fights to play its skill casts on the plan's timeline, on a lane of their own, with those cast at the moment listed under it; the plan grows to the fight's length. **Use selected fight** links the plan to that fight's boss, so the overlay plays it there.
- **Import recorded movement:** choose a saved recording (or give one to **Import file**), then one of its fights with movement: it becomes a new plan where each player, pet and enemy moves as it did, on the fight's arena, with the bosses' measured areas while they last.
- **Open in Raid Planner**, under a log's movement replay, makes the replay the planner's plan, as its key shows it, and opens the planner on it. A plan you have worked on is kept in your list or discarded, as you choose first (or nothing happens when you cancel); an untouched one simply gives way.
- The log review's note and button to the web interface are gone, and so is the Raid Planner's **Open the web Raid Planner**: nothing is left to it.

## Raid Planner in the native interface, second part (0.2.491)

**The app's window now publishes and browses raid plans too.**
- **Publish plan** with its visibility (unlisted, public or private) sends the plan to the log server set in Settings and keeps its credential; **Update published plan** then updates the same link, and the line under the buttons shows it with **Copy link**.
- **Publish new copy** publishes a separate copy as a new plan of your own; **Refresh published plan** replaces your local plan with the published revision (asked first); **Private ownership backup** exports the credential that lets you edit the plan on another computer (asked first).
- **Browse plans** lists the published plans, by boss if you choose one, and **Open** copies one into your own plans.
- A saved fight compared and recorded movement imported are still on the web Raid Planner.

## Raid Planner in the native interface, first part (0.2.490)

**The app's window now draws the Raid Planner itself: your plans, the map, the playback, the party buffs and the notes.**
- **Your plans:** choose one, or **New**, **Duplicate** or **Delete** one; its name, author, length, arena and the boss it is for, so the overlay plays it in that fight. **Export file**, **Import file** (a plan, or a private ownership backup with its credential) and the share code to copy and load, as on the web page.
- **The map:** add players (of the class chosen), enemies, markers and AoE zones; drag a token to place it at the moment the slider shows, and the planner moves it in between. The selected token's path and keyframes are drawn, with the one the moment is at.
- **The selected token:** its label, colour and class, an area's radius, its keyframes to go to or delete, **Set position**, whether the map shows it, and **Remove token**. **Shown on the map** chooses by kind, or one by one.
- **The playback and the buffs:** play at ½×, 1×, 2× or 4×, or move the slider; the party buffs' lane with what is on at the moment, and the buffs to add and edit.
- The plans are the web planner's own, kept by the app, and each change is kept at once and handed to the overlay's plan view, as there.
- Publishing and browsing plans, a saved fight compared and recorded movement imported are still on the web Raid Planner: **Open the web Raid Planner** opens it on the same plans.

## Builds in the native interface, last part (0.2.489)

**The app's window now draws the Builds page's Source character tab: the whole Builds page is native.**
- **Source character:** the profile the draft was imported from, or a combat log's saved character, as My Character shows one: its stats, equipment, Daevanion, skills and the rest, with its status, upload and fetch times, and the full reference as JSON. A draft started empty says it has no source.
- **A combat log's saved character opens in Builds:** on a log's own page, choose a player with a saved profile, then **Open saved character in Builds**. The draft starts on that character's class and level with the profile as its reference, and **Back to log** returns to the log where you were.
- The Raid Planner page and the movement replay's Raid Planner file are the only parts still drawn in the web interface.

## Builds in the native interface, third part (0.2.488)

**The app's window now draws the Builds page's Pantheon, Genus Insight and Evaluation / advanced inputs tabs too.**
- **Pantheon:** the deities' tiles, each with your draft points where the model scores it, and the source profile's recorded total.
- **Genus Insight:** the same editor as My Character's; **Save genus lines** puts the lines in the draft.
- **Evaluation / advanced inputs:** the draft's equipment, Genus lines and enemy mix as JSON to edit and apply, **Search skill priority**, and **Evaluate this draft** with the app's model: each scenario's modelled DPS, the priority search's order, and the full detail. As on the web page, only the allocation, budgets, equipment and Genus inputs are sent, and nothing is published.
- The Source character tab is still drawn on the web Builds page.

## Builds in the native interface, second part (0.2.487)

**The app's window now draws the Builds page's Equipment and Arcana cards tabs too.**
- **Equipment:** the doll's twenty slots around your class and draft, each with its draft item; choose a slot, then an item from the bundled catalog (searched by name, for your class's weapon and your level); its enhancement; and up to its number of random rolls from the item's source pool, each with its value.
- **Arcana cards:** the five cards, each with its item, its enhancement, and its skill levels from your class's pool for that card, within the options its grade and enhancement give. The card levels count in the skills' effective levels.
- Roll and card edits wait until **Apply item options** or **Discard item edits**, as on the web page; the draft's other imported contributions can be removed, and a source profile's recorded equipment shows, read only.
- Pantheon, Genus Insight, Evaluation and the source character are still drawn on the web Builds page.

## Builds in the native interface, first part (0.2.486)

**The app's window now draws the Builds page itself: your draft, its skills, passives, stigmas and Daevanion boards.**
- **The draft:** the class, **New empty draft**, **Import profile / optimizer / draft JSON**, **Load current community preset**, the name, mode and character level, **Save local draft** and **Export build JSON**, as on the web page, with the same checks and messages.
- **Active skills, Passives and Stigmas:** each skill's trained or equipped level, manual bonus levels and supporting effects, with the search; **Daevanion:** each board's nodes to take from its centre, and the separate budget of a board that is not a crystal board. Each tab shows its budget, what it uses, the class's highest server-reported budgets and the catalog's checks in the web page's words.
- **Saved local drafts** are the web page's own, kept by the app with your other interface choices: a draft saved in the window opens on the web page, and the other way round.
- Equipment, Arcana cards, Pantheon, Genus Insight, Evaluation and the source character are still drawn on the web Builds page: save the draft, then load it there.
- The web Builds page in the app now says that the app keeps its drafts, for its window and the web pages alike; the website's page still keeps them in your browser.

## Customization profiles in the native interface (0.2.485)

**Settings in the app's window now has the Customization profiles (Profiles & backup), the last of the web Settings page's rows: the whole Settings page is native.**
- **Save current as…** keeps your whole look under a name: the theme, the accent colour, the class colours, the overlay's look and its background picture, at a reduced size.
- **Apply** puts a profile back, and the window draws itself again in its theme and accent; a profile with a picture also shows as a square to apply in a click. **Delete** removes one.
- **Copy share code** and **Paste a shared code…** share a profile's colours and settings, never its picture.
- The profiles are the web page's own, kept by the app with your other interface choices, so the window and the web page share them.

## The native interface in your theme and accent colour (0.2.484)

**The app's window now draws itself in the web pages' theme and accent colour: Follow computer, Light or Dark, and Gold, Crimson, Emerald, Azure, Amethyst or Rose.**
- The colours are the web pages' own, read from their style sheet, so a page reads the same in the window and in the browser in each theme and accent.
- **Choosing them:** **Settings → Appearance → Theme** and **Accent colour** in the window as on the web page. It is the web pages' own choice, so choosing it in either is choosing it for both; the window draws itself again in it, on the page you were on.
- **Follow computer** draws the window light or dark as your computer is, and again when your computer changes.
- The overlay keeps its own look, as the web overlay does.
- Fixed on the way, in the window: the DPS chart of an analyzed encounter and the log review's rate chart draw their line in the chart colour the web pages use, which follows the accent; until now it was always gold.

## The native interface in your language (0.2.483)

**The app's window now speaks the languages the web pages speak: English, Deutsch, Français, Español, Português (Brasil) and 日本語.**
- It uses the web pages' own word lists, so a button, a heading or a short text reads in the window as it reads on the web page: the navigation, the pages' tabs, buttons, labels, lists and tooltips. Long explanations, the game's names and players' names stay as they are, as on the web pages.
- **Choosing a language:** at the top of the window's navigation, or in **Settings → App & data → Language**. The window draws itself again in it, on the page you were on. It is the same choice as the web pages', so choosing it in either is choosing it for both.
- The overlay stays in English, as the web overlay does.
- **Settings:** the **Profiles & backup** and **App & data** tabs and the **Advice & results** button showed their names without the "&" (Qt read it as a keyboard shortcut); they read in full now.
- **Combat Logs:** an upload's visibility (public, unlisted or private) is sent as it is whatever language the list reads in.

## Your interface choices, kept by the app (0.2.482)

**What the web pages kept in your browser, and what the app's window and overlay kept in settings files of their own, the app now keeps in one file in your data folder (`data\interface.json`).**
- The theme, the accent colour, the language, the customization profiles, the raid plans, the builds, the screenshots and each page's choices are the same in the app's window, the web interface and every browser you open the app in: a language chosen in one opens the others in it.
- The first time each browser opens the app after the update, what it kept goes to the app, where the app has none of it; the app's window and the overlay copy their old settings files the same way, once.
- Nothing is lost on the way: a change the app had not kept yet when the next page opened (a new language reloads the page at once), or one made while the app was not answering, is kept by the browser and sent again.
- A page opened from another computer keeps its choices in that computer's browser, as before.

## The Settings page in the native interface, part 7 (0.2.481)

**Settings in the app's window now has the Combat class colors and the Settings backup as the web page draws them.**
- **Combat class colors** (Appearance): the log review's own panel, with class colours on or off, a palette applied with **Apply**, a colour for each class, and **Reset class colors**. It is saved to the app as it changes, so the log review and the Combat Logs pages use it.
- **Settings backup** (Profiles & backup):
  - **Export settings** saves them to a file in your data folder and says where;
  - **Import settings** reads a file, imports the settings it recognises, then draws the page again and says what was imported.
- **On the web Settings page,** an import now says what it imported once the page is drawn again; until now the words went with the row an instant after the import.
- The theme, the accent colour and the customization profiles are kept by the browser the web page runs in, so they are still on the web Settings page.

## The Settings page in the native interface, part 6 (0.2.480)

**Settings in the app's window now has the rest of the Overlay tab as the web page draws it: the overlay's colours and fonts, its text effects and each text's own font, its background, and the look presets.**
- **Overlay colors & fonts:** a colour for each of the overlay's texts, with **Reset number colors**; the font, its size and weight; the glow and its colour, the bars' colours, the outline and its colour, and the colour cycle. Each says "Saving…", then "Saved", beside it.
- **Overlay text effects & per-element fonts:** the halo, its colour and the retroreflection; and for each of the overlay's eleven texts a font, size and weight of its own, or the overlay's, with **Reset element**.
- **Overlay background:** **Choose image** (a PNG or JPEG of 8 MB at most) and **Remove**; its visibility, zoom and darkening; and the text's auto-contrast against it.
- **Overlay look presets:** the web page's 17 starter presets and your own.
  - **Apply** one, **Save current look as…** a name, or **Delete** one of yours.
  - **Copy share code** to send one, and **Paste a shared code…** to save one sent to you. The codes are the web page's, so a code copied on one opens on the other.
- Each time the page opens, its rows' words start afresh, as the web page's do.

## The Settings page in the native interface, part 5 (0.2.479)

**Settings in the app's window now has the Overlay tab's Hidden Cube radar and Hotkeys as the web page draws them.**
- **Hidden Cube radar:**
  - turn it on or off, and set its sensitivity;
  - the learn steps: the background, the cube facing it and behind you, and a sound that is not a cube. Each step's button waits 5 seconds, and **Cancel** stops a step under way;
  - what the radar is doing, read twice a second while the tab shows it: a step's countdown or how long it still listens, what it has learned, and whether it hears a cube, where and how near;
  - the learned samples, each with **Forget**, and **Forget every sample** (asked first);
  - how to teach it, naming each step's key as Settings → Hotkeys has it.
- **Hotkeys:** a field for each action. Click it and press the keys (Ctrl, Alt, Shift and Win, then a key, F-keys, Tab and Esc too), **Clear** one, then **Save hotkeys**. A combination given to two actions is said and not saved. The radar's learn steps keep Ctrl+1 to Ctrl+4 until you change or clear them.

## The Settings page in the native interface, part 4 (0.2.478)

**Settings in the app's window now has the first half of the Overlay tab as the web page draws it.**
- **Live meter overlay**, with each setting's explanation:
  - when the overlay opens and closes;
  - what it shows: your contribution, the target, deaths, enemy HP, time to kill, the break gauge, your cooldowns (with the shortest shown, how many and where), combat power, Odyle Energy, Shugo keys, Nightmare tickets, weekly runs, your community rank, regional events and field-boss timers;
  - the event sound: **Upload sound** sets a short sound of your own (1 MB at most), **Use default chime** goes back to the built-in one, and **Test** plays your system's alert, as the native overlay does;
  - the raid plan's auto-play.
- **In-game (RTSS):** drawing the meter inside the game through RivaTuner, with its rows, metric, style and refresh, and what RTSS is doing; once saved, it is read again.
- **Streaming (OBS / Discord):** the overlay's address for a browser source, with **Copy URL**.
- **Overlay layout:**
  - players shown, width, height and row height;
  - what the meter counts, and how names, bars, the background and the row effects look;
  - live-ticking numbers, the graph, the FPS, click-through and hovering to interact;
  - the settings that need the overlay reopened.
- Each choice is saved as you make it and says so as the web page does, for example that it applies to the open overlay within 10 seconds, or once the overlay is reopened. If **Show overlay when starting the live meter** cannot be saved, it goes back as it was and says why.

The Hidden Cube radar and the overlay's colours, fonts, effects, background, presets and hotkeys are still on the web Settings page.

## The Settings page in the native interface, part 3 (0.2.477)

**Settings in the app's window now has the Pet Tracker tab as the web page draws it.**
- **Pet Tracker:** what it is, with a link to the Pet Tracker page, and whether it is installed. Once installed, it shows the version, the folder and how it is doing, with a newer Pet Tracker's **Update** or a link to its releases for a copy of your own. Otherwise **Install Pet Tracker** downloads its signed installer, and the tab says how the install is going.
- **Use Pet Tracker:** run Pet Tracker's capture with the app; once saved, the tab reads Pet Tracker's state again.
- **Pet Tracker overlay:** show it while the game runs, in the app's own window or as Pet Tracker's.
- **Pet Tracker folder:** the folder of a copy you unpacked yourself, saved with **Save**.

## The Settings page in the native interface, part 2 (0.2.476)

**Settings in the app's window now has the Meter and Server tabs as the web page draws them.**
- **Meter → Combat records**, with each setting's explanation:
  - the live meter cleared after a battle or when a boss fight starts, with the reset delay and how many past combats to keep;
  - the combat records saved, and the logs folder's size cap, with the recordings uploaded before the oldest are deleted to make room;
  - the meter started with the app, each player's server name, and the automatic uploads: when the meter stops, catching up at the next launch, and after each boss fight;
  - the world-boss kills, enemy HP, gathering and drop data, and diagnostics shared with the community;
  - the training-dummy parse and its window.
- Each choice is saved as you make it and says so. A number is saved once you have typed it and left the field, or stepped it. The logs folder's cap says how much it keeps, or that auto-delete is off at 0.
- **Server → Log server:** the server your uploads go to, its upload key and who sees your uploads. When the community default server is in use, it is named in the address field and a line says so. **Save** saves them and checks the server answers, with its name and versions. **Check saved server** checks it again.
- **Server → Community stats:** the anonymous daily count of active meters, and your build's point totals when you collect a character.

On the web Settings page, a log server whose name holds characters such as "&" is now named as it is after Save, not with HTML codes.

## The Settings page in the native interface, part 1 (0.2.475)

**Settings in the app's window now has the web page's tabs, and App & data as the web page draws it.**
- **The tabs:** Appearance, Overlay, Pet Tracker, Meter, Server, Profiles & backup and App & data show one group of settings at a time, and the page opens on the tab you chose last.
- **App & data**, with each setting's explanation as on the web page:
  - the native interface, the app's own window, the text size, performance mode, the page at launch, My Character at launch and the tray; each choice is saved as you make it and says so;
  - **Your data:** the data folder, and buttons that open it, the combat logs and the results;
  - **Game database:** its items and last update, **Check now**, **Re-index cached icons** with its progress, **Export image coverage** (saved where you choose, with the pictures this window could not read) and **Retry images**;
  - **Storage maintenance:** the cache and update files listed, and the old ones cleaned;
  - **Updates and Version:** the version, **Check now**, and when a newer version is out, **Update now** and its release notes;
  - **Patch notes:** this version's notes in a window, and the link to every version's;
  - the Discord, **Quit aion2calc** and the author.
- The language is still chosen on the web Settings page, from a button on the row: the app's window is in English for now. The other tabs' settings are as before, and each part still on the web Settings page has its button.

The app's window now shows what's new once after an update, as the web interface does; closing it means it does not show again. It also opens at the text size chosen under App & data. As Qt can't zoom a window that is already open, a new size shows the next time the window opens.

The web Settings page's note on the native interface now says what is native: every page but Raid Planner and Builds.

## An upload's log reviewed in the native interface (0.2.474)

**My Uploads in the app's window now has each upload's Review**, as on the web page: it reads the upload's log from its original server with the upload's private credential, a private upload's too, and opens it on its own page in Combat Logs, with **← Back to combat logs** returning to My Uploads as you left it.
- The log is reviewed as any other, with its summary and parses, graph, views, abilities and casts, death recaps, insights, comparisons, builds and movement replay; its parses are asked for with the log itself.
- As on the web page, such a log has no other parts to list or combine, metadata to save, upload, report or other recordings of the fight; a recording's part is named, and the log is kept as it was read while you look at other pages.
- If the server refuses, why shows in My Uploads, where the upload's state was.

My Uploads no longer sends you to the web interface to review an upload. The movement replay's Raid Planner file still opens there; for an upload's log, the page's button opens the web interface's My Uploads, which reviews it there too.

## The Live Meter page in the native interface, part 3 (0.2.473)

**The Live Meter page in the app's window now has the session's live review under the fight**, as on the web page: once the fight has players, the session's log review, read again every few seconds (less often when exporting the session takes longer), and never while the window is minimized.
- It is the log review Combat Logs shows, in its look, with everything it has: the summary with parses, the graph, the views, the abilities and casts, the death recaps, the insights, the comparisons, the builds and the movement replay;
- **Follow latest encounter** (ticked at first) keeps it on the newest encounter of the combat mode chosen as the session goes on; choosing an encounter or a run stops following, and ticking it again goes back to the newest;
- a live session has no other parts to list, metadata to save or recording to upload, so the review leaves them out;
- **Clear session** clears it with the session, and it starts afresh each time you come back to the page.

A log review's choices (combat mode, run, encounter, player, class colours, insights) now go on as many lines as the window needs, in Combat Logs too, as on the web page; on a narrow window they no longer push the review wider than the window.

The Live Meter page is now whole in the app's window, but for what the log review itself still opens in the web interface: the movement replay's Raid Planner file.

## The Live Meter page in the native interface, part 2 (0.2.472)

**Advanced capture on the Live Meter page in the app's window is now whole**, as on the web page:
- **the game installation:** the copy of the game the capture reads its version from, with **Refresh installations**; when several copies are found, Advanced capture opens for you to choose. **Add path** adds a folder the game is installed in by hand;
- **the installed game version and capture context** (folded): the version, the comparison version, the region, world, zone, content and difficulty, the map and instance, and the catalog's coverage;
- **Capture diagnostics** (folded): the capture's counters and how far the game data got, **Record TCP payloads for diagnostics** (kept by the app), **Export capture diagnostics** and **Open diagnostics folder**, the ZIP saved last with **Download diagnostic ZIP**, and what went wrong with the recording or the decoder;
- **the marks**, while TCP payloads are recorded: **Mark this moment** with what you saw and a note, **Label the latest**, the latest marks, and the candidates the app noticed to confirm or dismiss.

The session's live review still opens in the web interface, from the button on the page.

## The Live Meter page in the native interface, part 1 (0.2.471)

**The Live Meter page in the app's window is now the web page's**, in place of its short list of the fight:
- **the capture:** the source (Live Capture, the demo replay, or a custom decoder chosen as a file), Start and Stop, Show overlay when starting, Clear session, Save to Combat Logs, Export a2log, Upload, Screenshot, Split now, Finish run, Hide overlay and Open overlay. An action's button says what it is doing until it is done; what it did shows under the controls, and for a few seconds at the page's foot. Start checks the packet-capture support first and offers to install it; Stop saves the session and uploads it unless Settings says not to. Npcap's setup shows above the meter while it is missing, and **Retry region detection** when the official region lookup failed;
- **Advanced capture**, the part Start uses: the network interface, the game host, the game port found or fixed, the name override and the final bosses whose death finishes a run;
- **the view:** the players' scope, Combine pets with owner, Automatic splits and the time without outgoing damage that splits a fight, the combat to view, All enemies and Follow latest combat;
- **the fight:** why there is nothing yet; the enemies, one chosen to show each player's damage against it; the players with their bars, one chosen to show their parse card under them; the ping; and your Odyle Energy, Shugo keys, Nightmare tickets and weekly runs.

The app's window keeps the players' scope, the name override and the final bosses apart from the web page's. Advanced capture's game installation, game version and capture context and capture diagnostics, and the session's live review, still open in the web interface, from the buttons on the page.

## A combat log's own page in the native interface, part 14 (0.2.470)

**A log's movement replay in the app's window now has its key, and adds the fight's other recordings**, as the web page's replay does:
- **the key** under the arena: what each token and mark is, with its swatch. Untick an entry to hide it on the replay: a kind of token (bosses, pets and summons, adds and clones, other enemies), the trails, the arena, the boss casts, their measured areas, the appearances, the deaths and revives, the add hits, or a player (with over twelve players, a class). **Show all** brings everything back. The key stays as you set it while the log is open;
- **other recordings of the fight** (a shared log): **Add other recordings of this fight** asks the log server to merge the movement of the fight's other public recordings into the replay. It is asked for on its own when the log server names another party member's upload of the fight. The replay then says which recordings were merged, how their clocks were matched and what each gave, or why one was left out. A position from another recording names it under the pointer, and the log server's combined fight keeps the merged movement.

The replay's Raid Planner file still opens in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 13 (0.2.469)

**A log's movement replay in the app's window now shows why everyone moved**, as the web page's replay does:
- **the boss casts:** each drawn for a few seconds from its time, a ring on the caster, a wedge the way it faced, and a line to where it was aimed with a marker there;
- **the measured areas:** where a boss skill's hits landed across the public recordings, drawn where it was cast for as long as it stays: a circle around the aim or the caster, a ring, a cone, a line ahead of the caster, a dash or a trail along the boss's path, or wedges with safe gaps between them. The pointer names the skill, where it was aimed, the area and how well it fits;
- **the events:** an enemy ringed where it appeared, a ✕ where a player fell until they are revived, a ring as they are revived, and where a boss's add or clone struck a player;
- **the list beside the arena:** each cast and event in time order, the same at the same moment one row with a count, and where each cast was aimed and its area. The rows in progress are marked as the replay plays and the list follows them; choosing a row goes to its time. The time slider carries a tick at each. In a narrow window the list goes under the arena.

The replay's key, other recordings' movement and its Raid Planner file still open in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 12 (0.2.468)

**A log's review in the app's window now plays the fight's movement back**, as the web page's replay does:
- **the view:** the fight's recorded positions on the ground they covered, north up. A boss fight's arena is drawn as a circle or a square (**Arena**, kept for every log), and anyone beyond the view is drawn faded at its edge;
- **the tokens:** the bosses, their adds and clones in red, the players and their summons in their class colours, other enemies in grey, and the recording player ringed. Each moves between positions at most 6 seconds apart, else stays at its last known place. It is faded when last seen over 8 seconds ago and leaves once unseen for 20 seconds (a minute for players and bosses). A player is greyed while dead. A boss's and a player's movement in the last 6 seconds trails behind them, and the pointer names a token, when and how it was seen;
- **the controls:** **Play** and **Pause**, **Rewind**, the speed (0.25× to 8×, kept for every log), the time slider and its clock. Drawing the page again starts the replay over, as the web page does.

The replay's boss casts and events, its key, other recordings' movement and its Raid Planner file still open in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 11 (0.2.467)

**A log's review in the app's window now joins a recording's parts and a fight's recordings**, as the web page does:
- **A recording's other parts:** a recording the meter saved in several parts says which part it is, and as it opens it looks for the other parts: **Review all N parts together** combines them. **Other parts of this recording** lists them a page at a time (the recorded span, encounters, the records each holds and how they continue, how it was saved), opens another part, and combines any 2 to 32 connected parts with **Review connected parts**;
- **the combined review** (unranked): its note, **Back to source part**, **Export combined review** (saved where you choose), each source part to open, the runs across the parts and each player's totals; the fight in view stays in view;
- **other uploads of the same fight:** the party members' uploads the log server links to this one, each to open, and **Combine all N recordings of this fight**: the log server's combination of them, with where each recording's records came from and what it added, until **Back to this recording only** or another encounter is chosen. Another public upload only seen is said so.

The review's movement replay still opens in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 10 (0.2.466)

**A log's review in the app's window now shows each character's build**, as the web page does:
- **Character builds:** a button for each character in the encounter, in their class's colour, opens their build in place of the review;
- **the build:** the official profile saved with the log at upload, or that none was, with when it was received and read; the character's portrait, level, class, server and region, gear score and combat power; their stats, equipment, skills (and whether each is equipped), pet and wings with the pet's genus, and Daevanion boards, with their pictures from the official site; and every field the official service recorded, unfolded on request. **Export this profile JSON** saves it;
- **Fetch current official profile (not historical)** looks the character up on the region and home server you choose, as a preview that leaves the saved build as it is; **Return to saved historical profile** goes back to it;
- **← Back to log** returns to the review.

**Class colors** beside the player opens the class colours' panel: class colours on or off, a palette applied with **Apply**, a colour for each class, and **Reset class colors**. The colours are drawn at once and kept by the app, as Settings keeps them.

The review's movement replay still opens in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 9 (0.2.465)

**A log's review in the app's window now compares it with other logs**, as the web page does:
- paste another shared log's link or ID and press **Compare log** (a link that names an encounter opens at it), or choose an a2log file on this computer with **Compare a local a2log file**;
- each comparison shows the other log's title, its encounter to choose, and whether its boss, type, game version and difficulty differ from this one's;
- each of your players' recorded DPS beside the same-class player you choose in the other log, and the difference; players are never paired automatically;
- **Remove** lets a comparison go.

The review's movement replay still opens in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 8 (0.2.464)

**A log's review in the app's window now has its foot**, as on the web page:
- **Matched public comparisons:** each player's standings among the log server's public logs, by server, region and world, now and as at their upload: their rank, percentile, samples and distinct identities, or why a scope has none (no verified profile, too few comparable logs, not uploaded, an unranked capture). Then the run's speed, on the recording player's world when the party spans several. **Refresh rankings** asks again.
- **The encounter's metadata:** its boss, type, game version and difficulty; for a completed recording on this computer, **Encounter metadata for comparisons** corrects them, on this encounter or its whole run, and saves them to the recording (an uploaded copy is unchanged). The standings are asked for again once it is saved, and the fold stays open with what was saved said.
- **Report this shared log:** a reason and details sent privately to the log server's operator, with the receipt it gives.
- **Publish this log:** a recording uploaded at the visibility chosen, with the link to it (opened in your browser) and any warning about its delete token; My Uploads reads it again.

The review's other sections (comparisons with other logs and the movement replay) still open in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 7 (0.2.463)

**A log's review in the app's window now has its Encounter insights**, shown when **Encounter insights** beside the player is ticked:
- what the encounter's log holds, kind by kind (hits, effects, deaths, HP readings, casts, buffs and more), each recorded, not recorded or unavailable;
- the peak recorded pressure windows (the most damage done, healing done and damage taken in 1, 3 and 5 seconds) and the incoming abilities by source, recipient and ability;
- the bosses' HP milestones (the first reading at or below 75, 50, 25 and 0%);
- the healing between players, and how much of it was effective and how much overheal, by healer and by healer and recipient;
- the imported buff windows, each ability's observed effects, and the opening sequence of effects;
- the player chosen and the pets shown narrow the rows, as on the web page.

Two notes join the capture quality's, folded: the **automatic encounter context** (how the meter placed the encounter in the catalog, and the catalog's NPCs) and the **mapping coverage** (the recorded IDs the bundled catalog doesn't name), whose **Export mapping report** saves the report as a file.

The review's other sections (rankings, reports, comparisons and movement replay) still open in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 6 (0.2.462)

**A log's review in the app's window now has its Player death recaps**, under the enemy encounters when **Death recaps** is chosen:
- each recorded death of your party in the encounter (a player's alone when one is chosen), with the window before it (up to 10 seconds, back to no earlier than the player's previous death), the damage taken and healing received in it, the latest HP reading and the last hit before the death marker;
- **Open recap** shows that death's last effects and HP readings, timed from the death marker; the first is open to begin with;
- for a PvP opponent, their own deaths, built as the analyzer builds your party's, and your party's deaths they struck in;
- why there is none: an older log the analyzer hasn't read for its deaths, a selection without death markers, or one the session's limit of 200 recaps left out.

The review's other sections (insights, rankings, reports, comparisons and movement replay) still open in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 5 (0.2.461)

**A log's review in the app's window now has its Casts, buffs and break gauge**, under the abilities and skills, with its tabs:
- **Rotation:** each player's skill casts, casts a minute, procs and dodges; the recording player's MP (where it started and ended, its lowest, spent, restored, and the time under a fifth); and how often a chain skill followed while its window was open;
- **Buffs & debuffs:** the buffs on the party, the debuffs on enemies (a boss's marked) and the enemies' effects on the party, each with its uptime, time, applications and who gave it. For a PvP opponent: the buffs on them, your party's effects on them, theirs on others, and their imported buff windows;
- **Crowd control:** the crowd control your party landed, by player and state and each application, with how long it held and how it ended (a soft state marked as one); in PvP also what was landed on your party; for an opponent, theirs on your party and your party's on them;
- **Break gauge:** each boss's gauge, readings, what was drained and the breaks, the gauge over the fight with each break shaded, and each player's share and damage during breaks;
- **Boss casts:** the skills the bosses (and their adds) cast, when, and at whom, and the casts in order;
- **Buff contribution:** the estimate of what each player took from others' buffs and added to others', who added what, the credited buffs and the check against the fight's own hits;
- **Hide** folds the section away.

The review's other sections (death recaps, insights, rankings, reports, comparisons and movement replay) still open in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 4 (0.2.460)

**A log's review in the app's window now has its Abilities and skills**, under the view chosen, with its tabs:
- **Ability contribution:** each player's abilities as bars against the largest, in the player's class colour, the top twenty, with the amount; the name and amount show on hover;
- **Abilities:** every ability's effects, amount, share, rate (damage done on the active clock), average, smallest and largest;
- **Skills:** each skill's casts from the game's own cast records, the average gap, the cooldown the game sent, how many casts fit in the fight at that cooldown and the share used, the cast time, and the first and last cast. **Hide procs and passive effects** leaves out the effects no one cast. In PvP, an opponent's casts are read from the log too;
- **Cast timeline:** every press over the fight, a lane per player, each press its skill's tile with the line of its cast time under it. Point at a press to see its time, target and cooldown;
- **Hide** folds the section away.

Also fixed: in the class colours (Settings, and **Class colors** on a log's page in the web interface), choosing a palette no longer saves the colours unchanged before you press **Apply**.

The review's other sections (actions, death recaps, insights, rankings, reports, comparisons and movement replay) still open in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 3 (0.2.459)

**A log's review in the app's window now has its Table, Timeline and Events views**, chosen at the right of the metric tabs:
- **Events:** every event of the encounter, a hundred to a page (**Previous**, **Next**), with a spreadsheet's filters:
  - **Event**, **Caster / attacker**, **Recipient / target** and **Ability** each open a list of their values, each with how many events have it. Tick the ones to keep, find them with the search, or keep **All**, **None** or **Only the found**;
  - a **Time** range in seconds and an **Amount** range, and **Sort** by time or by amount, largest first;
  - the events kept, their total, average, smallest and largest, and when they start and end. **Clear filters** lets them all go.
- **Timeline:** the recorded effects in a window of 15, 30, 60 or 120 seconds, or the whole encounter, a lane per player. Each hit or heal is its skill's tile, three stacks deep, and each death a red cross. Move the window **Earlier** or **Later**, type its **Start** or scrub to it, or click the graph to move it there. Point at an effect, click it, or use the arrow keys to see it. Collapse or hide a player's lane, or choose whose lanes show under **Player timeline visibility**. **Timeline**, **Skills**, **Deaths** and **Healing** choose what it shows.
- **Table** is the summary, as before.

The review's other sections (abilities and skills, actions, death recaps, insights, rankings, reports, comparisons and movement replay) still open in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 2 (0.2.458)

**A log's review in the app's window now draws its graph and its enemies too:**
- **The rate chart:** the total damage done (or healing, or damage taken, by the tab chosen) each second as bars under its ten-second average, or each player's series in their class's colour (**Graph style**). The bosses' HP is drawn in red on the right scale; in an opponent's view, their own. Move the pointer over it, click it, or use the arrow keys to see every player's rates and each boss's HP at that moment. Hide a series by its button, and bring them all back with **Show all series**;
- **Recorder ping:** the recording connection's latency over the fight, its average, least and most, each sample on hover;
- **Remaining boss HP**, as last recorded;
- **Enemy encounters:** each enemy once by name (an add's spawns together, with their count), its portrait when the app bundles it, its creature type, the damage it received and when it was seen. **Filter** narrows the review to it, and **All enemies** shows all again. The summons nobody struck are folded away. An NPC the game data names only by its number takes the community's name for it;
- **Graph**, **Pets** and **Combine pets with owner** choose what the review shows.

The review's other sections (timeline, events, abilities and skills, actions, death recaps, insights, rankings, reports, comparisons and movement replay) still open in the web interface, from the button on the page.

## A combat log's own page in the native interface, part 1 (0.2.457)

**A recorded or shared log's review opens in the app's window too**, in place of Combat Logs' views, with **← Back to combat logs**. It opens from wherever a log is linked: your recorded encounters and recordings, the community's logs, the featured encounters, your records and your account. So far it shows:
- the encounter, chosen by combat mode, run and encounter, and a player, or in PvP an opponent to read the fight from their side;
- an arena match's result, rating, fighters and rounds; an opponent's records and whom they struck; the heals left out of a PvP fight or rebuilt in an older log; and where the version, zone, difficulty and region come from;
- the capture's quality, with how a cut fight was joined (and the other part or encounter that holds the rest), and the run timing and boss progression;
- the summary: every player's damage done and taken, DPS on the shared active clock, healing, HPS, deaths and revives, sorted by **Summary**, **Damage Done**, **Damage Taken** or **Healing**, with each player's parse from the log server (**Refresh rankings**). Names are in their class's colour, your palette from Settings when you set one.

Its other sections (the graph, timeline, events, abilities and skills, actions, death recaps, insights, rankings, reports, comparisons and movement replay) open in the web interface for now, from **Open the full review in the web interface** on the page.

## Combat Logs' analyzed encounters in the native interface (0.2.456)

**An analyzed encounter opens in the app's window too**: a fight you analyzed from an AbyssLogs or A2DIL link, or from a file. It opens in place of Combat Logs' views, with **← Back to combat logs**, when you analyze a fight, when you open one under **Analyzed encounters**, and from Gear & Advice's fights:
- **Encounter:** the party, to analyze the fight as another of them; **Share link**; its notes, its AbyssLogs page and the file it is saved in; its casts a minute, multi-hits and idle time; and its **parse card**. The card has the player's figures, then:
  - **DPS:** damage by skill as a ring with the five largest skills, the highest hit, the DPS over the fight (each second, and the ten-second average), and every skill's hits, DPS, average, most and damage;
  - **Defense** and **Accuracy**;
  - the skill rotation.

  From 900 px wide the card shows every section at once in two columns, as the web card does; narrower, it has tabs, and the tab you chose is kept for the next card.
- **Buff uptime**, with the idle gaps;
- **Compared with your optimal rotation:** the share overlap, the optimal DPS, tips, each skill's shares and casts, and the specializations;
- **Compared with top players**, when the app has the class's top logs.

Only the log review, a recorded or shared log's own page, still opens in the web interface.

## Combat Logs' featured encounters in the native interface (0.2.455)

**The featured encounters open in the app's window too**, read from your log server as the web page reads them:
- **Their cards** stand at the top of Combat Logs, above the views. Each encounter shows its boss's portrait, its title, boss and difficulty, and nine cards with their top three: progress, speed and execution by team, the all stars by role, and each role's classes by median DPS. Encounters stand side by side wherever two fit. Nothing is drawn when no encounter is featured;
- **Their pages** open in place of the views, with **← Back to combat logs**:
  - **Race Summary:** the phases over one bar, filled as far as the leading team got, each team under the phase it is on, the teams that finished under **Complete!**, and a closer look at the leading teams;
  - **Progress:** every team by how far it got, then the final-boss kills;
  - **All Reports:** the encounter's public logs, newest first;
  - **Rankings:** the players on one boss by DPS or healing, for one class or all, or each team's fastest run;
  - **Statistics:** each class's spread on one boss.

  The race, progress, rankings and statistics can be narrowed to a region. A log opens in the web interface, a ranked player's at the ranked fight.

Names are drawn in their class's colour, from your palette in Settings when you set one. A figure the server leaves out reads "—". Every part of Combat Logs is now in the app's window except a log's own page, which still opens in the web interface.

## Combat Logs' Personal records in the native interface (0.2.454)

**Personal records opens in the app's window too**, read from your log server as the web page reads it, under its filters (mode, metric, encounter type, game version — the latest submitted first —, boss, difficulty, region and party size):
- **Recorded boss defeats** (PvE), read once you open them: each boss and context's region and version, map and instance, last recorded defeat and how long ago, its observations, its latest engagement and roster, and its source log. Search the bosses shown, or read them again;
- **Class performance:** each class's distribution per encounter as a box (range, quartiles, median) in the class's colour, which is your palette from Settings when you set one, with its median, range, parses and coverage;
- **Personal records:** a character's best records and every matching public attempt, found by name, server (chosen by region and faction) and, when known, its database ID, fifty to a page;
- **Character consistency and trends:** each matched group's spread and trend, its samples drawn in upload order (hover a point for its time and rate), and each sample's log.

Every Combat Logs view is now in the app's window; a log's own page and the featured encounters still open in the web interface.

## Combat Logs' community views in the native interface (0.2.453)

**The community's combat logs open in the app's window too**, read from your log server as the web page reads them:
- **Community Combat Logs:** every public fight, newest first, fifty to a page (**← Prev**, **Next →**). Each row shows the boss and its portrait (when the app bundles it), the difficulty, the party with its classes (a **?** when the game's party list was not captured), the time, who uploaded it, when, and the product. **view** opens the fight's log. Choose PvE or PvP: a PvP fight is named by its zone and its kind. Filter by boss, difficulty, encounter, region, product and party size. Mini-bosses stay hidden unless **show** is ticked, a choice shared with your recorded encounters;
- **Completed-run speed:** completed runs ranked by time among runs of the same instance, route, difficulty and party size, under the same filters;
- **Boss progression:** each boss's attempts, kills, wipes, kill rate and fastest kill, by difficulty, region and product;
- **Highest observed build points:** each class's highest reported skill, stigma, Daevanion and Ariel points.

The view shown is read again when you come back to the page. **Personal records** and a log's own page still open in the web interface.

## Combat Logs' My Uploads and My Character Identities in the native interface (0.2.452)

**My Uploads and My Character Identities open in the app's window too**, as the web page draws them:
- **My uploads:** the private credentials of the logs this computer uploaded. **Refresh** an upload to see its visibility and its shared link from its server, then:
  - change its visibility (public only once you confirm);
  - replace its private link;
  - appeal a moderation hold once;
  - **Delete upload** from its server, or **Forget credential** here.

  Filter by title or ID, server and the visibility last seen, twenty-five to a page. **Export private credentials** to a backup, **Import private backup**, or recover an older upload with its original delete token. Reviewing an upload's log still opens in the web interface;
- **My Character Identities:** the characters your public recordings on the share server can claim (three where you were the recording player). Each can be:
  - claimed, renewed, recovered, or challenged with newer recordings;
  - released, or withdrawn while pending;
  - hidden in other uploaders' public logs, leaderboards and parse brackets;
  - appealed after a revocation;
  - forgotten here.

  Its state shows: verified, pending, contested, revoked, held by another uploader, or how many more recordings it needs.

Both read themselves again after an upload. **Community Combat Logs** and the other views still open in the web interface.

## Combat Logs' Saved Logs whole in the native interface (0.2.451)

**Saved Logs is whole in the app's window now**: its recorded encounters and its upload queue are drawn there too, as the web page draws them:
- **Recorded encounters by type:** every fight of every recording this computer saved, fifty recordings at a time (**Load more recordings**), in sections by kind (PvP, world and field bosses, raids, the dungeons, the open world), the first section open. Each row shows the boss's portrait, its role, difficulty, length and when it was saved, and **view** opens it at that fight. Filter by boss, kind, role, difficulty and the days saved. Mini-bosses are hidden unless **show** is ticked, and that choice is kept;
- **Upload recordings:** the saved parts, twenty-five to a page (**Newer**, **Older**) or one recording's parts (**Show recording**), filtered by name, recording or encounter type. Put up to a hundred in the queue, then **Upload selected / retry remaining** sends each as its own report to your log server, as the web page does:
  - a file that changed since it was queued stops the batch;
  - an upload whose outcome is unknown is retried only once you tick that you checked My uploads;
  - a connection, sign-in or rate-limit refusal stops the batch;
  - **Cancel after current upload** stops it before the next file;
  - the queue's recovery checkpoint is kept by the app (never a key, a private link or a credential). **Restore saved queue** brings it back, and it can be imported or exported as a file. **Export upload results** saves what each upload did.

Saved Logs stays as it is while you look at another list or view, so an upload under way goes on. Its recordings, folder, log server and encounters are read again when you come back to the page.

## Combat Logs in the native interface, part 1 (0.2.450)

**Combat Logs opens in the app's window now**, with its views (Browse logs, Completed-run speed, Boss progression, Highest observed build points and Personal records) and its lists (Community Combat Logs, My Uploads, Saved Logs and My Character Identities) as the web page has them. **Saved Logs** is drawn there:
- **Analyze** a fight from an AbyssLogs or A2DIL link (for a party log, name a player), or from a file with **Choose a file…**: an AbyssLogs segment (gzipped or not), aion2calc JSON or CSV. Its progress shows beside it, and its analysis opens once it is done;
- the folder every analyzed log is saved in, with how many files it holds and **Open folder**;
- **Share to a log server:** its address, its upload key (only whether one is saved is shown), who can see your uploads, and **Save**;
- the **Analyzed encounters**, each with **Open**.

The other views and lists, the recorded encounters by type, the recordings to upload, and an encounter's analysis still open in the web interface: **Open it on the web page**.

## Account's Legions in the native interface (0.2.449)

**Account is whole in the native interface now**: its **Legions** open in the app's window too, as the web page draws them:
- **Your legions**, each with its server, the character you are in it as, your role and its members. Without a claimed character, it says where to claim one (Combat Logs → My Character Identities);
- **Join with an invite link**: paste the link, **Look** at the legion it opens, then **Join** with one of your characters on its server;
- **Find a legion** by server and name, and open one;
- **Found a legion** with one of your claimed characters, its faction and a line about it;
- **A legion's page:**
  - **Ask to join**, with a message, or withdraw the request;
  - as a member, its members with their roles. A leader makes officers and members, hands the legion over and removes members; an officer removes members;
  - those asking to join, approved or declined;
  - its invite links: how long one lasts and how many it admits, a new one shown once with **Copy**, and old ones revoked;
  - whether it shows on the featured encounters' race and progress pages;
  - its shared logs, filtered and paged as My logs;
  - **Leave the legion**, or **Disband** it once its name is typed.

## Account's logs and top parses in the native interface (0.2.448)

**Account's My logs and Top parses open in the app's window too**, as the web page draws them:
- **My logs:** filtered by boss and by the days they were uploaded (From and To, in your computer's days), fifty to a page with **Previous** and **Next**. Each log links to its page (in the web interface for now) and shows whether it is under review, its boss, character, upload time and length, with its **visibility** to change, **Edit** for its description and **Delete**. **Add this app's uploads** adds the uploads and characters this app holds to the account;
- **Top parses:** your best run on each boss and difficulty for each of your characters, with its parse in its colour (gold for the best run of its bracket, a provisional one paler). Filter by boss, difficulty, class and character, sort by any column, and page through 25, 50 or 100 at a time. An older log server's whole list is filtered, sorted and paged by the app.

**Legions** still opens in the web interface.

## Account in the native interface, part 1 (0.2.447)

**Account opens in the app's window now**, as the web page draws it:
- **Signed out:** what an account offers, **Create my account** with an optional name, and under **I already have an account**: **Sign in with Discord** (your browser opens; the page waits for it), **Link with a code** from the website, and **Recover with my uploads**. It says why it is signed out: a sign-in that ended, one on another server than Settings uses (with **Sign out**), or no log server chosen;
- **Signed in:** the account's name with its logs and characters, and its tabs;
- **Sign-in & security:** the name with **Rename**; **Approve a website sign-in** by the code the website shows (it first says which browser asks, and whether it started on this computer's internet connection) and **Open the website signed in**; the Discord, passkeys and desktop apps it has; where it is signed in, each with **Sign out**, and **Sign out everywhere else**; its recent activity; and **Close the account**;
- **Sign out** stands on the page, where the web page has it in its header's account menu.

**My logs**, **Top parses** and **Legions** still open in the web interface: **Open them on the web page**.

## The whole advice in the native interface (0.2.446)

**Gear & Advice is whole in the native interface now**: its advice's last window, **Genus Insight**, is drawn in the app's window too, as the web page draws it:
- the note on where the genus lines come from, and the **genus roll targets**;
- the five genera's tabs, each with its recorded level, and the **genus coverage**;
- the chosen genus's **Insight ring** and its **nine slots**: a locked slot and what to roll for once it opens; a slot not recorded and what to roll for in it (or, in slot 4, a possible line to chase); a line saved with its modeled gain, and whether it is the best modeled line for its slot or what to reroll for (hover a slot for what to roll for and the next two);
- every slot's rolls, folded: what to roll for at the best listed grade, the next two, and how many options it has;
- beside them, **what to roll for first**, **your fight time** per genus as a bar, the **line to chase**, and **the order to level the genera in**.

The genus chosen stays chosen for the next advice shown, as on the web page, and **Copy as text** copies the chosen genus's rolls and the lines saved.

**Saved Results shows a saved advice in the native interface too**, with every window Gear & Advice draws; it no longer sends you to the web page for it.

## The advice's arcana, titles and Pantheon in the native interface (0.2.445)

**Gear & Advice draws the advice's arcana, titles and Pantheon in the app's window too**, as the web page does:
- **Arcana:** each slot's card with its variant, deity stat and priority, the skill options to chase at their target levels (each with its skill's icon), the ideal and average gains, and under **YOURS** the cards you have: keep or replace with the gain, then what each holds (its deity stat, other stats, skill options, grade and option levels, equipped or in your inventory);
- **Titles:** each slot's title equipped, the best you own (once you have listed your titles) and the best in slot, each plate with its equipped and owned bonuses, gain and how to earn it. A slot no title adds damage to is ranked by how much its titles cut the damage you take. Then the titles worth collecting for their owned bonus;
- **Pantheon:** the ten deities with your points, their effects and what 10 more points are worth (the best for damage marked), the arcana's deity choices, and the **recommended board**: the colossus, statues and artworks on their stands with the decorations' pictures (hover a stand for its deity points, gain and where it comes from), the board's totals, each ring's pieces and the next best ones.

**Copy as text** copies each of them as on the web page. The genus recommendations still open in the web interface: **Open them on the web page**. The app's icon cache now also serves the decorations' pictures from aion2hub.com, which the web page loaded itself; it fetches nothing else from that site.

## The advice in the native interface (0.2.444)

**Gear & Advice draws its advice in the app's window now**, as the web page does, under the line saying when it was calculated:
- **Top changes:** each change's area, words and simulated DPS gain, biggest first, with **Copy as text**;
- **Skill specialties:** each skill's effective level and selection slots, the effects recommended for your equipped build (an effect the model cannot tell from the skill's other open effects marked *either*), all its effects and what unlocks them, folded, and its next unlock;
- **Equipment:** the paper doll, armor down the left, accessories down the right and the arcana under the character, each slot in its grade's colour with ▲ for a better item in your inventory, ◆ for the next goal's gain and # for its upgrade path step. Click a slot to see *Wearing → From your inventory → Next goal → Best in slot* as item cards, with their rolls, skill options, the rolls to chase and links to the items' pages;
- **Upgrade path:** one change at a time, biggest gain first, each with its rolls to chase, its gain and the gain so far, scrolled sideways when it is longer than the window;
- **Your fights** (how many were saved and from where, the rotation compared with the optimal one, the recent fights with a link to each one's analysis on Combat Logs) and **Model calibration**.

The arcana, titles, pantheon and genus recommendations still open in the web interface: **Open them on the web page**.

## Gear & Advice in the native interface (0.2.443)

**Gear & Advice is native now**, but for the advice's full view. The app's window draws Character → Gear & Advice itself, as the web page shows it:
- **The character** to advise, chosen among those imported on My Character, and **Run advice**: its progress as it runs, with its log. The advice kept from the last run says when it was calculated and what has changed since. Opening the page, or another character, shows the advice kept, or runs it when there is none;
- **The inventory:** the items the character wears and those added from the bag and warehouse, each with its rolls, skill options and source. **Edit** and **Remove** work on those added, and the catalog's search adds more;
- **The item panel:** an item's enchant level with the catalog's stats at that level, its random rolls (each a stat of its pool and its value), its skill options and a note;
- **Genus Insight:** the Genus editor and the row that reads it from the game, as on My Character. Saving the lines sets the advice aside until it runs again;
- **Titles you own:** the Title window's pages read from the game, whether each was read with "Show unacquired titles only" ticked, the titles they say you own (put in the list, or added to it), and the list kept with **Save titles**.

The advice's full view (the paper doll, upgrade path, arcana, pantheon, genus, titles and fights) still opens in the web interface: **Open the advice** shows it there.

## My Character's Pet Genus Insight editor in the native interface (0.2.442)

**My Character's Pet Genus Insight panel is whole in the native interface.** Under its title, below whether the saved lines count and the PvE enemy mix, are the character's saved lines in the **Genus editor**, as the web page draws it:
- the five genera's tabs, each with its recorded level, and the chosen genus's **Insight level**;
- its **Insight ring**, following the lines as you type them;
- its **nine analysis slots**, a stat and a value each, cleared one at a time, a locked slot closed;
- **Advanced JSON**, to repair older entries, and **Save genus lines**. The draft is kept across the tabs until it is saved.

**Read from the game** fills the draft from the game's Genus Insight panel, with the text recognition built into Windows:
- the game screen after a three-second countdown;
- a screenshot, chosen or pasted (Ctrl+V on the row);
- the **Read the game screen** hotkey pressed in the game, whose reads the row takes while the panel is open. A read is checked before it is saved: the lines it is unsure of are marked until you type them in.

An optimization that counts the saved lines first waits for them to load and asks you to save your edits, as the web page's does. Gear & Advice's Genus editor is still the web page's.

## My Character's survival options and skill reserves in the native interface (0.2.441)

**All of My Character's options are native now.** Its last two panels open in the app's window as the web page draws them, each closed under its title until you open it:
- **Survivability · preserve HP while optimizing damage:**
  - whether the crystal boards' HP is kept, its minimum, and your current maximum HP for the scenarios;
  - the **incoming-damage scenarios**: hit damage, incoming DPS, seconds, healing and HP reserve. Each has its **timed pressure reductions**, which can link a skill and a supporting effect and assume a cooldown. The table scrolls sideways in its panel on a narrow window;
  - the **outgoing action-time windows**, with the same links and a cooldown reserved in the rotation;
  - **Import recorded incoming damage** from an a2log file (an encounter, a recipient and a window), and **Import optimized PvP opponent benchmark** from saved optimized PvP results;
  - up to eight scenarios, eight action-time windows, and eight reductions in each scenario.
- **Retain trained skills and equipped stigmas:** a minimum level for any skill or equipped stigma, and the supporting effects of active skills to keep.
- What you set is kept for each character, and an optimization from this window sends it, as the web page's does. A minimum outside its range is said, and the optimization waits for it.
- A character search, and a large recording's import, now wait as long as a browser would; the window gave up on the official site after a few seconds.

## My Character in the native interface (0.2.440)

**My Character is native now.** The app's window draws Character → My Character itself, as the web page shows it:
- **Search** a character by name in a region and **Import** it, or open one imported before (newest first). With **Settings → My Character at launch**, the one opened last opens from its last snapshot, or refreshed.
- **The character:**
  - its DPS in each scenario and the points spent of each budget;
  - where its budgets come from, and its warnings;
  - the totals to optimize with: what the profile shows spent, or what you type above it, kept for that character. The class's highest reported totals are shown for reference only;
  - the game version and the damage objective;
  - whether the saved Pet Genus Insight lines count, with the PvE enemy mix.
- **Optimize** a PvE, PvP damage or World PvP build: its progress as it runs, then its score and gain, the model's note, the community preset's word, what changes, and the optimized build in the result windows. A run goes on while you look at another character, and is shown on its own character's page.
- Not here yet:
  - the HP reserve, opponents and action windows, and the trained-skill reserves: an optimization from this window keeps the build's HP and reserves no skills;
  - the Genus lines themselves, which are edited on Gear & Advice for now.

## The Build Planner page in the native interface (0.2.439)

**The Build Planner is native now.** The app's window draws Character → Build Planner itself, as the web page shows it:
- **Welcome:** the three steps to your best build (My Character, Gear & Advice, Live Meter), each opening its page, and the Discord link. **Hide** keeps it hidden.
- **Build planner:**
  - the optimized builds, the community's presets and the examples, each with its weighted or scenario DPS; **Refresh presets** checks the community's;
  - **Optimize** a class in PvE, PvP damage or World PvP with your skill, stigma, Daevanion and Ariel crystal budgets. The log server's highest reported totals for the class fill them in, and its note says they are not verified caps;
  - the job's progress as it runs;
  - **Saved results** opens that page.
- **The chosen build** in its result windows, all ten of them, its stat priority filled in when its job ends.

The builds are read each time you open the page, with the chosen build and the class's budgets.

## The Pet Genus window in the native interface (0.2.438)

**Every result window is native now.** A saved build's **Pet Genus Insight** window opens in the app's window, as the web page draws it:
- whether Genus Insight lines were saved and scored, with links to My Character and Gear & Advice, where you enter them;
- the five genera, each with its recorded level: choose one to see it;
- its **Insight ring**: the nine analysis slots round the genus's sigil, name and level, a saved line's slot in gold, an unrecorded one gray, a locked one dim. Point at a slot for its line;
- its nine slots' analysis: the effect saved, its value, its DPS contribution and the model's word on it;
- **Roll for**: the best candidates to roll for, and each slot's aim, its next two, its saved line, its next step and its options;
- **Genus coverage**: the levels and lines recorded for each genus and its next milestone, with the catalog's basis;
- **Genus roll targets**: each genus's damage-line target with its catalog range;
- the model's assumptions and the enemy mix, folded as on the web page.
- On a narrow window the analysis goes under the ring.

An advice's full view and contributing a community comparison are on the web Saved Results page for now.

## The Skills hotbar and Macro windows in the native interface (0.2.437)

**Two more result windows are native now.** A saved build's **Skills hotbar** and **Macro & rotation** windows open in the app's window, as the web page draws them:
- **Skills hotbar:** where to put each skill, in the game's rows of twelve (the last row first). Each slot shows the skill's picture with its key and level, its name, and whether it is pressed by hand (edged in gold), held to charge, or a macro key and how many skills it holds; then how to use the manual skills and which key to keep for the macro. **Copy as text** lists every key.
- **Macro & rotation:**
  - the five steps to set the macro up in the game;
  - the macro as the game's editor lists it: each numbered line with the skills its hotbar key holds, in the order they are cast, the 10 ms delays between lines, and the key to save it to;
  - the manual skills and how to use them, the macro's estimate against the ideal rotation, and the optimizer's priority when several skills are ready;
  - **Copy as text**.
- A hotbar wider than the window scrolls across, and the macro's editor goes above its side on a narrow window, as on the web page.

Pet Genus is on the web Saved Results page for now.

## The Arcana and Titles windows in the native interface (0.2.436)

**Two more result windows are native now.** A saved build's **Arcana** and **Titles, wings & pet** windows open in the app's window, as the web page draws them:
- **Arcana:**
  - a character's arcana cards: each card's picture and enchant level, its name in its grade's colour, its deity stat (Time [Siel] +20.3), its skill levels and its stats;
  - **RECOMMENDED VARIANT PER SLOT**: each slot's variant (or either), and what each variant gives;
  - **SKILL ROLLS**: the value of each arcana slot's skill rolls, the best at +5 first, with its four best skills;
  - the deity and primary stats' totals in a window of their own;
  - **Copy as text**.
- **Titles, wings & pet:**
  - the titles, wings and pet the build wears, the wings in their grade's colour and the pet with its level;
  - the best titles for the build with their equip and owned bonuses, each title in its grade's colour;
  - the stats from the equipped titles.
- The cards sit five to a row, two on a narrow window, as on the web page.

Pet Genus, Skills hotbar and Macro & rotation are on the web Saved Results page for now.

## The Daevanion and Equipment windows in the native interface (0.2.435)

**Two more result windows are native now.** A saved build's **Daevanion** and **Equipment** windows open in the app's window, as the web page draws them:
- **Daevanion:**
  - a tab for each board, with its points used of its total;
  - the board: each node on its grid in its grade's colour, those the build takes bright and ringed, the others dim; a skill level is a circle with the skill's picture (its initials until the picture is read), the start a hexagon. Point at a node for its words, grade and cost;
  - beside the board: the points used (and the Ariel crystal's, when the build has any), the board's points and nodes, and the skill levels and stats all the boards give;
  - the board's key, and the stats as a grid under it;
  - **Copy as text** (each board's points and the planner link) and **Open in metabot planner**.
- **Equipment:**
  - the paper doll: the weapons and armour on its left, the accessories on its right, the class, who wears the gear and its combat power in the middle;
  - each slot with its item's picture and enchant level, the item in its grade's colour, its first four stats, its rolls, manastones, theostones and skill levels, and where it comes from;
  - the rolls to keep or reroll toward, best first, and where an enchant level is worth most;
  - the stats from the equipment, rolls and manastones, and **Copy as text**.
- On a narrow window the board goes under its side and the paper doll into one column, as on the web page.
- The Skills and Stigma counters show their words muted, as the web page does.

Pet Genus, Arcana, Titles & wings, Skills hotbar and Macro & rotation are on the web Saved Results page for now.

## The Saved Results page in the native interface (0.2.434)

**Saved Results is native now.** The app's window draws Character → Saved Results itself, as the web page shows it:
- **The list:** your saved optimizations and advice, newest first, each with when it was recorded, **Open** and **Export**.
- **Import previous result:** choose an exported result (at most 20 MiB); the app checks it and saves it again.
- **Export:** a saved result's file, where you choose.
- **Open:** the result under the list, with the date of its snapshot.
  - A build opens in its result windows: the side menu, and so far the **Overview**, **Skills** and **Stigma** windows.
    - **Overview:** the DPS, typical top build, crit chance, cooldown reduction and combat speed; the objective and the build's notes; the stat priority and damage share bars; and the healing share.
    - **Skills:** active and passive. Each skill shows its picture, level and where the level comes from, and its supporting effects, recommended, available or locked.
    - **Stigma:** each stigma's card and its effects.
    - **Copy as text** on Skills and Stigma.
  - The other windows (Daevanion, Pet Genus, Equipment, Arcana, Titles & wings, Skills hotbar, Macro & rotation), an advice's full view and contributing a community comparison are on the web Saved Results page for now, with a button that opens it.
  - An advice's text opens in its box.

The list is read each time you open the page.

## The Maps page in the native interface (0.2.433)

**The Maps page is native now.** The app's window draws Game → Maps itself, with the web page's three parts:
- **Interactive maps:** choose Verteron, Altgard, Poeta or Ishalgen. **Open provider** shows the InteractiveMap.app map in your browser: the native window does not embed the provider's page. The provider's notes and the other regional map references are as on the web page.
- **Abyss PvP heat map:**
  - the server matchups by region, the busiest one first, and every server pooled;
  - the square size, and **Refresh**;
  - what the map shows, or why there is none yet;
  - the map itself: the ground recordings have covered, each square in its step of the ramp, a dot for a square with a kill, and a diamond for each recorded boss;
  - what the pointer is over;
  - the key, and the 25 busiest squares as a table.

  It is read again every 15 minutes (or as the log server says) while the page is shown.
- **Farming routes:** each zone's attributed loops with their legs, all their waypoints, their sources and licences, and **Copy as text**, and its guide links. The zone follows the map chosen above.

Your choices last while the app runs.

## The Crafting page in the native interface (0.2.432)

**The Crafting page is native now.** The app's window draws Game → Crafting itself, as the web page shows it:
- **Recipe source and missing rules:** the snapshot's notes, its counts, its date and its source.
- **Recipes:**
  - search by item name or recipe ID;
  - filter by profession, faction, rarity and item type (only those the profession makes);
  - your crafting tier and level, with *Only what I can craft*;
  - the first 80 matching recipes, each saying whether you can craft it.
- **A recipe:**
  - where you stand against it, and its community-measured success rate where there is one;
  - the planned completed crafts, and the expansion of source-linked intermediates;
  - the normal and combo products with their item stats, an enhancement preview and the possible random rolls;
  - the combo checks with an assumed effective rate, and the seeded scenario, which gives the same count as the web page for the same seed;
  - the material plan with what you own, the listed fees and its warnings, and **Export this material plan** (a JSON file where you choose).

The items' pictures are the ones the app bundles, so the page needs nothing but the app. What you enter lasts while the app runs. Numbers are written as the browser writes them (`10,000`, `1.25`).

## The Pet Tracker page in the native interface (0.2.431)

**The Pet Tracker page is native now.** The app's window draws Game → Pet Tracker itself, as the web page shows it:
- **Pet Tracker:**
  - **Install Pet Tracker** while it is not installed, with what its install is doing;
  - its version and folder, and a newer release with its button (or the link to its releases);
  - *Use Pet Tracker with Aion 2 Calc*, *Show the Pet Tracker overlay* and the window it opens in;
  - its status line and **Open Pet Tracker**.
- **Now:** **Recent** or **Nearby**, **Hide maxed**, and the pets of the moment. Each shows its portrait, name and rank, souls toward the next rank with a bar, its family, Pet Tracker's notice and the star that pins it. A character Pet Tracker waits to link to its account is named, with **Link <character> to <account>**.
- **This session:** the souls gained and pets ranked up, each pet's souls and rank-ups, and **Reset session**.
- **Collection:** your whole collection, with its counts, a search, the family and rank filters, the sort by name or by closest to the next rank, and each pet's farming goal.

The page reads Pet Tracker every 1.5 seconds while it is connected (every 3 otherwise) and the collection every 10, only while it is shown. Pet Tracker's own settings (its accent, portraits and bars) apply as on the web page.

## The Gathering page in the native interface (0.2.430)

**The Gathering page is native now.** The app's window draws Game → Gathering itself, as the web page shows it:
- **Your totals:** gathers, items gathered, better-grade and failed results with their shares, and reward cubes.
- **Gathering:** each kind of node, everyone's or yours:
  - where it grows (in dungeons or the open world, and the places, the most gathered first);
  - how often it gives a normal, better-grade or failed result;
  - what it gave, in its grade's colour, how often, and how many a gather gives.
- **Dungeon materials:** each dungeon's reward cubes and the crafting materials they held, or every drop. "In cubes" is the share of claimed cubes that held a material; "How many" is the average count when it was there.
- **Your log:** your latest gathers and reward cubes, with where, what and which character.

Without everyone's drop rates (the log server does not have them, or cannot be reached), the page shows yours and says why. The note on sharing links to the native Settings page. Your records and everyone's are read each time you open the page.

## The Database page in the native interface (0.2.429)

**The Database page is native now.** The app's window draws Game → Database itself, as the web page shows it:
- **Game database:**
  - how many items, characters and encounters it holds, and when it last updated;
  - an update under way, with its phase, its progress, what it changed and its first errors;
  - the data folder.

  **Check for updates** and **Full re-sync** start an update. The page reads the database's state every two seconds while an update runs and every fifteen otherwise, only while it is shown.
- **Item catalog:** search by name and category. Each item shows its icon, its name in its grade's colour, its category and level. An item opens with its fixed stats, its enchantment steps, its random roll pool and its skill roll pools.

**Also:** the News and Timers pages show what the log server sends as plain text, never as markup.

## The Timers page in the native interface (0.2.428)

**The Timers page is native now.** The app's window draws Game → Timers itself, with the web page's four parts:
- **Regional event timers:**
  - the game region, and for Korea the matching group;
  - where the schedule comes from and when it is due for review;
  - your computer's time;
  - a card for each event: its days, hours and zone, whether it is a forecast, the window it is in or its next start counting down each second, the next start in your time and the event's, and the next three starts.

  The region and group are kept as the app's settings, as before, so the overlay's event strip follows them.
- **Field boss respawn reference:** the bundled reference by zone (Verteron, Altgard and the Abyss), with its search.
- **Field boss kills by server:**
  - the kills of your server, chosen from the live meter, in your faction's zones and the Abyss, or another server's or faction's;
  - when each boss is expected back, counting down, and what that rests on;
  - the previous kill and the logs it came from.
- **Recorded boss defeats:** the observations of a recorded region, searchable, each with its build, NPC, map and source logs.

A source log opens in the web interface; the schedule's sources open in your browser. The clocks move only while the page is shown.

## The News page in the native interface (0.2.427)

**The News page is native now.** The app's window draws Game → News itself, as the web page shows it:
- **The official headlines** of the region you choose (Global (English), Korea (Korean) or Taiwan (Traditional Chinese)), up to 20, in cards as many across as fit:
  - each with its picture, its category and date;
  - its title and short preview;
  - where it comes from and when it was read;
  - a button to read it on the official site.
- **Show** All, Notices or Updates, and **Refresh** to read the feed again.
- The status line says whether the official sources were read, and which were unavailable.
- The links (each article, and the official notice and update boards) open in your browser.

As on the web page, only an article on the region's official site and a picture on the official download server are shown. The region you choose is kept as one of the app's settings, and in a settings backup. The page reads the feed the first time you open it.

## The native interface by default, and in the installed app (0.2.426)

**The app and the meter overlay now open in the native interface**, drawn by the app in Python (Qt) instead of in a browser. Until now it was a preview you had to turn on in Settings.
- **On for everyone, once.** Each save of your settings also stored the old default, so a setting left alone can't be told from one you chose: the native interface turns on for everyone with this version. To keep the web interface, turn **Settings → Native interface** off; that choice is kept from now on.
- **The installed app comes with it.** The Windows, macOS and Linux builds now include PySide6 and its Qt. Until now the builds left them out, so the installed app opened the web interface whatever the setting said. Run from source, `pip install .` installs PySide6 with the app's other requirements; no separate `pip install PySide6-Essentials`.
- **What's native so far:** the meter overlay, and the app's window with the Live Meter page and Settings. The window lists every other page, which opens from it in the web interface as before.
- **If the native interface can't start on your computer** (a window that ends with an error as it starts), the app opens the web interface in its place and uses it, for the overlay too, until the app is started again. `aion2calc.log` in the data folder says why (`logs/overlay.log` for the overlay).
- **Starting the app again while it runs** now opens its native window and keeps it open. That window used to belong to the second start, which ends at once, so it closed within seconds.
- Each build's start-up check (`--smoke-test`) now also draws the native overlay off screen, so a build that can't draw it is not released.
- The download is larger by Qt's libraries. They come signed by The Qt Company, so a release has no more files to sign than before.

## The native overlay's counters with their icons (0.2.425)

**Native overlay, twelfth part.** The native interface's overlay (Settings → Native interface, a preview) now shows the counters across the top of its card as the web overlay does:
- **One row, each counter after its icon:**
  - your Odyle Energy beside the game's recharge item;
  - the Shugo Keys beside a key;
  - the Nightmare tickets beside a ticket;
  - the dungeon's weekly runs beside a calendar.
- **In full words where they all fit on one line.** Otherwise their counts, larger: the regular count, then the bonus in teal.
- Each counter's tooltip says it in full and what it counts. Over the game with no background, they lie over the chips' shadow.

## The native overlay's raid plan view (0.2.424)

**Native overlay, eleventh part.** The native interface's overlay (Settings → Native interface, a preview) now has the web overlay's raid plan view:
- **The toolbar's tabs** switch between the meter and the plan: the plan's map icon beside the metric chip, and in the plan view the meter's icon to come back.
- **The plan view** draws your saved Raid Planner plan on its map, the players' and enemies' markers moving along the paths you gave them and the areas (circles, rings, cones and lines) where you put them. A marker hidden in the planner, or outside its time, is not drawn.
- **Which plan:** with *Auto-play* on (Settings → Overlay, on by default) and a fight running against a boss a plan is bound to, that plan plays in step with the fight. Otherwise the plan you saved last plays round and round. The map's tooltip names the plan and the moment shown.
- With no plan saved, the view says where to save one. The plans are the copy the app keeps of the planner's, read again when the view opens and every 15 s while it stays open.

Back on the meter, the rows come back at once.

## The native overlay's arena mode (0.2.423)

**Native overlay, tenth part.** The native interface's overlay (Settings → Native interface, a preview) now has the web overlay's arena mode. In the Arena of Solitude, the Arena of Cooperation and a battlefield:
- **The card at the top** is your opponent's, or your current target's among the enemy players:
  - its class's emblem, its name, server and faction, and an Opponent or Target tag;
  - its HP (or Dead) and its HP bar;
  - its combat power, gear score, class, level and arena rating;
  - the round and the score, or the result and your new rating; in a team match, the share of the damage you took that it dealt, and its deaths.
- **The rows** show your DPS, damage taken and HPS at once, in the layout picked in the overlay's options:
  - *Compact* (the default): one row per fighter, the three figures side by side, each over a bar;
  - *Stacked*: a section for each metric;
  - *Versus*: you and your opponent face each other on the card, and each metric is a tug of war.

  In a team match your own three come first, then the party in the metric chip's metric, or all three for everyone with *All 3 for party* on.
- **The clock** names the match, with its score or the party's total.
- **The options** hold *Arena mode*, *All 3 for party*, *Player cards window*, the arena layout and the player cards' style. They are saved as settings, as on the web overlay.

Arena mode off, the overlay draws the meter as ever. The player cards window itself is still the web overlay's own window.

## The native overlay's clock, ping and toolbar (0.2.422)

**Native overlay, ninth part.** The native interface's overlay (Settings → Native interface, a preview) now lays out the rest of its card as the web overlay's compact layout does:
- **The header line is gone.** The fight's status moves into the clock's tooltip, and the metric buttons become one chip at the head of the toolbar, as on the web overlay.
- **Under the rows, as chips:**
  - the fight's clock: a mark (green while the fight runs, amber while the DPS clock is paused), the time, and the party's total for the metric shown; with the notes the web overlay gives it: *Paused*, the damage filter in short (*Boss only*, *PvP only*, *Bosses + PvP*), *catching up* and *Capture stopped*;
  - your contribution, now beside the training-dummy parse rather than in its place;
  - the identity line when an actor is in doubt;
  - the events strip.
- **On a line of their own:** the ping with its signal mark; the overlay's frame rate with *Show the overlay's own render FPS* on; and, to the right, the toolbar.
- **The toolbar:**
  - the metric chip (DPS, HPS, D.Taken; a click moves to the next);
  - the icons for the screenshot lock, a new fight, copy, options, start or stop, and hide, their words in the tooltips;
  - a green camera while locked, teal options while open, the play in green or the stop in red;
  - green or red for a moment to say how a press went;
  - with the colour cycle on, the toolbar turns through the hues.
- **The options** fold away under the toolbar: the pet grouping and the damage filters side by side, the opacity under them.
- **The card** takes the compact layout's darker colour and its padding in each background. With the top portion only or none, the rows run the card's width, as on the web overlay.
- **The lock** draws the card's edge dashed in green.
- **When the app does not answer**, the overlay says why and since when over the last reading, with a Retry button.

The chips float over the game with a shadow under their text (the glow and the halo take its place) and under the toolbar's icons, so they read over a bright game. The web overlay's Windows window has to put each chip on a dark ground of its own; the native window draws them as the web overlay does in a browser. With the sheen on, the colour cycle no longer turns the player names, as on the web overlay.

## The native overlay's rows and target card (0.2.421)

**Native overlay, eighth part.** The native interface's overlay (Settings → Native interface, a preview) now draws its player rows and its target card as the web overlay's compact layout does:
- **The rows:**
  - each class's emblem before the name, from the art the app comes with, and a green dot on your own;
  - rows a little taller than the row height setting, the bar darkening toward the card, your row edged in the glow colour with *Highlight my own row* on, and ME beside your name;
  - the rate in whole digits (23,400/s) and the share of the total to a tenth (51.2%), as the web overlay writes them;
  - the rank numbers of the top three in gold, silver and bronze;
  - DEAD beside the name, and the combat power as a chip with its crossed swords. In a narrow overlay the chip, then the share, step aside so the names keep their room.
- **The row effects** for your row and the top row: gold, rainbow, ember, frost, aether and starlight, held still in performance mode and when Windows' animations are off.
- **Long names** cut short scroll under the pointer, with *Scroll long names on hover* on.
- **The target card:**
  - the boss's portrait where the app has its art, else the target mark;
  - its name with the others struck in the same instant, by name; in a narrow card their names give way first and the count is never cut;
  - its HP in damage units where the community has measured it (1.2M / 2.5M) and its share to a tenth (47.0%);
  - the HP, time-to-kill and break bars inside the card, the break gauge striped once broken;
  - under them the time to kill, the enrage timer (red when the kill runs past it) and the break, written as the web overlay writes them (1m06s).

The bosses' portraits are the ones the app comes with; the web overlay can also show one the log server's community map links to.

## The native overlay's look (0.2.420)

**Native overlay, seventh part.** The native interface's overlay (Settings → Native interface, a preview) now takes the look you give the overlay in Settings, as the web overlay does:
- **Fonts and colours** (*Overlay colors & fonts*, *Overlay text effects & per-element fonts*): the overlay's font, size and weight, and each element's own font and colour:
  - the rate, the total and share, and the player names;
  - the header: the status line, the metric buttons and the toolbar;
  - the target line, its HP, its time to kill and the others struck (+N);
  - the labels, the ping line (with the Odyle, Shugo and Nightmare lines) and the identity line.

  An element left blank keeps the overlay's own look.
- **Text effects:**
  - *Text outline*, *Text glow* and *Halo*, in their colours. With both the glow and the halo on, the halo shows, as on the web overlay.
  - *Colour-cycle* turns the header's and the player names' colours through the hues every 12 seconds.
  - *Retroreflection* sweeps a sheen across the names.

  The cycle and the sheen hold still in performance mode and, on Windows, when *Show animations in Windows* is off. The toolbar's buttons and the player panel keep plain text, without the outline, glow or halo.
- **The time-to-kill bar** under the HP bar, in the *TTK bar color*, while the time to kill is shown.
- **The background image** (*Overlay background*) under the readings, at its visibility, zoom and darkening: behind the whole card, behind the top portion alone with the background mode at *Top portion only*, and not at all with *None*.
- **Auto-contrast text to image:**
  - *By brightness* paints the text dark over a light image and light over a dark one.
  - *Dynamic* paints it white and inverts it against what lies behind each letter.
- **Resizing** (*Resize the overlay by dragging its edges/corners*): grips on the right edge, the bottom edge and the corner drag the overlay's width (260 to 800 px) and height (70 to 800 px), kept for the next time. They stay live with click-through on. A height set in the settings makes the card at least that tall.

**Also in the native interface:**
- The toolbar's buttons go on to a second line when they do not fit on one, in a narrow overlay or a large font, as the web overlay's do. The target line wraps between its parts. Both used to be cut short.
- A font size changed while the overlay is open now reaches all of its text. The status, target and counter lines used to lose the overlay's text size until it was opened again.

## The native overlay's events strip (0.2.419)

**Native overlay, sixth part.** The native interface's overlay (Settings → Native interface, a preview) now shows the events strip the web overlay shows, on by default:
- **The next events** of the region you picked on the Timers page: rifts, the Shugo Festival, invasions and sieges, starting within 15 minutes or running now, with when they start, how long the entry stays open, or when they end. Each is a community forecast, not live status, and says so in its tooltip.
- **Field bosses seen killed** on your server by the meter's uploaders, from 15 minutes before each is due back.
- **The three soonest** on one line; the strip stays up between fights.
- **The sound**, with *Play a sound when an event notification appears* on: the system's alert sound when a new event enters the strip. The native interface has no audio yet, so the web overlay's chime and your own uploaded sound are not played.

The schedule is computed as the Timers page computes it, in each region's own time zone, through daylight-saving changes. The native overlay's results were checked against the web pages' engine.

## The native overlay keeps to the game window (0.2.418)

**Native overlay, fifth part.** The native interface's overlay (Settings → Native interface, a preview) now behaves on the desktop as the web overlay does:
- **It shows with the game.** On Windows it shows while the game runs, and hides when the game closes or is minimized, so it never sits over other programs. With *Keep the overlay visible even when the game is not in focus* off, it shows only while the game has the focus. Locked for a screenshot, it stays up.
- **It opens where you put it,** checked against your monitors:
  - on a rearranged desktop it goes back to the same spot on the same monitor;
  - a place no monitor shows any more is not used, and with nothing kept it opens by the game window's corner;
  - the place is kept in the screen's pixels, as the web overlay keeps it, so both open in the same spot.

  With *Remember where I drag the overlay* off it follows the game window instead, snapping to its edges or growing upward as those settings say.
- **Click-through keeps the buttons.** On Windows, with click-through on, clicks pass through to the game everywhere but over the overlay's buttons, ticks and slider. *Hover to interact* opens the whole overlay to clicks once the pointer has rested on it for five seconds, its edge showing it open. On other systems click-through still takes the whole window.

## The native overlay's graph, live rates and identity line (0.2.417)

**Native overlay, fourth part.** The native interface's overlay (Settings → Native interface, a preview) now shows more of what the web overlay shows beside the rows:
- **The fight's mark** beside the status: green while the fight runs, amber while the DPS clock is paused.
- **The ping**, the capture's round trip, with its average, lowest and highest in the tooltip.
- **The identity line** when something is in doubt: your identity not yet received, players the meter could not name, or two players with one name.
- **The live graph** (Settings → Overlay → Overlay layout, *Show a live DPS/HPS graph*): the party's DPS, HPS or damage taken over the fight, with the current value and the peak. With it on, the player panel also shows that player's DPS over the fight.
- **Live-ticking rates** between readings, as on the web overlay (on by default: Settings → Overlay → Overlay layout, *Live-ticking DPS numbers*, at the pace set there). Performance mode holds them still and has the overlay read the meter half as often.
- **Names and standings:** a name two players share carries each one's actor id, and with *Show your community rank for your last uploaded fight* on, the community standing of that fight shows beside your name and your party members'.
- **The target** counts the other enemies struck in the same instant (*Atiel +2*) and names them in its tooltip.

## The native overlay's toolbar and player panel (0.2.416)

**Native overlay, third part.** The native interface's overlay (Settings → Native interface, a preview) now has the web overlay's toolbar under the meter:
- **Lock** holds the overlay where it is, with the reading it shows, for a screenshot; the screenshot hotkey locks and unlocks it too.
- **New** starts a new fight, as Split now in the app: the meter shows empty until the next fight's first hit.
- **Copy** puts the leaderboard on the clipboard as text, to paste in chat or Discord.
- **Options** holds pet grouping, the boss-only and PvP-only damage filters, and the opacity, which the overlay remembers.
- **Start** or **Stop** runs the capture. Start captures Self + Party players, as the web overlay does when the Live Meter page has not saved a choice.
- **Hide** closes the overlay windows.

**The player panel.** A click on a player opens their panel under the rows: their totals, DPS, contribution, combat time, hits and special hits as tiles, their top skills, and the buffs on them with their uptime. It follows the fight, and it scrolls where the screen has no more room for it.

**Also in the native interface:**
- A fight that is over now gives way to "Ready — waiting for the next fight.", and an empty meter says why it is empty, as the web overlay does.
- The native Live Meter page's Start now captures Self + Party players, as the web page does. It used to start with the app's automatic choice.
- Numbers round as the web pages round them: a rate of 2.5/s reads 3/s, not 2/s.
- The overlay window takes its new height in the same moment its rows change. It used to take it a moment later, and a click in between could land on the wrong row.
- The overlay window takes the whole height it needs, up to the screen's. It used to stop at two thirds of the screen, so a tall overlay, with the player panel open, drew its parts over each other.
- With click-through on, the native overlay still takes no clicks at all, its buttons included. Hover to interact comes with a later part.

## The native overlay follows the overlay's settings (0.2.415)

**Native overlay, second part.** The native interface's overlay (Settings → Native interface, a preview) now follows the overlay's own settings, as the web overlay does:
- **Rows:** how names show (names, class and party number, or the party number), rank numbers, a class swatch and class-coloured names, your own row highlighted, compact rows, zebra stripes, gradient and rounded bars, the dead marked, combat power beside a name, and every player shown when auto-expand is on.
- **Target:** its HP, the time to kill with the boss's enrage timer, and the break gauge, each behind its setting.
- **More:** your contribution to the fight or the training-dummy parse, the strip of your skills on cooldown (above or below the meter), only-in-combat, and the three background modes.

## Settings in the native interface (0.2.414)

**Native Settings.** In the native interface (Settings → Native interface, a preview), the Settings page is now native too: every setting the web page sets with a checkbox, a list or a number, in its order and words, saved the moment you change it. A list at the top shows one group at a time: App, Log server, Overlay, Pet Tracker, Combat records and Backup. The rows it does not draw in full yet still open the web Settings page: the log server, profiles and backups, hotkeys, the overlay's colours and fonts, and its background image.

## A native interface, first preview (0.2.413)

**The app without a browser.** The app can now open its window and the meter's overlay drawn by Python itself (Qt) instead of a browser: turn on **Settings → Native interface (preview)**, and it takes effect the next time the app or the overlay opens. So far the Live Meter page and the meter overlay are native, and every other page opens in the web interface from the native window, as before; the rest will move over one at a time. The native overlay shows the fight's status, the target with its HP (and the time to kill when that is on), your Odyle Energy, Shugo Keys, Nightmare tickets and the dungeon's weekly runs, and a row per player with their DPS, HPS or damage taken (click the metric to switch). It follows the overlay's width, rows, row height, font size, click-through and remembered position from your settings. The Windows installer now carries Qt for it, so it is larger.

## Party captures keep strangers out of the open world again (0.2.412)

**Strangers in a Party capture.** With the overlay's players set to the party, the meter counted every player fighting near you in the open world as a member once you had been in a dungeon that session. Inside a dungeon every player present counts as the party, since only the party can be inside, and that held until the next zone load. Since the game's 18 November patch the meter could go from the dungeon to the open world without seeing a zone load, so the dungeon's rule stayed on: strangers' damage filled the open-world fights and their logs. 0.2.410's map loads end most of those cases. Now the rule applies only to what was recorded inside the dungeon itself, whether a zone load came between or not.

## The dungeon's weekly runs left on the overlay (0.2.411)

**Weekly runs left.** Inside a dungeon, the overlay and the Live Meter page now show how many runs you have left there this week, as the game counts them: *Vakron Sky Island · hard: 3 runs left this week*, beside your Odyle Energy, Shugo Keys and Nightmare tickets, and an icon with the count where the overlay is narrow. The game sends a count for each weekly dungeon entry with those counters, but not which dungeon each count is for. The meter learns that the first time one of them goes down while you are inside a dungeon, when a run's reward is claimed, and remembers it, so from your next run there on the line is shown from the moment you enter and follows the game's count. A dungeon whose rewards spend Odyle Energy instead moves no weekly count, so no line is shown there. **Settings → Overlay** turns it off.

## Dungeon runs see their entry again since the game's 18 November patch (0.2.410)

**What broke.** The game's 18 November patch changed how it tells the meter that you loaded into a new zone, and since then the meter never noticed you entering or leaving a dungeon. It could still see a run's entry when your party went in straight from the open world. Every run entered from anywhere else, every Vakron Sky Island run among them, was marked a partial capture and left unranked. Nothing cleared the previous zone's players either, so the overlay and the logs kept players who were not in your party.

**The fix.** Every zone load also sends a record naming the map you load into, and that record still comes. The meter now takes it for the zone load: a dungeon run has its entry again, and each load clears the previous zone's players. A game client that still sends the old record, one not yet patched, is read exactly as before. Records that only look like a map record (they name maps that do not exist) are never taken for a load, and inside an arena match a map record naming the match's own map does not end the match.

**Checked on the archived recordings.** Fourteen recordings of 10 to 31 October were replayed with the old record ignored, as the patched game sends them. The meter saw 70 zone loads against the 72 it saw before the patch, and the same 90 fights, the same 81 run entries and the same 5 partial captures, with 0.4 % fewer hits and damage. The difference comes from a few loads with damage landing right around them: the meter never resets within 1.5 seconds of damage, and the map record comes a few seconds before the old record, so the two can fall on different sides of that wait. Replayed as recorded, with the old record still there, every fight is identical to the previous version's.

## Filter a fight's events like a spreadsheet (0.2.409)

**Events filters.** A review's **Events** list holds every hit and heal of a fight, hundreds of them for a two-minute dummy parse, with no way to narrow them. Its columns now filter like a spreadsheet's: **Event**, **Caster / attacker**, **Recipient / target** and **Ability** each open a list of their values with how many rows each has, to tick the ones to keep, with a search box and *All*, *None* and *Only the found*. Each list counts what the other filters keep, so once one ability is picked the recipients show how often it landed on each. A **Time** and an **Amount** range narrow it further, and **Sort** puts the largest hits first. A line above the table counts the rows kept and gives their total, average, smallest and largest amounts and the time they span: pick one ability to see how hard it hits and how many times it went off. **Clear filters** shows everything again. The filters are kept per encounter while the review is open.

## Two hit flags are named for what they are (0.2.408)

**Regeneration and a full block.** The meter's decoder named two of a hit's flags Smite and Power Shard. The recordings show the first is the target's Regeneration, whose healing the hit's record carries, and the second a block that took the whole hit, which comes only with a parry or a shield block. Neither name reached the review or a saved log, so no number changes.

**Power Shard Damage Bonus.** The planner's Genus Insight advice said no recorded hit had used a Power Shard, reading the second flag as one. It now says no record the meter reads shows when a Power Shard was used. The line stays unscored.

## A Templar's and a Cleric's shield blocks, and everyone's Endurance, are counted (0.2.407)

**Shield blocks and Endurance.** A hit's record says when its target blocked it with their shield or their Endurance halved it, as it says when they parried it. The live meter read the parry alone, so a Templar's or a Cleric's shield blocks were missing from the hits they turned aside, and Endurance was not read at all. Both are now counted beside the parries: the overlay's player panel shows each player's **Shield blocks** and **Endurance** next to *Parried in*, and the live meter's Defense panel next to *Parried hits*. In a recording of six arena matches by a Templar, who took 1,368 hits, the meter counted the 40 they parried and now also the 45 they blocked with their shield and the 216 their Endurance halved. Such a hit is no longer offered among the candidate marks as an unexplained low hit. Damage is unchanged: each hit already counted what it dealt.

## Regeneration is healing, and the hit it answered counts whole (0.2.406)

**Regeneration.** When a player's Regeneration triggers on a hit, the game's record of the hit carries the HP it gave back: a fifth of what got past the player's shields. Since 0.2.402 the meter took that fifth off the hit, as damage the hit never dealt, and counted no healing for it. The hit deals its whole value and Regeneration then heals the fifth: the record keeps the hit whole, where a block or Endurance halves it, and the client's text says Regeneration "Recovers a portion of Damage as HP". Each such hit now counts whole for its attacker and its target, and the fifth is the target's own healing, named *Regeneration*, in the live meter, the overlay, the review and the saved log. The review's effective healing counts it in full, since it gives back part of what the same hit took. The HP the target lost is unchanged.

**What it changes.** Across fourteen archived recordings, 529 hits count 203,979 more damage, and their targets as much more healing: 57 hits and 7,592 HP in six arena matches by a Templar, 70 hits and 44,090 HP in a dungeon run of 20 October.

**Older logs.** A log holds each hit's total, so a log recorded before 0.2.406 keeps these hits as they were recorded, with no Regeneration healing.

## A critical hit of 25 or less counts its damage, not its attacker's power scalar (0.2.405)

**Small critical hits.** A hit's record carries its attacker's power scalar and then its damage. For a critical hit of 25 or less the meter took the power scalar for the damage, so a critical hit of 1 counted 10,000 to 17,250. In a recording of six arena matches by a Templar, 80 such hits added 1,011,256 of damage no hit dealt, and in an Abyss recording of 21 October 235 added 3,206,076. The Templar's damage taken in the review drops in four of the six matches, by up to 94 % (the first: 320,537 recorded, 18,939 taken), and now comes to about the HP the game shows them losing plus the healing they received. Their damage dealt in the first match drops by 43 %. Each critical hit now counts its damage, in the live meter, the review and the saved log.

**Older logs.** A log holds each hit's total, so a log recorded before 0.2.405 keeps these hits as they were recorded.

## Older logs' heals over time read what they healed (0.2.404)

**What a heal over time healed, in a log recorded before 0.2.399.** Such a log holds each heal over time as the whole heal when it was cast, then what was left of it at each tick, so a Light of Regeneration counted about ten times what it healed and a Life Potion about three times. When the app or a log server reading with 0.2.404 opens such a log, it now rebuilds those records into what each tick took, as the meter has recorded them since 0.2.399. This covers the review's healing tables, HPS and effective healing, its death recaps, and My Character's healing share. The stored log is not changed. The heals rebuilt are Light of Regeneration, Recuperation, Absolution's level-20 heal over time, Warding Strike's "Heal over Time during Warding", Enhance: Spirit's Benediction, the Life Potion and the Superior Life Potion. Instant heals, Benevolence's ticks and shields are read as before, and the review says how many records it rebuilt. On four archived captures the rebuilt figures match what 0.2.399 records of the same fights within 2 %.

**What it changes.** In the 86 older logs uploaded to the log server from 6 November to early 7 November, the players' healing reads 233 million instead of 624 million. Light of Regeneration keeps 11 % of what was recorded, Enhance: Spirit's Benediction 20 %, the Life Potion 31 %, Recuperation 61 %, Warding Strike 62 % and Absolution 87 %. A log recorded with 0.2.399 or later reads as before.

## A shield's hits keep their Multi-Hits, and the HP they drained counts (0.2.403)

**Multi-Hits on a hit a shield absorbed.** Since 0.2.400 the meter knows where a hit's record names the shields that absorbed it, but it read such a hit the long way round, which drops small Multi-Hits and, for some skills, all of them. A hit's Multi-Hits are now read whether or not a shield took it: in the six arena matches of a 31 October recording, 68 hits that shields absorbed show the Multi-Hits they landed, and 100 in an Abyss recording of 21 October. Each hit's total is as before; what changes is the Multi-Hit counts the live meter's skill stats and the overlay's player panel show.

**The HP a hit drained.** A skill that drains HP sends the amount at the end of the hit's record, after the shields when a shield took the hit, where the meter stopped reading. Those drains are now the attacker's healing, as on any other hit: 19 in the two recordings, five of 152 to 178 and fourteen of 1 HP, where a shield took the whole hit.

**Older logs.** A log recorded before 0.2.403 has none of these drains.

## A hit counts what it took off HP (0.2.402)

**Hits that lost part of their damage.** Some hits reach their target reduced: the game's record of the hit then carries how much it lost before it reached HP, a fifth of the hit in the recordings, and the target's HP drops by the rest. The meter counted the whole hit, and when the amount lost was 128 or more it misread the record. It took the attacker's power scalar for the hit's damage (10,000 for a monster, 9,000 to 17,060 for a player), so a hit of 1,480 counted 10,830, and it read the direction from the wrong byte. In a recording of six arena matches by a Templar, this put the Templar's damage up to 48 % too high in five of the matches (84,509 where the hits dealt 44,238 in the match against the Ranger), and their damage taken up to 15 %. In a dungeon run of 20 October the party's damage taken read 5 to 24 % high in nine of the boss fights. Each hit now counts what it took off HP, with its direction read where the record gives it, in the live meter, the review and the saved log.

**Older logs.** A log holds each hit's total, so a log recorded before 0.2.402 keeps these hits as they were recorded.

## A healer's modelled healing counts what its heals over time healed (0.2.401)

**Light of Regeneration and Recuperation.** The rates at which the model's Clerics and Chanters heal were measured in 0.2.386 from heal records on the log server, and those records overstated heals over time: a meter before 0.2.399 counted the whole heal when it was cast, then what was left of it at each tick. Re-measured from the same 20 logs of 6 November, each heal over time counted by what its ticks took, Light of Regeneration falls from 59.1 to 6.3 full heals a minute (the old figure was six times what its 30 s cooldown allows on a party of five), and Recuperation from 32.0 to 20.4 (its instant heal was always counted right). Radiant Benediction, Radiant Recovery, Healing Light, Benevolence and Absolution keep their rates: their records were read right. How often a heal lands on the caster is unchanged.

**What it changes.** The modelled healing of a typical Cleric on median gear falls from 6,681 to 1,917 HPS in a boss fight (−71 %), with Light of Regeneration 30 % of it instead of 80 %. A typical Chanter's falls from 766 to 488 HPS (−36 %). The report and My Character show the new figures. In World PvP a healer's own heals count for less: over the 3-minute fight a typical Cleric heals itself for 81,835 instead of 253,327 and a Chanter for 14,655 instead of 22,988, so a healer's defensive stats and skills weigh more against its heals. The typical builds still score 1 against themselves.

## A hit a shield absorbed is no extra hit (0.2.400)

**A hit a shield took counts what it dealt.** When a shield absorbs a hit, the game's record of the hit names the shield after the hit's damage. The meter read that name as one more hit of the attack, a Multi-Hit, whenever its bytes made a plausible hit: a Templar's Doom Shield as a hit of 12,039, so a hit Doom Shield absorbed counted 12,039 more than it dealt. In a recording of six arena matches by a Templar, 54 of the opponents' hits did, and five of the matches showed the Templar taking 14 to 35 % more damage than they took. In a dungeon run of 20 October the party's damage taken read up to 44 % high in nine of the boss fights. Other shields made smaller extra hits: the Sorcerer's Steel Barrier 11,123 to 12,587, the Templar's Grapple 7,829, the Chanter's Protection Circle and Impeding Authority 119 to 2,499, the Cleric's Yustiel's Power 115 and the Elementalist's Siphon 67. A hit larger than its extra hit had the right damage, with a Multi-Hit it never landed carved out of it. Each hit now counts what it dealt, with its own Multi-Hits only: the attacker's damage, and the damage its target took, in the live meter, the review and the saved log.

**Older logs.** A log holds each hit's total, not the shield it named, so a log recorded before 0.2.400 keeps these hits as they were recorded.

## Your shields are your healing, and a heal over time counts what it healed (0.2.399)

**A shield's absorbs are its caster's.** When a shield takes a hit, the game's record of it names the attacker; only the record of the shield being cast names who cast it. The meter took the attacker for the healer, so in PvP your own shields counted as your opponent's healing, and theirs as yours. A public log of nine PvP fights, eight of them in the Arena of Solitude, held 925 records of a Templar's Nezekan's Shield, Poach, Guarding Seal and Doom Shield naming the opponents as the healer, and 287 of the opponents' shields under the Templar's name. Each absorb is now credited to the shield's caster: your shields are your healing and HPS in the review's party view, the overlay's arena mode and the saved log, and an opponent's shields are theirs. An absorb whose shield was cast before the meter saw it names no healer and counts for no one.

**What a shield took and a heal over time healed.** Each of those records carried what was left of the shield, and the meter counted that as the heal: the 121 records of one of those matches added 810,328 to the Ranger's healing. Heals over time had the same fault. The meter counted the whole heal when it was cast, then what was left of it at each tick, so a Light of Regeneration counted about ten times what it healed. The meter now counts what each tick restored and what each hit lost to a shield, and nothing when a heal over time or a shield is cast; the HP the game reports after each tick bears this out. Replayed, a dungeon run of 20 October gives its Cleric 2.6 million healing where the meter recorded 9.2 million (Light of Regeneration 665,116, not 7.1 million). Heals the game sends whole, such as Healing Light and Radiant Recovery, are unchanged. A shield's absorbs are listed under *Shields* in the review's effective healing table, whatever the skill's description says.

**Older logs.** A log recorded before 0.2.399 cannot be credited this way: its absorbs never named the shield's caster. In a PvP fight, its heal records between the two sides now count for no one, in your party's view and in an opponent's, with a note giving how many there were and of which skills. The app and a log server reading with 0.2.399 drop them from the stored log and keep the count. Its heals over time still read high, and the effective healing note says so.

## An opponent's casts in a PvP fight's review (0.2.398)

**An opponent's casts.** The live meter now records your PvP opponents' skill casts beside your party's. In a PvP fight's review, choose an opponent under **Player**: their **Skills**, **Cast timeline** and **Rotation** show what they cast, with each skill's presses, the cooldown the game sent and cooldown usage, and every press across the fight with its target. Until now these read *not recorded*: the game sends the casts of the players you fight, and the meter kept them but left them out of the log. In the six arena matches of a 31 October recording that is 1,904 casts by the six opponents, 229 of them with a cooldown. The game sends how long a cast locks its caster for the recording player only, so an opponent's casts have no cast time, and their summons' casts are not recorded. Your party's own Rotation and cast timeline, and PvE logs, are as before. A log recorded with an earlier version holds no opponent's casts, so there these tabs still read *not recorded*.

## An opponent's side of a PvP fight, and the crowd control you took (0.2.397)

**An opponent's side of a PvP fight.** In a PvP fight's review, **Player** now lists your opponents under *Opponents*. Choose one to see the fight from their side, as you would a party member's: their damage done (DPS over their own active seconds), damage taken, healing and deaths, the graph with their HP, the timeline and events, and the skills they hit with. A card above names whom they struck and who struck them, and lists what the recording holds of them. **Buffs & debuffs** shows the effects on them and theirs on others. **Crowd control** shows what they landed on your party and what your party landed on them. **Death recaps** shows their deaths and the deaths of your party they struck in. Opponents are now drawn in their class's colour.

**What a recording does not hold of them reads *not recorded*.** The meter records the casts of your party and its summons only, so an opponent's Skills, Cast timeline and Rotation read *not recorded*, never zero, like anything else a log does not hold of them. Heal records on your party that name the opponent as their source are left out of the opponent's healing, with a note: in the recordings they carry your side's own skills, such as a Templar's Nezekan's Shield and Poach.

**The crowd control you took.** Your own **Crowd control** tab now also lists what opponents landed on you in PvP: by player and state, then each application with its source, skill and how long it held. A boss's crowd control is not listed, since an NPC's skills have no description to name the state. A shared log shows this once its log server runs this version's analyzer; until then the tab says the log's analysis is older.

## Whole arena matches are ranked, a long recording's parts review together, and arena mode in the see-through overlays (0.2.396)

**Arena matches get ranked.** Every PvP fight was unranked: the checks asked for a difficulty, which PvP does not have, and treated a PvP fight's start and end as unverified. An arena match now has both from the game's own records. It is ranked when it was recorded whole: the meter saw the arena entered, and the fight holds every round from the first, without a gap, and the match's result. A public log of 9 November held five such matches of the Arena of Solitude, each ranked now. An arena fight that began after the first round or ended before the result, and open-world PvP, stay unranked. A PvE fight still needs its difficulty. The log server ranks them once it reads logs with this analyzer.

**Reviewing a long recording's parts together.** *Review all 6 parts together* refused a long recording with "Combined health exceeds review limits". Together its parts held more health samples than one review keeps: 54,773 against 50,000, in a six-part recording of 9 November. Health, position and ping samples only draw the charts and the replay. So past that limit the combined review now keeps each series' first and last sample and every death (a sample at zero health), and thins the rest evenly: every second sample in that recording, which leaves 28,996. The review's manifest records the step (`thinned`). Hits and events, which every figure comes from, are never thinned and still refuse a range past their limit. On the website the log server builds this review with its analyzer, so it works there once the server reads with 0.2.396.

**Arena mode in the "top portion only" and "none" backgrounds.** In those modes the overlay window takes the shape of what the page draws. It was built from the meter's rows and notes alone, so arena mode's own pieces fell outside it. The player cards window of a 5v5 Arena of Cooperation showed its header and no cards, and the compact table lost its column heads and its "You" and "Party" labels. The window now includes them: the section labels and column heads, the versus bars, each player card, and each card of the grid. And with *All 3 for party*, the compact layout of a team match is one table, your row marked among the party's. Before, a "You" row above it repeated the same three numbers.

## Arena mode, the player cards window, Upper Reshanta, PvP in mixed fights and a fuller Live Meter (0.2.395)

**Arena mode.** In the Arena of Solitude, the Arena of Cooperation and a battlefield, the overlay now shows your DPS, damage taken and HPS at once, with a card on top: your opponent's one against one, your current target's in a team match. The card gives their name, server and faction, HP, class and level, their arena rating from the game's arena roster, and their combat power. The game sends combat power and gear score for your own party only, so an opponent's combat power is looked up once on the official character service by name and server, in the background; a name two characters share on a server gets none, and an opponent's gear score stays unknown. The opponent's HP and own heals are kept through an arena match whatever the capture scope. Pick the layout in the overlay's Options: **Compact**, one row per fighter with the three side by side (the default), **Stacked**, a section for each, or **Versus**, you against the opponent with each metric a tug-of-war bar. In a team match your three come first, then the party in the metric the overlay's chip picks; **All 3 for party** (off by default) gives every party member the three. The fight clock names the match and, one against one, the rounds won and lost. Arena mode is on by default and saved with your settings. No battlefield's map is known yet, so PvP on an instanced map that is neither an arena nor a dungeon counts as a battlefield.

**The player cards window.** **Player cards window** in the overlay's Options (off by default) opens a second overlay window with a card for every player of the match, allies then enemies: server, combat power, gear score, arena rating, HP and the damage they have dealt, dead players faded, as a **List** or a **Grid**. Its Hide closes that window alone, and it keeps its own place on screen.

**An arena match whose roster comes before its map.** In a log of 9 November, a match's roster came while the meter still held the town the player queued in, and its first round was fought before the arena's map was named. The meter took the arena's map for leaving the match: the rest of it lost the opponent's name and class, its rounds, kill credit and result, and its first round was saved as open-world PvP in the town. The match now moves to the arena's map, and every fight inside it is the match's, typed Arena.

**Upper Reshanta and the open world's mixed fights.** Map 23 is Upper Reshanta, the Abyss's upper layer, open world: its fights were *Other PvP* and *unverified PvE*, and are now open-world PvP or PvE named Upper Reshanta, older logs included as they are read. In the open world a fight with a player in it, struck by your side or striking it, is now PvP even with mobs about, unless it includes a field or world boss, whose fight stays PvE; a fight against mobs alone stays PvE. Until now the kind followed your own hits, so a fight where the other faction's players dealt nearly all the damage you took while you struck mobs and players in turn was saved as PvE and missing from the PvP logs. Only the players of such a fight are its opponents, never its mobs. With log server 0.2.174 the website's log lists leave out the Abyss's fights against mobs alone.

**The Live Meter's player breakdown fills the window.** A style meant for Combat Review's small rank badges also matched the Live Meter's breakdown card, which then shrank to its contents, lost its background and centred the skill names. The two no longer share a name. On a wide window the breakdown now shows damage by skill, DPS over the fight, accuracy and defense at once, with every skill underneath; a narrower one keeps the tabs. Accuracy's Hit chance tile, which always read *Unavailable*, is now the number of hits.

**The homepage** shows the overlay in a boss fight and in arena mode, and the Live Meter, as they look now. A card under the features adds **Fera, the Discord bot**, to a Discord server in one click and links to the bot's guide on GitHub. Fera brings daily and weekly checklists, event sign-ups, boss and event timers with DM reminders, DKP and the official news to a server, and a field boss kill in a combat log uploaded from the app starts that boss's respawn timer by itself.

## A boss's adds and clones are recorded (0.2.394)

**A boss's adds and clones are recorded.** The meter now keeps the casts and positions of a boss's adds and clones as it does the boss's: an NPC that spawns within 100 m of a boss being fought, or strikes the party or casts at it during the fight. The movement replay draws each where it was and lists its casts with the boss's, and the log server measures the areas of their skills from where they stood. Until now a log held the casts of catalog bosses only and the positions of bosses and the enemies the party hit, so Ferocious Horn Nuakum's leaping clone, which lives about a second and is seldom hit, had none: the game does send where it appears and where it casts, and the meter dropped both. A Nuakum fight of 20 October now holds 706 casts and 558 positions of its adds and clones. The review's **Boss casts** list counts the adds' skills after the boss's, one row per kind of add with how many cast it, and keeps its casts in order to the boss's. Fights without a boss are recorded as before.

## The movement replay in real seconds, deaths and revives, summons on their owner's side, boss clones, dashes and wedges (0.2.393)

**Movement replay.** Play now runs the fight in real seconds, with a **Speed** choice from 0.25× to 8× that is remembered. A token unseen for 20 seconds leaves the replay (a player or a boss after a minute), so an expired summon or a dead add no longer stays faded to the end. A player's death shows a ✕ where they fell and a greyed token until revived; both are listed beside the arena and ticked on the slider.

**Summons follow their owner.** A party Spiritmaster's spirits are pets in their owner's colour, never enemies that *appeared*, and their strikes the meter records on their own Spiritmaster are no longer damage taken. An enemy player's summons in PvP stay enemies, and a summon nothing places on either side belongs to neither.

**Boss adds and clones.** An enemy that is no one's summon and strikes the party during a boss fight is the boss's add or clone, drawn in the boss's red and named *Clone* when the game gives it no name. Where it struck a player, such as Ferocious Horn Nuakum's leaping clone, which sends no position, is ringed and listed.

**Dashes, trails and wedges.** With log server 0.2.172 the replay also draws the newly measured boss areas: a dash along the boss's path, a trail that lingers behind it, and wedges with the safe gaps between them left open. **Open in Raid Planner** takes them too, and older catalogs draw as before.

## Top parses gets its own tab, sorted, filtered and paged (0.2.392)

**Top parses gets its own tab, sorted, filtered and paged.** Your top parses moved out of My logs into a tab of their own, beside it on the account page and in the menu under your name, with a link of its own. Click a column's header to sort by it and again to reverse it. The Boss, Difficulty, Class and Character menus narrow the list, each showing how many parses a choice has, and Reset clears them. Previous and Next go through the pages, 25, 50 or 100 a page, a choice this browser remembers. Log server 0.2.171 does the sorting and filtering; against 0.2.170 the tab does it itself on the whole list.

## Your top parses on My logs (0.2.391)

**Your top parses on My logs.** Above the list of your uploads, My logs now shows your best run on each boss and difficulty for each of your characters: the boss, difficulty, character and server, class, DPS, its parse in the leaderboard's colours and the day it was uploaded, with a link that opens the log on that encounter. Your characters are the ones you have claimed and the recording player of each of your logs, and private logs count too, since only you see the table. Only ranking-eligible PvE fights count. The parse is the one the rankings give: your run against every ranked public run of the same boss, game version and difficulty by your class (gold for the bracket's best, provisional under five runs). It needs log server 0.2.170; an older server says it does not list top parses yet.

## The overlay after a final boss, boss-only and PvP-only damage, no more "can't reach this page", and the Brawler recognised (0.2.390)

**The overlay keeps a final boss's fight after the kill.** The live session holds only so much before its records roll over into a closed archive part. A rollover due in the middle of combat waits, and a final boss's death closes the run, so it fired at that very moment: the kill went into the closed part and the overlay, reading the fresh one, went blank as the boss died. Talisra of the Void showed it most, as long Transcendence sessions reach the limit within a few runs and their uploaded parts end exactly at her death. The overlay and the Live Meter page now keep showing that fight until the next run's first fight, or, after a rollover in the middle of a run, your party's next hit. A dead boss's damage over time or a hit on its corpse does not count, and New clears it as before.

**Boss damage only and Player (PvP) damage only.** Two boxes in the overlay's Options, beside Combine pets with owner (and in Settings → Overlay layout), filter the damage the overlay counts. Boss damage only counts the damage dealt to bosses: dungeon and final bosses, mini-bosses (a curated boss role, or any enemy with a break gauge, which trash does not carry), field and world bosses. It leaves out trash, a boss's adds and, in the Abyss, other players. Player (PvP) damage only counts the damage dealt to other players and their summons. With both on, bosses and players count and trash does not. The rows, totals, shares, DPS (its clock counts only the seconds with kept damage), the target card, a player's details, the copied text, the Party-DPS window and the in-game RTSS line follow them; HPS, damage taken, the Live Meter page, saved logs and uploads do not. The compact layout's fight clock names the filter (*Boss only*, *PvP only*, *Bosses + PvP*). Both are off by default and saved with your settings, the backup included.

**The overlay never shows the browser's "can't reach this page".** Opening the overlay could show Microsoft Edge's *127.0.0.1 refused to connect* in a large window with a title bar. When its own window failed (including while it closed as the app went away), the overlay opened its address in the default browser; its window also went to the app before the app answered, and its reloads did not check either. Each overlay window (meter, Party-DPS, radar, Pet Tracker) now opens on its own small card, at its own size and frameless, reading *Waiting for Aion 2 Calc…*, loads the overlay once the app answers, turns WebView2's own error page off, and puts the card back and waits again if a load fails anyway. It still closes within seconds once the app is gone. A window that cannot open at all (no WebView2) never opens a browser and is not restarted for ten minutes: Open overlay uses the Live Meter page's own small window meanwhile, and only when the app answered. `logs/overlay.log` records when and why an overlay waited.

**The Brawler is recognised, not yet modelled.** The ninth class, out in Korea and Taiwan and called the Fighter by the game, is in the global client without its skills' names or values, and no public Korean or Taiwanese source lists them, so the calculator cannot simulate it yet. The meter now names a Brawler's class from its skills and character ids, where its logs and uploads had no class. The overlay and every class palette have a Brawler colour, and importing a Brawler says the calculator does not model the class instead of failing. A Brawler's log is compared with the top ten Korean Brawler training-dummy minutes on A2DIL, now bundled. Once the class is out globally, `python -m aion2calc refresh --only brawler` reads its data; until then a refresh skips it.

## The Abyss PvP heat map, and what your arcana cards hold (0.2.389)

**Where players fight players in the Abyss, for each server matchup.** The Maps page, in the app and on the website, now draws a heat map of the PvP recorded in public Live Meter logs: each square coloured by the hits between players recorded in it, with a dot where a player was killed. Pick your server matchup: NC pairs a region's servers for the Abyss, and the list holds every pair of its *Server Matchmaking* notice of 28 October, by region, the same-faction pairs included (Israphel vs Zikel in NA East), with every server pooled as one more choice. A map covers the shortest of the last 30 minutes, 2 hours, 6 hours, 24 hours or 7 days that holds fights from at least three uploaders on that matchup, and leaves out a square only one uploader recorded, so the map never shows where one player was; a matchup with fewer uploaders says so. It refreshes itself every 15 minutes while the page is open. No licensed Abyss map lines up with the game's coordinates, so the ground is drawn from where recordings have been, with the bosses recorded there; hover a square for its hits, kills and coordinates, or open the table of the busiest squares. At today's uploads only the busiest matchups have a map, over the last day or week, and a window shortens as more players upload their Abyss fights. It needs log server 0.2.169, which indexes the PvP of every public log it holds by the recording player's server.

**Your arcana cards show what they hold.** Gear & Advice listed each arcana card you have under YOURS by its name, level and keep or replace. Each card now shows its deity stat at its value (*Time [Siel] +20*), any other stats it carries, its skill options at their levels with the skills' icons, laid out as the target options are, and its grade with how many of its option levels the options fill (*Unique · 7 of 7 option levels · equipped*). The copied text and the advice's markdown list them, and My Character's arcana cards show the deity stat. An equipped card's stat is read from the official page, where Destiny, Life and Space deity stats were not kept before; a card added from the catalog shows its variant's stat at its grade. An Epic card now holds three base options, as a Legend card does: it took a Unique card's four, which held it to a Unique card's average.

## Each macro key on one line (0.2.388)

**Every hotbar key is on the macro once.** You hold the macro key and the macro cycles through its lines, so a key comes round again every cycle; the planner no longer puts a key on several lines to try its skills more often. The macro you see, copy and enter is the one the simulation scores, and the bundled builds' macros are planned again this way. A macro saved by an earlier version shows each key once and asks you to optimize again for its estimate.

**A build's README keeps Block out of the rolls to chase.** Block counts in World PvP's survival, not in damage, and 0.2.387 had listed it among an item's random rolls at no damage.

## Illusive Clone every 60 seconds, Block, and every macro line's skills (0.2.387)

**The Assassin's Illusive Clone comes back every 60 seconds.** The global patch of 28 October cut its cooldown from 90 to 60 seconds, as the official patch notes say, and the calculator still had 90. The clone is now up half as often again: a typical Assassin's boss DPS rises 2 %, and the bundled Assassin build's 6 %. The same patch raised Heightened Sixth Sense's HP (1,000, 2,000 and 4,000 at levels 5, 10 and 20) and every class's base HP (at level 45, 6,202 for the Gladiator and the Templar, 5,702 for the others); the bundled class data has them too, read from the game client by metabot.gg. The bundled Assassin build was found with the 90-second clone, and its listed DPS is the old one until it is searched again.

**Block is modelled, and Accuracy counts as measured.** A hit from the front or the side is blocked, a parry for half its damage, with the chance the target's Block is above the attacker's Accuracy, 0.1 % a point and never more than half the hits; a hit from behind never is. Korean players measured it against a boss (600 hits a setting), and the same slope now sets how your Accuracy lowers a boss's parries, where 0.2.386 took 0.067 %: +40 Accuracy is worth 0.9 % to a typical Spiritmaster, and the typical builds' boss DPS does not move. In World PvP your Block (raised by Dexterity and Space, plus PvP Block) above the reference attacker's Accuracy and PvP Accuracy now raises your effective HP, with the class passives that add Block. The Ariel board's PvE Accuracy and the Azphel board's PvP Accuracy count now, and `python -m aion2calc simulate --target-block 1100` shows what a boss with that Block (Korea's Transcendence 10) costs a character short of it. A shield user's second block roll and how much a block removes by gear grade are not known yet.

**Every macro line shows its skills.** A hotbar key the macro presses on two lines showed *The same key as line 2, pressed again* and a note on the later line. Every line now shows the skills its key holds, in the app, in the copied text and in a build's README: being on two lines already says the key is pressed twice.

**Importing another character shows that character.** After an optimization, importing a different character showed the previous character's optimized build under the new character's name. An optimization's result now stays with the character it ran on, and a run still going shows on its own character's page.

## Healing, every class's defensives and boss parries (0.2.386)

**Healing amounts are simulated.** A Cleric's or a Chanter's heal restores its tooltip's value at the skill's level times 1 + Attack / 2,000: the recorded heals of 68 Clerics and 38 Chanters on the log server fit it (1,914 and 1,993 measured). How often each heal lands is the recorded healers' in boss fights. The report and My Character now show a healer's modelled healing (HPS in a boss fight, its top heals and the Attack multiplier) beside the recorded Healing share.

**World PvP counts every class's defensives.** Until now only the Templar's shields counted. Now every class's passives (Max HP, Defense, Critical Hit Resist, PvP Damage Tolerance), timed buffs (Second Skin, Arctic Armor, Warding, ...), shields (Steel Barrier, Impeding Authority, Siphon's, ...), heals (Blood Absorption, Sprint Mantra, the heals at 10 % HP, a healer's own heals) and immunity skills count, at their tooltip values for your levels. The lifesteal options ("Absorbs N, N% HP") restore N hundredths of a percent of your maximum HP a press: the recorded heals show 5.3 % for the 500s and 0.7 % for the 70s. The Templar's Doom Shield and Poach shields now reach World PvP; they never did, though its note said so. The crowd control your attackers land now costs you time. Each lands what a typical PvP rotation inflicts, less your Status Effect Resist and what Defiance and the immunity stigmas keep off. Evasion above the attacker's Accuracy evades 0.06 % of hits a point, up to 30 %. The score is your DPS times the share of the fight you survive times the share you are not controlled. The World PvP search now also tries the defensive stigmas. On a typical build, Steel Barrier is worth 21 % of a Sorcerer's score and Defiance at level 10 with its 20 % HP specialization 31 % of an Assassin's. Block stays out: no source says how much a block removes.

**The Assassin's Storm Slice and Flash Slice's second press.** Flash Slice's level-12 specialization gives two presses a cooldown, as the recorded Assassin who took it used it. Storm Slice, Defiance's level-8 chain, now counts in PvP and World PvP: 518 + 133 % of Attack at level 1 to up to 4 enemies with a 3 s Stun, on a cooldown twice Defiance's. A boss never gives Defiance an opening, so it is not in the boss rotation.

**Bosses parry, so Accuracy counts.** A boss parries your hits from the front and side, for half damage, at your class's rate measured in the October captures: 3.5 % for the Spiritmaster, about 1 % for the Assassin, Sorcerer and Ranger, almost never for the Chanter and Gladiator. Each point of Accuracy above the typical build's lowers the chance by 0.067 points. The typical builds' boss DPS drops 0–0.9 %. Accuracy Bonus, PvE Accuracy and the genus Accuracy lines are now scored in Genus Insight advice: +40 PvE Accuracy is worth 0.7 % to a Spiritmaster and nothing to a Chanter.

**Genus Insight checked against NC's own numbers.** The grade chances by level match NC's official Korean disclosure and a second global datamine at every level. The line pools match that datamine on 2,048 of 2,062 rows. The other 14, the Special genus's Rare percentage lines in slots 4 and 7, roll 0.25–0.75 % (they read 0.3–0.8 %). An analysis costs 4 Soul Crystals and 1,000 Kinah per rolled slot, plus a fee for locked slots, which fits every in-game total found. Max Attack is now scored as the top of your weapon's roll: half its value on an average hit, all of it on a Perfect one. Power Shard Damage Bonus stays unscored, since it adds only to Power Shard damage.

**Time to enrage on the overlay.** With the time-to-kill shown, a boss with a known enrage timer shows the time left before it enrages beside it, red when the kill would run past it. 71 bosses are known: dungeon final bosses enrage 5 minutes after the pull, Conquest Hard after 4, the raids after 8 to 10. No recorded kill in 4,040 boss attempts on the log server ran past its boss's timer.

## Your party named again after entering an instance (0.2.385)

**The meter follows the game to its next connection from the first packet.** Entering an instance moves the game to a new connection, usually on another server, and that connection opens with the zone load that names you and your party. The meter switched only once it saw the old connection close, or after five idle seconds, so the zone load could go by unseen: in Krao Cave runs uploaded on 4–6 November you showed as "Player #N" and the party's damage was missing from every boss fight until the first wipe. The capture now keeps the game's port on any server and takes the new connection's packets from its first one. Replaying the October recordings with the old connection's close unseen, the meter now reads every zone load. A log's capture details count how often the meter followed the game to a new connection (`flow_handovers`).

**Your name follows you if a zone load is missed anyway.** The game sends MP readings for you only, so when they move to a new character id inside a zone, the name and class the game gave your previous id go with them. You are one named player in the log, with your server, instead of an idle named player beside an unnamed one who did everything.

**Party members without a name keep their damage.** Only your party is inside a dungeon or a raid. A player striking with class skills that the meter has no name for now counts as a party member when the party list has a member of that class whom no named player accounts for: the log lists them as "Player #N" with their class instead of dropping their hits as out of scope. A member whose old id kept their name is not counted twice. A meter started inside an instance also shows the party's damage this way, once the party list has come, until the next zone load names everyone.

## The bundled presets, made with the most points players have (0.2.384)

**The presets the planner offers before you import a character use the most points players of the class have reported.** They were made with the launch's 203 skill, 30 stigma and 360 Daevanion points, while players have reported up to 300 stigma points, 438 Daevanion points and 90 bonus skill levels from gear rolls and arcana cards. Every class's PvE and PvP presets are searched again with the highest skill, stigma and Daevanion points and bonus levels the community server lists for the class, and each names the skills to put its bonus levels on. They are also what the optimizer finds after the latest model changes: every class's skill for a staggered boss, Multi-Hit as recorded and Illusive Clone's echo. With these points the PvE presets deal 54 to 128 % more boss damage than the same search with the launch's points; the Spiritmaster's gain is 2 %, since its two reports hold fewer Daevanion points than the launch's. Your imported character is still optimized with its own points. The class comparison lists each class's budgets; they differ with what has been reported, so it compares classes at different points. `optimize` and `compare` take the reported budgets with `--reported-budgets`.

**The typical build spends the same points.** A report compares its build with the typical top build at the same budgets, but that build kept the top players' average stigma levels, about 30 points, whatever the budget. It now spends the stigma points it is given, the most-levelled stigma first, so the gain over it no longer counts points it left unspent. At 30 stigma points nothing changes.

**The Templar's PvP preset passes validation again.** Reading a saved PvP priority added the PvE-only Punishing Strike to the Templar's, so the preset failed the community comparison's checks. A PvP priority now keeps to the PvP actions.

## Illusive Clone deals what its tooltip says (0.2.383)

**The Assassin's Illusive Clone counts in full.** Its tooltip says the clone deals 20 % of the damage dealt as extra damage while it lasts, and the recordings show exactly that: after every hit of the Assassin's skills, a hit of a fifth of it, recorded under the skill's own name. The simulation had only the clone's own hits, about 7 % of the damage while it lasts. It now adds a fifth of every skill's hit, the basic attacks' and Storm Rampage's included but not the passives' extra hits or poison, and counts it as the clone's. The clone is now about a fifth of the damage dealt while it lasts, as recorded (21 %), and a typical Assassin's boss DPS rises 4 % with Illusive Clone at level 9 and 6 to 8 % at level 20. The optimizer now values the clone at about twice what it did, and its last five levels at twice what the same points add elsewhere, so it keeps Illusive Clone at level 20. Part of Heart Gore's recorded share was these hits: the Assassin measured in 0.2.368 has Heart Gore at 24 % of the damage without them, where 29 % was read with them, and the simulation now gives it 25 %.

**Comparisons with recorded fights count them as the logs do.** The meter credits each of these hits to the skill it follows, so where the simulation is compared with recorded fights (the per-skill factors learned from your own fights, a fight against the optimal rotation, the fidelity to the Korean logs), they count with that skill. The bundled class builds are not regenerated: optimize again to see what the clone is worth for your Assassin.

## Multi-Hit as recorded, on every skill (0.2.382)

**A certain Multi-Hit is worth 20 % on every skill.** A Multi-Hit's extra hits arrive inside the hit itself, each worth about 5 % of it, and the "Multi-Hit on hit" and "lands as Multi-Hit" effects always land four. 0.2.380 gave the stagger skills' effect those 20 %; every other skill's, such as Heart Gore's, Blaze's, Hellfire's or Deadshot's, still counted 12.5 %. They all count 20 % now. The optimizer now takes Hellfire's "lands as Multi-Hit", and Heart Gore's and Blaze's Multi-Hit, which it already took, are worth more.

**Multi-Hit chance, measured.** A Multi-Hit from the Multi-Hit chance lands one to four extra hits, one in 42 % of them and four in 21 %, 2.14 on average, which makes it worth 11 %, not 12.5 %. The "+50 % Multi-Hit" effects of skills raise the chance by half and land the same counts.

**Multi-Hit effects the simulation missed.** The Ranger's Drill Dart counted its "Multi-Hit on hit" as +50 % Multi-Hit chance, and the Chanter's simulation left out Incandescent Blow's, Rushing Smash's and Heat Wave Blow's "lands as Multi-Hit", Wave Blow's "Multi-Hit on hit" and Tremor Crush's "+50 % Multi-Hit". The recorded hits with each of the first five land four extra hits every time. They all count now; at skill level 16, Incandescent Blow's effect adds about 11 % to a Chanter's boss DPS.

**Zikel's Blessing and Bow of Blessing make every Multi-Hit whole.** Their "+50 % Multi-Hit chance" (Zikel's Blessing from level 15, Bow of Blessing from level 5) does more than its text says: while the buff lasts, every Multi-Hit lands all four extra hits. The simulation left both effects out. They now count for the buff's duration, and are worth about 2.5 % of a Gladiator's boss DPS and 1.2 to 1.6 % of a Ranger's.

**The bundled class builds are not regenerated**: optimize again to see what this changes for your build. A new run would change the Sorcerer's Hellfire effects, raise the Gladiator's Zikel's Blessing and the Ranger's Bow of Blessing, and likely the Chanter's Incandescent Blow.

## The Ariel Daevanion board (0.2.381)

**A sixth board for every class.** The 4 November patch adds the Ariel board, the PvE counterpart of the Azphel board. It opens at level 45 and is paid with its own crystal, Daevanion Crystal: Ariel: 232 points for its 152 nodes. Filled, it gives PvE Damage Boost +6 %, Boss Damage Boost +4 %, PvE and Boss Attack +72 each and Critical Hit +40, besides defenses, damage tolerances, accuracy and evasion against monsters and bosses. The app now knows it everywhere: the Planner's and My Character's Daevanion windows have an Ariel tab, the build workspace (in the app and on the website) lets you plan it with its own budget, and an imported character's Ariel nodes count in its damage. The whole board raises a typical build's boss damage by over 5 %.

**The Ariel crystal is a budget of its own.** My Character has an **Ariel crystal total** next to the skill, stigma and Daevanion totals: it starts at what your profile shows spent, and the optimizer places that many points on the Ariel board alone. In the Planner the Ariel crystal field is optional: left empty, a class optimization uses the highest total other players reported for the class, or none. Your Ariel total is shared with the community totals the same way as the others (a log server from 0.2.166 keeps it), and the Combat Logs page's **Highest observed build points** (in the app and on the website) and the community panel's point totals show it in an Ariel column, with — for a class nobody has reported one for yet.

**Nodes the optimizer does not plan are kept.** The optimizer used to return only the four crystal boards' nodes, so an imported character's Azphel nodes vanished from its optimized build. They are now kept as they are. Community comparisons stay on the four crystal boards.

## Storm Rampage and Flame Scattershot as recorded, and Multi-Hit as measured (0.2.380)

**The Assassin's and the Sorcerer's stagger skills count what they deal.** 0.2.379 measured six classes' skills for a staggered boss from recorded fights; the Assassin's Storm Rampage and the Sorcerer's Flame Scattershot kept older models that overvalued them. The Sorcerer's simulation pressed Flame Scattershot through each stagger, 44 hits where recorded Sorcerers land 23, and the Assassin's counted each Storm Rampage hit at about a third of the tooltip and twice as many hits with Multi-Hit. Both now work as the other six: one train of presses a stagger at the recorded hits, 23 for Flame Scattershot and 19 for Storm Rampage, each a fifth or a sixth of the tooltip's value. Their level-16 effect now takes 23 and 19 seconds off every cooldown a stagger, not 44 and 27, and is worth about 6 % and 2.5 % of a typical build's boss DPS.

**The small extra hits are the Illusive Clone's.** The recordings show a hit of a fifth after each Storm Rampage hit in some staggers, which the Assassin model counted as Storm Rampage's Multi-Hit. They come after every hit of the Assassin's skills while the Illusive Clone is out, and never without it: the clone repeats each hit at a fifth, as its tooltip says. The simulation leaves them out of Storm Rampage; it does not yet count them for the clone.

**Multi-Hit, measured.** A Multi-Hit's extra hits arrive inside the hit itself, and each adds about 5 % to it. The "Multi-Hit on hit" effect always lands four, so on every class's stagger skill it now adds 20 % to each hit, where the model gave it 12.5 %. The bundled class builds are not regenerated: optimize again to see what this changes for your build.

## Every class's stagger skill is simulated, and its cooldown effect counts (0.2.379)

**The skills for a staggered boss count.** Every class has a skill it can use only while a boss is staggered: the Gladiator's Sword Aura Rampage, the Templar's Flash Rampage, the Ranger's Arrow Scattershot, the Spiritmaster's Rapid Scattershot, the Cleric's Lightning Strike Scattershot and the Chanter's Gust Rampage. They have no cooldown, so the model read them as filler skills and left them out of these six classes' simulations: they dealt no damage there, and their level-16 effect, a second off every skill's cooldown at each hit, was worth nothing to the optimizer. They are now measured from recorded fights. A press lands four hits, and players press the skill back to back for the rest of a stagger once their opening skills are out: 14 to 23 hits a stagger by class, each about a fifth to a quarter of the tooltip's value. In a boss fight each class's simulation now does the same once in every stagger, and the skill's effects do what they say: Multi-Hit, the second off every cooldown at each hit, and the MP. With the skill at level 16, the cooldown effect is worth 2 to 6 % of a typical build's boss DPS, and the optimizer now chooses it. Where a class runs short of MP, the MP effect can be worth more than Multi-Hit. The bundled class builds are not regenerated: optimize again to see what the skill changes for your build.

## No hotbar key twice in a row in the suggested macro (0.2.378)

**No key on the line straight after its own.** 0.2.377 still let the suggested macro put a key on the line straight after its own when the key held a skill with no cooldown, such as the Chanter's Incandescent Blow, so that the second line cast that skill again. Held, the macro runs such a skill again anyway each time it comes back to the key, so the second line only repeated the first. The suggested macro now never puts a key on two lines in a row, the last and the first line included, and the bundled builds' macros are planned again.

## The suggested macro casts each key's skills in order, as the game's macro does (0.2.377)

**A key's skills are cast in order.** Held, the game's Skill Macro casts a hotbar key's skills from first to last, skipping any that cannot be cast, then moves to the next line. The optimizer planned macros as if a key cast only the first of its skills that was ready before the macro moved on. A key on two lines in a row then looked as if it cast more of its skills: one Sorcerer's macro put Cold Storm, Firestorm and Frost on one key on lines 2 and 3, and 0.2.376 labelled that as intended. The second line only finds those skills cooling down. The macro is now planned the way the game plays it, and the bundled builds' macros are planned again. A macro saved by an earlier version keeps its lines and asks you to optimize again for a new one and its estimate.

## The optimizer keeps cooldown effects that work together, and a repeated macro key says so (0.2.376)

**Cooldown effects that work together.** Several supporting effects shorten or reset another skill's cooldown: a Sorcerer's Flame Arrow resets Blaze, Blaze takes 3 s off Wish of Concentration, Wish takes 10 s off every cooldown, Firestorm takes 2 s off Hellfire per fireball and Bittercold Wind 1 s off Frost per hit, and every class has some. The optimizer chose a skill's effects one skill at a time, under the rotation it had found for the effects it already had. Effects like these pay off together and with a rotation that uses them, and judged that way neither ever did: on one Sorcerer's own skill levels, Wish's and Blaze's cooldown effects together scored 15 % above the effects the optimizer kept, while each alone scored below them. The optimizer now tries the effects that act on each other's cooldowns together, searches the rotation again for the best of them, and keeps them when they play better. It does so for your current build too. When a skill's level keeps such an effect closed, the skill points and Daevanion nodes are weighed for raising every skill it needs to the level that opens it, since the effects pay only together. Wish of Concentration's -10 s opens at skill level 16, out of reach of the bundled Sorcerer builds: 10 trained levels and 4 Daevanion nodes make 14, and the geared build's gear adds one. Optimizing your own character, whose gear and arcana can raise Wish, can reach it.

**Optimizing your character starts from your build.** **Optimize** on My Character started from a typical top player's build and could end below your own: for that Sorcerer it lowered Wish of Concentration below the level that opens its cooldown effect. It now starts from your current build and rotation, and the suggested build is never below your current one.

**A key on two macro lines says so.** The suggested macro may put a hotbar key on two lines, so that its skills come up more often; the second line drew the key's skills again and looked like a mistake. It now reads *The same key as line 2, pressed again*, in the app and in the build's README.

## A final boss killed after a wipe counts, servers picked by name, and a full-width leaderboard (0.2.375)

**A final boss killed after a wipe is killed in its log.** After a wipe and a revive in place, the meter could read a short name for the final boss and record the boss as a player by that name. Its fight then had no boss and no kill, it was named after one of the boss's adds, and the run's last attempt at the boss was the wipe before it: the log said the boss was never defeated, though the app had finished the run on that boss's death. The game's own record of what an entity is now outranks a name read for it. Logs already uploaded are put right when the log server reads them (log server 0.2.165): the run's own record names its final boss and the moment it died, and the one unnamed entity the party struck that died then is that boss again. A run whose party changed partway, such as a player who left and was replaced, shows its kill and counts in Boss progression; Completed-run speed still times only runs one party played from entry to the final kill.

**Pick a character's server by name.** In a log, a character's build looks up their current official profile with **Fetch current official profile**; it asked for the character's server as a number. It now offers the region's servers by name, Elyos then Asmodian, the recorded one already chosen, and the Leaderboard's **Personal records** search picks the server the same way. Seven European servers carry the names the official site gives them now: Tahavatha, Kasaka, Gauss, Lamuatan, Agnita, Atiel and Tassin.

**The lookup at upload finds more characters.** When a log is uploaded, the log server looks each character up on the official site and keeps the profile with the log. A character the recording kept no server for was searched by name in the region, and a name that several characters share across servers left the lookup unresolved (*Official search did not identify exactly one matching character*). The lookup now tells them apart by the character's own id in the game when the recording has it, else by class (log server 0.2.165). Characters of one name and class on different servers still need their server picked by hand, and the log says so.

**The leaderboard uses the whole window.** The Leaderboard page took the narrow middle of the screen and wrapped its encounter and rank columns into tall cells; it now spans the window.

## Overlay windows move over a game run as administrator (0.2.374)

**The overlay windows move again.** Since 0.2.371 a press on an overlay hands the move to the app, which followed the pointer while it read the mouse button as held. Windows can refuse that read to the overlay while the game is the window in front, and it does whenever the game runs as administrator; the read then says *up*. The overlay windows never take the foreground (so the game keeps your keyboard), which leaves the game in front: every move ended as it began, and no overlay window, the meter, the party window, the radar or the Pet Tracker window, would move. The overlay now says when your press is over, and the window follows the pointer until you let go whatever is in front. A click no longer nudges the window, and a new press ends any move before it.

## The overlay moves again with a player's panel open, the panel fits, and buffs have names (0.2.373)

**The overlay moves with a player's panel open.** A click on a player's row opens their panel under the rows, which makes the overlay taller. The overlay is kept on the game window, and one taller than the room it had was held at the game's top edge; that hold also pulled the window back four times a second while you moved it, so once a panel was open the overlay would not move, in every background mode. Now a move goes where the pointer takes it, and an overlay larger than the game window keeps its header on the game rather than being held in place.

**The player's panel is no longer cut off.** The overlay's window stops at 800 pixels, and a panel with a full list of skills and buffs ran past it, its last rows cut off with the fight clock and the toolbar under them. The panel now takes the room the rest of the card leaves and scrolls within it, its name and close button staying on top.

**Buffs are named.** The panel's buff list showed some buffs as *Skill 18190041*: the game sends a buff with the skill's rank digits or with its own effect number, and the panel looked that number up as it came. It now finds the skill each one stands for, so a Chanter sees Undefeated Mantra, Spinning Strike, Protection Circle, Wave Blow and Marchutan's Wrath. A buff the game data has no name for says *Unknown effect* with its number.

**No empty square after the plan view.** Back from the overlay's raid plan view (the map icon), the meter could leave the plan's empty square where its rows belong over a fight that no longer changed, such as a paused one, with only the boss above it. The rows now come back, and they come back the same way when **Show meter only in combat** had folded them between fights.

**The screenshot lock says so.** While the lock (the camera icon) is on, the overlay neither moves nor updates; its tooltip now says so and that the camera button unlocks it.

## The replay's boss casts in a list beside it, filters on every log page, mini-bosses told apart, and one Odyle card (0.2.372)

**The replay's boss casts are a list beside the map.** The **Recorded movement replay** listed each boss cast and each enemy that appeared under its slider as they happened, so the strip grew with every cast and pushed the replay down the page while it played. They are now a **Boss casts** list of a fixed size beside the map, below it on a phone, starting from the top of the fight with each one's time. As the replay plays the list marks what has happened, highlights the latest and scrolls to keep it in view; a click on a row moves the replay to that moment.

**Opening a replay in the Raid Planner on the website opens the replay.** On the website, **Open in Raid Planner** landed on *My first plan*. It now opens the replay as a new plan, as the app does, and asks first about a plan you have worked on: keep it, discard it, or cancel.

**The planner brings the boss's areas, and tokens leave when they faded.** A replay opened in the Raid Planner now brings each boss cast whose area is measured as an AoE token of that shape and size, where and while the replay showed it. A token is on the map only while it was recorded: one that faded on the replay, such as a Divine Aura or a player who left, leaves the map 8 seconds after its last position instead of standing there for the rest of the plan.

**The planner's keyframe list stays in place.** A token's keyframes, hundreds of them for an imported replay, sit in a list of a fixed size that highlights the current one and scrolls with the playback. A click on empty ground deselects the token.

**Filters on Completed-run speed, Boss progression, My uploads and Saved logs.** Completed-run speed and Boss progression take the community logs' filters: boss (mini-bosses hidden unless shown), difficulty, encounter, region, product and party size. Saved logs filters by boss, type, role, difficulty and the day it was saved; My uploads by title or upload ID, original server and visibility.

**Mini-bosses are no longer listed as bosses.** The final-boss table took the first boss of Deus Research Base for its last: Gelcos ended a run, and Gelcos and Nazmun were listed as bosses. Its last boss is Atiel, and Vakron Sky Island's is Vakron, not Thamon (the order the public uploads fight them in). A run that ends at a boss that is not the dungeon's final boss is no longer timed as complete. With log server 0.2.164 a boss is also a mini-boss wherever the catalog links its code to a dungeon, and takes its role from its own codes, so Necromancer Duanka, Neglected Gadioton and Watchdog Kwapo leave the boss lists too.

**Fewer "Percentile unavailable" ranks.** A matched cohort rank needs the fight's whole party, which the meter reads from the party's roster record. After a reload inside a dungeon the game rebuilds the party from status records, a member at a time, and the meter took the first ones it saw for the whole party, so the fight's party read incomplete and had no matched cohort. The meter now keeps the party it knew through the reload until the roster record names it again. The leaderboard explains each unavailable rank: an incomplete party, or fewer than 10 recordings and 5 players in the cohort. Fights already uploaded keep the party they recorded.

**Arcana card options no longer overlap.** In Gear & Advice, an arcana card's skill-bonus options each take their own line, the name wrapping inside the card.

**Gathering: one card per material and kind of place.** Dungeon Odyle is one card, *Odyle — dungeon node*, whichever dungeon it grew in, and the Odyle gathered from what the meter did not see spawn as a node (such as in the Fire Temple, where Kromede's Desire's clones appear) goes on it too instead of a card of its own. The open world's Odyle is one card for both factions' nodes, and so for every material.

**Dungeon materials: one card per dungeon and difficulty.** A dungeon is named with its in-game difficulty, and Shattered Arkanis's and Deus Research Base's four Transcendence stages read *Transcendence 1* to *Transcendence 4* (by their boss levels, 56 to 68), where the same dungeon was listed several times, some marked *(Transcendence)* and some not. A dungeon whose cubes held no crafting material is left out until **Show every drop** is ticked. The community rates group the same way once the log server runs 0.2.164.

**HP samples name where a boss was fought.** On the log server's dashboard, a boss whose recorded code has no catalog category, such as Atiel's 2920445 in Deus Research Base, read *Field or world boss*. It now names the dungeons it was fought in, and only a boss fought in the open world reads as a field or world boss.

## Macros built from hotbar keys, the overlay on a dark desktop, and Gear & Advice's titles and goals (0.2.371)

**Top portion only and None show the game between their pieces on a dark desktop.** When Windows runs apps in dark mode, the window library under the overlay asked Windows for a Mica backdrop, and Windows painted that backdrop across the overlay's whole rectangle. The see-through modes showed a dark box behind their pieces, while clicks between them already reached the game. The overlay now turns the backdrop off when it opens and again after Windows' settings change, so the game shows between the target card, the rows and the readouts, and around the whole card's rounded corners. A new CI check runs the real app and overlay on a Windows desktop over a stand-in game window, in the light and the dark theme.

**Dragging the overlay follows the pointer until you let go.** A press anywhere on the card outside its buttons moves the window with the pointer, past the window's edge and onto another display. Before, the window could go on following the pointer after you let go, and it jumped on a display with different scaling. The card no longer shows a *Drag the card to move the overlay* tooltip over everything, and a drag that ends over a player's name no longer opens their panel.

**The overlay's plan view shows your saved raid plans.** The Raid Planner keeps its plans in your browser, which the overlay's own window cannot read, so the plan view always said *No saved plan yet.* Every save in the Raid Planner now also hands your saved plans to the app, and the plan view reads them from there. Open the Raid Planner once after updating to hand over the plans you saved before.

**No target mark over enemy portraits.** The mark that stands in for an unknown portrait showed through the clear corners of every real portrait. It now shows only where no portrait loads, in grey.

**Rest the pointer on a click-through overlay to click it.** A new setting under **Settings → Overlay → Click through the overlay**, off by default: with click-through on, the pointer resting on the meter for 5 seconds makes all of it take clicks, until the pointer leaves. A ring fills in on the card while it counts and stays while the meter takes clicks. In Top portion only and None, the pointer over the game between the pieces does not count.

**The suggested macro is built from hotbar keys, as the game's macro is.** A hotbar key holds up to four skills and fires the lowest one that is ready, and the in-game macro presses keys, not skills. The optimizer gave every macro line one skill, so it could never say "Judgment whenever it is up": a Templar's macro put Judgment, ready for only 2–3 s after Shield Smite, Warding Strike, Shield Rush or Doom Shield opens it, eighth of thirteen lines, behind Taunt. The macro is now built from such keys and searched by simulation: for the bundled Templar build, Judgment sits lowest on a key the macro presses twice, and the keys play 101.5 % of the ideal priority list where the old macro played 95.9 %. Every class gains (the Cleric's macro from 75.9 % to 97.5 %, the Ranger's from 80.6 % to 98.4 %). The Skills hotbar and Macro & rotation windows show each key with its skills in order. The basic attack stays on the left mouse button, held beside the macro key, and gets a macro line of its own where pressing it more often plays better, as for a geared Sorcerer short of MP. The old layout of one skill per line is the alternative. Optimize again to get the new macro.

**Gear & Advice never suggests going down in item level.** A goal item counts good rolls at +15, so against the rolls of what you wear an item of a far lower item level could gain too: a Templar wearing item level 86 Pauldrons was told to aim for item level 43 ones, whose pool rolls the same stats lower. The next goal is now at or above the item level of what you wear and beats it enchanted and rerolled; otherwise the card says to enchant and reroll yours, and the upgrade path does. The Wearing card shows its item level.

**The Defense title slot recommends titles.** Every Defense title gives only defensive bonuses, so the slot only said *No title for this slot adds damage*. It now ranks them by the damage their Damage Tolerance takes off a boss's hits (PvP: another player's), with the best one you own, and Top changes names it when it beats yours.

**Gear & Advice's titles show their real bonuses and use the titles you own.** Each title plate showed *equipped: Offensive* (or Defensive, Utility) over the equip bonus labelled as owned, *Best in slot* found no title in any slot, *Best you own* stayed empty whatever titles you had listed, and *Worth collecting* ranked titles by their equip bonus. The title list the app keeps up to date from metabot.gg had read one column off since the site added a Role column to its titles table. The list is now read by its new columns and put back at launch, with each title's owned bonus from the copy the app ships. Advice kept from the misread list is calculated again when you open Gear & Advice.

**The game database updates again.** metabot.gg was rebuilt in late October, and from then on the app read every page of it as nothing. Each item the update fetched was stored without its stats, and new titles, items and class changes stopped arriving. The update reads the new pages again, stores no page that reads as nothing, and at its first run puts back what it stored empty: each such item from the copy the app ships, or fetched again.

**My Character optimizes with your own points.** For a level-45 character, the skill, stigma and Daevanion fields were raised to the highest totals any player had reported for the class, and every Optimize saved them. The optimizer then spent points the character did not have: four stigmas at level 20 for a character with 168 stigma points. The fields now start at the points your profile shows spent. Type your in-game totals if you have points left unspent: a typed total above the spent points is kept for that character. The highest reported totals show in a note under the fields. Totals saved by earlier versions are not read.

**No failed run for the README's checksums.** The automatic pull request that writes each release's SHA-256 values into the README started a CI run that failed at once with nothing to run. That pull request now skips CI.

The overlay's log (`logs/overlay.log`, which the capture diagnostics carry) now notes the window's setup, the outline it was given, the region Windows holds and the backdrop, so a window that does not show the game can be told apart from one that was never cut.

## The overlay looks like NotMeter's, in every background mode (0.2.370)

**One compact layout, after NotMeter's meter.** A target card sits on top: your Odyle Energy, Shugo Keys and Nightmare Tickets across it (the regular count, then the bonus in brackets), the target's portrait, name, HP left and HP share, and its HP, time-to-kill and break bars inside the card. The player rows are pills of their own, each with the class emblem, the name, the combat power where it is known, the rate in full digits and the share of the total to a tenth; a green dot marks your own row. Under them come the fight clock with the party's total, the ping, and a toolbar of icons: the metric (a click moves to the next one), the raid plan, the screenshot lock, a new fight, copy, Options (the opacity slider and pet grouping), start or stop, and hide. **Whole card** draws its dark card behind all of it, with the same fonts, colours and sizes as the other two modes; **Top portion only** draws it behind the target card alone; **None** leaves every piece floating. Every control and readout is still there: each button's old words are in its tooltip, and the total a player dealt is in their row's tooltip and their panel. The party window keeps its own look.

**A narrow overlay with large text keeps the names.** Where the card is too narrow for every number at the chosen text size, the rows' combat power and then their share give way, and so do the target's HP numbers, so the names keep room beside the rate. The toolbar and the fight clock wrap onto a second line inside the card rather than running past its edge, so Start/Stop and Hide stay in reach.

**The native window takes the outline of what it draws.** On Windows the overlay window is cut to the whole card's rounded corners, or in the see-through modes to the rounded outline of each piece, so the game shows between the target card, the rows and the readouts under them. The outline follows the card at once when it changes size, as when you drag its edge. The window cannot leave text floating with nothing behind it, so in None each readout sits on a small dark chip.

## The see-through overlay modes take effect, and the counters fit the space (0.2.369)

**Top portion only and None now show the game.** On the native Windows overlay both modes looked like the whole card whatever the setting read. 0.2.368 added the fix, the window clipped to the parts the page draws, but the page measured that shape before pywebview's bridge was up, remembered it as sent and never sent it again, so the host never clipped. The shape is now measured and sent once the bridge is up (and never remembered as sent while it is down), so the header panel, each row and the pieces under the rows stand on the game with nothing between them.

**The counters fit the space.** In the two see-through modes the Odyle Energy, Shugo Keys and Nightmare Tickets lines share one row: their full text where the card is wide enough for all three, and an icon with the count each where it is not (the full words stay in each line's tooltip). The card mode keeps them as separate lines at the bottom.

## Your logs narrow by day, a Healing share, and the Assassin measured from the log server (0.2.368)

**Your logs and a legion's logs narrow by day.** My logs on the account page (the website's and the app's) and a legion's logs take a **From** and **To** day beside the boss filter, with pages, and the log server narrows the list itself (log server 0.2.160; an older server lists every day until it is updated). A day is your own: the filter sends the day's start and end in your time zone.

**A Healing share on My Character.** The Overview's Damage share has a **Healing share** beside it: the character's healing per second and each healing skill's share, pooled from the fights this computer recorded with the live meter (MP and Stamina restores left out, as the log review leaves them out), with how many fights, minutes and recordings it rests on. The model simulates no healing amounts, so a character with no recorded healing says so.

**Title bonuses the right way round.** Gear & Advice showed a title's equipped bonus as its owned bonus. Each title plate now names both, *equipped* and *owned*, and the equipped title's plate shows its owned bonus under it.

**Which supporting effects the model can tell apart.** A specialization pick the model cannot score, because the build simulates the same damage without it, is marked *either* instead of recommended, in the summary, the list and the details, so a recommendation means the model measured a difference.

**The Assassin, measured from a recorded Assassin.** One global Assassin's 51 boss fights on the log server (79 minutes) were measured against the kit, which had the class far off. Now in the kit: Heart Gore's cooldown reset on a crit (Lv 16) and its +20 % Critical Hit on one target (Lv 8); Illusive Clone (no Heart Gore cooldown while it lasts, 7 % of the damage echoed as the recordings show, its Lv 10, 15 and 20 effects); Storm Rampage on a staggered boss with its Lv 12 Multi-Hit and its Lv 16 *−1 s all skill cooldowns on hit*, 27 hits a cast, which is why that Assassin's Illusive Clone came back every 46 s against its 80 s cooldown; Triniel's Dagger Lv 10 (−10 % all cooldowns on hit); Swift Contract Lv 10 and 15 (Rear Smite and Assault Stance ×1.5 for its duration); Savage Roar's chain (Savage Back Kick, then Savage Smash); Exploit Weakness's clones; and Determination. **A staggered boss takes critical hits**, for every class: 89–98 % of the recorded hits inside a stagger crit against 50 % outside, whatever the skill, so the simulator lands every hit in a stagger window as a crit. The optimizer's stigma search now reaches level 20: it stopped at 15 and, for a character with more than 75 stigma points, found no pattern that spent them and left the seed in place, which showed as 30 of 268 points spent with the least-picked stigmas. Gear & Advice for an Assassin now recommends Heart Gore's Lv 8, 12 and 16 options and Storm Rampage's Lv 12 and 16 options on its own, and ranks Illusive Clone, Triniel's Dagger and Swift Contract's levels as the recorded player does ([methodology](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/methodology.md#the-assassin-from-the-log-servers-uploads-02368)).

**Overlay fixes.** The row effects no longer restart on every live update: the rows are rebuilt only when the players or their order change, and the numbers ease in place. A click anywhere on a row opens that player's panel, in every background mode. In the **Top portion only** and **None** modes the overlay window itself is clipped to what the page draws, so the game shows through between the parts; before, the window kept its dark card whatever the setting.

**A command-line crash.** `python -m aion2calc character --optimize` crashed at its report line; fixed.

## The fight you opened stays in view, and the whole recording is one click away (0.2.367)

**The fight you opened stays in view.** Opening one part of a recording that spans several parts (a storage rollover, or several captures of one session) used to replace the page on its own a few seconds later with the complete stitched recording, starting from the first encounter of part 1: the fight the link named gave way to another fight, often on another character, the movement replay drew that other fight's few positions bunched in one spot, the tables showed its one player, and the page lost its rankings, profile lookups and the other recordings' movement (0.2.263 to 0.2.366). The page now keeps the fight it opened and says **This is part N of a recording in M parts**, with **Review all M parts together** one click away above *Other parts of this recording*; the stitched recording then opens on the same fight, with **Back to source part** as before. The log pages on the website and in the app share this review.

**The log server's measurement pass no longer dies on a backwards split.** The nightly pass over the log server's 701 public recordings (log server 0.2.157) reduced every recording and then stopped before writing its catalog: a candidate boundary that keeps every unhit sample inside and every hit sample outside scores a balanced accuracy of exactly 0.0, which tied with the search's empty start and went on to compare a number with None. The fit takes the first candidate outright, and the server's own catalog follows at its next pass (the start that the pin to this release brings, then nightly at 04:00 UTC).

**The log server's shape catalog reaches the website.** The website asks the configured log server for the nightly boss skill shapes first (0.2.366), which the server refused to the website's origin; the server of 0.2.158 allows it, and until it is updated the website keeps drawing the shapes shipped with the release, as it did.

## The log server measures the boss skill areas nightly, and the diagnostics offer candidate moments (0.2.366)

**Shapes that keep learning.** The log server now re-measures the boss skill areas from its whole public corpus every night (log server 0.2.157) and serves the result where the replay reads it, so a skill moves from *insufficient* to *tentative* to *measured* on its own as recordings accumulate. The app fetches that catalog from your configured log server once a day and the replay draws the newer of the server's copy and the one shipped with the app; the website asks the log server first too. Nothing changes when the server cannot be reached: the shipped catalog stays.

**Candidate moments, offered while you record.** While a capture runs with **Record TCP payloads** on, the app watches for moments that look like the items still gated on evidence and lists them under the marking controls: a hit on a player with a shield up whose HP did not move, a boss cast cut short right after a party member's effect on the caster, a boss skill that hit before and hit nobody this time, a hit far below the skill's usual on that player, a heal over time ticking in a steady rhythm, and a boss skill that hit three or more party members at once. Each says why it was offered; **Confirm** (as the suggested label or another) makes it an ordinary mark and **Dismiss** keeps it as dismissed, since a pattern that was not the thing is worth knowing too. They are suggestions, never evidence, and nothing runs without the raw payloads a mark points at.

**Marking only with diagnostic recording.** The **Mark this moment** controls show only while **Record TCP payloads** is ticked, the Mark button refuses a mark without it, and the **Mark moment** hotkey does nothing when it is off: a mark without the payloads it points at is of no use.

## The replay draws the measured area of a boss's skills, and the diagnostics take labelled moments (0.2.365)

**The shape of a boss's skills, measured.** No source publishes the shape or reach of a boss's skills (metabot.gg's monster pages give their names, cast times, effects and telegraph times, and the game sends only where a cast was aimed and which way the caster faced), so the app measures them from the public recordings: who stood where when each cast's hits landed, over many casts, and which simple shape best tells the hit from the unhit — a circle around the aim or around the caster, a cone or a line along the caster's facing, or a ring. The **Recorded movement replay** draws a skill's measured area where the cast happened, shaded red and fading with the cast; hover it for the shape, its size in metres, how many casts it was measured from and how well the shape fits, and the *Now:* strip names the shape beside the cast. The key's **Measured area of a boss skill** entry hides them. The shapes ship with the app as a catalog ([what was measured](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/generated/aoe-shapes.md)); `python -m aion2calc aoe-shapes` measures them again from the public logs or from your own recordings, and `--write` refreshes the catalog.

**Labelled moments for the diagnostics.** The items that waited on evidence — shield absorption, interrupts, misses and evasion, mitigation, heals over time, PvP teams and rounds, boss mechanics — can now be collected while you play. On the Live Meter page under **Advanced capture → Capture diagnostics**, choose what you just saw under **Mark this moment**, add a note and press **Mark**; or press the new **Mark moment** hotkey (Settings → Hotkeys) without leaving the game and give the mark its label afterwards with **Label the latest**. The marks are listed with their time on the capture's clock, the boss and the fight time, saved in the diagnostic ZIP as `marks.jsonl` and kept in the recording's metadata. With **Record TCP payloads** on, a labelled capture points straight at the records to decode; the app guide says what to mark for each item.

## Click a name on the overlay for that player's details, a see-through overlay and row effects (0.2.364)

**A player's details on the overlay.** Click a player's name on the overlay (or focus it and press Enter) and their panel opens under the rows: total damage, DPS, contribution, combat time and hits, the shares of their hits that were parried, critical, from the front, from behind, perfect and double, and the hits on them they parried, as tiles; their top skills with an icon and a bar each; and the buffs on them, each with how much of the fight it was up, how often it was applied and whether they applied it themselves. The tiles and skills follow the meter's refresh; the buffs come from the fight's effect records. The close button or a second click on the name puts the panel away, and a click on the rest of the row still opens the skill breakdown as before.

**A see-through overlay.** Settings → Overlay → **Background** chooses what carries the dark card: the whole card (as before), the top portion only (the header, the metric pills, the boss panel with its bars and the Odyle, Shugo and Nightmare lines), or none, so the player rows, their bars and the text sit on the game by themselves. The rows keep a pill of their own in both new modes and the text gets a shadow, so they read on any scene.

**Row effects, free for everyone.** **My row's effect** and **Top row's effect** add an animated effect to your own row and to the top row: a turning gold frame with a diamond before the name, a glowing rainbow name, an ember glow, a frost sheen, an aether aurora or twinkling stars. Your own effect shows when you top the meter, and your own row is found by your name whether or not *Highlight my own row* is on. The effects hold still in performance mode and when the system asks for reduced motion.

## The replay shows why everyone moved, the planner opens on your replay, a whole fight's DPS and the Templar's shields (0.2.363)

**Why everyone moved.** The **Recorded movement replay** now shows the bosses' casts: a ring on the caster, a marker where the cast was aimed — the target's place, the caster's own for an effect around itself, or the ground — a dashed line between them and a wedge for the way the boss faced. An enemy or pet that appears during the fight is ringed where it appeared. A *Now:* line under the slider names each as it happens, the slider carries a tick at each, and the key's **Boss cast** and **Appeared** entries hide them. Recordings made from 0.2.363 carry the aim and the facing (every boss cast the game sends has an aim point, most a facing); older recordings show the casts without them. The game sends no shape or size for an effect, so the marker is the aim point, not the area.

**Open in Raid Planner opens the replay.** The button used to land on the planner's starter plan, and the replay only showed after that plan was deleted. The replay is now the plan the planner opens on: an untouched starter plan gives way to it, and a plan you have worked on is asked about first — keep it in the Plan list and open the replay, discard it and open the replay, or cancel. The planner also reopens on the plan you last had open rather than the newest.

**A whole fight's DPS beside the rotation's.** Players of every class spend 30–40 % of a recorded boss fight pressing nothing or pressing Dodge (2,407 public boss fights). Results and reports now show **Whole fight**: the rotation stretched over that share, so cooldown skills keep their cadence and fillers are pressed less. The optimizer still ranks builds and rotations by the rotation's DPS, which is what gear and priorities change.

**The Templar's shields count in World PvP.** Doom Shield and Poach's specialization (per press), Nezekan's Shield and Guarding Seal (once a cooldown) count as the HP they absorb in the World PvP survival score, at the shares the tooltips state and the recordings measured.

**One game version across launchers.** The game version the in-game settings show (2.0.9.0) is read from the Steam executable's version and from PURPLE's launcher record alike, and `install-version` compares installations by it first.

**Nightmare and the Citadel of the Fallen Daeva.** Map 200003 is the Nightmare hub: fights there are named *Nightmare* with the stage's level, and the stage's boss ends the run. The Citadel's tiers take Basilus the False as their final boss, so a clear completes and can rank.

**Gathering reports carry each node's place.** The report of a gather now includes where the node stood, and the log server keeps each node's spots (log server 0.2.155).

**Movement steps.** The game's small movement records are read as steps from the last known position, so recorded tracks have points between fixes.

**Smaller fixes.** Raid Planner: the *Compare with a fight* and *Import recorded movement* dropdowns no longer run past the side panel. Featured encounters: the progress page reads *Final-boss kills, earliest first*.

## Older map-61 fights read the Impetusium Arena too (0.2.362)

**The arena's name in older logs.** Logs saved before 0.2.361 call the arena on map 61 *Arena (map 61)*. They now read *Impetusium Arena* wherever they are shown: in your saved logs, on a shared log's page and, once the log server has re-read its logs, in the community lists. The saved files themselves are not changed.

## Arena matches: one fight each, with the result, the rounds and who killed whom (0.2.361)

**One match, one fight.** After each round you lose in an arena, the game brings you back with a zone load on the same map. The meter took that for a new zone, so a match lost 0–3 was cut into two or three fights. Your opponent also went nameless after the first one: the game sends their name only as the match opens. The meter now reads the arena's own records. A match stays one fight from its first hit to its last, and your opponent stays named throughout.

**The result, the rounds and kill credit.** A match's review now opens with the game's result:
- win or loss, the score, and your rating before and after;
- each fighter's class, server, faction and rating;
- every round, with when it ended, its winner and its loser.

A round's loser died, so their death marker now names the winner; when the meter saw no death at a round's end, one is added there. Your opponent's class comes from the match's roster. Their summons, a Cleric's or a Ranger's, count as theirs instead of as extra players. Uploaded logs keep all of this once the log server is updated (log server 0.2.153). Matches recorded before this version stay as they were.

**Map 61 is the Impetusium Arena.** The arena on map 61 now has the game's own name for it, *Impetusium Arena*, instead of *Arena (map 61)*.

All of this comes from a recording of six one-against-one arena matches. Team arenas and battlefields have not been recorded yet.

## Gathering: which Odyle node is which, open-world gathers out of dungeons, and a Raid Planner fix (0.2.360)

**Which Odyle node is which.** **Game → Gathering** groups gathers by the game's kind of node and names each card after the material it gives. Some materials come from more than one kind of node. In the October recordings, every Odyle node inside a dungeon (Ferocious Horn Den, Krao Cave, Fire Temple) was one kind and every Odyle node in Altgard another, so the page showed two cards both called *Odyle*. Each card now says where its kind of node grows, *Odyle — dungeon node* or *Odyle — open-world node*, and **Found in** lists the places it was gathered, the most gathers first. This computer's records show it now; everyone's rates and the website's account view show it once the log server is updated (log server 0.2.152). The new words are translated into the page's five other languages.

**Open-world gathers stay in the open world.** A gather made in an open-world zone right after a dungeon run, while the party still held the dungeon, was filed under the dungeon. In the 19 October recording, 8 Orichalcum gathers in Altgard would have shown in **Your log** as Ferocious Horn Den. The meter no longer gives a record made in an open-world zone a dungeon, and the page reads the records already kept by their map, so they show where they happened. The drop rates were not affected: they never used where a gather happened.

**Raid Planner: a plan can't add anything to the page.** A plan opened from a file, a share code or **Browse plans** could carry markup in a buff's start or end time or in a player's colour, and the planner wrote those into the page unescaped, in the app and on the website. Every number in a plan now shows only as a number and every colour only as a hex colour (any other colour gets the default), so an opened plan shows its text, times and colours and nothing more. A keyframe time that isn't a number shows as 0 instead of stopping the planner from drawing. This clears the repository's code-scanning alert (CodeQL's *DOM text reinterpreted as HTML*).

## Featured encounters two side by side on a 1080p screen (0.2.359)

**Smaller featured encounters.** The featured encounters at the top of **Combat Logs**, on the website and in the app, were drawn at the logs pages' 125% and each took the page's whole width, one under another. From 901 pixels wide they are now drawn at the page's own size and sit side by side wherever two fit: two on a 1080p screen, and two or three on a 1440p one. Each boss's portrait moved into its encounter's header, so its nine cards get the encounter's whole width. On a narrower window they stay one under another, at the smaller size.

No text gets smaller than 16 pixels. A row whose name and value do not fit side by side puts the value under the name. Phones show them as before, with one fix: an encounter without a boss portrait now keeps a space the size of a portrait (64 pixels, as the others show), not 96.

## Gathering: what nodes and dungeon reward cubes give, and everyone's drop rates (0.2.358)

**What you gather.** The Live Meter now reads what each gather gives you, in or out of combat:
- the kind of node: an Orichalcum Ore vein, an Odyle plant, an Asvata log, a gemstone;
- the item and how many;
- whether it came up a **better grade** (the Fine or Pure material) or **failed** and gave nothing.

**What dungeon reward cubes give.** When you claim a dungeon's reward cube (the 80 Odyle Energy one), the game sends the run's loot. The meter records every item and count with the dungeon it came from.

**Game → Gathering.** A new page in the Game section lists both, from this computer's gathering log, beside everyone's drop rates. Its first two tabs switch between **Everyone** and **This computer**:
- **Gathering**: each kind of node, how often a gather was normal, a better grade or failed, and each item it gave with its chance and how many a gather gave.
- **Dungeon materials**: each dungeon's crafting materials (Refining Stones, Wrathful Wills, Egos and Minds, ...), how often a reward cube held each and how many it held. **Show every drop** adds Kina, Enhance Stones and equipment.
- **Your log**: every gather and reward cube, newest first, with where it happened and the character.

**Sharing, on by default.** **Settings → Live meter → Share gathering and drop data** sends your records to the log server, which turns everyone's into the drop rates (log server 0.2.151). The meter sends them at most every two minutes while it runs and the rest when you press Stop. A report carries each record's item, count, result, kind of node, map, dungeon and time, with an anonymous key for this install. Your character's name goes along only while the app is signed in to your account, so your account's page can list it. The drop rates never name anyone. Turn it off and the records stay on this computer.

**On the website.** A new **Gathering** page shows everyone's drop rates. Signed in with the account your desktop app uses, it shows your own records as well.

**Not recorded yet:** loot that drops on the ground from monsters, and other players' gathers.

Items are named from DBAion2's English item table (9,604 items, bundled as `item-names.json`), which also gives each item's grade and whether it is a crafting material. `python -m aion2calc item-names --out DIR` stages a refresh for review.

## One fight from every recording of it, details in tabs, enemies by name, and compare by link (0.2.357)

**One fight from every recording of it.** Party members who record the same fight each hold what only their own client saw: their own heals, buffs, casts, chain windows and MP, and whatever another client's packet loss dropped. When the log server has matched other public uploads to the fight (the *Also recorded by …* line), **Combine all N recordings of this fight** reviews the fight with them combined (log server 0.2.149):
- Each record moves onto this recording's clock by the hit both recordings hold nearest to it. Clients receive packets in bursts up to a second apart.
- A hit, or an effect with an amount (a heal, damage taken, a death), is added only when this recording holds none like it within a second.
- Each character's casts, buffs, chain windows and HP or MP readings come from the recording holding most of them.

A note lists each recording, its clock offset and what it added. **Back to this recording only**, or another encounter, returns to the upload as it was. On two recordings of one Talisra of the Void fight, either combined view holds the same 3,731 hits as each recording alone, both players' MP, buffs and chain windows, and the 19 heals only one of the two clients saw. Rankings and statistics still read each upload on its own.

**Abilities and skills in tabs.** The ability contribution chart, the abilities table, the skills table and the cast timeline are now four tabs of one section, **Abilities and skills**, opening on **Ability contribution**, like *Casts, buffs and break gauge* below it. The contribution chart is drawn at the page's own text size: it was a picture scaled to the page's width, so the wider the window, the larger its text. On a phone each name and amount sits on its own line above its bar. The skills table and the cast timeline moved out of the *Rotation* tab, which keeps the totals, MP and chain skills.

**Enemies by name.** *Enemy encounters* listed every entity the game registered: Ultimate Berk four times and Sniping Croka five times in one fight, sixteen *Unnamed summon* rows in a Talisra of the Void fight. It now lists one row per name, with its count, creature types, the damage they took and when they were seen; **Filter** covers all of them. Unnamed summons the party never struck fold under one line: in that Talisra fight they took no damage and struck the party 40 times, parts of the boss's attacks rather than enemies to fight. Unnamed ones the party did damage stay listed.

**Compare by link.** The compare box takes another log's link as well as its ID (the website's log page or the log server's `/l/` link), and opens the comparison at the encounter the link names. A pasted link used to fail with *Invalid community API path* in the app and *Invalid public log ID* on the website.

**Healing per second on the Class stats page.** A class's details on the website show its median, top 25%, top 10% and best healing per second, and how many of its fights include healing (log server 0.2.149). Like the page's DPS figures they cover every PvE fight of 20 seconds or more, not only the ranked boss fights of the HPS standings. The overview stays on DPS.

## Other uploads of the same fight in view and in the replay, and a readable Class stats graph (0.2.356)

**Another party member's upload of the fight, in view.** When the log server has matched another public upload to the fight you are looking at, the review now says *Also recorded by …* above the capture-quality notes, with a button to open it. Before, that line sat inside the collapsed *Capture quality* notes. The movement replay merges the other recording's movement without being asked: the recording player's own path, which the game never sends to their own client, comes from the other upload, and each recording's clock is set by the hits both hold. With no other upload matched, **Add other recordings of this fight** still asks the log server to look. The leaderboard already counted such a fight once per character.

**A Class stats graph you can read.** The website's *Performance by class* graph drew every class on one axis that ran to the single best parse of any class. One assassin parse of 156,833 DPS, three times the assassins' 90th percentile, squeezed every box and median into the left fifth of a narrow column. The axis now ends just past the highest 90th percentile of any class (0–60,000 today), the column is wider, and a best parse past the axis is an arrow at its end; its value stays in the *Best DPS* column and the tooltip. The numbers themselves are unchanged. The page now says what they cover: every PvE fight of 20 seconds or more in the uploads, at every level and in every kind of content, which is why the medians sit well below a typical boss fight's parses. Choose a class, then a boss, for one fight's numbers.

## Performance mode, healing without Stamina and MP, arena matches, names for "???", and boss fights that start and end on time (0.2.355)

**Performance mode for a low-spec PC.** **Settings → App & data → Performance mode** (off by default) makes the meter, the overlay and the app lighter, with every reading as accurate as before:
- The live meter works out its numbers at most once a second instead of twice, and keeps where everyone stands once a second (the movement replay's points).
- The overlay asks for them every second (every two while nothing is captured) and holds still in between: no live-ticking numbers, frame counter, animations or colour effects that move.
- The app's pages stop animating, and the Live Meter page refreshes every 1.5 seconds.

It applies within a few seconds. A settings backup leaves it out, since it belongs to the computer it was chosen on.

**Arena matches against players the game never named.** In an arena the game sometimes sends no identity record for the other team. Since 0.2.354 the meter lists them as players of their class; now a fight where such players struck your party on a confirmed arena map is typed as an arena match instead of unverified PvE. Older recordings are retyped when they are read, on the log server too.

**Names for "???".** The game names some NPCs "???" in every language: a boss's invisible summons, flags and timers, and a class's ground effects (a Sorcerer's Fire Wall and Cold Storm are summons of their own). A log now shows a summon by the skill it struck with, and any other "???" as *Unnamed summon* or *Unnamed NPC*, by what the game's tables say it is. Older recordings get the same labels when they are read; nothing is named from a guess.

**Boss fights that start and end on time.** Two kinds of stray piece no longer split off a boss fight:
- The boss's opening blow, a moment before the party's first hit, used to become an encounter of its own. It now belongs to the fight.
- After a kill, blows from a boss already dead (Ultimate Berk's, Furious Feruk's) opened a new encounter. A dead enemy's blow no longer opens a fight, and in older recordings these pieces join the fight they came from, which the log review says.

**Stamina and MP are no longer healing.** The game sends a skill's Stamina and MP restores the way it sends a heal, so the meter counted them as healing. Defiance's "Restores 1,000 Stamina" showed as a heal of 100,000, Shield Rush's and Infiltrate's 300 Stamina as 30,000, a block skill's "Restores MP and Stamina" as both, and Rending Blow's 50 MP on a critical hit as 50. Among the log server's Templar fights, a fifth of what Templars were credited with healing was Stamina and MP. A record whose amount is exactly the Stamina or MP its own skill says it restores no longer counts toward healing, on the live meter and overlay, in new recordings, and in older recordings when they are read. On the log server, healing totals and HPS standings are re-counted without them.

**The Templar measured again, with its shields.** 970 boss fights by 72 Templars on the log server confirm the Templar's action times: the fastest quarter of the players matches them within 0.03 s. The one exception is Poach, now 0.43 s (it was 0.50), so the community comparison re-scores its presets (preset model 0.3.13). The bundled Templar build never presses Poach and is unchanged. The Templar's shields are what their tooltips say: Poach's shield 10% of the Templar's maximum HP, Doom Shield's 5%, Guarding Seal's its level's share, and Nezekan's Shield a share of each party member's own maximum HP.

**Completed runs timed again.** A run whose last record was the final kill, or a few milliseconds of clock rounding past it, read *Not a timed run* (a Talisra of the Void run, among others). It is timed now, on the log server's standings too.

**Old recordings no longer upload part by part.** A meter before 0.2.290 could cut one recording into hundreds of parts of a few seconds each: until 0.2.243 a zone load inside an instance forced a storage rollover, and until 0.2.290 All scope in a crowd forced one with every packet batch. When the log cache made room weeks later, the app uploaded such a recording's parts one by one: four recordings, by meters 0.2.59 to 0.2.209, became some 450 public logs on 29 and 30 October. A part an older meter saved a week or more ago is now deleted without uploading, and the log server lists any it still receives as unlisted. A recording made by a meter of 0.2.66 or earlier carries only the Steam launcher's build, not the game's version; on the log server, such a build joins its game version's comparisons once a newer upload shows which version it was.

**Pictures on the Pantheon board.** The recommended Pantheon board on Gear & Advice shows each colossus, statue and artwork's picture, the game's item icon, from aion2hub.com.

## Fights that rank whole, names for every zone, and enemies that keep their type (0.2.354)

**A boss fight cut in two is one fight again.** An elite the party had pulled and left behind would heal back to full out of combat, and the meter read that as a wipe. It then cut the boss fight in progress in two: a first half without the kill and a second without the start, so neither could rank. The meter no longer cuts there. For recordings already uploaded, the log server joins the two halves whenever it reads the log and ranks the whole fight once (log server 0.2.147). The upload itself is not changed. In the log review, the first half says it is a piece of a cut fight and links to the whole one.

**More fights rank.** The ranking checks now read a fight more fairly:
- Only the bosses the party fought count. A boss-flagged copy or bystander the party never hit (Atiel's copies, Vakron's Thorn Vines) no longer blocks the start or end check.
- A boss whose first HP reading came after the opening burst (its HP packets are sparse) counts as seen at full health when that reading plus the party's recorded damage to it before then reaches its maximum.
- Nightmare and the Ascension trials, whose map is itself the instance, are no longer "map only" when the run's entry was recorded.
- A death recorded after the next fight began no longer stretches the earlier fight across the next one, which then appeared twice.

**Names for zones and NPCs that showed as numbers.** The community catalog lists the monsters a DPS meter meets. Recordings also meet friendly NPCs (guards, merchants), objects, and instances it has no name for: later Transcendence tiers, the Ascension trials, the daily dungeons. The app now bundles names for them from DBAion2's English tables: 4,006 NPCs and 68 dungeon tiers. Names only: bosses, categories, tiers and difficulties still come from the community catalog, whose rows always win. Maps 504001 and 504002 are named Abyss Corridor. The catalog coverage no longer reports a zone the app can name as unresolved. `aion2calc catalog-supplement` stages a refreshed copy for review (see [the CLI guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/cli.md#name-supplement)).

**Enemies keep their type through a revive.** A revive or a teleport inside an instance reloads the zone but keeps every actor id, and the game sends no new spawn record for an NPC still standing there. The meter used to clear every NPC's type on that load, so an NPC fought after it had no type: no name, no boss, and its fight could not rank. Now, when you keep your own id through the load and stay on the same map, an NPC that acts with no new spawn record keeps the type it had. Entering or leaving a dungeon gives everyone new ids, and a move to another map leaves its NPCs behind, so nothing carries over then; nor does an NPC that was dead, or one whose new HP record disagrees.

**Players the game never named.** In arenas and the Abyss the game sometimes sends no identity record for a player. Such a player used to appear as an enemy of unknown type. A recording now lists them as a player of their class (*Player #1234*), from the class skills they used. On the log server, the same players in older recordings no longer count as enemies missing NPC types.

**Pet Tracker: linking a character to your account.** Pet collections are shared across a game account. When you log into a character that Pet Tracker's account does not include, Pet Tracker waits for you to link it, and its status reads *Name — link to account*. The overlay and the Pet Tracker page now say *Name is not linked to Account* and offer **Link Name to Account**, which links it the way Pet Tracker's own Settings do. With more than one account in Pet Tracker, choose it in Pet Tracker's **Settings → Account → Manage accounts**.

## Quiet updates, a key for the replay, and your fights in the Raid Planner (0.2.353)

**Updates without popups.** A new version now downloads quietly while the app runs:
- A small bar at the bottom left shows the download's progress, then **Update ready: version X** with **Update now** and **Update when the app closes**.
- **Update now** closes the app and opens the installer, as before.
- **Update when the app closes** is ticked unless you untick it. With it ticked, closing the app installs the update quietly, and the app opens on the new version next time.
- A version released while the app runs replaces the waiting one, so the newest version installs, never the versions in between.

Settings → App & data → **Updates** has the same two choices.

**What's new after an update.** The first time the app opens after an update, it shows the new version's patch notes over the page, with those of any versions in between. Close them and they do not come back. A new install shows nothing. **Settings → App & data → Patch notes** shows this version's notes again and links to every version's on GitHub.

**A key for the movement replay.** Below the **Recorded movement replay**, a key shows what each token stands for: the boss, the recording player, pets and summons, other enemies, the movement trails, faded tokens and the arena. Then come the fight's players by name in their class colours. Untick an entry to hide it on the replay; **Show all** brings everything back. Tokens hidden on the replay come hidden into a plan made with **Open in Raid Planner**.

**The boss room in the replay.** A boss fight's replay draws the room the fight took place in, sized from where everyone went: the smallest circle that holds the fight's positions, or their square, a tenth larger, since nobody stands against the walls. Pick **Circle** or **Square** beside the scrub bar; the app remembers the choice. The farthest hundredth of the positions (someone walking in or out) is left out of the room and drawn where it was. A fight without a boss has no room.

**Your fights in the Raid Planner.** **Import recorded movement** in the Raid Planner turns a fight into a plan in which each player, pet and enemy moves as it did, on the fight's arena:
- In the app, choose a saved recording, then the fight.
- On the website, paste a combat log's link or ID.
- **Import file** takes a recording file (`.a2log.json`) too.

**Show or hide tokens in the Raid Planner.** **Shown on the map** hides tokens by kind (players, enemies, markers, AoE zones) or one by one. A hidden token keeps its place and movement in the plan and stays hidden in playback, on the overlay and for whoever opens the plan.

**Completed-run speed names its bosses again.** On the website the table showed "—" for the boss and the time. In the app it showed catalog numbers such as `npc:2340616`. Both now show the bosses in order by name, the run's time, its encounter type and difficulty, and its rank among comparable runs ("1 of 3").

**One-letter characters in My Character Identities.** After a zone load the capture missed, the app could for a moment take a player standing nearby for you. A log could then name that stranger, often a one-letter character in town, as the player who recorded it. The app now names the recording player who took part in the most of the log's fights. Log server 0.2.146 also stops counting a recording whose named recorder did nothing in it. A recording that did not capture your server now joins the one your other recordings give, so the same character is no longer listed twice.

**Moving Discord to your account.** If you signed in with Discord by mistake and made a second account, linking Discord on your real account now offers to move it (log server 0.2.146). The account Discord made closes and its uploads, characters and legions come with it, when Discord was its only way in. Unlinking Discord and removing the app in Discord's settings never freed it on the log server.

## Featured encounters (0.2.352)

**Featured encounters at the top of Combat Logs.** When the log server's operator features a boss (log server 0.2.145), Combat Logs shows it above **Browse logs**, in the app and on the website. It appears as the boss's portrait and nine cards, each with its top three: progress, speed, execution, the all-stars by role, and the classes' recorded DPS by role. Its pages work like fflogs' zone pages:
- **Race Summary**: the phases (the mini bosses, then the final boss) over one progress bar. Each phase shows the teams that reached it and killed it, its first kill on record and the teams still on it; the teams that finished stand under **Complete!**. A closer look at the leading teams follows.
- **Progress**: every team by how far it got. Then come the final-boss kills in the order they happened, with the party's classes, the game version, the duration and the deaths.
- **All Reports**: the encounter's public logs.
- **Rankings**: the players by boss, class, and damage or healing per second, or the teams' speed.
- **Statistics**: each class's recorded rates.

The race, progress, rankings and statistics can be narrowed to one region.

**Legions in the race.** A legion counts on these pages only when its leader turns on **Show this legion on the featured encounters' race and progress pages** in the legion's page. Otherwise a fight counts for its party, named after its first member. A legion's members are never listed.

**Roles** arrange the cards as the developers group the classes for party synergy: Gladiator and Templar tank, Cleric and Chanter support, and the other four deal damage. See [Featured encounters](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#featured-encounters).

## Your own path, from your party's recordings (0.2.351)

**Add other recordings of this fight.** A log you open from the log server now offers this under its movement replay. It merges the movement from the other public uploads of the same fight, matched by the hits they share (log server 0.2.144):
- The game never sends you your own movement, so your recording places you only by the effects you apply and the casts aimed at you. A party member's upload of the same fight holds where you really went, and the replay now draws that.
- Each recording's clock is set by the hits both recordings hold, to within a fraction of a second.
- The note lists every recording that was merged, with its clock offset and how many positions it gave, or why it was left out. A token's tooltip names the recording each position came from.
- A log recorded before 0.2.350 has no movement of its own, but the button still brings in a newer recording's of the same fight.
- Uploads under moderator review are never merged, and a character whose player hides it comes only from that player's own uploads.

## Where everyone was: movement in every fight you record (0.2.350)

**Recorded movement replay.** Each fight you record now holds where your party, their pets and the bosses were, and the log review replays it from above, north up, with Play, Rewind and a scrub bar. Bosses are drawn largest, players in their class colour, and you with a dashed ring. A player who was last seen more than 8 seconds ago, or who is outside the fight area (back at a respawn point, say), is drawn faded. **Open in Raid Planner** turns the replay into a plan you can edit. Logs recorded before this version have no movement.

**Your own path is coarser than the others'.** The game never sends a player their own movement, so you are placed by the effects you apply and the casts aimed at you: in a boss fight, a point every one to two seconds on average, with longer gaps while you only move. A party member's recording of the same fight holds yours, and merging the recordings of one fight on the log server is the next step.

**Fixes.**
- The replay's **Play** button now plays: it stalled on the first frame in every version that had it.
- A long session in a crowded zone keeps the movement it records small (31 bytes a position), and it counts toward when the meter starts a new archive part.

## My Character Identities, and Discord sign-in that only you can finish (0.2.349)

**My Character Identities.** Claiming your characters has its own tab now, after Saved Logs under Combat Logs, in the app and on the website (it used to sit at the bottom of My Uploads). The Account page's Legions tab says where to go when you have no claimed character yet and links straight there. A character you claim while signed in joins your account at once, so you can found or join a legion with it right away: before, it reached the account only when you signed in again or pressed **Add this app's uploads**, so a legion could say *No claimed character yet* for a character you had claimed. Characters you claimed earlier join the account by themselves once this version runs. On the website, the tab claims with the uploads made from that browser; for uploads the app made, claim in the app, which holds their credentials.

**Sign in with Discord.** Once the log server has a Discord application (log server 0.2.142), **Sign in with Discord** in the app opens Discord in your browser, and Discord sends the browser back to the app itself, which finishes the sign-in. Finish it in a browser on the same computer. A Discord link someone sends you can no longer sign their app in to your account, and linking Discord on the website is finished only by the signed-in website that started it.

**Your own movement in the recordings.** A note in [open investigations](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/open-investigations.md#movement-for-encounter-replay-27-october) explains why a recording holds everyone's movement but yours: the server sends each player the others' movement, and your own goes out from your game encrypted. A search that does not rely on whose ID a record names found nothing more. The next step merges recordings of the same fight, so a party member's upload fills in your path.

## Accounts, legions and the app in your language (0.2.348)

**An account, if you want one.** Open **Sign in** at the top right of the app and press **Create my account**. There is no password: the app keeps the account and approves your sign-ins on the website. Your uploads from this app, the ones it made before and your claimed characters join the account, so **My logs** lists them in one place, in the app and on the website, where you can change a log's visibility, rename it or delete it. The menu with your name at the top right opens your logs, your legions and **Sign-in & security**, which lists every computer and browser signed in, ends any of them, and shows what happened on the account.

**Signing in on the website.** The website shows a code, and the app approves it (the menu with your name → **Approve a website sign-in**) after showing which browser asks and whether it is on your own internet connection; or open the website signed in straight from the app's menu. A passkey (Windows Hello, your phone or a security key) and Discord can be added on the website as further ways in. Adding a way in needs a recent sign-in, the website's sign-in never leaves that browser except to the log server, and another computer's app joins with a link code from the website. An app that lost its sign-in recovers the account from your ownership backup.

**Legions.** Found a legion on one of your claimed characters, with its name as in the game, and invite your members: an invite link joins at once, and a request waits for the leader or an officer. Members see each other's logs on the legion's page. A new visibility, **Legion only**, shares a log with your legions alone: it is never listed or ranked. Choose it when you upload, under Settings → Log server, or for a log already uploaded on My logs.

**Your language.** The app and the website now come in English, Deutsch, Français, Español, Português (Brasil) and 日本語, the languages of the official site: choose one at the top of the page (in the app, also under Settings → System). Buttons, headings, menus and short texts change language; the game's names, players' names, long explanations, the overlay and the reports stay in English for now.

Accounts need log server 0.2.139 or later, and legions 0.2.140. See [Your account and legions](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#your-account-and-legions).

## Genus Insight and titles read from the game (0.2.347)

**No more typing your Genus lines.** Above the Genus editor (Gear & Advice and My Character), **Read from the game** reads the game's Genus Insight panel with the text recognition built into Windows, offline: press **Read the game screen** and switch to the game within 3 seconds, press the new **Read the game screen into the app** hotkey in the game (Settings → Hotkeys), or paste or choose a screenshot. The read opens the genus's tab and fills its level and every slot it read. Each line is checked against what that slot can roll, and one that does not fit (a misread name, a value out of range) is marked on its slot for you to check. Nothing is saved until you press **Save genus lines**.

**The titles you own, from the Title window.** In the game, tick **Show unacquired titles only** in the Title window and read each page the same way. Every title of your faction that no page lists is one you own. The game's *Total Collection Status* count checks the list, and each page's box can be corrected in the app. **Put these in the list** fills the titles list for you to check before **Save titles**.

Reading the screen needs Windows 10 or 11 with English (United States) installed; elsewhere the row says why. See [reading the game](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#reading-genus-insight-and-titles-from-the-game).

**Code signing.** Signed releases now sign the uninstaller too, which Smart App Control blocks unsigned, and builds that publish no release are no longer signed (docs/code-signing.md).

## New starts the overlay over (0.2.346)

**The fight before New stays gone.** The overlay's **New** button, and **Split now** on the Live Meter page, emptied the meter, but the first hit after it brought the previous fight's damage back when it came within two minutes of the last one (or the longer gap set under the meter's automatic splits). The live view joins a fight back together across a zone change in the middle of it, and it was joining across your split too. It no longer reaches back past a split you asked for: after **New**, the overlay and the Live Meter page show only the combat since. The fight before stays in the list of encounters.

## Update checks that work on every computer (0.2.345)

**The app finds new versions again.** On some Windows computers, Settings said *could not check for updates (… CERTIFICATE_VERIFY_FAILED … unable to get issuer certificate)*, so the app never offered a new version. It checked GitHub's certificate with its own copy of the certificates stored in Windows, and on those computers that copy was missing a root certificate that Windows downloads only the first time it needs one. The app now asks Windows (or macOS, or Linux) to check each certificate, as your browser does, with Mozilla's root certificates as a second check. The same goes for everything else the app fetches: uploads, the log server, character imports and game data.

**On an earlier version and seeing that message?** Download 0.2.345 or later from the [Releases page](https://github.com/sam-t-anderson/Aion-2-tools/releases/latest) and run it once. It installs over your copy and keeps your data, and the app updates itself again from then on.

## Gear & Advice opens on your last advice, and the overlay's header fits the overlay (0.2.344)

**Your last advice, at once.** Gear & Advice now opens on the advice it calculated last for the character, kept from one session of the app to the next, instead of waiting for **Run advice**. A line above it says when it was calculated, and whether the character's gear, inventory, Genus lines or titles have changed since or another version of the app calculated it; **Run advice** calculates it again with your current gear and fights. With no advice kept for a character, opening the page or choosing the character runs it, as pressing Run advice did.

**The overlay's buttons stay on the overlay.** At the overlay's default width, **Stop** ran past its right edge, and further on a narrower overlay. The header now moves onto a second line when the overlay is too narrow for it, with Start/Stop at the right end.

**The website.** The home page shows the overlay as it looks now, with the boss being fought, its portrait, HP and time to kill. On a phone the header's name and buttons fit on one row, and **Menu** lists the pages one under another.

**For contributors.** `pyproject.toml` reads the package's version from `aion2calc/__init__.py`, the one place a release changes it: an installed copy reported version 0.2.150 whatever its release.

## Settings backups that keep every setting, and steadier page changes (0.2.343)

**A settings backup keeps every setting.** An exported settings file now carries the overlay's auto-contrast, the RTSS in-game overlay's and the Hidden Cube radar's settings, the meter's reset when a boss fight starts and the upload choices it used to leave out, and a saved overlay look keeps its auto-contrast and colour cycle. What belongs to one computer stays out of the file you share: the Pet Tracker folder, the overlay's background image and event sound, whether raw game traffic is recorded, and the Timers page's region and group. Importing settings now starts RTSS, the radar and Pet Tracker when the imported settings turn them on, as changing them in Settings does.

**Status lines that say why.** When RTSS or the Hidden Cube radar was not running, Settings showed only *RTSS status unavailable.* or *Radar status unavailable.*, although the app knew the reason. It now shows the reason.

**Changing pages quickly.** Leaving the Live Meter or the Build Planner before it had loaded could raise a script error, and a page left while it was still loading could draw itself over the page you went to, or show its error there. A page now draws only while it is the one shown.

**Reports.** In the build report, the HP-reserve line for the same healing without added reductions names the scenario it is about, and a scenario name with a line break no longer splits its cooldown line. Gear & Advice's ADVICE.md says the model was calibrated "from fights" rather than "from your fights", as the calibration can come from the community's.

**For contributors.** Each page of the app now has its own script in `aion2calc/app/static/pages/`, browser tests drive the pages in Chromium, and CI checks the scripts with ESLint and Prettier. CONTRIBUTING.md has the commands.

## A tidier top bar and Live Meter page (0.2.342)

**The pages are grouped.** The fifteen tabs that wrapped onto three rows are now three sections and Settings: **Combat** (Live Meter, Combat Logs, Raid Planner), **Character** (Build Planner, Builds, My Character, Gear & Advice, Saved Results) and **Game** (Timers, Maps, Database, Crafting, Pet Tracker, News). The row under them lists the section's pages, and a section's link takes you back to the page you last used in it. **Planner** is now called **Build Planner**, so it no longer reads like the Raid Planner.

**The Live Meter page shows what you use.** Start, the overlay, the session buttons, the view controls and the run's status stay at the top. The capture settings (network interface, game host and port, the name override, the game installation, the final boss) and **Capture diagnostics** are under **Advanced capture**, which stays closed until you open it and remembers being opened. It opens by itself when you have several copies of the game and need to choose the one you play, and a missing Npcap still shows above it with **Install Npcap**.

**Smaller fixes.** Pages no longer log an error while loading community NPC portraits. Screen readers find a main heading on every page, a name for every dropdown and table column, and the Settings section buttons as buttons. The welcome card's third step now points to the Live Meter.

## The Maps page asks before loading the map, and easier reading (0.2.341)

**The interactive map loads when you ask.** The Maps page's map comes from InteractiveMap.app, whose page downloads 10 to 14 MB including its advertising and tracking scripts. The Maps page, in the app and on the website, now shows **Load the interactive map** in its place; **Load the map automatically** skips the button from then on.

**Easier to read.** In the light theme, links, table headings, the dimmer text and the parse colours are a little darker, and in the dark theme the purple, blue, pink and grey parses a little lighter, so all of them read at the contrast accessibility guidelines ask for (4.5 to 1). The Noto Sans font now comes with the app instead of being fetched from Google each time a window opens. Screen readers now name every control of the Raid Planner. On the Combat Logs page, the first tab is now **Browse logs**, so it no longer reads the same as the **Community Combat Logs** list inside it.

**The website.** It now works on a phone (the menu folds behind a **Menu** button, and a wide table scrolls inside its own box instead of the whole page), a link shared in Discord shows a title, description and picture, a missing page has its own page, and the home page shows the live meter and overlay. Before the site is published, a check now opens every page in a browser, at desktop and phone size, and fails on a missing file, a script error or an accessibility problem.

## Web pages on other sites can no longer control the app (0.2.340)

**A security fix: update to this version.** The app's window is a page served by a small server on your computer. Any website open in your browser could send that server requests too, and a few of them were enough to change the app's settings, switch the log server your recordings upload to, start or stop capture, or quit the app. The server now answers only the app's own pages (its window, the overlays, an OBS browser source on the overlay) and the programs on your computer, and refuses every request from a page on another site, including one that points its own web address at your computer. Nothing changes in how you use the app.

## Pet Tracker's update notice for every copy (0.2.339)

**The notice for every copy of Pet Tracker.** 0.2.338's update notice read the installed version from the file Pet Tracker's installer keeps beside it. A copy from Pet Tracker's older offline installer, or one in a folder of your own, has no such file, so it never got the notice, and the page and Settings showed no version for it. Aion 2 Calc now reads the version from `PetTracker.exe`'s Windows file properties for such a copy, so the notice and **Install Pet Tracker** (or the link to Pet Tracker's releases) show for it too.

## Pet Tracker's updates, and its capture left to its own window (0.2.338)

**Pet Tracker's update notice.** Pet Tracker updates itself, but only from its own window, so a player who used only Aion 2 Calc's Pet Tracker window and page never heard of a new version. While Pet Tracker is on, Aion 2 Calc now reads the release record Pet Tracker's publisher signs (verified as the installer is) at launch and every 6 hours. When a newer version is out, the Pet Tracker page and Settings → Pet Tracker say *Pet Tracker 0.1.58 is available (you have 0.1.57)*. **Update Pet Tracker** opens Pet Tracker, whose own updater saves your collection and stops its capture before it installs: double-click its paw icon in the Windows tray, then **Updates → Download update → Restart to update**. A copy from Pet Tracker's older offline installer gets **Install Pet Tracker 0.1.58** instead, and a copy in a folder of your own a link to Pet Tracker's releases.

**Its capture left to its own window.** Installing an update, Pet Tracker stops its capture, closes and lets its updater replace its files, and is careful never to kill the capture. Aion 2 Calc, seeing the capture gone, could start it again in that moment, so the updater would have had to kill it unsaved or could not replace its files. Aion 2 Calc now starts no capture while Pet Tracker's own window runs (the window starts and stops its capture itself), nor while Pet Tracker's updater runs, nor for 20 seconds after its window closes, and the status line says which it is waiting for.

**A capture that cannot start says why.** When Windows refuses to start Pet Tracker's capture (Smart App Control or an antivirus, say), the status line now gives the reason Windows gave instead of failing on every refresh. When the capture gives up at startup, the reason it wrote is shown too, such as a missing Npcap. **Open Pet Tracker** reads *Pet Tracker is running (tray icon)* while Pet Tracker runs, since its Find a pet and Settings are in its tray icon's menu ([the app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#pet-tracker)).

## Pet Tracker inside Aion 2 Calc (0.2.337)

**Pet Tracker, with its author's permission.** [Pet Tracker](https://github.com/0Fox2Give/PetTracker), 0Fox2Give's separate program, shows your pet ranks and how many souls you still need while you farm. Aion 2 Calc now works with it (Windows): **Settings → Pet Tracker → Use Pet Tracker** (off by default) starts Pet Tracker's capture with the app, before you log into your character, so your collection syncs at login. When the app quits, a capture it started saves and stops, unless Pet Tracker's own window is still using it. The two programs share the one capture and its data, so Pet Tracker's own window keeps working beside Aion 2 Calc.

**Its own overlay window.** *Show the Pet Tracker overlay* opens a separate overlay window, apart from the meter's, with its own Lock, Hide and opacity, and it remembers where you put it. It lists your pets by the rules Pet Tracker's own overlay uses: pinned pets first, then your recent soul rewards or the pet mobs the game reported nearby, maxed pets last or hidden. Each row shows the pet's portrait, family, rank, souls toward the next rank and Pet Tracker's notices. The star pins a pet, and Recent or Nearby, Hide maxed and the pins are Pet Tracker's own settings, so its window shows the same. While this window is open a running Pet Tracker's own overlay is hidden, so one shows, not two, and it comes back when the window closes. You can choose Pet Tracker's own window instead, and a new hotkey shows and hides whichever you chose.

**The Pet Tracker page.** A new tab shows the same rows, the farming session (souls gained, pets ranked up, **Reset session**) and your whole collection, with a search, family and rank filters, a sort by closest to the next rank and a farming goal for each pet. **Open Pet Tracker** opens its own window for Find a pet, the farming maps and the Black Cloud Merchant list.

**Installed on request, verified first.** The installer has a new optional task, *Download and install Pet Tracker by 0Fox2Give* (unticked, and skipped during silent updates), and Settings and the page have **Install Pet Tracker**. Aion 2 Calc downloads Pet Tracker's official installer only after checking the release record its publisher signs with the key Pet Tracker's own updater uses, and starts it only if it matches the signed checksum. Aion 2 Calc never bundles Pet Tracker ([the app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#pet-tracker)). How the two programs talk, and the app's local endpoints for Pet Tracker, are described in [Pet Tracker integration](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/pettracker-integration.md).

## The live meter and overlay take a fraction of the processor (0.2.336)

**The live reading no longer walks the whole session.** Every half second the meter re-read every effect recorded since Start to form its live reading, whether or not anything had changed: two hours into a session that was a quarter of a second of work four times a second, half a processor core all evening, idle in town included. The reading is now carried on from the previous one by the effects that arrived since, so its cost follows the current fight rather than the session (on the recorded captures a session's fights group seven times faster, and an eleven-thousand-effect boss fight summarises in 70 ms where it took 160); it is recomputed only when the capture changed, and then at most twice a second; and between pulls the last reading is served again with its idle time and pause flags brought up to date, which costs nothing. The live combat log that the Live Meter page's review panel asks for every four seconds is served again while nothing changed, and the page spaces its asks by what the export took.

**The overlay draws only what changed.** The overlay rebuilt every row and readout on each half-second poll, and rewrote every number and bar ten times a second whatever its setting said, with a width animation on top of each write. It now rebuilds the rows only when their content changed; the live-ticking numbers run at the interval set (200 ms unless you changed it: **Settings → Live meter overlay → Live-ticking DPS numbers**, 50–1000 ms) and write only the numbers and bar lengths that moved, with no bar transition on top while the tick itself eases the bars. In a synthetic eight-player fight the page's work fell from 104 to 29 ms per second, and an idle overlay's from 10 to 7; it polls once a second while nothing is being captured. The native overlay window still follows the game window four times a second, but remembers which processes are the game instead of opening every visible window's process each time.

**The capture reads frames itself.** Until the game connection is found the capture listens to all TCP traffic, and every frame went through scapy's full dissection, 150 microseconds each: a video stream or a download beside a waiting meter was most of a processor core. The capture now reads the few header fields it needs from the frame bytes (under two microseconds) and leaves to scapy only the frames it does not recognise, so a waiting meter costs next to nothing whatever else the computer is downloading ([the app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#what-the-live-meter-costs)).

**Also:** the boss panel's per-contributor DPS clock counts the shown encounter's fights only, so an earlier wiped attempt on the same enemy no longer stretches it; the Live Meter page polls every three seconds while its window is hidden; and a capture's quality record counts evicted telemetry samples only when one was evicted.

## Parses in small brackets, and gold for the bracket's best run (0.2.335)

**Small brackets read toward the middle.** With log server 0.2.127 a parse counts two imaginary runs in every bracket, one better and one worse than the run being parsed, so the first runs on an encounter no longer read 100 and 0: a bracket of two runs reads 67 and 33, the best of 10 reads 92, of 30 reads 97, of 100 reads 99, and the numbers settle on the plain percentile as runs accumulate. Exactly 100 is out of reach until a bracket is thousands deep, so the website's leaderboard and the log viewer's player table now colour the bracket's best run gold by its rank (the server's new `parse_rank`) instead of by a 100, and the tooltip names the rank (*Parse 88.9 · rank 1 of 8 ranked Sorcerer runs*). Brackets under five runs stay provisional, a run alone still shows "·", and an older server's parses display as before ([the app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#community-comparisons)).

## Rolls and skill options from the command line (0.2.334)

**The inventory command takes what the item panel takes.** `python -m aion2calc inventory "Name" --options <item>` prints what a catalog item can take for the character's class: its enchant limit, its roll pool with each stat's range (and which stats the damage model does not score) and its skill option pool. `--add` and the new `--edit <id>` take `--roll "Critical Hit=41"` (repeatable), `--skill Hellfire=1` and `--note`, checked against the catalog exactly as the Gear page checks them, so a stat the item cannot roll, a value outside its range or more options than the item holds is refused with the reason and nothing changes; `--no-rolls` forgets an entry's rolls, `--no-skills` its options, `--note ""` its note. The listing shows each entry's rolls, options and note ([the command line guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/cli.md)).

## Pick the enchant level, rolls and skill options of the gear you add (0.2.333)

**The item panel on Gear & Advice.** Adding an item to a character's inventory took its name alone: the enchant level came from one number box beside the search, the skill options from a text field, and the rolls could not be entered at all, so the planner scored every added item with the expected rolls of its pool. **Add…** on a catalog result, and **Edit** on an item added before, now open an item panel: the enchant level up to the catalog's limit for that item (+5 for an arcana card) with the catalog's stat line for the chosen level; one line per random roll, with the item's own pool and each stat's range; the skill options from the pool the catalog lists for your class, with their levels (an arcana card holds its grade's base options plus one per enchant level, at most +4 on one skill); and a note. What you enter is checked against the catalog: an enchant level past the limit, a stat the item cannot roll, a value outside its range or more skill options than the item holds is refused with the reason, and the entry keeps its previous values. The inventory table shows each item's rolls, options and note, the advice cards show the rolls you entered, and an item added without its rolls counts the expected rolls as before ([the app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#gear--advice)).

## Shugo keys read from the right counter, and the Nightmare tickets beside them (0.2.332)

**The Shugo keys were the Nightmare tickets.** The festival window showed about 21 + 5 Shugo keys where the overlay read 12 (4 + 8): 0.2.329 had taken counter 4 for the keys from its spend pattern alone. Every counter table in the recordings since 10 October says counter 1 is the keys: it reads the festival window's numbers, 21 and 5 in the 23 October recording and the same for all three characters of the 19 October one, so it is the account's count. The Shugo line reads counter 1 now, and counter 4, a character's own count spent and gained one at a time, which the owner identifies as the Nightmare tickets, shows as its own line under it, *Nightmare Tickets 12 (4 + 8 bonus)*, with its own setting (**Settings → Live meter overlay → Show your Nightmare tickets**, on by default) ([the app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#shugo-festival-keys), [findings](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/open-investigations.md#shugo-keys-are-counter-1-nightmare-tickets-counter-4-24-october-02332)).

**Where they sit.** On the overlay the Shugo keys and the Nightmare tickets now come right under the Odyle Energy line and above your identity line (*You: name*), where the keys used to fall below it.

## The overlay windows whole at launch, and gone with the app (0.2.331)

**The overlay windows whole at launch.** Opened with the app, the meter overlay and the Hidden Cube radar's window could come up as the meter's header, the metric pills and the pet option with nothing under them, the window never growing and the radar's window showing no radar: the page without its script. The overlay log's own numbers showed it (at one launch both windows captured the identical bare page), and the cause was the app's server: it took connections five at a time, every request is a connection of its own, a page load opens six at once, and since 0.2.329 two overlay pages load together at the moment the app is busiest; on Windows a connection that finds that queue full is refused at once, and a refused script is never fetched again. The server now holds the launch burst, a page that comes up without its script or stylesheet reloads itself (at most three times, saying so in `logs/overlay.log`), and the overlay's watchdog reloads a page whose script never started, twice, then leaves it. 0.2.330's fix addressed a startup fault the native host could not reach; its test now runs the page under the native host's real sequence as well ([the app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#if-the-overlay-opens-as-a-bare-header), [findings](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/open-investigations.md#the-overlays-bare-header-at-launch-23-october-the-page-without-its-script-02331)).

**Gone with the app.** The overlay windows stayed on screen after the app was closed, and an app opened again within a few seconds adopted them beside its own. Two causes: closing the app's window stopped the capture before closing the overlays in the same step, so a capture stop that failed (a long recording still saving) skipped the close; and an overlay knew the app was gone only by polling its address, which a relaunch answered. Every quit path now closes the overlays first, on their own, and each overlay process watches the app's process directly and ends within seconds of it.

## The meter overlay whole again, the leaderboard led by the best parses, and parses against every run (0.2.330)

**The meter overlay whole again.** 0.2.329's meter overlay was cut off under its options row: inside the native window the page's startup read the radar's state before its declaration, and that error ended the startup after the first fit, so the window never resized to its rows again and the settings never applied. The state is declared first now, and a test starts the page in a browser with a stand-in native bridge to catch the next such error. The overlay's command channel (`/api/overlay/commands`, which **Open overlay** uses to reload an overlay that is already open) answered an error on every poll since the reload was added; it answers now.

**The leaderboard opens on the best parses.** The website's leaderboard opens sorted by parse across all of PvE, the best parses first whatever the class or the encounter, instead of by raw DPS, which only ever compared one boss with another. Every dropdown stays: class, encounter category, game version, difficulty, party size and encounter narrow the list as before, and **Sort by → Metric** brings the DPS order back.

**The Abyss Corridor recording.** The 23 October recording — Watcher Kaira, then two Abyss Corridor runs at an artifact — gave the corridor's own records: a per-second points total that accrues thirty times faster inside the corridor than in the open Abyss, a capped weekly progress record and a party member's entry notice, but not the artifact holders or the corridor usage time the HUD's Artifact UI shows, so the artifact status hotkey still waits on a run recorded with those numbers noted ([notes](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/open-investigations.md#the-abyss-corridor-23-october-the-records-the-artifacts-instance-sends-02330)).

**A parse against every run.** With log server 0.2.122 a parse measures a run against every ranked run of the same class on the same encounter, category, game version and difficulty, by every character, rather than against each character's best alone: the whole class's history on the encounter weighs against it, and the number beside the parse counts those runs. The review's parse column and the leaderboard say so.

## Shugo keys, a window you can place, text size, the page at launch, the radar window, your open-world party, the time of day on dates and world names (0.2.329)

**Shugo Festival keys on the overlay and the Live Meter page.** Under the Odyle Energy line, beside a key icon: the total you can spend, then the keys that refill each day and the extra ones, such as *Shugo Keys 5 (3 + 2 bonus)*. The game sends them in the same counter records as Odyle Energy, at login, at every zone load and whenever they change; in the 19 October recording the two values went from 3 and 2 to 0 and 0 one key at a time, the first value first, a minute or two apart while the festival's rewards were claimed, and came back one at a time. The line stays hidden until the counters have arrived, so a meter started inside a zone shows it at the next zone load or change. Only that spend pattern identified the counter: if the number differs from the one the festival window shows, say so with a diagnostics export. **Settings → Live meter overlay → Show your Shugo Festival keys** (on by default) hides it in both places. The meter now keeps every counter the game sends, so the next one asked for can be identified from a recording ([the app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#shugo-festival-keys)).

**A window you can place.** The app's own window opened maximized, which on a large or 4K screen made a page too wide to read comfortably. It now opens at 1920×1080, or as large as the screen's work area allows when that is smaller (a laptop at 125 % gets 1536×864), centred on the screen, and not maximized: place and size it as you like.

**Text size.** **Settings → App & data → Text size** scales every word in the app, and the layout with it, from 70 % to 150 %, like the browser's zoom; 100 % is the size the app ships with. It applies at once and at every launch. The overlay's text keeps its own size under Live meter overlay.

**The page the app opens on.** **Settings → App & data → Page at launch** lists the navigation's pages; the app opens on the chosen one at launch and when the tray icon or the Open-app hotkey brings it back, Live Meter unless you choose otherwise. A link to another page works as before.

**My Character at launch.** Two settings under **Settings → App & data → My Character at launch**, both off by default: *Show the character you opened last when My Character opens* opens the page straight on the newest of the characters imported before, from the snapshot saved at its last import, so it shows at once and without the official site; *Refresh that character from the official site when the app opens* fetches its current profile instead. With **Page at launch** set to My Character, the app starts on your character.

**Mixed fights at a contested field boss are one fight.** In the 21 October recording of Watcher Kaira a Gladiator's area skills struck the other faction's players and the NPCs beside them in the same cast, and the live meter cut 68 "encounters" out of a minute, 54 of them a second or less, PvP and PvE in turn, one to three hits each, resetting the overlay at every one. Your hits of both kinds within five seconds of each other are now one fight: a fight changes kind only once your hits have been of the new kind alone for five seconds, and a hit on a boss still starts the boss fight at once. Replayed, that recording's 74 segments become six, with every hit kept. The recording also shows why the Abyss party still cannot be counted: it holds no party list at all, where a dungeon party's list repeats every ten seconds ([findings](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/open-investigations.md#watcher-kaira-21-october-the-storm-before-the-boss-and-the-party-list-still-missing-23-october-02329)).

**The Hidden Cube radar in a window of its own.** The radar used to sit inside the meter overlay. It is now a small overlay window of its own, opened beside the meter overlay whenever the radar is on (with the overlay, and the moment the radar is turned on in Settings or by its hotkey) and closed when it is turned off, with its own opacity slider, **Lock** and **Hide**; Hide closes the radar's window alone, and **Open overlay** or turning the radar off and on brings it back. It remembers where you drag it, apart from the meter overlay's place. The Party-DPS overlay follows its setting the same way now, without reopening the overlay ([the app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#hidden-cube-radar)).

**New on the overlay clears its meter.** Pressing **New** on the meter overlay empties the overlay's rows, target and contribution at once, and keeps them empty until the next fight's first hit; before, the old numbers stayed until new damage arrived. The app keeps every fight as it did: New still starts a fresh encounter in the recording, and the Live Meter page shows the previous one until the next begins.

**Your party in the open world.** Outside a dungeon the game sends no party list, so an open-world party never reached the meter: a field boss showed you alone, your party members' damage was dropped as out of scope, and the log's party count read *1?*. The 21 October recording of Watcher Kaira, made in a party of four, gave the records an open-world party does send: every other member's status every two seconds or so (their character, class, level and legion) and the party HP feed, the HP records of the members in view. The meter now reads the party from them when no party list has come: a batch with an HP record for every member pairs each member with their character in the world, whose name the zone's records give; a member in view is a party member by the HP feed alone. Your party's count, classes and names show on the overlay and in the log as a dungeon party's do, and their damage is kept. A member never in view stays unnamed and the log marks the party as not fully resolved; a member whose status stops for thirty seconds has left. Replayed, that recording's log holds the party of four with their classes, where before it held the recording player alone ([findings](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/open-investigations.md#watcher-kaira-21-october-the-storm-before-the-boss-and-the-party-list-still-missing-23-october-02329)).

**Two notes folded away.** On the Live Meter page, **Capture diagnostics** (the capture counters, the TCP recording for diagnostics and the diagnostics export) and the line with the installed game version and capture context are collapsible sections, closed until you open them; the folded version line still names the installed version and the zone.

**The time of day on every date.** The community logs, Saved Logs, My uploads, Your characters, the review's upload and profile times, Saved Results, the news, the timers and the website's logs and leaderboard showed a date alone, or the clock in the computer's own style. Every date now reads `2026-10-23 15:04:05`: the date with the time of day on a 24-hour clock, in your computer's time zone (the timers keep their second stamp in the event's own zone).

**World names instead of server numbers.** A server showed as its number wherever a recording or a report carried only the ID: the review's player labels (`· 2102 (Zikel)` at best), the **All matching public attempts** table, Your characters, the Live Meter identity line and the field-boss lines. They all name the world now, Zikel rather than 2102, from the bundled official server list, and an ID the list does not know keeps its number. The website and the log server's log pages share the same list.

## Community presets with the skill levels gear and arcana give, arcana cards to +5, and the rolls to chase (0.2.328)

**Community presets reach the fifth effect and the third slot.** The common planner loadout the community comparison scores every build with carries no skill options, so no skill in a community preset ever passed level 14 (10 trained plus the Daevanion levels): the fifth supporting effect (level 16) and the third selection slot (level 20) were out of reach, and the presets undersold what a build can do. A real level-45 character has those levels from the skill options rolled on its gear and from its arcana cards. The anonymous point observation a collected or optimized level-45 character sends (**Settings → Share your build's point totals**, on by default) now carries them too: the skill names and levels from gear rolls and from arcana cards, nothing else. The log server keeps the highest total and the most on one skill per class and publishes them as the comparison's bonus allowance; the comparison search then places that many bonus levels on the skills whose levels gain most (reaching 16 and 20 where it pays) and solves the trained levels and Daevanion nodes around them, and the preset lists them under **Bonus levels to chase** in its Skills window, with the arcana cards whose option pools hold each skill. A personal build submitted as a community preset carries its own gear and arcana levels, cut to the allowance. The preset model is 0.3.12, so a server re-scores its presets; it needs server 0.2.120 to record the levels, and an older server's presets stay as they were ([the app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#contributing-a-class-build)).

**Arcana cards enhance to +5 in the build workspace.** The enhancement list of an arcana card in **Builds → Arcana cards** offered only +0, so a card's option budget stopped at its grade's base (four on a Unique) where a +5 holds nine. The catalog now lists every card at +0 to +5; each step adds one skill option, and the panel says how many the card holds at its level. The bundled catalog lists no stat change per step, so a card's stats stay those of +0.

**Gear & Advice names the rolls to chase.** The upgrade path's *reroll … toward good rolls* and the goal items' *good rolls* now say which: the stats of the item's roll pool worth the most to your damage, as many as the item rolls, on the step (*reroll Ring of X toward Critical Hit +30 – +50*), on the Next goal and Best in slot cards and in the copied text. A stat worth nothing to damage, such as HP, is never one to chase, so an item can list fewer rolls than it has.

## Your Odyle Energy on the overlay, and zone loads kept whole (0.2.327)

**Odyle Energy.** The overlay and the Live Meter page now show your Odyle Energy beside the game's Odyle Energy icon: the total you can spend, then its regular and bonus parts, such as *Odyle Energy 145 (40 + 105 bonus)*. It is the game's own count, sent when you enter the world, at every zone load and whenever it changes, so it follows the 15 the regular energy regains every three hours and what each claimed reward cube spends (80 in every claim recorded so far, from the regular energy first and then from the bonus). The 20 October recording confirmed the record the 19 October ones had hinted at: 145 at its start (40 + 105), 160 after the three-hourly 15, then 80 (0 + 80) after the cube claimed at the end of the run; the 19 October recordings' three characters read the same way, the Templar's 840 + 50 included. The line stays hidden until the game has sent a reading; a meter started inside a zone shows it at the next zone load or change. **Settings → Live meter overlay → Show your Odyle Energy** (on by default) hides it in both places.

**The bundle every zone load sends, kept whole.** Each zone load sends one compressed bundle of 13–18 KB over several network segments. The meter's framing gave up on any frame over 16 KB that had not fully arrived and searched for the next record inside it, which lost that bundle, misframed the one after it (the one with your counters and the zone's other records) and read a few hundred records that do not exist. A large frame that starts like a bundle is now awaited. In the two recordings replayed, every fight keeps its hits and damage; what changes is that the game's zone loads are noticed on time (the old framing noticed a dungeon's map up to 11 minutes late and missed one login and two entries altogether), a fight no longer begins with the open-world hits from before the dungeon's entry, and the trash killed after leaving a dungeon is filed under the open world ([findings](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/open-investigations.md#odyle-energy-and-the-bundle-every-zone-load-sends-21-october-0327)).

**The overlay comes back when it goes blank.** Reported after hours open: the overlay turned into a dark card-coloured rectangle with nothing in it. The pixels in the screenshot are the window's own background at the overlay's opacity: the browser control inside it (WebView2) had stopped drawing, which happens when its page's process dies or hangs, or when the control stops presenting after a graphics or display change, and nothing noticed. The overlay now checks its page every five seconds and heals it in steps: hide and show the control, reload the page, open it afresh, and at last restart the overlay process, which the app starts again. **Open overlay** while the overlay is already open reloads its page, so you can bring a blank one back by hand too. What was seen and done is written to `logs/overlay.log`, which the capture diagnostics ZIP includes; if an overlay still goes blank, export diagnostics afterwards and send the ZIP ([the app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#if-the-overlay-goes-blank)).

## An update that does not finish keeps the app you had (0.2.326)

**"Failed to load Python DLL" after an update.** The installer deleted the installed app's Python runtime folder (`_internal`) before copying the new one. When an update did not finish (cancelled, an error answered with Cancel, a file an antivirus held, or the computer turning off), Setup's rollback removed what it had copied but could not bring back what it had deleted. That left an `aion2calc.exe` that cannot start: *"Failed to load Python DLL ... `_internal\python312.dll`. LoadLibrary: The specified module could not be found."* The installer now sets the installed copy aside while it copies the new one, puts it back if the update does not finish, and deletes it only once the new copy is in place. A copy that is already broken is fixed by running this version's installer once from the Releases page; your data is kept ([installing](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/install.md#failed-to-load-python-dll)).

- Setup now writes a log of each run to `%TEMP%` (`Setup Log <date> #<n>.txt`).
- Every Windows build is installed, updated over itself and put through an update that fails at its last step, and the installed app must start after each.

## Rounded bars keep the skill breakdown readable (0.2.325)

**Rounded bar corners no longer clip a player's skill breakdown.** With *Rounded bar corners* on (Settings → Overlay layout, and the themes with rounded bars), clicking a player's bar on the live meter overlay opened their skill breakdown inside a capsule-shaped row whose curved sides cut off the skill names and numbers. Now only the bar is round: the open breakdown keeps the plain row's corners, and every skill reads in full.

## The Hidden Cube radar all the way round, taught by samples (0.2.324)

**A full circle.** The overlay's Hidden Cube radar now draws the whole circle around you, ahead of you at the top, with rings for *right here*, *close*, *nearby* and *far*, and its line names the direction: *ahead to your right*, *behind you to the left*.

**Ahead or behind, from the game's 3D audio.** A stereo mix alone cannot tell a cube ahead from one behind (one 30° to your right sounds like one 150° to your right), so until the radar knows, it draws two hollow blips, one in each place, and reads *to your right, ahead or behind*. The game's 3D audio dulls a sound behind you, and a new step teaches the radar how much: press **Ctrl+3** with your back to the cube, from where you took a sample facing it (**Ctrl+2**). It compares two-second runs of the jingle's low, middle and high notes and keeps what it learned only when it sorts the runs it did not learn from, 85 % on their own side; when your samples ahead and behind sound alike, the status line says so (turn the game's 3D audio on and learn both again a few steps from the cube). On a **surround output** (5.1 or 7.1, such as a virtual-surround headset) the radar records the output's own channels, and once the game has played the jingle on the rear ones, the speakers it plays on tell its direction all the way round, with no sample behind needed.

**Samples, kept and added to.** Each learn step now adds a sample instead of replacing what was learned:
- **Backgrounds in several places** (**Ctrl+1**): the radar takes their median off before it listens for the jingle, and asks more of each band the more that band varied in them.
- **The cube near and far** (**Ctrl+2**): beside it, a few steps away and as far off as you can still hear it. The faintest sample sets the radar's rim. A faint sample must be the same jingle (most of its peaks on the jingle's notes) and only the jingle's notes and bands are kept of it.
- **Sounds that are not a cube** (**Ctrl+4**), such as an Empyrean Trace feather or a voice: the radar stops taking that sound for a cube, by the notes or bands only it plays. A sound the radar cannot tell from the cube's is not kept, since it would hide the cube too.
- Settings → Overlay lists every sample with **Forget** beside it; **Forget every sample** clears them all.
- **Ctrl+3** and **Ctrl+4** join **Ctrl+1** and **Ctrl+2**, taken only while the radar is on; Settings → Hotkeys rebinds or clears them.

**The jingle's notes.** Beside its 40 bands, the radar now learns the jingle's notes, the peaks of the fine spectrum. A note stands out of the background far better than a band does: on synthetic sound the radar hears a cube about 6 dB fainter than by its bands alone, and another chime, or a feather a semitone off the cube's notes, no longer passes for one.

**Each step named by its key.** The radar's settings said "press 1" and "press 2" beside "Ctrl+1 (step 1)". Each step now names its key, the one Settings → Hotkeys gives it (its button only when it has none), and the notes say to turn the game's 3D audio on, and what the radar shows when stereo cannot tell ahead from behind.

- What 0.2.323 learned is kept: it becomes a background and a cube sample, heard by its bands until a new cube sample adds the notes.
- Still in memory only: the app keeps each sample's levels in 40 frequency bands and the jingle's peak frequencies; nothing is recorded or uploaded.

## Uploads public by default; solo fights listed as a party of one; your player from your own casts; a Hidden Cube radar; chain steps in the macro (0.2.323)

**Uploads are public by default.** Every install saved "unlisted" as its upload visibility on its first launch, so other players' fights reached the log server without ever showing in the community logs or counting in the rankings. Uploads now default to **public**: the Stop, quit, per-fight and before-delete uploads, the live rank refresh and the Upload button all use the visibility in **Settings → Log server**. An install that still had the old default is switched to public once, and the app says so when it opens; a visibility chosen after that, and **private**, are kept. Logs already on the server keep the visibility they were uploaded with.

**Solo fights list a party of one, not "1?".** The game sends no party list to a player outside a party (a two-hour recording had none until its party formed), so every solo fight was exported with an incomplete party list, and the community logs showed its party as "1?". Most of 20 October's logs were open-world, Nightmare and unverified fights, and none had a party size. A fight the recording player fought alone now has a party of one. Because the party list can also go unsent for minutes while in a party, "alone" means nobody else is in the fight: every actor that hit, healed or was hit is you, one of your pets or an NPC the game named, and no other player hit your enemies meanwhile. In the open world, another player on the same monster keeps the party unknown. The log server applies the same reading to solo fights in dungeons, Nightmare and Transcendence it already holds (log server 0.2.118).

**Party lists with an empty slot count as complete.** Some party lists leave a member's slot blank, all zeros, while the party forms or while that member is away. The decoder stopped one member short and called the list incomplete, which is where the "3?" and "4?" rows came from. In the two-hour recording, none of the 112 members left out of such a list fought before a later list named them again, so a list whose missing slots are all blank now counts as the whole party.

**Your player from your own casts.** The game sends a cast's end for your own presses and for NPCs, never for another player's (0 of 16,400 in a two-hour recording), so before your MP or a zone load names you, your casts do:
- **Auto attacks name you at once:** each class's left-click chain (the Templar's Vicious, Decisive and Desperate Strike, the Sorcerer's Burst, Flame Arrow and Pyroclasm, and so on). In the 19 October recordings all 1,849 of these cast-ends were the recording player's.
- **Other class skills** give a best guess after four casts. Replaying the recordings from 12 points each, with no spawn or pet records (an app started inside a zone), a pet whose owner link came before the start was guessed in 2 of 12 Templar starts with two casts, in 1 with three and in none with four. Four found the player within a second of three in every start.
- **Corrections:** your MP record, the zone load's own record, an auto attack or a lead of three casts replace a guess. The hits counted under a wrong guess move to the player found.
- **Nobody at the keys:** on Windows, while the game's window is in front, a cast that ends after 8 seconds with no keyboard or mouse input, and no mouse button held, is not yours: that actor goes on a "not my player" list. Your pets and damage over time are never listed. The app reads only when you last pressed anything, never which key, and stores nothing. If the list ever turns out to hold you (a gamepad's presses are not seen), the rule stops for the zone.

**Hidden Cube radar keys.** **Ctrl+1** learns the background and **Ctrl+2** the cube's sound, at once and without the 5-second countdown, so you can teach the radar without leaving the game. The keys are taken only while the radar is on, and you can rebind or clear them in Settings → Hotkeys.

**Larger text.** No text in the app or on the website is smaller than 16 px now, and the combat logs and their reviews are drawn at 125 % (the website's were at 150 %). The overlay keeps its own size setting.

**Odyle Energy's icon.** The dungeon Odyle Energy icon is shown wherever Odyle Energy is.

**Windows 11 Smart App Control.** It blocks the unsigned app outright ("could not verify its publisher"), with no Run anyway. Until the releases are signed, turn it off in **Windows Security → App & browser control → Smart App Control settings**; [installing](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/install.md#windows-11-smart-app-control) has the steps. The release workflow can now sign the app's files and the installer with an Azure Artifact Signing account once it is set up ([code signing](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/code-signing.md)).


**The overlay lists you again when the meter starts inside a zone.** The overlay could show every party member but you. The game names your character only when a zone loads. A meter started after that load (the app opened, or restarted to install an update, while you were already in the game, or Start pressed again after a Clear) learned your party from the party list and the players around you, but nothing named you until your next teleport or instance change. Replaying a two-hour recording from six points inside a zone, the meter went up to seven minutes without you, and up to 84 % of your hits went uncredited. The game also sends your MP, for your character only, every few seconds while it changes: all 1,854 MP records in two long recordings were the recording player's. The meter now takes you from it. In the same replays it found you 2.5 s after the start whenever you were fighting, as soon as it had found the game's connection, and credited all but one or two of your hits (1,407 of 1,409, 1,084 of 1,085, 255 of 255 and 1,628 of 1,629, against 449, 591, 41 and 1,275 before). A capture from 11 October that started inside a zone now finds its recorder after 3 s instead of 107. Your row reads **You** until the next zone load sends your name, and the game's own record still replaces it then. The same rule covers a restart in another zone (Stop, travel, Start): the meter carried the old zone's identity over, and now two MP records naming another character move it to them.

**Hidden Cube radar (Windows, off by default).** Settings → Overlay → **Hidden Cube radar** shows on the overlay which side a Hidden Cube is and how near, from the jingle it plays, the sound players listen for to find one. Teach it once: stand where no cube or Empyrean Trace feather can be heard and press **1. Learn the background**, then stand beside a cube while it jingles and press **2. Learn the cube's sound**. Each waits 5 seconds so you can switch back to the game, then listens for 4 or 6 seconds. The overlay then draws the half-circle ahead of you with the cube's blip on it: its side from the stereo balance, how near it is from its loudness, and whether it is getting closer. Put headphones on and, in the game's sound settings, mute the music, ambient, monster and your own character's sounds, keeping the effect volume up, as the cube guides advise.
- **What stereo cannot tell:** ahead from behind. A cube 30° to your right sounds like one 150° to your right. Turn towards the sound: if it moves to the middle the cube is ahead, if it moves further out it is behind.
- **Feathers sound alike:** an Empyrean Trace feather's jingle is nearly the cube's, so the radar hears feathers too.
- **Sensitivity** (1–10, 5 by default): higher hears a cube further away, lower keeps voice chat from setting it off. On synthetic jingles, voices, music, chimes and noise, the default heard a jingle 24 dB below the one it learned about half the time and no voice; from about 8 a voice in the jingle's range can match. Music does not hide the jingle; voice chat can.
- **Privacy:** the app reads what Windows plays (a loopback recording of the default output, through the `soundcard` package), in memory. It keeps only the learned sound's levels in 40 frequency bands (`hidden-cube-sound.json` in your data folder). Nothing is recorded or uploaded.
- A hotkey, **Turn the Hidden Cube radar on / off**, can be bound in Settings → Hotkeys.
- It is tuned on synthetic sound; please report how it hears the real jingle, and what sensitivity works.

**The Hidden Cube count is no longer needed.** The value-probe request for a Hidden Cube count is off the roadmap: the radar uses the cube's sound instead of a decoded record.

**Chain steps in the macro.** The Templar's macro listed **Punishing Strike** as a skill of its own, at level 1 with no icon and a hotbar key, and no such skill exists to bind. Punishing Strike is Pummel pressed again while Pummel's chain is open; the Gladiator's Smashing Blow (Rending Blow's chain) and the Cleric's Thunder and Lightning (Earth's Retribution's) work the same way. The macro page now shows each chain step with its parent's icon, level and hotbar key, says "Pummel's chain: press Pummel again while the chain is open", and gives it no hotbar slot of its own. The macro's copy text, the Markdown report and the build card say the same. The macro simulation now presses what the key would: a step for Pummel presses Punishing Strike while Pummel's chain is open, and a step for Punishing Strike (Pummel added again) presses Pummel while it is closed. Before, a step for the chain step pressed nothing until another step opened the chain. The planner also tries each layout without its chain steps. The bundled Templar build's macro now leaves its burst skills and Punishing Strike to manual keys (95.8 % of the ideal priority list; the one-button macro reaches 95.3 %). The Cleric's macro becomes one button with Bolt on its own key and Thunder and Lightning left to Earth's Retribution's key: 76.3 % of the ideal priority list, from 74.4 %. The Gladiator's recommended macro is unchanged.

**The Templar's MP, measured.** A level-27 Templar's recording (MP up to 1,911) gives the first Templar MP readings:
- Pummel and Punishing Strike each cost 120 MP (the readings fell 119 at each press).
- A basic-chain step restores 150 MP, as the Gladiators' measured step does; the kit had inferred it in 0.2.320.
- In combat MP regenerates 50 about every 7.5 s; out of combat 250 a second.

The kit charged Punishing Strike nothing; it now costs what Pummel costs. The kit also let Pummel repeat while its chain was open, which the game does not allow: its key presses Punishing Strike then. Once Punishing Strike cost MP, the optimizer dropped it for Pummels alone, a rotation no player can press. Pummel now waits for its chain, as the Cleric's Earth's Retribution has since 0.2.317, and so does the Gladiator's Rending Blow (its bundled build already pressed Smashing Blow after every Rending Blow, so it scores the same). Re-optimized under both rules, the bundled Templar build models 19,418 boss DPS (20,293 with the free Punishing Strike), 24.7 % over the typical top build's 15,572 (+20.1 % over 16,903 before); it presses Pummel and Punishing Strike in turn, and its share overlap with the Korean logs rises from 39 % to 43 %. The canonical preset model version moves to 0.3.11, so a log server re-seeds its comparison scopes under the new kit.

**What the 19 October recordings show** (raw TCP, three recordings; details in [open investigations](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/open-investigations.md#the-19-october-recordings-0323)):
- **Kibelisk teleports:** the two-hour recording loads a zone 33 times, 14 of them on the same map. Each load sent your character's record within 86 ms, and the meter identified you after every one. The identity loss reported after a Kibelisk teleport does not happen in it; the MP rule above covers a load the capture misses.
- **Odyle Energy:** the Templar recording's login record carries 840 with a bonus of 50, the values you noted. It is a lead: a second recording with a known value would confirm the field, and a live reading needs the record sent when the value changes (claiming a dungeon's Odyle Energy Cube, or using a recharge item). The app now bundles the game's Odyle Energy icon, to show beside the value once it is read.
- **Cooldowns:** each cast carries the cooldown after your cooldown reduction (a 10 s skill reads 9.25 s, a 5 s skill 4.6 s, and more where a specialization shortens it), as the overlay's cooldown strip assumes.
- **Break gauge:** maxima of 1,200 (the bosses of Krao Cave and of the 600092 dungeon here), 240 (Ultimate Berk) and 150 (the nightmare's bosses and a field boss). The gauge never reads 0: a broken boss's last reading is 0.7–5.0 % of its maximum, and it refills 5.5–7.8 s later. The log review counted a break from 5 % or less; it now counts one from 8 % or less, so the highest seen is not on the edge.
- **Buffs and debuffs:** every effect in the recordings has a name.
- **The client's direction is no longer read.** What the client sends is encrypted, yet fixed-port capture and replays parsed it like the server's records: a two-hour replay named six maps that do not exist. Only the round trip is read from it now. Automatic port detection, the default, already read only the server's direction.

The first recording holds eight seconds of HTTPS (a download) and no game traffic.

## Fix: optimizing a character below level 45 (0.2.322)

**Optimizing a character below level 45 no longer stops.** For a level-24 Templar with no stigma points, the optimizer stopped with "No feasible stigma allocation fits the reserved levels and budget". Before that, it spent a minute or more scoring the current build without printing anything, so the run looked stuck on "Genus Insight: 0 saved lines". The optimizer treated every character as level 45: four stigma slots, every skill trainable to level 10, every Daevanion board open and level-45 base stats. It now holds a character to what its level gives:
- **Stigma slots** open at levels 22, 27, 32 and 37. A slot is filled only if a stigma point is left for it, since a stigma costs a point at level 1. With no stigma points, the build has no stigmas.
- **Skill levels**: no skill is trained past what the character's level allows; Vicious Strike 10, for example, needs level 25.
- **Daevanion boards**: only the boards the level opens. Nezekan opens at level 12, Zikel at 20, Vaizel at 30 and Triniel at 40.
- **Skills not learned yet** are left out of the rotation, and the build uses its level's base stats.

That level-24 Templar's optimized build now spends all of its skill points within its level's limits and all of its Daevanion points on Nezekan and Zikel, with no stigma.

**Progress while the current build is scored and the report is written.** Both steps ran for a minute or more in the app without a new progress line. Each now says what it is doing.

**The typical top build is held to the same budgets.** The report's *Typical top build* took the top players' whole board on every board open to the character, so at level 24 it outscored the optimized build. It now keeps the nodes nearest each board's centre that fit the Daevanion budget. At the default 360 points, the Assassin's, Chanter's and Templar's typical boards drop the 5 to 7 points they had over the budget.

**Point totals and builds are shared only from level-45 characters.** The log server scores each class's community comparison at the highest point totals reported. The only Templar report came from that level-24 character, with no stigma points. The server then had no Templar build that fit those budgets, so it showed no Templar community preset. A character below level 45 no longer sends its totals or its build. The character page also no longer fills a lower character's budgets with the community's totals, which come from level-45 characters.

## Fix: the update prompt asks once, for the newest release (0.2.321)

**One update prompt per window, for the newest release.** The app asked once per version, so every release published while it ran asked again. A copy several versions behind could be walked through them one at a time: on 18 October three releases went out within 25 minutes. It now asks once per window, re-checking GitHub first, and names the newest release. A release published while the app is open only updates the **Version … available** chip. Installing has always fetched the release that is newest when you choose it, so a copy several versions behind goes straight to the newest, never the versions in between. Copies older than 0.2.321 keep asking once per version until they have updated once.

**A failed check is no longer "already up to date".** When GitHub cannot be reached as you choose **Install now** (no network, or rate-limited), the app now says so and asks you to try again in a minute.

## PvP fights typed and named by zone; the Templar checked against a guide and the recorded Templars (0.2.320)

**What kind of PvP a fight was.** The log server listed 39 logs as PvP on 19 October. 13 of them held PvP only inside dungeons and raids: hundreds of fragments of a second to a few seconds, which older clients produced when one hit was misread. Only your party is inside a dungeon, a raid, a transcendence or a nightmare instance, so a PvP flag there is now typed by the instance (with a stale open-world map id too). Those logs leave the PvP lists when the log server re-indexes them (log server 0.2.117). The other 26 are open-world PvP, which is now named by its zone: the Abyss, Altgard, Verteron. In Saved Logs and the community lists a PvP fight shows its zone instead of "Combat N", and the Difficulty column becomes **Type**: Open world, Arena, Battlefield or Other PvP. No arena or battlefield fight was uploaded. Arenas are recognised on the two maps identified so far, and no battlefield map is identified yet.

**Party members in PvP.** Outside a dungeon the meter keeps the players in the game's party list. No recording made in the Abyss has decoded that list, in PvP or PvE, across the 105 uploads checked; in Altgard it decodes. So an Abyss fight holds the recording player's own damage, and its party count is the players recorded. The Party column now marks such a count with **?**. The overlay cannot tell a solo player from an undecoded party, so it shows nothing. Finding which check the Abyss's party list fails needs a recording with **Record TCP payloads** on, made in a party in the Abyss, plus an arena and a battlefield match.

**The Templar checked against a guide and the recordings.** A Templar guide's specializations, stigmas and macro were compared with the bundled Templar build, which disagreed with most of them. Each difference was checked against the tooltips and the log server's uploads: 12 Templars' official profiles and 29 boss fights of 7 Templars with casts.
- **Taunt and Noble Armor**, the guide's two must-take stigmas, are modelled. From stigma level 5, Taunt's Shrink lowers the target's PvE Damage Tolerance by 10 % for 15 s. Noble Armor multiplies Insulting Roar (from level 10) and Fury (from 15) by 1.5. Before, the kit counted only Taunt's hit, and Noble Armor only raised HP; 9 of the 12 recorded Templars equip Noble Armor and 5 Taunt.
- **Fury's PvE Damage Boost on Block** counts in a boss fight at its recorded uptime: 30 % of the fight (33 % on the Templars, 29 % on the party members recording beside one). It never counts on a dummy, which never attacks.
- **Annihilate's "+100% damage to targets with Incapacitated Immunity"** applies to a dungeon boss. A plain recorded Annihilate hit on a boss equals 14–19 plain Pummel strikes in 12 of 18 Templar boss fights, and 8–10 in 4: twice as much for most Templars.
- **Punishment's damage over time** (its second specialization) is modelled from its recorded ticks: 6 a press, 0.5 s apart, each 0.076 of the press's plain hit, never critical. It adds 29 % to Punishment's damage.
- **Shield Rush only after a dodge**, as its tooltip says: the recorded Templars press it 0.93 times a minute, and the model pressed it 6.3 times.
- **A woven Vicious Strike** carries Vicious Strike's +50 % Multi-Hit and −2 s Warding Strike cooldown, and Pummel's "−1s [Punishment] cooldown on hit" now applies. The kit described both and applied neither.
- **MP.** The model's Templar ran out of MP: its lowest reading in a boss fight was 95. So the optimizer took Vicious Strike's +20 % MP restored and Shield Smite's free cast, and pressed no Warding Strike (200 MP). The guide takes neither specialization and presses Warding Strike. No Templar has made a recording, so no Templar MP readings exist. The Templar and the Gladiator share the same MP layout: a basic step whose tooltip restores 100 MP, the same MP specializations and the same Daevanion MP nodes. The recording Gladiators' readings show 150 MP a step, so the Templar's step now restores 150 too, an inference until a Templar records.

The bundled Templar build is re-optimized: 20,293 modeled boss DPS (14,785 before; the old build comes to 14,749 under the new kit). It takes Taunt and Noble Armor and presses Warding Strike. Its Pummel, Judgment, Punishment and Annihilate specializations match the guide's (3,4 / 3,4 / 2,3 / 3,4), and so does Warding Strike's first. The four damage passives match too: Fury, Insulting Roar, Punishing Benediction and Impact Hit. Vicious Strike and Shield Smite still take an MP specialization, because the model presses its main skills 1.6 to 3.7 times as often as the recorded Templars do. Executing Blade (1 of the 12 recorded Templars equips it) and Comrade in Arms at level 1 fill the other two stigma slots; Doom Shield, Shield of Protection or Battlefield Banner in their place cost 0.3–1.3 % of modeled DPS. Banner's own "Attack proportional to Defense" gives no number, so it is left out. With Judgment at level 16 and its "Remove cooldown" specialization, pressed first as in the guide's macro, the model puts 34.5 % of the damage on Judgment; the guide says 35–40 %. At level 20 with all three specializations it puts 44.7 %, against 42 % in the KR logs.

The preset model version moves to 0.3.10, so the log server re-scores the community presets under the new model.

## The Gladiator and the Chanter measured from recorded fights; the buff estimate checked against the uploaders' own builds (0.2.319)

**The Gladiator and Chanter kits are measured from the log server's uploads.** 45 boss fights of 7 Gladiators and 175 of 14 Chanters, with the MP readings of the two of each who made a recording, set the kits' chain skills, specializations and MP:

- **Gladiator.** Upward Strike follows about 90 % of Overhead Slams once its chain is taken (half before), and lands 1.08 times an Overhead Slam press (2.09 before: an earlier parse counted only one of the two damage records an Overhead Slam lands). Overhead Slam's "Critical Hit on hit" makes Upward Strike a certain crit too. Ruinous Blow lands its tooltip once a press (three strikes before), and its "+30% Skill Critical Hit" is no longer a certain crit. Destructive Impulse never landed on a boss, so the model stops counting it. Rage Burst and the basic chain deal what the recordings show: a quarter and two thirds of their tooltips. Smashing Blow costs the MP Rending Blow costs, and Overhead Slam and Upward Strike restore 50 MP each.
- **Chanter.** Incandescent Blow has no cooldown: its MP limits it. Bursting Blow is its own chain and follows 90 % of presses for every Chanter, at the same MP cost (before, every second press and only with a specialization). Piercing Strike follows 92 % of Dark Crushes. Dark Crush's "Critical Hit on hit" makes Piercing Strike a certain crit too, "Removes [Dark Crush] cooldown" lets it be pressed back to back in a window, and Marchutan's Wrath opens one. Wind's Promise procs at the hit's own crit chance (a 60 % crit rate was assumed), Raging Spell lands about twice a minute on a boss, and Recuperation's heals take their recorded share of a boss fight. Undefeated Mantra is an aura that stays on once pressed: the model re-pressed it every few seconds, a tenth of the fight.

The bundled Gladiator and Chanter builds are re-optimized: 13,063 and 20,469 modeled boss DPS (19,473 and 11,872 before). The model still presses more often than any player: every class spends 28–43 % of a recorded boss fight pressing nothing. The Chanter's number rises most because its model never stops: it presses Incandescent Blow 40 times a minute where the recorded Chanters press it 13, and over the 180-second fight its starting MP pays for the difference. The preset model version moves to 0.3.9, so the log server re-scores the community presets under the new model.

**The buff contribution estimate: the boost bucket ruled out, and a fairer check.** Each uploader's own damage boosts, computed from the official profile in the upload, move the aura estimate by under half a point (+20.6 % to +20.2 %), so they were not why the auras measured less than estimated. The check now compares a player's hits with one skill on one target, since a boss and its adds take different damage. Over 100 logs Undefeated Mantra measures +20.6 % against +21.7 % estimated. The block buff (+7.3 % against +12.6 %) and Light of Protection (too few hits without it) do not agree yet, so the *Buff contribution* tab stays an estimate and rankings keep using recorded damage only. A passive's effect id names the skill, not its level, so Fury, Experienced Counterstrike and Earth's Promise take their level from the caster's profile, else the typical one.

## Fix: TCP recording follows every Start; Abyss field bosses count as open-world kills (0.2.318)

**Record TCP payloads now applies however the capture starts.** The checkbox reached only the Live Meter page's own Start button. The meter's automatic start at launch, the overlay's Start button and the Start/Stop hotkey all started a capture without raw TCP recording, ticked or not. The box was also forgotten on restart, and greyed out while the meter ran, which it does from launch by default. Two diagnostic ZIPs supplied on 18 October show it: both captures ran with recording off, and their `tcp-payloads.jsonl` is empty.

Record TCP payloads is now a saved setting. While it is ticked, every capture records raw TCP, however it was started. Ticking it during a capture starts recording at once; unticking it stops, and what was recorded stays in the ZIP that Stop saves. It stays off by default and is left out of settings backups. A ZIP saved with it off now says where to turn it on.

**Abyss field-boss kills reach the kill feed.** The open-world maps come from the game's map table, which leaves out the Abyss. So every fight on the Abyss's map 20 counted as unverified PvE or other PvP, and a field-boss kill there never reached the kill feed: no Abyss boss timer could run on the overlay or the Timers page. An 18 October recording fought the community list's two Chaotic Lower Reshanta bosses on map 20 (Watcher Kaira, killed, and Argo, the Spirit King), outside any instance and among players of both factions. Map 20 now counts as open world. Saved Logs also groups "Argo, the Spirit King" as a field boss: the reference spells it without the comma.

**A hit taken from the other kind of foe no longer starts a new encounter.** In the Abyss, enemy players and monsters struck the recording player in turn as they died. Each hit from the other kind started a segment: ten in a third of a second, then the boss fight as an eleventh. Now only your own side's hits decide whether a fight is PvP or PvE. A hit you take joins the current encounter, and the hits taken before your own first one belong to that fight. Turning on a player yourself still starts a PvP encounter.

**Identity held through every zone reset.** The same recording spans 41 identity epochs in two and a half hours, each opened by a zone reset, many on one map (same-map teleports such as Kibelisk's). The recording player stayed identified in every one, and none of its damage fell to an unnamed actor. Which packet re-identified it still needs a capture with raw TCP recording on.

## A Cleric's heals in its boss damage; the Templar's chain step measured; field-boss and combat-assist hotkeys (0.2.317)

**The Cleric's modelled boss damage now includes its heals.** Until now the optimizer's Cleric never healed, so its boss DPS was a ceiling. The log server's uploads hold 61 boss fights of 14 Clerics. They press a heal 4.6 times a minute, about 0.45 seconds a press, as often inside Earth Punishment's windows as outside them. In a boss fight that time is now spread over the Cleric's other presses (3.4 % of the fight). On a training dummy nothing deals damage, so there the Cleric still never heals. The bundled Cleric build is re-optimized at 15,937 modeled boss DPS; the old one comes to 15,671 with heals (16,342 without).

**Earth's Retribution is never pressed twice in a row.** After Earth's Retribution the basic chain moves on to Thunder and Lightning for about three seconds: in the uploads Earth's Retribution never followed itself (880 presses). The model allowed it, and a build re-optimized with Earth's Retribution's Bolt cooldown specialization left Thunder and Lightning out. Earth's Retribution now waits until Thunder and Lightning is pressed or the chain ends.

**Why recorded Clerics deal less than the model.** They fit about a third as many Condemnations into each Earth Punishment window, because they press Judgment Thunder there as well, though Condemnation deals more a press there and is quicker. Every class also spends 28–43 % of a recorded boss fight pressing nothing, and dodges; the model leaves both out for every class.

**The Templar's basic chain pressed on its own is measured.** Six Templars in the uploads pressed it on its own for 26 steps, 0.45 seconds a step, replacing the 0.55-second estimate. The bundled Templar build never presses it on its own and is unchanged. The MP the chain's steps restore is still unmeasured: no upload was recorded by a Templar.

The preset model version moves to 0.3.8, so the log server re-scores the community presets under the new model.

**Two new hotkeys** (Settings → Hotkeys):
- **Show / hide field-boss timers on the overlay.** It flips a new setting, *Include observed field-boss timers in the event strip* (Settings → Overlay, on by default). Turned off, the strip keeps the scheduled rift, Shugo and battlefield events, and the Timers page keeps the kills.
- **Show / hide combat assist.** It hides the skill-cooldown strip and the break-gauge bar together, then brings back the ones it hid, or both.

An Abyss artifact status is not available yet: no record of it is decoded.

**The buff contribution estimate stays an estimate.** Re-checked against 25 uploaded fights, the PvE Damage Boost auras measured +5.6 % against the estimated +16.2 %, and boss hits alone the same. The *Buff contribution* tab keeps saying it is an estimate, and rankings keep using recorded damage only.

## Fix: every party member is recorded in a dungeon; run-speed standings of a party from several worlds (0.2.316)

**Every party member's damage is recorded inside a dungeon.** A party capture keeps only the effects of party members, and the party comes from the game's party list. When that list decoded short, the meter dropped everyone it missed: from the overlay and from the saved and uploaded log. In a reported Krao Cave run the list held one other member of five, not even the recording player. The overlay showed two players, and the log kept under a third of each boss's damage.

Inside a dungeon, transcendence, nightmare, ascension trial or raid only the party is present. So every named player using a class skill there now counts as the party, whatever the party list says, and each is listed in the fights they took part in. In the open world the party list alone still decides, so other players at a world boss stay out.

**The party list is read past a member it cannot fully decode.** A member whose record has an unexpected layout is still listed by name, class and level, and the decoder steps over gaps and empty slots instead of stopping there. Every party list in the recorded diagnostic captures reads as before.

**Run-speed standings say why a scope is missing.** The log review's run-speed table showed "Not a timed run" for any scope without a ranking. That included the Server scope of a complete run whose party came from several worlds, which is most matchmade parties. A timed run's missing scope now says which and why. Log server 0.2.113 ranks such a party on the recording player's world, and the standing names it.

Logs already recorded with a short party list stay as they are: the dropped damage was never stored.

## The Templar measured from recorded fights; recordings stitch across a restart; appeals against moderation (0.2.315)

**The Templar is modelled from five recorded Templars.** Uploads from meter 0.2.306 or later carry every party member's casts, and the log server now holds five Templars' fights (2,935 presses, 25 boss fights). They showed what the Templar kit got wrong:
- **The basic-attack chain is woven, a step at a time.** Vicious Strike, Decisive Strike and Desperate Strike come between other skills. The kit dealt all three steps in one 0.8-second action, which outdamaged every other skill, so the optimizer's Templar pressed nothing else and never used Judgment.
- **Pummel lands three strikes, and Punishing Strike was missing.** Punishing Strike, Pummel's follow-up press, is 14 % of the recorded Templars' damage and 21 % of the KR logs'. It now follows Pummel at its measured strength, and Pummel costs its MP.
- **Doom Shield opens Judgment and knocks the target down**, as its tooltip says. Each skill's Judgment window now comes from its tooltip.
- **Action times are measured** for every skill pressed often enough, including Punishment's full charge (about a second before the release).
- **Vicious Strike's "−2s [Warding Strike] cooldown"** was attached to its second specialization instead of its fourth.

The simulated Templar's damage shares now overlap the KR logs' about three times as much (fidelity 0.18 → 0.54), and the recorded boss fights' too (0.17 → 0.54). The bundled Templar build is re-optimized at 14,785 modeled boss DPS; the old one comes to 8,386 under the corrected kit. Saved priority lists from before Punishing Strike get it when they are replayed. The preset model version moves to 0.3.7, so the log server re-scores the community presets under the new kit.

**Pressing Start again after Stop continues the recording in a new part.** Stop saves the recording's part as finished, and the automatic upload sends it. Recording more into that part left the server's copy short for good: the fights after the restart never reached the server, and the next part could not be stitched to it. A restart now begins the next part, linked to the stopped one.

**An upload keeps its recording key when the server is slow to answer.** Before each upload the app asks the server what it supports. When that request timed out but the upload went through, a recording still in progress was sent without its recording key. The server then kept it as a second copy beside the recording's final upload, and the next part's run could not be stitched. The app now uses what the server said last time, and log server 0.2.112 stitches past a copy stored that way.

**Appeal a moderator's decision.** An upload a moderator has put on hold shows **Appeal this hold** under *My uploads*, and a character claim a moderator has revoked shows **Appeal the revocation** under *Your characters*. Each decision can be appealed once, with the upload's or the claim's own credential, and the decision and the moderator's note appear in the same place. A revoked claim's recordings can no longer claim the character again; newer recordings still can. Appeals need log server 0.2.112.

**The buff contribution estimate stays an estimate.** Checked against 14 uploaded fights, the PvE Damage Boost auras measured +8.9 % against the estimated +16.5 %. The *Buff contribution* tab keeps saying it is an estimate, and rankings keep using recorded damage only.

## Boss kills reach the server when a recording starts a new part; no false "partial capture" after a final boss (0.2.314)

**The part holding a boss kill is uploaded right after the kill.** A long recording is saved in parts, and a new part waits while you are in combat. The final boss's death ends the run, which lets a waiting new part start right away. The upload that the kill triggers then sent only the new part: a few seconds after the kill, with no damage. The part holding the kill stayed off the server until you pressed Stop or quit. The reported case was Ultimate Berk in Krao Cave. Part 4 went up as a 9-second log with no damage, while the kill in Part 3 waited. Now the upload after a kill first sends the finished part, and sends the new part only once your party has dealt damage in it.

**A dead boss's lingering damage no longer starts a run.** After the final boss died, its damage-over-time effect kept ticking on a party member. The meter took that as new combat and started a run whose dungeon entry it never saw, which is what "partial capture" means. A hit from an enemy that is already dead no longer starts a run, just as a hit on its corpse did not. A new fight, or entering a zone, still starts the next run.

**Upload titles show "·" again.** The live recording's upload title had a garbled separator ("Live combat session e7d4290f Â· Part 4"). It now reads "· Part 4", like a finished part's title.

## Fix: the Daevanion solve starts from the build the optimizer has, and the log says when it was cut short (0.2.313)

**A busy machine matters far less to the Daevanion board you get.** 0.2.311 spends the points a stopped solve leaves unused. But each solve still started from nothing, so on a busy or slow machine it still stopped at its two-minute limit with a poor board to repair: the Spiritmaster's two solves spent only 195 and 177 of 360 points, and the second was worth less than the board it started from. Now:
- **the solver starts from the allocation the optimizer already has, completed first.** Its unspent points go to the best connected nodes, as in 0.2.311, and the skill points are then retrained for that board, until neither adds value. The result is never worth less to the solver than that start, so an iteration can no longer give back the previous one's board. From a complete start the solver can also rule out far more, and often proves the best allocation well inside the limit;
- **points that nothing of modeled value can use go on nodes with no modeled DPS effect** (defensive stats in PvE), as left-over skill points already did, so the whole board is spent;
- **the log says when a solve stopped at its time limit**, with the remaining gap to the solver's bound on the best allocation ("time limit, gap 0.05%"). Before, it said "Optimal", which is how PuLP reports any solve that stopped with a solution.

**Checked on a four-core machine** against 0.2.311 under the same load: `compare --iterations 2` for the Spiritmaster, Sorcerer and Gladiator, all three running at once. Both versions spend all 360 points on every board. The final builds land within 2% of each other:

| Class | 0.2.311 | 0.2.313 | Run time, 0.2.311 → 0.2.313 |
|---|---:|---:|---:|
| Spiritmaster | 16,032 | 16,007 | 668 s → 650 s |
| Sorcerer | 21,507 | 21,096 | 1,039 s → 914 s |
| Gladiator | 19,435 | 19,427 | 473 s → 286 s |

The final builds are no stronger: the later steps of the search follow from each board, and small changes in the search move a final build this much. The runs finish sooner because more solves prove the best allocation before the limit; the Gladiator's two took 5 s and 0.2 s instead of 94 s and 120 s. Every iteration now returns a board worth at least as much to the solver as the one it started from. Under 0.2.311, the Gladiator's second iteration produced a worse build, which had to be thrown away.
## Settings import with class colours, and summons on the overlay's target panel (0.2.312)

**Settings import works when class colours are set.** Settings → Class colors saves a "Use class colors" switch with one colour per class, but the import check expected only a list of colours. Any backup made after a class colour was changed failed to import with "combat_colors must map class names to six-digit hex colors". **Save current look as…** failed with the same error, because an overlay look preset carries the class colours. Both now accept what the app saves, and the app checks class colours when it stores them, so what it saves always imports. A backup that failed before imports as it is.

**The target panel counts summons for their owner.** The DPS beside each player in the current target's panel (*Name 12.3k/s*) left out their summons, which the meter rows fold into their owner by default. A Spiritmaster's number was missing their spirits, and each spirit was listed as a "Player #12345" of its own. A player who died and came back under a new character ID was split the same way. Both now count for the player, as in the rows.

**Why the target panel's DPS differs from the row.** The panel's number is a player's damage to the current target alone, over the target's fight clock: from the party's first hit on it to the last, untargetable stretches included, as other meters time a boss fight. The row counts their damage to every enemy in the encounter over the active clock, the seconds in which the party dealt damage. Adds and cleave raise the row, and time when nobody could hit the target lowers the panel's number ([app guide](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/app.md#overlay)).

## Bundled builds regenerated under the current model (0.2.311)

**The bundled optimized builds are re-optimized.** The builds behind the planner, the log review's comparison with the optimum, the Advice page and the server's canonical presets were made before the measured kit timings (0.2.307), the hit positions (0.2.308) and the kit gaps closed in 0.2.309 and 0.2.310. They were replayed under the current model, but they were no longer what the optimizer finds: the Templar's fell below its own typical build. The seven classes other than the Cleric (re-optimized in 0.2.310) are now re-optimized with the comparison settings (203 skill points, 30 stigma points, 360 Daevanion points, the class's median global loadout, 2 optimizer iterations). Modeled boss DPS:

| Class | Old build, replayed | New build | Typical build |
|---|---:|---:|---:|
| Sorcerer | 19,602 | 21,507 | 18,873 |
| Gladiator | 17,389 | 19,473 | 16,679 |
| Spiritmaster | 14,325 | 16,032 | 14,781 |
| Templar | 10,968 | 15,700 | 14,309 |
| Ranger | 10,095 | 12,175 | 10,701 |
| Chanter | 9,424 | 11,872 | 10,760 |
| Assassin | 6,741 | 9,346 | 8,009 |
| Cleric | 16,342 | 16,342 (re-optimized in 0.2.310) | 12,411 |

Log reviews now compare your skill shares and casts with these builds. The class comparison (`results/compare`) lists all eight classes again from one set of settings. It says that the Cleric's number is a ceiling for a Cleric that never heals. The Templar's simulated damage shares stay furthest from the Korean dummy logs (12% overlap), so treat its build with the most caution ([methodology](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/methodology.md#bundled-builds-regenerated-02311)).

**The optimizer no longer leaves Daevanion points unspent.** The solver that buys Daevanion nodes and skill points stops after 120 seconds and keeps the best board it has found. For the Spiritmaster that board spent only 195 of 360 points, even with the machine to itself, so its optimized build fell below the class's typical build. Points a stopped solve leaves unused now go to the best connected nodes: stat nodes by their stat value, skill-level nodes by what the next skill level adds. A board that already spends its points does not change.

**Overlay: the count of other enemies sits next to the target.** When several enemies are hit at once, the "+N (names)" after the current target was pushed to the far edge beside its HP. It squeezed the target's name down to a few letters, or wrapped onto a line of its own. It now follows the target's name on the same line. The other enemies' names give way first, then the target's name, and the count is never cut.

**The Sorcerer example is regenerated.** The planner and the log review use `results/sorcerer_l45` for the Sorcerer ahead of the class comparison. It dated from 4 October and is re-optimized too (21,722 boss DPS, 3 iterations), with its 383-skill-point and first-month upgrade-gear variants and the example page.

**PvP examples.** Re-scored under the current model, seven of the eight bundled PvP examples score exactly as when they were made; the PvP model has not changed for them. The Assassin's old allocation now scores 8,249 (it was 7,946). A fresh search finds 8,809, which replaces it.

**Community presets are re-seeded.** The preset model version moves to 0.3.6. The evaluator does not change, but a server keeps a comparison scope's winner until the scope changes. The new scope makes it re-seed from the stored winners and the regenerated builds.

## The Cleric's Condemnation build, World PvP optimization and Genus roll suggestions in optimizer results (0.2.310)

**The Cleric's suggestions follow the guides and the logs.** Online Cleric guides (KR Inven, GamesFuze, GAMES.GG, Mobalytics) build the class around Condemnation: Earth Punishment's first specialization makes every Condemnation on its target a critical hit, and Condemnation's level-12 specialization resets its cooldown on a critical hit, so it is pressed back to back while Earth Punishment lasts. The archived server logs agree: 92% of Condemnations within 2 seconds of an Earth Punishment tick crit, against 21% otherwise, and five of the 13 Clerics there (and the recorded Cleric) play that build, while the other eight lean on Judgment Thunder, the build the KR guide calls weaker. The Cleric kit now models Earth Punishment in full, Chain of Torment's PvE Damage Tolerance reduction, Divine Aura's measured ticks, the damage specializations of Condemnation, Bolt and Debilitating Mark, Prayer of Amplification's specializations, and Light of Protection as an aura left on. The optimizer now suggests the guides' stigmas and specializations, and the bundled Cleric build reaches 16,342 boss DPS (Condemnation 47% of it). That is a ceiling for a Cleric doing nothing but damage; recorded Clerics heal and fit about a third as many Condemnations into each window ([methodology](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/methodology.md#the-clerics-condemnation-build-02310)).

**World PvP optimization (experimental).** A new mode, **Optimize World PvP**, for large fights:
- area skills land on every enemy they reach (three by default), so builds lean on them;
- for part of the fight no enemy is in melee reach, so melee classes keep their gap closers and ranged skills;
- hard crowd control (Stun, Knockdown, Airborne, Fear, Sleep, Frost) takes away the attackers' time;
- the score weighs damage by the share of the fight you survive, from HP, Defense, Critical Hit Resist and Damage Tolerance, so the optimizer buys HP and Defense nodes; melee classes draw more attackers and value survival most.

The Gladiator's World PvP build takes Assault Strike, Fracturing Rush, Wrath Wave and Blade Toss, Knockdown specializations and every HP node; the Sorcerer's leans on its area skills. Every assumption is listed with the result ([methodology](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/methodology.md#world-pvp-02310)).

**Genus suggestions in optimizer results.** The Pet Genus Insight window of an optimizer result now lists what each slot can roll and what to roll for, scored on the optimized build like the Advice page, with nothing recorded and in PvP too.

**Character imports keep survival stats.** HP, Defense, Critical Hit Resist, Damage Tolerance and the Constitution, Life and Dexterity points from the official profile are read (only World PvP scores them).

## Spiritmaster summons, Smashing Blow, the Cleric's Thunder and Lightning and woven basic attacks in the damage model (0.2.309)

**The Spiritmaster presses its summons, Dimensional Control and Elemental Fusion.** The kit used to keep one Water Spirit out and fire Dimensional Control and Elemental Fusion on their own, so the time real players spend on those presses (about a quarter of their active time) went to Combustion: the simulation cast it twice as often as recorded players. Now:
- the four summons are pressed on cooldown, and each Spirit uses its skill on arrival; the Fire and Earth Spirits keep using it, as often as recorded Spiritmasters' Spirits do;
- every Spirit skill opens Dimensional Control for about a second and adds an element, and four elements open Elemental Fusion; both are presses, with their "Extra damage after 3s" specializations;
- the Ancient Spirit attacks through its 30 seconds with its skill every seventh attack, and Spirit's Descent is modeled;
- the caster's procs (Corrode, Consecutive Countercurrent) no longer fire on the Spirits' hits.

The simulated damage now matches the recorded Spiritmasters' fights far better: overlap 0.44 → 0.73, KR fidelity 0.41 → 0.75. Boss DPS rises from 12,977 to 14,325. Saved builds from older versions get the new presses added when replayed, so they keep their Spirits.

**Smashing Blow only after Rending Blow.** Recorded Gladiators press Smashing Blow after 85–94% of their Rending Blows and almost never without one, so it now needs Rending Blow first. The basic-attack chain pressed on its own (Keen Strike → Rupture Strike → Wrathful Strike) is the filler, and Keen Strike's specializations count on its own step only. The bundled Gladiator build loses 20% boss DPS (21,640 → 17,389): its "−1s Ruinous Blow cooldown" Keen Strike specialization had counted on every basic press, casting Ruinous Blow 4 times a minute where recorded Gladiators manage 2.2–2.6 (now 2.3). Overlap with recorded Gladiators rises 0.30 → 0.45, KR fidelity 0.35 → 0.46.

**The Cleric's Thunder and Lightning.** The second step of the Cleric's basic chain, pressed after almost every Earth's Retribution, is modeled at its recorded size. So are Condemnation's cooldown reset on a critical hit and Multi-Hit, and Chain of Torment's longer and faster damage over time; every top KR Cleric takes them.

**Woven basic attacks deal damage.** Most classes tap 20–30 basic-attack steps a minute between skills. Their time was already in the measured skill timings; now their damage and MP are too, at each class's recorded rate after each skill (most after Rending Blow, Combustion, Incandescent Blow, Ice Chain, Tempest Shot and Savage Roar). The Cleric hardly weaves, and there is too little Templar data, so neither changes.

**Checked against the recorded fights and left as it is.** The recorded Cleric and the KR logs never press Judgment Thunder, but all 13 Clerics whose damage the archived sharing-server logs hold do: with Divine Punishment it is 27% of their damage (19–45% each), close to the model's 30%, so the model keeps it. Five of the 13 also lean on Condemnation as the recorded Cleric does (23–38% of their damage, critting 65–88% of the time), a crit rate the median loadout does not reach ([open investigations](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/open-investigations.md#kit-gaps-from-the-recorded-casts-pets-and-mp-18-october)).

Community build presets are scored again under the updated model once the sharing server runs this version.

## Front and back hits in the boss model: Back Attack and the positional Genus lines now count (0.2.308)

**The boss model now knows where your hits land.** Until now the boss scenario counted every hit as coming from the front. Front Attack lines counted on every hit and Back Attack lines on none; the Back Attack stat never even reached the damage formula. Now each class's direct hits land from the front, from behind and from the side in the shares recorded on bosses. The shares come from 54 characters' boss hits in shared logs and diagnostic captures:

| Class | From the front | From behind |
| --- | ---: | ---: |
| Assassin | 12% | 70% |
| Chanter | 22% | 55% |
| Cleric | 27% | 24% |
| Gladiator | 31% | 51% |
| Ranger | 34% | 35% |
| Sorcerer | 43% | 30% |
| Spiritmaster | 29% | 34% |
| Templar | 48% | 31% |

- Each of these counts only on hits from its own side: Front and Back Attack (flat damage), Front and Back Attack Damage Boost, and the newly modeled **Front and Back Attack Critical Hit**.
- Hits from behind are never parried: none of 6,573 recorded boss hits from behind was.
- The training dummy still takes every hit from the front.

**What it changes.**
- *Boss DPS:* the Gladiator loses 3.7% and the Templar 2.1%, because their Front Attack Damage Boost passives now count only on hits from the front. The other classes don't move.
- *Genus roll targets:*
  - Back Attack lines now have a value: 0.11–0.29% in slots 1 and 5, against 0.36–0.86% for PvE Attack.
  - In slot 4, Front and Back Attack Damage Boost fall well behind PvE Damage Boost for every class (0.3–1.5% against 2.5–3.4%).
  - Back Attack Critical Hit comes close to Critical Hit only for the Assassin.
- *Stat priorities* now list Front Attack and Back Attack.
- *Community build presets* are scored again under the updated model, including 0.2.307's measured skill timings, once the sharing server runs this version.

**Checked against the recorded fights and left as they are.**
- *The crit curve.* For all 35 players checked, recorded boss crit is higher than the curve gives at their profile's Critical Hit. Either about 200 Critical Hit that the official profile does not show (Genus Insight, Pantheon) or a flatter curve would explain it, and the data cannot tell which. Learning from your own fights still shifts the curve for your class.
- *Max Attack.* What it raises is unverified. As the top of the weapon roll it would be a poor line (0.32–0.35% for +15); as flat Attack, a good one (0.58–0.65%).
- *Power Shard Damage Bonus.* Power Shards are not simulated, and no recorded hit carried the power-shard flag.
- *PvE Accuracy and Accuracy Bonus.* How Accuracy lowers parries and misses is not known.

The planner now lists these lines with the reason they are not scored, instead of "defensive or situational". The [open investigations](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/open-investigations.md#hit-positions-crit-and-the-remaining-genus-lines-17-october) have the numbers.

## Buff-adjusted DPS and rDPS, your MP, effective healing and boss casts in log reviews; skill timings measured from real casts (0.2.307)

**An estimated buff contribution in log reviews: buff-adjusted DPS and rDPS.** A new **Buff contribution** tab under *Casts, buffs and break gauge* shows how much of each player's damage came from other players' damage buffs and debuffs, and how much their own buffs added to others. *Buff-adjusted DPS* takes out what others gave; *rDPS* also credits what the player gave, so the party's total stays the same.
- Credited: the PvE Damage Boost auras (Undefeated Mantra, Light of Protection), the party PvE Damage Boost on block (Fury, Experienced Counterstrike) and the enemy PvE Damage Tolerance cuts (Chain of Torment, Earth's Promise). Defense cuts and Combat Speed buffs are not, because their effect needs values the log does not carry.
- A buff's size comes from its caster's skill level: the uploaded official profile, else the effect record, else the typical top player's.
- It is an estimate and is **not used for rankings or parses**. Each fight shows a check against its own hits, and `python -m aion2calc calibrate --buffs <logs or folders>` pools that check across logs. In the first fights the block buffs agree with the estimate (+6.7% measured, +8.5% estimated); the auras do not yet.

**Your MP in log reviews.** The game sends the recording player's MP, and no one else's. The *Rotation* tab now shows where it started and ended, its lowest, MP spent and restored, and the time spent below a fifth of the maximum. Each MP-costing cast lowers it by the skill's listed cost (Combustion 120, Curse 80, Summon: Fire Spirit 150), and your own record on entering a zone gives your maximum MP and HP.

**Boss casts.** A new **Boss casts** tab lists what each boss cast, how often, when, and at whom (Nazmun's Ultra Laser, Trap Install and Reaction Speed Test, for example). Quick repeats of a channelled skill are one row. Most boss skills have no name in the bundled tables yet and show their ID.

**Effective healing and overheal.** *Encounter insights* now show, per healer, how much of their instant healing on players was effective and how much was overheal, from the party HP feed: a heal restores at most the HP its target is missing. Heals over time are recorded once with their whole amount while HP rises tick by tick, and some shields are reported as healing, so both are listed apart and not measured.

These three need recordings made with 0.2.307 or later, and a shared log shows them once its sharing server is updated. Interrupts, misses, shield absorption and mitigation are still not decoded; the open investigations say why.

**The optimizer's skill timings are measured from real casts.** A kit's `TIMING` says how long each skill takes before the next one can be pressed. Until now these were estimates. They are now taken from the recorded casts of 26 players in the supplied captures, wherever a skill was pressed often enough (15 times by two or more players, or 20 times where one player made nearly all of a class's presses). The value is the typical time from a press to that player's next press, scaled to 0% Combat Speed. Most measured skills turned out much faster than the estimates: Firestorm 0.56 s instead of 1.25 s, Blaze 0.33 s instead of 0.75 s, Heart Gore 0.35 s instead of 0.70 s. How each value was derived is in the methodology under *Measured action times*.

What the recordings showed, and how the kits now follow it:
- **Basic attacks are woven between skills.** Players press one step of their basic-attack chain between two skills and cancel it after about 0.13 s; pressed back to back, the steps take 0.3–1.2 s each. A kit's basic-attack filler now uses the back-to-back cadence (the Assassin's whole Quick Slice combo 1.93 s, Sorcerer Flame Arrow 0.73 s, Chanter Onslaught 0.94 s). A woven step's time is added to the skill it follows.
- **Chain skills are their own presses.** A kit that lands a chain hit inside its parent skill now also charges the chain press's time to the parent, when your build takes the chain: Upward Strike, Tempest Arrow, Bursting Blow and Piercing Strike. The Cleric's Discharge procs without a spec, so it is charged at its chance.
- **Charged skills include the charge:** Deadshot 0.72 s, Bolt 1.56 s.
- **The Gladiator's "Remove cooldown" Overhead Slam** repeats about once a second (measured), not every 0.65 s.
- **Gladiator Crushing Wave** was simulated from its tooltip with a generic 0.95 s and ignored the kit's own time. It now uses the measured 0.93 s.

Still estimated, for lack of recorded presses: the whole Templar kit (one recorded player), the Hellfire charge, pet timings and a few rarely pressed skills.

**What it changes.** Simulated DPS and casts per minute move toward what players actually press. Against the KR logs the Assassin's damage split improves the most (fidelity 0.15 → 0.51), the Cleric and Chanter a little. The Gladiator, Ranger, Sorcerer and Spiritmaster lose 0.015–0.034. The faster skills leave more time for each class's filler, and that shows what the old estimates were hiding. The Spiritmaster kit doesn't model Dimensional Control, Elemental Fusion casts or the summon presses. The Gladiator's Smashing Blow should only follow Rending Blow. The Cleric's Thunder and Lightning step is missing. The roadmap lists these as the next kit fixes.

**`calibrate --timings` shows each press as a `TIMING` value** beside the kit's own and bases its suggestions on it, so they compare like with like.

**Fix: no dark frame around the overlay on Windows.** The meter card now fills its window and the window behind it matches the card, so the dark border around the overlay is gone.

## Casts, buffs and the break gauge in log reviews; a skill-cooldown strip and break-gauge bar on the overlay; measured cast timings for the optimizer (0.2.306)

**Log reviews show each fight's casts, buffs and debuffs, crowd control and break gauge.** The live meter now keeps the game's own records of these, decoded from the supplied captures (see *Combat records decoded from the diagnostic captures* in the open investigations). A new **Casts, buffs and break gauge** section in the app's Combat Logs and on the website log page has four tabs:
- **Rotation:** each player's casts per minute, procs and dodges; a cast timeline across the fight (hover a cast for its time, target and cooldown; for the player who made the recording, how long it locked them); a table per skill with the cooldown the game sent, *cooldown usage* (casts made out of how many fit) and the cast time; and how often each chain follow-up was used while its window was open.
- **Buffs & debuffs:** uptime of each buff on the party and who gave it, of each debuff on enemies and who applied it, and of enemy effects on the party.
- **Crowd control:** what the party landed, by player and state (stun, knockdown, airborne, slow and so on), how many times, how long each held and how often the game removed it early.
- **Break gauge:** each boss's gauge over the fight with its breaks, each player's share of the gauge drained, and the damage dealt while it was broken.

This is what the game server broadcasts: in a crowd, distant players' casts can be missing; the cast time is recorded for your own character only; crowd-control states are named from the skill descriptions; resources, shields, interrupts and misses are still not decoded. Logs recorded before 0.2.306 and imported logs do not carry these records, and a shared log shows the section once its sharing server is updated.

**A strip of your skills on cooldown on the overlay (off by default).** Turn it on under **Settings → Live meter overlay**. Your skills on cooldown count down, soonest ready first; a skill lights up as it comes off cooldown, and an open chain-skill window shows first. It uses the cooldown the game sends with each of your casts, so your cooldown reduction is included and there is nothing to set up. Settings choose the shortest cooldown shown (3 s), the number of icons (8) and whether the strip sits below the meter or above the player rows. It only knows skills used since Start.

**The current target's break gauge on the overlay (off by default).** The boss card shows what is left of a boss or elite's break gauge (*Break 63%*, or *BROKEN* while it is staggered) with a bar under the HP bar.

**`calibrate --timings` reads the recorded casts.** For a recording from 0.2.306, `python -m aion2calc calibrate --capture <log> --timings` lists each skill's cooldown as the game sent it beside the skill table's (and the cooldown reduction that implies), its cast lock, and the fastest and typical time to your next press, next to the kit's estimated `TIMING`. It suggests values where at least ten presses disagree with the kit (reported only; the kits are unchanged). In the Gladiator capture, Rending Blow chains in 0.34 s against the kit's 0.55 s.

**`calibrate --tune` prints its suggestions again** instead of stopping with an error.

## Fix: the live overlay resets only for real bosses, and keeps a finished fight on screen while you clear its adds (0.2.305)

**Trash packs no longer reset the overlay or hold it.** Any enemy the party had fought for twelve seconds counted as a *major*. So a tanky trash pack reset the overlay, and a pack pulled just before a boss could stop the boss pull from resetting it. In the game's data, bosses and elites carry a break (stagger) gauge and trash does not. In the supplied captures every catalog boss had one and none of the 36 enemies promoted by the twelve-second rule did. Now only a catalog boss, or an enemy with a break gauge, resets or holds the overlay. Between bosses, the overlay shows everything since the last boss died.

**A finished boss fight stays on screen while you finish off its adds.** After a boss dies, the overlay starts its next view on the first hit against an enemy that fight was not already fighting. Before, two things went wrong. An add first hit just before the kill could be promoted twelve seconds later and move the overlay's start back before the kill. In a Transcendent Bakarma capture, that wiped the boss fight ten seconds after the boss died. And an add still being fought kept the old fight up through the following trash until the next boss, 78 seconds in a Krao Cave capture.

**Checked against the supplied captures.** Replaying the four captures with boss fights:
- all 9 boss pulls still reset at the pull;
- no reset cuts into a running boss fight;
- resets fall from 31 to 17, and the ones removed were trash.

Captures without break-gauge records (an older game build, or before the first boss) keep the previous rule. Only the live overlay's reset changes: fights, kills and logs are split exactly as before.

## Fix: the overlay keeps the final boss fight on screen after the kill; target DPS runs on the fight clock (0.2.304)

**The overlay no longer widens to the whole dungeon run when the final boss dies.** A dungeon's final boss finishes the run when it dies, and finishing a run cleared the overlay's reset point, so the overlay jumped from the boss fight to every pull since you entered the instance. Next to another meter still showing the boss fight, that read as damage missing. Checked against a supplied Transcendence log (Talisra of the Void): the recording matches the other meter to within 0.2% for every player, with no capture loss; only the overlay's view changed at the kill. The final fight now stays on the overlay until new combat opens the next run, which starts fresh as before.

**The target line's DPS runs on the fight clock.** Each contributor's rate on the current target used to divide by the seconds in which the target was hit, so a boss with an untargetable phase read about 8% higher than other meters and the log page. It now divides by the time from the party's first hit on the target to the last, the way a boss fight is usually measured; earlier pulls and the time before the target was engaged still don't count. The elapsed part of the time-to-kill bar uses the same clock.

## Fix: the update prompt shows again when the app starts or a window reopens (0.2.303)

**The app asks to install a new release again.** The prompt at launch waits for a background check of the Releases page, and a check that failed (no network yet right after Windows starts, GitHub unreachable or briefly rate-limited) counted as "no update" for six hours, so no prompt and no gold chip appeared. A window reopened from the tray is the same running process, so it never checked again either, and **Settings → Version** said "up to date" whether or not the check had worked.

A failed check is now retried within two minutes and keeps any release an earlier check found; a successful one is trusted for an hour instead of six; a freshly opened window re-checks when the last check is ten minutes old; and the page looks again every two seconds while a check is running, so the prompt appears within seconds of opening the app. **Settings → Version** now says what the last check found (up to date as of a time, still checking, or why it could not check) and has a **Check now** button.

## Fix: the live overlay resets on a boss pull again, even after trash was left alive (0.2.302)

**The overlay resets when a boss fight starts, even after trash the party hit and moved past.** Any enemy the party has been fighting for twelve seconds counts as a *major*, so the overlay holds through its pauses, and a major only counted as gone once its death record arrived. Trash the party hit and left alive, or that died without a death record, therefore stayed "in the fight" for the rest of the zone: every later boss pull kept the overlay on the old numbers, and the reset after a boss kill was blocked the same way. Found in a supplied Deus Research Base capture, where the boss Nazmun kept the reset point of two trash mobs the party had left 88 seconds earlier.

A major now holds the overlay only while the party is still fighting it: a catalog boss for two minutes after the party's last hit on it (its untargetable phases can run long, and an add fought during one must still not reset the overlay), any other major for 26 seconds, the meter's existing leash window. Only where the live overlay resets changes; fights, kills and logs are split exactly as before. This was not caused by the recent updates: 0.2.296 behaves the same on that capture.

## Fix: the meter froze and Stop failed after the first pause in combat; in-game text survives busy moments (0.2.301)

**The live meter no longer freezes once a fight pauses, and Stop works again.** Since 0.2.297, five seconds after combat paused (any pull, trash included) with automatic uploads and the per-fight upload on, which are the defaults, the live view's refresh took the meter's data lock a second time from the thread that already held it. That refresh never finished and never let go of the lock, so the decoder could not take another packet: the meter stopped updating, the overlay kept showing the last reading, and Stop showed *Error* because the decoder never finished shutting down. The per-fight upload check now reads the session under the lock its caller already holds. Two tests guard it: the reported sequence through the live status path, and a check that nothing the status path runs takes that lock again.

**In-game text (RTSS) keeps updating through busy moments.** When the meter's data stayed busy for half a second with no reading cached yet, the reading the RTSS pusher asked for failed and ended the pusher, leaving the last text frozen in the game until the setting was toggled. The pusher now notes the error on the status line, leaves the last text in place and tries again at its normal pace; only an unreachable RTSS waits the five-second retry.

**If the meter is frozen on 0.2.297 to 0.2.300:** quit the app from the tray or its window (closing can take up to about a minute while the stuck capture times out; end it in Task Manager if it stays open), start it again, and install this version from the gold *Version available* chip in the top bar. Until then, unticking *Upload the recording each time a boss fight ends* in Settings avoids the freeze.

## In-game text through RTSS (first draft); identity survives a same-map teleport; instance fights typed right from their first pull (0.2.300)

**Settings → Live meter overlay → In-game (RTSS)** draws the meter inside the game through RivaTuner Statistics Server — Windows, off by default, a first draft for you to test live. The app writes the meter text (the fight and its time, then the top rows for DPS, HPS or damage taken, with their shares) into RTSS's own shared memory, in an OSD slot it owns, and RTSS draws it in the game the way it draws its frame counter; nothing is injected into or loaded by the game by this app. Rows, metric, style (plain, or class colours through RTSS colour tags) and the refresh interval are settings; the status line says whether RTSS was found and which slot is in use; turning it off, stopping the app or quitting clears the text. See `docs/app.md` → *In-game through RivaTuner Statistics Server*.

**Identity after a Kibelisk teleport.** A same-map teleport resets the actor ids; when no local-player record follows, the meter used to sit without an identity until the next zone load. It now keeps the game-verified local name across the reset and re-binds the local player to the one actor that carries that name again (exactly one match, never a guess; a self record from the game still wins). None of the eleven supplied captures spans a Kibelisk teleport, so the packet sequence itself is still to be confirmed from a capture with raw TCP recording on; `docs/open-investigations.md` has the evidence so far.

**The first pulls inside an instance are no longer typed as open-world trash.** The instance-entry record arrives before the map record (or the map record is lost), so a fight recorded with the instance id already known but the map id still the open-world one was classified *open world* and its boss, when there was one, counted as an open-world field-boss kill. A recorded instance now wins over a stale open-world map id, and the zone source says so. Found in the live server's recent public logs (`docs/open-investigations.md` → classification review).

**Overlay wording.** An observed field boss whose expected return has come reads *now* on the event strip instead of *due now*.

**Roadmap refresh.** `docs/COMBAT_ROADMAP.md` now reflects what shipped this round (identity and auth, the Fera bot's field bosses, the deployment card, the per-fight upload, the observed field-boss timers, the value probe, merge-on-green instead of paid auto-merge), the owner's Windows validation of the native overlay layer, multi-monitor placement and hotkeys, macOS/Linux parity as optional and hardware-gated, and the evidence still wanted. The open investigations gained the Kibelisk findings, the open-world map ids behind the observed timers, a server-record census of the diagnostic captures as probe leads, and the classification review of recent uploads.

## Value probe: which record carries a number you can see in the game (0.2.299)

**`python -m aion2calc probe <diagnostics.zip> --know 19:59:30=37:cubes --know 20:04:10=38 --know 20:06:00=39`** finds the record field that held the numbers you saw in the game — hidden cubes collected, Odyle Energy, a quest or entry counter — in a diagnostic capture exported with *raw TCP recording* on. It searches every server record near each moment you noted for a field holding exactly that value (as a byte, a 16- or 32-bit integer or a varint), checks how the field behaved across the whole capture, and prints the candidates ranked by evidence with a verdict (strong, plausible, weak) and the sample values. Read-only and bounded: it never changes the decoder and uses no network; a candidate becomes a decoder rule only after a second, independent capture confirms it. See `docs/cli.md` → *Value probe*.

## Field-boss timers from what the live meter observed, on the overlay and the Timers page (0.2.298)

**The overlay's event strip now counts down the field bosses the live meter saw die on your server.** The share server's kill feed holds every field and world boss kill found in uploaded Live Meter recordings (plus the opt-in auto-reports, which need two installs to agree); once your character and home server are identified from the capture, the app reads that feed for your server every couple of minutes, keeps the bosses of your faction's zones and the Abyss, and the strip shows each one as its expected return comes within fifteen minutes (*back in 7m*, then *due now*, with the same chime as the other events), staying for half an hour past it. The expected return is the community respawn reference after the observed kill (unverified; the feed's measured respawn when the reference has none), and the tooltip says who observed the kill and when. **Only live-meter observations are used: the kill times people type into the Fera Discord bot stay in the bot and never reach this feed.** Your faction is resolved once from the official character search for the recorded name and server, and cached; until it resolves nothing is shown.

**Timers → Field boss kills by server** defaults to the identified server, a **Faction** filter (*Mine*, Elyos, Asmodian, every zone) keeps your zones and the Abyss, each kill names its zone and counts down to the reference return, and a line says what was identified. A boss the reference lists in both Verteron and Altgard (Silent Dartan, Soul Ruler Kashapa, High Commander Lagta) is told apart by the map the kill was recorded on.

## The recording uploads when a boss fight ends, not only at Stop (0.2.297)

**Upload the recording each time a boss fight ends** (Settings → Recording; on by default, and only while *Upload every recording … when the meter stops or the app quits* is on) sends the current recording as soon as a boss, mini-boss, field or world boss has died and the fight has paused for a few seconds — at most every 30 seconds. The kill reaches the community world-boss feed while it still matters, the overlay's community-rank badge (when enabled) refreshes with the fight's standing, and the leaderboards see the fight during play instead of after the session. A share server that supersedes (log server 0.2.93 or later) updates the same log in place, so these uploads and the final one at Stop are one log, never duplicates; the upload uses the visibility configured for automatic uploads. The opt-in *live community-rank refresh* still re-sends only after a ranked-eligible fight.

## Farming routes on the Maps page: attributed collection loops, guide links for the rest (0.2.296)

**Farming routes** sit under the embedded map on the Maps page (app and website). For Verteron, Altgard and Chaotic Lower Reshanta there is a **Hidden Cube loop** and a **Monolith-material loop**: ordered waypoint lists built from the AION 2 Interactive Map's marker data (CC BY-NC 4.0, credited with the commit used), grouped into legs by named area, starting near a teleport, with every waypoint's position on the source's map and a **Copy as text** button. The order is computed (nearest-neighbour with 2-opt) and the panel says so — a computed loop, not a community-verified route; positions are the source's, not in-game coordinates.

Nothing is invented: gathering-node routes (ore, gems, logs, herbs, Odyle) and mob-farming loops have no source that publishes positions under reuse terms, so the panel links the guides that describe them (Verteron, Altgard and Abyss guides) and says why no loop is listed; the starter zones, which no permitted source covers, say so too. The catalog is `farming-routes.json`, rebuilt with `python -m aion2calc routes-build` from a checkout of the source (`docs/cli.md`).

## Your characters: claim the characters you record, choose how others' public logs show you (0.2.295)

**Your characters** (Combat Logs → My Uploads, and the website's Combat Logs page) lists the characters your public recordings can claim on the share server. A claim is proven by your own recordings, never by a password or an account: the private credentials of three public recordings where you were the recording player (the ones *My uploads* already keeps) prove that you recorded them, and the server issues an identity credential that stays in the app's data folder (or that browser). A claimed character shows a **verified** mark (✓) wherever it is listed: the community log lists, the leaderboard and the log viewer, on the website and in the app.

**Hide me in other uploaders' public logs, leaderboards and parse brackets** (off by default) shows you as a stable stand-in name (`Daeva-…`, no character id) in other people's public logs and takes your parses out of the leaderboards and parse brackets entirely, as an entry and as a competitor; your own uploads and your own requests always show your name. A contested character goes to newer recordings after a seven-day notice (the panel shows it; upload a newer public recording and press **Renew** to keep it); **Release** gives one up; **Recover** re-proves a claim on another computer from the ownership backup, with no extra secret. Needs log server 0.2.100 or later; see `docs/app.md` → *Your characters*.

## Runs in instances the catalog does not name are labelled by their final boss; a catalog-gaps report (0.2.294)

**An instance with a curated final boss but no dungeon name is no longer a blank zone.** Sixty catalog instances have their bosses on record but no dungeon name upstream (Kromede's Desolation 610020–610023, Divided Aponos 910011–910016 and the like), so a run there showed no zone at all. The automatic context now labels such a run `<Final boss> (instance N)` from the curated final-boss table, with the zone source saying it is a derived label — the catalog names the boss, not the instance — and the classification carrying `derived_zone`. The exact dungeon name takes over the moment upstream adds one; nothing is inferred from boss names or anything else, and a conflicting recording still gets no label. Re-importing a saved log applies it to older recordings too.

**`python -m aion2calc catalog-gaps`** prints the catalog's three gap lists, or writes them as JSON with `--out`, for reporting upstream: named dungeon tiers with no curated or derived final boss (Citadel of the Fallen Daeva 600151–600153 remain, until a capture shows their boss), the unnamed instances above with the labels now used, and final-boss codes without a backing NPC record (none). The report carries the installed catalog revision and the upstream source commit. See `docs/cli.md`.

## Automatic uploads cover every recording, from every way the meter stops; a new look for the overlay (0.2.293)

**"Upload when you stop the meter" only worked from the Live Meter page.** The upload after Stop lived in that page's own script, so a Stop from the overlay or its hotkey, or with the page closed, never uploaded; quitting uploaded only the live part, only when capture was still running, and gave up after eight seconds; a failed upload was never retried — so recordings stayed on disk only. The app now keeps track of every archive part it saved since launch and sends every one that is not on the configured server yet, newest first and recognised by its recording key so nothing goes twice: on Stop from the overlay or its hotkey, on the page's Stop and Upload (the current session first, then everything pending), on quit (within about twenty seconds, whether or not capture was still running) and, for what a quit ran out of time for, shortly after the next launch (parts from the last seven days, at most twenty, standing down while the server's upload limit is spent). The launch catch-up has its own Settings switch, *Catch up at the next launch* (on by default), under the upload option.

**The overlay has a new look** — and only a look: every control, readout, hotkey and layout setting is exactly where it was and behaves as before. The card is a dark blue-grey panel with gold as the header accent; the current target is a boss panel (name and remaining HP on top, time-to-kill, damage dealt and the top contributors beneath, HP and kill-progress bars attached); each player row is a class-tinted bar carrying the class emblem, the name (a **ME** mark on your own row), the rate in large light numbers and the total · share beside it; the ping and identity lines form a footer strip. Every class has its own tint (sorcerer blue, assassin green, templar copper, ranger olive, chanter magenta, gladiator crimson, spiritmaster violet, cleric teal); a class colour chosen in Settings → Combat colours still wins, and the new *Overlay (cool)* palette there applies the same tints to the review pages. The default number colours are now light (they were black, for the old bright bars), so the *Default (gold)* preset and the colour pickers' defaults follow; colours you set yourself are untouched.

## A dungeon clear is timed from its real entry, and a fight is charged only with its own capture loss (0.2.292)

Traced on a reported Ferocious Horn Den clear (archive part 2 of a long session: three bosses killed in 10:45, entry observed, run complete) that the log viewer called *not a complete run* and left unranked. Four separate things were wrong, two of them in the recorder:

- **The run's "entry" was the final-boss pull.** The storage rollover fires during the pause between dungeons, which is exactly when the zone load that begins the next run is captured, and a continuation part forgot that load (it only knew its own open run's entry had been seen earlier). The next run therefore began without an observed entry; the boss-room teleport seven minutes later counted as a zone load before "its first combat", and the run's start was stamped onto the final-boss pull: an entry *after* the first two boss kills, so no elapsed time and no run speed. A zone load now counts as entry evidence only for a run's **first** combat (a revive or an in-instance teleport later in the run is a reload, never an entry), and a continuation part keeps a zone load captured after the party's last combat as the next run's entry evidence while never re-stamping the run it continues.
- **Capture loss from an hour earlier unranked every fight of the part.** The TCP-reassembly and driver counters run for the whole capture, and every archive part repeats the running totals; one reassembly restart (200 buffered payloads dropped, during the first part) was charged to every later fight. The recorder now **places each loss in time** and stamps every exported fight with the losses inside its own window (`capture_loss` per segment, six seconds of grace before it for the reassembler's wait), and stamps each continuation part with the counters as they stood when the part began (`capture_quality.part_baseline`). The ranking gate charges a fight only with its own timed losses, and a part only with its own share of the lifetime counters (packet-drop and frame-skip budgets likewise), so a loss during one fight no longer voids the rest of the session. Log server 0.2.98 derives the same baseline for parts recorded before this release from the previous part of the recording, so the reported clear ranks after its re-index.
- **Routine validator filtering counted as loss.** The validator's `validation_discarded` counted every entry it dropped — an HP sample a hair past a segment's end, a sample of an unreferenced entity — alongside genuine size-cap overflows, and any nonzero count voided ranking. Each fight now reports `validation: {capped, filtered}`; only a size cap dropping recorded evidence is capture loss (`validation_discarded`), filtering is reported apart (`validation_filtered`), and older documents' single count is treated as loss only above a size-cap-sized floor.
- **Run analysis used the old full-health rule.** The per-attempt *start observed* flag still required a boss at exactly its maximum at t=0 while the ranking gate accepted a boss within 0.5% as the opening hit lands (0.2.291); both now share one rule, so the attempts table agrees with the gate.

**Archive parts that connect are no longer "context changed".** A saved part's continuity is judged by its record sequence: a continuation whose first retained record is the very next one after its predecessor's last is *connected*, even when a zone load advanced the capture/identity context within a part or across the boundary (every dungeon run has several, and the storage rollover fires in the pause between dungeons, right after one). The old rule reported almost every real recording's parts as a *context change* — the Saved Logs parts list showed it, and the log server's run stitching (which requires *connected*) never joined a run across such a boundary. A context going backwards, a gap or an overlap is still a break, and an unfinished (snapshot) predecessor breaks the chain only when its tail is actually missing. The label now says when the context changed.

**Catalog cleanup: dungeon tiers without a curated final boss now complete their runs, and the encounter catalog is refreshed.** An audit of the bundled references against each other found: every final-boss code has a catalog NPC record with a name and the boss flag (0 gaps); 19 named dungeon tiers had no curated final boss because the upstream catalog attributes no NPC to them (Krao Cave 600003, Urugugu Canyon 600014, Fire Temple 600024/600025, Draupnir 600034, six Deus Research Base tiers, six Shattered Arkanis tiers, three Citadel of the Fallen Daeva tiers), so a clear of such a tier never auto-completed and never ranked; and 61 instances with a curated final boss have no dungeon name in the catalog. The first is filled where the evidence is in the catalog itself: every curated entry follows one pattern (the same boss name, the boss flag and the same three-digit code suffix across a dungeon's tiers), so each of 17 unmapped tiers now takes its sibling tiers' final boss under every such code (`derived_final_bosses`, each entry naming its basis; curated entries win; the three Citadel tiers have no curated sibling and stay unmapped). The encounter catalog is promoted to upstream `2b9f9d65` (reviewed with the staging audit): two more dungeon names (Fire Temple 600025, Dying Dramata's Nest 610044) and difficulty labels for Krao Cave, Vakron Sky Island and Fire Temple 600025, which the classifier now uses as the exact dungeon difficulty; NPC records are unchanged. The 60 still-unnamed instances are data-gated on the upstream catalog (their NPC records exist; the names do not) — see `docs/open-investigations.md`. The enemy-NPC-type reclassification stays unshipped for the reasons recorded there.

**Community Combat Logs hide mini-bosses by default** (the app's Combat Logs page and the GitHub Pages site alike). Log server 0.2.98 says which role each listed encounter's boss plays where it was fought — *final* when one of its catalog codes is the recorded instance's curated final boss, *mini* when that instance has a curated final boss and this is not it, *field* in the open world, *unknown* for an unmapped dungeon or a boss without its code — from recorded ids only, never a guess. Only *mini* rows are hidden; a **Mini-bosses: show** checkbox in the filter row brings them back (remembered per browser), and the Boss dropdown leaves mini-boss names out while they are hidden. Against an older server nothing is hidden.

The fourth cause was on the server: its automatic updater had been upgrading the server package while leaving the analyzer package (this client, whose rules assess every upload) at 0.2.204 since the spring — every eligibility and run-speed rule shipped since was inactive there, which is why *storage boundary*, *full health not observed* and the old speed messages were still showing. Log server 0.2.98 fixes the updater and verifies the installed analyzer against the pin; `/.well-known/a2log.json` reports both versions.

## Advice from your own fights, what to roll on Genus Insight, the Pantheon board, and dungeon runs that survive a revive (0.2.291)

**Your fights and the model calibration were empty for live-meter users.** The planner's *Your fights*, the rotation findings and the fight-matched calibration read the single-player encounter history, and nothing ever moved a live-meter recording into it: the party session files the meter saves were a separate world, and the meter's own *Save* button stored an empty encounter (the import adapter did not recognise the a2log session format, so the saved row had no player, no class and no hits).

- **Live-meter sessions import properly.** An a2log document (the meter's Save button, a saved `session-*.a2log.json`, `python -m aion2calc analyze file.a2log.json`) now imports as the recording player's side of its biggest encounter — or a chosen player (`player=` id or name) and encounter — with class names canonical, the fight's start time, kill flag and encounter type on the row.
- **Your recorded boss fights reach the advice on their own.** Before every advice run the app scans the saved sessions for the advised character's PvE boss fights (at least 20 s and 10 of your own hits; open checkpoints wait until they are final), adds each once to the encounter history (source `session`, kept in its session file rather than mirrored as another file) and lets the calibration observe the new ones. *Your fights* lists the saved fights (where they came from, the latest ones with a link to the analysis) and says how many were just picked up; the empty state now tells you to record a boss fight rather than to import an AbyssLogs link.

**Genus Insight: what to roll for, even with nothing recorded.** The advice used to know only the genus Damage Boost line (slots 4 and 7, by the earlier catalog). The Global per-slot property tables are now bundled (`genus_properties.json`: every line each of the 45 slots can roll, per grade with its value range and in-grade chance — 2,062 properties) and each slot of each genus is scored on your build: the line to roll for (at the midpoint of its best listed grade), the next choices, how many options the slot has and how many are unmodeled (defensive and situational lines are never recommended). Slot cells say *roll for …* when empty, *reroll for …* when your recorded line is weaker, and *✓ best modeled line* when it is the one; a per-genus *ROLL FOR* panel and a collapsible all-slots table carry the rest, PvE and PvP alike. The tables also show the genus Damage Boost line rolls in **slot 4 only** (slot 7 is the Damage Tolerance mirror); the catalog and the editor now say so.

**Pantheon: the board, not only the deity stats.** A catalog of the Pantheon decorations is bundled (`pantheon_items.json`: 9 colossi, 73 statues, 178 artworks from the aion2hub item database, with deity points, grade, binding, faction, Global vs Korea/Taiwan availability and where each comes from — drops, token shops, quests, achievements, season chests; colossus grants cross-checked with two guides). The Pantheon window now draws the in-game board — the colossus in the centre, the four statue stands on the inner ring, the twelve artwork stands on the outer ring — filled with the decorations worth placing by modeled damage on your build (deity points × your damage per point of that deity), one card per decoration with its points, gain and sources, the next-best pieces per ring, and the board's deity totals. Korea/Taiwan-only pieces and the other faction's bound pieces are left out (the faction comes from the official profile). Your collection itself is not in any supported source, so this is the best obtainable board, not a diff against what you own.

**Dungeon runs survive a revive; the final boss of Fire Temple is recognised.** Replaying your diagnostics bundles showed why a run with deaths never ranked:

- **A revive's zone load dropped the instance.** The party roster packet is the only carrier of the instance id and is not re-sent when the client reloads the same zone (a revive after a wipe, an in-instance teleport). After the reload the instance was unknown, every later fight was classified from the map alone ("map-only": unranked) and the run was split into a second run with no entry evidence. The decoder now restores the instance when the reload names the same instance map; the session continues the same run instead of closing it as a re-entry; and the party's roster entries (server, character id, class) ride along with the names already carried, so the next fights export under the same character ids instead of bare actor ids ("identity unverified", a different-looking party). In the replayed Deus Research Base run every fight after the first revive now carries the instance and the full party, and the Nazmun kill is ranked.
- **"A boss at full health was not observed at the start"** was raised for fights that did start whole: the first HP sample lands with the opening hit (a hair below the maximum at t=0), and a boss first seen at full health before a merged trash pull was "too late". A boss within 0.5% of its maximum no later than half a second after the party's first hit on it now counts as seen from the top.
- **Fire Temple's Kromede's Desire.** The final boss body never arrives with its catalog code (its spawn is lost in the zone-load burst), so the fight showed as *Combat N* against *Enemy #id*, the kill never completed the run and the dungeon never ranked. The phase copies that do spawn carry the boss's name with codes the catalog lists as non-boss — and the boss's own maximum HP (15.504M). A same-named spawn of the dungeon's final boss is now taken as that boss's HP signature, so the spawn-less body is named Kromede's Desire, the kill ends the run and the fight ranks (the 0.2.288 HP-signature fallback needed a decoded spawn of the boss itself, which never happens here).

**Logs: who recorded it, and why a fight is unranked.** The live client already stamps the recording player on every upload (verified in the replay); logs stored before the server attributed uploads stayed "Anonymous" for good — log server 0.2.97 attributes them from the recording stamp or the segments' recorder on its next index backfill. The combat review's standings rows now say what is actually the case: *Unranked — <the reasons>* when the encounter is not eligible (with what to do on the next recording), *Not a timed run* with the run-speed reasons instead of a generic "no eligible matched comparison", and *Not uploaded yet* for at-upload standings of a log that was never shared.

## Crowd-proof live meter: world and field bosses no longer stall or reset it (0.2.290)

Measured by replaying an 18-minute diagnostics capture (55,807 TCP payloads, 20,306 decoded effects, 5-player party) through the real decoder, engine and session with every hit cloned to 50x and 100x the players — a world-boss crowd seen from one client. On the unpatched 0.2.289 pipeline (this measuring machine is a slow one; the shape is what matters):

- **1x** was fine: decode + bookkeeping used ~6% of a core, but the live snapshot already took 0.33 s at 20,000 records because it walks every record under the capture lock.
- **50x**: bookkeeping alone needed 0.33 CPU-seconds per second; the storage part filled up (the other players' hits and HP samples) and was **forced to roll over mid-fight four times**, each a ~1-second stall on the decoder thread *and a reset of the live view*; snapshots took up to 0.8 s under the lock (overlay refresh every ~1.6 s).
- **100x**: bookkeeping needed **1.03 CPU-seconds per second** — more than real time — so packets queued without bound (the freeze); **nine forced mid-fight rollovers** (ten archive parts of a single session); snapshots up to 0.84 s.

What changed:

- **Only the capture scope's effects are retained.** Under Party or Self, hits between other players and the boss — 95%+ of everything decoded at a world boss — are no longer stored (counted as `out_of_scope_effects`, never as capture loss). Everything is still kept while the party roster or your own identity is unknown (late identification reconciles earlier records) and under All. The party's own log stays complete instead of being evicted or rolled over by the crowd.
- **Per-hit bookkeeping memoized per batch** (the allowed sets for the four scopes were re-derived per hit, walking every known name): ~4x cheaper in a crowd.
- **A forced rollover no longer stops the decoder.** The finished part is detached in milliseconds and written on a worker while recording continues in the continuation; a part that cannot be written yet is retried, never lost.
- **The live snapshot is recomputed off the capture lock** on a detached copy; the app and overlay are served the last completed reading meanwhile (the first reading of a view is still immediate). The decoder is never blocked by a poll again.
- **Checkpoint saves stretch their cadence** when a save is slow (never more than about a quarter of the CPU), and relax back to 15 s.
- "Is combat still active" (rollover deferral) is tracked as records arrive instead of scanning the history.
- **The party roster survives chained zone loads.** A teleport followed by the destination's own load seconds later (before any roster packet) dropped the roster carried over from the first load: in the uploaded capture two resets 7 s apart left the party unknown for the next 200 s — the overlay showing only you, every fight in that window roster-late — until the roster packet finally arrived. The carried names are now carried on again.
- **All scope in a crowd no longer rolls over on every packet batch.** The part's player bounds (48 due / 60 forced) dated from a 64-identity export limit that is now 1024; with a hundred players in scope every batch was a *forced* rollover — a tiny part flushed and the live view emptied, continuously (the simulation produced 1,348 parts in 400 s). The bounds are now 400 / 800.

The same simulation on this release (same slow machine), Party scope:

| | 0.2.289 at 50x | 0.2.290 at 50x | 0.2.289 at 100x | 0.2.290 at 100x |
|---|---|---|---|---|
| bookkeeping CPU per capture-second | 0.33 | **0.09** | 1.03 (over real time) | **0.21** |
| decoder CPU needed per capture-second at the worst moment (incl. the snapshot's share) | 0.77 | **0.28** | 2.16 (cannot keep up) | **0.52** |
| forced mid-fight rollovers / archive parts | 4 / 5 | **0 / 1** | 9 / 10 | **0 / 1** |
| records kept for the party's own log | up to 288k, evicted and rolled | **19,900 (the 1x figure)** | up to 324k | **19,900** |
| live snapshot, max | 0.80 s | 0.45 s | 0.84 s | 0.33 s — and off the lock now |
| memory (max RSS) | 194 MB | 93 MB | 203 MB | 93 MB |

All scope at 50x (every player in view by design) keeps up too (0.28 CPU-s per second), with the known cost that a 250-row live view recomputes in about 3 s — off the lock, so the decoder is unaffected and the overlay simply refreshes every few seconds — and its 45 MB checkpoint document stretches the save cadence to ~25 s.

## Stitched runs and shared fights in the log review (0.2.289)

Companion to log server 0.2.96, which rebuilds a dungeon run that rolled over between archive parts (entry in one part, final boss in the next) and recognises the same fight uploaded by several party members.

- **Capture quality now says when a fight is part of a stitched run** ("Part of a run stitched across recording parts 1–2"), when the fight itself was cut by a storage rollover and is ranked whole ("the first 41 s are in the previous part"), and, on the cut half, where the whole fight lives — with a button to open the other part.
- **"Also recorded by"**: other public uploads of the same fight are listed with uploader and date, each openable, and the note explains they count once per character on the leaderboard.
- **Run timing** marks a stitched run ("parts 1–2") in the Speed status column.
- **Website Logs tab** shows "+N more" next to the uploader when other uploads recorded the same fights.

## Capture that survives a real evening: narrow kernel filter, stall-free checkpoints, identities that outlive a restart, revives, and a final boss recognised by its HP (0.2.288)

Diagnosed from a Fire Temple recording (two back-to-back runs, 0.2.287):

- **84% of packets were being dropped** (12.0M of 14.2M in 22 minutes). In auto-port mode the capture ran the whole session on the broad `tcp` kernel filter, so every TCP packet on the machine reached the capture buffer and the Python callback. The flow detector had found the game connection within seconds; nothing ever narrowed the filter to it. Now each adapter's kernel filter **shrinks to the game server's host and port on the live handle** (no reopen, no gap) as soon as the connection is located, keeps every TCP handshake visible so a replacement connection (zone change on a fresh socket, reconnect) is still found, and widens again when the connection ends. The saved log's `capture_filter` shows the narrowed expression and `filter_narrowed` says whether it applied.
- **The 15-second checkpoint stalled everything.** It deep-copied the whole session under the capture lock (4.6 s per 100k records measured) and then built and wrote an 8 MB document on the decoder thread. During that the overlay froze, packets piled up and the capture buffer overflowed — the freeze during the final boss, and the freeze others see on world bosses, where records accumulate fastest. The copy now shares the immutable records (milliseconds), and the save runs on a worker thread, one at a time.
- **Stopping and restarting mid-dungeon forgot everyone.** Identity, roster and spawn packets are sent at zone load, so a fresh engine knew nobody until the next load: the repeat run recorded one player and no local character ("only showing me alone"). A restart now **adopts the previous engine's identities** (valid while the client stays in the zone; a real zone load resets them as before).
- **The final boss was never recognised** in either run: its spawn packet — the one carrying the mob code — was lost in the zone-load burst, so the kill never registered, the run never finished, and the overlay carried the boss's damage into the next run. The engine now **remembers each catalog boss's max HP** as it is seen (kept per game build on disk) and, when an enemy with no mob code in that dungeon reports HP within 1% of a remembered final boss, treats it as that boss. Only the dungeon's own final bosses are candidates. Your earlier identified kill (15,504,000 HP) would have named this one (15,501,104 at first sight).
- **Boss-room fights were unranked as "roster late".** The teleport to the boss room clears the roster until the next roster packet, which under loss arrived after the fight began. The party does not change on a teleport, so its roster is **carried into the new epoch**; a later roster packet listing a different party still leaves the fight unranked.
- **Resurrections.** The saved log now carries a **`revive` marker** (a player's first HP above zero after a death), and the review's Deaths column reads "2 (revived 2)". On the overlay, a player marked dead who lands a full cast (not a lingering DoT tick) is alive again even when the revive's HP sample was lost.

## Parse percentiles: on the leaderboard and next to every player in a log (0.2.287)

- **The website leaderboard shows a colour-coded Parse** for every entry, the way a2tools and Warcraft Logs do: the percentile of that parse among every other character's best on the same encounter, category, game version and difficulty for the same class — **100 is the class best** (gold), 99+ pink, 95+ orange, 75+ purple, 50+ blue, 25+ green, below that grey. Parses with fewer than five characters to compare with are dimmed. Because the bracket ignores party size and instance, a parse is comparable across encounters, and a new **Sort by: Parse** option ranks a Sorcerer on one boss against a Templar on another. The table also gains **Kill time** and **Date** columns and a plain rank number; the strict matched-cohort rank moves to the last column.
- **Opening a log shows each player's parse** in the player table above the ability contribution (website and app alike): the same percentile for that player's DPS, from the server's rankings for the encounter. "·" while the rankings load, when the encounter is unranked, or when nobody else of that class has parsed it yet. Needs log server 0.2.95+.

## Player deaths are recorded again; the community beacons stop hammering the log server (0.2.286)

- **Deaths are captured.** The game sends the in-combat death flag the decoder watched for only for NPCs; a player's death arrives as their **HP dropping to 0** (a lethal hit, an HP update of 0, no actions until a resurrection brings the HP back). Your review recording carried 154 enemy death markers, 25 player HP readings of 0 and not a single player death — so the log viewer said "No markers" for everyone, the overlay's death indicator never lit, and wipe detection never saw a wipe. A player's 0-HP reading is now one death marker (the duplicate readings the scans produce never double-count; an HP update above 0 is the revive, and a later 0 is a new death). Enemies keep their flag-based deaths.
- **Why the log server counted 10,000+ rejected requests — and the fix.** The enemy effective-HP reporter posted **one request per killed enemy on every 15-second checkpoint save**. A dungeon or open-world session kills hundreds of enemies an hour, the server's per-IP bucket (240/h) was spent within minutes, and from then on every checkpoint re-sent every pending kill: hundreds of 429 rejections a minute from one client, for nothing. Now: a **429 pauses the reporter for the server's `Retry-After`** (15 minutes when it sends none); a body the server refuses (any other 4xx) is marked done and **never retried**; observations go out in **one batched request** (up to 100 per request) on a log server that advertises it (0.2.94+); checkpoint-time reports are throttled to one every five minutes with the final save always reporting; and the local "already reported" memory grew from 400 to 2,000 kills so a long grind no longer re-reports old ones. The boss-kill reporter follows the same back-off.
- **Automatic uploads back off too.** Keyless uploads share a per-IP hourly cap on the server (12/h until server 0.2.94, now 60/h), and the live-rank refresh after each fight, the upload-before-prune sweep and the parts of a long session all kept trying through it — each attempt one more rejection. After a 429 the automatic senders pause for the server's `Retry-After`; a manual Upload still goes through. The upload-before-prune sweep also remembers which finished parts the server already holds (by recording key) and deletes those locally **without uploading them again**.

## Community logs: newest first, correct "Uploaded by", and one log per recording even when shared mid-run (0.2.285)

- **Community Combat Logs now run newest at the top to oldest at the bottom — by encounter, on both the website and the app.** Each row shows the fight's own date; previously a multi-encounter upload listed its fights oldest-first under the upload date.
- **"Uploaded by" shows you instead of "Anonymous".** The uploader was taken from the live decoder's name table at save/upload time, which no longer holds your actor after a zone load (every load reassigns the actor id), so finished sessions lost the attribution even with your character configured. It is now resolved from the recording itself — the recorder each encounter already names — then your configured character name, then the live actor.
- **Sharing a recording mid-run and again after Stop no longer leaves two logs.** With a server that supports it (log server 0.2.93+), the later upload of a still-open part **updates the earlier one in place** (same link), so a snapshot shared during a run, the live-rank preview, and the final upload are one log. The recording key is now per *part* as well as per recording, so a long session's Part 2 is never mistaken for a re-upload of its Part 1.

## Boss fights are one encounter again: no more 100x "encounters", overlay resets, or missing players (0.2.284)

- **Root cause found from your uploaded log.** Cleric and chanter heals (Radiant Recovery, Radiant Benediction, Recuperation, Healing Light…) cast on *another* player — a party member, or an allied NPC the game registers as a player — were decoded as **damage**, because the decoder treated any effect on another entity as a hit. A heal on a non-party ally therefore looked like a party member attacking a player: **PvP**. A PvE↔PvP switch starts a new encounter, so every heal cast cut the boss fight in two and back again. One Talisra of the Void pull became **200 + 67 "encounters"** of the same boss.
- **That single bug was behind all of the overlay complaints:** the live meter shows the current encounter, so it **restarted on every heal cast** ("random resets mid-combat"), only showed whoever had acted in that sliver ("not capturing all players"), and kept the healers' casts flowing in after the kill so the fight never read as over. The death bookkeeping then stretched every sliver that had touched the boss to the kill time and marked each one killed — so one kill was counted ~20 times and each looked like the same 2-minute encounter uploaded again and again.
- **Fixes:** a pure healing skill landing on another entity is now recorded as **healing of that target** (built from the bundled class skill data: a skill that restores HP and never deals damage; lifesteal attacks stay damage) — so healers' HPS is right, heals no longer show as incoming damage on party members, and nothing flips to PvP. Belt and braces: healing is never treated as a hostile act, a **live boss / mini-boss fight stays one encounter** through a stray player-looking effect (a pet or AoE clipping an allied NPC) until the boss is dead, and a **boss death closes only the attempt that killed it**, never every earlier attempt — which also stops a wipe before a kill being miscounted as a kill.
- **Overlay resets after a boss, mini-boss, field boss or world boss is defeated.** Once the pull's boss dies its final numbers stay up through the lull, and the **first combat afterwards starts the overlay fresh** (trash or the next boss), instead of piling onto the finished fight until the next boss happened to be engaged. A **wipe** now releases the boss too, so the run-back re-pull resets the overlay like a new fight. (Both follow the existing "Reset the live meter when a boss fight starts" setting; "Clear the live meter after a battle ends" still clears to Ready after the idle delay.)
- **A recording's final part is now marked finished.** It was saved un-closed even after Stop, so it never got the 0.2.283 recording key (re-uploads weren't ignored) and the 0.2.281 batch-upload guard wrongly refused to share it. Batch upload now rejects only checkpoints saved *while capture was still running*; finished parts from earlier builds share normally.

## Re-uploading a recording no longer creates a duplicate on the server (0.2.283)

- **A finished recording now carries a stable, private fingerprint, so the community server recognises and ignores a re-upload of the same recording instead of storing it twice.** If the same fight reaches the server more than once — an automatic upload and a manual share, or a retried upload across app restarts — the server returns the existing report rather than creating a duplicate encounter. (This is the client half; the log server ships the matching change that honours the fingerprint.)
- **The fingerprint is machine-salted and one-way.** It is derived from a random per-install salt that never leaves your machine, combined with the recording's own id — so it is identical every time *you* re-upload that recording, different for every other recording, and cannot be forged by anyone else or used to link your recordings together. Only a finished recording gets one; an in-progress capture checkpoint never does.

## Complete dungeon runs rank reliably; world/server name recorded (0.2.282)

- **A full, legitimate dungeon clear now ranks for speed even when an intermediate boss wasn't seen at exactly full HP at the pull.** A run's start is the observed *instance entry*, not each boss's own 100%-HP packet, so a timed clear (entry → final-boss kill) no longer gets unranked just because a mid-run boss's opening HP reading landed a split-second late. Every boss still needs a clean kill/wipe outcome and the final boss must be a verified kill, and open-world/incomplete runs are still correctly unranked.
- **A late opening-pull party roster no longer unranks the run.** If the party's roster-complete confirmation arrives a beat into the first fight — but the party is the same, fully-identified group all the way through — the run now ranks. (The roster must still be stable and identified, and confirmed complete at least once.)
- **The world/server name is now recorded on logs and the overlay even when the live server list didn't provide it** — it falls back to the bundled server table, so e.g. server 2102 shows as "Zikel". Region and server ID were already recorded; this fills in the name. (Applies to new recordings.)

## Overlay no longer drops DPS mid-fight; logs-page filter and "view" fixes (0.2.281)

- **Fixed the live meter overlay dropping its DPS mid-combat.** The boss-start reset (0.2.277) was also firing when an *add* (or a second enemy) that you'd been fighting for a while got promoted to a "major" target partway through a boss fight — which wrongly reset the overlay to that add and dropped the boss's running numbers. The overlay now resets only at a fight's **start** (when no other boss/major is still alive), never when something joins a fight already in progress. Back-to-back bosses still each reset as intended; your saved logs are unaffected either way.
- **The website Logs page "Boss" filter no longer lists generic "Combat N".** On the PvE view the Boss dropdown now offers only real bosses (generic non-boss combat was already hidden from the rows; now it's out of the filter too). Same fix in the app's Combat Logs page.
- **Clicking "view" on a community encounter now opens that exact encounter.** For a boss (or mini-boss) with several encounters in one log, "view" jumps straight to the one you clicked instead of the start of the log — on both the website and the app.
- **An unfinished (open) recording checkpoint is no longer uploaded as its own log.** Uploading an in-progress checkpoint created a duplicate of the final part on the server; the upload now excludes open parts (only finished/closed parts are shared). (Server-side de-duplication of any already-duplicated logs is a separate change.)

## Saved Logs, grouped by encounter type (0.2.280)

- **The app's Combat Logs → Saved Logs now groups your recorded encounters by type**, so it's no longer a guess what each fight was. Encounters are split into labelled sections — **PvP, World bosses, Field bosses, Raids, Nightmare dungeons, Ascension trials, Expeditions, Transcendence dungeons, Daily dungeons** — each a one-row-per-encounter list with the boss portrait and name, difficulty, clear time and date, reading like the website's Community Combat Logs. Each row opens that exact encounter.
- **Inside a dungeon, each row is tagged "Final boss" or "Mini-boss"** (using the same catalog final-boss data added in 0.2.279), and open-world fights are tagged Field boss or World boss, so you can tell the headline kill from the trash on the way there.
- The existing recording upload tools and the imported "Analyzed encounters" list are unchanged, below the new grouped view.

## Completed dungeon runs now rank automatically (0.2.279)

- **Your complete runs now qualify for the speed leaderboard without any setup.** A run only ranks once the meter has seen the dungeon's **final boss** die — but until now the final boss had to be configured by hand, so live runs were never marked complete and showed "A configured final-boss completion was not observed," even for a clean full clear. The meter now recognises each dungeon's final boss automatically from the game catalog, so finishing a dungeon marks the run complete and eligible on its own.
- **It's a curated, hand-checked list** (shipped with the app, ~100 dungeons): Fire Temple → Kromede's Desire, Draupnir → Transcendent Bakarma, Krao Cave → Ultimate Berk, and so on, covering expeditions, Transcendence, Ascension Trials and raids. Killing an *earlier* boss never counts as the finish, and all the existing safeguards still apply — the run must still have an observed instance entry, a clean/complete capture, and your party must have actually fought the boss — so this makes real clears rankable without lowering the bar.
- **A few dungeons with no single verifiable final boss are intentionally left out** (the 300-boss Nightmare hub, and the Blazing Guardian Sword / Kaldrix raids whose order we couldn't confirm); those simply don't auto-rank yet rather than risk a wrong result. Manually designating a final boss (e.g. when analysing an imported log) still works and takes precedence.
- Note for very long runs that roll over into multiple capture parts: upload the **whole recording** (all parts) so the entry from the first part and the final-boss kill from the last part are stitched into one complete, rankable run.

## The app's Combat Logs page now matches the website (0.2.278)

- **The in-app Combat Logs page is rebuilt to mirror the public website's Logs page.** It now has the same four top tabs — **Community combat logs**, **Completed-run speed**, **Boss progression** and **Highest observed build points** — with the website's polished look: the Community tab is a clean one-row-per-encounter table with the boss portrait, each party member's class icon (name on hover), clear time, who uploaded it, date and product version, filterable by mode, boss, difficulty, encounter, region, product and party size. Boss progression shows portraits, alphabetical order and the boss / difficulty / region / product filters, exactly like the site.
- **Opening any row opens that log inside the app** (not a website link), and every panel reads the same live community endpoints the website uses.
- **The app keeps its extras.** A fifth **Personal records** tab holds what the website's logs page doesn't: recorded boss defeats, class-performance distributions, your personal records and your character-consistency trends. The "My Uploads" and "Saved Logs" sub-tabs (AbyssLogs import, local analysis and sharing) are unchanged.

## Live meter resets when a boss fight starts (0.2.277)

- **New setting, on by default: "Reset the live meter when a boss fight starts."** The moment you pull a boss, mini-boss, field boss or world boss, the overlay clears to just that fight — so the previous mini-boss's numbers no longer linger, and the last boss of a dungeon shows its own fight instead of the whole run piled together. It uses the game's own catalog to recognise bosses (plus a sustained-engagement signal for mini-bosses the catalog doesn't flag), so nothing is hard-coded. Turn it off in Settings → Combat records to keep the old behaviour (the fight stays until the next pull, a wipe or a manual clear).
- This changes the **live overlay only** — your saved combat logs, their per-encounter segments and everything on the website are unchanged.

## Revert the capture-filter narrowing — it broke capture on some setups (0.2.276)

- **Reverted the 0.2.275 change that reopened the capture narrowed to the game flow.** Reopening the capture handle mid-session (to swap the kernel filter) can fail on some Npcap setups, which could stop capture right after a fight was detected — leaving the session empty, so uploads reported "nothing to upload yet". Capture is back to the known-good single broad filter plus the 64 MiB buffer (0.2.269), which already absorbs the bursts. The `capture_filter` diagnostic is kept, so uploaded logs still show the filter in use.
- The underlying packet loss on very busy machines is still best addressed by the larger buffer; a safer way to narrow the capture (without a mid-session handle reopen) is being worked out separately.

## Capture: narrow the packet filter to the game flow to stop dropped packets at the source (0.2.275)

- **The real fix for the packet loss behind unranked runs, unidentified enemies and the stuck overlay.** In auto-port mode the live capture used to ask the network driver for *every* TCP packet on your PC (`tcp`), which floods the capture buffer on a busy machine and drops a large share of the game's own packets. Now, as soon as the meter locks onto the game connection, it reopens the capture **narrowed to just that connection** (`tcp and host <game server> and port <game port>`), so the driver discards everything else before it ever reaches the buffer. Far fewer packets are dropped, so fights capture cleanly — which is what lets them rank, keeps enemies identified, and stops the overlay showing a fight that never ends.
- **It never leaves you blind.** If the narrow filter can't be applied, or the connection goes quiet (a zone change or disconnect), the capture automatically widens back to the broad filter and re-detects the new flow. The buffer-size safety net (0.2.269) still backs it up.
- The active filter is recorded in each log's capture quality (`capture_filter`), so an uploaded log shows whether it narrowed — the groundwork added in 0.2.272, now driving the fix.

## Boss progression: portraits, alphabetical order, and boss / difficulty / region / product filters (0.2.274)

- **The Boss progression tab now shows each boss's portrait** beside its name, and is **sorted alphabetically** by boss.
- **Filter it by boss, difficulty, region and product** — the same facet dropdowns the community logs use, populated from the server's live values.
- **New Region and Product columns**, so the same boss is broken out per region and game version instead of being merged together. Pairs with the server's per-region progression grouping and portrait lookup.

## Fix: the HiGHS solver is now bundled so community comparisons work on a clean Windows install (0.2.273)

- **Fixed "The HiGHS solver dependency is missing or unavailable" when generating community comparisons** (and in the gear/Daevanion optimizer) on the Windows installer and portable builds. The solver, HiGHS, is a C++ library, and its DLL needs the Microsoft Visual C++ runtime. The build only bundled the C runtime that Python itself needs, so on a PC without the "Visual C++ 2015–2022 Redistributable" the solver couldn't load — even though it worked on the machines that build the app, which have that runtime installed. The Windows build now bundles the C++ runtime (and the vendored HiGHS library) itself, so the solver loads on any Windows machine.
- **The build now fails loudly if the solver can't be bundled**, and the Windows build is checked to actually contain the C++ runtime, so this can't silently ship broken again.
- This takes effect once you're on the 0.2.273 Windows build (update from the in-app prompt, or reinstall). If you're stuck on an older build, installing Microsoft's "Visual C++ 2015–2022 Redistributable (x64)" also resolves it.

## Capture-filter diagnostics, 150% log pages, and cleaner community filters (0.2.272)

- **Diagnostics now record the active capture filter and whether the game flow was located** (`capture_filter`, `auto_port`, `flow_detected` in a log's capture quality). This is the groundwork for cutting packet loss: an uploaded log now reveals whether the capture ran the broad "all TCP" filter (which floods the buffer) or a narrow game-flow filter — so the fix can target the real cause. No behavior change yet; capture itself is unchanged this release.
- **The combat-log and combat-review pages now scale to 150%** (down from 200%), still full browser width.
- **Community combat logs:** the PvE view hides generic non-boss "Combat N" rows (PvP skirmishes are kept), and the Difficulty filter is sorted.

## Wider combat-log pages, correct uploader attribution, and per-encounter parties (0.2.271)

- **Community combat logs and the combat-review (log details) page now use the full browser width and render at 200% scale**, so the dense per-encounter tables, class/boss icons and the combat breakdown are far easier to read on a large monitor. Other pages are unchanged.
- **Your uploads attribute to you even when a fight was captured with heavy packet loss.** The uploader is now taken from your character's name as it appears in the log's own roster (matched by your official character id), not from the live combat-entity id — which can be an unnamed `#number` when the identity packets are dropped. Previously that left the log "Anonymous" even though the meter had detected you.
- **Each community-log encounter shows its own party**, not the whole log's combined roster. A session that chains several fights (e.g. a solo pull then a 5-player dungeon) no longer shows the dungeon group on the solo fight. Pairs with the server's per-encounter participants (0.2.90).
- **The log-details page shows only the selected encounter's players and builds**, instead of every player across a multi-encounter log — so you no longer see builds for characters who weren't in the fight you're looking at.

## Website: filterable community logs, class/boss icons, a hover read-out on the spread graph, and tidier log details (0.2.270)

- **Class-stats spread graph now reads out on hover.** Move the cursor across a class's spread and a tooltip shows the approximate DPS under it, which percentile band that is (bottom 25% → top 10%), and the class's own markers (median, 25th/75th/90th, best) with the nearest one highlighted, plus a guide line in the bar.
- **Best DPS, median gear score and median combat power on Class stats.** Added as columns in the cross-class comparison and to each class's detail. Medians show only where players reported those values (otherwise "—"), and pair with the server's 0.2.89 stats aggregate.
- **Community combat logs are filterable again — and then some.** The single boss search is replaced by dropdowns for mode (PvE/PvP), boss, difficulty, encounter type, region, product version and party size, populated from the server's live facets so only real values appear.
- **Class icons and boss portraits in the community table.** The party is shown as class icons (hover one for the player's name and class) instead of a names list, and each boss row shows the mob's portrait beside its name.
- **Log details open tidier.** On a shared log, the Automatic encounter context, Mapping coverage, Capture quality, Run timing / boss progression and Other parts sections now start collapsed, so the encounter and damage tables are front and centre; expand any section when you want its detail.

## Capture: a much larger buffer to stop dropped packets, and your name on logs you upload (0.2.269)

- **Bigger capture buffer — the real fix for dropped packets.** Busy fights (raids, big expeditions) burst far past the old 8 MiB kernel capture buffer, so a quarter to a half of packets were being dropped — which is why those fights stayed unranked and why many enemies showed up unidentified (their spawn packets were among the dropped). The capture now requests a **64 MiB** buffer, stepping down (32 / 16 / 8 MiB) until the backend accepts one. A larger buffer absorbs the bursts, so far fewer packets are lost; cleaner captures mean fights can actually rank and mobs keep their names. (Windows/Npcap; if the backend refuses a larger buffer the old default is used, as before.)
- **Your uploads show who you are.** A public log now records the uploading (local) player's name, so the website's community logs can show who shared each one. It's the character the meter is recording as you; if that isn't established, the log stays **Anonymous**. It's a label only — it never affects ranking — and existing logs are unchanged.
- Note: this helps *new* captures. It can't recover packets already lost in logs uploaded before this version, and a capture that still drops a large share stays correctly unranked.

## Ranking: a storage rollover or a few dropped packets no longer unranks a whole session (0.2.268)

- **The symptom.** Across the live server's uploaded logs, **every** fight was coming back unranked. Running the real eligibility gate over a sample of recent public uploads showed two reasons firing on essentially everything: `storage_boundary` on **100%** of fights and `capture_loss` on **98%** — the rest (open-world trash with no boss, PvP) is correctly unrankable.
- **Root cause — whole-session facts stamped on every fight.** Two pieces of evidence are cumulative over a capture session but were applied to each fight individually: (1) `storage_boundary` is set on every rolled-over archive part *and its continuation*, so any session long enough to roll storage over (all of them) marked every fight — even fights wholly captured within one part; (2) `pcap_dropped` is a running packet-drop counter since capture start, so one early buffer overflow unranked every later fight, including fights that lost nothing (the identical drop count appeared stamped on many different logs).
- **The fix — attribute loss per fight.** A fight that observed its **own** start and reached its **own** verified end (a kill, or a cleanly completed run) is wholly contained in its part, so a boundary at the part's edges no longer unranks it; a fight that was actually truncated (start or end outside the part) is still gated, as are partial captures. And dropped packets now use a **budget** (like the recovered frame-skip budget from 0.2.258): a handful is routine, only a material share of the session's packets counts as capture loss. Genuine per-event loss — a fatal decoder failure, abandoned payloads, discarded TCP payloads — still voids ranking on any nonzero count.
- **Honest scope.** This removes the *bogus* blanket exclusion so a clean, complete boss kill can rank — which was previously impossible. It does **not** paper over genuine capture loss: in the current sample every actual boss kill came from a session that dropped **26–51%** of its packets (a capture-performance problem, not a gate bug), so those stay correctly unranked until the capture itself keeps up. The gate change helps new, low-loss captures; the server re-derives eligibility on reindex, so existing logs are re-ranked when it updates.
- Regression-tested (a self-contained kill is spared `storage_boundary`; a truncated fight is still gated; small packet drops are tolerated while a material share still gates; genuine decoder/TCP loss still gates).

## Optimizer: never hang, and say so clearly when the solver is missing (0.2.267)

- **The symptom.** On some imported characters the PvE build optimizer froze mid-run — e.g. stuck at **"stat weights: timing simulations 3/4"** — and never finished. Separately, **"Contribute a community comparison"** failed with *"RuntimeError: The HiGHS solver dependency is missing or unavailable."*
- **Root cause — the freeze.** The optimizer runs a damage simulation for each candidate. A kit skill's hook can land another hit at the *same instant* (an on-hit proc), and with extreme imported gear a proc can keep re-triggering on its own hit, scheduling same-instant work without end. That spun the simulator forever (or overflowed the stack), so the whole optimize hung at whatever phase was running — most visibly the stat-weight timing simulations.
- **The fix — the simulator always terminates.** Three independent safety caps now bound every simulation: the synchronous on-hit recursion depth, the number of same-instant events drained at once, and a last-resort per-run wall-clock. A healthy fight never comes close to any of them (they sit far above a real 3-minute parse); a pathological build now ends with a bounded result flagged as degenerate instead of freezing the app. This is build-independent — it protects against this whole class of hang, not one gear set.
- **Root cause — the solver error.** The Daevanion/skill-point step uses the in-process **HiGHS** solver (`highspy`). It's bundled in the installer and portable builds, but a from-source install can miss it. Nothing checked for it until deep in the run, so a missing solver looked like a stall.
- **The fix — fail fast with guidance.** The optimize now checks the solver **before** the long rotation/stat-weight search and, if it's missing, stops immediately with an actionable message (*install `highspy`, or reinstall the app*) instead of appearing to hang. The community-comparison path already reported this; both now point at the exact fix.
- Regression-tested (a self-triggering hook terminates and is flagged; a normal fight never trips the caps; the optimize fails fast with guidance when HiGHS is unavailable). If the optimizer froze for you before, update and re-run; if you installed from source and see the solver message, run `pip install highspy`.

## Spiritmaster: the one-spirit-at-a-time rollup now works on non-English clients (0.2.266)

- **The gap.** The 0.2.265 rule that folds a replaced basic spirit into its owner identified the basic spirits (Fire / Water / Wind / Earth) and the coexisting Ancient Spirit by the summoned pet's **name** — and those names were taken from the English game tables. On a client in another language the pet's name comes through localized, so it didn't match, and the one-at-a-time replacement quietly fell back to the 8s idle rule (the stale basic-spirit rows a non-English Spiritmaster cycles through took up to 8s to clear instead of folding in at once).
- **The fix.** A summon is now classified by the **skill IDs it attacks with** — which are numeric and the same in every locale — resolved against the client's shipped skill table. A Fire/Water/Wind/Earth spirit's own attacks mark it a basic spirit (so a newer one replacing it folds the old one in immediately); the Ancient Spirit's attacks mark it the coexisting exception. The pet's displayed name is kept only as a fallback until an identifying skill is seen. So the replacement rule now behaves the same on every language client, not just English.
- Live-view only (`CombatSession._summary`); stored and already-uploaded logs are unchanged. Regression-tested (basic spirits classified by their attack skills, and the replacement folds a just-replaced spirit even when its name is non-English and does not match the English set; the English name path still works as a fallback).

## Spiritmaster: a de-spawned spirit's damage stays on its owner instead of falling off the list (0.2.265)

- **The symptom.** With **"combine pets with owner" unchecked**, a Spiritmaster's spirits each get their own row — but a Spiritmaster cycles through many short-lived spirits, and once a spirit de-spawned its row went quiet and, in a busy fight, scrolled past the overlay's row cap. Its damage dropped out of view and was **not rolled into the owner**, so the Spiritmaster's visible total kept shedding the contribution of every spirit it had already dismissed.
- **Root cause.** The live view only ever collapsed a pet into its owner when "combine pets" was **on**. With it off, every summon stayed a standalone row for the rest of the fight — including the dozens a Spiritmaster had already de-spawned — and those dead rows competed for the limited overlay slots with the live ones.
- **The fix — idle de-spawn.** With pets shown separately, a summon that has **gone quiet long enough to be de-spawned** (idle ≥ `PET_DESPAWN_IDLE_MS`, 8s) now folds back into its owner, so its damage stays counted on the Spiritmaster and the stale row disappears. The owner's **still-active** spirits keep their own rows — only idle/de-spawned ones fold in — so you still see what's currently out. With "combine pets" **on**, every spirit folds into the owner exactly as before.
- **The fix — one basic spirit at a time.** A Spiritmaster can only have **one basic spirit** (Fire / Water / Wind / Earth) out at once, and summoning a new one replaces the last. So the moment a newer basic spirit appears, the one it replaced is folded into the owner **immediately** — it doesn't have to go idle first. The spirits cycle far faster than the 8s idle window (a real Vakron fight churned ~45 basic spirits in 147s, a new one every ~3s), so without this several just-replaced basic-spirit rows would pile up at once; now only the **current** basic spirit keeps its own row. **Ancient Spirit** is the one spirit that can be out alongside a basic spirit, so it is exempt from the one-at-a-time replacement and keeps its row until it idles out. The basic spirits are identified from the Spiritmaster's own summon skills, so the rule stays tied to that class.
- **Scope.** This is a live-meter / overlay summary change (`CombatSession._summary`, the packet path the overlay and app read). It affects the live view and future captures; already-uploaded shared logs are served from their stored segments (`to_a2log`, which builds its own entities and is untouched) and are unchanged. Regression-tested (a de-spawned spirit folds into the owner while an active spirit stays its own row; a basic spirit folds in the instant a newer one replaces it, even within the idle window; Ancient Spirit stays out alongside the current basic spirit; still-active pets don't over-fold before the threshold; combine-on still folds everything).

## Encounters: split a dungeon run into one encounter per boss, not one long fight (0.2.264)

- **The symptom.** In a dungeon run, after finishing one boss the meter kept the next boss in the **same** encounter, so a mini-boss and the boss after it showed up as one long continuous fight instead of two encounters.
- **Root cause.** A new encounter was only ever cut on a **120s damage gap**, a wipe, or a leash/reset — a clean **boss kill never ended the encounter**. In a continuous run (trash and travel between bosses, no two-minute lull), consecutive bosses collapsed into one segment. In the shared log, Watchdog Kwapo died and the next boss was engaged **117 seconds later** — just under the 120s threshold — so the two bosses stayed merged.
- **The fix.** A boss / mini-boss **kill now ends its encounter**: when the next boss is engaged after a kill in the same run, it starts a fresh encounter, so each boss is its own segment regardless of how little time passed between them. The split is gated so it never fires twice (a kill already closed by a wipe, reset, finish or run change doesn't add a second split) and never cuts a single continuous boss fight (the kill must come before the next boss is engaged). A trash mob already being fought before the kill — promoted to a "major" engagement only later — never splits the fight it belonged to.
- Regression-tested: two bosses killed back-to-back with no lull become two encounters; a single boss fought straight through to the kill stays one encounter; the existing wipe / leash / battle-rez boundaries are unchanged.

## Upload: send the whole recording, and view it stitched back together (0.2.263)

- **The symptom.** Uploading a long session that had rolled across a storage boundary into parts failed with `upload refused (400): Combined recording reviews cannot be uploaded; upload the original source parts` — the recording never reached the server. And even when parts did upload, a shared link showed only one fragment, so an encounter split across a storage boundary looked incomplete.
- **Root cause.** The whole-recording Upload (0.2.252) stitched the parts into one **combined recording** client-side and uploaded *that*. A combined recording is a reconstructed *review*; the server refuses an uploader's stitched review (it can't authenticate it) and instead stores the **real source parts** so each one can be verified and ranked, then stitches them back on demand. The client wasn't sending the parts, and the viewer wasn't showing the server's stitched result by default.
- **The fix — click Upload, send everything.** Upload now reliably sends **every raw source part** (the live current part plus each earlier closed part). The server links them under one recording by archive id and reconstructs the complete recording — every run and encounter, rejoined across the storage boundaries — so nothing is dropped and each part still counts for rankings. If an earlier part can't be sent, the upload still succeeds and tells you how many parts will go up on the next attempt.
- **The fix — view the whole thing.** Opening any part of a multi-part recording now shows the **complete stitched recording as the main view** (with one click back to a single part, which keeps that part's own rankings). This works for your own **unlisted and private** recordings — the default upload visibility — not just public ones (paired server release). It degrades gracefully: an older server, a missing part, or a very large archive simply leaves you on the single part.
- The combined recording stays unranked by itself (a reconstructed review isn't a verified single capture); ranking still comes from the individual parts. Regression-tested (Upload sends the source parts and never a stitched review; the viewer auto-opens the combined recording and falls back cleanly; single-part and missing-part uploads unchanged).

## Overlay: auto-contrast the text to your background image (0.2.262)

- When you set a background image for the overlay, the text can now adapt to it so it stays readable — no more hunting through the colour pickers. **Settings → Overlay → Overlay background → Auto-contrast text to image:**
  - **Dynamic (per-pixel blend):** each glyph is painted as the inverse of whatever is directly behind it (`mix-blend-mode: difference`), computed per-pixel and updated live — white over dark areas, dark over light.
  - **By brightness (computed):** samples the image's **WCAG relative luminance** (`0.2126·R + 0.7152·G + 0.0722·B` on linearized sRGB, with the Darken slider folded in) and sets one solid light-or-dark text colour for guaranteed contrast on any image, including flat mid-tones.
- It reads **only the overlay's own background image**, not the live game behind a transparent window (the OS composites the game after the page renders, out of CSS/canvas reach) — so it pairs with a background image, which also hides the game clutter behind the panel. Off by default; your own text colours are restored when you switch it off, and it rides the overlay look presets.
- This is a CSS/canvas rendering change that can't be exercised headless, so verify the final look on the Windows overlay. Regression-tested (the setting defaults off and validates its three modes; the overlay drives both the blend class and the computed-luminance colour; the settings page offers and saves it).

## Encounters: one boss fight is no longer split into dozens of phantom "attempts" (0.2.261)

- **The symptom.** A single dungeon/world/abyss boss fight showed up as many separate encounters — one Argo pull appeared as 5 segments; the leaderboard counted a boss (e.g. Vakron) with 86 "attempts", 2 kills and 84 "unknown". Because each fragment started mid-fight and never saw the boss go from full HP to death, **every fragment was partial and unranked** — which is why Completed-run speed, best wipe HP, fastest kill, Class performance and the matched comparisons were all empty.
- **Root cause (confirmed from a real log).** The meter starts a fresh "attempt" when an engaged boss is seen back at **full HP** — the intended signal for a leash/wipe-runback. But a boss's HP packets are **sparse and erratic**: stale or over-max readings (one Argo sample read 808M against a 276M max) make the boss briefly read "full" *while the party is still hitting it*. In the shared log the Argo fight had **747 hits with a maximum 3.8s gap in damage** — completely continuous — yet was split into 5 segments, because each spurious "full" reading (often right after a player death/revive) looked like a reset. Packet timestamps are monotonic capture-order, so this is not a timestamp reorder to filter; it is a spurious *value* during unbroken combat.
- **The fix.** A boss climbing back to full now counts as a leash/reset **only after a real lull in our damage to it** (≥ 26s, tunable via `RESET_LULL_MS`). That sits well above the observed continuous-combat gap (max 3.8s) and short mechanic pauses, while a genuine wipe or leash stops the party's damage (everyone dead, or ran out of range) for well beyond it before the boss is seen at full; a spurious reading mid-fight — and a battle-rez where others keep hitting — no longer splits the encounter. Erratic readings are still recorded in the event log; they just don't start a new attempt. One continuous fight stays one encounter, so a complete capture (boss full → dead in one segment) can rank again.
- Regression-tested against the observed pattern (a "full" reading during continuous combat does not reset; a return to full after a real damage lull still does), and all existing leash/wipe/battle-rez boundary tests still pass.
- Note: open-world/field bosses that are tagged mid-fight (no instance entry, boss never seen at full at the start) remain a separate eligibility question, tracked for a follow-up.

## Live meter: keep up during big boss fights, and show when it is catching up (0.2.260)

- **The symptom.** On a major world / abyss / field boss with a full raid (e.g. Argo), the live meter fell behind — party members were slow to appear and the boss's defeat only registered a while after the fight actually ended. It was never losing data (the final totals are always correct); the *live view* was just lagging real time, then draining once combat stopped.
- **Why.** One thread decodes packets one at a time, and a heavy fight enqueues them faster than it drains. Two things made the decoder slower exactly when it was busiest: it did its per-packet bookkeeping (run-save / rollover / checkpoint, each taking the shared lock) once **per packet**, and the live-view snapshot — a full recompute over every event in the fight — holds that **same lock**, so a long fight's ever-costlier recompute was stealing up to half the decoder's time. High ping makes it worse (more out-of-order TCP to reassemble).
- **The fix (only when it's needed).** When — and only when — a backlog builds up during a heavy fight, the decoder switches to draining the burst in a **batch** and doing the per-burst bookkeeping once per batch instead of once per packet, and the costly live-snapshot recompute **steps aside** (refreshing a little less often) so the decoder reclaims the shared lock and drains the queue. **Normal encounters and dungeons are unchanged** — they stay on the proven one-packet-at-a-time path with the full-cadence snapshot, exactly as before; batching engages only once the queue is genuinely backed up. Each packet's own decode still takes the lock individually, so the display keeps updating between packets. Net: the live view keeps pace through far bigger fights, and party members show up promptly.
- **"Catching up" indicator.** When the decoder is behind during a burst, the meter (app and overlay) now says it is **catching up** and how deep the queue is, instead of looking frozen. Final totals are unaffected — the backlog is drained, never dropped.
- **Capture-stability fix riding along.** A recovered decode skip (now routine, since a perfect frame stream isn't achievable) was writing its error history to the same key the numeric `processing_errors` counter uses. After any skip, the next transient hiccup hit `list + 1` and **stopped capture**. The error history now has its own key, so a routine skip can no longer take capture down — and the `processing_errors` health counter is numeric again for diagnostics. Regression-tested.

## Overlay: event notifications (rift / Shugo / world bosses) now show, because the region reaches the overlay (0.2.259)

- **The bug.** The overlay's regional event strip never appeared — and so its chime never fired at event time — even though the in-app **Test** button played the sound fine. The strip only shows once a region is chosen on the Timers page, but that region was saved **only to `localStorage`**, and the overlay is a separate native window that does not share the Timers page's `localStorage`. Every *other* overlay setting already travels through the app server's `/api/ui`; the region was the lone exception, so the overlay always read an empty region and hid the strip.
- **The fix.** Picking a region on the Timers page now also mirrors it to the server (`/api/ui`), and the overlay reads the region from the same settings feed it already uses for everything else (falling back to `localStorage` for the in-app view). With a region present, the strip shows the next rift / Shugo Festival / Dimensional Invasion / siege / world-boss window when it is active or within 15 minutes, exactly as the Timers page forecasts.
- **About the sound.** The overlay chime is still opt-in — enable **"Play a sound when an event notification appears"** in Settings (the in-app Test button only previews the sound; it does not enable it). Once that is on *and* a region is set, the chime fires as each event enters the strip.
- Pick your region on the Timers page once and the overlay strip follows. Regression-tested (server defaults/accepts the region, the Timers page mirrors it, the overlay reads it).

## Ranking: a recovered frame-skip no longer unranks a whole session (0.2.258)

- **The bug.** Nothing was coming in as ranked, on any content. A fight is ranking-eligible only if **zero** completeness checks trip, and one check (`capture_loss`) fired on essentially every session: when the decoder skips a malformed or over-limit compressed frame it logs *"capture continues"* — a benign, recovered skip — but it was incrementing the same `decoder_errors` / `capture_errors` counters the gate treats as fatal loss. The gate trips on `any(counter > 0)`, so **a single recovered skip anywhere in a session unranked every fight in it**. A perfect frame/packet stream is not achievable, so in practice this was always-on.
- **The fix.** Recovered skips (a malformed/over-limit compressed frame, or a single unsupported packet the decoder skips and continues past) now increment their own informational `recovered_frame_skips` counter instead of the loss counters. Ranking tolerates them up to a **material threshold** — more than 200 skipped frames, or 2% of the packets received, whichever is larger — beyond which the capture is genuinely incomplete and still won't rank. **Genuine loss still gates ranking**: a fatal decoder failure, driver-dropped packets, abandoned payloads, TCP loss and validation discards are unchanged.
- **Scope.** This is a completeness/eligibility change only; it does not touch authenticity. It applies to new captures (the recovered-skip count is recorded going forward), and because the server re-computes eligibility from the capture evidence the client sends, both the live per-fight rank badge and the uploaded-log leaderboard start ranking normal captures again. Dummies and bossless pulls remain unranked by design (no boss start/death to verify). Regression-tested.

## Gladiator: fix the MP-starved rotation so Rending Blow weaves at its real rate (0.2.257)

- **The residual.** A real Gladiator dummy parse weaves **Rending Blow at ~1.9/s (~14.5% of damage)** and the basic-attack string at a similar rate, and uses **no** crowd-control / gap-closers (Ankle Slice, Rush Strike, Mocking Blade, Leaping Slam, Crushing Wave). The model instead cast Rending Blow at ~4% and sprinkled in those CC skills — because the rotation had **no modelled MP sustain**: Rending Blow costs ~96 MP, nothing restored it, so MP pinned at 0 and Rending was skipped, and when it was skipped the engine reached the non-restoring CC skills *before* the MP-restoring basic string.
- **The fix.** The basic-attack weapon string now **restores MP** (standard melee sustain), and in the rotation it **out-prioritises the low-DPS crowd-control skills** — so when Rending Blow has drained MP, the engine casts the basic string (refilling MP) instead of a CC skill, and Rending weaves back in. On a dummy the CC skills now carry ~0% (matching the parse), and Rending Blow rises from ~4% to a real share.
- Effect: the Gladiator's modelled dummy rotation tracks the parse far better (Overhead Slam + Upward Strike core, Rending Blow + basic-string weave, Ruinous Blow and Murderous Burst), modelled DPS ticks up, and Combat Speed stays at the top of the stat ranking. The remaining Overhead-vs-parse gap is the median loadout's low combat speed (your own geared character casts faster, closing it). Regression-tested.

## Optimizer: calibrate every class from community parses — add the skills the catalog hides (0.2.256)

- **The systemic bug, all classes.** metabot's build page lists 35 skills per class, but the game logs several real skills under their own id that metabot only names inside a *parent* skill's specialization text — a chain (`Adds [X] Chain Skill`), an "on landing [X]" variant, or an unlisted basic-combo step. A hand-written kit that modelled the parent directly **silently dropped** that chain/variant, and the optimizer never saw it. Measured against community level-45 parses, the dropped damage was **18–42% of a class's output** (chanter worst, then spiritmaster, templar, assassin, cleric). Because the missing nukes weren't there, the model **over-weighted the filler** that expanded to fill their place (e.g. assassin Savage Roar modelled at 27% of damage vs ~5% real).
- **Chain finishers are finishers, not taps — raised 0.85× → 1.5× for every class.** `Adds [X] Chain Skill` follow-ups were modelled at a flat placeholder; community parses measured them at **1.38–2.1×** the base (chanter Piercing Strike 1.65×, sorcerer Winter's Illusion 1.86×, ranger Shackling Arrow 1.38×, plus the Gladiator 2.1× from 0.2.254). The shared default is now 1.5×.
- **Chanter** (was the worst, ~40% unmodelled): **Piercing Strike** (the Dark Crush chain, ~22% of real damage) and **Bursting Blow** (the Incandescent Blow variant, ~15%) were both dropped; they are now modelled at their measured **1.65×** and **2.23×**. Modelled dummy DPS rises ~13% and **Illusion / Cooldown jumps to #2 in the stat ranking** (the Dark Crush→Piercing chain is cooldown-bound).
- **Cleric**: **Divine Punishment** (Judgment Thunder's companion strike, ~11%) was dropped — now rides every Judgment at its measured **1.09×**; **Discharge** uses the raised chain coefficient; Judgment Thunder is given a cadence so it is not spammed as a bare filler. Modelled DPS rises ~14% and the Judgment/Divine-Punishment/Condemnation/Bolt shares track the parse.
- **Assassin**: the **Quick Slice basic combo** (Swift Slice 0.67×, Breaking Slice 0.76×, ~13% of real damage) was dropped, and **Savage Roar** was a second always-on filler spammed to ~27% of damage. Savage Roar is demoted to a cadenced Insignia-upkeep skill (~5% real) and the Quick Slice combo is the filler. Modelled DPS rises ~23% and Critical leads the ranking.
- **Templar**: the **Vicious Strike combo** (Decisive 1.20×, Desperate 1.54×) is modelled. Punishing Strike (~13%, undocumented parent mechanic) and the Pummel filler's magnitude are **flagged** for a gear-matched capture rather than guessed.
- **Ranger / Spiritmaster / Sorcerer** get the raised chain coefficient; ranger was already close to its parse, spiritmaster already models its pet stream, and sorcerer is the reference class.
- Every coefficient above is measured from a real parse (non-crit damage per hit, which cancels crit-rate and gear). The remaining gaps — templar Punishing Strike, assassin Savage Smash / Back Kick, spiritmaster per-spirit pets — are documented in [Methodology → catalog gaps](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/methodology.md) with their measured ratios, for a future gear-matched calibration. Regression tests cover the new skills and the chain coefficient.

## Gladiator: model Ruinous Blow's multi-hit (lifts Cooldown Reduction) (0.2.255)

- Building on 0.2.254: **Ruinous Blow lands as a multi-strike** (~4 raw hits per cast in a real parse, ~7.7% of damage), but the model treated it as a single hit — so it was undervalued and, because it is the Gladiator's main cooldown-bound nuke, it **undervalued Cooldown Reduction / Illusion**. It is now modelled as ~3 full-coefficient strikes, landing at its measured ~7.7% share.
- Effect: Ruinous Blow's modelled share rises from ~2.5% to ~7.9% (matching the parse), and **Cooldown Reduction's and Illusion's stat weights roughly double**. Combat Speed still leads the ranking — the Gladiator rotation is genuinely combat-speed-bound at ~7 attacks/s — but Cooldown is no longer near-zero.

## Damage optimizer: fix the DPS underestimate and stat ranking (0.2.254)

- **The stat ranking was missing stats, for every class.** `Precision` and `Freedom` were never evaluated — Precision (a crit stat) simply never appeared in the priority list. Both are now ranked for all eight classes.
- **Chain follow-ups were undervalued everywhere.** Every class kit modelled a chain skill at a flat **0.60×** the base hit — an uncalibrated placeholder. A real Gladiator dummy parse measured a chain (Upward Strike) at **~2.1×** the base, i.e. the single biggest hit in the rotation. The shared default is raised to **0.85×** as a conservative class-agnostic estimate, marked in each kit as pending a per-class parse to measure the true value.
- **Gladiator is recalibrated against a real parse.** The model estimated ~25K dummy DPS where a real parse was ~41K, and misranked tempo/crit stats. Root causes, all fixed:
  - **Upward Strike** (the Overhead Slam chain, ~27% of real damage) was modelled at 0.60× Overhead; it is really ~2.1×. It is now the top hit, following ~half of Overhead Slams (measured).
  - **The basic-attack combo** (Smashing Blow, ~15% of real damage) was not modelled at all — the kit used Keen Strike as filler, which a real parse barely casts. A basic combo is now the filler, at its measured ~0.54× Overhead.
  - **Overhead Slam** was gated behind sparse knockdown windows and a dead `knockdown_uses` constant; on a breakable training target it is available and spammed (~1.5/s, measured), as in the parse.
  - **Murderous Burst** over-procced (≈12% modelled vs ≈5% real); an internal cooldown gates it to the measured rate.
  - The rotation now leads with Overhead Slam + Upward Strike + the Rending Blow / basic-combo weave instead of spamming crowd-control skills for damage.
- Net: modelled Gladiator dummy DPS rises ~60% (tracking the real parse once scaled to your gear), the damage shares track the parse, and **Combat Speed rises to the top of the stat ranking** (the rotation is combat-speed-bound at ~7 attacks/s). The non-Gladiator chain change is an estimate; send a dummy parse for any class to calibrate it the same way. Regression tests cover the ranking additions, the chain default, and the Gladiator shares.

## Live meter: show one row per player when their actor ID changes mid-fight (0.2.253)

- **The bug.** When you die and revive — or an instance mechanic swaps your character — the game hands you a **new combat actor ID**. The live meter keyed each row by actor ID, so your damage before the swap and after it landed on **two rows with the same name** ("Spirited" 15% and "Spirited" 10%), and the overlay had to warn that matching names have separate actor IDs. (Reported on a run where the player died exactly when the second "Spirited" row appeared.)
- **Your own character — authoritative.** The engine records the local-player ID on every captured record and re-acquires it after a tele/port/revive, so the live view now folds **every ID the engine confirmed as yours** into a single "you" row. This never guesses from names, so a different player who happens to share your name is never counted as you.
- **Party members — a careful behavioural match (as suggested).** For other players, where there is no authoritative self-link, re-registered IDs are correlated only when all three hold: the **same player name**, a **compatible class** (the same skills imply the same class — a class *conflict* blocks the merge), and **activity that never overlaps** (a hand-off: the old ID goes silent exactly when the new one appears). Two different players who share a name but trade blows **at the same time** are left as separate rows — the overlap is the tell that they are two people, not one re-registered character. These inferred merges are flagged, and the overlay notes when a row was combined this way.
- Why not merge on skills alone: skills identify a *class*, not an individual, so two players of the same class would wrongly merge. The authoritative local-ID link plus the name + class + non-overlapping-timing rule is the reliable version. Saved/uploaded logs are unaffected (they already key players by server + character ID). Regression tests cover your own re-registration, a party member's, and two concurrent same-name players staying separate.

## Upload now sends the whole session, not just the latest part (0.2.252)

- **The bug.** When a long run crosses a storage boundary, the live session is flushed to a numbered "part" on disk and a fresh one continues (this is the memory flush that also resets the live view). **Upload** sent only the *current* in-memory part, so pressing it after a rollover shared just the latest fragment — the earlier encounters, saved safely on disk as earlier parts, were left out. Confirmed from a real public log titled "…·Part 2": it held a single 17-second fight (records 30973–31312), while Part 1 (the first ~30,972 records) never reached that upload. The excessive splitting that made this common was the summon/re-registration reset storm — fixed in 0.2.249–0.2.251 — so normal runs now stay in one part; this fixes the genuinely long run that still legitimately rolls over.
- **The fix.** Upload now stitches the current part together with the earlier **closed** parts of the same recording (matched by archive id on disk) into **one combined recording**, so a single share link holds every encounter. The parts' continuity metadata is already recorded on rollover, so no re-capture or re-finalizing is needed — the live current part chains straight onto the saved ones.
- **Graceful fallback.** When the parts can't be merged into one — more than 32 parts, more than 200 encounters, over the 64 MiB review cap, or an earlier part was pruned off disk — Upload instead uploads every part individually; the server groups them under one recording by archive id (and offers a combined server-side review), so nothing is dropped. A single-part session (the normal case) uploads exactly as before.
- A combined recording is a *review* of linked parts: it's marked reconstructed and is **not** itself leaderboard-ranked (per-part rankings aren't inherited across a storage boundary). Save/Export still write the current part only; this change is scoped to the Upload button. Regression tests cover the stitch, the single-part passthrough, and the missing-part fallback.

## Really fix the Start/Stop button showing "Start" at launch (0.2.251)

- **Root cause (the 0.2.250 cadence tweak wasn't enough).** The Live Meter is the app's *default* route, so at launch `location.hash` is empty (`""`) while the meter page is already mounted. The status-poll that keeps the Start/Stop button in sync guarded on `location.hash.startsWith("#/meter")` — which is **false** for an empty hash — so its very first tick returned *before rescheduling* and the poll loop **died**. The button stayed on its pre-auto-start "Start" render until you switched tabs (which sets the hash and re-mounts the page, reviving the poll) — exactly the "switching tabs fixes it" behavior.
- The poll now detects the meter page the same way the router does (an empty hash counts as the meter route), so the loop stays alive from launch and the button flips to **Stop** as soon as the meter auto-starts — matching the overlay, with no tab switch needed. It still stops polling when you navigate to another page.

## Pets never count as players, and the Start/Stop button syncs at launch (0.2.250)

- **Pets are their own bucket — they never add to the party count.** Building on 0.2.249, the rollover's player bound now *excludes* spawned entities entirely: anything with a spawn mob code (a summon, pet or turret) contributes **nothing** to the player total, whether or not its owner link has resolved yet. Once the link does resolve, the pet's damage attributes to its owner (as the live meter and saved logs already do). So a pet class' constant spawn/despawn churn can never inflate the player count or trip the reset — not even by one. (0.2.249 collapsed owner-linked pets to the owner; this also covers named, not-yet-linked summons that `all`/`auto` scope would otherwise have counted.)
- **Start/Stop button matches the overlay at launch.** The meter auto-starts ~1.6s after launch; the app's Live Meter button polled only every 1.2s, so for a moment it showed **Start** while the overlay already showed **Stop**. The Live Meter page now polls every 300ms for its first few seconds, so the button catches the auto-start as promptly as the overlay and the two agree.
- No change to how pet damage is logged: owner-linked pet damage is already folded into the owner in saved and uploaded logs (pets are recorded as `kind:"pet"` with their owner), so the server already counts it toward the player.

## Fix the live meter resetting mid-fight on summon-heavy expeditions (0.2.249)

- **Vakron Sky Island (and similar) reset the overlay's DPS over and over during the fight.** The storage rollover — a memory flush that also resets the live view — is tripped when too many distinct *players* are retained (a 48-player bound, meant to catch huge open-world crowds). That bound was counting raw **entity ids**, so two things inflated it on a long instance: a class spawning a **fresh-id summon/pet on every cast**, and party members **re-registering under a new id** after a death or a phase teleport. The same five-person party looked like dozens of players, tripped the bound, flushed a part, and reset the meter — 336 times in the reported run.
- The bound now counts distinct **player identities**: a summon/pet counts as its owner, and a player counts as its name (so a new id for the same character is the same player). Five players stay five, no matter how many summon ids or re-registrations churn through.
- This is the id-churn sibling of the 0.2.243 fix (which stopped *epoch* churn from inflating the same bound after phase teleports). Regression test added for summon spam + re-registration.

## Anonymous diagnostics beacons: fill catalog gaps and catch meter regressions (0.2.248)

- Two tiny, anonymous, **opt-out (on by default)** beacons after a fight, alongside the existing enemy-HP/heartbeat ones. They carry **no** account, character, server, IP or combat-log data — only a per-install rotating token (from the local, never-sent install salt), the client/game version, a coarse region, and small integers:
  - **unknown-ids** — the NPC mob codes and skill ids a session used that the **shipped catalog can't name yet** (new content whose id→name tables upstream hasn't published, e.g. the `295xxxx` range). The server ranks these so catalog gaps get filled from what players actually encounter. Deduped per id + game build, so each code is reported at most once per build.
  - **capture-health** — a whitelist of capture-pipeline counters (rollover parts saved, decoder/processing/capture errors, dropped-packet totals, …) from a finished session, so regressions like a meter that rolls over and resets mid-fight surface in aggregate across users instead of one shared diagnostics zip at a time. Sent once per session, on the final save.
- A single Settings → Recording toggle, **"Share anonymous diagnostics…"**, turns both off. Best-effort and silent: a failure (or a server without the endpoint) simply means no contribution and never affects capture or the app. Mirrors the enemy-HP reporter's privacy model exactly.

## Show real names for NPCs the catalog hasn't mapped yet, from the community overlay (0.2.247)

- New-content NPCs the bundled catalog doesn't map (e.g. the `295xxxx` range from Product 2.0.6.0) showed as a bare `#<code>`, because the game packets carry only the numeric mob code and the upstream id→name table hadn't published those ids. The log server's `aion2logs portraits` job now harvests the current display name by id from the id-keyed community database (server 0.2.83), and this release consumes those names as a **fallback behind the curated table**:
  - The client library's `npc_info`/`npc_name` now resolve an unmapped id to its scraped community name (marked `community`), so backend-produced labels — meter, overlay, saved logs, the server's leaderboards and boss status — can show a real name instead of `#<code>`. A name-less overlay entry never invents an NPC; only a real scraped name resolves an unknown id, and a curated name/portrait always wins.
  - The web UI's community overlay (`npc-portraits.js`) now also loads names into `window.A2CommunityNames`, and the combat review swaps a `#<code>` label for the community name when one is known.
- Community-sourced and id-matched, not official or id-verified; this is a display fallback only and the curated bundled table stays primary. (Rendering the names on the public site and the live meter also needs the server to publish them on `/api/v1/npc-portraits` and to pick up this library version — a paired server release.)

## Wire two more global hotkey actions: Open Settings and Screenshot lock (0.2.246)

- Two previously-unbindable global-hotkey actions are now wired: **Open the Settings page** (opens the app on its Settings route, not just the window) and **Screenshot lock** (toggles the overlay's screenshot freeze). Both appear in Settings → Global hotkeys like the others; unbound by default.
- Screenshot lock needed a faster path than the ~10s settings sync, because a *locked* overlay stops its meter poll and so can't be reached to unlock. A global hotkey fires in the app process and can't call the separate overlay window directly, so the app now bumps a one-shot counter (`/api/overlay/commands`) and the overlay watches it on a light ~1s command poll that keeps running even while locked — so the same key locks and unlocks within about a second.
- As before, global hotkeys are Windows-only (they work even while the game is focused) and inert until you assign keys; nothing changes for anyone who hasn't bound them.

## Optional: update your community-rank badge live after each fight (0.2.245)

- The overlay's community-rank badge (e.g. "World Top 8%") fills after an upload — until now only when you pressed **Upload** or on quit. A new overlay setting, **"Update the rank live after each fight"** (off by default), refreshes it during play: once a **ranked** fight has paused, the client uploads that encounter **unlisted** and re-fetches your standing, so the badge keeps up without a manual upload.
- Tightly bounded and private-by-default: it only runs when you turn it on **and** the rank badge is on **and** a share server is set; it waits until combat has been idle a few seconds (a fight ended), uploads at most once every 20s, runs one refresh at a time on a background worker, and **only uploads ranked-eligible fights** — trash pulls are never uploaded and never clear a standing you already earned. All best-effort and guarded, so it never disturbs capture.

## Optional: show each player's server (world) name on the live meter (0.2.244)

- A new Live Meter / Combat records setting — **"Show each player's server (world) name next to their name"**, **off by default** — labels every row (you and party members) with their home world, e.g. `Me · Nezekan`. The id→world name comes from the official server list already used for region detection (0.2.242); if it hasn't resolved, the **Retry region detection** button fills it in.
- The live snapshot now carries each player's home **server id** (from the party roster, or your profile for yourself), and the name is resolved per row only while the option is on — so turning it off removes the labels immediately and nothing is added when a server can't be matched.

## Fix the live meter resetting repeatedly during long instance fights (0.2.243)

- **Symptom:** during sustained runs (e.g. a Krao expedition) the live meter kept zeroing itself mid-fight. A capture showed **997 storage rollovers** in one session — each rollover flushes a part and starts a fresh live view, so the totals reset again and again.
- **Cause:** in-instance phase teleports flip the engine's zone-reset signal, which advances the identity *epoch*. The rollover's memory-bound counters — "distinct players" and "segments" retained — were keyed on `(epoch, …)`, so the same small party looked like dozens of new players and hundreds of new segments as the epoch churned, tripping the 48-player rollover over and over.
- **Fix:** those counters now measure real combat volume — distinct party **actors** and genuine **segments** (a manual split, a PvE/PvP switch, or a lull longer than the segment gap) — independent of epoch. Epoch churn no longer forces rollovers, so the live view holds through a long fight; genuine large fights (many real players / segments) and the hard record/telemetry caps still bound memory and roll over as before. These counters are used only for the rollover decision, so nothing in analysis, segmentation or saved logs changes.

## Capture your world/server name, and a "retry region detection" button (0.2.242)

- **World/server name is now captured, not just the ID.** The app already resolved your region from your recorded server ID against the official server list; it now also keeps that list's **world name** per server, so recordings carry it (`meta.server_name` and per-player `server_name`). The Live Meter page shows it next to the region and beside your identity (e.g. "server 2102 (Nezekan)"), and the shared combat view shows it beside each player's server ID. It's hotlinked from the official list and omitted cleanly when a server has no published name.
- **Retry region detection.** Region resolution runs once at launch and can fail if you were offline or the official source was blocked. A **Retry region detection** button now appears on the Live Meter page when that lookup failed; it re-fetches the region and world list immediately (bypassing the cache), and the region/world fill in here when it resolves — no app restart needed. It stays hidden when the lookup succeeded or is still in progress.
- Because region is derived entirely from the server ID, resolving it here is also what makes the **Region** community-ranking scope available; the recording never needs to carry a region directly.

## Crafting: proficiency shown as tier + level, correct names and caps (0.2.241)

- **Fixed the proficiency requirement.** A recipe now reads as a **tier plus the level within that tier** instead of a single absolute number. Proficiency runs 50 levels per tier — Novice 1–50, Professional 51–100, Expert 101–150, Master 151–200 — so the *Star Dragon Lord Longsword* (source level 55) now correctly reads **Professional level 5** (55 − 50), not "intermediate mastery 55". The recipe list, the detail header, the "can you craft this" standing and the success-rate line all use this throughout.
- **Correct tier names.** The "your mastery" tier dropdown now shows the in-game names — **Novice** and **Professional** (previously "beginner"/"intermediate") — plus Expert/Master, and only offers the tiers the selected profession actually makes recipes in.
- **Level caps at 50.** The level field is a number up to **50** (per tier), and when a tier is the profession's highest it caps at that profession's real maximum in that tier, matching "up to the max for that profession".
- Your mastery is compared to a recipe on one absolute scale under the hood, so "✓ you can craft / locked for you", the craftable-only filter and the over-level success projection are all consistent with the new tier + level entry.

## Crafting: community-measured success rates (0.2.240)

- The Crafting workshop now shows a **success rate** per recipe. Our recipe source (gamers4.life) only carries the combo *trigger* rate and NCSoft publishes no official success table, so this is sourced from **metabot.gg's** community-measured data: a new `tools/export_crafting_success.py` scrapes each product's **base success chance at its required proficiency** (plus combo chance) into a small, source-attributed `crafting-success.json`, which the workshop matches to its recipes by name (158 products, all matching our catalog).
- For a matched recipe it shows the **measured base %** at the requirement, and — when you enter a higher mastery level — an **estimated** projection toward the per-tier cap (standard gear never reaches 100%). Where a recipe isn't in the community dataset it says **not available**. Everything is labelled community-measured (metabot.gg), not developer-confirmed, and the base/estimate/not-available distinction is explicit.
- The snapshot refreshes on the existing **daily** asset-refresh job and is served to the app and the public site.

## Crafting: rarity and item-type filters, and "what can I craft?" (0.2.239)

- The Crafting workshop no longer effectively shows only Unique-and-up recipes. It always carried every tier (Common/Rare/Epic/Unique/Heroic) and types, but the list showed the first 80 matches with no way to narrow them, and Unique dominates. Added:
  - a **Rarity** filter (Common · Rare · Epic · Unique · Heroic), derived from each recipe's output grade;
  - an **Item type** filter (Weapon · Armor · Accessory · Material/other), derived from the output's icon path;
  - a **Your crafting mastery** row — pick your mastery tier and enter your level, and each recipe shows whether you can make it (and your level margin), with an **"Only what I can craft"** toggle to hide the rest. The recipe detail spells out the requirement and your standing. The exact success percentage isn't in the source data, so it's described as a level margin, not a fabricated number.

## Share build points when you collect a character (0.2.238)

- Collecting a character in **My Character** now shares its observed point totals with the community **"highest observed build points"** — on by default, with a toggle under Settings → Community stats (*"Share your build's point totals when you collect a character"*). Previously only running an **Optimize** submitted anything, so a character you just collected never appeared in the server's observed totals. The submission is anonymous: only the class, region, game version and the spent skill / stigma / Daevanion point totals (source `profile_lower_bound`) — never your name, character id, server, IP or gear — and it's best-effort, so a missing server or an opt-out simply sends nothing.

## Upload recordings before the size cap deletes them (0.2.237)

- A new opt-out setting, **Upload a recording to the server before auto-delete reclaims it** (`meter_upload_before_prune`, on by default), under Settings → Combat records. When the logs folder is over its size cap and the oldest recordings are about to be deleted to make room, each is uploaded (unlisted, like the stop/quit auto-upload) **first**, so a long session's older parts — and the boss kills recorded in them — aren't lost before they can be shared. It only acts while auto-delete is on and a share server is set, is best-effort, and never keeps the folder over its cap if an upload fails. Applies to both the in-capture prune (the active recording is still never deleted) and the launch-time prune.

## Roadmap: per-effect split and dedup hardening marked shipped (0.2.236)

- Documentation only: the combat roadmap now records two server-side items as **shipped** — the **per-effect PvE/PvP split** in community rankings (server 0.2.79; a mixed segment counts only its mode-matching damage) and the **anonymized party-signature hardening** of same-defeat grouping (server 0.2.78; different parties killing near-simultaneously stay distinct). No app behavior change in this release.

## Two more bindable global hotkeys (0.2.235)

- Added two global-hotkey actions you can bind in Settings → Hotkeys: **Show / hide overlay event notifications** (mute/un-mute the new event strip without opening the app) and **Exit Aion 2 Calc**. Both call the same in-process code the UI does. As with the other hotkeys, binding and dispatch are cross-platform but a key actually firing while the game is focused is Windows-only.
- Still unwired (need a faster app→overlay channel or page navigation, tracked in the roadmap): screenshot-and-lock, open a specific page, and field-boss/artifact status.

## World comparison reason + open-world boss-kill reporting on by default (0.2.234)

- Combat review's *Matched public comparisons* now says **why** the **World** scope is Unavailable when it is — "no comparable public cohort yet", naming what World matching groups on (the encounter's boss, game version, difficulty and party size), rather than a generic line. This completes the "why a scope is Unavailable" hint started in 0.2.231 (which covered the Server/Region no-profile case).
- **Report open-world boss kills to the community world-boss feed is now on by default** (opt-out), matching the enemy-HP reporter. Reporting stays anonymous (a per-install key) and a kill is still surfaced only once two distinct installs agree, so no single install's kill is shown alone. Turn it off in Settings → Combat records.

## Regional event notifications on the overlay (0.2.233)

- The overlay now shows a compact **event strip** — the next rift, Shugo, battlefield and field-boss windows — when one is active or within 15 minutes. On by default, with a toggle in **Settings → Overlay** ("Show regional event notifications").
- It uses the region you pick on the **Timers page** (shared between the app and overlay), and the same bundled community schedule the Timers page already uses — a scheduled window is a **community forecast, not live status**, and each entry says so on hover (including a note when community reports conflict). No new data source and no extra network calls.
- Active events show their remaining window (entry countdown while the entry window is open); upcoming ones show a "in 5m" countdown. The DST-aware schedule math is now a shared engine (`event-schedule.js`) used by both the Timers page and the overlay, so the two never drift.
- **Optional sound** (off by default): a short built-in two-note chime can play when a new event notification appears, with a toggle in Settings → Overlay. You can **upload your own sound** (MP3/OGG/WAV/WebM, ≤1 MB, ~2 seconds) and a Test button to preview it; the sound is stored locally and never included in a settings backup.

## Community NPC portraits show in combat review and the overlay (0.2.232)

- NPC portraits scraped by the log server (the `aion2logs portraits` job) now **display** across the app as a fallback behind the curated bundled table. Combat review's *Enemy encounters* shows a small portrait beside each boss/NPC, the live overlay shows the current target's portrait on its target line, and the shared log-view pages pick them up too.
- The portrait lookup (`npc_info`) gains a **community overlay**: for a catalog NPC with no bundled art, it falls back to the server's `npc-portraits-community.json`. Curated bundled portraits always win; community art never overrides one, and is never invented onto an NPC the catalog does not already know.
- The frontend fetches the map from the configured log server (`/api/v1/npc-portraits`) and merges it into the asset map behind the bundled entries; images hotlink from the community source and render through the existing host-allowlisted image path. Community-sourced and name/id-matched — not an official or id-verified mapping.

## Combat review says *why* a comparison scope is unavailable (0.2.231)

- In the *Matched public comparisons*, a Server or Region scope that shows **Unavailable** now says which of the two reasons it is: **no verified official profile** for that character (so its home server/region can't be matched — World still compares globally), versus **not enough comparable logs yet** (which already lists the specific sample/identity shortfall). Previously both read the same generic line.

## Community rank indicator on the overlay (0.2.230)

- Wires up the off-by-default **community rank** badge: after you upload a session, the overlay shows each player's community standing (e.g. *"World Top 8%"*) for that session's main fight, beside their name. It covers the local player **and resolved party members**, keying each on their own verified standing.
- It shows the **most specific confident scope** (Server → Region → World) and only when the server's cohort is large enough to rank it — a provisional or too-thin standing shows nothing rather than a number that would swing as more logs arrive.
- The standing is fetched **once** after the upload and held for that fight (no repeated polling). Enable it under Settings → Overlay ("Show your community rank…"); it stays off until you do, and the fetch only happens when the feature is on.
- Note: the badge fills when a session is uploaded (the **Upload** button, or any upload). Per-fight auto-upload during play would make it update live after each fight — tracked as a follow-up.

## Groundwork for the community rank indicator (0.2.229)

- Lays the plumbing for an off-by-default overlay badge showing your community standing (e.g. *"World Top 8%"*) for your most recently auto-uploaded fight: a tested helper that reads a log-server rankings payload into a per-player badge (preferring the most specific populated scope — server → region → world), the `overlay_show_community_rank` setting, and the overlay rendering that appends the badge to your identity line when the data is present.
- The step that fills the badge after an upload is intentionally left for review (see the roadmap's open design questions), so enabling the setting shows nothing yet. No change to the overlay otherwise.

## Richer overlay text: per-element fonts, halo and retroreflection (0.2.228)

- **Per-element fonts.** Each labelled overlay text element — the rate (DPS/HPS), total·percent, player name, header, target line, target HP/TTK, target label, also-targets "+N", ping line and identity line — can now take its own **font family, size and weight**, each falling back to the global overlay font when left on Inherit/Auto. Pick an element in Settings → Overlay and set just that one.
- **Halo** adds a soft luminous ring around the overlay text (its own colour), layered on top of any glow. **Retroreflection** sweeps a subtle sheen across the headline text like reflective material catching light. Both are off by default and respect your reduced-motion setting.
- These ride the overlay look presets and the settings backup like the other appearance options. No change to the overlay until you enable them.

## Groundwork for the overlay on macOS and Linux (0.2.227)

- **Internal plumbing, no change on Windows.** The overlay's native layer (always-on-top, click-through, remembering its position, following the game window) is now behind a single platform interface, with the Windows implementation unchanged and documented macOS/Linux scaffolds for the native work still to come. macOS and Linux keep today's browser/plain-window overlay for now; this is the structure that lets the native overlay reach them next, with the cross-platform logic unit-tested.

## Overlay remembers its spot per monitor layout (0.2.226)

- **The remembered overlay position now restores correctly on multi-monitor setups.** Before, the overlay saved one screen position and only checked it against the whole desktop box — so rearranging or renumbering monitors could reopen it on the wrong screen (or just off-view). It now saves the **monitor layout** alongside the position: if your layout is unchanged it reopens exactly where you left it, if a monitor moved it re-seats at the same spot *within that monitor*, and if the screen it was on is gone it falls back to following the game window instead of opening somewhere stale. (Windows; the restore logic is covered by tests, the native monitor read is validated on a real Windows build.)

## Recolour more of the overlay's text (0.2.225)

- **Colour pickers for the overlay's remaining fixed text.** Settings → Overlay colors & fonts now has pickers for the **"Target"/"Dummy parse" labels**, the **also-targets "+N" names**, the **ping line** and the **identity line** — the last text elements that were stuck on a fixed colour. Each one left at its default keeps today's look, and they ride the settings backup and the overlay look presets alongside the existing colours.

## Enemy HP learns the true value, without the killing-blow overkill (0.2.224)

- **The community enemy-HP each meter learns is now the enemy's *true* HP, not an inflated one.** When you land the finishing blow, the game records its full hit even though only part of it was needed to kill — so "total damage dealt" overcounts the real HP by that overkill. The meter now reads the enemy's own HP packets to back out the true amount: at the last packet where the enemy was still alive it measures how far its HP% had fallen and scales that to 100%, keeping every point of HP actually removed and dropping only the finisher's overshoot. It falls back to total damage only when no live HP packet was seen. On real fights the correction scales with the enemy: only ~2% on a big boss (one hit is a tiny slice of its HP) up to ~25% on fast-killed trash, and nothing when there was no overkill. Combined with the server's reset, the shared HP values re-gather to accurate numbers.

## Accurate per-release notes (0.2.223)

- **The release notes shown on each download now match the version.** Previously, when a version had no section in the changelog the publisher quietly fell back to the newest *existing* section, so several releases showed the wrong (older) notes. It now publishes a correct per-version body — or a clear generic one when a section is genuinely missing — and a test fails the build if a version is bumped without its changelog entry.

## Browse community raid plans by boss (0.2.222)

- **Find the plan for the fight you're in.** The raid planner's *Browse plans* now has a **boss filter**: pick a boss (from the bosses other players have published plans for) to see just those plans, or *All* to clear it. Plan cards show the boss a plan is for.

## Raid plans play themselves on the overlay (0.2.220)

- **Bind a plan to a boss, and the overlay plays it for you.** In the planner, set a plan's **Boss / NPC id** (or inherit it from a compared fight). Then the overlay's **Plan tab** auto-plays that plan for the boss you're actually fighting, synced to the pull's elapsed time, so the token positions match the real encounter. With no match (or auto-play turned off) it loops the latest plan as a preview. New setting: *Auto-play a saved raid plan* (on by default).

## The overlay no longer resets mid-fight — bosses and mini-bosses (0.2.219)

- **Mechanic pauses don't clear the meter.** A boss (or a sustained mini-boss/elite fight) that stops taking damage for a few seconds during a mechanic no longer makes the overlay reset or collapse. The fight is held as long as the enemy is still engaged and below full HP and your party is alive.
- **Wipes and resets end it reliably.** A full wipe, the enemy leashing back to full HP, or running back and re-pulling correctly starts a fresh attempt — even when deaths weren't captured out of range. A battle-rez mid-fight never falsely resets.

## Community enemy-HP database + accurate HP% (0.2.218)

- **Enemy HP shown as a real, community-calibrated amount.** The meter learns each enemy's effective HP (the damage it takes to die) pooled anonymously across players, and blends it with the game's broadcast HP fraction so the target's HP reads correctly in the same units as your damage. Sharing is anonymous and on by default; turn it off with *Share enemy HP data* in Settings.
- Also includes the first version of the mid-fight overlay-hold fix for bosses (hardened further in 0.2.219).

## Enemy HP: effective-HP on hover + sturdier max-HP capture (0.2.216)

- **Hover the target's HP% to see its effective HP in damage terms** — the total recorded damage dealt to it so far (packet-sourced and exact, on the same scale as your damage), alongside the game's raw internal HP for reference. For a completed kill this is the real "HP ≈ damage to kill it."
- **Sturdier max-HP capture.** The target's max HP is now taken from a sample observed at full HP (current ≥ max) — the reliable value the game reports at spawn — mirroring reference meters. Only when you joined a fight mid-pull (never saw it at full) does it fall back to the largest value seen, so a stray mid-fight sample can't inflate the max.

## Enemy HP shown as a percentage, not a mismatched raw number (0.2.215)

- **Fixed the confusing "enemy HP doesn't match my damage" readout.** Investigated with two diagnostic captures plus the game's own combat-analysis screen: the game killed a mob with **6,420 damage** that the packets report as **119.70K HP** — enemy HP is carried on a **~16–19× larger internal scale than damage**, so printing it next to your damage (e.g. `0 / 810K`) could never line up. Our damage numbers are correct (they match the game's own meter); the raw HP value just isn't comparable to them.
- The overlay now shows the target's remaining HP as a **percentage and bar** (both exact and packet-sourced). The raw internal HP numbers are still available **on hover**, clearly labelled as the game's internal scale. This is a display change only — no number is invented or rescaled.

## Fix: the overlay's opacity slider could stop the meter (0.2.214)

- **Fixed: dragging or clicking the overlay's opacity slider could stop the live meter** for some users. The overlay is a frameless always-on-top window; interacting with the slider could shift it under a stationary cursor, so the browser's resulting mouse click landed on the Start/Stop button in the header and posted a stop. The Start/Stop button now only toggles when the click genuinely *began* on the button, so a click that drifted onto it from elsewhere is ignored. Keyboard activation of the button still works.

## Configurable global hotkeys (0.2.213)

- **New Settings → Overlay → Hotkeys section (Windows).** Assign a global shortcut to any of: show/hide the overlay, start/stop the meter, clear the meter (battle reset), toggle click-through, show/hide the Party-DPS overlay, and open the app window. They fire even while the game has focus. Click a field, press the combo (e.g. Ctrl+Shift+M), Save; Clear unbinds.
- **Off by default** — no keys are bound until you assign them, so nothing changes for existing setups. Bindings ride the settings backup.
- Dispatch runs in-process (each hotkey calls the same code the on-screen button does), and only the listed actions can be bound, each validated — a settings file can't register an arbitrary key. macOS/Linux global hotkeys are still to come; the pass is Windows-first.

## Stopping the meter no longer hides the overlay (0.2.212)

- **The overlay now stays open when you stop the meter.** Previously, pressing Stop — including the overlay's own Stop button — closed the transparent overlay, which was jarring (the overlay you just clicked vanished). Now stopping leaves the overlay up showing the last fight's numbers, with its Start button ready to go again.
- **The overlay's own Stop button never closes the overlay**, regardless of the setting below.
- **New setting** (Settings → Overlay, **off by default**): "Close the overlay when I stop the meter" — turn it on to restore the old behaviour where stopping from the app also closes the overlay. Rides the settings backup.

## Click through the overlay (0.2.211)

- **New "Click through the overlay" toggle** (Settings → Overlay layout, **off by default**, Windows). When on, the mouse **passes through the overlay to the game** so the always-on-top meter never intercepts a click — handy for streamers and in raids. It applies to an open overlay within ~10 seconds and rides the settings backup.
- **Your overlay buttons still work.** Rather than making the whole window click-through (which would lock you out of Start/Stop and the sliders), the overlay reports where its controls are and a fast cursor hit-test drops click-through **only while you're hovering a control** — so clicks pass through everywhere else but the buttons, tabs and opacity slider stay usable. To drag or resize the overlay, hover it (or turn the toggle off).
- Windows first; macOS/Linux pass-through is still to come. The pass-through itself is validated on a real Windows build (the test harness only runs the web page, not the native window).

## Customization profiles now carry their overlay background (0.2.210)

- **A saved customization profile now bundles your overlay background image**, so switching to a profile also restores the background it was saved with — not just the colours, fonts and sliders. The image is stored **locally, in this browser on your own machine** (kept at a reduced size so it fits): it is **never uploaded** and is **left out of the "Copy share code"**, which still carries only your colours and settings. Applying a profile that was saved with no background clears the current one; older profiles saved before this change leave the background untouched.
- **New square selector under Settings → Profiles & backup → Customization profiles.** Every profile that carries a background now shows as a square tile with a preview of that background and the profile's name — click a tile to apply that whole profile in one step.

## Overlay no longer flickers a black edge over the game (0.2.209)

- **Fixed: a black band could flash at the top of the screen whenever the overlay was open** (reported on Windows 10, borderless-windowed, regardless of where the overlay sat). The overlay was running a continuous per-frame loop just to measure its own render FPS — even though the FPS readout is off by default — which kept the always-on-top, semi-transparent window compositing every frame and made the desktop compositor flicker over a borderless game. The frame loop now runs **only while the FPS readout is enabled**, so a normal overlay sits idle between its twice-a-second updates and no longer drives constant repaints.

## Update-on-close no longer hangs; accurate Start/Stop; overlay tidy-ups (0.2.208)

- **Fixed: applying an update could hang on close until you quit from the tray icon.** With "keep running in the system tray" enabled, closing the window only *collapses to the tray* — the process stays alive — so the updater (which waits for the app to exit before swapping files) never proceeded. A programmatic Quit or update now also stops the tray icon so the process actually exits, and the update path no longer waits on the on-quit upload. (The tray setting is **off by default**, so most installs were never affected — this fixes it for anyone who turned it on.)
- **The app's Start/Stop button now reflects the auto-started meter promptly.** With auto-start on, the meter is already running at launch; the app button could lag behind the overlay's (which showed "Stop") for a couple of seconds. The app now refreshes its meter status briskly while idle, so the button matches the real capture state right away.
- **Overlay: the "Latest combat" status line moved to the right of the D.Taken button** (into the metric row), and the Start/Stop button stays pinned to the right of the header.

## Long instanced runs stay rankable + automatic logs cleanup (0.2.207)

- **Fixed: a long instanced fight could flip to "partial capture · unranked" partway through.** When a run is long enough to roll over into a new internal storage part, that part resets its "entry observed" flag — and the meter was treating that as "I joined mid-instance," so it marked the rest of the fight unranked (this showed up after a death in a long run, which is just a late point in the fight). The entry **was** observed at the start and is carried across parts, so a rolled-over run now stays rankable in both the live view and the saved log. (Diagnosed from a user's capture that rolled over into 270 parts.)
- **Automatic logs-folder cleanup with a size cap.** A long session writes many rollover parts, so the `logs` folder could grow very large. The app now keeps it under a configurable cap — **default 1024 MB (1 GB)** — by deleting the oldest recordings first when it's exceeded (never the session being captured). Set it under **Settings → Combat records → "Keep the logs folder under … MB"**; `0` turns auto-delete off. Cleanup runs during capture and once at launch.

## Always-on meter, overlay Start/Stop, smoother resize, quit-upload (0.2.206)

- **The meter now starts automatically when the app launches** (on by default), so the app and overlay show live data without pressing Start — Start/Stop then just pauses and resumes. It's best-effort: if packet-capture support (Npcap/libpcap) isn't installed yet it stays stopped and the first Start walks you through installing it. Toggle under **Settings → Combat records → "Start the meter automatically when the app launches"**.
- **The transparent overlay has its own Start/Stop button** at the right of its header (under the "Latest combat" line). It mirrors the app's button — green **Start** when stopped, red **Stop** while running — so you can start or stop capture without alt-tabbing to the app. It uses your remembered Players scope.
- **Smoother overlay resize.** Dragging the resize grips was glitchy because each drag step both resized the native window and re-triggered a layout observer that resized it again — a feedback loop. Resizing now drives the window directly and coalesces to one native resize per frame, so the grips track the pointer cleanly.
- **Auto-upload on quit.** If you close or quit the app while the meter is still running, the session is now auto-uploaded on the way out (same **Upload on stop** setting, bounded so it never hangs shutdown). If you'd already pressed Stop, it was already uploaded, so quitting won't upload a duplicate.
- **Website:** the "● N meters today" count now sits just left of the colour switcher in the header.

## Meter stability in big fights + overlay/filter persistence (0.2.205)

Three fixes from field reports:

- **The meter no longer freezes in very large fights (e.g. Abyss world bosses).** The app page and the transparent overlay both poll the live meter about twice a second; in a huge fight the full-session recompute behind each poll is expensive, and running it several times a second while holding the capture lock could starve the capture thread — the meter would freeze mid-fight and names could degrade to placeholders like "Player M". The live snapshot is now memoized for a short, **self-tuning** interval (it never recomputes more often than the last recompute actually took), so snapshot work stays at roughly half the time budget no matter how big the fight gets and capture keeps up. Because a frozen app can't finish **Stop**, this also indirectly protects the auto-saved log, the diagnostics ZIP and the auto-upload that run when you stop.
- **The overlay now remembers where you put it by default.** Previously the overlay re-anchored to the game window every time it reopened (after Stop, or on launch), so a position you'd dragged it to was lost. "Remember overlay position" is now **on by default**: the overlay reopens exactly where you last left it (each overlay — meter and party — remembers its own spot). On a first run with nothing saved yet it still places itself sensibly next to the game once, then stays put. You can switch back to follow-the-game under **Settings → Overlay**.
- **The "Players" filter on the live meter now persists** across closing and reopening the app (like the character-name field already did), and its default is now **Self + Party** instead of Automatic — lighter by default and the common choice, while All observed players stays one click away.

## Dream Guardian Eonos no longer counts as a boss (0.2.204)

- **"Dream Guardian Eonos"** (the solo story/leveling encounter) was flagged as a boss in the upstream NPC catalog, so it showed up in the community **boss lists** (boss progression, recorded defeats and boss kills). It's now corrected to **not a boss** via the verified local NPC-role override, so it no longer headlines an encounter or appears in any boss list. The correction lives outside the generated catalog, so a catalog refresh won't re-introduce it.

## Report world-boss kills to the community feed (0.2.203)

- New **opt-in** setting under **Settings → Combat records → "Report open-world boss kills to the community world-boss feed"** (off by default). When on, finishing a fight that contains a confirmed **open-world boss defeat** posts one tiny, anonymous kill event to your configured community server's new `/api/v1/boss-kill` endpoint — so world-boss respawn/availability tracking and the Discord bot update promptly **without uploading the whole combat log**.
- **Anonymous by design.** The report carries only what the kill feed needs to place and merge it — boss NPC id and name, physical server, kill time, and map/instance/region/difficulty/patch — plus a **stable per-install reporter key** derived from the same random, local-only salt the daily heartbeat uses (the salt is never sent, and this key is distinct from the heartbeat token). No account, character, IP or capture data is sent.
- **Corroborated, not one-click.** A world-boss kill seen only by these standalone reports surfaces on the public feed **only once two different installs report it** — the server decides the threshold; your client only ever reports its own verified defeat and never moves a timer alone. Only real, packet-confirmed open-world boss deaths qualify, and each distinct kill is reported at most once (a local marker dedupes repeated auto-saves of the same fight). The toggle rides the settings backup.

## Accessibility: "Skip to content" link (0.2.202)

- Every page — the desktop app and all website pages — now starts with a **"Skip to content"** link as the first focusable element. It's hidden until a keyboard user presses Tab, then appears at the top-left and jumps past the navigation straight to the main content. Mouse users never see it. This closes the last gap listed in the accessibility statement.

## Accessibility: reduce-motion and visible keyboard focus (0.2.201)

- The app and website now honor your operating system's **"reduce motion"** setting (`prefers-reduced-motion`): animations and transitions collapse to near-instant and smooth scrolling is turned off, for a still interface — in addition to the existing per-feature motion controls.
- **Keyboard focus is always visible.** Every interactive control shows a clear focus outline when you reach it by keyboard, including the form fields that previously showed only a border change. Mouse clicks keep the quiet style, so the outline is there for keyboard users without adding clutter for pointer users.

## Class-coloured player trend sparklines (0.2.200)

- The per-player DPS trend sparkline (shown when you expand a row with the DPS graph on) is now drawn in that **player's class colour**, with a faint matching fill, so it reads at a glance and lines up with their bar colour instead of a generic gold line.

## Per-player DPS trend when you expand a row (0.2.199)

- With the live DPS graph enabled, **clicking a player's row** (which already shows their per-skill breakdown) now also shows a small **sparkline of that player's DPS over the fight**, right above their skills — so you can see who's ramping, bursting or dropping off at a glance. Each point is a real per-poll reading, kept per player and reset when a new fight starts. It's tied to the same **Settings → Overlay → "Show a live DPS/HPS graph"** toggle, so if you don't use graphs, expanding a row looks exactly as before.

## Stream the overlay to Discord / OBS (0.2.198)

- New **Settings → Overlay → Streaming (OBS / Discord)** helper with the overlay's **browser-source URL** and a **Copy URL** button. Add it as an **OBS/Streamlabs Browser Source** (it renders transparent), composite it over your game scene, and stream that to Discord — the overlay shows on your stream. For Discord **Go Live** directly, share your **whole screen** so the always-on-top overlay is included.
- Honest note built in: a game-**window**-only share won't show the overlay, because it's a separate window layered on top rather than part of the game's own frame (the same reason most meter overlays don't appear in window captures). Use a Browser Source or a full-screen share. (We deliberately do **not** inject into the game process to force it into a window capture — that risks an anti-cheat ban.)

## Open the overlay when the app starts (0.2.197)

- The transparent overlay now **opens together with the app**, on by default, so it's ready the moment you launch — it waits for the game and still follows the AION 2 window when that appears. Turn it off under **Settings → Overlay → "Open the overlay when the app starts"**. This is separate from **"Show overlay when starting the live meter"** (which opens it when you press Start): leave both on to always have the overlay up, or keep only the meter-start one if you'd rather it appear with capture. The setting rides the settings backup.

## Accent-matched overlay presets (0.2.196)

- Five new starter **overlay look presets** named to match the app's **accent colours** — **Crimson, Emerald, Azure, Amethyst** and **Rose** — each with a header and glow in that accent on rounded gradient bars. Pick the same name as your app accent (Settings → Appearance) for a coordinated look in one click, under Settings → Overlay → Overlay look presets. Like all presets, they carry only overlay look settings and are re-validated on import.

## Podium colours on the top three ranks (0.2.195)

- When overlay **rank numbers** are shown, the top three places are now tinted **gold, silver and bronze**, so the leaders stand out at a glance like a mature meter's leaderboard. It's pure styling of the existing ranking — nothing below third place changes, and it's only visible with rank numbers turned on (Settings → Overlay → Overlay layout).

## "New fight" button on the overlay (0.2.194)

- The overlay header has a new **New** button that **starts a fresh encounter** — the next combat event begins a new split — so you can reset the meter between pulls without alt-tabbing back to the app (it's the same action as **Split now** on the Live Meter page). It briefly confirms with **New ✓** and clears the live graph so the next fight starts clean. The header's **Copy** button is now styled to match **Lock**, **New** and **Hide** instead of showing as a plain browser button.

## Live DPS/HPS graph on the overlay (0.2.193)

- The overlay can now show a **live DPS/HPS graph** — a sparkline of the party total over the current fight, like NotMeter's trend line. Turn it on under **Settings → Overlay → Overlay layout → "Show a live DPS/HPS graph"**. It follows the active metric tab (DPS, HPS or damage taken), labels the current and peak value, and resets when a new fight starts. Every point is a **real reading** taken each refresh (the summed live party rate at that moment) — nothing is interpolated or invented — and it rides your overlay look presets and the settings backup. Off by default.

## Share customization profiles by code (0.2.192)

- Customization profiles can now be **shared**. In Settings → Profiles & backup, **Copy share code** turns the selected profile into a short code to send a friend; **Paste a shared code** saves one they sent you. The code carries only the look — theme, accent, class colours and overlay look — and is re-validated on import (unknown theme/accent fall back to defaults; only recognised look settings are kept), so a bad or tampered code is rejected rather than applied.

## Auto-upload the log when you stop the meter (0.2.191)

- When you **stop the meter**, the saved session is now **uploaded to your configured log server automatically** — **on by default**. The notice shows the shared-log link when it's done, and if the upload fails the session is still saved locally and you can Upload manually. Turn it off any time under **Settings → Meter → "Upload the log to the configured server when you stop the meter"**. It respects your configured server and visibility (unlisted/public/private) and only runs when a session was actually saved.

## Customization profiles (0.2.190)

- Save your whole look as a named **customization profile** and switch between them in one click (Settings → **Profiles & backup**). A profile bundles your **theme**, **accent colour**, **class colours** and the **overlay look**, so you can keep, say, a bright "Streaming" set and a muted "Raiding" set and flip between them instantly. **Save current as…**, **Apply** and **Delete** manage them; profiles are stored in your browser.

## Settings organised into subtabs (0.2.189)

- The **Settings** page is now split into clear subtabs — **Appearance**, **Overlay**, **Meter**, **Server**, **Profiles & backup** and **App & data** — instead of one long scroll. Click a tab to see just those settings; your last-used tab is remembered. Nothing moved out of Settings, it's only grouped, so every control is where you'd expect under its heading.

## Per-skill breakdown on the overlay (0.2.188)

- **Click a player's row** in the overlay's DPS view to expand a **per-skill damage breakdown** — their top skills with each skill's damage and share of their total (e.g. *Flame Harpoon 240K · 40%*). Click again to collapse. Expanded rows stay open as the meter keeps updating, and the breakdown uses data the overlay already receives (no extra load). This brings the overlay in line with full meters like NotMeter, where you can drill into who did what.

## Accent colours on the website too (0.2.187)

- The public site (aion2calc GitHub Pages) now has the same **accent-colour** picker as the app: a small ◉ button in the top-right header, beside the light/dark toggle, cycles **Gold → Crimson → Emerald → Azure → Amethyst → Rose**. Your choice is remembered per browser and applied before the page paints, so the whole site recolours to match the look you set in the app.

## Copy the meter to the clipboard (0.2.186)

- New **Copy** button in the overlay header (beside Lock) copies the current view as a tidy text leaderboard — metric, boss and duration, then each player's rank, per-second rate and share — ready to paste into party chat or Discord, e.g. `1. Nyx  6.00K/s  (44%)`. It follows whichever metric tab is active (DPS, HPS or damage taken) and confirms with a brief "Copied".

## App accent-colour themes (0.2.185)

- New **Accent colour** setting (Settings → Appearance, right under Theme) recolours the whole app's accent — the brand text, nav highlight, section headers, links and the live indicator — in one click. Choose **Gold** (the default), **Crimson**, **Emerald**, **Azure**, **Amethyst** or **Rose**. It layers on top of your light/dark theme (each accent has tuned light and dark shades) and is remembered across launches, applied before the first paint so there's no flash.

## Class-colour palette presets (0.2.184)

- The app's **class colours** (used across the Live Meter, combat review, charts and the overlay bars) now have one-click **palette presets**: in **Settings → Combat class colors**, pick a palette and **Apply** to set all eight classes at once. Palettes are **Default**, **Colourblind-friendly** (the Okabe–Ito set, chosen to stay distinct for red/green colour-vision deficiencies), **High contrast**, **Pastel** and **Vivid**. You can still fine-tune any class afterwards, and the picker appears everywhere class colours are edited — the app and the public site's combat review.

## Documented the overlay look & presets (0.2.183)

- The user guide now has an **"Overlay look and look presets"** section covering the overlay appearance settings (rank numbers, compact rows, class swatch, class-coloured names, zebra striping, bar style, text outline, colour-cycle, highlight-my-row, the self-rank line and the smooth bar animation) and how to save, apply and **share** look presets by code — so the features added across 0.2.172–0.2.182 are discoverable.

## Share overlay look presets by code (0.2.182)

- Overlay look presets can now be **shared between players**. In Settings → Overlay look presets, **Copy share code** turns the selected preset (or your current live look) into a short code you can send a friend; **Paste a shared code** saves one they sent you as a new named preset. Only overlay look settings travel in the code — never your server, keys, background image or any personal data — and every imported preset is re-validated before it's saved, so a bad or tampered code is rejected rather than applied.

## Search the field boss respawn reference (0.2.181)

- The **Timers** page's field-boss respawn reference gains a **search box** — type a boss name or zone to filter the 54-boss catalogue instantly (matching groups auto-expand, and each shows its live match count). Makes finding one boss among the Verteron, Altgard and Abyss lists quick.

## Your rank on the overlay's "You" line (0.2.180)

- The overlay's **You: <name>** line now shows your **live standing** on the current metric — e.g. **You: Nyx · #2 of 8** — so you can see where you place without scanning the rows. It tracks whichever metric is shown (DPS, HPS or damage taken), uses your re-acquired identity (so it follows you across teleports and instance changes), and only appears once there are at least two players.

## Three new overlay look presets (0.2.179)

- Three ready-made looks in Settings → Overlay presets, each wiring up the full newer feature set in one click:
  - **Streamer** — a showcase look for stream capture: big outlined gold text, rounded gradient bars, class-colour swatches, rank numbers, zebra rows and your own row highlighted.
  - **Tournament** — maximum readability for competition: white outlined text on a strongly darkened card, flat bars, zebra rows, rank numbers and your own row highlighted.
  - **Compact raid** — a dense full-raid view: small class-coloured names, class swatches, rank numbers, compact rows (rate only), zebra striping and your own row highlighted.
- These are the first bundled presets to carry the rank-number, class-swatch, zebra-stripe, compact-row and highlight-my-row settings, so applying one is a quick way to try them all together.

## Smooth animated DPS bars (0.2.178)

- The overlay's player bars now **glide** to their new length between polls instead of snapping, so a bar that's climbing or being overtaken reads as motion rather than a jump — matching the already-smooth target-HP and TTK bars. It rides the existing **"Smoothly animate the per-second numbers"** toggle (Settings → Overlay), so turning that on now eases the bar fill as well as the number; with it off, bars behave exactly as before. Honours *prefers-reduced-motion*.

## Highlight my own row (0.2.177)

- New **"Highlight my own row"** toggle (Settings → Overlay layout, **off by default**) marks your own player row in the overlay with an accent bar and a soft tint (matched to your glow colour), so you can find yourself at a glance in a crowded party list — like the self-highlight in mature meters. Uses the re-acquired local identity, so it follows you across teleports and instance changes. Rides the settings backup and your saved look presets.

## Field boss respawn reference (0.2.176)

- The **Timers** page gains a **"Field boss respawn reference"** section: a staged, searchable catalogue of **54 named field bosses** across Verteron (Elyos), Altgard (Asmodian) and the Abyss, each with its zone, level, and the community-reported respawn — a kill-based cycle (e.g. *~2h after kill*) for open-world field bosses, or a fixed schedule for the Abyss bosses (Watcher Kaira, the three Executors, Guardian Lord Nahma). This covers the field bosses that had **no staged timer** in the schedule before.
- Everything here is **community-sourced and clearly flagged**: the section carries a *community_unverified* note, a *"confirm in game"* reminder, a *disputed* flag (sources disagree on whether these cycles are fixed at all), dated source links, and a *"checked in game"* marker on the Altgard set that was reported verified. Nothing here establishes live spawn state — it's a planning reference, kept beside the live schedule and the log-driven kill tracker.
- Groundwork for the Fera Discord bot: the staged values live in a dedicated `field-bosses.json` the bot can later surface in `/setup timers` for the bosses missing from it today.

## Overlay rank numbers (0.2.175)

- New **"Show rank numbers"** toggle (Settings → Overlay layout, **off by default**) prefixes each player row with its position — **1.**, **2.**, **3.** … — so you can see standings at a glance. Rides the settings backup and your saved look presets.

## Overlay compact rows (0.2.174)

- New **"Compact rows"** toggle (Settings → Overlay layout, **off by default**) hides each player row's trailing **total · percent**, leaving just the big per-second rate — tidier on a narrow overlay. Rides the settings backup and your saved look presets.

## Overlay class-colour swatch (0.2.173)

- New **"Show a class-colour swatch before each name"** toggle (Settings → Overlay layout, **off by default**) puts a small class-coloured square before each player's name — an at-a-glance class indicator, like the class colouring in mature meters, without recolouring the name text. Rides the settings backup and your saved look presets.

## Overlay zebra striping (0.2.172)

- New **"Zebra-stripe the player rows"** toggle (Settings → Overlay layout, **off by default**) gives alternating rows a subtle background tint, so a long party list is easier to read at a glance. Rides the settings backup and your saved look presets.

## Anonymous daily-active-meters count (0.2.171)

- The app now contributes to a **community "daily active meters"** count: once per day a packaged install tells the configured log server that *a* meter ran, so the public stats can show how many are active. It's **on by default (opt-out)** and **fully anonymous** — it sends only a token that **rotates every UTC day** (generated from a random local salt that never leaves your PC, so it can't be traced to you or linked across days), the date, and the app version. **No** name, character, server, IP or combat data is ever sent. Turn it off anytime under **Settings → Community stats**. It's best-effort and only runs from the installed desktop app (never from dev runs or tests).
- **Server side (separate repo) — pending:** a lightweight `/api/v1/heartbeat` endpoint that counts distinct daily tokens into a retention-bounded aggregate and exposes only the count. Until it exists the beacon is harmlessly ignored; once it does, the site can show the daily/trend number.

## Overlay colour-cycle effect (0.2.170)

- New **"Colour-cycle"** toggle (Settings → Overlay colors & fonts, **off by default**) slowly animates the overlay's **header and player names** through the colour spectrum — a lively palette-shift flourish. It's opt-in and honours your system **reduced-motion** preference (no animation if you've asked for less motion). Rides the settings backup and your saved look presets.

## Overlay themes now style the bars too, plus Aurora & Sunset (0.2.169)

- The overlay starter themes now set the **bar style** as part of their look, so they apply in one click: **Neon, Midnight blue, Ember** gain rounded **gradient** bars, **Minimal** gets soft rounded flat bars, and **Default (gold)** / **High contrast** stay flat (as before). Two new themes join the set — **Aurora** (teal-and-green with gradient rounded bars and class-coloured names) and **Sunset** (pink-to-orange warmth) — bringing the starter themes to **nine**. Your own saved presets are unaffected, and the per-theme description notes the bar look.

## Overlay bar styles: gradient, rounded, class-coloured names (0.2.168)

- New overlay **bar styling** (Settings → Overlay layout):
  - **Bar style: Flat or Gradient** — gradient fills shade each player's class-coloured bar from the class colour toward a darker edge, for a richer look (flat is the default, unchanged).
  - **Rounded bar corners** — makes the DPS/HPS bars pill-shaped.
  - **Colour player names by class** — tints each row's name with that player's class colour (like many mature meters), instead of the single name colour.
- All three default off/flat, apply to the live overlay within ~10 seconds, and ride the settings backup and your saved look presets.

## Five new overlay starter themes (0.2.167)

- The overlay look presets (Settings → Overlay look presets) now ship **seven starter themes** instead of two. New: **High contrast** (white text + black outline on a darkened card, for readability over any scene), **Neon** (vivid cyan/green/magenta with a glow and a monospace font), **Minimal** (muted greys, thin and slightly transparent), **Midnight blue** and **Ember**. Each is a complete look — colours (including the new target/HP/TTK text and bars), glow, outline, font and background sliders — applied in one click. Picking a theme in the dropdown now shows a short description of it. Your own saved presets and per-class bar colours are unaffected.

## Overlay: color pickers for the target-line readouts (0.2.166)

- Settings → Overlay colors & fonts now has color pickers for the **target line** too: **Target text**, **Enemy-HP text** and **TTK text**, alongside the existing rate/total/name/header pickers. So you can recolor the current-target readout to taste (or for contrast over a background photo), not just the damage numbers. Each defaults to its current look and, like the other overlay colors, rides the settings backup/restore file and the overlay look presets.

## Overlay text outline for legibility (0.2.165)

- New **"Text outline"** toggle (Settings → Overlay colors & fonts, **off by default**) draws a crisp outline around the overlay text so it stays readable over busy or bright backgrounds — a game scene behind a transparent overlay, or a light background photo. It's separate from the existing soft **Text glow**: the outline is a sharp edge drawn *behind* the letters (so glyphs aren't eaten into), and you can use either, both, or neither. A dedicated **Outline color** picker (`overlay_outline_color`, default black) sets the edge color. Both ride the settings backup/restore file and the overlay look presets like the other overlay colors.

## Overlay names multiple targets during AOE (0.2.164)

- When you're hitting **several enemies at the same instant** (AOE/cleave), the overlay's **Target** line now names the extra enemies too — e.g. `Target Mob A +2 (Mob B, Mob C)` — instead of showing only the single "most-hit" one. It triggers only when the extra enemies are struck in the **same ~1-second window** as the main target, so simply **switching** from one enemy to another (a moment apart) still shows just the new single target, exactly as before. Up to three extra names are listed; the full list is in the line's tooltip. Packet-sourced from the recorded hits — nothing guessed.

## Overlay time-to-kill bar (0.2.163)

- The overlay can now draw a **time-to-kill bar** under the target line, alongside the existing TTK number. It shows how far through the estimated **whole kill** you are **by time** — engaged time so far versus the time-to-kill still remaining — so you get an at-a-glance "almost done" without reading the seconds. It is deliberately distinct from the enemy-HP bar (which shows health remaining): the TTK bar can run ahead of or behind the HP bar when a fight starts slow or finishes fast. It appears with the TTK readout (the "Show estimated time-to-kill for the current target" toggle in Settings) whenever a TTK is available, and stays blank when TTK can't be measured — never guessed.
- New **TTK bar color** picker (Settings → Overlay colors & fonts; `overlay_ttk_color`, default a muted blue `#8fb3d0`). It rides the settings backup/restore file and overlay look presets like the other overlay colors.

## Boss progression: fastest-kill column with a log link (0.2.162)

- The **Boss progression** table (community view on the website and in the app's Combat Logs) now has a **"Fastest kill · log"** column: the quickest recorded clear time for each boss, with an **Open log** button that jumps to that log so you can review the run. It shows "Unavailable" until the server reports the fastest kill for a boss. *(Client side is live now; the server needs to start reporting the fastest-kill time and log id per boss for the times to appear — tracked on the roadmap.)*

## Remember where you drag the overlay (0.2.161)

- New **"Remember where I drag the overlay"** toggle (Settings → Overlay layout, **off by default**, Windows). With it on, the live-meter and party overlays **reopen where you last put them** instead of snapping back to follow the game window. Each overlay remembers its own spot; a drag is saved about a second after it settles, and on next launch the position is restored only if it still lands on a connected screen (otherwise it falls back to anchoring near the game). The saved positions are machine-specific — they stay on your PC and never travel in the shareable settings backup (only the toggle does). With the toggle off, the overlay follows the game window exactly as before.

## More accurate overlay time-to-kill (0.2.160)

Fixes TTK reading far too high (e.g. "5 min" at half HP on a mob that dies in under a minute).

- **Time-to-kill is now based on the enemy's observed HP-decline rate** — how fast its HP is actually dropping, from recorded HP samples — instead of dividing remaining HP by *your party's* DPS. The old method couldn't see damage from other players (open-world tagging) or account for a slow start, so it badly over-estimated how long a mob would take. The new method counts **every** damage source, so TTK matches how fast the mob is really dying and lines up with its average kill time. Verified against a real capture: a mob that died in ~8s now reads ~8s TTK at half HP (was tens of seconds / minutes).
- It stays packet-sourced — computed only from recorded HP observations, never guessed — and falls back to the party's DPS to that target only when there aren't yet enough HP samples to measure the drop. The per-target DPS fallback is also no longer diluted by time spent on other enemies in the same encounter.

## Clearer "partial capture" message (0.2.159)

- When the overlay/meter shows **"Partial capture · unranked"** because it joined an instance without seeing the entry, the message now adds that **this may not be a real partial capture** — if you didn't start the meter mid-instance, **teleport or change instances (zone out and back)** so the meter observes a fresh entry and can rank the run. (The open-world maps like the Abyss are still never flagged partial.)

## Live meter no longer clears itself after a fight by default (0.2.158)

Fixes the overlay losing its numbers shortly after combat ends.

- **"Clear the live meter after a battle ends" is now OFF by default.** It was on, with a 5-second delay, so a few seconds after you stopped hitting something the overlay/Live Meter blanked to "Ready — waiting for the next fight." Confirmed from your diagnostics: the fight's numbers stay in the session, but `battle_over` flipped at the reset delay and the overlay cleared the display. Now the **last fight's numbers stay on the overlay** until the next fight begins, a party wipe, or you clear it manually — which is what most people expect.
- If you liked the auto-clear, re-enable it under **Settings → Combat records → "Clear the live meter after a battle ends"** (the reset delay still applies). Existing installs that never changed this setting pick up the new off-by-default; anyone who explicitly turned it on keeps it on.

## Boss progression hides unknown-only bosses (0.2.157)

- The **Boss progression** table (community view on the website and in the app's Combat Logs) no longer lists bosses whose every recorded attempt is **"unknown."** A boss like *Execution Nua* that only ever appears from partial captures — where the kill or a complete wipe was never recorded — carries no progression signal, so it's now hidden; only bosses with at least one **recorded kill or observed wipe** are shown. When a filter leaves nothing with a known outcome, the table shows a short "nothing yet" note instead of a wall of unknown rows.

## Overlay keeps its numbers during heavy-combat bursts (0.2.156)

- During the busiest moments of a fight the capture thread can briefly hold the meter's data lock, which made a meter/overlay refresh **fail with "capture busy / refresh failed"** and freeze until the next successful poll (the `TimeoutError: Capture data is busy` seen in exported diagnostics). Now, when a refresh can't grab the lock in time, the meter **serves the most recent reading** (flagged internally as stale) instead of failing — so the overlay and the app's Live Meter keep showing the last numbers and recover smoothly on the next poll, rather than flashing an error mid-fight. The next successful read replaces it as usual.

## Overlay stays visible when the game isn't focused (0.2.155)

Fixes the overlays hiding each other and flicking away during play.

- New **"Keep the overlay visible even when the game is not in focus"** toggle (Settings → Overlay layout, **on by default**). With it on, the live-meter and party overlays stay on top even when the game window isn't the foreground window — so **clicking one overlay no longer hides the other**, focusing the app window doesn't hide the overlay, and a game loot/reward popup after a kill doesn't make the meter flick away.
- Before this, the overlay was shown only while the game (or the overlay itself) was the foreground window, so anything else taking focus — including our own second overlay — hid it. That was behind the reports of the overlay disappearing when switching between the meter and party overlays and dropping right after defeating an enemy.
- With the toggle on, the overlay still hides when the game is **minimised or closed** (so it never sits over unrelated apps); turn the toggle off to restore the old "hide whenever the game loses focus" behaviour. The screenshot **Lock** pin still overrides both. Takes effect when the overlay is reopened. `overlay_always_visible` rides the settings backup file.

Note: if your live DPS numbers themselves freeze or drop during very heavy fights (not the whole overlay hiding), that's a separate capture-under-load issue being investigated — please mention it if you still see it after this update.

## Overlay toolbar: Lock/Hide grouped with the tabs (0.2.154)

- Fixed the overlay header so the **Meter/Plan tabs and the Lock/Hide buttons sit grouped together on the left**, with the status text right-aligned. They were spread apart with `justify-content: space-between`, which let Lock/Hide float into the middle and, at narrower widths or larger fonts, visually crowd the Meter/Plan tabs. The layout is now deterministic regardless of width or font.

## Settings page: consistent left padding (0.2.153)

- Fixed a layout bug on the **Settings** page where every section from **Live meter overlay** downward (Overlay layout, Combat records, backups, colors, presets, class colors, etc.) was missing the left gutter that the top rows (Theme … Log server) had, so the newer settings looked flush against the panel edge and out of line with the rest. The Log server row closed the settings body container one tag early; now all rows share the same left padding.

## Overlay resize: grow width, drag height, px fields (0.2.152)

Fixes the long-standing overlay resize problems and adds height sizing.

- **Drag-to-resize now grows, not just shrinks.** With "Resize the overlay by dragging its edges/corners" enabled (Settings → Overlay layout), the overlay can now be made **bigger**, not only smaller. The card was clamped to the window's current width, so dragging the edge outward could never grow it — only inward (shrink) worked. In the native overlay window the card is now free to grow past the window's current size and the window follows it.
- **Drag the height too.** There are now three grips when resizing is on: the **right edge** resizes width, the **bottom edge** resizes height, and the **bottom-right corner** resizes both. Previously there was no height handle at all.
- **Width and height px fields.** Settings → Overlay layout now has a **Height** field next to Width (`overlay_height`, `0` = fit to contents). Changing either value updates an open overlay within ~10 seconds — the width field no longer appears to "do nothing" when you increase it (same clamp fix as the drag).
- `overlay_height` rides the settings backup/restore file.

## Overlay look presets (0.2.151)

Switch your whole overlay theme in one click.

- A new **Overlay look presets** picker (Settings → under Overlay background) lets you **apply, save and delete named presets** that capture the overlay's whole look together: text colours, the glow toggle and its colour, the enemy-HP bar colour, font family/size/weight, the background sliders (opacity/zoom/darken), the name display mode, and your per-class bar colour overrides. Pick a preset, click **Apply**, and all of those change at once.
- Two **bundled starter presets** ship — "Default (gold)" and "Bold & large" — and **Save current look as…** stores your current settings as a named preset you can come back to.
- Saved presets live in the **settings backup/restore file** (`overlay_presets`), so they export, import and share alongside the rest of your settings. Each preset's settings are validated against the same visual-setting allowlist as a normal import, so a shared or hand-edited preset can only ever carry known, type-checked look settings — never arbitrary state.
- The background *image* itself isn't part of a preset (it's a local file on your machine, not a shareable value); everything else about the look is.

## Smoother, more real-time DPS ticking (0.2.150)

Follow-up to the live-ticking DPS from 0.2.149, to make the numbers visibly change in real time:

- The overlay now **polls the meter about twice a second** (was ~once) for more frequent genuine updates, and the between-poll animation runs at a **higher default frame rate** (the live-ticking refresh defaults to 50 ms, was 100 ms) with snappier easing — so the DPS/HPS numbers move continuously and read as live. Still packet-sourced, and you can slow or disable it under Settings → Overlay layout.

## Live-ticking DPS numbers (0.2.149)

- The overlay's DPS/HPS numbers now **keep moving in real time between polls** instead of freezing on the last value. Between updates the overlay recomputes each row's true average rate against the elapsing clock (`amount / (elapsed + time-since-poll)`), so the number ticks down smoothly while you're not landing hits and snaps back up on the next hit — the lively, real-time feel of a mature meter. It stays **packet-sourced**: only the time denominator advances; the damage/healing amount is always the recorded value, and projection runs only while combat is actually running (not when paused/idle).
- This is **on by default** now (it was the opt-in "animate DPS" toggle); you can still turn it off or change its refresh interval under Settings → Overlay layout ("Live-ticking DPS numbers").

Also:

- **Identity guidance.** When the meter is waiting for your player identity, the message now tells you to **teleport or change instances (zone in or out)** so the game resends it — the same signal the meter uses to re-bind identity — in addition to entering your character name before Start. The overlay's "Self identity not received" line says the same.
- **Overlay drag-to-resize really works now.** The resize grip was inside the overlay's drag region, so dragging it moved the window instead of resizing. The grip now sits outside the drag region (and is a bit more visible when enabled), so dragging the right edge resizes the overlay width as intended.

## Overlay enemy-HP bar (0.2.148)

- The overlay now draws the current target's **remaining HP as a bar** under the target line — a filled bar over the max, so you can read the pull at a glance. It shows only when the enemy-HP readout is enabled (Settings → Live meter overlay) and real HP was captured for that target; it's never guessed.
- A dedicated **Enemy HP bar color** picker (Settings → Overlay colors & fonts, `overlay_hp_color`, default red) sets the fill colour, and it rides the settings backup/restore file.

## Overlay & meter fixes: target tracking, open-world capture, resize, background defaults (0.2.147)

Overlay / live-meter fixes and settings:

- **Current target now follows a target switch.** The overlay's Target readout used to stick to whichever enemy had taken the most damage (e.g. a boss you just killed); it now follows the enemy you hit most recently, so it updates when you move to a new mob.
- **No more "Partial Capture" in the open world.** Open-world zones (abyss, the overworld/starter maps, etc.) have no instance entry to "join mid-way", so a run there is no longer flagged as a partial capture. Instanced content is unchanged.
- **Drag-to-resize actually works.** The frameless overlay auto-fits its card, which defeated native edge-resizing; there is now a right-edge grip (shown when *Resize the overlay by dragging its edges* is enabled in Settings → Overlay layout) that resizes the overlay width and remembers it.
- **Overlay background defaults:** visibility now defaults to **100%** and darken to **20%** — but the background still shows nothing until you actually choose an image.
- **Wider saved-session review.** Opening a previous combat session from Combat Logs now uses the full window width (like the build/craft workspaces) instead of the narrower default column.

Security / code scanning:

- Cleared 6 more CodeQL alerts with real fixes: the 4 remaining `xss-through-dom` findings (the raid-planner imported-notes/owner-revision fields and the community metric column headers are now escaped or set as DOM text), plus the custom-decoder loader is constrained to the app's managed decoders folder (a localhost request can no longer execute an arbitrary `.py` by path) and the install-id path is canonicalized.

Roadmap:

- Added overlay **look presets** (colours + fonts + background + per-class bar colours, savable/shareable) under §8.

## Security hardening: code-scanning fixes (0.2.146)

Addressed the repository's CodeQL code-scanning findings, verified by running the same default query suite (remote threat model) locally. No user-facing behavior changes; these are security hardening and defensive validation.

- **Path traversal (path-injection):** added realpath + commonpath containment (`aion2calc/paths.within`) and single-segment name validation (`safe_component`), applied to session-log file access, bundled class/hit-profile loading, and static-file serving, so a request-controlled name can no longer escape its intended directory.
- **SSRF (upload management):** the request to manage a shared upload is now built from the server selected in Settings, never from the host carried in a (possibly imported) credential row, so a crafted ownership backup cannot redirect the request (e.g. to a cloud metadata endpoint).
- **HTTP response splitting:** `_send` now accepts only a well-formed MIME token for `Content-Type`, so a request-derived filename/URL suffix cannot inject CR/LF into a response header.
- **Incomplete HTML filtering:** the scraper's `<script>` stripping is now case-insensitive and tolerates whitespace/junk in the end tag.
- **Public site / app JavaScript:** download and release links from the GitHub API are accepted only when they are `http(s)` URLs; the share-server address is validated as an `http(s)` URL and the retired quick-tunnel host is matched by parsed hostname (not a substring); the interactive-map id is constrained to the known set; the publish link is validated before display.
- Added `tests/test_path_safety.py`.

Some findings are intentionally retained as documented, non-exploitable cases: localhost-only, user-initiated "point at my own local file/folder" features (loading a replay file, a custom decoder, or scanning a chosen game-install folder), and requests to the share server the user themselves configured. These cannot be constrained to a fixed allow-list without removing the feature, and are gated to `127.0.0.1`.

## Community health files, accessibility statement and dependency automation (0.2.145)

Repository/project documentation only — no app change.

- Added a **Code of Conduct** (Contributor Covenant 2.1), **Contributing guide**, **Security policy** (private vulnerability reporting via GitHub Security Advisories), and **issue/pull-request templates**, so the project meets GitHub's community-standards checklist.
- Added an **[accessibility statement](docs/accessibility.md)** describing the current state (semantic roles, ARIA labels and live regions, keyboard operation, adjustable overlay fonts/sizes/colours, system light/dark theming), known gaps (no formal audit, `prefers-reduced-motion`, some contrast/focus items, no skip-link), and how to send feedback — written honestly from the actual app/website and roadmap.
- Added a **Dependabot** configuration to keep Python dependencies and GitHub Actions up to date with weekly, grouped, rate-limited update PRs.
- README now links the new Community and Accessibility docs.
- Roadmap (§8): added raid-plan import into an in-app library that opens in the overlay, and auto-starting plan playback when a verified encounter begins.

## Live DPS interpolation, screenshot-lock, overlay FPS + asset-refresh reliability (0.2.144)

Three client-side overlay options, all **off by default** so the overlay is unchanged until you turn one on (Settings → Overlay layout):

- **Smoothly animate DPS numbers between updates** — between packets, each row's DPS eases toward the latest packet-backed value for a "live" feel, with a refresh-rate (ms) control (50–1000) so weaker machines can slow or disable it. The underlying numbers are still packet-sourced; only the on-screen tweening is interpolated.
- **Screenshot & lock** — a **Lock** button on the overlay freezes the display and pins the window in place (even if the game loses focus) so you can capture it cleanly; click again to resume.
- **Overlay FPS** — shows the overlay's *own* render frame rate ("Overlay N FPS"). The game's FPS cannot be read from packet capture, so this is deliberately the overlay's rate, not the game's.
- All three ride the settings backup/restore file.

Reliability:

- The scheduled **Refresh game asset references** workflow no longer aborts on a single transient network blip: the external item-detail/catalog downloads now retry transient failures (read timeouts, dropped connections, HTTP 429/5xx) with backoff, while validation and size limits still fail fast.

## Save-records toggle and overlay name display modes (0.2.143)

- **Save combat records** (Settings → Combat records, on by default): when off, the live meter no longer auto-writes each session to the logs folder. You can still Save/Export/Upload a session explicitly. Applies to the next capture.
- **Overlay name display** (Settings → Overlay layout): show **character names** (default), **class + party number** (e.g. "Sorcerer 2"), or **party number only** ("P2"). Party numbers are assigned stably (independent of damage order). Useful for streaming or when you'd rather not show names.
- Both ride the settings backup/restore file.

## Roadmap: Daily active meters (0.2.142)

- Documentation only — no app change. Added a roadmap item (§7) for a privacy-scoped "Daily active meters" community-size signal: an anonymous, per-install, date-rotating daily heartbeat the server counts into an aggregate-only daily tally, with no PII and an opt-out. To be designed and verified before any implementation.

## Overlay visual settings: colors, fonts, background, native behaviors, Party overlay (0.2.141)

The rest of the overlay visual-settings group. Everything is **off / inert by default**, so the overlay looks and behaves exactly as before until you turn a feature on.

- **Colors & fonts** (Settings → Overlay colors & fonts): color pickers for player-name and header text (added to the existing rate/total number colors); font family, size (80–160%) and weight; and a text **glow** toggle with its own color.
- **Background photo** (Settings → Overlay background): choose a PNG/JPEG (8 MB max) shown behind the overlay card, with Visibility, Zoom and Darken sliders. Set Visibility above 0 to show it. The image is stored locally and is *not* included in the settings backup (only the sliders are).
- **Native window behaviors** (apply when the overlay is reopened): resize the overlay by dragging its edges, snap to the game window's edges, and expand upward (anchor near the bottom of the game window).
- **Separate Party-DPS overlay**: a second always-on-top window showing raid totals (party DPS/HPS/damage-taken/total) instead of per-player rows, sharing the overlay's visual settings. Off by default; it opens alongside the meter overlay and closes with it.
- **Long-name scrolling**: long player names scroll on hover when enabled.
- Also moved the **Hide overlay** button next to **Open overlay** on the Live Meter page, and fixed a Settings row alignment issue (labels now top-align with their controls).

All colour/font/background/toggle settings apply to an open overlay within ~10 seconds (native-window options need a reopen) and ride the settings backup/restore file (except the background image itself).

## Overlay layout settings (0.2.140)

- First batch of the overlay visual-settings pass, under **Settings → Overlay layout**:
  - **Players shown** (1–24, default 8) — how many rows the overlay lists.
  - **Width** (260–800 px, default 340) and **row height** (14–48 px, default 22) — resize the card and row density.
  - **Auto-expand to show every captured player** (off by default) — raise past the limit when more players are in the fight.
  - **Show the meter only during combat** (off by default) — collapse the overlay to its header between pulls.
- All apply to an open overlay within ~10 seconds and ride the settings backup/restore file.
- Still to come in the visual group (they need native window work, best verified on a desktop): expand-upwards, snap-to-edge, drag-to-resize, per-element fonts/colors, background photo, glow effects, a separate Party-DPS overlay, and long-name scrolling.

## Combat power on the overlay (0.2.139)

- The overlay now shows **your combat power** beside your name ("You: Name · CP 48.2K") when the game reports it, read from the same recorded character info the saved log uses. Blank when not captured; on by default, toggle in **Settings → Live meter overlay**.

## Training-dummy parse readout (0.2.138)

- When you're hitting a **training dummy** (a Punching Bag / balance-test NPC), the live meter and overlay now show a dedicated **dummy parse** line: elapsed time vs the standard parse window, your DPS, and the party total to the dummy — with a ✓ once the window is reached. Detected from the dummy's catalog flag (`isDummy`); shown only on a dummy, never estimated.
- **Settings → Combat records:** a toggle (on by default) and a **parse window** value (default 60s, 5–3600) that defines the standard dummy-parse length. Both apply live and ride the settings backup/restore file.
- Completes the combat-records group alongside 0.2.136's reset-after-battle and record cap. (Save-combat-records on/off remains the one deferred item there, as it touches the autosave path.)

## Shining Mau Totem no longer shows as a boss on the logs page (0.2.137)

- The public logs viewer (and the in-app combat review) could still list the **Shining Mau Totem** — a miniboss — in the boss list and boss progression, because older logs (and logs classified by a server that predates the catalog fix) carry a stale `is_boss` flag baked in. The viewer now applies the same verified miniboss override client-side (`combat-review.js`): the totem is never marked "(boss)", never appears in the Remaining-boss-HP table or the boss-HP graph line, and is filtered out of the boss-attempt progression and attempts tables — regardless of what a stale log or server said.
- Newly saved logs were already correct at the source (the client bakes `is_boss` from `npc_info`, which carries the 0.2.132 override); this release fixes the display for logs recorded or classified before that. Covered by `tests/test_boss_display.py`.

## Combat-records settings: reset-after-battle and record cap (0.2.136)

- **Clear the live meter after a battle ends** (on by default): once combat has been idle past a **reset delay** (default 5s, 1–120), the live meter and overlay clear to a "Ready — waiting for the next fight" state instead of leaving the last pull pinned. **Settings → Combat records.**
- **Keep up to N past combats** (default 20, 1–500): caps how many finished encounters the segment list retains.
- The recorded data is never discarded by these — a cleared battle's details stay available in the segment list (and in the whole-session view) until replaced. Changes apply live to a running meter and carry in the settings backup/restore file.
- Still to come in this group: save-combat-records on/off and the training-dummy record-time tracking.

## Overlay target HP, time-to-kill, and death indicator (0.2.135)

- **Current target remaining HP** on the overlay (opt-in): shows the target's HP % and current/max when the game reports it — e.g. "Target Boss 42% (420K/1.0M)". Off by default (respecting the earlier overlay-HP preference); enable in **Settings → Live meter overlay**. Shown only when real HP was captured; never estimated.
- **Time-to-kill (TTK)** for the current target (opt-in, off by default): the target's remaining HP ÷ the party's current DPS to it. Blank unless HP was observed, so it is never a guess.
- **Party-member death indicator** (on by default): a player who has died shows a DEAD badge and dims until a later HP>0 sample revives the row, tracked live from recorded death/HP telemetry.
- All three are packet-sourced and ride the settings backup/restore added in 0.2.134.

## Overlay combat info and settings backup (0.2.134)

- **Your contribution on the overlay.** The meter now shows your share of the current encounter's damage — "Your contribution: 42% · 1.2M (18.3K/s)" — computed from the same recorded damage as the player table, not invented. On by default; toggle in **Settings → Live meter overlay**.
- **Current target with per-player DPS.** The overlay shows the enemy you're hitting most and each contributor's DPS to it, so you can see who's actually on the priority target. The target is inferred from your own recorded damage; shown only for enemies (never party members). Toggle in Settings.
- **Settings backup / restore.** **Settings → Settings backup** exports all overlay and app settings to a JSON file you can keep or share, and imports one back. Import validates every field and ignores unknown or tampered keys, so a hand-edited or foreign file can't inject arbitrary state.
- Every new number stays packet-sourced; nothing is estimated or invented.

## Live meter run segmentation, overlay lifecycle, and collapse-to-tray (0.2.133)

- **Multiple runs are no longer collapsed into one "partial" instance.** The decoder reports a stale map id across some zone loads (it stayed on the dungeon id even after a teleport out), so run segmentation — which keyed on the map/instance value changing — never fired, and every re-entry piled into one run. The live view then merged them all and showed every player seen across the session (e.g. **17 "players" in one instance**), with every run flagged partial. Segmentation now keys on the reliable signal a real capture carries: **a genuine zone load (instance re-entry, teleport, revive into a new instance) reassigns your own actor id**, while an in-instance phase teleport keeps it. Replaying a real multi-run diagnostic: one run that the capture joined mid-pull (correctly partial) plus three fully-observed re-entries, each its own run with its own party — not one 17-player blob. An in-instance mechanic phase that only pauses DPS still stays one continuing run, so the live meter does not reset mid-fight.
- **Partial capture now reflects reality.** A run whose instance entry we actually witnessed (a zone load during capture) is no longer flagged partial; only a run the capture joined already in progress is. "All runs say partial even when started from the beginning" is fixed.
- **Overlay lifecycle.** The transparent overlay now closes when you Stop the meter, and it self-closes when the app goes away — window closed, quit, or killed — via a lightweight parent-liveness check, so a stale meter can no longer stay pinned on top after the app is gone.
- **Re-acquired identity on the overlay.** After a tele/port/revive/instance change your actor id is reassigned; the overlay now shows a "You: <name>" confirmation that reappears once your identity is picked back up.
- **Collapse to the system tray (Windows, macOS, Linux).** New **Settings → Collapse to tray**: when enabled, closing the window keeps the app, meter and overlay running behind a tray icon with Open and Quit. Off by default; needs no extra install (pystray is bundled) and degrades to the normal "closing the window stops the app" behaviour where no tray backend is available.

## Shining Mau Totem is a miniboss, and a verified NPC-role override layer (0.2.132)

- Shining Mau Totem was being treated as an encounter boss; it is a miniboss and no longer headlines a fight as the boss. Added a verified local NPC-role override layer (`meter/a2parser/data/npc_role_overrides.json`, applied in `npc_info`) so corrections to the upstream catalog's boss/role flags survive a catalog refresh, and recording the intended major/miniboss/world-boss role that the catalog itself does not yet carry.
- Captured a large live-meter & overlay quality-of-life workstream in the roadmap (`docs/COMBAT_ROADMAP.md` §8): the reported capture/overlay bugs with their root causes (several need a current-build diagnostic capture to fix without guessing), plus the full visual/settings/combat-info/notifications/backup vision and a long-term RivaTuner Statistics Server item. No behavior change from the roadmap entry itself.

## Manual install path and Live Meter as the first tab (0.2.131)

- Add a game install folder by hand when auto-detection misses your copy: **Settings → Add install folder manually** (or `install-version --add-path "<folder>"`). The folder is accepted only when it actually looks like an AION 2 install (it contains `AION2.exe` or the shipped `Content\Paks`), then it is stored, selected and behaves exactly like a detected install for capture and version signals; remove it with the same control or `--remove-path`. This covers PURPLE and any other copy whose Windows registration is missing.
- **Live Meter is now the first tab** and the app's landing page, so recording combat is one step away on launch. The other tabs are unchanged, just reordered after it.

## PURPLE launcher version detection (0.2.130)

- `install-version` now reads the NCSOFT (PURPLE) launcher's own run record for AION 2 Global (`%LOCALAPPDATA%\NCSOFT\NccrData\com.ncsoft.aion2global\*.execution.json`) and reports the game version and build it logged (`appVersion` 2.0.6, `appBuildNumber`). This confirms a PURPLE AION 2 Global install and cross-checks its version independently of the launcher-stamped executable ProductVersion — and still surfaces the version even when the game's install folder was not located automatically (the Windows uninstall entry is the only machine-readable path source found on a real install; the launcher breadcrumb carries the version but no path). Only the two version fields are read; the account ids in the sibling `extra.json` are never touched. Verified against a real PURPLE install.

## Pantheon deity names and a ground-truth Genus/Pantheon capture (0.2.129)

- Character import now labels each Pantheon deity with its proper name (Justice → Nezekan, Time → Siel, Illusion → Kaisinel, …), transcribed from the in-game Pantheon screen — the official API carries only the effect-category totals. "Destruction" was not on the observed board, so its deity name is left unrecorded rather than guessed.
- Added the first ground-truth capture of the in-game Genus Insight and Pantheon (`data/global/genus_pantheon_observed.json`): one character's five genus levels and Analysis Effect lines, the nine Pantheon deities' display values, and 15/94 collection progress, with full provenance. It confirms the five modelled genera and the level-to-10 progression, and shows re-analysis cost scales with genus level (so the modelled flat analysis cost is a base figure). It is a reference to validate the model against — character-specific, not a per-level rule, and not fed into the damage model.

## Cross-launcher install comparison reports content overlap (0.2.128)

- `install-version` now quantifies how much two installs' shipped content actually overlaps instead of a bare match/differ on the fingerprint digest. Measured against a real Steam and PURPLE install of nominally the same game: 743 of 758 packages were byte-identical, 15 content chunks were drifted a small amount (same names, slightly different sizes), and none were added or removed — the signature of the same content base at a different patch/hotfix tick, not a launcher-specific repackaging and not two different games. The comparator (`compare_installs`) now reports identical / drifted / only-some package counts and the identical fraction, names a sample of the drifted packages, and keeps *not* claiming a shared launcher-independent version key when the fingerprints differ. Finding: neither the executable ProductVersion nor the raw content set aligns exactly across launchers, because installs drift by patch revision independently — so the content fingerprint stays a diagnostic signal, never an authoritative cross-launcher key.

## Launcher-independent content fingerprint (0.2.127)

- The installed-content fingerprint now keys on each package's **file name only**, not its folder path. The launchers nest the content differently — PURPLE under `Aion2/Content/Paks`, Steam with `Content/Paks` at the install root — so including the parent path made identical game content hash differently across launchers, defeating the fingerprint's whole purpose as a store-independent version signal. Verified against a real Steam install's package listing (the recursive sweep there also surfaced Chromium-webview `.pak` resources outside `Content/Paks`, which the non-recursive scan already excludes). Whether a given Steam and PURPLE install of the same patch share one fingerprint is confirmed per install; the comparator reports agreement or the specific difference rather than assuming it.

## npc-evidence reads a folder of logs too (0.2.126)

- `aion2calc npc-evidence` now accepts a folder of a2log files, not only individual files, matching how `defeats` already works — point either at a directory to analyze your whole local corpus offline. Both commands now share one loader that skips a missing or malformed file with a note instead of failing the run, so one bad capture never loses the rest. No change to the server path or to the evidence aggregation.

## Defeat dedup also separates balance patches (0.2.125)

- `aion2calc defeats` no longer folds together two clears of the same boss recorded on **different game patches** — a kill under one balance patch and a kill under a later one are different balance contexts, so merging them misrepresented clear history across a patch boundary. Grouping now reads `game_patch` too (from the a2log segment locally and the server's per-segment `contexts` for uploads), on the same footing as difficulty and recorded instance: when the field is absent on one side it is not used as a separator, so nothing that matched before stops matching except a real patch disagreement. Group records carry `game_patch`.

## Defeat dedup respects difficulty and recorded instance (0.2.124)

- `aion2calc defeats` no longer merges two clears of the same boss that were recorded at different difficulties (e.g. a normal run and a nightmare run) or in distinct recorded instances — they are genuinely different defeats, and folding them together under-counted clears. Grouping now also reads `difficulty` and `instance_id`, from the a2log segment locally and from the server's per-segment `contexts` block for uploads; when a field is absent on one side it is simply not used as a separator, so nothing that matched before stops matching except a real difficulty/instance disagreement. The text output gains a difficulty column.

## Dedupe boss defeats from your own saved logs (0.2.123)

- `aion2calc defeats` now accepts local a2log files or folders of them, not only the community server: point it at your own saved `.a2log.json` corpus to collapse the same boss kill recorded from several party members' perspectives into one defeat, so offline respawn/availability and clear counts are not inflated by duplicate uploads. Each saved fight segment becomes one perspective; grouping still uses boss, region, shared party identities and matching duration, and never merges non-overlapping rosters. No change to the server path or the dedupe heuristic.
- Fix a latent `UnboundLocalError` in the CLI: a redundant function-local `Path` import in the `render` branch shadowed the module import, so subcommands that build a filesystem path (e.g. `render`, `character --export`, local-file `npc-evidence`) could crash. The module import is now used throughout.

## Release pipeline guard (0.2.122)

- Run the release CI's lint (`pyflakes`) inside the test suite so a lint error that would block the release job is caught by a normal `pytest` run, not only after a merge. A stray f-string had blocked 0.2.121 from being cut until it was fixed; this prevents that class of regression recurring. No behavior change to the app.

## Live meter stays through DPS-stop mechanics (0.2.121)

- Keep the live meter and overlay from resetting when a mechanic stops your DPS. A mid-fight self zone-transition (a teleport or phase) no longer blanks the latest view: the continuing run's segments are re-joined and each player's totals carry across the pause. A genuinely separate pull (a real combat gap or a new run/instance) still starts its own encounter, and explicit segment, whole-session and saved-log views are unchanged.
- Keep live capture running across an instance/zone transition: a transient error handling one capture packet during the transition is recorded in diagnostics instead of stopping the meter.
- Record a launcher-independent shipped-content fingerprint alongside the executable Product version, and add `aion2calc install-version`, `calibrate`, `npc-evidence`, `defeats` and `doctor` helper commands (see the docs). Record Pantheon deity stat effects from the official profile.

## Automatic encounter catalog context (0.2.95)

- Resolve missing PvE category and difficulty using exact recorded instance/map IDs and explicit NPC catalog category/tier fields. Unique recorded NPC instance matches can suggest a zone when entry metadata is missing, without filling the recorded instance ID or proving entry.
- Recompute bounded context evidence on import and upload; preserve manual post-capture corrections. Conflicting map/instance/NPC evidence and suggestions without a recorded instance keep samples unranked. Unknown IDs, multiple tiers and missing data remain visible.
- Add an Automatic encounter context panel shared by desktop, Pages and the server viewer, with recorded IDs, catalog candidates, category/tier records and conflicts. Include this evidence in mapping reports and live diagnostics.
- Re-audit all 14 localized upstream NPC/dungeon tables at commit 4cc5a513531fb6910f23dc3a7d250fa440125934: no added, removed or changed records. Catalog applicability to individual installed builds and missing NPC portraits remain unverified.

## Connected recording review (0.2.94)

- Review 2–32 connected stopped recording parts together on desktop and in shared Pages/server review, with mode-specific recording totals, source encounters, provenance and export/back controls.
- Require consistent recording IDs/scopes, unique parts/tokens, exact predecessor ranges and ordered non-overlapping encounter timestamps. Reject ambiguous, missing, active, incompatible or oversized chains without changing source files.
- Join player totals only by recorded region/server/database character identity; preserve unresolved actors separately and namespace entity/run references by part. Keep source encounter/run boundaries and original entry/completion evidence.
- Retain stable run tokens, origin record sequences and observed entry/final-boss evidence in new captures. Show combined run timing only when the selected chain contains consistent origin/entry and corroborating configured boss-death evidence; older captures remain unavailable.
- Combined reviews remain unranked, excluded from contribution and blocked from server upload. Source parts retain their own rankings/profiles; no completion or eligibility is inherited.
- Fix oversized graph legend SVGs that caused large blank areas above the plot on desktop and Pages.

## Zone actor identity and pet ownership (0.2.93)

- Reset zone-scoped player IDs, names, roster, NPC state and pet ownership at an observed idle zone transition before decoding the new zone's identities. Preserve earlier encounters in session history.
- Resolve name-based pet owner fields only when one current actor matches. Explicit owner IDs remain supported; ambiguous names are not merged.
- Prevent old player IDs from attracting pets in a later dungeon and appearing as extra team-member rows. Previously saved logs are not rewritten.

## Overlay metric rows (0.2.92)

- Hide overlay rows with zero recorded amount in the selected DPS, HPS or D.Taken metric. Retain their effects in other tabs and saved logs.
- Show actor IDs below repeated names and explain that their identity/ownership is unresolved. Do not merge different actors solely by matching names.
- Show an explicit empty-metric message when combat exists but the selected metric has no recorded effects.

## Recording-part continuity metadata (0.2.91)

- Default overlay rate and total/share numbers to black. Add separate saved color pickers in Settings, shared by DPS/HPS/D.Taken, with a reset button and automatic overlay refresh.

- Record retained decoded-effect ranges, capture/identity contexts and predecessor tokens for new archive parts. Preserve metadata through imports/uploads.
- Show continuity details in recording-part navigation: gaps, overlaps, duplicate parts, changed contexts, unavailable predecessors and connecting submitted ranges.
- Compare all available local parts before paging. Server comparisons use public available parts only, including predecessor checks across pages.
- Counters and tokens are submitted metadata, not verified packet continuity. Parts stay separate; no totals, run completion or ranking eligibility are inherited. Older logs remain unavailable rather than receiving invented ranges.

## Overlay metrics and partial-capture links (0.2.90)

- Add persistent DPS, HPS and D.Taken overlay buttons below Meter/Plan/Hide, with metric-specific sorting, rate, total and share.
- Use recorded encounter spans for healing/incoming rates while retaining the active outgoing DPS clock. Healing alone does not start an encounter.
- Decode explicit summon-owner links in compressed inner packets, improving pet grouping when these records arrive during a partial capture.
- Show Self identity, unnamed actor and linked-pet status in Live Meter and the overlay. Missing identity/ownership packets remain unresolved; diagnostics are still needed to identify unsupported variants.
- Reuse roster/ownership membership sets within each locked snapshot/export to reduce refresh contention in long partial captures; rebuild them for every read.
- Hide the Windows overlay when no supported game window is found or another app has focus; style/opacity initialization failures no longer disable foreground tracking.
- Split the next pull after an observed boss wipe: complete unchanged identified party, all recorded deaths, positive boss HP and two seconds without incoming/outgoing damage. Preserve prior metrics; uncertain/partial death evidence retains normal split rules.

## Recording-part navigation (0.2.89)

- Add **Other parts of this recording** to saved desktop logs and shared desktop/Pages review, with paged results and direct part opening.
- Show part numbers, titles, recorded spans, encounter counts and saved/checkpoint state; preserve the PvE/PvP filter while navigating.
- Shared discovery lists public available uploads only. Private view tokens stay with the current log and are not forwarded to siblings.
- Parts keep separate totals and quality. Matching archive IDs are unverified metadata; gaps/duplicates do not establish a complete run.

## Capture shutdown retention (0.2.88)

- Stop drains queued game payloads for up to five seconds before final saving, rather than immediately discarding them. An executing decoder call cannot be forcibly interrupted.
- Show stopping progress, decoder failures, shutdown discards and successfully drained payload counts in diagnostics and reviewed logs. Successful drains do not count as capture loss; actual errors/discards still do.
- Serialize capture Start/Stop/Clear and block replacement while an old worker or adapter is still stopping. Long diagnostic ZIP compression can take additional time.
- Preserve the legacy combined error/discard counter for compatibility. Older logs cannot separate its causes or recover lost data.

## Encounter clocks and review clarity (0.2.87)

- Automatic inactivity splits wait at least 120 seconds without outgoing player damage. Map/mode changes and manual splits remain explicit boundaries.
- All players share a one-second active damage clock; empty outgoing-damage buckets are excluded. Incoming hits, healing, idle time and deaths do not extend or reset DPS; surviving players continuing to damage increase the shared denominator.
- Add a graph key for total rate bars, trailing 10-second average, player-series line styles and boss HP on the right axis.
- Scope character buttons to the selected encounter timeframe when a specific run is selected. All runs retains the upload-wide character list; plotted events already use the selected encounter.
- Defer soft archive rollover during active combat; hard retention limits still produce labeled incomplete parts. Soft segment limits follow the selected player scope.
- Explain that an archive continuation may lack entry evidence recorded in an earlier part, independently of raw TCP diagnostic recording. The reported public log was Part 3 with a storage boundary and 43 capture-error/discard counts; earlier evidence cannot be reconstructed from that part alone.

## Partial mid-dungeon metrics (0.2.86)

- Default live view automatically shows observed players when local identity is missing, including numbered unnamed actors; nearby players may be included. Self and party membership are never guessed.
- Show partial-capture status in the app and overlay; retained metrics and saved/uploaded log review remain available. Strict Self and Party filters remain selectable.
- Persist partial evidence and keep runs without observed entry or player membership unranked. Updated server processing excludes these samples from community learning.
- Importing partial a2log metrics for local analysis preserves their exclusion from personal optimizer calibration.
- TCP recording remains optional for live decoding; it cannot reconstruct packets sent before capture started.

# Aion 2 Calc 0.2.85

- Fixed Party filtering for captures started mid-instance: earlier retained effects can be matched to the first roster observed later in the same identity context. Later roster changes do not rewrite that initial roster.
- App and overlay show the same recovered Party readings and explain late roster evidence. Self still requires an observed identity or an exact name override; unnamed actors are not assigned to you.
- Late-roster encounters remain reviewable but unranked, and do not establish a complete earlier party roster. Saved logs preserve this evidence.
- Corrected the empty-meter message when effects were decoded but the selected identity/party view cannot yet show them.

# Aion 2 Calc 0.2.84

- Corrected live capture diagnostics that excluded enemies without recorded NPC types before counting missing identities. Identified players and owned pets remain excluded from NPC coverage.
- Reviewed logs and mapping exports now list bounded session actor references with missing NPC types and their recorded effect counts, separately from unmapped catalog IDs. Desktop and Pages show both totals.
- Actor references do not establish a reusable NPC ID, name or boss role. Existing logs need to be reopened locally or reprocessed by an updated server to populate the new detail fields.

# Aion 2 Calc 0.2.83

- Desktop and GitHub Pages community combat logs now include a collapsible PvE **Recorded boss defeats** feed, with local boss/NPC search, build/region filtering, recorded defeat times, roster engagement and source-log links.
- Loads on expansion, supports explicit refresh and rejects stale responses after filter or mode changes. Older/unavailable servers show a retry message without blocking other combat-log views.
- Observations do not establish current availability, verified unique kills or timed-boss roles. Respawn times and physical server/channel remain unknown pending verified evidence. Requires a community server with the boss observation feed.

# Aion 2 Calc 0.2.82

- Fixed premature live-meter archive splits caused by unrelated nearby combat. The storage encounter counter now follows Self, Party and All-player relevance separately, preserving the existing archive size limits.
- Investigated a supplied capture that produced 12 premature parts despite only a few visible encounters. Raw TCP recording remains optional; it does not control combat decoding.

# Aion 2 Calc 0.2.81

- Capture diagnostics now auto-save a metadata ZIP on Stop even when raw TCP recording is unchecked. Added a readable summary, ZIP size/counter feedback and **Open diagnostics folder** so metadata-only exports are easy to locate. Raw payloads remain intentionally absent when not recorded.

- Added optional **Reserve cooldown in rotation** for linked outgoing tactical windows. An entered cooldown keeps matching modeled skill IDs and explicit cooldown groups available before the assumed use, then excludes them for the entered cooldown afterward.
- Saved current/optimized results and Markdown identify matched actions/groups and report unavailable kit matches. Conflicting assumed uses within an explicit shared group are rejected.
- Existing schedules keep their previous behavior unless enabled. Tactical MP, damage, shields, CC success, charges and unrecorded shared cooldown groups remain unmodeled; fixed exclusions do not benefit from reset hooks.

# Aion 2 Calc 0.2.80

- Outgoing action-time assumptions can now retain an active skill or stigma, its trained minimum and an optional supporting effect. Links merge with other personal reserves without dropping stricter requirements.
- Optional effective-cooldown assumptions check reuse separately for each outgoing damage scenario. Saved advice and Markdown show linked requirements, clipped scenario use times and unknown or satisfied reuse status.
- Timing remains user-entered: actual tactical casts, MP/cooldown consumption, offensive-rotation reuse, CC success and shared cooldown groups are not simulated. Empty schedules preserve the existing damage model.

# Aion 2 Calc 0.2.79

- Personal PvE/PvP optimization now accepts explicit outgoing action-time windows for defense or movement. Candidate scoring, rotations, stat weights and the current-character comparison share the entered schedule.
- Scheduled hits, DoTs and pets continue during pauses; cooldown recovery and regeneration continue. Overlapping pauses count once and each scenario clips the schedule to its duration.
- Saved advice, exports and reconstructed reports retain the timing assumptions and clipped totals. Community references remain unpaused. Actual defensive casts, tactical MP/cooldowns and CC success are not inferred.

# Aion 2 Calc 0.2.78

- Missing-image reports now include validated displayed asset references where available: region-scoped official IDs, catalog item slugs and skill IDs remain separate.
- Added **Export image failures** to desktop/Pages log and character-build views, with download feedback.
- Reports expose retention/truncation limits and omit full URLs, portraits, character names, stats and credentials. This identifies failures for investigation; it does not create trusted mappings or retrieve missing artwork.

# Aion 2 Calc 0.2.77

- Added a pinned encounter-catalog refresh command that stages NPC/dungeon tables with schema checks, hashes and an ID-change audit for release review.
- New mapping coverage includes the community source commit and check date on desktop and Pages. Game-build applicability remains explicitly unestablished.
- Audited all 14 localized tables: the existing 9,780 NPC IDs and 58 dungeon IDs match the checked upstream snapshot. No new mappings or portraits are claimed.

# Aion 2 Calc 0.2.76

- Settings now offers **Re-index cached icons**, with progress and a completion summary, to recover official item, skill, pet, wing, title and board references from previously imported profiles.
- Re-indexing uses original import times, preserves newer references and flags conflicting icons rather than using an ambiguous fallback. Saved builds and historical logs are retained.
- Image coverage exports include the last re-index summary. Re-indexing does not fetch new profiles, validate remote image availability or add NPC/boss mappings.

# Aion 2 Calc 0.2.75

Yellow information and warning panels now have a consistent small vertical margin (3px, approximately 2pt), including adjacent panels and panels directly below overview metrics. The shared stylesheet covers desktop views and GitHub Pages: optimizer summaries, HP/skill reserves, combat-log notices, diagnostics, uploads and expandable information panels. Explicit larger view spacing remains in effect.

Pet Genus Insight results now show five genus selectors, a nine-slot ring and a full analysis list. The manual editor also shows the ring. Missing snapshot levels and lines are explicitly not recorded, rather than looking like an empty successful import; links explain where to save actual in-game allocations and recalculate. The official profile currently supplies equipped pet details, not Insight allocations. Ring colors represent recording status, not inferred rarity or grades.

Gear & Advice now shows sticky progress beside its controls, with actual job stages, an indeterminate progress bar and elapsed time. Completed jobs show a scroll-down prompt and View results button. Duplicate starts are disabled, and returning to the page retains the current job's feedback and completed result. Missing saved Genus levels in advice are labeled not recorded rather than Lv 0; possible recommended lines remain separate from owned rolls.

This extends the earlier expandable-menu spacing to the bordered notice panels themselves. Common scoring and capture behavior are unchanged.

# Aion 2 Calc 0.2.74

Live Meter no longer offers session-wide encounter type, build, difficulty, zone or region overrides, and ignores their legacy browser settings. Capture uses automatic evidence; unidentified metadata remains unknown. The live configuration API rejects classification changes.

Completed saved logs support corrections to one encounter or every encounter with the same recorded run ID. Only changed fields propagate; boss name stays encounter-specific and region stays session-wide. Active captures have no correction form. Saved corrections do not rewrite an already uploaded copy.

Character build headers now show gear score from the official profile's gearScore or item-level stat, alongside combat power. The Korean item-level label is translated. Secondary-stat effects supplied as text now render correctly instead of showing “: Unavailable”; empty entries are hidden. The shared viewer applies to desktop and Pages. Common scoring is unchanged; no server update is required.

# Aion 2 Calc 0.2.73

Personal PvE and PvP pressure windows now accept an optional assumed effective cooldown for their linked skill. Repeated activations within each scenario must respect the largest supplied cooldown for that skill. Blank stays unknown, zero permits immediate reuse, and entries at the same start count as one activation. Separate encounter scenarios are checked independently with all skills initially ready.

Saved Results and Markdown show activation starts, shortest reuse gaps and whether spacing satisfies the entered assumption. Changing a linked skill clears its previous cooldown input. Charges, resets, shared groups and outgoing action-time costs remain unmodeled; no catalog cooldown or tactical success is inferred. Review effective cooldown assumptions when gear or cooldown reduction changes.

Common scoring is unchanged; no server update is required. Action-time integration and asset/catalog re-indexing remain pending.

# Aion 2 Calc 0.2.72

Personal pressure-reduction windows can now link a class skill, its minimum trained level and an optional active-skill supporting effect. The optimizer automatically unions those requirements with personal reserves, preserves stricter minimums, keeps linked stigmas equipped and enforces supporting-effect unlocks through trained points, fixed bonuses and connected Daevanion nodes. Requests that exceed effect slots or point budgets fail explicitly.

Saved Results and Markdown show the linked requirements. All links apply, including zero-duration windows; unlinked windows remain manual assumptions. Links retain allocations, not casts: timing, reduction percentages, immunity, cooldowns, tactical success and outgoing damage costs are still user assumptions or unmodeled.

Common scoring is unchanged; no server update is required. Cooldown and opportunity-cost modeling remain next.

# Aion 2 Calc 0.2.71

Personal PvE and PvP survivability scenarios now support timed pressure-reduction assumptions for defense, control or movement. Enter up to eight windows per scenario. The optimizer checks peak ongoing pressure across their boundaries and the healing schedule, uses only the strongest overlapping reduction, and keeps the initial hit unchanged.

Saved Results and Markdown retain timings and compare required HP with the same healing but no added reductions. These are explicit manual assumptions; skill casts, cooldowns, immunity, tactical success and outgoing damage costs are not simulated. Skill/supporting-effect reserves remain separate. Add a no-reduction scenario to constrain the build for failed execution.

Common community scoring is unchanged; no server update is needed. Verified skill coefficients and full opponent matchup scoring remain future work.

# Aion 2 Calc 0.2.70

Overlay refresh failures now show the HTTP/response/timeout reason, last successful refresh age and a Retry button. Last readings remain visible with capture status explicitly unknown. Overlay polling skips auxiliary catalog and installation work. Status requests return a clear busy error after a bounded wait for the decoder lock. Run and identity metadata are captured together to avoid reading them across a session replacement.

Diagnostics export no longer calls the combat display snapshot. It can export counters, recorded status failures and opted-in TCP payloads even if graph aggregation fails; a busy decoder produces explicitly best-effort metadata. Cached display context includes its timestamp, and the no-payload message explains that counters remain useful without TCP recording.

This improves recovery and evidence collection for the reported connection warning; the original failure has not yet been reproduced. Optimizer CC, mobility and defensive timing work remains next. No server update or community evaluator change is required.

# Aion 2 Calc 0.2.69

Supporting-effect reserves now allow unlocks that depend on Daevanion levels. The optimizer jointly allocates trained points and connected board nodes while respecting skill, Daevanion and HP reserves. It requires a feasible allocation before damage search, preserves effective-level floors during point polishing, and validates the final effects. Requests that cannot be satisfied within the budgets and solver time limit fail explicitly.

Saved results and Markdown show each required effective level and its trained, Daevanion and fixed-bonus contributions. Utility effects remain user-selected constraints; tactical CC, mobility, shields and matchup simulation are still future work. Common community scoring is unchanged; no server update is needed.

# Aion 2 Calc 0.2.68

Personal skill reserves now support specific supporting effects on active skills. The optimizer retains selected effects while searching the remaining damage choices. Minimum trained levels automatically cover effect unlocks and selection-slot gates using fixed gear bonuses, with the same skill-point budget. Saved results and Markdown list the retained effects.

Effects that require changeable Daevanion levels beyond the guaranteed trained-plus-gear floor are rejected in this first version. Stigma effects remain automatic. Utility effects are preserved by user choice, not ranked by inferred defensive, CC or mobility coefficients. Canonical community scoring is unchanged; no server evaluator update is required.

# Aion 2 Calc 0.2.67

Personal survival settings can import an exported optimized PvP result as an opponent pressure benchmark. Choose sustained or burst-average modeled DPS, explicitly enter an incoming scale, and choose the pressure window. Saved results and Markdown retain the original result label, class, score, duration, model note and scale alongside editable assumptions.

This reuses a saved damage estimate; it does not simulate a duel, infer mitigation against your gear, refresh an opponent profile or reconstruct peak burst from average DPS. Legacy durations are labeled when absent from the source objective. PvE/advice results are rejected. Up to eight pressure scenarios share the existing strictest HP reserve constraint. CC, mobility and defensive-ability interactions remain pending. Canonical scoring is unchanged; no server evaluator update is required.

# Aion 2 Calc 0.2.66

Personal survivability pressure scenarios now support healing delay and duration. This covers assumptions such as a healer reacting late or healing ending before incoming pressure stops. The HP constraint uses the largest ongoing damage deficit, never banks excess healing, and preserves the initial burst as a separate requirement. Default zero delay and blank duration retain the previous constant-healing behavior; zero duration disables healing in that scenario.

Results, recovered views and Markdown show the timing assumptions and peak pressure deficit. Timings remain user assumptions; this does not simulate defensive abilities, crowd control, movement, armor changes or optimized opponent builds. Imported gross damage windows still start with zero healing and sustained pressure. Live Meter now shows capture-stage counters and diagnostics retain scope, roster/identity availability and filter visibility even when raw TCP recording is off. The raw-recording checkbox is explicitly labeled optional; the reported checkbox-dependent capture failure has not been reproduced or confirmed. Canonical community scoring is unchanged; no server evaluator update is required.

# Aion 2 Calc 0.2.65

Survivability settings can import a recorded incoming-damage scenario from an exported a2log JSON file. Choose the encounter, player recipient and rolling time window. The largest recorded gross damage window becomes a burst requirement, with zero additional sustained damage or healing to avoid counting the same pressure twice. Recorded deaths reset the window so observed separate lives are not combined. Review your maximum HP and positive reserve before optimizing.

Saved results retain the recording label, recipient, peak window, largest hit and event count alongside editable assumptions. These are user-imported observations, not authenticated telemetry or a matchup simulation. Damage reflects the recorded recipient's defenses; packet loss can understate pressure. Crowd control, mobility, armor changes and opponent-build simulation remain future work. Expandable information headings and contents have a small consistent spacing gap in the desktop app and Pages. Live Meter now shows capture-stage counters and diagnostics retain scope, roster/identity availability and filter visibility even when raw TCP recording is off. The raw-recording checkbox is explicitly labeled optional; the reported checkbox-dependent capture failure has not been reproduced or confirmed. Canonical community scoring is unchanged; no server evaluator update is required.

# Aion 2 Calc 0.2.64

My Character offers a saved damage-objective choice: the existing primary scenario or balanced 50/50 PvE boss/dummy or PvP sustained/burst scoring. Balanced personal optimization uses the frozen imported gear, saved Genus lines, point totals and the same HP/skill reserves across both scenarios. The existing primary objective remains the default; balanced simulations take longer.

Current-build specialty/rotation evaluation uses the selected objective too. Results, Saved Results, Markdown and build differences retain objective weights, component DPS and combined score. The reported gain compares matching objectives, while each scenario's DPS remains separately available. Skill shares, opener, macro and sensitivity remain primary-scenario views; a higher combined score may trade away primary damage. Board proposals remain approximate, accepted against full weighted scoring. No global optimum or competitive PvP efficacy is claimed.

This personal-search option does not change the canonical common-loadout scoring model or require a server evaluator update. PvP crowd control, mobility, opponent builds and full survivability modeling remain future work; the current HP and trained-skill constraints still apply.

# Aion 2 Calc 0.2.63

Automatic storage rollover no longer treats an unidentified/filtered-out session as a decoder failure. When the selected Self/Party filter cannot form a report, capture continues and rollover retries after five seconds, preserving the bounded current session. Live Meter shows a deferred-archive warning. Identity and party filtering remain enforced; unknown nearby players are not silently included. If identity remains unresolved, ordinary retention limits and loss counters still apply. Actual decoder failures and failed disk saves remain errors.

The common-comparison evaluator keeps model revision 0.2.62 for this capture-only fix, so clients remain compatible with a server using that released model. Application versions and scoring-model revisions are now separate.

# Aion 2 Calc 0.2.62

Community comparison contributions now refine the combined PvE or experimental PvP objective directly. Two independent scenario searches seed a weighted refinement of specialties, skill points, stigmas, crystal-board allocation and priority. Every comparison uses the full configured scenario durations and existing equal weights. The best independently evaluated seed remains eligible, so a weaker refinement is not published as the winner.

Board allocation still uses approximate separable curves and finite-difference stat weights; full weighted evaluation accepts or rejects the proposed allocation. This remains a local search, not proof of a global optimum. Cached contributions record the search revision and selection scores. The extra refinement increases calculation time and reports its progress.

This checkpoint changes anonymous common-loadout contribution searches. Personal-build optimization, HP/skill reserves and fixed Genus inputs retain their existing behavior. PvP is still a stationary damage proxy without competitive crowd-control, movement, opponent survival or win-rate modeling. Servers must use the matching model release before accepting its scope.

# Aion 2 Calc 0.2.61

Reduce Windows capture pressure by requesting an 8 MiB Npcap kernel buffer per adapter before sniffing. Capture uses non-promiscuous mode. Diagnostics record whether the buffer request succeeded; a rejected request retains the backend default and shows a warning.

Opt-in TCP diagnostics batch disk writes with a bounded 256 KiB buffer, flushing during recording and before export. Export still copies a fixed prefix while capture continues. Write/flush failures remain visible; failed recordings are retained. A sudden process termination can lose the unflushed diagnostic tail; combat logging is separate.

Analysis of the supplied 0.2.59 recording found capture-driver drops and long TCP forwarding gaps. Replaying its retained segments with 0.2.60 reduced the longest forwarding gap from about 521 seconds to 7.6 seconds. This is a transport replay, not proof of complete combat decoding or loss-free capture. Keep 0.2.60's bounded TCP recovery and incomplete-capture reporting; missing data cannot be reconstructed.

# Aion 2 Calc 0.2.60

Prevent known capture stalls after a missing TCP chunk: allow normal packet reordering for five seconds, then resume from fresh bytes with a recorded lossy boundary instead of buffering later encounters indefinitely. Queue limits and observed replacement SYN also reset stale partial decoder framing. Recovery splits the encounter, preserves earlier data and records capture loss for ranking eligibility. Live Meter displays the recovery count. Missing packets are not reconstructed.

An enemy filter from a previous encounter is cleared when that enemy is absent from the selected combat, so a new pull is visible in both the desktop meter and overlay. Explicit historical encounter selections remain available.

Capture errors now reach the displayed meter status and Start/Stop control instead of being discarded as failed status requests. Meter polling has a timeout and retries; desktop and overlay retain the last readings with a visible connection warning when refresh fails. An interrupted view does not establish whether capture is still running.

The Live Combat Session explorer also follows new encounters by default, rather than staying on its first encounter. Selecting a historical encounter or run pins it; enable **Follow latest encounter** to resume following. Saved-log and shared-log viewers retain their normal historical selection behavior.

The overlay follows the latest encounter independently of desktop history/enemy selections. Live Meter labels a pinned or historical view and offers Follow latest combat. Diagnostics show the age of the last forwarded game data and decoded effect to distinguish idle combat from missing input; these ages are included in diagnostic exports.

These address confirmed code paths that can hide or interrupt subsequent combat. The reported 0.2.58 incident has no diagnostic archive yet, so its specific cause is not established. Capture should continue across encounters without reopening the overlay.

# Aion 2 Calc 0.2.59

Overview can generate a separate common-budget community comparison for PvE or PvP. Two anonymous common-loadout searches are scored with the same weighted objective; completed results are cached by scoring inputs, reused across restarts and retained when submission fails. Personal gear, point totals, Genus and survival/trained-skill constraints are never trimmed into a shared candidate. Progress survives tab navigation. Model calculation jobs serialize to avoid shared optimizer/calibration state races.

New Steam live captures automatically record the selected install's exact build number as their comparison key. Build namespaces remain separate internally; desktop, Pages and shared review display build numbers and retain provenance. No named build or decimal version is required. Historical logs are not assigned today's build. Generic executable/engine versions and unrecognized PURPLE build metadata remain unavailable. Other ranking eligibility requirements still apply.

# Aion 2 Calc 0.2.58

Bundle fresh PvP comparison examples for all eight classes. Each class has separate sustained and burst allocation searches; both candidates are independently scored using equal-weight sustained/burst damage, and the stronger candidate is retained. Common gear, fixed example resources, frozen allocations and search provenance make these examples reproducible. They are not progression maxima, global optima or validated competitive PvP builds.

Planner distinguishes bundled common-comparison examples from community presets and displays their weighted scores and search assumptions. PvP conditional critical effects now use the same fixed player-target critical curve as the rest of the PvP model, without importing personal PvE critical calibration.

# Aion 2 Calc 0.2.57

Planner synchronizes one cached canonical PvE and PvP preset per class from servers supporting mode-specific comparison policies. Refresh presets checks again without restarting. Generic class/level/region/mode labels, weighted modeled DPS, comparison assumptions and last-check time distinguish community comparisons from bundled examples. Personal runs remain in Saved Results.

Planner can generate class examples separately in PvE or experimental PvP mode. Eligible anonymous class and character optimizations submit allocations against the server's authoritative policy. Responses are bounded and validated; snapshots preserve common gear, score components and scope. Servers without v2 support use the existing PvE path. Personal Genus/HP/skill constraints and over-budget builds are not silently converted into common-loadout candidates. PvP hotbar reconstruction uses the player-target kit.

# Aion 2 Calc 0.2.56

Adds a versioned common-loadout scoring foundation for canonical PvE and PvP presets. Comparisons use fixed example budgets and equal weighting of two mode-specific damage scenarios. Each scope records the model, class data, common loadout and policy so changed inputs cannot be compared silently. Submitted gear, reported scores and personal constraints are excluded.

PvP scores remain experimental stationary damage estimates. Server storage, preset synchronization and Planner selection follow in subsequent checkpoints. Shared budgets describe a comparison, not verified character progression maxima.

# Aion 2 Calc 0.2.55

My Character includes saved Pet Genus Insight lines in PvE and PvP optimization. Edit and save the same inventory used by Gear & Advice, choose a PvE enemy mix, or disable Genus scoring. Current-build comparisons, optimization and saved reports share a frozen allocation snapshot. The Pet Genus results window and Markdown show line contributions and excluded effects. Unsaved edits must be saved before optimization.

Genus rolls remain fixed; this optimizes other build choices around the lines you own. PvE uses weighted stats as an approximation. PvP includes supported general effects and excludes genus-specific effects whose applicability to players is unverified. Defensive effects, owned collection bonuses and reroll costs are not simulated. Personal Genus builds are excluded from shared presets that use a common loadout.

# Aion 2 Calc 0.2.54

Saved Parts adds **Show recording** and **All recordings** controls. Desktop searches saved session files for the exact recorded archive ID and pages them in part order; Pages filters the files selected locally. Existing upload selections and retry receipts survive recording navigation. Restored files recover their recorded archive metadata.

Parts remain separate reports. Shared archive IDs are grouping metadata, not proof of completeness, authenticity or ownership; no effects are stitched or deduplicated. Initial desktop searches read uncached file metadata and may take time for large archives.

# Aion 2 Calc 0.2.53

Settings → Export image coverage now includes desktop image-proxy HTTP status/error counters alongside browser image failures. Counters are local to the running desktop process and contain only approved source hosts, outcomes, status codes, counts and timestamps. No full image URLs, portrait paths, character identities, credentials or exception text are retained. Cache hits and browser-direct image errors remain distinct from HTTP checks.

Counts describe request attempts rather than unique missing assets; capture the export before closing the app. Existing fetch retries and cache behavior are unchanged.

# Aion 2 Calc 0.2.52

My Character can retain minimum trained active/passive skill levels and keep selected equipped stigmas at minimum levels while maximizing modeled damage. Options persist per character and apply to PvE and PvP; saved results and Markdown retain the constraints. Requests that cannot fit the point/slot budgets fail without publishing an unconstrained fallback. Personal constrained builds stay out of community damage presets.

This preserves allocations, not tactical use: gear/Daevanion bonuses and specialties may change. Utility skills outside the suggested rotation need manual use. Defensive effects, CC, movement and optimized opponent matchups remain unmodeled.

# Aion 2 Calc 0.2.51

Remember up to 200 failed remote image resources in the current browser session. Render a stable placeholder for five minutes instead of repeatedly requesting a failed image on each live/review update. Apply this to desktop equipment/skill artwork and shared combat skill/profile images on desktop and Pages. Retry images clears the session failure list and permits another attempt; combat review rerenders immediately, while Settings asks users to reopen the affected view.

Image coverage exports include browser failure counts, source hosts and recognized public skill IDs, without full URLs, query strings, portrait paths, character identifiers or tokens. Browser error events do not expose an HTTP status or prove a missing catalog mapping. No image failure records are uploaded automatically. The catalog audit found 2,081 bundled item references, all with image URLs and none with official ID fields; official and third-party IDs remain separate.

# Aion 2 Calc 0.2.50

Gear & Advice replaces the free-text genus-line entry with five genus tabs and nine analysis-slot cards. Enter Insight level, stat and exact value, clear individual slots, and save all genera together with explicit progress/error feedback. Drafts stay across genus tabs. Advanced JSON retains older malformed entries for repair instead of silently dropping them.

Validate known genera, levels 0–10, unique unlocked slots 1–9, bounded stat labels and nonnegative numeric/percentage values before replacing saved allocations. Invalid saves preserve the previous inventory. Saving invalidates the on-screen advice so users recalculate rather than viewing old scores against new inputs. Saved advice retains its original allocation snapshot. These are manual entries; official profiles do not expose Genus Insight, and defensive/CC/movement effects are not newly simulated.

# Aion 2 Calc 0.2.49

Fresh official profile imports retain public item/skill/pet/wing/title/board image references by region, kind and recorded ID. Equipment with a missing recorded icon can use an unchanged official reference for the same region/item ID before catalog slug/name fallback. Character identities, gear stats and tokens are not stored in this reference registry. Recorded gear snapshots remain intact; no new remote image search or guessed NPC mapping is performed.

Settings → Game database → Export image coverage downloads aggregate reference coverage and up to 200 missing/changed IDs for troubleshooting. It also counts missing catalog item references. URL presence does not prove the image can be downloaded; HTTP failures and NPC portraits remain follow-up work. Old cached profiles need refreshing to populate these references. No optimizer formulas or score changes.

# Aion 2 Calc 0.2.48

Desktop and Pages add **News**, with official English/global notice and update headlines, publication/retrieval dates, category filters and direct source links. All Pages tabs keep the same banner/navigation, including News. The configured community server caches the fixed official feeds; stale or unavailable sources are explained and official list links remain available offline from the community feed.

No article HTML, unofficial RSS or embedded executable content is loaded. Source announcements are not installed-game version evidence and do not set historical log/ranking builds. Korean/Taiwan feeds, build-to-build matching, regional event timers and broader news sources remain follow-up work. A supporting community server is required for cached headline cards.

# Aion 2 Calc 0.2.47

Saved Parts queues generate and persist a random request ID before sending each file, on desktop and Pages. Recovery exports retain that non-secret ID. Updated servers reuse the accepted report for matching retries under the same upload-key identity (or anonymous scope), content and visibility, including after a client/server restart. Fingerprint checks and explicit uncertain-retry approval remain. Older servers and old uncertain requests without a prior ID can still duplicate; clearing the queue starts fresh request IDs.

A reused request reports that no duplicate was created. Retry receipts do not reissue ownership tokens or private links; use the original My Uploads entry or ownership backup. If the first response and its ownership credentials were lost, this retry cannot recover them. Changed content/visibility returns a conflict; deleted originals return Gone instead of being recreated. These errors stop the queue for review.

This applies to Saved Parts batch uploads using supporting servers. It does not combine archive parts, deduplicate every manual/live-meter upload, coordinate separate queues or repair duplicates already submitted.

# Aion 2 Calc 0.2.46

Imported equipment now retains official item IDs, inventory positions, icons, rarity and enchant levels in optimizer loadouts. Equipment and Gear & Advice show a consistent placeholder when an image is missing or fails. Catalog fallback prefers explicit slugs and unique name matches; grouped item families and ambiguous matches no longer borrow an arbitrary item's picture.

New optimizer reports embed the loadout used for simulation in `build.json`. Current-character evaluation and optimization use frozen copies of that gear; report review and rerender use the saved copy instead of a later import's loadout file. Recovered new reports can therefore show their saved equipment and gear skill bonuses even after the original loadout file changes or disappears. Existing Saved Results snapshots remain unchanged. Older raw build reports without a gear snapshot retain their legacy lookup and explicitly show that the original gear snapshot is unavailable; old equipment cannot be reconstructed retroactively.

This preserves reported equipment visuals and optimizer inputs, not a full official upload-time combat profile. It does not change damage or survivability formulas or recover assets missing from their source.

# Aion 2 Calc 0.2.45

Clicking a character in a combat log opens a focused build view with **Back to log**, preserving the encounter, metric and timeline selections. Desktop and Pages share the view. Display the recorded official portrait, character identity, stats, equipment with inventory slots and rarity borders, skill/passive/stigma images and levels, pets/wings and Daevanion boards when present. Expand Full recorded build information for item rolls, specialties, titles, skins and every other saved official section. Export retains the original profile JSON.

Saved upload-time profiles and manually fetched current previews remain clearly separated. Missing profiles/assets remain unavailable; no gear or historical snapshots are guessed. Image URLs must use HTTPS on supported game asset hosts. Pet genus is shown only if the profile supplies it; the current official snapshot generally lacks genus, so the complete in-game genus planner remains follow-up work.

Daevanion skill/passive level nodes now show their skill images inside the existing rarity-colored ring, with initials as a fallback. Planner build choices use generic class/level/data-region/mode labels such as `sorcerer_45_global_PvE`; missing fields remain `unknown`. This does not create canonical PvP presets or change personal Saved Results names or optimizer scoring.

# Aion 2 Calc 0.2.44

Community Combat Logs replaces Type/build/difficulty in the list with recorded-event count, build and encounter icons. PvP shows each recorded opponent class once; PvE shows catalog-confirmed bosses. Missing classes, absent bosses and missing portraits use the bundled AION 2 emblem with explanatory hover/accessible labels. The current NPC catalog does not contain boss portraits; those remain placeholders until verified assets are available.

Opening a community log carries the selected PvE/PvP mode into its focused review. The Combat mode dropdown filters encounter choices, graphs, tables, timelines and events while preserving original segment indices for rankings. Choose All recorded modes to inspect the full document. Whole-run timing/progression is hidden while a mode filter is active to avoid mixing run-wide totals. Mixed documents appear in both community lists when the server identifies segments of each recorded mode. Mode-specific list counts and aggregates require the corresponding server update; older servers show event count unavailable.

This filters recorded encounter classifications. It does not infer ambiguous PvE/PvP activity inside a single encounter, guess missing opponent identities or change uploaded evidence.

# Aion 2 Calc 0.2.43

**Live Meter → Game installation** lists detected Steam libraries and recognized registered Windows/PURPLE game installs. Choose a copy when several are present; Auto only selects a single discovered copy. The local preference survives application restarts. Removed selections stay unavailable instead of silently switching to another install. Installation paths and the local selector ID are not added to uploaded combat documents.

Installation selection is locked during capture and while combat history is retained. Stop, save/export and clear the session before selecting another copy. Clear also removes retained demo-meter data. Installed build evidence stays with retained live combat when capture is restarted. Capture remains available when no install/version is detected; missing evidence stays unavailable.

Region overrides now use a dropdown with Auto (recorded home server) and the existing official region choices. A manually chosen recording region does not assign that region to opponents or other players. The official server-region cache now writes to the user data directory, including on first use in packaged installations. Installed build IDs are separate from published game builds; automatic build/difficulty inference and discovery of unregistered PURPLE installs remain pending.

# Aion 2 Calc 0.2.42

Discover Steam AION 2 installations from library manifests, including alternate library drives, alongside recognized Windows/PURPLE registrations. Installed build IDs remain separate from official published build labels. Multiple-install/region selection and automatic difficulty inference remain follow-up work.


Combat Logs separates **Saved Parts**, **My Uploads** and **Community Combat Logs** on desktop and Pages. Desktop remembers the selected list tab while opening a focused log and returning; Pages preserves it while opening a local preview. Tabs hide their panels without resetting upload queues. Website Saved Parts means files selected from your computer, not direct access to the desktop archive directory. Arrow keys, Home and End navigate tabs.

Completed-run speed and Boss progression are now permitted read-only community endpoints in the desktop proxy. Boss progression requires catalog-confirmed bosses with observed engagement and excludes players, pets, dummies and catalog non-bosses. Unmapped NPCs do not establish boss roles. The current catalog does not separate every miniboss from a major or world boss; comprehensive miniboss exclusion remains pending verified role metadata. Unknown build/difficulty and ranking eligibility rules are unchanged.

**My Character → Imported before** lists the newest eight imports as buttons that fetch the current official profile. Macro/hotbar suggestions reserve **Right-click** instead of F. This is guidance; the app does not change game bindings.

Recovered old build titles show PvE/PvP and use the saved character sidecar name when available. Generic class titles remain when identity is unavailable. Existing generic recovered titles are upgraded without replacing their result snapshot or timestamp. Recovery entries and explicit run snapshots remain separate historical records.

# Aion 2 Calc 0.2.41

- Recognize map 61 as a user-confirmed arena when player combat is present, retaining an explicit unknown-specific-name label. Catalog revisions now include map evidence and coverage rules so the server can refresh existing coverage.

- My Character optimization preserves the imported flat HP contribution from crystal boards by default, maximizing modeled DPS subject to that reserve. Add a manual minimum or disable preservation for the previous damage-only objective.
- Add up to eight editable incoming-damage scenarios for PvE encounters or PvP opponents. Enter current maximum HP, hit damage after mitigation, incoming DPS, sustained HPS, time window and positive reserve. The strictest assumed requirement constrains the node allocation; show per-scenario HP headroom and worst headroom in results and recovered snapshots.
- Keep HP proxy assumptions visible. Armor, percentage HP, defensive skills, CC, movement, optimized opponent profiles and PvP win probabilities are not modeled in this checkpoint. Gear & Advice remains damage-based. Constrained builds stay local instead of replacing damage-only community presets.
- Reject infeasible HP allocations rather than silently publishing an unconstrained fallback; validate integer solutions, connectivity, budgets and constraints.
- Fix a mapping-coverage false positive when a known dungeon ID is repeated as the map ID (including Fire Temple 600021). Unknown difficulty remains unknown.

# Aion 2 Calc 0.2.40

- Save bounded upload-recovery checkpoints on desktop disk and in Pages browser storage. Restore a saved queue or export/import its recovery file after navigation or restart.
- Verify SHA-256 file fingerprints before retrying or skipping known successful entries; reject changed desktop files again at upload time. Pages requires reselecting original JSON files.
- Mark interrupted or ambiguous requests as uncertain and require explicit retry after checking My uploads. Persistence failures stop further uploads. Recovery contains filenames, titles, fingerprints and report IDs, without upload keys, owner credentials or private links.
- Keep reports independent. This is client recovery, not server idempotency or archive stitching; accepted requests with lost responses may still duplicate when explicitly retried.

# Aion 2 Calc 0.2.39

- Stack supporting effects vertically on the right of skill cards, with effect text, unlock levels and recommendation status beside each number. Fix cramped selection summaries and overlapping text.

- Open saved, analyzed and shared logs in a focused detail view with **Back to combat logs**. History, upload queues and server settings stay on the list screen. Pages local previews use a temporary focused browser view; refresh requires reopening the file.
- Reconstructed rate graphs now offer live-style bars with a trailing 10-second average, player series and time inspection. Timeline adds a seconds ruler, sticky player labels, skill icons, zoom windows and navigation; hover, focus or click shows effect details. Markers represent observed effects, not inferred cast durations. Crowded markers are labeled and remain available in Events.

- Browse saved local logs in pages of 25, reaching older archive parts beyond the previous newest-100 view.
- Add a shared desktop/Pages queue to review and upload up to 100 saved parts sequentially with explicit visibility, per-file results, cancellation between uploads and retry of remaining entries.
- Stop the queue on connection/authentication/rate-limit errors, exclude unfinished checkpoints and retain individual ownership credentials.
- Export a results manifest without upload/ownership keys or private view links. Public/unlisted links can be included.
- Keep parts as independent reports; combined timelines, durable retry/idempotency and automatic archive stitching remain future work.

# Aion 2 Calc 0.2.38

- Fix desktop builds omitting the configured public community upload key, which caused 401 errors for new users. Restore blank-key defaults only for the matching community server; preserve custom servers and personal keys.

- Save long live captures automatically as numbered local archive parts before ordinary history bounds are reached; continue decoding in the next part.
- Retain archive ID/part information through validation, export and shared desktop/Pages/server review. Earlier parts remain in Combat Logs; current live export/upload contains the current part.
- Clear an old part only after an atomic disk save succeeds. A save failure stops capture visibly and preserves memory history.
- Mark storage-boundary parts unranked and remove inherited run-entry evidence. Storage boundaries do not infer kills or completion.
- Per-file limits and the newest-100 local list remain; automatic stitching/batch upload and unusually large All-observed rosters need further work.

# Aion 2 Calc 0.2.37

- Record supported Npcap/libpcap received, buffer-drop and interface/driver-drop counters per adapter. Show partial/unavailable statistics explicitly; zero is not proof of loss-free capture.
- Preserve final statistics on Stop, cumulative evidence across retained-session restarts, saved logs and diagnostic ZIPs. Display evidence in shared desktop/Pages/server quality panels.
- Conservatively exclude recordings with reported positive driver drop counters from rankings. Counters cover capture handles and cannot identify unique lost game effects.
- Keep optional statistics failures separate from decoding and sample handles on their owning thread, with explicit socket cleanup after capture exits.
- Fix selected-pet filters when switching to combined owner rows in shared review.

# Aion 2 Calc 0.2.36

- Fix live pet/spirit totals to collapse into recorded owners by default. Add synchronized Combine pets with owner controls to Live Meter and overlay; keep separate source detail in saved logs.

- Populate PvE difficulty from exact recorded instance IDs when the bundled catalog explicitly lists it; preserve automatic/manual provenance.
- Show map and instance IDs, detected difficulty and current-view unresolved ID count in Live Meter.
- Add Mapping coverage to shared desktop/Pages/server combat review and an exportable JSON report with catalog revision, unresolved NPC/map/instance IDs, retained entity/effect counts and omission notices.
- Include current-view catalog and automatic metadata in diagnostic ZIPs. Reports exclude character names and raw traffic; existing opted-in TCP payloads remain unchanged.
- Correct provenance when editing difficulty, zone or encounter category in saved local logs.
- Unknown category, game build, unrecorded NPC types and PvP outcomes remain unresolved. Catalog reports do not infer kills or automatically trust names.

# Aion 2 Calc 0.2.35

- Style the overlay Hide button with the same dark gradient, gold frame, hover and keyboard focus treatment as the desktop controls.

- Freeze live DPS at the last recorded damage event during healing-only downtime. Show Paused after two seconds without damage; capture continues and new damage resumes the clock. Saved logs retain the full event interval, so historical report rates can differ from live DPS.
- Detect the installed game build from registered Windows installations (Steam manifest or executable version resource). Export build evidence without installation paths. Installed build is separate from the game build used for rankings.
- Resolve recorded server IDs against official regional server lists in the background, with a six-hour cache. Missing or ambiguous IDs remain unresolved.
- Identify Fire Temple Arena from the confirmed map capture, known open-world categories from the map catalog, and dungeon names from recorded instance IDs. Show automatic detection in Live Meter and preserve provenance in shared review. Optional manual overrides remain available.
- Unknown build, difficulty, content and match outcomes remain unknown; additional verified mappings are needed.

# Aion 2 Calc 0.2.34

- Restore the live skill breakdown after tab navigation by invalidating the removed DOM render cache.
- Add per-player ability contribution charts and damage/healing tables to saved/shared log review, including effects, total, share, per-second amount, average, minimum and maximum. Summary defaults to friendly damage done; player filters apply.

- Make Table, Timeline and Events mutually exclusive in the shared desktop, Pages and server combat viewer. Table no longer displays the timeline underneath it. Graph remains an independent toggle.

# Aion 2 Calc 0.2.33

- Show timeline marker details in a visible panel on hover, click or keyboard focus; explain unavailable comparison ranks instead of relying on hidden tooltips.

- Let combat-review users supply a missing character home server and region for a current official profile preview. Manual previews remain separate from upload-time historical snapshots. Pages and server views require server 0.2.18. Show PvP timing without unrelated boss-progression/speed tables.

- Upload Live Meter logs as a background job using a detached session copy. Prepare summaries outside the capture lock so uploads do not monopolize packet decoding; expose upload progress and restore controls after failure.

- Add separate **Optimize PvE build** and **Optimize PvP damage (experimental)** actions. Save PvP results separately and identify their model in reports and recovered results.
- The PvP damage proxy excludes PvE/boss bonuses and PvE calibration. It compares sustained and burst damage against a stationary neutral player target; it does not predict survivability, crowd control, movement, opponent mitigation or win chance. Dedicated PvP progression and verified PvP skill coefficients remain pending.
- Keep experimental PvP results out of PvE community presets.
- Add Live Meter action progress, disabled buttons during requests and completion/error notifications for exports, uploads, screenshots, splits, run completion and overlay controls. Export confirmation includes the saved path.

# Aion 2 Calc 0.2.32

- Remove the live TCP diagnostic record-count and size caps. Stream the complete opted-in session to disk and export ZIPs without loading the full recording into memory.
- Show diagnostic disk usage and recording failures. Preserve raw recordings after a crash or failed export; remove temporary raw files after a successful stopped-session archive.
- Update capture documentation. Available disk space limits recording; long captures take longer to compress. Decoded combat-history limits are unchanged.

# Aion 2 Calc 0.2.31

- Fix shared combat timelines under the server Content Security Policy by drawing markers with SVG attributes instead of blocked inline styles. Correct incoming-damage lanes and independent healing visibility, add a time scale, and restore Timeline when its view button is selected.

- Add skill-specialty recommendations to Gear & Advice without requiring combat logs: effect descriptions, selection numbers, effective levels and unlock requirements, plus automatic stigma effects.
- Save specialty snapshots with calculated advice and optimizer/current-build JSON. Older advice remains readable and explains when recalculation is needed.
- Show effect unlock levels and next thresholds in the optimizer Skills screen and copyable setup.
- Clean invalid specialty choices before each optimizer specialty search after gear/level changes. Use each skill's effect requirements separately from the existing selection-slot level gates, confirmed by the user for this iteration.

# Aion 2 Calc 0.2.30

- Add private report forms to shared combat logs on desktop, Pages and server views, with receipt numbers and clear unverified-report labels.
- Show moderator hold reasons in My uploads and pause visibility/link changes during review; owner deletion and desktop review remain available.
- Pair with server v0.2.16 for private human moderation. Reports never automatically remove a log. Releasing a hold leaves it private for the owner to republish.
- Keep report drafts and submission state through viewer redraws. Original uploads, credentials and downloaded copies remain subject to existing privacy limits.

## 0.2.29

- Fix Npcap installer launch failing with WinError 740: request Windows administrator approval through the normal runas/UAC installer flow.
- Check installation via read-only service registry detection, without starting sc.exe or elevating the application. Unknown detection is shown separately from not installed.
- Explain denied/cancelled UAC approval and distinguish an installed driver from capture access permissions.
- Includes the My uploads ownership/privacy controls from 0.2.28.

## 0.2.28

- Add My uploads to desktop Combat Logs, Pages Logs/shared review and the server viewer: refresh privacy status, change visibility, rotate private links, delete uploads, and back up/import per-upload credentials.
- Save credentials automatically for new desktop/CLI uploads outside public combat files. Desktop storage persists independently of the webview port; browser storage is local to each site/browser. Recover older uploads with their original delete credential.
- Require per-upload credentials for combat-log management. Shared upload keys no longer read private combat logs or authorize deletion. Private view links grant viewing only.
- Update ranking/deduplication indexes when privacy changes, remove private logs from legacy calibration, and disable future HTTP caching for mutable combat-log responses. Privacy cannot recall already downloaded copies or old cached responses.
- Lost original credentials cannot be recovered from a character name or shared upload key. Character identity verification and richer PvP evidence remain pending.

## 0.2.27

- Add optional Encounter insights to shared desktop, Pages and server combat review: healer/recipient pairs, imported buff uptime, observed ability effects and opening sequences, and sampled boss HP milestones.
- Merge overlapping imported buff windows, clip them to encounter duration, expose missing healing attribution and bounded detail omissions. Preserve separate pet sources.
- Recompute insights from retained evidence for local files, saved sessions and shared archives. No cast counts, named mechanic phases, effective healing, support damage credit or cooldown/rotation verdicts are inferred.
- Live cast/buff/resource and movement decoding still require representative protocol evidence.

## Changes in 0.2.26 — death recaps and character trends

- Add a Death recaps tab on desktop, Pages and shared logs, showing up to 10 seconds of recorded incoming damage, received healing and HP before explicit player death markers.
- Show relative event times, last observed incoming hit, latest HP timestamp, short-window and density-limit notices. Unknown killing blows, mitigation and defensives are never inferred.
- Correct pet deaths being added to owner death counts; deduplicate identical player death markers. No markers is labeled explicitly rather than claiming a deathless recording.
- Add Character consistency and trends after personal-record search: matched completed-boss rates, median/range, standard deviation, median absolute deviation, relative variation and upload-ordered history.
- Variation requires 5 matched recordings; recent-five versus previous-five trends require 10. Cap warnings suppress variation/trends.

Updated server v0.2.13 provides community trends and recomputed recaps for older shared logs. Recaps are limited to 200 per session and the last 200 effects/HP samples per window; totals include omitted effects. Split boundaries can shorten windows. Missing healing recipients, HP and death markers remain unavailable. Public trends exclude unranked captures/wipes under the current eligibility policy and do not prove improved play: gear, teammates and fight lengths can differ. Existing capture, PvP and gear-evidence limits remain.

## Changes in 0.2.25 — matched comparisons and historical percentiles

- Show current same-build and reconstructed at-upload standings side by side in desktop, Pages and shared combat review, including run speed.
- Match player comparisons by boss, class, encounter category, build, difficulty, observed party size and instance. Keep personal bests and class distributions separate by party size/instance too.
- Add party-size filters to community browsing and the Pages leaderboard; replace the leaderboard's cross-cohort row number with matched cohort rank.
- Show percentile availability, public sample counts, distinct identities and provisional local/private comparisons. Percentiles need at least 10 samples and five distinct characters, or five distinct parties for run speed. Capped datasets do not receive a percentile.

Requires server v0.2.12 for the new comparison fields. At-upload standings are reconstructed from currently public retained uploads received by that time; deletion, visibility and policy changes can change them. Current means current samples from the log's build, not comparison with a newer build. Ties share midrank percentiles. Small-sample class quartiles remain descriptive and show coverage warnings. HPS depends on healing demand; damage taken is descriptive, not a performance ranking. Upload-time gear cannot establish encounter-time equipment, so gear-adjusted brackets remain unavailable. Unknown party/instance evidence has no formal percentile. Existing capture and PvP evidence limits remain.

## Changes in 0.2.24 — run timing and boss progression

- Review each recorded run independently in desktop, Pages and shared logs: recorded span, encounter time, gaps and verified entry-to-final-boss elapsed time when available.
- Show recorded boss attempts, kills, observed wipes, unknown outcomes, attempts to first recorded clear, best observed wipe HP and recovery gaps.
- Join unresolved manual chunks of the same boss actor instead of counting each split as another pull.
- Add public completed-run speed tables and boss progression summaries with the updated server. Speed comparisons match instance, boss route, build, difficulty and party size; duplicate recordings count once.
- Preserve observed instance-entry times and stable party-roster evidence for future captures.

Speed eligibility requires an observed open-world-to-instance transition, configured final-boss completion, a stable identified party and complete capture evidence. Captures started inside an instance and manual finishes remain reviewable but unranked for speed. Unknown outcomes are not wipes; missing HP/death markers are unavailable. Encounter time is the union of recorded fight intervals, not action uptime. Existing bounded-history limits and unverified PvP boundaries remain.

## Changes in 0.2.23 — capture quality

- Show capture-quality status and exclusion reasons in the shared desktop, Pages and server combat viewer.
- Preserve decoder/application versions, capture scope, retained-history losses, validation losses, capture failures and observed TCP reassembly losses in exported sessions.
- Preserve recent pre-pull boss HP evidence to distinguish a captured start from joining a fight partway through.
- With the updated server, only sufficiently complete Party boss captures qualify for rankings, class distributions and personal bests. Other recordings remain available for review and personal history.
- Show duplicate-public-upload status and rank eligibility alongside community logs and history.

Older captures and PvP matches lack verified completeness evidence and remain unranked. These checks do not establish authenticity or guarantee every packet was captured. Server duplicate matching is conservative; ambiguous or incomplete captures may remain separate.

## Changes in 0.2.22 — distinct fight identities

- Keep split IDs unique when multiple PvE/PvP fight groups start in the same decoded packet, preserving correct encounter selection in live review.
- Includes the run-boundary functionality introduced in 0.2.21; its evidence and retention limits still apply.

## Changes in 0.2.21 — run boundaries

- Retain run IDs, completion/boundary reasons, map and dungeon IDs inside multi-fight captures; select a run on desktop and Pages.
- Add Finish run without stopping capture, plus automatic completion for configured final-boss NPC IDs with observed deaths and matching dungeon context.
- Separate observed damage against identified players from PvE fights, including mixed open-world captures; unknown actors are not guessed to be PvP opponents.
- Separate confirmed open-world maps from unverified PvE/PvP sources.
- Keep boss death markers that arrive shortly after the final damage; checkpoint changed run boundaries immediately.
- Reuse identified player references across actor resets when character server/name or database identity is available.

Final-boss order and PvP match-end packets remain unverified. No final-boss rule is enabled without supplied NPC IDs. Existing retained-history limits still apply.

## Changes in 0.2.20 — character builds in combat logs

- Recover structured advice from `advice.json` and upgrade existing recovered text entries, restoring the same interactive Gear & Advice panels without recalculating.
- Click friendly characters and identified PvP opponents to view saved official gear/build profiles in desktop and Pages.
- Show equipment, skill/stigma levels, available item/Daevanion details and profile JSON export.
- Preserve upload/fetch timestamps and pending/partial/unavailable states; historical snapshots are never silently replaced with current gear.
- Add an explicit current-profile preview for local desktop logs. It does not modify historical logs.

Official identity must resolve uniquely. Profiles reflect fetch time, not guaranteed encounter-time equipment; older logs are not backfilled with today's gear.

## Changes in 0.2.19 — PvP tracking

- Add explicit battleground, arena, Abyss, rift, open-world and other PvP categories.
- Use Self/Party scope for PvP and exclude known NPCs/unidentified opponents from session grouping. Clear session when changing between PvE and PvP.
- Separate PvE/PvP community reports and Pages leaderboards, with DPS/HPS/damage-taken rate filters and personal records.
- Preserve identified opponent classes in logs and reuse supported timeline, event, healing, damage-taken and death views.

PvP mode is manually selected. Match outcomes, objectives, kill credit and automatic mode detection are unavailable. Additional PvP captures are needed to confirm coverage. The updated share server supplies the new report metrics; the dashboard and server administration are documented only in the server repository.

## Changes in 0.2.18 — checkpoint 3A

- Save live sessions atomically every 15 seconds and on Stop. Interrupted sessions remain under Combat Logs as unfinished checkpoints for review/export; new captures start independently.
- Retain explicit incoming healing recipients across party filters without letting regeneration join encounters or bypass manual splits.
- Protect export against cyclic pet-owner references.
- Open normalized recorded movement directly in Raid Planner from desktop and Pages as a new local plan.
- Move developer, author and license information to the end of the client README.

Live movement coordinates, new cast/buff/resource protocol coverage and trusted creature metadata refresh remain pending in `docs/COMBAT_ROADMAP.md`. Checkpoints retain the selected scope and existing history limits; up to 15 seconds plus save time can be lost on forced termination.

## Changes in 0.2.17 — community review and plan ownership

- Filter community and recent local logs by encounter category; record game build, difficulty and region for comparisons.
- Show separate class DPS distributions and parse counts, public server/region/community rankings, and personal record history. Unknown metadata remains unranked.
- Compare multiple runs with explicit same-class player and encounter selection.
- Update published raid plans in place using locally saved ownership credentials; export/import private ownership backups and detect revision conflicts.
- Show imported point budgets correctly and let users enter actual skill, stigma and PvE Daevanion totals, including unused points. Remove the invented extra stigma point.
- Save completed optimizer/advice results across restarts, with export/import and recovery of existing older files.
- Persist edited point budgets per character and update anonymous community highest-observed resources after optimization.
- Keep player guides in this repository and hosting/administration guidance in the server repository.

## Changes in 0.2.16 — combat review iteration 1

- Show automatic character detection with server and changing combat entity ID; keep an optional name override.
- Add Split now, an Automatic splits toggle, and Hide overlay controls.
- Save full party sessions on Stop/normal Quit and show Recent full sessions in Combat Logs.
- Share a Summary/Damage Done/Damage Taken/Healing viewer across desktop, Pages and server: Table/Timeline/Events, graph/timeline visibility, actor/server labels, enemy encounters, class colors, known pet ownership and basic comparisons.
- Retain explicit death markers, HP samples and supported healing recipients. Timeline markers represent effects; missing data is labeled unavailable.
- Keep every Pages banner/navigation menu consistent and open public logs within Pages.
- Play verified positions from imported logs and export a raid plan. Live movement decoding, community ranks/personal records, editable published plans and creature-mapping updates remain in later iterations: `docs/COMBAT_ROADMAP.md`.

Existing logs remain readable.

## Changes in 0.2.15

- Retain live combat history independently of the protocol engine's idle and zone resets. Nearby pulls within a configurable gap (default 10 seconds) form one combat segment. Choose Latest combat, an earlier combat, or Whole session; history remains through Stop/Start until Clear session or application exit. Export/upload preserves all retained combat segments, rather than only the currently selected enemy. History is bounded to 400,000 decoded records and 200 displayed/exported segments.
- Default to Self + Party filtering, with explicit Self only and All observed players options. Party membership comes from decoded rosters, not merely proximity. If identity is unavailable, preserve the captured records and display a warning rather than treat strangers as party members.
- Bind an explicitly entered character name to a unique observed identity, case-insensitively, and remember the input locally. This resolves the attached capture's `spirited` actor without guessing from highest damage.
- Read NPC spawn and HP metadata inside compressed packets and merge partial updates so known creature database IDs/names are not erased by a later partial record. Unknown types retain their entity ID instead of a guessed creature name.
- Separate Players and Enemies in Live Meter; select an enemy to see per-player damage against it. Keep the selected player stable as damage ranks change.
- Populate Accuracy with decoded crit, back/front, double, perfect, multi and parry rates. Populate Defense with incoming damage, hits, parries and attacker breakdowns. Accept NPC attack skill IDs directed at verified players. Hit chance, dodge and mitigation percentages remain unavailable when attempted attacks or pre-mitigation values are absent.
- Reuse loaded skill-image nodes during polling and use a fixed-size fallback when an icon is unavailable. Unchanged snapshots no longer rebuild the meter graph.
- Automatically save opted-in TCP diagnostics to a ZIP when capture stops, including capture errors, before another Start replaces the buffer and on normal Quit. Show the last saved file path and download link; repeated Stop calls reuse the saved archive. Earlier versions kept each recording in memory until Export, so recordings replaced by another Start cannot be recovered from that buffer.

Enter your character name in Live Meter before Start if you attach after login or a zone load. Stop and export before Clear session or quitting if you want to retain a file. The latest attached solo sample confirms self filtering and incoming NPC damage; a separate party sample is still needed to confirm roster decoding for that run.

## Changes in 0.2.14

- Choose Public, Unlisted or Private next to **Publish plan** in the website and desktop Raid Planner. Public plans appear in Browse plans; unlisted plans are accessible by link; private plans require the secret link. The choice is saved with each local plan. Publishing creates a new shared copy; existing links retain their original visibility.
- Connect desktop plan publishing and browsing to the share server configured in Settings, including its upload key.
- Replace Live Meter's separate Start/Stop controls with one button: yellow Start, red Stop while running.
- Make TCP diagnostics prominent, display the number of recorded payloads, and keep export results visible during polling. Export offers a direct ZIP download as well as the saved file path.
- Exclude Ethernet padding from TCP payloads so padding on ACK packets cannot advance reassembly or corrupt framed messages. Resume game-flow detection after an idle/disconnected socket, including a FIN/RST in the opposite direction. A stopped user capture produced 24 combat events in offline analysis after excluding its padding; live game capture still needs confirmation with this release.


## Changes in 0.2.13

- Close the desktop's dedicated Chromium profile even when its launcher handed the window to an existing browser process. Explicit Quit/update exits the packaged process after server/capture cleanup so solver exit hooks cannot block the installer. Update helper logs now record readiness immediately.
- Keep the two most recent update packages, including the staged installer; retain helper scripts and logs for troubleshooting.
- Disable and uncheck the Npcap install task when its Windows service already exists, and skip launching its installer if detected at the final install step.
- Remove color-key hit-test transparency from the overlay. The compact dark host uses window alpha, so tabs, dragging and the opacity slider remain interactive.
- Add optional bounded TCP diagnostic recording before game-port selection and an **Export capture diagnostics** button. ZIPs are saved under the data folder's `diagnostics` directory. Nothing is uploaded automatically. Use this to investigate TCP packets arriving without recognized combat events.

To collect a packet sample: in Live Meter enable **Record TCP payloads for diagnostics** before Start, fight briefly, press Stop, then **Export capture diagnostics**. The newest 4 MiB / 4096 records are retained. Raw payloads may include names, IP addresses and other captured traffic; review before attaching. Existing application logs do not contain TCP payloads.

## Changes in 0.2.12

- Live Capture monitors all available adapters in Auto mode and detects the game port from combat traffic. Adapter names and packet/event counters explain whether traffic is reaching the decoder. A fixed port can still be selected by turning off detection.
- Custom decoders are imported from a trusted `.py` file. Combat variant IDs now map to base skill icons, with graceful display when an asset is unavailable.
- The overlay keeps its tabs and opacity controls stable, fits its content without scrollbars, clears the native Windows host background and hides its taskbar entry. It follows the AION 2 executable specifically and preserves your dragged position. Opening it again reuses the existing overlay.
- Stop cancels capture and replay; Quit closes the app and overlay. Windows updates acknowledge the detached helper before closing, wait for the app to exit, and verify downloaded installer size/digest when provided. Helper failure details are saved under the data folder's `updates` directory.
- Skills hotbar and Macro & rotation now share named skills, icons and key bindings. Charged skills stay manual in both macro layouts; estimates assume you hold their own key to charge. The optimizer spends remaining skill points on reachable legal levels, including utility skills.
- Optimized character allocations and rotation are submitted anonymously to the configured server. It recomputes DPS against the current Planner and stored preset using the same level-45 median gear and budgets (203 skill / 30 stigma / 360 Daevanion), stores only improvements, and discards other submissions. Character names, loadout paths, gear and claimed scores are excluded. New launches refresh class presets while retaining an offline cache.
- The desktop opens maximized with roomier content, uses **Aion 2 Calc** branding and prompts for available updates on launch. Windows Npcap setup is selected by default.

Validation includes unit/integration tests and packaged startup checks in CI. Actual game capture and visual transparency still need confirmation on a machine running AION 2; this development environment could not render a minimal WebView2 test window.

## Download

| Your computer | File |
|---|---|
| **Windows** (recommended) | `aion2calc-setup-<version>.exe`: run it, then start **Aion 2 Calc** from the Start menu |
| Windows, no install | `aion2calc-<version>-windows-portable.zip`: unzip anywhere, run `aion2calc.exe` |
| macOS | `aion2calc-<version>-macos.zip`: unzip and open `aion2calc.app` (see below the first time) |
| Linux | `aion2calc-<version>-linux.tar.gz`: unpack, run `aion2calc/aion2calc` |

## Live Meter capture setup

The built-in A2Tools Live Meter captures the game's network traffic and needs the operating
system's packet-capture support. On Windows, the installer offers a preselected **Download and
install Npcap for Live Capture** choice. Selecting it fetches the newest official Npcap installer
from `npcap.com`; select **WinPcap API-compatible Mode** during Npcap setup. The Live Meter also
asks before downloading Npcap if it is still missing.

macOS already includes its packet-capture framework. Linux uses the distribution's `libpcap`
package; install it with your package manager and grant the account permission to capture packets
before using Live Capture. The desktop app explains the missing capture prerequisite instead of
silently attempting a privileged installation.

The compact overlay is a single transparent, always-on-top window. It follows the Aion 2 game
window when it is running, closes with aion2calc, and its opacity slider no longer moves the overlay.

The app opens in its own window (Edge or Chrome app mode, or your browser) and follows your system's
light or dark mode. It needs no Python and no command line. Your data stays on your computer, in
`%LOCALAPPDATA%\aion2calc` on Windows (`~/.aion2calc` on macOS and Linux). Updating or uninstalling
the app keeps it.

The builds are not code-signed, so the first launch may need one extra click. Windows SmartScreen
("Windows protected your PC"): choose **More info → Run anyway**. macOS ("cannot be opened"): open
**System Settings → Privacy & Security** and choose **Open Anyway** next to the aion2calc message.

[Code signing policy](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/code-signing.md). Installing and updating:
[docs/install.md](https://github.com/sam-t-anderson/Aion-2-tools/blob/main/docs/install.md).
