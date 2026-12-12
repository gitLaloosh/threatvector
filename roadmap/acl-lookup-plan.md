# Shared maps › Access list: see who a name is before adding it, and every member's corp and alliance

Status: **BUILT 2026-12-12, v2026.12.12.2, branch `093-094-colours-acl` (with 093, one pull request); see "Built" at the end.** Was: **QUEUED as build queue 094 (2026-12-11; `claude/build-queue/094-acl-lookup.md`, ORDER line: with the next item taken).** Research session, against main c517008 (v2026.12.11.3). Delivered with the next queue item the build session takes (the owner: "plan it and flag it for delivery w/ the next queue item taken"). Mockup `acl_lookup_mockup.html` (scripts `claude/roadmap/acl-lookup-mockup/`), 49 checks at 1440 and 390 px, 0 failed; check_pii not run (the mockup's data and scripts read by hand: made-up "Mk …" names only); check_plan_sources run on this file.

## Why
- [stated] 2026-12-11: "add a backlog item: shared maps > access lists > add player/corp/alliance > need suggestive text or a lookup so you can make sure the name you're about to submit is actually the person or org that you actually want to add. similar to the system search. make sense?"
- [stated] 2026-12-11 (screenshot of the map panel's access list, reference only): "pilots added to access lists need to include their corp/alliance as well to avoid mistakes."
- Today (main c517008): `shAclAdd` (~39591) sends the typed text to ESI's `/universe/ids/` (`resolveNamesToIds`) and adds the first exact, case-blind match at once, a character before a corporation before an alliance, with nothing shown first (a character and a corporation with one name: the character, silently). Each row on the list says only "Character", "Corporation" or "Alliance" under the name (`rowHtml` in `shAccessHtml`, ~39555).

## The owner's decisions
- No typing suggestions (they would need ESI's logged-in search and a new permission, `esi-search.search_structures.v1`, not registered on either app): the lighter option. [stated] (of "keep exact names, but before anything is added, show who it matched: portrait, corp or alliance, and ticker. If a name matches more than one, you pick the right one.") "this sounds good."
- When the lookup runs: "After typing stops (Recommended)".
- What the preview shows: "Pictures + names + tickers (Recommended)".
- Same name across kinds: "Show each, you pick (Recommended)".
- Mockup: "Yes, a small one (Recommended)".
- A character row: "[CORP] Corp name ‹ALLY› (Recommended)".
- Corporation and alliance rows: "Yes, show their alliance (Recommended)".
- The list's search: "Names, corps and alliances (Recommended)".
- Delivery: "plan it and flag it for delivery w/ the next queue item taken" (its queue file's ORDER line: build it in the same pull request as whichever item is taken next).

Beyond his answers (shown in the mockup; the build session raises any it disagrees with):
- Tickers in the page's own form, `[CORP]` and `<ALLY>` (as `fillOrgTickers` writes them), not ‹ ›. Confirmed at the build review, [stated] 2026-12-12: "like the rest of the page please".
- In the preview only, the second line starts with the kind ("Character · …", "Corporation · …"; an alliance's reads "Alliance <TICK>"), since that's where a character and a corporation of one name sit side by side. List rows don't repeat the kind (portraits are square, logos round; the kind word stays in the row's hover).
- Enter or Add pressed before the lookup has answered looks it up at once and shows who it is; it doesn't add. The next press adds. So nothing is ever added unseen.

## What to build (index.html; line numbers from main c517008)

**D1. The lookup after typing stops.** Typing in the Add field (`[data-sh-add]`, the panel's `input` listener ~39651) keeps `sh.addName` and, 500 ms after the last keystroke (`SH_LOOK_MS`), looks the name up once: `resolveNamesToIds([name])`, then every exact, case-blind match kept, characters first, then corporations, then alliances (ESI also answers near matches: the page's note at ~29449). Each new keystroke clears the preview and turns Add off at once; an answer that comes back after the text changed is dropped (a generation counter, as `gd.gen`). The same name typed again in the page's life uses the answer already had (an in-memory map), so no second request. Nothing is looked up for an empty field.

**D2. The preview.** Under the field, one row per match, drawn like a member row (the `.sh-mem` look) but as a button (`.sh-hit`, `aria-pressed`): portrait or logo (`shAvHtml`), name, and the second line (D4) with the kind first. A match already on the list shows its role icon (`shRIconHtml`, `.sh-role`, as the rows). One match is picked by itself; two or more: none picked, and Add stays off until one is pressed. Pressing a match picks it and moves the focus to Add. The line under it (the field's note, `.wh-note`): nothing extra for one new match; "N share this name: pick the one to add."; "Already on the list as Member: Add gives the role picked."; no match: "No character, corporation or alliance is named “X”. Names must match exactly; a ticker isn’t a name." (`.sh-err`, role alert); while waiting: "Looking up…"; before anything: "Type the exact name: who it is shows here before it’s added." plus today's "Admin and Manager are for characters only." for Admins. The field's placeholder: "Exact name: character, corporation or alliance".

**D3. Adding.** Add is disabled until a match is picked (`shDisHtml(!sh.pick)`, title "Shows who it is first"). `shAclAdd` adds the picked match only (today's role refusal for a corporation or alliance as Admin/Manager stays, worded as today); after an add the preview clears and today's confirmation line, picked row and kept focus follow as now. Enter in the field: as D1's last bullet above (before the answer: look up and show; with a pick: add). The + icon (`addm`) opening or closing the field clears the preview.

**D4. Every member's corp and alliance.** The row's second line (today the kind word) becomes:
- a character: `[CORP] Corp name <ALLY>` (no alliance: `[CORP] Corp name`);
- a corporation: `[TICK] <ALLY> Alliance name` (no alliance: `[TICK] No alliance`);
- an alliance: `Alliance <TICK>`.
Until its lookups answer, or if they fail, the row keeps the kind word. One line, cut with … (`.sh-sub`); the kind word in the hover (`title`).
Where it comes from, when the list is drawn (`shAclNames` starts it, beside the names it already fetches):
- characters: ESI's `/characters/affiliation/` through the page's `saAffiliation` (1000 ids a request);
- corporations: their record through `paAffEsi('/corporations/<id>/', 'corporationinfo:<id>', 'orgs')`, the Group Analyzer's own key, kept an hour in IndexedDB `orgs`;
- names and tickers of those corporations and alliances: `getOrg` (kept a week), at most 6 at a time (`analyzeChunks`).
Kept in memory (`sh.aff`, `sh.org`) for the page's life: a member who changes corporation shows the new one after a reload. Never sent to the shared-map server and not stored anywhere new. The preview (D2) uses the same lookups and fills the same maps.

**D5. The list's search** (`[data-sh-q]`, shown past 8 entries) matches a member's name, its second line (tickers included) and its corporation's and alliance's full names. Placeholder "Find by name, corp or alliance"; the no-hit line "No member’s name, corporation or alliance has “X”."

**D6. One table of kind words** `SH_KIND` (replaces the two inline copies in `shNm` and the row).

The mockup's `patch.py` (Project `claude/roadmap/acl-lookup-mockup/`) is a working version of D1–D6 on main c517008 (each replacement matches once): use it as a guide, not as the build (names may need to suit `check_html_sinks` and the reuse pass).

## Stored data, both ways
Nothing new stored and no key changes. The corporation records go into IndexedDB `orgs` under the key the Group Analyzer already writes (`corporationinfo:<id>`), with the same shape. Older pages ignore nothing new. The shared-map server is untouched (no new message; the access list still sends `{t: 'acl', kind, id, role}`).

## Requests (2.3(e), 2.5: request gates)
All through the page's existing helpers and `esiFetch` gates; no new route, no new kind. Per typed name: one `/universe/ids/`, then at most one affiliation request, one corporation record per corporation match, and `getOrg` for tickers (mostly cached). Per list: one affiliation request per 1000 characters, one record per listed corporation (cached an hour), one `getOrg` per distinct corporation/alliance (cached a week). A typed name repeated in the page's life asks nothing. These count on the header's ESI gauge as today's lookups do. `check_request_gates.py` should pass unchanged (no new `fetch` site); the build confirms.

## UI rules it touches
- **One text field, one close button, one chevron:** the existing field and panel; no new field. The preview rows are buttons inside the panel's body, not inside another button (no button in a button).
- **Short subtext:** the note under the field is one short line at a time; the how is in the info text. `check_subtext.py`.
- **Colour tokens only:** the hit rows reuse the member row's colours (`--panel-2`, the picked row's cyan mix and inset line).
- **Phone:** hit rows at least 44 px (the existing `.sh-mem` 44 px rule now covers `.sh-hit`); no sideways scroll at 390 px (mockup checked: 44 px, none).
- **Drawing cost (LESSON #120):** no timer besides the one 500 ms wait after typing; redraws go through `shPaintPops`, which redraws only when the panel's HTML changes.
- **Standing icon, tags, Intel example:** not touched (no Intel change).
- No conflict found.

## Reuse, don't add
| Mockup piece | The page's own |
|---|---|
| Match rows' look | `.sh-mem` (one rule now `.sh-mem, .sh-hit`; `.sh-mem.on, .sh-hit.on`; the phone's 44 px rule) |
| Portrait / logo | `shAvHtml` |
| Name and second line | `.sh-mn`, `.sh-nm`, `.wh-note` |
| Already-on-the-list icon | `.sh-role` + `shRIconHtml` (as the rows) |
| Notes and errors | `.wh-note`, `.sh-err`, `.sh-done` |
| Add off | `shDisHtml` |
| Name lookup | `resolveNamesToIds` |
| Corp and alliance of characters | `saAffiliation` |
| A corporation's alliance | `paAffEsi` with the Group Analyzer's `corporationinfo:` key |
| Names and tickers | `getOrg`, `analyzeChunks` (6 at a time) |
| New on purpose | `.sh-hit` (the row look on a button: border, width and text-align reset), `.sh-hits` (the column), `.sh-sub` (a one-line second line; `.sh-nm` has the cut but is the bold heading colour); `SH_KIND`; `shAffFill`, `shAclAff` (the list's lookups, beside `shAclNames`), `shOrgTk` / `shOrgNm` (text, not `fillOrgTickers`' DOM placeholders, which `shPaintPops`' rebuilds would wipe), `shSubText`, `shFindText`, `shAddReset` / `shAddKey` / `shAddType` / `shAddLook` / `shHitsFor`, `shHitsHtml`, `shAddNoteHtml`; state fields `hits`, `hitFor`, `pick`, `look`, `lookGen`, `lookT`, `aff`, `org`, `affBusy` |

## Info text it touches
- `CARD_INFO["whmap#shared"]` (169 of 210 words on main; build queue 092 brings it to about 193): [Who's on the list] gains "Add shows who a name belongs to before adding it." (9 words). If 092 is built first and the total would pass 210, leave it out and say so in the pull request. The build re-counts with `check_subtext.py`.
- The field's own note line changes as D2 (today: "Found by its exact name, as EVE’s own search does.").
- Nothing else names the Add field's behaviour (searched `CARD_INFO` for "exact name", "Add members", "access list").

## Checks (`tools/page_checks/shared_map_check.py`, the real server under node)
Its ESI stand-in (`esi()`, ~104) learns `/characters/affiliation/` (POST), `/corporations/<id>/` and `/alliances/<id>/` (made-up "Mk" records, tickers, one corporation with no alliance), and a second made-up name shared by a character and a corporation; it counts `/universe/ids/` requests and can delay one answer.

Changed cases: today's case 7 types and presses Enter at once (`fill` then Enter), expecting the add. Each such add now waits for the preview (one match picked) before Enter or Add; one case keeps the immediate Enter and checks it adds nothing and shows the match.

New cases:
1. No `/universe/ids/` request while typing; one after the pause; the same name again in the page's life: none.
2. One match: shown with portrait, name and "Character · [CORP] Corp name <ALLY>", picked, Add on; Enter adds it as the role picked.
3. A character and a corporation with one name: both shown (character first), none picked, Add off; Enter adds nothing; pressing the corporation picks it; Add adds the corporation, not the character.
4. Typing on clears the preview and turns Add off before any answer.
5. A slow answer for one name that arrives after the field changed to another is ignored (the delayed stand-in).
6. Already on the list: its role icon and the line; Add with another role changes it (today's "was on the list already" confirmation).
7. No match: the line (role alert), Add off.
8. Rows: a character, a character with no alliance, a corporation, a corporation with no alliance, an alliance, each with its second line; with the affiliation stand-in answering 500, rows keep their kind word and nothing errors.
9. Search: a corporation ticker finds its members; an alliance's full name finds its members and its corporations.
10. The socket carries nothing new: only `acl` messages for adds (no lookups sent to the server).
11. At 390 px: match rows at least 44 px, no sideways scroll.

Mutants (each must fail a case): Enter adds without a preview (old behaviour) → 2/changed case; the first match picked on two or more → 3; no generation check → 5; stale preview kept after typing → 4; the search on names only → 9; the second line always the kind word → 8.
The usual: `run_checks.py`, the served-copy checks, `check_html_sinks`, `check_request_gates`, `check_subtext`, `check_pii`, page size.

## Hand test (the build session gives the full steps, git and local-server commands included)
On the test map, as its Admin:
1. Open the map's panel: every character on the list shows `[CORP] Corp name <ALLY>`; a corporation its alliance; an alliance its ticker. Check two against the game (Show Info).
2. Press +, type a pilot's full name (lower case, to check the case-blind match), stop: the preview shows the right portrait, corporation and alliance; Enter adds it.
3. Type the name of a corporation that also exists as a character's name, if you know one: both show, none picked; pick one and add it. (If none is known, skip: the check covers it.)
4. Type a ticker: "No … is named"; type a name and press Enter at once: it shows who it is first, a second Enter adds.
5. Find box (list past 8 entries): type a corporation ticker.
6. Phone width: the preview rows and the second lines.

## DLA
- 2.3(c): only public affiliation (a character's corporation and alliance, a corporation's alliance) is shown, to the map's Admins and Managers, who already see the list; looked up live, kept in this browser's memory and the existing week/hour caches; nothing new is stored or sent to the shared-map server.
- 2.3(e), 2.5: requests through the existing gates and caches; one lookup per pause in typing, cached answers reused (see Requests).
- 9.5: no new personal data kept.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| ESI's public `/search/` was replaced by the logged-in `/characters/{character_id}/search/`, which needs `esi-search.search_structures.v1` (why the owner chose no typing suggestions) | secondary sources: CCP's developer blog "Simplify ESI Queries By Using /search/" (developers.eveonline.com/blog/simplify-esi-queries-by-using-search) and a Tripwire issue (bitbucket.org/daimian/tripwire/issues/513) | 2026-12-11 | UNVERIFIED: settled by ESI's own route list (esi.evetech.net's swagger refuses automated reads); the build uses no search route, so nothing in the code depends on it |
| `POST /universe/ids/` answers `characters`, `corporations`, `alliances` lists of `{id, name}`, and may include near matches | the page's own `resolveNamesToIds` (~11089) and its note at ~29449 (used since 2026-10); ESI's swagger refused automated reads | 2026-12-11 | UNVERIFIED: settled by hand test step 2 (the right match shown for a typed name) |
| `/universe/ids/` matches a name whatever its case | none checked (the code compares lower case on its side either way) | 2026-12-11 | UNVERIFIED: settled by hand test step 2 (a name typed in lower case is found) |
| `POST /characters/affiliation/` answers `character_id`, `corporation_id`, `alliance_id` (when in one), at most 1000 ids a request | the page's own `saAffiliation` (~24703) and its readers (~29455, ~14160); ESI's swagger refused automated reads | 2026-12-11 | UNVERIFIED: settled by hand test step 1 (rows show the corporations and alliances the game shows) |
| `GET /corporations/{id}/` includes `alliance_id` when the corporation is in an alliance | the page's Group Analyzer reads it through `paAffEsi` (`gdFacts`, ~27717); ESI's swagger refused automated reads | 2026-12-11 | UNVERIFIED: settled by hand test step 1 (a corporation row shows its alliance) |
| A character and a corporation (or alliance) can share one name | none checked | 2026-12-11 | UNVERIFIED: settled by hand test step 3 if a real case is known; the code shows every match either way |
| The scope `esi-search.search_structures.v1` isn't registered on either Threat Vector app | the Project doc claude/reference/eve-sso-apps.md (the owner's portal record, 2026-11-07) | 2026-12-11 | verified against that record |

## Built (2026-12-12, v2026.12.12.2)

- Reviewed against main 58583c7 (v2026.12.12.1): 092 hadn't touched the access list; every replacement in `patch.py` still matched once; `whmap#shared` was 192 words, 201 with the new sentence (cap 210), so the sentence went in.
- The owner at the build review, on `<ALLY>` against the ‹ALLY› he had picked: "like the rest of the page please".
- Built from `patch.py` with these differences:
  - `shAffFill` catches a failed affiliation lookup itself, so corporations still get their alliance line when characters can't (the plan's case 8).
  - `shAclAff` runs again when the list changed while its lookups were running (`sh.affMore`): another Admin's add during a lookup no longer waits for the next list change (raised at the review).
  - The line under the field is two templates (the alert one and the plain one) rather than a conditional attribute, for `check_html_sinks`.
- Checks: `shared_map_check.py`'s `acl_cases` (the plan's cases 1–11 and the changed case 7, plus the "list changed during its lookups" case), with seven mutants run against those cases only (`ACL_MUTANTS`; `--acl-only` runs just them); today's case 7 waits for who a name is (`acl_seen`) before Enter or Add. The stand-in ESI learned `/characters/affiliation/`, `/corporations/<id>/`, `/alliances/<id>/`, case-blind `/universe/ids/` and a name shared by a character and a corporation. The mockup's own 49 checks pass on the rebuilt mockup and on the built page with `mock.js`.
- Mockup: `Claude outputs/acl_lookup_mockup.html`, rebuilt from main c517008 with `roadmap/acl-lookup-mockup/` (`patch.py`, then `build_al.py`).
- Info text: `whmap#shared` [Who's on the list] gains "Add shows who a name belongs to before adding it."

