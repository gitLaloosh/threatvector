# Mass panel redesign — mockup (rounds 1–5)

Plan: roadmap/mass-redesign-plan.md (layout F is the design; built as build queue 078, v2026.12.03.4). Built 2026-12-03 from main 584f22b (v2026.12.03.3); the build rebuilt it from these scripts on the same commit and committed it as `Claude outputs/mass_redesign_mockup.html` (test_mr.py: 678 checks, 0 failed).

The owner's words, by round:
- Round 1 (the backlog item widened to a redesign): "take some time to think about a re-design of the UI for it. give me various options and really focus on making the UI clean. bring information they need to know to the forefront. keep info to the point but give them access to the details." Layouts A–D beside Today.
- Round 2: "i'd like to see an option that separates the two options rather than nesting one inside the other." Layout E.
- Round 3: his eight answers (E; risk kinds both red with different words; the faster way whenever it exists; a taller phone sheet during a run; the next step under each answer; the hole gauge at the top, always; the new setup; Undo + More…) combined as layout F.
- Round 4: "i'll be honest, it still doesn't make sense. can we make it easier to understand visually?" F's tonnes gauge replaced by a ladder.
- Round 5: the owner's own gauge (Gone a threshold at the left end, Fresh at the right, < 10% red / < 50% amber / > 50% teal at 10/40/50% of the width, ranges as markers); answers in the same order with coloured words; the status line "Status · Jumps remaining · Time"; "Status after this jump:"; setup order < 10% · < 50% · > 50% · Fresh.

At the build review (not in the mockup): the faster way only when its plan is faster (D16), and "> 50%" cyan in the connection list too (D17).

Files:
- build_mr.py: `python3 -I build_mr.py <repo>/index.html mass_redesign_mockup.html` (a CSP with no network; appends proto_mr.js and boot_mr.js). `--base` builds the page's own panel only (with the build in place: the built panel, with the scenes).
- proto_mr.js: the layouts. Replaces `hmPanelHtml` (the page's stays under Layout "Today") and wraps `hmClick` for the new controls; the steps, odds, runs and answers are the page's own (`hmNext`, `hmPreview`, `hmApply`, …), untouched.
- boot_mr.js: seeds a made-up chain (CCP's own wormhole systems picked by class: a C2 home with a B274 to Rens, a K162 from a C3 whose far side is a D382, a K162 from a C5 whose far side is an H296), made-up saved fits (Megathron "Higgs roller" 296,800 / 196,800 t, Thorax "Finisher" 16,300 / 11,300 t) and hull masses (Buzzard, Heron, Orca, Capsule: invented), opens the Wormholes tab and the Mass panel, and shows the MOCKUP bar: Layout (F, E, A, B, C, D, Today) × scenes (Setup, Safe step, Polarized wait, Safe but slow, Faster picked, Risky: closes early, Risky: someone stuck, No safe step left, Finished). Scenes are played by answering as a real hole of a set total would.
- test_mr.py: `python3 -I test_mr.py mass_redesign_mockup.html` (Playwright, system Chrome, 1440 and 390 px): no page errors, no sideways scroll, four answers, the verdict tag per scene, the way cards, the More… menu, folds, setup segments and the Finisher chip, 44 px buttons on a phone.
- measure.py: where the last answer button sits (px from the panel's top) per layout and scene, at 1440 and 390.

Found while mocking (all in the plan, and built): the shared menu (`ctxMenuOpen`, in <body>) closed the Wormholes popover under it (LESSON #188); the page's auto-scroll to `.hm-now` hid the way picker under the sticky pinned line; amber already means "less than 50%", polarization waits and slow, so hot/cold stay plain.

Shortcuts not to copy into the build: the `.mr-*` classes are the mockup's (the plan's "Reuse, don't add" table maps them); page functions are replaced by name; `hmFitModes` / `hmHullModes` and `itSysName` (Rens) are stubbed.
