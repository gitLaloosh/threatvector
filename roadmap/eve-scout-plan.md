# Plan: EVE-Scout's Thera and Turnur holes on both maps

**Status: BUILT 2026-12-31, v2026.12.31.2 (build queue 138).** What the build settled is in section 5a, what it did differently in 5b.

Mockup, approved by the owner ([stated] 2026-12-29 "yes"): `Claude outputs/eve_scout_mockup.html`, scripts `roadmap/eve-scout-mockup/` (README there; 26 checks at 1440 and 390 px, 0 failed). One change since: the ship starts at Battleship (E7).
Research, his quotes in full and what was weighed: Project doc `claude/roadmap/eve-scout-research.md`. Where it differs, this plan wins.

## 1. What was asked
- [stated] 2026-12-29 "look into how we can integrate eve scout's public j-space data into the site. it would be great to be able to integrate their info into the map for navigation."
- [stated] 2026-12-29 "we'd want to generate a j-space map that represents all of the eve-scout data we're using. it would be separate from the user's map and any shared maps. then you could show both the entrance to the chain portion of the route and the exit to the destination portion at the same time."
- [stated] 2026-12-29 "as far as tracking goes, whatever map the user has in front, track their jumps there (for the k-space entry/exit systems as well as j-space systems along the way) as long as it's not the read-only eve-scout map."
- [stated] 2026-12-29 "we should probably record turners regardless since they provide so much mobility, no?"

## 2. The data
- **E1 One list,** `https://api.eve-scout.com/v2/public/signatures`, read straight from the browser ([stated] "Direct from browser (Recommended)"): no login, no added headers, no cache-busting, cookies left out, a time limit. It holds the holes out of two hubs, Thera and Turnur: 27 on 2026-12-29.
- **E2 When it is asked:** never on a timer. Only when the copy is over 5 minutes old and one of these happens: the EVE-Scout map opens (switch on or off); with the switch on, Routes opens, a route is drawn or sent, or you change system while a shown route uses one of these holes. **At most once in 5 minutes whatever happens,** a failed ask included; a browser's tabs share one copy and one clock ([stated] "we just need another one after the next 5 minutes has passed").
- **E3 Every answer is checked** (one list of needed fields, in one place): `id`, `signature_type` (only `wormhole`), `out_system_id`, `out_signature`, `in_system_id`, `in_signature`, `wh_type`, `wh_exits_outward`, `max_ship_size`, `expires_at`.
  - An entry that fails, or names a system the page doesn't know, is left out. Extra fields are ignored. Any hub is taken, not only the two.
  - A size the page doesn't know counts as small.
  - Not a list, or more than half the entries failing: "format changed" (WH-10). No answer: WH-09. Either way the last good copy stays while its holes live, routes go on, and it asks again under E2.
  - An empty list is a good answer.
- **E4 Kept:** new key `tvScout` `{v: 1, at, asked, holes}`, only the fields above. **The scouts' names are dropped as the answer is read,** never kept or shown. Everything from outside goes through `escapeHtml`.
- **E5 Time left** is worked out by the page's own clock from `expires_at`, never from `remaining_hours`. A hole past its time goes at the next draw. Their time is an estimate that can run an hour long, and says nothing of mass: the panel says so.

## 3. Routes
- **E6 One switch,** "EVE-Scout's holes", off at first ([stated] "Off (Recommended)"), for both maps, shown in three places: the Routes panel, Intel settings → Routes and the EVE-Scout map's panel. Off: routes ignore these holes.
- **E7 Your ship:** Frigate or destroyer, Cruiser or battlecruiser, Battleship, Freighter, Capital. Routes skip holes it doesn't fit. **Starts at Battleship** ([stated] "3. yes"). Kept in this browser.
- **E8 Time:** a hole with under 1 hour left is skipped ([stated] "At least 1 hour (Recommended)"); under 4 hours it is used and flagged.
- **E9 One graph:** gates, your bridges, your chain and these holes, in the Routes panel's own search (`whRtRows`). "Your chain" is the map in front, or the one before it while EVE-Scout's is in front (E15). The same connection in both: yours wins.
- **E10 Intel's map in k-space uses that same graph while the switch is on,** your chain included ([stated] "4. yes"), so both maps give one route. With it off, `wh-route-send-plan.md` S4 stands: gates and bridges.
- **E11 A hole step says what to warp to:** "In B-5UFY, warp to KRV-733: Thera, extra large, about 11 h left.", under "By EVE-Scout · 3 min ago", in the send menus and in the note after sending. The Routes strip's line gets the same.
- **E12 Not changed:** alerts, Near You, jump counts, the alert glow, Paths to you.

## 4. The EVE-Scout map
- **E13 In Maps,** right after Your map: "EVE-Scout. Public holes from Thera and Turnur, read-only. 27 holes, 3 min ago".
- **E14 Read-only and fixed** ([stated] "5. yes"): each hub in the middle, J-space and nullsec on its left, lowsec and highsec on its right, A to Z within each; the hubs side by side, one above the other under 900 px. No dragging, + Add, status, lock, removing or pasted scan. Mass and Share are off with the reason; Types and Sites work. A system's menu: its hole (both IDs, type, size, time), the send items, Pin route, Routes from here, Open in the System Analyzer, Copy the name, Favorites if that is built, and **Add this hole to your map** (to E15's map).
- **E15 You are followed on it,** as are your tracked characters. **Your jumps go to the map that was in front before it,** your own or a shared one ([stated] "the third choice you recommend is the better fit. good call").
  - That shared map stays connected meanwhile, and its Viewer and offline rules and 113's "weren't saved" line hold as if it were in front.
  - 113 opens the page on the last map used: if that is EVE-Scout's, the map before it is kept too; your own when it isn't known.
- **E16 The panel** (the pill "27 holes · 3 min ago"): the switch, your ship, "Routes can use 18 of 27: 9 too small for your ship", what the times are worth, and "Scanned by EVE-Scout's volunteers: eve-scout.com ↗". Trouble turns the pill amber.
- **E17 Intel's map,** switch on: each k-space exit has a small purple mark, a diamond zoomed out, THERA or TURNUR zoomed in, faint when a route can't use it; its tooltip gives the signature, size, time and age.

## 5. Recording jumps
- **E18 Turnur always:** a jump into or out of Turnur (30002086) is recorded as a hole when the other system isn't its gate neighbour in the page's own table, on EVE-Scout's list or not, with the switch on or off. Never when EVE says docked.
  - Dying in Turnur, a clone jump, a cyno or a filament looks the same, and the Local log can't say docked. So one that isn't on the list shows "Added Turnur ↔ X: no gate joins them." with **Undo**.
  - **Only a jump the page saw itself** (the build review, 2026-12-31; [stated] "ok" to this fix): the first reading after a gap never records a k-space pair. Without this, stopping Intel in Jita, taking gates to Turnur and starting Intel again would record "Turnur ↔ Jita". The Local log's own jump lines (`itTick`, `shTrackTick`) count; `itScan`'s reading and an EVE reading with `cut` don't.
  - Between two other k-space systems, only a pair on EVE-Scout's list is recorded; nothing else is guessed.
  - A k-space pair makes no entry in Intel's own wormhole list (`itWhJumpAdd` is for k-space ↔ J-space).
- **E19 Details filled in** ([stated] "1. yes"): a recorded jump that matches a listed hole gets both signature IDs, the type, size and time left, only where yours are empty. Later changes on their list never touch it.

## 5a. Settled at the build review (2026-12-31, on main c9aea2d; [stated] "your recommendations look fine.")
- **R1 Stranded (140):** EVE-Scout's holes never count as a way home (`whStrWork`): their mass is unknown and they may be closed. One added to your own or a shared map counts as any hole there. The same graph rule holds for `whHomeOne`: your chain only.
- **R2 The route to Home on Intel's map** uses these holes too while the switch is on, so the line drawn and the route sent agree. "N jumps from Home" stays by gates.
- **R3 The list's age:** "3 min ago" is when the page asked; copies have been seen 8 to 15 minutes or more behind. The panel adds "Their list can run about 15 minutes behind."
- **R4** Your ship filters only EVE-Scout's holes; your own chain's are used as before.
- **R5** On the EVE-Scout map a right-click on a line shows the hole's details, read-only. Only you and your tracked characters show there.
- **R6** In a wormhole, 113's EXIT tags mark only your own chain's exits; EVE-Scout's exits say THERA or TURNUR.
- **R7** Undo on a shared map removes only what that jump added, for everyone on it.
- **R8** The map before EVE-Scout's deleted: your own map takes over. Refused or offline: 113's "wasn't saved" line.
- **R9** The unused place `whLnMenuBy` worked out on wide maps (left by 139) goes.

## 5b. As built
- Prefix `evs…`, a block of its own after Favorites. `tvScout` also keeps `err` (the last ask's code). The switch, the ship and "this map is in front" are in `tvScoutUse` `{v: 1, on, ship, front}`; `tvWhFront` keeps the map behind it, so an older page opens on that one.
- `sh.front` doesn't change while EVE-Scout's map is in front: it lies over the map before it (`evs.front`, `evs.base`, `evsOnBase`), so that map stays connected without a second connection path.
- The fresh review (12 findings, then 5 on the fixes, all fixed before the long run) added: the list asked too when Routes was left open and its tab comes forward (the first look after a load as well), or when no hole is left and a route shows; Undo waits while a shared map takes no changes and keeps a system you wrote on.
- **The T badge (v2027.01.01.1, asked for the day it went live; a picture of it approved first):** on your own and shared maps a system one of their holes leads to has a T at its card's bottom right, the padlock at its left: lilac Thera, gold Turnur, both when both. The hover card and the System panel say the hole. So the list is now asked too when a system is added to the map or one on it is entered, the routes switch off or not (E2 said never); still once in 5 minutes at most. Nothing about it is saved or sent to a shared map.
- The hubs stand 90 px apart, and both use the same 270 px arms (the mockup: 340 and 210).
- The way in words says "your way into Thera", not "into the chain", when the next hole is EVE-Scout's.

## 6. Left out
- **The daily check for changes to their API** and the message asking their OK: a backlog item of its own ([stated] "build w/out the daily checks for now. just create a backlog item to follow up on."). E3 is the build's own check.
- Reading the ship you fly; a list of the holes; fetching through the map server (possible later without a change to the look).

## 7. Carrying cost, as planned
(1) 3 to 5 minutes on a full run (ESTIMATE). (2) About 6 KB served, 10 to 12 at the build review (ESTIMATE). (3) About 14 lines in CLAUDE.md, a row in tools/README.md, one in NOTICE.md. (4) Later features: a new outside host to keep working with; anything that lists maps or asks "which map is in front" must know this one takes no changes. The real figures are in the pull request.

## Sources
| Fact | Source | Checked | State |
|---|---|---|---|
| The list's address, its field names, 27 entries, `public, max-age=300`, readable by a browser on another site | A live answer from https://api.eve-scout.com/v2/public/signatures in the owner's browser | 2026-12-29 | verified (from localhost: hand test step 1; from threatvector.space: open the EVE-Scout map once after the deploy) |
| It covers Thera and Turnur | https://github.com/Signal-Cartel/EveScout (not a secondary source: EVE-Scout's own repository; a stored copy of 2026-10-03) | 2026-12-29 | verified |
| `out_*` is the hub's side; `wh_exits_outward` true = `wh_type` on the hub's side, K162 on the other; `wh_type` never K162 | Secondary: another mapper's research from EVE-Scout's API document and live samples, https://github.com/arrglarks/polarized/issues/220 | 2026-12-31 | UNVERIFIED: hand test steps 1 and 5 |
| `max_ship_size` is small, medium, large, xlarge, capital or unknown | Secondary: the same, https://github.com/arrglarks/polarized/issues/220; medium, large, xlarge and capital also in the owner's live answer | 2026-12-31 | UNVERIFIED: small and unknown only; E3 takes any other word as small |
| `expires_at` is an estimate, up to an hour long; no mass or end-of-life field | Secondary: the same, https://github.com/arrglarks/polarized/issues/220; no such field in the owner's live answer | 2026-12-31 | UNVERIFIED: hand test step 1 (time left against the game's Show Info) |
| Turnur is 30002086 with gates to Uisper, Aset, Isbrabata and Zarzakh; Thera is 31000005 | https://github.com/gitLaloosh/threatvector `index.html` (CCP's static data, read by running the page; not a secondary source: CCP's own data) | 2026-12-31 | verified |
