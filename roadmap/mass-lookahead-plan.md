# Mass planner: look a step ahead instead of taking the heaviest safe group

Status: BUILT 2026-12-04 as build queue 081, v2026.12.04.3 (branch `081-mass-lookahead`; see "Built" at the end). Plan written 2026-12-03 by a
research session against main 01c6d6f; build review 2026-12-03 against main 171bda3 (080 merged) added D8 and D9. No mockup (owner's choice).
Second of two deliveries; the first, 080, is `roadmap/mass-finisher-fix-plan.md`.

This is the repo's copy: the statics of the owner's hole are given by size and his fit names left out (the repository is public).

## 1. What the owner asked

After rolling-fleet research for his hole with his two fits (a Megathron with a Higgs Anchor, an Onyx with ZPMEs), the session ran the page's own
`hmNext` / `hmApply` against every hole mass in ±10%: the planner picks one step at a time (the heaviest group that can't close the hole), so
adding a ship can make a run slower (a 2,000,000 t hole, Roll: 2 Megathrons + Onyx 7 min, 3 Megathrons + Onyx 12). [stated] 2026-12-03 "yes" to
logging it, then "plan them", then a panel review ("Yes, 2 helpers").

## 2. What main did (01c6d6f)

- `hmNext(pl, now)` returns one step: ships off the finish side come back first (best by a key, `hmCmp`), else the safe group with no finisher,
  heaviest first (`pool.sort`). It also offers `st.fast` (a risky group at least twice as heavy) beside a safe step.
- Callers: `hmStepsHtml` for the step shown; `hmAnsNextTxt` for the "then …" line under each answer; `hmPreview` runs `hmNext` to the end for 3
  boxes (`P[0]`, middle, last) for the estimate; `hmWaysOf` for the two cards; the faster card's estimate is `hmPreview(pl, true)`.
- An answer changes the plan in place (`hmSay` → `hmApply`); Undo, Change, Ship lost and + Finisher rebuild it from the log (`hmRunPl`), which
  replays the logged groups and never calls `hmNext`. The panel redraws when a polarization wait ends (`H.timer`).
- What the planner knows is `pl.P`, boxes `[M, R, hM, hR]` sorted by least remaining (400 fresh, 6,400 otherwise); a step's `risk` is the share
  of boxes where it could close the hole.

## 3. Decisions (the owner's words; 2026-12-03)

- **D1 Where it runs.** "Shown step + cards, cached (Recommended)": the look-ahead picks the step shown and the two cards; results cached; falls
  back to today's pick when out of budget. The estimate keeps today's quick choice.
- **D2 The estimate.** "Check about 9 (Recommended)": `hmPreview` plays 9 boxes (spread evenly through `pl.P`, both ends included), not 3.
- **D3 The switch rule.** "No worse on every measure (Recommended)": switch away from today's pick only when the other step is no worse on all
  four of sample failures, stranding odds along the way, worst time and mean time, and better on at least one.
- **D4 Identical ships are one move.** "Yes, merge them (Recommended)": a group is told apart by each ship's fit, side, mode and polarization
  times, not its index.
- **D5 The "then" lines.** "Yes, match the look-ahead (Recommended)": the line under each answer names the step the look-ahead will pick after
  that answer, filled in just after the panel draws.
- **D6 Out of scope.** More ZPME settings: "Later backlog item (Recommended)". "No safe step left" dead ends: "Yes, log it (Recommended)".
- **D7 No mockup.** "No mockup (Recommended)".
- **D8 The fixed time never passes a wait** (build review; the owner picked "Fixed, capped at waits (Recommended)"). A step logs the moment its
  answer is pressed, so "last `at` + 60 s" can lie past the end of a ship's polarization that hasn't ended yet: that ship would look free, and a
  step could send it with no "Wait until" line while the game still holds it. So the time is capped just below the earliest polarization end
  still ahead of now. LESSON #191.
- **D9 Never more finishers than 080's pick** (build session's default, said to the owner at the review, no objection): a candidate that sends
  more kept finishers than today's pick isn't tried, so 080's "fewest finishers first" holds.
- A panel review (2 helpers + critique, 2026-12-03) shaped section 4.

## 4. The look-ahead (`hmPick`)

`hmPick(pl, now)` replaces `hmNext` at the two places that pick a step (D1, D5). It never changes a risky step and never picks a risky one.

1. `st = hmNext(pl, t, {alts: true})` (`t`: the fixed time, step 6). If `!st`, `st.none`, `st.part` or `st.risk > 0`: return `st` unchanged.
2. **Candidates:** today's pick plus up to **7** more from `st.alts` (every group `hmNext` weighed, in its order), safe only, skipping any whose
   merged key matches one already taken (D4) and any with more kept finishers than today's pick (D9).
3. **Samples:** **15** boxes spread evenly through `pl.P`, both ends included.
4. **Play-out:** for each candidate and box: clone, `hmApply` the candidate with that box's own answer, then `hmNext` to the end (cap 80 steps).
   Record: failed (not rolled / not crit), exposure `1 − ∏(1 − st.risk)` over the played-out steps (a failed play-out counts 1), time (a minute a
   step plus polarization).
5. **Score and pick (D3):** per candidate: failures, mean exposure, worst time, mean time. A candidate replaces today's pick only if it is ≤ on all
   four and < on at least one; among those, the lowest worst time, then the lowest mean. Ties keep today's pick.
6. **Fixed scoring time:** the later of (the last jump + 60 s) and the latest polarization end that has passed; capped below the earliest
   polarization end still ahead (D8).
7. **Budget:** over **1,000** `hmNext` calls for one decision, or 500 ms, return today's pick.
8. **Cache:** memory only, 32 entries, keyed by what the decision depends on (goal, side, what it says, freed finishers, each ship's side, lost,
   finisher, masses and whether it's polarized at the time, the possible holes' count and ends, the step count). A decision stays once shown.
   Nothing is stored in the browser; the run log is unchanged.
9. **The faster card:** `hmNext`'s `st.fast`, with `fast.slow` the picked step; 078's D16 (`hmFaster`) still decides whether it shows.
10. **The "then" lines (D5):** the step `hmPick` shows after that answer; one not yet decided says "then …" and is filled in, one per idle moment
    after the draw, writing only that line.
11. **The estimate (D2):** `hmPreview` keeps `hmNext` (D1) and plays 9 boxes.

## 5. Numbers

See "Built" and `roadmap/mass-lookahead-proto/results.txt` (the build's grid on the page's own code). The research session's prototype gave the same
numbers on the 8 fleets it ran.

## 6. UI rules it touches

No new controls, classes or colours. The only visible change: the "then …" placeholder for a moment after a draw. Drawing cost (LESSON #120): no
new timers; the idle slices are one-shot and write only the line whose text changed. No mockup (D7).

## 7. Info text it touches

None: `CARD_INFO["whmap#mass"]` describes what a step is and its safety, not how it's chosen. METHODOLOGY.md describes the look-ahead.

## 8. Checks

`tools/page_checks/wormhole_mass_check.py`, `calc081` (cases and mutants listed in its docstring), and the offline grid once
(`roadmap/mass-lookahead-proto/`).

## 9. Hand test (the owner's corp)

His fits on his statics from fresh, Roll and Crit: the panel feels as quick as before; the "then" lines fill in within a moment and match the next
step; with 3–4 Megathrons the 2,000,000 t Roll takes fewer steps than before.

## 10. CCP's DLA

Not touched (the page's own planning; nothing sent anywhere).

## 11. Reuse, don't add

No CSS. New: `hmPick` and its helpers (`hmPickT`, `hmPickKey`, `hmPickGKey`, `hmPickCands`, `hmPickRun`), `HM_PICK`, `hmPickMem`, the `{alts}`
option on `hmNext`, `hmAnsFill` with `hmAnsStepTxt` / `hmAnsPickTxt`. `hmPreview` and `hmAnsNextTxt` change in place.

## Sources

Sources: none (no outside facts). The timings and tables are the research session's, the panel helpers' and the build session's own measurements;
Show Info's 50%/10% lines, ±10% and the 5-minute polarization stay UNVERIFIED as in 070/078 (unchanged here); phone speed is unmeasured.

## Built (2026-12-04, v2026.12.04.3, branch `081-mass-lookahead`)

- As planned, D1–D9. `st.alts` carries every group `hmNext` weighed (risky ones too) and `hmPickCands` is the one place that keeps the safe ones,
  so the "risky candidate" mutant has one line to remove. The merged key includes each ship's label and mode mass, so two different fits of one
  hull are never merged.
- The grid on the page's own code (24 fleets, 300 hole masses each): 0 failures either way; worst and mean never above the plain rule's; runs
  meeting a risky step never above it. Slowest decision 130 ms in Node, 31 ms in the check's browser.
- **Not met:** "no new strand where today rolls" on the 25 t sweep (3,000,000 t Roll, 4 Megathrons + Onyx, 24,001 holes): the look-ahead fails at
  2 holes where the plain rule rolls (3,191,225 and 3,191,250 t: its path leaves 25 t and the Onyx's 50 t ZPME jump, shown as risky with its odds,
  closes the hole); it rolls at 19 holes where the plain rule fails (23,997 rolls against 23,980). Put to the owner with the pull request.
- D2's side effect: the faster way's card can say "About 2–80+ jumps" where 3 holes missed one whose faster plan ends in light trips; two of 078's
  check expectations changed to test that the faster plan beats the safe one (`hmFaster`) rather than its exact range.
- LESSON #191.
