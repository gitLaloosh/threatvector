# Group Analyzer fight rule: simulation (research, 2026-12-02)

Why one "fight" ran 6 h 40 over 41 systems (owner's screenshot, v2026.12.03.1), and which rule fixes it. Everything is made up: pilots and groups are numbers; the map is the page's own stargate table (INTEL_JUMPS).

- `make_bits.py <clone>/index.html` → `page_bits.js` (the page's stargate table, itJumps, itNeighbours and gdFights, copied, not changed). Run it first.
- `sim.js [seed]`: one made-up day of a big null-sec alliance (9 roaming gangs with reshipped pilots, a 150-pilot brawl, 15 hunters, ratters dying to 2 roaming hostile fleets; 3 in 10 engagements spill across a gate). The truth: each item's engagement and gang.
- `rules.js`: `fights` = gdFights with knobs (gap, jumps, share); `anchored` = the proposed rule.
- `run.js [days]`: compares the variants; checks that the "now" variant equals the page's gdFights.
- `console_check.js`: paste into the live page's console with a group open: today's rule vs the proposed one on the kills the tab read (counts only).

Result (20 days, main 0d91b1e): today's rule ~11 fights a day, widest 26 systems / 10 h; anchored 30 min / 1 jump / merge nearby (K) ~83 a day, widest 6 systems (an anchor and its neighbours) / 4.5 h of unbroken fighting, 26 fights over 20 days reaching past 1 jump from their busiest system (116 today), 57 of ~2,490 engagements split (2.3%).

**Built (077, v2026.12.03.3):** the page's `gdFights` is now the anchored rule (K plus the same-system last pass, D4). `run.js`'s "now" check compares the 3-hour variant with the page's gdFights, so run `make_bits.py` on main before 077 (0d91b1e or c4715fe) for that check; on a later page it reports false by design. `make_bits.py` also writes the 077 constants so the new gdFights runs here. `console_check.js` and `console_check2.js` were written for the page before 077 (they call the old gdFights as "today's rule"). The page's own check of the rule is `tools/page_checks/group_analyzer_check.py` (`s_rule`).
