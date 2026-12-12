# Online-only pilots mockup (build queue 092, delivery 1)

Plan: `roadmap/online-pilots-plan.md`. Built 2026-12-11 from main c517008 (v2026.12.11.3) by the research session and sent to the owner as
`online_pilots_mockup.html`; rebuilt the same way by the build session for `Claude outputs/online_pilots_mockup.html`.

- `patch.py`: the proposed page changes on a copy of index.html (each replacement must match once): the dim row look, `shPilotsIn` / `shPilotsAt` filter, the "N pilots · M online" headings, the Pilots switch in Wormholes settings (`data-wh-sw="pilall"`, key `tvWhPilAll`).
- `mock.js`: nine made-up "Mk …" pilots (online, logged off, unknown) on four of CCP's wormhole systems on your own map (the same pieces work on a shared map).
- `build_d1.py`: `git show c517008:index.html > main.html && python3 -I patch.py main.html patched.html && python3 -I build_d1.py patched.html mock.js online_pilots_mockup.html` (takes the CSP out).
- `snap_d1.py`: `python3 -I snap_d1.py online_pilots_mockup.html <shots dir>` (Playwright, no network; 1440 and 390 px; 29 checks: counts online only by default, nothing stored until the switch is touched, the switch and its heading, counts with logged-off pilots, the hover list and Pilots here headings, dimmed rows online first, no sideways scroll, no page errors).
- Sender and server parts (D1–D4) aren't in the mockup: they show nothing new on screen.
- The build differs from the prototype in small ways (the plan's "Built" section): the state word is `--text-dim` (check_subtext refuses `--text-faint` for text), the Pilots part of the settings is static markup painted on opening, and the freshness limit is 5 minutes.
