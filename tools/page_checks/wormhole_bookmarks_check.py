"""A system's bookmarks on the Wormholes map (build queue 111; Project doc roadmap/wh-bookmarks-plan.md, mockup Claude outputs/bookmark_chips_mockup.html;
the owner: "we'd want statics to be called out distinctly still", "how about showing the bookmarks on hover?", "i dont want a +1, i want to see the
statics", "Shared on the map", "The selected system", "24 hours (Recommended)").

    python3 -I tools/page_checks/wormhole_bookmarks_check.py [index.html] [--no-mutants]   -> 'FAILURES: N' (must be 0)

Systems from CCP's data by class and statics; made-up signatures and folder. Canvas text and boxes are read from what the map asked to draw.
Checks (the plan's section 13):
  1  reading: the owner's convention (made-up letters): the way home ("*"), a "*bounce" and a line with no class or type left out; dates and folder
     ignored; C1-3 / NULL / Low / a whole ID / a type alone read; a label's other text never kept;
     after a "." the letters may stand anywhere (".2 C3 QRB"), without one only first ("C5 POS" is no hole); a list with nothing to read is
     answered, other text left alone (LESSON #201);
  2  statics: a C2 with A239 and D382: the Low and the first D382 are the statics, the second D382 is another hole; a hole with no type leading
     where a static leads is that static;
  3  the tab: "+4" on the card's top edge; a connection end "GIM" makes it "+3", a scan that names it "+3" too; at 0 no tab; the bookmarked statics
     outlined; the hover card and the panel say where a mapped one goes;
  4  a Probe Scanner paste still goes to Signatures, a mixed one too;
  5  Ctrl+Z puts the paste before back, with its own time; the trash button asks, removes, and Ctrl+Z restores; removing the system removes them;
  6  every static shown: for every system in CCP's data with statics, locked, all of them drawn and none reaching the lock; no arrow;
  7  stored in tvWhBms only ({v, sys: {id: {t, rows}}}); a page with nothing stored, or nonsense, loads; a reload keeps them;
  8  text from outside: a label with markup never reaches the page;
  9  390 px: the panel lists them, the trash button 44 px, no sideways scroll; the toast doesn't name Ctrl+Z;
  10 where a paste goes: the selected system, else the one you're in; neither: asks, nothing changed; another than yours: says so;
  11 24 hours: an older list isn't read, drawn or listed; one that passes them while the map is open goes at the next tick;
  12 on a shared map (the real server under node, shared_map_check's bridge): one member's paste shows for another, also a k-space system's; the
     other's paste replaces it; the trash button clears it for both; a Viewer's paste is refused in one line, nothing sent; an undo keeps the
     time; only letters, a destination and a type are sent; a copy kept by an older page asks for the whole map; today's page (main's, made from
     this one) beside it keeps working; your own map's bookmarks stay yours;
  mutants for each; no page errors.
"""
import sys, os, re, json, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from playwright.sync_api import sync_playwright
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg, flush=True)
    if not ok: fails += 1

PASTE = '\n'.join(['* ARK home\tCHAIN\t2026.12.15 10:00', '*bounce\tCHAIN\t', '.2 BEX Low A239\tCHAIN\t2026.12.15 10:00', '.2 COL-117 C2 D382\tCHAIN\t', '.2 DUV C2 D382\tCHAIN\t',
                   '.2 FAY C1-3 K162\tCHAIN\t', '.2 GIM C4-5 K162 eol\tCHAIN\t', '.2 HOP NULL K162\tCHAIN\t', 'JIB\tCHAIN\t', 'safe spot 1\tCHAIN\t'])
MIXED = '\n'.join([' * HOME\tCHAIN\t2026.12.17 06:11', ' *bounce\tCHAIN\t2026.12.17 06:35', '*bounce\tCHAIN\t2026.12.17 06:28', '.2 C3 QRB\tCHAIN\t2026.12.17 06:25', '.2 C5 JUX\tCHAIN\t2026.12.17 06:26',
                   'g WWE Vital - chameleon\tCHAIN\t2026.12.17 06:29'])   # the shape of a list the first version read nothing of (LESSON #201); made-up letters
SCAN = 'GIM-123\tCosmic Signature\tWormhole\tUnstable Wormhole\t100.0%\t4.2 AU\nZED-456\tCosmic Signature\t\t\t12.0%\t9 AU'
SEED = """(() => { localStorage.clear(); switchTab('wh'); const T = whTable(), stc = (id) => whStcOf(id).codes.split(' ').filter(Boolean).sort().join(' ');
  const pick = (c, s, k = 0) => T.ids.find(id => whClsData(id) === c && !whEff(id) && /^J\\d{6}$/.test(whName(id)) && (!s || stc(id) === s) && !(k-- > 0));
  const S = window.__S = {home: pick('c4', 'H900 N766'), c2: pick('c2', 'A239 D382'), c5: pick('c5', '', 3), c4: pick('c4', '', 7), ks: 30002187};
  Object.assign(whS, {last: null, sel: null}); for(const k of ['home', 'c2', 'c5', 'c4', 'ks']) whAddSys(S[k]);
  whAddLink(S.home, S.c2); whAddLink(S.home, S.c5); whAddLink(S.c2, S.c4); whAddLink(S.c2, S.ks); whSave(); whS.last = S.c2; whS.drawKey = ''; whPaint(true); return S; })()"""
SPY = """(() => { const P = CanvasRenderingContext2D.prototype, O = window.__ops = [];
  const wrap = (k, f) => { const o = P[k]; P[k] = function(...a){ if(this.canvas === whCv()) O.push(f(this, a)); return o.apply(this, a); }; };
  wrap('fillText', (c, a) => ({k: 'text', t: String(a[0]), x: a[1], y: a[2], w: c.measureText(String(a[0])).width, st: String(c.fillStyle)}));
  wrap('roundRect', (c, a) => ({k: 'rr', x: a[0], y: a[1], w: a[2], h: a[3]})); wrap('stroke', (c) => ({k: 'stroke', st: String(c.strokeStyle), lw: c.lineWidth}));
  window.__card = (n, s = 2) => { const M = whS.M, p = M.P.get(n), r = whCv().getBoundingClientRect(); M.cam = {x: p.x + 56 - r.width / 2 / s, y: p.y + 24 - r.height / 2 / s, s}; O.length = 0; whDraw();
    const T = O.filter(o => o.k === 'text'), row = T.filter(o => Math.abs(o.y - p.y - 33) < 0.6 && o.x >= p.x && o.x < p.x + 112).map(o => o.t), tab = T.find(o => /^\\+\\d+$/.test(o.t) && o.y < p.y && o.y > p.y - 13 && o.x > p.x + 60 && o.x < p.x + 112);
    const out = O.filter((o, i) => o.k === 'rr' && Math.abs(o.y - p.y - 24.1) < 0.2 && Math.abs(o.h - 11.3) < 0.01 && O[i + 1] && O[i + 1].k === 'stroke').length;
    return {row, tab: tab ? tab.t : null, tabIn: !tab || tab.x + tab.w < p.x + 112, out}; }; })()"""
VIEW = "(n) => { const v = whBmView(n); return v ? {st: v.st.map(r => r.sig + ' ' + r.code), ot: v.ot.map(r => [r.sig, r.to, r.type].join(' ').trim()), left: v.left} : null; }"
MSG = "() => (whS.el.querySelector('.wh-msg') || {}).textContent || ''"
PN = "() => { const e = whS.el.querySelector('#whPnSum [data-wh-bm]'); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : ''; }"
def paste(pg, text):   # a real paste event on the page, as Ctrl+V sends it
    pg.evaluate("(t) => { const d = new DataTransfer(); d.setData('text/plain', t); document.body.dispatchEvent(new ClipboardEvent('paste', {clipboardData: d, bubbles: true, cancelable: true})); }", text); pg.wait_for_timeout(120)
def undo(pg): pg.evaluate("() => { if(document.activeElement) document.activeElement.blur(); }"); pg.keyboard.press('Control+z'); pg.wait_for_timeout(120)

def start(b, html, w=1440, errs=None, touch=False):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 1000 if w > 600 else 844}, has_touch=touch, is_mobile=touch); pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
    pg.goto('file://' + html); pg.wait_for_timeout(300); S = pg.evaluate(SEED); pg.wait_for_timeout(250); pg.evaluate(SPY); return ctx, pg, S

def cases(b, html, out=None):   # out: what failed so far, kept when a mutant also breaks the check itself
    out, errs = [] if out is None else out, []
    def ok(c, m):
        if not c: out.append(m)
    ctx, pg, S = start(b, html, errs=errs); pg.set_default_timeout(8000); c2, c4 = S['c2'], S['c4']
    # 10, 1, 2, 3: you're in the C2, nothing selected
    paste(pg, PASTE); v = pg.evaluate(VIEW, c2) or {'st': [], 'ot': [], 'left': -1}; m = pg.evaluate(MSG)
    ok(v['ot'] == ['DUV c2 D382', 'FAY c1-3 K162', 'GIM c4-5 K162', 'HOP ns K162'], f'1: the other holes read from the paste: {v["ot"]}')
    ok(sorted(v['st']) == ['BEX A239', 'COL D382'], f'2: the statics are BEX (A239) and the first D382, COL: {v["st"]}')
    ok('6 holes (2 statics)' in m and 'Ctrl+Z' in m and pg.evaluate("whName(__S.c2)") in m, f'10: the line names the system, the holes and Ctrl+Z: {m!r}')
    r = pg.evaluate('(t) => whBmParse(t)', 'KOR high\nLUM K162\nNED c4–5 D999 home sweet home\n.1 PEW\nQQ C2\nABCD C2\n* RAX C2\nSUN b274\nKOR C3\n.15VAT Thera')
    ok([list(x.values()) for x in r['rows']] == [['KOR', 'hs', ''], ['LUM', '', 'K162'], ['NED', 'c4-5', ''], ['SUN', 'hs', 'B274'], ['VAT', 'th', '']] and r['skip'] == 5, f'1: both forms, a type alone, a type\'s own destination, one a signature: {r}')
    # LESSON #201: the letters after the class; a list with nothing to read is answered, anything else left alone
    paste(pg, MIXED); v2, m = pg.evaluate(VIEW, c2), pg.evaluate(MSG); ok(v2['ot'] == ['QRB c3', 'JUX c5'] and not v2['st'] and '2 holes' in m, f'1: the class before the letters: {v2} {m!r}')
    r = pg.evaluate('(t) => whBmParse(t).rows.map(x => [x.sig, x.to, x.type].join(" ").trim())', '.2 LOW ABC\n.2 LOW C3\n.2 EOL C3 ABD\n.2 C3 ABE EOL\n.2 C1-3 K162 GHI-123\n.2C3 ABF\nC5 POS\nHS FOO\n* C4 HOM')
    ok(r == ['ABC ls', 'LOW c3', 'ABD c3', 'ABE c3', 'GHI c1-3 K162', 'ABF c3'], f'1: which word is the letters: {r}')
    paste(pg, '.2 C3 ABC\tCHAIN\t\n.2 OOP\tCHAIN\t'); m = pg.evaluate(MSG); ok('1 hole' in m and '1 not read' in m, f'1: a "." line not read is counted: {m!r}')
    for t, says in (('* HOME\tCHAIN\t\n*bounce\tCHAIN\t', True), ('.2 hello\tCHAIN\t', True), ('safe spot\tCHAIN\t2026.12.17 06:11', True), ('just some text', False), ('a\tb', False)):
        pg.evaluate("() => { whMsg('-'); }"); b0 = pg.evaluate('() => JSON.stringify(whS.bm)'); paste(pg, t); m = pg.evaluate(MSG)
        ok(('No holes in those bookmarks' in m) == says and pg.evaluate('() => JSON.stringify(whS.bm)') == b0, f'1: nothing to read in {t!r}: {m!r}')
    ok(pg.evaluate("(n) => { whS.bm[n] = {t: Date.now(), rows: whBmParse('AAA C2\\nBBB C2 D382\\nCCC Low').rows}; const v = whBmView(n); return v.st.map(r => r.sig + r.code).sort().join() + '|' + v.ot.map(r => r.sig); }", c2) == 'BBBD382,CCCA239|AAA', '2: a typed row before an untyped one; an untyped one leading where the static leads')
    paste(pg, PASTE); k = pg.evaluate('(n) => __card(n)', c2)
    ok(k['tab'] == '+4' and k['tabIn'], f'3: the tab: {k}'); ok(k['out'] == 2, f'3: the two bookmarked statics outlined: {k}')
    key = pg.evaluate('() => whS.drawKey'); pg.evaluate("() => { whEndSet(whLinkOf(__S.c2, __S.c4), __S.c2, 'GIM', ''); whEndSave(); whPaint(); }")
    ok(pg.evaluate('() => whS.drawKey') != key, '3: an ID typed on an end redraws the map')
    k = pg.evaluate('(n) => __card(n)', c2); ok(k['tab'] == '+3', f'3: GIM on a connection: {k}')
    name4 = pg.evaluate('(n) => whName(n)', c4); pg.evaluate("(n) => { whSelect(n); whPnSet('sum', true); whPnRedraw(); }", c2); t = pg.evaluate(PN)
    ok('GIM C4–5 K162 → ' + name4 in t and 'BEX' in t and t.count(' static ') == 2 and 'gone in 24 h' in t, f'3: the panel\'s block: {t!r}')
    h = pg.evaluate("(n) => { const d = document.createElement('div'); d.innerHTML = whSysCardHtml(n); return d.innerText; }", c2)
    ok('Static bookmarks' in h and 'Other holes' in h and '→ ' + name4 in h and 'Pasted' in h, f'3: the hover card: {h!r}')
    h0 = pg.evaluate("(n) => whSysCardHtml(n)", S['c5']); ok('Other holes' not in h0 and 'Pasted' not in h0, '3: no rows for a system without bookmarks')
    pg.evaluate("() => { whEndSet(whLinkOf(__S.c2, __S.c4), __S.c2, '', ''); whEndSet(whLinkOf(__S.c2, __S.c4), __S.c2, 'GIM-123', ''); whEndSave(); }"); ok(pg.evaluate(VIEW, c2)['left'] == 3, '3: a whole ID on the end counts too')
    pg.evaluate("() => { for(const [x, s] of [[__S.home, 'DUV'], [__S.ks, 'FAY']]) whEndSet(whLinkOf(__S.c2, x), __S.c2, s, ''); whS.bm[__S.c2].rows = whS.bm[__S.c2].rows.filter(r => r.sig !== 'HOP'); }")
    ok(pg.evaluate('(n) => __card(n)', c2)['tab'] is None, '3: every one mapped: no tab')
    # 4: a scan is a scan
    n0 = pg.evaluate(VIEW, c2); paste(pg, SCAN); ok(pg.evaluate('(n) => whS.sg.sys[n] && whS.sg.sys[n].rows.length', c2) == 2 and pg.evaluate(VIEW, c2) == n0, '4: a scan goes to Signatures')
    paste(pg, PASTE + '\n' + SCAN); ok(pg.evaluate(VIEW, c2) == n0, '4: a paste with scan rows in it isn\'t read as bookmarks')
    # 5: undo, the trash button
    paste(pg, PASTE); pg.evaluate('(n) => { whS.bm[n].t -= 3600e3; whBmSave(); }', c2); t0 = pg.evaluate('(n) => whS.bm[n].t', c2)
    paste(pg, '.2 NEW C5 H296'); ok(pg.evaluate(VIEW, c2)['ot'] == ['NEW c5 H296'], '5: the next paste replaces the list'); undo(pg)
    u = pg.evaluate(VIEW, c2); ok(u and len(u['ot']) == 4 and pg.evaluate('(n) => whS.bm[n].t', c2) == t0, f'5: Ctrl+Z puts the one before back, with its time: {u}')
    ok('bookmarks' in pg.evaluate(MSG), f'5: what Ctrl+Z says: {pg.evaluate(MSG)!r}')
    pg.click('#whPnSum [data-wh-l="bm"]'); pg.wait_for_timeout(100); ok(pg.evaluate(VIEW, c2) is not None and 'Remove these bookmarks?' in pg.evaluate(PN), '5: the trash button asks first')
    pg.click('#whPnSum [data-wh-ask="bm-no"]'); pg.wait_for_timeout(80); ok(pg.evaluate(VIEW, c2) is not None, '5: Cancel keeps them')
    pg.click('#whPnSum [data-wh-l="bm"]'); pg.click('#whPnSum [data-wh-ask="bm-yes"]'); pg.wait_for_timeout(100); ok(pg.evaluate(VIEW, c2) is None and 'Undo' in pg.evaluate(PN), f'5: Remove removes, with Undo: {pg.evaluate(PN)!r}')
    pg.click('#whPnSum [data-wh-undo]'); pg.wait_for_timeout(100); ok((pg.evaluate(VIEW, c2) or {}).get('left') is not None, '5: Undo brings them back')
    # 10: where it goes
    pg.evaluate('(n) => whSelect(n)', S['c5']); paste(pg, '.2 ONE C2'); m = pg.evaluate(MSG); ok(pg.evaluate(VIEW, S['c5'])['ot'] == ['ONE c2'] and 'you’re in' in m, f'10: the selected system, saying you\'re elsewhere: {m!r}')
    before = pg.evaluate('() => JSON.stringify(whS.bm)'); pg.evaluate('() => { whS.sel = null; whS.last = null; }'); paste(pg, '.2 TWO C3'); m = pg.evaluate(MSG)
    ok(pg.evaluate('() => JSON.stringify(whS.bm)') == before and 'Select the system' in m, f'10: nothing selected and not on the map: asks, changes nothing: {m!r}')
    # k-space, 7, 8
    pg.evaluate('(n) => whSelect(n)', S['ks']); paste(pg, '.1 KAT C2 K162\n.1 LOW <img src=x onerror=window.__bad=1> C3'); k = pg.evaluate('(n) => __card(n)', S['ks']); ok(k['tab'] == '+2', f'3: a k-space system\'s tab: {k}')
    raw = pg.evaluate("() => localStorage.getItem('tvWhBms')"); o = json.loads(raw)
    ok(o['v'] == 1 and set(o['sys']) == {str(c2), str(S['c5']), str(S['ks'])} and all(set(e) == {'t', 'rows'} and all(set(r) == {'sig', 'to', 'type'} for r in e['rows']) for e in o['sys'].values()), f'7: what is stored: {raw[:200]}')
    ok('img' not in raw and not pg.evaluate('() => window.__bad'), '8: nothing of the label is kept or run')
    ok(not any('bm' in x.lower() for x in pg.evaluate("() => Object.keys(JSON.parse(localStorage.getItem('tvWhChain')))")), '7: tvWhChain unchanged in form')
    # 11: one past its 24 hours while the map is open
    pg.evaluate('(n) => { whS.bm[n].t = Date.now() - 24 * 3600e3 + 400; whPaint(); }', S['ks']); key = pg.evaluate('() => whS.drawKey'); pg.wait_for_timeout(600); pg.evaluate('() => whPaint()')
    ok(pg.evaluate('() => whS.drawKey') != key and pg.evaluate('(n) => __card(n)', S['ks'])['tab'] is None and pg.evaluate(VIEW, S['ks']) is None, '11: past 24 hours it leaves the map')
    pg.evaluate("(n) => { const o = JSON.parse(localStorage.getItem('tvWhBms')); o.sys[n].t = Date.now() - 25 * 3600e3; o.sys['31999999'] = o.sys[n]; localStorage.setItem('tvWhBms', JSON.stringify(o)); }", S['c5'])
    pg.reload(); pg.wait_for_timeout(300); pg.evaluate("() => switchTab('wh')"); pg.wait_for_timeout(250)
    ok(pg.evaluate('() => Object.keys(whS.bm)') == sorted([str(c2), str(S['ks'])], key=int), f'7, 11: after a reload: the C2\'s and the k-space system\'s kept, the old one and one of no system not: {pg.evaluate("() => Object.keys(whS.bm)")}')
    pg.evaluate("(n) => { whSelect(n); whRemoveAsk(n); }", c2); ok(pg.evaluate("() => whS.bm && !whS.bm[__S2] && Object.keys(JSON.parse(localStorage.getItem('tvWhBms')).sys).join() === '30002187'".replace('__S2', str(c2))), '5: removing the system removes its bookmarks')
    for bad in ('nonsense', '{"v":1,"sys":7}', '{"v":1,"sys":{"31000005":{"t":"x","rows":[null,{"sig":"abc"}]}}}', '{"v":2}'):
        pg.evaluate("(x) => localStorage.setItem('tvWhBms', x)", bad); pg.reload(); pg.wait_for_timeout(200); ok(pg.evaluate("() => { switchTab('wh'); return JSON.stringify(whState().bm); }") == '{}', f'7: {bad[:30]} loads as nothing')
    # 6: every static of every system, locked
    r = pg.evaluate("""() => { const T = whTable(), c = document.createElement('canvas').getContext('2d'), P = c.constructor.prototype, C = whCols(), font = getComputedStyle(document.body).fontFamily, bad = []; let n = 0, three = 0, arrow = 0;
      for(const id of T.ids){ const codes = whStcOf(id).codes.split(' ').filter(Boolean); if(!codes.length) continue; n++; if(codes.length === 3) three++;
        whS.mk[id] = {lock: true}; const t = []; c.fillText = function(x, a, b){ t.push({t: String(x), x: a, y: b, w: c.measureText(String(x)).width}); };
        whCardDraw(c, id, {x: 0, y: 0}, C, font, false, 1, null, null); delete whS.mk[id];
        const row = t.filter(o => o.y === 33 && o.t !== 'Drifter'); if(row.some(o => o.t === '→')) arrow++; const ch = row.filter(o => o.t !== '→');
        if(ch.length !== codes.length || ch.some(o => o.x + o.w + 4.5 > 92)) bad.push(whName(id) + ' ' + ch.map(o => o.t)); }
      return {n, three, arrow, bad: bad.slice(0, 3), nbad: bad.length}; }""")
    ok(r['nbad'] == 0 and r['n'] > 2500 and r['three'] >= 30, f'6: every static beside the lock: {r}'); ok(r['arrow'] == 0, f'6: no arrow before them: {r["arrow"]}')
    ctx.close()
    # 9: a phone
    ctx, pg, S = start(b, html, 390, errs, True); paste(pg, PASTE); m = pg.evaluate(MSG); ok('6 holes' in m and 'Ctrl' not in m, f'9: the phone\'s line: {m!r}')
    pg.evaluate("(n) => { whSelect(n); whPnSet('sum', true); whPnRedraw(); }", S['c2']); pg.wait_for_timeout(150); t = pg.evaluate(PN)
    z = pg.evaluate("() => { const e = whS.el.querySelector('#whPnSum [data-wh-l=\"bm\"]').getBoundingClientRect(), b = whS.el.querySelector('[data-wh-bm]'); return {w: e.width, h: e.height, sw: document.documentElement.scrollWidth, over: b.scrollWidth - b.clientWidth}; }")
    ok(all(x in t for x in ('BEX', 'COL', 'DUV', 'HOP')) and z['w'] >= 43.5 and z['h'] >= 43.5 and z['sw'] <= 390 and z['over'] <= 1, f'9: the panel on a phone: {z} {t[:80]!r}'); ctx.close()
    ok(not errs, f'no page errors: {errs[:2]}')
    return out

# 12: a shared map, the real server
def shared(b, src, out=None):
    import shared_map_check as M
    out, errs = [] if out is None else out, []
    def ok(c, m):
        if not c: out.append(m)
    real = M.check; M.check = lambda c, m: ok(c, m); M.PAGE_SRC = src; M.PAGE[0] = src; M.BR = M.Bridge()
    try:
        ctx, a = M.page(b, M.A, errs=errs); mid = M.create(a, 'Bookmarks'); js = a.evaluate("whTable().ids.filter(i => whIsJ(i)).slice(0, 2)"); j, ks = js[0], 30002187
        a.evaluate("([x, y, k]) => { whAddSys(x); whAddSys(y); whAddSys(k); whSave(); whSelect(x); }", js + [ks]); M.live(a)
        a.evaluate("(m) => { const f = shFront(); shSend(f, {t: 'acl', kind: 'char', id: 9002, role: 'member'}); shSend(f, {t: 'acl', kind: 'char', id: 9003, role: 'viewer'}); }", mid); a.wait_for_timeout(300)
        ctx2, c = M.page(b, M.B, errs=errs); M.open_map(c, mid); c.evaluate("() => { const f = shFront(); if(!shShareOf(f.id)) shShareSet(f.id, [9002], false); }"); M.live(c)
        rows = "(n) => whS.bm[n] ? whS.bm[n].rows.map(r => r.sig).join() : ''"
        N0 = len(M.BR.sent); paste(a, PASTE); ok(M.until(c, rows.replace('(n) =>', '(n) => (') + ") === 'BEX,COL,DUV,FAY,GIM,HOP'", 4000, j), f'12: the other member gets the paste: {c.evaluate(rows, j)!r}')
        sent = [o for _, m in M.BR.sent[N0:] if isinstance(m, dict) and m.get('t') == 'ops' for o in m['ops']]
        ok(len(sent) == 1 and set(sent[0]) == {'op', 'sys', 'rows'} and all(set(r) == {'sig', 'to', 'type'} for r in sent[0]['rows']) and 'CHAIN' not in json.dumps(sent), f'12: one op, only letters, destinations and types: {json.dumps(sent)[:160]}')
        a.evaluate('(n) => whSelect(n)', ks); paste(a, '.1 KAT C2 K162'); ok(M.until(c, rows.replace('(n) =>', '(n) => (') + ") === 'KAT'", 4000, ks), '12: a k-space system\'s too'); a.evaluate('(n) => whSelect(n)', j)
        M.live(a); t0 = a.evaluate('(n) => whS.bm[n].t', j); ok(t0 == c.evaluate('(n) => whS.bm[n].t', j), '12: one time for both, the server\'s')
        # an undo keeps the time: make the list older than a fresh paste first (5 s is the page's own line between the two)
        a.wait_for_timeout(5600); paste(a, '.2 NEW C5'); M.until(c, rows.replace('(n) =>', '(n) => (') + ") === 'NEW'", 4000, j); undo(a)
        ok(M.until(c, f"(n) => !!whS.bm[n] && whS.bm[n].rows.length === 6 && whS.bm[n].t === {t0}", 4000, j), f'12: an undo brings the list back with its time: {c.evaluate("(n) => JSON.stringify(whS.bm[n] || null)", j)[:80]} want t {t0}')
        c.evaluate('(n) => whSelect(n)', j); paste(c, '.2 HER C3'); ok(M.until(a, rows.replace('(n) =>', '(n) => (') + ") === 'HER'", 4000, j), '12: another member\'s paste replaces it')
        ctx3, v = M.page(b, M.C, errs=errs); M.open_map(v, mid); v.evaluate("() => { const f = shFront(); if(!shShareOf(f.id)) shShareSet(f.id, [9003], false); }"); M.until(v, "() => shFront() && shFront().conn === 'live'")
        ok(v.evaluate(rows, j) == 'HER', f'12: a Viewer sees them: {v.evaluate(rows, j)!r}'); v.evaluate("(n) => { whSelect(n); whPnSet('sum', true); whPnRedraw(); }", j); N0 = len(M.BR.sent); paste(v, PASTE); v.wait_for_timeout(250)
        ok(v.evaluate(rows, j) == 'HER' and 'Viewer' in v.evaluate(MSG) and 'HER' in v.evaluate(PN) and 'holes' not in v.evaluate(PN) and not [1 for _, m in M.BR.sent[N0:] if isinstance(m, dict) and m.get('t') == 'ops'], f'12: a Viewer\'s paste refused: {v.evaluate(MSG)!r}')
        # main's page beside it: this one without 111's readers (an op and a part of the map it doesn't know)
        old = src if re.search(r'^// ', src, re.M) else open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'index.html'), encoding='utf-8').read()   # 114: the served copy has other text: made from the source then
        for x, y in OLD:
            if old.count(x) != 1: ok(False, f'12: the older page can\'t be made: {x[:60]}')
            old = old.replace(x, y)
        M.PAGE[0] = old; ctx4, o = M.page(b, M.A, errs=errs); M.PAGE[0] = src; M.open_map(o, mid); M.until(o, "() => shFront() && shFront().conn === 'live'")
        ok(o.evaluate('() => Object.keys(whS.st.sys).length') == 3 and o.evaluate('() => Object.keys(whS.bm || {}).length') == 0, '12: the older page opens the map without them')
        paste(c, '.2 AGN C4'); c.evaluate("(n) => { whS.st.sys[n].notes = 'seen'; whSave(); }", j); ok(M.until(o, "(n) => whS.st.sys[n].notes === 'seen'", 4000, j), '12: and keeps getting changes after one it doesn\'t know')
        o.evaluate("(n) => { whS.st.sys[n].notes = 'mine'; whSave(); }", j); ok(M.until(c, "(n) => whS.st.sys[n].notes === 'mine' && !!whS.bm[n]", 4000, j), '12: its own edits leave the bookmarks alone')
        kept = o.evaluate("(m) => localStorage.getItem('tvWhSh:' + m)", mid); ok('bms' not in kept, '12: (the older page\'s copy has no bookmarks)'); ctx4.close()
        ctx5, n = M.page(b, M.A, errs=errs, store={'tvWhSh:' + mid: kept}); M.open_map(n, mid); M.live(n); ok(n.evaluate(rows, j) == 'AGN', f'12: opened on an older page\'s copy, the whole map is asked for: {n.evaluate(rows, j)!r}')
        # clearing, and your own map
        a.evaluate("() => { whPnSet('sum', true); whPnRedraw(); }"); a.click('#whPnSum [data-wh-l="bm"]'); ok('for everyone on the map' in a.evaluate(PN), f'12: the question says for everyone: {a.evaluate(PN)!r}'); a.click('#whPnSum [data-wh-ask="bm-yes"]')
        ok(M.until(c, "(n) => !whS.bm[n]", 4000, j) and c.evaluate('(n) => !!whS.bm[n]', ks), '12: removed for both, the other system\'s kept')
        a.evaluate("(m) => { shSwitch(''); }", mid); ok(a.evaluate("() => Object.keys(whS.bm).length === 0 && !localStorage.getItem('tvWhBms')"), '12: your own map has none of them')
        a.evaluate("(x) => { whAddSys(x); whSave(); whSelect(x); }", j); paste(a, '.2 OWN C1'); a.evaluate("(m) => shSwitch(m)", mid); M.live(a)
        ok(a.evaluate(rows, j) == '' and 'OWN' in a.evaluate("() => localStorage.getItem('tvWhBms')"), '12: and its own stay off the shared map'); a.evaluate("() => shSwitch('')"); ok(a.evaluate(rows, j) == 'OWN', '12: back on your own map they are there')
        ok(not errs, f'12: no page errors: {errs[:2]}')
        for x in (ctx, ctx2, ctx3, ctx5): x.close()
    finally: M.BR.stop(); M.check = real
    return out
OLD = [("    case 'bm': { const rows = whBmRows(op.rows); return n(op.sys) && rows.length ?", "    case 'bm-old': { const rows = whBmRows(op.rows); return n(op.sys) && rows.length ?"),
       ("    case 'bm-': return n(op.sys) ? {op: 'bm-', sys: op.sys} : null;", ""),
       ("  for(const [k, e] of Object.entries(obj(o.bms)).slice(0, WH_BM_SYS))", "  for(const [k, e] of [])"),
       ("whPut(SH_MAP_PRE + m.id, {v: 1, seq: m.seq, name: m.name, role: m.role, base: m.base,", "whPut(SH_MAP_PRE + m.id, {v: 1, seq: m.seq, name: m.name, role: m.role, base: {...m.base, bms: undefined},")]

MUTANTS = [   # (what, from, to, which: 'own' | 'shared')
    ('the way home kept', "at >= 0 && !(m && m[1] === '*') ?", "at >= 0 ?", 'own'),
    ('the letters only right after the "." (LESSON #201)', "a < 0 ? ws.findIndex(f) : a, -1);", "a < 0 ? (f(ws[0]) ? 0 : -1) : a, -1);", 'own'),
    ('the letters anywhere without a "."', "!m ? (WH_BM_SIG.test(ws[0]) ? 0 : -1) :", "", 'own'),
    ('a list with nothing to read not answered (LESSON #201)', "if(bm && bm.list){ whMsg(", "if(false){ whMsg(", 'own'),
    ('every D382 a static', "for(const c of codes){ const r = e.rows.find(x => !by.has(x) && x.type === c)", "for(const c of codes) for(const x of e.rows) if(x.type === c) by.set(x, c);\n  for(const c of codes){ const r = e.rows.find(x => !by.has(x) && x.type === c)", 'own'),
    ('the tab counting mapped holes', "left: ot.filter(r => r.on === null).length", "left: ot.length", 'own'),
    ('no outline', "if(bm && bm.codes.has(code)){", "if(false){", 'own'),
    ('the arrow back', "c.fillStyle = C.dim;\n  if(!stc)", "c.fillStyle = C.dim; c.fillText('→', sx, Y2); sx += 12;\n  if(!stc)", 'own'),
    ('the map not redrawn for a typed ID', "whLifeKey(S.st.links), whBmKey()]);", "whLifeKey(S.st.links)]);", 'own'),
    ('a scan read as bookmarks', "bm = sc ? null : whBmParse(text); if(evs", "bm = whBmParse(text); if(evs", 'own'),
    ('an undo a fresh list', "whBmPut(n, u.bm); return", "whBmPut(n, u.bm && {...u.bm, t: Date.now()}); return", 'own'),
    ('removed without asking', "if(k === 'bm'){ P.ask = {k}; whPnRedraw('[data-wh-ask=\"bm-no\"]'); return; }", "if(k === 'bm'){ whBmPut(n, null); whPnRedraw(); return; }", 'own'),
    ('a paste with nothing selected going to the first system', "on(S.last) ? S.last : null, fm", "on(S.last) ? S.last : whFocus(), fm", 'own'),
    ('no word that you\'re elsewhere', "whMsg(txt + (away ? ` · ${away}` : '')", "whMsg(txt + (false ? ` · ${away}` : '')", 'own'),
    ('no 24 hours on the page', "return e && Date.now() - e.t < WH_BM_MS ? e : null; }", "return e || null; }", 'own'),
    ('a removed system\'s kept', "delete whS.sg.sys[id]; delete whS.bm[id];", "delete whS.sg.sys[id];", 'own'),
    ('the label kept', "out.push({sig: r.sig, to, type}); }\n  }\n  return out.slice", "out.push({...r, to, type}); }\n  }\n  return out.slice", 'own2'),
    ('not sent to the shared map', "for(const [k, e] of Object.entries(B.bms)) if(J(A.bms[k])", "for(const [k, e] of []) if(J(A.bms[k])", 'shared'),
    ('an undo sent as a fresh paste', "...(Date.now() - e.t > 5000 ? {t: e.t} : {})", "", 'shared'),
    ('the trash button not sent', "ops.push({op: 'bm-', sys: N(k)});", "", 'shared'),
    ('an older page\'s copy trusted', "Number.isInteger(c.seq) && c.base.bms ? c.seq : -1;", "Number.isInteger(c.seq) ? c.seq : -1;", 'shared'),
    ('a Viewer\'s paste drawn', "if(fm && shRo(fm)){ whMsg(shRoText(fm), true); return true; }\n  if(n === null)", "if(n === null)", 'shared'),
    ('your own map\'s shown on a shared one', "S.bm = P.bm || null; }", "S.bm = S.bm || P.bm || null; }", 'shared'),
]
if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        o1 = cases(b, HTML)
        for o in o1: check(False, o)
        check(not o1, 'bookmarks read, the statics, the tab, scans apart, undo and removal, every static shown, stored, 24 hours, where a paste goes, a phone')
        o2 = shared(b, PAGE)
        for o in o2: check(False, o)
        check(not o2, '12: shared maps: sent, replaced, undone, removed, a Viewer, an older page beside it, your own map apart')
        for what, old, new, where in ([] if '--no-mutants' in sys.argv else MUTANTS):
            if PAGE.count(old) != 1: check(False, f'mutant "{what}": its text is not in the page once'); continue
            mut = PAGE.replace(old, new)
            if what == 'the label kept':
                cut = "{sig: ws[at].slice(0, 3), to: '', type: ''}"; assert mut.count(cut) == 1; mut = mut.replace(cut, cut[:-1] + ', label: lab}')
            got = []
            try:
                if where == 'shared': shared(b, mut, got)
                else:
                    with tempfile.TemporaryDirectory() as d:
                        f = os.path.join(d, 'index.html'); open(f, 'w', encoding='utf-8').write(mut); cases(b, f, got)
            except Exception as e: print('  (the check itself broke: ' + str(e).splitlines()[0][:160] + ')')   # LESSON #199: never counted as caught by itself
            check(bool(got), f'mutant "{what}" is caught' + (f': {got[0][:110]}' if got else ''))
        b.close()
    print(f'FAILURES: {fails}')
    sys.exit(1 if fails else 0)
