"""Set a destination through the chain, drawn routes that follow you, and holes at their end said everywhere (build queue 137; Project doc
roadmap/wh-route-send-plan.md; mockup Claude outputs/routes_from_wormhole_mockup.html). The owner: "if there are multiple, it would use the shortest
route.", "i'd like it to just update the route drawn based on your new location to show progress.", "we should always identify connections that are EOL
or likely gone."

    python3 -I tools/page_checks/wormhole_route_send_check.py [index.html]   -> 'FAILURES: N' (must be 0)     (WS_FAST=1 skips the mutants)

A made-up chain between CCP's own systems (the page's tables, chosen by map index); made-up characters; no network: the page's esiFetch is swapped for a
stand-in that writes down each waypoint request and answers 204 or what a case sets. In: k-space entry E - A - B - exit X, the target T 4 gates from X
and far from E; Y one gate from T. Checks, at 1440 px and, where it differs, 390 px (touch):
  way     from A: 2 holes, out at X, 4 gates; a second exit Y wins when it is shorter, and X again when it goes; "Shortest" off follows Routes' setting
  send    EVE's route: one request, T, clearing; Threat Vector's: a waypoint a jump from the exit in order, only the first clearing; the note on the
          Wormholes map, naming the exit; from k-space only the way to E is sent; the system menu, a Routes row's arrow and right-click, Intel's menu
  off     by wormhole only: both items off with the reason, no arrow on that row, nothing sent; Routes from here: no arrows (S11)
  to      Send to: another character, All online in the wormhole (EVE's route only), a logged-off one off; a tag half typed in the menu stays
  guard   no login, no permission, the switch off, logged off (then Retry), 401 and 403: Intel's notes, on the Wormholes map; nothing sent
  drawn   a drawn route one jump shorter after each jump, inside the chain too, gone on arrival with Wormholes in front, Hide all routes with it;
          the destination's tag counts down; ENTRANCE and EXIT with dots between them from k-space; an unchanged redraw searches nothing
  hover   in a wormhole Intel's hover names where its jumps count from and gives the real way (S12)
  old     a hole at its end of life or past its time: Routes' row and square, the Connections list, the line over the send items, the note, the dots and
          EXIT in amber; a fresh one: none of them (S10)
  phone   44 px, the menu inside the map, no sideways scroll
Mutants, each must fail; no page errors.
"""
import sys, os, json, tempfile
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails += 1

SEED = r"""() => { const T = whTable(), g = itGraphGet(), M = itMapTable();
  const bfs = (s) => { const d = new Int32Array(M.n).fill(-1), q = [s]; d[s] = 0; for(let h = 0; h < q.length; h++) for(const y of M.adj[q[h]]) if(d[y] < 0){ d[y] = d[q[h]] + 1; q.push(y); } return d; };
  const E = g.at.get(30000142), dE = bfs(E), X = [...dE].findIndex((d, i) => d >= 28 && M.adj[i].length >= 2), dX = bfs(X), T4 = [...dX].findIndex((d, i) => d === 4 && dE[i] >= 26 && M.adj[i].some(y => dX[y] === 5));
  const Y = M.adj[T4].find(y => dX[y] === 5), P = [...dE].findIndex((d, i) => d === 3);
  const J = (c, n) => T.ids.filter((id, i) => T.cls[i] === c && /^J\d{6}$/.test(T.names[i]))[n], A = J('3', 4), B = J('5', 4), C = J('2', 4), id = (i) => g.ids[i];
  const S = {E: id(E), X: id(X), T: id(T4), Y: id(Y), P: id(P), A, B, C};
  const N = new Map(Object.entries({E: 'Mk Entry', X: 'Mk Exit', T: 'Mk Target', Y: 'Mk Other', P: 'Mk Start'}).map(([k, v]) => [S[k], v])); const nm0 = itSysName; itSysName = (i) => N.get(i) || nm0(i);
  itMySys = () => whInJ() ? whEntry() : whS.last;   // your system on Intel's map, without a Local log
  whSpace = () => {};   // the tabs stay where the case puts them
  window.__t = Date.now() - 3600e3; window.go = (x) => { window.__t += 60e3; whSeen(x, window.__t, false); live(); itMapRefresh(); };
  window.SENT = []; window.ANS = 204;
  esiFetch = async (u, i, kind, auth) => { if(!String(u).includes('/ui/autopilot/waypoint')) throw new Error('made-up: no network'); const q = new URL(u).searchParams; SENT.push([Number(q.get('destination_id')), q.get('clear_other_waypoints') === 'true', auth.id]); return {status: ANS, ok: ANS < 300}; };
  window.login = () => { ssoClientId = () => 'madeUp'; sso.who = {id: 95000001, name: 'Mk Main'}; sso.scp = [SSO_WP, SSO_ON]; ssoOnShown = () => true; itRpSendSave(true); itRp.stop = ''; itRp.cstop.clear(); itRp.to = 0;
    ch.idx = [[95000001, 'Mk Main'], [95000002, 'Mk Alt'], [95000003, 'Mk Hauler']].map(([id, name]) => ({id, name, st: 'ok', scp: [SSO_WP, SSO_ON], chk: Date.now()})); live(); };
  window.live = () => { ch.live = new Map([[95000001, {on: true, sys: whS.last}], [95000002, {on: true, sys: whS.last}], [95000003, {on: false, sys: S.E}]]); };
  for(const x of [S.E, A, B, S.X, B, A, C, A]) go(x);
  login(); for(const l of whS.st.links) whLifeSet(l, 'lt2d', Date.now()); whSave(); whRtPin(S.T, true); whRtPin(C, true); window.S = S; return S; }"""
STROKES = """() => { const P = CanvasRenderingContext2D.prototype, s0 = P.stroke, L = []; P.stroke = function(){ const d = this.getLineDash(); if(d[0] === 0.1 || (d[0] > 0 && d[0] < 0.2)) L.push(String(this.strokeStyle)); return s0.apply(this, arguments); };
  try{ itMapDraw(); }finally{ P.stroke = s0; } return L; }"""
NOTE = "() => { const e = document.querySelector('.wh-box .it-rp-note:not([hidden])'); return e ? e.innerText.replace(/\\s+/g, ' ') : ''; }"
SEC = "() => { const e = document.querySelector('.ctx-menu .it-rp-sec, .wh-smenu:not([hidden]) .it-rp-sec, .it-rp-menu .it-rp-sec'); return e ? e.innerText.replace(/\\s+/g, ' ') : ''; }"
TAGS = "() => (itm.tags || []).map(t => [t.kind, t.t])"
FIT = """() => { const g = itGraphGet(), I = [S.E, S.X, S.T, S.P].map(x => g.at.get(x)), xs = I.map(i => itm.P[2 * i]), ys = I.map(i => itm.P[2 * i + 1]), v = itm.view, x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  v.k = Math.max(itm.kMin, 0.5 * Math.min(itm.W / Math.max(1e-6, x1 - x0), itm.H / Math.max(1e-6, y1 - y0))); v.tx = itm.W / 2 - (x0 + x1) / 2 * v.k; v.ty = itm.H / 2 - (y0 + y1) / 2 * v.k; itMapDraw(); }"""
ALL = ('way', 'send', 'off', 'to', 'guard', 'drawn', 'hover', 'old')

def start(b, html, w, errs):
    phone = w < 600
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 844 if phone else 900}, has_touch=phone, is_mobile=phone)
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + html); pg.wait_for_timeout(500)
    S = pg.evaluate(SEED); wh(pg)
    return ctx, pg, S

def wh(pg): pg.evaluate("() => { switchTab('wh'); whPnSet('rt'); whPaint(true); }"); pg.wait_for_timeout(200)
def intel(pg): pg.evaluate("() => { switchTab('intel'); itMapRefresh(true); }"); pg.wait_for_timeout(250); pg.evaluate(FIT)
def arrow(pg, x): pg.click(f'#whPnRt [data-wh-rt-send="{x}"]'); pg.wait_for_timeout(120)
def item(pg, m): pg.click(f'.ctx-menu [data-it-rp-go="{m}"], .wh-smenu:not([hidden]) [data-it-rp-go="{m}"], .it-rp-menu:not(.ctx-menu) [data-it-rp-go="{m}"]'); pg.wait_for_timeout(250)
def sent(pg): return pg.evaluate("() => { const a = SENT.slice(); SENT.length = 0; return a; }")

def cases(b, html, parts=ALL, phone=False):
    out, errs = [], []
    bad = lambda t: out.append(('390 px ' if phone else '') + t)
    ctx, pg, S = start(b, html, 390 if phone else 1440, errs); ev = pg.evaluate
    way = "() => { const W = whWay(S.T); return [W.hops.length, W.holes, W.start, W.end, W.legs.length, whWayTxt(S.T, W)]; }"
    if 'way' in parts:
        r = ev(way)
        if r[:5] != [6, 2, S['X'], S['T'], 4] or r[5] != '2 holes, out at Mk Exit, then 4 jumps by gate': bad(f'the way from the wormhole: {r}')
        ev("() => { whAddSys(S.Y, Date.now()); whAddLink(S.A, S.Y, Date.now()); }"); r = ev(way)
        if r[:5] != [2, 1, S['Y'], S['T'], 1]: bad(f'two exits: the shorter one is used: {r}')
        ev("() => { whS.st.links = whS.st.links.filter(l => l.b !== S.Y && l.a !== S.Y); delete whS.st.sys[S.Y]; }"); r = ev(way)
        if r[2] != S['X']: bad(f'the other exit gone: the first again: {r}')
        r = ev("() => { const R = whRtState(), a = whRtRows().out.find(x => x.kind === 'pin'), W = whWay(S.T); const same = JSON.stringify(a.hops.map(h => h.b)) === JSON.stringify(W.hops.map(h => h.b)); const s = itRpSet(), keep = s.pref, p0 = s.pen; s.pref = 'Safer'; s.pen = 100; const b = whRtRows().out.find(x => x.kind === 'pin'), V = whWay(S.T); const same2 = JSON.stringify(b.hops.map(h => h.b)) === JSON.stringify(V.hops.map(h => h.b)); s.pref = keep; s.pen = p0; return [same, same2, V !== W]; }")
        if r != [True, True, True]: bad(f'the way sent is the way Routes shows, whatever its setting: {r}')
    if 'send' in parts:
        arrow(pg, S['T']); t = ev(SEC)
        if 'out at Mk Exit, then 4 jumps by gate' not in t or '4 waypoints from Mk Exit' not in t: bad(f'the arrow\'s menu says the way: {t!r}')
        item(pg, 'eve'); r = sent(pg); n = ev(NOTE)
        if r != [[S['T'], True, 95000001]]: bad(f'EVE\'s route: the destination alone, clearing: {r}')
        if 'Destination set: Mk Target' not in n or 'Leave through Mk Exit, 2 holes away' not in n: bad(f'the note on the Wormholes map names the exit: {n!r}')
        if ev("() => document.querySelectorAll('.ctx-menu').length"): bad('the menu closes on a send')
        if not phone:
            pg.click('#whPnRt .wh-rt-row:has([data-wh-rt-send="%d"]) .wh-rt-sec' % S['T'], button='right'); pg.wait_for_timeout(120)
            if 'Mk Exit' not in ev(SEC): bad('a right-click on the row opens the same menu')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(60)
        arrow(pg, S['T']); item(pg, 'tv'); pg.wait_for_timeout(200); r = sent(pg); want = ev("() => whWay(S.T).legs")
        if [x[0] for x in r] != want or len(r) != 4 or r[-1][0] != S['T'] or [x[1] for x in r] != [True, False, False, False]: bad(f'Threat Vector\'s route: a waypoint a jump from the exit, in order, the first clearing: {r}, want {want}')
        if ev("() => itm.pinned.has(S.T)") is not True: bad('Threat Vector\'s route is drawn')
        if not phone:   # the system menu of a k-space system on the map, and Intel's menu while in a wormhole
            ev("() => { itm.pinned.clear(); itm.via.clear(); whMenuOpen(S.X, 60, 60); }"); t = ev(SEC)
            if 'By wormhole only (2 jumps): nothing for EVE to route.' not in t: bad(f'the exit itself, by wormhole only: {t!r}')
            ev("() => whMenuClose(false)"); intel(pg); ev("() => { const i = itGraphGet().at.get(S.T); itRpMenuOpen(i, 40, 40); }"); t = ev(SEC)
            if 'out at Mk Exit' not in t: bad(f'Intel\'s menu in a wormhole goes by the way out: {t!r}')
            r = []
            if t:
                item(pg, "eve"); r = sent(pg)
            if [x[0] for x in r] != [S['T']] or ev(NOTE) or not ev("() => !!itm.box.querySelector('.it-rp-note:not([hidden])')"): bad(f'sent from Intel: the note there, not on the Wormholes map: {r}')
            wh(pg)
        # from k-space through the chain: only the way to the entrance
        ev("() => { go(S.E); go(S.P); }"); wh(pg); arrow(pg, S['T']); t = ev(SEC)
        if '3 jumps by gate to Mk Entry, your way into the chain; 7 more jumps after it' not in t or 'to Mk Entry (EVE' not in t: bad(f'from k-space the menu names the entrance: {t!r}')
        item(pg, 'eve'); r = sent(pg)
        if [x[0] for x in r] != [S['E']]: bad(f'from k-space only the entrance is sent: {r}')
        arrow(pg, S['T']); item(pg, 'tv'); pg.wait_for_timeout(200); r = sent(pg)
        if len(r) != 3 or r[-1][0] != S['E'] or 'Send it again once you’re in' not in ev(NOTE): bad(f'from k-space, Threat Vector\'s route: the 3 jumps to the entrance: {r}, {ev(NOTE)!r}')
        if not phone:
            intel(pg); ev("() => { const i = itGraphGet().at.get(S.T); itRpMenuOpen(i, 40, 40); }")
            if ev(SEC) or ev("() => itRp.menu.innerText").count('wormhole'): bad('in k-space Intel\'s own menu stays as it was (S4)')
            ev("() => itRpMenuClose(false)")
        ev("() => { itm.pinned.clear(); itm.via.clear(); itRpNote(null); go(S.E); go(S.A); }"); wh(pg)
    if 'off' in parts:
        if ev("(c) => !!document.querySelector(`#whPnRt [data-wh-rt-send=\"${c}\"]`)", S['C']): bad('a row by wormhole only has no arrow')
        ev("() => whMenuOpen(S.C, 40, 40)"); r = ev("() => [...document.querySelectorAll('.wh-smenu [data-it-rp-go]')].map(b => b.disabled)")
        if r != [True, True] or 'By wormhole only (1 jump)' not in ev(SEC): bad(f'by wormhole only: both off, with the reason: {r} {ev(SEC)!r}')
        ev("async () => { await itRpGo('eve', -1, S.C); whMenuClose(false); }")
        if sent(pg): bad('by wormhole only: something was sent')
        n0 = ev("() => document.querySelectorAll('#whPnRt [data-wh-rt-send]').length"); ev("() => { whRtState().from = S.B; whS.pn = {}; whPanels(); }"); n1 = ev("() => document.querySelectorAll('#whPnRt [data-wh-rt-send]').length")
        pg.click('#whPnRt [data-wh-rt-me]'); pg.wait_for_timeout(80); n2 = ev("() => document.querySelectorAll('#whPnRt [data-wh-rt-send]').length")
        if not n0 or n1 or n2 != n0: bad(f'Routes from here: no arrows until From where you are (S11): {[n0, n1, n2]}')
        # a map in front that doesn't hold the wormhole you're in (a shared one): said so, nothing sent, the kept routes stay kept
        r = ev("async () => { const st = whS.st; itm.pinned.add(S.T); itm.via.add(S.T); whS.st = {...st, sys: {}, links: []}; itMapRefresh(true); await itRpGo('eve', -1, S.T); const o = [whWayTxt(S.T, whWay(S.T)), SENT.length, itm.pinned.has(S.T)]; whS.st = st; itMapRefresh(true); o.push(whWay(S.T).legs.length); itm.pinned.clear(); itm.via.clear(); return o; }")
        if 'isn’t on the wormhole map you have open.' not in r[0] or r[1:] != [0, True, 4]: bad(f'a map in front without your wormhole: {r}')
    if 'to' in parts:
        ev("() => whMenuOpen(S.X, 40, 40)"); pg.fill('.wh-smenu [data-wh-mtag]', 'half'); pg.evaluate("() => { whAddSys(S.T, Date.now()); }"); ev("() => { whMenuClose(false); whMenuOpen(S.T, 40, 40); }"); pg.fill('.wh-smenu [data-wh-mtag]', 'half')
        pg.click('.wh-smenu [data-it-rp-to="open"]'); pg.wait_for_timeout(80)
        r = ev("() => [[...document.querySelectorAll('.wh-smenu [data-it-rp-to]')].map(b => [b.dataset.itRpTo, b.disabled, b.innerText.replace(/\\s+/g, ' ')]), document.querySelector('.wh-smenu [data-wh-mtag]').value, whName(S.A)]")
        if r[1] != 'half': bad('Send to keeps the tag half typed')
        d = {x[0]: x for x in r[0]}
        if not d.get('95000003', [0, False])[1] or f'All online in {r[2]} (2)' not in d.get('all', ['', '', ''])[2]: bad(f'Send to: a logged-off one off, All online in the wormhole: {r}')
        pg.click('.wh-smenu [data-it-rp-to="95000002"]'); pg.wait_for_timeout(80); item(pg, 'eve'); r = sent(pg)
        if r != [[S['T'], True, 95000002]]: bad(f'Send to another character: with its own login: {r}')
        ev("() => { itRp.to = 'all'; whMenuOpen(S.T, 40, 40); }")
        if ev("() => document.querySelector('.wh-smenu [data-it-rp-go=\"tv\"]').disabled") is not True: bad('All online: EVE\'s route only')
        item(pg, 'eve'); r = sent(pg)
        if sorted(x[2] for x in r) != [95000001, 95000002] or 'Destination set for 2 characters' not in ev(NOTE): bad(f'All online in the wormhole: both: {r}, {ev(NOTE)!r}')
        ev("() => { itRp.to = 0; delete whS.st.sys[S.T]; whPaint(true); }")
    if 'guard' in parts:
        def tryit(setup, words, n=0):
            ev(setup); ev("async () => { await itRpGo('eve', -1, S.T); }"); r = sent(pg); t = ev(NOTE)
            if len(r) != n or words not in t: bad(f'{words!r}: {len(r)} sent, the note {t!r}')
        tryit("() => { login(); sso.who = null; }", 'needs your EVE login'); tryit("() => { login(); sso.scp = []; }", 'Waypoints permission'); tryit("() => { login(); itRpSendSave(false); }", 'Set my destination in EVE is off')
        pg.click('.wh-box [data-it-rp-on]'); pg.wait_for_timeout(80)
        if not ev("itRpSendOn()"): bad('Turn it on works on the Wormholes map')
        tryit("() => { login(); ssoOnShown = () => false; }", 'logged off in EVE'); pg.click('.wh-box [data-it-rp-force]'); pg.wait_for_timeout(200); r = sent(pg)
        if [x[0] for x in r] != [S['T']]: bad(f'Retry sends the same system: {r}')
        tryit("() => { login(); ANS = 500; }", 'ROUTE-01', 1); tryit("() => { login(); ANS = 401; }", 'SSO-08', 1); tryit("() => { ANS = 204; }", 'SSO-08'); tryit("() => { login(); ANS = 403; }", 'SSO-07', 1)
        if ev("itRpSendOn()"): bad('403 turns the switch off')
        pg.click('.wh-box [data-it-rp-nx]'); pg.wait_for_timeout(60)
        if ev(NOTE): bad('the note\'s × closes it')
        ev("() => { login(); ANS = 204; }")
    if 'drawn' in parts:
        ev("() => { go(S.E); go(S.P); itm.pinned.clear(); itm.via.clear(); }"); wh(pg); ev("async () => { await itRpGo('tv', -1, S.T); itRpNote(null); }"); sent(pg); intel(pg)
        t = ev(TAGS); L = ev(STROKES); hole = ev("() => { const c = document.createElement('canvas').getContext('2d'); c.strokeStyle = itMapCol('--it-wh'); return String(c.strokeStyle); }")
        if ['dest', 'Mk Target · 10 jumps'] not in t or ['ENTRANCE', 'ENTRANCE'] not in t or ['EXIT', 'EXIT'] not in t: bad(f'from k-space: ENTRANCE, EXIT and the destination\'s count: {t}')
        if L != [hole]: bad(f'dots across the chain, once, in the wormhole colour: {L}, want {hole}')
        r = ev("() => { const T = itMapTable(), at = itGraphGet().at, R = itMapRoute(at.get(S.T)); return [R.length, R.every(([a, b]) => T.adj[a].includes(b))]; }")
        if r != [7, True]: bad(f'both parts drawn, gates only: {r}')
        r = ev("() => { const f0 = itRpSearch; let n = 0; itRpSearch = (...a) => { n++; return f0(...a); }; itMapRefresh(true); itMapDraw(); itMapRefresh(true); itRpSearch = f0; return n; }")
        if r: bad(f'an unchanged redraw searches nothing: {r} searches')
        # standing at the entrance in k-space: the hole you take next is still dotted, ENTRANCE under your pin
        ev("() => { go(S.E); }"); t = ev(TAGS); L = ev(STROKES)
        if L != [hole] or ['ENTRANCE', 'ENTRANCE'] not in t or ['EXIT', 'EXIT'] not in t: bad(f'at the entrance: still the dots, ENTRANCE and EXIT: {L} {t}')
        ev("() => { itm.pinned.clear(); itm.via.clear(); itm.pinned.add(S.X); itm.via.add(S.X); itMapRefresh(true); }"); L = ev(STROKES)
        if L != [hole]: bad(f'at the entrance, the exit itself the destination: dots: {L}')
        ev("() => { itm.pinned.clear(); itm.via.clear(); itm.pinned.add(S.T); itm.via.add(S.T); go(S.P); }")
        # the tag names the destination: its name isn't written a second time (zoomed in to the names)
        n = ev("""() => { const v = {...itm.view}, i = itGraphGet().at.get(S.T), T = itMapTable(); itm.view.k = itm.kMax; itm.view.tx = itm.W / 2 - itm.P[2 * i] * itm.kMax; itm.view.ty = itm.H / 2 - itm.P[2 * i + 1] * itm.kMax;
          const P = CanvasRenderingContext2D.prototype, f0 = P.fillText, A = []; P.fillText = function(t){ A.push(String(t)); return f0.apply(this, arguments); }; try{ itMapDraw(); }finally{ P.fillText = f0; } Object.assign(itm.view, v); itMapDraw(); return [A.filter(t => t.startsWith('Mk Target ·')).length, A.filter(t => t === 'Mk Target').length]; }""")
        if n != [1, 0]: bad(f'the destination named once, by its tag: {n}')
        # a wormhole as the target: drawn to the entrance only
        ev("async () => { itm.pinned.clear(); itm.via.clear(); switchTab('wh'); await itRpGo('tv', -1, S.C); itRpNote(null); switchTab('intel'); }"); r = sent(pg)
        if [x[0] for x in r][-1:] != [S['E']] or ev("() => [...itm.pinned]") != [S['E']] or ev(STROKES): bad(f'a wormhole as the target: only the way to the entrance, no dots: {r}, {ev("() => [...itm.pinned].map(itSysName)")}')
        ev("() => { itm.pinned.clear(); itm.via.clear(); itm.pinned.add(S.T); itm.via.add(S.T); itMapRefresh(true); }")
        got = []
        for k in range(12):
            step = ev("() => { const W = whWay(S.T); if(W.here || !W.hops.length) return null; const last = W.hops.length === 1; if(last) switchTab('wh'); go(W.hops[0].b); const t = (itm.tags || []).find(x => x.kind === 'dest'); return [itm.pinned.has(S.T), last ? 0 : Number((t || {t: '· -1'}).t.split('· ')[1].split(' ')[0]), document.querySelector('.it-map-clr').hidden, whInJ()]; }")
            if step is None: break
            got.append(step)
        if [x[1] for x in got] != list(range(9, -1, -1)) or not all(x[0] and not x[2] for x in got[:-1]): bad(f'one jump shorter after each jump, inside the chain too: {got}')
        if not got or got[-1][0] or not got[-1][2]: bad(f'gone on arrival with Wormholes in front, Hide all routes with it: {got[-1:]}')
        # a route kept on Intel's map in k-space goes on after a move too, and Hide all routes clears every one
        intel(pg); r = ev("() => { const id = S.P; itMapPin(id); const a = itMapRoute(itGraphGet().at.get(id)).length; const p = itMapRoute(itGraphGet().at.get(id)); go(itGraphGet().ids[p[p.length - 1][0]]); const b = itMapRoute(itGraphGet().at.get(id)).length; const kept = itm.pinned.has(id); itm.pinned.add(S.T); itm.via.add(S.T); document.querySelector('.it-map-clr').click(); return [a - b, kept, itm.pinned.size, itm.via.size, document.querySelector('.it-map-clr').hidden]; }")
        if r != [1, True, 0, 0, True]: bad(f'an Intel route follows a gate jump; Hide all routes: {r}')
        ev("() => { whS.lastT = 0; whS.last = S.A; live(); itMapRefresh(true); }"); wh(pg)
    if 'hover' in parts:
        intel(pg); ev("() => itMapTip(itGraphGet().at.get(S.T), 50, 50)"); t = ev("() => itm.tip.innerText.replace(/\\s+/g, ' ')")
        n = ev("() => itm.D[itGraphGet().at.get(S.T)]")
        if f'{n} jumps from Mk Entry' not in t or 'from you: 2 holes, out at Mk Exit, then 4 jumps by gate' not in t or 'press to keep this route' not in t: bad(f'the hover in a wormhole: {t!r}')
        ev("() => itMapTip(itGraphGet().at.get(S.E), 50, 50)"); t = ev("() => itm.tip.innerText.replace(/\\s+/g, ' ')")
        if 'your way into the wormhole' not in t or 'you are here' in t: bad(f'the hover over the way in: {t!r}')
        ev("() => itMapTip(itGraphGet().at.get(S.X), 50, 50)"); t = ev("() => itm.tip.innerText.replace(/\\s+/g, ' ')")
        if 'right-click: send' in t or 'By wormhole only' not in t and 'by wormhole only' not in t: bad(f'the hover offers no send by wormhole only: {t!r}')
        ev("() => itMapTip(-1)"); wh(pg)
    if 'old' in parts:
        look = "() => { whPnSet('rt'); const row = document.querySelector(`#whPnRt [data-wh-rt-send=\"${S.T}\"]`).closest('.wh-rt-row'), o = row.querySelector('.wh-rt-old'), q = [...row.querySelectorAll('.wh-rt-q')].map(e => e.classList.contains('fl')); const W = whWay(S.T), h = W.hops[1]; const r = [o ? o.textContent : '', o ? o.title : '', q.slice(0, 3), whRtTip(h).split(' · ')[1]]; whS.sel = S.B; whPnSet('sum'); const c = [...document.querySelectorAll('#whPnSum .wh-lt.cn .wh-llf')].map(e => e.textContent).filter(Boolean); whPnSet('rt'); return [...r, c]; }"
        set_ = "([life, ago]) => { const l = whLinkOf(S.B, S.X); whLifeSet(l, life, Date.now() - ago * 3600e3); whSave(); whS.drawKey = ''; whPaint(true); }"
        nm = ev("() => `${whName(S.B)} → Mk Exit`")
        r = ev("() => { const f = (life, h) => { const l = {...whLinkOf(S.A, S.B)}; whLifeSet(l, life, Date.now() - h * 3600e3); return whLfRank(l); }; return [f('lt1h', 5), f('lt1h', 0), f('eol', 0), f('lt2d', 0)]; }")
        if r != sorted(set(r)): bad(f'Connections by Life: probably gone, under an hour, EOL, fresh: {r}')
        ev(set_, ['lt2d', 0]); r = ev(look)
        if r[0] or r[2] != [False, False, False] or r[4]: bad(f'a fresh hole: no mark: {r}')
        for life, ago, short, words in (('eol', 0, 'EOL', 'EOL'), ('lt12h', 9, 'EOL', 'EOL'), ('lt1h', 5, 'Gone?', 'probably gone')):
            ev(set_, [life, ago]); r = ev(look)
            if r[0] != short or r[1] != f'⚠ {nm} is {words}' or r[2] != [False, True, False] or r[3] != words or r[4] != [short]: bad(f'{life} set {ago} h ago, in Routes and the Connections list: {r}')
        arrow(pg, S['T']); t = ev(SEC)
        if f'{nm} is probably gone' not in t: bad(f'the line over the send items: {t!r}')
        item(pg, 'tv'); pg.wait_for_timeout(250); n = ev("() => { const e = document.querySelector('.wh-box .it-rp-note'); return [e.classList.contains('warn'), e.innerText]; }"); sent(pg)
        if not n[0] or f'{nm} is probably gone' not in n[1]: bad(f'the note after a send: {n}')
        intel(pg); r = ev("() => { const a = itMapCol('--amber'); return (itm.tags || []).map(t => [t.kind, t.col === a]); }")
        if ['EXIT', True] not in r or ['dest', False] not in r: bad(f'EXIT amber in the wormhole: {r}')
        ev("() => { go(S.E); go(S.P); itMapRefresh(true); }"); ev(FIT); L = ev(STROKES); amber = ev("() => { const c = document.createElement('canvas').getContext('2d'); c.strokeStyle = itMapCol('--amber'); return String(c.strokeStyle); }")
        if L != [amber]: bad(f'the dots amber over a hole that is gone: {L}, want {amber}')
        ev("() => { itm.pinned.clear(); itm.via.clear(); itRpNote(null); }")
    if phone:
        wh(pg); r = ev("() => { const b = document.querySelector('#whPnRt [data-wh-rt-send]').getBoundingClientRect(); return [b.width, b.height, document.documentElement.scrollWidth <= innerWidth]; }")
        if r[0] < 44 or r[1] < 44 or not r[2]: bad(f'the arrow 44 px, no sideways scroll: {r}')
        ev("() => { whPnSet(''); whMenuOpen(S.X, 40, 40); }"); pg.click('.wh-smenu [data-it-rp-to="open"]'); pg.wait_for_timeout(100)
        r = ev("() => { const m = document.querySelector('.wh-smenu').getBoundingClientRect(), x = document.querySelector('.wh-box').getBoundingClientRect(); return [m.left >= x.left && m.right <= x.right + 1 && m.top >= x.top && m.bottom <= x.bottom + 1, [...document.querySelectorAll('.wh-smenu .it-rp-sec button')].every(b => b.getBoundingClientRect().height >= 43.5), document.documentElement.scrollWidth <= innerWidth]; }")
        if r != [True, True, True]: bad(f'the system menu with To open: inside the map, 44 px, no sideways scroll: {r}')
    ctx.close()
    return out, errs

MUTANTS = [
    ('EVE sent the whole destination from k-space', "gid = W ? W.end : g.ids[i];", "gid = W ? id : g.ids[i];", ('send',)),
    ('the waypoints start where you are', "legs: send ? send.ids.slice(1) : [],", "legs: send ? send.ids : [],", ('send',)),
    ('the note always on Intel\'s map', "itRp.at = whTabNow() === 'wh' ? 'wh' : 'it';", "itRp.at = 'it';", ('send',)),
    ('Intel\'s menu from the way in', "function itRpTopHtml(inJ, gid, inTip){ return inJ ?", "function itRpTopHtml(inJ, gid, inTip){ return false ?", ('send',)),
    ('Intel\'s own menu through the chain in k-space', "function itRpTopHtml(inJ, gid, inTip){ return inJ ?", "function itRpTopHtml(inJ, gid, inTip){ return true ?", ('send',)),
    ('a send with nothing for EVE', "  if(W ? !W.legs.length : i < 0", "  if(W ? false : i < 0", ('off',)),
    ('an arrow on every row', "|| !r.hops.some(h => h.kind !== 'hole') ? '' : `<button", "? '' : `<button", ('off',)),
    ('arrows while Routes counts from elsewhere', "r.here || whRtFrom() !== whS.last ||", "r.here ||", ('off',)),
    ('All online looks at the way in', "function itRpAllHere(h = itRpHereSys()){ return", "function itRpAllHere(h){ h = itRpHereSys(); return", ('to',)),
    ('Send to wipes the tag', "  const sec = b.closest('[data-it-rp-sec]');\n", "  const sec = b.closest('[data-it-rp-sec]'); if(sec && sec.closest('.wh-smenu')) sec.closest('.wh-smenu').innerHTML = whMenuHtml(whS.menu);\n", ('to',)),
    ('Retry forgets the system', "Number(fb.dataset.itRpI), Number(fb.dataset.itRpId || 0));", "Number(fb.dataset.itRpI), 0);", ('guard',)),
    ('the note\'s buttons dead on Wormholes', "    if(itRpClick(ev)) return;   // 137", "    // 137", ('guard',)),
    ('a move clears the drawn routes', "if(moved && !noYou && !itInJ()) itMapDrop(g.ids[home]); }", "if(moved) itm.pinned.clear(); }", ('drawn',)),
    ('arrival seen only on Intel', "  itMapDrop(id);   // 137 (S7): there", "  // 137 (S7): there", ('drawn',)),
    ('the way to the entrance only drawn', "itm.via.add(t); if(", "if(", ('drawn',)),
    ('a search a route', "const was = R.finds.get(from); if(was && was.key === key) return was;", "", ('drawn',)),
    ('no dots', "c.stroke(); itMapHoles(c, i, F, X, Y);", "c.stroke();", ('drawn',)),
    ('holes left out of the count', "n = W ? W.hops.length : itMapRoute(i).length;", "n = itMapRoute(i, F).length;", ('drawn',)),
    ('the hover not naming its start', "`${whNum(d, 'jump')} from ${from}`", "whNum(d, 'jump')", ('hover',)),
    ('no real way in the hover', "h += itMapWayTipHtml(ids[i], way);", "", ('hover',)),
    ('past its time not marked', "return L.over || L.stale ? 'gone' :", "return L.stale ? 'gone' :", ('old',)),
    ('only a stored EOL marked', "L.hrs !== null && L.hrs <= WH_LIFE_H.eol ? 'eol' : '';", "l.life === 'eol' ? 'eol' : '';", ('old',)),
    ('no warning over the items', "${itRpOldHtml(old)}<div class=\"it-rp-btns", "<div class=\"it-rp-btns", ('old',)),
    ('no warning in the note', "const old = W ? whOldTxt(W.hops) : '',", "const old = '',", ('old',)),
    ('a right-click on a row does nothing', "ev.preventDefault(); whRtSendMenu(b, ev.clientX, ev.clientY);", "ev.preventDefault();", ('send',)),
    ('a stale search kept', "if(was && was.key === key) return was;", "if(was) return was;", ('way',)),
    ('no dots from the entrance', "W.parts[k].holes.length && !itInJ() ? whS.last : 0;", "0;", ('drawn',)),
    ('the destination named twice', "if(t.kind === 'dest') dst.add(t.i);", "", ('drawn',)),
    ('Hide all routes keeps the ways through the chain', "itm.pinned.clear(); itm.via.clear(); itMapClrPaint();", "itm.pinned.clear(); itMapClrPaint();", ('drawn',)),
    ('the hover offers a send that is off', "else if(!itRpTouch() && W.legs.length) h +=", "else if(!itRpTouch()) h +=", ('hover',)),
    ('Connections by the stored life only', "return m === 'gone' ? -1 : m === 'eol' ? Math.min(n, 1) : n; }", "return n; }", ('old',)),
    ('the arrow small on a phone', ".wh-rt-l1 button.sh-ico{width:44px; height:44px;}", "", (), True),
    ('dots never amber', "c.strokeStyle = whOldHoles(p.holes).length ?", "c.strokeStyle = false ?", ('old',)),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        for phone in (False, True):
            out, errs = cases(b, HTML, ALL, phone)
            for o in out: check(False, o)
            check(not out, f'{"390 px" if phone else "1440 px"}: the way, sending, off, Send to, the notes, drawn routes, the hover, holes at their end')
            check(not errs, f'no page errors {errs[:3]}')
        for name, old, new, parts, *ph in ([] if os.environ.get('WS_FAST') else MUTANTS):
            if PAGE.count(old) != 1: check(False, f'mutant "{name}": its line isn\'t in the page once'); continue
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f:
                f.write(PAGE.replace(old, new)); mp = f.name
            try:
                mo, me = cases(b, mp, parts, bool(ph))
                check(bool(mo), f'mutant "{name}" fails ({(mo or me or ["nothing"])[0][:110]})')
            except Exception as e: check(False, f'mutant "{name}": the check itself stopped: {str(e).splitlines()[0][:120]}')
            finally: os.unlink(mp)
        b.close()
    print('FAILURES:', fails)
    sys.exit(1 if fails else 0)
