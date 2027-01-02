# Plan: the Intel and Wormholes tabs on one layout

**Status (2027-01-01): in build as 143.** Written by a research session against main 731643c (v2027.01.01.1). Built before `camps-and-chain-kills-plan.md` ("Layout first (Recommended)"). One delivery in two steps: A the page's frame (section 3), then B the Intel tab (section 4). No open questions.
Mockup, approved by the owner on 2027-01-01 (section 2a): `Claude outputs/map_tabs_mockup.html`, scripts `roadmap/map-tabs-layout-mockup/` (README there; 515 checks, 0 failed).

## 1. What was asked
- [stated] 2027-01-01 "i'd like to try and bring the two map tabs closer in look/feel. the wormhole map sort of encompasses everything on the tab whereas the galaxy map has a lot of info outside of it."
- [stated] "both tabs should get very similar treatment whether that be a bar at the top or bottom or whatever but it should be intuitive, not very wordy and it should look clean."
- [stated] the Intel switch: "or the switch becomes a higher level setting that doesn't live ON a tab."
- [stated] the space above the map: "this is my biggest issue w/ the current design. i find that the map is never centered in my screen on that monitor."

**Measured on main:** Intel's map starts about 390 px down and is 720 px high at most (`itMapH`), so it never fits a 950 px window. The Wormholes map already sizes itself to the window (`whPaint`).

## 2. Decided (all [stated] 2027-01-01)
- "1. yes, 2. yes": the switch in the header's Intel box; the status line a small label; the map's title and hint gone; the legend behind a button; "Map: within" into the settings; Near You on the left with Favorites and Filters; a ticker that opens into a drawer.
- **Switch:** the first one "doesn't fit what's around it". The power key: "acceptable as long as the on/off state mirrors the eve toggle on the left side of that same bar", then "1. A".
- **Feed:** "feed below really can't work with this design regardless because mousewheel with the map using all of the page just zooms so that's not an option. the rest of it looks pretty great so let's go with the ticker/drawer combo." Its height can be reset ("is there a way to reset the drawer height to the default") and is remembered ("4. yes").
- **State label** at the top ("2. top"). **Narrow windows:** the budgets as three dots, version and refresh out of the header ("3. yes"). **Filters behind one button:** "I'm on the fence about this but for now, yes."
- **Problems in the amber bar:** "i'd work out a good place to mimic the amber bar that usually provides warnings (like when zkill is slow or ESI is down)"; and "should wrong browser also get the amber bar?".
- **Footer:** "can we fit it on one line just below the map so there's never any scrolling on the map views?". Slim ("2. yes").
- "Intel isn't set up" stays a quiet label ("1. yes").

## 2a. The build review (2027-01-01, build session): what changes. Newer than sections 3 to 7
Measured on the rebuilt mockup, on main 731643c. The final mockup shows all of it ([stated] "after all of your questions are answered, make sure we do a final mockup."); the owner approved it on 2027-01-01 ([stated] "3. yes", to "Do you approve this mockup, so I can start building 143?").
- **His second monitor's window:** [stated] "1920 x 911".
- **The amber pulse** of today's switch while Intel is off goes: [stated] "yes it's ok to lose the amber pulse".
- **R0 One design at every width.** [stated] "why are we keeping the old layout for anything? the new design should support whatever width the user resizes to (might not look amazing but we should account for it w/out having an old design be the design)." Replaces "phones and small windows stay as they are" and every "from 1280 px up" below.
- **R1 One header row at every width, measured, not by a width table.** The page takes the first step that fits: (1) everything; (2) version and refresh to the footer, the budgets as dots; (3) the title hidden from sight; (4) tabs into the page's own More menu one at a time from the right, Intel, Wormholes and the tab in front kept; (5) the profile's words shorter; (6) the budgets to the footer; (7) only the tab in front, with an arrow; (8) on the narrowest phones the smaller logo, no character switcher. [stated] "as width becomes an issue, the tabs (intel, wormholes, etc.) can become a partial list w/ a dropdown or a single tab selected w/ a dropdown, right?", "like you do on the phone layout". It covers the open Fleet tab too. Measured again on a resize, a tab switch, Fleet opening or closing and a change of the profile's words; never on a timer.
- **R1a The other tabs and the footer.** [stated] "footer should be a footer no matter what. not mid-page.", "the non-map tabs just dont look good now." The footer is at the window's foot on every tab (at the end of the page when a tab is taller than the window). Every tab gets the maps' frame; their content is centered, 1400 px at most ([stated] "1. centered").
- **R1b The logo is as tall as the buttons in the profile bar** (44 px, a phone 40), level with them: [stated] "now it looks too large (my fault). can we tweak it just a bit to make it look like it fits similarly to the eve bar buttons?"
- **R1c Narrow windows:** where Near You or Filters and a 480 px Feed don't fit side by side they take turns, each ending above the Feed's bar; the Wormholes name and label go under the toolbar below 1080 px; a phone keeps 44 px controls and the page never scrolls on the map tabs, so one finger moves the map there ([stated] "2. yes").
- **R2 The match count and the "sent to EVE" note go to the top center.** [stated] "let's move these to a more prominent spot in the user's field of view. aligned top-center (or close to it unless long map names would cause issues). filter matches would have priority for the space over "sent-to-eve". that could be somewhere in the upper 3rd of the view (allign center though)."
  - The match count: centered on the part of the map no panel covers, in the top row between the label and the buttons, else in the next free row.
  - The note: centered under it, never below the upper third. The same place on the Wormholes map.
  - **It steps both ways** ([stated] "make it clear that it can be used for navigating them. the > is pretty small."): an arrow button each side (38 px wide, a phone 46), the middle with one fixed width; a press on the middle goes back to the current match; the arrows wrap round and are off with fewer than two matches.
  - **The note is an announcement, as an achievement in EVE** ([stated] "can we make it look more, creative and spacey? almost like an achievement in eve?"), in the site's own drawing, never CCP's art: a plate between two orbit arcs, "DESTINATION SET" / "ROUTE SENT", the system, a star a jump (10 at most) that one light runs along once, then the details. Played once (none with reduced motion). Sent: it goes by itself after 7 s, not while the pointer or the focus is on it. A problem ("NOT SENT") is amber, keeps its button and stays until closed.
- **R2b Tabs:** only the tab in front has the amber line; a hovered one gets a grey line. Fleet's line is level with the others.
- **R3 The Feed makes room sideways:** while Filters or Near You is open the Feed starts right of it (from the hand test, [stated] "let's have the intel feed align in the center by default": it stands in the map's middle, and moves right only as far as it needs); both keep their full height at any Feed height ([stated] "wont that be complicated by the feed being pulled higher up the map? it's resizable."). A filter's settings panel opens over the Feed. Centering uses the part of the map above the open Feed, or the whole map when under 160 px is left; dragging the Feed never moves the map.
- **R4 Wormholes:** the label drops its button, then its words, when it would reach the toolbar.
- **R5** Both maps may shrink to 400 px.
- **R6 States missing from B6:** permission taken back while it runs, or refused at a start (INTEL-02): amber bar, "Allow reading". "Intel moved here" and "the tab running Intel was closed": the label, not the bar. The power key failing on another tab opens the Intel tab. INTEL-02's "Press the slider again" becomes "Press the power button again"; the profile's "Turn Intel on" follows the key.
- **R7 The Filters button** keeps its funnel and shows how many Only filters are on; the colour's name is in its hover.
- **R8 The filters' name line follows what you point at** ([stated] "shouldn't we have the info panel move w/ whatever is hovered instead of being sticky based on what's already selected? it only shows when you hover a filter anyway."): hover or keyboard focus, then the filter just pressed for `IT_MAP_NAME_MS`. No native title tooltip while the line shows; hidden while a settings panel is open. No new timers, no canvas redraw on hover.

## 3. Step A: the page's frame (every tab)
- **A1 One header row, 64 px:** logo and title, tabs, lookup budgets, version, refresh, the profile bar. The tagline and its sweep go.
- **A3 The Intel switch:** a power key joined to the right of the Intel box in `#profile`, inside no other button: the EVE lamp's own class and states, `role="switch"`, 44 px, the id `intelSw`. Not set up, or the folder lost: a press opens the Intel tab with the settings, from any tab. Intel on in another tab: dark, and a press moves Intel to this tab. A browser that can't run Intel: no key.
- **A5 The amber bar** (`.sys-strip`'s look) gets a second line-holder after `#sysStrip`, for Intel's problems.
- **A6 The footer:** CCP's notice word for word (Developer License Agreement 7.1 and 2.7); the rest shortened, the same three links; the version and the refresh button at its right end when the header drops them.
- **A7 The Wormholes map** ends above the footer.

## 4. Step B: the Intel tab
- **B1 The map is the tab:** no card frame, title or hint line. Both maps start and end at the same place, and neither tab scrolls.
- **B2 Left column:** Favorites, Filters, Near You (a radar icon; its count and amber as today). Filters and Near You take turns. "On the fence": keep the filter column's own code untouched, so showing it always is one line.
- **B3 Top:** the search box, then the state label; at the right zoom, gear, info. Their panels open inside the map.
- **B4 Legend** behind a button at the bottom left, on both maps, shut by default. From the hand test ([stated] "as far as legends go, this sucks."): the Wormholes one shows the map's own drawings by section (systems, status, effect, connections, the circle), Intel's the same way (systems, reports, lines); both open beside an open panel, never over it.
- **B5 The Feed's ticker and drawer** at the map's foot: shut, the newest row in one line and the count; a press or a drag upwards opens it, 140 px to the map less 60, default 340, a reset arrow while it isn't the default; open or shut and the height kept in `dscanIntel` (`feedOpen`, `feedH`). New rows keep what you are reading in place.
- **B6 The lines above the map** (each state has one place):

| Before | Now |
|---|---|
| Status line | The label: system and age of the last line; its details behind a press |
| Stopped / Intel off, ready | Label "Intel off", button "Turn on" |
| Not set up | Label "Intel isn't set up", button "Set up" |
| The folder needs the browser's OK this visit | Label "Intel off", button "Turn on" |
| On in another tab, moved, paused while the other tab logs in | Amber bar, button "Move Intel to this tab" |
| An error, the folder lost | Amber bar with the error's own text and code |
| Your system isn't known | Amber bar |
| No character picked (found by the fresh review) | Amber bar, button "Open Intel settings" |
| In a wormhole, paused | The label; the sentence behind a press |
| Your character logged off, with its stop button | Amber bar |
| Sound needs a press, other notes | Amber bar |
| Wrong browser | Amber bar with a close button; closed, it stays closed (`tvIntelNoFs`) and the label "Intel needs Chrome or Edge" remains |
| What Intel does | The info panel |

  One bar; its lines stack, the most important first, 3 at most and "+N more"; on both map tabs.
- **B7 The example:** on a first visit the drawer holds it, shut, its ticker reading EXAMPLE. "See an example" opens the drawer with it.
- **B8 Words:** "the switch beside the gear" becomes "the power button at the top". "Map: within" moves into the settings' box 4.

**Not here:** Intel running on kills alone is `camps-and-chain-kills-plan.md`'s.

## 4b. Decided in the hand test (2027-01-01; newest, wins over the above)
- The Feed stands in the map's middle and gives way to what is open at the left. Budgets panel always whole in the window.
- Both legends drawn with the maps' own marks, by heading, beside an open panel. A sent note is short, the rest under Details.
- The system just picked is marked 30 s or until the next pick, one at a time, its name above it at every zoom. A pick keeps no route; a press on the map does.
- A Feed or Near You row rings its system on hover, no route; a press centers and marks it, no route.
- Wormholes: Show on the Intel map in a k-space system's menu; "Use EVE-Scout holes in route mapping"; Routes' heading and Shortest at the left.
- The left-hand and top-right map buttons and the legend's have a name line on hover. The filters' name line doesn't let the pointer through to the map.
- The map search's suggestions stay while the menu of one of them is open.

## 5. Checks
New `map_tabs_layout_check.py`, a mutant for each rule. Stored data, both ways: new fields in `dscanIntel` and one new key; an older page ignores them.

## 6. Carrying cost (ESTIMATES)
(1) 4 to 5 minutes on a full run. (2) 5 to 7 KB served. (3) About 15 lines in CLAUDE.md. (4) Later features: a new Intel problem goes in the bar, not above the map; a new header control gets a step in the header's measured order.

## 7. Questions, answered
[stated] 2027-01-01 "my only concern is that as of now, every build takes hours. how much time can we save by doing both?", then "1. yes, 2. yes, 3. yes, 4. yes": one delivery, two steps, the owner's hand test before the long run; the power key dark while Intel runs in another tab; version and refresh at the footer's right end.

## Sources
Sources: none (no outside facts). Sizes and behaviour were measured on main 731643c and on the mockup, 2027-01-01.
