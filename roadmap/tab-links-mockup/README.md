# Mockup: a link for each tab, plus Copy link (System dossier, delivery 3)

For `roadmap/tab-links-plan.md` (the owner, 2026-12-09: [stated] "Yes, make a mockup (Recommended)"). Made by the research session from `main` 379d853 (v2026.12.09.1). The mockup itself: `Claude outputs/copy_link_mockup.html` (rebuilt from 379d853 by the build session, 2026-12-10, build queue 087).

- `build_dl.py <repo>/index.html out.html`: the real page with `mock_dl.js` in its head and `proto_dl.js` after its script; the page's CSP is replaced. The made-up data: an alliance (Mockup Hole Society: Deepwater, Lantern Works), visiting hunters (Mockup Night Hunters) and explorers, ~5 weeks of kills in four k-space systems. The pilot the mockup analyses is a hunter who is never caught (no losses, so no fit lookups).
- `mock_dl.js`: stand-in zKillboard (kills and losses for corporations, alliances and pilots; stats) and ESI (names, ids, affiliation, groups' and pilots' facts, systems, types, groups, killmails; an item it doesn't name gets a placeholder). Adapted from the system dossier mockup's `mock_sd.js`. Storage in memory.
- `proto_dl.js`: the mockup bar. **Today | After**, **Open a group**, **Analyze a pilot**, and the address the page shows. After: the address follows the tab in front (Group `#alliance=`, Pilot `#pilot=`, any other tab none), and a Copy link button sits before each dossier's ⓘ. A head's buttons are 44 px on a phone. A prototype only: it wraps `switchTab` and `pdRender` and watches the DOM; the build does it with `tabLinkSet` and `cfg.linkOf` (plan section 3).
- `snap_dl.py out.html shots/`: Today and After at 1440 and 390 px, each on a fresh page: the address per tab, the button's place and height, what Copy link copies (clipboard granted), no sideways scroll, no page errors. 2026-12-09: 38 checks, 0 failed.
- `check_pii` (names list fingerprint eb87…099): no names found; the one embedded image it lists is the page's own EVE login button (`SSO_BTN_IMG`, already reviewed in the repo).

The mockup is built from the page as it was before this delivery (379d853), so its "Today" is today's page; built from a later page its "Today" shows the delivered behaviour.

Run: `python3 -I build_dl.py <repo>/index.html "$PWD/copy_link_mockup.html" && python3 -I snap_dl.py "$PWD/copy_link_mockup.html" "$PWD/shots"`
