# Shared wormhole maps, delivery 1b: the page side — plan

**Status:** BUILT as v2026.12.11.3 (build queue 090, branch `090-shared-maps-page`; see section 14 and `dscan-tool-history/2026-12-11_shared-maps-page.html`). Was: PLAN, 2026-12-10, **queued as 090** (build after 089, the server); every owner's question answered (section 13). Research session, read against main 379d853 (v2026.12.09.1). Built **after** 1a (`claude/roadmap/shared-maps-1a-plan.md`: the server, merged and running on the test Worker) and **after** build queue 087 (per-tab links; in review today), whose `tabLinkSet` this uses. **Build review 2026-12-11** (build session, against main aab2062): section 14; the server's addresses are set (D8), and three more answers (the token's path, Track, Leave) change D7, D14, D15 and the checks.
Mockup: `shared_maps_mockup.html` (sent 2026-12-10; scripts in Project `claude/roadmap/shared-maps-mockup/`; 166 checks at 1440 and 390 px, 0 failed; Access reworked after EVE's and Wanderer's layout the same day; check_pii: no names, the one flagged image is the page's own CCP login button). Research and decisions: `claude/roadmap/shared-maps-research.md` sections 13–15 (panel review in 14).

## 1. The owner's decisions this plan follows

- Your map and the shared map: [stated] "Kept apart, switch between them (Recommended)". Shared first: [stated] "The chain only (Recommended)", widened by Q10 (section 13) to labels, notes and layout.
- Joining: [stated] "EVE login + access lists (Recommended)"; [stated] "Characters, corps, alliances now (Recommended)"; roles [stated] "Map owners can assign roles to members of the list just like in-game access lists.", [stated] "add viewer". Remove all and restore: [stated] "Admins only (Recommended)".
- Server unreachable: [stated] "Read-only until back (Recommended)".
- Your pilots: [stated] "each user should have a "characters" screen that lets them enable/disable tracking for each pilot"; [stated] "we each run several pilots on our own pc. each user will likely have several instances of the game client running on their machine."; [stated] "I think most of us use Chrome" → from Local logs; when: [stated] "With the first shared-map delivery (Recommended)"; default [stated] "Off until switched on (Recommended)"; your own map too [stated] "Yes, both grow (Recommended)"; only while a page is open [stated] "Only while a Threat Vector tab is open (Recommended)"; logins per pilot [stated] "Decide after the login research (Recommended)" (not in 1b).
- Mockup: [stated] "Yes (Recommended)". Split 1a / 1b: [stated] "yes".

## 2. What the user sees (the mockup)

- **Where things live** (rebuilt 2026-12-10 after the owner, looking at the Pilots view: "am i looking at maps or pilots? title says "shared maps". this layout is still off." and "it's disjointed"). One pop-up called Shared maps held three unrelated things: switching maps, the map you're on, and your own characters. Now **what's about a map sits by its name at the map's top left; your characters sit in your profile** (the owner, the same day: "consider the fact that the multiple pilot tracking isn't always just going to be on wormhole maps. we'll need to be able to manage SSO tokens for multiple characters on the site."). There's no Shared button in the toolbar.
- **D1 The map button** at the Wormholes map's top left (replaces the planned picker): the name of the map in front with a ▾, and a dot on a shared map (cyan live, amber offline). A press opens **Maps** (`.wh-pop`, under the button):
  - your maps as a list: **Your map** ("Private, only in this browser. N systems") and each shared map ("Shared. Admin, 3 on now", with their faces); the one in front marked with a cyan edge. A press switches and closes Maps.
  - **New shared map** and **Join with a link** are **icons in Maps' header**, beside × (the owner, 2026-12-10: "new shared map and join could probably be small icons top right, correct?"): a plus and a link symbol (our own drawings), neutral like the map panel's share icon and ⋯, each with its name as tooltip and label. A press opens its field (name + Create, or invite link + Join) at the top of Maps; the icon stays marked (cyan edge, `aria-expanded`) while it's open, and a second press closes it.
  - one short line: what the server keeps (the rest behind the map panel's ⓘ).
  - On a phone the button is 44 px and Maps opens as the page's bottom sheet.
- **D1a The context line goes** (`.wh-ctx`, `whCtxHtml` ~36480, drawn in `whPaint` ~36670). Of "6 systems mapped · turn on Intel, or Use my game location on your profile's EVE tab, to track your jumps" the owner said, 2026-12-10: "this is not helpful and it just takes up space". Each of its pieces has a better place already:
  - where you are: the cyan ring and its YOU label on the map;
  - how many systems: Maps' list ("Private, only in this browser. N systems");
  - where you came in: the Intel map's own line (`itMapCtx` ~28227), where Intel counts from it;
  - how to start tracking: Your characters in the profile's EVE tab (D15), and the Wormholes ⓘ's "[Jumps and your system]" (~4036).
  - The build removes the span, `whCtxHtml`, `S.ctx` and its write in `whPaint`, and the phone rule that shrinks it (~3595); a search of `index.html` confirms nothing else calls `whCtxHtml` or reads `S.ctx` (both are only at the lines above at 379d853). **Q9** asks whether this ships on its own first.
- **D2 Who's on, beside the map button** (shared maps only): their faces and "3 on" ("Offline, read-only" in amber when cut off; "Viewer, read-only" for a Viewer). Your own map shows a Private tag there instead. A press opens **the map's panel** (`.wh-pop`), titled with the map's name and your role:
  - **in its header:** the **share icon** (the page's own share symbol, the one on the map's Share button) copies the invite link (the owner, 2026-12-10: "copy invite link can literally just be a little icon in the top right next to the "..." that has the commonly used "share" icon you see all over the internet."); it turns into a tick for a moment and a screen reader hears "Invite link to <map> copied." Then **⋯**, the page's own shared menu (`ctxMenuOpen`, 076): Leave map; Admins also Remove all systems…, Delete map…. Then ⓘ and ×.
  - **Live** line: a cyan dot and "changes from everyone show as they happen"; amber "Offline: read-only until the server is back. Trying again in 8 s."; for a Viewer "You're a Viewer: you can watch but not change it."
  - **On now:** overlapping round portraits and "Mk Alpha, Mk Bravo and 1 more".
  - **Access list**, below a rule, in the same panel (the Access view below). Members and Viewers see only its heading and one line.
  - Leave, Remove all and Delete each **ask in the panel's body**: a danger edge, the consequence in one sentence, a `.mys-danger` button named for what it does ("Delete map", "Remove all systems", "Leave map") beside Cancel. After Remove all: "Every system was removed. Restore the map".
  - The earlier versions (a row of equal buttons; then a card with a Switch map list and three tabs, Map · Pilots · Access) are gone.
  - **The Access list** (Admins and Managers), laid out as EVE's own Access Lists window and Wanderer's access-list page are, for familiarity (the owner, 2026-12-10: "let's update the UI for viewing and managing access lists to reflect how they look in-game and in wanderer for familiarity."; their structure only, drawn in this page's style):
    - an **Access list** heading (Admins: Edit), then the list's name and description in one line, as both show them;
    - a **role bar** of five buttons, Admin · Manager · Member · Viewer · Blocked, each with its icon and how many hold it. **Drag a member onto a role** (the owner, 2026-12-10: "allow me to drag users onto roles"; as in game and in Wanderer), with a mouse or a pen: press a member row and move; a picked row carries every picked member. While dragging, the roles they can take get a dashed cyan edge, the others dim, the one under the pointer fills; a small label with the name (or "3 members") follows the pointer. A drop on a lit role gives it; anywhere else, or Esc, nothing. Built on pointer events (one path for mouse and pen; HTML drag and drop has no touch and draws its own ghost). **Or pick members, then press a role**: the way on a phone, where a drag would fight the list's scrolling, and from the keyboard. **No tick boxes** (the owner, 2026-12-10: "drop the check boxes. allow me to use multi-select like shift+click (for a range) or ctrl+click for individual"): a click picks one member (a second click on the only one picked lets go); Ctrl+click (Cmd on a Mac) adds or drops one; Shift+click picks the range from the last one clicked, in the list's order (with Ctrl, added to what's picked); a finger's tap adds or drops one; Space or Enter on a focused row does what Ctrl+click does; Esc lets go of them all before it closes anything. Picked rows: a cyan tint and edge. The list is a `listbox` with `aria-multiselectable`, each row an `option` with `aria-selected`; locked rows can't be picked. The hint under the bar says whichever fits the device and counts what's picked; Admin and Manager for a Manager;
    - **sections by role** (the owner, 2026-12-10: "I'd imagine large groups would need the ability to filter the access list by role. how best should we do that?", then "yes" to sections and a name search; a row of filter chips would repeat the role bar, and the bar can't also filter without the same press meaning filter or give a role): Admins, Managers, Members, Viewers, Blocked, each under a header with its icon, name and count and a chevron. A press **collapses or opens** the section (to see one role, collapse the others; 300 entries fold to five lines). Empty roles have no section. A header also **takes a drop**, as the role bar does (dashed cyan while dragging, dim when refused).
    - **Find a member by name**, a search field above the sections once the list has more than 8 entries: it narrows every section as you type (sections open while searching; the header says "6 of 38"); no match: "No name on the list has "…"."; Shift+click ranges follow what's shown.
    - **one row per member**: picture (the character's portrait, the corporation's or alliance's logo, from images.evetech.net as the page already loads them), name, kind, **the role as its icon only** (the owner, 2026-12-10: "just place the icon representing a user's role on the line."; the bar above names each icon; the role's name on hover and for a screen reader), × to take it off. Sorted by name within its section;
    - **+ Add members**: an exact name **and the role it gets**, in one line: "[name] as [Member ▾] [Add]" (the owner, 2026-12-10: "if i add someone with this method, what happens if that person is then added to a list of 100 members and i actually want them to be blocked or some other role? let's allow roll to be specified during add."). Member first; the choice stays for the next add; a Manager is offered Member, Viewer, Blocked. The page finds whether the name is a character, corporation or alliance (ESI `/universe/ids/`, as the page already does); a corporation or alliance with Admin or Manager is refused with a line in red ("… is a corporation: only characters can be Admins. Pick another role."), nothing added. A name already on the list gets the new role (no second entry). Enter adds. **Adding sits at the top of the list** (the owner, 2026-12-10: "should probably move the "add member" button to the top as well so you dont have to scroll to the bottom of a large list to add several people."): an **Add members** icon (the Member icon with a + beside it; the owner, 2026-12-10: "for the "add" button, use the member icon with a + next to it please.") on the "Access list" heading's line, neutral like the other header icons, each named in its tooltip and label; the field opens right under the heading, above the role bar. After an add **the field stays, empty and focused**, for the next name; a line under it confirms with the role's icon ("Added Mk India as Blocked. It's picked: press a role to change it."), and the new entry is picked (its section opened, the search cleared), so the role bar just below changes it without scrolling. On a phone the field takes its own line.
    - **No Everyone entry for now** (the owner, 2026-12-10, Q5: "for now, let's not include the "add everyone" button."). An open entry would let anyone with an EVE login and the invite link watch the chain; it can come back later as its own item.
    - Managers see Admin and Manager rows locked (they can't be picked or dragged, and have no ×). Members and Viewers see one line: only the list's Admins and Managers see who is on it (as in game).
- **D3a Pilots in a system** (the owner, 2026-12-10: "we're missing a visual that represents pilots in a system.", sharing another mapper's mouse-over as reference for what it does, [stated] "that's what you see on mouseover in wanderer"; not its look):
  - **On the system's box:** a person and a number at the top right (left of the lock), in the page's tag style (a faint cyan fill, 3 px corners), drawn on the map's canvas with the box.
  - **Mouse-over (desktop):** a small list beside the box: the system and how many, then one row per pilot: portrait, name, [corporation ticker], and the ship **when an EVE login gives it** (a Local log gives only the system; logins per pilot wait for the "Require an EVE login" research, so in 1b the ship column is empty). Goes when the mouse leaves. While it shows, it **replaces the browser's own tooltip** for that box (the map's `cv.title`, `whHoverTxt` ~37535; the owner's screenshot 2026-12-10 showed both at once, the tooltip covering the list) and carries the tooltip's words as its last line (name, class, status, "right-click for its menu").
  - **The System panel** (and so a tap on a phone, which focuses the system and opens the panel): a "Pilots here · N" section near the top with the same rows.
  - **Who:** on a shared map, every member's switched-on pilots (section 5) where they are now; on your own map, your own switched-on pilots. Viewers' pilots aren't shown (as Wanderer: viewers can't be tracked).
  - **Tickers:** looked up by the page from the pilots' ids (ESI's public affiliation and the page's own corporation lookups), as for any pilot chip.
- **D3 Read-only** while offline or as a Viewer: Add and the other edits are refused with one line (`…is offline: read-only until it’s back. Your own map still works.`); the Add button shows disabled.

## 3. Kept apart (the panel's first finding)

- **D4 Every store per map.** Your own map keeps today's keys (`tvWhChain`, `tvWhMarks`, `tvWhSigs`, `tvWhEnds`, positions inside `tvWhChain`), written **only while your own map is in front**. A shared map is cached under one new key per map, `tvWhSh:<id>` `{v: 1, seq, st, mk, sg, ends}` (st with positions; on a shared map its marks, notes and positions come from and go to the server, Q10). The side-store savers (`whMkSave` ~36301, `whSgSave` ~36342, `whEndSave` ~36355) keep only what's on the chain in front, so without this a shared chain on the old keys would erase your own map's signatures, ends and marks.
- **D5 One switch of the whole state:** `whFront(k)` keeps the map in front's `st, mk, sg, ends` aside, puts the other's in, clears selection, panels and the drawing key, and repaints (the mockup's `front()`). `whSave`, `whMkSave`, `whSgSave`, `whEndSave` write to the keys of the map in front (`whKeys()`). The page opens on your own map each visit (owner's question Q1).
- **D6 Intel** keeps using your own map for "where you came in" (`whIntelSys` / `whEntry` ~36455–36464) whatever map is in front; `whSeen` (You's tracking) keeps writing your own map (section 5).

## 4. Talking to the server

- **D7 Login:** joining needs the EVE login (the profile's EVE tab, as today). The page calls `/auth` with its access token (`ssoAccess()`), gets a ticket, and opens `new WebSocket('<host>/maps/<id>/ws', ['tv1', 'tk.' + ticket])`. `/auth` also says whether you may create maps (1a's answer gains `creator`; plan 1a section 3 updated with it).
  - **A UI rule this changes:** CLAUDE.md's "**The login is optional.** Nothing may require it" (Log in with EVE). Shared maps need it; everything else stays as it is (typing a pilot, hand-kept Standings, EFT pastes). The plan words the rule as "optional except for shared maps": owner's question Q2.
  - **The token's path** (build review R2, section 14): every request to the map server goes through one gated function for its host only (written once as a constant); the access token goes only into `/auth`'s body, and that function is the only caller of `ssoAccess()` besides `esiFetch`. CLAUDE.md's token lines ("sent only to ESI by esiFetch's auth branch"; "`ssoAccess` is called only from esiFetch") and `tools/check_request_gates.py` change to say so; a new gate check refuses the token anywhere else.
- **D8 Server address:** one constant per place the page runs: `http://localhost:8000` → the test Worker, `https://threatvector-maps-test.threatvector.workers.dev`; `https://threatvector.space` → the live one, `https://threatvector-maps.threatvector.workers.dev` (both deployed by the owner 2026-12-11, section 14 R1). Any other origin has no server (shared maps say so). The CSP's `connect-src` gains both `https://` and `wss://` hosts (`tools/csp_hash.py` `EXPECTED`, then `--write`).
- **D9 Sending changes:** compare the map in front with the last copy the server confirmed, at the four save functions (every edit ends in one of them: `whRemoveSys`, `whRemoveIds`, `whLSave`, `whLinksDel`, `whAskAct`, `whScanApply`, `whSgUndo`, `whAddForm`, `whHereAdd`, `whMenuAct`, `whEdit`, `hmLinkMass`, `whWire`, `whShareClick` (Import into a shared map), the jump reader, and since 091 `whSgPaste` (Ctrl+V and the phone's Paste icon) and Ctrl+Z's undo), not at each call site (a signature edit saves only signatures: `whLSave` → `whSgSave`, ~37068). The difference becomes ops (1a section 4): adds, field edits (an emptied field sends `''`), removals. **Also sent** (Q10): a system's status, tag, notes and "who's there" (`sys` fields), and where it sits and its lock (`pos`), from the marks and position saves (`whMkSave`, the drag's end); Viewers send nothing. On a shared map these come from the server like the rest (D4's per-map cache keeps them). Ops wait in a queue while connecting and are sent in messages of at most 200; acknowledged ones leave the queue.
- **D10 Receiving:** `snap`, `catchup` and `ops` are checked as Import's are (`whChainRead` ~37170's rules: known systems, known values, short text, caps) and applied to the shared map's cache; your unacknowledged ops are applied again on top; one repaint per message. A shared map's systems show `src: 'shared'` as imported ones do.
- **D11 Reconnecting:** waits 2 s, 4 s, 8 s … up to 60 s, each with a random spread of ±30% (so a server restart doesn't bring every tab back at once and use up the free plan's 100,000 requests); `hello` carries the last `seq` for a catch-up. While not connected: read-only (D3).
- **D12 Versions:** `hello` says `v: 1`; an `old-version` answer shows "This page is older than the shared map's server: reload the page." and stays read-only.
- **D12a Refused or deleted** (1a's Built: close codes 4003 refused or removed, 4004 deleted; build review R6): a refused socket's reason (`not-on-list`, `blocked`) is said in the map's panel and Maps; a map an Admin deletes while you're on it is taken off Maps (and its cache) with a line saying it was deleted, and your own map comes to the front.
- **D13 Links:** a shared map in front gives the Wormholes tab its link, `#whmap=<id>`, through 087's `tabLinkSet` (087 gives the Wormholes tab none; this adds one). Opening that link offers the map (login first if needed). Copy link copies it.
- **D14 Your joined maps** are remembered in `tvWhShList` `{v: 1, maps: [{id, name}], left: [id, …]}`; Leave takes one off (and its cache) and **puts its id in `left`** (build review R4: the server can't take you off a list your corporation or alliance is on): a left map isn't offered from `/maps/mine` again in this browser until you open its invite link, which takes it out of `left`.
- **D14a Maps your lists let you into** (1a section 4a, the owner's Q4 answer): on load, with an EVE login, the page asks `/maps/mine` and adds them to Maps' list under your joined ones, each with "On your list" until you open it once (then it's joined); ids in `left` are skipped. An invite link still opens a map directly. Without a login, Maps shows only your own map and Join with a link.

## 5. Your characters (in the profile, for the whole site)

- **D15 Where:** the profile's **EVE tab** (`#eveTab`, `eveTabHtml` ~25444), above its EVE connection section, as **Your characters** (N tracked). Not on the map: tracking serves Intel and every map, not only shared maps (the owner, quoted in section 2). The map only shows where they are (D3a).
  - **A row per character** (build review R3, the owner: "Every Local-log character (Recommended)"): one row for **every character with a Local log** (D15a's list), each with **Track** (`input.mys-sw`); no login is needed to track. Round portrait, name, one line ("Tracked. In J124203, just now" / "Not tracked"). The one character logged in with EVE is marked on its row ("EVE login") and has × (D15b). Per-row **Log in** and **+ Add a character** wait for several logins at once (the "Require an EVE login" item); the mockup's simulated logins are not built.
  - **Today the page holds one login, for one tab** (`SSO_REFRESH` in sessionStorage, ~25502; the multi-pilot research, `claude/roadmap/multi-pilot-tracking-research.md` section 4). Several at once, and Stay logged in, are the backlog's "Require an EVE login to use the site" item, waiting on the login research. **Q8** asks how 1b reads where your characters are until then.
  - **Where a character is**, by Q8's answer (Local logs now): from its **Local log** (D15a–D18). Reading from an EVE login (`GET /characters/<id>/location/`, as Use my game location does) comes with several logins.
- **D15b Revoking, at any time** (the owner, 2026-12-10: "i didn't ask about this specifically but we need to provide users with the ability to revoke any permissions that allow the tool to track their characters. i get that they can flip the toggle on tracking but i mean they should be able to revoke all permissions at any time."). Turning Track off isn't enough; Your characters also has:
  - **× on the logged-in character** (Remove): asks first ("Remove Mk Alpha?", the consequence in one sentence, a `.mys-danger` "Remove and revoke", Cancel); then logs that character out and **revokes its refresh token at CCP** (the page's own `ssoRevoke` ~25766, CCP's `revocation_endpoint` from the SSO metadata, as Log out does today), switches its Track off, drops its last position and sends shared maps a `here` without it (the server forgets it at once; it never stored it).
  - **Revoke all…** (quiet, in red, under the list): asks first with the count; then logs out and revokes as × does, switches every Track off, empties `tvWhTrack`, and sends `here` with no pilots. Nothing tracks until a character is switched on again.
  - **"Or remove Threat Vector on EVE's site ↗"** (`SSO_APPS_URL`, the authorized-apps page the EVE tab already links): that ends every login on every device, from CCP's side.
  - A line confirms what was done ("Mk Alpha removed: its EVE permission was withdrawn and its tracking stopped.").
  - In 1b the page holds one login (Q8), so × revokes that one and Revoke all also switches every Local-log Track off; per-character tokens come with several logins (the "Require an EVE login" item), which **must keep both controls** for every character's token. The chat-log folder stays Intel's (its own setting): Revoke all doesn't take Intel's folder away.
- **The Local-log reading** (D15a–D18 below, written before the move; they stand for Q8's Local-log answer): **D15a The list** is Intel's own (`it.chars`, from `itScan` ~29354: every character with a Local log from the last 2 days). The folder is Intel's (`it.dir`); without it the section says "Choose the chat-log folder on Intel first" with Intel's own button.
- **D16 The switches** are kept in `tvWhTrack` `{v: 1, on: [characterId, …]}` (off at first; a new pilot is off).
- **D17 Reading:** while this page is open and the folder is readable, every 2 s (Intel's `IT_TICK_MS`) each switched-on pilot's Local log is read from where it was (`itReadFile`, the same per-file state as `itScan` keeps), also with Intel off. Each "Channel changed to Local : <system>" is that pilot's jump.
- **D18 Each pilot has its own last system** (a map `whTrk[charId] = {last, t}`), so pilots never link to each other's systems. Today's `whSeen` keeps You's (`S.last`, `S.who`) for the "you" ring, Intel and the tab switch; it isn't used for other pilots.
- **D19 A pilot's jump** follows today's rule (a connection when a wormhole system is on either side; a pilot's first reading adds no connection) and goes to **your own map** and to the **shared map in front** if you may edit it (not read-only). A read-only shared map gets nothing (no hidden queue). You (Intel's You) switched on: its jumps already reach your own map through `whSeen`; the switch adds the shared map.
- **D20 What's sent for a jump:** `sys+` for both systems and `link+`. Not who jumped (the server keeps no author; 2.3(c)).
- **D21 Where your pilots are (for D3a):** after each jump and on connecting, `{t: 'here', pilots: [{id, name, sys}]}` with every switched-on pilot's current system (ids and names from the Local log). The server keeps it with that socket only, never stores it, and sends everyone the merged list; it's gone when you leave, switch a pilot off or close the page (1a section 4). A switched-off pilot is left out at once.

## 6. UI rules it touches

- **Map controls (rule A):** the toolbar gains nothing. The map button and who's on are map controls over the map (neutral, cyan edge when open). On a phone the toolbar wraps to two rows (070's rule): checked, it fits at 390 px with no sideways scroll.
- **Buttons in the panels:** `.mys-primary` only for Create, Join and Add (one per open field); the confirms' `.mys-danger`; the icons (share, ⋯, New shared map, Join with a link, Add members) neutral like the map controls.
- **Panels over the map (rule B):** the page's `.wh-pop`.
- **Switch:** `input.mys-sw` with `role="switch"`, one per character (Track).
- **Text fields:** the global ones (36 px; 44 px on a phone).
- **Tags:** `.it-gtag` (role, kind); the status chip reuses the Wormholes tags' colours (`.it-gtag.whlo` cyan for live, `.it-gtag.whmid` amber for offline) instead of the mockup's own classes.
- **Phone:** every button and text field at the top left, in Maps and in the map's panel 44 px (checked); Maps and the panel open as the page's bottom sheet.
- **Subtext** (`check_subtext.py`): the panels' longer notes (the Access rules, the privacy line) move behind the map panel's ⓘ if the check refuses them; the mockup shows them inline to be read.
- **Drawing cost (LESSON #120):** no timers redraw; a message repaints once; the reconnect wait is a timer that only connects.
- **Colours:** tokens only.
- **Keys (091):** Ctrl+V and Ctrl+Z on the Wormholes tab are edits (refused while read-only, D3); neither acts while the focus is in Maps or the map's panel. Ctrl+A in the Access list picks every member shown (091's Signatures rule).
- **Conflict:** the login rule (D7, Q2).

## 7. Reuse, don't add (README "Reuse before adding")

| Mockup piece | The page's own |
|---|---|
| `.wh-mapb` the map button, `.wh-whob` who's on | new: no button sits over a map today; map-control neutral (`.it-map-clr`'s border and fill), 32 px (44 on a phone) |
| the live dot | the page's online dot (`#profileOn`) look, cyan and amber |
| Maps and the map panel | `.wh-pop` (opened under the top-left buttons instead of the toolbar) |
| Your characters rows | the EVE tab's own feature rows (`.pp-feat`, `.pp-sh`, `.pp-lede`) and `input.mys-sw` |
| `.sm-row` list rows | the build checks `.wh-le` (signature rows) and the Mass panel's Saved runs rows (088: `.hm-rr`, `hmBarHtml`) first; new only if neither fits, with why |
| picking members (click, Ctrl+click, Shift+click) | 091's `whPickRule` (the one rule whLPick and hmRowPick use) |
| `.sm-rbar` the role bar | new: no row of large labelled buttons with counts exists; its buttons are map-control neutral (rule A's neutral look), not amber, because they set a state |
| `.sm-mem` member rows, `.sm-av` the picture | the build checks the Group Analyzer's member rows and the pilot chip's portrait first; new only if neither fits, with why |
| role icons (star, shield, person, eye, no-entry) | new, our own drawings (not Wanderer's or EVE's icons) |
| ⋯ and its menu | `ctxMenuOpen` (the page's one shared menu, 076) |
| the confirm's danger button | `.mys-danger` |
| `.sm-faces` overlapping round portraits | new: no presence stack exists; portraits from images.evetech.net as the page loads them |
| `.sm-mapi` map list rows (Maps) | the build checks Mass's Saved runs rows first |
| `.sm-confirm` confirm | the Mass panel's delete question (`hmRunDelAskHtml`) look, with the danger edge |
| `.sm-in`, `.sm-add` input rows | `.wh-here` (the system panel's input + button row) |
| the role and kind selects | the global select |
| `#smBar`, the stand-in server | mockup only |

## 8. Info text it touches

- New: `CARD_INFO['whmap#shared']` and `INFO_TITLE` (the mockup's five lines: what a shared map is; who's on the list; your pilots; offline; what's kept: the chain with its labels, notes and layout, until an Admin deletes the map, 1a's Q2).
- `whmap` (the Wormholes tab's ⓘ): one line added, "[Shared maps] The map's name at the top left switches maps, makes a shared one or joins one by its link; beside it, who's on opens that map's panel (its invite link and its list). Your characters are tracked from your profile's EVE tab."
- The Share pop-up's title "Share your chain": unchanged (it stays the copy and paste way).
- `IT_EX_NOTES`: none.

## 9. Stored browser data (safe both ways)

- New keys only: `tvWhSh:<id>`, `tvWhShList` (with `left`, D14), `tvWhTrack`. An older page never reads them; a revert leaves them unused.
- Today's keys keep their form and are written only while your own map is in front, so an older page in another tab still reads your own map as it is.

## 10. CCP's Developer License Agreement

- **2.3(c):** a pilot's jumps reach the shared map only when its switch is on (off at first) and only while this page is open; no author is sent or kept. Notes and "who's there" are shared with the map's list (the owner: notes may name other players, "Yes, allowed"; Q10). Where a switched-on pilot is now (D3a, D21) is shown to the map's list while the page is open and never stored; switching off removes it at once.
- **2.3(c) consent withdrawn at any time:** × and Revoke all (D15b) revoke the EVE permission at CCP and stop tracking at once; the link to EVE's authorized-apps page removes the app entirely.
- **9.5:** the privacy line in Maps and the info panel: the server keeps the map's chain, labels, notes (which may name players) and layout, and its list, until an Admin deletes it; Leave and Delete.
- **2.5:** no new ESI calls in the page except name lookups for the Access view (`/universe/ids/`, `/universe/names/`, as the page already does) and `/auth` (the server's one affiliation call).

## 11. Checks (the build)

A new `tools/page_checks/shared_map_check.py` (Playwright, `bypass_csp=True`, a fake `WebSocket` and `fetch` for the server put in by an init script; made-up names and ids):
1. Kept apart: edits on a shared map leave `tvWhChain`, `tvWhMarks`, `tvWhSigs`, `tvWhEnds` byte for byte the same; back on your own map, its signatures, ends and marks are all there.
2. Ops: add a system, set a connection's mass, clear statics, set a status, a tag and a note, drag a system and lock it, remove a system, paste a scan with Ctrl+V: the ops sent are `sys+`, `link`, `sys {statics: ''}`, `sys {st}`, `sys {tag}`, `sys {notes}`, `pos {at, lock}`, `sys-`, `sig`; as a Viewer none are sent; on your own map nothing is sent.
3. Incoming: a `snap` and `ops` are drawn; a bad op (unknown field, a system outside the map's ranges) is dropped with nothing drawn.
4. Read-only: offline and as a Viewer, every edit path in D9 (Ctrl+V, Ctrl+Z and the phone's Paste icon too) is refused with the line; nothing is queued.
5. Reconnect: after a close, waits grow and spread; `hello` carries the last `seq`; a `catchup` is applied; a 4003 shows its reason, a 4004 takes the map off Maps with its line.
6. Your characters (the profile's EVE tab): every Local-log character has Track; the logged-in one is marked and has ×; × and Revoke all ask first, Cancel changes nothing, yes revokes (a fake revocation endpoint gets the refresh token), switches tracking off and sends a `here` without the character(s); the link to EVE's site is there; a tracked character's jump (a fake Local log line) sends `sys+`, `sys+`, `link+` and adds to your own map; switched off, nothing; two characters never link to each other's systems; no Pilots button on the map; no Log in per row and no + Add a character.
7. Access: Add members with its role (Enter adds; a corporation or alliance refused as Admin or Manager, saying why; a name already there changes role; the new entry picked and confirmed under the field, which stays focused above the role bar; Add members (the Member icon with a +) on the heading's line, no Everyone; a Manager offered three roles); a section per role, a press collapses or opens it, a drop on a header gives its role; past 8 entries the search narrows every section, keeps the cursor, says when nothing matches; no tick boxes; a click picks one, Ctrl+click adds or drops one, Shift+click picks a range, a tap adds or drops one, Ctrl+A picks every member shown, Esc lets go without closing the panel; picked then a role sets it; dragging a row onto a role sets it (and every picked row with it), a refused role dims and a drop there changes nothing, Esc cancels, the drop doesn't pick the row; a corporation or alliance can't be given Admin or Manager; a Manager can't tick Admin or Manager rows or give those roles; Add members finds the kind; Members and Viewers see only the line.
8. The map's top left and its panels: the map button names the map in front (dot live/offline) and opens Maps only; Maps lists your maps, marks the one in front, switches on a press; New and Join are header icons that open and close their field; who's on (faces) opens the map's panel titled with its name; the panel's share icon copies the invite link (tick, screen-reader line); the ⋯ menu holds Leave (everyone) and Remove all / Delete (Admins only); each asks first with a `.mys-danger` button named for its action; Restore shows after Remove all; your own map shows Private and has no panel or link; a map left isn't offered again from `/maps/mine` until its link is opened.
8a. Pilots in a system: a `here` message draws the count on the right boxes; mouse-over lists them (portrait, name, ticker) with the canvas's own `title` emptied while it shows and its words in the list's last line; the System panel lists them; switching a pilot off sends a `here` without it; the count's place leaves room for the lock; drawing the counts doesn't redraw on a timer (only on a `here` message or a repaint).
9. 1440 and 390 px: no sideways scroll, the toolbar fits, 44 px targets at the top left, in Maps and in the map's panel on a phone, no page errors.
- **Mutants:** a Viewer's `pos` or `notes` sent; the save functions write `tvWhChain` with a shared map in front; Viewer edits allowed; an emptied field not sent; two pilots sharing a last system; Ctrl+V sending while read-only; the token sent anywhere but `/auth`.
- **Request gates:** `check_request_gates.py` gains the map server's gate (its host only; the token only in `/auth`; `ssoAccess` from esiFetch and that gate only); every `fetch` and the `WebSocket` listed.
- Run `run_checks.py --auto` and `--served`; `csp_hash.py --write` last; `check_html_sinks` (names from the server go through `escapeHtml`); `check_ui_rules`, `check_subtext`, `check_card_names`.
- Page size: about +6–8 KB served (an estimate from the mockup's script, about 25 KB unminified); served 718,998 bytes at 379d853, well under 800,000. At the build review: 724,607 served at aab2062; the build session's own estimate is +15–25 KB; past 800,000 the build stops and asks.

## 12. The owner's hand test

Setup (1a's test Worker running; two Chrome profiles; two of your characters, one of them on the test map's list):
```
git fetch origin
git switch <branch of this item>
python -m http.server 8000
```
Open http://localhost:8000 in both profiles, log in with EVE (a different character in each), Wormholes tab.
1. Profile A: the map button (top left) → + New shared map "Test" → Create. In its panel's Access list: add B's character as Member. The share icon copies the link.
2. Profile B: open the link → the map opens; beside its name, two faces and "2 on".
3. A adds a system; B sees it within a second. B sets a connection's mass to critical; A sees it.
4. A: the profile's EVE tab, Your characters → Track a character running in EVE; jump through a hole with it: the jump shows on the shared map in both profiles and on A's own map.
5. A: the map button → Your map: your own chain is as it was (signatures, Home, locks).
6. A sets B to Viewer: B's status says read-only; B's Add is refused.
7. Stop the test Worker (or turn off the network in B's dev tools): B shows offline, read-only; bring it back: B catches up.
8. A: Remove all (asks) → empty in both; Restore → back in both.
9. A third profile with a character not on the list: the link says it isn't on the map's list.
9a. A: Your characters → × on the tracked character → Remove and revoke: B's map loses its pilot count at once; EVE's authorized-apps page no longer lists the login's permissions (or shows it removed). Log in again, then Revoke all: nothing tracks.
10. A phone (or the browser at 390 px): the map button, Maps, the map's panel and the Track switches are usable with a thumb.
11. In game (the Sources table's UNVERIFIED row): your Access Lists window shows the role bar, and confirms that only characters can be Admin or Manager and that a Manager can't change an Admin or Manager entry.
Back to main: `git switch main`.

## 13. Owner's questions: answered 2026-12-10

- **Q1 Which map opens:** [stated] "Your own map (Recommended)".
- **Q2 The login rule:** [stated] "Optional except shared maps (Recommended)": 1b rewords CLAUDE.md's line to "The login is optional, except for shared maps. Nothing else may require it." (the rest of the site unchanged).
- **Q3 Mockup changes:** [stated] "No, it's good" (after the changes recorded in section 2).
- **Q4 Lists as their own things:** [stated] "One list per map (Recommended)".
- **Q5 Everyone:** [stated] "for now, let's not include the "add everyone" button."
- **Q6 A change log:** [stated] "No log (Recommended)".
- **Q7 Pilots in a system in 1b:** [stated] "Yes, in 1b (Recommended)" (D3a, D21).
- **Q8 Where your characters are:** [stated] "Local logs now, logins later (Recommended)" (section 5's Local-log reading; EVE logins when several logins at once are built).
- **Q9 The context line:** [stated] "With 1b" (D1a).
- **Q10 What else is shared:** status and tag [stated] "Share them (Recommended)"; notes and who's there [stated] "Share them (Recommended)"; layout and locks [stated] "Share it (Recommended)" (D9; 1a Q5).
- **Finding maps** (1a's Q4): [stated] "couldn't we use a combo of a link and any access list they're on? if they log in with a character and it's on an access list, show the map as an option." (D14a).

## 14. Build review, 2026-12-11 (build session, main aab2062)

Since 379d853: 087 (per-tab links, `tabLinkSet`), 088 (the Mass panel's tabs and Saved runs list), 091 (Signatures without the paste box: Ctrl+V/A/C/Z, the phone's Paste icon, `whPickRule`) and 089 (the server, `server/`). Every function the plan names is still on the page; the server's messages, ops and access-list rules match D7–D21.
- **R1 The server's address** (a blocker: the test Worker's address carried the owner's name, and the page's code and CSP are public). The owner renamed the account's workers.dev subdomain to `threatvector` and redeployed the test Worker; he then deployed the live Worker with its own `TICKET_SECRET` and `CREATORS` (checked 2026-12-11: both answer `{"err":"origin"}` to a browser, both secrets listed, Observability off). D8 holds both addresses. The old subdomain stays only in public certificate logs as a bare `*.<name>.workers.dev` entry (secondary source in the Sources table), with nothing naming Threat Vector. `server/wrangler.toml` gains `workers_dev = true` and `preview_urls = false` in both environments (the deploy's own warnings; the owner redeploys after the merge).
- **R2 The token's path:** [stated] "Yes, one gated path (Recommended)" (D7).
- **R3 Your characters with one login:** [stated] "Every Local-log character (Recommended)" (D15, D15b, check 6).
- **R4 Leaving a map:** [stated] "Remember it here (Recommended)" (D14, D14a, section 9).
- **R5 091's keys** (the build session's call, told to the owner): Ctrl+V, Ctrl+Z and the phone's Paste icon are edit paths (D9, D3, checks 2 and 4); Ctrl+A in the Access list picks every member shown; picking reuses `whPickRule` (section 7).
- **R6 Refused and deleted maps** (the build session's call): D12a.
- **Page size:** see section 11.
- **Checks' time:** shared code, so `--auto` picks every page check (about 43 minutes) plus `wormhole_mass_check` (about 2,000–2,300 s).

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| EVE's Access Lists window: a role icon bar on top of the member list (members dragged onto it to change roles), + Add Members, the globe for Everyone, the list's name and description, a log of every change; Members can't see the list | Secondary: EVE University wiki, https://wiki.eveuniversity.org/Access_List | 2026-12-10 | UNVERIFIED: the owner's own Access Lists window in game (hand test step 11) |
| Wanderer's access-list page: lists on the left; on the right a bar of five drop zones (Admin, Manager, Member, Viewer, Blocked) with "Drag members into the area above to assign a role", member rows with a role picker, portrait and name, a delete button, "Add Members" with a character/corporation/alliance search; maps add access lists by search | Wanderer's own source, https://github.com/wanderer-industries/wanderer `lib/wanderer_app_web/live/access_lists/access_lists_live.html.heex` 1–150 and `components/acl_member.ex`, `live/maps/components/map_settings/access_lists_tab.ex`, commit 9e36a42 (not a secondary source: Wanderer's own repository) | 2026-12-10 | verified (what Wanderer shows) |
| Wanderer: Viewers can only view maps and cannot be tracked | Wanderer's own guide, https://wanderer.eveuniversity.org/news/access-lists-guide (not a secondary source: Wanderer's own published guide) | 2026-12-10 | verified (what Wanderer does) |
| A browser WebSocket takes a URL and a list of subprotocols, no headers; the server's answer names one subprotocol | MDN, https://developer.mozilla.org/en-US/docs/Web/API/WebSocket/WebSocket (the web platform's reference documentation, not a secondary source for this) | 2026-12-10 | verified (subprotocols go in `Sec-WebSocket-Protocol`; one is selected per connection; no headers option) |
| CSP `connect-src` governs WebSocket (`wss:`) connections as well as fetch; `'self'` doesn't cover websocket schemes in every browser, so list the `wss://` host | MDN, https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Content-Security-Policy/connect-src (not a secondary source: the web platform's reference documentation) | 2026-12-10 | verified |
| Folder reading (File System Access, `showDirectoryPicker`) only in Chrome-family browsers on a desktop | The page's own error text, file `index.html` (`ERROR_CODES` INTEL-01), and its chat-log reader | 2026-12-10 | verified (project) |
| The Workers free plan's daily limit (100,000 requests, Error 1027 until midnight UTC) | Cloudflare's docs, https://developers.cloudflare.com/workers/platform/limits/ | 2026-12-10 | verified |
| EVE writes "Channel changed to Local : <system>" to a character's Local log on a jump | The page's own reader, file `index.html` (`itScan`, `itTick`) | 2026-12-10 | verified (project) |
| An account's workers.dev subdomain can be renamed in the dashboard (Workers & Pages, Change next to Your subdomain) | Cloudflare's docs, https://developers.cloudflare.com/workers/configuration/routing/workers-dev/ | 2026-12-11 | verified (and done by the owner 2026-12-11) |
| A Worker Custom Domain needs an active Cloudflare zone (so not threatvector.space today) | Cloudflare's docs, https://developers.cloudflare.com/workers/configuration/routing/custom-domains/ | 2026-12-11 | verified |
| The Workers' addresses: `https://threatvector-maps-test.threatvector.workers.dev` and `https://threatvector-maps.threatvector.workers.dev` | Wrangler 4.173.1's deploy output in the owner's terminal, seen 2026-12-11 (a live answer), and his browser check of both | 2026-12-11 | verified |
| `workers_dev` and `preview_urls` in `wrangler.toml`: left out, both default to on; `false` turns each off | Wrangler 4.173.1's own deploy warnings in the owner's terminal, seen 2026-12-11 (a live answer) | 2026-12-11 | verified |
| A workers.dev address puts only the account's `*.<subdomain>.workers.dev` in public certificate logs, not each Worker's name | Secondary: a blog post quoting Cloudflare support (2026-10-28), https://scrapbox.io/Tsut-ps/Cloudflare_Pages%E3%81%A7%E5%85%AC%E9%96%8B%E3%81%99%E3%82%8B%E3%81%A860%E7%A7%92%E3%81%A7%E3%82%B9%E3%82%AD%E3%83%A3%E3%83%B3%E6%94%BB%E6%92%83%E3%81%95%E3%82%8C%E3%82%8B | 2026-12-11 | UNVERIFIED: the owner searching crt.sh for his old subdomain (background only; no code depends on it) |
