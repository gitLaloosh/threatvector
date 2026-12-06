# Mockup: Systems tab J-space support (System dossier, delivery 1)

For `roadmap/systems-jspace-plan.md` (the owner, 2026-12-06: [stated] "Yes, make a mockup"). Made by the research session from `main` c819abd (v2026.12.06.1). The mockup itself: `Claude outputs/systems_jspace_mockup.html`.

- `build_j1.py <repo>/index.html out.html [<system-dossier-mockup folder>]`: the real page with the **planned functions** beside today's: it copies `saActSystem`, `saSetHtml`, `saSetRender`, `saSetChange` from the page's source, applies the plan's exact replacements (`REPL`, which fail loudly if the page's text has moved), renames them `*_after` and adds `saMySys` (written to `after_j1.js`, generated, not kept). Made-up data from the system dossier mockup's `build_sd.py` (its data part; a C3 with ~2 months of invented kills, a chain Hek → C5 home → the C3).
- `mock_j1.js`: stand-in zKillboard and ESI (the dossier mockup's `mock_sd.js` + ESI's `/killmails/<id>/<hash>/` for the kills line).
- `proto_j1.js`: the mockup bar: you are in the C3 with Intel "on" (a made-up character, as the page's checks set it); **Today | After** swaps the four functions; Analyze; ⚙. The kills window is set to 72 h (the made-up kills are 1–3 days old).
- `snap_j1.py out.html shots/`: Today and After at 1440 and 390 px: the kills line, ⚙'s My location, suggestions for "J1", a typed J-name kept or refused, an unknown name; page errors; sideways scroll. 2026-12-06: 0 failures.
- `check_pii` (names list fingerprint eb87…099): 0 problems on the mockup, scripts and plan (the one embedded image is the page's own EVE login button, already reviewed).

Added at the build (build queue 084, v2026.12.06.2):
- **Rebuilding:** the "Today" text it replaces is main c819abd's, so build it from that commit's page (`git show c819abd:index.html > page.html`), not from a later one, whose functions are already the "After". The system dossier mockup (its `build_sd.py`) stays in the Project's `claude/roadmap/system-dossier-mockup/` until its own delivery: pass that folder as the third argument.
- The build differs from the mockup in one guard: the page's `saMySys` reads `whS && whInJ()` (as Intel's `whIntelSys` does), so the Systems tab never makes the Wormholes state by itself; what it shows is the same.
