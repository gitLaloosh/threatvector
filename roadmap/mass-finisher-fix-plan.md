# Mass planner: send the finisher when it's the only safe step

Status: BUILT 2026-12-04 as build queue 080, v2026.12.04.2 (branch `080-mass-finisher-fix`; see "Built" at the end). Plan written 2026-12-03 by a
research session against main 105b006 (v2026.12.03.4); build review 2026-12-03 against main 01c6d6f added D6 and D7. No mockup (owner's choice).
First of two deliveries; the look-ahead (Project doc `claude/roadmap/mass-lookahead-plan.md`) comes second.

This is the repo's copy: the owner's fit names and the statics of his hole are left out (the repository is public). The Project copy had them.

## 1. What the owner asked

After rolling-fleet research for the owner's hole with his fits (a Megathron with a Higgs Anchor and an Onyx with ZPMEs), the session ran the
page's own `hmNext` / `hmApply` in Node on every hole mass in ±10%, always taking the recommended step. With the Onyx marked **Finisher** and goal
**Crit**, the recommended steps closed the hole instead of critting it for 17–49% of hole masses. [stated] 2026-12-03 "yes" to logging it as a
backlog item, then "plan them".

## 2. What main did (105b006)

- `hmNext`, everyone on the finish side: `const nf = C.filter(c => !c.fin), pool = pl.obs === 'critical' || !nf.length ? C : nf;`. A kept
  finisher (`kept(i) = S[i].fin && !free.has(i)`) was left out of `pool` until Show Info said < 10% or nothing else could jump.
- So when **every group without a finisher was risky** and a finisher could go safely, the step shown was the least risky battleship step; the
  finisher was only offered as a "Send X instead" card (`st.finAlt`; drawn by `hmWaysOf` as `data-hm="finnow"` cards, pressing one logged
  `{t: 'free', i}`).
- Taking the recommended steps, the session's sweep (100 hole masses, 0.2% apart; masses: Megathron 196,800 / 296,800 t, Onyx 130,800 / 30,800 /
  ~50 t), the Onyx the finisher:

| Hole, goal Crit | Before: worst time, failed | With D1: worst time, failed |
|---|---|---|
| 2,000,000 t, 2 Megathrons | 9 min, 49 / 100 closed | 9 min, 0 |
| 2,000,000 t, 3 Megathrons | 7 min, 49 / 100 | 4 min, 0 |
| 2,000,000 t, 4 Megathrons | 7 min, 30 / 100 | 4 min, 0 |
| 3,000,000 t, 2 Megathrons | 14 min, 26 / 100 | 19 min, 0 |
| 3,000,000 t, 3 Megathrons | 9 min, 17 / 100 | 14 min, 0 |
| 3,000,000 t, 4 Megathrons | 9 min, 26 / 100 | 14 min, 0 |
| Every Roll above (both holes; 2–4 Megathrons) | unchanged | unchanged, 0 failed |

(Both holes 375,000 t a jump. The 3,000,000 t Crit times go up because the faster numbers before came from risky steps that close the hole a
fifth of the time.) The build session reproduced the table exactly on main 01c6d6f.

## 3. Decisions (the owner's words; 2026-12-03)

- **D1 Both goals.** "Roll and Crit (Recommended)": when every step without a kept finisher is risky and some step with one is safe, the
  finisher is in the pool and the safe step is recommended. Rolls didn't change in the sweep; one rule for both.
- **D2 Which finisher, how many** (session's choice, said to the owner with the plan): among the safe steps, the fewest kept finishers first,
  then the heaviest group (today's safe order). With one finisher this is the lone safe step with it; with two, one goes (072 decision 6's
  spirit; the owner in 072: "i'd like to protect the hic until it's needed").
- **D3 The finisher stays a finisher.** Sending it this way doesn't free it (`pl.free` unchanged; no `{t: 'free'}` log entry): on its way home
  and later it's kept again, and the rule is asked afresh every step.
- **D4 Deliveries.** "Finisher fix first (Recommended)": this plan alone, a small delivery; the look-ahead is the second.
- **D5 No mockup.** "No mockup (Recommended)": the layout doesn't change, only which step is recommended.
- **D6 The faster card never sends a kept finisher** (build review; the owner picked "No finisher in it (Recommended)"). With D1 the pool holds
  finisher groups, so `st.fast` could be a risky group with the finisher in it (the build session's sweep: the 3,000,000 t hole, Crit, up to
  162 steps per 100 runs). While `finSafe`, the faster card is chosen from `nf` only, so it stays "the risky battleship step".
- **D7 The Details line goes** (build review; the owner picked "Drop it (Recommended)"). "… (finisher) is kept for the end." was drawn only
  with `st.finAlt`; it is removed with it, not reworded. The chip's title and the ⓘ panel still say "kept until it’s needed".

## 4. What to build

1. `hmNext`, everyone-home branch: `finSafe = !nf.some(c => c.risk === 0) && C.some(c => c.risk === 0)` and
   `pool = pl.obs === 'critical' || !nf.length || finSafe ? C : nf`.
2. The safe order when `finSafe` (D2): count kept finishers in a group (`finN(g)`; `fin(g)` is 0/1) and sort safe groups by `finN` then
   heaviest. The order for every other case stays (a mutant swaps it).
3. **`finAlt` can't be set any more** (it needs `pool !== C && st.risk > 0`, exactly the case D1 now answers). Remove what only served it: the
   `finAlt` block in `hmNext`, the `finnow` way cards in `hmWaysOf`, their click handling, the `st.finAlt ? '.' : …` branch in the safe-mass
   sentence, the Details line (D7), and their check cases. **Keep** the `{t: 'free'}` replay in `hmRunPl` (saved runs from the older page still
   load: stored data safe both ways; the new page writes no `free` entries, which the older page reads fine).
4. The risky battleship step is still offered as the second card when it's faster (`st.fast`, D16 of 078); while `finSafe`, from groups without
   a kept finisher only (D6).

## 5. UI rules it touches

No new controls, classes or colours. The two-cards layout (078 D1) loses one reason to show (the finisher card); the faster card stays. Phone,
44 px, drawing cost: unchanged (one more filter over groups already built). No mockup (D5).

## 6. Info text it touches

- `CARD_INFO["whmap#mass"]` "[In, out, hot, cold]": "+ Finisher adds a light ship, kept for the end." → "+ Finisher adds a light ship, kept
  until it’s needed." (same word count).
- The Finisher chip's title (`hmShipRowHtml`) "Kept for the end, offered when it’s the safe choice" → "Kept until it’s needed: sent when it’s
  the only safe step".
- The Details line "… (finisher) is kept for the end.": removed with `finAlt` (D7).

## 7. Checks (`tools/page_checks/wormhole_mass_check.py`)

- **New:** Crit with a finisher, each of B274 fresh (Megathron + Megathron + Onyx-like finisher masses) and D382 reduced: replay every hole
  mass (REPLAY) taking the recommended step; every run ends crit. **Mutant:** the old pool rule.
- **New:** a step where every non-finisher group is risky and the finisher is safe: the step is the finisher alone; with two finishers, one of
  them (D2). **Mutant:** heaviest-first in that case (sends both).
- **New (D6):** in those steps no faster card holds a kept finisher. **Mutant:** the faster card from the whole pool.
- **Changed:** 072's "two finishers: a way card each" and "one finisher sent frees only it" → removed with `finAlt`; a saved run with a
  `{t: 'free'}` entry still replays.
- **Unchanged:** every roll case; the odds, safe mass, polarization and time cases.

## 8. Hand test (the owner)

His fits in the Mass panel, D382 (or any C2 static) set to "< 50%", goal Crit, Onyx marked Finisher: when a battleship step would be risky, the
step shown sends the Onyx alone, tagged Safe; the risky battleship step shows as the second card only if it's faster. A Roll run looks as before.

## 9. CCP's DLA

Not touched (nothing sent anywhere; the page's own planning).

## 10. Reuse, don't add

No new CSS. New code: `finN` (a count beside `fin`); everything else is a condition in `hmNext` and removed code.

## Sources

Sources: none (no outside facts). The hole and ship masses in section 2 come from the page's own data and the owner's fits; Show Info's 50%/10%
lines, ±10% and polarization stay UNVERIFIED as in 070/078 (unchanged here).

## Built (2026-12-04, v2026.12.04.2, branch `080-mass-finisher-fix`)

- As planned, D1–D7. `hmNext`: `finSafe`, `finN` / `fn`, the sort key `fk` (`'fn'` while `finSafe`, else `'fin'`, so every other order is the
  same), also used by the "free group nearly as heavy beats a wait" pick; the faster card from `nf` while `finSafe` (D6).
- Differs from the plan: the Details line removed, not reworded (D7, at the review); the free-group pick reads `fk` too (not named in the plan;
  without it a waiting finisher step could be swapped for a free group sending two finishers).
- Checks as section 7, plus: the step's finisher is still a finisher after it (D3); the panel's case (a D382 at less than 50%, a Megathron and
  a Heron finisher) now shows the Heron's step in use, tagged Safe, and the faster Megathron way beside it (072 L4 had expected a Send Heron
  instead card). The over-many-holes faster-card case uses a U210 (same masses as the sweep's 3,000,000 t hole).
- LESSON #190.
