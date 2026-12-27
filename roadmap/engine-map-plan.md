# A map of the engine function (plan)

Status: **BUILT 2026-12-24** (build queue 127, pull request #140, squash 792d0ef, page unchanged), with 128. Where it differs, agreed at the build review ("yes"):
- The reader (`tools/publish/engine_map.js`) uses the publish step's own `resolve` (`tools/publish/short_names.js`), not the prototype's scope code. The figures are the same as section 2's; one `sort` of cuts gives slightly different section lines than the research note's table.
- "Changed inside" also counts `Object.assign(x, ...)`, `delete x.a` and a target inside a pattern; a default inside a pattern is followed (section 3 says it isn't). In today's engine this changes no figure.
- `tools/engine_map.py` is also listed in `tools/check_picker.py`; `run_checks.py`'s list alone would still have started the full run.
- No trace was run (it needs all 142 page checks): the code was searched instead. No page check, chain step or server test names the tool.
- Carrying cost, real: 4 s a run (the self-test, 18 cases and 4 mutants), 0 bytes served, 3 lines of rules.
- `handtest.cmd main start` rode along.

Before the build: PLAN READY 2026-12-22, queued as 127 (the owner: "Yes, queue it (Recommended)"). Written and tried on main dcdd3c6 (v2026.12.22.1). Research: `claude/roadmap/engine-split-research.md`. Prototype: `claude/roadmap/engine-map-proto/engine_map.js` (its self-test: 0 problems). check_plan_sources: 0 problems.

## 0. In short

A small tool that prints, from the page as it is, the shape of `estimateHpAndDps`: its sections, what each takes in and hands on, its large blocks, and for one name or one range of lines where things are declared, changed and read. Tools only: the page doesn't change.

## 1. The owner's decisions

- 2026-12-22, from the evaluation: "Split the engine before 117".
- 2026-12-22, after `engine-split-research.md` (one closure of 411 shared names, no narrow place to cut): "A map now (Recommended)", and for the note on 117 and 118: "Take it off now (Recommended)" (done the same day).
- Not chosen: pulling out the nine blocks with a narrow edge, or stages over one shared object.

## 2. What it prints

Run on dcdd3c6 (0.8 s):

- **The head line:** lines 15221-19470 (4250), 429 top-level statements, 411 names of its own, 102 of them changed after the statement that declares them; names shared across a cut: 10 to 179.
- **Sections,** cut at the narrowest places at least 250 lines apart (`--gap`): lines, length, names taken in, names handed on. Eleven today.
- **Blocks** of 40 lines or more (`--block`): lines, length, names read, names given a new value, names changed inside. Twelve today.
- **`--name <name>`:** its kind, the line that declares it, where it is given a new value, where it is changed inside, where it is read. Example: `cargoResolvedWeaponCount`: let, declared at 18095, given a new value at 18169, read at 18310, 19197, 19205.
- **`--lines <from>-<to>`:** what that range takes in, gives a new value to, changes inside and hands on, by name. Example: 17174-17234 takes in 6 names, gives none a new value, changes `categoryMods` inside.
- **`--fn <name>`:** another top-level function (`gdDossier`: 899 lines, 86 names, 2 to 28 shared across a cut).

"Its own names" are the parameters and what the function's top-level statements declare. Names declared inside a loop or a nested function are theirs, not the function's.

## 3. What it can't see (it says so in its output)

- **Changed inside** sees a field or index set (`x.a = 1`, `x[i] += 2`) and `push`, `pop`, `shift`, `unshift`, `splice`, `sort`, `reverse`, `fill`, `set`, `add`, `delete`, `clear` called on the name itself. It can't see a change made through another name for the same thing, or by a function the name is passed to.
- A default value inside a destructuring declaration isn't followed.
- So "reads 6, new value 0, inside 1" means "at least": it narrows where to look, it doesn't prove a block is free of side effects.

## 4. The build

- `tools/engine_map.py` (the repo's tools are run as `python3 -I tools/…`), with its reader in JavaScript beside `tools/publish/unused.js`, on the repo's own copy of acorn (`tools/publish/acorn.js`), as `check_unused.py` does. The prototype is one Node file and can be taken nearly as it is.
- `--self-test` on a made-up page, as a fast lint in `run_checks.py`: the head line; one name (declared, new value, read); a name declared inside a loop and a page-level name are refused as "not its own"; a range (in, new value, hands on); a range that changes two names inside; a name changed inside; a range outside the function; a missing function refused.
- The self-test found one fault while this was written (a declaration counted as a read of its own name): keep that case, and give the self-test two mutants of the reader so it is shown to fail.
- It prints; it never fails on the page's shape. No thresholds, no new rule about how big the function may be.
- A new tool file counts as a change that starts a long run until it is listed (`NOT_PAGE` / `NOT_CHAIN` in `run_checks.py`): list it, with the trace that proves no check reads it.
- Words: one row in `tools/README.md`; one line under CLAUDE.md's "Before changing any calculation", step 2 ("`tools/engine_map.py` shows where a name in `estimateHpAndDps` is declared, changed and read, and what a range of its lines takes in and hands on").
- "page unchanged": no version, no history note for the page, both sizes as they were.

## 5. UI rules, info text, long lists, stored data, licence

None: nothing users see changes, nothing is stored, no outside service is asked.

## 6. Carrying cost

- A full run: under a second (the self-test).
- The served page: 0 bytes.
- The rules: two lines.

## 7. For the build review

- Whether 117 is built before or after this: the owner picks. 117's queue file points at the research note's table either way.
- Panel review: not offered (a small tool, undone by deleting it).

## 8. Hand test

None is needed: nothing on the page changes. To see it, in Command Prompt, from your clone's folder (the build session says if its branch has another name):
```
git fetch origin
git switch 127-engine-map
py -I tools\engine_map.py
py -I tools\engine_map.py --name cargoResolvedWeaponCount
py -I tools\engine_map.py --lines 17174-17234
git switch main
```

## Sources

Sources: none (no outside facts). The reader uses the repo's own copy of acorn (`tools/publish/acorn.js`), as `tools/publish/unused.js` does; every figure is from the repo's page at dcdd3c6.
