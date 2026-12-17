# Shrink the page: unused code out, the served copy's names shortened: build plan

> **Status: BUILT as build queue 114** (v2026.12.17.1, branch `114-page-shrink`; what differs is in "Built" below). Queued 2026-12-16 (the owner: "yes"), before the System dossier (112). Written by the research session against main dfd5f29 (v2026.12.16.1), re-measured on beff8b4 (v2026.12.16.2). Research: Project doc `claude/roadmap/code-cleanup-research.md`.

## Built (build queue 114, 2026-12-16/17, on main beff8b4; where the build differs from the plan)

- **Result:** served 706,836 bytes gzipped (from 783,950), the source 1,204,723 (from 1,210,426).
- **The build review** (the owner, 2026-12-16, "yes" to "build 114 with these five additions, and have the 800,000 limit only warn while the off switch is used"):
  - **The off switch and the ceiling:** with `SHORTEN = False` a served copy past 800,000 bytes is published with a warning. Refused, the switch would stop working once the unshortened page outgrows the ceiling (112's prototype: 792,631), just when it is needed.
  - **`run_checks.py --served`** saves each result, carries on after a cut-off and stops itself in time, as the run on the source does (LESSON #200): with every page check it takes hours.
  - **Code that reads its own name or text is refused:** a local function's `.name`, a function's `toString`, a function inside a template or added to a string. The proof compares names and can't see such code. The page had none.
  - **`a < !--b`** keeps its space: squeezed it would read `<!--`, an HTML comment. The proof caught it, but it would have stopped a publish for nothing.
  - **A missing `SOURCE_ONLY` constant is refused** (the prototype skipped it).
- **D1:** exactly the plan's 34 names, and 59 classes plus `.dmg-variable-note`, which only `damageBadgesHtml` used. Comments that explained the old capacitor model went with it.
- **D4:** the reading half is `tools/publish/unused.js`. A class built in code is listed by the part written in the script, which must still be there.
- **D5:** three page checks got small edits after all (the plan: "no edits to the checks"): a lint of the source's own text, and an older page made by cutting source lines, stopped or failed on the shortened copy and hid the page cases beside them. They run on both copies now. Three checks are source only, as planned. `--served --all`: 134 checks in 45 minutes, 0 failed, 664 mutants skipped.
- **The prototype** (Project `claude/roadmap/page-shrink-proto/`: `short_names.js`, `publish.patch`, `unused.js`) became `tools/publish/short_names.js`, `tools/publish.py` and `tools/publish/unused.js`; it isn't kept beside them.

## 1. Why, and what the owner decided
The served page is 783,675 bytes gzipped, 16 KB under the 800,000 ceiling, and grew about 6 KB a day over the last month. Dead code isn't the cause (it has stayed level since "Reuse before adding"); features and data are.
- The owner, 2026-12-16: "do we need to do any code cleanup? the page has gotten quite large."
- Answers 2026-12-16 (multiple choice): this item [stated] "Yes, all of it (Recommended)"; near the ceiling again [stated] "Move the map data out (Recommended)" (its own later item); the source in parts [stated] "Yes, after the shrink item (Recommended)".
- Ceiling: stays 800 KB (section 7).

**Result, measured with the prototype:** served **708,910** bytes (from 783,675: -74,765, 91 KB of room), plus about 2 KB when the unused code goes. Nothing visible changes.

| Part | Saves |
|---|---|
| Local names shortened | 40.2 KB |
| Spaces and line breaks inside functions | 21.2 KB |
| `ERROR_CODES` left out | 13.4 KB |
| Unused JS and CSS | about 2 KB |

## 2. What to build
**D1. Unused code out of the source.** The list comes from the new check (D4) on the branch; on dfd5f29 it is:
- **JS, 34 names, none in a PYFA CORE section, none used by a tool or check:** `simulateCapacitorStability`, `capRechargeRateAt`, `CAP_SIM_RK4_STEP_SEC`, `CAP_SIM_MAX_TIME_SEC`, `CAP_STABLE_WEAKNESS_PCT_THRESHOLD` (the capacitor model before the pyfa port), `damageBadgesHtml` (also a line in `html_sinks_baseline.json`), `renderFitSummaryHtml`, `FK_HELD_WHY`, `MY_SHIP_PLUS_SVG`, `MY_SHIP_CHEV_SVG`, `MY_SHIP_X_SVG`, `SA_ROW_KILLS`, `SA_ROW_LOSSES`, `itBeep`, `itNearCount`, `itMapOnlyCount`, `lastScanCounts`, `currentCharacter` (both written, never read: the assignments go too), `DC_HULL_ATTR`, `RESISTANCE_BONUS_ATTR`, `MAX_COMPENSATION_SKILL`, `HULL_HP_PCT_ATTR`, `FIGHTER_DAMAGE_DEALT_ATTR`, `FIGHTER_DAMAGE_MULTIPLIER_ATTR`, `FIGHTER_ROF_ATTR`, `MAX_REPAIR_SYSTEMS_DURATION_MULT`, `RIG_ARMOR_GROUP_NAME`, `HIGH_SPEED_MANEUVERING_SKILL_ID`, `INTERDICTION_NULLIFIER_SCAN_RES_ATTR`, `INTERDICTION_NULLIFIER_DRONE_BW_ATTR`, `MAX_CONTROLLED_BURSTS_CAP_NEED_MULT`, `MAX_RESISTANCE_PHASING_CAP_NEED_MULT`, `RESISTANCE_MULTIPLIER_ATTR`, `DAMAGE_CONTROL_PASSIVE_EFFECT_ID`. A comment that explains a rule still in force stays, moved to the code that follows it.
- **Stay (allow-list, with the reason):** `ERROR_CODES` (gen_errors_md), `EWAR_GROUPS` (gen_ewar_table, PYFA CORE), `CTX_MAX` (check_subtext), `ASSAULT_DAMAGE_CONTROL_EFFECT_ID` (gen_self_active_table), `pyfaAppliedDpsProjected`, `IT_MAP_KILL`, and the checks' handles `gd`, `gdOpen`, `gdNm`, `itSide`.
- **CSS, about 55 classes** whose names appear nowhere in the script or body: mostly `mys-chip*`, `mys-ident*`, `side-chip*`, `bar-*`, `hull-pick-btn`, `hull-menu`, `candidate-btn`, `attacker-*`, `drone-rec*`, `it-near*`. `cname`, `chg-foot` and `hp-name` are named in a page check: look there first.
  - **Built in code, so they stay:** `s0`-`s10`, `b0`-`b3`, `whsp` (`wh${WH_BAND[c]}`), and prefixes `fill-`, `ms-`, `st-`, `k-`, `r-`, `src-`, `hm-v-`, `gd-i-`, `it-map-fg-`, `mys-fpart-`.
  - A rule that lists several selectors loses only the unused ones. A selector that names an unused class only inside `:not(…)` still matches things: leave it as it is.

**D2. `ERROR_CODES` out of the served copy only.** The page never reads it; `tools/gen_errors_md.py` and `check_card_names.py` read the source. `publish.py` gets `SOURCE_ONLY = ['ERROR_CODES']`; the step refuses a name that is missing, declared twice or read anywhere in the page.

**D3. Local names shortened at publish,** by a new `tools/publish/short_names.js` after `strip_js.js`.
- Only names local to a function or block change. **Top-level names stay,** so page checks, console lines and error traces still name the right function. Top-level code keeps its spacing too, so `const INTEL_JUMPS = …;` and `const SYS_DT_HOUR = 11,` are found as today.
- **Our own 200 lines on the acorn already in the repo, not terser.** terser gets about 8 KB more, but it is a 1.1 MB file that rewrites code (quotes, parentheses, keys), so today's proof that nothing but comments changed would be lost.
- **The proof (`same()`), run on every publish; any difference stops it:** both scripts give the same syntax tree, and each name use reads the same variable, one to one, outside names unchanged. The comment step keeps its own token-for-token proof before it.
- It refuses what it can't be sure of: `with`, `eval`, a parameter default that reads a name its own body declares.
- The page has no code that depends on a local function's name or text (searched: `eval`, `new Function`, `constructor.name`, `callee`, a function's `toString`). The two Workers are built from strings, which don't change.
- **Switch:** one constant in `publish.py` (`SHORTEN = True`). If the live page ever misbehaves, False and a merge serve today's kind of copy again.

**D4. A check for unused code:** `tools/check_unused.py` (its JS half beside `short_names.js`, using the same `resolve()`), a fast step in `run_checks.py` (2 s).
- Fails on a top-level name the page never reaches, or a CSS class named nowhere, that isn't on its allow-list (each entry with its reason; an entry no longer needed fails too).
- This also settles the README's "A check to come" for leftovers; listing what a branch adds stays by hand.
- Read the script after `strip_js.js`: the prototype's own comment removal cuts at `//` inside strings and wrongly lists the `it-snd*` classes.

**D5. Checks on the served copy.** 64 of the 142 check files break a line of the page on purpose and look for that line's text; on a shortened copy the line isn't there. Those cases test the check, not the page, and run on the source in every delivery. So in `served()` (`run_checks.py`) only, a FAIL line saying a mutant's text or line isn't in the page doesn't count; it prints "N mutants skipped (source only)". Any other FAIL counts, a mutant that did apply and wasn't caught included. One place, no edits to the checks.
- The wording isn't the same everywhere ("its text is in the page", "its line isn't in the page once", `eft_mutation_check`'s "was not found (update this check)"). Don't loosen the match to "mutant": list the forms.
- `SERVED_CHECKS` (the six run before every pull request) must be clean this way; on the prototype they are, only `intel_example_check` (2 lines) and `profile_check` (8) have such mutants.
- `--served --all` isn't clean today either: `wormhole_types_check` stops on today's served copy, `sso_standings_check` has 7 mutant failures there. On a shortened copy `outage_check` (shortens a wait inside a function) and `sso_standings_check` (reads `fkRowHtml`'s text) can't run. Name these three as source-only in `run_checks.py`.

## 3. Not in this item
The map tables in their own file; the source in parts; minified CSS (2 KB); splitting `estimateHpAndDps`; any change to what the page does.

## 4. Docs to change
CLAUDE.md "The served copy" (names shortened, `ERROR_CODES` left out, the switch, top-level names kept) and the checks list; the header of `publish.py` and `tools/README.md`; the build-queue README's "Page size ceiling" ("it keeps every token and line break of the script" is no longer true) and "A check to come". `tools/check_picker.py` already covers `tools/publish/*`; add `check_unused.py`. A LESSONS entry only if the build finds one.

## 5. Info text, UI, storage, DLA
Info text it touches: none. UI rules: none touched, no mockup (nothing visible changes). Stored browser data: none. DLA: not touched. The repo keeps the readable source, linked from the footer, as the GPLv3 licence expects. `.github/workflows/`: no change (no new package).

## 6. Checks
- **`publish.py --self-test` gains:** destructuring, shorthand, defaults, rest, catch, labels, a named function expression, a class with a private field, a static block, `arguments`, a template literal, a loop variable that hides another, automatic semicolons. Each must pass `same()`.
- **Harms `same()` must refuse** (all caught by the prototype): two locals swapped, an inner name capturing an outer one, a local hiding a top-level name, a string changed, a number changed, a statement lost, a line break put after `return`. Also: `SOURCE_ONLY` naming a constant the page reads.
- **`check_unused.py --self-test`:** an unused function, two functions that only call each other, a variable only written, an unused class, a class used only in `:not()`, a class built from a prefix, a stale allow-list entry.
- The usual chain on the source (D1 touches the page: `--auto` decides; the fit suite's numbers must not move), then `run_checks.py --served --all` **once** for this item.
- **The research session's run on the prototype:** regression suite (295 fits) and D-Scan tests all pass; 124 of the 137 page checks run on the shortened copy (13 long ones not). **No failure was about what the page does**: over 2,700 cases passed, 74 checks passed whole, and every other one only missed lines of source text. A second, separate analyser (eslint-scope) agreed on all 124,558 name uses. Start-up is no slower (0.31 s after the download, 1.3 s with the CPU slowed 4x; today 0.32 and 1.5).

## 7. The ceiling
Stays 800,000 bytes. The System dossier plan had raised it to 850 KB the same day; the owner, 2026-12-16, to keeping 800 and taking that raise out: [stated] "your recommendation is fine."

## 8. Hand test
The shortened copy is only made at publish, so the test serves it from `_site` (`py tools\publish.py --out _site`, then `py -m http.server 8000 --directory _site`). The steps are in the pull request.

## Sources
Sources: none (no outside facts).
