# Mass planner fixes: no ZPME round trips at the end of a roll, the finisher when nothing is safe (build plan, 2026-12-12)

> **Status:** BUILT as build queue **103**, riding on 111 (v2026.12.16.1; section 9). Queued 2026-12-12 at the owner's "yes". Research session, from `main` 2b4241b; groundwork and measurements by a helper of the session (a copy of it), the planner's code and the sweep totals re-checked by the session. Decisions D1–D4 answered 2026-12-12 (section 4). check_plan_sources 0 problems. Backlog (`areas/dscan-backlog-11.md`): "in Roll at less than 10%, a finisher goes out and back with its ZPMEs on" (fix 1), "a ship not marked finisher rides along with its ZPMEs on" (D1), "when nothing is safe, the finisher stays home" (fix 3). Line numbers approximate.
> **No mockup:** nothing on screen changes but which step is shown.

## 1. Why
- [stated] 2026-12-05 "why would the rolling tool ever have me do a jump both ways with entanglers on for an onyx?", then "yes" (log and plan); [stated] 2026-12-03 "Yes, log it" (the finisher item).
- The planner's code (hmNext ~38242, hmPick ~38375, hmApply, hmLe) is byte-identical on 124d801 (where the bugs were found) and 2b4241b. Queued 099/100 don't touch the Mass panel.

## 2. The changes
1. **Fix 1, the return trip that can close counts** (hmNext, the ships-off-the-finish-side branch, ~38271–38272): the key's `-keep` becomes `-(keep + (close ? hmLe(P, m) : 0))`. Coming home to close (Roll, everyone in), a mode that would close the hole now scores for it, so the Onyx stops coming home in ZPME (never closes) when hot would roll it. Only `close = all && !crit`: Crit is unchanged.
2. **Fix 3, the finisher when nothing is safe** (hmNext, the pool line ~38295, `const nf = …, finSafe = …, pool = …`): a helper `hmFinLess(C, nf, 0.5)`: when no step is safe, the finisher's least-stuck step joins the pool if its stuck and risk odds are both at most half the best non-finisher step's (and one of them lower). Same rule in Roll and Crit (D4). The prototype, one line: `function hmFinLess(C, nf, th){ if(C.some(c => c.risk === 0)) return false; const by = (a, b) => a.stuck - b.stuck || a.risk - b.risk; const bn = nf.slice().sort(by)[0], bf = C.filter(c => c.fin).sort(by)[0]; return !!(bn && bf && bf.stuck <= bn.stuck * th && bf.risk <= bn.risk * th && (bf.stuck < bn.stuck || bf.risk < bn.risk)); }` and `pool = pl.obs === 'critical' || !nf.length || finSafe || hmFinLess(C, nf, 0.5) ? C : nf`.
3. **Not built (D1):** the 1,000 t tolerance in the everyone-home sort. The remaining "ride" comes from hmPick (081's look-ahead picking a ZPME version of a faster group); with fix 1 the Onyx then comes home cold or hot, the useful move the backlog item keeps.

## 3. Measured (the page's own functions in Node; H900 + N766; Roll and Crit; start fresh / >50% / <50% / <10%; Onyx finisher yes/no; ZPME 50 / 1,000 t; 1–4 Megathrons + Onyx; 31 totals across ±10%, 3 amounts left for a known start; always the step shown: 19,840 runs; U210/D382 give the same results as H900/N766)
| | Today | Fix 1 | Fix 1 + tolerance |
|---|---|---|---|
| ZPME round trips | 6,238 | **104** | 63 |
| Runs not ending as the goal | 25 | **9** | 10 |
| Mean / worst | 9.1 / 69 min | **7.0 / 34 min** | 7.0 / 34 |
| Roll from <10% (all fleets) | 14.2 min, 16 strands | **4.5 min, 0** | |
- Fix 1 is worse in 9 scenarios: Roll <50% Onyx not finisher +0.6 min mean; 1 Megathron + Onyx finisher fresh ZPME 1,000 t one strand in 31; 2 Megathrons fresh no finisher ZPME 1,000 t worst 12 → 17 min.
- Fix 3 never triggers with an Onyx (a light ship is always safer). With a heavy finisher (1–2 Megathrons + a 150,000/100,000 t Battleship finisher, H900/N766, 4,960 runs): Crit runs ending closed instead of crit 240 → **16**, strands 5 → 0; N766 <50% Crit mean 3–4.6 → 7.0 min (worst +5–8). Roll unchanged.
- Hulls (made-up fits on real hulls): Megathron 196,800 t cold / 296,800 hot; Onyx 130,800 / 30,800 / ZPME 50 or 1,000 t.

## 4. Decisions (2026-12-12, multiple choice; each the recommended option)
- **D1 Bug 2:** [stated] "Drop the tolerance fix (Recommended)".
- **D2 The 081 check:** [stated] "Reword the check (Recommended)" (section 5).
- **D3 Fix 3's rule:** [stated] "Shown step when ≤ half as risky (Recommended)".
- **D4 Roll too:** [stated] "Same rule for both (Recommended)".

## 5. Checks (`wormhole_mass_check.py`)
- **Changes on purpose:** calc080 "nothing safe: the finisher isn't kept home" (D382 <50% Crit, Megathron + Battleship finisher): the step becomes the Battleship alone at ~1% risk.
- **Reworded (D2):** 081 "U210 roll, 3 Megathrons + Onyx, 30 holes: runs meeting a risky step aren't halved" → "the look-ahead meets a risky step in no more runs than hmNext, with no failures" (with fix 1: hmNext 16, look-ahead 11, failures 0, mean 8.57 vs 8.70 min). The Dec 5 note "the baseline improves too" was wrong: hmNext stays 16.
- **New:** U210 Roll from <10%, 3 Megathrons + Onyx finisher, ZPME 1,000 t, 31 × 3: no ZPME round trip, every run rolls, mean under ~8 min (mutant: the old `-keep`). N766 <50% Crit, Megathron + Battleship finisher, 31 × 3: at most 1 run closes (mutant: no `hmFinLess`, or its threshold 0). Look-ahead's risky runs > hmNext's (mutant for D2's case).
- The look-ahead's budget is wall-clock; the page check measured p90 5 ms, slowest 84 ms per decision with the fixes.

## 6. Info text, UI rules, data
- **Info text:** `whmap#mass` is at 210 of 210 words; "+ Finisher adds a light ship, kept until it's needed." stays true ("needed" covers "much safer"). No change.
- **UI rules:** none touched (no new element). **Stored data:** none (saved runs replay with the new rule from their logs; a run's past steps are kept as taken).

## 7. Risks (for the plan, not fixed here)
- 9 strands remain in 19,840: the knife-edge "No safe step left" / last-few-tonnes item (backlog-11).
- Heavy fleets with no light ship still strand in Roll (e.g. H900, 2 Megathrons, no finisher, from <10%: 40 of 93), with or without fix 3.
- The mass model is UNVERIFIED (±10% total, 50%/10% words, 5-minute polarization): every number inherits it.

## 8. Hand test
Commands and steps complete at delivery (build session). Content: in the Mass panel on a made-up H900 with 3 Megathrons + Onyx marked finisher, Roll, Show Info "less than 10%": the steps never send the Onyx out and back in ZPME; with a Megathron + a Battleship marked finisher, Crit at "less than 50%" when nothing is safe: the Battleship alone is the shown step.

Sources: none (no outside facts). The hull masses are the owner's own fits from the backlog item; the mass rules are the page's existing model (UNVERIFIED there, unchanged here).

## 9. Built (v2026.12.16.1, 2026-12-15, riding on 111)
As planned; `hmNext`, `hmPick`, `hmApply` and `hmLe` were byte for byte as at 2b4241b. Measured on the page's own code (`wormhole_mass_check.py` `SWEEP103`, 93 runs each, the steps shown): U210, Roll from less than 10%, 3 Megathrons + an Onyx finisher: 372 ZPME round trips and 2 strandings at 25.2 min on average before, none of either after; N766, Crit from less than 50%, a Megathron + a Battleship finisher: 51 of 93 runs closed the hole before, at most 1 after. The rule itself has its own case (exactly half is enough, a little safer isn't), instead of a mutant on its threshold's argument.
