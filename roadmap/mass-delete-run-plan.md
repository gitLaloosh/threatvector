# Wormholes Mass: "Delete this run" works during a run

**Status:** BUILT 2026-12-05 as build queue 082, v2026.12.05.1 (branch `082-mass-delete-run`; see "Built" before Sources). Plan written by the research session against main 124d801, v2026.12.04.3; build review 2026-12-05 against the same commit added two clears (B1, B2) and the build moved the questions inside the pinned line (B3). No mockup (owner's go, see D4). check_plan_sources: 0 problems.

Backlog: [[dscan-backlog-11]] "BUG | Narrow — Wormholes Mass: More… › "Delete this run" does nothing during a run (follow-up to 078)".

## 1. The bug

[stated] 2026-12-04: "open a bug: when using the mass button after starting a run, click more, delete this run. expected: run is deleted. actual: nothing happens."

**Reproduced** (research session, 2026-12-04, the page at 124d801 in Playwright with `wormhole_mass_check.py`'s own helpers: a D382 crit run, two steps answered, then More… › Delete this run): no question shows anywhere in the panel, and the run stays. With Saved runs opened afterwards, the question is waiting on the run's row.

**Cause** (index.html at 124d801):
- More…'s item (`hmMoreOpen`, ~38119) clicks `data-hm="delcur"`. `hmClick` (~38477) only sets `H.delAsk = H.run.id` and repaints: Delete asks first ("Delete the saved run …? Delete / Keep it", `hmRunDelAskHtml` ~38182).
- That question is drawn in two places only:
  - under a finished run's end card (`hmEndHtml` ~38331, with its own "Delete this run" button);
  - on the run's row in Saved runs (`hmRunAskHtml` ~38191), and that list is folded during a run (`hmRunsOpen()` is false while `H.pl` is set).
- So during a run the question is set up but never drawn.
- Since v2026.12.03.4 (078, D8 put "Delete this run" behind More… for every run; before that only a finished run had it, `roadmap/hole-mass-runs-plan.md`).
- `wormhole_mass_check.py` checks that the menu has the item (~886) and the finished-run case (~733), not a delete during a run.

## 2. Decisions

- **D1 Where the question shows.** In the pinned line's area, right where "Start over?" asks (`hmSumHtml`, after the `H.rs` question), while `H.delAsk === H.run.id` and the run isn't finished. The pinned line stays in view while the steps scroll, so the question is seen wherever the panel is scrolled. A finished run keeps today's place (under its end card). *(Built: the questions were below the sticky line, not part of it, so they scrolled away; see B3.)*
- **D2 One question at a time.**
  - The current open run's row in Saved runs no longer draws its own copy (`hmRunAskHtml` leaves out the open run, finished or not), so with Saved runs open there's still one question, at the top. Pressing Delete on that row asks at the top too.
  - Delete this run clears a pending "Start over?" (`H.rs = false`), and Start over clears a pending delete (`H.delAsk = null`), so the two questions never stack.
- **D3 What Delete does.** Unchanged: `hmRunDel` (~37756) removes the run from `tvWhMassRuns` and, because it's the open run, clears `H.run` / `H.pl` / `H.prev`, so the panel goes back to setup with the same ships. Keep it (`hm-del-no`) clears `H.delAsk` and the run carries on.
- **D4 No mockup.** The session suggested none (it reuses the page's question box, `whAskHtml`); [stated] 2026-12-04 "yes" (to writing the plan after that suggestion).
- **D5 Delivery.** [stated] 2026-12-04 "flag it to be included with the next delivery" → the queue file carries that order: build it with the next item the build session takes (its own commit on that item's branch, in that pull request), unless the owner says otherwise. *(Built: no other item was taken first, so it has its own branch.)*

## 3. The change (the prototype's patch; 4 lines)

Tried on a copy of the page by the research session's script (`roadmap/mass-delete-run-proto/delrun.py`, see 5):

1. `hmSumHtml`, after the Start over question:
   `+ (H.delAsk && H.run && H.delAsk === H.run.id && !pl.done ? hmRunDelAskHtml(H.run) : '')` (with a comment: Delete this run asks here during a run).
2. `hmRunAskHtml`: `!(r.id === cur && H.pl && H.pl.done)` → `!(r.id === cur && H.pl)`.
3. `hmClick`, `delcur`: `{ H.delAsk = H.run && H.run.id; H.rs = false; }`.
4. `hmClick`, `reset`: when it asks, also `H.delAsk = null`.

Focus after the repaint stays as `hmClick` already does it (Start over's question works the same way; the question box is `role="alert"`).

## 4. Prototype results (2026-12-04, 1440 px)

| Case | main 124d801 | patched |
|---|---|---|
| More… › Delete this run during a run | no question | question shown at the top |
| then Keep it | (nothing to press) | run kept and still open |
| Start over?, then Delete this run | Start over? stays (delete not shown) | only the delete question |
| then Start over | Start over? | only Start over? |
| Saved runs open, then Delete this run | question on the row only | one question, at the top |
| Delete | (via the row) run gone, setup shown | run gone from `hmRunsRead()`, `H.pl` null, setup's Show the steps shown |
| page errors | none | none |

## 5. Checks (in `tools/page_checks/wormhole_mass_check.py`)

- New case (in `runs_cases` or its own small case at 1440, a fresh page): start a run (the case's `setup_run`), answer two steps, More… › Delete this run with `real=True`:
  - the delete question is in the panel (text "Delete the saved run"), once;
  - Keep it → the run is still in `hmRunsRead()` and still open;
  - Start over? then Delete this run → only the delete question; Start over again → only Start over?;
  - Saved runs open + Delete this run → exactly one `.wh-ask` in the panel;
  - Delete → the run is gone from `hmRunsRead()`, `hmState().pl` is null, `[data-hm="go"]` is shown.
- At 390 px (touch): the question is in view and the page has no sideways scroll (the same place as Start over?, so this should already hold). *(Built: it didn't hold with the steps scrolled; see B3.)*
- Mutant: the line added to `hmSumHtml` removed → the new case fails.
- The existing finished-run case (~730) keeps passing: a finished run asks under its end card, not twice.
- The prototype script `roadmap/mass-delete-run-proto/delrun.py` can be run as is from a clone (`PYFA_SRC=<pyfa checkout> python3 -I delrun.py <repo>`); it prints the table in 4. It patches the page as it was at 124d801, so it no longer applies to the built page.

## 6. UI rules it touches

- One question look: reuses `whAskHtml` (`.wh-ask`, Delete / Keep it), the same box Start over, Remove and Saved runs' Delete use. No new class or function.
- Buttons: existing ones only; no button inside a button.
- Phone: same place as Start over?'s question, which already wraps its buttons together (059); 44 px targets as today.
- Drawing cost: none (drawn only on the repaint the click already does).
- No colour or tag changes.

## 7. Info text it touches

None. `whmap#mass` says "[Saved runs] Kept in this browser until you delete them.", which stays true. Build re-checks against its diff.

## 8. Reuse, don't add

| Piece | Page's own |
|---|---|
| the question | `hmRunDelAskHtml` → `whAskHtml` |
| deleting | `hmRunDel` |
| where it shows | `hmSumHtml` (beside Start over's `whAskHtml`) |
| New | none |

## 9. Stored data

None changed: `tvWhMassRuns` keeps its form; deleting a run already exists.

## Built (2026-12-05, v2026.12.05.1, branch `082-mass-delete-run`)

The four lines of section 3, and:
- **B1 (build review, the owner: "yes")** the open run's own Delete on its Saved runs row also cleared a waiting Start over? (`hmClick`, `hmDel`: `if(H.delAsk) H.rs = false`); without it the two questions stacked at the top.
- **B2 (build review, the owner: "yes")** Change ships or goal drops a waiting delete question (`hmClick`, `edit`: `H.delAsk = null`); without it the question came back on the run's row in the setup.
- **B3 (at the build, the owner: "yes")** both questions (Start over? and the delete question) are drawn inside the pinned line (`.hm-sum`), as WH-01 already was. Drawn after it (D1, and Start over? since 078), they sat under the sticky line once the steps were scrolled: on a phone, after a step or two, either press seemed to do nothing. LESSON #192.
- Checks: `delrun_cases` (1440 px and 390 px touch, the phone case with the steps scrolled); eight mutants (the plan's, the questions below the pinned line, the open run asking on its row, each of the four clears, and Start over's existing mutant on the changed line).
- Info text: checked; none. Reuse: checked; none new.

## Sources

Sources: none (no outside facts). Everything above is the page's own code at main 124d801 and the owner's words.
