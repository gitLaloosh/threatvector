# Intel in a wormhole, own-map recording, open on the last map (mockup)

Plan: `roadmap/own-map-recording-plan.md`. Made 2026-12-16 on main beff8b4 (v2026.12.16.2): `Claude outputs/own_map_recording_mockup.html`. It shows the plan as approved, before the build review's additions (the plan's section 2a: 137's drawn routes, the EXIT tags).

- `patch.py <index.html> <out>`: the prototype as text swaps (each anchor exactly once) on beff8b4's page (`git show beff8b4:index.html`).
- `mock.js`: a dashed MOCKUP bar: Jump a hole / Back to k-space (through the page's own `whSeen` and `shTrkJump`), Intel on/off, the shared map's state (Live, Offline, Viewer, not tracked, not on it), Reload, Start over. The map server is a stand-in and EVE isn't asked; the intel lines are the page's own made-up example (`IT_EXAMPLE`), the pilots made up.
- `build.py <patched> mock.js <out.html>`: the CSP out, mock.js after the page's script.
- `snap.py <mockup> <dir>`: 1440 and 390 px, every state, 58 checks, 0 failed.
- check_pii (names list, fingerprint matched): 0 names; the one embedded image is the page's own CCP login button.
