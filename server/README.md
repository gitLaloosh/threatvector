# Threat Vector shared maps server

The server behind shared wormhole maps (build queue 089, delivery 1a; the plan is `roadmap/shared-maps-1a-plan.md`). A Cloudflare Worker with
one Durable Object per map (`MapRoom`) and one `Directory`, on Cloudflare's free plan. The site doesn't use it until delivery 1b (090) puts
its address in the page. It is deployed by hand (the owner's choice), never by a GitHub workflow, and it isn't part of the served site
(`tools/publish.py` leaves `server/` out).

## What it does

| Route | Who | What |
|---|---|---|
| `POST /auth` `{tokens}` (or `{token}`) | anyone logged in with EVE | Checks each of the page's EVE access tokens, up to 20, the selected character's first (CCP's keys, RS256 or ES256, issuer, audience, expiry), looks up the characters' corporations and alliances (one call to ESI's public affiliation lookup), answers `{ticket, char, name, corp, alliance, exp, own, bad, creator, admin}`: `own` the ids it proved, `bad` the places of tokens that failed (the selected one failing refuses the whole call). The tokens are never stored or logged. |
| `POST /maps` `{ticket, name}` | characters in `CREATORS` | Makes a map; the ticket's first character in `CREATORS` is its first Admin. Answers `{id}`, or 403 `map-cap` (that character is an Admin of `MAPS_PER_CHAR` maps already) or `server-full` (`MAPS_MAX` maps on the server), with the number as `max`. |
| `POST /admin` `{ticket, days}` | characters in `ADMINS` | What the usage page shows (below): the counts right now, and the account's use of the free plan for 7 or 30 days. |
| `POST /maps/mine` `{ticket}` | anyone with a ticket | The maps any of the ticket's characters, or their corporations or alliances, is listed on: `[{id, name}]`. |
| `GET /maps/<id>/ws` | anyone the map's list lets in | The live map (WebSocket, subprotocols `tv1` and `tk.<ticket>`). |
| `POST /maps/<id>/delete` `{ticket}` | the map's Admins | Deletes the map, its list and its log (any of the ticket's characters an Admin). |

- **Tickets:** signed by the server (`TICKET_SECRET`), good for 120 seconds; opening a socket or deleting a map uses one up. Since build
  queue 107 a ticket carries every character its `/auth` proved (`own`).
- **Several characters per socket** (107; `roadmap/characters-d4a-plan.md`): a socket's `hello` (wire version 3) says which of its proven
  characters go on the map (`share`); each one that is listed and not Blocked shows in `who` with its own role, and pilots here are taken only
  from those that are Members or more, under the name they were proven with. Sharing none shows the first, as before. `who` and pilots here
  are sent in id order; pilots here go to everyone at most every 5 seconds (the map's alarm, which also runs the hourly re-check). A page on
  wire version 2 gets exactly the messages it got before; version 1 is refused.
- **Access lists:** as in game, plus Viewer: Blocked wins, otherwise the highest matching role; corporations and alliances are Member, Viewer or
  Blocked only; a map always keeps an Admin character.
- **What a map keeps:** systems, connections, each end's ID, signatures, each system's status, tag, notes and "who's there", the layout and
  locks, and the access list, until an Admin deletes it. Where pilots are right now passes through and is never stored.
- **Counts** (build queue 096; `roadmap/admin-dash-plan.md`): each open map tells the Directory how many connections and characters it has, as
  numbers, never who: when they change, and once an hour. A map not heard from for 75 minutes is left out (a restart can close its
  connections without telling it).
- **Origin:** only this environment's own page (`ORIGIN`) is answered; any other origin, or none, gets 403.
- **Logs:** Workers Logs are off (`[observability] enabled = false`), and the code writes no log lines.

## Settings

| Name | Kind | Test | Live |
|---|---|---|---|
| `ORIGIN` | in `wrangler.toml` | `http://localhost:8000` | `https://threatvector.space` |
| `CLIENT_ID` | in `wrangler.toml` | the localhost EVE app's ID | the live EVE app's ID |
| `TICKET_SECRET` | secret | a long random string | a different long random string |
| `CREATORS` | secret | your character id(s), comma-separated | the same |
| `ADMINS` | secret | the character id(s) that may open the usage page | the same |
| `CF_API_TOKEN` | secret | a token that can only read this account's analytics | the same |
| `CF_ACCOUNT_ID` | secret | the Cloudflare account's id, 32 letters and digits | the same |
| `MAPS_PER_CHAR` | optional, in `wrangler.toml` | 20 when left out: the most maps one character may be an Admin of when it makes one | the same |
| `MAPS_MAX` | optional, in `wrangler.toml` | 500 when left out: the most maps on the server | the same |

`CREATORS` and `ADMINS` are secrets so no character id is written into this public repo.

## The usage page

`admin.html` beside the site's page (https://threatvector.space/admin.html; http://localhost:8000/admin.html for the test server), for the
characters in `ADMINS`; the bar-chart icon in the Wormholes tab's Maps opens it. It needs Threat Vector open and logged in with EVE in another tab
of the same browser. Without the two `CF_` secrets it still shows the counts.

**The analytics token** (once; the same one for both servers):
1. Cloudflare dashboard › your profile (top right) › API Tokens › Create Token › Create Custom Token › Get started.
2. Name: anything, for example `Threat Vector usage`. Permissions: **Account** · **Account Analytics** · **Read**, nothing else. Account
   Resources: Include · your account.
3. Continue to summary › Create Token, then copy it: Cloudflare shows it only once. If it ever leaks, delete it on the same page; it can show
   usage numbers and nothing more.

**The account id:** dashboard › Workers & Pages; "Account ID" on the right (or the 32 letters and digits after `dash.cloudflare.com/` in the address).

**Set them**, from this folder (`npx.cmd` in Windows; each asks for the value; the same three with `--env live` for the live server):
```
npx.cmd wrangler secret put ADMINS --env test
npx.cmd wrangler secret put CF_API_TOKEN --env test
npx.cmd wrangler secret put CF_ACCOUNT_ID --env test
```

## Deploying

You need Node.js and a Cloudflare account. From this folder (`server/`), in a terminal.

On Windows PowerShell, `npm` and `npx` may stop with "running scripts is disabled on this system" (PowerShell's script policy refuses
`npm.ps1`). Type `npm.cmd` and `npx.cmd` instead (for example `npx.cmd wrangler deploy --env test`): they do the same thing without that
policy. Command Prompt (cmd.exe) doesn't have the problem.

1. **Install Wrangler in this folder** (once): `npm init -y`, then `npm install --save-dev wrangler`. That makes a `package.json` and
   `node_modules/` here (the first command keeps npm from using a `package.json` in a folder above). Neither is committed (`.gitignore`);
   `npx wrangler …` below runs that copy.
2. **Log in** (once): `npx wrangler login`. A browser page asks you to allow Wrangler on your Cloudflare account.
3. **Set the secrets for the test environment** (once; each asks you to type the value):
   ```
   npx wrangler secret put TICKET_SECRET --env test
   npx wrangler secret put CREATORS --env test
   ```
   For `TICKET_SECRET`, any long random string; one way to make one:
   `node -e "console.log(crypto.randomBytes(32).toString('base64url'))"`. For `CREATORS`, your character id(s), like `2112345678` or `2112345678,2119876543`.
   If `secret put` says the Worker doesn't exist yet, run step 4 first, then come back to this step.
4. **Deploy the test environment:** `npx wrangler deploy --env test`. It prints the address, `https://threatvector-maps-test.<your-subdomain>.workers.dev`.
   On a new Cloudflare account it may stop with "You need a workers.dev subdomain" (code 10063): open the dashboard's Workers & Pages
   page once (under Compute), which makes the subdomain, then deploy again.
5. **Try it** with the hand test in the pull request.
6. **Live**, after the hand test passes and the pull request is merged: the same steps with `--env live` (its own `TICKET_SECRET`, never
   the test one), then `npx wrangler deploy --env live`. Delivery 1b puts the live address in the page.

Always deploy with `--env test` or `--env live`: the top level of `wrangler.toml` has no bindings of its own.

### If the deploy refuses the Durable Object setup

`wrangler.toml` makes the two classes with `[[migrations]]` / `new_sqlite_classes`. Cloudflare's newer pages show an `exports` form instead;
both are supported, but a Worker uses one or the other, and once deployed with `exports` it can't go back. If Wrangler refuses `migrations`,
replace the `[[migrations]]` block with:

```toml
[exports.MapRoom]
type = "durable-object"
storage = "sqlite"

[exports.Directory]
type = "durable-object"
storage = "sqlite"
```

## Checks

From the repo root: `node --test "server/test/*.test.mjs"` (Node 22.5 or later, for `node:sqlite`) and `node server/test/mutants.mjs`;
`tools/run_checks.py` runs both as fast steps. The tests use made-up characters, keys made per run, and stand-ins for Cloudflare, CCP's
login and ESI; nothing calls a live service.

## Files

- `worker.mjs`: the routes, CORS, the ticket, the `MapRoom` and `Directory` classes (thin shells around `core/`).
- `core/rules.mjs` (each field's check and the caps), `core/map.mjs` (a map's state and its changes), `core/acl.mjs` (roles),
  `core/auth.mjs` (the EVE token check and the ticket), `core/room.mjs` (one map's sockets and messages), `core/directory.mjs` (your maps, the counts, the caps), `core/usage.mjs` (the free
  plan's use, from Cloudflare's GraphQL Analytics).
- `test/`: the tests, their helpers and the mutants.
