# Admin dashboard mockup (plan `roadmap/admin-dash-plan.md`, build queue 096)

- `build_ad.py` makes `Claude outputs/admin_dash_mockup.html` from the built `admin.html`: the page standalone, with a MOCKUP bar of made-up
  answers. `python3 -I roadmap/admin-dash-mockup/build_ad.py` from the repo root.
- The research session's first version (2026-12-12, main 58583c7), which the owner approved, came with a prototype of the page, of the site's
  side (`patch.py`) and of the server (`server.patch`), and a click-through (`snap_ad.py`). The build replaced them: `admin.html`, `index.html`,
  `server/`, `tools/page_checks/admin_page_check.py`.
