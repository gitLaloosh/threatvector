# Character switcher: Add / Manage characters as heading icons (mockup; built as 109, ridden on 106)

Backlog: "Character switcher: Add character… / Manage characters… look like character names…". It rode on every waiting queue item (the
owner, 2026-12-14: "Rider on every waiting item (Recommended)") and was also queued as 109; it was built in 106's pull request.

Owner's words (2026-12-14): "add character and manage characters are treated like pilot names. need to correct this and i'd
recommend the fix include moving those features to the top rather than the bottom. there are players with 100+ accounts, i dont think
they'd add them all to a tool like this but we shouldn't assume that they wont."; "treat this as a backlog item to include with another
delivery"; long lists "Only the characters scroll (Recommended)"; layout "can we utilize some of the more recent small icon buttons that
other panels have used?"; "show me a mockup and i'll decide on the icons", then his screenshot set to Person + and List (the pick); limit
"keep the limit and have the page say so before the trip to EVE." Plan: `roadmap/sw-icons-plan.md`.

Built on main 6d8dfeb (v2026.12.14.1); the copy in `Claude outputs/sw_icons_mockup.html` was rebuilt by the build session on main 59c47ec
(v2026.12.14.2) with the same scripts. Made-up characters only.

- `patch.py <index.html> <out>`: the prototype fix as text swaps. ctxMenuOpen gains `o.tools` (`.sh-ico` icon buttons on the right of the
  heading, `data-ctx-t`); `.ctx-menu` is a flex column no taller than the window, only `.it-rp-btns` scrolls; the first focus goes to the
  first item, not a tool; chSwOpen passes the two actions as tools (`ico` 'addm' / 'list' → `ctxToolSvgHtml`, constants only). Other menus
  (no tools) draw as before. Also the limit note: `chAddBoxHtml` → `chFullHtml` for a new character while 20 are saved. (The build also
  guards `side.rec` in chSwOpen and has Manage clear a leftover Add box: the plan's "Manage with it closed".)
- `mock.js`: made-up characters, and a dashed MOCKUP bar: Switcher (Icons in heading / Today), Add (Person + = SH_ADDM_SVG, + = SH_PLUS_SVG),
  Manage (Gear = IT_GEAR, List = CHG_LIST_SVG, Pencil = mockup-only), Characters (3 / 11 / 20). Click MOCKUP to hide the bar. "Today" uses
  the patched menu's max-height too, so only its layout is today's.
- `build.py <patched> mock.js <out.html>`: CSP out, mock.js after the page's script → `sw_icons_mockup.html` (sent to the owner 2026-12-14).
- `snap.py <mockup> <dir>`: 1440×900, 1440×600 and 390×844, 3/11/20 characters: the menu inside the window, the list holds only characters,
  two icons 32 px (44 px on a phone), focus on a character, the heading stays while the list scrolls, no sideways scroll, no page errors.
  2026-12-14 on 6d8dfeb: 0 failed. On 59c47ec its phone 20-character scroll step can stop: the mockup runs with no network, so the
  page's "ESI is down" line can appear just after the menu opens, which moves the switcher's button, and the shared menu's rule (076: a
  scroll closes it once its opener moved) then closes it at the scroll. The page itself is checked by characters_check 10b.
- `icons.py <mockup> <png>`: the heading for all six Add/Manage pairs, side by side.
- `limit.py <mockup> <dir>`: 19 and 20 saved at 1440 and 390: the Add icon opens the Characters tab; at 20 the note, no permission list, no
  EVE button; at 19 both. 2026-12-14: 0 failed.

Checks 2026-12-14: check_pii (names list fingerprint eb87f96f…) 0 names; the one embedded image is the page's own CCP login button. On the
patched page: check_ui_rules 0, check_subtext 0, check_html_sinks at its baseline (1487).

Reuse: `button.sh-ico` (Maps popover's New/Join, Access list's Add members), SH_ADDM_SVG / SH_PLUS_SVG / IT_GEAR / CHG_LIST_SVG, the shared
menu. New on purpose: `.ctx-mt` / `.ctx-tl` (a heading with tools; no menu heading had buttons before), `ctxMenuToolsHtml`.
