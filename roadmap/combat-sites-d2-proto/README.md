# Combat sites guide, delivery 2 (will my fit do it?) + gas sites: prototype and mockup (research session, 2026-12-20, main bed82aa)

Built as build queue 116 (v2026.12.20.2): see `roadmap/combat-sites-d2-plan.md`, "Built". The build made these pieces the page's own
(`tools/gen_wh_sites.py` and `tools/wh_sites.txt` instead of `ext.py`; the guide's functions edited instead of `fc.js`'s wrappers; pyfa's
`startingCapacity` and `reload` in `capSimPyfa` itself instead of `npcCapSim`). They stay here as the mockup's sources, as the owner approved it.

Plan: `roadmap/combat-sites-d2-plan.md`. Research note: Project `claude/roadmap/combat-sites-d2-research.md`. Mockup: `Claude outputs/combat_sites_fit_mockup.html`
(sent to the owner 2026-12-20, "Looks right").

- `ext.py`: `data/wh-sites.json` plus delivery 2's fields (per ship `L`: shield/armour/hull HP and the four resonances; `na`/`nc`: neut GJ a
  cycle and cycle ms) and the 9 gas sites (kind `g`, one entry per class of the wiki's group range), from pyfa's copy of CCP's SDE.
  The build moved both into `tools/gen_wh_sites.py` / `tools/wh_sites.txt` (plan section 3); ext.py is a stand-in.
- `fc.js`, `fc.css`: the core (`npc*`: any NPC against your fit; kill order, damage falling as Sleepers die, the capacitor carried) and the
  guide's side (`whFc*`: the picker in Your DPS, the verdict, the per-wave "You:" line, gas sites). Builder style; overrides of the
  guide's functions are the prototype's way in: the build edited those functions instead.
  `npcCapSim` is a copy of the page's `capSimPyfa` that starts from a level (patch.py writes it in): the build added pyfa's
  `startingCapacity` (and `reload`, the plan's R1: this copy, like the port, ran every neut all wave) to capSimPyfa itself (plan 4.3).
- `patch.py`: puts them into a copy of the real page, the site file inline (`WH_CS_MOCK`) and, with `seed.json`, three made-up My Fits
  (Gila in use, Rattlesnake, Vexor; `fits.py`) when the browser has none for the mockup's own address.
- `snap.py`: the mockup's checks and pictures at 1440 and 390 px (ESI served from pyfa's SDE, `esi_from_sde.py`): 32 checks, all passed 2026-12-20
  (29 when the build rebuilt it from bed82aa).
- `num.py`: the numbers for 4 fits x 11 sites (plan section 15).
- `csp_load.py`: the mockup under its own CSP, no bypass (run it before sending a mockup). The first mockup sent 2026-12-20 used `eval`
  for the cap-sim copy; the page's CSP refused it, the script stopped and the owner saw no Wormholes tab (snap.py's `bypass_csp` hid it).
  Fixed the same night: `patch.py` writes the copy as plain code.
- `esi_down.py`: with ESI refused, opening a site makes one try (3 requests in 4 s at the build), not a loop.

Rebuild, on a checkout of bed82aa (`git worktree add <dir> bed82aa`). pyfa's static data: `git clone --depth=1 --filter=blob:none --sparse https://github.com/pyfa-org/Pyfa`
then `git sparse-checkout set --no-cone staticdata/fsd_built eos/capSim.py` (or a full clone at the manifest's commit):
```
PYFA_SRC=<Pyfa> python3 -I ext.py <bed82aa> wh-sites2.json
python3 -I patch.py <bed82aa>/index.html wh-sites2.json fc.js fc.css combat_sites_fit_mockup.html seed.json
python3 -I <bed82aa>/tools/csp_hash.py --write combat_sites_fit_mockup.html
REPO=<bed82aa> PYFA_SRC=<Pyfa> python3 -I csp_load.py combat_sites_fit_mockup.html
REPO=<bed82aa> PYFA_SRC=<Pyfa> python3 -I snap.py combat_sites_fit_mockup.html shots
```
Checked on the mockup: check_ui_rules 0, check_subtext 0, check_html_sinks at its baseline (1463), check_pii 0 problems with the names
list (fingerprint as the build-queue README; only the page's CCP login button image).
