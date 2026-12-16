# Wormholes map: a system's bookmarks on its card (statics marked, other holes as +N), and every static shown

Status: BUILT as build queue 111 (v2026.12.16.1, branch `111-wh-bookmarks`, with 103 riding along); what differs from this plan is in section 17. Queued 2026-12-15 (the owner: "yes"). Written on main f31ae94, v2026.12.15.1; main at queueing a4ceb2f (110), which doesn't touch this plan's code (line numbers shifted). Every question answered (section 1b). One delivery, page and server. check_plan_sources 0 problems, 1 UNVERIFIED (hand test step 1).
Backlog: "Wormholes map: stub out a system's connections from a pasted bookmark list" ([[dscan-backlog-14]]), narrowed to this small version.
Research: Project `claude/roadmap/bookmark-stubs-research.md` (the convention, the first design and its panel review). Mockup: `bookmark_chips_mockup.html` (sent to the owner 2026-12-14; repo `Claude outputs/`, scripts `roadmap/bookmark-chips-mockup/`, README there; 52 checks at 1440/390, 0 failed). The first design's mockup (`claude/roadmap/bookmark-stubs-mockup/`) is superseded and isn't built.

## 1. Decisions (the owner's words)

- **D1 The small version, no matching.** The first design (ghost cards for every bookmarked hole, a jump matched to a stub, shared stubs) went to a panel review (3 helpers, 2026-12-14): matching jumps to stubs writes guesses as facts, stubs outside the layout, shared stubs need a server change. The owner: "my takeaway is that this juice might not be worth the squeeze." Then, of the small version (a paste per system, its holes on the card and in its panel, no stubs, no "Which hole?", no server change, a hole dropping off once its 3 letters are on one of the system's connection ends): "can we do a quick mockup? we'd want statics to be called out distinctly still." After the mockup: "yes" to planning it as summarised in D2–D6.
- **D2 Statics stay distinct.** The card's statics row stays the statics row; a static with a bookmark gets a 1 px outline in its own colour (the mockup). The other bookmarked holes never go into that row.
- **D3 The other holes: "+N" in a tab on the card's top edge at the right** (the pilots tab's mirror, `whPilTabs`), and the list in the hover card and the System panel. The owner asked "how about showing the bookmarks on hover?"; the research session's suggestion "hover for the details plus the tab for a small "+N" cue" was planned on his "yes". Measured in the mockup: "+N" inside the statics row runs into a third static; a chip under the card sits in the 16 px between rows and cuts off past about three classes.
- **D4 Every static shown, locked card included.** "fold it in. i dont want a +1, i want to see the statics. even if we have to increase the width of system cards a bit." Found while mocking (main f31ae94): the statics loop stops before the lock's 14 px (`r2`), so a locked card with three statics drops the third with no sign; measured with the page's font, 33 of the 40 three-static systems in CCP's data need up to 114.5 map units today (card 112).
- **D5 No arrow before the statics.** "do we even need the little arrow to the left of the static badges?" Without the "→" (12 px) every three-static system fits beside the lock (widest 102.5), so the card keeps its width. (The arrow came from 099's plan D2, "Row 2: "→" and the statics", not from a quote of the owner.)
- **D6 One paste per system, kept until replaced.** A paste replaces that system's list (the research's "derived" model: no resolved records, no gone marks); a hole counts as on the map once its 3 letters are on one of the system's connection ends (typed in Connections, or filled by a Probe Scanner paste, as signatures already match: `whLinkBySig`).
- From the research (still standing): the expiry column is ignored (the owner: "exclude the dates from the paste"); bookmarks with no signature (`*bounce`) are skipped ("Skip them (Recommended)"); WHERE words in both forms ("Both forms (Recommended)").

### 1b. Answers (multiple choice)
- **Q1 Info text:** [stated] "Raise the cap ~25 (Recommended)": a [Bookmarks] paragraph in the whmap ⓘ; `INFO_ALL_MAX_BY_KEY['whmap']` 501 → the final count (~526).
- **Q2 Whose bookmarks:** [stated] "Shared on the map" (not the recommended "Each browser's own"): on a shared map, the bookmarks travel with the map like its signatures; on your own map they're kept in this browser. Section 8 (server ops, protocol 4, the Worker deployed before the page).
- **Q3 Where a paste goes:** [stated] "The selected system" (not the recommended "Where you are"): the same target as a Probe Scanner paste today (`whFocus`: the selected system first, else where you are). The result line names the system and Ctrl+Z undoes it.
- **Q4 Clearing:** [stated] "Also a time limit": a paste is dropped 24 hours after it was made, on the page and on the server (N1), as well as by a new paste, removing the system, and the clear icon.
- **Answers 2026-12-15 (multiple choice):**
  - **N1** the time limit: [stated] "24 hours (Recommended)" (his bookmarks' own expiry in EVE: "they were set to expire in 24hrs"). T = 24 h below.
  - **N2** [stated] "One: page + server (Recommended)" (as 107: the Worker deployed first, then the page merged).
  - **N3** [stated] "Their paste replaces it (Recommended)": on a shared map, a member's paste for a system replaces its list for everyone (last paste wins, like any edit).

## 2. What the user sees

1. Copy a system's Locations list in EVE (select the bookmarks, Ctrl+C), select that system on the map (or be in it with nothing selected), then Ctrl+V on the Wormholes tab (a phone: the paste icon, as for signatures).
2. The result line: "Bookmarks for J150807: 6 holes (2 statics) · Ctrl+Z undoes". On a shared map the bookmarks show for every member; a Viewer can't paste (like any edit).
3. The card: its statics row without the arrow, bookmarked statics outlined; "+4" in a small tab standing on the card's top edge at the right while 4 other bookmarked holes aren't on the map yet. No tab at 0.
4. The hover card (desktop): after its own rows, "Static bookmarks: BEX Low · COL C2", "Other holes: DUV C2 / FAY C1–3 / GIM C4–5 → J…" (one a line; "→ <system>" once on the map), "Pasted 4 min ago".
5. The System panel (every screen; a phone's only list): a Bookmarks block after Connections: statics first (the page's own static chip + "static"), then the other holes (class word in its colour, type), "→ <system>" once on the map; "Pasted 4 min ago · gone in 24 h" (the time limit, N1: 24 h); the clear icon.

## 3. Reading a paste

- One line a bookmark; the label is the first tab-separated column (folder and expiry ignored).
- Label: `[.N | *N] SIG WHERE [TYPE] [FLAGS]` (the owner's group's convention; the parser is forgiving: no prefix is fine, FLAGS ignored for now).
  - SIG: 3 capitals, optionally `-NNN`; only the 3 letters are kept (an end's partial ID, `WH_SIGP_RX`).
  - WHERE (any case): C1–C6, C13, C1-3, C4-5, HS/High, LS/Low, NS/Null, Thera, Pochven. TYPE: a code in `IT_WH_TYPE` or K162; with no WHERE, a type's own destination fills it.
  - `*` lines (the way home, already on the map) and lines with no signature or no WHERE/TYPE are skipped and counted ("2 skipped").
- A paste is read as bookmarks only when at least one line parses and it isn't a Probe Scanner list (`whScanRows` finds none); otherwise everything is as today.
- Which bookmarks are statics: per static code of the system (`whStcOf(n).codes`), the first row of that type, else the first row with no type whose WHERE is that code's destination. Two D382s and one D382 static: the first is the static, the second counts as another hole (the owner's own example list had two).
- Up to 50 rows a system.

## 4. Stored data

- In the map's state beside its signatures: `whState().bm = {sys: {<id>: {t, rows: [{sig, where, type}]}}}` (up to 200 systems, 50 rows each). `t` is when the paste was made (the server's clock on a shared map).
- Your own map: a new key `tvWhBms` (same form, `v: 1`). Both ways safe: an older page never reads it; a newer page with no key shows nothing.
- A shared map: in its state on the server and in the page's cache of that map (`tvWhSh:<id>`, which gains a `bm` part; an older page's cache reader ignores unknown parts: check at the build review).
- Not in Share / #wh= links / Export / Import.
- Dropped when older than 24 hours (N1): on read, on paint and in the server's sweep.

## 5. Drawing

- `whCardDraw` (~37466): the statics row (~37511-37517) loses `c.fillText('→', sx, Y2); sx += 12;` (D5). A Drifter card keeps its "Drifter" word, then the statics.
- A bookmarked static: after its tinted text, a 1.2 px outline in its colour (`c.roundRect` of the chip). Measured in the mockup at 1440 and 390.
- The tab: drawn with the cards (in map units, like the mockup: `p.y - 13`, 13 tall, right edge 8 in from the card's), "+N" 800 9.5 px `C.text`, `C.panel` fill, `C.line` border, flat where it meets the card. Not drawn far out (`far`). It mustn't collide with the pilots tab at the left (it doesn't at 112 wide) or with a selection's corner marks (checked in the mockup).
- Redraws: the paint key (`whPaint` ~37333) gains a bookmarks counter bumped on paste/undo/clear, so the tab and outlines appear without a timed redraw (LESSON #120). No animation.
- The "+N" count is the other holes whose 3 letters aren't on any of the system's ends; it's worked out when the card is drawn (no stored state), so a Probe Scanner paste or a typed ID updates it on the next paint.

## 6. Hover card and System panel

- `whSysCardHtml` (~37604): after the `.wh-kv` rows, a second `.wh-kv` with "Static bookmarks", "Other holes" and "Pasted"; class words in their colours (statics' colours as the card's). Shown only when the system has a paste.
- `whSumHtml` (~37668): after the Connections block (`.wh-cnw`), a `.wh-cnw` "Bookmarks" block: `.wh-sub` heading with the clear icon (`button.sh-ico`, the trash symbol the page uses, 44 px on a phone), two `.wh-kv` lists, a `.wh-note` age line. Everything through `escapeHtml`.

## 7. Paste, undo, clear, removal

- `whSgPaste` (~38023): the bookmark branch first (section 3's test); target `whFocus()` (Q3: the selected system first); the result in `whP3(n).res` and `whMsg`; `P.undo` gains the previous bookmarks of that system so `whSgUndo` (~38043) restores them too (Ctrl+Z, "undoes a paste" already in the info text).
- Clear icon: removes that system's paste (no confirm: a paste brings it back). On a shared map, for everyone.
- The time limit (N1): a paste older than 24 hours is dropped; the panel's note shows what's left ("gone in 20 h").
- `whRemoveSys` (~37037) and Remove all also drop the removed systems' bookmarks.

## 8. Shared maps (Q2: "Shared on the map")

**Server** (`server/core/`):
- `blank()` gains `bms: {}`. Two ops, Member and up (`needs` unchanged: only `clear` is Admin):
  - `{op: 'bm', sys, rows}`: replaces that system's list (N3: "Their paste replaces it"); the server stamps `t` with its own clock (as it numbers every change). Shape check: `sys` a known system id (`sysOk`), `rows` an array of at most 50 `{sig, where, type}`: `sig` 3 capitals (`SIGP_RX` without the digits), `where` one of the section 3 keys, `type` `CODE_RX` or ''. Nothing free-text is stored: the label itself never leaves the page.
  - `{op: 'bm-', sys}`: removes it (the clear icon, Ctrl+Z back to no list).
  - `sys-` and `clear` drop the system's list; the sweep (`sweep`, map.mjs) drops lists older than 24 hours (N1).
- `PROTO` 3 → 4; the server accepts 4 and 3 (`room.mjs` ~86). `forVer` for a proto-3 socket: `bm`/`bm-` taken out of `ops` broadcasts and `bms` out of `snap`/`catchup` (a proto-3 page would refuse an unknown op? check at the build review: today it applies known ops only, `shApply`).
- Tests (`server/test/core.test.mjs`, `worker.test.mjs`): S1 a `bm` op stored and broadcast with the server's `t`; S2 shape refusals (a 4-letter sig, a label-like string, 51 rows, an unknown `where`) each refuse the whole message, as today; S3 `sys-` and `clear` drop it; S4 the sweep drops a list older than 24 hours; S5 a proto-3 socket never sees `bm`/`bms` (forVer), a recording of today's server answers as `proto2_e50c2b2.json` is kept for proto 3; S6 a Viewer's `bm` refused. Mutants for each in `mutants.mjs`.

**Page:**
- `SH_PROTO` 3 → 4 (`index.html` ~39954; the hello sends it).
- `shTake`/`shPut` (~40004) gain `bm`; `shToWire`/`shFromWire`/`shDiff`/`shApply` and the map cache carry `bms` and produce/apply the two ops (a paste = one `bm` op; the clear icon = `bm-`).
- The page sends `bm` ops only to a server that answered its proto-4 hello (it is refused as `old-version` otherwise, so the Worker goes first: deploy order below).

**Deploy order** (as 107): the test Worker, then the hand test, then the live Worker right before the merge. A page on proto 4 is refused by a proto-3 server, so the live Worker must be deployed before the page merges.
**Overlap:** 096 (queued) also edits `server/worker.mjs` and `room.mjs`'s `dirLive`; whichever is built second re-checks the other's lines. Neither changes the protocol except this item.
**DLA 9.5:** the snapshot holds no authors; a bookmark list carries no character and no label text.

## 9. Where in the code (main f31ae94)

`whCardDraw` 37466 (statics row 37511-37517, the arrow 37512), `whPilTabs` 37522 (the pilots tab to mirror), `whPaint` 37333 (key), `whSysCardHtml` 37604, `whSumHtml` 37668, `whSgPaste` 38023, `whSgUndo` 38043, `whScanRows` 37018, `whRemoveSys` 37037, `whStcOf` 36883, `WH_SIGP_RX` 36960, `whLinksOf` / `whSide` (ends), `IT_WH_TYPE`, `whClsInk` / `IT_MAP_SEC` (colours), `button.sh-ico` CSS 2862, CARD_INFO whmap 4182.

## 10. UI rules it touches

- **Tag rule:** the tab is the pilots tab's shape (an existing exception for a tab standing on a card's edge: the comment above `whPilTabs`, the owner's D4 "attach pilot count to the top left corner (on the outside)"), neutral (no accent): no new tag look. The static outline is a state of the existing tinted static chip, in its own colour.
- **One icon button:** the clear icon is `button.sh-ico` (32 px, 44 on a phone).
- **Subtext:** the panel's note "Pasted N min ago · gone in N h" (short); the rest in info text (Q1). `check_subtext`.
- **Drawing cost:** drawn in the card pass; key-driven repaint only.
- **Phone:** no hover card, so the panel block is the list; the tab is in map units like the cards; no sideways scroll at 390 (mockup checked).
- **Colour tokens only.** `check_ui_rules`, `check_card_names`.

## 11. Info text it touches

- whmap: a new "[Bookmarks]" paragraph after [Signatures] (Q1: "Raise the cap ~25 (Recommended)"; `check_subtext.py` `INFO_ALL_MAX_BY_KEY['whmap']` set from the final count, with his words in its comment): "[Bookmarks] Copy a system's bookmarks in the game's Locations window (Ctrl+C), then Ctrl+V here: statics with a bookmark are outlined, other holes show as +N on the card and in its hover card and panel until their ID is on a connection. On a shared map everyone sees them; a paste goes after 24 hours."
- whmap "[Focus and adding]" names "statics" in the System panel: still true. Nothing names the arrow. The 099 hand test text isn't info text.

## 12. Reuse, don't add

| Mockup piece | The page's own | New on purpose |
|---|---|---|
| The "+N" tab | `whPilTabs`' shape and drawing | its right-hand placement |
| Static outline | the static chip in `whCardDraw` | the outline stroke |
| Hover list | `whSysCardHtml`, `.wh-kv`, `whStcHtml` | none |
| Panel block | `.wh-cnw`, `.wh-sub`, `.wh-kv`, `.wh-note`, `button.sh-ico` | none |
| Paste and undo | `whSgPaste`, `whScanRows`, `P.res`, `P.undo` / `whSgUndo`, `whMsg` | the label parser (`whBmParse`) |
| Inline `style="color:…"` in the mockup | `whStcHtml` and the page's class-colour classes | none: the build uses classes, no inline styles |

## 13. Checks

New `tools/page_checks/wormhole_bookmarks_check.py` (in `run_checks.py`), on a fresh page per case, 1440 and 390:
1. The owner's example list (made-up signatures) parses to 6 holes, `*` and `*bounce` skipped; dates ignored; "C1-3"/"NULL"/"Low" read; a full ID kept as its 3 letters. Mutant: keep `*` lines.
2. Statics: in a C2 with A239 + D382, BEX (A239) and COL (first D382) are statics, the second D382 isn't. Mutant: every D382 a static.
3. The tab shows "+4"; an end with "GIM" (typed) makes it "+3"; a Probe Scanner paste with GIM-123 on that end too; at 0 no tab. Mutant: count without ends.
4. A Probe Scanner paste still goes to Signatures (a mixed paste isn't read as bookmarks).
5. Ctrl+Z restores the previous paste; the clear icon removes it; removing the system removes it.
6. **Every static shown:** for every system in CCP's data with statics, a locked card draws all of them (count the tinted chips drawn), and no static chip crosses the lock's 14 px. Mutant: put the arrow back (33 three-static systems fail).
7. Stored data: `tvWhBms` written as section 4; a page with no key and a page with an older key shape both load.
8. The hover card and the panel list both groups, escaped (a label with `<b>` stays text).
9. Phone: no sideways scroll; the clear icon 44 px.
10. Shared map (the page-check bridge to the test server, as `shared_map_check.py`): a paste in one page shows in a second; the clear icon clears both; a Viewer's paste is refused with the page's own refusal line; a page whose cache predates `bm` loads. Mutant: send the label text.
11. The time limit: a list with `t` older than 24 hours is dropped on load and not drawn. Mutant: no limit.
Changed checks: `wormhole_look_check.py` line ~95 (its statics-row filter drops `'→'`; the row now starts at X), any check that measures the statics row's start or the arrow; `check_html_sinks` baseline (new HTML in two places, all escaped).

## 14. Hand test

The steps as planned, with the build's changes and complete commands, are in the pull request (test Worker first through `tools\handtest\handtest.cmd 111-wh-bookmarks`; the live Worker right before the merge).

## 15. Page size

Served 778,334 bytes at f31ae94 (`tools/publish.py --size`; ceiling 800,000). This item: roughly +3.5 KB served (parser, two HTML blocks, the tab, the stored key, the wire parts). Queued items ahead of it (096 server-side mostly, 101, 102, 104, 110) also add; the build reports the real number.

## 16. Not in this item

Stubs on the map, matching a jump to a bookmark, flags (EOL/CRIT/HALF/FRIG), the `.N`/`*N` checks, writing labels for EVE (owner: "Later item"), game-log reading.

## 17. Built (v2026.12.16.1)

Changes agreed at the build review (2026-12-15; the owner: "when you're ready, yes."):
- **The wire version stays 3** (section 8 had 4). Since 095 a page leaves out an op or a part of the map it doesn't know, so an open tab on v2026.12.14.1 to v2026.12.15.2 keeps working beside new ones (checked with such a page). Version 4 would have refused the older tabs the server still takes, and `forVer` as written would have stripped ship types and `you` from version-3 pages. `bms` is in the server's answer only when there's a list, so a version-2 page gets byte for byte what it got (case S15). The live Worker still goes first: the old one refuses a `bm` op.
- **A paste never guesses the system:** the selected one, else the one you're in; neither, and it asks (`whFocus` would fall back to the first system on the map, and on a shared map that replaces its list for everyone). Read into a system you're not in, it says so, as a scan does.
- **An undo keeps the list's own time:** the op may carry `t`; the server takes it when it isn't ahead of its clock or past 24 hours.
- **24 hours on a quiet map:** the sweep runs only every 100 changes, so the server also drops old lists whenever a page says hello; it keeps lists for 200 systems at most (`map-full`).

Built differently in smaller ways:
- The trash button is `button.wh-lib.dl` (097's one look for removing) and asks first, saying "for everyone on the map" on a shared one; section 7 had no question, but the owner's rule is "any deletions should require verification." (059). Undo brings the list back.
- Fields are `{sig, to, type}`; a type alone (K162 with no class) is kept. The state is `whS.bm[<id>]`, the wire's and the cache's part `bms`.
- The map's draw key holds what is shown (each list's time, its +N, its outlined statics: `whBmKey`), not a counter, so a typed ID redraws it and a list past 24 hours leaves at the next tick.
- A map's copy kept by an older page has no `bms` and has skipped their changes, so the page asks for the whole map once (`shMap`).
- A bookmark paste's result and Undo show in the Bookmarks block, not under Signatures. The paste icon's tip says "a scan or bookmarks".
- Info text: the [Bookmarks] paragraph is 20 words (526 in all); [Kept] no longer says nothing expires; What's kept on a shared map and the privacy line in Maps name bookmarks' 24 hours.
- Every static: all 2,604 systems with statics checked locked; 33 lost one before, none now.
- Rode along: 103 (`mass-fixes-plan.md`), the status tag's hover ("the box's border", a wash since 099), and `run_checks.py` keeping each result as it finishes (LESSON #200).

**After the merge (v2026.12.16.2, branch `111b-bookmark-order`, 2026-12-15):** the owner's first real list had the class before the letters
(".2 C3 ABC") and nothing was read or said. After a "." the letters may now stand anywhere in the label; a list with no readable hole gets a
sentence; "." lines not read are counted in the result (LESSON #201). That settles the Sources row on the copy's form for his window: label,
folder, expiry, tab-separated, a label may start with a space.

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| CCP deprecated the ESI bookmark routes and announced their removal (post dated 2025-02-03: "the endpoints will be removed"), so the page reads bookmarks from a paste | https://developers.eveonline.com/blog/deprecation-and-impending-removal-of-esi-opportunities-and-esi-bookmarks (CCP's developer blog) | 2026-12-14 | verified (the announcement; the plan uses no ESI bookmark route either way) |
| The Locations window's copy: one line a bookmark, label, folder, expiry, tab-separated | the owner's paste from EVE's Locations window, 2026-12-14 (one paste seen) | 2026-12-14 | verified for that window; other windows or languages UNVERIFIED: hand test step 1 |
| The Locations window lists the current system's bookmarks ("Locations in <system>") | the owner's screenshot of EVE's Locations window, 2026-12-14 | 2026-12-14 | verified (live client, seen by the owner) |
| Hole types, destinations, statics per system (A239, D382, B274 …; 40 systems with three statics) | `index.html` at f31ae94: `IT_WH_TYPE` (line 34262) and `INTEL_WH_STC` (CCP's data and the community statics list, already in the page) | 2026-12-14 | verified (project data) |
