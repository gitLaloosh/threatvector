# The galaxy map with Intel off (mockup)

Built by build queue 110 as v2026.12.15.2; the plan is `roadmap/map-intel-off-plan.md` (the owner's decisions, the build review's answers and
what was built). The mockup is `Claude outputs/map_intel_off_mockup.html`, made on main f31ae94 (v2026.12.15.1). Made-up characters only (the
sw-icons mockup's three); their systems are stand-ins.

- `patch.py <index.html> <out>`: the prototype as text swaps (each anchor exactly once) on the page at f31ae94.
- `mock.js`: a dashed MOCKUP bar: Your system, Tracked, Example, Intel set up, Browser, Folder this visit and Open the gear. Click MOCKUP to
  hide the bar. Turn Intel on shows a note instead of starting Intel.
- `build.py <patched> mock.js <out.html>`: the CSP out, mock.js after the page's script.
- `snap.py <mockup> <dir>`: 1440x900 and 390x844, every state; each greyed press opens its panel and Escape closes it; no page errors.

The page differs from the mockup where the plan's sections 5b and "Built" say so (the mockup's own panel, dimming and tag became the page's
filter settings panel, its disabled look and its grey tag; the mockup lays the map out for Jita and let it read as your system).
