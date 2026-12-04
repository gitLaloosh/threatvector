# zKillboard stats: ask the address that answers, and let a stats failure fail alone

**Status:** PLAN READY 2026-12-03 (research session, main 105b006); D3 answered. QUEUED as 079 on 2026-12-03 (the owner: "yes"; `claude/build-queue/079-zkb-stats-fix.md`). 2026-12-03 18:04 PT: zKillboard's developer confirmed D1's approach (section 11).
Backlog: `areas/dscan-backlog-10.md`, "BUG | Narrow — zKillboard's stats lookup failing pauses every zKillboard lookup".

## 1. What's wrong

The owner, 2026-12-03, with a screenshot of the lookup budget popover ("zKillboard isn't responding … 1:33 … 2 failures in a row"):
"getting this a lot. is it actually an issue with zkillboard or is the page doing something it shouldn't?" Then, with a screenshot
of the Group Analyzer strip's "zKillboard stats unavailable (ZKB-01)": "the group stats seem to be loading for the most part but the
bit in the green box is failing every time."

- **Every stats lookup fails.** The page asks `https://zkillboard.com/api/stats/<type>/<id>/` in two places:
  - `paAffStats` (~26409): the Pilot Analyzer side panel's "zKillboard, all time" bars (`characterID`);
  - `gdStats` (~27451): the Group Analyzer strip's all-time figures (`allianceID` / `corporationID`).
- zKillboard answers that address with a 302 to `…/<id>/kills/`. The 302 reaching the browser carries no Access-Control-Allow-Origin, so
  `fetch` throws a TypeError.
  - Seen from the owner's browser on threatvector.space, 2026-12-03 ~17:05 PT, for an alliance, a corporation and a pilot: each failed in 80–265 ms.
  - The same request with `redirect: 'manual'` failed the same way.
  - `…/<id>/kills/` answered 200 with the stats object, readable by the page.
  - Opened as a normal tab, the bare address works, because a tab needs no CORS and follows the redirect.
- **One failed stats lookup pauses the whole page.** `zkbFetchNow` treats an answer the browser can't read as an outage (`unavailable()`).
  - That starts the page-wide pause (`ZKB_COOLDOWN_MS` 60 s, doubling to 10 min), shared by every tab through `dscanZkbPause`.
  - It happens even though the group's lists had loaded just before.
  - So every Group Analyzer open and every Pilot Analyzer side panel starts or doubles the pause.

## 2. Decisions

- **D1. Ask `/api/stats/<type>/<id>/kills/` directly** in both lookups, the address zKillboard's redirect points at.
  - The owner, 2026-12-03, "yes", to: "Now, small and urgent: the /kills/ address in both lookups, plus a failed stats lookup only marking
    its own spot, never pausing the page. No UI change, so no mockup."
  - `kills` is zKillboard's default sort; `isk` is its other one.
  - The page reads only the all-time figures (`shipsDestroyed`, `shipsLost`, `iskDestroyed`, `dangerRatio`, `gangRatio`, `avgGangSize` in
    `paAffZk`), which come from the stored statistics record and don't depend on the sort (view/apistats.php).
  - zKillboard's developer, 2026-12-03 (relayed by the owner): "update your code to the redirect, rather than following". This is the way he expects callers to use it (section 11).
- **D2. A stats lookup fails alone** (same "yes").
  - It is marked so the gate in `zkbFetchNow` never starts or extends the page-wide pause for it: an answer it can't read, a timeout, or a
    5xx status. Only that spot shows "zKillboard stats unavailable (ZKB-05)", its hover saying why.
  - The rest of the page keeps asking zKillboard normally.
  - The pause that is already running still holds the stats lookup back (sent nothing, as today).
- **D3. A readable refusal still pauses the page:** 429, 420, 403, or a redirect to blocked.json. The owner, 2026-12-03: "your recommendation is fine here."
  - These answers mean "stop asking from this address" for all of zKillboard, not one bad page.
  - LESSON #106: stop at the first refusal and stay stopped.
  - The alternative ("never pausing" taken literally) was turned down: it risks zKillboard's own block.
- **D4. No memory of a failed stats lookup** in this delivery.
  - Reopening asks once more: one request, inside the budget and the 1 s spacing.
  - How long to remember a failure is a question for the second item.
- **D5. Out of scope** (the second item, "the page keeps why it paused", its own plan and questions):
  - showing each failure's cause in the lookup budget popover (the popover is off-limits to text changes without the owner's OK);
  - zKillboard's "Reinforced mode" wording;
  - remembering failures.
- **No mockup** (owner's choice: "No UI change, so no mockup"). The only visible change is that the bars and figures load, and a failure says ZKB-05 instead of ZKB-01.

## 3. The build

1. **The two URLs.**
   - `paAffStats`: `${ZKB}/stats/characterID/${id}/kills/`.
   - `gdStats`: `${ZKB}/stats/${zkbGroupPath(g)}/kills/`.
   - Both are cached under the new address (`zkbCachedJson`, key = URL). Old entries under the bare address are never read again and the
     sweep (`dscanCacheSweep`) drops them after the hour.
2. **`o.alone`** (name the build's choice), passed by both stats callers through `zkbCachedJson` → `zkbFetch` → `zkbFetchNow`.
   - A TypeError from `fetch` throws a plain error (no `zkbUnavailable`, no `code`), so `zkbCachedJson` turns it into ZKB-05.
   - An AbortError (the 65 s timeout) is the same, not `slow()`: the stats endpoint isn't zKillboard's list queue, and `slow()` would feed
     the "3 slow lists in a row" rule.
   - A 5xx or 503 status is returned to the caller, so `zkbCachedJson`'s `!res.ok` gives ZKB-05 with the status.
   - Neither touches `zkbUnavailableUntil`, `zkbFailStreak`, `zkbSlowRun` or `ZKB_SLOW_KEY`.
   - 429, 420, 403 and the blocked.json redirect still call `unavailable()` (D3).
   - A good answer resets the streak as today.
3. **The hover for "no answer the browser could read".**
   - `describeEsiFailure(…, undefined)` today says "network error (offline, DNS issue, or ESI/zKillboard unreachable)", which misses the
     real case: an answer without the permission header.
   - For an `o.alone` lookup, suggested: "zKillboard stats lookup: no answer the browser could read (zKillboard's error page, a refusal,
     or your connection)". Shown only in the stats spot's hover (`title`), not in CARD_INFO.
4. **The error catalog.**
   - `ZKB-05`: "where" adds the Pilot Analyzer side panel and the Group Analyzer strip; "trigger" adds "a stats lookup that failed in any
     way other than a refusal (it fails alone, D2)".
   - `ZKB-01`: "trigger" adds "except a stats lookup (ZKB-05)".
   - Keep both entries' other fields.

## 4. Checks

- **`tools/page_checks/affiliation_check.py`**
  - The case "zKillboard down (500)" today expects ZKB-01. It changes to: a 500 on the pilot's stats → ZKB-05 with "500" in the hover.
  - Add: the next Analyze still asks zKillboard (no pause: `zkbUnavailableUntil` stays 0 and the budget gauge shows no pause).
  - The note "(a 500 makes the zKillboard queue wait…)" goes with it.
- **New cases**, in that file and `group_analyzer_check.py`:
  1. The stats address asked ends in `/kills/`, and the bare one is never asked.
  2. A stats request the route aborts (`route.abort()`, as a CORS failure looks to the page) → the spot shows ZKB-05; the pause doesn't
     start; a following list lookup is sent.
  3. A 429 on stats → ZKB-01 and the pause starts (D3).
  4. With the pause already running, the stats lookup sends nothing (ZKB-01, `notSent`).
  - Mocks: `sa_mocks.py` (~415) and `group_analyzer_check.py` (~154) match `/stats/<type>/<id>/` by regex, so `/kills/` still matches. Check that.
- **`zkb_outage_check.py`, `zkb_slow_check.py`, `budget_gauge_check.py`** run unchanged and pass (lists still pause and go slow as today).
- **A mutant per change:**
  - the bare URL back (case 1 fails);
  - `o.alone` ignored (case 2 fails);
  - D3's refusals failing alone (case 3 fails).
- The usual run (`run_checks.py`, `--served`), page size, `check_pii`.

## 5. UI rules it touches

None changed. The spot's text and its dim style are today's (`.pd-dim` in the strip, the side panel's `msg()` line). Only the code in it
changes (ZKB-01 → ZKB-05). No new class, control or colour. The lookup budget popover is not touched (owner's off-limits rule).

## 6. Info text it touches

- **CARD_INFO: none.** "zKillboard, all time" in the Pilot Analyzer's panel (~4009) describes the figures, which don't change. The
  `gdossier` panel doesn't mention the stats lookup.
- **IT_EX_NOTES: none.**
- **The error catalog** (`ZKB-01`, `ZKB-05`) changes as in 3.4.

## 7. Reuse, don't add

- No CSS.
- Code: one option flag through the existing gate (`zkbFetchNow`) instead of a second fetch path. ZKB-05 and its catalog entry already
  exist and are already what a non-OK stats answer shows. No new function, unless the build finds the hover text needs a small helper
  beside `describeEsiFailure`; say so in the pull request.

## 8. Stored data

- No key changes. The IndexedDB `zkb` store gets entries under the new URLs.
- Old page after a revert: it asks the bare URL again and fails as today.
- New page: never reads the old entries.
- Safe both ways.

## 9. DLA

Not touched: same data, same request count (one per lookup, fewer than today counting the redirect), nothing stored differently.

## 10. Hand test (setup: `git fetch origin && git checkout <branch>`, then `python3 -m http.server 8000`, open http://localhost:8000; back: `git checkout main`)

1. Pilot Analyzer: analyze a known pilot. The side panel's "zKillboard, all time" bars load. The budget gauge shows no pause.
2. Group Analyzer: open an alliance and a corporation. The strip's all-time figures load.
3. DevTools → Network → filter "stats": each request ends in `/kills/`, status 200, no red CORS line in the console.
4. Reopen the same group: the figures come from the cache, with no new stats request within the hour.
5. (UNVERIFIED row) The 429/403 row is never provoked on purpose (LESSON #106); the check cases cover it with a stand-in.

## 11. zKillboard's answer (the bare address)

The owner reported the missing header to zKillboard's developer on 2026-12-03. His reply, relayed by the owner at 18:04 PT: "update your code to the redirect, rather than following".
So the bare address is not going to be changed for browsers. Asking `/kills/` directly (D1) is the fix he asks for, and there is no zKillboard-side fix to test.

The snippet below only shows the cause; nothing in the build depends on it. Run it in DevTools' console **on https://threatvector.space** (the origin
matters; a zkillboard.com tab proves nothing). The ids are NPC/test ids: the redirect happens before zKillboard checks the id, so an id
that isn't a player still tests the header.

```js
(async () => {
  for (const t of ['characterID/90000001', 'corporationID/1000125', 'allianceID/99000006']) {
    const u = `https://zkillboard.com/api/stats/${t}/`;
    try { const r = await fetch(u); console.log('PASS', t, r.status, r.redirected ? '→ ' + r.url : 'no redirect'); }
    catch (e) { console.log('FAIL', t, String(e), '(no Access-Control-Allow-Origin on the answer)'); }
    await new Promise(r => setTimeout(r, 1500));
  }
})();
```

Run from the owner's built-in browser on threatvector.space 2026-12-03 ~17:10 PT: 3 FAIL (TypeError: Failed to fetch).

## Built (build queue 079, v2026.12.04.1, branch `079-zkb-stats-fix`)

- As planned. `o.alone` is the flag's name. In `zkbFetchNow` an `o.alone` lookup's unreadable answer or timeout throws an error carrying
  `zkbAlone` ('unread' / 'timeout'), no code; `zkbCachedJson` words its ZKB-05 from it: "no answer the browser could read (zKillboard's
  error page, a refusal, or your connection)" or "no answer within 65 s" (the build review: the first wording would be wrong for a timeout).
  A 5xx (zKillboard's own 503 too) is returned to the caller (ZKB-05 with the status). No new function or CSS.
- The refusal test (429, 420, 403, blocked.json) now runs before the 5xx test, so an `o.alone` lookup's refusal still pauses (D3); for every
  other lookup the order makes no difference (each called `unavailable()`).
- Checks: `affiliation_check.py` covers the Pilot Analyzer (the address, a 500, an aborted request, a 429, the pause running);
  `group_analyzer_check.py` the strip, with the three mutants (the bare address, `o.alone` ignored, a refusal failing alone). The
  timeout's wording is not run in a check (it waits 65 s).
- LESSON #189. CLAUDE.md's zKillboard paragraph names `o.alone`.
- The build review corrected the Sources table: commit 718fd9e1 doesn't touch the redirect, and zKillboard's code sets the header on the
  302 (apistats.php L9-L10).

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| zKillboard redirects `/api/stats/{type}/{id}/` (no sort) with a 302 to `/api/stats/{type}/{id}/kills/` | https://github.com/zKillboard/zKillboard/blob/14f6f82d/view/apistats.php#L12-L17 (zKillboard's `main` branch, commit 14f6f82d of 2026-12-03; corrected at the build review 2026-12-03: the earlier note "redirect added in commit 718fd9e1" was wrong, 718fd9e1 changes only public/js/common.js; the commit that added the redirect is past the 300 commits the build session fetched); zKillboard's own code, primary for zKillboard (not a secondary source) | 2026-12-03 | verified |
| zKillboard serves `/api/stats/{type}/{id}/{sort}/` (sort = kills or isk) with the same handler | https://github.com/zKillboard/zKillboard/blob/14f6f82d/routes.php#L50; zKillboard's own code, primary for zKillboard (not a secondary source) | 2026-12-03 | verified |
| From threatvector.space, the bare stats URL fails with a TypeError (CORS), the `/kills/` URL answers 200 with the stats object | live answer seen in the owner's built-in browser, fetch from https://threatvector.space, 2026-12-03 ~17:05 PT (alliance, corporation, character) | 2026-12-03 | verified |
| zKillboard's own code puts Access-Control-Allow-Origin `*` on the 302 too (set on the response before the redirect is returned), so the header is lost after zKillboard's code, between it and the browser | https://github.com/zKillboard/zKillboard/blob/14f6f82d/view/apistats.php#L9-L10; zKillboard's own code, primary for zKillboard (not a secondary source); added at the build review | 2026-12-03 | verified |
| Callers should ask the redirect's target (`/kills/`), not follow the redirect; the bare address won't be changed for browsers | live answer from zKillboard's developer, relayed by the owner with a screenshot, 2026-12-03 18:04 PT: "update your code to the redirect, rather than following"; the provider's own word, primary | 2026-12-03 | verified |
| The all-time figures the page reads come from the stored statistics record, independent of the sort | https://github.com/zKillboard/zKillboard/blob/14f6f82d/view/apistats.php#L39 (`statistics` document) and #L56-L61 (the sort orders only topLists); zKillboard's own code, primary for zKillboard (not a secondary source) | 2026-12-03 | verified |
| 429 / 420 / 403 / blocked.json mean zKillboard refusing the address | https://github.com/zKillboard/zKillboard/blob/14f6f82d/view/api.php#L95-L100 (blocked.json after 40 errors in 5 min), zKillboard's own code, primary for zKillboard (not a secondary source); 429/420/403 from Cloudflare: not in the source | 2026-12-03 | UNVERIFIED: Cloudflare's rules in front of zKillboard are not public; zKillboard's developer would settle it. The page already treats them so (LESSON #106) |
