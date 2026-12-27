"""The Wormholes tab's combat sites guide (build queue 106; roadmap/combat-sites-plan.md, mockup `Claude outputs/combat_sites_mockup.html`; the
owner: "provides information on combat sites by wh class > site name. would include dps/tank required. summarizing what the site entails and how
best to approach it. add a "triggers" view that lets you see each wave, kill order, triggers, etc.").

    python3 -I tools/page_checks/combat_sites_check.py [index.html]   -> 'FAILURES: N' (must be 0)

The page and the real data file (data/wh-sites.json, made by tools/gen_wh_sites.py) are served from a made-up http origin through Playwright's
router (a file:// page can't fetch), so the page's one same-origin request is counted and can be made to fail; nothing else is reached.
What the waves should add up to is worked out here, in Python, from the data file (the largest spawn of each line), not from the page's
functions. At 1440 and 390 px:
  1. the Sites button sits right after Types; it opens on the class of the system in focus (a made-up C4), C1 with no J-space system;
     the file is asked for once (a second opening asks nothing);
  2. each class lists its 8 sites under Combat sites, Data sites, Relic sites, then (build queue 116) the gas sites of its range under Gas sites;
  3. every wave of every site: its DPS and HP as the data file sums them (the plan's examples: Perimeter Ambush Point 182 / 159 / 194,
     Integrated Terminus 579 / 390 / 665, within 1); the Sleeper EHPs the plan checked against the wiki's table;
  4. reps to break: two Sleepless Wardens need (59 + 73) / 0.3 = 440 DPS on one;
  5. kill order: Integrated Terminus wave 3 Safeguard, Emergent Upholder, Emergent Defender; every trigger last in its wave in every site;
     Quarantine Area shows no trigger tag and says its triggers are random;
  6. (build queue 133, roadmap/sites-drifter-plan.md) the C5/C6 combat, data and relic sites: one capital escalation on 15 of them, 3 Upgraded Avengers in C5
     and 4 in C6 (CCP's numbers, written here), combat sites' rule (each kind of capital, before wave 2) and data and relic sites' (once per site); the
     optional Drifter on the 8 combat sites (their names written here) and no others: its line, its block after the last wave with both ships as buttons;
     an older data file (no `dr`): no Drifter, no page error;
  7. Your DPS: 1200 kept as tvWhCsDps.c4, the line redrawn and the field kept (focus stays); letters change nothing;
  8. a failed load says so with WH-07; opening again asks again and loads;
  9. the wiki link names the site's page, is the site's cyan like every link out (120) and asks before leaving (leaveAsk);
  10. 390 px: the list, then a site with "‹ All C4 sites" (the list hidden), back; 44 px targets; no sideways scroll; no page errors.
Mutants (each must fail a case): no trigger-last rule; a "0-2" counted as 0; reps without the remote repairers; open on C1 always; ask for
the file on every opening; Your DPS not kept; the error without its code; one escalation rule for all; no Drifter block; an older data file not read.
"""
import sys, os, re, json, tempfile
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
DATA = json.load(open(os.path.join(REPO, 'data', 'wh-sites.json'), encoding='utf-8'))
ORIGIN = 'http://tv-sites.test'
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails += 1

# ---- what the waves should be, from the data file alone
S = DATA['ships']
def wave_sum(w): return round(sum(hi * S[i]['dps'] for lo, hi, i, t in w)), round(sum(hi * S[i]['ehp'] for lo, hi, i, t in w))
SITE = {s['n']: s for s in DATA['sites']}
SHIP = {s['n']: s for s in S}

# 133: the sites and numbers of the plan, not read from the data file
DRIFTER = {'Core Garrison', 'Core Stronghold', 'Oruze Osobnyk', 'Quarantine Area', 'Core Citadel', 'Core Bastion', 'Strange Energy Readings', 'The Mirror'}
NO_ESC = {'Forgotten Core Information Pen'}
OLD = json.loads(json.dumps(DATA))
for _s in OLD['sites']: _s.pop('dr', None)

def start(b, html, w, errs, h=900, fail_first=False, data=None):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h})
    hits = {'data': 0, 'fail': fail_first}
    base = os.path.dirname(html)
    def route(r):
        u = urlparse(r.request.url)
        if f'{u.scheme}://{u.netloc}' != ORIGIN: return r.abort()
        path = u.path.lstrip('/')
        if path == 'data/wh-sites.json':
            hits['data'] += 1
            if hits['fail']: hits['fail'] = False; return r.fulfill(status=503, body='down')
            return r.fulfill(status=200, content_type='application/json', body=json.dumps(data).encode() if data else open(os.path.join(REPO, 'data', 'wh-sites.json'), 'rb').read())
        f = os.path.join(base, path)
        if os.path.isfile(f) and os.path.dirname(os.path.abspath(f)) == base: return r.fulfill(status=200, content_type='text/html', body=open(f, 'rb').read())
        return r.fulfill(status=404, body='')
    ctx.route('**/*', route)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(f'{ORIGIN}/{os.path.basename(html)}'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(300)
    pg.evaluate("switchTab('wh')"); pg.wait_for_timeout(200)
    return ctx, pg, hits

SEED_C4 = """() => { const T = whTable(); let id = null; for(let i = 0; i < T.ids.length; i++){ if(WH_CLS_KEY[T.cls[i]] === 'c4' && /^J\\d{6}$/.test(T.names[i])){ id = T.ids[i]; break; } }
  whSeen(id, Date.now() - 60e3, false); whSave(); whSelect(id); whState().drawKey = ''; return id; }"""
POP = "() => { const p = document.querySelector('.wh-pop[data-pop=\"sites\"]'); return !!p && !p.hidden; }"
CLS = "() => (document.querySelector('[data-wh-cs-cls][aria-pressed=\"true\"]') || {}).dataset?.whCsCls || ''"

def open_sites(pg):
    pg.click('[data-wh-pop="sites"]'); pg.wait_for_timeout(250)

def pick(pg, cls, site, view='site'):
    pg.click(f'[data-wh-cs-cls="{cls}"]'); pg.wait_for_timeout(60)
    pg.click(f'[data-wh-cs-site="{site}"]'); pg.wait_for_timeout(60)
    if view == 'trig': pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(60)

WAVES = """() => [...document.querySelectorAll('.wh-cs-w')].map(w => ({h: w.querySelector('.wh-cs-wh').firstChild.textContent, t: w.querySelector('.wh-cs-wh span').textContent,
  rows: [...w.querySelectorAll('.wh-cs-ol > li')].map(l => ({n: l.querySelector('button[data-npc]').textContent, trig: !!l.querySelector('.d-sp')}))}))"""

def cases(b, html, parts=('open', 'list', 'figures', 'reps', 'order', 'esc', 'old', 'dps', 'fail', 'link', 'phone')):
    out, errs = [], []
    # 1. no J-space system: C1; then a C4 in focus: C4; the file asked for once
    ctx, pg, hits = start(b, html, 1440, errs); ev = pg.evaluate
    if 'open' in parts:
        order = ev("() => [...document.querySelectorAll('.wh-ctl [data-wh-pop]')].map(b => b.dataset.whPop)")
        if 'types' not in order or order.index('sites') != order.index('types') + 1: out.append(f'Sites should sit right after Types: {order}')
        open_sites(pg)
        if not ev(POP): out.append('the Sites button should open its pop-up')
        if ev(CLS) != 'c1': out.append(f'with no J-space system it should open on C1, not {ev(CLS)!r}')
        ev("() => whPopClose()")
    ev(SEED_C4); pg.wait_for_timeout(150)
    open_sites(pg)
    if 'open' in parts:
        if ev(CLS) != 'c4': out.append(f'a C4 in focus: it should open on C4, not {ev(CLS)!r}')
        if 'In focus:' not in ev("() => document.querySelector('.wh-pop[data-pop=\"sites\"] .wh-ty-top').textContent"): out.append('the top should say what is in focus')
        ev("() => whPopClose()"); open_sites(pg)
        if hits['data'] != 1: out.append(f'the data file should be asked for once over two openings, not {hits["data"]} times')
    # 2. each class: 8 sites under the three headings, then its gas sites (116)
    if 'list' in parts:
        for c in range(1, 7):
            pg.click(f'[data-wh-cs-cls="c{c}"]'); pg.wait_for_timeout(50)
            n = ev("() => document.querySelectorAll('.wh-cs-li').length"); heads = ev("() => [...document.querySelectorAll('.wh-cs-list .wh-sub')].map(x => x.textContent)")
            want = sorted(s['n'] for s in DATA['sites'] if s['c'] == c)
            gas = sum(1 for s in DATA['sites'] if s['c'] == c and s['k'] == 'g')
            got = sorted(ev("() => [...document.querySelectorAll('.wh-cs-li')].map(b => b.dataset.whCsSite)"))
            wh = ['Combat sites', 'Data sites', 'Relic sites'] + (['Gas sites'] if gas else [])
            if n != 8 + gas or heads != wh or got != want: out.append(f'C{c}: {n} sites under {heads}, want {8 + gas} under {wh} ({got} vs {want})'); break
    # 3. every wave of every site, against the data file's sums; the plan's examples
    if 'figures' in parts:
        page_w = ev("() => Object.fromEntries(whCs.data.sites.map(s => [s.n, s.w.map(w => { const x = whCsWave(w); return [Math.round(x.dps), Math.round(x.ehp)]; })]))")
        bad = [(n, page_w[n], [wave_sum(w) for w in s['w']]) for n, s in SITE.items() if page_w.get(n) != [list(wave_sum(w)) for w in s['w']]]
        if bad: out.append(f'{len(bad)} sites whose waves differ from the data file, e.g. {bad[0]}')
        for n, want in (('Perimeter Ambush Point', (182, 159, 194)), ('Integrated Terminus', (579, 390, 665))):
            got = [wave_sum(w)[0] for w in SITE[n]['w']]
            if any(abs(g - x) > 1 for g, x in zip(got, want)): out.append(f'{n}: waves {got}, the plan says {want}')
        for nm, ehp in (('Sleepless Keeper', 88629), ('Sleepless Sentinel', 147714), ('Sleepless Warden', 134933), ('Awakened Warden', 26400),
                        ('Awakened Keeper', 19250), ('Emergent Sentinel', 6600)):
            if SHIP[nm]['ehp'] != ehp: out.append(f'{nm}: {SHIP[nm]["ehp"]} EHP, the wiki\'s table and the plan say {ehp}')
        pick(pg, 'c4', 'Integrated Terminus', 'trig'); W = ev(WAVES)
        if [w['t'].split(' DPS')[0] for w in W] != ['579', '390', '665']: out.append(f'Integrated Terminus Triggers view: {[w["t"] for w in W]}')
    # 4. reps to break
    if 'reps' in parts:
        brk = ev("() => { const i = whCs.data.ships.findIndex(s => s.n === 'Sleepless Warden'); return whCsWave([[2, 2, i, 0]]).brk; }")
        if brk != 440: out.append(f'two Sleepless Wardens: reps need {brk} DPS, want (59 + 73) / 0.3 = 440')
    # 5. kill order
    if 'order' in parts:
        pick(pg, 'c4', 'Integrated Terminus', 'trig'); W = ev(WAVES)
        if [r['n'] for r in W[2]['rows']] != ['Sleepless Safeguard', 'Emergent Upholder', 'Emergent Defender']: out.append(f'Integrated Terminus wave 3 order: {[r["n"] for r in W[2]["rows"]]}')
        last = ev("() => whCs.data.sites.filter(s => !s.rand).flatMap(s => s.w.map((w, k) => { const o = whCsOrder(w), t = o.findIndex(l => l[3]); return t < 0 || o.slice(t).every(l => l[3]) ? '' : s.n + ' wave ' + (k + 1); })).filter(Boolean)")
        if last: out.append(f'a trigger not last in its wave: {last[:3]}')
        pick(pg, 'c5', 'Quarantine Area', 'trig'); W = ev(WAVES)
        if any(r['trig'] for w in W for r in w['rows']) or 'random' not in ev("() => document.querySelector('.wh-cs-det').textContent"): out.append('Quarantine Area: no trigger tag, and it should say its triggers are random')
    # 6. the capital escalation and the optional Drifter (133)
    if 'esc' in parts:
        n = 0
        for s in (s for s in DATA['sites'] if s['c'] >= 5 and s['k'] != 'g'):
            pick(pg, f"c{s['c']}", s['n']); t = ev("() => document.querySelector('.wh-cs-det').textContent"); av = f"{3 if s['c'] == 5 else 4}× Upgraded Avenger"
            pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(40); H = ev("() => [...document.querySelectorAll('.wh-cs-w')].map(w => w.querySelector('.wh-cs-wh').firstChild.textContent)"); W = ev(WAVES)
            dr = ev("() => { const d = document.querySelector('[data-wh-cs-drb]'); return d ? [[...d.querySelectorAll('li button[data-npc]')].map(b => [Number(b.dataset.npc), b.textContent]), d.textContent] : null; }"); pg.click('[data-wh-cs-view="site"]')
            kind = s['k'] == 'a'; has = s['n'] in DRIFTER; esc = s['n'] not in NO_ESC; n += esc
            want = [f'Wave {k + 1}' for k in range(len(s['w']))] + (['Optional: the Drifter'] if has else []) + ((['Capital escalation, for each kind of capital'] if kind else ['Capital escalation']) if esc else [])
            if H != want: out.append(f"{s['n']}: its blocks {H}, want {want}")
            if esc and (len(W[-1]['rows']) != 1 or W[-1]['rows'][0]['n'] != 'Upgraded Avenger' or not W[-1]['t'].startswith(f"{(3 if s['c'] == 5 else 4) * SHIP['Upgraded Avenger']['dps']:,} DPS")): out.append(f"{s['n']}: the escalation {W[-1]}")
            rule = [f'before wave 2 spawns escalates the site: {av} for each kind of capital you bring (dreadnought, carrier, force auxiliary).' in t, f'it brings {av}, once per site.' in t]
            if rule != ([esc and kind, esc and not kind]): out.append(f"{s['n']}: the capital rule (combat, data and relic) {rule}")
            if has != ('a Decloaked Transmission Relay appears. Attack it and a Drifter Recon Battleship (Hyleus Tyrannos) comes (1,067 DPS, 1.2 M HP, neuts 100 GJ/s)' in t and 'it’s the Drifter Response Battleship (Arithmos Tyrannos): 1,600 DPS, 3.4 M HP, neuts 200 GJ/s.' in t) or has != ('then an optional Drifter' in t) or ('Drifter' in t) != has: out.append(f"{s['n']}: the Drifter's line, only on the 8 combat sites")
            if (dr and dr[0]) != ([[86498, 'Drifter Recon Battleship'], [37473, 'Drifter Response Battleship']] if has else None) or (has and dr[1].count('Scram') != 2) or (has and 'You:' in dr[1]) or (has and not ('Hyleus Tyrannos · no capital · 1,067 DPS' in dr[1] and 'Arithmos Tyrannos · site escalated by a capital · 1,600 DPS' in dr[1])): out.append(f"{s['n']}: the Drifter's block {dr}")
        if n != 15: out.append(f'{n} sites with an escalation, want 15')
    if 'old' in parts:
        c2, p2, _ = start(b, html, 1440, errs, data=OLD); open_sites(p2); pick(p2, 'c5', 'Core Garrison'); t = p2.evaluate("() => document.querySelector('.wh-cs-det').textContent"); p2.click('[data-wh-cs-view="trig"]'); p2.wait_for_timeout(50)
        if 'Drifter' in t or 'Drifter' in p2.evaluate("() => document.querySelector('.wh-cs-det').textContent") or 'Leave capitals home' not in t: out.append('an older data file: no Drifter, the rest as it was')
        c2.close()
    # 7. Your DPS
    if 'dps' in parts:
        pick(pg, 'c4', 'Integrated Terminus')
        f = pg.locator('[data-wh-cs-dps]'); f.click(); f.fill('1200'); pg.wait_for_timeout(80)
        st = json.loads(ev("() => localStorage.getItem('tvWhCsDps') || '{}'"))
        if st.get('c4') != 1200 or st.get('v') != 1: out.append(f'Your DPS 1200 should be kept as tvWhCsDps.c4: {st}')
        line = ev("() => document.querySelector('[data-wh-cs-res]').textContent")
        if 'about 6 min' not in line: out.append(f'1200 DPS on Integrated Terminus ({sum(wave_sum(w)[1] for w in SITE["Integrated Terminus"]["w"])} HP) should clear in about 6 min: {line!r}')
        if not ev("() => document.activeElement && document.activeElement.matches('[data-wh-cs-dps]')"): out.append('the field should keep the focus while typing')
        f.fill('12ab'); pg.wait_for_timeout(80)
        if json.loads(ev("() => localStorage.getItem('tvWhCsDps') || '{}'")).get('c4') != 1200 or ev("() => document.querySelector('[data-wh-cs-res]').textContent") != line: out.append('letters should change nothing')
    ctx.close()
    # 8. a failed load, then again
    if 'fail' in parts:
        ctx, pg, hits = start(b, html, 1440, errs, fail_first=True); ev = pg.evaluate
        open_sites(pg); pg.wait_for_timeout(200)
        t = ev("() => document.querySelector('[data-wh-cs-body]').textContent")
        if 'didn’t load' not in t or '(WH-07)' not in t: out.append(f'a failed load should say so with WH-07: {t!r}')
        ev("() => whPopClose()"); open_sites(pg); pg.wait_for_timeout(200)
        c1 = sum(1 for s in DATA['sites'] if s['c'] == 1)
        if hits['data'] != 2 or ev("() => document.querySelectorAll('.wh-cs-li').length") != c1: out.append(f'opening again should ask again and load ({hits["data"]} asks)')
        ctx.close()
    # 9. the wiki link
    if 'link' in parts:
        ctx, pg, hits = start(b, html, 1440, errs); ev = pg.evaluate
        open_sites(pg); pick(pg, 'c3', 'Solar Cell')
        a = pg.locator('.wh-cs-det a[href]')
        if a.count() != 1 or a.get_attribute('href') != 'https://wiki.eveuniversity.org/Solar_Cell': out.append(f'the source line should link the site\'s wiki page: {a.count()} links')
        else:
            col = ev("() => { const a = document.querySelector('.wh-cs-det a[href]'), t = document.createElement('i'); t.style.color = 'var(--cyan)'; a.after(t); const r = [getComputedStyle(a).color, getComputedStyle(t).color]; t.remove(); return r; }")
            if col[0] != col[1]: out.append(f'the wiki link should be the site\'s cyan, as every link out: {col}')
            a.click(); pg.wait_for_timeout(120)
            if not ev("() => !!document.getElementById('leaveBox')"): out.append('the wiki link should ask before leaving (leaveAsk)')
        ctx.close()
    # 10. a phone
    if 'phone' in parts:
        ctx, pg, hits = start(b, html, 390, errs, 844); ev = pg.evaluate
        ev(SEED_C4); pg.wait_for_timeout(150); open_sites(pg)
        vis = lambda s: ev(f"() => !!(document.querySelector('{s}') || {{}}).offsetParent")
        if not vis('.wh-cs-list'): out.append('a phone: the list first')
        pg.click('[data-wh-cs-site="Frontier Barracks"]'); pg.wait_for_timeout(80)
        if vis('.wh-cs-list') or not vis('[data-wh-cs-back]') or 'All C4 sites' not in ev("() => document.querySelector('[data-wh-cs-back]').textContent"): out.append('a phone: a site hides the list and shows "‹ All C4 sites"')
        small = ev("() => [...document.querySelectorAll('.wh-pop[data-pop=\"sites\"] button')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 43.5 && !b.matches('.x-close, .info-btn, .info-btn *')).map(b => b.textContent.trim().slice(0, 16))")
        if small: out.append(f'a phone: targets under 44 px: {small[:4]}')
        sw = ev("() => [document.documentElement.scrollWidth, innerWidth, ...(q => [q.scrollWidth, q.clientWidth])(document.querySelector('.wh-pop[data-pop=\"sites\"]'))]")
        if sw[0] > sw[1] or sw[2] > sw[3] + 1: out.append(f'sideways scroll at 390 px: {sw}')
        pg.click('[data-wh-cs-back]'); pg.wait_for_timeout(80)
        if not vis('.wh-cs-list'): out.append('a phone: back shows the list again')
        ctx.close()
    return out, errs

MUTANTS = [
    ('no trigger-last rule', "    return a[3] - b[3] || g(A) - g(B)", "    return g(A) - g(B)", ('order',)),
    ('a "0-2" counted as 0', "  for(const [, n, i] of w){ const s = whCsShip(i); dps += n * s.dps;", "  for(const [n, , i] of w){ const s = whCsShip(i); dps += n * s.dps;", ('figures',)),
    ('reps without the remote repairers', "const need = (s.rep + rrAll - s.rr) / s.arm;", "const need = s.rep / s.arm;", ('reps',)),
    ('open on C1 always', "whCs.cls = f || whCs.cls || 'c1';", "whCs.cls = 'c1';", ('open',)),
    ('the file asked for on every opening', "  if(!whCs.data && !whCs.busy) whCsLoad();", "  whCsLoad();", ('open',)),
    ('one escalation rule for every site', "'Leave capitals home unless you want more. ' + (s.k === 'a' ?", "'Leave capitals home unless you want more. ' + (true ?", ('esc',)),
    ('the Drifter\'s block left out', "  out.push(whCsDrBlockHtml(s, R));\n", "", ('esc',)),
    ('the two Drifters\' names swapped', "{86498: 'Hyleus Tyrannos', 37473: 'Arithmos Tyrannos'}", "{37473: 'Hyleus Tyrannos', 86498: 'Arithmos Tyrannos'}", ('esc',)),
    ('no names in the Triggers rows', "escapeHtml([NPC_PILOT[x.id], k ?", "escapeHtml(['', k ?", ('esc',)),
    ('an older data file breaks the guide', "function whCsDrBlockHtml(s, R){   // two alternatives, not a wave: no order, no sum\n  return s.dr ?", "function whCsDrBlockHtml(s, R){   // two alternatives, not a wave: no order, no sum\n  return true ?", ('old',)),
    ('Your DPS not kept', "whPut(WH_CS_KEY, Object.assign({v: 1}, whCs.dps));", "0;", ('dps',)),
    ('the load error without its code', "'The site list didn’t load. Close this and open it again to retry.', 'WH-07')", "'The site list didn’t load. Close this and open it again to retry.', '')", ('fail',)),
    ('the wiki link in the browser\'s own blue', '<a class="sh-lnk" href="${escapeHtml(u)}">EVE University wiki', '<a href="${escapeHtml(u)}">EVE University wiki', ('link',)),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        out, errs = cases(b, HTML)
        for o in out: check(False, o)
        check(not out, 'the Sites button and pop-up, 8 sites per class (and its gas sites), every wave against the data file, reps, kill order, the capital escalation and the optional Drifter, Your DPS, a failed load, the wiki link, a phone')
        check(not errs, f'no page errors {errs[:3]}')
        for name, old, new, parts in MUTANTS:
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
