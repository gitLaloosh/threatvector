# Plan: the faster way goes out cold first when hot is likelier to strand a ship

Status: **BUILT v2026.12.29.1** (build queue 135), with section 3a's changes. Written on main 31888f2 (v2026.12.27.2). One small page fix, ahead of the Cheat Sheet tab and the types list (`mass-cheat-sheet-plan.md`).

## 1. What the owner asked
- [stated] 2026-12-28: "should the tool recommend any cold jumps in that trip happen before any hot jumps?", then "i'm fine w/ suggesting out hot if the numbers say it's alright. i was thinking more so about any final trip with any cold/hot combo that might strand a ship if the hot jump were to occur first."
- [stated] 2026-12-28 "ok good" to several ships in one jump going lightest first (already so).
- [stated] 2026-12-28, on how this fix ships: "On its own, first (Recommended)".

## 2. What main did
- The main step already follows the rule: when nothing is safe, `hmNext` sorts by least stuck, then least risk. Over 10,106 trips (5 ship sets, 4 hole types, roll and crit, starting fresh, under 50% and under 10%; made-up masses) it never sent a ship out hot when the same ships colder were less likely to be stuck.
- **The faster way didn't** (`st.fast`, end of `hmNext`). It only looked at groups at least twice the safe step's mass, so a Megathron out hot (296,800 t) passed beside an Onyx out hot (130,800 t) and the same Megathron out cold (196,800 t) was never looked at. 1,464 of 2,653 faster ways the planner built were like this.
- Example: D382 at less than 50%, roll, one Megathron and an Onyx finisher. Before: Megathron out hot, about 1 in 8 stuck. Now: out cold, about 1 in 131.

## 3. What to build (as planned; 3a changes it)
- **D1** After the faster group is picked as before, take the same ships in the modes least likely to be stuck, if that is strictly less than the picked group's.
- **D2** The faster card says why when D1 changed it: "Out cold first: going out hot is likelier to strand it." In the card's own `.hm-sub` class, which a phone already hides. A flag on `st.fast` (`coldFirst`), set where `isFast` is.
- Nothing else moves: the same ships are sent, so a kept finisher still never goes (080 D6); `hmFaster` still decides whether the card is offered at all; the safe step is never changed.

## 3a. Changed at the build review (2026-12-28; the owner: "yes")
Section 3's D1 was tried on 13 made-up fleets, 6 hole types, roll and crit, on main eb1a111. For Megathrons with an Onyx marked Finisher it works as written. With a HIC that isn't a finisher it doesn't: its ZPME version nearly always wins with no risk at all, so 197 of 1,170 offered cards went (often the same step as the safe one), and 29 said "Risky · can close early" with no odds. So:
- **D1:** the replacement must also still carry a risk (`c.risk > 0`: a trip with none is the safe step's business), and no ship is switched to ZPME: hot ships go cold, nothing else changes. A ship the picked group already sends in ZPME stays so.
- **Offers that go:** 33 of 1,170 (two Megathrons and an Onyx finisher: 6 of 112), where the trip sent cold is no quicker than the safe plan. `hmFaster` decides, as before.
- **D2:** the line is "Out cold first: going out hot is likelier to strand a ship." (about a third of the changed cards send several ships), shown only when no ship in the trip goes hot.
- Mean chance of being stuck over the offered cards: about 12% before, 9% after.

## 4. Mockup
`mass_plan_mockup.html`, scene "Faster way, cold first" (Layout: Today | After). Its scripts stay in the Project (`claude/roadmap/mass-cheat-sheet-mockup/`) until the Cheat Sheet item (136), which owns its other scenes, is built.

## 5. UI rules it touches
One line of text on an existing card, in an existing class. No new control, colour or class. No conflict found.

## 6. Info text it touches
None. `whmap#mass` [Safety] stays true.

## 7. Checks (`tools/page_checks/wormhole_mass_check.py`)
- `calc135`: 8 fleets (finishers, and HICs that aren't), D364, D382, N062 and H296, roll and crit, fresh, under 50% and under 10%: every faster way met on the steps shown is worked out again from every group weighed; the D382 example goes out cold.
- `fast`: the line on the D382 card, offered and in use, never on the safe card, nor where the picked group was already the least stuck.
- Mutants: kept hot; a trip with no risk; a ship put in ZPME; the line with a ship still hot; the line on every faster way; no line; the reason lost beside the look-ahead's step. Two older ones follow the lines they break.

## 8. Hand test (the owner)
In Command Prompt, in your clone's folder:

```
tools\handtest\handtest.cmd 135-faster-cold-first
```

It switches to the branch and opens Chrome on http://localhost:8000 (the version at the top right reads v2026.12.29.1). This local page keeps its own fits, apart from the live site's.

1. **Save two test fits.** Press **Fit** in the strip at the top right. If a list of fits shows, press **+ Add a fit**; if none is saved yet, the paste box is already open. Paste this and press the amber save button (**Save as my fit** or **Save to My Fits**):
   ```
   [Megathron, Hand test]
   Damage Control II

   500MN Microwarpdrive II

   Large Higgs Anchor I
   ```
   Press **+ Add a fit** again, paste this and press **Save to My Fits**:
   ```
   [Onyx, Hand test]
   Damage Control II

   500MN Microwarpdrive II
   Zero-Point Mass Entangler

   Medium Higgs Anchor I
   ```
   Press Escape to close the panel.
2. **Set up the hole.** Open the **Wormholes** tab and press **Mass** above the map. Under Hole pick **Another hole (type it)** if it isn't picked, and type `D382` in the Type box. Show Info says now: **< 50%**. Goal: **Roll it**.
3. **Pick the ships.** If ship rows are listed from an earlier test, remove them with the button at the end of each row, so only these two are in the list. Press **+ Ship** and pick **Megathron · Hand test** in the new row; press **+ Ship** again and pick **Onyx · Hand test**. Press **Finisher** on the Onyx's row. The Megathron should read 296,800 t hot and 196,800 t cold, the Onyx 130,800 t hot. Press **Show the steps**.
   - Pass: two cards. The left one says Safe, Onyx OUT HOT. The right one says Risky, **Megathron OUT COLD**, "About 1 in 131 stuck" and "Out cold first: going out hot is likelier to strand a ship." (On the live site today it says OUT HOT, about 1 in 8.)
4. **Use it.** Press the right card. Pass: it says ✓ In use and keeps the line; the left card doesn't have the line.
5. **When cold is already the safe way, hot stays on offer.** Press the pencil icon (its hover says Change ships or goal). Type `D364` in the Type box, keep < 50% and Roll it, remove the Megathron's row and press **Finisher** on the Onyx's row to turn it off. Press **Show the steps** (or **Start over**, if that shows instead). Pass: the left card says Safe, Onyx OUT COLD; the right one still offers Onyx OUT HOT, about 1 in 12 stuck, without the "Out cold first" line.

Afterwards, close the page's server window, then in Command Prompt, in your clone's folder:

```
tools\handtest\handtest.cmd main
```

If the helper doesn't work, the same by hand, in Command Prompt, in your clone's folder:

```
git status
git fetch origin
git switch 135-faster-cold-first
git pull
py -m http.server 8000
```

Open http://localhost:8000 in Chrome. When you're done, press Ctrl+C in Command Prompt, then:

```
git switch main
git pull
```

## 9. Carrying cost (estimates; the real figures are in the pull request)
1. Check minutes: under 1. 2. Served page: about 0.2 KB. 3. Rule files: 0 to 6 lines.
4. What later features must follow: a faster or riskier offer must not be likelier to strand a ship than the same ships sent colder, unless the colder trip has no risk at all (that is the safe step's) or needs a ZPME.

## 10. Reuse, don't add
The line uses `.hm-sub`. No new CSS class, no new top-level function.

## Sources
Sources: none (no outside facts). The hole masses are the page's own `IT_WH_LIFE`; the ±10% range and the 50% and 10% lines are the planner's existing model, marked UNVERIFIED: in-game readings would settle them (`claude/open-items.md`, section 7).
