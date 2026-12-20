# LESSONS_LEARNED.md review, 2026-12-12

Status: **BUILT 2026-12-20 (build queue 098, v2026.12.20.1; see "Built" at the end)**. Was: **PLAN READY 2026-12-12, queued as 098** (claude/build-queue/098-lessons-review.md) (research session, against main baba728, v2026.12.12.2). The owner's decisions are in "Decisions" below. The build session applies the "Findings" table, the see-also lines and the nits to LESSONS_LEARNED.md, removes the two leftover `.replace` calls (#104), fixes the `cap_sim_oracle.py` comment (#3) and adds the dead-names check (`tools/check_lessons_names.py`, section below). Because #104 touches index.html, this is a page delivery (a version tag), not "page unchanged".

## Decisions (the owner, 2026-12-12, multiple choice, all "(Recommended)")
- [stated] "Yes, queue them (Recommended)": every fix below goes to a build session as one queue item.
- #104: [stated] "Remove the two calls (Recommended)": index.html:13178-13179 lose `.replace(/"/g, '&quot;')` (found while planning: `boostTitle` (index.html:13164) escapes `b.chargeName` with escapeHtml but not `b.name`, so the `.replace` is what keeps a quote in a module name from breaking the attribute today; dropping it means escaping `b.name` inside `boostTitle` the same way (not wrapping the whole title, which would escape chargeName twice)), so #104's mark becomes true as written.
- The `shAuth` wait: [stated] "Add it to 097's queue file (Recommended)" (done 2026-12-12: a line at the top of 097's queue file; the plan doc predates it).
- Going forward: [stated] "A check for dead names (Recommended)", then (asked whether to add it to 098) [stated] "add it": the "Dead-names check" below is part of 098. Also, at his request ([stated] "can we schedule a recurring check to evaluate this so we're not limiting to looking for dead names?"), a weekly scheduled review of the advice itself ("Weekly lessons review", Mondays 13:39 PT; log `claude/reference/lessons-review-log.md`): not part of this build.

## Why
The owner, 2026-12-12: [stated] "when is the last time we looked at the lessons learned and tried to identify any that are out of date or simply wrong?", then [stated] "a panel review is fine. go with your recommendation." The only full review before this was 2026-10-30 (history doc `2026-10-30_lessons-index.html`, 104 entries). Now 193 entries, ~272 KB.

## How
Panel review: two helpers, each took half of the entries in file order (A: 90, Phase 1 and early Phase 2; B: 103, the rest), checked every name, file, tool, rule and number against main, then each re-checked all of the other's flagged verdicts and spot-checked 13-14 of the other's OK ones. The research session then re-checked every flagged verdict below against the repo itself.

**Result:** 176 OK; 17 need a change. Nothing is WRONG in the sense of advice that was never true; the problems are advice a later fix overturned, names and tools that moved, and two entries whose bodies still teach what the Index already calls out of date.

## Findings (most harmful first). All checked by the research session unless marked.

| # | Verdict | What's wrong (evidence on main baba728) | Proposed fix |
|---|---|---|---|
| 93 | Partly superseded by #102 | Body (LESSONS_LEARNED.md ~2262) still says "look ahead, skip it, and ask again later" for missing feed numbers. #102 found the numbers were never missing (a cache); the page now waits 6 s and asks for the same number, reading past it only once sequence.json is past it (index.html:28423-28432). The Index line says this; the body doesn't. | Note at the top of the body: "Partly superseded by #102: don't look ahead or skip; a number is read past only once sequence.json is past it. The pacing advice stands." |
| 3 | One sentence superseded by #34 | "Compare after rounding pyfa's raw values the JS way" (line 775). Since v2026.10.14.22 the tool rounds like Python (pyRound, ties to even); regression_suite/compare_cap_sim.mjs:49-51 rounds the reference that way. Followed as written: false mismatches on exact ties. | "Round pyfa's raw values the way pyfa does (Python round(), ties to even; the page's pyRound, #34)." Also the stale comment tools/cap_sim_oracle.py:41-42. |
| 82 | Stale | Says lints skip long no-whitespace strings (`len > 400`, line 2409). A 256-character base64 string (GAME_DATA_PENDING, 2026-11-11) hung the lint again under that cutoff; fixed in build queue 037 by running the pattern only on text containing " card" (tools/check_card_names.py:150-152). | Add "Again (build queue 037): a length cutoff isn't enough; run a backtracking pattern only where a cheap test says it can match, or remove the nested repeat." |
| 157 | Stale | "`ssoAccess` itself may only be called from [esiFetch]" (line 1417). Shared maps (v2026.12.11.3, #108) added `shAuth` (index.html:39280-39283); check_request_gates.py allows both. | "called only from esiFetch and shAuth (check_request_gates.py); every caller waits for sso.retP first." See the code concern below. |
| 84 | Placement superseded by #95; Index line misleads | Index: "a switch shown on every tab needs no twin on the page it controls"; body: "v.97 kept the Intel slider and removed the card's". #95 (v2026.10.29.1) moved the switch back to the card; the header shows only the "N near" pill (index.html:32071). | Mark the placement superseded by #95; keep "one state, one control". Index: "One state, one control: a second place may show the state, not switch it (the switch lives where the thing is, #95)." |
| 89 | Stale | Body states the 404-without-CORS-header and the 3-hour-stale sequence.json as current; both changed at zKillboard 2026-10-29 (index.html:29929-29932, the page's own record). Index notes it; body doesn't. | Same note at the top of the body. |
| 178 | Stale; narrowed by #190 | Names `hmSlowHtml` (line 1319): removed in 105b006 (v2026.12.03.4, #93), now `hmSlow` (index.html:38592) and `hmWaysOf`/`hmWaysHtml`. #190 says a held-back safe step is picked when everything else is risky. | Rename; add "See also #190" to the body and the Index line. |
| 1 | Stale | "Not yet covered by the audit: speed/agility/mass…, damage/rate of fire (SHIP_ROLE_BONUS, hand-made), and drones/EWAR" (line 374). All now generated from pyfa and diffed: tools/gen_speed_table.py, gen_hull_damage_table.py (+ audit_firepower.py), gen_ewar_table.py, gen_projected_table.py, all in pyfa_update_check.py; SHIP_ROLE_BONUS is 7 special editions only (helper A, index.html:6344). | Replace the bullet with the list of generators. |
| 6 | Stale (never existed) | Points to "`parseEftFit()` (`run_eft.mjs`)" (line 808); no run_eft.mjs in any commit. | tools/independent_checks/eft_engine.py (`run_efts`, via buildFitFromEft; tools/README.md:180); regression_suite/scaffold_golden_fit.mjs for killmails. |
| 13 + Checklist 13 | Stale | "byte-verify every file after writing to the user's machine" (lines 329, 2998). Delivery is a branch + pull request since 2026-11-03 (CLAUDE.md step 5); writing to his folder is the fallback for a session without write access (CLAUDE.md:110-111). | Scope both to that fallback. |
| Checklist 11 | Stale (never existed) | Names `diffall` (line 321); no such tool in any commit. | Point at regression_suite/dump_results.mjs on both builds, diffed (helper A also suggests compare_fit_stats.py). |
| Orphan block | Structural | LESSONS_LEARNED.md:2129-2143, inside #102: a headless copy of #101's body starting mid-word ("'s border shorthand…"), from fe1a461 (v2026.10.30.2). Unnumbered, so the index check can't see it. | Delete it (no number changes). |
| 104 | Its mark overstates | Mark says the `.replace(/"/g,'&quot;')` workarounds are gone; two remain at index.html:13178-13179 (`boostTitle` in `title="…"`), harmless (the page's own text). | Decided: remove the two calls, escaping `b.name` inside `boostTitle` (see Decisions); the mark then stands as written. |
| 109 | Example gone | `itNearFit` example ("word kept on one line… row stacks"); layout D made it a no-op (index.html:31152). | "(Example from before layout D; the rule stands.)" |
| 117 | Example gone | `.pf-hit` and `#myShipChip`: 0 hits, removed in 6e9b478 (v2026.11.10.1). | Same kind of note. |
| 110 | Example gone | Quoted header "as they were when you opened this": 0 hits (removed a6527e9). `fk.picks` is still the snapshot. | Drop the quote. |
| 135 | Minor | "at most 15 x 7 small numbers" (line 1718); `ESI_KINDS` has 13 kinds now (index.html:5242). | "one count per kind (13 today) x 7". |

**See-also lines** (no content change; numbers are never deleted): #106 → #189 (lookups marked `o.alone` don't start the page-wide pause); #178 → #190; #45 ↔ #169 (a hidden element measures 0); #26 → #181 (helper B, not re-checked).

**Nits (optional):** #17 calls effect 8123 a targeting penalty; it's a drone-bandwidth one (helper B, not re-checked). #170's first "Do this instead" still names `INTEL_MAP.band`, overridden by its own "Fixed at the source" paragraph.

## Corrected during the review
- **#140 is OK, not CAN'T TELL.** Helper A read zKillboard's `master` branch (stale); the default branch is `main`, whose `view/api.php` still answers 503 "API result unavailable, please try again later" and keeps a result 60 s (`cron/9.queueAPI.php:36`). Checked by the research session (clone of github.com/zKillboard/zKillboard at 6cb0bc9, 2026-12-12).
- **#147 is OK.** CCP's token `sub` is `CHARACTER:EVE:<id>` (helper B, from CCP's docs source esi/esi-docs `docs/services/sso/index.md:209`; a web-page summary had it reversed). Not re-checked by the research session; the live page already logs in with this.

## Code concern found on the way (not a lesson change)
`shAuth` calls `ssoAccess` without waiting for `sso.retP`, the wait #157 added to esiFetch (index.html:5316). Helper B traced it: reachable only if the owner opens a shared map, the Maps panel or New map in the seconds while the return from EVE is being finished (the return lands on the site root, so no Wormholes map is showing). Then `ssoRenew` has a short gap (between its first who-check and `ssoJson`'s answer) where an `invalid_grant` would revoke the new login and a good answer would store the old login's refresh token. Checked by the research session against index.html:25824-25870. Build queue 097 rewrites `ssoRenew` (per-character store under a Web Lock, `ssoLost` never revokes), which removes both harms; making `shAuth` wait for `sso.retP` is still a one-line fix 097 doesn't name.

## Heads-up for the pyfa v2.71.0 update (not a lesson error)
pyfa v2.71.0 moved the reactive armor hardener into `eos/utils/reactiveHardener.py` and added a shield version (Effect13096) (helper B, pyfa tags v2.70.1 / v2.71.0 on GitHub; not re-checked). The page's RAH port (PYFA_CORE) should be compared with that file at the update.

## What neither helper could check
Live zKillboard / R2Z2 / CCP behaviour (no live calls: judged from the providers' source and the page's own records); Playwright's "a fulfilled route is never CORS-checked" (#89, #189), UNVERIFIED: a Playwright test that fulfils a cross-origin route without the header would settle it. Historical counts inside "What happened" were treated as history.

## How the build session applies it
- Read this doc and LESSONS_LEARNED.md on current main; re-check each row's evidence before editing (main may have moved since baba728).
- Never renumber or delete an entry. A superseded part gets a note at the top of the entry's body (the form #98 and #99 use: `> **Superseded by #N** …` or `> **Partly superseded by #N** …`), and its Index line says the same.
- Change an Index line only where the table says so; `tools/check_lessons_index.py` must pass (an Index line must still match its entry's title: change both together for #84).
- Delete the orphan block (no number) only after confirming it duplicates #101's body.
- History text ("What happened") stays as it was written; only the advice and the facts presented as current change.
- index.html: only the two `.replace` calls (#104). Info text: none. UI: none (no mockup). Stored data: none.
- Order: fix the lessons first, then add the dead-names check, so it passes on the fixed file (any name it still flags is either a finding the table missed, an allow-list entry with its reason, or history text wrongly in scope: tell the owner which).
- Checks: `check_lessons_index.py`, `check_lessons_names.py` (new), the usual chain, `check_html_sinks.py` (the two calls sit in a `title="…"` attribute: confirm the baseline doesn't change, or that it improves), the page-size line.

## Dead-names check (part of 098: the owner, 2026-12-12, "add it")
A lint, `tools/check_lessons_names.py`, in the chain: every code name in backticks in LESSONS_LEARNED.md's **"Do this instead"** bullets, the Index and the Checklist must exist on main (a file in `git ls-files`, or a function / constant / CSS class / storage key found in index.html, tools/, server/, regression_suite/ or CLAUDE.md, outside comments). "What happened" text is history and isn't checked. Names outside the repo (pyfa's `eos/…`, `service/…`, `db_update.py`; zKillboard's `sequence.json`; tool parameters) go in an allow-list in the tool. A rename in a delivery that breaks a lesson's advice then fails the chain, and the build session fixes the lesson in the same pull request.
- **Where it runs:** a fast step in `tools/run_checks.py` (seconds; plain text, no browser), beside `check_lessons_index.py`. CLAUDE.md gains one line where it lists the lessons rules: "A rename that leaves a lesson's advice naming something gone fails `check_lessons_names.py`: fix the lesson in the same pull request (a history mention in 'What happened' is fine)."
- **What counts as a name:** backticked text that is a repo path (has a `/` or a file extension), a call (`name(`), a CSS selector (`.x`, `#x`), or an identifier with an upper-case letter inside, an underscore or all capitals (`hmSlow`, `SSO_SITES`, `tvChars`); every backticked word in the Checklist, so plain-word tools (`diffall`) are caught there. Plain English words in backticks elsewhere are skipped.
- **Found where:** a path in `git ls-files` (full path or file name); any other name in index.html, tools/, server/, regression_suite/, CLAUDE.md or browser-extension/ **with comments stripped** (JS `//` and `/* */`, Python `#`, HTML `<!-- -->`), so a name surviving only in a comment (`hmSlowHtml`, #178) is flagged.
- **Allow-list** in the tool, one reason each: pyfa paths (`eos/`, `service/`, `gui/`, `db_update.py`), zKillboard / R2Z2 (`sequence.json`), CCP/ESI field and scope names, browser APIs, the device tools' parameters (`stagedPath`, `file_uuid`). Entries marked superseded skip their superseded part.
- **Its own check, with mutants** (`--self-test`, as other lints): a made-up lesson naming a missing function in "Do this instead" fails; the same name only in "What happened" passes; a name present only in a comment fails; an allow-listed pyfa path passes; a Checklist plain word that isn't a tool fails; removing the comment stripping makes the comment case pass (the mutant must be caught).
- The prototype the research session ran (`claude/roadmap/lessons-names-proto/dead_names.py`, whole entries, no scoping or comment stripping) is a starting point only.
- Prototype run on baba728 (research session; whole entries, no scope yet, code-looking names only): 32 names missing, 22 of them pyfa or zKillboard names (allow-list), the rest `run_eft.mjs` (#6), `.pf-hit` (#117), `vs_check.py` / `fleet_view_check.py` (#78, #80, #159: history text only, removed in 0ce06ff, v2026.11.12.2, so not findings). It misses a name that survives only in a comment (`hmSlowHtml`, #178) and plain-word tools (`diffall`): hence "outside comments" and checking every backticked word in the Checklist.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| zKillboard API answers 503 "API result unavailable" when its worker misses 60 s; result kept 60 s | https://github.com/zKillboard/zKillboard (branch main, commit 6cb0bc9) view/api.php:53-54, cron/9.queueAPI.php:36 (not a secondary source: zKillboard's own code) | 2026-12-12 | verified |
| CCP SSO token `sub` is `CHARACTER:EVE:<id>` | https://github.com/esi/esi-docs docs/services/sso/index.md:209 (not a secondary source: CCP's own docs; read by helper B) | 2026-12-12 | verified by helper B |
| pyfa v2.71.0 moved the RAH into eos/utils/reactiveHardener.py | https://github.com/pyfa-org/Pyfa tags v2.70.1 / v2.71.0 (not a secondary source: pyfa's own code; read by helper B) | 2026-12-12 | UNVERIFIED: open the file at both tags at the pyfa update |
| Playwright's route.fulfill() isn't CORS-checked | none found | 2026-12-12 | UNVERIFIED: a page check fulfilling a cross-origin route without the header |

## Built (build queue 098, v2026.12.20.1, branch 098-lessons-review)
At the build review (2026-12-20, against main bed82aa) the owner answered, all "(Recommended)":
- **#104:** "Escape at each use". `boostTitle` went to four places, not two: the two `title="…"` attributes and `eveTypeIconHtml` /
  `capBoostToggleBoltSvg`, which escape what they're given. Escaping `b.name` inside it (as planned above) would have escaped module names
  twice there, as the charge name already was. Built: `boostTitle` returns plain text, the two attributes use `escapeHtml(boostTitle(b))`;
  `tools/html_sinks_baseline.json` lost 2 entries and re-keyed 1 (the same sink's text changed; the owner's OK asked in the pull request).
- **#110:** "Drop the row". Its quote is still on the page: `index.html` builds "as … when you opened this" from parts, so a search for the
  whole sentence found nothing; `kill_groups_check.py` tests it. #110 unchanged.
- **Dead-names check, where to look:** "Code only". CLAUDE.md is not evidence (it named `hmSlowHtml` too; fixed here, with the mass
  planner's comment).
- **pyfa's names:** "Look them up in PYFA_SRC". The tool refuses to run without PYFA_SRC.
Where the build differed from the table: #93's note names #202 too (build queue 101 reads past a number on a 404 with a later one known
published, including the one look `IT_KILL_PEEK` ahead); #135 counts by `ESI_USE_MIN` and `ESI_KINDS` (14 kinds now, not 13); Checklist 11
names only `dump_results.mjs` (`compare_fit_stats.py` is in `tools/independent_checks/`, a different job); #157 took the 2026-12-14 wording;
#170's advice rewritten around 063; #17's nit checked in the pinned pyfa (Effect8123 `droneBandWidthPenaltyOnline`). The orphan block was
checked line for line against #101's body before it went. The check flags exactly `diffall`, `run_eft.mjs` and `hmSlowHtml` on main's old
file and passes on the new one (391 names). The pyfa RAH row above is now settled: the pinned v2.71.0 has `eos/utils/reactiveHardener.py`.
Before the pull request a fresh helper, given only the diff, checked each changed sentence against the code: 42 of about 47 held, and its
five corrections are in (#93's read-back below `sequence.json`, #140's `kf.skipped`; #84's pill became the profile's Intel lamp in 032; #106's
`o.alone` still pauses on a refusal; #135 keeps two counts a kind; #17's correction as a note, since its sentence was history).
