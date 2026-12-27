# The Drifter mockup (research session, 2026-12-27, main 792d0ef)

Plan: `roadmap/sites-drifter-plan.md` (its "Built" part and section 0: what build queue 133 did differently). Mockup: `Claude outputs/sites_drifter_mockup.html`, approved by the owner ("looks good").

- `patch.py`: edits a copy of the real page **at 792d0ef** in place, with the new data inline and three made-up My Fits (mockup only).
- `snap.py`: presses and pictures at 1440 and 390 px.
- `shield.py`: the Drifter's kill time against a 0.02-second step simulation.

```
git worktree add ../base 792d0ef
PYFA_SRC=<Pyfa> python3 -I roadmap/sites-drifter-mockup/patch.py ../base sites_drifter_mockup.html
python3 -I tools/csp_hash.py --write sites_drifter_mockup.html
REPO=../base PYFA_SRC=<Pyfa> python3 -I roadmap/sites-drifter-mockup/snap.py sites_drifter_mockup.html shots
REPO=../base PYFA_SRC=<Pyfa> python3 -I roadmap/sites-drifter-mockup/shield.py sites_drifter_mockup.html
```
