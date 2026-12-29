# Plan: set a destination from the Wormholes tab, and drawn routes that follow you

**Status: BUILT as 137, v2026.12.29.5** (branch `137-wh-route-send`), with `wh-panels-manual-plan.md` (a click opens no panel), its part 1. Written by a research session, checked against main f0cce3b (v2026.12.29.4). No open questions.
Mockup, approved by the owner ([stated] 2026-12-29 "looks right to me"): `Claude outputs/routes_from_wormhole_mockup.html`, scripts `roadmap/route-send-mockup/` (README there; 24 checks at 1440 and 390 px, 0 failed on f0cce3b).

**Built, and where it differs from sections 2 to 7**
- One search for every reader: `whRtFind(from)`; `whRtRows` (Routes), `whWay(id)` (a send, a drawn route) read it. Other holes (138) join in `whRtGraph`.
- S10 to S13 were added at the build review. In narrow places "probably gone" is written "Gone?" (a Routes row, the Connections list), with the full words in the hover. The Connections list says EOL where it said "<1h"; its hover has the time left. EXIT turns amber too when the holes to it are at their end: inside a wormhole no dots are drawn before it.
- A k-space system reached by a hole with no gates after it keeps its double ring and count when it is drawn (the mockup drew nothing).
- The phone's tooltip scrolls when it is taller than the map.
- Standing at the entrance in k-space, the dots and ENTRANCE stay (the fresh review found them missing).
- With a shared map in front that doesn't hold the wormhole you're in, nothing can be sent and the kept routes aren't drawn until your own map is in front again (S13); the line says so.

## 1. What was asked
- [stated] 2026-12-29 "also would like to be able to set routes to a k-space system FROM the wormholes tab if the current chain has a k-space exit. if there are multiple, it would use the shortest route."
- [stated] 2026-12-29 "yeah, i'd like to be able to right click a system in the wormholes tab OR in k-space and set route with all of the same options that exist today as far as who it's sent to in-game. while we're at it, current page will remove the drawn route on the intel map when you jump from one system to another. i'd like it to just update the route drawn based on your new location to show progress."
- [stated] 2026-12-29 on the drawn route: "let's do some kind of treatment for the destination."
- [stated] 2026-12-29 "this reminds me, if a route goes through the chain, would it show the route to the entrance and then a route from the exit?"
- Replaces 062's R7 (no Set destination in Routes) and 047's rule that a move clears the drawn routes.

## 2. What to build
**Sending**
- **S1 One rule:** the way runs from where you are, through the chain's holes, by the Routes panel's own search (`whRtRows`), so the exit is the best one. What goes to EVE is its **next stretch of gates and bridges**: from a wormhole, from the exit on; from k-space, to the chain's entrance when the way goes through it ([stated] "the entrance").
- **S2 The way sent is the way Routes shows,** "Shortest" on or off ([stated] "your recommendation works").
- **S3 Where:** the Wormholes system menu (right-click, or hold on a phone), after the tag; an arrow button, and right-click, on each Routes row; Intel's map menu and phone tooltip while you're in a wormhole. Off when the way is by wormhole only, with the reason; a row like that has no arrow.
- **S4 In k-space, Intel's own menu stays as today** (gates and bridges, never the chain).
- **S5 Who and how:** 107's To list as it is, "All online in" your wormhole included; EVE's route (one destination) and Threat Vector's (a waypoint per jump). A line says the way ("2 holes, out at Tama, then 4 jumps by gate"). An item sending somewhere other than the system pressed names it ("to C-J6MT").
- **S6 Sent at once,** also from inside a wormhole (section 4). The note shows on the map you sent from, and names the exit and how many holes away it is.

**Drawn routes on Intel's map**
- **S7 They last through a move:** each is drawn again from where you are and leaves on arrival; Hide all routes clears them, and hides when none is left. In memory only. Threat Vector's route draws one, as today; EVE's doesn't.
- **S8 The destination:** a double ring and a filled `--cyan` tag, "M-CNUD · 11 jumps", counting down (holes included). The tag names the system, so `itMapLabels` skips it. Every drawn route gets one, not the hovered (dashed) one or the route to Home.
- **S9 Through the chain:** the line to the entrance (outlined tag ENTRANCE), dots in the wormhole colour, then the line from the exit (EXIT) to the destination. The drawn route keeps the real destination, so inside the chain it starts at the exit by itself. A tag goes under its system when your own pin is there. A J-space target draws to the entrance only.

**Holes near or past their end** (added at the build review, 2026-12-29)
- **S10** [stated] 2026-12-29 "we should always identify connections that are EOL or likely gone." The way sent stays the way Routes shows (S2); a hole at its end of life or probably gone is said wherever a connection shows. Words from `whLifeOf` (`over` or `stale`: probably gone; 4 hours or less left: EOL), so a default life counts too. On main f0cce3b the chain map and its hover cards say it. These don't: Routes' rows (nothing), its square's line (a hole past its time reads "under 1 h left", an old one with no life set nothing), the Connections list (the same two faults). Places it is added ([stated] 2026-12-29 "yes, start the build." to the list): those three, the line above the send items and the note after a send (both amber, naming the hole), and a drawn route's dots on Intel's map (amber).

**Settled at the build review** ([stated] 2026-12-29 "yes, start the build." to both)
- **S11** While Routes counts from another system ("Routes from here"), its rows have no send arrow: a send always starts where you are. "From where you are" brings them back.
- **S12** Inside a wormhole, Intel's hover names where its jumps are counted from ("6 jumps from C-J6MT") and gives the real way under it ("2 holes, out at Tama, then 4 jumps by gate").
- **S13** Arrival is noticed on every jump, not only while Intel's map shows; drawn routes use the chain of the map in front, as Routes does; the message after a trip to EVE no longer names the Intel map.

**Long lists:** the To list is 107's, unchanged. Routes holds up to 30 pins and scrolls in its panel, as today. Drawn routes can now add up over a session: Hide all routes clears them. Recommended: no limit. Other options: keep the newest 10; clear them on a new destination.

## 3. Where to look
- `itRpGo` (its guards, errors ROUTE-01, SSO-07, SSO-08 and the logged-off question must all hold for a send from the Wormholes tab), `itRpBtnsHtml`, `itRpToHtml`, `itRpToPress` (redraws only Intel's menu and tooltip), `itRpHereSys`, `itRpToTvWhy`, `itRpNotePaint` (writes only into `itm.box`).
- `whMenuHtml`, `whMenuAct`, `whMenuKey` (moves only through `button.wh-mi`), `whRtRowHtml`, `ctxMenuOpen`.
- `itMapRefresh` (`itm.pinned.clear()`), `itMapRoute`, `itRpPath`, the draw's `D[i] > 0` test.
- **One search for all drawn routes,** kept by a key like `whRtRows`'s. The mockup searches once per route, with your pins swapped out and back: don't build that. Nothing on a timer; nothing on a hover beyond today (LESSON #120).
- **113 (queued)** pauses Intel in a wormhole and removes `whEntry`: the map then has no system of yours there. S3's Intel menu and S7 to S9 must work without `itm.home` and `itm.D`. Whichever lands second fits the other and runs its check.
- **`favorites-plan.md` (draft)** and `eve-scout-research.md` build on this item's rule: best built after it.
- To see while building: a destination with a report on it (its ring and label), a tag at the map's edge, two destinations close together, a shared map in front, a way that goes back into the chain (two exits).
- **Meets DLA:** nothing new. The same request, on a press, to your own characters.

## 4. A destination set inside a wormhole
[stated] 2026-12-29 "i think we've tested this before. i know i can set a route to k-space from j-space using the in-game map. it just wont show any waypoints until i exit j-space and it has a point of origin." That ESI's behaves the same is hand test step 8.

## 5. UI rules it touches
- Menus: the page's two menu looks, no close button; Esc, a press outside or a pick shut them; arrows reach the new items. One close button on the note (`.x-close`).
- The row's arrow is its own button beside the name (no button in a button), `.sh-ico`, 44 px on a phone. The phone menu stays on screen when To opens.
- Colour tokens only on the canvas too (`--cyan`, `--it-wh`). No animation. No sideways scroll at 390 px.
- The Intel example draws no kept routes: unchanged; the build looks.
- No conflict found.

**Info text it touches** (tried: `check_subtext` 0 problems at today's limits)
- `whmap` [Focus and adding]: part 1's wording.
- `whmap` [Routes]: "For reference only: nothing is sent to EVE." becomes "The arrow sends it to EVE (right-click too)."
- `intel`: none becomes wrong.
- CLAUDE.md: 062's "No Set destination: nothing goes to EVE (the owner)" and 056's "Only the map's own click on a system opens it"; METHODOLOGY.md ~782.

## 6. Reuse, don't add
| Mockup piece | The page's own |
|---|---|
| `mkGo`, `mkPost`, `mkNote` | `itRpGo`, `itRpNote`, `itRpNotePaint` given the map to show on |
| `mkBtns`, `mkI` look | `itRpBtnsHtml`'s items; `.wh-mi` in the Wormholes menu |
| `mkMenu` | `ctxMenuOpen` |
| `.mk-rb` | `.sh-ico` |
| `mkPlan`, `mkRuns` | new on purpose: one function giving the way, its exit and its stretches from `whRtRows`'s result |
| `tag`, `ring` | new on purpose: the map has no tag or double ring; EXIT and the destination share them |

## 7. Checks
**Tried on a scratch copy of f0cce3b** (part 1's two changes and S7's first line): `route_planner_check` (without mutants), `wormhole_routes_check` 0 failures; `intel_home_check` fails its "a move: the map's kept routes cleared" case on purpose. Its "Hide all routes clear of the top row" case fails only because it presses the same system again, which now hides the route that stayed. Both turn round.

New `tools/page_checks/wormhole_route_send_check.py`, 1440 and 390 px, made-up logins, a stand-in for the waypoint request, a mutant for each:
1. From a wormhole with two exits: the better one is used, and the other when it becomes better.
2. EVE's route sends one destination; Threat Vector's a waypoint per jump from the exit, in order, the first clearing.
3. From k-space through the chain: only the way to the entrance is sent.
4. By wormhole only: off, nothing sent, no arrow on the row.
5. To: another character, All online in the wormhole, a logged-off one.
6. No login, no permission, the switch off, a 401 and a 403: the same notes as Intel's, on the Wormholes map.
7. A drawn route after each jump is one shorter, stays inside the chain, and goes on arrival; Hide all routes hides with the last.
8. ENTRANCE, EXIT and the destination's count (read from what was drawn, not from pixels).
9. A redraw with nothing changed searches nothing.

**Stored data:** none new. Safe both ways.

## 8. Carrying cost
(1) 2 to 3 minutes on a full run (ESTIMATE). (2) About 3 KB served (ESTIMATE; 741,715 of 800,000 at the plan). (3) About 8 lines in CLAUDE.md, a row in tools/README.md. (4) Later features: anything that sends a destination uses the one rule in S1; drawn routes no longer vanish on a move.

## 9. Hand test
In Command Prompt, in the clone's folder: `tools\handtest\handtest.cmd 137-wh-route-send` (it opens http://localhost:8000 in Chrome); to go back, `tools\handtest\handtest.cmd main`. Log in with the character you'll fly, with Waypoints allowed, and turn on Use my game location (your profile, Characters), so the page sees your jumps. The Wormholes tab needs a map with a few systems.
1. Wormholes tab: press the Routes button (top left of the map, the lower of the two). Click two different systems: Routes stays open, and the corner brackets move to the system you clicked.
2. Type "Jit" in "Pin a system" without pressing Enter, then click a system: "Jit" is still there.
3. Press the System button (the ringed planet, above Routes): it shows the system you clicked last. Click another: it changes to that one.
4. Press the System button again to shut it. Click a system: nothing opens.
5. In the game, clear your route and jump from k-space into a wormhole. On the page, open the Wormholes tab and press the Routes button. In "Pin a system" type a k-space system a few jumps from where you entered, and press Pin.
6. On that system's row, press the arrow, then "Send destination to EVE (EVE's route)". In the game, check it is your destination.
7. On the map, right-click the line of the hole you came in by and press "EOL <4h". Pin a system on the side you came from (its row goes back through that hole): the row says EOL in amber, and its arrow's menu names the hole.
8. On the first pin's row, press the arrow again and choose "(Threat Vector's route)". Jump back out: the game shows the waypoints.
9. Open the Intel tab. The route is drawn, with the destination's name and jumps on it. Jump one system along it: the line and the number are one shorter.
10. In k-space near your entrance, on the Wormholes tab, right-click a wormhole of your chain: the menu offers the way to the chain's entrance.

## Sources
| Fact | Source | Checked | State |
|---|---|---|---|
| The autopilot can't plot a route while in wormhole space | CCP support, https://support.eveonline.com/hc/en-us/articles/203273861-Can-t-set-route-to-destination | 2026-12-29 | verified |
| A destination set on the in-game map inside a wormhole is kept; its waypoints show once out | the owner, in the game (his report) | 2026-12-29 | verified by the owner |
| A destination, or a list of waypoints, sent through ESI from a wormhole behaves the same | none found | 2026-12-29 | UNVERIFIED: hand test step 8 |
