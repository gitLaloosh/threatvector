# Wormholes map: right-click a connection line to edit it; seven life values, counted down; every value shows on the line

**Status:** BUILT 2026-12-12, v2026.12.12.3, pull request #111, branch `095-conn-menu` (the "Built" section at the end). Was: PLAN READY 2026-12-12, queued as 095 (`claude/build-queue/095-conn-menu.md`; the owner, after the revised mockup: "queue it"). Written by the research session against main 58583c7, v2026.12.12.1. Mockup `conn_menu_mockup.html` (section 11). check_plan_sources: 0 problems. No questions open.
**Build review 2026-12-12** (build session, against main baba728, v2026.12.12.2): the mockup's `patch.py` still applies (all 14 replacements match once); 093 and 094 didn't touch this code; `server/` unchanged. Answers D14–D16 (section 2); snapping to the grid added to this build at the owner's word (section 13, D17–D24). Sections 4, 6, 7, 8, 9, 10, 11 and 12 corrected for them.

Backlog: [[dscan-backlog-12]] "Wormholes map: right-click a connection line to edit it (life, mass, size), the line shows the change"; and "Wormholes map: snap systems to the grid (switch in Wormholes settings)" (section 13).

## 1. What and why

[stated] 2026-12-12 (a screenshot of another mapper's connection menu, reference only, not copied): "we need to add the ability to edit connection properties directly by right clicking the connection. doing so will visually change the connection line." Then [stated] "plan this one first" (before the admin dashboard). On the mockup: [stated] "similar to wanderer, include an option for the lifespan of all wormhole types as provided in the screen shot", and of the server change that needs: [stated] "that's fine, we can change the server. this tool is going to evolve."

Today (index.html at 58583c7):
- Right-click on the map (`contextmenu` ~40039) tests boxes only (`whHit` ~36811): a box opens the system's menu (`whMenuOpen` ~37698), anywhere else the menu for that spot (`whHereOpen`). Press and hold on a phone does the same (~39995 for a box, ~39999 for empty space). A line can't be hit.
- Lines are drawn in `whPaint` (~36880) as a bezier between box centres, the same curve as `whCurve` (~36936). They show mass by colour (critical `--danger`, reduced `--amber`, else the line grey), size by width (small 1, medium 2, large 3, XL 4, unknown 2), and dashes `[6, 4]` for both end of life and under an hour. Under a day draws like fresh; a Drifter hole has no look.
- Life has three values (`IT_WH_INFO_TXT` ~33937, `IT_WH_RANK` ~33936): `lt1d` (< 1 day), `eol` (< 4 h), `lt1h` (< 1 h); empty = not set. The same list feeds the System panel's Connections list (selects `data-wh-le` ~37212, via `whInfoOptHtml`), Intel's wormhole options and tags (`itWhOptHtml` ~34194, `itWhInfoTagHtml` ~34149), Intel's chat reading (`itWhInfoOf` ~33941), the Connections list's sort (`WH_LF_ORD` ~37185) and row word (~37202), the routes' words (`WH_RT_LIFE` ~37878), the chain's read-back (`whRead` ~36441) and the shared map (`SH_LINK_F` ~39180, the save diff ~39115; the server's `server/core/rules.mjs` `INFO.life`, `LINK_F`).
- CCP's total lifetime per hole type is in the page (`IT_WH_LIFE`, from `tools/gen_wh_table.py`): 4.5 h (8 types), 12 h (10), 16 h (50), 24 h (29), 48 h (4: B041, B520, C391, U319).

## 2. Decisions

Asked 2026-12-12 by multiple choice; every answer the "(Recommended)" one.

- **D1 Menu contents:** [stated] "Life, mass, size", "Drifter hole", "Remove connection" (with a confirm), "Mass…" (opens the Mass panel on this hole; now the heading's icon, D8). The signature IDs stay in the System panel; the menu's heading shows them.
- **D2 Hitting a line** (beyond his answers: the tolerances, set in the mockup): right-click a line; press and hold on a phone. Boxes are tested first. A line counts within 8 px on screen (mouse) or 14 px (touch) of its drawn curve; the nearest wins.
- **D3 Controls:** [stated] "A button row per property (Recommended)": rows in the Mass panel's one-tap look (`.wh-lnk` + `.dmg-seg.hm-seg`, mass with its colour dots `cm0/cm1/cm2`). One tap sets a value and the menu stays open. Pressing the value shown again clears it (Not set / unknown). Life takes two rows of four (D9). Drifter is a check item; Remove a menu item.
- **D4 Remove and Mass:** Remove asks in the menu ("Remove the connection A ↔ B?" Remove / Cancel), then `whLinksDel` (the Connections list's own delete). The Mass icon closes the menu, selects one end (the focused one if it's an end, else `a`) and opens the Mass panel on this hole (an open or saved unfinished run on it is shown as today).
- **D5 Line look:** [stated] "Yes, every value distinct (Recommended)", then, with seven life values, [stated] "Grouped into four (Recommended)":
  - life (the value now, D10): dots for < 1 h (round caps, `[0.1, 6]`, at least 3 wide so a small hole's dots still show); short dashes `[6, 5]` for < 4 h (EOL) and < 4.5 h; long dashes `[14, 6]` for < 12 h, < 16 h, < 24 h; solid for < 48 h and not set;
  - a Drifter hole: a diamond at the line's middle in the site's Drifter colour (`--it-wh-drifter`, hot pink: D15; the mockup drew it in `--it-wh`), at least about 5 px on screen at any zoom;
  - mass colour and size width as today.
- **D6 Highlight:** [stated] "Highlight the line (Recommended)": while its menu is open the line has a cyan glow under it (`--cyan` at 35%, 8 wider); it goes when the menu closes.
- **D7 Mockup:** [stated] "Make a mockup (Recommended)".
- **D8 Heading buttons:** [stated] (of the mockup's menu) "just use the mass button's icon in a small button top right (dont forget the x for closing this popup)." The heading's top right: the Mass toolbar button's icon (`WH_MASS_SVG`) in a small icon button (`button.wh-lib`, 28 px; 44 px on a phone) and the page's close button (`button.x-close`). The system menu keeps having no close button (051 D25); the × is on this menu only, by his word.
- **D9 Life values:** [stated] "All seven (Recommended)": < 1 h, < 4 h (EOL), < 4.5 h, < 12 h, < 16 h, < 24 h, < 48 h, plus Not set. Codes: the three old ones keep their codes (`lt1h`, `eol`, `lt1d` = < 24 h, so old data and old tabs read the same), four new: `lt4h5`, `lt12h`, `lt16h`, `lt2d`. Words: `<1h`, `EOL <4h`, `<4.5h`, `<12h`, `<16h`, `<24h` (was "<1 day"), `<48h`; the long words say "Less than N hours of life remaining" (< 4.5 h adds "a fresh small hole", < 48 h names the four 48 h types). In the menu: "Not set, < 48 h, < 24 h, < 16 h" over "< 12 h, < 4.5 h, EOL, < 1 h".
- **D10 Count down:** [stated] "Count down from when set (Recommended)". Setting life also stores when (`l.lt`, ms). The value shown everywhere is the value now: the shortest value at least as long as what can be left (`whLifeNow`: hours of the value set minus hours since; e.g. < 16 h set 8 h ago is < 12 h now; at 1 h or less, or past its time, < 1 h). A value with no time (older data, a value read from Intel chat without one) stays as set. The menu's label says when it moved: "Life · set 8 h ago as <16h", and ", likely gone" once past its time.
- **D11 Everywhere:** [stated] "Everywhere life shows (Recommended)": the line menu, the Connections list, Intel's wormhole options, tags and chat reading, the routes' words, the sort (section 4).
- **D12 Info text cap:** [stated] "Raise to ~480 (Recommended)" (section 8).
- **D13 Queue:** [stated] "Show me the update first (Recommended)": queued only after he OKs the revised mockup.

Build review 2026-12-12 (build session; multiple choice, every answer the "(Recommended)" one):
- **D14 Older tabs on a shared map:** [stated] "Translate for old tabs (Recommended)". Found at the review: today's page (proto 1) refuses a whole `link+` / `link` op when any field or value is unknown (`shFields` ~39192 returns null, `shCheck` ~39197), and `shWireRead` rebuilds a whole map op by op, so a connection carrying `lt` or a new life code would vanish from an older tab, with its end IDs, until it reloads (not only "miss those changes", as section 4 first said). The server already keeps each socket's version (`s.ver`, `server/core/room.mjs` ~59, unused today). So (section 4): for a proto-1 socket the server sends links without `lt` and with the four new codes rounded up to a value that's still true (`lt4h5`, `lt12h`, `lt16h` → `lt1d`; `lt2d` → not set), in the snapshot, the catch-up log and live ops. Options he was given: A build as planned (old tabs drop those connections), B the server refuses proto 1 (the page's existing "reload the page" line, a few minutes of it for everyone at the deploy), C translate.
- **D15 Drifter colour:** [stated] "Hot pink (Recommended)": the diamond on the line and the menu's Drifter check use `--it-wh-drifter`, as every other Drifter on the site (045, the owner: "let's do pink and dashed"; the Wormholes tab's own `.wh-dr`).
- **D16 A life written without a time clears the old time** (the build session's own call, told to him): on the page (an Intel or chat value, any path that sets `life` without `lt`) and on the server (a `link` op with `life` and no `lt`, e.g. from a proto-1 tab, deletes the stored `lt`), so a stale time never counts down a new value.

## 3. The change on the map (as in the mockup's `patch.py`)

1. `whLinkAt(q, tol)`: the connection whose curve (sampled 32 steps with `whCurve`, point-to-segment distance in screen pixels) passes nearest to screen point `q` within `tol`; `WH_LN_HIT = {mouse: 8, touch: 14}`.
2. Right-click (`contextmenu` ~40039): box → `whMenuOpen`; else a line → `whLnMenuOpen(l, x, y)`; else `whHereOpen`. Press and hold on empty space (~39999): a line within 14 px → `whLnMenuOpen`, else `whHereOpen`.
3. The menu lives in the system menu's element (`.wh-smenu`, `whMenuPlace`/`whMenuReplace`, `whMenuKey`, Esc and outside clicks). `whS.lnMenu` = the line's key while open (`whS.menu` stays null); the class `wh-lnm` while it's the line's. `whMenuClose` clears both and repaints (drops the highlight).
   - Heading: "A ↔ B", a dim line with each end's ID ("A: ABC-123 K162 · B: no ID"), the Mass icon and × at its top right (D8).
   - Rows: Life (two rows, D9; the value now pressed, D10), Mass (> 50%, < 50%, < 10%, with the colour dots), Ship size (S, M, L, XL); hovers give `IT_WH_INFO_TXT`'s long words.
   - Items: Drifter hole (check), Remove the connection.
   - A read-only shared map (`shRo(shFront())`, Viewer or offline): `shRoText` under the heading, the edit buttons `aria-disabled="true"`; pressing one says why (as Add does, 090 D3). The Mass icon and × still work.
4. `whLnAct`: life → `l.life = v; l.lt = Date.now()` (cleared: `''`, `lt` deleted); mass / size → the value (`''` when cleared, as `whAddLink` makes them); Drifter toggles `l.dr`; then `l.u = Date.now()`; `whSave(); whEndSave(); drawKey = ''; whPaint(true); itMapRefresh(true)` (the Connections list's own save path); the menu is redrawn in place with focus kept on the pressed button; one `whMsg` line ("A ↔ B: life EOL <4h.").
5. Keyboard: `whMenuKey`'s arrows also reach the rows' buttons (`.dmg-seg button` added to its item list). Lines can't be reached by keyboard (a canvas); the Connections list stays the keyboard way.
6. Drawing (`whPaint` ~36880): the dash for the value now (`WH_LN_DASH[whLifeNow(l.life, l.lt)]`), round caps for dots, the Drifter diamond, the highlight drawn first under the open menu's line.
7. `hmOpen` (~38762) takes `whS.hmWant` (set by the Mass icon): that hole's run or a fresh setup for it.
8. The count-down moves on its own: once a minute while the Wormholes tab is shown, compare each link's `whLifeNow` with the last drawn one and repaint only when one changed (LESSON #120: no timed redraw without a compare). Put the values now into the draw key so the existing compare catches them.

## 4. Life everywhere (D9–D11; not in the mockup, which shows the map and the menu)

- `IT_WH_INFO_TXT.life`: the seven entries (D9 words), in order longest first, so every select built from it (`whInfoOptHtml`, `itWhOptHtml`) offers all seven. `IT_WH_RANK.life`: `['lt2d', 'lt1d', 'lt16h', 'lt12h', 'lt4h5', 'eol', 'lt1h']` (the worse wins when chat names two).
- `WH_LIFE_H`, `WH_LIFE_UP`, `whLifeNow`, `whLifeLeft`: one place for the hours and the count-down; every place that shows a life uses `whLifeNow(life, setAt)`.
- System panel's Connections list: the select shows the value now; choosing one sets `lt` too (`whLSave` ~37268, the several-at-once edit ~37284 included); the row word (~37202) shows the value now for < 4.5 h and shorter (today it shows only `<1h` / `EOL`); the sort (`WH_LF_ORD`) orders all seven by hours.
- Intel: `itWhInfoOf` (~33941) also reads "< 4.5 h", "< 12 h", "< 16 h", "< 48 h" / "< 2 days" (the existing `LT` / unit patterns); a wormhole entry's life counts down from the entry's own time (`s.t`, what `itWhInfoTagHtml`'s `age` already shows); tag colours: `bad` for < 1 h and EOL, `warn` for < 4.5 h to < 24 h, none for < 48 h.
- Routes: `WH_RT_LIFE` gets words for the new values ("under 4.5 h left", "under 12 h left", "under 16 h left"; < 24 h and < 48 h add none, as < 1 day adds none today); routes use the value now.
- The chain's read-back (`whRead` ~36441) keeps `lt` with a valid life (in the mockup's patch); Share's export / import (`whChainExport` ~37388, `whChainRead` ~37406, `whChainMerge` ~37447) carry `lt` too, so a shared chain counts down from the same moment. A life set without a time clears `lt` (D16).
- Shared maps (D9 needs the server; the owner accepted the change):
  - `server/core/rules.mjs`: `INFO.life` gains `lt4h5`, `lt12h`, `lt16h`, `lt2d`; `LINK_F` gains `lt` (a whole number of ms, not in the future by more than the 2-minute slack 092 uses, `''` clears); `PROTO = 2` (the server still accepts 1, as its rule says).
  - The page: `SH_PROTO = 2`; `SH_LINK_F` the same; the save diff (~39115) sends `lt` with `life`.
  - **Older tabs (D14):** today's page (proto 1) refuses a whole connection with an unknown field or value (`shFields` / `shCheck`; `shWireRead` rebuilds op by op), so the server translates for proto-1 sockets: one function in `server/core/` (e.g. `forVer(ver, msg)`, used wherever the room sends a snapshot, a catch-up log or ops) drops `lt` from link fields and rounds the four new codes up (`lt4h5`, `lt12h`, `lt16h` → `lt1d`; `lt2d` → `''`); proto-2 sockets get the message as is. Broadcasts send one copy per version in use, not one per socket. A `link` op with `life` and no `lt` deletes the stored `lt` (D16), whichever version sent it.
  - **The new page reads leniently on arrival** (so a later bump doesn't repeat this): an unknown field in an arriving op is dropped and the rest of the op kept, and an unknown value reads as absent; only on arrival (`shCheck` / `shWireRead`), never for what the page sends. The server stays strict.
  - Order: the owner deploys both Workers first (test, then live), then merges the page. With D14 an older tab keeps working the whole time.

## 5. Where the look doesn't change

- The Intel map's wormhole entries and the minimap draw as today.

## 6. Checks (a new `tools/page_checks/wormhole_lines_check.py`, Playwright, as the mockup's `snap_lm.py`; plus the existing checks the life change touches)

- `whLinkAt` finds each of five lines 6 px off its middle and nothing far from every line; a box under the point wins over a line.
- Right-click on a line opens the line menu (`.wh-lnm`), `whS.lnMenu` is the line's key, four rows (life two), the pressed buttons match the line's values now, the heading names both ends and their IDs, the menu fits inside the map; the Mass icon and × sit top right.
- Press and hold (touch pointer, 550 ms) on a line opens it at 390 px; every target is 44 px or more there.
- Setting life, mass, size saves at once (`tvWhChain`), the menu shows the new choice, life stores `lt`; read back (`whRead`), `lt` stays; pressing the value shown again clears it; Not set clears life; Drifter toggles.
- The count-down: `whLifeNow('lt16h', 8 h ago)` = `lt12h`, `('lt1d', 19.75 h ago)` = `lt4h5`, `('lt1d', 21 h ago)` = `eol`, `('eol', 5 h ago)` = `lt1h`, no time = as set; the menu's label "set 8 h ago as <16h".
- Remove asks; Cancel keeps the connection and closes the menu (highlight gone); Remove deletes it. × closes the menu and drops the highlight. The Mass icon opens the Mass panel with `hmState().link` on this hole.
- A read-only shared map (`shFront` stubbed as a Viewer): buttons `aria-disabled`, pressing one changes nothing and says why.
- Drawing: with `c.setLineDash` spied, each life value draws its group's pattern (D5); a Drifter line draws the diamond in `--it-wh-drifter`'s colour (D15); the open menu's line draws the glow first; a once-a-minute tick repaints only when a value now changed.
- Life everywhere: Intel chat lines with "<4.5h", "<12h", "<16h", "<48h" give the right value (the existing Intel parsing check); the Connections list's select offers seven and sets `lt`; the sort orders them; the server's Node tests accept the four new codes and `lt` and refuse a bad `lt`; `shared_map_check` round-trips `lt`.
- Older tabs (D14): server Node tests: a proto-1 socket's snapshot, catch-up and live ops carry no `lt` and only old life codes (each new code rounded up as section 4), a proto-2 socket's carry them as sent; a proto-1 `link` op with `life` and no `lt` clears the stored `lt` (D16). `shared_map_check`: a page started as proto 1 (`SH_PROTO` set to 1 and the arrival reader made strict as today's page) keeps every connection while a proto-2 page sets the new values. The new page's lenient arrival: an op with an extra unknown field keeps its known fields.
- Mutants: `whLinkAt` returning null; EOL drawn as < 1 h; `whLnAct` not saving; highlight not cleared on close; `whLifeNow` not counting (returns the set value); `lt` dropped by `whRead`; the server refusing `lt`; the server not translating for proto 1; the server rounding a new code down (to `eol`); `lt` kept when life is written without one.
- The usual: `check_ui_rules` (0 problems on the patched mockup page), `check_html_sinks` (baseline unchanged on the patched page), `check_subtext` (with the cap raised, D12), page size (+~3.2 KB gzip on the source in the mockup, before the life-everywhere parts).

## 7. UI rules it touches

- One menu: reuses the system menu's element, look, placement and keys.
- Close button: the system menu has none (051 D25: "a menu, so no close button"); this menu gets the page's one close button (`button.x-close`, 44 px on a phone) because the owner asked (D8). An exception for this menu only, his decision.
- One-tap rows: the Mass panel's segmented look (`.dmg-seg.hm-seg`), not a new control; 44 px on a phone (the existing phone rule on `.hm-seg button`; the mockup measured every target ≥ 44 px at 390).
- Colour tokens only: `--cyan` (glow), `--it-wh-drifter` (Drifter, D15), `--amber`/`--danger` (mass, as today).
- One switch (section 13): the snapping switch is the page's switch (`input.mys-sw`, `role="switch"`, in a `label.wh-lz` row like "Show logged-off pilots").
- Drawing cost: no timed redraw without a compare (section 3.8); hit-testing only on right-click or a hold (at the 2,000-link cap about 64,000 short sums per click).
- Phone: press and hold; the menu scrolls inside the map when it's taller than the room (as the system menu, 065a).
- No button inside a button.

## 8. Info text it touches

- `whmap` "[Connections]" (22 words now), proposed (about 75 words): "[Connections] Right-click a line (hold on a phone) to set its life, mass, size or Drifter, open Mass on it (its icon), or remove it. Life counts down from when it was set. On the line: dots under an hour, short dashes under 4.5 h, long dashes under a day, solid otherwise; thicker for bigger ships; amber, then red, as mass drops; a pink diamond marks a Drifter hole. Each side of a hole has its own signature ID: hover the mark at its end, or see that side's list."
- `whmap` "[Moving around]" (section 13): one sentence added, about 14 words: "⚙ → Snap to the grid lines boxes up on the dots; hold Alt to place one freely."
- The whmap ⓘ cap goes from 420 to the final count, about 480 (D12; `check_subtext`'s `INFO_ALL_MAX_BY_KEY`, set from the final count as before; the snapping sentence counts in it).
- Intel's panels: search `CARD_INFO` for "1 day", "<1h", "EOL" at the build; any line naming the three old life values gets the seven (or a general wording).

## 9. Reuse, don't add

| Piece | Page's own |
|---|---|
| the menu element, placement, keys, closing | `.wh-smenu`, `whMenuPlace`, `whMenuReplace`, `whMenuKey`, `whMenuClose` |
| heading, items, delete style, check box | `.wh-mh`, `button.wh-mi`, `.wh-mdel`, `.wh-sw` with `--wh-st` |
| the Mass icon, the × | `button.wh-lib` + `WH_MASS_SVG` (the Mass toolbar button's icon), `button.x-close` |
| the rows | `.wh-lnk` + `.dmg-seg.hm-seg`, `hmDotHtml`, `cm0/cm1/cm2` |
| the question | `whAskHtml`, `whAskFocus`, `data-wh-ask` in `whAskAct` |
| deleting, the curve, saving, read-only, ages | `whLinksDel`, `whCurve`, `whSave` / `whEndSave` / `itMapRefresh`, `shRo` / `shRoText`, `whAge` |
| the life words everywhere | `IT_WH_INFO_TXT` (one list, extended) |
| the snapping switch and its setting | the Wormholes settings rows (`label.wh-lz`, `input.mys-sw`, `data-wh-sw`, as `pilall`); `tvWhPilAll`'s reader / writer pattern |
| the grid | the dot grid's 24 already drawn in `whPaint`: one constant for both (`WH_GRID`) |
| New on purpose | `whLinkAt` (no line hit-test exists); `whLnMenuHtml` / `whLnMenuOpen` / `whLnAct` / `whLnOf` / `whLnLifeHtml` / `whLnLabHtml` (the line's menu); `WH_LN_DASH`, `WH_LN_HIT`, `WH_LIFE_H`, `WH_LIFE_UP`, `whLifeNow`, `whLifeLeft` (the count-down has no home yet); `whS.lnMenu`, `whS.hmWant`; CSS `.wh-lnm …` (row spacing, button padding, the heading as a flex row with its ID line, the ×'s margin, Drifter's check colour). `whLnSegHtml` is close to `hmSegBtnsHtml`, which is tied to the Mass panel's state (`data-hm-set`, `hmState`): the build should generalise `hmSegBtnsHtml` with the attribute name and the current value as parameters and use it for both, rather than add a copy. Snapping (section 13): `WH_GRID`, `WH_SP_GRID`, the setting's reader / writer and `whSnapOn`. The server's version translation (D14): one function in `server/core/`. |

## 10. Stored data

- `tvWhChain` links gain `lt` (ms, when life was set) beside `life`, and `life` may hold the four new codes. A newer page reads older data as today (no `lt`: not counted). An older page reads the new data: `lt` ignored, the four new codes read as not set (its `inf('life', …)` drops them), nothing breaks; going back to it loses those four values on its next save. Say both in the pull request.
- `tvWhSnap` (new key, section 13): `true` / `false`; anything else reads as off. An older page never reads it; the places a snapped drag saved are ordinary `tvWhChain.pos` numbers either page reads. Safe both ways; say so in the pull request.
- Shared maps: as section 4 (server first, then the page; D14 keeps older tabs whole).

## 11. Mockup

`conn_menu_mockup.html`, sent 2026-12-12, resent with D8, then with D9–D10; scripts in Project `claude/roadmap/conn-menu-mockup/` (README there). Built from main 58583c7 with `patch.py` and `mock.js` (six of CCP's J-code systems, five connections, one per look; one set to < 16 h eight hours ago, so it shows < 12 h). `snap_lm.py`: 65 checks at 1440 and 390 px, 0 failed. On the patched page: `check_ui_rules` 0 problems, `check_html_sinks` baseline unchanged (1487). `check_pii` not run (no names: CCP's system names, made-up IDs; read by hand). The mockup shows the map and the menu; section 4's other places are described here only. The mockup's Drifter diamond is lilac; the build draws it hot pink (D15). Snapping has no mockup (D24).

## 12. Hand test

(The build session's reply gives the steps with `tools\handtest\handtest.cmd <branch>` to start, which redeploys the test Worker because `server/` changed, and `tools\handtest\handtest.cmd main` to end, with the manual commands beneath as a fallback; claude/sessions/build.md.)

1. `git fetch origin && git switch <branch>` (the build session names the branch), then `python3 -m http.server 8000` in the repo folder, open http://localhost:8000. Back to main afterwards: `git switch main`.
2. Wormholes tab with a few connections (jump, or + Add). Right-click a line: its menu opens beside the pointer, the line glows; × closes it.
3. Press < 16 h: long dashes. EOL: short dashes. < 1 h: dots. Not set: solid. < 10% and XL: red and thick at once; press XL again: unknown width. Drifter: a hot pink diamond in the middle.
4. Count-down (console, paste-ready): `const l = whS.st.links[0]; l.life = 'lt16h'; l.lt = Date.now() - 8 * 3600e3; whSave(); whS.drawKey = ''; whPaint(true);` then right-click that line: Life shows "< 12 h" pressed and "set 8 h ago as <16h".
5. Remove: it asks; Cancel; then Remove: the line is gone. The Mass icon: the Mass panel opens on that hole.
6. The System panel's Connections list: Life offers seven; Intel: a chat line "J123456 <12h" (in a watched channel, or the Intel example) tags < 12 h.
7. Shared map (after both Workers are redeployed): set a line to < 16 h on one browser; the other shows it, counting from the same moment. As a Viewer (or offline): the menu says it's read-only and the buttons don't change anything.
8. Phone width (390 px, device view, touch): press and hold a line: the menu opens; buttons are finger-size.
9. Older tab (D14): with the shared map open in a tab of today's live page (threatvector.space before the merge, on the live Worker once it's redeployed), set a line to < 16 h from a proto-2 page on the same map: the old tab keeps the connection and shows it as < 1 day. (Only on the live Worker, where the old live page connects; otherwise covered by the checks.)
10. Snapping (section 13): ⚙ → Snap to the grid is off at first; turn it on: the laid-out systems move onto the dots. Drag a system: it steps from dot to dot and its top-left corner lands on one. Hold Alt while dragging: it moves freely. Select a few and drag the group: the one you grabbed snaps, the others keep their distance. Turn it off: the laid-out systems go back to today's spacing; the ones you dropped stay where you put them. Reload: the switch is as you left it.

## 13. Snapping to the grid (added at the build review)

[stated] 2026-12-12, at 095's build review: "can you add snapping to grid with this build?" The backlog item ([[dscan-backlog-12]], [stated] 2026-12-11: "we need to add snapping to the wormhole map. can be toggled on/off in settings but would snap to grid points on the map.") found, and the build session checked again on baba728: the map draws a faint dot grid every 24 map units (48 when zoomed out below 0.45; in `whPaint`) and nothing lines up with it; a box is 112 × 48 (`WH_NW` / `WH_NH`); a drop saves each moved system's place rounded to whole units in `tvWhChain.pos` (pointer-up ~40106, then `whTreePin`; a shared map sends it as a `pos` op); the tree layout spaces systems `WH_SP` lr 150 × 64 / tb 130 × 84 (~36729), none of them multiples of 24; Wormholes settings (⚙) has Map › Rearrange as a tree and Pilots › Show logged-off pilots (~36681).

Decisions (multiple choice; every answer the "(Recommended)" one, D22 after a talk-through):
- **D17 What lines up:** [stated] "Top-left corner (Recommended)": a box's top-left corner on a grid point (rows and columns line up; 112 isn't a multiple of 24, so centres wouldn't).
- **D18 When:** [stated] "While dragging (Recommended)": the box steps from point to point as it moves, so where it lands is what you see.
- **D19 Grid:** [stated] "Always 24 (Recommended)": `WH_GRID = 24`, the fine dots, whatever the zoom (the drawn 48 when zoomed out is every other point of the same grid).
- **D20 Default and where:** [stated] "Off (Recommended)". A switch "Snap to the grid" in Wormholes settings under Map (the page's switch, as Show logged-off pilots), kept in this browser as `tvWhSnap` (`true` / `false`; anything else off); never sent to a shared map (the places it makes are).
- **D21 Alt:** [stated] "Yes, Alt skips it (Recommended)": with Alt held during a drag the boxes move freely (read on each move, so pressing or letting go of Alt mid-drag switches).
- **D22 Rearrange / the tree layout:** asked "Leave its spacing" (option 1), "Space it on the grid" for everyone (option 2), or grid spacing only while snapping is on (option 3, recommended after the talk-through); the owner asked [stated] "does this mean everyone sees different layouts in some cases?" (answered: yes, for systems nobody placed by hand, as already today: the tree's direction follows each screen, `whTreeDir`; hand-placed systems are the same for everyone), then [stated] "ok, let's go with your recommendation." → option 3: while the switch is on, the tree layout uses `WH_SP_GRID` (lr 144 × 72, tb 144 × 96, multiples of 24) and every automatic place (`whPlaces`, including a chain's start) is rounded to the grid; off: today's `WH_SP` and places exactly. `whTreeDir`'s fit uses the spacing in use. Hand-placed systems (moved, locked, pinned) stay where they are until moved; their children land on grid points (rounded). Turning the switch on or off lays the map out again (`drawKey` cleared); nothing stored changes.
- **D23 Group drag:** [stated] "Grabbed box snaps (Recommended)": the grabbed box's top-left snaps; every other box in the group moves by the same amount (the group's shape kept).
- **D24 Mockup:** [stated] "No mockup (Recommended)".

The change: in the drag's move handler (~40097), `d.kind === 'move'` with `whSnapOn()` and no `ev.altKey`: work out the grabbed box's new top-left from the pointer as today, round it to `WH_GRID`, and move every box in `d.from` by that rounded offset; the drop (~40106) saves as today (the grabbed box's place is then a multiple of 24). Locked systems don't move (as today). Nothing else changes: pan, the band, pinch, menus, `whTreePin`.

Checks (cases in `tools/page_checks/wormhole_tree_check.py`, which already drives drags and layouts): switch off: a drag and a layout give today's places exactly; on: the grabbed box's top-left is a multiple of 24 during the drag and after the drop; a group keeps its offsets; Alt held: free; laid-out systems on the grid with the switch on, `WH_SP` places with it off; a placed off-grid system stays put when the switch is turned on; `tvWhSnap` read back after a reload, a bad value reads as off; the switch is a `role="switch"` and reachable by keyboard. Mutants: snapping applied with the switch off; Alt ignored; every box snapped on its own (the group's shape changed); the tree's grid spacing used with the switch off.

## Built (build session, 2026-12-12, v2026.12.12.3)

Built on main baba728 as planned, with the build review's D14–D24. Where the build differs from the sections above:
- **The count-down's repaint** (section 3.8) rides the Wormholes tab's own tick (`whLocArm`, every `WH_LOC_MS`, already running while the tab is in front): each line's value now is in `whPaint`'s draw key, so the tick repaints only when one moved. No new timer.
- **One writer for life** (D10, D16): `whLifeSet(l, v, at)` sets life with its time or drops the time; the line menu, the Connections list (a new choice is counted from now, the one shown keeps its time), + Add (its life now counts down too) and Share's merge all use it.
- **One row builder** (section 9): `hmSegBtnsHtml(k, opts, cur, o)` takes the line menu's attributes through `hmSegAttrHtml`; the line menu's rows are `whLnSegHtml` around it (opts `[value, text, colour, hover]`).
- **The Drifter mark** (D15): `whCols().dr` (`--it-wh-drifter`), the menu's Drifter check the same.
- **The server** (D14, D16): `forVer(ver, msg)` in `server/core/rules.mjs` (snapshot, catch-up, live ops; an op left with nothing is dropped, an add left with nothing is a plain add); the Worker sends each socket its version (`toAll` writes one copy per version in use, `toMe` for a socket's own answer); `lifeLt` in `server/core/map.mjs` adds `lt: ''` to a `link` / `link+` op with life and no `lt`, so newer pages drop the old time too. The hand test helper page says hello as proto 2.
- **Lenient arrival** (section 4): `shFields` leaves out an unknown field or value; `shCheck`'s add whose fields are all unknown stays an add.
- **Snapping's checks** (section 13) are part `snap` of `tools/page_checks/wormhole_lines_check.py`, not cases in `wormhole_tree_check.py`; the tree's spacing switch is `whSp(d)`, the rounding `whGridPt`.
- **Info text** (D12): the whmap ⓘ cap is 492, the final count with the snapping sentence (about 480 without it); [Connections] slightly shorter than section 8's wording.
- **Checks:** `wormhole_lines_check.py` (16 mutants), `shared_map_check.py` `life_cases` (`--life-only`, 3 mutants), server tests 9 and the per-version flow (6 new server mutants); `wormhole_sig_check.py` now expects the renamed word `<24h`.

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| Wanderer's lifetime choices: "less than N hours remaining" for 1, 4, 4.5, 16, 24, 48 h, default 24 h; its line changes only for 1 h and 4 h | Wanderer's own code (primary for Wanderer), https://github.com/wanderer-industries/wanderer at 9e36a42: `assets/js/hooks/Mapper/components/ui-kit/WdLifetimeSelector.tsx`, `types/connection.ts` (TimeStatus), `SolarSystemEdge.tsx` (not a secondary source: the product's own code) | 2026-12-12 | verified |
| CCP's total lifetime per hole type (4.5 / 12 / 16 / 24 / 48 h; the 48 h types B041, B520, C391, U319) | the page's `IT_WH_LIFE`, from CCP's types via `tools/gen_wh_table.py` (sourced there); counted again at the build review on baba728: 8 / 10 / 50 / 29 / 4 types | 2026-12-12 | verified |

Everything else comes from the page itself or the owner's answers (snapping and D14–D16 add no outside facts).
