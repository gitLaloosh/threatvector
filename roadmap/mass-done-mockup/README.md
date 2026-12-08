# Mass "Done" and pinned runs — mockup

Plan: `claude/roadmap/mass-done-plan.md`. Built 2026-12-07 from main 88bb139 (v2026.12.06.2). The mockup HTML (`mass_done_mockup.html`) goes into the repo's `Claude outputs/` with the build; these scripts rebuild it.

The owner's words: (2026-12-06) "when you finish the current run it doesn't allow you to do a "save" on it and move to another hole", "Done", "back to empty", "add the ability to pin runs so you can easily see the steps and results from that run"; (2026-12-07) pinned group on top, "by connection type and then newest", A to Z by code, every saved run unfolds, read the steps only, Pin on each row and on the end card.

Files:
- `build_md.py`: `python3 -I build_md.py <repo>/index.html mass_done_mockup.html` (a CSP with no network; appends proto_md.js and boot_md.js). `--base`: the page's own panel only.
- `proto_md.js`: layout "After". Replaces `hmEndHtml`, `hmRunsHtml`, `hmMoreOpen`, `hmRunSave`, `hmLinksHtml`, `hmTypeBoxHtml`, and wraps `hmClick` / `hmChange` by name; layout "Today" calls the page's own. The runs, replay, steps and questions are the page's.
- `boot_md.js`: adapted from `roadmap/mass-redesign-mockup/boot_mr.js`. Seeds the same made-up chain (CCP's own wormhole systems picked by class: a C2 home with a B274 to Rens, a K162 from a C3 whose far side is a D382, a K162 from a C5 whose far side is an H296), made-up saved fits (Megathron "Higgs roller", Thorax "Finisher"), and five made-up saved runs played by the page's own planner (three pinned; times invented). MOCKUP bar: Layout (After, Today) × scenes (Finished run, Finished: More…, After Done, Saved runs).
- `test_md.py`: `python3 -I test_md.py mass_done_mockup.html` (Playwright, system Chrome, 1440 and 390 px): 132 checks (Done, Pick a hole, More… › Done, pin on the end card kept through a save, groups and order, unfolding, Pin / Unpin, delete a pinned run, an older page keeps runs and pins, 44 px, no sideways scroll, no page errors).
- `snap_md.py`: screenshots of each scene and layout at 1440 and 390.

Shortcuts not to copy into the build: page functions replaced by name; `hmFitModes`, `hmHullModes` and `itSysName` (Rens) are stubbed. The plan's "Reuse, don't add" table maps the CSS.

Build queue 085 (v2026.12.08.1): rebuilt from main 88bb139's page (`git show 88bb139:index.html`), since layout "Today" must be the page before the build; 132 checks, 0 failed. Built from a later page, "Today" would show the build's own Done.
