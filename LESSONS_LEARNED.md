# Lessons learned: mistakes made here and how to avoid them

This file is for any model or person changing a calculation in `index.html`.
Every entry is a mistake that actually happened in this project. Each entry
covers how it showed up, how it was caught, and the method that works.

The goal is to match pyfa (the community fitting tool) exactly. Use primary
sources only: pyfa's source (`eos/effects.py`, `eos/modifiedAttributeDict.py`,
`eos/saveddata/module.py`, `eos/saveddata/fit.py`, `eos/capSim.py`) and CCP's
SDE / live ESI. Tooling for both is in `tools/` (see `tools/README.md`).

**How to use this file**

0. Start with the **Index** below: one line per entry, grouped by task. Open only the entries that apply; you don't need to
   read the whole file for a page or Intel change.
1. For a calculation change, follow the checklist below **in order**. The order matters:
   - Expected values are derived **before** any code is written. Otherwise you
     tend to derive what your code already does (#3).
   - A new test fit must fail on the current build before you start
     implementing.
2. Each checklist step names the entries it guards against. Read those
   entries when you reach the step.
3. The entries are grouped by the phase where the mistake happens. Their
   numbers are **permanent IDs**: `// LESSON #n` comments in `index.html`
   and the history docs refer to them. Never renumber. A new entry gets the
   next unused number and goes under the phase where it belongs.

---

## Index (read this first)

One line per entry, grouped by what you are about to do. Read the group that matches your task, open the entries that apply, and
follow the checklist below for any calculation change. Entries keep their numbers wherever they sit in the file (`// LESSON #n`
comments point at them); `tools/check_lessons_index.py` (a chain step) checks every entry is listed here once.

**Calculations: finding every source (read before changing how anything is calculated)**

- #1 Finding pyfa handlers with text matching misses some of them.
- #16 Python closures in pyfa handlers (a trap for the recorder itself).
- #19 Skill handlers that filter on the skill itself (another recorder trap).
- #28 A recorder error is a handler you didn't record.
- #203 A reference tool that counts a handler's error as "unrelated" passes the pyfa update that breaks it: pyfa v2.71.0's helper file was stubbed away, so both reactive hardeners failed in every generator and the oracle while gen_resist_table said "up to date". See also #28.
- #2 Gating on group names instead of effects.
- #4 Hand-maintained per-hull tables are incomplete.
- #11 Assuming a hull bonus from memory or trait text.
- #5 "Exhaustively checked, nothing found" was wrong.
- #8 Excluding an attribute as a "collision".
- #18 Reading part of a list, or a stand-in for the real rule.
- #20 The stat isn't only its modifiers: caps, alternate attributes, and the code that consumes it.
- #24 "The default ability" vs everything pyfa switches on.
- #26 Every carrier pyfa runs, not only hulls and modules. See also #181.
- #76 Before modelling an effect, find pyfa's handler for it: it may already say how.
- #62 A generated table covers only the attributes you listed: grep pyfa for every attribute your formula reads.
- #59 A handler's source value is the source's MODIFIED attribute: a script changes it.
- #64 A state gated on one variant's attribute silently drops the other variants.
- #68 A new list of inputs exposes the engine to inputs no fit had: check every one against pyfa.
- #35 "Matches no published item" can mean your test set is missing that item.
- #31 Find where the input really comes from, and size the job by running it.
- #32 pyfa's database is not the SDE.
- #29 pyfa's gaps are not the game's rules, and a control must change something.
- #22 Auditing pyfa: missing attributes, split bonuses, unpublished hulls.
- #27 A reference that swallows errors like pyfa hides its own gaps.
- #172 An effect on an item is not its bonus, and a projected effect's resistance is the effect's own first: read both from the data, not from the plan.
- #173 A handler's own range check is only as good as the distance pyfa passes it: follow the call (pyfa projects drones and fighters at range 0), and name pyfa's two models to the owner.

**Calculations: expected values, fixtures and golden fits**

- #3 Checking the tool against itself.
- #6 Trimmed golden-fit records hid effects.
- #154 A merge that keeps whatever the newer source lacks also keeps what the newer source removed: refreshed fixtures doubled two hull bonuses after a patch. See also #6, #10.
- #213 A made-up entry in a check doesn't show that the real one has the field: run the case once through the real builder. See also #37, #211.
- #37 A fixture built from the code's assumption agrees with the code.
- #9 Comparing different quantities with pyfa.
- #10 Different game data versions.
- #61 A golden fit that tests an input must set it to something the default wouldn't give.
- #40 A ranking metric that leaves out what the pick is for.
- #78 A number can be exactly right and still mislead: check the assumption, not only the arithmetic.
- #108 Don't compute a precise answer from guesses stacked on guesses: show the facts it would be built from. See also #78.
- #81 Mock data must keep the real data's rules, or a check tests a case that can't happen.
- #83 A test double must replace the real thing, not fill in when it is missing.
- #71 A mock that accepts anything can't check what the feature adds.
- #65 New rows in an existing output reach every check that reads it.
- #66 A fetch every fit makes needs a shared fixture, served by every harness.
- #69 Per-copy inputs: keep each copy's place and each copy's state, on both sides.
- #70 A "skip" that a shared helper doesn't know about, and a cycle that isn't only the module's speed.
- #75 A weapon and its charge share a killmail flag: pick items by type, not by flag.
- #67 An input that is a Map reads as empty through Object.keys and JSON.
- #63 When a number is 0, show the cause the tool knows, not a guess about the fit.
- #53 An independent check's exclusions are where bugs hide.
- #181 When pyfa adds a run time or changes the order, the oracle must too: one that skips pyfa's new `earliest` pass reports false mismatches against pyfa itself.
- #182 A pin taken from the tool where the comparison skips that stat checks nothing: the 'Vigilant' amplifier's active bonus never reached the page, and its pin said so. Again in 102: the True Sansha Synchronizer's afterburner penalty, in the same siege-only table (the audit refuses that now).

**Calculations: implementing (pyfa's math, stacking, rounding, states)**

- #23 pyfa math and tool choices mixed together.
- #25 A locked "port" that wasn't, and pooling that lost three rules.
- #7 Wrong stacking penalties.
- #14 Counting the same bonus twice.
- #15 pyfa rules that are easy to get wrong.
- #17 One module, two kinds of effect (module states).
- #30 A name that resolves is an item, not necessarily the right kind of item.
- #34 JavaScript rounds a tie up; pyfa rounds it to even.
- #170 A value stored rounded is rounded again wherever it is shown: work the shown value out in one place, and check every item against it.

**The page: layout, controls and what people see**

- #33 Check a layout at a real phone width, with mobile emulation. See also #103.
- #103 A mockup shows the look, not the room: measure the real container before building to its numbers. See also #33, #46.
- #38 A new grid row under a sticky column gets covered when you scroll.
- #39 An override inside `:has()` lost to the general rule it was overriding.
- #44 A control that appears when a value changes moves the page.
- #45 Measuring a hidden element gives 0. See also #169.
- #46 A pop-up checked in one place can open off the screen in another. See also #103.
- #55 Flex items are centred, not set on a baseline.
- #73 What's inside a closed <details> still has a box.
- #96 A scroll area inside the page must not trap the wheel; test scrolling with the mouse over it.
- #41 A mockup on a page the canvas doesn't open on.
- #87 Read a mockup's numbers, not only its layout.
- #42 A card's name typed in many places drifts apart.
- #43 A collapsed card that only updates while it's open.
- #48 Moving text into a hover hides it from checks that read the page.
- #49 Two controls for one setting: one owner, both redraw from it.
- #50 A choice that can become impossible: keep it, mark it, say why.
- #52 An input's value attribute is where it started, not where it is.
- #56 A rename changes what people see, not where their data lives.
- #60 A marker the checks wait on is a contract: new text in that element must not contain it.
- #79 Removing an element removes everything it did, not only what it showed.
- #84 One state, one control: a second place may show the state, not switch it (the switch lives where the thing is, #95).
- #86 A partial redraw must cover everything that can change while it is the only redraw.
- #95 Put a control where people look for it, and don't let a number say something it doesn't.
- #97 A limit the user can't see reads as a bug: name it where they set things.
- #101 A component's border shorthand quietly cancels the site's focus rule: measure each state, then write the rule down and check it.
- #104 escapeHtml() doesn't escape quotes: a value in an attribute needs `&quot;`. **Superseded by #144** (escapeHtml escapes quotes itself now).
- #107 One meaning drawn twice drifts: draw it once and use it everywhere. See also #42.
- #109 A `1fr` column beside fixed and `auto` ones can shrink to nothing: sweep every width the layout spans. See also #103.
- #110 Don't make people pick from a list that is still moving: freeze what they choose from, in a place that holds still.
- #111 A lookup that ignores capitals turns ordinary words into people: match what the person typed, not just the letters.
- #139 A page that catches its own errors shows them on the card, not as page errors: a check must read that error line too.
- #141 A word the reader sets aside can sit inside a name: look names up across it, then decide by the exact spelling. See also #111.
- #142 A sync Playwright check's stand-ins answer only while Playwright runs: never time.sleep, and restart a reader with a new generation.
- #143 Playwright's click scrolls the page to the element first: to test whether a press scrolls the page, press with element.click().
- #144 Escape for the place the text goes: text-node escaping isn't attribute escaping. escapeHtml escapes quotes; attributes are double-quoted. See also #104.
- #145 A security policy the checks switch off is untested: one check runs the page with it on, every other opens with bypass_csp=True.
- #146 Measure rows in a scroll box against the box itself: make it positioned, and never take a sticky row's offsetTop (it moves while stuck).
- #147 A format a plan writes down is a claim, not a source: check it against the provider's own before it becomes a check in code. See also #118.
- #112 Read a short name against what the line is about, not the whole map: a gate word means one of that system's gates.
- #113 Judge a layout at its worst, at the real width: every tag, badge and name at once, in a frame as wide as the window.
- #114 Size a mockup the way the page sizes it, and test with names as long as the real ones: short made-up names hide gaps.
- #118 A claim in a code comment is not a source: find what it rests on before repeating it to the owner.
- #119 A redraw must carry over what the person was doing (focus, scroll) and compare with what it last drew, not with the new state.
- #165 A redraw that keeps a scroll box's place must keep the page's place too: scroll the page into the redrawn part and redraw it several times. See also #119.
- #120 A view rebuilt on a timer costs the machine even when nothing changed: build, compare, skip; draw only what can be seen.
- #121 A list cut to its top rows must still show what was asked for, and its "N more" must open: a selection off screen is a hidden state.
- #122 A heading pinned inside a scrolling list needs its own group box, must cover the list's padding, and whatever is scrolled into view must clear it.
- #123 A check that compares a time-ago text must give it a value that can't tick between the page drawing it and the check reading it.
- #124 Opening an IndexedDB database by name creates it: don't assume its store exists because the version is 1, and don't open one in a check just to look.
- #125 A view that won't redraw while a control inside it has focus will also drop the change that control just made: force that redraw.
- #135 Saving a growing list to localStorage on every event rewrites it all each time: keep a small fixed shape and save on a timer (at most once a second, and on page close).
- #137 A control put where a sheet's backdrop is pressed gets that tap's click when the sheet closes on the press. See also #117.
- #150 A page that leaves for another site can come back from the back/forward cache exactly as it left: undo "in progress" on pageshow, and drop what was kept for the return on a normal load.
- #151 Data read in several requests must change all at once: build the new copy aside and swap it in at the end, or whatever reads it meanwhile uses half of it.
- #152 A press can't redraw the view that holds the control pressed (a list must still open, a file picker's input must survive): change that part in place, and make the view forget its last build.
- #156 A panel opened from inside a heading inherits the heading's capitals and spacing; and text written for a builder must use only the forms the builder draws: render it before trusting it.
- #157 Two things that each replace the login (the return from EVE, a renewal) must never run at once: the later one waits for the earlier, and a stale answer is dropped, never acted on.
- #158 Of several files that each could be the live one, pick by when it was last written, not when it started; and when moving between them, skip what the old one already gave.
- #159 Deleting by name deletes what the name once meant: before removing a feature's code, checks or CSS, find every live caller and every class still drawn.
- #160 A timing measured at the default setting isn't the feature's timing: time every loop at the setting's largest value, with the step that grows fastest in it.
- #161 "No sideways scroll" can't see a control cut off inside a box that hides its overflow, and a box placed at left:50% wraps in half its parent's width: check each control lies inside its box.
- #162 A sandbox that sets state aside by a list of names doesn't cover state added later: new state the sandboxed builders read (a new store) joins the list in the same change.
- #167 A press and hold that opens a menu under the finger: lifting it clicks the menu's first item. Cancel the release's default (touchend) when the hold opened something. See also #137.
- #176 The `hidden` attribute loses to any rule that sets `display`: an element the code hid stayed drawn. Give such a class its own `[hidden]` rule (or hide through a class), and check the computed display, not the attribute. See also #45.
- #179 A control placed against a row of others is covered when the row grows: list what is placed against it, and measure the phone with everything showing (a fixed `right:` offset beside a row of buttons, every optional control on).
- #183 A mockup made before the items queued ahead of it were built can't show what they added: at the build review, put its new pieces (icons, names, places) beside the page as it is now.
- #184 A control added to a list that wraps is checked at the sizes people use, on every kind of screen: a plan that sized the phone's column missed that a 1440 x 1000 window's column now wraps too.
- #185 A mockup that wraps a page function can hide what the page does around that call: a wrapper that put the view back after a jump hid whPaint's own re-centring in the middle of a drag. Re-check each wrapped path on the real page.
- #186 A function that still handles a place doesn't mean the place still draws the thing: a Near You branch outlived Near You's tickers. Before building on a plan's anchor, check that the builder for that place draws it today.
- #188 A menu drawn in <body> is outside every panel: a panel that closes on an outside press closes under its own menu. When a panel opens the shared menu (ctxMenuOpen), its outside-press rule must skip `.ctx-menu`; test it with a real pointer press, not `element.click()`.
- #192 What belongs to a sticky bar goes inside it: a question drawn just after a pinned line scrolls away behind it. Check it with its box scrolled, on a phone, where the box scrolls.
- #195 A timer that holds the element pressed loses it when the view redraws before it fires: keep its key and look it up again. And a check that flakes only under load can be the page's own race (find it by running copies at once)
- #200 A long job that reports only at its end loses everything when it is cut off: save each piece as it finishes, carry on from what was saved, and never let an unfinished run read as a pass.
- #210 A saved result is only as good as its list of inputs: prove the list by watching what the check opens, never keep a result because a map says the edit can't reach it, and compare the inputs again at the end.
- #212 The longest job, started late, never fits: where work starts only if its whole time limit still fits, start the longest first, and keep what a failure said even when it passes later. See also #115, #200.
- #201 Text people type by hand comes in more shapes than the agreed one, and a paste must never be answered with silence: read what is clear in any order, and say what is missing.
- #199 Controls moved into another container take on its rules; a mutant that dies on the check's own error wasn't caught: the setup steps moved into Intel's settings met "don't redraw the settings in use", and Choose folder showed nothing. Go through one whole first use by hand, and count a mutant as caught only when a case says why, never on a timeout.
- #204 Dropping an overtaken async build's result isn't enough: its caller still draws the state it was overtaken in.
- #205 A plan that takes a piece of the page out names only what it was for: list everything it also carried (an error and its Retry, a note about a cap, an extra request it made) and decide each.
- #206 A prototype's rule ported into a case the prototype never met: the plan's new case needs its own data in the check, or the old rule's arithmetic decides it.
- #207 A plan's model that leans on a setting the locked port hard-codes: the prototype ran a different model from the one its plan describes (pyfa's reload off, so every Sleeper neut ran all wave), and its numbers came from that. Read the port's fixed settings before trusting a prototype's figures.
- #208 "Missing" read as 1 turns never into always: an NPC's EWAR with a chance of 0 was drawn as landing every cycle. Read a field's default from CCP's own attribute, and test the 0 and the missing apart. See also #63.
- #209 A helper that rebuilds the engine's call by hand drops the options added since: pass a changed input through the page's own option builder (chgEngineOptions), and test it on a fit that uses every option. See also #134.
- #211 A cost that should be zero most of the time needs a case where it is zero: run the model with the thing and without it over every record, and compare where nothing should change. See also #163, #165.
- #214 A size that never changed starts to change: look for what starts over when it does (the map's view), and for a guard that asks whether the thing it paints can be seen (an emptied label was never written again). See also #120, #176.

**Checks and test machinery**

- #12 `node --check` passes, the page still breaks.
- #21 A renamed result field silently turned its pins into no-ops.
- #36 Code that runs at page load also runs inside the regression suites.
- #47 One wrong anchor stops a whole patch.
- #51 A collision rule passes trivially when nothing collides.
- #54 "Never" is a time too: give Infinity its own branch.
- #57 "Execution context was destroyed" wasn't a navigation: read the protocol log.
- #58 A pipe write is asynchronous: don't exit right after it.
- #72 A tab a browser extension opens isn't routed on its first load.
- #74 A request log shared by several pages counts the other pages' work too.
- #77 A failure case leaves state behind: the next case in the same page inherits it.
- #80 A check that still passes after a change may never reach the change.
- #82 A lint's pattern can run for minutes on a long data string.
- #94 Guard a whole class of failure with a check on the code, not only a test of today's case.
- #115 Time what the code promises where it makes the promise: a later step's clock flakes on a busy machine.
- #116 Check the checks' data is the verified version: an older pyfa checkout passed nearly every check.
- #117 A button laid under other controls: click it where nothing sits on top, or the click lands on what does.
- #126 A lint that finds a function's body at its first brace reads a default object parameter as the body: skip the parameters first.
- #127 Going to the same page with only a new #fragment doesn't load it again: a check that means a fresh load opens a new page.
- #128 A full-page screenshot resizes the window (so does a phone's address bar): a popup should move on resize, not close.
- #138 A check's setting for the next page load, kept in sessionStorage on a file:// page, can be gone after the goto: put it in the address.
- #129 Made-up killmails must have IDs that grow with time, as zKillboard's do: the page reads its lists newest first by ID.
- #130 A canvas is see-through where nothing is drawn: weigh a colour read with getImageData by its alpha, or a faint glow reads as a solid colour.
- #131 "Recent" isn't "seen": decide whether a one-time effect may still play when its event happens, from who could see it then.
- #132 A plan's layout promise ("one line at these widths") is a guess until the real element is measured with its busiest content.
- #133 A data source's name says what it's about, not what's in it: open one real file before a plan counts on it (CCP's "changes" files hold IDs, not values).
- #134 A plan's promises about the code are guesses until checked against it: who knows the answer, when a timer runs, when text is built. See also #132, #133.
- #136 A replace checked for one match before the edit can match twice after it: check the count where the replace runs (a moved line is a duplicate until the old one is gone).
- #163 A mutant that survives can mean the made-up world never holds the input the code guards against: give the test data that shape, and find the one case only the guard decides.
- #164 A text transform that will meet its own output must leave that output unchanged: test it on what it made (export, import, export again).
- #166 Cutting stored data down for one reader breaks the others: list every reader of that store, and the fields each reads, before trimming it. See also #134.
- #168 A check that reads the real clock (or "main") passes or fails by when it runs: move what the page does at a set time (EVE's downtime) away from the run, and pin an older page to a commit. See also #115.
- #169 Don't measure what's hidden, and don't key a cache on an inline element's width: skip what has no size, key on a real width, measure again when it shows. See also #45.
- #175 A stored field read at start-up runs before the rest of the script: a helper further down (a const not yet set) throws only once that field is saved, so check a reload with every new stored field present. See also #12.
- #171 A reference built for one job carries that job's stubs: pyfa_effects runs every handler with calculateRangeFactor = 1, so projected handlers ran at full strength until the check put pyfa's own back.
- #177 Points standing in for a continuous range can't back a "safe" claim: the real value falls between them. Track boxes that cover the range (kept while any part fits) and test the claim against the exact range; check that a made-up fit's modules all arrived.
- #178 A plan ranked only by risk can be safe and useless: count what each choice costs, and show the trade-off. Cost it in the user's units (time) and offer the cheaper one beside it with its odds, never picked for the user (a held-back finisher: #190).
- #180 A planned mutant can be equivalent to the code: work out whether it changes any result before relying on it (rounding up then comparing with a whole step is the same as comparing the raw value), and mutate what can differ instead.
- #190 "Offered, never picked" is for the riskier choice: a held-back safe step offered beside a risky one closes the hole. The finisher's safe trip was a card beside a risky step, so following the steps closed it; follow a planner's own recommended step to the end, over the whole range, in a check. See also #178.
- #191 A time fixed so a result repeats must not cross a boundary the result depends on: cap it below the next change of state (a polarization ending), so what is shown matches what the game does.
- #193 A stand-in socket must not stall the others, and a made-up sequence number must be put back: no close() inside Playwright's sync socket handlers; restore made-up state right after.
- #194 When state moves to longer-lived storage, check what each race case relied on; and a database is deleted only once every connection to it has closed: a reload that now keeps the token no longer forced the race's renewal (its mutant passed); close the page's own connection before deleteDatabase.
- #198 A `position: fixed` element has no offsetParent: test that it is still there with isConnected, not offsetParent: a check read "closed" and nearly sent the build after a bug that wasn't one.

**Intel and live data (chat logs, zKillboard's feed)**

- #85 A list kept in arrival order isn't in time order.
- #88 In free text, a word that is also a character's name is not a pilot until the domain says so.
- #92 Before fixing what a screenshot shows, read the line that produced it.
- #89 Check a live service's edges from where the page runs before writing its test double. (Its 404-without-header case is gone since 2026-10-29; the advice stands.)
- #93 A hidden tab's timers fire late and together: pace a rate-limited service by the clock, in a worker. **Partly superseded by #102, #140 and #202** (no skipping on a guess: a number is read past only when the feed shows it's a gap); the pacing advice stands.
- #98 A reader that waits for data must notice when it has waited too long; and a hard bug may need a recording, not a probe. **Superseded by #102** (the gaps were a cache, not missing numbers; read ahead no more).
- #99 A look-ahead at fixed spots can miss every time: to cross a gap of unknown shape, read through it. **Superseded by #102** (same).
- #102 When a client that works reads the same source, find what differs before tuning your workaround again.
- #100 A warning that fires on a routine event teaches people to ignore it: check the thing itself, out of their sight.
- #105 A reader that decides a word's kind before its lookups can't use what they say: decide after. See also #88.
- #106 A rate guard must stop at the first refusal, stay stopped, and count what it granted. See also #93, #94, #189.
- #140 Wait as long as the service itself waits, and let one slow item fail alone: a short timeout read as an outage stops everything. See also #106.
- #148 Stopping a reader must also stop what it already queued at the gate: check whether the reader still runs after the wait, not only before. See also #106.
- #149 A check runner that compares with the wrong starting point passes by testing nothing: compare with where the branch left main, and say what was compared. See also #115.
- #153 Read only the parts of an outside file you use, and expect any part to change form: a table you never needed stopped the whole report. See also #89, #147.
- #187 Joining pairs chains: limit the group, not the link. A limit on each link (a shorter window, a jump limit) does not stop a gang moving one step at a time from walking the chain into one "fight": anchor the group to where it began and test the limit against the anchor.
- #202 A limit or a time limit added to a reader changes what the rest of the page concludes from it: run the plan's prototype against alerts, notices and retries, and hold a limit at every request, not between batches. See also #106, #140.
- #189 A redirect the browser can't read failed every stats lookup, and each one paused the whole page: a redirect must carry the permission header too, so ask the address it points at; and a failure that isn't a refusal belongs to the lookup that failed, not the whole page's pause. See also #106, #140.
- #196 A rule about consecutive readings belongs to one source of readings; a tab taking a schedule over goes on from the last holder's answers only: whSeen takes a poll (EVE) and events (the Local log), and a gap rule for the poll would drop Local-log jumps. Check every caller of a shared function first
- #197 A Durable Object has one alarm and forgets its memory in a sleep; a reconnect decision connects whenever there is no socket: a second job on the alarm keeps its own due time in storage

**Delivery, privacy and the repository**

- #13 "Delivered" wasn't delivered.
- #90 A public repository keeps everything you save in it: check every saved file for personal data, pictures included.
- #91 Before handing over a history rewrite, run its replacement list on the cleaned tree first.
- #155 A delivery that changes behaviour changes the panels that describe it: search the info text for what the diff changes, in the same pull request.
- #174 A page check writes its mutant copies next to the page: don't commit while one runs; add files by name.

---
## Checklist (in this order)

**Phase 1 — Find every source (before writing any code)**

0. Run `tools/pyfa_update_check.py` (pyfa version, data build, full chain with
   `--run`). Decide whether the change belongs inside a `PYFA CORE` section
   (calculation) or outside it (inputs/presentation) — `PYFA_CORE.md`.
   → #10, #23
1. List every pyfa handler that touches the stat by **running** them with
   `tools/pyfa_effects.py`. For a table that already exists, run
   `tools/audit_effect_tables.py`. Never use grep or regex for this.
   Firepower: `tools/audit_firepower.py`. Read every handler error the
   recorder reports (#28).
   → #1, #16, #19, #22, #28
2. For each source, note which **effect** carries it and which **attribute of
   the carrying item** holds the value. Never take a value from memory, trait
   text or a hand-made table. Then read the stat's SDE attribute record
   (max/min attribute, default) and follow the value through pyfa to the code
   that **consumes** it (e.g. `Module.rawCycleTime` → `getCycleParameters()`
   → `capUse` / `Fit.__generateDrain`; for fighters `Fighter.__init__` →
   `getDpsPerEffect`), not just to where it is modified.
   → #2, #4, #8, #11, #18, #20, #24, #26, #29, #31, #32
3. Treat earlier "fully checked, nothing found" claims as unproven until you
   have re-run the search yourself.
   → #5

**Phase 2 — Derive the expected numbers (still before writing code)**

4. Write or extend a script in `tools/independent_checks/`. Use pyfa's rules
   typed by hand and SDE values only. The script alone must produce every
   expected number. When a pyfa piece runs on its own (`eos/capSim.py`),
   import it unmodified as the reference instead of re-deriving it.
   `tools/pyfa_fit_oracle.py` runs pyfa's own handlers on a whole fit; check it
   has no `oracleGaps` for your fits.
   → #3, #27
5. Build a constructed golden fit from full SDE records, through the real EFT
   parser, with slot pairing for charges and scripts, every item in the slot a
   real fit puts it. Run the suite and confirm the fit **fails** on the current
   build. A mutation the check doesn't catch means the grid has a hole: add a
   point where the mutated rule changes the result.
   → #6, #37
6. If you are comparing with a pyfa screenshot:
   - split pyfa's number into its parts first
   - get pyfa's module states
   - check pyfa's game-data version
   
   → #9, #10

**Phase 3 — Implement**

7. Gate on dogma effect IDs and read the value from the item's own
   attribute. Keep group names only as a fallback for records without effects.
   When a count depends on module state, count per **effect**, not per item.
   Round a displayed pyfa stat with `pyRound()` / `kmText()` from its unrounded value.
   → #2, #17, #30, #34
8. Copy `stackingPenalties` and `penaltyGroup` from the recorded handler
   call. Apply one `pyfaPenalizedProduct()` per penalty group.
   → #7, #15
9. When the new effect-driven path replaces an old one, switch the old one to
   fallback-only behind a flag.
   → #14

**Phase 4 — Verify and deliver**

10. Run `node --check`, the regression suite (ALL PASS, parse tests too) and a
    Playwright render of one affected fit. A layout change: also
    `tools/page_checks/layout_check.py` (desktop, tablet and a real phone width).
    New code that runs at page load: the suites load the script with a stub DOM.
    → #12, #33, #36
11. Diff the full output of the old and new builds over every golden fit
    (`regression_suite/dump_results.mjs` on each build, then compare the two
    files). Explain and pin every change with a note. Re-run any table
    generator or audit script; it must be clean. Renamed or removed a result
    field? Move its pins (the checker fails a missing pinned field).
    → #1, #6, #21
12. A changed PYFA CORE section: run its `verify` commands
    (`tools/pyfa_core_manifest.json`), then `check_pyfa_core.mjs --update`. A new
    difference from pyfa: add it to `DEVIATIONS.md`.
    → #23, #25
13. Bump the version tag. Only when delivering without write access (files
    written to the owner's folder, CLAUDE.md step 5): byte-verify every file.
    → #13
14. Record the lesson:
    - Add an entry here if the mistake is a new kind.
    - Add a "Lesson for future models" section to the history doc.
    - Add a `// LESSON #n` comment at the code site.

---

# Phase 1 — Finding the sources

## 1. Finding pyfa handlers with text matching misses some of them

- **What happened:** the capacitor, HP, targeting and repairs batches found
  pyfa handlers by regex over `eos/effects.py`. In the weapon-range batch, the
  same regex approach missed dozens of relevant handlers that running the
  handlers found. Examples:
  - Raven 891 picks `skill` and `penalties` through variables based on `context`.
  - Tracking Computer 4559 runs `for attr in ('maxRange', 'falloff', 'trackingSpeed')`.
  - Myrmidon Navy Issue 11061 loops the same way.
- **How it was caught:** a second search for every handler mentioning range
  attributes that the first pass had NOT matched. It returned dozens.
- **Do this instead:** run the handlers with `tools/pyfa_effects.py`. It calls
  each real handler with a recording fake fit and records:
  - the target attribute
  - the source attribute, including any `* level`
  - the `skill=` scaling
  - `stackingPenalties` and `penaltyGroup`
  
  `filter_hits()` then evaluates the handler's own filter against every real
  SDE item. Template: `tools/gen_weapon_range_table.py`.
- **Audit of the older tables (v2026.10.13.19):** `tools/audit_effect_tables.py`
  ran every handler against the text-matched tables for capacitor, HP,
  sensors, repairs, shield recharge and signature. It found rows the text
  matching had missed:
  - the Triage Module's whole remote-repair half (a FAX in triage drains 4×
    the cap)
  - Valravn / Naglfar Fleet Issue capital rep bonuses
  - the small Remote Hull Repair Systems skill
  - Bastion's +100% sensor strength
  - 14 remote-repair hull bonuses
  
  Re-run the audit after every pyfa/SDE update. Its `KNOWN` list records each
  deliberate exclusion with its reason.
- **Covered since (all generated from pyfa's handlers and diffed in `tools/pyfa_update_check.py`):**
  speed/agility/mass (`tools/gen_speed_table.py`), hull and subsystem damage and
  rate of fire, drones and fighters included (`tools/gen_hull_damage_table.py`;
  `tools/audit_firepower.py` checks the 7 special-edition hulls left in the
  hand-kept fallback `SHIP_ROLE_BONUS`), EWAR (`tools/gen_ewar_table.py`) and
  the target side of projected effects (`tools/gen_projected_table.py`).

## 16. Python closures in pyfa handlers (a trap for the recorder itself)

- **What happened:** pyfa builds filter lambdas inside loops:
  `for skill, attr in (...): fit.modules.filteredItemBoost(lambda mod:
  mod.item.requiresSkill(skill), ...)`. The first version of the recorder
  evaluated each lambda **after** the handler returned. By then every lambda
  saw the loop's last `skill`, so Triage's remote-repair rows were attributed
  to the wrong skill.
- **How it was caught:** the audit listed a filter ("Capital Repair Systems"
  on a remote-repair duration row) that didn't match the handler source when
  read by hand.
- **Do this instead:** evaluate filters **at call time**. Pass
  `run(eid, ctx, evaluator)`; the evaluator runs inside the recorded call
  while the loop variables are current (see `tools/pyfa_effects.py`). When a
  tool's output looks odd, read the handler source once to confirm.

## 19. Skill handlers that filter on the skill itself (another recorder trap)

- **What happened (v.21):** some skill handlers filter with
  `requiresSkill(skill)`, where `skill` is the skill running the handler.
  Effect1730 (drone damage per Drone Operation / racial Specialization skill)
  and Effect1851 (launcher RoF per missile Specialization) are examples. The
  recorder's source object isn't a skill name, so `filter_hits()` returned no
  hits at all, with no error. A table built from it would silently miss the
  effect.
- **How it was caught:** checking why no racial Drone Specialization effect
  showed up for the Aralez, which requires two of them.
- **Do this instead:** for skill effects, pass the carrying skill:
  `run(eid, 'skill', evaluator, carrier=skillTypeId)`. Without it the recorder
  now records `('skill?', ...)` instead of failing silently, and
  `audit_effect_tables.py` prints `UNEVALUATED self-skill filter` lines.
  (None of the audited tables were affected: grep shows these handlers only
  touch charge damage, drone damage, launcher RoF and consumption.)

## 2. Gating on group names instead of effects

- **What happened:**
  - Signature radius counted rig sig penalties only for `Rig Shield`, but 16
    `Rig Navigation` rigs (Hyperspatial Velocity Optimizer, Warp Core
    Optimizer) carry the same effect 2716 `drawbackSigRad`. That was the
    Legion's missing +5% sig.
  - Attribute 1138 (`drawback`) is a generic container that different rig
    families route to sig, armor HP, shield HP, agility, CPU or PG.
  - The agility drawback was gated on the whole Rig Armor group, so Auxiliary
    Nano Pumps got an agility penalty they don't have.
- **How it was caught:** comparing with pyfa numbers for real fits, then
  listing every SDE type that carries the effect (it took one query).
- **Do this instead:** gate on the effect ID in the item's `dogma_effects` and
  read the value from the item's own attribute. Keep the group gate only as a
  fallback for records without effects (old trimmed fixtures). Examples:
  `SIG_DRAWBACK_EFFECT_ID`, `weaponRangeViaEffects`.

## 4. Hand-maintained per-hull tables are incomplete

- **What happened:**
  - **Weapon range:** the hand table had range bonuses for 5 hulls. pyfa has
    them on 120+.
  - **MWD signature bloom:** only Interceptors had their bloom reduction. All
    27 Assault Frigates, Heavy Assault Cruisers and Command Destroyers carry a
    flat −50% (effect 4902), so HAC MWD sig showed about 2× real.
  - **Earlier:** 12 hulls wrongly thought to lack role bonuses; missing
    Precursor hulls; resist bonuses on 90 hulls that were absent.
  - **Firepower (`SHIP_ROLE_BONUS`, ~340 hulls), replaced v2026.10.14.3:**
    - the Leviathan, Komodo and Vigil Fleet Issue got both of their
      damage-type bonuses on every type (2-3.5x DPS)
    - the Anhinga got three rate-of-fire bonuses it doesn't have (~3.6x)
    - the Akoman, Thunderchild and Hydra were missing
    - no entry knew weapon size or missile family scope

    The generated `SHIP_DAMAGE_MOD_EFFECTS` replaced it; the hand table is
    now only the fallback for 7 special editions with no SDE effects.
  - **A universal constant is a hand table with one row (v2026.10.14.22):**
    `MAX_MISSILE_DAMAGE_MULT = 1.10 * 1.25` assumed every missile needs one
    skill with the missile damage effects (660/661/662/668, 5%/level). pyfa
    applies every such skill the charge requires, and Auto-Targeting (FoF)
    missiles need their size skill **and** Auto-Targeting Missiles (3322):
    1.25 × 1.25. The Raven FoF test fit showed 45 DPS against pyfa's 56.5.
    Found only when `compare_fit_stats.py` compared every golden fit.
- **Do this instead:** generate hull bonus tables from the hull's
  `dogma_effects` (#1). For a "max skills" constant, list every item it
  covers and check which skills each one actually requires (`requiredSkill1-6`). If a hull record has effects, don't also apply the old
  hand table, or the bonus gets counted twice. See `weaponRangeViaEffects`
  and `hullHasDamageEffects`.

## 11. Assuming a hull bonus from memory or trait text

- **What happened:** wrong magnitudes:
  - Cerberus 25% vs the real 12.5%.
  - The Eagle's HAC skill per-level value.
  - Orca drone bonuses.
  - The Hawk's bonus shape changed in a game patch.
- **Do this instead:** read the hull's own attribute value through its effect
  (#1). Per-level hull bonuses are ×5 at the standing all-V convention.

## 5. "Exhaustively checked, nothing found" was wrong

- **What happened:** two memory notes claimed scan resolution and sensor
  strength had been fully checked. Both missed the Signature Analysis and
  Sensor Compensation skills, which are in the very skill group the notes
  said was covered.
- **Do this instead:** treat "nothing found" as unproven. Re-run the search
  against the data (e.g. every skill in group 1213 × its effects) before
  relying on it.
- **The reverse happens too (v2026.10.14.29):** the backlog said the Zero-Point Mass Entangler's speed and
  mass effects were "not modelled". A constructed Onyx compared with pyfa's handlers showed they had been
  exact since the v2026.10.14.8 speed phase (`SPEED_EFFECTS` 7142). A "not done" note goes stale the same
  way a "nothing found" note does. Test it against pyfa before building anything.

## 8. Excluding an attribute as a "collision"

- **What happened:** an MWD's attribute 147 was excluded as an unrelated
  collision. It's real (`capacitorCapacityMultiply`, effect 58, ×0.8 on a 5MN
  MWD II).
- **Do this instead:** before excluding an attribute on an unexpected item,
  look up which effect on that item consumes it.

## 18. Reading part of a list, or a stand-in for the real rule

- **What happened (fixed v.21):**
  - `REQUIRED_SKILL_ATTRS` held requiredSkill1–3 (attrs 182–184). pyfa's
    `requiresSkill()` uses all direct required skills (SDE
    `requiredskillsfortypes`, identical to requiredSkill1–6: 182, 183, 184,
    1285, 1289, 1290). Capital T2 turrets keep Gunnery in slot 4, so they lost
    Sharpshooter, Trajectory Analysis, Controlled Bursts and Tracking
    Enhancer/Computer bonuses; the Aralez lost its second racial Drone
    Specialization.
  - The turret Specialization bonus was gated on "has a requiredSkill3" as a
    stand-in for "is T2". The 19 T1/meta/faction capital short-range turrets
    also have a slot 3 (Gunnery or Motion Prediction), so they got +10% DPS
    they don't have.
- **How it was caught:** a backlog note from v.20 ("requiredSkill 4–6"), then
  comparing the attribute list with pyfa's own source table for every
  published type (zero mismatches for 1–6), and checking the stand-in against
  the real rule for every published turret.
- **Do this instead:** when code tests "does the item require skill X", use
  all six slots (`REQUIRED_SKILL_ATTRS`, `requiredSkillMatchCount()`). Never
  use the presence of an attribute as a stand-in for a category (T2, size,
  race). Gate on the real skill IDs, and check the gate against the SDE for
  every published item it could touch.

## 20. The stat isn't only its modifiers: caps, alternate attributes, and the code that consumes it

- **What happened (fixed v.26):**
  - Targeting range was never capped. pyfa caps an attribute at the value of
    its `maxAttributeID` (`modifiedAttributeDict.__calculateValue`);
    maxTargetRange's is maximumRangeCap (797), default 300,000 m. A Rokh with
    three scripted Sensor Boosters showed 441 km, titans 312.5 km.
  - Capacitor drain read a module's cycle from `speed` or `duration` only.
    pyfa's `Module.rawCycleTime` is the largest of seven attributes
    (durationHighisGood, four Burst Projector durations). Interdiction
    Nullifiers (active by default), Signature Suppressor bursts and Burst
    Projectors used no capacitor.
- **How it was caught:** modelling the Integrated Sensor Array, whose handler
  *forces* maximumRangeCap. Following that attribute into pyfa's code led to
  the cap; asking "what cycle time does pyfa use" for the Suppressor led to
  `rawCycleTime`.
- **Do this instead:** for every stat, also read the SDE attribute record
  (`minAttributeID` / `maxAttributeID`, `defaultValue`) and the pyfa property
  that reads it (`Module.rawCycleTime`, `Fit.maxSpeed`, ...), not only the
  effects that modify it.
- **It happened again one day later (fixed v2026.10.14.1):** the v.26 cycle-time
  fix read `rawCycleTime` but not the next property pyfa uses,
  `getCycleParameters()`. Its average cycle is active time + `moduleReactivationDelay`
  (attr 669), so MJDs, Signature Suppressors, Nullifiers, Assault Damage
  Controls, Warp Core Stabilizers and Defender Launchers drew roughly 11-25x
  their real average (2x for an Interceptor's Nullifier, whose role bonus cuts
  the delay). Four hand derivations in the independent checks had the same gap,
  so they agreed with the bug (`check_module_states.py`: MJD, ADC;
  `check_phase3.py`: Suppressor, Nullifier; corrected 2026-10-14). Follow the value all the way to where pyfa CONSUMES it
  (`capUse`, `Fit.__generateDrain`), not just to where it is computed. Also
  see #3: pyfa's capacitor simulator is now run directly as the reference.
- **A third time (fixed v2026.10.14.7): missile range.** The v.17 weapon-range batch
  followed every handler on missile `maxVelocity` and `explosionDelay`, but not the
  property that turns them into a range. pyfa's `Module.missileMaxRangeData`:
  - adds the ship's radius to the flight time
  - flies whole seconds (two outcomes and the chance of the longer)
  - counts acceleration at half speed and measures from the ship's surface
  - caps auto-targeting missiles at `maxFOFTargetRange`
  The tool used velocity x flight time: up to 580 m long on XL torpedoes, and
  22 km long on an auto-targeting cruise missile. The reference is now pyfa's
  own function, lifted unmodified from `module.py` by
  `tools/independent_checks/check_missile_range.py`. When a pyfa property is
  self-contained like this, run it instead of re-deriving it (#3).

## 24. "The default ability" vs everything pyfa switches on

- **What happened (fixed v2026.10.14.4):** fighter DPS read one ability, the
  one ESI marks `is_default` (Attack Missile, pyfa's "Turret Attack"). pyfa's
  `Fighter.__init__` switches on Attack Missile **and every implemented ability
  before it** except MWD / Evasive Maneuvers, and `getDpsPerEffect` sums them.
  Light fighters fire a rocket salvo ("Missile Attack") as well: the tool
  showed ~40% too little for them, 0 for superiority fighters (Missiles only)
  and half for long-range heavies. Fighter Support Units weren't applied at all.
- **How it was caught:** the owner's pyfa screenshot of a constructed Thanatos fit:
  831 DPS vs the tool's 502. The difference was exactly the Missiles ability
  (329.7), reproduced to the decimal from pyfa's source.
- **Why it lasted:** three older fighter goldens (2026-10-08 / 10-11) said
  "pyfa has no fighter-DPS support at all" and were pinned to hand derivations
  of the same one-ability model. Nobody opened `eos/saveddata/fighter.py`. A
  claim about what pyfa does or doesn't do is a source claim (#5): check it in
  the source.
- **Do this instead:** for any item with several abilities or effects, read the
  pyfa class that decides which ones are on (`Fighter.__init__`,
  `Module` default states) and the method that aggregates them
  (`getDpsPerEffect`, `getVolley`). The generator now asserts that every
  damaging ability pyfa switches on by default is modeled.

## 26. Every carrier pyfa runs, not only hulls and modules

- **What happened (found v2026.10.14.5):** the firepower audit (P1) ran pyfa's
  handlers for hulls and subsystems and concluded "the Anhinga has no rate-of-fire
  bonus". pyfa also runs the ship's **mode** item (`Fit.mode`, `Ship.__getModeItems`):
  Tactical Destroyers and the Anhinga always have one, pyfa defaults to the first,
  and the Anhinga's Primary Mode cuts cruise / torpedo / rapid heavy launcher cycle
  time to 0.75. The resist audit found it because mode items carry resistance
  effects too.
- **Do this instead:** list the carriers pyfa's `Fit.calculateModifiedAttributes`
  runs (character skills, ship, drones, fighters, boosters, implants, modules with
  their charges, then the mode) and decide for each one whether it's modelled.
  `tools/pyfa_fit_oracle.py` runs them all.
- **Again in v2026.10.14.11 (EWAR, P4):** scripts are carriers too. A Tracking
  Disruptor's or Sensor Dampener's script modifies its own module (`'self'` rows
  in `gen_ewar_table.py`): it doubles one strength and zeroes the others. The
  hand EWAR tables ignored them.
- **See also #181:** the oracle must follow pyfa's runs too, its order and any new pass.

## 28. A recorder error is a handler you didn't record

- **What happened (v2026.10.14.8, speed phase):** the first speed survey ran every pyfa handler
  through `tools/pyfa_effects.py` and listed 18 "unrelated handler errors". Several of them were not
  unrelated:
  - all three cloak effects (`fit.extraAttributes['cloaked'] = True` failed on the stand-in), so
    the cloak speed penalty was missing
  - the Helios / Cheetah cloaked-only velocity bonuses (they read `extraAttributes['cloaked']`)
  - the Triage Module: its EWAR filter couldn't be expressed, and the assertion aborted the whole
    handler, its speed and mass rows too
  - Advanced Spaceship Command on capitals and the Capital Ships skill, which read
    `fit.character.getSkill(...)` and `fit.ship.item.requiresSkill(...)`

  A second bug in the same run: filters are tested on one representative module per
  (skills, group) signature, but the "does this row reach a module we read" check compared
  type ids, so it silently dropped every rigging-skill drawback reduction.
- **Do this instead:**
  - After any recorder run, read every handler error and decide for each one whether it touches
    your stat. An error is a dropped handler, not noise.
  - `run(..., rich=True)` records `fit.character.getSkill`, `fit.ship.item.requiresSkill` and
    `fit.extraAttributes` reads/writes as values and conditions. Use it, or extend it, instead of
    letting the handler throw.
  - Never let one failing filter abort a handler: record the failure and raise only if a row you
    keep depends on it.
  - A filter can also fail *silently*: `ProbeItem` had no `getAttribute`, so a filter like
    Effect2982's `requiresSkill(...) and mod.item.getAttribute('duration')` was always false and
    looked like "no hits". Since v2026.10.14.11 it returns the item's real base value and records
    `('hasattr', name)`; `gen_ewar_table.py` fails if such a test matters for the modules it reads.
  - Compare filter hits by signature when the pool is one type per signature.
  - One type per signature is only safe while the filter tests skills and group. Effect2982 (Burst Projector
    Operation) also tests whether the module *has* an attribute (`getAttribute('durationECMJammerBurstProjector')`).
    The seven Burst Projectors share one signature but each has a different duration attribute, so with one
    representative, four of the effect's five rows matched nothing and were silently skipped (v2026.10.14.29).
    `gen_ewar_table.py` now evaluates filters on every EWAR module as well.
  - The carrier itself can gate a handler silently too (v2026.10.14.12): Effect2298 (Halcyon B /
    Federation Electronics boosters, high-grade Talon / Grail / Jackal / Spur sets) boosts each scan
    strength only `if sensorBoost in implant.item.attributes`. The recorder's source item was a plain
    `Any()`, so `in` was always False and the handler recorded nothing -- no error, just no rows.
    `compare_implants.py` caught it (a Drake with Halcyon B-4: tool 22.8, pyfa 24.6). `Src.item.attributes`
    now answers True and records `('cond', 'srcHas', name)`; the generator then requires the gated
    value's SDE default to be neutral (a carrier without the attribute changes nothing, as in pyfa).

## 35. "Matches no published item" can mean your test set is missing that item

- **What happened (v2026.10.14.28):** `gen_implant_table.py` skipped 20 mindlink rows with "filter matches
  no published item". The rows were pyfa's `filteredChargeBoost` on a Command Burst charge's
  `warfareBuffNMultiplier`. The generator tests charge filters on (charge, module) pairs, and its pair list
  held only weapons and their ammo. No Command Burst was in it, so nothing could match. A pasted fit's
  mindlink lengthened its bursts (the module row was kept) but never made them stronger.
- **How it was caught:** DEVIATIONS.md listed it as a gap. Reading the generator's skip list found the cause.
- **Do this instead:**
  - Treat every "matches nothing" skip as a question: does pyfa apply this to a real item? If yes, the test
    set is wrong, not the row.
  - Pairs come from what a module can actually load (its `chargeGroup1-5`). The generator now fails if no
    Command Burst pair exists.
  - The constructed check (a burst fit with a mindlink) must fail on the old build: v.27 failed 6 pins.

## 31. Find where the input really comes from, and size the job by running it

- **What happened (v2026.10.14.12, implants and boosters):** the backlog item said "Moderate" scope
  and "killmails carry implants too (zKill flag 89)". Neither was checked when it was written.
  - Real killmails (zKillboard API in the built-in browser, 2026-10-14) showed a SHIP loss never
    lists implants: a shuttle loss at 08:07:44 had none, the same pilot's pod 9 s later listed 10, all
    at flag 89. Boosters appeared on none of ~1,000 pod losses. Designing "apply killmail implants"
    would have built a Pilot Analyzer path with no data behind it; the owner decided to keep it off
    (`PILOT_ANALYZER_APPLY_IMPLANTS`).
  - Running every implant and booster effect through the recorder found ~350 handlers touching nearly
    every stat (HP, resists, capacitor, speed, sig, sensors, reps, cap use, weapons, drones, warp...).
    That is a Broad item; it shipped in phases, with the Fit card saying which stats include them.
- **Do this instead:**
  - Before designing around an input, look at real data from the source the tool will read (a real
    killmail, a real paste) and confirm the field is there.
  - Before sizing a mechanic, run the recorder over every carrier of it and count the stats it reaches.
  - When a feature ships in phases, say on the page which numbers include it (`IMPLANT_SCOPE_NOTE`),
    and list the rest in `DEVIATIONS.md`.

## 32. pyfa's database is not the SDE

- **What happened (v2026.10.14.13 → .14):** a Rupture check fit pasted into pyfa showed Boosters (2) for three
  booster lines, and 284 DPS / 14.4 km falloff where the tool and the oracle said 301 / 15.2 km. pyfa had
  silently dropped Strokar Booster VI: `db_update.py`, which builds pyfa's database from the SDE, DELETES
  every booster whose `boosterLastInjectionDatetime` is before the data dump (expired event boosters; 130 of
  them), and unpublishes items named like abyssal / mutated / _PLACEHOLDER. pyfa's EFT import
  (`service/port/shared.py fetchItem`) then finds nothing and skips the line without a message. The oracle
  reads the SDE directly, so it had the booster too; only the owner's real pyfa showed the gap.
- **Do this instead:**
  - Treat `db_update.py` as part of pyfa: it filters, renames and patches the SDE (also the T3C subsystem
    slot count, forced publish flags in `service/market.py`). `pyfa_sde.pyfa_removed_types()` mirrors the
    removals; the generator, the oracle and the tool all use it (`PYFA_REMOVED_IMPLANT_IDS`).
  - A count in pyfa's UI that differs from the paste (Boosters (2) for three lines) is a finding, even when
    every stat on screen looks plausible.

## 33. Check a layout at a real phone width, with mobile emulation

- **What happened (v2026.10.14.15):** the owner reported the tool was "difficult to see and read on mobile". Every
  earlier page check was a desktop screenshot, so nobody had seen that `index.html` had **no viewport meta tag**:
  a phone drew it as a ~980 px desktop page shrunk to fit, with the browser's text inflation enlarging some text
  and not other text. Adding `<meta name="viewport" content="width=device-width, initial-scale=1">` alone made
  it readable; the only real overflow left was a drone row's numbers (`.ds-meta{flex:none}`).
- **How it was caught:** loading the page in Chromium at 375 px with `is_mobile=True` (Playwright) and
  listing every element whose right edge passes the viewport.
- **Do this instead:**
  - Any change to page layout runs `tools/page_checks/layout_check.py` (1440 / 1100 / 375 px, mobile
    emulation at 375): no sideways scrolling, the expected columns, every control still wired.
  - A plain narrow desktop window is not a phone: without `is_mobile` the viewport tag, text inflation
    and touch sizes are never exercised.
  - When markup moves, every control that re-renders it moves too. v.15 put the summary cards and the Fit
    card in one container, so each control (mode, ASB charges, module states, drones) now rebuilds that
    container and re-wires all of them; the check clicks each one at each width.
  - Anything placed by formula is checked at its worst case. v.16's ring first spaced eight tiles per
    arc by their distance along the arc (8.4% apart, tiles 7.6%), but upright square tiles near the
    diagonals overlap unless they are a tile apart on the worse AXIS: a full 8/8/8 fit had 10 overlapping
    pairs. The check now builds a full-rack fit and tests every pair of tile rectangles.
  - Test with the longest real strings (v.17, the owner: "test how large strings will affect layout"): the
    longest SDE names per category, a long fit name with and without spaces, an unrecognized line, a
    37-character pilot name. Two things only that showed: (1) **one long word** doesn't grow its element's
    box, it runs out of it, so an element-bounds check passes while the text spills -- check the text runs
    (`Range.getClientRects()`); on a phone that one word made the browser zoom the whole page out to ~980px.
    (2) a **flex or grid item** keeps its min-content width, so `overflow-wrap:break-word` doesn't help it:
    it needs `min-width:0` and `overflow-wrap:anywhere`; and a fixed-width side column (the 130px range
    column) squeezes the name next to it to a few letters per line, which no overflow check catches --
    look at the screenshot.
  - An ellipsis is hidden information, not a fix (v.18): the collapsed cards' one-line summaries were
    first cut with `text-overflow:ellipsis`; on a phone the Navigation summary lost its last numbers.
    The text-run check flags clipped text too; summaries now wrap.
  - Swapping one view for another (v.33, the threat <-> my ship switch): if the new view is drawn after a
    tick ("Loading…"), the page is briefly short and the browser clamps the scroll to the top. Keep the old
    height (`min-height`) until the new view is drawn, and check `scrollY` before and after the switch.

## 29. pyfa's gaps are not the game's rules, and a control must change something

- **What happened (v2026.10.14.9 → .10, bug list #2):** the PANIC on a Rorqual offered only offline
  and online. That matched pyfa exactly: pyfa has no `Effect6719` handler class, so
  `Item.isType('active')` is false and `Module.isValidState` refuses ACTIVE. CCP's data does make
  it an activated module, so v.9 allowed ACTIVE as an input deviation. But pyfa computes nothing
  for it, so ACTIVE changed no number on any card, and the owner pointed out that a user who sets it
  and sees nothing change will think the tool is broken. v.10 took the option back out and kept
  the description on the EWAR / Misc card. The same flag also quoted the base 4-minute duration;
  pyfa applies the Invulnerability Core Operation skill (Effect6807, +10%/level), so at All V it
  is 6 minutes.
- **Do this instead:**
  - When a player says something exists in game and pyfa disagrees, check CCP's data (the SDE
    effect's category and duration attribute, the item description).
  - If pyfa doesn't model it, don't add a control that changes nothing. Describe the mechanic in
    words where it matters (a Misc flag) and say the stats don't include it. Ask before adding an
    input whose only effect is a label.
  - Any number a flag quotes goes through pyfa's handlers at All V like every other stat
    (`tools/pyfa_fit_oracle.py`), not straight from the item's base attribute (#20).
  - Keep the scan (`check_panic.py`) in the update check so a pyfa handler appearing, or a new
    module like this, is caught.

# Phase 2 — Deriving the expected values

## 3. Checking the tool against itself

- **What happened:** early "verified" numbers were computed by re-running the
  same tables the tool uses, so a wrong table entry agreed with itself.
- **Do this instead:** type pyfa's rules by hand in Python, read every value
  from the SDE, and pin the result. See `tools/independent_checks/`.
  - Do it **before** writing the code. If you derive the expected value after
    implementing, you tend to re-derive your own implementation, including
    its mistakes.
  - Read skill values from the skill item: `SK('Shield Operation', 'rechargeratebonus')`.
    Never type them as literals. A hand-typed 0.8 for Shield Operation
    (really 0.75) turned up in a scratch script.
  - The script must reproduce the pinned value **by itself**. A manual
    adjustment in a golden-fit note (the Executioner scram role bonus) means
    the script is incomplete.
  - When a piece of pyfa runs without the rest of pyfa, run it instead of
    re-deriving it. `eos/capSim.py` is pure Python: `tools/cap_sim_oracle.py`
    imports it unmodified, and `regression_suite/compare_cap_sim.mjs` checks
    the JS port against it on every golden fit (v2026.10.14.1). Compare after
    rounding pyfa's raw values the way pyfa does: Python's `round()`, ties to
    even, which the page's `pyRound` matches (#34; `compare_cap_sim.mjs`
    rounds the reference with it).

## 6. Trimmed golden-fit records hid effects

- **What happened:**
  - The Legion fixture's rigs were empty stubs, which hid the Polycarbon armor
    drawback (bug #2's real cause).
  - A Small Hull Repairer II stub had no `capacitorNeed`.
  - Paladin, Kronos and Muninn fixtures had mid-slot scripts but no
    `midSlotByFlag`, so scripts could never pair with their Tracking or
    Guidance Computer.
  - The Vargur fixture's ship record had no scan-strength attributes, so the
    Bastion sensor fix showed 0 → 0 there. That was also true of 4 others
    (Legion, two Curses, Skybreaker).
  - The `ishtar_zkb137694046` fixture had no **group** record for its X-Large
    Shield Booster, so the engine dropped the module entirely. For months
    the pin said capacitor stable 96.9% while the real page and the owner's pyfa
    screenshot both said 40.5%. The gap was blamed on the capacitor model
    (a closed form, then a simulator) until v2026.10.14.1 made the
    simulator match pyfa exactly, which left the inputs as the only
    remaining cause (fixed 2026-10-14).
- **How it was caught:** a fix changed a number you'd expect to change, or
  failed to change one you'd expect to. The Ishtar was caught by running the
  same fit as an EFT paste (full SDE records) and comparing it with the
  fixture.
- **Guard:** `run_regression.mjs` now fails any fitted item, drone or
  fighter whose type or group record is missing from its fixture (cargo and
  fleet hangar are exempt).
  `tools/refresh_golden_fixtures.py` refreshes every record from the SDE;
  in report mode it must print `0 of N fits change` (all 161 refreshed
  2026-10-14).
- **Do this instead:** build fixtures from full SDE records, through the real
  `parseEftFit()` (`tools/independent_checks/eft_engine.py`'s `run_efts`, via
  `buildFitFromEft`) or a real killmail (`regression_suite/scaffold_golden_fit.mjs`). Add slot pairing
  (`midSlotByFlag`, `highSlotByFlag`) whenever charges or scripts are fitted.
  If a fit didn't change when it should have, inspect the fixture's records
  first.

## 37. A fixture built from the code's assumption agrees with the code

- **What happened (v2026.10.14.35):**
  - Since v2026.10.14.26 the engine paired a Warp Disrupt Field Generator's script from **mid-slot** flags
    only. A WDFG is a **high-slot** module, so on a real killmail or EFT paste its script sits in a high-slot
    flag.
  - The two constructed Heavy Interdictor goldens written for that version listed the WDFG as a mid slot. Code
    and fixture shared the same wrong assumption, so they agreed, and `compare_fit_stats.py` agreed with both.
  - The result on real HIC fits: a scripted WDFG still got the bubble's +50% signature bloom (pyfa Effect3380
    skips it when a charge is loaded) and none of the script's cycle / capacitor change (Focused script:
    6 s and 45 GJ, not 30 s and 112.5 GJ).
- **How it was caught:** a new golden for Phase 2a put the WDFG in a high slot, the way a real fit has it, and
  `check_projected.py` found the target's signature 225 m against pyfa's 150 m.
- **Do this instead:** put every item in a constructed fit where a real fit puts it: the slot its module
  occupies in the game, its charge in that slot's flag. If unsure, build the fit through `parseEftFit()` from
  an EFT paste (it assigns slots from the item itself), or copy the layout of a real killmail. When code pairs
  charges by slot, check the slot against the module's own slot attribute, not against the fixture.

## 38. A new grid row under a sticky column gets covered when you scroll

- **What happened (v2026.10.14.36, caught before delivery):** the "Their damage on you" card was first added as
  a fourth grid area of `.fit-layout` ("dmg dmg dmg" under "beat fit stats"). The Fit column is
  `position: sticky` from 900 px up. A sticky grid item is held inside the whole grid container, not inside
  its own row, so when the page scrolled down to the card the Fit column slid down with it and covered the chart.
- **How it was caught:** a screenshot of the card. The page check passed: it measured the boxes with the page
  scrolled to the top, where nothing overlaps.
- **Do this instead:** never put a grid area below the last row that holds the sticky column. Since
  v2026.10.14.37 the grid is written from `FIT_LAYOUT` and `fitLayoutGridCss()` throws on such a row; content
  that must come after the columns goes outside the grid. When a check measures layout next to anything sticky,
  scroll through the whole layout and measure at each step (`damage_chart_check.py` `no_overlap`; a layout with
  the card below the columns fails it). Look at a screenshot of every new card at 1440, 1100 and 375 px.

## 39. An override inside `:has()` lost to the general rule it was overriding

- **What happened (v2026.10.14.38, caught before delivery):** the tile rows got a general rule, "exactly three
  tiles: three columns" (`.estimate-box:has(> .estimate-stat:nth-child(3):last-child)`), and the Capacitor row
  an override, "two columns" (`.estimate-box:has(> .estimate-stat > .cap-ring-row)`), written later in the file.
  At 520 px the Capacitor still showed three columns. `:has()` counts the specificity of its most specific
  argument: the general rule's argument has three classes, the override's two, so the general rule won no
  matter where it stood.
- **How it was caught:** the card width lab's screenshot (`card_width_check.py --shots`).
- **Do this instead:** when one rule must not apply to some elements, exclude them in that rule
  (`:not(:has(> .estimate-stat > .cap-ring-row))`) rather than relying on a later override; do not count on
  source order between rules with `:has()`, `:is()` or `:not()`. Look at the lab screenshots for every width
  after a CSS change.

## 40. A ranking metric that leaves out what the pick is for

- **What happened (v2026.10.14.42, caught before delivery):** the first build of the Weaknesses picks ranked each
  charge by its applied DPS, the number pyfa's damage graph shows. That graph ignores the target's resists by
  default (`ignoreResists: True`). A card called "Weaknesses" then recommended the charge with the most raw DPS even
  when the target resists its damage type: 204 of the checked fights had a different, better pick once resists
  counted (Scourge vs Inferno missiles, Void vs Null, the drone race).
- **How it was caught:** asking what pyfa's graph does with resists before writing the check (`graphs/data/
  fitDamageStats/getter.py applyDamage`, `service/settings.py`), not after.
- **Do this instead:** before you rank anything, write down what the ranking is FOR and check that the number you
  sort by contains every input that decides it. Show pyfa's number, but sort by the quantity that answers the
  question (here: how long they last, the strip's time to kill against their resists, with the rest of the fit as
  it is). Add a mutation to the independent check that sorts by the naive number (`raw_dps_order`) and confirm it
  fails.

## 41. A mockup on a page the canvas doesn't open on

- **What happened (2026-10-23):** the three matchup options went onto a NEW page of the existing My Ship canvas.
  The canvas opens on its first page, so the owner saw the old phase-1 boards and asked whether he had the wrong file.
- **Do this instead:** when you add boards to an existing canvas, either set its `launch` to the new page or name
  the page in your message ("open the page list, pick X"). Before saying what a mockup shows, render the board
  files yourself (strip the canvas markup, Playwright screenshot) and send the images too; the user then has the
  options even when the canvas view goes wrong.

## 42. A card's name typed in many places drifts apart

- **What happened (fixed v2026.10.14.45):** each card's title was a string passed by hand at every call
  (`cardLabelHtml('dmg', 'Their damage on you')`), and notes, tooltips and ERROR_CODES typed the names again. Over a
  few builds they disagreed: "Navigation & targeting" vs the agreed "Navigation & Targeting", a Capacitor note
  pointing at an "EWAR card" whose title is "EWAR / Misc", error codes naming a "last-kill box" and a "threat / my
  ship switch" that no longer existed. The owner: "subtext and explanatory info referencing card titles that should be
  interchangeable."
- **Do this instead:** name each card or page part once, in `CARD_NAMES` (roadmap/card-names.md has the same
  table), and refer to it by key: `cardName('dmg')` in text, `cardLabelHtml(key)` / `collapsedCardHtml(key, summary)`
  for titles (they take no title), `{card:dmg}` in ERROR_CODES. `tools/check_card_names.py` (update-check chain)
  reads every string the page can show and fails on a name typed by hand, a "<Name> card" that isn't a listed name,
  an old name, or a key that doesn't exist. When you rename something, add the old name to its `RETIRED` list.
- **A trap found on the way:** `${cardName('fit')}` inside a `'...'` string is printed literally, and in a `'...'`
  string that also contains `'fit'` it is a syntax error that stops the whole script (the regression suite caught
  it). Use backticks for any string with `${...}`; the check flags `${cardName(` inside quotes.
- **Again (v2026.10.14.95), a rename:** "Your Side" became "Standings" with one line of `CARD_NAMES`. Retiring the old name
  lower-cased would have flagged ordinary prose ("your side's losses"), so `check_card_names.py` gained `RETIRED_EXACT`,
  matched as written. Retire a name whose words are also plain English by its exact spelling.

## 43. A collapsed card that only updates while it's open

- **What happened (fixed v2026.10.14.47, found by the owner):** the Damage Application card's collapsed row showed a
  headline cached from the last time the card was drawn open. The refresh after a change ("Use in assessments" off,
  a new saved ship, a preset) only redrew cards that were open, so a collapsed card kept its old numbers ("still
  shows old text (out of sync w/ user's change)"). On a phone, where the card starts collapsed, the row never had
  numbers until it was opened once.
- **Do this instead:** anything a collapsed card shows is computed from the same inputs as the open card, and the
  refresh path covers both states (`dmgFillCollapsed`, `dmgRefreshAll` refills every card). When you add a refresh
  hook, ask what else on the page displays that value: a collapsed row, the Firepower link, the Matchup. A page
  check that changes an input while the card is collapsed catches it; one that only tests the open card doesn't.

## 44. A control that appears when a value changes moves the page

- **What happened (fixed v2026.10.14.48, found by the owner):** the Damage Application card showed a "Reset to my
  ship" button only once a setting left its default. The button's row was taller than the title row without it, so
  the first touch of any slider made the card 16 px taller (42 px on a phone) and pushed every card below it down.
  The owner: "numbers change on multiple cards which causes the content to shuffle and move elements on the page".
- **Do this instead:** anything that can appear while the user is working keeps its space from the start. Show
  the control disabled rather than hidden, and give live numbers a box as wide as their widest possible value
  (`numBoxStyle`). Then measure it: `tools/page_checks/no_shift_check.py` uses every control and fails if a covered
  card moves more than 1 px. A screenshot can't show this; only a before/after measurement can.

## 45. Measuring a hidden element gives 0

- **What happened (fixed v2026.10.14.48, from the owner's screenshot):** the Damage Application card decides whether its
  "Adjust" panel starts open from the card's width (`clientWidth < 720` = phone). A Pilot loss tab that isn't shown
  is drawn while hidden, so its width is 0. The panel started closed, and on the wide layout the closed panel looked
  like an "Adjust" heading with nothing under it.
- **Do this instead:** before using a measured size, ask whether the element can be hidden at that moment
  (`display: none` ancestors, tabs, collapsed cards). If it can, fall back to something that is laid out (here the
  window width), or decide in CSS. The page check opens the second loss tab and checks Adjust is open there.
- **See also #169:** skip what has no size, key a cache on a real width, and measure again when it shows.

## 46. A pop-up checked in one place can open off the screen in another

- **What happened (caught before delivery, v2026.10.14.49):** the info panel was built for the Damage Application
  card, which sits on the right, and its check opened only that panel. Placed against its button's right edge, it
  was fine there. Phase S2 put the same button on the Weaknesses and EWAR / Misc cards in the narrow left column at
  1440 px: the 380 px panel would have opened 1 px past the screen's left edge, across the column's edge.
- **Do this instead:** when a shared piece (a panel, a menu, a tooltip) goes onto more cards, check every place it
  appears, at every layout width, not the first one. Place it against something that can't be narrower than it (here
  the card, as wide as 380 px or its column allows). `layout_check.py` now opens every info panel at 1440, 1100 and
  375 px and fails if one leaves the screen or its column; on v.48's placement it fails on Weaknesses and EWAR.
- **Again in v2026.10.14.52 (the owner's screenshot: "info panel clipping bottom edge of the matchup bar"):** the same
  panel, put on the Matchup in v.51, was never opened by any check. Two things around it broke it:
  - the board has `overflow: hidden`, and the panel's positioned parent was inside the board, so the panel was cut
    off at the board's bottom edge;
  - below 900 px a `transform` on the button's wrapper made that wrapper the frame for the phone sheet
    (`position: fixed`), so the sheet was 34 px wide.
  Being "on screen" isn't enough. Check that the panel is actually *seen*: `document.elementFromPoint` at its corners
  must return the panel itself. `layout_check.py` (every card) and `fight_strip_check.py` (the Matchup) now do that;
  `fight_strip_check.py` fails on v.51 at all three widths. Watch for `overflow: hidden` and `transform` on any ancestor of a pop-up.

## 47. One wrong anchor stops a whole patch

- **What happened (S2 start):** one large replace script asserted each piece of old text before writing. Its first
  anchor was typed from memory ("  \"myshippage\"..." with two spaces; the file has one), so the assert stopped the
  script and none of the changes were written. Nothing broke, but all of it had to be redone.
- **Do this instead:** read the exact text of every anchor from the file before writing the replacement (copy it,
  don't retype it), and split a big change into small patches by card, each checking its own anchors and saving on
  its own. A mismatch then costs one small patch, and it says exactly which text didn't match.

## 48. Moving text into a hover hides it from checks that read the page

- **What happened (caught by the page checks, v2026.10.14.50):** the Capacitor card's caption ("Small Capacitor
  Booster II has no charges in the fit, not injecting") became a short line ("best case · booster has no charges"),
  with the sentence moved to its hover. `missing_charges_check.py` read the card with `inner_text`, which doesn't
  include hover text, so three checks failed although the page was right.
- **Do this instead:** before shortening a line, search the checks for its words (`grep -rn "<a few words>" tools/`).
  Point each one at the new short line *and* at the hover (`title`), so the check still proves the same fact. Don't
  delete the check or loosen it to "something is there".

## 49. Two controls for one setting: one owner, both redraw from it

- **What happened (designed in, v2026.10.14.51):** the fight strip under the Matchup and the Damage Application
  card's Adjust panel both set the range and how each ship moves. If each kept its own copy, a change in one would
  leave the other showing a stale value (the same class as LESSON #43, the stale collapsed row).
- **Do this instead:** keep the value in one place (here the threat fit's `f.dmg`). Every control writes there and
  then redraws from there: the strip calls `dmgSyncControls` + `dmgDraw` on the card, and the card's redraw calls
  `mysRenderStrip`, which reads the same settings. Test both directions (`fight_strip_check.py`: strip → card and
  card → strip), and from the other perspective too.

## 50. A choice that can become impossible: keep it, mark it, say why

- **What happened (designed in, v2026.10.14.53):** Keep at Range only works outside the other ship's tackle and
  when the other ship isn't faster. Moving the range slider or the other ship's speed can make an earlier choice
  impossible. Switching it to something else behind the user's back would change the fight without telling them.
- **Do this instead:** offer the choice only where it's possible, with the reason where it isn't. If it becomes
  impossible later, keep it chosen, mark it (amber), say why on hover, and compute the nearest honest thing (here
  the speed capped at the ship's top). Test all three cases: possible, not offered, chosen but impossible
  (`fight_strip_check.py`).

## 51. A collision rule passes trivially when nothing collides

- **What happened (v2026.10.14.54, chart markers):** the chart drops a round tick number that would touch a marked
  value (your range, their scram). The first "no axis numbers touch" check passed, and still passed with the
  dropping switched off: at the default settings no marked value sat near a tick, so there was nothing to drop.
- **Do this instead:** put the case that collides into the test on purpose (here: your range set to exactly 20 km,
  a round tick, and to their scram distance), then switch the rule off in a copy of the page and see the check fail
  (`damage_chart_check.py`, `markers_at`). The same goes for any "nudge apart", "merge equal labels" or "clamp
  inside" rule: test it where it has to act, and prove the check bites with a mutation.
- **Mutate the whole behaviour, not one branch (v2026.10.14.55):** turning off only the strip's fast path to your
  card left its fallback (a full refill) in place, which was also right, so the check still passed. That pass
  says nothing about the check. Remove everything that delivers the behaviour, then see the check fail.

## 52. An input's value attribute is where it started, not where it is

- **What happened (v2026.10.14.55):** a check read a range slider with `get_attribute('value')` after the page had
  moved it, got the value it was drawn with (4400) instead of the current one (5000), and failed a correct page.
- **Do this instead:** read the live value as a property (`el.value` in `evaluate`, or `input_value()`), and the
  same for `checked`. The attribute only says what the HTML said when it was written.
- **Also (v2026.10.14.56):** a range slider's `step` rounds whatever is written into it: with 500 m steps the default
  4.4 km silently showed 4.5 km. Keep the step as fine as the values the page writes (here 100 m), and derive a shared
  value's limits once (`dmgFightRangeMax`) instead of in each view; three copies had drifted.

## 53. An independent check's exclusions are where bugs hide

- **What happened (v2026.10.14.57):** `check_matchup.py` compared the Matchup's "you last" / "they last" against an
  independent build of the rule, and passed for weeks, but it left out every fit with an Ancillary Shield Booster
  ("an ancillary booster's rate isn't a plain amount / duration"). The owner's first real ASB matchup showed the rule was
  wrong for them: it stopped the ASB when the capacitor ran dry (an ASB on charges needs none) and never reloaded it.
- **Do this instead:** when a check skips a case because it isn't simple, write down what it skips (in the check's
  output, not only a comment) and close it next, or check that case another way before trusting the number there.
  A user's own fits are the best test cases: keep them in the repo (`tools/independent_checks/fits/`) and check them.

## 54. "Never" is a time too: give Infinity its own branch

- **What happened (v2026.10.14.58, caught before delivery):** the "why" panel asks what each repairer was doing when a
  layer broke, by comparing the break time with the capacitor's empty time. For a layer that holds, the break time is
  `Infinity`, so every capacitor-run repairer looked switched off, and the words read "Your capacitor runs dry at
  Infinity:NaN:NaN" and "Nothing gets through your armor's resists", for a ship that holds because its repairers run
  for ever.
- **How it was caught, twice:** a hand-worked case for every kind of sentence in the regression suite ("holds with a
  repairer"), and `check_matchup.py` scanning 94,208 explanations for "NaN" and checking each printed time against
  its own layer ends (16 pairs failed).
- **Do this instead:** when a rule built for a moment (`t < capSec`) is reused at the end of something that may never
  end, write the never-ending case on its own line (holding: only what runs for ever counts). Test it by name, and
  scan generated text for `NaN`, `undefined` and `Infinity`.
- **Also:** CSS margin isn't a space. "Threat" in its own span next to "Weaknesses" looked right, but the text read
  "ThreatWeaknesses" (what a screen reader names the button). Put a real space between words in separate spans.

## 55. Flex items are centred, not set on a baseline

- **What happened (v2026.10.14.58, the owner's screenshot "alignment issue"):** the open Weaknesses card's toggle is an
  `inline-flex` button with `align-items: center`. "Threat" / "Your" (small capitals) and "Weaknesses" (13 px) became
  two flex items, each centred on its own, so the small word sat 1.5 px above the name's baseline. The collapsed row
  looked right because there the words were inline in one span. No check measured it.
- **Do this instead:** words meant to read as one line go in one inline box (here `.cc-name`) so they share a line
  and a baseline. To check alignment, compare baselines, not boxes: a text's Range rect bottom less its font's
  descent (canvas `measureText(...).fontBoundingBoxDescent`). A 0x0 probe placed after the text gives the baseline
  only in an inline context; next to a flex item it becomes a flex item itself and reports the centre.

## 56. A rename changes what people see, not where their data lives

- **What happened (v2026.10.14.60, the rename to EVE Threat Assessment):** the old name is also in the browser
  storage keys (`dscanMyShip`, `dscanDmgPreset`, `dscanFitView`), the item cache database (`dscan-tool-cache`), the
  repo (and so the GitHub Pages address) and many file names. Renaming those would have wiped every user's saved
  ship and cache and broken links, for no visible gain.
- **Do this instead:** rename the visible text only, say in a comment where the old name stays and why, and check
  that data saved before the rename is still read after it (`header_check.py` saves a ship, reloads, finds it).
- **Also:** to check that two things don't overlap, measure what's drawn. The header's `h1` box spans the whole
  width, so it always "overlapped" the version tag; the text's own Range rects are what can collide.

## 57. "Execution context was destroyed" wasn't a navigation: read the protocol log

- **What happened (v.51 to v.60, fixed v2026.10.14.61):** page checks stopped now and then with Playwright's
  "Execution context was destroyed, most likely because of a navigation", always on a `page.evaluate` that built a fit
  and drew it as Pilot losses (parseEftFit, estimateHpAndDps, renderFitTabs). It was written off as a browser hiccup
  for ten versions: reruns passed, and logging navigations, loads and crashes showed nothing.
- **How it was found:** a new check reproduced it every time. Running with `DEBUG=pw:protocol` showed what Chrome
  had actually answered: `{"error": {"message": "Promise was collected"}}`. The promise the evaluate waited on was
  garbage collected while the page drew a big fit synchronously inside it; nothing navigated (the page's own state was
  intact afterwards). Starting the same function from a timer and polling for its result never failed.
- **Do this instead:** `esi_from_sde.run_async(page, fn, arg)` for page functions that build and draw a fit. More
  generally: when a tool's error message guesses at the cause ("most likely because of a navigation"), get the raw
  answer underneath (the protocol log, the HTTP response, the exception's original message) before calling it a
  flake. A flake that only ever happens at one kind of call is not random.

## 58. A pipe write is asynchronous: don't exit right after it

- **What happened (v2026.10.14.61):** `eft_engine.py`'s Node side wrote its whole result as one line, then called
  `process.exit(0)`. With more fits the line passed 64 KB and was cut off: Python failed with JSONDecodeError
  "Unterminated string". It had worked for months because the output had always been small.
- **Do this instead:** exit in the write's callback (`process.stdout.write(text, () => process.exit(0))`), or let the
  process end on its own.

## 59. A handler's source value is the source's MODIFIED attribute: a script changes it

- **What happened (found v2026.10.14.64, there since v2026.10.14.40):** the drone (and new fighter) handler rows read
  the carrying module's RAW attribute (`m.attr`). pyfa reads `src.getModifiedItemAttr(...)`, and a script loaded in
  the module changes exactly those attributes: an Omnidirectional Tracking Link with an Optimal Range Script doubles
  its drone range / falloff bonus and zeroes its tracking and explosion bonuses. So a scripted link gave drones its
  UNSCRIPTED bonuses. Nothing caught it: every golden drone fit had an unscripted link.
- **How it was caught:** the new fighter fits were built to reach every handler on the generated list, scripts
  included (LESSON #53); the scripted link failed `check_application.py` at once. A drone twin
  (`vexor_constructed_scripted_omni_link_drones`) then failed the old page too.
- **Do this instead:** when a generated row says "value from the carrier's attribute X", feed it the carrier's
  attribute after its own charge / script and self effects (here `ewarAttrsFor(m, script)`), per copy, scripted
  copies first. When building golden fits for a handler table, give every module that takes a script one scripted
  copy.

## 173. A handler's own range check is only as good as the distance pyfa passes it

- **What happened (build queue 060's build, 2026-11-20):** the EWAR plan said a neutralizer drone (Effect6691) drains in full within its
  own `energyNeutralizerRangeOptimal` and nothing past it, and a Cenobite's neutralizer (Effect6434) fades with distance like a module:
  both read straight from the handlers' bodies. pyfa never hands a drone or fighter handler the fight's distance: a projected fit's
  drones and fighters run with `forcedProjRange=0` (eos/saveddata/fit.py `__runProjectionEffects`), and pyfa's EWAR graph gives them
  infinite range, EV drones only inside the attacker's drone control range. Built as planned, the page would have matched no pyfa
  number past a few kilometres.
- **How it was caught:** before porting, reading how pyfa calls the handler (the projection loop), not only the handler itself.
- **Do this instead:** for a projected effect, follow the value from the handler to the code that calls it with which arguments
  (checklist step 2, "the code that consumes it"), and when pyfa has two models of the same thing (projected fit, graph), name both to
  the owner and let him pick. Phase A's TD drones used the plan's rule; the owner may want them looked at again.

## 174. A page check writes its mutant copies next to the page: don't commit while one runs

- **What happened (build queue 060, 2026-11-20):** `git add -A` ran while a page check was running its mutants in the background; the
  check writes each mutant as a temporary .html file in the page's own folder (so relative paths resolve), and one was committed and
  pushed to the branch. Removed in the next commit (never a force-push), so main never had it after the squash merge.
- **Do this instead:** commit only once background page checks have finished, and add files by name (`git add <paths>`), or look at
  `git status` for an unexpected `tmp*.html` before committing.

## 172. An effect on an item is not its bonus, and a projected effect's resistance is the effect's own first

- **What happened (build queue 050's review and build, 2026-11-17):** the EWAR plan named the target attribute a disruptor is resisted by
  from `remoteResistanceID`, and listed the Bastion Module among the hulls that resist weapon disruption because its effect (6658) has a
  `weaponDisruptionResistance` line. pyfa's `getResistanceAttrID` takes the effect's own `resistanceID` first (2113 for Effect6423 / 6424 /
  6694) and only then the item's attributes; and the Bastion Module I in today's SDE has no `weaponDisruptionResistanceBonus` at all, so the
  handler multiplies by its default: no resistance (the Siege Module II has -70). The plan was right about Siege and wrong about Bastion.
- **How it was caught:** the review read `eos/modifiedAttributeDict.py` before the build; the Bastion by the new disruptor check, which reads
  each victim's resistance from pyfa's own handlers and found a Vargur and a Kronos in Bastion at 1.0.
- **Do this instead:** for a projected effect, take the resistance from pyfa's `getResistanceAttrID` (effect first), and for "which items give
  X" run the handler on each carrier type and read the value, never the effect list alone. Say so in the plan's Sources with the type's value.

## 171. A reference built for one job carries that job's stubs

- **What happened (build queue 050, 2026-11-17):** the new disruptor part of `check_projected.py` ran pyfa's Effect6423 / 6424 through
  `tools/pyfa_effects.py`, which loads `eos/effects.py` with `calculateRangeFactor` replaced by `lambda: 1` (the oracle only ever ran a fit's own
  effects, where it never matters). Every disruptor came out at full strength at any distance, so pyfa and the tool disagreed past optimal, and
  the first reading was that the tool was wrong.
- **How it was caught:** the mismatches started exactly at the first distance past each disruptor's optimal; full strength there could only
  mean the range factor was 1.
- **Do this instead:** before trusting a reference in a new job, list what its loader stubs (`pyfa_effects.py`'s namespace) and put pyfa's own
  function back for the duration (`dis_apply` swaps `calculateRangeFactor` in and out). A check whose reference agrees with nothing at a
  boundary is telling you about the reference first.

## 170. A value stored rounded is rounded again wherever it is shown: work the shown value out in one place, and check every item against it

- **What happened (found at build queue 058's review, 2026-11-16):** `INTEL_MAP.sec` holds CCP's security rounded to hundredths
  (`tools/jump_table_update.py`). The map rounded that again to tenths for its colours and numbers, in several functions of their own
  (`itMapSecClass` / `itMapSecText` callers, the Wormholes tab's `whSec`, the Intel example's values). A system at 0.449 was stored as 45 and
  then shown as 0.5 in the high-sec colour: 19 such systems, all low-sec. The route planner (047) was right only because it reads
  `INTEL_MAP.band`, worked out from the unrounded value; nothing compared the two. 058's Security range filter, which compares "the number the
  map shows", would have matched those 19 under "High".
- **How it was caught:** reading the plan's one UNVERIFIED row (how the game rounds negative security) against the stored data: counting the
  systems that sit on an exact x.x5 and comparing the shown tenth with the band.
- **Do this instead:** one function works out the shown value (`itMapSecT`, tenths; since build queue 063 it returns the table's own tenth,
  below), every reader goes through it, and a check (`tools/check_sec_shown.py`) refuses any other reader of the stored field and runs the
  page's own function on every system. When a table stores a rounded value, say so beside it, and prefer storing the value people see (the
  generator has the unrounded one). (Written at 058, when the band settled the 0.45 line and 582 systems on an x.x5 edge were left open; 063
  below settled both at the source.)
- **Fixed at the source (build queue 063, 2026-11-21):** measured against ESI's unrounded values, 333 systems showed a tenth the game
  doesn't (Jita 1.0 for 0.9). The generator now stores the tenth the game shows (`INTEL_MAP.secT`, by the rule checked in game on 10
  systems), `sec` and `band` are gone, and the page never rounds security: `itMapSecT` returns the table's tenth, and k-space system names
  read it too (`itSecTab`) instead of rounding ESI's value. A value on a halfway point takes the tenth the owner saw in game
  (`SEC_CHECKED_IN_GAME`), else the nearest, named in the data pull request to check. The lesson stands: store the value people see.

## 169. Don't measure what's hidden, and don't key a cache on an inline element's width

- **What happened (found building 052, 2026-11-15):** Near You became a panel inside the map, shut by default. `itNearCap` cuts a big
  gang's names to 3 lines by measuring each row's names; rows drawn while the panel was shut measure 0 px, "fit", and the cut was cached
  ("nothing to cut") under a key built from the names span's `clientWidth`, which is 0 for an inline element whatever the width. Opened, the
  panel would have shown the whole names list. The same build found the cut measuring only the names span: in the narrow panel the names can
  start on the line after the word, three lines of names in a four-line entry.
- **How it was caught:** intel_layout_check's 300-pilot gang ("the names stop at 3 lines") failed once the layout changed.
- **Do this instead:** skip what has no client rects (nothing to measure) and cache nothing for it; key a measured result on a width that is
  real (the block's, not an inline span's); measure the box the rule is about (the whole line, not part of it); and measure again when the
  thing is shown (`itNearToggle` runs the row fitters on open).
- **See also #45** (the first time a hidden element measured 0).

## 168. A check that reads the real clock (or "main") passes or fails by when it runs

- **What happened (found building 027, 2026-11-08; fixed page unchanged, 2026-11-15):** the page counts 11:00-12:00 UTC as EVE's daily downtime: from
  10:56 the strip says it starts soon, and in that hour a failing ESI is called the downtime instead of "EVE's ESI is down". outage_check's ESI-down
  cases ran on the real clock, so every run between 11:00 and 12:00 UTC failed 5 of them (on an unchanged page too), and feed_down_check and
  intel_kills_check, which expect an empty strip, could fail in the 4 minutes before 11:00. Builds read the failure as a known flake and reran later.
- **How it was caught:** the same 5 failures in several deliveries' runs, always started between 11:00 and 12:00 UTC (051's run started 11:14, and
  outage_check passed alone at 12:18).
- **Do this instead:** a check whose result something on a timetable can change (the downtime, a daily reset, a "past 4 hours" colour) must not
  depend on when it runs. Here `tools/page_checks/off_downtime.py` gives the check a copy of the page whose downtime hour is 12 hours from the run
  (the page's own code, only the hour moved); a test of the timetable itself sets the page's clock near that hour. Prove it by running the old
  check on a page that thinks it's in the window (it fails) and the new one on the same page (it passes).
- **The same mistake with "main" (found by this fix's own run):** 051's `wormhole_menu_check` read `origin/main:index.html` as "an older page
  (part 1)". It passed on 051's branch and failed on every run after 051 merged, when main was part 2 itself. A check that needs an older page
  names the commit (`PART1 = '9459b35'`), never a branch that moves.

## 167. A press and hold that opens a menu under the finger: lifting it clicks the menu's first item

- **What happened (build queue 051, caught by its check before delivery, 2026-11-15):** the Wormholes tab's system menu opens on a 0.55 s press
  and hold on a phone, placed where the finger is. When the finger lifted, the browser sent its usual mousedown / mouseup / click after a touch to
  the same point, which by then was the menu's first item, "Home": every press and hold set a status nobody chose and closed the menu. The mockup
  (round 7) had the same flaw; its test opened the menu by script, so it never lifted a finger.
- **How it was caught:** the check pressed and held with real touch events (CDP `Input.dispatchTouchEvent`) and found the menu closed after the
  release; logging the events showed `click` on `.wh-mi` and the stack of the close.
- **Do this instead:** when a press and hold opens something under the finger, mark it and call `preventDefault()` on that touch's `touchend`
  (a non-passive listener): the browser then sends no mouse events or click for it. Test a long press with real touch events from start to
  release, never by calling the opener. Same family as #137 (a tap's click landing on what appeared under it).

## 166. Cutting stored data down for one reader breaks the others: list every reader of that store, and the fields each reads, before trimming it

- **What happened (build queue 049, caught at the build review, 2026-11-15):** the plan trimmed every zKillboard list the page keeps for the
  hour to a pilot's own entry, counts and ids, "including the System Analyzer's lists (`zkbCachedJson`)", written from the dossier's needs.
  Three System Analyzer features read every attacker of the killmails in those lists (which groups killed your side, who shot alongside it,
  the system's kills and losses), and `fetchKillmail` would have handed them a trimmed copy as if it were whole: wrong counts, no error.
  The plan also said the loss view lists a loss's 20 top attackers; only the Last kill line lists attackers, and only of a kill.
- **How it was caught:** before building, every caller of `zkbCachedJson` and `fetchKillmail` and every `.attackers` in the page was
  listed with what it reads.
- **Do this instead:** before a change cuts down what a shared store or cache holds, grep for every reader (the store's getter, the
  function that hands its items on, and each field the trimmed form drops) and note what each one needs. Trim only for the readers that
  need less, give the trimmed form a mark (`tk` / `tl` here) so a whole-item test refuses it, and keep it under its own key so an older
  page never reads it (`t:` + the address).

## 165. A redraw that keeps a scroll box's place must keep the page's place too: scroll the page into the redrawn part and redraw it several times

- **What happened (build queue 047, v2026.11.13.3):** the fix for the Wormholes list (046's bug: a redraw scrolled it to the top) kept the list's
  own scroll, and its check scrolled the list and redrew once with the page at the top. In the owner's hand test the list held, but the page
  "slowly creeping up every time the feed refreshes": Intel's card takes the map's box out of the page for a moment while it redraws, and the
  browser's scroll anchoring moved the page 15 px each time. One redraw at scroll 0 couldn't show it.
  The first fix put the map back where it was on screen, but measured it before the card's status line was filled in (15 px short): with the
  map's top on screen the page then went up 15 px a redraw, to the top (the owner's second look). The check had scrolled only into the map.
- **How it was caught:** the owner's hand test, twice (screenshots: the page lower each time, then higher).
- **Do this instead:** a check of "a redraw keeps the person's place" scrolls the page into the part that is redrawn, just above it, below
  it, and on a short window, and redraws three times or more, comparing the page's scroll and the element's place on screen. A correction
  measures only after everything the draw writes is written. Here the browser's scroll anchoring is off during the swap (`itAnchorOff`)
  and `itKeepPlace` runs last in `itRender`.

## 164. A text transform that will meet its own output must leave that output unchanged: test it on what it made (export, import, export again)

- **What happened (build queue 046, v2026.11.13.2):** the plan's mockup redacted a wormhole line by splitting it at each "<a pilot>" already
  in it and reading the pieces one by one. A line with no placeholder read right, but a shared line read again (exported after an import) lost
  its signature words: the piece after the placeholder had no "wh" in it, so the wormhole reader never ran on it and "sig MKV crit" became
  "<a pilot>". Every re-export would have taken more away, and the same report from two lists would no longer have matched.
- **How it was caught:** the round-trip check (export, import into an empty list, export again, compare the lines).
- **Do this instead:** when a transform's output can come back to it (a redaction, a normaliser, a formatter), make it idempotent and check
  it on its own output: here the line is read whole, with each placeholder read as one word the reader can't place.

## 163. A mutant that survives can mean the made-up world never holds the input the code guards against: give the test data that shape, and find the one case only the guard decides

- **What happened (build queue 044, v2026.11.13.1):** two of wormhole_sig_check's first mutants passed. Moving the wormhole reader after
  the system reader changed nothing, because the check's made-up system names ("N30000123") never start like the words a wormhole line
  holds ("1-3" in "class 1-3", "RZL-4"); in the real galaxy many null-sec names do. Turning off the per-ID removal mark changed nothing,
  because every line the check re-read was already skipped by 040's older rules (a line older than the entry, the same line again).
- **How it was caught:** the mutants, before delivery.
- **Do this instead:** when a mutant survives, ask what input would make the guarded code decide, and put it in the test world: here
  two made-up null-sec names starting "1-3" and "ZXB-4", and another line in the same second as the removed ID's report (the one line
  only the mark can keep out). If no such input exists, say what the guard is for (here, also the coming import) rather than dropping it.

## 162. A sandbox that sets state aside by a list of names doesn't cover state added later: new state the sandboxed builders read (a new store) joins the list in the same change

- **What happened (build queue 040, v2026.11.12.4):** the Intel example (017) draws its map, Near You and Feed with the page's own builders
  inside `itExSandbox`, which sets Intel's state aside by a list of keys (`feed`, `near`, `me`, `set`, ...) and the map's pins. The
  wormholes plan added a store (`tvWormholes`) that the map, Near You's badge and the line reader all use, outside `it`. Built as the plan
  said, the example's lines would have gone through `itWhTake` into the user's real store, and the example's map and Near You would have
  drawn the user's own wormholes.
- **How it was caught:** at the build review, by listing every caller of the functions the plan changed (`itAddReport` is called by the
  sandbox too) and every place the new store is read.
- **Do this instead:** when a change adds state that a sandboxed builder reads or writes, set it aside in the sandbox in the same change
  (here an empty store and a flag that stops saving), and give the check a mutant without it. `wormhole_filter_check.py` checks the
  sandbox writes nothing and reads an empty store.

## 161. "No sideways scroll" can't see a control cut off inside a box that hides its overflow, and a box placed at left:50% wraps in half its parent's width: check each control lies inside its box

- **What happened (build queue 040, v2026.11.12.4):** the map's filter bar is placed at `left:50%` with `translateX(-50%)` inside the
  map box, which has `overflow:hidden`. The mockup put the Wormholes list button outside the bar on the right, and at 390 px the six
  44 px filters plus the list button were wider than the box: the outer buttons were cut off by the box, while the mockup's check, "no
  sideways scroll", passed (the page itself didn't scroll). Letting the row wrap then wrapped it three to a line: an absolutely placed
  box sized to its content gets only the width from its left edge (half the box) to the right edge to wrap in.
- **How it was caught:** looking at the 390 px screenshot of the built page, not only at the check's result.
- **Do this instead:** for controls inside a box that hides overflow, check each control's rectangle against the box, not the page's
  scroll width. To let an absolutely placed, centred row wrap, give it both edges (`left` and `right`) rather than `left:50%`.
  `wormhole_filter_check.py` checks every filter button and the list button inside the map box at 390 px.

## 176. The `hidden` attribute loses to any rule that sets `display`: an element the code hid stayed drawn

- **What happened (found building build queue 064, 2026-11-21):** with your system not known (in J-space with no known way in), `itMapRefresh`
  set `itm.cv.hidden = true` to hide the Intel map's canvas, since build queue 039. The rule `.it-map-box canvas{display:block}` beats the
  browser's own `[hidden]{display:none}` (an author rule wins over the user-agent sheet whatever its specificity), so the canvas never hid:
  after a pilot switch into J-space the old map, with its YOU pin on the old system, stayed under "isn't known". The same file already had the
  fix for the Wormholes tab (`.wh-box canvas[hidden]{display:none;}`), and `.it-map-fb` (display:flex) would have done the same.
- **How it was caught:** a screenshot of the state the check set up, not the check itself: the check read `fb.hidden`, which was true.
- **Do this instead:** a class that sets `display` gets its own `[hidden]` rule beside it, or the state is a class on a parent (064: the map box
  gets `nomap`, and `.it-map-box.nomap > :not(.it-map-msg)` hides everything but its message). A check asserts `getComputedStyle(e).display`
  (or the element's box), never the attribute alone, and a screenshot of each new state is looked at before delivery.

## 177. Points standing in for a continuous range can't back a "safe" claim: the real value falls between them

- **What happened (found building build queue 070, 2026-11-23):** the Mass panel's mockup (and the plan, section 4) tracked the holes still
  possible as points: 161 totals across the ±10% range, each with all of it left, cut down by every Show Info answer. A step was "safe" when no
  point could be closed by it. The build's replay (each ship of a step jumping against one real hole) used totals between the points: a B274 of
  2,037,288 t had 988 t left when the smallest point said 1,200 t, so a Heron trip (1,150 t) marked safe closed the hole with it on the far
  side. The mockup's own checks passed because their holes were the points.
- **Do this instead:** keep boxes that cover the whole range (a total and an amount left, each with its half-width), keep a box while any hole
  in it fits every answer (`hmBoxSays`), and count a jump safe only when no hole in any box could be closed. Test the promise against the exact
  range, not a sample: for a fresh hole the answers pin the total to an interval the check works out itself (`wormhole_mass_check`'s REPLAY),
  and every step marked safe must need less than the least any of those holes has left; holes at a box's edge as well as its middle.
- **Also (the same build):** a made-up fit with a module whose name the game doesn't have ("100MN Microwarpdrive II"; a battleship's is the
  500MN) is built without it and no error is shown, so a check built on it tests a different fit. Read back what the page built (the
  module-state list) before trusting a number from it.


## 178. A plan ranked only by risk can be safe and useless: count what each choice costs, and show the trade-off

- **What happened (build queue 070, at the review, 2026-11-23):** the Mass steps always put a fully safe step before a risky one, whatever it
  moved. With a Megathron and a Heron on a hole at less than 50%, the Megathron's next trip had a small chance of closing the hole behind it, so
  every step was the Heron: "about 49–80+ steps". The owner: [stated] "80 steps basically converts to 40 trips while waiting 5 minutes each round
  trip." Over three hours of shuttling, which nobody would do, shown as the answer.
- **Do this instead:** when a rule ranks by one thing (risk), work out what the winner costs in the unit the user pays (here time: a minute a
  step plus the polarization waits, counted from each jump) and show it. When it is costly, offer the cheaper choice beside it with its odds and
  its own cost, and leave the pick to the user (`hmSlow`, `hmWaysOf`, `WH_MASS_SLOW_MS`; the owner agreed to "offer both choices" with the time). A
  preview that strands someone isn't a step count: leave such runs out and show the odds instead. See also #190: a held-back safe step is
  picked, not offered, when every other step is risky.
## 179. A control placed against a row of others is covered when the row grows: list what is placed against it, and measure the phone with everything showing

- **What happened (build queue 071, at the review, 2026-11-23):** the Home plan added a house button to the Intel map's top row of zoom
  buttons. "Hide all routes" sits a fixed distance from the map's right edge (`right:148px`, 182 with the bridge lines button), so a wider
  row would have gone under it; the plan didn't mention it, and the mockup's checks never showed it. Measured on main at 390 px, the map is
  310 px wide and "Hide all routes" (115 px, top left) already covered the + button with the four buttons, and 59 px of the row with the
  bridge lines button: a phone bug since 059, behind a kept route.
- **Do this instead:** before adding to a row of absolutely placed controls, search the CSS for what is placed against it (`right:`, `left:`,
  `:has(...)` offsets) and say in the plan where each goes. Measure the real page at 390 px with every optional control showing (the bridge
  lines, a kept route, Home), not the new one alone; a check asserts no overlap (`intel_home_check.py`'s `over`), with a mutant per placement.
## 180. A planned mutant can be equivalent to the code: work out whether it changes any result before relying on it

- **What happened (build queue 067, 2026-11-24):** the Distance plan's mutant "the raw LY instead of the rounded one (a system shown as 7.00 LY
  left out)" was meant to prove the filter compares what the hover shows (light years rounded up to 0.01). But the range is set in whole
  tenths, and for a whole step N, `ceil(x × 100) ≤ N` holds exactly when `x × 100 ≤ N`: rounding up and then comparing with a whole number
  of hundredths is the same test as comparing the raw value. The mutant could never fail, so a check built on it would have passed with
  or without the rounding it was meant to guard.
- **How it was caught:** at the build, before the check was written, by working out what the mutant changes.
- **Do this instead:** before writing a mutant, name an input where it gives a different answer; if there is none, it is equivalent and
  proves nothing. Mutate what can differ: here rounding to the nearest hundredth instead of up, with a test world that holds a system just
  past a tenth (shown one hundredth over) and asserts it stays out (`ly_distance_check.py`).
## 181. When pyfa adds a run time or changes the order, the oracle must too

- **What happened (build queue 042, 2026-11-24):** pyfa v2.70.1 counts Synchronizer rigs through the faction modules' own effects,
  which run in a new first pass, `runTime = 'earliest'`, and its `fit.py` now processes rigs and subsystems before other modules.
  `tools/pyfa_fit_oracle.py` ran only `early`, `normal`, `late`, so it never ran the writers and counted no module. Against v2.70.1
  the dry run showed every Synchronizer golden "differing" from pyfa, by figures that were the oracle's, not pyfa's: the page looked
  wrong in the opposite direction from the real change (lower resists than the page for the offline-hardener fit, whose count went up).
- **How it was caught:** at the build review, by reading the oracle's loop beside pyfa's `fit.py` before trusting the mismatches.
- **Do this instead:** when pyfa moves, diff its `eos/saveddata/fit.py` calculation loop and `eos/gamedata.py` run times against the
  oracle's `calculate()` before reading any comparison; a mismatch on every fit of one mechanic is a reference problem until shown
  otherwise. The oracle now runs `earliest` first and sorts rigs and subsystems first, as v2.70.1 does.

## 182. A pin taken from the tool where the comparison skips that stat checks nothing

- **What happened (build queue 042, 2026-11-24):** build queue 035 modelled the 'Vigilant' Vital Shield Boost Amplifier's active bonus
  (pyfa v2.70.0 Effect13049) as a row in `SIEGE_FAMILY_REMOTE_REP_EFFECTS`, a table the page reads only for siege-family modules, so the
  bonus never reached the page. `compare_fit_stats.py` left shield reps out on any fit with an amplifier, so the Drake golden's
  `shieldRepSustainedDps` was pinned from the tool's own number (86, the amplifier's plain bonus) and nothing compared it with pyfa.
- **How it was caught:** 042 rewrote the effect for v2.70.1; the new Drake fits gave 85.56 HP/s online and 118.68 active in pyfa, the
  same 86 the old "active" pin held.
- **Do this instead:** before pinning a value, name the check that compared it with pyfa; if a check skips that case, widen the check
  (here: amplifiers are compared now, 10 goldens) or say in the pin's note that it is the tool's own number. A row added to a hand
  table must land in a table the engine reads for that module (grep the table's readers).
- **Again (build queue 102, 2026-12-18):** the same build of 035 put the True Sansha Synchronizer's afterburner cap-need penalty (Effect13005)
  in that table too, so an afterburner beside one needed 22.5 GJ a cycle instead of pyfa's 112.5. No golden had the pair until 102's Omen;
  `compare_fit_stats.py` then showed it. Now `audit_effect_tables.py` refuses a row in a `SIEGE_FAMILY_*` table for an effect any non-siege
  item carries, so this class fails the audit instead of waiting for a golden.

## 160. A timing measured at the default setting isn't the feature's timing: time every loop at the setting's largest value, with the step that grows fastest in it

- **What happened (build queue 039, v2026.11.12.3):** the map-look plan gave its new layout as "7 ms". That was the layout without its
  push-apart step, at the mockup's reach of 10 jumps. The mockup's push compared every pair of systems in the reach 120 times: 55-108 ms at
  10 jumps, and 8.5-10.5 s at "Jumps shown" 30 (3,324 systems around C-J6MT), a frozen page on any jump, resize or reach change.
- **How it was caught:** at the build review, the mockup was rebuilt on current `main` and timed at the default reach and at the largest
  the stepper allows, before any code was written.
- **Do this instead:** time a plan's loops at the largest value every setting they depend on can take (the reach's 30, the whole galaxy,
  the longest list), and name the step that scales worst. A step comparing everything with everything goes through a grid or another
  index. The check keeps the bound: `intel_map_look_check.py` times the layout at a 30-jump reach and a redraw of the whole galaxy.

## 159. Deleting by name deletes what the name once meant: before removing a feature's code, checks or CSS, find every live caller and every class still drawn

- **What happened (build queue 038, v2026.11.12.2):** the queue item said to remove the System Analyzer's hidden fleet view and Against
  Your Ship "and the checks `fleet_view_check.py`, `fleet_vs_check.py`, `vs_check.py`". `fleet_vs_check.py` never touched either hidden
  view: since v2026.10.31.1 it checks the live Fleet tab (its name is left over from a card taken out then). The fleet view's code block
  also held `saHullFits` and its helpers, which the Pilot Dossier and the Fleet tab use for a group's common fit, and its CSS block held
  `.fl-sum`, `.fl-row`, `.fl-stat`, `.fl-dbar`, `.fl-dk`, `.fl-msg`, which the Fleet tab's summary and victim cards draw. Deleting by the
  names in the plan would have dropped a live check, broken the dossier's and the Fleet tab's common fits, and unstyled two live cards.
- **How it was caught:** before deleting, every name defined in the block was searched for outside it (a script listing each one's uses),
  every class in the CSS block was searched for in the script, and the check's own docstring was read.
- **Do this instead:** for a removal, list what the block defines (functions, constants, classes, info keys, checks) and search each one
  outside the block; keep what is still used, and say so in the plan or the pull request. Read a check's docstring before deleting it by
  its name. In the same build, `itB64` turned out to decode 16-bit numbers, not bytes: read a helper before reusing it on another table.

## 158. Of several files that each could be the live one, pick by when it was last written, not when it started; and when moving between them, skip what the old one already gave

- **What happened (found 2026-11-11 by the owner, fixed in v2026.11.12.1):** Intel showed "no lines yet" for over ten minutes while his intel
  channel had new reports; kills still came in. Two of his characters had a log of that channel: his alt's started hours after his main's,
  then went quiet when the alt logged off; his main's kept logging. `itScan` watched the log that STARTED last (your own only if it started
  within an hour of that), so it read the quiet one, whose lines were all older than "forget reports after".
- **How it was caught:** the owner's status line ("no lines yet"), then the timestamps of the newest line in each of the two files: one
  hours old, one a minute old. Logging off and on (new files for both) made it work, which confirmed the pick.
- **Do this instead:** compare files by their last-modified time (`getFile().lastModified`), at each look through the folder; keep the one
  watched when another is only a moment newer, so two live copies don't flip. When the page does move, read the new file's end and skip
  the lines the old one already gave (same time, who and text), and treat what's older than the last look as history, so a move neither
  doubles reports nor floods old ones as new. Check with the stand-in folder's own write times (`intel_logs_check.py`) and a mutant of the
  old pick.

## 157. Two things that each replace the login (the return from EVE, a renewal) must never run at once: the later one waits for the earlier, and a stale answer is dropped, never acted on

- **What happened (found by build queue 036's full run, fixed in build queue 037):** `sso_game_check.py` timed out, about 1 run in 4,
  in the case "logged in, turned on later: one Continue to EVE". The check was right; the page logged the user out. Back from EVE
  while logged in, the reload keeps the login (`tvSsoWho`, the refresh token) but not its access token, which lives in memory. While
  `ssoFinish` was swapping EVE's code for the new tokens, the online check (Show when I'm online in EVE) asked `ssoAccess`, which
  renewed the old login with its refresh token. The new login then landed (`ssoKeep`); the renewal, checking its token afterwards,
  saw a different login, called `ssoLost`, and `ssoEnd` revoked the refresh token now stored: the new login's.
- **How it was caught:** the check failed on `main` too, so it wasn't the branch. The stand-in's log showed a second token request
  (`refresh_token`) right after the code exchange, then a revoke; a copy of the page with a one-line trace in `ssoAccess`, `ssoRenew`,
  `ssoKeep`, `ssoLost` and `ssoEnd` named the caller (`ssoOnTick` → `ssoOnCheck` → `esiFetch`) on the run that failed.
- **Do this instead:** keep one promise for each thing that replaces the login while it runs (`sso.retP` for the return, beside
  `sso.renewP`), and make whatever asks for the token wait for it first (`esiFetch`'s login branch, and since build queue 097 `shAuth`, the
  shared map's login, which waits for `sso.retP` and the old login's move into the store, `ch.migP`). `ssoAccess` (the selected character) and
  `chAccess` (another saved character, build queue 105) are called only from esiFetch and `shTokens`, which only `shAuth` calls
  (`check_request_gates.py`). When an answer comes back for a login that was replaced
  meanwhile, drop it: return the newer token, or say "logged out meanwhile"; never end or revoke from a stale answer. A caller that
  waited checked its permission before the new token existed, so check it again once the token is in hand (`esiFetch`: SSO-07, nothing
  sent). Test a race by holding the stand-in's answer until the case lets it go (never by timing), and keep a mutant of each half.

## 156. A panel opened from inside a heading inherits the heading's capitals and spacing; and text written for a builder must use only the forms the builder draws

- **What happened (build queue 036, v2026.11.11.3):** the profile's Standings ⓘ sits inside its section heading
  (`.pp-pane .pp-sh`: `text-transform:uppercase; letter-spacing:.16em`), and `.info-body` set neither, so the whole "How
  Standings works" panel was drawn in spaced capitals (the owner's screenshot). Every other panel looked right, because its
  button sat in a heading without either. Then 036's new text put two or three bold leads in one paragraph
  (`**Edge:** … **Faster:** …`), while `infoParaHtml` bolded only a lead at the very start: the others would have shown as
  literal asterisks, and the plan's own counts ("3 bold leads") read as if they would render.
- **How it was caught:** the owner, from the page; the second by the build review reading `infoParaHtml` against the new text.
- **Do this instead:** a box that floats out of where its button sits resets what it would inherit and shouldn't
  (`text-transform`, `letter-spacing`, and the like); test it from its worst host (`info_panels_check.py` draws every panel
  inside a profile heading). Before writing text in a builder's mark-up, read the builder (or draw the text through it) and
  check every form you used comes out as meant; the check counts one `<b>` per `**…**` pair. See also #101, #114.

## 155. A delivery that changes behaviour changes the panels that describe it

- **What happened (found by the accuracy pass of 2026-11-11, fixed in build queue 036):** deliveries changed what the page
  does without the ⓘ panels that describe it. Intel's panel still said your system comes from the Local log after Use my game
  location (build queue 028) let EVE decide too; Hostile said nothing of EVE standings after build queue 030; the dossier's
  panel named buttons (Fleet ▸, ▶) that v2026.10.31.3 and .6 had replaced; Intel's alerts were said to sound and notify after
  build queue 028 made both start off; the Fit panel's list of modules that start online missed the cynosural field and the
  Zero-Point Mass Entangler, which the code had started online since v2026.10.14.8 and .30.
- **How it was caught:** a line-by-line read of every panel against the code (Project doc roadmap/info-panels-accuracy.md),
  and the 036 build review for the Fit panel.
- **Do this instead:** every plan says "Info text it touches" (build queue README, "Info text stays true"), and every delivery
  searches `CARD_INFO` and `IT_EX_NOTES` for the words, labels and numbers its diff changes and fixes the lines it makes wrong in
  the same pull request (CLAUDE.md delivery step 7; the pull request says `Info text: checked; …`). A panel that names a
  module list or a default repeats a table in the code: name the table in the plan so the next change finds it.

## 154. A merge that keeps whatever the newer source lacks also keeps what the newer source removed

- **What happened (build queue 035, v2026.11.11.2, pyfa v2.70.0 / CCP build 3682781):** `refresh_golden_fixtures.py` merges
  a fixture with the SDE and keeps what only the fixture has, on purpose: live-ESI captures carry attributes and effects an SDE
  build lacks (zero placeholders, the Baryon Exotic Plasma XL's effect 600). The patch moved the Cerberus's kinetic missile
  bonus from Effect899 to 13056 and replaced the Hawk's 13025 with 13074-13076. The refresh added the new effects and kept the
  old ones, so five fixtures carried both bonuses: the Cerberus showed 384 DPS where pyfa shows 342, a fit the live page (which
  reads ESI) can never meet.
- **How it was caught:** `compare_fit_stats.py` (the tool against pyfa's own handlers on every golden fit) flagged the
  Cerberus; the refresh report's "effects only in fixture, kept [899]" named the cause. The regression pins alone would have
  been re-pinned to the wrong number, since a patch moves pins anyway.
- **Do this instead:** when keeping "what the other source lacks", tell "it never had it" from "it dropped it" with the
  previous version of that source, and only keep the first (`OLD_PYFA_SRC`: an effect the previously verified SDE had on that
  type and the new one doesn't is dropped and reported). After any data update, compare against the reference before
  re-pinning, never re-pin from the tool's own output. See also #6, #10.

## 153. Read only the parts of an outside file you use, and expect any part to change form: a table you never needed stopped the whole report

- **What happened (build queue 034, page unchanged after v2026.11.11.1):** the "Game data" job (`tools/sde_change_report.py`) failed
  on CCP's build 3682781 and stayed failed on every scheduled run. `chain()` walks CCP's changes files and turned every id of every
  table into an int, though the report reads only five tables (types, typeDogma, groups, dogmaEffects, dogmaAttributes). That build
  added tables whose ids are UUIDs (characterTitles, militaryCampaigns, militaryCampaignObjectives); the first one raised ValueError,
  and the patch-day report, the starting list for the pyfa update, wasn't made when it was needed most.
- **How it was caught:** the scheduled workflow's red job, read in its log (the traceback named `chain()` and the id); CCP's changes
  file for that build showed which tables had text ids.
- **Do this instead:** filter an outside file to the parts you use before converting anything (`USED` in `chain()`), so a change in
  a part you never read can't reach your code. In the parts you do read, a value in an unexpected form is skipped and said out loud
  (in the log and in what the owner reads, `skipped_note()`), not a crash and not a silent drop. Test it with a stand-in file that has
  a part in another form, and a mutant that converts everything (`check_sde_change_report.py` case 8, in the fast lints).

## 152. A press can't redraw the view that holds the control pressed (a list must still open, a file picker's input must survive): change that part in place, and make the view forget its last build

- **What happened (v2026.11.11.1, build queue 033, caught at the build review):** a refused sound file's warning (INTEL-09) stayed
  after going back to a built-in sound. The plan cleared it with the card's usual redraw, also on the presses that can't fire a change
  (choosing the same sound again). But Intel's card is rebuilt whole (`innerHTML`): a redraw on the list's own press would replace the
  list under the pointer, so it wouldn't open, and the "Your own file…" input lives in the same card, so a redraw while its picker is
  open would lose the pick.
- **How it was caught:** reading `itRender` at the review, before building; then a mutant ("a press redrawing the card") in
  `alert_sound_check.py`: the list on the page after the press was a different element. A second mutant showed the other half: taking the
  line off the page without forgetting `it.lastHtml` hid the next identical warning, because the card's next build matched the last one
  and was skipped.
- **Do this instead:** on a press inside a card that's drawn by building and comparing, change only the part that's stale, in place
  (`itSndMsgDrop` removes the one line), and set the compare's last build to null so the next draw writes the card whole. Check that the
  pressed control is the same element after the press, and that the same state shown again right after is drawn.

## 151. Data read in several requests must change all at once: build the new copy aside and swap it in at the end, or whatever reads it meanwhile uses half of it

- **What happened (v2026.11.09.2, build queue 030, caught before delivery):** EVE's standings are two lists (your corporation's, then
  your alliance's, each maybe several pages). The first build stored each list as it arrived, so while the alliance's list was still
  being read the rule was already in use with the corporation's alone: for those seconds a group the alliance sets blue and the
  corporation red was coloured hostile, and anything that drew then (an Analyze, Intel's tick) showed it.
- **How it was caught:** the new check's slow-read case (`sso_standings_check.py`, 13 s per list): it waited for "in use" and found the
  re-draw count wrong, because "in use" came true halfway through the read.
- **Do this instead:** read into a local copy and assign it once, after the last request (`sideEveFetchAll`'s `L`); a failure keeps the
  copy in hand whole. In a check, wait for the read to be over (`tried && !busy`), not for the first sign of new data. And make a slow
  answer slow in the page (a wrapped `fetch` with a timer), not in a Playwright route handler: a handler that sleeps holds up every other
  answer the page is waiting for.

## 150. A page that leaves for another site can come back from the back/forward cache exactly as it left: undo "in progress" on pageshow, and drop what was kept for the return on a normal load

- **What happened (v2026.11.08.1 to .3, fixed in v2026.11.08.4, build queue 028):** the EVE button set `sso.busy` and "Opening EVE's
  login…", then sent the page to CCP. Back on EVE's page brought the page back from the browser's back/forward cache with `busy` still
  set: nothing listened for `pageshow`, so once the profile closed it showed "Checking your login with EVE…" in place of the button, and
  the button refused presses while busy. The player couldn't log in until a reload (the owner's report, 2026-11-07). The same trip also
  left a stale `tvSsoPending` in sessionStorage, which Phase 2's "restart Intel after the return" would have acted on at a later,
  unrelated load; and a tab running Intel told the other tabs it was away, which nothing undid after a Back that loaded the page fresh.
- **How it was caught:** the owner's hand test (Back on EVE's page); the stale entry and the stuck "paused" line by the new check's Back
  cases (Playwright's go_back loads fresh in a headless browser, so the cache case is a synthetic `pageshow` with `persisted`).
- **Do this instead:** keep "leaving" (set just before the page goes) apart from "busy" (only while a real return is checked); on
  `pageshow` with `persisted`, undo "leaving" and say nothing changed; on a normal load without a return, drop what was kept for it and
  undo what was announced for it (here: tell the other tabs the trip is over); and test both the cache and the fresh load.
- **And announce before leaving, not in pagehide:** the "away" message to the other tabs was first sent from `pagehide`. It arrived in
  the headless check but not in the owner's Chrome, which keeps the page in its back/forward cache (the other tab learned only from the
  lock coming free, and said Intel was closed). Send what other tabs must hear just before the page goes; pagehide is a second chance.
  The check now drops pagehide's message, as that Chrome did.

## 149. A check runner that compares with the wrong starting point passes by testing nothing: compare with where the branch left main, and say what was compared

- **What happened (v2026.11.08.3, build queue 026):** `run_checks.py --auto` asked the picker what changed, and the picker, with a
  .git folder and no `--since`, compared with the last commit (`git diff HEAD`). The build session commits as it goes, so by the time
  the checks ran everything was in that commit: no change, tier "fast", 21 lints, 0 page checks, "RUN CHECKS: 0 failed". Rerun with
  a copy of main it picked 82 page checks and one failed, a real bug of that delivery. The other way round, every edit to the page
  changes the CSP meta's script hash (line 6), which the picker read as a change to every area: a one-line Intel change ran 82 page
  checks. A replay of 12 deliveries also found lint inputs and the site's icons unmapped, so they picked everything.
- **How it was caught:** the summary line ("0 page checks") of a page change; then a fresh session's dry run, whose plan listed the
  CSP line and the git-ignored names list as changes.
- **Do this instead:** compare with `git merge-base HEAD origin/main` (origin/main itself in a shallow clone), committed work
  included, and print what was compared; ignore a hash that only follows other edits and files that are never delivered; replay
  past deliveries through a changed picker to see what each would have run.

## 148. Stopping a reader must also stop what it already queued at the gate: check whether the reader still runs after the wait, not only before

- **What happened (v2026.11.08.3, build queue 026, while building):** the one-tab check counted R2Z2 requests per tab. After Intel
  moved from tab A to tab B, A still sent 5 requests in the next 4 seconds. Its read-back had queued a batch of reads at the gate
  (`itKillTurn`, one start every 200 ms); `itStop` bumped `it.gen`, and the reader checks the generation after each batch, but the
  requests already waiting at the gate went out one by one when their turn came. The same happened every time Intel was switched
  off during a read-back, unnoticed since v2026.10.30.3, because no check counted requests after a stop.
- **How it was caught:** `intel_one_tab_check.py` counts each page's R2Z2 requests after the move and expects none from the old tab.
- **Do this instead:** in a gate that holds requests back, check after the wait that the caller is still current (`itR2Fetch`: the
  reader that queued the request is still `it.kf` and Intel is on) and drop it otherwise. A check for "it stopped" counts requests
  after the stop, not just the flag. See also #106.

## 147. A format a plan writes down is a claim, not a source: check it against the provider's own before it becomes a check in code

- **What happened (v2026.11.08.1, build queue 024, while building):** the SSO plan said the access token's `sub` "matches
  `EVE:CHARACTER:<digits>`". CCP's tokens carry `CHARACTER:EVE:<digits>`. Built as written, every real login would have failed the
  token check (SSO-04), and the stand-in, made from the same plan, would have passed it: the check and the code would have agreed with
  each other and both been wrong.
- **How it was caught:** before writing the regular expression, the format was looked up in CCP's documentation for validating the
  token and in a published client library's claims model; both say `CHARACTER:EVE:`.
- **Do this instead:** for every field a security check matches exactly (a claim's form, an issuer, an audience, a header), find the
  provider's own page or a primary source and write the source next to the code; build the stand-in from that, not from the plan.
  Where the plan is wrong, say so in the pull request so the plan gets corrected. See also #118.
- **Made a rule for planners too (2026-11-08, the owner: "let's force planners to learn from it as well"):** it lives in one place,
  the build queue README's "Facts from outside the project carry their source", enforced by `tools/check_plan_sources.py`.
- **Again in build queue 096 (v2026.12.17.3, found at the build review):** the usage page's plan read storage from Cloudflare's dataset for
  key-value objects, which is empty for SQLite-backed ones like ours, and counted every WebSocket message as a request where the bill counts 20
  as one. One bar would always have read 0 and one too high, and the stand-in, answering as the plan said, would have passed both. A number a
  provider counts needs the kind of thing it counts and its unit checked too; ask each dataset on its own, so a wrong name costs one number;
  and compare with the provider's own dashboard at the hand test. Also there: the plan's prototype told the Directory its counts from `alarm()`,
  hourly when it was written; by the build the alarm ran as often as every 5 s (LESSON #197). Re-check what a prototype's hook is called by.

## 146. Measure rows in a scroll box against the box itself: make it positioned, and never take a sticky row's offsetTop

- **What happened (v2026.11.07.5, build queue 011, while building):** the dossier's kill rows past 10 scroll inside a box exactly 10
  rows tall, its heading row inside it and sticky so the columns stay over theirs beside the scrollbar. The height was worked out as
  the 11th row's `offsetTop` minus the heading's. Both were measured against the nearest positioned ancestor outside the box, and the
  sticky heading's `offsetTop` includes how far it has moved while stuck: with the box scrolled 840 px the height came out 839 px off,
  and "scroll the first new row under the heading" landed in the wrong place. At scroll 0 (the first draw) it happened to be right.
- **How it was caught:** `list_caps_check.py` measured the box after three presses of "Show 10 more", when the box had scrolled.
- **Do this instead:** give the scroll box `position:relative` so its children's `offsetTop` is from the box's own top, whatever it is
  scrolled to, and measure from plain rows (`rows[10].offsetTop` is heading + 10 rows); use a sticky element's `offsetHeight`, never
  its `offsetTop`. Test the measure with the box scrolled, not only freshly drawn. The same build's "+N more groups below" line had
  the matching trap: shown, the line covers the column's bottom, so the count is taken again once it shows.

## 145. A security policy the checks switch off is untested: one check runs the page with it on, every other opens with bypass_csp=True

- **What happened (v2026.11.07.3, build queue 023):** the page got a Content-Security-Policy that allows only its own inline script,
  by sha256. Most page checks can't run under it: `esi_from_sde.run_async` runs page functions through `eval`, which the policy
  refuses, and checks that write a modified copy of the page, and every mutant, change the script and so its hash. The plan's
  answer, taken here, is `bypass_csp=True` on every page check's browser context (95 calls in 63 files). The danger in that is
  quiet: with the policy off everywhere, a policy that blocks something the page needs (a host, a worker, an image fallback), or
  a policy that lets an injected handler through, would pass every check.
- **How it was caught:** the plan's prototype (Project doc roadmap/sso-hardening-plan.md) showed both sides before the build: 11
  checks broke under the policy, and the page itself ran under it with zero violations.
- **Do this instead:** keep exactly one check with the policy on (`tools/page_checks/csp_check.py`): the unmodified page served
  over HTTP, a tour that reaches every host and the worker, 0 `securitypolicyviolation` events, an injected `<img onerror>` refused,
  every image fallback kind working, no Referer sent, a CRLF copy still running. Every other page check opens with
  `bypass_csp=True` because it tests behaviour, not the policy. Never turn the policy off in csp_check to make it pass: change
  the policy (`EXPECTED` in tools/csp_hash.py) or the page. And hash the script the way the browser does (HTML turns CRLF into LF
  before hashing), or a Windows checkout writes a hash that stops the live page.

## 144. Escape for the place the text goes: text-node escaping isn't attribute escaping

- **What happened (to v2026.11.07.1; fixed in v2026.11.07.2, build queue 021):** `escapeHtml` set a div's `textContent` and read back
  its `innerHTML`. That is what text needs (`&`, `<`, `>`), not what an attribute needs: `"` and `'` came back as they were. The page
  put its output inside double-quoted attributes about 150 times (`title`, `aria-label`, `value`, `data-*`). A fit name with a `"` in
  it, pasted into the Fit Analyzer, closed a `title="..."` and added its own attributes, an `onmouseover` included, and a fit saved
  in My Fits did it again on every load. Fit names are shared on Discord, forums and wikis. LESSON #104 had met the same gap and
  worked around it at one place (`.replace(/"/g, '&quot;')`) instead of fixing the function, so every other attribute stayed open.
- **How it was caught:** the SSO security review (Project doc roadmap/sso-security-review.md) fed a harmless marker,
  `"'><b data-pwn=...>x</b>`, through the outside text a local copy of the page draws, with made-up data and no network.
- **Do this instead:** escape for where the text goes. `escapeHtml` now escapes `& < > " '`, so it is right for both text and
  double-quoted attributes; build every attribute from outside text as `attr="${escapeHtml(x)}"`, never single-quoted or unquoted.
  When one place needs a workaround for a shared helper, fix the helper and look for every other place it's used. Escape once:
  never escape text that is already HTML (`html_escape_check.py` checks for `&#39;` / `&amp;` showing as text).

## 143. Playwright's click scrolls the page to the element first: to test whether a press scrolls the page, press with element.click()

- **What happened (v2026.11.07.1, building intel_filters_check for 010):** the plan says opening a Near You row scrolls only the
  list, never the page. The check pressed the row's toggle with `pg.click()` and read `window.scrollY` before and after; it moved
  every time, so the page looked wrong. Playwright's `click` scrolls the element into view before it presses (actionability), so the
  page had been moved by the check, not by the page.
- **How it was caught:** the same press from `element.click()` in the page left `scrollY` at 0, and the page's own code has no
  `scrollIntoView` or `window.scroll` on that path.
- **Do this instead:** when a check asks "did this scroll the page?", press with a JS `element.click()` (or dispatch the event), and
  bring the element into view yourself beforehand if the case needs it. Use `pg.click()` where scrolling doesn't matter. See also #142.

## 142. A sync Playwright check's stand-ins answer only while Playwright runs: never time.sleep, and restart a reader with a new generation

- **What happened (v2026.11.06.6, building outage_check for 015 and 019):** two of the new check's cases failed in ways that looked
  like page bugs. (1) The check waited with `time.sleep`; Playwright's sync API runs route handlers only while Python is inside a
  Playwright call, so every request the page made during the sleep hung, and ESI's once-a-minute /status/ seemed never to be sent.
  (2) Between cases the check replaced `it.kf` (the kill reader's state) while the previous case's reader was still running; that
  reader kept going and wrote into the new state (`itR2Fetch` reads the global `it.kf`), so the new reader's requests were held back.
  A third looked like a stuck countdown: the check read the strip 1.3 s after a change, and the page's 1 s sweep can come later.
- **How it was caught:** debug prints of the page's own state (the reader busy with nothing sent, a pending fetch that answered at
  once when asked from the check) instead of changing the page.
- **Do this instead:** in a sync Playwright check, wait with `pg.wait_for_timeout` or `pg.wait_for_function`, never `time.sleep`.
  Restart a reader the way the page does (turning Intel off and on bumps `it.gen`, so older runs stop), not by swapping its state.
  Wait for what the user would see (the strip's text) rather than reading it a fixed time after the cause.

## 141. A word the reader sets aside can sit inside a name: look names up across it, then decide by the exact spelling

- **What happened (to v2026.11.06.4; fixed in v2026.11.06.5, build queue 020):** Intel's reader marks filler words ("from", "of",
  "the") as used before it looks for pilots, and pilots are only looked up within runs of unused words. A three-word pilot name with
  "from" in the middle was split in two and never looked up whole; its first word alone happened to be another real character's name,
  typed in its own capitals, so the Feed row showed the wrong person. 018 had fixed the same kind of split for system names, but
  only around system words.
- **How it was caught:** the owner's Feed screenshot ("system pilot").
- **Do this instead:** when a step of a reader discards words before names are matched, ask which names those words could be part
  of. Look the longer stretches up in the same batch (no extra request), and accept them only on the strictest evidence (the name's
  own capitals, or dragged in), since a common word inside makes chance matches likelier. In the checks, give each new case a name
  never looked up before on that page, or a mutant can hide behind a name some earlier line already asked for.

## 140. Wait as long as the service itself waits, and let one slow item fail alone: a short timeout read as an outage stops everything

- **What happened (to v2026.11.06.3; fixed in v2026.11.06.4, build queue 014):** the page gave every zKillboard lookup 20 s, but
  zKillboard waits up to 60 s for its own worker and then answers 503 "API result unavailable". A big alliance list that took 25 s
  was read as "zKillboard isn't answering", which paused the whole page for a minute: on a 29-pilot Load all, one request was sent
  and nothing loaded. A retry after the pause usually missed the minute zKillboard keeps a finished list, so whether it worked
  looked random. Meanwhile an answer the browser couldn't read (Cloudflare's refusals carry no CORS header) didn't stop the page at
  all: each pilot asked again (22 requests in 21 s on a stand-in).
- **How it was caught:** the owner's report ("one call timing out and preventing the rest from being done"), one live look in his
  browser, then zKillboard's own source (view/api.php, cron/9.queueAPI.php) and a stand-in following its rule.
- **Also caught while building it:** the Fleet tab queues a row's Load in two places (`fkLoad` and the click handler). The new
  "ask afresh" flag was added to one; `zkb_slow_check` found the other. When a job gains a field, grep every place that builds it.
- **Do this instead:** read the service's source for how long it waits and what it answers when it gives up; wait just past that.
  Scope a failure to what failed (one list: retry it once, timed to what the service keeps), and pause everything only for what
  means the service is down or refusing, including answers the browser can't read (#106). Count "in a row" per item, so one list
  asked again isn't "the service is swamped".

## 139. A page that catches its own errors shows them on the card, not as page errors: a check must read that error line too

- **What happened (v2026.11.06.3, build queue 018):** a new loop in Intel's line reader looked one word before a line's start
  (`W[-1].linked`) and threw for every line that began with a system. Intel's reader catches its errors and shows them on the
  card ("Intel stopped reading: ... (APP-01)"), so every report vanished, yet `intel_place_check` printed "no page errors": it
  listened only for the browser's uncaught errors.
- **How it was caught:** every case in the check failed at once, old ones included; reading the new loop found it.
- **Do this instead:** a check for a part of the page that catches its own errors also asserts that part's error line is empty
  (Intel: `it.err`), not only that the browser saw none. In a loop that reads neighbours, check the index is in range before
  reading anything from it, not in the same step as another test that only sets a flag.

## 138. A check's setting for the next page load, kept in sessionStorage on a file:// page, can be gone after the goto: put it in the address

- **What happened (v2026.11.06.2):** `game_data_check` holds the page's ESI /status/ answer back by a delay that an init script
  read from sessionStorage, written by the check just before `goto`. In the full chain the setting was sometimes not there on the
  new load, so the answer came at once and three later lines failed in a row (each load inherited the last one's state, #77). It
  also timed the lookup from when the check asked, while the page's 3 s wait runs from /status/ being sent: on a busy machine the
  check reached the page seconds late (#115).
- **How it was caught:** the full chain (all tiers) on an unrelated delivery; alone it passed, then failed once alone too.
- **Do this instead:** pass a check's per-load settings in the address (`?gdchk=1500`, read with URLSearchParams by the init
  script), and time from the moment the page times from (the wrapper notes when /status/ is sent). Before trusting a fix for a
  flake, run the check several times side by side, then its mutants.

## 137. A control put where a sheet's backdrop is pressed gets that tap's click when the sheet closes on the press

- **What happened (v2026.11.04.4):** on a phone the lookup budgets' gauge took the top-left corner of the header, where nothing
  could be pressed before. The profile's sheet closes on `pointerdown` outside it (so a press anywhere dismisses it at once); the
  backdrop was gone by the time the same tap's `click` arrived, so the click landed on the gauge and opened the budgets panel.
- **How it was caught:** the full check chain: `my_ships_check` taps the backdrop at (20, 20) to close the sheet, then could no
  longer press the Fit tab (the budgets panel was open over it).
- **Do this instead:** when a new control goes where people press to dismiss something, check a tap there with that something
  open. A control under such a layer opens only for a click whose press began on it (keyboard clicks have `detail` 0).

## 136. A replace checked for one match before the edit can match twice after it: check the count where the replace runs

- **What happened (v2026.11.04.4):** moving the header's status line (`<span class="hero-status" id="cacheStatus" ...>`) into the
  new gauge's row, a script first checked the old line appeared once, then inserted the new row (which contained the same line,
  indented two spaces deeper), then removed the old line with `str.replace`. The old line's text was now inside the new copy too,
  so both went: the page lost `#cacheStatus`, and Refresh item data would have thrown.
- **How it was caught:** a layout probe that pressed Refresh item data found no `#cacheStatus` (the header check presses it too).
- **Do this instead:** count the matches in the same step as the replace (assert one, then replace once), or remove the old text
  before inserting its moved copy; search for the element's id afterwards. A moved line is a duplicate until the old one is gone.

## 135. Saving a growing list to localStorage on every event rewrites it all each time: keep a small fixed shape and save on a timer

- **What happened (v2026.11.04.4, plan review before the build):** the lookup budgets' plan kept ESI's use as "a rolling 15-min
  list in localStorage (time + caller + status code), trimmed on write". A busy minute is hundreds of ESI requests (a big Local's
  names and affiliation, a Fleet tab's killmails, 300 killmails for kills in a system). Each save would stringify and write the
  whole list on the main thread, so the cost of a burst grows with the square of its size.
- **How it was caught:** the build session's review of the plan against the code, counting the call sites and what a busy minute
  sends, before writing any of it.
- **Do this instead:** keep what is shown, not every event: counts per minute per kind (at most `ESI_USE_MIN` minutes times two counts, requests
  and errors, per kind in `ESI_KINDS`: small numbers in `dscanEsiUse`), merged into what another tab saved (read just before writing), saved at most once a second and on `pagehide`.
  A list that is already small and capped (zKillboard's 100 spends) can still be written per event.

## 134. A plan's promises about the code are guesses until checked against it: who knows the answer, when a timer runs, when text is built

- **What happened (v2026.11.04.4, plan review before the build):** the lookup budgets' plan, written two versions earlier, made
  three promises about the code that it doesn't do:
  - "pass `who` from the call sites": ESI's calls sit in shared helpers (`getType` has 47 callers, `getGroup` 34) that every
    feature and Intel's background lookups reach, so the call site knows only the kind of lookup, not the feature. Even for
    zKillboard the caller had to be threaded through five helpers (`saHullFits` alone serves three features). ESI is counted by kind;
  - "refresh it on the existing 10 s / 30 s age timer": that timer runs only while Intel is on, so with Intel off "37/100" would
    never go down. One timeout set for the next expiry does it;
  - "the message counts down": ZKB-01's text is written when the error is thrown and shown as plain text in about 16 places
    (`textContent`, escaped HTML, stored row messages), so it can't count down where it was made. It is found on the page and
    counted down there (`bgMsgSweep`; one pause for the page, so every copy shows the same time).
- **How it was caught:** the build session's review of the plan against the latest main (the build-queue README's rule since
  2026-11-04), by counting callers, reading when the timer starts and stops, and following one error to where it is shown.
- **Do this instead:** before a plan says "pass X from the call site", count the callers and find the layer that actually knows X;
  before it leans on an existing timer, read when that timer runs; before it promises live text, find where the text is built and
  every place it is shown. Extends #132 (layout) and #133 (data sources) to the code itself.

## 133. A data source's name says what it's about, not what's in it: open one real file before a plan counts on it

- **What happened (v2026.11.04.3):** the patch-day report's plan said that when an older build's data is no longer
  published, the report can "chain the per-build changes/<build>.jsonl files back" instead. Read for real (the owner's
  browser pane; this workspace can't reach CCP's site), a changes file only lists which IDs were added, changed or removed
  in each file, with no values: it can say WHICH items changed, never old -> new. Two smaller surprises in the same read:
  pyfa's data build (3624425) is not an SDE build at all (the chain jumps from 3632936 to 3607705), and the plan's "reuse
  Intel's /status/ call" pointed at a call removed in v2026.10.29.5.
- **How it was caught:** before writing the report, one real changes file, CCP's latest.jsonl and the first lines of the
  five files it reads (types, groups, typeDogma, dogmaEffects, dogmaAttributes) were opened and their keys listed.
- **Do this instead:** before a plan or a build relies on an outside file, open a real one and write its fields into the
  plan; say plainly what a fallback can and can't give (here: "changed (old values not published)"). Search the current
  code for a call a plan says to reuse before planning around it.

## 132. A plan's layout promise ("one line at these widths") is a guess until the real element is measured with its busiest content

- **What happened (v2026.11.04.2):** the hull-count plan said each Fleet heading keeps its hulls on one line at 1440, 1024 and 900 px
  and drops icons rather than wrapping. It was written from reading the code, not from the page. Measured in the mockup with the
  busiest heading the battle could make (Fleet 1: "analyzing", 4 hulls with "+7 more", two victim tags), one line needs about a
  1,050 px window; at 900 px even one hull doesn't fit.
- **How it was caught:** the mockup on the real page, measured at each width before building, not after (the owner was then
  shown both ways out, and picked the hulls on their own line).
- **Do this instead:** before a plan promises a layout, put the change on the real page and measure the element at each width with
  its longest content (tags, counts, long names, the "analyzing" mark), and say the numbers in the plan. When it can't hold, name
  the choices for the owner rather than picking one in the build.

## 131. "Recent" isn't "seen": decide whether a one-time effect may still play when its event happens, from who could see it then

- **What happened (v2026.11.04.1):** the Intel map's beacon (three rings spreading from your system for 1.6 s) plays on a jump,
  never later. The first version stamped every jump with its time and played the beacon when the map next drew, if the jump was
  under 5 s old. A jump made while the page was hidden (another browser tab) was 3 s old when the page came back, so the beacon
  played for a jump nobody had seen happen, the replay the plan ruled out.
- **How it was caught:** intel_map_you_check's own first run: the page hidden (`document.hidden`), a jump, the page shown again:
  one beacon more.
- **Do this instead:** record at the event whether anyone could see it (`it.me.sysAt` is the time only when Intel was in front
  and the page shown, else 0); a later draw plays only what was seen. Test it with the event during the hidden time and the
  draw after, not only with the event while hidden.

## 130. A canvas is see-through where nothing is drawn: weigh a colour read with getImageData by its alpha, or a faint glow reads as a solid colour

- **What happened (v2026.11.02.4):** intel_map_check reads each report ring's size off the map's canvas, along rays from the system's
  dot. Its first version counted a pixel as red from its red, green and blue alone and found "red" at every radius, rings and gaps
  alike: `getImageData` returns colours not multiplied by their alpha, so the edge of the rings' glow (alpha 4 of 255) reads as a
  full (191, 64, 64). The map's dark background is the box's CSS behind the canvas, not in its pixels.
- **How it was caught:** the ring checks failed for every size; one ray printed pixel by pixel showed the colour holding steady far
  past the ring while the alpha fell to 4, 0.
- **Do this instead:** multiply what you measure by alpha / 255 (or draw the canvas onto an opaque one first), and find the strongest
  point along a line rather than testing one radius: a glow spreads several pixels either side of what it surrounds.

## 129. Made-up killmails must have IDs that grow with time, as zKillboard's do: the page reads its lists newest first by ID

- **What happened (v2026.11.02.3):** system_activity_check first made its 40 kills newest first, so the newest kill had the lowest
  ID. The page sorts zKillboard's list by ID (newest first, as zKillboard numbers kills in time), so it read the oldest ten, saw
  they were older than the window and stopped: every window but 72 h showed no kills.
- **How it was caught:** the check's own first run (the page's counts for 1, 6 and 24 h were zero).
- **Do this instead:** make made-up killmails oldest first (sa_mocks.py's dossier kills already say so). When a check's data
  breaks an order the real source keeps, the page isn't wrong; fix the data, and say in the data which order it keeps.

## 128. A full-page screenshot resizes the window (so does a phone's address bar): a popup should move on resize, not close

- **What happened (v2026.11.02.2):** the scan rail's hover card first closed on `resize` (its place is worked out from its row).
  The first screenshots to check it were full-page ones, which Playwright takes by growing the viewport to the page's height: the
  card closed before the picture was taken, and the pictures looked as if pressing a row did nothing. It also showed a real problem:
  a phone fires `resize` when its address bar hides during a scroll, so an open card would have closed under the reader's thumb.
- **Do this instead:** an open popup moves with its opener on resize instead of closing. To look at one, scroll its opener into
  view and take a viewport screenshot; read its state from the DOM in the same step when a check depends on it.

## 127. Going to the same page with only a new #fragment doesn't load it again: a check that means a fresh load opens a new page

- **What happened (v2026.11.02.1):** fleet_fit_budget_check opened a share link with `pg.goto(page + '#fleet=…')` on a tab already
  showing that page. Only the fragment changed, so the browser scrolled instead of loading: the page never read the link, and the
  check waited a minute for a fleet that was never opened.
- **Do this instead:** for "someone opens this link", open a new page (or a new context) and go there; `reload()` when the same
  page must load again. fleet_kill_check already opened its share link in a fresh context.

## 126. A lint that finds a function's body at its first brace reads a default object parameter as the body: skip the parameters first

- **What happened (v2026.11.02.1):** `zkbFetch(url, o = {})` gained an options parameter for the Fleet tab's reserve.
  check_request_gates.py's `body()` took the first `{` after the name, the `{}` of the default, as the whole function, and reported
  that zkbFetch no longer queued its requests, when nothing in the queue had changed.
- **How it was caught:** the lint's own run, before any page check.
- **Do this instead:** `body()` now walks past the balanced parameter list before looking for the body's brace. When a lint fails
  on a change that didn't touch what it guards, read what the lint read before changing the code to please it.

## 125. A view that won't redraw while a control inside it has focus will also drop the change that control just made: force that redraw

- **What happened (v2026.11.01.8):** Intel's card doesn't redraw while a select inside it has focus (so an open list isn't pulled away
  from under the pointer). The new sound select kept focus after a file was chosen, so the redraw that should have shown "Your own
  file" and the file's name, or the refusal message, was skipped: the setting had changed, the page hadn't.
- **How it was caught:** alert_sound_check read the select and the lines under it after each pick.
- **Do this instead:** a change the person just made from inside the guarded view redraws with `itRender(true)` and puts the focus
  back itself; anything the cheap redraw key (`itQuickKey`) can't see (here the files, kept outside `it.set`) bumps a counter in it.

## 124. Opening an IndexedDB database by name creates it: don't assume its store exists because the version is 1, and don't open one in a check just to look

- **What happened (v2026.11.01.8):** the sound files have their own database, opened at version 1 with the store made in
  `onupgradeneeded`. The new check peeked into it with `indexedDB.open(name)` before the page had ever opened it, which created it at
  version 1 with no store; the page's own open then had nothing to upgrade, every write failed quietly, and the file looked kept
  until the next read.
- **Do this instead:** the page checks that the store exists after opening and, if not, reopens one version up to add it; a check
  looks with `indexedDB.databases()` first and closes what it opens. alert_sound_check covers a database made without its store.

## 123. A check that compares a time-ago text must give it a value that can't tick between the page drawing it and the check reading it

- **What happened (v2026.11.01.7):** kill_groups_check made a kill 30 seconds old and compared the heading's "newest 30 s ago" with
  `itAgo` called a moment later. Seconds tick, so the two could differ; it surfaced as a failure in a mutant run that had nothing to do
  with ages.
- **Do this instead:** made-up times in whole minutes (itAgo rounds to the minute past 60 s), placed well inside a rounding step
  (not at x.5 minutes, not under a minute), or read the page's text and its clock in the same evaluate. A failure in an unrelated
  part of a check is a hint of a flake: look before blaming the mutant.

## 122. A heading pinned inside a scrolling list needs its own group box, must cover the list's padding, and whatever is scrolled into view must clear it

- **What happened (v2026.11.01.6):** the Fleet tab's kill picker got fleet headings that stay at the top of the list while their
  kills scroll (`position: sticky`). Three things had to be right: each fleet (heading + kills) in its own box, so a pinned heading
  lets go when its fleet scrolls past instead of every open heading piling up at the top; `top: -2px`, because the list has 2px of
  padding and a heading pinned at `top: 0` left a strip where the kill above showed through; and the code that scrolls the pressed
  kill into view (v2026.11.01.3) had to count the heading's height, or a kill half under the heading stayed half hidden. With every
  fleet starting closed, the kill being analyzed is often hidden, so its fleet's heading (tagged "analyzing") is what gets scrolled to.
- **How it was caught:** by the new kill_groups_check measuring the heading against the list's top (2 px off) and a kill pressed
  half under the heading (its top above the heading's bottom), before delivery.
- **Do this instead:** for a pinned heading, wrap each group, pin it over the scroll box's padding, and give every "scroll into view"
  the pinned heading's height. Measure the pinned position in a check; a screenshot hides a 2 px strip. When closing a group can
  move its heading, keep the heading where it was on screen (scroll by the difference) and keep the focus through the redraws
  (LESSON #119).

## 121. A list cut to its top rows must still show what was asked for, and its "N more" must open: a selection off screen is a hidden state

- **What happened (v2026.11.01.5):** the owner opened a pilot from an Intel kill (Fleet tab → Pilot Analyzer). The Pilot Dossier
  selected the Ferox they flew on that kill and showed its fit, but drew only its 8 busiest hulls, and the Ferox was lower: no row
  for the hull on screen, and "13 more hulls with fewer" was grey text that couldn't be opened. When zKillboard's list for the pilot
  hadn't caught up with the minutes-old kill, the dossier didn't have the hull at all and quietly fell back to their busiest one.
- **How it was caught:** by the owner, from a screenshot: "if the ship the pilot flew on the killmail isn't in their top 15 or
  whatever, the user wont see that hull in their list."
- **Do this instead:** whatever the person asked for (a hull from a kill, a typed hull) is drawn first, whatever its rank, and says
  why it's there and where it ranks; a "more" line is a button that shows the rest, from what is already read. When the page already
  holds the record the list is built from (the Fleet tab's killmail), use it rather than wait for the list to catch up, and say so
  ("+ this one"). A check opens the list from each way in and asks for the asked-for row first (dossier_pin_check).

## 120. A view rebuilt on a timer costs the machine even when nothing changed: build, compare, skip; draw only what can be seen

- **What happened (v2026.11.01.4):** the owner asked what the tool costs his machine next to EVE and RIFT. The measurement (Project
  doc roadmap/performance-2026-11-01.md, harness in roadmap/perf-harness/) found Intel's 2-second tick ending in a full rebuild of
  the card plus its measuring (~42-50 ms) whether anything had changed or not, also with another tab in front, and two endless
  animations of `box-shadow` that made the page repaint every frame even with Intel off. In his Task Manager ETA used about 4x
  RIFT's CPU while visible.
- **How it was caught:** by measuring, not by reading: the per-function timers named itRender / itAfterDraw / itNearCap /
  itSysWidths, and Chrome's own counters showed ~800 layouts a minute with nothing happening.
- **Do this instead:** a timer that may draw first asks whether what it draws from changed (a cheap key), then builds and compares
  with the last drawing, and only then writes the DOM. Ages move on their own slower timer. Nothing is drawn while the view is hidden
  (another tab, `document.hidden`); it is drawn once on return. Endless animations use only opacity or transform. Measure before and
  after with the same harness in the same session (never against numbers from another machine), and keep a page check that counts
  DOM changes with nothing new (intel_redraw_check).

## 119. A redraw must carry over what the person was doing (focus, scroll) and compare with what it last drew, not with the new state

- **What happened (v2026.11.01.3):** two things the new close_buttons_check caught before delivery. (1) Esc closed Intel's
  settings and put the focus back on the gear, and a moment later the focus was on the page: the Intel card redraws as lines and
  kills arrive, and the redraw replaced the gear it had focused. (2) The Fleet tab's kill list was to scroll a newly opened kill
  into view, but only "when the kill changed". The check compared `fk.killId` before and after the redraw, and by then both
  were the new kill (fkOpen sets it before drawing), so the list never moved.
- **How it was caught:** the check pressed Esc and read the focus after a wait, and opened a kill that was scrolled out of view.
  Both passed in a first quick try by hand, where nothing redrew in between.
- **Do this instead:** anything that redraws a block on a timer keeps the focus and scroll of what it replaces (itRender keeps the
  head's control; fkRender keeps the list's scrollTop). To ask "did this change since the last draw", store what was drawn on the
  element itself (`L.dataset.kid`) and compare with that. In a check, wait past at least one redraw before reading focus or
  scroll.

## 118. A claim in a code comment is not a source: find what it rests on before repeating it to the owner

- **What happened (v2026.11.01.2):** comparing two layouts of Intel's pilot chip, Claude told the owner one of them "no longer
  matches EVE's order". The only basis was a comment an earlier session wrote in `itWhoHtml` (v.99): who's who "as EVE's intel
  tools show it". The owner asked for the reference. The project notes showed the order was the tool's own v.99 mockup, and the
  screenshot behind it was RIFT's Intel Feed (a third-party app), whose recorded layout says nothing about that order. The
  recommendation flipped once the claim was gone.
- **How it was caught:** the owner: "what is your reference for this? i wasn't aware of it".
- **Do this instead:** when a comment, a history doc or an earlier reply says something is how EVE (or pyfa, or CCP) does it,
  trace it to the primary source (the client, the SDE, pyfa's code, CCP's docs, or the owner's own words) before using it in an
  argument. If it can't be traced, say so and leave it out. Correct the comment when you find it wrong (done in `itWhoHtml`).

## 117. A button laid under other controls: click it where nothing sits on top, or the click lands on what does

- **What happened (v2026.11.01.1):** the profile is one big button (an invisible `.pf-hit` laid over the whole row) with the
  "Use in assessments" switch and "+ Add a fit" on top of it, so they stay pressable. The checks pressed the old chips with
  `pg.click('#myShipChip')`, which Playwright aims at the middle; the middle of the profile is "+ Add a fit", so the click
  was refused ("intercepts pointer events") or, by hand, did the wrong thing.
- **Do this instead:** press such a button where it is uncovered (`position={'x': 12, 'y': 14}`, the portrait's top left: Intel's mark sits on its bottom right), and test the
  controls on top on their own (the switch by its label, "+ Add a fit" by its id). When a page lays a hit area under other
  controls, say so in a comment where the checks will look. (The example is the profile before build queue 032, v2026.11.10.1, which
  replaced it with the lamp strip: that hit area and the old chips are gone. The rule stands.)

## 116. Check the checks' data is the verified version: an older pyfa checkout passed nearly every check

- **What happened (page unchanged, after v2026.10.31.7):** the work machine had two pyfa checkouts. A file search found the older
  one first (v2.69.2), and every check run in that session used it as PYFA_SRC, while the numbers are verified against v2.69.3
  (tools/pyfa_core_manifest.json). The area runs passed. The first full run failed one chain step, the Intel ship-name table: one
  ship's Chinese name exists only in the newer data. The chain's own "local PYFA_SRC is not the verified commit" line was there
  but the runner showed only the failed step.
- **Do this instead:** a fast lint now compares PYFA_SRC's git HEAD with the manifest's commit (`run_checks.py
  --check-pyfa-src`), and the runner prints the chain's ATTENTION lines. Take PYFA_SRC from the manifest's commit, never from
  the first checkout a search finds.

## 115. Time what the code promises where it makes the promise: a later step's clock flakes on a busy machine

- **What happened (v2026.10.31.1, .7; fixed page-unchanged after .7):** `intel_guard_check` checked that the live-feed reader
  starts at most 5 requests a second on average. It took the times from the page's fetch() calls. The page's gate spaces the
  *starts* 200 ms apart; fetch() runs a moment after each start, and on a busy machine (6 browser checks on 2 cores) the first
  call ran late, so the span shrank and the average came out 5.09-5.10. It failed under load and passed alone, twice.
- **Do this instead:** measure at the point that makes the promise (here the gate's own start times, by wrapping `itKillTurn`),
  and keep a looser check on what the outside sees (fetch() calls at most 6 in any one second). When a check flakes only under
  load, look for a clock read one step later than the thing it checks before raising a tolerance. Don't run more browsers than
  twice the cores (`run_checks.py --jobs` defaults to twice the cores, at most 6).

## 114. Size a mockup the way the page sizes it, and test with names as long as the real ones: short made-up names hide gaps

- **What happened (v2026.10.31.6 → .7):** layout D put Near You's analyze icon in a column right after the system column. In the
  mockup that column was as wide as the widest name on screen, so the icon sat beside the name. The page makes it as wide as the
  longest system name in EVE (Tash-Murkon Prime, the owner's 10-30 rule), so on the real page the icon floated far from short nullsec
  names. The owner caught it from a screenshot. No check did: the page checks load about 20 short made-up system names, so the column
  was only as wide as those, and the icon sat beside them.
- **Do this instead:** build a mockup's sizes with the page's own rules (measure the real longest name, use the page's widths), not a
  shortcut that only looks the same with the sample data. In the layout check, sweep a column as wide as the real longest names
  (`intel_layout_check.py` draws the busy row with a 160 px system column too) and check what should sit together actually does
  (the icon one column gap from its system, the badges and names starting under it).

## 113. Judge a layout at its worst, at the real width: every tag, badge and name at once, in a frame as wide as the window

- **What happened (v2026.10.31.6):** while the owner reworked Near You into layout D, he asked for "one system with all badges for
  gate camp, bubbles and ESS as well as kill badges for all three standings and pilots for all three standings". That one row showed
  the old layout overlapping the kill badges on the word on a phone, which no check had caught: the checks drew rows with one or two
  of those at a time. Separately, the mockup drew each list inside a 640 px frame, so the page's own rules for windows under 900 px
  applied there and every option looked a little different from how it looks in a 1180 or 1440 px window.
- **Do this instead:** add a busy row (every tag, every badge, long names of every standing) to the layout check and sweep it across
  the real widths, checking that no two pieces overlap and nothing leaves its row (`intel_layout_check.py`). Draw mockups of a page
  in a frame at least as wide as the window they stand for (media queries follow the frame), and narrow only the list inside it.

## 112. Read a short name against what the line is about, not the whole map: a gate word means one of that system's gates

- **What happened (v2026.10.31.5):** a short system name ("T5Z", "5BT") was matched against every system, the nearest to the
  reader winning. In "D-W7F0 gate camp on T5Z gate" both names sat before "gate", so the line was placed in T5ZI-S (nearer to
  the reader) "on the D-W7F0 gate": the camp moved one system and its gate turned round. "5BT gate" came out right only because
  5BTK-M happened to be the nearest 5BT system. A gate word in letters only ("MOG") wasn't read at all.
- **Do this instead:** settle where the line is first, then read the gate word among that system's own gates (its neighbours
  in the jump table), dashes ignored, one match or none. A word that matches none is left as typed, never guessed and never a
  pilot. When two whole names both stand before "gate" and are one jump apart, the first named is where they are. Test with
  lines where the nearest-to-you reading is the wrong one (`intel_gates_check.py`).
- **Also (same delivery):** a text box's `change` fires on blur, which can come from the page itself replacing the box; redrawing
  the whole card from that handler threw ("node to be removed is no longer a child"). Redraw only what the change affects.

## 111. A lookup that ignores capitals turns ordinary words into people: match what the person typed, not just the letters

- **What happened (v2026.10.31.4):** Intel looked up every word left over in a report as a pilot's name, and ESI's name lookup
  ignores capitals. EVE has characters named after almost any word, often alts in starter corporations. The owner's reports showed
  the result: "Kill: <pilot> ..." made "Kill" a pilot; "Gate Drag Bubbled Cormorrant Navy Fleet +9 Gate is hot" and "proc tackled in
  the medium ark by the <group> rats" sent "DRAG", "Navy", "HOT", "Proc", "MediuM" and "Rats" to the System Analyzer; "linked to ess
  223m" made "Linked" a pilot ("linked" should not have been resolved as a pilot name"). Each wrong pilot also raised the row's count.
- **Do this instead:** a single word typed by hand is a pilot only in the name's own capitals; words a report is made of (kill,
  linked, drag, hot, tackled, rats, navy ...) are never a pilot unless dragged in from chat ('*'); an amount ("223m") is not a name;
  a ship name one letter off is still that ship, so its words aren't left over to become people. Test with made-up characters named
  like those words (`intel_words_check.py`). Players also shorten a corporation or alliance to a word everyone knows; when a character
  has that name in the same capitals it is still read as that pilot, until Intel learns those shorthands (backlog).

## 110. Don't make people pick from a list that is still moving: freeze what they choose from, in a place that holds still

- **What happened (v2026.10.30.4 → v2026.10.31.2):** a Near You badge for several kills opened that row on Intel to list them, each
  with its own Fleet ▸. Intel redraws as reports and kills arrive, Near You re-sorts by distance and the Feed scrolls beside it. The
  owner: "this is not very intuitive or easy to read with a constantly changing list on both sides of the page"; "move the 'which
  kill to analyze' decision to the fleet tab".
- **Do this instead:** when a choice is offered from live data, take a snapshot when the person asks and show it where nothing else
  moves (here `fk.picks`, listed in the Fleet tab's header, "as they were when you opened this"); open the likeliest one at once (the
  newest) so a pick is only needed to change it. One control per action: the kill's label is the button; a second button doing the
  same was dropped (#84).

## 109. A `1fr` column beside fixed and `auto` ones can shrink to nothing: sweep every width the layout spans

- **What happened (v2026.10.31.1, the owner: "text wrapping issue ... it's pretty annoying", a window about 1290 px wide):** Near
  You's row is one grid line: the jump count (62 px), the system (as wide as the widest system name), the word (`minmax(0,1fr)`), the
  time and the kill badges (`auto`, the badges with a 118 px slot so times line up), the toggle and Assess. The word got what was
  left. With the page's real system names and the Intel card split in two (about 900-1400 px) that was nothing, and "2 neutral" stood
  one letter a line. `intel_layout_check.py` measured the layout at 1440 px and 390 px only, with a made-up table whose widest name is
  far shorter than the real one's.
- **Do this instead:** a column that takes what's left needs a floor, or the layout needs a second shape for when there's no room.
  Decide by measuring the real content in the real container, not by a window width (here `itNearFit`: the word kept on one line;
  wider than its column, the row stacks; an example from before layout D, v2026.10.31.6, which gave the word its own line and made
  `itNearFit` a no-op: the rule stands). Check every width the layout spans, with content as wide as the real data can be (here
  905-1700 px with a 160 px system column), not two widths and a short test table.

- **The same for a column's content (v2026.10.31.3):** a mockup of the Pilot Dossier's kills widened the gang column until "21
  pilots ›" fitted; the owner: "some killmails could have hundreds of pilots on the kill" ("1,248 pilots ›" is 119 px). Size a
  column for the largest value the data can hold, not the sample's; here the count alone under "Fleet size".

## 108. Don't compute a precise answer from guesses stacked on guesses: show the facts it would be built from

- **What happened (v2026.10.30.4 → v2026.10.31.1):** the Fleet tab's Against This Fleet worked out how long the victim, then your
  ship, would last against the fleet on a kill, and how long you'd need for each of them. Every pilot's fit was a guess (their latest
  loss in that hull, or their alliance's common fit), and the whole fleet was put at one range. The owner, testing it: "it's not as
  intuitive as i'd like"; "each ship in that fleet is going to be trying to be at their optimal range so i just dont know how
  realistic this is"; "given the fluidity of ranges in fleet battles, we probably should not be giving a time to kill numbers." The
  numbers were exactly what the engine gives for those inputs (#78), and the inputs were the problem.
- **Do this instead:** before building a number, count the guesses under it (here: the fit, the range, each ship's movement, all
  times every ship). When the answer depends on choices the players make in the fight, show what each guess rests on instead (here
  each fit's DPS, damage mix, weapon range and what its tackle reaches) and leave the conclusion to the reader. A one-on-one with a
  fit read from its own killmail is different: there the Matchup keeps its numbers.

## 107. One meaning drawn twice drifts: draw it once and use it everywhere

- **What happened (v2026.10.30.4, the owner: "i really want to see the standings icons ... implemented with this delivery. right now,
  hostile and friendly look ok but neutral is just wrong"):** standing had two drawings. The System Analyzer's `SIDE_MARK` (v.81: a red
  square with −, a blue one with +, an empty circle for neutral) and Intel's EVE-style icons (v.100: a star for your corporation and
  alliance, +, =, −). Each was right where it was made; side by side on the new Fleet tab they disagreed, and neutral read as "nothing".
- **Do this instead:** when a second place needs a meaning the page already draws, call the first drawing (here `standIcon` /
  `standMark`), don't draw it again. When two drawings exist, merge them into one before adding a third use, and keep the classes the
  checks read (`sa-mark h / n / f`). Same family as #42 (a card's name typed in many places).
- **And check what the shared drawing carries:** Intel's icon carried a `<title>` (its only label, beside a pilot's name). Put beside
  the word "Hostile" in the System Analyzer, that title became text: the key read "HostileHostile 54" (`system_analyzer_check.py`,
  unchanged, caught it). A drawing reused where its meaning is already written goes in as decoration (`standIcon(k, true)`,
  `SIDE_MARK_BY_WORD`: no title, `aria-hidden`).

## 106. A rate guard must stop at the first refusal, stay stopped, and count what it granted

- **What happened (v2026.10.30.3, the owner: "what happens if someone opens multiple browser tabs ... and turn intel on"; then a
  screenshot of zKillboard's developer: R2Z2's limit cut to 15 a second, an automatic 1-hour ban, and the limit cut further if
  abuse continues):** the live-feed reader paced itself (10 a second) but had no idea what to do once refused. A read-back queued
  28 requests at once; when one failed, the other 27 still went out. After an error it tried again in 30 s, 1, 2, 4 and 5 minutes,
  all inside an hour-long ban. Nothing coordinated two copies of the page. The first tripwire written for the fix counted when the
  code after the gate ran, not when the gate let a request through: on a busy page two turns ran close together, it counted 6 in
  a second and stopped a healthy reader within seconds. `intel_kills_check.py`, run unchanged, caught it.
- **Do this instead:** send every request to a rate-limited service through one function that (1) waits its turn, (2) checks a stop
  that is kept where every copy of the page sees it (here localStorage), (3) counts the start the gate granted and stops itself
  before the service has to, and (4) on the first "too many" answer stops everything and drops what is queued, for a long
  stop of our own (the page: an hour, `IT_R2_STOP_MS`). A block has no fixed length (zKillboard, 2026-12-14), so never tell users when it
  ends. The service also says to honor `Retry-After` when it sends one; the page doesn't read it yet (logged in open-items).
  Treat an answer you can't read in the middle of a burst as a reason to stop the burst. Keep the pace well under the published
  limit (here a third), from one constant. Test all of it against a stand-in that answers 429 on cue; never provoke the real one.

- **The same for zKillboard's API (v2026.10.31.2):** its pause after a failure (`zkbUnavailableUntil`) lived in memory, so a reload,
  the thing the error's "try again in a few minutes" invited, started asking again at once. The pause is now kept in localStorage
  (`dscanZkbPause`), the text says reloading won't help, and every Retry for a zKillboard failure is `zkbRetryHtml`: disabled with
  a countdown until the pause and the budget allow a request (the owner: "we need a refresh / retry icon ... even if we need to
  add a timer").
- **See also #189:** a lookup marked `o.alone` (an extra the page can do without) fails alone: an unreadable answer, a timeout or a 5xx
  doesn't start the page-wide pause (a refusal still does).

## 105. A reader that decides a word's kind before its lookups can't use what they say: decide after

- **What happened (v2026.10.30.2, the owner's screenshot):** an intel line was three pilots and a system, and the first pilot's
  name is also a real system's. The reader found systems first and took any Title Case word that matched one; a word taken as a
  system was never looked up as a pilot, so the row was headed by a system 26 jumps away and the real one (13) became a second
  chip. The owner added that some players name their pilots this way on purpose, to slip past intel tools; the same trick works
  on every word list the reader keeps (a pilot named "Clear" would mark a system clear). The lookup that would have told the
  two apart ran after the decision.
- **Do this instead:** when a word could be two things, keep both readings until the lookups are back, then decide with
  everything known (here `itForce` then `itPlace`, after `itResolve`: what the words around it say, the ring, whether it's a
  pilot's name, then distance). Bias the tie-break toward the reading that warns; never toward the one that hides. In a check,
  make the mock answer for the ambiguous word (here made-up pilots named "Jita" and "Clear"), so a reader that decides early fails.

## 104. escapeHtml() doesn't escape quotes: a value in an attribute needs `&quot;`

> **Superseded by #144** (v2026.11.07.2): escapeHtml now escapes `"` and `'` itself; the `.replace(/"/g, '&quot;')` workarounds are gone.

- **What happened (v2026.10.30.1):** Near You's 3-line cap keeps each row's pilots and ships in a `data-it-cap` attribute as JSON,
  written with `escapeHtml(JSON.stringify(...))`. `escapeHtml` (a text node's innerHTML) escapes `&`, `<` and `>`, not `"`, so the
  first quote in the JSON ended the attribute: the page read `{` and the cap silently did nothing. The screenshots looked right
  because no test row had enough names to need the cap; the new layout check's 300-pilot gang caught it.
- **Do this instead:** for an attribute, escape the quotes too (`.replace(/"/g, '&quot;')`), or set it from script
  (`el.dataset.x = ...`). Test the case a feature exists for (here: more names than fit), not only the everyday one.

## 103. A mockup shows the look, not the room: measure the real container before building to its numbers

- **What happened (v2026.10.30.1):** the Near You and Feed layout was settled in a mockup 760 px wide. On the page at 1440 px,
  Near You's column is about 580 px, so the pilot and ship list (the column left after the jump count, the system name, the time,
  the badges, the toggle and Assess) was barely 100 px and wrapped into a tower. On a phone the Feed's header (jumps, system,
  time, label, toggle on one line) left the system name about 40 px and cut it to "Y…". Both were found by screenshots of the
  real page with made-up data, then fixed: the names run under the time and badges, and on a phone the time and label move to a
  second line and the lines below run the full width.
- **Do this instead:** before building a mockup's layout, read the real container's width at each breakpoint (the page's own
  columns, not the viewport) and check the mockup's fixed columns against it. Mock up at that width, and screenshot the built page
  at desktop and phone widths before handing it over.

## 102. When a client that works reads the same source, find what differs before tuning your workaround again

- **What happened (v2026.10.29.4-29.8):** Intel's kills went missing for a day. Three deliveries tuned a read-ahead past
  "missing" numbers (LESSON #98, #99), and each failed live, while RIFT read the same feed without trouble. The numbers were
  never missing: Cloudflare, in front of R2Z2, kept a separate copy per website (per `Origin`). Our site got a day-old
  `sequence.json` and, for about an hour, a remembered 404 for any number it asked for before it was published. Reading ahead
  of a live feed created exactly those 404s, so each fix made it worse. A controlled test settled it: one number asked for
  early from our site stayed unreadable there after publication, while the next one, not asked early, read fine. zKillboard's
  developer then fixed it at Cloudflare. The first attempt removed the `Origin`, which also dropped the permission header (CORS)
  every browser needs, so every web page went blind while curl and desktop apps still read fine.
- **Do this instead:** when another client reads the same source correctly, list what differs between its requests and
  yours (headers such as `Origin`, cookies, timing, path) and test the source with only that one thing changed, before
  adding more logic. A "missing" answer can be a cache's memory, and asking too early can create it. Read a feed the way its
  docs and a working client do. Test a header change at the source from a browser on your own site: curl skips CORS. Give
  "the browser may read nothing" its own error code (INTEL-06), so it can't pass for a quiet night.

## 101. A component's border shorthand quietly cancels the site's focus rule: measure each state, then write the rule down and check it

- **What happened (v2026.10.29.7, the owner: "would you mind taking a look at how text input boxes are being treated
  differently as well (differing border colors)"):** reading the CSS suggested one text-field style. Measuring the computed
  style of every field at rest and focused, in the page, found three: the main fields turned amber-dim on focus, the Intel
  search showed the browser's own ring, and Intel's selects showed no focus at all. Their rules (`.it-fbar select`,
  `.it-box select`) set `border:` as a shorthand, and being as specific as the global `select:focus` and later in the
  file, they reset its border colour. The tags, switches and sliders had drifted the same way (two copies of one switch,
  four corner radii, the browser's own slider).
- **Do this instead:** inventory a control by its computed style in every state (rest, hover, focus, disabled), not by
  reading the CSS. Write the state rules once, after the component rules, and name the components' own selectors in
  them. Once the owner settles a look, write it down (CLAUDE.md "UI rules") and check it both ways: statically
  (`tools/check_ui_rules.py`, in the chain) and in the real page (`tools/page_checks/ui_rules_check.py`). A value only
  code sets (a slider's fill, `--p`) needs a hook wherever the value changes: input events, new elements (a
  MutationObserver), and code that sets `.value` itself.

## 100. A warning that fires on a routine event teaches people to ignore it: check the thing itself, out of their sight

- **What happened (v2026.10.29.5, the owner: "Eve deploys patches very often. is there a way to automate the update so the
  user never has to see it?"):** since v.96 the Intel card showed an amber "EVE is on build N; the jump table was checked on
  M: a gate EVE added since may be missing" after every EVE patch, because it compared build numbers. Patches seldom touch
  stargates; checked that day, the new build's 13,978 gates made exactly the page's 6,989 connections.
- **Do this instead:** compare what matters (here the gate connections), not a proxy that changes for other reasons (the
  build). When the check needs data the page can't cheaply get, run it on a schedule where the data is (a GitHub Action
  reading CCP's published static data twice a day) and hand the owner a pull request only when something really changed.
  Test the automation on made-up copies of the real file layout when the real source can't be reached from where you work.

## 99. A look-ahead at fixed spots can miss every time: to cross a gap of unknown shape, read through it

> **Superseded by #102.** Reading through gaps was a workaround for a cache problem at zKillboard's CDN, fixed there on 2026-10-29.

- **What happened (v2026.10.29.5, the owner, the same afternoon: "it looks like that last kill feed fix didn't work"):**
  v.29.4, after a minute with no kill, looked at fixed numbers ahead (4-8, 12, 16, 24, 32, 48, 64, 128 ...). From 12:30 UTC
  zKillboard's numbers were patchy: 19 missing after where the page was, then missing ones between kills, and every fixed
  spot happened to be a missing one. The page sat 24 minutes with "no kill read". The cause came from the page's own state,
  which the owner read in his browser's console with a one-line snippet (seq, head, busy, reqs, holes, waits), plus the
  numbers probed by hand: no guessing.
- **Do this instead:** past a gap of unknown size and pattern, read every number in turn until a run of misses long enough
  to mean "the end" (here 32), then probe further with windows (8 in a row), not single spots. Back off when nothing is
  found anywhere, so a quiet source isn't hammered. Test with the pattern that broke it, including a check that the old
  build fails. When a user says a fix didn't work, ask for the program's own state first (a console line is enough).
- **And again (v2026.10.29.6), the same day:** v.29.5 read through 32; the owner's feed then had 40 missing in a row, and v.29.5's
  first window further on fell inside the gap. It had also backed off to a look every 4 minutes. Sizes taken from the gaps
  seen so far were outgrown within hours. Size limits from measurements of the live source over a longer stretch (here about
  4 in 10 numbers missing, runs up to 40), leave a wide margin (128), and keep the back-off short enough that a missed kill
  is still news (1 minute).

## 98. A reader that waits for data must notice when it has waited too long; and a hard bug may need a recording, not a probe

> **Superseded by #102.** The "missing" numbers were Cloudflare remembering early 404s; reading further ahead made it worse. Keep the first point (notice when you have waited too long), not the fix.

- **What happened (v2026.10.29.4, the owner: "i still have not seen a single killmail show up in the feed"):** v.103 read
  zKillboard's live kills by number and treated a missing number as a hole only when one of the next 3 answered. On
  2026-10-29 at 10:05 UTC four numbers in a row (100274284-287) were missing for good, with kills after them. The page read
  "nothing new yet", waited 6 s and asked the same four again, for 40 minutes, with no note. Its "far behind" check only
  ran after a kill was read, so it never ran. Gaps of 2 had been seen before, so v.103 fixed the gap it had seen, not the
  next one. Probes from a fresh start couldn't show it: a restart finds the newest kill again and works until the next gap.
- **How it was found:** the owner asked for a test over time. The page's own reader ran unchanged in the browser pane for
  40 minutes, slowed to at most 3 requests a second, logging every request and every kill and why it was kept or dropped.
  A kill he saw in RIFT was then missing from the log, and the log showed the reader asking the same 4 numbers since 10:05.
- **Do this instead:**
  - Don't size a look-ahead from the gaps you've seen. Give the reader a time limit instead: no kill read for a minute,
    look much further ahead (4 to 2048 past), and read forward from there.
  - Show the reader's health where the user looks: "last kill read N s ago", amber after 5 minutes. A stuck reader must
    not look like a quiet night.
  - Any recovery path must run whether or not data arrived; one that only runs after a success never runs when stuck.
  - When a bug comes and goes, record the real thing over time (paced well under the service's limit) rather than
    probing once from a fresh start.

## 97. A limit the user can't see reads as a bug: name it where they set things

- **What happened (v2026.10.29.3, the owner: "the kills in this RIFT feed are not showing up in the tool's Feed. Should it
  have?"):** since v.99 the page kept kills only within the alert range (or the Feed's Distance if wider), while chat reports
  showed at any distance. The rule was in the code and the info panel, but not where the alert range is set, so a kill 9
  jumps away was missing from a Feed that showed reports about the same system. The owner: "i didn't understand that kills
  were limited only to the Alert range."
- **Do this instead:** when a setting also narrows what is collected, give that limit its own control, named for what it
  does, beside the related settings. Here the gear has "Feed: kills within N jumps" next to "Alert: within N jumps". Before
  answering "should it have shown?", check the input against every rule that drops data; here that was the jump count from
  the page's own table. Don't stop at the rule you remember.

## 96. A scroll area inside the page must not trap the wheel; test scrolling with the mouse over it

- **What happened (v2026.10.29.2, users: "you can't scroll the page if your mouse is over any part of that card"):**
  v2026.10.14.15 made the Fit column sticky and, so a tall card could still be read, gave it `max-height: 100vh`,
  `overflow-y: auto` and `overscroll-behavior: contain`. A Fit card taller than the window then had its own scroll area:
  the wheel over it scrolled the card to its end and stopped (contain: no hand-off to the page). `layout_check.py`
  tested the column staying put through a state change, at a window tall enough for the test fit, and never turned the
  wheel over the card.
- **Do this instead:** avoid a scroll area inside the page unless it is a list meant to scroll on its own (a popup list).
  Pin a column only while it fits the window (here `.fl-pin`, set from its height by a ResizeObserver and on resize),
  and let a taller one scroll with the page. Test with the mouse wheel over the element at a short window and a tall
  one, and check that the page moved.

## 95. Put a control where people look for it, and don't let a number say something it doesn't

- **What happened (v2026.10.29.1, the owner, from other users):** v.97 moved Intel's on/off switch from the Intel card to the
  page header, so one switch worked from every tab. Other users opened the Intel tab and "didn't see how to turn intel
  on". Separately, every version from 2026-10-14 on was `v2026.10.14.N`: users took the date for the build's date and
  thought they had an old build.
- **Do this instead:** a control belongs where someone looks when they want it, which is usually where the thing it
  controls is shown. Show a status from anywhere if that helps (here, the "N near" pill), but don't move the control
  there. Anything shaped like a date is read as a date, so a version number carries the delivery's real date or none.

## 94. Guard a whole class of failure with a check on the code, not only a test of today's case

- **What happened (v2026.10.14.104, the owner: "if the tool were widely used and we deployed code that got the user's IP
  banned for any period of time, this would be bad"):** v.103 fixed the burst in the live kill feed, and its test
  covers that feed. A new request added anywhere else (another tab, a new lookup) could still bypass the pacing, and no
  test would notice, because each test only drives the code paths that exist when it is written.
- **Do this instead:** when a mistake would hurt the user beyond the page (an address blocked, data sent where it
  shouldn't go), add a check over the whole code that makes every new instance a decision. Here
  `tools/check_request_gates.py` lists every `fetch()` with the host it reaches and fails on an unlisted one, on a
  zKillboard request outside its two gates, and on timers staggered next to one; `request_gates_check.py` tests both
  gates with a hidden tab's bunched timers. Then break the gates on purpose (a new fetch, a bypass, a shorter spacing)
  and see the check fail.

## 93. A hidden tab's timers fire late and together: pace a rate-limited service by the clock, in a worker

> **Partly superseded by #102, #140 and #202.** The feed's "missing numbers" were a cache, not holes: don't skip a number on a guess. Past
> `sequence.json`'s number only a 404 reads past one, and only once a later one is known to be published (`sequence.json` past it, or the one
> look `IT_KILL_PEEK` ahead after a minute on it); a failed read never does. Below it every number is published: a 404 there is a gap, and a
> read that still fails after one retry while the feed reads is read past too (`kf.skipped`, #140); that read-past is the page's
> own choice (019), not zKillboard's rule. The pacing advice stands.

- **What happened (v2026.10.14.103, the owner: "the intel feed is still not showing any kills"):** v.100 read back
  zKillboard's live feed in batches, starting 28 requests with timers 80 ms apart. In a hidden tab (the owner plays with
  the page behind the game) the browser runs timers late and together, so the 28 went out at once. zKillboard blocks an
  address that asks more than 15 times a second, for an hour, and then every file fails. Its feed also has numbers
  missing between kills: v.100 waited on a missing one for ever, and finding the newest could stop at one (an hour
  behind). The test double had neither: no holes, and timers that ran on time. Probing the live feed from the owner's
  browser to find this got his address blocked too, by the same burst.
- **Do this instead:** send requests to a rate-limited service through one gate that starts them one at a time, spaced
  by the clock (`Date.now()`), and time the waits in a worker, whose timers a hidden tab doesn't slow or bunch. Test with
  the page's timers made to fire every 2 s together, and count the requests in every second. Model the service's
  irregular data in the double (here, missing numbers) and never let one missing item stop a reader for good: look
  ahead, skip it, and ask again later. When probing a live service from the owner's machine, pace the probes too; they
  count against his address.

## 92. Before fixing what a screenshot shows, read the line that produced it

- **What happened (v2026.10.14.102, the owner's bug report: a screenshot of the Feed):** two rows had no system, and a
  report showed a pilot with a "Probe" ship chip. From the picture alone, "Probe" looked like the scanning-probes word
  read as the Probe frigate, and a fix was being planned for it. The intel line itself, read in the owner's log for its
  shape only, was `<system> <pilot> probe`, then `<system> clr` three seconds later: a pilot passing through in a Probe,
  read correctly. The rows with no system were `78 status?` and its bare answer `clr`.
- **Do this instead:** a screenshot shows the page's output, not its input. Find the input (the log line, the paste,
  the killmail) and decide from it what the page should have shown before changing the parser; a fix built on a
  guess about the input can break a reading that was right. Read real logs for their shape only and never save them.

## 91. Before handing over a history rewrite, run its replacement list on the cleaned tree first

- **What happened (v2026.10.14.101, after the owner rewrote the git history):** the replacement list for
  `git-filter-repo --replace-text` held every original D-Scan ship name from the two real pastes, mapped to its
  scrambled form. Some were short and generic: a cut-off hull name (its last word cut to one letter) got a new last letter. Literal rules match
  anywhere, with no word boundary, so the rewrite also turned `Prophecy Navy Issue` into `Prophecy Wavy Issue` in
  `index.html` (the Intel ship-name table and a comment) and in `regression_suite/dscan_parse_tests.mjs`, in every commit
  including the newest, and GitHub Pages served it. Found by comparing the owner's fresh clone with the delivered
  files after he finished; fixed by restoring the two files and dropping the rule.
- **Do this instead:** before giving anyone a replacement list, apply it the way git-filter-repo does (literals in
  order, then regexes, no word boundaries) to the already-cleaned files. The cleaned tree holds no personal data, so
  every match there is damage: drop or lengthen that rule until the run changes nothing. List only strings that are
  personal (names, paths, handles), not every string that once sat next to them. After the rewrite, compare a fresh
  clone with the delivered files (ignoring line endings) before calling it done.

## 90. A public repository keeps everything you save in it: check every saved file for personal data, pictures included

- **What happened (v2026.10.14.100, the owner: "that comment with my personal file location makes it pretty clear that
  we need to make that our first priority"):** the public repository held a comment with the owner's Windows user path,
  his first name about 1,600 times (quotes in comments, docs and test notes), his character names in test-fit IDs and
  labels, his alliance named from a screenshot, other players named from killmails and from his screenshots, and two
  real D-Scan pastes (186 custom ship names, many with pilot names: raw intel). Each was saved for a good reason (a
  quote of a decision, a fixture label, a real paste to test the parser), and nothing checked what was saved. The
  repository is served on GitHub Pages and the git history keeps every old version.
- **Do this instead:** before saving anything to the repository, ask whether it names or points at a person. Refer to
  the owner as "the owner"; label fixtures by hull and killmail ID, not by pilot; make test data up; read real logs,
  pastes and screenshots for their format only and never save them. A screenshot never goes in; a mockup shows the real
  page with made-up data, and each embedded picture is looked at before it is listed in
  `tools/pii_reviewed_images.json`. `tools/check_pii.py` refuses home paths with a user name, e-mail addresses, keys and
  tokens, image files outside the icon folders, unreviewed embedded pictures, and the personal names kept in the
  git-ignored `tools/pii_terms.local.txt` (a list of names must not itself be public). It runs in the chain and as the
  git pre-commit hook (`git config core.hooksPath tools/git-hooks`). Cleaning the files is not enough: the old
  versions stay in the git history until it is rewritten (git-filter-repo) and force-pushed. When replacing a list of
  names in bulk, replace only the full, distinctive strings: replacing every word of a pasted ship name rewrote
  `cargo` and `tackle` in the code before the diff was read.

## 89. Check a live service's edges from where the page runs before writing its test double

> **Out of date in part (2026-10-29):** the two edges below changed at zKillboard that day: a 404 now carries the CORS header and reads
> as a 404, and `sequence.json` is no longer hours behind (the cache #102 found). A failed read is still a failed read, and the advice (probe the edges from the page's own
> origin before writing the double) stands.

- **What happened (v2026.10.14.99, the owner: "are we actually capturing kills right now?"):** v.99 followed zKillboard's live
  feed (R2Z2) as its docs describe: read `sequence.json`, then each numbered file until a 404. Read from the GitHub Pages
  address on 2026-10-28, the real feed did two things the docs don't say: `sequence.json` was three hours stale (kills
  were already 3,000+ numbers past it), and a file not there yet answers 404 without the CORS header, so the browser
  reports a network error and the page never sees the 404. v.99 started three hours back, took ~10 minutes to reach
  live, then took every "nothing new yet" for the feed being down (INTEL-05, waits of up to 5 minutes). The check's
  mock answered `sequence.json` with the true newest number, and its header-less 404 reached the page as a plain 404:
  Playwright's `route.fulfill()` skips the browser's CORS check, so the double could never show the real failure (a
  mutant that treats a network error as "down" passed until the double aborted the request instead). The v.99 test of
  R2Z2 from the live origin had only read files that existed.
- **Do this instead:** before writing a double for a live service, probe its edges from the page's real origin: the
  missing item, the end of the list, an index or pointer it publishes, the headers on an error. Build the double from
  what came back (here: a stale `sequence.json`, a header-less 404). Know what the double itself skips: a fulfilled
  route is never CORS-checked, so a response the browser would block must be an aborted request in the double. In the
  happy path, check that the error note is absent; a check that only bounds a delay passes when the page is failing
  slowly. Then run a mutant that breaks the handling and see the check fail.

## 88. In free text, a word that is also a character's name is not a pilot until the domain says so

- **What happened (v2026.10.14.98, the owner's live use):** an intel line "<system> inside ess loki and curse <pilot> (Curse)
  <pilot> (Loki)" showed "Inside" and "ESS" as pilots. Every word the parser couldn't place went to ESI's name lookup,
  and EVE has real characters named "Inside" and "ESS". The made-up check lines never used such words, so nothing
  failed. The same line also counted Loki and Curse twice (named on their own and again in brackets).
- **Do this instead:** before a lookup that matches anything with a name, take out the domain's own vocabulary (places
  in a system: ESS, gate, station, structure names; intel shorthand; plain English filler). In a check, make the mock
  answer for those words (here "Inside" and "ESS" are mock characters), so a word list that misses one fails.

## 87. Read a mockup's numbers, not only its layout

- **What happened (v2026.10.14.98 mockup):** the Intel delivery 2 mockup was drawn from the real v.97 page with made-up
  lines. Its Near You row for 8WA-Z6 said "1 neutral, Vesna Dossier · Vedmak" one line after "5 hostile": Near You kept
  only a system's latest report, so a short follow-up line erased everyone reported a minute earlier. Nobody had
  noticed in v.96/v.97; the mockup's numbers showed it, and it became a question for the owner ("Everyone until clear").
- **Do this instead:** when a mockup runs on the real page, read every number and name in its frames as output to
  check, as a page check would. A frame that looks wrong is a finding, even when the frame is about something else.

## 86. A partial redraw must cover everything that can change while it is the only redraw

- **What happened (v2026.10.14.99):** so a focused search box keeps its caret, Intel redraws only its two lists while the
  Feed's filter bar has the focus. The notes above them (zKillboard not answering, INTEL-05) were left out of that
  path, so with focus in the bar the error never showed. `intel_kills_check.py` failed R2Z2 right after using the
  filters and caught it.
- **Do this instead:** when a full redraw gets a lighter path, list what the full one draws that can change on its own
  (lists, notes, badges, status) and give each a box the light path refreshes. Test the light path by leaving focus
  where it applies before the change.

## 85. A list kept in arrival order isn't in time order

- **What happened (v2026.10.14.98):** to keep Intel's Feed to the last 15 minutes, the first try dropped lines from the
  end of the list while the last one was too old. The list is in the order lines were read, not by their time (several
  channel logs, a log read from the start when Intel is turned on), so an old line in the middle stayed for good.
  `intel_assess_check.py` aged a line in the middle and caught it.
- **Do this instead:** to drop by time, filter by time; don't assume a list's order unless the code sorts it. In a
  check, age an entry that isn't at either end.

## 84. One state, one control: a second place may show the state, not switch it

> **Placement superseded by #95** (v2026.10.29.1): the switch went back to the Intel card, where people look for it; the header kept only
> the "N near" pill, which showed the state (since build queue 032 the profile's Intel lamp, whose tab also has a Turn Intel on button: a
> second way in from another place, not a twin beside the switch). "One state, one control" stands; "v.97 kept the Intel slider" below is history.

- **What happened (v2026.10.14.96):** Intel got an "Intel" slider beside Standings (on every tab) and a "Watching" slider
  on the Intel card, wired as one switch. On the Intel tab both showed at once under two names, and the owner asked why there
  were two. The mockup had them both; nobody asked what each one was for that the other wasn't.
- **Do this instead:** when a mockup puts a control somewhere global, check every page it's already visible on before
  adding a local copy; one state gets one control (a second place may show the state, not switch it). v.97 kept the
  Intel slider and removed the card's.
- **Same delivery:** the "N near" pill sat inside the slider's `<label>`, and a press anywhere in a label presses its
  control: the owner turned Intel off thinking the pill was a button. Anything inside a switch's label is part of the switch;
  a badge that looks pressable gets its own element and its own action (here: open the Intel tab).

## 83. A test double must replace the real thing, not fill in when it is missing

- **What happened (v2026.10.14.96):** `intel_check.py` stubbed the File System Access API with
  `if(!window.__noFsApi) window.showDirectoryPicker = ...`, meaning "leave it out to test INTEL-01". But Chromium has its
  own `showDirectoryPicker`; leaving the stub out left the real one, so the "no API" case never happened and the check
  timed out waiting for an error the page was right not to show.
- **Do this instead:** when a check stands in for a browser API, assign it in every case (`= stub` or `= undefined`),
  never only when absent; and confirm the case the check means to test is the one that ran (here: `it.supported`).

## 82. A lint's pattern can run for minutes on a long data string

- **What happened (v2026.10.14.96):** `check_card_names.py` hung once the page carried `INTEL_JUMPS`, a 50 KB base64
  string. Its "<Name> card" pattern, `((?:[A-Z][\w&/]*\s?)+?) card`, backtracks without end on capital letters and `/`
  with no spaces, which is what base64 is. The lint was fine for prose and never meant to read data.
- **Do this instead:** generated data in the page is not text a person reads; lints that scan the page's strings skip
  long strings with no whitespace (`len > 400`, no `\s`). When a lint suddenly takes minutes, look for a new long
  string before suspecting the machine.
- **Again (build queue 037, 2026-11-11):** a 256-character base64 string (`GAME_DATA_PENDING`) hung the same lint under that
  cutoff. A length cutoff isn't enough: run a backtracking pattern only where a cheap test says it can match (`check_card_names.py`
  now runs it only on text holding " card"), or remove the nested repeat.

## 81. Mock data must keep the real data's rules, or a check tests a case that can't happen

- **What happened (v2026.10.14.94):** `fleet_kill_check.py` opened a fleet member (Rando, flying a Loki on the mocked
  kill) in the Pilot Analyzer and expected his dossier on the Loki. It came up empty: the mock gave him no kills at all,
  although he is an attacker on that very kill, and on zKillboard every attacker's kill list includes it. The page was
  right; the mock broke a rule the real data always keeps.
- **Do this instead:** when a mock adds a killmail, give it to everyone it involves (each attacker's kills, the victim's
  losses), or say in the mock why not. Before calling a failure a page bug, ask whether the mock could exist for real.

## 80. A check that still passes after a change may never reach the change

- **What happened (v2026.10.14.92):** the System Analyzer's pilot rows started picking the possible ship for a gang
  size. `pilot_rows_check.py`, `system_analyzer_check.py` and `vs_check.py` all passed at once, unchanged. Not because
  the new pick agreed with them: their mock pilots' kills each have one attacker (solo), and Auto put those pilots in a
  small gang (3 of their alliance in Local), so every row fell through to the old rule. The new path ran in none of them.
- **Do this instead:** when old checks pass untouched after a behaviour change, find out which branch their data takes
  before counting them as evidence; write a check whose data reaches the new path (here `sa_size_check.py`, from the
  dossier mock with kills in every size), and note in the old check which path it now covers. Same family as #77.

## 79. Removing an element removes everything it did, not only what it showed

- **What happened (v2026.10.14.90):** the Pilot Dossier's rows replaced the Pilot Analyzer's hull dropdown. The dropdown
  had also named the hull on the pilot line, with its class, *before* the fit was built. The replacement label was first
  written after `renderFitTabs`, so when the fit failed (ESI couldn't return the Loki's group: ESI-03) the pilot line stayed
  empty, and `renderFitTabs` overwrote the classed label with a class-less one besides. `ship_class_check.py`'s
  "no group from ESI" case caught it (a timeout, not a FAIL: it waited for the label).
- **Do this instead:** before removing an element, list its side effects (labels, focus, state other code reads) and
  where each will live now; put a label for "what was asked" before the step that can fail, and check the failure path,
  not only the happy one. Mutation `m6` (the label back after the fit) is caught by that case.
- **Again (v2026.10.14.91), the other direction: a new path into an old renderer.** The dossier's "no loss of theirs"
  fallback handed `buildLossFits` only `{km}`; the fit tabs also read `killmail_id` and `hash` (the loss row's "view on
  zKillboard" link, the share link), so the tab linked to `zkillboard.com/kill/undefined/`. The owner found it in use;
  `dossier_check.py` had checked the note, the DPS and the tab count, not the links. When a new path feeds an existing
  renderer, grep every field the renderer reads off its input and check each one on the new path.

## 78. A number can be exactly right and still mislead: check the assumption, not only the arithmetic

- **What happened (v2026.10.14.85, hidden in v.88):** "Against Your Ship" added up, for every pilot in Local, a guessed
  hull (from killmail history) with a guessed fit (from losses) into one verdict. `vs_check.py` proved every per-ship
  number matched the Matchup; the owner found it "inaccurate and even misleading" in use: "a lot of pilots simply fly a wide
  variety of hulls and/or do not get killed very often". The guesses compounded.
- **Do this instead:** before turning estimates into a verdict, ask how wrong each input can be and what one wrong input
  does to the answer; show how much of the answer rests on what's known (a ship on D-Scan) versus guessed, and don't give
  a verdict when that share is low. Checks of the arithmetic don't cover this; say so in the mockup.
- **Again (v2026.10.14.89):** the fleet view (v.83) read Local as a fleet: everyone in Local counted, the largest groups'
  hulls and fits added up. The owner, from a high-sec trade hub with 1499 in Local: "most of those pilots are docked up and
  likely not even flying a combat ship of any kind." Local says who is in the system, not who is undocked, in a ship, or
  in the fight; the summary covered 78 of 1468 pilots and still read as "their fleet". Switched off. Ask what the source
  really proves (here: presence, nothing more) before building a picture on it.

## 77. A failure case leaves state behind: the next case in the same page inherits it

- **What happened (v2026.10.14.87):** `affiliation_check.py` made zKillboard's stats answer 500 for one pilot, then
  gave a second pilot a wrong answer (`[]`) to see ZKB-05. The second case showed ZKB-01 instead: after the 500 the
  page's zKillboard queue waits before asking again (the D4 back-off), so the second request never went out. The page
  was right; the check's order was wrong. Worse, a later "zKillboard's stats aren't asked" check in the same page passed
  vacuously: the queue answered from its back-off without a request, so a mutant that did ask survived until that case got
  a page of its own.
- **Do this instead:** run each failure case in its own browser context, or put the ones that leave state behind
  (back-off, budget, caches) last, and say why in the check. Same family as #74 (a shared request log).

## 76. Before modelling an effect, find pyfa's handler for it: it may already say how

- **What happened (v2026.10.14.85):** "Against Your Ship" adds their neutralizers to your capacitor simulation. The
  first draft counted a neut only inside its optimal, at full strength: a rule made up for the card. pyfa already does this: its
  projected Energy Neutralizer / Nosferatu effects (Effect6187 / 6197) call `Fit.addDrain`, which feeds the capacitor
  simulation an incoming drain of amount × `calculateRangeFactor(optimal, falloff, distance)` (× the target's Energy
  Warfare Resistance and, for capital neuts, × min(1, signature / signature resolution)), cycle = duration, staggered.
  At 30 km the mock's Curse neut sits in its falloff: the made-up rule would have counted it at full strength.
- **Do this instead:** grep pyfa's `eos/effects.py` and `eos/saveddata/fit.py` for the attribute before writing a rule;
  port what's there (the engine already has `pyfaCalculateRangeFactor`), and put only what isn't ported in
  DEVIATIONS.md. The check writes the pyfa rule again on its own and tests a range where the falloff matters, so a
  mutant with the optimal-only rule fails.

## 75. A weapon and its charge share a killmail flag: pick items by type, not by flag

- **What happened (v2026.10.14.83, caught in review before the first run):** the fleet view rebuilds a common fit from
  the newest loss, giving each weapon the variant's most common charge. The first draft removed every high-slot item
  whose flag held a charge, to put the new charge in, which removed the weapons too: on a killmail the module and the
  charge loaded in it are two items with the same `flag` (see buildLossTally's highSlotByFlag note).
- **Do this instead:** remove or replace the charge by its type (the charge's `item_type_id` in that flag), never by
  the flag alone; and keep the original item (its quantity too) when it's already the right charge. The check builds a
  Loki loss with a different charge in its launchers so the swap really happens, and a mutant that drops the whole
  flag fails it (the pinned 801 DPS).

## 74. A request log shared by several pages counts the other pages' work too

- **What happened (v2026.10.14.82):** `pilot_rows_check.py` counts zKillboard requests to prove each pilot costs 2 and a
  batch stops at 30. The mock's log (`sa_mocks.ZKB_CALLS`) is one list for every page in the run. The check had just
  clicked a pilot row on the first page, which started the Pilot Analyzer there; its queued zKillboard request landed
  in the log after the check cleared it for the second page, and the count came out 31 instead of 30.
- **Do this instead:** when a check counts requests, count only the ones that belong to what it's testing (here: the
  `/kills/` and `/losses/characterID/` URLs of the pilots in that paste), or give each page its own browser context and
  log. Clearing a shared log doesn't stop work another page already has in flight (the zKillboard queue delays requests
  by design).

## 73. What's inside a closed <details> still has a box

- **What happened (v2026.10.14.81):** `system_analyzer_check.py` looks at 390 px for anything running off the page. It
  flagged the close buttons of three info panels (ⓘ) that were all closed. Chromium lays out the content of a closed
  `<details>` with `content-visibility: hidden`: nothing is drawn, but `getBoundingClientRect()` still returns a box, here
  the phone sheet's close button sitting past the right edge.
- **Do this instead:** in a check about what someone sees, skip what isn't shown with `el.checkVisibility()` (false
  inside a closed `<details>`, `display:none` or `content-visibility: hidden`), not just a zero width. The same goes for
  text read with `innerText` from an element that isn't rendered: it gives the raw text (the chip's phone-only ticker
  showed up in the desktop text until the check filtered with `checkVisibility()`).

## 72. A tab a browser extension opens isn't routed on its first load

- **What happened (v2026.10.14.80):** `extension_check.py` loads the extension into Chromium and lets it open the tool in a
  new tab, with the tool's address pointed at a made-up host that Playwright was told to answer. The tab showed Chrome's
  error page: a page the extension creates (chrome.tabs.create) starts loading before Playwright attaches, so its first
  navigation never reaches the route. The ESI and zKillboard calls the page makes afterwards are routed as usual.
- **Do this instead:** serve the page the extension opens from a real local web server (the check starts one on
  127.0.0.1 and sets that address in the extension's options), and keep routing only the page's own requests. Extensions
  also need Chromium's new headless mode (`--headless=new`, with headless=False in Playwright): the old one doesn't load them.
- **Later (v2026.11.06.1):** under load the page's first ESI request could escape the routes too (a `#pilotname=` lookup asks at
  once: "network error"), and the extension's service worker could restart mid-check ("Service worker restarted"). It flaked in
  three full runs. The check now reloads the opened tab once Playwright is attached, and asks the worker again after a restart.

## 71. A mock that accepts anything can't check what the feature adds

- **What happened (v2026.10.14.79):** a shared killmail link carries the killmail ID and its hash, because ESI's
  /killmails/{id}/{hash}/ needs both. The page checks' ESI mock (from `last_kill_check.py`) answered any hash with the
  killmail, and its zKillboard stubs used made-up hashes ("h9100001"). A link with a wrong or cut-short hash would have
  passed every check.
- **Do this instead:** when a feature depends on part of an API's contract, make the mock enforce that part: here the
  mock answers 422 to a wrong hash, as ESI does, and the stubs carry real-looking 40-character hashes. Then check the
  failure on purpose (`shared_kill_check.py`: a wrong hash shows ESI-05, a cut-short link SHARE-02), and run a mutant
  that sends a slightly wrong hash to prove the check notices.

## 70. A "skip" that a shared helper doesn't know about, and a cycle that isn't only the module's speed

- **What happened (v2026.10.14.78):** bombs had been left out of the DPS since 2026-10-11 (counted as missiles they had
  got missile skills and no reactivation delay, >6x too high). Putting them back as pyfa counts them showed two traps:
  - the shared `is_weapon` helper of the independent checks matched bomb launchers too ("Missile Launcher Bomb"), so the
    pyfa side counted them while the tool skipped them, and the weapon loop in the engine still consumed the bomb
    launcher's copy count (it classes as a variable weapon), so the new bomb block saw nothing until the main loop
    skipped it explicitly;
  - pyfa's getDps divides by `getCycleParameters().averageTime`, which with reload off is the cycle PLUS
    moduleReactivationDelay: a Bomb Launcher's 10 s cycle is really 90 s at Bomb Deployment V (a first estimate that
    left it out was 725 DPS for a Hound's Shrapnel Bomb; pyfa's is 80.56).
- **Do this instead:** when an exclusion is lifted, grep every check for the helper that decided it (`is_weapon`,
  `weaponCategoryFromGroup`) and every loop that consumes the same copies; take a module's DPS cycle from pyfa's
  averageTime, reactivation delay included, never from its speed attribute alone.

## 69. Per-copy inputs: keep each copy's place and each copy's state, on both sides

- **What happened (v2026.10.14.77):** unloading a weapon makes copies of one weapon type differ (some empty and Online,
  some loaded and Active). The first pyfa pin for it, a Megathron with its first two blasters unloaded, showed two bugs:
  - in the pyfa stand-in (`golden_oracle.py`): an empty slot was skipped when pairing charges with copies, so pyfa got
    Void L in copies 1-5 and empty copies 6-7 -- a different fit from the tool's. v.76's Drake pin passed only because its
    empty slot happened to be the last one;
  - in the engine: a charge's capacitor need bonus (Void L +25%) was averaged over every copy of the weapon type, Online
    and empty ones included, so the five Active blasters drained 31.8 GJ/s instead of pyfa's 32.8 (Module.capUse is per
    module, and only an Active module uses any).
- **Do this instead:** when an input can differ copy by copy, line both sides up copy by copy -- every slot keeps its
  place (an empty one included), and every per-type sum or average counts only the copies in the state that matters,
  chosen the same way as the damage loop chooses them. Put the empty or inactive copy FIRST in a constructed golden: last
  is where a skipped one hides.

## 68. A new list of inputs exposes the engine to inputs no fit had: check every one against pyfa

- **What happened (v2026.10.14.76):** the Charges list offers every charge pyfa's getValidCharges allows, and its first
  check against pyfa (`check_charge_list.py`, 279 charges) found two engine bugs that 265 golden fits never reached:
  - a Civilian missile (it requires no skill) got Warhead Upgrades, the size skill and Ballistic Control Systems,
    1.51x pyfa: pyfa filters all of those on the CHARGE requiring Missile Launcher Operation;
  - two launcher types loading the same charge shared one range entry (it was keyed by charge alone).
  A third was in the state engine: a state request didn't say which copy, so a launcher set online by the user was
  not the one that stopped when the copies held different charges.
- **Do this instead:** when a feature lets the user pick from a list the fits never contained, run the WHOLE list
  through pyfa once (here every valid charge of seven weapon families), not a sample. Write the fixes' goldens from pyfa
  (`caracal_constructed_civilian_light_missiles`, `drake_constructed_mixed_charges_copy_states`). When pinning a value
  from the oracle, add only what pyfa counts: `module_dps` doesn't look at a module's state, so sum the active ones only
  (the first pin here summed an online launcher too).

## 67. An input that is a Map reads as empty through Object.keys and JSON

- **What happened (v2026.10.14.75):** the ring looked up each weapon's charge in `f.input.highSlotByFlag` with
  `Object.keys(...)`. The engine's builders make it a `Map`, so the lookup found no slots, and no weapon showed a charge;
  nothing threw. Dumping it with `JSON.stringify` for a look printed `{}`, which looked like "a paste has no flags".
  (Only the golden fixtures hold it as a plain object.)
- **Do this instead:** before reading an engine structure, check its type where it is built (`new Map()`), and accept
  both shapes when a value can come from either (`x instanceof Map ? [...x.entries()] : Object.entries(x)`). To look at a
  Map in a dump, convert it first. A page check that compares what is drawn with the input (`ring_track_check.py`: each
  launcher's charge in its own slot) catches the empty lookup; a check that only asks "is there a ring" doesn't.

## 66. A fetch every fit makes needs a shared fixture, served by every harness

- **What happened (v2026.10.14.73):** the generic Fighter tile fetches the same 12 fighters and 4 bombs for EVERY fit,
  whatever it flies. Each golden fit answers type fetches only from its own `types`, so all 263 fits would have failed
  with a 404, and copying 16 records into each fit would have added megabytes. (The missile catalog was copied into
  every fit in v.27; that was 14 small records.)
- **Do this instead:** put types the page fetches regardless of the fit in `regression_suite/shared_types.json`
  (written by `refresh_golden_fixtures.py --write` from the table in index.html, so it can't drift), and make every
  harness that answers fetches from a fixture fall back to it: grep `tools/` and `regression_suite/` for
  `universe\/types` (the escaped regex, which a plain grep for `universe/types` misses). A fit's own record still wins.
  Pin the new output on a few fits (here `fighterRec:<class>:<state>`), so a fixture that silently lost the shared
  records fails the suite.

## 65. New rows in an existing output reach every check that reads it

- **What happened (v2026.10.14.70):** support fighters' EWAR went into `estimate.ewarModules`, the list the EWAR card draws.
  The new checks for it passed, but the update chain's `compare_ewar.py` (which reads that same list) looked each entry up
  among the oracle's MODULES and failed 5 entries: "Dromi II not in the oracle fit". The check was right to fail; it just
  didn't know fighters.
- **Do this instead:** before the chain, grep `tools/` for the output field you added rows to (`ewarModules`,
  `application.projected`, ...) and run each check that reads it. Teach it the new kind of row with its own pyfa rule
  (here: the oracle launches the tool's squadrons; pyfa's ability handler x the squadron's fighters) rather than skipping
  the rows, then break the new code once to see that check fail.
- **Same rule for words (v2026.10.14.72):** `fighter_application_check.py` asserted the placeholder "Fighters aren't
  ranked yet."; when the picks learned fighters it timed out waiting for it. When a feature replaces a placeholder
  ("a coming update", "not ranked yet"), grep `tools/` for the placeholder text and change those checks in the same
  delivery.

## 64. A state gated on one variant's attribute silently drops the other variants

- **What happened (v2026.10.14.69):** the missile ranking's "prop module on" state was computed only when
  `boostedSignatureRadius` existed, and that value exists only for an MWD (its signature bloom). An afterburner fit has
  a boosted speed but no bloom, so it got no prop-on ranking at all, from v.27 to v.68. Nothing failed: no golden fit
  pinned a prop-on missile ranking on an afterburner fit, and the independent check skips a state the tool reports as
  absent. It surfaced only when the new Missile tile needed an "AB on" column.
- **Do this instead:** gate a state on what defines it (here: a prop module is fitted, `boostedSpeed`), and give each
  variant its own value (an MWD's bloomed signature, an afterburner's base signature). When a check skips a state the
  tool leaves out, also check that the tool should leave it out (`check_missile_application.py` now checks the prop-on
  signature per prop kind), and add a golden fit for each variant
  (`caracal_constructed_afterburner_missile_picks`).

## 63. When a number is 0, show the cause the tool knows, not a guess about the fit

- **What happened (v2026.10.14.68):** the owner's saved Nergal had its only gun set to Online. Firepower said "drones and fixed
  weapons only", Damage Application said "Your ship has no turrets...", and the Matchup showed a bare 0. All three were
  written for fits with no guns, and the reason the gun didn't count (its state) appeared nowhere.
- **Do this instead:** before writing a fallback sentence, list every way the number can reach that branch (no weapon,
  weapon not Active, no charge, out of range) and give each one its own words. The engine now lists
  `estimate.inactiveWeapons`, and each card names them.

## 62. A generated table covers only the attributes you listed: grep pyfa for every attribute your formula reads

- **What happened (v2026.10.14.67):** the hull damage table (`gen_hull_damage_table.py`) recorded handlers on a weapon's
  `damageMultiplier` and `speed`, but the Entropic Disintegrator formula also reads `damageMultiplierBonusMax` (its
  maximum spool-up). Three hulls double it (Nergal, Ikitursa, Babaroga), so the tool showed them at about 60% of
  pyfa's DPS since the disintegrators were added. No golden fit used those hulls, so nothing failed. It surfaced only
  because the check for a new feature (assumed charges) used the owner's pasted Nergal.
- **Do this instead:** for every attribute a DPS (or any) formula reads, grep pyfa's `eos/effects.py` for handlers that
  modify it, and make the generator record each one (or assert there are none). When a weapon system has hull-specific
  bonuses, add a golden fit on each of those hulls.

## 61. A golden fit that tests an input must set it to something the default wouldn't give

- **What happened (v2026.10.14.66):** the first Fighter bay golden fit asked for 2 Einherji squadrons, 1 Gram, 1 Dromi
  and no Siren. The default launch (damage first, then support) gives exactly that for this bay. A deliberate break that
  ignored the requested squadron counts passed every pin.
- **Do this instead:** for every input a fit pins (a state, a launch, a toggle), check that the default would differ,
  then break the code that reads it and see a pin fail. Here the fit asks for 1 Einherji squadron (the default puts 2
  out) and a Siren; the same break now fails 6 pins.
- **The same miss, one level down:** `dump_results.mjs` (which feeds the independent checks) didn't pass the new
  `fighterStates`, so `check_application.py` compared tool and pyfa both at the defaults and passed a break that
  dropped the MWD handler. A new input must reach every harness that runs the engine: grep for `estimateHpAndDps(`
  in `regression_suite/` and `tools/`.

## 60. A marker the checks wait on is a contract: new text in that element must not contain it

- **What happened (v2026.10.14.65):** the board's new ship menu ended in "Manage My Ships…". Five page checks wait for the
  Matchup's numbers with `!/…/.test(board.textContent)` (the board shows "…" while it works them out), so with the menu
  inside the board they waited forever. Hiding the half's own name with `visibility:hidden` also took it out of the
  button's accessible name and out of `inner_text`, and a `.x{color:transparent}` rule written earlier in the file lost to
  `.mys-sw-v{color:...}` written later (same specificity), so on a phone both names showed.
- **Do this instead:** before adding text to an element the checks read, grep the checks for the patterns they test
  (`…`, "holds", NaN). To hide text that must keep its size and its name, use `color:transparent` with a selector more
  specific than the rule that colours it, and measure that the overlay sits exactly on it (`my_ships_check.py` ALIGN).
- **Again (v2026.10.14.74):** the ship class added inside that hidden name is a span with its own colour, and
  `color:transparent` on a parent doesn't reach a child that sets `color` itself: the class showed twice on the board.
  Anything new placed inside a hidden twin needs its own transparent rule (`.mys-pick-ghost .hull-cls`); check its
  computed colour (`ship_class_check.py`).

## 9. Comparing different quantities with pyfa

- **What happened:**
  - **Golem:** "4.8% low" compared torpedo-only DPS to pyfa's total, which
    included two smartbombs.
  - **Rorqual capacitor:** the delta depends on which modules are active in
    pyfa.
  - **Rorqual shield rep:** the gap was the pilot's boosters (drugs), not a
    bug.
  - **Curse disruptors (found v2026.10.14.11):** the 2026-10-11 pyfa check
    (-29.5% on all three Tracking Disruptor values) was made on a fit with no
    scripts. The golden fit is the killmail, whose disruptors carry Optimal
    Range Disruption Scripts: pyfa gives -59.1% / -59.1% / 0% for it. The pin
    said "pyfa-verified" for a fit pyfa never saw.
- **Do this instead:** break pyfa's number into its parts first. A pyfa number
  verifies only the exact fit pyfa was given (modules, charges, scripts,
  states); write that fit next to the pin. Ask for the
  per-module values or a screenshot of module states before calling it a bug.

## 10. Different game data versions

- **What happened:** the owner's pyfa v2.66.3 had April data (client build
  3326071): 50MN MWD II with 200 GJ cap use and +500% sig. Current SDE and ESI
  have 160 and +475%, so the Legion's MWD numbers differed for a reason that
  had nothing to do with the math.
- **Do this instead:** check pyfa's data build (Help → About, or `eve.db`)
  before diagnosing a small difference on a specific module.

## 22. Auditing pyfa: missing attributes, split bonuses, unpublished hulls

- **What happened (firepower audit, 2026-10-14):** the first runs of
  `tools/audit_firepower.py` reported about 160 mismatching hulls. Most were
  the audit's own mistakes:
  - **A missing attribute was read as 0.** pyfa's `getModifiedItemAttr`
    returns the attribute's **default** when an item lacks it.
    `fighterLightDamageMultiplier` defaults to 1, so reading 0 invented a −100%
    light-fighter penalty on every carrier.
  - **One bonus, many effects.** pyfa splits one bonus by damage type (Kestrel:
    four effects, one per type) or by launcher family (Raven: cruise, torpedo,
    rapid heavy). Counting rows one by one made matching bonuses look like
    duplicates.
  - **Charge filters that test the launcher.** Some missile bonuses check the
    fitted launcher, not the charge. Test charges against every launcher group.
  - **Damage-type boosts on drones.** The Griffin Navy Issue's −70% drone
    malus is applied to em/thermal/kinetic/explosive damage, not
    `damageMultiplier`.
  - **Unpublished hulls.** Special-edition hulls are unpublished but still
    fly and appear on killmails. Audit every hull, not only published ones.
- **Do this instead:** before trusting an audit's mismatch list, open three
  or four mismatches by hand (pyfa source + SDE values). If they share a
  cause, fix the audit first. Read absent attributes as their SDE
  `defaultValue`.

- **Both directions (v2026.10.14.13):** the tool read a Precursor or Vorton weapon's missing `falloff` as 0;
  pyfa reads the SDE default 1 (shown as 1 m, 1.25 after Trajectory Analysis). And the reverse trap, in a
  check: `damageMultiplierBonusMax` defaults to 0.5 on EVERY item, so a DPS check that multiplied by
  `1 + damageMultiplierBonusMax` gave every turret +50% (the Rifter came out 288 against pyfa's verified 192).
  pyfa's `calculateSpoolup` returns 0 unless the per-cycle value is set too. Read the defaults, then read
  the code that consumes the value: pyfa often guards a defaulted attribute there.

## 27. A reference that swallows errors like pyfa hides its own gaps

- **What happened (v2026.10.14.6):** the new mode comparison found every laser
  cap need 25% higher in the tool than in `pyfa_fit_oracle.py` (2.081 vs 1.665 GJ
  for Small Focused Pulse Laser II with Conflagration). The **oracle** was wrong.
  pyfa's crystal effect (`ammoInfluenceCapNeed`) calls `module.item.getAttribute`,
  which the oracle's stand-in item didn't have. The `AttributeError` was swallowed,
  as pyfa swallows them in effect handlers, so the handler silently did nothing.
  The same check found two more oracle gaps:
  - ships had no `mass` (pyfa's `db_update.py` copies mass / capacity / volume /
    radius from the type row into the attributes), so align time came out 0 and
    propulsion speed huge
  - a slot listing its charge before its module lost the pairing, so two of four
    lasers had no crystal and the charges ran as modules
  `compare_resists.py` had passed on all 183 fits, because none of these touch a
  resistance.
- **Do this instead:**
  - When the tool and the reference disagree, debug **both** sides. A reference
    is code too.
  - The oracle records every `AttributeError` that names one of its own
    stand-in classes in `fit.oracleGaps`. Over every golden fit there must be
    none. Scan for `_Any` fallbacks too (`Item` / `OracleFit.__getattr__`), and
    implement any that a handler really uses.
  - Compare on more stats than the one being changed. The capacitor drains in
    `compare_modes.py` caught the crystal gap, which had nothing to do with modes.
  - A stand-in can also *hang* (v2026.10.14.12): Effect2589 tests `attr in booster.itemModifiedAttributes`.
    The oracle's `Attrs` had `__getitem__` but no `__contains__`, so Python fell back to calling
    `__getitem__(0)`, `(1)`, ... forever. pyfa's `ModifiedAttributeDict` defines `__contains__` /
    `__iter__`; the stand-in now does too. A check that never finishes is a stand-in gap.
  - A check that **re-builds** the reference fit must carry every input of the original.
    `compare_speed.py` and `compare_modes.py` rebuilt `OracleFit` from `oracle_for()`'s modules and
    dropped its implants: the Rorqual's align came out 294.8 s in the "reference" against the tool's
    280.3 s, which is the owner's pyfa number. The check was wrong, not the tool.
  - A whole-fit comparison must feed the reference the tool's **resolved inputs**, not the
    reference's own defaults (v2026.10.14.22, `compare_fit_stats.py`): the oracle picked its own
    propulsion module and applied group limits again, so fits "differed" on choices, not on maths.
    Pass the tool's `moduleStates` / `droneStates` and `group_limits=False`.
  - `x or 1` turns a real 0 into 1: the Triage Module's drone `damageMultiplier` 0 became 1 in the
    reference, so the tool's (correct) 0 drone DPS looked wrong. Test for "absent", not "falsy".
  - A reference that rounds must round like pyfa: `floor(x + 0.5)` in `compare_implants.py` disagreed
    with pyfa on every exact tie once the tool rounded like pyfa (#34).

# Phase 3 — Implementing

## 23. pyfa math and tool choices mixed together

- **What happened:** the engine was one 3,300-line function in which pyfa
  formulas sat next to the tool's own choices (assumed charges, drone
  selection, EWAR lockout). Hand tables drifted from pyfa unnoticed (Leviathan,
  Anhinga), the stacking helpers used a rounded penalty table, and nothing
  told a later edit "this line is pyfa — don't adapt it for the tool".
- **Do this instead (2026-10-14):** pyfa-replicating code lives inside
  fingerprint-locked `PYFA CORE` sections (`PYFA_CORE.md`); the suite fails
  if one changes without re-verification. Tool behaviour changes the inputs
  or the presentation, never the core. Deliberate differences go in
  `DEVIATIONS.md`. Start every session with `tools/pyfa_update_check.py`.

## 25. A locked "port" that wasn't, and pooling that lost three rules

- **What happened (fixed v2026.10.14.5):** the resistance code pooled modules its
  own way: hardeners in one penalized list, Damage Control, Bastion and the Reactive
  Armor Hardener each as a separate unpenalized layer, Compensation skills at 20%.
  pyfa (and the game) put Damage Control, Bastion and the RAH in one `preMul`
  stacking group, and the Compensation skills give 5%/level. The RAH simulation was
  fenced as a PYFA CORE "port", but it wasn't pyfa's Effect4928: no 50-cycle limit,
  no 1e-6 loop tolerance, no 3-decimal rounding, run before other modifiers. The
  lock only proves a section hasn't changed since someone said it was right.
- **How it was caught:** `tools/pyfa_fit_oracle.py` runs pyfa's own handlers on a
  whole fit with a hand port of `__calculateValue`. Run over every golden fit, it
  matched the owner's pyfa screenshots and differed from the tool on 18 fits.
- **Do this instead:** don't reimplement pyfa's attribute bookkeeping per module
  type. Generate the handler rows (target, operation, source attribute, stacking
  group) and compute the attribute the way `modifiedAttributeDict` does: forced >
  base x unpenalized x each penalty group on its own, capped. Before locking a
  "port", compare it line by line with the pyfa function, and run it against the
  oracle on every golden fit (`compare_resists.py`).

## 7. Wrong stacking penalties

- **What happened:**
  - **Penalized when pyfa doesn't:** cap and shield capacity/recharge
    multipliers (PDS, Flux Coils, Power Relays). pyfa passes no
    `stackingPenalties`.
  - **Not penalized when pyfa does:** Auxiliary Nano Pump rigs and Signal
    Distortion Amplifiers.
  - **Separate penalty groups:** Signature Suppressor (`postMul`), T3D modes
    (`postDiv`), WCS/cloak scan-res (`PostMul`).
  - **Skill effects carried by rigs** (Hydraulic Bay Thrusters, Rocket Fuel
    Cache) run at level 1 and are penalized.
  - **A rounded penalty table (fixed v2026.10.14.23):** `applyStacking` used
    0.869 / 0.571 / 0.283 / ... and 0 from the 9th source on. It was off by up
    to 0.007% (Paladin volley 5,714 vs pyfa 5,713), small enough that the
    all-fit check had a 3e-4 tolerance just for it. A tolerance that exists
    for one known gap hides every other gap of that size; remove the gap,
    then the tolerance.
- **Do this instead:** copy `stackingPenalties` and `penaltyGroup` straight
  from the recorded handler call. Use `pyfaPenalizedProduct()` once per
  penalty group. It keeps >1 and <1 chains separate, largest first,
  `1+(m−1)·exp(−i²/7.1289)`.

## 14. Counting the same bonus twice

- **What happened:**
  - The Compensation skill was applied both as its own pool entry and inside
    the module's value.
  - Ishtar-type hulls got both of two mutually exclusive drone bonuses.
- **Do this instead:** when you move a mechanic to the effect-driven path,
  switch the old path to fallback-only behind a clear flag
  (`weaponRangeViaEffects`, `hpFallback`, `siegeScanResViaEffects`).

## 15. pyfa rules that are easy to get wrong

- `requiresSkill(X)` checks the item's **direct** `requiredSkill1–6` only, not
  prerequisite chains.
- Handlers passing `skill='Some Hull Skill'` scale by skill level (×5 at V).
  Role bonuses without `skill=` are flat.
- `increaseItemAttr` adds before multipliers: `(base + adds) × multipliers`.
- pyfa's capacitor sim always factors in **cap booster reloads**, even with
  reload factoring off.
- Scripts (Tracking/Guidance Computer, Sensor Booster) modify their **own
  module's** bonus attributes, so they pair per instance by slot flag.

## 17. One module, two kinds of effect (module states)

> **Correction (build queue 098):** effect 8123 below is a drone bandwidth penalty (pyfa's `droneBandWidthPenaltyOnline`), not a
> targeting one; the lesson stands.

- **What happened (found while designing v.20, before any code was
  written):** the obvious module-state gate counts each module once: "ACTIVE
  copies if the module can be activated, otherwise ONLINE copies". Several
  modules carry both a passive effect and an active one:
  - Assault Damage Control: passive Damage Control resists (2302) + active
    burst (7012)
  - Signature Suppressor: passive −10% signature (8108) + active burst (8109)
  - Interdiction Nullifier / Warp Core Stabilizer: passive targeting
    penalties (2645, 2646, 8123) + active effect
  - MWD: passive capacitor-capacity penalty (58) + active speed/bloom (6730)
  - Entosis Link: passive speed penalties + active effect
  
  With a per-item count, a Signature Suppressor left ONLINE (its default)
  would lose its passive −10% too, and an online MWD its capacity penalty.
- **How it was caught:** listing every published module whose effects mix
  `active` and `passive`/`offline` handler types (a few lines with
  `tools/pyfa_effects.py`: `EFFECTS[id].type`), then checking each one against
  the code path that reads it. The constructed golden
  `rifter_constructed_states_ab_active_mwd_online` pins the online MWD's
  capacity penalty.
- **Do this instead:** count with `effQty(dt, effectId)` wherever the code is
  keyed by effect. Use the per-item `itemQty(dt)` only for code keyed by
  group/attribute, and check that list of mixed modules for each such branch.

## 30. A name that resolves is an item, not necessarily the right kind of item

- **What happened (v2026.10.14.9, bug list #1):** an EFT fit pasted into the D-Scan box was
  "analyzed": every module line resolved to a real type id through ESI, so modules were listed
  as contacts. Resolution only proves the name exists.
- **Do this instead:**
  - Check the input's shape first (an EFT header is never a D-Scan row) and say plainly what
    it is and where it belongs.
  - After resolving, check the category is one that can actually appear there (no module,
    skill, implant or subsystem is ever an object in space).
  - Test a new input check against every real paste in the parse tests, starting at every row,
    so it can't misread a real scan.

## 34. JavaScript rounds a tie up; pyfa rounds it to even

- **What happened (fixed v2026.10.14.22):** pyfa formats every number with
  Python's `round()` (`gui/utils/numberFormatter.py` → `roundToPrec`), which
  rounds the exact binary value and sends an exact tie to the even digit.
  `Math.round`, `toFixed` and `toLocaleString` send it up. So a speed of
  exactly 262.5 m/s showed 262 in pyfa and 263 here, and 81,250 m targeting
  81.2 km vs 81.3 km. Exact ties are common in EVE (HP 562.5, capacitor
  312.5, resists 12.5%): 148 golden fits moved.
  - **Double rounding:** a range rounded to whole metres and then to 0.1 km
    can differ from pyfa, which rounds the raw value once (81,350.3 m → pyfa
    81.4 km, tool 81,350 → 81.3).
  - **Truncation, not rounding:** pyfa shows time to empty with `"%ds"` /
    `"%dm%ds" % divmod(t, 60)`, which truncates (40.8 s → "40s"). The tool
    rounded, so about a quarter of the unstable fits showed one second more.
- **How it was caught:** comparing the owner's pyfa screenshots (262 vs 263,
  81.2 vs 81.3), then fuzzing.
- **Do this instead:**
  - Round a pyfa stat with `pyRound(x, nd)` (or `kmText(m)` for km), never
    `Math.round` / `toFixed` alone. `tools/check_py_round.mjs` fuzzes it
    against Python `round()` and `formatDurationShort` against pyfa's format.
  - Format from the **unrounded** value (`exact.*`, `rangeEstimates[].exactM`,
    `timeToEmptyExactSec`), so the value is rounded once, as in pyfa.
  - Read how pyfa *formats* a stat (its `gui/` view), not only how it computes it.
  - Values that are only the tool's own (missile application ranking, ring
    geometry) can keep `Math.round`; say so in `DEVIATIONS.md`.
  - Rounding *inside* a calculation too (v2026.10.14.34): pyfa's `floatUnerr`
    keeps 7 significant digits with `round()`. The port used `toFixed`, fine
    for flight times, but damage-application multipliers can be exact binary
    ties (0.5 ** 11 = 0.00048828125). `pyfaRound(x, n)` is Python's `round()`
    exactly (BigInt, ties to even); use it wherever pyfa calls `round()`.
  - Don't round a reference value when you pin it: an applied DPS of 2e-19
    rounded to 9 decimals became 0, and the pin failed against the exact tool.
  - The other way round (v2026.10.14.93): a page check that works out a value the page shows with `toFixed` (zKillboard's
    ISK, not a pyfa stat, so `paIsk`'s `toFixed` is right) must round the JavaScript way. `dossier_kills_check.py`
    formatted 51.25m with Python's `f'{x:.1f}'` (ties to even: "51.2") against the page's "51.3"; it now uses
    `Decimal(...).quantize(..., ROUND_HALF_UP)` on the exact value. A mismatch on a tie is the check's rounding first.
    Pin the reference unrounded and let `tolerancePct` do the comparing.
  - Again (v2026.10.14.96), and only on some days: `sa_size_check.py` worked out "N d ago" with Python's `round` against
    the page's `Math.round`. When the hours came to exactly 36.5 days (the mock's ages are offsets from the moment the
    check starts), Python said 36 and the page 37. Use `math.floor(x + 0.5)` for a value the page rounds with
    `Math.round`; a check that fails on one run and passes the next may be hitting a tie.

## 36. Code that runs at page load also runs inside the regression suites

- **What happened (v2026.10.14.33, caught before delivery):** My Ship's start-up code reads the browser's
  storage and draws the header chip when the script loads. The regression suite, the parse tests and the
  output diff load the same `<script>` in a Node `vm` with a stub DOM: `getElementById()` returns an object
  with only `addEventListener`, `style`, `innerHTML`; there is no `classList`, no `localStorage`, no
  `document.addEventListener`. Code that touches those at load throws, and the whole suite stops before a
  single fit is checked.
- **Do this instead:**
  - Anything that runs at load (not on a click) either uses only what the stub has, or returns early when
    an element looks like the stub: `if(!chip || !chip.classList) return;` (`myShipInit`, `// LESSON #36`).
  - Wrap every storage access in try/catch (a private window throws too).
  - After adding start-up code, run `run_regression.mjs`, `dscan_parse_tests.mjs` and the output diff, not
    only the page checks: the page checks use a real browser and can't see this.
  - Pick a new class-name prefix with a grep first: `ms-` already meant "module state" here, so My Ship
    uses `mys-`. A shared prefix makes a `querySelectorAll('button.ms-...')` in one feature pick up the
    other's buttons.

# Phase 4 — Verifying and delivering

## 12. `node --check` passes, the page still breaks

- **What happened:** a constant was declared after its first use
  (temporal dead zone). That's valid syntax, but it threw at runtime.
- **Do this instead:** run the regression suite and render one fit with
  Playwright.

## 175. A stored field read at start-up runs before the rest of the script

- **What happened (build queue 062, 2026-11-20):** Intel's Wormholes store gained `jw` (the J-space system a hole leads to). Its reader,
  `itWhEntryRead`, runs when the page starts (`itWhRead` from Intel's first draw) and checked the ID with `whIsJ`, which reads `WH_LO`, a
  `const` of the Wormholes tab's part of the script further down. With an empty store nothing called it; once a `jw` was saved, every load
  threw "Cannot access 'WH_LO' before initialization" (#12's temporal dead zone, but only for people who had the new field).
- **How it was caught:** a mutant run of the new check (the switch turned off and the page reloaded with a `jw` already saved) stopped with
  that error; the normal run never reloaded with one.
- **Do this instead:** a reader that runs at start-up uses only what is defined above it, or plain literals (the ID range written out, with a
  comment), or waits for the flag the later part sets (`whReady`). In the check, save every new field, reload, and require no page error
  (`wormhole_autoadd_check.py`'s reload case, with a mutant putting `whIsJ` back).

## 13. "Delivered" wasn't delivered

- **What happened:** a commit reported success but the file never reached the
  user's disk (2026-10-08).
  It happened again on 2026-10-14: CLAUDE.md was edited and committed from the
  same `stagedPath` used for an earlier commit; the bridge wrote the EARLIER
  content (new mtime, old size), and a listing glance didn't catch it.
- **Do this instead:** deliveries are a branch and a pull request (CLAUDE.md step 5); this is for
  the fallback, a session without write access writing files into the owner's folder. After every
  write to the user's machine, stage the file
  back and byte-compare it (`cmp`) with the source; at minimum compare the
  size, not just the mtime. Commit each revision from a fresh path (or a new
  SendUserFile `file_uuid`), never re-use a `stagedPath` already committed.

## 21. A renamed result field silently turned its pins into no-ops

- **What happened (fixed v.27):** the regression checker skipped any pinned
  field missing from the result. Removing the capacitor's `combinedConfident`
  tier would have turned the Rorqual's pyfa capDelta pin into a no-op, with
  the suite still printing ALL PASS. Moving a "time to empty" pin from a
  newly stable fit would have done the same.
- **How it was caught:** re-pinning by hand after the change, and noticing that
  v.26 failed only 10 checks against the new goldens because the new fields
  didn't exist there.
- **Do this instead:** the checker now FAILS a pinned field that isn't in the
  result. When you rename or remove a result field, grep `golden_fits.json`
  for its flattened name and move every pin.

## 183. A mockup made before the items queued ahead of it were built can't show what they added

- **What happened (build queue 068, 2026-11-25):** the Sov hubs mockup was made on 2026-11-21 from a page without 065, which was queued
  ahead of it. It gave the new filter a flag icon. 065 then gave its Sov holder colour a flag too, so built as mocked, the column would have
  had two flags with different meanings. The plan's "UI rules it touches" couldn't catch it: the clash didn't exist when it was written.
- **How it was caught:** at the build review, the mockup's icon was read beside the current column's (065's filters were in it by then).
- **Do this instead:** when a plan says "build after N", the build review puts the mockup's new pieces (icons, names, colours, places in a
  list) beside what N and anything else built since added, and asks the owner about a clash before building (here: a hub drawing of its
  own). A mockup's pieces are a proposal against the page it was made from.

## 184. A control added to a list that wraps is checked at the sizes people use, on every kind of screen

- **What happened (build queue 069, 2026-11-26):** the plan for Activity (past hour) sized the phone's filter column with nine Only filters
  (065 built its wrap) and said nothing of a wide window. The map's height follows the window's width (wide `min(720, max(520, w·0.5))`), and
  the desktop column wraps a second column once it has more rows than the map holds (`itMapFlRows`: 34 px a row). With the 16th filter a
  1440 x 1000 window's 661 px map holds 17 of the 18 rows, so Paths to you moved to the top of a second column, under the search box's list.
- **How it was caught:** the build's full run: three checks that measured the column, a filter's panel beside it, and a press on Paths to you,
  each written when the column fitted in one.
- **Do this instead:** a plan that adds to a list that wraps (the filter column, a rail, a toolbar) counts it at 1280 x 800, 1440 x 1000,
  1920 x 1080 and 390 px, says which sizes wrap, and asks the owner when a size that didn't wrap now does. A check that measures the list
  reads its rows from the page's own height, not a number written when it fitted.

## 185. A mockup that wraps a page function can hide what the page does around that call

- **What happened (build queue 073, 2026-11-26):** the Wormholes tree mockup wrapped `whSeen` to show a new system's view (D9): it kept the
  camera from before the call and put it back afterwards, then ran the new zoom. On the real page `whSeen` ends in `whPaint`, whose existing
  "you moved: brought into view" step re-centres on you, also in the middle of a drag. The wrapper's restore hid that, so the mockup's
  "the view waits during a drag" passed while the page would have moved the map under the finger.
- **How it was caught:** writing the page check from the mockup's tests, reading `whPaint` beside the new hook (the check would have caught it too:
  its mid-drag case compares the camera before and after a jump).
- **Do this instead:** a prototype that replaces or wraps a page function lists in its README every page step that runs inside that call
  (here: `whPaint`'s own view rules). The build reads each one on the real page and keeps the mockup's tests that cover them, run against the
  page, not the prototype.

## 186. A function that still handles a place doesn't mean the place still draws the thing

- **What happened (build queue 076, 2026-12-03):** the Group Analyzer plan put the ticker menu in "the Feed and Near You", from `itGrpPress`'s
  Near You branch (`b.closest('#itNearList')`). Since layout D (v2026.10.31.6) Near You's rows show pilot names (`itNearRowHtml`, `it-pl`
  buttons) and an opened row shows the reports as typed (`itNearItemsHtml`): no pilot chip, no ticker. The branch was a leftover, and a
  check written from the plan looked for a Near You ticker that can't exist.
- **How it was caught:** the new check failed to find a chip with an alliance in Near You, even with every row opened.
- **Do this instead:** for each place a plan names, find the builder that draws that place today and confirm it draws the thing (search
  for the chip's builder, here `itPilotChip`, and list its callers). Tell the owner when a place no longer has it, before building.

## 187. Joining pairs chains: limit the group, not the link

- **What happened (build queue 075, found 2026-12-02, fixed in 077):** the Group Analyzer's fights joined any two of a group's killmails
  within 3 hours that shared pilots (union-find), wherever they happened. Joins chain: A-B, B-C, C-D. On a big alliance's real data one
  "fight" ran 6 h 40 over 42 systems with 146 kills and 167 losses.
- **How it was caught:** the owner, from a live fight row ("+40 systems"). The research session's simulation then showed that a shorter
  window or a jump limit on each link alone still chained (a roaming gang walks it one step at a time: 22-24 systems wide).
- **Do this instead:** when a rule groups events by linking pairs, ask what stops the chain. Give each group an anchor (here its first
  system) and test the limit against the anchor and the group's end, not the last link; close a group after a quiet spell. Check it with
  a case that moves one step at a time (the page check's roam walking 4 systems in a line).

## 188. A menu drawn in <body> is outside every panel

- **What happened (build queue 078, found in the mockup 2026-12-03):** the Mass panel's More… opens the shared menu (`ctxMenuOpen`, 076),
  which is placed in `<body>` so it can sit over anything. The Wormholes tab closes an open popover on any press outside it (whWire's
  document `pointerdown`). Pressing a menu item was "outside", so the panel closed under the menu before the item ran: + Finisher opened
  nothing.
- **How it was caught:** the research session's mockup, pressing the menu with a real pointer (an `element.click()` in a check sends no
  `pointerdown` and passes).
- **Do this instead:** a panel that closes on an outside press and opens the shared menu adds `!ev.target.closest('.ctx-menu')` to its rule
  (078 did for the Wormholes popovers). Check it with Playwright's own `page.click` on the menu item, and keep a mutant that removes the
  exception (wormhole_mass_check.py: "the outside press closing the panel under More…").

## 189. A redirect the browser can't read failed every stats lookup, and each one paused the whole page

- **What happened (found 2026-12-03, fixed in build queue 079):** the Pilot Analyzer's side panel and the Group Analyzer's strip asked
  zKillboard's `/api/stats/<type>/<id>/`. zKillboard answers it with a 302 to `…/<id>/kills/`, and that 302 reached the browser without
  Access-Control-Allow-Origin (zKillboard's own code sets it; something between it and the browser drops it), so `fetch` threw. Opened as a
  tab it worked, because a tab needs no permission header. And since v2026.11.06.4 (LESSON #106) an answer the page can't read starts
  the page-wide pause: every Group Analyzer open started or doubled it, holding back lookups that had nothing wrong with them.
- **How it was caught:** the owner, "getting this a lot", with the budget popover's pause and the strip's "zKillboard stats unavailable
  (ZKB-01)"; the research session's fetch from threatvector.space's own console showed the bare address failing and `/kills/` answering.
- **Do this instead:** test a new outside address with `fetch` from the page's own origin, not by opening it in a tab, and ask the address a
  redirect points at. A lookup that is an extra (stats beside lists that already loaded) fails alone (`zkbFetchNow`'s `o.alone`): an
  unreadable answer, a timeout or a 5xx is its own ZKB-05; only a refusal (429, 420, 403, blocked.json) still stops the page (#106). Its page
  check aborts the request (`route.abort()`, which looks to the page as a CORS failure does) and checks that the pause didn't start.

## 190. "Offered, never picked" is for the riskier choice: a held-back safe step offered beside a risky one closes the hole

- **What happened (found 2026-12-03 by a research session, fixed in build queue 080):** 072 let a ship be marked the finisher and kept it
  out of the steps until the hole said less than 10% (the owner: "i'd like to protect the hic until it's needed"). When every step without it
  was risky and the finisher alone was safe, the step shown was the least risky battleship trip, and the finisher only appeared as a "Send X
  instead" card beside it: offered, never picked, as #178 says for a faster jump. Following the steps shown, Crit closed the hole instead of
  critting it for 17-49% of hole masses (two to four Megathrons and an Onyx finisher, on 2,000,000 t and 3,000,000 t holes). Each step had been checked on its own
  (safe steps can't close the hole, risky ones show their odds); no check followed the recommendation to the end with a finisher marked.
- **How it was caught:** the research session ran the page's own `hmNext` / `hmApply` in Node on every hole mass in ±10%, always taking the
  recommended step, for the owner's fleet.
- **Do this instead:** "offered beside, never picked" (#178) protects the user from a risk they didn't choose; a rule that holds something
  back must give way when holding it forces a risky step and the held-back choice is safe (`finSafe` in `hmNext`; the finisher stays a
  finisher afterwards). Since build queue 103 (D3, the owner's choice), when nothing is safe the finisher's step is also shown if it is at most
  half as stuck and as risky as the best step without it (`hmFinLess`). Test a planner by following its own recommended step to the end, over the whole range of what it can't know, with
  every option it has turned on (`calc080` in `wormhole_mass_check.py`: every Crit run with a finisher ends crit).

## 191. A time fixed so a result repeats must not cross a boundary the result depends on

- **What happened (build queue 081, at the build review, 2026-12-03):** the look-ahead plan scored every decision from a fixed time, "the last
  jump + 60 s", so the same state picks the same step after a reload. A step logs the moment its answer is pressed, so that time could lie past
  the end of a ship's polarization that was still running: the ship would look free, and the step shown could send it with no "Wait until"
  line while the game still held it for its last seconds. The research prototype answered every step at exactly a minute, so it never met it.
- **Do this instead:** list what the result depends on at the chosen time (here, which ships are polarized), and cap the time below the next
  change of it (`hmPickT`: never past a polarization still running; the owner: "Fixed, capped at waits (Recommended)"); check it with a state
  just short of the boundary (`PIECES081`'s D8 case) and a mutant without the cap.

## 192. What belongs to a sticky bar goes inside it

- **What happened (build queue 082, at the build, 2026-12-05):** the Mass panel's pinned line (Undo, More…) is `position: sticky`; Start over?'s
  question was drawn right after it, and the plan put Delete this run's question there too ("the pinned line stays in view while the steps scroll,
  so the question is seen wherever the panel is scrolled"). The question isn't part of the pinned line, so with the steps scrolled it sat under it:
  on a phone, after two steps, More… › Start over or Delete this run seemed to do nothing, the bug's own symptom. The plan's prototype ran at
  1440 px, where the panel barely scrolls.
- **How it was caught:** the new check's 390 px case measured the question against the panel with the steps scrolled (hidden behind the line).
- **Do this instead:** a question, warning or note that belongs to a sticky bar is drawn inside it (`hmSumHtml`: both questions inside
  `.hm-sum`, as WH-01 already was); check it with the box scrolled to the end, at the size where the box scrolls (a phone), and keep a mutant
  that draws it outside.

## 193. A stand-in socket must not stall the others, and a made-up sequence number must be put back

- **What happened (build queue 090, at the build, 2026-12-11):** `shared_map_check.py` hands the page's WebSockets to the real map server through
  Playwright's `route_web_socket` (sync API). With an `on_close` handler that called the route's `close()`, every other socket's messages waited
  until some later call: an Admin's change arrived long after the check had read the other member's copy, and the reconnect case failed for no
  reason in the page. Separately, a case fed the page a bad `ops` message with `seq` one past the page's own to test the drop; the page rightly
  moved its `seq` on, so the next reconnect asked the server for changes after a number the server's own next change then had, and missed it.
- **How it was caught:** logging every bridge command and its sends showed the server sending at once; the page's own received-message log and
  its `seq` right after the close showed where the number came from.
- **Do this instead:** in Playwright's sync socket routes, don't close a route from inside its handlers (leave `on_close` unset; make a server
  "down" another way, here `/auth` answering 503), and let the stand-in settle its own late sends before each answer. A test that feeds made-up
  state the real server never had (a `seq`, an id) puts it back right after, or every later case runs on a history that never happened.

## 194. When state moves to longer-lived storage, check what each race case relied on; and a database is deleted only once every connection to it has closed

- **What happened (build queue 097, at the build, 2026-12-12):** the saved logins moved the access token from a tab's memory into IndexedDB, so
  it now survives a reload. `sso_game_check.py`'s race case (#157: back from EVE while logged in, the online check asking meanwhile) relied on
  the reload having no token, which forced the renewal the race is about. With the token kept, nothing renewed: the case passed on the page and
  on its mutant alike. Separately, the first Revoke all deleted the database with `indexedDB.deleteDatabase` while the page itself still held a
  connection to it: the deletion waited ("blocked") and the database, key and all, stayed.
- **How it was caught:** the mutants. Every case in `characters_check.py` and the 037 race cases run on a page with the rule broken, which must
  fail them; the Revoke all mutant ("the key left behind") passed because the real page left it behind too.
- **Do this instead:** when a change moves state to where it lives longer (memory to storage, a tab to the browser), re-read each race and
  timing case for what it assumed about that state, make the case set it up itself (here the stored token is put near its end before the trip),
  and keep its mutant. Before deleting an IndexedDB database, close this page's connection, and give every connection an `onversionchange` that
  closes it, so other tabs let the deletion through. See also #157, #124.

## 195. A timer that holds the element pressed loses it when the view redraws before it fires: keep its key and look it up again

- **What happened (build queue 099, 2026-12-12):** `pilot_chip_check.py`'s press-and-hold case failed once under load in the full runs of 090, 092,
  095 and 097 and passed alone each time, so it was put down as a slow machine overrunning the 500 ms hold. Its result was always
  `{'open': 0, 'after': 0, 'armed': False}`: no menu, yet the ending tap did nothing either. The page's hold (076) kept the pressed ticker button
  in its timer and gave up when that button was no longer in the page (`if(!b.isConnected) return;`). Intel redraws its lists when a line arrives
  or an age moves; a redraw inside the hold replaced every chip, so the timer found its button gone and the release went to a detached button.
  A loaded machine only made the redraw land in that window more often; a busy intel channel does the same on a real phone.
- **How it was caught:** four copies of the check at once until it failed (1 in 8), then the failing case run with the chip replaced by an
  identical copy 200 ms into the hold: the same result every time. Waiting longer would have hidden it (LESSON #115); waiting for the chip to
  stop moving (also done) didn't stop it.
- **Do this instead:** a timer or a later step that needs an element the user pressed keeps the element's key (here the chip's
  `data-it-chip` and the button's `data-it-grp`, `itGrpHoldFind`), uses the element while it's still in the page and otherwise looks the new
  one up by that key, and moves anything tied to it (the eaten tap) to the new one. Test it by replacing the element mid-way, not by hoping the
  redraw doesn't come. When a check flakes only under load, run several copies at once until it fails and read its result for what the page
  did, before blaming the clock. See also #152, #167, #115.

## 196. A rule about consecutive readings belongs to one source of readings; a tab taking a schedule over goes on from the last holder's answers only

- **What happened (build queue 105, 2026-12-12):** the plan for reading EVE for every saved character put its jump rule (F5: two readings
  connect only when back-to-back, 15 s apart at most) into `whSeen`, so the selected character's EVE readings would follow it too. `whSeen` is
  also how the Local log reports a jump, timed by its "Channel changed to Local" line, and the log reports nothing while you sit in a system:
  a jump after more than 15 s in a hole would never have been connected. The same rule, at a fixed 15 s, could never connect a character read
  every 30 s (no Online permission). During the build, a tab taking the reader over seeded its schedule from every answer it held, its own old
  ones included, which pushed the re-ask after a new login a minute out.
- **How it was caught:** the build review listed every caller of `whSeen` (`grep -n "whSeen("`) and read what time each passes; the owner
  then picked "Only between EVE readings (Recommended)" and "The next reading, on time (Recommended)". The schedule bug was caught by
  `sso_online_check.py`'s 401-then-new-login case.
- **Do this instead:** before giving a shared function a rule meant for one kind of input, list its callers and what each passes (a poll's
  time vs an event's time); put the rule where only that input goes, or pass what decides it (here `cut`, the earlier EVE reading's time).
  Measure "back-to-back" against the reader's own planned interval, not a fixed number. A tab that takes a schedule over seeds it only from
  answers newer than its own last one. See also #120, #150.

## 197. A Durable Object has one alarm and forgets its memory in a sleep; a reconnect decision connects whenever there is no socket

- **What happened (build queue 107, 2026-12-13):** the plan sent the shared map's pilots at most every 5 s on the map's alarm (never
  `setTimeout`, which keeps the object awake and billed) and said the alarm "then puts the hourly recheck back". The alarm is one slot per object,
  so setting it for the 5 s send dropped the recheck's time, and the object's memory (the last send, whether one waits) is gone after it sleeps.
  On the page, Share after a refusal didn't reconnect: it reconnected only when the shared set differed from what an open socket had sent, and
  after a refusal there was no socket.
- **How it was caught:** the build review read `MapRoom.alarm` and `fetch` (one `setAlarm` for the recheck) against the plan; the page bug by
  `characters_share_check.py` C8 (refused, Change what I share, Share: not live again).
- **Do this instead:** keep each job's due time where a sleep can't lose it (here `room.rk`, one write an hour), set the one alarm to the
  earliest, and let the handler work out which jobs are due; whatever it can't know after a wake (a send pending), do once rather than never.
  A decision to reconnect starts from "is there a socket at all", then whether what it would send has changed. See also #194, #157.

## 198. A `position: fixed` element has no offsetParent: test that it is still there with isConnected, not offsetParent

- **What happened (build queue 106 with 109, 2026-12-14):** a new case in `characters_check.py` (10b) scrolled the switcher's list and then
  asked whether the menu was still open with `!!(m && m.offsetParent)`. It said no, a probe written the same way agreed, and a guard went into
  the shared menu's scroll handler for a "bug" where the menu closed on its own scroll. The guard changed nothing: the shared menu
  (`.ctx-menu`) is `position: fixed`, and the browser gives every fixed element `offsetParent === null`, open or not. The menu had never
  closed.
- **How it was caught:** with the guard in, the case still "failed"; tracing `ctxMenuClose` showed no call, and the menu was still in the
  page. The guard was taken out again, and the case checks `isConnected`.
- **Do this instead:** `offsetParent` answers "is it laid out under a positioned box", not "is it shown". It is null for `display: none`,
  for a fixed element and for `<body>`. To test that a fixed or floating element (menus, pop-ups, sheets, toasts) is still there, use
  `el.isConnected` (or `document.querySelector(...)` for one that is removed when closed), and `getClientRects().length` when it may be
  hidden rather than removed. When a check says something broke, confirm it a second way before changing the page. See also #169.

## 199. Controls moved into another container take on its rules; a mutant that dies on the check's own error wasn't caught

- **What happened (build queue 110, 2026-12-14):** Intel's setup steps moved from the card into its settings (the gear's panel). The panel had a
  rule of its own, right for a panel over a running card: `itRender` never redraws while the focus is in it. So after Choose folder… nothing
  appeared: no channels, no characters, the switch still greyed. Two more of the same kind: the settings hid Routes and Jump bridges from a
  "numbered" setup (written for the old card), though the map now uses them before any setup; and the new amber gear waited for "the kept folder
  has been looked up", which the redraw key (`itQuickKey`) didn't hold, so it could come 30 seconds late. The mockup and the first screenshots
  showed none of it: they set the state and forced a redraw.
- **How it was caught:** `intel_check.py`'s own setup, changed to go through the gear as a user does; the amber one by the new check's first case, on a
  page opened with nothing saved and nothing forced. The new check's mutants first all "passed": every one died on the same slip in the check (a
  helper of the harness overwritten), and an error counted as caught.
- **Do this instead:** before moving controls, list what the new container does to its contents (when it redraws, what it hides, what shuts it, what
  its key holds) and check each for the controls moving in. Then go through a whole first use on a fresh page by clicks alone, forcing nothing.
  In a mutant run count only a case's own words as a catch: an exception or a timeout means the case has to say what the user would miss. See
  also #120, #152, #188, #195.

## 200. A long job that reports only at its end loses everything when it is cut off: save each piece as it finishes

- **What happened (build queues 105, 106 and 110, 2026-12-13 to 15):** a full check run takes over two hours, and a command in the build session's
  environment is stopped at two; the environment also restarts now and then. `run_checks.py` kept every result in memory and printed them after the
  last check, so a run stopped at 1:59 had nothing to show. Three deliveries worked around it by hand (two half runs, then one check at a time with
  each result written down), each session finding its own way, with ledger rows written by hand.
- **How it was caught:** the owner, 2026-12-15: "the last few builds have had issues w/ running past the two hour limit on your end. can we make sure
  something is in place to avoid losing results from the work that's done prior to it running out of time?"
- **Do this instead:** print and save each result the moment it is known, on disk, tied to a hash of exactly the files it was about; running the same
  command again takes those and does the rest (`run_checks.py`, `Saved`, `run_pages`). Stop on purpose before the limit, starting nothing that may not
  end in time, and say "NOT FINISHED" with its own exit code: a part of a run must never read as a pass. Nothing that failed is kept as done, and
  what failed before and passes now on the same files is called flaky. Test it by killing a real run: that showed the checks' own temporary copies of
  the page, left in the repo, would have changed the hash and thrown everything away; and its first full run failed on one stale check, whose mending
  would have thrown away 120 good results, so each result's hash now covers only what that check uses (narrowed again, and proven, in #210). See also #115, #116, #168.

## 201. Text people type by hand comes in more shapes than the agreed one, and a paste must never be answered with silence

- **What happened (build queue 111, v2026.12.16.1, 2026-12-15):** the bookmark reader was written to the owner's group's convention (".2 ABC C3": the
  letters, then where the hole leads) and tested on lists made up from it. The first real list on the live site had ".2 C3 ABC": somebody in the group
  types it the other way round. Not one line was read, so the paste wasn't seen as bookmarks at all, and Ctrl+V did nothing and said nothing.
- **How it was caught:** the owner, an hour after the merge: "site's not reading this into a system". His hand test was the plan's one UNVERIFIED row
  (the copy's format), and the delivery was merged before it.
- **Do this instead:** for text a person types, list what makes a line clear (here: one word of three capitals, one that names a class or a type) and
  read it in any order where that can't be mistaken (after the "." prefix), keeping the strict form where it can ("C5 POS" is no hole). Recognise the
  kind of paste by its outside (tabs, a date, the prefix) apart from whether a line could be read, so a list with nothing readable gets a sentence
  saying what is missing, and count the lines that should have been read and weren't. Test with lines that break the convention, one per way people
  do. An UNVERIFIED format goes to the owner before the merge, not after. See also #111, #141, #147.

## 202. A limit or a time limit added to a reader changes what the rest of the page concludes from it

- **What happened (build queue 101, v2026.12.17.2, 2026-12-16; found at the build review, before any of it shipped):** the plan put zKillboard's
  live feed reader within its rules and was measured on a made-up feed: fewer requests, no kill lost. But ending the read-back early also made the
  reader "live" early, and "live" decides two other things: kills read live set off alerts (up to 40 kills from before Intel was switched on would
  have), and the feed is judged "behind" (wrongly, for 5 minutes, on a slow night). The limit of 8 a minute was checked before a batch of 28, so a
  run of missing numbers made 15. A read that failed was taken for a gap once the look ahead had moved the target (a kill lost). And a time limit on
  ESI lookups made a user's own dropped connection read as "EVE's ESI is down (maintenance)" on every tab.
- **How it was caught:** the plan's own prototype, run through more cases (a start with the index behind, a slow night, a gap and then a dropped
  connection) and asked for more than requests and losses: what counted as new, which notices showed.
- **Do this instead:** before changing when a state flips (`kf.head`) or adding a way to fail (a timeout), list everything that reads it and test each.
  Hold a limit where the request is sent, after the wait at the gate. Only the service's own "not there" reads past an item; a failed read says
  nothing. A failure caused by your own clock can't name whose fault it is: say what is known. Rules from a provider are read again at the build
  (these had changed two days after the plan). See also #89, #102, #106, #140, #148.

## 203. A reference tool that counts a handler's error as "unrelated" passes the pyfa update that breaks it

- **What happened (build queue 102, pyfa v2.71.0, 2026-12-12 to 12-18; found by the research session's dry run, before a delivery):** pyfa moved
  the Reactive Armor Hardener's body into a helper file (`eos/utils/reactiveHardener.py`, imported by name into effects.py) and gave the new True
  Sansha Reactive Shield Hardener (Effect13096) the same helper on the shield. `tools/pyfa_effects.load_effects()` replaced every eos import with a
  stub of known names, and the helper's name wasn't one of them. Every generator and the oracle then hit `NameError` in 4928 and 13096;
  `gen_resist_table` counted them among the "unrelated handler errors" (29 became 31) and printed "up to date", and `compare_resists` reported 8 RAH
  fits as differing because the oracle had silently skipped the hardener (the page was right). The new shield hardener was simply absent from the page.
- **How it was caught:** the research session read the handler-error count next to the "up to date" line, and diffed pyfa's two tags.
- **Do this instead:** a loader that stubs imports must fail when an imported name is neither run nor stubbed; a helper that needs nothing else from
  pyfa is run as pyfa wrote it (`load_effects`, `--self-test` with its mutant). A handler the page ports itself is never counted as unrelated: its
  error stops the generator (`gen_resist_table`, `REACTIVE_HARDENERS` read from the handlers' own code). After every pyfa update, read the error
  count, not only the verdict. See also #27, #28, #116, #181.

## 204. Dropping an overtaken async build's result isn't enough: its caller still draws the state it was overtaken in

- **What happened (build queue 104, 2026-12-18; found at the build review, before any of it was built):** the Group Analyzer built its dossier
  twice when Count capsules was pressed while Read older read; the plan's fix gave each build a number and dropped the older one's result, so the
  newest build won. But the code that started the dropped build went on: Read older cleared its "reading" flag and redrew, drawing the dossier as it
  was before (3 pages, Read older offered again) until the newer build, still waiting on a name lookup, landed and drew over it.
- **How it was caught:** reading each caller of `gdMake` for what it does after the await, not only `gdMake` itself.
- **Do this instead:** a guard that drops a result also tells its caller whether what's on hand is the newest (`gdMake` returns it: `gd.mkDone ===
  gd.mk` for an overtaken build), and the caller draws only then, still doing its own bookkeeping (Read older clears `gd.older`). Test it with the
  answers held and let go in both orders, and look at the page between them (`group_analyzer_check.py` `s_race`). A rule copied from a provider is
  copied with its own numbers (zKillboard's NPC rule counts characters over 3,999,999 as players, not any character): #147. See also #119, #142.

## 205. A plan that takes a piece of the page out names only what it was for

- **What happened (build queue 112, 2026-12-18; found while building, before a check ran):** the System Dossier plan moved the System Analyzer's
  1-72 h line into History's strip ("Past N h"), and the approved mockup hid the line. But the line also carried the rows' failed zKillboard read
  with its Retry (`zkbRetryHtml`), notes on its caps ("counted from the newest 300 of 412", "only reach back 31 h") and, for that note, one more ESI
  read of the oldest killmail listed. Hidden as the mockup did it, a failed read would have left Local's rows without numbers and no word why, and
  the page would still have made a read nobody saw.
- **How it was caught:** reading the line's builder (`saActSummaryHtml`) to take it out, branch by branch, instead of hiding its element.
- **Do this instead:** before taking an element out, read its builder and list every branch it draws and every request made only for it; keep or
  move each one on purpose (here the error and Retry stay as the line's only content, `saActErrHtml`; the caps' notes and the extra read went), and
  say in the pull request what went. Take the code out rather than hiding the element: `check_unused.py` then shows what only it used. See also
  #121, #183, #186.

## 206. A prototype's rule ported into a case the prototype never met

- **What happened (build queue 112 part 2, 2026-12-19; found while writing the check, before any run):** the plan's big-battle summary came from a
  prototype whose battles always ended in 30 quiet minutes. The plan added a second stop, where a busy system's traffic never pauses but the fight's
  people change, and the build added that test to the loop. The prototype's arithmetic after the loop still dated the battle's start by time alone:
  with steady traffic it would have called the start several hundred ordinary kills further back and counted them in the battle.
- **How it was caught:** building the plan's new case into the stand-in (a 200-kill fight in steady traffic) and working out by hand what each probe
  would see before running it.
- **Do this instead:** when a plan extends a prototype's rule, follow every value the rule feeds (here the start time and the count, not only the
  stop) through the new case, and give the new case its own made-up data and a mutant in the check. See also #114, #177.

## 207. A plan's model that leans on a setting the locked port hard-codes

- **What happened (build queue 116, the build review, 2026-12-20):** the plan said each Sleeper's neut ran out when that Sleeper died, written as
  pyfa's own clip model (a clip of its cycles until the kill, a reload longer than the wave), and its prototype passed the neuts that way to a copy
  of `capSimPyfa`. The port runs with pyfa's `reload` off (`const reload = false`, as pyfa's Fit.__runCapSim does by default), and pyfa then clears
  every clip but an injector's (`if not self.reload and not isInjector: clipSize = 0`). So in the prototype every neut ran the whole wave, and the
  numbers the owner judged the mockup by (his own fit among them) came from that harsher model, not the plan's. Nothing failed: the copy did what
  pyfa does with those arguments.
- **How it was caught:** reading the port's own body for each argument the plan's model needs, before building on it.
- **Do this instead:** when a plan's model relies on a locked port (PYFA CORE) doing something with its inputs, find each setting the port fixes
  (here `reload`, the stagger of identical modules, the early stop when stable) and check the model survives each; say in the review which of the
  prototype's figures will move. The fix belongs in the port as pyfa's own option (pyfa has `CapSimulator.reload`), verified against pyfa with it
  on, never as a guess around it. See also #25, #206.

## 208. "Missing" read as 1 turns never into always

- **What happened (build queue 120, the build review, 2026-12-20):** the NPC view's prototype read an EWAR effect's chance with "1 when it isn't there"
  and said a chance only between 0 and 1. A chance of exactly 0 fell through that test and was drawn with no percentage, which on that card means
  "every cycle": 95 NPCs that never scramble or web were shown doing it all the time. CCP's own default for those attributes is 0, not 1. The
  prototype's check drew all 7,481 NPCs and passed: it looked for NaN and "undefined", and compared the numbers only for the 33 Sleepers, none of which has a 0.
- **How it was caught:** counting, over every type, how many had the chance at 0, at 1, between and missing, before building on the table.
- **Do this instead:** for every field with a "not there" case, read the default from CCP's attribute record (`defaultValue`), and give 0, missing and
  the ordinary value each its own words and its own check. Compare every record with sums made from the source by name, not a sample: here
  `npc_view_check.py` takes each effect's range and chance attributes from the effect's own record, so a wrong id or default shows on some NPC. See
  also #63, #35.

## 209. A helper that rebuilds the engine's call by hand drops the options added since

- **What happened (build queue 121, the build review, 2026-12-21):** the fit check's prototype estimated a fit once more with the drugs in its cargo, and
  wrote out `estimateHpAndDps`'s options by hand: fit source, mutated modules, fighters. The page had a fourth, the modules set to "No charge"
  (`unloaded`), so a My Fit with an ancillary repairer emptied by hand took the repair paste in its cargo again as soon as it also carried a drug. It also dropped `inputOwn`, so a charge
  picked from the Charges list read as ammo aboard. The mockup's checks passed: none of their fits had a "No charge" module or a picked charge.
- **How it was caught:** reading the prototype's call beside `recomputeFitWithStates`, the page's own, before building. Its first test cases, on guns and then on a repairer with nothing in the cargo, let the mutant survive:
  `unloaded` only matters where the engine would load the module from the cargo, which reading where the option is used says (LESSON #163).
- **Do this instead:** to estimate a changed copy of a fit, change the input and hand it to the page's own builders (`chgEngineOptions(f, x)`), and keep
  every field of `f` that says what is his own (`inputOwn`). Give the check a fit that uses every option the call carries, compared with the same fit
  without the change. See also #134.

## 210. A saved result is only as good as its list of inputs

- **What happened (build queue 123, 2026-12-21):** saved check results (#200) were tied to one hash of nearly every file, so raising a time limit threw
  away two hours of passes, and four of six deliveries lost a run. The plan to narrow it had three ways to keep a real failure as a pass. Its list of
  files no page check reads held `*.md`, and three page checks read METHODOLOGY.md; the build's own list, written knowing that, still held CNAME, which header_check reads: only the traced run found it. After a page edit it kept the checks outside the edited area, by the
  picker's map: a broken `pdSize` (the dossier's) failed sa_size_check, a System Analyzer check that would have been kept; 27 phone-width lines mapped to nothing;
  a broken `dmgPoint` kept the chain that tests it. And the runner of #200 itself counted passes from before an edit made while it ran.
- **How it was caught:** the owner's queue note, "look for any way a real failure could be kept as a pass", and breaking the page on purpose in a copy and
  running a check the plan would have kept. Reading the plan alone had passed it.
- **Do this instead:** (1) prove what a check depends on by watching it (`strace`: `opened`, `traced`), again whenever its code, a helper or the list
  could have changed, and fail it when it opened something left out; an unknown file counts. (2) A map of which area an edit is in says who owns the code,
  not who uses it: 2,252 of the page's 2,406 area functions are reached from shared code. Use it to choose what runs first, never what may be skipped in a
  full run. (3) Things that aren't what was tested (time limits, words, the runner's own text) stay out of the hash; the code that decides what a pass is goes in.
  (4) Compare the inputs again at the end: a change in the middle is not a pass. See also #149, #166.

## 211. A cost that should be zero most of the time needs a case where it is zero

- **What happened (build queue 122, the build review, 2026-12-21):** the Sites guide's mockup counted your smartbombs on the capacitor "for as long as they run", and its
  code had them running whenever the fit had one, also in waves with no ship in their reach. Three made-up Paladins got another result in 11 to 16 of 48 sites, one of them
  "breaks" in a site it holds. The same mockup charged every ammo the loaded one's capacitor (25% more for Conflagration), and "at most 24 orders a wave" was measured on
  sites up to C5: a C6 wave has 5,040, two seconds with the page frozen. The mockup's own checks and pictures passed: each used the fits and sites it was made for.
- **How it was caught:** running the same fit with and without a smartbomb over every site in the data file, and asking where a wave with nothing in reach had changed; the
  slowest site of the whole file, not the usual ones.
- **Do this instead:** for a term that switches on and off, give the check a case where it must be exactly zero (here: the capacitor untouched with nothing in reach) beside
  the one where it works, each with its mutant. Before trusting "at most N" or "takes M ms", take the maximum over every record the page can show. See also #163, #165.

## 212. The longest job, started late, never fits

- **What happened (build queue 124, 2026-12-22):** the check runner starts a page check only when its whole time limit still fits the part of the run, and took them by
  name. `wormhole_mass_check` (limit 60 minutes) came near the end of the alphabet, so in 122's run it was skipped in two parts and then ran alone in a third: 227 minutes
  with half an hour of the second part unused; the same checks took 137 in the new order. The pyfa chain, one process on two cores, ran alone for 45 of them.
  The same run had seven checks that failed under load and passed later. Why was lost: a check that passes in a later part had lost its first answer, so
  the cause couldn't be looked for. Run again under load, one showed it: `fleet_vs_check` asked how much of a 3-second pause was left after opening a second tab.
- **How it was caught:** the owner asked what a delivery's changes had cost; then a model of the run (each check's own time, two cores) that gave 122's three parts within
  a few minutes, so other orders could be compared before building one.
- **Do this instead:** where work starts only if it surely ends in time, start the longest first. Before adding order or machines, look for what leaves a core idle.
  Save what a failure said with the failure, not with the final verdict. A check about something kept compares the thing kept (when the pause ends), never the time left.
  See also #115, #200.

## 213. A made-up entry in a check doesn't show that the real one has the field

- **What happened (live from build queue 116, 2026-12-20, to 133, 2026-12-27):** the Sites guide's "turn one repairer off for the neuts" never worked for anyone. It looks up a
  repairer's capacitor by its `moduleId`; the page's own builder of those entries (`ttkLocalReps`) copied the layer, rate, name and count and left the id out, so the search found
  nothing and the guide said "Breaks" where the fit holds. The check passed all along: its case handed in a repairer written by hand, with the id.
- **How it was caught:** planning the Drifter, whose neuts make that rule the whole answer: the owner's own way of fighting it came out as a loss, so the rule was run on a pasted fit.
- **Do this instead:** when a function reads a field of something another function builds, at least one case goes through the real builder (a pasted fit, the parser, the engine), and
  its mutant drops the field there. Keep the made-up entry for the arithmetic. See also #37, #211.

## 214. A size that never changed starts to change

- **What happened (build queue 143, 2027-01-01, before delivery):** both maps were made to fill what the header, the amber bar and the footer leave, so a line coming or going
  in the bar now changes a map's height. Until then only the window's width did, and Intel's map answered a new size by laying itself out again and going back to its start view.
  So every line in the bar would have thrown away where you had zoomed and dragged to. In the same change the label on the map was written only while it could be seen
  (`offsetParent`), to save work; an empty label takes no room, so once emptied it never counted as seen and stayed empty for good.
- **How it was caught:** the first by a check that looked for a picked system in the middle of the map while a line in the strip went away; the second by setting every state one after another on one
  page, not each on a fresh one.
- **Do this instead:** when something starts to depend on a size that used to be fixed, list what runs when it changes and what each of them forgets; keep what the user set (here
  `itMapHold`, `itMapHeld`). A guard for "can't be seen" asks about the container, never about the element it is about to fill. Walk a page through its states in a row, and back.
  See also #120, #176.
