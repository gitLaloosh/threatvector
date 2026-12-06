# Systems tab: J-space support (System dossier, delivery 1 of 5): build plan

> **Status: BUILT** as build queue 084, v2026.12.06.2, pull request #__PR__ (see "Built" at the end). Queued by the research session, 2026-12-06 (the owner: [stated] "Yes, queue it (Recommended)"). Read against `main` c819abd (v2026.12.06.1). Mockup: `systems_jspace_mockup.html` (sent to the owner 2026-12-06; now `Claude outputs/systems_jspace_mockup.html`, its scripts in `roadmap/systems-jspace-mockup/`). Research behind it: `claude/roadmap/system-dossier-research.md` (decisions D1–D8, 2026-12-06). Backlog: "System dossier" in `areas/dscan-backlog-11.md`.

## 1. Why, and what the owner decided

The owner, 2026-12-04: [stated] "we need j-space support for the system analyzer and we need to be able to build a system dossier." On 2026-12-06 he set the order (D6, [stated] "That order, J-space first (Recommended)"): **(1) J-space fixes for the Systems tab alone (location = the hole, wormhole names typed and shown)**, then the Group Analyzer rework, per-tab links, the system dossier, the map menu items. This plan is (1) only.

- **D3** [stated] "The hole, Systems tab only (Recommended)": in a wormhole, the Systems tab's "your location" is the hole you're in; **Intel keeps its own rule** (048 D14: in a hole, Intel's system is the k-space one you came in through, for its map, routes and Near You).
- **D2** (the 1–72 h line moves into History) belongs to delivery 4: here the line stays where it is and only learns J-space.
- Delivery 1 questions, 2026-12-06: [stated] "Yes, make a mockup"; a note on the Local box in a hole: [stated] "No note"; that Local in a wormhole only lists pilots who have spoken: [stated] "Yes, still true" (the owner lives in J-space).
- This replaces one earlier decision: 064's System Analyzer line in a hole with no known way in ("You’re in J… and where you came in isn’t known (link it on the Wormholes tab)", the owner then: "Yes, same wording (Recommended)"). With D3 the Systems tab no longer needs the way in: it uses the hole. Intel keeps that line (`itNoSysJ`, `itNoSysText`).

## 2. What main does today (c819abd)

- **Your location:** `saActSystem` (~35875) uses `itMySys()` (~29430: `whIntelSys()` first, which in a hole is `whEntry()`, the k-space system you came in through, ~36435). So in your hole the kills line reads "Last 24 h in **Hek** (your location)", and ⚙ says "My location: Hek". With no known way in, the line shows `itNoSysJ()`'s "where you came in isn’t known".
- **Typed systems are gate systems only:** `sysFindId(t, 'k')` (~35886), `sysSuggest(inp.value, 8, 'k')` (~36059), `sysFind(v, 'k')` (~36085); the hint "Systems with stargates only." (~36042); SYS-03 "“…” isn't a system with stargates that the page knows" (~35887, ~36087). A typed J-name is refused.
- **Names:** `itSysName(id)` (~28395) knows only gate systems, so a J-system would show as its number; `whName(id)` (~36163) names both.
- `sysFind` / `sysSuggest` already take `'all'` (J-space names from CCP's table first, then gate systems; dashless as 064), and the suggestion row already draws a J-system with its class (`sysCbRowHtml` ~35381).
- zKillboard's kill list answers for J-space systems in the same shape as for gate systems (Sources), so the kills line needs no change to read a hole.

## 3. What to build

**3.1 A helper (new, one line):**

```js
// D3: on the Systems tab, "your location" in a wormhole is the hole itself; everywhere else Intel's own (itMySys: the k-space way in)
function saMySys(){ return typeof whInJ === 'function' && whInJ() ? whState().last : itMySys(); }
```

`whInJ()` (~36424) is `whState().last` being a J-system; `whState()` makes the Wormholes state on first use (it's only called from the user's actions here, after the script has run: `var whT = null, whS = null` is at ~36143).

**3.2 The exact replacements** (the mockup's "After" is built from the page's own source by these, `build_j1.py` REPL):

| Function | Today | After |
|---|---|---|
| `saActSystem` | `name: itSysName(sa.intel.sys), from: 'intel'` | `name: whName(sa.intel.sys), from: 'intel'` |
| `saActSystem` | `const id = itMySys();` … `{id, name: itSysName(id), from: 'me'} : {none: itNoSysJ() \|\| 'Your location isn’t known yet (Intel reads it from your Local log)'}` | `const id = saMySys();` … `{id, name: whName(id), from: 'me'} : {none: 'Your location isn’t known yet (Intel reads it from your Local log)'}` |
| `saActSystem` | `sysFindId(t, 'k')` | `sysFindId(t, 'all')` |
| `saActSystem` | `{id, name: itSysName(id), from: 'typed'}` / SYS-03 “…” `isn't a system with stargates that the page knows` | `{id, name: whName(id), from: 'typed'}` / SYS-03 “…” `isn’t a wormhole system or a system with stargates that the page knows` (the Wormholes tab's own wording, `whNameMiss` ~37352) |
| `saSetHtml` | My location: `itMySys()` / `itSysName(itMySys())` | `saMySys()` / `whName(saMySys())` |
| `saSetHtml` | `now ${itSysName(sa.intel.sys)}` | `now ${whName(sa.intel.sys)}` |
| `saSetHtml` | `… uses the system it sends.'} Systems with stargates only.` | `… uses the system it sends.'} Wormhole systems too.` |
| `saSetRender` | `sysSuggest(inp.value, 8, 'k')`; `pick: inp.value = itSysName(id)` | `sysSuggest(inp.value, 8, 'all')`; `inp.value = whName(id)` |
| `saSetChange` | `sysFind(v, 'k')`; SYS-03 as above; `saSet.typed = itSysName(id)` | `sysFind(v, 'all')`; the new SYS-03 wording; `saSet.typed = whName(id)` |

- Update the 064 comment above `sysFlatMemo` / `sysFind` (~28396–28403): `'all'` is now for the Wormholes tab's boxes **and the Systems tab's typed system** (the owner, 2026-12-06, D6).
- **SYS-03** in the page's error catalog (~4684) and `ERRORS.md`: trigger → "The typed name isn't a wormhole system or a system with stargates in the page's own tables." (`where`, `check`, `why` unchanged).
- **Info text (the owner, 2026-12-06: [stated] "Correct it in place (Recommended)"):** CARD_INFO `sysan`, first line: "Local lists everyone in the system, in space or docked; your D-Scan only the ships near you." → "Local lists everyone in the system, in space or docked (in wormholes, only pilots who spoke); your D-Scan only the ships near you." (The example offered him, "(in a wormhole, only pilots who have spoken in it)", would put the panel's open part at 89 words, over `check_subtext.py`'s INFO_OPEN_MAX 85; this form makes it exactly 85, counted 2026-12-06 on c819abd. The whole panel goes 161 → 167 of 210.)
- Nothing else changes: Intel's rule (`itMySys`, `whIntelSys`, `itNoSysJ`), the kills line's reader, its links (`zkillboard.com/system/<id>/` works for J-systems), stored settings (`dscanSaSet`: `typed` keeps a name; an old save with a gate system's name still finds it).

**Mockup check (2026-12-06, `snap_j1.py`, 0 failures, 1440 and 390 px, no page errors, no sideways scroll):** you in a made-up C3 come in through Hek: Today "Last 72 h in Hek (your location): no kills or losses", After "Last 72 h in J134301 (your location) · 7 kills · 1.23B ISK destroyed"; ⚙ "My location: J134301"; typing "J1" lists J-systems with their class; a typed J-name is kept; an unknown name gets the new SYS-03.

## 4. UI rules it touches

- **No new control:** the same radio, text field and the shared suggestions list (`sysComboBind`, `sysCbRowHtml`; 44 px rows on a phone as today). No new CSS class.
- **Subtext:** "Wormhole systems too." replaces "Systems with stargates only." in the ⚙ panel's `.c` line (shorter; `check_subtext.py`).
- **064's rule** "J-space names never fill a stargate-only list": the Systems tab's box is no longer stargate-only (D3, D6). Lists that stay gate-only keep `'k'` (Intel's map search, Avoid, routes).
- Drawing cost, phone layout, the 800 KB ceiling: unchanged (a few hundred bytes).
- **Intel example:** no change (it shows Intel, not the Systems tab).

## 5. Info text it touches

Searched `CARD_INFO` and `IT_EX_NOTES` for location, stargate, wormhole, typed, SYS-03 (main c819abd):
- `sysan`, "[Kills and losses] With a system known (an Intel Assess's, your location, or one typed in {card:sysan} settings) …": still true; add nothing.
- `sysan`, first line: "Local lists everyone in the system, in space or docked; …" is **not true in a wormhole** (Local there lists only pilots who have spoken; the owner, 2026-12-06: "Yes, still true"). The owner: no note on the Local box, but [stated] "Correct it in place (Recommended)" for this sentence: the new wording is in section 3.2 (85 words open, at the cap). Off-limits rules: none apply.
- `IT_EX_NOTES`: none.
- The build re-runs this search against its own diff (README "Info text stays true").

## 6. Checks

**`tools/page_checks/system_activity_check.py`** (add; stand-ins only, made-up kills):
1. **In a hole:** Intel on with a character, `whState().last` = a J-system, the Wormholes chain with a known k-space way in: Analyze → one zKillboard request for `/kills/systemID/<the J id>/`, the line starts "Last 24 h in <J-name> (your location)", ⚙ shows "My location: <J-name>". **Intel is unchanged:** `itMySys()` still returns the k-space way in.
2. **In a hole, way in unknown:** the same, with no k-space link on the chain: the line is about the hole (no "where you came in isn’t known" on the Systems tab).
3. **Typed J-name:** type it dashless and in lower case: kept as its name (`saSet.typed`), one request for its ID; typing "j1" lists J-systems (each row with its class).
4. **Unknown name:** SYS-03 with the new wording, not saved.
6. **Info text:** CARD_INFO `sysan`'s first line has "(in wormholes, only pilots who spoke)"; `check_subtext.py` passes (85 open, at the cap).
5. **Out of J-space:** `saMySys() === itMySys()`.
- **Mutants:** `saMySys` returns `itMySys()` (the old rule: case 1 fails); `sysFindId(t, 'k')` back (case 3); `whName` → `itSysName` in `saActSystem` (the line shows a number); `sysSuggest(…, 'k')` back (case 3's list).

**`tools/page_checks/dashless_search_check.py`** (change): its `jspace` case (~177) expects the System Analyzer's My location in a hole with no way in to be `{none: "You’re in J… and where you came in isn’t known …"}`; D3 makes it `{id: <the hole>, name: <its name>, from: 'me'}`. Update the expectation, and replace the mutant "the System Analyzer's old line" (its text `{none: itNoSysJ() || 'Your location` no longer exists) with "the Systems tab's location by Intel's rule" (`saMySys` → `itMySys()`). Intel's own J-space line (`itNoSysWarnHtml`, the map's message, the status line) keeps its cases.

Then `python3 -I tools/run_checks.py --auto` and `--served`, as CLAUDE.md says.

## 7. Hand test (for the pull request; the build session gives the full steps in its reply)

Switch to the branch, start the local server (localhost:8000), log in or use Intel with your character, in your home hole with the chain on the Wormholes tab:
1. Systems tab: paste Local, Analyze. The line says "Last 24 h in <your hole> (your location)", with its kills (compare zKillboard's page for your hole).
2. ⚙: "My location: <your hole>". Type a neighbouring hole's name (with and without its letters' case): suggestions list J-systems with their class; picking one changes the line to that hole.
3. Type "not a system": the SYS-03 message, nothing saved.
4. Intel tab: the map, Near You and routes still start from the k-space system you came in through (unchanged).
5. Jump to k-space (or set the chain aside): the Systems tab's location is that system again.

## 8. Reuse, don't add

| Mockup piece | The page's own | New on purpose |
|---|---|---|
| Location in a hole | `whInJ`, `whState().last`, `itMySys` | `saMySys` (one line): the Systems tab's own rule, so Intel's `itMySys` stays as it is (D3) |
| Names | `whName`, `sysCbRowHtml` | none |
| Typed lookup | `sysFind` / `sysFindId` / `sysSuggest` with `'all'` | none |
| Messages | `whNameMiss`'s wording for SYS-03 | none |
| Mockup bar, `__mkJ1` | not built | mockup only |

## 9. Open for the owner

None. (2026-12-06: the ⓘ sentence [stated] "Correct it in place (Recommended)"; queueing [stated] "Yes, queue it (Recommended)".)

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| zKillboard's kill list `/api/kills/systemID/<id>/` answers for a J-space system with whole killmails (victim, attackers, `zkb` with `hash` and `totalValue`), newest first, 200 a page | a live answer seen by the owner: he opened `https://zkillboard.com/api/kills/systemID/31001994/` in his browser and attached it (200 killmails of solar_system_id 31001994, 2025-09-22 to 2026-11-19); read by the research session, not stored | 2026-12-04 | verified |
| Local in a wormhole lists only pilots who have spoken in it | CCP's own news post "Nullsec Local Blackout In Effect" (2019-07-12), https://www.eveonline.com/news/view/nullsec-local-blackout-in-effect ("will behave as local chat in wormhole space"), and the owner, a J-space resident, 2026-12-06: "Yes, still true" | 2026-12-06 | verified |

## Built (build queue 084, v2026.12.06.2, 2026-12-06)

Built as planned, against main c819abd, with these differences (the owner's go-ahead at the review, 2026-12-06: "yes"):
- **`saMySys` reads `whS && whInJ()`** (as Intel's `whIntelSys` does) instead of `whInJ()`, so the Systems tab never makes the Wormholes state by itself. What it returns is the same (Intel's tick makes that state whenever Intel runs).
- **METHODOLOGY.md** had the same Local sentence; it gets the same correction ("in a wormhole system, only the pilots who have spoken in Local since you arrived") and a line on which system the kills line uses. CLAUDE.md's two lines that named the Systems tab's scope (System names typed without their "-"; Kills and losses in the system) follow.
- **Saved settings both ways** (said in the pull request): `dscanSaSet` keeps its form; `typed` may now hold a wormhole name, which the older page answers with SYS-03 (nothing lost; picking a system again fixes it).
- **Checks:** `system_activity_check.py` gained the J-space cases of section 6 (all six) and six mutants (the plan's four, plus the setting's `sysFind(v, 'k')` and the old SYS-03 wording); `fresh()` takes a page and its own error list so a mutant's page errors stay its own. `dashless_search_check.py` as planned.
- The mockup was rebuilt from c819abd's page (its "Today" text is that commit's) with `snap_j1.py`: 0 failures, the same lines as above. The system dossier mockup's `build_sd.py`, which it takes its data from, stays in the Project until its own delivery (roadmap/systems-jspace-mockup/README.md).

