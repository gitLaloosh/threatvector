# Character switcher: Add / Manage as heading icons, a list that scrolls, the 20-character limit said before EVE (109, also a rider)

**Status:** BUILT 2026-12-14 in 106's pull request (v2026.12.15.1 (#118), branch `106-combat-sites`; the first waiting item built after the RIDER
lines). PLAN READY 2026-12-14 (research session, main 6d8dfeb, v2026.12.14.1); queued as 109 (`claude/build-queue/109-sw-icons.md`,
the owner: "queue it"). Also a RIDER line on top of every waiting queue file (096, 098, 101, 102, 103, 104, 106; not 003, on hold; not 108,
in build when written). The first of them or 109 to be built fixes it, deletes the RIDER line from the others and deletes 109's queue file
(read right before you write). check_plan_sources 0 problems.

Backlog: "Character switcher: Add character… / Manage characters… look like character names…" (`areas/dscan-backlog-13.md`).
Mockup: `Claude outputs/sw_icons_mockup.html` (sent to the owner 2026-12-14; the repo's copy rebuilt on main 59c47ec). Scripts and the
prototype patch: `roadmap/sw-icons-mockup/` (README there; `patch.py` applies to 6d8dfeb and 59c47ec).

## Built (in build queue 106's pull request, 2026-12-14, on main 59c47ec; where the build differs from the plan)

- `patch.py` applied to 59c47ec as written (108 touched neither the shared menu nor the Characters tab). Plus section 3.3's `side.rec`
  guard in `chSwOpen` (the prototype hadn't it) and section 3.5's comment above `chSwWhere`.
- **Manage clears a leftover Add box:** its act is `{ ch.ask = ''; ch.for = 0; openProfile('eve'); }`. With the prototype's
  `openProfile('eve')` alone, pressing Add, closing the profile and then pressing Manage showed the Add box again; section 7 asks for
  "Manage with it closed", so case 10 checks it after an Add, and a mutant (the prototype's act) fails it.
- **Checks** (`tools/page_checks/characters_check.py`): case 10 as section 7; 10b at 1440 x 600 and 390 x 844 (the case sets its own
  window), also scrolling the list by code and by the wheel with the menu kept open; 10c and 10d as section 7 (10d opens menus shaped as
  Intel's group chip menu and the shared map's member menu open theirs). Seven mutants in all. The made-up extra characters use ids
  93000001 on: 91000002 is the stand-in's Mk Alpha.
- **The mockup's snap.py on 59c47ec:** its phone 20-character scroll step can stop, because the mockup runs with no network and the page's
  "ESI is down" line can appear just after the menu opens, which moves the switcher's button; the shared menu's rule (076: a scroll closes
  it once its opener moved) then closes it at the scroll. Not a page change: the real page's switcher button never moves under an open
  menu by itself, and 10b checks the menu stays open while its list scrolls.
- **Page size:** source +~600 bytes gzipped with the Manage change (106's line has both items: served 778,329 of 800,000).

## 1. Decisions (the owner, 2026-12-14)

- **D1 The bug:** "add character and manage characters are treated like pilot names. need to correct this and i'd recommend the fix
  include moving those features to the top rather than the bottom. there are players with 100+ accounts, i dont think they'd add them all
  to a tool like this but we shouldn't assume that they wont."
- **D2 A rider:** "treat this as a backlog item to include with another delivery", then "Rider on every waiting item (Recommended)";
  later "let's stick w/ the simple rider we started for now. open a backlog item to address the bigger issue." (the EVE features buried
  under a long Characters tab is its own backlog item, "Profile: EVE features are buried under a long Characters list", not in this rider).
- **D3 Icons in the heading:** "can we utilize some of the more recent small icon buttons that other panels have used?", then "show me a
  mockup and i'll decide on the icons"; his screenshot of the mockup set to **Add: Person +** (`SH_ADDM_SVG`, Add members' icon) and
  **Manage: List** (`CHG_LIST_SVG`). Two icons (he was told the two open the same tab, Add with its box already open).
- **D4 Long lists:** "Only the characters scroll (Recommended)": the heading and its icons stay put, the list under them scrolls.
- **D5 The limit:** "keep the limit and have the page say so before the trip to EVE." (`CH_MAX` = 20 stays; whether to raise it went to
  the bigger backlog item.)

## 2. What's wrong today (main 6d8dfeb)

- `chSwOpen` (~26222) pushes "Add character…" and "Manage characters…" onto the same `items` as the characters, so the shared menu
  (`ctxMenuOpen` ~31305, `.it-rp-menu.ctx-menu`) draws them as two more rows in the same 600 weight.
- The shared menu has no max-height and doesn't scroll: `ctxMenuOpen` clamps its top to 4 px, so a menu taller than the window runs off
  the bottom out of reach. 20 characters + 2 rows (30 px, 44 px on a phone) is taller than a short laptop window or a phone, so the two
  actions, being last, are the first to go.
- At 20 saved, Add character (and Log in on an unsaved Local-log character's row) still sends you to EVE; SSO-09 refuses only after the
  trip back (`ssoFinish` ~25839).

## 3. What to build (the prototype `patch.py` does all of it)

1. **The shared menu, `o.tools`** (`ctxMenuOpen` and helpers ~31305–31335):
   - `ctxMenuHeadHtml`: with `o.tools`, the heading gets class `ctx-mt` and, after the name and sub, `ctxMenuToolsHtml(o)`: a
     `<span class="ctx-tl">` of `button.sh-ico` (role `menuitem`, `data-ctx-t` = its index, `aria-label` and `title` = its label), built by
     `ctxMenuToolHtml` through `shJoinHtml`; the icon comes from `ctxToolSvgHtml(ico)` (constants only: `'addm'` → `SH_ADDM_SVG`, `'list'` →
     `CHG_LIST_SVG`; a lookup, so check_html_sinks stays at its baseline).
   - The click handler: a `[data-ctx-t]` click closes the menu and runs that tool's `act`, before the items' branch.
   - First focus: `m.querySelector('.it-rp-btns button') || m.querySelector('button')` (a character, not a tool); arrows, Home and End
     still move through every button, the tools included.
   - Menus without `o.tools` (Intel's group chip menu ~31260, the shared map's member menu ~40309) draw exactly as before.
2. **CSS** (after `.it-rp-menu.ctx-menu` ~2860):
   - `.it-rp-menu.ctx-menu`: `display:flex; flex-direction:column; max-height:calc(100vh - 8px); max-height:calc(100dvh - 8px);`
   - `.ctx-menu .it-rp-btns{min-height:0; overflow-y:auto; overscroll-behavior:contain;}`: only the list scrolls (D4), for every
     shared menu (a menu taller than the window couldn't be reached before, so nothing that worked changes).
   - `.ctx-menu .it-rp-mh.ctx-mt{display:flex; align-items:center; gap:6px; padding:0 0 6px 6px;}`,
     `.ctx-mt .ctx-tl{margin-left:auto; display:inline-flex; gap:4px;}`, `.ctx-tl svg:not([width]){width:15px; height:15px;}` (CHG_LIST_SVG
     has no size of its own). `button.sh-ico` already gives 32 px, 44 px on a phone (~3616, ~3666).
3. **The switcher** (`chSwOpen`): characters only in `items`; `tools: [{label: 'Add character…', ico: 'addm', act: () => { ch.ask = 'add';
   openProfile('eve'); }}, {label: 'Manage characters…', ico: 'list', act: () => openProfile('eve')}]`. Also guard `side.rec` there:
   `const sel = side.rec && side.rec.pilot ? side.rec.pilot.id : 0` (today it reads `side.rec.pilot` unguarded; the switcher is hidden
   with nothing saved, so this is only belt and braces).
4. **The limit before EVE (D5):** first line of `chAddBoxHtml(c, n)`: `if((!c || !chOf(c.id)) && chList().length >= CH_MAX) return
   chFullHtml(c);`. `chFullHtml(c)`: the same `.ch-addp` box (`ch-for` under a row), heading "Add a character" (or "Log in: <name>" for an
   unsaved Local-log character's row), a `.wh-note` "This browser keeps up to 20 characters. Remove one to add another." (from `CH_MAX`),
   and Cancel (`chCancelHtml(1)`, `data-sso="add-no"`). No permission list, no EVE button. Log in again for a saved character is
   untouched. SSO-09 stays (a character added in another tab meanwhile still meets it on the way back).
5. Update the comment above `chSwWhere` ("…then Add character and Manage characters" → "Add character and Manage characters as icons in
   its heading").

## 4. UI rules it touches

- **Map controls / buttons (rule A):** `button.sh-ico` is the page's existing small neutral icon button (Maps popover's New/Join, Access
  list's Add members): `--line` border, cyan on hover and open, never amber. Reused as is.
- **Phone:** 44 px icons and 44 px rows at 390 px (existing rules); no sideways scroll (mockup checked).
- **One close button:** a menu has none (076's rule: Esc, a pick, a press outside); unchanged.
- **No button inside a button:** the tools sit in the heading `div`, not in an item.
- **Colour tokens only, check_ui_rules:** 0 problems on the prototype. **check_subtext:** 0 problems (no info text changes).
- **Drawing cost:** none (no timers, no animation).
- **Page size:** source +438 bytes gzipped on the prototype (6d8dfeb: 1,193,825 → 1,194,263); served was 772,233 of 800,000 at 6d8dfeb.

## 5. Info text it touches

None. `side#sso`'s "Add character lists them all ticked" stays true; no `CARD_INFO` or `IT_EX_NOTES` names the switcher's rows. The
SSO-09 registry entry stays (still reachable from another tab).

## 6. Reuse, don't add

| Mockup piece | The page's own |
|---|---|
| Icon buttons | `button.sh-ico` |
| Add character icon | `SH_ADDM_SVG` (Add members) |
| Manage characters icon | `CHG_LIST_SVG` (Charges…) |
| The menu, keys, closing | `ctxMenuOpen`, `ctxMenuKey`, `ctxMenuClose` |
| Building the tool buttons | `shJoinHtml` |
| The limit note | `.ch-addp` / `.ch-addh` / `.wh-note` / `chCancelHtml` |

New on purpose: `.ctx-mt` and `.ctx-tl` (no menu heading had buttons before), `ctxMenuToolsHtml` / `ctxMenuToolHtml` / `ctxToolSvgHtml`
(the tools' markup, kept out of the item builder), `chFullHtml` (the box without a login). The mockup's Gear, Pencil and plain + are not
built.

## 7. Checks

- `tools/page_checks/characters_check.py` case 10 (the switcher): its "then Add character and Manage characters" line (~221) changes to:
  the items are the characters only; the heading holds two `[data-ctx-t]` buttons labelled "Add character…" and "Manage characters…",
  32 px (44 px on a phone); first focus on a character; Add opens the Characters tab with its box open, Manage with it closed.
  New cases, each with a mutant that must fail it:
  - **10b long list:** 20 saved in a 1440×600 window and at 390×844: the menu inside the window, the list scrolls, the heading stays at
    the top when it's scrolled to the end. Mutant: drop the `max-height`.
  - **10c the limit:** 20 saved: Add character (switcher icon and the tab's + Add character) shows the note, no `[data-sso="add-go"]`, no
    `[data-ch-perm]`, nothing sent to the login stand-in; an unsaved Local-log character's Log in the same; 19 saved: the permission list
    and the button; Log in again on a saved character at 20: its list and button. Mutant: `chList().length >= CH_MAX` → `false`.
  - **10d other menus unchanged:** Intel's group chip menu and the shared map's member menu have no `.ctx-tl` and focus their first item.
    Mutant: tools drawn for every menu.
- check_ui_rules, check_subtext, check_html_sinks (baseline unchanged on the prototype), check_pii on the mockup and scripts with a
  correct names-list copy (the page's own CCP login button is the one embedded image), the usual chain and the page-size line.

## 8. Hand test (in 109's own pull request with the branch `109-sw-icons`, or in the host item's, with its branch and setup commands)

1. Profile ▾ (the switcher beside the Pilot lamp): two small icons on the right of "Your characters", no Add/Manage rows. Hover each:
   "Add character…", "Manage characters…".
2. Make the browser window short (about 500 px tall): the menu stays inside the window, the characters scroll under a heading that stays put.
3. The Person + icon opens the Characters tab with "Add a character" open; the List icon opens it with that box closed.
4. Phone width (DevTools device toolbar, 390 px): 44 px icons and rows, no sideways scroll.
5. The 20-character note is covered by check 10c (he has fewer than 20 saved; faking 20 in his own browser would save made-up rows into
   tvChars, so no console line for it).

## 9. Sources

Sources: none (no outside facts).
