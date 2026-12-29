# Mass panel: Cheat Sheet tab and hole types by location (mockup and number checks)

Plan: `roadmap/mass-cheat-sheet-plan.md` (build queue 136). Mockup built 2026-12-28 from main 31888f2 (v2026.12.27.2): `build.py`'s heading says how. It is what the owner approved; section 3a of the plan lists what the build changed. Build queue 135's "faster way" scene is left out (135 is live).

- `proto.js`: layout After (page functions replaced by name: not the build's code). `boot.js`: the made-up chain, fits and scenes. Ship masses are made up.
- `one_pass_check.py`: `python3 one_pass_check.py ../../index.html` (needs numpy and scipy) checks the page's One pass counts (`HM_PASS`): fresh and used holes, and the least mass left solved exactly (`one_pass.py`'s `worst`), each ship's mass varying on its own. Run it after any change to `HM_PASS`. Run at the build, 2026-12-29: every line passes.
- `d845_check.py`: the 5,000,000 t list, 1 to 7 ships in random orders.
- The normal sheet's counts (`HM_SHEET`) are played by `tools/page_checks/mass_sheet_check.py`. The search they came from is the Project doc `claude/roadmap/mass-cheat-sheet-mockup/sheet_counts.c`.

## Why counts (the owner, 2026-12-28)
"99% of the time i'm using multiple rollers ... keep the steps (if possible) limited to a couple of lines. 3 hot / 1 cold or 2 hot / 2 cold etc."
1. A closing hole strands someone only if it closes before the last jump in. So the last one in goes hot to roll, and any other order is safe with these counts.
2. The start can't close a fresh hole. Its last jump goes in cold: that protects best against a hole that wasn't fresh. Less than 50% before the start is done: not fresh, use New Run.
3. Less than 10%: nobody else goes out. Ships still out come in cold; to roll, the last one comes in hot, then the HIC finishes.
- 3,300,000 t, under 50% to roll, stays 3 hot 3 cold (closes 56%), not 4 hot 2 cold (95%, 15,000 t spare, can strand on a used hole) (the owner: "your recommendation is fine.").
- 750,000 t types stay with New Run: a hole used before you came could strand you up to 38% of the time.

## One pass
Since v2026.12.29.3 only where it also crits in fewer jumps or closes more often (the plan, section 3c). Every ship out once, then in once, cold first both ways; shown only where nobody is stuck on a fresh hole, with at least 45,000 t spare in the exact worst case and at most 0.6% stuck on a used hole. Left out: 1,000,000 t (all out at once can strand on a used hole) and 750,000 t.
The owner's own way on a 3,000,000 t hole, 5 hot out and 5 hot in: 0.8% stuck on a fresh hole, 49% closes, about 6% at worst on a used one. Not on the sheet: the safer 5-ship plan is, though it closes less often (the owner: "yes").
