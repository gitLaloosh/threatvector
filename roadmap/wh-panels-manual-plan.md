# Plan: Wormholes tab, a click on a system no longer opens or swaps a panel

**Status: BUILT as 137, v2026.12.29.5** (branch `137-wh-route-send`), together with `wh-route-send-plan.md`. Written by a research session against main 67b47a2 (v2026.12.29.3). No questions open. Part 1 of one item with `wh-route-send-plan.md`, which has the mockup.
**Built as planned.** `whPnSet` lost its second argument (nothing passes it any more). The wide-window cases run at 1440 px only: at 760 px the open panel covers the systems.

## 1. What was asked
- [stated] 2026-12-29 "currently if i select the routes view and then click on a new system in the map, the system info activates and the routes view is hidden. i'd like to get rid of the system info view automatically activating when you click on a system. instead, let the user open/close them manually."
- This replaces 056's Q3 (2026-11-15, [stated] "Yes, a click opens it (Recommended)").

## 2. Cause
The canvas's pointerup in `whWire` (index.html ~42262): `else{ if(!M.selMode && whS.open !== 'sum') whPnSet('sum', true); whSelect(d.hit); }`. One panel shows at a time, so opening System shuts Routes. The pick is also saved (`tvWhPanels`), so Routes stays shut after a reload.

## 3. What to build
- **P1** That line becomes `else whSelect(d.hit);`. A click only moves the focus (the corner brackets, the way from Home, System's button title). Whatever panel is open stays; if none is, none opens. With System open, it shows the clicked system, as today.
- **P2** `whSelect` (~37337) clears `S.pn.sum` only, not all of `S.pn`. **Found while trying P1:** with Routes now staying open, each click rewrote its body and wiped a half-typed "Pin a system" name. Routes doesn't depend on the focus, so it needs no rewrite; `whPanels` still redraws it when its rows change.
- **P3** Unchanged: the two buttons at the top left open and shut the panels; one at a time; remembered; right-click's menu; Select mode; a drag; + Add.
- **P4** The comments naming the old rule: `whPnSet` ("and a click on a system") and the pointerup line.
- Not touched: a paste still opens System to show its result (Q1, answered), Pin route and Routes from here, which still open Routes (Q2, answered).
- A browser that saved System as open because of a click opens with it once more, until its button is pressed. No stored form changes; safe both ways.

## 4. Info text it touches
`whmap` [Focus and adding] is wrong after P1, and `whmap` is at its cap (527 of 527 words). Same length:
- was: "Click a system for the System panel (its button, top left): class, effect and its numbers, …"
- new: "Click a system to focus it. System (button, top left) shows class, effect and its numbers, …"

Others: none (`whmap#types` and `whmap#sites` say "the system in focus", still true). METHODOLOGY.md ~782 ("a click on a system opens it") and CLAUDE.md ~755 ("Only the map's own click on a system opens it") change too.

**UI rules it touches:** none broken. No new control, class or colour. Phone: with no panel opening, the sheet no longer covers the map on a tap. The Intel example isn't affected. **Reuse:** nothing new. **Long lists:** none.

## 5. Checks
P1 was run on a scratch copy of main on 2026-12-29.
- `wormhole_layout_check.py` fails on purpose: its "a click opens it" case at 1440, 760 and 390 px, and its mutant "a click not opening it", whose line is gone. Turn both round: a click focuses the system and leaves System shut; the mutant puts the old line back. Fix its docstring.
- New cases there, each with a mutant: Routes open, two clicks: Routes still open, `tvWhPanels` still `rt`, the focus moved (wide; on a phone the sheet covers the systems); System open, a click: it shows the new system; a half-typed pin name survives a click (mutant: `S.pn = {}` back in `whSelect`).
- No other failures: with P1 alone, `wormhole_{routes, sigs, tab, menu, ends, lines, look, remove, tree, filter}_check` ended with 0. P2 was tried by hand-driven clicks only (the typed name survives); the build runs it through the checks.
- `check_subtext.py` passes at 527 words with the new wording.

**Carrying cost:** (1) about half a minute on a full run (ESTIMATE: three cases, two mutants); (2) under 100 bytes served (ESTIMATE); (3) no added lines in CLAUDE.md, LESSONS_LEARNED.md or tools/README.md; (4) later features: a map click never opens a panel.

## 6. Open questions
- **Q1 ANSWERED** Ctrl+V of a Probe Scanner list with Routes open (or nothing open) opens System to show the result: keep. [stated] 2026-12-29 "fair", to "I'd keep that, because the result shows there."
- **Q2 ANSWERED** Right-click → Pin route and Routes from here open Routes, hiding System: keep both. [stated] 2026-12-29 "sounds good for now".
- **Q3 ANSWERED** A mockup: yes, with the route sending. [stated] 2026-12-29 "i think we'll need a mockup given my last response."

## 7. Hand test
Its four steps are the first four of `wh-route-send-plan.md` section 9.

## Sources
Sources: none (no outside facts). Everything above is the page's own code, the owner's words or a run of the change.
