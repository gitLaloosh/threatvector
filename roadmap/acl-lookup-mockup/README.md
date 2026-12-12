# Access list lookup mockup

Plan: `claude/roadmap/acl-lookup-plan.md`. Built 2026-12-11 from main c517008 (v2026.12.11.3) and sent to the owner as `acl_lookup_mockup.html`.

- `patch.py`: the proposed page changes (D1–D6) on a copy of index.html; each replacement must match once.
- `mock.js`: a made-up shared map ("Mk Home chain", you its Admin) with nine made-up "Mk …" members, three corporations and two alliances; ESI's answers and the server stood in (no network). A bar at the bottom left (mockup only) types each case into the Add field: one match, a character and a corporation with one name, already on the list, a corporation, no match.
- `build_al.py`: `python3 -I patch.py <index.html> patched.html && python3 -I build_al.py patched.html mock.js acl_lookup_mockup.html` (takes the CSP out).
- `snap_al.py`: `python3 -I snap_al.py acl_lookup_mockup.html <shots dir>` (Playwright, no network; 1440 and 390 px; 49 checks: the rows' second lines, search by ticker and alliance name, no lookup while typing and one after, one match picked and added by Enter, two matches none picked and the picked one added, a corporation refused as Admin, already on the list, no match, Enter before the lookup only shows, typing on clears the preview, 44 px rows on a phone, no sideways scroll, no page errors).
