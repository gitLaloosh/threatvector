# Plan: the Mass panel's Cheat Sheet tab, and hole types lit by your location

Status: BUILT as 136, v2026.12.29.2 (branch `136-mass-cheat-sheet`). Written on main 31888f2 (v2026.12.27.2), built on 617426f (after 135).

## 1. What the owner decided
All [stated] 2026-12-28:
- "maybe we have two options for the rolling tool available to the user. what we have now (with the added connection type info you have added) and then a simple "fresh hole, easy roll/crit" guide ... the second wouldn't need to do anything fancy, just present the user w/ the cheat sheet for the connection type they choose."
- Location: "it will use your current location to highlight possible connection types to or from your hole so it's easier to identify them." Types list: "All types, possible ones lit".
- Counts, not trips: "99% of the time i'm using multiple rollers ... keep the steps (if possible) limited to a couple of lines. 3 hot / 1 cold or 2 hot / 2 cold etc."
- Used holes: "no, let's not complicate the cheat sheet. if it's not a fresh hole, they can use the guided roll/crit tool."
- Picked as recommended: roll and crit both shown; percentages kept; tab name Cheat Sheet; heading "Fresh hole: start with". Don't use the word "mixed".
- One pass: "maybe we could have the option to flip the sheet to "one pass" where possible and only do it for those that can safely do it w/out getting stuck.", then "the One pass button needs to be more obvious. maybe make it a switch?"
- "tab titles should capitalize each word".
- "yes" to: the safer 5-ship plan on 3,000,000 t; the 9-ship plan on D845; 750,000 t types staying with New Run; the build review's five changes (section 3a).
- PC look: "yes". Phone layout: "Yes, write the build plan (Recommended)".

## 2. Mockup
`Claude outputs/mass_plan_mockup.html`, built by `roadmap/mass-cheat-sheet-mockup/`.

## 3. What was built
- **D1 Tabs** (`HM_TABS`): New Run (This Run while a run is open), Cheat Sheet, Saved Runs; the arrow keys step through them. `H.tab` memory only.
- **D2 The sheet** (`hmSheetHtml`, `hmSheetBodyHtml`): a type box and the types list, then the type, where it leads and its total mass; the One pass row; "Fresh hole: start with"; the two Show Info columns, each with To roll and To crit; the red-edged rules; "Different ships or a used hole: New Run". The counts are `HM_SHEET` by total mass: `[hot, cold, percent, closes percent]`. Its own type (`H.qt`) never changes New Run's setup or a run. Other answers: K162, an unknown code, a hole that regains mass, 750,000 t, a hole a battleship doesn't fit (under `HM_SHEET_J`, 305,000 t a jump).
- **D3 The types list** (`hmTypesHtml`, `hmTypeSets`), in both tabs under the type: every type by total mass, lit if it can be in the system in focus, faded if not; filled: a static of the system it leads from. A press uses it. Folded once a type is known. Since section 3d only the possible ones until Show all. New Run's also uses the connection picked (its far side's class; a K162 lists only what can come from there) and leaves out types the ships are too heavy for.
- **D4 One pass** (`HM_PASS`): a row with the page's switch, shown only for a mass in `HM_PASS`; off at first, kept while the page is open.
- **D5 Phone:** the sheet fills the screen below the page's top line, which is measured (`--hmTop`); hot and cold on one line; the columns stacked; the list starts with only the possible types.

## 3a. Changed at the build review (2026-12-28; the owner: "yes")
The counts were played again with separate code at the worst allowed masses, each jump on its own: nobody stuck on a fresh hole, 15,000 t spare on the tightest line (9 ships on D845, to roll, more than 50%), percentages within 2 of the sheet's.
1. The HIC can need several trips: "out with ZPMEs on, in hot, again until it's gone"; D845 adds "usually in 2 to 4 trips".
2. Still less than 50% after a crit plan (1 to 2% of holes): "Still less than 50%? Use New Run."
3. The sheet follows New Run's type whenever that has changed (`hmSheetSync`); a type picked on the sheet stays until then. A connection's menu › Mass always opens New Run on that hole.
4. The New Run button (`hmSheetGo`) keeps the connection picked when its type is the sheet's.
5. The phone layout starts under 600 px, as the rest of the panel's does (the plan said 700).

## 3b. Changed after the fresh review (2026-12-28)
- The New Run button leaves New Run as it is when it's already on the sheet's type (the connection, and what Show Info said); Fresh only with a new type.
- A redraw from elsewhere leaves a type being typed alone, and the first click after typing works.
- New Run's types list follows the system in focus at its next redraw, not at once: the rest of that panel does the same.
- Mass in a connection's menu gives the sheet that hole's type too.
- With every type shown (Show all, section 3d) a code that can both lead out and come in is lit by the likelier way.

## 3c. One pass only where it gains something (2026-12-29, v2026.12.29.3)
The owner, 2026-12-28, on an X877: "the "one pass" path is the same number of jumps but less efficient/reliable than the normal path." Nothing had compared One pass with the normal list, only its safety. Kept: 5 ships on 3,000,000 t (nobody goes twice; crits in 10 jumps instead of 12 at more than 50%; to roll it takes about as many jumps as the normal list once the HIC's are counted, 12.6 against 12.7 with a HIC moving about 131,000 t a trip, and closes less often by itself; the page says so) and 9 ships on 5,000,000 t (it can roll; the normal list only crits). Dropped: 4 ships on 2,000,000 t, 6 on 3,000,000 t, 6 on 3,300,000 t: no fewer jumps, no more often closed. The ship-count chips went with them. `mass_sheet_check.py` now refuses a One pass that gains nothing.

## 3d. Show all (2026-12-29, v2026.12.29.4)
The owner, 2026-12-29: "let's add a switch at the top that toggles between ONLY possible types and all types for both views. just call it show all. defaults to off. i'll need a mockup for this one.", then "looks good, build it." Mockup `Claude outputs/show_all_mockup.html` (scripts `roadmap/mass-show-all-mockup/`).
- The page's switch at the top of the hole types list, in both tabs, off at first at every width; one switch for both, in memory only. It replaces the All types button under the list (on at first on a PC until now).
- Off: only the types possible here. A static of other systems of the class, not this one, was faded in the short list; it is left out now, so nothing there is faded; a part left empty says "None expected here." On: every type, the rest faded, as before.

## 5. The numbers
Ships of about 200,000 t cold and 300,000 t hot. Normal sheet, any number of ships:

| Total | Start | <50% roll | <50% crit | >50% roll | >50% crit |
|---|---|---|---|---|---|
| 1,000,000 | 1 hot 1 cold | 1 hot 1 cold (100%) | 2 cold (93%) | 2 hot (95%) | 1 hot 1 cold (99%) |
| 2,000,000 | 2 hot 2 cold | 2 hot 2 cold (100%) | 4 cold (93%) | 4 hot (95%) | 2 hot 2 cold (99%) |
| 3,000,000 | 3 hot 3 cold | 2 hot 4 cold (66%) | 4 hot (95%) | 5 hot 1 cold (66%) | 4 hot 2 cold (100%) |
| 3,300,000 | 4 hot 2 cold | 3 hot 3 cold (56%) | 2 hot 4 cold (100%) | 6 hot (47%) | 5 hot 1 cold (99%) |
| 5,000,000 | 14 hot, then one ship out and in cold until less than 10% | | | | |

One pass (every plan that passed the safety check; the page has rows 2 and 5, section 3c):

| Total | Ships | Out | <50% roll | <50% crit | >50% roll | >50% crit | Spare, roll |
|---|---|---|---|---|---|---|---|
| 2,000,000 | 4 | 2 hot 2 cold | 1 hot 3 cold (50%) | 4 cold (94%) | 4 hot (96%) | 2 hot 2 cold (99%) | 75,000 t |
| 3,000,000 | 5 | 5 hot | 3 hot 2 cold (33%) | 2 hot 3 cold (96%) | 5 hot (crits, then HIC) | 5 hot (99%) | 155,000 t |
| 3,000,000 | 6 | 3 hot 3 cold | 1 hot 5 cold (34%) | 6 cold (94%) | 5 hot 1 cold (67%) | 4 hot 2 cold (100%) | 75,000 t |
| 3,300,000 | 6 | 4 hot 2 cold | 3 hot 3 cold (57%) | 1 hot 5 cold (100%) | 6 hot (47%) | 5 hot 1 cold (99%) | 75,000 t |
| 5,000,000 | 9 | 6 hot 3 cold | 5 hot 4 cold (66%) | 2 hot 7 cold (100%) | 9 hot (43%) | 8 hot 1 cold (97%) | 55,000 t |

**Why they are safe.** A hole strands someone only if it closes before the last jump in. The last one in goes hot to roll; the start's last jump goes in cold; at less than 10% nobody else goes out and the rest come in cold. Tried: 0 stuck in 4,000,000 fresh runs a row in random orders with 1 to 6 ships, and 0 in 400,000 a line for One pass (again at the build, on the page's own numbers). If the hole was used, at most about 0.5%. A count is never changed by hand: change it, run `mass_sheet_check.py` and `one_pass_check.py`, then take the percentages from them.

## 7. Info text
`whmap#mass`: [Cheat Sheet], [Hole types] and [Saved Runs]; its limit 265 words (the owner: "yes").

## 8. Checks
`tools/page_checks/mass_sheet_check.py` (its docstring says what); `wormhole_mass_check.py` for the tab names. The exact proof is `roadmap/mass-cheat-sheet-mockup/one_pass_check.py`, by hand after a change.

## 9. Hand test (the owner)
In the reply and the pull request.

## Sources
| Fact | Source | Checked | State |
|---|---|---|---|
| Each type's total mass, mass per jump and regained mass | the page's `IT_WH_LIFE`, made from CCP's data by `tools/gen_wh_table.py` | 2026-12-28 | verified in the repo |
| Where each type can appear | the page's `IT_WH_FROM` (Wanderer's data: a secondary source, already used by the Types lookup) | 2026-12-28 | UNVERIFIED: spot-check in game, open since 083 |
| A new hole's total is within 10% of its type's | the planner's model; players' figure | 2026-12-28 | UNVERIFIED: in-game readings would confirm it |
| Show Info changes at 50% and 10% of the total | the planner's model; players' figure | 2026-12-28 | UNVERIFIED: the same readings would confirm it |
| A jump's mass counts as the ship has it when jump is pressed, and the ship that closes a hole still gets through | the planner's model; players' reports | 2026-12-28 | UNVERIFIED: the owner's own rolling, or a test in game, would confirm it |
