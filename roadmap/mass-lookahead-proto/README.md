# Mass look-ahead: the offline grid (build queue 081)

The build session's scripts for the plan's offline grid (`roadmap/mass-lookahead-plan.md`, section 8), run on the page's own code. Made-up ships
the size of the research session's (a Megathron 196,800 / 296,800 t; an Onyx 130,800 / 30,800 / 50 t); holes by size only (375,000 t a jump).

- `ext.py <index.html> hm.js`: pulls the planner (`hmNext`, `hmApply`, `hmPoss`, `hmPick` and the rest) out of the page into a Node module.
- `grid.js <total t> <roll|crit> <Megathrons> <fin|nofin> [holes=300]`: `hmNext`'s steps against `hmPick`'s on that many hole masses over ±10%,
  answering truthfully: worst and mean minutes, failures, runs meeting a risky step, the slowest decision.
- `fine.js`: every 25 t over a 3,000,000 t Roll with 4 Megathrons + Onyx: where one rolls and the other doesn't.
- `results.txt`: the 24 fleets and the 25 t sweep on branch `081-mass-lookahead` (2026-12-04).

`python3 -I ext.py ../../index.html hm.js`, then e.g. `node grid.js 2000000 roll 3 nofin`.

The research session's prototype (`patch.py`, `lib.js`, `rule.js`, `rule_results.txt`) stays in the Project.
