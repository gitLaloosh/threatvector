# Online / offline on a shared map: mockup

Plan: `roadmap/sh-online-count-plan.md` (build queue 108). Built 2026-12-14 by the research session from main 6d8dfeb (v2026.12.14.1) and sent to the owner; rebuilt by the build session with the unknown line's D9 wording as `Claude outputs/sh_online_mockup.html`.

- `patch.py`: the page change as text swaps on a copy of index.html (each must match once): `shOnSplit`, `shOnText`, `shOnPillHtml`, `shOnRowHtml`, `shOnSecHtml`, `shOnUnkHtml`; the pill, the Maps list's row, the panel's Online / Offline rows; `sh-avoff` added to 092's dim rule. The build applied it to index.html.
- `mock.js`: made-up characters ("Mk …"); CCP's login, ESI and the map server stood in (no network, nothing kept). Scenes on a bar (bottom left; top on a phone): 3 online, 6 offline (2 logged off with places, 1 with a place and no online state, 3 with no place), Panel, Maps list, All online (+ panel), Nobody online (+ panel).
- `build_on.py`: `git show 6d8dfeb:index.html > main.html && python3 -I patch.py main.html patched.html && python3 -I build_on.py patched.html mock.js sh_online_mockup.html` (takes the CSP out).
- `snap_on.py`: `python3 -I snap_on.py sh_online_mockup.html <shots dir>` (Playwright, no network; 1440 and 390 px; 45 checks: the pill's words in each scene, short on a phone with one span visible, online faces first and offline dimmed, the panel's rows and the unknown line, the Maps list's row, the pill on screen, no sideways scroll, no page errors). 45 passed at the build.
- On the patched page: check_ui_rules 0, check_subtext 0, check_html_sinks 0 new (baseline 1487). check_pii (names list copied in, fingerprint matched): 0 problems.
