# Wormholes Mass panel redesign — build plan

Status: PLAN READY 2026-12-03 (research session; written against main 584f22b, v2026.12.03.3). QUEUED 2026-12-03 (the owner: "yes") as build queue 078: `claude/build-queue/078-mass-redesign.md`. IN BUILD 2026-12-03 (branch 078-mass-redesign; D16, D17 added at the build review).

Backlog: [[dscan-backlog-10]] "Wormholes Mass: a red border on the current step's box when the jump isn't safe", widened the same day to a redesign of the whole Mass panel ("Crit or roll a hole"). Mockup: Project doc folder `claude/roadmap/mass-redesign-mockup/` (README there; build `build_mr.py <repo>/index.html mass_redesign_mockup.html`, check `test_mr.py`, 678 checks 0 failed). **The design to build is layout F** (the mockup opens on it); layouts A–E are the earlier rounds, kept for comparison only.

## 1. What the owner asked

- [stated] 2026-12-02: "add a backlog item. put a red border around the current step box when the jump is not safe. (for the mass button)"
- [stated] 2026-12-03: "the tool often feels like it adds a lot of trips in smaller ships to avoid risk. that's fine but we should make it more obvious with some color coding."
- [stated] 2026-12-03: "take some time to think about a re-design of the UI for it. give me various options and really focus on making the UI clean. bring information they need to know to the forefront. keep info to the point but give them access to the details."
- Round 2, [stated]: "i'd like to see an option that separates the two options rather than nesting one inside the other."

## 2. What main does today (584f22b)

The Mass panel is the Wormholes tab's `.wh-pop.hm-pop[data-pop="mass"]`, drawn by `hmPaint` → `hmPanelHtml` (index.html ~38001). Setup: hole select, "It says now" / "Goal" / "Finish in" selects, ship rows with a Finisher checkbox, Show the steps. A run: `hmSumHtml` (pinned line with five buttons: Undo, + Finisher, Ship lost, Change, Start over), Saved runs fold, `hmStepsHeadHtml` (grey "Steps · about …"), the done list, `hmStepNowHtml` (the step box `.hm-now`, the wait note, `hmRiskHtml` → `hmFastHtml` / `hmSlowHtml` / `hmFinAltHtml` amber notes with the alternative as a long button inside), "Then Show Info on the hole: what does it say?", `hmAnsHtml` (2×2: More than 50%, Less than 50%, Less than 10%, It's gone), the "What's next" fold (`hmBranchesHtml`). The faster risky step (`st.fast`) is offered only when the safe plan takes `WH_MASS_SLOW_MS` (30 min) or more. Measured (mockup "Today"): the last answer's bottom sits 600 px down the panel at 1440 in the "safe but slow" scene, 743 px on a phone (the sheet shows 356 px).

## 3. Decisions (the owner's words; all 2026-12-03)

- **D1 Layout: two ways side by side.** "E: two ways side by side (Recommended)". Whenever there's a choice, each way is its own card; never one inside the other (round 2 quote above).
- **D2 Risk kinds: both red, different words.** "Both red, different words (Recommended)": "Risky · can strand" (a ship could be left on the far side) and "Risky · can close early" (closes on the last jump in: everyone home, not crit). Amber stays for slow.
- **D3 The faster way whenever it exists.** "Whenever a faster way exists" (not only past 30 min). The safe card's tag reads "Safe · slow" only when its plan takes 30+ min (session's choice: keeps "slow" meaning slow).
- **D4 Phone: taller sheet during a run.** "Taller during a run (Recommended)": the sheet up to 90% of the map while steps show; setup keeps today's height.
- **D5 Next step under each answer.** "Yes, under each answer (Recommended)"; replaces the What's next fold; an answer the possible holes rule out says "not expected".
- **D6 The gauge at the top, always.** "At the top, always". Its look was then redesigned by the owner (D9).
- **D7 The new setup.** "Yes, the new setup (Recommended)": one-tap choices, a Finisher chip per ship, the estimate before you start.
- **D8 Undo + More….** "Undo + More… (Recommended)": + Finisher, Ship lost, Change ships or goal, Start over, Saved runs (n), Delete this run go behind More… (the shared `ctxMenuOpen`, 076).
- **D9 The gauge.** After two rounds the owner couldn't read (a tonnes ruler; a four-step ladder): "i'm not a fan of "gone" being a chunk of the bar. I'd place it more like a threshold at the very end. "gone" and "fresh" would be the two extreme ends of the spectrum, right? teal would match the color of the status for a hole that is brand new and >50% status, amber is <50%, red is <10%. let's try having three sections colored as i just described. current range can be denoted without a solid forecolor, just use that range's background color and place markers to represent the range (maybe something similar to the pilot dossier's fight card how it marks ranges on the graph ...) you dont need a solid bar of color like a pill in the middle of it." Then: "make the 10% portion of the bar actually 10% of the width. human brains like proportion. <50% should only represent 40% of the bar." Then: "flip the bar so gone is on the left please."
- **D10 The answers match the bar.** "i do like the buttons matching. also change the text of the >50%, <50%, <10% to match the in-game color so it just pops for the user." Order Gone, < 10%, < 50%, > 50%; words "> 50%" teal, "< 50%" amber, "< 10%" red, "Gone" grey. Colours: "the colors you are using are fine." Breaking UI rule A for these four buttons: "appreciate the call out on this. i do believe it's worth breaking the rule in this case."
- **D11 Status line.** "Says more than 50%" → "Status: <status with color based on status> Trips Remaining: <N-N> Time: N-N min with polarization", then "Jumps remaining" ("sure, your suggestion works.": the count is jumps; a round trip is two).
- **D12 Answer heading.** "Then Show Info on the hole. It says:" → "Status after your trip:", then "Status after this jump:" (same answer).
- **D13 No "should say" sentence.** "Next, Show Info should say less than 50%" doesn't seem necessary if we have the "After" portion of the bar." Kept (session's choice, said to him): one red line when a row can close the hole ("This jump can close it." / "The way back can close it.").
- **D14 Setup order.** "actually let's change the order of the hole status buttons during setup to match the other areas." → < 10% · < 50% · > 50% · Fresh, words in their colours.
- **D15 The red border (the original item)** is covered: a risky way's card has a red top edge and border; a safe one cyan; a slow one amber.

Added at the build review (build queue 078, 2026-12-03; the build session found `hmNext` offers `st.fast` for nearly every safe step and nothing compared its plan with the safe one; the connection list kept "> 50%" white):
- **D16 The faster card only when it is faster.** [stated] "sounds good" to: show the second card only when the faster way's plan (`hmPreview(pl, true)`) takes fewer jumps or less time than the safe one's; otherwise one card. This narrows D3.
- **D17 "> 50%" cyan in the connection list too.** [stated] "your recommendation is fine": one status, one colour on the Wormholes tab (`.wh-lr.cm0` and `.hm-c.cm0` both `--cyan`). This replaces 4c's "inside this panel only".

## 4. What to build (delivery: one pull request)

Only the drawing changes. `hmNext`, `hmApply`, `hmPreview`, `hmPoss`, the saved runs (`tvWhMassRuns`) and the rows (`tvWhMass`) keep their logic and stored forms; no new storage key.

### 4a. The run (replaces `hmSumHtml`, `hmStepsHeadHtml`, `hmStepNowHtml`, `hmRiskHtml`, `hmSlowHtml`, `hmFastHtml`, `hmFinAltHtml`, `hmBranchesHtml`)

Top to bottom:
1. **Pinned line** (`hmSumHtml`, still `.hm-sum`, sticky): `<b>code</b> here ↔ there · Crit|Roll, end in X` and two buttons, **Undo** and **More…** (`aria-haspopup="menu"`, opens `ctxMenuOpen({name: 'This run', items, opener})` with the items in D8, each calling the existing action; + Finisher hidden when the run has 5 ships or is done; Ship lost hidden when done). WH-01 (`hmErrHtml`) and the Start over ask stay where they are.
2. **The gauge** (new `hmGaugeHtml(pl, st)`), section 5.
3. **Status line** (D11): `Status: <b class="hm-c cmN">> 50%</b>` (or "Fresh"), `Jumps remaining: <b>4–6</b>`, `Time: <b>7–9 min with polarization</b>` (`hmPvTxt`, `hmPvTimeTxt`). With two ways (4a.4) only Status shows (each card has its own).
4. **The way(s)** (new `hmWaysOf(pl, st, H, now)` and `hmWayHtml(w)`):
   - **Two ways** when: the faster step is in use (`st.isFast`: [safe way, this]); a faster step exists (`st.fast`, D3: [this, faster]); or a risky step with a finisher that could go safely (`st.finAlt`: [the finisher's step, this]; the finisher's step = `hmNext` on a clone with that finisher freed, as `hmFinAltHtml` does for its preview). Safe on the left. A line above: "Step N: two ways. Pick one, then jump."
   - **A way card** is one `<button>` (spans only inside; no button in a button), `aria-pressed` on the way in use: tag (`.it-gtag.whlo` "Safe" / `.whmid` "Safe · slow" / `.whhi` "Risky · can strand" or "Risky · can close early"), "✓ In use" or "Use this", the instruction (`hmDirWord`, `hmModeWord`, `hmGroups`: "Thorax OUT HOT", direction cyan, mode plain), the prop/mass/route line, "Wait until hh:mm" when polarized, "About N jumps · time" for that way (the mockup's cards still say "steps": a leftover, build "jumps" as D11) (`hmPreview` on the right clone, `true` for the faster), and its odds (`hmRiskShort`) when risky, or "Sends the finisher now". Pressing the other card: `data-hm="safe"` / `"fast"` (this step only, as today) or `data-hm="finnow" data-hm-f="i"` (the finisher for the rest of the run, an Undo entry, as today); pressing the one in use does nothing.
   - **One way**: the step card (`.hm-now`, left edge in the verdict colour, red border when risky): tag + "Step N", the instruction, the prop/mass/route line, the wait, one short line why ("This jump can't close the hole.", "This can close it, as planned: jump lightest first, X last.", or the odds in words), then a **Details** fold.
   - **Details** (fold, `button.it-whp-xb` + `IT_CHEV`, closed by default): how (`hmModeHow`), the order, the polarization sentence, the full odds (`hmRiskWords`), the safe mass (`hmSafeTxt`), the finisher kept, the plan, the hole. With two ways it's "Details of the way in use".
   - **No safe step left** (`st.risk >= 0.99`) and the no-ships and part-step cases keep today's words in a red-edged card; done keeps today's end card (tag Rolled/Crit cyan, Ships stuck/Closed early red) + Delete this run.
5. **Answers** (D5, D10, D12): heading "Status after this jump:"; `hmAnsHtml` in the order Gone, < 10%, < 50%, > 50% with those short words (the full words as the title: "Show Info says: More than 50%"), each word in its colour (`.hm-c` `--lc`; > 50% becomes cyan in this panel, see 4c), and under it the next step: "then Thorax in hot", "then … · risky", "rolled", "crit: done", "closed: someone stuck", "closed (not crit)", "no safe step", or "not expected" (`hmPossibleSays`). Four in a row from 641 px up, 2×2 on a phone (same reading order).
6. **Steps so far (n)** fold (closed), today's `.hm-done` list.

### 4b. The setup (`hmPanelHtml` without a run)

Hole select and the hole line (one line: `D382 → C2 · 2.0 million t (±10%) · up to 375,000 t a jump`, the regain warning kept); **Show Info says now** as `.dmg-seg` buttons in D14's order with a status dot and coloured words; **Goal** (Roll it | Crit it) and **End up in** (the two system names) as `.dmg-seg`; each ship row: the select (and the hull box), a **Finisher** `.dmg-chip` toggle (`aria-pressed`; replaces the checkbox; same `fin` in `tvWhMass`), ×, the masses line; the estimate before you start (`hmPreview(hmNew(...))`: tag Safe / Safe · slow / May need a risky trip + "About N jumps · time"); + Ship and Show the steps (`.mys-primary`) / Carry on as today. Saved runs fold stays at the top.

### 4c. Small page changes

- **The popover's outside-press rule** (whWire's document `pointerdown`, ~38357) closes the panel when the shared menu (in `<body>`) is pressed: add `!ev.target.closest('.ctx-menu')` to that condition (found in the mockup).
- **Phone sheet** (D4): `hmPaint` toggles a class on the panel while a run shows (e.g. `hm-run`); in the phone media rule (~3564) `.wh-pop.hm-pop.hm-run{max-height:90%}`. On a phone the two way cards stay side by side without the prop/mass/route line (measured: the answers end 610–648 px down instead of 743–757).
- **> 50% in cyan** inside this panel only (`.hm-pop .hm-c.cm0{--lc:var(--cyan)}`): the connection list's mass colours (`.wh-lr.cm0` white) are not changed by this plan (the owner's colour words were about the Mass panel; ask him before touching the list).
- `hmPaint`'s scroll-to-`.hm-now`: put `.hm-now` on the block that holds the way cards (with two ways) so the pinned line never hides them (found in the mockup, LESSON-worthy).

## 5. The gauge (`hmGaugeHtml`)

- **Scale**: 0 (Gone) at the left end, 1 (Fresh) at the right; x = fraction × 100%. Sections proportional (D9): < 10% red (`--danger`) 0–10%, < 50% amber (`--amber`) 10–50%, > 50% cyan (`--cyan`) 50–100%, each a faint fill (13–15%) of its colour. Labels above: "< 10%" (left-aligned in its narrow section), "< 50%", "> 50%" in their colours; under the last row "◂ Gone" and "Fresh ▸" (dim). The left end is a 2 px line (Gone threshold), the right end a fainter one.
- **A range** is never a solid pill (D9): the part of each section it covers drawn in that section's colour at ~55% (60% for red), between two 2 px `--heading` markers that stick out 3 px above and below the track (the damage chart's `.dmg-marker` idea).
- **Fractions per possible hole**, not tonnes against the type's total: for each box c of `pl.P` ([total, left, half-widths]) the left share after mass d is `[(c1 − c3 − d) / (c0 + c2), (c1 + c3 − d) / (c0 − c2)]`; a row's range is the min and max over the boxes. This keeps a row inside the section Show Info said (a hole's total is only known to ±10%, so tonnes against the type's total put "says < 10%" across two sections).
- **Rows**: **Now** (d = 0); **After** (d = `st.m`, this jump: what Show Info will say next, so it agrees with the answers under it); **Return** only when the step comes back (`st.need > st.m`: everyone home, the trip out and back counted in `need`), d = `st.need`. A row whose low end reaches 0 turns the Gone line red (with a 2 px red glow) and adds the red line under the gauge (D13). With the faster way picked, the gauge follows the way in use.
- Row titles (hover) and `role="img"` with an `aria-label` in words. No timers: drawn with the panel.
- Phone: the same, labels 11 px; tested at 390 with no sideways scroll.

## 6. UI rules it touches

- **Rule A (buttons amber outline and text)**: the four answer buttons' words in their status colours — **exception approved by the owner** (D10, quote). The outline stays amber. Nothing else changes colour.
- **Way cards**: a neutral selectable card button (panel fill, `--line` border, 3 px top edge in the verdict colour; hover `--tag-fill-hover` + `--accent-edge`; pressed a 10% tint of the verdict colour), like the Group Analyzer's `button.gd-row` (a row that is a button). Not amber: they are choices, not actions; flag it to the owner at the build review if `check_ui_rules.py` (7) counts them as buttons.
- **Tag** (one tag): the verdicts reuse `.it-gtag.whlo/whmid/whhi` (status colour fill, 3 px corners). No new tag look.
- **Switch / segments**: the setup's choices reuse `.dmg-seg`; the Finisher chip `.dmg-chip` (pressed `--tag-on`). The checkbox goes.
- **One chevron**: Details and Steps so far use `button.it-whp-xb` with `IT_CHEV`.
- **Close button**: unchanged (`x-close`, the panel heading).
- **Colour tokens only**: `--cyan`, `--amber`, `--danger`, `--text-dim`, `--text-faint`, `--heading`, `--line`, `--panel`; the one literal in the mockup (`#f08b7e`, the risky line's pinkish red) is `.it-gtag.camp`'s existing text colour: reuse that rule's value or `color-mix(in srgb, var(--danger) 70%, var(--heading))` (as `.it-gtag.whhi`).
- **Phone**: 44 px targets (answers 48 px, way cards, folds, Undo, More…), no sideways scroll at 390 (mockup test).
- **Drawing cost** (LESSON #120): no new timers or animations; the polarization redraw stays the one timer.
- **Subtext / short text**: the step card's why line is one sentence; the rest is under Details.
- **Amber's meanings** (said to the owner): "< 50%", polarization waits, "Safe · slow". Hot/cold words stay plain (not amber) so amber isn't one more thing.
- **Intel example**: untouched (the Mass panel isn't in it).

## 7. Info text it touches

`CARD_INFO['whmap#mass']` (~4050). Today's "[Safety] … A safe plan over 30 minutes also offers a faster risky jump." becomes wrong (D3), and the gauge needs one paragraph. New text (208 words, cap 210; open part 27, cap 85; `check_subtext.py`):

```
"Works out, step by step, how to crit a hole (under 10%) or roll it (close it) with your ships, leaving everyone on the side you choose.",
"[The bar] Gone left, fresh right; the Show Info states at their true widths. Markers: where the hole could be now, after this jump, after a way back. Red left end: it can close.",
"[The numbers] Each type’s total mass and mass per jump are CCP’s; a new hole’s total is within ±10% of it.",
"[In, out, hot, cold] Out is toward the side you don’t finish on; in, toward the side you do. Hot: the MWD (or AB) on as you press jump; cold: off. Ships jumping together are one jump. + Finisher adds a light ship, kept for the end.",
"[Safety] Only a jump that leaves everyone on your side may close the hole; otherwise you see the odds of a ship stuck or, for a crit, of closing on the way home. No ship jumps the same way twice within 5 minutes.",
"[Ship lost] If it jumped, answer first; its pod can get a jump home.",
"[Saved runs] Kept in this browser until you delete them.",
"[For reference] Nothing is sent to EVE. Answers set the connection’s Mass."
```

`INFO_TITLE['whmap#mass']` ("How the crit and roll steps work") unchanged. The build re-counts with `check_subtext.py` against its own diff and fixes anything the build changes further.

## 8. Checks (for the build)

`tools/page_checks/wormhole_mass_check.py` drives today's panel by its selectors (108 of them): its UI cases (`ui_cases`, `fast_cases`, `runs_cases`, `lost_cases`, `phone_cases`) move to the new controls — the Finisher chip (`data-hm-fin` stays the attribute, now a button with `aria-pressed`), More… items, the way cards (`data-hm="fast|safe|finnow"` on cards), the answers' new order, "What's next" gone (the next step is in each answer). Its calc cases (the odds, the safe mass, polarization, the time) don't change. New cases:
1. The gauge: three rows for a crit step that comes back, two otherwise; Now's markers inside the section the hole says; a section's width 10/40/50% of the track; a risky jump turns the Gone line red and shows the red line; a safe one doesn't.
2. Ways: two cards (one pressed) whenever `st.fast`, `st.isFast` or `st.finAlt`; nothing nested; pressing the other way changes `H.step`; pressing the one in use doesn't.
3. Tags: "Risky · can strand" when `st.stuck > 0`, "Risky · can close early" when only `st.col`; "Safe · slow" only past `WH_MASS_SLOW_MS`.
4. Answers: order Gone, < 10%, < 50%, > 50%; each word's colour from its status; the next-step line; "not expected" for a ruled-out answer.
5. Status line words (D11) and the heading (D12); setup order (D14).
6. More…: the menu opens, + Finisher from it opens the add row and the panel stays open (the outside-press fix).
7. Phone: the sheet's max-height during a run, 44 px, no sideways scroll at 390.
Mutants: the gauge's x (fraction × 100) swapped for tonnes; the outside-press exception removed; `hmWaysOf` without the `st.fast` case. Plus the usual `run_checks.py --served`, `check_ui_rules.py`, `check_subtext.py`, `check_pii.py`, page size (served ~686 KB at 529eb72; the build reports its own).

## 9. Hand test (the owner)

On the live page: open the Mass panel on a real connection, start a crit with a battleship pair and a finisher; check the gauge rows against Show Info after each jump (the After row should be the section Show Info shows); try a step with two ways and switch between them; open More… and add a finisher; on a phone, the sheet height and the four answers. The UNVERIFIED rows below.

## 10. CCP's DLA

Nothing changes: no other players' data, no requests, nothing stored beyond the existing `tvWhMass` / `tvWhMassRuns`.

## 11. Reuse, don't add (mockup piece → the page's own)

| Mockup | Build with |
|---|---|
| `.mr-bar` pinned line | `.hm-sum` (existing, fewer buttons) |
| More… menu | `ctxMenuOpen` / `.it-rp-menu.ctx-menu` (076) |
| verdict tags | `.it-gtag.whlo` / `.whmid` / `.whhi` |
| `.mr-card` step card | `.hm-now` (restyled: left edge in the verdict colour) |
| `.mr-sub`, `.mr-q`, `.mr-stat` | `.wh-note` (dim 12 px) |
| `.mr-wait` | `hmWaitHtml`'s `.wh-note.it-warn` (shortened words) |
| `.mr-x` folds | `button.it-whp-xb` + `IT_CHEV` |
| `.mr-det` details list | `.hm-br` (existing list style) |
| `.mr-hist` steps so far | `.hm-done` |
| answers grid, next line | `.hm-ans` (+ a `.d` span for the next line) |
| `.mr-set .dmg-seg` choices | `.dmg-seg` |
| Finisher chip | `.dmg-chip` |
| `.mr-pre` estimate | `.it-gtag` + `.wh-note` |
| `.mr-ship` row | `.hm-ship` grid (select, chip, ×) |
| `.mr-dot`, `.mr-st` status colours | `.hm-c` `--lc` (existing) |
| **New on purpose:** `.hm-way` (way cards) | nothing existing is a two-up selectable card with a tag, a big instruction and a plan (`.gd-row` is a one-line row); its look is `.gd-row`'s hover/pressed tokens |
| **New on purpose:** `.hm-gauge` (the gauge) | no bar with sections and range markers exists (the damage chart is an SVG chart); its markers copy `.dmg-marker`'s idea, its fills are the status tokens |
| **New on purpose:** `.hm-do` (the instruction, 18 px / 16 in a card) | no larger instruction text exists in the page |

The mockup's `.mr-*` classes and its layouts A–E are not built. `.mr-alt`, `.mr-seg`, `.mr-trail`, `.mr-ban`, `.mr-big`, `.mr-gauge` (D's tonnes ruler) and `.mr-lad` (the ladder) were rejected rounds.

## 12. Mockup shortcuts not to copy

Page functions replaced by name (`window.hmPanelHtml = …`, `window.hmClick` wrapper); `hmFitModes` / `hmHullModes` and `itSysName` (Rens) stubbed with invented masses; the outside-press fix done with a window-level `stopPropagation` (the build edits the rule instead); the layouts switch and the MOCKUP bar.

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| Show Info's mass words and their thresholds: more than 50%, less than 50%, less than 10% remaining (the gauge's section edges) | Secondary: EVE University, https://wiki.eveuniversity.org/Wormhole_Community_Static_Rolling_Guide; the page's own IT_WH_INFO_TXT and `hmSt` (carried over from roadmap/hole-mass-plan.md) | 2026-11-22 (070's plan); re-read 2026-12-03 | UNVERIFIED: the owner reads Show Info after a jump in the hand test and checks it falls in the gauge's After section |
| A new hole's total mass varies within ±10% (the gauge's per-hole fractions) | Secondary: EVE University (as above); EVE Online forum players, https://forums-archive.eveonline.com/topic/417768 (carried over from roadmap/hole-mass-plan.md) | 2026-11-22 (070's plan); re-read 2026-12-03 | UNVERIFIED: the owner's experience or a roll in the hand test |
| Polarization: no second jump through the same hole in the same direction within 5 minutes (the "Wait until" line) | Secondary: EVE University, https://wiki.eveuniversity.org/Wormholes (carried over from roadmap/hole-mass-plan.md; the page's `WH_MASS_POL_MS`) | 2026-11-22 (070's plan); re-read 2026-12-03 | UNVERIFIED: the owner confirms in game |
| Show Info's mass messages are coloured in game since Legion (the owner's "in-game color"; the plan uses his approved tokens, not the game's values) | CCP, https://www.eveonline.com/news/view/patch-notes-version-23-01 (2025-09-09; carried over from roadmap/hole-mass-plan.md) | 2026-11-22 (070's plan) | verified (the patch notes say coloured; exact colours not given: the owner chose "the colors you are using are fine.") |

## Built (078)

BUILT 2026-12-03 as v2026.12.03.4 on branch `078-mass-redesign` (build queue 078). Where the build differs from the plan:
- **D16, D17** (build review, above): the faster way's card only when `hmFaster(pf, pv)` (fewer jumps, or less time, or not capped where the safe plan is); "> 50%" cyan in the connection list too (`.wh-lr.cm0`), not only in the panel.
- **"Safe · slow"** shows whenever the plan takes 30+ min, on one card too (the mockup tagged a single card slow only when a faster way was offered).
- **Who goes last** (`hmOrderTxt`): a line of its own on the step card and on a way card when the jump can close the hole (an instruction, so not only under Details); the safe card's why line then says "This can close it, as planned."
- **The ships list** (who is lost, a finisher, sent, a pod home) moved from the pinned line into Details ("Ships: …").
- **Folds** (Details, Steps so far) use `button.it-whp-xb.wh-sect` (046's chevron toggle as a heading), not the amber fold button; Steps so far lists every step (the old list showed the last three).
- **No safe step left** keeps a + Finisher button in its card (off at 5 ships), as the mockup's.
- **The hole line** in the setup kept today's wording (`hmHoleLineHtml`).
- **Scroll**: `hmPaint` scrolls to `.hm-now, .hm-ways` (the way block has no `.hm-now` of its own).
- **Words**: plans count jumps (`hmPvAllTxt`, the cards, the estimate).
- New: `HM_SHORT`, `HM_ANS`, `HM_TAG`, `HM_DONE_SHORT`, `hmSlow`, `hmFaster`, `hmVerdict`, `hmWhyTxt`, `hmOrderTxt`, `hmGaugeSpan`, `hmGaugeRowHtml`, `hmGaugeHtml`, `hmStatHtml`, `hmDetHtml`, `hmHistHtml`, `hmCardHtml`, `hmWaysOf`, `hmWayHtml`, `hmWaysHtml`, `hmAnsNextTxt`, `hmEndHtml`, `hmStuckHtml`, `hmDoHtml`, `hmSubTxt`, `hmSegHtml`, `hmPreHtml`, `hmMoreOpen`, and small builders so every `${...}` in markup passes `check_html_sinks.py` (`hmOrderHtml`, `hmLiHtml`, `hmHistItemsHtml`, `hmDoPartsHtml`, `hmSegBtnsHtml`, `hmDotHtml`, `hmWayAttrHtml`, `hmWayCardsHtml`, `hmGaugeSegsHtml`, `hmGaugeRows`, `hmGaugeRowsHtml`). Gone: `hmStepHtml`, `hmStepWhoHtml`, `hmSelHtml`, `hmStepsHeadHtml`, `hmDoneItemsHtml`, `hmDoneListHtml`, `hmRiskHtml`, `hmFinAltHtml`, `hmSlowHtml`, `hmFastHtml`, `hmBranchesHtml`, `hmStepNowHtml`, `hmStepsBodyHtml`.
- Redraw with 5 ships and 3 finishers (the check's TIME line, headless Chromium): 150–158 ms on the branch, 171–201 ms on main.
- LESSON #188 (the shared menu and a panel's outside press).
