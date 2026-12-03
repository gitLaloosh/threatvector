# Group Analyzer: a fight is one place, one burst (075 follow-up)

Status: BUILT 2026-12-03 as v2026.12.03.3 (build queue 077, branch `077-group-fights`, pull request #92; "Built (077)" at the end). Was: PLAN READY 2026-12-02 (research session), written against main 0d91b1e (v2026.12.03.1). QUEUED as build queue 077 on 2026-12-02 (`claude/build-queue/077-group-fights.md`; the owner: "yes"). Backlog: BUG "Group Analyzer: one "fight" swallows a whole day" in `areas/dscan-backlog-10.md`. No mockup (owner's choice). **Build after 076 is merged** (076, the Group Analyzer's ways in, is in build on branch `076-group-analyzer-ways-in` and also changes `index.html`).

## 1. What the owner asked

- [stated] 2026-12-02, with a screenshot of a live fight row (reference only, not kept): 6 h 40, one system "+40 systems", 224 pilots, 76 kills / 114 lost. "i'd like you to figure out how we avoid calling this many kills over this many systems, one fight."
- His answers 2026-12-02 (all the recommended option):
  - **Q1** "One place, one burst (Recommended)": a fight stays near the system where it started and ends after a quiet spell; a long roam shows as several fights.
  - **Q2** "30 min quiet, 1 jump (Recommended)": ends after 30 minutes with no new kill or loss; reaches at most 1 jump from its first system (wormholes: same system).
  - **Q3** "3 pages or a year (Recommended)": no fight count for a group's read; it still stops at 3 pages of 200 kills or a year back.
  - **Q4** "Group Analyzer now (Recommended)": the Pilot Dossier (`pdFights`) and the Fleet tab (`fkGroupKills`) are a later backlog item, not this delivery.
  - **Q5** "No mockup (Recommended)".
  - **Q6** "Yes, I'll run it first (Recommended)": he ran the check on the live page (section 3).
  - **Q7** (after the second check) "Yes, 3+ each (Recommended)": fights in the same system whose times overlap join, even with no pilots in common, when each has at least 3 kills or losses.
- This supersedes the Group Analyzer plan's (`roadmap/group-analyzer-plan.md`) D4 line "a lone hunter's kills within 3 hours are one fight (a roam)" and D5's "stop at 15 fights" for groups. Everything else in D4 (the pilot rule, a loss joining through its victim, losses to the same enemies, victims never linking kills) stays.

## 2. Why it happens (main 0d91b1e)

`gdFights` (~27291) joins any two items within `PD_FIGHT_GAP_MS` (3 h, ~13405) that share 2 of the group's pilots (1 when either has only 1–2), then any two losses within 3 h that share attackers. Where they happened never counts, and joins chain (union-find): A–B, B–C, C–D… For a big alliance a day of gangs, reshipped pilots, hunters and members dying to the same roaming hostile fleet becomes one fight. A shorter window or a jump limit on each link alone doesn't stop it: a roaming gang still walks the chain one step at a time (section 3).

## 3. The evidence

**Simulation** (`roadmap/group-fights-sim/`, README there; was the Project's `claude/roadmap/group-fights-sim/`): made-up days of a big null-sec alliance on the page's own stargate table (`INTEL_JUMPS`); 9 roaming gangs with reshipped pilots, a 150-pilot brawl, 15 hunters, ratters dying to 2 roaming hostile fleets, 3 in 10 engagements spilling across a gate. The "today" variant was checked equal to the page's `gdFights` on every day. 20 days:

| Rule | Fights a day | Widest | Fights reaching past 1 jump of their busiest system | Real engagements split |
|---|---|---|---|---|
| Today (3 h, anywhere) | 11 | 26 systems, 10.2 h | 116 | 0 |
| 30 min, anywhere | 42 | 24 systems, 8.3 h | 139 | 5 |
| 3 h, each link ≤ 1 jump | 45 | 22 systems, 10.2 h | 39 | 2 |
| Place and time only (no pilot link) | 39 | 5 systems, 8.6 h | 63 | 72 (and 357 fights mixing unrelated gangs) |
| **This plan** | **82** | **6 systems, 4.5 h** | **26** | **56 of ~2,490 (2.3%)** |

The widest under this plan is a start system and its neighbours; the 4.5 h is a gang fighting without a 30-minute break. Worst case speed: 800 kills + 200 losses in one system, 17 ms (today's `gdFights` 68 ms on the same data).

**His real data** (2026-12-02, the group in his screenshot, `console_check.js` on the live tab, counts only): today's rule 41 fights, widest 42 systems / 6 h 40 / 146 kills + 167 losses; this plan without the last pass 89 fights, widest 2 systems, about 1 h. `console_check2.js`: 3 pairs of fights in the same system at overlapping times (about 16:57–17:09 PT) with no pilot in common → the last pass (D4 below, Q7).

## 4. Decisions

| # | Decision | From |
|---|---|---|
| D1 | **Anchored fights.** Take the group's kills and losses (as `gdFights` takes them today) in time order. An item joins an *open* fight when (a) the fight's last item is at most `GD_FIGHT_GAP_MS` (30 min) before it, (b) its system is the fight's **anchor** (the system of the fight's first item) or a gate neighbour of it, and (c) it links to one of the fight's items from the last 30 min by today's rules: kill–kill and kill–loss by shared group pilots (2, or 1 when either has only 1–2; a loss's group pilot is its victim), loss–loss by shared attackers (2, or 1 when either had 1–2). Otherwise it starts a fight with its own system as anchor. A fight is closed once 30 min pass with nothing new. | Q1, Q2 |
| D2 | **Wormholes and unknown systems:** a system not in the stargate table (J-space, Thera and the other wormhole systems, anything not in `INTEL_JUMPS`) only matches its own anchor: `itNeighbours` (~28937) returns `[]` for it, so (b) is "same system". | Q2 ("wormholes: same system") |
| D3 | **An item that links to several open fights** joins the biggest (most items), and those of the others whose anchor is the biggest's anchor or a neighbour of it join it too. The others stay apart. | sim variant K (owner's Q2 rule; keeps a fight from stretching 2 jumps) |
| D4 | **Last pass: same system, same time.** After D1–D3, two fights with the same anchor whose time spans overlap (first to last item; touching counts) join, even with no pilots in common, when **each has at least `GD_FIGHT_JOIN_MIN` (3) kills or losses** (capsules included: fights form from every kill, D8 of the Group Analyzer plan). Repeat until nothing joins. Neighbouring systems never join this way. | Q7 |
| D5 | **The group's read stops at 3 pages, a year back, a short page or a big page**: `gdStopWhy` (~27321) drops its `fights` line. Read older is unchanged. The Pilot Dossier keeps its 15-fight stop (`pdStopWhy` ~13802, not touched). | Q3, Q4 |
| D6 | The rows' list still shows `PD_FIGHTS` (15) fights first with its "Show more" (`gd.shownF`), unchanged: that's paging, not reading. | not asked (no change) |
| D7 | **The other 3-hour uses in the Group Analyzer use the new gap:** losses kept inside the span the kills cover (`inSpan`, ~27458: from `GD_FIGHT_GAP_MS` before the oldest kill read) and the oldest fight's "may be cut off" (`o.cut`, ~27530: its first item within `GD_FIGHT_GAP_MS` of the oldest kill read). | follows from Q2 (the same window everywhere in the tab) |
| D8 | Only the Group Analyzer changes. `pdFights`, `fkGroupKills`, `PD_FIGHT_GAP_MS` and the Pilot Dossier's texts stay as they are (later backlog item "Pilot Dossier and Fleet tab: fights chain the same way"). | Q4 |

## 5. Where to look (main 0d91b1e)

- `gdFights(kills, losses)` ~27291: replace its body with D1–D4; keep its name, inputs and output (a list of fights, each a list of `{k, t, loss}`), so `gdBuild` (~27455) and `gdStopWhy` need no other change. Return fights in any order (`gdBuild` sorts).
- New constants beside the Group Analyzer's own (~27222): `GD_FIGHT_GAP_MS = 30 * 60 * 1000`, `GD_FIGHT_JOIN_MIN = 3`. The 1 jump is "the anchor or one of `itNeighbours(anchor)`" (no constant needed; a `Set` of an anchor's neighbours kept per call so each is worked out once).
- `itNeighbours` (~28937) and `itGraphGet` (~28190): the page's stargate table, decoded once on first use. Use them, not `itJumps` (its per-origin cache is cleared past 20 origins, and a read has many anchors).
- `gdStopWhy` ~27321: remove `if(gdFights(kills, []).length > PD_FIGHTS) return 'fights';` (D5). `gdOpen`'s read loop (~27403) then calls it without needing the kills; keep the argument or drop it, the builder's choice.
- `gdBuild` ~27458 (`inSpan`) and ~27530 (`o.cut`): `PD_FIGHT_GAP_MS` → `GD_FIGHT_GAP_MS` (D7).
- `gdHeadCtxHtml` ~27830: its full text "Read from zKillboard until ${PD_FIGHTS} fights, a year back or …" → "Read from zKillboard until a year back or ${PD_PAGES} pages of ${PD_PAGE_N} kills, whichever came first: …" (rest unchanged).
- The sim's `anchored()` in `roadmap/group-fights-sim/rules.js` (variant K + `sameSys`) is a working model of D1–D4 to compare against; it isn't page code (it uses `itJumps`; the page should use `itNeighbours`).
- Related, not in this delivery: the backlog item "Group Analyzer: leave out losses to NPCs" (also `areas/dscan-backlog-10.md`) changes what goes into `gdFights`. Whichever is built second keeps both: NPC losses dropped before `gdFights`; an NPC loss has no player attackers, so it never joins by the same-enemies rule anyway.

## 6. UI rules it touches

No layout, control, class or colour changes; rows, filters and the strip look as they do. Fights get smaller and more numerous, which the existing list already handles (15 shown, "Show more"). Checked against CLAUDE.md "UI rules", `check_ui_rules`, `check_subtext` (the info panel's cap: section 7), drawing cost (one pass per read, as today: `gdFights` runs in `gdMake`, never per redraw), phone (no change). Intel example: not touched (the Group Analyzer isn't in it).

## 7. Info text it touches

`CARD_INFO.gdossier` (~4016), 204 of `INFO_ALL_MAX` 210 words at the build (with 076 merged; the plan had counted 207); after the change 207:

- `[Fights]` → "[Fights] A fight stays within about 1 jump of where it began and ends after 30 quiet minutes. Kills join through 2 of the group’s pilots (1 for a kill with only 1 or 2), losses through their pilot or the same enemies; fights in one system at once are one." ("about": the build review, the owner "yes"; D3 can join a fight anchored next door, whose own kills may sit a second jump from the merged fight's first system.)
- `[How far back]` → "[How far back] A year back or 3 pages of 200 kills; Read older reads the next page. Losses: one page, inside the same span." (it said "As the {card:dossier}: until 15 fights, …", no longer true for groups).
- The head's ⓘ text (`gdHeadCtxHtml`, section 5).
- `METHODOLOGY.md` "A corporation or alliance (Group Analyzer, Group Dossier)" (line ~369): the read's stop (no fight count; losses from 30 min before the oldest kill) and **Fights** (the D1–D4 rule in its words).
- If 076 changes `gdossier` first, recount at the build (the cap is 210).

## 8. Reuse, don't add

No CSS. New: `GD_FIGHT_GAP_MS`, `GD_FIGHT_JOIN_MIN` (the Group Analyzer's own window; `PD_FIGHT_GAP_MS` stays the Pilot Dossier's). `gdFights` is rewritten in place, not added beside. Reused: `itNeighbours`, `itGraphGet`, today's link rules (written once inside `gdFights`, as now).

## 9. Checks

`tools/page_checks/group_analyzer_check.py` (its made-up alliance; systems in `SYS`, ~67: 1DQ1-A and NOL-M9 are 6 jumps apart, Turnur and Amamake 7, by the page's table). Add gate-neighbour systems to `SYS` as needed (the builder picks real neighbours from `INTEL_JUMPS`) and a J-space system.

- **Changed cases:**
  - F3 "a solo roam, 2 kills 50 min apart" (Amamake → Turnur): now **two fights** (more than 30 min apart and 7 jumps). Keep it as the roam case with that expectation, and add F3b: one pilot's 2 kills 20 min apart in neighbouring systems → one fight (1 shared pilot joins kills of 1–2).
  - F4 "two losses to the same 3 enemies, 40 min apart": now two fights. Move the second to 20 min after the first so it still checks "losses to the same enemies join".
  - The read: the filler (40 Hurricane gangs) no longer stops page 1 at "15 fights"; the read goes on to page 2 (short: "all their kills"). Rework the "stopped at 15 fights" case to "the read doesn't stop for fights" and keep Read older covered (e.g. 3 full pages then "stopped at 3 pages", Read older reads page 4).
- **New cases:**
  - A roam that walks: one gang's kills every 15 min through 4 systems in a line (each the next one's neighbour): fights never reach past 1 jump from their first system (2 or more fights).
  - A 4-hour brawl in one system with a kill every 10 min: one fight.
  - A quiet spell: the same gang's kills 40 min apart in one system: two fights.
  - The last pass: two fleets of the group in one system at overlapping times, no pilot in common, 3+ kills each → one fight; the same with one side having 2 → two fights; the same in neighbouring systems → two fights.
  - Wormhole: two kills by the same pilots 10 min apart in two different J-space systems → two fights; in the same J-space system → one.
  - The worst case's speed: 800 kills + 200 losses in one system build in well under a frame budget's worth on the check machine (the sim: 17 ms).
- **Mutants, each must fail:** the anchor test removed (any distance); the 30 min window back to 3 h; the last pass removed; the last pass without the 3-each minimum; the loss-victim join removed (kept from today).
- The 15-fight-stop mutant goes (that stop is gone for groups).
- The usual: `run_checks --auto`, `check_ui_rules`, `check_subtext` (the cap), `check_card_names`, `csp_hash --write/--check`, `check_pii` with the names list, the served page size.

## 10. Hand test (owner)

In your clone's folder (`git status` first: uncommitted changes can stop `git switch`):

```
git fetch origin
git switch 077-group-fights
git pull
python -m http.server 8000        # on Windows: py -m http.server 8000; then open http://localhost:8000/
# afterwards:  Ctrl+C, then  git switch main  and  git pull
```

1. Group Analyzer → the group from his screenshot. A fight row covers its first system and the systems next to it (its "+N systems" are next door), now and then one jump more; the long fight is now many rows. The fight from about 16:57–17:09 PT on 2026-12-02 (check 2's three pairs) is one row.
2. The heading's ⓘ: "until a year back or 3 pages…", no "15 fights". A big group reads 3 pages (status "page 2…", "page 3…").
3. A small corporation that rarely fights: still a sensible list; Read older still works.
4. A wormhole corporation: fights stay in one system each.
5. The ⓘ panel's Fights and How far back paragraphs read as section 7.
6. The Pilot Dossier on any pilot: unchanged (its fights and "15 fights" stop as before).

## 11. DLA

Not touched: the same public killmails, read the same way, grouped differently in the user's own browser. Nothing new is stored, combined, shared or sent.

## 12. Page size

A rewrite of one function plus two constants and text changes: a few hundred bytes served. The served copy was 686,006 bytes at 075's build review (529eb72); measure before the pull request; stop at 800 KB.

## Sources

Sources: none (no outside facts). The jump test uses the page's own stargate table (`INTEL_JUMPS`, already in the page); the rule's numbers are the owner's decisions (section 1); the evidence is the simulation and his run of the console checks on his own browser (section 3).

## Built (077)

v2026.12.03.3, branch `077-group-fights`, pull request #92 (build queue 077), against main c4715fe (076 merged). Line numbers above are 0d91b1e's; 076 moved them about 50 lines down.

- **As planned:** `gdFights` rewritten in place with D1–D4 (`itNeighbours` per anchor, cached per call); `GD_FIGHT_GAP_MS`, `GD_FIGHT_JOIN_MIN` beside it; `gdStopWhy(pages)` without the fight count (the argument dropped); `inSpan` and `o.cut` on `GD_FIGHT_GAP_MS`; the head's ⓘ; `CARD_INFO.gdossier` [Fights] and [How far back]; METHODOLOGY.md.
- **Differed from the plan, at the build review (the owner: "yes"):** the info text says "within about 1 jump" (section 7) and the hand test's step 1 no longer promises "+1 system" at most (section 10): D3 can bring a merged fight's kills a second jump from its first system. On the research simulation the page's own `gdFights` gives 82.1 fights a day, widest 6 systems / 4.5 h, and 4 fights in 20 days reaching past 1 jump of their first system.
- **Also:** `gdOlderHtml` no longer looks for the 'fights' stop (a group's read can't stop there now).
- **Checks** (`group_analyzer_check.py`): F3 two fights; F4's second loss 20 min after the first; the filler 130 gangs (3 full pages, "stopped at 3 pages", Read older reads page 4). The rule's cases in a new `s_rule`, `gdFights` called on made-up items in a line of 4 real systems from the page's table and two wormhole systems (F3b, "one pilot's 2 kills 20 min apart next door", is there, not in the made-up alliance), plus "a kill linking two nearby fights joins them" (D3). The worst case built in about 1 ms on the check machine (limit 150 ms). Mutants as section 9, all caught.
- The simulation moved to `roadmap/group-fights-sim/`; its `make_bits.py` also writes the 077 constants (README there).
- LESSON #187 (joining pairs chains: limit the group, not the link).
