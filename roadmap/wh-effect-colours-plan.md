# Wormholes System panel: effect numbers green for a buff, red for a debuff

**Status:** BUILT 2026-12-12, v2026.12.12.2, branch `093-094-colours-acl` (delivered with 094 in one pull request, as 094's ORDER line asked); see "Built" at the end. Was: PLAN READY 2026-12-11, queued as 093 (`claude/build-queue/093-wh-effect-colours.md`; the owner: "yes"). Written by the research session against main c517008, v2026.12.11.3. No mockup (owner's choice, D5). check_plan_sources: 0 problems.

Backlog: [[dscan-backlog-12]] "Wormholes System panel: effect numbers green for a buff, red for a debuff".

## 1. What and why

[stated] 2026-12-11 (a screenshot of the System panel's Effect rows for a C3 Cataclysmic Variable): "effect values should be green for bufffs and red for debuffs".

Today (index.html at c517008):
- The System panel shows a J-space system's effect as label / value rows under its Effect line: `whEffKvHtml` (~37021) draws `<div class="wh-kv" data-wh-eff>` from `whEffRowsHtml` (~37026), each row a `<span>` (the words) and a `<b>` (`whEffPct(v)`: "+58%", "−29%"). Every `<b>` is the same colour (`.wh-kv > b{color:var(--text)}`, ~3550).
- The numbers come from `IT_WH_EFF_MOD` (~33920): 6 effects × classes 1–6, 31 lines in all, written by `tools/gen_wh_table.py` from CCP's beacons; the words come from the generator's `EFF_WORDS` (28 distinct lines).
- `whEffLines(id)` (~36377) gives `[[words, percent], …]` for a system.

The sign alone doesn't say buff or debuff: "Capacitor recharge time +29%" (Cataclysmic Variable) is a debuff, and a Pulsar's "Capacitor recharge time −" is a buff.

## 2. Decisions

- **D1 Whose side** (2026-12-11, multiple choice, [stated] "Yes, own-ship side (Recommended)"): every line is judged from your own ship's side. A bigger number is better, except for the lines where a smaller number is better (D2). So a weaker web, painter or remote rep is red; a stronger neut or smartbomb is green; more damage taken is red.
- **D2 "Smaller is better" lines** (the seven, as put to him with D1): `Inertia (align time)`, `Capacitor recharge time`, `Missile explosion radius`, `Armor damage taken`, `Shield damage taken`, `Signature radius`, `Overheat damage to modules`. Every other line (the other 21 words) is bigger-is-better. A line is green when it helps (bigger on a bigger-is-better line, smaller on a smaller-is-better one), red when it hurts. No line in the table is 0 (all 6 × 6 rows checked from `IT_WH_EFF_MOD` at c517008), so there is no neutral case; a 0 would stay uncoloured.
- **D3 What's coloured:** only the number (`<b>`); the words stay dim. The sign stays ("+58%", "−29%"), so the colour is never the only clue.
- **D4 Where:** only the System panel's rows. Intel's map hover (`itWhJwTitleHtml` ~34586, a plain-text `title`) can't be coloured and stays as it is.
- **D5 No mockup** (2026-12-11, multiple choice, [stated] "No mockup (Recommended)").

Example, the screenshot's C3 Cataclysmic Variable: Capacitor capacity +58% green; Capacitor recharge time +29% red; Local armor repair −29% red; Local shield boost −29% red; Remote armor repair +58% green; Remote shield repair +58% green; Remote capacitor transfer −29% red.

## 3. The change

1. A constant beside `whEffPct` (~36381):
   `const WH_EFF_LOW = new Set(['Inertia (align time)', 'Capacitor recharge time', 'Missile explosion radius', 'Armor damage taken', 'Shield damage taken', 'Signature radius', 'Overheat damage to modules']);`
   with a comment: the lines where a smaller number helps your ship (the owner, D1/D2); the words are `tools/gen_wh_table.py`'s `EFF_WORDS`, so a renamed line there must be renamed here (the check in 4 fails until it is).
2. `whEffRowsHtml(l)`: each `<b>` gets `class="good"` when `v > 0 !== WH_EFF_LOW.has(w)` and `v !== 0`, `class="bad"` when it hurts, none at 0. Built through `escapeHtml` like the rest of the line (check_html_sinks counts stay as they are).
3. CSS, beside `.wh-kv` (~3550): `.wh-kv > b.good{color:var(--it-clear);} .wh-kv > b.bad{color:#f08b7e;}`: the pair the page already uses for "ok" / "bad" text (`.it-alias li.ok` / `li.bad`, ~2755). Measured contrast on the panel backgrounds (#12171c / #161c22): #3fb950 7.1 / 6.8, #f08b7e 7.5 / 7.1, against the 4.5:1 floor for text this size. `var(--danger)` would be 4.3 / 4.1, under it, which is why the page writes #f08b7e for red text.

Nothing else changes: `whEffTxt`, the hovers, `IT_WH_EFF_MOD` and the generator stay as they are.

## 4. Checks (in `tools/page_checks/wormhole_effects_check.py`)

- The check keeps its own table of all 28 lines with their direction, written from the owner's rule (D1/D2), not read from the page: the 7 of D2 smaller-is-better, the other 21 bigger-is-better.
  - Every line in `IT_WH_EFF_MOD` is in that table (a new or renamed line in a game update fails the check until someone decides its direction).
  - Every word in the page's `WH_EFF_LOW` is a line in `IT_WH_EFF_MOD` (a typo can't hide).
- The case that walks every effect at every class (the one that compares `whEffLines` with the table's row) also reads the System panel's rows for one system per effect (`ROWS`, ~56, extended to return each `<b>`'s class) and checks good / bad against the check's own table.
- The screenshot's example (a C3 Cataclysmic Variable) row by row as in section 2.
- Computed colours: one good and one bad `<b>` read with `getComputedStyle` are rgb(63, 185, 80) and rgb(240, 139, 126).
- Mutants:
  - one word dropped from `WH_EFF_LOW` → fails;
  - good and bad swapped in `whEffRowsHtml` → fails;
  - the CSS rule for `.bad` removed → the colour case fails.
- The usual checks: `check_ui_rules`, `check_html_sinks`, `check_subtext`, page size (a few hundred bytes).

## 5. UI rules it touches

- Colour: existing colours only (`var(--it-clear)`, and #f08b7e, which the page already uses for red text in 9 places); no new token. Colour plus the sign: never colour alone.
- No new control, button or tag; nothing on the map canvas (rule A, map controls neutral, isn't touched: these are panel text rows).
- Phone: the same rows, same size; no layout change.
- Drawing cost: none (the rows are drawn when the panel is, as today).

## 6. Info text it touches

None needed. `whmap` "[Focus and adding]" says the System panel shows the system's "effect and its numbers", which stays true. The whmap ⓘ was at its 420-word cap at 091, so no words are added; the colours explain themselves beside the sign. The build re-checks against its diff.

## 7. Reuse, don't add

| Piece | Page's own |
|---|---|
| the rows | `whEffRowsHtml` / `whEffKvHtml` (one attribute added to the `<b>`) |
| green / red text | the colours of `.it-alias li.ok` / `li.bad` |
| New | `WH_EFF_LOW` (the owner's direction rule has no home yet); two scoped CSS rules (`.wh-kv > b.good / .bad`, the panel's rows have no colour today) |

## 8. Stored data

None.

## 9. Hand test

1. `git fetch origin && git switch <branch>` (the build session names the branch), then `python3 -m http.server 8000` in the repo folder, open http://localhost:8000. Back to main afterwards: `git switch main`.
2. Wormholes tab: add or pick a J-space system with an effect (any C1–C6 with a Pulsar, Wolf-Rayet, Cataclysmic Variable…; + Add with a J-code works) and open the System panel.
3. The Effect rows: each number green or red as section 2 (e.g. a Pulsar's "Capacitor recharge time −" green, "Signature radius +" red), signs still shown.
4. At phone width (390 px, the browser's device view): the same.

## Sources

| Fact | Source | Checked | Status |
|---|---|---|---|
| Text needs a contrast ratio of at least 4.5:1 (3:1 for large text, 18 pt or 14 pt bold); 12 px is normal text | W3C, WCAG 2.2, 1.4.3 Contrast (Minimum), https://www.w3.org/TR/WCAG22/ | 2026-12-11 | verified |
| Which effect lines help or hurt a ship (the direction of each of the 28 lines) | the owner's decision (D1, D2), not an outside fact; the numbers themselves are CCP's beacons already in the page (`IT_WH_EFF_MOD`, `tools/gen_wh_table.py`, sourced there) | 2026-12-11 | verified (owner's rule) |

## Built (2026-12-12, v2026.12.12.2)

- As planned: `WH_EFF_LOW` beside `whEffPct`, the two CSS rules beside `.wh-kv`, the colour on the `<b>` only, the sign kept, Intel's hover untouched.
- Differs from the plan: the class is worked out by a small helper, `whEffGood(w, v)` ('good', 'bad', or '' at 0), and written as `class="${escapeHtml(...)}"` on every `<b>` (an empty `class=""` at 0, which never happens in today's table): `check_html_sinks` refuses a conditional attribute that isn't a builder.
- The check (`wormhole_effects_check.py`, part `colour`): its own table of the 28 lines (7 smaller-is-better, 21 bigger); every line in `IT_WH_EFF_MOD` in it; the page's `WH_EFF_LOW` equal to its 7 (not only inside the table); one C3 system of each of the 6 effects read from the System panel, each number's class against the table; the owner's C3 Cataclysmic Variable row by row; computed colours rgb(63, 185, 80) and rgb(240, 139, 126). Three new mutants (a word dropped from `WH_EFF_LOW`, good and bad swapped, the red rule removed), each failing.
- Info text: checked; none (the whmap ⓘ stays at 420 of 420 words).

