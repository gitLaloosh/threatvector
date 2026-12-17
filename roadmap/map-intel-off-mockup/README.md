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


## The research session's notes (kept whole, 2026-12-16)

Mockup asked for 2026-12-14 ([stated] "yes"). First built on main 59c47ec (v2026.12.14.2); `patch.py` re-applied and `snap.py` passed on f31ae94. The system names come from ESI once (as Intel asks), else a short list of the systems used here.

- **`patch.py`:** `itGlSys` without `it.on`. The setup steps leave the card: Intel's settings open in every state, numbered 1–4 with an amber-edged how-to line and Log Chat to File until Intel is set up (`itSetupLineHtml`); the gear is amber (`itSetupDue`: Intel can run here, is off, no other tab has it, and no folder or channel yet, or the folder needs its OK this visit), with a hover that says why (`itGearTitle`); the switch's hover points at the gear. While the gear is amber the same line also shows once on the card under the intro, its link opening the settings (`itSetupCardHtml`). The card with Intel off: the live map at the top (`itOffMapHtml`), then the example. (An earlier round put the map after the steps while Intel wasn't set up; replaced by this.)
- **No system of yours** (not logged in, no permission): the whole galaxy (`IT_OFF_CENTER` only lays it out), no pin, "YOU" label, edge arrow, Center on me, region of yours, Map: within or fade. Intel reports, Kills from Intel, Paths to you and Near You's button (and, with no system, Jumps from you and Distance) greyed but pressable (`itOffNeed`, `itOffDimPaint`); a press opens a small panel (`itOffShow`: shared close, Escape, a press outside; on a phone across the map's foot) with Turn Intel on, Set up Intel, Open the EVE settings (no system), or the browser note (no button).
- **Tracked characters** as a cyan diamond and name (`itMapTrkDraw`, from `shTrack()` and `chLiveOf`), in the legend too. The legend with Intel off drops rings, gang sizes, alert range, Near You fade and kills (`itOffLeg`). The example loses its map picture and its map note: four numbered notes in its own order, the map in an unnumbered line in its foot.
- **`mock.js`'s bar:** Your system (From EVE, T5ZI-S / None), Tracked (2 / None), Example (Shown / Closed), Intel set up (Not yet / Yes, off), Browser (Chrome / Edge, Can't run Intel), Folder this visit (Allowed / Needs your OK) and Open the gear.
- **`snap.py`,** all 64 states: the live map drawn, which buttons are greyed, pin / Center on me / "you" only with a system, tracked characters in the legend, the example's 4 notes (none on the live map, the map line in its foot), no sideways scroll; a greyed press opens its panel and Escape closes it; no page errors. 2026-12-14: 0 failed.
- **Not settled by the mockup** (for the plan): tracked names can overlap each other or a system name at a far zoom (the mockup draws them with no placer); `intel_example_check` counted 5 markers (4 with this change); a saved Only filter that needs Intel is ignored while greyed (the mockup starts from Security); the info text (`intel` at its cap, `intel#game` "while Intel runs", Sov hubs' "while the map updates (Intel on)").
