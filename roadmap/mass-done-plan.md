# Wormholes Mass: "Done" on a finished run, and pinned saved runs — build plan

**Status:** BUILT as build queue 085, v2026.12.08.1, branch `085-mass-done` (see "Built" at the end). Queued 2026-12-07 at his "Yes, queue it (Recommended)"; Q1–Q3 answered. Written 2026-12-07 by a research session, from main 88bb139 (v2026.12.06.2). Mockup `mass_done_mockup.html` (scripts beside this plan: `claude/roadmap/mass-done-mockup/`; 132 checks at 1440 and 390 px, 0 failed; check_pii 0 problems with the names list). Backlog: [[dscan-backlog-11]] "a finished run has no visible way on to the next hole".

## 1. Why

- [stated] 2026-12-06 (screenshot of a rolled H900 run): "on the mass panel, when you finish the current run it doesn't allow you to do a "save" on it and move to another hole in the system for rolling or critting. Delete this run is the only option."
- Found on main 88bb139: a finished run is already saved (Saved runs lists it, "rolled · … · open"). The end card (`hmEndHtml`) has only **Delete this run**. The way on is hidden in **More… › Start over**, which on a finished run (`hmReset`, `pl.done`) closes it, keeps it saved and shows the setup with the ships kept. On a run under way the same item erases the steps (after asking), so the name reads as the dangerous one.
- [stated] 2026-12-06 with his answers: "add the ability to pin runs so you can easily see the steps and results from that run. i often find myself going back to runs that had the fewest number of steps and repeating them."

## 2. Decisions (the owner's words)

| # | Decision | His words |
|---|---|---|
| D1 | The end card gets a **Done** button, the panel's one main action (`.mys-primary`), first in its row: **Done · Pin · Delete this run**. Done closes the run (it stays in Saved runs), keeps the ships and opens the setup. Focus goes to the Hole picker. | 2026-12-06: Q1 "yes" (log and plan), Q2 "Done" |
| D2 | On a **finished** run, More… says **Done** where it said Start over (the same action). A run under way keeps Start over and its question as today. | follows from D1 (one name for one action; given to him 2026-12-06, not objected) |
| D3 | A pin is `pin: true` on the run in `tvWhMassRuns`. The stored copy is where a pin lives: `hmRunSave` takes the pin from the stored run, so a pin set in Saved runs or in another tab isn't lost when the open run saves. | 2026-12-06 "add the ability to pin runs" |
| D4 | After Done the Hole picker is **empty**: a first option "Pick a hole" (selected, disabled), no Type box, Show the steps off until a hole is picked. Any pick (a connection, or "Another hole (type it)") clears it. Opening the panel again picks as today (`hmOpen`). | 2026-12-06 Q3 "back to empty" |
| D5 | Saved runs: a **Pinned (n)** group on top, then **Other runs**. Pinned runs go by hole type A to Z (`code`), then newest; the rest newest first, as today. With nothing pinned: no headings, the list as today. | 2026-12-07 "Pinned group on top (Recommended)"; order "by connection type and then newest" (typed); type order "A to Z by code (Recommended)" |
| D6 | **Every** saved run unfolds in place to its result and steps, without opening it: the row's text becomes a chevron toggle. Result: the end line (`hmDoneTxt`) or "Not finished: the hole says …". Steps: the same list as Steps so far (`hmHistItemsHtml`), replayed from the run's log (`hmRunPl`). Several rows can be unfolded at once; unfolded rows aren't saved (panel state only). | 2026-12-07 "Every saved run (Recommended)"; repeat: "Read its steps (Recommended)" only (no "Same ships" button) |
| D7 | **Pin / Unpin** on each Saved runs row (before Open) and on the finished run's end card (after Done). Not in More…. The words follow the Routes panel's "Pin route" / "Unpin route" (062). | 2026-12-07 "Each Saved runs row (Recommended), Finished run's end card" |
| D8 | After Done, Saved runs is folded so the Hole picker is in view (on a phone it was below six rows). | 2026-12-07 Q1 "Folded (Recommended)" |

## 3. Questions (answered 2026-12-07)

- **Q1** (D8): after Done, Saved runs folded or open? [stated] "Folded (Recommended)".
- **Q2** (info text): `whmap#mass` is at 208 of its 210-word cap. [stated] ""…pinned first, by type." (Recommended)": "[Saved runs] Kept in this browser until deleted; pinned first, by type." at exactly 210; the cap stays.
- **Q3** (look): with three buttons (Pin, Open, Delete) each saved run is two lines at desktop width (text, then buttons), as on a phone today. [stated] "Two lines is fine (Recommended)".

## 4. What changes (where to look, main 88bb139)

- `hmEndHtml` (~38354): the `wh-acts` row becomes Done (`data-hm="done"`, `.mys-primary`, title "Close this run (it stays in Saved runs) and pick the next hole"), the Pin button (D7), Delete this run.
- `hmMoreOpen` (~38139): when `pl.done`, the items are Change ships or goal, **Done**, Saved runs (n), Delete this run (no + Finisher / Ship lost, as today).
- `hmClick` (~38473): `data-hm="done"` → `hmDone()`: only when `H.pl && H.pl.done`; `hmReset()` (already clears `H.run` for a finished run), then `H.link = null; hmFromLink(whFocus()); H.pick = true; H.runsOpen = false` (D8); `H.rx` cleared. `data-hm-pin` → `hmRunPin(id)`. `data-hm-rx` → toggle the id in `H.rx` (a Set). Focus after the repaint: the Hole picker after Done; the same Pin / toggle button otherwise (the existing refocus picks by `data-hm`, which these don't carry: extend its key or focus by attribute).
- New `hmRunPin(id)`: read the runs, flip `pin` (delete the key when unpinned), write; if it's the open run, set the same on `H.run`. No `upd` change (pinning isn't a change to the run; "newest" stays the run's own time).
- `hmRunSave` (~37744): before writing, `pin` from the stored copy (`old && old.pin ? r.pin = true : delete r.pin`).
- `hmRunsHtml` (~38211) / `hmRunRowHtml` (~38216): D5 groups (`<li class="wh-sub">` headings inside the list) and D6 rows: `<button class="it-whp-xb wh-sect hm-rx" data-hm-rx aria-expanded aria-controls>` + IT_CHEV + the label, then `wh-acts` (Pin, Open or "open", Delete), the delete question, and when unfolded `<p class="hm-rres" id>` + `<ol class="hm-done">`. `hmRunPl` inside try/catch ("Its steps can't be shown." if a stored run doesn't replay).
- `hmLinksHtml` (~38087), `hmTypeBoxHtml` (~38149), `hmChange` (~38513): D4. While `H.pick && !H.link`: `<option value="-" selected disabled>Pick a hole</option>` first and "Another hole (type it)" not selected; no Type box. `hmChange` on `data-hm="link"` sets `H.pick = false`. `hmPanelHtml`'s Show the steps is already off with no hole (`hmHole('')` null).
- CSS beside `.hm-runs li` (~3517): see section 7.
- Info text: section 6.

Nothing in the planner (`hmNext`, `hmPick`, `hmApply`, the odds) changes.

## 5. UI rules it touches

- **One main action per panel** (`.mys-primary`): Done is the only one while a finished run is shown (Show the steps isn't drawn then). Checked in the mockup.
- **Buttons**: Pin, Open, Delete, Done, Delete this run are the global amber `button`. Pin carries `aria-pressed`.
- **One chevron**: the row toggles use `IT_CHEV` and the existing `it-whp-xb` rotation; no new chevron.
- **No button inside a button**: the row's toggle and its buttons are siblings in the `li`.
- **Phone**: `button.it-whp-xb.wh-sect` is already 44 px on a phone (~3605); every enabled button in the panel ≥ 44 px at 390 px (mockup check); no sideways scroll at 390 or 1440 (page and panel).
- **Text field**: the Hole select is unchanged; "Pick a hole" is an option, not a new control.
- **Colour tokens only**: the new CSS uses `--text`, `--sans`; no new colours.
- **Drawing cost** (LESSON #120): no timers. An unfolded row replays its run on each paint of the panel (`hmRunPl`, at most ~80 log entries); only unfolded rows do.
- **Subtext / info panels**: section 6 (`check_subtext.py`).
- **Page size**: about 2–3 KB of source; served 717,646 of 800,000 bytes on main 88bb139.
- **Intel example**: not touched.

## 6. Info text it touches

- `CARD_INFO["whmap#mass"]` (~4099), "[Saved runs] Kept in this browser until you delete them." → **"[Saved runs] Kept in this browser until deleted; pinned first, by type."** (210 of 210 words by `check_subtext.py` on a patched copy, 0 problems; Q2: the cap stays at 210).
- Nothing else names Start over on a finished run, Saved runs' order, or the end card (searched `CARD_INFO`, `IT_EX_NOTES`, METHODOLOGY.md for "Saved runs", "Start over", "Delete this run").

## 7. Reuse, don't add

| Mockup piece | The page's own |
|---|---|
| Done | global `button.mys-primary`; `hmReset` for the action |
| Pin / Unpin | global `button`, `aria-pressed`; words as the Routes panel's |
| Row toggle | `button.it-whp-xb.wh-sect` + `IT_CHEV` (046's chevron toggle as a heading; Steps so far uses it) |
| Group headings | `.wh-sub` (the setup's "Ships" heading) |
| Unfolded steps | `ol.hm-done` + `hmHistItemsHtml`; result `hmDoneTxt` |
| Pick a hole | an `<option>` in `hmLinksHtml` |
| **New on purpose** | `.hm-runs button.wh-sect.hm-rx` (the heading toggle at the list's 12 px text, left-aligned, taking the row's free width: `.wh-sect` is 13 px bold heading text); `.hm-runs li > .hm-done, .hm-rres {flex-basis:100%}` (a full-width line in the flex row, as `.hm-runs .wh-ask` already does); `.hm-runs li.wh-sub` and `.hm-runs .hm-done li` (undo the row box for headings and nested steps); `hmRunPin`, `hmDone` (no existing function does either) |

## 8. Stored data both ways

- **New page, old data**: a run without `pin` is unpinned; nothing else read differently.
- **Older page, new data** (revert): `hmRunsRead` keeps unknown fields, and the older `hmRunSave` writes back the run object it loaded (which carries `pin`), so runs and pins survive a revert. Checked in the mockup's Today layout (open a pinned run, Undo: pin and all runs kept). An older page shows no pins until the page is restored.
- No new key; `tvWhMassRuns` stays `{v: 1, runs}`.

## 9. Checks (add to `tools/page_checks/wormhole_mass_check.py`)

- A finished run: Done is the one `.mys-primary`; Done → `!H.pl && !H.run`, the run still in `hmRunsRead()` with its `done`, the ships kept, the Hole select on "Pick a hole", no Type box, Show the steps disabled, focus on the select; picking a connection enables Show the steps; picking "Another hole (type it)" shows the Type box.
- More… on a finished run lists Done (not Start over); More… › Done = Done. A run under way still lists Start over (the D8 case at ~936 keeps passing).
- Pin on the end card stores `pin`; Undo (the run saves again) keeps it; Unpin removes the key.
- Saved runs with pins: headings "Pinned (n)", "Other runs"; pinned rows ordered by code A–Z then `upd` newest; the rest by `upd` newest; no headings with no pins.
- A row unfolds: its result line and as many steps as `r.n`; an unfinished run says "Not finished"; two rows can be open; unfolding opens no run.
- A pin set while the run is open in another tab (write the stored list directly, then answer a step) survives the open run's save.
- 390 px: buttons ≥ 44 px, no sideways scroll. 1440 px: no sideways scroll.
- Mutants: Done without `H.link = null` (the picker keeps the old hole); `hmRunSave` without taking the stored pin (the Undo case fails); pinned sorted newest first only (the order case fails); the row toggle opening the run (`H.pl` set).
- The usual: `run_checks.py --served`, `check_subtext.py`, `check_ui_rules.py`, `check_pii.py .`, the page-size line.

## 10. Hand test (for the pull request)

```
git fetch origin && git switch 085-mass-done && git pull
python3 -m http.server 8000      # then open http://localhost:8000
# back to main afterwards: git switch main && git pull
```

1. Wormholes tab, a system with a connection, Mass. Roll or crit a hole to the end (or answer "It's gone" early).
2. The end card shows **Done**, Pin, Delete this run. Press **Done**: the setup shows, the Hole picker says "Pick a hole", your ships are still listed, Saved runs (n) is folded and the run is in it.
3. Pick the next hole; Show the steps works.
4. Open Saved runs: press **Pin** on two runs of different hole types; they move under **Pinned**, A to Z by type, newest first within a type.
5. Press a run's text: its result and steps unfold without closing the open run. Press it again: folded.
6. Open a pinned run, press Undo: it's still pinned. Close and reopen the page: pins and runs are kept.
7. Phone (or a 390 px window): the same, no sideways scroll.

## 11. Sources

Sources: none (no outside facts). Everything here is the page's own code on main 88bb139 and the owner's decisions.

## Built (build queue 085, v2026.12.08.1, branch `085-mass-done`)

Built as planned from main 88bb139. Where the build differs, both at the owner's OK at the build review (2026-12-07, "go with the fixes"):

- **"Pick a hole" ends when the panel opens or a saved run is opened** (`H.pick = false` in `hmOpen` and `hmRunLoad`). The plan cleared it only on a pick; in a system with no connections left, the panel opened again would still have shown "Pick a hole" instead of today's Type box.
- **More…'s hover on a finished run** says "Change, Done, Saved runs" (it listed Start over).

Smaller build choices:
- Helpers beside `hmRunPin` and `hmDone`: `hmRunPinHtml` (the Pin / Unpin button, drawn on the end card and on each row), `hmRunRxHtml` (an unfolded row's result and steps, the mockup's `mdRowStepsHtml`), `hmPicking` (the D4 test, used by `hmLinksHtml` and `hmTypeBoxHtml`), `HM_DONE_TIP` (Done's hover, on the button and in More…).
- Focus after Pin or a row's toggle: the button with the same id in the same place (the end card's Pin and its row's share the id); after Done, the Hole picker. `hmClick`'s existing refocus is unchanged for everything else.
- The end card reads the pin from the stored copy (`hmRunsRead`), as the mockup did.
- Unchanged, as today's Start over: Done with "Remove the connection?" unanswered drops the question; the gone connection stays in the Hole picker until removed.

Checks: `tools/page_checks/wormhole_mass_check.py` `done_cases` (1440 px, and 390 px touch) and 7 mutants (Done keeping the old hole, a save dropping the stored pin, pinned newest first only, a row's toggle opening the run, More… still Start over, "Pick a hole" kept when the panel opens again, Saved runs open after Done), each caught; 082's mutant on `hmRunSave`'s write moved to the new line. The mockup rebuilt from main 88bb139's page: 132 checks, 0 failed.
