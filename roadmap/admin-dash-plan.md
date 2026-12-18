# Shared maps server: your usage dashboard (the free plan's daily budget, day by day, and how many are on right now), and caps on how many maps can be made

**Status:** BUILT 2026-12-17 (build queue 096, v2026.12.17.3, branch `096-admin-dash`). Plan ready 2026-12-12 (rev 2: budget view, + map caps; the owner: "yes"). Written by the research session against main 58583c7 (v2026.12.12.1); section 0 is the build session's review against main 4fccad1 and what the build did differently, and is newer than the rest. Mockup `Claude outputs/admin_dash_mockup.html` (section 13), scripts in `roadmap/admin-dash-mockup/`.

Backlog: "Shared maps server: an admin dashboard (how many users are connected and using shared maps)". The leadership view (per map, in the site, for map Admins and Managers) is a separate backlog item, not this plan.

## 0. Build review (build session, 2026-12-17, against main 4fccad1, v2026.12.17.2), and as built

The owner's go-ahead 2026-12-17 ("yes"): build with these corrections, the label "Characters on them" (R8), and admin.html as the one extra page allowed to run script (R4). Where this section and the rest differ, this section is newer.

**Wrong in the plan**
- **R1 Storage bar:** `durableObjectsStorageGroups` holds only the older key-value objects. Ours are SQLite-backed, which report in `durableObjectsSqlStorageGroups`, per namespace: read that, the newest figure of each namespace, summed. As planned the bar would always read 0.
- **R2 Object requests bar:** with hibernation every WebSocket message is its own row of type `hibernation` in `durableObjectsInvocationsAdaptiveGroups`; the bill counts 20 as one. Group by `date` and `type`, divide that type by 20. As planned the bar would read too high.
- **R3 One query for four datasets:** one wrong field name empties the whole page. Ask each dataset on its own (4 subrequests of 50), so only its own row is missing, with why.
- **R4 publish.py:** section 4's "admin.html needs nothing there" is out of date since 097: a served page with script is refused. The rule: admin.html alone may have one inline script, only if its CSP is exactly the expected one with that script's hash, with no inline handler or javascript: address, and the script never names the browser's storage (the saved EVE logins), eval or innerHTML (`admin_problems`).

**Changed since by 107 (several characters per connection) and 105**
- **R5** `server.patch` no longer fits worker.mjs: the alarm now also fires for pilots-here sends, up to every 5 s. Reporting in `alarm()` as the prototype does would cost up to 17,280 requests a day per busy map; it reports only in the hourly branch. A socket learns its characters at `hello`, after the prototype's report at accept: report after `hello` (and after a refused hello), only when the two numbers changed.
- **R6** `dirLive` refuses `pilots > socks`: now `pilots > 20 x socks` (SHARE_MAX).
- **R7** `admin` in `/auth` and the `/admin` check: any of the ticket's proven characters (`ownOf`), as CREATORS works since 107. The cap counts the character that would become the map's Admin (`by`); the refusal carries its id (`char`) and the message names it when it is a saved character.
- **R8** "Pilots on them" counts characters: one person can bring 20. Connections is nearer to people. Label: "Characters on them".
- **R9** A tab's answer can take longer than 4 s (it renews every saved character's login first): the tab answers "wait" at once and admin.html then waits up to 30 s. A tab that can't reach the map server says so, not "isn't logged in".
- **R10** The login is on the profile's Characters tab now, not the EVE tab: admin.html's messages and the hand test. patch.py's replacement 4 (`shAuth`) no longer matched; the other eight did.
- **R11** The hand test uses `tools\handtest\handtest.cmd` and Windows commands; handtest.html has a Server counts button (9).
- #120's bookmark ops (`bm`, `bm-`) don't touch any of this.

**Also as built**
- The 7 | 30 days buttons are off while a question is under way, and go back to the days shown when it fails (in the mockup a press then changed the button but not the table).
- A number Cloudflare didn't give says n/a and why, in its own row; when it refuses everything, the message says to check the two secrets.
- The prototype files (`server.patch`, `patch.py`, the first `admin.html`, `snap_ad.py`) aren't kept: the built code and `tools/page_checks/admin_page_check.py` replace them. The second mockup (the Maps icon) isn't either: the page itself has the icon now.

## 1. What and why

[stated] 2026-12-11: "add a backlog item: need an admin dashboard that tells me how many users are connected to the server and using the shared maps. any way to do this without affecting our traffic for the site?"

Today (main 58583c7):
- Each map's Durable Object (`MapRoom`, server/worker.mjs) knows only its own sockets (`room.socks`, `room.who()`, `room.chars()`). The `Directory` knows which maps exist (access-list rows, `entry` table in server/core/directory.mjs) but not who is on. No route gives a total.
- Workers Logs are off on purpose (1a plan section 6: nothing about who uses a map is kept), and the code writes no log lines.
- The site (GitHub Pages) never touches any of this: whatever is built here costs only the server's free-plan quota, and only the Worker's.
- Cloudflare already counts what the free plan limits (requests, rows, active time, storage) for the account, per day, and serves it through its GraphQL Analytics API and dashboard at no quota cost.

[stated] 2026-12-12, after the first draft: "My goal was moreso about having a dashboard that shows metrics for ALL users (not specifics, just counts) to assess usage and understanding how much of the budget might get used." and "i feel like the metrics could be useful to an org leadership team that manages a large alliance and multiple maps but i also think that these metrics could then be built into the existing page." Then, to the split (your view now; the leadership view inside the site later): [stated] "I think you're on the right track. let's go with the new split option. first let's build my view."

## 2. Decisions

Answered 2026-12-11 by multiple choice, every answer the "(Recommended)" one:
- **D1 What it shows:** [stated] "Counts only (Recommended)": maps open now, pilots on them, connections; no names. Plus the number of maps that exist (a count the Directory already has; drop it if unwanted).
- **D2 Where:** [stated] "Separate admin page (Recommended)": `admin.html` beside index.html, never loaded by users, so the 800 KB served page only gains the small icon and answer of section 5.
- **D3 Updating:** [stated] "A Refresh button (Recommended)": asked once on open and on each press; nothing polls.
- **D4 History:** [stated] "Right now only (Recommended)": no history kept anywhere.
- **D5 Mockup:** [stated] "Yes, a quick mockup (Recommended)".
- **D6 Approach B** (recommended 2026-12-11, taken as the basis, not asked separately): each open map tells the Directory its counts; a new `/admin` route answers from the Directory for character ids in a new `ADMINS` secret (like `CREATORS`).
- **D10 The budget, as Cloudflare counts it** (the split, [stated] above): `/admin` also asks Cloudflare's GraphQL Analytics API, once per Refresh, for the account's use today (UTC, so far) and the days before, and shows each against the free plan's limit. Cloudflare's numbers, not the server's own, because they are what the limits are applied to; nothing is stored by Threat Vector, so "right now only" (D4) still holds for its own data. This adds two secrets: `CF_API_TOKEN` (permission Account › Account Analytics › Read, nothing else) and `CF_ACCOUNT_ID`.
- **D11 What today shows** (research session's call, in the mockup): one row per limit with a bar and its percent: Worker requests (100,000 a day), Object requests (100,000), Rows written (100,000), Rows read (5,000,000), Object time in GB-s (13,000), and Storage (5 GB, a total, not daily). Under each: the number of the limit and "on pace for about N% by 00:00 UTC" (today's use ÷ the share of the UTC day gone; shown once an hour or so of the day has gone). Amber from half a limit or when on pace to pass it; red from 90%. The heading says the UTC date and when it starts over.
- **D12 Day by day:** a table of the last 7 days, with a 30-day switch (asks again): the day, Worker requests, Object requests, Rows written and the day's busiest limit in percent (on a phone only the day and the busiest limit). 30 is the most Cloudflare keeps for every plan (Sources).
- **D13 Whole account:** the limits are per account, so usage is the account's (both Workers and anything else on it); the note says so. If the counts can't be had (no token, Cloudflare refuses), the page still shows "Right now" and says why in one line.

The research session's calls (told to him, not asked):
- **D7 Counts kept as numbers per map, never who:** the Directory gets a `live` table `(map, socks, pilots, at)`. A map's object sends its whole count (not +1/−1) when a socket opens, when one closes, when it closes one (refused, removed from the list) and at its hourly re-check while anyone is on. 0 sockets deletes the row. A row not reported for 75 minutes is dropped when counts are read: Cloudflare can restart an object (a deploy, its own maintenance) and close its sockets without calling `webSocketClose` (sources), and the pages reconnect, so the next report corrects it; a map everyone left during a restart can count for up to 75 minutes.
- **D8 Pilots** = distinct characters on each map, added up across maps (a pilot with two maps open counts on each). Counting each pilot once across maps would need the Directory to hold character ids while they're on, which 1a section 6 rules out; since 090 a page connects only the map in front, so the sum is almost always exact.
- **D9 Connections** = open sockets (a page with a map in front; two tabs are two).

Answered 2026-12-12 by multiple choice, both the "(Recommended)" one:
- **D14 How the admin page knows it's you:** [stated] "From an open Threat Vector tab (Recommended)". The EVE app's callback is the site's root only (`claude/reference/eve-sso-apps.md`), so admin.html can't log in by itself, and a ticket can't travel in an address (1a section 6). admin.html asks over a BroadcastChannel (`tv-admin`, same origin only); a tab of the site that's logged in with EVE answers with its shared-maps ticket if the server called its character an admin, else says "not an admin" or "not logged in". The server checks `ADMINS` again. Needs the site open in another tab of the same browser. (Not taken: an `ADMIN_KEY` secret pasted into the page.)
- **D16–D19 Map caps** (asked 2026-12-12 after [stated] "should we put a hard cap on the number of maps someone can create?"; all "(Recommended)"): [stated] "20 (Recommended)" (D16: a character may be an Admin of at most 20 maps; Create is refused past it), [stated] "Yes, 500 (Recommended)" (D17: at most 500 maps on the server), [stated] "No, same caps for everyone (Recommended)" (D18: `ADMINS` characters are capped too; the numbers can be raised in the Worker's settings), [stated] "Into the usage-dashboard plan (Recommended)" (D19: one build, one redeploy). Why a guard and not a budget control: a map nobody has open costs only a few KB of storage; the daily budget goes on activity. The caps stop a bug or a runaway creator, and keep everyone's maps under the 100 a person's map list can show (`MINE_MAX`).
- **D15 A way in from the site:** [stated] "Admins-only icon in Maps (Recommended)": a small bar-chart icon first in the Maps panel's header, shown only when the server says your character is an admin; it opens admin.html in a new tab. (Not taken: bookmark only.)

## 3. The server change (as in the prototype `server.patch`; the 21 existing tests and 20 mutants still pass, 4 new tests pass)

- `core/directory.mjs`: `LIVE_STALE_MS = 75 min`; `dirInit` adds `live (map TEXT PRIMARY KEY, socks INTEGER NOT NULL, pilots INTEGER NOT NULL, at INTEGER NOT NULL)`; `dirLive(sql, map, socks, pilots, now)` (map id checked, whole numbers 0–100000, pilots ≤ socks; 0 deletes; else INSERT OR REPLACE); `dirStats(sql, now)` (deletes stale rows, then `{live, socks, pilots, maps}`; `maps` = distinct maps in `entry`); `dirDrop` also deletes the map's `live` row.
- `core/directory.mjs`, caps (D16–D19): `CAP_PER_CHAR = 20`, `CAP_ALL = 500`; `capsOf(env)` (the Worker's vars `MAPS_PER_CHAR` / `MAPS_MAX` when set to a whole number above 0, else those); `entry` gains a `role` column (`admin` or `other`; added once with ALTER TABLE in `dirInit`; `dirPut` writes it); `dirCount(sql, char)` → `{mine: maps where this character's own entry is Admin, all: maps in all}`. Rows written before the column existed have no role and don't count toward anyone's 20 until that map's list next changes (maps made before the deploy are few; the server-wide count includes them).
- `core/usage.mjs` (new): `LIMITS` (the free plan's numbers, one table); `usageQuery()` (one GraphQL query with variables, four datasets: `workersInvocationsAdaptive` sum requests, `durableObjectsInvocationsAdaptiveGroups` sum requests, `durableObjectsPeriodicGroups` sum activeTime, rowsRead, rowsWritten, `durableObjectsStorageGroups` max storedBytes, each by `date`); `usageDays()` (totals per UTC day, newest first, missing days 0, GB-s = active time in seconds × 0.125, the 128 MB Cloudflare bills); `usageRead(env, now, days)` (7 or 30 days; `{days, limits, day, msLeft}` or `{err}`: `no-token`, `usage-unreachable`, `usage-<status>`, `usage-refused` (Cloudflare's error text is never passed on), `usage-shape`).
- `worker.mjs`:
  - `idSet()` shared by `creators(env)` and a new `admins(env)` (secret `ADMINS`, comma-separated ids).
  - `/auth`'s answer gains `admin: true|false`.
  - `POST /maps` (D16–D19): after the creator and name checks, the Directory's `/count`; `mine ≥ perChar` → 403 `{err: 'map-cap', max}`; `all ≥ all-cap` → 403 `{err: 'server-full', max}`; then as today. Two Creates at the same instant could both pass the count (a guard, not a lock).
  - `POST /admin {ticket, days}`: bad ticket 401 (as every route); not in `ADMINS` 403 `{err: 'not-an-admin'}`; else the Directory's `/stats` and `usageRead` at once, 200 `{now: {live, socks, pilots, maps, mapsMax} | null, usage: {...} | {err}}`. The ticket is read, not spent (like `/maps/mine`).
  - `MapRoom.live()`: one inner request to the Directory's `/live` with this map's `socks.size` and `chars().length`, inside try/catch (a Directory failure never breaks a join or a leave). Called after a socket is accepted, in `webSocketClose` when one left, after `r.close`, after a list change that closed someone (`applyRecheck` now returns whether anyone left), and in `alarm()` every hour while anyone's on.
  - `Directory.fetch`: `/live`, `/stats` and `/count`.
- `server/README.md`: the routes table gets `/admin`; Settings gets `ADMINS`, `CF_API_TOKEN` (how to make it: Cloudflare dashboard › My Profile › API Tokens › Create Token › Custom, permission Account › Account Analytics › Read, this account only) and `CF_ACCOUNT_ID` (the account's id from the dashboard), all secrets, both environments; and the two optional vars `MAPS_PER_CHAR` (20) and `MAPS_MAX` (500).
- No protocol change, no new Durable Object, nothing about who is stored (a test reads the `live` table's columns).

## 4. The admin page (`admin.html`, the mockup's file with the stand-ins taken out)

- One panel in the site's panel look (`--panel`, 1 px `--line`, 6 px corners, the shadow), heading "Shared maps server" and a tag "Live server" (green) or "Test server", chosen by the page's own origin (`AD_HOSTS`: threatvector.space → the live Worker, localhost:8000 → the test Worker, the same pairs as `SH_HOSTS`). Under it "As of 08:31:18" (this computer's clock) and **Refresh** (the one main action, `.mys-primary`, off while asking).
- Sections: **Today's free plan** (D11), **Right now** (four tiles: Maps open, Pilots on them, Connections, Maps in all; the last says "of 500", the server-wide cap), **Day by day** (D12, 7 days | 30 days), and a note (counts only; Cloudflare's count for the whole account, which can trail by a few minutes; limits start over at 00:00 UTC).
- Messages: asking your tab (first open); no Threat Vector tab answered (after 4 s); your tab isn't logged in with EVE; that character isn't an admin; the server can't be reached; usage not set up (no token) or not given this time, with the counts still shown; any other answer with its status.
- Every number is put in with `textContent`; bars are `role="meter"` with their numbers. Phone: tiles 2 × 2, the meters' bars on their own line, the day table's middle columns hidden, buttons 44 px. Nothing stored in the browser. `<meta name="robots" content="noindex">`, `referrer no-referrer`.
- Its own CSP: `default-src 'none'; script-src 'sha256-…'; style-src 'unsafe-inline'; img-src 'self'; connect-src` the two Workers over https only; `base-uri 'none'; form-action 'none'; object-src 'none'`. Cloudflare's API is called by the Worker, never by the page.
- Served as is: `tools/publish.py` serves every tracked file and strips only index.html, so admin.html needs nothing there; `tools/csp_hash.py` learns admin.html's expected policy and `--check admin.html` / `--write admin.html` (run_checks gets the check).
- CLAUDE.md: "single-file tool" stays true for the tool; one line says admin.html is the server's admin page, not linked for users.

## 5. The site's page change (as in the mockup's `patch.py`; served index.html about +0.5 KB gzipped)

- `shAuth` keeps `admin: r.body.admin === true` in `sh.auth`.
- (D15) `SH_ADMIN_SVG` (three bars, the header icons' 15 px line style) and `button.sh-ico[data-sh="admin"]` first in the Maps header, `hidden` unless `sh.auth.admin` (set in `shPaintPops`; `button.sh-ico[hidden]{display:none;}` because the class sets display); `aria-label="Server usage"`, title "Shared maps server: usage and how many are on (opens a page; admins only)"; press → `window.open('admin.html', '_blank', 'noopener')`.
- (D16–D19) `shCreate`: a 403 `map-cap` says "You're an Admin of 20 shared maps, the most one character can have. Delete one to make another."; `server-full` says "The map server is full (500 maps). Ask the owner, or delete a map you don't use." (both with WH-04, under the name field, as today's errors); the number comes from the server's `max`.
- (D14) `shAdminArm()` (called with `shTrackArm()` at start, only where `shHost()`): a `BroadcastChannel('tv-admin')`; on `{t: 'need'}`: not logged in → `{t: 'login'}`; else `shAuth()` → `{t: 'tk', ticket}` if `admin`, else `{t: 'noadmin'}` (and repaints Maps, so the icon follows); a failure → `{t: 'login'}`. A tab never sends a ticket for a character the server didn't call an admin.

## 6. Traffic and quota

- **The site:** none. admin.html is fetched only when he opens it; index.html grows by about 0.3 KB.
- **The server, regular users:** +1 Durable Object request (an inner call to the Directory) per socket opened, +1 per socket closed, +1 per open map per hour; +1 SQLite row written per report (a few with the key's index). Nothing per message or per `here`. Example: 10 pilots opening a map 6 times a day, 3 maps open 24 h: about 120 + 72 ≈ 200 requests a day, 0.2% of the free 100,000.
- **Looking:** each Refresh is 1 Worker request + 1 Directory request + 1 call to Cloudflare's API (4 as built, R3; a subrequest, not a Worker request; Cloudflare allows about 300 analytics queries per 5 minutes) (+ one `/auth` when the tab's ticket is stale, which already happens for shared maps). Free-plan figures: section Sources.

## 7. Security and privacy

- `ADMINS` is a Cloudflare secret (no character id in the public repo), checked on every `/admin`, beside the existing ticket check, origin check and body cap.
- `CF_API_TOKEN` can only read analytics for this account; it never leaves the Worker (the page gets numbers, not the token or Cloudflare's error text). A leaked token would show these same numbers, nothing more; revoke it in the dashboard.
- Counts only: the `live` table has no character column (tested); `/admin` returns four numbers. The 1a plan's section 6 still holds: nothing about who uses a map is kept.
- No ticket or token in any address. The BroadcastChannel reaches only pages of the same origin in the same browser; the site's CSP keeps out injected scripts, and only an admin character's tab sends a ticket (one it already holds, 120 s life).
- CCP's DLA: no new ESI or SSO call; no data about players.

## 8. Deploying (server first)

1. Make the analytics token once (README). Both Workers: the secrets `ADMINS` (your character id, the same as `CREATORS` unless you want otherwise), `CF_API_TOKEN` and `CF_ACCOUNT_ID`, then the deploy, with `--env test`; after the hand test, the same with `--env live`, before the page merges. The commands are in the pull request and server/README.md.
2. An old page with the new server: the extra `admin` field is ignored. The new page with an old server: no `admin` → no icon; admin.html says the server didn't answer (404 not-found).

## 9. Checks (the build)

- Server (node, `run_checks` fast steps): the prototype's `test/admin.test.mjs` cases folded into core.test.mjs / worker.test.mjs (counts per map, absolute not added, 0 drops the row, stale after 75 min, delete drops it, bad input refused, no character column; `/admin` 403 for a non-admin, 401 forged, 200 shape, no token → counts plus `no-token`, joins/leaves/alarm after a sleep report, delete counts nowhere; `/auth`'s `admin`; usage: one query with variables to Cloudflare's address with the Bearer token, 7 or 30 UTC days, today first, sums per day, missing days 0, GB-s, a day outside ignored, each error kind, Cloudflare's error text not passed on). Nothing calls Cloudflare in the checks (a stand-in). Caps: Admin-of count (a Manager entry doesn't count), server-wide count, the role column added once, vars and bad vars, the 20th/500th refused with `max`, an admin capped too, deleting makes room. Mutants (+7): the per-character check removed; the server-wide check removed; the `ADMINS` check removed; the stale delete removed; `dirDrop` keeping the live row; `webSocketClose` not reporting; GB-s without the 0.125.
- As built: `server/test/admin.test.mjs` (10 tests) and 21 mutants.
- Page (`tools/page_checks/admin_page_check.py`, Playwright, the mockup's `snap_ad.py` made a check, 116 cases at 1440 and 390): the six meters in order with their numbers, pace and colours (amber from half, red from 90%, storage without a pace), the day line, 7 and 30 days, the busiest limit named, the counts, the tag, columns on a phone, Refresh off while asking and keeping what's shown, usage missing with the counts kept, each message in the error colour, no sideways scroll, no page errors; on index.html: both cap messages under the name field, the icon for an admin only, its place and name, it opens admin.html with noopener, the tab answers `tk` / `noadmin` / `login`.
- `csp_hash.py --check admin.html`; on index.html `check_ui_rules` 0, `check_html_sinks` at the baseline, `publish.py --size`.

## 10. UI rules it touches

- **Buttons:** Refresh is the one main action (`.mys-primary`); the mockup bar isn't part of the page.
- **Panels:** the admin panel uses rule B's look (it isn't over a map, but it's the site's panel).
- **Tags:** the environment tag is a tag (3 px corners, faint fill, no border).
- **Header icons:** the Server icon is a `button.sh-ico` like New and Join: neutral, 32 px, 44 px on a phone. It isn't a map control.
- **Empty states:** no dashes; a first open shows a message in place of the tiles, and nobody on shows real zeros.
- **Contrast:** dim text 4.8–5.1:1, amber percent 7.4:1, red (#f08b7e) 7.1–7.5:1, the green tag 6.4:1, Refresh's text 8.0:1. Colour is never alone: every bar has its percent and numbers.
- **The 7 | 30 days switch** is two small buttons in the tag look (pressed `--tag-on` with a cyan edge), like the page's segmented buttons; not a switch (`.mys-sw` is for on/off).
- **Close buttons:** none; it's a page, not a dialog.
- **Phone:** 44 px controls, 2 × 2 tiles.
- `check_ui_rules.py` reads index.html's rules. On admin.html it reports index.html's missing rules (21; no switch, slider or map there), so the page check covers admin.html's look instead.
- **Conflict to flag:** a second HTML page in a tool described as single-file. He chose this (D2); CLAUDE.md gets the one line in section 4.

## 11. Info text it touches

None for users: the icon shows only to admins, with its title; the cap messages explain themselves where Create is refused, and `whmap#shared` says nothing about making maps; the Maps panel's privacy line ("A shared map's chain, labels, notes and layout are kept on Threat Vector's server until an Admin deletes it…") stays true (counts aren't about people and go when the map empties). Docs: server/README.md (route and secret), CLAUDE.md's shared-maps paragraph (`/admin`, `ADMINS`, admin.html), the 1a plan's route list if the build updates plans.

## 12. Reuse, don't add

- The Directory (no new Durable Object) and its `inner` / `innerJson` / `dirStub` calls.
- The ticket (`ticketRead`, `shAuth`) and the `CREATORS` pattern for `ADMINS` (one `idSet`).
- The header's `button.sh-ico` and its icon style, `.mys-primary`, the global button, the site's colour values (copied from index.html's `:root`, no new colours), the page's error red #f08b7e and `--it-clear` green.
- BroadcastChannel, as the login already uses (`SSO_BC = 'tv-sso'`).
- Cloudflare's own usage counts (GraphQL Analytics API) instead of counting requests ourselves.
- Not added: polling, history kept by Threat Vector, a Workers Analytics Engine dataset, logs, any call from the page to Cloudflare.

## 13. Mockup

`Claude outputs/admin_dash_mockup.html`: admin.html standalone, with a MOCKUP bar that switches between made-up answers: a calm day, a busy evening, nobody on, usage not set up, Cloudflare refused, no tab, tab not logged in, not an admin, server down; 7 | 30 days works. Made by `roadmap/admin-dash-mockup/build_ad.py`, since the build from the page as built. The owner approved the first version on 2026-12-12, with a second file showing the icon in the Maps panel. No real names or ids.

## 14. Hand test

The steps are in the pull request, with every command. What they settle here: the UNVERIFIED rows below, by comparing Today's free plan with Cloudflare's own dashboard (Workers & Pages for Worker requests; the Durable Objects page for the account's requests, duration, rows and storage).

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| Free plan, Durable Objects: 100,000 requests a day, 5 million rows read and 100,000 rows written a day; a request to a Durable Object from a Worker or another object (each stub call / RPC session) is one billed request; incoming WebSocket messages 20:1 | https://developers.cloudflare.com/durable-objects/platform/pricing/ | 2026-12-12 | verified |
| An object that restarts (a deploy, maintenance) closes all its WebSocket connections, hibernated ones too; clients must reconnect | https://developers.cloudflare.com/durable-objects/concepts/durable-object-lifecycle/ | 2026-12-12 | verified |
| Since 2026-10-30 a deploy is deferred by default: an active object keeps its code up to 5 minutes while it waits to hibernate; Hibernation API sockets stay connected when it adopts new code after hibernating | https://developers.cloudflare.com/changelog/post/2026-10-30-durable-objects-deferred-code-updates/ | 2026-12-12 | verified |
| BroadcastChannel talks only between pages and workers of the same origin (and storage partition) | https://developer.mozilla.org/en-US/docs/Web/API/Broadcast_Channel_API (docs) | 2026-12-12 | verified |
| Cloudflare's GraphQL Analytics API: one address (`https://api.cloudflare.com/client/v4/graphql`) with a Bearer token; Workers data in `workersInvocationsAdaptive` (sum `requests`); Durable Object data in `durableObjectsInvocationsAdaptiveGroups` (sum `requests`), `durableObjectsPeriodicGroups` | https://developers.cloudflare.com/analytics/graphql-api/tutorials/querying-workers-metrics/ and https://developers.cloudflare.com/durable-objects/observability/metrics-and-analytics/ | 2026-12-17 | verified |
| Free plan, Durable Objects: 13,000 GB-s a day and 5 GB stored in all; incoming WebSocket messages billed 20:1 | https://developers.cloudflare.com/durable-objects/platform/pricing/ | 2026-12-17 | verified |
| `PRAGMA table_info` is allowed in a Durable Object's SQLite (the role column is added after reading it) | https://github.com/cloudflare/workerd/blob/main/src/workerd/util/sqlite.c++ (lines 1327-1335; not a secondary source: Cloudflare's own runtime) | 2026-12-17 | verified |
| Each update of an index counts as one more row written | https://developers.cloudflare.com/durable-objects/api/sqlite-storage-api/ | 2026-12-17 | verified |
| SQLite-backed objects' storage is in `durableObjectsSqlStorageGroups` (max `storedBytes`, per `namespaceId`); `durableObjectsStorageGroups` is empty for them | UNVERIFIED: secondary only (other projects that checked it live: github.com/tarematsu/HP/pull/2250, github.com/Yarden-zamir/kitshn/pull/124, 2026-12-17); confirmed at the hand test (step 4: Storage isn't 0 and matches the dashboard) |
| The token's permission: Account › Account Analytics › Read | https://developers.cloudflare.com/analytics/graphql-api/getting-started/authentication/api-token-auth/ | 2026-12-12 | verified |
| About 300 GraphQL queries per user per 5 minutes | https://developers.cloudflare.com/analytics/graphql-api/limits/ | 2026-12-12 | verified |
| Every plan keeps at least 31 days of adaptive analytics, up to 30 days per query (2026-10-02) | https://developers.cloudflare.com/changelog/post/2026-10-02-30-days-analytics-on-every-plan/ | 2026-12-12 | verified |
| Workers Free: 100,000 requests a day reset at midnight UTC; 50 subrequests and 10 ms CPU per request | https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-12 | verified |
| `durableObjectsPeriodicGroups` has sum `activeTime` (microseconds), `rowsRead`, `rowsWritten`; GB-s = activeTime ÷ 1,000,000 × 0.125; `date` works as a dimension and filter on all four datasets | UNVERIFIED: secondary only (other projects' code and issues on github.com, e.g. github.com/waterfausett/FortyTwo.Blazor/issues/135, 2026-12-12; Cloudflare's own page says to use introspection); confirmed at the hand test (step 4) or by an introspection query with the token |
| In `durableObjectsInvocationsAdaptiveGroups` each hibernated WebSocket message is one row of `type` `hibernation`, not yet divided by 20 | UNVERIFIED: Cloudflare says hibernated incoming messages appear in that dataset; the type and the count are secondary (github.com/Yarden-zamir/kitshn/pull/124, 2026-12-17); confirmed by comparing with the dashboard's usage figure at the hand test (step 4) |
| The EVE apps' callback URLs are the sites' roots only (`https://threatvector.space/`, `http://localhost:8000/`) | `claude/reference/eve-sso-apps.md` (the owner's portal) | 2026-12-12 | verified |
