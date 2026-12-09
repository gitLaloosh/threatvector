# Group Analyzer: one state per dossier (System dossier, delivery 2 of 5): build plan

> **Status: BUILT** as build queue 086, v2026.12.09.1, branch `086-group-dossier-state` (see "Built" at the end). Plan by the research session, 2026-12-07. Read against `main` 88bb139 (v2026.12.06.2); built on `main` d49ec94. No mockup (the owner: [stated] "No mockup needed (nothing on screen changes)"). Research behind it: `claude/roadmap/system-dossier-research.md` (decisions D1–D8, 2026-12-06) and a panel review (2 helpers + critique, 2026-12-06/07; [stated] "panel"). Backlog: "System dossier" in the project's backlog.

## 1. Why, and what the owner decided

The owner, 2026-12-04: [stated] "my issue with the dossier tab and having it provide results for systems, corps and alliances is that i can't have two open at the same time. looking at a system dossier to see which groups are active there and then a group tab with details on groups as i research them from the system tab." On 2026-12-06 he set the build order (D6, [stated] "That order, J-space first (Recommended)"): (1) J-space fixes (built, 084), **(2) the Group Analyzer's code reworked so each dossier has its own state, no visible change**, (3) per-tab links + Copy link, (4) the system dossier with `#system=`, (5) map right-click items. This plan is (2) only. His request, 2026-12-06: [stated] "rework the Group Analyzer so each dossier keeps its own state (one state per dossier, no visible change), so a system's dossier (delivery 4) and a group's can be open at once."

Decided 2026-12-07 after the panel review (multiple choice):
- **D1 Shape:** [stated] "Factory + gd alias (Recommended)": the functions that use the state move inside a builder, `gdDossier(cfg)`, and find their own copy through the closure. `gd` stays as the name of the Group tab's copy, so today's checks run unchanged, and a lint refuses `gd.` outside the builder.
- **D2 Fleet hand-off:** [stated] "Now, in delivery 2 (Recommended)": "Open in the Fleet tab" goes back to the tab of the dossier it came from, and picking another kill in the Fleet list keeps that way back. Nothing changes for the Group tab.
- **D3 Copies:** [stated] "One per tab (Recommended)": the Group tab's now, the Systems tab's (`dscan`) in delivery 4. No two group dossiers side by side.
- **D4 The Count capsules / Read older bug** (logged 2026-12-07 in the backlog): [stated] "Separate item (Recommended)": not in this pull request; this rework keeps that behaviour as it is.

**Out of scope:** anything about a system (how its kills are read and counted, the fight rule without a "side": `gdFights` drops kills whose `ids` is empty; `gdMember`): delivery 4. The address bar (`gdHashSet`, `TOOL_LINK_RE`, `switchTab`): delivery 3. Wording: the Fleet tab's origin line and the Fit Analyzer's status keep "Group Dossier" for the Group tab.

## 2. What main does today (88bb139)

- **One state:** `const gd = {g, parent, gen, st, d, facts, pods, shut, podIds, typed, railOpen, view, mode, fleet, vclass, vhull, allTypes, allVk, allCorps, vkOpen, open, hg, shownF, allHulls, shownP, shownL, older, fkBusy, fkMsg}`. `pods` / `shut` come from localStorage `tvGroupPods` / `tvGroupFold` (`GD_PODS_KEY`, `GD_FOLD_KEY`; `gdFoldRead`). The object is never reassigned (`gdFiltersReset` uses `Object.assign(gd, …)`).
- **The block** `// ==== GROUP ANALYZER`: 89 top-level functions. 49 use the state, directly or through another that does (research session's count; list in 3.2). 40 don't (list in 3.2).
- **Fixed ids:** `groupPanel`, `groupName`, `groupStatus`, `groupTitle`, `gdCrumb`, `gdStrip`, `groupDossier`, `tabBtnGroup`. The block's own HTML has no `id=` attributes.
- **One guard:** async steps take `gen = ++gd.gen` / `gd.gen` and return when it moved (`gdOpen`, `gdReadOlder`, `gdMake`, `gdToFleet`, `gdPodsSet`).
- **Tab and address:** `gdOpen` calls `switchTab('group')` and `gdHashSet(g)`; `gdOpenLink` calls `switchTab('group')` when that group is already open.
- **Listeners** (`gdInit` IIFE): clicks and changes on `#groupPanel` → `gdPress` / `gdPodsSet`; a page-wide click listener for `button[data-gd-go]` outside `#groupPanel` → `gdGoPress` → `gdOpenLink`. `gdInit` also writes the tab button's and heading's names.
- **Ways in** (all mean "open a group in the Group tab"): `gdOpenLink` from the Pilot Analyzer's zKillboard link box, the ticker menu, the `#corp=` / `#alliance=` start-up reader (also what the browser extension opens), and the `data-gd-go` buttons (`gdGoBtnHtml`).
- **Fleet hand-off:** `gdToFleet` calls `fkOpen(…, {from: 'group', km, picks, label: g.name})`. `fkOpen` sets `back: from === 'intel' ? 'intel' : from === 'group' ? 'group' : 'pilot'`; `fkClose` does `switchTab(fk.back || 'pilot')`. The origin line says "From <b>label</b>'s {cardName('gdossier')}". **Trap:** picking another kill in the Fleet list calls `fkOpen(p.id, p.hash, null, null, {from: fk.from, km: p.km, picks: P, label: fk.fromLabel})`, with no way back, so `back` is worked out again from `from`.
- **Fit hand-off:** `gdToFit` ends with the status "…: from {g.name}'s {cardName('gdossier')}."
- **Crumb:** `gdRender` shows "In <alliance>" only for a corporation opened from its alliance (`gd.parent`). It stays.
- **Checks read the state directly:** `group_analyzer_check.py` uses `gd.…` in `page.evaluate` ~28 times and calls `gdOpen`, `gdNm`, `gdFights` as globals; `affiliation_check.py`, `pilot_chip_check.py`, `system_analyzer_check.py`, `extension_check.py` read `gd.g`.
- **Stub DOM** (LESSON #36): the regression suite runs the page in a `vm` with `getElementById()` returning a fake element that has no `querySelector` or `contains` and no `localStorage` (`gdLsGet` already catches that).

## 3. What to build

### 3.1 The builder and the registry

```js
// One Group Analyzer state per dossier (System dossier delivery 2, D1): a dossier's functions find their own state through this closure.
// cfg: {tab, ids: {panel, name, status, title, crumb, strip, card, tabBtn} (any may be missing), keys: {pods, fold}, card: CARD_NAMES key, setLink: fn | null}
const GD_TABS = {};   // one per tab (D3): 'group' now; 'dscan' at delivery 4
function gdDossier(cfg){
  const gd = {g: null, parent: null, gen: 0, … the same fields as today …, pods: gdLsGet(cfg.keys.pods) === '1', shut: gdFoldRead(cfg.keys.fold), …};
  const gdEl = (k) => cfg.ids[k] ? document.getElementById(cfg.ids[k]) : null;
  /* the 49 functions of 3.2, in their current order, unchanged except for 3.3 */
  return {tab: cfg.tab, gd, open: gdOpen, openLink: gdOpenLink, render: gdRender, nm: gdNm, init: gdInit};
}
```

At the end of the block, where the `gdInit` IIFE is today:

```js
GD_TABS.group = gdDossier({tab: 'group', ids: {panel: 'groupPanel', name: 'groupName', status: 'groupStatus', title: 'groupTitle', crumb: 'gdCrumb',
  strip: 'gdStrip', card: 'groupDossier', tabBtn: 'tabBtnGroup'}, keys: {pods: GD_PODS_KEY, fold: GD_FOLD_KEY}, card: 'gdossier', setLink: gdHashSet});
const gd = GD_TABS.group.gd;   // the Group tab's state by its old name (checks, console)
function gdOpen(g, parent, force){ return GD_TABS.group.open(g, parent, force); }
function gdOpenLink(kind, id, name){ return GD_TABS.group.openLink(kind, id, name); }
function gdNm(id){ return GD_TABS.group.nm(id); }
GD_TABS.group.init();
(function gdGoInit(){ /* the page-wide data-gd-go listener, moved out of gdInit unchanged, with its stub-DOM guard */ })();
```

- **Building a copy touches no element** (stub DOM): ids are looked up when used (`gdEl`), as today's code looks them up. `init()` keeps `gdInit`'s guard (`if(!gdEl('panel')) return;`, plus the old `typeof document` test).
- **Inside the builder** the names `gdOpen`, `gdOpenLink`, `gdNm` are the copy's own and hide the global wrappers. That is on purpose: a dossier's own presses open in that dossier. Say so in a one-line comment.
- **The global wrappers** always mean the Group tab (D3: every way in opens a group there). So the four callers outside the block and the extension's `#corp=` / `#alliance=` don't change.
- **`const gd` must come after** `GD_TABS.group` is made. No code that runs at load reads `gd` before the end of the block today (the `#corp=` reader runs later); keep it that way.

### 3.2 What moves and what stays

- **Into the builder (49, their order kept):** gdFiltersReset gdFacts gdStats gdSearch gdOpen gdReadOlder gdMake gdBuild gdNm gdWho gdTypeLabel gdFleetTip gdShownFights gdFightHtml gdWhereHtml gdSideHtml gdFightXHtml gdPilotBtnHtml gdGoHtml gdLossHtml gdHullRows gdHullHtml gdHullXHtml gdFleetRowHtml gdClassRowHtml gdCorpRowsHtml gdSecHtml gdShowSecHtml gdSizesHtml gdBringHtml gdKillHtml gdRailHtml gdReadHtml gdChipsHtml gdStripHtml gdActHtml gdHeadCtxHtml gdBodyHtml gdOlderHtml gdCardHtml gdRender gdToPilot gdToFit gdToFleet gdOpenLink gdPress gdPodsSet gdInit (as `function gdInit()`, no longer an IIFE).
- **Stay at module level (40, their order kept, moved above the builder):** gdLsGet gdLsSet gdFoldRead gdMember gdGrpKey gdTrimKill gdPage gdResolve gdFights gdStopWhy gdFind gdPickIds gdDay gdHm gdDur gdTfHtml gdSpinHtml gdDashHtml gdIcoHtml gdTkHtml gdTkListHtml gdMostlyHtml gdShareHtml gdExpHtml gdCutHtml gdWhenHtml gdVsHtml gdResHtml gdLostHtml gdUsuallyHtml gdPilotsNHtml gdMoreHtml gdShowMoreHtml gdMiniHtml gdAvgGangHtml gdCrumbHtml gdFocusKey gdHashSet gdGoBtnHtml gdGoTkHtml, plus `gdGoPress` (it only calls the global `gdOpenLink`), and every `const GD_…`. `gdTrimKill`, `gdPickIds`, `gdGoBtnHtml`, `gdFights` are called from outside the block or by the checks, so they must stay global.
- The list is the research session's count on 88bb139 (a function moves if it uses `gd` or calls one that moves). Re-count on the branch; a function that moves must not be called from outside the builder except through the wrappers in 3.1.
- **Indent** the builder's body by two spaces (house style). Review the diff with `git diff -w --color-moved`. The panel measured about +170–215 bytes gzip for the re-indent (raw gzip -9 on a copy, not the served copy): report the served size as usual.

### 3.3 The only line changes inside the moved functions

| Today | In the builder |
|---|---|
| `document.getElementById('gdStrip' / 'groupDossier' / 'gdCrumb' / 'groupName' / 'groupStatus' / 'groupTitle' / 'groupPanel' / 'tabBtnGroup')` | `gdEl('strip' / 'card' / 'crumb' / 'name' / 'status' / 'title' / 'panel' / 'tabBtn')` |
| `switchTab('group')` (gdOpen, gdOpenLink, gdInit's button) | `switchTab(cfg.tab)` |
| `gdHashSet(g);` (gdOpen) | `if(cfg.setLink) cfg.setLink(g);` |
| `GD_PODS_KEY` / `GD_FOLD_KEY` (gdPodsSet, the fold press in gdPress) | `cfg.keys.pods` / `cfg.keys.fold` |
| `cardName('gdossier')` in gdToFit's status | `cardName(cfg.card)` |
| `fkOpen(…, {from: 'group', km, picks: P, label: g.name})` (gdToFleet) | `{from: 'group', back: cfg.tab, card: cfg.card, km, picks: P, label: g.name}` |
| gdInit: `btn.textContent = cardName('group')`, the heading | only when `gdEl('tabBtn')` / `gdEl('title')` exist |
| gdInit: the page-wide `data-gd-go` listener | out, into `gdGoInit` (3.1), unchanged |

`gdFoldRead()` takes the key: `gdFoldRead(k)`. `setTimeout(gdRender, 400)` (the open ⓘ panel wait) stays as written: inside the builder it is the copy's own `gdRender`. `from: 'group'` keeps meaning "a fight from a dossier" for the Fleet tab (`fkPicksFromHtml` " in this fight", picks kept for one kill).

### 3.4 Fleet tab (D2)

- `fkOpen`: `back: opts.back || (from === 'intel' ? 'intel' : from === 'group' ? 'group' : 'pilot')`, and a new field `fromCard: opts.card || 'gdossier'`.
- The origin line: `cardName(fk.fromCard)` in place of `cardName('gdossier')`.
- The re-pick: add `back: fk.back, card: fk.fromCard` to the options.
- For the Group tab every value stays as today ('group', 'gdossier').

### 3.5 Not changed

The address bar (delivery 3), the 40 module-level helpers' code, the fight rule, every request, the stored keys and their form, all wording, `TAB_PANELS`, `CARD_NAMES`, `check_picker`'s maps unless the re-count needs a line.

## 4. UI rules it touches

None: nothing on screen changes (CLAUDE.md UI rules, `check_ui_rules.py`, `check_subtext.py`, `check_card_names.py` should pass unchanged). Focus kept after a redraw (LESSON #119) and drawing cost (LESSON #120) are unchanged: `gdFocusKey(root)` already looks only inside the copy's own elements.

## 5. Info text it touches

None (no behaviour, label or number changes). The build repeats the `CARD_INFO` search for "Group Dossier", "Fleet", "back" against its diff and says "Info text: checked; none".

## 6. Checks

**Unchanged and passing:** `group_analyzer_check.py` (except the one mutant below), `affiliation_check.py`, `pilot_chip_check.py`, `system_analyzer_check.py`, `extension_check.py`, the regression suite (stub DOM), `check_html_sinks.py` (its baseline count must not grow), `check_picker` (confirm the nested functions still map to the group area).

**`group_analyzer_check.py`, the one mutant to update:** `('filters not reset on another group', "  gdFiltersReset();\n  gdHashSet(g);", …)` no longer matches (re-indent, `cfg.setLink`); `mutate()` asserts the text occurs once, so the script would stop. Rewrite both strings to the new lines, same meaning.

**Add to `group_analyzer_check.py`** (stand-ins only, made-up groups and kills, as its existing cases):
1. **Lint (static, reads `index.html`):** no `\bgd\.` between `// ==== GROUP ANALYZER` and the end of the block outside `gdDossier`'s body, except the `const gd = GD_TABS.group.gd` line; no `GD_TABS` inside the builder's body; no `getElementById('` inside the builder's body except in `gdEl` and the Fit hand-off's `fitAnalyzer…` ids.
2. **Two copies:** inject a scratch section into `#tabWh` (ids `gdT…`), make `GD_TABS.t = gdDossier({tab: 'wh', ids: {…scratch…}, keys: {pods: 'tvGdTestPods', fold: 'tvGdTestFold'}, card: 'gdossier', setLink: null})` and `init()` it. With the zKillboard routes delayed so the two reads overlap: open group A in the Group tab (`gdOpen`) and group B in the scratch copy (`GD_TABS.t.open`). Then:
   - each copy's `g`, `d`, `facts.zk`, filters (`mode`, `fleet`) are its own;
   - opening a third group in one doesn't cancel the other's read (separate `gen`);
   - with an ⓘ panel open in one, the other still redraws;
   - the address bar is still group A's `#corp=` (the scratch copy writes none);
   - a `data-gd-go` press outside both opens one group, in the Group tab.
3. **Fleet way back (D2):** from the scratch copy, "Open in the Fleet tab" → the origin line names the scratch group's Group Dossier → pick another kill in the list → Close → the Wormholes tab is in front. The same from the Group tab → Close → the Group tab.
4. **Before / after (one-off, attached to the pull request, not a permanent check):** the same scripted run (open a corporation, its alliance, filters, Count capsules, Read older, Open in the Fleet tab, Close) on a copy of main 88bb139 and on the branch with Playwright's clock fixed; compare `#tabGroup`'s outerHTML, `location.hash`, the tab in front, the Fleet tab's origin line and the `tvGroup*` keys. Report "identical" or the differences.

**Mutants** (each must fail a case): `const gd` hoisted out of the builder and shared (case 2); `gdRender` back to `getElementById('gdStrip')` (case 2); the ⓘ wait bound to `GD_TABS.group.render` (case 2); one `gen` for all copies (case 2); `back: cfg.tab` → `back: 'group'` (case 3); the re-pick without `back: fk.back` (case 3); a stray `gd.` left outside the builder (case 1).

Then `python3 -I tools/run_checks.py --auto` and `--served`, as CLAUDE.md says.

**For delivery 4 (note only):** the checks' bare selectors such as `[data-gd-pods]`, `button.gd-frow` will match both dossiers once the Systems tab draws one; scope them to `#groupDossier` / `#groupPanel` then.

## 7. Hand test (for the pull request; the build session gives the full steps in its reply)

On the branch at localhost:8000, Group tab:
1. Open a corporation by name, then by its zKillboard link; open its alliance from the strip, then a member corporation (the crumb "In <alliance>" shows; pressing it goes back).
2. Filters, Count capsules on/off, a folded section, Read older, a reload (Count capsules and folds remembered).
3. A fight's "Open in the Fleet tab": the origin line says "From <name>'s Group Dossier"; pick another kill in the list; Close → back on the Group tab.
4. A loss's "Fit ›" → the Fit Analyzer's status line as before.
5. A group name elsewhere (the System Analyzer's link, the ticker menu) and a `#corp=<id>` address open it in the Group tab; the extension's corporation item too, if installed.
Everything should look and behave exactly as on threatvector.space.

## 8. Reuse, don't add

| Piece | The page's own | New on purpose |
|---|---|---|
| State per dossier | today's `gd` fields, `gdFiltersReset` | `gdDossier`, `GD_TABS`, `gdEl`: the builder, the registry and the id lookup (D1) |
| Ways in | `gdOpenLink`, `gdGoPress`, `gdGoBtnHtml` | three one-line global wrappers (`gdOpen`, `gdOpenLink`, `gdNm`) and `gdGoInit` (moved out of `gdInit`) |
| Fleet way back | `fk.back`, `fkClose` | `fk.fromCard` (one field) |
| CSS | none | none |

## 9. Open for the owner

None. (2026-12-07: D1–D4 answered; no mockup; queued as 086.)

## Sources

Sources: none (no outside facts).

## Built (build queue 086, v2026.12.09.1, branch `086-group-dossier-state`, 2026-12-09)

Built as planned, on `main` d49ec94 (the Group Analyzer block unchanged since 88bb139). Where the build differs:
- **The count:** 48 functions moved, not 49: the list above has 48 names (47 functions plus `gdInit`); "49" was a counting slip. A fresh count on the branch gave the same set.
- **One more id:** `gdPress` matched the search button by `t.id === 'groupBtn'`; it is now `cfg.ids.btn` (`btn: 'groupBtn'` in the Group tab's ids), so a second dossier's own button works.
- **`gdInit`** reads `name` through `gdEl` too (the Enter key on the search box) and adds each listener only when its element exists.
- **The before/after run** compared against `main` d49ec94 (the branch's start), not 88bb139. It runs on the real clock: with Playwright's clock fixed the check's made-up kill times stop the read at "a year" instead of 3 pages, so Read older isn't drawn. Every image is served as a 1x1 PNG (an image's load or failure is timing, not code). The run: the alliance by link, Read older, a corporation, back to the alliance, a member corporation (the crumb), the crumb back, a filter, Count capsules, a fight, Open in the Fleet tab, another kill, Close: **identical**, 13 steps. Script: `roadmap/group-dossier-state/before_after.py`.
- **Case 2** doesn't delay zKillboard's answers: both reads are started in one call and `zkbFetch`'s 1 s spacing interleaves them; the third group is opened in the scratch copy straight after its first.
- **For delivery 4:** the card's own heading (`gdHeadCtxHtml`) still writes `cardName('gdossier')`; a system's dossier will need it from `cfg.card`. The zKillboard stats lookup's `who` (the budget gauge's "Used by") stays `cardName('group')`.
