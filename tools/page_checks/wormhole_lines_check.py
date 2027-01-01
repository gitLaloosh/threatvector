"""The Wormholes map's connection lines (build queue 095; Project doc roadmap/conn-menu-plan.md, mockup Claude outputs/conn_menu_mockup.html).
The owner: "we need to add the ability to edit connection properties directly by right clicking the connection. doing so will visually change the
connection line.", life "for all wormhole types", "Count down from when set", "Grouped into four", "Hot pink", and, added at the build review,
"can you add snapping to grid with this build?" (section 13).

Six of CCP's J-code systems from the page's own table (INTEL_WH), five connections, one per look, made-up signature IDs; no network. Checks:
  * whLinkAt finds each line 6 px off its middle and nothing far from every line; a box under the point wins over a line;
  * a right-click on a line opens its menu (the system menu's element, .wh-lnm; since 099 the Connections list's name span is .wh-lnnm, so the menu scrolls), the line marked as being edited; four rows (life two); the label
    says when and as what life was set; the pressed buttons are the line's values now; the heading names both ends and their IDs; the Mass icon
    and × top right; the menu on screen, on a wide map at its right edge under the toolbar, or its left when the gauge is under it (139);
  * a phone: press and hold on a line opens it; every target 44 px or more;
  * setting life, mass, size saves at once (tvWhChain) and shows; life remembers when; read back (whRead) with it; pressing the chosen one again
    clears it; Not set clears life; Drifter; Remove asks (Cancel keeps it, Remove deletes it); × closes and drops the highlight; the Mass icon
    opens the Mass panel on this hole;
  * the count-down (whLifeNow) and its tick: the tab's 2 s tick repaints only when a line's value now changes (LESSON #120);
  * drawing: each life value's dash group (D5), the Drifter diamond in the site's Drifter colour (D15), the glow under the open menu's line (D6);
  * a read-only shared map: the edit buttons aria-disabled, pressing one changes nothing and says why;
  * life everywhere (D9-D11): Intel's chat words, the Intel tags' colours and count-down, the Connections list's sort, the routes' words, Share's export and import keep when (and a newer life without one drops it, D16);
  * snapping (section 13, D17-D24): on until turned off (141); on: the grabbed box's top-left on the 24 grid while dragging and after the drop, a group keeps
    its shape, Alt moves freely; the laid-out systems on the grid with the switch on and at today's spacing with it off; a placed off-grid
    system stays put; kept in tvWhSnap, a bad value reads as on;
  * mutants; no page errors.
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

# six J-code systems (the first in the page's table), five connections, one per look; placed apart so every line is clear of the others
SEED = """(() => {
  localStorage.clear(); const T = whTable(), S = []; for(const id of T.at.keys()){ if(S.length >= 6) break; if(/^J\\d{6}$/.test(whName(id))) S.push(id); }
  switchTab('wh'); const t = Date.now(); for(const id of S) whAddSys(id, t);
  const L = [[0, 1, {}], [1, 2, {life: 'lt16h', lt: t - 8 * 3600e3, mass: 'reduced', size: 'large'}], [1, 3, {life: 'eol', mass: 'critical', size: 'medium'}],
             [3, 4, {life: 'lt1h', size: 'small'}], [2, 5, {dr: true, size: 'xl', mass: 'stable'}]];
  for(const [i, j, p] of L) Object.assign(whAddLink(S[i], S[j], t), p);
  const l0 = whLinkOf(S[1], S[2]); whEndSet(l0, S[1], 'ABC-123', 'K162'); whEndSet(l0, S[2], 'XYZ-789', '');
  [[0, 0], [300, 0], [620, -130], [620, 150], [960, 190], [960, -170]].forEach((p, i) => { whS.st.pos[S[i]] = p; });
  whSave(); whEndSave(); whS.drawKey = ''; whPaint(true); const b = whS.el.querySelector('[data-wh-z="fit"]'); if(b) b.click(); return S; })()"""
MID = """([a, b, t]) => { const M = whS.M, ctr = (n) => { const p = M.P.get(n); return {x: p.x + WH_NW / 2, y: p.y + WH_NH / 2}; };
  const q = whCurve(ctr(a), ctr(b))(t), r = whCv().getBoundingClientRect(); return {x: r.left + (q.x - M.cam.x) * M.cam.s, y: r.top + (q.y - M.cam.y) * M.cam.s}; }"""
LN = "([a, b]) => { const l = whLinkOf(a, b); return l ? {life: l.life || '', mass: l.mass || '', size: l.size || '', dr: !!l.dr} : null; }"
PRESSED = "[...whS.el.querySelectorAll('.wh-smenu .dmg-seg [aria-pressed=\"true\"]')].map(b => b.dataset.whLn).join(',')"
# what the map's canvas is asked to do while it paints: dashes, fills with their colour, strokes with their alpha and width
SPY = """(() => { const P = CanvasRenderingContext2D.prototype, L = window.__cv = {dash: [], fill: [], stroke: [], clear: 0};
  const sd = P.setLineDash, fi = P.fill, st = P.stroke, cr = P.clearRect;
  P.setLineDash = function(a){ if(this.canvas === whCv()) L.dash.push(a.join(',')); return sd.call(this, a); };
  P.fill = function(...x){ if(this.canvas === whCv()) L.fill.push(String(this.fillStyle)); return fi.apply(this, x); };
  P.stroke = function(...x){ if(this.canvas === whCv()) L.stroke.push([this.globalAlpha, this.lineWidth]); return st.apply(this, x); };
  P.clearRect = function(...x){ if(this.canvas === whCv()) L.clear++; return cr.apply(this, x); }; })()"""

def start(b, html, w, errs, h=900, touch=False):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch)
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('file:') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + html); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(300)
    S = pg.evaluate(SEED); pg.wait_for_timeout(400)
    return ctx, pg, S

def menu_cases(pg, S, w, touch, out):
    ev = pg.evaluate
    def ok(c, m):
        if not c: out.append(f'{w}: {m}')
    for i, j in ((0, 1), (1, 2), (1, 3), (3, 4), (2, 5)):
        q = ev(MID, [S[i], S[j], 0.5])
        r = ev("([x, y]) => { const c = whCv().getBoundingClientRect(); const l = whLinkAt({x: x - c.left, y: y - c.top + 6}, 8); return l ? whLinkKey(l.a, l.b) : null; }", [q['x'], q['y']])
        ok(r == ev('([a, b]) => whLinkKey(a, b)', [S[i], S[j]]), f'line {i}-{j} found 6 px off its middle ({r})')
    ok(ev("whLinkAt({x: 2, y: whCv().clientHeight - 2}, 8)") is None, 'nothing found far from every line')
    ok(ev("(a) => { const p = whS.M.P.get(a); return whHit({x: p.x + 20, y: p.y + 20}) === a; }", S[1]), 'a box under the point is the box (tested before lines)')
    q = ev(MID, [S[1], S[2], 0.5])
    if touch:
        ev("([x, y]) => { const c = whCv(); c.dispatchEvent(new PointerEvent('pointerdown', {pointerId: 7, pointerType: 'touch', clientX: x, clientY: y, button: 0, isPrimary: true, bubbles: true})); }", [q['x'], q['y']])
        pg.wait_for_timeout(750)
        ev("([x, y]) => { whCv().dispatchEvent(new PointerEvent('pointerup', {pointerId: 7, pointerType: 'touch', clientX: x, clientY: y, bubbles: true})); }", [q['x'], q['y']])
    else:
        pg.mouse.click(q['x'], q['y'], button='right')
    pg.wait_for_timeout(250)
    ok(ev("!whS.el.querySelector('.wh-smenu').hidden && whS.el.querySelector('.wh-smenu').classList.contains('wh-lnm')"), 'the line menu opens')
    ok(ev('([a, b]) => whS.lnMenu === whLinkKey(a, b)', [S[1], S[2]]), 'the line is marked as being edited (highlight)')
    ok(ev("whS.el.querySelectorAll('.wh-smenu .dmg-seg').length") == 4, 'four rows: life (two), mass, size')
    ok('set 8 h ago as <16h' in ev("whS.el.querySelector('.wh-smenu .wh-lnk').textContent"), 'the life label says when and as what it was set')
    ok(ev(PRESSED) == 'life:lt12h,mass:reduced,size:large', f'the pressed buttons are the values now (< 16 h set 8 h ago shows < 12 h): {ev(PRESSED)}')
    ok(ev("[...whS.el.querySelectorAll('.wh-smenu [data-wh-sig]')].map(i => i.value).join()") == 'ABC-123,XYZ-789', 'each side has its own ID box (141)')
    r = ev("(() => { const m = whS.el.querySelector('.wh-smenu').getBoundingClientRect(); return [m.left, m.right, m.top, m.bottom, innerWidth, innerHeight]; })()")
    ok(r[0] >= 0 and r[1] <= r[4] and r[2] >= 0 and r[3] <= r[5] + 1, f'the menu on screen {r}')
    if not touch:   # 139 (the owner): against the map's right edge, under the toolbar; at the left when the connection's own gauge would be under it
        SIDE = """([a, b, f]) => { whMenuClose(false); const l = whLinkOf(a, b), M = whS.M, bx = whS.el.querySelector('.wh-box'); whDraw(); const g = M.gauges.find(q => q.l === l), c0 = Object.assign({}, M.cam);
          M.cam.x = g.q.x - f * bx.clientWidth / M.cam.s; whDraw(); whLnMenuOpen(l, 40, 40); const b2 = bx.getBoundingClientRect(), m = whS.el.querySelector('.wh-smenu').getBoundingClientRect(), t = whS.el.querySelector('.wh-ctl').getBoundingClientRect(), x = b2.left + f * bx.clientWidth;
          M.cam = c0; whDraw(); return [Math.abs(b2.right - m.right) < 12, m.top >= t.bottom, m.bottom <= b2.bottom + 1, x < m.left - 20 || x > m.right + 20]; }"""
        r = [ev(SIDE, [S[1], S[2], f]) for f in (0.3, 0.6, 0.92)]
        ok(r == [[True, True, True, True], [True, True, True, True], [False, True, True, True]], f'the menu at the right edge, under the toolbar, inside the map, never over its own gauge (then at the left) {r}')
        ev("() => { whPnSet('rt'); whPaint(true); }"); pg.set_viewport_size({'width': 820, 'height': 900}); pg.wait_for_timeout(300); r = [ev(SIDE, [S[1], S[2], f])[3] for f in (0.3, 0.65, 0.9)]
        ok(r == [True] * 3, f'a narrow window with Routes open: never over its own gauge, over the panel if it must {r}')
        ev("() => whPnSet('')"); pg.set_viewport_size({'width': w, 'height': 900}); pg.wait_for_timeout(300)
        ev("([a, b]) => { whMenuClose(false); whLnMenuOpen(whLinkOf(a, b), 40, 40); }", [S[1], S[2]]); pg.wait_for_timeout(120)
    if touch:
        hs = ev("[...whS.el.querySelectorAll('.wh-smenu .dmg-seg button, .wh-smenu button.wh-mi, .wh-smenu .wh-mh button, .wh-smenu button.wh-sc, .wh-smenu input')].map(b => Math.round(b.getBoundingClientRect().height))")
        ok(min(hs) >= 44, f'every target 44 px or more {hs}')
    for sel in ('life:eol', 'mass:critical', 'size:xl'):
        pg.click(f'.wh-smenu [data-wh-ln="{sel}"]'); pg.wait_for_timeout(120)
    ok(ev(LN, [S[1], S[2]]) == {'life': 'eol', 'mass': 'critical', 'size': 'xl', 'dr': False}, 'life, mass, size set')
    ok(ev("([a, b]) => Math.abs(Date.now() - whLinkOf(a, b).lt) < 60e3", [S[1], S[2]]), 'setting life remembers when')
    ok(ev("([a, b]) => { const l = whRead().links.find(x => whLinkKey(x.a, x.b) === whLinkKey(a, b)); return !!l && l.life === 'eol' && l.lt > 0; }", [S[1], S[2]]), 'read back, life keeps when it was set')
    ok(ev(PRESSED) == 'life:eol,mass:critical,size:xl', 'the menu shows the new choices')
    ok(ev("(() => { const v = localStorage.getItem('tvWhChain') || ''; return v.includes('\"eol\"') && v.includes('\"critical\"'); })()"), 'saved')
    pg.click('.wh-smenu [data-wh-ln="size:xl"]'); pg.wait_for_timeout(120)
    ok(ev(LN, [S[1], S[2]])['size'] == '', 'pressing the chosen size again clears it')
    pg.click('.wh-smenu [data-wh-ln="life:"]'); pg.wait_for_timeout(120)
    ok(ev(LN, [S[1], S[2]])['life'] == '' and ev("([a, b]) => whLinkOf(a, b).lt === undefined", [S[1], S[2]]), 'Not set clears life and its time')
    pg.click('.wh-smenu [data-wh-ln="dr"]'); pg.wait_for_timeout(120)
    ok(ev(LN, [S[1], S[2]])['dr'] is True, 'Drifter on')
    pg.click('.wh-smenu [data-wh-ln="rm"]'); pg.wait_for_timeout(150)
    ok(ev("!!whS.el.querySelector('.wh-smenu .wh-ask')"), 'Remove asks first')
    pg.click('.wh-smenu [data-wh-ask="ln-no"]'); pg.wait_for_timeout(150)
    ok(ev(LN, [S[1], S[2]]) is not None and ev("whS.el.querySelector('.wh-smenu').hidden") and ev('whS.lnMenu') is None, 'Cancel keeps the connection, closes the menu, drops the highlight')
    ev("([a, b]) => whLnMenuOpen(whLinkOf(a, b), 40, 40)", [S[1], S[2]]); pg.wait_for_timeout(100)
    ok(ev("""(() => { const m = whS.el.querySelector('.wh-smenu .wh-mh').getBoundingClientRect(), b = whS.el.querySelector('.wh-smenu [data-wh-ln="mass-panel"]').getBoundingClientRect(),
      x = whS.el.querySelector('.wh-smenu [data-wh-ln="close"]').getBoundingClientRect(); return b.top < m.bottom && x.top < m.bottom && x.left > b.left && x.right <= m.right + 8; })()"""), 'the Mass icon and the × sit top right')
    pg.click('.wh-smenu [data-wh-ln="close"]'); pg.wait_for_timeout(120)
    ok(ev("whS.el.querySelector('.wh-smenu').hidden") and ev('whS.lnMenu') is None, '× closes the menu and drops the highlight')
    ev("([a, b]) => whLnMenuOpen(whLinkOf(a, b), 40, 40)", [S[1], S[3]]); pg.wait_for_timeout(150)
    pg.click('.wh-smenu [data-wh-ln="mass-panel"]'); pg.wait_for_timeout(300)
    ok(ev("!whS.el.querySelector('.wh-pop[data-pop=\"mass\"]').hidden"), 'the Mass icon opens the Mass panel')
    ok(ev("([a, b]) => { const H = hmState(); return !!H.link && whLinkKey(H.link.a, H.link.b) === whLinkKey(a, b); }", [S[1], S[3]]), 'on this hole')
    ev("whPop('mass')"); pg.wait_for_timeout(100)
    ev("([a, b]) => whLnMenuOpen(whLinkOf(a, b), 40, 40)", [S[3], S[4]]); pg.wait_for_timeout(100)
    pg.click('.wh-smenu [data-wh-ln="rm"]'); pg.wait_for_timeout(100); pg.click('.wh-smenu [data-wh-ask="ln-yes"]'); pg.wait_for_timeout(150)
    ok(ev(LN, [S[3], S[4]]) is None, 'Remove deletes the connection')
    ok(ev('document.documentElement.scrollWidth <= innerWidth'), 'no sideways scroll')

def draw_cases(pg, S, out):
    ev = pg.evaluate
    ev(SPY)
    want = {'lt1h': '0.1,6', 'eol': '6,5', 'lt4h5': '6,5', 'lt12h': '14,6', 'lt16h': '14,6', 'lt1d': '14,6', 'lt2d': None, '': None}
    for v, d in want.items():
        got = ev("""(v) => { for(const l of whS.st.links){ whLifeSet(l, v, v ? Date.now() : 0); } window.__cv.dash = []; whS.drawKey = ''; whPaint(true);
          return window.__cv.dash.filter(x => ['0.1,6', '6,5', '14,6'].includes(x)); }""", v)
        if d is None and got: out.append(f'life "{v}" draws solid, not {sorted(set(got))}')
        if d is not None and d not in got: out.append(f'life "{v}" draws {d}: {sorted(set(got))}')
    dr = ev("(() => { const c = document.createElement('canvas').getContext('2d'); c.fillStyle = itMapCol('--it-wh-drifter', '#ff5fbf'); return c.fillStyle; })()")
    fills = ev("(() => { window.__cv.fill = []; whS.drawKey = ''; whPaint(true); return window.__cv.fill; })()")
    if dr not in fills: out.append(f'the Drifter diamond in the site\'s Drifter colour {dr} (fills {sorted(set(fills))[:6]})')
    gl = ev("""([a, b]) => { window.__cv.stroke = []; whLnMenuOpen(whLinkOf(a, b), 40, 40); const s = window.__cv.stroke.filter(([al]) => Math.abs(al - 0.35) < 1e-6).length;
      window.__cv.stroke = []; whMenuClose(false); const t = window.__cv.stroke.filter(([al]) => Math.abs(al - 0.35) < 1e-6).length; return [s, t]; }""", [S[1], S[2]])
    if not (gl[0] >= 1 and gl[1] == 0): out.append(f'the glow under the open menu\'s line, gone when it closes {gl}')
    # the count-down moves on the tab's own tick, repainting only when a value now changes
    tk = ev("""([a, b]) => { const l = whLinkOf(a, b), real = Date.now; l.life = 'lt16h'; l.lt = real() - 11.5 * 3600e3 + 3000; whS.drawKey = ''; whPaint(true);
      const c0 = window.__cv.clear; whPaint(); const still = window.__cv.clear - c0;
      Date.now = () => real() + 10e3; const c1 = window.__cv.clear; whPaint(); const moved = window.__cv.clear - c1; const now = whLifeNow(l.life, l.lt); Date.now = real; return [still, moved, now]; }""", [S[1], S[2]])
    if not (tk[0] == 0 and tk[1] >= 1 and tk[2] == 'lt4h5'): out.append(f'the tick repaints only when a value now changes [no change, changed, value]: {tk}')

def ro_cases(pg, S, out):
    ev = pg.evaluate
    r = ev("""([a, b]) => { sh.maps.__ro = {id: '__ro', conn: 'off', why: '', role: 'viewer', name: 'Test map', here: []}; sh.front = '__ro';
      const l = whLinkOf(a, b), was = l.mass; whLnMenuOpen(l, 40, 40); const m = whS.el.querySelector('.wh-smenu');
      const dis = [...m.querySelectorAll('[data-wh-ln^="life:"], [data-wh-ln^="mass:"], [data-wh-ln="dr"], [data-wh-ln="rm"]')].every(x => x.getAttribute('aria-disabled') === 'true');
      m.querySelector('[data-wh-ln="mass:critical"]').click(); const same = l.mass === was, said = (whS.el.querySelector('.wh-msg') || {}).textContent || '';
      whMenuClose(false); sh.front = null; delete sh.maps.__ro; return [dis, same, said.length > 0]; }""", [S[0], S[1]])
    if r != [True, True, True]: out.append(f'a read-only map: buttons disabled, nothing changes, says why {r}')

def life_cases(pg, S, out):
    ev = pg.evaluate
    P = "(s) => JSON.stringify(itWhInfoOf(s.split(' ').map(w => ({lw: w.toLowerCase()}))))"
    for s, v in (('J123456 <4.5h', 'lt4h5'), ('J123456 <12h', 'lt12h'), ('J123456 <16h', 'lt16h'), ('J123456 <48h', 'lt2d'), ('J123456 less than 2 days', 'lt2d'),
                 ('J123456 <1 day', 'lt1d'), ('J123456 eol', 'eol'), ('J123456 <1h', 'lt1h'), ('J123456 <16h eol', 'eol')):
        got = json.loads(ev(P, s)).get('life')
        if got != v: out.append(f'Intel reads "{s}" as {v}, not {got}')
    tags = ev("""() => [['lt12h', 0], ['lt2d', 0], ['eol', 0], ['lt16h', Date.now() - 11.6 * 3600e3]].map(([v, t]) => itWhInfoHtml({life: v}, t || undefined))""")
    if not ('warn' in tags[0] and '&lt;12h' in tags[0]): out.append(f'Intel tag < 12 h is a warning: {tags[0]}')
    if 'warn' in tags[1] or 'bad' in tags[1]: out.append(f'Intel tag < 48 h has no colour: {tags[1]}')
    if 'bad' not in tags[2]: out.append(f'Intel tag EOL is bad: {tags[2]}')
    if '&lt;4.5h' not in tags[3]: out.append(f'an Intel report of < 16 h from 11.6 h ago shows < 4.5 h: {tags[3]}')
    srt = ev("""() => { const mk = (life, lt) => ({l: {life, lt}, name: 'x'}); const L = [mk('lt2d'), mk('eol'), mk('lt16h', Date.now() - 13 * 3600e3), mk('lt1d'), mk('lt12h')];
      return L.sort(WH_CN_SORT.lf).map(r => r.l.life + (r.l.lt ? '*' : '')).join(','); }""")
    if srt != 'eol,lt16h*,lt12h,lt1d,lt2d': out.append(f'the Life sort by the value now: {srt}')
    if ev("[WH_RT_LIFE.lt4h5, WH_RT_LIFE.lt12h, WH_RT_LIFE.lt16h, WH_RT_LIFE.lt1d, WH_RT_LIFE.lt2d].join('|')") != 'under 4.5 h left|under 12 h left|under 16 h left||':
        out.append('the routes\' words for the new values')
    sh = ev("""([a, b]) => { const l = whLinkOf(a, b); whLifeSet(l, 'lt16h', Date.now() - 3600e3); l.u = Date.now(); whSave(); const t0 = l.lt;
      const x = whChainExport(false), rd = whChainRead(typeof x === 'string' ? x : JSON.stringify(x)); const r = rd.links ? rd.links.find(q => whLinkKey(q.a, q.b) === whLinkKey(a, b)) : null;
      const out = [!!r && r.lt === t0 && r.life === 'lt16h'];
      if(rd.links){ const y = JSON.parse(JSON.stringify(rd)); const z = y.links.find(q => whLinkKey(q.a, q.b) === whLinkKey(a, b)); z.life = 'eol'; z.lt = 0; z.u = Date.now() + 1000; whChainMerge(y, true); out.push(l.life === 'eol' && l.lt === undefined); }
      return out; }""", [S[0], S[1]])
    if sh != [True, True]: out.append(f'Share keeps when life was set; a newer life without one drops it (D16) {sh}')

def snap_cases(pg, S, out):
    ev = pg.evaluate
    if not ev("whSnapOn() && localStorage.getItem('tvWhSnap') === null"): out.append('snapping is on by default (141)')
    ev("whSnapSet(false)")
    # a drag: the grabbed box's top-left steps on the grid; the group keeps its shape; Alt moves freely
    DRAG = """([ids, grab, dx, dy, alt]) => { const M = whS.M, cv = whCv(), r = cv.getBoundingClientRect(); M.group = new Set(ids);
      const p = M.P.get(grab), x0 = r.left + (p.x + 30 - M.cam.x) * M.cam.s, y0 = r.top + (p.y + 20 - M.cam.y) * M.cam.s, o = {pointerId: 3, pointerType: 'mouse', button: 0, isPrimary: true, bubbles: true};
      const before = ids.map(n => [M.P.get(n).x, M.P.get(n).y]);
      cv.dispatchEvent(new PointerEvent('pointerdown', {...o, clientX: x0, clientY: y0}));
      cv.dispatchEvent(new PointerEvent('pointermove', {...o, clientX: x0 + dx / 2, clientY: y0 + dy / 2, altKey: alt}));
      cv.dispatchEvent(new PointerEvent('pointermove', {...o, clientX: x0 + dx, clientY: y0 + dy, altKey: alt}));
      const mid = [M.P.get(grab).x, M.P.get(grab).y];
      cv.dispatchEvent(new PointerEvent('pointerup', {...o, clientX: x0 + dx, clientY: y0 + dy, altKey: alt}));
      const after = ids.map(n => [M.P.get(n).x, M.P.get(n).y]), pos = whS.st.pos[grab]; M.group.clear(); return {before, after, mid, pos}; }"""
    f0 = ev(DRAG, [[S[1]], S[1], 37, 53, False])
    if f0['mid'][0] % 24 == 0 and f0['mid'][1] % 24 == 0: out.append(f'with snapping off a drag moves freely {f0["mid"]}')
    ev("(() => { whS.st.pos = {}; whS.drawKey = ''; whPaint(true); })()")
    off = ev("(() => { whS.st.pos = {}; whS.drawKey = ''; whPaint(true); return [...whPlaces(whS.M.phone)].map(([n, p]) => [n, p.x, p.y]); })()")
    if all(x % 24 == 0 and y % 24 == 0 for _, x, y in off): out.append(f'with snapping off the tree keeps today\'s spacing (not all on the grid): {off[:3]}')
    xs = sorted({x for _, x, _ in off})
    if ev("JSON.stringify([whSp('lr'), whSp('tb')])") != '[{"c":225,"r":64},{"c":130,"r":84}]' or not any(b - a in (225, 130) for a, b in zip(xs, xs[1:])):
        out.append(f'with snapping off the tree uses its own spacing (225 x 64 / 130 x 84): {xs[:5]}')
    ev("(() => { const b = whS.el.querySelector('[data-wh-pop=\"set\"]'); b.click(); })()"); pg.wait_for_timeout(150)
    sw = ev("(() => { const s = whS.el.querySelector('[data-wh-sw=\"snap\"]'); return s ? [s.getAttribute('role'), s.checked] : null; })()")
    if sw != ['switch', False]: out.append(f'a "Snap to the grid" switch in Wormholes settings, off: {sw}')
    pg.click('[data-wh-sw="snap"]'); pg.wait_for_timeout(200)
    if not ev("whSnapOn() && localStorage.getItem('tvWhSnap') === 'true'"): out.append('the switch turns it on and keeps it (tvWhSnap)')
    ev("whPop('set')")
    on = ev("(() => [...whPlaces(whS.M.phone)].map(([n, p]) => [n, p.x, p.y]))()")
    if not all(x % 24 == 0 and y % 24 == 0 for _, x, y in on): out.append(f'laid-out systems on the 24 grid with snapping on: {on[:3]}')
    if ev("JSON.stringify(Object.values(WH_SP_GRID))") != '[{"c":216,"r":72},{"c":144,"r":96}]': out.append('the tree\'s grid spacing 216 x 72 / 144 x 96')
    d = ev(DRAG, [[S[0]], S[0], 37, 53, False])
    if not (d['mid'][0] % 24 == 0 and d['mid'][1] % 24 == 0 and d['pos'] and d['pos'][0] % 24 == 0 and d['pos'][1] % 24 == 0):
        out.append(f'the grabbed box on the grid while dragging and after the drop {d["mid"]} {d["pos"]}')
    ev("(id) => { whS.st.pos[id] = [605, 151]; whS.drawKey = ''; whPaint(true); }", S[3])   # one of the group off the grid
    g = ev(DRAG, [[S[2], S[3]], S[2], 41, 29, False])
    sh0 = [g['before'][1][0] - g['before'][0][0], g['before'][1][1] - g['before'][0][1]]; sh1 = [g['after'][1][0] - g['after'][0][0], g['after'][1][1] - g['after'][0][1]]
    if sh0 != sh1 or g['after'][0][0] % 24 or g['after'][0][1] % 24: out.append(f'a group: the grabbed one snaps, the others keep their distance {sh0} -> {sh1}')
    a = ev(DRAG, [[S[4]], S[4], 37, 53, True])
    if a['mid'][0] % 24 == 0 and a['mid'][1] % 24 == 0: out.append(f'Alt held: the box moves freely {a["mid"]}')
    # a placed off-grid system stays put when snapping goes on; turning it off brings today's spacing back
    st = ev("""(id) => { whSnapSet(false); whS.st.pos[id] = [101, 37]; whS.drawKey = ''; whPaint(true); whSnapSet(true); whS.drawKey = ''; whPaint(true); const p = whS.M.P.get(id); return [p.x, p.y]; }""", S[5])
    if st != [101, 37]: out.append(f'a placed off-grid system stays put when snapping goes on {st}')
    back = ev("(() => { whSnapSet(false); whS.st.pos = {}; whS.drawKey = ''; whPaint(true); return [...whPlaces(whS.M.phone)].map(([n, p]) => [n, p.x, p.y]); })()")
    if back != off: out.append('with snapping off the tree is exactly as before')
    if ev("['\"yes\"', '{', 'true', 'false'].map(v => { localStorage.setItem('tvWhSnap', v); whSnapV = undefined; return whSnapOn(); }).join()") != 'true,true,true,false': out.append('only a stored false keeps snapping off (141)')

def cases(b, html, parts=('menu', 'phone', 'draw', 'ro', 'life', 'snap')):
    out, errs = [], []
    if 'menu' in parts or 'draw' in parts or 'ro' in parts or 'life' in parts or 'snap' in parts:
        ctx, pg, S = start(b, html, 1440, errs)
        if 'menu' in parts: menu_cases(pg, S, 1440, False, out)
        for nm, f in (('draw', draw_cases), ('ro', ro_cases), ('life', life_cases), ('snap', snap_cases)):
            if nm in parts:
                ctx.close(); ctx, pg, S = start(b, html, 1440, errs); f(pg, S, out)
        ctx.close()
    if 'phone' in parts:
        ctx, pg, S = start(b, html, 390, errs, 844, True); menu_cases(pg, S, 390, True, out); ctx.close()
    return out, errs

MUTANTS = [
    ('the menu where the line was pressed (139)', "m.dataset.side = whLnSide(l, m);", "m.dataset.side = '';", ('menu',)),
    ('the menu over its own gauge (139)', "return x <= W - w ? 'r' :", "return true ? 'r' :", ('menu',)),
    ('the menu never over a panel (139)', "whFree().l + w ? 'l' : 'o';", "whFree().l + w ? 'l' : 'r';", ('menu',)),
    ('whLinkAt finds nothing', "const S = whS, M = S.M; if(!M || !M.cam) return null; let best", "const S = whS, M = S.M; if(!M || !M.cam || true) return null; let best", ('menu',)),
    ('EOL drawn as < 1 h', "eol: [6, 5], lt1h: [0.1, 6]};", "eol: [0.1, 6], lt1h: [0.1, 6]};", ('draw',)),
    ('the line menu doesn\'t save', "function whLnSaved(l){ l.u = Date.now(); whSave(); whEndSave();", "function whLnSaved(l){ l.u = Date.now(); whEndSave();", ('menu',)),
    ('the highlight not cleared on close', "if(whS.lnMenu){ whS.lnMenu = null; whS.drawKey = ''; whPaint(true); }", "if(whS.lnMenu){ whS.drawKey = ''; whPaint(true); }", ('menu',)),
    ('whLifeNow not counting', "  const left = H - (now - lt) / 3.6e6; return WH_LIFE_UP", "  return life; const left = H - (now - lt) / 3.6e6; return WH_LIFE_UP", ('menu',)),
    ('lt dropped by whRead', "lt: inf('life', l.life) && Number.isInteger(l.lt) && l.lt > 0 ? l.lt : undefined,", "lt: undefined,", ('menu',)),
    ('the Drifter diamond in lilac', "c.fillStyle = C.dr; c.strokeStyle = C.bg;", "c.fillStyle = C.sp; c.strokeStyle = C.bg;", ('draw',)),
    ('no repaint when a value now moves', "S.st.links.map(l => whLifeNow(l.life, l.lt)).join(), whSnapOn(), whLifeKey(S.st.links), whBmKey(), evsHubKey()]", "whSnapOn(), whBmKey(), evsHubKey()]", ('draw',)),
    ('a read-only map still edits', "  if(btn && btn.getAttribute('aria-disabled') === 'true'){ whMsg(shRoText(fm), true); return; }\n", "", ('ro',)),
    ('Intel doesn\'t read < 12 h', "  if(new RegExp(` ${LT}12 ${HR}`).test(t)) put('life', 'lt12h');\n", "", ('life',)),
    ('lt kept when life is written without one (D16)', "if(v && Number.isInteger(at) && at > 0) l.lt = at; else delete l.lt; }", "if(v && Number.isInteger(at) && at > 0) l.lt = at; }", ('life',)),
    ('Share drops lt', "...(l.life && l.lt ? {lt: l.lt} : {})}, e = S.ends", "}, e = S.ends", ('life',)),
    ('snapping with the switch off', "if(h && whSnapOn() && !ev.altKey)", "if(h && !ev.altKey)", ('snap',)),
    ('Alt ignored', "if(h && whSnapOn() && !ev.altKey)", "if(h && whSnapOn())", ('snap',)),
    ('every box snapped on its own', "      for(const [n, p] of d.from) M.P.set(n, {x: p.x + dx, y: p.y + dy}); d.dx = dx; d.dy = dy; cv.style.cursor = 'move'; }",
     "      for(const [n, p] of d.from) M.P.set(n, whSnapOn() && !ev.altKey ? whGridPt({x: p.x + (q.x - d.sx) / M.cam.s, y: p.y + (q.y - d.sy) / M.cam.s}) : {x: p.x + dx, y: p.y + dy}); d.dx = dx; d.dy = dy; cv.style.cursor = 'move'; }", ('snap',)),
    ('the grid spacing with the switch off', "function whSp(d){ return (whSnapOn() ? WH_SP_GRID : WH_SP)[d]; }", "function whSp(d){ return WH_SP_GRID[d]; }", ('snap',)),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        out, errs = cases(b, HTML)
        for o in out: check(False, o)
        check(not out, 'connection lines: the menu, its rows and saving, the looks, the count-down, read-only maps, life everywhere, snapping (1440 and 390 px)')
        check(not errs, f'no page errors {errs[:3]}')
        for name, old, new, parts in ([] if '--quick' in sys.argv else MUTANTS):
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
