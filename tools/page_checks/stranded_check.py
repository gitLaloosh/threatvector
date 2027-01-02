"""The Wormholes tab: who gets stranded if a hole closes (build queue 140; roadmap/roll-check-plan.md, mockup Claude outputs/connection_menu_mockup.html).
The owner: "maybe we dont need the roll check if we automatically show who would be cut off", "let's go with option B", "we should probably limit
"stranded" status to those who are in j-space ... UNLESS thay are in one of the entrance or exit systems".

CCP's systems from the page's own tables, made-up pilots, no network. Expected answers worked out by hand from the drawn chain. Checks (the plan's section 8):
  * work: section 4's seven cases; k-space away from any hole, at a live exit, at a dead one, at the far end of the hole checked; Turnur; a wormhole
    the map doesn't show said nowhere; the only other way probably gone; the longer way's words;
  * side: End up in, both ways and from the far side in a run; the menu's nearer end from the selected system, from where you are, from neither;
  * state: each state's colour, number, words and the open list's; 0 gray on both kinds of map; an offline map; red with a step that can close the hole
    and amber with one that can't; logged-off pilots count whatever the setting;
  * mine: your own unshared character counts and is never sent; each row of the reminder; Track, and Characters with two; a place not known yet;
  * live: places changing with the panel open change the number, keep a half-typed field and the focus; nothing rewritten when nothing changed;
  * map: the count on the hole's line only while its menu or New Run / This Run is open; none at 0 or offline; at every zoom;
  * fit: 390 px: long names, 30 pilots in 8 rows, 44 px, nothing sideways; the arrow keys; HTML in a name is text;
  * mutants; no page errors.
"""
import sys, os, re, tempfile
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails += 1

# window.C(links, o): a new chain of letters (H home, A B C D wormhole systems; J Jita, M Amarr, T Turnur, P Perimeter), old: past its time; window.SH(pilots, x): a stand-in
# shared map in front; window.P: a pilot; window.OWN(list): your own characters [n, tracked, online or null, system letter]
SEED = """() => { localStorage.clear(); localStorage.setItem('tvWhMass', '{}'); switchTab('wh'); const T = whTable(), c5 = [...T.ids.keys()].filter(i => T.cls[i] === '5' && /^J\\d{6}$/.test(T.names[i])).slice(20, 26).map(i => T.ids[i]);
  const N = window.N = {H: c5[0], A: c5[1], B: c5[2], C: c5[3], D: c5[4], X: c5[5], J: 30000142, M: 30002187, T: 30002086, P: 30000144}, t = Date.now();
  window.SENT = []; window.shSend = (m, o) => SENT.push(o); window.shQueue = (m, o) => SENT.push(o); window.shConnect = async () => {}; window.shCacheSave = () => {};
  window.C = (links, o = {}) => { const S = whState(); whMenuClose(false); whPopClose(); S.st.sys = {}; S.st.links = []; S.st.pos = {}; S.mk = {}; S.ends = {}; S.lnMenu = null; S.strO = {menu: false, mass: false};
    for(const q of links){ const [a, b, x] = q; for(const n of [a, b]) S.st.sys[N[n]] = {t, seen: t}; S.st.links.push({a: N[a], b: N[b], t: x === 'old' ? t - 60 * 36e5 : t - 36e5, u: t, seen: t, sig: '', type: '', life: '', mass: '', size: '', ...(x && typeof x === 'object' ? x : {})}); }
    S.last = o.last === undefined ? N.H : o.last; S.sel = o.sel === undefined ? N.H : o.sel; S.drawKey = ''; if(S.M) S.M.cam = null; S.pn = {}; whPaint(true); return S; };
  window.P = (id, at, x = {}) => ({id, name: 'Mk ' + id, sys: N[at] || at, on: true, ship: '', ...x});
  window.SH = (here, x = {}) => { sh.maps.mock = {id: 'mock', name: 'Made-up Chain', acl: null, pend: [], tries: 0, timer: 0, ws: null, seq: 0, role: 'member', conn: 'live', why: '', here, you: [], who: [], ...x}; sh.front = 'mock'; };
  window.OWN = (L) => { ch.idx = L.map(([id]) => ({id, name: 'Mk Own ' + id, st: 'ok', scp: [], chk: 0})); sh.track = new Set(L.filter(q => q[1]).map(q => q[0])); sh.trk = new Map(); ch.live = new Map();
    for(const [id, tr, on, at] of L) if(on !== null || at) ch.live.set(id, {on, onAt: Date.now(), sys: at ? N[at] : null, sysAt: at ? Date.now() : 0}); };
  window.L = (a, b) => whLinkOf(N[a], N[b]); window.MENU = (a, b, open) => { whMenuClose(false); whS.strO = {menu: !!open, mass: false}; whLnMenuOpen(L(a, b), 4, 4); };
  window.MASS = (a, b, o = {}) => { whPopClose(); whS.strO = {menu: false, mass: !!o.open}; whPop('mass'); const H = hmState(); Object.assign(H, {run: null, pl: null, prev: null, tab: 'run', pick: false, fin: o.fin || 'this', link: L(a, b)}); hmFromLink(whFocus()); hmPaint(); };
  window.SEE = () => { const S = whS, b = [...S.el.querySelectorAll('button.wh-str')].filter(x => x.offsetParent), q = b[0], l = [...S.el.querySelectorAll('[data-wh-strb="list"] .hm-now')].find(x => x.offsetParent), v = (e) => !e ? '' : e.classList.contains('hm-v-risky') ? 'red' : e.classList.contains('hm-v-slow') ? 'amber' : 'gray';
    return {signs: b.length, v: v(q), n: q ? q.querySelector('i').textContent : '', t: q ? q.querySelector('b').textContent : '', s: q && q.querySelector('small') ? q.querySelector('small').textContent.replace(/\\u00a0/g, ' ') : '', tri: q ? /viewBox="0 0 40 36"/.test(q.innerHTML) : false, lab: q ? q.getAttribute('aria-label') : '', lv: v(l), list: l ? [...l.querySelectorAll('.hm-top span, .sh-pr, .hm-sub, .wh-strm')].map(e => e.innerText === e.innerText.toUpperCase() ? e.textContent : e.innerText).join(' ').replace(/\\s+/g, ' ') : '', tag: S.str ? S.str.v : null}; };
  window.W = (a, b, ref, ps) => { const r = whStrWork(L(a, b), N[ref], ps); return r && {cut: r.cut.map(p => p.id), gate: r.cut.filter(p => p.gate).map(p => [p.id, p.jumps]), far: r.far.map(p => [p.id, p.jumps]), how: r.far.concat(r.cut.filter(p => p.gate)).map(p => p.how.join('|')), away: r.away, old: r.old}; };
  whSnapV = true; whMake(); SH([]); C([['H', 'A']]); return N; }"""
# what the page has asked for, without portraits and the system names (asked again on any map redraw while there's no network, as here)
REQ = "performance.getEntriesByType('resource').filter(e => !/images\\.evetech|universe\\/names/.test(e.name)).map(e => e.name).join(' ')"
FOUR = "[['H', 'A'], ['A', 'B'], ['A', 'J'], ['H', 'C']]"
RUN = "(st) => { C(" + FOUR + "); SH([P(1, 'A')]); MASS('H', 'A'); const H = hmState(); H.ty = 'N766'; H.st = st; H.goal = 'roll'; H.run = {id: 'rtest', made: 1, link: whLinkKey(N.H, N.A), mass0: '', here: {id: N.H, name: 'h'}, there: {id: N.A, name: 'a'}, code: 'N766', st0: st, goal: 'roll', fin: 'this', ships: [{name: 'Battleship', label: 'Battleship', modes: [{k: 'hot', lab: 'MWD on', m: 300000}, {k: 'cold', lab: 'prop off', m: 200000}]}], rows: [], log: []}; H.pl = hmRunPl(H.run); hmPaint(); }"

def start(b, html, w, errs):
    touch = w < 600
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 844 if touch else 1000}, has_touch=touch, is_mobile=touch)
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('file:') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + html); pg.wait_for_timeout(300); pg.evaluate("switchTab('wh')"); pg.wait_for_function("itGraphGet() && itMapTable() && whS && whS.el", timeout=20000); N = pg.evaluate(SEED); pg.wait_for_timeout(120)
    return ctx, pg, N

def cases(b, html, parts=('work', 'side', 'state', 'mine', 'live', 'map', 'fit')):
    out, errs = [], []
    for w in ((1440, 390) if 'fit' in parts else (1440,)):
        ctx, pg, N = start(b, html, w, errs); ev = pg.evaluate
        def ok(c, m):
            if not c: out.append(f'{w}px: {m}')
        see = lambda: ev("SEE()")
        if 'work' in parts and w > 600:
            def same(t, chain, args, want):
                r = ev(f"() => {{ C({chain}); return W({args}); }}"); r = {k: r[k] for k in want}; ok(r == want, f'{t}: {r}, want {want}')
            same('two beyond it', FOUR, "'H', 'A', 'H', [P(1, 'A'), P(2, 'B'), P(3, 'C'), P(4, 'D')]", {'cut': [1, 2], 'far': [], 'away': 0})
            same('a loop back', "[['H', 'A'], ['A', 'B'], ['B', 'H']]", "'H', 'A', 'H', [P(1, 'A'), P(2, 'B')]", {'cut': [], 'far': [[1, 2]], 'old': ''})
            same('the loop past its time', "[['H', 'A'], ['A', 'B'], ['B', 'H', 'old']]", "'H', 'A', 'H', [P(1, 'A'), P(2, 'B')]", {'cut': [1, 2], 'far': [], 'old': f"{ev('whName(N.B)')} → {ev('whName(N.H)')}"})
            g = ev("itRpSearch(itGraphGet().N, itGraphGet().idx.get(N.M), (x) => itGraphGet().adj[x], () => 1, () => false).len[itGraphGet().idx.get(N.J)]") if ev("!!(itGraphGet().idx && itGraphGet().adj)") else ev("(() => { C([['H', 'J'], ['C', 'M']]); const G = whRtGraph(); return itRpSearch(G.N, G.idx(N.M), (x) => x < G.n ? G.T.adj[x] : [], () => 1, () => false).len[G.idx(N.J)]; })()")
            same('round by the gates', "[['H', 'A'], ['A', 'J'], ['H', 'M', {mass: 'critical'}]]", "'H', 'A', 'H', [P(1, 'A'), P(2, 'J')]", {'cut': [1, 2], 'gate': [[1, g + 2], [2, g + 1]], 'far': []})
            same('stargates only before too', "[['H', 'A'], ['A', 'J'], ['H', 'M'], ['P', 'B']]", "'H', 'A', 'H', [P(1, 'B')]", {'cut': [], 'gate': []})
            same('a hole past the gates, its only gates cut', "[['H', 'J'], ['M', 'B']]", "'H', 'J', 'H', [P(1, 'B')]", {'cut': [1], 'gate': []})
            same('a loop of wormholes beside a way by gates', "[['H', 'A'], ['A', 'J'], ['H', 'M'], ['A', 'B'], ['B', 'H']]", "'H', 'A', 'H', [P(1, 'A')]", {'cut': [], 'far': [[1, 2]]})
            # the owner's map: home between two chains, each with its own k-space exit; four past the hole
            ev("() => { C([['H', 'B'], ['B', 'M'], ['H', 'A'], ['A', 'J']]); SH([P(1, 'A'), P(2, 'A'), P(3, 'A'), P(4, 'A'), P(5, 'B'), P(6, 'H')]); MASS('H', 'A', {open: true}); }"); r = see(); ok([r['n'], r['v'], r['t'], r['tag']] == ['4', 'amber', 'Stranded, except via k-space', 'hm-v-slow'] and r['s'].startswith(f'{g + 3} jumps home · Mk 1') and 'The only way back is through k-space:' in r['list'] and f'{g} by gate' in r['list'] and 'longer way' not in r['list'], f'two chains with k-space exits: {r}')
            ev("() => { sh.maps.mock.here.push(P(7, 'J')); whPaint(false); }"); r = see(); ok(r['n'] == '5' and r['s'].startswith(f'{g + 2}+ jumps') and 'locked out' not in r['list'], f'the exit counts too, the nearest first in the words: {r["n"]}, {r["s"]!r}, {r["list"][:120]!r}')
            ev("() => { L('H', 'A').mass = 'critical'; hmFromLink(whFocus()); hmPaint(); }"); r = see(); ok(r['v'] == 'red' and r['t'] == 'Stranded if it closes, and it’s under 10%' and 'jumps home via k-space' in r['s'], f'red keeps its words: {r["t"]!r}, {r["s"]!r}'); ev('whPopClose()')
            r = ev("(() => { C([['H', 'A'], ['A', 'J'], ['H', 'M', {mass: 'critical', size: 'small'}]]); return W('H', 'A', 'H', [P(1, 'A')]).how[0]; })()"); ok(f'{g} by gate' in r and ev("WH_RT_MASS.critical") in r and ev("WH_RT_SIZE.small") in r, f'why a longer way may not hold: {r!r}')
            same('an exit and no other', "[['H', 'A'], ['A', 'J']]", "'H', 'A', 'H', [P(1, 'J'), P(2, 'M'), P(3, 'P')]", {'cut': [1], 'away': 2})
            same('the checked one past its time', "[['H', 'A', 'old']]", "'H', 'A', 'H', [P(1, 'A')]", {'cut': [1]})
            same('seen from the other end', "[['H', 'A'], ['A', 'B']]", "'H', 'A', 'A', [P(1, 'H'), P(2, 'B')]", {'cut': [1], 'far': []})
            same('an exit whose hole is past its time', "[['H', 'A'], ['A', 'J', 'old']]", "'H', 'A', 'H', [P(1, 'J')]", {'cut': [], 'away': 1})
            same('the far end of the hole checked, past its time too', "[['H', 'J', 'old']]", "'H', 'J', 'H', [P(1, 'J')]", {'cut': [1], 'away': 0})
            same('Turnur with no hole', "[['H', 'A']]", "'H', 'A', 'H', [P(1, 'T')]", {'cut': [], 'away': 1}); same('Turnur with one', "[['H', 'A'], ['A', 'T']]", "'H', 'A', 'H', [P(1, 'T')]", {'cut': [1], 'away': 0})
            same('a wormhole this map doesn\'t show', "[['H', 'A']]", "'H', 'A', 'H', [P(1, 'X')]", {'cut': [], 'far': [], 'away': 0})
            same('online first, wormhole space before k-space, by name', FOUR, "'H', 'A', 'H', [P(5, 'A', {on: false}), P(2, 'J'), P(4, 'B'), P(3, 'A')]", {'cut': [3, 4, 2, 5]})
            ev("() => { C(" + FOUR + "); SH([P(1, 'X'), P(2, 'M')]); MENU('H', 'A', true); }"); r = see(); ok(r['n'] == '0' and 'Mk 1' not in r['list'] and '1 elsewhere in k-space, not counted.' in r['list'], f'nothing is said of a wormhole the map doesn\'t show: {r["list"]!r}')
            ev("() => { C([['H', 'A'], ['A', 'B'], ['B', 'H', 'old']]); SH([P(1, 'A')]); MENU('H', 'A', true); }"); r = see()['list']; ok('There is another way, but ' in r and ' is probably gone.' in r, f'the only other way, probably gone, is said: {r!r}')
            ev("() => { C([['H', 'A'], ['A', 'B'], ['B', 'H']]); SH([P(1, 'A')]); MENU('H', 'A', true); }"); r = see(); ok(r['n'] == '0' and '1 has a longer way back:' in r['list'] and 'Mk 1' in r['list'] and '2 jumps' in r['list'], f'a longer way back is listed: {r}')
        if 'side' in parts and w > 600:
            nm = {k: ev(f"whName(N.{k})") for k in 'HA'}
            for fin, n, k in (('this', '2', 'H'), ('other', '1', 'A')):
                ev("(f) => { C(" + FOUR + "); SH([P(1, 'A'), P(2, 'B'), P(3, 'C')]); MASS('H', 'A', {fin: f, open: true}); }", fin); r = see(); ok(r['n'] == n and f'seen from {nm[k]}' in r['list'], f'New Run, End up in {fin}: {r["n"]}, {r["list"][:80]!r}')
            for fin, k in (('this', 'H'), ('other', 'A')):
                r = ev("(f) => { const S = C(" + FOUR + "); SH([]); MASS('H', 'A', {fin: f}); const H = hmState(); H.run = {here: {id: N.H}, there: {id: N.A}, log: []}; H.pl = {fin: f}; H.nl = null; S.last = S.sel = N.A; const x = whStrRef(L('H', 'A'), false); H.run = H.pl = null; return whName(x); }", fin); ok(r == nm[k], f'a run seen from the far side still ends {fin}: {r}')
            ev("() => { C(" + FOUR + "); SH([P(1, 'A'), P(2, 'B')]); MASS('H', 'A', {open: true}); whS.last = whS.sel = N.A; whPaint(false); }"); r = see(); ok(r['n'] == '2' and f'seen from {nm["H"]}' in r['list'], f'you jump through with New Run open: still the side picked: {r["n"]}, {r["list"][:80]!r}')
            fb = "[...document.querySelectorAll('.hm-pop [data-hm-set=\"fin\"]')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.textContent.trim()).join()"
            ev("hmPaint()"); r = see(); q = ev(fb); ok(r['n'] == '2' and nm['H'] in q and nm['A'] not in q, f'drawn again, End up in says the same system: {r["n"]}, {q!r}')
            r = ev("() => { C([['A', 'H'], ['C', 'D']], {last: N.D, sel: N.C}); return whName(whStrRef(L('H', 'A'), true)); }"); ok(r == nm['A'], f'neither joined to it: its first end: {r}')
            ev("() => { C(" + FOUR + ", {last: N.A, sel: N.H}); SH([P(1, 'A'), P(2, 'H'), P(3, 'H'), P(4, 'C')]); MENU('H', 'A', true); }"); r = see(); ok(r['n'] == '1' and r['s'] == 'Mk 1' and f'seen from {nm["H"]}' in r['list'], f'you past the hole, home selected: only those past it: {r["n"]}, {r["s"]!r}')
            r = ev("() => { C([['H', 'A'], ['A', 'B'], ['C', 'D']], {last: N.B, sel: N.C}); return whName(whStrRef(L('H', 'A'), true)); }"); ok(r == nm['A'], f'the selected system not joined to it: where you are: {r}')
            for last, sel, k in (("N.B", "N.H", 'H'), ("N.C", "N.A", 'A'), ("null", "N.B", 'A'), ("N.D", "N.C", 'H'), ("N.B", "null", 'A'), ("N.C", "null", 'H')):
                r = ev(f"() => {{ C({FOUR}, {{last: {last}, sel: {sel}}}); return whName(whStrRef(L('H', 'A'), true)); }}"); ok(r == nm[k] , f'the menu, you at {last}, focus {sel}: {r}, want {nm[k]}')
        if 'state' in parts and w > 600:
            S2 = "SH([P(1, 'A'), P(2, 'B', {on: false}), P(3, 'C')]);"
            ev("() => { C(" + FOUR + "); " + S2 + " MENU('H', 'A', true); }"); r = see(); ok([r[k] for k in ('signs', 'v', 'n', 't', 's', 'tri', 'lv', 'tag')] == [1, 'amber', '2', 'Stranded if this closes', 'Mk 1 and Mk 2', True, 'amber', 'hm-v-slow'], f'amber: {r}')
            ok('2 would be stranded' in r['list'] and 'logged off' in r['list'] and 'Only pilots sharing their location are checked.' in r['list'], f'the open list: {r["list"]!r}'); ok(r['lab'] == '2 Stranded if this closes. Mk 1 and Mk 2', f'its label: {r["lab"]!r}')
            ok(ev("(() => { const d = document.querySelector('.wh-smenu'), a = [...d.children].map(x => x.className + (x.dataset.whStrb || '')); return d.querySelector('[data-wh-strb]').compareDocumentPosition(d.querySelector('[data-wh-ct]')) & 4; })()"), 'first in the menu, above the types')
            ev("() => { L('H', 'A').mass = 'critical'; whLnRedraw(); }"); r = see(); ok([r['v'], r['t'], r['lv']] == ['red', 'Stranded if it closes, and it’s under 10%', 'red'], f'under 10%: {r}')
            ev("() => { C(" + FOUR + "); SH([P(3, 'C')]); MENU('H', 'A', true); }"); r = see(); ok([r[k] for k in ('v', 'n', 't', 's', 'tri', 'lv', 'tag')] == ['gray', '0', 'Nobody known would be stranded', '', False, 'gray', ''] and 'Nobody known would be stranded' in r['list'], f'nobody: {r}')
            ev("() => { sh.front = null; OWN([]); C(" + FOUR + "); MENU('H', 'A', true); }"); r = see(); ok(r['v'] == 'gray' and r['n'] == '0' and 'Only your tracked characters are checked.' in r['list'], f'nobody, your own map: {r}')
            ev("() => { C(" + FOUR + "); SH([P(1, 'A')], {conn: 'off'}); MENU('H', 'A', true); }"); r = see(); ok([r['v'], r['n'], r['t'], r['s'], r['tag']] == ['gray', '?', 'Can’t check', 'The map is offline', ''] and 'Mk 1' not in r['list'], f'offline: {r}')
            ev("() => { C(" + FOUR + "); SH([P(1, 'A')], {role: 'viewer'}); SENT.length = 0; MENU('H', 'A'); }"); pg.click('button.wh-str'); r = see(); ok(r['n'] == '1' and r['list'] and ev("SENT.length") == 0, f'a Viewer sees it, nothing sent: {r["n"]}, {ev("SENT.length")}')
            ok(ev("document.querySelector('button.wh-str').getAttribute('aria-expanded')") == 'true' and ev("document.activeElement.dataset.whStrx") == 'menu', 'a press opens it and keeps the focus'); ev("document.querySelector('button.wh-str').click()"); ok(see()['list'] == '', 'a second press shuts it')
            ev("() => { C(" + FOUR + "); SH([P(1, 'J'), P(2, 'A')]); MENU('H', 'A', true); }"); ok('1 of them in k-space, locked out' in see()['list'], 'those locked out in k-space are told apart')
            # a run: a Battleship on an N766 (2,000,000 t ±10%) at more than 50% can't close it on the first jump; under 10% it can
            run = RUN
            ev(run, 'fresh'); r = see(); ok(ev("!!hmState().step && !hmState().step.none && hmShare(hmState().pl.P, hmState().step.m) === 0") and [r['signs'], r['v'], r['t']] == [1, 'amber', 'Stranded if this closes'], f'a step that can\'t close it: {r}')
            ok(ev("!!document.querySelector('.hm-sum button.wh-str')"), 'in a run, inside the pinned line')
            ev(run, 'critical'); r = see(); ok(ev("hmShare(hmState().pl.P, hmState().step.m) > 0") and [r['v'], r['t']] == ['red', 'Stranded if this jump closes it'], f'a step that can close it: {r}')
            ev(run, 'fresh'); r = see(); ok(r['v'] == 'amber', f'amber again with the next step that can\'t: {r["v"]}')
            ev("() => { hmState().pl.done = 'gone'; hmState().pl.obs = 'gone'; hmPaint(); }"); ok(see()['signs'] == 0, 'not once the run is finished'); ev("() => { const H = hmState(); H.pl = H.run = null; hmPaint(); }"); ok(see()['signs'] == 1, 'New Run has it')
            ev("() => { hmState().tab = 'sheet'; hmPaint(); }"); ok(see()['signs'] == 0 and see()['tag'] is None, 'not on the Cheat Sheet'); ev("() => { hmState().tab = 'saved'; hmPaint(); }"); ok(see()['signs'] == 0, 'not on Saved Runs')
            ev("() => { const H = hmState(); H.tab = 'run'; H.link = null; H.pick = true; hmPaint(); }"); ok(see()['signs'] == 0, 'not while picking a hole'); ev("whPopClose()")
        if 'mine' in parts and w > 600:
            own = "(L) => { C(" + FOUR + "); OWN(L); MENU('H', 'A', true); }"
            for m in ('', 'mock'):
                ev("(m) => { SH([P(1, 'A')], {you: [70]}); sh.front = m || null; SENT.length = 0; shShareSet('mock', [70], false); }", m); t = 'shared' if m else 'your own map'
                ev(own, [[71, True, True, 'B']]); r = see(); ok(r['n'] == ('2' if m else '1') and 'Mk Own 71 (you)' in r['s'] and r['list'].count('Mk Own 71 (you)') == 1, f'{t}: your own tracked character counts: {r["n"]}, {r["s"]!r}'); ev("() => { sh.track.add(70); ch.live.set(70, {on: true, onAt: Date.now(), sys: N.H, sysAt: Date.now()}); }"); r = ev("[shHereOut(sh.maps.mock).map(x => x.id), JSON.stringify([SENT, sh.maps.mock.here])]"); ok(r[0] == [70] and '71' not in r[1], f'{t}: and is never sent')
                ev(own, [[72, False, True, None]]); r = see(); ok(r['s'].endswith('1 of yours not tracked') and 'Online, not tracked: Mk Own 72' in r['list'], f'{t}: online, Track off: {r["s"]!r}, {r["list"]!r}')
                ev(own, [[72, False, False, None]]); r = see(); ok('tracked' not in r['s'] and 'not tracked' not in r['list'] and 'Mk Own' not in r['list'], f'{t}: logged off, nothing said: {r["list"]!r}')
                ev(own, [[72, False, None, None]]); r = see(); ok('tracked' not in r['s'] and 'Not tracked: Mk Own 72' in r['list'] and 'Online' not in r['list'], f'{t}: not known: only in the list: {r["s"]!r}, {r["list"]!r}')
                q = ev(REQ); ok(pg.locator('.wh-strm button').inner_text() == 'Track', f'{t}: one name, Track')
                pg.click('.wh-strm button'); r = see(); ok(ev("[...sh.track]") == [72] and 'Tracking Mk Own 72: no location yet.' in r['list'] and 'ot tracked' not in r['list'], f'{t}: Track turns that one on: {r["list"]!r}'); ok(ev(REQ) == q, f'{t}: no request')
                ev("() => { ch.live.set(72, {on: true, onAt: Date.now(), sys: N.A, sysAt: Date.now()}); whPaint(false); }"); r = see(); ok('Mk Own 72 (you)' in r['s'] and 'no location' not in r['list'], f'{t}: then it counts by itself: {r["s"]!r}')
                ev(own, [[72, False, True, None], [73, False, True, None]]); r = see(); ok('2 of yours not tracked' in r['s'] and pg.locator('.wh-strm button').inner_text() == 'Characters', f'{t}: two of them: {r["s"]!r}')
                pg.click('.wh-strm button'); ok(ev("[...sh.track].length") == 0 and ev("(() => { const e = document.querySelector('#eveTab'); return !!(e && e.offsetParent); })()"), f'{t}: Characters opens that tab and turns nothing on'); ev("typeof closeProfile === 'function' ? closeProfile() : document.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true}))")
            ev("() => { SH([{id: 71, name: 'Mk Own 71', sys: N.H, on: true, at: 5}]); C(" + FOUR + "); OWN([[71, true, true, 'A']]); MENU('H', 'A', true); }"); r = see(); ok(r['n'] == '1', f'the newer place of the two counts: {r["n"]}')
            ev("() => { OWN([]); SH([P(1, 'A')], {who: [{id: 1, name: 'Mk 1'}, {id: 9, name: 'Mk Noplace'}]}); C(" + FOUR + "); MENU('H', 'A', true); }"); ok('Noplace' not in ev("document.querySelector('.wh-smenu').textContent"), 'another member with no place is named nowhere')
        if 'live' in parts and w > 600:
            ev("() => { OWN([]); SH([P(1, 'H')]); C(" + FOUR + "); MASS('H', 'A', {open: true}); const p = hmPop(); p.querySelector('[data-hm=\"link\"]').focus(); window.KEEP = [p.querySelector('[data-hm=\"link\"]'), p.firstElementChild]; const i = document.createElement('input'); i.id = 'half'; p.querySelector('[data-hm=\"link\"]').parentNode.appendChild(i); i.value = 'Meg'; i.focus(); }")
            ok(see()['n'] == '0', 'nobody to begin with'); ev("() => { sh.maps.mock.here = [P(1, 'A')]; whPaint(false); }"); r = see(); ok(r['n'] == '1' and r['tag'] == 'hm-v-slow', f'a place changing shows without a press: {r["n"]}')
            ok(ev("KEEP.every(x => x.isConnected) && document.activeElement.id === 'half' && document.activeElement.value === 'Meg'"), 'the panel isn\'t redrawn: a half-typed field and the focus stay')
            r = ev("async () => { let n = 0; const o = new MutationObserver(m => { n += m.length; }); for(const e of whS.el.querySelectorAll('[data-wh-strb]')) o.observe(e, {childList: true}); const d = window.whDraw; let k = 0; window.whDraw = (...a) => { k++; return d(...a); }; for(let i = 0; i < 5; i++) whPaint(false); await new Promise(r => setTimeout(r, 50)); window.whDraw = d; o.disconnect(); return [n, k]; }"); ok(r == [0, 0], f'nothing rewritten or redrawn when nothing changed: {r}')
            ev("() => { document.querySelector('.hm-pop button.wh-str').focus(); sh.maps.mock.here = [P(1, 'A'), P(2, 'B')]; whPaint(false); }"); ok(see()['n'] == '2' and ev("document.activeElement.dataset.whStrx") == 'mass', 'the focus stays on the sign when its number changes')
            ok(ev("document.querySelector('.hm-pop [data-wh-strb=\"sign\"]').getAttribute('aria-live')") == 'polite', 'a new number is read out'); ev("() => { sh.maps.mock.here = [P(1, 'A'), P(3, 'B')]; whPaint(false); }"); ok(ev("document.querySelector('.hm-pop [data-wh-strb=\"sign\"]').getAttribute('aria-live')") == 'off', 'a new name alone isn\'t')
            ev("() => { hmState().fin = 'other'; hmPaint(); }"); ok(see()['n'] == '0', 'the finish side changing'); ev("() => { hmState().fin = 'this'; whS.st.links.push({...L('H', 'C'), a: N.B, b: N.H}); whPaint(false); }"); ok(see()['n'] == '0', 'a new way round on the map'); ev("whPopClose()")
        if 'map' in parts and w > 600:
            # the tab's own colour on the canvas, just above the hole's gauge
            px = """([a, b]) => { const S = whS, l = L(a, b), g = S.M.gauges.find(q => q.l === l), c = S.M.cam, d = devicePixelRatio || 1, v = document.querySelector('.wh-box canvas'), x = (g.q.x - c.x) * c.s, y = (g.q.y - c.y) * c.s, D = v.getContext('2d').getImageData(Math.round((x - 34) * d), Math.round((y - 55) * d), Math.round(68 * d), Math.round(43 * d)).data;
              const T = (n) => { const e = document.createElement('i'); e.style.color = getComputedStyle(document.documentElement).getPropertyValue(n); document.body.appendChild(e); const m = getComputedStyle(e).color.match(/\\d+/g).map(Number); e.remove(); return m; }, H = (t) => { let n = 0; for(let i = 0; i < D.length; i += 4) if(Math.abs(D[i] - t[0]) + Math.abs(D[i + 1] - t[1]) + Math.abs(D[i + 2] - t[2]) < 12) n++; return n; }; return [H(T('--amber')), H(T('--danger'))]; }"""
            go = "() => { OWN([]); SH([P(1, 'A')]); C(" + FOUR + "); }"
            ev(go); z = ev(px, ['H', 'A']); ev("MENU('H', 'A')"); a = ev(px, ['H', 'A']); o = ev(px, ['H', 'C']); ok(z[0] < 60 and a[0] > 400 and o[0] < 60, f'the count on that line only, while its menu is open: {z}, {a}, {o}')
            ev("() => { L('H', 'A').mass = 'critical'; whLnRedraw(); whPaint(true); }"); r = ev(px, ['H', 'A']); ok(r[1] > 400 and r[0] < 60, f'red under 10%: {r}'); ev("whMenuClose(false)"); r = ev(px, ['H', 'A']); ok(r[1] < 200 and ev("whS.str") is None, f'gone when the menu closes: {r}')
            ev(go); ev("MASS('H', 'A')"); r = ev(px, ['H', 'A']); ok(r[0] > 400, f'with New Run open: {r}'); ev("whPopClose()"); r = ev(px, ['H', 'A']); ok(r[0] < 60, f'gone when the panel closes: {r}')
            ev("MASS('H', 'A')"); r = ev(px, ['H', 'A']); ev("whPop('mass')"); z = ev(px, ['H', 'A']); ok(r[0] > 400 and z[0] < 60, f'gone with the Mass button too: {r}, {z}')
            ev(go); ev("() => { SH([]); MENU('H', 'A'); }"); r = ev(px, ['H', 'A']); ok(r[0] < 60, f'none at 0: {r}'); ev("() => { SH([P(1, 'A')], {conn: 'off'}); whLnRedraw(); whDraw(); }"); r = ev(px, ['H', 'A']); ok(r[0] < 60, f'none offline: {r}')
            ev(go); ev("MENU('H', 'A')"); big = ev(px, ['H', 'A']); r = ev("(k) => { const M = whS.M, b = document.querySelector('.wh-box').getBoundingClientRect(), g = M.gauges.find(q => q.l === L('H', 'A')).q; M.cam.s = 0.22; M.cam.x = g.x - 300 / 0.22; M.cam.y = g.y - 250 / 0.22; whDraw(); return true; }", 0); far = ev(px, ['H', 'A']); ok(far[0] > 0.75 * big[0], f'one size far out: {far} against {big}')
        if 'fit' in parts:
            ev("() => { OWN([[72, false, true, null]]); SH([...Array(30).keys()].map(i => P(100 + i, 'A', {name: 'Mk Averylongpilotname the ' + i + 'th of them'}))); C(" + FOUR + "); MENU('H', 'A', true); }")
            fits = """() => { const q = [...document.querySelectorAll('button.wh-str')].find(x => x.offsetParent), r = q.getBoundingClientRect(), k = [...q.children].map(x => x.getBoundingClientRect()), s = q.querySelectorAll('small span'), L = [...document.querySelectorAll('[data-wh-strb="list"] .sh-pils')].find(x => x.offsetParent), y = L && L.getBoundingClientRect(), box = q.closest('.wh-smenu, .wh-pop');
              return {in: k.every(x => x.top >= r.top && x.bottom <= r.bottom && x.right <= r.right + 1), whole: !s.length || s[s.length - 1].scrollWidth <= s[s.length - 1].clientWidth + 1 && s[s.length - 1].getBoundingClientRect().right <= r.right, cut: s.length > 1 && s[0].scrollWidth > s[0].clientWidth, h: r.height, rows: L ? [...L.children].filter(x => x.getBoundingClientRect().bottom <= y.bottom + 1).length : 0, more: L ? L.scrollHeight > L.clientHeight : false, side: document.documentElement.scrollWidth <= innerWidth && box.scrollWidth <= box.clientWidth + 1, btn: Math.min(...[...document.querySelectorAll('.wh-strm button')].filter(x => x.offsetParent).map(x => x.getBoundingClientRect().height))}; }"""
            r = ev(fits); ok(r['in'] and r['whole'] and r['cut'] and r['side'], f'the menu: everything inside, the names shortened, "1 of yours not tracked" whole: {r}'); ok(7 <= r['rows'] <= 8 and r['more'], f'30 pilots: eight rows, then a scroll: {r["rows"]}')
            if w < 600: ok(r['h'] >= 43.5 and r['btn'] >= 43.5, f'44 px on a phone: {r["h"]}, {r["btn"]}')
            if os.environ.get('SHOTS'): pg.screenshot(path=f'{os.environ["SHOTS"]}/{w}_menu.png')
            y = ev("() => { const L = [...document.querySelectorAll('[data-wh-strb=\"list\"] .sh-pils')].find(x => x.offsetParent); L.scrollTop = 90; sh.maps.mock.here.pop(); whPaint(false); return [...document.querySelectorAll('[data-wh-strb=\"list\"] .sh-pils')].find(x => x.offsetParent).scrollTop; }"); ok(y == 90, f'the list keeps its place: {y}')
            ev("document.querySelector('.wh-smenu button.sh-ico, .wh-smenu .x-close, .wh-smenu [data-wh-ln]').focus()"); seen = set()
            for _ in range(8): pg.keyboard.press('ArrowDown'); seen.add(ev("document.activeElement.dataset.whStrx ? 'sign' : document.activeElement.dataset.whStrt ? 'track' : ''"))
            ok({'sign', 'track'} <= seen, f'the arrow keys reach the sign and Track: {seen}'); ev("whMenuClose(false)")
            ev("() => { MASS('H', 'A', {open: true}); }"); r = ev(fits); ok(r['in'] and r['whole'] and r['side'], f'New Run: {r}')
            if os.environ.get('SHOTS'): pg.screenshot(path=f'{os.environ["SHOTS"]}/{w}_mass.png')
            ev("() => { whPopClose(); SH([P(1, 'A', {name: '<img src=x onerror=\"window.BAD=1\"><b>Mk'})]); MENU('H', 'A', true); }"); pg.wait_for_timeout(60); ok('<img src=x' in see()['s'] and '<b>Mk' in see()['list'] and not ev("window.BAD") and ev("document.querySelectorAll('.wh-strs b b, .wh-strs small b, .wh-strs img[src=x]').length") == 0, 'HTML in a name is text')
        if 'fit' in parts:
            pg.set_viewport_size({'width': w, 'height': 640}); pg.wait_for_timeout(150)   # 143: the map, and so the panel, is as tall as the window: a short one, so the panel scrolls
            ev("() => { C(" + FOUR + "); SH([P(1, 'A')]); MASS('H', 'A'); }"); ev(RUN, 'fresh'); r = ev("() => { const s = hmPop().querySelector('.hm-sum').getBoundingClientRect(), n = hmPop().querySelector('.hm-steps :is(.hm-now, .hm-ways)').getBoundingClientRect(); return [Math.round(n.top - s.bottom), Math.round(s.height)]; }"); ok(r[0] >= 0, f'a run\'s step card isn\'t under the pinned line: {r}')
            if os.environ.get('SHOTS'): pg.screenshot(path=f'{os.environ["SHOTS"]}/{w}_run.png')
        ctx.close()
    return out, errs

MUTANTS = [
    ('the hole not taken out', "const A = run(null, false), B = run(l, false), WA = run(null, false, true), WB = run(l, false, true),", "const A = run(null, false), B = A, WA = A, WB = A,", ('work',)),
    ('a hole past its time still a way', "whS.st.links.filter(q => q !== l && whHoleMark(q) === 'gone')", "whS.st.links.filter(q => false)", ('work',)),
    ('the checked one left out before', "filter(q => q !== l && whHoleMark(q) === 'gone')), o =", "filter(q => whHoleMark(q) === 'gone')), o =", ('work',)),
    ('anyone in k-space counted', "if(!whIsJ(p.sys) && (x === undefined || !hs(x, null, false).length)){ o.away++; continue; }", "if(x === undefined) continue;", ('work',)),
    ('a wormhole not shown counted as elsewhere', "if(x === undefined && whIsJ(p.sys)) continue;", "if(x === undefined){ o.away++; continue; }", ('work',)),
    ('a way by stargates as a way home', "lost = WA.len[x] >= 0 && WB.len[x] < 0;", "lost = false;", ('work',)),
    ('any longer way by gates as stranded', "lost = WA.len[x] >= 0 && WB.len[x] < 0;", "lost = WB.len[x] < 0;", ('work',)),
    ('the k-space way not said', "(g.length ? 'Stranded, except via k-space' : 'Stranded if this closes')", "'Stranded if this closes'", ('work',)),
    ('the same length listed', "if(a < 0 || (b === a && !lost)) continue;", "if(a < 0) continue;", ('work',)),
    ('no word for the way that is probably gone', "o.old = `${whName(G.idOf(y))}", "o.gd = `${whName(G.idOf(y))}", ('work',)),
    ('a longer way without its why', "how: [gates ? `${gates} by gate` : '', ...w].filter(Boolean)", "how: []", ('work',)),
    ('no order', "o.cut.sort(ord); o.far.sort(ord);", "", ('work',)),
    ('the finish side ignored', "return H.fin === 'this' ? me : o; }", "return me; }", ('side',)),
    ('a run by where you are', "if(H.pl && H.run) return H.pl.fin === 'this' ? H.run.here.id : H.run.there.id;", "", ('side',)),
    ('the menu always from one end', "return b === undefined || a <= b ? l.a : l.b; }", "return l.a; }", ('side',)),
    ('the menu never from the selected system', "for(const from of [n, whS.last])", "for(const from of [whS.last])", ('side',)),
    ('the menu by where you are first', "for(const from of [n, whS.last])", "for(const from of [whS.last, n])", ('side',)),
    ('the menu never from where you are', "for(const from of [n, whS.last])", "for(const from of [n])", ('side',)),
    ('End up in turned round by a jump', "if(H.nl === l && H.n !== n) H.fin =", "if(false) H.fin =", ('side',)),
    ('the sign by where you are now', "n = !menu && H.nl === l ? H.n : whFocus();", "n = whFocus();", ('side',)),
    ('red all the time', "x.v = hi ? 'hm-v-risky' : 'hm-v-slow';", "x.v = 'hm-v-risky';", ('state',)),
    ('never red in a run', "hmShare(H.pl.P, H.step.m) > 0 : (menu", "false : (menu", ('state',)),
    ('a triangle at 0', "function whStrPicHtml(v){ return v ?", "function whStrPicHtml(v){ return true ?", ('state',)),
    ('nobody, as if known', "else if(!n) x.t = 'Nobody known would be stranded';", "else if(!n) x.t = 'Nobody would be stranded';", ('state',)),
    ('an offline map answered', "off = !!m && m.conn !== 'live', run", "off = false, run", ('state',)),
    ('logged-off pilots left out', "(m ? m.here : []).map(x =>", "(m ? m.here : []).filter(x => x.on !== false).map(x =>", ('state',)),
    ('on every tab of the panel', "(H.tab === 'run' || !HM_TABS.includes(H.tab))", "true", ('state',)),
    ('still there after the run', "!(H.pl && H.pl.done) ? hmLinkLive() : null, x", "true ? hmLinkLive() : null, x", ('state',)),
    ('your own left out', "for(const x of shMyPilots()){ const h", "for(const x of []){ const h", ('mine',)),
    ('the older place of the two', "h && (h.at || 0) > (x.at || 0) ? {...h, me: true}", "h ? {...h, me: true}", ('mine',)),
    ('a logged-off one named', "if(on === false) continue; if(!shTrack()", "if(!shTrack()", ('mine',)),
    ('not known, as online', "o[on ? 'on' : 'unk'].push(c)", "o.on.push(c)", ('mine',)),
    ('Track for all of them', "no.length === 1 ? String(no[0].id) : 'tab'", "String(no[0].id)", ('mine',)),
    ('no word while waiting for a place', "else if(!at.has(c.id)) o.wait.push(c);", "", ('mine',)),
    ('not redrawn by the map', "  if(whStrSync()) force = true;   // 140", "  // 140", ('live',)),
    ('rewritten every time', "if((e.strH || '') === h) continue;", "", ('live',)),
    ('something sent on a press', "  whStrSync(); const m = S.el.querySelector('.wh-smenu'); if(", "  shSend(shFront(), {}); whStrSync(); const m = S.el.querySelector('.wh-smenu'); if(", ('state',)),
    ('another member with no place named', "for(const c of chList()){ const on = shOnNow(c.id);", "for(const c of chList().concat(shFront() ? shFront().who : [])){ const on = shOnNow(c.id);", ('mine',)),
    ('one of yours not shared, sent', "e.ids.includes(id) && Array.isArray(m.you) && m.you.includes(id)", "true", ('mine',)),
    ('the answer kept too long', "P.map(p => [p.id, p.sys, p.on, p.name, p.ship, p.me])", "P.map(p => [p.id])", ('live',)),
    ('the focus lost', "if(b) b.focus({preventScroll: true}); }\n  }\n  return tab(was)", "}\n  }\n  return tab(was)", ('live',)),
    ('read out for a name', "e.strS === x?.t + x?.n ? 'off' : 'polite'", "'polite'", ('live',)),
    ('no count on the map', "whStrTab(c, C, font);   // 140", "// 140", ('map',)),
    ('left on the map after a press outside', "if(whStrSync()) whDraw(); return was; }", "return was; }", ('map',)),
    ('left on the map after the panel\'s own button', "  if(whStrSync()) whDraw();   // 140\n}", "}", ('map',)),
    ('smaller far out', "M.cam.s, f = 1.55;", "M.cam.s, f = 1.55 * Math.min(1, M.cam.s);", ('map',)),
    ('the step card under the pinned line', "(pin ? pin.offsetHeight + 8 : 120)", "120", ('fit',)),
    ('the list never scrolling', ".wh-strs .sh-pils{max-height:208px; overflow:auto;", ".wh-strs .sh-pils{", ('fit',)),
    ('the reminder shortened', ".wh-strt small span{flex:none;}", ".wh-strt small span{flex:0 1 auto; min-width:0; overflow:hidden; text-overflow:ellipsis;}", ('fit',)),
    ('the arrow keys past it', ".wh-strs button, button.wh-sc,", "button.wh-sc,", ('fit',)),
    ('small on a phone', "button.wh-str, .wh-strm button{min-height:44px;}", "", ('fit',)),
    ('the list back to its top', "if(L2) L2.scrollTop = y;", "", ('fit',)),
    ('a name as HTML', "return L.map(t => `<span>${escapeHtml(t)}</span>`).join(''); }", "return L.map(t => `<span>${t}</span>`).join(''); }", ('fit',)),
]
if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        out, errs = cases(b, HTML)
        for o in out: check(False, o)
        check(not out, 'who is stranded: the answer, your side, each state, your own characters, by itself, on the map (1440 and 390 px)')
        check(not errs, f'no page errors {errs[:3]}')
        for name, old, new, parts in ([] if '--quick' in sys.argv else MUTANTS):
            if PAGE.count(old) != 1: check(False, f'mutant "{name}": its line isn\'t in the page once'); continue
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f:
                f.write(PAGE.replace(old, new)); mp = f.name
            try:
                try: mo, me = cases(b, mp, parts)
                except Exception as e: mo, me = [f'the check stopped: {(str(e) or repr(e)).splitlines()[0]}'], []
                check(bool(mo) or bool(me), f'mutant "{name}" fails ({(mo or me or ["nothing"])[0][:110]})')
            finally: os.unlink(mp)
        b.close()
    print('FAILURES:', fails)
    sys.exit(1 if fails else 0)
