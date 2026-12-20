# Combat sites guide, delivery 2: will my fit do it? Plus gas sites

**Status:** BUILT 2026-12-20 as build queue 116, v2026.12.20.2 (branch 116-combat-sites-fit; "Built" below says where the build differs from this plan). Was: PLAN READY 2026-12-20, **queued as 116** (claude/build-queue/116-combat-sites-fit.md; the owner's "yes") (research session, main bed82aa, v2026.12.19.3; CCP data from pyfa's static data at 42df937). check_plan_sources 0 problems, 5 UNVERIFIED (hand test steps 3 and 5). Mockup `combat_sites_fit_mockup.html` (now `Claude outputs/`; its scripts `roadmap/combat-sites-d2-proto/`, README there). Questions answered 2026-12-20 (section 14); Q9 (the Core Garrison boss) left out of this delivery: [stated] 2026-12-20 "i'll look into this and if i find a good source i'll open a new backlog item to add it". Revised 2026-12-20 morning after the owner's own fit (section 15b). Research note: Project `claude/roadmap/combat-sites-d2-research.md`. Delivery 1: `roadmap/combat-sites-plan.md` (built as 106, v2026.12.15.1; its section 13 is this item's outline). **Build review 2026-12-20 (build session, main 8d4819d): section 0, R1–R6; they replace what they name below.**

## Built (2026-12-20, build queue 116, v2026.12.20.2)

As planned with section 0's R1–R6, and these differences:
- **The capacitor port** (`capSimPyfa`, PYFA CORE "cap-sim") takes an options object `o`: `start` (pyfa's `startingCapacity`), `reload` (pyfa's `reload`, R1) and `ends`, which adds `capEnd`, `capAtMs`, `ended` ('empty', 'stable', 'tmax', 'done') and `capLow` (pyfa's `cap_stable_low`, the lowest level the run reached). The verdict's "Capacitor lowest about N%" reads `capLow` (the prototype read each wave's end level, which a refill to the wave's end raises). Verified against pyfa's own `eos/capSim.py` at 3cc02d7: `tools/cap_sim_oracle.py` sets `startingCapacity`, `reload` and `t_max` and rebuilds the end from `saved_changes` and `t`; `regression_suite/compare_cap_sim.mjs` adds five made-up cases a golden fit: 2,416 simulations, 1,510 with the new settings, 0 mismatches (mutants: the starting level ignored 991 mismatches, reload ignored 413).
- **`ttkLayerRun`** is the time to kill's own layer steps with a start HP and an end time; `ttkLayerEnd` calls it (one copy, the suite unchanged). The prototype's `npcLayerRun` is not built.
- **`bestWho`** entries are `{tid, grp, turret, noCharge}` (`noCharge`: an Active copy with no charge loaded, from the High-slot pairing), nosferatu `{grp: 'nos'}`, injectors `{grp: 'injector'}`. `ammoEstimates` entries gain `typeId`, `capNeedBonus` and `weaponIds` (the weapons the guess is for), so R5 multiplies only those guns' drains. Armour and hull `localReps` carry `moduleId` (shield already did), for D11's repairer.
- **D8** is data: the table's `U: 1` line (waves reported after the listed ones, their ships not reported) writes `unk` into the site, and the verdict says "Wave 2: ships not reported." from it; no site name in the code.
- **Gas guards' timing and the Gas row** as D6; gas sites' notes: Sizable "the same guards as Ordinary Perimeter Reservoir (possible copy on the wiki)"; the Core pair "also found in Shattered systems (not listed here)".
- **The picker** has no `aria-expanded` (the page's other `ctxMenuOpen` openers have none); its 44 px on a phone is at the guide's own width (699 px), not the map switcher's 599.
- **MYSHIP-02** and FIT-01..03 name the guide in ERROR_CODES' "where" (the same errors, a new place); ERRORS.md regenerated.
- **Numbers re-run on the built page** (made-up fits, All V, raw; neuts stopping at their kills, R1): Vexor (2 MAR, AB, 531 DPS): Perimeter Ambush Point breaks in wave 3 at 2:04, capacitor dry in wave 2; Fortification Frontier Stronghold breaks in wave 2; Frontier Barracks, Vast and Vital break in wave 1. Gila (passive, 762): Perimeter Ambush Point and Vast hold; Fortification Frontier Stronghold breaks in wave 3 at 1:50; Frontier Barracks breaks in wave 1. Rattlesnake (MWD, 1,207): every C1–C4 site holds; Vital Core Reservoir breaks in wave 1 at 1:50; Core Garrison and Core Stronghold break in wave 2. A made-up Paladin with crystals only in cargo (no Bastion; 1,255 raw with Conflagration L): Perimeter Ambush Point, Fortification Frontier Stronghold and Vast hold; Core Garrison breaks in wave 2. The owner's own fit is his to try (hand test step 2).
- **Checks:** `tools/page_checks/combat_sites_fit_check.py` (the 14 cases of section 11, 14 page mutants and a data-file mutant; SLOW 900 s); `combat_sites_check.py` counts each class's gas sites; `gen_wh_sites.py --self-test` refuses 19 bad tables. LESSON #207.

## 0. Build review (2026-12-20, build session, main 8d4819d)

Checked at the review: check_plan_sources 0 problems (the same 5 UNVERIFIED rows); pyfa's `startingCapacity` / `saved_changes` at the pinned 3cc02d7 (eos/capSim.py lines 24, 157–160, 305); the Sleeper facts in CCP's data at 3cc02d7 (33 types, no shields, every neut 10,000 ms and inside its optimal, Outguard/Safeguard/Guardian armour thermal 0.2 against 0.25); the wiki's group ranges and the pages of Vast, Vital, Bountiful and Barren against `ext.py`'s table (all match). Every page function the plan names is on main, about 2 lines lower. Served copy 717,600 bytes.

- **R1 Neuts stop at their Sleeper's death** ([stated] "Stop at its death (Recommended)"). Found: the page's `capSimPyfa` runs with pyfa's `reload` off (`const reload = false`), and pyfa then zeroes every non-injector's clip (`if not self.reload and not isInjector: clipSize = 0`), so section 4.3's neut clips ran all wave in the prototype (section 15b's numbers too). The build gives `capSimPyfa` pyfa's own `reload` setting as an option (default off: every current call unchanged; the fit's own drains have clip 0 and nosferatu gains clip 0, so only the Sleeper neuts change) beside 4.3's `start` and end level, and passes each neut with `disableStagger` true (with a clip and a reload time longer than the wave, pyfa's stagger would push a second identical neut past the wave). Verified as 4.3 says, plus cases with `reload` on. Neut waves get kinder than the prototype's; the numbers in sections 15 and 15b move.
- **R2 The capacitor after a wave with no neuts** ([stated] 2026-12-20 "i mean, the player could always wait to kill the final rat in a wave and let their capacitor replenish a bit too. i'd keep the prototype's refill for now."): a simulation that stops early because the capacitor is stable is refilled with nothing running to the wave's end, as the prototype does.
- **R3 `CARD_INFO["whmap#sites"]`** ([stated] "My trimmed text (Recommended)"): section 8's text counts 239 words against the 210 cap. Lines 1–3 as section 8; line 4 "[Your DPS or your fit] Your DPS is kept in this browser per class; its clear time counts shooting only. A My Fit or a pasted fit (not saved) fights each wave in kill order: their damage drops as each Sleeper dies, shield and armor start full each wave and the capacitor carries over. Smartbombs and your propulsion module aren’t counted on it. Guns with no charge use the best cargo ammo. Raw damage both ways."; line 5 "[Gas sites] Empty on landing; players report guards about 15–20 minutes after the site is first warped to." 210 words (the one-repairer-off and drones sentences are on the page's own verdict and note lines).
- **R4 `CARD_INFO.whmap`** ([stated] "Raise the cap to 527 (Recommended)"): at 526 of 526 today; "gas" makes 527; `INFO_ALL_MAX_BY_KEY['whmap']` 527, set from the final count.
- **R5 The guessed crystal's capacitor modifier** ([stated] "Yes, add the id (Recommended)"): `ammoEstimates` entries gain the charge's type id (`ammoContribution` is keyed by it; no card's numbers change); the guide multiplies the unloaded turrets' drains (`bestWho`) by the charge's `capNeedBonus` (attr 317, pyfa's ammoInfluenceCapNeed, as the loaded-charge path `chargeCapNeedMultSumByWeaponId`).
- **R6 The Fit Analyzer's own gap** ([stated] "Yes, log it (Recommended)"): logged as a bug in the project memory backlog (dscan-backlog-14), not built here.
- Also in the build: one result per fit, site and class (the prototype works the site out again for every wave line in Triggers); the hand test starts with `tools\handtest\handtest.cmd 116-combat-sites-fit` (claude/sessions/build.md).

## 1. What the owner asked for, and his answers

[stated] 2026-12-12 "any chance we could let users pick or provide a fit to find out if it will be sufficient for the site or is that too complex?" Answers 2026-12-12 (all "(Recommended)"): "Second delivery", "My Fits + paste" (a pasted EFT fit used, not saved), "Keep it for no-fit use" (Your DPS stays), "Raw damage + a note", fit-check mockup "Yes, when it's planned".

[stated] 2026-12-20 "can you plan delivery 2?" Answers 2026-12-20 (multiple choice, all "(Recommended)"):
- E1 [stated] "Picker in Your DPS (Recommended)": the Site view's Your DPS box picks Your DPS or a fit; with a fit, a verdict line there and one line per wave in the Triggers view's wave headings.
- E2 [stated] "Kill order (Recommended)": a wave's damage on you drops as each Sleeper dies; their repairs slow your kills.
- E3 [stated] "HP full, cap carries (Recommended)": shield and armour start full each wave; the capacitor carries over.
- E4 [stated] "Your ship in use (Recommended)": the picker opens on the My Fit in use, Your DPS if there is none.
- E5 [stated] "Count them + a line (Recommended)": drones count in your damage, with a line that Sleepers shoot drones.
- E6 [stated] "Yes, any NPC's stats (Recommended)": the code takes any NPC's stats (the NPC database item, in the backlog, can reuse it); Sleepers only in this delivery.
- E7 [stated] "Every cycle (Recommended)": every Sleeper neut cycle lands (their 80–100% chance per cycle is not averaged).
- E8 [stated] "No (Recommended)": no panel review.

[stated] 2026-12-20 (mid-planning) "add gas sites to the tool as well please" → gas sites fold into this delivery (the backlog's "Combat sites guide: gas site guards (later item)", [stated] 2026-12-12 "it's own item later."). Their own questions: section 14.

## 2. Decisions

- **D1 The picker** (E1, E4): the Your DPS box (`.wh-cs-you`) starts with a button in the map switcher's look (`.wh-mapb`: neutral, cyan border when open, ▾), labelled with the fit or "Your DPS". It opens the page's shared menu (`ctxMenuOpen`): "Your DPS (type it)", every My Fit (most recently used first, "in use" on the one in use, a tick on the picked one), "Paste a fit…". The pick lives in memory for the page load (`whCs.fit`); nothing new is stored. Opening the guide picks the fit in use (`myShip.rec`), else Your DPS.
- **D2 Your DPS** (2026-12-12 "Keep it for no-fit use"): picked, the box is today's (the DPS field, per class `tvWhCsDps`, and its line), behind the picker button.
- **D3 Paste** ("My Fits + paste"): "Paste a fit…" opens a text box and "Use this fit" in the box; the fit is worked out with `buildFitFromEft` and used until the page closes or another pick; it is not saved (My Fits unchanged). Its label: "<ship> · <fit name> (pasted)". A paste that fails shows the parser's own coded message (FIT-01/02 …).
- **D4 With a fit, the Site view** shows: "<N> DPS raw"; one verdict sentence; one note line. Verdict, by the first wave that stops you (nothing after it is reported):
  - "Holds every wave; about N min of shooting." / "Breaks in wave N at M:SS." / "Can't finish wave N: the <ship>'s repairs outheal you."
  - then "Capacitor runs dry in wave N at M:SS." or "Capacitor lowest about N%." (left out when it never moves);
  - then, for a fit whose prop module is a microwarpdrive and a scram wave before the stop: "Scrams in waves 2 and 3 switch your MWD off."
  - Note line: "Raw damage both ways: big guns do less to Sleeper frigates than this says." plus, with drones (E5): "Sleepers shoot drones: N of your DPS is drones."
- **D5 The Triggers view** (E1): under each wave's heading, "You: holds (shield untouched) · clears in 1:27", "You: holds (armor down to 40%) · clears in 2:09", "You: breaks at 1:50" (danger colour), "You: can't break the Sleepless Warden's repairs" (danger colour), or "You: not reached (an earlier wave stops you)". Capital escalations get no line (a capital on grid is a choice, delivery 1's "Leave capitals home").
- **D6 Gas sites:** a fourth group "Gas sites" in the class list after Relic sites, in every class of the wiki's group range (Perimeter C1–C4, Frontier C3–C6, Core C5–C6; Q2). A gas site's Site view: a "Gas" row first in the key figures ("C320 × 2,000 · C540 × 24,000", Q4), the summary "One wave of Sleepers guarding the gas…", and its own How to run it: "Empty when you land: players report the guards arriving about 15–20 minutes after the site is first warped to (what starts the timer isn't certain). Harvest and leave before then, or bring a ship for them.", "To fight them: <ship line>.", the neut and web lines, the site's note. The fit check works the same (the guards as wave 1). The list's count says "1 wave" (singular) where a site has one.
- **D7 The pick follows the guide, not the class:** changing class or site keeps the fit; the verdict is worked out again for the site shown (no timers; on each paint).
- **D8 Vast Frontier Reservoir** (Q1 [stated] "Wave 1 only + a line (Recommended)"): the fit check covers wave 1; its How to run it adds "A second wave is reported about 10 minutes after the first; its ships aren't reported." (the site's note), and the verdict says "Wave 2: ships not reported".
- **D9 Pulsed modules** (Q3 [stated] "Leave them out (Recommended)"): smartbombs (group Smart Bomb) and the propulsion module (Propulsion Module: MWD and afterburner) are left out of the capacitor for the site check, said in the note line when the fit has any: "Not counted on the capacitor: 2 smartbombs, your afterburner (you pulse them)." The estimate's `capacitor.simInputs` gains `bestWho`, a list beside `best` naming each drain's module group and type id (built in `capModuleDrains` from `capDrainEntries`, which knows them; not PYFA CORE: `best` itself and every current reader unchanged). The MWD scram line (D4) stays.
- **D10 Cargo ammo** (Q6 [stated] "Highest, named (Recommended)"): section 4.1. The guessed charge's capacitor modifier (the one the estimate already applies to a loaded charge: lasers drew 17 GJ a shot with Conflagration loaded, 14 with none, section 15b) applies to the guide's capacitor when it can be done in the guide alone; if it can only be done in the estimate (every card), the build asks the owner first (section 15b).
- **D11 One repairer off** (Q8 [stated] "Yes (Recommended)"): a wave whose capacitor runs dry is worked out again without one capacitor repairer (its drain from `bestWho`, its rate from `def.layers[…].reps`; the one that costs most capacitor per HP first); if that holds and the capacitor doesn't run dry, the wave's line says "Wave 3: turn one repairer off for the neuts: holds, capacitor lowest 22%." and the verdict counts the wave as held, with that sentence. Only one at a time, only for capacitor repairers (not ASB/AAR with charges), at most one retry a wave. From his Core Garrison practice ([stated] Q7 below).
- **D12 Gas sites as planned** (Q2 [stated] "Every class in range (Recommended)", Q4 [stated] "Show it (Recommended)"); the site list scrolls as today (section 7 (a)). Mockup: [stated] "Looks right" (Q5).

## 3. The data (tools/gen_wh_sites.py, tools/wh_sites.txt, data/wh-sites.json)

### 3.1 New per-ship fields (CCP's SDE through tools/pyfa_sde.py)
- `L`: `[[shieldHP, [em, th, ki, ex] resonance], [armorHP, …], [hullHP, …]]` (any NPC's layers, E6). Sleepers: shield 0; hull resonance 1.0; armour omni for 30 of 33 types; Sleepless Outguard, Safeguard and Guardian thermal 0.2 against 0.25 (research note).
- `na`, `nc`: neut GJ per cycle (`energyNeutralizerAmount`) and cycle ms (`energyNeutralizerDuration`, 10,000 for every Sleeper) for the cap simulation. Every Sleeper neut orbits inside its own optimal (`entityFlyRange` < `energyNeutralizerRangeOptimal`), so all are on you. Their chance per cycle (`energyNeutralizerEntityChance` 0.8–1.0) is not used (E7).
- Kept as they are: `dps`, `dt`, `ehp`, `arm`, `rep`, `rr`, `neut`, `web`, `scr`, `sig`, `v`, `orb`, `rng` (delivery 1's figures use them). The file stays `v: 1`: the page from 106 reads a v1 file with extra fields and ignores them, and ignores kind `g` (its kinds list is a, d, r), so reverting is safe.

### 3.2 Gas sites in the table
- `tools/wh_sites.txt` gains the 9 gas sites (from each site's EVE University wiki page, read 2026-12-20; secondary source, as delivery 1's): kind `g`; the class field takes a range (`1-4`, `3-6`, `5-6`), and the generator writes one JSON entry per class (so the page's per-class list needs no change); a new line `G: Fullerite-C320 2000; Fullerite-C540 24000` (gas type and units, in the page's order).
- The prototype's table (`ext.py`, section `GAS`): Barren, Token, Minor, Ordinary, Sizable (Perimeter, C1–C4); Bountiful (2 waves), Vast (Frontier, C3–C6); Vital, Instrumental (Core, C5–C6). Ordinary and Sizable list the same guards (a note, as delivery 1's copied-page pairs). Vast: the second wave's ships aren't listed on its page (Q1).
- Blue loot from each page ("2,000,000 ISK for Blue Loot"). The wiki's own DPS totals differ from CCP's for some (Barren 82 on the wiki, 72 from CCP's numbers; Vital 2,360 both): the page shows CCP's, as delivery 1.
- `--check` / `--self-test` extended: a `G:` line only on kind g; a class range only on kind g; ranges inside 1–6; every gas site has 1+ waves; file under 40 KB (prototype: 28,531 bytes, 5,137 gzipped, 80 entries).
- Shattered systems: delivery 1 leaves them out; the Core group's "and Shattered systems" is said in the gas site's note, not listed (the guide's classes are C1–C6).

## 4. The core: any NPC against your fit (`npc*`, E6)

Prototype: `combat-sites-d2-proto/fc.js`. An NPC is `{n, dt, L, rep, rr, na, nc, scr}` (the data file's ship). Raw damage both ways: no signature, speed, tracking or explosion (2026-12-12 "Raw damage + a note"). This is the page's own model, not a pyfa number (DEVIATIONS.md section 3 gets a paragraph, as the time to kill has).

### 4.1 You (`npcYou(f, drones)`)
From the fit's estimate (`f.estimate`, with its saved module states, as the matchup board): your damage by type, the sum of `typeDps` over weapons, fighters and (E5) drones; **guns with no charge loaded** (crystals or ammo only in cargo, as EVE's own Fitting-window copy often gives): the Fit Analyzer's cargo guess (`est.ammoEstimates`, totals low to high; its Firepower card shows the range, e.g. "1,698–2,641, 4 from cargo"), the highest one (Q6), spread evenly over the four types (Sleeper armour is near omni, so within about 1%), named in the box ("2,641 DPS raw (Conflagration L from cargo)"). Found by the owner 2026-12-20: without it his Paladin read 150 DPS (two smartbombs and drones; `application.weapons` holds only weapons with a loaded charge); drone DPS kept apart for the note; `ttkDefense(est, Infinity)` (layers, resists, local repairers incl. ASB/AAR clips, passive shield); the cap simulation's inputs `est.capacitor.simInputs` (`best`: the fit's own module drains); your neut resistance (`projectedTarget.resist[PROJ_TARGET_ATTRS.energyWarfareResistance]`, as `capDrainsAt`); MWD = `projectedTarget.variants.propKind === 'mwd'`.

### 4.2 One wave, in kill order (`npcWave`; E2, E3)
- The wave's ships in `whCsOrder` (delivery 1's kill order), each "lo–hi" line at its top (the worst case, as delivery 1).
- Segment by segment: the first ship alive is the target. Kill time = per layer (shield, armour, hull; empty ones skipped) layer HP ÷ (your damage through its resonances − on armour: its own repair + every other living ship's remote repairs). Not above 0: "can't break its repairs" (a wave you can't finish; your tank is judged for the next 10 minutes, `NPC_STUCK_LOOK`).
- During that segment: incoming = the living ships' `dt` summed; neuts = the living ships' (every cycle lands, E7; × your neut resistance).
- Tank: a step function of the page's own `ttkLayerEnd` (`npcLayerRun`: from a layer's current HP to the segment's end, under that segment's damage; repairers on the capacitor until it runs dry; ASB/AAR clips as `ttkAsbState`), carried across segments; a broken layer stays broken (as ttkTrace). The wave's result: hull gone at M:SS, or the lowest layer and its % reached.
- HP full at each wave's start (E3: the pause while the next wave spawns, and your repairers, top you up); the gap between waves isn't simulated.

### 4.3 The capacitor (E3: carried)
- pyfa's own simulator has a starting level (`CapSimulator.startingCapacity`, eos/capSim.py line 24; `run()` starts `cap` from it, lines 157–160) and records the level at each change (`saved_changes`, line 305). **The build adds both to the page's port `capSimPyfa` (PYFA CORE "cap-sim")**: an optional `start` (default the full capacitor: every current call unchanged) and the level at the simulation's end. Verify as the section's own steps (`regression_suite/compare_cap_sim.mjs`, `tools/cap_sim_oracle.py` already sets `startingCapacity`) plus cases with `start` below full; update the manifest with `node tools/check_pyfa_core.mjs --update` and say so in the history doc.
- **One simulation per wave** (revised 2026-12-20): from the level the wave before ended at, your own drains plus each Sleeper's neut as a drain whose clip runs out when that Sleeper dies (pyfa's own clip model: `clipSize` = its cycles until its kill time, `reloadTime` longer than the wave). Your modules keep their own cycle all wave. The first prototype ran one simulation per kill, which restarted every module at each kill and regenerated without drains after the simulation's last event: with more DPS (more, shorter segments) the owner's Paladin did *worse* (Conflagration broke in wave 3, Scorch held). Runs dry: your capacitor repairers stop for the rest of that wave, and the next wave starts empty.
- A fit with no capacitor modules: no cap line.

### 4.4 The site (`npcSite`)
Every wave (not escalations), the capacitor carried; the verdict stops at the first wave that breaks you or that you can't finish (D4).

### 4.5 Cost
Per paint: one cap simulation per wave (at most 4 a site; the cap sim's own stability exit keeps them short) and at most ~12 tank segments a wave. Not measured in the prototype: the build times one site's paint with the heaviest fit it tests and keeps it under a frame (cache the site's result by fit and class if not). No timers, no redraws but on taps (LESSON #120).

## 5. The guide's side (main bed82aa)

- `whCsYouHtml` (~40134): the picker button first; Your DPS as today; a fit → D4. A fit still being worked out: "Working out your fit…" and `whCsPaint` again when `myShipBuild` (~23256, cached by id per page load) answers; a failure: the page's own coded error (MYSHIP-02 with the cause, "Pick it again to retry."). **One try per pick, never a retry on paint:** the second mockup retried on every paint after a failure and sent 323 ESI requests in 4 s with ESI refusing (the owner's preview froze, 2026-12-20; `combat-sites-d2-proto/esi_down.py`).
- `whCsWaveHtml` (~40175): the "You:" line (D5) under the heading when a fit is picked.
- `whCsKindsHtml` (~40132): `['a', 'd', 'r', 'g']`; `WH_CS_KIND.g = ['Gas sites', 'Gas site']` (~40063).
- `whCsLiHtml` (~40127): "1 wave" singular.
- `whCsDetHtml` (~40198) and every `sites.find(x => x.n === whCs.pick)` (also `whCsInput` ~40218): find by name **and class** (a gas site has an entry per class).
- `whCsSumHtml`, `whCsHowHtml`, `whCsKeyHtml` (~40140, ~40149, ~40192): kind g's wording (D6). Written as branches in those functions, not the prototype's wrappers.
- `whCsClick` (~40210): `data-wh-cs-fit` (the menu), `data-wh-cs-use` (paste). Escape and outside clicks close the menu as `ctxMenuOpen` already does.
- CSS: `.wh-cs-you .wh-mapb` added to the map switcher's own rules (`.wh-topl .wh-mapb` ~3480–3483, 44 px at ~3542); `.wh-cs-paste`, `.wh-cs-yw` new (section 9).

## 6. UI rules it touches (CLAUDE.md "UI rules"; on the mockup: check_ui_rules 0, check_subtext 0, check_html_sinks at its baseline 1463)
- **Rule A (map control vs button):** the picker is a pick, not an action: the map switcher's neutral look (`.wh-mapb`), not the amber button. "Use this fit" is an action: the global button.
- **Menus:** the shared menu (`ctxMenuOpen`; since 109 only its rows scroll, the heading stays; Escape, outside click, focus back to the button).
- **Text field:** the paste box is the page's text area (the Fit Analyzer's paste box look); Your DPS unchanged.
- **Colour tokens only:** "breaks" and "can't break" lines in `--danger`; the rest `--text` / `.wh-note`.
- **Subtext:** the verdict is one sentence; the rest behind the pop-up's ⓘ (section 8).
- **Phone:** the picker and "Use this fit" 44 px (checked at 390 px: no button under 44 px, no sideways scroll); the shared menu becomes its bottom sheet as everywhere.
- **Drawing cost:** no canvas, no timers; drawn on open and taps.
- No conflicts found.

## 7. Long lists (the rule "Long lists stay in their box"; [stated] 2026-12-16)
- **The site list** grows by up to 7 entries (C3 and C4: 8 + 7 = 15 rows). Recommended: as today, the list scrolls inside the pop-up (the mockup's C3 at 1440 × 900 shows 15 rows in the left column, the detail beside it). Options: (b) the Gas sites group starts folded behind one chevron row; (c) a fifth segmented choice "Gas" instead of a group per class. Real worst case: 15 rows; nothing else in the pop-up pushes down.
- **The picker:** at most 20 My Fits + 2 rows (MY_SHIPS_MAX 20): the shared menu's rows scroll inside it (109). No option needed.
- **Per-wave lines:** at most 4 waves (+ 2 escalations without a line): one line each.

## 8. Info text it touches
- `CARD_INFO["whmap#sites"]` (~4074):
  1. "Each wormhole class’s combat, data, relic and gas sites: what spawns, what it takes and how to run it. Opens on the class of the system in focus."
  2. unchanged ([The numbers]).
  3. unchanged ([Triggers]).
  4. "[Your DPS or your fit] Your DPS is kept in this browser per class. Pick a My Fit, or paste one (used, not saved): it fights each wave in kill order, their damage dropping as each Sleeper dies; your shield and armor start full each wave, your capacitor carries over and every neut cycle lands; smartbombs and your propulsion module aren't counted on it (you pulse them), and a wave that runs it dry is tried again with one repairer off. Guns with no charge loaded use the best one in cargo. Raw damage both ways (no signature or speed); Sleepers shoot drones."
  5. new: "[Gas sites] Empty when you land; players report the guards about 15–20 minutes after the site is first warped to."
  Under the 210-word cap (the build counts; `check_subtext.py`).
- `CARD_INFO.whmap`: "Sites guides each class’s combat, data and relic sites;" → "…combat, data, relic and gas sites;" (+1 word; whmap's cap is 526 from 111, set from that count: the build checks the count and, if over, asks the owner whether to raise it by 1 or trim a word elsewhere).
- Intel example: none.

## 9. Reuse, don't add (prototype pieces → the page's own)
| Prototype piece | Page's own | Why new, if new |
|---|---|---|
| picker button | `.wh-mapb` (the map switcher; selector widened to `.wh-cs-you .wh-mapb`) | — |
| picker menu | `ctxMenuOpen` items with `on` / `sub` | — |
| "Use this fit" | the global button | — |
| verdict text | `.wh-cs-p` (delivery 1's paragraph) | — |
| note line | `.wh-note` | — |
| times | `ttkClock` | — |
| tank, reps, clips | `ttkDefense`, `ttkAsbState`; `npcLayerRun` is `ttkLayerEnd` with a start and an end | the build checks whether `ttkLayerEnd` can take the two arguments itself (default: its current behaviour) instead of a second copy |
| capacitor | `capSimPyfa` + pyfa's `startingCapacity` (section 4.3) | — |
| fit build | `myShipBuild` (saved), `buildFitFromEft` (paste) | — |
| `.wh-cs-paste` (the paste box laid out in the Your DPS box) | — | a column with the text area and its button inside a flex row; check the Fit Analyzer's paste box classes first and fold into them if they fit |
| `.wh-cs-yw` (the per-wave You line; `.bad` in danger) | — | no "one line under a heading in danger colour" look in the pop-up; check `.wh-cs-wh span` |
| `npc*` | — | the core (E6), testable on its own |

## 10. Size
Prototype code (comment-heavy) +5,629 bytes gzipped in the source; the served copy about +3–4 KB (short names, no comments): about 721 KB of 800 KB (main bed82aa: 717,605). `data/wh-sites.json` 19,477 → 28,531 bytes (5.1 KB gzipped), not counted in the page.

## 11. Checks
- **`tools/page_checks/combat_sites_fit_check.py`** (new; Playwright on the page with the real data file served from a made-up origin, as `combat_sites_check.py`; ESI from `esi_from_sde.py`):
  1. Kill time against hand sums: a made-up "you" (out {em 100, th 100, ki 100, ex 100}) on a Sleepless Warden alone and with one Sleepless Warden repairing it: worked out in Python from the data file (armour ÷ (eff − rep − rr) + hull ÷ eff).
  2. Damage drops in kill order: a made-up wave (2 ships), a made-up fit with no repairers: the armour lost equals Python's sum over the two segments.
  3. Capacitor carried: wave 2 starts at wave 1's end level (a made-up wave with neuts); "runs dry" carries 0; against `cap_sim_oracle.py` with `startingCapacity` set.
  4. Drones: counted in your DPS; the note names their share; a fit without drones has no drone sentence.
  5. The verdict stops at the first bad wave (later waves "not reached"); "can't break" when your damage is under a ship's repairs.
  6. ESI refusing (503): opening a site makes one attempt (at most 5 ESI requests in 4 s), shows MYSHIP-02 and "Pick it again to retry"; picking the fit again tries once more. Mutant: retry on every paint.
  7. Picker: opens on the fit in use; lists Your DPS, every My Fit (most recent first), Paste; picking Your DPS brings back the field with its kept value; a paste is used and not saved (`dscanMyShips` unchanged); a bad paste shows FIT-01/02.
  8. Gas sites: C1 lists the 5 Perimeter sites, C3 the 7 Perimeter + Frontier, C6 the 2 Frontier + 2 Core; the Gas row; the guards timing line; "1 wave".
  9. MWD line: a scram wave with an MWD fit, none with an afterburner.
  10. 1440 and 390 px: no sideways scroll, 44 px targets, the shared menu as its bottom sheet on the phone; no page errors.
  11. Cargo ammo (D10): a fit with lasers and crystals only in cargo uses the highest `ammoEstimates` entry and names it; a fit with a loaded charge has no "from cargo".
  12. Pulsed modules (D9): a made-up fit with a smartbomb and an MWD: the capacitor simulation's drains leave both out (`bestWho`), the note names them; `est.capacitor.best` and every other card unchanged (compare with main's).
  13. One repairer off (D11): a made-up fit with 2 capacitor repairers and a made-up neut wave that runs it dry with both and holds with one: the wave's line says so and the verdict counts it held; a wave that breaks with one off too keeps "runs dry"; ASB-only fits never retry.
  14. Vast Frontier Reservoir (D8): one wave checked; "Wave 2: ships not reported".
  Mutants also: cargo ammo ignored; smartbombs counted; no retry with one repairer off; a retry with both off.
  Mutants (each must fail a case): no remote repairs in the kill time; damage constant for the whole wave; capacitor restarted full each wave; drones left out; gas sites listed only in their first class; the verdict reporting a wave after the stop.
- `gen_wh_sites.py --check` / `--self-test` (section 3.2); `combat_sites_check.py` still passes (the guide without a fit is unchanged; its count of 8 sites per class becomes 8 + gas).
- PYFA CORE cap-sim: section 4.3's verify; `check_pyfa_core.mjs`.
- The usual chain: `run_checks.py --served`, `check_ui_rules.py`, `check_subtext.py`, `check_html_sinks.py`, `check_unused.py`, page size.

## 12. Hand test (the owner, after the build session's pull request)
Every block works pasted on its own, in Command Prompt, starting in your threatvector folder. The build session puts the real branch name in (`NNN-combat-sites-fit` here).
1. Get the branch and start the page:
```
git fetch origin
git switch NNN-combat-sites-fit
git pull
py -m http.server 8000
```
Then open http://localhost:8000 in your browser.
2. Wormholes tab, in (or add) a system of a class you run. Press **Sites**, pick a site you know: the box opens on your ship in use. Is the verdict what you'd expect from running it in that ship?
3. Triggers: each wave's "You:" line. Tell the research session anything that's off (a wave you hold that it says breaks, or the reverse).
4. Press your fit's name: pick another My Fit, then **Your DPS (type it)** (your typed number is still there), then **Paste a fit…**: paste a fit from EVE, **Use this fit**. Reload: My Fits doesn't have the pasted one.
5. A gas site you know: is it listed in your class? Do the guards and the gas line match? When did the guards come the last time you ran one (minutes from landing)?
6. On your phone (or a narrow window): the picker, a site, Triggers, back.
7. Stop the server with Ctrl+C, then go back to main:
```
git switch main
git pull
```

## 13. Left out (on purpose)
- Signature, speed, tracking and explosion (both ways): raw (2026-12-12). A later item could apply them (the page has the application code; Sleepers have `sig`, `v`, `orb` in the file).
- Capital escalations in the fit check (D5).
- Your drones dying (E5's line says they can).
- The pause between waves (HP full, E3).
- Gas: harvesting times and the gas's value (prices change; the wiki's values are words: Low/Mid/High).
- Shattered-only placement of the Core gas sites (D6, section 3.2).
- Combat anomalies in a pasted scan linked to the guide (its own backlog item).

## 14. Questions (answered 2026-12-20, multiple choice: Q1 "Wave 1 only + a line (Recommended)", Q2 "Every class in range (Recommended)", Q3 "Leave them out (Recommended)", Q4 "Show it (Recommended)", Q5 "Looks right", Q6 "Highest, named (Recommended)", Q7 B by his own description, Q8 "Yes (Recommended)"; Q9 open: his description)
- **Q1 Vast Frontier Reservoir's second wave** (its page lists no ships for it): (A, recommended) check wave 1 only, and say "a second wave about 10 minutes later; its ships aren't reported"; (B) assume it is wave 1 again.
- **Q2 Where gas sites are listed:** (A, recommended) in every class of the wiki's group range (Perimeter C1–C4, Frontier C3–C6, Core C5–C6); (B) a separate "Gas" choice beside C1–C6, all 9 in one list.
- **Q3 Modules you pulse (smartbombs, MWD) in the capacitor check:** the owner's Paladin has two Imperial Navy Large EMP Smartbombs set Active: counted running all the time they take 64 GJ/s of its 131. (A, recommended) left out of the capacitor for the site check, said in one line ("Not counted on the capacitor: smartbombs, your MWD (you pulse them)"); needs `est.capacitor.simInputs` to say which drain is which module group (a parallel list; capModuleDrains is not PYFA CORE); (B) the fit's own saved module states, as the matchup board (set them Online in My Fits to leave them out).
- **Q4 The Gas row** (types and units): (A, recommended) shown; (B) left out.
- **Q5 The mockup:** looks right, or changes.
- **Q6 Guns with no charge loaded:** (A, recommended) the cargo crystal or ammo with the highest DPS, named in the box; (B) a crystal pick in the box (the cargo's charges), the highest first; (C) the lowest (the worst case).
- **Q7 Repairers run only as needed:** [stated] 2026-12-20 "in order to run the site with this fit, the pilot staggers their two armor reppers so that they are repairing more frequently and not overhealing so to speak." Already in the model: a repairer is an even rate (the same as perfectly staggered), and pyfa's cap simulation staggers identical non-weapon modules (`capModuleDrains` passes `disableStagger` = turret only). Not in it: a pilot switching repairers off while they'd overheal; the model runs them all wave, which costs capacitor. (A) a repairer's capacitor use counts only the share of its repair the wave needs (its capNeed × min(1, the damage reaching that layer ÷ the layer's repair), per wave); needs the same parallel list of drain names as Q3; (B, recommended since his answer below) repairers run all the time, as now. [stated] 2026-12-20, asked whether he keeps both cycling or switches them off: "it depends on the site. for a c5 core garrison, i only turn off one of the reppers while fighting the boss you spawn from attacking the comms relay or whatever. the reason being his neut pressure. i can tank his dps but i can't leave both running and handle the neuts." So both repairers cycle as a rule: B matches it.
- **Q8 One repairer off when the capacitor runs dry** (from his answer to Q7): when a wave runs your capacitor dry, the guide works that wave out again with one capacitor repairer off and, if that holds with the capacitor stable, says so: "Wave 3: turn one repairer off for the neuts: holds, capacitor lowest 22%." (A, recommended) yes; (B) no, the verdict as worked out.
- **Q9 (left out of this delivery) The Core Garrison "boss" from attacking a comms relay:** [stated] 2026-12-20 "i'll look into this and if i find a good source i'll open a new backlog item to add it". The build doesn't add it; neither the guide's table (delivery 1, from the wiki's Core Garrison page, edited 2024-06-12) nor that page has it: four waves and two capital escalations of Sleepless Guardians only. Needs his description (what it's called, what you shoot to spawn it, roughly what comes) to add it as the site's structure-triggered spawn (`act`, delivery 1's field), marked "reported by the owner" in the table's source line.
- Long lists (section 7): (a, recommended) the list scrolls as today; (b) Gas sites folded; (c) the separate "Gas" choice (same as Q2 B).

## 15. Prototype numbers (num.py, made-up fits, All V; raw; from the first capacitor model, before 4.3's revision: the build re-runs them)
| Fit | DPS raw (drones) | C1 Perimeter Ambush Point | C3 Fortification Frontier Stronghold | C4 Frontier Barracks | C3 Vast Frontier Reservoir | C5 Vital Core Reservoir |
|---|---|---|---|---|---|---|
| Vexor, 2 MAR, AB | 531 (286) | breaks in wave 3 at 2:04, cap dry wave 1 | breaks in wave 2 | breaks in wave 1 | breaks at 0:43 | breaks at 0:06 |
| Gila, passive shield | 762 (540) | holds, ~3 min | breaks in wave 3 at 1:50 | breaks in wave 1 | holds | breaks at 0:23 |
| Rattlesnake, passive shield, MWD on | 1,207 (731) | holds, ~2 min, cap 18% | holds, ~4 min | holds, ~14 min | holds | breaks at 1:50 |
Raw damage with every Sleeper of a wave on you is the worst case: passive Gilas, which players run in C3s, break here in wave 3. The note line says so; whether this reads too harsh is for the owner's mockup review (applying signature and speed is a later item, section 13). (The build's re-run: "Built" above.)

## 15b. The owner's own fit (2026-12-20)
The owner runs C5 Core Garrison in a Paladin (2 Core X-Type Large Armor Repairers, Bastion, 4 Mega Pulse Laser II with crystals in cargo, 2 Imperial Navy Large EMP Smartbombs, a heavy nosferatu; his fit text stays out of every doc). The first prototype said "Can't finish wave 2" at 150 DPS: the guns had no crystal loaded. With the cargo guess (Conflagration L, 2,641 DPS) and the one-simulation capacitor: Core Garrison holds every wave, armor never below full, capacitor lowest about 19% with the smartbombs counted running, about 51% without; Core Stronghold holds (armor down to 13% in wave 4; 4% without the smartbombs), Oruze Osobnyk and Quarantine Area hold. That matches his runs. Near a threshold the verdict is sensitive: with Conflagration loaded in the guns (lasers then draw 17 GJ a shot instead of 14) the same fit with smartbombs running ran dry in wave 3. So the cargo guess understates a laser's capacitor use (a crystal's capacitor modifier isn't applied when no charge is loaded): the build makes the guessed crystal's modifier apply to the guide's capacitor too, or, if that touches the estimate for every card, asks the owner whether it's a page-wide bug of its own (the Fit Analyzer's capacitor has the same gap). (The prototype ran every neut all wave, R1: these figures came from that model.)

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| Sleeper layer HP and per-type resonances (shield 0, hull 1.0, armour omni but Outguard/Safeguard/Guardian thermal 0.2); neut amount, 10 s cycle, chance 0.8–1.0, optimal vs orbit range | CCP's SDE as shipped in pyfa's static data (https://github.com/pyfa-org/Pyfa staticdata/fsd_built, commit 42df937), read with tools/pyfa_sde.py | 2026-12-20 | verified (the build read it again at the pinned commit 3cc02d7) |
| pyfa's cap simulator starts from `startingCapacity` and records `saved_changes` | pyfa source https://github.com/pyfa-org/Pyfa eos/capSim.py (commit 42df937) lines 24, 157–160, 305 | 2026-12-20 | verified (the build read it again at the pinned commit 3cc02d7) |
| pyfa's cap simulator clears every non-injector's clip unless `reload` is on (R1) | pyfa source https://github.com/pyfa-org/Pyfa eos/capSim.py (commit 3cc02d7) `reset()`, "if not self.reload and not isInjector" | 2026-12-20 | verified |
| The 9 wormhole gas sites and their groups: Perimeter (C1-C4), Frontier (C3-C6), Core (C5, C6, and Shattered systems only) | EVE University wiki (secondary source), https://wiki.eveuniversity.org/Wormhole_sites | 2026-12-20 | secondary source only; UNVERIFIED: the owner's hand test step 5 (whether a site appears in every class of its range) |
| Each gas site's guards, gas types and units, blue loot ISK | EVE University wiki (secondary source), per-site pages (e.g. https://wiki.eveuniversity.org/Vital_Core_Reservoir), edited 2026-03-18 to 2026-06-10 | 2026-12-20 | secondary source only; UNVERIFIED: the owner's hand test step 5 |
| Guards spawn about 15–20 minutes after the site is first found; the start of the timer isn't stated | EVE University wiki (secondary source), https://wiki.eveuniversity.org/Gas_cloud_harvesting | 2026-12-20 | secondary source only; UNVERIFIED: the owner's hand test step 5 (minutes from landing) |
| Vast Frontier Reservoir: a second wave about 10 minutes after the first, ships not listed | EVE University wiki (secondary source), https://wiki.eveuniversity.org/Vast_Frontier_Reservoir | 2026-12-20 | secondary source only; UNVERIFIED: the owner's hand test step 5 or a later page edit |
| Sleepers shoot drones | none read (players' common knowledge) | 2026-12-20 | UNVERIFIED: the owner's own experience at the mockup review or hand test step 3 |
| Wiki content licence CC BY-SA 4.0, one-way compatible with GPLv3 | https://wiki.eveuniversity.org/UniWiki:Copyrights (the wiki's own licence page: not a secondary source for its licence) and https://creativecommons.org/compatiblelicenses/ (Creative Commons' own page), as delivery 1's Sources | 2026-12-14 (delivery 1's build) | verified |
