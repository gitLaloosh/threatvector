# Sites guide: the Drifter after a C5/C6 site, and today's capital escalations

**Status:** **BUILT 2026-12-27** (build queue 133, v2026.12.27.1). Where it differs from the sections below: section 0 (agreed at the build review), and
- a fit whose capacitor runs dry without needing it says "capacitor runs dry, which doesn't stop you" (the mockup's "capacitor lowest 0%" read as a fault);
- the Triggers block's heading is "Capital escalation, for each kind of capital" on a combat site;
- the info text keeps its first sentence; [Triggers] says "Each wave's ships and triggers come from players", and the source line under a site adds "the Drifter and what a capital brings from CCP's patch notes";
- from the fresh review: the Triggers block names the ammo the answer is worked out with, as a wave does; the page asks whether its kept copy of `data/wh-sites.json` is
  current (`cache: 'no-cache'`), so a new page never shows an old list; the generator takes four damage types without a missile only on a ship with a shield.

Before the build: PLAN READY 2026-12-27, **queued as 133**: every question answered (section 2), the mockup approved ([stated] 2026-12-27 "looks good"; he didn't say what his own fit showed, so hand test step 1 still checks the Drifter's answer against his boss fight). check_plan_sources 0 problems (research session, main 792d0ef, v2026.12.22.1, served page 735,028 of 800,000 bytes). Backlog: `dscan-backlog-15`. Research note: `claude/roadmap/sites-drifter-research.md`. Mockup: `sites_drifter_mockup.html` (sent in the chat; the build makes it again with `patch.py` from main 792d0ef and puts it in the repo's `Claude outputs/`), scripts `claude/roadmap/sites-drifter-mockup/`.
Continues repo `roadmap/combat-sites-plan.md` (106), `combat-sites-d2-plan.md` (116), and the Project doc `claude/roadmap/combat-sites-d3-plan.md` (121, 122).

## 0. The build review (2026-12-27, the owner: "yes" to both) — where a later section differs, this one is right
- **R1 How many Avengers, combat sites:** CCP's own Citadel notes give them: 3 in each wave in C5, 4 in C6, up to three waves, one for a dreadnought, one for a carrier, one for a force auxiliary. CCP's 2024 "once per site rather than for each capital ship group" is written for data and relic sites only. So combat sites say "3× Upgraded Avenger for each kind of capital you bring (dreadnought, carrier, force auxiliary)", without "as players report"; data and relic sites keep "once per site", also without it. That combat sites still do this today is UNVERIFIED (hand test step 5).
- **R2 A dry capacitor (D6)** counts guns, hardeners and repairers only, as D6 says. The mockup's `patch.py` counted any module that uses capacitor, so one web on a passive missile ship read "your capacitor runs dry at 1:10".
- **R3** Unsecured Frontier Receiver (section 15) is left out: CCP's own note wasn't found.

## 1. The request
- [stated] 2026-12-26: "why doesn't the tool show the drifters that can be spawned in the combat sites?"
- The brief, 2026-12-26: (1) the Drifter as an optional last step on the C5/C6 sites that have one: what spawns it, which of the two you get, what it does to you; (2) the Drifter in the fit check, "with its own answer, separate from whether the fit holds the site"; (3) the two outdated lines fixed. "Ask me about a mockup before you finish the plan. Don't queue it without my OK."
- [stated] 2026-12-20, on Core Garrison: "i only turn off one of the reppers while fighting the boss you spawn from attacking the comms relay or whatever. the reason being his neut pressure. i can tank his dps but i can't leave both running and handle the neuts." (repo `roadmap/combat-sites-d2-plan.md`, Q7)

## 2. The owner's answers (2026-12-26, multiple choice)
1. The Core Garrison boss is this Drifter: "Yes, that's it".
2. Mockup: "Yes, takes my own fit (Recommended)".
3. The live bug (section 4): "Together with the Drifter".
4. The relay in data or relic sites: "Never seen it, combat sites only (Recommended)".
5. Which Drifter: "Decided by the ship you pick (Recommended)": the Recon, or the Response when the ship is itself a capital.
6. The old escalation waves: "Avengers with counts, marked as reported (Recommended)".

Told to him as assumed unless he objects: a full tank and capacitor at the start (D5); a dry capacitor means "doesn't hold" for a fit that needs it (D6).

## 3. What the sources say

### 3.1 The Drifter
- **What spawns it:** a Decloaked Transmission Relay appears when the site is finished. Attacking it brings one Drifter battleship. It is optional.
- **Which one:** the Response if the site is escalated when the relay is attacked, else the Recon (CCP, 2025-01-16.1).
- **Escalated** (combat sites): a capital within 100 km of the warp-in point before the second wave spawns. From then on it ends if no capital is within range. A beacon shows while it lasts. A Rorqual doesn't count (2024-12-03.1).
- **It no longer leaves right after spawning, and stays when the site despawns** (2025-02-06.1). It spawns at the structure (2025). It varies its targets, not logistics first (2025-09-09.1).
- **The Recon's cut, 2026-03-18.1,** is in the numbers used here. pyfa's data before and after: shield 400,000 to 270,000, armor 600,000 to 400,000, hull 75,000 to 50,000.

| | Recon (86498) | Response (37473) |
|---|---|---|
| Shield / armor / hull | 270,000 / 400,000 / 50,000 | 800,000 / 1,200,000 / 150,000 |
| HP against even damage | 1.15 M | 3.44 M |
| DPS, a quarter of each type, all from its guns | 1,067 | 1,600 |
| Neut | 100 GJ/s | 200 GJ/s |
| Web / warp scramble | 50% / strength 20 | 60% / strength 20 |
| Reach of all three, orbit | 100 km, 40 km | 100 km, 40 km |
| Points to hold it | 4 | 4 |
| Weakest to | EM (armor has no EM resist) | EM |

**Once it's there you can't warp off:** strength 20 out to 100 km, and it switches an MWD off.

### 3.2 The research note's UNVERIFIED list
| Was open | Now |
|---|---|
| CCP's wording, 22.02 and March 2026 | Read on CCP's own pages |
| Which combat sites have it | CCP writes "C5/C6 combat sites" in general (2025-02-06.1), and Core Stronghold was a defect fix. All 8 |
| Data and relic sites | He has never seen it there: combat sites only. CCP's rule for them (2024-11-28.1) names only Upgraded Avengers. One wiki page says the relay comes there, another says anomalies only |
| What makes the relay appear | Settled by wording: "when the last wave is dead" is true under both of the wiki's versions |
| Orbit, 10 or 40 km | CCP's data: 40 km for both. The 10 km is the wiki's, for the Response only. Hand test |
| Core Garrison's boss | "Yes, that's it" |
| It runs at 20% armor | Wiki only. One "players report" sentence, no number, no timing |

### 3.3 Capitals: the guide is further out of date than the item says
The table's "6× Sleepless Guardian, then 8×" (C6: Wardens) on 14 sites was **replaced by CCP on 2016-04-27**: fewer, new ships, the Upgraded Avengers. The wiki's per-site pages never caught up.
- **Combat sites:** the rule in 3.1. Avengers are there only while the site is escalated (2025-09-09.1).
- **Data and relic sites have another rule** (2024-11-28.1): the first time a capital is within 100 km of the warp-in; once per site; they leave when no capital is within 100 km. No second-wave cutoff.
- **How many:** the wiki says 3 per capital in C5, 4 in C6. CCP has a data site going from 3 to 4 (Unsecured Core Backup Array, C6) and "once per site rather than for each capital ship group". So: 3 in C5, 4 in C6, marked as players'.
- **An Upgraded Avenger** (37472): 1,210 DPS, 1.2 M HP, 75 GJ/s neut, 50% web, scramble strength 15.
- **Strange Energy Readings** can escalate since 2024-12-03.1. Forgotten Core Information Pen has no escalation in our table and nothing found says either way: it stays without one.

### 3.4 His boss against the numbers
A made-up Paladin (2 Core X-Type Large Armor Repairers, Bastion, 3 cap batteries; not his fit) against the Recon, with the faults of section 4 corrected:
- Both repairers: the capacitor runs dry at 5:50 and it dies.
- **One repairer off:** it takes 285 HP/s and repairs 315, armor stays full, capacitor lowest 42%, about 10 minutes.

That is what he described. Against the Response the same ship dies either way (427 HP/s against 315).

## 4. What's wrong in the fit check
Found by running the page's own code on both ships (`claude/roadmap/sites-drifter-proto/drifter_try.py`; made-up fits).
1. **LIVE BUG, on the site today: "turn one repairer off" never works for a real fit.** `ttkLocalReps` (~21650) builds each repairer's entry without `moduleId`, so `npcOneOff` (~40551) finds nothing and returns null. `combat_sites_fit_check.py` passes because its case hands in a made-up repairer with an id. With the id back, three of four made-up Paladins get other verdicts, in 3, 6 and 4 sites. Example, Core Garrison: "Breaks in wave 2 at 5:33" becomes "Holds every wave; about 23 min of shooting. Wave 2: turn one repairer off for the neuts: holds, capacitor lowest 30%." Fix: `moduleId: r.moduleId` in `base`.
2. **Half its damage is dropped.** `npcLands` (~40417) counts EM and thermal as guns, kinetic and explosive as missiles. The Drifter fires all four from its guns and has no missile, so half reads 0. A made-up Rattlesnake "clears" the Recon; it dies at about 7 minutes, sooner once its hardeners stop (5).
3. **The generator can't read either Drifter.** `ship_stats` looks for `energyNeutralizerDuration`; these use `behaviorEnergyNeutralizerDuration` (a KeyError today). `ship_rules` also refuses kinetic or explosive damage without a missile.
4. **Shields.** A shield layer with resists is shot through correctly (`npcFight` works on whichever layer is up). Two gaps: ammo is chosen by armor resists only (`npcPick`), and the recharge isn't counted. The recharge costs little at high DPS (1,600 DPS: 12.0 to 12.4 min on the Recon) and decides it for weak fits: under about 180 DPS (Recon) or 340 (Response) of even damage its shield never breaks.
5. **A dry capacitor** stops repairers only. Guns keep firing and hardeners stay on. Against Sleepers that's a corner; against 100 to 200 GJ/s for ten minutes or more it's the whole fight.
6. **An Upgraded Avenger's own repair** (70 HP/s) is in an attribute the generator doesn't read.

## 5. Decisions
**Where a sentence here differs from the mockup, the mockup's wording is the approved one** (D2, D8, D9: `whCsDrTxt` and `whCsEscTxt` in `patch.py`).
- **D1 Where:** the 8 C5/C6 combat sites. A block after the last wave, and one bullet in How to run it.
- **D2 Site view, one bullet:** "Optional: when the last wave is dead a Decloaked Transmission Relay appears. Attack it and a Drifter Recon Battleship comes: 1,067 DPS, 100 GJ/s of neuts, and you can't warp off. Leave the relay alone and it doesn't. With the site escalated it's the Drifter Response Battleship: 1,600 DPS, 200 GJ/s, three times the HP."
- **D3 Triggers view:** a last block, "Optional: the Drifter", drawn as a wave: a row for each ship with its tags (Scram, Web, Neut) and when it comes, then "Players report it leaves when its armor gets low, unless you hold it: 4 points of warp scramble." Each name opens its details (`npcGoHtml`; the NPC view already reads all four of its effects).
- **D4 Its own answer:** a line of its own under the site's verdict, never part of "Holds every wave", the times or the kill order. **Always shown,** whether or not the fit holds the site alone (changed on the mockup: a lone dreadnought never clears the frigates, so its answer would never have appeared).
  - "Optional, the Drifter: Drifter Recon Battleship: holds with one repairer off for its neuts (armor full) · about 11 min of shooting · capacitor lowest 42%."
  - "…: don't attack the relay: your capacitor runs dry at 1:40." / "…: don't attack the relay: you break at 2:04."
  - "…: you can't kill it: too little damage for its HP and its shield recharge." / "…: you barely hit it at 40 km."
- **D5 It starts against a full tank and a full capacitor.** Info text says so. (Carried over instead, a half-full capacitor takes about two minutes off a losing fight and is a fair picture only for someone who attacks at once.)
- **D6 The capacitor decides:** dry before it's dead means "doesn't hold" if the fit has guns, hardeners or repairers that use capacitor. A fit that needs none fights on. The Drifter only; the Sleeper waves keep today's rule.
- **D7 Which one:** answer 5. A capital is told by the hull's group (dreadnought, lancer dreadnought, carrier, supercarrier, force auxiliary, titan), not the Rorqual.
- **D8 Capitals, combat sites:** "Leave capitals home unless you want more. One within 100 km of the warp-in before wave 2 spawns escalates the site: 3× Upgraded Avenger (as players report), and the bigger Drifter at the end if it's still escalated when you attack the relay. After wave 2 spawns, moving every capital out of range ends it."
- **D9 Capitals, data and relic sites:** "Leave capitals home unless you want more: the first time one is within 100 km of the warp-in, 3× Upgraded Avenger come (as players report), once. They leave when no capital is within 100 km."
- **D10** One "Capital escalation" block in place of "1st" and "2nd". Strange Energy Readings gets one and its note goes.
- **D11 No timing:** no "at N% armor", no "after N seconds" ([stated] 2026-12-20 "be careful about putting any complex timing into a plan").

## 6. Where in the code (main 792d0ef)
- **`tools/wh_sites.txt`:** `E:` takes one wave (14 lines change, one is added); a new `D: 1 Drifter Recon Battleship | 1 Drifter Response Battleship` on the 8 combat sites; the credit line says the escalations are CCP's rule and players' counts.
- **`tools/gen_wh_sites.py`:** the parser's `E:` and `D:`; `ship_stats` reads the second neut attribute, the repair a second, and the shield recharge (new field `rech`, seconds, only where there is a shield); `ship_rules` allows four damage types from guns when there's no missile. Site field `dr`. Still `v: 1`: the older page ignores `dr` and draws one escalation; the new page draws no Drifter from an older file.
- **`data/wh-sites.json`:** 31,596 bytes now, about 32,600 after (the mockup's), limit 40,000.
- **The core:** `npcLands` (no missile: all four types are guns; no Sleeper changes), `npcFight` (the recharge in slices of the shield, still event by event), `npcPick` (weighs shield and armor when there is a shield), `ttkLocalReps` (`moduleId`), a small `npcDrifter(you, s)` that runs one wave from full through `npcRunWave` and applies D6. All written and tried in the mockup's `patch.py`, as edits in place.
- **The guide:** `whCsHowHtml` ~40269, `whCsTrigHtml` ~40302, `whCsSumHtml` ~40250 ("plus 2 capital escalations"), `whCsLisHtml` ~40259 (Drifter and Avenger names as links), `whCsYouHtml` ~40238.

## 7. UI rules it touches
- Tags `.wh-sc`, block `.wh-cs-w`, rows `.wh-cs-ol`, the answer `.wh-cs-p` / `.wh-cs-yw`: all the page's own. 44 px names on a phone, no sideways scroll at 390 px, colour tokens only, no button in a button.
- Checked on the mockup at 1440 and 390 px: no sideways scroll, 44 px, no page errors, both names open their details; `check_ui_rules`, `check_card_names` 0 problems, `check_subtext` clean.
- **The build must not carry over:** the inline data, the made-up My Fits, and two template parts `check_html_sinks` doesn't know (`whCsDrBlockHtml`).
- `check_pii` ran without the names list (the mockup adds only CCP names and made-up fits); the build runs it with the list.
- Drawing cost: one more wave worked out per fit and site, no timer. Intel example: no change. No conflicts found.

## 8. Long lists
None made longer: a site gets one block and two rows, and loses one escalation block.

## 9. Reuse, don't add
| Piece | The page's own | New |
|---|---|---|
| The Drifter's block and rows | `whCsTagsHtml`, `npcGoHtml` | `whCsDrBlockHtml`, `whCsDrRowHtml`: two alternatives, not a wave (no kill order, no sum) |
| The fight | `npcRunWave`, `npcAmmo`, `npcOneOff` | `npcDrifter`: full start and D6 |
| Its answer | `whFcLowTxt`, `whFcCapPct`, `ttkClock`, `npcLinkHtml` | `whFcDrShip`, `whFcDrRun`, `whFcDrTxt`, `whFcDrHtml`: which one, its result kept, its sentences, its line |
| The two bullets | `whCsNum`, `whCsK` | `whCsDrTxt`, `whCsEscTxt` |
| CSS | `.wh-cs-w`, `.wh-cs-wh`, `.wh-cs-ol`, `.wh-cs-yw`, `.wh-cs-p`, `.wh-note`, `.wh-sc` | none |

## 10. Info text it touches
- `CARD_INFO["whmap#sites"]`: [Your DPS or your fit] gains "The Drifter is worked out on its own, from a full tank and capacitor."; [Triggers] gains that escalation counts are players'. The cap is 210 words; the mockup's text is under it (its first sentence got shorter).
- METHODOLOGY.md ("The Sites guide's fit check") and DEVIATIONS.md section 3: D5, D6, the shield recharge.
- `IT_EX_NOTES`: none.

## 11. Checks
Extend `combat_sites_check.py` and `combat_sites_fit_check.py`, numbers worked out in Python from CCP's data:
1. **"One repairer off" through a real estimate** (an EFT fit with two repairers, not a made-up entry). This is what the live bug got past.
2. What lands from each Drifter equals the port's turret formula on all four types; every Sleeper's result is unchanged.
3. Time to kill with the recharge against a 0.02-second step simulation (the mockup's: within 0.1% at six damage levels on both ships, `shield.py`); a fit too weak says it can't kill it.
4. The site's verdict, times and order are the same with and without the Drifter.
5. Dry capacitor: a laser fit doesn't hold; a missile fit with no active tank fights on.
6. The Recon for a subcapital, the Response for a dreadnought, the Recon for a Rorqual.
7. One escalation block on 15 sites; combat and data/relic wording; the Drifter on the 8 combat sites and no others; names open their details.
8. An older data file: no Drifter, no error.
- **Mutants:** `moduleId` dropped; kinetic and explosive dropped; the recharge left out; the capacitor carried in; a dry capacitor ignored; the Drifter counted in the site's verdict.
- `gen_wh_sites.py --self-test`: a `D:` line on a C4 site, with one ship, or on a gas site.

## 12. Carrying cost
- Check minutes: about 1 to 2 more in a full run (ESTIMATE). Served page: about +1.3 KB (the mockup's gzipped growth without its data, 1,287 bytes; 735,028 now). Data file: about +1 KB beside it.
- CLAUDE.md: none. LESSONS_LEARNED.md: one, "a check that hands in a made-up entry doesn't show that the real one has the field". `tools/README.md`: none.
- Later features: a new NPC in the data file with a shield needs `rech`.

## 13. Stored data
None. CCP's licence: 2.1, as in 106; no new request, nothing about other players.

## 14. Hand test
In Command Prompt, starting in your threatvector folder (the build session puts in the real branch name):
```
git fetch origin
tools\handtest\handtest.cmd 133-sites-drifter
```
1. Wormholes, **Sites**, C5, **Core Garrison**, the ship you run it in. Is the site's answer what you see in game? Is the Drifter's ("one repairer off")?
2. **Triggers**: the Drifter's block after wave 4. Press both names.
3. C6, **Strange Energy Readings** and a data site: does the capital line read right?
4. In game, the next time: its distance once it settles (40 km?); did the neut land every 10 seconds; did it try to leave, and when; is there a relay in a data or relic site.
5. If you ever bring a capital: how many Upgraded Avengers came, and in which class.

Back to main:
```
tools\handtest\handtest.cmd main
```

## 15. Left out
- Its loot (the wiki has one figure, for the Response only, from before CCP's 2025 and 2026 changes).
- Upgraded Avengers against your fit, as in 116.
- Several Drifters at once, or one roaming the system.
- **Seen on the way, not in this item:** CCP changed Unsecured Frontier Receiver (C3) so that wave 3's battleship must be destroyed, not just attacked, to bring wave 4. The table's note says the opposite. A one-line fix once the patch note's date is found; it can ride along.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| Escalation, de-escalation, the 100 km, the beacon, which Drifter (2025-01-16.1); Core Stronghold, Strange Energy Readings, The Mirror, Rorquals, the Recon's neuts (2024-12-03.1); data and relic rule (2024-11-28.1); Core Backup Array 3 to 4 (2024-12-05.1); no early warp-off, no despawn (2025-02-06.1) | CCP's patch notes 22.02, https://www.eveonline.com/news/view/patch-notes-version-22-02, the page itself through the fetch tool | 2026-12-26 | verified |
| The Recon's EHP cut (2026-03-18.1) | CCP's patch notes 23.02, https://www.eveonline.com/news/view/patch-notes-version-23-02; the numbers before and after in pyfa's data, commits 33befba7 and 3eef48e4 | 2026-12-26 | verified |
| Varied targets; Avengers only while escalated (2025-09-09.1) | CCP's patch notes 23.01, https://www.eveonline.com/news/view/patch-notes-version-23-01 | 2026-12-26 | verified |
| The old escalation spawns replaced (2016-04-27) | CCP's patch notes for Citadel, https://www.eveonline.com/news/view/patch-notes-for-eve-online-citadel (search extract of CCP's page) | 2026-12-26 | verified (the extract); the build opens the page |
| It spawns at the structure | CCP's patch note feed, https://www.eveonline.com/rss/patch-notes (search extract, no date in it) | 2026-12-26 | verified (the extract); not used in the page's text |
| Every number in 3.1 and the Avenger's | CCP's SDE as shipped in pyfa's static data, https://github.com/pyfa-org/Pyfa staticdata/fsd_built, commit 42df9375, read with tools/pyfa_sde.py | 2026-12-26 | verified; the build reads the manifest's commit |
| 3 Avengers a wave in C5, 4 in C6, up to three waves (dreadnought, carrier, force auxiliary); the Drifter leaves "if not pointed" | CCP's patch notes for Citadel, https://www.eveonline.com/news/view/patch-notes-for-eve-online-citadel, the page itself through the fetch tool | 2026-12-27 | the text is of 2016; that combat sites still do it is UNVERIFIED: hand test step 5 |
| Avengers once per site, not for each capital ship group, in data and relic sites (2024-11-28.1) | CCP's patch notes 22.02, https://www.eveonline.com/news/view/patch-notes-version-22-02, the page itself through the fetch tool | 2026-12-27 | verified |
| The relay when the site is finished; one Drifter | EVE University wiki (secondary source), https://wiki.eveuniversity.org/Sleepers; CCP names the relay and the Drifter in 22.02 | 2026-12-26 | the owner's own runs ("Yes, that's it"); UNVERIFIED: hand test step 4 for the rest |
| The relay in data and relic sites | EVE University wiki (secondary source), https://wiki.eveuniversity.org/Sleepers says yes, https://wiki.eveuniversity.org/Arithmos_Tyrannos says anomalies | 2026-12-26 | the owner has never seen it there; UNVERIFIED: hand test step 4 |
| It orbits at 40 km; every neut cycle lands | CCP's data only | 2026-12-26 | UNVERIFIED: hand test step 4 |
| It leaves at low armor unless held | EVE University wiki (secondary source), https://wiki.eveuniversity.org/Arithmos_Tyrannos | 2026-12-26 | UNVERIFIED: hand test step 4 |
| 4 points hold it | CCP's SDE as shipped in pyfa's static data, https://github.com/pyfa-org/Pyfa staticdata/fsd_built, commit 42df9375: `warpScrambleStatus` -3 on both, so it takes more than 3 | 2026-12-26 | verified |
| Unsecured Frontier Receiver's wave 4 | a copy of CCP's notes (secondary source), https://www.tinyminer.com/eve-online-patch-notes.php (search extract) | 2026-12-26 | UNVERIFIED: CCP's own dated patch note |
