"""The galaxy map with Intel off (build queue 110; Project doc roadmap/map-intel-off-plan.md, mockup Claude outputs/map_intel_off_mockup.html).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/intel_off_map_check.py [index.html]   -> 'FAILURES: N' (must be 0)

Never a live login and never live ESI (CLAUDE.md): characters_track_check.py's stand-ins (CCP's login, a made-up Chatlogs folder, quiet R2Z2, a
stand-in ESI for each made-up character's online, location and ship). At 1440 and 390 px, each case on the page and on mutants that must fail it:
  1. nobody logged in, Intel not set up: the live map on the card and the whole galaxy in view; no setup steps on the card, the amber line and
     gear instead; no pin, Center on me, stepper, "you", route or light years (the stand-in the map is laid out for never reads as you); the
     legend without Intel's entries; six greyed controls, each pressable: its panel says what's missing and has the right button, Escape and a
     press outside close it, the focus back; nothing saved changes; the line's link opens the settings, numbered, with every box;
  2. saved filters that need Intel wait: not applied, still saved, the buttons not pressed; applied again with Intel on;
  3. set up in the settings: the folder, a channel: the gear and the line lose their amber, the switch can be pressed, the map doesn't move; the
     folder needing its OK again: amber, the Allow reading words; Turn Intel on (a greyed control's panel) starts it, the settings shut, nothing
     greyed, no INTEL OFF tag; stopped with rows in the Feed: the list layout with the tag, nothing greyed; stopped with none: the card again;
     no alert glow with Intel off;
  4. a browser without the folder picker: no amber, the panel names Chrome or Edge, no button; Intel on in another tab: Move Intel here;
  5. your system from EVE with Intel off (Use my game location): the pin, four greyed, the jumps counted; a jump followed; a hole jump goes to
     your own Wormholes map (D1); another tab of the page in front, or the browser tab hidden: not asked, and EVE's last answer not used;
  6. tracked characters: a diamond at each one's system with Intel on or off, offline ones too, in the legend and the hover; none in J-space
     (D2); readings that change nothing draw nothing (LESSON #120);
  7. jump bridge zones with Intel off (D5): EVE's sovereignty is wanted while the map shows, not on another tab.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_t = open(os.path.join(HERE, 'characters_track_check.py'), encoding='utf-8').read()
exec(compile(_t[:_t.index('from playwright.sync_api import sync_playwright\nwith')], 'characters_track_check', 'exec'))   # its stand-ins and helpers

HOME, NEXT, TRK = 30004735, 30004759, 30004732   # T5ZI-S, 1DQ1-A (a jump on), FM-JK5
OFF_STATE = r"""() => { const P = document.querySelector('#intelPanel'), q = (s) => P.querySelector(s), R = (e) => e.getBoundingClientRect(), vis = (e) => !!e && e.checkVisibility({visibilityProperty: true}) && R(e).width > 0;
  const leg = (q('.it-map-leg') || {}).innerText || '', X = (i) => itm.P[2 * i] * itm.view.k + itm.view.tx, Y = (i) => itm.P[2 * i + 1] * itm.view.k + itm.view.ty;
  let inV = 0; for(let i = 0; i < itm.P.length / 2; i++) if(X(i) >= 0 && X(i) <= itm.W && Y(i) >= 0 && Y(i) <= itm.H) inV++;
  return {map: vis(q('.it-map-box canvas')), steps: P.querySelectorAll('.it-card > .it-setup').length, pop: !!q('.it-pop'), off: itOffCard(), on: it.on,
    due: q('.it-gear').classList.contains('due'), gearT: q('.it-gear').title, line: [...P.querySelectorAll('.it-card > .it-why')].map(x => x.textContent).join('|'), tag: !!q('.it-mapcol .it-gtag.gt') && /Intel off/i.test(q('.it-mapcol .it-gtag.gt').textContent),
    grey: [...P.querySelectorAll('[aria-disabled="true"]')].map(b => b.dataset.imF || (b.dataset.itNy !== undefined ? 'ny' : b.className)).sort(), pressed: [...P.querySelectorAll('.it-map-fbtns [data-im-f][aria-pressed="true"]')].map(b => b.dataset.imF).sort(),
    you: itMapYou(), me: vis(q('[data-im-z="me"]')), step: vis(q('.it-map-rs')), leg, ctx: q('[data-it-mapctx]').textContent, all: [inV, itm.P.length / 2], names: !!it.names, trk: [...itm.trk].map(([i, e]) => [itGraphGet().ids[i], e.names.join(','), e.on]),
    sw: document.documentElement.scrollWidth <= innerWidth, top: scrollY, swOff: q('#intelSw').disabled, st: localStorage.getItem('tvMapStack'), set: localStorage.getItem('dscanIntel')}; }"""
OFF_TIP = "(id) => { const i = id ? itGraphGet().at.get(id) : itm.home; itMapTip(i, 60, 60); const t = itm.tip.innerText; itMapTip(-1); return t; }"
OFF_GLOW = """() => { const C = CanvasRenderingContext2D.prototype; if(!C.__io){ C.__io = true; const arc = C.arc;
    C.arc = function(){ if(window.__glow && this.canvas === itm.cv && String(this.fillStyle).replace(/\\s/g, '') === 'rgba(217,154,60,0.07)') window.__glow.push(1); return arc.apply(this, arguments); }; }
  window.__glow = []; itMapDraw(); const n = window.__glow.length; window.__glow = null; return n; }"""

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    def ctx_new(html, w, init=''):
        c = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 1000})
        c.on('page', lambda pg: pg.on('pageerror', lambda e: errs.append(str(e)[:300]) if html is PAGE else None))
        if init: c.add_init_script(init)
        c.add_init_script(FS); c.add_init_script(EXTRA); route(c)
        c.route('https://api.eve-scout.com/**', lambda r: r.abort())
        c.route(re.compile(r'https://login\.eveonline\.com/.*'), sso)
        c.route(re.compile(r'^http://localhost:8000/.*'), lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html) if urllib.parse.urlsplit(r.request.url).path == '/' else r.fulfill(status=404, body=''))
        return c
    def open_page(c, store=None):
        pg = c.new_page(); pg.route(re.compile(r'https://esi\.evetech\.net/.*'), esi_char('P'))
        pg.goto(DEV_ORIGIN + '/')
        pg.evaluate("(o) => { localStorage.clear(); for(const k in o) localStorage.setItem(k, o[k]); }", {'dscanSide': json.dumps(YOU), **(store or {})}); pg.reload()
        pg.wait_for_function("typeof it !== 'undefined' && it.loaded", timeout=10000); pg.evaluate('closeProfile(false)')
        pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.wait_for_timeout(900); return pg
    def column(pg, w):   # a phone: the filters are behind one button
        if w < 600 and not pg.evaluate("() => { const e = document.querySelector('#intelPanel .it-map-fbtns'); return e.getBoundingClientRect().width > 0 && getComputedStyle(e).visibility !== 'hidden'; }"): pg.click('#intelPanel .it-map-fcur'); pg.wait_for_timeout(150)
    def press(pg, w, k):
        if k == 'ny': pg.click('#intelPanel [data-it-ny]', force=True)
        else: column(pg, w); pg.click(f'#intelPanel [data-im-f="{k}"]', force=True)
        pg.wait_for_timeout(200)
        return pg.evaluate("() => { const e = itMp.el; return itMpShown() ? [e.innerText.replace(/\\s+/g, ' '), [...e.querySelectorAll('[data-it-need]')].map(x => x.dataset.itNeed), (() => { const r = e.getBoundingClientRect(), m = itm.box.getBoundingClientRect(); return r.left >= m.left - 1 && r.right <= m.right + 1 && r.top >= m.top - 1 && r.bottom <= m.bottom + 1; })()] : null; }")
    shut = lambda pg: pg.evaluate("() => !itMpShown()")
    def eve_in(pg, track=(C,), loc=True):   # logged in as A, B and C saved, Use my game location on
        pg.evaluate(SEED, [[A, B, C], {str(k): v for k, v in NAMES.items()}, A, False, list(track)])
        if loc: pg.evaluate("() => itGlToggle({checked: true})")
        pg.evaluate("() => chTrkPump()"); pg.wait_for_timeout(1800)
    def due(pg, ids=None): pg.evaluate(DUE, ids); pg.wait_for_timeout(1300)
    asked = lambda n, who, kind: sum(1 for r in REQ[n:] if r['id'] == who and r['kind'] == kind)

    class Miss(Exception): pass   # what a user would see missing, where the next step can't be taken
    def case1(html, w):
        out = []; ereset(); reset(); c = ctx_new(html, w); pg = open_page(c); s = pg.evaluate(OFF_STATE)
        if not s['map'] or s['steps'] or s['pop'] or not s['off']: out.append(f"the card: map {s['map']}, steps on it {s['steps']}, settings open {s['pop']}")
        if not s['due'] or not s['gearT'].startswith('Intel settings: set up Intel here') or 'Set up Intel in Intel’s settings (the gear)' not in s['line'] or not s['tag'] or not s['swOff']: out.append(f"the amber gear {s['due']} {s['gearT']!r}, the line {s['line']!r}, the tag {s['tag']}, the switch off limits {s['swOff']}")
        if s['grey'] != sorted(['reports', 'kills', 'paths', 'jumps', 'near', 'ny']): out.append(f"greyed {s['grey']}")
        if s['you'] != -1 or s['me'] or s['step']: out.append(f"no system: you {s['you']}, Center on me {s['me']}, the stepper {s['step']}")
        if s['all'][0] != s['all'][1]: out.append(f"the whole galaxy in view {s['all']}")
        if not s['ctx'].startswith('the whole galaxy · log in with EVE and turn on Use my game location') or not s['names']: out.append(f"the context line {s['ctx']!r}, the names loaded {s['names']}")
        if re.search(r'\byou\b|hostile|neutral|alert range|gang|kills|route', s['leg']): out.append(f"the legend {s['leg']!r}")
        if not s['sw'] or s['top']: out.append(f"sideways scroll {not s['sw']}, the page opened scrolled down {s['top']} px (the setup line came above the map)")
        for i in (None, NEXT):
            t = pg.evaluate(OFF_TIP, i)
            if re.search(r'you are here|LY from|\bjumps?\b.*from|\d+ jumps?\b', t) or not t: out.append(f'the hover counts from the stand-in: {t!r}')
        n = pg.evaluate("(id) => { const i = itGraphGet().at.get(id); itMapPin(id); itMapDraw(); const r = [itMapRoute(i).length, itm.home >= 0]; itm.pinned.clear(); itMapDraw(); return r; }", NEXT)
        if n[0]: out.append(f'a route drawn from the stand-in ({n})')
        st0, set0 = s['st'], s['set']
        for k, act, word in [('reports', 'setup', 'your scouts reported'), ('kills', 'setup', 'kills Intel has read'), ('paths', 'setup', 'routes to you'), ('ny', 'setup', 'reports near you'), ('jumps', 'eve', 'your system'), ('near', 'eve', 'your system')]:
            r = press(pg, w, k)
            if not r or word not in r[0] or r[1] != [act] or not r[2]: out.append(f'{k} pressed: {r}'); continue
            if k == 'ny': pg.click('#intelPanel .it-mapcol .it-h h3')   # a press outside: the map's heading
            else: pg.keyboard.press('Escape')
            pg.wait_for_timeout(150)
            if not shut(pg): out.append(f'{k}: the panel still open'); pg.evaluate("() => itMpOpen('', false)")
            if k in ('reports', 'near') and w > 600 and pg.evaluate("() => (document.activeElement || {dataset: {}}).dataset.imF") != k: out.append(f'{k}: the focus not back on its button')
        s = pg.evaluate(OFF_STATE)
        if s['pressed'] != ['sec'] or s['st'] != st0 or s['set'] != set0: out.append(f"the presses changed what's on or saved: {s['pressed']} {s['st'] == st0} {s['set'] == set0}")
        if (press(pg, w, 'jumps') or [0, 0])[1] != ['eve']: return out + ['Jumps from you pressed again: no panel']
        pg.click('#intelPanel [data-it-need="eve"]'); pg.wait_for_timeout(200)
        if not pg.evaluate("() => { const e = document.querySelector('#eveTab'); return !!e && e.checkVisibility(); }"): out.append("Open the EVE settings didn't open them")
        pg.evaluate('closeProfile(false)')
        pg.click('#intelPanel .it-card > .it-why [data-it-act="gear"]'); pg.wait_for_timeout(200)
        r = pg.evaluate("""() => { const e = document.querySelector('#intelPanel .it-pop'); return e ? [[...e.querySelectorAll('.it-box > .k')].map(k => k.textContent).slice(0, 4), (e.querySelector('.it-why') || {}).textContent || '', /Log Chat to File/.test(e.textContent),
          ['[data-it-rp-box]', '[data-it-jb-box]', '[data-it-alias]'].every(q => e.querySelector(q)), document.documentElement.scrollWidth <= innerWidth] : null; }""")
        if not r or r[0] != ['1 · Chat logs folder', '2 · Intel channels', '3 · You', '4 · Range and alerts'] or not r[1].startswith('Pick the chat logs folder (1)') or not all(r[2:]): out.append(f'the settings from the line: {r}')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
        if (press(pg, w, 'reports') or [0, 0])[1] != ['setup']: return out + ['Intel reports pressed again: no panel']
        pg.click('#intelPanel [data-it-need="setup"]'); pg.wait_for_timeout(200)
        if not pg.evaluate("() => { const e = document.querySelector('#intelPanel .it-pop'); return !!e && e.contains(document.activeElement); }"): out.append("Set up Intel didn't open the settings with the focus in them")
        c.close(); return out
    STACK = json.dumps({'v': 1, 'colour': 'region', 'view': 'map', 'only': {'reports': True, 'kills': True, 'near': True}})
    def setup(pg):   # the folder and a channel, in the settings, as a user does
        setup_logs(pg); it_folder(pg); pg.wait_for_timeout(500)
        if not pg.query_selector('[data-it-chan="region.intel"]'): raise Miss('the folder chosen: its channels not listed in the settings')
        pg.check('[data-it-chan="region.intel"]'); pg.wait_for_timeout(150)
    def case2(html, w):
        out = []; ereset(); reset(); c = ctx_new(html, w); pg = open_page(c, {'tvMapStack': STACK}); s = pg.evaluate(OFF_STATE); m = pg.evaluate("() => [itMapMatch(itMapWh()) === null || !itm.mt, itMapOnlyOn(), itMapSt().only.reports]")
        if s['pressed'] != ['region'] or m != [True, False, True]: out.append(f"saved Only filters that need Intel: pressed {s['pressed']}, {m}")
        if json.loads(s['st']) != json.loads(STACK) and not json.loads(s['st'])['only']['reports']: out.append('the saved filters changed')
        setup(pg); pg.check(f'[data-it-me="{MAIN}"]'); pg.click('#intelSwLabel'); pg.wait_for_timeout(2600); column(pg, w); s = pg.evaluate(OFF_STATE)
        if s['pressed'] != ['kills', 'near', 'region', 'reports'] or not s['on'] or s['grey']: out.append(f"Intel on: the saved filters back {s['pressed']}, on {s['on']}, greyed {s['grey']}")
        c.close()
        c = ctx_new(html, w); pg = open_page(c, {'tvMapStack': json.dumps({'v': 1, 'colour': 'jumps', 'view': 'paths', 'only': {}})})
        r = pg.evaluate("() => [itMapPaths(), itPt.ov ? itPt.ov.hidden : true, itMapEf().colour, itMapSt().view, itMapSt().colour]")
        if r != [False, True, 'sec', 'paths', 'jumps']: out.append(f'Paths to you and Jumps from you saved, no system: {r} (want the map by security, both still saved)')
        c.close(); return out
    def case3(html, w):
        out = []; ereset(); reset(); c = ctx_new(html, w); pg = open_page(c)
        v0 = pg.evaluate("() => [itm.view.k, itm.view.tx, itm.view.ty]"); setup(pg); s = pg.evaluate(OFF_STATE); pop = pg.evaluate("() => (document.querySelector('#intelPanel .it-pop .it-why') || {}).textContent || ''")
        if s['due'] or s['line'] or s['swOff'] or not pop.startswith('Pick your character under You;'): out.append(f"set up: amber {s['due']}, the line {s['line']!r}, the switch locked {s['swOff']}, the settings say {pop!r}")
        if pg.evaluate("() => [itm.view.k, itm.view.tx, itm.view.ty]") != v0: out.append('setting up moved the map')
        pg.evaluate("() => { it.perm = 'prompt'; itRender(true); }"); s = pg.evaluate(OFF_STATE)
        if not s['due'] or 'needs your OK' not in s['gearT'] or 'Allow reading in' not in s['line']: out.append(f"the folder needs its OK: amber {s['due']}, {s['gearT']!r}, {s['line']!r}")
        pg.evaluate("() => { it.perm = 'granted'; itRender(true); }"); pg.check(f'[data-it-me="{MAIN}"]'); pg.wait_for_timeout(100); pop = pg.evaluate("() => (document.querySelector('#intelPanel .it-pop .it-why') || {}).textContent || ''")
        if not pop.startswith('Ready:'): out.append(f'a character picked too: the settings say {pop!r} (want Ready)')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
        s = pg.evaluate(OFF_STATE)
        if s['you'] < 0 or 'jumps' in s['grey'] or 'reports' not in s['grey']: out.append(f"your Local log's system with Intel off: you {s['you']}, greyed {s['grey']}")
        r = press(pg, w, 'reports')
        if not r or r[1] != ['on'] or 'Turn Intel on' not in r[0]: out.append(f'set up, off: the panel {r}')
        pg.click('#intelPanel [data-it-need="on"]'); pg.wait_for_timeout(2800); s = pg.evaluate(OFF_STATE)
        if not s['on'] or s['grey'] or s['tag'] or s['pop'] or s['due']: out.append(f"Turn Intel on: on {s['on']}, greyed {s['grey']}, the tag {s['tag']}, settings open {s['pop']}")
        g1 = pg.evaluate(OFF_GLOW); pg.click('#intelSwLabel'); pg.wait_for_timeout(500); s = pg.evaluate(OFF_STATE); g0 = pg.evaluate(OFF_GLOW)
        if s['on'] or s['off'] or s['grey'] or not s['tag']: out.append(f"stopped with rows in the Feed: the list layout {not s['off']}, greyed {s['grey']}, the tag {s['tag']}")
        if not g1 or g0: out.append(f'the alert glow: {g1} marks with Intel on, {g0} off (want some, none)')
        pg.evaluate("() => { it.feed = []; it.near = new Map(); itRender(true); }"); pg.wait_for_timeout(200); s = pg.evaluate(OFF_STATE)
        if not s['off'] or s['grey'] != sorted(['reports', 'kills', 'paths', 'ny']) or s['due']: out.append(f"stopped, an empty Feed: the card {s['off']}, greyed {s['grey']}, amber {s['due']}")
        c.close(); return out
    def case4(html, w):
        out = []; ereset(); reset(); c = ctx_new(html, w, 'window.__noFsApi = true;'); pg = open_page(c); s = pg.evaluate(OFF_STATE); r = press(pg, w, 'kills')
        if s['due'] or s['line'] or not r or r[1] or 'Chrome or Edge' not in r[0]: out.append(f"no folder picker: amber {s['due']}, the line {s['line']!r}, the panel {r}")
        c.close(); c = ctx_new(html, w); pg = open_page(c); pg.evaluate("() => { it.other = true; itRender(true); itMapRefresh(true); }"); s = pg.evaluate(OFF_STATE); r = press(pg, w, 'reports')
        if s['due'] or not r or r[1] != ['move'] or 'another tab' not in r[0]: out.append(f"Intel on in another tab: amber {s['due']}, the panel {r}")
        c.close(); return out
    def case5(html, w):
        out = []; ereset(); reset(); E[A]['sys'] = HOME; c = ctx_new(html, w); pg = open_page(c); eve_in(pg); s = pg.evaluate(OFF_STATE); ix = "(id) => itMapYou() === itGraphGet().at.get(id)"
        if s['on'] or not pg.evaluate(ix, HOME) or not s['me'] or s['grey'] != sorted(['reports', 'kills', 'paths', 'ny']) or not s['ctx'].startswith('around you,'): out.append(f"your system from EVE, Intel off: the pin {s['you']}, greyed {s['grey']}, {s['ctx']!r}")
        t = pg.evaluate(OFF_TIP, NEXT)
        if 'LY from' not in t or 'jump' not in t: out.append(f'the hover counts from you: {t!r}')
        if re.search(r'hostile|alert range|gang', s['leg']) or 'you' not in s['leg']: out.append(f"the legend {s['leg']!r}")
        E[A]['sys'] = NEXT; due(pg, [A])
        if not pg.evaluate(ix, NEXT): out.append('a jump in the game not followed')
        n = len(REQ); pg.evaluate(HIDE, True); pg.wait_for_timeout(200); due(pg, [A])
        if asked(n, A, 'location'): out.append('asked for your location with the browser tab hidden')
        pg.evaluate(HIDE, False); pg.wait_for_timeout(300); pg.evaluate("() => switchTab('pilot')"); pg.wait_for_timeout(300); n = len(REQ); due(pg, [A])
        if asked(n, A, 'location') or pg.evaluate("() => itGlSys()"): out.append(f"another tab of the page in front: asked {asked(n, A, 'location')}, EVE's last answer still used {pg.evaluate('() => itGlSys()')}")
        pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); due(pg, [A]); J = pg.evaluate(JS_J)[0]; E[A]['sys'] = J; due(pg, [A])
        lk = pg.evaluate(LINKS); tab = pg.evaluate("() => document.querySelector('.tab-btn.active').id")
        if f'{min(J, NEXT)}-{max(J, NEXT)}' not in lk or tab != 'tabBtnWh': out.append(f'a hole jump with only the Intel tab open: connections {lk}, in front {tab} (want it on your Wormholes map, which comes to the front)')
        c.close()
        ereset(); E[A]['sys'] = HOME; c = ctx_new(html, w); pg = open_page(c); eve_in(pg, loc=False); s = pg.evaluate(OFF_STATE)
        if s['you'] != -1 or not s['ctx'].endswith('turn on Use my game location to see where you are'): out.append(f"logged in, the switch off: you {s['you']}, {s['ctx']!r}")
        c.close(); return out
    def case6(html, w):
        out = []; ereset(); reset(); E[A]['sys'] = HOME; E[C]['sys'] = TRK; c = ctx_new(html, w); pg = open_page(c); eve_in(pg, (B, C)); s = pg.evaluate(OFF_STATE)
        if sorted(x[0] for x in s['trk']) != sorted([K1, TRK]) or not all(x[2] for x in s['trk']) or 'your tracked characters' not in s['leg']: out.append(f"tracked, Intel off: {s['trk']}, the legend {s['leg'][-60:]!r}")
        if NAMES[C] not in pg.evaluate(OFF_TIP, TRK): out.append('the hover without its name')
        d0 = pg.evaluate("() => itm.draws"); due(pg); due(pg); d1 = pg.evaluate("() => itm.draws")
        if d1 != d0: out.append(f'readings that changed nothing drew the map {d1 - d0} times')
        E[C]['sys'] = pg.evaluate(JS_J)[0]; due(pg, [C]); s = pg.evaluate(OFF_STATE)
        if [x[0] for x in s['trk']] != [K1]: out.append(f"one in J-space: {s['trk']} (want only the other)")
        E[B]['on'] = False; due(pg, [B]); s = pg.evaluate(OFF_STATE)
        if not s['trk'] or s['trk'][0][2]: out.append(f"one logged off: {s['trk']} (want it there, dimmed)")
        pg.evaluate("() => { it.on = true; itMapRefresh(true); }"); s = pg.evaluate(OFF_STATE)
        if not s['trk']: out.append('Intel on: no tracked character marked')
        c.close(); return out
    def case7(html, w):
        out = []; ereset(); reset(); c = ctx_new(html, w); pg = open_page(c)
        r = pg.evaluate("""() => { switchTab('pilot'); it.set.bridgesOn = true; it.set.bridges = 'T5ZI-S » 1DQ1-A'; const a = [itBridges().edges.length > 0, itSovWanted(), itRpBoxHtml().includes('Zones are worked out while the map shows')]; switchTab('intel'); a.push(itSovWanted()); return a; }""")
        if r != [True, False, True, True]: out.append(f'jump bridges on, Intel off: {r} (want a bridge; on another tab sovereignty not wanted and the Routes box says when zones are worked out; wanted once the map shows)')
        c.close(); return out

    CASES = [('1 nobody logged in', case1), ('2 saved filters wait', case2), ('3 set up, on, off', case3), ('4 no picker, another tab', case4), ('5 your system from EVE', case5), ('6 tracked characters', case6), ('7 bridge zones', case7)]
    only = os.environ.get('CASE', '')
    for w in (1440, 390):
        for name, fn in CASES:
            if only and not name.startswith(only): continue
            try: o = fn(PAGE, w)
            except Miss as e: o = [str(e)]
            except Exception as e: o = [f'error: {str(e)[:400]}']
            check(not o, f'{w} px, {name}: {o if o else "as planned"}')
    # each mutant's line is one line with no comment: the served copy (tools/publish.py) drops comments and indentation
    MUT = [
        ("EVE's answer only while Intel runs", case5, "function itGlSys(){ return itGlTab() && itGl.sys", "function itGlSys(){ return it.on && itGl.sys"),
        ('the setup steps left on the card', case1, "${itNoFsHtml()}${itSetupLineHtml(false)}${itMapTopHtml()}", "${itNoFsHtml()}${itSetupLineHtml(false)}${itSettingsHtml(true)}${itMapTopHtml()}"),
        ('the gear never amber', case1, "${itOnHtml(itSetupDue(), 'due')}", ""),
        ('the gear amber with Intel set up', case3, "!it.on && !it.other && (!itReady() || it.perm === 'prompt'); }", "!it.on && !it.other; }"),
        ('a greyed filter that toggles', case1, "{ const need = itOffNeed(k); if(need){ itMpOpen(itMpShown() && itMp.need && itMp.k === k ? '' : k, true, need); return; } }", ""),
        ('a saved filter that needs Intel applied', case2, "const s = itMapSt(); if(it.on && !itm.noYou) return s;", "const s = itMapSt(); return s;"),
        ('the stand-in read as you', case1, "function itMapYou(){ return itm.noYou ? -1 : itm.home; }", "function itMapYou(){ return itm.home; }"),
        ("the settings not redrawn after a press in them", case3, "function itPopBusy(a){ return !!a.closest('.it-pop') && (it.on || ", "function itPopBusy(a){ return !!a.closest('.it-pop') && (true || "),
        ('the settings left open when Intel starts', case3, "it.kf = itKfNew(); it.kfNote = '';", "it.kf = itKfNew(); it.kfNote = ''; setTimeout(() => { it.pop = true; itRender(true); }, 0);"),
        ('the alert glow with Intel off', case3, "if(it.on) for(const i of itm.vis) if(Dg[i] >= 0", "for(const i of itm.vis) if(Dg[i] >= 0"),
        ('every reading draws the map', case6, "if(key(p) === key(e)) return;", "if(key(p) === key(e)){ itMapDraw(); return; }"),
        ('the page opened scrolled down', case1, "if(!it.on && !y0 && !window.scrollY) return;", ""),
        ('zones only while Intel runs', case7, "function itJbRun(){ try{ return !!it.on || itMapVisible(); }", "function itJbRun(){ try{ return !!it.on; }"),
        ('Turn Intel on while another tab has it', case4, "if(it.other || it.lockWhy === 'away') return h + p('Intel is on in another tab.')", "if(false) return h + p('Intel is on in another tab.')"),
    ]
    for name, fn, a, bb in MUT if not only else []:
        if PAGE.count(a) != 1: check(False, f'mutant "{name}": its text is in the page once ({PAGE.count(a)})'); continue
        try: o = fn(PAGE.replace(a, bb, 1), 1440)
        except Miss as e: o = [str(e)]
        except Exception as e: o = [f'error {str(e)[:60]}']
        check(bool(o) and not o[0].startswith('error'), f'mutant "{name}" fails its case ({str(o[:1])[:200]})')
    check(not errs, f'no page errors {errs[:3]}')
    b.close()
print(f'\nFAILURES: {fails}')
sys.exit(1 if fails else 0)
