# Combat sites guide: mockup and data prototype (research session, 2026-12-12, main 729837a; built as 106)

Plan: `roadmap/combat-sites-plan.md`. Mockup: `Claude outputs/combat_sites_mockup.html` (the copy in the repo was rebuilt by the build session on
main 59c47ec, v2026.12.14.2, the same scripts: what the owner saw on 2026-12-12 plus 099's new map header).

- `wh_sites.txt`: the hand-kept site table, 48 sites (C1–C6: 4 combat, 2 data, 2 relic each), adapted from the EVE University wiki's per-site pages (CC BY-SA 4.0). The build copied it to `tools/wh_sites.txt` (that copy is the one kept up to date).
- `gen_wh_sites.py`: the generator prototype (table + CCP's Sleeper stats via `tools/pyfa_sde.py` → `wh-sites.json`). The build turned it into `tools/gen_wh_sites.py` with `--write`, `--check`, `--self-test` (plan 3.2); on pyfa 7e6b50c both write the same ships and sites.
- `cs.js`, `cs.css`: the guide's code and style as the mockup runs them (builder style: `check_html_sinks.py` at its baseline on the patched page). The build's copy fetches `data/wh-sites.json` (WH-07 on a failure) instead of the inline `WH_CS_MOCK`.
- `patch_cs.py`: puts them into a copy of the real page with the data inline (`WH_CS_MOCK`, mockup only). Its anchors held on main 59c47ec.
- `snap_cs.py`: the mockup's checks and pictures at 1440 and 390 px (all passed 2026-12-12 on 729837a and 2026-12-14 on 59c47ec).

Rebuild (pyfa's static data: `git clone --depth=1 --filter=blob:none --sparse https://github.com/pyfa-org/Pyfa` then `git sparse-checkout set staticdata/fsd_built`):
```
PYFA_SRC=<Pyfa> python3 -I gen_wh_sites.py <repo> wh_sites.txt wh-sites.json
python3 -I patch_cs.py <repo>/index.html wh-sites.json combat_sites_mockup.html
python3 -I <repo>/tools/csp_hash.py --write combat_sites_mockup.html
python3 -I snap_cs.py combat_sites_mockup.html shots
```
(`patch_cs.py` takes a page from before 106: the page now carries the guide itself.)

Peaks per class (hardest wave DPS, CCP's numbers; for tuning the ship-line steps): C1 155–300, C2 306–598, C3 593–1,424, C4 665–2,156, C5 1,572–3,209, C6 3,059–6,059. At the build review (2026-12-14) 13 of the 48 sites read a step off their class's usual line (the line goes by the site's own hardest wave); the owner kept the steps as planned ("yes").
