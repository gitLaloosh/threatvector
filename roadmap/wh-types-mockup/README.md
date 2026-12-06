# Types lookup mockup

Plan: `roadmap/wh-types-lookup-plan.md`. Built 2026-12-05 from main 40d6967 (v2026.12.05.1) and sent to the owner as `wh_types_mockup.html`
(now `Claude outputs/wh_types_mockup.html`). Built as build queue 083 (v2026.12.06.1); the page's own code is in index.html (`whTy*`, `.wh-ty-*`).

Files:
- `gen_data_ty.py`: writes `data_ty.js` (not kept: regenerate it): each wormhole type's "from" classes, from Wanderer's community list
  (wanderer-industries/wanderer `priv/repo/data/wormholes.json`, MIT, commit 4d4a035, the one the page's statics pin; the file is the same at 9e36a42).
  `python3 -I gen_data_ty.py <wanderer>/priv/repo/data/wormholes.json <repo>/index.html data_ty.js` (99 types; R327 and O753 have no origin there).
- `proto_ty.js`: the prototype, appended after the page's own script. Wraps `whShellHtml` (the Types button after Mass and its `.wh-pop`), `whPop`
  (paint on open) and `whSelect` (the lit row follows the focus); adds `CARD_INFO['whmap#types']`. Seeds a made-up chain (CCP's own wormhole
  systems picked by class, a highsec system by ID; nobody in them). A bar: Open Types, focus the C3 / C5 / highsec exit, Reset.
- `build_ty.py`: `python3 -I build_ty.py <40d6967's index.html> data_ty.js proto_ty.js wh_types_mockup.html` (takes the page's CSP out).
- `snap_ty.py`: `python3 -I snap_ty.py wh_types_mockup.html <shots dir>` (Playwright, no network; 1440 and 390 px; 24 checks: the button,
  no sideways scroll, the toolbar fits, the lit row, details on tap, the phone list and its 44 px targets, Esc closes it, no page errors).
  Offline the highsec system shows as its ID (k-space names come from the network).

The mockup predates the owner's D16 (a Pochven system lights the Pochven row): the build does it, the mockup lights NS.
