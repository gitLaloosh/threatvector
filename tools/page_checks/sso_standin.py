"""One stand-in for CCP's login, for every login check (build queue 097, "delivery 0"; Project doc roadmap/characters-d2-plan.md section 11).

Never a live login (CLAUDE.md): login.eveonline.com is answered here, with made-up metadata, a JWKS of keys made for this run (an RSA key
and a P-256 key), tokens signed in the check, and several made-up characters. It behaves as the owner's hand tests of 2026-12-12 showed
on the production app (plan section 3):
  * a renewal returns the SAME refresh token by default (hand test 1); `rotate=True` returns a new one each time, so the page's "a new
    refresh token is stored first" path stays tested (CCP's docs: "may not be the same");
  * a second login of a character doesn't end the first (hand test 2, step 3): each login adds a refresh token to that character's grant;
  * a revoke ends EVERY token of that character's grant, and its renewals then answer 400 invalid_grant "Invalid refresh token. Character
    grant missing/expired." (hand test 2, steps 5 and 6);
  * renewals are counted per character (the Web Lock's check) and every revoke is recorded.
Use:
    from sso_standin import StandIn, DEV, PROD, DEV_ORIGIN, PROD_ORIGIN
    st = StandIn(); st.route(ctx)           # in a Playwright context, before the page loads
    st.reset(pick=MK_B)                    # the character EVE's page "picks" on the next trip
    st.login(pg, MK_B, scopes)             # Add character, end to end (the permission list, CCP's button, the trip, the return)
    st.seed(pg, MK_A)                      # an old (before 097) tab login in sessionStorage, then a reload: the migration path
Modes for refusals (reset(...)): meta='down', token='html500' | 'htmljson' | 'invalid_grant', deny=True, claims={...}, alg, kid, key,
auth_ep, nav=False (the authorize page doesn't send the browser back). hold='refresh_token' | 'authorization_code' (with hold_n, default 1):
the next answers of that kind wait until release(), so a check can force two tabs renewing at once or a call made during the return.
"""
import json, time, base64, hashlib, hmac, re, urllib.parse
from cryptography.hazmat.primitives.asymmetric import rsa, ec, padding, utils
from cryptography.hazmat.primitives import hashes

DEV, PROD = '659bdd63a604458e95c419de3373fdc3', 'eff6eec96b2e44cbb6a594f5e160a2e1'   # the page's public Client IDs (SSO_APPS)
DEV_ORIGIN, PROD_ORIGIN = 'http://localhost:8000', 'https://threatvector.space'
HOST = 'https://login.eveonline.com'
REVOKED = 'Invalid refresh token. Character grant missing/expired.'   # CCP's words for a revoked grant (the owner's hand test 2, 2026-12-12)
LOC, ON, SHIP = 'esi-location.read_location.v1', 'esi-location.read_online.v1', 'esi-location.read_ship_type.v1'
SC, SA, WP = 'esi-corporations.read_contacts.v1', 'esi-alliances.read_contacts.v1', 'esi-ui.write_waypoint.v1'
ALL = [ON, LOC, SHIP, SC, SA, WP]   # the page's CH_PERMS, in its order
# made-up characters: sa_mocks' "Test Pilot" (Example Corp, Example Alliance) and Mk ones
TEST_PILOT, MK_A, MK_B, MK_C, MK_D = 90000001, 91000002, 91000003, 91000004, 91000005
CHARS = {TEST_PILOT: 'Test Pilot', MK_A: 'Mk Alpha', MK_B: 'Mk Bravo', MK_C: 'Mk Charlie', MK_D: 'Mk Delta'}

# ---- keys made for this run (never a real key) ----
RSA = rsa.generate_private_key(public_exponent=65537, key_size=2048)
EC = ec.generate_private_key(ec.SECP256R1())
OTHER = rsa.generate_private_key(public_exponent=65537, key_size=2048)   # signs a "bad signature" token
b64u = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()
def int_b64u(n, size=None): return b64u(n.to_bytes(size or (n.bit_length() + 7) // 8, 'big'))
_rn, _en = RSA.public_key().public_numbers(), EC.public_key().public_numbers()
JWKS = {'keys': [{'kty': 'RSA', 'alg': 'RS256', 'kid': 'JWT-Signature-Key', 'use': 'sig', 'n': int_b64u(_rn.n), 'e': int_b64u(_rn.e)},
                 {'kty': 'EC', 'alg': 'ES256', 'kid': 'madeUpEcKey', 'use': 'sig', 'crv': 'P-256', 'x': int_b64u(_en.x, 32), 'y': int_b64u(_en.y, 32)}]}


def jwt(claims, alg='RS256', kid='JWT-Signature-Key', key=None):
    head = b64u(json.dumps({'alg': alg, 'kid': kid, 'typ': 'JWT'}).encode()); body = b64u(json.dumps(claims).encode())
    data = (head + '.' + body).encode()
    if alg == 'none': return head + '.' + body + '.'
    if alg == 'HS256': return head + '.' + body + '.' + b64u(hmac.new(b'madeUpSecret', data, hashlib.sha256).digest())
    if alg == 'RS256': sig = (key or RSA).sign(data, padding.PKCS1v15(), hashes.SHA256())
    else:
        r, s = utils.decode_dss_signature((key or EC).sign(data, ec.ECDSA(hashes.SHA256()))); sig = r.to_bytes(32, 'big') + s.to_bytes(32, 'big')
    return head + '.' + body + '.' + b64u(sig)


def claims(cid, char, name, scopes=(), life=1200, **o):
    c = {'scp': list(scopes) if len(scopes) != 1 else scopes[0], 'jti': 'madeUpJti', 'kid': 'JWT-Signature-Key', 'sub': f'CHARACTER:EVE:{char}', 'azp': cid,
         'tenant': 'tranquility', 'tier': 'live', 'region': 'world', 'aud': [cid, 'EVE Online'], 'name': name, 'owner': 'madeUpOwnerHash=',
         'exp': int(time.time()) + life, 'iat': int(time.time()), 'iss': HOST}
    if not scopes: c.pop('scp')
    c.update(o); return {k: v for k, v in c.items() if v is not None}


class StandIn:
    def __init__(self, chars=None):
        self.chars = dict(CHARS if chars is None else chars)
        self.reset()

    def reset(self, **o):
        """A new round: nothing logged, no grants, the modes given (see the module's docstring)."""
        self.LOG = []          # (path, method, form or query)
        self.S = {'meta': 'ok', 'token': 'ok', 'deny': False, 'claims': {}, 'alg': 'RS256', 'kid': 'JWT-Signature-Key', 'key': None,
                  'auth_ep': None, 'nav': True, 'pick': TEST_PILOT, 'rotate': False, 'life': 1200, 'hold': None, 'hold_n': 1}
        self.S.update(o)
        self.grants = {}       # character -> {'alive': bool, 'scp': [scopes], 'rts': {refresh tokens}}
        self.codes = {}        # code -> (character, scopes, challenge)
        self.renewals = {}     # character -> renewals answered (the lock's check)
        self.revokes = []      # (token, character or None)
        self.held = []         # answers held back (hold=...), answered by release()
        self.n = 0

    def release(self):
        """Answer every held request, in the order they came."""
        self.S['hold'] = None
        h, self.held = self.held, []
        for f in h: f()
        return len(h)

    def set(self, **o): self.S.update(o)

    def grant(self, char, rt, scopes=()):
        """A grant as if logged in earlier (seed and checks that start logged in): its refresh token, its permissions."""
        g = self.grants.setdefault(char, {'alive': True, 'scp': list(scopes), 'rts': set()})
        g['alive'] = True; g['rts'].add(rt); g['scp'] = list(scopes) or g['scp']
        return rt

    def end(self, char):
        """EVE ends the character's grant elsewhere (another browser's revoke, removing the app on EVE's site)."""
        if char in self.grants: self.grants[char]['alive'] = False

    def owner(self, rt): return next((c for c, g in self.grants.items() if rt in g['rts']), None)

    def hits(self, path): return [x for x in self.LOG if x[0] == path]

    def route(self, ctx): ctx.route('https://api.eve-scout.com/**', lambda r: r.abort()); ctx.route(re.compile(r'https://login\.eveonline\.com/.*'), self.handle)

    def _tok(self, cid, char, scopes):
        return jwt(claims(cid, char, self.chars.get(char, f'Mk Pilot {char}'), scopes, self.S['life'], **self.S['claims']), self.S['alg'], self.S['kid'], self.S['key'])

    def handle(self, route):
        req = route.request; u = urllib.parse.urlsplit(req.url); path = u.path; S = self.S
        form = dict(urllib.parse.parse_qsl(req.post_data or '')) if req.method == 'POST' else dict(urllib.parse.parse_qsl(u.query))
        self.LOG.append((path, req.method, form))
        j = lambda o, st=200: route.fulfill(status=st, content_type='application/json; charset=utf-8', headers={'access-control-allow-origin': '*'}, body=json.dumps(o))
        if path == '/.well-known/oauth-authorization-server':
            if S['meta'] == 'down': return route.fulfill(status=503, content_type='text/html', body='<html><body>made-up outage</body></html>')
            return j({'issuer': HOST, 'authorization_endpoint': S['auth_ep'] or HOST + '/v2/oauth/authorize', 'token_endpoint': HOST + '/v2/oauth/token',
                      'jwks_uri': HOST + '/oauth/jwks', 'revocation_endpoint': HOST + '/v2/oauth/revoke', 'response_types_supported': ['code', 'token'],
                      'code_challenge_methods_supported': ['S256']})
        if path == '/oauth/jwks': return j(JWKS)
        if path == '/v2/oauth/authorize':
            self.n += 1; code = f'madeUpCode{self.n:04d}'
            self.codes[code] = (S['pick'], form.get('scope', '').split(), form.get('code_challenge'))
            if not S['nav']: return route.fulfill(status=200, content_type='text/html', body='<p>made-up authorize page</p>')
            back = form.get('redirect_uri', '') + '?' + urllib.parse.urlencode({'error': 'access_denied', 'state': form.get('state', '')} if S['deny'] else {'code': code, 'state': form.get('state', '')})
            # EVE's page sends the browser back (a 302 from a route isn't followed for a page, so the stand-in's page does it)
            return route.fulfill(status=200, content_type='text/html', body=f'<!doctype html><script>location.replace({json.dumps(back)})</script>')
        if path == '/v2/oauth/token':
            if S['token'] == 'html500': return route.fulfill(status=500, content_type='text/html', body='<html><body>made-up error page</body></html>')
            if S['token'] == 'htmljson': return route.fulfill(status=400, content_type='text/html', body=json.dumps({'error': 'invalid_grant'}))   # JSON words, not JSON
            if S['token'] == 'invalid_grant': return j({'error': 'invalid_grant', 'error_description': 'made-up: code expired'}, 400)
            if S['hold'] and S['hold'] == form.get('grant_type') and S['hold_n'] > 0:   # answered later, by release()
                S['hold_n'] -= 1; self.LOG.pop(); self.held.append(lambda: self.handle(route)); return
            cid = form.get('client_id')
            if form.get('grant_type') == 'refresh_token':
                rt = form.get('refresh_token', ''); char = self.owner(rt)
                if char is None or not self.grants[char]['alive']: return j({'error': 'invalid_grant', 'error_description': REVOKED}, 400)
                self.renewals[char] = self.renewals.get(char, 0) + 1
                g = self.grants[char]
                if S['rotate']: self.n += 1; rt = f'madeUpRotated{char}x{self.n:04d}'; g['rts'].add(rt)
                return j({'access_token': self._tok(cid, char, g['scp']), 'expires_in': 1199, 'token_type': 'Bearer', 'refresh_token': rt})
            code = form.get('code', '')
            if code not in self.codes: return j({'error': 'invalid_grant', 'error_description': 'made-up: unknown code'}, 400)
            char, scopes, challenge = self.codes.pop(code)
            if b64u(hashlib.sha256(form.get('code_verifier', '').encode()).digest()) != challenge: return j({'error': 'invalid_grant', 'error_description': 'made-up: verifier mismatch'}, 400)
            self.n += 1; rt = f'madeUpRefresh{char}x{self.n:04d}'
            g = self.grants.setdefault(char, {'alive': True, 'scp': [], 'rts': set()})
            g['alive'] = True; g['scp'] = scopes; g['rts'].add(rt)   # a login asks for these; EVE gives a later login only what it asks for
            return j({'access_token': self._tok(cid, char, scopes), 'expires_in': 1199, 'token_type': 'Bearer', 'refresh_token': rt})
        if path == '/v2/oauth/revoke':
            tok = form.get('token', ''); char = self.owner(tok)
            self.revokes.append((tok, char))
            if char is not None: self.grants[char]['alive'] = False   # a revoke ends every token of the grant (hand test 2)
            return route.fulfill(status=200, body='')
        return j({'error': 'not in the stand-in'}, 404)

    # ---- the page's side ----
    def login(self, pg, char, scopes=None, wait=8000):
        """Add character, end to end: the profile's Characters tab, the permission list (ticked as `scopes`, all by default), CCP's
        button, EVE's page picking `char`, the return. Answers what the page says afterwards (its note or error line)."""
        self.S['pick'] = char
        pg.evaluate("openProfile('eve')"); pg.wait_for_timeout(150)
        if not pg.query_selector('#eveTab [data-sso="add-go"]'):
            pg.click('#eveTab .ch-bar [data-sso="add"]'); pg.wait_for_timeout(150)
        want = ALL if scopes is None else list(scopes)
        for s in ALL:
            box = pg.query_selector(f'#eveTab [data-ch-perm="{s}"]')
            if box and box.is_checked() != (s in want): box.click(); pg.wait_for_timeout(30)
        pg.click('#eveTab [data-sso="add-go"]')
        js = f"() => typeof chOf === 'function' && !sso.starting && !sso.leaving && ((chOf({int(char)}) && !sso.busy && !sso.retP) || !!document.querySelector('#profilePanel .side-msg.err'))"
        for _ in range(wait // 100):   # two loads (EVE's page, then back): poll, a load may replace the page under an evaluate
            pg.wait_for_timeout(100)
            try:
                if pg.url.startswith(('http://localhost:8000/', 'https://threatvector.space/')) and pg.evaluate(js): break
            except Exception: pass
        pg.wait_for_timeout(300)
        return pg.evaluate("() => [...document.querySelectorAll('#eveTab .sh-done, #profilePanel .side-msg')].map(x => x.textContent).join(' | ')")

    def seed(self, pg, char, scopes=(), rt=None, reload=True):
        """An old (before 097) tab login: tvSsoWho and tvSsoRefresh in sessionStorage and Your pilot set to it, then a reload (the migration)."""
        rt = self.grant(char, rt or f'madeUpOldRefresh{char}', scopes)
        name = self.chars.get(char, f'Mk Pilot {char}')
        pg.evaluate("([id, nm, rt]) => { sessionStorage.setItem('tvSsoWho', JSON.stringify({id, name: nm})); sessionStorage.setItem('tvSsoRefresh', rt);"
                    " sessionStorage.setItem('tvSsoTab', 'madeUpOldTab'); const r = JSON.parse(localStorage.getItem('dscanSide') || 'null') || {friendly: [], hostile: [], rows: 15};"
                    " r.pilot = {id, name: nm}; localStorage.setItem('dscanSide', JSON.stringify(r)); }", [char, name, rt])
        if reload: pg.reload(); pg.wait_for_timeout(500)
        return rt

    def remove(self, pg, char):
        """The trash button on the character's row, then Remove and revoke."""
        pg.evaluate("openProfile('eve')"); pg.wait_for_timeout(100)
        pg.click(f'#eveTab [data-chc="rm"][data-id="{int(char)}"]'); pg.wait_for_timeout(100)
        pg.click('#eveTab [data-chc="yes"]'); pg.wait_for_timeout(500)


# What the page keeps: the token-free list, the raw IndexedDB records (as text, to look for a token in plain sight), sessionStorage
STORE = """async () => {
  let ls = ''; try{ for(let i = 0; i < localStorage.length; i++) ls += localStorage.key(i) + '=' + (localStorage.getItem(localStorage.key(i)) || '') + '\\n'; }catch(e){}
  let ss = {}; try{ for(let i = 0; i < sessionStorage.length; i++) ss[sessionStorage.key(i)] = sessionStorage.getItem(sessionStorage.key(i)); }catch(e){}
  let raw = [];
  try{
    raw = await new Promise((res) => { const r = indexedDB.open('tv-logins'); r.onerror = () => res([]);
      r.onupgradeneeded = () => { r.transaction.abort(); res([]); };
      r.onsuccess = () => { const d = r.result; if(!d.objectStoreNames.contains('chars')){ d.close(); return res([]); }
        const q = d.transaction('chars', 'readonly').objectStore('chars').getAll(); q.onsuccess = () => { d.close(); res(q.result); }; q.onerror = () => { d.close(); res([]); }; }; });
  }catch(e){ raw = []; }
  const txt = (b) => { try{ return new TextDecoder('latin1').decode(b); }catch(e){ return String(b); } };
  return {list: (() => { try{ return JSON.parse(localStorage.getItem('tvChars') || 'null'); }catch(e){ return null; } })(), ls, ss,
    raw: raw.map(x => ({keys: Object.keys(x).sort(), id: x.id, ct: x.ct ? txt(x.ct) : '', json: JSON.stringify(x)})),
    who: sso.who, lost: sso.lost, mem: !!sso.access, pilot: side.rec.pilot};
}"""
