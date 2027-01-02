# Notes for AI assistants working on this repo

**Nothing personal goes in this repository (LESSON #90), private or not:** it was public until build queue 126 (it goes private once the site
has moved to Cloudflare), copies of that time stay, and part of it is published on every delivery (step 8). No real names (the
owner's, his characters', other players', corporations' or alliances' from his screenshots, logs
or pastes), no paths from his computer (`C:\Users\<name>\...`), no e-mail addresses, no keys or
tokens, no screenshots and no raw intel (chat lines, D-Scan or Local pastes). Refer to him as "the
owner". Test data is made up; real pastes and logs are read for their format only. A mockup shows
the real page with made-up data, and every picture embedded in a page is looked at and listed in
`tools/pii_reviewed_images.json`. `python3 -I tools/check_pii.py` refuses all of it (a chain step
and a git pre-commit hook: `git config core.hooksPath tools/git-hooks`); personal names it looks for
are in the git-ignored `tools/pii_terms.local.txt` on the owner's computer.
A build session's clone lacks it: copy it in from the Project first (build queue README, "The personal-data check's names list").

**The served copy** (build queue 027; Project doc roadmap/page-publish-plan.md): threatvector.space serves what
`tools/publish.py` makes from `main` on every merge: only the files and folders in its `SERVED` (build queue 126; before it everything but four
folders, plans and history notes too). A new picture in `img/` or file in `data/` needs no line there; a new page does, and a missing address shows
`404.html`. Cloudflare Pages builds it from this repository with `tools/site_build.sh`; until the owner has moved the domain there,
`.github/workflows/pages.yml` does the same for GitHub Pages. index.html is served
without comments (the script through `tools/publish/strip_js.js`: acorn, a copy kept in `tools/publish/`, checked against npm in
the workflow; CSS and HTML comments by a small scanner; the CSP hash rewritten). The repo keeps the commented source; nothing in
`_site` is edited by hand. Error reports quote codes, not line numbers, so the two copies needn't line up.
Since v2026.12.17.1 (build queue 114, roadmap/page-shrink-plan.md) the script's local names are shortened there too (`tools/publish/short_names.js`,
proved the same program name for name on every publish), the spaces nobody needs inside functions go, and the constants in `SOURCE_ONLY`
(`ERROR_CODES`) are left out. So:
- **Top-level names stay.** A name a page check, a console line or a tool needs must be top-level; one inside a function has another name on the site.
- **No code may read a function's own name or text** (a local function's `.name`, `toString`, a function in a template): refused at publish.
- **The switch:** if the live page ever misbehaves, set `SHORTEN = False` in `tools/publish.py` and merge; the ceiling (step 6) then only warns.
- **Nothing is left over:** `tools/check_unused.py` (a fast lint) fails on a top-level name the page never reaches or a CSS class named nowhere. Take
  it out; its lists are only for what a tool or a check reads, or a class name put together in code.
- **Nothing is misspelt:** `tools/check_undeclared.py` (a fast lint, build queue 128) fails on a name nothing declares, `typeof` included. A new thing the
  page takes from the browser goes on its list, on purpose; one no longer used comes off.
- **Mutants on the served copy:** `run_checks.py --served` skips and counts a check's mutant whose line isn't in the shortened script; every
  other failure counts. `SOURCE_ONLY` there names the page checks that can't run on it.
No served page other than index.html may run script (build queue 097, bug 4; the owner: "Stop publishing it + check (Recommended)"):
it would run on the same site as the saved EVE logins. `publish.py` refuses to publish one with a `<script>`, an `on…=` attribute or a
`javascript:` address (read as HTML tags, not words; its `--self-test` holds it); a page that must run script decides its rule in its own build.
One does (build queue 096; the owner, 2026-12-17: "yes"): `admin.html`, the map server's usage page, for the server's admins, never loaded by users. It is
served only while `publish.py`'s `admin_problems` finds nothing: one inline script named by hash in exactly `csp_hash.EXPECTED_ADMIN`, and a script that
never names the browser's saved data or turns text into HTML or code. After any edit: `python3 -I tools/csp_hash.py --write admin.html`.

**Never get the user's address blocked (LESSON #93).** zKillboard blocks an address that asks too fast
(its live feed: over 15 requests a second; a block of no set length). Every request to zKillboard goes through one
of two gates: `zkbFetch` (the API: starts 1 s apart, at most 3 in the air since v2026.11.06.4; a list zKillboard couldn't finish
is slow (ZKB-06), not down: asked once more 30 s later, `dscanZkbSlow`, LESSON #140; a lookup that is an extra fails alone,
`o.alone`, build queue 079, LESSON #189: zKillboard's stats, asked at `…/kills/` since the redirect reaches the browser without the
permission header; its unreadable answer, timeout or 5xx is its own ZKB-05, only a refusal pauses the page) or `itR2Fetch` (the live feed, v2026.10.30.3: its
`itKillTurn` gate, at most 5 a second by the clock, waits timed in a worker; a stop for an hour at the first 429, kept in
localStorage for every copy of the page; a tripwire; LESSON #106; since v2026.12.17.2, build queue 101, also at most 8 "not found" or failed
reads in any minute, `itR2MissWait`, and `sequence.json` never twice in a minute, `itR2SeqWait`, both page-wide). zKillboard publishes no
numbers for those two since 2026-12-14 and its blocks have no set length: never quote one to users. zKillboard's developer has said the limit will be cut
further if abuse continues, so stay at a third of it. The API's pause after a failure is kept in localStorage (`dscanZkbPause`,
v2026.10.31.2) so a reload waits it out too, and every Retry after a zKillboard failure is `zkbRetryHtml` (a countdown while paused). Test against a stand-in, never by provoking the real service. Never pace requests with a batch of timers:
a hidden tab fires them together. Every `fetch()` is listed in `tools/check_request_gates.py` (a chain
step); `tools/page_checks/request_gates_check.py` tests both gates with the timers bunched. Probing a
live service from the owner's machine counts against his address too.

Threat Vector (called D-Scan Analyzer until v2026.10.14.60, then EVE Threat Assessment (ETA) until v2026.11.06.2) is a
single-file tool (`index.html`) that estimates EVE Online ship stats from killmails and EFT fits. It is published at
https://threatvector.space (from `main`, "The served copy" above) from the repository
`gitLaloosh/threatvector` (renamed from `dscan-tool`). The saved-data names keep the old ones on purpose (localStorage
`dscan…`, IndexedDB `dscan-tool-cache`, `eta-intel`, `dscan-intel-sounds`), as do `dscan-tool-history/` and the extension's
`eta-*` menu IDs: users never see them, and renaming them would lose what's saved. The footer's source link, to the public copy of the source (`gitLaloosh/threatvector-source`, step 8), is the one place the account name is
written into the page (the owner, 2026-11-04: "Write the repo link in"). Its calculations must match **pyfa**
exactly, using primary sources only: pyfa's source code and CCP's SDE / live ESI.

Before any calculation work, check that pyfa hasn't moved:
`PYFA_SRC=/path/to/Pyfa python3 -I tools/pyfa_update_check.py` (add `--run` for
the full verification chain). See `PYFA_CORE.md`.

**The rule (`PYFA_CORE.md`):** code fenced `PYFA CORE BEGIN/END` in `index.html`
replicates pyfa and is fingerprint-locked (`tools/pyfa_core_manifest.json`). The
tool may change what goes INTO the pyfa calculation (module states, assumed
charges, drones) or how results are SHOWN, never how the calculation works.
Change a core section only to match pyfa, then re-verify and run
`node tools/check_pyfa_core.mjs --update`. Every deliberate difference from pyfa
is listed in `DEVIATIONS.md`; an unlisted difference is a bug.

**After an EVE patch** (v2026.11.04.3, build queue 008, Project doc roadmap/game-data-update-plan.md; the runbook is
roadmap/expansion-update-runbook.md): the page drops the item data kept in the browser when EVE's server version changes
(`gdVersionCheck`: ESI /status/ once per load, the first lookup waits 3 s at most, only the `types` / `groups` stores; "Item
data refreshing"). `tools/sde_change_report.py` lists what changed in CCP's data since the manifest's `pyfa.clientBuild`
and writes `GAME_DATA_PENDING`, the items changed and not yet checked against pyfa; fits and hulls using one say "Changed in
EVE's update:" (`gdNoteHtml`, `gdHullMarkHtml`, `gdHullNoteHtml`; never on Intel or page-wide). The pyfa update empties the
list (PYFA_CORE.md); `tools/check_game_data_pending.py` keeps it in the tools' form. `game_data_check.py`.

Before changing any calculation:

1. Read `LESSONS_LEARNED.md`, the catalog of mistakes already made here:
   its Index first (one line per entry, grouped by task), then the entries
   that apply. Follow its checklist **in order**: it's the definition of
   done, and the expected values are derived before any code is written.
   For page, Intel or process work, the matching Index groups are enough.
2. Use `tools/` (see `tools/README.md`):
   - `tools/pyfa_effects.py` runs pyfa's real effect handlers so you find all
     of them. Don't grep or regex `effects.py`.
   - `tools/independent_checks/` derives expected values without the tool's
     own tables. `tools/pyfa_fit_oracle.py` runs pyfa's handlers on a whole
     fit (hull, modules, charges, skills, mode) and is the reference for
     resistances; reuse it for any stat it covers.
   - `tools/engine_map.py` shows where a name in `estimateHpAndDps` is declared, changed and read, and what a range of its lines takes in and
     hands on.
3. Run `node regression_suite/run_regression.mjs index.html`. It must print
   ALL PASS. Add a constructed golden fit for every new mechanism.
4. Bump the version tag in `header.hero`: `vYYYY.MM.DD.N` is the delivery's own date (UTC)
   and its number that day, from 1 (`v2026.10.29.1`, then `.2`; the next day `.1`). Up to
   `v2026.10.14.104` the date never changed and N counted every delivery; users read that as an
   old build. Add a dated note to `dscan-tool-history/`.
   Exception: the pull requests `.github/workflows/jump-table.yml` opens (the stargate table, `INTEL_JUMPS`,
   when an EVE build changed a gate; `tools/jump_table_update.py`) change only that table and no version.
   The same for its "Game data" pull requests (v2026.11.04.3, `tools/sde_change_report.py`): they change only
   `GAME_DATA_PENDING`; and its "Wormhole statics" ones (build queue 061, `tools/gen_wh_statics.py`): they change only `INTEL_WH_STC` and
   (build queue 083) `IT_WH_FROM`.
   After the owner merges one, work from the merged copy (he runs `git pull`).
5. Deliver on a branch, through a pull request the owner merges (the owner, 2026-11-03: "one builder with access to
   branch. the rest can read for planning purposes."; the build queue README's "Repo access: one builder, on branches").
   - Only the one build session with write access pushes. Research and planning sessions only read the repository.
   - Never push to `main` and never force-push: a push to `main` publishes the site. `main`'s ruleset (a pull request, no force push or
     deletion, squash merges) isn't enforced once the repository is private on GitHub's free plan, so `tools/git-hooks/pre-push` refuses it
     (`git config core.hooksPath tools/git-hooks`, once per clone). One branch per queue item, named after it (`011-list-caps`), started from `main`
     after the previous pull request is merged (index.html is one file: parallel branches would conflict).
   - Commit and run the checks on the branch, then open a pull request into `main`. Its title is the Summary line: under
     72 characters, starting with the version (or "page unchanged" for tools and docs only). Its body is the
     Description's short bullets and the page-size line (step 6). No names, paths or intel channel names.
   - At the top of the body: any change under `.github/workflows/`, and any change to what the page keeps in users'
     browsers (localStorage keys, IndexedDB stores). Such a change must be safe both ways (the 012 review, 2026-11-04):
     the new page still reads what the older page wrote (upgrading is safe), and the older page still reads what the new
     page writes (reverting is safe; keep an existing key's form and put new data under a new key). Say both in the body.
   - The owner reads the diff and merges; the site is published only after his merge. The reply links the pull request.
   - The owner's hand test (in the reply and the pull request) starts with `tools\handtest\handtest.cmd <branch>` and ends with
     `tools\handtest\handtest.cmd main` (`tools/handtest/README.md`: it switches branch, redeploys the test Worker when `server/`
     changed, starts the page on localhost:8000); the manual commands follow beneath as a fallback. A change to the server's wire
     messages (`server/core/room.mjs`, `server/worker.mjs`) updates the server hand test page, `tools/handtest/handtest.html`, in the
     same pull request.
   - A session without write access delivers as before: the files into the owner's folder, and a commit message in the
     reply (Summary + Description as above) for him to commit himself (the owner, 2026-10-30).
   After the last edit to index.html: `python3 -I tools/csp_hash.py --write` (v2026.11.07.3; the CSP names the script by hash).
6. Report both of index.html's gzipped sizes in every delivery: the source's (`gzip -9 -c index.html | wc -c`) and the
   served copy's (`tools/publish.py --size` prints both, without copying the site). The 800 KB ceiling (800,000 bytes) applies to the served copy since
   build queue 027 (the owner, 2026-11-08: "confirmed"; first "At 800 KB", 2026-11-03): past it, stop and ask the owner
   before delivering. The source's size has no ceiling.
   Before the pull request: `python3 -I tools/run_checks.py --served` (the served copy through SERVED_CHECKS; `--all`, every page check, is hours and
   saved like any run).
7. Info text (build queue 036; the build queue README's "Info text stays true", the owner 2026-11-11: "we should implement a step in the
   delivery process that addresses whether changes will affect the accuracy of info text"): search `CARD_INFO` and `IT_EX_NOTES` for the
   words, labels and numbers your diff changes, and fix any line it makes wrong in the same pull request, by the panels' rules
   (`check_subtext.py`: the length cap; the test in the Project doc roadmap/info-panels-review.md: the open part says what the card shows
   and what to do with it, how it's built goes to METHODOLOGY.md). The pull request says `Info text: checked; changed: <keys>` or
   `Info text: checked; none`. Never the header's Lookup budgets gauge; the Intel example's tutorial text only to fix a wrong line.

8. The public copy of the source (build queue 126, roadmap/public-repo-plan.md): after the merge, from `main` with the names list in place,
   `python3 -I tools/export_public.py --into <a clone of gitLaloosh/threatvector-source>`, look at `git show --stat` there, then
   `git push origin HEAD:main`: the one repository a build session pushes to `main` of. Its commit says the version and nothing else. `PUBLIC` in
   that tool is the one list of what is public: a new file the page, a generator or the server needs goes on it; plans, lessons, tests and
   checks never do. **His words are never quoted in a public file** (the owner, 2026-12-28: "let's strip the
   quotes"): in index.html, `server/`, a generator or DEVIATIONS.md say what was decided ("the owner: only the timer while it runs"), and keep the quote
   for the history note, the plan or a lesson, which stay private. "The owner" itself is fine there. The export refuses a quote (`HIS_WORDS`).

**Error messages carry codes** (`ERRORS.md`). Every error the page writes ends
with a code such as `(ZKB-01)`, defined once in `ERROR_CODES` in `index.html`
(what triggers it, what to check, why it exists, the build and history doc).
A new error message gets a new code there (never reuse or renumber one; retire
it instead), shown with `withCode()` / `codedError()`. Then run
`python3 -I tools/gen_errors_md.py --write`. Owner reports quote the code: look it up in
`ERRORS.md` first.

**Outside text in HTML** (v2026.11.07.2, build queue 021; LESSON #144): text from outside the page (fit names, pilot, corporation
and alliance names, intel lines, pastes, links) goes into HTML only through `escapeHtml`, which escapes `& < > " '`; an attribute is
always double-quoted (`title="${escapeHtml(x)}"`). Escape once: never escape text that is already HTML. `html_escape_check.py`
feeds a harmless marker through every route and fails on anything out of place or escaped twice. Since v2026.11.07.3 (build
queue 023) `tools/check_html_sinks.py` holds it: a `${...}` in a template that builds HTML is `escapeHtml(...)`, a number, an
ALL_CAPS constant or a builder (a `...Html(` function or its `BUILDERS`); the rest that was there on 2026-11-07 is in
`tools/html_sinks_baseline.json`, which only shrinks (`--shrink`; adding to it needs the owner's OK in the pull request).

**The page's Content-Security-Policy** (v2026.11.07.3, build queue 023, the SSO plan's Phase 0 hardening; Project doc
roadmap/sso-hardening-plan.md; LESSON #145): a meta tag before the script allows only the page's one inline script, by its sha256,
and only the hosts the page uses (connect: ESI, login.eveonline.com, R2Z2, zKillboard; images: images.evetech.net, data:, blob:;
workers: blob:); `<meta name="referrer" content="no-referrer">`. So:
- **Run `python3 -I tools/csp_hash.py --write` after the last edit to index.html**, before committing (run_checks, the chain and
  the pre-commit hook run `--check`; a stale hash stops the live page from running at all). The tool hashes as the browser does
  (CRLF to LF first), so a Windows checkout is fine. A new host or directive is a change to `EXPECTED` in that tool.
- **No inline event handlers** (`onerror="..."`, `onclick="..."`): the policy refuses them. An image that may fail to load gets
  `data-imgfail="hide|remove|none|next|next-block|initials"` (one capturing listener at the top of the script); anything else uses
  `addEventListener`. No `eval`, `new Function` or string timers.
- **Page checks open the page with `bypass_csp=True`** (they need `eval` through `run_async`, modified copies and mutants);
  `tools/page_checks/csp_check.py` is the only one with the policy on, and it is where the policy is tested. A new page check
  uses `bypass_csp=True` too; never turn the policy off in csp_check.

**Log in with EVE** (v2026.11.08.1, build queue 024, SSO Phase 1; Project docs roadmap/sso-phase1-plan.md and roadmap/eve-sso-plan.md;
LESSON #147): CCP's black button is on the profile's Characters tab (the EVE tab until build queue 097; since v2026.11.10.1, build
queue 032, on the profile), in **Add character**'s permission list (097, D4: six permissions, all ticked; the trip asks for exactly the
ticked ones, `ssoStart(want, 'add', true)`, and turns no feature switch on or off; EVE's page is all or cancel). CCP's PKCE recipe, no
server: no client secret anywhere. A switch turned on while logged in without its permission
waits ("Needs EVE's OK", the EVE lamp amber) for one Continue to EVE (`data-sso="eve-go"`); it turns off with SSO-07 only when a
trip comes back without it or ESI answers 403 (the owner, 032). So:
- **The login is optional, except for shared maps. Nothing else may require it** (build queue 090; the owner: "EVE login + access lists
  (Recommended)"): typing a pilot, hand-kept Standings, EFT pastes and your own Wormholes map all stay.
- **The address is cleaned before any request:** `SSO_RET` at the top of the script takes code/state/error out of the address
  (keeping other parameters and the hash) before `gdVersionCheck` or anything else asks anything; `ssoFinish` uses it after start-up.
- **Every request to login.eveonline.com goes through `ssoFetch`** (its host only, `credentials: 'omit'`, no cache, no referrer),
  called only from the functions in `SSO_SITES` in `tools/check_request_gates.py`; the host is written once, `const SSO_HOST`.
  Only JSON answers are read (`ssoJson`; an HTML error page is its status number). The endpoints come from CCP's metadata, never
  hard-coded.
- **Tokens:** the access token in memory, sent only to ESI by esiFetch's auth branch (Phase 2) and, since build queue 090, once to
  Threat Vector's own map server as `/auth`'s body by `shAuth` (the one gated path, the owner: "Yes, one gated path (Recommended)"; since build queue 107
  every saved character's token, gathered by `shTokens`, called only from `shAuth`; `shAuth`
  waits for the return from EVE, `sso.retP`, and the migration, `ch.migP`, as esiFetch does, 097). **Saved logins** (build queue 097;
  roadmap/characters-d2-plan.md): every character logged in is kept for all of this browser's tabs until removed: its refresh token and
  last access token in IndexedDB `tv-logins` (store `chars` `{id, iv, ct}`, AES-GCM under a non-extractable key in store `key`), a
  token-free list in localStorage `tvChars` `{v: 1, chars: [{id, name, st, scp, chk}]}` (`chList`, `chSet`; at most `CH_MAX` 20, SSO-09);
  sessionStorage only for `tvSsoPending` (an older tab's `tvSsoWho` / `tvSsoRefresh` move into the store once, `chMigrate`). The selected
  character is Your pilot (`dscanSide`): another tab switching or typing the pilot is followed (`chFollow`), never a logout. Nothing is
  revoked except by Remove (a row's trash button, `chRemove`) or Revoke all (`chRevokeAll`, the database deleted): a revoke ends that
  character's login on every device and browser (the owner's hand test, 2026-12-12) and takes the app off EVE's authorized-apps list for
  it (2026-11-08: the list shows live logins only, the dev and live apps separately), so never say EVE "keeps" a permission after it.
  EVE refusing a renewal marks the character "EVE ended this login" (`st: 'login'`) and revokes nothing (097, bug 1). The picks stay
  (`tvOnlineShow`, `tvEveStand`, `gameLoc`; the owner, 032). The link there (developers.eveonline.com/authorized-apps, through `leaveAsk`)
  shows only with a permission held ("EVE permissions:") and on the lost-computer line. CCP has no logout page for apps: the player stays
  signed in on EVE's own site, so nothing may promise more. `characters_check.py` (the shared stand-in `tools/page_checks/sso_standin.py`).
- **The Characters tab and the switcher** (097; the owner: "\"Characters\", switches below (Recommended)"): the saved characters (the
  selected one first, tagged Your pilot), then those with a Local log only; each row's one line says only what's known now; a row's
  Log in (an ended login or a Local-log character alike, E9) opens the permission list right under its row, headed with its name, ticked as
  its permissions were (E13); + Add character and Revoke all… in one bar under the rows (E12); the four EVE feature switches under them as
  "EVE features". Opening the tab renews each other saved character once an hour at most (`chCheckAll`, `chk`; E11): EVE refusing marks
  the row, nothing revoked. A ▾ beside the Pilot lamp (`#profileSw`, `chSwOpen`, the shared `ctxMenuOpen` with `menuitemradio` items)
  switches the selected character (`chUse`); only the first character added becomes the selected one (E4); removing the selected one hands
  Your pilot to the next saved one (E5); a typed pilot leaves none selected and pauses the EVE features (E6). Since build queue 109 (ridden on 106; roadmap/sw-icons-plan.md):
  its list holds only the characters; Add character and Manage characters are icons in its heading (`ctxMenuOpen`'s `o.tools`, `button.sh-ico`);
  every shared menu is no taller than the window and only its list scrolls; with `CH_MAX` saved, a new character's box says so before the trip to EVE
  (`chFullHtml`; SSO-09 stays for another tab).
- **CCP's button image stays as CCP made it** (DLA 7.2; one of its four images, black large here): hover and focus are drawn on the
  `<button>` around it, never a filter, opacity or resize on the image.
- **The token is checked** (`ssoVerify`): the JWKS key its kid names, RS256 + RSA or ES256 + P-256 only; iss, aud (the Client ID and
  "EVE Online"), exp, sub `CHARACTER:EVE:<id>`. The Client ID comes from the origin (`SSO_APPS`: threatvector.space, the dev app at
  http://localhost:8000); any other origin shows the button disabled. Errors SSO-01..09 (06-08 Phase 2; 09 the 20-character limit, 097).
- **Never a live login in a check:** `tools/page_checks/sso_check.py` serves the page at both origins and answers for CCP (since 097 through the shared stand-in `sso_standin.py`: several made-up characters, a revoke ending the whole grant) with keys
  made per run; made-up tokens in the `madeUp…` form. The only live login is the owner's hand test on the dev app.
- **Phase 2, Use my game location** (v2026.11.08.4, build queue 028; Project doc roadmap/sso-phase2-plan.md; LESSON #150): a switch on
  the profile's EVE tab (`#ppSw-loc`, `it.set.gameLoc` in `dscanIntel`). Without the permission it waits (above);
  - **You follows the login** (v2026.11.16.2, build queue 054; roadmap/intel-you-follows-login-plan.md; the owner: "only see radio buttons
    when you're not logged in w/ use my location enabled"): while the switch is on and you're logged in (or the login ended with its pilot
    kept, `sso.lost`), Intel's You is the login's character (`itFollowLogin`, `itMeResolve`): its Local log, else a stand-in `{id, name,
    noLog}` whose system comes from EVE alone; the radio pick `it.set.me` is never changed (back on Log out or the switch off). One
    `itMeSync()` decides it, from `renderSidePanel` (every login change and both switch paths end there) and the end of `itScan`; a change
    resets the game's last answer (`itGlReset`), the alert memory and the next scan once, else nothing; never inside the Intel example's
    sandbox (`itWhAside`). Intel's box 3 then shows the EVE tab's row (`eveFeatHtml(k, m, {intel: true})`: lamp, name, ⓘ, status line, no
    switch), `itGl.msg` with Log in again, and "No Local log for <name>…" only once the folder is read (`it.read`); otherwise the radios.
    No "Game location" line and no "your login isn't You" warning any more. `sso_game_check.py`.
  `ssoStart(want, from)` asks for `esi-location.read_location.v1` plus what the tab holds and what's on (`ssoWant`; EVE gives a later
  login only what it asks for, the owner's hand test 2026-11-08, so every trip asks for all of `ssoWant()`, and the EVE tab says how many).
  The ship type permission (`SSO_SHIP`) is asked with every character in Add character's list (097, D5: "yes add it"); since build queue 105
  the reader reads a tracked character's ship type, shown on the Characters rows and your own map's pilot rows, and (107, G8) sent as its type id
  to a shared map the character is on (`shHereOut` lists its fields), and no feature may suggest the page knows the fit you fly unless it reads ship and fit from the game (the owner). The
  checks run only when the token's `scp` has it (a trip back without it: SSO-07, off). So:
  - **The token goes out only through `esiFetch(url, init, kind, {scope})`:** ESI URLs only, checked before `ssoAccess()` (or, with `auth.id`
    naming another saved character, before `chAccess(id)`: its own stored token, renewed under its lock, its own `scp`; 105); only there
    Authorization, `X-Compatibility-Date: ESI_COMPAT` (a date ESI answered, never a future one) and `X-User-Agent` (`ESI_UA`). Outside
    that branch esiFetch still sends what it is given. `ssoAccess` is called only from esiFetch and `shTokens` (for `shAuth`), `chAccess` only from
    esiFetch and `shTokens` (check_request_gates).
  - **Renewal** (`ssoAccess`/`ssoRenew`, one core `chRenewCore` shared with the Characters tab's login check `chCheck`, 097): lazy, under
    a minute left, one at a time per character across this browser's tabs (a Web Lock `tv-sso:<id>`; a token another tab renewed a moment
    ago is used as it is); refresh_token + Client ID, no secret; a new refresh token stored first; invalid_grant while another tab stored a
    newer one: once more with it, else the login ends (SSO-06, nothing revoked); 429 waits Retry-After; else 30/60/120 s then 5 min. The
    `tv-sso` channel announces a character added, changed or removed (`{chg}`, `{rm}`); 028's duplicated-tab check went with sessionStorage.
  - **The checks** (since build queue 105 the one reader, `chTrk`, below; `itGameLoc` went): while Intel runs as the login's character
    (`itGlWho`) or the Wormholes tab or, since 110, the Intel tab is in front in a tab in view; never before `Expires` (5 s floor), twice as long under 25% of the
    character's tokens, Retry-After on 420/429; 401 stops it for good (SSO-08), 403 turns it off (SSO-07). Each tab takes the readings
    (`chLiveApply`): `itGl.sys`/`at`, `whSeen`. Newer wins (`itMySys` = `itGlSys` or the log's, `it.me.logAt`); amber when they differ; kept
    in memory only (DLA 9.5); redrawn only when `itGlKey` changes (the checked time is its own span).
  - **The trip to EVE:** `sso.starting` / `sso.leaving` (never `busy`, which is only the return being checked); `pageshow` persisted
    undoes it ("nothing changed"); a load from the Back button within 10 minutes (Chrome couldn't keep the page) counts as Cancel at
    EVE (the owner: "i agree"); any other load drops `tvSsoPending` and starts nothing. Other tabs hear "away" before the page leaves,
    never only from pagehide, and a lock still held by a cached page doesn't turn "paused" into "on in another tab" (the hand test). `intelWasOn` in the pending entry restarts Intel after the return
    (Authorize or Cancel), never otherwise; a folder needing a click shows Allow reading, which then starts it; sound on adds "Click
    anywhere…" (`IT_WAKE_NOTE`). Other tabs say "Intel is paused while the other tab logs in with EVE." (`why: 'away'`, cleared by
    `{back: true}` or the tab running again).
  - **Intel's alerts start unchecked** for someone with no saved settings (`itDefaults`; saved values kept). Checks that test alerts seed
    `{sound: true, notify: true}`. **Intel stopped reading** (`itLostSound`): one built-in sound once per stop, sound on only.
  - Checked by `tools/page_checks/sso_game_check.py` (stand-in SSO and ESI location; never live).
- **Show when I'm online in EVE** (v2026.11.09.1, build queue 029; Project doc roadmap/sso-online-status-plan.md): a switch on the
  profile's EVE tab (`#ppSw-online`), `esi-location.read_online.v1` (`SSO_ON`) through the EVE tab's permission step
  (`ssoWant` adds it while `ssoOn.show`), the setting in localStorage `tvOnlineShow` (true/false). So:
  - **The portrait** (the owner: "A and C"): a dot on its top-right corner (`#profileOn`, `--st-online` / `--text-faint`) and the portrait
    greyed while logged off (`.pf[data-on="off"]`); nothing when off, logged out or without the permission (`ssoOnShown`). Log out
    stops the checks and keeps the switch (032; was "turns it off").
  - **One reader for every saved character** (v2026.12.13.3, build queue 105, delivery 3; roadmap/characters-d3-plan.md, mockup `Claude outputs/
    characters_d3_mockup.html`; the owner's F1-F8, at the build review G1-G3; it replaced 029's `tv-online:<id>` locks and 028's reads): one tab
    holds the Web Lock `tv-track` (`chTrkTake`: the tab running Intel steals it; a tab in the background without Intel lets a tab in view take
    it, `chTrkCan`; a tab waiting `SSO_ON_STALE_MS` without hearing the reader takes it over; let go before leaving for EVE's page and on
    pagehide) and asks ESI for each saved character with its own token (`chTrkRead`, `esiFetch`'s `auth.id`): online for a tracked one always and
    for any under this switch while a tab is in view (F3: in the background only tracked ones, and the selected one while Intel runs);
    location for a tracked one (F2: works without Intel's folder; a newer Local log line still wins, `shMyPilots`) and the selected one as
    028; ship for a tracked one (F4). One loop on `itSleep` (`chTrkLoop`, `chTrkTurn`); `If-None-Match` with the last ETag (a 304 is one
    token); never before Expires; 429 that character, 420 all; ESI down (`esiDownNow`, the downtime too): nothing, then restarts spread over
    30 s; another's 401: renewed once, then "EVE ended this login" (nothing revoked); 403: a row word (`chNoTxt`). It posts each reading on
    the BroadcastChannel `tv-track` (`{r}`; `{ask}` from a tab that opens, `{ping}` every 30 s answered with `{p}`, where each tab is);
    every tab keeps them in `ch.live` (memory only) and takes them in `chLiveApply` (the selected one's `ssoOn.st`, `itGl`, jumps), redrawing
    only when the words change. A tab taking it over goes on from what the last reader said (`chTrkSeed`, LESSON #196). F5 (G1, G2): two EVE
    readings link only when the second came when due (its planned time + `CH_LINK_GAP_MS`); a late one carries `cut` and is a first reading
    (`whSeen`'s 5th argument too); a Local log line keeps its rule. Drawn: every saved row "Online · system · ship" / "Logged off · last seen in
    …" / "Status unknown (EVE downtime)" (`chLiveLine`, `chDt`: the downtime with ESI down), the heading's online count, the switcher online
    first (`chSwWhere`). `characters_track_check.py`.
  - **Intel**, running as that character and logged off: "Your character is logged off in EVE." with Stop Intel (`ssoOnIntelHtml`), above
    the amber wake line; Intel never stops by itself. Drawn only when what it shows changes (`ssoOnKey`; the time is its own span).
  - Checked by `tools/page_checks/sso_online_check.py` (Phase 2's stand-ins plus ESI's /online/; never live; since 105 it drives the reader).
- **Standings from EVE** (v2026.11.09.2, build queue 030, SSO Phase 3; Project doc roadmap/sso-phase3-standings-plan.md; LESSON #151): a
  switch on the profile's EVE tab, "Use my corporation's and alliance's EVE standings" (`#ppSw-stand`; what was read shows in the
  Pilot tab's Standings, `sideEveStHtml`), its two scopes (`SSO_SC`, `SSO_SA`; personal contacts are not read, the owner) through the
  EVE tab's permission step, the setting in localStorage `tvEveStand` (true/false). So:
  - **EVE decides while it's on** (`sideEveUse`, `sideEveSide` inside `sideOf`): your own groups friendly; above 0 friendly, below 0 hostile,
    0 or none neutral; in one list the pilot's entry, else his corporation's, else his alliance's; across the two lists **the alliance's**
    (the owner: "for now, alliance wins"), the disagreement said (amber, "Alliance +10 (corp −10)"). zKillboard's evidence is only a note
    beside neutrals. The typed lists are hidden (`.side-typed`) and unchanged in `dscanSide`; an NPC corporation, the switch off, not
    logged in or nothing read: today's `sideOf` exactly. Every `sideOf` caller passes the pilot's id (5th argument).
  - **Reads** (`sideEveNeed`, `sideEveFetchList` with esiFetch's auth branch): only when something needs sides (an Analyze, Intel's tick,
    the Fleet tab, the Pilot Analyzer's tag), never before Expires and 5 minutes apart; every X-Pages page, the pages read once more when
    their Last-Modified differ; both lists swapped in together. The first read in a tab is waited for, 10 s at most (`sideEveReady`).
    401 SSO-08 (never again), 403 with the permission SIDE-03 (that list skipped), without it SSO-07 (off), no answer or 5xx SIDE-04 (the
    copy in hand); 420/429 Retry-After. Memory only (DLA 9.5).
  - **A change redraws once** (`sideEveApplied`, by `sideEveKey`): the System Analyzer, the Fleet tab, the Pilot Analyzer's tag, and Intel's
    stored sides worked out again with Near You replayed from the Feed, no alert (`itSidesRework`, the owner: "Re-work + replay"; a typed-list
    edit does it too). Inside the Intel example's sandbox EVE's standings are never used.
  - Checked by `tools/page_checks/sso_standings_check.py` (stand-in SSO and ESI contacts routes; made-up groups; mutants).

**My Ship** (v2026.10.14.33, `roadmap/my-ship-plan.md`): the user's own fit, saved in
the browser (`localStorage` `dscanMyShip`: EFT text, module states, the switch; never the
numbers, which are recomputed from the text). Code: the `MY SHIP` block at the end of the
script; classes `mys-*` (`ms-*` means module state). Start-up code must survive the suites'
stub DOM (LESSON #36). Check: `tools/page_checks/my_ship_check.py`.

**UI rules** (v2026.10.29.7; approved by the owner from mockups, 2026-10-29; LESSON #101). One of each, site-wide:
- **Tag** (chips, pills, labels): 3-4px corners, never round; a faint fill (`--tag-fill`), no visible border at rest;
  hover/open `--tag-fill-hover` with `--accent-edge`; pressed `--tag-on`. Empty states: the same fill, dim text, no dashes.
  Cyan is the one accent.
- **Switch** (`.dmg-sw`, `input.mys-sw`): 36x20 track, 3px corners, square 14px knob; off faint, on `#1f6f80`. No exception since build queue 143: Intel's switch
  is the header's power key (`#intelSw`, a `role="switch"` button), drawn lit and dark exactly as the EVE lamp.
- **Slider**: the global `input[type=range]` style, a 4px track filled cyan to an upright 10x18 handle. The fill is
  `--p`, set by `rangeFillSet` (input events, new sliders, and code that sets `.value`/`.max` calls it). No local slider CSS.
- **Text field** (text, search, select, textarea): `--bg` fill, `--field-border`, 4px corners; hover
  `--field-border-hover`; focus a cyan border and the `--accent-ring` ring (never amber, never the browser's own);
  disabled 45%. 36px tall, 32px in filter bars; paste boxes stay monospace.
- **Button vs map control** (rule A, build queue 052; the owner: "the buttons should match the design rules for the site", then "sure"):
  buttons (actions in panels and cards) are the global `button`, amber outline and text; one main action per panel is `.mys-primary`
  (amber fill). Map controls (zoom, center on me, the filter column, the rail, panel buttons, Hide all routes) are neutral like
  `.it-map-zoom`: `rgba(18,23,28,.9)` fill, `--line` border, cyan border on hover, `--tag-on` pressed; 30 px (filter buttons 32), 44 px
  on a phone; never amber, except a count badge that means your alert range (`.it-ny-badge.al`). `check_ui_rules.py` (7).
- **Panels over the map** (rule B, 052; the owner: "Site panel style"): `--panel`, a 1 px `--line` border, 6 px corners, shadow
  `0 8px 24px rgba(0,0,0,.5)`, padding 10-12 px, a 14 px bold `--heading` heading; rows or cards inside `--panel-2`. The Wormholes list,
  Near You's panel (and Sov upgrades, 053; the Wormholes tab's System panel, 056). `check_ui_rules.py` (8).
- **Checkbox and radio** (rule C, 052; the owner: "can we treat radio buttons and checkboxes like text inputs with regard to colors?", then
  "cyan tick, dark box"): one global rule (switches `.mys-sw`, `.dmg-sw`, `[role=switch]` excepted): `appearance:none`, 16 px, `--bg`
  fill, `--field-border`, 3 px corners (the radio round); hover `--field-border-hover`; keyboard focus a cyan border and `--accent-ring`;
  disabled 45%; checked a cyan border and a cyan tick (a dot) on the dark box. The label stays the tap area. No other rule sets
  appearance, a fill or accent-color on one. `check_ui_rules.py` (9).
- **Intel lists** (v2026.10.30.1, the owner): the jump count first; system names in a column as wide as the widest system name
  (measured in the drawn font, `itSysWidths`); the region (build queue 038, `sysRegion`): in the Feed its own column after the system,
  as wide as the widest region name; in Near You (a 320 px panel in the map since 052) a line under the system (the owner at the build), the
  tags on their own line under it; rows on a phone
  show the system only; sentences elsewhere say "System (Region, N jumps)" (`sysBracket`); the left edge only means "within your alert range", in the "N near" colour
  (amber); no background highlighting; standing colours on words and names (neutral a bright grey). Intel channel names are
  shown only under the gear, never elsewhere (the owner: "security reasons"). `tools/page_checks/intel_layout_check.py`.
  A line naming several systems is placed after the name lookups, never before (LESSON #105; `intel_place_check.py`).
  Your profile (v2026.11.10.1, build queue 032; Project doc roadmap/profile-redesign-plan.md, mockup `Claude outputs/
  profile_redesign_mockup.html`, the owner's annunciator): one strip at the top right of four lamps, EVE, Pilot (portrait, name,
  its line), Fit and Intel (`PF_LAMP`), each a button opening its own tab of one panel (EVE, Pilot, Fits, Intel; `openProfile(tab)`,
  roving tabindex, the shared close button, focus back on the lamp); a lamp lights cyan when set, amber when it needs you, dark when
  off. "Use in assessments" is in the Fits tab (`#myShipUse`, the one switch). The Intel lamp: Off, Clear (cyan), "N near · Jj"
  (amber), "In system · N" (the Hostile red + pulse), Stopped (amber); N counts hostiles and neutrals (`itNearSum`, uncapped, "999+"
  above `PF_NUM_MAX`), the full sentence in its hover; the radar sweep runs only while Intel watches (transform only, none with reduced
  motion); the tokens --st-clear, --st-near, --st-in, the face --pf-*. The panel's banner says the one thing that needs doing.
  Writes only on change (`pfSame`). "Pilot rows up to" is in the System Analyzer's ⚙ (Local's results). "My Fit", never "My Ship",
  in what users read. `profile_check.py`.
  Intel's pilot chip (v2026.11.01.2, the owner's B2): standing (a tip only: standings aren't changed from a chip), name (Pilot
  Analyzer), corporation (logo + [TICKER]) and alliance (logo + <TICKER>) as separate parts; a group pressed filters the Feed by it
  (a filter chip since v2026.11.07.1; the search box stays the user's); hover: outline + dividers, the part under the pointer filled
  white; without hover the first tap shows the parts. `pilot_chip_check.py`.
  The ticker menu (v2026.12.03.2, build queue 076, D16/D17; roadmap/group-analyzer-plan.md section 5): a right-click on a chip's corporation or
  alliance, or a 500 ms press and hold without hover (`itGrpHold*`; the tap that ends it is dropped, `itGrpEat`), opens "Show only this <kind> in
  the Feed" and "Open in the Group Analyzer". It is the one shared menu for a press on a thing, `ctxMenuOpen({opener, x, y, name, sub, items})`
  (the map menu's look, `.it-rp-menu.ctx-menu`, fixed to the window; no close button; a scroll closes it only when its opener moved): a new
  menu of that kind (the planned Pilot watch list) adds items to it, never a menu of its own. Names elsewhere that open a group are
  `gdGoBtnHtml` (`button.gd-go`, one listener, `gdGoInit`). Near You has no tickers since layout D (LESSON #186). A redraw during the hold
  doesn't lose it: the same chip's button is found again by its keys (`itGrpHoldFind`, 099, LESSON #195).
  One state per dossier (v2026.12.09.1, build queue 086; roadmap/group-dossier-state-plan.md, the owner: "Factory + gd alias (Recommended)"): the
  Group Analyzer's functions that use its state live inside `gdDossier(cfg)` (its tab, element ids through `gdEl`, storage keys, card name, address
  writer); one copy per tab in `GD_TABS` (the Group tab's `GD_TABS.group`; the Systems tab's at delivery 4). `gd`, `gdOpen`, `gdOpenLink` and `gdNm`
  are the Group tab's copy, so every way in opens a group there; `gd.` outside the builder and `GD_TABS` or an element id inside it are refused
  (`group_analyzer_check.py`). Open in the Fleet tab comes back to the dossier's own tab, also after another kill is picked (`fk.back`, `fk.fromCard`).
  A link for each tab (v2026.12.10.1, build queue 087; roadmap/tab-links-plan.md, mockup `Claude outputs/copy_link_mockup.html`; the owner: "Per-tab
  links + Copy link (Recommended)"): each tab keeps its own link in memory (`TL.links`) and the address bar shows the tab in front. `tabLinkSet(tab,
  hash)` is the one writer (it writes only for the tab in front; `switchTab` writes the tab's own, `tabLinkWrite`); `history.replaceState` only there and
  in `SSO_RET`, never pushState (Back leaves the site, the owner). Pilot `#pilot=<id>` once known (or `#kill=` while a shared loss is shown), Group
  `#corp=` / `#alliance=` (`gdDossier`'s `cfg.linkOf`), Fleet only the `#fleet=` it was opened from, the rest none. Incoming links are stored for their
  tab before the reader switches (`sharedKillLinkInit`); one that fails stays (`opts.keepHash`). Copy link in each dossier head before its ⓘ
  (`copyLinkHtml`, `copyLinkOf`, `copyLinkPress`: the page's address plus the dossier's link, never the address bar). `tab_links_check.py`.
  Feed filter chips (v2026.11.07.1, build queue 010; roadmap/near-you-height-plan.md "Additions"; mockup `Claude outputs/
  intel_filters_mockup.html`): pressing a system, corporation, alliance or ship (ship chips in the Feed, ship names in Near You's rows)
  adds a chip (`it.fl`, `itFlToggle`) on its own line under the filter bar ("Only" · chips · "Clear all" with 2+); pressed again
  removes it; a second system replaces the first; every chip and the typed text must match (`itFlMatch`; a kill matches a ship that
  died or killed). Near You is never filtered; the map reads the system chip (`itFlSys`). Chips aren't saved. Near You's kill badges
  add up their kills' ISK (zKillboard's values, `itIsk`). Near You's list scrolls inside its panel (052: the map's height less the rail's
  top and 8 px, `--it-mh`), "+N more systems below" (`itNearMore`, after a draw and on its scroll, never a timer); opening a row or a map press that keeps a route scrolls the list
  (`itNearShow`, never the page); a redraw keeps its scroll and focus. `intel_filters_check.py`.
  One look for removing (build queue 097, E10/E14; the owner: "can we try to stick to a pattern?", then "should we even do red at all?"):
  × (`button.x-close`, aria-label starting "Close") only closes a panel; removing an item is the trash button (`button.wh-lib.dl`,
  `WH_LI.del`), drawn like the buttons beside it; red (`.mys-danger`) only on the button that commits a delete, in its confirm.
  `check_ui_rules.py` (10).
  One close button (v2026.11.01.3): every info and settings panel (role="dialog") has the shared `button.x-close`, 32 px in its top
  right (44 px on a phone), at every width; Esc and a press outside still close, the focus back on the opener. Menus (⋮ fit actions,
  hull variants, slot menus, the My Fit picker on a wide window) have none. `check_ui_rules.py` (5), `close_buttons_check.py`.
  Drawing cost (v2026.11.01.4, LESSON #120): Intel's card is drawn only when what it shows changed (itQuickKey, then the built text
  compared) and only while it can be seen (itShown; drawn once on return); its ages move on their own timer (10 s / 30 s). Don't add
  writes to the page on a timer without the same compare. Endless animations: opacity or transform only. `intel_redraw_check.py`;
  measure with the Project's roadmap/perf-harness/ (before and after in one session).
  Layout D (v2026.10.31.6, the owner; Project doc roadmap/near-you-layout-d.md), both lists: line 1 jumps, the system (a button that
  filters the Feed only, never Near You), Near You's analyze icon (radar rings, always the System Analyzer), the tags, the time; Near
  You's kill badges on their own line, only when there are kills; then the toggle under the jumps and what was reported. No Assess
  column, no REPORT label; Clear, ESS (white at it, red linked), Bubble and camp are tags. A killmail's fleet size is drawn once
  (`fleetSizeHtml`, the dossier's). Check a layout with a busy row at every width (LESSON #113; `intel_layout_check.py`).
  v2026.10.31.7 (the owner's idea): the analyze icon has its own column right after the jumps, in Near You and on the Feed's reports
  (the whole system, not only that line; none on kill and clear rows); everything else starts after it, so a row without it has an
  empty cell. The jump column fits "88 Jumps" and In system (`--it-jw`). On a phone the icon sits under the jumps beside the toggle.
  Mockups size things the way the page does (LESSON #114).
  A word is a pilot only in its name's own capitals (one word typed by hand) or dragged in; report words (`IT_NOT_PILOT`) never
  otherwise (LESSON #111; `intel_words_check.py`).
  A pilot whose surname is a system's name (v2026.11.06.3, build queue 018; roadmap/intel-surname-system-plan.md): each whole system
  with the plain words beside it, 2-3 words, is looked up too (`p.stretch`, same batch); with 2+ systems a system inside a pilot's name
  is that pilot, checked before the ring (`itSysPilot`); a line whose only system is inside a pilot's name makes no report, only in the
  name's own capitals (or dragged in) and when the words beside it aren't a pilot alone (`itLonePilot`). `intel_place_check.py`.
  A pilot whose name has a filler word in it (v2026.11.06.5, build queue 020; roadmap/intel-filler-in-name-plan.md; LESSON #141):
  3-word stretches <plain> <filler> <plain> are looked up too (`p.fill`, same batch; no filler at an edge, no '*' inside) and read as
  one pilot only in the name's own capitals or dragged in (`itForce`). `intel_place_check.py`.
  A word before "gate" is read among the gates of the system the line is in (LESSON #112); one tag per Near You row for a gate:
  red "Camp · X gate" from a report, orange from 2+ kills at that gate, grey a gate with no camp words (`intel_gates_check.py`).
- **Intel's example for new users** (v2026.11.07.7, build queue 017; Project docs roadmap/intel-example-plan.md and
  roadmap/intel-example-build-review.md; mockup `Claude outputs/intel_example_mockup.html`): under the live map (110; below the empty
  lists on a quiet start), a framed, `inert` example: Near You and the Feed's first 5 rows, side by side (stacked under 900 px), drawn once
  from `IT_EXAMPLE` by the real builders inside
  `itExSandbox` (Intel's state, Standings and the map's pins set aside and put back; entries are history, so no alert); four markers placed
  after the draw and on a width change (`itExPlace`, one ResizeObserver), never a timer. Made-up pilots and groups with negative ids:
  nothing about them is asked of anyone (`itExOrg` answers itLogo / itTkHtml / itGrpTk with inline emblems); `tools/check_example_names.py`
  (offline lint; `--live` once by hand, the owner checks the tickers on zKillboard). Gone once a real report or kill arrives, remembered in
  `dscanItExGone` only while the folder is linked (`it.dir`); "See an example" in Intel's info panel brings it back with the shared close
  button. A browser without the folder picker gets an amber note above the map (`itNoFsHtml`; Brave, by `navigator.brave` only, the
  flag's address as text); INTEL-01 says the same (`itNoFsText`). The switch stays off until a channel is ticked, and unticking the last
  one stops Intel (the owner, at the review). v2026.11.07.8 (the owner: "disable the on/off switch until a folder is chosen and at least one
  channel is checked"): `#intelSw` is disabled (`itSwLocked`, dimmed, no amber breathing) with a hover saying what's missing (`itSwTitle`);
  `itSwSync` keeps the box in step with `it.on` after a press. `intel_example_check.py`.
  Build queue 110 took out its map picture and 055's still copies of the live map's controls: the live map itself is on the card now.
- **The galaxy map with Intel off** (v2026.12.15.2, build queue 110; roadmap/map-intel-off-plan.md, mockup `Claude outputs/map_intel_off_mockup.html`;
  the owner: "it just wouldn't show intel channel specific content (or kill feed). instead it could rely on SSO and ESI data."): the card with
  Intel off and nothing in the Feed (`itOffCard`) is the intro, the setup line, the live map (`itMapTopHtml`, one builder for both cards) with an
  INTEL OFF tag (`itOffTagHtml`), then the example. Stopped with rows in the Feed keeps the running layout, plus the tag (the owner: "Keep today's
  layout (Recommended)"). So:
  - **The setup steps are only in Intel's settings** (the gear; the owner: "intel setup steps are only in settings default"), numbered until Intel is
    set up, with Routes, Jump bridges and Shorthands always there. `itSetupDue` (can run here, off, no other tab has it, not set up or the folder
    needs its OK this visit) is the one test for the amber gear and the line under the intro (`itSetupLineHtml`). With Intel off a press in the
    settings redraws them (`itPopBusy`); while Intel runs its redraws leave the settings in use alone; starting Intel shuts them.
  - **Where you are:** `itMySys` as ever; `itGlSys` (EVE's answer) counts while `itGlTab()`: Intel on, or the Intel or Wormholes tab in front here.
    The reader asks for it then too (`chTrkMapTab`, `map` in each tab's presence), so a hole jump seen with only the Intel tab open goes to your own
    Wormholes map (the owner: "oh. ok well that's the desired result").
  - **No system of yours** (`itMapNoYou`, kept as `itm.noYou`; since 113 with Intel on too): the whole galaxy, laid out for `IT_OFF_CENTER`, which must never read
    as you: anything about *you* on the map asks `itMapYou()` (-1 then), never `itm.home`. `itNoSysWhy` says why and whether the EVE settings help.
  - **Greyed controls** (`itOffNeed(k)`: 'intel' / 'loc' / ''; `aria-disabled`, so they stay pressable): a press opens `itMp`, the filters' settings
    panel, with what it needs and one button (`itOffNeedHtml`, `itOffGo`). Saved filters wait: the map reads `itMapEf()`, the stack without
    what's greyed; only code that changes or saves the stack uses `itMapSt()`. Near You counts as shut on this card, `nearShown` unchanged.
  - **Tracked characters** (`itMapTrk`, `itMapTrkDraw`; the owner: "Yes, mark them"): a cyan diamond and the name, Intel on or off, dimmed when not known
    to be online; none in J-space ("Yes, leave them off (Recommended)").
  - ESI's filters and 057's bridge zones (`itJbRun`) work while the map shows, Intel on or off; nothing is asked by a timer with Intel off, only
    after a draw, a filter press or the tab coming back (`itShowAgain`). The alert glow and Near You's fade only with Intel on / a Near You.
  - `intel_off_map_check.py`. A check that sets Intel up opens the gear as a user does (`it_gear`, `it_folder` in `intel_check.py`).
- **The chat-logs folder after a reload** (v2026.11.08.2, build queue 025; Project doc roadmap/intel-folder-permission-plan.md): Chrome
  asks again for a folder kept from an earlier visit, and asking needs a click, so the page keeps what the browser says (`it.perm`: none /
  prompt / granted / denied, `itPermRead`) and never asks on its own. `prompt`: step 1 (in Intel's settings since 110) "Needs your OK this visit" with **Allow reading**
  (`itAllowRead`, from the click; requestPermission is its first await) and Change…; `denied`: the blocked line. Steps 2 and 3 wait
  ("Waiting for the folder (1)", `itWaiting`) and say "No Local log" only after a read that found none (`it.read`). Look again
  (`itLookAgain`) on tab shown / focus and, while Intel is off, every `IT_RESCAN_MS`: nothing while hidden, redrawn only when
  `itFoundKey` changed. A permission taken back while Intel runs: INTEL-02 (`itPermLostText`) with Allow reading in the error line
  (`itAllowNoteHtml`). `intel_folder_check.py` (a stand-in folder whose answers switch, and a stand-in store so a reload restores it).
  Which log is read (v2026.11.12.1, LESSON #158): per channel the one written to last (`getFile().lastModified` at each look), yours
  while written within `IT_LOG_MINE_MS`, the current one kept within `IT_LOG_SAME_MS`; a move reads the new end and skips what the old
  log gave (`itLineKey`); lines older than the last look are history. `intel_logs_check.py`.
- **Intel in one tab at a time** (v2026.11.08.3, build queue 026; Project doc roadmap/intel-one-tab-plan.md): a Web Lock (`IT_LOCK`,
  `tv-intel`) is held exactly while Intel runs (`itLockTake`, `itLockFree` in `itStop`); the switch asks for it only when free, and
  another tab's bar says "Intel is running in another tab." with **Move Intel to this tab** (`itMoveHere`: the folder permission from the press
  first, then `steal`); since 143 a press of its power key does the same. The tab that loses the lock stops
  (`itLockLost`: "Intel moved to another tab.", Move Intel back to this tab). A BroadcastChannel (same name) carries the running tab's mark
  only when it changes (`itLockState` from `itHeaderSync`), "stopped" and "closed" (pagehide); a tab shown again asks and checks
  `locks.query()` (a crashed tab). Nothing starts by itself (the owner: "there is a switch for a reason"). No `navigator.locks`:
  as before. `itR2Fetch` drops a request that waited at the gate for a reader that stopped (LESSON #148). A catch-up after a gap waits
  a random 0-10 s first (`IT_CATCHUP_JITTER_MS`; not on start, the owner: "Only after a gap"). The map's ResizeObserver redraws on the
  next frame. `intel_one_tab_check.py`.
- **The logo** (v2026.11.07.4, build queue 022; Project doc roadmap/logo-header-plan.md; mockup `Claude outputs/logo_header_mockup.html`):
  R37 "Orbit Contact", inline left of the title in `.hero-title-row` (`.hero-brand`, `.hero-logo`, aria-hidden), 1.6em of the title's
  size, its T's top on the title's T's top (`--logo-nudge`, -0.19em / -0.16em under 600 px; re-tune if the title's font or size
  changes); colours by class from the tokens, no tile (the owner: "No tile"). Tab icon `favicon.svg` + `favicon-32.png`, home screen
  `apple-touch-icon.png`, rendered from `img/logo/` by `tools/render_icons.py` (standalone images: hex values of the tokens; the CSP's
  img-src has `'self'` for them). `logo_check.py`.
- **Standing icon** (v2026.10.30.4, the owner): one drawing site-wide, `standIcon` / `standMark` (EVE-style: a star for your
  corporation and alliance, + friendly, = neutral, − hostile); never drawn again elsewhere. Beside its own word it is decoration:
  `standIcon(k, true)` / `SIDE_MARK_BY_WORD` (LESSON #107). One other star is allowed (139, the owner): Favorites' (`FV_STAR`, an outline or filled in the text's colour).
- **Links out of the site** (v2026.10.31.3, the owner): a zKillboard link is `zkLinkHtml` (a "zK" icon in cyan, the colour of
  leaving the site), never "zKillboard ↗" text or a hand-written `target="_blank"`; every link that leaves the page asks first
  (`leaveAsk`), with "Don't ask again" per site and "Ask again" under Intel's gear. `outside_links_check.py` counts them.
- **Names in colour** (v2026.10.31.3, the owner): a system's name in its security colour (`sysNameHtml`, Intel's rule; since 063 a k-space system's
  tenth from the map's table at once, `itSecTab`, the owner: "Read the table (Recommended)"; ESI's `itSecFetch` only for J-space and systems the
  table doesn't hold); a person's
  name in its standing's colour with its icon (`standNameHtml` / `std-n`), victims included. A dossier kill from the past 4 hours has
  its time in amber (`PD_RECENT_MS`).
- **System names typed without their "-"** (v2026.11.21.2, build queue 064; roadmap/dashless-search-plan.md; the owner: "(should be the case in all
  system searches for all tabs)"): every box where a system is typed goes through `sysFind` (an id, null, or the ids sharing a dashless form, never
  picked: `sysManyText`) or `sysSuggest` (starts-with, then contains, as the map search did); a query with a "-" matches exactly as before. Each
  box names its scope: `'k'` systems with stargates, `'all'` J-space too (the Wormholes tab's boxes and, since build queue 084, the Systems tab's typed system). `whIdOf` stays exact (the Local log's
  names). Suggestion lists are `sysComboBind` (the map search and the System Analyzer's typed box). The Feed search meets dashless names only for a
  query without a "-". Pasted Sov / bridge lists and the chat reader keep `byLower`. No map (your system not known): the box is `nomap`, only its
  message (LESSON #176). `dashless_search_check.py`.
- **What was asked for stays on screen** (v2026.11.01.5, LESSON #121): the Pilot Dossier draws the hull asked for (a pilot opened
  from the Fleet tab, a typed hull, a System Analyzer row) as its first row in every size, tagged On this kill / Lost on this kill /
  Asked for with its rank; the 8 used most recently follow (build queue 037: newest first, in a size by their newest kill in it); "Show N more hulls" is a button that draws every hull read. A Fleet-tab kill missing
  from zKillboard's list for the pilot is added from the killmail already open ("+ this one"). `dossier_pin_check.py`.
- **The dossier read by fights** (v2026.11.15.1, build queue 049; roadmap/dossier-fights-plan.md, mockup `Claude outputs/dossier_fights_mockup.html`;
  LESSON #166): zKillboard's kill pages until `PD_FIGHTS` fights (`pdFights`: 2 shared other players, 1 for kills with 1-2 others, within
  `PD_FIGHT_GAP_MS`, the pilot left out), a year back, `PD_PAGES` pages, a short page or one over `PD_PAGE_BIG` (`pdStopWhy`); page 1 drawn,
  the rest after it and one redraw (`pdReadOlder`, `pdGen`); losses one page; the past year's only, else what was read, said so (`pdYearCut`).
  A pilot's own lists only go through `zkbPilotList`: trimmed on arrival (`pdTrimKill` / `pdTrimLoss`, marked `tk` / `tl`), kept under
  `t:` + the address; group and system lists stay whole (they read every attacker). `fetchKillmail` uses a whole list item (`zkbWholeKm`)
  without ESI, a trimmed loss as itself, never caches a trimmed copy. Stored data under `DSCAN_CACHE_CAP` (`dscanCacheSweep`, once per load
  at idle and after a read; its deletion once a page load). `dossier_fights_check.py`. Probes dragged in from D-Scan: `INTEL_PROBES`
  (`tools/gen_intel_tables.py`), `itProbesIn` before ships, the probes tag (`intel_probe_check.py`).
- **Kills grouped into fleets** (v2026.11.01.6, Project doc roadmap/kill-groups-impact.md §0, LESSON #122): the Fleet tab's kill picker
  (opened from Intel with 2+ kills) groups kills by shared player attackers: 2 shared pilots link two kills, 1 when either kill had
  1–2; chains are one fleet; victims and NPCs never link; "Not linked" last; biggest fleet first, newest kill first inside. Every
  group starts closed (a lone group open), headings with Intel's chevron stay pinned at the top of the list while their kills scroll
  (`top:-2px` over the list's padding); open groups are kept per set of kills. Only the picker: Intel, the analysis, `#fleet=` and
  the zKillboard budget don't change; no request. `kill_groups_check.py`; `check_ui_rules.py` (6) keeps list expanders on IT_CHEV.
  v2026.11.04.2 (roadmap/fleet-hulls-plan.md): each fleet heading shows its hulls (`fkGroupHulls`: each pilot once, in the ship from
  their newest kill; ships only, fkOpen's rule) as up to 4 icons + "+N more", the full list and "N of M pilots in ships" in its hover,
  none on Not linked or before the types are known; below a 930 px list (a container query) the hulls take their own line; on a phone
  only when open, 3. One Intel kill gets the list too ("1 kill in ...", an open Fleet 1; "NPCs" with no player); kills from a
  Pilot Dossier or a link don't. `fleet_hulls_check.py`.
- **Alert sounds** (v2026.11.01.8, Project doc roadmap/alert-sound-plan.md): two slots by jumps, Near You (1 jump to the alert range)
  and In system (0 jumps, kills too); five sounds made in code (Chime = the old sound exactly), or your own file (≤ 1 MB, ≤ 5 s,
  kept only in its own IndexedDB database `dscan-intel-sounds`, never the ESI cache); one master gain, loudness (volume/100)²; the
  notification is silent when the page's sound plays. No audio is made before a sound or a press. `alert_sound_check.py` (a stand-in
  AudioContext; generated tones only, never a real recording in the repo).
  A refused file's warning (INTEL-09/10) goes at the slot's next press (v2026.11.11.1, build queue 033): a built-in chosen, the list
  pressed or opened from the keys, "Your own file…", ▶ Test; taken off the page in place (`itSndMsgDrop`, `it.lastHtml = null`), never
  by a redraw, which would replace the list under the pointer (LESSON #152).
- **One layout for the header, the footer and both map tabs** (build queue 143; roadmap/map-tabs-layout-plan.md, its section 2a the newest; mockup `Claude
  outputs/map_tabs_mockup.html`; the owner: "the new design should support whatever width the user resizes to"). Where a line below says otherwise (052's
  rail on the right and Feed below the map, 110's setup line and INTEL OFF tag, 017's example under the map, 026's greyed switch), this is how it is now:
  - **The header is one row at every width and measures itself** (`tmLayout`, `HD_STEPS`, `hdFits`: the first step where nothing overlaps; the steps are body
    classes `hd-…`): things leave it in that order, tabs into More from the right, at the tightest only the tab in front with an arrow. Never a media query
    for what is in the row. The version, Refresh and (when they leave the row) the budgets are in the footer, so they are always on the page. Anything new in
    the header gets a step; `map_tabs_layout_check.py` measures 12 widths with the longest names and Fleet open.
  - **The footer stands at the window's foot on every tab**; the other tabs' content is centred, at most 1400 px wide, in the maps' frame.
  - **Both maps fill what is left** (`mapHeight`, `mapsFit`): same place, same size, no page scroll; 400 px at least. What opens over a map never moves it.
  - **Nothing stands above a map.** What needs the user is a line in the amber bar under the header (`itBarLines`, `itBarHtml`; both map tabs, 3 at most, the
    most important first); what only says how things are is the label on the map (`itStState`, `.it-lab`). A new state goes in one of them, never both. The
    bar's one closable line is the browser that can't run Intel (`tvIntelNoFs`); every other strip line goes when its cause does.
  - **Down the left of Intel's map:** Favorites, Filters, Near You (`itMapRailHtml`), Filters and Near You one at a time. **The Feed is a drawer at the map's
    foot** (`itFeedColHtml`, `itFeedPlace`): its line shows the newest row; pressed or pulled up it opens (`feedOpen`, `feedH`), in the map's middle, moved only as far as what is open at the
    left needs, or taking turns where there is no room (`.it-top.tt`). A redraw keeps the row being read in place (`itFeedKeep`, `itFeedBack`). Centring uses the
    part above it (`itMapMidY`). The example (017) is in it until something real arrives.
  - **The top centre** (`mapTopPlace`): the match count with an arrow each side (`itMapMtGo`), and under it the note of a send (`plHtml`): a sent one goes by
    itself (`PL_MS`, waiting under the pointer), a problem stays until closed. A sent one is short: a line's third part (`l[2]`) is its short form, the whole text is under Details.
  - **The system just picked** is marked and named 30 s or until the next pick (`itMapPing`, `itMapLabels`): anything new that picks a system on Intel's map for the user calls it. A pick keeps no route (the owner; 047 kept one): a press on the system does. A Feed or Near You row only rings its system on hover and is a pick when pressed (`itMapGoSys`).
  - A map button's name is the page's own line, not a browser tooltip (`rlShow`, `RL_Q`, `RL_TOP`): a new one in the rails or the top row joins those lists.
  - The filters' name line follows the pointer or the keyboard focus, then the filter just pressed (`itMapFnKey`). The legend is behind its button on both
    maps (`legBtnHtml`), beside an open panel (`legPlace`); rows with a drawn sample under headings (`legRowHtml`, `legSecHtml`); the Wormholes one draws its samples with the map's own functions (`whLegDraw`): a new mark on either map gets a row. "Map: within" is in Intel's settings. On a phone one finger moves a map and two zoom it, on both.
- **The Intel tab's layout** (v2026.11.15.3, build queue 052, part 1 of the Project doc roadmap/intel-layout-sov-plan.md; mockup `Claude
  outputs/intel_layout_mockup.html`; the owner's picks: layout A, filters "Down the left", the feed icon, "cyan tick"): the map full width
  and taller (wide `min(720, max(520, w·0.5))`, phone `min(600, max(440, w·1.45))`), the Feed below. Near You is a panel inside the map
  (`#itNearCol`, in `.it-mapwrap` beside `#itMapSlot`; 320 px, phone the map's width less the rail, under the filter column's button) behind
  one map control in the rail under the zoom buttons (`.it-map-rail`, `[data-it-ny]`, `IT_FEED_ICON`, the rows' count, amber while one is in
  your alert range, `itNearBtnPaint`); shut by default, remembered as `nearShown` in `dscanIntel` (the owner: "remember"; `itNearToggle`); a
  view, not a dialog (no close button, no Escape); a map press leaves it shut (the owner at the review: "leave it shut"). The List | Map
  switch is gone; `nearView` stays stored. The filters are a column down the map's left edge under the search box (`.it-map-fb`, a grid
  wrapping into a second column when the map is too short, `--it-flr`); a filter with a panel shares a box with its panel button
  (`.it-map-fw`, `button.it-map-pb`, `IT_MAP_PANEL_BTN`), shown while its filter is hovered, on or off, or has keyboard focus, and while its panel is open; a
  filter that is on doesn't keep it up (057, the owner: "hover should show settings button even when off or on. it doesn't need to stick when on"; it
  replaced 058's "never on hover while off"); on a phone, beside the filters that are on; the
  name line to the right of the panel buttons, level with the filter pointed at (143), hidden while a panel is open (`.pop`); a filter's panel
  opens right of the panel buttons, level with its filter, inside the map and clear of Near You; on a phone the column is shut behind its
  one button and takes turns with Near You, a panel is a sheet that shuts Near You; since 143 they take turns
  at every width. Placed by `itMapCtlPlace` (a key: the map's size, the filter, Near You, the
  panel; no timers). ⌖, your first view, a jump, a search pick, a Wormholes-list pick and ⤢ use the part of the map no panel covers
  (`itMapFree`, the owner: "yes"; the whole width when that part is under 96 px). Hide all routes sits left of the zoom buttons (a phone: since 071 an icon down the rail's column, with the bridge lines button). `intel_map_layout_check.py`.
- **Sov upgrades** (v2026.11.16.1, build queue 053, part 2 of the Project doc roadmap/intel-layout-sov-plan.md, now `roadmap/`; mockup `Claude
  outputs/intel_layout_mockup.html`; the owner: "Paste now, ESI later", "Kind, level shown", "Until replaced", "Bright / dim"): the map filter `sov`
  (before Paths to you) with its panel button (`[data-it-sovl]`, `sovOpen`, `.it-whp.it-sovp`: rule B, the shared close button, Esc, a press
  outside). Lists pasted by hand, each on its own ("each list on it's own so it can be replaced or edited separately"): `System <- Upgrade, Upgrade`
  lines or names alone with a kind (`sovParse`: ✓ / ⚠ / ✗ per line, `sovChkHtml`); Edit / Replace / Remove with Undo (`SOV_UNDO_MS`); kept in
  localStorage `tvSov` `{v: 1, lists: [{id, kind, text, at}], pick}` (`sovRead` checks everything; at most `SOV_MAX_LISTS` × `SOV_MAX_CHARS`);
  alliance data: never sent, exported or put in a check or the repo (checks use made-up lists). Names from CCP's data only: `INTEL_SOV` `[typeId,
  name, kind, level]` (`tools/gen_intel_tables.py`: the four sov hub upgrade groups, published types only). Picks are kinds (`sovIndex`; since 058
  an Only filter, in `itMapMatch`, with a Level row of boxes 1-3 in its panel, `sovLvHtml`, kept in `tvMapStack`): picked systems bright anywhere, past "Map: within" too (the owner at the review: "Bright anywhere"), the rest dimmed,
  yours never; the hover names the upgrades with levels (`sovTipHtml`); the map's key follows lists and picks (`sovMapKey`). One filter panel at a
  time through `itMapPanel` / `itMapPanelClose` (the owner: "Yes, one shared path"): placement, `itMapFree` and take-turns read the open one; the
  Sov panel sits beside Near You only with `SOV_PANEL_MIN` (420 px) of room ("420 px, one column below"; its picks one column under about 560 px).
  System names loaded before a paste is checked (`sovNames`, INTEL-03); a full storage is INTEL-11 in the panel, the lists kept for the visit. The
  Jump bridge kind reads `sovBridgeEnds()`, which build queue 041 fills in. `sov_upgrades_check.py`.
- **Intel map** (v2026.11.02.4, Project doc roadmap/intel-map-plan.md): was layout B, the map beside Near You (052 above). `INTEL_MAP` (CCP position2D /1e14, security, region; the security is `secT`, the tenth the game shows, since build queue 063; its data pull request, #77, took out 058's hundredths `sec` and 047's `band`, and 065a the page's fallback for them)
  comes only from `tools/jump_table_update.py`, aligned to `INTEL_JUMPS` (its `jumps` = the jump table's md5; `gen_intel_tables.py`
  keeps it and says when it no longer fits). One canvas (`itm`), made once and moved into each card (`#itMapSlot`); drawn only when
  what it shows changed (`itMapRefresh`'s key), never while hidden. Reach ("Map: within" since 039): from Near You's reach to `IT_MAP_MAX` (the
  Feed's largest), following the Feed until set; Near You's reach is a setting (`nearRange`, alert range to the Feed's, default
  alert + 5). Rings: standing colour, gang size (1 / 2–10 / 11+). Routes: one per system (BFS, neighbours in index order), hover
  dashed, press kept. One stepper for every range (`RS`, `rsHtml`, `rsPaint`). `intel_map_check.py`.
  047 gave the route planner `INTEL_MAP.band` (CCP's unrounded value, `itMapBand`); since 063 `itRpBand` takes the band from the shown tenth (0.0
  or less null, 0.1-0.4 low, 0.5 up high; the generator asserts it for every system), and since 065a `band` and `itMapBand` are gone.
  v2026.11.04.1 (roadmap/map-ly-hover-plan.md): `INTEL_MAP.p3` holds CCP's 3D positions (0.0001 LY, int24) for the hover's
  "N.NN LY from <you>" (`itMapLy`, `itMapLyText`: rounded UP to 0.01, the owner). Your system: a pin drawn last
  (`itMapPinDraw`), the only filled label (YOU · name), a 1.6 s beacon on its own canvas (`itMapBeacon`; first draw and a jump
  seen while Intel was in front, `it.me.sysAt`; none with reduced motion), the "You" edge arrow (`itMapYouArrow`); the
  crosshair centers at the same zoom (`itMapCenter`); a jump keeps the zoom and centers. `intel_map_you_check.py`.
  Build queue 039 (roadmap/map-look-plan.md, mockup `Claude outputs/map_look_mockup.html`; the owner: "is there any way to make it look
  more alike"): EVE's 2D map. Every system at CCP's position2D through `itMapXY` (one helper, so wormholes can be placed later), one
  scale, k = 1 the whole galaxy; only the reach pushed apart to `IT_MAP_GAP` (12 px) at the start zoom, through a grid (never pair by
  pair: 8-10 s at a 30-jump reach in the mockup); opens on you with a median gate `IT_MAP_START_GATE` (16 px; `itMapStartView`), ⤢ the
  reach (`itMapFitView`). Zoom stages by `itMapGatePx`: dots, circles with the security number (`itMapSecText`) from 34 px, names from
  80 px (`itm.stage`); gates between regions dotted; region names (`itMapRegionNames`) after the system names and giving way to them.
  The filters (`IT_MAP_FILTERS`; `itMapFcol`, `itMapDimmed`; scales `IT_MAP_JUMPS`, `IT_MAP_REGION` by `itMapRegCol`; a column down the left
  since 052; stacked since 058, below): the name line fades by one timeout per press; on a phone one 44 px button opens the
  column. The legend's colour line (`itMapFLegHtml`) is one line of one height whatever is on; a second line lists the Only filters while any is
  on (058, Q14). Past the reach:
  faint, no reports, but hover and press give routes (the owner: "yes"). `mapReach` reads "Map: within". `intel_map_look_check.py`.
  Build queue 043 (roadmap/paths-to-you-plan.md, mockup `Claude outputs/paths_to_you_mockup.html`): the filter Paths to you (last since 052;
  before it Wormholes, its list button `[data-it-whl]` beside it): the galaxy's canvases hidden under an HTML overlay in `itm.box`
  (`itPt`, `itPtPaint`): a top-down tree of every shortest stargate route to you from each system with hostiles, neutrals or kills
  inside the alert range (`it.set.range`, never Near You's), each system a button; no security number; the count a 3 px tag (`.it-kl
  kh/kn`); Camp / ESS / Bubble / kills from Near You's own rules in short form (`itEssTagHtml`, `itGateTagHtml(st, now, true)`,
  `itBubTagHtml`, `itKillBadges(ks, 0, true)`) and, since 045, a short WH / DRIFTER badge (`itWhNear`); a tag never makes a source.
  Written only when its text changes (from itMapDraw and itMapRefresh; ages on `it.drawNow`). Fitted (`itPtFit`, between the filter column and the rail or Near You
  since 052) when shown, when you move, the range changes, the box resizes or Near You opens or shuts, and when the tree grows or shrinks
  unless the view was zoomed or dragged by hand since the last fit (`itPt.hand`; the owner: "paths to you map mode should run "fit" every
  time the layout changes", then "your choice is fine"). `paths_to_you_check.py`.
  Build queue 045 (roadmap/wormholes-standout-plan.md, mockup `Claude outputs/wormholes_standout_mockup.html`), as 058 left it: with the Wormholes
  filter on, each kept hole that matches every Only filter that is on (`itMapWhBoldAt`) gets a bold mark (`itMapWhBold`) and a filled tag (never
  forced over another label); a Drifter hot pink (`--it-wh-drifter` #ff5fbf) with its outer ring dashed (on every filter); a matching hole
  reported within `IT_MAP_WH_FRESH_MS` pulses (`itMapWhPulse`: CSS rings in `.it-map-whp`, transform and opacity, written only when their places
  change, none with reduced motion). 045's step-back of the other reports (faded rings, wormhole-only labels) and its "N wormholes ›" chip went
  with 058 (Q7, Q21c: the match chip). `wormhole_filter_check.py`.
  Tag-only lines (045, the Bubble bug): a line with no pilots whose news is a Bubble, Camp / gate or "at the ESS" (`itTagOnly`) reaches
  Near You as kind 'tag': its own row (no word, no alert, no map ring, never a tree source) or only its tag on a row that exists, never
  changing what that row was reported as (`st.rt`, the newest real report; `itNearDemote` turns a row tag-only once that is past
  "forget reports after"). A bare wormhole line gets no row. `tag_only_check.py`.
  Build queue 044 (roadmap/wormhole-sig-ids-plan.md, mockup `Claude outputs/wormhole_sig_ids_mockup.html`): in a wormhole line only,
  `itWhDetails(W, used)` runs in `itParse` before `itFindSystems` (`p.whd`: signature IDs whole or part, types from `IT_WH_TYPE`, which only
  `tools/gen_wh_table.py` writes, the class, plain life / mass / size); an exact system name, or a dash part a system's name starts with,
  stays a system. `tvWormholes` entries gain `sigs` (≤ `IT_WH_SIGS`, newest first; a part fitting two kept IDs stays its own), `info`,
  Drifter per hole (`dr`, `drN`, `drNoId`; `itWhDrSet` keeps `drifter` for the older page), `goneSig` (× in the list; another line in the
  same second or older can't bring it back; 48 h) and `raws` (≤ `IT_WH_RAW_MAX` lines as typed, each with `set`: build queue 046's
  import reads it). Everything read back through `itWhEntryRead`; new fields only, so the older page still reads the store. The Add form
  is `itWhAddFull`. A mixed system's rings split by kind (`itWhArcs`, `itWhRingDraw`); on the Wormholes filter its boldest mark too (the
  disc's halves, the glowing ring) and its own report ring sits outside the marks (the owner's hand test). `wormhole_sig_check.py`.
  Build queue 046 (roadmap/wormholes-export-import-plan.md, mockup `Claude outputs/wormholes_share_mockup.html`): Export / Import under the
  list's Add form (`itWhShareHtml`, `button.it-whp-xb` with IT_CHEV, one box at a time). The export (`itWhExportObj`, format `{tv:
  'wormholes', v: 1, sys}`) redacts default-deny (`itWhRedact`: itParse(line, null) read whole, a "<a pilot>" in it read as one unplaceable
  word; only placed words kept); hand lines travel as `set` (`itWhSetText`). The import (`itWhImportRead` checks everything, `itWhImportPlan`
  / `itWhMergeOne` / `itWhDerive`): lines matched by redacted text (`itWhLineKey`), your own lines keep 044's newest-wins, a shared line never
  beats a `you` line (a newer one is a `note`, "!"), a value with no line is kept, `goneSig` / `gone` win unless newer, the cap keeps lines
  that decide a detail; names loaded first (`itLoadNames`). Stored: lines gain `n` (repeats, also your own), `k: 'shared'`, `via`; IDs `note`,
  `via`; entries `via`. Imported holes act as Intel's (the owner); titles say "from a shared list" (`itWhByTxt`). `wormhole_share_check.py`.
  052 (the owner: "left click on system name re-centers map on that system containing the wormhole"): each row's system name is a button
  (`[data-it-whgo]`, "Show on the map") doing the search box's pick (`itRpPick`) in the part of the map the list doesn't cover; on a phone
  the list shuts first. `intel_map_layout_check.py`.
  047: the card's redraw takes the map box (and the open Wormholes list) out of the page until `itMapMount` puts it back, so `itRender`
  keeps the list's scroll and puts it back (the owner: "the user keeps losing their place in the list"); focus already followed (`mf`).
  Build queue 047 (roadmap/route-planner-plan.md, mockup `Claude outputs/route_planner_mockup.html`; the owner: "seeing the route in the tool
  doesn't help much if i have to manually set 25+ systems"): Threat Vector's route (`itRpUpdate`, one search from you on (flagged systems,
  EVE's cost, jumps), again only when `itRp.key` changes: your system, Intel settings → Routes (`tvRoute`), the flags; in `itMapKey`).
  Fewest flagged systems first, however long (the owner: "keep my rule"); the destination and you never count; flags (`itRpFlags`) from every
  system Intel holds within "forget reports after": camps, bubbles, hostiles / neutrals (the map ring's side), kills, ESS, your avoid list.
  The cost is CCP's route guide's (exp(0.15 x penalty), into null 2p, low p or 0.90, high 0.90 or p) by the band of the tenth shown
  (`itRpBand`, 063 above; 047 read `INTEL_MAP.band`, never the hundredths: 19 systems showed 0.45 and are low), matched against ESI's POST /route on 40
  routes at the build review. Only the drawn route and the tooltip's route list follow it (`itMapRoute` via `itRpParNow`); every jump number
  stays `itm.D`. The map's search box (`.it-rp-search`, a combobox), a right-click menu
  (`itRpMenuOpen`: no close button, Esc / outside / pick), on a phone the pressed system's tooltip carries the buttons (`it-rp-act`, 44 px).
  Send destination to EVE (`itRpGo`; "Set destination" until the owner's hand test): EVE's route one `POST /ui/autopilot/waypoint` (clear_other_waypoints=true), Threat Vector's route one per jump,
  in order, each waiting for the last, through `esiFetch(…, 'waypoints', {scope: SSO_WP})`; needs the login and Waypoints (`SSO_WP`, the EVE
  tab's "Set my destination in EVE", `tvRouteSend`); without them a note with Continue to EVE, then "press again" (sent only while that switch is on: off with the permission held, a note with Turn it on, and nothing turns the switch on but the person, the owner's hand test; logged off in the game ESI still answers 204 and the game drops it, so known
  logged off (`ssoOnShown()` false) nothing is sent, a note with Retry (`itRp.force`; "Send anyway" until the hand test), and not known the note adds `IT_RP_OFF_NOTE`; Threat Vector's route's note and the Routes box say the game's avoidance list can't be read (`IT_RP_GAME_AVOID`; a game-avoided system stays a waypoint, the hand test); never sent by itself on
  return). A failure stops the rest (ROUTE-01; 403 SSO-07 off; 401 SSO-08). `route_planner_check.py` (stand-in SSO and ESI).
- **The filters stacked** (v2026.11.16.3, build queue 058; Project doc roadmap/intel-map-stack-plan.md, mockup `Claude outputs/stacked_filters_mockup.html`;
  the owner: "i need the ability to have filters from some existing types work together ... so you can sort of stack them on top of each other",
  his answers Q1-Q21): the column in three groups (`IT_MAP_FILTERS[].g`, `.it-map-fsep` between them): Colour, one or none (Security, Jumps,
  Region; the one that is on, pressed again: no colour, `IT_MAP_PLAIN` grey, no number); Only, any number, every one that is on must match and any
  pick inside one counts (Security range and Within N jumps, new, with their settings panel `itMp` / `itMpOpen`, rule B, through `itMapPanel`;
  Intel reports, Kills, Wormholes, Sov upgrades); View (Paths to you; no Only filter applies there, `itMapOnlyOn`). State `itm.st` (`itMapSt`),
  kept in localStorage `tvMapStack` `{v: 1, colour, view, only, secr, near, sovLv, seen}` (`itMapStackRead` checks each field; tvSov untouched).
  The match set (`itMapMatch`: one Uint8Array, again only when its key changes, LESSON #120; `itm.mt` once a draw): a match bright anywhere and
  bigger (1.6 px zoomed out, a quarter zoomed in), the rest `IT_MAP_DIM`, no distance fade on dots (Q5, Q6); only the colour colours a dot (Q3:
  Kills and Wormholes don't); soft colour (`itMapMix`: 45% toward the background zoomed out, a 38% tinted disc zoomed in), a match in full
  (`itMapColRaw`); hostile and neutral rings, the alert glow (half size zoomed out) and your pin never fade (Q7). The legend's second line
  (`itMapOnlyHtml`: "Only N match · …", the count first); the match chip (`button.it-map-mt`, `itMapMtPaint` / `itMapMtGo`, rule A) steps
  nearest first in the part no panel covers. Security everywhere on the map from one function, `itMapSecT` (tenths; LESSON #170; `tools/check_sec_shown.py`):
  since build queue 063 (roadmap/security-shown-plan.md) the table's own tenth, `INTEL_MAP.secT`, which `tools/jump_table_update.py` works out from
  CCP's unrounded value (nearest tenth, above 0.0 and below 0.05 shows 0.1; a halfway value from `SEC_CHECKED_IN_GAME`, else the nearest and named
  in its pull request to check in game); nothing on the page rounds security. Region's colours leave out cyan, amber and the lilacs (Q13). `intel_map_stack_check.py`.
- **Map filters from live data** (v2026.11.23.1, build queue 065; roadmap/live-map-filters-plan.md, mockup `Claude outputs/live_map_filters_mockup.html`;
  the owner's answers: "Switch, default standing", "Show both", "One filter, NPC as setting", "Box per region + search", "Fold the fix in", "ring",
  "More"): three Colour filters, Sov holder (`sovh`), Jumps (past hour) (`jumph`), Kills (past hour) (`killh`), and the Only filter Region pick
  (`regpick`). One reader per kind (L1): `itSovRead` (057's, now keeping every claim in `itSov.info` through `itSovClaim`, every field read
  defensively) and `itLvRead` (`IT_LV_URL`, ESI kind `activity`, "System activity"), each read only while wanted (`itSovWanted`: 057's bridges
  or `itMapLvWant('sov')`; `itMapLvWant`: the live map shows with that colour on, never the Intel example), at most once per Expires, 60 / 120 s /
  5 min after a failure, memory only, asked from `itMapLvAsk` (itMapRefresh, a colour pressed, a microtask after a draw), never a timer. Before a
  read: grey and "no data yet", never 0 (`itMapLvState`); a system missing from the hour's lists is 0. Colours worked out once per read and
  setting (`itMapLvPrep` keyed by `itMapLvKey`, which is in `itMapKey`; LESSON #120): by standing (`itSovSideOf`: sideOf on the holding alliance,
  `itSovSideKey` follows your standings) or per alliance (`itMapGreedy`, Region's method, `itMapRegCol` uses it too; your alliance `IT_MAP_SOV_MINE` green and the rest without greens, `itSovAllCols`, only while it holds a system); `itSovIx` (per read: kinds,
  holders, capitals, same-holder gates). Zoomed in `itSovCircle` (logo from `itSovLogo`, a plain image, ringed in the holder's colour; a failed
  logo shows the ticker), `itSovGatesDraw`, the hover `itMapLvTipHtml`, the legend's "In view" line `itMapHvPaint` (keyed to the view). Q10:
  `itMapNoFade` (no distance fade for the three; `itMapFadeLegHtml` drops the legend's faded / faint). Soft colour `IT_MAP_SOFT` 0.8,
  `IT_MAP_SOFT_IN` 0.62. Settings in `itMp` (`IT_MP_KEYS`; Region pick's list `itMpRegHtml`, Select all with the global checkbox rule's dash for
  `:indeterminate`). `tvMapStack` gains `sovBy`, `killNpc`, `regions` (names; an unknown one dropped): safe both ways. The column in group
  wrappers (`itMapFbtnsHtml`, `.it-map-fg`, display:contents on a wide map with a 44 px column gap for a wrapped column's settings buttons; a
  phone: Colour over View, Only beside, each wrapping, `itMapFlSet` / `itMapFbN`). `live_map_filters_check.py`.
- **Distance** (v2026.11.24.1, build queue 067; roadmap/ly-distance-plan.md, mockup `Claude outputs/ly_distance_mockup.html`; the owner: "Within N jumps →
  Distance (Recommended)", "Only where a jump can land (Recommended)", at the build review "Add 7.5 LY pick (Recommended)"): 058's Only filter
  `near` renamed, a Jumps / Light years switch in its settings (`itMpNearModeHtml`, 065's `itMpRadHtml`); Jumps exactly as before; Light years
  `RS.mapLy` (tenths, 1-200) and quick picks `IT_MP_LY_QUICK` (6 / 7 / 7.5 / 8 / 10, at Jump Drive Calibration V). A match: LY from you rounded up
  to 0.01 as the hover shows it (`itMapLyC`, the one rounding `itMapLyText` uses too; `itMapLyIn`) and landable (`itMapNoLand`: 0.5+ as shown,
  Pochven by region, Zarzakh by ID in `IT_MAP_NOLAND`); the hover's line `itMapLyTipHtml`; the Only line "within 7.0 LY (jump drive)".
  `tvMapStack.near` gains `mode` ('j' | 'ly') and `ly` (tenths, default 70): safe both ways. `ly_distance_check.py`.
- **Sov hubs** (v2026.11.25.2, build queue 068; roadmap/sov-hubs-plan.md, mockup `Claude outputs/sov_hubs_mockup.html`; the owner: "One filter, two
  kinds (Recommended)", "24 h fights, now for hubs (Recommended)", "Fight tags only, filter on (Recommended)", "Every 2 min, raise cap (Recommended)",
  ""SOV 19:45" (Recommended)"): the Only filter `hub` after Sov upgrades. Fight coming up: a fight from ESI's `/sovereignty/campaigns` (`itCamp`,
  `itCampRead`, `IT_CAMP_URL`, kind `sov`; at most every `IT_CAMP_MS`, only while `itMapLvWant('camp')`, never a timer: with Intel stopped nothing is
  read) starting within `hub.fightH` hours (0-48) or under way; Vulnerable: the hub's window (065's `itSov.info` `vw`; `itMapLvWant('sov')` is true
  with Sov hubs on) open now or opening within `hub.vulnH` (0-24); any ticked kind (`itHubAt`, `itHubIx` once per read). `itHubKey` (settings, each
  list there or not, each read, the minute) is in `itMapMatch`'s key and `itMapKey`. Settings in `itMp` (`itMpHubRowHtml`, `RS.mapHubF` / `mapHubV`),
  the hover `itHubTipHtml` (with Sov holder on, 065's window line gives way), the tags "SOV 19:45" / "SOV now" (`itHubTags`, in `itMapLabels`, only on
  matches with Fight coming up ticked), the Only line `itHubOnlyText`. `tvMapStack` gains `only.hub`, `hub`, `seen.hub`: safe both ways. Its icon a hub
  of our own drawing (LESSON #183); the Wormholes filter's icon is the game's wormhole shape, `WH_SWIRL` (defined before `IT_MAP_FILTERS`). `sov_hubs_check.py`.
- **Kill counts by who died** (v2026.11.21.3, build queue 066; roadmap/kill-counts-plan.md, mockup `Claude outputs/kill_counts_mockup.html`; the owner:
  "amber X [N] [N] [N]", "go with A"): a map label's kill tag is the amber ✕, then the counts by who died, friendly, hostile, neutral (`C.kill`:
  `--side-friendly`, `#f08b7e`, `#b9c3ca`), none for a standing with no deaths; `itMapReports` counts `kb` from `st.kills`' `v` (unknown: neutral);
  the hover `itMapKbTipHtml`, the legend "✕ killed: …", both `.it-mkb`; `itMapKey` carries the three counts. `map_kill_counts_check.py`.
  Also 066: every box where one system is typed and added is a `.sys-cb` (`SYS_CB_ATTRS`, `SYS_CB_UL`) with the map search's list, bound on first
  focus (`sysCbBind`, its `data-scope`); a pick fills the box (the owner: "Fill the box (Recommended)"), a name typed in full acts on its first Enter; the shorthand box, paste boxes and the Feed
  search have none. `system_boxes_check.py`.
- **Jump bridges** (v2026.11.16.5, build queue 041; roadmap/jump-bridges-plan.md, mockup `Claude outputs/jump_bridges_mockup.html`; the owner: "add
  jump bridges to the map (as a setting that can be toggled off and on). when turned on, jump ranges will be calculated using bridges. default
  setting will be off.", "ideally i'd like to only have near you not use bridges", at the re-plan "Both count bridges", "Switch governs both; gates
  until 057"): Intel settings → Jump bridges, right after Routes (`itBridgeBoxHtml`): "Use jump bridges on the map" (`bridgesOn`, off
  by default) and a pasted list (`bridges`, `IT_BRIDGE_MAX`), both in `dscanIntel`. His list is alliance data: never in a check, a mockup or the
  repo. `itBridges()` is the one reader (memo on the text and `it.names`): the pair around a separator (`IT_BRIDGE_SEP`, D7), else exactly two
  names; ✓ / ⚠ (one per system, over 5 LY: CCP's type 35841) counted / a reverse line a dim repeat (D6) / ✗; `ends` is `sovBridgeEnds()` (053's
  Jump bridge kind, whatever the switch). `itMapBfs` sets `itm.Dg` (stargates, always) and, while `itBridgeOn()`, `itm.D` / `itm.par` over
  `itBridgeAdj()` (the one place the map's bridge graph is built; 057 filters it there); `itm.jbKey` is in `itMapKey` and in `itMapMatch`'s key,
  and a change searches and lays out again in `itMapRefresh`. `itm.D` (bridges counted): the reach, reports and labels, Jumps from you, Within
  N, the tooltip's "N jumps" (`itMapJbTipHtml`), the search box. `itm.Dg` and `itJumps` (stargates): Near You, alerts, the Feed and its kill
  range (the tooltip's kill-range line too), the alert glow and the Near You fade, Paths to you (D9), Threat Vector's route (by stargate until
  057; the tooltip says "route by stargate" and `itRpTipHtml` compares with `itm.Dg`, D11). Bridges drawn as green curves (`--it-bridge`,
  `itMapArc`) while counted; a route step that isn't a gate is its bridge's curve (D13). The lines button (059, the owner: "button defaults
  to on when jump bridges are enabled ... just shows off state when they're turned off"): `[data-im-z="jb"]` under ⌖ in the zoom column
  (`IT_JB_ICON`, `itJbBtnPaint`), shown only while `itBridgeOn()`; off (`it.set.jbHide`, `itJbHidden`) hides the curves and their hover
  (`itMapPickBridge`), never the counts or a route's bridge step. `intel_bridges_check.py`.
- **The Wormholes tab** (v2026.11.14.1, build queue 048, part 1 of the Project doc roadmap/wormhole-mapping-plan.md; mockup `Claude outputs/
  wormholes_tab_mockup.html` stays with the plan in Project docs until its last part): `#tabBtnWh` right after Intel (`TAB_PANELS`), out of beta
  since build queue 072 (the owner: "remove "beta" tag from wormholes tab."); its name is `CARD_NAMES.whmap`, the label's own text. The chain is `tvWhChain` `{v: 1, sys, links, pos}` (D32: its own
  key, so the older page's `tvWormholes` reader never drops it), keyed by system id, nothing expires (D34). `whSeen(id or Local-log name, t, docked)`
  takes every reading of your system (the Local log in `itTick` and the scan, EVE location in `itGameLoc`): newer wins; a change with a wormhole system
  on either side links it to the last system recorded (the owner), unless EVE's answer says you're docked (a clone jump, a pod death); entering J-space
  switches Intel → Wormholes (only from Intel; elsewhere `data-s="in"` on the button), leaving switches back. EVE location is also read while this tab is
  in front with Intel off (`whLocOn`, D19; since 105 read by the one reader, `chLiveGlHere`). In a hole Intel pauses (113, below; 048's D14 counted
  from your chain's k-space entrance). `INTEL_WH` (its own block after the INTEL TABLES, written only by `tools/jump_table_update.py` from CCP's SDE:
  names, class from the system / constellation / region, effect from mapSecondarySuns): `whTable`. The map (`whPaint` compares a key, LESSON #120;
  `whDraw` on interactions), its corner buttons the Intel map's (D33), the System panel (`whSumHtml`), + Add (`itWhTyOrCls`, `itWhOptHtml`), "Add a system here" on right-click.
  The More menu (`tm*`, D21; since 143 at any width, above). `wormhole_tab_check.py`.
  Build queue 056 (v2026.11.17.1; roadmap/wormholes-panels-plan.md, mockup `Claude outputs/wormholes_panels_mockup.html`; the owner: "Top left, where
  panels are now", "Only working panels", "Yes, a click opens it", "As you left it", "Sheet beside the rail"): the panels sit behind map controls in a
  rail at the map's top left (`whRailHtml`: `.it-map-rail.wh-rail`, rule A by reuse; under the "you're in" line; hidden while the map is empty, the
  owner: "A"; Favorites' star, first since 139, always shows), one per working panel (System now, the ringed planet `WH_SYS_ICON`; Signatures, Routes and Local add theirs in their parts, one open
  at a time). System is `section.wh-pnl#whPnSum` (rule B) right of the rail; a phone: a sheet beside it, the overview and the "you're in" line hidden
  while it's open. A view, not a dialog: no close button, no Escape, only its button shuts it. Kept in `tvWhPanels` `{v: 1, open}` (`whPnRead` /
  `whPnSet`; shut the first time and on anything unreadable). A click on the map never opens a panel (137, the owner: "let the user
  open/close them manually"): only its button, a paste, and for Routes the menu's Pin route / Routes from here; opening moves nothing; `whFree` starts right of it (the whole map under 96 px). Its body is written only while it shows (LESSON #120).
  `wormhole_layout_check.py`.
  Build queue 059 (v2026.11.17.2; roadmap/wormholes-part3-plan.md, mockup `Claude outputs/wormholes_part3_mockup.html`): System's body is Class and
  Statics, Connections, then Signatures. One list builder (`whListHtml`: the bar with "Selected: N of M" and its actions, sort headings with
  `aria-sort`, rows selected like the map, the signatures' in-place edit row, the confirm piece `whAskHtml`) serves Signatures and Connections. Signatures:
  the Probe Scanner's paste (`whScanRows`, every row with an ID, anomalies too) into the system in focus; Lazy update (off by default) removes the
  missing only after a question; one-step Undo in memory; the game's icon shapes redrawn (`WH_SG_ICON`), the game's signal bands as colours.
  Connections: this side's ID per end in `tvWhEnds` (`whSide`; an old single `sig` is "side not known"), colour by mass, EOL mark, →. Every
  deletion asks first. The map: each side's ID in the gauge's hover card (since 099; 059's end marks, `whEndMarks`, went). The
  empty-space menu: Select all, Remove all with a verify step (locked kept). Share beside + Add (046's boxes, `itWhShareHtml('chain')`): `{tv:
  'wormholes', v: 1, sys: [], chain}`, `#wh=` links (deflate-raw, at most `WH_LINK_MAX_CH`), the import checked and merged only on the press
  (`whChainMerge`). New keys, each safe both ways: `tvWhSigs`, `tvWhEnds`, `tvWhSecs` (never `tvWhChain`: `whRead` rebuilds from known fields).
  `wormhole_sigs_check.py`, `wormhole_ends_check.py`, `wormhole_chain_share_check.py`.
  Build queue 051 (part 2, v2026.11.15.2; D25, D26, D34): the system menu (`whMenuOpen`, `.wh-smenu`, role menu, no close button) on a right-click
  or a 0.55 s press and hold on a system (empty space keeps "Add a system here", `.wh-hmenu`): a status as the box's border (`WH_ST`, tokens
  `--wh-st-*`, named in the menu, the System panel's tag and the box's hover card; since 099 a wash with its icon, not a border), a tag (`WH_TAG_MAX` 8; on the map in the page's tag
  look, the owner: "the page's"), Lock (`whLocked`: no drag, alone or in a group; Rearrange keeps it; `whRemoveSys` refuses with `WH_LOCKED`'s
  words), the copy icon after its name (141; refused, the name itself is the selected box), Remove. Kept in their own key `tvWhMarks` (`whMkRead` / `whMkSave`; part 1's `whRead`
  rebuilds systems from known fields), a locked system's place there too (`whAt`). A press and hold that opened a menu cancels its touchend
  (LESSON #167). The map's height (`--whH`) is worked out before the empty map returns, so the empty map is as tall as the full one (the owner).
  `wormhole_menu_check.py`.
  Build queue 061 (roadmap/wh-statics-plan.md, mockup `Claude outputs/wh_statics_mockup.html`; the owner: "i need you to find a way for us to know what
  a j-space systems's statics are when the user enters one"): every wormhole system's statics from Wanderer's community list (MIT), `INTEL_WH_STC` in its
  own block after the wormhole table, written only by `tools/gen_wh_statics.py` (every record checked; matched by system ID; the jump-table workflow's
  job wh-statics twice a day), never a field of `INTEL_WH` (`jump_table_update.py` rebuilds and compares that whole). `whTable` uses it only while its
  `n` and `of` (FNV-1a of `INTEL_WH.sys`, `whFnv`) match. `whStcOf(n)` is the one place that decides: what you typed (tvWhChain, unchanged), else the
  list's, never saved, shared or exported; the System panel's note (`whStcNoteHtml`, `WH_STC_NOTE`), the map box, typing (`whStcPaint`: an empty field
  shows the list's again). Chips and the map box in class order (`whStcSort`, `WH_STC_ORD`); a chip's hover adds CCP's lifetime and masses
  (`whStcLifeTxt`, `IT_WH_LIFE` from `tools/gen_wh_table.py`; the owner: "CCP's numbers"). + Add's type field
  suggests the system's statics, then K162, then the rest (`whTyOptsHtml`; + Add follows Linked to, `whAddTyList`). `wormhole_statics_check.py`.
  Build queue 062 (v2026.11.20.2; roadmap/wormholes-part4-plan.md, mockup `Claude outputs/wh_part4_mockup.html`): the Routes panel, the rail's second
  button (`data-wh-rp="rt"`, `#whPnRt`, `WH_RT_ICON`; `tvWhPanels.open` 'rt', one panel at a time; `whFree` reads the open one). Rows (`whRtRows`): Home
  (the Home status), nearest highsec, nearest lowsec (none for the band you're in), then the pins as pinned (`tvWhRoutes` `{v: 1, pins, short}`, at most
  `WH_RT_MAX`; typed, or the system menu's Pin route / Routes from here). One search (`itRpSearch`, split out of `itRpUpdate`: 047's order and cost, so the
  two never drift) over the map table plus your chain's J-space systems (`whRtGraph`; holes both ways, J-space as nullsec in Safer), again only when its key
  changes. A strip of squares a jump (`whRtStripHtml`: holes round, J-space `--it-wh`, flagged underlined); hover, focus or a finger along it shows one
  line (`whRtTip`: a hole's ID and type only when recorded, never "ID not known") and glows the route on the chain map (`whRtGlow`, `whRtOver`, the EXIT
  pill). A row's arrow sends its system to EVE (137, below). Signatures' Type sort (`WH_SG_TY_ORDER`, `o`, `sv: 2`); effects with CCP's numbers
  (`IT_WH_EFF_MOD` from `tools/gen_wh_table.py`, the beacon's class `INTEL_WH.effc` from `tools/jump_table_update.py`; `whEffLines`, none guessed for
  shattered and Drifter systems; build queue 093, roadmap/wh-effect-colours-plan.md, the owner: "effect values should be green for bufffs and red for debuffs": each
  number green when it helps your own ship, red when it hurts, the sign kept, `WH_EFF_LOW` the seven smaller-is-better lines, `whEffGood`); k ↔ J jumps add Intel's hole (`itWhJumpAdd`, `jw`, `tvWormholes.auto`; LESSON #175); the chain's k-space ends no
  longer go on Intel's map (build queue 066, the owner: "B: chains off Intel's map (Recommended)"; `itMapWh` draws Intel's own entries only). `wormhole_routes_check.py`, `wormhole_effects_check.py`, `wormhole_autoadd_check.py`.
  Build queue 137 (v2026.12.29.5; roadmap/wh-route-send-plan.md, mockup `Claude outputs/routes_from_wormhole_mockup.html`; the owner: "if there are multiple, it
  would use the shortest route."): anything that sends a destination or draws a route through the chain uses one rule. `whRtFind(from)` is the one search
  (gates, bridges in use, the holes of the map in front; kept until its key changes, `n` names it), `whWay(id)` the way from where you are, cut into stretches
  of gates (`parts`; `send`'s `legs` are what EVE gets: from a wormhole from the exit on, from k-space to the entrance). `itRpSecHtml` draws the send items in the
  system menu, a Routes row's menu (`ctxMenuOpen`'s `o.way`) and, in a wormhole, Intel's; `itRpClick` answers them anywhere; `itRpGo(mode, i, id)` with an id sends by the
  way; the note shows on the map it was sent from (`itRp.at`). Intel's kept routes last through a move and go on arrival (`itMapDrop`, from `whSeen`); `itm.via` holds those
  sent through the chain; `itMapEnds` draws the destination, ENTRANCE and EXIT, `itMapHoles` the dots. Intel draws before the Wormholes part of the script has run: ask `itInJ()`, not `whInJ()`.
  **Holes at their end are always said** (the owner: "we should always identify connections that are EOL or likely gone."): `whHoleMark(l)` ('eol': 4 hours or less, 'gone') is the
  one test; anything new that shows or crosses a connection says it. `wormhole_route_send_check.py`.
  Build queue 113 (v2026.12.30.1; roadmap/own-map-recording-plan.md, mockup `Claude outputs/own_map_recording_mockup.html`; the owner: "just turn off the intel
  specific features while the user is IN j-space"): `itInJ()` is the one question "is Intel paused?" (never in the example's sandbox, nor once You became another
  character not read yet). In a wormhole `itMySys()` is null: no alerts, Near You, jump counts, Paths to you or kill reads (`kf.paused`; read on afterwards as
  history), reports still come; the map is 110's galaxy with an EXIT tag on each k-space end of the chain in front (`itMapExits`; never the pin), or the drawn
  route when there is one (`itMapStartSet`). Anything new that counts from you works with no system of yours. **Recording:** with a shared map in front jumps go
  only to it unless "Record jumps on my own map too" is on (`tvWhRecOwn`, off by default); one it can't take is saved nowhere and `shMiss` says why. The page
  opens on the last map in front (`tvWhFront`, `shFrontOpen`). `intel_in_wormhole_check.py`, `own_map_recording_check.py`.
  Build queue 063 (the owner: "Only one Home: setting Home on a system clears it from the other, with a line saying so."): one Home (`whHomes`). Setting
  it clears the rest (`whHomeOthersOff`, `whHomeLine`); an import never replaces yours (`whChainMerge`: "do not overwrite the existing home."); two or
  more (saved by an older page, or a shared chain's taken while you had none) are settled by `whHomeOne`: the fewest jumps from where you are by the
  Routes panel's neighbours (`whRtNb`) keeps it, nothing changes while where you are isn't known, a tie or none reachable the lowest ID; its line waits
  for the tab (`whMsg(t, true)`). Also 063 (the owner: "Fresh start (Recommended)"): `whSeen(id, t, docked, who)` carries the reading's pilot (`it.me.id`
  for the Local log, the login's id for EVE location); a reading for another pilot, or the first after You becomes another character (`whYouNew` from
  `itMeSync`, by id: a character's log ↔ the login's stand-in isn't a change), is a first reading, whatever its time: no connection, no Intel entry.
  Build queue 105 (F5, G1): an EVE location reading that came late after the one before carries `cut` (`whSeen`'s 5th argument): a first reading
  when nothing newer came since; a Local log line keeps its rule. `wormhole_home_check.py`, `characters_track_check.py`.
  Build queue 070 (v2026.11.23.2; roadmap/hole-mass-plan.md, mockup `Claude outputs/hole_mass_mockup.html`; the owner: "we want simple, clear steps
  that will allow you to quickly identify how best to reach the hole state that is desired"): Mass on the toolbar (`data-wh-pop="mass"`, its
  `.wh-pop` drawn by `hmPaint` from `hmState()` = `whS.hm`; ⓘ `whmap#mass`). Ships are saved fits (their masses from the fit's `estimate.mass`,
  the ZPME mode by `estimateHpAndDps` with it set active) or typed hulls (`getType`; Intel's `itShips` names), up to `WH_MASS_MAX`, kept in
  `tvWhMass` (new key). The holes still possible are boxes `[total, left, half-widths]` (`hmPoss`, kept by `hmBoxSays`, LESSON #177); a safe plan over 30 min offers the faster jump with its odds, never picked for you (`st.fast`, `hmSlow`, `hmWaysOf`, LESSON #178); `hmNext`
  picks a group (the way back counted, the finisher held, polarization), `hmApply` takes an answer; answers set the connection's Mass, Undo puts
  it back; It's gone asks before `whLinksDel` (the System panel's delete too). The phone toolbar wraps (44 x 44). + Add's Linked to is built by
  `whAddLinkList`, on opening and after every Add (070's bug). `wormhole_mass_check.py` (the steps replayed against holes, the exact range).
  Build queue 078 (v2026.12.03.4; roadmap/mass-redesign-plan.md, mockup `Claude outputs/mass_redesign_mockup.html`, layout F; the owner: "really focus
  on making the UI clean"): only the drawing changed (`hmNext`, `hmApply`, `hmPreview`, `tvWhMass`, `tvWhMassRuns` as they were). A run: the pinned
  line with Undo and More… (the shared `ctxMenuOpen`: + Finisher, Ship lost, Change, Start over, Saved Runs, Delete this run; the popovers' outside
  press skips `.ctx-menu`, LESSON #188); the gauge (`hmGaugeHtml`: Gone left, Fresh right, < 10% / < 50% / > 50% at 10 / 40 / 50% of the width,
  rows Now, After, Return as markers, by each possible hole's own total); the status line; one step card (`.hm-now`, its edge in the verdict's
  colour) or two way cards side by side (`hmWaysOf`: the faster step in use, a faster step whose plan is faster (`hmFaster`, D16), or a finisher
  that could go safely; never one inside the other); the answers Gone, < 10%, < 50%, > 50% in Show Info's colours (the owner's exception to rule A)
  with the next jump under each; Details and Steps so far folded. The setup's choices are `.dmg-seg`, the Finisher a `.dmg-chip`, the estimate
  before you start (`hmPreHtml`). "> 50%" is cyan in the panel and the connection list (D17). A phone's sheet is 90% during a run (`hm-run`).
  Build queue 085 (v2026.12.08.1; roadmap/mass-done-plan.md, mockup `Claude outputs/mass_done_mockup.html`; the owner: "Done", "back to empty",
  "add the ability to pin runs"): a finished run's end card is Done (`hmDone`, `.mys-primary`) · Pin · Delete this run; Done closes it (kept in
  Saved Runs), keeps the ships, the Hole picker on "Pick a hole" (`hmPicking`: no Type box; ended by a pick, `hmOpen` or `hmRunLoad`), Saved Runs
  folded; More… on a finished run says Done for Start over. A pin is `pin` on the run in `tvWhMassRuns` (`hmRunPin`; `hmRunSave` takes it from the
  stored copy). Saved Runs: Pinned (n) by type A to Z then newest, then Other runs; each row's text a toggle unfolding its result and steps
  (`hmRunRxHtml`, `H.rx`, panel state only). `wormhole_mass_check.py` (`done_cases`).
  Build queue 088 (v2026.12.11.1; roadmap/mass-saved-runs-plan.md, mockup `Claude outputs/saved_runs_mockup.html`; the owner: "what if we treated the
  panel like two tabs? new run vs saved runs?"): two tabs under the heading (`hmTabsHtml`, the losses tabs' `.subtab-btn`; New Run, This Run while a run
  is open or changed; Saved Runs with its count; `H.tab`, memory only, ←/→). Saved Runs is a list like Signatures (`hmSavedHtml`: `hmBarHtml` with
  select-all and Open / Pin·Unpin / Delete as `button.wh-lib`, the delete question in the bar; sections Pinned and Other runs by `whSecHeadHtml(…, hm)`;
  rows `.hm-rr` picked by whLPick's rule, `hmRowPick`, `H.sel`). The pinned line's actions are icons (`hmIconsHtml`, named by `aria-label`; More… went);
  Done and Delete this run also under a run under way (`hmClose`: kept, marked `shut` in `tvWhMassRuns` so `hmOpen` doesn't reopen it; Open clears it,
  D17); a finished run's pin at its end card's top right (`hmEndPinHtml`). Redo (`hmRedo`, `H.redo`, memory only) holds only while the run and its log
  array are the ones Undo left (`hmRedoOk`). `wormhole_mass_check.py` (`saved_cases`; `more()` presses what More… held, by name).
  Build queue 136 (v2026.12.29.2; roadmap/mass-cheat-sheet-plan.md, mockup `Claude outputs/mass_plan_mockup.html`; the owner: "just present the user w/
  the cheat sheet for the connection type they choose"): a Cheat Sheet tab between the two (`HM_TABS`; "tab titles should capitalize each word"): jump
  counts for a fresh hole by total mass (`HM_SHEET`; One pass, `HM_PASS`, only where it crits in fewer jumps or closes more often), battleships only. Its own type (`H.qt`) never changes New Run or a run; it
  follows New Run's type when that changes (`hmSheetSync`); its button goes to New Run (`hmSheetGo`). **Never change a count or a percentage by hand:**
  change it, run `mass_sheet_check.py` (it plays them) and `roadmap/mass-cheat-sheet-mockup/one_pass_check.py`, take the percentages from them. Under
  the type on both tabs, the hole types by total mass, lit if they can be in the system in focus (`hmTypesHtml`; New Run's also by the connection's far
  side and the ships' mass; `whTyRowOf` is any system's row). Only the possible ones, none faded, until Show all (`hmTypesAll`, off at first, one
  switch for both tabs; mockup `Claude outputs/show_all_mockup.html`). A filled chip means picked, a static only says "static" (141). Under 600 px the sheet fills the screen (`.hm-sheet`, `--hmTop`).
  Build queue 091 (v2026.12.11.2; roadmap/sig-paste-plan.md, mockup `Claude outputs/sig_paste_mockup.html`; the owner: "can we get rid of the input box
  and treat the list area like it's the input itself?", "support ctrl+a, ctrl+c, ctrl+v"): Signatures has no paste box. Ctrl+V anywhere on the tab outside
  a text field, a menu or a dialog (`whKeyOff`) reads a Probe Scanner list into the system in focus (`whSgPaste`: the System panel opens, a folded section
  unfolds; text that isn't a scan says so only in the Signatures section, elsewhere it's left alone); 059's wrong-system warning is the result line's `away`.
  Ctrl+A / Ctrl+C in `#whPnSum`'s lists only (`whKeyList`), Ctrl+Z undoes the last paste (`whWireKeys`). Phones: the Paste icon (`WH_LI.paste`, an act's
  third item "always on"), `navigator.clipboard.readText()`; refused, the old box as the fallback (`P.fb`). An empty system is a focusable paste area
  (`whSgDropHtml`). Picking rows is one rule, `whPickRule` (whLPick and hmRowPick): Shift+click a range in the shown order from the anchor (`P.anc`,
  `H.anc`), Ctrl+Shift adds it, Ctrl/Cmd toggles one; a Shift mousedown on a row selects no text. `wormhole_sigs_check.py` (`key_cases`, `range_cases`).
  Build queue 095 (v2026.12.12.3; roadmap/conn-menu-plan.md, mockup `Claude outputs/conn_menu_mockup.html`; the owner: "we need to add the ability to edit
  connection properties directly by right clicking the connection", "Count down from when set", "Grouped into four", "Hot pink"): a right-click on a line (a
  0.55 s hold on a phone; boxes first; `whLinkAt`, `WH_LN_HIT` 8 / 14 px) opens its menu in the system menu's element (`.wh-smenu.wh-lnm`, `whLnMenuOpen`,
  `whLnAct`, `whS.lnMenu`; the line glows meanwhile): the Mass icon (`whS.hmWant`, read by `hmOpen`) and the page's × (an exception to 051's "no close button"
  for this menu only, the owner), Life (seven values: `lt1h`, `eol`, `lt4h5`, `lt12h`, `lt16h`, `lt1d` (< 24 h), `lt2d`), Mass, Ship size (the Mass
  panel's rows, `hmSegBtnsHtml` with `hmSegAttrHtml`), Drifter, Remove (asks). Life is stored with when it was set (`l.lt`, ms) and shown everywhere as the
  value now (`whLifeNow`; `whLifeSet` is the one writer: a life with no time drops the old one); the line's dash by the value now (`WH_LN_DASH`: dots, short,
  long, solid), a Drifter diamond in `--it-wh-drifter`; the tab's tick repaints only when a value now moved (in the draw key). Snapping (section 13): Wormholes
  settings › Map › Snap to the grid (`tvWhSnap`, on unless a stored `false` since 141, `whSnapOn`): a drag's grabbed box's top-left steps on `WH_GRID` (24), the group by the same
  amount, Alt moves freely; while on, the tree uses `WH_SP_GRID` (`whSp`) and rounds its places (`whGridPt`). `wormhole_lines_check.py`.
  Since 139 it opens against the map's right edge under the toolbar (the owner: "aligned right so you can see more of the map and the warnings"), at the left when the
  connection's own gauge would be under it (`whLnSide`), on a phone where it was pressed.
  Build queue 141 (v2026.12.30.2; roadmap/conn-type-picker-plan.md, mockup `Claude outputs/connection_menu_mockup.html`; the owner: "set the type of a
  connection with a click ... no drop down"): this menu is the one place a connection is edited (the list's pencil opens it, `whLnMenuBy`). A block a side
  (`whLnTysHtml`, `whTyOut`: the codes that can be there and lead to the other side's kind), one press sets both (`whLnTy`), and its ID box (`whLnSig`: only a
  box that was changed is written). **A side's type is read through `whTyAt` / `whSideAt`, never `whSide`,** which is for IDs (an end with none would match
  every scan). Size from the type when none is set (`whTySize`). Left to right 225 / 216 apart; the direction judged by `WH_SP_FIT`. `wormhole_types_set_check.py`.
  Build queue 140 (the same version and mockup; roadmap/roll-check-plan.md; the owner: "automatically show who would be cut off", the word "stranded"): who
  loses their way back if a hole closes, always shown: first in this menu, under Mass's Hole picker, in a run's pinned line, and on the hole's line on the
  map. `whStrWork` is the answer (stranded: no way home by live holes alone, a way by stargates said with its jumps, v2026.12.31.1; no bridges; k-space counts only at a live hole: **a new kind of way between systems must decide
  whether it counts here**); `whStrRef` your side (Mass: End up in; the menu: the selected system first, then where you are, v2026.12.30.3); `whStrState` its colour and words (red only when it can close now; 0 gray, never green, "known" always said);
  `whStrSync` writes only its own boxes (`data-wh-strb`) after a draw or a tick: anything that redraws the panel or the menu calls it before it puts the
  scroll back. Other members with no place are never named; nothing is asked, stored or sent. `stranded_check.py`.
  Build queue 099 (v2026.12.13.2; roadmap/wh-map-look-plan.md, mockup `Claude outputs/wh_map_look_mockup.html`; the owner: "let's plan the UI changes
  with the latest wash+emblem design and queue it.", at the review "3 px, keep outline (Recommended)", "All four as shown (Recommended)"): the map's
  look. `whCardDraw` draws a card: J-space neutral, the class word in its ramp colour (`--wh-c1`..`--wh-c6`, `WH_CLS_INK`, `whClsInk`; C13, Thera,
  Drifter `--it-wh`), row 2 the statics as coloured text on a 20% tint; k-space and the specials a 4 px bar, no wash; a status a wash with its icon
  (`whStIcon`), never a coloured border; your tag on a tab across the bottom edge on the half no line leaves from (`whExits`), 3 px corners; the
  padlock bottom right; four brackets round the focus; far out (`WH_FAR_S`) tiles you can read. Pilots: a tab above the card (`whPilTabs`: cyan
  with you, else `--st-online`). A gauge on each line's middle (`M.gauges`): a ring of 24 h by hours left, a glow past it, the size letter, mass as
  the face, the Drifter diamond. Defaults worked out when drawn, never stored: life (`whLifeOf`, `whLifeDflt`: a type at an end, else
  `whLifePair` over `IT_WH_TYPE` + `IT_WH_FROM`) and size S to a C13 (`whSizeOf`); half strength, said in the card. Probably gone (`WH_STALE_H`)
  faded and dotted; the way from Home to the focus glows (`whHomePath`). Hover cards (`whCardShow`, `whSysCardHtml`, `whLnCardHtml`) in `.sh-pil`;
  a tap on a gauge shows its card (`whGaugeAt`); the draw key moves a quarter hour (`whLifeKey`, LESSON #120). Shattered (D14-D17): `INTEL_WH.sh`
  from CCP's planets (`tools/jump_table_update.py`), `whShattered` (C13 always, C1-C6 by the table, never Thera; a table without it marks C13
  only), the purple bar, `whShLine` in the card and the System panel (`whShRowHtml`). Drifter cards by `WH_DR_SHORT`. The ⓘ key draws its icons
  on opening (`whLegPaint`). The Connections list's name span is `.wh-lnnm` (`.wh-lnm` is the line menu's alone, so it scrolls).
  `wormhole_look_check.py`.
  Build queue 106 (v2026.12.15.1; roadmap/combat-sites-plan.md, mockup `Claude outputs/combat_sites_mockup.html`; the owner: "information on combat
  sites by wh class > site name ... dps/tank required ... a "triggers" view"): Sites on the header after Types (`data-wh-pop="sites"`, `WH_CS_SVG`), a
  `.wh-pop` by class C1-C6 (opens on the class in focus, `whCsFocus`), each class's 4 combat, 2 data, 2 relic sites; Site view (hardest wave, reps to
  break, HP, blue loot, Your DPS per class in `tvWhCsDps`) and Triggers view (kill order `whCsOrder`: scram, web, neut, then remote repairers, then
  damage; the trigger last). The figures are worked out on the page (`whCsWave`, `whCsSite`) from `data/wh-sites.json`, fetched once on the first opening
  (`whCsLoad`, the one same-origin fetch: connect-src `'self'`; WH-07); the file is made only by `tools/gen_wh_sites.py` from the hand-kept
  `tools/wh_sites.txt` (players' wave reports adapted from the EVE University wiki, CC BY-SA 4.0, NOTICE.md) and CCP's Sleeper stats, never by hand.
  `combat_sites_check.py`.
  Build queue 121 (v2026.12.21.2; roadmap/combat-sites-d3-plan.md, mockup `Claude outputs/combat_sites_applied_mockup.html`,
  both builds in one; the owner: "both great ideas", "i agree with all 10 choices."): the fit check's damage on you is what lands. The data file's `a` per
  Sleeper (`gen_wh_sites.py`, `ship_rules`; without it: raw) feeds `npcMe` (your speed and signature under the living webs and scrams, afterburner on, MWD
  off), `npcLands` (one Sleeper from its orbit, 12 directions averaged) and `npcInc`: pyfa's own formulas, no PYFA CORE change; kept on `you.memo`. Wave lines
  give both numbers ("about N lands on you" / "all of it lands", from 97%), `npcBare` / `whFcBareHtml` name the ships your guns (or missiles) barely hit,
  `whFcReady` takes the drugs in cargo for this guide only on a copy of the fit (`chgEngineOptions`, LESSON #209) and gets the ammo aboard. Names ending in "s" are buttons too: hand `npcLinkHtml` the plural. `combat_sites_fit_check.py` (a Python port of pyfa's formulas).
  Build queue 122 (v2026.12.22.1; the same plan, its section 0 first; the owner: "make this a setting", "the trigger only means killing the LAST of that type", "be
  careful about putting any complex timing into a plan", "called out properly as not being in the fit you provided"): your damage is what lands too (`npcHit`), and the kills
  go event by event (`npcFight`): guns on the ships your smartbombs don't reach, bombs on every ship in reach at once (`npcBombOn`; the capacitor only while one is there),
  remote repairs shared, the last trigger ship after everything else, bombs held when they'd kill it. The capacitor takes the ammo named (`npcGunSi`, the engine's own
  `wpCapNeed`). Triggers has Kill order "For your fit | Standard" (`whFcOrd`, `tvWhCsOrder` `{v: 1, ord}`): `npcSite`'s mode 'fit' changes a wave only by `npcWorth` (another
  result, or over 10% sooner), over 5 lines by the shorter search (`npcBestOrder`); a data-file `whole` wave ("K:" in `wh_sites.txt`) keeps all its triggers for last. Ammo
  per wave (`npcAmmo`); ammo not aboard after the result is on the screen (`whFcBring`), amber "Not in your fit", never in the verdict, times or "Ammo:", its lookups
  through `whFcLook` only (what isn't kept, not while ESI is down or asked to wait, the first refusal stops them: WH-08). No timing: no health level, no seconds.
  Build queue 120 (v2026.12.21.1; roadmap/npc-view-plan.md, mockup `Claude outputs/npc_view_mockup.html`; the owner: "anywhere the npc is named", "Panel over the
  page (Recommended)", "Show the chance (Recommended)", "leave it out"): an NPC's name opens its details, site-wide. A name of a category 11 type is
  `npcNameHtml(id, name, isNpc)` (`button.gd-go`; structures and players' ships stay text), one inside a sentence `npcLinkHtml(text, ships)`: any new line that
  names an NPC goes through one of them. One panel over the page (`npcOpen`, `.npc-v`, in <body>: rule B's look, a sheet on a phone), read on the press from
  ESI's type answer (`npcRead` by `getType` / `getGroup`; at most 3 requests, one try a press, never a timer), drawn with the Fit Analyzer's builders from
  `npcEst` (`f.npc`, an EWAR entry's `m.npc`). `NPC_EW` holds every EWAR effect: a chance of 0 is left out, one not given is said (LESSON #208). Escape
  (a window listener), × or a press outside closes only it, never the Sites pop-up under it; the focus goes back to the name. `npc_view_check.py`
  compares every NPC in CCP's data.
  Build queue 134: a Drifter's name in the overview isn't its type's (`NPC_PILOT`, players' names, by type id): shown in the Sites guide and under the panel's heading.
  Build queue 111 (v2026.12.16.1; roadmap/wh-bookmarks-plan.md, mockup `Claude outputs/bookmark_chips_mockup.html`; the owner: "how about showing the
  bookmarks on hover?", "i dont want a +1, i want to see the statics", "The selected system", "24 hours (Recommended)"): a system's bookmarks, pasted with
  Ctrl+V from the game's Locations window (`whBmParse`: after a "." the letters may stand before or after the class, else they come first; a list with
  nothing to read is answered, LESSON #201; a scan is never read as one) into the selected system, else the one you're in, never a guess
  (`whBmPaste`). Kept as `{sig, to, type}` only, never the label, in `whS.bm` (`tvWhBms`; a shared map's `bms`, ops `bm` / `bm-`, wire version still 3)
  for `WH_BM_MS`; the next paste replaces the list, Ctrl+Z puts the last one back with its own time. Drawn from `whBmView` alone: a bookmarked static
  outlined in its colour, "+N" on a tab at the card's top right (`whBmTab`) for the other holes whose 3 letters aren't on a connection end yet, the hover
  card's rows, the System panel's Bookmarks block (its trash button asks first). `whBmKey` is in the draw key. No "→" before the statics, so three fit
  beside the lock. `wormhole_bookmarks_check.py`. Rode along, build queue 103 (roadmap/mass-fixes-plan.md): `hmNext` counts a way home that closes the hole
  (no ZPME round trips at the end of a roll), and `hmFinLess` sends a finisher when nothing is safe and it is at most half as risky.
  Build queue 135 (roadmap/mass-faster-cold-plan.md): the faster way (`st.fast`) sends its hot ships cold when that is less likely to strand one, still with a
  risk and never into ZPME (`coldFirst`, "Out cold first" on its card): no offer may be likelier to strand a ship than the same ships sent
  colder, unless the colder trip has no risk at all (that is the safe step's) or needs a ZPME.
  Build queue 073 (v2026.11.26.2; roadmap/wh-tree-layout-plan.md, mockup `Claude outputs/wh_tree_mockup.html`; the owner: "ideally, i'd like to be
  able to move a system w/out it automatically moving any others"): a tree per chain from Home (else your first k-space entry; `whLayout`, Home first,
  a parent centred on its children); placed systems (moved, locked or pinned) never move, every other one grows from the nearest placed system above
  it, however many jumps (`whPlaces`, free rows on a grid, `WH_SP`); a drag pins what the move itself would shift (`whTreePin`: two layouts at the
  release, pins in `tvWhChain.pos` like moves, Rearrange drops them); the direction by fit (`whTreeDir`, `WH_FLIP` 1.25, `M.dir` in memory, `M.dirNew`
  from Rearrange; since 074 only chains with a system the page lays out count, and take rows: a landmark set aside, connected to nothing, doesn't turn the tree); a new system you caused (a jump into it, + Add) out of view: `whS.showNew` run by whPaint (`whShowNew`: zoom out to `WH_FLOOR` 0.7,
  then pan), held with "you moved" while a drag or a pinch is under way. `wormhole_tree_check.py`.
- **Shared wormhole maps** (v2026.12.11.3, build queue 090, delivery 1b; Project docs roadmap/shared-maps-1b-plan.md and shared-maps-1a-plan.md,
  mockup in the Project's roadmap/shared-maps-mockup/; the server is `server/`, 089; the owner: "Kept apart, switch between them (Recommended)",
  "Read-only until back (Recommended)", "Local logs now, logins later (Recommended)"): the Wormholes map's top left is the map's name as a button
  (`.wh-mapb`, Maps: your map, your shared maps, those your lists let you into from `/maps/mine`; New and Join as header icons) and, on a shared
  map, who's on (`.wh-whob`, the map's panel: Live, On now, the access list, the invite link and ⋯ with Leave and the Admin's Remove all and
  Delete, each asking first). The old context line (`whCtxHtml`) is gone (the owner: "this is not helpful and it just takes up space"). So:
  - **Kept apart:** one state in front (`whS`); `shSwitch` swaps it whole, your own map aside in `sh.aside`. The four save functions (`whSave`,
    `whMkSave`, `whSgSave`, `whEndSave`) write your own map's keys only while it's in front; with a shared map in front they call `shEdited`,
    which diffs the wire copy (`shToWire`, `shDiff`) into the server's ops, or, read-only (offline or a Viewer, `shRo`), puts the map back with
    one line. Since 113 your own map gets no jump while a shared one is in front, unless its switch is on (`shOwnOff`; `shOnOwn` writes it). Each shared map's copy is
    `tvWhSh:<id>`; your maps `tvWhShList` (`left`: maps you left, not offered again until their link is opened); `tvWhTrack` the Track switches.
  - **The server:** only `SH_HOSTS` (the test Worker for http://localhost:8000, the live one for threatvector.space; neutral workers.dev names:
    never an address with a person's name in the repo). Every request through `shFetch` (that host, no cookies or referrer), called only from
    `shAuth`, `shMine`, `shCreate`, `shDelete`; the EVE token only in `/auth`'s body, every other request a single-use ticket; one WebSocket,
    from `shConnect`, subprotocols `tv1` and `tk.<ticket>`, only for the map in front (`check_request_gates.py`). The CSP's connect-src names
    both Workers, https and wss. Everything that arrives is checked again (`shCheck`: the server's own field rules) before it's drawn; names go
    through `escapeHtml`. Reconnects wait 2, 4, 8 ... 60 s ±30% (`shRetry`); `hello` carries the last seq; 4003 refused (its reason first),
    4004 deleted (the map leaves this browser). Errors WH-02..06.
  - **Your characters** (the profile's Characters tab, `shCharsHtml`; the owner: "Every Local-log character (Recommended)"; since 097 the
    saved logins first): a Track switch per character; a tracked one's jumps (`shTrackTick`, read like Intel's logs, also with Intel off) go
    to your own map and, as ops, to the shared map in front when that character is on it (107); where they are goes to it as `here` (never stored). Remove (the trash button)
    and Revoke all ask first, then revoke at CCP (`chRemove`, `chRevokeAll`), stop tracking and send a `here` without them; EVE's
    authorized-apps page is linked. Switching the selected character reconnects the map in front as it (`chUse`, a new ticket).
  - **Pilots in a system:** the server's `here` as the pilots tab above a box (`whPilTabs`, 099), the system's hover card's rows (`whSysCardHtml`,
    the canvas's own title never set) and the System panel's Pilots here (`shPilSecHtml`).
  - **Online pilots only** (v2026.12.12.1, build queue 092; roadmap/online-pilots-plan.md, mockup `Claude outputs/online_pilots_mockup.html`; the owner:
    "default should be set to online only"): a `here` entry may carry `on` (boolean) and `at` (ms, within the last hour, up to 2 minutes ahead; the
    server drops anything else, never refuses); `here()` keeps the newest `at` per pilot, a tie to the entry that knows `on`. The page sends `on`
    for every tracked saved character whose online answer from the reader (`ch.live`, build queue 105, F6) is under `SH_ON_FRESH_MS` old (5 min,
    `shOnNow`; none during EVE's downtime with ESI down); a character known only from a Local log is unknown; a logged-off character's place is sent only with
    the map's own switch on (107, G7; `shHereOut`, the one sender). Shown (`shPilotsAt`, both maps): online only
    unless Wormholes settings › Pilots › Show logged-off pilots (`tvWhPilAll`, `shPilAll`); logged-off and unknown rows dimmed with their word, online
    first, "N pilots · M online" (`shPilCountTxt`).
  - **Who a name is** (v2026.12.12.2, build queue 094; roadmap/acl-lookup-plan.md, mockup `Claude outputs/acl_lookup_mockup.html`; the owner: "pilots
    added to access lists need to include their corp/alliance as well to avoid mistakes"): the access list's Add looks a name up 500 ms after typing stops
    (`SH_LOOK_MS`, `shAddLook`, one `/universe/ids/` a name a page life, a late answer dropped by `sh.lookGen`) and shows every exact match first
    (`shHitsHtml`: one picked, two or more none; Add off until one is); Enter before the answer only shows. Each member's second line is its corp and
    alliance (`shSubText`, tickers `[CORP]` `<ALLY>` as the rest of the page; `shAffFill` / `shAclAff`: `saAffiliation`, `paAffEsi`'s `corporationinfo:`,
    `getOrg`; memory only, never sent to the server); the search reads them too (`shFindText`). `shared_map_check.py` `acl_cases` (`--acl-only`).
  - **Wire version 2** (build queue 095, the owner: "Translate for old tabs (Recommended)"): life's four new values and `lt`; the server still
    accepts proto 1 and sends each socket its own version (`forVer` in `server/core/rules.mjs`: no `lt`, the new values rounded up to one still
    true), so a tab still on the older page keeps every connection. What arrives is read leniently (`shFields` leaves out an unknown field or
    value, the rest of the op kept), so the next version doesn't need a translation to keep a page whole. `shared_map_check.py` `life_cases`.
  - **Your characters on a map** (v2026.12.14.1, build queue 107, delivery 4a; roadmap/characters-d4a-plan.md, mockup `Claude outputs/characters_d4a_mockup.html`;
    the owner's G1-G10, H1-H5, J1-J2, at the build review "A"): one `/auth` proves every saved character (`shTokens`; the server's ticket `own`), and
    each map has its own list, `tvWhShare` `{v: 1, maps: {<mapId>: {ids, off}}}` (no entry: not answered; nothing of yours goes, G5). The map's
    panel opens on the share card (`shShareCardHtml`; every saved character, the selected one first, tracked Local-log-only ones off: D15) until
    answered, then "On this map as" (`shYouHtml`, Change). Hello v3 carries `share` (`shShareIds`); each one on the list and not Blocked is its own
    `who` entry with its own role (J1: an untracked Admin character brings its rights), the server's `you` says which; pilots here only for shown,
    tracked ones (`shShownHere`), the ship's type id (G8), logged-off places only with `off` (G7); jumps to the map in front only for a character on it
    (`shTrkJump`'s id, G6). Refused before answering: only the card (`shShareCardHtml(m, true)`, the owner's A); after: the reason, Try again and
    Change what I share; never a reconnect by itself (H5). The server sorts `who` and pilots here by id and sends pilots at most every 5 s on the
    map's alarm (`HERE_FLUSH_MS`; its recheck time `room.rk` in storage, LESSON #197). Send to (D2): with two or more saved characters holding
    Waypoints, the Intel map's menu has a To: line (`itRpToHtml`, `itRp.to`): another character with its own login, or All online in your
    system (EVE's route, each); a 401 stops that character only (`itRp.cstop`). `characters_share_check.py`; Send to in `route_planner_check.py`.
  - **Wire version 3** (107, P3): `hello`'s `share`, `you` in its answer, `ship` in pilots here; a protocol-2 page gets byte for byte what it got before
    (`forVer`; `server/test/proto2_e50c2b2.json`, case S15), protocol 1 is refused (`old-version`: the page says to reload).
  - **The server's usage page and the caps on maps** (v2026.12.17.3, build queue 096; roadmap/admin-dash-plan.md, its section 0 the newest; mockup `Claude
    outputs/admin_dash_mockup.html`; the owner: "Counts only (Recommended)", "From an open Threat Vector tab (Recommended)", "20 (Recommended)",
    "Yes, 500 (Recommended)"): each map's object tells the Directory its connections and characters as numbers, never who (`MapRoom.live`: after a
    hello, a leave or a list change when they changed, and in the alarm's hourly branch only, never its pilots-here turns). `/admin` answers characters
    in the secret `ADMINS` (any proven one) with those counts and Cloudflare's own count of the free plan's use (`server/core/usage.mjs`, each dataset
    asked on its own, the secrets `CF_API_TOKEN` / `CF_ACCOUNT_ID`); nothing is kept. `admin.html` gets its ticket from an open tab (`shAdminArm`,
    BroadcastChannel `tv-admin`: `wait` at once, then `tk` only for an admin, `noadmin`, `fail` or `login`); the Maps header's bar-chart icon
    (`data-sh="admin"`, admins only) opens it. Making a map is refused past 20 a character is an Admin of (`map-cap`) or 500 on the server
    (`server-full`; vars `MAPS_PER_CHAR` / `MAPS_MAX`), said by `shCapText`. `admin_page_check.py`, `server/test/admin.test.mjs`.
  - Checked by `tools/page_checks/shared_map_check.py`: the real server (`server/worker.mjs`) under node through `shared_map_bridge.mjs`, with
    the server tests' stand-ins; several pages as several members; mutants. Playwright's socket routes: no `on_close` handler (its sync close
    there stalls the other sockets); a server that's down is `/auth` answering 503.
- **Intel's own Home** (v2026.11.23.3, build queue 071; roadmap/intel-home-plan.md, mockup `Claude outputs/home_mockup.html`; the owner: "Intel's own
  Home (Recommended)", "Route to Home,Jumps from Home on hover", the house button "at the top to the left of the "center on your system""): one
  system you pick (`itHo`; `itm.home` stays *your* system), kept in localStorage `tvHome` `{v: 1, id, route}` (`itHoRead`, another tab's change
  read again). Set as Home / Show or Hide the route to Home / Remove Home after Avoid in the right-click menu (`itHoBtnsHtml`, `itHoAct`; on a
  phone in a kept system's tooltip, and alone in your own system's); a house we draw (`itHoHouse`, `--wh-st-home`, no CCP art) above Home, its
  box kept from names (`itm.hoBox`); "N jumps from Home" in every hover (`itHoDist`, the graph the map counts on); the top row's house centers
  it (`itMapCenter(draw, i)`); the route to Home a kept route in the house colour that a move or Hide all routes doesn't clear; the legend's
  entries; `itMapKey` carries it. A phone's top row holds only + − ⤢ ⌂ ⌖: the bridge lines button and
  Hide all routes (an icon, `IT_CLR_ICON`) go down the rail's column (the owner at the review: "go with your suggestion"; LESSON #179); a wide
  map's Hide all routes moves over for the house. `intel_home_check.py`.
- **EVE-Scout's Thera and Turnur holes** (v2026.12.31.2, build queue 138; roadmap/eve-scout-plan.md, its 5a and 5b the newest, mockup `Claude outputs/eve_scout_mockup.html`; the
  owner: "whatever map the user has in front, track their jumps there ... as long as it's not the read-only eve-scout map"): code `evs…`, after FAVORITES.
  **Asked never by a timer:** only `evsAsk` (from `evsWant`: a press, a jump a shown route needs; its map opened; a system added, `whAddSys`, or one on your map entered) calls `evsFetch`, 5 minutes apart whatever happens (`tvScout`,
  shared by the tabs). `evsHole` names every field needed; most of a list failing is WH-10, no answer WH-09, the last copy stays. Routes take them from
  `whRtGraph` (`evsRtHoles`: the switch, the ship, an hour left; yours wins); **`whRtGraph(true)` is your chain alone** (stranded, one Home). With the switch on Intel's
  map routes by `whWay` in k-space too (`itWayOn`); its jump counts, alerts and Near You never do. A link of theirs has `es` (the entry): read its ends, life and
  size through `whEnd` / `whLifeOf`, never save it. The T on a card (v2027.01.01.1, `evsHubs`, lilac Thera, gold Turnur, right of the padlock) is drawn from the list only, never saved or shared. Adding a
  system asks for the list, so a page check that adds one aborts `api.eve-scout.com` (the shared route helpers do).
  **Its map is in front of the map in front:** `evs.front`, with that map in `evs.base` and `sh.front` unchanged, so it stays connected. "Your chain" is
  `evsChain()`, never `whS.st`; anything that records, or takes what a server sent, goes through `evsOnBase`; the five saves ask `shHeld()` first (an edit is put
  back). A new button that edits the map says no there (`EVS_NO`, `EVS_RO`). `tvWhFront` keeps the map behind it, `tvScoutUse.front` this one.
  **Recording:** `whSeen`'s 6th argument is the system the same source gave just before; only with it is a k-space pair a hole (`evsKk`: Turnur with no gate between,
  or a listed pair). Every recorded jump goes through `shJumpAdd` (fills what's empty from the list; an unlisted k-space one gets Undo). `eve_scout_check.py`.
- **Favorites, and a system's name anywhere** (v2026.12.30.4, build queue 139; roadmap/favorites-plan.md, mockup `Claude outputs/favorites_mockup.html`; the owner: "right
  click should allow me to send route", "left click focus on that system in the k-space map ... and the wormholes map if it's a j-space system"): one list on both maps
  (`fv`, `fvOpen`; localStorage `tvFavs` `{v: 1, list: [{id, n}]}`, at most `FV_MAX`), never sent or shared. **A system's name outside the maps is `sysGoHtml`** (the
  dossiers, the shared killmail's line, the Fleet tab): a press is `sysShow(id)` (k-space Intel, J-space Wormholes, only on the map in front: `sysShowable`; else
  `aria-disabled`, still focusable), a right-click, hold or menu key its menu, `sysMenu` (`ctxMenuOpen` with `way` and `items` together). `sysGoSync` (from `whPaint`, whatever
  tab is in front) keeps the names already drawn right. **Such a menu sends only from where you are now** (`itHereWhy`): Intel's Local log or an EVE reading under a minute old;
  else the one reader is asked while the menu is open (`itHere.on`, `chTrkMapTab`), the send items off meanwhile, and off with the reason when nothing can say. The note of
  a send from a tab with no map is at the foot of the window (`itRp.at` 'pg'). Suggestion lists pick on the main button only. `favorites_check.py`.
- **Kills and losses in the system** (v2026.11.02.3, Project doc roadmap/system-activity-plan.md): one zKillboard request per
  system an hour (`/kills/systemID/<id>/pastSeconds/259200/`), then killmails from ESI newest first to the window or
  `SA_ACT_KM_MAX` (300). The system: an Intel Assess's, else ⚙ (`saSet`, localStorage dscanSaSet): your location (`saMySys`: in a wormhole the hole itself, build queue 084, D3; Intel has
  no system of yours there, 113) or a typed system, wormhole systems too since 084 (SYS-03). Every group, corporation, pilot and hull counts its own kills (once, whole value) and losses; NPCs
  count for nobody; folds show none. Numbers that link out use `zkLinkHtml(url, what, text)`; inside a button they are text only.
  `system_activity_check.py`.
- **Ships on Scan** (v2026.11.02.2, Project doc roadmap/scan-rail-plan.md): the D-Scan's hulls in a rail left of Local's results
  (sticky, ~320 px; full width with no Local; stacked on a phone), by role from the ESI group (`SCAN_ROLES`); Cyno Capable and the
  cyno tag come from `CYNO_FIT` (tools/gen_cyno_table.py, never typed by hand). On grid ≤ `SCAN_GRID_KM`; a "-" is "no reading", its
  own count. One hover card (`#scanCard`), built when it opens, from the numbers the old per-type cards showed. No pilot is ever
  tied to a hull. `scan_rail_check.py`.
- **Fleet fits on request** (v2026.11.02.1, Project doc roadmap/fleet-fit-budget-plan.md): opening a fleet asks zKillboard nothing
  (fits from a share link or kept from the last hour load at once); Damage on the kill has its own column beside the ship; the Fit
  column has Load per row and Load all above it (Common fits above 10 pilots: one request per alliance-and-hull pair, victims in it
  get their own fit free; Own fits up to 10), its exact cost in its label. Load all keeps `FK_ZKB_RESERVE` (25) of `ZKB_BUDGET`,
  refused when counted (`zkbFetchNow` `o.reserve`, which can only lower the cap). Rows stay in damage order until all are in.
  v2026.11.04.5 (the owner: "retry should probably be the same Load and Load All buttons"): a failed lookup leaves the pilot unloaded
  with why on the row (`m.fail`, `fkFailShort`); no Retry in the head; Load and Load all count down on the button while zKillboard
  can't be asked (`zkbWaitMs`; the end redraws the tab, `data-zkb-redraw`), and "All loaded" only when every pilot is.
  v2026.11.04.6 (the owner): a row's countdown is only the time ("0:41", then "Load"), one width with Load (tabular digits).
  v2026.11.04.7 (the owner: "it's giving the impression that that tool just doesn't work"): the lookup that reached zKillboard and
  failed is red; the ones the pause held back (`notSent` on zkbFetchNow's error, `m.held`) say "Not sent", dim, why on hover (`fkFailSum`).
  v2026.11.06.4 (build queue 014, roadmap/zkb-slow-lists-plan.md; the owner: "would prevent dozens of rows with repetitive text"): what
  went wrong is an icon in its own column after Damage (`fkStHtml`, the one place its shape is drawn: red failed, amber slow, grey not
  sent; Fleet tab only, the shape and a site-wide rule wait for their own plan), its hover one short sentence with when to try again
  (`fkStWhy`), the summary head saying why once (`fkSumWhy`); workers claim a list so they spread over lists; common fits ask the
  week first (`pastSeconds/604800/` exactly, D1) and read whole killmails from the list (D2). `zkb_slow_check.py`,
  `fleet_fit_budget_check.py`, `fleet_vs_check.py`.
- **Lookup budgets** (v2026.11.04.4, Project doc roadmap/budget-gauge-plan.md; the owner: "have these numbers visible at all times"): the
  header's gauge beside the version tag (`#bgGauge`: zKill N/100, or "full" / "paused" m:ss; ESI ok, N errors, low or wait m:ss, from
  ESI's own headers; Kills only while Intel is on) and its panel (`#bgPop`: Used by, ESI by kind of lookup, the pause note; the shared
  close button). ESI only through `esiFetch(url, init, kind)`, which sends what it's given and reads the answer's headers
  (`ESI_KINDS`; check_request_gates); every zKillboard caller passes `{who}`. Kept in this browser: `dscanZkbWho` beside
  `dscanZkbBudget` (whose list of times keeps its old form), `dscanEsiUse` per minute per kind, saved at most once a second. One tick
  (`bgTick`) only while a countdown shows or the panel is open, never in a hidden tab; ZKB-01's text (`zkbUnavailableText`, matched by
  `ZKB_MSG_RX`) counts down wherever it is shown (`bgMsgSweep`). Amber when near, full, paused or stopped; never red.
  `budget_gauge_check.py`.
- **What's down, on every tab** (v2026.11.06.1, build queue 016; Project doc roadmap/outage-notices-plan.md section 7; mockup
  `Claude outputs/outage_notices_mockup.html`, scene "Kill feed can't be read"): the strip under the header (`#sysStrip`,
  `sysStripPaint`, `sysSituations`: one line per situation, the most important first, written only when its text changes; no close button, it goes when the cause does (143: one line in Intel's bar has one)). 016 has one situation: zKillboard's kill feed can't be read (`itFeedDown`, INTEL-06): 3
  counted reads in a row with nothing the browser may read (`kf.blk`: sequence.json, or a read back's published kill; never a live
  kill file, LESSON #89), Intel on, the browser online; any readable answer clears it; never read since the page opened adds "or
  something in this browser blocking it". It also shows as Intel's Feed note (`.it-why`), "Kills down" in the gauge and on Intel's
  status line. Nothing extra is asked. `feed_down_check.py` (a real HTTPS stand-in, so the browser
  checks CORS itself). v2026.11.06.6 (build queue 015): the other lines, most important first: ESI down (`esiDown`: a lookup with no
  readable answer or 502/503/504, confirmed by one /status/, then /status/ once a minute only while down, `esiDownCheck`; only
  /status/ clears it; it takes over from the unreadable feed), EVE's daily downtime (`sysDowntime`: 4 minutes ahead of 11:00 UTC, one
  /status/ at 11:00, one clock timer `sysClockArm`), the zKillboard pause (ZKB-01's own text), the feed behind (`itFeedBehind`: fewer
  than `IT_FEED_SLOW_MIN` (40, the owner) kills in 15 minutes by R2Z2's uploaded_at, or a median age over 30 minutes, judged once
  the reader is at the newest; off after 5 minutes back). Each also as the Feed note (`itFeedWhy`), the status line and the gauge
  ("ESI down", "Kills slow"). A countdown in a line is a span.zkb-cd on the sweep; the line is rewritten only when its words change.
  v2026.11.06.6 (build queue 019, LESSON #140): a read-back keeps every readable kill; the unreadable ones are asked once more 6 s
  later, then, if published and the feed reads now, read past (`kf.skipped`); three all-skipped passes count as the feed down
  (`kf.allSkip`). `outage_check.py`.
  v2026.12.17.2 (build queue 101, roadmap/r2z2-rules-plan.md, LESSON #202; the owner: "8 a minute", "15 s, then 30 s", "After 5 quiet minutes",
  "Look 5 ahead once", "Say nothing"): the reader on a bad connection. The read-back stops at sequence.json's number; past it one at a time, still
  history, until the first number that isn't there yet (`kf.head`, live: only then do kills alert and is "behind" judged). A 404 alone reads past a
  number, never a failed read. After a 404: 6 s, 15 s after a minute with no kill, 30 s after five (then sequence.json); a minute on one number:
  one look 5 further on (`IT_KILL_PEEK`); failed reads wait 30 s, 60 s ... 5 minutes. Every read ends at 20 s (`IT_R2_TIMEOUT_MS`).
  Every ESI lookup too (the owner: "Fold in, all ESI lookups"): 30 s to start answering, 60 s in all (`ESI_TIMEOUT_MS`, `ESI_BODY_MS` in
  `esiFetch`). When /status/ runs out of time rather than failing (`esiSilent`), every place that says ESI is down says it isn't answering and
  that it may be your connection. Intel's ages move on while a lookup hangs (`itBeat`). `intel_bad_connection_check.py` (the reader in Node on a
  stand-in clock, half an hour in a second; then the page with its requests left hanging).
  A page check whose result the downtime could change opens the page through `tools/page_checks/off_downtime.py` (its downtime hour 12
  hours from the run; LESSON #168), so no check passes or fails by the time of day.
- **Long lists stay in their box** (v2026.11.07.5, build queue 011; Project doc roadmap/list-caps-plan.md, mockup approved from
  list_caps_mockup.html): over 760 px the System Analyzer's Hostile and Neutral columns and the Ships on Scan rail are capped at the
  window (less 24 px) and scroll inside (`overscroll-behavior:auto`, LESSON #96); the columns' headings are sticky and "+N more groups
  below" (`saMore`, an empty `.sa-more` in the built markup, filled after a draw and on the column's scroll, never a timer); opening a
  group scrolls its column, never the page (`saShowGroup`); `saRender` keeps each column's scroll and the focus (`saFocusKey`). An
  opened group shows `SA_CORPS_SHOWN` (8) corporations, then "Show N more corporations" / "Show fewer" (`saCorpsMoreHtml`,
  `sa.corpsAll`). A corporation line is a grid: name, the ▲ and ▼ slots (`saActSlotHtml`, empty ones too), the count. `#scanCard`
  lives in `#saOut`, not the rail (`scanCardEl`, `scanCardPlace`: follows its row on any scroll, closes when the row leaves the
  rail's view). The dossier's kill rows past 10 scroll in a box exactly 10 rows + its sticky heading tall (`pdKlFit`, LESSON #146),
  "Show fewer" beside "Show 10 more"; its scroll survives `pdRender`. Show-more buttons there are amber (`.pdk-more`, `.sa-cmore`; v2026.11.07.6 also a corporation's "+N more" pilots `.sa-pilots .sa-link[data-more]` and the killmail's attackers `.lk-more`).
  760 px and under: unchanged. `list_caps_check.py`.
- **No time to kill for a whole fleet** (v2026.10.31.1, the owner: "given the fluidity of ranges in fleet battles ... we probably
  should not be giving a time to kill numbers"): a fleet's fits are guesses and each ship picks its own range, so the Fleet tab and
  the System Analyzer show what a fleet brings and how far it reaches, never how long you or they last (LESSON #108). One ship
  against one ship (the Matchup) keeps its numbers.
Checked by `tools/check_ui_rules.py` (chain) and `tools/page_checks/ui_rules_check.py`. Status colours (error, IN SYSTEM)
wait for the colour inventory (backlog).

When you find a new kind of mistake, add it to `LESSONS_LEARNED.md` (the next
unused number, and one line in its Index under the matching group:
`tools/check_lessons_index.py` checks it) and give the history doc a "Lesson
for future models" section. A lesson a later one overturns stays, marked
"Superseded by #n" at its top and in the Index. In code, mark the site
with a `// LESSON #n` comment that points at the entry.
A rename that leaves a lesson's advice (its "Do this instead", the Index or the Checklist) naming something gone fails
`tools/check_lessons_names.py` (build queue 098; the code only, comments out; pyfa's names in PYFA_SRC): fix the lesson in the same pull
request (a name in "What happened" is history and fine).

**Checks: run what the change needs** (v2026.10.30.2, the owner: "yep, do it"; picked automatically since page-unchanged
v2026.10.31.7, the owner: "yes please" to the review's "choose the level from the changed files, not by hand").
`python3 -I tools/run_checks.py --auto` (with a .git folder: everything that differs from where the branch left `main`, committed or
not, `git merge-base HEAD origin/main`, so `git fetch origin` first; or `--since <a copy of main>` without one) runs the fast lints, then the tier `tools/check_picker.py` picks from the changed lines and files:
the engine, a PYFA CORE section or a calculation input (regression_suite/, the generators, the pyfa tools) -> `calc`; one
area's functions, CSS or info text -> `area` with those areas; shared code or anything unmapped -> `all`; every 5th delivery
-> `all`. Code and tables an area shows but the chain tests (the damage chart, the Charges list, Intel's ship names: `CHAIN_NAMES`) -> `calc` too, and a
phone-width rule on its own line -> every page check (build queue 123). `--plan` only says what it would run. Pick a tier by hand only to run more than it picks. When a section moves or a
new area gets its own prefix, update REGIONS / PREFIX / CSS in check_picker.py (its `--self-test`, a fast lint, says so).
Until 2026-11-08 `--auto` alone compared with the last commit, so once a branch's work was committed it ran only the lints (026); it
now says what it compared with on its second line. The CSP meta's script hash (it follows every edit) isn't a change of its own, and
git-ignored local files never count. `--plan` first when in doubt: a page change must pick page areas, not "fast" alone.
The fast lints include the regression suite, the D-Scan parse tests (seconds) and a check that PYFA_SRC is the verified pyfa commit (LESSON #116). A page check gets 5 minutes
(`tools/check_limits.json` for more). A new page check gets its areas in `AREAS` (`--check-tags`, a chain step). A check that keeps failing under load gets
its cause fixed (LESSON #115); while that's under way it may go in the ledger's Quarantine table (a reason, at most 14 days;
an expired one fails the run). Run with `--ledger` and fill in "Caught" in `tools/check_ledger.md` before delivering; every 10
rows, review it with the owner (slow checks that never catch anything go to `all` only; repeat flakes get fixed). A new feature
still gets its own targeted check and mutants.
**A run that is cut off loses nothing** (v2026.12.16.1, LESSON #200; the owner: "make sure something is in place to avoid losing results"), **and starts
over only when something it tested changed** (page unchanged, build queue 123, LESSON #210; the owner: "hours and hours of lost build time"):
- Every result (each page check, each step of the pyfa chain, the server's mutants) is saved as it finishes: run the same command again and it carries on.
  It ends by itself within `--minutes` (110): "RUN CHECKS: NOT FINISHED" (exit 3) is never a pass; repeat the command until it ends with "N failed".
  Don't split a run by hand or write ledger rows for parts.
- **What starts it over:** a change to the page, the server, a page check's helper, or a tool or data file a check reads (a new file counts until it's
  listed). **What doesn't:** words, lints, the runner itself, time limits; mending one page check reruns it and the checks that use it. The lists of what
  doesn't count (`NOT_PAGE`, `NOT_CHAIN` in `run_checks.py`) are proven: a check the branch could have made open something new runs under strace and
  fails if it opened a listed file: name that file for the check in `ALSO`. `--check-inputs` traces every one.
- **The run stops before its long part** when a fast lint fails or the served copy can't be made (`--keep-going` runs it anyway).
- **Every mutant's line is looked up first** (page unchanged, build queue 129): `tools/check_mutant_lines.py`, a fast lint, fails when a line a page check breaks
  on purpose isn't on its page exactly once. Write mutants as a list of `(name, old text, new text, ...)`; one it can't read fails too (named in the tool, with why).
- **pyfa's own news isn't a failure** (129): new commits on its master, a new release (first, in capitals: plan the update) or GitHub not answering is one line at the
  end and in the ledger row. A failed step, `PYFA_SRC` missing or on another commit, or game data of another build still fails the run.
- **Time limits are in `tools/check_limits.json`.** Over its limit, a check runs once more alone with twice the time: SLOW, not failed. Raise the
  limit there; it keeps every result.
- **Edit nothing in the clone while it runs:** the files are compared again at the end, and any change is NOT FINISHED. After an edit to the page, the
  checks it touches run first, but every one runs again: keeping the untouched ones hid real failures.
- **The order** (page unchanged, build queue 124, LESSON #212): in each part, what failed last time or an edit touches, then the pyfa chain with one page check at a
  time beside it, then the rest, the longest time limit first (`in_order`). A limit in `tools/check_limits.json` that is far too high puts its check early.
  What a check said when it failed under load is kept, printed with its FLKY line, and written in the ledger row's last cell: keep it there when you fill in "Caught".
- **Before the long run:** write the pull request's text, look at the screenshots, rehearse the hand test's steps on the page, and run the changed checks alone.
  While it goes, review the next item's plan (reading only).

**How the numbers are worked out, for people:** `METHODOLOGY.md` (was the "How effective HP and DPS are
calculated" note on the page, removed in v2026.10.14.51); each card's short version is its ⓘ panel (`CARD_INFO`).
Change both when a calculation's assumptions change. Since build queue 036 (v2026.11.11.3) the panels are short (`check_subtext.py`:
85 words open, 210 in all, Intel 600 since build queue 047: the owner, "push the cap to 600"; 620 since 052, "raise it"; 670 since 041, "Raise to 670 (Recommended)"; 716 since 065, "Raise cap ~40"; 741 since 071, "Raise to ~738 (Recommended)"; 754 since 067, "Raise to ~754 (Recommended)"; 765 since 068; 776 since 069, "Mockup yes, raise cap (Recommended)", set from the final count), the detail is in METHODOLOGY.md (its Intel, Who's in the
system and Sides sections too), and nothing on the page links to it (build queue 037 took 036's footer link out, the owner: "i dont want that link displayed"). A paragraph may hold several `**Lead:**` parts (`infoBoldHtml`); a
panel never inherits a heading's case or spacing (`.info-body`; `info_panels_check.py`).

**After finishing any task,** check `todo-inbox/` for new requests the
owner wrote down while you were working: `new-bugs.txt` and
`new-backlog-items.txt`. If either file has entries, add each one to the bug
list or the backlog, then remove those entries from the text file and tell the
owner what you added. If both are empty, say nothing about it.

**Adding a backlog item or bug (when the owner asks).** The backlog is not in this repo. It lives in Claude's project memory for
this Project; new items go in the newest backlog file (`areas/dscan-backlog-3.md` today; `-2` is at its size cap), written with the memory tools in the
format `**Severity | Scope — Name** — [stated] "<the owner's words>"`, plus what's known and "Not started". Bugs go in the same
file, starting with `**BUG | …`. Never put the backlog in a repo file: the backlog quotes the owner.
**If you don't have the memory tools, say so and stop.** Tell the owner you can't add it to the backlog from here; don't write it
anywhere else.
Build queue: the Project docs folder `claude/build-queue/` holds prompts waiting to be built; read its README when the owner says to take the next item.
**Outside facts carry their source** (LESSON #147): the rule lives in the build queue README ("Facts from outside the project carry
their source"); `tools/check_plan_sources.py <plan.md>` enforces its shape. Planners and builders read it there.
**`todo-inbox/` is the owner's drop box.** Agents read it and empty it; agents never write new items into it.
