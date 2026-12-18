# pyfa v2.71.0 update: the shield reactive hardener, the update tools' silent pass, new booster effects (build plan, 2026-12-12)

> **BUILT** as v2026.12.18.1 (build queue 102, branch `102-pyfa-2-71`; history doc `dscan-tool-history/2026-12-18_pyfa-2-71-0-update.html`). Pinned pyfa **v2.71.0** (`3cc02d7`), CCP data 3798390. See "Built" at the end.
>
> **Status (at planning):** QUEUED as build queue **102** (`claude/build-queue/102-pyfa-2-71.md`) 2026-12-12 at the owner's "yes". Research session, from `main` 2b4241b (v2026.12.12.3); groundwork by a helper of the session (a copy of it), its key facts re-checked by the session. Decisions D1–D5 answered 2026-12-12 (section 4). check_plan_sources 0 problems. Backlog: `areas/dscan-backlog-13.md` "pyfa v2.71.0 update". Model: `claude/roadmap/pyfa-2-70-update-plan.md` (035) and the repo's PYFA_CORE.md. Line numbers approximate; find things by name.
> **No mockup:** nothing on screen changes; a fit with the True Sansha Reactive Shield Hardener gets its shield resists.

## 1. Why
- pyfa v2.71.0 (3cc02d7, 2026-12-08) is out; the page is verified against v2.70.1 (7e6b50c). Full check runs flagged it since 087.
- **The page ignores the new shield reactive hardener.** pyfa adds Effect13096 (`effects.py:45259` at v2.71.0) on one module, True Sansha Reactive Shield Hardener (type 98817, group 5272). "13096" appears nowhere in index.html; a module with no RESIST_EFFECTS row that isn't effect 4928 is skipped (~17494), so it adds no shield resist.
- **Our update tools pass silently at v2.71.0.** pyfa moved the armor RAH into `eos/utils/reactiveHardener.py` (`applyReactiveHardener(fit, module, layer)`, imported at `effects.py:24`; Effect4928 now calls it with `'armor'`, `effects.py:16385`). `tools/pyfa_effects.py` `load_effects()` comments out every `from eos… import` line (~34), so 4928 and 13096 raise `NameError` in every generator and the oracle. `gen_resist_table` counts them as unrelated handler errors (29 → 31) and still prints "up to date"; `compare_resists` then shows 8 of 295 fits differing, all RAH fits, because the oracle skipped the RAH (e.g. a Megathron constructed fit, armor kinetic oracle 67.566% vs page 70.949%; the page is right). A two-line scratch fix (below) gives 0 of 295 at both tags.

## 2. What changed in pyfa (v2.70.1..v2.71.0, eos/ and staticdata/)
| Commit | Change | Page |
|---|---|---|
| b79aaae | RAH logic moved to `eos/utils/reactiveHardener.py`; Effect13096 (shield); `rahPatternOverride` renamed `reactiveHardenerPatternOverride` | resist-calc, loader, oracle |
| 1dd8e0c | static data, client build 3724492 → 3798390 | GAME_DATA_PENDING cleared |
| 951e560 | Effect8291 (afterburner speedFactor from `speedFBonus`) on the Wightstorm Cetana boosters; 446/485/2803/3196/5189 now also on Wightstorm boosters | implant table |
| b6b783c | Cryonic set 13082–13095 (overload only) + Cryonic Synchronizer | out of scope (D5); generators skip |
| a16df1c | Effect13098 Volatile Ice Storm (system, overload) | none |

- **Armor RAH: no behaviour change.** `reactiveHardener.py:27-138` is v2.70.1's Effect4928 body (`effects.py:16368`) with the layer a parameter; only the `'disable'` branch passes `**kwargs` (the page has no disable path). `pyfaRahAverage` (~6547) is layer-neutral already.
- pyfa master is one commit past the tag (42df937, effect descriptions only).
- v2.71.0's data is client build 3798390 (`staticdata/phobos/metadata.0.json`), the build `GAME_DATA_PENDING` (~10899) waits on: `{verified: 3724492, build: 3798390, …}` becomes verified 3798390, nothing pending.

## 3. What to build
1. **Pin v2.71.0** (D1): manifest pyfa block (version, 3cc02d7, data 3798390), PYFA_CORE.md, the history doc.
2. **Loader fix + guard (do first):** `load_effects()` also executes pyfa's `eos/utils/*.py` helpers that effects.py imports (at least `reactiveHardener.py`) into its namespace; the oracle's module stub (`pyfa_fit_oracle.py` ~242) gets `reactiveHardenerPatternOverride = None` besides `rahPatternOverride`. **Guard:** a handler error on an effect the page ports itself (4928, 13096) fails the generator instead of counting as unrelated (self-test: drop the loader line → the generator must fail). LESSONS_LEARNED: "up to date" while a handler errored.
3. **resist-calc (re-lock):** `RAH_EFFECT_ID` (~7674) becomes a map by effect, 4928 → armor, 13096 → shield; each instance's start resonances and shift amount from that layer's `RESIST_ATTRS`; `pyfaRahAverage` run on that layer, result applied preMul to it, as 4928 today. Both run late on different layers: a fit with both needs no order rule. The manifest mirrors `eos/utils/reactiveHardener.py`; `gen_resist_table` skips and reports 13096 as it does 4928 (D2).
4. **Generators:** `gen_module_state_tables --write` (13082 'o', 13096 'a'); `gen_implant_table` skips `heatDamage` (overheat) rows (today it crashes: "booster effect 3196: filter not expressible"), then `--write` (adds booster:8291, booster:5189); `gen_sync_table` treats the Cryonic set as overload-only and skips it, with a check that every attribute it writes is an overload attribute (5 problems today); `gen_speed_table` hashes the prop effects' handler code only, not their description text (D3: only "Used by" counts changed); `gen_intel_tables --write` (two Chinese ship names).
5. **Game data:** `GAME_DATA_PENDING` verified 3798390.
6. **METHODOLOGY.md** lines naming the armor RAH (~24, ~26): "and the Reactive Shield Hardener". DEVIATIONS.md: no new row (D2 ports it).

## 4. Decisions (2026-12-12, multiple choice)
- **D1 Pin:** [stated] "v2.71.0 (Recommended)".
- **D2 Shield RAH:** [stated] "Port it now (Recommended)".
- **D3 Speed check:** [stated] "Ignore description changes (Recommended)".
- **D4 Hand test:** the owner's pyfa updated to v2.71.0 and screenshots (section 7).
- **D5 Overheating:** [stated] "out of scope but prioritize support for overheating. flag it as high priority if we already have a backlog item for it (which i think we do)." → the Cryonic modules and ice storm stay out; the backlog item "Overheat state (module-state plan D5)" is now High.

## 5. Dry run at v2.71.0 (helper, scratch, 2026-12-12)
refresh_golden_fixtures: 0 of 295 fits change. Up to date: weapon range, hull damage, mode, EWAR, cyno, wormhole types, projected, self-active (resist only after the loader fix). With the loader fix: compare_resists, compare_implants (21), compare_speed (295), compare_fit_stats (295), compare_ewar (128) all 0 mismatches. Effect audit: no MISSING/EXTRA/DIFF. The full `--run` chain (regression suite, capSim) was not run: the build runs it.

## 6. Checks and goldens
- Constructed goldens vs the oracle: True Sansha RSH active alone; with a shield hardener and a Damage Control (preMul stacking); offline; RSH + armor RAH on one fit; Wightstorm Cetana booster + afterburner (speed); Wightstorm Manasikara booster + lasers (tracking); True Sansha Synchronizer counting the RSH (`rigSetTrueSanshaModule`).
- The loader guard's self-test (mutant: no helper loading). check_module_states: the RSH's active/online states.
- The usual chain, `pyfa_update_check --run`, page size.
- **Info text:** none (no CARD_INFO line names the RAH). **UI rules:** none touched. **Stored data:** none.

## 7. Hand test
After the build session gives the branch (commands complete at delivery): in pyfa v2.71.0 (Help → About shows 3798390), one fit with the True Sansha Reactive Shield Hardener active, and one with a Wightstorm Cetana booster and an afterburner; screenshots of resists and speed beside the page's numbers for the same EFT.

## Sources
| Fact | Source | Checked | Status |
|---|---|---|---|
| v2.71.0 = 3cc02d7, v2.70.1 = 7e6b50c; master 42df937 one commit past | `git ls-remote --tags` and `git log` on https://github.com/pyfa-org/Pyfa (not a secondary source: pyfa's own repository) | 2026-12-12 | verified |
| Effect13096 calls `applyReactiveHardener(fit, module, 'shield')`; Effect4928 calls it with 'armor'; helper imported from eos.utils.reactiveHardener | pyfa v2.71.0 `eos/effects.py` lines 24, 16385, 45259–45266 (not a secondary source: pyfa's own code) | 2026-12-12 | verified |
| The armor RAH algorithm is unchanged apart from the layer parameter and the disable branch's kwargs | pyfa v2.71.0 `eos/utils/reactiveHardener.py` 27–138 vs v2.70.1 `eos/effects.py` 16368–16484 (not a secondary source: pyfa's own code; compared by the helper) | 2026-12-12 | verified by the helper; the session confirmed both locations |
| Type 98817 True Sansha Reactive Shield Hardener, group 5272, published | pyfa v2.71.0 `staticdata/fsd_built/types.5.json` (not a secondary source: pyfa's copy of CCP's data) | 2026-12-12 | verified |
| v2.71.0 ships client build 3798390 | pyfa v2.71.0 `staticdata/phobos/metadata.0.json` (not a secondary source: pyfa's copy of CCP's data) | 2026-12-12 | verified |
| Effect8291 and the Wightstorm boosters; Cryonic effects 13082–13095; Effect13098 | https://github.com/pyfa-org/Pyfa commits 951e560, b6b783c, a16df1c, `eos/effects.py` (not a secondary source: pyfa's own code; read by the helper) | 2026-12-12 | verified by the helper |
| The True Sansha RSH's resists in game match pyfa | none | 2026-12-12 | UNVERIFIED: the owner's in-game Show Info beside his pyfa v2.71.0 screenshot (hand test) |
| The page's speed path applies implant-table module rows to an afterburner's speedFactor | none | 2026-12-12 | UNVERIFIED: the Cetana golden through compare_speed and compare_implants |
| The RSH counts toward the True Sansha Synchronizer in the page's sync pre-pass | none | 2026-12-12 | UNVERIFIED: the Synchronizer golden |
| The full `--run` chain passes at v2.71.0 | none (not run in the research sandbox) | 2026-12-12 | UNVERIFIED: the build's own full run |

## Built (2026-12-18, v2026.12.18.1)
Where the build differs from the plan above:
- **Review (2026-12-18):** pyfa had no newer release (master `42df937`, effect descriptions only) and EVE's newest build was still 3798390. Every
  source above was opened again and holds. One step joined `--run` since the plan: `gen_wh_sites.py` (106), up to date at v2.71.0.
- **Info text was not "none":** the Resistances panel (`rs`) named "a Reactive Armor Hardener"; it says "a reactive hardener (armor or shield)" now.
  PYFA_CORE.md's resist-calc row and DEVIATIONS.md's damage-profile row named the armor hardener too (no new DEVIATIONS row).
- **The loader:** runs every `eos/utils` helper effects.py imports when the helper imports nothing from eos, and stops when an imported name is
  neither run nor stubbed (the guard at load time, more than the plan's per-effect guard, which is kept in `gen_resist_table`). `--self-test` with its
  mutant is a fast lint. LESSON #203.
- **The layers come from pyfa's code:** `pyfa_effects.reactive_hardeners()` reads `{effect: layer}` from each handler, and `gen_resist_table` writes it
  as the generated `REACTIVE_HARDENERS` (not a hand-written map). `RAH_EFFECT_ID`, `RAH_GROUP_NAME` and the unused `isRAH` went.
- **The Cryonic set:** `gen_sync_table` follows each bonus through every handler that reads it and skips a set ending only in overheat attributes read
  only by overheat effects (the check the plan asked for); a mutant counting only `heatDamage` as overheat brings back the 5 problems.
- **The implant generator** skips rows on `heatDamage` only (Effect3196's).
- **Goldens:** seven, as section 6 lists, but the RSH "offline" case is "online" (an active effect, so online already adds nothing; it tests
  `EFFECT_STATE_TYPE` 13096 'a'). The Omen's Synchronizer pins passed before the build: the page already counted the RSH through Effect12990.
- **The full `--run` before any change** failed more steps than the plan's dry run named (modes, every golden fit, projected, neutralizers, damage
  chart, matchup): all from the oracle skipping the armor hardener; the history doc has the list and the run after.
- **A 035 bug, found by the Omen golden** (LESSON #182 again; the owner was told at delivery): the True Sansha Synchronizer's afterburner cap-need
  penalty (Effect13005) sat in `SIEGE_FAMILY_REMOTE_REP_EFFECTS`, read only for siege modules. Moved to `MODULE_ATTR_MOD_EFFECTS` (PYFA CORE
  `cap-rep-effect-tables`, re-locked); `audit_effect_tables.py` refuses such a row now. The Omen pins its capacitor drain (19.2 GJ/s).
- **After the build:** the full `--run` at v2.71.0 has every table up to date and every comparison at 0 mismatches over 302 golden fits.
