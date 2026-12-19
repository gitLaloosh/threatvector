# Group Analyzer fixes: losses to NPCs left out, the Count capsules double build (build plan, 2026-12-12)

> **Status:** BUILT (v2026.12.19.1, branch `104-group-analyzer-fixes`; see "Built" at the end). Was QUEUED as build queue **104** (`claude/build-queue/104-group-analyzer-fixes.md`) 2026-12-12 at the owner's "yes"; build after 097. Research session, from `main` 2b4241b; groundwork by a helper of the session (a copy of it), zKillboard's rule and the page's trim re-checked by the session. Decisions D1–D4 answered 2026-12-12 (section 4). check_plan_sources 0 problems. Backlog: "Group Analyzer: leave out losses to NPCs" (`areas/dscan-backlog-10.md`), "BUG … toggling Count capsules while Read older runs builds the dossier twice" (`areas/dscan-backlog-11.md`). Line numbers approximate.
> **No mockup:** counts change and the Group heading's hover gains a few words.
> **Build review 2026-12-18 (build session, on main 872adea; the owner: "yes"):** two corrections, marked "(review)" below: the fallback copies zKillboard's rule exactly (1.1), and a build that was overtaken doesn't draw (2). Sources re-checked 2026-12-18, unchanged at zKillboard 9d724da0.

## 1. Losses to NPCs (decided 2026-12-02: "Group Analyzer only", "Always (Recommended)", "Its own item (Recommended)")
- **zKillboard's flag:** `cron/3.queueProcess.php:167` sets `npc = isNPC($kill)`; `isNPC` (597–613) is false as soon as an attacker has a characterID above 3,999,999 or a corporationID above 1,999,999 (a player corporation counts as a player, so a loss to a player structure with no pilot is not an NPC loss). The list items carry it (`classes/Feed.php:57`).
- **The page drops it:** `pdTrimLoss` (~12025) rebuilds `zkb` as `{hash, totalValue}`; `zkbStub` (~12001) the same; `gdResolve` then trims the ESI killmail with the stub's `zkb`.
- **Build:**
  1. `pdTrimLoss` keeps `zkb.npc`; when zKillboard didn't send it, the trim works it out from the whole attacker list by zKillboard's rule exactly (review: not "no attacker with a `character_id`": an NPC character's id is 3,000,000–3,999,999, so a player is an attacker with `character_id` > 3,999,999 or `corporation_id` > 1,999,999; and zKillboard's first line, a victim with no character in an NPC corporation, is NPC).
  2. `zkbStub` keeps `npc` when present (stubs are resolved through ESI, so the computed flag is exact there).
  3. Reading a copy stored without the flag (kept at most an hour under `'t:'` + the address): the same rule on its kept top 20 attackers (a player ranked below them would be missed: rare, an hour at most). An older page ignores the field: safe both ways.
  4. **One filter** in `gdBuild` (~27830) where `lossesRead = allLosses.filter(inSpan)` (~27834) is made: NPC losses left out. Everything counts from that array: `gdFights`, `f.losses` / "Their losses here", ISK lost, the Hulls view, pilots lost, usual systems, the heading's `nLosses`, `nPods`, the span. The strip's all-time numbers (`gdStats`, zKillboard's own) stay as given.
  5. The Pilot Dossier shares `pdTrimLoss`: it gets the field, nothing reads it.
  6. **Hover (D1):** the Group heading's hover (`gdHeadCtxHtml` ~28160) gains ", N to NPCs left out" when N > 0.

## 2. The Count capsules double build
- **Reproduced 2026-12-12** (helper's page check on `group_analyzer_check.py`'s made-up alliance: 3 pages read, page 4 and `/universe/names/` held back, Read older pressed, Count capsules toggled during "Reading…"): when the capsule build answers last, `gd.d` shows **600 kills, 127 fights** (should be 673, 141), the heading says "stopped at 3 pages" beside "(4 pages read)", and **the Read older button comes back**; pressing it reads page 5 (one extra zKillboard request). The other order is right. Trigger: any slow `/universe/names/` answer (each `gdBuild` sends one, uncached).
- **Fix (D3), tested on a copy:** in `gdMake` (~27820) `const mk = gd.mk = (gd.mk || 0) + 1;` at the start; after `gdBuild`, `if(gen !== gd.gen || mk !== gd.mk) return;`. The newest build wins and reads `s.kills`, `s.stop`, `gd.pods` as they are by then. `mk: 0` goes into the `gd` literal (086's "state stays inside gdDossier" lint keeps passing). Both orders then give 673 / 141, no button.
- **(review) The overtaken build doesn't draw:** `gdMake` returns whether its build was kept; `gdReadOlder` still clears `gd.older`, and `gdPodsSet` / `gdReadOlder` skip their redraw when theirs was dropped (the newer build's caller draws), so the older numbers and the Read older button don't flash back meanwhile.

## 3. Riders (owner 2026-12-12: hold 097's extras "for the next delivery", and the font)
- **Font:** [stated] "Drop it from the font list (Recommended)": `--sans:'Space Grotesk', 'Segoe UI', Arial, sans-serif;` (~122) → `'Segoe UI', Arial, sans-serif` (Space Grotesk was never loaded: no @font-face; what users see doesn't change). Not in UI rule terms a change; layout checks unaffected.
- **"EVE standings" expander:** decided 2026-11-12 ([stated] "just title it "EVE standings" and allow it to be expanded or collapsed. no need for logic to change the title based on the state."): `button.sa-link.side-eve-open` (~26454) says "See EVE's standings"/"Hide EVE's standings" today → one label "EVE standings" with Intel's chevron (`IT_CHEV`, turned by `aria-expanded`), the site's expander look (`.pd-more` family, 44 px on a phone), focus kept through redraws (LESSON #119); `check_ui_rules` rule 6 counts it; `profile_check` / the standings check updated. Mockup: none planned (his description is the design); ask the owner at the build review if unsure. **If 097 has moved this panel, the build follows 097's markup.**
- **Not here:** the pilots tag over long names is replaced by 099's pilots tab (`shDrawPilots` goes, wh-map-look plan section 3); the `sso_game_check` flake is re-judged after 097 (which rewrites that check).

## 4. Decisions (2026-12-12, multiple choice; each the recommended option)
- **D1 NPC count:** [stated] "Hover only (Recommended)".
- **D2 Player structures:** [stated] "Count it, as zKillboard does (Recommended)".
- **D3 Race fix:** [stated] "Newest build wins (Recommended)".
- **D4 Count capsules in the Pilot Dossier:** [stated] "Separate later item (Recommended)" (its own questions first: default, shared key, the System Analyzer's hull pick, the `dossier` info cap at 210/210).

## 5. Info text
- **`gdossier`** (208 of 210): "[How far back] … Losses: one page, inside the same span." → "… Losses to players only: one page, same span." (209).
- **METHODOLOGY.md** "A corporation or alliance" (How far back ~376, Kept small ~380): "losses where zKillboard finds no player among the attackers (its NPC rule) are left out; a structure's kill counts."
- `side#eve` / profile panels: check after the expander change (the label words "See EVE's standings" if quoted anywhere).

## 6. UI rules it touches
One chevron (the expander, rule 6); 44 px on a phone; subtext unchanged; no new colours. Drawing cost: none. Stored data: `npc` beside `hash`/`totalValue` in trimmed losses (both ways safe).

## 7. Checks (`group_analyzer_check.py`, made-up groups)
- **NPC losses:** two losses with `npc: true` and NPC-only attackers (one alone, which would make its own fight; one inside a fight); one with `npc` absent and only a player-corporation structure attacker (must count); a stored copy without the flag through the fallback. Expect the fight's losses, `nLosses`, ISK lost unchanged, no new fight, the Hulls view without them, the hover's count. Mutants: no `lossesRead` filter; `pdTrimLoss` dropping `npc`; a fallback treating any pilotless attacker as NPC.
- **The race:** the held-page sequence: `gd.d.nKills` = kills read, `d.stop === gd.st.stop`, no Read older button, capsules counted. Mutant: the `mk !== gd.mk` test removed (reproduces 600 / 127).
- **Riders:** the expander (chevron, `aria-expanded`, fixed label, 44 px at 390); the font list has no Space Grotesk.
- Also: `check_subtext` (gdossier 209), the 086 lint, `check_html_sinks`, `check_ui_rules`, page size.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| zKillboard sets `npc = isNPC($kill)`; isNPC is false when any attacker has characterID > 3999999 or corporationID > 1999999 | zKillboard's own `cron/3.queueProcess.php` lines 167, 597–613 at 6cb0bc9, https://github.com/zKillboard/zKillboard (not a secondary source: zKillboard's own repository) | 2026-12-12 | verified |
| zKillboard's API list items carry `zkb.npc` | zKillboard's own `classes/Feed.php` line 57 at 6cb0bc9, https://github.com/zKillboard/zKillboard (not a secondary source: zKillboard's own repository) | 2026-12-12 | verified |
| zKillboard's flag and the fallback rule agree on real losses where a player ranks below the kept top 20 | none | 2026-12-12 | UNVERIFIED: the owner opens one real group and compares, in the console, the count of `zkb.npc` items with the fallback's count |

## Built (v2026.12.19.1, branch `104-group-analyzer-fixes`)
- As planned, with the review's two corrections. `kmNpc` (zKillboard's rule) and `kmNpcOf` (its flag where it came, else the rule on what was kept) are top-level; `pdTrimLoss` always stores `npc`, worked out from every attacker before the cut when zKillboard didn't send it; `zkbStub` keeps it when sent.
- `gdMake` returns whether `gd.d` is the newest build's (`gd.mkDone === gd.mk` for an overtaken one): the open, Read older and Count capsules callers draw only then.
- The EVE standings expander is `.pdk-more.pd-more.side-eve-open` around the button (the "Show N more hulls" look); `renderSidePanel` keeps the focus on the `data-sso` control pressed (`fkFocusBack`, reused).
- Also: `check_ui_rules.py` rule 11 (the font list names only fonts the page loads or system fonts) and rule 6 counts the new expander; the comment at `itSysWidths` no longer names Space Grotesk.
- Checks: `group_analyzer_check.py` `s_npc` (a second made-up alliance, losses B-G) and `s_race` (the name lookups held, both orders) with six mutants; `sso_standings_check.py` the expander. main 872adea fails both new cases (NPC losses counted; 600 kills / 127 fights).
