# Threat Vector hand test helpers

Tools for testing a release on your own machine before you merge it. They live in the repo, so every clone has them, and they are never
served on threatvector.space (`tools/publish.py` leaves `tools/handtest/` out).

| File | What it does |
|---|---|
| `handtest.cmd` | Sets up a release for testing with one command: switches to its branch, redeploys the test Worker when the branch changed the server, starts the page on http://localhost:8000 and opens Chrome. |
| `handtest.html` | The server hand test as buttons: Auth, New map, Connect, edits, roles, My maps, Delete. Uses your EVE login from the same tab, so there's nothing to copy and paste. |
| `README.md` | This file. |

## One-time setup

You need Git, Python, Node.js and Chrome (all already installed if you've tested a release before).

1. **Wrangler (Cloudflare's tool) in `server\`.** In Command Prompt, from your clone's folder:
   ```
   cd server
   npm init -y
   npm install --save-dev wrangler
   npx wrangler login
   cd ..
   ```
   `npm` may warn that esbuild and workerd have install scripts not yet allowed; deploys work without them.
2. **The test Worker's secrets** (once; Wrangler asks you to type each value; the usage page's three more are in `server/README.md`):
   ```
   cd server
   npx wrangler secret put TICKET_SECRET --env test
   npx wrangler secret put CREATORS --env test
   cd ..
   ```
   `TICKET_SECRET`: any long random string (`node -e "console.log(crypto.randomBytes(32).toString('base64url'))"` makes one).
   `CREATORS`: the character id(s) allowed to make maps, comma-separated. Your id is the number in your character's zKillboard address
   (`zkillboard.com/character/<id>/`). Running `secret put` again replaces a value.
3. **A brand-new Cloudflare account** needs its workers.dev address before the first deploy: open the dashboard's Workers & Pages page
   once (under Compute). Without it the deploy stops with "You need a workers.dev subdomain" (code 10063).

Done on 2026-12-11 for the test Worker and the live Worker (the live one has its own `TICKET_SECRET`, set with `--env live`).

## Testing a release

In Command Prompt, in your clone's folder (in PowerShell put `.\` in front: `.\tools\handtest\handtest.cmd`):

```
tools\handtest\handtest.cmd 090-shared-maps-page
```

Use the branch name from the build session's hand test. The script:

1. copies itself to your `%TEMP%` folder and runs that copy (Command Prompt reads a batch file while it runs, and switching branches can
   rewrite this one under it);
2. stops if you have uncommitted changes (it lists them: commit or stash them first);
3. fetches, switches to the branch and pulls;
4. redeploys the test Worker if the branch changed `server\` (add `deploy` at the end to redeploy anyway:
   `tools\handtest\handtest.cmd 090-shared-maps-page deploy`);
5. starts the page's server on http://localhost:8000 in its own window (or reuses one that's already running, which then serves the
   new branch's files);
6. opens http://localhost:8000 in Chrome.

Then follow the hand test the build session gave you. When you're done:

```
tools\handtest\handtest.cmd main
```

switches back to `main` and pulls. Close the page server's window (or press Ctrl+C in it) to stop it.

To try the page as it is on `main` (what is merged), without testing a branch:

```
tools\handtest\handtest.cmd main start
```

switches to `main`, pulls, starts the page's server and opens http://localhost:8000. It never deploys the test Worker.

If the script can't run, the same steps by hand (in your clone's folder): `git status` (nothing changed), `git fetch origin`,
`git switch <branch>`, `git pull`, then `python -m http.server 8000` (on Windows `py -m http.server 8000` if `python` isn't found) and open
http://localhost:8000/. Afterwards: `git switch main` and `git pull`.

## The server hand test page

For releases that change the server:

1. Open http://localhost:8000 and log in with EVE on the profile's EVE tab.
2. In that same tab, go to http://localhost:8000/tools/handtest/handtest.html. The "Login" line should say ready. If it says the tab isn't
   logged in, go back to http://localhost:8000 in this tab, log in, and return.
3. The test Worker's address (`https://threatvector-maps-test.threatvector.workers.dev`) is filled in. To use another one, type it and
   press Save; it's remembered.
4. Press the buttons in order. The numbers match the hand test's steps. Newest lines show at the top of the log.

| Button | What to expect |
|---|---|
| 1 · Auth | `auth 200` with the six fields and `creator: true`; your character id goes on the clipboard |
| 2 · New map | `new map 200` and a 64-character id in the map id box |
| 3 · Connect | `socket open`, then a `snap` with your role |
| 4 · Add a system | an `ack`, then the same change as `ops` |
| 5 · Status, tag, note, place | an `ack` |
| 5 · Too-long tag | `err bad-op` |
| 6 · Set role | an `acl` line with the list (paste the other character's id in the box first) |
| 7 · Reuse a ticket | one of the two sockets answers `ticket-used` |
| 8 · My maps | the maps your character, corporation or alliance is listed on |
| 9 · Server counts | `server counts 200` with the counts, and today's usage or why it's missing; `403 not-an-admin` unless one of your characters is in `ADMINS` |
| 10 · Delete the map | asks first; `200`, sockets close with 4004 `deleted` (Admins only; others get 403) |

**A second character** (an alt): use another Chrome profile (profile icon, top right, then Add). Log in as the alt at
http://localhost:8000, open the same helper page in that tab, and paste the same map id. Its Auth button copies the alt's character id,
ready for Set role in your main character's tab.

Anything the buttons don't cover can be done from the helper page's console (F12), for example
`await tv.post('/maps/mine', {ticket: await tv.ticket()})` or `tv.send({t: 'hello', v: 1})`.

**Keeping it in step:** a pull request that changes the server's wire messages (`server/core/room.mjs`, `server/worker.mjs`) updates
this page in the same pull request (CLAUDE.md, delivery step 5).

## When something goes wrong

| What you see | What it means |
|---|---|
| `npm.ps1 cannot be loaded because running scripts is disabled` | PowerShell's script policy. Use Command Prompt, or type `npm.cmd` / `npx.cmd`. |
| "You have uncommitted changes" | Something in your clone is edited. `git status` shows what; commit, stash, or undo it. |
| "Wrangler isn't installed in server\ yet" | Do step 1 of the one-time setup. |
| "index.html isn't two folders up" | The script was moved or copied out of `tools\handtest\`. Run it from your clone. |
| A deploy error naming esbuild or workerd | Allow their install scripts: `npm install-scripts approve esbuild`, `npm install-scripts approve workerd`, `npm rebuild esbuild workerd` (in `server\`), then deploy again. |
| `auth 401` with `expired` | The EVE login in this tab ran out. Reload http://localhost:8000 in this tab (it renews), or log in again, then come back. |
| `err not-on-list`, closed 4003 | That character isn't on the map's access list yet. |
| `err bad-ticket` / `401` | The ticket was missing or more than 2 minutes old; the buttons always fetch a fresh one. |
| The socket closes right away with 1006 | Usually a wrong Worker address, or the test Worker isn't deployed. Check the address and the dashboard. |
| `403` with a CORS error | The request didn't come from http://localhost:8000. Open the helper page from localhost, not from a file. |

## Keep private

- The Workers' addresses use the account's neutral `threatvector` subdomain (renamed 2026-12-11), so they may appear in the repo and in
  pull requests. If the account's subdomain ever changes, check the new one says nothing personal before it goes anywhere public.
- Never share a screenshot that shows a whole EVE token (a long `eyJ…` string). Tickets expire in 2 minutes, but tokens last about 20.
- When reporting a hand test, pass/fail, status codes and the short `t` / `e` words are enough.
