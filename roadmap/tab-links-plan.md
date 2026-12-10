# A link for each tab, plus Copy link (System dossier, delivery 3 of 5): build plan

> **Status: BUILT as 087** (v2026.12.10.1, branch `087-tab-links`; see "Built" at the end). Queued 2026-12-10 (the owner: [stated] "queue it"). Plan by the research session, 2026-12-09. Read against `main` 379d853 (v2026.12.09.1). Mockup: `Claude outputs/copy_link_mockup.html` (scripts in `roadmap/tab-links-mockup/`). Research behind it: the Project doc `claude/roadmap/system-dossier-research.md` (D1–D8, 2026-12-06). Panel review 2026-12-09 (2 helpers + critique). Backlog: "System dossier" in the project memory's `areas/dscan-backlog-11.md`. check_plan_sources: 0 problems (2026-12-09; again 2026-12-10 at the build review).
>
> **Build review, 2026-12-10** (build session, against 379d853: every line the plan names unchanged; the four MDN sources opened and confirmed). Two corrections, the owner: [stated] "go with your recommendations":
> - **R1** `opts.keepHash` stays: a run a link started doesn't clear the Pilot tab's link up front, only replaces it with `#pilot=<id>` once the pilot is known, so a link that fails inside the analysis (PILOT-01, zKillboard) stays, as 3.3 says. A typed analysis still clears it at the start. `TOOL_LINK_RE` goes (section 3.2).
> - **R2** Fleet opened from a dossier has no link of its own: the address is bare while the Fleet tab is in front, and the dossier's link comes back on Close (as the mockup does; check case 5 reworded).

## 1. Why, and what the owner decided

The owner, 2026-12-04: he wants a system dossier and a group dossier open at the same time, and asked the panel to "consider workflow, ability to share results, etc." On 2026-12-06 he chose:
- **D5** [stated] "Per-tab links + Copy link (Recommended)": each tab remembers its own link, and the address bar shows the tab in front (this fixes `#corp=` staying after you analyze a pilot). Each dossier gets a Copy link button. A system link carries `#system=<id>` only, and the receiver's browser reads it fresh.
- **D6** the build order: (1) J-space fixes (built, 084), (2) one state per dossier (built, 086), **(3) per-tab links + Copy link (this plan)**, (4) the system dossier with `#system=`, (5) the map right-click items.

Delivery 3 answers, 2026-12-09 (multiple choice; the panel's options):
- Back button: [stated] "Leave the site, as today (Recommended)". No history entries are added, and stepping back between dossiers would be a later item.
- Pilot link: [stated] "The pilot only (Recommended)", that is `#pilot=<id>` with no ship.
- Fleet: [stated] "Only the link it was opened from (Recommended)".
- Label: [stated] ""Copy link", old ones unchanged (Recommended)": the Fleet tab's and the loss ⋮ menu's "Copy share link" stay as they are.
- Mockup: [stated] "Yes, make a mockup (Recommended)".

## 2. What main does today (379d853)

- **`switchTab` writes no address** (11353–11363). Tab order: `TAB_PANELS` (11352). The page opens on Intel.
- **Every address write is `history.replaceState`.** The page has no `pushState` and no `popstate` listener. The writes are at 3832, 13335, 27286, 27524 and 37324.
  - `setShareHash(id, hash)` (13334) writes `#kill=<id>/<hash>`. `sharedKillmailRun` calls it (13366) after a zKillboard lookup, so the write can land after you've switched tabs.
  - `runFitCheck` (13421) clears the hash for a new pilot analysis, but only when `TOOL_LINK_RE` (13289: kill|zkill|pilot|pilotname) matches. **`#corp=` and `#alliance=` don't match, so they stay.**
  - `gdHashSet(g)` (27524) is the Group tab's `cfg.setLink` (28159). The dossier's `gdOpen` calls it (27593), after `switchTab` (27590).
  - `fkClose` (27286) clears a `#fleet=` link. `whLinkOpen` (37324) clears a `#wh=` link as soon as it has read it. `SSO_RET` (3832) takes SSO's answer out of the query string and keeps the hash.
- **Readers:** `sharedKillLinkInit` (35838–35866) reads the hash on load and on `hashchange`; the first match wins: `#fleet=`, `#zkill=`, `#pilot=`, `#pilotname=`, `#corp=`/`#alliance=`, `#kill=`. `whLinkOpen` reads `#wh=` later (38939), because that part of the script doesn't exist yet when `sharedKillLinkInit` runs (37320). Every reader calls `switchTab` before it writes anything: `runPilotFromLink` 13296, `runSharedKillmail` 13339, FLEET-01 35848, SHARE-02 35861, `gdOpen` 27590, `whLinkOpen` 37325.
- **Copy buttons today:**
  - the loss ⋮ menu's "Copy share link" (`shareLinkFor` 13330; handler 20632);
  - the Fleet tab's "Copy share link" (`fkShareLink` 27263; handler 27298);
  - the Wormholes Share popover's "Copy link" (`#wh=`, 34313 / 37291).

  The Pilot and Group dossiers have none.
- **The browser extension** (`browser-extension/background.js` 40–57, 69–75) opens a new browser tab with `#zkill=`, `#pilot=`, `#corp=`, `#alliance=` or `#pilotname=`. Nothing about the extension changes.

## 3. What to build

### 3.1 One address writer, and the tab in front
Next to `switchTab` (before any reader runs), add one small state and one writer:
- `const TL = {front: 'intel', links: {}}`, the link each tab last showed. It lives in memory only (see section 7).
- `tabLinkSet(tab, hash)` stores `hash` (or nothing) as `tab`'s link and, **only if `tab` is the tab in front**, writes it with `history.replaceState(null, '', hash || location.pathname + location.search)`. It keeps `location.search`, as `setShareHash` does today. It never writes when the address already says that hash.
- `switchTab(tab)` sets `TL.front = tab` and writes the tab's stored link the same way (the bare address when it has none).
- **A source rule:** after this delivery, `replaceState` appears only in `tabLinkSet`, `switchTab`'s write (through the same helper) and `SSO_RET`. `pushState` appears nowhere. The check in section 9 enforces it.

### 3.2 The writers, routed through it
| Today | After |
|---|---|
| `setShareHash(id, hash)` (13334; called at 13366) | `tabLinkSet('pilot', '#kill=<id>/<hash>')`; the function can go, or stay as a one-line wrapper |
| `runFitCheck`'s clear (13421, `TOOL_LINK_RE`) | `tabLinkSet('pilot', null)` at the start of every new analysis **except one a link started (`opts.keepHash`, kept: build review R1)**, then `tabLinkSet('pilot', '#pilot=<character.id>')` once the pilot is known (`currentCharacter = character`, 13436). Only one run at a time reaches that line (`isBusy('fitStatus')`); if the builder finds a way for an older run to land there late, guard it with a run counter. `TOOL_LINK_RE` goes (13421 is its only use on main). |
| `gdHashSet` as `cfg.setLink` (27524, 28159) | `cfg.linkOf(g)` (section 3.4); `gdOpen` calls `tabLinkSet(cfg.tab, cfg.linkOf(g))` |
| `fkClose`'s clear (27286) | `tabLinkSet('fleet', null)` before `switchTab(back)`. The tab it goes back to shows its own link again, so a fleet opened from a Group dossier gives `#corp=` back on close. |
| `whLinkOpen`'s clear (37324) | `tabLinkSet('wh', null)` before its `switchTab('wh')`, so the Wormholes tab has no link (a reload would ask to import again) |

### 3.3 Incoming links: stored for their tab before the switch
If `switchTab` showed a tab's stored link while that link was still empty, it would wipe the very link being read. To prevent this, **`sharedKillLinkInit`'s `go` stores the incoming hash as its tab's link before it hands over:**
- `#fleet=` → fleet;
- `#zkill=`, `#kill=`, `#pilot=`, `#pilotname=` → pilot;
- `#corp=` and `#alliance=` → group.

`whLinkOpen` does the same for `#wh=` and then clears it (3.2). The stored link is replaced once the subject is known (`#zkill=` → `#kill=<id>/<hash>`, `#pilotname=` → `#pilot=<id>`).

**A link that fails stays as it is, as today,** so a reload can try again: SHARE-01/02/03/04, FLEET-01, or `isBusy`'s early return at 13297, and (R1) a failure inside the analysis it started, such as PILOT-01 or zKillboard. A `#pilotname=` that turns out to be a corporation or alliance (`gdOpenLink`, 13305) clears the Pilot tab's link, because switching back to Pilot would otherwise show a name that isn't a pilot. A hash no reader claims (such as `#intel`) stays untouched at start-up: `sso_check.py:228` expects that, and nothing calls `switchTab` before the readers.

### 3.4 One link function per dossier
`gdDossier(cfg)` drops `setLink` and takes **`linkOf(g)`**, which returns the dossier's link or null:
- the Group tab: `g => '#' + (g.kind === 'alliance' ? 'alliance' : 'corp') + '=' + g.id`;
- delivery 4's copy in the Systems tab: `#system=<id>` (section 4).

The address (`tabLinkSet(cfg.tab, …)` in `gdOpen`) and Copy link both use it, so they can never disagree. The Pilot dossier uses the same idea outside `gdDossier`: `pd.charId ? '#pilot=' + pd.charId : null` (`pd`, 13501), or the `#kill=` link while a shared loss is on screen.

### 3.5 Copy link
- **Where:** in each dossier's head (`.pd-head`), just before its ⓘ (`infoBtnHtml`): the Group dossier's `gdCardHtml` (28023) and the Pilot dossier's head (13685). It is shown only when the dossier has a link (its subject is known). The Systems tab's dossier gets it free at delivery 4 through `gdDossier`.
- **What it copies:** the page's address without its hash (`location.href.split('#')[0]`, as `shareLinkFor` 13331 and `fkShareLink` 27264 already do), plus the dossier's `linkOf`. It never copies the address bar, which could hold an incoming link not yet resolved.
- **Two small helpers, both new:**
  - `toolLinkBase()`: the base address (13331 and 27264 can use it later; not required now).
  - `copyLinkPress(btn, text)`: writes to the clipboard, then shows "Copied!" or "Copy failed" for 1100 ms (the pattern at 20632 and 27298).

  The old "Copy share link" buttons stay as they are; moving them onto the helper isn't part of this delivery.
- **Look:** the global `button` (amber outline), never `.mys-primary` (Analyze stays the panel's main action). Label "Copy link". Its hover text: "Copy a link to this dossier".
- **Phone:** one CSS line under the existing `@media (max-width: 900px)` block (2451), next to the `.pd-head` rule at 2481: `.pd-head > button{min-height:44px;}`. The mockup measured the button at 36 px on a phone without it. The same line also brings the Group dossier's **Read older** button (also in that head, 28020) up to 44 px, so the head's buttons match on a phone.

### 3.6 What doesn't change
- No new link formats. The extension's formats and every old link open as today.
- No `#system=` reader yet (delivery 4).
- No links for Intel (live), Wormholes (its `#wh=` stays a one-time import), Fit (a pasted fit has no ID) or the Systems tab (delivery 4).
- The Back button still leaves the site.

## 4. For delivery 4 (notes only)

- The Systems tab's dossier copy (`GD_TABS.dscan`, 27541: "'dscan' at delivery 4"; delivery 2's plan D3: "the Systems tab's (`dscan`) in delivery 4") is the system's own dossier. Its `linkOf` returns `#system=<id>`, which then becomes the Systems tab's link.
- The `#system=` reader goes late in start-up, next to `whLinkOpen`'s (38939), and stores the Systems tab's link before its `switchTab('dscan')`, as in 3.3.
- Which part of the Systems tab is the "tab's link" while only the pastes are in use: decide at delivery 4 (D1/D4: a system box in the head picks the History section's system).

## 5. UI rules it touches

- **Buttons:** the global `button` style, one per dossier head. Not `.mys-primary` and not a map control. It isn't inside the ⓘ `<summary>`, so there's no button inside a button. `check_ui_rules.py`.
- **Phone:** 44 px targets (3.5); the head already wraps at ≤ 900 px (2481); no sideways scroll at 390 px (mockup: none).
- **Subtext:** none added; the explanation goes behind ⓘ (section 6). `check_subtext.py`.
- **Drawing cost:** none (no timers, no animation).
- **Card names:** unchanged. `check_card_names.py`.
- **Intel example:** no change (nothing on Intel changes).
- **800 KB:** a few hundred bytes to about 1–2 KB served (estimate, unmeasured; section 12).

## 6. Info text it touches

I searched `CARD_INFO` and `IT_EX_NOTES` for "link", "address", "share" and "Copy" (main 379d853):
- `gdossier` (the Group dossier's ⓘ): add **"[Copy link] Copies a link that opens this dossier for whoever has it; the address bar shows the same link while this tab is in front."**
- `dossier` (the Pilot dossier's ⓘ): add **"[Copy link] Copies a link that opens this pilot in the Pilot Analyzer (without the ship asked for); the address bar shows it while this tab is in front."**
- 4063 (Fleet's "[Copy share link]"), and 4290/4299 (SHARE-02) and 4546 (FLEET-01) in the error registry: still true (the label isn't renamed).
- `IT_EX_NOTES`: none.
- Both new lines follow the panels' rules (`check_subtext.py`, the length cap). The build re-runs the search against its own diff (README "Info text stays true").

(Built: neither line added; see "Built".)

## 7. Stored browser data

None. The links live only in the page's memory (`TL`) and the address bar, so nothing is safe or unsafe to revert.

## 8. CCP's Developer License Agreement

2.3(c) (tracking players) lists "share links" among the things to look at. A Copy link carries only a public character, corporation or alliance ID, the same as a zKillboard address. Nothing about the players is stored, combined or sent anywhere: whoever opens the link reads the public killmails fresh in their own browser, as the existing `#pilot=` / `#corp=` links (075/076) and the Fleet's share link already do. So this plan raises no new 2.3(c) question. If the owner reads it differently, that's his call.

## 9. Checks

**New `tools/page_checks/tab_links_check.py`** (stand-ins only, made-up pilots and groups; each case on a fresh page):
1. **The lingering `#corp=` is fixed:** open a corporation (address `#corp=<id>`), then analyze a pilot → the address is `#pilot=<id>` and has no `#corp=`.
2. **Each tab keeps its own link:** after case 1, Group → `#corp=<id>`, Pilot → `#pilot=<id>`, Intel → no hash, Wormholes → no hash, Fit → no hash. `history.length` doesn't change, and switching tabs makes no zKillboard or ESI request.
3. **A late write lands on its own tab only:** open a `#zkill=` link with zKillboard held back, switch to the Group tab while it waits, then let it answer → the address stays on the Group tab's link. Switching to Pilot then shows `#kill=<id>/<hash>`.
4. **Old links:** each of `#fleet=`, `#zkill=`, `#kill=`, `#pilot=`, `#pilotname=` (a pilot, and a name that's a group), `#corp=`, `#alliance=`, `#wh=` on load and on `hashchange` → the right tab and the right address once it settles. A failing link (SHARE-02, an unknown pilot, and (R1) a `#pilot=` whose analysis fails inside runFitCheck) stays in the address. `?query` is kept. An unclaimed `#intel` survives start-up.
5. **Fleet (R2):** open a fleet from a Group dossier fight → no `#fleet=` is written and the address is bare while the Fleet tab is in front; Close → `#corp=<id>` again.
6. **Copy link:** both dossiers show it just before ⓘ; it copies the base address plus the dossier's link (with the clipboard granted, as `shared_kill_check.py:44` does). It's 44 px tall at 390 px. Another tab's state never changes what it copies.
7. **Source rule:** `replaceState` only in `tabLinkSet`/`switchTab`'s helper and `SSO_RET`; `pushState` nowhere in index.html.
- **Mutants:**
  - `switchTab` writes nothing (cases 1–2 fail);
  - `tabLinkSet` writes whatever tab it's called for (case 3);
  - the reader doesn't store the incoming link first (case 4: `#pilot=` vanishes);
  - Copy link copies `location.hash` (case 6 with an unresolved `#pilotname=`);
  - (R1) a link-started run clears the link up front (case 4: the failing `#pilot=` vanishes).

**Existing checks to update:**
- `shared_kill_check.py:105`: after "See their losses" the address will be `#pilot=<id>`, not `''`.
- `group_analyzer_check.py:561`: the second dossier's scratch copy sits on the Wormholes tab (516), so the address follows that tab; expect no hash there and `#alliance=` again once the Group tab is in front.
- `extension_check.py`, `affiliation_check.py`, `system_analyzer_check.py`, `wormhole_chain_share_check.py`: should pass unchanged (they check the address with the tab that opened in front). Run them.

Then `python3 -I tools/run_checks.py --auto` and `--served`, as CLAUDE.md says.

## 10. Hand test (for the pull request; the build session gives the full steps in its reply)

Switch to the branch and start the local server (localhost:8000):
1. Group tab: open your corporation. The address shows `#corp=<id>`. Press Copy link, paste it into a new browser tab: your corporation's dossier opens.
2. Pilot tab: analyze a pilot. The address shows `#pilot=<id>` (no `#corp=`). Copy link → a new tab opens that pilot.
3. Switch between Group, Pilot, Intel and Wormholes. The address follows: corp link, pilot link, none, none. Back leaves the site, as before.
4. Right-click a pilot on zKillboard → "Analyze in Threat Vector" (the extension). It opens as today, and its address is `#pilot=<id>`.
5. On a phone (or a narrow window): Copy link and Read older are finger-sized; nothing scrolls sideways.

## 11. Reuse, don't add

| Mockup piece | The page's own | New on purpose |
|---|---|---|
| The address per tab | `switchTab`, `replaceState` as in `setShareHash` / `gdHashSet` | `TL` + `tabLinkSet`: one writer in place of four, so a write can't land on the wrong tab |
| The dossier's link | `gdHashSet`'s format, `pd.charId` | `cfg.linkOf` (replaces `cfg.setLink`) |
| Copy link button | the global `button`; the head's slot before `infoBtnHtml` | none (no new CSS class; a `data-` attribute for its listener) |
| Copied! / Copy failed | the pattern at 20632, 27298 | `copyLinkPress`, `toolLinkBase` (small; the old buttons can move to them later) |
| 44 px on a phone | the `.pd-head` phone rule (2481) | one selector, `.pd-head > button{min-height:44px}` |
| Mockup bar, wrapped `switchTab`/`pdRender`, the MutationObserver | not built | mockup only |

## 12. Page size

Served 718,998 bytes of the 800,000 ceiling (`tools/publish.py --size`, 2026-12-09, main 379d853; the same on 2026-12-10 at the build review). This delivery: about 1–2 KB served (estimate; the build measures it).

## 13. Open for the owner

- None at queueing: he saw the mockup and said [stated] "queue it" (2026-12-10) with no changes.
- Build review (2026-12-10): R1 and R2 above, settled by the owner ([stated] "go with your recommendations").

## Built (build queue 087, v2026.12.10.1, branch `087-tab-links`, 2026-12-10)

Built as the plan says, with the build review's R1 and R2 (status block above). Where the build differs or adds:
- **Info text: none added** (the owner, 2026-12-10, [stated] "a", picking "A. Leave the info panels alone"). The two lines in section 6 don't fit: on main the `gdossier` panel was at 208 and the `dossier` panel at 209 of `check_subtext.py`'s 210 words, and the plan's lines (24 and 28 words) failed it. Nothing in either panel becomes untrue; the button's hover says "Copy a link to this dossier". Pull request: "Info text: checked; none".
- **The writer is two functions:** `tabLinkSet(tab, hash)` keeps the link and writes only for the tab in front; `tabLinkWrite(hash)` is the one `replaceState` (skipped when the address already says it). `switchTab` calls `tabLinkWrite(TL.links[tab])`. `setShareHash`, `gdHashSet` and `TOOL_LINK_RE` are gone; `opts.keepHash` stays (R1).
- **The clear in `runFitCheck`** moved after its `isBusy` check, so a press that does nothing while an analysis runs doesn't clear the Pilot tab's link.
- **The Fleet tab:** `fkOpen` clears the Fleet tab's link when it isn't opened from a `#fleet=` link (`shared` is null), so an earlier `#fleet=` link never shows over a fleet opened from a card.
- **Copy link** is drawn by one builder, `copyLinkHtml(src)` (none until the dossier has a link), and resolved at the press by `copyLinkOf(src)`: `'pd'` → `pdLinkOf()`, else `GD_TABS[src].link()` (`gdDossier` returns `link`, its `cfg.linkOf` on its group). One document listener (`copyLinkInit`). `pdLinkOf` gives the Pilot tab's `#kill=` link while that shared loss is shown, else `#pilot=<id>`.
- **Found at the build:** the Wormholes tab asks ESI's `/universe/names/` each time it is shown, on main too (with the checks' stand-ins); `tab_links_check` leaves it out of its "no lookups on a switch" count.
- **Checks:** `tab_links_check.py` (cases 1-7, five mutants, each fails; v2026.12.09.1 fails every case); `shared_kill_check.py` (after "See their losses": `#pilot=90000001`); `group_analyzer_check.py` (the scratch copy's tab no link, then the Group tab's again; the scratch cfg `linkOf: null`; the "filters not reset" mutant follows `tabLinkSet`). Mockup rebuilt from 379d853 into `Claude outputs/copy_link_mockup.html`: 38 checks, 0 failed.
- **Page size:** served 720,368 bytes (+1,370), source 1,123,895 gzipped.

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| `history.replaceState()` changes the current history entry (so Back doesn't step through it) | MDN, History.replaceState(), https://developer.mozilla.org/en-US/docs/Web/API/History/replaceState ("modifies the current history entry") | 2026-12-10 | verified |
| `hashchange` doesn't fire when the hash is changed with `pushState()` or `replaceState()` (so a write by `tabLinkSet` never re-runs a reader) | MDN, Window: hashchange event, https://developer.mozilla.org/en-US/docs/Web/API/Window/hashchange_event | 2026-12-10 | verified |
| After a `pushState`, Back between entries of one document with different fragments fires `hashchange` (and `popstate` first when the entries' state differs), so the readers would run again: why the plan adds no history entries | MDN, Window: popstate event, https://developer.mozilla.org/en-US/docs/Web/API/Window/popstate_event (steps 12 and 14); one panel helper's Playwright run in Chromium agreed; Firefox and Safari not tried | 2026-12-10 | verified (MDN; Chromium) |
| `navigator.clipboard.writeText()` works only in a secure context and can throw `NotAllowedError` (why Copy link shows "Copy failed") | MDN, Clipboard: writeText(), https://developer.mozilla.org/en-US/docs/Web/API/Clipboard/writeText | 2026-12-10 | verified |
