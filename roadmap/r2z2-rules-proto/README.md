# Intel on a bad connection: the prototype

Built by build queue 101 as v2026.12.17.2; the plan is `roadmap/r2z2-rules-plan.md`.

- `patch.py <index.html> <out.html> --peek`: the plan's first version of the reader as text swaps on the page at 2b4241b to ca9bd42 (the reader
  was the same on all of them). The page differs from it where the plan's section 5b says so.
- The simulator (`r2rate.py` in the plan) became part 1 of `tools/page_checks/intel_bad_connection_check.py`: the page's own reader in Node on a
  stand-in clock against a made-up feed. It also runs on an older page: give it the file.
