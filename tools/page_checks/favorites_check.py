"""Favorites on both maps, the menu in Intel's search list, and a system shown on its map (build queue 139; roadmap/favorites-plan.md; mockup Claude
outputs/favorites_mockup.html). The owner: "opening the list will give you the option to click on it which focuses on it on intel if it's k-space or
on wormholes tab if it's j-space", "right click should allow me to send route", "take action like it's a system ON the map", at the build review "yes".

    python3 -I tools/page_checks/favorites_check.py [index.html]   -> 'FAILURES: N' (must be 0)     (FV_FAST=1 skips the mutants)

Made-up chain and characters between CCP's own systems, no network: esiFetch is a stand-in that answers a waypoint (204), a character's location and
online state, and writes down what was asked. At 1440 px and 390 px (touch; a real press and hold through the browser's touch events):
  add     from Intel's menu, the Wormholes menu, a phone's tooltip (no system of yours too); saved as {v: 1, list: [{id, n}]}; the list full
  store   bad saved data, doubles and long notes; a note escaped; another tab's change read
  list    two groups A to Z, tag, class, "not on map"; the star's undo, saved at once; a note, 40 letters, Esc; 200 rows in the box; Esc and an outside
          press; the empty list on an empty Wormholes map; inside the map, no sideways scroll, 44 px; Routes stays open
  go      a k-space row from each tab, Intel never opened and with Paths to you on; J-space on the map, no panel; off the map nothing; follows the map
  menu    a row's menu by right-click, hold and keys on both tabs: the right system, Send, Esc leaving the list; its items do what they say
  search  a suggestion's menu: right-click, Shift+F10, hold; the view and the text as they were; Esc back to the suggestions; a right press picks nothing
          in any other box
  here    from a dossier's name: where you are asked of EVE only while the menu is open, Send off meanwhile, on with "From ..."; no answer, no Use my game
          location, logged off: off, with why; Intel's Local log counts; the note at the foot of the window, its buttons working
  names   a name off the map: no press, its menu; pressable once the system is added, back when it goes or the map is switched; Near You's and the
          Feed's menu has Show on the map only for a system it can show
Mutants, each must fail; no page errors.
"""
import sys, os, tempfile
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails += 1

SEED = r"""() => { const T = whTable(), g = itGraphGet(), M = itMapTable(), JITA = 30000142;
  const bfs = (s) => { const d = new Int32Array(M.n).fill(-1), q = [s]; d[s] = 0; for(let h = 0; h < q.length; h++) for(const y of M.adj[q[h]]) if(d[y] < 0){ d[y] = d[q[h]] + 1; q.push(y); } return d; };
  const d = bfs(g.at.get(JITA)), at = (n) => g.ids[[...d].findIndex(x => x === n)], J = (c, n) => T.ids.filter((id, i) => T.cls[i] === c && /^J\d{6}$/.test(T.names[i]))[n];
  const S = {E: JITA, P: at(5), F: at(20), A: J('3', 4), B: J('5', 4), C: J('2', 4), OFF: J('5', 9)};
  const N = new Map(g.ids.map(id => [id, 'Mk' + id])); N.set(S.E, 'Mk Entry'); N.set(S.P, 'Mk Start'); N.set(S.F, 'Mk Far');
  window.NAMES = {byId: N, byLower: new Map([...N].map(([i, n]) => [n.toLowerCase(), i])), list: [...N.values()].map(n => n.toLowerCase())}; it.names = NAMES;
  itMySys = () => whInJ() ? null : whS.last;   // your system on Intel's map, without a Local log
  whSpace = () => {}; window.SENT = []; window.ASKED = []; window.LOC = S.P; window.ONL = true; window.HOLD = false;
  const js = (o) => new Response(JSON.stringify(o), {status: 200, headers: {'Content-Type': 'application/json'}});
  esiFetch = async (u, i, kind, auth) => { u = String(u); if(u.includes('/ui/autopilot/waypoint')){ SENT.push(Number(new URL(u).searchParams.get('destination_id'))); return {status: 204, ok: true}; }
    if(u.includes('/location/')){ ASKED.push(whTabNow()); if(HOLD) throw new Error('made-up: no answer'); return js({solar_system_id: LOC}); } if(u.includes('/online/')) return js({online: ONL}); throw new Error('made-up: no network'); };
  window.t0 = Date.now() - 3600e3; window.go = (x) => { t0 += 60e3; whSeen(x, t0, false); };
  for(const x of [S.E, S.A, S.B, S.A, S.C, S.A, S.E]) go(x);
  whS.mk[S.A] = {tag: 'HQ'}; whMkSave(); for(const l of whS.st.links) whLifeSet(l, 'lt2d', Date.now()); whSave();
  ssoClientId = () => 'madeUp'; esiDownNow = () => false;   // the blocked network isn't EVE down
  window.login = () => { sso.who = {id: 95000001, name: 'Mk Main'}; sso.scp = [SSO_WP, SSO_LOC, SSO_ON]; itRpSendSave(true); ch.idx = [{id: 95000001, name: 'Mk Main', st: 'ok', scp: sso.scp, chk: Date.now()}]; };
  window.here = (x) => { go(x); ch.live = new Map([[95000001, {id: 95000001, on: true, onAt: Date.now(), sys: x, seen: Date.now()}]]); };   // EVE said so just now
  window.set = (L) => { fvShut(); localStorage.setItem('tvFavs', JSON.stringify({v: 1, list: L})); fvRead(); };
  window.saved = () => JSON.parse(localStorage.getItem('tvFavs') || 'null'); login(); here(S.P); window.S = S; return S; }"""
POP = "() => !!document.querySelector('.fv-pop')"
MENU = "() => { const m = document.querySelector('.ctx-menu') || document.querySelector('.it-map-box > .it-rp-menu'); return m ? {t: m.innerText.replace(/\\s+/g, ' '), nm: m.querySelector('.it-rp-mh b').textContent, off: [...m.querySelectorAll('[data-it-rp-go]')].map(b => b.disabled), ctx: m.matches('.ctx-menu')} : null; }"
NOTE = "() => [...document.querySelectorAll('.it-rp-note:not([hidden])')].filter(e => e.getClientRects().length).map(e => e.innerText.replace(/\\s+/g, ' ')).join(' / ')"
CENTERED = "(id) => { const i = itGraphGet().at.get(id), b = itm.box.getBoundingClientRect(), y = b.top + itm.Q[2 * i + 1]; return whTabNow() === 'intel' && itRp.sel === i && Math.abs(itm.Q[2 * i + 1] - itm.H / 2) < 2 && y > 0 && y < innerHeight && !itm.cv.hidden && getComputedStyle(itm.cv).visibility !== 'hidden' && !itPtLive(); }"
INBOX = "() => { const p = document.querySelector('.fv-pop'), r = p.getBoundingClientRect(), b = p.parentNode.getBoundingClientRect(); return r.left >= b.left && r.right <= b.right + 1 && r.top >= b.top && r.bottom <= b.bottom + 1 && document.documentElement.scrollWidth <= innerWidth; }"
ALL = ('add', 'store', 'list', 'go', 'menu', 'search', 'here', 'names')

def start(b, html, phone, errs, seed=True):
    ctx = b.new_context(bypass_csp=True, viewport={'width': 390 if phone else 1440, 'height': 844 if phone else 900}, has_touch=phone, is_mobile=phone)
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
    pg = ctx.new_page(); pg.set_default_timeout(6000); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + html); pg.wait_for_timeout(500)
    return ctx, pg, pg.evaluate(SEED) if seed else None

def hold(ctx, pg, sel, ms=750):   # a finger down, held, up, where it is
    if not pg.locator(sel).count(): return   # nothing to hold: the case that looks for its menu says so
    pg.locator(sel).first.scroll_into_view_if_needed(); bb = pg.locator(sel).first.bounding_box(); cdp = ctx.new_cdp_session(pg)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': bb['x'] + min(40, bb['width'] / 2), 'y': bb['y'] + bb['height'] / 2}]}); pg.wait_for_timeout(ms)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); pg.wait_for_timeout(250)

def cases(b, html, parts=ALL, phone=False):
    out, errs = [], []; bad = out.append
    ctx, pg, S = start(b, html, phone, errs); ev = pg.evaluate; nap = pg.wait_for_timeout
    A, B, C, E, P, F, OFF = (S[k] for k in ('A', 'B', 'C', 'E', 'P', 'F', 'OFF')); nm = {k: ev('(i) => whName(i)', v) for k, v in S.items()}
    LIST = [{'id': F, 'n': 'Usual camp'}, {'id': E, 'n': ''}, {'id': OFF, 'n': 'Their home'}, {'id': B, 'n': ''}, {'id': A, 'n': 'Ours'}]
    def cl(sel, **kw):   # a press; nothing there to press is a finding, not a stop
        try: pg.click(sel, timeout=2500, **kw)
        except Exception as e: bad(f'nothing to press: {sel} ({str(e).splitlines()[0][:60]})')
    def tab(t): ev("(t) => { switchTab(t); if(t === 'wh') whPaint(true); else if(t === 'intel') itMapRefresh(true); }", t); nap(200)
    def setl(L=None): ev('(L) => set(L)', LIST if L is None else L)
    def op(t): tab(t); ev("(k) => { if(!fv.box) document.querySelector(`[data-fv-btn=\"${k}\"]`).click(); }", 'wh' if t == 'wh' else 'it'); nap(100)
    def more(sel): hold(ctx, pg, sel) if phone else (cl(sel, button='right', force=True), nap(200))
    def shut(): ev("() => { ctxMenuClose(false); itRpMenuClose(false); whMenuClose(false); fvShut(); itRp.note = null; document.querySelectorAll('.it-rp-note').forEach(e => { e.hidden = true; }); SENT.length = 0; }")
    def ids(): return ev("() => (saved() || {list: []}).list.map(f => f.id)")

    if 'go' in parts:   # first: Intel was never opened on this page
        setl(); op('wh'); cl(f'[data-fv-go="{F}"]'); nap(500)
        if not ev(CENTERED, F): bad(f'a k-space row from Wormholes, Intel never opened: {ev("() => [whTabNow(), itRp.sel, itm.Q && itm.Q.length]")}')
        if ev(POP): bad('the list goes with a pick')
        ev("() => { const n0 = itOffNeed; itOffNeed = (k) => k === 'paths' ? '' : n0(k); itMapFilterSet('paths'); itMapRefresh(true); }"); nap(200); was = ev("() => itMapEf().view")
        op('wh'); cl(f'[data-fv-go="{E}"]'); nap(500)
        if was != 'paths' or not ev(CENTERED, E): bad(f'Paths to you was on ({was}): the galaxy map with the system in the middle')
        op('intel'); cl(f'[data-fv-go="{B}"]'); nap(400)
        r = ev("(id) => [whTabNow(), whFocus() === id, whInView(id), document.querySelectorAll('.wh-pnl:not([hidden])').length]", B)
        if r != ['wh', True, True, 0]: bad(f'a J-space row: Wormholes, in focus, in view, no panel: {r}')
        op('intel'); cl(f'[data-fv-go="{OFF}"]', force=True); nap(200)
        r = ev("() => [whTabNow(), !!fv.box, (document.querySelector('.fv-r.off [data-fv-go]') || document.body).getAttribute('aria-disabled')]")
        if r != ['intel', True, 'true']: bad(f'a row off the map does nothing: {r}')
        op('wh'); n = ev("() => document.querySelectorAll('.fv-r.off').length"); ev('(id) => { whAddSys(id, Date.now()); whSave(); whPaint(true); }', OFF); m = ev("() => document.querySelectorAll('.fv-r.off').length"); ev('(id) => { whRemoveSys(id); whPaint(true); }', OFF)
        if [n, m, ev("() => document.querySelectorAll('.fv-r.off').length")] != [1, 0, 1]: bad('an open list follows systems added and removed')
        ev("() => { shConnect = () => {}; shSwitch('mk1'); }"); n = ev("() => document.querySelectorAll('.fv-r.off').length"); ev("() => shSwitch('')")
        if n != 3 or ev("() => document.querySelectorAll('.fv-r.off').length") != 1: bad(f'a map switch: every J-space row off on an empty shared map ({n}), back on yours')
        shut()

    if 'add' in parts:
        setl([]); tab('intel')
        ev("(id) => itRpMenuOpen(itGraphGet().at.get(id), 60, 60)", F); cl('.it-rp-menu [data-fv-t]'); nap(80)
        if ids() != [F]: bad(f"added from Intel's menu: {ids()}")
        ev("(id) => itRpMenuOpen(itGraphGet().at.get(id), 60, 60)", F); t = (ev(MENU) or {'t': ''})['t']; cl('.it-rp-menu [data-fv-t]'); nap(80)
        if 'Remove from Favorites' not in t or ids() != []: bad(f"and removed there: {t} {ids()}")
        tab('wh'); ev('(id) => whMenuOpen(id, 60, 60)', B); cl('.wh-smenu [data-wh-m="fav"]'); nap(80); r = [ids(), ev("() => document.querySelector('.wh-msg').textContent")]
        if r != [[B], f'{nm["B"]} added to Favorites.']: bad(f'added from the Wormholes menu, said so: {r}')
        if ev("() => JSON.stringify(saved())") != '{"v":1,"list":[{"id":%d,"n":""}]}' % B: bad(f'the saved form: {ev("() => JSON.stringify(saved())")}')
        setl([{'id': 30000000 + i, 'n': ''} for i in range(1, 201)]); ev('(id) => whMenuOpen(id, 60, 60)', B); cl('.wh-smenu [data-wh-m="fav"]'); nap(80)
        if len(ids()) != 200 or B in ids() or '200 systems at most' not in ev("() => document.querySelector('.wh-msg').textContent"): bad('a full list says so and keeps its 200')
        if phone:
            setl([]); tab('intel'); ev("(id) => { const i = itGraphGet().at.get(id); itm.pinned.add(id); itMapTip(i, 60, 60); }", F); cl('.it-map-tip [data-fv-t]'); nap(80)
            r = [ids(), ev("() => itm.tip.innerText.includes('Remove from Favorites')")]
            if r != [[F], True]: bad(f"a phone's tooltip adds it and says the new state: {r}")
            ev("() => { itMySys = () => null; itMapRefresh(true); }"); r = ev("(id) => { itMapTip(itGraphGet().at.get(id), 60, 60); return [itm.noYou, !!itm.tip.querySelector('[data-fv-t]')]; }", F)
            if r != [True, True]: bad(f"a phone with no system of yours known: the tooltip has it: {r}")
            r = ev("(id) => { const i = itGraphGet().at.get(id), W = {hops: [], legs: []}, f = () => itRpWayTipHtml(id, i, W).h.includes('data-it-rp-av'); itm.pinned.delete(id); const a = f(); itm.pinned.add(id); const b = f(); itm.pinned.delete(id); return [a, b]; }", F)
            if r != [False, True]: bad(f"a phone in a wormhole, no way there: Avoid only for a kept system: {r}")
            ctx.close(); ctx, pg, S2 = start(b, html, phone, errs); ev = pg.evaluate; nap = pg.wait_for_timeout
        shut()

    if 'store' in parts:
        r = ev("""() => { const t = (v) => { localStorage.setItem('tvFavs', v); fvRead(); return fv.list.length; }; return [t('nonsense'), t('[]'), t('{"v":2,"list":[{"id":1,"n":""}]}'), t('{"v":1,"list":7}'),
          t(JSON.stringify({v: 1, list: [null, 5, {id: 'x'}, {id: -1}, {id: 1.5}, {id: S.E, n: 7}, {id: S.E, n: 'twice'}, {id: S.F, n: '  ' + 'y'.repeat(60) + '\\u0007'}]})), fv.list.map(f => f.n.length).join()]; }""")
        if r != [0, 0, 0, 0, 2, '0,40']: bad(f'bad saved data: {r}')
        setl([{'id': E, 'n': '<img src=x onerror=window.HIT=1>"&'}]); op('intel')
        r = ev("() => [document.querySelector('.fv-n').textContent, document.querySelectorAll('.fv-pop img').length, !!window.HIT]")
        if r != ['<img src=x onerror=window.HIT=1>"&', 0, False]: bad(f'a note is text: {r}')
        ev("(L) => { localStorage.setItem('tvFavs', JSON.stringify({v: 1, list: L})); window.dispatchEvent(new StorageEvent('storage', {key: 'tvFavs'})); }", LIST); nap(60)
        if ev("() => document.querySelectorAll('.fv-r').length") != 5: bad("another tab's change shows in the open list")
        ev("() => { fvShut(); it.names = null; const l0 = itLoadNames; itLoadNames = () => new Promise(r => { window.GIVE = () => { it.names = window.NAMES; r(); }; }); window.back = () => { itLoadNames = l0; }; }"); op('intel'); a = ev("() => document.querySelector('.fv-list').innerText.includes('Mk Far')"); ev("() => { GIVE(); back(); }"); nap(60)
        if a or not ev("() => document.querySelector('.fv-list').innerText.includes('Mk Far')"): bad('opened before the names are here: they show when they come')
        shut(); setl([]); ev("() => { Storage.prototype.setItem0 = Storage.prototype.setItem; Storage.prototype.setItem = function(k, v){ if(k === 'tvFavs') throw new Error('full'); return this.setItem0(k, v); }; }"); tab('intel')
        ev("(id) => itRpMenuOpen(itGraphGet().at.get(id), 60, 60)", F); cl('.it-rp-menu [data-fv-t]'); nap(80); r = [ev(NOTE), ev("() => fvHas(S.F)")]
        tab("wh"); ev("(id) => { window.OKS = []; const m0 = whMsg; whMsg = (t, ...a) => { OKS.push(t); return m0(t, ...a); }; OKS.push(String(fvToggle(id))); whMsg = m0; }", A); r2 = ev("() => OKS")
        if '(INTEL-12)' not in (r[0] or '') or not r[1] or len(r2) != 2 or '(INTEL-12)' not in r2[0] or r2[1] != 'false': bad(f'storage full: said, the list kept for the visit: {r} {r2}')
        ev("() => { Storage.prototype.setItem = Storage.prototype.setItem0; }"); shut()

    if 'list' in parts:
        setl(); op('intel'); r = ev("() => [...document.querySelectorAll('.fv-g, .fv-r')].map(e => e.innerText.replace(/\\s+/g, ' ').trim())")
        ab = sorted([nm['A'], nm['B'], nm['OFF']]); got = [x.split(' ')[0] for x in r[4:]]
        if not (len(r) == 7 and r[0].startswith('K-space 2') and r[1].startswith('Mk Entry') and r[2].startswith('Mk Far') and '20 j' not in r[1] and r[2].endswith('Usual camp') and r[3] == 'J-space 3' and got == ab): bad(f'two groups, A to Z: {r}')
        off = next(x for x in r if x.startswith(nm['OFF'])); a = next(x for x in r if x.startswith(nm['A']))
        if 'C5 · not on map' not in off or 'HQ' not in a.upper() or 'C3' not in a or 'Ours' not in a: bad(f'a J-space row: tag, class, note, not on map: {off} / {a}')
        if not ev(INBOX): bad('the list inside the map (Intel)')
        cl(f'[data-fv-st="{E}"]'); r = [ids().count(E), ev("() => document.querySelectorAll('.fv-r.gone').length")]; cl(f'[data-fv-st="{E}"]')
        if r != [0, 1] or E not in ids() or ev("() => document.querySelectorAll('.fv-r.gone').length"): bad(f'the star takes it off at once, the row stays; a second press puts it back: {r}')
        cl(f'[data-fv-st="{E}"]'); pg.keyboard.press('Escape'); nap(60); r = [ev(POP), ev("() => document.activeElement.matches('[data-fv-btn=\"it\"]')")]; op('intel')
        if r != [False, True] or ev("() => document.querySelectorAll('.fv-r').length") != 4: bad(f'Esc shuts it, the focus on its button; the row is gone next time: {r}')
        cl(f'[data-fv-ed="{B}"]'); r = ev("() => { const i = document.activeElement, q = i.getBoundingClientRect(), l = document.querySelector('.fv-list').getBoundingClientRect(); return [i.matches('.fv-f input'), q.top >= l.top && q.bottom <= l.bottom + 1]; }")
        pg.keyboard.type('z' * 55); ev("() => sysGoSync()"); pg.keyboard.press('Enter'); nap(60)
        if r != [True, True] or ev("(id) => saved().list.find(f => f.id === id).n", B) != 'z' * 40: bad(f'a note: its box in view and focused, 40 letters kept, a redraw meanwhile leaves it: {r}')
        cl(f'[data-fv-ed="{B}"]'); pg.keyboard.type('no'); pg.keyboard.press('Escape'); nap(60)
        if ev("(id) => [saved().list.find(f => f.id === id).n.length, !!fv.box, document.activeElement.dataset.fvEd === String(id)]", B) != [40, True, True]: bad('Esc in a note: not kept, the list stays, the focus on its pencil')
        cl(f'[data-fv-ed="{A}"]'); pg.keyboard.type('kept too'); more(f'[data-fv-go="{E if E in ids() else F}"]'); cl('.it-rp-menu [data-fv-t]'); nap(80); r = [ev("(id) => saved().list.find(f => f.id === id).n", A), ev(POP)]
        if r != ['kept too', True]: bad(f"a note being typed is kept by a pick in another row's menu: {r}")
        shut(); setl(); op('intel')
        cl(f'[data-fv-ed="{A}"]'); pg.keyboard.type('kept one'); cl(f'[data-fv-st="{F}"]'); a = ev("(id) => saved().list.find(f => f.id === id).n", A); cl(f'[data-fv-st="{F}"]'); cl(f'[data-fv-ed="{A}"]'); pg.keyboard.type('kept pen'); cl(f'[data-fv-ed="{B}"]'); c = ev("(id) => saved().list.find(f => f.id === id).n", A); pg.keyboard.press('Escape'); cl(f'[data-fv-ed="{A}"]'); pg.keyboard.type('kept two')
        pg.mouse.click(5, 5); nap(60)
        if [a, ev("(id) => saved().list.find(f => f.id === id).n", A), c] != ['kept one', 'kept two', 'kept pen']: bad(f"a note being typed is kept by another row's star or pencil, and by a press outside: {a} {c}")
        if ev(POP): bad('a press outside shuts it')
        ev("() => { whPnSet('rt'); }"); op('wh')
        if not ev(INBOX) or ev("() => document.getElementById('whPnRt').hidden"): bad('on Wormholes: inside the map, Routes stays open')
        ev("() => whPnSet('')"); shut()
        ev("() => { const g = itGraphGet(), T = whTable(); set([...g.ids.slice(0, 100), ...T.ids.slice(0, 100)].map(id => ({id, n: ''}))); }")
        for t in ('intel', 'wh'):
            op(t)
            if not ev("() => { const l = document.querySelector('.fv-list'); return document.querySelectorAll('.fv-r').length === 200 && l.scrollHeight > l.clientHeight + 100; }") or not ev(INBOX): bad(f'200 favorites scroll inside the box ({t})')
            if phone and not ev("() => [...document.querySelectorAll('.fv-b')].filter(e => e.offsetParent).concat([...document.querySelectorAll('.fv-r button')].slice(0, 6)).every(e => e.getBoundingClientRect().height >= 44)"): bad(f'44 px on a phone ({t})')
            shut()
        ev("() => { set([]); whS.st.sys = {}; whS.st.links = []; whPaint(true); }"); tab('wh'); r = ev("() => [...document.querySelectorAll('.wh-rail button')].filter(e => e.offsetParent).map(e => e.dataset.fvBtn || e.dataset.whRp)"); op('wh')
        t = ev("() => document.querySelector('.fv-pop').innerText"); want = 'Press and hold a system on the map' if phone else 'Right-click a system on either map'
        if r != ['wh'] or f'No favorites yet. {want}, then Add to Favorites.' not in t: bad(f'an empty map keeps the star alone; the empty list says how: {r} {t!r}')
        pg.keyboard.press('Escape'); nap(50)
        if ev(POP): bad('Esc shuts an empty list too')
        ctx.close(); ctx, pg, S2 = start(b, html, phone, errs); ev = pg.evaluate; nap = pg.wait_for_timeout

    if 'menu' in parts:
        for t in ('intel', 'wh'):
            setl(); op(t); more(f'[data-fv-go="{F}"]'); m = ev(MENU)
            if not m or m['nm'] != 'Mk Far' or m['ctx'] != (t == 'wh') or m['off'] != [False, False] or 'Remove from Favorites' not in m['t'] or not ev(POP): bad(f"a k-space row's menu on {t}: {m}"); shut(); continue
            if phone and ev("() => whTabNow()") != t: bad(f'the lifted finger pressed something ({t})')
            pg.keyboard.press('Escape'); nap(80)
            if ev(MENU) or not ev(POP): bad(f'Esc shuts the menu, the list stays ({t})')
            more(f'[data-fv-go="{F}"]'); cl('.it-rp-menu [data-it-rp-go="eve"]'); nap(300); r = [ev("() => SENT"), ev(POP), ev(NOTE)]
            if r[0] != [F] or r[1] or 'destination set mk far' not in r[2].lower(): bad(f'sent from the list on {t}, the list gone, the note there: {r}')
            shut()
        setl(); op('wh'); more(f'[data-fv-go="{B}"]'); m = ev(MENU)
        if not m or m['off'] != [False, False] or 'your way into the chain' not in m['t'] or 'Avoid' in m['t'] or 'Home' in m['t']: bad(f'a J-space row: by the way in, no Avoid or Home: {m}')
        shut(); op('intel'); more(f'[data-fv-go="{OFF}"]'); m = ev(MENU)
        if not m or m['off'] != [True, True] or 'No way there from where you are' not in m['t']: bad(f'off the map: its menu, Send off: {m}')
        shut(); op('wh'); more(f'[data-fv-go="{F}"]'); cl('.ctx-menu button:has-text("Set as Home on Intel")'); nap(80); h = ev("() => itHo.id"); more(f'[data-fv-go="{F}"]'); t = (ev(MENU) or {'t': ''})['t']; cl('.ctx-menu button:has-text("Avoid this system")'); nap(80)
        if h != F or 'Remove Home from Intel’s map' not in t or not ev("(id) => itRpSet().list.includes(id)", F): bad(f"Set as Home on Intel's map and Avoid: {h} {t}")
        ev("() => { itHoAct('off'); itRpAvoid(S.F); }"); more(f'[data-fv-go="{F}"]'); cl('.ctx-menu button:has-text("Remove from Favorites")'); nap(80)
        if F in ids() or ev("() => document.querySelectorAll('.fv-r.gone').length") != 1: bad('Remove from Favorites in a row\'s menu: off, the row crossed out')
        pg.keyboard.press('Escape'); nap(60); a = ev(POP); setl(); op('intel'); more(f'[data-fv-go="{F}"]'); cl('.it-rp-menu [data-it-rp-av]'); nap(80); c = ev(POP); pg.keyboard.press('Escape'); nap(60); ev("() => itRpAvoid(S.F)")
        if [a, c, ev(POP)] != [False, True, False]: bad(f'Esc shuts the list after a pick in a row\'s menu, on both maps: {a} {c}')
        shut(); setl(); op('wh'); more(f'[data-fv-go="{A}"]'); cl('.ctx-menu button:has-text("Open in the System")'); nap(300)
        if ev("() => [whTabNow(), sd.id, !!fv.box]") != ['dscan', A, False]: bad('Open in the System Analyzer from a row')
        if not phone:
            shut(); op('wh'); ev("(id) => document.querySelector(`[data-fv-go=\"${id}\"]`).focus()", E); pg.keyboard.press('Shift+F10'); nap(200); m = ev(MENU)
            if not m or m['nm'] != 'Mk Entry': bad(f'the menu key on a row: {m}')
        shut()

    if 'search' in parts:
        tab('intel'); setl([]); inp = '.it-rp-search input'
        def typed(): pg.fill(inp, 'mk fa'); pg.focus(inp); ev("() => document.querySelector('.it-rp-search input').dispatchEvent(new Event('input'))"); nap(100)
        typed(); v = ev("() => JSON.stringify(itm.view)"); more('.it-rp-search li[data-sys-pick]'); m = ev(MENU); nap(300)
        q = ev("() => { if(!itRp.menu) return []; const u = document.querySelector('.it-rp-search ul'), a = u.getBoundingClientRect(), b = itRp.menu.getBoundingClientRect(), l = u.querySelector('li.on'); return [!u.hidden, !!l && l.dataset.sysPick === String(itGraphGet().ids[itRp.menuI]), b.left >= a.right || a.width > 320]; }")
        if q != [True] * 3: bad(f'143: the suggestions stay beside their menu, the row lit: {q}')
        r = [ev("() => JSON.stringify(itm.view)") == v, pg.input_value(inp), ev("() => itm.pinned.size")]
        if not m or m['nm'] != 'Mk Far' or m['ctx'] or r != [True, 'mk fa', 0]: bad(f"a suggestion's menu, the map still, the text kept: {m} {r}")
        pg.keyboard.press('Escape'); nap(250); r = ev("() => [!document.querySelector('.it-rp-search ul').hidden, document.activeElement.matches('.it-rp-search input'), !!itRp.menu]")
        if r != [True, True, False]: bad(f'Esc goes back to the suggestions: {r}')
        more('.it-rp-search li[data-sys-pick]')
        if ev(MENU): cl('.it-rp-menu [data-fv-t]'); nap(250)
        if ids() != [F] or ev("() => !document.querySelector('.it-rp-search ul').hidden || !!itRp.menu"): bad(f'a pick there adds it, menu and suggestions gone: {ids()}')
        if not phone:
            typed(); pg.keyboard.press('ArrowDown'); pg.keyboard.press('Shift+F10'); nap(150); m = ev(MENU)
            if not m or m['nm'] != 'Mk Far': bad(f"Shift+F10 on the highlighted suggestion: {m}")
            shut(); typed(); cl('.it-rp-search li[data-sys-pick]'); nap(200)
            if not ev(CENTERED, F): bad('a left click still picks')
            tab('wh'); ev("() => { whPnSet('rt'); whPaint(true); }"); nap(100); box = '#whPnRt .sys-cb > input'; pg.fill(box, 'mk fa'); pg.focus(box); ev("(s) => document.querySelector(s).dispatchEvent(new Event('input'))", box); nap(100)
            cl('#whPnRt .sys-cb li[data-sys-pick]', button='right'); nap(100)
            if pg.input_value(box) != 'mk fa' or ev(MENU): bad('a right press in another box picks nothing and opens no menu of ours')
        shut()

    if 'here' in parts:
        ev("() => { it.set.gameLoc = true; it.me = {id: 95000001, name: 'Mk Main', noLog: true}; ch.live = new Map(); switchTab('group'); const d = document.createElement('div'); d.id = 'mkd'; d.innerHTML = sysGoHtml(S.F, 'Mk Far') + ' ' + sysGoHtml(S.OFF, 'Mk Off') + ' ' + sysGoHtml(S.A, 'Mk Ours'); document.getElementById('tabGroup').prepend(d); }")
        nap(1200); n = ev("() => ASKED.length"); ev("() => { ASKED.length = 0; HOLD = true; chTrkPump(); }"); nap(700)
        if ev("() => ASKED.length"): bad('nothing is asked on a dossier with no menu open')
        more(f'#mkd [data-sys-go="{F}"]'); m = ev(MENU)
        if not m or m['off'] != [True, True] or 'Checking where you are…' not in m['t'] or 'Open in the System Analyzer' not in m['t']: bad(f'where you are not known yet: Send off, the rest there: {m}')
        ev("() => { HOLD = false; LOC = S.E; for(const s of chTrk.per.values()) for(const k of Object.keys(s.next)) s.next[k] = 0; chTrkPump(); }")
        try: pg.wait_for_function("() => { const b = document.querySelector('.ctx-menu [data-it-rp-go]'); return b && !b.disabled; }", timeout=9000)
        except Exception: bad(f'EVE asked while the menu is open, Send on with the answer: asked {ev("() => ASKED")}, {ev(MENU)}')
        m = ev(MENU) or {'t': ''}
        if 'From Mk Entry: 20 jumps by gate' not in m['t']: bad(f'the menu says where it counts from: {m["t"][:160]}')
        if ev(MENU):
            cl('.ctx-menu [data-it-rp-go="eve"]'); nap(300); r = [ev("() => SENT"), ev(NOTE), ev("() => { const e = document.querySelector('body > .it-rp-note'), q = e && e.getBoundingClientRect(); return !!q && q.bottom <= innerHeight && q.left >= 0 && q.right <= innerWidth && q.height > 20; }")]
            if r[0] != [F] or 'destination set mk far' not in r[1].lower() or not r[2]: bad(f'sent from a dossier: the note at the foot of the window: {r}')
            cl('body > .it-rp-note .x-close'); nap(60)
            if ev(NOTE): bad('its close button')
        shut(); ev("() => { ASKED.length = 0; chTrkPump(); }"); nap(6500)
        if ev("() => ASKED.length"): bad(f'nothing more is asked once the menu is shut: {ev("() => ASKED")}')
        why = lambda js: ev("(j) => { (0, eval)(j); sysMenu(S.F, document.querySelector('#mkd button'), 50, 50); const m = document.querySelector('.ctx-menu'), r = [[...m.querySelectorAll('[data-it-rp-go]')].every(b => b.disabled), m.querySelector('.it-rp-way').textContent]; return r; }", js)
        r = why("ch.live = new Map(); it.set.gameLoc = false"); shut()
        if r != [True, 'Your location isn’t known. Turn on Use my game location, or start Intel.']: bad(f'Use my game location off: {r}')
        r = why("it.set.gameLoc = true; HOLD = true"); ev("() => { itHere.late = true; itHereSync(); }"); t = (ev(MENU) or {'t': ''})['t']; shut()
        if not r[0] or 'EVE didn’t say where you are. Try again in a moment.' not in t: bad(f'no answer in time: {r} {t[:120]}')
        r = why("const so = ssoOnShown; window.so = so; ssoOnShown = () => false"); shut(); ev("() => { ssoOnShown = so; }")
        if r != [True, 'You’re logged off in EVE.']: bad(f'logged off: {r}')
        r = why("ch.live = new Map([[95000001, {id: 95000001, sys: S.E, seen: Date.now() - 120e3}]])"); shut()
        if not r[0]: bad(f'a reading two minutes old is not where you are now: {r}')
        r = why("it.me = {id: 95000001, name: 'Mk Main', sys: 'Mk Entry'}; it.on = true"); shut(); ev("() => { it.on = false; it.me.noLog = true; }")
        if r[0] or not r[1].startswith('From Mk Entry'): bad(f'Intel reading your Local log is enough: {r}')
        ev("() => { here(S.E); itRpSendSave(false); }"); more(f'#mkd [data-sys-go="{F}"]'); cl('.ctx-menu [data-it-rp-go="eve"]'); nap(150); cl('body > .it-rp-note [data-it-rp-on]'); nap(150)
        if not ev("() => itRpSendOn()") or ev("() => SENT.length"): bad("the note's button works from a dossier")
        ev("() => document.getElementById('mkd').remove()"); shut()

    if 'names' in parts:
        ev("() => { switchTab('group'); const d = document.createElement('div'); d.id = 'mkd'; d.innerHTML = sysGoHtml(S.F, 'Mk Far') + ' ' + sysGoHtml(S.OFF, 'Mk Off') + ' ' + sysGoHtml(S.A, 'Mk Ours'); document.getElementById('tabGroup').prepend(d); }"); nap(80)
        DIS = "() => [...document.querySelectorAll('#mkd button')].map(b => b.getAttribute('aria-disabled'))"
        if ev(DIS) != ['false', 'true', 'false']: bad(f'which names can be pressed: {ev(DIS)}')
        cl(f'#mkd [data-sys-go="{OFF}"]', force=True); nap(80)
        if ev("() => whTabNow()") != 'group' or 'isn’t on this map' not in ev(f"() => document.querySelector('#mkd [data-sys-go=\"{OFF}\"]').title"): bad('a name off the map does nothing, and says why')
        more(f'#mkd [data-sys-go="{OFF}"]')
        if not ev(MENU) or ev(MENU)['nm'] != 'Mk Off': bad(f'and has its menu: {ev(MENU)}')
        elif phone and ev("() => { const m = document.querySelector('.ctx-menu').getBoundingClientRect(); return m.left < 0 || m.right > innerWidth || m.bottom > innerHeight; }"): bad('the menu on the screen')
        shut(); ev('(id) => { whAddSys(id, Date.now()); whSave(); whPaint(); }', OFF); a = ev(DIS); ev('(id) => { whRemoveSys(id); whPaint(); }', OFF); c = ev(DIS); ev("() => { shConnect = () => {}; shSwitch('mk1'); }"); d = ev(DIS); ev("() => shSwitch('')")
        if a != ['false'] * 3 or c != ['false', 'true', 'false'] or d != ['false', 'true', 'true'] or ev(DIS) != c: bad(f'the names follow the map in front, no redraw: {a} {c} {d}')
        cl(f'#mkd [data-sys-go="{A}"]'); nap(300)
        if ev("() => [whTabNow(), whFocus()]") != ['wh', A]: bad('a J-space name on the map opens Wormholes on it')
        ev("() => switchTab('group')"); cl(f'#mkd [data-sys-go="{F}"]'); nap(400)
        if not ev(CENTERED, F): bad('a k-space name opens Intel on it')
        L = ev("""() => { const f = (n) => { const b = document.createElement('button'); b.dataset.itFsys = n; document.body.append(b); itGrpMenu(b, document.body, 20, 20); const t = [...document.querySelectorAll('.ctx-menu button')].map(x => x.textContent); ctxMenuClose(false); b.remove(); return t; }; return [f('Mk Far'), f(whName(S.A)), f(whName(S.OFF))]; }""")
        if [('Show on the map' in x) for x in L] != [True, True, False] or L[0][1] != 'Show on the map' or len(L[0]) != 3: bad(f"Near You's and the Feed's menu: {L}")
        ev("""() => { switchTab('intel'); const sp = document.createElement('div'); sp.id = 'mksp'; sp.style.height = '3000px'; document.getElementById('intelPanel').append(sp); scrollTo(0, 2600); sysShow(S.E); }"""); nap(200)
        if not ev(CENTERED, E): bad(f'the map comes into view when the page was scrolled past it: {ev("() => itm.box.getBoundingClientRect().top")}')
        if phone:
            ev("() => { document.getElementById('mksp').remove(); itNearShown = () => !!it.set.nearShown; it.set.nearShown = true; sysShow(S.F); }")
            if ev("() => it.set.nearShown"): bad('a phone: Near You goes, it covers the map')
    ctx.close()
    return out, errs

MUTANTS = [
    ('a pick on Intel leaves Paths to you on', "  if(itMapEf().view === 'paths') itMapFilterSet('paths');", "", ('go',)),
    ('Esc only inside the list', "(a && a !== document.body && !el.contains(a))) return;", "!el.contains(a)) return;", ('menu',)),
    ('a note lost to another pencil', "else if(ed){ fvNoteKeep(); fv.edit =", "else if(ed){ fv.edit =", ('list',)),
    ('a note lost to a menu', "saved\n  fvNoteKeep();\n", "saved\n", ('list',)),
    ("a phone in a wormhole: a kept system's buttons gone", "if(itRpTouch() && !act && !W.hops.length)", "if(itRpTouch() && !W.hops.length)", ('add',), True),
    ('a note lost to a press outside', "  fvNoteKeep(); fv.list = fvKept();", "  fv.list = fvKept();", ('list',)),
    ('the names never come', "itLoadNames().then(() => fvPaint(), () => {});", "itLoadNames();", ('store',)),
    ('a full storage not said', "catch(e){ fvSay(withCode('Favorites not", "catch(e){ (withCode('Favorites not", ('store',)),
    ('J-space rows never dimmed', "function sysShowable(id){ return whIsJ(id) ? !!whState().st.sys[id] :", "function sysShowable(id){ return whIsJ(id) ? true :", ('go',)),
    ('an open list ignores the map', "  fvPaint();\n}\n// ---- the menu of a system away", "}\n// ---- the menu of a system away", ('go',)),
    ('the names never follow the map', "  if(k !== fv.goKey){ fv.goKey = k;", "  if(false){", ('names',)),
    ('added without saving', "  const ok = fvSave(); fvPaint(); return ok;", "  const ok = true; fvPaint(); return ok;", ('add',)),
    ('no cap', "else if(fvKept().length >= FV_MAX)", "else if(false)", ('add',)),
    ('doubles kept', "&& !seen.has(f.id) && seen.add(f.id)", "", ('store',)),
    ('a note as HTML', '`<span class="fv-n">${escapeHtml(n)}</span>`', '`<span class="fv-n">${n}</span>`', ('store',)),
    ("another tab's change not read", "if(e.key === FV_KEY){ fvRead();", "if(e.key === FV_KEY){", ('store',)),
    ('the star forgets the row', "if(fv.box) fv.gone.add(id); else fv.list", "fv.list", ('list',)),
    ('Esc in a note shuts the list', "if(fv.edit) fvEditEnd(); else fvShut(true);\n    }};", "fvShut(true);\n    }};", ('list',)),
    ('the star hidden on an empty map', "for(const b of rail.querySelectorAll('[data-wh-rp]')) if", "for(const b of rail.querySelectorAll('button')) if", ('list',)),
    ('hidden buttons shown', ".it-map-rail button[hidden]{display:none;}", "", ('list',)),
    ('the list grows out of the box', "max-height:60%; padding:10px 6px 8px 12px;", "padding:10px 6px 8px 12px;", ('list',)),
    ('the list closes under its own menu', "!(e.target.closest && e.target.closest('.it-rp-menu'))", "true", ('menu',)),
    ('a send leaves the list open', "ctxMenuClose(false); fvShut();\n", "ctxMenuClose(false);\n", ('menu',)),
    ('a row has no menu', "'button[data-sys-go], .fv-r[data-fv-r], .it-rp-search", "'button[data-sys-go], .it-rp-search", ('menu',)),
    ("Home's item not Intel's", "itHoAct(home ? 'off' : 'set', id)", "itHoAct('off', id)", ('menu',)),
    ('a right-click picks a suggestion', "if(e.button !== 0 || e.ctrlKey){ e.preventDefault(); return; }", "", ('search',)),
    ('the suggestions gone under their menu (143)', "!(o.held && o.held())", "true", ('search',)),
    ('Shift+F10 on the last pick', "if(li){ e.preventDefault(); const r = li.getBoundingClientRect(); sysMenuAt(li, r.left + 20, r.bottom); return; }", "", ('search',)),
    ('Send on before the place is known', "const no = live ? itHereWhy() : '',", "const no = '',", ('here',)),
    ('EVE never asked', "(whTabNow() === 'intel' || itHere.on)", "whTabNow() === 'intel'", ('here',)),
    ('asked for good', "itHereAsk(false);   // 139: where you are", "   // 139: where you are", ('here',)),
    ('an old reading counts', "&& Date.now() - L.seen < IT_HERE_MS", "", ('here',)),
    ('no answer, no word', "return itHere.late ? 'EVE didn’t say", "return false ? 'EVE didn’t say", ('here',)),
    ('the note on a hidden map', "t === 'intel' ? 'it' : 'pg'; }", "'it'; }", ('here',)),
    ("the page note's buttons dead", "el.addEventListener('click', itRpClick); }", "}", ('here',)),
    ('Show on the map for a system it can\'t show', "typeof r === 'number' && sysShowable(r) ?", "typeof r === 'number' ?", ('names',)),
    ('the page not scrolled to the map', "if(r.top < 0 || r.bottom > innerHeight) el.scrollIntoView", "if(false) el.scrollIntoView", ('names',)),
    ('a phone: Near You over the system', "if(itMapPhone() && itNearShown()) itNearToggle(false);", "", ('names',), True),
    ('a phone: no hold', "if(sysMenuOf(e.target)) itGrpHoldStart(e, document);", "", ('menu',), True),
    ('a phone: rows too small', "button.fv-go, .fv-r button.sh-ico, .fv-f input, .fv-f button{min-height:44px;}", "", ('list',), True),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(); only = tuple(a[2:] for a in sys.argv[1:] if a.startswith('--') and a[2:] in ALL) or ALL
        for phone in () if os.environ.get('FV_ONLY') else (False, True):   # FV_ONLY=<words>: only the mutants whose name has them
            out, errs = cases(b, HTML, only, phone)
            for o in out: check(False, o)
            check(not out, f'{"390 px" if phone else "1440 px"}: ' + ', '.join(only))
            check(not errs, f'no page errors {errs[:3]}')
        for name, old, new, parts, *ph in ([] if os.environ.get('FV_FAST') or only != ALL else MUTANTS):
            if os.environ.get('FV_ONLY') and os.environ['FV_ONLY'] not in name: continue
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
