# Plan: favorite systems on both maps, a right-click in Intel's search list, and system names that go to their map

**Status: BUILT 2026-12-30 (build queue 139, v2026.12.30.4).** Written 2026-12-29 by a research session; this copy keeps what was asked, the rules and the answers, and says
how it was built. Mockup, approved by the owner ([stated] 2026-12-29 "good to go"): `Claude outputs/favorites_mockup.html`, scripts `roadmap/favorites-mockup/`.

## 0. As built: what differs from the plan
Settled with the owner at the build review ([stated] 2026-12-30 "yes. if no issues arise, merge and deploy when you're done."):
- **Sending from a tab with no map.** The plan's menus would have sent from a dossier, where the note about it is hidden and nobody reads where you are. The note now shows at the
  foot of the window. The owner asked: "should we disable the option if the necessary info isn't available to plan the route from the user's location?" So the send items are off
  until where you are is known: Intel's Local log, or an EVE reading under a minute old (`itHereWhy`). While the menu is open the page's one reader asks EVE ("Checking where you
  are…"), then the items turn on, or stay off and say why. The same for a Favorites row's shared menu.
- **"Show on the map"** and every other jump to Intel turns Paths to you off (it covers the map), scrolls the map into view and, on a phone, shuts Near You.
- **"Set as Home on Intel's map"** everywhere outside Intel's own menu: the Wormholes map has a Home status of its own.
- **`ctxMenuOpen` holds send items and a list together** (`o.way` with `items`), which 137's version couldn't.

Added by the owner during the build: **a connection's menu on the right.** [stated] 2026-12-30 "any chance you can have this connection menu show up aligned right so you can see
more of the map and the warnings hidden behind it?" It opens against the map's right edge under the toolbar, at the left when the connection's own gauge would be under it
(`whLnSide`); a phone is unchanged.

Found while building:
- On Wormholes the star shows on an empty map while the panel buttons hide; the column itself no longer hides.
- On a phone with no known system, or no way to a system, Intel's tooltip still has Home and Favorites (`itRpKeepHtml`).
- The list is a group, not a dialog: it has no close button, like the other lists you pick from.
- R1 to R4's cases are in `favorites_check.py` (its search part), not `route_planner_check.py`: one page is set up once.
- A note being typed is kept by a press anywhere else too; only Esc drops it.
- A full storage is said (INTEL-12), and the list works until the page is closed.
- A connection's menu goes over an open panel when its gauge would be under it on both sides (a narrow window). A map under about 680 px wide has no
  clear side for a gauge in its middle.
- The fresh review found the last three, a kill row's system that wasn't a button under 900 px (N1), and Esc doing nothing after a pick in a row's menu (F4).
- The mockup's scripts were run again on this main: 84 checks, 0 failed.

## 1. What was asked
[stated] 2026-12-29: "plan a "favorites" button that can be applied to systems (k-space and j-space) so it'll be an option on both maps. opening the list will give you the option
to click on it which focuses on it on intel if it's k-space or on wormholes tab if it's j-space (and is present on the map). if the j-space system is not on the map, have it be
dimmed out but still present on the list. also add the ability to right click a system from the system search list on the intel map. i should be able to right click one of the
suggestions and take action like it's a system ON the map."

## 2. Favorites
- **F1** "Add to Favorites" / "Remove from Favorites" in Intel's map menu (after Home's items) and the Wormholes system menu (after Routes from here); on a phone Intel's tooltip buttons.
- **F2** One list on both maps; Thera and the Drifter systems with J-space (`whIsJ`).
- **F3** The button: Intel, right of the search box, hidden with it on Paths to you; Wormholes, first in the left column, on an empty map too.
- **F4** The list opens over the map beside its button and leaves System, Routes and Near You alone. A pick, Esc, a press outside or the button shuts it.
- **F5** K-space then J-space, each A to Z: k-space with security colour, region, jumps; J-space with class and its tag. The note under it (at most 40 letters), a pencil and a
  star. The star crosses the row out until the list shuts, so a slip is one press to undo.
- **F6** A press: k-space, Intel as a search pick does (`itRpPick`); J-space on the map in front, Wormholes, in focus and centred, no panel opened; J-space not on it, dimmed, nothing.
- **F7** "On the map" means the map in front.
- **F8** Kept in this browser only: `tvFavs`, `{v: 1, list: [{id, n}]}`. Never sent, shared or exported. At most 200.
- **F9** An empty list says how to add one.
- **F10** A right-click on a row opens the system's menu. [stated] 2026-12-29 "right click should allow me to send route". The route is the one the tab in front would send: on
  Intel a k-space system gets the map's own menu; else 137's rule through your chain. Esc shuts only the menu.

## 3. Right-click in Intel's search list
- **R1** The map's own menu for that system; the map doesn't move. **R2** Esc goes back to the box with the suggestions open. **R3** Shift+F10 or the Menu key on the highlighted
  one. **R4** A phone: press and hold (LESSON #167). **R5** Only the main button picks, in every list `sysComboBind` drives.

## 3b. System names in the dossiers
[stated] 2026-12-30: "currently, left clicking on a system name opens that system in the system analyzer. i think we need to change this to be a right click menu w/ the option to
open it there. instead, let's have left click focus on that system in the k-space map if it's not a j-space system and the wormholes map if it's a j-space system (that is ON the
map that's in front currently). if a j-space system is NOT on your current map, it's not left clickable but is right clickable." This replaces 112's D20.
- **N1** The Group and Pilot dossiers' usual systems, fight rows and kill rows; the shared killmail's line; the Fleet tab's head and its kill picker's heading.
- **N2** A left click is F6's jump, by the same function (`sysShow`). **N3** No left click for a system it can't show: `aria-disabled`, no underline, the title says why; in a fight
  row the press opens the fight. **N4** A right-click, hold or menu key opens the menu, on or off the map. **N5** Such a name still takes the keyboard's focus.
- **N6** Names already drawn follow the map in place (`sysGoSync`), with no redraw. **N7** A phone: a tap does N2; a fight row's name isn't pressable there.
- **N8** Every button that says it opens the System Analyzer is unchanged. **N9** Near You's and the Feed's name menu gains "Show on the map"; their left click still filters.

## 4. Answers
[stated] 2026-12-29 "1. yes, 2. yes, 3. yes": a mockup first, a star for the icon, an optional note. [stated] 2026-12-30 "your recommendations are fine for all of those
questions.": N4's full menu, N9, N1's three plain names, no mockup for 3b.

## 5. Left out
Marks on the maps for favorites, reordering by hand, adding by typing a name.

## Sources
Sources: none (no outside facts).
