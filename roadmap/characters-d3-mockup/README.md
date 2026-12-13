# Characters (delivery 3) mockup

Plan: `claude/roadmap/characters-d3-plan.md`. Built 2026-12-12 from main 729837a (v2026.12.13.1) and sent to the owner as `characters_d3_mockup.html`.

- `patch_d3.py`: the drawing only (what the rows, the heading's count, the switcher and your own map's pilot list show once EVE is read for every saved character); `chLiveOf()` stands in for the reader, which isn't in the mockup. Each replacement must match once.
- `mock_d3.js`: made-up characters ("Mk …"), corporations and alliances; CCP's login, ESI and the token store stood in (no network, nothing kept); `ch.live` filled by hand. Bar at the bottom left (mockup only): Characters, Switcher, Mk Bravo logs off, EVE downtime, Wormholes: pilots here, Reset.
- Build with delivery 2's `build_ch.py` (repo `roadmap/characters-d2-mockup/`): `python3 -I patch_d3.py <index.html> patched.html && python3 -I build_ch.py patched.html mock_d3.js characters_d3_mockup.html` (takes the CSP out).
- `snap_d3.py`: `python3 -I snap_d3.py characters_d3_mockup.html <shots dir>` (Playwright, no network; 1440 and 390 px; 35 checks).
- Page size (`tools/publish.py --size` on the patched page): served 759,250 bytes (main 758,943).
