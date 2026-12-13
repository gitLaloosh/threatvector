# Several characters, delivery 3: reading EVE for every saved character (online, location, ship) (plan)

Status: **BUILT 2026-12-13, v2026.12.13.3, pull request (see the Built section)**; was PLAN READY 2026-12-12, queued as 105 (claude/build-queue/105-characters-d3.md; the owner, 2026-12-12: "yes"). Research session, read against main 729837a (v2026.12.13.1). Research and decisions D1–D20: `claude/roadmap/characters-research.md` (this plan covers its delivery 3 only). Delivery 2 as built: repo `roadmap/characters-d2-plan.md` ("Built"). Mockup `characters_d3_mockup.html` (sent 2026-12-12; scripts `claude/roadmap/characters-d3-mockup/`; 35 checks at 1440 and 390 px, 0 failed; check_ui_rules 0, check_subtext 0, check_html_sinks baseline 1487 on the patched page; check_pii not run: made-up "Mk" names only, read by hand). Panel review: not run (the owner, 2026-12-12: "No, Dec 11 panel is enough (Recommended)"; the 2026-12-11 panel designed the polling).

## 1. What it does
- **One tab reads EVE for all your saved characters** (one per browser; Intel's tab takes it over), on the worker timer, and tells the other tabs. It replaces today's two readers, both for the selected character only: the online check (`ssoOnCheck`, 029) and Use my game location (`itGameLoc`, 028). Their switches stay and keep their meaning.
- **Every saved character's row says what EVE says:** "Online · Jita · Stratios", "Logged off · last seen in Dodixie", or "Status unknown (EVE downtime)". The heading counts "N saved · M online · K tracked"; the switcher lists online characters first with where they are.
- **Track works for a saved character without Intel's chat-log folder:** EVE's location is read (a newer Local log line still wins). Its jumps go to your own map, and its place to the shared map in front, as Local-log tracking does today.
- **Ship type** shows on the Characters rows and in your own map's pilot lists; it isn't sent to shared maps (delivery 4).

## 2. The owner's decisions (2026-12-12, multiple choice, all "(Recommended)")
| # | Decision | His answer |
|---|---|---|
| F1 | Online for every saved character comes under the existing **Show when I'm online in EVE** switch | "The existing switch (Recommended)" |
| F2 | **Track** on a saved character reads EVE's location; **the newer reading wins** against its Local log | "EVE location, newer log wins (Recommended)" |
| F3 | With every Threat Vector tab in the background, **only tracked characters are read**; the others wait for a tab in view | "Tracked characters only (Recommended)" |
| F4 | **Ship type** on the Characters rows and your own map now; shared maps with delivery 4 | "Rows + own map now (Recommended)" |
| F5 | A jump from EVE is drawn **only between back-to-back readings** (at most `CH_LINK_GAP_MS` = 15 s apart); after a gap, a J-space system is added with no connection | "Back-to-back readings (Recommended)" |
| F6 | Until delivery 4, tracked characters' EVE positions **go to the shared map in front** (if you may edit it), as Local-log ones do | "Yes, as Local logs do (Recommended)" |
| F7 | Mockup | "Yes, a small one (Recommended)" |
| F8 | No panel review | "No, Dec 11 panel is enough (Recommended)" |

Decided by the research session (told to the owner 2026-12-12): one reader replaces `ssoOnCheck`'s and `itGameLoc`'s requests (two readers would spend one character's bucket twice). Also, below: a tracked character's online state is read whatever F1's switch says (its location is read only while it's online, section 3), and F5's gap rule applies to the selected character too (today `whSeen` links any two of its readings, even after the tab slept).

### 2a. Build review (build session, 2026-12-12, main 9e09253 = ac2f470 + the jump table #114)
Found at the review: the plan's functions are where it says (`whLocArm` ~36839); 099 removed `shDrawPilots`, and its pilot tab (`whPilTabs`) and hover card (`whSysCardHtml` → `whPilsHtml` → `shPilRowsHtml`) read `shPilotsAt`, so they follow the reader with no change. Two gaps in F5, answered by the owner (multiple choice, 2026-12-12 23:32 PT):
- **G1, where the gap rule applies:** `whSeen` is also how the Local log reports a jump, timed by its "Channel changed" line, so a 15 s rule there would leave unconnected any Local-log jump made after sitting in a system. [stated] "Only between EVE readings (Recommended)": the rule applies only when both readings are EVE location readings; a Local-log jump connects as today. Section 6 is corrected below.
- **G2, back-to-back without the Online permission:** location is read every 30 s then, so a 15 s limit would never connect. [stated] "The next reading, on time (Recommended)": two EVE readings are back-to-back when the second came when it was due (that character's own planned interval, `CH_LINK_GAP_MS` = 10 s, of slack); a 429 wait, a sleeping tab or a logoff still breaks it.
- **G3, the ship in 099's hover card:** [stated] "Yes, show it there too (Recommended)" (your own map only, never on shared maps).
Also, without asking (no change to what users see): Remove and Revoke all drop the character's readings and ETags and stop its reads; a tab that takes the reader over starts from the last readings it heard on `tv-track`, so a hand-over isn't a gap; the hand test starts with `tools\handtest\handtest.cmd 105-characters-d3` (CLAUDE.md step 5), the manual commands beneath. The drag bug rider (queue file) is fixed in the same pull request.

## 3. The reader (`chTrk`)
Where to look: the online check (~26200–26390: `ssoOnTake` / `ssoOnPump` / `ssoOnCheck` / `ssoOnSeen`, its Web Lock and BroadcastChannel), `itGameLoc` (~30864), `whLocArm` (~36833), `itSleep` (~30118), `esiFetch`'s auth branch (~5323), `chRenewCore` (~26160).
- **Who reads:** one tab per browser, holding Web Lock `tv-track` (new; replaces 029's per-character `tv-online:<id>` locks). The tab running Intel asks with `steal`, as `ssoOnTake` does; a tab waiting `SSO_ON_STALE_MS` (3 min) without hearing an answer takes it over (a frozen tab keeps a lock). Let go on `pagehide` and before leaving for EVE's page (029's hand test). A tab with nothing to read (F3: hidden, Intel not running, no tracked character, no live shared map wanting one) lets go.
- **The loop:** one `itSleep` timer (a hidden tab's own timers wait up to a minute); each turn reads what's due, at most one request in flight per character, then sleeps until the next due time (at least 250 ms).
- **Per character** (saved, `st` `ok`), `chTrkOf(id)`: `{on, onAt, sys, sysAt, docked, ship, shipName, shipAt, next: {on, loc, ship}, tag: {on, loc, ship}, wait}`:
  - **online** (`/characters/{id}/online/`, permission Online status): if F1's switch is on, or the character is tracked, or it's the selected one with Intel or a live shared map wanting it (today's `ssoOnCan`). Every `max(Expires, 60 s)`.
  - **location** (`/location/`, permission Location): tracked characters, and the selected one while Use my game location is on and Intel runs or the Wormholes tab is in front (today's `itGlAsk`). Every `max(Expires, 5 s)` **while it's online**; logged off: not read (its last place is kept as "last seen"); online unknown (no Online permission): every 30 s.
  - **ship** (`/ship/`, permission Ship type): tracked characters, on a location change and every `max(Expires, 60 s)` while online. Its name from `getType(ship_type_id).name` (cached in IndexedDB by the page already).
  - **Each request carries `If-None-Match`** with the last ETag; a 304 is a reading of the same answer (its time counts for F5) and costs 1 token, not 2 (owner's hand test 3).
  - **The character's own token:** `esiFetch(url, init, kind, {scope, id})`: `auth.id` set → the token of that character (`chAccess(id)`: the stored access token if it has a minute left, else `chRenewCore` under its lock `tv-sso:<id>`), and the scope checked against that character's `scp`; no `id` → today's path (the selected one). Still only to ESI (the existing check on `url`).
- **What it tells the other tabs:** BroadcastChannel `tv-track` (new; replaces `tv-online`): `{id, on, onAt, sys, sysAt, docked, ship, shipName, shipAt}` when something changed, `{ask: 1}` from a tab that just opened (the reader posts everything it knows). Each tab keeps them in `ch.live` (memory only) and redraws only what changed (LESSON #120).
- **Budget** (per app and character, 1200 per 15 min, hand test 3): a tracked character online all the time ≈ 180 location reads (mostly 304, 1 token) + 15 online + ~15–30 ship ≈ **210–260 tokens per 15 min**; another device tracking the same character doubles it. When `X-Ratelimit-Remaining` falls under 25% of its limit, that character's intervals double (today's `SSO_ON_LOW` / `IT_GL_LOW`).

## 4. Errors, limits and EVE's downtime
- **429:** that character waits for `Retry-After` (seconds; 60 s if missing); the others go on (its own bucket).
- **420** (ESI's error limit, which blocks every route once passed: CCP's rate-limiting page): every character waits 60 s, one shared pause.
- **401:** one renewal (`chRenewCore`), then once more; refused again → `chSet(id, {st: 'login'})` ("EVE ended this login" on its row, nothing revoked: delivery 2's bug 1), its reads stop.
- **403:** that endpoint stops for that character; the selected one keeps today's messages (SSO-07: the switch off with its line); another's row gets one dim word after its line: "no location permission" / "no online permission" (Log in on the row asks again, E9).
- **5xx / no answer:** that character tries again in 30 s; ESI down (`esiDownNow()`, 015's check) pauses every read until `/status/` answers.
- **EVE's downtime** (11:00 UTC, `sysDowntime`): while it's on and ESI is down, nothing is read and every read row says "Status unknown (EVE downtime)"; the shared map gets no `on` (unknown). When ESI is back each character starts again after a random 0–30 s, so not all at once.

## 5. What uses the readings
- **Characters tab** (`chRowLine`, `shCharsHtml`): every saved character in `ok` (selected or not): "Online · <system> · <ship>" (green), "Logged off · last seen in <system>" (dim), "Status unknown (EVE downtime)" (dim); nothing read yet (the switch off, no permission, F3): "Saved in this browser" / "Logged in" as today. " · tracked" after any. The heading's count gains "· M online". Select and the delete button as delivery 2. Mockup: `d3` case 1.
- **The switcher** (`chSwOpen`): online characters first; the dim word "online · <system>" (a state word, e.g. "log in again", wins).
- **The portrait's dot, Intel's line, the Pilot tab's Status** (029): the selected character's `ch.live` entry instead of `ssoOn.st`; same words.
- **Intel's You** (`itGlSys`, `itMySys`): the selected character's location from `ch.live` (Use my game location), newer than the Local log wins, as today.
- **Your own map:** the selected character through `whSeen` (as today, with F5's gap); a tracked other one through `shTrkJump` (section 6). Pilots in a system (`shMyPilots`): a tracked character's place is EVE's when its reading is newer than its Local log's line, and it carries `ship` (own map only).
- **The shared map in front** (F6): `shMyPilots` feeds `shHereOut` as today; `on` from `ch.live` for every tracked saved character (today: the selected one only). `shHereOut` lists its fields (`id, name, sys, on, at`), so the ship is never sent. No server change: 092's server already keeps `on` and `at` per entry.
- **Pilots' lists** (`shPilRowsHtml`): your own map's entries show the ship in the state word's place (`.sh-pst`); a state word ("logged off", "status unknown") wins.

## 6. Jumps from EVE (F5)
- (Corrected at the build review, G1 and G2 in section 2a: back-to-back means the second EVE reading came when it was due, its planned interval + `CH_LINK_GAP_MS` (10 s); the rule is only between two EVE readings.) A tracked character's consecutive readings `prev` → `sys` (both 200 or 304, `sys` different): if `sysAt − prevAt ≤ interval + CH_LINK_GAP_MS` and neither was docked and one of them is J-space → `shTrkJump(prev, sys, t)` (your own map, and the shared map in front if you may edit it: today's Local-log rule). Otherwise (a gap: a sleeping tab, a 429, a logoff): `sys` in J-space is added with no connection (`whAddSys`), nothing else.
- The same rule for the selected character's EVE readings in `whSeen`: one that came late after the EVE reading before it is a first reading (no link), as 063's "fresh" is. A Local-log line keeps today's rule (G1).
- A Local log and EVE seeing the same jump add one connection (`whAddLink` finds the existing link and only updates `seen`).
- Docked readings (`station_id` / `structure_id`) never link (048's rule: a clone jump isn't a hole).

## 7. What stays as it is
- The switches: Show when I'm online in EVE, Use my game location, Track, Show logged-off pilots; their keys (`tvOnlineShow`, `dscanIntel`'s `gameLoc`, `tvWhTrack`, `tvWhPilAll`) and forms.
- Local-log tracking (`shTrackTick`), characters known only from a Local log (D15: own map only is delivery 4's), the server and its protocol, Send destination (still the selected character; Send to is delivery 4).
- The login store, the switcher's actions, Remove and Revoke all (delivery 2).
- **Overlap with 099** (the Wormholes map's new look, in review on main 729837a): it replaces `shDrawPilots` (the box's pilot count) with a pilot tab; this plan doesn't touch `shDrawPilots`, only what feeds it (`shMyPilots`) and the lists (`shPilRowsHtml`). Whichever is built second keeps both.

## 8. Stored data (both ways)
- Nothing new is stored: `ch.live` and every reading are memory only (as 029 and 028). ETags are memory only.
- Web Lock `tv-track` and BroadcastChannel `tv-track` replace `tv-online:<id>` and `tv-online`: an older tab still open beside a new one (the moments after an update) could ask once more for the selected character; harmless (one bucket, 60 s cache). Say it in the pull request.
- Reverting: the older page reads only what it read before; nothing to migrate.

## 9. UI rules it touches
- **Subtext:** the row lines stay one `.pp-fs` line; the longest made-up one ("Online · J145406 · Astero · tracked") fits at 390 px (mockup check). Ship names can be long ("Federation Navy Comet"): the line wraps, never scrolls sideways.
- **Colour tokens only:** `.pp-fs[data-l=good|dim|warn]`, as delivery 2.
- **Drawing cost** (LESSON #120): a 304 changes nothing and redraws nothing; a reading redraws only the rows whose words changed (compare-then-write, as `ssoOnKey` / `itGlKey`); no timer of its own outside the reader's loop.
- **Phone:** switcher items 44 px (unchanged); no sideways scroll at 390 px (mockup check).
- **Intel's example:** unchanged (no login in it).
- check_ui_rules 0, check_subtext 0, check_html_sinks baseline on the mockup's patched page.

## 10. Info text it touches (`CARD_INFO`)
- **`side#online`**, rewritten:
  1. "Show when I'm online in EVE asks EVE about once a minute whether each of your saved characters is in the game: a green dot on your portrait for the selected one, and Online or Logged off on every row of the Characters tab. It also tells shared maps which of your tracked characters are online."
  2. (unchanged) "When Intel runs for that character and it logs off, Intel says so, with a button to stop it; Intel never stops by itself."
  3. "[Tabs and what's kept] One Threat Vector tab asks EVE for all your characters and tells the others. With every tab in the background only tracked characters are asked, and the selected one while Intel runs. A tracked character's status is asked whatever this switch says. What EVE answers is kept in memory only."
- **`intel#game`** [What it needs]: "Your EVE login in the tab running Intel" → "Your selected character's EVE login"; [How often, and what's kept]: "Kept in this tab's memory only" → "Kept in memory only; one Threat Vector tab asks for all of them".
- **`whmap#shared`** [Your characters]: "add their jumps to the map in front and to your own" → "add their jumps, from their Local log or from EVE, to the map in front and to your own".
- **`side#sso`**: none (it doesn't speak of what's read).
- The build greps `CARD_INFO` for "online", "location", "every few seconds" and fixes any other line the diff makes wrong (README "Info text stays true").

## 11. Reuse, don't add
| Piece | The page's own |
|---|---|
| The lock, the take-over, `pagehide` | `ssoOnTake` / `ssoOnFree` / `SSO_ON_STALE_MS` (generalised to one lock) |
| The loop's timer | `itSleep` |
| A character's token | `chRenewCore`, the `tv-sso:<id>` lock |
| Ship type name | `getType` |
| Downtime / ESI down | `sysDowntime`, `esiDownNow` |
| Jumps | `whSeen`, `shTrkJump`, `whAddSys`, `whAddLink` |
| Row line, its colours | `chRowLine`, `.pp-fs[data-l]` |
| The ship in a pilot list | `.sh-pst` (the state word's span) |
| New on purpose | `chTrk*` (the reader: nothing reads several characters today), `ch.live`, `chLiveLine`, `chOnline`, `chSwWhere`, `chDt`, `CH_LINK_GAP_MS`; no CSS |

## 12. Page size
Main 729837a: served 758,943 bytes. The mockup's patch (drawing only) measured +307 served. The reader, the errors and the `esiFetch` change: expect about +4–6 KB served, minus what goes with `ssoOnCheck`'s and `itGameLoc`'s request code. Under the 800 KB ceiling; queued items (096, 099, 101–104) add their own: the build measures. D19 allows a raise if needed (the owner: "bump up acceptable page size if you need to for now").

## 13. CLAUDE.md lines to change (same pull request)
- The online check's paragraph (029: one tab per character, `tv-online:<id>`) → one reader for every saved character (`tv-track`), what each switch makes it read, F3.
- Use my game location (028): requests come from the reader; the selected character's location is in `ch.live`.
- "the ship type permission … nothing reads it before delivery 3" → read for tracked characters; never sent to the map server (delivery 4).
- F5's gap rule beside 063's "fresh" reading.

## 14. Checks (each with a mutant that must fail it)
New `tools/page_checks/characters_track_check.py`, on delivery 0's stand-in (`sso_standin.py`) plus a stand-in ESI for `/online/`, `/location/`, `/ship/` (ETags, 304, 429 with Retry-After, 420, 401, 403, 503), both origins:
1. **One reader:** two tabs, three saved characters (two tracked): only one tab asks; the other's rows show the same words. Mutant: no lock.
2. **What's asked:** F1 off: untracked characters' online not asked; on: asked about once a minute each; tracked: location every ~5 s while online, none while logged off; ship on a location change. Mutant: location while logged off.
3. **F3:** both tabs hidden (`visibilityState` stood in), Intel off: only tracked characters asked. Mutant: everything asked.
4. **304:** `If-None-Match` sent; a 304 redraws nothing (a draw counter) and keeps the reading time. Mutant: no header.
5. **Per-character token:** each request carries its own character's token; a 401 → one renewal → `login` on its row, no revoke. Mutants: the selected one's token for all; a revoke.
6. **429 / 420:** a 429 stops only that character for Retry-After; a 420 pauses all for 60 s. Mutant: 429 pauses all.
7. **Downtime:** ESI down inside 11:00 UTC: no requests, rows "Status unknown (EVE downtime)", `here` without `on`; back: restarts spread over 0–30 s. Mutant: requests during it.
8. **F5:** readings 5 s apart J → J: a connection on your own map; 40 s apart: the system, no connection; docked: none; the selected one through `whSeen` the same. Mutant: no gap rule.
9. **F2:** a Local-log line newer than EVE's reading wins in Pilots here, and the other way round. Mutant: EVE always wins.
10. **F4 / F6:** Pilots here shows the ship on your own map; the shared map's `here` has no `ship` field and has `on:true` for a tracked other character. Mutants: ship sent; `on` only for the selected one.
11. **Take-over:** the reader tab closes → another takes over within one turn; a frozen one → after 3 min. Mutant: no take-over.
12. **Layout:** the mockup's rows at 1440 and 390 px, no sideways scroll, no page errors.
Also: `sso_online_check.py` and `sso_game_check.py` (their requests now come from the reader, `tv-track`), `characters_check.py`, `shared_map_check.py` case 6; `check_request_gates.py` lists the reader's ESI calls (through `esiFetch`, no new site).

## 15. The owner's hand test (in the pull request too)
In Command Prompt, in your clone's folder:
```
git fetch origin
git switch 105-characters-d3
git pull --ff-only
py -m http.server 8000
```
Open http://localhost:8000/ in Chrome. Afterwards: Ctrl+C in that window, then:
```
git switch main
git pull --ff-only
```
1. Two saved characters, one in game, one logged off, Show when I'm online in EVE on: their rows say Online · system · ship and Logged off within a minute; the switcher lists the online one first.
2. Track the one in game (no chat-log folder needed: test once with Intel's folder not chosen). Jump into a wormhole and out: both systems and the connection appear on your own map; the System panel's Pilots here shows it with its ship.
3. Put every Threat Vector tab in the background (another window in front) for 5 minutes while that character jumps: the jumps still appear. The logged-off, untracked character's online isn't asked meanwhile (F12 › Network in a tab: no `/online/` for it).
4. Open a second tab: it shows the same rows without asking EVE itself (Network: no `/location/` from it).
5. F12 › Network on the reading tab: `/location/` answers 304 most of the time (settles the UNVERIFIED ETag row for `/ship/` and `/online/` too); `/ship/`'s answer has `ship_type_id` (settles its UNVERIFIED row).
6. A shared map you're on, Track on: the other member sees your tracked character online in its system; its ship isn't shown to them.

## 16. DLA
- **2.3(c):** only the user's own characters, each logged in by the user; nothing about other players is read.
- **2.5 (reasonable use):** one reader per browser; ETags and the 1-minute / 5-second caches respected; about a fifth of each character's bucket; reads stop for logged-off and (F3) untracked characters in the background; 429 / 420 / downtime pauses.
- **9.5 (privacy):** readings stay in the browser's memory; what reaches the map server is today's `here` (place, online, time), not the ship.

## 17. Not in this delivery
Per-map share lists, ownership proof, background connections, Send to, ship on shared maps (4); the soft gate and intro (5); auto-follow; server-held tokens; a per-tab pin.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| /location/, /ship/, /online/ share group char-location, 1200/15m per app and character; max-age 5 / 5 / 60; ETag readable; If-None-Match on /location/ gives 304, 1 token (200: 2) | The owner's hand test 3, live answers seen in his console (production app) | 2026-12-12 | verified |
| Token costs 2XX 2, 3XX 1, 4XX 5 (not 429), 5XX 0; 429 carries Retry-After in seconds; X-Ratelimit-Group / -Limit / -Remaining / -Used | https://developers.eveonline.com/docs/services/esi/rate-limiting/ | 2026-12-12 | verified |
| Routes without the new rate limits keep the old error limit (100 non-2xx/3xx a minute); past it ESI answers 420 on all routes, those with the new limits too | https://developers.eveonline.com/docs/services/esi/rate-limiting/ | 2026-12-12 | verified |
| /ship/ answers ship_item_id, ship_name, ship_type_id with permission esi-location.read_ship_type.v1 | Secondary: goesi's generated docs (github.com/antihax/goesi, GetCharactersCharacterIdShipOk.md) and docs.rs eversal-esi CharacterShip; CCP's own spec (esi.evetech.net swagger) refuses automated reads | 2026-12-12 | UNVERIFIED: hand test step 5 (the answer in F12 › Network) |
| /location/ answers solar_system_id and, when docked, station_id or structure_id | index.html `itGameLoc` (~30864, build queue 028), a live answer read by the page since v2026.11.08.4 | 2026-12-12 | verified |
| /ship/ and /online/ also answer 304 to If-None-Match | Hand test 3 checked /location/'s 304; the other two share its group | 2026-12-12 | UNVERIFIED: hand test step 5 (a 304 on each in F12 › Network) |
| `esi-location.read_ship_type.v1` is registered on both apps and asked with every character since delivery 2 | claude/reference/eve-sso-apps.md (the owner's portal screenshots); repo `roadmap/characters-d2-plan.md` E3 | 2026-12-12 | verified |
| EVE's daily downtime at 11:00 UTC | index.html `SYS_DT_HOUR` (~5355, build queue 015), a live answer seen by the page since v2026.11.06.6 | 2026-12-12 | verified |
| Web Locks: exclusive by default, one manager per storage bucket (the site's tabs), released when the callback's promise settles | https://w3c.github.io/web-locks/ (sections 2.3, 2.4, 3.2.1, 6.3), as cited in delivery 2's plan | 2026-12-12 | verified |
| `steal` takes over a held lock | `index.html` `ssoOnTake` (~26236, build queue 029), in use since v2026.11.09.1 | 2026-12-12 | verified |

## Built (build session, 2026-12-13, branch 105-characters-d3, v2026.12.13.3)
As planned, with the build review's G1-G3 (section 2a). Where the build differs:
- **The selected character's location** with its online status not read (no Online permission, or the switch off and untracked) is read every 5 s as before (028), not every 30 s; a tracked other one without it, every 30 s as planned. The online status isn't read just to pace the location (the plan's section 3 list, kept).
- **A tab in the background lets a tab in view read** (`chTrkCan`): every tab says where it is when the reader pings (every 30 s) and when it changes (`{p}`), so a hidden reader still reads the untracked characters while some tab is in view, and gives the lock up to it (Chrome can freeze a tab in the background). The Wormholes tab in front in another tab counts for the selected one's location the same way.
- **401:** the selected one's features stop as before (SSO-08 on its line, asked again after a new login); "EVE ended this login" only for another character (renewed once, `chAccess(id, true)`, then asked once more).
- **A switch turned on again, a new login or new permissions** clear what EVE refused before for that character (`chTrkFresh`, `chTrkAgain`, from any tab); nothing else moves (a second tab logging in the same character asks nothing more).
- **The tab taking over** seeds its schedule only from readings newer than its own last answer (`chTrkSeed`; LESSON #196).
- **An online status no longer asked** is dropped from `ch.live` after two minutes, so a row never keeps saying Online from an old answer.
- **"Status unknown (EVE downtime)"** shows only while ESI is down in the downtime hour (`chDt` with `esiDownNow` or the reader's word); the mockup showed it for the whole hour.
- **`shOnWanted` went:** a tracked character is read whatever the tab, which covered it; `itGlAsk` went with `itGameLoc`.
- **Info text** as section 10, shortened to the caps; `whmap`'s jump line gained "a gap in EVE's readings" (at its 492-word cap, two words trimmed elsewhere in it).
- **Checks:** `characters_track_check.py` (the 12 cases, 14 mutants); `sso_online_check.py`, `sso_game_check.py` and `shared_map_check.py` case 6 drive the reader (the game check's "no request before Expires" now measures the gaps between requests: the reader asks at Expires, not on Intel's 2 s tick); `wormhole_tree_check.py` has the rider's case (a forced redraw mid-drag) and its mutant.
- **The rider:** `whPaint` puts the drag's offset (`d.dx`, `d.dy`, snapping included) back on what it moves after `whPlaces`.

