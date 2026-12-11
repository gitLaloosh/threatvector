# Plan: Signatures without the paste box (Ctrl+V reads at once; Ctrl+A, Ctrl+C, Ctrl+Z; Shift+click ranges; a Paste icon)

Status: BUILT as v2026.12.11.2 (build queue 091, branch 091-sig-paste; see "Built" at the end). Queued 2026-12-10 at the owner's "yes"; built after 088. D11 (Shift+click ranges) added 2026-12-10 after queueing, at his request, before any build had taken it. Read against main 8589e26 (v2026.12.10.1). Backlog: "Wormholes System panel: Signatures without the paste box" ([[dscan-backlog-12]]). Mockup: `sig_paste_mockup.html` (scripts in Project `claude/roadmap/sig-paste-mockup/`).

## 1. What the owner asked

- [stated] 2026-12-10 (screenshots of the Signatures section and of other mappers' signature lists, as reference only): "can we get rid of the input box and treat the list area like it's the input itself?"
- [stated] 2026-12-10: "support ctrl+a, ctrl+c, ctrl+v"
- [stated] 2026-12-10, to the 7 questions below: "go with your recommendations on all 7"
- [stated] 2026-12-10, after queueing: "did we add support for shift+click and ctrl+click for selecting ranges and multiples? if not, let's add that as well."

The other mappers' screenshots are reference for what the feature does only (preferences, 2026-11-12): nothing of their look is copied; the design below is the page's own.

## 2. Decisions

| # | Decision | His answer |
|---|---|---|
| D1 | The box goes: no "Paste a new scan" toggle, no textarea, no Read scan in the normal view. **Ctrl+V reads the scan at once** into the system in focus, through `whScanApply` as today (Lazy update still asks before removing; the result line with Undo stays). | his request |
| D2 | **Where Ctrl+V works:** anywhere on the Wormholes tab while it shows, except in a text field (input, textarea, select, contenteditable), where the field takes its own paste. | Q1 "anywhere on the Wormholes tab" (recommended) |
| D3 | **Text that isn't a Probe Scanner list:** with the focus in the System panel's Signatures section (or from the Paste icon) the error shows in the result line, reworded for Ctrl+V; anywhere else on the tab it's ignored quietly (no message, nothing changes, the browser's paste goes on). | Q2 (recommended) |
| D4 | **Phones (no Ctrl+V):** a Paste icon in the list bar, before Copy, Edit and Delete, always on (the others stay off until something is selected). It reads the clipboard with `navigator.clipboard.readText()`. If the browser refuses or has no clipboard read, the page's own box opens as the fallback, with one line: "This browser didn’t let the page read the clipboard. Paste the list here, then Read scan." After a read (or its chevron), the box goes again. | Q3 "open the old box as a fallback" (recommended) |
| D5 | **Ctrl+A** with the focus in a list selects every row (the select-all box's job, `whLAll`), in Signatures **and Connections**; the page's text isn't selected. **Ctrl+C** with the focus in the Signatures list and rows selected copies them in the game's format (the copy icon's job); with nothing selected, or text highlighted with the mouse, the browser's own copy happens. No Ctrl+C in Connections (it has no copy). | his request; Q4 Connections: yes |
| D6 | **Ctrl+Z** undoes the last paste (`whSgUndo`, one step, as the Undo button), outside text fields, menus and the panels over the map (`.wh-pop`: Mass, Share, Types keep their own keys); a second Ctrl+Z does nothing; a toast "Undone: …". | Q5: yes |
| D7 | **A folded Signatures section unfolds** to show the result of a paste; **a closed System panel opens** (the same reason: the result must be seen). | Q6 (recommended) |
| D8 | **The wrong-system warning** (059 Q2, "Focused system + warning": "Goes to X; you’re in Y.", shown under the box before Read scan) can't come before a read any more: it moves to the result line after the read, as "Read into X; you’re in Y." above "Updated … · added … " and Undo. | follows from D1 (said to him with the 7 questions) |
| D9 | **An empty system:** "No signatures kept for X." becomes the bar's text, with the Paste icon, and under it a paste area (focusable, `tabindex=0`; a click focuses it): "Paste the Probe Scanner list" / "In the game: Ctrl+A, Ctrl+C in the Probe Scanner, then Ctrl+V here." (on a phone: "… then the paste icon above."). | his request ("treat the list area like it's the input") |
| D10 | Mockup made; logged and planned now (backlog-12). | Q7 (recommended) |
| D11 | **Picking rows, Signatures and Connections** (one rule, `whLPick`), as 090's access list picks members: a click picks one (a second click on the only one picked lets go: as today); **Ctrl+click** (Cmd on a Mac) adds or drops one (as today); **Shift+click picks the range** from the last row clicked to this one, in the list's order as shown (as sorted), replacing what's picked; **Ctrl+Shift+click** adds that range to what's picked; Shift+click with no row clicked yet picks that one and makes it the anchor. The anchor is the last row clicked without Shift (or Ctrl+clicked), per list, forgotten when the focus moves to another system. A tap and Space/Enter add or drop one, as today. A Shift+click doesn't select the page's text. Today Shift+click adds or drops one, like Ctrl. | his request ("shift+click … ranges", "ctrl+click … multiples": Ctrl+click already worked) |

| D12 | **Saved runs too** (the build review, 2026-12-10): 088 copied `whLPick`'s rule into `hmRowPick` for the Mass panel's Saved runs, so ranges were asked about there: Shift+click ranges apply to Saved runs too, in the order shown across Pinned and Other runs (folded sections left out), through one shared helper. Ctrl+A, Ctrl+C and Ctrl+Z stay out of the Mass panel. | [stated] 2026-12-10 "yes and yes" (go-ahead, and yes to the recommendation) |

Note on Q4 and Q5: the question text gave no "(recommended)" mark for these two; taken as yes and yes, and said so to him in the reply that sent this plan; he answered that reply with "yes" (queue it) and didn't change them.

## 3. Where to look (main 8589e26, index.html)

- `whSigSecHtml` ~36994: the section (heading with Lazy update, `whPasteHtml`, `whLazyAskHtml`, `whSgResHtml`, `whSgListHtml`).
- `whPasteHtml` ~37000, `whPasteTgHtml` ~37007: the box and its toggle. Keep both, used only while `P.fb` (D4).
- `whSgResHtml` ~37009: add the D8 warning line (`.it-whp-bs`, as the old warning) when `P.res.away`.
- `whSgListHtml` ~37014: the empty case (D9) instead of the `wh-note`.
- `whListHtml` ~36955, `whLActsHtml` ~36959: the bar. Give an act tuple a third item "always on" (`['paste', PASTE_TIP, 1]`) so `whLActsHtml` leaves it enabled, instead of a special case; Signatures' acts become paste, copy, edit, del. On a phone the bar doesn't fit four 44 px icons and "Selected: 0 of 8" (measured in the mockup at 390 px: Delete wraps), so "Selected: " is in its own span hidden under 600 px ("0 of 8" stays, the span's line keeps `title="Selected"`).
- `WH_LI` ~36945: add `paste` (a clipboard: board, clip, two lines; 12×12, stroke 1.3, as copy/edit/del; the mockup's `PASTE_SVG`).
- `whLAct` ~37089: `paste` → `readText()` then the read (D4); its copy branch's line builder becomes `whSgCopyText(rows)`, used by the icon and Ctrl+C.
- `whScanRead` / `whScanApply` ~37158: unchanged for the fallback; the new read is one function (the mockup's `spRead(text, loud)`): system in focus (none → toast "Pick a system first: a paste goes to the system in focus."), quiet return on non-scan text when not loud, open the panel (`whPnSet('sum', true)`), unfold (`whS.secs.sigs = true; whSecSave()`), `whScanApply`, the reworded error ("Nothing in that looks like the Probe Scanner’s list. In the game: the Probe Scanner, Ctrl+A, Ctrl+C, then Ctrl+V here."), `res.away`, `whPnRedraw()`, focus: the Lazy question's buttons if it asks (`whAskFocus`), else, if the focus was in the panel, the first row (or the paste area, or the Paste icon).
- `whWire` ~38740: the three document listeners next to 065a's Delete key listener (~38819, the same "tab shown, not in a field" tests): `paste`, `keydown` (Ctrl/Cmd+A, Ctrl/Cmd+Z; not with Alt or Shift), `copy`. The list region is `#whPnSum .wh-sec` or `#whPnSum .wh-cnw` only: 088 (Saved runs) reuses `.wh-sec` and the list look in the Mass panel, which keeps its own keys.
- `whLPick` ~37076 (D11): today `add = ctrlKey || metaKey || shiftKey || keydown || touch/pen`. New: with Shift (mouse, not a tap or key) and an anchor still in the list, the rows between (the list's rows as drawn, `#whPnSum [data-wh-lr]` of that list, in DOM order) replace the selection, or are added with Ctrl/Cmd; else as today, and the row becomes the anchor (`P.anc = {k, key}`). A `mousedown` with Shift on a row (not on an input, select, button or link) is `preventDefault`ed so no text gets selected. If 088 reuses `whLPick` for Saved runs, its list gets ranges too: check 088's code and the owner if that's unwanted.
- `whP3Blank` ~36916: add `fb: false` and `anc: null`.
- CSS ~3570: `.wh-paste` stays (fallback). New: `.wh-sgdrop` (+ `b`, `:focus-visible`), `.wh-lnw` (phone), `.wh-sgkb` / `.wh-sgph` (desktop / phone hint). Phone 44 px: `button.wh-lib` already 44 (~3609).

Build after 088: 088 changes the Mass panel and may touch `whListHtml`/`whLActsHtml` (its Saved runs list is "like Signatures"). Re-read both as 088 leaves them before building.

## 4. UI rules it touches (CLAUDE.md "UI rules", check_ui_rules, check_subtext)

- **Empty states** ("the same fill, dim text, no dashes"): the paste area is `--panel-2`, dim text, no border, no dashes. Its focus: a text field's (cyan edge + `--accent-ring`), since it is where a paste goes.
- **Buttons:** the Paste icon is `button.wh-lib` like Copy/Edit/Delete (amber when on), 28 px, 44 px on a phone. No new button look.
- **Text field:** the fallback is the page's own box (monospace paste box, as now).
- **Phone:** 44 px targets; nothing scrolls sideways at 390 (mockup: 132 checks, 0 failed); the bar stays on one line (the "Selected:" span, §3).
- **Subtext:** the hint lives in the empty state and the icon's title; the rest in ⓘ (§5).
- **No button inside a button; colour tokens only; drawing cost:** no timers, no animation.
- **Keys:** new page-wide keys are Ctrl+V (Wormholes tab), Ctrl+A / Ctrl+C (System panel lists), Ctrl+Z (Wormholes tab, outside fields and panels over the map). Nothing else on the page uses them (searched `ctrlKey`/`metaKey`: only `whLPick`'s Ctrl-click and the map's Ctrl+wheel). Cmd on a Mac through `metaKey`. Shift+click in the lists becomes a range (D11), the same as 090's access list and as file lists.
- No conflict found.

## 5. Info text it touches

`CARD_INFO.whmap`, "[Signatures]" (~4086, 60 words; `whmap` is at its cap, 420 of 420). New, 59 words:

> [Signatures] Copy the game's Probe Scanner list (Ctrl+A, Ctrl+C), then Ctrl+V on this tab (phone: the paste icon) for the system in focus. Colours follow the game's signal. In the list: Ctrl-click adds, Shift-click a range, Ctrl+A all, Ctrl+C copies, Ctrl+Z undoes a paste. Lazy update on: a paste is the whole list; missing signatures go after you confirm.

Dropped to fit: "signatures and anomalies", "Type sorts as the game does", "to copy, edit or delete" (the bar shows it). Re-count with check_subtext at the build. Nothing in `IT_EX_NOTES` (Intel's paste is not this). METHODOLOGY.md / CLAUDE.md: no line names Read scan or "Paste a new scan" (searched).

## 6. Stored data

None new: `tvWhSigs` and `tvWhSecs` as they are (unfolding writes `sigs: true` through `whSecSave`, as the heading does). `P.fb` is memory only. Safe both ways.

## 7. CCP's DLA

Not touched: nothing leaves the browser; the clipboard is read only on the user's paste or press.

## 8. Reuse, don't add

| Mockup piece | The page's own | New on purpose |
|---|---|---|
| Paste icon | `button.wh-lib`, `whLActsHtml` (an "always on" act) | `WH_LI.paste` drawing: no clipboard icon exists |
| Bar on a phone | `.wh-lb`, `.wh-ln` | `.wh-lnw` (one rule): four 44 px icons don't fit beside "Selected:" |
| Empty paste area | `--panel-2`, `.wh-note`'s dim text | `.wh-sgdrop`: no focusable empty target exists; follows the empty-state rule |
| Phone / desktop hint | — | `.wh-sgkb`, `.wh-sgph` (two display rules) |
| Wrong-system and error lines | `.it-whp-bs`, `whSgResHtml` | — |
| Fallback box | `whPasteHtml`, `whPasteTgHtml`, `whScanRead` unchanged | `P.fb` (state) |
| Select all / copy / undo | `whLAll`, `whLAct` copy (→ `whSgCopyText`), `whSgUndo`, `whMsg` | — |
| Ranges (D11) | `whLPick` (changed in place), `whLFocusRow`, `whPnRedraw` | `P.anc` (state); one `mousedown` listener (no text selection on Shift+click) |
| Key listeners | 065a's Delete listener pattern (tab shown, not in a field) | three listeners |
| The read | `whScanApply`, `whPnSet`, `whSecSave`, `whPnRedraw`, `whAskFocus` | one function (the mockup's `spRead`) |

## 9. Checks

`tools/page_checks/wormhole_sigs_check.py`: its `paste()` helper (~65) and four cases (~89, ~92, ~100, ~207) use the box. The helper becomes a paste event on a list row (`new ClipboardEvent('paste', {clipboardData: dt, bubbles: true})` with a `DataTransfer` holding the text; the listener reads `ev.clipboardData`). Changed cases:
- ~89: with nothing kept, the paste area and the Paste icon show, no box (was: the box open).
- ~90: the wrong-system warning shows after a read, in the result line (was: under the box).
- ~92: unreadable text in the section → the new how-to; nothing kept (was: the box open with the text kept).
- ~100: after a good read there's no box and no toggle.
- ~207 ("a rewrite replaced the paste box being typed in"): the same test on the fallback box (open it via a refused Paste icon).

New cases (each with a mutant that makes it fail):
1. Paste on a row reads at once (rows, "added N"); focus stays in the list. Mutant: the listener ignores non-editable targets.
2. Paste with nothing focused, and on the map, reads it; a closed System panel opens. Mutant: no `whPnSet`.
3. Paste in a text field (Notes) is the field's own; Signatures unchanged. Mutant: no field test.
4. Non-scan text in the Signatures section → the error; on the map → nothing (no result line). Mutant: loud always.
5. A folded section unfolds and shows the result. Mutant: no unfold.
6. Wrong system: "you’re in" in the result line. Mutant: no `away`.
7. Lazy update on, 2 missing → the question (unchanged behaviour through the new path).
8. Ctrl+A on a row selects all (8 of 8), `getSelection().isCollapsed`; in Connections all connections; on the empty paste area nothing. Mutant: no `preventDefault`.
9. Ctrl+C with 2 selected → the game's format, 2 lines (the `copy` event's `clipboardData`); with none selected the event isn't cancelled. Mutant: copies all rows.
10. Ctrl+Z after a paste → back; a second does nothing; inside the Mass panel it does nothing. Mutant: no `.wh-pop` test.
11. Paste icon: `readText` stubbed to resolve → read; stubbed to reject → the box opens with its line; Read scan reads and the box goes. Mutant: no fallback.
12. Another tab in front (Intel): a paste doesn't touch Signatures. Mutant: no "tab shown" test.
13. Phone 390: the bar on one line; every Signatures control ≥ 44 px; no sideways scroll.
14. Ranges (D11): click row 2, Shift+click row 5 → rows 2–5; Shift+click row 3 → 2–3 (same anchor); Ctrl+click adds and drops one; Ctrl+Shift+click adds a range; a plain click → one; Shift+click upwards; Shift+click with no anchor → that one; after sorting by Signal the range follows the shown order; the same in Connections; no page text selected after a Shift+click; Space and a tap still add one. Mutants: Shift treated as Ctrl (today's rule); the range from the data's order instead of the shown order; no `mousedown` guard.

One real-keyboard case (Ctrl+V with Chromium's clipboard granted) needs an http origin, as the mockup's `snap_sp.py` (it serves the file on 127.0.0.1); add it only if the check runner already serves pages, else keep the synthetic events.

Usual: `run_checks.py --auto` and `--served`, `check_subtext`, `check_ui_rules`, `check_html_sinks` (the new HTML goes through `escapeHtml` as in the mockup), `check_pii`, the page-size check.

## 10. Hand test

Switch to the branch and start the local server:
In your clone's folder (`git status` first: uncommitted changes can stop `git switch`):
```
git fetch origin
git switch 091-sig-paste
git pull
python -m http.server 8000
```
(On Windows `py -m http.server 8000` if `python` isn't found.) Open http://localhost:8000/, Wormholes tab. Ctrl+C stops the server. Afterwards: `git switch main` and `git pull`.

1. A system with signatures: in the game, Probe Scanner, Ctrl+A, Ctrl+C; in the browser click a signature row, Ctrl+V. The list updates at once; the result line shows with Undo. Ctrl+Z → back as before.
2. Click the map (no panel field focused), Ctrl+V: the same. Close the System panel first: it opens with the result. Fold Signatures first: it unfolds.
3. Type in Notes, Ctrl+V a scan: it goes into Notes only.
4. Ctrl+V a chat line on the map: nothing happens. Click a signature row and Ctrl+V it: the how-to shows.
5. Click a row, Ctrl+A: all selected. Ctrl+C, paste into the game's chat or a text editor: the rows in the game's format. Ctrl+A in Connections: all selected.
5b. Click a signature, Shift+click one four rows down: those five are picked, no text highlighted. Ctrl+click one inside: it drops. Ctrl+Shift+click further down: that range is added. Sort by Signal and Shift+click again: the range follows the new order. The same in Connections.
6. Select a system you're not in (Use my game location or Intel on), paste: "Read into X; you’re in Y."
7. A system with no signatures: the paste area shows; click it, Ctrl+V.
8. Phone (Chrome on Android): copy a scan text, tap the paste icon. Chrome asks to allow the clipboard once (UNVERIFIED below); allow → read. Deny → the box opens; paste into it, Read scan.

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| A user's Ctrl+V fires `paste` (with `clipboardData` text) at a focused non-editable element (a `tabindex=0` div, a button) and at `body` with nothing focused | live answer seen myself: Playwright 1.63.0's Chromium 158.0.8127.107, a test page with a document `paste` listener, real key presses | 2026-12-10 | verified (Chromium) |
| Ctrl+A's `keydown` can be cancelled on a focused non-editable element so the page's text isn't selected (`getSelection().isCollapsed`); `ev.key` can arrive as "A", so compare lower-cased | live answer seen myself: the same Chromium, a test page | 2026-12-10 | verified (Chromium) |
| Ctrl+C fires `copy` at a focused non-editable element; `preventDefault` + `clipboardData.setData('text/plain', …)` puts that text on the clipboard | live answer seen myself: the same Chromium, read back with `readText` | 2026-12-10 | verified (Chromium) |
| The whole flow in the page (paste on rows, body, the map, a field; Ctrl+A in both lists; Ctrl+C; Ctrl+Z; the Paste icon allowed and refused → fallback; Shift+click / Ctrl+click / Ctrl+Shift+click picking) | live answer seen myself: the mockup's `snap_sp.py` in the same Chromium, clipboard granted on 127.0.0.1 (refused: no grant), 132 checks, 0 failed | 2026-12-10 | verified (Chromium) |
| A `mousedown` with Shift that is `preventDefault`ed starts no text selection, and the click still arrives (with `shiftKey`) | live answer seen myself: the same Chromium, `snap_sp.py` ("Shift+click selects no page text", the range checks) | 2026-12-10 | verified (Chromium) |
| `navigator.clipboard.readText()` works only in a secure context and rejects with `NotAllowedError` when reading isn't allowed (threatvector.space is HTTPS) | https://developer.mozilla.org/en-US/docs/Web/API/Clipboard/readText (MDN, Mozilla's documentation: a secondary source for Chrome; backed for Chromium by the live answer above) | 2026-12-10 | verified (Chromium); secondary for others |
| Chrome on Android asks the user to allow the clipboard read the first time (a `clipboard-read` permission) | secondary only (MDN's page, no per-browser text) | 2026-12-10 | UNVERIFIED: hand test step 8 on his phone |
| Safari (iOS/macOS) shows a "Paste" callout the user must press before `readText` resolves; Firefox 125+ a paste popup | secondary only | 2026-12-10 | UNVERIFIED: no Safari or Firefox here (the owner doesn't have them); the fallback box covers a refusal |
| Cmd+V / Cmd+A / Cmd+C on a Mac reach the same events with `metaKey` | secondary only | 2026-12-10 | UNVERIFIED: a Mac user's hand test (none known); the code checks `ctrlKey || metaKey` |

## Built

v2026.12.11.2, build queue 091, branch `091-sig-paste` (from main fb6331c, after 088). The build review (2026-12-10) found the plan current: 088 changed none of the code it names (only its line numbers moved). The owner: "yes and yes" (the go-ahead, and D12).

Where the build differs from the plan:
- **The read is `whSgPaste`**, not the plan's `whSgRead`: that name was already the stored signatures' reader (`whSgRead(sys)`), and a second definition replaced it.
- **Every dialog and menu keeps its own keys** (`whKeyOff`: a text field, `[role=dialog]`, `[role=menu]`, `.ctx-menu`, `.wh-menu`), for all four keys. The plan kept only Ctrl+Z out of the panels over the map; a paste or Ctrl+A aimed at a dialog (the Mass, Share, Add and Types panels, the profile) now stays the dialog's.
- **The wrong-system line is set in `whScanApply`** (`P.res.away`), so the fallback box's Read scan gets it too; the box no longer shows 059's warning before the read.
- **"Selected: " is in its own span in both lists** (`whListHtml`), not only Signatures', so Connections' bar follows the same phone rule.
- **After a paste in the list the focus stays on the row it was on** (else the first row, the paste area or the Paste icon); the mockup's one selector found the Paste icon first.
- **Ranges are one helper, `whPickRule`**, used by `whLPick` and 088's `hmRowPick` (D12); the anchor is `P.anc` per list (blank for each new system, `whP3Blank`) and `H.anc` for Saved runs (folded sections left out of the range).
- **No document click listener for the paste area**: a `tabindex=0` element takes the focus on a click by itself. The Shift mousedown guard is on the tab's element, not the document.
- **The check sees text selection at mouseup**: without the guard, a Shift+click selects text from the last caret, and the click's redraw then wipes it, so checking after the click never caught the guard's mutant.

Checks: `wormhole_sigs_check.py` (paste events in place of the box; `key_cases` for cases 1–12, the phone bar for 13, `range_cases` for 14; 14 new mutants) and `wormhole_mass_check.py` (Saved runs ranges; 2 new mutants, 2 re-pointed at `whPickRule`). The mockup, rebuilt from fb6331c: 132 checks, 0 failed. Info text: `whmap` [Signatures] as section 5 (59 words). Page sizes (gzip -9): source 1,131,037 bytes, served 724,607.
