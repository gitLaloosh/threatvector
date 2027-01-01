"""SSO Phase 2, Use my game location (v2026.11.08.4, build queue 028; Project doc roadmap/sso-phase2-plan.md).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/sso_game_check.py [index.html]   -> 'FAILURES: N' (must be 0)

Never a live login and never live ESI (CLAUDE.md): login.eveonline.com is a stand-in with keys made for this run (as sso_check.py), and
ESI's /characters/<id>/location/ is a stand-in that records each request's headers and answers with Expires, X-Ratelimit-*, 401, 403 or
429 as a case sets. The page is served at the dev app's address (http://localhost:8000/), with intel_check.py's made-up Chatlogs folder
and quiet R2Z2; the folder, its files and the folder's permission are kept in sessionStorage across the trip to EVE's page (the page's
own IndexedDB store is a stand-in, as in intel_folder_check.py). Made-up characters and tokens only. Checks:
  * a new user: sound and desktop notification unchecked, and Intel's switch asks the browser for no notification permission; a saved
    sound and notification stay on;
  * the switch on the profile's EVE tab (032; 054: Intel's settings no longer have a "Game location" line): unchecked, "Not asked for", its info panel
    with the shared close button; ticked without a login it's kept ("EVE will ask for this when you log in"), no trip; Add character then
    asks EVE for every permission ticked (097, D4: all six, ship type included), only Location when only it is ticked;
  * back from EVE: the scope as an array and as a string turns the switch on; without it, SSO-07 and the switch off; the profile:
    "EVE permissions:" with a Location tag and Manage on EVE's site (through the outside-link gate); the login's line "EVE will ask for 1
    permission"; Remove (the trash button, 097) keeps the pick (the owner: "keep the picks"); back without the permission the pick waits
    for EVE's OK (097: Add character turns no switch on or off);
  * logged in, turned on without the permission: it waits (the EVE lamp amber, "Needs EVE's OK"), one Continue to EVE asks for every
    feature on (location and online here), and back from EVE each is on only with its own permission (online without it: SSO-07, off);
  * Intel running, logged in as You: every location request has the token, X-Compatibility-Date and X-User-Agent; the game's system,
    when it differs from the Local log, is used (the status line, the amber line); the log catching up: "the same as your Local log";
    the next check never before Expires; twice as long under a quarter of the group's tokens; a 429 waits its Retry-After; a 401: SSO-08
    and no second request; a 403: SSO-07 and the switch off; nothing drawn when an answer changes nothing;
  * renewal: under a minute left renews first (grant_type refresh_token, the refresh token and the Client ID, no secret); two calls at
    once renew once; a new refresh token is stored (097: in the saved-login store) before the next request; invalid_grant: SSO-06, the
    login ends, nothing revoked (097, bug 1), Log in again; a 429
    waits its Retry-After; an HTML 500: 30 s;
  * 054, You follows the login while the switch is on (Project doc roadmap/intel-you-follows-login-plan.md): another character picked,
    then logged in: no radios in You, the EVE tab's row there (lamp, name, status line, no switch), You is the login, the pick kept, an
    old game answer dropped, the requests go for the login; the login ended: the row stays, "Paused: log in again", no requests; Log out:
    the radios and the old pick back at once; a login with no Local log: "No Local log for <name>…" (only once the folder is read), the
    warning says the system comes from EVE, then the game's system is used; the switch off: the radios back; six mutants each fail it;
  * Intel off, or the tab without the lock: no request; no /ship/ or /online/;
  * another tab of this browser is logged in as the same character after a reload (097: logins are this browser's, not a tab's);
  * 037, back from EVE while logged in with the online check asking meanwhile (the stand-in holds the code's answer): the old login
    isn't renewed, the new login stands, nothing revoked; a renewal checked after a newer login replaced it is dropped, nothing
    revoked; a mutant of each (no wait for the return; a stale renewal ending the login) fails;
  * the Back-button bug: Back from EVE's page (Playwright go_back) and a synthetic pageshow with persisted: the EVE button, never
    "Checking your login with EVE…", tvSsoPending gone, "nothing changed"; the same for Use my game location's Continue; a normal load
    drops a stale tvSsoPending; the real return still logs in;
  * Intel after the trip: running before, it runs again after Authorize and after Cancel; off before, or a stale or foreign pending entry:
    off; the folder needing a click: Allow reading, nothing read until it's pressed, then Intel runs; sound on: the "click anywhere" line,
    gone after a click; the other tab: "Intel is paused while the other tab logs in with EVE.", then "Intel is on in another tab.";
  * Intel stopped reading (the folder throws NotAllowedError): one sound with sound on, none with sound off, none on the next ticks, none
    on a stop by hand; the sound isn't Near You's or In system's;
  * 390 px: Continue to EVE 44 px tall, Intel's Log in again under You 44 px tall, no sideways scroll; no page errors.
"""
import sys, os, re, json, time, base64, hashlib, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SRC = open(os.path.join(HERE, 'intel_check.py'), encoding='utf-8').read()
exec(compile(SRC[:SRC.index('with sync_playwright() as p:')], 'intel_check', 'exec'))   # its folder stand-in, logs, ESI and R2Z2 routes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes

fails = 0
def check(ok, msg):
    global fails
    print(('ok   ' if ok else 'FAIL ') + msg)
    if not ok: fails += 1

PAGE = open(HTML, encoding='utf-8').read()
DEV, DEV_ORIGIN = '659bdd63a604458e95c419de3373fdc3', 'http://localhost:8000'
LOC = 'esi-location.read_location.v1'
COMPAT = re.search(r"const ESI_COMPAT = '([\d-]+)'", PAGE).group(1)
REFRESH = 'madeUpRefreshToken0028'
YOU = {'pilot': {'id': MAIN, 'name': 'Your Main'}, 'corp': {'id': M.CORP, 'name': 'Example Corp', 'kind': 'corporation'}, 'alliance': None, 'friendly': [], 'hostile': [], 'rows': 15}

# ---- keys made for this run; the stand-in SSO ----
RSA = rsa.generate_private_key(public_exponent=65537, key_size=2048)
b64u = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()
def int_b64u(n): return b64u(n.to_bytes((n.bit_length() + 7) // 8, 'big'))
rn = RSA.public_key().public_numbers()
JWKS = {'keys': [{'kty': 'RSA', 'alg': 'RS256', 'kid': 'JWT-Signature-Key', 'use': 'sig', 'n': int_b64u(rn.n), 'e': int_b64u(rn.e)}]}
def jwt(c):
    h = b64u(json.dumps({'alg': 'RS256', 'kid': 'JWT-Signature-Key', 'typ': 'JWT'}).encode()); bd = b64u(json.dumps(c).encode())
    return h + '.' + bd + '.' + b64u(RSA.sign((h + '.' + bd).encode(), padding.PKCS1v15(), hashes.SHA256()))
def claims(cid, scp, sub=MAIN, name='Your Main', life=1200):
    c = {'jti': 'madeUpJti', 'kid': 'JWT-Signature-Key', 'sub': f'CHARACTER:EVE:{sub}', 'azp': cid, 'tenant': 'tranquility', 'tier': 'live',
         'region': 'world', 'aud': [cid, 'EVE Online'], 'name': name, 'owner': 'madeUpOwnerHash=', 'exp': int(time.time()) + life,
         'iat': int(time.time()), 'iss': 'https://login.eveonline.com'}
    if scp is not None: c['scp'] = scp
    return c
S, LOG = {}, []
def reset(**o):
    LOG.clear(); S.clear(); S.update({'deny': False, 'scp': [LOC], 'nav': True, 'refresh': 'ok', 'rotate': 0}); S.update(o)
reset()
def sso(route):
    req = route.request; u = urllib.parse.urlsplit(req.url); path = u.path
    form = dict(urllib.parse.parse_qsl(req.post_data or '')) if req.method == 'POST' else dict(urllib.parse.parse_qsl(u.query))
    LOG.append((path, req.method, form, time.time()))
    j = lambda o, st=200, hd=None: route.fulfill(status=st, content_type='application/json; charset=utf-8', headers=dict({'access-control-allow-origin': '*', 'access-control-expose-headers': 'retry-after'}, **(hd or {})), body=json.dumps(o))
    H = 'https://login.eveonline.com'
    if path == '/.well-known/oauth-authorization-server':
        return j({'issuer': H, 'authorization_endpoint': H + '/v2/oauth/authorize', 'token_endpoint': H + '/v2/oauth/token', 'jwks_uri': H + '/oauth/jwks',
                  'revocation_endpoint': H + '/v2/oauth/revoke', 'code_challenge_methods_supported': ['S256']})
    if path == '/oauth/jwks':
        if S.get('hold') == 'jwks' and 'held' not in S: S['held'] = lambda: j(JWKS); return   # 037: answered later (the race cases)
        return j(JWKS)
    if path == '/v2/oauth/authorize':
        S['challenge'] = form.get('code_challenge')
        if not S['nav']: return route.fulfill(status=200, content_type='text/html', body='<!doctype html><p>made-up authorize page</p>')
        back = form.get('redirect_uri', '') + '?' + urllib.parse.urlencode({'error': 'access_denied', 'state': form.get('state', '')} if S['deny'] else {'code': 'madeUpCode0028', 'state': form.get('state', '')})
        return route.fulfill(status=200, content_type='text/html', body=f'<!doctype html><script>location.replace({json.dumps(back)})</script>')
    if path == '/v2/oauth/token':
        if S.get('hold') == form.get('grant_type') and 'held' not in S:   # 037: this answer waits until the case lets it go
            S['held'] = lambda: (S.update(hold=None), sso(route)); LOG.pop(); return
        cid = form.get('client_id')
        if form.get('grant_type') == 'refresh_token':
            m = S['refresh']
            if m == 'invalid_grant': return j({'error': 'invalid_grant', 'error_description': 'made-up: revoked'}, 400)
            if m == '429': return j({'error': 'slow down'}, 429, {'retry-after': '40'})
            if m == 'html500': return route.fulfill(status=500, content_type='text/html', body='<html>made-up error page</html>')
            S['rotate'] += 1
            return j({'access_token': jwt(claims(cid, S['scp'])), 'expires_in': 1199, 'token_type': 'Bearer', 'refresh_token': f'madeUpRotated{S["rotate"]:04d}'})
        v = form.get('code_verifier', '')
        if b64u(hashlib.sha256(v.encode()).digest()) != S.get('challenge'): return j({'error': 'invalid_grant'}, 400)
        return j({'access_token': jwt(claims(cid, S['scp'])), 'expires_in': 1199, 'token_type': 'Bearer', 'refresh_token': REFRESH})
    if path == '/v2/oauth/revoke': return route.fulfill(status=200, body='')
    return j({'error': 'not in the stand-in'}, 404)

# ---- the stand-in ESI location route ----
L = {}
LREQ, BAD = [], []
def lreset(**o):
    LREQ.clear(); L.clear(); L.update({'mode': 'ok', 'sys': SYSID['8WA-Z6'], 'exp': 5, 'lim': '600/15m', 'rem': 550, 'ra': 20}); L.update(o)
lreset()
def esi_loc(route):
    u = route.request.url
    if re.search(r'/characters/\d+/(ship|online)/', u): BAD.append(u); return route.fulfill(status=404, body='')
    m = re.search(r'/characters/(\d+)/location/', u)
    if m:
        LREQ.append({'t': time.time(), 'id': int(m.group(1)), 'h': {k.lower(): v for k, v in route.request.headers.items()}})
        hd = {'access-control-allow-origin': '*', 'access-control-expose-headers': 'x-ratelimit-group, x-ratelimit-limit, x-ratelimit-remaining, retry-after, expires',
              'x-ratelimit-group': 'char-location', 'x-ratelimit-limit': L['lim'], 'x-ratelimit-remaining': str(L['rem']),
              'expires': time.strftime('%a, %d %b %Y %H:%M:%S GMT', time.gmtime(time.time() + L['exp']))}
        md = L['mode']
        if md in ('401', '403'): return route.fulfill(status=int(md), content_type='application/json', headers=hd, body='{"error":"made-up"}')
        if md == '429': hd['retry-after'] = str(L['ra']); return route.fulfill(status=429, content_type='application/json', headers=hd, body='{"error":"made-up"}')
        return route.fulfill(status=200, content_type='application/json', headers=hd, body=json.dumps({'solar_system_id': L['sys']}))
    if '/characters/affiliation/' in u and str(MAIN) in (route.request.post_data or ''):
        return route.fulfill(status=200, content_type='application/json', body=json.dumps([{'character_id': MAIN, 'corporation_id': M.CORP}]))
    return route.fallback()

# the folder, its files and its permission survive the trip to EVE (sessionStorage, per origin); Intel's store is a stand-in; a
# Notification whose permission is "default", counting the asks
EXTRA = r"""(() => {
  const S = (k, v) => { try{ if(v === undefined) return JSON.parse(sessionStorage.getItem('__t_' + k) || 'null'); sessionStorage.setItem('__t_' + k, JSON.stringify(v)); }catch(e){ return null; } };
  window.__tS = S;
  const w0 = __fs.write, f0 = S('files') || {};
  __fs.write = (n, t) => { w0(n, t); const f = S('files') || {}; f[n] = (f[n] || '') + t; S('files', f); };
  for(const [n, t] of Object.entries(f0)) w0(n, t);
  if(S('perm')) __fs.perm = S('perm');
  __fs.answer = null; __fs.reads = 0; __fs.block = false; __fs.nask = 0;
  window.Notification = class { constructor(t, o){ __fs.notes.push([t, o && o.body]); } static get permission(){ return 'default'; } static requestPermission(){ __fs.nask++; return Promise.resolve('default'); } };
  const real = window.indexedDB, kv = new Map(), req = (v) => { const r = {result: v}; setTimeout(() => r.onsuccess && r.onsuccess()); return r; };
  const pick = window.showDirectoryPicker;
  window.__fsDirP = !pick ? Promise.resolve(undefined) : pick().then((d) => {
    d.queryPermission = async () => __fs.perm;
    d.requestPermission = async () => { if(__fs.answer) __fs.perm = __fs.answer; return __fs.perm; };
    const e0 = d.entries;
    d.entries = function(){ __fs.reads++; if(__fs.block || __fs.perm !== 'granted') throw new DOMException('not allowed', 'NotAllowedError'); return e0.call(this); };
    return d;
  });
  const db = {objectStoreNames: {contains: () => true}, createObjectStore(){},
    transaction(){ return {objectStore(){ return {
      get(k){ if(k !== 'dir') return req(kv.get(k)); const r = {}; window.__fsDirP.then((d) => { r.result = S('saved') ? d : undefined; r.onsuccess && r.onsuccess(); }); return r; },
      put(v, k){ if(k === 'dir') S('saved', 1); else kv.set(k, v); return req(undefined); }}; }}; }};
  Object.defineProperty(window, 'indexedDB', {value: {open(name, v){ if(name !== 'eta-intel') return real.open(name, v); const r = {}; setTimeout(() => { r.result = db; r.onsuccess && r.onsuccess(); }); return r; }, deleteDatabase: (n) => real.deleteDatabase(n)}, configurable: true});
  window.__ps = 0; window.addEventListener('pageshow', (e) => { if(e.persisted) window.__ps++; });
})();"""
ST = """() => { const q = (s) => document.querySelector(s), cb = q('#ppSw-loc');
  const t = (x) => x ? x.textContent.replace(/\\s+/g, ' ').trim() : '';
  // 032: the switch and its line are on the profile's EVE tab; Intel's settings keep a line pointing there
  return {on: it.on, gl: it.set.gameLoc, box: t(q('#eveTab [data-feat="loc"]')) + ' ‖ ' + t(q('#intelPanel [data-it-glbox]')), cb: cb ? cb.checked : null, ask: !!q('#eveTab [data-sso="eve-go"]'), notes: t(q('#itNotes')),
    status: t(q('#intelPanel [data-it-status]')), my: itMySys(), who: sso.who, scp: sso.scp, err: it.err, sound: it.set.sound, notify: it.set.notify,
    ss: Object.fromEntries(Object.keys(sessionStorage).filter(k => !k.startsWith('__t_')).map(k => [k, sessionStorage.getItem(k)])),
    side: t(q('#profilePanel')), btn: !!q('#eveTab button.sso-btn'), checking: /Checking your login with EVE/.test(t(q('#profilePanel'))), other: it.other, lamp: (q('#profileEve') || {dataset: {}}).dataset.l,
    sw: document.documentElement.scrollWidth, vw: innerWidth,
    ibox: t(q('#intelPanel [data-it-glbox]')), radios: document.querySelectorAll('#intelPanel [data-it-me]').length, row: !!q('#intelPanel [data-it-glrow]'),
    rowsw: document.querySelectorAll('#intelPanel [data-it-glbox] input').length, me: it.me ? Number(it.me.id) : 0, setme: it.set.me, glsys: itGl.sys,
    nolog: t(q('#intelPanel [data-it-nolog]')), warn: t(q('#intelPanel .it-sub.it-warn')), checked: (q('#intelPanel [data-it-me]:checked') || {dataset: {}}).dataset.itMe}; }"""

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    errs = []
    def ctx_new(w=1440, html=None):
        h = html or PAGE
        def serve(route):   # one argument: Playwright passes the request too to a handler that takes two
            return route.fulfill(status=200, content_type='text/html; charset=utf-8', body=h) if urllib.parse.urlsplit(route.request.url).path == '/' else route.fulfill(status=404, body='')
        c = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 1000})
        c.on('page', lambda pg: pg.on('pageerror', lambda e: errs.append(str(e))))
        c.add_init_script(FS); c.add_init_script(EXTRA); route(c)
        c.route(re.compile(r'https://esi\.evetech\.net/.*'), esi_loc)
        c.route('https://api.eve-scout.com/**', lambda r: r.abort())
        c.route(re.compile(r'https://login\.eveonline\.com/.*'), sso)
        c.route(re.compile(r'^http://localhost:8000/.*'), serve)
        return c
    def ready(pg): pg.wait_for_function("typeof it !== 'undefined' && it.loaded", timeout=10000); pg.wait_for_timeout(300)
    def page(c, intel=None, side=YOU, first=True):
        pg = c.new_page(); pg.goto(DEV_ORIGIN + '/')
        if first:
            pg.evaluate("([s, i]) => { localStorage.setItem('dscanSide', JSON.stringify(s)); if(i) localStorage.setItem('dscanIntel', JSON.stringify(i)); else localStorage.removeItem('dscanIntel'); }", [side, intel])
            pg.reload()
        ready(pg)
        setup_logs(pg); pg.evaluate('closeProfile(false)'); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.evaluate('closeProfile(false)'); it_folder(pg); pg.wait_for_timeout(400)
        if not pg.is_checked('[data-it-chan="region.intel"]'): pg.check('[data-it-chan="region.intel"]')
        if pg.query_selector(f'[data-it-me="{MAIN}"]') and not pg.is_checked(f'[data-it-me="{MAIN}"]'): pg.evaluate('closeProfile(false)'); pg.check(f'[data-it-me="{MAIN}"]')   # 097: a second tab starts logged in; with Use my game location on, You follows the login (054) and no radios show
        pg.wait_for_timeout(200); return pg
    def login(pg, scp=(LOC,), exp_s=1200, tab='madeUpTabId0028', tok='madeUpAccessToken', who=(MAIN, 'Your Main')):   # a login as if back from EVE (the flow itself is tested below)
        pg.evaluate("async ([id, nm, scp, exp, tab, rt, tok]) => { sso.who = {id, name: nm}; sso.access = tok; sso.exp = Date.now() + exp * 1000; sso.scp = scp; sso.lost = false;"
                    " await chPut(id, {rt, at: tok, exp: sso.exp}); chSet(id, {name: nm, st: 'ok', scp}); renderSidePanel(); itRender(true); }", [who[0], who[1], list(scp), exp_s, tab, REFRESH, tok])
    def add_go(pg, scopes=None):   # 097: Add character's permission list (all six ticked unless scopes), CCP's button, the trip, the return
        prof(pg)
        if not pg.query_selector('#eveTab [data-sso="add-go"]'): pg.click('#eveTab .ch-bar [data-sso="add"]'); pg.wait_for_timeout(120)
        for s_ in [x.get_attribute('data-ch-perm') for x in pg.query_selector_all('#eveTab [data-ch-perm]')]:   # each looked up again: a tick redraws the tab
            c_ = pg.query_selector(f'#eveTab [data-ch-perm="{s_}"]')
            if c_ and c_.is_checked() != (scopes is None or s_ in scopes): c_.click(); pg.wait_for_timeout(30)
        pg.click('#eveTab [data-sso="add-go"]'); pg.wait_for_url(DEV_ORIGIN + '/**', timeout=8000); ready(pg); pg.wait_for_timeout(800)
    def remove(pg, id_=MAIN):   # 097: the trash button on the character's row, then Remove and revoke (Log out is gone)
        prof(pg); pg.click(f'#eveTab [data-chc="rm"][data-id="{id_}"]'); pg.wait_for_timeout(100); pg.click('#eveTab [data-chc="yes"]'); pg.wait_for_timeout(500)
    EXPIRE = "async (ms) => { const r = await chGet(sso.who.id); await chPut(sso.who.id, {rt: r.rt, at: r.at, exp: Date.now() + ms}); sso.exp = Date.now() + ms; }"   # 097: the stored token too
    def on(pg):
        pg.evaluate('closeProfile(false)'); pg.click('#intelSwLabel'); pg.wait_for_function("it.on", timeout=8000); pg.wait_for_timeout(300)
    def gl_on(pg): pg.evaluate("() => itGlToggle({checked: true})")   # the switch's own path (054: it ends in renderSidePanel, where You is decided)
    st = lambda pg: pg.evaluate(ST)
    def prof(pg): pg.evaluate("() => openProfile('eve')"); pg.wait_for_timeout(150)   # 032: the login and the switch are on the profile's EVE tab
    def gear(pg): pg.evaluate("() => { switchTab('intel'); it.pop = true; itRender(true); openProfile('eve'); }"); pg.wait_for_timeout(120)
    def go(pg): prof(pg); pg.click('#eveTab [data-sso="eve-go"]')   # one Continue to EVE for every feature on

    # ---- a new user: alerts start unchecked; no notification prompt ----
    c = ctx_new(); pg = page(c)
    s = st(pg); bx = pg.evaluate("() => [...document.querySelectorAll('#intelPanel [data-it-set=\"sound\"], #intelPanel [data-it-set=\"notify\"]')].map(x => x.checked)")
    check(not s['sound'] and not s['notify'] and bx == [False, False], f'a new user: sound and desktop notification unchecked {bx}')
    on(pg)
    check(pg.evaluate("__fs.nask") == 0, f'pressing Intel\'s switch asks the browser for no notification permission ({pg.evaluate("__fs.nask")})')
    pg.evaluate('closeProfile(false)'); pg.click('#intelSwLabel'); pg.wait_for_timeout(300)
    # ---- box 3 ----
    gear(pg); s = st(pg)
    check(s['cb'] is False and 'Use my game location' in s['box'] and 'Not asked for' in s['box'] and 'Game location:' not in s['box'] and "Set on your profile's EVE tab" not in s['box'] and s['radios'] and not s['row'],
          f"the EVE tab: Use my game location, unchecked, \"Not asked for\"; Intel's You: the radios, no \"Game location\" line (054, D3) ({s['box'][-120:]!r})")
    pg.click('#eveTab [data-feat="loc"] summary.info-btn'); pg.wait_for_timeout(200)
    ip = pg.evaluate("() => { const d = [...document.querySelectorAll('[role=dialog]')].find(x => x.offsetParent && /How Use my game location works/.test(x.textContent)); return d ? !!d.querySelector('button.x-close') : null; }")
    check(ip is True, f'its info panel: "How Use my game location works", the shared close button ({ip})')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100); gear(pg)
    pg.click('#ppSw-loc'); pg.wait_for_timeout(200); s = st(pg)
    check(s['cb'] is True and s['gl'] and not s['ask'] and 'EVE will ask for this when you log in' in s['box'] and 'Game location:' not in s['box'] and s['radios'] and not s['row'] and s['lamp'] == 'off',
          f"ticked without a login: kept, EVE will ask for it at the login, no trip (choose before you go) ({s['box'][:110]!r})")
    pg.click('#ppSw-loc'); pg.wait_for_timeout(150); s = st(pg)
    check(not s['gl'] and 'Not asked for' in s['box'], 'unticked: off again')
    pg.click('#ppSw-loc'); pg.wait_for_timeout(150)
    # ---- Continue to EVE; back with the scope as an array ----
    pg.evaluate("() => localStorage.setItem('dscanIntel', JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('dscanIntel')), {sound: true, notify: true})))")
    pg.reload(); ready(pg); setup_logs(pg); pg.evaluate('closeProfile(false)'); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); pg.wait_for_timeout(300)
    s = st(pg)
    check(s['sound'] and s['notify'], 'a saved sound and notification stay on after the update')
    reset(); add_go(pg)
    auth = [x for x in LOG if x[0] == '/v2/oauth/authorize']; q = auth[0][2] if auth else {}
    check(LOC in (q.get('scope') or '').split() and len((q.get('scope') or '').split()) == 6, f"Add character (097, D4): EVE is asked for every permission ticked, the location among them ({q.get('scope')!r})")
    s = st(pg)
    gear(pg); s = st(pg)
    check(s['who'] and s['who']['id'] == MAIN and s['gl'] and s['cb'] is True and s['scp'] == [LOC] and s['lamp'] == 'lit', f"back with the scope (an array): logged in, the switch on, the EVE lamp lit ({s['gl']}, {s['scp']}, {s['lamp']})")
    check('Game: ' in s['box'] and 'checked' in s['box'], f"its line says where you are and when EVE was asked (110: with Intel off too, the Intel tab in front) ({s['box'][-60:]!r})")
    prof(pg)
    pm = pg.evaluate("() => { const x = document.querySelector('.sso-perms'); return x ? [x.textContent.replace(/\\s+/g, ' ').trim(), (x.querySelector('a') || {}).href || ''] : null; }")
    check(pm and 'EVE permissions:' in pm[0] and 'Location' in pm[0] and "Manage on EVE's site" in pm[0] and pm[1].startswith('https://developers.eveonline.com/'),
          f"the profile: EVE permissions, a Location tag, Manage on EVE's site {pm}")
    pg.click('.sso-perms a'); pg.wait_for_timeout(200)
    lv = pg.evaluate("() => { const b = document.getElementById('leaveBox'); return b ? b.textContent : ''; }")
    check("EVE's developer site" in lv, f"Manage on EVE's site asks first (the outside-link gate) ({lv[:40]!r})")
    pg.keyboard.press('Escape')
    remove(pg); s = st(pg)
    check(not s['who'] and s['gl'] and "removed: logged out everywhere and its EVE permission withdrawn" in s['side'] and any(x[0] == '/v2/oauth/revoke' for x in LOG),
          f"Remove: the pick kept (the owner: \"keep the picks\"), the token revoked, its line ({s['side'][-120:]!r})")
    # 097: the permission list says how many it asks for, whatever is switched on (D4: everything ticked when added)
    prof(pg)
    sub = pg.evaluate("() => [...document.querySelectorAll('#eveTab .sso-sub .ctx')].map(x => x.textContent)")
    check(sub == ['EVE asks for 6 permissions'], f'the permission list\'s line: "EVE asks for 6 permissions" ({sub})')
    reset(scp=LOC); add_go(pg, [LOC])
    auth = [x for x in LOG if x[0] == '/v2/oauth/authorize']; q = auth[0][2] if auth else {}; s = st(pg)
    check(q.get('scope') == LOC and s['who'] and s['scp'] == [LOC], f"only Location ticked: EVE is asked for it alone; a scope as a string is read ({q.get('scope')!r}, {s['scp']})")
    # back without the scope (Location unticked): 097, Add character turns no switch on or off: the pick stays and waits for EVE's OK
    remove(pg); pg.evaluate('closeProfile(false)'); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()')
    reset(scp=[]); add_go(pg, ['esi-location.read_online.v1'])
    gear(pg); s = st(pg)
    check(s['who'] and s['gl'] and s['ask'] and "Needs EVE's OK" in s['box'] and '(SSO-07)' not in s['box'], f"back without the permission: the pick kept, waiting for EVE's OK, no SSO-07 ({s['box'][-110:]!r})")
    asked = [x[2].get('scope', '') for x in LOG if x[0] == '/v2/oauth/authorize']
    check(asked == ['esi-location.read_online.v1'], f'only what was ticked is asked ({asked})')
    pg.close(); c.close()
    # ---- logged in, turned on later: it waits; one Continue to EVE asks for every feature on; each on only with its own permission ----
    reset(scp=[LOC]); c = ctx_new(); pg = page(c); lreset(); login(pg, scp=()); gear(pg); pg.click('#ppSw-loc'); pg.wait_for_timeout(150); s = st(pg)
    check(s['gl'] and s['ask'] and "Needs EVE's OK" in s['box'] and s['lamp'] == 'warn' and not LREQ, f"logged in without the permission, ticked: it waits, the EVE lamp amber, Continue to EVE; nothing asked of ESI ({s['box'][:90]!r}, {s['lamp']})")
    pg.evaluate("() => ssoOnToggle(true)"); pg.wait_for_timeout(150); prof(pg)
    nb = pg.evaluate("() => document.querySelectorAll('#profilePanel [data-sso=\"eve-go\"]').length")
    LOG.clear(); go(pg); pg.wait_for_url(DEV_ORIGIN + '/**', timeout=8000); ready(pg); pg.wait_for_timeout(900)
    auth = [x for x in LOG if x[0] == '/v2/oauth/authorize']; q = auth[0][2] if auth else {}
    pg.wait_for_function("() => sso.scp && !ssoOn.show", timeout=8000)   # the return's grants are worked out after the token is checked
    gear(pg); s = st(pg); on_ = pg.evaluate("() => [ssoOn.show, (ssoOn.msg || {}).text || '']")
    check(len(auth) == 1 and sorted((q.get('scope') or '').split()) == sorted([LOC, 'esi-location.read_online.v1']) and nb >= 1,
          f"one Continue to EVE (the tab's and the banner's) asks for every feature on, one trip ({q.get('scope')!r})")
    check(s['gl'] and s['lamp'] == 'lit' and on_[0] is False and '(SSO-07)' in on_[1], f"back: location on with its permission; online without its permission: SSO-07, off ({s['gl']}, {s['lamp']}, {on_})")
    pg.close(); c.close()

    # ---- 037 (the bug "sso_game_check times out after Continue to EVE"): back from EVE while logged in, the reload has the login but
    # not its access token; the online check asked then and renewed the old login while the new code was being swapped, and the
    # renewal, seeing the new login land, ended it (revoking the new refresh token). Forced here: the stand-in holds its answer. ----
    def race_return(html, out):   # the code's answer held: nothing renews the old login meanwhile; the new login stands
        reset(scp=[LOC], hold='authorization_code'); c = ctx_new(html=html); pg = page(c); login(pg, scp=()); gear(pg); pg.click('#ppSw-loc'); pg.wait_for_timeout(150)
        pg.evaluate("() => ssoOnToggle(true)"); pg.wait_for_timeout(150)
        # 097: the store keeps the access token across the reload; near its end there, the reload after EVE needs a renewal (the race)
        pg.evaluate("async () => { const r = await chGet(sso.who.id); await chPut(sso.who.id, {rt: r.rt, at: r.at, exp: Date.now() + 1000}); }")
        LOG.clear(); go(pg); pg.wait_for_url(DEV_ORIGIN + '/**', timeout=8000); ready(pg)
        asked = False
        for _ in range(40):
            asked = asked or pg.evaluate("() => [...chTrk.per.values()].some(x => x.busy)")   # 105: the reader asking
            if 'held' in S and asked: break
            pg.wait_for_timeout(100)
        if 'held' not in S: out.append('the code was never swapped'); pg.close(); c.close(); return
        pg.wait_for_timeout(500)   # 105: the reader's read starts a moment after its turn; a renewal it would start has time to reach CCP's stand-in
        if any(x[2].get('grant_type') == 'refresh_token' for x in LOG): out.append('the old login renewed during the return')
        elif not asked: out.append("the online check didn't ask during the return (the case doesn't test the race)")
        S.pop('held')()
        try: pg.wait_for_function("() => sso.scp && !ssoOn.show", timeout=8000)
        except Exception: out.append('the return never finished')
        s = st(pg)
        if not (s['who'] and s['scp'] == [LOC]): out.append(f"logged out after the return ({s['who']}, {s['scp']})")
        if any(x[0] == '/v2/oauth/revoke' for x in LOG): out.append('a token revoked')
        pg.close(); c.close()
    def race_stale(html, out):   # a renewal whose answer is checked after a newer login replaced it: dropped, nothing revoked
        reset(scp=[LOC], hold='jwks'); c = ctx_new(html=html); pg = page(c); login(pg, exp_s=30)   # under a minute left: renews first
        pg.evaluate("() => { window.__acc = 'pending'; ssoAccess().then(a => { window.__acc = a; }, e => { window.__acc = 'err ' + errorCodeOf(e); }); }")
        for _ in range(40):
            if 'held' in S: break
            pg.wait_for_timeout(100)
        if 'held' not in S: out.append('the renewal never checked its token'); pg.close(); c.close(); return
        pg.evaluate("() => { sso.who = {id: sso.who.id, name: sso.who.name}; sso.access = 'madeUpNewerAccess'; sso.exp = Date.now() + 1200e3; ssoSet(SSO_REFRESH, 'madeUpNewerRefresh'); }")
        S.pop('held')(); pg.wait_for_timeout(800)
        r = pg.evaluate("() => [window.__acc, !!sso.who, ssoGet(SSO_REFRESH), sso.lost]")
        if r != ['madeUpNewerAccess', True, 'madeUpNewerRefresh', False]: out.append(f'the newer login not kept {r}')
        if any(x[0] == '/v2/oauth/revoke' for x in LOG): out.append('a token revoked')
        pg.close(); c.close()
    out = []; race_return(PAGE, out)
    check(not out, f"back from EVE while logged in, the online check asking meanwhile: it waits for the return, the old login isn't renewed, the new login stands, nothing revoked ({out})")
    out = []; race_stale(PAGE, out)
    check(not out, f"a renewal answered after a newer login replaced it: dropped; the newer login kept, nothing revoked ({out})")
    RACE_MUTANTS = [
        ('no wait for the return', race_return, "    if(!aid && sso.retP) await sso.retP.catch(() => {});\n", "\n"),
        ('a stale renewal ends the login', race_stale, "  if(sso.who !== who){   // 037:", "  if(sso.who !== who) throw ssoLost('x');\n  if(false){   // 037:"),
    ]
    for name_, case, a, bb in RACE_MUTANTS:
        if PAGE.count(a) != 1: check(False, f'mutant "{name_}": its text is in the page'); continue
        out = []
        try: case(PAGE.replace(a, bb, 1), out)
        except Exception as e: out.append(f'error {str(e)[:60]}')
        check(bool(out), f'mutant "{name_}" fails the case ({out[:1]})')
    reset()

    # ---- Intel running, logged in as You: the location checks ----
    NXS = 'const __s = chTrk.per.get(%d) || {next: {loc: 0}, wait: 0};' % MAIN   # 105: the reader's own state for You (it replaced itGl.next)
    DUE = "() => { const s = chTrk.per.get(%d); if(s){ s.next.loc = 0; s.wait = 0; } chTrkWake(); }" % MAIN   # the next location read is due
    c = ctx_new(); pg = page(c); lreset(); login(pg); gl_on(pg)
    check(not LREQ, 'Intel off: no location request')
    on(pg); pg.wait_for_timeout(2500); gear(pg); s = st(pg)
    h = LREQ[0]['h'] if LREQ else {}
    check(len(LREQ) == 1 and LREQ[0]['id'] == MAIN, f'Intel on: one location request for You ({len(LREQ)})')
    check(h.get('authorization') == 'Bearer madeUpAccessToken' and h.get('x-compatibility-date') == COMPAT and 'threatvectorapp@gmail.com' in h.get('x-user-agent', ''),
          f"the request: the token, X-Compatibility-Date {COMPAT}, X-User-Agent ({sorted(k for k in h if k.startswith('x-') or k == 'authorization')})")
    check(s['my'] == SYSID['8WA-Z6'] and '8WA-Z6 (newer, used)' in s['box'] and 'your Local log still says 1DQ1-A' in s['box'] and 'Your Main in 8WA-Z6' in s['status'],
          f"the game newer than the log: used, the amber line shows both, the status line ({s['box'][-90:]!r}; {s['status'][:40]!r})")
    nx = pg.evaluate("() => { %s return __s.next.loc - itGl.at; }" % (NXS,))
    check(4900 <= nx <= 6100, f'the next check at Expires (5 s after the answer), never sooner ({nx / 1000:.1f} s)')
    n0 = len(LREQ); pg.wait_for_timeout(2500); gaps = [round(LREQ[i]['t'] - LREQ[i - 1]['t'], 2) for i in range(1, len(LREQ))]
    check(all(g >= 4.9 for g in gaps), f'no request before Expires (105: the reader asks at Expires, not on a tick; gaps {gaps} s)')   # was: none in a 2.5 s window
    # drawn: a change on screen (the checked time aside), or a forced redraw (itRender(true) skips the page's own compare, LESSON #120)
    pg.evaluate("() => { window.__draws = 0; new MutationObserver((ms) => { for(const m of ms) if(!(m.target.closest && m.target.closest('[data-it-glat]'))) window.__draws++; }).observe(document.querySelector('#intelPanel [data-it-glbox]'), {childList: true, subtree: true, characterData: true});"
                " const r = itRender; itRender = function(f){ if(f === true) window.__draws++; return r.apply(this, arguments); }; }")
    pg.wait_for_timeout(4000)
    dr = pg.evaluate("() => window.__draws")
    check(len(LREQ) > n0 and dr == 0, f'an answer that changes nothing draws nothing ({len(LREQ) - n0} answers, {dr} redraws)')
    W(pg, F_LOCAL_MAIN, line(time.time(), 'EVE System', 'Channel changed to Local : 8WA-Z6*')); pg.wait_for_timeout(2600)
    gear(pg); s = st(pg)
    check('8WA-Z6, the same as your Local log' in s['box'] and 'checked' in s['box'], f"the log caught up: \"the same as your Local log\" ({s['box'][-80:]!r})")
    # low on tokens: twice as long
    L['rem'] = 100; pg.wait_for_function("(() => { %s return __s.next.loc - itGl.at > 6500; })()" % (NXS,), timeout=12000)
    nx = pg.evaluate("() => { %s return __s.next.loc - itGl.at; }" % (NXS,))
    check(8000 <= nx <= 12100, f'under a quarter of the tokens left: twice as long ({nx / 1000:.1f} s)')
    L['rem'] = 550
    # 429: Retry-After
    pg.evaluate(DUE); L['mode'] = '429'; L['ra'] = 20; n0 = len(LREQ); pg.wait_for_timeout(2500)
    nx = pg.evaluate("() => { %s return __s.wait - Date.now(); }" % (NXS,)); n1 = len(LREQ); pg.wait_for_timeout(4000)
    check(n1 == n0 + 1 and 16000 <= nx <= 20100 and len(LREQ) == n1, f'a 429 waits its Retry-After ({nx / 1000:.1f} s; {len(LREQ) - n0} request)')
    # 401: SSO-08, never again
    pg.evaluate(DUE); L['mode'] = '401'; n0 = len(LREQ); pg.wait_for_timeout(8000); gear(pg); s = st(pg)
    check(len(LREQ) == n0 + 1 and '(SSO-08)' in s['box'] and 'Log in again' in s['box'], f"a 401: SSO-08 with Log in again, and no second request ({len(LREQ) - n0} requests)")
    check(s['row'] and '(SSO-08)' in s['ibox'] and pg.evaluate("() => !!document.querySelector('#intelPanel [data-it-glbox] [data-it-act=\"gl-again\"]')"), f"054 (D7): SSO-08 and Log in again under Intel's row too ({s['ibox'][-80:]!r})")
    # 403: SSO-07, the switch off
    pg.evaluate("() => { itGlReset(); itGl.msg = null; }"); L['mode'] = '403'; n0 = len(LREQ); pg.wait_for_timeout(5000); gear(pg); s = st(pg)
    check(len(LREQ) == n0 + 1 and not s['gl'] and '(SSO-07)' in s['box'], f"a 403: SSO-07, the switch off ({len(LREQ) - n0} requests, gameLoc {s['gl']})")
    check('(SSO-07)' in s['ibox'] and s['radios'] and not s['row'], f"054: the switch off: Intel's You shows the radios again, SSO-07 under them ({s['ibox'][-80:]!r})")
    L['mode'] = 'ok'
    # ---- renewal ----
    gl_on(pg); pg.evaluate(EXPIRE, 30000); pg.evaluate(DUE); reset(); n0 = len(LREQ); pg.wait_for_timeout(3000)
    rf = [x for x in LOG if x[0] == '/v2/oauth/token']
    f = rf[0][2] if rf else {}
    check(len(rf) == 1 and f == {'grant_type': 'refresh_token', 'refresh_token': REFRESH, 'client_id': DEV}, f'under a minute left: renewed first, refresh token and Client ID only, no secret {sorted(f)}')
    srt = pg.evaluate("() => chGet(sso.who.id).then(r => r && r.rt)")
    check(srt == 'madeUpRotated0001' and len(LREQ) > n0 and LREQ[-1]['h'].get('authorization', '').startswith('Bearer ey'),
          f"the new refresh token stored (097: in the saved-login store); the next request carries the new token ({srt})")
    pg.evaluate(EXPIRE, 1000)
    LOG.clear(); pg.evaluate("() => { return Promise.all([esiFetch(`${ESI}/characters/" + str(MAIN) + "/location/`, {}, 'location', {scope: SSO_LOC}), esiFetch(`${ESI}/characters/" + str(MAIN) + "/location/`, {}, 'location', {scope: SSO_LOC})]).then(() => 1); }")
    rf = [x for x in LOG if x[0] == '/v2/oauth/token']
    check(len(rf) == 1, f'two calls at once renew once ({len(rf)} renewals)')
    for mode, want, lab in (('429', 40, 'a 429 from the token endpoint waits its Retry-After'), ('html500', 30, 'an HTML 500 waits 30 s')):
        reset(refresh=mode); pg.evaluate(EXPIRE, 1000); pg.evaluate("() => { sso.fails = 0; sso.renewAt = 0; itGl.msg = null; }"); pg.evaluate(DUE); pg.wait_for_timeout(2600)
        ra = pg.evaluate("() => (sso.renewAt - Date.now()) / 1000"); gear(pg); s = st(pg)
        check(want - 4 <= ra <= want and s['who'] and '(SSO-03)' in s['box'], f'{lab} ({ra:.1f} s; the login kept, SSO-03 in the line)')
    reset(refresh='invalid_grant'); pg.evaluate("() => { sso.renewAt = 0; sso.fails = 0; itGl.msg = null; }"); pg.evaluate(DUE); n0 = len(LREQ); pg.wait_for_timeout(2600); gear(pg); s = st(pg)
    stc = pg.evaluate("() => (chOf(%d) || {}).st" % MAIN)
    check(not s['who'] and stc == 'login' and not any(x[0] == '/v2/oauth/revoke' for x in LOG) and '(SSO-06)' in s['box'] and 'Log in again' in s['box'] and len(LREQ) == n0,
          f"invalid_grant: SSO-06, the login ends (its row: log in again; 097, bug 1: nothing revoked), Log in again; nothing asked of ESI ({stc}; {s['box'][-100:]!r})")
    pg.evaluate('closeProfile(false)'); pg.click('#intelSwLabel'); pg.wait_for_timeout(300); pg.close(); c.close()

    # ---- 054: You follows the login while Use my game location is on ----
    THIRD = 95000003   # made-up, with no Local log in the folder
    def follow_case(html=None):
        out = []
        def need(ok, msg):
            if not ok: out.append(msg)
        lreset(); c = ctx_new(html=html); A = page(c)
        A.evaluate('closeProfile(false)'); A.check(f'[data-it-me="{ALT}"]'); A.wait_for_timeout(100); gl_on(A); gear(A); s = st(A)
        need(s['radios'] and not s['row'] and s['me'] == ALT, f"logged out, the switch on: the radios, You the pick ({s['radios']}, {s['me']})")
        A.evaluate("(x) => { itGl.sys = x; itGl.at = Date.now(); }", SYSID['T5ZI-S'])   # an old game answer (problem 2)
        L['mode'] = '429'; L['ra'] = 1   # 110: EVE, asked at once with the Intel tab in front, doesn't answer yet
        login(A); A.wait_for_timeout(100); gear(A); s = st(A)
        need(s['me'] == MAIN and s['setme'] == ALT, f"logged in: You is the login, the pick kept (me {s['me']}, pick {s['setme']})")
        need(s['radios'] == 0 and s['row'] and s['rowsw'] == 0 and 'Use my game location' in s['ibox'], f"logged in: no radios; the EVE tab's row, no switch ({s['radios']}, {s['row']}, {s['rowsw']}; {s['ibox'][:80]!r})")
        need('Game location:' not in s['ibox'] and 'Your EVE login is' not in s['box'], f"no \"Game location\" line, no \"not You\" warning ({s['box'][-100:]!r})")
        need(s['glsys'] == 0, f"a change of You drops the old game answer (itGl.sys {s['glsys']})")
        L['mode'] = 'ok'; on(A); A.wait_for_timeout(3000); gear(A); s = st(A)
        need(LREQ and {x['id'] for x in LREQ} == {MAIN} and 'Your Main in 8WA-Z6' in s['status'], f"Intel follows the login: requests for it, its system ({len(LREQ)}; {s['status'][:40]!r})")
        A.evaluate("() => { ssoLost(); }"); n0 = len(LREQ); A.wait_for_timeout(3000); gear(A); s = st(A)
        need(s['row'] and 'Paused: log in again' in s['ibox'] and s['me'] == MAIN and s['radios'] == 0 and len(LREQ) == n0, f"the login ended: the row stays, \"Paused: log in again\", no requests ({len(LREQ) - n0}; {s['ibox'][:80]!r})")
        login(A); A.evaluate('closeProfile(false)'); A.click('#intelSwLabel'); A.wait_for_timeout(300)
        remove(A); s = st(A)
        need(s['me'] == ALT and s['radios'] and s['checked'] == str(ALT) and not s['row'], f"Remove (the last character): the radios and the old pick back at once (me {s['me']}, checked {s['checked']})")
        L['mode'] = '429'; L['ra'] = 3; n0 = len(LREQ)   # 110: EVE is asked as soon as the login is there, the Intel tab in front
        login(A, who=(THIRD, 'Your Third')); gear(A); s = st(A)
        need(s['me'] == THIRD and s['row'] and s['radios'] == 0 and s['nolog'] == 'No Local log for Your Third: your system comes from EVE only', f"a login with no Local log: the stand-in, its line ({s['me']}; {s['nolog']!r})")
        A.evaluate("() => { it.read = false; itRender(true); }"); nl = st(A)['nolog']; A.evaluate("() => { it.read = true; itRender(true); }")
        need(nl == '', f"the folder not read yet: no \"No Local log\" line (owner at the review) ({nl!r})")
        on(A); A.wait_for_timeout(1200); s = st(A)
        need('it comes from EVE once it answers' in s['warn'], f"before EVE answers: the warning says it comes from EVE ({s['warn'][:90]!r})")
        L['mode'] = 'ok'
        try: A.wait_for_function(f"itMySys() === {SYSID['8WA-Z6']}", timeout=12000)
        except Exception: pass
        s = st(A)
        need(s['my'] == SYSID['8WA-Z6'] and 'Your Third in 8WA-Z6' in s['status'] and THIRD in {x['id'] for x in LREQ[n0:]}, f"the stand-in takes the game's system ({s['my']}; {s['status'][:40]!r})")
        A.evaluate('closeProfile(false)'); A.click('#intelSwLabel'); A.wait_for_timeout(300); prof(A); A.click('#ppSw-loc'); A.wait_for_timeout(200); gear(A); s = st(A)
        need(not s['gl'] and s['radios'] and not s['row'] and s['me'] == ALT, f"the switch off: the radios back, You the pick ({s['me']})")
        A.close(); c.close()
        return out
    r = follow_case()
    for m in r: check(False, '054: ' + m)
    check(not r, f'054: You follows the login while the switch is on (every step above; {len(r)} wrong)')
    FOLLOW_MUTANTS = [
        ('the radios still drawn while following', "return itFollowLogin() ? '' : itCharsHtml(chars);", "return itCharsHtml(chars);"),
        ('You from the pick while following', "  if(!itFollowLogin()) return it.set.me ?", "  if(true) return it.set.me ?"),
        ('no itGlReset on a change of You', "  it.alerted = new Map(); itGlReset();\n  if(!scan) itRender();", "  it.alerted = new Map();\n  if(!scan) itRender();"),
        ('no itMeSync from renderSidePanel', "  pfTry(() => itMeSync(), false);", "  0;"),
        ('the No Local log line before the folder is read', "it.me && it.me.noLog && it.read ?", "it.me && it.me.noLog ?"),
        ('the Local log wording for a stand-in', "it.me && it.me.noLog ? 'Your system isn’t known yet (it comes from EVE once it answers)'", "false ? 'Your system isn’t known yet (it comes from EVE once it answers)'"),
    ]
    e0 = len(errs)
    for name_, a, bb in FOLLOW_MUTANTS:
        if PAGE.count(a) != 1: check(False, f'054 mutant "{name_}": its text is in the page ({PAGE.count(a)})'); continue
        try: r = follow_case(PAGE.replace(a, bb, 1))
        except Exception as e: r = [f'error {str(e)[:60]}']
        check(bool(r), f'054 mutant "{name_}" fails the case ({r[:1]})')
    del errs[e0:]   # a mutant's page errors aren't the page's

    # ---- the tab without the lock; a duplicated tab ----
    c = ctx_new(); A = page(c); lreset(); login(A); gl_on(A); on(A)
    B = page(c, first=False); login(B, tab='madeUpTabId0029', tok='madeUpAccessTokenB'); B.evaluate("() => { it.set.gameLoc = true; itGlReset(); }"); B.wait_for_timeout(3000)
    toks = {x['h'].get('authorization') for x in LREQ}
    check(LREQ and st(B)['other'] and not st(B)['on'] and 'Bearer madeUpAccessTokenB' not in toks, f'the tab without the lock: no request from it ({len(LREQ)} requests, all from the running tab: {sorted(toks)})')
    A.evaluate('closeProfile(false)'); A.click('#intelSwLabel'); A.wait_for_timeout(300)
    for pg_ in (A, B): pg_.evaluate("() => switchTab('pilot')")   # 110: with Intel off EVE is asked only while the Intel (or Wormholes) tab is in front
    A.wait_for_timeout(1500); n0 = len(LREQ); A.wait_for_timeout(8000)
    check(len(LREQ) == n0, f'Intel off and another tab of the page in front: no more requests ({len(LREQ) - n0})')
    # 097: the login is this browser's: another tab reloads logged in as the same character; nothing is dropped or revoked (028's
    # duplicated-tab check went with sessionStorage)
    LOG.clear(); B.reload(); ready(B); B.wait_for_timeout(800); prof(B); sB, sA = st(B), st(A)
    srt = A.evaluate("() => chGet(%d).then(r => r && r.rt)" % MAIN)
    check(sB['who'] and sB['who']['id'] == MAIN and sA['who'] and srt == REFRESH and not any(x[0] == '/v2/oauth/revoke' for x in LOG),
          f"another tab of this browser: logged in as the same character after a reload; the first keeps it; nothing revoked ({sB['who']}, {srt})")
    A.close(); B.close(); c.close()

    # ---- the Back-button bug ----
    c = ctx_new(); pg = page(c); reset(nav=False)
    prof(pg); pg.click('#eveTab button.sso-btn'); pg.wait_for_url('https://login.eveonline.com/**', timeout=8000)
    pg.go_back(); ready(pg); pg.wait_for_timeout(400); prof(pg); s = st(pg)
    ps = pg.evaluate("window.__ps")
    check(s['btn'] and not s['checking'] and 'tvSsoPending' not in s['ss'] and (ps == 0 or "nothing changed" in s['side']),
          f"Back from EVE's page ({'from the cache' if ps else 'a fresh load'}): the EVE button, not \"Checking…\", tvSsoPending gone")
    pg.evaluate("() => { sso.leaving = Date.now(); side.msg.pilot = {text: \"Opening EVE's login…\"}; ssoSet(SSO_PENDING, JSON.stringify({verifier: 'madeUpV', state: 'madeUpS', at: Date.now()})); renderSidePanel(); window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted: true})); }")
    pg.wait_for_timeout(200); s = st(pg)
    check(s['btn'] and not s['checking'] and 'tvSsoPending' not in s['ss'] and "You came back from EVE's page without logging in, so nothing changed." in s['side'],
          f"a pageshow from the cache: the EVE button, the line, tvSsoPending gone ({s['side'][-90:]!r})")
    pg.evaluate("() => { closeProfile(); openProfile('eve'); }"); pg.wait_for_timeout(150); s = st(pg)
    check(s['btn'] and not s['checking'], 'after the profile closes and opens: still the EVE button')
    pg.evaluate("() => { sso.leaving = Date.now(); sso.from = 'eve'; sso.note = {text: \"Opening EVE's login…\"}; ssoSet(SSO_PENDING, '{}'); window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted: true})); }")
    pg.wait_for_timeout(200); prof(pg); s = st(pg)
    check("nothing changed" in s['side'] and not s['gl'] and 'tvSsoPending' not in s['ss'], f"the same for the EVE tab's Continue to EVE: its line ({s['side'][-80:]!r})")
    pg.evaluate("() => sessionStorage.setItem('tvSsoPending', JSON.stringify({verifier: 'madeUpV', state: 'madeUpS', at: Date.now(), intelWasOn: true}))")
    pg.reload(); ready(pg); s = st(pg)
    check('tvSsoPending' not in s['ss'] and not s['on'], 'a normal load drops a stale tvSsoPending (and starts nothing)')
    pg.close(); c.close()

    # ---- Intel after the trip ----
    def trip(intel_on, deny=False, perm=None, sound=False, other=None):
        reset(deny=deny); lreset()
        c = ctx_new(); pg = page(c, intel={'sound': sound, 'notify': False})
        if other: pass
        login(pg, scp=()); gl_on(pg); pg.wait_for_timeout(100)   # logged in, the location picked, its permission not held yet: it waits
        if intel_on: on(pg)
        if perm: pg.evaluate("(v) => { __tS('perm', v); }", perm)
        pg.evaluate('closeProfile(false)'); pg.eval_on_selector('#tabBtnIntel', 'b => b.click()'); go(pg); pg.wait_for_url(DEV_ORIGIN + '/**', timeout=8000); ready(pg); pg.wait_for_timeout(1500)
        return c, pg
    c, pg = trip(True); s = st(pg)
    check(s['on'] and s['gl'], f'running before the trip, Authorize: Intel runs again, the switch on ({s["on"]}, {s["gl"]})')
    c.close()
    c, pg = trip(True, deny=True); prof(pg); s = st(pg)
    check(s["on"] and s["gl"] and "(SSO-01)" in s["side"] and s["who"], f"running before, Cancel at EVE: Intel runs again, the login kept, the pick kept (032: nothing changed; the token's permissions are known again at its next renewal) ({s['on']}, {s['gl']}, {s['who']})")
    c.close()
    c, pg = trip(False); s = st(pg)
    check(not s['on'] and s['gl'], 'off before the trip: Intel stays off (the switch on)')
    c.close()
    c, pg = trip(True, sound=True); s = st(pg)
    check(s['on'] and 'Intel is running again. Click anywhere on the page to turn its sound back on.' in s['notes'], f"sound on: the \"click anywhere\" line ({s['notes'][:80]!r})")
    wk = pg.evaluate("() => { const b = document.querySelector('#itNotes .it-wake [data-it-act=\"wake\"]'); return b ? [b.textContent, getComputedStyle(b.closest('.it-wake')).borderTopStyle] : null; }")
    check(wk and wk[0] == 'Turn sound on' and wk[1] == 'solid', f'the line is the amber callout with Turn sound on (the owner: it has to stand out) {wk}')
    pg.mouse.click(5, 300); pg.wait_for_timeout(300)
    check('Click anywhere' not in st(pg)['notes'], 'gone after the first click')
    c.close()
    c, pg = trip(True, perm='prompt'); s = st(pg); r0 = pg.evaluate("__fs.reads")
    pg.evaluate('closeProfile(false)'); it_gear(pg); pg.wait_for_timeout(150); al = pg.evaluate("() => !!document.querySelector('#intelPanel [data-it-act=\"allow\"]')")   # 110: in Intel's settings (the gear, amber)
    pg.wait_for_timeout(2500)
    check(not s['on'] and al and pg.evaluate("__fs.reads") == r0, f'the folder needs a click: Allow reading, nothing read until it is pressed ({pg.evaluate("__fs.reads") - r0} reads)')
    pg.evaluate("() => { __fs.answer = 'granted'; }"); pg.evaluate('closeProfile(false)'); pg.click('#intelPanel [data-it-act="allow"]'); pg.wait_for_timeout(1500)
    check(st(pg)['on'], 'Allow reading starts Intel')
    c.close()
    # stale and foreign pending entries
    for lab, pend, ret in (('a stale pending entry', {'at': -11 * 60000, 'state': 'madeUpS1'}, 'madeUpS1'), ('a foreign one', {'at': 0, 'state': 'madeUpS2'}, 'madeUpOther')):
        reset(); c = ctx_new(); pg = page(c)
        pg.evaluate("(p) => sessionStorage.setItem('tvSsoPending', JSON.stringify({verifier: 'madeUpV', state: p.state, at: Date.now() + p.at, intelWasOn: true, from: 'loc', want: ['" + LOC + "']}))", pend)
        pg.goto(DEV_ORIGIN + f'/?code=madeUpCode0028&state={ret}'); ready(pg); pg.wait_for_timeout(1200); s = st(pg)
        check(not s['on'] and '(SSO-02)' in s['side'], f'{lab}: SSO-02, Intel stays off')
        c.close()
    # the other tab while this one is at EVE's page
    reset(nav=False); lreset(); c = ctx_new(); A = page(c); B = page(c, first=False); login(A); on(A); B.wait_for_timeout(600)
    # a message posted from pagehide may never arrive (the owner's Chrome, 2026-11-08): drop A's, so the line must come from before leaving
    # (the page's own pagehide listener runs before any added here, so the check drops what is posted while a pagehide is being handled)
    A.evaluate("() => { const f = itLockPost; itLockPost = function(m){ if(window.event && window.event.type === 'pagehide') return; return f.apply(this, arguments); }; }")
    login(A, scp=()); gl_on(A); A.evaluate('closeProfile(false)'); A.eval_on_selector('#tabBtnIntel', 'b => b.click()'); go(A); A.wait_for_url('https://login.eveonline.com/**', timeout=8000)
    B.wait_for_timeout(800); sB = st(B)
    check('Intel is paused while the other tab logs in with EVE.' in sB['notes'], f"the other tab: \"Intel is paused while the other tab logs in with EVE.\" ({sB['notes'][:80]!r})")
    # Chrome may keep A in its back/forward cache still holding the lock (the owner's Chrome): B shown again must stay "paused"
    B.evaluate("() => { const q = navigator.locks.query.bind(navigator.locks); navigator.locks.query = async () => ({held: [{name: IT_LOCK, mode: 'exclusive'}], pending: []}); return itLockCheck().then(() => { navigator.locks.query = q; }); }")
    sB = st(B)
    check('Intel is paused while the other tab logs in with EVE.' in sB['notes'], f"B shown again while A, away, still holds the lock: still paused ({sB['notes'][:80]!r})")
    S['nav'] = True; A.go_back(); ready(A); A.wait_for_timeout(800); sB = st(B)
    sA = st(A)
    check('paused' not in sB['notes'] and sA['on'] and 'Intel is on in another tab.' in sB['notes'] and "nothing changed" in (A.evaluate("() => sso.note ? sso.note.text : ''") or ''),
          f"A back without logging in (a fresh load from the Back button): Intel runs again in A, the line says nothing changed, B says it's on in another tab ({sB["notes"][:60]!r}; A on {sA["on"]}; {sA["side"][-60:]!r}; {sA["box"][-60:]!r})")
    A.close(); B.close(); c.close()

    # ---- Intel stopped reading ----
    for snd in (True, False):
        c = ctx_new(); pg = page(c, intel={'sound': snd, 'soundNear': 'chime', 'soundHere': 'klaxon'}); on(pg); pg.wait_for_timeout(2500)
        pg.evaluate("() => { __fs.beeps = 0; window.__k = []; for(const k of Object.keys(IT_SYNTH)){ const f = IT_SYNTH[k]; IT_SYNTH[k] = function(){ window.__k.push(k); return f.apply(this, arguments); }; } __fs.block = true; it.lastScan = 0; }")
        pg.wait_for_timeout(3000); pg.evaluate("() => { it.lastScan = 0; }"); pg.wait_for_timeout(3000); k = pg.evaluate("() => window.__k")
        check(k == (['triple'] if snd else []), f"Intel stopped reading, sound {'on' if snd else 'off'}: {'one Triple beep, none on the next ticks' if snd else 'no sound'} ({k})")
        c.close()
    c = ctx_new(); pg = page(c, intel={'sound': True, 'soundNear': 'triple', 'soundHere': 'chime'}); on(pg); pg.wait_for_timeout(2500)
    pg.evaluate("() => { window.__k = []; for(const k of Object.keys(IT_SYNTH)){ const f = IT_SYNTH[k]; IT_SYNTH[k] = function(){ window.__k.push(k); return f.apply(this, arguments); }; } }")
    pg.evaluate('closeProfile(false)'); pg.click('#intelSwLabel'); pg.wait_for_timeout(500)
    check(pg.evaluate("() => window.__k") == [], 'a stop by hand: no sound')
    on(pg); pg.wait_for_timeout(2500); pg.evaluate("() => { window.__k = []; __fs.block = true; it.lastScan = 0; }"); pg.wait_for_timeout(3500); k = pg.evaluate("() => window.__k")
    check(len(k) == 1 and k[0] not in ('triple', 'chime'), f"with Triple beep in use, another built-in sound: neither Near You's nor In system's ({k})")
    c.close()

    # ---- 390 px ----
    c = ctx_new(390); pg = page(c); login(pg, scp=()); gl_on(pg); prof(pg)
    hh = pg.evaluate("() => document.querySelector('#eveTab [data-sso=\"eve-go\"]').getBoundingClientRect().height"); s = st(pg)
    check(hh >= 44 and s['sw'] <= s['vw'], f'390 px: Continue to EVE {hh:.0f} px tall, no sideways scroll')
    pg.evaluate("() => { itGl.msg = {text: 'made-up (SSO-08)', err: true, again: true}; }"); gear(pg); pg.evaluate('closeProfile(false)'); pg.wait_for_timeout(150)
    hi = pg.evaluate("() => { const x = document.querySelector('#intelPanel [data-it-glbox] [data-it-act=\"gl-again\"]'); return x ? x.getBoundingClientRect().height : 0; }"); s = st(pg)
    check(s['row'] and hi >= 44 and s['sw'] <= s['vw'], f"054, 390 px: Intel's row, its Log in again {hi:.0f} px tall, no sideways scroll ({s['sw']} / {s['vw']})")
    c.close()
    check(not BAD, f'no /ship/ or /online/ request anywhere ({BAD[:2]})')
    check(not errs, f'no page errors {errs[:3]}')
    b.close()
print(f'\nFAILURES: {fails}')
sys.exit(1 if fails else 0)
