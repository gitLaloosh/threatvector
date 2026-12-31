"""The Wormholes tab: a connection's type with one press, in its menu; each side's ID box; the ship size from the type; wider spacing with snapping on by
default (build queue 141; roadmap/conn-type-picker-plan.md, mockup Claude outputs/connection_menu_mockup.html). The owner: "we need the ability to set the
type of a connection with a click ... no drop down", "looks like two options are selected for j101524", "add 50% if that's ok".

CCP's systems from the page's own table; IDs made up; no network. At 1440 and 390 px where a press or a size matters. Checks:
  * read (B1, B2): a type saved with no ID gives Mass its type, the default life, the hover card's line, the list row's type and Routes' hover; a scanned ID
    never matches that end; an import (B3) keeps it unless theirs is newer;
  * codes (D2): for all 91 pairs of kinds of system, the codes worked out here from the page's data blocks; at most 6 a pair; what is said when there are none;
  * press (D3, D4, D7): a code sets both sides, K162 alone then the far code, the picked one clears both; IDs and an end's gone mark kept; an old single type
    goes; read back the same after a reload; only the picked chips filled, "static" on exactly the statics; an odd type shows and can be cleared;
  * id (D8, D9): saved on Enter, on leaving, with a press of a type and when the menu closes; a wrong one refused; an old single ID never written by opening
    and closing; another member's newer ID stays; a half-typed one, the scroll and the focus survive a redraw; a map switch closes the menu first;
  * ro (D10): a Viewer changes and sends nothing; a member's press sends the two ends;
  * size (D11): each step of the mass per jump, one you set wins, a C13 with no type S; nothing stored; the words in the menu and the hover card;
  * list (D13, D15): the pencil with one row only, the menu beside the list, the focus back on it; a system's menu opens on its first status;
  * map (D16 to D18): 216 on the grid, 225 off it; the direction judged on the old spacing; snapping on with nothing stored;
  * mutants; no page errors.
"""
import sys, os, re, json, tempfile
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails += 1

def block(name): return json.JSONDecoder().raw_decode(PAGE, PAGE.index('const ' + name + ' = ') + len('const ' + name + ' = '))[0]
TYPE, LIFE, FROM = block('IT_WH_TYPE'), block('IT_WH_LIFE'), block('IT_WH_FROM')['from']
KINDS = ['c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'th', 'c13', 'dr', 'po', 'hs', 'ls', 'ns']
def known(f, t): return {c for c in LIFE if TYPE[c] == t and {f, f + 's'} & set(FROM.get(c, '').split())}
def guess(f, t): return {c for c in LIFE if (TYPE[c] == '?' and {f, f + 's'} & set(FROM.get(c, '').split())) or (TYPE[c] == t and f != t and not FROM.get(c))}

SEED = """() => { const T = whTable(), id = (n) => T.ids[T.names.indexOf(n)]; localStorage.clear(); switchTab('wh'); const by = {};
  for(const i of T.ids){ const k = whTyRowOf(i); (by[k] = by[k] || []).push(i); } for(const i of itGraphGet().ids){ const k = whTyRowOf(i); if(k) (by[k] = by[k] || []).push(i); }
  const p = {A: id('J100956'), C: id('J154735'), E: id('J124046'), H: by.hs[0], X: by.c13[0]}, t = Date.now() - 3600e3; whAddSys(p.A, t); for(const k of 'CEHX') whAddSys(p[k], t);
  for(const k of 'CE') whAddLink(p.A, p[k], t); whAddLink(p.C, p.H, t); whAddLink(p.C, p.X, t); whS.last = p.A; whSave(); whS.drawKey = ''; whPaint(true); window.BY = by; return p; }"""
LN = "([a, b]) => { const l = whLinkOf(a, b), e = (n) => whEnd(l, n) || {}; return [e(a).sig || '', e(a).type || '', e(b).sig || '', e(b).type || '', l.type || '', l.size || '', l.life || '']; }"
OPEN = "([a, b]) => { whMenuClose(false); whLnMenuOpen(whLinkOf(a, b), 4, 4); }"
CHIPS = """() => [...document.querySelectorAll('.wh-smenu [data-wh-ct]')].map(b => { const s = getComputedStyle(b).backgroundColor; return {k: b.dataset.whCt, on: b.getAttribute('aria-pressed') === 'true', fill: !/, 0\\)$|transparent/.test(s), st: !!b.querySelector('i'), dim: b.classList.contains('dim')}; })"""
def ct(n, c): return f'.wh-smenu [data-wh-ct="{n}:{c}"]'
def sg(n): return f'.wh-smenu [data-wh-sig="{n}"]'

def start(b, html, w, errs):
    touch = w < 600
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 844 if touch else 1000}, has_touch=touch, is_mobile=touch)
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('file:') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + html); pg.wait_for_timeout(300); p = pg.evaluate(SEED); pg.wait_for_timeout(200)
    return ctx, pg, p

def cases(b, html, parts=('read', 'codes', 'press', 'id', 'ro', 'size', 'list', 'map')):
    out, errs = [], []
    for w in (1440, 390):
        ctx, pg, p = start(b, html, w, errs); ev = pg.evaluate; A, C, E, H, X = (p[k] for k in 'ACEHX')
        def ok(c, m):
            if not c: out.append(f'{w}px: {m}')
        msg = lambda: ev("document.querySelector('.wh-msg').textContent")
        if 'read' in parts and w > 600:
            r = ev("""([a, c]) => { const l = whLinkOf(a, c); whEndSet(l, a, '', 'N766'); const k = whLinkKey(a, c), m = {l, L: whLifeOf(l), sz: whSizeOf(l)}, d = document.createElement('div'); d.innerHTML = whLnCardHtml(m); whSelect(a); whPnSet('sum');
              const row = document.querySelector(`#whPnSum [data-wh-l="cn"][data-wh-lr="${k}"]`);
              return [hmLinkType(l).code, (whLifeDflt(l) || {}).code || '', d.textContent, row.querySelector('.wh-lty') && row.querySelector('.wh-lty').textContent, row.title, whRtTip({a, b: c, kind: 'hole', l}), whLinkBySig(a, 'ABC-123') === null]; }""", [A, C])
            ok(r[0] == 'N766' and r[1] == 'lt16h', f'a type with no ID: Mass and the default life read it: {r[:2]}')
            ok('In J100956N766' in r[2] and 'default: from N766' in r[2], f'the hover card names it: {r[2]!r}')
            ok(r[3] == 'N766' and 'this side N766' in r[4] and 'no ID this side' in r[4], f'the list row and its hover: {r[3:5]}')
            ok(' · N766 · ' in r[5], f'the Routes panel\'s hover: {r[5]!r}')
            ok(r[6], 'a scanned ID must not match an end with no ID')
            r = ev("""([a, c]) => { const l = whLinkOf(a, c), rd = (u) => ({sys: [], sigs: {}, sk: {}, links: [{a, b: c, t: l.t, u, seen: l.seen, sig: '', type: '', life: '', mass: '', size: '', ends: {[a]: {sig: '', type: 'L005'}}}]});
              whChainMerge(rd(l.u - 1), true); const x = whEnd(l, a).type; whChainMerge(rd(l.u + 1), true); return [x, whEnd(l, a).type]; }""", [A, C])
            ok(r == ['N766', 'L005'], f'an import keeps a type with no ID unless theirs is newer: {r}')
        if 'codes' in parts and w > 600:
            got = ev("""(K) => { const o = {}; for(const f of K) for(const t of K){ const a = BY[f][0], b = BY[t].find(x => x !== a) || a, L = whTyOut({a, b}, a); o[f + '-' + t] = L.map(x => [x[0], !!x[2].st, !!x[2].dim, whStcOf(a).codes.split(' ').includes(x[0])]); } return o; }""", KINDS)
            bad, most, none = [], 0, 0
            for i, f in enumerate(KINDS):
                for t in KINDS[i:]:
                    n = 0
                    for x, y in {(f, t), (t, f)}:
                        g = got[f'{x}-{y}']; want = known(x, y) | guess(x, y); n += len(g)
                        if {c[0] for c in g} != want or len(g) != len(want): bad.append((x, y, sorted(c[0] for c in g), sorted(want)))
                        if any(c[1] != (c[3] and c[0] in known(x, y)) or (c[0] in guess(x, y) and not c[2]) or (c[1] and c[2]) for c in g): bad.append((x, y, 'static or faded', g))
                    most = max(most, n); none += not (known(f, t) or known(t, f))
            ok(not bad, f'the codes that lead from one side to the other: {bad[:2]}'); ok(most <= 6, f'at most 6 codes a pair, both sides: {most}'); ok(none == 12, f'12 of the 91 pairs have no known type: {none}')
            says = ev("""(P) => P.map(([f, t]) => { const a = BY[f][0], b = BY[t].find(x => x !== a) || a, d = document.createElement('div'); d.innerHTML = whLnTysHtml({a, b, sig: '', type: ''}, false); return [d.textContent, d.querySelectorAll('[data-wh-ct$=":K162"]').length]; })""", [['th', 'th'], ['c2', 'c4']])
            ok('No known type joins these two.' in says[0][0] and says[0][1] == 2 and 'No known type' not in says[1][0], f'a pair with no type says so and keeps K162: {says}')
            r = ev("(a) => { const d = document.createElement('div'), o = window.whTyRowOf; window.whTyRowOf = (i) => i === a ? '' : o(i); try{ d.innerHTML = whLnTysHtml({a, b: BY.c2[1], sig: '', type: ''}, false); }finally{ window.whTyRowOf = o; } return d.textContent; }", A)
            ok('The class of one side isn’t known' in r, f'a class not known is said: {r!r}')
        if 'press' in parts:
            ev(OPEN, [A, C]); m = ev("(() => { const r = document.querySelector('.wh-smenu').getBoundingClientRect(), b = document.querySelector('.wh-box').getBoundingClientRect(); return [r.width, r.left >= b.left, r.right <= b.right, document.documentElement.scrollWidth <= innerWidth, document.querySelector('.wh-smenu').scrollWidth <= document.querySelector('.wh-smenu').clientWidth]; })()")
            ok(320 <= m[0] <= 332 and all(m[1:]), f'the menu 330 px wide, inside the map, nothing sideways: {m}')
            if w < 600: ok(min(ev("[...document.querySelectorAll('.wh-smenu button.wh-sc, .wh-smenu input')].map(b => b.getBoundingClientRect().height)")) >= 43.5, 'types and ID boxes 44 px on a phone')
            ev("([a, c]) => { const l = whLinkOf(a, c); l.type = 'H900'; whEndSet(l, a, 'ABC-123', ''); whEndGone(l, a, 5); whEndSet(l, c, 'QRS-210', ''); whLnRedraw(); }", [A, C])
            pg.click(ct(A, 'N766')); r = ev(LN, [A, C]); ok(r[:5] == ['ABC-123', 'N766', 'QRS-210', 'K162', ''], f'a code sets both sides, keeps the IDs, drops the old single type: {r}')
            ok(ev("([a, c]) => whEnd(whLinkOf(a, c), a).gone", [A, C]) == 5, 'the gone mark stays with the ID'); ok(ev("document.activeElement.dataset.whCt") == f'{A}:N766', 'the focus stays on the pressed type')
            pg.mouse.move(2, 2); g = ev(CHIPS); ok(sorted(x['k'] for x in g if x['fill']) == sorted([f'{A}:N766', f'{C}:K162']) == sorted(x['k'] for x in g if x['on']), f'only the two picked are filled: {[x for x in g if x["fill"] or x["on"]]}')
            st = ev("(P) => P.flatMap(n => whStcOf(n).codes.split(' ').map(c => n + ':' + c))", [A, C]); ok([x['k'] for x in g if x['st']] and all(x['st'] == (x['k'] in st) for x in g), f'"static" on the statics only: {[x["k"] for x in g if x["st"]]} of {st}')
            pg.click(ct(C, 'K162')); r = ev(LN, [A, C]); ok(r[1] == r[3] == '' and r[0] == 'ABC-123' and 'type not set' in msg(), f'the picked one again clears both: {r}, {msg()!r}')
            pg.mouse.move(2, 2); g = [x['k'] for x in ev(CHIPS) if x['fill']]; ok(not g, f'nothing picked: nothing filled, a static neither: {g}')
            pg.click(ct(A, 'K162')); r = ev(LN, [A, C]); ok(r[1] == 'K162' and r[3] == '' and 'Pick what it is in J154735' in msg(), f'K162 alone: {r}, {msg()!r}')
            pg.click(ct(C, 'M001')); r = ev(LN, [A, C]); ok(r[1] == 'K162' and r[3] == 'M001', f'then the far code: {r}')
            pg.click(ct(A, 'N766')); pg.click(ct(A, 'K162')); r = ev(LN, [A, C]); ok(r[1] == 'K162' and r[3] == '', f'K162 over a code: the far side is asked again: {r}'); pg.click(ct(C, 'M001'))
            pg.keyboard.press('Escape'); r = ev("([a, c]) => { whS.ends = whEndRead(whRead()); const l = whLinkOf(a, c); return [whTyAt(l, a), whTyAt(l, c), JSON.parse(localStorage.getItem('tvWhEnds')).links[whLinkKey(a, c)]]; }", [A, C])
            ok(r[0] == 'K162' and r[1] == 'M001' and r[2][str(A)]['sig'] == 'ABC-123', f'kept, read back the same: {r}')
            ev("([a, c]) => { whEndSet(whLinkOf(a, c), a, '', 'Z142'); }", [A, C]); ev(OPEN, [A, C]); ok(pg.locator(ct(A, 'Z142') + '[aria-pressed="true"]').count() == 1, 'an odd type already set still shows, picked')
            pg.click(ct(A, 'Z142')); ok(ev(LN, [A, C])[1] == '', 'and a press clears it')
            ev("([a, c]) => { const l = whLinkOf(a, c); delete whS.ends[whLinkKey(a, c)]; l.type = 'M001'; whLnRedraw(); }", [A, C]); g = [x['k'] for x in ev(CHIPS) if x['on']]; ok(g == [f'{C}:M001'], f'an old single type is picked only on the side that can show it: {g}'); ev("([a, c]) => { whLinkOf(a, c).type = ''; }", [A, C])
        if 'id' in parts:
            ev(OPEN, [A, C]); pg.fill(sg(A), 'abc123'); pg.press(sg(A), 'Enter'); ok(ev(LN, [A, C])[0] == 'ABC-123' and pg.input_value(sg(A)) == 'ABC-123', 'Enter saves an ID, its dash put in')
            pg.fill(sg(C), 'QRS'); pg.focus(sg(A)); ok(ev(LN, [A, C])[2] == 'QRS', 'leaving the box saves it')
            ev("(s) => { const i = document.querySelector(s); i.value = 'QRS-210'; }", sg(C)); ev("(s) => document.querySelector(s).click()", ct(A, 'N766')); ok(ev(LN, [A, C])[1:4] == ['N766', 'QRS-210', 'K162'], f'a press of a type saves it too: {ev(LN, [A, C])}')
            pg.fill(sg(C), '12'); pg.press(sg(C), 'Enter'); ok(ev(LN, [A, C])[2] == 'QRS-210' and pg.get_attribute(sg(C), 'aria-invalid') == 'true' and 'three letters' in msg(), 'a wrong ID is refused, the old one kept')
            ev("(s) => { document.querySelector(s).value = '12X'; }", sg(C)); ev("(s) => document.querySelector(s).click()", ct(A, 'N766')); r = [ev(LN, [A, C])[1:4], pg.get_attribute(sg(C), 'aria-invalid'), pg.input_value(sg(C))]; ok(r == [['', 'QRS-210', ''], 'true', '12X'] and 'three letters' in msg(), f'a wrong ID with a press of a type: the type taken, the ID refused and said: {r}, {msg()!r}'); ev("(s) => document.querySelector(s).click()", ct(A, 'N766'))
            y = ev("(() => { const m = document.querySelector('.wh-smenu'); m.scrollTop = 40; return m.scrollTop; })()"); pg.focus(sg(C)); ev("(s) => { document.querySelector(s).value = 'TU'; const b = document.querySelector('[data-wh-ln=\"mass:reduced\"]'); whLnRedraw('[data-wh-ln=\"mass:reduced\"]'); }", sg(C))
            r = ev("(s) => [document.querySelector(s).value, document.querySelector('.wh-smenu').scrollTop, document.activeElement.dataset.whLn]", sg(C)); ok(r == ['TU', y, 'mass:reduced'], f'a redraw keeps a half-typed ID, the scroll and the focus: {r}, {y}')
            pg.fill(sg(C), 'XYZ'); ev("whMenuClose(false)"); ok(ev(LN, [A, C])[2] == 'XYZ', 'closing the menu saves it')
            ev("([a, e]) => { const l = whLinkOf(a, e); l.sig = 'RZL-429'; l.type = 'H900'; delete whS.ends[whLinkKey(a, e)]; }", [A, E]); ev(OPEN, [A, E])
            ok('RZL-429 H900: side not known' in ev("document.querySelector('.wh-smenu .wh-mh').textContent") and pg.input_value(sg(A)) == pg.input_value(sg(E)) == '', 'an old single ID is said under the heading, in no box')
            tip = ev("([a, e]) => whRtTip({a, b: e, kind: 'hole', l: whLinkOf(a, e)})", [A, E]); ok('H900' in tip, f'an old single type in the Routes hover: {tip!r}')
            ev("whMenuClose(false)"); ok(ev("([a, e]) => whS.ends[whLinkKey(a, e)] === undefined && whLinkOf(a, e).sig === 'RZL-429'", [A, E]), 'opening and closing writes it nowhere')
            ev(OPEN, [A, E]); pg.fill(sg(A), 'ABC'); pg.press(sg(A), 'Enter'); r = ev("document.querySelector('.wh-smenu .wh-mh').textContent"); ok('RZL' not in r, f'a side with its own ID: the old one no longer said: {r!r}')
            ev(OPEN, [A, C]); ev("([a, c]) => whEndSet(whLinkOf(a, c), a, 'NEW-111', 'N766')", [A, C]); ev("whMenuClose(false)"); ok(ev(LN, [A, C])[0] == 'NEW-111', 'an ID changed by someone else while the menu is open stays')
            r = ev("""([a, c]) => { whLnMenuOpen(whLinkOf(a, c), 4, 4); document.querySelector(`[data-wh-sig="${a}"]`).value = 'MIN-222'; sh.maps.__t = {id: '__t', name: 'T', conn: 'off', role: 'member', here: [], who: [], pend: [], page: {st: whBlank(), mk: {}, sg: {v: 1, lazy: false, sort: {k: 'ty', d: 1}, sys: {}}, ends: {}, bm: {}}};
              const c0 = window.shConnect, m0 = window.shMap; window.shConnect = async () => {}; window.shMap = () => sh.maps.__t; shSwitch('__t'); const open = !document.querySelector('.wh-smenu').hidden; window.shMap = m0; shSwitch(''); window.shConnect = c0; delete sh.maps.__t; return [open, whEnd(whLinkOf(a, c), a).sig]; }""", [A, C])
            ok(r == [False, 'MIN-222'], f'switching maps closes the menu and saves on the map it was opened on: {r}')
        if 'ro' in parts and w > 600:
            r = ev("""([a, c]) => { const sent = [], q = window.shQueue, l = whLinkOf(a, c); delete whS.ends[whLinkKey(a, c)]; window.shQueue = (m, ops) => sent.push(...ops);
              const m = sh.maps.__r = {id: '__r', conn: 'live', why: '', role: 'viewer', name: 'T', here: [], who: [], pend: []}; m.shown = shToWire(whS); sh.front = '__r'; const o = [];
              whLnMenuOpen(l, 4, 4); const b = () => document.querySelector(`[data-wh-ct="${a}:N766"]`); o.push(b().getAttribute('aria-disabled'), document.querySelector('[data-wh-sig]').disabled); b().click(); o.push(whTyAt(l, a), sent.length);
              m.role = 'member'; whLnRedraw(); b().click(); o.push(whTyAt(l, a), sent.filter(x => x.op === 'end').length); whMenuClose(false); sh.front = null; delete sh.maps.__r; window.shQueue = q; return o; }""", [A, C])
            ok(r == ['true', True, '', 0, 'N766', 2], f'a Viewer changes and sends nothing, a member sends both ends: {r}')
        if 'size' in parts and w > 600:
            r = ev("""([a, c, x]) => { const l = whLinkOf(a, c), k = whLinkOf(c, x), o = {}; for(const t of Object.keys(IT_WH_LIFE)){ whS.ends[whLinkKey(a, c)] = {[a]: {sig: '', type: t}}; o[t] = whSizeOf(l).size; }
              const none = whSizeOf(k), stored = l.size; l.size = 'small'; whEndSet(l, a, '', 'N766'); const mine = whSizeOf(l); l.size = ''; whLnMenuOpen(l, 4, 4); const m = document.querySelector('.wh-smenu'); return {o, none, stored, mine, txt: m.textContent, df: [...m.querySelectorAll('[data-df]')].map(b => b.dataset.whLn), press: m.querySelectorAll('[data-wh-ln^="size:"][aria-pressed="true"]').length}; }""", [A, C, X])
            want = {c: 'small' if v[2] <= 5000 else 'medium' if v[2] <= 62000 else 'large' if v[2] < 1000000 else 'xl' for c, v in LIFE.items()}
            ok(r['o'] == want, f'the size each type gives: {[c for c in want if r["o"].get(c) != want[c]][:5]}'); ok(not r['stored'] and r['mine'] == {'size': 'small', 'dflt': False}, f'never stored, one you set wins: {r["stored"]!r}, {r["mine"]}')
            ok(r['none'] == {'size': 'small', 'dflt': True}, f'a C13 with no type: small: {r["none"]}'); ok('Ship size · L from N766' in r['txt'] and 'Life · < 16 h from N766' in r['txt'] and r['df'] == ['size:large'] and r['press'] == 0, f'the menu says both come from the type: {r["df"]}, {r["txt"]!r}')
        if 'list' in parts:
            ev("(a) => { whMenuClose(false); whSelect(a); whPnSet('sum'); }", A); pg.wait_for_timeout(100); pen = '#whPnSum [data-wh-la="edit"][data-wh-l="cn"]'; k = ev("([a, c]) => whLinkKey(a, c)", [A, C]); row = f'#whPnSum [data-wh-l="cn"][data-wh-lr="{k}"] .id'
            ev("(s) => document.querySelector(s).scrollIntoView({block: 'center'})", row); pg.click(row); pg.wait_for_timeout(80); pg.click(pen); pg.wait_for_timeout(120)
            r = ev("(k) => { const m = document.querySelector('.wh-smenu').getBoundingClientRect(), p = document.querySelector('#whPnSum').getBoundingClientRect(); return [whS.lnMenu === k, m.left >= p.right || innerWidth < 600, m.right <= innerWidth]; }", k); ok(all(r), f'the pencil opens this connection\'s menu beside the list: {r}')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(80); ok(ev("(s) => document.activeElement === document.querySelector(s)", pen), 'closing it gives the focus back to the pencil')
            ev("(a) => { whPnSet(''); whMenuOpen(a, 10, 10); }", A); ok(ev("document.activeElement.dataset.whM") == 'st:home', 'a system\'s menu opens on its first status, not the copy icon')
            if w < 600: ok(min(ev("(() => { const r = document.querySelector('.wh-smenu [data-wh-m=\"copy\"]').getBoundingClientRect(); return [r.width, r.height]; })()")) >= 43.5, 'the copy icon 44 px on a phone')
            ev("whMenuClose(false)")
        if 'map' in parts and w > 600:
            r = ev("""() => { const o = []; localStorage.removeItem('tvWhSnap'); whSnapV = undefined; o.push(whSnapOn()); const at = () => { whS.st.pos = {}; whS.M.dir = 'lr'; const P = whPlaces(false), xs = [...new Set([...P.values()].map(p => p.x))].sort((a, b) => a - b); return xs[1] - xs[0]; };
              o.push(at()); whSnapSet(false); o.push(at()); localStorage.setItem('tvWhSnap', 'false'); whSnapV = undefined; o.push(whSnapOn()); whSnapSet(true);
              const f = window.whFree, dir = (w) => { window.whFree = () => ({w, h: 500, l: 0, t: 0, r: w, b: 500}); whS.M.dir = 'lr'; whS.M.dirNew = false; const d = whTreeDir({maxd: 4, rows: 3}, false); window.whFree = f; return d; }; o.push([400, 560, 800, 1100].map(dir).join()); return o; }""")
            # by hand, the spacing before 141 (150 x 64, 130 x 84): 4 steps and a 112 x 48 box are 712 x 176 left to right, 372 x 384 top to bottom; 40 px of margin, 500 high
            want = ','.join('tb' if min((x - 40) / 372, 460 / 384) >= 1.25 * min((x - 40) / 712, 460 / 176) else 'lr' for x in (400, 560, 800, 1100))
            ok(r[:4] == [True, 216, 225, False], f'snapping on with nothing stored, 216 on the grid, 225 off it, a stored false stays off: {r[:4]}'); ok(r[4] == want and 'lr' in want and 'tb' in want, f'the direction as before the wider spacing: {r[4]}, want {want}')
        ctx.close()
    return out, errs

MUTANTS = [
    ('a type with no ID ignored', "function whTyAt(l, n){ const s = whSideAt(l, n);", "function whTyAt(l, n){ const s = whSide(l, n);", ('read',)),
    ('the hover card without it', "function whSideTxt(l, n){ const sd = whSideAt(l, n);", "function whSideTxt(l, n){ const sd = whSide(l, n);", ('read',)),
    ('a scanned ID matching an end with no ID', "function whSide(l, n){ const e = whEnd(l, n); return e && e.sig ?", "function whSide(l, n){ const e = whEnd(l, n); return e && (e.sig || e.type) ?", ('read',)),
    ('Routes without it', ": ty ? ` · ${ty}` : '', l = h.l;", ": '', l = h.l;", ('read',)),
    ('an import over a type with no ID', "if(!cur || !(cur.sig || cur.type) || newer) whEndSet", "if(!cur || !cur.sig || newer) whEndSet", ('read',)),
    ('codes that lead elsewhere', "if(has && to === t){", "if(has){", ('codes',)),
    ('the Pochven codes left out', "    else if((has && to === '?') ||", "    else if(false && (has && to === '?') ||", ('codes',)),
    ('nothing said when no type joins them', "'No known type joins these two.'", "''", ('codes',)),
    ('only the pressed side set', "whEndTy(l, n, on ? '' : c); whEndTy(l, o, on ? '' : c !== 'K162' ? 'K162' : ot === 'K162' ? '' : ot);", "whEndTy(l, n, on ? '' : c);", ('press',)),
    ('the picked one not clearing', "on = whTyPick(l, n) === c, ot", "on = false, ot", ('press',)),
    ('the gone mark dropped', "if(g && whEnd(l, n)) whEnd(l, n).gone = g; }", "}", ('press',)),
    ('the old single type kept', "ot === 'K162' ? '' : ot); l.type = '';", "ot === 'K162' ? '' : ot);", ('press',)),
    ('a static filled', "['wh-sc wh-ty-wd',", "[o.st ? 'wh-sc' : 'wh-sc wh-ty-wd',", ('press',)),
    ('an odd type hidden', "? L.concat([[pick, 'out', {less: true}]]) : L;", "? L : L;", ('press',)),
    ('an old type on both sides', "fits(n, o) && !fits(o, n) ? t : '';", "true ? t : '';", ('press',)),
    ('Enter not saving', "{ ev.preventDefault(); whLnSig(a); }   // 141", "{ ev.preventDefault(); }", ('id',)),
    ('not saved on closing', "  if(whS.lnMenu) whLnSigs();   // 141 (D8): before it goes\n", "", ('id',)),
    ('not saved by a press of a type', "  const bad = !whLnSigs(), o = l.a === n", "  const bad = false, o = l.a === n", ('id',)),
    ('a wrong ID taken', "if(v !== i.defaultValue && v && !WH_SIGP_RX.test(v)){", "if(false){", ('id',)),
    ('an unchanged box written', "i.value = v; if(v === i.defaultValue) return true;\n", "i.value = v;\n", ('id',)),
    ('an old ID put in the boxes', "value=\"${escapeHtml(e && e.sig ? e.sig : '')}\" placeholder=\"Sig ID\"", "value=\"${escapeHtml(e && e.sig ? e.sig : l.sig)}\" placeholder=\"Sig ID\"", ('id',)),
    ('a half-typed ID lost', "if(i) i.value = v; }\n", "}\n", ('id',)),
    ('a wrong ID not said after a type', "  if(bad) whLnSigs();", "", ('id',)),
    ('the old ID still said', "if(old && !(old.textContent = whLnOldTxt(l))) old.remove();", "", ('id',)),
    ('the Routes hover without an old single type', "ty = whTyAt(h.l, h.a), id", "ty = e.type, id", ('id',)),
    ('the menu left open over a map switch', "  if(S.el) whMenuClose(false);   // 141: a menu", "  // 141: a menu", ('id',)),
    ('a Viewer pressing', "  if(b.getAttribute('aria-disabled') === 'true'){ whMsg(shRoText(shFront()), true); return; }\n  const bad", "  const bad", ('ro',)),
    ('cruisers as battleships', "j <= 62000 ? 'medium'", "j <= 6200 ? 'medium'", ('size',)),
    ('the type over your own size', "const t = l.size ? '' : whLnCode(l), z = whTySize(t); return l.size ?", "const t = whLnCode(l), z = whTySize(t); return l.size && !z ?", ('size',)),
    ('no underline', "o.df && o.df === v ? ' data-df' : ''", "''", ('size',)),
    ('the focus not back on the pencil', "4); whS.lnBack = true;", "4);", ('list',)),
    ('the menu over the list', "return x <= W - w ? 'r' :", "return x <= W - w ? 'o' :", ('list',)),
    ('the focus on the copy icon', "m.querySelector('.wh-mg [data-wh-m]')", "m.querySelector('[data-wh-m]')", ('list',)),
    ('snapping off by default', "localStorage.getItem(WH_SNAP_KEY) || 'true'", "localStorage.getItem(WH_SNAP_KEY) || 'false'", ('map',)),
    ('the old spacing', "WH_SP_GRID = {lr: {c: 216,", "WH_SP_GRID = {lr: {c: 144,", ('map',)),
    ('the old spacing off the grid', "lr: {c: 225,", "lr: {c: 150,", ('map',)),
    ('the direction by the new spacing', "const sp = WH_SP_FIT[d], w", "const sp = whSp(d), w", ('map',)),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        out, errs = cases(b, HTML)
        for o in out: check(False, o)
        check(not out, 'a type with one press, the ID boxes, a Viewer, the size from the type, the pencil, the wider map (1440 and 390 px)')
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
