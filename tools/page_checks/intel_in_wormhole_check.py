"""Intel in a wormhole (build queue 113; Project doc roadmap/own-map-recording-plan.md, part A and its section 2a; mockup Claude outputs/
own_map_recording_mockup.html). The owner: "instead of refusing to show the map, just turn off the intel specific features while the user is IN
j-space.", "have it say "exit" while that system is still in the wormhole chain on the map but dont make it look like i'm actually there."

    python3 -I tools/page_checks/intel_in_wormhole_check.py [index.html]   -> 'FAILURES: N' (must be 0)     (IW_FAST=1 skips the mutants)

Made-up Intel (intel_check.py's folder and stand-ins), CCP's own system names. At 1440 px and 390 px (touch):
  in      a jump into a wormhole with Intel on: no system of yours, whatever the wormhole map says; the whole galaxy with every report on it, no pin, no
          YOU, no beacon; Near You shut, it, Jumps, Distance and Paths to you greyed with why; the Feed's Distance ignored and disabled with Sort;
          the line, the lamp's word, the profile's Intel and Pilot tabs, the kill status; no kill feed trouble said
  exit    each k-space end of the chain in front: an EXIT tag, amber when the hole to it is EOL or gone, away with the system; the hover says so
  alert   a hostile inside your alert range reported while you're in there: in the Feed, no alert; none either when you come back
  back    out again: your pin, Near You as it was, the Feed's saved Distance, the lamp; a new report alerts
  route   a route sent from the wormhole: the map shows the route, not the galaxy; the note says kills aren't read
  other   Intel off, in a wormhole: the same map, no "alerts" line; You switched to another character: not paused by the old one's wormhole;
          another tab's lamp hears "Wormhole"
Mutants, each must fail; no page errors.
"""
import sys, os, re, json, time, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
_src = open(os.path.join(HERE, 'intel_check.py'), encoding='utf-8').read()
_src = _src[:_src.index('with sync_playwright() as p:')]
NS = {'__file__': os.path.join(HERE, 'intel_check.py'), '__name__': 'intel_check_prefix'}
exec(compile(_src, 'intel_check.py (first part)', 'exec'), NS)   # the made-up folder, mocks, names
globals().update({k: v for k, v in NS.items() if not k.startswith('__') and k not in ('check', 'fails')})
from playwright.sync_api import sync_playwright
check = NS['check']
PAGE = open(HTML, encoding='utf-8').read()

def start(b, html, w, errs, intel=True):
    ph = w < 600
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 844 if ph else 1000}, has_touch=ph, is_mobile=ph)
    ctx.on('page', lambda pg: pg.on('pageerror', lambda e: errs.append(str(e))))
    ctx.add_init_script(FS); route(ctx)
    pg = ctx.new_page(); pg.goto('file://' + html)
    pg.evaluate("(s) => { localStorage.setItem('dscanSide', JSON.stringify(s)); localStorage.setItem('dscanIntel', JSON.stringify({channels: ['region.intel'], me: 95000001, range: 5, nearShown: true, sound: true, notify: false, feed: {types: 'all', dist: 5, sort: 'near'}}));"
                " localStorage.removeItem('tvWhChain'); localStorage.setItem('tvWormholes', JSON.stringify({v: 1, keepH: 24, gone: {}, rep: {}})); }", SIDE)
    pg.reload(); pg.wait_for_timeout(400)
    pg.evaluate("() => { window.PLAYED = 0; window.itPlaySound = () => { PLAYED++; return true; }; window.whSpace = () => {}; }")
    if intel:
        setup_logs(pg); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); it_folder(pg); pg.wait_for_timeout(300); pg.click('#intelSw'); tick(pg);
    else: pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.wait_for_timeout(300)
    return ctx, pg

def jump(pg, name): W(pg, F_LOCAL_MAIN, line(time.time(), 'EVE System', f'Channel changed to Local : {name}*')); tick(pg, 2700)
def say(pg, text): W(pg, F_INTEL, line(time.time(), 'Scout Five', text)); tick(pg, 2700)
SEE = """() => { const g = itGraphGet(), P = CanvasRenderingContext2D.prototype, f0 = P.fillText, A = [], pin = itMapPinDraw; let pins = 0; P.fillText = function(t){ A.push(String(t)); return f0.apply(this, arguments); }; itMapPinDraw = (...a) => { pins++; return pin(...a); };
  try{ itMapDraw(); }finally{ P.fillText = f0; itMapPinDraw = pin; }
  const col = document.getElementById('itNearCol'), f = (k) => { const b = document.querySelector(`[data-im-f="${k}"]`); return b ? b.getAttribute('aria-disabled') === 'true' : null; }, ny = itm.box.querySelector('[data-it-ny]');
  return {my: itMySys(), you: itMapYou(), whole: itm.view.k === itm.kMin && itm.noYou === true, pins, youTxt: A.some(t => t.startsWith('YOU')), beacons: itm.beacons, tags: (itm.tags || []).map(t => [t.kind, itSysName(g.ids[t.i]), t.col === itMapCol('--amber')]), msg: itm.el.querySelector('.it-map-msg').hidden, reps: [...itm.rep.keys()].map(i => itSysName(g.ids[i])),
    ny: !col || getComputedStyle(col).display === 'none', nyOff: ny.getAttribute('aria-disabled') === 'true', nyT: ny.title, off: ['jumps', 'near', 'paths'].map(f), feed: document.querySelectorAll('#itFeedList [data-it-id], #itFeedList .it-e').length, feedN: itFeedShown().length, sel: ['types', 'dist', 'sort'].map(k => { const s = document.querySelector(`[data-it-f="${k}"]`); return s ? [s.disabled, s.value] : null; }),
    line: ((itStState() || {}).p || ''), st: (() => { const d = document.createElement('div'); d.innerHTML = itStatusHtml(); return d.textContent; })(), lamp: [document.getElementById('profile').dataset.s, document.querySelector('#intelNear .pf-vw').textContent], sent: document.getElementById('intelNear').title, ctx: itMapNoYou() ? itNoSysWhy().t : '', pf: pfIntelHtml().replace(/<[^>]+>/g, ' '), leg: itm.el.querySelector('.it-map-leg').innerText, wide: document.documentElement.scrollWidth <= innerWidth, gauge: bgKills(), gaugeT: document.getElementById('bgGauge').innerText}; }"""

def cases(b, html, w=1440, parts=('main', 'route', 'other')):
    out, errs = [], []; bad = lambda t: out.append(f'{w} px: {t}')
    if 'main' in parts or 'route' in parts:
        ctx, pg = start(b, html, w, errs); ev = pg.evaluate
        J = ev("() => { const T = whTable(); return T.names.filter((n, i) => T.cls[i] === '3' && /^J\\d{6}$/.test(n)).slice(0, 3); }")
        jump(pg, '1DQ1-A'); say(pg, '8WA-Z6 Marrek Ketter'); a0 = ev("it.alerts || 0"); k0 = ev(SEE)
        if k0['my'] is None or not a0 or k0['ny'] or k0['pins'] != 1: bad(f'the start in k-space: {a0} alerts, {k0}')
        jump(pg, J[0])
        try: pg.wait_for_function("() => !/Kills/.test((document.querySelector('#bgGauge') || {innerText: ''}).innerText)", timeout=8000)   # 143: the kill reader stops a moment after the jump
        except Exception: pass
        r = ev(SEE)
        if 'main' in parts:
            if r['my'] is not None or r['you'] != -1 or not r['whole'] or not r['msg']: bad(f"no system of yours, the whole galaxy: {[r['my'], r['you'], r['whole'], r['msg']]}")
            if r['pins'] or r['youTxt'] or r['beacons'] != k0['beacons']: bad(f"your pin, YOU or a beacon drawn: {[r['pins'], r['youTxt'], r['beacons']]}")
            if '8WA-Z6' not in r['reps']: bad(f"the reports stay on the map: {r['reps']}")
            if not r['ny'] or not r['nyOff'] or 'paused in a wormhole' not in r['nyT'] or r['off'] != [True] * 3: bad(f"Near You, Jumps, Distance, Paths greyed: {[r['ny'], r['nyOff'], r['nyT'], r['off']]}")
            if r['sel'] != [[False, 'all'], [True, '5'], [True, 'near']] or not r['feedN']: bad(f"the Feed: Distance and Sort off, their picks kept, the rows there: {r['sel']}, {r['feedN']}")
            if f'You’re in {J[0]}, a wormhole: alerts, ' not in r['line'] or 'paused until you’re back in k-space' not in r['line']: bad(f"Intel's line: {r['line']!r}")
            if r['lamp'] != ['jsp', 'Wormhole'] or 'alerts paused: you’re in a wormhole' not in r['sent']: bad(f"the lamp: {r['lamp']} {r['sent']!r}")
            if 'kills: paused in a wormhole' not in r['st'] or J[0] not in r['st'] or r['gauge'] is not None or 'Kills' in r['gaugeT']: bad(f"the status line and the gauge: {r['st']!r}, {r['gauge']}, {r['gaugeT']!r}")
            if 'nothing while you’re in a wormhole' not in r['pf']: bad(f"the profile's Intel tab: {r['pf']!r}")
            if 'within your alert range' in r['leg'] or 'EXIT' not in r['leg']: bad(f"the legend: {r['leg']!r}")
            if not r['wide']: bad('sideways scroll')
            ev("() => { side.rec.pilot = side.rec.pilot || {id: 95000001, name: 'Your Main'}; }"); t = ev("sideWhereHtml({pilot: {id: 95000001, name: 'Your Main'}})")
            if f'{J[0]}, from your Local log' not in t: bad(f"the profile's Location names the wormhole: {t[:200]!r}")
            ev("() => { it.kf.blk = 9; it.kf.behind = true; it.kfNote = 'x'; }"); q = ev("[itFeedDown(), itFeedBehind(), itFeedWhy(), itMarkState()]"); ev("() => { it.kf.blk = 0; it.kf.behind = false; it.kfNote = ''; }")
            if q != [None, None, '', 'jsp']: bad(f'the kill feed called down or behind while paused: {q}')
            pg.evaluate("() => itm.box.querySelector('[data-it-ny]').click()"); p = ev("(itm.box.querySelector('.it-mp') || itm.el).innerText"); ev("() => itMpOpen('', false)")
            if 'so there are no jumps to count' not in p: bad(f'a press on a greyed control says why: {p[:120]!r}')
            # the exits of the chain: 1DQ1-A by the jump; a second one two holes on
            if r['tags'] != [['EXIT', '1DQ1-A', False]]: bad(f"EXIT on your way out: {r['tags']}")
            ev("([a, b, x]) => { const t = Date.now(), A = whIdOf(a), B = whIdOf(b), X = whIdOf(x); whAddSys(B, t); whAddSys(X, t); whAddLink(A, B, t); whAddLink(B, X, t); whLifeSet(whLinkOf(B, X), 'eol', t); whSave(); itMapRefresh(); }", [J[0], J[1], 'T5ZI-S'])
            r = ev(SEE)
            if sorted(r['tags']) != [['EXIT', '1DQ1-A', False], ['EXIT', 'T5ZI-S', True]]: bad(f"both exits, the one past an EOL hole amber: {r['tags']}")
            h = ev("() => { itMapTip(itGraphGet().at.get(whIdOf('T5ZI-S')), 40, 40); const t = itm.tip.innerText.replace(/\\s+/g, ' '); itMapTip(-1); return t; }")
            if 'an exit of your chain' not in h or 'you are here' in h: bad(f'the hover over an exit: {h!r}')
            ev("([b, x]) => { whLinksDel ? 0 : 0; const B = whIdOf(b), X = whIdOf(x); whS.st.links = whS.st.links.filter(l => l !== whLinkOf(B, X)); delete whS.st.sys[X]; whSave(); itMapRefresh(); }", [J[1], 'T5ZI-S'])
            if ev(SEE)['tags'] != [['EXIT', '1DQ1-A', False]]: bad('an exit off the map keeps its EXIT')
            # a control that is greyed is set aside, Intel on: the whole galaxy at full strength (the fresh review: Paths to you broke here)
            for k, js in [('paths', "itMapSt().view = 'paths'"), ('jumps', "itMapSt().colour = 'jumps'"), ('near', "itMapSt().only.near = true")]:
                keep, e = ev("(js) => { const k = JSON.stringify(itMapSt()); eval(js); try{ itMapRefresh(true); itMapDraw(); }catch(e){ return [k, String(e)]; } return [k, '']; }", js)
                if e: bad(f'{k} picked before the jump: the map throws ({e})'); return out, errs
                r = ev(SEE)
                q = ev("""() => { const P = CanvasRenderingContext2D.prototype, f = P.fill, h = {}; P.fill = function(){ const a = this.globalAlpha.toFixed(2); h[a] = (h[a] || 0) + 1; return f.apply(this, arguments); }; try{ itMapDraw(); }finally{ P.fill = f; } return [itMapPaths(), itMapEf().colour, itMapOnlyOn(), h['0.45'] || 0]; }""")
                ev("(k) => { itm.st = JSON.parse(k); itMapRefresh(true); }", keep)
                if q[0] or q[1] == 'jumps' or q[2] or q[3] or r['tags'] != [['EXIT', '1DQ1-A', False]]: bad(f'{k} picked before the jump is set aside, nothing faded, EXIT there: {q}, {r["tags"]}')
            q = ev("(j) => { const k = it.feed, o = []; it.feed = []; o.push(itFeedListHtml().includes('Nothing in the last')); it.feed = k; it.kfNote = 'NOTE'; o.push(!itNotesHtml().includes('NOTE')); it.kfNote = ''; const s = it.me.sys; it.me.sys = ''; o.push(!sideWhereHtml({pilot: {id: 95000001, name: 'Your Main'}}).includes('Local log')); it.me.sys = s; return o; }", J[0])
            if q != [True] * 3: bad(f'an empty Feed ignores Distance; no old kill note; no Local log named without one: {q}')
            q = ev("""() => { const g = itGraphGet(), T = itMapTable(), s = g.at.get(whIdOf('1DQ1-A')), y = g.ids[T.adj[s][0]], h = itHo.id, r = itHo.route, T_ = () => (itm.tags || []).map(t => t.kind).sort().join();
              itHo.id = y; itHo.route = true; itMapPin(y); itMapRefresh(true); const o = [T_()]; itm.pinned.clear(); itHo.id = h; itHo.route = r; itMapPin(g.ids[s]); itMapRefresh(true); o.push(T_()); itm.pinned.clear(); itMapRefresh(true); return o; }""")
            if q != ['EXIT,dest', 'EXIT,dest']: bad(f'a route to your Home, and to an exit itself: its tag and EXIT: {q}')
            # alerts
            a1, p1 = ev("[it.alerts || 0, PLAYED]"); say(pg, 'T5ZI-S Marrek Ketter'); q = ev("[it.alerts || 0, PLAYED, itFeedShown().some(e => e.p.sys.some(s => itSysName(s.id) === 'T5ZI-S'))]")
            if q != [a1, p1, True]: bad(f'a hostile in range while in a wormhole: in the Feed, no alert: {[a1, p1]} then {q}')
            jump(pg, '1DQ1-A'); q = ev("[it.alerts || 0, PLAYED]"); r = ev(SEE)
            if q != [a1, p1]: bad(f'coming back alerts for old reports: {[a1, p1]} then {q}')
            if r['my'] is None or r['pins'] != 1 or r['ny'] or r['nyOff'] or any(r['off']) or r['sel'][1] != [False, '5'] or r['lamp'][0] not in ('near', 'in') or 'You’re in' in r['line'] or any(t[0] == 'EXIT' for t in r['tags']): bad(f'back in k-space everything returns: {r}')
            ev("() => it.alerted.clear()"); say(pg, '8WA-Z6 Marrek Ketter')
            if ev("it.alerts || 0") <= a1: bad('a new report after coming back alerts')
        if 'route' in parts:
            if 'main' in parts: jump(pg, J[0])
            ev("""() => { const T = itMapTable(), g = itGraphGet(), s = g.at.get(whIdOf('1DQ1-A')); const d = new Map([[s, 0]]), q = [s]; for(const x of q){ if(d.get(x) === 5){ window.TG = g.ids[x]; break; } for(const y of T.adj[x]) if(!d.has(y)){ d.set(y, d.get(x) + 1); q.push(y); } }
              ssoClientId = () => 'madeUp'; sso.who = {id: 95000001, name: 'Your Main'}; sso.scp = [SSO_WP]; ssoOnShown = () => true; itRpSendSave(true); esiFetch = async (u) => ({status: String(u).includes('waypoint') ? 204 : 404, ok: String(u).includes('waypoint'), headers: new Headers(), json: async () => ({})}); }""")
            v0 = ev("itm.view.k === itm.kMin"); ev("async () => { await itRpGo('tv', -1, TG); }"); pg.wait_for_timeout(300)
            r = ev("() => { const L = whWay(TG).parts.flatMap(p => p.ids).map(x => itGraphGet().at.get(x)), Q = itm.Q; return [itm.view.k > itm.kMin * 1.5, L.every(i => Q[2 * i] > 0 && Q[2 * i] < itm.W && Q[2 * i + 1] > 0 && Q[2 * i + 1] < itm.H), (itm.tags || []).map(t => t.kind).sort(), itm.box.querySelector('.it-rp-note').textContent]; }")
            if not v0 or r[0] is not True or r[1] is not True or r[2] != ['EXIT', 'dest']: bad(f'a route sent from the wormhole is what the map shows: {v0}, {r[:3]}')
            if 'New kills aren’t read in a wormhole' not in r[3]: bad(f'the note says kills aren\'t read: {r[3]!r}')
        ctx.close()
    if 'other' in parts:
        ctx, pg = start(b, html, w, errs, intel=False); ev = pg.evaluate
        r = ev("""() => { const T = whTable(), J = T.ids.find((n, i) => T.cls[i] === '3' && /^J/.test(T.names[i])); whSeen(J, Date.now(), false, 5); itMapRefresh(true); itRender(true); const o = [itm.noYou, itNoSysWarnHtml(), itOffNeed('ny'), itOffNeed('jumps')];
          whYouNew(); o.push(itInJ()); whSeen(J, Date.now() + 5, false, 6); o.push(itInJ());
          it.on = false; itLockHear({on: true, s: 'jsp', n: 0, h: 0}); o.push(itMarkState()); itLockHear({on: false}); return o; }""")
        if r != [True, '', 'intel', 'loc', False, True, 'jsp']: bad(f'Intel off in a wormhole; another character as You; another tab\'s lamp: {r}')
        ctx.close()
    return out, errs

MUTANTS = [
    ('Intel counting in a wormhole', "function itMySys(){ return itInJ() ? null : ", "function itMySys(){ return itInJ() ? whS.st.links.length && whIdOf('1DQ1-A') : ", ('main',)),
    ('Near You shown', "&& !itOffCard() && !itInJ(); }", "&& !itOffCard(); }", ('main',)),
    ('a saved Distance empties the Feed', "  if(f.dist && !itInJ()) L", "  if(f.dist) L", ('main',)),
    ('Distance still pressable', "${itOnHtml(jw && k !== 'types', 'disabled')}", "", ('main',)),
    ('the lamp says Clear', "  if(itInJ()) return 'jsp';", "", ('main',)),
    ('no line', "  if(itInJ() && it.on && !it.err) return {c: ''", "  if(false) return {c: ''", ('main',)),
    ('the feed called down', "!it.on || !it.kf || itInJ() || (it.kf.blk", "!it.on || !it.kf || (it.kf.blk", ('main',)),
    ('Location off', "my || (itInJ() && it.me && it.me.sys) ? `${whName(my || whS.last)}", "my ? `${whName(my)}", ('main',)),
    ('no EXIT', "for(const [i, old] of exits) put(", "for(const [i, old] of []) put(", ('main',)),
    ('an old exit not amber', "'EXIT', 'EXIT', old ? amber :", "'EXIT', 'EXIT', false ? amber :", ('main',)),
    ('a greyed pick still followed', "if(it.on && !itm.noYou) return s;", "if(it.on) return s;", ('main',)),
    ('the galaxy faded', ": !off && !itm.noYou && (Dg[i] < 0", ": !off && (Dg[i] < 0", ('main',)),
    ('no tag on a route to Home', "itMapEnds(c, F, you < 0 ? -1 : hoR, big, r);", "itMapEnds(c, F, hoR, big, r);", ('main',)),
    ('an old kill note', "it.on && it.kfNote && !itInJ() ?", "it.on && it.kfNote ?", ('main',)),
    ('an empty Feed blames Distance', "(it.set.feed.dist && !itInJ()) ?", "it.set.feed.dist ?", ('main',)),
    ('your pin on the exit', "function itMapYou(){ return itm.noYou ? -1 : itm.home; }", "function itMapYou(){ return itm.noYou && !itInJ() ? -1 : itm.home; }", ('main',)),
    ('a sent route not shown', "itm.via.add(t); itm.fit = itInJ();", "itm.via.add(t);", ('route',)),
    ('no word about kills in the note', "if(mode === 'tv' && it.on && itInJ()) more.push(", "if(false) more.push(", ('route',)),
    ('paused by another character', "&& !!whS && !whS.youNew && whInJ(); }", "&& !!whS && whInJ(); }", ('other',)),
    ('another tab hears Clear', "'broken', 'jsp'].includes(m.s)", "'broken'].includes(m.s)", ('other',)),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in (1440, 390):
            out, errs = cases(b, HTML, w)
            for o in out: check(False, o)
            check(not out, f'{w} px: Intel in a wormhole, the exits, alerts, back again, a sent route')
            check(not errs, f'no page errors {errs[:3]}')
        for name, old, new, parts in ([] if os.environ.get('IW_FAST') else MUTANTS):
            if PAGE.count(old) != 1: check(False, f'mutant "{name}": its line isn\'t in the page once'); continue
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f:
                f.write(PAGE.replace(old, new)); mp = f.name
            try:
                mo, me = cases(b, mp, 1440, parts)
                check(bool(mo), f'mutant "{name}" fails ({(mo or me or ["nothing"])[0][:110]})')
            except Exception as e: check(False, f'mutant "{name}": the check itself stopped: {str(e).splitlines()[0][:120]}')
            finally: os.unlink(mp)
        b.close()
    print('FAILURES:', NS['fails'])
    sys.exit(1 if NS['fails'] else 0)
