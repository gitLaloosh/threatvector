# Wormholes map: a combat sites guide (class › site; what it takes, how to run it; a Triggers view)

**Status:** BUILT 2026-12-14 as v2026.12.15.1 (#118) (build queue 106, branch `106-combat-sites`; with 109, the character switcher fix, riding on it). PLAN READY 2026-12-12 (research session, main 729837a, v2026.12.13.1; CCP data from pyfa's static data at 42df937, 2026-12-08). Queued as 106 (`claude/build-queue/106-combat-sites.md`, 2026-12-12, the owner: "yes"). check_plan_sources 0 problems, 7 UNVERIFIED (section 11 step 3 settles most); the licence row was read at the build review. Every question answered (section 1). Delivery 2 (your fit against each wave) is planned separately (section 13). Mockup `Claude outputs/combat_sites_mockup.html`; scripts and the site table in `roadmap/combat-sites-mockup/` (README there).


## Built (build queue 106, 2026-12-14, v2026.12.15.1, on main 59c47ec; where the build differs from the plan)

- **Reviewed against main 59c47ec** (099, 105, 107 and 108 had landed since 729837a): every anchor still unique, about 300-550 lines lower
  (header buttons ~37108, `whPop` ~38225, the guide after `// ==== 083 end ====` ~39721, the click handler ~40826); the mockup rebuilt on
  59c47ec passed its own checks at 1440 and 390 px in 099's new header. The data: on pyfa 7e6b50c (the manifest's commit, not 42df937) the
  generator writes the same 33 ships and 48 sites as the prototype; every figure in section 3.3 holds.
- **The ship line (4.4):** at the review 13 of the 48 sites read a step off their class's usual line (C1 Phase Catalyst Node, the four C2
  data/relic sites, C3 The Oruze Construct, two C4 data/relic sites, C5 Quarantine Area, three C6 anomalies); the owner kept the steps as
  planned ("yes").
- **WH-07** (not in the plan; CLAUDE.md: every error the page writes carries a code): the failed load's line is
  `withCode(…, 'WH-07')`, a new `ERROR_CODES` entry and ERRORS.md.
- **The gate lint** (`tools/check_request_gates.py`): `whCsLoad` is listed as `'self'` with a rule of its own: it fetches `WH_CS_URL`, which
  must stay a relative `data/*.json` path (so `connect-src 'self'` is all it needs), and only `whCsOpen` calls it (three mutants checked by
  hand at the build).
- **The generator** (`tools/gen_wh_sites.py`): the parser takes a name check as an argument, so `--self-test` (11 bad tables) needs no pyfa;
  `--check` adds the file's rules (each class has an a, d and r site; ship indexes in range; under 40 KB). A wave with two triggers is
  written `W2:` (none in the table today). The JSON's `src` names the wiki, its licence and the date read.
- **The page check** (`tools/page_checks/combat_sites_check.py`, areas intel, wh, layout; 900 s): the page and the real data file served
  from a made-up http origin through Playwright's router (a `file://` page can't fetch), so the one request is counted and one is made to
  fail (503). All the plan's cases; every wave of every site is compared with sums worked out in Python from the data file. Seven mutants
  (the plan's five, plus Your DPS not kept and the error without its code).
- **Info text:** `whmap` gains "Sites guides each class’s combat, data and relic sites;" (501 words; `check_subtext.py`'s cap set to 501 from the
  final count, the owner: "Raise to ~500 (Recommended)"); `whmap#sites` as the plan's four lines.
- **Reuse:** `.wh-cs-li` kept (`.hm-rr` is a selectable list row, `aria-selected`; the site list is pressable two-line buttons); `.wh-cs-k`
  kept (no `dl` look existed); the rest as section 9.
- **Page size:** served 772,669 → 778,329 bytes with 109 (ceiling 800,000); source 1,194,467 → 1,202,323. `data/wh-sites.json` 19,477 bytes
  (4.2 KB gzipped), not counted.
- **The licence row** (Sources): the build session read https://wiki.eveuniversity.org/UniWiki:Copyrights on 2026-12-14 ("Content is
  available under Creative Commons Attribution-ShareAlike unless otherwise noted") and https://creativecommons.org/compatiblelicenses/
  (GPLv3 declared BY-SA 4.0 compatible on 8 October 2015, one way only). NOTICE.md carries the credit.

## 1. What the owner asked for, and his answers

[stated] 2026-12-12: "I'd like you to plan a tool added to the wormholes map that provides information on combat sites by wh class > site name. would include dps/tank required. summarizing what the site entails and how best to approach it. add a "triggers" view that lets you see each wave, kill order, triggers, etc. You could use the combat site icon for the button."

Answers 2026-12-12 (multiple choice):
- Sites: "C1–C6 combat sites (Recommended), Data/relic site guards". Not C13, Thera, shattered or Drifter sites.
- Wave data: "Our own table (Recommended)": kept in the repo with a source and date per site, shown as reported by players.
- DPS / tank: "Page's figures + ship line (Recommended)". No comparison with your own fit.
- Kill order: "A rule from CCP data (Recommended)": scram, web and neut first, then repairers, then the most damage; the trigger last.
- Opens from: "Header button by Types (Recommended)", on the class of the system in focus.
- Data: "Separate file, on first open (Recommended)".
- Combat sites in a pasted scan linked to the guide: "Later item (Recommended)" (its own backlog item).
- Mockup: "Yes (Recommended)".

Follow-up 2026-12-12 ([stated] "any chance we could let users pick or provide a fit to find out if it will be sufficient for the site or is that too complex?"), answered:
- "Second delivery (Recommended)", "My Fits + paste (Recommended)", "Keep it for no-fit use (Recommended)" (Your DPS stays), "Raw damage + a note (Recommended)", fit-check mockup "Yes, when it's planned (Recommended)" (section 13).
- The Wormholes ⓘ: "Raise to ~500 (Recommended)" (section 8).
- Ship steps: "Keep, tune at review (Recommended)" (section 4.4).
- The two pairs of wiki pages that look copied: "Ship with a note (Recommended)" (section 3.1).
- Project space: "Yes, delete both (Recommended)" (the Project copies of shared-maps-1b-plan.md and shared-maps-proto/ deleted after checking the repo holds them).

## 2. Decisions

- **D1 The button.** A map control in the header after Types: `data-wh-pop="sites"`, the Signatures list's combat site icon (`WH_SG_ICON['Combat Site']`, kept as `WH_CS_SVG`) and the word "Sites" (the word hides on a phone like its neighbours). Title "Combat sites by class: waves, triggers, what they take".
- **D2 The pop-up** `.wh-pop[data-pop="sites"]`, 720 px wide at most, opened by `whPop` like Types. Top (sticky, Types' `.wh-ty-top`): a C1–C6 segmented row (`.dmg-seg.hm-seg`) and "In focus: J… (C4)." It opens on the class of the system in focus when that is a C1–C6 J-space system, else the last class picked (C1 at first).
- **D3 The list:** left column (200 px): "Combat sites", "Data sites", "Relic sites", each site a button with its name and "3 waves · up to 665 DPS". On a phone the list fills the pop-up; picking a site shows it with "‹ All C4 sites" (44 px) to go back.
- **D4 A site has two views** (a Site | Triggers segmented row in its heading):
  - **Site:** Hardest wave (DPS, which wave, "all four damage types"), To break reps (DPS on one ship, which wave), HP in all, Blue loot; then **Your DPS** (a text field, digits only) with "Clears in about N min of shooting · beats every wave's repairs" or "· their repairs hold wave 2 until about 940 DPS"; then the summary (what the site holds), "How to run it" (bullets) and the source line.
  - **Triggers:** "Kill order: scram, web and neut first, then remote repairers, then the most damage; the trigger last." Then each wave: "Wave 2 · 390 DPS · 86k HP · reps need 226 DPS", its ships numbered in kill order: "2× Emergent Preserver frigate · 32 DPS · 2k HP each" and tags Scram / Disrupt (red), Web / Neut (amber), Remote reps (cyan), "Trigger: last" (purple). An action trigger after its wave ("Then: hacking any can starts wave 2."). Capital escalations (C5/C6) as two more blocks, "1st capital escalation", "2nd capital escalation". Random-trigger sites (Quarantine Area) say so and show no trigger tags.
- **D5 The data file** `data/wh-sites.json` (served; 19 KB, 4.2 KB gzipped), fetched once the first time the pop-up opens; "Loading the site list…" meanwhile; on failure "The site list didn't load. Close this and open it again to retry." (nothing stored, nothing retried on its own). It is made by `tools/gen_wh_sites.py` from the hand-kept `tools/wh_sites.txt` and CCP's Sleeper stats, never edited by hand.
- **D6 The figures** (the page works them out from the file's ship stats; section 4).
- **D7 Kill order** (the owner's rule, section 4.3).
- **D8 The ship line**, the summary and the bullets are this page's own words, built from the figures and the site's note (section 4.4). Nothing is copied from the wiki's prose.
- **D9 Your DPS** is kept per class in this browser: new key `tvWhCsDps` `{v: 1, c1: 400, …}` (whJson / whPut; safe both ways: an older page never reads it). Before one is typed: C1 150, C2 300, C3 500, C4 800, C5 1,500, C6 2,500.
- **D10 Credit and source line** on every site: "Waves and triggers as players report them (EVE University wiki ↗, page edited 2023-01-15); damage, HP and EWAR from EVE's game data." The link is the site's wiki page; it goes through `leaveAsk` like every outside link (`outside_links_check.py` counts one more). NOTICE.md gains the wiki (section 6).

## 3. The data

### 3.1 The site table `tools/wh_sites.txt` (hand-kept; the mockup folder's copy is the first version)
48 sites: per class 4 combat anomalies, 2 data sites, 2 relic sites, from each site's own EVE University wiki page, read 2026-12-12 (the consolidated "Wormhole Exploration Sites" page disagrees with the per-site pages in places, e.g. Perimeter Camp's waves, so the per-site pages are the source). Format, one site per block:
```
SITE|class|kind (a combat, d data, r relic)|name|blue loot ISK|wiki page last edited
W: 2 Vigilant Sentry Tower; 1 Emergent Escort; 1 Awakened Escort*      (a wave; * the trigger; "0-1" a ship that may or may not spawn)
E: 6 Sleepless Guardian | 8 Sleepless Guardian                          (the 1st and 2nd capital escalation)
T: 1 hacking any can starts wave 2                                       (an action trigger after wave N, our words)
R: random                                                                (triggers are random)
N: a short note, our words (despawn traps, spawn distances, conditional spawns)
```
Every ship name is matched to CCP's type by name (33 names, all found). Found while compiling, kept as notes in the table:
- Unsecured Frontier Trinary Hub and Forgotten Frontier Evacuation Center have identical waves on the wiki, and Unsecured Core Emergence and Forgotten Core Circuitry Disassembler nearly so: possibly one page copied into the other (UNVERIFIED: settle in game, or ask the owner to look the next time he runs one). The owner: "Ship with a note (Recommended)": all four carry a note saying so (it shows in How to run it).
- Some pages carry a merge notice ("…(updated)" twins); the plain page was read.
- C4's "Frontier Command Post" and "Sleeper Information Sanctum": the last wave's Awakened Preservers finish the site; C3's Fortification Frontier Stronghold, Solar Cell and The Oruze Construct despawn early when a named last-wave ship dies (in the notes).

### 3.2 The generator `tools/gen_wh_sites.py` (prototype in the mockup folder)
`PYFA_SRC=… python3 -I tools/gen_wh_sites.py --write` reads `tools/wh_sites.txt` and CCP's stats through `tools/pyfa_sde.py` (pyfa's copy of the SDE, as every other `gen_*` tool) and writes `data/wh-sites.json`:
- `ships`: per Sleeper or sentry type (the lower type ID of a name: see 3.3): name, size (f/c/b/s), id, dps, damage by type, ehp, armour resonance (average of the four), self repair HP/s, remote repair HP/s, neut GJ/s, web %, scram (2 scram, 1 disrupt, 0), signature, speed, orbit km, range km.
- `sites`: class, kind, name, blue loot, page date, waves `[[lo, hi, ship index, trigger], …]`, escalations, action triggers, random, note.
- `--check` (in `run_checks.py` beside the wormhole statics): the JSON is what the two sources make today; every ship name is a CCP type; every site has 1+ waves; at most one trigger line per wave unless the table marks two; classes 1–6, kinds a/d/r; file under 40 KB.
- `--self-test`: refuses a table with an unknown ship, a bad count, a site with no wave, a duplicate site name.
- Re-run when pyfa's data changes: add it to `tools/pyfa_update_check.py`'s list (like `gen_wh_table.py`, build queue 044).

### 3.3 CCP's Sleepers (checked 2026-12-12)
- Each Sleeper name has one or two types: an older one (30188–30217; sentry towers 30460 Vigilant, 30461 Wakeful, 30462 Restless) and, for many, a newer twin (97487–97507) using CCP's newer NPC behaviour effects (`npcBehavior*`). The twins' numbers are the same, except that the newer Emergent Preserver (97488) has no warp scramble strength (the older 30214 has 1). Which one spawns in sites today: UNVERIFIED (settle: zKillboard's ship pages for 30214 and 97488, which list kills those types took part in, or the owner's Show Info in game). The generator takes the lower ID and says so in a comment; if the newer ones turn out to be live, switch to them (only the Emergent Preserver's Disrupt tag changes).
- Checked against the wiki's own per-ship table (Unsecured Frontier Server Bank) and wave totals: EHP matches exactly for Sleepless Keeper 88,629, Sentinel 147,714, Warden 134,933, Awakened Warden 26,400, Keeper 19,250, Sentinel 42,167, Emergent Sentinel 6,600, Keeper 4,400, Warden 2,860; DPS within 5%; Perimeter Ambush Point's first wave 181.6 vs the wiki's 182, Integrated Terminus' waves 579 / 390 vs 574 / 384. Differences: Sleepless Guardian's EHP 259,079 vs the wiki's 247,500 (CCP's thermal resonance is 0.2, the wiki used 0.25), Integrated Terminus' wave 3 665 vs 782 (the wiki's older Safeguard numbers). The page shows CCP's.

## 4. The figures (all from CCP's stats; a "0–2" line counts as its top, the worst case)

### 4.1 Per ship
- DPS = turret (damageMultiplier × (EM+thermal+kinetic+explosive damage) ÷ rate of fire `speed` s) + missile (missileDamageMultiplier × the missile type's damage (entityMissileTypeID; Sleepers' 30426 "Phantasmata Missile" is 188 kinetic + 188 explosive) ÷ missileLaunchDuration s). So guns are EM/thermal, missiles kinetic/explosive.
- EHP = shield ÷ its average resonance + armour ÷ its average + hull ÷ its average (omni).
- Self repair HP/s = entityArmorRepairAmount ÷ entityArmorRepairDuration (effects `entityArmorRepairing*`). Remote repair HP/s = npcRemoteArmorRepairAmount × npcRemoteArmorRepairChance ÷ duration (effect `NPCRemoteArmorRepair`). Neut GJ/s = energyNeutralizerAmount ÷ duration. Web = −speedFactor % (`modifyTargetSpeed2`). Scram 2 (`warpScrambleTargetMWDBlockActivationForEntity`: no MWD), disrupt 1 (`warpScrambleForEntity`).

### 4.2 Per wave and per site
- Wave DPS, wave HP: sums. Neut: sum of GJ/s. Tackle, webs, remote repairs: present or not.
- **Reps to break** (the owner's "dps … required"): for each non-sentry ship in the wave, (its own repair + every other remote repairer's HP/s in the wave) ÷ its armour resonance = the raw DPS on that one ship before it starts dying; the wave's number is the largest. It is an upper bound (Sleeper remote repairs have a range and start below half armour, `npcAssistanceRange`, `npcRemoteArmorRepairThreshold`), said in the ⓘ.
- Site: hardest wave (largest DPS), HP in all (waves, not escalations), the largest reps-to-break and its wave, which waves neut, scram, disrupt, web, remote repair.
- Your DPS: clear time = HP in all ÷ your DPS (shooting only); the waves whose reps-to-break is above it.

### 4.3 Kill order (D7, the owner's rule)
In each wave: the trigger last; before it, group 0 (scram, disrupt, web or neut), then group 1 (remote repairers), then group 2; inside a group, stronger scram first, then more neut, then more DPS. Sentries are ordinary ships under this rule. A random-trigger site keeps the order with no trigger tag.

### 4.4 Our words (D8)
- **Ship line** by the hardest wave's DPS: under 250 "a T1 cruiser"; under 450 "a T1 battlecruiser"; under 600 "a battlecruiser or a T3 cruiser"; under 1,700 "a battleship or T3 cruiser with a strong tank; two make it easy"; under 3,500 "a small fleet: battleships or T3 cruisers with logistics"; else "a fleet with logistics (capitals bring more Sleepers)". A rule of thumb, tuned so C1 reads cruiser, C2 battlecruiser, C3–C4 battleship/T3 and C5–C6 fleets (the peaks per class in the mockup README); the owner can change the steps at the build review ([stated] "Keep, tune at review (Recommended)").
- **Summary:** "3 waves of Sleepers [guarding the data cans][, plus 2 capital escalations]. Hardest wave: 3, 665 DPS. About 450k HP to shoot through in all. Neuts in waves 1, 2 and 3 (up to 30 GJ/s together). Warp disruption in waves 2 and 3. Webs in waves 2 and 3. Remote repairs in waves 1, 2 and 3."
- **How to run it:** the ship line; "Tank all four damage types: …"; neuts (≥ 20 GJ/s: "a passive or cap-stable tank", else "keep an eye on your capacitor"); scrams ("Kill the scramblers first in wave 3; until they die you can't warp off."); triggers ("shoot the trigger last" or "random"); each action trigger; escalations ("Leave capitals home unless you want more: one on grid brings 6× Sleepless Guardian, then 8× Sleepless Guardian."); the site's note.

## 5. Where in the code (main 729837a)
- Header button: after Types' button, ~36852 (`whShellHtml`). Pop-up: after Types' pop-up div, ~36867.
- `whPop` ~37794: `if(k === 'sites' && open) whCsOpen();` after Types' line ~37805.
- The guide's code after `// ==== 083 end ====` ~39305 (prototype: mockup folder `cs.js`, builder style so `check_html_sinks.py` stays at its baseline: checked on the patched page, 0 new).
- Click: in `whWire`'s click handler after `if(d.whTy){ whTyTap(b); return; }` ~40279: `if(b.closest('.wh-pop[data-pop="sites"]') && whCsClick(b)) return;`. Input: after the paste box's line ~40331: `if(f.dataset.whCsDps !== undefined) whCsInput(f);` (digits only; anything else leaves the line as it was).
- CSS: before `/* 083: the Types lookup` ~3463 (mockup `cs.css`). Phone rules inside its own `@media (max-width:699px)`.
- Info: `CARD_INFO["whmap#sites"]` after `"whmap#types"` ~4170; `INFO_TITLE` ~4257 "How the combat sites guide works".
- Uses: `whFocus`, `whIsJ`, `whCls`, `whName`, `whJson`, `whPut`, `infoBtnHtml`, `escapeHtml`, `leaveAsk` (outside link, global), `WH_SG_ICON` ~37258.
- The fetch: `fetch('data/wh-sites.json')` in `whCsLoad`: a same-origin request, so
  - the CSP's connect-src gains `'self'` (`tools/csp_hash.py` EXPECTED changes with it: a policy change, called out in the pull request);
  - `tools/check_request_gates.py` lists the new fetch in SITES (host: the site itself, no gate: one request per page load at most);
  - `tools/publish.py` serves `data/` as it serves every tracked file (nothing to change; check the file is in the published copy).
- Page size: +5,078 bytes served on the patched page measured with the same compressor (main 756,917 → 761,995 by Python's gzip; publish.py printed 758,943 for main), plus the data file (4.2 KB gzipped, not counted in the page). 099 (+~6 KB) and 105 also add.

## 6. Licence, credit, DLA
- The wave table is adapted from EVE University wiki pages, which are under CC BY-SA 4.0 (source: https://wiki.eveuniversity.org/UniWiki:Copyrights, checked 2026-12-12). Creative Commons lists GPLv3 as a BY-SA 4.0 compatible licence, one way (declared 2015-10-08; source: https://creativecommons.org/compatiblelicenses/, checked 2026-12-12), so the adapted table can ship in this GPLv3 repo. The build: NOTICE.md gains "EVE University wiki (wiki.eveuniversity.org), CC BY-SA 4.0 (link to the licence): the wave and trigger lists in tools/wh_sites.txt and data/wh-sites.json are adapted from its per-site pages (ship counts reorganised, triggers marked, notes rewritten)"; the same credit heads `tools/wh_sites.txt`, and the JSON's `src` field names it. Not legal advice (the owner may want to ask EVE University; nothing here needs it).
- DLA (claude/reference/dla-planning-notes.md): 2.1 (game data inside the tool: CCP's NPC stats and type names); nothing about other players; no new request to CCP; 9.4 (third-party data: NOTICE.md, above).

## 7. UI rules it touches (CLAUDE.md "UI rules"; check_ui_rules 0, check_subtext 0, check_html_sinks baseline on the patched page)
- **Map control vs button (rule A):** the header button is `.it-map-clr.wh-tb` like its neighbours (neutral, cyan border on hover, pressed `aria-expanded`). Inside the pop-up, the class row and Site | Triggers are the page's segmented control (`.dmg-seg.hm-seg`, as the Mass panel's); "‹ All C4 sites" is the global button (phone only).
- **Panels over the map (rule B):** the pop-up is a `.wh-pop` like Types and Mass.
- **Tag:** the EWAR and trigger tags are `.wh-sc` with the `d-*` colours (3 px corners, faint fill, no border): Scram/Disrupt `d-hi` red, Web/Neut `d-mid` amber, Remote reps `d-lo` cyan, Trigger `d-sp` purple, the site kind `d-x` dim.
- **Text field:** Your DPS is `type="text" inputmode="numeric"` (the page's text field; no number spinner), 84 px, mono, right-aligned.
- **Close button:** the pop-up's `x-close`, as Types'.
- **Subtext:** short lines; the rest behind the pop-up's ⓘ (`whmap#sites`, 4 lines, under the 210-word cap).
- **Phone:** 44 px for the list rows, the class row, Site | Triggers and the back button (checked in the mockup at 390 px); no sideways scroll; the pop-up scrolls inside.
- **Drawing cost:** no canvas, no timers; drawn on open and on each tap.
- **Links out:** the wiki link is a plain `<a href>` caught by `leaveAsk` (asks first, "Don't ask again" per site).
- No conflicts found.

## 8. Info text it touches
- New `CARD_INFO["whmap#sites"]` (the mockup's four lines):
  1. "Each wormhole class's combat, data and relic sites: what spawns, what it takes and how to run it. Opens on the class of the system in focus."
  2. "[The numbers] Damage, HP, repairs and EWAR are worked out from EVE's game data. A wave counts its largest spawn. To break reps: the damage one Sleeper needs to die while its own and its wave's remote repairs work on it."
  3. "[Triggers] Which ships come in each wave and which kill starts the next come from players (EVE University wiki); CCP doesn't publish them, so they can be out of date. Kill order: scram, web and neut first, then remote repairers, then the most damage; the trigger last."
  4. "[Your DPS] Kept in this browser per class. Clear time counts shooting only, not their reps or travel."
- `CARD_INFO.whmap`'s "+ Add adds a system … Types lists which holes appear where and where they lead; …" gains "Sites guides each class's combat, data and relic sites;" (about 8 words): whmap is at its 492-word cap (095); [stated] "Raise to ~500 (Recommended)": `tools/check_subtext.py` `INFO_ALL_MAX_BY_KEY['whmap']` set from the final count, its comment naming this item.
- Intel example: none.

## 9. Reuse, don't add (mockup classes and functions → the page's own)
| Mockup piece | Page's own | Why new, if new |
|---|---|---|
| pop-up frame, heading, × , ⓘ | `.wh-pop`, `.wh-poph`, `.hm-hr`, `.x-close`, `infoBtnHtml` | — |
| sticky top | Types' `.wh-ty-top` | — |
| class row, Site / Triggers | `.dmg-seg.hm-seg` + `aria-pressed` | — |
| section labels, dim lines | `.wh-sub`, `.wh-note` | — |
| tags | `.wh-sc` + `d-hi`/`d-mid`/`d-lo`/`d-sp`/`d-x` | — |
| stores | `whJson`, `whPut` | — |
| outside link | `leaveAsk` (global) | — |
| `.wh-cs` (2 columns → 1 on a phone), `.wh-cs-list`, `.wh-cs-li` (site row: name + dim line) | — | no list of pressable two-line rows exists in a pop-up; the build checks the Mass panel's Saved runs rows (`.hm-rr`) and folds into them if they fit |
| `.wh-cs-k` (the four key figures) | — | a two-column `dl`; check for an existing `dl` look first |
| `.wh-cs-you` (Your DPS box), `.wh-cs-p`, `.wh-cs-ul`, `.wh-cs-w`, `.wh-cs-wh`, `.wh-cs-ol`, `.wh-cs-h`, `.wh-cs-back` | — | the guide's own layout; the build keeps only what it uses |
| `whCs*` functions | — | the guide; `whCsWave`, `whCsSite`, `whCsOrder` are the testable core |

## 10. Checks
- New `tools/page_checks/combat_sites_check.py` (Playwright on the page with the real data file):
  1. The Sites button opens the pop-up on the focused system's class (a made-up C4 chain), C1 with no J-space focus; the file is fetched once (a second open makes no request).
  2. Each class lists its 8 sites under the three headings.
  3. Figures: Perimeter Ambush Point waves 182 / 159 / 194 DPS (±1), Integrated Terminus 579 / 390 / 665, Unsecured Frontier Server Bank's ships' EHP equal to the wiki's table (Keeper 88,629 etc.).
  4. Reps to break: a made-up wave (2 Sleepless Wardens) gives (59 + 73) ÷ 0.3 = 440.
  5. Kill order: Integrated Terminus wave 3 = Safeguard, Emergent Upholder, Emergent Defender; every trigger last in its wave; Quarantine Area shows no trigger tag and says triggers are random.
  6. Core Garrison's Triggers view has 4 waves and 2 escalation blocks.
  7. Your DPS: typing 1200 keeps `tvWhCsDps.c4 = 1200`, the line updates without redrawing the field (focus stays); letters change nothing.
  8. Loading: a failed fetch shows the retry line; reopening retries.
  9. The wiki link has the site's page and goes through leaveAsk.
  10. 1440 and 390 px: no sideways scroll; 44 px targets on the phone; the list/detail switch and back button.
  Mutants (each must fail a case): drop the trigger-last rule; count a "0–2" as 0; reps without the remote repairers; open on C1 always; fetch on every open.
- `gen_wh_sites.py --check` and `--self-test` in `run_checks.py`.
- The usual chain: `csp_hash.py --check` (with the new EXPECTED), `check_request_gates.py`, `check_html_sinks.py`, `check_ui_rules.py`, `check_subtext.py`, `outside_links_check.py`, page size.

## 11. Hand test (the owner, after the build session's pull request)
Every block works pasted on its own, in Command Prompt, starting in your threatvector folder.
1. Get the branch and start the page (the build session puts the real branch name in; `NNN-combat-sites` here):
```
git fetch origin
git switch NNN-combat-sites
git pull
py -m http.server 8000
```
Then open http://localhost:8000 in your browser.
2. Wormholes tab: be in (or add) a C3 or C4 system; press **Sites**: it opens on that class.
3. Pick a site you know; check its waves, trigger and the kill order against what you remember from running it. Tell the research session anything that's off (it goes into `tools/wh_sites.txt`).
4. Type your usual DPS; check the clear time and the reps line; reload the page and reopen: your number is still there for that class.
5. Press the wiki link: the page asks before leaving.
6. On your phone (or a narrow window): the list, a site, back.
7. Stop the server with Ctrl+C, then go back to main:
```
git switch main
git pull
```

## 12. Left out (on purpose)
- C13, Thera, shattered, Drifter and Pochven sites; ore and gas site guards (the owner's scope).
- Comparing with your own fit (the owner: "Page's figures + ship line"); damage application (signature, speed): the numbers are raw.
- The C5/C6 "Decloaked Transmission Relay" / Drifter response after a site: one old wiki page mentions it with a "should be updated" banner; not added until checked.
- Combat sites in a pasted scan, linked to the guide (its own backlog item).

## 13. Delivery 2 (next item, not in this build): will my fit do it?
The owner's answers (section 1): after this one; the fit from a saved My Fit or a pasted EFT fit (used, not saved); Your DPS stays for people without a fit; damage taken raw (the worst case), with a note; its own mockup when it's planned. What the page already has for it (main 729837a): saved fits and their stats (`myShipBuild` ~23436, the pyfa port), time to kill under typed damage with local reps, ancillary boosters and capacitor (`ttkDefense` ~21796, `ttkTrace` ~21862), pyfa's capacitor simulation for drains (`capSimPyfa` ~10145). Per wave it would show: tank (the wave's damage types through your resists against your repairs: holds with N% to spare, or breaks after about M:SS), capacitor under the wave's neuts, your DPS against the Sleepers' resists (clear time, reps beaten), and a warning on a scram wave for an MWD-reliant fit. Its own backlog item; planned after this one is built.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| Sleeper types, groups and dogma attributes (HP, resonances, damage, rates, repairs, neut, web, scram, ranges); missile 30426 188 kin + 188 exp | CCP's SDE as shipped in pyfa's static data (https://github.com/pyfa-org/Pyfa staticdata/fsd_built, commit 42df937), read with tools/pyfa_sde.py | 2026-12-12 | verified |
| Older and newer Sleeper twins (30188–30217 vs 97487–97507), same numbers except Emergent Preserver 97488 without warp scramble strength | CCP's SDE in pyfa's static data (https://github.com/pyfa-org/Pyfa staticdata/fsd_built, commit 42df937) | 2026-12-12 | verified |
| Which twin spawns in sites today | none found | 2026-12-12 | UNVERIFIED: zKillboard's ship pages for 30214 and 97488 (kills they took part in), or Show Info in game |
| Site names per class (4 combat, 2 data, 2 relic for C1–C6) | EVE University wiki (secondary source), https://wiki.eveuniversity.org/Wormhole_sites | 2026-12-12 | secondary source only; UNVERIFIED: the owner's hand test (step 3) on the sites he runs |
| Each site's waves, counts, triggers, action triggers, escalations, blue loot | EVE University wiki (secondary source) per-site pages, e.g. https://wiki.eveuniversity.org/Integrated_Terminus (page dates in tools/wh_sites.txt) | 2026-12-12 | secondary source only; UNVERIFIED: the owner's hand test (step 3); CCP doesn't publish spawns |
| Trinary Hub = Evacuation Center, Core Emergence ≈ Circuitry Disassembler on the wiki | EVE University wiki (secondary source) per-site pages | 2026-12-12 | UNVERIFIED: settle in game (the next time either is run) |
| The wiki's per-ship EHP and DPS table and wave totals, used only as a cross-check of the page's sums | EVE University wiki (secondary source), https://wiki.eveuniversity.org/Unsecured_Frontier_Server_Bank and https://wiki.eveuniversity.org/Integrated_Terminus | 2026-12-12 | UNVERIFIED: nothing to settle; the page ships CCP's numbers (rows above), the wiki's only confirmed the formulas |
| EVE University wiki text is CC BY-SA 4.0 | https://wiki.eveuniversity.org/UniWiki:Copyrights (EVE University's own copyright page for its wiki) | 2026-12-14 | UNVERIFIED: only in the lint's terms (it counts every wiki address as secondary); the build session read the page itself on 2026-12-14, "Content is available under Creative Commons Attribution-ShareAlike unless otherwise noted"; EVE University itself would confirm it further, if the owner asks |
| GPLv3 is a one-way compatible licence for BY-SA 4.0 (declared 2015-10-08) | https://creativecommons.org/compatiblelicenses/ | 2026-12-12 | verified |
| Sleeper remote repairs start below half armour and have an assistance range (`npcRemoteArmorRepairThreshold` 0.5, `npcAssistanceRange`) | CCP's SDE via pyfa (as above) | 2026-12-12 | verified (attribute values); how the game uses them UNVERIFIED: secondary only, said as an upper bound in the ⓘ |
