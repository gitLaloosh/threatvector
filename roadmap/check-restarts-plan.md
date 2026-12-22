# Check runs that don't start over (plan, 2026-12-21; build queue 123)

Status: **BUILT** 2026-12-21, page unchanged, branch 123-check-restarts. Section 0 is the build review: where it differs from the sections after it, it wins.
No version bump, no mockup, "Info text it touches: none", no UI rules touched, no server change.

The owner, 2026-12-21: "the check keep having to be restarted after a build is written and begins the testing process. we need to do something to avoid this as it's resulting in hours and hours of lost build time. other queued items sit idle while this is happening." Then: "I need you to figure out how to avoid this moving forward, write a plan and let the build session review it."

## 0. The build review (main 25bf891; the owner: "yes" to the changes and both questions)

- **D7 sets the order only; nothing is kept across a page edit.** Breaks made on purpose, each kept as a pass by D7 as written: `pdSize` (sa_size_check fails), 27 stand-alone `@media` lines (header_check 6 failures, layout_check 10), `dmgPoint` (chain step "damage chart vs pyfa", 244 mismatches), `INTEL_SHIPS`, `IT_WH_LIFE`, `CYNO_FIT` (their table steps report a change). Following every use instead of the area reruns everything for 2,252 of 2,406 area functions, so there is no safe middle.
- **The picker's gaps are fixed here too** (they affected `--auto`): `@media` lines, code and tables the chain tests.
- **A page changed during a run** counted the passes from before the edit (the runner before this too): the files are compared again at the end, and a difference is NOT FINISHED.
- **D1:** fighter_tile_check, fighter_picks_check and intel_check read METHODOLOGY.md, and header_check reads CNAME (found by the traced run, on this build's own list): `ALSO` names such a file for the checks that read it, so an edit reruns those and no others.
- **D2:** no lint on names. A check is traced again whenever the branch changed it, a helper, a tool or the lists. Tracing cost 7-17% on three checks.
- **Judging code is part of the fingerprint;** so are origin/main for a check that reads it, and local edits in the pyfa folder.
- **D5:** the second go is capped to fit one part of a run (wormhole_mass_check's double is 120 minutes, a part 110); a first timeout is saved; a timed-out program's children are stopped.
- **D4:** the runner leaves out the 15 chain steps that are fast lints (47 of 62 left). The server's mutants are saved by the server's files.

## 1. The rule this adds

A long run starts over only when something it tested has changed. Anything that can fail in minutes fails before the long part starts.

## 2. What was planned (`tools/run_checks.py`, `tools/pyfa_update_check.py`)

- **D1. Two fingerprints.** Page checks stop counting files that no page check opens (`NOT_PAGE`: lints, publish tools, the chain's tool, audits, documents). A file not on the list, or a new one, still counts, so a file missing from the list only costs time.
- **D2. The list is proven, not assumed.** `--check-inputs`: run each page check under `strace` and fail if it opened a listed file. `strace` doesn't see files read through git: the checks that use `git show` were read by hand (all ask for a fixed commit but ly_distance_check, which asks for origin/main).
- **D3. Time limits move to `tools/check_limits.json`** (the chain's and `SLOW`), which never counts.
- **D4. The chain is saved step by step.** `pyfa_update_check.py` gets `chain_steps()`; the runner runs and saves each step as `chain: <name>`. The version notice is asked every time, never saved. `--run` by itself works as before.
- **D5. Too slow is not failed.** Over its limit, a step or a page check runs once more at the end, alone, with twice the time. Passing then, it's reported SLOW; the limit is raised afterwards without losing anything. Failing or timing out twice still fails.
- **D6. Cheap things first, and stop there.** Fast lints, the served copy (`publish.py --size`), the page checks this branch changed, the chain, the rest. A failed lint or served copy ends the run before the long part; `--keep-going` overrides.
- **D7.** After a page edit, rerun what it can touch (the owner, before the review: "Only affected checks (Recommended)"). Changed: section 0.
- **D8. Before the long run** (CLAUDE.md "Checks"): write the pull request text, look at the screenshots, rehearse the hand test's steps, run the changed checks alone. While the run goes, review the next item's plan (reading only).

## 3. Why: the last six deliveries before it

A full run is 140-176 minutes on the build machine (2 cores). Four of six threw one away: a failed lint that didn't stop the run (twice), a page that couldn't be published, a wrong word found while reading the pull request text, one time limit raised in `tools/pyfa_update_check.py`.

## 4. Not in this build

The long run on GitHub's machines: its own plan (Project doc `github-checks-trial-plan.md`), not queued when this was built.

## Sources

Sources: none (no outside facts)
