# Plan: a Types lookup in the Wormholes tab (which holes appear where, and where they lead)

Status: **BUILT as 083** (branch `083-wh-types-lookup`, v2026.12.06.1; see §12 "Built"). Queued 2026-12-05 (`claude/build-queue/083-wh-types-lookup.md`, the owner's "Yes"). All questions answered (Q1–Q10). The mockup HTML is `Claude outputs/wh_types_mockup.html`, rebuilt from the scripts in `roadmap/wh-types-mockup/` (`build_ty.py`, README there). Researched 2026-12-05 by a research session against main 40d6967 (v2026.12.05.1). Mockup sent to the owner 2026-12-05 (`wh_types_mockup.html`).

The owner, 2026-12-05, sharing a screenshot of a community "From ╲ To" wormhole-type chart: "any way we can creatively incorporate this into the wormholes tab?", then "i just want this as a quick lookup available as a button or something. doesn't have to look exactly the same, use the site's theme". (His standing rule, 2026-11-12: other tools' screenshots are reference for what a feature does, never for its look; the chart's look isn't copied, and the screenshot isn't stored anywhere.)

## 1. Decisions (the owner, 2026-12-05)
- **D1 Where "from" comes from:** "Wanderer's file (Recommended)": the `src` field of Wanderer's `priv/repo/data/wormholes.json` (wanderer-industries/wanderer, MIT; the same project and commit the statics use, build queue 061), kept fresh by the existing twice-daily job.
- **D2 What it covers:** "Chart's scope + extras (Recommended)": rows and columns C1–C6, HS, LS, NS, Thera and an any-class row for the holes found everywhere, plus Shattered (C13), Pochven and Drifter.
- **D3 Phone:** "Pick 'From', see a list (Recommended)": on a phone you choose a class and see its row as a list (destination → codes).
- **D4 Extras:** "Highlight focused class", "Code details on tap", "Static vs wandering" (all three).
- **D5 Name:** "Types".
- **D6 Mockup:** "Yes, make a mockup (Recommended)".

Choices the research session made in the mockup (shown there; listed for the owner and the build review):
- **D7 The any-class row:** "Any C1–C6" holds the holes Wanderer lists in every class from C1 to C6 (E004, L005, Z006, M001, C008, G008, Q003, A009, J492). They aren't repeated on the C1–C6 rows (as on his chart), but they stay on the Thera, C13 and NS rows where Wanderer lists them.
- **D8 "Static" is the page's own:** a code is shown as a static on a row when some system of that class has it among its statics in the page's statics list (INTEL_WH_STC with CCP's classes, INTEL_WH). Wanderer's own static/wandering flag isn't read (one fact, one source).
- **D9 Shattered:** Wanderer's `c4-shattered`, `c5-shattered`, `c6-shattered` sit on the C4/C5/C6 rows with a small "sh" mark and "only in shattered C4 systems" in the details. Wanderer's `jove` is left out: every type that lists it (B735, C414, R259, S877, V928) also lists HS, LS and NS.
- **D10 Columns:** C1–C6, HS, LS, NS, Thera and **Other** (C13, Pochven, Drifter and C729's "?"); a chip in Other carries its destination's name (the statics chip's form, `whStcHtml`).
- **D11 R327 and O753** (Pochven types the page knows from CCP) have no `src` in Wanderer's file, so they appear on no row. The generator reports them in its summary.
- **D13 (Q7) whmap names Types:** "Raise ~10 words, name Types (Recommended)": raise whmap's cap in `check_subtext.py` (`INFO_ALL_MAX_BY_KEY`, 410) by what the sentence needs (≈10) and add it to "[Focus and adding]" (§6).
- **D14 (Q8) Drifter holes:** "One chip each (Recommended)": the HS, LS and NS rows keep one chip per Drifter hole in Other.
- **D15 (Q9) Disagreements with his chart:** "Wanderer's as is (Recommended)": no override list; §9 stays a note for the hand test.
- **D16 (Q10) Pochven in focus:** "The Pochven row (Recommended)": a k-space system in Pochven lights the Pochven row (and the phone's From starts there), not NS (§2.3).
- **D12 A tag-rule fit:** a static is a filled chip (the tag fill), a wandering hole the same colour with no fill: no borders, no dashes (CLAUDE.md UI rules: Tag). The pressed chip (details shown) is `--tag-on`.
- **D17 (the build review, 2026-12-05) Checking the job change:** the plan's "the build's pull request runs the job by hand" was dropped. A hand run of `.github/workflows/jump-table.yml` runs all three jobs on the branch picked, and any that found a change would open a pull request from that branch, carrying 083's unmerged work. The owner: "Yes" to checking it after the merge instead, with a hand run on main (the data is unchanged, so it opens nothing).

## 2. Scope
1. **A Types button** in the Wormholes toolbar after Mass (`.it-map-clr.wh-tb`, words on a wide map, an icon on a phone; the icon is our own drawing: a 3×3 grid). It opens a `.wh-pop` like Add, Mass and Share do (`whPop`, closed by ×, Esc, or another pop-up opening).
2. **Wide screens (over 699 px): a grid.** Rows: where you are (C1–C6, Thera, C13, Drifter, Pochven, HS, LS, NS, Any C1–C6). Columns: where it leads (C1–C6, HS, LS, NS, Thera, Other). Row and column labels are the map key's own chips and colours (`.wh-sc d-lo / d-mid / d-hi / d-sp`, `.it-sn s6 / s3 / s0`). Each code is a chip in its destination's colour (`whStcKind`), with the statics chip's hover (`whStcHtml`'s title: where it leads, lifetime, masses).
3. **The row of the system in focus is lit** (`whFocus()`; a J-space system by `whCls`, k-space by `whSecKey`: highsec ≥ 0.45 → HS, lowsec → LS, else NS; but a system in Pochven's region → Pochven, D16, by the test the map already makes: `itMapNoLand` ~31978 compares `T.regions[T.reg[i]]` with `IT_MAP_NOLAND.region` ('Pochven'); reuse that test, don't add a list) and scrolled into view on opening. The pop-up's sticky top says "In focus: J123456 (C3)." Opening with nothing mapped: no row lit, no line.
4. **Narrow screens (699 px and under): From + a list.** A From select (`.wh-lnk`'s label-over-select form; default: the class in focus, labelled "(in focus)"), then one line per destination that has holes: the destination chip, then its codes. 44 px targets at 599 px and under.
5. **Tap or click a code: its details** in the sticky top (so they show wherever you tapped): "**D382** C2 → C2 · a static in C2 · up to 16 h · 2,000,000 t in all · 375,000 t per jump · also from Drifter". Same figures as the statics chip's hover (`whStcLifeTxt`, CCP's IT_WH_LIFE); "only in shattered C4 systems" where D9 applies; tapping it again clears it.
6. **Its own ⓘ** (`whmap#types`, as Mass has `whmap#mass`), in the header beside ×. One short legend line under the grid: "Filled: a static there · plain: wandering".
7. **The data:** a new block `IT_WH_FROM` ({code: "c1 c2 … c4s"}), written only by `tools/gen_wh_statics.py` from Wanderer's `wormholes.json` at the same pinned commit as INTEL_WH_STC; the twice-daily job fetches the second file too and opens one pull request when either changed (§4).

Not in scope: changing the Add form's or a connection's type suggestions (061's statics-first list stays as is); guessing a K162's real type from the classes on each side (a natural next step; a backlog idea, not this item).

## 3. Where to look (main 40d6967)
- `whShellHtml` (~36445): the toolbar (Add, Mass, Share, ⚙, ⓘ) and the pop-ups; the Types button goes after Mass, its `.wh-pop[data-pop="types"]` beside Share's.
- `whPop` (~37309): opens one pop-up, closes the rest; add `if(k === 'types' && open) whTyPaint()`. `whPopClose` (~37329) already closes every `.wh-pop`.
- The tab's click and change handlers (~38517–38540: Mass and Share route their own buttons there); route `[data-wty]` (a code) and `[data-wty-from]` (the select) the same way.
- `hmHeadHtml` (~38102): the header with `infoBtnHtml` beside × inside `.hm-hr`; `.hm-hr` is scoped to `.hm-pop` in CSS (~3464): widen the rule to the Types pop-up (or to `.wh-poph .hm-hr`) rather than adding a twin.
- `whStcKind` / `whStcHtml` / `whStcLifeTxt` (~36182–36192): the chip colour, chip and hover figures.
- `whFocus` (~36494), `whCls` (~36152), `whSecKey` (~36173), `whIsJ`, `whName`; Pochven: `itMapTable()` regions and `IT_MAP_NOLAND` (~31976–31982), D16.
- `whTable` (~36127): `T.cls` (CCP's class per system, `WH_CLS_KEY`) and `T.stc` (statics per system) for D8; build the code → classes map once, lazily (2,604 systems).
- `IT_WH_TYPE` / `IT_WH_LIFE` / `IT_WH_DEST` (~33711–33717), `INTEL_WH_STC` (~28144, between the WORMHOLE STATICS markers).
- CSS: `.wh-pop` (~3454; this one wider: min(780 px, 100% − 16 px)), `.wh-sc` (~3446), `.hm-sum`'s sticky top (~3468), phone rules (~3591–3592).
- `tools/gen_wh_statics.py` (read `--types FILE` too; a second block or a field, see §4), `.github/workflows/jump-table.yml` job `wh-statics` (~86–129).
- `CARD_INFO` (~3890; `"whmap"` ~4068), `INFO_TITLE` (~4160).

## 4. The data and the job
- **Block:** `// ---- WORMHOLE TYPE ORIGINS (tools/gen_wh_statics.py; do not edit by hand) ----` / `const IT_WH_FROM = {…};` / end marker, right after the statics block. Keys are codes in IT_WH_TYPE (never K162); values are space-separated page keys from: c1–c6, hs, ls, ns, th, c13, po, dr, c4s, c5s, c6s. Plus `src: {repo, file, commit, sha256}` as INTEL_WH_STC has (the block can be `{src, from}`).
- **Mapping (D9):** thera → th, pochven → po, drifter → dr, c13 → c13, cN-shattered → cNs, jove dropped. **Any other class name in the file fails the run** (no pull request; the job's summary names it), so a new Wanderer class is a decision, not a silent drop.
- **Checks in the tool:** codes match `[A-Z]\d{3}` and are in IT_WH_TYPE (others listed, not written); every value is from the key list; a code with an empty `src` is listed (today R327 and O753); `--self-test` gains broken-file cases (unknown class, unknown code, not a list).
- **One commit for both files:** the job already reads Wanderer's newest commit; it downloads `wormholes.json` from the same commit, and the tool writes both blocks with that commit. A pull request when either block changed; its body says which. The workflow change is called out at the top of the pull request (README "Repo access").
- **Size:** ~1.7 KB raw, ~0.7 KB gzipped (the mockup's data). The prototype's page code is ~4.7 KB gzipped with comments; the served copy (no comments) less. Served page today 714,070 of 800,000.

## 5. Checks
A new `tools/page_checks/wormhole_types_check.py` (the wormhole checks' pattern; made-up chain, CCP's systems by class, no network), at 1440 and 390 px:
- the Types button after Mass; opens the pop-up; Esc, × and opening Mass close it;
- wide: one lit row, the class in focus (a C3; then a highsec system → HS; a Pochven system → Pochven, D16); every code in a cell is in IT_WH_TYPE, leads to that column (Other: C13/Pochven/Drifter/?), and lists that row in IT_WH_FROM (or the any-row rule, D7);
- a static is filled and a wandering hole plain on the right rows (H296 on C5 filled; N968 on C3 plain, per today's data: the check reads the page's own data, not a fixed list);
- tap a code: the details line has its CCP lifetime and masses (IT_WH_LIFE), "a static in"/"wandering", and "only in shattered" where D9 applies; tap again clears it;
- narrow: no grid, the From select defaults to the class in focus, changing it lists that row; every code and the select ≥ 44 px at 390 px;
- no sideways scroll on the page or in the pop-up at 390 px; the toolbar stays inside the map at 390 px (it wraps to two rows today, before this change, and still does);
- `gen_wh_statics.py --check` passes on the block; `--self-test` covers the new cases.
Mutants: drop the any-row exclusion (D7) → the check fails; light the wrong row → fails; a cell with a code from another column → fails.

## 6. Info text it touches
- **New:** `CARD_INFO['whmap#types']` and `INFO_TITLE['whmap#types']` ("How the Types lookup works"), 3 paragraphs, ~110 words (caps 85 open / 210 all): the mockup's wording (proto_ty.js), which the build may tighten.
- **`whmap`** (D13): its "[Focus and adding]" paragraph names the toolbar's tools ("+ Add adds …; Mass works out …"). Add one clause, e.g. "Types shows which hole types appear in each class and where they lead", and raise whmap's cap in `check_subtext.py` (`INFO_ALL_MAX_BY_KEY`, 410 today) by exactly what it adds (about 10). The build re-counts against its own diff.
- `whmap#mass`, `IT_EX_NOTES` (the Intel example): none.

## 7. UI rules it touches
- **Tag:** the code chips are `.wh-sc` (its existing tinted fill, as the statics chips); wandering = the same chip with no fill; no borders or dashes; pressed `--tag-on`. (D12.)
- **Button vs map control (rule A):** the Types button is a map control (`.it-map-clr.wh-tb`, neutral, 44 px icon on a phone), as Add, Mass and Share. The code chips are tags you can press, not the global amber `button`: a reset to the tag look is one rule (`button.wh-sc`).
- **Panels over the map (rule B):** the `.wh-pop` look as is; only its width changes for this one (the grid needs ~760 px).
- **Text field:** the From select is the global select (36 px; 44 px on a phone, as the tab's other phone fields).
- **One close button, one ⓘ:** `x-close` and `infoBtnHtml`, as Mass.
- **Subtext:** one short legend line; the rest is behind the ⓘ (check_subtext).
- **Phone:** 44 px targets, no horizontal scroll at 390 px (checked in the mockup: 24 checks, 0 failed).
- **Drawing cost:** nothing timed; painted on open, on a From change and when the focus changes while it's open.
- **No button inside a button:** chips are buttons in table cells and list rows. **Colour tokens only:** the mockup uses `--cyan`, `--line-soft`, `--line`, `--panel-2`, `--tag-fill-hover`, `--tag-on`, `--heading`, `--text`.
- **Conflicts:** none found. Intel's example: not touched.
- **CCP's DLA:** nothing it lists (no other players' data, no logins, no requests to CCP; Wanderer's data is MIT and already credited in tools/gen_wh_statics.py).

## 8. Reuse, don't add
| Mockup piece | The page's own | Note |
|---|---|---|
| Types button | `.it-map-clr.wh-tb` + an SVG icon const (as `WH_MASS_SVG`) | new: the icon only |
| Pop-up, header, ×, ⓘ | `.wh-pop`, `.wh-poph`, `x-close`, `infoBtnHtml`, `.hm-hr` | widen `.hm-hr`'s selector, don't copy it |
| Sticky top (focus line + details) `.wty-top` | `.hm-sum`'s sticky pattern (top:-10px, `--panel-2`) | fold into one rule with `.hm-sum` if the looks match; else new on purpose (it holds two lines, no buttons) |
| Code chip, colour, hover text | `.wh-sc`, `whStcKind`, `whStcHtml`'s title, `whStcLifeTxt` | the chip is a `<button>`: new `button.wh-sc` reset (one rule) |
| Wandering look `.wty-wd` | none (a tag with no fill) | new on purpose (D4/D12) |
| Lit row `tr.on` | none in a table today | new on purpose (D4) |
| Grid table `.wty-grid` | `.dmg-table` is the page's one data table (right-aligned numbers, mono) | new on purpose: chips stacked top-left per cell, sticky heads; borrow its `--line-soft` rows |
| From select `.wty-from` | `.wh-lnk` (label + select) | reuse `.wh-lnk` |
| List rows `.wty-li` / `.wty-cs` | `.wh-stc` (a wrapping chip row) | reuse `.wh-stc` for the codes; one small rule for the destination + codes line |
| Details line `.wty-det` | `.wh-note` | use `.wh-note` with `<b>` |
| Legend line | `.wh-note` | reuse |
| Mockup bar `#tyBar`, the seed | — | mockup only, not built |

## 9. Where Wanderer differs from his chart (for the owner; neither is CCP's)
Beyond the layout (his "?" row = D7's any-class row): Wanderer adds J377 (C1–C4, Thera → LS) and J492 (C1–C6 → LS); F135 to Thera from C4–C6 too (his chart: C2–C3 only); O883, L614, S804 from NS (into C3, C5, C6); and Thera rows into C1–C6 (V301, I182, N968, T405, N770, A982). His chart has B520 (→ HS), C391 (→ LS) and C248 (→ NS) from C5 as well as C6; Wanderer from C6 only. The lookup shows Wanderer's (D1), with its source in the ⓘ.

## 10. Hand test (for the owner, after the build)
Setup: `git fetch origin && git switch NNN-wh-types` then `python3 -m http.server 8000` in the repo folder, open http://localhost:8000; back to main: `git switch main`.
1. Wormholes tab: Types sits after Mass; it opens the grid; the row of the system in focus is lit.
2. Click a code: its lifetime and masses show at the top; click it again: gone. Hover one: the same figures in the tooltip.
3. Click a highsec system on the map, then Types: HS is lit. If you have a Pochven system on the map, it lights Pochven.
4. On a phone (or the browser narrowed under 700 px): From + list; the select starts at the class in focus; change it.
5. Spot-check a few codes you know against the game (the "from" side is community data; tell us any that are wrong).

## 11. Questions (all answered 2026-12-05; decisions in §1 as D13–D16)
- **Q7 whmap's info cap (410, full):** raise it ~10 words to name Types in "[Focus and adding]" (Recommended: a new tool should be findable from the tab's ⓘ), or leave whmap as is and rely on the button's tooltip and its own ⓘ?
- **Q8 The Other column on k-space rows:** HS, LS and NS each list the five Drifter holes there, which makes those rows tall. Keep one chip per hole (Recommended: each has its own details), or fold them into one "Drifter ×5" chip whose details list all five?
- **Q9 Disagreements with his chart (§9):** show Wanderer's as is (Recommended, D1), or keep a short list of the owner's overrides in the page?
- **Q10 Pochven in focus:** a Pochven system has nullsec security, so today it would light NS. Light the Pochven row instead (Recommended, if the page already knows Pochven's region; the build checks), or leave it as NS?

## 12. Built (build queue 083, v2026.12.06.1, branch 083-wh-types-lookup)
As planned, with these differences:
- **Names:** classes `.wh-ty-*` and functions `whTy*` (not the mockup's `.wty-*`), so the check picker maps them to the Wormholes area; data attributes `data-wh-ty`, `data-wh-ty-r`, `data-wh-ty-from`.
- **Pochven (D16):** `itMapPochven(i)`, split out of `itMapNoLand` (which now calls it), so the lit row and the jump-landing rule read one test.
- **The sticky top** is `.wh-ty-top`, new on purpose (two lines, no buttons, the full panel width; `.hm-sum` is a bordered box with buttons). The column heads stay under it through one CSS variable (`--whTyTh`) set at paint, not a style per cell.
- **The details** reuse `whStcLifeTxt` whole (the mockup rebuilt the same figures); "also from" leaves out C1–C6 on the Any row.
- **Builders, not the sinks baseline:** the cells, rows, heads and lines are small `...Html` builders, so `check_html_sinks.py` passes with no baseline growth.
- **The job (D17):** checked after the merge with a hand run on main, not from the branch.
- **The generator:** whenever it writes, it writes both blocks (they name one commit); the pull request body says which changed. `--check` checks both blocks and compares both with the pinned files where GitHub's raw files can be reached.
- **whmap:** "Types lists which holes appear where and where they lead" (10 words); the cap 410 → 420.
- **Checks:** `wormhole_types_check.py` works out every cell in Python from the data blocks (not the page's functions), with ten mutants; the self-test cases as §4.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| Where each type leads, its lifetime and masses (IT_WH_TYPE, IT_WH_LIFE) are CCP's, from the SDE | `tools/gen_wh_table.py` lines 1–20 at main 40d6967 (CCP's SDE as shipped in pyfa-org/Pyfa `staticdata/fsd_built/`, attributes wormholeTargetSystemClass, 1382–1385) | 2026-12-05 | verified (the page's own data, built by 044 and 061) |
| Wanderer's `wormholes.json` has 100 records with `name`, `src`, `dest`, `static`, `respawn`, lifetime and masses; `src` lists the classes where a type appears | wanderer-industries/wanderer `priv/repo/data/wormholes.json`, commit 4d4a035fa9efe2910023af75878ffbe30f36b27a, read in this session and again by the build session (a secondary source: community data, not CCP's) | 2026-12-05 | verified (as the file's contents); whether it's right in game: UNVERIFIED: the owner's hand test step 5 |
| The `src` values are c1–c6, hs, ls, ns, thera, c13, pochven, drifter, jove, c4-shattered, c5-shattered, c6-shattered | wanderer-industries/wanderer `priv/repo/data/wormholes.json` (commit 4d4a035), counted in this session and again by the build session (a secondary source: community data) | 2026-12-05 | verified (as the file's contents) |
| The file is the same at 4d4a035 (the page's statics pin) and 9e36a42 (Wanderer's newest, 2026-11-19) | `git diff 4d4a035 9e36a42 -- priv/repo/data/wormholes.json` in a clone of wanderer-industries/wanderer (not a secondary source: the provider's own repository); the build session's `git ls-remote` still gave 9e36a42 as HEAD | 2026-12-05 | verified |
| Wanderer's `dest` agrees with CCP's IT_WH_TYPE for every shared code (Wanderer names the five Drifter systems; the page says Drifter) | wanderer-industries/wanderer `priv/repo/data/wormholes.json` (commit 4d4a035) compared in this session with `index.html` IT_WH_TYPE at main 40d6967 (a secondary source: community data, against CCP's) | 2026-12-05 | verified |
| R327 and O753 (in IT_WH_TYPE) aren't in Wanderer's file | wanderer-industries/wanderer `priv/repo/data/wormholes.json` (commit 4d4a035) compared with `index.html` IT_WH_TYPE at main 40d6967 (a secondary source: community data); the generator's run at the build named the same two | 2026-12-05 | verified |
| Wanderer's lifetimes and masses differ from CCP's on some types (e.g. A009: Wanderer 500,000 t in all, CCP 3,000,000 t) | wanderer-industries/wanderer `priv/repo/data/wormholes.json` (commit 4d4a035) vs `index.html` IT_WH_LIFE at main 40d6967 (a secondary source: community data; 061's plan found 24 types) | 2026-12-05 | verified (that they differ); the lookup shows CCP's only |
| Wanderer is under the MIT licence | https://github.com/wanderer-industries/wanderer/blob/4d4a035/LICENSE (not a secondary source: the provider's own repository); copied in `tools/gen_wh_statics.py`'s header | 2026-12-05 | verified |
| The raw file is fetched as `https://raw.githubusercontent.com/wanderer-industries/wanderer/<commit>/priv/repo/data/wormholes.json` | the path from `git ls-tree` of wanderer-industries/wanderer (not a secondary source: the provider's own repository); the URL pattern is the one the wh-statics job already fetches `wormholeSystems.json` with (`.github/workflows/jump-table.yml` ~100, green since 2026-11-20); the build session couldn't reach raw.githubusercontent.com (its proxy refused it) | 2026-12-05 | UNVERIFIED: a hand run of the job on main after the merge (D17), its log showing both files fetched |
| CCP's data has no "spawns in" class for a wormhole type (the reason a community source is needed) | pyfa-org/Pyfa `staticdata/fsd_built/` at the manifest's commit 7e6b50c (v2.70.1), read through `tools/pyfa_sde.py` by the build session: the Wormhole group's types carry only attributes 1381 wormholeTargetSystemClass, 1382 wormholeMaxStableTime, 1383 wormholeMaxStableMass, 1384 wormholeMassRegeneration, 1385 wormholeMaxJumpMass and 1457 wormholeTargetDistribution | 2026-12-05 | verified (the build review) |
| His chart's cells (§9) | the owner's screenshot, 2026-12-05 (a community chart: a secondary source; not stored) | 2026-12-05 | verified (as the screenshot shows it); which is right in game: UNVERIFIED: the owner's hand test step 5 |
| The page tells Pochven systems by region (`IT_MAP_NOLAND.region` = 'Pochven', compared with the jump table's region names) | `index.html` ~31976–31982 at main 40d6967 (the page's own code; the regions are CCP's, in INTEL_MAP) | 2026-12-05 | verified |
