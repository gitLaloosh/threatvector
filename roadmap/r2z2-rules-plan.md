# Intel on a bad connection: the kill feed reader within zKillboard's R2Z2 rules, and ages that don't freeze: build plan (2026-12-12)

> **Status:** BUILT as build queue **101** (branch `101-intel-bad-connection`), v2026.12.17.2, 2026-12-17 (section 13). Written by the research session from `main` at 2b4241b (v2026.12.12.3), corrected by the build session at its review on `main` ca9bd42 (v2026.12.17.1): **section 5b decides wherever another section differs.** Decisions D1–D7 answered 2026-12-12 (section 5). Backlog: `areas/dscan-backlog-11.md`, "Intel: the kill feed reader against zKillboard's R2Z2 client rules (404s, sequence.json)" (pointer in `areas/dscan-backlog-13.md`), with the folded-in bug "Intel: Feed and Near You ages freeze when the connection drops" (`areas/dscan-backlog-3.md`, D6). Line numbers are approximate; find things by name.
> **No mockup (owner's choice, D7).** Nothing new on screen: a hover's wording, one strip line's wording and error notes change.
> **Prototype:** `roadmap/r2z2-rules-proto/` (`patch.py`; its simulator is now `tools/page_checks/intel_bad_connection_check.py`; section 10).

## 1. Why

- [stated] 2026-12-08 (sharing zKillboard's November update): "any way you can review them and see if it means anything for our tool needs to chagne?", then "plan it now".
- On 2026-12-08 a research session measured the page's R2Z2 reader against a made-up R2Z2. It was over zKillboard's rules then (about 11 404s a minute before a ban) and still was under the stricter wording of 2026-12-12 (section 2). Its fix and the owner's 5 decisions weren't saved (the prototype wasn't kept and the questions weren't written down). This plan rebuilds both.
- **The reader's code hasn't changed since e29b9ef:** the R2Z2 constants and everything from `itSleep` to `itKillPump` are byte-identical on e29b9ef, baba728, 2b4241b (checked 2026-12-12) and ca9bd42 (checked 2026-12-16). On main: `IT_KILL_WAIT_MS` 6000, `IT_KILL_RESEQ_MS` 60000, `IT_R2_PER_S` 5, `IT_R2_STOP_STATUS` [429, 420, 403], `IT_KILL_PER_TICK_BACK` 28.
- Related, not part of this item: `claude/roadmap/shared-maps-research.md` section 12 (a kill feed fan-out on the shared-map server, later). This fix is the page's own reader, which stays as the fallback when that server is down.

## 2. zKillboard changed the rules on 2026-12-12, and again on 2026-12-14

`setup/r2z2/AGENTS.md` was last read at 9c593cc (2026-12-07). 6450bfd ("Document R2Z2 enforcement…", 2026-12-12 17:26 UTC) changed it; `public/api/api.json` and `llms.txt` said the same. What that version said and what it means here:

| Rule at 6450bfd | Before (9c593cc) | For the page |
|---|---|---|
| A block comes at more than 50 404s per address in one fixed UTC minute (cached 404s count); clients should never make more than 11 404s in any one minute across everything on that address | "more than 11 per minute can lead to 403 bans" | The page's worst minute on main is 17 (start), 27 (a slow night's start), 35 (after a gap). |
| More than 10 sequence.json requests per address in one fixed UTC minute blocks it, whatever the method or answer, cached successes included; after the start "no more often than once every few minutes" | "too-frequent reads can bring a 403 ban" | On main: every 64 s in a quiet spell, 2 in a minute while failing, 3 in a minute when Intel is switched off and on. Nothing stops a burst. |
| The block is HTTP 429 with JSON `error: "temporarily_blocked"`, a fixed message, no `Retry-After`; stop all R2Z2 requests for an hour | "403 ban" | The page already stops for an hour at 429, 420 or 403 (`IT_R2_STOP_STATUS`). Whether the browser can read that 429 (CORS) is **UNVERIFIED** (the enforcer runs at Cloudflare, not in zKillboard's repo); if it can't, the page sees a failed read (section 3, item 6). |
| Enforcement runs every 20 minutes with a 2-minute delay and may sample | (not said) | Notes can't name the cause from timing. |
| "**Set connection and response timeouts**" | same | `itR2Fetch` has none: a read that never answers keeps `kf.busy` true and **the kill feed stops for good, silently** (measured, section 4). |
| Retry network failures with **bounded exponential backoff and jitter** | same | Live reads that fail are retried every 6–8 s on main, without end. |
| At the live edge, after a 404 wait ≥ 6 s and retry the same number; "**do not skip forward or repeatedly restart from the pointer**" | same, less explicit | D4 (gap handling) weighs this. |
| Per address, across every client on it | "per IP" was UNVERIFIED in shared-maps-research §12 | Everything on the owner's connection (other browsers, other tools) counts together. D1 weighs it. |

**7af57ea (2026-12-14, "docs: simplify R2Z2 rate-limit and backoff guidance"; HEAD 9d724da on 2026-12-16) took the numbers out again:**
- "Excessive" 404s or "repeated polling" of sequence.json can block the address; no thresholds are given, they "may be adjusted without notice or documentation updates", and a published one is not a budget.
- A block has no fixed length: "Blocks are reevaluated periodically". The answer is still a 429 with `temporarily_blocked`; read its message, stop, back off, honor `Retry-After` when there is one.
- Unchanged: cached 404s count; back off further on repeated 404s; sequence.json no more often than once every few minutes after the start; timeouts; wait at least six seconds at a live-edge 404 and ask for the same number; don't skip forward; 15 requests a second per address (page: 5); files kept at least 24 hours; the pointer moves every 51 kills.

So nothing this plan does gets weaker (section 5b, R1), but no text of ours quotes zKillboard's thresholds or promises that a block ends after an hour.

## 3. What to build (all in the reader; Intel's other code unchanged)

1. **The read-back stops at sequence.json's number** (`itKillPump`, read-back branch). Each batch asks for at most `kf.target - from + 1` numbers (still up to 28, each through the gate). Past `kf.target` the reader goes one at a time; until the first number that isn't there it is still catching up (R2). Every number up to `kf.target` is published, so the read-back no longer makes 404s except on real gaps. (On main the last batch runs past the newest kill: 10 404s within 5 s at every start, 20 on a slow night.)
2. **A page-wide miss count** (`itR2Fetch`): every 404 and every failed read (unreadable, timed out) is noted with its time (`itR2Miss`, memory only). **At most 8 in any 60 s** (`IT_R2_MISS_MAX`, D1): before each live read, before each read-back batch and for each request inside one (R4), if the count is full the reader waits until the oldest drops out (`itR2MissWait`). Rolling 60 s, so any fixed UTC minute is covered too.
3. **Quiet waits** (D2): after a live-edge 404, the wait is 6 s, **15 s once no kill came for a minute, 30 s after five** (`IT_KILL_QUIET1_MS`/`IT_KILL_WAIT1_MS`, `IT_KILL_QUIET2_MS`/`IT_KILL_WAIT2_MS`, from `kf.lastGot`).
4. **sequence.json** (D3): while live, read again only after **5 minutes** without a kill (`IT_KILL_RESEQ_MS` 60000 → 300000; the "behind" check uses the same constant). **And a floor: never two sequence.json requests within 60 s, by any path** (`itKillSeq`, page-wide, so it holds across Intel off/on and through 019's read-back check). Within the floor, a successful last answer is reused (except by 019's check, R6); a failed one makes the caller wait for the floor without counting another failure (so `kf.blk`/INTEL-06 still count only real reads).
5. **A time limit on every R2Z2 read:** 20 s (`IT_R2_TIMEOUT_MS`), an `AbortController` in `itR2Fetch` (as `zkbFetchNow` does), with the body read inside the limit. A read that runs out is a failed read (`IT_R2_NET`), counted in item 2.
6. **Failed live reads back off:** after 3 in a row, waits of 30 s, 60 s, 120 s … at most 5 minutes, ±20% jitter (`kf.netRun`, reset by any readable answer). This also covers a 429 block the browser can't read (≈ a dozen requests in an hour instead of hundreds).
7. **Gap at the live edge** (D4): stuck on one number for a minute, look once at the number 5 ahead (`IT_KILL_PEEK`). If it's there, the numbers before it are published, so the ones still missing are gaps and are read past (`kf.target` raised to it). One look per stuck number, inside the miss count.
8. **Unchanged:** the 5-a-second gate and its tripwire; the 1-hour stop on 429/420/403 (`IT_R2_STOP_STATUS`, `IT_R2_STOP_KEY`); 019's read-back retry of unreadable files; 026's catch-up jitter; INTEL-06's three-read rule; the 240-kill read-back at the start (within the rules: published files, paced at 5 a second; zKillboard's raw daily archive lacks the `zkb` part and today's day isn't published yet).
9. **No new stored data:** the miss count and the sequence.json floor live in memory. A reload starts fresh (one sequence.json, then the read-back), as today.
10. **What users see:** nothing new; holding back for the limits shows nothing (D5). The slow-feed hover and the error notes say the new pace (section 6).

### 3b. Folded in (D6): "Intel: Feed and Near You ages freeze when the connection drops" (`areas/dscan-backlog-3.md`)

Same code path, one delivery. Still true on ca9bd42: `esiFetch` has no time limit (only `zkbFetchNow` has one, `ZKB_TIMEOUT_MS` 65 s), `itTick` returns while `it.busy`, and ages only move on `itTick`'s `finally → itRender()`.
- **A time limit on every ESI lookup (D6):** 30 s to start answering (`ESI_TIMEOUT_MS`) and 60 s for the whole answer (`ESI_BODY_MS`, R8), an `AbortController` in `esiFetch`, so every tab's lookups get it, not only Intel's. No caller passes its own `signal` (searched ca9bd42: the page's only `AbortController`s are `zkbFetchNow`'s and the reader lock's); if one ever does, both must abort the request. A timeout counts as a failure as a thrown fetch does today (`esiNote(kind, null)`, `esiFailed()`), so `itTick`'s pass ends and the next one runs.
- **Ages move while a pass hangs:** the ticker that already runs (`itTickerStart`'s worker, every `IT_TICK_MS`) also calls `itRender()` when `it.busy` and an age is due (`Date.now() - it.drawNow >= itAgePeriod()`). No new timer (LESSON #120); `itRender` already writes only on a change.
- **Checks:** a page check with every ESI and R2Z2 request left hanging: ages still move within 30 s, `itTick` runs again after 30 s, new chat lines are read after the connection returns; mutants: no time limit, the ticker render removed, a render on every tick (drawing cost).

## 4. Measured (prototype, made-up R2Z2: 12 kills a minute, pointer in steps of 51, 3 hours of history; 20-minute runs)

The page's own reader code on a simulated clock (section 10). "Fix" = the plan as of 2026-12-12 with D1–D4 (8, 15/30 s, 5 min, look ahead), before section 5b's corrections.

| Scenario | Main | Fix |
|---|---|---|
| Steady 12/min: worst 404s in a rolling minute (UTC minute) | 17 (10) | 8 (8) |
| Start: 404s in the first 2 min (within 5 s) | 17 (10) | 8 (1) |
| Slow night, 2/min: worst minute; start burst | 27; 20 within 5 s | 8; 1 |
| Quiet (12 min with no kill): sequence.json reads; total 404s | 12, every 64 s; 152 | 3 (start, +8 min, +13.5 min); 90 |
| Gap of 3 numbers at the live edge: kills behind it arrive after; worst minute | 141 s; **35** (the catch-up read-back overshoots) | 96 s; 8 |
| Intel off and on 3 times in 30 s: sequence.json in one UTC minute | 3 | 1 |
| Reads unreadable for 10 min (offline, or a block page without CORS): requests meanwhile | 17 | 7 |
| Unreadable from the start for 4 min: sequence.json closest | 32 s apart | 60 s apart |
| **A read that never answers (3 min)** | **feed stopped for good: 173 of 488 kills never read** | 0 lost; 4 requests meanwhile |
| Kills read (all scenarios but "never answers") | all | all |
| Live delay, publish → shown, steady (p50 / p95) | 4.1 s / 8.3 s | 4.4 s / 8.3 s |

Alternatives measured for the decisions: cap 5 → worst minute 5, but steady p50 7.0 s / p95 29 s; no quiet waits → quiet spell 143 404s (vs 90); no look ahead → gap holds 319 s (p95 240 s for kills behind it).

## 5. Decisions (answered 2026-12-12, multiple choice; each was the recommended option)

- **D1. Misses per minute:** [stated] "8 a minute (Recommended)". Before answering, [stated] "oh wow, i never thought about a 2nd tool on the user's machine hitting the same kill feed." (told: a second reader on the connection, such as RIFT or Intel in a second browser, shares zKillboard's limit; the new INTEL-07 wording names that cause).
- **D2. Quiet waits:** [stated] "15 s, then 30 s (Recommended)".
- **D3. sequence.json while live:** [stated] "After 5 quiet minutes (Recommended)" (plus the 60 s floor on every path, not a choice).
- **D4. A gap at the live edge:** [stated] "Look 5 ahead once (Recommended)".
- **D5. When the page holds back:** [stated] "Say nothing (Recommended)".
- **D6. The ages-freeze bug:** [stated] "Fold in, all ESI lookups (Recommended)".
- **D7. Mockup:** [stated] "No mockup (Recommended)".

The options as asked (recommended first):

- **D1:** 8 (room under zKillboard's then-published 11 for one Intel tab; latency as today) · 5 (two browsers or tools on one connection stay ≤ 10 together; kills show later: p50 7 s, p95 29 s at 12 a minute) · 11 (the ceiling then, no margin).
- **D2:** 6 s → 15 s after a minute with no kill, 30 s after five (~40% fewer 404s in a quiet spell; the first kill after it shows up to 30 s later) · keep 6 s (the cap alone).
- **D3:** after 5 minutes without a kill (zKillboard's "every few minutes") · after 3 minutes.
- **D4:** look once 5 ahead after a minute stuck, read past only if a later kill is there (~1.5 min; at most one extra 404 per stuck number) · wait for sequence.json (follows "do not skip forward" to the letter; kills behind a gap ~5 min late).
- **D5:** say nothing (invisible in normal use; the slow-feed line already shows after 5 quiet minutes) · a dim "kills: pacing for zKillboard's limits" in Intel's status line.
- **D6** (`areas/dscan-backlog-3.md`): fold in, ESI time limit for every ESI lookup · fold in, Intel's ESI lookups only · keep it a separate item.
- **D7:** none (nothing new on screen) · yes.

## 5b. Build review, 2026-12-16 (main ca9bd42): what changes in this plan

The owner answered [stated] "yes" to building it "with these four fixes, the zKillboard wording changes and my suggestion on both decisions". Found by running the prototype's copy through more scenarios (made-up feed, simulated clock).

- **R1. zKillboard's 2026-12-14 wording.** The limit of 8 (D1) and the hour's stop stay. INTEL-05, INTEL-07 and the stop's note quote none of zKillboard's thresholds and don't say a block ends after an hour; the note says the page tries again then.
- **R2. Catching up until the first number that isn't there.** Going live at sequence.json's number marked every kill published since (up to 51) as new: at 15 a minute with the pointer 40 behind, 40 kills up to 207 s old (486 s at 5 a minute) would have set off alerts at every start. So `kf.head` (live) is set by the first 404 past `kf.target`, or the third failed read in a row; until then kills are history, as the read-back's are.
- **R3. No false "kill feed is behind".** `itFeedBehind` judges once live; the plan's early "live" left the newest kills uncounted: at 4–5 kills a minute the notice showed for 5 minutes after a start. R2 fixes it.
- **R4. The miss limit holds inside a batch.** 25 numbers missing in a row made 15 misses in a minute. `itR2Fetch` checks the count after the gate and doesn't send (`IT_R2_HALT`): the rest is asked in a later batch. A connection that hangs can still have about 27 unanswered reads out at once: they left before the first one ran out of time, as on main. After that one at a time until something answers (`itR2FailAt`, added after the rehearsal).
- **R5. Only a 404 reads past a number.** After the look ahead raised `kf.target`, a read that failed was taken for a gap too (one kill lost in the test). A failed read is asked again.
- **R6. 019's check never reuses sequence.json's kept answer.** It asks "does the feed read right now?", and an answer up to a minute old can't say: with the connection gone, published kills would have been read past. Within the floor it asks the next published number instead; nothing readable since the retry: nothing is read past, the number is asked again later.
- **R7. "ESI is down" isn't said of your own connection.** With D6's limit, a hanging connection made every tab say "EVE's ESI is down (maintenance)" (reproduced). When /status/ ran out of time (rather than failing at once), the strip says "EVE's ESI isn't answering. It may be down, or your connection may be bad. Checking every minute.", and the gauge, the Feed note and the status line say it isn't answering.
- **R8. 60 s for the whole ESI answer** (`ESI_BODY_MS`): an answer that stalls halfway would still have frozen the ages.

## 6. Info text it touches

- **CARD_INFO:** none (searched for zKillboard, kill feed, R2Z2, seconds, minute: no line states the reader's pace). **IT_EX_NOTES:** none ("Kills nearby … from zKillboard as they happen" stays true).
- **Intel's slow-feed hover** (`itKillStatus`, `title=`): "The page asks for the next kill every 6 seconds and checks zKillboard's newest number every minute" → "The page asks for the next kill every 6 to 30 seconds (less often the longer it's quiet) and checks zKillboard's newest number every 5 minutes; zKillboard may be slow or down."
- **ERRORS registry** (`ERROR_CODES` in index.html, then `tools/gen_errors_md.py` regenerates ERRORS.md):
  - **INTEL-05**: the trigger says no whole answer within 20 seconds counts too; the check names zKillboard's block for too many requests, not-found answers or sequence.json reads, without its numbers (R1).
  - **INTEL-06** trigger: "after a minute with no kill while live" → "after five minutes with no kill while live".
  - **INTEL-07** trigger and check: the not-found and sequence.json rules, the 429, our own limits (5 a second, 8 not-found a minute, sequence.json once a minute at most), and "another browser or tool on your connection reading zKillboard's kill feed (RIFT, Intel in a second browser) counts toward the same limits". The note (`itR2StopNote`) no longer says zKillboard's pause ends then (R1).
- **Off-limits, checked:** the budget gauge's "Intel live kills" texts ("zKillboard said slow down…", "5 a second; zKillboard's is 15") stay true.
- **CLAUDE.md** (not info text): its notes on the reader and on ESI down.

## 7. UI rules it touches

- No new element, class or colour; no timed redraws (the fold-in's render rides the existing ticker and writes only on a change: LESSON #120). Subtext: the hover is a `title`, not subtext. Intel example: markers and notes unchanged. Phone: nothing changes size. Page size: a few hundred bytes. **Conflicts: none found.**

## 8. Safety and agreements

- **zKillboard:** fewer requests in every scenario; no new hosts (`check_request_gates.py`: still only through `itR2Fetch`); checks use stand-ins only, never the live feed ("Do not load-test the public service", AGENTS.md).
- **CCP's agreement:** the reader doesn't touch ESI. The fold-in's ESI time limit asks nothing extra: a timed-out request is a failure like a thrown one, so callers retry no sooner than today (2.3(e)/2.5 load unchanged).
- **Stored data:** nothing new (both ways safe).

## 9. Checks (stand-ins only)

- **`intel_kills_check.py`** (update its expectations, add cases): the start reads back to sequence.json's number, then one at a time, at most 1 404 in the first 5 s; no batch past `kf.target`; in any 60 s at most `IT_R2_MISS_MAX` 404s + failed reads; a quiet spell: waits 6 → 15 → 30 s; sequence.json once in 5 quiet minutes; a gap at the live edge read past by the look ahead after ~60 s (D4) and not before; a gap past which nothing is published yet: no read past.
- **`intel_guard_check.py`:** a read that hangs: given up at 20 s, the reader carries on; the floor: two `itKillSeq` calls within 60 s make one request; Intel off/on three times in 30 s → one sequence.json; 019's case with the floor (R6).
- **`feed_down_check.py`:** its load case expects sequence.json at 0, 30 s, … : with the floor the second is at 60 s; three unreadable reads still bring INTEL-06.
- **Mutants:** read-back past `kf.target`; the cap not checked before a batch, or not inside one (R4); the cap counting only 404s (not failed reads); quiet waits from the wrong clock (`seqAt` instead of `lastGot`); `IT_KILL_RESEQ_MS` back at 60 s; the floor per `kf` instead of page-wide; no time limit; the body read outside the time limit; the look ahead reading past without a later kill; backoff without a ceiling; a floor-blocked read counted toward `kf.blk`; live at sequence.json's number (R2); a failed read read past (R5); 019's check reusing the kept answer (R6).
- **Fold-in (section 3b):** a page check with every ESI and R2Z2 request left hanging: ages still move within one age period, `itTick` runs again after 30 s, chat lines are read again once requests answer; a slow ESI answer under 30 s isn't cut; an ESI timeout calls `esiFailed()` once; a stalled body ends at 60 s (R8); the strip's words (R7); mutants in 3b. Other tabs' checks pass unchanged (the time limit is page-wide).
- Also: `run_checks --served`, `check_request_gates`, `check_pii`, page size, regression.

## 10. Prototype

- `roadmap/r2z2-rules-proto/patch.py <index.html> <out.html> [--cap N] [--quiet A,B|none] [--reseq MIN] [--peek]`: the fix as text replacements on a copy of main's page before this build (the build writes its own code; names match this plan).
- `r2rate.py` (the research session's simulator, not kept apart: the build's check is the same thing with more cases, `tools/page_checks/intel_bad_connection_check.py`): lifts the reader out of the page by name (R2Z2 constants, `itKfNew`, `itSleep` … `itKillPump`), runs it in Node with a stand-in clock, `fetch` and Intel state, against a made-up R2Z2 (scenarios in the file), and prints section 4's numbers. ~1 s per run. Rebuilt 2026-12-12 from the backlog's description: the 2026-12-08 version drove the real page in Playwright; this one gives the same "today" figures (worst minute 17 vs 18–21 then, start 10 404s within 5 s vs 11–14 in ~2 s then, gap stuck > 2 min). 
- Run: `ONLY=reader python3 -I tools/page_checks/intel_bad_connection_check.py index.html`.

## 11. Where to look (names; lines move)

- Constants `IT_R2Z2` … `IT_KILL_SLOW_MS`, `itKfNew`;
- `itSleep`, `itKillTurn`, `itR2Fetch`, `itFeedDown`, `itKillGet`, `itKillSeq`, `itR2StopNote`, `itKillPump`;
- `itKillStatus`, `ERROR_CODES` INTEL-05/06/07;
- fold-in: `esiFetch`, `esiDownCheck`, `sysSituations`, `itTick`, `itTickerStart`, `itRender` / `itAgePeriod`;
- checks: `tools/page_checks/intel_kills_check.py`, `intel_guard_check.py`, `feed_down_check.py`, `outage_check.py`.

## 12. Hand test

In the pull request, with `tools\handtest\handtest.cmd 101-intel-bad-connection`.

## 13. Built (v2026.12.17.2, 2026-12-17)

- As planned with section 5b. Names: `itR2MissRoom`, `itR2MissWait`, `itR2SeqWait` (page-wide limits), `esiSilent` (ESI ran out of time rather than failing), `itBeat` (the ages while a lookup hangs). Nothing new is stored, no new host, no new CSS.
- **What it costs:** 25 missing numbers in a row take about 3 minutes longer to read past; when the feed breaks while Intel runs, "can't be read" shows after about 7 minutes (about 3 before).
- **Checks:** `tools/page_checks/intel_bad_connection_check.py` (new: 17 cases, 26 mutants), and the expectations of intel_kills, intel_guard, feed_down, outage and intel_one_tab. Run of 2026-12-17: 138 page checks, 0 failed after intel_one_tab_check's old two-minute expectation was mended; the served copy 0 failed.
- **Size:** served 708,272 bytes gzipped (706,836 before); source 1,207,733 (1,204,723).
- History: `dscan-tool-history/2026-12-17_intel-bad-connection.html`; LESSON #202.

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| Excessive 404s can temporarily block an address on all paths at r2z2.zkillboard.com; cached 404s count; back off further on repeated 404s; no threshold is published and it may change without notice | zKillboard's own `setup/r2z2/AGENTS.md` at 7af57ea, https://github.com/zKillboard/zKillboard/blob/7af57eaf88ca3045a11e225b814667bf2421353a/setup/r2z2/AGENTS.md (not a secondary source: zKillboard's own repository, read in a clone) | 2026-12-16 | verified |
| Repeated polling of /ephemeral/sequence.json can block too, cached successes included; after the start no more often than once every few minutes | zKillboard's own `setup/r2z2/AGENTS.md` at 7af57ea, https://github.com/zKillboard/zKillboard/blob/7af57eaf88ca3045a11e225b814667bf2421353a/setup/r2z2/AGENTS.md (not a secondary source: zKillboard's own repository) | 2026-12-16 | verified |
| The block is HTTP 429 with JSON error "temporarily_blocked" and a message; stop all R2Z2 requests and back off; no guaranteed fixed duration; honor Retry-After when present | zKillboard's own `setup/r2z2/AGENTS.md` at 7af57ea, https://github.com/zKillboard/zKillboard/blob/7af57eaf88ca3045a11e225b814667bf2421353a/setup/r2z2/AGENTS.md, and its `public/api/api.json` at the same commit (not a secondary source: zKillboard's own repository) | 2026-12-16 | verified |
| From 2026-12-12 to 2026-12-14 the numbers were published: a block at more than 50 404s or 10 sequence.json requests in one UTC minute, never more than 11 404s a minute, one hour (history only; taken out by 7af57ea) | zKillboard's own `setup/r2z2/AGENTS.md` at 6450bfd, https://github.com/zKillboard/zKillboard/blob/6450bfd6d9bf8e61b2cec2b444cc7fb494e69a84/setup/r2z2/AGENTS.md (not a secondary source: zKillboard's own repository) | 2026-12-12 | verified |
| Whether the block's 429 carries Access-Control-Allow-Origin (readable by the page) | Not in zKillboard's repository (the enforcer runs at Cloudflare; `classes/CloudFlare.php` has no such rule) | 2026-12-12 | UNVERIFIED: ask zKillboard's developer, or the browser console during a real block ("blocked by CORS policy" vs a 429 status); the plan handles both |
| On 403 ACCESS DENIED or other access blocks, stop and report | zKillboard's own `setup/r2z2/AGENTS.md` at 7af57ea, https://github.com/zKillboard/zKillboard/blob/7af57eaf88ca3045a11e225b814667bf2421353a/setup/r2z2/AGENTS.md (not a secondary source: zKillboard's own repository) | 2026-12-16 | verified |
| Stay below 15 requests per second per IP across all endpoints; don't use parallel bursts to catch up | zKillboard's own `setup/r2z2/AGENTS.md` at 7af57ea, https://github.com/zKillboard/zKillboard/blob/7af57eaf88ca3045a11e225b814667bf2421353a/setup/r2z2/AGENTS.md (not a secondary source: zKillboard's own repository) | 2026-12-16 | verified |
| Set connection and response timeouts; retry temporary network failures and server errors with bounded exponential backoff and jitter; keep the pending sequence | zKillboard's own `setup/r2z2/AGENTS.md` at 7af57ea, https://github.com/zKillboard/zKillboard/blob/7af57eaf88ca3045a11e225b814667bf2421353a/setup/r2z2/AGENTS.md (not a secondary source: zKillboard's own repository) | 2026-12-16 | verified |
| At the live edge, after a 404 wait at least six seconds and retry the same sequence; don't skip forward or repeatedly restart from the pointer | zKillboard's own `setup/r2z2/AGENTS.md` at 7af57ea, https://github.com/zKillboard/zKillboard/blob/7af57eaf88ca3045a11e225b814667bf2421353a/setup/r2z2/AGENTS.md ("Live ingestion" step 4; not a secondary source: zKillboard's own repository) | 2026-12-16 | verified |
| The pointer updates every 51 killmails; sequence IDs are global and strictly increasing | zKillboard's own `public/api/api.json` at 7af57ea, https://github.com/zKillboard/zKillboard/blob/7af57eaf88ca3045a11e225b814667bf2421353a/public/api/api.json (not a secondary source: zKillboard's own repository) | 2026-12-16 | verified |
| Live files are kept at least 24 hours | zKillboard's own `setup/r2z2/AGENTS.md` at 7af57ea, https://github.com/zKillboard/zKillboard/blob/7af57eaf88ca3045a11e225b814667bf2421353a/setup/r2z2/AGENTS.md (not a secondary source: zKillboard's own repository) | 2026-12-16 | verified |
| Since 6cb0bc9 the R2Z2 rules changed only in 7af57ea (2026-12-14); repository HEAD 9d724da (2026-12-16) | `git log 6cb0bc9..HEAD -- setup/r2z2 public/api/api.json` in a clone of https://github.com/zKillboard/zKillboard (not a secondary source: zKillboard's own repository) | 2026-12-16 | verified |
| The 9c593cc wording: "more than 11 per minute can lead to 403 ACCESS DENIED bans" | `git diff 9c593cc 6cb0bc9 -- setup/r2z2/AGENTS.md`, same clone of https://github.com/zKillboard/zKillboard (not a secondary source: zKillboard's own repository) | 2026-12-12 | verified |
| R2Z2 files are gzip since 92c3bd7 and read fine from threatvector.space (sequence.json 200 gzip, a kill file 200 br) | Live answers in the owner's built-in browser, 2026-12-08 21:59 UTC (backlog-11) | 2026-12-08 | verified |
| AGENTS.md asks for a descriptive User-Agent; the page sends the browser's own (a page can't replace it in Chrome) | zKillboard's own `setup/r2z2/AGENTS.md` at 7af57ea, https://github.com/zKillboard/zKillboard/blob/7af57eaf88ca3045a11e225b814667bf2421353a/setup/r2z2/AGENTS.md (not a secondary source: zKillboard's own repository) (verified); the Chrome part from the shared-maps research, not re-checked | 2026-12-16 | UNVERIFIED: in Chrome's console on threatvector.space, `fetch('https://r2z2.zkillboard.com/ephemeral/sequence.json', {headers: {'User-Agent': 'x'}})` and the Network tab's request headers; not acted on in this plan |
