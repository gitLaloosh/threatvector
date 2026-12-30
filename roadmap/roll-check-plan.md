# Wormholes: who gets stranded if this hole closes (was "Roll Check")

**Status:** BUILT 2026-12-30 with 141 (roadmap/conn-type-picker-plan.md) on one branch; what was done differently is in section 12. Planned 2026-12-29 as build queue 140.
**Mockup:** `Claude outputs/connection_menu_mockup.html` (scripts `roadmap/conn-types-stranded-mockup/`); before it `roll_check_mockup.html`, look **B** with "On the map too" on; A and C were turned down.
**Backlog:** "Wormholes: a roll check" in `areas/dscan-backlog-15.md`.

## 1. What the owner asked for (all [stated] 2026-12-29)
- "add a backlog item for a "roll check". clicking the button lets you know if any members of the map you're on (shared or otherwise) will be rolled out of the hole you're currently in by doing so.", then "actually just plan it."
- Where: "1 and 2 together works." → the Mass panel and a connection's right-click menu.
- After the first mockup: "maybe we dont need the roll check if we automatically show who would be cut off" → **no button; it's always shown.**
- On red only when a step can close the hole, calmer otherwise: "true, so let's change the visual representation of it. try to re-use the look of the pilots in system icon to some extent but make it prominent. a warning symbol with the pilot icon and a number maybe? give me some options to look at."
- On green at 0 with members unknown: "can we use green here? should we not?" Answer given: no (D7). Then "ok it looks good. let's do it" (the colours, and the tab on the map).
- The look, after seeing all three: **"let's go with option B"**.
- The word, after queueing: "should/could we change the "cut off" verbiage to say "stranded" instead?", then "yes" to the wording in section 3 → **the page says "stranded", never "cut off"** (this plan's "cut off" is only its name for the answer in D3).
- Pilots whose place isn't known: "ok, let's say "2 not tracked"" (in place of "can't tell for 2"); then "if they're offline, is there really any point to calling it out?"; then, on seeing it gone, "having the "not tracked" line might help people notice that they've forgotten to turn on tracking for pilots they have active in the hole."; then "yes" to D6 → **only your own characters, as a reminder.** Other members' are never listed.
- Who counts: "players will have multiple alts. some of them my be dedicated to their k-space activities. we should probably limit "stranded" status to those who are in j-space (or a turner hole?) but outside of the hole UNLESS thay are in one of the entrance or exit systems to j-space. make sense?" → D5a.
- Earlier questions, "1. yes, 2. yes, 3. sounds good, 4. raise it": a mockup first; it warns by itself on a step that can close the hole (told that it counts the rolling pilots too); far-side pilots in k-space listed last and counted apart; the Mass info panel's word limit goes up.

"The hole you're currently in" is read as the wormhole system you're in; "rolled out" as losing the way back to it.

### At the build review (2026-12-29, built together with 141; the owner: "yes regarding 1 to 3. start building on one branch.")
- The combined menu, as in `connection_menu_mockup.html`: the sign first, then 141's types, then life, mass and size.
- The only other way back is a hole that's probably gone: still stranded, and the open list says "⚠ There is another way, but J135449 → J124046 is probably gone." (the first such hole on it).
- After Track is pressed, until a place arrives (or for good without the location permission): "Tracking Mk Hotel: no location yet." in the open list.
- D4's words come from 137's `whRtLifeTxt` (EOL and probably gone, default lives too), not `WH_RT_LIFE` alone.

## 2. The answer
One connection is taken out of the chain, and each pilot's way to your side is compared before and after.

- **D1 Your side.**
  - Mass panel: the system picked in "End up in" (`H.fin`; in a run `pl.fin` with the run's `here.id` / `there.id`). During a roll you may be in the far system yourself, so your own position would turn the answer around.
  - Connection menu: the end nearer the selected system, by the chain before the cut; not connected: nearer to where you are, else `l.a`. (Until v2026.12.30.3 where you are came first; section 12.)
  - The open list names it: "If this closes, seen from J123456".
- **D2 The ways counted.** The chain's connections and stargates, as Routes does (`whRtGraph`, `itRpSearch`), every step costing 1.
  - A connection past its time or probably gone (`whLifeOf`: `over` or `stale`) isn't a way. The one being checked always counts in the "before" search, whatever its life says.
  - Jump bridges are left out: the page can't know who may use one.
- **D3 For a pilot whose system is known:**

| Before | After | Answer |
|---|---|---|
| a way | none | **Cut off** |
| a way | a longer one | **Longer way back**, with its jumps |
| a way | the same length | not affected, not listed |
| none | none | not connected now, not listed |

  One closed hole cuts off everyone beyond it or nobody: if one of them has another way round, they all do. So the list is one or the other, never both.
- **D4 A longer way that may not hold** says why, in Routes' own words (`WH_RT_LIFE`, `WH_RT_MASS`, `WH_RT_SIZE`) and "N by gate": "3 jumps · critical mass".
- **D5 Who is checked.**
  - Shared map in front: everyone in `m.here`, plus your own tracked characters that aren't shared there (`shMyPilots`, merged by id; in your browser only, never sent).
  - Your own map: your tracked characters.
  - The "show logged-off pilots" setting doesn't apply: a hidden pilot must not make the answer look clean. Logged-off and status-unknown pilots with a known place count, and are listed dimmed with their word.
- **D5a Who counts, by place** (the owner, section 1). A pilot counts, for stranded and for a longer way back, only when:
  - in wormhole space (`whIsJ`, which takes in Thera), or
  - in a k-space system with a mapped, live connection of its own (D2's test; the one being checked always counts): one of the chain's entrances or exits.
  - Anyone else in k-space is left out of the number, the names and the map's tab. The open list says how many: "1 elsewhere in k-space, not counted."
  - **A pilot in a wormhole this map doesn't show** isn't counted and isn't mentioned (the owner, 2026-12-29, at the build review, turning down a line for it: "i think it's better not to mention them.").
  - **Turnur** is a k-space system, so it follows the same rule: a pilot there counts once a hole from Turnur is on the map. If 138 is built, EVE-Scout's own list of Turnur holes doesn't make it an exit of your chain by itself.
- **D6 The reminder: your own characters with Track off** (`chList` less `shTrack`), the same on both kinds of map. By what EVE last said of each (`shOnNow`):

| The character | The sign | The open list |
|---|---|---|
| online | "1 of yours not tracked" | "Online, not tracked: Name" and a button |
| logged off | nothing | nothing |
| not known | nothing | "Not tracked: Name" and a button |

  - For a character with Track off, EVE is asked only while "Show when I'm online in EVE" is on (`ssoOn.show`, off by default; `chTrkWant`), so "not known" is the usual case. This item asks EVE for nothing more.
  - The button: one name, "Track" (turns its switch on: `shTrackSet(id, true)`); several, "Characters" (opens the profile's Characters tab, where each has its own switch), so k-space alts aren't all turned on in one press.
  - Never listed: other members' characters without a place. `m.who` holds only characters whose page has the map open; one without a place is logged off, has Track off or is a Viewer's, and the page can't tell which. Each owner sees the reminder on their own page.
  - The open list always ends with "Only pilots sharing their location are checked." (your own map: "Only your tracked characters are checked.").
- **D8 Offline shared map** (`m.conn !== 'live'`): "?", "Can't check", "The map is offline". No sign on the map.
- **D9 It never changes anything by itself:** no save, nothing sent. Only D6's Track button changes something, the same as that character's own Track switch (on a shared map where it is shared, its place is then sent). A Viewer sees it all.

## 3. How it shows
- **D7 The sign (look B).** A box with the sign at the left: the pilot inside a warning triangle and a big number; then a bold line and a small line; the page's chevron at the right.

| State | Colour (token) | Sign | Bold line |
|---|---|---|---|
| Someone cut off, and this step can close it (`hmShare(pl.P, st.m) > 0`) | red `--danger` | triangle, number | "Stranded if this jump closes it" |
| Someone cut off, no run, and the hole's Mass is < 10% | red | triangle, number | "Stranded if it closes, and it's under 10%" |
| Someone cut off, otherwise | amber `--amber` | triangle, number | "Stranded if this closes" |
| Nobody known | gray `--text-dim` | pilot, 0 | "Nobody known would be stranded" |

  - **0 is always gray** (cyan at "nobody unknown" went with the count: the page can't be sure of that on a shared map).
  - **Never green:** green on this pilot symbol already means "pilots online here" on the map, and the panel's Safe is cyan. Never "nobody" without "known".
  - The small line: the names (`shNames`, "(you)" on your own), then D6's "N of yours not tracked". The names shorten when there's no room; that part never does.
- **D10 Where.**
  - New Run: right under the Hole picker, above the type (it doesn't need one). Not with "Another hole (type it)", nor while "Pick a hole" shows.
  - This Run: inside the run's pinned line (`hmSumHtml`), so it stays in view while the steps scroll. Not once the run is finished. Not on Cheat Sheet or Saved Runs.
  - Connection menu: first under the heading, above Life. The menu is 330 px wide.
  - It replaces the first mockup's button, toolbar icon and separate warning line. The step card's own words stay.
- **D11 A press opens the list** under it (closed at first; memory only; one state for the panel, one for the menu):
  - its edge and tag take the sign's colour;
  - heading: "4 would be stranded" (or "Nobody known would be stranded") and D1's line; "1 of them in k-space, locked out" when it applies (they lose the way in but aren't trapped);
  - rows: portrait, name, system, ship when known. Online first; within that, wormhole space before k-space, since only the first are trapped;
  - then D5a's "elsewhere in k-space" line, D6's reminder with its button, and D6's last line.
- **D12 On the map:** the same count on the hole's own line, above its gauge, as the map's pilot tab is drawn (`whPilTabs`) with a warning triangle before the pilot. Only amber or red, only for the connection whose menu is open or that New Run or This Run is on, and only while that is open. A fixed size on screen; also when zoomed far out.
- **D13 It stays true by itself.** Worked out again when places, the chain, the hole picked, the finish side or the step change: `hmPaint` and `whPaint` already run then. A `here` message redraws the map today but not the panel: hook the sign's own box in, never the whole panel (a typed field must keep its focus). Kept by a key of what it depends on, redrawn only when its words differ, no timer except what the panel has. A life running out counts at the next redraw.

### Long lists (the owner's rule, 2026-12-16)
A shared map can have dozens of pilots (a page sends up to 50, the page reads up to 200); usually under 10. The list is closed until pressed, shows 8 rows, then scrolls in its own box (mocked with 30). D6's reminder is one line, two names and "N more", all on hover. Other options: folded by system, or names only.

## 4. Tried on the real page (2026-12-29)
Project doc `claude/roadmap/roll-check-proto/try.py`, D2 and D3 on main f0cce3b with made-up pilots, each as expected:

| Case | Answer |
|---|---|
| Home–A–B and Home–C, Home–A cut | A and B cut off; C not affected; a pilot off the chain not connected |
| Home–A–B–Home, Home–A cut | nobody; A's way 1 → 2 jumps |
| the same loop, B–Home past its time | A and B cut off |
| Home–A–Jita and Home–Amarr | nobody; A 1 → 13, Jita 2 → 12 jumps, by gates |
| Home–A–Jita, no other exit | Jita and Amarr both lose the way; since D5a only Jita counts |
| the cut connection itself past its time | A still cut off |
| seen from A | Home cut off, B not affected |

About 4 ms a check with 60 pilots (sandbox). D5a: an alt in Amarr isn't counted, in Jita (an exit) he is, next door to Jita he isn't; in Turnur only with a live hole on the map.

## 5. UI rules it touches
- Not colour alone: every state has its words, and the triangle only shows when someone is cut off.
- A real button with `aria-expanded` and a label with the number, the words and the names. The sign's words are announced (`role="status"`) only when the state or number changes.
- No button inside a button; one chevron (`IT_CHEV`); no close button: a second press closes it.
- Colour tokens only (the mockup's hand-typed ink colours don't go in). Phone: 44 px, no sideways scroll at 390 px.
- Drawing cost: D13. Intel's example: not touched. Conflicts: none.

### Reuse, don't add
| Mockup piece | From the page |
|---|---|
| Search | `whRtGraph`, `itRpSearch`; new: neighbours that skip one connection and dead ones (`whRtNb` can't) |
| Pilot rows (`row`) | `shPilRowsHtml` / `.sh-pr`, with the system in its dim text |
| Names; the reminder | `shNames`; `chList`, `shTrack`, `shOnNow`, `shTrackSet`, and the page's way to the Characters tab |
| The open list's box (`.rc-box`) | `.hm-now` with `hm-v-risky` / `-slow` / `-safe`, `.hm-top`, `.hm-sub`, `.it-gtag` |
| The tab on the map | `whPilTabs`' drawing, taken out into one function both use |
| New on purpose | the answer (one pure, top-level function), the sign's HTML and its redraw; the sign's class and the 8-row list's; the triangle-with-pilot SVG (our own) |
| Not built | looks A and C, `.rc-go`, `.rc-warn`, `.rc-row` |

## 6. Info text it touches
- `whmap#mass`, new: "[Stranded] Pilots in wormhole space, or at a k-space exit, who lose their way back to your side if this hole closes. Red: it can close now. Only pilots sharing their location are known." It held 265 words, its limit: `INFO_ALL_MAX_BY_KEY` raised to the final count, 297 (the owner: "raise it", told about 292).
- `whmap#shared`, `IT_EX_NOTES`: nothing becomes wrong.

## 7. CCP's licence (digest Project doc `claude/reference/dla-planning-notes.md`)
2.3(c), tracking players: only places members already chose to share on that map, and your own characters', are read, in the browser. Nothing new is stored or sent. 2.5: no new requests to EVE.

## 8. Checks
New `tools/page_checks/stranded_check.py`, each case with a mutant that must fail:
1. Section 4's seven cases, on the built function.
2. Your side: "End up in" both ways, also with you in the far system during a run; the menu from where you are, two jumps off, then from the focus.
3. Each state of D7's table: its colour, number and words, the open list's colour the same. 0 is gray on both kinds of map.
4. Red comes with a step that can close the hole and goes with the next that can't.
5. A logged-off pilot with a known place counts with the setting off; another member with no place is named nowhere.
6. Your own tracked, unshared character counts and is never in what the page sends.
7. A `here` message with the panel open changes the number, keeps a half-typed field and the focus; an unchanged one redraws nothing.
8. Offline: "Can't check", nothing on the map. A Viewer: shown, nothing sent.
9. The map's tab: only for the open connection, gone when the panel or menu closes, none at 0.
10. "N of yours not tracked" is whole at 390 px with long names; 30 pilots: 8 rows, then a scroll; 44 px; no sideways scroll.
11. A pilot name with HTML in it is shown as text.
12. D5a: in k-space away from any hole: not counted, not named, in the "elsewhere" line. At an exit: counted. At an exit whose hole is past its time: not counted. At the far end of the hole being checked: counted. Turnur with and without a hole on the map.
13. D6: each row of its table, on both kinds of map; Track turns on that one character and the reminder goes; with two names the button opens the Characters tab and turns nothing on; no request to EVE that wasn't made before.

Existing checks to run: `wormhole_mass_check`, `mass_sheet_check`, `wormhole_menu_check`, `wormhole_lines_check`, `wormhole_look_check`, `shared_map_check`, `characters_share_check`.

## 9. Hand test
Two of the owner's characters tracked: one in Home, one a jump away.
1. Open Mass on that hole: amber, 1, the second character's name; the same tab on the map's line. Right-click the line: the same.
2. Jump it home with the panel open: 0 without a press.
3. Add a second connection that loops back: 0, and the open list says it has a longer way back.
4. In a run, with it on the far side: red on the step that can close the hole.
5. On a shared map with a corp mate; then with the mate's page closed (he is no longer counted; the open list's last line says why).
6. Turn Track off for the second character while it's in the game. With "Show when I'm online in EVE" on, the sign says "1 of yours not tracked" (EVE is asked about once a minute); with it off, only the open list names it. Press Track: it counts again.

## 10. Carrying cost (ESTIMATES)
1. Checks: about 3 minutes a full run.
2. Served page: about 3 KB (741,715 bytes now, ceiling 800,000).
3. CLAUDE.md about 6 lines, LESSONS_LEARNED.md none expected, tools/README.md 1.
4. Later features: a new kind of way between systems must decide whether this counts it.

## 11. Order
138 (EVE-Scout) touches the same route code: re-read `whRtGraph` and `whRtNb` then, and ask the owner whether EVE-Scout's holes count as a way back.

## 12. As built (2026-12-30)
- A tracked character with no place says "Tracking <name>: no location yet." unless EVE says it is logged off (D6's row for a logged-off one: nothing).
- Before the map table has loaded the sign says "Can't check", "The map isn't ready yet".

- From the fresh review: you jumping through the hole yourself with New Run open no longer turns "End up in" round (`hmSideKeep`: the pick follows its system); a run's step card is scrolled clear of the pinned line by that line's own height; the info text says "Red: it can close now" (red also shows with no run under 10%).
- v2026.12.30.3: the menu counts from the selected system, not from where you are (the owner, 2026-12-30, in a null system past the hole with home selected: "it should be FROM the selected system ... it's teling me that i'm going to strand most of my people when it should just say 1").
- v2026.12.30.4: **needing stargates to get home counts as stranded** (replaces D3's "a longer one" for those; a longer way through wormholes stays "not stranded"). The owner, 2026-12-30, with four pilots past a hole and a k-space exit at both ends of the chain: "this isn't how i understand things are supposed to work. why wouldn't it say 4 stranded?", then "that's not how i understood our decision but yeah we need to address this." The sign: "Stranded, except through k-space" (red keeps its own words), the small line "N jumps home through k-space".

## Sources
Sources: none (no outside facts). Everything here is the page's and the map server's own code at f0cce3b, or the owner's words.
