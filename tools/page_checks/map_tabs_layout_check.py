"""One layout for the page's header, footer and both map tabs, at every width (build queue 143; roadmap/map-tabs-layout-plan.md, its section 2a the
newest; mockup Claude outputs/map_tabs_mockup.html).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/map_tabs_layout_check.py [index.html] [--no-mutants]   -> 'FAILURES: N' (must be 0)

Uses intel_check.py's made-up folder, mocks and names (you in 1DQ1-A, made-up pilots). Checks:
  * the header in one row at 12 widths from 2560 to 320 px, with the longest names, Fleet open and "In system · 999+": nothing past the edge, nothing over its
    neighbour, every tab in the row or in More, the version somewhere on the page; the footer at the window's foot on a short tab and a map tab; widening
    again gives what a fresh page gives;
  * both maps in the same place, above the footer, and no page scroll, with 0, 1 and 3 lines in the amber bar; the bar holds three lines and "+N more";
  * the power key: lit and dark exactly as the EVE lamp; pressed on another tab with nothing set up it opens Intel's settings; in a browser that can't run
    Intel there is none, the bar says so, its close button lasts over a reload and the label remains;
  * every state has its one place: the bar (another tab, an error with its button, no system, no character picked, logged off, sound, a note) or the label (running, the folder's OK,
    off, not set up, closed, moved here, a wormhole), never both, on both map tabs;
  * the Feed: one line with its newest row; a press, a drag, the arrow keys, the reset button, a reload; a redraw keeps the row you are reading in place; the
    drag never moves the map; right of Filters or Near You while one is open, and taking turns with them where there is no room;
  * the legend's button on both maps; the example in the drawer on a first visit;
  * the filters' name line follows the pointer and the keyboard, and after a press the one just pressed (a phone too); no second tooltip;
  * the match count: centred, clear of everything; next, previous and round both ways; its arrows never move;
  * the note of a send: a sent one goes by itself, not under the pointer; a problem stays; in the upper third, under the match count, on both maps;
  * a phone: one finger moves the map, two zoom it, the page doesn't scroll;
  * mutants, each must fail (MUTANTS).
v2027.01.01.1 fails (no such layout).
"""
import sys, os, re, json, time, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
_src = open(os.path.join(HERE, 'intel_check.py'), encoding='utf-8').read(); _src = _src[:_src.index('with sync_playwright() as p:')]
NS = {'__file__': os.path.join(HERE, 'intel_check.py'), '__name__': 'intel_check_prefix'}
exec(compile(_src, 'intel_check.py (first part)', 'exec'), NS)
globals().update({k: v for k, v in NS.items() if not k.startswith('__') and k not in ('check', 'fails')})
from playwright.sync_api import sync_playwright
check = NS['check']
PAGE = open(HTML, encoding='utf-8').read()
WIDTHS = (2560, 1920, 1700, 1500, 1280, 1118, 900, 700, 430, 390, 360, 320)

def new(b, html, w=1920, h=911, errs=None, touch=False, init=''):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch)
    ctx.on('page', lambda pg: pg.on('pageerror', lambda e: errs is not None and errs.append(str(e)[:200])))
    if init: ctx.add_init_script(init)
    ctx.add_init_script(FS); ctx.route(re.compile(r'https://(r2z2\.)?zkillboard\.com/.*|https://api\.eve-scout\.com/.*'), lambda r: r.abort()); route(ctx)   # never the live services
    pg = ctx.new_page(); pg.set_default_timeout(6000); pg.goto('file://' + html); pg.wait_for_function("typeof it !== 'undefined' && it.loaded && whReady"); pg.wait_for_timeout(250)
    return ctx, pg
def start(b, html, w=1920, h=911, errs=None, touch=False, **extra):   # Intel running, three reports
    ctx, pg = new(b, html, w, h, errs, touch)
    pg.evaluate("([s, x]) => { localStorage.setItem('dscanSide', JSON.stringify(s)); localStorage.setItem('dscanIntel', JSON.stringify(Object.assign({channels: ['region.intel'], me: 95000001, range: 3, sound: false, notify: false, forget: 15}, x))); }", [SIDE, extra])
    pg.reload(); pg.wait_for_timeout(400); setup_logs(pg); it_folder(pg); pg.wait_for_timeout(300); pg.click('#intelSw'); pg.wait_for_function('it.on')
    for m in ('8WA-Z6 Marrek Ketter sabre', '3-DMQT +3 loki', 'T5ZI-S Kirra Longtail'): W(pg, F_INTEL, line(time.time(), 'Scout Alt', m))
    pg.wait_for_function('it.feed.length >= 3', timeout=12000); pg.wait_for_timeout(500)
    return ctx, pg
R = """(q) => { const e = document.querySelector(q); if(!e || !e.offsetWidth) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }"""
def box(pg, q): return pg.evaluate(R, q)
def near(a, b, t=1.5): return a is not None and b is not None and all(abs(x - y) <= t for x, y in zip(a, b))
def apart(a, b): return a is None or b is None or a[2] <= b[0] + .5 or b[2] <= a[0] + .5 or a[3] <= b[1] + .5 or b[3] <= a[1] + .5
LONG = """() => { const $ = (i) => document.getElementById(i); $('profileName').textContent = 'Maximilian Featherstonehaugh'; $('profileSub').textContent = 'Online · J123456 · Loki'; $('profileFitV').textContent = 'Scorpion Navy Issue brawl';
  document.querySelector('#intelNearN .pf-vw').textContent = 'In system · 999+'; document.querySelector('#intelNearN .pf-vn').textContent = '999+'; $('profileSw').hidden = false; $('profileSw').textContent = '▾'; $('fleetTabWrap').hidden = false; itHeaderSync = () => {}; }"""
ROW = """() => { const t = document.querySelector('.tabs'), B = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }, vis = (e) => e && e.checkVisibility() && e.offsetWidth > 0;
  const k = [...t.children].filter(e => vis(e) && !e.classList.contains('tab-more-panel')).map(B).sort((a, b) => a[0] - b[0]), ids = ['tabBtnIntel', 'tabBtnWh', 'tabBtnDscan', 'tabBtnGroup', 'tabBtnPilot', 'tabBtnFit', 'tabBtnFleet'];
  const ov = k.some((r, i) => r[2] > innerWidth + .5 || (i && r[0] < k[i - 1][2] - 1)), br = B(document.querySelector('.hero-brand')), more = [...document.querySelectorAll('.tab-more-panel [data-tm]')].map(x => x.dataset.tm);
  const shown = ids.filter(i => vis(document.getElementById(i))), f = B(document.getElementById('siteFoot')), P = B(document.getElementById('profile'));
  return {ok: !ov && (!br[2] || br[2] <= k[0][0] + 1) && P[2] <= innerWidth && [...new Set([...shown, ...more])].length === 7 && shown.length + more.length === 7, one: new Set(k.map(r => Math.round((r[1] + r[3]) / 2) >> 3)).size <= 2, cls: document.body.className,
    ver: vis(document.querySelector('.build-tag')) && vis(document.getElementById('bgGauge')), foot: Math.round(Math.max(innerHeight, document.documentElement.scrollHeight) - f[3] - scrollY), sw: document.documentElement.scrollWidth - innerWidth, shown: shown.length}; }"""
MAPS = """() => { const h = document.documentElement; return {s: h.scrollHeight - innerHeight, w: h.scrollWidth - innerWidth}; }"""

def s_header(b, html):
    out, errs = [], []; fresh = {}
    for w in WIDTHS:
        ctx, pg = new(b, html, w, 800, errs); pg.evaluate(LONG); pg.wait_for_timeout(120)
        for t in ('fit', 'dscan', 'group', 'pilot', 'intel', 'wh'):
            pg.evaluate("(t) => switchTab(t)", t); pg.wait_for_timeout(120); r = pg.evaluate(ROW)
            if not (r['ok'] and r['one'] and r['ver'] and r['sw'] <= 0 and abs(r['foot']) <= 1): out.append(f'{w} px, {t}: the header or footer {r}')
            fresh[(w, t)] = r['cls']
        ctx.close()
    ctx, pg = new(b, html, 1920, 800, errs); pg.evaluate(LONG); pg.evaluate("switchTab('fit')")
    for w in (1500, 700, 390, 900, 1280, 1920):
        pg.set_viewport_size({'width': w, 'height': 800}); pg.wait_for_timeout(200); c = pg.evaluate(ROW)
        if c['cls'] != fresh[(w, 'fit')] or not c['ok']: out.append(f'resized to {w} px: {c["cls"]!r}, a fresh page {fresh[(w, "fit")]!r}')
    pg.set_viewport_size({'width': 900, 'height': 800}); pg.wait_for_timeout(200); pg.click('.tab-more'); pg.click('.tab-more-panel [data-tm="tabBtnPilot"]'); pg.wait_for_timeout(200); r = pg.evaluate(ROW)
    if pg.evaluate('TL.front') != 'pilot' or not r['ok'] or not pg.is_visible('#tabBtnPilot'): out.append(f'a tab picked from More is in front and in the row {r}')
    # what makes the row wider without a resize: a tab's dot, Refresh's words
    DOT = "(s) => { document.getElementById('tabBtnIntel').dataset.s = s; document.getElementById('tabBtnWh').dataset.s = s; }"
    for w in range(1900, 1000, -60):
        pg.set_viewport_size({'width': w, 'height': 800}); pg.evaluate(DOT, ''); pg.wait_for_timeout(120); pg.evaluate(DOT, 'in'); pg.wait_for_timeout(120); a = pg.evaluate(ROW)
        pg.evaluate("heroRefreshStatus('Words longer than the page now says, to be measured.')"); pg.wait_for_timeout(120); z = pg.evaluate(ROW); pg.evaluate("() => { const e = document.getElementById('cacheStatus'); e.hidden = true; e.textContent = ''; document.querySelector('.build-tag').hidden = false; }")
        if not a['ok'] or not z['ok'] or z['sw'] > 0: out.append(f'{w} px: the tabs\' dots {a["ok"]}, Refresh\'s words {z["ok"]} ({z["cls"]}, {z["sw"]})')
    ctx.close(); ctx, pg = new(b, html, 1390, 800, errs)   # its own page: the long names above would keep the budgets in the footer
    pg.evaluate("() => { switchTab('wh'); it.on = true; bgPaintNow(); }")   # the shortest row of tabs
    BG = "() => { const f = document.getElementById('bgGauge').closest('.site-foot'); return f ? 'footer' : 'header'; }"; seen = set()
    for names in ('short', 'Some Pilot', 'long'):   # the gauge stands at another place in the row with each (the hand test: 820 px, the dots, the panel cut off at the left)
        if names == 'long': pg.evaluate(LONG)
        elif names != 'short': pg.evaluate("(n) => { document.getElementById('profileName').textContent = n; document.getElementById('profileFitV').textContent = 'Thorax'; document.getElementById('profileSw').hidden = false; }", names)
        for w in [375, 620, 700] + list(range(760, 1400, 35)):
            pg.set_viewport_size({'width': w, 'height': 800}); pg.wait_for_timeout(150); pg.click('.bg-gauge'); pg.wait_for_timeout(80); B = box(pg, '#bgPop'); seen.add(pg.evaluate(BG)); pg.keyboard.press('Escape')
            if not B or B[0] < 0 or B[2] > w or B[1] < 0 or B[3] > 800: out.append(f'{w} px, {names} names: the lookup budgets open inside the window {B}')
    if seen != {'footer', 'header'}: out.append(f'the budgets opened from the header and the footer {seen}')
    pg.set_viewport_size({'width': 1390, 'height': 800}); pg.wait_for_timeout(200); pg.click('.bg-gauge')
    for w in (1180, 1000, 900, 820):
        pg.set_viewport_size({'width': w, 'height': 800}); pg.wait_for_timeout(250); B = box(pg, '#bgPop')
        if B and (B[0] < 0 or B[2] > w): out.append(f'narrowed to {w} px with the lookup budgets open {B}')
    ctx.close(); return out, errs

LAMP = "(q) => { const e = document.querySelector(q), c = getComputedStyle(e), g = getComputedStyle(e.querySelector('svg')); return [c.backgroundImage, c.boxShadow, c.color, c.height, c.width, g.filter]; }"
def s_key(b, html):
    out, errs = [], []
    ctx, pg = new(b, html, 1920, 911, errs); pg.evaluate("switchTab('fit')")
    k = pg.evaluate("() => { const b = document.getElementById('intelSw'); return [b.getAttribute('role'), b.getAttribute('aria-checked'), b.tagName, !!b.closest('#profile'), document.querySelectorAll('#intelSw').length]; }")
    if k != ['switch', 'false', 'BUTTON', True, 1]: out.append(f'the power key {k}')
    for l, on in (('off', False), ('lit', True)):
        pg.evaluate("([l, on]) => { document.getElementById('profileEve').dataset.l = l; it.on = on; itSwSync(); }", [l, on]); pg.mouse.move(600, 600); pg.wait_for_timeout(60)
        a, c = pg.evaluate(LAMP, '#intelSw'), pg.evaluate(LAMP, '#profileEve')
        if a != c: out.append(f'the key {l}: not the EVE lamp\'s look {a} {c}')
    pg.evaluate("() => { it.on = false; itSwSync(); }"); pg.click('#intelSw'); pg.wait_for_timeout(300)
    if not (pg.evaluate('TL.front') == 'intel' and pg.is_visible('#intelPanel .it-pop') and not pg.evaluate('it.on')): out.append('not set up, pressed on another tab: Intel\'s settings open')
    ctx.close()
    ctx, pg = new(b, html, 1920, 911, errs, init='window.__noFsApi = true;'); s = pg.evaluate("() => [document.getElementById('intelSw').hidden, document.getElementById('itNotes').innerText.replace(/\\s+/g, ' ').trim(), document.querySelector('#intelPanel .it-lab').innerText]")
    if not (s[0] and s[1].startswith('Intel can’t run in this browser.') and s[2] == ''): out.append(f'a browser that can\'t run Intel: no key, the bar, no label {s}')
    else:
        pg.click('#itNotes .x-close'); pg.reload(); pg.wait_for_timeout(600); s = pg.evaluate("() => [document.getElementById('itNotes').hidden, document.querySelector('#intelPanel .it-lab').innerText.trim()]")
        if s != [True, 'Intel needs Chrome or Edge']: out.append(f'closed: it stays closed over a reload, the label remains {s}')
    ctx.close(); return out, errs

# [what sets it, the bar's start ('' none), its button, the label's start ('' none), its button]
OFF = "it.on = false; it.other = false; it.lockWhy = ''; it.err = ''; it.note = ''; it.perm = 'granted'; it.dir = it.dir || {name: 'x'}; it.dirName = 'Chatlogs'; it.set.channels = ['region.intel'];"
STATES = [
    ('running', "", '', '', '1DQ1-A', ''), ('moved here', "it.lockWhy = 'here';", '', '', 'Intel moved here', ''), ('off', OFF, '', '', 'Intel off', 'Turn on'), ('closed', OFF + "it.lockWhy = 'closed';", '', '', 'Intel off', 'Turn on'),
    ('not set up', OFF + "it.set.channels = [];", '', '', 'Intel isn’t set up', 'Set up'), ('the folder needs the OK', OFF + "it.perm = 'prompt';", '', '', 'Intel off', 'Turn on'),
    ('another tab', OFF + "it.other = true;", 'Intel is running in another tab.', 'Move Intel to this tab', '', ''), ('moved away', OFF + "it.other = true; it.lockWhy = 'moved';", 'Intel moved to another tab.', 'Move Intel back to this tab', '', ''), ('paused', OFF + "it.lockWhy = 'away';", 'Intel is paused', 'Move Intel to this tab', '', ''),
    ('refused', OFF + "it.perm = 'prompt'; it.err = 'Refused. (INTEL-02)';", 'Intel isn’t running.', 'Allow reading', '', ''), ('the folder lost', OFF + "it.err = 'Lost. (INTEL-02)';", 'Intel isn’t running.', 'Choose the folder again', '', ''), ('another error', OFF + "it.err = 'Names. (INTEL-03)';", 'Intel isn’t running.', '', '', ''),
    ('no character', "it.me = null; it.read = true;", 'No jumps and no alerts yet. Pick which character', 'Open Intel settings', '', ''), ('no system', "it.me = Object.assign({}, it.me, {sys: ''});", 'No jumps and no alerts yet.', '', '', ''), ('sound', "it.note = IT_WAKE_NOTE;", 'Intel’s sound is off.', 'Turn sound on', '1DQ1-A', '')]
SAY = """(t) => { const n = document.getElementById('itNotes'), q = (s) => [...document.querySelectorAll(s)].filter(e => e.checkVisibility() && e.offsetWidth), L = q('.it-lab')[0];
  return {bar: n.hidden ? '' : n.innerText.replace(/\\s+/g, ' ').trim(), n: n.querySelectorAll('.sys-l').length, bb: q('#itNotes button').map(b => b.textContent.trim()).join('|'), lab: L ? [...L.querySelectorAll('[data-it-st="more"]')].map(x => x.innerText.replace(/\\s+/g, ' ').trim()).join('') : '', lb: L ? [...L.querySelectorAll('[data-it-st="go"]')].map(x => x.textContent).join('') : ''}; }"""
def s_states(b, html):
    out, errs = [], []; ctx, pg = start(b, html, errs=errs)
    pg.evaluate("() => { it.gen++; clearInterval(it.ticker && it.ticker.id); itTick = () => {}; itTickerStop(); window.__k = {me: it.me, dir: it.dir, set: JSON.stringify(it.set)}; }")
    for nm, js, bar, bb, lab, lb in STATES:
        pg.evaluate("(js) => { it.on = true; it.other = false; it.lockWhy = ''; it.err = ''; it.note = ''; it.me = __k.me; it.set = JSON.parse(__k.set); (new Function(js))(); itRender(true); itHeaderSync(); }", js)
        for t in ('intel', 'wh'):
            pg.evaluate("(t) => { switchTab(t); itHeaderSync(); }", t); pg.wait_for_timeout(90); s = pg.evaluate(SAY, t)
            if not (s['bar'].startswith(bar) and bool(s['bar']) == bool(bar) and s['bb'] == bb and s['lab'].startswith(lab) and bool(s['lab']) == bool(lab) and s['lb'] == lb): out.append(f'{nm} on {t}: {s}, want the bar {bar!r} [{bb}], the label {lab!r} [{lb}]')
    # the label's age moves, its button doesn't: a press begun before is still a press
    pg.evaluate("() => { switchTab('intel'); it.err = ''; it.note = ''; it.me = __k.me; it.on = true; it.lastLine = Date.now() - 4000; itRender(true); itHeaderSync(); }"); L = box(pg, '#intelPanel .it-lab button'); pg.mouse.move(L[0] + 20, L[1] + 12); pg.mouse.down(); a = pg.inner_text('#intelPanel .it-lab .d'); pg.evaluate("() => { it.lastLine -= 2000; itStPaint(); }"); z = pg.inner_text('#intelPanel .it-lab .d'); pg.mouse.up(); pg.wait_for_timeout(60)
    if a == z or not pg.is_visible('#intelPanel .it-labp'): out.append(f'the label pressed while its age changes ({a} -> {z}): its details open')
    pg.keyboard.press('Escape'); pg.evaluate("switchTab('fit')"); pg.evaluate("() => { it.err = 'x'; itHeaderSync(); }"); pg.wait_for_timeout(60)
    if not pg.evaluate("document.getElementById('itNotes').hidden"): out.append('the bar is on the two map tabs only')
    # both maps in one place, no scroll, 0 to 4 lines
    for w, h in ((2560, 1300), (1920, 911), (1280, 800), (700, 900), (390, 780)):
        pg.set_viewport_size({'width': w, 'height': h})
        for n in (0, 1, 3, 4):
            pg.evaluate("(n) => { itBarLines = () => Array.from({length: n}, (_, i) => itBarHtml('Line', String(i))); itHeaderSync(); }", n); P = []
            for t, q in (('intel', '.it-map-box'), ('wh', '.wh-box')):
                pg.evaluate("(t) => { switchTab(t); itHeaderSync(); }", t); pg.wait_for_timeout(170); m = pg.evaluate(MAPS); r = box(pg, q); f = box(pg, '#siteFoot'); P.append(r)
                if m['s'] > 0 and r[3] - r[1] > 405 or m['w'] > 0 or not r or r[3] > f[1] + 1: out.append(f'{w} x {h}, {n} lines, {t}: the page scrolls or the map meets the footer {m} {r} {f}')
            if not near(P[0], P[1]): out.append(f'{w} x {h}, {n} lines: the two maps aren\'t in the same place {P}')
            k = pg.evaluate("document.querySelectorAll('#itNotes .sys-l').length")
            if k != min(n, 4) or (n == 4 and '+1 more' not in pg.inner_text('#itNotes')): out.append(f'{n} lines: the bar shows {k}')
    ctx.close(); return out, errs

def s_feed(b, html):
    out, errs = [], []; ctx, pg = start(b, html, errs=errs); V = "() => JSON.stringify(itm.view)"
    t = ' '.join(pg.inner_text('.it-tk').split())
    if not (t.startswith('T5ZI-S 1 neutral') and '1 jump ·' in t and 'in the Feed' in t): out.append(f'the shut line: the newest row {t!r}')
    v0 = pg.evaluate(V); pg.click('.it-tk'); pg.wait_for_timeout(150); F = box(pg, '.it-feedcol'); M = box(pg, '.it-map-box')
    if not (abs(F[3] - F[1] - 340) < 2 and F[3] <= M[3] and pg.is_visible('#itFeedList .it-fd') and pg.get_attribute('.it-tk', 'aria-expanded') == 'true' and not pg.is_visible('.it-rz')): out.append(f'pressed: the drawer, 340 px {F}')
    k = box(pg, '.it-tk'); x, y = k[0] + 200, k[1] + 12; pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x, y - 60, steps=4); pg.mouse.move(x, y - 120, steps=4); pg.mouse.up(); pg.wait_for_timeout(150); F = box(pg, '.it-feedcol')
    if not (abs(F[3] - F[1] - 460) < 3 and pg.is_visible('.it-rz')): out.append(f'pulled up 120 px: 460 px tall, the reset button {F}')
    if pg.evaluate(V) != v0: out.append('dragging the drawer moved the map')
    pg.focus('.it-tk'); pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(80); F = box(pg, '.it-feedcol')
    if abs(F[3] - F[1] - 440) > 3: out.append(f'arrow down on it: 20 px less {F}')
    pg.evaluate("itMapCenter()"); c = pg.evaluate("() => [itm.view.ty + itm.P[2 * itm.home + 1] * itm.view.k, itm.H - document.querySelector('.it-feedcol').offsetHeight - 8]")
    if abs(c[0] - c[1] / 2) > 2: out.append(f'centred on you: in the middle of the map above the drawer {c}')
    # a redraw with new rows above keeps the one being read
    pg.evaluate("() => { it.set.feedH = 160; itFeedPlace(); const B = document.querySelector('.it-fbody'); B.scrollTop = 90; }"); pg.wait_for_timeout(80)
    top = "() => { const B = document.querySelector('.it-fbody'), t = B.getBoundingClientRect().top, r = [...B.querySelectorAll('.it-fd')].find(x => x.getBoundingClientRect().bottom > t); return [r.dataset.itFe, Math.round(r.getBoundingClientRect().top - t)]; }"
    a = pg.evaluate(top); W(pg, F_INTEL, line(time.time(), 'Scout Alt', 'PR-8CA Marrek Ketter')); pg.wait_for_function('it.feed.length >= 4', timeout=9000); pg.wait_for_timeout(400); z = pg.evaluate(top)
    if a[0] != z[0] or abs(a[1] - z[1]) > 2: out.append(f'a new row above: the row being read stays {a} -> {z}')
    pg.evaluate("itRender(true)"); z = pg.evaluate(top)
    if a[0] != z[0] or abs(a[1] - z[1]) > 2: out.append(f'the card redrawn: the row being read stays {a} -> {z}')
    pg.reload(); pg.wait_for_timeout(700); s = pg.evaluate("() => [it.set.feedOpen, document.querySelector('.it-feedcol').classList.contains('op')]")
    if s != [True, True]: out.append(f'open is remembered over a reload {s}')
    pg.evaluate("() => { it.set.feedH = 400; itFeedPlace(); }"); pg.click('.it-rz'); pg.wait_for_timeout(80); F = box(pg, '.it-feedcol'); st = pg.evaluate("JSON.parse(localStorage.getItem('dscanIntel')).feedH")
    if abs(F[3] - F[1] - 340) > 2 or st is not None: out.append(f'the reset button: 340 px again {F} {st}')
    pg.click('.it-tk'); pg.wait_for_timeout(80)
    if pg.is_visible('#itFeedList') or pg.evaluate("JSON.parse(localStorage.getItem('dscanIntel')).feedOpen") is not False: out.append('pressed again: shut, and remembered')
    ctx.close()
    # beside Filters and Near You, or taking turns
    ctx, pg = start(b, html, errs=errs); pg.click('.it-tk'); pg.click('.it-map-fcur'); pg.wait_for_timeout(120); F, C = box(pg, '.it-feedcol'), box(pg, '.it-map-fbtns'); M = box(pg, '.it-map-box')
    if not (C and F[0] >= C[2] + 4 and F[3] - F[1] > 300): out.append(f'Filters open: the Feed starts right of them {F} {C}')
    pg.click('[data-it-ny]'); pg.wait_for_timeout(150); F, N = box(pg, '.it-feedcol'), box(pg, '#itNearCol')
    if not (N and F[0] >= N[2] + 4 and N[3] >= M[3] - 12 and N[1] - M[1] < 60 and box(pg, '.it-map-fbtns') is None): out.append(f'Near You open: Filters shut, the Feed right of it, its full height {F} {N}')
    pg.set_viewport_size({'width': 760, 'height': 800}); pg.wait_for_timeout(300)
    for a, q, other in (('.it-tk', '#itFeedList', '#itNearCol'), ('[data-it-ny]', '#itNearCol', '#itFeedList'), ('.it-tk', '#itFeedList', '#itNearCol'), ('.it-map-fcur', '.it-map-fbtns', '#itFeedList')):
        if not pg.is_visible(q): pg.click(a)
        pg.wait_for_timeout(150); F, O = box(pg, '.it-feedcol'), box(pg, q)
        if not pg.is_visible(q) or pg.is_visible(other) or (q != '#itFeedList' and O[3] > F[1] and q == '#itNearCol'): out.append(f'760 px: {a} opens {q} alone, above the Feed\'s line {O} {F}')
    ctx.close()
    # in the map's middle, shut and open; Filters or Near You move it right only as far as they need, then make it narrower
    ctx, pg = start(b, html, 1920, 911, errs)
    for w in (2560, 1920, 1500, 1300, 1000):
        pg.set_viewport_size({'width': w, 'height': 911}); pg.wait_for_timeout(250); M = box(pg, '.it-map-box')
        for op in (False, True):
            if pg.evaluate('!!it.set.feedOpen') != op: pg.click('.it-tk'); pg.wait_for_timeout(120)
            F = box(pg, '.it-feedcol')
            if abs((F[0] + F[2]) - (M[0] + M[2])) > 2 or F[2] - F[0] > 1441 or F[0] - M[0] < 44: out.append(f'{w} px, {"open" if op else "shut"}: the Feed in the middle of the map {F} {M}')
        mid, wide = F[0], F[2] - F[0]; pg.click('[data-it-ny]'); pg.wait_for_timeout(200); F, N = box(pg, '.it-feedcol'), box(pg, '#itNearCol')
        if not N or F[0] < N[2] + 4 or F[2] > M[2] - 6 or abs(F[0] - max(mid, N[2] + 8)) > 3: out.append(f'{w} px: Near You open, the Feed moved only as far as it needs {F} {N}, the middle {mid}')
        if F[2] - F[0] < wide - 2 and F[2] < M[2] - 12: out.append(f'{w} px: narrower only when there is no room {F} {wide}')
        pg.click('[data-it-ny]'); pg.wait_for_timeout(200)
        if abs(box(pg, '.it-feedcol')[0] - mid) > 2: out.append(f'{w} px: Near You shut, back in the middle')
    ctx.close()
    # a first visit: the example in the drawer; the legend on both maps
    ctx, pg = new(b, html, errs=errs); t = ' '.join(pg.inner_text('.it-tk').split())
    if not t.startswith('EXAMPLE What Intel looks like') or pg.is_visible('.itx'): out.append(f'a first visit: the drawer shut, its line says EXAMPLE {t!r}')
    pg.click('.it-tk'); pg.wait_for_timeout(200)
    if not pg.is_visible('.it-fbody .itx .itx-notes') or pg.is_visible('.it-fbar'): out.append('opened: the example alone')
    for tab, q in (('intel', '#intelPanel'), ('wh', '#whPanel')):
        pg.evaluate("(t) => switchTab(t)", tab); pg.wait_for_timeout(120); h = pg.is_visible(f'{q} .it-map-leg'); pg.click(f'{q} [data-it-lg]'); g = pg.is_visible(f'{q} .it-map-leg'); pg.click(f'{q} [data-it-lg]')
        if h or not g or pg.is_visible(f'{q} .it-map-leg'): out.append(f'{tab}: the legend behind its button')
    # the open legend beside an open panel, above the Feed, clear of the overview map, whichever was opened first (the hand test: it lay over Routes)
    hit = lambda a, c: bool(a and c and a[0] < c[2] - 1 and c[0] < a[2] - 1 and a[1] < c[3] - 1 and c[1] < a[3] - 1)
    for w in (1920, 1300, 1000):
        ctx, pg = start(b, html, w, 911, errs); pg.click('#intelPanel [data-it-lg]')
        for a in (None, '[data-it-ny]', '.it-map-fcur', '[data-it-whl]', '.it-tk', '.it-map-fcur'):
            if a == '[data-it-whl]': pg.hover('[data-im-f="wh"]')
            if a: pg.click(a); pg.wait_for_timeout(150)
            T = pg.evaluate("() => { const l = document.querySelector('#intelPanel .it-map-leg'), H = [...l.querySelectorAll('h4')]; return [H.map(h => h.textContent).join(), H.every(h => parseFloat(getComputedStyle(h).marginTop) === 0), [...l.querySelectorAll('.wh-lk > span:first-child')].every(s => s.firstElementChild ? s.firstElementChild.getBoundingClientRect().width > 3 : s.textContent === '✕'), l.scrollWidth - l.clientWidth]; }")
            if T[:3] != ['Systems,Reports,Lines', True, True] or T[3] > 1: out.append(f'{w} px: Intel\'s legend, a drawn sample in each row under its headings {T}')
            L = box(pg, '#intelPanel .it-map-leg'); bad = [s for s in ('#itNearCol', '.it-map-fbtns', '.it-feedcol', '.it-whp', '#intelPanel .it-lgb') if pg.is_visible(s) and hit(L, box(pg, s))]
            if not L or bad: out.append(f'{w} px, Intel, after {a}: the legend over {bad} {L}')
        # ... and the Wormholes legend shows the map's own drawings, each in its colour, whole on the screen or scrolled
        pg.evaluate("() => { switchTab('wh'); whAddSys(31000005); whAddSys(30000142); whPaint(true); }"); pg.wait_for_timeout(200); pg.click('#whPanel [data-it-lg]')
        G = pg.evaluate("""() => { const l = document.querySelector('#whPanel .it-map-leg'), px = (cv) => { const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data, n = {}; for(let i = 0; i < d.length; i += 4) if(d[i + 3] > 200){ const k = d[i] > d[i + 1] + 60 && d[i] > d[i + 2] + 60 ? 'red' : d[i + 2] > d[i] + 60 ? 'cyan' : 'x'; n[k] = (n[k] || 0) + 1; } return n; };
          const A = [...l.querySelectorAll('canvas[data-wh-leg]')], q = (k) => px(A.find(c => c.dataset.whLeg === k)); return {n: A.length, blank: A.filter(c => !Object.keys(px(c)).length).map(c => c.dataset.whLeg), st: WH_ST.every(([k]) => A.some(c => c.dataset.whLeg === 'st:' + k)), eff: Object.values(WH_EFF).every(k => A.some(c => c.dataset.whLeg === 'eff:' + k)),
            crit: q('ln:lt2d:critical').red || 0, plain: q('ln:lt2d').red || 0, ring: q('gg:20').cyan || 0, soon: q('gg:3').cyan || 0, sw: l.scrollWidth - l.clientWidth, t: l.innerText}; }""")
        if G['blank'] or not G['st'] or not G['eff'] or not G['crit'] or G['plain'] or not G['ring'] or G['soon'] or G['sw'] > 1 or '? = ship size not set' not in G['t']: out.append(f'{w} px: the Wormholes legend drawn with the map\'s own samples {G}')
        for k in (None, 'rt', 'sum'):
            if k: pg.click(f'[data-wh-rp="{k}"]'); pg.wait_for_timeout(150)
            L = box(pg, '#whPanel .it-map-leg'); bad = [s for s in ('#whPnRt', '#whPnSum', '.wh-mini', '#whPanel .it-lgb') if pg.is_visible(s) and hit(L, box(pg, s))]
            if not L or bad or (k and not pg.is_visible('#whPnRt' if k == 'rt' else '#whPnSum')): out.append(f'{w} px, Wormholes, {k} open: the legend over {bad} {L}')
        # a k-space system's menu shows it on Intel's map, marked; a wormhole's has no such item (the owner)
        q = [pg.evaluate("(id) => { whMenuOpen(id, 500, 200); return !!document.querySelector('.wh-smenu [data-wh-m=\"show\"]'); }", i) for i in (31000005, 30000142)]
        if q != [False, True]: out.append(f'{w} px: Show on the Intel map for a k-space system only {q}')
        else:
            pg.click('.wh-smenu [data-wh-m="show"]'); pg.wait_for_timeout(250); q = pg.evaluate("[TL.front, itm.ping === itGraphGet().at.get(30000142), document.querySelector('.it-map-ping').hidden]")
            if q != ['intel', True, False]: out.append(f'{w} px: Show on the Intel map: there, marked {q}')
        ctx.close()
    # a phone: no room beside Near You, so the legend lies over it, all of it to be read; a pick's buttons stay while its tooltip is open
    ctx, pg = start(b, html, 390, 780, errs); pg.evaluate("() => { it.set.feedOpen = false; itNearToggle(true); }"); pg.wait_for_timeout(200); pg.click('#intelPanel [data-it-lg]'); pg.wait_for_timeout(100)
    q = pg.evaluate("() => { const l = document.querySelector('#intelPanel .it-map-leg'), r = l.getBoundingClientRect(); return [[.1, .5, .9].map(f => l.contains(document.elementFromPoint(r.left + r.width * f, r.top + r.height / 2))), r.width > 300]; }")
    if q != [[True] * 3, True]: out.append(f'390 px: the legend over Near You {q}')
    pg.click('#intelPanel [data-it-lg]'); n = pg.evaluate("() => { itNearToggle(false); const g = itGraphGet(), T = itMapTable(), i = T.adj[itm.home][0], k = () => itm.tip.querySelectorAll('[data-it-rp-go]').length; itRpPick(g.ids[i]); const a = k(); itMapPing(-1); itMapTip(...itm.tipAt); const z = k(); itMapTip(-1); itMapTip(i, 50, 50); return [a, z, k()]; }")
    if not (n[0] and n[1] == n[0] and n[2] == 0): out.append(f'390 px: a picked system\'s send buttons stay while its tooltip is open, whatever the mark does {n}')
    ctx.close()
    # Paths to you: its own zoom buttons and the top line clear of the gear, the info button and the label; a phone shows only Fit
    for w in (1280, 390):
        ctx, pg = start(b, html, w, 800, errs); pg.evaluate("itMapFilterSet('paths')"); pg.wait_for_timeout(300); Z = [box(pg, f'[data-pt-z="{k}"]') for k in ('in', 'out', 'fit')]
        if [bool(z) for z in Z] != [w > 600, w > 600, True] or any(not apart(z, box(pg, q)) for z in Z for q in ('#intelPanel .it-head .it-gear', '#intelPanel .it-head .info-btn', '#intelPanel .it-lab')): out.append(f'{w} px, Paths to you: its buttons clear of the gear and the info button {Z}')
        ctx.close()
    # a map moved by hand keeps its place and zoom when a line comes or goes in the bar
    ctx, pg = start(b, html, errs=errs); pg.evaluate("itMapZoom(900, 300, 1.4)"); V = "() => { const i = itm.home; return [itm.Q[2 * i] - itm.W / 2, itm.Q[2 * i + 1] - itm.H / 2, itm.view.k * itm.G]; }"; a = pg.evaluate(V); h = pg.evaluate('itm.H')
    pg.evaluate("() => { it.note = 'A line'; itHeaderSync(); }"); pg.wait_for_timeout(400); z = pg.evaluate(V)
    if pg.evaluate('itm.H') >= h or any(abs(x - y) > 2 for x, y in zip(a, z)): out.append(f'a line in the bar: the map shorter, what you looked at still there {a} -> {z}')
    ctx.close(); return out, errs

FN = "() => { const f = document.querySelector('.it-map-fn'), r = f.getBoundingClientRect(), o = getComputedStyle(f); return {t: o.opacity === '0' || o.visibility === 'hidden' ? '' : f.textContent, m: (r.top + r.bottom) / 2, l: r.left}; }"
def s_filters(b, html):
    out, errs = [], []; ctx, pg = start(b, html, errs=errs); pg.click('.it-map-fcur'); pg.wait_for_timeout(100)
    def at(k): r = box(pg, f'[data-im-f="{k}"]'); return (r[1] + r[3]) / 2, r[2]
    for k, nm in (('kills', 'Kills from Intel'), ('region', 'Region'), ('wh', 'Wormholes')):
        pg.hover(f'[data-im-f="{k}"]'); pg.wait_for_timeout(450); f = pg.evaluate(FN); y, x = at(k)
        if not (f['t'].startswith(nm) and abs(f['m'] - y) < 2 and f['l'] > x) or pg.get_attribute(f'[data-im-f="{k}"]', 'title') or not pg.get_attribute(f'[data-im-f="{k}"]', 'aria-description'): out.append(f'hovering {k}: the line beside it, no second tooltip {f} {y}')
    # the name line and the way to it belong to the filter: nothing of the map behind is pointed at or pressed, a press on the name is the filter's (the hand test)
    pg.hover('[data-im-f="kills"]'); pg.wait_for_timeout(400); y, x = at('kills'); f = box(pg, '.it-map-fn')
    for q in [x + 12, x + 34, f[0] + 5, (f[0] + f[2]) / 2, f[2] - 5]:
        pg.mouse.move(q, y); pg.wait_for_timeout(60); h = pg.evaluate("([x, y]) => [document.elementFromPoint(x, y).tagName, itm.hover, document.querySelector('.it-map-fn').textContent.startsWith('Kills from Intel')]", [q, y])
        if h[0] == 'CANVAS' or h[1] not in (-1, None) or not h[2]: out.append(f'the pointer at {q:.0f}, on the filter\'s name or the way to it: not on the map behind {h}')
    o0 = pg.evaluate("[!!itMapSt().only.kills, itm.pinned.size]"); pg.mouse.click((f[0] + f[2]) / 2, y); pg.wait_for_timeout(100); o1 = pg.evaluate("[!!itMapSt().only.kills, itm.pinned.size]"); pg.mouse.click((f[0] + f[2]) / 2, y)
    if o1 != [not o0[0], o0[1]]: out.append(f'a press on the name: the filter, not the map {o0} {o1}')
    pg.click('[data-im-f="reports"]'); pg.mouse.move(1200, 500); pg.wait_for_timeout(450); f = pg.evaluate(FN)
    if not f['t'].startswith('Intel reports') or abs(f['m'] - at('reports')[0]) > 2: out.append(f'pressed: the one just pressed {f}')
    pg.wait_for_timeout(pg.evaluate('IT_MAP_NAME_MS') + 400); f = pg.evaluate(FN)
    if f['t']: out.append(f'then it goes {f}')
    pg.focus('[data-im-f="sec"]'); pg.keyboard.press('Tab'); pg.keyboard.press('Shift+Tab'); pg.wait_for_timeout(450); f = pg.evaluate(FN)
    if not f['t'].startswith('Security'): out.append(f'by keyboard {f}')
    # the left-hand buttons on both maps: a line beside the one pointed at or reached by keys, no second tooltip, none once its panel is open
    RL = "() => { const e = document.querySelector('.rl-n'), r = e && !e.hidden && e.getBoundingClientRect(); return r ? [e.innerText, r.left, (r.top + r.bottom) / 2] : null; }"; pg.evaluate("itMapFbarOpen(false)")
    for tab, L in (('intel', (('#intelPanel [data-fv-btn]', 'Favorites '), ('.it-map-fcur', 'Filters '), ('[data-it-ny]', 'Near You '), ('#intelPanel .it-lgb', 'Legend '))), ('wh', (('#whPanel [data-fv-btn]', 'Favorites '), ('[data-wh-rp="sum"]', 'System '), ('[data-wh-rp="rt"]', 'Routes ')))):
        pg.evaluate("(t) => { switchTab(t); if(t === 'wh'){ whAddSys(30000142); whPaint(true); } }", tab); pg.wait_for_timeout(200)
        for q, nm in ((('.it-map-zoom [data-im-z="in"]', 'Zoom in '), ('#intelPanel .it-head .it-gear', 'Intel settings'), ('#intelPanel .it-head summary.info-btn', 'How ')) if tab == 'intel' else (('[data-wh-z="sel"]', 'Select a group '), ('.wh-ctl [data-wh-pop="mass"]', 'Mass work out'), ('.wh-gear', 'Wormholes settings'))):   # the top row's: under the button, inside the map
            pg.hover(q); pg.wait_for_timeout(60); r, B, M = pg.evaluate("() => { const e = document.querySelector('.rl-n'), r = e && !e.hidden && e.getBoundingClientRect(); return r ? [e.innerText, r.left, r.top, r.right] : null; }"), box(pg, q), box(pg, '#intelPanel .it-map-box' if tab == 'intel' else '.wh-box')
            if not r or not r[0].startswith(nm) or not (B[3] < r[2] < B[3] + 14) or r[1] < M[0] or r[3] > M[2] or pg.get_attribute(q, 'title'): out.append(f'{tab}: pointing at {q}: {r} {B}')
            pg.mouse.move(1000, 450); pg.wait_for_timeout(60)
        for q, nm in L:
            pg.hover(q); pg.wait_for_timeout(60); r, B = pg.evaluate(RL), box(pg, q); t = pg.get_attribute(q, 'title')
            if not r or not r[0].startswith(nm) or r[1] < B[2] or abs(r[2] - (B[1] + B[3]) / 2) > 2 or t: out.append(f'{tab}: pointing at {q}: {r} {B} {t!r}')
            pg.mouse.move(1000, 450); pg.wait_for_timeout(60)
            if pg.evaluate(RL) or not pg.get_attribute(q, 'title'): out.append(f'{tab}: {q}: gone once the pointer leaves, its title back')
    pg.hover('[data-wh-rp="rt"]'); pg.click('[data-wh-rp="rt"]'); pg.mouse.move(1000, 450); pg.hover('[data-wh-rp="rt"]'); pg.wait_for_timeout(60)
    if pg.evaluate(RL): out.append('none on a button whose panel is open')
    pg.click('[data-wh-rp="rt"]'); pg.evaluate("() => { switchTab('intel'); itMapFbarOpen(true); }"); pg.mouse.move(1000, 450)
    b0 = pg.evaluate("() => { const b = document.querySelector('.it-map-fcur'); return [b.getAttribute('aria-pressed'), (b.querySelector('.it-map-fbd') || {}).textContent, b.title]; }")
    if b0[0] != 'true' or b0[1] != '1' or '1 Only filter on' not in b0[2]: out.append(f'the Filters button: pressed, how many Only filters are on {b0}')
    # the search box's suggestions lie over the left column's buttons, not under them
    pg.fill('.it-rp-search input', 'QX'); pg.wait_for_timeout(200); c = pg.evaluate("() => [...document.querySelectorAll('.it-rp-search li')].slice(0, 4).map(l => { const r = l.getBoundingClientRect(), e = document.elementFromPoint(r.left + 20, r.top + r.height / 2); return !!e && l.contains(e); })")
    if not c or not all(c): out.append(f'the search box: each suggestion can be pressed at its left end {c}')
    pg.keyboard.press('Escape'); pg.fill('.it-rp-search input', ''); pg.evaluate("document.activeElement.blur()")
    # the match count
    mt = "() => [document.querySelector('.it-map-mt').innerText.replace(/\\s+/g, ' ').trim(), itm.mtStep, itm.mt.list.length]"
    s0 = pg.evaluate(mt); A = [box(pg, '[data-it-mts="-1"]'), box(pg, '[data-it-mts="1"]')]; n = s0[2]; seen = []
    if not s0[0].startswith(f'{n} matches nearest first') or n < 3: out.append(f'the match count {s0}')
    for _ in range(n + 1): pg.click('[data-it-mts="1"]'); pg.wait_for_timeout(40); seen.append(pg.evaluate(mt)[1])
    for _ in range(2): pg.click('[data-it-mts="-1"]'); pg.wait_for_timeout(40); seen.append(pg.evaluate(mt)[1])
    if seen != [*range(n), 0, n - 1, n - 2]: out.append(f'next {n + 1} times, then back twice: round both ways {seen}')
    # the system just picked is marked: on it, zoomed in or dragged too, until the next pick or 30 s (the hand test)
    PG = "() => { const e = document.querySelector('.it-map-ping'), r = e.getBoundingClientRect(), c = itm.cv.getBoundingClientRect(), i = itm.ping; return [!e.hidden, i, i >= 0 ? Math.hypot(r.left + r.width / 2 - c.left - itm.Q[2 * i], r.top + r.height / 2 - c.top - itm.Q[2 * i + 1]) : -1, r.width]; }"
    # its name on the map at every zoom, once (the map's own name under the circle steps aside), and gone with the mark
    nm = pg.evaluate("() => { const n = itGraphGet().ids.length, rs = [], v = {...itm.view}, i = itm.ping, k = (j) => itm.labels.filter(l => l[0] === j).length + (itm.nameBoxes || []).filter(b => Math.abs((b[0] + b[2]) / 2 - itm.Q[2 * j]) < 1 && b[1] > itm.Q[2 * j + 1] && b[1] < itm.Q[2 * j + 1] + 60).length; let q = -1; for(let j = 0; j < n; j++) if(j !== itm.home && !itm.rep.has(j) && !itm.wh.mark.has(j) && itm.D[j] > 2){ q = j; break; } itRpPick(itGraphGet().ids[q]); itMapTip(-1); for(const z of [.3, 1, 30]){ itMapZoom(itm.Q[2 * q], itm.Q[2 * q + 1], z); itMapDraw(); rs.push([itm.stage, k(q)]); } itMapPingOff(-2); rs.push([itm.stage, k(q)]); itMapZoom(itm.Q[2 * q], itm.Q[2 * q + 1], .1); itMapDraw(); itMapPing(q); itMapRefresh(); const on = k(q); itMapPingOff(-2); rs.push([on, k(q)]); itm.view = v; itMapPing(i); itMapDraw(); return rs; }")
    if [x[1] for x in nm[:4]] != [1] * 4 or nm[2][0] != 2 or nm[0][0] == 2 or nm[4] != [1, 0]: out.append(f'the system just picked is named once at every zoom, and its name goes with the mark {nm}')
    g0 = pg.evaluate(PG); i0 = pg.evaluate("itm.mt.list[itm.mtStep]"); pg.evaluate("() => { itMapZoom(itm.W / 2 + 90, itm.H / 2, 1.7); itm.view.tx += 60; itMapDraw(); }"); g1 = pg.evaluate(PG)
    pg.click('[data-it-mts="1"]'); g2 = pg.evaluate(PG); pg.evaluate("() => { const g = itGraphGet(); itRpPick(g.ids[itm.home]); }"); g3 = pg.evaluate(PG); ho = pg.evaluate('itm.home')
    if not (g0[0] and g0[1] == i0 and g0[2] < 2 and g1[0] and g1[1] == i0 and g1[2] < 2 and g2[0] and g2[1] != i0 and g2[2] < 2 and g3[0] and g3[1] == ho and g3[2] < 2): out.append(f'the system just picked is marked, one at a time {g0} {g1} {g2} {g3} {i0} {ho}')
    # another system pressed on the map, or ⌖: the mark goes; a press on the marked one leaves it
    XY = "(i) => { const r = itm.cv.getBoundingClientRect(); return [r.left + itm.Q[2 * i], r.top + itm.Q[2 * i + 1]]; }"; res = []
    for how in ('same', 'other', 'me'):
        t = pg.evaluate("() => { const g = itGraphGet(), i = itm.mt.list[0]; itRpPick(g.ids[i]); itMapTip(-1); const X = (j) => itm.Q[2 * j], Y = (j) => itm.Q[2 * j + 1]; let o = -1; for(let j = 0; j < itm.D.length; j++) if(j !== i && j !== itm.home && itm.D[j] > 0 && X(j) > 420 && X(j) < itm.W - 420 && Y(j) > 120 && Y(j) < itm.H - 120 && Math.hypot(X(j) - X(i), Y(j) - Y(i)) > 30){ o = j; break; } return [i, o]; }")
        if how == 'me': pg.click('[data-im-z="me"]')
        else: pg.mouse.click(*pg.evaluate(XY, t[how == 'other']))
        pg.wait_for_timeout(80); res.append(pg.evaluate(PG)[0])
    if res != [True, False, False]: out.append(f'the mark stays on its own system\'s press and goes with another\'s or the crosshair {res}')
    pg.evaluate("() => { itm.pinned.clear(); itMapClrPaint(); const T = setTimeout; window.setTimeout = (f, ms, ...a) => T(f, ms === IT_MAP_PING_MS ? 300 : ms, ...a); }"); pg.click('[data-it-mts="1"]'); pg.wait_for_timeout(700); g4 = pg.evaluate(PG)
    if g4[0] or pg.evaluate('IT_MAP_PING_MS') != 30000: out.append(f'the mark goes after 30 s {g4}')
    while pg.evaluate('itm.mtStep') != n - 2: pg.click('[data-it-mts="1"]')
    s1 = pg.evaluate(mt); p = pg.evaluate("() => { const i = itm.mt.list[itm.mtStep], v = itm.view; return [v.tx + itm.P[2 * i] * v.k, itMapFreeX()]; }")
    if f'{n - 1} of {n}' not in s1[0] or abs(p[0] - p[1]) > 1: out.append(f'it names the system shown, in the middle {s1} {p}')
    if not (near(A[0], box(pg, '[data-it-mts="-1"]'), .6) and near(A[1], box(pg, '[data-it-mts="1"]'), .6)): out.append('its arrows moved')
    for w, h in ((1920, 911), (1280, 800), (900, 800), (390, 780)):
        pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(300)
        for op in ('', 'ny'):
            pg.evaluate("(o) => { itMapFbarOpen(false); itNearToggle(o === 'ny'); itMapDraw(); }", op); pg.wait_for_timeout(120); m, M = box(pg, '.it-map-mtw'), box(pg, '.it-map-box'); a = pg.evaluate("itMapFree()[0]"); a = max(a, 60 if w < 600 else 0)
            if w < 600 and op:
                if m: out.append(f'{w} px: Near You open on a phone, the match count under it {m}')
                continue
            cl = [q for q in ('.it-rp-search', '#intelPanel .it-lab', '.it-map-zoom', '#intelPanel .it-head', '#itNearCol') if not apart(m, box(pg, q))]
            if cl or abs((m[0] + m[2]) / 2 - (M[0] + 1 + (a + M[2] - M[0] - 2) / 2)) > 3 or m[1] - M[1] > 130: out.append(f'{w} px {op}: the match count centred at the top, clear of {cl} {m} {M} {a}')
    ctx.close(); return out, errs

NOTE = "() => { const n = [...document.querySelectorAll('.it-rp-note')].find(x => !x.hidden); if(!n) return null; const r = n.getBoundingClientRect(), b = n.parentNode.getBoundingClientRect(); return {t: n.querySelector('.pl-t').textContent, s: n.querySelector('.pl-s').textContent, stars: n.querySelectorAll('.pl-r circle:not(.pl-go)').length, warn: n.classList.contains('warn'), mid: (r.top + r.bottom) / 2 - b.top, top: r.top - b.top, x: (r.left + r.right) / 2, h: b.height, role: n.getAttribute('role')}; }"
def s_note(b, html):
    out, errs = [], []; ctx, pg = start(b, html, errs=errs)
    sent = "() => { itRp.at = '%s'; itRpNote({t: 'Destination set', sent: true, n: 4, head: '3-DMQT', lines: [['d', 'one']]}); }"
    for tab, at in (('intel', ''), ('wh', 'wh')):
        pg.evaluate("(t) => switchTab(t)", tab); pg.wait_for_timeout(150); pg.evaluate(sent % at); pg.wait_for_timeout(450); n = pg.evaluate(NOTE)
        if not (n and n['t'] == 'Destination set' and n['s'] == '3-DMQT' and n['stars'] == 4 and n['role'] == 'status' and not n['warn'] and n['top'] > 40 and n['mid'] < n['h'] / 3): out.append(f'{tab}: a sent note in the upper third {n}'); continue
        q = ['.it-rp-search', '#intelPanel .it-lab', '.it-map-zoom', '.it-map-mtw'] if tab == 'intel' else ['.wh-topl', '.wh-ctl']; r = box(pg, '.it-map-box > .it-rp-note' if tab == 'intel' else '.wh-box > .it-rp-note')
        if any(not apart(r, box(pg, x)) for x in q): out.append(f'{tab}: the note is clear of the controls {r}')
    pg.evaluate("switchTab('intel')"); pg.evaluate(sent % ''); pg.wait_for_timeout(300)
    pg.evaluate("() => { it.feed = it.feed.slice(1); itRender(true); }"); an = pg.evaluate("document.querySelector('.it-map-box > .it-rp-note').getAnimations({subtree: true}).length")
    if an: out.append(f'the card drawn again: the note played once, not again ({an} animations)')
    r = box(pg, '.it-map-box > .it-rp-note'); pg.mouse.move((r[0] + r[2]) / 2, (r[1] + r[3]) / 2); pg.wait_for_timeout(200); pg.evaluate(sent % ''); pg.wait_for_timeout(8200)   # shown under a pointer that is there already
    if not pg.evaluate(NOTE): out.append('the pointer on it: it waits')
    pg.mouse.move(900, 700); pg.wait_for_timeout(8200)
    if pg.evaluate(NOTE): out.append('a sent one goes by itself')
    # short: what needs you and each line's short form; the whole text under Details, which then stays (the hand test)
    pg.evaluate("() => { itRp.at = ''; itRpNote({t: 'Route sent', sent: true, n: 10, head: 'Turnur, 10 jumps', lines: [['d', 'A long line about the exit.', 'Leave by the exit'], ['it-rp-w', 'A camp on the way'], ['d', 'A long line about waypoints.']]}); }"); pg.wait_for_timeout(300)
    T = lambda: pg.inner_text('.it-map-box > .it-rp-note'); a = T(); h0 = box(pg, '.it-map-box > .it-rp-note')
    if 'Leave by the exit' not in a or 'A camp on the way' not in a or 'A long line' in a or h0[3] - h0[1] > 175: out.append(f'a sent note is short {a!r} {h0}')
    pg.click('[data-it-rp-more]'); pg.mouse.move(900, 700); z = T()
    if z.count('A long line') != 2 or 'Leave by the exit' in z or 'A camp on the way' not in z or pg.get_attribute('[data-it-rp-more]', 'aria-expanded') != 'true': out.append(f'Details: the whole text {z!r}')
    pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(8600)
    if not pg.evaluate(NOTE): out.append('with Details open it stays')
    pg.evaluate("() => { itRp.at = ''; itRpNote({offline: true, mode: 'eve', i: 1, id: 0}); }"); pg.wait_for_timeout(9800); n = pg.evaluate(NOTE)
    if not (n and n['t'] == 'Not sent' and n['warn'] and pg.is_visible('.it-rp-note [data-it-rp-force]')): out.append(f'a problem stays, amber, with its button {n}')
    pg.click('.it-map-box > .it-rp-note .x-close'); pg.wait_for_timeout(60)
    if pg.evaluate(NOTE): out.append('closed')
    ctx.close(); return out, errs

def s_phone(b, html):
    out, errs = [], []; ctx, pg = start(b, html, 390, 780, errs, True); c = ctx.new_cdp_session(pg); M = box(pg, '.it-map-box'); x, y = M[0] + 230, M[1] + 330; V = "() => [itm.view.tx, itm.view.ty, itm.view.k]"
    def t(ty, pts): c.send('Input.dispatchTouchEvent', {'type': ty, 'touchPoints': [{'x': a, 'y': z} for a, z in pts]})
    v = pg.evaluate(V); t('touchStart', [(x, y)])
    for i in range(1, 7): t('touchMove', [(x - 10 * i, y - 15 * i)])
    t('touchEnd', []); pg.wait_for_timeout(150); w = pg.evaluate(V)
    if not (w[0] - v[0] < -30 and w[1] - v[1] < -50 and w[2] == v[2]) or pg.evaluate('scrollY') != 0: out.append(f'one finger moves the map, not the page {v} -> {w}')
    v = w; t('touchStart', [(x - 20, y), (x + 20, y)])
    for i in range(1, 6): t('touchMove', [(x - 20 - 8 * i, y), (x + 20 + 8 * i, y)])
    t('touchEnd', []); pg.wait_for_timeout(150); w = pg.evaluate(V)
    if not w[2] > v[2] * 1.5: out.append(f'two fingers zoom it {v} -> {w}')
    sm = pg.evaluate("() => [...document.querySelectorAll('#intelPanel .it-map-rail button, #intelPanel .it-head .it-gear, #intelPanel .it-head summary, .it-map-zoom button, .it-lgb, .it-lab button, .it-tk, .site-foot .hero-refresh')].filter(e => e.checkVisibility() && e.offsetWidth).map(e => [e.className || e.title, e.offsetWidth, e.offsetHeight]).filter(r => Math.min(r[1], r[2]) < 44)")
    if sm: out.append(f'controls under 44 px {sm}')
    # a Near You row pressed: the list shuts, its system marked and its buttons in view, the search box as it was
    pg.evaluate("() => { it.set.feedOpen = false; itNearToggle(true); itm.el.querySelector('.it-rp-search input').value = 'abc'; }"); pg.wait_for_timeout(200)
    pg.evaluate("() => document.querySelector('#itNearList > .it-nb').click()"); pg.wait_for_timeout(200)
    q = pg.evaluate("() => { const t = itm.tip, r = t.getBoundingClientRect(), b = t.querySelector('[data-it-rp-go]'), k = b && b.getBoundingClientRect(); return [itNearShown(), itm.ping >= 0, !!k && b.contains(document.elementFromPoint(k.left + k.width / 2, k.top + k.height / 2)), itm.el.querySelector('.it-rp-search input').value]; }")
    if q != [False, True, True, 'abc']: out.append(f'a phone: a Near You row pressed shows its system {q}')
    pg.evaluate("() => { itMapPing(-1); itMapTip(-1); }")
    pg.tap('.it-map-fcur'); pg.wait_for_timeout(150); pg.tap('[data-im-f="wh"]'); pg.wait_for_timeout(300)
    if pg.evaluate('itMapFbShown()') or not pg.evaluate("itMapSt().only.wh"): out.append('a phone: a filter pressed is on and the column shuts')
    ctx.close(); return out, errs

SCEN = {'header': s_header, 'key': s_key, 'states': s_states, 'feed': s_feed, 'filters': s_filters, 'note': s_note, 'phone': s_phone}
MUTANTS = [
    ('the header is never measured', "  for(const st of HD_STEPS){ hdSet(st); if(hdFits()) break; }", "  hdSet(HD_STEPS[0]);", 'header'),
    ('the key keeps its light', "  const l = it.on ? 'lit' : 'off', t = itSwTitle();", "  const l = 'lit', t = itSwTitle();", 'key'),
    ('the key does nothing when not set up', "  if(!other && !itReady()){ closeProfile(false);", "  if(!other && !itReady()) return; if(false){ closeProfile(false);", 'key'),
    ('no word when no character is picked', "if(it.on && it.read && !it.me &&", "if(false &&", 'states'),
    ('the label\'s button written again at each age', "const k = x && !itStOpen ?", "const k = false ?", 'states'),
    ('no label', "function itStHtml(x){ return !x ?", "function itStHtml(x){ return true ?", 'states'),
    ('the budgets cut off at the left', "if(r.left < 6 && getComputedStyle(p)", "if(false && getComputedStyle(p)", 'header'),
    ('the Feed at the left', "Math.max(lo, Math.round((W - fw) / 2))", "lo", 'feed'),
    ('the legend over the panel', "let x = p ? p.right - q.left + 8 : 8;", "let x = 8;", 'feed'),
    ('the legend\'s samples not drawn', "if(open && l.matches('.wh-leg2')) whLegDraw(l);", "", 'feed'),
    ('the name line let through to the map', ".it-map-fb.named .it-map-fn{pointer-events:auto; cursor:pointer;}", "", 'filters'),
    ('the whole text in a sent note', "lines.map(brief ? plBriefHtml : plLineHtml)", "lines.map(plLineHtml)", 'note'),
    ('the system picked not marked', "v = itm.view; itMapPing(i); v.tx", "v = itm.view; v.tx", 'filters'),
    ('Show on the Intel map does nothing', "if(k === 'show'){ whMenuClose(false); sysShow(Number(n)); return; }", "if(k === 'show'){ whMenuClose(false); return; }", 'feed'),
    ('the picked system not named', "for(const i of new Set([pk, focus]))", "for(const i of new Set([focus]))", 'filters'),
    ('its name left after the mark', "itMapPing(-1); itMapPingPaint(); itMapRefresh(); }", "itMapPing(-1); itMapPingPaint(); }", 'filters'),
    ('the mark left when another system is pressed', "itm.ping >= 0 && itm.ping !== i", "false", 'filters'),
    ('no line beside the left-hand buttons', "const b = at(e); if(b) rlShow(b); else if(rl.b) rlHide(); });", "const b = null; if(b) rlShow(b); });", 'filters'),
    ('the dots never measured', "'#heroTools', '#tabBtnIntel', '#tabBtnWh'", "'#heroTools'", 'header'),
    ('no turns where there is no room', "tt = W - (ph ? 60 : 372) - 8 < 480", "tt = false", 'feed'),
    ('the legend always shown', "open = !l.classList.contains('on')", "open = true", 'feed'),
    ('a note shown under the pointer goes', "type: 'shown'", "type: 'pointerleave'", 'note'),
    ('the suggestions under the buttons', ".it-rp-search{position:absolute; left:8px; top:8px; z-index:7;", ".it-rp-search{position:absolute; left:8px; top:8px; z-index:4;", 'filters'),
    ('no word of the lines left out', "(L.length > IT_BAR_MAX ?", "(false ?", 'states'),
    ('the closed browser line comes back', "localStorage.setItem(IT_NOFS_KEY, '1')", "localStorage.getItem(IT_NOFS_KEY)", 'key'),
    ('the maps ignore the footer', "- 12 - (f ? f.getBoundingClientRect().height : 0)))", "- 12))", 'states'),
    ('the bar holds every line', "const IT_BAR_MAX = 3;", "const IT_BAR_MAX = 9;", 'states'),
    ('an error shows no bar', "  if(!it.err) return '';\n  return itBarHtml(", "  return '';\n  return itBarHtml(", 'states'),
    ('a redraw loses your place in the Feed', "  itFeedBack(fk0);\n", "", 'feed'),
    ('the drawer under Near You', "const lo = r && r.width ?", "const lo = false ?", 'feed'),
    ('the name line stays on the colour', "function itMapFnKey(){ return itm.fnH || itm.fnP || ''; }", "function itMapFnKey(){ return itMapEf().colour || 'sec'; }", 'filters'),
    ('no way back to the match before', "(at + d + n) % n;", "(at + 1) % n;", 'filters'),
    ('a sent note never goes', "  if(!N || !N.sent || N.warn ||", "  if(true ||", 'note'),
    ('a resize goes back to the start view', " else if(held) itMapHeld(held);", "", 'feed'),
    ('the note plays again at every redraw', "if(nt) nt.classList.remove('go');", "if(nt) nt.classList.add('go');", 'note'),
    ('a phone\'s Near You left over the system pressed', "if(itNearShown() && itMapPhone()) itNearToggle(false);   // the list", "// the list", 'phone'),
    ('a phone\'s finger scrolls', "  cv.addEventListener('touchstart', (e) => {\n    if(e.touches.length === 1){", "  cv.addEventListener('touchstart', (e) => {\n    if(false){", 'phone'),
]

if __name__ == '__main__':
    only = [a[2:] for a in sys.argv[1:] if a.startswith('--') and a[2:] in SCEN]
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, fn in SCEN.items():
            if only and name not in only: continue
            try: o, e = fn(b, HTML)
            except Exception as x: o, e = [f'the case stopped: {str(x).splitlines()[0][:200]}'], []
            for x in o: check(False, f'{name}: {x}')
            check(not o, f'{name}: as expected'); check(not e, f'{name}: no page errors {e[:2]}')
        if '--no-mutants' not in sys.argv and not only:
            for name, a, z, sc in MUTANTS:
                if PAGE.count(a) != 1: check(False, f'mutant "{name}": its line isn\'t in the page once ({PAGE.count(a)})'); continue
                with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f: f.write(PAGE.replace(a, z)); mp = f.name
                try:
                    try: o, e = SCEN[sc](b, mp)
                    except Exception as x: o, e = [str(x).splitlines()[0][:110]], []
                    check(bool(o or e), f'mutant "{name}" fails ({(o or e or ["nothing"])[0][:110]})')
                finally: os.unlink(mp)
        b.close()
    print(f'FAILURES: {NS["fails"]}')
