# Connection line menu mockup (right-click a line)

Plan: `roadmap/conn-menu-plan.md` (build queue 095). Built 2026-12-12 from main 58583c7 (v2026.12.12.1) by the research session and sent to the owner as `conn_menu_mockup.html` (now `Claude outputs/conn_menu_mockup.html`, rebuilt from these scripts by the build session: 65 checks, 0 failed).

- `patch.py`: the proposed page changes on a copy of index.html (each replacement must match once): `whLinkAt` (the line under a point), the line menu (`whLnMenuHtml` / `whLnMenuOpen` / `whLnAct`, in the system menu's element), right-click and press-and-hold on a line, seven life values grouped into four looks and counted down from when they were set (`IT_WH_INFO_TXT.life`, `WH_LN_DASH`, `whLifeNow`, `l.lt`, kept by `whRead`), the Drifter mark, the highlight while its menu is open, the Mass icon and × in the heading's top right (the Mass icon sets `whS.hmWant`, read by `hmOpen`), Remove with a question.
- `mock.js`: six of CCP's J-code systems (the first in the page's table) and five connections, one per look (not set; < 16 h set 8 h ago (shows < 12 h), reduced, large; end of life, critical; under an hour, small; Drifter, XL), placed apart; one end ID on one connection.
- `build_lm.py`: `git show 58583c7:index.html > main.html && python3 -I patch.py main.html patched.html && python3 -I build_lm.py patched.html mock.js conn_menu_mockup.html` (takes the CSP out).
- `snap_lm.py`: `python3 -I snap_lm.py conn_menu_mockup.html <shots dir>` (Playwright, no network; 1440 and 390 px; 65 checks).
- The build differs from the mockup where the build review decided (the plan's D14–D24): the Drifter diamond and the menu's Drifter check are hot pink (`--it-wh-drifter`, D15; the mockup drew them lilac), the rows use the Mass panel's own `hmSegBtnsHtml`, and snapping to the grid (section 13) has no mockup. The built page is checked by `tools/page_checks/wormhole_lines_check.py`.
- No player names anywhere (CCP's system names, made-up IDs).
