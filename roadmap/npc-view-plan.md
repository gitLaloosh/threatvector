# NPC view: every NPC's name opens its details

**Status:** BUILT 2026-12-20 as build queue 120 (v2026.12.21.1); see "Built" below. Planned 2026-12-20 (research session, main f6e18b7, v2026.12.20.2; CCP data
from pyfa's static data at 42df937). Research note: Project `claude/roadmap/npc-view-research.md`. Mockup `Claude outputs/npc_view_mockup.html`, scripts
`roadmap/npc-view-mockup/`. Backlog: "NPC view", the first step of "NPC database".

## Built (build session, 2026-12-20, main 14006de)
As planned, with section 0's R1-R8 and these differences:
- **Names:** `npcNameHtml(id, name, isNpc)` writes a button or plain text; `npcLinkHtml` is the prototype's `npcLinkTxt` (a builder's name, so `check_html_sinks`
  reads it as one). The baseline of that lint shrank by 19 instead of growing: the Repairs rows and D-Scan's "Not ships" list became builders of their own.
- **The shared cards** (section 5): `ewarEffectText` hands an NPC's entry (`m.npc`) to `npcEwTxt`, so `ewarCardHtml`'s chips are untouched; its count and the two
  cards' info buttons are left out for `f.npc` (`ewarToolsHtml`, `rsInfoHtml`); the Repairs strip's rows are `repairsRowsHtml(layers, npc)`. 26 ship cards drawn by
  the page before and after are the same text.
- **R5, more than planned:** 27 NPC dreadnoughts go into siege (effect 6885), which multiplies their damage by 3 to 9.4 and their repairs by 4: a red Siege chip
  with both numbers, the other cards out of siege. A smartbomb is a red chip with its reach and cycle (its damage isn't described). Left unread, one or two NPCs
  each with no usable numbers: neutralizer 6187 and remote repairer 6687 (no cycle in the data). Disruptor 2481 (the Warp Disruption Generator) is read too.
- **Repairs by effect 6165** (remote armour) have no chance, as CCP's record says; the prototype borrowed 3852's.
- **Focus:** with one Sleeper in two rows the focus goes back to the row pressed, also when the list was redrawn (`npcV.nth`).
- **`.npc-dt` stays** (section 12): `.sr-br` is one row a type, four rows tall; this is one line. **Size:** served 722,638 → about 729,100 bytes.

## 0. Build review, 2026-12-20 (build session, main 14006de)
Found on the mockup's code with every NPC type in CCP's data, and settled before the build:
- **R1 An EWAR chance of exactly 0** (95 NPCs, no Sleeper): the prototype drew it as every cycle. [stated] "leave it out": no chip.
- **R2 No chance in the data** where the effect names one (35 effects, officers among them; CCP's own default is 0): the chip stays, saying "chance not in EVE's data" ([stated] "your recommendation works"). Remote repairs' default is 1: nothing said.
- **R3 Four sites' notes name a Sleeper in full** ("killing the last wave's Awakened Preserver"): the How to run it list links every ship of the site, not only the escalations'.
- **R4 Nosferatu** (effect 6882): its own words for an NPC (the ship's say "as pyfa"), and its falloff, attribute 2631.
- **R5 Effects the reader skipped** (each on one to three NPCs: smartbombs 7188, ECM 4656, neutralizer 6187, disruptor 39, remote armour repairer 6687): added where CCP's data gives the numbers.
- **R6 Phone:** a name inside a sentence keeps its 44 px but no longer spreads the lines.
- **R7 Last Kill:** the attackers' categories are read beside the weapon lookups, not after them.
- **R8 METHODOLOGY.md** gets a short section on how an NPC is read.

## 1. The request and the answers
[stated] 2026-12-20 "the ability for users to see those details for each NPC listed for the site. anywhere the npc is named. ... it would be nice to see each npc name function as a link that opens that npc in a view that show it's details similar to what we'd see in the fit analyzer."

Answers 2026-12-20 (multiple choice):
- Q1 where: [stated] "Panel over the page (Recommended)".
- Q2 your fit against it: [stated] "Second build (Recommended)" (section 9).
- Q3 cards: [stated] all four: "What to shoot it with (Recommended)", "EWAR + Firepower (Recommended)", "Resistance (Recommended)", "Navigation & Targeting (Recommended)".
- Q4 EWAR that doesn't land every cycle: [stated] "Show the chance (Recommended)".
- Q5 typing a name to look it up: [stated] "Later item (Recommended)".
- Q6 mockup: [stated] "Yes (Recommended)".
- ESI has an NPC's dogma: [stated] "Yes, it's there" (he opened type 30196's address).
- The mockup, 2026-12-20: [stated] "looks good". In it the Sleepers' picture, damage and EWAR, read live from ESI: [stated] "Yes, all of it".
- NPCs that ignore small drones: [stated] "Yes, under Drone (Recommended)". Added to the mockup after his review (the only visible change), with a fix to the escalation line (section 3).

## 2. Decisions
- **D1 The name is a button** (`npcGoHtml(id, name)`): the page's own look for a name that opens something (`button.gd-go`: the name's own colour, cyan and underlined on hover or keyboard focus, 44 px on a phone). The guide's kill-order line ends "Press a name for its details."
- **D2 Everywhere an NPC is named** (section 3), by category 11 ("Entity") only: structures and players' ships in the same lists stay text.
- **D3 One panel over the page** (`npcOpen`): fixed at the top centre, up to 1,140 px wide, two columns from 900 px, one below; a sheet from the bottom on a phone (as the info panels). It scrolls inside itself; its heading (picture, name, group, type id, info button, close button) stays put. What's under it stays as it was: the Sites pop-up stays open on the same wave.
- **D4 Closing:** the close button, Escape, or a press anywhere outside it. Escape shuts an open info panel in it first. Only the panel closes, never the Sites pop-up under it. Focus goes back to the name pressed (found again by its type id if the list was redrawn). Pressing another NPC's name switches to it.
- **D5 The data is ESI's own type answer,** one reader for every NPC (`npcRead`), through `getType` / `getGroup` (kept as every type is, dropped on a new EVE build). At most 3 requests for an NPC never seen, none after. One try per press; a failure says so with its own code (ESI-02 / ESI-03) and "Press its name again to retry." No new data file, nothing new stored. CCP's Developer License Agreement (digest read 2026-12-20): 2.5 (reasonable use) holds, a few cached reads on a press and none on a timer; Last Kill reads the type and group of each pilotless attacker (two cached reads each); nothing about other players is read or kept.
- **D6 The cards,** drawn with the Fit Analyzer's own builders where they fit, folded and opened like them (one open/closed state for every NPC, for the page load; on a phone all but Weaknesses start closed, the page's own rule):
  - **Weaknesses:** the page's rule (resists weighted by HP over the layers). Types within 1 point of each other count together: all four = "No weak spot", with the drone size and "Your highest damage" (30 of the 33 Sleepers); two or three = each named, and each weapon gets a charge that hits one of them. The Drone tile's line says "won't shoot drones under 100 m" where CCP's data has it (attribute 1855: 3,063 NPC types, mostly pirates; no Sleeper), the drone size's reason moving to its hover; else "for a 350 m signature".
  - **EWAR / Misc:** one chip per effect: range, strength, and "90% a cycle" when CCP's data gives a chance under 100% (Q4). Remote repairs are chips too. A superweapon is a red chip and is not in the DPS.
  - **Firepower:** total DPS, volley, longest range, the four damage types, then guns and missiles with range, cycle and tracking or explosion. A disintegrator says what it ramps up to.
  - **Resistance:** as a ship's; passive shield regen by the page's peak formula; repairs with every cycle counted, as the guide.
  - **Navigation & Targeting:** speed (and its orbit speed), orbit distance, signature, scan resolution, targets it locks, sensor strength.
  - No Capacitor or Fit card.
- **D7 Missing data is said, never 0:** no weapons = "No weapons in EVE's data for this one."; no stats at all = "EVE's data has no stats for this one."; a missing tile is a dash.
- **D8 The type id is shown** ("Deadspace Sleeper Sleepless Sentinel · type 30196"): it settles which of the two Sleeper sets spawns (section 11, step 4).

## 3. The names that become buttons
| Place | Code (main f6e18b7) | Change |
|---|---|---|
| Sites guide, wave and escalation rows | `whCsRowHtml` ~40242 | the ship's name |
| Sites guide, the capital escalation line | `whCsHowHtml` ~40211, `whCsLisHtml` | each ship in the sentence (the sentence is split at the names in one pass, each piece escaped). Both escalations name a Sleepless Guardian: replacing name by name matched the second inside the first button's hover text |
| Sites guide with a fit: "can't break the X's repairs", "the X's repairs outheal you" | `whFcYwHtml` ~40462, `whCsYouHtml` ~40200 | the ship in the sentence; `whFcVerdict` / `whFcWaveTxt` stay plain text |
| Group and System dossier, fights lost to NPCs | `gdNpcHtml` ~28422 | each name with category 11 (`gd.d.info`); a press doesn't open or shut the row |
| Last Kill, other attackers | `renderOtherAttackers` ~13246 | the ship of an attacker with no pilot, after its category is read (`getType` + `getGroup`) |
| D-Scan, "Not ships:" | `scanData.other` ~11470, drawn ~11598 | keeps the type id of category 11 |

## 4. The reader (`npcRead`)
Prototype: `npc-view-mockup/npc.js`. Attributes and effects by id, as the page reads ships.
- **Damage:** effect 10 (guns), 6995 (disintegrator, ramp = attribute 2734) and 8088 (chain lightning): `damageMultiplier` 64 × the four damages (114, 118, 117, 116) every `speed` 51; optimal 54, falloff 158, tracking 160. Effect 569: the missile type in 507, × 212, every 506; range = its velocity 37 × 645 × its flight time 281 × 646; explosion radius 654 × 858, velocity 653 × 859. Superweapons (6042, 11716): 2010–2013, out to 2046.
- **EWAR:** the table `NPC_EW` (effect ids → name, badge, range, falloff, chance, strengths, cycle). Both generations of effects: the older entity ones (Sleepers, pirates, Drifters, CONCORD) and the newer npcBehavior ones (Triglavians, FOB pirates, the Sleepers' newer twins). A chance over 1 is a percentage (some types write 50 for 50%). An effect whose strengths are all missing isn't shown.
- **Repairs:** older 631/630 (armour) and 637/636 (shield), or HP a second 1892/1893; newer 2635/2633 and 2723/2725.
- **Movement:** `maxVelocity` 37 while it closes in, `entityCruiseSpeed` 508 in orbit, `entityFlyRange` 416, else 2786.
- Checked in the prototype: 33 of 33 Sleepers equal `data/wh-sites.json` (damage by type, layers, repairs, and which have a web, neut, scram or remote repairs); all 7,481 NPC types with attributes draw with no NaN, "undefined" or error; at most 4 EWAR chips on one.

## 5. The shared card builders: what changes in them
`f.npc` is true only on this view, so ships are unchanged:
- `ewarCardHtml`: the chance after the effect text (`m.chance`); no "3 modules" count and no card info button when `f.npc`.
- `ewarEffectText`: two kinds more, `npcrep` ("880 HP/cycle (58.7 HP/s)") and `npcjam` (CONCORD: "breaks every lock").
- `resistanceCardHtml`: no card info button when `f.npc`; its hovers without "Shield Booster fitted" / "No repair module fitted".
- The panel's one info button explains all five cards.
- `whS`'s outside press (~41739) also leaves the pop-up open for a press inside `.npc-v` (as for `.ctx-menu`, LESSON #188). The view's Escape is a window capture listener, before the tab's own document one.

## 6. UI rules it touches (CLAUDE.md "UI rules")
- **Panels over the map (rule B):** its look (`--panel`, 1 px `--line`, 6 px corners, its shadow, a 14 px bold heading), used over the page for the first time. No dimmed page behind it, as no other panel dims.
- **One close button:** `button.x-close`, 32 px, 44 px on a phone. **Menus:** none new.
- **Names that open something:** `button.gd-go` (076).
- **No button inside a button:** the dossier's fight row is a div already.
- **Colour tokens only; 44 px on a phone; no sideways scroll at 390 px; card folding:** followed. The cards' own fold buttons stay as tall as in the Fit Analyzer.
- **Drawing cost:** drawn on a press, when the answer arrives and on a fold; no timers.
- **Card names:** a new key `npc`, "NPC Details", in `CARD_NAMES` and `roadmap/card-names.md`.
- Intel example: no change. No conflicts found.

## 7. Long lists
- **The panel** is the only long thing: two columns fit a 900 px window without scrolling for a usual NPC; else it scrolls inside itself. Options: (b) start with cards folded on a desktop too; (c) a wider panel with three columns. Recommended: as mocked.
- **EWAR chips:** at most 4 on any NPC. **Weapons:** at most 2 rows. **The guide's lists, the dossier's 3 names, D-Scan's line:** no longer than today.

## 8. Info text it touches
- New `CARD_INFO.npc` (in the mockup): "One NPC as EVE's own game data describes it: what it does to you, and what it takes to kill it." / "[The numbers] Damage is raw: every gun and missile in range and landing in full. Repairs count every cycle. EWAR shows its chance a cycle where EVE's data gives one. Weaknesses averages its resists over its HP, as for a ship." / "[Not in EVE's data] Who it shoots first, when it switches targets, and where it spawns."
- `whmap#sites`, `sysdossier`, `gdossier`, `onscan`: still true, no change (`whmap#sites` is at its 210-word cap).
- ERROR_CODES ESI-02 and ESI-03 "where": "Any analysis" covers it.

## 9. Your fit against it: the second build, and the order
Q2: its own later plan and build, after the fit check's signature and speed (Project `claude/roadmap/combat-sites-d3-research.md`: it says the same order). So:
1. This view and that plan's builds in either order.
2. Then "your fit against it", on that core. The reader already has what it needs except the type's own radius (ESI's `radius`), a gun's optimal signature (620) and a missile's reduction factor (1353).

Both touch `whFcVerdict`, `whFcWaveTxt` and the "You:" line: whichever is built second keeps the other's change. A line there naming ships your guns barely hit goes through `npcLinkHtml` too. Its second build also changes the Triggers view: a "Kill order" switch, a wave line naming Sleepers, and a trigger type that can have two rows in one wave. So: every new line that names a Sleeper goes through `npcLinkHtml`; "Press a name for its details." stays under whichever kill-order note shows; two rows with one Sleeper are two buttons, and focus goes back to the one pressed.

## 10. Checks
`tools/page_checks/npc_view_check.py` (its docstring lists the cases and mutants): every NPC type against sums made from CCP's data by attribute name, the 33
Sleepers against the guide's file, the words, the guide at three widths, Last Kill, D-Scan, the System Dossier, ESI refusing, slow and late.
`combat_sites_check.py` reads a row's name from its button.

## 11. Hand test (the owner)
1. Wormholes, **Sites**, a site you run, **Triggers**: press a Sleeper's name. Is anything different from what it does to you in space?
2. Press Escape: only the panel closes, and you're on the same wave. Press another name, then press outside the panel.
3. Pick a fit that can't break a wave's repairs (or a small one): the Sleeper in the red line opens too.
4. System Analyzer, History, a wormhole where somebody lost a ship to Sleepers, **To NPCs**: press the Sleeper's name. Tell the build session the type number under its name.
5. In a site, copy your D-Scan and Analyze it: are the Sleepers under **Not ships**, and do they open? (If they are under Unrecognized, say so.)
6. The same on a phone or a narrow window.

## 12. Reuse, don't add
| Mockup piece | The page's own | Why new, if new |
|---|---|---|
| a name that opens it | `button.gd-go` | `.npc-go` only lines it up with the text beside it |
| panel, close, info | rule B's look, `x-close`, `infoBtnHtml` | `.npc-v`, `.npc-h`: no panel over the whole page exists |
| two columns | — | `.npc-cols`: `.fit-layout` is tied to the Fit card's areas |
| cards, folding | `ewarCardHtml`, `resistanceCardHtml`, `collapsedCardHtml`, `cardIsOpen`, `wireCardToggles` | — |
| tiles | `.estimate-box` / `.estimate-stat`, `.rec-grid` / `.rec-stat` | `npcTileHtml` writes one |
| weapon rows | `.firepower-row`, `weaponRangeText` | `npcGunHtml`: cycle, tracking, explosion on the line |
| charges, drones | `buildTurretRecs`, `turretRecTileHtml`, `RECS`, `droneRecommendation`, `sizeClassFromSignature` | — |
| damage by type | `.fill-em` … | `.npc-dt`: four small bars on one line |
| text | `.wh-cs-p` | — |

## 13. Left out
Your fit against it (section 9). A search for any NPC by name (Q5, stays in "NPC database"). The other AI flags (target switching, signature preference): CCP doesn't describe how they work. Which sites an NPC is in.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| Every effect and attribute id in section 4, their values, category 11, the counts | CCP's SDE as shipped in pyfa's static data (https://github.com/pyfa-org/Pyfa staticdata/fsd_built, commit 42df937; at the build 3cc02d7), read with tools/pyfa_sde.py | 2026-12-20 | verified |
| maxVelocity / entityCruiseSpeed / entityFlyRange / 1855 ("wont shoot drones with signature radius less than this value") mean what D6 says | the attribute descriptions in CCP's SDE as shipped in pyfa's static data (https://github.com/pyfa-org/Pyfa staticdata/fsd_built/dogmaattributes.0.json, commit 42df937: "The speed that entities fly at when not chasing a target.") | 2026-12-20 | verified |
| An EWAR effect's chance attribute, its default (0; remote repairs 1), siege's modifiers (2649, 2730, 2647, 2648) | the effect and attribute records in CCP's SDE as shipped in pyfa's static data (https://github.com/pyfa-org/Pyfa staticdata/fsd_built, commit 3cc02d7) | 2026-12-20 | verified |
| ESI answers an NPC's type with dogma_attributes | a live answer the owner opened, https://esi.evetech.net/latest/universe/types/30196/ | 2026-12-20 | verified |
| ESI gives dogma_effects for an NPC's type as well | live answers in the owner's browser through the mockup (https://esi.evetech.net/latest/universe/types/30196/): damage and EWAR showed, which need them | 2026-12-20 | verified |
| CCP's image server has a picture for a Sleeper's type | live answers in the owner's browser through the mockup (https://images.evetech.net/types/30196/render): the pictures showed | 2026-12-20 | verified (an NPC without one: the picture is left out) |
| ESI's name lookup knows NPC names (D-Scan) | ESI /universe/ids/ | 2026-12-20 | UNVERIFIED: hand test step 5 |
| Which Sleeper set spawns today | the type id on a wormhole killmail | 2026-12-20 | UNVERIFIED: hand test step 4 |
| What entityArmorRepairDelayChance and entityShieldBoostDelayChance do | CCP's data gives no description | 2026-12-20 | UNVERIFIED: a pirate NPC's repairs timed in space would settle it; the view counts every cycle and says so |
