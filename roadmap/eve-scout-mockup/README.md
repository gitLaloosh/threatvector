# EVE-Scout on both maps: mockup

Research and decisions: `eve-scout-research.md` (Project doc). Built 2026-12-29 from main f0cce3b (v2026.12.29.4), sent to the owner as `eve_scout_mockup.html` (`Claude outputs/`).

- `cp <repo>/roadmap/paths-to-you-mockup/mock.js .`, `python3 -I names.py <repo> names.json`, then `python3 -I build.py <repo>/index.html <out.html>`. It needs index.html as it was on f0cce3b (`git show f0cce3b:index.html`).
- `route.js`: the routes item (`wh-route-send-plan.md`) taken as already built, cut down from its own mockup. Not part of this build.
- `scout.js`: this item. EVE-Scout's holes as extra edges in `whRtRows`; its map as a read-only front map through the shared maps' own switch (`shSwitch`, `shRo`, `shOnOwn`); the Maps row, the pill and its panel, the switch and Your ship in Routes and in Intel's settings, the marks on Intel's map.
- `boot.js`: 27 made-up holes with the real list's counts of 2026-12-29 by hub, class and size; the MOCKUP bar.
- `snap.py <mockup> <shots dir>`: 26 checks at 1440 and 390 px, 0 failed. `check_pii` run without the names list.

As mocked and to settle in the plan: the ship starts at "Cruiser or battlecruiser" (skips only frigate holes); Intel's map in k-space searches your own chain too while the switch is on (without it, gates and bridges only, as the routes plan says); the map's layout is fixed (hub in the middle, J-space and nullsec left, lowsec and highsec right), stacked under 900 px; Share, Mass and dragging on this map aren't decided.
