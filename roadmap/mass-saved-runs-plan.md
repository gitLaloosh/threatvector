# Wormholes Mass: two tabs, Saved runs as a list like Signatures, the run's actions as icons, and Redo — build plan

**Status:** IN BUILD 2026-12-10 (branch 088-mass-saved-runs; build review in section 11, D17 added); QUEUED as build queue 088 (`claude/build-queue/088-mass-saved-runs.md`) at his "yes", 2026-12-10; PLAN READY 2026-12-10 at his "write the plan". Written by a research session from main 8589e26 (v2026.12.10.1). Mockup `saved_runs_mockup.html` (sent to the owner 2026-12-10, rounds 1–7; layout **Tabs** is this plan, **Heading** (round 4) and **Today** are for comparison; scenes: New run, A run under way, A finished run, Saved runs, One selected and unfolded, Two selected with Delete asked; scripts in Project `claude/roadmap/saved-runs-mockup/`, rebuild with `build_sr.py <repo>/index.html`; `snap_sr.py` and `test_redo.py` 0 failed at 1440/390). The mockup HTML goes into the repo's `Claude outputs/` with the build, its scripts into `roadmap/saved-runs-mockup/`.

## 1. Why

- [stated] 2026-12-10 (screenshot of Saved runs, 6 runs, 3 pinned): "this design really needs to change. the buttons alone take up more space than the actual information that we're trying to give the user."
- [stated] 2026-12-10 (screenshot of a finished run): "undo can be a small icon similar to what we just did on the saved runs. same with add finisher, delete run, done, unpin, etc.", then "just noticed that clicking "undo" cannot be undone."
- Found on main 8589e26: each Saved runs row (`hmRunRowHtml` ~38309) is the run's one-line label (`hmRunLabel`) as the fold toggle, then a `.wh-acts` line of three global buttons (Pin/Unpin, Open, Delete: the global `button`, 9×18 px padding; 44 px tall on a phone through `.hm-pop .wh-acts button`). In the 340 px panel the buttons wrap under the label, so each run is ~80–104 px, half of it buttons; the home side repeats on every row. The list's toggle is a full amber button, "Saved runs (5)", above the Hole picker.

## 2. Decisions (the owner's words)

| # | Decision | His words |
|---|---|---|
| D1 | The Mass panel has **two tabs** under its heading: **New run** (it reads **This run** while a run is open) and **Saved runs** with the count. The first tab is today's setup, or the run under way, with nothing about saved runs in it; the second tab is only the saved runs. | 2026-12-10 "what if we treated the panel like two tabs? new run vs saved runs?", "you tell me if that's problematic", then "this is better." |
| D2 | The Saved runs tab is a list **styled like the Signatures section** (`whListHtml`): a bar on top with a select-all box, "Selected: N of M" and small icon buttons at its right, **Open**, **Pin/Unpin**, **Delete** (`button.wh-lib`, off until something is selected; Delete red). No buttons on the rows. | 2026-12-10 "let's lose the big amber buttons and get some smaller icons in the top right", then "try and use the same styling we did for the signatures section of the system panel." |
| D3 | A row is two lines: the hole code as a tag and the far side (a small cyan pin mark at the right when pinned); then goal · result (in the connection list's mass colours) · **N steps** · when. The home side only when the run's `here` isn't the system the panel is about. | 2026-12-10 "# of steps can be shifted to the next line down."; the rest from the round-1 recommendation he called "closer" |
| D4 | Rows are picked as in Signatures (`whLPick`'s rule): a click picks that run alone (a second click on the only picked run drops it); Ctrl/Cmd/Shift-click, a tap (touch/pen) or Space/Enter on a focused row adds or drops it. The row look is `.wh-lr`'s (panel-2, cyan tint on hover, tint + cyan left edge when picked). | as D2 |
| D5 | Open works with exactly one run picked (not the run already open). Pin with everything picked already pinned unpins them (the icon shows cyan, "Unpin …"); otherwise it pins the unpinned ones. Delete asks first in the bar: "Delete N saved run(s)? Its/Their steps are forgotten." · Delete · Cancel. | as D2 (Signatures' Delete asks the same way) |
| D6 | The Saved runs tab has two sections with the **Signatures section heading's look** (`whSecHeadHtml`: chevron toggle as a bold heading, a dim note "N · newest …"): **Pinned** (by hole type A to Z, then newest, as 085 D5) and **Other runs** (newest first). Both open at first; each folds; the fold is kept while the page is open (not stored). Both headings show even with nothing pinned; an empty section says so in one dim line ("Pin a run to keep it here, at the top." / "Every run you start is kept here."). | 2026-12-10 "then you could have both pinned and saved runs already open (but collapsible)"; named "Other runs" so the section doesn't repeat the tab's name (given to him with the mockup, then "this is better.") |
| D7 | Every run still unfolds in place to its result and steps (085 D6): the chevron at the row's left (`data-hm-rx`, `hmRunRxHtml`), not the row's click. | 085 D6, kept |
| D8 | ~~More… › Saved runs (n) switches to the tab~~ — superseded by D12 (More… goes). | 2026-12-10 "go with your recommendations on the small things to settle", then D11 |
| D9 | **Open** from the Saved runs tab replaces the open run, as today (both stay saved), and switches to the first tab with it. | same |
| D10 | The tab shown is kept in memory only (`hmState().tab`): the panel remembers it while the page is open, never stored. **Done** (085) switches to New run (it already folds Saved runs, D8 of 085). | same |
| D11 | The run's pinned line (`hmSumHtml`) carries the run's actions as small icon buttons (`button.wh-lib`, as the Saved runs bar), each with its name on hover and as its label: **Undo**, **Redo** (D16), **+ Finisher**, **Ship lost**, **Change ships or goal**, **Start over**, **Pin/Unpin**. On a finished run: Undo, Redo, Change (the rest don't apply; its pin is D14). An icon that can't act is disabled (Undo with nothing to undo, + Finisher with five ships, Ship lost with none left, Start over with no steps); + Finisher and Ship lost show cyan while their form is open; Pin cyan when pinned. | 2026-12-10 "undo can be a small icon similar to what we just did on the saved runs. same with add finisher, delete run, done, unpin, etc." |
| D12 | **More… goes.** Its items are the icons of D11; its "Saved runs (n)" is the tab (D1). So D8 becomes: nothing to re-point. | follows from D11 (every item has an icon) |
| D13 | **Done** and **Delete this run** stay as buttons at the bottom (Done the panel's main action, `.mys-primary`), on a finished run as today **and now under a run still under way**. Done on a run under way closes it **without erasing it** (it stays in Saved runs; Open there carries it on), then shows New run with the Hole picker empty, as 085's Done. Delete asks first, in the pinned line, as today (082). | 2026-12-10 "at the bottom we can keep the "done" and "delete" buttons for an incomplete run." |
| D14 | A finished run's pin is a small borderless pin icon at the **top right of its end card** (the line with the result tag and the step count): dim when not pinned, cyan and filled when pinned; a press toggles it. The end card's Pin button goes. | 2026-12-10 "but for completed runs, have the pin be a pin logo top right that is either active or inactive" |
| D15 | Run under way: Pin is in the pinned line's icons (D11); finished run: only the end card's pin (D14). | follows from D11 + D14 |
| D16 | **Redo** beside Undo. Each Undo keeps a copy of the run's log and ship rows from just before it; Redo puts the newest copy back (rows, `H.ships`, the replay, the connection's Mass as Undo does, `hmRunSave`). The copies are in memory only, never stored. Any new change after an Undo drops them (the log no longer ends with the entry the Undo left, compared by object identity and length), as do opening another run, Done, Delete and leaving the run. | 2026-12-10 "just noticed that clicking "undo" cannot be undone." (true on main: `hmUndo` pops the entry and saves) |

## 3. Questions

None open. (D8–D10 were his "go with your recommendations"; D12, D15 follow from his words in D11/D14; D13's "Done on a run under way closes it without erasing it" is how the mockup does it, shown to him with round 6.)

## 4. What changes (where to look, main 8589e26)

- **Panel body** `hmPanelHtml` (~38244): after `hmHeadHtml()`, the tabs (`hmTabsHtml`, new), then either the Saved runs tab (`hmSavedHtml`, new: `hmErrHtml()` + the list) or today's body **without** `hmRunsHtml()` (both branches: the run, ~38245, and the setup, ~38246). `hmRunsOpen` / `H.runsOpen` go; `hmState().tab` ('run' | 'saved', default 'run') replaces them.
  - Tabs: the page's underline tabs `.subtabs-list` / `.subtab-btn` (871–890, the Fit Analyzer's losses tabs), `role="tablist"` / `tab`, `aria-selected`, roving tabindex, ←/→ between them (as the profile's tablist, ~23562). Label "New run" or "This run" (`H.pl`); "Saved runs" plus the count as an `.it-gtag` when there are runs.
  - Clicks: `data-hm-tab="run|saved"` in `hmClick` (~38588); after the repaint focus goes back to the tab (`hmClick`'s `own` focus list, ~38627).
- **The list** replaces `hmRunsHtml` (~38297), `hmRunGroupsHtml` (~38302), `hmRunRowHtml` (~38309), `hmRunOpenHtml`, `hmRunAskHtml` (~38323/38324) in the list. Kept: `hmRunRxHtml` (D7), `hmRunDelAskHtml` (the open run's question in the pinned line and the end card, 082), `hmRunLabel` (aria-labels and the row's hover).
  - Bar: reuse `.wh-lb` / `.wh-ln` / `button.wh-lib` (+ `.dl` for Delete) and `whAskHtml` for the question (as `whListHtml` / `whLActsHtml` / `whLAskHtml` ~36946). Icons: `WH_LI.del` as is; add `WH_LI.open` and `WH_LI.pin` in the same 12 px drawing style (mockup `proto_sr.js` `IC`). Select-all: the global checkbox (rule C).
  - Picked runs: `hmState().sel` (a Set of run ids), pruned of deleted ids on each paint; cleared by Open and by Delete. Pick rule as `whLPick` (~37076): copy the rule into `hmRowPick(ev, id)`, don't call `whLPick` (its state is the Wormholes panel's per-system lists, `whP3`). Wire: in `whWire`'s click handler (~38741) the no-button branch gets `[data-hm-row]` beside `[data-wh-lr]`; its keydown (~38794) the same for Space/Enter.
  - Actions in `hmClick`: `data-hm-la="open|pin|del"`; `data-wh-ask="hm-sdel"` / `"hm-sdel-no"`. Pin calls `hmRunPin(id)` (~37823) per run that needs it. Delete calls `hmRunDel(id)` (~37861) per run, then `H.rs = false; H.delAsk = null` (082's rule: a delete clears Start over?); deleting the open run already ends it (back to the setup).
  - Sections: `hmSecHeadHtml` or a parameter on `whSecHeadHtml` (~36924) for the data attribute (`data-hm-sec="pin|rest"` instead of `data-wh-sec`), so the markup and classes are the one heading. Fold state `hmState().secFold` (Set), not stored.
- **The pinned line** `hmSumHtml` (~38213): the Undo and More… buttons become the icon row (D11), `role="toolbar"`, each icon `button.wh-lib` with the page's own `data-hm` (`undo`, `af`, `lf`, `edit`, `reset`) or `data-hm-pin`, plus `data-hm="redo"` (new). The Start over and delete questions stay where they are (inside the pinned line, 082). **`hmMoreOpen` (~38222) and its `data-hm="more"` branch go** (D12); `ctxMenuOpen` stays for its other users.
- **The end card** `hmEndHtml` (~38460): the row keeps Done and Delete this run, loses `hmRunPinHtml` (D14); the pin goes on `.hm-top` after the step count (`hmEndPinHtml`, new, `data-hm-pin`). `hmRunPinHtml` then has no caller: remove it.
- **Under a run under way** (`hmPanelHtml`, the `H.pl` branch): after `.hm-steps`, the same row, Done (`data-hm="close"`, new) and Delete this run (`data-hm="delcur"`). `close` in `hmClick`: clears `H.run`, `H.pl`, `H.prev`, `H.addF`, `H.lostF`, `H.rs`, `H.delAsk`, `H.redo`, then 085's Done tail (`H.link = null; hmFromLink(whFocus()); H.pick = true; H.tab = 'run'`). Never `hmReset` (that erases a run under way's steps). Hover text: "Close this run (it stays in Saved runs; open it there to carry on) and pick the next hole".
- **Redo** (D16): `hmUndo` (~38497) pushes `{id, log, rows}` copies (deep, taken before the pop) onto `hmState().redo`, then records the log's new length and last entry on the copy; `hmRedo` (new, beside it) checks `hmRedoOk()` (same run, same length, same last entry object), restores, and does Undo's tail (H.ships, hmSave, replay, preview, `hmLinkMass` from the last answer, `hmRunSave`), then re-points the next copy at the restored log. `H.redo = []` in `hmRunLoad`, `close`, `done`, `hmRunDel` of the open run, and whenever `hmRedoOk()` fails. Mockup: `proto_sr.js` round 7.
- **Done** (~38472): `H.runsOpen = false` becomes `H.tab = 'run'` (D10); also `H.redo = []`.
- **Open** (`hmRunLoad`): sets `H.tab = 'run'` (D9).
- **CSS** (3514–3522 and the phone block ~3600): the `.hm-runs li` row rules and `button.wh-sect.hm-rx` go; see section 7.

## 5. UI rules it touches

- **Buttons (rule A):** the pinned line's icons and the bar's icon buttons are panel buttons, the global amber `button` (as Signatures' `.wh-lib`); Delete's red is `.wh-lib.dl`, already on the page. No map-control look. Follows.
- **Panels (rule B):** rows inside the panel on `--panel-2` (the `.wh-lr` look). Follows.
- **Checkbox (rule C):** select-all is the global checkbox. Follows.
- **Tag:** the hole code and the tab's count are `.it-gtag` (faint fill, 3 px corners). Follows.
- **One chevron:** `IT_CHEV` for the row toggle and the section headings. Follows.
- **No button inside a button:** the row is a `div` (role row) with the chevron button inside it, as Signatures' rows. Follows.
- **Phone:** the pinned line's icons are 44×44 on a phone (`.hm-sum button` 3600 + `button.wh-lib{width:44px}` 3609; measured in the mockup at 390 px: seven icons on one line under the run's text, no sideways scroll); the end card's pin 44×44; Done and Delete 44 tall. Tabs, the chevron, the bar's icons (`button.wh-lib{width:44px}` in the phone block, 3609) and rows ≥ 44 px; no sideways scroll at 390 px (mockup: rows 52–55 px). The select-all box is 20 px on a phone, as Signatures' (3610).
- **Subtext / check_subtext:** no new subtext; the empty-section lines are one short dim line each.
- **Drawing cost:** none (no timers, no animation).
- **Colour tokens only:** the picked tint uses `--cyan` mixes already on the page (3580–3581).
- **Tabs** aren't in CLAUDE.md's "one of each" list; this reuses the Fit Analyzer's underline tabs rather than adding a look. The build adds one line to CLAUDE.md's Wormholes section saying the Mass panel has two tabs.
- **One main action per panel:** Done (`.mys-primary`) at the bottom; the icons are plain buttons. The end card's pin is borderless like `button.mys-x` (My Fits' close), not a map control.
- No conflict found.

## 6. Info text it touches

- `whmap#mass` "[Saved runs] Kept in this browser until deleted; pinned first, by type." Still true (Pinned is the first section). The panel is at its 210-word cap; nothing added. **None.**
- `whmap#mass` "[In, out, hot, cold] … + Finisher adds a light ship, kept until it’s needed." Still true: the icon's name is "+ Finisher". Nothing in the panel names More… or Undo. **None.**
- `IT_EX_NOTES`: not touched (Intel).
- WH-01's words ("Delete a saved run you don't need in Saved runs…", 37789 and 4510) still true: the tab is named Saved runs. The warning (`hmErrHtml`) shows on both tabs, so it's in front of you where you delete.

## 7. Reuse, don't add

| Mockup piece (`proto_sr.js`) | In the build |
|---|---|
| `.rv-tabs` + `.subtab-btn` | `.subtabs-list` / `.subtab-btn` (871); new on purpose: one small rule for the panel (`.hm-tabs`: the bottom line under the tabs, margin), since the losses tabs sit on a card edge |
| `.rv-cnt` | `.it-gtag` |
| bar (`.wh-lb`, `.wh-ln`, `button.wh-lib`, `.dl`, `whAskHtml`) | the same, as `whListHtml` |
| `IC.open`, `IC.pin` | new on purpose: `WH_LI.open`, `WH_LI.pin` (nothing on the page draws open or pin at 12 px; `IC.del` is `WH_LI.del`) |
| `.rv-lr` row (panel-2, hover tint, picked tint + edge) | extend the existing selectors: `.wh-lr[data-wh-lr], .hm-rr` (3580) and `.wh-lr[aria-selected="true"], .hm-rr[aria-selected="true"]` (3581); new: `.hm-rr` layout only (flex, 2 lines), since `.wh-lr` is a grid of Signatures' columns |
| `.rv-code` | `.it-gtag` |
| `.rv-to`, `.rv-home`, `.rv-l2`, `.hm-c` colours | `.rv-l2` → `.wh-note`-sized dim line; `.hm-c` + `WH_MASS_CM` as is; new: the far side's 13 px heading line (one rule) |
| `.rv-pm` pin mark | `WH_LI.pin` in a span coloured `--cyan` (one rule) |
| `.rv-x` chevron | `button.it-whp-xb` chevron look (no border), as the row toggle today |
| `.rv-grp` sections | `whSecHeadHtml`'s markup (`.wh-sech`, `button.it-whp-xb.wh-sect`, `.wh-note.wh-secn`) |
| `.rv-none` | `.wh-note` |
| mockup click listeners on `document` | `whWire` / `hmClick` branches (section 4) |
| `IC2.undo`, `.redo`, `.fin`, `.lost`, `.reset`, `.done` | new on purpose in `WH_LI` (12 px, same stroke): undo, redo, finisher (plus), lost (hull struck through), reset; `edit` is `WH_LI.edit`; `done` not built (Done stays a button) |
| `.rv-sb` icon row | `.hm-sum .hm-sb` as is (gap 4 px) + `button.wh-lib`; `.on` (cyan while a form is open / pinned): one rule, shared with the bar's Pin |
| `.rv-bot` | `.wh-acts` as on the end card |
| `.rv-epin` end-card pin | `button.mys-x`'s look (borderless, dim, bright on hover) + `.on` cyan fill; new: its 28 px size and the place in `.hm-top` |
| mockup `hmRedo`, `redoOk`, `hmUndo` wrapper | `hmRedo`, `hmRedoOk` beside `hmUndo`; the snapshot in `hmUndo` itself |
| the round-4 heading (`runsHtml`, `.rv-sec`) | not built (the tabs replace it) |

Leftovers to remove: `hmMoreOpen`, the `data-hm="more"` branch, `hmRunPinHtml`, the `.hm-runs li` row rules for the old buttons (3518–3522 where unused), `.hm-runs .wh-ask{flex-basis}` if the row question goes, `hmRunsOpen`, `H.runsOpen`, `hmRunOpenHtml`, `hmRunAskHtml` if nothing else calls them.

## 8. Stored data both ways

`tvWhMassRuns` keeps its form (`{v: 1, runs}`, `pin` as 085); since the build review a run may carry `shut: true` (D17, section 11): a new optional field, so an older page reads the list as before (it ignores `shut` and reopens such a run on its own, as today) and this page reads an older page's list (no `shut` = not closed). The tab, picked runs and folded sections live in memory only.

## 9. Checks (update `tools/page_checks/wormhole_mass_check.py`)

**The `more(pg, label)` helper (625, 28 uses) and `more_items` (632, 1027) open More…**: rewrite `more` to press the icon with that name (`aria-label` starts with the label; "Saved runs (n)" → the tab; "Delete this run" → the bottom button; "Done" on a finished run → the end card's Done), and `more_items` to list the icons. Cases that assert More…'s items (078 D8, 085 D2: "More… on a finished run says Done") become: the icon row's names during a run and on a finished run. Existing cases that click the old rows move to the tab and the bar: 714/716/734 (`more(pg, 'Saved runs (2)')` then `[data-hm-open]` / `[data-hm-del]` on a row), 778, 842–875 (085 D5/D6: the `runs` toggle, row pin, `li.wh-sub` headings, order, unfold). 085's "no headings with nothing pinned" becomes "both sections with nothing pinned, Pinned says it's empty". New cases, each with a mutant that fails it:

1. Tabs: the panel opens on New run; Saved runs shows the count; the first tab reads This run while a run is open; ←/→ move between them; no Saved runs list inside the first tab.
2. Done (finished or under way) switches back to New run (D10, D13); Open from the Saved runs tab shows the first tab (D9).
3. Picking: click picks one alone; a second click on it drops it; Ctrl-click and a touch tap add; Space on a focused row adds; select-all picks all and clears.
4. Bar: icons disabled with nothing picked; Open only with one (and not the open run); Open loads it and shows the first tab (D9); Pin pins the unpinned picked runs; Pin with all picked pinned unpins them.
5. Delete: asks with the count; Cancel keeps them; Delete removes them from `hmRunsRead()`, clears the pick and Start over?; deleting the open run returns to the setup.
6. Sections: Pinned then Other runs, both open, order as 085 D5; each folds and unfolds; an empty Pinned says so.
7. A row: line 2 has "N steps"; the home side only for a run from another system; the pin mark only on pinned runs; the chevron unfolds result and steps (085 D6) without picking the row.
8. Run view icons (D11): the row's names during a run and on a finished run; disabled states (Undo with nothing to undo, + Finisher with five ships, Start over with no steps); + Finisher / Ship lost cyan while their form is open; Pin cyan when pinned; no `data-hm="more"` anywhere (D12).
9. Done under a run under way (D13): the run stays in `hmRunsRead()` with its log unchanged; the panel shows New run with the Hole picker empty; Open on it from the Saved runs tab carries on from the same step. Delete under it asks in the pinned line.
10. End card pin (D14): off → press → the run is pinned (stored) and the icon cyan; press → unpinned; no Pin button in the end card's row.
11. Redo (D16): Undo ×2 then Redo ×2 restores the log, the steps, `hmRunsRead()`'s copy and the connection's Mass exactly; Redo disabled before any Undo, after a new answer, after Open of another run and after Done; Undo after Redo still works. Mutant: Redo kept after a new answer.
12. Phone (390 px): tabs, chevrons, bar icons, the pinned line's icons, the end card's pin ≥ 44 px; no sideways scroll.

Then `run_checks.py` as usual, `check_ui_rules.py`, `check_html_sinks.py` (new builders escape through `escapeHtml`), the served size.

## 10. Hand test (for the pull request)

With the branch's setup commands and the local server (CLAUDE.md): open the Wormholes tab, the Mass panel on a system with a few saved runs. (1) The panel opens on New run; Saved runs shows the count. (2) Saved runs tab: Pinned and Other runs open; fold each. (3) Click a run: it's picked; Ctrl-click a second; Pin; both move to Pinned. (4) Pick one, Open: it opens on This run. (5) During a run: the icons in the top line (hover each for its name); no More…. (6) Pick two, Delete, Cancel; then Delete: gone. (7) Finish a run, Done: New run with the Hole picker empty. (7a) Start a run, answer two steps, Undo twice, Redo twice: back where you were; Undo, answer: Redo greys out. (7b) Start a run, Done at the bottom: New run; Saved runs → open it: it carries on. (7c) Finish a run: pin it from the end card's top right; it shows in Pinned. (8) At phone width (DevTools 390 px): tabs and icons finger-sized, no sideways scroll.

## 11. Build review (2026-12-10, the build session, main 8589e26)

Main hadn't moved since the plan; every function and line it names matched. `check_plan_sources.py`: 0 problems. The mockup rebuilt from main; `test_redo.py` 0 failed. Two probes on the mockup found what the plan missed:

- **R1, D17 (the owner: "go with your recommendation (option B)").** Done on a run under way didn't stick: `hmOpen` (072 decision 11) opens the newest unfinished run on a connection of the system in focus, so shutting and opening the panel brought the closed run straight back (probe: same run id, tab This run). **D17: Done on a run under way marks it closed in the stored run (`shut: true`); `hmOpen` skips shut runs; Open from Saved runs clears the mark** (and any change saved to the run keeps it cleared). Options he was given: A memory only (back after a reload), B stored mark (picked), C leave it.
- **R2.** Redo compared the run's id, and Start over (or Change → Show the steps) keeps the id with an empty log: after Undo to the start, a new run with another goal still offered Redo, and Redo put an old step from the Roll run into the new Crit run (probe). The build compares the run object and its log array (both replaced by Start over and Show the steps) as well as the length and last entry, and drops the copies in `hmGo` and `hmReset`.
- **R3.** Redo of a final "Gone" answer does what the answer did: asks "Remove the connection?" again and leaves the connection's Mass as the answer left it (Undo's tail would have set it to gone).
- **R4.** While a run is being changed (Change ships or goal, the Carry on screen: `H.prev` set, `H.pl` empty) the first tab reads This run, not New run.
- **R5.** Nothing in the Wormholes panels opens the shared menu once More… goes; the outside press's `.ctx-menu` skip (LESSON #188) stays for a later menu, and its mutant, which needed More…, is retired.

## 12. Sources

Sources: none (no outside facts). Everything here is the page's own code (main 8589e26) and the owner's decisions.
