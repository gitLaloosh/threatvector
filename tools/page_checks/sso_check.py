"""Log in with EVE (v2026.11.08.1, build queue 024, SSO Phase 1; Project doc roadmap/sso-phase1-plan.md), as build queue 097 left it
(several characters, delivery 2: saved logins and the Characters tab; Project doc roadmap/characters-d2-plan.md).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/sso_check.py [index.html]   -> 'FAILURES: N' (must be 0)

Never a live login (CLAUDE.md): CCP's login is the shared stand-in, tools/page_checks/sso_standin.py (keys made per run, made-up
characters and tokens). The page is served at the dev app's address (http://localhost:8000/) and at threatvector.space by routes, so its
origin picks the Client ID as it does for real. Checks:
  * nothing saved: the profile's Characters tab opens with Add character's permission list (six, all ticked), CCP's black image
    (270 x 45) in a button, "EVE asks for 6 permissions" with an info button (side#sso: the shared close button, "saves a character in
    this browser"); the list comes before the EVE features' switches; the typed field on the Pilot tab; on a file:// copy the button is
    disabled with its title;
  * the press: the authorize address has response_type, redirect_uri (the origin + /), the origin's client_id, the S256 challenge of the
    verifier the token request sends, a state, and exactly the ticked permissions; threatvector.space uses the production Client ID;
  * the return: the code and state are gone from the address before the page asks anything (every fetch() recorded with the address at
    that moment); the token request's body; the character's row (name, "Your pilot"), the corp on the profile's card; no token in
    sessionStorage or localStorage (tvChars holds none), none in plain text in IndexedDB; the access token in memory;
  * reload: still logged in, nothing asked of CCP; a new tab: logged in too (the login is this browser's, not the tab's);
  * another tab types or clears the pilot: this tab follows, nothing revoked, no "logged out" line (097, bug 2);
  * Remove (the trash button): its confirm; revoke gets the refresh token, its hint and the Client ID; the store and the list empty;
    the pilot cleared; its line;
  * CCP's image is left as it is: hover draws an outline on the button, no filter on the image;
  * each refusal shows its code and changes nothing saved: cancelled (SSO-01), a state this tab didn't send / too old / not the pending
    one / used twice (SSO-02), metadata down, an HTML 500 from the token endpoint, an address that isn't CCP's (SSO-03), the token checks
    (SSO-04), an expired code (SSO-05); ES256 with the P-256 key logs in;
  * 1440 and 390 px: no sideways scroll; on a phone CCP's button and the trash button are at least 44 px; no page errors.
"""
import sys, os, re, json, time, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sa_mocks as M
from sso_standin import StandIn, STORE, DEV, PROD, DEV_ORIGIN, PROD_ORIGIN, ALL, OTHER, TEST_PILOT, b64u
from playwright.sync_api import sync_playwright

HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')),
                            os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
PILOT = TEST_PILOT   # sa_mocks' made-up "Test Pilot" (Example Corp, Example Alliance)
fails = []
def check(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what)
    if not ok: fails.append(what)

ST_ = StandIn()
LOG = ST_.LOG
def serve(route):
    u = route.request.url.split('?')[0].split('#')[0]
    if re.match(r'^(http://localhost:8000|https://threatvector\.space)/$', u): return route.fulfill(status=200, content_type='text/html; charset=utf-8', body=PAGE)
    return route.fulfill(status=404, body='')
# every fetch() with the address at that moment, before the page's own script runs
REC = """(() => { const f = window.fetch; window.__fl = []; window.fetch = function(u, i){ try{ window.__fl.push([String(u && u.url || u), location.search]); }catch(e){} return f.apply(this, arguments); }; })();"""

ST = """() => { const q = (s) => document.querySelector(s);
  const btn = q('#eveTab button.sso-btn'), img = btn && btn.querySelector('img'), me = q('#eveTab .sh-ch.ch-me'), dl = me && me.querySelector('[data-chc="rm"]');
  return {btn: !!btn, dis: btn ? btn.disabled : null, title: btn ? btn.title : '', img: img ? [img.naturalWidth, img.naturalHeight, img.alt, img.getBoundingClientRect().width, img.getBoundingClientRect().height] : null,
    bh: btn ? btn.getBoundingClientRect().height : 0, sub: [...document.querySelectorAll('#eveTab .sso-sub .ctx')].map(x => x.textContent),
    perms: [...document.querySelectorAll('#eveTab [data-ch-perm]')].map(c => [c.dataset.chPerm, c.checked]),
    field: !!q('#sidePilot'), fieldVal: q('#sidePilot') ? q('#sidePilot').value : null,
    me: me ? me.querySelector('.sh-nm').childNodes[0].textContent.trim() : '', tag: me && me.querySelector('.sso-tag') ? me.querySelector('.sso-tag').textContent : '',
    dl: !!dl, dlh: dl ? dl.getBoundingClientRect().height : 0, rows: [...document.querySelectorAll('#eveTab .sh-ch')].length,
    corp: q('#profileHead') ? q('#profileHead').textContent : '', msg: [...document.querySelectorAll('#profilePanel .side-msg, #eveTab .sh-done')].map(x => x.textContent).join(' | '),
    search: location.search, hash: location.hash, rec: localStorage.getItem('dscanSide'), pilot: side.rec.pilot, who: sso.who, mem: !!sso.access, fl: window.__fl || [],
    sw: document.documentElement.scrollWidth, vw: innerWidth, chip: (document.getElementById('profileBtn') || {getAttribute: () => ''}).getAttribute('aria-label') || ''}; }"""

with sync_playwright() as p:
    b = p.chromium.launch()
    errs = []
    def ctx_new(w=1440):
        c = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 1000})
        c.on('page', lambda pg: pg.on('pageerror', lambda e: errs.append(str(e))))
        c.add_init_script(REC)
        M.route(c)
        ST_.route(c)
        c.route(re.compile(r'^http://localhost:8000/.*'), serve)
        c.route(re.compile(r'^https://threatvector\.space/.*'), serve)
        return c
    def open_panel(pg):
        pg.evaluate("openProfile('eve')"); pg.wait_for_timeout(150)
    def store(pg): return pg.evaluate(STORE)
    def login(pg, scopes=None):
        ST_.login(pg, PILOT, scopes); open_panel(pg)
        return pg.evaluate(ST)

    # ---- nothing saved, a new user ----
    ST_.reset()
    c = ctx_new(); pg = c.new_page(); pg.goto(DEV_ORIGIN + '/'); pg.wait_for_timeout(500)
    open_panel(pg); s = pg.evaluate(ST)
    tabs = pg.evaluate("() => [...document.querySelectorAll('#profilePanel [role=tab]')].map(t => t.textContent.trim())")
    check(any(t.startswith('Characters') for t in tabs), f"the tab is called Characters ({tabs})")
    check(s['btn'] and not s['dis'] and s['img'] and s['img'][:3] == [270, 45, 'Log in with EVE Online'] and s['img'][3:] == [270, 45],
          f"nothing saved: CCP's black image, 270 x 45, in an enabled button {s['img']}")
    check('EVE asks for 6 permissions' in s['sub'] and s['perms'] == [[x, True] for x in ALL] and s['field'] and not s['me'],
          f"nothing saved: the permission list, all six ticked, \"EVE asks for 6 permissions\"; the typed field on the Pilot tab ({s['sub']})")
    order = pg.evaluate("() => { const a = document.querySelector('#eveTab button.sso-btn'), f = document.querySelector('#eveTab [data-sso=\"stand\"]'); return !!(a && f && (a.compareDocumentPosition(f) & Node.DOCUMENT_POSITION_FOLLOWING)); }")
    check(order, 'the Characters tab: the characters and the login first, then the EVE features (097, E1)')
    pg.click('#eveTab .sso-sub summary.info-btn'); pg.wait_for_timeout(200)
    ip = pg.evaluate("() => { const d = [...document.querySelectorAll('[role=dialog]')].find(x => x.offsetParent && /saves a character in this browser/.test(x.textContent)); return d ? [d.querySelector('button.x-close') ? 1 : 0, /Switch user/.test(d.textContent) ? 1 : 0] : null; }")
    check(ip == [1, 1], f"its info panel (side#sso): the shared close button, the saved-login text {ip}")
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    open_panel(pg); pg.hover('#eveTab button.sso-btn'); pg.wait_for_timeout(100)
    hv = pg.evaluate("() => { const b = document.querySelector('#eveTab button.sso-btn'), i = b.querySelector('img'), cb = getComputedStyle(b), ci = getComputedStyle(i); return [cb.outlineStyle, ci.filter, ci.opacity, cb.opacity]; }")
    check(hv == ['solid', 'none', '1', '1'], f"hover: an outline on the button; the image itself unaltered (no filter, full opacity) {hv}")
    pg.mouse.move(0, 0)
    LOG.clear()
    # ---- the press and the return ----
    s = login(pg, [x for x in ALL if x != 'esi-alliances.read_contacts.v1'])
    auth = ST_.hits('/v2/oauth/authorize'); tok = ST_.hits('/v2/oauth/token')
    q = auth[0][2] if auth else {}
    check(len(auth) == 1 and q.get('response_type') == 'code' and q.get('redirect_uri') == DEV_ORIGIN + '/' and q.get('client_id') == DEV
          and q.get('code_challenge_method') == 'S256' and len(q.get('state', '')) >= 20 and sorted(q.get('scope', '').split()) == sorted(x for x in ALL if x != 'esi-alliances.read_contacts.v1'),
          f"the press: response_type, redirect_uri, the dev Client ID, S256, a state, exactly the ticked permissions ({q.get('scope')})")
    f = tok[0][2] if tok else {}
    check(len(tok) == 1 and f.get('grant_type') == 'authorization_code' and f.get('code', '').startswith('madeUpCode') and f.get('client_id') == DEV
          and len(f.get('code_verifier', '')) == 43 and b64u(hashlib.sha256(f.get('code_verifier', '').encode()).digest()) == q.get('code_challenge') and 'client_secret' not in f,
          f"the token request: grant_type, code, client_id, the verifier whose S256 is the challenge, no secret {sorted(f)}")
    dirty = [x for x in s['fl'] if re.search(r'[?&](code|state)=', x[1])]
    check(not re.search(r'code|state', s['search']) and not dirty and s['fl'], f"the address cleaned before any request ({len(s['fl'])} recorded; {dirty[:2]})")
    check(s['me'] == 'Test Pilot' and s['tag'] == 'Your pilot' and s['dl'] and not s['field'] and not s['btn'] and 'Example Corp' in s['corp'],
          f"logged in: the character's row, tagged Your pilot, with its Remove; no permission list; the corp on the card {s['me'], s['tag'], s['corp'][:40]}")
    k = store(pg); rt = next(iter(ST_.grants[PILOT]['rts'])) if PILOT in ST_.grants else '??'
    check(k['list'] and [c['id'] for c in k['list']['chars']] == [PILOT] and rt not in k['ls'] and 'eyJ' not in k['ls'] and not any(x in k['ss'] for x in ('tvSsoRefresh', 'tvSsoWho', 'tvSsoPending'))
          and len(k['raw']) == 1 and k['raw'][0]['keys'] == ['ct', 'id', 'iv'] and rt not in k['raw'][0]['ct'] and 'eyJ' not in k['raw'][0]['ct'] and k['mem'],
          f"no token in sessionStorage or localStorage (tvChars holds none), none in plain text in IndexedDB; the access token in memory ({sorted(k['ss'])}, {[r['keys'] for r in k['raw']]})")
    check(s['pilot'] and s['pilot']['id'] == PILOT and 'Test Pilot' in s['chip'], f"the profile shows the pilot ({s['chip'][:40]!r})")
    # ---- reload; a new tab ----
    LOG.clear(); pg.reload(); pg.wait_for_timeout(600); open_panel(pg); s = pg.evaluate(ST)
    check(s['me'] == 'Test Pilot' and s['who'] and not LOG, f"reload: still logged in, nothing asked of CCP ({[x[0] for x in LOG]})")
    pg2 = c.new_page(); pg2.goto(DEV_ORIGIN + '/'); pg2.wait_for_timeout(500); open_panel(pg2); s2 = pg2.evaluate(ST)
    check(s2['me'] == 'Test Pilot' and s2['who'] and s2['who']['id'] == PILOT and not LOG, "a new tab: logged in too, nothing asked of CCP (the login is this browser's)")
    # ---- another tab clears the pilot (a typed pilot): this tab follows, nothing revoked (097, bug 2) ----
    LOG.clear(); pg2.evaluate("sideSetPilot('')"); pg.wait_for_timeout(700); s = pg.evaluate(ST)
    check(not s['who'] and not s['pilot'] and not ST_.hits('/v2/oauth/revoke') and 'logged out' not in s['msg'] and pg.evaluate("chList().length") == 1,
          f"another tab cleared the pilot: this tab follows (no character selected), nothing revoked, the character still saved ({s['msg'][:70]!r})")
    pg2.evaluate("chUse(%d)" % PILOT); pg.wait_for_timeout(900); s = pg.evaluate(ST)
    check(s['who'] and s['who']['id'] == PILOT and s['me'] == 'Test Pilot', "another tab picked it again: this tab follows")
    pg2.close()
    # ---- Remove ----
    open_panel(pg); pg.click(f'#eveTab [data-chc="rm"][data-id="{PILOT}"]'); pg.wait_for_timeout(150)
    cf = pg.evaluate("() => (document.querySelector('#eveTab .sh-confirm') || {}).textContent || ''")
    check('Remove Test Pilot?' in cf and 'every device' in cf, f"Remove asks first and says it logs out everywhere ({cf[:60]!r})")
    LOG.clear(); pg.click('#eveTab [data-chc="yes"]'); pg.wait_for_timeout(700); s = pg.evaluate(ST); k = store(pg)
    rv = ST_.hits('/v2/oauth/revoke')
    check(len(rv) == 1 and rv[0][1] == 'POST' and rv[0][2] == {'token_type_hint': 'refresh_token', 'token': rt, 'client_id': DEV},
          f"Remove: revoke gets the refresh token, its hint and the Client ID {rv[0][2] if rv else None}")
    check(not s['me'] and s['btn'] and s['field'] and s['pilot'] is None and json.loads(s['rec'])['pilot'] is None and k['list']['chars'] == [] and not k['raw'] and not s['mem'],
          'Remove: the stored login and the list entry go, the pilot is cleared, the permission list again')
    check('Test Pilot removed' in s['msg'], f"Remove: its line ({s['msg']!r})")
    pg.close(); c.close()

    # ---- refusals: each its code, nothing saved changes ----
    TYPED = {'pilot': {'id': 90000001, 'name': 'Test Pilot'}, 'corp': {'id': M.CORP, 'name': 'Example Corp', 'kind': 'corporation'}, 'alliance': None, 'friendly': [], 'hostile': [], 'rows': 15}
    def refused(label, code, start=None, **mode):
        ST_.reset(**mode)
        c = ctx_new(); pg = c.new_page(); pg.goto(DEV_ORIGIN + '/'); pg.wait_for_timeout(300)
        pg.evaluate("(r) => localStorage.setItem('dscanSide', JSON.stringify(r))", TYPED)
        pg.reload(); pg.wait_for_timeout(400)
        before = pg.evaluate("localStorage.getItem('dscanSide')")
        if start: pg.goto(DEV_ORIGIN + start); pg.wait_for_selector('#profilePanel .side-msg.err', timeout=8000); pg.wait_for_timeout(200)
        else:
            try: ST_.login(pg, PILOT)
            except Exception as e:   # the page left for somewhere else (an address CCP's metadata shouldn't have been trusted with)
                check(False, f"{label}: {code}; instead the page went to {pg.url[:60]!r}"); c.close(); return None
        open_panel(pg); s = pg.evaluate(ST); k = store(pg)
        ok = f'({code})' in s['msg'] and not s['me'] and s['rec'] == before and not (k['list'] or {}).get('chars') and not k['raw'] and 'tvSsoPending' not in k['ss'] and s['btn'] and not s['dis']
        check(ok, f"{label}: {code}, nothing saved changes, the button there to try again ({s['msg'][:90]!r})")
        c.close(); return s
    refused('cancelled at EVE', 'SSO-01', deny=True)
    s = refused('a state this tab did not send', 'SSO-02', start='/?code=madeUpCode0024&state=madeUpForgedState#intel') or {'search': '?', 'hash': '', 'msg': ''}
    check(s['search'] == '' and s['hash'] == '#intel', f"the foreign answer is out of the address, the hash kept ({s['search']!r}, {s['hash']!r})")
    refused('metadata down', 'SSO-03', meta='down')
    s = refused('an HTML 500 from the token endpoint', 'SSO-03', token='html500') or {'msg': ''}
    check('500' in s['msg'] and 'made-up error page' not in s['msg'], 'the HTML 500: its status, never its body')
    refused('an authorize address that is not CCP\'s', 'SSO-03', auth_ep='https://evil.example/authorize')
    refused('the code expired', 'SSO-05', token='invalid_grant')
    refused('an answer that reads like JSON but is sent as HTML', 'SSO-03', token='htmljson')
    refused('another app\'s audience', 'SSO-04', claims={'aud': ['madeUpOtherClientId', 'EVE Online']})
    refused('an audience without "EVE Online"', 'SSO-04', claims={'aud': DEV})
    refused('another issuer', 'SSO-04', claims={'iss': 'https://login.example.com'})
    refused('expired', 'SSO-04', claims={'exp': int(time.time()) - 60})
    refused('alg none', 'SSO-04', alg='none')
    refused('HS256', 'SSO-04', alg='HS256')
    refused('an unknown kid', 'SSO-04', kid='madeUpUnknownKid')
    refused('a bad signature', 'SSO-04', key=OTHER)
    refused('ES256 naming the RSA key', 'SSO-04', alg='ES256', kid='JWT-Signature-Key')
    refused('a sub that is not a character', 'SSO-04', claims={'sub': 'CORPORATION:EVE:98000001'})
    # a state too old, then another than the pending one, then used twice
    ST_.reset(nav=False)
    c = ctx_new(); pg = c.new_page(); pg.goto(DEV_ORIGIN + '/'); pg.wait_for_timeout(300)
    pg.evaluate("() => sessionStorage.setItem('tvSsoPending', JSON.stringify({verifier: 'madeUpVerifier', state: 'madeUpOldState', at: Date.now() - 11 * 60000}))")
    pg.goto(DEV_ORIGIN + '/?code=madeUpCode0024&state=madeUpOldState'); pg.wait_for_selector('#profilePanel .side-msg.err', timeout=8000); s = pg.evaluate(ST)
    check('(SSO-02)' in s['msg'] and not ST_.hits('/v2/oauth/token'), f"a state more than 10 minutes old: SSO-02, no token request ({s['msg'][:60]!r})")
    pg.evaluate("() => sessionStorage.setItem('tvSsoPending', JSON.stringify({verifier: 'madeUpVerifier', state: 'madeUpThisTabState', at: Date.now()}))")
    LOG.clear(); pg.goto(DEV_ORIGIN + '/?code=madeUpCode0024&state=madeUpOtherState'); pg.wait_for_selector('#profilePanel .side-msg.err', timeout=8000); s = pg.evaluate(ST)
    check('(SSO-02)' in s['msg'] and not ST_.hits('/v2/oauth/token'), f"a state other than the one this tab sent (one is pending): SSO-02, no token request ({s['msg'][:60]!r})")
    pg.evaluate("() => sessionStorage.setItem('tvSsoPending', JSON.stringify({verifier: 'madeUpVerifier', state: 'madeUpOnceState', at: Date.now()}))")
    LOG.clear(); pg.goto(DEV_ORIGIN + '/?code=madeUpCode0024&state=madeUpOnceState'); pg.wait_for_timeout(1200)
    pg.goto(DEV_ORIGIN + '/?code=madeUpCode0024&state=madeUpOnceState'); pg.wait_for_selector('#profilePanel .side-msg.err', timeout=8000); s = pg.evaluate(ST)
    check('(SSO-02)' in s['msg'] and len(ST_.hits('/v2/oauth/token')) == 1, f"a state used twice: SSO-02 the second time ({len(ST_.hits('/v2/oauth/token'))} token requests)")
    c.close()
    # ES256 with the P-256 key logs in
    ST_.reset(alg='ES256', kid='madeUpEcKey')
    c = ctx_new(); pg = c.new_page(); pg.goto(DEV_ORIGIN + '/'); pg.wait_for_timeout(300); s = login(pg)
    check(s['me'] == 'Test Pilot', 'ES256 with the P-256 key: logged in'); c.close()

    # ---- threatvector.space: the production app ----
    ST_.reset(nav=False)
    c = ctx_new(); pg = c.new_page(); pg.goto(PROD_ORIGIN + '/'); pg.wait_for_timeout(300); open_panel(pg); pg.click('#eveTab button.sso-btn'); pg.wait_for_timeout(1500)
    auth = ST_.hits('/v2/oauth/authorize'); q = auth[0][2] if auth else {}
    check(q.get('client_id') == PROD and q.get('redirect_uri') == PROD_ORIGIN + '/', f"threatvector.space: the production Client ID and callback ({q.get('client_id')}, {q.get('redirect_uri')})")
    c.close()
    # ---- a file:// copy ----
    c = ctx_new(); pg = c.new_page(); pg.goto('file://' + HTML); pg.wait_for_timeout(400); open_panel(pg); s = pg.evaluate(ST)
    check(s['btn'] and s['dis'] and s['title'] == 'EVE login works only on threatvector.space' and s['field'], f"a file:// copy: the button disabled with its title ({s['title']!r})")
    c.close()
    # ---- widths ----
    for w in (1440, 390):
        ST_.reset(); c = ctx_new(w); pg = c.new_page(); pg.goto(DEV_ORIGIN + '/'); pg.wait_for_timeout(300); open_panel(pg); s0 = pg.evaluate(ST); s = login(pg)
        big = w > 600 or (s0['bh'] >= 44 and s['dlh'] >= 44)
        check(s['me'] == 'Test Pilot' and s0['sw'] <= s0['vw'] and s['sw'] <= s['vw'] and big, f"{w} px: no sideways scroll; on a phone CCP's button {s0['bh']:.0f} px and the trash button {s['dlh']:.0f} px tall")
        c.close()
    check(not errs, f'no page errors {errs[:3]}')
    b.close()
print(f'\nFAILURES: {len(fails)}')
sys.exit(1 if fails else 0)
