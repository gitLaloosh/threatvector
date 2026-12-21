# NPC view mockup (research session, 2026-12-20, main f6e18b7)

Built as build queue 120 (v2026.12.21.1): see `roadmap/npc-view-plan.md`, "Built". The page's own code is in `index.html` ("NPC details"); these stay
as the mockup's sources, as the owner approved it.

Mockup: `Claude outputs/npc_view_mockup.html`.

- `npc.js`, `npc.css`: the reader (`npcRead`), the cards, the panel, the names as buttons. Builder style.
- `patch.py`: puts them into a copy of the real page and turns the NPC names into buttons where the build did; the site file inline and three made-up
  My Fits (`roadmap/combat-sites-d2-proto/seed.json`) are mockup only.
- `snap.py`: checks and pictures at 1440, 1024 and 390 px, all passed 2026-12-20, again at the build (ESI served from CCP's data).

On a checkout of f6e18b7 (`git worktree add <dir> f6e18b7`):
```
python3 -I patch.py <f6e18b7> npc_view_mockup.html
python3 -I <f6e18b7>/tools/csp_hash.py --write npc_view_mockup.html
REPO=<f6e18b7> PYFA_SRC=<Pyfa> python3 -I snap.py npc_view_mockup.html shots
```
