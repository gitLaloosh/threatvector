# Plan: the galaxy map with Intel off

**Status:** BUILT 2026-12-14 as v2026.12.15.2 (build queue 110, branch `110-map-intel-off`). Written by the research session against main f31ae94 (v2026.12.15.1); every question answered. **Mockup:** `Claude outputs/map_intel_off_mockup.html` (round 4; scripts and README in `roadmap/map-intel-off-mockup/`). `patch.py` is the prototype as text swaps on index.html at f31ae94.

## Built (build queue 110, 2026-12-14, v2026.12.15.2, on main f31ae94; where the build differs from the plan)

- **The build review** (section 5b) changed D5 (bridge zones work with Intel off too) and added D6 (stopped with rows in the Feed keeps today's layout).
- **The panel** of a greyed control is the filters' settings panel (`itMp`, `itMpOpen(k, back, need)`); the tag is `.it-gtag.gt`; greyed is `aria-disabled` in the page's disabled colour. Nothing of the mockup's `itoff-*` CSS was carried over.
- **The map's effective filters** are one function, `itMapEf()`: the saved stack (`itMapSt()`) without what's greyed. Nothing saved is changed by Intel being off.
- **`itMapYou()`** answers every "is this you" on the map (-1 with no system), so the stand-in the whole galaxy is laid out for (`IT_OFF_CENTER`) never reads as you.
- **Found and fixed while building**, none of it in the plan:
  - the settings didn't redraw after a press in them (a rule from when they were only a popover over a running card), so Choose folder showed no channels; with Intel off a press there redraws them now, with the focus and scroll kept;
  - the amber gear and the setup line could be 30 seconds late on a first visit (the redraw key didn't hold "the kept folder has been looked up");
  - Routes, Jump bridges and Shorthands were missing from the settings until Intel was set up, though the map uses the first two with Intel off: always there now;
  - Intel starting dropped EVE's answer from a moment ago and began from an older Local log line until the next reading: an answer under a minute old is kept (`itGlStart`);
  - with Near You remembered open, Intel starting put its panel over the middle of a map centred on you: a start view nobody has moved is worked out again beside it;
  - the page opened scrolled down about 40 px on a first visit (the setup line appearing above the map, and 047's rule that keeps the map in place): with Intel off and the page at its top it stays there;
  - a "Ready: the switch beside the gear turns Intel on." line at the top of the settings once they're done (one line, not in the mockup);
  - the settings shut when Intel starts, and an error from choosing the folder shows in them (they lie over the card's own notes).
- **The example's map picture** and everything only it used are gone (`itExMapPic`, `itExMeasure`, the still copies of 055, `itRpAside`, `itHoAside`, the sandbox's stack swap).
- **Check:** `tools/page_checks/intel_off_map_check.py` (7 cases at 1440 and 390 px, 14 mutants). The checks that set Intel up open the gear as a user does (`it_gear`, `it_folder` in `intel_check.py`).

## 1. The owner's decisions (2026-12-14)
- **Why:** [stated] "any downside to having the galazy map visible while intel is turned off? it just wouldn't show intel channel specific content (or kill feed). instead it could rely on SSO and ESI data." and [stated] "there are multiple filters and pieces of functionality that use ESI and SSO data like pilot location w/out relying on intel channels or kill feeds at all."
- **Intel-only filters greyed, as a call to action:** [stated] "greyed out would be a good call to action to turn intel on if that's what they're interested in seeing."
- **No system of yours** (not logged in, or no location permission): "Show it, no 'you' (Recommended)".
- **The Intel example:** "Live map replaces its map (Recommended)". Then, at the mockup review: [stated] "have a look at the example numbering because now that you've moved the map above the settings for initial intel set up, it appears disjointed." → four numbered notes in the example's own order, the map in an unnumbered line in its foot.
- **Tracked characters:** "Yes, mark them".
- **Where the setup steps go:** [stated] "i just dont know that anybody's going to understand that they NEED to do the steps below the map when landing on the page for the first time.", then [stated] "how about this.. intel setup steps are only in settings default. Intel's settings gets the amber treatment (if the user has not enabled a log folder for sharing and picked an intel channel) to draw attention to it. completing those steps enables the intel switch just like it does now for the initial steps." Round 3 of the mockup: [stated] "yeah, i think that looks good".
- **Amber for Allow reading too:** "Yes, amber then too (Recommended)" (the folder needs its OK again this visit, 025).
- **A line under the intro as well:** "Also a line under the intro" (gone once Intel is set up).

## 2. What users see (Intel off; the mockup shows each)
- **The Intel card:** the intro; then, while the gear is amber, an amber-edged line: "Set up Intel in [Intel's settings] (the gear): a chat logs folder and an intel channel." (or, when the folder needs its OK: "The browser needs your OK to read the chat logs folder this visit: Allow reading in [Intel's settings] (the gear)."), the link opening the settings; then **Map** with its context line and an **INTEL OFF** tag; then the example (while it shows). No setup steps and no "Log Chat to File" line on the card.
- **The map with your system** (from EVE, Use my game location on): as with Intel on, your pin, routes, light-year hover, right-click Set destination, the ESI filters (sov holder, jumps and kills past hour, region, sov hubs, activity, wormholes).
- **No system of yours:** the whole galaxy fitted to the box; no pin, "YOU" label, edge arrow, Center on me, region of yours (all region names grey), Map: within stepper, faded or faint systems. Context: "the whole galaxy · log in with EVE and turn on Use my game location to see where you are" (or what else is missing, `itNoSysWhy`).
- **Greyed but pressable:** Intel reports, Kills from Intel, Paths to you and Near You's rail button (needs Intel); with no system also Jumps from you and Distance (need your system). A press opens a small panel beside the button (on a phone across the map's foot) saying what the filter does and what it needs, with **Set up Intel**, **Turn Intel on**, **Move Intel here** (it runs in another tab) or **Open the EVE settings**; in a browser that can't run Intel the Chrome/Edge or Brave sentence and no button. The shared close button, Escape and a press outside close it; focus back on the button.
- **Tracked characters** (Intel on or off): a cyan diamond on their system and their name under it; offline ones at lower opacity; legend entry "your tracked characters".
- **The legend with Intel off:** no hostile/neutral/friendly rings, gang sizes, alert range, Near You fade or kills; with no system also no "you", route or faint entries.
- **Intel's settings (the gear):** open in every state. Until Intel is set up: "Pick the chat logs folder (1) and an intel channel (2); then the switch beside the gear turns Intel on.", boxes numbered 1–4, and "In EVE: Settings → Chat → **Log Chat to File** must be on." at the foot.
- **The gear:** amber while `itSetupDue()`, with a hover that says why. The switch stays greyed until a folder and a channel are picked (as before); its hover points at the gear.
- **The example:** no map picture; Near You and the Feed side by side (stacked under 900 px); four numbered notes (report, how far, inside your alert range, kills nearby), all markers inside the frame; foot: "With Intel on, these reports and kills are on the map too; hover one for its route to you. Your own reports replace this example as soon as the first one arrives."

## 5. The session's decisions
- **D1** Readings taken while only the Intel tab is open also go to the Wormholes chain (`whSeen`), as readings on the Wormholes tab do. (Only hole jumps add to the chain; k-space gate jumps never do. Entering J-space with the Intel tab in front switches to the Wormholes tab, as with Intel on.) **Confirmed by the owner 2026-12-14:** [stated] "oh. ok well that's the desired result. i might be using the galaxy map for something while navigating wormholes."
- **D2** Tracked characters in J-space aren't marked on the galaxy map (no place on it; the Wormholes tab's Local panel shows them).
- **D3** A saved Intel-only filter stays saved but doesn't apply while Intel is off.
- **D4** ESI filter data with Intel off refreshes on draws, filter changes and the tab coming into view, not on a timer.
- **D5** Jump bridges: zones only while Intel runs. **Changed at the build review**, below.

## 5b. The build review (2026-12-14, against main f31ae94; the owner's answers)
- **D2** confirmed: "Yes, leave them off (Recommended)". **D3** and **D4** confirmed (both ticked).
- **D5 changed:** "Yes, with Intel off too (Recommended)": `itSovWanted` also while the live map shows with "Use jump bridges on the map" on, so the zones, the counts and the routes are the same with Intel off.
- **D6 Stopped with rows still in the Feed** (the plan didn't cover it): "Keep today's layout (Recommended)": the "Stopped" layout with Near You and the report filters working, plus the INTEL OFF tag; the Intel-off card and the greyed controls only when the Feed is empty.
- **Gaps found by trying the mockup, fixed in the build:** the stand-in (Jita) read as you (the hover, the menu, routes, the route to Home, Only-filter matches); the amber alert-range glow with Intel off; Intel running in another tab (the panel offers Move Intel here); logged in but no system known (the line and the panel say that, not "log in"); the system names never loaded with Intel off; opening a filter panel changed the saved `nearShown`; EVE's last answer counted in other tabs.

## 6. Not in this item
- Tracked characters' ships on the map; any new ESI route or permission; a pick-a-system "you" for players without a login (the owner chose no "you").

## 9. Requests, stored data, DLA
- **Requests:** no new route. The location reader may read while the Intel tab is open with Intel off, at the same pace and budget as for the Wormholes tab (`/location/`, Expires, the shared char-location group). Names (`itLoadNames`) are asked once and kept in the browser, as before; now when the map first shows.
- **Stored data:** none new. Location answers stay in memory (DLA 9.5).
- **DLA 2.5 / 2.3(c):** only the player's own characters, with the permissions they gave; no extra polling while no tab is visible.

## 12. Sources
Sources: none (no outside facts). Everything here is the page's own code at f31ae94 (named by function) and the owner's words. ESI's location route, its cache and the shared rate group are unchanged and already sourced in `sso-phase2-plan.md` and 105's plan.

---

# Appendix: the plan as it was before the build (kept whole, 2026-12-16)

The sections above say what was built. These are the sections the repo's copy left out when 110 was delivered, as the research session wrote them against main f31ae94, with section 2's fuller wording. Where they differ from "Built" and section 5b, those win.

## 2. What users see, the fuller wording
- **The map with your system** (from EVE, Use my game location on). Context: "around you, N jumps · hover a system for its route to you; right-click to send a destination to EVE".
- **Greyed but pressable.** Hover: "<name>: needs Intel, which reads your intel channels (press for how)" / "…needs your system, from your EVE login (press for how)". The panel's buttons:
  - **Set up Intel** (not set up: opens Intel's settings, focus on its first control);
  - **Turn Intel on** (set up, off: does what the switch does);
  - **Open the EVE settings** (no system: `openProfile('eve')`);
  - in a browser that can't run Intel: the Chrome/Edge or Brave sentence, no button.
- **The gear:** amber (border and icon, on a light amber fill) while `itSetupDue()` (4.4), with the hover "Intel settings: set up Intel here (a chat logs folder and an intel channel)" or "Intel settings: the browser needs your OK to read the chat logs folder this visit". The switch's hover points at the gear: "Set up Intel in its settings (the gear): choose the Chatlogs folder (1), then tick an intel channel (2), to turn Intel on" / "Tick an intel channel in Intel's settings (the gear, 2) to turn Intel on".

## 3. What the code did before (f31ae94; find by name)
- One reader for all tabs (`chTrk`, 105). `chTrkWant` reads the selected character's location while Use my game location is on and either Intel runs here (`ssoOnHere()` → `itGlWho()`) or `whLocOn() && chTrkSeen('wh')` (a visible tab has the Wormholes tab in front; `chTrkPresence` posts `wh` to the others).
- A reading for the selected character goes to `whSeen` and `itGl.sys` only when `chLiveGlHere()`: `ssoOnHere() ? itGlWho() : whLocOn() && chTrkWhTab()`.
- `itGlSys()` returns `it.on && itGl.sys && itGlWho()`; `itMySys()` = Wormholes entry, else `itGlSys()`, else `itLogSys()`.
- `itRender`: the setup body (`setup = !itReady() || (!it.on && !it.feed.length)`) is the intro, `itNoFsHtml()`, `itSettingsHtml(true)`, `itExampleHtml()` and the Log Chat to File line; the gear's popover is built only when `!setup`.
- `itMapRefresh` lays out around `itMySys()` and shows `itNoSysText()` without one; `itMapStartView`, `itMapBfs`, `itMapDraw` (the pin block, `itMapYouArrow`), `itMapLabels` ("YOU · …"), region names (your region white in the draw's region pass and in Region pick's `mine`).
- The ESI filters' data (`itMapLvWant` / `itMapLvAsk`) is asked after a draw and on a filter change, on ESI's Expires; not gated on Intel (only `itSovWanted`'s jump-bridge part is).
- The example (017/052/055): `itExampleHtml`, `itExMarksHtml` (5), `itExNotesHtml` (`IT_EX_NOTES`, 5), `itExPlace`, the map picture (`itExMapPic` and its sandboxed draw).

## 4. Changes
1. **Location with Intel off.** `itGlSys()` drops `it.on`. `chTrkWant`'s `gl` and `chLiveGlHere()` also count "this tab is visible with the Intel tab in front" (a `chTrkMapTab()` beside `chTrkWhTab()`, posted in `chTrkPresence` as `map` and read in `chTrkPeer` like `wh`), with `whLocOn()` (Use my game location on, the login is You). Readings then reach `whSeen` too, as from the Wormholes tab (D1). No new timer; the reader's pace, budget and backoff are unchanged.
2. **The card.** The setup body becomes: intro, `itNoFsHtml()`, `itSetupCardHtml()` (2), the live map column (`itOffMapHtml`: the running layout's map column with `#itMapSlot` and the Near You column, plus the INTEL OFF tag), `itExampleHtml()`. The running layout is unchanged.
3. **No system of yours.** `itMapNoYou()` = `!it.on && !itMySys()`. Then: `itMapRefresh` lays out around a stand-in (`IT_OFF_CENTER`, a gated system; nothing is drawn for it); `itMapStartView` fits the whole galaxy (`itMapAllView`, the free part of the box); `itMapBfs` leaves every `D` at 0 (nothing faded); no pin, "YOU" label, edge arrow, Center on me, region of yours, Map: within. With Intel on and no system, today's `itNoSysText()` stays.
4. **Setup in Intel's settings.** `itSetupDue()` = `it.supported && !it.on && !it.other && (!itReady() || (it.dir && it.perm === 'prompt'))`. The gear gets a state class and `itGearTitle()`; the popover opens in every state (drop `&& !setup`), numbered (`itSettingsHtml(!itReady())`) with `itSetupLineHtml()` at its top and the Log Chat to File line at its foot until set up. `itSwTitle()`'s two "below" lines point at the gear. Box 1's Allow reading is unchanged (it's in the settings, as today's step 1).
5. **Greyed controls.** `itOffNeed(k)` ('intel' / 'loc' / ''); `itMapFbarMark` and `itNearBtnPaint` paint the state (`aria-disabled`, the hover); `itMapFilterSet` and the Near You button's handler open the panel instead of toggling. **A saved filter that needs Intel** (Intel reports, Kills from Intel, Paths to you in the stack) doesn't apply while greyed and applies again when Intel turns on; the stack isn't changed (D3).
6. **The panel:** one per map, inside `itm.box`, placed beside the pressed button (filter column: to its right; rail: to its left; phone: across the map's foot), the shared `x-close`, Escape and a press outside; focus to its button, back to the pressed control on close. Reuse the filter column's settings panel (`itMp`, `itMpOpen`, its placement, close and Escape handling) with a "needs" kind, rather than a new panel (section 7b); the mockup's `.itoff-need` is a prototype.
7. **Tracked characters:** `itMapTrkList()` (`shTrack()`, `chLiveOf`, `chOnline`; not the selected character; skipped if their system isn't on the map, J-space included, D2) and a draw after the systems: diamond in `--cyan` with a dark outline, the name under it through the map's label placer (`itMapLabels`' `put`, after YOU and reports, before system names; the mockup draws them with no placer and they overlap at a far zoom). Legend entry. A redraw only when a tracked character's system or online state changes (the reader's existing change test in `chLive` decides; LESSON #120).
8. **The legend** (`itMapLegend`): with Intel off, leave out the Intel-only entries (2); add the tracked entry. Build it from the flags, not by removing nodes from the HTML (the mockup's `itOffLeg` is a shortcut).
9. **The example:** drop the map picture and its code (`itExMapPic`, the sandboxed draw, `.itx-map` CSS, 055's picture sizing), Near You and Feed side by side; `IT_EX_NOTES` loses the map entry; `itExMarksHtml` 4; `itExPlace` renumbered (3 = alert row, 4 = kill badge); the foot line (2).
10. **Map context and tag:** `itMapCtx()` gets the two Intel-off lines (2). The INTEL OFF tag is the page's one tag in its existing grey variant (`.it-gtag.gt`).
11. **ESI filters with Intel off:** unchanged asking rule (after a draw, on a filter change, on Expires); also once when the Intel tab comes into view (`switchTab`/visibility), so data isn't left from an earlier visit. No timer of their own (D4).
12. **The profile's EVE tab and Pilot tab:** `sideWhereHtml`'s "From EVE while Intel runs" → "From EVE while the Intel or Wormholes tab is open, or Intel runs"; the EVE tab's location line (`k === 'loc'`) shows "Game: <system> · checked hh:mm:ss" when `itGl.sys` is set with Intel off too (the Local-log comparison stays for Intel on), and its fallback "From your EVE login, while Intel runs" → "From your EVE login, while the Intel or Wormholes tab is open, or Intel runs".

## 7. UI rules it touches
- **One tag / switch / close button:** the INTEL OFF tag is `.it-gtag`; no new switch; the panel uses the shared `x-close`. The gear is the existing `button.it-gear` with a state (amber border, icon and fill from `--amber`), not a new button kind.
- **Greyed controls:** the page's disabled look keeps `--text-faint` (`check_ui_rules`: "disabled controls keep --text-faint"); these stay pressable (`aria-disabled`, focusable, hover), since the press says what's missing. The mockup's opacity + greyscale is a stand-in: the build uses the rule's colour.
- **Amber:** `.it-why` (amber left edge, already used for "pay attention" lines) for both setup lines.
- **No button inside a button:** the line's link is `button.sa-link` inside a div.
- **Phone:** 44 px targets (the panel's buttons, the gear already 44 px); the panel across the map's foot; no sideways scroll at 390 px (checked in the mockup at 390 for all 64 states).
- **Drawing cost (LESSON #120):** no timers; the map draws on change only; tracked marks redraw only when their system or online state changes; the panel is DOM, no canvas redraw.
- **Colour tokens only:** `--amber`, `--cyan`, `--text-faint`, `--line`, `--panel`.
- **Subtext:** context lines one line; the rest in the panel or ⓘ (`check_subtext`).
- **Page size:** removing the example's map picture code should offset the new code; report the gzipped size.
- **The Intel example (017):** its markers and notes change (5 → 4, the map note moves to the foot), shown in the mockup; `intel_example_check` updated in the same pull request.

## 7b. Reuse, don't add
The mockup changed four times (rounds 1–4); every piece it added, checked against f31ae94:

| Mockup piece | Use instead | New on purpose? |
|---|---|---|
| `.itoff-need` panel, `itOffShow` / `itOffPlaceIt` / `itOffClose` | `itMp` / `itMpOpen` (the filter column's settings panel: placement beside the column, shared close, Escape, outside press) with a "needs" kind | no |
| `.itoff-dim` (opacity + greyscale) | the page's disabled look (`--text-faint`, the rule `check_ui_rules` holds), with `aria-disabled` so it stays pressable | no |
| `.itoff-tag` | `.it-gtag.gt` (the grey tag) | no |
| `.it-pop .it-why`, the card's setup line | `.it-why` (amber left edge) as is | no |
| the line's link | `button.sa-link` | no |
| `mys-primary` buttons in the panel | as is | no |
| `itMapAllView` | `itMapZoom`'s all-the-way-out (`k <= itm.kMin` → the whole galaxy), called for the start view | no |
| `itOffLeg` (removes legend nodes from HTML) | build `itMapLegend`'s string from flags | no |
| `.itoff-ex` (example Near You + Feed side by side) | look for the running card's own column layout first; new only if none fits | maybe |
| `button.it-gear.itoff-due` | a state on `button.it-gear` | yes: no amber state exists for the gear; colours from `--amber` |
| `.itoff-trkl` (legend diamond) and `itMapTrkDraw` | — | yes: no diamond mark exists on the map or in its legend |
| `itOffNeed`, `itSetupDue`, `itGearTitle`, `itSetupLineHtml` / `itSetupCardHtml` (one function with a place argument), `itMapNoYou`, `itMapTrkList`, `chTrkMapTab` | — | yes: new jobs |
| `IT_OFF_CENTER`, `itOffMapHtml` | the running layout's map column markup, shared by both bodies (one builder) | builder: no; constant: yes |

## 8. Info text it touches
- `intel`, first open paragraph: "**{card:itmap}:** EVE's 2D map around you; hover one, or a row, for its route; right-click a system to set your destination in EVE." → "**{card:itmap}:** EVE's 2D map around you, Intel on or off; hover one, or a row, for its route; right-click a system to set your destination in EVE." (+4 words). `intel` is at its cap (776; 773 counted by `check_subtext` on f31ae94): trim "[Alerts] … (15 minutes unless you change it) …" → "(15 minutes by default)" and, if still over, the build finds one more word in the folded part.
- `intel` "[Jumps and your system]": "Your system comes from your character's Local log, or from EVE with Use my game location on (whichever is newer)." stays true; add nothing.
- `intel#game`: "every few seconds while Intel runs" → "every few seconds while Intel runs or the Intel or Wormholes tab is open" (fits: 146 of 210).
- The Sov hubs note (`it-mp-note`): "while the map updates (Intel on)" → "while the map updates".
- `IT_EX_NOTES`: the map note removed (section 4.9); the foot line as in section 2.
- The profile's two location lines (section 4.12) and `itSwTitle()`'s two lines (section 2).
- `side#eve` "[Tabs and what's kept]" ("…and the selected one while Intel runs") stays true (it describes tabs in the background).
- Search `CARD_INFO`, `IT_EX_NOTES` and CLAUDE.md's Intel and map notes again for "below", "setup", "while Intel" against the diff.

## 10. Checks
- New `intel_off_map_check.py` (from the mockup's `snap.py`), 1440 and 390 px: the live map on the card with Intel off; no setup steps on the card; the gear amber exactly while `itSetupDue()` (not set up; set up with the folder at `prompt`; not in a browser without the picker; not with Intel on or in another tab); the line under the intro with it; its link opens the settings numbered with both lines; greyed sets (4 with a system, 6 without); each greyed press opens its panel with the right button, Escape and a press outside close it, focus returns; no pin, "YOU", arrow, Center on me, Map: within, your-region white or fade without a system; the whole galaxy in view; tracked marks and the legend entry; the example's 4 markers on their targets and its foot line; no sideways scroll; no page errors.
- **Mutants:** `itGlSys` keeping `it.on`; the setup steps left on the card; the gear amber with Intel on; a greyed filter that toggles; a saved Intel-only filter applying with Intel off; the pin drawn with no system; region white with no system; tracked marks redrawn on every reader tick with no change; the example's marker 3 still on a map.
- **Update:** `intel_example_check.py` (4 markers, no map picture), `intel_check.py` and `intel_folder_check.py` (setup steps now in the gear's popover; Allow reading there), `intel_map_check.py` / `intel_map_you_check.py` / `intel_map_look_check.py` (Intel off cases), `live_map_filters_check.py` (filters with Intel off), `profile_check.py` (the two location lines), `characters_check.py` / `characters_track_check.py` (the reader) for the new `map` presence.
- `check_ui_rules`, `check_subtext`, `check_html_sinks`, `csp_hash --write`/`--check`, `check_pii` (names list copied in), `run_checks.py` and `--served`, the page size.

## 11. Hand test (owner)
The build session gives the full commands in its reply, with these steps:
1. A fresh profile (or cleared site data), not logged in: the Intel tab shows the amber line and gear, the whole galaxy, no pin; press Intel reports (Set up Intel opens the settings, numbered), Jumps from you (Open the EVE settings).
2. Pick the folder and a channel in the settings: the gear and the line lose their amber, the switch can be pressed, the map moves nothing.
3. Log in with EVE, Use my game location on, Intel still off: your pin appears; jump in game: the pin follows within a few seconds; the Wormholes tab records a hole jump made while only the Intel tab was open (D1).
4. Turn Intel on: the greyed buttons come back, the INTEL OFF tag and the setup line are gone, Near You and the Feed as today.
5. Reload with Chrome's "Allow this time": the gear and the line are amber with the Allow reading wording; Allow reading in the settings clears them.
6. With a tracked second character online: its diamond and name on the map, Intel on and off.
7. A phone width: the panel across the map's foot, nothing scrolls sideways.
