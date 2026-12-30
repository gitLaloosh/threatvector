"""The Wormholes tab's Mass panel: crit or roll a hole (build queue 070; Project doc roadmap/hole-mass-plan.md, mockup Claude outputs/
hole_mass_mockup.html; the owner: "build a button into the wormhole map that lets you calculate how to crit or roll a hole. ... we want simple,
clear steps that will allow you to quickly identify how best to reach the hole state that is desired."), and the + Add form's Linked to after an
Add (070; the owner's bug: "\"add\" system button in map defaults to no connection.", then "go with option A").

CCP's wormhole systems from the page's own tables; ESI answered from pyfa's SDE copy (esi_from_sde, PYFA_SRC); made-up saved fits. Checks:
  * the steps, replayed against holes the answers allow (the page's own hmNext / hmApply; each ship of a group jumps lightest first and the hole
    closes behind the ship whose jump empties it): over 60 holes, Crit it never shows a step marked safe that could close the hole; over 60 holes
    and both finish sides, Roll it never shows a step marked safe that leaves anyone on the wrong side; B274 fresh with one 100,000 / 150,000 t
    ship at 1.8, 2.0 and 2.2 million follows the steps with nobody stranded after safe steps;
  * the risk shown is the share of the holes still possible (boxes that could have that little left, counted here one by one); a seeded run
    of 300;
  * polarization: a ship that jumped the same way under 5 minutes ago waits (or a free group goes); the finisher stays home until less than
    10% while a safe step without it exists, and is the step, alone, when only it has a safe trip (080); an answer no hole fits starts over;
    groups are counted ("Megathron ×2") and the step says who goes last when it can close the hole; finishing on the other side, the first
    jump is "in";
  * saved fits' masses from the page's fit maths: a Higgs Anchor doubles the hull, a 100MN MWD adds 50,000 t before it, the ZPME mode is
    the fit with the ZPME running (x0.2); a typed hull is its mass plus a MWD of its size, marked "hull only"; a ship over the hole's mass per
    jump is marked; a hole that regains its mass gives no steps;
  * the panel: opened from the toolbar on the system in focus, the hole from its connection, K162 asks for the far side's type (its list
    without K162); answers set the connection's Mass and Undo puts it back (off before the first answer); Start over asks while jumps were made
    (Keep going keeps them) and returns with It says now = the last answer; It's gone asks before removing the connection; the ship rows and
    the Finisher tick are kept after a reload (tvWhMass);
  * a safe plan that is slow (Megathron and Heron on a D382 at less than 50%: the Heron's small trips) offers the faster jump beside it with its
    odds and its own estimate, never chosen by itself; pressed, that step is the faster one with "Back to the safe way", and the step after an
    answer is chosen as before; the estimate counts a minute a step plus the 5-minute polarization waits (a Heron alone: 2 steps per 5 minutes);
  * + Add's Linked to: with you on the map, a system selected, both, neither; after an Add the list is built again (from an empty map the
    second system is linked to the first);
  * on an empty map the steps say "here → the other side", never "null";
  * a phone (390 px): the toolbar's controls 44 x 44 without overlapping each other or the rail, the panel without sideways scroll, the
    answers 44 px tall;
  * 072 (Project doc roadmap/hole-mass-runs-plan.md): the odds split in two (stuck + gone, not crit = 070's number for every step, Roll never
    "gone, not crit", the words name the far side), Crit picks the least stuck, the safe mass (Crit out Rmin / 2, Roll out Rmin, none coming in),
    a saved run's Send X instead (072 to 078) replayed, freeing only that finisher, Carry on never matches a lost ship; + Finisher (its side, Add off
    until its masses, the log, Undo), Change → + Ship asks its side and Undo goes back past Carry on with the rows, 5 ships at most; saved runs
    (replay = live, a reload resumes the same step, two at once, Open, Delete asks, WH-01 when the browser refuses with the box in view, deleting
    another run saves this one, a finished run stays); "mass mass" never in the connection list; a ship lost (alone on the finish side, part way
    through a group step on the far side with its pod coming home, the last of a part step, every ship, the finisher, a replacement on the far
    side); the five buttons inside the panel at 1440 and 390 px; the redraw with 5 ships and 3 finishers is printed (TIME);
  * 078 (Project doc roadmap/mass-redesign-plan.md, layout F): the pinned line is Undo and More… (the shared menu; + Finisher, Ship lost, Change,
    Start over and Saved runs from it, the panel staying open under a real press); the setup's segments in the gauge's order and colours, the
    Finisher chip, the estimate; at every step of a run the gauge's rows (Return when the step comes back), Now inside the section Show Info said
    (also on holes of other sizes), the sections 10/40/50% wide, the Gone line red exactly when the jump can close the hole; the status line;
    the answers Gone, < 10%, < 50%, > 50% in their colours with the next jump or "not expected" under each; the tags; a slow safe plan's two way
    cards (nothing nested, the one in use pressed, the other picks), the faster one only when it is faster (D16); "> 50%" cyan in the
    connection list (D17); a phone: the sheet 90% during a run, 44 px;
  * 080 (Project doc roadmap/mass-finisher-fix-plan.md): Crit with a finisher (two Megathrons and an Onyx-like finisher), every hole of a fresh B274
    and of a D382 at less than 50%, taking the steps shown: every run ends crit; when only a step with the finisher is safe it is that finisher alone
    (D1; with two, one, the heavier, D2), it stays a finisher (D3) and the faster way beside it never sends a kept finisher (D6, also over 100
    U210 holes); the Details say nothing of it being kept (D7);
  * 081 (Project doc roadmap/mass-lookahead-plan.md, the look a step ahead, hmPick): with four Megathrons and an Onyx on a U210 (3,000,000 t) Roll,
    the holes where a worst-time-only look-ahead stranded (2,766,900 t) and where the plain rule meets "No safe step left" (2,928,600 t) both roll;
    over sweeps (B274 and U210, Roll and Crit) no more failures and no slower worst or mean than hmNext's steps, a gain where the research found one,
    every safe step still safe and every risky one unchanged; the "then" lines are the step shown after that answer and get filled in after the draw;
    a reload shows the same step; a wait's end works the step out again; budget 0 is hmNext; identical ships merged, polarization kept apart (D4);
    the scoring time never past a running wait (D8); never more finishers (D9); decision times printed (TIME);
  * 082 (Project doc roadmap/mass-delete-run-plan.md): More… › Delete this run during a run asks in the pinned line (at 1440 and at 390 px; on a
    phone with the steps scrolled both it and Start over? inside the pinned line and in view, 44 px, no sideways scroll); Keep it keeps the run open; Start over? and the delete question take each other's place; with Saved runs open
    one question, at the top, from More… and from the open run's own row (which clears Start over? too); Change ships or goal drops a waiting
    delete question; Delete removes the run and shows the setup;
  * 085 (Project doc roadmap/mass-done-plan.md): a finished run's Done (the one main action), Pin and Delete this run; Done closes it (kept,
    ships kept, "Pick a hole", no Type box, Show the steps off, focus on the picker, Saved runs folded), More… says Done, the panel opened again
    ends "Pick a hole"; pins stored and kept through a save (one set in another tab too), Unpin removes the key; Pinned (n) by type then newest,
    Other runs newest first, no headings without pins; rows unfold their result and steps without opening the run; 390 px: 44 px, no sideways scroll;
  * 088 (Project doc roadmap/mass-saved-runs-plan.md, mockup Claude outputs/saved_runs_mockup.html): More… went, so the cases above reach its items
    by name (the pinned line's icons, the Saved runs tab, Done and Delete this run at the bottom) and Saved runs through its bar; the two tabs (New
    run / This run, also while a run is changed, the count, ←/→); the icons during a run and on a finished run, disabled and cyan states; Redo (Undo ×2
    then Redo ×2 back exactly, + Finisher's row back, off after a new answer, a Gone asked again, none on a new run with the same id); Done under a
    run under way (kept unchanged and closed, New run, not opened again by itself, Open carries it on); the end card's pin; the Saved runs list
    (sections fold, rows' steps, home side and pin mark, the chevron, picking by click, Ctrl, Space, select-all and a tap, Shift+click ranges
    in the shown order and Ctrl+Shift (build queue 091, D12; the owner: "yes"), the bar's Open, Pin /
    Unpin and Delete with its question); 390 px: 44 px, no sideways scroll;
  * mutants; no page errors.
"""
import sys, os, json, tempfile, re
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path.insert(0, HERE)
from esi_from_sde import handle as esi_handle
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails += 1

# made-up saved fits (their masses are worked out by the page from CCP's data)
FITS = {'v': 2, 'inUse': 'mf1', 'use': False, 'fits': [
    {'v': 1, 'id': 'mf1', 'shipName': 'Megathron', 'fitName': 'Rolling Higgs', 'savedAt': '2026-11-20T00:00:03Z',
     'eft': '[Megathron, Rolling Higgs]\nDamage Control II\n\n500MN Microwarpdrive II\n\nSalvager I\n\nLarge Higgs Anchor I\n'},
    {'v': 1, 'id': 'mf2', 'shipName': 'Phobos', 'fitName': 'Roller', 'savedAt': '2026-11-20T00:00:02Z',
     'eft': '[Phobos, Roller]\nDamage Control II\n\n50MN Microwarpdrive II\n\nZero-Point Mass Entangler\n\nMedium Higgs Anchor I\n'},
    {'v': 1, 'id': 'mf3', 'shipName': 'Heron', 'fitName': 'Light trip', 'savedAt': '2026-11-20T00:00:01Z',
     'eft': '[Heron, Light trip]\nDamage Control II\n\n5MN Microwarpdrive II\n\nSalvager I\n'}]}
# a chain: A (where you are) - Rens through a B274 seen from A, A - C a K162 (far side not known), A - D a D382 at less than 50%
SEED = """() => { const T = whTable(), J = T.names.filter(n => /^J\\d{6}$/.test(n)), [a, c, d] = [120, 480, 777].map(i => whIdOf(J[i])), rens = 30002510;
  const t0 = Date.now() - 3600e3; whSeen(a, t0, false); for(const id of [rens, c, d]) whAddSys(id);
  const l1 = whAddLink(a, rens); whEndSet(l1, a, 'ABC-123', 'B274'); const l2 = whAddLink(a, c); whEndSet(l2, a, 'KKK-162', 'K162');
  const l3 = whAddLink(a, d); whEndSet(l3, a, 'DDD-382', 'D382'); l3.mass = 'reduced';
  whSave(); whEndSave(); whState().drawKey = ''; whSelect(a); return {a, c, d, rens, names: {a: whName(a), c: whName(c), d: whName(d)}}; }"""
# the steps replayed against one true hole (total M, left R): marks every step shown as safe that strands someone (Roll it) or closes the
# hole (Crit it); each ship of a group jumps lightest first, the one whose jump empties it goes through
REPLAY = """([code, st, goal, fin, ships, M, R0, maxSteps]) => {
  const h = hmHole(code), pl = {H: h, M0: h.M0, goal, fin, here: 'A', there: 'B', ships: ships.map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})),
    P: hmPoss(h.M0, st), obs: st, hist: [], done: '', reset: false, finOk: false};
  let R = R0, now = Date.now(), bad = [], n = 0, end = '', outSafe = false;
  // a fresh hole: the answers pin its total to [Mlo, Mhi] exactly (Show Info's words of what's left over the total, everything through so far T)
  let Mlo = 0.9 * h.M0, Mhi = 1.1 * h.M0, T = 0; const BAND = {stable: [0.5, 1], reduced: [0.1, 0.5], critical: [0, 0.1]};
  for(; n < maxSteps; n++){
    const s = hmNext(pl, now); if(!s){ end = pl.done; break; } if(s.none){ end = 'none'; break; }
    const offs = pl.ships.some(sh => sh.at !== pl.fin);   // ships that went out on a safe step must have a safe way back
    if(offs && outSafe && s.risk > 0) bad.push(`step ${n + 1} (${hmShortTxt(pl, s)}): no safe way back after a safe trip out (risk ${s.risk.toFixed(3)}, M ${Math.round(M)})`);
    if(s.risk >= 0.99){ end = 'stuck'; break; }
    if(!offs) outSafe = s.risk === 0;
    if(st === 'fresh' && s.risk === 0 && s.need >= Mlo - T - 1e-6) bad.push(`step ${n + 1} (${hmShortTxt(pl, s)}) marked safe needs ${Math.round(s.need)} t, a hole the answers allow has ${Math.round(Mlo - T)} t left`);
    const safe = s.risk === 0; let closed = false, after = [];
    for(const x of s.g){ if(closed){ after.push(x.i); continue; } R -= x.mo.m; if(R <= 0) closed = true; }
    if(closed){
      for(const x of s.g) if(!after.includes(x.i)){ const sh = pl.ships[x.i]; sh.at = sh.at === 'this' ? 'other' : 'this'; }
      const off = pl.ships.filter(sh => sh.at !== pl.fin).length;
      if(safe && (goal === 'crit' || off)) bad.push(`step ${n + 1} (${hmShortTxt(pl, s)}) marked safe closed the hole (M ${Math.round(M)}, ${off} stranded)`);
      end = off ? 'stranded' : 'closed'; break;
    }
    const said = hmSt(M, R); T += s.m;
    if(st === 'fresh'){ const b = BAND[said]; Mlo = Math.max(Mlo, T / (1 - b[0])); if(b[1] < 1) Mhi = Math.min(Mhi, T / (1 - b[1])); }
    now = Math.max(now, s.wait) + 60e3; hmApply(pl, s, said, now); if(pl.done){ end = pl.done; break; }
  }
  return {bad, end, n}; }"""
SHIPS = {'mega': {'name': 'Megathron', 'label': 'Megathron', 'modes': [{'k': 'hot', 'lab': 'MWD on', 'm': 296800}, {'k': 'cold', 'lab': 'prop off', 'm': 196800}]},
         'phobos': {'name': 'Phobos', 'label': 'Phobos', 'modes': [{'k': 'hot', 'lab': 'MWD on', 'm': 38000}, {'k': 'cold', 'lab': 'prop off', 'm': 28000}, {'k': 'zpme', 'lab': 'ZPME on', 'm': 5600}]},
         'heron': {'name': 'Heron', 'label': 'Heron', 'modes': [{'k': 'hot', 'lab': 'MWD on', 'm': 1650}, {'k': 'cold', 'lab': 'prop off', 'm': 1150}]},
         'bs': {'name': 'Battleship', 'label': 'Battleship', 'modes': [{'k': 'hot', 'lab': 'MWD on', 'm': 150000}, {'k': 'cold', 'lab': 'prop off', 'm': 100000}]},
         # 080: a light finisher with a ZPME (made-up masses, the size of the research session's)
         'onyx': {'name': 'Onyx', 'label': 'Onyx', 'modes': [{'k': 'hot', 'lab': 'MWD on', 'm': 130800}, {'k': 'cold', 'lab': 'prop off', 'm': 30800}, {'k': 'zpme', 'lab': 'ZPME on', 'm': 50}]}}

def route(ctx):
    def h(r):
        u = r.request.url
        if u.startswith('file:'): return r.continue_()
        if u.startswith('https://esi.evetech.net/'): return esi_handle(r)
        return r.abort()
    ctx.route('**/*', h)

def start(b, html, w, errs, h=900, touch=False, fits=True):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch)
    route(ctx)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + html); pg.evaluate("([f]) => { localStorage.clear(); if(f) localStorage.setItem('dscanMyShips', JSON.stringify(f)); }", [FITS if fits else None])
    pg.reload(); pg.wait_for_timeout(300); pg.evaluate("switchTab('wh')"); pg.wait_for_timeout(200)
    return ctx, pg

def wait_masses(pg, n, timeout=60000):
    pg.wait_for_function("(n) => { const ls = [...document.querySelectorAll('.hm-pop .hm-m')]; return ls.length >= n && ls.slice(0, n).every(e => e.textContent.trim() && !/working out/.test(e.textContent)); }", arg=n, timeout=timeout)
    return pg.evaluate("() => [...document.querySelectorAll('.hm-pop .hm-m')].map(e => e.textContent.trim())")

def pop_text(pg): return pg.evaluate("() => { const p = document.querySelector('.wh-pop[data-pop=\"mass\"]'); return p && !p.hidden ? p.textContent : null; }")
def link_mass(pg, a, o): return pg.evaluate("([a, o]) => { const s = JSON.parse(localStorage.getItem('tvWhChain') || '{}'); const l = (s.links || []).find(l => (l.a === a && l.b === o) || (l.a === o && l.b === a)); return l ? (l.mass || '') : null; }", [a, o])

# ---- 072 (Project doc roadmap/hole-mass-runs-plan.md): the odds split, stuck first, the safe mass, a finisher freed per ship, Carry on's match
SPLIT = """([sets]) => {
  const res = {bad: [], both: 0, colOnly: 0, n: 0}, lightest = (x) => Math.min(...x.modes.map(m => m.m));
  for(const ships of sets) for(const goal of ['crit', 'roll']) for(const code of ['B274', 'D382']) for(const st0 of ['fresh', 'stable', 'reduced']) for(const f of [0.92, 1.0, 1.08]){
    const h = hmHole(code), pl = {H: h, M0: h.M0, goal, fin: 'this', here: 'A', there: 'B', ships: ships.map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})),
      P: hmPoss(h.M0, st0), obs: st0, hist: [], done: '', reset: false, free: [], part: null};
    const M = h.M0 * f; let R = st0 === 'fresh' ? M : st0 === 'stable' ? M * 0.75 : M * 0.3, now = Date.now();
    for(let k = 0; k < 40; k++){
      const s = hmNext(pl, now); if(!s || s.none) break; res.n++;
      if(Math.abs(s.stuck + s.col - s.risk) > 1e-12) res.bad.push(`${goal} ${code}: stuck ${s.stuck} + gone ${s.col} isn't the risk ${s.risk}`);
      if(goal === 'roll' && s.col) res.bad.push(`roll ${code}: a "gone, not crit" part (${s.col})`);
      const g = s.g, m = s.m; let old;   // 070's number, worked out here
      if(s.home){ const back = g.map(x => lightest(pl.ships[x.i])); old = hmShare(pl.P, m + back.reduce((a, b) => a + b, 0) - (goal === 'roll' ? Math.max(...back) : 0)); }
      else { const offs = pl.ships.filter(x => x.at !== pl.fin).length, pre = m - Math.max(...g.map(x => x.mo.m)); old = hmShare(pl.P, g.length === offs && goal === 'roll' ? pre : m); }
      if(Math.abs(old - s.risk) > 1e-12) res.bad.push(`${goal} ${code}: the risk ${s.risk} isn't 070's ${old}`);
      if(goal === 'crit' && s.stuck > 0 && s.col > 0) res.both++;
      if(goal === 'crit' && !s.stuck && s.col > 0){ res.colOnly++; if(!/^no one can be left behind, but /.test(hmRiskWords(pl, s))) res.bad.push('only the collapse can happen, words: ' + hmRiskWords(pl, s)); }
      if(s.stuck > 0 && !hmRiskWords(pl, s).includes('stuck in B')) res.bad.push('the words don\\'t name the far side: ' + hmRiskWords(pl, s));
      if(s.risk >= 0.99) break;
      let closed = false; for(const x of g){ R -= x.mo.m; if(R <= 0){ closed = true; break; } } if(closed) break;
      now = Math.max(now, s.wait) + 60e3; hmApply(pl, s, hmSt(M, R), now); if(pl.done) break;
    }
  }
  return res; }"""
# the pick in Crit: with no safe group, the least stuck one (worked out here from every group). For the main pick that is also the least risk (the
# lightest ship cold alone has both the least total and the least stuck: found at the build), so the case where they differ is the faster offer
# beside a slow safe plan (FASTSTUCK)
STUCK = """([sets]) => {
  const res = {bad: [], n: 0, differ: 0}, lightest = (x) => Math.min(...x.modes.map(m => m.m));
  for(const ships of sets) for(const code of ['D382', 'B274']) for(const f of [0.9, 0.95, 1.0, 1.05, 1.1]){
    const h = hmHole(code), pl = {H: h, M0: h.M0, goal: 'crit', fin: 'this', here: 'A', there: 'B', ships: ships.map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})),
      P: hmPoss(h.M0, 'reduced'), obs: 'reduced', hist: [], done: '', reset: false, free: [], part: null};
    const M = h.M0 * f; let R = M * 0.35, now = Date.now();
    for(let k = 0; k < 30; k++){
      const s = hmNext(pl, now); if(!s || s.none || s.risk >= 0.99) break;
      if(s.home && s.risk > 0){
        const S = pl.ships, C = [], idx = S.map((x, i) => i);
        for(let mask = 1; mask < (1 << S.length); mask++){ const ii = idx.filter(i => mask & (1 << i)); let gs = [[]]; for(const i of ii) gs = gs.flatMap(c => S[i].modes.map(mo => c.concat([{i, mo}])));
          for(const g of gs){ const back = g.map(x => lightest(S[x.i])), m = g.reduce((a, x) => a + x.mo.m, 0), all = m + back.reduce((a, b) => a + b, 0), mb = Math.max(...back); C.push({risk: hmShare(pl.P, all), stuck: hmShare(pl.P, all - mb)}); } }
        if(!C.some(c => c.risk === 0)){ res.n++; const ms = Math.min(...C.map(c => c.stuck)), mr = Math.min(...C.map(c => c.risk)), lr = C.filter(c => c.risk === mr);
          if(s.stuck > ms + 1e-12) res.bad.push(`crit ${code}: the step is ${s.stuck} stuck, ${ms} was possible (risk ${s.risk})`); }
      }
      let closed = false; for(const x of s.g){ R -= x.mo.m; if(R <= 0){ closed = true; break; } } if(closed) break;
      now = Math.max(now, s.wait) + 60e3; hmApply(pl, s, hmSt(M, R), now); if(pl.done) break;
    }
  }
  return res; }"""
# made-up ships on an N766 at less than 50%: the least stuck faster jump (196,800 t: 0.77% stuck, 25% in all), not the least risk (190,000 t: 0.86%
# stuck, 13% in all)
FASTSTUCK = """() => { const mk = (n, h, c, z) => ({name: n, label: n, modes: [{k: 'hot', lab: 'MWD on', m: h}, {k: 'cold', lab: 'prop off', m: c}].concat(z ? [{k: 'zpme', lab: 'ZPME on', m: z}] : [])});
  const h = hmHole('N766'), ships = [mk('Hauler', 90000, 40000, 8000), mk('Megathron', 296800, 196800), mk('Brick', 200000, 100000)];
  const pl = {H: h, M0: h.M0, goal: 'crit', fin: 'this', here: 'A', there: 'B', ships: ships.map(x => ({...x, modes: x.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, 'reduced'), obs: 'reduced', hist: [], done: '', reset: false, free: [], part: null};
  const st = hmNext(pl, Date.now()); return st && st.fast ? [st.fast.m, st.fast.stuck, st.fast.risk] : null; }"""
# the safe mass: Crit out Rmin / 2, Roll out Rmin (rounded down to 100 t), coming in no sentence; 080: the finisher that alone is safe is the step,
# and the Details don't say it's kept (D7)
SAFE = """([mega, phobos, heron]) => {
  const res = [], mk = (code, st, goal, ships) => { const h = hmHole(code); return {H: h, M0: h.M0, goal, fin: 'this', here: 'A', there: 'B', ships: ships.map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, st), obs: st, hist: [], done: '', reset: false, free: [], part: null}; };
  for(const goal of ['crit', 'roll']) for(const code of ['D382', 'B274']){
    const pl = mk(code, 'reduced', goal, [mega]), s = hmNext(pl, Date.now()); if(!s || !(s.risk > 0)) continue;
    const want = Math.max(0, Math.floor((goal === 'crit' ? hmLo(pl.P[0]) / 2 : hmLo(pl.P[0])) / 100) * 100);
    res.push({goal, code, safe: s.safe, want, home: s.home, txt: hmSafeTxt(pl, s)});
    const q = mk(code, 'critical', goal, [mega]); q.ships[0].at = 'other'; const c = hmNext(q, Date.now()); if(c && !c.none) res.push({goal, code, in: true, txt: hmSafeTxt(q, c), home: c.home});
  }
  const pf = mk('D382', 'reduced', 'crit', [mega, {...heron, fin: true}]), sf = hmNext(pf, Date.now()), div = document.createElement('div'); div.innerHTML = hmDetHtml(pf, sf, {det: true}, 'Details');
  res.push({fin: true, alone: sf.risk === 0 && sf.g.length === 1 && !!pf.ships[sf.g[0].i].fin, txt: div.textContent});
  return res; }"""
# two finishers, everything else risky: one goes, the heavier (080 D2); a saved run of the older page with a Send X instead ({t: 'free'}) still
# replays and frees only that one (a log entry replayed by hmRunPl, as the panel does)
FREE = """([mega, phobos, heron]) => {
  const ships = [mega, {...phobos, fin: true}, {...heron, fin: true}].map(s => hmRunShip(s));
  const run = {code: 'D382', st0: 'reduced', goal: 'roll', fin: 'this', here: {id: 1, name: 'A'}, there: {id: 2, name: 'B'}, ships, log: []};
  const p0 = hmRunPl(run), s0 = hmNext(p0, Date.now());
  run.log.push({t: 'free', i: 2}); const p1 = hmRunPl(run), s1 = hmNext(p1, Date.now());
  return {risk: s0.risk, first: s0.g.map(x => x.i), after: s1 && s1.g ? s1.g.map(x => x.i) : null, free: p1.free}; }"""
# Carry on matches a kept ship by its label, never a lost one: two Megathrons, the second out; the first lost; carried on with one Megathron
CARRY = """([mega]) => {
  const run = {code: 'B274', st0: 'fresh', goal: 'roll', fin: 'this', here: {id: 1, name: 'A'}, there: {id: 2, name: 'B'}, ships: [hmRunShip(mega), hmRunShip(mega)], log: [
    {t: 's', g: [[1, 'cold']], d: 'out', a: 'stable', at: Date.now() - 60e3}, {t: 'lost', i: 0, at: Date.now()}, {t: 'carry', ships: [hmRunShip(mega)], rows0: []}]};
  const pl = hmRunPl(run); return pl.ships.filter(s => !s.lost).map(s => [s.at, s.last.out > 0]); }"""

def calc072(pg, out):
    sp = pg.evaluate(SPLIT, [[[SHIPS['mega']], [SHIPS['mega'], SHIPS['mega']], [SHIPS['mega'], SHIPS['phobos'], SHIPS['heron']]]])
    if sp['bad']: out.append(f'the odds split: {sp["bad"][0]} ({len(sp["bad"])} in all)')
    if not sp['both']: out.append(f'no Crit step with both a stuck and a "gone, not crit" part in {sp["n"]} steps')
    if not sp['colOnly']: out.append(f'no Crit step where only the collapse can happen in {sp["n"]} steps')
    sk = pg.evaluate(STUCK, [[[SHIPS['mega'], SHIPS['phobos']], [SHIPS['mega'], SHIPS['bs']], [SHIPS['bs'], SHIPS['phobos'], SHIPS['heron']]]])
    if sk['bad']: out.append(f'stuck first: {sk["bad"][0]} ({len(sk["bad"])} in all)')
    if not sk['n']: out.append('stuck first: no risky position to check')
    fs = pg.evaluate(FASTSTUCK)
    if not fs or abs(fs[0] - 196800) > 1 or fs[1] > 0.0078 or fs[2] < 0.24: out.append(f'the faster offer isn\'t the least stuck (Hauler, Megathron, Brick on an N766 at less than 50%): {fs}')
    for r in pg.evaluate(SAFE, [SHIPS['mega'], SHIPS['phobos'], SHIPS['heron']]):
        if r.get('fin'):
            if not r['alone']: out.append('080 D1: Crit, D382 at less than 50%, Megathron and a Heron finisher: the step isn\'t the Heron alone')
            if 'kept for the end' in r['txt'] or 'No ship is light enough' in r['txt']: out.append(f'080 D7: the Details beside the finisher\'s step: {r["txt"][:200]!r}')
        elif r.get('in'):
            if r['txt']: out.append(f'{r["goal"]} {r["code"]} coming in has a safe-mass sentence: {r["txt"]!r}')
        elif r['safe'] != r['want'] or not r['home']: out.append(f'{r["goal"]} {r["code"]} out: the safe mass is {r["safe"]}, want {r["want"]}')
    fr = pg.evaluate(FREE, [SHIPS['mega'], SHIPS['phobos'], SHIPS['heron']])
    if fr['risk'] != 0 or fr['first'] != [1]: out.append(f'080 D2: two finishers, everything else risky: the step isn\'t the heavier finisher alone (risk {fr["risk"]}, {fr["first"]})')
    if fr['free'] != [2] or not fr['after'] or 2 not in fr['after'] or 1 in fr['after']: out.append(f'a saved run\'s Send X instead frees only that finisher: the next step is {fr["after"]} (free {fr["free"]})')
    ca = pg.evaluate(CARRY, [SHIPS['mega']])
    if ca != [['other', True]]: out.append(f'Carry on matched a kept Megathron to the lost one: {ca}')

# ---- 080 (Project doc roadmap/mass-finisher-fix-plan.md): the finisher is sent when it's the only safe step
# D1/D2/D6 at the first step of a D382 at less than 50%, Crit: one finisher and two
STEP080 = """([mega, onyx]) => { const h = hmHole('D382'), mk = (ships) => ({H: h, M0: h.M0, goal: 'crit', fin: 'this', here: 'A', there: 'B',
    ships: ships.map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, 'reduced'), obs: 'reduced', hist: [], done: '', reset: false, free: [], part: null});
  const one = (pl) => { const st = hmNext(pl, Date.now()), kept = (i) => pl.ships[i].fin && !(pl.free || []).includes(i);
    return {risk: st.risk, g: st.g.map(x => [x.i, kept(x.i)]), fast: st.fast ? st.fast.g.map(x => [x.i, kept(x.i)]) : null, st}; };
  const a = one(mk([mega, mega, {...onyx, fin: true}])), b = one(mk([mega, {...onyx, fin: true}, {...onyx, fin: true}]));
  // D3: sent this way it stays a finisher
  const p = mk([mega, mega, {...onyx, fin: true}]), s = hmNext(p, Date.now()); hmApply(p, s, 'reduced', Date.now());
  return {a: {risk: a.risk, g: a.g, fast: a.fast}, b: {risk: b.risk, g: b.g, fast: b.fast}, free: p.free, fin: p.ships[2].fin}; }"""
# D6 over many holes: a fresh U210 (3,000,000 t, 375,000 t a jump), Crit, two Megathrons and an Onyx finisher, taking the steps shown: no faster way sends a kept finisher
# (before less than 10%, where 072 already lets the finisher go)
FAST080 = """([mega, onyx]) => { const h = hmHole('U210'); let bad = 0, steps = 0, first = null;
  for(let k = 0; k < 100; k++){ const M = h.M0 * (0.9005 + 0.002 * k), pl = {H: h, M0: h.M0, goal: 'crit', fin: 'this', here: 'A', there: 'B',
      ships: [mega, mega, {...onyx, fin: true}].map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, 'fresh'), obs: 'fresh', hist: [], done: '', reset: false, free: [], part: null};
    let R = M, now = Date.now();
    for(let n = 0; n < 80; n++){ const s = hmNext(pl, now); if(!s || s.none || s.risk >= 0.99) break; steps++;
      if(pl.obs !== 'critical' && s.fast && s.fast.g.some(x => pl.ships[x.i].fin && !(pl.free || []).includes(x.i))){ bad++; if(!first) first = `hole ${Math.round(M)}, step ${n + 1}: faster ${hmShortTxt(pl, s.fast)}`; }
      R -= s.m; if(R <= 0) break; now = Math.max(now, s.wait) + 60e3; hmApply(pl, s, hmSt(M, R), now); if(pl.done) break; } }
  return {bad, steps, first}; }"""

def calc080(pg, out):
    fin =[dict(SHIPS['mega']), dict(SHIPS['mega']), dict(SHIPS['onyx'], fin=True)]
    # every run ends crit: a fresh B274 (60 holes) and a D382 at less than 50% (60 holes x 3 amounts left)
    ends, bad = {}, []
    for f in [0.9 + 0.2 * i / 59 for i in range(60)]:
        M = 2000000 * f
        runs = [('B274', 'fresh', M)] + [('D382', 'reduced', M * x) for x in (0.15, 0.3, 0.45)]
        for code, st, R0 in runs:
            r = pg.evaluate(REPLAY, [code, st, 'crit', 'this', fin, M, R0, 120])
            ends[r['end']] = ends.get(r['end'], 0) + 1; bad += r['bad']
            if r['end'] != 'crit' and len(bad) < 3: bad.append(f'{code} {st}, hole {M:.0f}, {R0:.0f} left: the run ended "{r["end"]}" after {r["n"]} steps')
    if bad or set(ends) != {'crit'}: out.append(f'080 D1: Crit with a finisher, taking the steps shown: {ends}; {bad[0] if bad else ""}')
    s = pg.evaluate(STEP080, [SHIPS['mega'], SHIPS['onyx']])
    if s['a']['risk'] != 0 or s['a']['g'] != [[2, True]]: out.append(f'080 D1: only the finisher is safe: the step isn\'t the Onyx alone ({s["a"]})')
    if not s['a']['fast'] or any(k for i, k in s['a']['fast']): out.append(f'080 D6: the faster way beside the finisher\'s step: {s["a"]["fast"]}')
    if s['b']['risk'] != 0 or len(s['b']['g']) != 1 or not s['b']['g'][0][1]: out.append(f'080 D2: two finishers, only they are safe: the step isn\'t one of them alone ({s["b"]})')
    if s['b']['fast'] and any(k for i, k in s['b']['fast']): out.append(f'080 D6: two finishers: the faster way sends a finisher ({s["b"]["fast"]})')
    if s['free'] != [] or not s['fin']: out.append(f'080 D3: the finisher sent this way isn\'t kept afterwards (free {s["free"]})')
    # nothing safe at all (a Megathron and a Battleship finisher, a D382 at less than 50%, Crit): 103 (D3, the owner: "Shown step when ≤ half as risky
    # (Recommended)"): the finisher goes alone, its step being at most half as risky (until 103 it was kept home whatever the odds)
    ns = pg.evaluate("""([mega, bs]) => { const h = hmHole('D382'), pl = {H: h, M0: h.M0, goal: 'crit', fin: 'this', here: 'A', there: 'B',
        ships: [mega, {...bs, fin: true}].map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, 'reduced'), obs: 'reduced', hist: [], done: '', reset: false, free: [], part: null};
      const st = hmNext(pl, Date.now()); const alts = hmNext(pl, Date.now(), {alts: true}).alts, no = alts.filter(c => !c.g.some(x => x.i === 1)).sort((a, b) => a.stuck - b.stuck || a.risk - b.risk)[0];
      return {risk: st.risk, g: st.g.map(x => x.i), without: no && no.risk}; }""", [SHIPS['mega'], SHIPS['bs']])
    if not ns['risk'] > 0 or ns['g'] != [1] or not ns['risk'] * 2 <= ns['without']: out.append(f'103: nothing safe: the step isn\'t the far less risky finisher alone ({ns})')
    fa = pg.evaluate(FAST080, [SHIPS['mega'], SHIPS['onyx']])
    if fa['bad'] or fa['steps'] < 100: out.append(f'080 D6: U210, a faster way sends the finisher {fa["bad"]} times in {fa["steps"]} steps ({fa["first"]})')

# ---- 081 (Project doc roadmap/mass-lookahead-plan.md): the look a step ahead (hmPick)
REPLAY_PICK = REPLAY.replace("const s = hmNext(pl, now);", "const s = hmPick(pl, now);")
# made-up fleets of the research session's sizes; holes of the sweep's two sizes (B274 2,000,000 t, U210 3,000,000 t, both 375,000 t a jump)
LA_MK = """const mkPl = (code, goal, ships) => { const h = hmHole(code); return {H: h, M0: h.M0, goal, fin: 'this', here: 'A', there: 'B',
    ships: ships.map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, 'fresh'), obs: 'fresh', hist: [], done: '', reset: false, free: [], part: null}; };
  const gk = (g) => g.map(x => x.i + ':' + x.mo.k).sort().join(',');"""
# n holes, both pickers taking the steps shown (answering truthfully): worst and mean minutes, failures; every step the pick shows is safe when
# hmNext's is, and the same as hmNext's when that one is risky (plan 4: never a risky pick, never a risky step changed); decision times (TIME)
SWEEP081 = """([code, goal, ships, n]) => { """ + LA_MK + """
  const res = {}, bad = [], ms = [];
  for(const who of ['today', 'pick']){ const o = res[who] = {worst: 0, sum: 0, fail: 0, risky: 0};
    for(let i = 0; i < n; i++){ const pl = mkPl(code, goal, ships), M = pl.M0 * (0.9 + 0.2 * (i + 0.5) / n); let R = M, now = Date.now(), risky = 0; const t0 = now;
      for(let k = 0; k < 80; k++){ const a = hmNext(pl, now); let s = a;
        if(who === 'pick'){ const c0 = performance.now(); s = hmPick(pl, now); ms.push(performance.now() - c0);
          if(a && !a.none && s && !s.none){ if(a.risk === 0 && s.risk !== 0) bad.push(`hole ${Math.round(M)} step ${k + 1}: a safe step became risky`); if(a.risk > 0 && gk(a.g) !== gk(s.g)) bad.push(`hole ${Math.round(M)} step ${k + 1}: a risky step was changed`); } }
        if(!s || s.none) break; if(s.risk > 0) risky = 1; R -= s.m; const at = Math.max(now, s.wait); now = at + 60e3; hmApply(pl, s, hmSt(M, R), at); if(pl.done) break; }
      const m = (now - t0) / 60e3; o.worst = Math.max(o.worst, m); o.sum += m; o.risky += risky; if(pl.done !== (goal === 'roll' ? 'rolled' : 'crit')) o.fail++; }
    o.mean = o.sum / n; }
  ms.sort((a, b) => a - b); return {res, bad: bad.slice(0, 3), nbad: bad.length, p90: ms.length ? ms[Math.floor(ms.length * 0.9)] : 0, max: ms.length ? ms[ms.length - 1] : 0}; }"""
# the pieces: the "then" line is the step shown after that answer; the same step after a reload (memory cleared); the key follows a wait's end;
# budget 0 is hmNext; identical ships merged (D4) with polarization kept apart; D8's cap; D9's finisher count
PIECES081 = """([mega, onyx]) => { """ + LA_MK + """
  const r = {}, now = Date.now();
  // then lines: a fresh U210, roll, three Megathrons and an Onyx: each possible answer's line names the step hmPick shows after it; at least one differs from hmNext's
  { const pl = mkPl('U210', 'roll', [mega, mega, mega, onyx]); hmPickMem.clear(); const st = hmPick(pl, now), can = hmPossibleSays(pl, st); let same = 0, n = 0, differ = 0;
    for(const k of can){ const q = hmClone(pl); hmApply(q, st, k, now + 60e3); if(q.done) continue; const txt = hmAnsPickTxt(q, now + 60e3);
      const real = hmClone(pl); hmApply(real, st, k, now + 63e3); const s2 = hmPick(real, now + 63e3), a2 = hmNext(real, now + 63e3); n++;
      if(txt === hmAnsStepTxt(real, s2)) same++; if(s2 && a2 && !s2.none && gk(s2.g) !== gk(a2.g)) differ++; }
    r.then = {n, same, differ}; }
  // a reload: the same state, the memory gone, a few seconds later: the same step
  { const pl = mkPl('U210', 'crit', [mega, mega, onyx]); let t = now, R = 2.9e6; for(let k = 0; k < 2; k++){ const s = hmPick(pl, t); if(!s || s.none || pl.done) break; R -= s.m; const at = Math.max(t, s.wait); hmApply(pl, s, hmSt(2.9e6, R), at); t = at + 60e3; }
    const a = hmPick(pl, t); hmPickMem.clear(); const b = hmPick(pl, t + 4000); r.reload = !pl.done && a && b && !a.none && gk(a.g) === gk(b.g); }
  // a wait ending: a ship polarized now isn't at its end, so the decision's key changes (worked out again)
  { const pl = mkPl('B274', 'roll', [mega, mega, onyx]); pl.ships[0].last.out = now - 200e3; pl.ships[0].at = 'this';
    r.wait = hmPickKey(pl, hmPickT(pl, now)) !== hmPickKey(pl, hmPickT(pl, now + 120e3)); }
  // budget 0: hmNext's steps all the way
  { const was = HM_PICK.calls, run = (cap) => { HM_PICK.calls = cap; hmPickMem.clear(); const pl = mkPl('U210', 'roll', [mega, mega, mega, onyx]); let t = now, R = 3e6, diff = 0, k = 0;
      for(; k < 40; k++){ const a = hmNext(pl, t), s = hmPick(pl, t); if(!s || s.none) break; if(gk(a.g) !== gk(s.g)) diff++; R -= s.m; const at = Math.max(t, s.wait); hmApply(pl, s, hmSt(3e6, R), at); t = at + 60e3; if(pl.done) break; }
      return {diff, k}; };
    const on = run(was), off = run(0); HM_PICK.calls = was; hmPickMem.clear(); r.budget = {diff: off.diff, k: off.k, onDiff: on.diff}; }
  // D4: four Megathrons and an Onyx home, the first Megathron polarized: two unpolarized Megathrons cold are one move, the polarized one another;
  // and a real decision's candidates are all different moves
  { const pl = mkPl('B274', 'roll', [mega, mega, mega, mega, onyx]); pl.ships[0].last.out = now - 100e3; pl.ships[0].last.back = now - 40e3;
    const g = (i) => [{i, mo: pl.ships[i].modes.find(m => m.k === 'cold')}], t = hmPickT(pl, now), C = hmPickCands(pl, hmNext(pl, t, {alts: true}));
    r.merge = {same: hmPickGKey(pl, g(1)) === hmPickGKey(pl, g(2)), pol: hmPickGKey(pl, g(0)) !== hmPickGKey(pl, g(1)), cands: C.length, keys: new Set(C.map(c => hmPickGKey(pl, c.g))).size}; }
  // D8: one ship jumped out at T0, another at T0 + 250 s; at T0 + 251 s the first is polarized for 49 s more: it still is at the time scored from
  { const pl = mkPl('B274', 'roll', [mega, mega, onyx]), T0 = now - 251e3; pl.ships[0].last.out = T0; pl.ships[0].at = 'other'; pl.ships[1].last.out = T0 + 250e3; pl.ships[1].at = 'other';
    const t = hmPickT(pl, now); r.d8 = {t: t - T0, polNow: now - T0 < 300e3, polAtT: t - T0 < 300e3}; }
  // D9: two finishers, everything else risky (a D382 at less than 50%, Crit): no candidate sends more finishers than hmNext's step
  { const h = hmHole('D382'), pl = {H: h, M0: h.M0, goal: 'crit', fin: 'this', here: 'A', there: 'B', ships: [mega, {...onyx, fin: true}, {...onyx, fin: true}].map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, 'reduced'), obs: 'reduced', hist: [], done: '', reset: false, free: [], part: null};
    const t = hmPickT(pl, now), st = hmNext(pl, t, {alts: true}), fins = (g) => g.filter(x => pl.ships[x.i].fin).length, C = hmPickCands(pl, st);
    r.d9 = {first: fins(st.g), more: C.filter(c => fins(c.g) > fins(st.g)).length, both: (st.alts || []).some(c => c.risk === 0 && fins(c.g) === 2)}; }
  return r; }"""

def calc081(pg, out):
    mega, onyx = SHIPS['mega'], SHIPS['onyx']
    # U210 roll, four Megathrons and an Onyx: where a worst-time-only look-ahead stranded, and where today's plan meets "No safe step left": both roll
    for M in (2766900, 2928600):
        r = pg.evaluate(REPLAY_PICK, ['U210', 'fresh', 'roll', 'this', [mega, mega, mega, mega, onyx], M, M, 120])
        if r['bad'] or r['end'] not in ('rolled', 'closed'): out.append(f'081: U210 roll at {M} t with the look-ahead: {r["end"]} ({r["bad"][:1]})')
    times = []
    for code, goal, n_mega, n, want in (('B274', 'roll', 3, 30, 'mean'), ('B274', 'roll', 4, 30, 'worst'), ('U210', 'roll', 3, 30, 'risky'), ('B274', 'crit', 2, 20, 'mean')):
        s = pg.evaluate(SWEEP081, [code, goal, [mega] * n_mega + [onyx], n]); times.append(s['p90']); times.append(s['max'])
        a, p = s['res']['today'], s['res']['pick']; lab = f'081: {code} {goal}, {n_mega} Megathrons + Onyx, {n} holes'
        if s['nbad']: out.append(f'{lab}: {s["bad"][0]} ({s["nbad"]} in all)')
        if p['fail'] > a['fail'] or p['worst'] > a['worst'] + 1e-9 or p['mean'] > a['mean'] + 0.05 or p['risky'] > a['risky']: out.append(f'{lab}: worse than today (today {a}, look-ahead {p})')
        if want == 'mean' and not p['mean'] < a['mean']: out.append(f'{lab}: no gain in mean time (today {a["mean"]:.2f}, look-ahead {p["mean"]:.2f})')
        if want == 'risky' and (not p['risky'] < a['risky'] or p['fail']): out.append(f'{lab}: the look-ahead doesn\'t meet a risky step in fewer runs, with no failures (today {a["risky"]}, look-ahead {p["risky"]}, failed {p["fail"]})')   # the risk on the way counts (plan 4.4); halved until 103, whose fix helps both
        if want == 'worst' and not p['worst'] <= 3: out.append(f'{lab}: the worst time isn\'t the look-ahead\'s 2 min ({p["worst"]:.1f}; today {a["worst"]:.1f})')
    print(f'TIME the look-ahead\'s decision: p90 {max(times[0::2]):.0f} ms, slowest {max(times[1::2]):.0f} ms (headless Chromium)')
    r = pg.evaluate(PIECES081, [mega, onyx])
    if not r['then']['n'] or r['then']['same'] != r['then']['n'] or not r['then']['differ']: out.append(f'081 D5: the "then" lines aren\'t the step shown after that answer (or none differs from hmNext\'s): {r["then"]}')
    if not r['reload']: out.append('081: a reload doesn\'t show the same step')
    if not r['wait']: out.append('081: a wait ending doesn\'t work the step out again')
    if r['budget']['diff'] or r['budget']['k'] < 3 or not r['budget']['onDiff']: out.append(f'081: with a budget of 0 the steps aren\'t hmNext\'s ({r["budget"]})')
    m = r['merge']
    if not (m['same'] and m['pol'] and m['cands'] > 1 and m['keys'] == m['cands']): out.append(f'081 D4: identical ships merged, polarization kept apart: {m}')
    if not (r['d8']['polNow'] and r['d8']['polAtT']): out.append(f'081 D8: a ship polarized now isn\'t at the time scored from ({r["d8"]})')
    if r['d9']['first'] != 1 or r['d9']['more'] or not r['d9']['both']: out.append(f'081 D9: two finishers: {r["d9"]}')

# ---- 103 (Project doc roadmap/mass-fixes-plan.md): the end of a roll without ZPME round trips, the finisher when nothing is safe. Whole runs taking the
# steps shown (hmPick) from a start at `obs`, over 31 totals and 3 amounts left: how many rolled / crit / closed, minutes, and the ships seen to go out
# and come straight back in ZPME with the hole still there (a round trip that does nothing)
SWEEP103 = """([code, goal, obs, ships, fin]) => { const h = hmHole(code), r = {n: 0, ends: {}, sum: 0, worst: 0, zpme: 0}, [lo, hi] = obs === 'critical' ? [0, 0.1] : [0.1, 0.5];
  for(let i = 0; i < 31; i++) for(let j = 0; j < 3; j++){ const M = h.M0 * (0.9 + 0.2 * i / 30), R0 = M * (lo + (hi - lo) * (j + 0.5) / 3); let R = R0, now = Date.now(); const t0 = now, out = {};
    const pl = {H: h, M0: h.M0, goal, fin: 'this', here: 'A', there: 'B', ships: ships.map((s, k) => ({...s, fin: fin.includes(k), modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, obs), obs, hist: [], done: '', reset: false, free: [], part: null};
    for(let k = 0; k < 60; k++){ const s = hmPick(pl, now); if(!s || s.none || pl.done) break; R -= s.m;
      for(const x of s.g){ if(s.dir === 'out') out[x.i] = x.mo.k; else { if(out[x.i] === 'zpme' && x.mo.k === 'zpme' && R > 0) r.zpme++; delete out[x.i]; } }
      const at = Math.max(now, s.wait); now = at + 60e3; hmApply(pl, s, hmSt(M, R), at); if(pl.done) break; }
    const m = (now - t0) / 60e3, home = pl.ships.every(s => s.at === 'this'), e = !home && R <= 0 ? 'stranded' : pl.done || 'none'; r.n++; r.ends[e] = (r.ends[e] || 0) + 1; r.sum += m; r.worst = Math.max(r.worst, m); }
  r.mean = r.sum / r.n; return r; }"""
def calc103(pg, out):
    # the rule itself: [stuck, risk] of the best step without a finisher, then with one
    q = pg.evaluate("""() => [[[.4, .4], [.2, .2]], [[.4, .4], [.3, .3]], [[.4, .4], [.1, .3]], [[0, .4], [0, .2]], [[0, 0], [0, 0]], [[.4, 0], [0, 0]]].map(([n, f]) => {
      const a = {stuck: n[0], risk: n[1], fin: 0}, b = {stuck: f[0], risk: f[1], fin: 1}; return hmFinLess([a, b], [a], 0.5); })""")
    if q != [True, False, False, True, False, False]: out.append(f'103 D3: at most half the stuck and half the risk odds, never with a safe step there: {q}')
    mega, onyx = SHIPS['mega'], {**SHIPS['onyx'], 'modes': [m if m['k'] != 'zpme' else {**m, 'm': 1000} for m in SHIPS['onyx']['modes']]}
    if not any(m['k'] == 'zpme' for m in onyx['modes']): out.append('103: the Onyx here has no ZPME mode'); return
    r = pg.evaluate(SWEEP103, ['U210', 'roll', 'critical', [mega] * 3 + [onyx], [3]])
    if r['ends'] != {'rolled': 93} or r['zpme'] or not r['mean'] < 8: out.append(f'103 D1: U210 at less than 10%, 3 Megathrons + an Onyx finisher, Roll: every run rolls, no ZPME round trip, under 8 min ({r})')
    r = pg.evaluate(SWEEP103, ['N766', 'crit', 'reduced', [mega, SHIPS['bs']], [1]])
    if r['ends'].get('rolled', 0) + r['ends'].get('closed', 0) + r['ends'].get('stranded', 0) > 1: out.append(f'103 D3: N766 at less than 50%, a Megathron + a Battleship finisher, Crit: more than one run closes ({r})')

    # a finisher only a little safer (a 165,000 t one: 17% against the Megathron's 25%) stays home; a far safer one (140,000 t: 11%) goes
    g = pg.evaluate("""([mega]) => [140000, 165000].map(cold => { const h = hmHole('D382'), f = {name: 'Finisher', label: 'Finisher', fin: true, modes: [{k: 'hot', lab: 'MWD on', m: cold + 50000}, {k: 'cold', lab: 'prop off', m: cold}]};
      const pl = {H: h, M0: h.M0, goal: 'crit', fin: 'this', here: 'A', there: 'B', ships: [mega, f].map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, 'reduced'), obs: 'reduced', hist: [], done: '', reset: false, free: [], part: null};
      return hmNext(pl, Date.now()).g.map(x => x.i).join(); })""", [mega])
    if g != ['1', '0']: out.append(f'103 D3: the finisher goes when far safer, stays home when only a little: {g}')
    # 081's look-ahead still counts the risk on the way (103 changed the cases that showed it): U210, Crit, 3 Megathrons + a Phobos never meets a risky step
    r = pg.evaluate(SWEEP081, ['U210', 'crit', [mega] * 3 + [SHIPS['phobos']], 20])['res']['pick']
    if r['risky'] or r['fail']: out.append(f'081: the look-ahead takes a faster way that meets a risky step ({r})')

# ---- 135 (roadmap/mass-faster-cold-plan.md): the faster way sends its hot ships cold when that is less likely to strand one. Every faster way met
# while following the steps shown is worked out again here from every group hmNext weighed (st.alts): the group picked by odds and mass as before 135,
# then its own ships, each hot or cold (never put in ZPME), the least stuck that still has a risk
COLD135 = """([sets]) => { const res = {bad: [], n: 0, cold: 0, mixed: 0, noRisk: 0, zpme: 0}, by = (a, b) => a.stuck - b.stuck || a.risk - b.risk, key = (g) => g.map(x => x.i).sort().join();
  for(const ships of sets) for(const code of ['D364', 'D382', 'N062', 'H296']) for(const st0 of ['fresh', 'reduced', 'critical']) for(const goal of ['roll', 'crit']) for(const f of [0.95, 1.05]){
    const h = hmHole(code), M = h.M0 * f, pl = {H: h, M0: h.M0, goal, fin: 'this', here: 'A', there: 'B', ships: ships.map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})),
      P: hmPoss(h.M0, st0), obs: st0, hist: [], done: '', reset: false, free: [], part: null};
    let R = st0 === 'fresh' ? M : st0 === 'reduced' ? M * 0.33 : M * 0.08, now = Date.now();
    for(let k = 0; k < 12; k++){
      const s = hmNext(pl, now, {alts: true}); if(!s || s.none || s.risk >= 0.99) break;
      if(s.fast){ res.n++; const q = s.fast, kept = (c) => c.g.some(x => pl.ships[x.i].fin), where = `${ships.map(x => x.name).join('+')} ${code} ${st0} ${goal} step ${k + 1}: ${hmShortTxt(pl, q)}`;
        const A = s.alts.filter(c => !(kept(c) && kept(s))), was = A.filter(c => c.risk > 0 && c.risk < 0.99 && c.m >= 2 * s.m).sort((a, b) => by(a, b) || (a.wait > 0) - (b.wait > 0) || b.m - a.m)[0];
        if(!was){ res.bad.push(`${where}: no such group without the kept finisher`); break; }
        const inZ = (c) => c.g.filter(x => x.mo.k === 'zpme').map(x => x.i).sort().join(), same = A.filter(c => key(c.g) === key(was.g)), cool = same.filter(c => c.risk > 0 && inZ(c) === inZ(was)).sort(by)[0];
        if(key(q.g) !== key(was.g)) res.bad.push(`${where}: other ships than before 135`);
        if(!(q.risk > 0)) res.bad.push(`${where}: no risk at all, so not a faster way`);
        if(inZ(q) !== inZ(was)) res.bad.push(`${where}: a ship put in ZPME`);
        if(q.stuck > cool.stuck + 1e-12) res.bad.push(`${where}: ${q.stuck.toFixed(3)} stuck, ${cool.stuck.toFixed(3)} with the same ships colder`);
        const ch = q.stuck < was.stuck, hot = q.g.some(x => x.mo.k === 'hot'); if(!!q.coldFirst !== (ch && !hot)) res.bad.push(`${where}: "Out cold first" ${q.coldFirst ? 'said' : 'not said'}`);
        if(ch) res[hot ? 'mixed' : 'cold']++; if(same.some(c => c.risk === 0)) res.noRisk++; if(same.some(c => c.risk > 0 && c.stuck < cool.stuck && inZ(c) !== inZ(was))) res.zpme++; }
      const at = Math.max(now, s.wait); R -= s.m; if(R <= 0) break; now = at + 60e3; hmApply(pl, s, hmSt(M, R), at); if(pl.done) break;
    } }
  return res; }"""
# the owner's example: a D382 at less than 50%, Roll, a Megathron and an Onyx finisher: out cold, about 1 in 131 stuck (hot: about 1 in 8)
EX135 = """([mega, onyx]) => { const h = hmHole('D382'), pl = {H: h, M0: h.M0, goal: 'roll', fin: 'this', here: 'A', there: 'B', ships: [mega, {...onyx, fin: true}].map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})),
    P: hmPoss(h.M0, 'reduced'), obs: 'reduced', hist: [], done: '', reset: false, free: [], part: null}, now = Date.now(), s = hmNext(pl, now);
  hmPickMem.set(hmPickKey(pl, hmPickT(pl, now)), [[1, 'cold']]); const p = hmPick(pl, now); hmPickMem.clear();   // as if the look-ahead had picked the Onyx out cold
  return s.fast ? [s.fast.g.map(x => [x.i, x.mo.k]), s.fast.stuck, s.g.map(x => x.i), [p.g.map(x => [x.i, x.mo.k]), p.fast && p.fast.g.map(x => [x.i, x.mo.k]), !!(p.fast && p.fast.coldFirst)]] : null; }"""

def calc135(pg, out):
    m, o, b = SHIPS['mega'], SHIPS['onyx'], SHIPS['bs']; fin = dict(o, fin=True)
    r = pg.evaluate(COLD135, [[[m, fin], [m, m, fin], [m, m, m, fin], [m, o], [m, m, o], [b, o], [m, SHIPS['heron']], [o]]])
    if r['bad']: out.append(f'135: {r["bad"][0]} ({len(r["bad"])} of {r["n"]})')
    if not all(r[k] for k in ('cold', 'mixed', 'noRisk', 'zpme')): out.append(f'135: the sweep misses a kind of faster way: {({k: v for k, v in r.items() if k != "bad"})}')
    e = pg.evaluate(EX135, [m, o])
    if not e or e[0] != [[0, 'cold']] or not 0.007 < e[1] < 0.0085 or e[2] != [1]: out.append(f'135: D382 at less than 50%, a Megathron and an Onyx finisher: the faster way isn\'t the Megathron out cold ({e})')
    elif e[3] != [[[1, 'cold']], [[0, 'cold']], True]: out.append(f'135: beside the look-ahead\'s own safe step the faster way loses its cold trip or its reason ({e[3]})')

def calc_cases(pg, out, parts):
    if parts is None or 'calc' in parts:
        calc103(pg, out)
        rng = [0.9 + 0.2 * i / 59 for i in range(60)]
        for goal, fin, ships in (('crit', 'this', ['mega', 'phobos', 'heron']), ('roll', 'this', ['mega', 'phobos', 'heron']), ('roll', 'other', ['mega', 'phobos', 'heron']), ('roll', 'this', ['mega', 'mega', 'phobos'])):
            bad = []
            for f in rng:
                M = 2000000 * f
                r = pg.evaluate(REPLAY, ['B274', 'fresh', goal, fin, [SHIPS[s] for s in ships], M, M, 120])
                bad += r['bad']
            if bad: out.append(f'{goal} it, finish {fin}, {"+".join(ships)}: {bad[0]} ({len(bad)} in all)')
        # holes just past the edge of a box (where points and boxes differ), and the light trips at the end
        for goal, fin in (('roll', 'this'), ('crit', 'this'), ('roll', 'other')):
            bad = []
            for k in range(0, 400, 5):
                M = 1.8e6 + 2 * k * 500 + 1
                bad += pg.evaluate(REPLAY, ['B274', 'fresh', goal, fin, [SHIPS[s] for s in ('mega', 'phobos', 'heron')], M, M, 160])['bad']
            if bad: out.append(f'{goal} it, finish {fin}, holes at a box\'s edge: {bad[0]} ({len(bad)} in all)')
        for M in (1.8e6, 2.0e6, 2.2e6):
            r = pg.evaluate(REPLAY, ['B274', 'fresh', 'roll', 'this', [SHIPS['bs']], M, M, 200])
            if r['bad']: out.append(f'one battleship at {M:.0f}: {r["bad"][0]}')
            if r['end'] == 'stranded' and not r['bad']: pass   # stranded only after a step shown with its odds
        # the risk shown is the share of the holes still possible (counted one by one)
        rk = pg.evaluate("""() => { const h = hmHole('B274'); let worst = 0, seen = 0, s = 7;
          const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
          for(let t = 0; t < 300; t++){ const st = ['stable', 'reduced', 'critical'][t % 3], P = hmPoss(h.M0, st), m = 1000 + rnd() * 400000;
            let c = 0; for(const x of P) if(x[1] - x[3] - m <= 0) c++; worst = Math.max(worst, Math.abs(c / P.length - hmShare(P, m))); seen++; }
          return {worst, seen}; }""")
        if rk['worst'] > 1e-9: out.append(f'the risk shown differs from the share of possible holes by {rk["worst"]}')
        # 080 D1 (Roll too): a reduced hole where only the finisher has a safe trip sends it, alone; 072 had kept it home and offered it
        fa = pg.evaluate("""([mega, heron]) => { const h = hmHole('D382'), pl = {H: h, M0: h.M0, goal: 'roll', fin: 'this', here: 'A', there: 'B',
            ships: [mega, {...heron, fin: true}].map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, 'reduced'), obs: 'reduced', hist: [], done: '', reset: false, finOk: false};
          const st = hmNext(pl, Date.now()); return {g: st.g.map(x => [x.i, !!pl.ships[x.i].fin]), risk: st.risk}; }""", [SHIPS['mega'], SHIPS['heron']])
        if fa['risk'] != 0 or fa['g'] != [[1, True]]: out.append(f'080 D1: Roll, only the finisher has a safe trip: the step isn\'t it alone ({fa})')
        # the finisher: home on step 1 (a safe step without it exists), out once the hole says less than 10%
        f1 = pg.evaluate("""([mega, phobos]) => { const h = hmHole('B274'), mk = (st) => ({H: h, M0: h.M0, goal: 'roll', fin: 'this', here: 'A', there: 'B',
            ships: [mega, {...phobos, fin: true}].map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, st), obs: st, hist: [], done: '', reset: false, finOk: false});
          const a = hmNext(mk('fresh'), Date.now()), q = mk('critical'), b = hmNext(q, Date.now());
          return {first: a.g.map(x => x.i), crit: b && b.g ? b.g.map(x => [x.i, x.mo.k]) : null}; }""", [SHIPS['mega'], SHIPS['phobos']])
        if 1 in f1['first']: out.append(f'the finisher goes on step 1 ({f1["first"]})')
        if not f1['crit'] or not any(i == 1 for i, k in f1['crit']): out.append(f'at less than 10% the finisher isn\'t sent ({f1["crit"]})')
        # polarization: the group that just jumped out waits, or a free group goes
        po = pg.evaluate("""([mega]) => { const h = hmHole('B274'), pl = {H: h, M0: h.M0, goal: 'crit', fin: 'this', here: 'A', there: 'B',
            ships: [mega].map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, 'fresh'), obs: 'fresh', hist: [], done: '', reset: false, finOk: false};
          const now = Date.now(), a = hmNext(pl, now); hmApply(pl, a, 'stable', now); const b = hmNext(pl, now + 1000); hmApply(pl, b, 'stable', now + 2000); const c = hmNext(pl, now + 3000);
          return {dir: [a.dir, b.dir, c.dir], wait: c.wait, at: now}; }""", [SHIPS['mega']])
        if not (po['wait'] and po['wait'] > po['at']): out.append(f'a jump the same way within 5 minutes doesn\'t wait ({po})')
        # an answer no hole fits starts over from what it says now
        im = pg.evaluate("""([mega]) => { const h = hmHole('B274'), pl = {H: h, M0: h.M0, goal: 'roll', fin: 'this', here: 'A', there: 'B',
            ships: [mega].map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, 'fresh'), obs: 'fresh', hist: [], done: '', reset: false, finOk: false};
          const a = hmNext(pl, Date.now()); hmApply(pl, a, 'critical', Date.now()); return {reset: pl.reset, n: pl.P.length, obs: pl.obs}; }""", [SHIPS['mega']])
        if not im['reset'] or not im['n'] or im['obs'] != 'critical': out.append(f'an answer no hole fits doesn\'t start over ({im})')
        # words: groups counted, who goes last, in / out by the finish side
        wd = pg.evaluate("""([mega, phobos]) => { const h = hmHole('B274'), mk = (fin, ships, st) => ({H: h, M0: h.M0, goal: 'roll', fin, here: 'A', there: 'B',
            ships: ships.map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, st), obs: st, hist: [], done: '', reset: false, finOk: false});
          const p1 = mk('this', [mega, mega, phobos], 'fresh'), s1 = hmNext(p1, Date.now()), p2 = mk('other', [mega], 'fresh'), s2 = hmNext(p2, Date.now());
          const p3 = mk('this', [mega, mega], 'fresh'); p3.ships.forEach(s => s.at = 'other'); p3.P = hmPoss(h.M0, 'critical'); p3.obs = 'critical'; const s3 = hmNext(p3, Date.now());
          return {g: hmShortTxt(p1, s1), d2: hmDirWord(p2, s2), last: hmOrderTxt(p3, s3)}; }""", [SHIPS['mega'], SHIPS['phobos']])
        if not re.search(r'Megathron ×2', wd['g']): out.append(f'a group isn\'t counted: {wd["g"]!r}')
        if wd['d2'] != 'in': out.append(f'finishing on the other side, the first jump isn\'t "in" ({wd["d2"]})')
        if 'last.' not in wd['last'] or 'lightest first' not in wd['last']: out.append(f'a group that can close the hole doesn\'t say who goes last: {wd["last"][:160]!r}')
        # a slow safe plan: the faster jump is offered, never chosen; the time counts polarization (a Heron alone, 2 steps per 5 minutes)
        sl = pg.evaluate("""([mega, heron]) => { const h = hmHole('D382'), mk = (ships, st, goal) => ({H: h, M0: h.M0, goal, fin: 'this', here: 'A', there: 'B',
            ships: ships.map(s => ({...s, modes: s.modes.filter(m => m.m <= h.J), at: 'this', last: {out: 0, back: 0}})), P: hmPoss(h.M0, st), obs: st, hist: [], done: '', reset: false, finOk: false});
          const p1 = mk([mega, heron], 'reduced', 'roll'), s1 = hmNext(p1, Date.now()), pv = hmPreview(p1), pf = hmPreview(p1, true);
          const p2 = mk([heron], 'stable', 'crit'), v2 = hmPreview(p2), h3 = hmHole('B274'), p3 = {...mk([mega, heron], 'reduced', 'roll'), H: h3, M0: h3.M0, P: hmPoss(h3.M0, 'fresh'), obs: 'fresh'}, pf3 = hmPreview(p3, true);
          return {pf3: [pf3.hi, pf3.cap], risk: s1.risk, who: hmShortTxt(p1, s1), fast: s1.fast ? [s1.fast.risk, hmShortTxt(p1, s1.fast), !!s1.fast.isFast] : null, pv: [pv.cap, pv.thi], pf: [pf.cap, pf.hi, pf.thi, pf.lo], faster: hmFaster(pf, pv),
            heron: [v2.cap, v2.thi, v2.waited], dur: [hmDurTxt(3 * 60e3), hmDurTxt(23 * 60e3), hmDurTxt(200 * 60e3), hmDurTxt(60 * 60e3)]}; }""", [SHIPS['mega'], SHIPS['heron']])
        if sl['risk'] != 0 or 'Heron' not in sl['who']: out.append(f'the slow case\'s step isn\'t the safe Heron trip (risk {sl["risk"]}, {sl["who"]!r}): the faster jump was chosen for you')
        if not sl['fast'] or not (0 < sl['fast'][0] < 0.99) or 'Megathron' not in sl['fast'][1] or not sl['fast'][2]: out.append(f'a slow safe plan offers no faster jump: {sl["fast"]}')
        if not (sl['pv'][0] or sl['pv'][1] >= 30 * 60e3): out.append(f'the Heron\'s safe plan isn\'t slow ({sl["pv"]})')
        if not sl['faster'] or sl['pf'][3] > 20: out.append(f'taking the faster jumps isn\'t faster ({sl["pf"]}, safe {sl["pv"]})')   # 081 D2: nine holes, the range can reach 80+
        if sl['pf3'][0] > 20 or sl['pf3'][1]: out.append(f'the faster estimate doesn\'t take the faster jump each time it\'s offered (a fresh B274, Megathron + Heron: {sl["pf3"]})')
        if sl['pf'][3] < 2: out.append(f'a run that strands someone is counted as steps (from {sl["pf"][3]} step)')
        if not (sl['heron'][0] and sl['heron'][2] and 195 * 60e3 <= sl['heron'][1] <= 205 * 60e3): out.append(f'a Heron alone: 80 steps aren\'t about 3 h 20 min with polarization ({sl["heron"]})')
        if sl['dur'] != ['3 min', '25 min', '3 h 20 min', '1 h']: out.append(f'durations: {sl["dur"]}')
        calc072(pg, out)
        calc080(pg, out)
        calc135(pg, out)
        calc081(pg, out)

def ui_cases(b, html, out, errs, parts):
    if parts is not None and not ({'fit', 'ui'} & set(parts)): return
    ctx, pg = start(b, html, 1440, errs)
    calc_cases(pg, out, parts)
    if parts is not None and not ({'fit', 'ui'} & set(parts)): ctx.close(); return
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)")
    pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    t = pop_text(pg) or ''
    if 'Crit or roll a hole' not in t: out.append('the Mass button doesn\'t open the panel'); ctx.close(); return
    if not re.search(r'B274 → \w+ · 2,000,000 t total', t): out.append(f'the hole line isn\'t the B274\'s: {t[:200]!r}')
    # ships: the three saved fits and a typed hull
    for i, fid in enumerate(('mf1', 'mf2')):
        pg.click('.hm-pop [data-hm="add"]'); pg.select_option(f'.hm-pop [data-hm-ship="{i}"]', f'fit:{fid}'); pg.wait_for_timeout(100)
    pg.click('.hm-pop [data-hm="add"]'); f = pg.locator('.hm-pop [data-hm-hull="2"]'); f.fill('megathron'); f.dispatch_event('change')
    ms = wait_masses(pg, 3)
    if parts is None or 'fit' in parts:
        if '296,800 t hot (MWD on) · 196,800 t cold' not in ms[0]: out.append(f'the Megathron with a Higgs Anchor: {ms[0]!r}')
        if not ('38,000 t hot (MWD on) · 28,000 t cold' in ms[1] and '5,600 t cold, ZPME on' in ms[1]): out.append(f'the Phobos with a ZPME: {ms[1]!r}')
        if not ('148,400 t hot (MWD on) · 98,400 t cold' in ms[2] and 'hull only' in ms[2]): out.append(f'a typed hull: {ms[2]!r}')
    if parts is not None and 'ui' not in parts: ctx.close(); return
    # the Finisher chip (078) and the rows kept
    pg.click('.hm-pop [data-hm-fin="1"]'); pg.wait_for_timeout(100)
    if pg.evaluate("() => document.querySelector('.hm-pop [data-hm-fin=\"1\"]').getAttribute('aria-pressed')") != 'true': out.append('the Finisher chip isn\'t pressed')
    kept = pg.evaluate("() => JSON.parse(localStorage.getItem('tvWhMass') || 'null')")
    if not (kept and kept.get('v') == 1 and [r.get('fit') or r.get('hull') for r in kept['ships']] == ['mf1', 'mf2', 'Megathron'] and kept['ships'][1].get('fin')):
        out.append(f'tvWhMass doesn\'t keep the rows and the Finisher tick: {kept}')
    # too heavy and a hole that regains its mass
    small = pg.evaluate("() => Object.entries(IT_WH_LIFE).find(([c, v]) => !v[3] && v[2] < 190000 && c !== 'K162')[0]")
    pg.select_option('.hm-pop [data-hm="link"]', ''); ty = pg.locator('.hm-pop [data-hm="ty"]'); ty.fill(small); ty.dispatch_event('change'); pg.wait_for_timeout(150)
    t = pop_text(pg)
    if 'too heavy for this hole' not in t and 'fits this hole' not in t: out.append(f'a ship heavier than {small}\'s mass per jump isn\'t marked')
    ty = pg.locator('.hm-pop [data-hm="ty"]'); ty.fill('A009'); ty.dispatch_event('change'); pg.wait_for_timeout(150)
    if 'regains its mass' not in pop_text(pg) or not pg.evaluate("() => document.querySelector('.hm-pop [data-hm=\"go\"]').disabled"): out.append('a hole that regains its mass still offers steps')
    # K162: asks for the far side's type, its list without K162
    k = pg.evaluate("([a, c]) => whLinkKey(a, c)", [ids['a'], ids['c']]); pg.select_option('.hm-pop [data-hm="link"]', k); pg.wait_for_timeout(150)
    ph = pg.evaluate("() => { const i = document.querySelector('.hm-pop [data-hm=\"ty\"]'); return i ? [i.placeholder, [...document.querySelectorAll('#whMassTyDl option')].some(o => o.value === 'K162')] : null; }")
    if not ph or 'K162: what’s the type on the other side' not in ph[0] or ph[1]: out.append(f'a K162 with no far side: {ph}')
    # the B274 again, without the typed hull: steps, answers, the connection's Mass, Undo
    k = pg.evaluate("([a, r]) => whLinkKey(a, r)", [ids['a'], ids['rens']]); pg.select_option('.hm-pop [data-hm="link"]', k); pg.wait_for_timeout(100)
    pg.click('.hm-pop [data-hm-rm="2"]'); pg.wait_for_timeout(100)
    if not pg.evaluate("() => !document.querySelector('.hm-pop [data-hm=\"undo\"]')"): out.append('Undo shows before the steps start')
    pg.click('.hm-pop [data-hm="go"]'); pg.wait_for_timeout(300)
    t = pop_text(pg)
    if not re.search(r'Status: > 50%', t) or not pg.locator('.hm-pop :is(.hm-now, .hm-ways)').count(): out.append(f'Show the steps shows no step: {t[:200]!r}')
    if not pg.evaluate("() => document.querySelector('.hm-pop [data-hm=\"undo\"]').disabled"): out.append('Undo isn\'t off before the first answer')
    if 'Phobos' in (pg.evaluate(NOW) or ''): out.append('the finisher (Phobos) goes on step 1')
    before = link_mass(pg, ids['a'], ids['rens'])
    say = pg.evaluate("() => { const H = hmState(); return hmPossibleSays(H.pl, H.step).find(k => k !== 'gone'); }")
    pg.click(f'.hm-pop [data-hm-say="{say}"]'); pg.wait_for_timeout(300)
    if link_mass(pg, ids['a'], ids['rens']) != say: out.append(f'an answer doesn\'t set the connection\'s Mass ({link_mass(pg, ids["a"], ids["rens"])!r}, answered {say})')
    if pg.locator('.hm-pop .hm-done li').count() != 1: out.append('the answered step isn\'t listed')
    pg.click('.hm-pop [data-hm="undo"]'); pg.wait_for_timeout(300)
    if link_mass(pg, ids['a'], ids['rens']) != before: out.append(f'Undo doesn\'t put the connection\'s Mass back ({link_mass(pg, ids["a"], ids["rens"])!r}, was {before!r})')
    if pg.locator('.hm-pop .hm-done li').count() or not pg.evaluate("() => document.querySelector('.hm-pop [data-hm=\"undo\"]').disabled"): out.append('Undo doesn\'t go back to step 1')
    # Start over: asks while jumps were made; Keep going keeps them; Start over returns with It says now = the last answer
    pg.click(f'.hm-pop [data-hm-say="{say}"]'); pg.wait_for_timeout(300)
    more(pg, 'Start over', 150)
    if 'Start over? The 1 step so far are forgotten' not in pop_text(pg): out.append('Start over doesn\'t ask while jumps were made')
    pg.click('.hm-pop [data-wh-ask="hm-rs-no"]'); pg.wait_for_timeout(150)
    if pg.locator('.hm-pop .hm-done li').count() != 1: out.append('Keep going doesn\'t keep the step')
    more(pg, 'Start over', 150); pg.click('.hm-pop [data-wh-ask="hm-rs"]'); pg.wait_for_timeout(200)
    sv = pg.evaluate("() => { const s = document.querySelector('.hm-pop [data-hm-set=\"st\"][aria-pressed=\"true\"]'); return s ? s.dataset.v : null; }")
    if sv != say: out.append(f'Start over doesn\'t return to the setup with It says now = the last answer ({sv!r}, answered {say})')
    # It's gone: asks before removing the connection
    pg.click('.hm-pop [data-hm="go"]'); pg.wait_for_timeout(300); pg.click('.hm-pop [data-hm-say="gone"]'); pg.wait_for_timeout(300)
    t = pop_text(pg)
    if f'Remove the connection to {pg.evaluate("(r) => whName(r)", ids["rens"])}?' not in t: out.append(f'It\'s gone doesn\'t ask to remove the connection: {t[-200:]!r}')
    elif link_mass(pg, ids['a'], ids['rens']) is None: out.append('the connection went before Remove was pressed')
    else:
        pg.click('.hm-pop [data-wh-ask="hm-rm"]'); pg.wait_for_timeout(300)
        if link_mass(pg, ids['a'], ids['rens']) is not None: out.append('Remove doesn\'t remove the connection')
    # the rows after a reload
    pg.reload(); pg.wait_for_timeout(300); pg.evaluate("switchTab('wh')"); pg.wait_for_timeout(200); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    r = pg.evaluate("() => [[...document.querySelectorAll('.hm-pop [data-hm-ship]')].map(s => s.value), [...document.querySelectorAll('.hm-pop [data-hm-fin]')].map(c => c.getAttribute('aria-pressed') === 'true')]")
    if r != [['fit:mf1', 'fit:mf2'], [False, True]]: out.append(f'the ship rows after a reload: {r}')
    ctx.close()

def link_cases(b, html, out, errs, parts):
    if parts is not None and 'link' not in parts: return
    ctx, pg = start(b, html, 1440, errs, fits=False)
    r = pg.evaluate("""() => { const [a, c] = ['J100001', 'J100009'].map(n => whNameIn(n)); whMake(); const S = whState(), res = {};
      const open = (k) => { whPopClose(); whPop('add'); const f = S.el.querySelector('.wh-addf'); res[k] = f.link.value; };
      open('empty'); whPop('add'); const f = S.el.querySelector('.wh-addf');
      f.sys.value = 'J100001'; whAddForm(f); res.afterOne = f.link.value; f.sys.value = 'J100009'; whAddForm(f); res.links = S.st.links.length;
      S.last = a; S.sel = null; open('you'); S.last = null; whSelect(c); open('sel'); S.last = a; whSelect(c); open('both');
      res.ids = [a, c]; return res; }""")
    a, c = r['ids']
    if r['empty'] != '': out.append(f'+ Add on an empty map isn\'t loose ({r["empty"]!r})')
    if r['afterOne'] != str(a) or r['links'] != 1: out.append(f'after an Add, Linked to isn\'t built again: {r["afterOne"]!r}, {r["links"]} connection(s)')
    if r['you'] != str(a): out.append(f'+ Add with you on the map: {r["you"]!r}')
    if r['sel'] != str(c): out.append(f'+ Add with a system selected: {r["sel"]!r}')
    if r['both'] != str(a): out.append(f'+ Add with both, where you are first: {r["both"]!r}')
    ctx.close()

def phone_cases(b, html, out, errs, parts):
    if parts is not None and 'phone' not in parts: return
    ctx, pg = start(b, html, 390, errs, h=844, touch=True)
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.wait_for_timeout(200)
    bx = pg.evaluate("""() => { const r = (e) => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; };
      const cs = [...document.querySelectorAll('.wh-ctl button, .wh-ctl summary.info-btn')].filter(e => e.offsetParent && getComputedStyle(e).display !== 'none').map(r);
      const rail = document.querySelector('.wh-box .wh-rail'); return {cs, rail: rail && !rail.hidden ? r(rail) : null}; }""")
    small = [c for c in bx['cs'] if c[2] < 43.5 or c[3] < 43.5]
    if small: out.append(f'a phone: toolbar controls under 44 x 44: {small[:3]}')
    ov = lambda p, q: p[0] < q[0] + q[2] - 0.5 and q[0] < p[0] + p[2] - 0.5 and p[1] < q[1] + q[3] - 0.5 and q[1] < p[1] + p[3] - 0.5
    if any(ov(p, q) for i, p in enumerate(bx['cs']) for q in bx['cs'][i + 1:]): out.append('a phone: toolbar controls overlap')
    if bx['rail'] and any(ov(p, bx['rail']) for p in bx['cs']): out.append(f'a phone: the toolbar covers the rail ({bx["rail"]})')
    pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    pg.click('.hm-pop [data-hm="add"]'); pg.select_option('.hm-pop [data-hm-ship="0"]', 'fit:mf1'); wait_masses(pg, 1)
    pg.click('.hm-pop [data-hm="go"]'); pg.wait_for_timeout(300)
    s = pg.evaluate("""() => { const p = document.querySelector('.hm-pop'); return {sw: p.scrollWidth - p.clientWidth, doc: document.documentElement.scrollWidth - innerWidth,
      ans: [...p.querySelectorAll('[data-hm-say]')].map(e => e.getBoundingClientRect().height)}; }""")
    if s['sw'] > 0 or s['doc'] > 0: out.append(f'a phone: sideways scroll (panel {s["sw"]} px, page {s["doc"]} px)')
    if not s['ans'] or min(s['ans']) < 43.5: out.append(f'a phone: answer buttons under 44 px ({s["ans"]})')
    g = pg.evaluate("""() => { const p = document.querySelector('.hm-pop'), bs = [...p.querySelectorAll('button')].filter(b => b.offsetParent && !b.disabled && !b.closest('.wh-poph'));
      return {n: p.querySelectorAll('.hm-sum .hm-sb button').length, max: getComputedStyle(p).maxHeight, small: bs.filter(b => b.getBoundingClientRect().height < 43.5).map(b => b.textContent.trim().slice(0, 24))}; }""")
    if g['n'] != 7 or g['max'] != '90%' or g['small']: out.append(f'a phone: the pinned line (088: seven icons), the sheet 90% during a run, 44 px buttons: {g}')
    if inside(pg): out.append('a phone: a pinned-line button runs past the panel')
    ctx.close()

COLD_LINE = 'Out cold first: going out hot is likelier to strand a ship.'
ONYX_FIT = {'v': 1, 'id': 'mf4', 'shipName': 'Onyx', 'fitName': 'Finisher', 'savedAt': '2026-11-20T00:00:00Z', 'eft': '[Onyx, Finisher]\nDamage Control II\n\n500MN Microwarpdrive II\n\nZero-Point Mass Entangler\n\nMedium Higgs Anchor I\n'}
def fast_cases(b, html, out, errs, parts):
    if parts is not None and 'fast' not in parts: return
    ctx, pg = start(b, html, 1440, errs)
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    k = pg.evaluate("([a, d]) => whLinkKey(a, d)", [ids['a'], ids['d']]); pg.select_option('.hm-pop [data-hm="link"]', k); pg.wait_for_timeout(100)
    for i, fid in enumerate(('mf1', 'mf3')):
        pg.click('.hm-pop [data-hm="add"]'); pg.select_option(f'.hm-pop [data-hm-ship="{i}"]', f'fit:{fid}'); pg.wait_for_timeout(100)
    wait_masses(pg, 2); pg.click('.hm-pop [data-hm="go"]'); pg.wait_for_timeout(400)
    # 078: the safe way and the faster one, side by side (D1); the faster one offered only when it is faster (D16), never picked for you
    W = """() => [...document.querySelectorAll('.hm-pop .hm-way')].map(b => ({on: b.getAttribute('aria-pressed') === 'true', hm: b.dataset.hm, t: b.textContent, tag: b.querySelector('.it-gtag').textContent, nested: b.querySelectorAll('button').length}))"""
    ws = pg.evaluate(W); now = pg.evaluate(NOW) or ''
    if 'Heron' not in now or 'Megathron' in now: out.append(f'the first step isn\'t the safe Heron trip: {now!r}')
    if len(ws) != 2 or [w['on'] for w in ws] != [True, False] or any(w['nested'] for w in ws): out.append(f'a slow safe plan: not two ways side by side, the safe one in use, nothing nested: {ws}'); ctx.close(); return
    if ws[0]['tag'] != 'Safe · slow' or 'Heron' not in ws[0]['t'] or not re.search(r'About 80\+ jumps · over \d+ h', ws[0]['t']): out.append(f'the safe way\'s card: {ws[0]}')
    if ws[1]['hm'] != 'fast' or ws[1]['tag'] != 'Risky · can strand' or not re.search(r'Megathron ?OUT ?(COLD|HOT)', ws[1]['t'], re.I) or not re.search(r'About [\d–]+\+? jumps · ', ws[1]['t']) or 'stuck' not in ws[1]['t']: out.append(f'the faster way\'s card: {ws[1]}')
    if 'Jumps remaining' in (pg.locator('.hm-pop .hm-stat').text_content() or ''): out.append('with two ways the status line still gives one plan\'s jumps')
    pg.click('.hm-pop .hm-way[aria-pressed="true"]'); pg.wait_for_timeout(200)
    if pg.evaluate("() => hmState().fast"): out.append('pressing the way in use changes it')
    pg.click('.hm-pop .hm-way[data-hm="fast"]'); pg.wait_for_timeout(300)
    ws = pg.evaluate(W); now = pg.evaluate(NOW) or ''
    if 'Megathron' not in now or len(ws) != 2 or [w['on'] for w in ws] != [False, True] or ws[1]['tag'] != 'Risky · can strand' or ws[0]['hm'] != 'safe': out.append(f'the faster way picked: {now!r} {ws}')
    if not re.search(r'About 80\+ jumps · over', ws[0]['t'] if ws else ''): out.append(f'the safe way\'s card keeps its own plan: {ws[:1]}')
    pg.click('.hm-pop .hm-way[data-hm="safe"]'); pg.wait_for_timeout(300)
    now = pg.evaluate(NOW) or ''
    if 'Heron' not in now or 'Megathron' in now: out.append(f'the safe way pressed doesn\'t bring the Heron trip back: {now!r}')
    pg.click('.hm-pop .hm-way[data-hm="fast"]'); pg.wait_for_timeout(300)
    pg.click('.hm-pop [data-hm-say="reduced"]'); pg.wait_for_timeout(300)
    h = pg.evaluate("() => { const H = hmState(); return [H.pl.hist.length, H.pl.hist[0] && H.pl.hist[0].short, H.step && H.step.isFast || false]; }")
    if h[0] != 1 or 'Megathron' not in (h[1] or '') or h[2]: out.append(f'after answering the faster jump: {h}')
    pg.click('.hm-pop [data-hm="undo"]'); pg.wait_for_timeout(300)
    now = pg.evaluate(NOW) or ''
    if 'Heron' not in now or pg.evaluate("() => hmState().fast"): out.append(f'Undo doesn\'t go back to the safe step: {now!r}')
    # D16: a faster step whose plan isn't faster gives one card
    d16 = pg.evaluate("""() => { const H = hmState(), st = H.step, now = Date.now(); if(!st || !st.fast) return null;
      return [!!hmWaysOf(H.pl, st, H, now), !!hmWaysOf(H.pl, st, {pv: {lo: 1, hi: 1, tlo: 60e3, thi: 60e3, cap: false}}, now), hmFaster({lo: 3, hi: 5, thi: 9e5, cap: false}, {lo: 3, hi: 5, thi: 9e5, cap: false})]; }""")
    if d16 != [True, False, False]: out.append(f'D16: the faster way offered when it isn\'t faster: {d16}')
    if any(COLD_LINE in w['t'] for w in ws): out.append(f'135: "Out cold first" on a faster way that was already the least stuck: {ws}')
    ctx.close()
    # 135: a D382 at less than 50%, Roll, the Megathron and an Onyx finisher: the faster card goes out cold and says why, in use too; the safe one never
    ctx, pg = start(b, html, 1440, errs)
    pg.evaluate("(f) => { const s = JSON.parse(localStorage.getItem('dscanMyShips')); s.fits.push(f); localStorage.setItem('dscanMyShips', JSON.stringify(s)); }", ONYX_FIT)
    pg.reload(); pg.wait_for_timeout(300); pg.evaluate("switchTab('wh')"); pg.wait_for_timeout(200)
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    setup_run(pg, ids, 'd', 'roll', ('mf1', 'mf4'), (1,))
    for on in (False, True):
        ws = pg.evaluate(W)
        if len(ws) != 2 or not re.search(r'Megathron ?OUT ?COLD', ws[1]['t'], re.I) or ws[1]['on'] != on or COLD_LINE not in ws[1]['t'] or COLD_LINE in ws[0]['t']: out.append(f'135: the faster card, {"in use" if on else "offered"}: {ws}'); break
        if not on: pg.click('.hm-pop .hm-way[data-hm="fast"]'); pg.wait_for_timeout(300)
    ctx.close()

CLICK = "(s) => { const e = document.querySelector(s); if(!e) return 'missing'; if(e.disabled) return 'disabled'; e.click(); return 'ok'; }"
ANSWER = """(avoid) => { const H = hmState(); if(!H.step || H.step.none) return null; const k = hmPossibleSays(H.pl, H.step).find(k => !avoid.includes(k)); if(!k) return null;
  document.querySelector(`.hm-pop [data-hm-say="${k}"]`).click(); return k; }"""
# replay = live: the run as the panel holds it against the run rebuilt from its saved log
SIG = """() => { const H = hmState(), a = H.pl, b = hmRunPl(H.run), sg = (p) => JSON.stringify([p.P.length, p.P[0], p.P[p.P.length - 1], p.obs, p.done, p.hist.map(x => x.short + x.obs),
  p.ships.map(s => [s.name, s.at, s.last, !!s.lost, !!s.pod, !!s.podHome]), p.free, p.part]); return [sg(a) === sg(b), sg(a).slice(0, 160), sg(b).slice(0, 160)]; }"""
STATE = "() => { const H = hmState(); return {log: H.run ? H.run.log.map(e => e.t) : null, ships: H.pl ? H.pl.ships.map(s => [s.name, s.at, !!s.lost, !!s.pod]) : null, rows: H.ships.map(r => r.fit || r.hull), step: H.step && H.step.g ? H.step.g.map(x => x.i) : null, part: !!(H.step && H.step.part), runs: hmRunsRead().length}; }"
NOW = "() => { const H = hmState(); return H.step && H.step.g ? hmShortTxt(H.pl, H.step) : null; }"
# 088 (D11, D12): More… went. What it held is on screen: the pinned line's icons (by name), the Saved runs tab, Done and Delete this run at the bottom
def more(pg, label, t=250, real=False):
    sel = ('.hm-pop [data-hm-tab="saved"]' if label.startswith('Saved Runs') else '.hm-pop [data-hm="delcur"]' if label == 'Delete this run'
           else '.hm-pop [data-hm="done"]' if label == 'Done' else f'.hm-pop .hm-sb button[aria-label="{label}"]')
    if not pg.locator(sel).count(): return 'missing'
    if pg.evaluate("(s) => document.querySelector(s).disabled", sel): return 'disabled'
    if real: pg.click(sel)
    else: pg.evaluate("(s) => document.querySelector(s).click()", sel)
    pg.wait_for_timeout(t); return 'ok'
def more_items(pg):   # what More… listed: the icons that can act, Saved runs (n), Done, Delete this run
    return pg.evaluate("""() => { const p = document.querySelector('.hm-pop'), n = hmRunsRead().length;
      return [...p.querySelectorAll('.hm-sb button:not(:disabled)')].map(b => b.getAttribute('aria-label')).concat(n ? [`Saved Runs (${n})`] : [],
        p.querySelector('[data-hm="done"]') ? ['Done'] : [], p.querySelector('[data-hm="delcur"]') ? ['Delete this run'] : []); }""")
def tab(pg, k, t=200): return clk(pg, f'.hm-pop [data-hm-tab="{k}"]', t)
def pick(pg, rids, t=200):   # 088 (D4): the Saved runs tab, these runs picked (the first alone, the rest Ctrl-clicked)
    tab(pg, 'saved'); pg.evaluate("() => { hmState().sel.clear(); hmState().sAsk = false; hmPaint(); }")
    for i, r in enumerate(rids): pg.click(f'.hm-pop [data-hm-row="{r}"] .hm-r2', modifiers=['Control'] if i else []); pg.wait_for_timeout(t)
def bar(pg, a, t=300): return clk(pg, f'.hm-pop [data-hm-la="{a}"]', t)
def clk(pg, s, t=250):
    r = pg.evaluate(CLICK, s); pg.wait_for_timeout(t); return r
def answer(pg, avoid=('gone',)):
    k = pg.evaluate(ANSWER, list(avoid)); pg.wait_for_timeout(300); return k
def setup_run(pg, ids, link, goal, rows, fins=()):
    pg.select_option('.hm-pop [data-hm="link"]', pg.evaluate("([a, o]) => whLinkKey(a, o)", [ids['a'], ids[link]])); pg.wait_for_timeout(100)
    pg.click(f'.hm-pop [data-hm-set="goal"][data-v="{goal}"]'); pg.wait_for_timeout(100)
    for i, r in enumerate(rows):
        pg.click('.hm-pop [data-hm="add"]')
        if r.startswith('mf'): pg.select_option(f'.hm-pop [data-hm-ship="{i}"]', f'fit:{r}')
        else: f = pg.locator(f'.hm-pop [data-hm-hull="{i}"]'); f.fill(r); f.dispatch_event('change')
        pg.wait_for_timeout(100)
    for i in fins: pg.click(f'.hm-pop [data-hm-fin="{i}"]'); pg.wait_for_timeout(80)
    wait_masses(pg, len(rows)); return clk(pg, '.hm-pop [data-hm="go"]', 400)
def inside(pg):
    return pg.evaluate("""() => { const p = document.querySelector('.hm-pop').getBoundingClientRect(); return [...document.querySelectorAll('.hm-pop .hm-sum .hm-sb button')].map(b => b.getBoundingClientRect())
      .filter(r => r.left < p.left - 0.5 || r.right > p.right + 0.5).length; }""")

def runs_cases(b, html, out, errs, parts):
    if parts is not None and 'runs' not in parts: return
    ctx, pg = start(b, html, 1440, errs)
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    opts = pg.evaluate("() => [...document.querySelectorAll('.hm-pop [data-hm=\"link\"] option')].map(o => o.textContent)")
    if any('mass mass' in o or 'mass crit' in o for o in opts) or not any('· mass <50%' in o for o in opts): out.append(f'the connection list\'s mass words: {opts}')
    if setup_run(pg, ids, 'd', 'crit', ['mf1', 'mf3'], fins=(1,)) != 'ok': out.append('Show the steps is off'); ctx.close(); return
    if inside(pg): out.append('1440: a pinned-line button runs past the panel')
    for _ in range(2): answer(pg)
    s0 = pg.evaluate(STATE)
    # + Finisher: its row, the finish side picked, Add off until its masses are known; added on the far side; Undo takes it back
    more(pg, '+ Finisher')
    row = pg.evaluate("() => { const r = document.querySelector('.hm-pop [aria-label=\"Add a finisher\"]'), at = document.querySelector('.hm-pop [data-hm-af=\"at\"]'), add = document.querySelector('.hm-pop [data-hm=\"afadd\"]'); return r ? [at && at.value, add && add.disabled] : null; }")
    if row != ['this', True]: out.append(f'+ Finisher\'s row (its side, Add off): {row}')
    f = pg.locator('.hm-pop [data-hm-af="hull"]'); f.fill('Buzzard'); f.dispatch_event('change')
    try: pg.wait_for_function("() => { const b = document.querySelector('.hm-pop [data-hm=\"afadd\"]'); return b && !b.disabled; }", timeout=60000)
    except Exception: out.append('+ Finisher\'s Add stays off once the Buzzard\'s masses are known')
    pg.select_option('.hm-pop [data-hm-af="at"]', 'other'); pg.wait_for_timeout(150); clk(pg, '.hm-pop [data-hm="afadd"]', 400)
    s1 = pg.evaluate(STATE)
    if s1['log'][-1:] != ['add'] or len(s1['ships']) != 3 or s1['ships'][2][:2] != ['Buzzard', 'other'] or s1['rows'][-1] != 'Buzzard': out.append(f'+ Finisher on the far side: {s1}')
    if not pg.evaluate("() => { const k = JSON.parse(localStorage.getItem('tvWhMass')); return k.ships.length === 3 && k.ships[2].fin && k.ships.every(r => Object.keys(r).every(x => ['fit', 'hull', 'fin'].includes(x))); }"): out.append('tvWhMass doesn\'t keep the finisher row in its form')
    clk(pg, '.hm-pop [data-hm="undo"]', 400); s2 = pg.evaluate(STATE)
    if s2['log'] != s0['log'] or len(s2['ships']) != 2 or s2['rows'] != s0['rows']: out.append(f'Undo doesn\'t take the finisher back: {s2}')
    more(pg, '+ Finisher'); f = pg.locator('.hm-pop [data-hm-af="hull"]'); f.fill('Buzzard'); f.dispatch_event('change')
    pg.wait_for_function("() => { const b = document.querySelector('.hm-pop [data-hm=\"afadd\"]'); return b && !b.disabled; }", timeout=60000); clk(pg, '.hm-pop [data-hm="afadd"]', 400)
    # Change → + Ship (its side asked) → Carry on; Undo goes back past it, the setup's rows as they were
    more(pg, 'Change ships or goal'); clk(pg, '.hm-pop [data-hm="add"]')
    at = pg.evaluate("() => { const s = document.querySelector('.hm-pop [data-hm-at=\"3\"]'); return s ? s.value : null; }")
    if at != 'this': out.append(f'a ship new to a run carried on doesn\'t ask its side (the finish side picked): {at}')
    f = pg.locator('.hm-pop [data-hm-hull="3"]'); f.fill('Thorax'); f.dispatch_event('change'); wait_masses(pg, 4)
    clk(pg, '.hm-pop [data-hm="goon"]', 400); s3 = pg.evaluate(STATE)
    if s3['log'][-1:] != ['carry'] or len(s3['ships']) != 4 or s3['ships'][3][:2] != ['Thorax', 'this'] or len(s3['rows']) != 4: out.append(f'Carry on with a new ship: {s3}')
    sg = pg.evaluate(SIG)
    if not sg[0]: out.append(f'replay isn\'t live after Carry on: {sg[1]} / {sg[2]}')
    clk(pg, '.hm-pop [data-hm="undo"]', 400); s4 = pg.evaluate(STATE)
    if s4['log'][-1:] != ['add'] or len(s4['ships']) != 3 or s4['rows'] != ['mf1', 'mf3', 'Buzzard']: out.append(f'Undo past Carry on (the rows back): {s4}')
    # five ships at most: + Finisher off with its title
    more(pg, 'Change ships or goal'); clk(pg, '.hm-pop [data-hm="add"]'); clk(pg, '.hm-pop [data-hm="add"]')
    for i in (3, 4): f = pg.locator(f'.hm-pop [data-hm-hull="{i}"]'); f.fill('Heron'); f.dispatch_event('change')
    wait_masses(pg, 5)
    if pg.locator('.hm-pop [data-hm="add"]').count(): out.append('+ Ship still shows with 5 ships')
    clk(pg, '.hm-pop [data-hm="goon"]', 400)
    fb = more_items(pg)
    if '+ Finisher' in fb or 'Ship lost' not in fb: out.append(f'More… at 5 ships: {fb}')
    if inside(pg): out.append('1440: a pinned-line button runs past the panel with five ships')
    clk(pg, '.hm-pop [data-hm="undo"]', 400); clk(pg, '.hm-pop [data-hm="undo"]', 400)
    sg = pg.evaluate(SIG)
    if not sg[0]: out.append(f'replay isn\'t live after the Undos: {sg[1]} / {sg[2]}')
    answer(pg); before = pg.evaluate("() => [hmState().run.id, hmShortTxt(hmState().pl, hmState().step), hmState().run.log.length]")
    # the page reloaded: the run comes back at the same step, Undo working
    pg.reload(); pg.wait_for_timeout(300); pg.evaluate("switchTab('wh')"); pg.wait_for_timeout(200)
    pg.evaluate("(a) => whSelect(a)", ids['a']); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(400)   # the system picked (no system is in focus after a reload)
    after = pg.evaluate("() => { const H = hmState(), u = document.querySelector('.hm-pop [data-hm=\"undo\"]'); return [H.run && H.run.id, H.step && H.step.g ? hmShortTxt(H.pl, H.step) : null, H.run && H.run.log.length, !!(u && !u.disabled)]; }")
    if after[:3] != before or not after[3]: out.append(f'a reload doesn\'t resume the run at the same step: {after[:3]} (was {before}), Undo {after[3]}')
    # a second run on another connection: both kept; Open, Delete asks, Keep it keeps
    first = after[0]
    more(pg, 'Change ships or goal'); pg.select_option('.hm-pop [data-hm="link"]', pg.evaluate("([a, o]) => whLinkKey(a, o)", [ids['a'], ids['rens']])); pg.wait_for_timeout(150)
    clk(pg, '.hm-pop [data-hm="go"]', 400); answer(pg)
    r2 = pg.evaluate("() => [hmRunsRead().map(r => r.id), hmState().run.id]") + [more_items(pg)]
    if len(r2[0]) != 2 or first not in r2[0] or 'Saved Runs (2)' not in r2[2]: out.append(f'two saved runs at once: {r2}')
    second = r2[1]
    pick(pg, [first]); bar(pg, 'open', 400)
    if pg.evaluate("() => hmState().run.id") != first: out.append('Open doesn\'t open the saved run')
    pick(pg, [second]); bar(pg, 'del')
    t = pop_text(pg) or ''
    if 'Delete 1 saved run? Its steps are forgotten.' not in t: out.append(f'Delete doesn\'t ask: {t[:200]!r}')
    clk(pg, '.hm-pop [data-wh-ask="hm-sdel-no"]')
    if pg.evaluate("() => hmRunsRead().length") != 2: out.append('Cancel doesn\'t keep the run')
    tab(pg, 'run')
    # WH-01: a refused save shows the red warning inside the pinned line, in view with the steps scrolled to the end; deleting the other run saves this one
    pg.evaluate("""() => { const lim = localStorage.getItem('tvWhMassRuns').length; window.__set = Storage.prototype.setItem;
      Storage.prototype.setItem = function(k, v){ if(k === 'tvWhMassRuns' && String(v).length > lim) throw new DOMException('full', 'QuotaExceededError'); return window.__set.call(this, k, v); }; }""")
    answer(pg)
    w = pg.evaluate("""() => { const p = document.querySelector('.hm-pop'), e = p.querySelector('.hm-sum .sa-warn[role="alert"]'); if(!e) return null; p.scrollTop = p.scrollHeight;
      const r = e.getBoundingClientRect(), q = p.getBoundingClientRect(), cs = getComputedStyle(e);
      return {txt: e.textContent, badge: !!e.querySelector('.ewar-badge.danger'), title: e.querySelector('.ctx').title, border: cs.borderTopColor, seen: r.top >= q.top - 1 && r.bottom <= q.bottom + 1}; }""")
    danger = pg.evaluate("() => getComputedStyle(document.documentElement).getPropertyValue('--danger').trim()")
    if not w: out.append('a refused save shows no WH-01 warning in the pinned line')
    else:
        if 'This run isn’t saved' not in w['txt'] or 'WH-01' not in w['txt'] or not w['badge'] or 'storage is full' not in w['title']: out.append(f'the WH-01 warning: {w}')
        if not w['seen']: out.append('the WH-01 warning isn\'t in view with the steps scrolled to the end')
        if w['border'] in ('rgba(0, 0, 0, 0)', '') or not danger: out.append(f'the WH-01 warning has no danger border ({w["border"]})')
    pick(pg, [second]); bar(pg, 'del'); clk(pg, '.hm-pop [data-wh-ask="hm-sdel"]', 400); tab(pg, 'run')
    gone = pg.evaluate("() => [!document.querySelector('.hm-pop .sa-warn'), hmRunsRead().map(r => [r.id, r.log.length]), hmState().run.log.length]")
    if not gone[0] or len(gone[1]) != 1 or gone[1][0][1] != gone[2]: out.append(f'deleting the other run doesn\'t save the open one: {gone}')
    pg.evaluate("() => { Storage.prototype.setItem = window.__set; }")
    # a finished run stays, with Delete this run
    if not pg.locator('.hm-pop [data-hm-say="gone"]').count(): clk(pg, '.hm-pop [data-hm="undo"]', 400)   # "no safe step left" has no answers
    pg.evaluate("() => document.querySelector('.hm-pop [data-hm-say=\"gone\"]').click()"); pg.wait_for_timeout(300)
    fin = pg.evaluate("() => [hmRunsRead().map(r => r.done), !!document.querySelector('.hm-pop [data-hm=\"delcur\"]')]")
    if not fin[0] or not fin[0][0] or not fin[1]: out.append(f'a finished run isn\'t kept with Delete this run: {fin}')
    ctx.close()

# 082 (Project doc roadmap/mass-delete-run-plan.md): More… › Delete this run during a run asks in the pinned line, one question at a time
ASKS = """() => [...document.querySelectorAll('.hm-pop .wh-ask')].map(e => (e.closest('li') ? 'row:' : '') + (/^Delete the saved run /.test(e.textContent) ? 'delete' : /^Start over\\? /.test(e.textContent) ? 'start over' : e.textContent.slice(0, 30)))"""
def delrun_cases(b, html, out, errs, parts):
    if parts is not None and 'runs' not in parts: return
    for w, touch in ((1440, False), (390, True)):
        t = f'082 ({w} px)'
        ctx, pg = start(b, html, w, errs, h=844 if touch else 900, touch=touch)
        ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
        if setup_run(pg, ids, 'd', 'crit', ['mf1', 'mf3']) != 'ok': out.append(f'{t}: Show the steps is off'); ctx.close(); continue
        for _ in range(2): answer(pg)
        rid = pg.evaluate("() => hmState().run.id")
        if touch: pg.evaluate("() => { const p = document.querySelector('.hm-pop'); p.scrollTop = p.scrollHeight; }"); pg.wait_for_timeout(100)   # the steps scrolled
        more(pg, 'Delete this run', real=True); a = pg.evaluate(ASKS)
        if a != ['delete']: out.append(f'{t}: More… › Delete this run during a run: the questions shown are {a}')
        if touch:
            # both questions inside the pinned line, so they stay in view with the steps scrolled (the build: below it they were hidden behind it)
            SEEN = """() => { const p = document.querySelector('.hm-pop'), e = p.querySelector('.wh-ask'); if(!e) return null; const r = e.getBoundingClientRect(), q = p.getBoundingClientRect();
              return {scrolled: p.scrollTop > 40, pinned: !!e.closest('.hm-sum'), seen: r.top >= q.top - 1 && r.bottom <= Math.min(q.bottom, innerHeight) + 1, doc: document.documentElement.scrollWidth - innerWidth,
                small: [...e.querySelectorAll('button')].filter(x => x.getBoundingClientRect().height < 43.5).length}; }"""
            v = pg.evaluate(SEEN)
            if not v or not v['scrolled'] or not v['pinned'] or not v['seen'] or v['doc'] > 0 or v['small']: out.append(f'{t}: the delete question in the pinned line and in view with the steps scrolled, no sideways scroll, 44 px: {v}')
            clk(pg, '.hm-pop [data-wh-ask="hm-del-no"]'); more(pg, 'Start over', real=True); v = pg.evaluate(SEEN)
            if not v or not v['pinned'] or not v['seen']: out.append(f'{t}: Start over? in the pinned line and in view with the steps scrolled: {v}')
            ctx.close(); continue
        clk(pg, '.hm-pop [data-wh-ask="hm-del-no"]')
        k = pg.evaluate("(id) => [hmRunsRead().some(r => r.id === id), !!hmState().pl, document.querySelectorAll('.hm-pop .wh-ask').length]", rid)
        if k != [True, True, 0]: out.append(f'{t}: Keep it doesn\'t keep the run open (saved, open, questions): {k}')
        # Start over? and Delete this run take each other's place
        more(pg, 'Start over'); more(pg, 'Delete this run'); a1 = pg.evaluate(ASKS)
        more(pg, 'Start over'); a2 = pg.evaluate(ASKS); clk(pg, '.hm-pop [data-wh-ask="hm-rs-no"]')
        if a1 != ['delete'] or a2 != ['start over']: out.append(f'{t}: Start over? and Delete stack: {a1} then {a2}')
        # 088: Saved runs is a tab; its bar's Delete asks in the bar, the only question on that tab
        pick(pg, [rid]); bar(pg, 'del'); a3 = pg.evaluate(ASKS); clk(pg, '.hm-pop [data-wh-ask="hm-sdel-no"]'); tab(pg, 'run')
        if len(a3) != 1 or not a3[0].startswith('Delete 1 saved run? Its'): out.append(f'{t}: the Saved runs tab\'s Delete: the questions shown are {a3}')
        # Change ships or goal drops a waiting delete question (no question left on the run's row in the setup)
        more(pg, 'Delete this run'); more(pg, 'Change ships or goal'); a5 = pg.evaluate("() => [!!hmState().pl, hmState().delAsk || null]") + [pg.evaluate(ASKS)]
        if a5 != [False, None, []]: out.append(f'{t}: Change ships or goal keeps the delete question: {a5}')
        clk(pg, '.hm-pop [data-hm="goon"]', 400)
        if not pg.evaluate("() => !!hmState().pl"): out.append(f'{t}: Carry on after Change doesn\'t reopen the run'); ctx.close(); continue
        # Delete: the run is gone, back to the setup
        more(pg, 'Delete this run'); clk(pg, '.hm-pop [data-wh-ask="hm-del"]', 400)
        g = pg.evaluate("(id) => [hmRunsRead().some(r => r.id === id), !!hmState().pl, !!document.querySelector('.hm-pop [data-hm=\"go\"]'), document.querySelectorAll('.hm-pop .wh-ask').length]", rid)
        if g != [False, False, True, 0]: out.append(f'{t}: Delete (saved, open, setup shown, questions): {g}')
        ctx.close()

# 085 (Project doc roadmap/mass-done-plan.md, mockup Claude outputs/mass_done_mockup.html; the owner: "Done", "back to empty", "add the ability to pin
# runs so you can easily see the steps and results from that run"): Done on a finished run, "Pick a hole", pins and their order, rows unfolding
DONE_ST = """() => { const H = hmState(), s = document.querySelector('.hm-pop select[data-hm="link"]'), go = document.querySelector('.hm-pop [data-hm="go"]'), t = document.querySelector('.hm-pop [data-hm-tab][aria-selected="true"]');
  return {pl: !!H.pl, run: !!H.run, runs: hmRunsRead().map(r => [r.id, r.done]), ships: H.ships.length, sel: s ? s.value : null, selTxt: s && s.selectedOptions[0] ? s.selectedOptions[0].textContent : null,
    ty: !!document.querySelector('.hm-pop [data-hm="ty"]'), go: go ? go.disabled : null, focus: document.activeElement === s, tab: t ? t.dataset.hmTab + ':' + t.textContent.trim() : null}; }"""
PRIMARY = "() => [...document.querySelectorAll('.hm-pop .mys-primary')].map(b => b.dataset.hm || b.textContent.trim())"
STORED_PIN = "(id) => { const r = hmRunsRead().find(x => x.id === id); return r ? ('pin' in r ? r.pin : 'none') : 'gone'; }"
SIZES = """() => { const p = document.querySelector('.hm-pop'); return {small: [...p.querySelectorAll('button')].filter(x => !x.disabled && x.offsetParent && x.getBoundingClientRect().height < 43.5).map(x => x.textContent.trim().slice(0, 20)),
  doc: document.documentElement.scrollWidth - innerWidth, pop: p.scrollWidth - p.clientWidth}; }"""
def finish(pg, ids, link='d', rows=('mf1', 'mf3')):
    if setup_run(pg, ids, link, 'crit', list(rows)) != 'ok': return None
    answer(pg); pg.evaluate("() => document.querySelector('.hm-pop [data-hm-say=\"gone\"]').click()"); pg.wait_for_timeout(300)
    return pg.evaluate("() => hmState().pl && hmState().pl.done ? hmState().run.id : null")
def done_cases(b, html, out, errs, parts):
    if parts is not None and 'done' not in parts: return
    ctx, pg = start(b, html, 1440, errs)
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    rid = finish(pg, ids)
    if not rid: out.append('085: no finished run to test'); ctx.close(); return
    # D1: the end card: Done the one main action, then Delete this run; 088 (D14): its pin at the card's top right
    acts = pg.evaluate("() => { const b = document.querySelector('.hm-pop [data-hm=\"done\"]'); return b ? [...b.parentElement.querySelectorAll('button')].map(x => x.textContent.trim()) : null; }")
    if pg.evaluate(PRIMARY) != ['done'] or acts != ['Done', 'Delete this run'] or pg.locator('.hm-pop .hm-end .hm-top [data-hm-pin]').count() != 1: out.append(f'085 D1, 088 D14: the end card ({acts}, pin at the top {pg.locator(".hm-pop .hm-end .hm-top [data-hm-pin]").count()}), main actions {pg.evaluate(PRIMARY)}')
    # D2: a finished run offers Done, not Start over
    mi = more_items(pg)
    if 'Done' not in mi or 'Start over' in mi: out.append(f'085 D2: a finished run\'s actions: {mi}')
    # D3: Pin on the end card is stored, kept through Undo (the run saves again) and through another answer
    pg.click(f'.hm-pop .hm-top [data-hm-pin="{rid}"]'); pg.wait_for_timeout(200)
    pf = pg.evaluate("(id) => [document.activeElement && document.activeElement.dataset.hmPin === id, document.activeElement && document.activeElement.getAttribute('aria-pressed')]", rid)
    if pg.evaluate(STORED_PIN, rid) is not True or pf != [True, 'true']: out.append(f'085 D3: Pin on the end card (stored {pg.evaluate(STORED_PIN, rid)}, focus and pressed {pf})')
    clk(pg, '.hm-pop [data-hm="undo"]', 400)
    if pg.evaluate(STORED_PIN, rid) is not True: out.append('085 D3: Undo (the run saved again) drops the pin')
    pg.evaluate("() => document.querySelector('.hm-pop [data-hm-say=\"gone\"]').click()"); pg.wait_for_timeout(300)
    # D1, D4: Done: the run closed and kept, the ships kept, "Pick a hole", no Type box, Show the steps off, the focus on the picker; 088 (D10) New run
    pg.click('.hm-pop [data-hm="done"]'); pg.wait_for_timeout(300); st = pg.evaluate(DONE_ST)
    want = {'pl': False, 'run': False, 'ships': 2, 'sel': '-', 'selTxt': 'Pick a hole', 'ty': False, 'go': True, 'focus': True, 'tab': 'run:New Run'}
    if any(st[k] != v for k, v in want.items()) or not any(r[0] == rid and r[1] for r in st['runs']): out.append(f'085 D1/D4, 088 D10: after Done: {st}')
    # any pick ends it: a connection turns Show the steps on; "Another hole (type it)" shows the Type box
    pg.select_option('.hm-pop [data-hm="link"]', pg.evaluate("([a, o]) => whLinkKey(a, o)", [ids['a'], ids['rens']])); pg.wait_for_timeout(150)
    wait_masses(pg, 2); g = pg.evaluate("() => { const s = document.querySelector('.hm-pop select[data-hm=\"link\"]'), go = document.querySelector('.hm-pop [data-hm=\"go\"]'); return [[...s.options].some(o => o.value === '-'), go && go.disabled]; }")
    if g != [False, False]: out.append(f'085 D4: a connection picked after Done ("Pick a hole" still listed, Show the steps off): {g}')
    pg.select_option('.hm-pop [data-hm="link"]', ''); pg.wait_for_timeout(150)
    if not pg.locator('.hm-pop [data-hm="ty"]').count(): out.append('085 D4: "Another hole (type it)" after Done shows no Type box')
    # Done from more() does the same; the panel opened again ends "Pick a hole" (the build review)
    rid2 = finish(pg, ids, 'rens')
    if not rid2: out.append('085: no second finished run')
    else:
        more(pg, 'Done', 300); st2 = pg.evaluate(DONE_ST)
        if st2['pl'] or st2['run'] or st2['sel'] != '-': out.append(f'085 D2: Done: {st2}')
        pg.evaluate("() => whPopClose()"); pg.wait_for_timeout(150); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(300)
        if pg.evaluate("() => [hmState().pick, document.querySelector('.hm-pop select[data-hm=\"link\"]').value]")[0]: out.append('085: "Pick a hole" kept after the panel is opened again')
    # D7: Unpin from the Saved runs tab's bar (088, D5; Unpin removes the key)
    pick(pg, [rid]); bar(pg, 'pin')
    if pg.evaluate(STORED_PIN, rid) != 'none': out.append(f'085 D7: Unpin leaves {pg.evaluate(STORED_PIN, rid)}')
    # D5: with nothing pinned both sections show, Pinned saying it's empty (088, D6); then pinned by type A to Z then newest, the rest newest first
    e = pg.evaluate("() => [[...document.querySelectorAll('.hm-pop [data-hm-sec]')].map(b => b.textContent), (document.getElementById('hmSec-pin') || {}).textContent]")
    if e[0] != ['Pinned', 'Other runs'] or 'Pin a run to keep it here, at the top.' not in (e[1] or ''): out.append(f'085 D5, 088 D6: nothing pinned: {e}')
    pg.evaluate("""(rid) => { const rs = hmRunsRead(), b = rs.find(r => r.id === rid), t = Date.now(), mk = (id, code, upd, pin, log) => ({...JSON.parse(JSON.stringify(b)), id, code, upd, made: upd, log: log || b.log, ...(pin ? {pin: true} : {})});
      localStorage.setItem('tvWhMassRuns', JSON.stringify({v: 1, runs: rs.concat([mk('p1', 'D382', t - 9e5, true), mk('p2', 'B274', t - 5e6, true), mk('p3', 'D382', t - 1e5, true), mk('o1', 'B274', t - 2e5, false, []), mk('o2', 'D382', t - 5e4, false)])})); hmPaint(); }""", rid)
    got = pg.evaluate("() => [...document.querySelectorAll('.hm-pop .hm-sec')].flatMap(s => ['#' + s.querySelector('[data-hm-sec]').textContent].concat([...s.querySelectorAll('[data-hm-row]')].map(r => r.dataset.hmRow)))")
    stored = pg.evaluate("() => hmRunsRead().map(r => [r.id, r.code, r.upd || r.made, !!r.pin])")
    pin = [x[0] for x in sorted([x for x in stored if x[3]], key=lambda x: (x[1], -x[2]))]; rest = [x[0] for x in sorted([x for x in stored if not x[3]], key=lambda x: -x[2])]
    if got != ['#Pinned'] + pin + ['#Other runs'] + rest or pin != ['p2', 'p3', 'p1']: out.append(f'085 D5: the order {got} (wanted {pin} then {rest})')
    # D6: a row unfolds to its result and steps without opening it; two at once; an unfinished one says so
    clk(pg, f'.hm-pop [data-hm-rx="{rid}"]'); clk(pg, '.hm-pop [data-hm-rx="o1"]')
    u = pg.evaluate("""(rid) => { const one = (id) => { const b = document.querySelector(`.hm-pop [data-hm-rx="${id}"]`), li = b.closest('li'), p = li.querySelector('.hm-rres');
        return [b.getAttribute('aria-expanded'), p ? p.textContent : null, li.querySelectorAll('ol.hm-done li').length, p ? p.id === b.getAttribute('aria-controls') : false]; };
      const r = hmRunsRead().find(x => x.id === rid); return {a: one(rid), o: one('o1'), n: r.n, txt: hmDoneTxt(hmRunPl(r)), pl: !!hmState().pl, focus: document.activeElement && document.activeElement.dataset.hmRx}; }""", rid)
    if u['a'] != ['true', u['txt'], u['n'], True] or u['o'][0] != 'true' or not (u['o'][1] or '').startswith('Not finished') or u['o'][2] != 0 or u['pl'] or u['focus'] != 'o1': out.append(f'085 D6: rows unfolded: {u}')
    clk(pg, f'.hm-pop [data-hm-rx="{rid}"]')
    if pg.evaluate("(id) => !!document.querySelector(`.hm-pop [data-hm-rx='${id}']`).closest('li').querySelector('.hm-rres')", rid): out.append('085 D6: a row pressed again stays unfolded')
    # D3: a pin set in another tab survives the open run's save
    pick(pg, ['o2']); bar(pg, 'open', 400)
    if pg.evaluate("() => hmState().run && hmState().run.id") != 'o2': out.append('085: Open on o2 doesn\'t open it')
    else:
        clk(pg, '.hm-pop [data-hm="undo"]', 400)
        pg.evaluate("() => { const rs = hmRunsRead(); rs.find(r => r.id === 'o2').pin = true; localStorage.setItem('tvWhMassRuns', JSON.stringify({v: 1, runs: rs})); }")
        answer(pg)
        if pg.evaluate(STORED_PIN, 'o2') is not True: out.append('085 D3: a pin set in another tab is lost when the open run saves')
    ctx.close()
    # a phone: Done and Saved runs with a row unfolded, 44 px, no sideways scroll
    ctx, pg = start(b, html, 390, errs, h=844, touch=True)
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    rid = finish(pg, ids)
    if not rid: out.append('085 (390 px): no finished run'); ctx.close(); return
    v1 = pg.evaluate(SIZES); clk(pg, '.hm-pop [data-hm="done"]', 300); pick(pg, [rid]); bar(pg, 'pin'); clk(pg, f'.hm-pop [data-hm-rx="{rid}"]')
    v2 = pg.evaluate(SIZES)
    if v1['small'] or v2['small'] or max(v1['doc'], v1['pop'], v2['doc'], v2['pop']) > 0: out.append(f'085 (390 px): the end card {v1}, Saved runs {v2}')
    ctx.close()

def timing_case(b, html, out, errs, parts):
    if parts is not None and 'runs' not in parts: return
    ctx, pg = start(b, html, 1440, errs)
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    setup_run(pg, ids, 'd', 'crit', ['mf1', 'mf2', 'mf3', 'Buzzard', 'Megathron'], fins=(1, 2, 3))
    t = pg.evaluate("() => { const H = hmState(); const t0 = performance.now(); for(let k = 0; k < 3; k++) hmPaint(); return [(performance.now() - t0) / 3, H.pl.ships.filter(s => s.fin).length, H.pl.ships.length]; }")
    print(f'TIME the Mass panel\'s redraw with {t[2]} ships, {t[1]} finishers: {t[0]:.0f} ms (headless Chromium)')
    if t[2] != 5 or t[1] != 3: out.append(f'the timing run isn\'t 5 ships and 3 finishers: {t}')
    ctx.close()

def empty_cases(b, html, out, errs, parts):   # with no system on the map the steps said "null → the other side"
    if parts is not None and 'empty' not in parts: return
    ctx, pg = start(b, html, 1440, errs); pg.evaluate("switchTab('wh')"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    f = pg.locator('.hm-pop [data-hm="ty"]'); f.fill('H900'); f.dispatch_event('change'); pg.wait_for_timeout(100)
    pg.click('.hm-pop [data-hm="add"]'); pg.select_option('.hm-pop [data-hm-ship="0"]', 'fit:mf1'); wait_masses(pg, 1); pg.click('.hm-pop [data-hm="go"]'); pg.wait_for_timeout(400)
    t = pop_text(pg) or ''
    if 'here → the other side' not in t or 'null' in t: out.append(f'the steps on an empty map: {t[:200]!r}')
    ctx.close()

def lost_cases(b, html, out, errs, parts):
    if parts is not None and 'lost' not in parts: return
    ctx, pg = start(b, html, 1440, errs)
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    # L1: lost alone in its step on the finish side (the Phobos is the finisher, so the Megathron goes alone)
    setup_run(pg, ids, 'rens', 'roll', ['mf1', 'mf2'], fins=(1,))
    st = pg.evaluate(STATE); i = st['step'][0] if st['step'] and len(st['step']) == 1 else None
    if i is None: out.append(f'L1: step 1 isn\'t one ship: {st}'); ctx.close(); return
    more(pg, 'Ship lost')
    row = pg.evaluate("() => { const s = document.querySelector('.hm-pop [data-hm-lf=\"i\"]'), g = document.querySelector('.hm-pop [data-hm=\"lfgo\"]'); return s ? [[...s.options].map(o => o.textContent), g.disabled] : null; }")
    if not row or not row[1] or len(row[0]) != 3 or not any('in this step' in o for o in row[0]) or not all(' · in ' in o for o in row[0][1:]): out.append(f'L1: the Ship lost row: {row}')
    pg.select_option('.hm-pop [data-hm-lf="i"]', str(i)); pg.wait_for_timeout(150)
    q = pg.evaluate("() => [!!document.querySelector('.hm-pop [data-hm-lf=\"others\"]'), !!document.querySelector('.hm-pop [data-hm-lf=\"pod\"]'), document.querySelector('.hm-pop [aria-label=\"A ship was lost\"]').textContent.includes('answer the step first'), document.querySelector('.hm-pop [data-hm=\"lfgo\"]').disabled]")
    if q != [False, False, True, False]: out.append(f'L1: lost alone on the finish side asks more ({q})')
    clk(pg, '.hm-pop [data-hm="lfgo"]', 400); s1 = pg.evaluate(STATE)
    if s1['log'][-1:] != ['lost'] or not s1['ships'][i][2] or (s1['step'] and i in s1['step']) or 'mf1' in s1['rows'] or '(lost)' not in (pg.locator('#whMassDet').text_content() or ''):
        out.append(f'L1: marked lost: {s1}')
    clk(pg, '.hm-pop [data-hm="undo"]', 400); s2 = pg.evaluate(STATE)
    if s2['ships'][i][2] or 'mf1' not in s2['rows'] or s2['log']: out.append(f'L1: Undo doesn\'t put the ship back: {s2}')
    # L2: two Megathrons out, coming back as one step; one lost before it jumped, on the far side: the other's part waits, then its pod comes home
    more(pg, 'Change ships or goal'); pg.evaluate("() => { const H = hmState(); H.ships = []; hmSave(); H.prev = null; hmPaint(); }"); pg.wait_for_timeout(150)
    setup_run(pg, ids, 'rens', 'roll', ['mf1', 'mf1'])
    for _ in range(4):
        st = pg.evaluate("() => { const H = hmState(); return H.step && H.step.g ? [H.step.g.length, H.step.dir, H.pl.ships.map(s => s.at)] : null; }")
        if st and st[0] == 2 and all(a == 'other' for a in st[2]): break
        answer(pg)
    if not st or st[0] != 2 or not all(a == 'other' for a in st[2]): out.append(f'L2: no step with both Megathrons coming in: {st}'); ctx.close(); return
    more(pg, 'Ship lost'); pg.select_option('.hm-pop [data-hm-lf="i"]', '1'); pg.wait_for_timeout(150)
    q = pg.evaluate("() => [document.querySelector('.hm-pop [data-hm-lf=\"others\"]') && document.querySelector('.hm-pop [data-hm-lf=\"others\"]').value, document.querySelector('.hm-pop [data-hm-lf=\"pod\"]') && document.querySelector('.hm-pop [data-hm-lf=\"pod\"]').value]")
    if q != ['keep', 'home']: out.append(f'L2: lost in a group step on the far side: {q}')
    try: pg.wait_for_function("() => /The pod \\(\\d[\\d,]* t\\) gets a step of its own, home\\./.test(document.querySelector('.hm-pop [aria-label=\"A ship was lost\"]').textContent)", timeout=60000)
    except Exception: out.append('L2: the pod\'s mass never shows')
    clk(pg, '.hm-pop [data-hm="lfgo"]', 400)
    p = pg.evaluate("() => { const H = hmState(); return [!!H.step.part, H.step.g.map(x => x.i), document.querySelector('.hm-pop').textContent.includes('Part of this step:'), H.pl.ships.map(s => [s.name, s.at, !!s.lost, !!s.pod])]; }")
    if not p[0] or p[1] != [0] or not p[2] or len(p[3]) != 3 or not p[3][2][3]: out.append(f'L2: the part step held for its answer, the pod added: {p}')
    answer(pg)
    p = pg.evaluate("() => { const H = hmState(); return [H.step && H.step.g ? H.step.g.map(x => H.pl.ships[x.i].name) : null, !!(H.step && H.step.part)]; }")
    if not p[0] or len(p[0]) != 1 or 'pod' not in p[0][0] or p[1]: out.append(f'L2: after the part step, the pod\'s step home: {p}')
    answer(pg)
    p = pg.evaluate("() => { const H = hmState(); return [H.pl.ships[2].podHome, document.querySelector('#whMassDet').textContent, H.step && H.step.g ? H.step.g.map(x => x.i) : null]; }")
    if not p[0] or '’s pod (home)' not in p[1] or (p[2] and 2 in p[2]): out.append(f'L2: the pod home leaves the run: {p}')
    sg = pg.evaluate(SIG)
    if not sg[0]: out.append(f'L2: replay isn\'t live: {sg[1]} / {sg[2]}')
    clk(pg, '.hm-pop [data-hm="undo"]', 400); clk(pg, '.hm-pop [data-hm="undo"]', 400)
    if not pg.evaluate("() => !!hmState().step.part"): out.append('L2: Undo doesn\'t go back to the part step')
    # L3: the last ship of a part step lost: the step wasn't made; L5: every ship lost
    more(pg, 'Ship lost'); pg.select_option('.hm-pop [data-hm-lf="i"]', '0'); pg.wait_for_timeout(150); pg.select_option('.hm-pop [data-hm-lf="pod"]', 'no'); pg.wait_for_timeout(150); clk(pg, '.hm-pop [data-hm="lfgo"]', 400)
    p = pg.evaluate("() => { const H = hmState(); return [!!(H.step && H.step.part), H.step && H.step.g ? H.step.g.map(x => H.pl.ships[x.i].name) : null]; }")
    if p[0] or not p[1] or not all('pod' in n for n in p[1]): out.append(f'L3: the last ship of a part step lost: {p}')
    more(pg, 'Ship lost'); pg.select_option('.hm-pop [data-hm-lf="i"]', '2'); pg.wait_for_timeout(150); clk(pg, '.hm-pop [data-hm="lfgo"]', 400)
    p = [pg.evaluate("() => document.querySelector('.hm-pop .hm-now') && document.querySelector('.hm-pop .hm-now').textContent"), 'Ship lost' not in more_items(pg)]
    if not p[0] or 'No ships left: add one with + Finisher, or with Change.' not in p[0] or not p[1]: out.append(f'L5: every ship lost: {p}')
    # L4: the finisher lost: "add one with + Finisher" (before, 080: the Heron, the only safe trip, is the step in use, tagged Safe; the way beside it,
    # the faster one when its plan is faster, doesn't send the Heron, D6); L6: a replacement on Carry on, on the far side, not matched to the lost one
    more(pg, 'Change ships or goal'); pg.evaluate("() => { const H = hmState(); H.ships = []; hmSave(); H.prev = null; hmPaint(); }"); pg.wait_for_timeout(150)
    setup_run(pg, ids, 'd', 'crit', ['mf1', 'mf3'], fins=(1,))
    p = pg.evaluate("""() => { const H = hmState(), on = document.querySelector('.hm-pop .hm-way[aria-pressed="true"]') || document.querySelector('.hm-pop .hm-now'),
        other = [...document.querySelectorAll('.hm-pop .hm-way[aria-pressed="false"]')].map(e => e.querySelector('.hm-do').textContent);
      return [H.step.risk, H.step.g.map(x => H.pl.ships[x.i].name), on && on.querySelector('.it-gtag').textContent, on && on.querySelector('.hm-do').textContent, other]; }""")
    if p[0] != 0 or p[1] != ['Heron'] or not (p[2] or '').startswith('Safe') or 'Heron' not in (p[3] or '') or any('Heron' in o for o in p[4]): out.append(f'L4/080: Crit, the Heron the only safe trip: the step in use isn\'t it, Safe, or the way beside it sends it: {p}')
    more(pg, 'Ship lost'); pg.select_option('.hm-pop [data-hm-lf="i"]', '1'); pg.wait_for_timeout(150); clk(pg, '.hm-pop [data-hm="lfgo"]', 400)
    t = pop_text(pg) or ''
    if 'add one with + Finisher' not in t: out.append(f'L4: the finisher lost: {t[t.find("No fully"):][:240]!r}')
    answer(pg)
    more(pg, 'Change ships or goal'); clk(pg, '.hm-pop [data-hm="add"]')
    n = pg.evaluate("() => hmState().ships.length - 1")
    pg.select_option(f'.hm-pop [data-hm-ship="{n}"]', 'fit:mf3'); pg.wait_for_timeout(150); pg.select_option(f'.hm-pop [data-hm-at="{n}"]', 'other'); pg.wait_for_timeout(150)
    wait_masses(pg, n + 1); clk(pg, '.hm-pop [data-hm="goon"]', 400)
    p = pg.evaluate("() => hmState().pl.ships.filter(s => !s.lost).map(s => [s.name, s.at, s.last.out + s.last.back])")
    if ['Heron', 'other', 0] not in p: out.append(f'L6: the replacement Heron isn\'t on the far side as a new ship: {p}')
    ctx.close()

# ---- 078 (Project doc roadmap/mass-redesign-plan.md, layout F): the gauge, the status line, the tags, the answers in the gauge's order and colours with
# the next jump under each, the setup's segments, More…'s menu (the panel stays open under it), "> 50%" cyan in the connection list too
COLOR = "(v) => { const e = document.createElement('i'); e.style.color = `var(${v})`; document.body.appendChild(e); const c = getComputedStyle(e).color; e.remove(); return c; }"
GAUGE = """() => { const H = hmState(), pl = H.pl, st = H.step, g = document.querySelector('.hm-pop .hm-gauge'); if(!g || !st || st.none) return null;
  const trs = [...g.querySelectorAll('.hg-tr')], mk = trs.map(t => [...t.querySelectorAll('.hg-mk')].map(m => parseFloat(m.style.left))), lab = [...g.querySelectorAll('.hg-lab > span')].map(e => e.getBoundingClientRect().width);
  const d = Math.max(st.m, st.need || 0), can = hmShare(pl.P, d) > 0;
  return {obs: pl.obs, rows: trs.length, want: st.need > st.m + 1 ? 3 : 2, now: mk[0], lab, cl: g.querySelectorAll('.hg-tr.cl').length > 0, say: !!g.querySelector('.hg-say'), can,
    stat: document.querySelector('.hm-pop .hm-stat').textContent, ways: document.querySelectorAll('.hm-pop .hm-way').length, nested: document.querySelectorAll('.hm-pop .hm-way button').length,
    head: [...document.querySelectorAll('.hm-pop .wh-note')].some(e => e.textContent === 'Status after this jump:'),
    ans: [...document.querySelectorAll('.hm-pop .hm-ans button')].map(b => [b.dataset.hmSay, b.querySelector('.hm-aw').textContent, getComputedStyle(b.querySelector('.hm-aw')).color, b.querySelector('.d').textContent]),
    possible: hmPossibleSays(pl, st)}; }"""
SECT = {'fresh': (50, 100), 'stable': (50, 100), 'reduced': (10, 50), 'critical': (0, 10)}
def redesign_cases(b, html, out, errs, parts):
    if parts is not None and 'redesign' not in parts: return
    ctx, pg = start(b, html, 1440, errs)
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    col = {k: pg.evaluate(COLOR, v) for k, v in (('gone', '--text-dim'), ('critical', '--danger'), ('reduced', '--amber'), ('stable', '--cyan'), ('fresh', '--cyan'))}
    # the setup (D7, D14): Show Info's words in the gauge's order and colours, the goal and the end side as segments
    seg = pg.evaluate("() => [...document.querySelectorAll('.hm-pop [data-hm-set=\"st\"]')].map(b => [b.dataset.v, b.textContent, getComputedStyle(b).color])")
    if [x[1] for x in seg] != ['< 10%', '< 50%', '> 50%', 'Fresh'] or any(x[2] != col[x[0]] for x in seg): out.append(f'D14: the setup\'s Show Info segments: {seg}')
    if pg.locator('.hm-pop [data-hm-set="goal"]').count() != 2 or pg.locator('.hm-pop [data-hm-set="fin"]').count() != 2 or pg.locator('.hm-pop select[data-hm="st"], .hm-pop select[data-hm="goal"]').count(): out.append('the setup: Goal and End up in aren\'t segments')
    pg.click('.hm-pop [data-hm-set="st"][data-v="fresh"]'); pg.wait_for_timeout(100)
    for i, fid in enumerate(('mf1', 'mf2')):
        pg.click('.hm-pop [data-hm="add"]'); pg.select_option(f'.hm-pop [data-hm-ship="{i}"]', f'fit:{fid}'); pg.wait_for_timeout(100)
    pg.click('.hm-pop [data-hm-fin="1"]'); wait_masses(pg, 2); pg.wait_for_timeout(200)
    pre = pg.locator('.hm-pop .hm-pre').text_content() or ''
    if not re.search(r'^(Safe|Safe · slow|May need a risky trip) About [\d–+]+ jumps? · ', pre): out.append(f'D7: the estimate before you start: {pre!r}')
    if pg.evaluate("() => hmState().st") != 'fresh': out.append('a Show Info segment doesn\'t set what it says now')
    pg.click('.hm-pop [data-hm="go"]'); pg.wait_for_timeout(400)
    # 081 D5: the lines under the answers that the look-ahead hadn't decided ("then …") are filled in after the draw
    try: pg.wait_for_function("() => { const d = [...document.querySelectorAll('.hm-pop .hm-ans .d')]; return d.length === 4 && d.every(e => e.textContent && e.textContent !== 'then …'); }", timeout=8000)
    except Exception: out.append(f'081 D5: the "then …" lines aren\'t filled in after the draw: {pg.evaluate("() => [...document.querySelectorAll(\'.hm-pop .hm-ans .d\')].map(e => e.textContent)")}')
    seen, ok = set(), 0
    for n in range(14):
        g = pg.evaluate(GAUGE)
        if not g: break
        ok += 1; t = f'step {n + 1} ({g["obs"]})'
        if g['rows'] != g['want']: out.append(f'{t}: the gauge has {g["rows"]} rows, want {g["want"]} (Now, After, Return when the step comes back)')
        a, z = SECT[g['obs']]
        if not g['now'] or not all(a - 0.6 <= v <= z + 0.6 for v in g['now']): out.append(f'{t}: Now\'s markers {g["now"]} aren\'t in the {a}-{z}% section Show Info said')
        if len(g['lab']) != 3 or abs(g['lab'][0] / sum(g['lab']) - 0.1) > 0.01 or abs(g['lab'][1] / sum(g['lab']) - 0.4) > 0.01: out.append(f'{t}: the sections aren\'t 10/40/50% of the width: {g["lab"]}')
        if g['cl'] != g['can'] or g['say'] != g['can']: out.append(f'{t}: the Gone line red / the red line ({g["cl"]}, {g["say"]}) but the jump can close it: {g["can"]}')
        if g['nested']: out.append(f'{t}: a button inside a way card')
        if not g['stat'].startswith('Status: ' + {'fresh': 'Fresh', 'stable': '> 50%', 'reduced': '< 50%', 'critical': '< 10%'}[g['obs']]) or (('Jumps remaining: ' in g['stat']) == bool(g['ways'])) or (not g['ways'] and 'Time: ' not in g['stat']): out.append(f'{t}: D11 status line: {g["stat"]!r} ({g["ways"]} ways)')
        if not g['head']: out.append(f'{t}: D12 "Status after this jump:" missing')
        if [x[0] for x in g['ans']] != ['gone', 'critical', 'reduced', 'stable'] or [x[1] for x in g['ans']] != ['Gone', '< 10%', '< 50%', '> 50%']: out.append(f'{t}: D10 the answers\' order: {g["ans"]}')
        for k, w, c, nx in g['ans']:
            if c != col[k]: out.append(f'{t}: the answer {w} isn\'t in its colour ({c})')
            if (k not in g['possible']) != (nx == 'not expected') or not nx: out.append(f'{t}: D5 the line under {w}: {nx!r} (possible: {g["possible"]})')
        seen.add((g['obs'], g['cl'], g['ways'] > 0))
        if not answer(pg, avoid=('gone',)): break
    if ok < 4 or not any(x[1] for x in seen) or not any(not x[1] for x in seen): out.append(f'the gauge cases didn\'t cover a jump that can close the hole and one that can\'t ({ok} steps: {sorted(seen)})')
    # the gauge on holes of other sizes and every Show Info word: Now inside the section said (as fractions of each possible hole, never tonnes of the type)
    gz = pg.evaluate("""() => Object.entries(IT_WH_LIFE).filter(([c, v]) => !v[3] && c !== 'K162' && Math.abs(v[1] - 2e6) > 1e5).slice(0, 4).flatMap(([code]) =>
      ['stable', 'reduced', 'critical'].map(k => { const h = hmHole(code), d = document.createElement('div'); d.innerHTML = hmGaugeHtml({P: hmPoss(h.M0, k)}, null);
        return [code, k, [...d.querySelectorAll('.hg-mk')].map(m => parseFloat(m.style.left))]; }))""")
    for code, k, mk in gz:
        a, z = SECT[k]
        if len(mk) != 2 or not all(a - 0.6 <= v <= z + 0.6 for v in mk): out.append(f'the gauge on {code} saying {k}: Now\'s markers {mk} aren\'t in the {a}-{z}% section')
    if len(gz) < 6: out.append(f'the gauge: too few holes of other sizes to check ({len(gz)})')
    # D2, D3: the tags
    tg = pg.evaluate("""() => { const P = {lo: 2, hi: 4, tlo: 6e4, thi: 25 * 60e3, cap: false};
      return [hmVerdict(null, {risk: .2, stuck: .05, col: .1}, P).tag, hmVerdict(null, {risk: .2, stuck: 0, col: .2}, P).tag, hmVerdict(null, {risk: 0}, P).tag, hmVerdict(null, {risk: 0}, {...P, thi: WH_MASS_SLOW_MS}).tag, hmVerdict(null, {risk: 0, isFast: true, stuck: .01}, P).tag]; }""")
    if tg != ['Risky · can strand', 'Risky · can close early', 'Safe', 'Safe · slow', 'Risky · can strand']: out.append(f'D2, D3: the tags: {tg}')
    # 088 (D11, D12): More… went; its items are icons in the pinned line, and a real press on one keeps the panel open (+ Finisher opens its row)
    names = pg.evaluate("() => [...document.querySelectorAll('.hm-pop .hm-sb button')].map(b => b.getAttribute('aria-label'))")
    if pg.locator('.hm-pop [data-hm="more"]').count() or names[:1] != ['Undo'] or not {'+ Finisher', 'Ship lost', 'Change ships or goal', 'Start over'} <= set(names): out.append(f'088 D11/D12: the pinned line\'s icons: {names}')
    if pg.locator('.hm-pop .hm-sb [aria-label="+ Finisher"]:not(:disabled)').count(): pg.click('.hm-pop .hm-sb [aria-label="+ Finisher"]'); pg.wait_for_timeout(250)
    if pop_text(pg) is None: out.append('+ Finisher\'s icon closes the Mass panel')
    elif not pg.locator('.hm-pop [aria-label="Add a finisher"]').count(): out.append('+ Finisher\'s icon doesn\'t open its row')
    # D17: "> 50%" cyan in the connection list too
    lc = pg.evaluate("() => { const e = document.createElement('div'); e.className = 'wh-lr cm0'; e.style.color = 'var(--lc)'; document.body.appendChild(e); const v = getComputedStyle(e).color; e.remove(); return v; }")
    if lc != col['stable']: out.append(f'D17: the connection list\'s "> 50%" isn\'t cyan ({lc})')
    ctx.close()

# 088 (Project doc roadmap/mass-saved-runs-plan.md, mockup Claude outputs/saved_runs_mockup.html; the owner: "what if we treated the panel like two
# tabs? new run vs saved runs?", "try and use the same styling we did for the signatures section of the system panel.", "undo can be a small icon",
# "just noticed that clicking "undo" cannot be undone.", D17 "go with your recommendation (option B)"): the two tabs, the Saved runs list and its bar,
# the run's icons, Done under a run under way (closed: not opened again by itself), the end card's pin, Redo
TABS = "() => [...document.querySelectorAll('.hm-pop [data-hm-tab]')].map(b => [b.dataset.hmTab, b.textContent.trim(), b.getAttribute('aria-selected')])"
ICONS = "() => [...document.querySelectorAll('.hm-pop .hm-sb button')].map(b => [b.getAttribute('aria-label'), b.disabled, b.classList.contains('on')])"
SELD = "() => [...hmState().sel].sort()"
RUNLOG = "(id) => { const r = hmRunsRead().find(x => x.id === id); return r ? [r.log.length, !!r.shut] : null; }"
def mk_runs(pg, base, extra):   # copies of a stored run under other ids, codes, times, pins and home sides
    pg.evaluate("""([base, extra]) => { const rs = hmRunsRead(), b = rs.find(r => r.id === base), t = Date.now();
      const mk = (o) => ({...JSON.parse(JSON.stringify(b)), id: o.id, code: o.code, upd: t - o.ago, made: t - o.ago, ...(o.pin ? {pin: true} : {}), ...(o.here ? {here: o.here} : {})});
      localStorage.setItem('tvWhMassRuns', JSON.stringify({v: 1, runs: rs.concat(extra.map(mk))})); hmPaint(); }""", [base, extra])
def saved_cases(b, html, out, errs, parts):
    if parts is not None and 'saved' not in parts: return
    ctx, pg = start(b, html, 1440, errs)
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    # 1: the tabs (D1): New run with nothing saved; This run while a run is open, Saved runs with its count; ←/→; nothing of Saved runs in the first
    t0 = pg.evaluate(TABS)
    if t0 != [['run', 'New Run', 'true'], ['sheet', 'Cheat Sheet', 'false'], ['saved', 'Saved Runs', 'false']]: out.append(f'088 D1: the tabs with nothing saved: {t0}')
    if setup_run(pg, ids, 'd', 'crit', ['mf1', 'mf3'], fins=(1,)) != 'ok': out.append('088: Show the steps is off'); ctx.close(); return
    for _ in range(2): answer(pg)
    rid = pg.evaluate("() => hmState().run.id")
    t1 = pg.evaluate(TABS)
    if t1 != [['run', 'This Run', 'true'], ['sheet', 'Cheat Sheet', 'false'], ['saved', 'Saved Runs1', 'false']] or pg.locator('.hm-pop [data-hm-row], .hm-pop .hm-lb').count(): out.append(f'088 D1: the tabs during a run: {t1}')
    pg.focus('.hm-pop [data-hm-tab="run"]'); pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(200)
    # 136: the Cheat Sheet is between them, so ← goes round to Saved Runs (mass_sheet_check goes through all three)
    k1 = pg.evaluate("() => [document.activeElement && document.activeElement.dataset.hmTab, hmState().tab, !!document.querySelector('.hm-pop [data-hm-row]')]")
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
    k2 = pg.evaluate("() => [document.activeElement && document.activeElement.dataset.hmTab, hmState().tab]")
    if k1 != ['saved', 'saved', True] or k2 != ['run', 'run']: out.append(f'088 D1: ←/→ between the tabs: {k1} {k2}')
    # R4: while the run is changed (Carry on) the first tab still reads This run
    more(pg, 'Change ships or goal'); r4 = pg.evaluate(TABS)[0][1]; clk(pg, '.hm-pop [data-hm="goon"]', 400)
    if r4 != 'This Run': out.append(f'088 R4: the first tab while a run is changed: {r4!r}')
    # 8: the run's icons (D11, D12): names, Redo off before an Undo, the forms' icons cyan while open; no More…
    ic = pg.evaluate(ICONS)
    if [x[0] for x in ic] != ['Undo', 'Redo', '+ Finisher', 'Ship lost', 'Change ships or goal', 'Start over', 'Pin this run'] or ic[1][1] is not True or ic[0][1] or pg.locator('.hm-pop [data-hm="more"]').count():
        out.append(f'088 D11: the icons during a run: {ic}')
    more(pg, '+ Finisher'); a = dict((x[0], x[2]) for x in pg.evaluate(ICONS)); more(pg, 'Ship lost'); l = dict((x[0], x[2]) for x in pg.evaluate(ICONS)); more(pg, 'Ship lost')
    if not a.get('+ Finisher') or a.get('Ship lost') or not l.get('Ship lost') or l.get('+ Finisher'): out.append(f'088 D11: + Finisher / Ship lost not cyan while open: {a} {l}')
    more(pg, 'Pin this run'); pn = pg.evaluate(ICONS)[-1]; more(pg, 'Unpin this run')
    if pn != ['Unpin this run', False, True] or pg.evaluate(STORED_PIN, rid) != 'none': out.append(f'088 D11: Pin in the pinned line: {pn}, stored {pg.evaluate(STORED_PIN, rid)}')
    # 11: Redo (D16): Undo ×2, Redo ×2 back where it was (log, steps, the saved copy, the connection's Mass); Undo after Redo; off after a new answer
    for _ in range(2): answer(pg)
    s0 = pg.evaluate("(a) => [hmState().run.log.length, hmState().pl.hist.length, hmShortTxt(hmState().pl, hmState().step), (whLinkOf(a[0], a[1]) || {}).mass || '']", [ids['a'], ids['d']])
    clk(pg, '.hm-pop [data-hm="undo"]', 300); clk(pg, '.hm-pop [data-hm="undo"]', 300)
    u2 = pg.evaluate("() => [hmState().run.log.length, !document.querySelector('.hm-pop [data-hm=\"redo\"]').disabled]")
    clk(pg, '.hm-pop [data-hm="redo"]', 300); clk(pg, '.hm-pop [data-hm="redo"]', 300)
    s1 = pg.evaluate("(a) => [hmState().run.log.length, hmState().pl.hist.length, hmShortTxt(hmState().pl, hmState().step), (whLinkOf(a[0], a[1]) || {}).mass || '']", [ids['a'], ids['d']])
    sv = pg.evaluate(RUNLOG, rid); rd = pg.evaluate("() => document.querySelector('.hm-pop [data-hm=\"redo\"]').disabled")
    if u2 != [s0[0] - 2, True] or s1 != s0 or sv[0] != s0[0] or not rd: out.append(f'088 D16: Undo ×2 then Redo ×2: {s0} → {u2} → {s1}, saved {sv}, Redo off {rd}')
    sg = pg.evaluate(SIG)
    if not sg[0]: out.append(f'088 D16: replay isn\'t live after Redo: {sg[1]} / {sg[2]}')
    # Redo of + Finisher puts its row back in the setup (Undo took it out)
    more(pg, '+ Finisher'); f = pg.locator('.hm-pop [data-hm-af="hull"]'); f.fill('Buzzard'); f.dispatch_event('change')
    pg.wait_for_function("() => { const b = document.querySelector('.hm-pop [data-hm=\"afadd\"]'); return b && !b.disabled; }", timeout=60000); clk(pg, '.hm-pop [data-hm="afadd"]', 400)
    fr = lambda: pg.evaluate("() => [hmState().run.rows.length, hmState().ships.length, hmState().pl.ships.length, hmState().run.log.length]")
    f0 = fr(); clk(pg, '.hm-pop [data-hm="undo"]', 300); f1 = fr(); clk(pg, '.hm-pop [data-hm="redo"]', 300); f2 = fr()
    if f1[:3] != [f0[0] - 1, f0[1] - 1, f0[2] - 1] or f2 != f0: out.append(f'088 D16: Redo of + Finisher: {f0} → Undo {f1} → Redo {f2}')
    clk(pg, '.hm-pop [data-hm="undo"]', 300)
    clk(pg, '.hm-pop [data-hm="undo"]', 300); answer(pg)
    if not pg.evaluate("() => document.querySelector('.hm-pop [data-hm=\"redo\"]').disabled"): out.append('088 D16: Redo still on after a new answer')
    # R3: Redo of a final "Gone" asks again whether to remove the connection
    pg.evaluate("() => document.querySelector('.hm-pop [data-hm-say=\"gone\"]').click()"); pg.wait_for_timeout(300)
    clk(pg, '.hm-pop [data-wh-ask="hm-rm-no"]'); clk(pg, '.hm-pop [data-hm="undo"]', 300); clk(pg, '.hm-pop [data-hm="redo"]', 300)
    r3 = pg.evaluate("() => [!!(hmState().pl && hmState().pl.done), hmState().ask || '']")
    if not r3[0] or 'Remove the connection' not in r3[1]: out.append(f'088 R3: Redo of a Gone answer: {r3}')
    clk(pg, '.hm-pop [data-wh-ask="hm-rm-no"]'); clk(pg, '.hm-pop [data-hm="undo"]', 300)
    # R2: Undo to the start, Change the goal, Show the steps: the new run (same id) has nothing to redo
    while pg.evaluate("() => hmState().run.log.length"): clk(pg, '.hm-pop [data-hm="undo"]', 200)
    rr = pg.evaluate("() => { const H = hmState(), keep = H.run, redo = H.redo.slice(); H.run = {...keep, log: []}; const ok = hmRedoOk(); H.run = keep; H.redo = redo; return [redo.length > 0, ok]; }")
    if rr != [True, False]: out.append(f'088 R2: Redo\'s copies held for another run object with the same id and an empty log: {rr}')   # hmGo drops them too; this checks the comparison itself
    more(pg, 'Change ships or goal'); clk(pg, '.hm-pop [data-hm-set="goal"][data-v="roll"]'); clk(pg, '.hm-pop [data-hm="go"]', 400)
    r2 = pg.evaluate("() => [hmState().run.goal, document.querySelector('.hm-pop [data-hm=\"redo\"]').disabled]")
    if r2 != ['roll', True]: out.append(f'088 R2: Redo offered on a new run with the same id: {r2}')
    # 9: Done under a run under way (D13, D17): kept unchanged and marked closed, New run with the Hole picker empty, not opened again by itself; Open
    # in Saved runs carries it on (the mark gone); Delete under it asks in the pinned line
    for _ in range(2): answer(pg)
    rid = pg.evaluate("() => hmState().run.id"); lg = pg.evaluate(RUNLOG, rid)[0]
    a9 = pg.evaluate("() => [[...document.querySelectorAll('.hm-pop .wh-acts button')].map(b => b.dataset.hm), [...document.querySelectorAll('.hm-pop .mys-primary')].length]")
    if a9 != [['close', 'delcur'], 1]: out.append(f'088 D13: under a run under way (Done, Delete): {a9}')
    more(pg, 'Delete this run'); q = pg.evaluate(ASKS); pin_q = pg.evaluate("() => !!document.querySelector('.hm-pop .hm-sum .wh-ask')"); clk(pg, '.hm-pop [data-wh-ask="hm-del-no"]')
    if q != ['delete'] or not pin_q: out.append(f'088 D13: Delete under a run under way asks in the pinned line: {q} {pin_q}')
    clk(pg, '.hm-pop [data-hm="close"]', 300)
    st = pg.evaluate(DONE_ST)
    if st['pl'] or st['run'] or st['sel'] != '-' or st['tab'] != 'run:New Run' or not st['focus'] or pg.evaluate(RUNLOG, rid) != [lg, True]: out.append(f'088 D13/D17: after Done under way: {st}, stored {pg.evaluate(RUNLOG, rid)} (was {lg})')
    pg.evaluate("() => whPopClose()"); pg.wait_for_timeout(150); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(300)
    if pg.evaluate("(id) => !!(hmState().run && hmState().run.id === id)", rid): out.append('088 D17: a run closed with Done opens again by itself')
    pick(pg, [rid]); bar(pg, 'open', 400)
    o9 = pg.evaluate("(id) => [hmState().run && hmState().run.id === id, hmState().tab, hmState().run && hmState().run.log.length, !!hmState().step]", rid)
    if o9 != [True, 'run', lg, True] or pg.evaluate(RUNLOG, rid) != [lg, False]: out.append(f'088 D9/D17: Open after Done under way: {o9}, stored {pg.evaluate(RUNLOG, rid)}')
    clk(pg, '.hm-pop [data-hm="close"]', 300)
    # 10: a finished run (D11, D14, D15): Undo, Redo, Change only; its pin at the end card's top right, off → on (stored, cyan) → off; none in its row
    rid2 = finish(pg, ids, 'rens')
    if not rid2: out.append('088: no finished run'); ctx.close(); return
    ic = [x[0] for x in pg.evaluate(ICONS)]
    if ic != ['Undo', 'Redo', 'Change ships or goal']: out.append(f'088 D11: a finished run\'s icons: {ic}')
    pin = '.hm-pop .hm-end .hm-top [data-hm-pin]'
    e0 = pg.evaluate(f"() => {{ const b = document.querySelector('{pin}'); return b ? [b.getAttribute('aria-pressed'), b.classList.contains('on')] : null; }}")
    clk(pg, pin); e1 = pg.evaluate(f"() => {{ const b = document.querySelector('{pin}'); return b ? [b.getAttribute('aria-pressed'), b.classList.contains('on'), document.activeElement === b] : null; }}"); p1 = pg.evaluate(STORED_PIN, rid2)
    clk(pg, pin); p2 = pg.evaluate(STORED_PIN, rid2)
    if e0 != ['false', False] or e1 != ['true', True, True] or p1 is not True or p2 != 'none' or pg.locator('.hm-pop .wh-acts [data-hm-pin]').count(): out.append(f'088 D14: the end card\'s pin: {e0} → {e1}, stored {p1} → {p2}')
    # the Saved runs tab: three more runs, one from another system
    mk_runs(pg, rid2, [{'id': 'p1', 'code': 'D382', 'ago': 9e5, 'pin': True}, {'id': 'p2', 'code': 'B274', 'ago': 5e6, 'pin': True},
        {'id': 'o1', 'code': 'H296', 'ago': 2e5, 'here': {'id': ids['rens'], 'name': 'Rens'}}])
    tab(pg, 'saved'); pg.evaluate("() => { hmState().sel.clear(); hmPaint(); }")
    # 6: sections (D6): Pinned then Other runs, both open, each folds and unfolds
    sc = pg.evaluate("() => [...document.querySelectorAll('.hm-pop [data-hm-sec]')].map(b => [b.textContent, b.getAttribute('aria-expanded')])")
    clk(pg, '.hm-pop [data-hm-sec="pin"]'); f1 = pg.evaluate("() => [document.getElementById('hmSec-pin').hidden, document.activeElement && document.activeElement.dataset.hmSec]")
    clk(pg, '.hm-pop [data-hm-sec="pin"]'); f2 = pg.evaluate("() => document.getElementById('hmSec-pin').hidden")
    if sc != [['Pinned', 'true'], ['Other runs', 'true']] or f1 != [True, 'pin'] or f2: out.append(f'088 D6: the sections {sc}, folded {f1}, unfolded again {not f2}')
    # 7: a row (D3, D7): "N steps", the home side only for a run from another system, the pin mark only on pinned runs; the chevron unfolds without picking
    rw = pg.evaluate("""() => Object.fromEntries([...document.querySelectorAll('.hm-pop [data-hm-row]')].map(r => [r.dataset.hmRow,
      [/\\d+ steps?/.test(r.querySelector('.hm-r2').textContent), !!r.querySelector('.hm-rto .d'), !!r.querySelector('.hm-rpin')]]))""")
    want = {'p1': [True, False, True], 'p2': [True, False, True], 'o1': [True, True, False], rid: [True, False, False], rid2: [True, False, False]}
    if rw != want: out.append(f'088 D3: the rows (steps, home side, pin mark): {rw}')
    clk(pg, '.hm-pop [data-hm-rx="o1"]')
    if not pg.evaluate("() => !!document.getElementById('hmRx-o1')") or pg.evaluate(SELD): out.append(f'088 D7: the chevron (unfolded {pg.evaluate("() => !!document.getElementById(\'hmRx-o1\')")}, picked {pg.evaluate(SELD)})')
    # 3: picking (D4): a click picks one alone, again drops it; another click picks that one alone; Ctrl adds; Space adds; select-all all / none
    r = lambda i: f'.hm-pop [data-hm-row="{i}"] .hm-r2'
    pg.click(r('p1')); pg.wait_for_timeout(150); a = pg.evaluate(SELD)
    pg.click(r('p1')); pg.wait_for_timeout(150); b2 = pg.evaluate(SELD)
    pg.click(r('p1')); pg.wait_for_timeout(150); pg.click(r('p2')); pg.wait_for_timeout(150); c = pg.evaluate(SELD)
    pg.click(r('p1'), modifiers=['Control']); pg.wait_for_timeout(150); d = pg.evaluate(SELD)
    pg.focus('.hm-pop [data-hm-row="o1"]'); pg.keyboard.press('Space'); pg.wait_for_timeout(150); e = pg.evaluate(SELD)
    pg.check('.hm-pop [data-hm-lall]'); pg.wait_for_timeout(150); f = len(pg.evaluate(SELD)); pg.uncheck('.hm-pop [data-hm-lall]'); pg.wait_for_timeout(150); g = pg.evaluate(SELD)
    if a != ['p1'] or b2 != [] or c != ['p2'] or d != ['p1', 'p2'] or e != ['o1', 'p1', 'p2'] or f != 5 or g != []: out.append(f'088 D4: picking: {a} {b2} {c} {d} {e} {f} {g}')
    # 091 D12 (the owner: "yes" to Shift+click ranges in Saved runs too): Shift+click picks the range in the order shown, across Pinned and Other runs;
    # again from the same anchor; Ctrl+Shift adds; no page text selected
    order = pg.evaluate("() => [...document.querySelectorAll('.hm-pop [data-hm-row]')].map(r => r.dataset.hmRow)")
    pg.evaluate("() => { window.__up = []; document.addEventListener('mouseup', () => window.__up.push(String(getSelection())), true); }")   # the text at mouseup, before the redraw
    pg.click(r(order[0])); pg.wait_for_timeout(150); pg.click(r(order[3]), modifiers=['Shift']); pg.wait_for_timeout(150); ra = pg.evaluate(SELD)
    col = pg.evaluate("() => window.__up.every(x => !x.trim())")
    pg.click(r(order[1]), modifiers=['Shift']); pg.wait_for_timeout(150); rb = pg.evaluate(SELD)
    pg.click(r(order[4]), modifiers=['Control']); pg.wait_for_timeout(150); pg.click(r(order[3]), modifiers=['Control', 'Shift']); pg.wait_for_timeout(150); rc = pg.evaluate(SELD)
    if ra != sorted(order[0:4]) or rb != sorted(order[0:2]) or rc != sorted(order[0:2] + order[3:5]) or not col: out.append(f'091 D12: Saved runs ranges in the shown order {order}: {ra} {rb} {rc}, no text selected {col}')
    pg.evaluate("() => { hmState().sel.clear(); hmPaint(); }"); pg.wait_for_timeout(150)
    # 4: the bar (D5): off with nothing picked; Pin with all picked pinned unpins them, else pins; Open only with one, not the run open
    off = pg.evaluate("() => [...document.querySelectorAll('.hm-pop [data-hm-la]')].map(b => b.disabled)")
    pick(pg, ['p1', 'p2']); on = pg.evaluate("() => { const b = document.querySelector('.hm-pop [data-hm-la=\"pin\"]'); return [b.classList.contains('on'), b.getAttribute('aria-label'), document.querySelector('.hm-pop [data-hm-la=\"open\"]').disabled]; }")
    bar(pg, 'pin'); u = [pg.evaluate(STORED_PIN, 'p1'), pg.evaluate(STORED_PIN, 'p2')]
    bar(pg, 'pin'); v = [pg.evaluate(STORED_PIN, 'p1'), pg.evaluate(STORED_PIN, 'p2')]
    pick(pg, [rid2]); cur = pg.evaluate("() => document.querySelector('.hm-pop [data-hm-la=\"open\"]').disabled")
    if off != [True, True, True] or on != [True, 'Unpin the selected runs', True] or u != ['none', 'none'] or v != [True, True] or not cur: out.append(f'088 D5: the bar: off {off}, two pinned {on}, Pin {u} then {v}, Open on the run open disabled {cur}')
    # 5: Delete (D5): asks with the count; Cancel keeps; Delete removes, clears the pick and Start over?; the open run deleted: back to the setup
    pg.evaluate("() => { hmState().rs = true; }"); pick(pg, ['o1', 'p2']); bar(pg, 'del')
    q = pg.evaluate("() => (document.querySelector('.hm-pop .hm-lb .wh-ask') || {}).textContent || ''")
    clk(pg, '.hm-pop [data-wh-ask="hm-sdel-no"]'); n1 = pg.evaluate("() => hmRunsRead().length")
    bar(pg, 'del'); clk(pg, '.hm-pop [data-wh-ask="hm-sdel"]', 300)
    d5 = pg.evaluate("() => [hmRunsRead().map(r => r.id).sort(), [...hmState().sel], hmState().rs, document.activeElement && 'hmLall' in document.activeElement.dataset]")
    if not q.startswith('Delete 2 saved runs? Their steps are forgotten.') or n1 != 5 or sorted(d5[0]) != sorted([rid, rid2, 'p1']) or d5[1] or d5[2] or not d5[3]: out.append(f'088 D5: Delete: asked {q[:60]!r}, after Cancel {n1}, after Delete {d5}')
    pick(pg, [rid2]); bar(pg, 'del'); clk(pg, '.hm-pop [data-wh-ask="hm-sdel"]', 300); tab(pg, 'run')
    if pg.evaluate("() => !!hmState().pl") or not pg.locator('.hm-pop [data-hm="go"]').count(): out.append('088 D5: deleting the open run doesn\'t go back to the setup')
    # 2: Open from the Saved runs tab shows the first tab with it (D9)
    pick(pg, ['p1']); bar(pg, 'open', 400)
    if pg.evaluate("() => [hmState().run && hmState().run.id, hmState().tab]") != ['p1', 'run']: out.append(f'088 D9: Open: {pg.evaluate("() => [hmState().run && hmState().run.id, hmState().tab]")}')
    ctx.close()
    # 12: a phone (390 px, touch): a tap adds to the pick; the tabs, the bar, the rows' chevrons, the run's icons and the end card's pin ≥ 44 px, no sideways scroll
    ctx, pg = start(b, html, 390, errs, h=844, touch=True)
    ids = pg.evaluate(SEED); pg.evaluate("whPaint(true)"); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(200)
    rid = finish(pg, ids)
    if not rid: out.append('088 (390 px): no finished run'); ctx.close(); return
    v1 = pg.evaluate(SIZES); pn = pg.evaluate("() => { const b = document.querySelector('.hm-pop .hm-top [data-hm-pin]').getBoundingClientRect(); return [b.width, b.height]; }")
    clk(pg, '.hm-pop [data-hm="done"]', 300); mk_runs(pg, rid, [{'id': 'p1', 'code': 'D382', 'ago': 9e5, 'pin': True}, {'id': 'o1', 'code': 'B274', 'ago': 2e5}])
    tab(pg, 'saved'); pg.tap('.hm-pop [data-hm-row="p1"] .hm-r2'); pg.wait_for_timeout(200); pg.tap('.hm-pop [data-hm-row="o1"] .hm-r2'); pg.wait_for_timeout(200)
    tp = pg.evaluate(SELD); clk(pg, '.hm-pop [data-hm-rx="p1"]'); v2 = pg.evaluate(SIZES)
    tab(pg, 'run'); setup_run(pg, ids, 'd', 'crit', ['mf1', 'mf3']); v3 = pg.evaluate(SIZES)
    w3 = pg.evaluate("() => [...document.querySelectorAll('.hm-pop .hm-sb button')].map(b => Math.round(b.getBoundingClientRect().width))")
    if tp != ['o1', 'p1']: out.append(f'088 D4 (390 px): a tap doesn\'t add to the pick: {tp}')
    if v1['small'] or v2['small'] or v3['small'] or min(pn) < 43.5 or min(w3 or [0]) < 43.5 or max(v1['doc'], v1['pop'], v2['doc'], v2['pop'], v3['doc'], v3['pop']) > 0:
        out.append(f'088 (390 px): the end card {v1} pin {pn}, Saved runs {v2}, a run {v3} icons {w3}')
    ctx.close()

def cases(b, html, parts=None):
    out, errs = [], []
    ui_cases(b, html, out, errs, parts)
    fast_cases(b, html, out, errs, parts)
    if parts is not None and 'calc' in parts and not ({'fit', 'ui'} & set(parts)):
        ctx, pg = start(b, html, 1440, errs, fits=False); calc_cases(pg, out, parts); ctx.close()
    link_cases(b, html, out, errs, parts)
    phone_cases(b, html, out, errs, parts)
    runs_cases(b, html, out, errs, parts)
    delrun_cases(b, html, out, errs, parts)
    done_cases(b, html, out, errs, parts)
    empty_cases(b, html, out, errs, parts)
    lost_cases(b, html, out, errs, parts)
    timing_case(b, html, out, errs, parts)
    redesign_cases(b, html, out, errs, parts)
    saved_cases(b, html, out, errs, parts)
    return out, errs

MUTANTS = [
    ('"null" for the system on an empty map', "here: n !== null ? whName(n) : 'here',", "here: whName(n),", ('empty',)),
    ('a way home that closes the hole not counted (103, D1)', "-(keep + (close ? hmLe(P, m) : 0))", "-keep", ('calc',)),
    ('the finisher kept however risky the rest (103, D3)', "finSafe || hmFinLess(C, nf, 0.5) ? C : nf;", "finSafe ? C : nf;", ('calc',)),
    ('the finisher sent when only a little safer (103, D3)', "return !!(n && f && f.stuck <= n.stuck * th && f.risk <= n.risk * th", "return !!(n && f && f.stuck <= n.stuck && f.risk <= n.risk", ('calc',)),
    ('no ±10% (the exact total)', "for(let i = 0; i < n; i++){ const M = M0 * 0.9 + (2 * i + 1) * h; P.push([M, M, h, h]); } return P; }",
     "for(let i = 0; i < n; i++){ const M = M0; P.push([M, M, h, h]); } return P; }", ('calc',)),
    ('points instead of boxes (the mockup\'s)', "  const Ml = c[0] - c[2], Mh = c[0] + c[2], Rl = c[1] - c[3] - m, Rh = c[1] + c[3] - m;", "  const Ml = c[0], Mh = c[0], Rl = c[1] - m, Rh = c[1] - m;", ('calc',)),
    ('the out-jump rule loosened (no trip back counted)', "mb = Math.max(...back), need = crit ? all : all - mb;", "mb = Math.max(...back), need = m;", ('calc',)),
    ('the finisher not kept until it\'s needed', "pool = pl.obs === 'critical' || !nf.length || finSafe || hmFinLess(C, nf, 0.5) ? C : nf;", "pool = C;", ('calc',)),
    # 080
    ('the finisher not sent when it is the only safe step (080, D1)', "pool = pl.obs === 'critical' || !nf.length || finSafe || hmFinLess(C, nf, 0.5) ? C : nf;", "pool = pl.obs === 'critical' || !nf.length || hmFinLess(C, nf, 0.5) ? C : nf;", ('calc',)),
    ('two finishers sent together, heaviest first (080, D2)', "const fk = finSafe ? 'fn' : 'fin';", "const fk = 'fin';", ('calc',)),
    ('the faster way sending the finisher (080, D6)', "const fp = finSafe ? nf : pool, f0 =", "const fp = pool, f0 =", ('calc',)),
    # 135
    ('the faster way kept hot (135)', "same(c)).sort((a, b) => a.stuck - b.stuck || a.risk - b.risk || b.m - a.m)[0] || f0;", "false)[0] || f0;", ('calc',)),
    ('a faster way with no risk at all (135)', "fp.filter(c => c.risk > 0 && c.stuck < f0.stuck && same(c))", "fp.filter(c => c.stuck < f0.stuck && same(c))", ('calc',)),
    ('a ship put in ZPME for the faster way (135)', "x.i === f0.g[k].i && zp(x) === zp(f0.g[k]));", "x.i === f0.g[k].i);", ('calc',)),
    ('"Out cold first" with a ship still going hot (135)', "st.fast.coldFirst = f !== f0 && !f.g.some(x => x.mo.k === 'hot');", "st.fast.coldFirst = f !== f0;", ('calc',)),
    ('"Out cold first" on every faster way (135)', "    + (x.coldFirst ? '<span", "    + (x.isFast ? '<span", ('fast',)),
    ('the reason lost beside the look-ahead\'s step (135)', "c.fast = {...st.fast, isFast: true,", "c.fast = {...st.fast, coldFirst: false, isFast: true,", ('calc',)),
    ('no reason on the faster card (135)', "    + (x.coldFirst ? '<span", "    + (false ? '<span", ('fast',)),
    ('no polarization', "return t && now - t < WH_MASS_POL_MS ? t + WH_MASS_POL_MS : 0;", "return 0;", ('calc',)),
    ('an impossible answer kept', "  if(!P.length && obs !== 'gone'){ P = hmPoss(pl.M0, obs); pl.reset = true; }", "", ('calc',)),
    ('the risk by the smallest left only', "function hmShare(P, m){ return P.length ? hmLe(P, m) / P.length : 0; }", "function hmShare(P, m){ return P.length && P[0][1] <= m ? 1 : 0; }", ('calc',)),
    ('a fit\'s mass without its Higgs Anchor', "mass: {base: baseMass, boosted: boostedMass,", "mass: {base: baseMass / 2, boosted: boostedMass,", ('fit',)),
    ('no ZPME mode', "  if(zp.length){   // the ZPME running", "  if(false){   // the ZPME running", ('fit',)),
    ('a typed hull without its MWD', "  if(WH_MASS_PROP[rs]) modes.push(", "  if(false) modes.push(", ('fit',)),
    ('answers not written to the connection', "  if(pl.obs !== 'gone' && hmLinkLive()) hmLinkMass(pl.obs);", "", ('ui',)),
    ('Undo not putting the Mass back', "if((H.link.mass || '') !== v) hmLinkMass(v); }\n  hmRunSave(); hmRedoMark(snap);", "}\n  hmRunSave(); hmRedoMark(snap);", ('ui',)),
    ('a K162\'s far side with K162 in its list', "(noK162 ? '' : o('K162',", "(false ? '' : o('K162',", ('ui',)),
    ('Start over without its question', "else if(d.hm === 'reset'){ if(H.pl && H.pl.hist.length && !H.pl.done){ H.rs = true; H.delAsk = null; } else hmReset(); }", "else if(d.hm === 'reset') hmReset();", ('ui',)),
    ('the rows not kept', "function hmSave(){ try{ localStorage.setItem(WH_MASS_KEY,", "function hmSave(){ try{ if(0) localStorage.setItem(WH_MASS_KEY,", ('ui',)),
    ('the faster jump chosen for you', "if(f){ st.fast = out(f, away, safeOut, true); st.fast.isFast = true; st.fast.coldFirst = f !== f0 && !f.g.some(x => x.mo.k === 'hot'); st.fast.slow = {...st}; }", "if(f) return out(f, away, safeOut, true);", ('calc',)),
    ('the time without polarization', "const at = Math.max(now, st.wait);", "const at = now;", ('calc',)),
    ('no faster way beside a safe step (078)', "if(st.fast){ const pf = hmPreview(pl, true);", "if(false){ const pf = hmPreview(pl, true);", ('fast',)),
    ('the faster way offered when it isn\'t faster (078, D16)', "function hmFaster(f, s){ return !!(", "function hmFaster(f, s){ return true || !!(", ('fast',)),
    ('the faster estimate takes it once only', "if(fast && st.fast) st = st.fast;", "if(fast && !k && st.fast) st = st.fast;", ('calc',)),
    ('a stranded run counted as steps', "const ok = runs.filter(r => !r.lost),", "const ok = runs,", ('calc',)),
    ('Back to the safe way doing nothing', "else if(d.hm === 'safe'){ if(H.pl && H.fast){ H.fast = false;", "else if(d.hm === 'safe'){ if(false){ H.fast = false;", ('fast',)),
    ('+ Add\'s Linked to not built after an Add', "  whSelect(id); whAddLinkList(f);   // 070", "  whSelect(id);   // 070", ('link',)),
    # 072
    ('one share for both (no split)', "stuck: crit ? hmShare(P, all - mb) : hmShare(P, need)", "stuck: hmShare(P, need)", ('calc',)),
    ('the faster offer by the total, not stuck first', "c.m >= 2 * st.m).sort((a, b) => a.stuck - b.stuck || a.risk - b.risk ||", "c.m >= 2 * st.m).sort((a, b) => a.risk - b.risk ||", ('calc',)),
    ('the safe mass by 070\'s formula', "const safeOut = crit ? Rmin / 2 : Rmin;", "const safeOut = Rmin - ((fr || best).need - (fr || best).m);", ('calc',)),
    ('a saved run\'s Send X instead frees every finisher',"pl.free = pl.free.concat([e.i]);", "pl.free = pl.ships.map((s, k) => k);", ('calc',)),
    ('Carry on matching a lost ship', "!used.has(j) && !o.lost && !o.pod && o.label === s.label", "!used.has(j) && o.label === s.label", ('calc',)),
    ('an added finisher always on this side', "pl.ships.push({...fit(e.ship), at: e.at, last: {out: 0, back: 0}});", "pl.ships.push({...fit(e.ship), at: 'this', last: {out: 0, back: 0}});", ('runs',)),
    ('no save after an answer', "  hmGoneAsk(); hmRunSave();\n}", "  hmGoneAsk();\n}", ('runs',)),
    ('Undo stopping at Carry on', "  const H = hmState(), r = H.run; if(!r || !r.log.length) return;", "  const H = hmState(), r = H.run; if(!r || !r.log.length || r.log[r.log.length - 1].t === 'carry') return;", ('runs',)),
    ('Undo past Carry on keeping the new rows', "else if(e.t === 'carry' && Array.isArray(e.rows0)) r.rows = e.rows0.map(x => ({...x}));", "", ('runs',)),
    ('"mass mass" in the connection list', "IT_WH_INFO_TXT.mass[l.mass] ? ` · ${IT_WH_INFO_TXT.mass[l.mass][0]}` : '';", "IT_WH_INFO_TXT.mass[l.mass] ? ` · mass ${IT_WH_INFO_TXT.mass[l.mass][0]}` : '';", ('runs',)),
    ('WH-01 never shown', "function hmErrHtml(){ return hmState().saveErr ?", "function hmErrHtml(){ return false ?", ('runs',)),
    ('a save dropping the other runs', "hmRunsWrite(runs.filter(x => x.id !== r.id).concat([r]));", "hmRunsWrite([r]);", ('runs',)),
    ('a lost ship still in the steps', "LV = S.map((s, i) => i).filter(i => !S[i].lost)", "LV = S.map((s, i) => i)", ('lost',)),
    ('the part step worked out again', "  if(pl.part){   // 6b", "  if(false){   // 6b", ('lost',)),
    ('the pod left out', "if(e.pod) pl.ships.push(", "if(false) pl.ships.push(", ('lost',)),
    ('a new ship on Carry on always on the finish side', "n = {...fit(s), at: s.at0 || pl.fin, last", "n = {...fit(s), at: pl.fin, last", ('lost',)),
    ('the phone sheet not taller during a run (078, D4)', ".wh-pop.hm-pop.hm-run{max-height:90%;}", "", ('phone',)),
    ('the gauge in tonnes of the type\'s total (078)', "const a = (c[1] - c[3] - d) / (c[0] + c[2]), b = (c[1] + c[3] - d) / (c[0] - c[2]);", "const a = (c[1] - c[3] - d) / 2e6, b = (c[1] + c[3] - d) / 2e6;", ('redesign',)),
    ('the answers in the old order (078)', "const HM_ANS = ['gone', 'critical', 'reduced', 'stable'];", "const HM_ANS = ['stable', 'reduced', 'critical', 'gone'];", ('redesign',)),
    ('"> 50%" white in the connection list (078, D17)', ".wh-lr.cm0, .hm-c.cm0{--lc:var(--cyan);}", ".wh-lr.cm0, .hm-c.cm0{--lc:var(--text);}", ('redesign',)),
    # 081 (the look-ahead)
    ('a risky candidate tried (081)', "if(c.risk > 0 || kf(c.g) > f0) continue;", "if(kf(c.g) > f0) continue;", ('calc',)),
    ('more finishers tried (081, D9)', "if(c.risk > 0 || kf(c.g) > f0) continue;", "if(c.risk > 0) continue;", ('calc',)),
    ('the risk on the way not counted (081)', "E += good ? 1 - pok : 1;", "E += good ? 0 : 1;", ('calc',)),
    ('the worst time only (081)', "if(s.bad > a.bad || s.E > a.E + 1e-9 || s.worst > a.worst || s.mean > a.mean) continue;", "if(s.bad > a.bad || s.worst >= a.worst) continue;", ('calc',)),
    ('identical ships not merged (081, D4)', "`${s.label || s.name}:${x.mo.k}:${x.mo.m}:${s.at}:${s.last.out}:${s.last.back}`", "`${x.i}:${x.mo.k}`", ('calc',)),
    ('polarization left out of a move (081, D4)', "`${s.label || s.name}:${x.mo.k}:${x.mo.m}:${s.at}:${s.last.out}:${s.last.back}`", "`${s.label || s.name}:${x.mo.k}:${x.mo.m}:${s.at}`", ('calc',)),
    ('the "then" lines by hmNext (081, D5)', "function hmAnsPickTxt(q, at){ return hmAnsStepTxt(q, hmPick(q, at)); }", "function hmAnsPickTxt(q, at){ return hmAnsStepTxt(q, hmNext(q, at)); }", ('calc',)),
    ('the "then" lines never filled in (081, D5)', "  if(jobs.length) later(one);\n}", "\n}", ('redesign',)),
    ('the scoring time past a wait (081, D8)', "return t >= ahead ? ahead - 1 : t;", "return t;", ('calc',)),
    ('no budget (081)', "if(++calls > HM_PICK.calls || Date.now() - t0 > HM_PICK.ms) return null;", "if(false) return null;", ('calc',)),
    # 082 (Delete this run during a run)
    ('Delete this run not asked in the pinned line (082)', "\n    + (H.delAsk && H.run && H.delAsk === H.run.id && !pl.done ? hmRunDelAskHtml(H.run) : '') + whStrSlotHtml('sign') + '</div>';", " + whStrSlotHtml('sign') + '</div>';", ('runs',)),
    ('the questions below the pinned line, hidden when scrolled (082)', "${hmIconsHtml(pl)}</span>${hmErrHtml()}`\n    + (H.rs ? ", "${hmIconsHtml(pl)}</span>${hmErrHtml()}</div>`\n    + (H.rs ? ", ('runs',)),
    ('Delete this run leaving Start over? up (082)', "{ H.delAsk = H.run && H.run.id; H.rs = false; }", "{ H.delAsk = H.run && H.run.id; }", ('runs',)),
    ('Start over leaving the delete question up (082)', "{ H.rs = true; H.delAsk = null; }", "{ H.rs = true; }", ('runs',)),
    ('Change keeping the delete question (082)', "H.rs = false; H.delAsk = null; H.addF = null; H.lostF = null; }", "H.rs = false; H.addF = null; H.lostF = null; }", ('runs',)),
    # 085 (Done, pins, rows unfolding)
    ('Done keeping the old hole (085, D4)', "hmReset(); H.link = null; hmFromLink(whFocus()); H.pick = true;", "hmReset(); hmFromLink(whFocus()); H.pick = true;", ('done',)),
    ('a save dropping the stored pin (085, D3)', "if(old && old.pin) r.pin = true; else delete r.pin;", "", ('done',)),
    ('pinned runs newest first only (085, D5)', "a.code.localeCompare(b.code) || when(b) - when(a)", "when(b) - when(a)", ('done',)),
    ('a row\'s toggle opening the run (085, D6)', "else if(d.hmRx){ const s", "else if(d.hmRx){ const r = hmRunsRead().find(x => x.id === d.hmRx); if(r) hmRunLoad(r); const s", ('done',)),
    ('a finished run still offering Start over (085, D2; 088, D11)', "    + (live ? hmIconHtml('Start over'", "    + (true ? hmIconHtml('Start over'", ('done',)),
    ('"Pick a hole" kept when the panel opens again (085)', "  H.pick = false;   // 085", "  // 085", ('done',)),
    # 088 (Saved runs as a tab and a list, the run's icons, Done under way, the end card's pin, Redo)
    ('the first tab always New run (088, D1)', "H.pl || H.prev ? 'This Run' : 'New Run'", "'New Run'", ('saved',)),
    ('the first tab New run while a run is changed (088, R4)', "H.pl || H.prev ? 'This Run' : 'New Run'", "H.pl ? 'This Run' : 'New Run'", ('saved',)),
    ('no ←/→ between the tabs (088, D1)', "t = ev.target.closest && ev.target.closest('[data-hm-tab]'); if(!t ||", "t = null; if(!t ||", ('saved',)),
    ('Open staying on Saved runs (088, D9)', "hmRunLoad(r); H.sel.clear(); H.sAsk = false; H.tab = 'run'; }", "hmRunLoad(r); H.sel.clear(); H.sAsk = false; }", ('saved',)),
    ('a click adding to the pick (088, D4)', "  if(ev.ctrlKey || ev.metaKey || ev.shiftKey || touch || kb){ if(sel.has(key))", "  if(true){ if(sel.has(key))", ('saved',)),   # 091: the rule is whPickRule
    ('a tap picking alone (088, D4)', "const touch = ev.pointerType === 'touch' || ev.pointerType === 'pen', kb = ev.type === 'keydown';", "const touch = false, kb = ev.type === 'keydown';", ('saved',)),
    ('Saved runs: Shift+click a toggle, not a range (091, D12)', "H.anc = whPickRule(ev, S, id, order, H.anc || null);", "H.anc = whPickRule(ev, S, id, [], H.anc || null);", ('saved',)),
    ('Saved runs: Shift+click selects the page\'s text (091, D12)', "ev.target.closest('#whPnSum [data-wh-lr], [data-hm-row]') && !ev.target", "ev.target.closest('#whPnSum [data-wh-lr]') && !ev.target", ('saved',)),
    ('Open on the run already open (088, D5)', "const one = k === 1 && picked[0].id !== cur;", "const one = k === 1;", ('saved',)),
    ('Pin with every picked run pinned pinning (088, D5)', "if(!!runs.find(r => r.id === id).pin === all) hmRunPin(id);", "if(!runs.find(r => r.id === id).pin) hmRunPin(id);", ('saved',)),
    ('the bar\'s Delete leaving Start over? up (088, D5)', "H.sel.clear(); H.sAsk = false; H.rs = false; H.delAsk = null; }", "H.sel.clear(); H.sAsk = false; H.delAsk = null; }", ('saved',)),
    ('a section that doesn\'t fold (088, D6)', "else if(d.hmSec){ if(H.secFold.has(d.hmSec)) H.secFold.delete(d.hmSec); else H.secFold.add(d.hmSec); }", "else if(d.hmSec){ }", ('saved',)),
    ('the home side on every row (088, D3)', "(r.here && r.here.id !== whFocus() ?", "(r.here ?", ('saved',)),
    ('+ Finisher not cyan while its row is open (088, D11)', "!full, !!H.addF)", "!full, false)", ('saved',)),
    ('Done under way erasing the run (088, D13)', "  hmRunShut(r.id, true);\n  Object.assign(H,", "  hmReset(); hmRunShut(r.id, true);\n  Object.assign(H,", ('saved',)),
    ('a run closed with Done opened again by itself (088, D17)', "!x.done && !x.shut && (wk", "!x.done && (wk", ('saved',)),   # 095: the line also takes the hole a line's menu asked for
    ('Open leaving the run marked closed (088, D17)', "hmRunShut(r.id, false); delete r.shut; hmRunLoad(r);", "hmRunLoad(r);", ('saved',)),
    ('the end card without its pin (088, D14)', "${hmEndPinHtml(r)}</div>", "</div>", ('saved',)),
    ('Redo kept after a new answer (088, D16)', "c.arr !== r.log || c.len !== r.log.length || c.last !== r.log[r.log.length - 1]){", "c.arr !== r.log){", ('saved',)),
    ('Redo by the run\'s id only (088, R2)', "if(!r || !c || c.run !== r || c.arr !== r.log ||", "if(!r || !c || c.run.id !== r.id ||", ('saved',)),
    ('Redo of Gone not asking again (088, R3)', "if(H.pl.done && H.pl.obs === 'gone') hmGoneAsk();", "if(false) hmGoneAsk();", ('saved',)),
    ('Redo not putting the rows back (088, D16)', "r.log = c.log; r.rows = c.rows;", "r.log = c.log;", ('saved',)),
    ('the tabs under 44 px on a phone (088)', ".hm-pop .hm-tabs .subtab-btn{min-height:44px;} ", "", ('saved',)),
    ('the phone toolbar not wrapping', ".wh-ctl{left:8px; right:8px; justify-content:flex-end; gap:6px; flex-wrap:wrap; pointer-events:none;} .wh-ctl > *{flex:none; pointer-events:auto;}", ".wh-ctl{left:8px; right:8px; justify-content:flex-end; gap:6px;}", ('phone',)),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        out, errs = cases(b, HTML)
        for o in out: check(False, o)
        check(not out, 'the steps (crit, roll, both sides, the risk, the finisher, polarization, words, a slow plan\'s faster jump, the time), fits\' and hulls\' masses, the panel, + Add\'s Linked to, a phone; 072: the odds split, stuck first, the safe mass, + Finisher, saved runs, WH-01, a ship lost; 078: the gauge, the ways, the answers, More…; 080: the finisher sent when it\'s the only safe step; 135: the faster way out cold first')
        check(not errs, f'no page errors {errs[:3]}')
        for name, old, new, parts in MUTANTS:
            if PAGE.count(old) != 1: check(False, f'mutant "{name}": its line isn\'t in the page once'); continue
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f:
                f.write(PAGE.replace(old, new)); mp = f.name
            try:
                try: mo, me = cases(b, mp, parts)
                except Exception as e: mo, me = [f'the check stopped: {str(e).splitlines()[0]}'], []
                check(bool(mo) or bool(me), f'mutant "{name}" fails ({(mo or me or ["nothing"])[0][:90]})')
            finally: os.unlink(mp)
        b.close()
    print('FAILURES:', fails)
    sys.exit(1 if fails else 0)
