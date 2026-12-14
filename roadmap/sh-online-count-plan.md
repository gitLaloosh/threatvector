# A shared map's "who's on" counts pilots EVE says are online: "3 online, 6 offline" (plan)

Status: **BUILT 2026-12-14, build queue 108, v2026.12.14.2** (branch `108-sh-online`; see "Built" at the end). Planned by the research session against main 6d8dfeb (v2026.12.14.1). Page only: no server change, nothing stored. Mockup `Claude outputs/sh_online_mockup.html` (scripts: `roadmap/sh-online-mockup/`). Backlog: "Shared maps: who's on counts only online pilots".

## 1. Why
[stated] 2026-12-14: "plan a fix that only shows the actual number of pilots that are online in the pill for the shared map's "On now". right now it shows everyone regardless." (with screenshots: the pill read "9 on" while the map's system tags showed 3 pilots, and the panel's On now listed every character being shared on the map.)

Found on main 6d8dfeb:
- The pill (`shTopHtml` ~40117), the Maps list's "N on now" (`shMapsHtml` ~40154) and the panel's On now (`shLiveHtml` ~40185) all count `m.who`: the server's one entry per character shown by an open socket (`server/core/room.mjs` `who()`, 107's H1). That is "sharing on this map from an open page", not "online in EVE".
- EVE's online state is already on the page: each pilot in `m.here` (the server's `here()`, 092) carries `on` (true, false, or missing = unknown), and the system tags count `here` pilots with `on === true` under the default "Show logged-off pilots" off (092 D5). The panel's [Your characters] paragraph already says "Only pilots EVE says are online show".

## 2. Decisions (the owner, 2026-12-14)
| # | Decision | His words |
|---|---|---|
| D1 | The pill shows both counts | "how about a compromise, show N online, N offline." (instead of online only, or following "Show logged-off pilots") |
| D2 | Status unknown counts as offline; the panel says which are unknown | "Count as offline (Recommended)" |
| D3 | Full words on a desktop, short on a phone: "3 online, 6 offline" / "3 on · 6 off" | "Full on desktop, short on phone (Recommended)" |
| D4 | A zero offline is left out ("3 online"); a zero online is kept ("0 online, 9 offline") | "Drop a zero offline only (Recommended)" |
| D5 | Pill faces: online ones first, then offline ones dimmed | "Online first, offline dimmed (Recommended)" |
| D6 | The panel: two rows, Online and Offline, each with faces and names; the unknown ones named under Offline | "Two rows: Online, Offline (Recommended)" |
| D7 | The Maps list's row: the same split | "Same split (Recommended)" |
| D8 | A quick mockup at 1440 and 390 | "Quick one at 1440 and 390 (Recommended)" |
| D9 | (build review, 2026-12-14) The unknown line's reason also names a logged-off pilot whose location isn't shared: with 107 G7's switch off (every map's default) a logged-off pilot sends no `here` at all, so the old wording ("not tracked, or EVE hasn't answered lately") was wrong for the most common case | "your recommendation is fine" (option 1 of 3) |

## 3. The rule
- **Online** = a `who` entry whose id has a `here` entry with `on === true`.
- **Offline** = every other `who` entry: logged off (`here` with `on === false`), or unknown (a `here` entry without `on`, or no `here` entry at all: not tracked, logged-off places not shared (107 G7), or an online answer gone stale, `SH_ON_FRESH_MS`).
- Only `who` is counted (characters on the map from an open page); a member in EVE without the page open is in neither number, as today.
- Unchanged: Offline (not connected) and Viewer show "Offline, read-only" / "Viewer, read-only" as today; `who` and `here` themselves, the system tags, "Show logged-off pilots", the server.
- It updates when `who` or `here` arrives (both already call `shPaint`; `here` is flushed by the server about every 5 s, the online state read every 60 s by delivery 3's reader).

## 4. The change (prototype: `patch.py` in the mockup folder, applies to 6d8dfeb; the build re-finds each place on its own main)
- `shOnSplit(m)` → `{on, off, all}`: the rule above; `off` entries carry `off: true` and `unk` (not known to be logged off); `all` = online first, then offline, each in `who`'s id order.
- `shOnText(s, short)`: "3 online, 6 offline" / "3 on · 6 off"; offline left out when 0 (D4).
- `shOnPillHtml(m, live, s)`: the pill's words: the offline / Viewer words escaped as today, else both forms in `mys-use-long` / `mys-use-short` spans (the page's own long/short label pair, 599 px).
- `shTopHtml`: faces from `s.all` (3, then +N), words from `shOnPillHtml`.
- `shAvsHtml`: an entry with `off` gets `sh-avoff`; CSS: `.sh-av.sh-avoff` joins 092's dim rule (`.sh-pr.sh-dim .sh-av, .sh-pr.sh-dim .sh-pn{opacity:.55;}`), no new rule.
- `shMapsHtml`: a live map's row: `Shared. Admin. 3 online, 6 offline`, faces from `s.all`.
- `shLiveHtml`: On now becomes `shOnSecHtml(s)`: `shOnRowHtml('Online', s.on)` and `shOnRowHtml('Offline', s.off)` (an empty row is left out), then `shOnUnkHtml`: a `wh-note` "Status unknown: Mk Foxtrot, Mk Golf and 2 more (not tracked, logged off with the location kept private, or EVE hasn't answered lately)" (D9). Names through `shNames` as today.
- The heading "On now" goes (the two row headings replace it).
- check_html_sinks: 0 new (named builders); check_ui_rules 0; check_subtext 0 (on the prototype).
- Page size: source +465 bytes gzipped on the prototype (1,193,825 → 1,194,290); served about the same (772,233 at 6d8dfeb, ceiling 800,000).

## 5. UI rules it touches
- **One tag / standing icon / chevron / close button:** not touched (the pill is the same button; no new control).
- **Subtext:** the unknown line is a `wh-note` of one sentence under the rows; the ⓘ panels unchanged (check_subtext 0).
- **Phone:** the pill stays 44 px tall at 390 px; short words keep it to 159 px wide (mockup: 32–191 px, no sideways scroll at 390 in any scene).
- **Colour tokens only:** the dim is 092's opacity, no colour.
- **Drawing cost:** no timer; redrawn only when `who` or `here` change, as today (`shPaintTop` compares its HTML before writing).
- **Intel example:** not touched.

## 6. Info text it touches
None. `whmap#shared`'s [Your characters] already says only pilots EVE says are online show; [Shared maps] says "who's on opens its panel", still true. `whmap#shared` is at its cap (107), so nothing is added.

## 7. Reuse, don't add
| Mockup piece | The page's own | New on purpose |
|---|---|---|
| Long/short pill words | `mys-use-long` / `mys-use-short` (599 px) | — |
| Dimmed portrait | 092's `.sh-pr.sh-dim .sh-av` opacity rule (selector added) | `sh-avoff` class name, on a portrait outside a pilot row |
| Row headings, rows | `sh-h`, `sh-on`, `shFacesHtml`, `shNames` | — |
| Unknown line | `wh-note` | — |
| The split | — | `shOnSplit`, `shOnText`, `shOnPillHtml`, `shOnRowHtml`, `shOnSecHtml`, `shOnUnkHtml` (no function joins `who` with `here` today; the build may fold the small ones together) |

## 8. Stored data, server, DLA
- Stored data: none. Server: none (the page already gets `on` in `here`).
- DLA: nothing new is shown to anyone. Members already see these pilots' online state on the system tags and in the hover cards.

## 9. Checks (each new case with a mutant that must fail it)
In `tools/page_checks/shared_map_check.py` (or `characters_share_check.py`, whichever holds the who/here stand-ins on main), with made-up "Mk …" characters:
1. 9 shown, 3 online, 2 logged off with places, 1 with a place and no `on`, 3 with no place: the pill reads "3 online, 6 offline" at 1440 and "3 on · 6 off" at 390; only one of the two spans visible at each width. Mutant: count `m.who` (today's).
2. Faces: three online first, "+6"; with nobody online, the first three have `sh-avoff`. Mutants: faces from `m.who` unsorted; no `sh-avoff`.
3. Zeros: 3 online, 0 offline → "3 online"; 0 online, 4 offline → "0 online, 4 offline". Mutant: drop the zero online too.
4. Unknown counts as offline: a `here` entry without `on` and a `who` with no `here` are offline and named in the unknown line; a `here` with `on: false` is offline and not named there. Mutant: unknown counted as online.
5. The panel: Online and Offline rows; no Online row when nobody is online; no Offline row when everyone is.
6. The Maps list's row of the map in front: "3 online, 6 offline".
7. Not connected / Viewer: the pill words unchanged ("Offline, read-only", "Viewer, read-only").
8. A `here` message changing one pilot to `on: true` repaints the pill ("4 online, 5 offline") with no other message.
- **Existing case to update:** shared_map_check case 8 (~line 306) expects `'1 on'` in the map's top line; its stand-in pilot's online state decides the new words ("1 online" or "0 online, 1 offline").
- The usual chain: `run_checks.py`, `check_ui_rules`, `check_subtext`, `check_html_sinks` (baseline unchanged), the page-size line.

## 10. Hand test (the owner)
Needs: two saved characters tracked, both shared on a shared map, one logged into EVE and one not.
1. In Command Prompt, in your clone's folder:
   ```
   git fetch origin
   tools\handtest\handtest.cmd 108-sh-online
   ```
   (PowerShell: `.\tools\handtest\handtest.cmd 108-sh-online`.) It starts the page on http://localhost:8000 and opens Chrome.
2. Wormholes tab, open the shared map. Pass: the pill reads "1 online, 1 offline", the online character's face first, the other dimmed.
3. Press the pill. Pass: an Online row with the logged-in character, an Offline row with the other.
4. Open Maps (the map's name). Pass: the shared map's row says "1 online, 1 offline".
5. F12 → the device button (Toggle device toolbar) → Dimensions: Responsive, width 390. Pass: the pill reads "1 on · 1 off", no sideways scroll. Close DevTools.
6. Log the second character into EVE and wait about a minute. Pass: "2 online" (no offline part).
7. Profile › Characters: switch Track off for one character. Pass within a minute: it moves to Offline, and the panel's "Status unknown" line names it. Switch Track back on.
8. When you're done:
   ```
   tools\handtest\handtest.cmd main
   ```

## Sources
Sources: none (no outside facts). Everything here is the project's own code (index.html and server/core/room.mjs at 6d8dfeb) and the owner's decisions.

## Built (build queue 108, v2026.12.14.2, 2026-12-14)
- As planned, on main 6d8dfeb (unchanged since the plan): `patch.py` applied to `index.html` with D9's wording; the six functions kept apart (none folded: each is one job, and the checks' mutants name them).
- The review found D9: a logged-off pilot whose map has 107 G7's switch off (the default) sends no `here`, so the unknown line names it; its reason now says so.
- Checks: `shared_map_check.py` `on_cases` (`--on-only`), the plan's cases 1-8, with 8 mutants (the pill counting `who`, faces in `who`'s order, no dim, a zero online dropped, unknown counted as online, the Maps list counting `who`, no unknown line, no long/short forms); its case 8 now expects "0 online, 1 offline" (the map's creator has no `here` after Not now). The made-up characters' initials (MA..MI) tell the faces apart, since the checks serve no portraits.
- The mockup rebuilt from these scripts against the patched page (45 checks, 0 failed).
