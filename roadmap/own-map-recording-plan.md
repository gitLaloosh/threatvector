# Intel paused in a wormhole; your own map stops recording behind a shared map; the page opens on your last map

**Status: BUILT as 113, v2026.12.30.1** (branch `113-own-map-recording`). Written against main beff8b4 (v2026.12.16.2); reviewed and built on 73a8cc6 (v2026.12.29.5). No questions open.
Mockup, approved by the owner: `Claude outputs/own_map_recording_mockup.html`; scripts `roadmap/own-map-recording-mockup/` (`patch.py` is the prototype as text swaps on beff8b4).

**Built, and where it differs from section 4**
- Section 2a, settled at the build review and during the build.
- `whIntelSys` went with `whEntry`: `itMySys` asks `itInJ`. `itInJ` is also false once You became another character whose place isn't read yet, so the old one's wormhole doesn't pause the new one.
- `tvWhRecOwn` is `{v: 1, on}`, not a bare true/false (the page's own reader).
- The kill reader's status says "catching up" and never "behind" until it has read on after a wormhole.
- The missed line also names a map that refused you. Closing it doesn't forget the jump: EVE seeing the same jump later doesn't bring it back.
- A login finished after the page opened on a shared map connects that map (also when another character is selected).
- After the fresh review: what is greyed (Jumps, Distance, Paths to you) is set aside with Intel on too; the galaxy is drawn at full strength; kills being read as you enter a wormhole are read again afterwards; the missed line keeps each character's own count; an exit you press keeps its EXIT beside the route's tag.
- A tracked character's jump that EVE reported late (after a gap in its readings) is saved nowhere behind a shared map and says nothing: which hole it took isn't known (B4).
- An older page in another tab reads the lamp's new state as Clear, not Off.

## 1. What was asked
- [stated] 2026-12-14 "once connections are rolled or expire on the shared map, it requires cleanup on the local map as well and this just creates more work for a map that you're not even using."
- [stated] 2026-12-16 "we need to give the user the option of not having their local map record new systems while another map is in front (like a shared map)."
- [stated] 2026-12-16 "can't it track my movement without having to write the new system to the wormhole map?"
- [stated] 2026-12-16 "instead of refusing to show the map, just turn off the intel specific features while the user is IN j-space. any issue doing that?"
- [stated] 2026-12-14 "any harm in allowing a shared map to be the default someone loads? i've caught myself forgetting to switch to the shared map after logging in."

## 2. Decisions (the owner, 2026-12-16, multiple choice)
- **D1** Intel's alerts, Near You, jump counts and routes to you are off "Always in J-space (Recommended)", also when the way in is known.
- **D2** A jump the shared map can't take: "Not saved, say so (Recommended)". Your own map never records it.
- **D3** The switch "Record jumps on my own map too" starts "Off" (not the recommended On). For everyone, existing users too.
- **D4** "One for all (Recommended)": one switch in Wormholes settings › Map, this browser only.
- **D5** The page opens on the "Last map used (Recommended)" and connects when it loads.
- **D6** Mockup: "Yes, a quick one (Recommended)".
- **D7** New kills while in a wormhole: "Pause them (Recommended)".
- **D8** The lamp's word: "Wormhole (Recommended)", in the paused (dim) look.
- **D9** The mockup: "Looks right". Queue: "Yes, queue it (Recommended)".

This replaces 048's D14 (in a hole, jumps counted from the k-space system you came in through), 064's "where you came in isn't known" lines and 090's D6 (your jumps always go to your own map).

## 2a. Settled at the build review (2026-12-29, on main 73a8cc6; [stated] "sure" to E1 to E8)
137 landed after this plan: a destination sent through the chain, and the routes drawn on Intel's map.
- **E1** 137's drawn routes stay in a wormhole and get shorter as you jump, and the hover keeps the real way there ("2 holes, out at Tama, then 4 jumps by gate"). D1's "routes to you" means Paths to you and the hover's gate line to you: off.
- **E2** The hover's "6 jumps from <your way in>" (137's S12) goes: nothing is counted from the way in.
- **E3** Intel's route to Home hides in a wormhole and comes back in k-space.
- **E4** Kills read after a wormhole are history: listed, no alert.
- **E5** The note after a Threat Vector route sent from inside a wormhole, with Intel on, says new kills aren't read there (the route can't avoid a camp only kills would show).
- **E6** The missed line also says a drawn route can't go on: the wormhole you're in isn't on the map in front.
- **E7** With a route drawn, the map shows the route when you're in a wormhole, not the whole galaxy: when you enter, when you send one, and with ⤢. A press that keeps a route doesn't move the view.
- **E8** A character with Track off: a jump with a shared map in front is saved nowhere, the amber line says why (D2 and D3).
- **E9** [stated] 2026-12-29, during the build: "when i'm in a wormhole and my k-space exit is what is marked when i view the intel/galaxy map, have it say "exit" while that system is still in the wormhole chain on the map but dont make it look like i'm actually there." In a wormhole each k-space system your chain (the map in front) leads to gets 137's outlined EXIT tag, in the wormhole colour (amber when a hole on the way is EOL or probably gone), no pin, no YOU, no beacon; gone when it leaves the map.

## 3. Why the kill reader pauses (D7)
`itKills` keeps only kills within the Feed's kill range of your system, so with no system every kill would be read and thrown away. Pausing saves those requests, and the reader catches up in k-space. Not chosen: taking kills in range of the last k-space system you were in.

**Long lists:** this item adds no list. In a wormhole the Feed ignores a saved Distance, so it can hold more rows than in k-space; it keeps its own box and its own limits.

## 4. What to build
### A. Intel in a wormhole
1. `itMySys()` is null in J-space and nothing in Intel reads a wormhole map; `whEntry` goes.
2. `itInJ()`: the one question "is Intel paused?".
3. The map: `itMapNoYou()` loses its `if(it.on) return false`, so 110's whole-galaxy view also shows with Intel on, in a wormhole or with your system not known yet. `itNoSysWhy` gives the Local-log wording with Intel on.
4. Reports stay on the map and in the Feed. The legend drops "within your alert range" with no system of yours.
5. Greyed: Near You, Jumps, Distance and Paths to you, by `itOffNeed`; their panel says you're in a wormhole and that it comes back by itself. `itNearShown` is false; the saved pick stays.
6. The Feed: Distance is ignored, and Distance and Sort are disabled with a reason; the saved picks stay. Without this a saved Distance would empty the Feed.
7. One line under the status line: "You're in J…, a wormhole: alerts, Near You, jump counts and new kills are paused until you're back in k-space. Your channels are still read."
8. The lamp: a new state `jsp`, word "Wormhole"; the sentence "On, alerts paused: you're in a wormhole". `itMarkState` passes it to other tabs.
9. The profile's Intel tab: "Jumps counted from: nothing while you're in a wormhole". The Pilot tab's Location still names the wormhole when it comes from the Local log.
10. Kills (D7): `itKillPump` returns while paused; the status says "kills: paused in a wormhole"; a silent feed isn't called stopped, behind or down meanwhile, and the header's gauge drops Kills as with Intel off. Back in k-space: sequence.json once (never twice in a minute, 101), then on from where it stopped, at most the last 240, as history.
11. `itReportNear`: with no system there is no ring, so every report joins `it.near`; on the way back `itNearAll` filters by reach. `itAlert` can't fire (no distance). Coming back doesn't alert for reports read while paused.

### B. Recording
1. `tvWhRecOwn` (missing = off); `whRecOwn`, `whRecSet`; `shOwnOff()` = a shared map in front, not inside `shOnOwn`, switch off.
2. `whSeen`: with `shOwnOff()` it runs in place: last system, time, pilot, kind, the tab switch and Intel's own wormhole list as before; no system, connection or Home tidy-up. An untracked character's hole jump calls `shMiss`.
3. `shTrkJump`: your own map only when not `shOwnOff()`; the shared map as before, and your own jump's new system is shown. Not taken: `shMiss`.
4. `chLiveApply`'s lone system after a gap in EVE's readings: not added with `shOwnOff()`.
5. **The missed line** (`shMiss`): an amber message at the map's foot that stays until closed, a jump is saved, the switch is turned on or the map changes; passing messages show over it. It counts. Reasons, first that fits: refused; offline; you're a Viewer; no EVE login here for the character; Track off; not shown on this map. One jump seen by both the Local log and EVE counts once.
6. Nothing on your own map is removed. Back on your own map mid-chain, the next jump adds both its systems, not joined to Home.
7. Per tab: another Threat Vector tab with your own map in front still records there.

### C. Opening on the last map
1. `tvWhFront` {v: 1, id}, written by `shSwitch` ('' = your own map).
2. `shFrontOpen()` at the end of `whInit`, after `shLinkOpen`: an invite link in the address wins; else the saved map, if it's still in your list and this browser has a saved character.
3. It connects at load, whatever tab is in front.
4. **Cost and privacy:** every visit of someone who last used a shared map makes one `/auth` and one connection, and their shared characters show as online there while the page is open, also when they only came for a D-Scan. That's what the map's card already asks them to agree to. The server isn't changed.
5. A deleted map falls back to your own (`shForget`); a refused one stays in front with its reason.

## 5. UI rules it touches
- One switch (`.mys-sw`), one close button (`.x-close`, 44 px on a phone), the page's toast (`.wh-msg`) with an amber edge; colour tokens only; no new button style.
- Greyed but pressable (`aria-disabled`) as 110; the Feed's two selects are truly disabled with a title.
- No sideways scroll at 390 px. No timer added, no redraw without a compare.
- **The Intel example:** unchanged (its own sandbox, never in J-space). No conflict found.

## 6. Info text it touches
- `intel` [Jumps and your system], `whmap` [Kept], `whmap#shared` first line and [Your characters].

## 7. Reuse, don't add
| Mockup piece | The page's own |
|---|---|
| Whole-galaxy view, greyed controls, their panel | 110's `itMapNoYou`, `itOffNeed`, `itOffNeedHtml` |
| The paused line | `.it-sub` |
| The missed line | `.wh-msg` + `.x-close`; new: `.sh-miss` (amber edge, stays) because the toast fades in 6 s |
| The switch row | `.wh-lz`, `.mys-sw`, `.wh-note`, `data-wh-sw` |
| EXIT tags (E9), the route in view (E7) | 137's `itMapEnds` tags; `itMapFitView`'s fit, split out as `itMapFitTo` |
| New functions | `itMapExits`, `whRecOwn`, `whRecSet`, `shOwnOff`, `shMiss` and its three helpers, `shFrontOpen` |
| Removed | `whEntry`, `whIntelSys` |

## 8. Stored browser data
Two new keys, `tvWhRecOwn` and `tvWhFront`; no existing key changes. An older page ignores both and records on your own map again, so a revert is safe.

## 9. Checks
`intel_in_wormhole_check.py` (A), `own_map_recording_check.py` (B and C, the real map server), three pause cases in `intel_bad_connection_check.py`. Turned round on purpose: `wormhole_tab_check` (D14), `dashless_search_check`, `system_activity_check`, `intel_map_you_check`, `wormhole_route_send_check` (the hover), `shared_map_check` case 6 (the switch on).

**Carrying cost** (the plan had no such section): the pull request has the real figures. Later features: anything in Intel that counts from you works with no system of yours.

## 10. Size
The plan: about +1 KB served. Real figures in the pull request.

## 11. Hand test
In Command Prompt, in the clone's folder: `tools\handtest\handtest.cmd 113-own-map-recording` (it opens http://localhost:8000 in Chrome); to go back, `tools\handtest\handtest.cmd main`. Log in, with Use my game location, Set my destination in EVE and Track on for your character (your profile, Characters).
1. Wormholes tab: open a shared test map and put your character on it (the map's panel). Jump a hole: the shared map gets it. Switch to Your map (the map's name, top left): the jump isn't there. Switch back.
2. Before the jump, turn on Paths to you on Intel's map. Still in the wormhole, with Intel on, open the Intel tab: the whole galaxy at normal brightness (Paths to you greyed, back by itself in k-space), a line saying alerts are paused, Near You greyed (top right), the lamp says Wormhole. The k-space system you came in from says EXIT, with no pin on it.
3. Remove that system from the shared map (right-click it, Remove) and look at Intel again: EXIT is gone. Add it back with + Add, linked to the wormhole you're in.
4. In Routes, pin a k-space system past your exit, press its arrow and "(Threat Vector's route)". On Intel the map shows that route; the note says new kills aren't read.
5. Jump back to k-space: Near You, the counts and your pin return at once; "kills: catching up" ends within about a minute, with no burst of alerts.
6. On your profile's Characters tab turn Track off and jump a hole: an amber line at the foot of the shared map says Track is off (after a jump out to k-space the page shows Intel: go back to the Wormholes tab to see it). Close it with ×. Turn Track on again.
7. Wormholes settings (the gear), Map: turn on "Record jumps on my own map too" and jump: both maps have it. Turn it off again.
8. Reload the page: the shared map is in front. Switch to Your map and reload: yours is.

## Sources
Sources: none (no outside facts). Everything above is the page's own code, the owner's words or a run of the prototype.
