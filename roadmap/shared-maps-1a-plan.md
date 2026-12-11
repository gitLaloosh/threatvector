# Shared wormhole maps, delivery 1a: the server — plan

**Status:** BUILT 2026-12-11 (build queue 089, branch `089-shared-maps-server`; page unchanged); see "Built" at the end for where the build differs. PLAN 2026-12-10 (research session, against main 379d853); build review 2026-12-11 (build session, against main 52b5d2b): section 13. The site doesn't change in 1a: nothing in `index.html`. Delivery 1b (the page side, with a mockup) is the Project doc `claude/roadmap/shared-maps-1b-plan.md` (build queue 090), built after this one is merged and running on the owner's test Worker.
Research and decisions: the Project doc `claude/roadmap/shared-maps-research.md` (sections 13–15; panel review in 14). The research session's prototype of the core: the Project folder `claude/roadmap/shared-maps-proto/`, superseded by `server/core/`. Backlog: "Shared wormhole maps (several users, live)".

## 1. The owner's decisions this plan follows

- [stated] 2026-12-10 "it's time to start researching support for multiple users to integrate their maps with one another in real time. similar to wanderer."
- What: [stated] "A first, Wanderer import later (Recommended)". Hosting: [stated] "Cloudflare on my account, free plan (Recommended)".
- Joining: [stated] "EVE login + access lists (Recommended)"; scope [stated] "Characters, corps, alliances now (Recommended)"; roles [stated] "Map owners can assign roles to members of the list just like in-game access lists.", then [stated] "add viewer".
- Shared first: [stated] "The chain only (Recommended)", widened 2026-12-10 to labels, notes and layout (Q5). Notes naming other players: [stated] "Yes, allowed".
- Remove all and restore: [stated] "Admins only (Recommended)". Quota risk: [stated] "Acceptable; add the rate-limit rule later (Recommended)".
- Deploy: [stated] "By hand to a test server first (Recommended)". Login step: [stated] "One login call, then a ticket (Recommended)".
- Server unreachable: [stated] "Read-only until back (Recommended)" (page side, 1b). Tracking only while a page is open: [stated] "Only while a Threat Vector tab is open (Recommended)" (no login keys on the server).
- Proxy: [stated] "Fix R2Z2 reader now; feed fan-out later (Recommended)": no zKillboard or general ESI calls through this server.
- Split: [stated] "yes" to 1a (the server alone, its own tests, the site unchanged) and 1b (the page side).
- Build review 2026-12-11: `CREATORS` [stated] "Cloudflare secret (Recommended)"; token signatures [stated] "Match the page: RS256 or ES256 (Recommended)" (section 13).

## 2. What 1a builds

A new folder `server/` in the repo, deployed by the owner to his Cloudflare account (a test Worker first, then the live one):

```
server/
  core/rules.mjs   core/map.mjs   core/acl.mjs   core/auth.mjs   core/room.mjs   core/directory.mjs   (plain JS, no Cloudflare imports)
  worker.mjs        the Worker (routes, CORS, origin check, ticket check), the MapRoom and Directory Durable Object classes
  wrangler.toml     two environments: test (localhost:8000, the localhost client ID) and live (threatvector.space, the live client ID)
  test/             node:test cases (core + worker with a fake env), their helpers, the mutants
  README.md         what it is, the deploy steps (section 8), the settings it needs
```

- `tools/run_checks.py`: two fast steps, the server's tests (the last line `# fail 0`) and its mutants.
- `tools/publish.py`: `server/` in `NOT_SERVED`, so the site doesn't serve the server's files. The repo is public anyway; this only keeps the site to the site.
- `tools/check_picker.py`: `server/*` maps to the fast tier. `.gitignore`: a local Wrangler install in `server/`.
- No `.github/workflows` change (no automatic deploy: the owner's choice).

## 3. The routes (the Worker)

All answers JSON. CORS: `Access-Control-Allow-Origin` only for the environment's own origin (`ORIGIN` setting: `https://threatvector.space` live, `http://localhost:8000` test); any other `Origin`, or none, → 403 before anything else runs (Cloudflare's own advice: turn bad requests away in the Worker, before a Durable Object).

| Route | Who | What |
|---|---|---|
| `POST /auth` `{token}` | anyone with an EVE login | Checks the EVE access token (`eveCheck`, the page's own rule, `ssoVerify`: the key its kid names from CCP's `jwks_uri`, cached an hour and read again once for an unknown kid; RS256 with an RSA key or ES256 with a P-256 key and nothing else; issuer; audience holds this environment's `CLIENT_ID` and "EVE Online"; expiry; `sub` in either form). Looks up corporation and alliance with ESI's public `POST /characters/affiliation/` (as the page does), sending the page's `ESI_UA` as `User-Agent`. Answers `{ticket, char, name, corp, alliance, exp, creator}` (`creator`: the character is in `CREATORS`, so the page shows New shared map; plan 1b D7). The token is never stored, logged or sent on. |
| `POST /maps` `{ticket, name}` | characters in `CREATORS` | Creates a map: a new Durable Object (`newUniqueId`), its access list `[{char, <you>, admin}]`, its name (1–32 characters, cleaned). Answers `{id}` (64 hex characters: the map's link, unguessable, still checked against the list; an id `idFromString` refuses is a 404). |
| `GET /maps/<id>/ws` (WebSocket) | anyone the list lets in | `Sec-WebSocket-Protocol: tv1, tk.<ticket>`: the Worker checks the ticket's signature and age, then hands the request to the map's object, which checks single use and the role. The answer names `tv1` (the wire version). The ticket never goes in the address. |
| `POST /maps/mine` `{ticket}` | anyone with a ticket | The maps whose list has your character, corporation or alliance (not Blocked), from the Directory (section 4a): `[{id, name}]`. |
| `POST /maps/<id>/delete` `{ticket}` | the map's Admins | `ctx.storage.deleteAll()`: the map, its list and its log are gone; sockets closed (4004 `deleted`); the Directory drops it. |

- **The ticket:** `{char, name, corp, alliance, exp, jti}` signed with HMAC-SHA256 (`TICKET_SECRET`, a Cloudflare secret, never in the repo). Life 120 s; single use where it opens a socket or deletes a map (the object remembers each `jti` in storage until it expires). The page asks `/auth` again to reconnect (its access token is refreshed by the page's own login code).
- **Affiliation failing:** if ESI doesn't answer at `/auth`, the ticket carries no corporation or alliance (`corp: 0`): only character entries let that pilot in until the next try (fail closed).

## 4. One map's object (MapRoom, around `Room`)

- **Sockets with hibernation:** `this.ctx.acceptWebSocket(server)`; `webSocketMessage`, `webSocketClose`, `webSocketError`. Each socket's `{char, name, corp, alliance, role, ver, here, win}` is kept with `ws.serializeAttachment` (16,384 bytes at most), because memory is lost when the object sleeps; `Room` is rebuilt from storage on wake, and its socket list from `ctx.getWebSockets()` plus each attachment.
- **Storage (SQLite-backed class):** tables `kv` (snapshot, access list, name, the copy before the last Remove all), `log` (seq, time, ops; no author ids, DLA 9.5) and `used` (spent tickets until they expire). Every 100 changes the snapshot is rewritten and the log trimmed to its last 1,000 entries, so a wake reads at most a few kv rows + 100 log rows.
- **Messages** (each a JSON text frame, at most 65,536 characters):

| From the page | Answer |
|---|---|
| `{t: 'hello', v: 1, since?}` | `catchup` (the log since `since`; empty when up to date) when the log still covers it, else `snap` (the whole map). Both carry your `role`, the map's `name`, `who` (who's on: character ids and names), `here`, and `acl` for Admins and Managers. Version: the server accepts `v` = 1 now and the one before it later; anything else gets `old-version` and is closed. |
| `{t: 'ops', id, ops: [...]}` | `ack {id, seq, skipped}` to you; `ops {seq, ops}` to everyone. Up to 200 ops a message and 240 a minute per socket (`slow-down` past it; list changes and `here` count too). Viewers: `viewer`. A bad op refuses the whole message (`bad-op`). |
| `{t: 'acl', kind, id, role}` | Admins and Managers (section 5); at most 500 entries (`list-full`). Then every open socket's role is checked again: one that no longer passes gets `{t: 'err', e}` and is closed (4003); a changed role is told (`{t: 'role', role}`); Admins and Managers get the new list (`{t: 'acl', acl}`); the Directory is updated. |
| `{t: 'here', pilots: [{id, name, sys}]}` | Members and up (Viewers aren't tracked, as Wanderer): where that member's switched-on pilots are now, at most 50, map systems only. Kept with the socket (in its attachment) and **never stored**; everyone gets the merged `here` list; it goes when the socket closes. |
| `{t: 'restore'}` | Admins: the map as it was before the last Remove all; everyone gets the new `snap` (`restored: true`); the log is cleared. |

- **Ops** (per field, the server's order wins): `sys+ {id, f?}` (add a system, also brings back a removed one), `sys {id, f}` (`cls`, `statics`, `st`, `tag`, `notes`, `who`), `pos {id, at?, lock?}` (where a system sits, two whole numbers, and its lock), `sys- {id}` (and its connections, signatures, ends, place), `link+ {a, b, f?}`, `link {a, b, f}` (`type`, `sig`, `life`, `mass`, `size`, `dr`), `link- {a, b}`, `end {a, b, at, f}` (one end's `sig`, `type`, `gone`), `sig {sys, id, f}` (`sg`, `grp`, `nm`, `pct`), `sig- {sys, id}`, `clear` (Remove all, Admins). An empty string clears a field and the clear travels. Unknown fields are refused. Values are checked against the page's own lists (`WH_CLS_OPT`, `WH_ST`, `IT_WH_INFO_TXT`, the signature patterns, statics); a tag past `WH_TAG_MAX` 8, notes past 400 or who past 40 characters is refused, never cut; systems only in 30000000–31999999.
- **Caps:** 1,000 systems, 2,000 connections, 150 signature rows a system and 10,000 in all.
- **Removal records:** 72 hours; an edit to a removed item in that time is dropped; only `sys+` / `link+` brings it back.
- **The hourly re-check:** an alarm (`alarm()`) set when a socket joins and none is set, every 60 minutes: one ESI `POST /characters/affiliation/` for the connected characters; roles recomputed; sockets that no longer pass are closed with the reason; a changed role is told to that socket. Not set again while nobody is connected.
- **Unused maps are kept** (the owner, Q2: "Never"): no deletion alarm; a map goes only when an Admin deletes it.

## 4a. Your maps: the directory (Q4)

The owner, Q4: "couldn't we use a combo of a link and any access list they're on? if they log in with a character and it's on an access list, show the map as an option."
- **One more Durable Object, `Directory`** (one for the whole server, `idFromName('directory')`): a table `entry (kind, id, map, name)`: for every access-list entry that isn't Blocked, which map it lets in. A map's object replaces its rows after every list change and at creation, and drops them on delete.
- **`POST /maps/mine` `{ticket}`:** the maps whose entries match the ticket's character, corporation or alliance, `[{id, name}]`, at most 100. The map's own object still decides at join (Blocked wins there; the directory may list a map the pilot turns out to be blocked from, and the join says so).
- Links still work as before: an invite link opens the map directly.

## 5. Access lists (after EVE's own, plus Viewer)

- Entries `{kind: char | corp | alliance, id, role}`; roles Admin, Manager, Member, Viewer, Blocked (ESI ids; the page shows names).
- A matching **Blocked** entry wins over everything; otherwise the **highest** matching role (as Wanderer's `permissions.ex`).
- Corporations and alliances: Member, Viewer or Blocked only.
- **Admins:** everything (any entry, any role, Remove all, Restore, delete the map). **Managers:** add or change Member, Viewer and Blocked entries, never an Admin or Manager entry. **Members:** edit the chain, labels, notes and layout. **Viewers:** read only.
- At least one Admin character always (`last-admin`).
- What's sent: the list itself only to Admins and Managers.

## 6. Security and abuse

- Everything from a socket is untrusted: shape checks before roles, roles before applying; the page checks everything again (1b).
- The EVE token reaches the server once, at `/auth`, over HTTPS, and only its signature and claims are read; never stored, logged or forwarded.
- Tokens for the test login are refused by the live server and the other way round (`aud` = that environment's `CLIENT_ID`).
- Origin checked on every route; tickets short, single use for a socket or a delete; no ticket or token in any address. The Worker passes the checked ticket to the map's object in a header it sets itself (a Durable Object can't be reached from outside).
- **The daily quota** (100,000 requests a day on the free plan, Error 1027 past it): bad requests turned away in the Worker before a map's object. An attack can take shared maps offline until midnight UTC (the owner: "Acceptable; add the rate-limit rule later").
- **Logs:** Workers Logs off (`[observability] enabled = false`, for each environment); the code writes no log lines (a test reads the source for `console.`).
- **Secrets in Cloudflare only:** `TICKET_SECRET` and `CREATORS` (the owner: "Cloudflare secret (Recommended)"). Settings (already public in index.html): `CLIENT_ID`, `ORIGIN`.
- Never proxies zKillboard or any other ESI route; the one ESI call is affiliation.

## 7. CCP's Developer License Agreement (Project digest `claude/reference/dla-planning-notes.md`)

- **2.3(c)** (tracking with consent): 1a stores the chain, each system's status, tag, notes and "who's there", the layout and locks, and access lists. Notes may name other players (the owner: "Yes, allowed"). Pilots' positions (`here`) are never stored.
- **2.5** (reasonable use): one affiliation call per `/auth` and one an hour per connected map; nothing else from ESI.
- **4.4** (money): the free plan; nothing paid.
- **6.5–6.6 and 9.5** (deletion, privacy): everything a map holds is in its own object; `delete` removes it whole, and the directory's entries go with it; the log keeps no authors; a privacy line on the page comes with 1b.

## 8. Deploying (by hand: the owner's choice)

`server/README.md` has the steps: Wrangler installed in `server/` (`npm init -y`, `npm install --save-dev wrangler`), `npx wrangler login`, the two secrets per environment (`npx wrangler secret put <NAME> --env test`), `npx wrangler deploy --env test`; live the same with `--env live` after the merge. Durable Object bindings and `vars` are written for each environment; `migrations` are top-level only. The classes are declared with `[[migrations]] new_sqlite_classes`: Cloudflare supports it beside its newer `exports` form, a Worker uses one or the other, and a Worker on `exports` can't go back, while one on migrations can move to `exports` later without moving data. The README has the `exports` block in case Wrangler refuses migrations.

## 9. Checks (the build)

- `node --test "server/test/*.test.mjs"` (Node 22.5+; Node 22 doesn't run a folder given to `--test`), run by `run_checks.py` (fast step): 20 tests, cases 1–9, 4a and 8a, the Worker with fake Durable Objects, fake WebSockets and a stand-in for CCP's login and ESI.
- `node server/test/mutants.mjs` (fast step): 13 mutants, each caught: Blocked no longer wins; a field cleared with `''` not cleared; the `aud` check removed; a 401-character note accepted; a Viewer's `pos` accepted; the directory still listing a map after its entry was removed; the rate cap removed; ES256 accepted with an RSA key; a spent ticket forgotten after a sleep; another Origin let through; a socket's ticket not checked; pilots here written to storage; the list sent to a Viewer.
- `check_pii` (made-up ids only in tests: "Mk Pilot …", characters 9001+, corporations 98000001+); `run_checks.py --auto` (fast tier) and `--served` (the site's copy unchanged, `server/` not in it).

## 10. The owner's hand test

The page's Content-Security-Policy lets it connect only to ESI, EVE's login, R2Z2 and zKillboard, so the test Worker can't be reached from the page's own console: the token is copied from the page's tab and the steps run in a second tab on the same origin without that policy (the local server's folder listing, http://localhost:8000/server/). The full steps are in the pull request (#106 or the next number).

## 11. Info text, UI rules, page size

- Info text it touches: none (the page doesn't change in 1a). UI rules it touches: none (no UI).
- Page size: unchanged (724,607 bytes served at 52b5d2b); `publish.py` leaves `server/` out. Stored browser data: none.

## 12. Owner's questions: answered 2026-12-10

- **Q1 The login proof:** [stated] "Fine as planned (Recommended)": the page's own token, read once at `/auth`, never stored.
- **Q2 Unused maps:** [stated] "Never": kept until an Admin deletes the map.
- **Q3 Who may create maps:** [stated] "Characters you allow (Recommended)": `CREATORS`.
- **Q4 Finding a map:** [stated] "couldn't we use a combo of a link and any access list they're on? if they log in with a character and it's on an access list, show the map as an option.": the directory, section 4a.
- **Q5 More fields:** [stated] status and tag "Share them (Recommended)", notes and who's there "Share them (Recommended)", layout and locks "Share it (Recommended)": section 4's ops.

## 13. Build review, 2026-12-11 (build session, main 52b5d2b)

- **The hand test as written couldn't run:** the page's CSP `connect-src` blocks `fetch` and `WebSocket` to the test Worker from the page's console. Section 10. 1b adds the server's address to the CSP (as its plan says).
- **`CREATORS`:** [stated] "Cloudflare secret (Recommended)" (was a plain setting in `wrangler.toml`, which would put the owner's character id in the public repo).
- **Token signatures:** [stated] "Match the page: RS256 or ES256 (Recommended)" (was RS256 only).
- **The `sub` form:** the page accepts only `CHARACTER:EVE:<id>` and the owner's live logins pass it, so it is settled; the server still accepts both forms (harmless).
- **ESI's User-Agent:** the server sends the page's `ESI_UA` as `User-Agent` (CCP's best practices).
- **The prototype predates Q5:** `st`, `tag`, `notes`, `who`, `pos` and the Directory are new code, checked against the page's own `WH_ST`, `whTagClean` and `WH_TAG_MAX`.

## Built (2026-12-11, build session; where the build differs from the plan)

- **Hand test (the owner, 2026-12-11, test Worker):** deploy, steps 1-11 passed (the Viewer-delete half of step 10 not run by hand; the Node tests cover a Manager's refused delete); Workers Observability shows disabled; in game the roles confirmed. His first deploy also found: a new Cloudflare account needs its workers.dev subdomain first (opening Workers & Pages once makes it; Wrangler's error 10063), and Windows PowerShell refuses `npm` / `npx` by its script policy (`npm.cmd` / `npx.cmd`, now in `server/README.md`).

- **`pos` on the wire:** `{op: 'pos', id, at?, lock?}` with `at` and `lock` at the top level (plan 1b's check 2 sends `pos {at, lock}`), at least one of them, nothing else.
- **Tags, notes, who:** refused past their caps rather than cut (so nobody's words change behind their back); notes keep their line breaks; control characters out.
- **Single use:** where a ticket opens a socket or deletes a map, remembered in the object's storage (a `used` table), so a sleep can't forget it; `/maps` and `/maps/mine` may use a ticket more than once within its 120 s.
- **A refused socket** opens only to say why (`{t: 'err', e}`) and closes with 4003, so the page can show the reason; a ticket that fails the Worker's check gets a plain 401 before the map's object is asked. Close codes: 4000 bad message (`old-version`), 4003 refused or removed, 4004 deleted.
- **`catchup` and `snap`** also carry `here`, `name` and (for Admins and Managers) `acl`; `catchup` with nothing new is an empty list rather than a full snapshot.
- **Access lists** hold 500 entries at most (`list-full`); list changes count against the 240-a-minute cap.
- **CCP's keys** are read from the address CCP's metadata names, kept an hour, and read again once when a token names a key the copy lacks.
- **Wrangler:** `[[migrations]]` (not `exports`, the plan's review line): the one that can still move to `exports` later; the README has the `exports` block.
- **The Durable Object classes** are plain classes (no `cloudflare:workers` import), so Node's tests load `worker.mjs` as it is; Cloudflare's older examples used that shape, and the owner's test Worker runs them (if a later runtime refuses: `import {DurableObject} from 'cloudflare:workers'` and `extends DurableObject`).
- **The test step** is `node --test "server/test/*.test.mjs"` (Node 22 doesn't run a folder given to `--test`).
- **More mutants** than planned (13; section 9).

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| Durable Objects on the Workers free plan (SQLite storage); free per day 100,000 requests, 13,000 GB-s, 5 M rows read, 100,000 rows written, 5 GB stored; WebSocket connection = a request, incoming messages 20:1, outgoing free; each `setAlarm()` billed as a row written | Cloudflare's docs, https://developers.cloudflare.com/durable-objects/platform/pricing/ | 2026-12-10 | verified |
| Workers free plan: 100,000 requests a day per account, resets at midnight UTC, Error 1027; 10 ms CPU per HTTP request | Cloudflare's docs, https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-10 | verified |
| Hibernation API: `ctx.acceptWebSocket(ws)`, `webSocketMessage(ws, message)`, `webSocketClose(ws, code, reason, wasClean)`, `ctx.getWebSockets()`, `ws.serializeAttachment` / `deserializeAttachment` (16,384 bytes at most); the Worker passes the upgrade with `stub.fetch(request)`; the 101 answer `new Response(null, {status: 101, webSocket: client})` | Cloudflare's docs, https://developers.cloudflare.com/durable-objects/best-practices/websockets/ | 2026-12-10 | verified |
| SQL API: `ctx.storage.sql.exec(query, ...bindings)` → cursor (`toArray`); `ctx.storage.deleteAll()` removes the whole database (and the alarm with compatibility date 2026-02-24 or later); `setAlarm` / `getAlarm` / `deleteAlarm` | Cloudflare's docs, https://developers.cloudflare.com/durable-objects/api/sql-storage/ | 2026-12-10 | verified |
| The alarm handler is `alarm()`; one alarm per object; `setAlarm` while one is set replaces it; retried on a throw | Cloudflare's docs, https://developers.cloudflare.com/durable-objects/api/alarms/ | 2026-12-11 | verified |
| Environments: bindings and `vars` are not inherited and are written per environment; secrets per environment; `migrations` top-level only | Cloudflare's docs, https://developers.cloudflare.com/workers/wrangler/environments/ and https://developers.cloudflare.com/workers/wrangler/configuration/ | 2026-12-11 | verified |
| `[[migrations]] new_sqlite_classes` and `[exports.<Class>] type = "durable-object"`, `storage = "sqlite"` are both supported, one at a time; a Worker on `exports` can't go back; a Worker on migrations moves to `exports` without moving data | Cloudflare's docs, https://developers.cloudflare.com/durable-objects/reference/durable-objects-migrations/ | 2026-12-11 | verified |
| Which of the two the owner's Wrangler takes | The owner's first test deploy (Wrangler 4.173.1): `[[migrations]]` accepted, both Durable Objects bound | 2026-12-11 | verified (the owner's deploy) |
| Durable Object classes written as plain classes (no `extends DurableObject`) still get `fetch` and the WebSocket handlers | The owner's hand test on the test Worker (steps 3-10: sockets, messages, close, delete) | 2026-12-11 | verified (the owner's hand test); `alarm()` on a plain class is covered by the Node tests only, not yet seen on Cloudflare |
| Workers Logs off: `[observability] enabled = false` (per environment too) | Cloudflare's docs, https://developers.cloudflare.com/workers/observability/logs/workers-logs/ | 2026-12-11 | verified |
| The login, secret and deploy commands (`npx wrangler login`, `npx wrangler secret put <NAME> --env test`, `npx wrangler deploy --env test`) | Cloudflare's docs, https://developers.cloudflare.com/workers/wrangler/commands/, and the owner's first test deploy (a live answer he saw himself) | 2026-12-11 | verified (the owner's deploy) |
| `newUniqueId()` makes a random id; `idFromString` rebuilds one and throws on an invalid string | Cloudflare's docs, https://developers.cloudflare.com/durable-objects/api/namespace/ | 2026-12-11 | verified |
| EVE SSO tokens: checked with CCP's keys from the `jwks_uri` in its metadata; `iss` `https://login.eveonline.com` (or `login.eveonline.com`); `aud` holds the client ID and "EVE Online"; `exp`; no corporation or alliance in the token | CCP's docs, https://developers.eveonline.com/docs/services/sso/ | 2026-12-10 | verified |
| Signatures RS256 (RSA) or ES256 (P-256), as the page checks them; `sub` `CHARACTER:EVE:<id>` | The page's own code, file `index.html` `ssoVerify` (~25669-25697), and the owner's live logins passing it (hand tests since 2026-11-08) | 2026-12-11 | verified (project) |
| ESI `POST /characters/affiliation/` (public, no token) gives corporation and alliance; the address `https://esi.evetech.net/latest/characters/affiliation/?datasource=tranquility` | The page's own code, file `index.html` ~24601 | 2026-12-11 | verified (project) |
| ESI asks every request to name the application (`User-Agent`, or `X-User-Agent` from a browser) | CCP's docs, https://developers.eveonline.com/docs/services/esi/best-practices/ | 2026-12-11 | verified |
| ESI's cache time and rate limit for the affiliation route; whether Cloudflare's outgoing addresses share ESI's per-address limits with other sites | Not checked | 2026-12-10 | UNVERIFIED: the owner's Cloudflare logs after a week of use |
| The login check's CPU time on Cloudflare | The owner's test Worker's metrics after the hand test: median CPU 3.02 ms, 27 requests, 0 errors (10 ms limit) | 2026-12-11 | verified (the owner's dashboard) |
| EVE's in-game access lists: the roles Admin, Manager, Member, Blocked | Secondary: EVE University wiki, https://wiki.eveuniversity.org/Access_List, and the owner's own Access Lists window in game ("confirmed", 2026-12-11) | 2026-12-11 | verified (the owner, in game) |
| Only characters can be Admin or Manager; Managers can't change Admins or Managers; a blocked character stays out inside an allowed corporation | Secondary: EVE University wiki, https://wiki.eveuniversity.org/Structure_permissions and https://wiki.eveuniversity.org/Access_List | 2026-12-10 | UNVERIFIED: the owner's own Access Lists window in game (hand test step 12) |
| Wanderer combines matching roles (highest) and a Blocked entry denies | Wanderer's own source, https://github.com/wanderer-industries/wanderer `lib/wanderer_app/permissions.ex` 41–60, commit 9e36a42 (not a secondary source: Wanderer's own repository) | 2026-12-10 | verified (what Wanderer does) |
| DLA 2.3(c), 2.5, 4.4, 6.5–6.6, 9.5 | CCP's agreement via the Project digest `claude/reference/dla-planning-notes.md`; live text https://developers.eveonline.com/license-agreement (copy dated 2026-10-26 by the fetch tool) | 2026-12-10 | verified (that copy) |
| `publish.py` serves every file git tracks except dotfiles, `.github/` and `NOT_SERVED` | The repo's own `tools/publish.py` (`tracked()`, `NOT_SERVED`) | 2026-12-11 | verified (project) |
