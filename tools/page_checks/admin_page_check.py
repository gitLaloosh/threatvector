"""The map server's usage page, admin.html, and the site's side of it (build queue 096; Project doc roadmap/admin-dash-plan.md section 9 and
its section 0; mockups Claude outputs/admin_dash_mockup.html and admin_icon_mockup.html). The owner: "Counts only (Recommended)", "Separate
admin page (Recommended)", "A Refresh button (Recommended)", "From an open Threat Vector tab (Recommended)", "Admins-only icon in Maps
(Recommended)", "20 (Recommended)", "Yes, 500 (Recommended)"; at the build review, "yes" to "Characters on them" and to admin.html being the
one other page that may run script.

    python3 -I tools/page_checks/admin_page_check.py [index.html]   -> 'FAILURES: N' (must be 0)

admin.html is the one beside the index.html given. The map server is the real one (server/worker.mjs under node, shared_map_check.py's harness);
Cloudflare's analytics, CCP's login and ESI are stand-ins. Never a live call; made-up characters and numbers. Cases:
  A  end to end, both pages in one browser: the Maps header's icon first, for an admin only, 44 px on a phone; a press opens admin.html
     without an opener; the counts follow a map opened, opened again in another tab, and left; a dataset Cloudflare refuses shows n/a, the
     rest their numbers; 30 days asked;
  B  what it shows, from a made-up answer: the six meters in order with their numbers, pace and colours, the busiest limit, the cap; on a phone
     2 x 2 tiles and two table columns; buttons off while asking; a refused question keeps the days that were shown; no sideways scroll;
  C  each message: no tab, no character selected, no admin, a tab that fails (its own words), a tab still asking (waited for past 4 s, then
     "didn't finish"), the server down or refusing, usage not set up or refused; a ticket from a second tab beats the first one's "not an admin";
  D  the site's tab: says it's asking first; a ticket only when the server calls a character an admin; the icon follows;
  E  the caps' messages under the name field, from the real server, naming the saved character that is full;
  F  with its own security policy on, admin.html runs, asks nobody but the map server and its own icon, and stores nothing; its servers are the site's.
Mutants: each fails its case.
"""
import sys, os, re, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
_S = open(os.path.join(HERE, 'shared_map_check.py'), encoding='utf-8').read()
exec(compile(_S[:_S.index('\ndef cases(b):')], 'shared_map_check (its harness)', 'exec'))
import csp_hash

ADMIN_SRC = open(os.path.join(os.path.dirname(HTML), 'admin.html'), encoding='utf-8').read()
ADMIN = [ADMIN_SRC]
BASE = 'http://localhost:8000/'
LIM = {'wreq': 100000, 'dreq': 100000, 'written': 100000, 'read': 5000000, 'gbs': 13000, 'stored': 5e9}

def files(route):
    p = urllib.parse.urlparse(route.request.url).path
    if p == '/': return serve(route)
    if p == '/admin.html': return route.fulfill(status=200, content_type='text/html; charset=utf-8', body=ADMIN[0])
    if p == '/tab.html': return route.fulfill(status=200, content_type='text/html', body='<title>a stand-in tab</title>')
    route.fulfill(status=200 if p == '/favicon.svg' else 404, content_type='image/svg+xml', body='<svg xmlns="http://www.w3.org/2000/svg"/>')

def context(b, w=1440, errs=None, bypass=True):
    phone = w < 600
    ctx = b.new_context(bypass_csp=bypass, viewport={'width': w, 'height': 844 if phone else 1000}, has_touch=phone, is_mobile=phone)
    ctx.route(re.compile(r'^https://.*'), lambda r: r.fulfill(status=404, headers={'access-control-allow-origin': '*'}, body=''))
    ctx.route(re.compile(r'^http://localhost:8000/.*'), files)
    ctx.route(HOST_RX, on_http); ctx.route_web_socket(WSS_RX, on_ws)
    ctx.route(re.compile(r'^https://esi\.evetech\.net/.*'), esi)
    ctx.on('page', lambda p: p.on('pageerror', lambda e: errs.append(str(e))) if errs is not None else None)
    return ctx

def site(ctx, char=A):
    pg = ctx.new_page(); pg.goto(BASE); pg.wait_for_timeout(400)
    if char: as_char(pg, char)
    return pg

def txt(pg, sel): return pg.evaluate("(s) => { const e = document.querySelector(s); return e ? e.textContent : null; }", sel)
def shown(pg, sel): return pg.evaluate("(s) => { const e = document.querySelector(s); return !!e && getComputedStyle(e).display !== 'none' && !!e.getClientRects().length; }", sel)
def done(pg, ms=8000): return until(pg, "() => !document.getElementById('adGo').disabled", ms)
def tiles(pg): return pg.evaluate("Object.fromEntries([...document.querySelectorAll('#adNowS b')].map(b => [b.dataset.k, b.textContent]))")
def counts(pg):
    pg.click('#adGo'); done(pg); t = tiles(pg); return [t[k] for k in ('live', 'pilots', 'socks', 'maps')]
def meters(pg): return pg.evaluate("[...document.querySelectorAll('#adMeters .ad-m')].map(m => [m.querySelector('.k').textContent, m.querySelector('.v').textContent, m.className, m.querySelector('.s').textContent, !!m.querySelector('[role=meter]')])")
def days(pg): return pg.evaluate("[...document.querySelectorAll('#adDays tr')].map(r => [...r.cells].map(c => c.textContent))")
def flat(pg): return pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth')

def leave(pg):   # back on your own map. The harness can't pass on a close the page makes (LESSON #193), so the newest open socket is closed here too
    was = pg.evaluate("(() => { const m = shFront(), o = !!(m && m.ws); shSwitch(''); return o; })()"); pg.wait_for_timeout(200)
    sid = max((s for s, r in BR.ws.items() if not r['closed']), default=0); check(was and sid > 0, 'A: the page closes its socket')
    BR.ws[sid]['closed'] = True; BR.call({'c': 'close', 'sid': sid})

def end_to_end(b, w):   # A
    errs = []; ctx = context(b, w, errs); BR.call({'c': 'env', 'set': {'ADMINS': str(A), 'CF_API_TOKEN': 'madeUpToken', 'CF_ACCOUNT_ID': '0123456789abcdef0123456789abcdef'}})
    today = [time.strftime('%Y-%m-%d', time.gmtime(time.time() + k)) for k in (0, 86400)]   # and tomorrow, for a run over midnight UTC (LESSON #168)
    BR.call({'c': 'cf', 'by': {'workersInvocationsAdaptive': [{'dimensions': {'date': d}, 'sum': {'requests': 1234}} for d in today], 'durableObjectsPeriodicGroups': 400}})
    pg = site(ctx); wh(pg); open_pop(pg, 'maps')
    ic = '.wh-pop[data-pop="maps"] [data-sh="admin"]'
    check(bool(until(pg, "(s) => { const e = document.querySelector(s); return !!e && getComputedStyle(e).display !== 'none'; }", 4000, ic)), f'A {w}: the icon shows for an admin')
    order = pg.evaluate("[...document.querySelectorAll('.wh-pop[data-pop=\"maps\"] .wh-poph button')].map(x => x.dataset.sh || x.className)")
    check(order == ['admin', 'newform', 'joinform', 'x-close'], f'A {w}: first in the header {order}')
    bb = pg.locator(ic).bounding_box() or {}
    check(min(bb.get('height', 0), bb.get('width', 0)) >= (44 if w < 600 else 32) and pg.get_attribute(ic, 'aria-label') == 'Server usage', f'A {w}: its size and name {bb}')
    with ctx.expect_page(timeout=6000) as P: pg.click(ic)
    ad = P.value; ad.wait_for_load_state()
    check(ad.url == BASE + 'admin.html' and ad.evaluate('window.opener === null'), f'A {w}: opens admin.html with no way back to this tab ({ad.url})')
    done(ad)
    check(txt(ad, '#adEnv') == 'Test server' and shown(ad, '#adNowS'), f'A {w}: the test server, its counts shown')
    base = counts(ad); check(base[:3] == ['0', '0', '0'], f'A {w}: nobody on {base}')
    rs = ad.evaluate("[...document.querySelectorAll('#adMeters .ad-m')].map(m => [m.querySelector('.v').getBoundingClientRect().right, m.querySelector('.v').getBoundingClientRect().top - m.querySelector('.k').getBoundingClientRect().top].map(Math.round).join())")
    check(len(rs) == 6 and len(set(rs)) == 1, f'A {w}: every number, n/a too, in one column and level with its name {rs}')
    M = {m[0]: m for m in meters(ad)}
    check(M['Worker requests'][3].startswith('1,234 of 100,000') and M['Rows written'][1] == 'n/a' and 'usage-400' in M['Rows written'][3] and not M['Rows written'][4], f'A {w}: one dataset refused, the rest shown')
    check(days(ad)[0][1] == '1,234' and days(ad)[0][3] == 'n/a', f'A {w}: and in the day table {days(ad)[0]}')
    open_pop(pg, 'maps')
    if not pg.evaluate("!!document.querySelector('[data-sh-name]')"): pg.click('[data-sh="newform"]')
    pg.fill('[data-sh-name]', f'Mk Chain {w}'); pg.click('[data-sh="new"]'); until(pg, '() => !!sh.front', 6000); live(pg)
    n = str(int(base[3]) + 1)
    check(counts(ad) == ['1', '1', '1', n], f'A {w}: a map open {tiles(ad)}')
    p2 = site(ctx); wh(p2); p2.evaluate("([id, nm]) => shOpen(id, nm)", [pg.evaluate('sh.front'), 'Mk Chain']); live(p2)
    check(counts(ad) == ['1', '1', '2', n], f'A {w}: the same character in a second tab: one more connection {tiles(ad)}')
    leave(p2)
    check(counts(ad) == ['1', '1', '1', n], f'A {w}: the second tab back on its own map {tiles(ad)}')
    leave(pg)
    check(counts(ad) == ['0', '0', '0', n], f'A {w}: nobody left {tiles(ad)}')
    ad.click('[data-days="30"]'); done(ad)
    check(len(days(ad)) == 30 and ad.get_attribute('[data-days="30"]', 'aria-pressed') == 'true', f'A {w}: 30 days')
    check(not errs, f'A {w}: no page errors {errs[:2]}')
    ctx.close(); BR.call({'c': 'cf', 'by': {}})

def made_up(n, scale, **o):
    out = []
    for i in range(n):
        w = 0.6 if i == 0 else 1 + (i % 3) / 4
        out.append({'date': time.strftime('%Y-%m-%d', time.gmtime(1797033600 - i * 86400)), 'wreq': round(1800 * w * scale), 'dreq': min(97000, round(5200 * w * scale)), 'written': round(2400 * w * scale),
                    'read': round(41000 * w * scale), 'gbs': round(310 * w * scale, 1), 'stored': 3.1e6})
    return {'now': {'live': 3, 'pilots': 7, 'socks': 1234, 'maps': 12, 'mapsMax': 500}, 'usage': {'days': out, 'limits': LIM, 'day': out[0]['date'], 'msLeft': 9.5 * 3600e3, 'miss': {}}, **o}

TAB = """() => { window.say = [{t: 'wait'}, {t: 'tk', ticket: 'madeUp.ticket'}]; window.at = [0, 60]; const c = new BroadcastChannel('tv-admin');
  c.onmessage = (e) => { if(e.data.t === 'need') say.forEach((m, i) => setTimeout(() => c.postMessage({k: 'one', ...m}), at[i] || 0)); }; }"""
def lone(b, w=1440, errs=None, tab=True, bypass=True, answer=None, first=True):
    """admin.html with a stand-in tab (its words: say / at) and a made-up server answer: {'status', 'body'} or None for no answer."""
    ctx = context(b, w, errs, bypass); asked = []; A_ = {'status': 200, 'body': made_up(7, 1), 'wait': 0, **(answer or {})}
    def srv(r):
        asked.append(json.loads(r.request.post_data or '{}'))
        if A_['status'] is None: return r.abort()
        bd = A_['body'](asked[-1]) if callable(A_['body']) else A_['body']
        r.fulfill(status=A_['status'], headers={'access-control-allow-origin': 'http://localhost:8000', 'content-type': 'application/json'}, body=json.dumps(bd))
    ctx.unroute(HOST_RX); ctx.route(HOST_RX, srv)
    t = ctx.new_page(); t.goto(BASE + 'tab.html')
    if tab: t.evaluate(TAB)
    ad = ctx.new_page()
    if first: ad.goto(BASE + 'admin.html')
    return ctx, t, ad, asked, A_

def looks(b, w):   # B
    errs = []; ctx, t, ad, asked, ans = lone(b, w, errs, answer={'body': lambda q: made_up(q['days'], 1)}); done(ad)
    m = meters(ad)
    check([x[0] for x in m] == ['Worker requests', 'Object requests', 'Rows written', 'Rows read', 'Object time (GB-s)', 'Storage (total)'] and all(x[4] for x in m), f'B {w}: six meters in order')
    check(m[1][1] == '3%' and m[1][2] == 'ad-m' and m[1][3] == '3,120 of 100,000 · on pace for about 5% by 00:00 UTC', f'B {w}: a calm day {m[1]}')
    check(m[5][3] == '3.1 MB of 5.00 GB' and m[5][1] == '<1%', f'B {w}: storage is a total, no pace {m[5]}')
    check('starts over in 9 h 30 min' in txt(ad, '#adLeft'), f'B {w}: when it starts over')
    d = days(ad); check(len(d) == 7 and d[0][0].endswith('(today)') and d[0][4] == '3% object requests', f'B {w}: seven days, the busiest limit named {d[0]}')
    check(tiles(ad) == {'live': '3', 'pilots': '7', 'socks': '1,234', 'maps': '12'} and txt(ad, '#adMapsL') == 'Maps in all, of 500', f'B {w}: the tiles {tiles(ad)}')
    check('Characters on them' in txt(ad, '#adNowS') and 'Pilots' not in txt(ad, 'main'), f'B {w}: "Characters on them"')
    cols = ad.evaluate("getComputedStyle(document.querySelector('.ad-tiles')).gridTemplateColumns.split(' ').length")
    check(cols == (2 if w < 600 else 4) and shown(ad, '.ad-days th.wide') == (w >= 600), f'B {w}: {cols} tile columns, the table\'s width')
    hs = ad.evaluate("[...document.querySelectorAll('button')].map(x => x.getBoundingClientRect().height)")
    check(min(hs) >= (44 if w < 600 else 20) and flat(ad), f'B {w}: button heights {hs}, no sideways scroll')
    check(not shown(ad, '#adMsg') and txt(ad, '#adAt').startswith('As of '), f'B {w}: no message when all is well')
    # while asking: everything that asks is off, what's shown stays; a question that fails leaves the days that are shown pressed
    t.evaluate("at = [0, 500]"); ad.click('[data-days="30"]')
    check(ad.evaluate("[...document.querySelectorAll('button')].every(x => x.disabled)") and shown(ad, '#adToday') and not shown(ad, '#adMsg'), f'B {w}: off while asking, the numbers kept')
    done(ad); check(len(days(ad)) == 30 and asked[-1]['days'] == 30 and flat(ad), f'B {w}: thirty days')
    ad.click('#adGo'); done(ad); check(asked[-1]['days'] == 30, f'B {w}: Refresh keeps 30')
    ans['status'] = None; ad.click('[data-days="7"]'); done(ad)
    check(ad.get_attribute('[data-days="30"]', 'aria-pressed') == 'true' and len(days(ad)) == 30 and 'can’t be reached' in txt(ad, '#adMsg'), f'B {w}: a failed question keeps the 30 days shown')
    # a busy evening: amber from half or on pace to pass, red from 90%
    ans.update(status=200, body=made_up(7, 18)); t.evaluate("at = [0, 0]"); ad.click('#adGo'); done(ad); m = meters(ad)
    check([x[2] for x in m] == ['ad-m', 'ad-m warn', 'ad-m', 'ad-m', 'ad-m', 'ad-m'] and ad.evaluate("!!document.querySelector('#adDays td.over')"), f'B {w}: amber and red {[x[2] for x in m]}')
    p = made_up(7, 1); p['usage']['days'][0]['written'] = 63000; p['usage']['days'][0]['wreq'] = 45000; p['usage']['days'][0]['read'] = 4600000; p['usage']['msLeft'] = 18 * 3600e3
    ans['body'] = p; ad.click('#adGo'); done(ad); m = meters(ad)
    check(m[0][1] == '45%' and m[0][2] == 'ad-m warn' and m[3][2] == 'ad-m over' and 'on pace for about 180%' in m[0][3], f'B {w}: under half but on pace to pass: amber {m[0]}')
    check(not errs, f'B {w}: no page errors {errs[:2]}'); ctx.close()

def messages(b):   # C
    errs = []; ctx, t, ad, asked, ans = lone(b, 1440, errs, first=False)
    W = {'k': 'two'}
    for what, say, at, want in (
            ('no character selected', [{'t': 'login'}], [0], 'No EVE character is selected in your Threat Vector tab. Log in, or pick a character, on its profile’s Characters tab'),
            ('no admin', [{'t': 'wait'}, {'t': 'noadmin'}], [0, 50], 'None of the characters logged in on your Threat Vector tab is an admin on this server.'),
            ('a tab that fails', [{'t': 'wait'}, {'t': 'fail', 'why': 'Made-up <b>words</b> (WH-02).'}], [0, 50], 'couldn’t get in: Made-up <b>words</b> (WH-02).'),
            ('one logged out, one no admin', [{'t': 'login'}, {'t': 'wait', **W}, {'t': 'noadmin', **W}], [0, 0, 300], 'None of the characters')):
        t.evaluate("([s, a]) => { say = s; at = a; }", [say, at]); t0 = time.time(); ad.goto(BASE + 'admin.html')
        first = txt(ad, '#adMsg'); done(ad); m = txt(ad, '#adMsg')
        check(want in m and 'err' in ad.get_attribute('#adMsg', 'class') and not shown(ad, '#adNowS') and not shown(ad, '#adToday') and time.time() - t0 < 3.5, f'C: {what}: {m!r} ({time.time() - t0:.1f} s)')
        check(first.startswith('Asking your Threat Vector tab') or first == m, f'C: {what}: says it\'s asking first')
    check(not asked, f'C: with no ticket the server isn\'t asked ({len(asked)})')
    t.evaluate("([s, a]) => { say = s; at = a; }", [[{'t': 'wait'}, {'t': 'noadmin'}, {'t': 'wait', **W}, {'t': 'tk', 'ticket': 'madeUp.second', **W}], [0, 20, 10, 700]]); ad.goto(BASE + 'admin.html'); done(ad)
    check(shown(ad, '#adNowS') and asked[-1]['ticket'] == 'madeUp.second', 'C: a second tab\'s ticket beats the first one\'s "not an admin"')
    t.evaluate("at = [0, 20, 10, 5200]"); ad.goto(BASE + 'admin.html'); ad.wait_for_timeout(4600)
    check(ad.evaluate("document.getElementById('adGo').disabled"), 'C: a tab that said it\'s asking is waited for past 4 s'); done(ad)
    check(shown(ad, '#adNowS'), 'C: and its ticket still counts')
    real = ADMIN[0]; ADMIN[0] = real.replace('AD_ASK_MS = 30000', 'AD_ASK_MS = 1500'); t.evaluate("([s, a]) => { say = s; at = a; }", [[{'t': 'wait'}], [0]]); ad.goto(BASE + 'admin.html'); done(ad)
    check('didn’t finish asking' in txt(ad, '#adMsg'), f'C: a tab that never finishes {txt(ad, "#adMsg")!r}'); ADMIN[0] = real
    t.evaluate("([s, a]) => { say = s; at = a; }", [[{'t': 'wait'}, {'t': 'tk', 'ticket': 'madeUp.ticket'}], [0, 0]])
    for what, st, body, want, keep in (
            ('the server down', None, None, 'The map server can’t be reached.', False), ('the server refusing', 500, {'err': 'directory'}, 'The map server didn’t answer (500 directory).', False),
            ('no longer an admin', 403, {'err': 'not-an-admin'}, 'None of the characters', False),
            ('usage not set up', 200, {**made_up(7, 1), 'usage': {'err': 'no-token'}}, 'needs the CF_API_TOKEN and CF_ACCOUNT_ID secrets', True),
            ('usage refused', 200, {**made_up(7, 1), 'usage': {'err': 'usage-refused'}}, 'Cloudflare refused to give the usage (usage-refused): check the CF_API_TOKEN', True),
            ('usage not given', 200, {**made_up(7, 1), 'usage': {'err': 'usage-unreachable'}}, 'didn’t give the usage this time (usage-unreachable)', True),
            ('no counts', 200, {**made_up(7, 1), 'now': None}, 'couldn’t count who’s on', False)):
        ans.update(status=st, body=body); ad.goto(BASE + 'admin.html'); done(ad); m = txt(ad, '#adMsg')
        check(want in m and shown(ad, '#adMsg') and shown(ad, '#adNowS') == keep and shown(ad, '#adToday') == (what == 'no counts'), f'C: {what}: {m!r}')
    t.close(); t0 = time.time(); ad.goto(BASE + 'admin.html'); done(ad)
    check('No Threat Vector tab answered' in txt(ad, '#adMsg') and 3.5 < time.time() - t0 < 6.5, f'C: no tab, after 4 s ({time.time() - t0:.1f} s)')
    check(not errs, f'C: no page errors {errs[:2]}'); ctx.close()

ASK = """(ms) => new Promise((done) => { const c = new BroadcastChannel('tv-admin'), got = []; c.onmessage = (e) => { got.push(e.data); if(e.data.t !== 'wait' && e.data.t !== 'need') end(); };
  const end = () => { c.close(); done(got); }; c.postMessage({t: 'need'}); setTimeout(end, ms); })"""
def tab_answers(b):   # D
    errs = []; ctx = context(b, 1440, errs); BR.call({'c': 'env', 'set': {'ADMINS': str(A)}})
    pg = site(ctx, A); t = ctx.new_page(); t.goto(BASE + 'tab.html')
    ask = lambda: (lambda g: ([x['t'] for x in g], g[-1] if g else {}))(t.evaluate(ASK, 4000))
    ts, last = ask(); check(ts == ['wait', 'tk'] and last['ticket'].count('.') == 1, f'D: an admin\'s tab: asking, then its ticket {ts}')
    wh(pg); open_pop(pg, 'maps'); pg.wait_for_timeout(300)
    ic = '.wh-pop[data-pop="maps"] [data-sh="admin"]'
    check(shown(pg, ic), 'D: the icon shows')
    as_char(pg, B); ts, last = ask()
    check(ts == ['wait', 'noadmin'] and 'ticket' not in last, f'D: another character: no ticket {last}')
    check(not shown(pg, ic), 'D: and the icon goes')
    BR.refuse = True; pg.evaluate('sh.auth = null'); ts, last = ask(); BR.refuse = False
    check(ts == ['wait', 'fail'] and 'WH-04' in last.get('why', ''), f'D: the server down: its own words {last}')
    pg.evaluate('sso.who = null'); ts, last = ask(); check(ts == ['login'], f'D: no character selected {ts}')
    check(not errs, f'D: no page errors {errs[:2]}'); ctx.close()

def caps(b):   # E
    errs = []; ctx = context(b, 1440, errs); pg = site(ctx, A); wh(pg)
    def make(env, name):
        BR.call({'c': 'env', 'set': env}); pg.evaluate("shSwitch('')"); open_pop(pg, 'maps')
        if not pg.evaluate("!!document.querySelector('[data-sh-name]')"): pg.click('[data-sh="newform"]')
        pg.fill('[data-sh-name]', name); pg.click('[data-sh="new"]'); pg.wait_for_timeout(500)
        return pg.evaluate("(() => { const e = document.querySelector('.wh-pop[data-pop=\"maps\"] .sh-err'); return [e ? e.textContent : '', sh.front]; })()")
    n, front_ = make({}, 'Mk One'); check(not n and front_, f'E: under the caps a map is made {n!r}')
    n, front_ = make({'MAPS_PER_CHAR': '1'}, 'Mk Two')
    check(n == 'You’re an Admin of 1 shared maps, the most one character can have. Delete one to make another. (WH-04)' and not front_, f'E: the character\'s cap {n!r}')
    pg.evaluate("(id) => { ch.idx = [{id, name: 'Mk Pilot ' + id, st: 'ok', scp: []}]; }", A)
    n, _ = make({'MAPS_PER_CHAR': '1'}, 'Mk Two'); check(n.startswith(f'Mk Pilot {A} is an Admin of 1 shared maps'), f'E: naming the saved character that is full {n!r}')
    n, _ = make({'MAPS_PER_CHAR': None, 'MAPS_MAX': '1'}, 'Mk Two'); check(n == 'The map server is full (1 maps). Ask the owner, or delete a map you don’t use. (WH-04)', f'E: the server\'s cap {n!r}')
    BR.call({'c': 'env', 'set': {'MAPS_MAX': None}}); check(not errs, f'E: no page errors {errs[:2]}'); ctx.close()

def policy(b):   # F
    ctx, t, ad, asked, ans = lone(b, 1440, [], bypass=False, first=False); bad, reqs = [], []
    ad.on('console', lambda m: bad.append(m.text) if m.type in ('error', 'warning') else None); ad.on('request', lambda r: reqs.append(r.url))
    ad.goto(BASE + 'admin.html'); done(ad)
    check(shown(ad, '#adNowS') and shown(ad, '#adToday') and not bad, f'F: it runs with its own policy on {bad[:2]}')
    check(set(reqs) == {BASE + 'admin.html', BASE + 'favicon.svg', 'https://threatvector-maps-test.threatvector.workers.dev/admin'}, f'F: what it asked for {sorted(set(reqs))}')
    check(ad.evaluate("(async () => localStorage.length + sessionStorage.length + (await indexedDB.databases()).length)()") == 0, 'F: nothing stored')
    blocked = ad.evaluate("fetch('https://example.com/').then(() => 'reached', () => 'refused')"); check(blocked == 'refused' and any('example.com' in x for x in bad), f'F: another address is refused by the policy ({blocked})')
    sh_, ad_ = (re.search(rx, s).group(1) for rx, s in ((r'const SH_HOSTS = (\{.*?\});', PAGE_SRC), (r'const AD_HOSTS = (\{.*?\});', ADMIN_SRC)))
    P = lambda s: dict(re.findall(r"'?(https?://[^']+?)'?: \[?'(https://[^']+)'", s)); check(P(sh_) == P(ad_) and len(P(ad_)) == 2, f'F: the same servers as the site {P(ad_)}')
    ctx.close()

# (name, file, old, new, its case)
MUTANTS = [
    ('a ticket for anyone', 'i', "a.admin ? {t: 'tk', k, ticket: a.ticket} : {t: 'noadmin', k}", "{t: 'tk', k, ticket: a.ticket}", tab_answers),
    ('the tab says nothing first', 'i', "    bc.postMessage({t: 'wait', k});\n", '', tab_answers),
    ('a failing tab says nobody is logged in', 'i', "sso.who ? {t: 'fail', k, why: withCode(err.message, errorCodeOf(err))} : {t: 'login', k}", "{t: 'login', k}", tab_answers),
    ('the icon for everyone', 'i', ".hidden = !(sh.auth && sh.auth.admin);", ".hidden = false;", tab_answers),
    ('hidden does not hide the icon', 'i', "button.sh-ico[hidden]{display:none;}", "", tab_answers),
    ('the cap as a bare status', 'i', "if(r.status === 403 && (r.body.err === 'map-cap' || r.body.err === 'server-full'))", "if(false)", caps),
    ('the full character not named', 'i', "${c ? c.name + ' is' : 'You’re'}", "You’re", caps),
    ('a tab still asking not waited for', 'a', "asking.size ? AD_ASK_MS : ", "", messages),
    ('the first answer ends it', 'a', "      arm();\n    };", "      if(d.t !== 'wait') why(); else arm();\n    };", messages),
    ('a refused dataset shown as 0', 'a', "  if(miss){ row.className", "  if(false){ row.className", lambda b: end_to_end(b, 1440)),
    ('n/a out of its column', 'a', "adSpan('b', ''), adSpan('v', 'n/a')", "adSpan('', ''), adSpan('v', 'n/a')", lambda b: end_to_end(b, 390)),
    ('the days not kept after a failure', 'a', "adSeg(ad.days); }\n}", "adSeg(days); }\n}", lambda b: looks(b, 1440)),
    ('the switch on while asking', 'a', "x.disabled = ad.busy;", "", lambda b: looks(b, 1440)),
    ('on pace to pass not amber', 'a', "Math.max(f, pace >= 1 ? AD_WARN : 0)", "f", lambda b: looks(b, 1440)),
    ('a phone keeps every column', 'a', ".ad-days .wide{display:none;}", "", lambda b: looks(b, 390)),
    ('a stale script hash', 'raw', "'use strict';\n", "'use strict'; \n", policy),
    ('something stored', 'a', "\nadInit();\n", "\nlocalStorage.setItem('x', '1'); adInit();\n", policy),
]

def main():
    global BR, fails
    with sync_playwright() as p:
        b = p.chromium.launch(); BR = Bridge()
        try:
            for w in (1440, 390): end_to_end(b, w); looks(b, w)
            messages(b); tab_answers(b)
        finally: BR.stop()
        for f in (caps, policy):
            BR = Bridge()
            try: f(b)
            finally: BR.stop()
        real = fails
        for name, where, old, new, case in ([] if '--no-mutants' in sys.argv else MUTANTS):
            src = PAGE_SRC if where == 'i' else ADMIN_SRC
            if src.count(old) != 1: print(f'FAIL mutant "{name}": its text is not in the page once'); real += 1; continue
            m = src.replace(old, new)
            if where == 'i': PAGE[0] = m
            else: ADMIN[0] = m if where == 'raw' else csp_hash.write(m, csp_hash.EXPECTED_ADMIN)[0]
            fails = 0; BR = Bridge(); died = ''; out = sys.stdout; sys.stdout = open(os.devnull, 'w')
            try: case(b)
            except Exception as e: died = str(e).split('\n')[0][:120]
            finally:
                sys.stdout.close(); sys.stdout = out; BR.stop(); PAGE[0], ADMIN[0] = PAGE_SRC, ADMIN_SRC
            print(('ok   ' if fails else 'FAIL ') + f'mutant "{name}" fails the check' + (f' (the check itself died: {died})' if died and not fails else ''), flush=True)   # LESSON #199: a check that only dies hasn't caught it
            if not fails: real += 1
        fails = real
        b.close()
    print(f'FAILURES: {fails}')
    sys.exit(1 if fails else 0)

if __name__ == '__main__':
    main()
