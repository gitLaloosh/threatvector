# Routes from a wormhole: mockup

Plan: `roadmap/wh-route-send-plan.md`. Built 2026-12-29 from main 67b47a2 (v2026.12.29.3), rebuilt for the repo from f0cce3b: `Claude outputs/routes_from_wormhole_mockup.html`. It shows the plan as approved, before the build review's additions (S10 to S13).

- `cp <repo>/roadmap/paths-to-you-mockup/mock.js .`, `python3 -I names.py <repo> names.json`, then `python3 -I build.py <index.html of f0cce3b> <out.html>`.
- `build.py`: made-up people and groups ("Mk …", "Mockup …"), and three changes to the page itself (a click opens no panel; Routes keeps a half-typed name; drawn routes survive a jump and go on arrival).
- `proto.js`: prototype laid over the page: `mkPlan` (the way from where you are, its exit, the next stretch of gates), the send items in the Wormholes menu, on Routes rows and in Intel's menu, the note, the ENTRANCE and EXIT tags, the dots between them and the destination marker. The build uses the page's own `itRpGo`, `itRpToHtml`, `ctxMenuOpen` and `itRpNote`.
- `boot.js`: a made-up chain (ends C-J6MT, Tama, Rens), three made-up logins, the MOCKUP bar.
- `snap.py <mockup> <shots dir>`: 24 checks at 1440 and 390 px, 0 failed.
