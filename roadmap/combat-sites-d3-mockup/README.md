# Signature, speed and range mockup (research session, 2026-12-20, main f6e18b7)

Plan: `roadmap/combat-sites-d3-plan.md` (its section 0: what build queue 122 did differently from this mockup, faults found in it included). Mockup: `Claude outputs/combat_sites_applied_mockup.html`,
both builds in one: 121 built their damage on you, 122 the rest.

- `mock.js`, `mock.css`: the core (`npc*`) and the guide's side (`whFc*`, `whCs*`). Declared after the page's own functions of the same name, which they replace; the build writes them in place.
- `patch.py`: puts them into a copy of the real page **at f6e18b7** (since build queue 120 the page has its own `npcSum`), with the Sleepers' extra stats inline
  and three made-up My Fits (mockup only). Needs beside it `ext3.py` (here) and `seed.json` (`roadmap/combat-sites-d2-proto/`).
- `snap.py`: presses and pictures at 1440 and 390 px for the fit files given to it, all passed 2026-12-20.
- What the builds changed: 121's differences are in `dscan-tool-history/` (the note of its delivery).

```
git worktree add ../base f6e18b7
cp roadmap/combat-sites-d2-proto/seed.json roadmap/combat-sites-d3-mockup/
PYFA_SRC=<Pyfa> python3 roadmap/combat-sites-d3-mockup/patch.py ../base combat_sites_applied_mockup.html
python3 -I tools/csp_hash.py --write combat_sites_applied_mockup.html
REPO=../base PYFA_SRC=<Pyfa> python3 roadmap/combat-sites-d3-mockup/snap.py combat_sites_applied_mockup.html shots <fit.eft>
```
