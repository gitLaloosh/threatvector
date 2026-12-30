# Favorites: mockup

Plan: `roadmap/favorites-plan.md`. Built 2026-12-29 from main f0cce3b (v2026.12.29.4), sent to the owner as `favorites_mockup.html` (second version: a right-click on a favorite sends a route).
It needs that commit's page (`git show f0cce3b:index.html`): 137 has since built two of the changes it patches in.

- `cp roadmap/paths-to-you-mockup/mock.js .`, `python3 -I roadmap/route-send-mockup/names.py <repo> names.json`, then `python3 -I build.py <that index.html> <out.html>`.
- `build.py`: made-up people and groups ("Mk …", "Mockup …"), and three changes to the page itself (a click opens no panel; drawn routes follow you; suggestion lists pick on the main button only).
- `route.js`: 137's send items, shortened from `roadmap/route-send-mockup/proto.js` (no destination, EXIT or ENTRANCE tags, no button on Routes rows).
- `proto.js`: prototype laid over the page: the star button on each map, the list, notes, a row's own menu, the menu items, the search list's menu (right-click, Shift+F10, press and hold). In memory only.
- `boot.js`: a made-up chain, favorites and two logins (EVE's answer is made up: nothing is sent), the MOCKUP bar.
- `snap.py <mockup> <shots dir>`: 84 checks at 1440 and 390 px, 0 failed.
