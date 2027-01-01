"""Intel for new users: an example of Intel at work (v2026.11.07.7, build queue 017; Project docs roadmap/intel-example-plan.md and
roadmap/intel-example-build-review.md; mockup Claude outputs/intel_example_mockup.html).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/intel_example_check.py [index.html]   -> 'FAILURES: N' (must be 0)

intel_check.py's stand-ins (its made-up Chatlogs folder, ESI and system names, the R2Z2 stand-in), then:
  * a new user (nothing saved): the example under the live map (build queue 110, the owner: "Live map replaces its map (Recommended)"; the
    setup steps are in the settings): the EXAMPLE tag, its title, the page's own rows from IT_EXAMPLE (7 Near You rows, the Feed's first 5),
    no map of its own, the notes 1-4 and the foot line; each of the 4 markers on its target (within 4 px) at 1440 and 390;
  * no leaks: drawing it asks nothing of anyone (only ship icons from images.evetech.net), writes nothing to localStorage, plays no
    sound, shows no notification, leaves Intel's state (its lists, filters, names, Standings) and the map's state as they were;
  * inert: Tab never lands inside it, a press on its kill badge or a pilot opens nothing; every chip's corporation and alliance has
    its emblem (an inline image, no empty logo box) and ticker;
  * 390 px: no sideways scroll, the Feed under Near You;
  * v2026.11.07.8: the switch is disabled (its hover says what's missing) until a folder is chosen and a channel ticked;
  * the bug found at 017's review (the owner: "why would we allow intel to be turned out if no intel channels have been linked and
    chosen?"): the folder chosen, no channel ticked, the switch: Intel stays off and says to choose the channels; on with a channel,
    unticking the last one stops it;
  * a quiet start (on, nothing reported yet): the empty lists on top and the example below them; the first real report: gone, and
    remembered (dscanItExGone) while the folder is linked; the window emptied: still gone; reloaded with the folder: gone; with no
    folder linked: shown again; "See an example" in the info panel: shown with the shared close button, which takes it away again;
  * a browser without the folder picker: the amber note above the map (Chrome or Edge), the example still shown; Brave (a stand-in
    navigator.brave): the Brave line with brave://flags/#file-system-access-api as text (no link, no button), and INTEL-01 on the
    button press says the same; the picker there too (the flag on): no note.
  * build queue 110 (it replaced 055's still copies of the live map's controls), at 1440, 899, 760, 390 and 320 px: the example under the
    live map, no canvas or id in it, its two lists side by side from 900 px and stacked under it, the markers on their targets, no sideways
    scroll; with another stack saved (Region, Only Kills), the live map keeps it and Intel's lists stay empty;
  * mutants, each must fail (see MUTANTS).
v2026.11.07.6 fails (no example, and the switch turns on with no channel). v2026.12.15.1 fails 110's cases (the example has its own map).
"""
import sys, os, re, json, time, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
_src = open(os.path.join(HERE, 'intel_check.py'), encoding='utf-8').read()
_src = _src[:_src.index('with sync_playwright() as p:')]
NS = {'__file__': os.path.join(HERE, 'intel_check.py'), '__name__': 'intel_check_prefix'}
exec(compile(_src, 'intel_check.py (first part)', 'exec'), NS)
globals().update({k: v for k, v in NS.items() if not k.startswith('__') and k not in ('check', 'fails')})
check = NS['check']
from playwright.sync_api import sync_playwright

REQ = []
SPY = r"""(() => { window.__ls = []; const s = Storage.prototype.setItem; Storage.prototype.setItem = function(k, v){ window.__ls.push(k); return s.call(this, k, v); }; })();"""
STATE = """() => JSON.stringify({feed: it.feed.length, near: it.near.size, fl: it.fl.length, q: it.q, names: !!it.names, set: JSON.stringify(it.set), me: JSON.stringify(it.me),
  side: JSON.stringify(side.rec), pins: [...itm.pinned].length, you: itMapYou(), st: JSON.stringify(itMapSt()), ex: itExOrg})"""
# build queue 110: the example's own map is gone (the live map is above it), so four markers: 3 the alert range, 4 a kill badge
MARKS = """() => { const f = document.querySelector('#intelPanel .itx'); if(!f) return null; const E = (s) => f.querySelector(s);
  const al = f.querySelectorAll('.itx-near .it-nb.alert'), T = {1: E('.itx-feed .it-fd.rep'), 2: E('.itx-near .it-nb'), 3: al[1] || al[0], 4: E('.itx-near .it-kl')};
  const F = f.getBoundingClientRect(), W = E('.itx-wrap').getBoundingClientRect(), all = [...f.querySelectorAll('[data-itx-mk]')].length;
  return [...[1, 2, 3, 4].map(n => { const m = f.querySelector(`[data-itx-mk="${n}"]`), r = m.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    if(m.hidden) return [n, 'hidden'];
    const inF = r.left >= F.left - 1 && r.right <= F.right + 1 && r.top >= F.top - 1 && r.bottom <= F.bottom + 1;
    const t = T[n]; if(!t) return [n, 'no target']; const b = t.getBoundingClientRect();
    const ok = n === 4 ? Math.abs(cx - Math.min(b.right + 16, W.right - 10)) <= 4 && Math.abs(cy - (b.top + 7)) <= 4 : Math.abs(cx - b.left) <= 4 && cy >= b.top - 2 && cy <= b.bottom + 2;
    return [n, inF && ok]; }), ['count', all === 4]]; }"""
INFO = """() => { const f = document.querySelector('#intelPanel .itx'); if(!f) return null; const p = f.parentElement;
  const map = document.querySelector('#intelPanel .it-mapwrap'), R = (e) => e.getBoundingClientRect(), cols = [...f.querySelectorAll('.itx-cols > div')].map(R);
  return {tag: f.querySelector('.itx-tag').textContent, title: f.querySelector('.itx-t').textContent, ctx: (f.querySelector('.itx-h .ctx') || {}).textContent,
    near: f.querySelectorAll('.itx-near .it-nb').length, feed: f.querySelectorAll('.itx-feed .it-fd').length, maps: f.querySelectorAll('canvas, .it-map-box, .it-mapwrap, .itx-map').length, live: document.querySelectorAll('#intelPanel .it-map-box canvas').length > 0,
    cols: cols.length === 2 ? (cols[1].left >= cols[0].right ? 'side' : cols[1].top >= cols[0].bottom ? 'stacked' : 'over') : cols.length, ids: f.querySelectorAll('[id]').length, steps: document.querySelectorAll('#intelPanel .it-setup').length,
    notes: [...f.querySelectorAll('.itx-notes li')].map(l => l.textContent.trim()), foot: f.querySelector('.itx-foot').textContent,
    afterMap: !!map && !!f.closest('.it-mapwrap .it-feedcol.op .it-fbody'), inert: f.querySelector('.itx-body').inert,
    role: f.getAttribute('role'), label: f.getAttribute('aria-label'), close: !!f.querySelector('button.x-close'),
    logos: [...f.querySelectorAll('.it-seg.grp')].map(g => [!!g.querySelector('.it-lg img[src^="data:image/svg+xml"]'), (g.querySelector('.tk') || {}).textContent || '']),
    emptyLogo: f.querySelectorAll('.it-lg:not(:has(img))').length, tkFor: f.querySelectorAll('[data-tk-for]').length, sw: document.documentElement.scrollWidth}; }"""
NOTES = ['1A report from your intel channel: read as your scouts type it: who, what they fly, where.', '2How far, in jumps: Near You lists everything within reach, nearest first.',
         '3Inside your alert range: a sound and a desktop notice if you turn them on, and an amber mark on your profile, from any tab.',
         '4Kills nearby: from zKillboard as they happen; press one to see the attacking fleet and its fits.']
FOOT = 'With Intel on, these reports and kills are on the map too; hover one for its route to you. Your own reports replace this example as soon as the first one arrives.'

# ---- build queue 110 (it replaced 055's still copies of the map's controls): the example is Near You and the Feed only, under the live map ----
PAGE = open(HTML, encoding='utf-8').read()
def layout(b, html, widths=(1440, 899, 760, 390, 320)):
    out, errs = [], []
    for w in widths:
        ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 1000}); ctx.on('page', lambda pg: pg.on('pageerror', lambda e: errs.append(str(e)[:200])))
        ctx.add_init_script(FS); route(ctx)
        pg = ctx.new_page(); pg.goto('file://' + html)
        pg.evaluate("(s) => { localStorage.clear(); localStorage.setItem('dscanSide', JSON.stringify(s)); localStorage.setItem('tvMapStack', JSON.stringify({v: 1, colour: 'region', view: 'map', only: {kills: true}})); }", SIDE); pg.reload(); pg.wait_for_timeout(500)
        pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.evaluate('itFeedOpen(true)'); pg.wait_for_timeout(1200)
        I, M = pg.evaluate(INFO), pg.evaluate(MARKS); t = f'{w} px:'
        st = pg.evaluate("() => [itMapSt().colour, JSON.parse(localStorage.getItem('tvMapStack')).colour, itMapYou(), it.feed.length, it.near.size]")
        if not I: out.append(f'{t} no example'); ctx.close(); continue
        if I['maps'] or not I['live'] or not I['afterMap']: out.append(f"{t} a map in the example ({I['maps']}), or not in the live map's drawer ({I['live']}, {I['afterMap']})")
        if I['ids']: out.append(f"{t} {I['ids']} ids in the example")
        if I['cols'] != ('side' if w >= 900 else 'stacked'): out.append(f"{t} the two lists {I['cols']}")
        if not all(ok is True for _, ok in M): out.append(f'{t} markers {M}')
        if I['sw'] > w: out.append(f"{t} sideways scroll ({I['sw']})")
        if st != ['region', 'region', -1, 0, 0]: out.append(f'{t} the live map or Intel touched by the example {st}')
        ctx.close()
    return out, errs
# each mutant's line is one line with no leading space: the served copy (tools/publish.py) drops comments and indentation
MUTANTS = [
    ('the example beside the drawer', "${itFeedInHtml(ex, itFeedListHtml)}</div>${itExampleHtml()}</div></div>`;", "${itFeedInHtml(ex, itFeedListHtml)}</div></div>${itExampleHtml()}</div>`;", (1440,)),
    ('the lists never stacked', "@media (max-width:899px){ .itx-cols{grid-template-columns:minmax(0, 1fr);} }", "", (390,)),
    ('a fifth marker', "function itExMarksHtml(){ return [1, 2, 3, 4].map(", "function itExMarksHtml(){ return [1, 2, 3, 4, 5].map(", (1440,)),
    ('Intel\'s state not put back', "for(const k of keys){ if(has[k]) it[k] = save[k]; else delete it[k]; }", "", (1440,)),
]

with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    def new_ctx(w, init=''):
        ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 1000}); ctx.on('page', lambda pg: pg.on('pageerror', lambda e: errs.append(str(e)[:200])))
        ctx.add_init_script(SPY)
        if init: ctx.add_init_script(init)
        ctx.add_init_script(FS); route(ctx)
        ctx.on('request', lambda r: REQ.append(r.url) if not r.url.startswith('file:') else None)
        return ctx
    def drawer(pg): pg.evaluate('itFeedOpen(true)'); pg.wait_for_timeout(700)   # 143: the example is in the Feed's drawer
    def fresh(ctx):
        pg = ctx.new_page(); pg.goto('file://' + HTML)
        pg.evaluate("(s) => { localStorage.clear(); localStorage.setItem('dscanSide', JSON.stringify(s)); }", SIDE); pg.reload(); pg.wait_for_timeout(500)
        return pg

    # ---- a new user, 1440 ----
    ctx = new_ctx(1440); pg = fresh(ctx)
    pg.wait_for_timeout(1500)   # the page's own start-up writes (lookup counts, saved at most once a second) are done
    pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.evaluate('itFeedOpen(true); itFeedOpen(false)'); pg.wait_for_timeout(600)
    pg.evaluate('it.set.feedOpen = true'); s0 = pg.evaluate(STATE); pg.evaluate('it.set.feedOpen = false'); pg.evaluate("() => { window.__ls = []; }"); n0 = len(REQ)
    drawer(pg); pg.evaluate("() => { window.__ls = window.__ls.filter(k => k !== 'dscanIntel'); }"); pg.wait_for_timeout(1000)   # opening the drawer is kept (feedOpen)
    I = pg.evaluate(INFO)
    check(I and I['tag'] == 'EXAMPLE' and I['title'] == 'What Intel looks like once it’s running' and I['ctx'] == 'made-up pilots on real systems' and I['afterMap'] and I['steps'] == 0
          and I['role'] == 'region' and I['label'] == 'Example: what Intel shows once it’s running' and not I['close'],
          f'a new user: the example in the Feed drawer on the live map (143; no setup steps on the card), tagged EXAMPLE, its title and context, a region, no close button {I and {k: I[k] for k in ("tag", "title", "afterMap", "steps", "close")}}')
    check(I and I['near'] == 7 and I['feed'] == 5 and I['maps'] == 0 and I['notes'] == NOTES and I['foot'] == FOOT,
          f'the page\'s own rows (7 Near You, the Feed\'s first 5), no map of its own, the notes 1-4 and the foot line {I and (I["near"], I["feed"], I["maps"], I["notes"][:1])}')
    M1 = pg.evaluate(MARKS)
    check(M1 and all(ok is True for _, ok in M1), f'1440: each marker on its target {M1}')
    check(I and I['logos'] and all(a and re.fullmatch(r'[\[<][A-Z]{3,5}[\]>]', t) for a, t in I['logos']) and I['emptyLogo'] == 0 and I['tkFor'] == 0,
          f'every corporation and alliance on a chip: its emblem (an inline image) and its ticker; no empty logo box, no ticker left to look up ({len(I["logos"]) if I else 0} groups)')
    asked = [u for u in REQ[n0:] if not re.match(r'https://images\.evetech\.net/types/\d+/icon', u)]
    s1 = pg.evaluate(STATE); ls = pg.evaluate("() => window.__ls"); snd = pg.evaluate("() => [__fs.beeps, __fs.notes.length]")
    check(not asked and s0 == s1 and not ls and snd == [0, 0] and pg.evaluate("() => document.querySelector('#profile').dataset.it || ''") in ('', 'off'),
          f'no leaks: nothing asked but ship icons {asked[:3]}, Intel\'s and the map\'s state unchanged {s0 == s1}, no storage write {ls}, no sound or notice {snd}')
    # inert: Tab never lands inside, a press does nothing
    inside = []
    for _ in range(60):
        pg.keyboard.press('Tab'); inside.append(pg.evaluate("() => !!(document.activeElement && document.activeElement.closest('.itx-body'))"))
    kb = pg.evaluate("() => { const r = document.querySelector('.itx .itx-near .it-kl').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    pg.mouse.click(kb[0], kb[1]); pg.wait_for_timeout(400)
    pn = pg.evaluate("() => { const r = document.querySelector('.itx .itx-feed .it-seg.nmb').getBoundingClientRect(); return [r.left + 5, r.top + r.height / 2]; }")
    pg.mouse.click(pn[0], pn[1]); pg.wait_for_timeout(400)
    tab = pg.evaluate("() => [document.querySelector('.tab-btn.active').id, !document.querySelector('#tabBtnFleet') || document.querySelector('#tabBtnFleet').hidden || !document.querySelector('#tabBtnFleet').checkVisibility()]")
    check(not any(inside) and tab[0] == 'tabBtnIntel' and tab[1], f'inert: Tab never lands inside the example ({sum(inside)} of 60), a press on its kill badge or a pilot opens nothing {tab}')
    pg.close()

    # ---- the bug: no channel, no Intel ----
    # v2026.11.07.8 (the owner: off limits until a folder is chosen and a channel is ticked); 143: pressed before that, the key opens the settings
    SW = "() => { const s = document.querySelector('#intelSw'); return [it.on, s.getAttribute('aria-checked') === 'true', !!document.querySelector('#intelPanel .it-pop'), s.title, [...document.querySelectorAll('#intelPanel .it-lab')].map(x => x.innerText.replace(/\\s+/g, ' ').trim()).join('|')]; }"
    pg = fresh(ctx); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.wait_for_timeout(300)
    s0 = pg.evaluate(SW); pg.click('#intelSw', force=True); pg.wait_for_timeout(400); s0b = pg.evaluate(SW)
    check(s0[:3] == [False, False, False] and s0[4] == 'Intel isn’t set up Set up' and s0b[:3] == [False, False, True],
          f'no folder: the label says so, a press of the power key opens the settings and starts nothing {s0} {s0b[:3]}')
    setup_logs(pg); it_folder(pg); pg.wait_for_timeout(500)
    off = pg.evaluate(SW)
    check(off[:2] == [False, False] and off[4] == 'Intel isn’t set up Set up', f'the folder chosen, no channel ticked: still not set up {off}')
    pg.evaluate("() => { it.on = false; itStart().then(() => itSwSync()); }"); pg.wait_for_timeout(400)
    g = pg.evaluate("() => [it.on, document.querySelector('#itNotes').textContent]")
    check(g[0] is False and 'Choose your intel channels first' in g[1], f'... and itStart itself still refuses with no channel {g}')
    pg.check('[data-it-chan="region.intel"]'); pg.check(f'[data-it-me="{MAIN}"]'); pg.wait_for_timeout(100)
    en = pg.evaluate(SW)
    check(en[:2] == [False, False] and en[4] == 'Intel off Turn on', f'a channel ticked: the key turns it on {en}')
    pg.evaluate("() => { __fs.perm = 'denied'; }"); pg.click('#intelSw'); pg.wait_for_timeout(800)
    dn = pg.evaluate(SW); pg.evaluate("() => { __fs.perm = 'granted'; }")
    check(dn[:2] == [False, False] and '(INTEL-02)' in pg.inner_text('#itNotes'), f'pressed, the browser refuses the folder: Intel stays off, the key dark, the bar says why {dn}')
    pg.click('#intelSw'); pg.wait_for_timeout(2500)
    on = pg.evaluate("() => it.on")
    pg.click('[data-it-act="gear"]'); pg.wait_for_timeout(300); pg.evaluate("() => document.querySelector('.it-pop [data-it-chan=\"region.intel\"]').click()"); pg.wait_for_timeout(500)   # a click: the box is redrawn away as it stops
    st = pg.evaluate("() => [it.on, document.querySelector('#itNotes').textContent, document.querySelector('#intelPanel .it-lab').textContent]")
    check(on is True and st[0] is False and 'no intel channel is ticked' in st[1] and st[2] in ('', 'Intel isn’t set upSet up'), f'on with a channel, then the last one unticked: Intel stops and says why {on} {st}')
    pg.close()

    # ---- a quiet start, then the first real report ----
    pg = fresh(ctx); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()')
    W(pg, F_LOCAL_MAIN, header('Local', 'Your Main', NOW - 7200) + line(NOW - 4000, 'EVE System', 'Channel changed to Local : 1DQ1-A*'))
    W(pg, F_INTEL, header('region.intel', 'Your Main', NOW - 7000) + line(NOW - 6990, 'EVE System', 'Channel MOTD: hi'))
    it_folder(pg); pg.wait_for_timeout(500)
    pg.check('[data-it-chan="region.intel"]'); pg.check(f'[data-it-me="{MAIN}"]'); pg.wait_for_timeout(100)
    pg.click('#intelSw'); pg.wait_for_timeout(3000)
    q = pg.evaluate("() => { const f = document.querySelector('#intelPanel .itx'), l = document.querySelector('#itFeedList'); return [it.on, it.feed.length, !!f, !!f && !!l && !!(l.compareDocumentPosition(f) & 4), !!f && !!f.querySelector('button.x-close')]; }")
    check(q == [True, 0, True, True, False], f'a quiet start (on, nothing reported): the empty lists on top and the example below them, no close button {q}')
    # drawn again with Intel on (the example's alert-range rows would alert if they were live): no sound, notice or alert state; Standings back
    lk = pg.evaluate("""() => { const a = [__fs.beeps, __fs.notes.length, it.alerted.size, it.alerts || 0, JSON.stringify(side.rec)]; itEx.html = null; itRender(true);
      return [a, [__fs.beeps, __fs.notes.length, it.alerted.size, it.alerts || 0, JSON.stringify(side.rec)], (side.rec && side.rec.corp || {}).id]; }""")
    check(lk[0] == lk[1] and lk[2] == M.CORP, f'the example drawn again while Intel is on: no sound, notice or alert, your Standings as they were {lk[0][:4]} -> {lk[1][:4]}, Standings same {lk[0][4] == lk[1][4]}, yours {lk[2]}')
    pg.evaluate("() => { window.__ls = []; }")
    W(pg, F_INTEL, line(time.time() - 5, 'Kai Rhenn', 'T5ZI-S Seren Ketter sabre')); pg.wait_for_timeout(3500)
    g = pg.evaluate("() => [it.feed.length > 0, !!document.querySelector('#intelPanel .itx'), localStorage.getItem('dscanItExGone'), window.__ls.filter(k => k === 'dscanItExGone').length]")
    check(g == [True, False, '1', 1], f'the first real report: the example gone, remembered once (dscanItExGone) {g}')
    pg.evaluate("() => { it.feed = []; it.near = new Map(); itRender(true); }"); pg.wait_for_timeout(300)
    check(not pg.evaluate("() => !!document.querySelector('#intelPanel .itx')"), 'the window emptied later: it stays gone')
    # "See an example": shown with the close button; closed: gone
    pg.evaluate("() => { const d = document.querySelector('#intelPanel .it-head details.info-pop'); d.open = true; }")
    pg.evaluate("() => document.querySelector('#intelPanel .it-head [data-it-act=\"example\"]').click()"); pg.wait_for_timeout(800)
    v = pg.evaluate("() => { const f = document.querySelector('#intelPanel .itx'); return [!!f, !!f && !!f.querySelector('button.x-close'), !!document.querySelector('#intelPanel details.info-pop[open]'), document.activeElement && document.activeElement.matches('.itx button.x-close')]; }")
    pg.evaluate("() => document.querySelector('#intelPanel .itx button.x-close').click()"); pg.wait_for_timeout(500)
    v2 = pg.evaluate("() => !!document.querySelector('#intelPanel .itx')")
    check(v == [True, True, False, True] and v2 is False, f'"See an example" in the info panel: shown with the shared close button (focused), the panel closed; closed: gone {v} {v2}')
    # the stand-in folder can't be kept in IndexedDB as a real one is (a plain object): after the reload it is put back by hand, as the
    # page's start-up does with the kept handle
    pg.reload(); pg.wait_for_timeout(1500); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.wait_for_timeout(500)
    rl = pg.evaluate("() => { it.dir = {kind: 'directory', name: 'Chatlogs'}; itRender(true); return [!!it.dir, !!document.querySelector('#intelPanel .itx')]; }")
    check(rl == [True, False], f'reloaded with the folder still linked: still gone {rl}')
    pg.close()
    ctx.close()
    ctx = new_ctx(1440); pg = ctx.new_page(); pg.goto('file://' + HTML); pg.evaluate("() => { localStorage.clear(); localStorage.setItem('dscanItExGone', '1'); }"); pg.reload(); pg.wait_for_timeout(800)
    pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.wait_for_timeout(1200)
    check(pg.evaluate("() => [!!it.dir, !!document.querySelector('#intelPanel .itx')]") == [False, True], 'remembered as gone, but no folder linked (another browser, the folder unlinked): shown again')
    ctx.close()

    # ---- 390 px ----
    ctx = new_ctx(390); pg = fresh(ctx); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); drawer(pg); pg.wait_for_timeout(1000)
    I = pg.evaluate(INFO); M2 = pg.evaluate(MARKS)
    check(I and I['sw'] <= 390 and I['cols'] == 'stacked' and I['maps'] == 0 and all(ok is True for _, ok in M2),
          f'390 px: no sideways scroll ({I and I["sw"]}), the Feed under Near You ({I and I["cols"]}), each marker on its target {M2}')
    ctx.close()

    # ---- a browser without the folder picker; Brave ----
    NOTE = "() => { const n = document.querySelector('#itNotes .it-nofs'); return n ? [n.textContent, n.closest('.sys-strip') !== null, n.querySelectorAll('a, button:not(.x-close)').length, (n.querySelector('code') || {}).textContent || '', !!document.querySelector('#intelPanel .itx')] : [null, !!document.querySelector('#intelPanel .itx')]; }"
    ctx = new_ctx(1440, "window.__noFsApi = true;"); pg = fresh(ctx); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.wait_for_timeout(1000)
    n1 = pg.evaluate(NOTE)
    check(n1[0] and n1[0].startswith('Intel can’t run in this browser. It needs Chrome or Edge on a computer') and n1[1] and n1[2] == 0 and n1[4], f'no folder picker (Firefox, Safari): a line in the amber bar, the example still shown {n1}')
    ctx.close()
    ctx = new_ctx(390, "window.__noFsApi = true; navigator.brave = {isBrave: () => Promise.resolve(true)};"); pg = fresh(ctx); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.wait_for_timeout(1000)
    n2 = pg.evaluate(NOTE); sw = pg.evaluate("() => document.documentElement.scrollWidth")
    it_folder(pg); pg.wait_for_timeout(400)
    e1 = pg.evaluate("() => document.querySelector('#itNotes').textContent")
    check(n2[0] and n2[0].startswith('Brave turns off the folder picker Intel needs.') and 'brave://flags/#file-system-access-api' in n2[0] and n2[2] == 0 and n2[4] and sw <= 390
          and 'brave://flags/#file-system-access-api' in e1 and '(INTEL-01)' in e1,
          f'Brave without the picker: its own line, the flag\'s address as text (no link or button), no sideways scroll at 390 ({sw}); INTEL-01 says the same {n2[:1]} {e1[:80]}')
    ctx.close()
    ctx = new_ctx(1440, "navigator.brave = {isBrave: () => Promise.resolve(true)};"); pg = fresh(ctx); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.wait_for_timeout(1000)
    n3 = pg.evaluate(NOTE)
    check(n3[0] is None and n3[1], f'Brave with the flag on (the picker there): no note, the example shown {n3}')
    ctx.close()
    # ---- build queue 110 ----
    o5, e5 = layout(b, HTML)
    for o in o5: check(False, o)
    check(not o5, 'build queue 110: the example under the live map, no map or id of its own, side by side from 900 px and stacked under it, its markers placed, nothing of the live map or Intel touched, at 1440, 899, 760, 390 and 320 px')
    errs += e5
    for name, old, new, ws in MUTANTS:
        if PAGE.count(old) != 1: check(False, f'mutant "{name}": its line isn\'t in the page once'); continue
        with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f:
            f.write(PAGE.replace(old, new)); mp = f.name
        try:
            mo, me = layout(b, mp, ws)
            check(bool(mo) or bool(me), f'mutant "{name}" fails ({(mo or me or ["nothing"])[0][:110]})')
        finally: os.unlink(mp)
    b.close()
check(not errs, f'no page errors {errs[:3]}')
print(f"FAILURES: {NS['fails']}")
sys.exit(1 if NS['fails'] else 0)
