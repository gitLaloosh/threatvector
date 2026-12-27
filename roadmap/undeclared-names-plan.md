# A lint for names used but never declared (plan)

Status: **BUILT 2026-12-24** (build queue 128, pull request #140, squash 792d0ef, page unchanged), with 127. Where it differs, agreed at the build review ("yes"):
- **`typeof x` gives a name no pass, nor does what it guards** (sections 3 and 5 say it does): a misspelt name there never throws, its answer is just always "undefined". The page only asks `typeof` about names on the list.
- The reader (`tools/publish/undeclared.js`) uses the publish step's own `resolve` (`tools/publish/short_names.js`), not the prototype's scope code.
- The list is exactly the 80 names the page takes from JavaScript and the browser; one no longer used fails too. `Buffer` is on its own list.
- It also reads `admin.html` and the browser extension's two scripts.
- No trace was run (it needs all 142 page checks): the code was searched instead.
- Carrying cost, real: about 5 s a run (the lint 1 s, the self-test 4 s: 24 cases and 4 mutants), 0 bytes served, 3 lines of rules.

Before the build: PLAN READY 2026-12-22, queued as 128 (the owner: "Yes, queue it (Recommended)"). Written and tried on main dcdd3c6 (v2026.12.22.1). From `claude/roadmap/tool-evaluation-2026-12-22.md` (section 5, point 2). Prototype: `claude/roadmap/undeclared-names-proto/undeclared.js` (its self-test: 0 problems). check_plan_sources: 0 problems.

## 0. In short

A fast lint that fails when the page's script uses a name nothing declares: a misspelt variable in a branch no check happens to run. Tools only: the page doesn't change.

## 1. The owner's decisions

- 2026-12-22, picking what to plan from the evaluation: "Undeclared-names lint".

## 2. Why

- The page is 38,700 lines of script in one file with no compiler in front of it. A misspelt name is only an error when its line runs, and the page checks run the lines their cases reach.
- `check_unused.py` (build queue 114) finds names declared and never used. Nothing finds the opposite.
- Run on dcdd3c6 (1.1 s): **one hit, and it is on purpose**: `Buffer` at line 29143, the Node fallback in `itB64` for the suites that load the page without a browser. So the page is clean today, and the lint costs nothing to adopt.

## 3. What it does

- Reads the page's script with the repo's own acorn. For every name in a place where a name is read or given a value, it looks for a declaration in a scope around the use: a parameter, `var` and `function` (the whole function's), `let`, `const` and `class` (their block's), a `catch`, a class's or a named function expression's own name.
- Otherwise the name must be on a list of what a browser gives a page, kept in the tool. The prototype's list is 158 common browser names, not yet cut down to the ones this page uses; the build cuts it down (the tool can say which listed names the page never uses). After that, **a new name on the list is a new thing the page needs from the browser, added on purpose**: a second, small benefit (`claude/reference/browser-support.md`).
- `typeof X` may ask about anything, and what that question guards may use it (`if(typeof X !== 'undefined') …`, `typeof X === 'function' ? X() : …`).
- A short list of names that exist only outside the browser, each with its reason: `Buffer` (`itB64`'s fallback for the suites).
- It prints each name with its lines and ends "UNDECLARED NAMES: N problems".

## 4. What it can't see

- A name used before the line that declares it runs (the page's own start-up order; four `var`s say so in their comments).
- A property that doesn't exist (`obj.mispelt`): properties aren't names.
- Text handed to the browser to run later (the page has no `eval` and no handlers in HTML, by its CSP).

## 5. The build

- `tools/check_undeclared.py` with its reader in JavaScript beside `tools/publish/unused.js`; the prototype is one Node file and can be taken nearly as it is.
- In the fast lints of `run_checks.py`, with `--self-test`. The prototype's 13 cases: a clean page; a misspelt name in a function that is never run; a `let` used outside its block; a `var` that is the whole function's; a function used above its declaration; destructuring, defaults, rest, `catch` and arrow parameters; a property and an object key are not names; `typeof` and what it guards; a use outside the guard; a browser name not on the list; an assignment to an undeclared name; a class's and a named function expression's own names; a `switch`'s cases sharing one block.
- Two mutants of the reader, so the self-test is shown to fail (for example: `let` treated as the whole function's; the `typeof` guard reaching past its block).
- Optional, for the review: the browser extension's two scripts with `chrome` allowed (tried here: no other hit).
- Listed in `NOT_PAGE` / `NOT_CHAIN` as a lint, so adding it doesn't start a long run. One row in `tools/README.md`, one line in CLAUDE.md's list of fast lints.
- "page unchanged".

## 6. UI rules, info text, long lists, stored data, licence

None: nothing users see changes.

## 7. Carrying cost

- A full run: about one second.
- The served page: 0 bytes.
- The rules: two lines. And one line in the tool's list each time the page starts using a new browser feature.

## 8. For the build review

- 126 decides which tools are public: this one reads only the page and acorn.
- Panel review: not offered (a small lint, undone by deleting it).

## 9. Hand test

None is needed. To see it, in Command Prompt, from your clone's folder (the build session says if its branch has another name):
```
git fetch origin
git switch 128-undeclared-names
py -I tools\check_undeclared.py
py -I tools\check_undeclared.py --self-test
git switch main
```

## Sources

Sources: none (no outside facts). The reader uses the repo's own copy of acorn (`tools/publish/acorn.js`); the prototype's list of browser names is a general one (158 names), which the build cuts down to what the page uses.
