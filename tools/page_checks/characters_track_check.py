"""Several characters, delivery 3 (build queue 105; Project doc roadmap/characters-d3-plan.md): one reader of EVE for every saved character.

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/characters_track_check.py [index.html]   -> 'FAILURES: N' (must be 0)

Never a live login and never live ESI (CLAUDE.md): sso_game_check.py's stand-ins (CCP's login with keys made per run, intel_check.py's
made-up Chatlogs folder, quiet R2Z2), plus a stand-in ESI for /characters/<id>/online/, /location/ and /ship/ that keeps each made-up
character's state, sends ETags and answers If-None-Match with 304, and answers 401, 403, 420, 429 or 503 as a case sets; each page has its
own route, so a request says which tab made it. Made-up characters ("Mk ...") and tokens only. Each case runs on the page and on mutants that
must fail it:
  1. one reader: two tabs in view, three saved characters: only one tab asks; the other shows the same rows (mutant: no lock);
  2. what's asked: the switch off: an untracked character's online not asked; a tracked one's online, location and ship; logged off: no
     location; the switch on: the others' online too (mutant: location while logged off);
  3. F3: the only tab in the background, Intel off: only the tracked character is asked (mutant: everything asked);
  4. 304: If-None-Match sent with the last ETag; a 304 draws nothing and moves the reading's time (mutant: no header);
  5. each request carries its own character's token; another's 401: renewed once, then "EVE ended this login", nothing revoked (mutants: the
     selected one's token for all; a revoke);
  6. a 429 stops only that character for its Retry-After; a 420 pauses every character (mutant: a 429 pauses all);
  7. EVE's downtime with ESI down: nothing asked, rows "Status unknown (EVE downtime)", here without on; back: restarts spread over 0-30 s
     (mutant: requests during it);
  8. F5 (G1, G2): readings on time J -> J: a connection on your own map; a late one: the system alone; docked: none; whSeen the same for the
     selected one, a Local log line as before (mutants: no gap rule in the reader; none in whSeen);
  9. F2: the newer of the Local log's line and EVE's reading gives a tracked character's place (mutant: EVE always wins);
 10. F4/F6: the ship on your own map's pilot rows; the shared map's here has the ship's type id (107, G8) and on:true for a tracked other
     character shared there (mutants: the ship not sent; on only for the selected one);
 11. take-over: the reader tab closes, another takes over; a quiet one (frozen) is taken over after 3 minutes (mutant: no take-over);
 12. layout: the rows at 1440 and 390 px, no sideways scroll; no page errors anywhere.
"""
import sys, os, re, json, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
G = open(os.path.join(HERE, 'sso_game_check.py'), encoding='utf-8').read()
exec(compile(G[:G.index('from playwright.sync_api import sync_playwright\nwith')], 'sso_game_check', 'exec'))   # its stand-ins and helpers

A, B, C = MAIN, 95100001, 95100002   # A the selected one (MAIN has a Local log in the made-up folder); B and C saved, made up
NAMES = {A: 'Your Main', B: 'Mk Bravo', C: 'Mk Charlie'}
K1 = 30000142
E, REQ = {}, []
def ereset():
    E.clear(); REQ.clear()
    for i in (A, B, C): E[i] = {'on': True, 'sys': K1, 'docked': False, 'ship': 11178, 'mode': {}}
ereset()
EXPIRES = {'online': 60, 'location': 5, 'ship': 5}
# 107: what goes to a shared map now needs the map, these characters on its share list and shown by the server (a made-up map, no socket)
HERE_OUT = "(ids) => { const m = {id: 'f'.repeat(64), you: ids}; sh.share = Object.assign(sh.share || {}, {[m.id]: {ids, off: false}}); return shHereOut(m); }"
def esi_char(tag):
    def h(route):
        u = route.request.url
        m = re.search(r'/characters/(\d+)/(online|location|ship)/', u)
        if not m: return route.fallback()
        cid, kind = int(m.group(1)), m.group(2)
        hd_in = {k.lower(): v for k, v in route.request.headers.items()}
        REQ.append({'tag': tag, 'id': cid, 'kind': kind, 'auth': hd_in.get('authorization', ''), 'inm': hd_in.get('if-none-match', ''), 't': time.time()})
        st = E.get(cid, {'mode': {}})
        hd = {'access-control-allow-origin': '*', 'access-control-expose-headers': 'etag, expires, x-ratelimit-group, x-ratelimit-limit, x-ratelimit-remaining, retry-after',
              'x-ratelimit-group': 'char-location', 'x-ratelimit-limit': '1200/15m', 'x-ratelimit-remaining': '1100',
              'expires': time.strftime('%a, %d %b %Y %H:%M:%S GMT', time.gmtime(time.time() + EXPIRES[kind]))}
        md = st['mode'].get(kind, '')
        if md in ('401', '403', '503'): return route.fulfill(status=int(md), content_type='application/json', headers=hd, body='{"error":"made-up"}')
        if md in ('420', '429'): hd['retry-after'] = '20'; return route.fulfill(status=int(md), content_type='application/json', headers=hd, body='{"error":"made-up"}')
        if kind == 'online': body = {'online': st['on'], 'logins': 3}
        elif kind == 'location': body = dict({'solar_system_id': st['sys']}, **({'structure_id': 1035000000001} if st['docked'] else {}))
        else: body = {'ship_item_id': 1000000000001, 'ship_name': 'made-up', 'ship_type_id': st['ship']}
        raw = json.dumps(body, sort_keys=True); et = '"' + hashlib.md5(raw.encode()).hexdigest() + '"'; hd['etag'] = et
        if hd_in.get('if-none-match') == et: return route.fulfill(status=304, headers=hd, body='')
        return route.fulfill(status=200, content_type='application/json', headers=hd, body=raw)
    return h

ALLSCP = "[SSO_ON, SSO_LOC, SSO_SHIP]"
SEED = """async ([ids, names, sel, show, track]) => {
  const scp = %s, now = Date.now();
  for(const id of ids){ await chPut(id, {rt: 'madeUpRefresh' + id, at: 'madeUpTok' + id, exp: now + 1200e3}); chSet(id, {name: names[id], st: 'ok', scp}); }
  sso.who = {id: sel, name: names[sel]}; sso.access = 'madeUpTok' + sel; sso.exp = now + 1200e3; sso.scp = scp.slice(); sso.lost = false;
  side.rec.pilot = {id: sel, name: names[sel]};
  getType = async (id) => ({type_id: id, name: 'Mk Hull ' + id});   // no item lookups in this check
  ssoOnSave(show); sh.track = new Set(track); shTrackSave(); renderSidePanel(); chTrkPump(); }""" % ALLSCP
DUE = """(ids) => { for(const [id, s] of chTrk.per) if(!ids || ids.includes(id)){ s.next = {on: 0, loc: 0, ship: 0}; s.wait = 0; } chTrkWake(); }"""
HIDE = "(h) => { Object.defineProperty(document, 'hidden', {value: h, configurable: true}); Object.defineProperty(document, 'visibilityState', {value: h ? 'hidden' : 'visible', configurable: true}); document.dispatchEvent(new Event('visibilitychange')); }"
JS_J = "() => [...whTable().at.keys()].map(Number).filter(id => whIsJ(id)).slice(0, 8)"
LINKS = "() => whState().st.links.map(l => [l.a, l.b].sort((x, y) => x - y).join('-'))"
ROWS = "() => [...document.querySelectorAll('#eveTab .sh-ch')].map(r => [r.querySelector('.ch-n').textContent.trim(), (r.querySelector('.pp-fs') || {}).textContent || ''])"

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    errs = []
    def ctx_new(html, w=1440):
        c = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 1000})
        c.on('page', lambda pg: pg.on('pageerror', lambda e: errs.append(str(e)) if html is PAGE else None))
        c.add_init_script(FS); c.add_init_script(EXTRA); route(c)
        c.route('https://api.eve-scout.com/**', lambda r: r.abort())
        c.route(re.compile(r'https://login\.eveonline\.com/.*'), sso)
        c.route(re.compile(r'^http://localhost:8000/.*'), lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html) if urllib.parse.urlsplit(r.request.url).path == '/' else r.fulfill(status=404, body=''))
        return c
    def open_page(c, tag):
        pg = c.new_page(); pg.route(re.compile(r'https://esi\.evetech\.net/.*'), esi_char(tag))
        pg.goto(DEV_ORIGIN + '/'); pg.wait_for_function("typeof it !== 'undefined' && it.loaded", timeout=10000); pg.wait_for_timeout(300)
        return pg
    def seed(pg, show=False, track=(C,), sel=A): pg.evaluate(SEED, [[A, B, C], {str(k): v for k, v in NAMES.items()}, sel, show, list(track)])
    def due(pg, ids=None): pg.evaluate(DUE, ids)
    def kinds(since, tag=None): return [(r['id'], r['kind']) for r in REQ[since:] if tag is None or r['tag'] == tag]

    def case1(html):   # one reader
        out = []; ereset(); reset(); c = ctx_new(html); P1 = open_page(c, 'P1'); P2 = open_page(c, 'P2')
        seed(P1, show=True); seed(P2, show=True); P1.wait_for_timeout(2500); due(P1); due(P2); P1.wait_for_timeout(1500)
        tags = sorted(set(r['tag'] for r in REQ))
        if len(tags) != 1: out.append(f'both tabs asked EVE ({tags})')
        if not REQ: out.append('nobody asked')
        r1, r2 = P1.evaluate("() => { openProfile('eve'); renderEveTab(); return 1; }"), P2.evaluate("() => { openProfile('eve'); renderEveTab(); return 1; }")
        P1.wait_for_timeout(300); w1, w2 = P1.evaluate(ROWS), P2.evaluate(ROWS)
        if w1 != w2 or not any(x[1].startswith('Online · ') for x in w1): out.append(f'the other tab shows other rows ({w1} vs {w2})')
        c.close(); return out
    def case2(html):   # what's asked
        out = []; ereset(); reset(); c = ctx_new(html); pg = open_page(c, 'P'); seed(pg, show=False); pg.wait_for_timeout(2000)
        k = kinds(0)
        if set(k) != {(C, 'online'), (C, 'location'), (C, 'ship')}: out.append(f'the switch off, C tracked: C online, location, ship only ({sorted(set(k))})')
        E[C]['on'] = False; n0 = len(REQ); due(pg, [C]); pg.wait_for_timeout(1200); n1 = len(REQ); due(pg, [C]); pg.wait_for_timeout(1200)
        if (C, 'location') in kinds(n1) or (C, 'location') in kinds(n0)[1:]: out.append(f'logged off: location still asked ({kinds(n0)})')
        n0 = len(REQ); pg.evaluate("() => { ssoOnSave(true); chTrkPump(); }"); pg.wait_for_timeout(1500)
        k = kinds(n0)
        if (B, 'online') not in k or (A, 'online') not in k or (B, 'location') in k: out.append(f'the switch on: the others\' online asked, never their location ({k})')
        c.close(); return out
    def case3(html):   # F3
        out = []; ereset(); reset(); c = ctx_new(html); pg = open_page(c, 'P'); seed(pg, show=True); pg.wait_for_timeout(2000)
        pg.evaluate(HIDE, True); pg.wait_for_timeout(300); n0 = len(REQ); due(pg); pg.wait_for_timeout(1500)
        ids = set(i for i, _ in kinds(n0))
        if ids != {C}: out.append(f'every tab in the background, Intel off: only the tracked character asked ({sorted(ids)})')
        c.close(); return out
    def case4(html):   # 304
        out = []; ereset(); reset(); c = ctx_new(html); pg = open_page(c, 'P'); seed(pg); pg.wait_for_timeout(2000)
        s0 = pg.evaluate("(c) => ch.live.get(c).seen", C)
        pg.evaluate("() => { window.__d = 0; const r = renderEveTab; renderEveTab = function(){ window.__d++; return r.apply(this, arguments); }; }")
        n0 = len(REQ); pg.evaluate(DUE, [C]); pg.wait_for_timeout(1200)
        locs = [r for r in REQ[n0:] if r['id'] == C and r['kind'] == 'location']
        if not locs or not locs[0]['inm']: out.append(f'no If-None-Match on the next read ({locs[:1]})')
        d, s1 = pg.evaluate("() => window.__d"), pg.evaluate("(c) => ch.live.get(c).seen", C)
        if d: out.append(f'a 304 drew something ({d} draws)')
        if not (s1 and s0 and s1 > s0): out.append(f'a 304 kept the old reading time ({s0}, {s1})')
        c.close(); return out
    def case5(html):   # tokens; another's 401
        out = []; ereset(); reset(); c = ctx_new(html); pg = open_page(c, 'P'); seed(pg, show=True, track=(B, C)); pg.wait_for_timeout(2000)
        bad = [(r['id'], r['auth']) for r in REQ if r['auth'] != f'Bearer madeUpTok{r["id"]}']
        if bad or not REQ: out.append(f'a request without its own character\'s token ({bad[:2]})')
        E[B]['mode']['location'] = '401'; LOG.clear(); due(pg, [B]); pg.wait_for_timeout(2500)
        st = pg.evaluate("(b) => (chOf(b) || {}).st", B)
        ren = [x for x in LOG if x[0] == '/v2/oauth/token' and x[2].get('grant_type') == 'refresh_token']
        if st != 'login' or not ren: out.append(f'another\'s 401: renewed once, then its login ended ({st}, {len(ren)} renewals)')
        if any(x[0] == '/v2/oauth/revoke' for x in LOG): out.append('a token revoked')
        pg.evaluate("() => { openProfile('eve'); renderEveTab(); }"); pg.wait_for_timeout(200)
        rows = dict(pg.evaluate(ROWS))
        if rows.get(NAMES[B]) != 'EVE ended this login': out.append(f'its row ({rows.get(NAMES[B])!r})')
        c.close(); return out
    def case6(html):   # 429 / 420
        out = []; ereset(); reset(); c = ctx_new(html); pg = open_page(c, 'P'); seed(pg, show=True, track=(B, C)); pg.wait_for_timeout(2000)
        E[C]['mode']['online'] = '429'; due(pg); pg.wait_for_timeout(800); n0 = len(REQ); due(pg, [B]); pg.evaluate("(c) => { const s = chTrk.per.get(c); s.next = {on: 0, loc: 0, ship: 0}; chTrkWake(); }", C); pg.wait_for_timeout(1200)
        k = kinds(n0)
        if any(i == C for i, _ in k) or not any(i == B for i, _ in k): out.append(f'a 429: only that character waits ({k})')
        w = pg.evaluate("(c) => chTrk.per.get(c).wait - Date.now()", C)
        if not 15000 <= w <= 20100: out.append(f'its Retry-After ({w / 1000:.1f} s)')
        E[C]['mode'] = {}; E[B]['mode']['online'] = '420'; pg.evaluate("(c) => { chTrk.per.get(c).wait = 0; }", C); due(pg, [B]); pg.wait_for_timeout(800)
        n0 = len(REQ); due(pg); pg.wait_for_timeout(1500)
        if kinds(n0): out.append(f'a 420: every character waits ({kinds(n0)})')
        c.close(); return out
    def case7(html):   # downtime
        out = []; ereset(); reset(); c = ctx_new(html); pg = open_page(c, 'P'); seed(pg, show=True); pg.wait_for_timeout(2000)
        pg.evaluate("() => { window.__dt = sysDowntime; sysDowntime = () => ({k: 'now', at: Date.now() - 600000}); esiDown.on = true; }")
        pg.wait_for_timeout(300); n0 = len(REQ); due(pg); pg.wait_for_timeout(2000)
        if kinds(n0): out.append(f'requests during the downtime ({kinds(n0)})')
        pg.evaluate("() => { openProfile('eve'); renderEveTab(); }"); pg.wait_for_timeout(200)
        rows = dict(pg.evaluate(ROWS))
        if not all(rows.get(NAMES[i], '').startswith('Status unknown (EVE downtime)') for i in (A, B, C)): out.append(f'rows during the downtime ({rows})')
        here = pg.evaluate(HERE_OUT, [A, B, C])
        if any('on' in x for x in here) or not here: out.append(f'here during the downtime ({here})')
        pg.evaluate("() => { esiDown.on = false; sysDowntime = window.__dt; chTrkWake(); }"); pg.wait_for_timeout(600)
        nx = pg.evaluate("() => { const now = Date.now(), v = []; for(const s of chTrk.per.values()) for(const k of ['on', 'loc', 'ship']) if(s.next[k]) v.push(s.next[k] - now); return v; }")
        if not nx or max(nx) > 31000 or max(nx) - min(nx) < 200: out.append(f'back: not spread over 0-30 s ({[round(x / 1000, 1) for x in nx]})')
        c.close(); return out
    def case8(html):   # F5
        out = []; ereset(); reset(); c = ctx_new(html); pg = open_page(c, 'P')
        J = pg.evaluate(JS_J); E[C]['sys'] = J[0]; seed(pg); pg.wait_for_timeout(2000)
        E[C]['sys'] = J[1]; due(pg, [C]); pg.wait_for_timeout(1000)
        L = pg.evaluate(LINKS); k01 = '-'.join(map(str, sorted((J[0], J[1]))))
        if k01 not in L: out.append(f'on time J -> J: no connection ({L})')
        E[C]['sys'] = J[2]; pg.evaluate("(c) => { ch.live.get(c).due = Date.now() - 30000; }", C); due(pg, [C]); pg.wait_for_timeout(1000)
        L = pg.evaluate(LINKS); k12 = '-'.join(map(str, sorted((J[1], J[2])))); has2 = pg.evaluate("(j) => !!whState().st.sys[j]", J[2])
        if k12 in L or not has2: out.append(f'a late reading: the system alone, no connection ({has2}, {L})')
        E[C]['sys'] = J[3]; E[C]['docked'] = True; due(pg, [C]); pg.wait_for_timeout(1000)
        L = pg.evaluate(LINKS)
        if '-'.join(map(str, sorted((J[2], J[3])))) in L: out.append(f'docked: connected ({L})')
        r = pg.evaluate("([a, j]) => { const t = Date.now(); whSeen(j[4], t, false, a); whSeen(j[5], t + 5000, false, a, t); whSeen(j[6], t + 6000, false, a, 0); return [whState().st.links.some(l => [l.a, l.b].includes(j[4]) && [l.a, l.b].includes(j[5])), whState().st.links.some(l => [l.a, l.b].includes(j[5]) && [l.a, l.b].includes(j[6]))]; }", [A, J])
        if r != [False, True]: out.append(f'whSeen: a late EVE reading isn\'t linked, an on-time one is ({r})')
        c.close(); return out
    def case_pure(html):   # 9, 10: what's drawn and sent from ch.live
        out = []; ereset(); reset(); c = ctx_new(html); pg = open_page(c, 'P'); seed(pg)
        r = pg.evaluate("""([c, k1]) => { const j = [...whTable().at.keys()].find(id => whIsJ(id)), t = shTrk(c), now = Date.now(); t.last = k1; t.t = now; t.name = 'Mk Charlie';
          ch.live.set(c, {id: c, on: true, onAt: now, sys: j, sysAt: now - 60000}); const a = shMyPilots().find(x => x.id === c).sys;
          ch.live.get(c).sysAt = now + 1000; const b = shMyPilots().find(x => x.id === c).sys; return [a === k1, b === j]; }""", [C, K1])
        if r != [True, True]: out.append(f'9, F2: the newer of the log and EVE ({r})')
        r = pg.evaluate("""(c) => { const now = Date.now(), L = ch.live.get(c); Object.assign(L, {on: true, onAt: now, ship: 11178, shipName: 'Mk Hull'});
          const me = shMyPilots().find(x => x.id === c), html = shPilRowsHtml([me]), out = (""" + HERE_OUT + """)([c]).find(x => x.id === c);
          return [me.ship, html.includes('Mk Hull'), out ? Object.keys(out).sort().join(',') : null, out ? out.on : null, out ? out.ship : null]; }""", C)
        if r[0] != 'Mk Hull' or not r[1]: out.append(f'10, F4: the ship on your own map\'s rows ({r})')
        if r[2] is None or r[4] != 11178 or r[3] is not True: out.append(f'10, F6, 107 (G8): here carries the ship\'s type id, and on for a tracked other character shared on the map ({r})')
        c.close(); return out
    def case11(html):   # take-over
        out = []; ereset(); reset(); c = ctx_new(html); P1 = open_page(c, 'P1'); seed(P1); P1.wait_for_timeout(1500); P2 = open_page(c, 'P2'); seed(P2); P2.wait_for_timeout(800)
        h1, h2 = P1.evaluate("() => !!chTrk.held"), P2.evaluate("() => !!chTrk.held")
        if not h1 or h2: out.append(f'the first tab reads, the second waits ({h1}, {h2})')
        P1.close(); P2.wait_for_timeout(1500)
        if not P2.evaluate("() => !!chTrk.held"): out.append('the reader tab closed: the other took nothing over')
        P2.evaluate("() => { chTrkPost = () => {}; }")   # a quiet tab (frozen): nothing heard from it
        P3 = open_page(c, 'P3'); seed(P3); P3.wait_for_timeout(800)
        q = P3.evaluate("() => !!chTrk.req && !chTrk.held")
        P3.evaluate("() => { chTrk.heard = chTrk.waitAt = Date.now() - 181000; chTrkArm(); }"); P3.wait_for_timeout(800)
        if not q or not P3.evaluate("() => !!chTrk.held"): out.append(f'a quiet reader: taken over after 3 minutes ({q})')
        c.close(); return out
    def case12(html, w):   # layout
        out = []; ereset(); reset(); c = ctx_new(html, w); pg = open_page(c, 'P'); seed(pg, show=True, track=(B, C)); pg.wait_for_timeout(2500)
        pg.evaluate("() => { openProfile('eve'); renderEveTab(); }"); pg.wait_for_timeout(300)
        rows = dict(pg.evaluate(ROWS)); sw = pg.evaluate("() => document.documentElement.scrollWidth <= innerWidth")
        if not (rows.get(NAMES[C], '').startswith('Online · ') and rows.get(NAMES[C], '').endswith(' · Mk Hull 11178 · tracked')): out.append(f'{w} px: a tracked character\'s row ({rows.get(NAMES[C])!r})')
        if rows.get(NAMES[A]) != 'Online': out.append(f'{w} px: the selected one\'s row (online, its location not read here) ({rows.get(NAMES[A])!r})')
        sub = pg.evaluate("() => document.querySelector('#eveTab .pp-sh .pp-sub').textContent")
        if sub != '3 saved · 3 online · 2 tracked': out.append(f'{w} px: the heading ({sub!r})')
        if not sw: out.append(f'{w} px: sideways scroll')
        c.close(); return out

    CASES = [('1 one reader', case1), ('2 what is asked', case2), ('3 F3', case3), ('4 304', case4), ('5 tokens, 401', case5), ('6 429 / 420', case6),
             ('7 downtime', case7), ('8 F5', case8), ('9, 10 F2, F4, F6', case_pure), ('11 take-over', case11)]
    for name, fn in CASES:
        try: o = fn(PAGE)
        except Exception as e: o = [f'error: {str(e)[:120]}']
        check(not o, f'{name}: {o if o else "as planned"}')
    for w in (1440, 390):
        o = case12(PAGE, w); check(not o, f'12 layout {w} px: {o if o else "rows, heading, no sideways scroll"}')
    MUT = [
        ('no lock', case1, "if(!L){ if(!chTrk.held){ chTrk.held = {rel: null}; chTrkLoop(chTrk.held); } return; }", "if(true){ if(!chTrk.held){ chTrk.held = {rel: null}; chTrkLoop(chTrk.held); } return; }"),
        ('location while logged off', case2, "loc: w.loc && on !== false,", "loc: w.loc,"),
        ('everything asked in the background', case3, "(ssoOn.show && (chTrkSeen('vis') || (sel && ssoOnHere())))", "(ssoOn.show && (true || (sel && ssoOnHere())))"),
        ('no If-None-Match', case4, "const init = s.tag[k] ? {headers: {'If-None-Match': s.tag[k]}} : {};", "const init = {};"),
        ("the selected one's token for all", case5, "const tok = aid ? await chAccess(aid, !!auth.force) : await ssoAccess();", "const tok = await ssoAccess();"),
        ('a revoke on an ended login', case5, "if(x.err === 'grant' || x.err === 'bad' || x.err === 'other'){ if(chOf(id))", "if(x.err === 'grant' || x.err === 'bad' || x.err === 'other'){ ssoRevoke(rec.rt); if(chOf(id))"),
        ('a 429 pauses all', case6, "s.wait = now + 1000 * (ra > 0 ? ra : 60); return; }   // its own bucket", "chTrk.p420 = now + 1000 * (ra > 0 ? ra : 60); return; }   // its own bucket"),
        ('requests during the downtime', case7, "  if(dn) return CH_DOWN_MS;", "  if(false) return CH_DOWN_MS;"),
        ('no gap rule in the reader', case8, "late = L.seen > 0 && now > (L.due || 0) + CH_LINK_GAP_MS;", "late = false;"),
        ('no gap rule in whSeen', case8, " || (cut > 0 && S.lastT <= cut);", ";"),
        ('EVE always wins', case_pure, "e = !!(L && L.sys && L.sysAt > lt);", "e = !!(L && L.sys);"),
        ('107 (G8): the ship not sent', case_pure, "...(x.at ? {at: x.at} : {}), ...(x.tid ? {ship: x.tid} : {})}));", "...(x.at ? {at: x.at} : {})}));"),
        ('on only for the selected one', case_pure, "const L = chLiveOf(id); return L && typeof L.on === 'boolean'", "const L = sso.who && sso.who.id === id ? chLiveOf(id) : null; return L && typeof L.on === 'boolean'"),
        ('no take-over', case11, "if(chTrk.req && !chTrk.held && chTrkCan() && Date.now() - Math.max(chTrk.heard, chTrk.waitAt) >= SSO_ON_STALE_MS) chTrkTake(true); else chTrkArm();", "chTrkArm();"),
    ]
    for name, fn, a, bb in MUT:
        if PAGE.count(a) != 1: check(False, f'mutant "{name}": its text is in the page once ({PAGE.count(a)})'); continue
        try: o = fn(PAGE.replace(a, bb, 1))
        except Exception as e: o = [f'error {str(e)[:60]}']
        check(bool(o), f'mutant "{name}" fails its case ({o[:1]})')
    check(not errs, f'no page errors {errs[:3]}')
    b.close()
print(f'\nFAILURES: {fails}')
sys.exit(1 if fails else 0)
