# LESSONS_LEARNED.md review, 2026-12-14

Status: **BUILT with 098 (v2026.12.20.1)**. Was: **QUEUED with 098** (the owner, 2026-12-19: "yes", to folding both findings into build queue 098; `claude/build-queue/098-lessons-review.md`). Weekly scheduled review, research session, read-only, against main 59c47ec, v2026.12.14.2; previous review baba728. `python3 -I tools/check_plan_sources.py` on this doc: passes.

## Why
The owner, 2026-12-12: [stated] "can we schedule a recurring check to evaluate this so we're not limiting to looking for dead names?" This run judges the advice, not only the names (method: `claude/roadmap/lessons-review-2026-12-12.md`).

## What was reviewed
- **A. New entries (4):** #194, #195, #196, #197. All OK: each one's advice matches the code it names (`chWipe`/`onversionchange` index.html:26069, 26100; `itGrpHoldFind` index.html:31274-31280; `whSeen(…, cut)` index.html:37020 and `chTrkSeed` index.html:26289-26294; `alarmSet`/`alarm` server/worker.mjs:151-156, 231-242, `room.rk` server/core/room.mjs:30-34) and older lessons (#124, #157, #115, #120). #197's provider facts checked in Cloudflare's own docs (Sources).
- **B. Older entries the changes since baba728 may touch (31):** the 7 commits (v2026.12.12.3 to v2026.12.14.2: line menu, saved characters, map look, the one reader, shared-map characters, jump table) removed 57 identifiers from index.html; only `ssoEnd`, `ssoOnCheck`, `ssoOnTick` are named in a lesson, all in #157's "What happened" (history). Re-read: #17, #29, #33, #38, #57, #68, #84, #100, #106, #109, #110, #115, #117, #120, #124, #137, #145, #147, #150, #155, #156, #157, #160, #170, #182, #185, #186, #188, #191, #192, #193 (the entries cited by `LESSON #n` in changed code lines, the SSO/online, Wormholes-map, server and jump-table ones). Findings: #157, #115 (below); #84, #109, #110, #117 are already in 098.
- **C. Rotation (15):** #1-#15. #1, #3, #6, #13 are already in 098; the other 11 OK (#15's "cap booster reloads even with reload off" checked against pyfa's own eos/capSim.py:90-94, Sources).

## Findings (most harmful first). Each re-checked by a fresh helper against the clone: both hold.

| # | Verdict | What's wrong (evidence on main 59c47ec) | Proposed fix |
|---|---|---|---|
| 157 | Stale (wording, since 105/107) | "Do this instead" (LESSONS_LEARNED.md:1420-1423) says `ssoAccess` "may only be called from those two" (esiFetch's login branch and `shAuth`). On main `shAuth` doesn't call it: `shTokens` does (index.html:40006), and `shTokens` is called only from `shAuth` (index.html:39994). The gate allows `ssoAccess()` only in esiFetch and shTokens (tools/check_request_gates.py:157), so code written as the lesson says fails it. A second token path, `chAccess` (a saved character's own token, index.html:26161), has the same limit (:163) and isn't named. CLAUDE.md:225 already has it right. The waits themselves stand (`shAuth` waits for `sso.retP` and `ch.migP`, index.html:39987-39988; `chAccess` works under the character's lock, `chLock`). | "…`ssoAccess` (the selected character) and `chAccess` (another saved character, 105) are called only from esiFetch and `shTokens`, which only `shAuth` calls (`check_request_gates.py`)." Also the gate's own header comment, tools/check_request_gates.py:34-35 ("ssoAccess is called only from esiFetch"), which its check at :157 no longer matches. |
| 115 | Stale (minor; already so at baba728) | "Don't run more browsers than twice the cores (`run_checks.py --jobs` now defaults to that)" (LESSONS_LEARNED.md:1955-1956). The default is `min(6, 2 * cores)` (tools/run_checks.py:198, 237; usage text :11 "default twice the cores, at most 6"). | "…(`run_checks.py --jobs` defaults to twice the cores, at most 6)." |

Dropped by the check: nothing.

## Open findings handed on before (not reported again)
098's 17 changes (`claude/roadmap/lessons-review-2026-12-12.md`) are not built yet on 59c47ec (no `tools/check_lessons_names.py`; #93's note absent; the two `.replace` calls at index.html:13202-13203). Two parts are done by other builds: **the `shAuth` wait** (097: index.html:39987, `if(sso.retP) await sso.retP…`), and **098's #157 row** (097 rewrote that sentence to name `shAuth`; this run's #157 row replaces it). The 098 build should take this doc's #157 wording instead of the 2026-12-12 one.

## What this run couldn't check
Live CCP/ESI/SSO, zKillboard/R2Z2 behaviour (no live calls). Nothing in this run's findings depends on them.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| A Durable Object has one alarm at a time; many jobs are kept in storage and the handler works out which are due | https://github.com/cloudflare/cloudflare-docs src/content/docs/durable-objects/api/alarms.mdx:19, 33-35 (branch production; not a secondary source: Cloudflare's own docs) | 2026-12-14 | verified |
| A Durable Object with a pending `setTimeout`/`setInterval` can't hibernate; a hibernated object loses what it held in memory | https://github.com/cloudflare/cloudflare-docs src/content/docs/durable-objects/concepts/durable-object-lifecycle.mdx:34, 47-49 (branch production; not a secondary source: Cloudflare's own docs) | 2026-12-14 | verified |
| pyfa's cap sim keeps cap booster (injector) reloads even when reloads are off | https://github.com/pyfa-org/Pyfa eos/capSim.py:90-94 (branch master, commit 42df937; not a secondary source: pyfa's own code) | 2026-12-14 | verified |

## Built (build queue 098, v2026.12.20.1)
Both rows applied: #157 with this doc's wording (and `tools/check_request_gates.py`'s header), #115 as proposed.
