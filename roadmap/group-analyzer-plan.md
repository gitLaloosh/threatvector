# Group Analyzer: a corporation's or alliance's dossier, fights first (build plan, research, 2026-12-02)

> **BUILT as v2026.12.03.1** (build queue 075, delivery 1) **and v2026.12.03.2** (build queue 076, delivery 2); see the two "Built" sections at the end.
> **Status:** QUEUED as **075** (delivery 1) and **076** (delivery 2, after 075 is merged) on 2026-12-02 ([stated] "yes"; `claude/build-queue/075-group-analyzer.md`, `076-group-analyzer-ways-in.md`). Written against `main` 529eb72, v2026.11.26.3; `check_plan_sources` 0 problems. Two deliveries (section 3). All decisions answered by the owner (section 2). Mockup: `group_analyzer_mockup_r9.html` (scripts and README: Project `claude/roadmap/group-dossier-mockup/`; the build session rebuilds it from them and commits it as `Claude outputs/group_analyzer_mockup.html` with delivery 1). Backlog: "Group dossier" in `areas/dscan-backlog-10.md`.
> **Build review (075, 2026-12-02, build session):** every section 13 anchor found at its line on `main` 529eb72; the mockup rebuilt from the Project scripts passes its own test on that `main` (181 checks, 0 failed). Two clashes with the page decided by the owner (section 2b, B1 and B2) and written into 4.2, 4.9, 8 and 10; the `/universe/ids/` groups row verified from the page's code; 5 UNVERIFIED rows remain for the hand test (the queue file's "7" was a miscount: the lint lists 6 before that fix).

## 1. Why (the owner, 2026-12-02)

- [stated] "I'd like to add something similar to the pilot dossier but applied to a corp or alliance. ideally it would give results similar to the pilot dossier but wouldn't get down to fits until you selected a pilot or a fit which would then be sent to the pilot tab or the fit tab."
- [stated] "are we looking at this the wrong way? rather than a list of hulls, should we be looking at a list of fleets? or maybe a list of "fights"", then "give me a mockup showing what YOU think it should look like."
- [stated] "let's include an update to the chrome extension for the tool that allows you to send a corp or alliance to the tool from zkillboard"

## 2. Decisions

From the question rounds (2026-12-02), the mockup rounds 1–9, and [stated] "i've read through your questions and suggestions. your suggestions work for all of them." (every suggestion below was the session's, accepted as written).

| # | Decision | Owner |
|---|---|---|
| D1 | Its own tab, **Group Analyzer**, between the System Analyzer and the Pilot Analyzer (phone: in More, short "Group") | "New tab (Recommended)"; tab order: suggestion accepted |
| D2 | Search takes a corporation's or alliance's **full name** or a **zKillboard link**; tickers are a later item | suggestion accepted |
| D3 | **Fights first.** Fight rows, newest first; a **Fights \| Hulls** switch keeps the hull rows (round 1) as a second view | round 2 ("what YOU think") and round 9 ("i like it") |
| D4 | Fight rule = the Pilot Dossier's (`pdFights`) on the group's own pilots: two kills are one fight within 3 hours when they share 2 of the group's pilots (1 when either kill had only 1–2); a **loss joins the fight its pilot was in**; **losses to the same enemies** within 3 hours join each other; a lone hunter's kills within 3 hours are one fight (a roam) | suggestions accepted |
| D5 | Reading: the Pilot Dossier's rule, **stop at 15 fights, a year back or 3 pages** (`PD_FIGHTS`, `PD_YEAR_MS`, `PD_PAGES`), Read older for the next page; losses: 1 page, kept to the span the kills cover | "Pilot dossier's rule (Recommended)"; suggestions accepted |
| D6 | **Fleets they bring**: fights grouped by main hull + size; the main hull never logistics, interdictors, command ships, covert ops or EAS | round 2; suggestion accepted |
| D7 | **What they kill**: victims by ship class with each class's hulls (round 6: [stated] "can we get down the the hull level and still organize them by class?"); a class or a hull is a filter | round 5–6 |
| D8 | **Count capsules** switch: off by default, **remembered**; the Pilot Dossier's version is a later item | [stated] "add a toggle to enable/disable counting capsules in results."; suggestions accepted |
| D9 | **Layout I**: a filter column on the left (Show, Size, They bring, They kill, Corporations ›), a one-sentence read of the group above the list, the filters in force as one chip row; no side panel: the group's facts as a strip under the search, with a **second row** of active hours, usual systems and most kills | [stated] "I'm liking the E-B + one line style", "i like your pick. can we try incorporating this into the new strip … even if it has to be a 2nd row", "i like it." |
| D10 | Filters reset when another group opens; which filter-column sections are folded is remembered | suggestion accepted |
| D11 | A fight's pilots by hull, each hull a **collapsible** group with its ship icon ([stated] "can we incorporate hull images and the pilot list be a collapsible list?") | round 3 |
| D12 | A pilot's name opens the **Pilot Analyzer and runs it** on that hull (as a System Analyzer row, `saOpenRow`); **Fit ›** reads that loss's own fit and **analyzes it** in the Fit Analyzer | "Fit Analyzer (Recommended)"; suggestion accepted |
| D13 | **Open in the Fleet tab** on each fight: the Fleet tab with the fight's kills to pick from (as Intel opens them), its heading naming the group's dossier, Close back to the Group Analyzer | suggestion accepted |
| D14 | An alliance's **corporations**: busiest first, 6 then "Show N more corporations", each opens its own dossier with "In <alliance>" back; they sit in the filter column (navigation, marked ›) | "Yes, a Corporations line (Recommended)"; [stated] "some alliances have potentially dozens of participating corporations"; round 8 |
| D15 | The address bar shows `#corp=<id>` / `#alliance=<id>` while a group is open, so it can be copied and sent | suggestion accepted |
| D16 | Ways in: the Pilot Analyzer's corporation and alliance names; a System Analyzer group (the opened group's first line, and its corporation names); a **right-click / long press** on a corporation or alliance ticker in the Feed **and Near You** (a plain press still filters the Feed) | entry picks + [stated] "right click on tickers in feed could give the option to open in group analyzer"; Near You: suggestion accepted |
| D17 | The ticker menu is built so the planned Pilot watch list (`areas/dscan-backlog-7.md`) can add its item to the same menu | "Long press, shared menu (Recommended)" |
| D18 | Browser extension **1.2.0**: corporation and alliance links and pages open the Group Analyzer; a selected plain name tries pilot, then corporation, then alliance | suggestions accepted |
| D19 | Two deliveries (section 3); the extension in delivery 2; the page's `#corp=` / `#alliance=` reading in delivery 1 | suggestion accepted |
| D20 | The "who kills what" table (round 7 layout D) is a later item, not in these deliveries | suggestion accepted |
| D21 | DLA 2.3(c): the same footing as the Pilot Dossier (049 Q2 "Yes, go ahead"): public killmails, read and kept only in the user's browser (section 9) | suggestion accepted |

## 2b. Build review decisions (075, 2026-12-02)

| # | Decision | Owner |
|---|---|---|
| B1 | **The group's lists are trimmed on arrival.** `zkbCachedJson` keeps every killmail whole for the hour (one structure kill can carry 2,000 attackers, LESSON #166), so the group reads through the Pilot Dossier's trimmed reader (`zkbPilotList`, generalized to take the trim), not `zkbCachedJson` (4.2) | "Trimmed reader (Recommended)" |
| B2 | **Open in the Fleet tab reads the fight's killmails first.** The Fleet tab sorts its kill list into fleets from each kill's whole attacker list and analyzes the kill it is handed, which a trimmed kill can't give: the press reads the fight's killmails from ESI (`fetchKillmail`, 5 at a time, cached, at most `SA_KM_MAX` 50, newest first, a "Reading N killmails…" line), then opens the Fleet tab as Intel does (4.9) | "Read on press (Recommended)" |

## 3. Deliveries

- **Delivery 1 (queue A):** the tab and everything in it (section 4), the `#corp=` / `#alliance=` links (4.10), the Fleet tab origin (4.9). The mockup into `Claude outputs/`.
- **Delivery 2 (queue B, after A is merged):** the ways in (section 5): Pilot Analyzer names, System Analyzer groups, the ticker menu in the Feed and Near You, and browser extension 1.2.0.

## 4. Delivery 1: what to build

### 4.1 The tab
- Button `tabBtnGroup` "Group Analyzer" before `tabBtnPilot` (~3528), panel `tabGroup`; `TAB_PANELS` (~11126) gets `'group'` before `'pilot'`; `TM_IDS` / the phone's short names (~37312, `tmLayout` ~37324) get it with the short name "Group".
- Heading, subtext (one short line; `check_subtext`), the search field and **Analyze Group** (`.mys-primary` is not needed: the Pilot Analyzer's own button style), a status line (`setStatus`), the crumb "In <alliance>" when a corporation was opened from its alliance.
- Search (D2): a zKillboard `/corporation/<id>/` or `/alliance/<id>/` link → that group; otherwise ESI `POST /universe/ids/` with the text → `alliances[0]`, else `corporations[0]` (the typed Standings' order: an alliance wins a shared name, `sideAddNames`); nothing found → a coded error (new `GRP-01` in `ERRORS.md`: "No corporation or alliance by that name. Type its full name, or paste its zKillboard link.").

### 4.2 Reading (D5, B1)
- Group path: `allianceID/<id>` or `corporationID/<id>` (`zkbGroupPath` ~24353 already makes it).
- Kills: `/kills/<path>/` then `/page/2/`, `/page/3/`, as `pdKillPage` (~13262) reads a pilot's, **through the trimmed reader** (B1: `zkbPilotList` ~11652 generalized to take a trim function; kept under `'t:'` + the address like a pilot's, so the older page and the System Analyzer's whole `pastSeconds` group lists never meet a trimmed copy); stop at 15 fights (counted on what's read so far), a year back, 3 pages, a short page or a page over `PD_PAGE_BIG`. **Read older** reads the next page.
- Losses: one `/losses/<path>/` page through the same reader with `pdTrimLoss` as it is (the victim whole, so its fit; the top `PD_LOSS_ATT` attackers, enough for "losses to the same enemies"), kept to the span the kills cover (older losses left out so they don't add fights the kills can't show).
- **A group's trim (B1):** `pdTrimKill` (~11621) keeps one pilot's entry; the group version keeps **every member's** entry (character, corporation, ship), the player count, the other players' groups (for "with"), up to `PD_IDS_MAX` member ids for the fight rule, and the victim's ship, character, corporation and alliance, with its own mark (not `tk`), and `kmWhole` / `zkbWholeKm` refuse it so nothing takes it for a whole killmail.
- Facts: `getOrg` (~24232) for name and ticker; ESI `/corporations/<id>/` (member count, founded, alliance) or `/alliances/<id>/` + `/alliances/<id>/corporations/` (the corporation count); zKillboard `/stats/<path>/` for the strip's danger, gang and all-time totals, as the Pilot Analyzer's side panel reads a pilot's.
- Names: one `resolveIdsToNames` (~10908) pass for pilots, corporations, systems and victims.

### 4.3 Fights (D4)
- `gdFights(kills, losses)`: `pdFights`' union by shared pilots within `PD_FIGHT_GAP_MS`, on the group's members only; a loss's member is its victim; then losses pair by shared attackers (2, or 1 when either had 1–2) within the same gap. Victims never link kills.
- Per fight: start, end, systems (busiest first), the group's pilots with their hull (from kills; a loss's victim when it's on no kill), the hull mix, the other groups on the kills ("with"), the victims' groups and the killers' groups ("against"), kills, losses, ISK both ways, size = `pdSize` of the biggest kill's player count (of the pilots when it has no kill), the main hull (D6), the type key main hull + size.
- The oldest fight is marked "may be cut off" when the read stopped before it could be complete.
- **Capsules (D8):** victims in group 29 (as `EXCLUDED_HULL_GROUP_IDS` ~11550) are left out of every count, result, ISK, hours and systems unless Count capsules is on; fights are formed from every kill read either way.

### 4.4 The filter column and the filters (D9, D10)
- Sections, each folding on its heading (the shared chevron `IT_CHEV`; folded state remembered, 4.11): **Show** (Fights | Hulls with counts, the size switch's style `.pd-seg`; Count capsules `input.mys-sw[role=switch]` with the number read), **Size** (All / Solo / Small gang / Fleet with fight counts), **They bring** (6 + "N more": ship icon, main hull, size word in its `PD_COLOR`, fights, ≈ pilots), **They kill** ("mostly" + top victim groups; 6 classes + "N more classes": class, kills, ISK; a class folds open to its hull buttons with icon and ×n), **Corporations ›** (alliances only; 4.7).
- Filters: size, one fleet type, one victim class **or** one victim hull (a class and a hull replace each other); they combine (AND). Pressed = `--tag-on` (UI rules; the mockup's amber outline is not the build's).
- **The filters in force:** Intel's Feed filter chips (`.it-fchips` / `.it-fc` / `.it-fc-x` / `.it-fc-all`, ~2973): "Only" · a chip per filter with its × · "Clear all" with 2+. (The mockup's round pills are not the build's: tags are 3–4 px corners, never round.)
- Above the list, **the read**: "Mostly flies <A>s (n fights, ≈p) and <B>s (…). Mostly kills <class>s (n) and <class>s (n), mostly <TK> n · <TK> n." Each named fleet and class is a filter button (tag style, ship icon).
- Phone (< 900 px): the column folds behind one **Filters · N** button (N = filters in force) above the read; 44 px targets.

### 4.5 The strip (D9)
- Under the search, one box (`--panel-2`, `--line` border): the group's logo, name and ticker (`paAffOrgHtml` ~26198), corporations or members, founded, Danger and Gang with small bars (the `.pa-bar` look, shorter), all-time kills and losses, the zKillboard link (`zkLinkHtml`).
- **Second row** under a thin line: active hours in your time (`pdTz`, a 24 px chart: the dossier's `.pd-hours` bars), usual systems (top 3 + "N others", `sysNameHtml`, `pdRegionHtml`), most kills (top 5, each opens the Pilot Analyzer). On a phone the row stacks.
- No side panel on this tab; the dossier card has no foot.

### 4.6 Fight rows and an open fight (D11–D13)
- Columns: **When** (date, start time in your time; how long, or "one kill"; "may be cut off"), **Where** (busiest system + region; "+N systems"), **Their side** (a hull-mix bar in the size colour, pilots, the size tag, the top 3 hulls with icons, "+N in M more"), **With · against** (tickers with counts; "alone"), **Result** (kills · lost, ISK +/−). A row is the dossier's row look (`.pd-rw`, `.pd-rh`, `button.pd-exp` chevron); 15 shown, "Show 10 more fights".
- Open: three columns (one on a phone):
  - **Their pilots, by hull**: a collapsible group per hull (chevron, 28 px icon, hull, class, "N lost", count), closed unless the fight has one hull, "Open all / Close all"; names in a grid (2 columns on a phone), each a button (D12).
  - **Their losses here**: time, icon, pilot, hull, ISK, **Fit ›** (D12).
  - **The whole fight**: **Open in the Fleet tab ›** (D13) with one line saying it reads the fight's killmails first and the Fleet tab looks fits up on request; "No kills in this fight" when there are none.
- One fight open at a time (as the dossier's rows).

### 4.7 Hulls view and corporations
- **Hulls** (round 1's rows on the dossier's grid): hull, kills, gang size, pilots, flies with, kills mostly, last; a row opens to "Who flew it" (8, Show 10 more, **Show all**) and "The group's losses in it" (Fit ›).
- **Corporations ›** (D14): the busiest first by kills they were on (one kill can count for several: said in the section's hover), a bar, the count, "›"; 6 then "Show N more corporations" (the System Analyzer's `.sa-cmore` button); "N of M on these kills". A press opens that corporation's dossier with the crumb back.

### 4.8 Handoffs (D12)
- **Pilot:** `saOpenRow`'s way (~24791): Pilot Analyzer, the name, the hull, run.
- **Fit ›:** the loss's trimmed killmail (`pdTrimLoss` keeps the victim whole, so its items; `fetchKillmail` ~11755 only for a list item zKillboard sent without its killmail) → `buildLossTally` (~13840) → `fitToEftText` (~19510, the names from `resolveIdsToNames`) → `#fitAnalyzerInput` and `runFitAnalyzer` (~14171). The Fit Analyzer's status says whose loss it was and when.

### 4.9 Open in the Fleet tab (D13, B2)
- The press reads the fight's killmails from ESI (B2: `fetchKillmail`, 5 at a time, cached, newest first, at most `SA_KM_MAX` 50; "Reading N killmails…" on the button's line; a kill that can't be read is left out and said so), then `fkOpen(first.id, first.hash, null, null, {from: 'group', km: first.km, picks})` (~26424) with picks built as `itKillPick` (~29873) builds Intel's (id, hash, km, victim name, ship, system, players, time, side, word, ISK), so the kill list groups into fleets as from Intel (`fkGroupKills`, `fkGroupHulls` read each pick's attackers).
- New origin `'group'`: `fk.back = 'group'` so `fkClose` (~27015) returns to the Group Analyzer; picks kept for one kill too (as Intel's); the Fleet card's heading (`fkRender` ~26783) and its kill list heading (`fkPicksHtml` ~26967, which says "from Intel" today) say "From <group>'s dossier" / "N kills in this fight" in place of the Pilot Dossier / Intel wording.

### 4.10 Links (D15)
- `#corp=<id>` and `#alliance=<id>` open the Group Analyzer on that group (on load and on hashchange). `sharedKillLinkInit` (~34621) runs before the later parts of the script exist (the `#wh=` note at ~36095), so the reading sits with the Group Analyzer's own start-up (as `whLinkOpen`) or the Group Analyzer's code sits before it.
- While a group is open the address shows its link (the `setShareHash` way, ~13090: `replaceState`, no hashchange); another tab's own link replaces it.

### 4.11 Stored in the browser
- New keys only (safe both ways, README "Stored browser data"): `tvGroupPods` (Count capsules, "1"/"0"), `tvGroupFold` (folded filter-column sections, a short list). Nothing about other players is stored beyond the existing caches (`zkb` lists an hour, trimmed under `'t:'` as a pilot's (B1); killmails read for the Fleet tab in the killmails store, as Intel's).

## 5. Delivery 2: the ways in (D16–D18)

- **Pilot Analyzer:** in `paAffHtml` (~26204) the corporation and alliance names (`paAffOrgHtml`) become buttons opening the Group Analyzer (hover "Open <name> in the Group Analyzer").
- **System Analyzer:** a group's heading is its `<summary>` (`saGroupHtml` ~24511) and holds no button (UI rules: no button inside a button), so the opened group's **first line** is "Open <group> in the Group Analyzer ›", and its corporation names become buttons.
- **The ticker menu (Feed and Near You):** on a pilot chip's corporation or alliance part (`itPilotChip` ~29607, `itGrpPress` ~29621): right-click, or a 500 ms long press where there's no right-click, opens a small menu: the group's name and ticker as its heading, "Show only this <kind> in the Feed" (what a plain press does) and "Open in the Group Analyzer". The plain press is unchanged. Built as one menu function that takes a list of items, so the Pilot watch list can add its own (D17); styled as Intel's existing menus (`.it-rp-menu`, `itRpMenuOpen` ~33920); Esc and a press outside close it, focus back on the ticker; no close button (menus have none: UI rules). On a phone the first tap still arms the chip (`itChipTap`); the long press opens the menu.
- **Browser extension 1.2.0** (`browser-extension/`): menu items for `zkillboard.com/corporation/*` and `/alliance/*` links ("Analyze corporation / alliance in Threat Vector") and pages ("Analyze this corporation / alliance …"), opening `#corp=<id>` / `#alliance=<id>`; a selected corporation or alliance link opens that; a selected plain name: the page's `#pilotname=` handler tries a pilot first and, when no character has that name, a corporation, then an alliance (one menu item covers all three). No new permissions. README table and version; `extension_check.py` cases for each new item and each new link.

## 6. UI rules it touches

- **Tags** (chips, filter buttons, the read's buttons, the size tag): 3–4 px corners, `--tag-fill`, pressed `--tag-on`, cyan the one accent. The mockup's amber pressed outlines and round "Showing" pills are mockup shortcuts; the build follows the rule (no conflict to decide).
- **Switch:** Count capsules is `input.mys-sw[role=switch]`.
- **One chevron** (`IT_CHEV`) for every fold (fight rows, hull groups, filter sections, class rows).
- **Buttons:** Analyze Group, Read older, Open in the Fleet tab, Show N more are the global button; the dossier's text links (names, crumb) as the dossier's.
- **No button inside a button:** fight rows keep the dossier's split (`button.pd-exp` beside `button.pd-row`-style row); the System Analyzer link sits outside its `<summary>` (section 5).
- **Close buttons:** none needed (no dialogs; the ticker menu is a menu).
- **Phone:** 44 px targets, no sideways scroll at 390 px (the mockup's test checks both at 1440 and 390); the filter column folds behind "Filters · N".
- **Subtext:** one short line under the heading; the rest in the ⓘ (`check_subtext`).
- **Drawing cost:** no timers; drawn on change only; the long press is a single timer per press, cleared on release.
- **Colour tokens only;** ship icons from `images.evetech.net` as the scan rail's (`data-imgfail`).
- **Page size:** the served copy has room (686,006 bytes at the build review on 529eb72; the source 1,079,619): measure before the pull request; stop at 800 KB.
- **Intel example (017):** delivery 2 changes the pilot chip's behaviour only on right-click / long press; the example's markers and notes are unchanged (none mentions tickers' presses). Delivery 1: not touched.

## 7. Reuse, don't add

| Mockup piece | The page's own | New on purpose |
|---|---|---|
| Fight rows' expand + row | `.pd-rw`, `.pd-rh`, `button.pd-exp`, `IT_CHEV` | the fight row's grid (5 columns; no existing grid fits) |
| Size switch, Fights \| Hulls | `.pd-seg` | — |
| Count capsules | `input.mys-sw[role=switch]`, `label.mys-use` | — |
| "Showing" chips (`.gd-act`, `.gd-chip`) | Feed filter chips `.it-fchips`, `.it-fc`, `.it-fc-x`, `.it-fc-all` | — |
| Hulls view rows | `.pd-cols`, `button.pd-row`, `.pd-kills`, `.pdk-more` | the Pilots column text |
| "Show N more corporations / classes" | `.sa-cmore` | — |
| Ship icons (`.gd-ico`) | `.sr-ico` (scan rail) | sizes 18/22/28 px as modifiers only if `.sr-ico`'s 24 px won't do |
| Strip facts, bars | `paAffOrgHtml`, `.pa-facts`, `.pa-bar`, `zkLinkHtml` | the strip's one-line layout |
| Strip's second row | `.pd-foot`, `.pd-hours`, `.pd-axis` | — |
| The group's list reader (B1) | `zkbPilotList` (generalized), `pdTrimLoss` | the group's kill trim |
| Ticker menu (delivery 2) | `.it-rp-menu`, `.it-rp-mh`, `.it-rp-btns` | the shared menu function (D17) |
| Tickers | `orgTickerHtml`, `fillOrgTickers` | — |
| Filter column sections, class rows, fleet rows, hull groups, the read | — | new: no existing filter column outside the map (the map's `.it-map-fb` are map controls, rule A, not panel rows) |

The build lists every class and function it adds in the pull request with why nothing existing fits (README "Reuse before adding").

## 8. Info text it touches

- **New** `CARD_INFO.gdossier` (and `CARD_NAMES.gdossier` "Group dossier"), within the panel rules and cap (`check_subtext`: 85 words open, 210 in all): what it shows; [Fights] the rule (D4); [Fleets they bring] (D6); [What they kill]; [Pilots and fits] (D12, D13); [Capsules] (D8); [How far back] (D5). The mockup's draft is 266 words: the build trims it to the cap and puts the fight rule's detail in METHODOLOGY.md (build review).
- `fleet` / `fkpilots` (the Fleet tab's panels): none (build review: neither says where a fleet comes from); the kill list's own heading does (`fkPicksHtml`, 4.9).
- `dossier`, `pilots`, `intel`: none (delivery 2 adds the right-click menu; if the `intel` panel lists what a ticker press does, add one clause; check its cap).
- `IT_EX_NOTES`: none.

## 9. DLA (`claude/reference/dla-planning-notes.md`)

- **2.3(c)** (no app may track "Player information or Player activity without the express knowledge and consent of such Player"; live text read 2026-12-02): the Group Analyzer combines **public killmails** about a group, read from zKillboard and ESI in the user's own browser, cached an hour as today, never sent anywhere or stored on a server, no other player's tokens. Same footing as the Pilot Dossier, which the owner approved for a year of a pilot's kills (049 Q2 "Yes, go ahead"); owner: suggestion accepted (D21). The share link carries only the group's public ID.
- **2.5** (reasonable use): 3–5 zKillboard lookups and a few ESI reads per group opened, through the existing gates and budget (`zkbFetch`, the 100 / 10 min budget); Read older one more; Open in the Fleet tab up to 50 ESI killmail reads (B2), cached.
- Branding, money, footer: not touched. Not legal advice; CCP decides 2.3.

## 10. Lookups

- Opening a group: zKillboard stats 1, losses 1, kills 1–3 (the mockup's 40-corporation alliance: 3); ESI: the group 1–2, the alliance's corporations 1, `/universe/ids/` 0–1, names in batches, ship types and groups (cached).
- Opening a corporation from its alliance: the same for it (its own lists).
- Open in the Fleet tab (B2): one ESI killmail read per kill of the fight not already read, at most 50, 5 at a time; no zKillboard lookup (fits on request, the Fleet tab's own budget rules).
- Fit ›: none (the trimmed loss keeps the victim's items); one ESI killmail read only for a list item zKillboard sent without its killmail.

## 11. Checks

- New `tools/page_checks/group_analyzer_check.py` with made-up groups only (the mockup's stand-in data shape: `mock_group.js`), at 1440 and 390, each case on a fresh page; its areas in `AREAS`, and the Group Analyzer's own area in `tools/check_picker.py` (REGIONS / PREFIX):
  - reading stops at 15 fights / a short page / Read older adds a page; the heading's span and "stopped at";
  - the lists are trimmed on arrival (B1): stored under `'t:'`, no whole killmail kept, a structure kill with 2,000 attackers kept small; nothing else takes a group item for a whole killmail;
  - fights: kills sharing 2 members within 3 h join; 1 member joins small kills; a loss joins its victim's fight; two losses to the same enemies join; kills 3 h+ apart don't; victims never link;
  - capsules: off by default and remembered; off removes pod kills/losses from every count; fights unchanged;
  - filters: a fleet type, a class, a hull, a size; AND; chips with × and Clear all; reset on another group;
  - the read's buttons filter; Fleets they bring excludes logistics/interdictors/command/covert/EAS as main hull;
  - a fight opens: hull groups closed (open with one hull), Open all; a pilot → Pilot Analyzer runs on that hull; Fit › → Fit Analyzer analyzes that loss's fit; Open in the Fleet tab → its killmails read (at most 50), its kills as picks grouped into fleets, heading names the group, Close returns;
  - corporations: 6 + Show N more; a press opens the corporation with the crumb back;
  - `#corp=` / `#alliance=` open the tab; the address shows the group's link;
  - Hulls view: Who flew it, Show all;
  - phone: Filters · N folds; 44 px; no sideways scroll; no page errors.
  - Mutants: the loss-victim join removed; the capsule filter removed; a filter not reset on a new group; the 15-fight stop removed; the trim skipped (whole lists stored).
- Delivery 2: `extension_check.py` cases (each new menu item and link, a selected plain name falling through pilot → corporation → alliance); `pilot_chip_check.py` (right-click and long press open the menu, a plain press still filters, Near You too); `system_analyzer_check.py` (the first line and corporation buttons); `pilot_analyzer` side panel names.
- The usual: `run_checks --auto` (since a copy of main), `check_ui_rules`, `check_subtext`, `check_card_names`, `csp_hash --write/--check`, `check_pii` with the names list, the served page size.

## 12. The owner's hand test (the build session gives the branch and local-server commands)

1. Group Analyzer, an alliance you know by name: the strip, the read, the column, 15 fights; the heading's span. A zKillboard alliance link (`zkillboard.com/alliance/<id>/`) and a corporation link work the same (UNVERIFIED rows: the link shapes, searching by name).
2. A fight with losses: Fit › opens that loss's fit analyzed; a pilot's name opens the Pilot Analyzer on that hull.
3. Open in the Fleet tab: its killmails read, the fight's kills to pick from in fleets; Close comes back.
4. A corporation from the column: its dossier, "In <alliance>" back.
5. Count capsules on and off; reload: it stays as you left it.
6. A phone (or a narrow window): Filters · N.
7. UNVERIFIED rows (the Sources table): `/page/2/` on an alliance list answers (step 1 with a busy alliance), stats fields for a corporation and an alliance (the strip's numbers match zKillboard's page), `/alliances/<id>/corporations/` (the corporation count matches), members and founded for a corporation.
8. Delivery 2: right-click a ticker in the Feed and in Near You; long press on a phone; the Pilot Analyzer's names; a System Analyzer group; the extension on a zKillboard corporation and alliance page and link, and a selected group name.

## 13. Where to look (main 529eb72)

`pdKillPage` ~13262, `pdTrimKill` ~11621, `pdTrimLoss` ~11642, `zkbPilotList` ~11652, `kmWhole` / `zkbWholeKm` ~11614, `pdFights` ~13292, `PD_*` ~13249 and ~11613, `pdHtml` ~13398, `pdRender` ~13593, `pdLoad` ~13667, `saOpenRow` ~24791, `saGroupHtml` ~24511, `SA_CORPS_SHOWN` ~24180, `SA_KM_MAX` ~24178, `getOrg` ~24232, `fillOrgTickers` ~24249, `zkbCachedJson` ~24324, `zkbGroupPath` ~24353, `paAffOrgHtml` ~26198, `paAffHtml` ~26204, `fkOpen` ~26424, `fkRender` ~26783, `fkGroupKills` ~26888, `fkGroupHulls` ~26915, `fkPicksHtml` ~26967, `fkClose` ~27015, `itPilotChip` ~29607, `itGrpPress` ~29621, `itKillPick` / `itOpenKills` ~29873, `itFlBarHtml` ~29979, `itRpMenuOpen` ~33920, `sharedKillLinkInit` ~34621, `whLinkOpen` ~36097, `setShareHash` ~13090, `switchTab` ~11127, `TAB_PANELS` ~11126, `TM_IDS` ~37312, `tmLayout` ~37324, `CARD_NAMES` ~3693, `CARD_INFO` ~3742, `runPilotFromLink` ~13063, `fetchKillmail` ~11755, `buildLossTally` ~13840, `fitToEftText` ~19510, `runFitAnalyzer` ~14171, `EXCLUDED_HULL_GROUP_IDS` ~11550, `sideAddNames` ~26065; `tools/check_picker.py`; `browser-extension/background.js`, `browser-extension/README.md`, `tools/page_checks/extension_check.py`.

## Built (075, v2026.12.03.1, branch `075-group-analyzer`)

- **As planned:** sections 4.1–4.11, with the build review's B1 and B2. The Group Analyzer's code is one block, `// ==== GROUP ANALYZER`, before the INTEL TABLES (so `sharedKillLinkInit` can call `gdOpenLink` for `#corp=` / `#alliance=`, 4.10).
- **The reader (B1):** `zkbPilotList` takes `o.trim` (a pilot's lists unchanged: `pdTrimKill` / `pdTrimLoss` as before); the group's kills are `gdTrimKill` (marked `tg`, which `kmWhole` refuses), its losses `pdTrimLoss`. `paAffEsi` takes its ESI kind (`'orgs'` for the group's records; a pilot's stay `'pilots'`).
- **Names as built:** the card is **Group Dossier** (`CARD_NAMES.gdossier`, Title Case like Pilot Dossier, not the plan's "Group dossier"); the filter sections read Show, Size, They bring, They kill, Corporations ›.
- **Errors:** GRP-01 (no such name), GRP-02 (zKillboard's group list failed), GRP-03 (no fight killmail could be read for the Fleet tab), GRP-04 (a loss's fit couldn't be built).
- **Info text:** `gdossier` new, 6 paragraphs within the cap; the fight rule's detail, the trim, the strip's sources and the handoffs in METHODOLOGY.md ("A corporation or alliance").
- **Fleet tab:** `fk.fromLabel` carries the group's name; `fkPicksFromHtml` says "in this fight" for the group's picks and "from Intel" for Intel's.
- **Check:** `tools/page_checks/group_analyzer_check.py` (made-up alliance, 8 corporations, 60 pilots, a 1,500-attacker kill; 1440 and 390; the handoffs; 5 mutants, all caught).
- **Sources after the build:** the `/page/N/` row: `roadmap/dossier-fights-plan.md` Z3 reads `page` as a list modifier in zKillboard's own API description, not tied to `characterID`; still UNVERIFIED for group lists until the hand test.

## Built (076, v2026.12.03.2, branch `076-group-analyzer-ways-in`)

- **Build review (2026-12-02):** every section 5 anchor found on `main` 0d91b1e. The owner's answers ("your recommendations are fine"):
  - The System Analyzer's NPC group gets no buttons.
  - In the row of small groups, each line's group opens, and so does its corporation after the "·".
  - Friendly's groups work as Hostile's.
  - A selected plain name is tried as a pilot, then an **alliance**, then a corporation (the Group Analyzer's search order; the plan said corporation before alliance).
  - The shared menu serves the ticker menu only; the map's and the Wormholes tab's menus are not moved onto it.
- **Near You has no tickers** (found while building): since layout D its rows show pilot names (`itNearRowHtml`), and an opened row shows the reports as typed (`itNearItemsHtml`). The plan's "Feed and Near You" came from `itGrpPress`'s Near You branch, a leftover. The ticker menu is the Feed's (reports and kills); the owner was told mid-build.
- **As built:**
  - `gdGoBtnHtml` (class `gd-go`, `data-gd-go`) and `gdGoPress` (one document listener in `gdInit`), used by the Pilot Analyzer's side panel (`paAffOrgHtml(…, go)`, `paAffOrgsHtml`) and the System Analyzer (`saGroupGoHtml`, the first line as a `sa-link`; `saCorpLinesHtml`, `saCorpNameHtml`). `gdOpenLink` takes a name.
  - The ticker menu: `itGrpMenu`, `itGrpHold*`, `itGrpEat` and `itGrpContext` on the Intel card. The shared menu: `ctxMenuOpen` / `ctxMenuClose` / `ctxMenuKey`, `.it-rp-menu.ctx-menu`. A scroll closes it only when its opener moved.
  - Selected names: `runPilotFromLink({name, fromSel})`, `gdPickIds` (shared with `gdFind`), `runFitCheck`'s `opts.ids`, `TOOL_NAME_MAX` 100, new error **SHARE-04**; SHARE-03's trigger text updated.
  - Extension 1.2.0: `eta-corp-link`, `eta-corp-page`, `eta-alliance-link`, `eta-alliance-page`; a selected group link; `MAX_NAME` 100.
- **Info text:** `aff` (press either name), `hostile` and `neutral` (a folded "[Group Analyzer]" line). `intel`: none (it doesn't describe ticker presses).
- **Checks:** `extension_check.py`, `pilot_chip_check.py`, `system_analyzer_check.py` and `affiliation_check.py` cases; 5 mutants, all caught.

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| zKillboard kill/loss lists for `allianceID` and `corporationID` (`/kills/…/`, `/losses/…/`, `pastSeconds`) answer with full killmails + `zkb` | The page already reads them (`zkbGroupPath` ~24353, the System Analyzer's evidence and kills); the list shape: repo `roadmap/dossier-fights-plan.md` Sources (rows Z1–Z4) | 2026-12-02 (code) | verified (in use) |
| `/page/N/` works on `allianceID` / `corporationID` lists, 200 a page | zkillboard.com/api/docs/ did not render for the session; the page uses `/page/N/` on `characterID` (`pdKillPage`) | 2026-12-02 | UNVERIFIED: hand test step 1 with an alliance busy enough for page 2 |
| zKillboard `/stats/allianceID/<id>/` or `/stats/corporationID/<id>/` carries `dangerRatio`, `gangRatio`, `avgGangSize`, `shipsDestroyed`, `shipsLost`, `iskDestroyed` | The page reads these fields for `characterID` (Pilot Analyzer side panel); groups not seen | 2026-12-02 | UNVERIFIED: hand test step 7 (the strip's numbers match zKillboard's group page) |
| ESI `/corporations/<id>/` and `/alliances/<id>/` (name, ticker; `member_count`, `date_founded`, `alliance_id`) | The page calls both (`getOrg` ~24232) for name and ticker; the other fields not read today | 2026-12-02 | name/ticker verified (in use); other fields UNVERIFIED: hand test steps 1 and 7 |
| ESI `/alliances/<id>/corporations/` lists an alliance's corporation IDs | Not used by the page; not read from ESI's spec (the sandbox can't read it, README "Working in this sandbox") | — | UNVERIFIED: hand test step 7 (the count matches the alliance's page) |
| ESI `POST /universe/ids/` returns `alliances` and `corporations` arrays beside `characters` | `index.html` `sideAddNames` ~26065 reads `corporations` and `alliances` from it for the typed Standings (since v2026.10.14.81; SIDE-02 when a name isn't found), through `saResolveNames` ~24290 | 2026-12-02 (code, build review) | verified (in use) |
| zKillboard group URLs `zkillboard.com/corporation/<id>/` and `/alliance/<id>/` | Not looked up; the extension's `character/<id>` pattern is in use | — | UNVERIFIED: hand test step 1 (delivery 1: the search's link, the strip's zK link) and step 8 (the extension) |
| Ship icons `images.evetech.net/types/<id>/icon?size=32` (or 64) | `index.html` ~11367 (the scan rail), in use | 2026-12-02 | verified (in use) |
| Capsule = group 29 | `index.html` ~11550 `EXCLUDED_HULL_GROUP_IDS` ( the page's own note: checked against CCP's data 2026-10-08) | 2026-12-02 | verified (in use) |
| DLA 2.3(c) text: no application used "as a means of tracking Player information or Player activity without the express knowledge and consent of such Player" | https://developers.eveonline.com/license-agreement (live page; no last-updated date shown) | 2026-12-02 | verified |
| Chrome `contextMenus` items with `targetUrlPatterns` / `documentUrlPatterns`, no new permission | In use by the extension (`browser-extension/background.js`) | 2026-12-02 | verified (in use) |
