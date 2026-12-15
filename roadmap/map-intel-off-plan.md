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
