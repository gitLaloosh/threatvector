# Wormholes: a connection's type with one click, one place to edit it, wider spacing

**Status:** BUILT 2026-12-30 with 140 (roadmap/roll-check-plan.md) on one branch; what was done differently is in section 13. Planned 2026-12-29 as build queue 141. Research: Project doc `claude/roadmap/conn-type-picker-research.md`. Backlog: `areas/dscan-backlog-15.md`.
**Mockup:** `Claude outputs/connection_menu_mockup.html` (the two plans' menus together, approved at the build review; scripts `roadmap/conn-types-stranded-mockup/`).

## 1. What the owner decided (all [stated] 2026-12-29)
- "we need the ability to set the type of a connection with a click. when i open a connection, any valid types between the two systems it connects should be an option. no drop down, i want it to look like the selection process for the mass tool's types."
- "should we just get rid of the connection editor on the system details panel? ... what value does it provide now?", then "yes to all of your recommendations in the questions.": the editor goes; each side's ID box moves to the connection's menu; the Connections list's pencil opens that menu; editing several at once goes; K162 is a chip on each side; ship size is filled in faintly from the type.
- "let's move th3e "copy the name" functionality to a small copy icon that comes after the name in this menu." (a system's right-click menu)
- "i also think we should add some spacing (left to right) in the way that the map draws as systems are added. the current setting places them so close that you can't see much of the connection.", "add 50% if that's ok"
- "and if snap to grid is not already set to true by default, make that change."
- On the mockup: "looks like two options are selected for j101524" (a static's fill looked like a selection).
- "1. yes, 2. your pick is fine, 3. looks right.": the static fix in Mass's list too; 50% is center to center; the rest as mocked.

## 2. The bug to fix first
A type saved on a side with no signature ID is stored but ignored: `whSide` returns an end only if it has a `sig`. Seen on the real page: Mass (`hmLinkType`), the default life (`whLifeDflt`) and the hover card (`whSideTxt`) find no type.
- **B1** One new reader for a side's type: the end's own type, with or without an ID, else the old single one (`l.type`). Used by those three, the Connections list's row and hover text, and the menu.
  - Found at the build review: Routes' hover line (`whRtTip`) reads the type only when the end has an ID; it uses B1's reader too.
- **B2** Leave `whSide` alone. If it returned ends with no ID, `whLinkBySig` would match every scanned ID (`id.startsWith('')`).
- **B3** `whChainMerge`: an import fills an end only where yours has neither ID nor type, or theirs is newer (today: no ID).
- **B4** No new stored field and no server change. Ends with a type and no ID are already kept by `whEndRead`, the export, `shCheck` and the server's `map.mjs`. An older page keeps them and ignores them, as now.

## 3. The connection's menu
- **D1** Under the heading, above Life: one block a side, "In J100956 it shows", with that side's ID box at the right. The heading's small line of IDs goes. The menu is 330 px wide (140 plans the same).
- **D2 The types:** every code that can be found in that system and leads to the kind of system on the other side (`whTyHas`, `IT_WH_TYPE`, `whTyRowOf`), in rows by total mass as in Mass, then K162. At most 6 codes for any pair, both sides together: no Show all, no scrolling of its own.
- **D3 One press sets both sides:** a code makes the other side K162; K162 keeps the other side's code if it has one. Pressing the picked one clears the type on both. IDs and an end's `gone` mark stay (`whEndSet` drops `gone` today). An old `l.type` is cleared.
- **D4 Only the picked chip is filled,** with a cyan outline. A static of that system (`whStcOf`) has the word "static" after it. A static of other systems of that class is faded, and can still be picked.
- **D5 Mass's list the same** (`hmTypeChipHtml`, both tabs): no fill for a static, the word "static", the outline on the picked one. Its note becomes "static: of the system it leads from · faded: not expected here" (the second half with Show all only, as now). The Types lookup keeps its own look.
- **D6 Nothing to list:** "No known type joins these two." (12 of 91 pairs) or "The class of one side isn't known, so no types can be picked out."; K162 stays. With one side in Pochven, C729 (from Pochven) and O753, R327 (into Pochven) are offered faded: the page's data has no other end for them.
- **D7** A type already set that isn't in the list is shown, picked, so it can be cleared.
- **D8 The ID box** saves on Enter, on leaving it, on a press of a type, and when the menu closes. A wrong one is refused with today's words and keeps the old ID. Rules as today (`WH_SIGP_RX`), and a k-space side's ID still fills Intel's entry (`itWhJumpSig`).
  - **Not as the mockup does it:** an old single ID ("side not known") isn't put in a box, or closing the menu would write it to both sides. Leave the boxes empty and show "XYZ-123: side not known" under the heading until a side has its own.
- **D9** Everything saves on the press. A redraw keeps the scroll place, the focus and a half-typed ID. `whMenuKey`'s arrows also walk the chips.
- **D10** A Viewer or an offline shared map: shown, not pressable, the boxes disabled.
- **D11 Ship size from the type** when none is set (`whSizeOf`): mass per jump 5,000 t S; 62,000 t M; 375,000 and 410,000 t L; 1,000,000 t and up XL. Worked out when drawn, never stored: the gauge's letter at half strength, the hover card's "default: from H900", and in the menu "Ship size · L from H900" with a faint underline on L. "Life · < 24 h from H900" the same way. A C13 still means S when no type is set. Anything that reads `l.size` itself (routes) keeps doing so.

## 4. The System panel's Connections list
- **D12** The editor goes: `whCnEditHtml`, the connections half of `whLMultiHtml` and `whLSave`, and what only they use. The signatures' editor stays.
- **D13** The pencil is on only with one connection selected ("Edit the connection") and opens its menu beside the list; at the map's left edge on a phone. Closing it puts the focus back on the pencil. Select, Delete, sorting and → don't change.

## 5. A system's menu
- **D14** The page's copy icon (`WH_LI.copy`), no border, right after the name; the "Copy the name" row goes. It copies, says "Copied J231644." and closes, as now. If the browser refuses, the name in the heading itself becomes the selected text box.
- **D15** The menu still opens with the focus on the first status, not the icon; the arrows can reach the icon. Keep `data-wh-m="copy"`. 44 px to press on a phone.

## 6. The map
- **D16 Spacing, left to right only:** `WH_SP.lr.c` 150 → 225, `WH_SP_GRID.lr.c` 144 → 216. The line between two boxes goes from 32 to 104 on the grid. Rows and the top-to-bottom layout don't change.
- **D17 The direction doesn't change:** `whTreeDir` keeps judging on today's 150 / 144. Tried: with 216 and the System panel open, a map of 9 systems turned top to bottom.
- **D18 Snapping on by default:** no stored `tvWhSnap` counts as on; a stored `false` stays off. Unplaced systems move onto the grid; placed ones stay until dragged.

## 7. UI rules it touches
- One chip look (`.wh-sc`), one segmented row, one close button, colour tokens only. The picked chip has an outline as well as a colour, and `aria-pressed`.
- No button inside a button. No timer, no request; drawn on a press.
- Phone: 44 px, no sideways scroll at 390 px. The menu is about 830 px tall there and scrolls in its own box, so life, mass and size are below the types. The owner was told.
- Long lists: none (D2). Intel's example: not touched. Conflicts: none.

### Reuse, don't add
| Mockup piece | From the page |
|---|---|
| `tyAt`, `real` | new on purpose: B1's reader; `hmLinkType` uses it |
| `codes` | `whTyHas`, `whTyIsStat`, `whStcOf`; `hmTypeSets` works on the system in focus: share its `how` if it splits cleanly |
| `chip`, the rows | `hmTypeChipHtml`, `hmTypeRowsHtml`, given what's picked and the data attribute |
| `.ct`, `.ct-s`, `.ct-h` | `.hm-tp`, `.hm-tpr`, `.wh-stc`; one new rule for the ID row |
| `.ct-cp` | `.sh-ico` without its border, else one new rule |
| `sigSave` | the ID part of `whLSave`, moved, not copied |

## 8. Info text it touches
- `whmap` [Connections] (cap 527, now full): "to set life, mass, size or Drifter" → "to set type, ID, life, mass, size or Drifter" (+2 words).
- `whmap` [Moving around]: "⚙ → Snap to the grid lines boxes up; hold Alt to place one freely." → "Boxes snap to the grid (⚙); hold Alt to place one freely." (−3 words). No cap change.
- `whmap#mass` [Hole types]: "Filled: a static of the system it leads from." → "Static: of the system it leads from."
- `whmap#types`, `IT_EX_NOTES`: still true. CLAUDE.md: 051 (Copy the name), 059 and 061 (the editor, its Type field), 095 (snapping off by default), 136 (the list's look).

## 9. Checks
**Change on purpose:** `wormhole_ends_check` (types into the editor, several at once), `wormhole_statics_check` (the editor's type box), `wormhole_lines_check` (snapping off by default, the four spacings, the editor's life), `wormhole_tree_check` (reads `WH_SP`), `mass_sheet_check` (the mutant "a static drawn plain"), `wormhole_menu_check` (the copy row).

**New `tools/page_checks/wormhole_types_set_check.py`,** each case with a mutant, at 1440 and 390 px:
1. B1: a type with no ID gives Mass its type, the default life, the hover card's line and the row's type. B2: it matches no scanned ID.
2. The codes for all 91 pairs, worked out in Python from the page's data blocks; at most 6; the 12 empty pairs.
3. D3: a code, the other side's code, K162 alone then a code, clearing; IDs and `gone` kept; a second load reads the same.
4. D4 and D5: only the picked chip is filled, on both tabs of Mass too; "static" on exactly the statics.
5. D7, D8: an odd type can be cleared; the ID saved all four ways; a wrong one refused; an old single ID isn't written to a side by opening and closing.
6. D10: a Viewer changes nothing and sends nothing. A shared map sends the two `end` ops.
7. D11: each size step; a size you set wins; nothing stored.
8. D13 to D15: the pencil, the focus on opening and after, the copy and its refusal.
9. D16 to D18: spacing with snapping on and off; the direction with the panel open is what it was; no stored value is on, a stored `false` is off.

## 10. Hand test
You need two connected wormhole systems on the Wormholes tab.
1. The boxes sit further apart. Drag one: it steps along the dots.
2. Right-click the line between two systems. Click a type: the other side's K162 lights up too. Click the same type again: both go out.
3. Pick a type, type an ID in its box, then click an empty part of the map. Right-click the line again: both are still there.
4. Click the button at the top of that menu (Mass): the type is filled in.
5. Click the ringed planet (top left) for the System panel, click a connection in its list, then the pencil: the same menu opens.
6. Right-click a system, click the small icon after its name, then press Ctrl+V in any text box: the name is there.
7. In game: compare a hole's size in Show Info with the faint letter the map gives its type.

## 11. Carrying cost (ESTIMATES)
1. Checks: 3 to 4 minutes a full run.
2. Served page: about 2 KB more, less what the editor gives back (741,715 bytes at f0cce3b, ceiling 800,000).
3. CLAUDE.md about 5 lines, LESSONS_LEARNED.md 0 to 1, tools/README.md 1.
4. Later features: read a side's type through B1's reader; a filled chip means picked.

## 12. Order
After 137: it adds rows to a system's menu. 140 puts its sign first in the connection's menu, above these types.

## 13. As built (2026-12-30)
- D17: the direction is judged on 150 center to center whether snapping is on or off (`WH_SP_FIT`), not 144 with it on. With snapping now on for everyone, 144 turned a bushy map top to bottom that had been left to right the day before.
- D8: a box is written only when its text differs from what it showed on opening, so an ID another member changed meanwhile stays.
- A map switch closes the menu first (a half-typed ID is saved on the map it was opened on).

## Sources
| Fact | Source | Checked | State |
|---|---|---|---|
| Each type's destination, total mass and mass per jump | the page's `IT_WH_TYPE` and `IT_WH_LIFE`, made from CCP's data by `tools/gen_wh_table.py` | 2026-12-29 | verified in the repo |
| Where each type can appear | the page's `IT_WH_FROM` (Wanderer's data: a secondary source, already used by Mass and Types) | 2026-12-29 | UNVERIFIED: spot-checks in game would confirm it, open since 083 |
| Which ship size each mass per jump means (D11) | the page's own size words (`IT_WH_INFO_TXT.size`) set against CCP's masses in `IT_WH_LIFE` | 2026-12-29 | UNVERIFIED: hand test step 7 would confirm it |
