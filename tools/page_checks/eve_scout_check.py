"""EVE-Scout's public Thera and Turnur holes on both maps (build queue 138; roadmap/eve-scout-plan.md, mockup Claude outputs/eve_scout_mockup.html).
The owner: "it would be great to be able to integrate their info into the map for navigation.", "whatever map the user has in front, track their jumps
there ... as long as it's not the read-only eve-scout map."

    python3 -I tools/page_checks/eve_scout_check.py [index.html]   -> 'FAILURES: N' (must be 0)     (--fast skips the mutants)

A stand-in answers for EVE-Scout (never the live service) with 27 made-up holes between CCP's own systems; no other network. The page's clock is moved by
hand. Shared maps: a made-up one in memory (its connection is shared_map_check's). Cases, 1440 px and, where it differs, 390 px (touch):
  ask     none with the switch off and the map shut; one per trigger; ten jumps in 5 minutes ask nothing, the next after it once; a failed ask waits too;
          two tabs ask once; no cookies, referrer or added header
  answer  good, empty, one bad entry, an unknown size, a new hub, not a list, most entries bad, no answer; a scout's name nowhere; markup in a field nowhere
  route   off, on, each ship, under 1 h, under 4 h flagged, yours wins, both maps one route, your chain joined through Thera, stranded and Home without them
  map     27 holes; a drag, Delete, a paste, + Add, Mass, Share and empty space change nothing; the menu; Add to your map; the ways in and out; a reload
  record  your jumps with it in front: your own map; a shared one, live, a Viewer's, offline, deleted; the shared map's updates arrive meanwhile
  turnur  a gate neighbour no, another system yes with Undo, docked no, Intel started again elsewhere no, a late reading no, a tracked alt, other k-space
          pairs only when listed, details only where yours are empty
  same    the jump counts alerts, Near You and the map go by, the same with the switch on and off (Intel itself isn't run here)
Mutants, each must fail; no page errors; 390 px: no sideways scroll, 44 px.
"""
import sys, os, json, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
SRC = open(HTML, encoding='utf-8').read()
URL, API = 'http://localhost:8000/', 'https://api.eve-scout.com/v2/public/signatures'
ALL = ('ask', 'answer', 'route', 'map', 'record', 'turnur', 'same', 'badge')
THERA, TURNUR, JITA = 31000005, 30002086, 30000142

# the made-up list, built from the page's own tables: near: 2 gates from Jita, far: 28 or more, tgt: 3 gates past far
PICK = r"""() => { const T = whTable(), g = itGraphGet(), M = itMapTable(), bfs = (s) => { const d = new Int32Array(M.n).fill(-1), q = [s]; d[s] = 0; for(let h = 0; h < q.length; h++) for(const y of M.adj[q[h]]) if(d[y] < 0){ d[y] = d[q[h]] + 1; q.push(y); } return d; };
  const dJ = bfs(g.at.get(30000142)), near = [...dJ].findIndex(d => d === 2), far = [...dJ].findIndex(d => d >= 28), dF = bfs(far), tgt = [...dF].findIndex((d, i) => d === 3 && dJ[i] >= 28), tn = g.at.get(30002086);
  const J = T.ids.filter((id, i) => /^J\d{6}$/.test(T.names[i])).slice(40, 60), K = [...dJ].map((d, i) => i).filter(i => dJ[i] > 8 && dJ[i] < 24 && i !== tn && !M.adj[tn].includes(i) && ![near, far, tgt].includes(i)).filter((x, i) => i % 97 === 0).slice(0, 16);
  return {near: g.ids[near], far: g.ids[far], tgt: g.ids[tgt], J, K: K.map(i => g.ids[i]), gate: g.ids[M.adj[tn][0]], home: 30000142}; }"""
def hole(i, hub, far, sz='xlarge', h=11.5, ty='V898', out=True):
    a = chr(65 + i % 26); t = time.time() + h * 3600
    return {'id': str(70000 + i), 'created_at': '2026-12-31T00:00:00Z', 'created_by_id': 1, 'created_by_name': 'Mk Scout Person', 'updated_by_name': 'Mk Scout Person', 'signature_type': 'wormhole', 'out_system_id': hub, 'out_system_name': 'x', 'out_signature': f'H{a}Q-{100 + i}',
            'in_system_id': far, 'in_system_name': '<img src=x onerror=1>', 'in_signature': f'F{a}Z-{200 + i}', 'wh_type': ty, 'wh_exits_outward': out, 'max_ship_size': sz, 'expires_at': time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(t)), 'remaining_hours': 99}
def full(S):
    L = [hole(0, THERA, S['near']), hole(1, THERA, S['far'])]
    L += [hole(2 + k, THERA, x, 'large' if k % 2 else 'medium') for k, x in enumerate(S['J'][:7])] + [hole(9 + k, THERA, x, 'large') for k, x in enumerate(S['K'][:5])]
    L += [hole(14 + k, TURNUR, x, 'large' if k % 3 else 'xlarge') for k, x in enumerate(S['J'][7:14])] + [hole(21 + k, TURNUR, x, 'large') for k, x in enumerate(S['K'][5:11])]
    return L

class Rig:
    def __init__(self, b, html, w=1440):
        self.errs, self.asks, self.ans, self.html = [], [], [], html; self.ph = w < 600; self.status = 200; self.raw = None
        self.ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 844 if self.ph else 1000}, has_touch=self.ph, is_mobile=self.ph)
        self.ctx.route('**/*', self.serve); self.pg = self.open()
    def serve(self, r):
        u = r.request.url
        if u.split('#')[0].rstrip('/') + '/' == URL: r.fulfill(body=self.html, content_type='text/html; charset=utf-8')
        elif u.startswith('https://api.eve-scout.com/'):
            self.asks.append((u, r.request.headers))
            if self.status == 0: r.abort()
            else: r.fulfill(status=self.status, body=self.raw if self.raw is not None else json.dumps(self.ans), content_type='application/json', headers={'access-control-allow-origin': '*'})
        else: r.abort()
    def open(self, hash_=''):
        pg = self.ctx.new_page(); pg.on('pageerror', lambda e: self.errs.append(str(e))); pg.goto(URL + hash_); pg.wait_for_timeout(500)
        self.S = pg.evaluate(PICK); pg.evaluate(SEED); return pg
    def ev(self, js, a=None): return self.pg.evaluate(js, a)
    def close(self): self.ctx.close()

SEED = """() => { whSpace = () => {}; const NM = {30002086: "Turnur", 30000142: "Jita"}; itSysName = (i) => NM[i] || "Mk-" + i;
  itMySys = () => whInJ() ? null : whS.last; window.D0 = Date.now; window.OFF = window.OFF || 0; Date.now = () => D0() + OFF; window.__t = D0() - 3600e3;
  window.go = (x, o = {}) => { window.__t += 20e3; const f = o.from === undefined ? whS.last : o.from; whSeen(x, window.__t, !!o.docked, 9001, o.cut ? window.__t - 9e3 : 0, f); itMapRefresh(); };
  window.LK = (S = evsChain().st) => S.links.map(l => whLinkKey(l.a, l.b)).sort(); window.own = () => (JSON.parse(localStorage.getItem('tvWhChain') || '{"links":[]}').links).map(l => whLinkKey(l.a, l.b)).sort(); }"""
def key(a, b): return f'{min(a, b)}-{max(a, b)}'
MSG = "() => document.querySelector('.wh-msg').textContent"
LINE = "() => { const e = document.querySelector('.sh-miss'); return e ? e.innerText.replace(/\\s+/g, ' ') : ''; }"
RT = "(id) => { const W = whWay(id); return W.hops ? {n: W.hops.length, es: W.hops.filter(h => h.l && h.l.es).length, txt: evsVia(W.hops), old: whOldTxt(W.hops)} : null; }"

def cases(b, html, parts, w=1440):
    out = []; tag = f'{w} px: '; n0 = [0]
    def ck(ok, t):
        n0[0] += 1
        if not ok: out.append(tag + t)
    for p in parts:
        R = Rig(b, html, w); S = R.S; R.ans = full(S); ev, pg = R.ev, R.pg
        wait = lambda ms=150: pg.wait_for_timeout(ms)
        wh = lambda: (ev("() => { switchTab('wh'); whPaint(true); }"), wait())
        on = lambda: (ev("() => { evs.on = true; evsSetKeep(); evsGot(); evsWant(); }"), wait(250))
        esmap = lambda: (wh(), ev("() => evsOpen()"), wait(300))
        try: globals()['c_' + p](R, S, ev, pg, ck, wait, wh, on, esmap)
        except Exception as ex: ck(False, f'{p}: stopped: {str(ex).splitlines()[0][:220]}')
        ck(not R.errs, f'{p}: page errors {R.errs[:2]}'); R.close()
    return out, n0[0]

def c_ask(R, S, ev, pg, ck, wait, wh, on, esmap):
    A = R.asks; wh(); ev("() => go(30000142)"); wait(50); ev("(j) => { whS.st.sys[30000142] = {cls: null, statics: '', who: '', notes: '', t: 1, u: 1, src: 'you'}; whSave(); whPnSet('rt'); itMapPin(j); whMenuOpen(30000142, 9, 9); whMenuClose(false); }", S['far']); wait(300)
    ck(len(A) == 0, f'switch off, map shut: nothing is asked ({len(A)})')
    pg.click('#whPnRt [data-evs="on"]'); wait(300); ck(len(A) == 1, f'the switch turned on asks once ({len(A)})')
    h = A[0][1] if A else {}; ck(A and A[0][0] == API and 'cookie' not in h and 'referer' not in h and 'authorization' not in h, f'the plain address, no cookies or referrer ({A[:1]})')
    ck(json.loads(ev("localStorage.getItem('tvScoutUse')")) == {'v': 1, 'on': True, 'ship': 2, 'front': False}, 'the switch, Battleship and the map in front are kept')
    if not R.ph: ck(ev("() => document.activeElement.matches('#whPnRt [data-evs=\"on\"]')"), 'the focus stays on the switch')
    ck(ev("(j) => itm.pinned.has(j) && whWay(j).hops.some(h => h.l && h.l.es)", S['far']), 'a shown route uses one of the holes')
    for k in range(10): ev("(k) => go(k)", [S['near'], 30000142][k % 2])
    ev("() => { whPnSet(''); whPnSet('rt'); evsOpen(); evsLeave(); }"); wait(300); ck(len(A) == 1, f'ten jumps and every other trigger inside 5 minutes: still one ({len(A)})')
    ev("() => { OFF += 301e3; whPaint(true); itMapRefresh(true); }"); wait(2300); ck(len(A) == 1, f'time alone asks nothing ({len(A)})')
    ev("(k) => go(k)", S['near']); wait(300); ck(len(A) == 2, f'a jump after 5 minutes, a shown route using them: one ({len(A)})')
    R.status = 0; ev("() => { OFF += 301e3; whPnSet('rt'); }"); wait(300); n = len(A); ev("(k) => { go(k); whPnSet('rt'); evsOpen(); }", 30000142); wait(300)
    ck(n == 3 and len(A) == 3, f'a failed ask waits its 5 minutes too ({n}, {len(A)})')
    ck(ev("() => evsLive().length") == 27 and 'WH-09' in ev("() => evsTrouble()"), 'no answer: said (WH-09), the copy stays')
    pill = ev("() => { const e = document.querySelector('.evs-pill'); return [e.className, e.innerText]; }"); ck('off' in pill[0], f'the pill turns amber ({pill})')
    ev("() => evsLeave()"); R.status = 200; two = R.ctx.new_page(); two.add_init_script("{ const d = Date.now; Date.now = () => d() + 602e3; }"); two.goto(URL); two.wait_for_timeout(500); ck(two.evaluate("() => evs.on && evsLive().length") == 27, 'another tab takes the copy and the switch from this browser')
    ev("() => { OFF += 301e3; }"); two.evaluate("() => { const d = Date.now; Date.now = () => d() + 302e3; }"); n = len(A)
    ev("() => { setTimeout(() => evsAsk(), 0); }"); two.evaluate("() => { evsAsk(); }"); wait(500); two.evaluate("() => { evsAsk(); }"); wait(200); ck(len(A) == n + 1, f'two tabs, one ask ({len(A) - n})')
    st = "() => [evs.err, evsLive().length]"; two.evaluate("() => { const d = Date.now; Date.now = () => d() + 700e3; }"); R.status = 503; ev("() => { OFF += 301e3; evsAsk(); }"); wait(400); a = two.evaluate(st); R.status = 200; ev("() => { OFF += 301e3; evsAsk(); }"); wait(400); b = two.evaluate(st); ck(a[0] == 'WH-09' and b[0] == '', f'the other tab hears a failure, and that it is over ({a}, {b})')
    ev("() => { OFF += 301e3; }"); two.evaluate("() => { const d = Date.now; Date.now = () => d() + 302e3; navigator.locks.request('tv-scout', () => new Promise(f => { window.FREE = f; })); }"); two.wait_for_timeout(150); n = len(A); ev("() => evsAsk()"); wait(300); a = len(A) - n; two.evaluate("() => FREE()"); two.wait_for_timeout(100); ev("() => evsAsk()"); wait(300); ck(a == 0 and len(A) == n + 1, f'while another tab is asking, this one doesn\'t ({a}, {len(A) - n})')
    two.close(); n = len(A); ev("() => { OFF += 24 * 3600e3; whPnSet(''); evs.on = true; whS.open = 'rt'; go(whS.last === 30000142 ? 30000144 : 30000142); }"); wait(300); ck(len(A) == n + 1, f'the next day, no hole left and Routes open: a jump asks ({len(A) - n})')
    ev("() => { OFF += 301e3; switchTab('intel'); }"); wait(); n = len(A); wh(); wait(300); ck(len(A) == n + 1, f'the tab shown with Routes open asks ({len(A) - n})')
    ev("() => { whPnSet('rt'); evsSetKeep(); const o = JSON.parse(localStorage.getItem('tvScout')); o.at = o.asked = D0() - 6 * 3600e3; localStorage.setItem('tvScout', JSON.stringify(o)); }"); n = len(A); three = R.ctx.new_page(); three.goto(URL); three.wait_for_timeout(500); m = len(A) - n; three.evaluate("() => switchTab('wh')"); three.wait_for_timeout(400); ck(m == 0 and len(A) == n + 1, f'the first look at Wormholes after a load, Routes left open: asks ({m}, {len(A) - n})'); three.close()
    ev("() => { evs.on = false; whPnSet(''); evsOpen(); OFF += 301e3; switchTab('intel'); whSpace = (k) => { if(k === 'j') switchTab('wh'); }; }"); wait(); n = len(A); ev("(j) => go(j)", S['J'][16]); wait(400); ck(len(A) == n + 1, f'a jump that brings the tab forward with its map in front asks ({len(A) - n})')

def c_badge(R, S, ev, pg, ck, wait, wh, on, esmap):
    A = R.asks; wh(); a, b2, k1, k2, none = S['J'][0], S['J'][7], S['K'][0], S['K'][5], S['J'][16]; G = R.ans; both = a
    R.ans = G + [hole(40, TURNUR, both, 'large')]; ev("(k) => go(k)", S['gate']); wait(250); ck(len(A) == 0, f'a k-space jump, the system not on the map: nothing is asked ({len(A)})')
    ev("(x) => { whAddSys(x); whSave(); }", none); wait(300); ck(len(A) == 1 and not ev("() => evs.on"), f'a system added asks, the routes switch off ({len(A)})')
    ev("(L) => { for(const x of L) whAddSys(x); whSave(); whPaint(true); }", [both, b2, k1, k2]); wait(300); ck(len(A) == 1, f'four more inside 5 minutes: no more asks ({len(A)})')
    hubs = "(L) => L.map(x => evsHubs(x))"; h = ev(hubs, [both, b2, k1, k2, none]); ck(h == [[THERA, TURNUR], [TURNUR], [THERA], [TURNUR], []], f'which systems have a T, J-space and k-space ({h})')
    DR = """([n, lock, tag]) => { whS.mk[n] = {lock, tag}; const o = [], T = [], K = [], box = []; let last = null; const c = new Proxy({}, {get: (t, k) => k === 'fillText' ? (s, x, y) => T.push([s, x, t.fillStyle]) : k === 'arc' ? (x, y) => K.push(x) : k === 'roundRect' ? (x, y, w, h) => { box.push([x, y, w, h]); last = [x, w, h]; }
      : k === 'fill' ? () => { if(last && last[1] === 13 && last[2] === 13) o.push([t.fillStyle, last[0]]); last = null; } : k === 'measureText' ? (s) => ({width: s.length * 6}) : k in t ? t[k] : ['createLinearGradient'].includes(k) ? () => ({addColorStop(){}}) : () => {}, set: (t, k, v) => (t[k] = v, true)});
      whCardDraw(c, n, {x: 0, y: 0}, whCols(), 'Arial', false, 1, null, null); const C = whCols(), b = o.map(q => [q[0] === C.sp ? 'th' : q[0] === C.tu ? 'tu' : q[0], q[1]]); delete whS.mk[n]; const g = tag ? T.find(q => q[0] === tag.toUpperCase()) : null;
      return {b, lock: lock ? K[0] + 4.5 : 0, W: WH_NW, tag: g ? g[1] + tag.length * 6 + 5 : 0, st: Math.max(0, ...box.filter(q => q[3] === 12.5 || q[3] === 13 && q[2] !== 13).map(q => q[0] + q[2]))}; }"""
    d = ev(DR, [both, True, '']); ck([x[0] for x in d['b']] == ['th', 'tu'] and d['W'] - 20 < d['b'][0][1] < d['W'] - 13 and d['b'][1][1] + 13 <= d['b'][0][1] and d['lock'] <= d['b'][1][1], f'lilac at the right, gold beside it, the padlock left of both ({d})')
    d = ev(DR, [b2, False, '']); ck([x[0] for x in d['b']] == ['tu'] and d['b'][0][1] > d['W'] - 20 and d['st'] <= d['b'][0][1], f'one alone at the right, the statics end before it ({d})')
    d = ev(DR, [both, True, 'abc']); ck(0 < d['tag'] <= d['b'][1][1], f'your tag keeps clear of them ({d})')
    d = ev(DR, [none, True, '']); ck(d['b'] == [] and d['lock'] > d['W'] - 16, f'none: the padlock stays in its corner ({d})')
    h = ev("(n) => whSysCardHtml(n)", b2); ck('hole to Turnur' in h and 'K162' in h and 'about' in h and ev("(n) => evsLive().find(h => h.f === n).fs", b2) in h, f'the hover card says where to warp ({h[-500:]!r})')
    ev("(n) => { whPnSet('sum'); whSelect(n); }", b2); wait(); ck('hole to Turnur' in pg.evaluate("() => document.querySelector('#whPnSum').textContent"), 'so does the System panel'); ev("() => whPnSet('')")
    ck('EVE-Scout' not in ev("(n) => whSysCardHtml(n)", none), 'a system with none says nothing')
    ck('tvWhChain' and 'Turnur' not in ev("() => localStorage.getItem('tvWhChain') + (localStorage.getItem('tvWhMarks') || '')"), 'nothing of it is saved with your map')
    k0 = ev("() => evsHubKey()"); ev("() => { window.N = 0; const o = evsBadge; evsBadge = function(...a){ N++; return o.apply(this, a); }; OFF += 301e3; }"); R.ans = [x for x in G if x['in_system_id'] != k2]
    ev("(k) => go(k)", S['gate']); wait(200); n = len(A); ev("(k) => go(k)", k1); wait(300); ck(n == 1 and len(A) == 2, f'entering a system on the map asks after 5 minutes, a gate elsewhere doesn\'t ({n}, {len(A)})')
    ck(ev(hubs, [both, k2]) == [[THERA], []] and ev("() => evsHubKey()") != k0 and ev("() => N") > 0, 'a hole gone from the list: its T goes, the map is drawn again')
    ev("() => { evsOpen(); }"); wait(300); ck(ev(hubs, [both, b2]) == [[], []], 'no T on EVE-Scout\'s own map'); ev("() => evsLeave()")
    R.status = 0; ev("() => { N = 0; OFF += 13 * 3600e3; whPaint(); }"); wait(200); ck(ev(hubs, [both, b2, k1]) == [[], [], []] and ev("() => evsHubKey()") == '', 'past their time: no T')

def c_answer(R, S, ev, pg, ck, wait, wh, on, esmap):
    esmap(); G = R.ans
    def ask(a, st=200, raw=None): R.ans, R.status, R.raw = a, st, raw; ev("() => { OFF += 301e3; evsAsk(); }"); wait(300); return ev("() => [evs.holes.length, evs.err]")
    ck(ev("() => [evs.holes.length, evs.err]") == [27, ''], 'the good answer: 27 holes')
    ask([dict(x, max_ship_size='small', expires_at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(time.time() + 2.5 * 3600))) for x in G]); c = ev("() => whLnCardHtml(whS.M.gauges[0])"); ck('small' in c and 'about 2 h left' in c, f'a new time and size for the same holes show on the map ({c!r})'); ask(G)
    box = ev("() => document.documentElement.outerHTML + JSON.stringify(Object.entries(localStorage))"); ck('Mk Scout' not in box, 'no scout\'s name on the page or kept')
    ck(set(json.loads(ev("localStorage.getItem('tvScout')"))) == {'v', 'at', 'asked', 'err', 'holes'} and set(json.loads(ev("localStorage.getItem('tvScout')"))['holes'][0]) == {'h', 'f', 'hs', 'fs', 'ty', 'o', 'sz', 'x'}, 'only the named fields are kept')
    r = ask([dict(G[0], out_signature='<b>x</b>')] + G[1:]); ck(r == [26, ''] and '<b>x' not in ev("() => document.documentElement.innerHTML"), f'one bad entry is left out, its markup nowhere ({r})')
    r = ask([dict(G[0], in_system_id=99999999)] + G[1:]); ck(r == [26, ''], f'a system the page doesn\'t know is left out ({r})')
    r = ask([dict(G[0], signature_type='combat')] + G[1:]); ck(r == [26, ''], f'only wormholes ({r})')
    ask([dict(G[0], max_ship_size='gigantic')] + G[1:]); ck(ev("() => { const h = evs.holes[0]; evs.ship = 0; const a = evsFits(h); evs.ship = 1; const b = evsFits(h); evs.ship = 2; return [h.sz, a, b, evsSizeTxt(h)]; }") == [-1, True, False, 'size not known'], 'a size it doesn\'t know counts as small')
    r = ask([dict(G[0], out_system_id=S['K'][12], id=5)] + G[1:]); ck(r == [27, ''] and ev("(k) => !!whS.st.sys[k]", S['K'][12]), f'a new hub is taken ({r})')
    r = ask({'data': G}); ck(r == [27, 'WH-10'], f'not a list: WH-10, the copy stays ({r})')
    r = ask([{k: v for k, v in x.items() if k != 'expires_at'} if i > 10 else x for i, x in enumerate(G)]); ck(r == [27, 'WH-10'], f'most entries without a field: WH-10 ({r})')
    ck(ev("() => document.querySelector('.evs-pill').innerText") == 'Format changed', 'the pill says so')
    r = ask([], 200, '<html>'); ck(r == [27, 'WH-10'], f'no JSON: WH-10 ({r})')
    r = ask(G, 503); t = ev("() => evsRowMoreHtml.call(null, evs.on = true)"); ev("() => { evs.on = false; }"); ck(r == [27, 'WH-09'] and 'ago' in t, f'a 503: WH-09, the copy\'s age still said ({r}, {t[-120:]!r})')
    r = ask(G); ck(r == [27, ''], f'good again ({r})')
    ev("() => { OFF += 12 * 3600e3; whPaint(true); }"); ck(ev("() => [evsLive().length, Object.keys(whS.st.sys).length]") == [0, 0], 'past their time they go at the next draw')
    r = ask([]); ck(r == [0, ''] and 'lists no holes now' in ev("() => document.querySelector('.wh-empty').innerText"), f'an empty list is a good answer ({r})')

def c_route(R, S, ev, pg, ck, wait, wh, on, esmap):
    wh(); ev("() => go(30000142)"); T = S['tgt']; r0 = ev(RT, T); ck(r0['es'] == 0 and r0['n'] >= 28, f'off: by gates ({r0})')
    ev("() => evsAsk()"); wait(300); ck(ev(RT, T)['es'] == 0, 'the list in hand, the switch off: still by gates'); on()
    r = ev(RT, T); ck(r['n'] == 7 and r['es'] == 2 and r['txt'][0].startswith(f"In {ev('(i) => whName(i)', S['near'])}, warp to FAZ-200: Thera, extra large, about 11 h left."), f'on: 2 gates, Thera, 3 gates, and what to warp to ({r})')
    ck(r['txt'][1].startswith('In Thera, warp to HBQ-101: ') , f'out of Thera by its own side\'s ID ({r["txt"]})')
    ev("() => switchTab('intel')"); wait(300); one = ev("(t) => { const g = itGraphGet(), i = g.at.get(t); itm.pinned.add(t); itMapRefresh(true); const F = whRtFind(whS.last), a = itMapRoute(i, F).map(p => p.map(x => g.ids[x])).reverse(), W = whWay(t).hops.filter(h => h.kind !== 'hole').map(h => [h.b, h.a]); return [JSON.stringify(a) === JSON.stringify(W), itm.tags.filter(x => x.kind === 'ENTRANCE' || x.kind === 'EXIT' || x.kind === 'evs').map(x => x.t), itm.D[i]]; }", T)
    ck(one[0] and one[2] >= 28, f'Intel\'s map draws the same route; the jump number stays by gates ({one})')
    ev("(t) => itRpMenuOpen(itGraphGet().at.get(t), 40, 40)", T); m = ev("() => { const e = document.querySelector('.it-rp-menu'); return e ? e.textContent : ''; }"); ck('By EVE-Scout · ' in m and 'warp to FAZ-200' in m, f'Intel\'s menu says it ({m[:200]!r})'); ev("() => itRpMenuClose(false)")
    ev("(t) => { const g = itGraphGet(); itMapTip(g.at.get(t), 50, 50); }", S['near']); m = ev("() => itm.tip.innerText"); ck('FAZ-200 → Thera' in m and 'EVE-Scout, ' in m, f'Intel\'s hover on an exit ({m!r})')
    for ship, want in ((3, 2), (4, 0)): ck(ev("(s) => { evs.ship = s; evsGot(); }", ship) is None and ev(RT, T)['es'] == want, f'ship {ship}: {want} of their holes')
    n = [ev("(s) => { evs.ship = s; return evsUseTxt(); }", s) for s in range(5)]; ck(n[0] == n[1] == 'Routes can use 27 of 27.' and n[2] == 'Routes can use 23 of 27: 4 too small for your ship.' and n[3].startswith('Routes can use 5 of 27') and n[4].startswith('Routes can use 0'), f'how many fit ({n})')
    ev("() => { evs.ship = 2; evsGot(); }")
    ev("() => { evs.holes[0].x = Date.now() + 3.5 * 3600e3; evs.links.clear(); evsGot(); }"); r = ev(RT, T); ck(r['es'] == 2 and 'EOL' in r['old'], f'under 4 hours: used and flagged ({r})')
    ev("() => { evs.holes[0].x = Date.now() + 0.9 * 3600e3; evs.links.clear(); evsGot(); }"); r = ev(RT, T); ck('FAZ-200' not in str(r), f'under 1 hour: skipped ({r})')
    ev("() => { evs.holes[0].x = Date.now() + 11.5 * 3600e3; evs.links.clear(); evsGot(); }")
    # your own chain: joined through Thera, and yours wins
    J = S['J'][15]; ev("([j, k]) => { go(j); whAddSys(31000005); whAddLink(j, 31000005); whSave(); evsGot(); }", [J, 0]); r = ev(RT, T); ck(r['n'] == 5 and r['es'] == 1, f'from inside your chain through Thera ({r})')
    ev("(f) => { whAddSys(f); const l = whAddLink(31000005, f); l.mass = 'critical'; whSave(); evsGot(); }", S['far']); r = ev(RT, T); ck(r['es'] == 0 and r['n'] == 5, f'the same connection on your map: yours ({r})')
    ck(ev("(f) => { const G = whRtGraph(); return G.hole.get(G.idx(f)).length; }", S['far']) == 1, 'and theirs isn\'t beside it')
    a = ev("([j, f]) => { const l = whLinkOf(31000005, f), G = whRtGraph(true), H = whRtGraph(); return [[...G.hole.values()].flat().some(q => q[1].es), [...H.hole.values()].flat().some(q => q[1].es), itMapExits(whRtFind(whS.last)).length]; }", [J, S['far']])
    ck(a == [False, True, 2], f'stranded and Home use your chain alone; EXIT marks only your chain\'s exits ({a})')
    ev("() => { evs.on = false; evsGot(); }"); ck(ev("() => evsMarks().length") == 0 and ev(RT, T)['es'] == 0, 'the switch off with a route drawn: by your own way')
    wh(); ev("() => evsOpen()"); ev("() => { whMenuOpen(31000005, 30, 30); whMenuAct('route'); }"); wait(); t = ev("() => document.querySelector('#whPnRt').innerText"); ck('from Thera' in t and 'nearest highsec' in t, f'Routes from here in Thera, the switch off ({t[:200]!r})')
    ev("(j) => { evsLeave(); whS.st.links = []; whS.st.sys = {}; whSave(); whRtState().from = 31000005; whRtState().key = ''; whAddSys(j); whS.pn = {}; whPaint(true); }", J); t = ev("() => document.querySelector('#whPnRt').innerText"); ck('from Thera' in t and 'Turn on “Use EVE-Scout holes in route mapping” to route through theirs.' in t, f'and when your chain has no Thera: why, and what to turn on ({t[:260]!r})'); ev("() => { whRtState().from = null; }")
    # R2: the route to Home on Intel's map
    ev("(t) => { evs.on = true; evs.ship = 2; go(30000142, {from: 0}); switchTab('intel'); itHo.id = t; itHo.route = true; itMapRefresh(true); }", T); wait(300); r = ev("(t) => { const i = itGraphGet().at.get(t), W = itMapWay(i); return [itHoIdx() === i, !!W && W.hops.some(h => h.l && h.l.es), itMapRoute(i).length]; }", T); ck(r == [True, True, 5], f'the route to Home uses them too ({r})')
    r = ev("(k) => { evs.ship = 4; const i = itGraphGet().at.get(k), a = evsMarks().find(m => m[0] === i)[2]; evs.ship = 2; const b = evsMarks().find(m => m[0] === i)[2]; evs.on = false; return [a, b]; }", S['near']); ck(r == [False, True], f'an exit a route can\'t take is faint ({r})')
    # the three switches
    wh(); ev("() => { whPnSet('rt'); }"); wait(); ck(ev("() => document.querySelectorAll('#whPnRt [data-evs]').length") == 1, 'off: the ship isn\'t asked in Routes'); pg.click('#whPnRt [data-evs="on"]'); wait(200)
    pg.select_option('#whPnRt [data-evs="ship"]', '3'); wait(150); ck(ev("() => [evs.on, evs.ship, JSON.parse(localStorage.getItem('tvScoutUse')).ship, evsBoxHtml().includes('checked')]") == [True, 3, 3, True], 'the Routes panel\'s switch and ship, kept, and Intel\'s box follows')
    b = ev("() => { const d = document.createElement('div'); d.setAttribute('data-it-rp-box', ''); d.innerHTML = itRpBoxHtml(); document.body.appendChild(d); const i = d.querySelector('[data-evs=\"on\"]'); i.checked = false; i.dispatchEvent(new Event('change', {bubbles: true})); d.remove(); return evs.on; }"); ck(b is False, 'Intel settings\' checkbox is the same switch')

def c_map(R, S, ev, pg, ck, wait, wh, on, esmap):
    wh(); ev("(j) => { go(30000142); go(j); whMk(j); }", S['J'][16]); before = ev("() => ['tvWhChain','tvWhMarks','tvWhSigs','tvWhEnds','tvWhBms'].map(k => localStorage.getItem(k)).join('|')")
    pg.click('.wh-topl .wh-mapb'); wait(); m = ev("() => [...document.querySelectorAll('.sh-mapi')].map(b => b.innerText.replace(/\\s+/g, ' '))"); ck(len(m) >= 2 and m[1].startswith('EVE-Scout Public holes from Thera and Turnur, read-only.'), f'Maps: right after Your map ({m})')
    pg.click('[data-evs-open]'); wait(400)
    r = ev("() => [whS.st.links.length, Object.keys(whS.st.sys).length, document.querySelector('.wh-topl').innerText.replace(/\\s+/g, ' '), sh.front, whS.st === evs.base.st]"); ck(r[0] == 27 and r[1] == 29 and 'EVE-Scout' in r[2] and '27 holes · just now' in r[2] and r[3] == '', f'its 27 holes between 29 systems ({r})')
    P = ev("() => { const P = whS.M.P, w = WH_NW, h = WH_NH, L = [...P.values()]; let o = 0; for(let i = 0; i < L.length; i++) for(let j = i + 1; j < L.length; j++) if(Math.abs(L[i].x - L[j].x) < w && Math.abs(L[i].y - L[j].y) < h) o++; const a = P.get(31000005), b = P.get(30002086); return [o, b.x - a.x, b.y - a.y, whS.st.links.every(l => whIsJ(l.b) ? P.get(l.b).x < P.get(l.a).x : true)]; }")
    ck(P[0] == 0 and (P[1] == 0 and P[2] > 200 if R.ph else P[1] > 500) and P[3], f'nothing overlaps, J-space on the left, the hubs {"one above the other" if R.ph else "side by side"} ({P})')
    page = "() => JSON.stringify([whS.st.sys, whS.st.pos, whS.st.links.length].map((x, i) => i ? x : Object.keys(x)))"; p0 = ev(page); at = ev("(n) => { const M = whS.M, p = M.P.get(n), r = document.querySelector('.wh-box canvas').getBoundingClientRect(); return [r.left + (p.x + 50 - M.cam.x) * M.cam.s, r.top + (p.y + 20 - M.cam.y) * M.cam.s]; }", S['near'])
    if not R.ph:
        pg.mouse.move(*at); pg.mouse.down(); pg.mouse.move(at[0] + 90, at[1] + 60, steps=4); mv = ev("(n) => { const p = whS.M.P.get(n), q = whS.st.pos[n]; return Math.round(p.x) === q[0] && Math.round(p.y) === q[1]; }", S['near']); pg.mouse.up(); wait(200); ck(mv and ev(page) == p0 and 'read-only' in ev(MSG), f'a drag moves nothing, and says so ({ev(MSG)!r})')
    ev("(n) => { document.activeElement.blur(); whSelect(n); whDelKey(); }", S['near']); ck(ev(page) == p0 and not ev("() => { const m = document.querySelector('.wh-smenu'); return !m.hidden; }"), 'Delete removes nothing')
    ev("() => { const d = new DataTransfer(); d.setData('text/plain', 'ABC-123\\tCosmic Signature\\tWormhole\\tUnstable Wormhole\\t100.0%\\t1 AU'); document.body.dispatchEvent(new ClipboardEvent('paste', {clipboardData: d, bubbles: true})); }"); ck('paste on your own map' in ev(MSG), f'a pasted scan is refused ({ev(MSG)!r})')
    for k in ('add', 'mass', 'share'):
        r = ev("(k) => { const b = document.querySelector(`.wh-ctl [data-wh-pop=\"${k}\"]`); whMsg(''); b.click(); return [b.getAttribute('aria-disabled'), document.querySelector(`.wh-pop[data-pop=\"${k}\"]`).hidden, document.querySelector('.wh-msg').textContent.length > 10, b.title]; }", k); ck(r[:3] == ['true', True, True], f'{k} is off with the reason ({r})')
    r = ev("() => { whMsg(''); whHereOpen(5, 5); const a = document.querySelector('.wh-hmenu').hidden, m = document.querySelector('.wh-msg').textContent; whPop('types'); const t = !document.querySelector('.wh-pop[data-pop=\"types\"]').hidden; whPopClose(); return [a, !!m, t]; }"); ck(r == [True, True, True], f'no system added on empty space; Types opens ({r})')
    ev("(n) => whMenuOpen(n, 40, 40)", S['near']); wait(); m = ev("() => document.querySelector('.wh-smenu').innerText.replace(/\\s+/g, ' ')")
    ck(all(x in m for x in ('Thera HAQ-100 ↔ ', 'FAZ-200', 'V898 · extra large · about 11 h left', 'Add this hole to your map', 'Pin route', 'Routes from here', 'System Dossier' if 'System Dossier' in m else 'Open in the', 'Send destination to EVE')) and not any(x in m for x in ('Lock', 'Remove from', 'Home')), f'a system\'s menu ({m!r})')
    if R.ph: ck(ev("() => [...document.querySelectorAll('.wh-smenu .wh-mi')].every(b => b.getBoundingClientRect().height >= 40)"), 'the menu\'s items are big enough to press')
    pg.click('.wh-smenu [data-wh-m^="evsadd"]'); wait(200); k = key(THERA, S['near']); o = json.loads(ev("localStorage.getItem('tvWhChain')")); e = json.loads(ev("localStorage.getItem('tvWhEnds')"))['links'].get(k)
    l = next((x for x in o['links'] if key(x['a'], x['b']) == k), {}); ck(e == {str(THERA): {'sig': 'HAQ-100', 'type': 'V898'}, str(S['near']): {'sig': 'FAZ-200', 'type': 'K162'}} and l.get('size') == 'xl' and l.get('life'), f'Add this hole: on your map with its details ({e}, {l})')
    ck(ev(page) == p0 and before.split('|')[1:3] == ev("() => ['tvWhChain','tvWhMarks','tvWhSigs'].map(k => localStorage.getItem(k)).join('|')").split('|')[1:], 'EVE-Scout\'s map stays in front, unchanged')
    # its panel; the System panel; a line's menu
    pg.click('.evs-pill'); wait(200); t = ev("() => document.querySelector('.wh-pop[data-pop=\"scout\"]').innerText.replace(/\\s+/g, ' ')"); ck('read-only' in t.lower() and '14 from Thera' in t and '13 from Turnur' in t and 'eve-scout.com' in t and '15 minutes behind' in t and 'Your jumps go on your map.' in t, f'its panel ({t!r})')
    bx = ev("() => { const p = document.querySelector('.wh-pop[data-pop=\"scout\"]').getBoundingClientRect(); return [p.left, p.right, innerWidth, document.documentElement.scrollWidth]; }"); ck(bx[0] >= 0 and bx[1] <= bx[2] and bx[3] <= bx[2], f'inside the window, no sideways scroll ({bx})')
    pg.click('.wh-pop[data-pop="scout"] [data-evs="on"]'); wait(200); ck(ev("() => evs.on && document.querySelector('.wh-pop[data-pop=\"scout\"] [data-evs=\"on\"]').checked"), 'its switch'); ev("() => { evs.on = false; evsSetKeep(); whPopClose(); whPnSet('sum'); }"); wait()
    t = ev("(n) => { whSelect(n); return document.querySelector('#whPnSum').innerText.replace(/\\s+/g, ' '); }", S['J'][0]); ck('its hole' in t.lower() and 'Signatures' not in t and 'Notes' not in t and ev("() => document.querySelectorAll('#whPnSum input, #whPnSum select, #whPnSum textarea').length") == 0, f'System is read-only ({t!r})')
    ev("() => { const l = whS.st.links[3]; whLnMenuOpen(l, 30, 30); }"); ck(ev("() => { const m = document.querySelector('.wh-smenu'); return !m.hidden && !m.classList.contains('wh-lnm') && !m.querySelector('.dmg-seg'); }"), 'a line: its details, nothing to set'); ev("() => whMenuClose(false)")
    c = ev("() => whLnCardHtml(whS.M.gauges[0])"); ck('EVE-Scout · ' in c and 'about 11 h left' in c, f'a line\'s card ({c!r})')
    # out and back; a reload
    ev("() => shSwitch('')"); wait(); r = ev("(j) => [evs.front, whS.st.links.length, document.querySelector('.wh-topl').innerText, document.querySelector('.wh-ctl [data-wh-pop=\"add\"]').getAttribute('aria-disabled'), JSON.parse(localStorage.getItem('tvScoutUse')).front]", 0); ck(r[0] is False and r[1] == 2 and 'Your map' in r[2] and r[3] == 'false' and r[4] is False, f'back to your map ({r})')
    ev("() => evsOpen()"); wait(); pg.goto(URL); wait(600); ck(ev("() => [evs.front, whS.st.links.length, evs.base.st.links.length, localStorage.getItem('tvWhFront')]")[:3] == [True, 27, 2], 'a reload opens on it again, your map behind it')
    pg.goto('about:blank'); pg.goto(URL + '#wh=abc'); wait(500); ck(ev("() => evs.front") is False, 'a chain link in the address opens your own map')
    ck(ev("() => document.documentElement.scrollWidth <= innerWidth"), 'no sideways scroll')

SHARED = """([role, conn]) => { const id = 'ab'.repeat(32), m = shMap(id, 'Mk Shared'); shClose = () => { window.CLOSED = (window.CLOSED || 0) + 1; }; shConnect = () => {}; shFlush = () => {}; m.base = shWireRead({}); m.role = role; m.conn = conn; m.you = [9001]; m.seq = 1;
  ch.idx = [{id: 9001, name: 'Mk Pilot', st: 'ok', scp: []}]; sso.who = {id: 9001, name: 'Mk Pilot'}; whS.who = 9001; sh.track = new Set([9001]); shShareSet(id, [9001], false); shSwitch(id); whPopClose(); m.role = role; m.conn = conn; window.SM = m; window.CLOSED = 0; }"""
def c_record(R, S, ev, pg, ck, wait, wh, on, esmap):
    J = S['J']; wh(); ev("() => go(30000142)"); ev("() => evsOpen()"); wait(300); ev("(j) => go(j)", J[17]); ev("(j) => go(j)", J[18])
    ck(ev("() => own()") == sorted([key(JITA, J[17]), key(J[17], J[18])]) and ev("() => [evs.front, whS.st.links.length, whS.last]") == [True, 27, J[18]], 'your jumps go on your own map behind it; you are followed')
    ev("() => evsLeave()"); ev(SHARED, ['member', 'live']); ev("() => evsOpen()"); wait(); r = ev("() => [CLOSED, sh.front.length, SM.conn, location.hash]"); ck(r[:3] == [0, 64, 'live'] and 'whmap' not in r[3], f'a shared map before it stays connected; the address names no map ({r})')
    o0 = ev("() => own()"); ev("([a, b]) => { go(b); shTrkJump(a, b, Date.now(), 9001); }", [J[18], J[19]])
    r = ev("() => [LK(), own(), SM.pend.flatMap(p => p.ops).filter(o => o.op === 'link+').length, whS.st.links.length, evs.front]"); ck(r[0] == [key(J[18], J[19])] and r[1] == o0 and r[2] == 1 and r[3] == 27 and r[4], f'a jump goes to the shared map only ({r})')
    r = ev("(n) => { SM.base = shWireRead({sys: {[n]: {}}}); SM.pend = []; shRefresh(SM); return [Object.keys(evs.base.st.sys).map(Number), whS.st.links.length, JSON.parse(localStorage.getItem('tvWhSh:' + SM.id)).page.st.links.length]; }", J[1]); ck(r == [[J[1]], 27, 0], f'its updates arrive behind EVE-Scout\'s map, and its copy is kept as itself ({r})')
    ev("(n) => evsAdd(n, 31000005)", S['near']); r = ev("() => [LK(), own().length]"); ck(r[0] == [key(THERA, S['near'])] and r[1] == len(o0), f'Add this hole goes to the shared map ({r})')
    for role, conn, why in (('viewer', 'live', 'Viewer'), ('member', 'off', 'offline')):
        r = ev("([role, conn, a, b, n]) => { SM.role = role; SM.conn = conn; const k = LK().join(); shTrkJump(a, b, Date.now(), 9001); whMsg(''); evsAdd(n, 31000005); return [LK().join() === k, document.querySelector('.sh-miss').textContent, document.querySelector('.wh-msg').textContent, whS.st.links.length]; }", [role, conn, J[3], J[4] if role == 'viewer' else J[5], S['far']])
        ck(r[0] and 'read-only' in r[2] and 'wasn’t saved' in r[1] + r[1].replace('weren’t', 'wasn’t') and why in r[1] and r[2] and r[3] == 27, f'{why}: not saved, and said ({r})')
    ev("() => { shForget(SM.id); }"); wait(); r = ev("() => [evs.front, sh.front, LK()]"); ck(r[0] and r[1] == '' and r[2] == o0, f'deleted: your own map takes over behind it ({r})')
    ev("(j) => { whS.last = null; go(j); }", J[2]); ck(ev("(j) => !!evsChain().st.sys[j]", J[2]), 'and takes your jumps')

def c_turnur(R, S, ev, pg, ck, wait, wh, on, esmap):
    K = S['K']; wh(); X = K[12]; Q = "() => own()"; k = lambda x: key(TURNUR, x)
    ev("(g) => { go(g); go(30002086); go(g); }", S['gate']); ck(ev(Q) == [], 'a Turnur gate: nothing')
    ev("() => go(30002086, {from: 0})"); ck(ev(Q) == [], 'Intel stopped elsewhere and started again in Turnur: nothing'); ev("(x) => go(x, {docked: true})", X); ck(ev(Q) == [], 'docked: nothing')
    ev("() => { whYouNew(); go(30002086, {from: 0}); }"); ev("(x) => go(x, {cut: true})", X); ck(ev(Q) == [], 'a late EVE reading: nothing')
    ev("() => go(30002086, {from: 0})"); ev("(x) => go(x)", X); t = ev(LINE); ck(ev(Q) == [k(X)] and 'Added Turnur ↔ ' in t and 'no gate joins them.' in t and 'Undo' in t, f'a hole out of Turnur, the switch off: recorded, with Undo ({ev(Q)}, {t!r})')
    if R.ph: bx = ev("() => { const m = document.querySelector('.sh-miss').getBoundingClientRect(); return [m.left, m.right, innerWidth, document.querySelector('.sh-miss [data-evs-undo]').getBoundingClientRect().height]; }"); ck(bx[0] >= 0 and bx[1] <= bx[2] and bx[3] >= 40, f'the line fits a phone ({bx})')
    ck(ev("() => Object.keys(JSON.parse(localStorage.getItem('tvWormholes') || '{\"rep\":{}}').rep || {}).length") == 0, 'no entry in Intel\'s own wormhole list')
    pg.click('.sh-miss [data-evs-undo]'); wait(); ck(ev(Q) == [] and ev("([a, b]) => !whS.st.sys[a] && !whS.st.sys[b]", [TURNUR, X]) and ev(LINE) == '', 'Undo takes back the connection and both systems')
    ev("(x) => { whAddSys(x); whMsg(''); whSave(); go(30002086); }", X); pg.click('.sh-miss [data-evs-undo]'); wait(); ck(ev(Q) == [] and ev("(x) => !!whS.st.sys[x] && !whS.st.sys[30002086]", X), 'Undo leaves a system you had')
    ev("([a, b]) => { go(a, {from: 0}); go(b); }", [K[13], K[14]]); ck(ev(Q) == [], 'two other k-space systems with no gate between: nothing')
    # the list in hand: details, no question
    ev("() => evsAsk()"); wait(300); L = K[5]; ev("(x) => { go(x); go(30002086); }", L); e = json.loads(ev("localStorage.getItem('tvWhEnds') || '{}'")).get('links', {}).get(k(L)); ck(ev(Q) == [k(L)] and ev(LINE) == '' and e == {str(TURNUR): {'sig': 'HVQ-121', 'type': 'V898'}, str(L): {'sig': 'FVZ-221', 'type': 'K162'}}, f'a listed one: both IDs and types, no question ({e})')
    r = ev("([a, b]) => { evs.holes[0].h = a; evs.holes[0].f = b; go(a, {from: 0}); go(b); return own(); }", [K[13], K[14]]); ck(key(K[13], K[14]) in r, 'another k-space pair on the list: recorded')
    ev("(n) => { const l = (whAddSys(31000005), whAddSys(n), whAddLink(31000005, n)); whEndSet(l, 31000005, 'QQQ-111', ''); l.size = 'medium'; whSave(); whEndSave(); go(31000005); go(n); }", S['J'][0]); e = ev("(n) => { const l = whLinkOf(31000005, n); return [whEnd(l, 31000005), whEnd(l, n), l.size, !!l.life]; }", S['J'][0]); ck(e == [{'sig': 'QQQ-111', 'type': 'V898'}, {'sig': 'FCZ-202', 'type': 'K162'}, 'medium', True], f'yours stay, only what\'s empty is filled ({e})')
    ev("() => { evs.holes.find(h => h.hs === 'HCQ-102').fs = 'NEW-999'; evsGot(); }"); ck(ev("(n) => whEnd(whLinkOf(31000005, n), n).sig", S['J'][0]) == 'FCZ-202', 'a later change on the list doesn\'t touch it')
    # a tracked alt, by the log's reader and by EVE's readings
    r = ev("""([x, g]) => { const n = own().length, now = Date.now(), T = 30002086; sh.track = new Set([9002]); const rd = (sys, dt, o = {}) => chLiveApply({id: 9002, on: true, sys, seen: now + dt, sysAt: now + dt, onAt: now + dt, docked: false, cut: 0, ...o});
      rd(T, 0); rd(g, 10); const a = own().length - n; rd(T, 20); rd(x, 30, {cut: now + 20}); const b = own().length - n; rd(T, 40, {docked: true}); rd(x, 50); const c = own().length - n; rd(T, 60); return [a, b, c, own().length - n, document.querySelector('.sh-miss').textContent.includes('Added')]; }""", [K[11], S['gate']]); ck(r == [0, 0, 0, 1, True], f'a tracked alt: a gate, a late reading and leaving a station no, a hole yes ({r})')
    x = K[13]; ev("(x) => { evs.undo = null; whS.st.links = []; go(30002086, {from: 0}); delete whS.st.sys[x]; evs.holes[0].h = 31000005; go(x); whS.st.sys[x].notes = 'mine'; evsUndoGo(); }", x); ck(ev("(x) => !!whS.st.sys[x]", x), 'Undo keeps a system you have written on since')
    # on a shared map: Undo there too, only what the jump added
    ev("() => { evs.undo = null; shMissPaint(); }"); ev(SHARED, ['member', 'live']); r = ev("([x]) => { shTrkJump(30002086, x, Date.now(), 9001); const a = LK(); evsUndoGo(); return [a, LK(), SM.pend.flatMap(p => p.ops).map(o => o.op)]; }", [K[15]]); ck(r[0] == [k(K[15])] and r[1] == [] and r[2].count('link-') + r[2].count('sys-') >= 1, f'on a shared map, recorded and undone there ({r})')
    r = ev("(x) => { shTrkJump(30002086, x, Date.now(), 9001); SM.conn = 'off'; evsUndoGo(); const a = [LK().length, !!evs.undo, document.querySelector('.wh-msg').textContent]; shMiss(9001, 1, 2); return [...a, document.querySelector('.sh-miss').textContent]; }", K[15]); ck(r[:2] == [1, True] and 'offline' in r[2] and 'wasn’t saved' in r[3], f'offline: Undo waits, and says so; a jump not saved is said over it ({r})')
    r = ev("() => { evs.on = true; sh.miss = {map: sh.front, by: new Map([[1, {n: 1, why: 'x'}]])}; whS.last = 31000005; itm.pinned.add(30000142); const a = shMissHtml().includes('can’t go on'); evs.on = false; return [a, shMissHtml().includes('can’t go on')]; }"); ck(r == [False, True], f'in Thera with the switch on a drawn route does go on ({r})')

def c_same(R, S, ev, pg, ck, wait, wh, on, esmap):
    ev("() => { go(30000142); evsAsk(); switchTab('intel'); itMapRefresh(true); }"); wait(400)
    Q = "() => { itMapRefresh(true); const K = evs.holes.filter(h => !whIsJ(h.f)).map(h => h.f); return JSON.stringify([K.map(k => itJumps(itSysName(30000142), itSysName(k))), K.map(k => itJumps(30000142, k)), [...itm.D], [...itm.Dg], [...itm.par]]); }"
    a = ev(Q); on(); b = ev(Q); ck(a == b, 'every jump count the same with the switch on')
    mk = ev("() => evsMarks().length"); ck(mk >= 13, f'each k-space exit is marked ({mk})')
    r = ev("() => { itMapRefresh(true); const k = itm.key, n = evsMarks().length; const x = itWhAside; itWhAside = {}; const m = evsMarks().length; itWhAside = x; return [k.includes('|es:') && k.split('|es:')[1].length > 10, m]; }"); ck(r == [True, 0], f'the marks are in the map\'s key; none in the Intel example ({r})')
    r = ev("(f) => { const g = itGraphGet(), i = g.at.get(f); itm.view = {k: itm.kMax, tx: itm.W / 2 - itm.P[2 * i] * itm.kMax, ty: itm.H / 2 - itm.P[2 * i + 1] * itm.kMax}; itMapDraw(); return itm.tags.filter(t => t.kind === 'evs').map(t => t.t); }", S['near']); ck('THERA' in r, f'zoomed in, the hub\'s name ({r})')

MUTANTS = [
    ('new times for the same holes missed', "[h.h, h.hs, h.f, h.fs, h.ty, h.sz, h.x].join('.')", "h.h + h.hs + h.f", ('answer',)),
    ('no ask for a system added', "queueMicrotask(evsAsk); }", "}", ('badge',)), ('no ask for a system entered', "if(evsChain().st.sys[whS.last]) return evsAsk(); if", "if", ('badge',)), ('every jump asks', "if(evsChain().st.sys[whS.last]) return evsAsk();", "return evsAsk();", ('badge',)),
    ('the T on their own map', "return evs.front ? [] : evsLive().filter(h => h.f === k)", "return evsLive().filter(h => h.f === k)", ('badge',)), ('gold for both', "hub === EVS_TURNUR ? C.tu : C.sp", "C.tu", ('badge',)), ('Turnur at the right', "(a === EVS_TURNUR) - (b === EVS_TURNUR)", "(b === EVS_TURNUR) - (a === EVS_TURNUR)", ('badge',)),
    ('the padlock under the T', "const lx = R - 9 - hw,", "const lx = R - 9,", ('badge',)), ('the tag under the T', "(mk.lock ? 24 : 8) - hw, tx", "(mk.lock ? 24 : 8), tx", ('badge',)), ('the card silent', "${evsHubKvHtml(n)}</div>${whBmCardHtml", "</div>${whBmCardHtml", ('badge',)),
    ('the panel silent', "${evsHubBoxHtml(n)}`", "`", ('badge',)), ('the hub\'s side of the type', "evsEnd(h, h.f).type", "evsEnd(h, h.h).type", ('badge',)),
    ('another tab keeps the old error', "if(asked && asked >= evs.asked){", "if(asked > evs.asked){", ('ask',)),
    ('no ask once every hole has gone', "if(!evsLive().length ? itm.pinned.size", "if(false ? itm.pinned.size", ('ask',)),
    ('no ask at the first look after a load', "(S.open || whPnRead()) === 'rt'", "S.open === 'rt'", ('ask',)),
    ('no ask as the tab comes forward', "(evs.front || evs.swap || (evs.on && (S.open || whPnRead()) === 'rt'))", "evs.front", ('ask',)),
    ('two tabs both ask', "L.request('tv-scout', {ifAvailable: true}, (k) => k ? go() : null)", "evsFetch()", ('ask',)),
    ('a pasted scan taken', "if(evs.front && (sc || ", "if(false && (sc || ", ('map',)),
    ('+ Add, Mass and Share open', "if(evs.front ? EVS_NO[k] || k === 'live' : k === 'scout'){", "if(evs.front ? k === 'live' : k === 'scout'){", ('map',)),
    ('a shared map\'s updates on it', "  if(evs.front && sh.front === m.id){ evsOnBase(() => shRefresh(m)); whPaint(true); return; }", "", ('record',)),
    ('a hole added as a Viewer, unsaid', "if(m && shRo(m)){ whMsg(shRoText(m), true); return; }\n  const ok", "const ok", ('record',)),
    ('a deleted map leaves it', "shSwitch(''); if(e) evsOpen(true); }", "shSwitch(''); }", ('record',)),
    ('Routes from here unexplained', "function evsKnows(id){ return evsLive()", "function evsKnows(id){ return evs.on && evsLive()", ('route',)),
    ('the route to Home by gates', "(!itWayOn() && itHoRouteOn()", "(itHoRouteOn()", ('route',)),
    ('every exit bright', "can = evsCan(h); if(i !== undefined", "can = true; if(i !== undefined", ('route',)),
    ('Undo takes a system with notes', "&& !y.notes && !y.who", "&& !y.who", ('turnur',)),
    ('Undo while offline', "if(fm && shRo(fm) && U.L.some(", "if(false && U.L.some(", ('turnur',)),
    ('a lost jump hidden by Undo', "  const x = sh.miss; if(!x || x.map !== sh.front) return evs.undo", "  const x = sh.miss; if(evs.undo || !x || x.map !== sh.front) return evs.undo", ('turnur',)),
    ('asked though not due', "Math.max(evs.asked, evs.at) >= EVS_ASK_MS;", "Math.max(evs.asked, evs.at) >= 0;", ('ask',)),
    ('a failed ask doesn\'t wait', "Date.now() - Math.max(evs.asked, evs.at)", "Date.now() - evs.at", ('ask',)),
    ('asked with the switch off', "function evsWant(){ if(evs.on) evsAsk(); }", "function evsWant(){ evsAsk(); }", ('ask',)),
    ('a jump never asks', "=> uses(whWay(id))) || (R && R.out && R.out.some(uses))) evsAsk();", "=> uses(whWay(id))) || (R && R.out && R.out.some(uses))) return;", ('ask',)),
    ('the switch not kept', "  evsSetKeep(); f.blur();", "  f.blur();", ('ask',)),
    ('any signature text taken', "typeof s === 'string' && WH_SIG_RX.test(s);", "typeof s === 'string';", ('answer',)),
    ('an unknown system taken', "Number.isInteger(n) && whKnown(n), sig", "Number.isInteger(n), sig", ('answer',)),
    ('half a list taken', "  if((W.length - H.length) * 2 > W.length) return null;", "", ('answer',)),
    ('an old hole stays', "return evs.holes.filter(h => evsLeft(h) > 0); }", "return evs.holes; }", ('answer',)),
    ('an unknown size fits all', "Math.max(0, h.sz) >= evs.ship", "(h.sz < 0 || h.sz >= evs.ship)", ('answer',)),
    ('the ship ignored', "evsLeft(h) >= EVS_MIN_H && evsFits(h); }", "evsLeft(h) >= EVS_MIN_H; }", ('route',)),
    ('an hour left ignored', "evsLeft(h) >= EVS_MIN_H && evsFits(h); }", "evsFits(h); }", ('route',)),
    ('used while off', "  if(!evs.on) return []; const has", "  const has", ('route',)),
    ('theirs beside yours', "const has = new Set(st.links.map(l => whLinkKey(l.a, l.b)));\n  return evsLive()", "const has = new Set();\n  return evsLive()", ('route',)),
    ('stranded counts them', "X = own ? [] : evsRtHoles(st)", "X = evsRtHoles(st)", ('route',)),
    ('EXIT on theirs', "if(seen.has(y) || l.es) continue;", "if(seen.has(y)) continue;", ('route',)),
    ('the wrong side\'s ID', "sig: n === h.h ? h.hs : h.fs,", "sig: n === h.h ? h.fs : h.hs,", ('route', 'map')),
    ('Intel\'s map by gates', "function itWayOn(){ return itInJ() || (evsK()", "function itWayOn(){ return itInJ() || (false && evsK()", ('route',)),
    ('an edit of it kept', "function shHeld(){ if(evs.front){ evsBack(); return true; }", "function shHeld(){ if(false){ evsBack(); return true; }", ('map',)),
    ('a drag moves its systems', "filter(n => !evs.front && !whLocked(n))", "filter(n => !whLocked(n))", ('map',)),
    ('Delete asks', "function whDelKey(){\n  if(evs.front){ whMsg(EVS_RO, true); return true; }", "function whDelKey(){", ('map',)),
    ('its map not opened again', "if(es) evsOpen(true); shTrackArm();", "shTrackArm();", ('map',)),
    ('the shared map closed for it', "  evs.base = shTake(); evs.front = true;", "  if(shFront()) shClose(shFront()); evs.base = shTake(); evs.front = true;", ('record',)),
    ('jumps on its own map', "  if(evs.front){ evsOnBase(() => whSeen(id, t, docked, who, cut, from)); whPaint(true); return; }\n", "", ('record',)),
    ('tracked jumps on its own map', "  if(evs.front){ evsOnBase(() => shTrkJump(a, b, t, id)); whPaint(true); return; }", "", ('record',)),
    ('a restart counts as a jump', "const kk = !!from && prev !== null && !(cut > 0) && prev === (typeof from === 'string' ? whIdOf(from) : from) && evsKk(prev, id);", "const kk = prev !== null && evsKk(prev, id);", ('turnur',)),
    ('a gate counts as a hole', "&& !T.adj[i].includes(j) &&", "&&", ('turnur',)),
    ('any k-space pair', "(a === EVS_TURNUR || b === EVS_TURNUR || evsListed(a, b).length > 0);", "true;", ('turnur',)),
    ('yours overwritten', "const x = evsEnd(h, n), sig = E[k].sig || (l.sig ? '' : x.sig),", "const x = evsEnd(h, n), sig = x.sig,", ('turnur',)),
    ('Undo leaves the systems', "for(const n of e.add){ const y", "for(const n of []){ const y", ('turnur',)),
    ('Undo takes a system you had', "add = [a, b].filter(n => !st.sys[n]), had", "add = [a, b], had", ('turnur',)),
    ('a docked alt', "if(!e.cut && !e.docked && !p.docked && whKnown(p.sys)", "if(!e.cut && !e.docked && whKnown(p.sys)", ('turnur',)),
    ('no marks', "function evsMarks(){ if(!evsK()) return [];", "function evsMarks(){ return [];", ('same',)),
]

def main():
    fast = '--fast' in sys.argv; only = tuple(a[7:] for a in sys.argv if a.startswith('--only=')) or ALL; bad = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in (1440, 390):
            out, n = cases(b, SRC, only, w); bad += len(out)
            for t in out: print('FAIL ' + t)
            print(f'{w} px: {n} checks, {len(out)} failed')
        for name, old, new, parts in ([] if fast else MUTANTS):
            if SRC.count(old) != 1: print(f'FAIL mutant "{name}": its text is in the page {SRC.count(old)} times'); bad += 1; continue
            out, _ = cases(b, SRC.replace(old, new), parts); print(('ok   ' if out else 'FAIL ') + f'mutant "{name}" fails the check' + (f': {out[0][:110]}' if out else ''))
            if not out: bad += 1
        b.close()
    print(f'FAILURES: {bad}'); sys.exit(1 if bad else 0)

if __name__ == '__main__': main()
