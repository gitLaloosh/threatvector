# Several characters, delivery 4a: proving your characters, per-map share lists, ship type, the logged-off switch, Send to (plan)

Status: **BUILT 2026-12-14 as v2026.12.14.1** (build queue 107, branch `107-characters-d4a`; where the build differs from this plan: the "Built" section at the end). Was: **PLAN READY 2026-12-13, queued as 107** (`claude/build-queue/107-characters-d4a.md`; the owner, 2026-12-13: "yes"): after the panel review, mockup made and revised for Admins (J1); check_plan_sources 0 problems, 1 UNVERIFIED (hand test step 10) (`characters_d4a_mockup.html`, sent to the owner 2026-12-13; scripts `claude/roadmap/characters-d4a-mockup/`; 47 checks at 1440 and 390 px, 0 failed; check_pii 0 names, the page's own CCP login button the one embedded image). Research session, read against main e50c2b2 (v2026.12.13.3: delivery 3 built, build queue 105, pull request #115; its plan in the repo, `roadmap/characters-d3-plan.md`). **Naming:** this plan's G1–G10 are delivery 4's; delivery 3's plan has its own build-review G1–G3 (gap rule, ship in the hover card): different decisions. Research and decisions D1–D20: `claude/roadmap/characters-research.md`. Delivery 4b (background connections) is outlined in section 12, planned later. Branch for the build: `107-characters-d4a` (the hand test's `NNN` is 107).

## 1. What it does
- **Each shared map has its own list** in this browser: which of your saved characters are on that map (J1). Each one on it appears in the members list with its own role; a tracked one also sends its system and ship. Empty at first; asked when the map comes in front and has no answer yet (new joins and maps already joined alike).
- **The server proves your characters.** `/auth` takes an access token for every saved character and checks each; a map's members list and pilots then hold only characters proven to be yours, shared there by you, and on that map's access list. Today any member can send any character id and name (`room.mjs`, the `here` handler).
- **One members-list entry per character you put on a map**, each with its own role, so an Admin can bring an untracked Admin character without sending where it is (J1). The selected character shows only on maps you put it on (or, with nothing put on there, as today).
- **Privacy fixes on the server:** pilots and members are sent in id order, on a timer, so their order and timing don't group them by owner.
- **Ship type** goes with a shared character's place; **logged-off characters' last place** goes only with the map's switch on.
- **Send to:** the Intel map's Send destination to EVE can go to another saved character, or to all your online characters in the selected one's system.

## 2. Decisions
From the research (2026-12-11): D2 Send to; D11 what you share is per map; D12 empty, asked on join; D13 background connections ≤ 3 (now 4b); D14 logged-off places not sent unless the sender opts in; D15 characters known only from a Local log stay on your own map.

The owner, 2026-12-13, before the panel (multiple choice):
| # | Decision | His answer |
|---|---|---|
| G1 | One of your characters Blocked on a map: only that one is left out; your others still connect (as today) | "Only that one left out (Recommended)" |
| G2 | (replaced by H1) Shown as: the selected if it can join, else the one let in | "Selected, else the one let in (Recommended)" |
| G3 | Pilots appearing/leaving together when you connect: accepted, said in info text | "Accept it, say so in info text (Recommended)" |
| G4 | (narrowed by J1) Share list: tracked characters only (Track = read its place; the list = which maps it goes to) | "Tracked characters only (Recommended)" |
| G5 | Maps already joined: nothing shared until you answer, asked on the next visit | "Nothing until you answer (Recommended)" |
| G6 | A shared character's jumps go to every map it's shared on where you may edit (background maps: 4b) | "Jumps on every map it's shared to (Recommended)" |
| G7 | Logged-off opt-in: one switch per map | "One switch per map (Recommended)" |
| G8 | Ship type travels with the place, on every map you share to | "With the position, everywhere (Recommended)" |
| G9 | More than 3 maps with a share list: the 3 most recently opened stay connected (4b) | "3 most recently opened (Recommended)" |
| G10 | Panel review | "Yes, 3 helpers (Recommended)" |

The owner, 2026-12-13, after the panel (multiple choice):
| # | Decision | His answer |
|---|---|---|
| H1 | Members list: one entry per character you share on that map and that is on its access list, each with its own role; the selected character only if shared there (replaces G2) | "One entry per shared listed char (Recommended)" |
| H2 | A character of yours not on a map's access list: left out there (a pilot shown that isn't listed can only be someone's alt) | "Left out (Recommended)" |
| H3 | Split: 4a = proof, share lists, ship, logged-off switch, server fixes, Send to; 4b = background connections after 096's dashboard shows real usage | "4a + 4b, Send to in 4a (Recommended)" |
| H4 | The server sends the merged pilot list on a timer (every 5 s), not after each member's message; pages don't resend an unchanged place | "Pilot list on a timer (Recommended)" |
| H5 | No automatic reconnect after the server closes you: the page says why and waits for your click (as today) | "No auto-reconnect when refused (Recommended)" |

The owner, 2026-12-13, after asking "what does the share panel look like for managers and admins? what happens to the access list?" (found: under H1 + G4 an Admin whose rights are on an untracked character would lose them on that map):
| # | Decision | His answer |
|---|---|---|
| J1 | The card's switch means "On this map": every saved character can be switched on; on = in the members list with its own role; its system and ship go only if it's also tracked (G4 narrowed: Track decides what's read from EVE, the card decides who is on the map) | "Switch = "On this map" (Recommended)" |
| J2 | Admin and Manager scenes in the mockup | "Yes (Recommended)" |

Research session's calls (told to the owner): "Your maps" lists the maps any of your proven characters can join; one `/auth` proves every saved character (the server sees them; nobody else does; nothing is stored), and the socket says which of them it shares there (a reviewer's simplification: per-map `/auth` hid nothing from the server and multiplied renewals).

## 3. Panel review (2026-12-13, 3 helpers + critique round)
Findings checked by the research session against the code unless marked:
- P1 `here()` and `who()` walk sockets in join order and a `Map` keeps a key's first place, so each member's pilots come out as one run in every message (room.mjs `here`, `who`): today's leak too. → sort both by id (section 4).
- P2 The draft's "shown character" leaked in four ways (the selected one on maps never shared to; a forced close and reconnect under a new name; blocking a non-shown alt removes its dot while `who` stays; a Viewer-listed alt still tracked). → H1, per-character roles, H5.
- P3 `forVer` translates for every version below `PROTO` (`if(!(ver < PROTO) …)`, rules.mjs): with PROTO 3 today's protocol-2 pages would get protocol 1's life rounding and lose `lt`. → per-version translation.
- P4 `recheck(null)` saves an attachment only on a role change, and `applyRecheck` resends `here` only when a socket closed: a dropped character would come back after the object sleeps (`adopt` reads the old attachment). → an "own changed" result.
- P5 `/delete` (`roleOf(acl, tk)`) and `/maps` (`creators(env).has(tk.char)`) read the first character only. 096's `dirLive` refuses `pilots > socks` (checked by two helpers in `claude/roadmap/admin-dash-mockup/server.patch`, not by the research session).
- P6 The free plan's limit is Durable Object duration: an object hibernates only after 10 s without events (Cloudflare's lifecycle page, checked by the research session), so a `here` every 5 s keeps a map awake. → H4 and "don't resend an unchanged place".
- P7 Ticket size for 20 characters ≈ 2.4–3.0 KB after base64 (the draft said 1.6 KB, before base64). → cap 4,096.
- P8 The recheck's affiliation call keeps only the first 1,000 ids (`AFF_MAX`): past it, characters keep their old corporation (fails open). → chunks of 1,000.
- Settled since: delivery 3 as built sends `at` = when the place last changed (`sysAt` moves only on a move, index.html ~26442; `shMyPilots` ~40432), so an unchanged place isn't resent every 5 s. Not settled (UNVERIFIED): CPU of 20 signature checks in one `/auth` vs the free plan's 10 ms.

## 4. Server (protocol 3; deployed the same day as the page)
Where: `server/worker.mjs` (`/auth` ~95, `/maps` ~94, `/maps/mine`, `/delete` ~162, `MapRoom.toAll`, `applyRecheck` ~132, `alarm`), `server/core/auth.mjs`, `server/core/room.mjs` (`join` ~45, `adopt` ~46, `msg` hello/here, `recheck` ~112, `here` ~126, `who` ~138, `chars` ~124), `server/core/rules.mjs` (`PROTO`, `forVer`), `server/core/directory.mjs` (`dirMine`).
- **`POST /auth {tokens: [t1, …]}`**, the first the selected character's; `{token}` still accepted as a one-item list (protocol-2 pages). Up to 20 (`CH_MAX`); each checked with `eveCheck` (CCP's key imported once per kid per isolate); a failing one is left out and its index returned in `bad`; none good → 401. One affiliation call. `BODY_MAX` for `/auth`: 20 × `TOKEN_MAX` + 4 KB. Answer: today's fields (the first's) plus `own: [ids accepted]`, `creator` if any is in `CREATORS`.
- **Ticket:** `own: [{char, name, corp, alliance}]`, first = selected; `char`/`name`/`corp`/`alliance` stay the first's. `ticketRead` cap 4,096 (P7).
- **`hello`** (protocol 3) carries `share: [ids]` (≤ 20): the characters this browser puts on this map (J1: tracked or not). A protocol-2 hello has none: `share` = [the first].
- **On hello** (`join` checks the ticket; the shown set is fixed at hello):
  - each `own` character's own role (`roleOf` with its corp/alliance);
  - **shown** = `share ∩ own` minus Blocked and unlisted (G1, H2). Empty `share` (sharing nothing here): shown = [the first] if it can join by itself (today's behaviour);
  - shown empty → refused: `blocked` if every listed one is Blocked, else `not-on-list` (no reconnect: H5, as today);
  - each shown character has its own role; the socket may do what the best of them may (every one of them is in `who`, so no power hides behind another name: P2);
  - `s.shown = [{char, name, corp, alliance, role}]`; the old `s.char/name/role` stay the first shown one's (096's `live()` and anything reading them).
- **`who`:** one entry per shown character of every socket, `{id, name}`, **sorted by id** (P1).
- **`here`:** each entry kept only if its id is shown on this socket and that character's own role is Member or higher (Viewers aren't tracked: room.mjs's rule, per character now: P2); its `name` replaced by the proven one; may carry `ship` (integer type id > 0, G8); `on: false` kept (the sender sends it only with G7's switch on). Merged list **sorted by id**.
- **Timer (H4):** the merged list goes to everyone at most every 5 s (`HERE_FLUSH_MS` = 5,000): a `here` arriving 5 s or more after the last send goes out at once; one arriving sooner waits for the map's **alarm** set at last send + 5 s (the alarm handler sends it, then puts the hourly recheck back). **Never `setTimeout`:** a pending `setTimeout` keeps the object out of hibernation, so it would be billed for duration (Cloudflare's lifecycle and pricing pages, Sources). An alarm counts as one request, so only bursts cost: with pages sending only on a change (section 5), most `here` messages are more than 5 s apart and go at once. A leave still sends `who` at once; the leaver's pilots go in the next send.
- **`recheck`** (a list change, or hourly with fresh affiliations in chunks of 1,000: P8): per shown character; one going Blocked or unlisted leaves `s.shown` (and `who`, and the next `here`); the socket closes only when none is left. A change to `s.shown` saves the attachment and sends `who` (P4).
- **`/delete`:** allowed if any `own` character is Admin of the map (P5). **`/maps`:** if any `own` character is in `CREATORS`. **`/maps/mine`:** the union over `own`.
- **Protocol:** `PROTO` 3; accepts 3 and 2. `forVer(ver, m)` translates per version: protocol 2 gets today's messages exactly (no `ship` in `here`; `who` may have several of one member's characters, which a protocol-2 page draws fine), protocol 1 is refused `old-version` (pages before v2026.12.12.3) (P3). A check: a protocol-2 socket receives byte-for-byte what it receives today for the same messages.
- **`own` and `shown`** live only in the socket's attachment (≤ 16,384 bytes; 20 characters ≈ 2 KB) and the ticket; never in storage, logs or any message except `who`'s shown entries.
- **Overlap with 096** (queued): it edits `worker.mjs` (`/admin`, `/maps` caps, the Directory's counts); its `live()` counts `chars()`. With 4a, `pilots` = shown characters, which may be up to 20 × sockets: whichever lands second changes `dirLive`'s `pilots > socks` refusal to `pilots > 20 × socks` (P5).
- **Deploy:** the test and live Workers the same day as the page (a reviewer: between the two, a protocol-2 page's tracked alts and Local-log pilots are dropped as unproven). The new server works with today's page.

## 5. Page
Where (main e50c2b2): `shAuth` (~39885), `shTicket` (~39897), `shConnect` (~39899), `shClosed` (~39918), `shLiveHtml` (~40053), `shMine` (~40080; today it reuses the cached `sh.auth`), `shAccessHtml` (~40249), `shMyPilots` / `shHereOut` / `shTrackHere` (~40432–40436), `shPilRowsHtml` (~40449), `itRpBtnsHtml` (~35625) / `itRpGo` (~35692), the `open` handler's `hello`, and delivery 3's `chTrk` / `chLiveOf` / `chAccess(id)` (~26153) / `esiFetch(…, {scope, id})`.
- **`/auth`:** `shAuth` sends the selected character's token first, then every other saved character in `ok` (delivery 3's `chAccess(id)` for each, renewing only those under a minute). `sh.auth.own` = the accepted ids; a character the server refused shows "not accepted by the map server" on its share-card row.
- **Map lists:** new key `tvWhShare {v: 1, maps: {<mapId>: {ids: [characterId], off: bool}}}` (`off`: G7's switch, false = logged-off places not sent). A map with no entry hasn't been answered (G5). `tvWhTrack` untouched.
- **The share card** (G5, D12; mockup): when a shared map comes in front and has no entry, the shared map's popover (the map's who's-on button, `data-pop="live"`) opens with a card right under the live line, above On now and (for Admins and Managers) the access list: "What you share on <map>", one line of lede ("Members see each character you switch on as its own entry, with its role; tracked ones also show their system and ship. Nothing is shared until you choose."), every saved character in `ok` plus tracked Local-log-only ones, the selected one first, as the Characters tab's rows (portrait, name, Your pilot tag, delivery 3's line "Online · system · ship" / "Logged off · last seen in …", or "Not tracked: on the list only, no position" for an untracked one) each with an "On this map" switch, off at first; a Local-log-only one's switch disabled with "Local log only: log in to share it"; G7's switch "Show where my logged-off characters were last"; Share / Not now. Not now = an entry with no ids. Afterwards the card's place holds "On this map as: <names> · Change" (an untracked one marked "no position: not tracked"; a missing one "not on this map's list: left out"; Change reopens the card, ticked as saved). A change reconnects the socket (the shown set is fixed at hello). Mockup cases: Share card, Sharing, Admin: card (an untracked Admin selected: the card above the access list), Admin: on the map (Admin rights from untracked Mk Charlie, in the members list, no position).
- **`hello`:** `{t: 'hello', v: 3, share: [ids]}` (the map's list ∩ `sh.auth.own`).
- **What goes to the map in front:** the characters on its list that are also tracked, from `shMyPilots` (EVE place or Local log, newer wins: delivery 3's F2), `{id, sys, on?, at, ship?}`; logged off: `on: false` only with the switch on, else left out (today's rule). **`at` = when the place last changed**, not each reading; `shTrackHere` sends only when an entry's `sys`, `on` or `ship` changed (H4, P6).
- **Members list:** `who` may hold several of one member's characters: drawn as today, one face each.
- **Which of yours were left out:** the server's answer to `hello` (`snap` / `catchup`) carries `you: [ids]`, the characters shown for this socket, to this socket only; a shared one missing from it is "not on this map's list: left out" in On this map as (mockup case Sharing). Nobody else gets `you`.
- **Closed by the server** (`not-on-list` / `blocked`, code 4003): as today, no reconnect (H5). The live line says "None of the characters you share here is on this map's list: ask one of its Admins or Managers to add one, or share another." (or "Every character you share here is blocked on this map's list."), with Try again and Change what I share. Mockup case Refused.
- **D15:** Local-log-only characters can't be proven, so they never reach a shared map.
- **Send to (D2; mockup cases Send to, Send to: Mk Echo, Send to: all online):** in the Intel map's menu (`itRpBtnsHtml`), a line "To: <name> ▾" under the menu's heading, above the Send buttons when two or more saved characters have the Waypoints permission. The list: the selected one first, then the others, logged-off ones greyed with "logged off" (from `ch.live`), and "All online in <system>" (characters `ch.live` places in the selected one's system). Threat Vector's route only for characters in the selected one's system (the route starts there); "All online": EVE's route only (one request each, a reviewer: Threat Vector's route would be up to 20 × N requests). Each request with that character's token (`esiFetch(…, {scope: SSO_WP, id})`); a 401 stops that character only (`itRp.stop` per character). The note says who got it ("Destination set for 3 characters: …").

## 6. Stored data (both ways)
New key `tvWhShare` only. `tvWhTrack`, `tvWhShList`, `tvWhSh:<id>`, `tvRouteSend` unchanged. Reverting the page: the older page ignores `tvWhShare`; on the new server it is a protocol-2 page and shares only its selected character (the others aren't proven by `{token}`).

## 7. UI rules it touches
- **One switch:** the card's Share and logged-off switches are the page's `.mys-sw` (as the Characters tab's Track); labels on the left (`.sh-tr`).
- **One close button:** the card has none of its own (Not now / Cancel close it; the popover keeps its ×).
- **One chevron:** Send to's "To:" button uses `SH_CHEV` (the Maps button's).
- **Subtext:** each row keeps one `.pp-fs` line; the longest made-up one fits at 390 px (mockup check, no sideways scroll); the lede is one sentence.
- **Phone:** Send to's button and items 44 px (`.ctx-menu` rule at ≤ 599 px; mockup check); the card's rows are the Characters tab's 48 px rows.
- **No button inside a button:** the To: list is its own `role="menu"` group after the To: button, not inside it.
- **Colour tokens only:** `.pp-fs[data-l]`, `--text-dim`, `.mys-primary`. check_ui_rules and check_subtext on the patched page at the build.
- **Intel's example:** unchanged (the Intel map's menu isn't in it).

## 8. Info text it touches
- **`whmap#shared`**, a new paragraph: "[What you share] Each shared map asks which of your saved characters are on it; nothing is shared until you choose, and Change in the map's panel changes it. Each one you switch on that is on the map's list appears as its own entry with its own role (an Admin's rights come with its Admin character); a tracked one also shows its system and ship (a Viewer's isn't tracked). Logged-off characters' last place is shared only with the map's switch on. Your characters still appear and leave together when you connect and disconnect, so members may guess they're one person's." Its existing [Your characters] line about the map in front: reworded to "the characters you share there". The build checks the cap with check_subtext.
- **`intel`** [Send destination to EVE]: add "With two or more characters, To: picks who gets it; All online in your system sends EVE's route to each of them."
- **`side#online`**: none. The build greps `CARD_INFO` for "shared map", "the map in front" and "Track" against its diff.

## 8b. Reuse, don't add
| Mockup piece | The page's own |
|---|---|
| Card rows ("On this map") | `.sh-ch`, `.sh-chav`, `.sh-mn`, `.ch-nm`, `.pp-fs[data-l]`, `.sso-tag`, `shAvHtml` (the Characters tab's rows) |
| Switches and labels | `.mys-sw`, `.sh-tr` |
| Section, heading, lede | `.sh-sec`, `.sh-h`, `.wh-note` |
| Share / Not now | `.sh-ca` (the confirm's button row), `.mys-primary` |
| Change link | `.sa-link` |
| Refusal line | `.sh-live.off` (today's) |
| Send to's list items | `.it-rp-btns button` with `<span>` and `<small>`; `role="menuitemradio"` |
| New on purpose | the To: row and its button (`mk-to` / `mk-tob` in the mockup): nothing in the page is a chooser inside a context menu; the build names them `it-rp-to` / `it-rp-tob` beside `.it-rp-mh`. (`.sh-ca` is already a flex row everywhere: no rule for it.) |

## 9. Checks (each case with a mutant that must fail it)
**Server** (`server/test/core.test.mjs`, `worker.test.mjs`; mutants in `server/test/mutants.mjs`; run with `node --test "server/test/*.test.mjs"` and `node server/test/mutants.mjs`):
| # | Case | Mutant |
|---|---|---|
| S1 | `/auth {tokens}` with 3 good and 1 bad token: ticket `own` has the 3, answer `bad: [i]`; all bad → 401 | the bad one kept |
| S2 | `/auth {token}` (protocol 2) still works: `own` = [it] | `{token}` refused |
| S3 | a ticket with 20 characters (37-character names) is ≤ 4,096 characters and read back | cap left at 2,048 |
| S4 | hello `share` [A, B, C]: A Member, B unlisted, C Blocked → `who` = [A] only; B and C in nobody's message | unlisted kept |
| S5 | G1: C Blocked but A listed → the socket joins (not refused); every listed one Blocked → `blocked`; none listed → `not-on-list` | "Blocked if any is" |
| S6 | empty `share` → shown = [the first] if it can join (today's behaviour) | the first ignored |
| S7 | J1: an untracked Admin character in `share` and shown → the socket may edit the list; it has no `here` entry and isn't refused | role from the first only |
| S8 | a Viewer-listed character shown: in `who`, its `here` entries dropped; a Member beside it on the same socket still tracked | role per socket |
| S9 | `here` with an id not shown on that socket → dropped; a shown one's `name` replaced by the proven one | no ownership check |
| S10 | two sockets joined in reverse id order: `who` and `here` come out sorted by id (P1) | join order kept |
| S11 | H4: three `here` within 2 s → one send at once, the rest in one send at last + 5 s from the alarm; nothing scheduled with `setTimeout` (a test spy) | send on every message |
| S12 | recheck: A's corp leaves the list → A leaves `who` and `here`, the attachment is saved; after an `adopt` (the object woken) A stays out (P4) | save only on a role change |
| S13 | recheck with 1,001 own characters across sockets: two affiliation calls (P8) | one call, sliced |
| S14 | `/delete` by a ticket whose second character is Admin → allowed; `/maps` by a ticket whose second character is in `CREATORS` → allowed (P5) | first character only |
| S15 | protocol 2 socket: for a fixed script of messages it receives byte-for-byte what main e50c2b2's server sends (no `ship`); protocol 1 → `old-version` (P3) | `ver < PROTO` translation |
| S16 | `you` goes only to its own socket (the other sockets' messages never contain `you`) | `you` in `toAll` |
| S17 | `own` never in storage (a scan of every SQL table after a join) and never in a `console` call (a spy) | `own` stored |
| S18 | `here` entry `ship`: an integer > 0 kept; a string, 0 or a fraction dropped | any `ship` kept |

**Page** (new `tools/page_checks/characters_share_check.py`, on delivery 0's stand-in login `sso_standin.py` and the stand-in map server `shared_map_bridge.mjs`, both origins, 1440 and 390 px):
| # | Case | Mutant |
|---|---|---|
| C1 | a shared map with no `tvWhShare` entry comes in front: the card opens under the live line; nothing of yours in `here` before an answer (G5) | `here` sent at once |
| C2 | the card lists every saved `ok` character and tracked Local-log-only ones, the selected one first; the Local-log-only switch disabled; an untracked one says "Not tracked: on the list only, no position" (J1, D15) | tracked only |
| C3 | Share with A (tracked), C (untracked) on: hello `share` = [A, C]; `here` has A only | untracked sent with a place |
| C4 | Not now: entry with no ids; the card doesn't open again on the next visit; Change reopens it ticked as saved | asked every visit |
| C5 | G7 off: a logged-off tracked one isn't in `here`; on: sent with `on: false` | `off` ignored |
| C6 | `at` unchanged on a 304 reading and on a reading in the same system; `here` not resent (P6) | `at` = reading time |
| C7 | `you` without B → "not on this map's list: left out" on B in On this map as | `you` ignored |
| C8 | close 4003 (`not-on-list`): no reconnect within 60 s; the line and Try again / Change what I share (H5) | reconnect |
| C9 | Admin: with the selected Admin character on, the card sits above the access list; after answering, On this map as one line (J2) | card under the list |
| C10 | Send to: only characters with the Waypoints permission; a logged-off one disabled; each request carries its own character's token; Threat Vector's route disabled for a character in another system and for All online; All online = one EVE-route request per online character in the selected one's system | the selected one's token for all |
| C11 | Send to: a 401 for one character stops only that one (its line), the others' requests go | a 401 stops all |
| C12 | layout: no sideways scroll at 390 px; Send to's items 44 px; no page errors | — |
Also updated: `shared_map_check.py` (protocol 3 hello, `who` with several entries, sorted ids), `characters_track_check.py` case 10 (`here` now carries `ship` as a type id on shared maps, G8; its mutant flips), `sso_check.py` if `shAuth`'s body changes its stand-in; `check_request_gates.py` (Send to's requests through `esiFetch`, no new site); check_ui_rules, check_subtext, check_html_sinks, check_card_names, page size.

## 10. Hand test (the owner; in the pull request too)
Needs two or three of your saved characters, ideally one on a map's list as Member, one you leave off the list, and one Admin.

**Server first (test Worker).** In Command Prompt, in your clone's folder:
```
git fetch origin
git switch NNN-characters-d4a
git pull --ff-only
cd server
npx.cmd wrangler deploy --env test
cd ..
```
**Then the page:**
```
py -m http.server 8000
```
Open http://localhost:8000/ in Chrome. Afterwards: Ctrl+C in that window, then:
```
git switch main
git pull --ff-only
```
1. Open your test map: the card asks "What you share on …"; every saved character is listed; nothing of yours is on the map yet (a second browser or a private window, logged in as another of your characters, shows only its own pilot).
2. Switch on a tracked Member character and Share: in the other window it appears with its system and ship. "On now" lists it as its own entry.
3. Change: switch on a character that isn't on the map's list: it's marked "not on this map's list: left out"; the other window never shows it.
4. Admin: give one of your untracked characters Admin on the test map (from an Admin window), then switch it on in the first window: the access list shows in your panel; the other window lists it in On now but shows no position for it.
5. Viewer: set your tracked character to Viewer: it stays in On now; its position disappears in the other window.
6. Block it: only that one leaves; your other one stays connected.
7. F12 › Network › the map's WebSocket (WS) › Messages: `who` and `here` lists are in id order; no message carries `own`; your own socket's first answer carries `you`.
8. Logged-off switch: log one tracked character off in game; with the switch off it disappears from the other window within a minute; on, it shows dimmed "logged off".
9. Send to (two characters with the Waypoints permission, one in game): right-click a system on the Intel map: To: lists both; pick the other one: EVE's route sets its destination in game; All online sends to each online one.
10. With all your saved characters logged in (up to 20), reload the map: it connects (settles the UNVERIFIED CPU row; Cloudflare's dashboard › Workers › threatvector-maps-test › Logs shows no "exceeded CPU" error).

**Live Worker, right before you merge** (the new server works with today's page, so it can go first; between the two, a page tab still on the old version shares only its selected character). In Command Prompt, in your clone's folder:
```
git fetch origin
git switch NNN-characters-d4a
git pull --ff-only
cd server
npx.cmd wrangler deploy --env live
cd ..
git switch main
```

## 11. DLA
2.3(c): only the user's own characters, each logged in by the user, shared per map by choice. 9.5: the server learns which characters are one user's for the length of a connection (ticket and attachment), never stored or logged; other members see each shared character as its own entry.

## 12. Delivery 4b (later; after 096's dashboard shows real requests and GB-s)
The panel's design: a Web Lock per map in front (`tv-front:<mapId>`) so the reader tab (`tv-track`) knows which maps no tab has in front; background sockets only send (`hello` with `bg: true`: no snapshot, no ops); one ticket for up to 3 maps; a random 0–30 s delay before each background connect; the old reader closes its sockets when it loses the lock; jumps to background maps as `sys+`/`link+` ops (G6, after checking they match `whAddSys`/`whAddLink`); G9's 3 most recently opened.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| A WebSocket attachment's serialized size is at most 16,384 bytes | https://developers.cloudflare.com/durable-objects/api/websockets/ | 2026-12-13 | verified |
| A Durable Object with hibernatable WebSockets can hibernate after 10 s with no request or event (current behaviour; the runtime decides) | https://developers.cloudflare.com/durable-objects/concepts/durable-object-lifecycle/ | 2026-12-13 | verified |
| A pending `setTimeout`/`setInterval` callback prevents hibernation | https://developers.cloudflare.com/durable-objects/concepts/durable-object-lifecycle/ (hibernation conditions) | 2026-12-13 | verified |
| Free plan: 100,000 Durable Object requests and 13,000 GB-s a day; requests include WebSocket messages and alarm invocations; a connection is one request; incoming messages count 20:1, outgoing free; duration billed at 128 MB; objects eligible for hibernation not billed for duration | https://developers.cloudflare.com/durable-objects/platform/pricing/ | 2026-12-13 | verified |
| Free plan CPU 10 ms per request; 20 signature checks fit | https://developers.cloudflare.com/workers/platform/limits/ (limit, read by a panel helper) | 2026-12-13 | UNVERIFIED: hand test /auth with every saved character |
| ESI's POST /characters/affiliation/ handles up to 1,000 ids a call | `server/worker.mjs` lines 15 and 44 (`AFF_MAX`, `affiliation()`, 089), live since v2026.12.11.3 | 2026-12-13 | verified (project code) |
| An EVE access token carries one character (`sub`) | `server/core/auth.mjs` line 12 (`charOf`) and `eveCheck` | 2026-12-13 | verified (project code) |

## Built (build session, 2026-12-14, v2026.12.14.1, branch `107-characters-d4a`)
Reviewed against main e50c2b2 (unchanged since the plan); the Sources rows the code relies on were opened again at the review (attachment 16,384 bytes; hibernation after 10 s, prevented by a pending `setTimeout`; Workers Free 10 ms CPU per request).
- **The owner's "A" at the build review** ("this is fine", to: "before you've answered for a map, that refusal shows only the card, with one line: \"Your selected character isn't on this map's list: pick which of your characters go on it.\" This is a page-only change, with no new reason code on the server."): `shLiveHtml` shows `shShareCardHtml(m, true)` alone when refused with no answer; `shErr` opens the panel on it.
- **One alarm, two jobs** (a gap found at the review, LESSON #197): the hourly recheck's due time is kept in the map's storage (`room.rk`, kv `rk`), the alarm set to whichever of it and a waiting pilots-here send comes first (`alarmSet`); after a wake the object can't know whether a send was waiting, so the alarm sends once.
- **`/auth`:** the selected character's token must pass (it failing refuses the whole call, as before 107); the others are left out by place in `bad`. Each of CCP's keys is imported once per isolate (`keyOf`).
- **`here`:** a `name` is no longer required (the proven one is used); a socket whose shown characters are all Viewers is refused `viewer` as before. A `hello` that shows nobody is refused with its reason (close 4003); before its hello a socket showing nobody may only say hello (`hello-first`).
- **Proto 1** is refused at hello (as planned), so `forVer`'s protocol-1 step (095's life rounding) went with it; `forVer` now has one step, to protocol 2 (no `ship` in pilots here, no `you`). S15 compares with a recording of main e50c2b2's server, `server/test/proto2_e50c2b2.json`, made by `server/test/proto2_script.mjs` (the test world moved to `server/test/world.mjs` so the script can run against both).
- **Info text:** `whmap#shared` was at 209 of its 210-word cap, so the plan's 101-word paragraph couldn't go in as written: the whole panel was tightened (the new [What you share] in 57 words, every other paragraph shortened) and the detail went to METHODOLOGY.md ("Shared maps: which of your characters are on one"); `intel`'s Send destination paragraph was shortened to make room for To:; `side#sso`'s "Only the map server sees your login" became "your logins … which characters are yours".
- **Send to:** each request passes `{scope: SSO_WP, id}` (`esiFetch` treats the selected character's id as the usual login); the To: line is in `itRpBtnsHtml` so the phone's tooltip gets it too; its list items are `menuitemradio` in the menu and `aria-pressed` buttons in the tooltip.
- **Found on the way:** a reconnected socket never sent its places again until something changed (`hereSent` kept the old socket's key); reset on every open. Share after a refusal didn't reconnect (only a live socket's changed set did): now it reconnects whenever there's no socket (LESSON #197).
- **Behaviour now different, as G6 and D15 say:** a tracked character known only from a Local log no longer adds its jumps or place to a shared map; a saved one does on maps it's shared on.
- **Hand test:** starts with `tools\handtest\handtest.cmd 107-characters-d4a` (it redeploys the test Worker because `server/` changed); the server hand test page (`tools/handtest/handtest.html`) speaks protocol 3 (all your saved characters' tokens, hello with share, here for your own id).
- **Checks:** server tests S1–S18 (36 tests, 46 mutants); `characters_share_check.py` C1–C9, C12 and A (10 mutants); C10, C11 in `route_planner_check.py` (4 mutants); `shared_map_check.py`, `characters_track_check.py`, `characters_check.py` and `check_request_gates.py` follow the new rules.
