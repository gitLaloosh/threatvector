"""Shared wormhole maps, the page side (build queue 090, delivery 1b; Project doc roadmap/shared-maps-1b-plan.md section 11, mockup
Claude outputs/shared_maps_mockup.html). The owner: "Kept apart, switch between them (Recommended)", "EVE login + access lists (Recommended)",
"Read-only until back (Recommended)", "Local logs now, logins later (Recommended)", and at the build review "Yes, one gated path (Recommended)",
"Every Local-log character (Recommended)", "Remember it here (Recommended)".

    python3 -I tools/page_checks/shared_map_check.py [index.html]   -> 'FAILURES: N' (must be 0)

The map server is the real one: server/worker.mjs run by node (tools/page_checks/shared_map_bridge.mjs) with the stand-ins its own tests use
(Durable Objects on node:sqlite, CCP's login and ESI answered with keys made for this run). The page is served at the dev address
(http://localhost:8000/), so it talks to the test server's address, and Playwright's routes hand its requests and its WebSocket to the bridge.
Never a live call; made-up characters (9001-9004, "Mk Pilot …") and made-up corporations. Several pages are several members of one map.
Checks (the plan's numbers):
  8  the map's top left: your own map "Your map" and Private, no panel; Maps lists your maps and marks the one in front; New and Join are the
     header's icons, each opening and closing its field; a new map is live (the dot), who's on (faces) opens its panel titled with its name;
     the share icon copies the invite link (a tick, a screen-reader line); ⋯ holds Leave for everyone, Remove all and Delete for Admins, each
     asking first with a .mys-danger button named for it; Restore after Remove all; a map left isn't offered again until its link is opened;
  1  kept apart: edits on a shared map leave tvWhChain, tvWhMarks, tvWhSigs and tvWhEnds byte for byte; back on your own map everything's there;
  2  ops: add systems and a connection, its mass, statics set then cleared, a status, a tag, a note, a lock with its place, a Ctrl+V scan, a
     removal: sys+, link+, link {mass}, sys {statics: ''}, sys {st}, sys {tag}, sys {notes}, pos {at, lock}, sig, sys-; the server's copy then
     equals the page's; on your own map nothing is sent;
  3  incoming: another member's changes are drawn on the next message; a bad op (an unknown field, a system outside the map's ranges) is
     dropped with nothing drawn;
  4  read-only: as a Viewer and offline every edit (a save, Ctrl+V, Ctrl+Z) is refused with its line, the map put back, nothing sent;
  5  reconnect: waits grow and spread (2 s, 4 s ±30%); hello carries the last seq; what changed meanwhile arrives; 4003 shows its reason;
     4004 takes the map off Maps with its line;
  6  Your characters (the profile's EVE tab): a Track switch per Local-log character; the login marked, with ×; × and Revoke all ask first,
     Cancel changes nothing, yes revokes at CCP (the refresh token sent to the stand-in revoke) and stops tracking, and a `here` goes without
     them; EVE's authorized-apps link; a tracked character's jump goes, as ops, to the shared map and, with Record jumps on my own map too on (build queue 113;
     off: own_map_recording_check.py), to your own; switched off nothing;
     two characters never link each other's systems;
  7  access: Add members by exact name with its role (Enter adds; a corporation refused as Admin or Manager, saying why; the new entry picked
     and confirmed); a Manager offered three roles; a click picks, Ctrl+click adds, Shift+click a range, Ctrl+A all, Esc lets go; picked then
     a role sets it; a drag onto a role sets it; Members see only the line;
  8a pilots in a system: a `here` draws the count, the hover lists them with the canvas's own title emptied, the System panel lists them;
  9  1440 and 390 px: no sideways scroll, 44 px targets at the top left, in Maps and in the map's panel on a phone; no page errors;
  -  the token goes only to /auth; every other request carries a ticket;
  -  mutants: the save guard gone (tvWhChain written), a Viewer's edit sent, an emptied field not sent, Ctrl+V sending while read-only, the
     token sent to /maps/mine, two characters sharing a last system: each fails it.
  092 online pilots: 8b here keeps on/at; online only by default (Pilots here, the hover), Wormholes settings › Pilots › Show logged-off
     pilots shows all, online first, dimmed with their word, "N pilots · M online", kept after a reload; 6 what goes out (online within 5 minutes,
     stale or unknown without on, logged off not at all), the server passing on/at back, the hidden-tab online check (D3), your own map
     following the setting; mutants for each.
  094 the access list's Add (Project doc roadmap/acl-lookup-plan.md; the owner: "need suggestive text or a lookup so you can make sure the name
     you're about to submit is actually the person or org that you actually want to add", "pilots added to access lists need to include their
     corp/alliance as well to avoid mistakes"): acl_cases, the plan's cases 1-11 (a lookup only after typing stops, once a name; who it is shown
     first, one match picked, two none; typing on clears it; a late answer dropped; already on the list; no match; every row's corp and alliance,
     the kind word when the lookup fails; the search by corp and alliance; nothing new on the socket; 390 px), with their own mutants.
  095 life's seven values and when it was set (Project doc roadmap/conn-menu-plan.md, D9, D10, D14, D16; the owner: "Translate for old tabs
     (Recommended)"): life_cases (--life-only): another member gets life and its time; a page still on proto 1 (today's page, made from this
     one: SH_PROTO 1, its strict reader, its three life values) keeps every connection, reads the new values rounded up and no time; its edits
     leave life alone, its life clears the time for everyone; the new page reads arrivals leniently; with their own mutants.
  108 who's on counts who EVE says is online (Project doc roadmap/sh-online-count-plan.md section 9; the owner: "show N online, N offline"):
     on_cases (--on-only), the plan's cases 1-8: "3 online, 6 offline" (short "3 on · 6 off" at 390 px, one form shown), online faces first
     and the rest dimmed, a zero offline left out and a zero online kept, the unknown named under Offline (D9's wording), Online and Offline
     rows, the Maps list's row, Viewer and not connected unchanged, a here message alone repaints; with their own mutants.
"""
import sys, os, re, json, time, subprocess, threading, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(ROOT, 'index.html')))
from playwright.sync_api import sync_playwright

fails = 0
def check(ok, msg):
    global fails
    print(('ok   ' if ok else 'FAIL ') + msg, flush=True)
    if not ok: fails += 1

HOST_RX = re.compile(r'^https://threatvector-maps-test\.threatvector\.workers\.dev/.*')
WSS_RX = re.compile(r'^wss://threatvector-maps-test\.threatvector\.workers\.dev/.*')
A, B, C, D = 9001, 9002, 9003, 9004   # made-up characters (the bridge's tokens say "Mk Pilot <id>"); A may make maps
CORP_B = 98000001
# 094: made-up corporations and an alliance for the rows' second line, a name a character and a corporation share, and a slow one
CORP_N, CORP_T, ALLY, TWIN, SLOW = 98000002, 98000003, 99000001, 9005, 9006
CORPS = {CORP_B: ('Mk Example Corp', 'MKEX', ALLY), CORP_N: ('Mk Lone Corp', 'MKLN', 0), CORP_T: ('Mk Twin', 'TWIN', ALLY)}
ALLYS = {ALLY: ('Mk Example Alliance', 'MKAL')}
CHAR_CORP = {A: CORP_B, B: CORP_B, C: CORP_N, D: CORP_B, TWIN: CORP_N, SLOW: CORP_B}
ESI_IDS = []          # the names each /universe/ids/ asked for
AFF_FAIL = [False]    # the affiliation lookup answers 500

class Bridge:
    """The real Worker under node; the page's requests and sockets go to it, its answers and messages come back."""
    def __init__(self):
        self.p = subprocess.Popen(['node', os.path.join(HERE, 'shared_map_bridge.mjs')], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, cwd=ROOT)
        self.ws, self.sid, self.sent, self.http, self.refuse, self.dead = {}, 0, [], [], False, False
    def call(self, q):
        if self.dead: return {}
        self.p.stdin.write(json.dumps(q) + '\n'); self.p.stdin.flush(); a = json.loads(self.p.stdout.readline())
        if a.get('err'): print('bridge: ' + a['err'][:300], flush=True)
        for o in a.get('out', []):
            w = self.ws.get(o['sid'])
            if not w or w.get('closed'): continue
            try:
                if 'msg' in o: w['route'].send(json.dumps(o['msg']))
                else: w['closed'] = True; w['route'].close(code=o['close'][0], reason=o['close'][1])
            except Exception: pass
        return a
    def token(self, char): return self.call({'c': 'token', 'char': char})['token']
    def state(self, mid): return self.call({'c': 'state', 'id': mid})
    def stop(self):
        self.dead = True
        try: self.p.kill()
        except Exception: pass

BR = None
def on_http(route):
    r = route.request; path = urllib.parse.urlparse(r.url).path; body = r.post_data or ''
    if r.method != 'OPTIONS': BR.http.append((path, body))
    if BR.refuse and r.method != 'OPTIONS': return route.fulfill(status=503, headers={'access-control-allow-origin': 'http://localhost:8000'}, body='')   # the server down
    a = BR.call({'c': 'http', 'method': r.method, 'path': path, 'body': body})
    route.fulfill(status=a.get('status', 500), headers=a.get('headers', {}), body=a.get('body', ''))
def on_ws(ws):
    path = urllib.parse.urlparse(ws.url).path; BR.sid += 1; sid = BR.sid
    rec = {'route': ws, 'path': path, 'closed': False}; BR.ws[sid] = rec
    def msg(m):
        m = m if isinstance(m, str) else m.decode()
        try: BR.sent.append((sid, json.loads(m)))
        except Exception: BR.sent.append((sid, m))
        BR.call({'c': 'msg', 'sid': sid, 'data': m})
    ws.on_message(msg)   # LESSON #193. no on_close: a handler there takes over finishing the page's close, and Playwright's sync close inside it stalls the other sockets' messages
    a = BR.call({'c': 'open', 'sid': sid, 'path': path})
    if a.get('status') != 101: rec['closed'] = True; ws.close(code=1011, reason='refused')

PAGE_SRC = open(HTML, encoding='utf-8').read()
PAGE = [PAGE_SRC]
def serve(route): route.fulfill(status=200, content_type='text/html; charset=utf-8', body=PAGE[0])
SYS_NAMES = {30000142: 'Jita', 30002187: 'Amarr'}
ESI_NAMES = {'Mk Pilot 9002': ('characters', B), 'Mk Pilot 9003': ('characters', C), 'Mk Pilot 9004': ('characters', D), 'Mk Example Corp': ('corporations', CORP_B),
             'Mk Lone Corp': ('corporations', CORP_N), 'Mk Example Alliance': ('alliances', ALLY), 'Mk Slow': ('characters', SLOW)}
ESI_TWINS = {'Mk Twin': [('characters', TWIN), ('corporations', CORP_T)]}   # 094: one name, a character and a corporation
def esi(route):
    u = route.request.url
    J = lambda st, body: route.fulfill(status=st, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(body))
    if '/universe/ids' in u:
        names = json.loads(route.request.post_data or '[]'); out = {}; ESI_IDS.append(names)
        low = {k.lower(): [v] for k, v in ESI_NAMES.items()}; low.update({k.lower(): v for k, v in ESI_TWINS.items()})
        for n in names:   # case-blind, answering with the name's own capitals
            for k, i in low.get(n.lower(), []):
                nm = next(x for x in list(ESI_NAMES) + list(ESI_TWINS) if x.lower() == n.lower()); out.setdefault(k, []).append({'id': i, 'name': nm})
        return J(200, out)
    if '/characters/affiliation/' in u:
        if AFF_FAIL[0]: return J(500, {'error': 'made-up failure'})
        ids = json.loads(route.request.post_data or '[]')
        return J(200, [{'character_id': i, 'corporation_id': CHAR_CORP.get(i, CORP_N), **({'alliance_id': CORPS[CHAR_CORP.get(i, CORP_N)][2]} if CORPS[CHAR_CORP.get(i, CORP_N)][2] else {})} for i in ids])
    m = re.search(r'/corporations/(\d+)/\?', u)
    if m and int(m.group(1)) in CORPS:
        n, t, al = CORPS[int(m.group(1))]; return J(200, {'name': n, 'ticker': t, 'member_count': 3, **({'alliance_id': al} if al else {})})
    m = re.search(r'/alliances/(\d+)/\?', u)
    if m and int(m.group(1)) in ALLYS:
        n, t = ALLYS[int(m.group(1))]; return J(200, {'name': n, 'ticker': t})
    if '/universe/names' in u:
        ids = json.loads(route.request.post_data or '[]'); inv = {i: (k, n) for n, (k, i) in ESI_NAMES.items()}
        inv.update({TWIN: ('characters', 'Mk Twin'), CORP_T: ('corporations', 'Mk Twin')})
        def one(i):
            if i in inv: return {'id': i, 'name': inv[i][1], 'category': {'characters': 'character', 'corporations': 'corporation', 'alliances': 'alliance'}[inv[i][0]]}
            if 30000000 <= i < 31000000: return {'id': i, 'name': SYS_NAMES.get(i, f'Mk-{i}'), 'category': 'solar_system'}   # k-space: two real names, the rest made up
            return {'id': i, 'name': f'Mk Pilot {i}', 'category': 'character'}
        body = [one(i) for i in ids]
        return route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(body))
    if '/status/' in u:
        return route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body='{"players": 1, "server_version": "1"}')
    route.fulfill(status=404, headers={'access-control-allow-origin': '*'}, body='{}')

# a made-up Chatlogs folder (UTF-16 as EVE writes it), as intel_check.py's
FS = r"""(() => {
  const files = {}; window.__fs = {files};
  const enc = (t) => { const a = new Uint8Array(t.length * 2); for(let i = 0; i < t.length; i++){ const c = t.charCodeAt(i); a[2 * i] = c & 255; a[2 * i + 1] = c >> 8; } return a; };
  __fs.write = (name, text) => { const old = files[name] ? files[name].bytes : new Uint8Array(0), add = enc(text), b = new Uint8Array(old.length + add.length); b.set(old); b.set(add, old.length); files[name] = {bytes: b, mtime: Date.now()}; };
  class FH { constructor(n){ this.kind = 'file'; this.name = n; } async getFile(){ const f = files[this.name]; return new File([f.bytes], this.name, {lastModified: f.mtime}); } }
  __fs.dir = {kind: 'directory', name: 'Chatlogs', async *entries(){ for(const n of Object.keys(files)) yield [n, new FH(n)]; },
    async queryPermission(){ return 'granted'; }, async requestPermission(){ return 'granted'; }};
})();"""
def eve(t): return time.strftime('%Y.%m.%d %H:%M:%S', time.gmtime(t))
def fname(cid, t): return f"Local_{time.strftime('%Y%m%d_%H%M%S', time.gmtime(t))}_{cid}.txt"
def header(listener, t):
    lines = ['', '', '        ---------------------------------------------------------------', '', '          Channel ID:      local', '          Channel Name:    Local',
             f'          Listener:        {listener}', f'          Session started: {eve(t)}', '        ---------------------------------------------------------------', '', '']
    return ''.join('﻿' + l + '\r\n' for l in lines)
def jline(t, sysname): return f'﻿[ {eve(t)} ] EVE System > Channel changed to Local : {sysname}*\r\n'

SSO_META = {'issuer': 'https://login.eveonline.com', 'authorization_endpoint': 'https://login.eveonline.com/v2/oauth/authorize', 'token_endpoint': 'https://login.eveonline.com/v2/oauth/token',
            'jwks_uri': 'https://login.eveonline.com/oauth/jwks', 'revocation_endpoint': 'https://login.eveonline.com/v2/oauth/revoke'}
def sso_route(ctx, r):   # CCP's login, a stand-in: its metadata, and the revoke recorded (the check never logs in for real)
    if r.request.url.endswith('/v2/oauth/revoke'): ctx.__dict__.setdefault('revoked', []).append(r.request.post_data or '')
    body = json.dumps(SSO_META) if 'oauth-authorization-server' in r.request.url else '{}'
    r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=body)

def page(b, char=A, w=1440, h=1000, touch=False, store=None, errs=None, url='http://localhost:8000/', login=True):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch, device_scale_factor=2 if touch else 1)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://localhost:8000')
    ctx.add_init_script(FS)
    if store: ctx.add_init_script("(s) => { if(!sessionStorage.getItem('__seeded')){ sessionStorage.setItem('__seeded', '1'); for(const [k, v] of Object.entries(s)) localStorage.setItem(k, v); } }".replace('(s) =>', '((s) =>') + ')(' + json.dumps(store) + ')')
    ctx.route(re.compile(r'^http://localhost:8000/.*'), serve)
    ctx.route('https://api.eve-scout.com/**', lambda r: r.abort())   # never the live list
    ctx.route(HOST_RX, on_http)
    ctx.route_web_socket(WSS_RX, on_ws)
    ctx.route(re.compile(r'^https://esi\.evetech\.net/.*'), esi)
    ctx.route(re.compile(r'^https://(images\.evetech\.net|r2z2\.zkillboard\.com|zkillboard\.com).*'), lambda r: r.fulfill(status=404, headers={'access-control-allow-origin': '*'}, body=''))
    ctx.route(re.compile(r'^https://login\.eveonline\.com/.*'), lambda r: sso_route(ctx, r))
    pg = ctx.new_page()
    E = errs if errs is not None else []
    pg.on('pageerror', lambda e: E.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(400)
    pg.evaluate("() => { const W = window.WebSocket; window.__wsArgs = []; window.__rx = []; window.WebSocket = function(u, p){ window.__wsArgs.push([u, p]); const k = window.__wsArgs.length, s = new W(u, p); s.addEventListener('message', (e) => __rx.push(k + ' ' + String(e.data).slice(0, 40))); s.addEventListener('close', (e) => __rx.push(k + ' close ' + e.code)); return s; }; window.WebSocket.prototype = W.prototype;"
                " window.__wsSent = []; const s = W.prototype.send; W.prototype.send = function(x){ window.__wsSent.push(x); return s.call(this, x); }; }")
    if login: as_char(pg, char)
    return ctx, pg

def as_char(pg, char):
    tok = BR.token(char)
    pg.evaluate("([id, t]) => { sso.who = {id, name: 'Mk Pilot ' + id}; sessionStorage.setItem('tvSsoRefresh', 'madeUpRefresh' + id); window.__tok = t; window.ssoAccess = async () => window.__tok; sh.auth = null; sh.mine = null; }", [char, tok])

def wh(pg):
    if not pg.evaluate("!!(whS && whS.el && whS.el.offsetParent)"): pg.eval_on_selector('#tabBtnWh', 'b => b.click()'); pg.wait_for_timeout(250)

def pop_open(pg, k):
    return pg.evaluate("(k) => { const p = document.querySelector('.wh-pop[data-pop=\"' + k + '\"]'); return !!p && !p.hidden; }", k)

FRONT = "() => { const m = shFront(); return m && {id: m.id, name: m.name, conn: m.conn, role: m.role, seq: m.seq, why: m.why, who: m.who.length, pend: m.pend.length}; }"
def front(pg): return pg.evaluate(FRONT)
def until(pg, js, ms=4000, arg=None):
    t = time.time() + ms / 1000
    while time.time() < t:
        v = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
        if v: return v
        if BR and not BR.dead: BR.call({'c': 'tick'})   # 107: the server's alarms run while we wait (pilots here at most every 5 s)
        pg.wait_for_timeout(60)
    return pg.evaluate(js, arg) if arg is not None else pg.evaluate(js)
def live(pg, ms=5000): return until(pg, "() => { const m = shFront(); return !!m && m.conn === 'live' && !m.pend.length; }", ms)

def open_pop(pg, k):   # the map's panel ('live') or Maps, opened if it isn't (its button toggles)
    if not pop_open(pg, k): pg.click('.wh-whob' if k == 'live' else '.wh-mapb'); pg.wait_for_timeout(200)

def create(pg, name):
    wh(pg)
    if not pop_open(pg, 'maps'): pg.click('.wh-mapb'); pg.wait_for_timeout(120)
    if not pg.evaluate("!!document.querySelector('[data-sh-name]')"): pg.click('[data-sh="newform"]'); pg.wait_for_timeout(250)
    pg.fill('[data-sh-name]', name); pg.click('[data-sh="new"]')
    live(pg)
    opened = pop_open(pg, 'live') and pg.evaluate("!!document.querySelector('[data-sh=\"share-no\"]')")   # a new map opens its panel on its share card (107)
    if opened: pg.click('[data-sh="share-no"]'); pg.wait_for_timeout(150); live(pg)   # 107: Not now: the map as before 107 (the selected one shown, nothing of yours sent)
    pg.evaluate("() => whPopClose()")   # shut for the next steps
    pg.__dict__['made_open'] = opened
    return pg.evaluate("sh.front")

def ops_sent(since, sid=None):
    out = []
    for s, m in BR.sent[since:]:
        if isinstance(m, dict) and m.get('t') == 'ops' and (sid is None or s == sid): out += m['ops']
    return out
def page_sids(pg):   # the bridge's socket ids this page opened (by its socket URLs, newest last)
    return [s for s, r in BR.ws.items() if r.get('pg') is pg]

OWN = {   # your own map before a shared one comes to the front: made-up content in every key the kept-apart rule names
    'tvWhChain': json.dumps({'v': 1, 'sys': {'31000005': {'cls': 'c3', 'statics': 'D845', 'who': '', 'notes': 'own note', 't': 1765400000000, 'u': 1765400000000, 'src': 'you'},
                                              '31000007': {'cls': None, 'statics': '', 'who': '', 'notes': '', 't': 1765400000000, 'u': 1765400000000, 'src': 'you'}},
                             'links': [{'a': 31000005, 'b': 31000007, 't': 1765400000000, 'u': 1765400000000, 'seen': 1765400000000, 'sig': 'ABC-123', 'type': 'K162', 'life': '', 'mass': 'reduced', 'size': ''}],
                             'pos': {'31000005': [0, 0], '31000007': [0, 120]}}),
    'tvWhMarks': json.dumps({'v': 1, 'sys': {'31000005': {'st': 'home', 'tag': 'own', 'lock': True, 'at': [0, 0]}}}),
    'tvWhSigs': json.dumps({'v': 1, 'lazy': False, 'sort': {'k': 'ty', 'd': 1}, 'sys': {'31000005': {'t': 1765400000000, 'rows': [{'id': 'OWN-111', 'sg': 'Cosmic Signature', 'grp': 'Wormhole', 'nm': '', 'pct': 100, 'f': 1765400000000, 't': 1765400000000}]}}}),
    'tvWhEnds': json.dumps({'v': 1, 'links': {'31000005-31000007': {'31000007': {'sig': 'QQQ-999', 'type': 'D845'}}}}),
}
KEYS = "() => Object.fromEntries(['tvWhChain', 'tvWhMarks', 'tvWhSigs', 'tvWhEnds'].map(k => [k, localStorage.getItem(k)]))"
ROW = lambda i, g, n, pc: '\t'.join([i, 'Cosmic Signature', g, n, pc, '4,21 AU'])
SCAN = '\n'.join([ROW('XYZ-789', 'Wormhole', 'Unstable Wormhole', '100,0%'), ROW('KLM-402', 'Data Site', 'Mk Data Spot', '100,0%')])
PASTE = """(t) => { const e = document.querySelector('#whPnSum [data-wh-sgdrop]') || document.querySelector('#whPnSum [data-wh-l="sg"][data-wh-lr]') || document.body;
  if(e !== document.body && e.focus) e.focus({preventScroll: true});
  const dt = new DataTransfer(); dt.setData('text/plain', t); const ev = new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true}); e.dispatchEvent(ev); return ev.defaultPrevented; }"""
def J(pg, k): return pg.evaluate("(k) => whTable().ids.find(i => whIsJ(i) && whName(i) === k) || null", k)

def edits(pg, j1, j2):
    """The edits the plan names, each saved the way the page saves it; the systems from the map's own table."""
    pg.evaluate("([a, b]) => { whAddSys(a); whAddSys(b); whAddLink(a, b); whSave(); }", [j1, j2]); pg.wait_for_timeout(150)
    pg.evaluate("([a, b]) => { whLinkOf(a, b).mass = 'critical'; whSave(); }", [j1, j2]); pg.wait_for_timeout(100)
    pg.evaluate("(a) => { whS.st.sys[a].statics = 'C247'; whSave(); }", j1); pg.wait_for_timeout(100)
    pg.evaluate("(a) => { whS.st.sys[a].statics = ''; whSave(); }", j1); pg.wait_for_timeout(100)
    pg.evaluate("(a) => { whS.mk[a] = Object.assign(whS.mk[a] || {}, {st: 'friendly'}); whMkSave(); }", j1); pg.wait_for_timeout(100)
    pg.evaluate("(a) => { whS.mk[a] = Object.assign(whS.mk[a] || {}, {tag: 'gas'}); whMkSave(); }", j1); pg.wait_for_timeout(100)
    pg.evaluate("(a) => { whS.st.sys[a].notes = 'Mk note'; whSave(); }", j1); pg.wait_for_timeout(100)
    pg.evaluate("(a) => { whS.mk[a] = Object.assign(whS.mk[a] || {}, {lock: true, at: [40, 80]}); whMkSave(); }", j1); pg.wait_for_timeout(100)
    pg.evaluate("(a) => { whS.sel = a; whPaint(true); }", j1); pg.wait_for_timeout(100)
    pg.evaluate(PASTE, SCAN); pg.wait_for_timeout(200)

def cases(b):
    errs = []
    ctx, pg = page(b, A, store=OWN, errs=errs, h=1300)
    wh(pg)
    # ---- 8: your own map
    top = pg.inner_text('.wh-topl')
    check('Your map' in top and 'private' in top.lower() and not pg.evaluate("!!document.querySelector('.wh-whob')") and not pg.evaluate("!!document.querySelector('.wh-ctx')"),
          f'8: your own map: "Your map", Private, no panel button, no context line ({top!r})')
    pg.click('.wh-mapb'); pg.wait_for_timeout(150)
    check(pop_open(pg, 'maps') and pg.evaluate("document.querySelector('.sh-mapi.on') && document.querySelector('.sh-mapi.on').getAttribute('aria-current') === 'true'"),
          '8: the map button opens Maps, your map marked as in front')
    pg.click('[data-sh="newform"]'); pg.wait_for_timeout(250)
    f1 = pg.evaluate("[!!document.querySelector('[data-sh-name]'), document.querySelector('[data-sh=\"newform\"]').getAttribute('aria-expanded')]")
    pg.click('[data-sh="newform"]'); pg.wait_for_timeout(150)
    f2 = pg.evaluate("!!document.querySelector('[data-sh-name]')")
    pg.click('[data-sh="joinform"]'); pg.wait_for_timeout(150)
    f3 = pg.evaluate("!!document.querySelector('[data-sh-link]') && !document.querySelector('[data-sh-name]')")
    pg.fill('[data-sh-link]', 'not a link'); pg.click('[data-sh="join"]'); pg.wait_for_timeout(150)
    f4 = pg.evaluate("(document.querySelector('[data-pop=\"maps\"] .sh-err') || {}).textContent || ''")
    check(f1 == [True, 'true'] and not f2 and f3 and '#whmap=' in f4, f'8: New and Join open and close their field; a bad link says what a link looks like ({f1}, {f2}, {f3}, {f4[:60]!r})')
    # ---- 1, 2: kept apart, the ops
    own0 = pg.evaluate(KEYS)
    h0 = len(BR.http)
    mid = create(pg, 'Home chain')
    fm = front(pg)
    check(bool(mid) and fm and fm['conn'] == 'live' and fm['role'] == 'admin' and fm['name'] == 'Home chain', f'8: a new map is in front, live, you its Admin, its panel open to add members ({fm})')
    check(pg.__dict__.get('made_open'), '8: a new map opens its panel')
    top = pg.inner_text('.wh-topl')
    check('Home chain' in top and '0 online, 1 offline' in top and pg.evaluate("!!document.querySelector('.wh-mapb .sh-dot:not(.off)')"), f'8: the map button names it with a live dot; who\'s on beside it, 108: EVE hasn\'t said you\'re online ({top!r})')
    wsa = pg.evaluate("__wsArgs.map(a => [a[0], a[1]])")
    tickets = [json.loads(bd).get('ticket') for p_, bd in BR.http[h0:] if p_ != '/auth' and bd]
    check(len(wsa) == 1 and wsa[0][0].endswith('/maps/' + mid + '/ws') and wsa[0][1][0] == 'tv1' and wsa[0][1][1].startswith('tk.') and len(wsa[0][1]) == 2,
          f'the socket: wss to the map, subprotocols tv1 and the ticket ({[(u[-20:], p[0], p[1][:6]) for u, p in wsa]})')
    tok = pg.evaluate("window.__tok")
    bad = [p_ for p_, bd in BR.http if tok in bd and p_ != '/auth']
    check(not bad and any(p_ == '/auth' and tok in bd for p_, bd in BR.http) and all(tickets), f'the token only in /auth\'s body; every other request carries a ticket ({bad})')
    open_pop(pg, 'live')
    t1 = pg.evaluate("[document.querySelector('[data-pop=\"live\"]').hidden, document.querySelector('[data-sh-title]').textContent, document.querySelector('[data-sh-role]').textContent]")
    check(t1 == [False, 'Home chain', 'Admin'], f'8: who\'s on opens the map\'s panel, titled with its name and your role ({t1})')
    pg.click('[data-sh="link"]'); pg.wait_for_timeout(250)
    clip = pg.evaluate("navigator.clipboard.readText()")
    sr = pg.evaluate("document.querySelector('[data-pop=\"live\"] .sh-sr').textContent")
    check(clip == 'http://localhost:8000/#whmap=' + mid and 'copied' in sr.lower() and pg.evaluate("!!document.querySelector('[data-sh=\"link\"] svg path[d^=\"M3 8.5\"]')"),
          f'8: the share icon copies the invite link, a tick and a screen-reader line ({clip[-20:]!r}, {sr!r})')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    j1, j2 = J(pg, 'J100001') or pg.evaluate("whTable().ids.filter(whIsJ)[10]"), pg.evaluate("whTable().ids.filter(whIsJ)[11]")
    n0 = len(BR.sent)
    edits(pg, j1, j2)
    pg.evaluate("(b) => { whRemoveSys(b); }", j2); pg.wait_for_timeout(200)
    live(pg)
    ops = ops_sent(n0)
    kinds = [(o['op'], tuple(sorted((o.get('f') or {}).items())) if o['op'] in ('sys', 'link') else None) for o in ops]
    want = [('sys+', None), ('link+', None), ('link', (('mass', 'critical'),)), ('sys', (('statics', 'C247'),)), ('sys', (('statics', ''),)), ('sys', (('st', 'friendly'),)),
            ('sys', (('tag', 'gas'),)), ('sys', (('notes', 'Mk note'),)), ('pos', None), ('sig', None), ('sys-', None)]
    seen = [k for k in kinds]
    miss = [w for w in want if not any((s[0] == w[0] and (w[1] is None or s[1] == w[1])) for s in seen)]
    posop = next((o for o in ops if o['op'] == 'pos'), {})
    check(not miss and posop.get('lock') is True and posop.get('at') == [40, 80] and sum(1 for o in ops if o['op'] == 'sig') == 2,
          f'2: the edits send sys+, link+, link {{mass}}, sys {{statics: \'\'}}, sys {{st}}, {{tag}}, {{notes}}, pos {{at, lock}}, sig, sys- (missing {miss}; pos {posop})')
    own1 = pg.evaluate(KEYS)
    check(own1 == own0, '1: tvWhChain, tvWhMarks, tvWhSigs and tvWhEnds byte for byte the same after edits on a shared map')
    st = BR.state(mid); pgw = pg.evaluate("() => shToWire(shTake())")
    check(st.get('map') and json.dumps(st['map']['sys'], sort_keys=True) == json.dumps(pgw['sys'], sort_keys=True) and json.dumps(st['map']['links'], sort_keys=True) == json.dumps(pgw['links'], sort_keys=True)
          and json.dumps(st['map']['sigs'], sort_keys=True) == json.dumps(pgw['sigs'], sort_keys=True), '2: the server\'s copy equals the page\'s (systems, connections, signatures)')
    # ---- 8: switching; back on your own map, everything there, nothing sent
    pg.click('.wh-mapb'); pg.wait_for_timeout(150); pg.click('.sh-mapi[data-sh-open="own"]'); pg.wait_for_timeout(250)
    ownS = pg.evaluate("() => ({sys: Object.keys(whS.st.sys).sort(), note: (whS.st.sys[31000005] || {}).notes, mk: whS.mk[31000005], sg: whS.sg.sys[31000005] && whS.sg.sys[31000005].rows.map(r => r.id), end: whS.ends['31000005-31000007'], front: sh.front, top: document.querySelector('.wh-topl').innerText})")
    check(ownS['sys'] == ['31000005', '31000007'] and ownS['note'] == 'own note' and ownS['mk'].get('tag') == 'own' and ownS['sg'] == ['OWN-111'] and ownS['end'] and ownS['front'] == '' and 'private' in ownS['top'].lower(),
          f'1: back on your own map its systems, marks, signatures and ends are all there ({ownS})')
    n1 = len(BR.sent)
    pg.evaluate("() => { whAddSys(31000009); whSave(); }"); pg.wait_for_timeout(200)
    check(not ops_sent(n1), '2: an edit on your own map sends nothing')
    pg.evaluate("() => { whRemoveSys(31000009); }")
    pg.click('.wh-mapb'); pg.wait_for_timeout(150)
    rows = pg.evaluate("[...document.querySelectorAll('.sh-mapi')].map(r => r.dataset.shOpen || 'eve-scout')")
    check(rows[:3] == ['own', 'eve-scout', mid], f'8: Maps lists your map, EVE-Scout\'s and the shared one ({[r[:8] for r in rows]})')
    pg.click(f'.sh-mapi[data-sh-open="{mid}"]'); live(pg)
    check(pg.evaluate("sh.front") == mid and pg.evaluate("() => !!whS.st.sys[%d] && !!whS.st.sys[%d].notes" % (j1, j1)), '8: a press switches back to the shared map as it was')
    # ---- 3, 7: another member
    open_pop(pg, 'live')
    pg.click('[data-sh="addm"]'); pg.wait_for_timeout(120)
    acl_seen(pg, 'Mk Example Corp', 'admin'); pg.press('[data-sh-add]', 'Enter'); pg.wait_for_timeout(500)
    e1 = pg.evaluate("(document.querySelector('.sh-addp .sh-err') || {}).textContent || ''")
    check('characters' in e1.lower() and pg.evaluate("shFront().acl.length") == 1, f'7: a corporation refused as Admin, saying why ({e1!r})')
    acl_seen(pg, 'Mk Pilot 9002', 'member'); pg.press('[data-sh-add]', 'Enter')
    ok = until(pg, "() => (shFront().acl || []).some(e => e.id === %d && e.role === 'member')" % B)
    a7 = pg.evaluate("() => [sh.sel.has('char:%d'), (document.querySelector('.sh-addp .sh-done') || {}).textContent || '', document.activeElement && document.activeElement.matches('[data-sh-add]')]" % B)
    check(ok and a7[0] and a7[2] and a7[1], f'7: Enter adds a member by exact name once it shows who it is; the new entry picked and confirmed, the field keeps the focus ({a7})')
    acl_seen(pg, 'Mk Pilot 9003', 'viewer'); pg.click('[data-sh="add"]')
    until(pg, "() => (shFront().acl || []).some(e => e.id === %d)" % C)
    acl_seen(pg, 'Mk Pilot 9004', 'member'); pg.click('[data-sh="add"]')
    until(pg, "() => (shFront().acl || []).some(e => e.id === %d)" % D)
    acl_seen(pg, 'Mk Example Corp', 'viewer'); pg.click('[data-sh="add"]')
    until(pg, "() => (shFront().acl || []).some(e => e.id === %d)" % CORP_B)
    # picking: a click picks one, Ctrl+click adds, Esc lets go; picked then a role sets it
    pg.keyboard.press('Escape'); pg.wait_for_timeout(80)
    pg.evaluate("() => { sh.sel.clear(); shPaintPops(); }")
    pg.click(f'.sh-mem[data-sh-k="char:{B}"] .sh-nm'); pg.click(f'.sh-mem[data-sh-k="char:{D}"] .sh-nm', modifiers=['Control']); pg.wait_for_timeout(100)
    p1 = pg.evaluate("[...sh.sel].sort()")
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    p2 = pg.evaluate("[sh.sel.size, !document.querySelector('[data-pop=\"live\"]').hidden]")
    check(p1 == [f'char:{B}', f'char:{D}'] and p2 == [0, True], f'7: a click picks one, Ctrl+click adds one, Esc lets go without closing the panel ({p1}, {p2})')
    pg.click(f'.sh-mem[data-sh-k="char:{D}"] .sh-nm'); pg.click('[data-sh-give="viewer"]')
    r1 = until(pg, "() => (shFront().acl || []).find(e => e.id === %d && e.role === 'viewer')" % D)
    check(bool(r1), '7: picked, then a role sets it (on the server too)')
    # drag a member onto a role
    pg.evaluate("() => { sh.sel.clear(); shPaintPops(); }")
    pg.locator(f'.sh-mem[data-sh-k="char:{D}"]').scroll_into_view_if_needed()
    src = pg.locator(f'.sh-mem[data-sh-k="char:{D}"]').bounding_box(); dst = pg.locator('[data-sh-give="member"]').bounding_box()
    pg.mouse.move(src['x'] + 40, src['y'] + src['height'] / 2); pg.mouse.down(); pg.mouse.move(src['x'] + 60, src['y'] + 4, steps=4)
    pg.mouse.move(dst['x'] + dst['width'] / 2, dst['y'] + dst['height'] / 2, steps=8); pg.mouse.up(); pg.wait_for_timeout(300)
    r2 = until(pg, "() => (shFront().acl || []).find(e => e.id === %d && e.role === 'member')" % D)
    check(bool(r2) and pg.evaluate("sh.sel.size") == 0, '7: a member dragged onto a role gets it, and the drop doesn\'t pick the row')
    # Ctrl+A picks every member shown (not you: the last Admin's own row is locked)
    pg.click(f'.sh-mem[data-sh-k="char:{B}"] .sh-nm'); pg.keyboard.press('Control+a'); pg.wait_for_timeout(100)
    pa = pg.evaluate("sh.sel.size")
    pg.keyboard.press('Escape')
    check(pa == 5, f'7: Ctrl+A picks every member shown ({pa})')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    # the second member opens the invite link
    errs2 = []
    ctx2, pg2 = page(b, B, errs=errs2, url='http://localhost:8000/#whmap=' + mid)
    pg2.evaluate("() => shLinkOpen()"); live(pg2)
    f2 = front(pg2)
    check(f2 and f2['id'] == mid and f2['role'] == 'member' and pg2.evaluate("() => !!whS.st.sys[%d] && whS.st.sys[%d].notes === 'Mk note'" % (j1, j1)),
          f'3: a member\'s link opens the map with its snap drawn ({f2})')
    pg2.evaluate("() => openProfile && 0"); open_pop(pg2, 'live')
    m7 = pg2.evaluate("document.querySelector('[data-pop=\"live\"] [data-sh-body]').innerText")
    check('Only the list' in m7 and not pg2.evaluate("!!document.querySelector('.sh-mem')"), f'7: a Member sees only the line, not the list ({m7[:60]!r})')
    pg2.keyboard.press('Escape')
    j3 = pg.evaluate("whTable().ids.filter(whIsJ)[12]")
    pg.evaluate("(a) => { whAddSys(a); whS.st.sys[a].notes = 'from A'; whSave(); }", j3)
    got = until(pg2, "(a) => !!whS.st.sys[a] && whS.st.sys[a].notes === 'from A'", 4000, j3)
    check(bool(got), '3: another member\'s change is drawn as it arrives')
    pre = pg2.evaluate("() => JSON.stringify(shToWire(shTake()))")
    # (a made-up seq the server never had: put back after, or the next catch-up would start past the server's own next change)
    pg2.evaluate("() => { const m = shFront(), s0 = m.seq; shMsg(m, JSON.stringify({t: 'ops', seq: m.seq + 1, ops: [{op: 'sys+', id: 40000001}, {op: 'sys', id: %d, f: {evil: 'x'}}, {op: 'sys', id: %d, f: {notes: '<b>x</b>'.repeat(200)}}]})); m.seq = s0; }" % (j1, j1))
    pg2.wait_for_timeout(150)
    check(pg2.evaluate("() => JSON.stringify(shToWire(shTake()))") == pre, '3: bad ops (a system outside the ranges, an unknown field, a note past its cap) are dropped, nothing drawn')
    # a Manager is offered three roles
    pg.evaluate("() => { sh.sel = new Set(['char:%d']); shGive('manager', shPicked()); }" % B)
    until(pg2, "() => shFront().role === 'manager'")
    open_pop(pg2, 'live'); pg2.click('[data-sh="addm"]'); pg2.wait_for_timeout(150)
    ro = pg2.evaluate("[...document.querySelectorAll('[data-sh-addrole] option')].map(o => o.value)")
    lk = pg2.evaluate("[...document.querySelectorAll('.sh-mem.lk')].map(r => r.dataset.shK).sort()")
    check(ro == ['member', 'viewer', 'blocked'] and f'char:{A}' in lk and f'char:{B}' in lk, f'7: a Manager is offered three roles; Admin and Manager rows locked for it ({ro}, {lk})')
    pg2.keyboard.press('Escape')
    # ---- 4: a Viewer
    errs3 = []
    ctx3, pg3 = page(b, C, errs=errs3, url='http://localhost:8000/#whmap=' + mid)
    pg3.evaluate("() => shLinkOpen()"); live(pg3)
    f3 = front(pg3)
    n3 = len(BR.sent)
    before = pg3.evaluate("() => JSON.stringify(shToWire(shTake()))")
    pg3.evaluate("(a) => { whS.st.sys[a].notes = 'viewer edit'; whSave(); }", j1); pg3.wait_for_timeout(200)
    msg = pg3.evaluate("(document.querySelector('.wh-msg') || document.querySelector('[data-wh-msg]') || {}).textContent || ''")
    pg3.evaluate("(a) => { whS.sel = a; whPaint(true); }", j1); pg3.wait_for_timeout(100)
    pg3.evaluate(PASTE, '\n'.join([ROW('VWR-100', 'Gas Site', 'Mk Gas', '100,0%')])); pg3.wait_for_timeout(200)
    pg3.evaluate("() => { if(typeof whSgUndo === 'function') whSgUndo(); }"); pg3.wait_for_timeout(100)
    after = pg3.evaluate("() => JSON.stringify(shToWire(shTake()))")
    vs = [m for s_, m in BR.sent[n3:] if isinstance(m, dict) and m.get('t') == 'ops']
    check(f3 and f3['role'] == 'viewer' and after == before and not vs and 'Viewer' in pg3.evaluate("shRoText(shFront())") and pg3.evaluate("shFront().pend.length") == 0,
          f'4: as a Viewer a save, Ctrl+V and Ctrl+Z are refused, the map put back, nothing queued or sent ({f3 and f3["role"]}, {len(vs)} sent)')
    add_dis = pg3.evaluate("document.querySelector('[data-wh-pop=\"add\"]').getAttribute('aria-disabled')")
    check(add_dis == 'true', f'4: + Add is marked unavailable for a Viewer ({add_dis})')
    # ---- 5: reconnect, catch-up
    BR.refuse = True
    pg2.evaluate("() => { const o = shRetry; window.__waits = []; window.shRetry = (m) => { o(m); __waits.push(m.retryAt - Date.now()); }; shFront().ws.close(1000, 'check'); }")   # each wait as it's set
    pg2.wait_for_timeout(300)
    w1 = pg2.evaluate("() => { const m = shFront(); return [m.conn, m.tries, __waits[0], m.retryAt - Date.now()]; }")
    na = len(BR.sent)
    pg.evaluate("(a) => { whS.st.sys[a].notes = 'while away'; whSave(); }", j1); live(pg); fa5 = [front(pg)['seq'], ops_sent(na)]
    pg2.wait_for_timeout(max(0, w1[3]) + 400)
    w2 = pg2.evaluate("() => { const m = shFront(); return [m.conn, m.tries, __waits[1], m.retryAt - Date.now()]; }")
    off_edit = pg2.evaluate("(a) => { whS.st.sys[a].tag = 'x'; whS.mk[a] = Object.assign(whS.mk[a] || {}, {tag: 'away'}); whMkSave(); return [whMk(a).tag || '', shFront().pend.length, shRoText(shFront())]; }", j1)
    check(w1[0] == 'off' and 1390 <= (w1[2] or 0) <= 2610 and w2[1] >= 2 and 2790 <= (w2[2] or 0) <= 5210 and off_edit[0] != 'away' and off_edit[1] == 0 and 'offline' in off_edit[2],
          f'5, 4: closed, the waits grow and spread (2 s then 4 s ±30%), and an edit offline is refused ({w1}, {w2}, {off_edit})')
    seq_before = pg2.evaluate("shFront().seq")
    BR.refuse = False
    n5 = pg2.evaluate("__wsSent.length")
    pg2.wait_for_timeout(max(0, w2[3]) + 300); live(pg2, 6000)
    hello = next((m for m in map(json.loads, pg2.evaluate("(n) => __wsSent.slice(n)", n5)) if m.get('t') == 'hello'), None)
    check(hello and hello.get('since') == seq_before and pg2.evaluate("(a) => whS.st.sys[a].notes", j1) == 'while away', f'5: back, hello carries the last seq and what changed meanwhile arrives ({hello}, {seq_before}, {pg2.evaluate("(a) => whS.st.sys[a].notes", j1)!r}, A {fa5})')
    # 4003: blocked (taken off the list alone would leave B a Viewer through its corporation's entry)
    pg.evaluate("() => shAclSend(shFront(), shAclAt(shFront(), 'char:%d'), 'blocked')" % B)
    why = until(pg2, "() => shFront() && shFront().why === 'refused'", 4000)
    t4 = pg2.inner_text('.wh-topl')
    check(bool(why), f'5: blocked, the socket closes with its reason and the map stays read-only ({t4!r})')
    # ---- 8: the ⋯ menu, Remove all and Restore, Leave, Delete
    open_pop(pg, 'live')
    pg.click('[data-sh="more"]'); pg.wait_for_timeout(150)
    items = pg.evaluate("[...document.querySelectorAll('.ctx-menu [role=menuitem], .ctx-menu button')].map(b => b.textContent.trim())")
    check(any('Leave' in i for i in items) and any('Remove all' in i for i in items) and any('Delete' in i for i in items), f'8: ⋯ for an Admin: Leave, Remove all, Delete ({items})')
    pg.click('.ctx-menu >> text=Remove all'); pg.wait_for_timeout(150)
    ask = pg.evaluate("[...document.querySelectorAll('[data-pop=\"live\"] .mys-danger')].map(b => b.textContent.trim())")
    pg.click('[data-pop="live"] .mys-danger'); pg.wait_for_timeout(200); live(pg)
    clr = pg.evaluate("() => [Object.keys(whS.st.sys).length, shFront().prev, !!document.querySelector('[data-sh=\"restore\"]')]")
    pg.click('[data-sh="restore"]'); pg.wait_for_timeout(400); live(pg)
    back = pg.evaluate("() => Object.keys(whS.st.sys).length")
    check(ask and 'Remove all' in ask[0] and clr[0] == 0 and clr[1] and clr[2] and back >= 2, f'8: Remove all asks first, clears the map, Restore brings it back ({ask}, {clr}, {back})')
    pg.keyboard.press('Escape')
    # a viewer leaves: not offered again from /maps/mine until the link is opened
    open_pop(pg3, 'live'); pg3.click('[data-sh="more"]'); pg3.wait_for_timeout(150)
    vi = pg3.evaluate("[...document.querySelectorAll('.ctx-menu [role=menuitem], .ctx-menu button')].map(b => b.textContent.trim())")
    pg3.click('.ctx-menu >> text=Leave'); pg3.wait_for_timeout(150); pg3.click('[data-pop="live"] .mys-danger'); pg3.wait_for_timeout(300)
    pg3.evaluate("() => { sh.mine = null; }"); pg3.click('.wh-mapb'); pg3.wait_for_timeout(600)
    lv = pg3.evaluate("() => [sh.front, [...document.querySelectorAll('.sh-mapi')].map(r => r.dataset.shOpen || 'eve-scout'), shList().left]")
    check(vi and all('Remove all' not in i and 'Delete' not in i for i in vi) and lv[0] == '' and mid not in lv[1] and mid in lv[2],
          f'8, D14: a Viewer\'s ⋯ holds Leave only; once left the map isn\'t offered again from /maps/mine ({vi}, {lv[0]!r}, {[x[:8] for x in lv[1]]})')
    pg3.keyboard.press('Escape')
    # ---- 8a: pilots in a system
    pg.evaluate("() => { const m = shFront(); shMsg(m, JSON.stringify({t: 'here', here: [{id: %d, name: 'Mk Pilot 9002', sys: %d, on: true}, {id: %d, name: 'Mk Pilot 9004', sys: %d, on: true}]})); }" % (B, j1, D, j1))
    pg.wait_for_timeout(200)
    pa = pg.evaluate("(a) => [shPilotsAt(a).length, shPilSecHtml(a).includes('Pilots here · 2')]", j1)
    hv = pg.evaluate("""(a) => { const M = whS.M, p = M.P.get(a) || M.P.get(String(a)), cv = whS.el.querySelector('.wh-box canvas'), r = cv.getBoundingClientRect();
      const x = r.left + (p.x + 20 - M.cam.x) * M.cam.s, y = r.top + (p.y + 10 - M.cam.y) * M.cam.s; return [x, y]; }""", j1)
    pg.mouse.move(hv[0], hv[1]); pg.wait_for_timeout(150)
    tip = pg.evaluate("() => { const p = document.querySelector('.sh-pil'); const cv = whS.el.querySelector('.wh-box canvas'); return [p && !p.hidden, p ? p.innerText : '', cv.title]; }")
    check(pa == [2, True] and tip[0] and 'Mk Pilot 9002' in tip[1] and tip[2] == '', f'8a: a here draws 2 pilots; the hover lists them, the canvas\'s own title emptied; the System panel lists them ({pa}, {tip[0]}, {tip[2]!r})')
    pg.mouse.move(5, 5)
    # ---- 8b (092): online pilots only by default; Wormholes settings › Pilots shows logged-off and unknown ones, dimmed with their word
    pg.evaluate("() => { const m = shFront(); shMsg(m, JSON.stringify({t: 'here', here: [{id: %d, name: 'Mk Pilot 9004', sys: %d}, {id: 9006, name: 'Mk Pilot 9006', sys: %d, on: false, at: 'x'}, {id: %d, name: 'Mk Pilot 9002', sys: %d, on: true, at: Date.now() - 1000}]})); }" % (D, j1, j1, B, j1))
    pg.wait_for_timeout(200)
    kept = pg.evaluate("() => shFront().here.map(x => [x.id, x.on, typeof x.at])")
    d0 = pg.evaluate("(a) => [shPilotsAt(a).map(x => x.id), shPilSecHtml(a).includes('Pilots here · 1 pilot<'), localStorage.getItem('tvWhPilAll')]", j1)
    pg.mouse.move(hv[0], hv[1]); pg.wait_for_timeout(150)
    t0_ = pg.evaluate("() => { const p = document.querySelector('.sh-pil'); return p && !p.hidden ? p.querySelector('.sh-pilh').textContent : ''; }")
    pg.mouse.move(5, 5)
    check(kept == [[D, None, 'undefined'], [9006, False, 'undefined'], [B, True, 'number']] and d0 == [[B], True, None] and t0_.endswith('· 1 pilot'),
          f'8b: here keeps on and at (a bad at dropped); by default only the online pilot shows in Pilots here and the hover; nothing stored ({kept}, {d0}, {t0_!r})')
    pg.click('[data-wh-pop="set"]'); pg.wait_for_timeout(150)
    sw = pg.evaluate("() => { const p = document.querySelector('.wh-pop[data-pop=\"set\"]'); const i = p.querySelector('[data-wh-sw=\"pilall\"]'); return [!!i, i && i.checked, [...p.querySelectorAll('.wh-sub')].map(e => e.textContent)]; }")
    pg.click('[data-wh-sw="pilall"]'); pg.wait_for_timeout(200)
    d1 = pg.evaluate("(a) => { const h = shPilSecHtml(a), d = document.createElement('div'); d.innerHTML = h; return [shPilotsAt(a).map(x => x.id), [...d.querySelectorAll('.sh-pr')].map(r => [r.classList.contains('sh-dim'), (r.querySelector('.sh-pst') || {}).textContent || '']), d.querySelector('.wh-sub').textContent, localStorage.getItem('tvWhPilAll')]; }", j1)
    pg.evaluate("() => { sh.pilAll = undefined; }")
    d2 = pg.evaluate("(a) => [shPilAll(), shPilotsAt(a).length]", j1)
    check(sw[0] and sw[1] is False and 'Pilots' in sw[2] and d1[0][0] == B and sorted(d1[0]) == sorted([B, D, 9006]) and d1[1] == [[False, ''], [True, 'status unknown'], [True, 'logged off']]
          and d1[2] == 'Pilots here · 3 pilots · 1 online' and d1[3] == 'true' and d2 == [True, 3],
          f'8b: Show logged-off pilots (off by default, under Pilots) shows all, online first, the rest dimmed with their word, "3 pilots · 1 online"; kept after a reload ({sw}, {d1}, {d2})')
    pg.click('[data-wh-sw="pilall"]'); pg.wait_for_timeout(150); pg.evaluate("() => whPopClose()")
    check(pg.evaluate("(a) => [shPilAll(), shPilotsAt(a).length, localStorage.getItem('tvWhPilAll')]", j1) == [False, 1, 'false'], '8b: the switch off again: online only')
    # ---- 6: Your characters
    t0 = time.time() - 600
    f_a, f_d = fname(A, t0), fname(D, t0 + 5)
    pg.evaluate("([fa, fd, ha, hd]) => { __fs.write(fa, ha); __fs.write(fd, hd); it.dir = __fs.dir; it.perm = 'granted'; it.chars = new Map([[%d, {id: %d, name: 'Mk Pilot 9001', sys: ''}], [%d, {id: %d, name: 'Mk Pilot 9004', sys: ''}]]); }" % (A, A, D, D),
                [f_a, f_d, header('Mk Pilot 9001', t0) + jline(t0 + 1, 'Jita'), header('Mk Pilot 9004', t0 + 5) + jline(t0 + 6, 'Amarr')])
    # 097: the login (A) saved in this browser and selected (Your pilot), as a login back from EVE leaves it; D has a Local log only
    pg.evaluate("async (a) => { await chPut(a, {rt: 'madeUpRefresh' + a, at: '', exp: 0}); chSet(a, {name: 'Mk Pilot ' + a, st: 'ok', scp: []}); side.rec.pilot = {id: a, name: 'Mk Pilot ' + a}; }", A)
    # 107: A is on this map (its share list), so its place goes there; D (Local log only) can't be proven, so it never reaches a shared map
    pg.evaluate("(a) => { shShareSet(sh.front, [a], false); const m = shFront(); shClose(m); shConnect(m); }", A); live(pg)
    until(pg, "(a) => (shFront().you || []).includes(a)", 4000, A)
    pg.evaluate("() => openProfile('eve')"); pg.wait_for_timeout(250)
    ev = pg.evaluate("() => { const t = document.getElementById('eveTab'); return {rows: [...t.querySelectorAll('.sh-ch')].map(r => [r.querySelector('[data-sh-trk]').dataset.shTrk, !!r.querySelector('button.wh-lib.dl[data-chc=\"rm\"]'), !!r.querySelector('[data-sso=\"add\"], [data-sso=\"relog\"]'), !!r.querySelector('.x-close')]), link: !!t.querySelector('a.sh-lnk')}; }")
    check(ev['rows'] == [[str(A), True, False, False], [str(D), False, True, False]] and ev['link'],
          f'6: a Track switch per character, the saved one first with its Remove (the trash button, 097: never ×), the Local-log one with Log in; EVE\'s site linked ({ev})')
    pg.click(f'#eveTab [data-sh-trk="{A}"]'); pg.click(f'#eveTab [data-sh-trk="{D}"]'); pg.wait_for_timeout(200)
    pg.evaluate("() => { sh.trkScanAt = 0; return shTrackTick(); }"); pg.wait_for_timeout(200)
    nj = len(BR.sent); pg.evaluate("() => whRecSet(true)")   # 113: your own map records behind a shared one only with this on
    pg.evaluate("([fa, fd, la, ld]) => { __fs.write(fa, la); __fs.write(fd, ld); }", [f_a, f_d, jline(time.time(), 'J100001') if J(pg, 'J100001') else jline(time.time(), pg.evaluate("whName(whTable().ids.filter(whIsJ)[20])")),
                jline(time.time(), pg.evaluate("whName(whTable().ids.filter(whIsJ)[21])"))])
    pg.evaluate("() => shTrackTick()"); pg.wait_for_timeout(400); live(pg)
    jo = ops_sent(nj)
    ja, jd = pg.evaluate("[whIdOf('Jita'), whIdOf('Amarr')]")
    links = [(o['a'], o['b']) for o in jo if o['op'] == 'link+']
    own_after = json.loads(pg.evaluate("localStorage.getItem('tvWhChain')"))
    own_links = [(l['a'], l['b']) for l in own_after['links']]
    cross = [l for l in links if set(l) & {ja} and set(l) & {jd}]
    check(len(links) == 1 and not cross and any(ja in l for l in links) and not any(jd in l for l in links) and any(ja in l for l in own_links) and any(jd in l for l in own_links),
          f'6, 107 (G6, D15): a tracked character\'s jump goes to your own map (113: its switch on), and to the shared map only for one shared there; never across characters ({links})')
    here = [m for s_, m in BR.sent[nj:] if isinstance(m, dict) and m.get('t') == 'here']
    check(here and [p_['id'] for p_ in here[-1]['pilots']] == [A], f'6, 107: a here goes with the tracked characters shared on the map (not the Local-log-only one) ({here[-1] if here else None})')
    # 092 (D2): what goes out; the login (A) online, logged off, stale; D (Local log only) always unknown. Done in one go, the setting put back,
    # so no real online check starts
    # 105: the reader's ch.live holds what EVE said of each saved character (was: ssoOn.st, the login's only)
    SEND = """([age, online]) => { const a = %d, o = ch.live.get(a);
      if(age === null) ch.live.delete(a); else ch.live.set(a, {id: a, on: online, onAt: Date.now() - age}); const out = shHereOut(shFront()), mine = shMyPilots();
      const r = [out.map(x => [x.id, x.on === undefined ? null : x.on, Number.isInteger(x.at) && x.at > Date.now() - 3600e3]), mine.map(x => [x.id, x.on])];
      if(o) ch.live.set(a, o); else ch.live.delete(a); return r; }""" % A
    s_on = pg.evaluate(SEND, [30e3, True]); s_4 = pg.evaluate(SEND, [4 * 60e3, True]); s_old = pg.evaluate(SEND, [6 * 60e3, True]); s_off = pg.evaluate(SEND, [30e3, False]); s_no = pg.evaluate(SEND, [None, True])
    check(s_on[0] == [[A, True, True]] and s_4[0][0] == [A, True, True] and s_old[0][0] == [A, None, True] and s_off[0] == [] and s_off[1] == [[A, False], [D, None]] and s_no[0][0] == [A, None, True],
          f'6, 092: the login\'s character goes as online with when its place was read (an answer up to 5 minutes old); stale or none: unknown; logged off: not sent at all, though your own map knows ({s_on}, {s_4[0]}, {s_old[0]}, {s_off}, {s_no[0]})')
    pg.evaluate("(a) => shShareSet(sh.front, [a], true)", A); s_offon = pg.evaluate(SEND, [30e3, False]); pg.evaluate("(a) => shShareSet(sh.front, [a], false)", A)
    check(s_offon[0] == [[A, False, True]], f'6, 107 (G7): with the map\'s switch on, a logged-off character\'s last place goes, with on: false ({s_offon[0]})')
    nh = len(BR.sent)
    pg.evaluate("(a) => { ch.live.set(a, {id: a, on: true, onAt: Date.now()}); shFront().hereSent = ''; shTrackHere(); }", A)
    back = until(pg, "(a) => { const x = shFront().here.find(p => p.id === a); return x && x.on === true && Number.isInteger(x.at) ? [x.on, x.sys > 0] : null; }", 7000, A)   # 107 (H4): the server sends pilots here at most every 5 s
    pg.evaluate("(a) => ch.live.delete(a)", A)
    h3 = [m for s_, m in BR.sent[nh:] if isinstance(m, dict) and m.get('t') == 'here']
    check(back == [True, True] and h3 and any(p_.get('on') is True for p_ in h3[-1]['pilots']), f'6, 092: the server passes on and at back to the map ({back}, {h3[-1] if h3 else None})')
    # D3 (since 105, F3): a hidden tab keeps reading a tracked character's online status (whatever the switch says), not an untracked one's
    d3 = pg.evaluate("""(a) => { const o = [ssoOn.show, sso.scp, ssoOnHidden, it.on]; ssoOn.show = true; sso.scp = null; ssoOnHidden = () => true; it.on = false;
      const c = chOf(a), T = shTrack(), had = T.has(a); T.add(a); const r = [chTrkWant(c).on, chTrkCan()]; T.delete(a); r.push(chTrkWant(c).on, chTrkCan()); if(had) T.add(a);
      ssoOn.show = o[0]; sso.scp = o[1]; ssoOnHidden = o[2]; it.on = o[3]; return r; }""", A)
    check(d3 == [True, True, False, False], f'6, 092 (D3), 105 (F3): a hidden tab keeps reading a tracked character\'s online status, not an untracked one\'s ({d3})')
    own = pg.evaluate("(a) => { const f = sh.front; sh.front = ''; const ids = shMyPilots().map(x => x.sys); const r = ids.length ? [shPilotsAt(ids[0]).length, shPilotsIn(ids[0]).length] : null; sh.front = f; return r; }")
    check(own and own[0] == 0 and own[1] >= 1, f'6, 092: your own map follows the same setting: unknown pilots hidden by default ({own})')
    # Remove (097: the trash button) asks first; Cancel changes nothing; yes revokes and sends a here without it
    pg.click(f'#eveTab [data-chc="rm"][data-id="{A}"]'); pg.wait_for_timeout(150)
    a1 = pg.evaluate("!!document.querySelector('#eveTab .sh-confirm')")
    pg.click('#eveTab [data-chc="no"]'); pg.wait_for_timeout(150)
    a2 = pg.evaluate("[!document.querySelector('#eveTab .sh-confirm'), shTrack().has(%d), !!sso.who]" % A)
    nr = len(BR.sent)
    pg.click(f'#eveTab [data-chc="rm"][data-id="{A}"]'); pg.wait_for_timeout(100); pg.click('#eveTab [data-chc="yes"]'); pg.wait_for_timeout(500)
    a3 = pg.evaluate("[!!sso.who, shTrack().has(%d), shTrack().has(%d)]" % (A, D))
    h2 = [m for s_, m in BR.sent[nr:] if isinstance(m, dict) and m.get('t') == 'here']
    rv = ctx.__dict__.get('revoked', [])
    check(a1 and a2 == [True, True, True] and a3 == [False, False, True] and h2 and all(p_['id'] != A for p_ in h2[-1]['pilots']) and any('madeUpRefresh' in x for x in rv),
          f'6: Remove asks first, Cancel changes nothing, yes logs out, revokes at CCP, stops its tracking and sends a here without it ({a2}, {a3}, {len(rv)} revoke)')
    pg.evaluate("() => closeProfile()")
    as_char(pg, A)
    # ---- 5: 4004, deleted
    pg.evaluate("() => { shFront().ws && shFront().ws.close(1000, 'check'); }"); live(pg, 8000)
    open_pop(pg, 'live'); pg.click('[data-sh="more"]'); pg.wait_for_timeout(150)
    pg.click('.ctx-menu >> text=Delete'); pg.wait_for_timeout(150)
    dask = pg.evaluate("[...document.querySelectorAll('[data-pop=\"live\"] .mys-danger')].map(b => b.textContent.trim())")
    pg.click('[data-pop="live"] .mys-danger'); pg.wait_for_timeout(800)
    gone = pg.evaluate("() => [sh.front, shList().maps.map(x => x.id), localStorage.getItem('tvWhSh:' + %s)]" % json.dumps(mid))
    check(dask and 'Delete' in dask[0] and gone[0] == '' and mid not in gone[1] and gone[2] is None, f'5, 8: Delete asks first; the map leaves Maps and this browser ({dask}, {gone[0]!r})')
    # ---- 9: no page errors
    for c_ in (ctx, ctx2, ctx3): c_.close()
    return errs + errs2 + errs3

def acl_seen(pg, name, role='member'):   # 094: type a name and wait for who it is (one match picked, or the answer)
    pg.fill('[data-sh-add]', name); pg.select_option('[data-sh-addrole]', role)
    return until(pg, "(n) => sh.hitFor === n.replace(/\\s+/g, ' ').trim().toLowerCase() && !!sh.hits && sh.look !== 'busy'", 4000, name)

HITS = "() => [...document.querySelectorAll('.sh-hit')].map(h => [h.dataset.shHit, h.getAttribute('aria-pressed'), (h.querySelector('.sh-nm') || {}).textContent, (h.querySelector('.sh-sub') || {}).textContent, !!h.querySelector('.sh-role')])"
ADD_OFF = "() => { const a = document.querySelector('[data-sh=\"add\"]'); return !a || a.disabled || a.getAttribute('aria-disabled') === 'true'; }"
NOTE = "() => [...document.querySelectorAll('.sh-addp .wh-note:not(.sh-sub)')].map(e => e.textContent).join(' | ')"
ACL = "() => (shFront().acl || []).map(e => e.kind + ':' + e.id + ':' + e.role).sort()"
SUBS = "() => { sh.col.clear(); shPaintPops(); return Object.fromEntries([...document.querySelectorAll('.sh-mem[data-sh-k]')].map(r => [r.dataset.shK, (r.querySelector('.sh-sub') || {}).textContent])); }"

def acl_cases(b):
    """094: the access list's Add shows who a name is first; every row's corporation and alliance; the search by them."""
    errs = []
    ESI_IDS.clear(); AFF_FAIL[0] = False
    ctx, pg = page(b, A, errs=errs, h=1300)
    wh(pg); create(pg, 'ACL map')
    s0 = pg.evaluate("window.__wsSent.length")
    open_pop(pg, 'live'); pg.click('[data-sh="addm"]'); pg.wait_for_timeout(150)
    # 1, 2: nothing asked while typing; one lookup after the pause; one match picked, shown with who it is (typed in lower case)
    pg.focus('[data-sh-add]'); pg.keyboard.type('mk pilot 9002', delay=30)
    n_typing = len(ESI_IDS)
    until(pg, "() => !!sh.hits && sh.look !== 'busy'", 3000)
    h1 = pg.evaluate(HITS)
    check(n_typing == 0 and len(ESI_IDS) == 1, f'094 1: no /universe/ids/ while typing, one after the pause ({n_typing}, {len(ESI_IDS)})')
    check(h1 == [[f'char:{B}', 'true', 'Mk Pilot 9002', 'Character · [MKEX] Mk Example Corp <MKAL>', False]] and not pg.evaluate(ADD_OFF),
          f'094 2: one match shown with its portrait, name and "Character · [CORP] Corp name <ALLY>", picked, Add on ({h1})')
    pg.press('[data-sh-add]', 'Enter')
    check(bool(until(pg, "() => (shFront().acl || []).some(e => e.id === %d && e.role === 'member')" % B)), '094 2: Enter adds the one picked, as the role picked')
    acl_seen(pg, 'Mk Pilot 9002')
    check(len(ESI_IDS) == 1, f'094 1: the same name again in the page\'s life asks nothing ({len(ESI_IDS)} lookups)')
    # the changed case 7: Enter before the answer shows who it is and adds nothing; the next Enter adds
    pg.fill('[data-sh-add]', 'Mk Pilot 9003'); pg.select_option('[data-sh-addrole]', 'viewer'); pg.press('[data-sh-add]', 'Enter'); pg.wait_for_timeout(700)
    e7 = [pg.evaluate("() => (shFront().acl || []).some(e => e.id === %d)" % C), pg.evaluate(HITS)]
    pg.press('[data-sh-add]', 'Enter')
    e7b = until(pg, "() => (shFront().acl || []).some(e => e.id === %d && e.role === 'viewer')" % C)
    check(e7[0] is False and len(e7[1]) == 1 and e7[1][0][0] == f'char:{C}' and bool(e7b), f'094 7: Enter pressed at once shows who it is and adds nothing; the second Enter adds ({e7})')
    # 3: a character and a corporation of one name: both, none picked, Add off; Enter adds nothing; the corporation pressed is the one added
    acl_seen(pg, 'Mk Twin', 'member')
    h3 = pg.evaluate(HITS); off3 = pg.evaluate(ADD_OFF); n3 = pg.evaluate(NOTE); acl3 = pg.evaluate(ACL)
    pg.press('[data-sh-add]', 'Enter'); pg.wait_for_timeout(400)
    same3 = pg.evaluate(ACL) == acl3
    pg.click(f'[data-sh-hit="corp:{CORP_T}"]'); pg.wait_for_timeout(120)
    f3 = pg.evaluate("() => [sh.pick, document.activeElement && document.activeElement.matches('[data-sh=\"add\"]')]")
    pg.click('[data-sh="add"]')
    got3 = until(pg, "() => (shFront().acl || []).some(e => e.kind === 'corp' && e.id === %d)" % CORP_T)
    check([h[0] for h in h3] == [f'char:{TWIN}', f'corp:{CORP_T}'] and all(h[1] == 'false' for h in h3) and off3 and '2 share this name' in n3 and same3,
          f'094 3: one name, a character and a corporation: both shown, the character first, none picked, Add off, Enter adds nothing ({h3}, {off3}, {n3!r})')
    check(h3[1][3] == 'Corporation · [TWIN] <MKAL> Mk Example Alliance' if len(h3) > 1 else False, f'094 3: the corporation\'s line ({h3[1][3] if len(h3) > 1 else None!r})')
    check(f3 == [f'corp:{CORP_T}', True] and bool(got3) and not pg.evaluate("() => (shFront().acl || []).some(e => e.id === %d)" % TWIN),
          f'094 3: the corporation pressed is picked, the focus on Add, and Add adds it, not the character ({f3})')
    # 4: typing on clears who it is and turns Add off before any answer
    acl_seen(pg, 'Mk Pilot 9004')
    pg.focus('[data-sh-add]'); pg.keyboard.press('End'); pg.keyboard.type('x')
    h4 = [pg.evaluate(HITS), pg.evaluate(ADD_OFF)]
    check(h4 == [[], True], f'094 4: a key pressed clears the preview and turns Add off at once ({h4})')
    # 5: a slow answer for one name that comes back after the field changed is dropped
    pg.evaluate("() => { const f = resolveNamesToIds; window.__rn = f; window.resolveNamesToIds = async (n) => { if(String(n[0]).toLowerCase() === 'mk slow') await new Promise(r => setTimeout(r, 1500)); return f(n); }; }")
    pg.fill('[data-sh-add]', 'Mk Slow'); until(pg, "() => sh.look === 'busy'", 2000)
    acl_seen(pg, 'Mk Pilot 9004'); pg.wait_for_timeout(1800)
    h5 = pg.evaluate(HITS)
    check([h[0] for h in h5] == [f'char:{D}'] and pg.evaluate("sh.hitFor") == 'mk pilot 9004', f'094 5: a late answer for an earlier name is dropped ({h5})')
    pg.evaluate("() => { window.resolveNamesToIds = window.__rn; }")
    pg.press('[data-sh-add]', 'Enter'); until(pg, "() => (shFront().acl || []).some(e => e.id === %d)" % D)
    acl_seen(pg, 'Mk Slow'); pg.press('[data-sh-add]', 'Enter'); until(pg, "() => (shFront().acl || []).some(e => e.id === %d)" % SLOW)
    # a corporation refused as Admin (today's line), then added as a Viewer
    acl_seen(pg, 'Mk Example Corp', 'admin'); pg.press('[data-sh-add]', 'Enter'); pg.wait_for_timeout(300)
    e9 = pg.evaluate("(document.querySelector('.sh-addp .sh-err') || {}).textContent || ''")
    pg.select_option('[data-sh-addrole]', 'viewer'); pg.press('[data-sh-add]', 'Enter')
    got9 = until(pg, "() => (shFront().acl || []).some(e => e.id === %d && e.role === 'viewer')" % CORP_B)
    check('only characters can be Admins' in e9 and bool(got9), f'094: a corporation refused as Admin, saying why; as a Viewer added ({e9!r})')
    # 7: no match
    acl_seen(pg, 'MKEX')
    n7 = pg.evaluate("() => { const e = document.querySelector('.sh-addp .sh-err'); return e ? [e.getAttribute('role'), e.textContent] : null; }")
    check(n7 and n7[0] == 'alert' and 'No character, corporation or alliance is named “MKEX”' in n7[1] and pg.evaluate(ADD_OFF), f'094 7: no match: the line (an alert), Add off ({n7})')
    acl_seen(pg, 'Mk Lone Corp'); pg.press('[data-sh-add]', 'Enter'); until(pg, "() => (shFront().acl || []).some(e => e.id === %d)" % CORP_N)
    acl_seen(pg, 'Mk Example Alliance'); pg.press('[data-sh-add]', 'Enter'); until(pg, "() => (shFront().acl || []).some(e => e.id === %d)" % ALLY)
    # 6: already on the list: its role icon and the line; Add with another role changes it
    acl_seen(pg, 'Mk Pilot 9002', 'viewer')
    h6 = pg.evaluate(HITS); n6 = pg.evaluate(NOTE)
    pg.click('[data-sh="add"]')
    got6 = until(pg, "() => (shFront().acl || []).some(e => e.id === %d && e.role === 'viewer')" % B)
    d6 = pg.evaluate("(document.querySelector('.sh-addp .sh-done') || {}).textContent || ''")
    check(h6 and h6[0][4] and 'Already on the list as Member' in n6 and bool(got6) and 'was on the list already' in d6, f'094 6: already on the list: its role, the line, Add changes the role ({h6}, {n6!r}, {d6!r})')
    # 8: every row's second line
    until(pg, "() => (shFront().acl || []).every(e => sh.aff.has(shAk(e))) && !sh.affBusy", 4000)
    sub = pg.evaluate(SUBS)
    want8 = {f'char:{A}': '[MKEX] Mk Example Corp <MKAL>', f'char:{C}': '[MKLN] Mk Lone Corp', f'corp:{CORP_B}': '[MKEX] <MKAL> Mk Example Alliance',
             f'corp:{CORP_N}': '[MKLN] No alliance', f'alliance:{ALLY}': 'Alliance <MKAL>'}
    check(all(sub.get(k) == v for k, v in want8.items()), f'094 8: each row\'s corporation and alliance ({ {k: sub.get(k) for k in want8} })')
    tt = pg.evaluate("() => [...document.querySelectorAll('.sh-mem[data-sh-k] .sh-sub')].every(e => ['Character', 'Corporation', 'Alliance'].includes(e.title))")
    check(tt, '094 8: the kind word in each row\'s hover')
    # a list changed while its lookups run is looked up once they're done
    pg.evaluate("() => { const f = saAffiliation; window.__sa = f; window.saAffiliation = async (ids) => { await new Promise(r => setTimeout(r, 600)); return f(ids); }; sh.aff.delete('char:%d'); shAclAff(shFront()); }" % C)
    pg.wait_for_timeout(100)
    pg.evaluate("() => { sh.aff.delete('char:%d'); shAclAff(shFront()); }" % D)
    more = until(pg, "() => sh.aff.has('char:%d') && sh.aff.has('char:%d') && !sh.affBusy" % (C, D), 4000)
    pg.evaluate("() => { window.saAffiliation = window.__sa; }")
    check(bool(more), '094 8: members the list gains while its lookups run get their line once those are done')
    AFF_FAIL[0] = True
    pg.evaluate("() => { for(const k of [...sh.aff.keys()]) if(k.startsWith('char:')) sh.aff.delete(k); shAclAff(shFront()); }")
    until(pg, "() => !sh.affBusy", 3000); pg.wait_for_timeout(200)
    sub2 = pg.evaluate(SUBS); AFF_FAIL[0] = False
    check(sub2.get(f'char:{A}') == 'Character' and sub2.get(f'char:{C}') == 'Character' and sub2.get(f'corp:{CORP_N}') == '[MKLN] No alliance',
          f'094 8: the affiliation lookup failing: characters keep their kind word, corporations their line ({sub2.get(f"char:{A}")!r}, {sub2.get(f"corp:{CORP_N}")!r})')
    pg.evaluate("() => { sh.aff.clear(); shAclAff(shFront()); }"); until(pg, "() => (shFront().acl || []).every(e => sh.aff.has(shAk(e))) && !sh.affBusy", 4000)
    # 9: the search by corporation ticker and alliance name
    pg.fill('[data-sh-q]', 'mkln'); pg.wait_for_timeout(150)
    q1 = sorted(pg.evaluate(SUBS))
    pg.fill('[data-sh-q]', 'Mk Example Alliance'); pg.wait_for_timeout(150)
    q2 = sorted(pg.evaluate(SUBS))
    pg.fill('[data-sh-q]', ''); pg.wait_for_timeout(100)
    check(q1 == sorted([f'char:{C}', f'corp:{CORP_N}']), f'094 9: a corporation\'s ticker finds its members ({q1})')
    check(q2 == sorted([f'char:{A}', f'char:{B}', f'char:{D}', f'char:{SLOW}', f'corp:{CORP_B}', f'corp:{CORP_T}', f'alliance:{ALLY}']), f'094 9: an alliance\'s name finds its members and its corporations ({q2})')
    # 10: nothing new on the socket: the adds' acl messages only, no names
    sent = [json.loads(x) for x in pg.evaluate("(s) => window.__wsSent.slice(s)", s0) if x.startswith('{')]
    kinds = sorted({m.get('t') for m in sent}); names = [m for m in sent if 'Mk ' in json.dumps(m) or 'MK' in json.dumps(m)]
    check(set(kinds) <= {'acl', 'here', 'ping', 'hello', 'ops'} and not names and all(set(m) <= {'t', 'kind', 'id', 'role', 'seq'} for m in sent if m.get('t') == 'acl'),
          f'094 10: the socket carries only acl messages for the adds, no names ({kinds}, {names[:1]})')
    ctx.close()
    # 11: 390 px
    ctx, pg = page(b, A, w=390, h=844, touch=True, errs=errs)
    wh(pg); create(pg, 'ACL phone')
    (pg.tap('.wh-whob') if not pop_open(pg, 'live') else None); pg.wait_for_timeout(250); pg.tap('[data-sh="addm"]'); pg.wait_for_timeout(150)
    acl_seen(pg, 'Mk Twin')
    hs = pg.evaluate("() => [...document.querySelectorAll('.sh-hit')].map(e => Math.round(e.getBoundingClientRect().height))")
    sx = pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    check(len(hs) == 2 and all(h >= 44 for h in hs) and sx, f'094 11: 390 px: the matches 44 px, no sideways scroll ({hs}, {sx})')
    ctx.close()
    return errs

ACL_MUTANTS = [
    ('094: Enter adds without showing who it is first', "if(sh.hitFor !== shAddKey(v) || !sh.hits){ await shAddLook(v); return; }", "if(sh.hitFor !== shAddKey(v) || !sh.hits){ await shAddLook(v); if(!sh.pick) return; }"),
    ('094: the first of two matches picked', "sh.pick = hits.length === 1 ? shAk(hits[0]) : '';", "sh.pick = hits.length ? shAk(hits[0]) : '';"),
    ('094: no generation check', "if(gen !== sh.lookGen) return null;   // the field changed", "if(false) return null;   // the field changed"),
    ('094: the preview kept while typing on', "if(k !== sh.hitFor) shAddReset();", "if(k !== sh.hitFor) clearTimeout(sh.lookT);"),
    ('094: the search by name only', "hit: q ? all.filter(e => shFindText(e).includes(q)) : all", "hit: q ? all.filter(e => shNm(e).toLowerCase().includes(q)) : all"),
    ('094: the second line always the kind word', "  if(!a) return K;\n", "  return K;\n"),
    ('094: a list changed during its lookups left without its line', "if(sh.affBusy){ sh.affMore = true; return; }", "if(sh.affBusy) return;"),
]

# 095 (Project doc roadmap/conn-menu-plan.md, D9, D10, D14, D16; the owner: "Translate for old tabs (Recommended)"): life's new values and when it
# was set travel between members; a page still on proto 1 (today's page: SH_PROTO 1, a whole op refused for an unknown field) keeps every
# connection, reads the new values rounded up and never sees lt; an old page's life clears the time for everyone; the new page reads leniently
OLD_PAGE = [None]
def old_page_src():
    src = PAGE_SRC.replace("SH_PROTO = 3, SH_OPS_MAX", "SH_PROTO = 1, SH_OPS_MAX")   # 107: proto 3 now; a proto-1 page is refused
    src = src.replace("if(!Object.prototype.hasOwnProperty.call(spec, k)) continue; const c = spec[k](v); if(c === null) continue; out[k] = c; }",
                      "if(!Object.prototype.hasOwnProperty.call(spec, k)) return null; const c = spec[k](v); if(c === null) return null; out[k] = c; }")
    for x in ("lt4h5: ['<4.5h'", "lt12h: ['<12h'", "lt16h: ['<16h'", "lt2d: ['<48h'"):   # today's page knows only lt1d, eol, lt1h
        i = src.index(x); j = src.index("], ", i) + 3; src = src[:i] + src[j:]
    src = src.replace("  lt: (v) => v === '' || (Number.isInteger(v) && v > 0 && v <= Date.now() + 120e3) ? v : null};", "};")
    return src
LNK = "([a, b]) => { const l = whLinkOf(a, b); return l ? {life: l.life || '', lt: l.lt || 0, mass: l.mass || '', end: (whEnd(l, a) || {}).sig || ''} : null; }"
def open_map(pg, mid):
    wh(pg); pg.click('.wh-mapb'); until(pg, "(m) => !!document.querySelector('.sh-mapi[data-sh-open=\"' + m + '\"]')", 5000, mid)
    pg.click(f'.sh-mapi[data-sh-open="{mid}"]'); live(pg)

def life_cases(b):
    errs = []
    ctx, pg = page(b, A, errs=errs, h=1100)
    mid = create(pg, 'Life map')
    j1, j2 = J(pg, 'J100001') or pg.evaluate("whTable().ids.filter(i => whIsJ(i))[0]"), J(pg, 'J100002') or pg.evaluate("whTable().ids.filter(i => whIsJ(i))[1]")
    at = pg.evaluate("Date.now() - 8 * 3600e3")
    pg.evaluate("([a, b, t]) => { whAddSys(a); whAddSys(b); const l = whAddLink(a, b); whEndSet(l, a, 'ABC-123', 'K162'); whLifeSet(l, 'lt16h', t); whSave(); whEndSave(); }", [j1, j2, at])
    live(pg); pg.wait_for_timeout(300)
    ctx2, pg2 = page(b, A, errs=errs); open_map(pg2, mid)
    v2 = until(pg2, "(x) => { const l = whLinkOf(x[0], x[1]); return l && l.life ? {life: l.life, lt: l.lt} : null; }", 4000, [j1, j2])
    check(v2 == {'life': 'lt16h', 'lt': at}, f'095 1: another member reads < 16 h with the same moment it was set ({v2})')
    PAGE[0] = OLD_PAGE[0]
    try: ctx3, pg3 = page(b, A, errs=errs)
    finally: PAGE[0] = PAGE_SRC
    open_map(pg3, mid)
    # 107 (P3): proto 1 (pages before v2026.12.12.3) is refused: the page says to reload, keeps its last copy, and doesn't reconnect
    o = until(pg3, "() => shFront() && shFront().why === 'old'", 5000)
    txt = pg3.evaluate("() => shLiveHtml(shFront())") if o else ''
    check(pg3.evaluate("SH_PROTO") == 1 and o and 'older than the shared map' in txt, f'095 2, 107: a page on proto 1 is told to reload ({o}, {txt[:80]!r})')
    ok = pg.evaluate("([a, b]) => { const c = shCheck({op: 'link', a, b, f: {mass: 'critical', zz: 1, life: 'lt99'}}); return !!c && JSON.stringify(c.f) === '{\"mass\":\"critical\"}' && !!shCheck({op: 'link+', a, b, f: {zz: 1}}); }", [j1, j2])
    check(ok, '095 4: the new page reads arrivals leniently: an unknown field or value is left out, the rest kept')
    for c in (ctx3, ctx2, ctx): c.close()
    return errs

LIFE_MUTANTS = [
    ('095: lt not sent to the shared map', "if(l.life && l.lt) f.lt = l.lt; if(l.dr) f.dr = true; W.links", "if(l.dr) f.dr = true; W.links"),
    ('095: lt not read from the shared map', "if(f.life && f.lt) l.lt = f.lt; if(f.dr) l.dr = true; st.links.push(l);", "if(f.dr) l.dr = true; st.links.push(l);"),
    ('095: arrivals strict again', "if(!Object.prototype.hasOwnProperty.call(spec, k)) continue; const c", "if(!Object.prototype.hasOwnProperty.call(spec, k)) return null; const c"),
]

# 108 (Project doc roadmap/sh-online-count-plan.md section 9; the owner: "show N online, N offline"): who's on counts who EVE says is online.
# `who` and `here` are handed to the page's own reader (shMsg) as the server would send them; made-up "Mk …" characters, never a live call.
ON_IDS = [9101, 9102, 9103, 9104, 9105, 9106, 9107, 9108, 9109]
ON_NM = ['Mk Alpha', 'Mk Bravo', 'Mk Charlie', 'Mk Delta', 'Mk Echo', 'Mk Foxtrot', 'Mk Golf', 'Mk Hotel', 'Mk India']   # initials MA..MI tell the faces apart (no portraits here)
# mixed: online 2, 5, 8 (not the lowest ids, so "online first" shows); logged off with places 0, 3; a place without on 6; no place 1, 4, 7
ON_SCENES = {'mixed': (range(9), {2: True, 5: True, 8: True, 0: False, 3: False, 6: None}),
             'all': (range(3), {0: True, 1: True, 2: True}),
             'none': (range(4), {0: False, 1: False})}
ON_FEED = """([who, here]) => { const m = shFront(), J = whTable().ids.filter(i => whIsJ(i)).slice(0, 3);
  if(who) shMsg(m, JSON.stringify({t: 'who', who}));
  shMsg(m, JSON.stringify({t: 'here', here: here.map(([id, name, on], k) => ({id, name, sys: J[k % 3], ...(on === null ? {} : {on})}))})); }"""
ON_PILL = """() => { const b = document.querySelector('.wh-topl .wh-whob'); if(!b) return null;
  const lab = [...b.querySelectorAll('.mys-use-long, .mys-use-short')].filter(s => s.offsetParent), r = b.getBoundingClientRect();
  const faces = [...b.querySelectorAll('.sh-av')].map(a => a.classList.contains('sh-more-n') ? a.textContent : [(a.querySelector('img') ? a.querySelector('img').dataset.initials : a.textContent), a.classList.contains('sh-avoff'), getComputedStyle(a).opacity]);
  return {text: lab.length ? lab.map(s => s.textContent).join('|') : b.lastElementChild.textContent, spans: lab.length, faces, h: Math.round(r.height)}; }"""
ON_PANEL = """() => { const p = document.querySelector('.wh-pop[data-pop="live"]'); if(!p || p.hidden) return null;
  return {heads: [...p.querySelectorAll('.sh-h')].map(e => e.textContent).filter(t => t === 'Online' || t === 'Offline' || t === 'On now'),
          rows: [...p.querySelectorAll('.sh-on')].map(e => e.textContent), unk: [...p.querySelectorAll('.wh-note')].map(e => e.textContent).filter(t => t.startsWith('Status unknown'))}; }"""
def on_scene(pg, sc, who=True):
    ix, st = ON_SCENES[sc]
    w = [{'id': ON_IDS[i], 'name': ON_NM[i]} for i in ix] if who else None
    pg.evaluate(ON_FEED, [w, [[ON_IDS[i], ON_NM[i], on] for i, on in sorted(st.items())]]); pg.wait_for_timeout(120)

def on_cases(b):
    errs = []
    ctx, pg = page(b, A, errs=errs, h=1100)
    create(pg, 'Online map')
    on_scene(pg, 'mixed'); p = pg.evaluate(ON_PILL)
    check(p and p['text'] == '3 online, 6 offline' and p['spans'] == 1, f'108 1: 1440 px: the pill reads "3 online, 6 offline", one of its two forms shown ({p and (p["text"], p["spans"])})')
    fids = [f[0] for f in p['faces'][:3]] if p else []
    check(p and fids == ['MC', 'MF', 'MI'] and not any(f[1] for f in p['faces'][:3]) and p['faces'][3] == '+6', f'108 2: the online faces first, then +6 ({p and p["faces"]})')
    open_pop(pg, 'live'); q = pg.evaluate(ON_PANEL)
    check(q and q['heads'] == ['Online', 'Offline'] and 'Mk Charlie' in q['rows'][0] and 'Mk Alpha' in q['rows'][1], f'108 5: the panel: Online, then Offline, no On now ({q and (q["heads"], q["rows"])})')
    check(q and q['unk'] and q['unk'][0].startswith('Status unknown: Mk Bravo, Mk Echo and 2 more (') and 'logged off with the location kept private' in q['unk'][0],
          f'108 4: unknown (no place, or a place without on) offline and named; logged off with a place not named (D9 wording) ({q and q["unk"]})')
    pg.evaluate("() => whPopClose()"); open_pop(pg, 'maps')
    mr = pg.evaluate("(id) => (document.querySelector('.sh-mapi[data-sh-open=\"' + id + '\"]') || {}).textContent || ''", pg.evaluate("sh.front"))
    check('Shared. Admin. 3 online, 6 offline' in mr, f'108 6: the Maps list\'s row: "3 online, 6 offline" ({mr!r})')
    pg.evaluate("() => whPopClose()")
    # 8: one pilot changes to online in a here message, nothing else
    pg.evaluate(ON_FEED, [None, [[ON_IDS[i], ON_NM[i], True if i == 3 else on] for i, on in sorted(ON_SCENES['mixed'][1].items())]]); pg.wait_for_timeout(120)
    p = pg.evaluate(ON_PILL)
    check(p and p['text'] == '4 online, 5 offline', f'108 8: a here message alone repaints the pill ({p and p["text"]!r})')
    # 3: zeros; 2: nobody online, the faces dimmed as 092's rows are
    on_scene(pg, 'all'); p = pg.evaluate(ON_PILL)
    check(p and p['text'] == '3 online', f'108 3: a zero offline is left out ({p and p["text"]!r})')
    open_pop(pg, 'live'); q = pg.evaluate(ON_PANEL); pg.evaluate("() => whPopClose()")
    check(q and q['heads'] == ['Online'] and not q['unk'], f'108 5: no Offline row when everyone is online ({q and q["heads"]})')
    on_scene(pg, 'none'); p = pg.evaluate(ON_PILL)
    check(p and p['text'] == '0 online, 4 offline', f'108 3: a zero online is kept ({p and p["text"]!r})')
    check(p and len(p['faces']) >= 3 and all(f[1] and abs(float(f[2]) - 0.55) < 0.01 for f in p['faces'][:3]), f'108 2: nobody online: the faces dimmed (sh-avoff, .55) ({p and p["faces"][:3]})')
    open_pop(pg, 'live'); q = pg.evaluate(ON_PANEL); pg.evaluate("() => whPopClose()")
    check(q and q['heads'] == ['Offline'] and q['unk'] and q['unk'][0].startswith('Status unknown: Mk Charlie and Mk Delta ('), f'108 5: no Online row when nobody is online ({q and (q["heads"], q["unk"])})')
    # 7: a Viewer and a map not connected keep their words
    pg.evaluate("() => { const m = shFront(); m.role = 'viewer'; shPaint(); }"); v = (pg.evaluate(ON_PILL) or {}).get('text')
    pg.evaluate("() => { const m = shFront(); m.role = 'admin'; m.conn = 'connecting'; shPaint(); }"); o = (pg.evaluate(ON_PILL) or {}).get('text')
    pg.evaluate("() => { const m = shFront(); m.conn = 'live'; shPaint(); }")
    check(v == 'Viewer, read-only' and o == 'Offline, read-only', f'108 7: Viewer and not connected unchanged ({v!r}, {o!r})')
    ctx.close()
    # 1: a phone: the short form, the pill 44 px, no sideways scroll
    ctx, pg = page(b, A, w=390, h=844, touch=True, errs=errs)
    create(pg, 'Online phone'); on_scene(pg, 'mixed'); p = pg.evaluate(ON_PILL)
    sx = pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    check(p and p['text'] == '3 on · 6 off' and p['spans'] == 1 and p['h'] >= 44 and sx, f'108 1: 390 px: "3 on · 6 off", one form shown, 44 px, no sideways scroll ({p and (p["text"], p["spans"], p["h"])}, {sx})')
    ctx.close()
    return errs

ON_MUTANTS = [
    ('108: the pill counts who (as before)', "<span>${shOnPillHtml(m, live, s)}</span>", "<span>${escapeHtml(!live ? 'Offline, read-only' : m.role === 'viewer' ? 'Viewer, read-only' : m.who.length + ' on')}</span>"),
    ('108: faces in who\'s order', "${shFacesHtml(s.all, 3)}", "${shFacesHtml(m.who, 3)}"),
    ('108: offline faces not dimmed', "x.off ? 'sh-avoff' : ''", "''"),
    ('108: a zero online dropped too', "(b ? `${a} online, ${b} offline` : `${a} online`)", "(b ? (a ? `${a} online, ${b} offline` : `${b} offline`) : `${a} online`)"),
    ('108: unknown counted as online', "if(x && x.on === true) on.push(w)", "if(x && x.on !== false) on.push(w)"),
    ('108: the Maps list counts who (as before)', "${live ? ' ' + shOnText(shOnSplit(m), false) : ''}", "${live ? ` ${m.who.length} on now` : ''}"),
    ('108: no unknown line', "${shOnUnkHtml(unk)}</div>", "</div>"),
    ('108: no long and short forms', "<span class=\"mys-use-long\">${escapeHtml(shOnText(s, false))}</span><span class=\"mys-use-short\">${escapeHtml(shOnText(s, true))}</span>", "${escapeHtml(shOnText(s, false))}"),
]

def phone(b):
    errs = []
    ctx, pg = page(b, A, w=390, h=844, touch=True, errs=errs)
    wh(pg); mid = create(pg, 'Phone map')
    sizes = pg.evaluate("() => [...document.querySelectorAll('.wh-mapb, .wh-whob')].map(e => Math.round(e.getBoundingClientRect().height))")
    (pg.tap('.wh-whob') if not pop_open(pg, 'live') else None); pg.wait_for_timeout(250)
    inner = pg.evaluate("() => [...document.querySelectorAll('[data-pop=\"live\"] .sh-ico, [data-pop=\"live\"] .x-close, [data-pop=\"live\"] .sh-rbar button')].filter(e => e.offsetParent).map(e => Math.round(Math.min(e.getBoundingClientRect().height, e.getBoundingClientRect().width)))")
    sx = pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    check(all(s >= 44 for s in sizes) and inner and all(s >= 44 for s in inner) and sx, f'9: 390 px: the top left and the map\'s panel 44 px, no sideways scroll ({sizes}, {inner}, {sx})')
    pg.evaluate("() => whPopClose()"); pg.tap('.wh-mapb'); pg.wait_for_timeout(200)
    ms = pg.evaluate("() => [...document.querySelectorAll('[data-pop=\"maps\"] .sh-mapi, [data-pop=\"maps\"] .sh-ico')].filter(e => !e.hidden).map(e => Math.round(e.getBoundingClientRect().height))")
    check(len(ms) >= 4 and all(s >= 44 for s in ms), f'9: 390 px: Maps\' rows and icons 44 px ({ms})')
    ctx.close()
    ctx, pg = page(b, A, w=1440, errs=errs); wh(pg)
    check(pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), '9: 1440 px: no sideways scroll')
    ctx.close()
    return errs

MUTANTS = [
    ('the save guard gone: tvWhChain written with a shared map in front', "function whSave(){ if(shHeld()) return; try{", "function whSave(){ shHeld(); try{"),
    ('a Viewer\'s edit sent', "function shRo(m){ return !!m && (m.conn !== 'live' || !['admin', 'manager', 'member'].includes(m.role)); }", "function shRo(m){ return !!m && m.conn !== 'live'; }"),
    ('an emptied field not sent', "if(J(a[k]) !== J(b[k])) f[k] = k in b ? b[k] : '';", "if(J(a[k]) !== J(b[k]) && k in b) f[k] = b[k];"),
    ('Ctrl+V sending while read-only', "function whSgSave(){ if(shHeld()) return;", "function whSgSave(){ if(sh && sh.front && !sh.swap){ const m = shFront(); if(shRo(m)){ const W = shToWire(shTake()); shQueue(m, shDiff(m.shown || shView(m), W)); m.shown = W; return; } return shEdited(); }"),
    ('the token sent to /maps/mine', "shFetch('/maps/mine', {ticket: (await shAuth()).ticket})", "shFetch('/maps/mine', {ticket: (await shAuth()).ticket, token: await ssoAccess()})"),
    ('092: a logged-off character\'s place sent', "shShownHere(m, x.id) && (x.on !== false || e.off)", "shShownHere(m, x.id)"),
    ('092: an online answer fresh for 3 minutes only', 'const SH_ON_FRESH_MS = 300000;', 'const SH_ON_FRESH_MS = 180000;'),
    ('092: an online answer fresh for an hour', 'const SH_ON_FRESH_MS = 300000;', 'const SH_ON_FRESH_MS = 3600e3;'),
    ('092: every pilot shown whatever the setting', "function shPilotsAt(id){ const L = shPilotsIn(id); return shPilAll() ? L : L.filter(x => x.on === true); }", "function shPilotsAt(id){ return shPilotsIn(id); }"),
    ('092: here\'s on not kept', "...(typeof x.on === 'boolean' ? {on: x.on} : {}), ...(Number.isFinite(x.at)", "...(Number.isFinite(x.at)"),
    ('105 (F3): a tracked character not read in a hidden tab', "!(sel && ssoOn.stop) && (tr || (ssoOn.show", "!(sel && ssoOn.stop) && ((ssoOn.show"),
    ('two characters sharing a last system', "const prev = t.last; t.last = sys;", "const prev = sh.lastAny || t.last; sh.lastAny = sys; t.last = sys;"),
]

def main():
    global BR, fails
    with sync_playwright() as p:
        b = p.chromium.launch()
        BR = Bridge()
        try:
            OLD_PAGE[0] = old_page_src()
            ONLY = {'--acl-only': acl_cases, '--life-only': life_cases, '--on-only': on_cases}
            only = next((f for k, f in ONLY.items() if k in sys.argv), None)
            errs = only(b) if only else cases(b) + phone(b) + acl_cases(b) + life_cases(b) + on_cases(b)   # --acl-only: 094's cases alone; --life-only: 095's; --on-only: 108's
        finally:
            BR.stop()
        check(not errs, f'9: no page errors ({errs[:3]})')
        if '--no-mutants' not in sys.argv:
            real = fails
            for name, old, new in ([] if only else MUTANTS):
                if PAGE_SRC.count(old) != 1: print(f'FAIL mutant "{name}": its text is not in the page once'); real += 1; continue
                PAGE[0] = PAGE_SRC.replace(old, new); fails = 0
                BR = Bridge()
                out = sys.stdout; sys.stdout = open(os.devnull, 'w')
                try:
                    try: cases(b)
                    except Exception: fails += 1
                finally:
                    sys.stdout.close(); sys.stdout = out; BR.stop()
                print(('ok   ' if fails else 'FAIL ') + f'mutant "{name}" fails the check')
                if not fails: real += 1
            for name, old, new in ([] if only and only is not life_cases else LIFE_MUTANTS):   # 095: run against its own cases only
                if PAGE_SRC.count(old) != 1: print(f'FAIL mutant "{name}": its text is not in the page once'); real += 1; continue
                PAGE[0] = PAGE_SRC.replace(old, new); fails = 0
                BR = Bridge()
                out = sys.stdout; sys.stdout = open(os.devnull, 'w')
                try:
                    try: life_cases(b)
                    except Exception: fails += 1
                finally:
                    sys.stdout.close(); sys.stdout = out; BR.stop()
                print(('ok   ' if fails else 'FAIL ') + f'mutant "{name}" fails the check')
                if not fails: real += 1
            for name, old, new in ([] if only and only is not acl_cases else ACL_MUTANTS):   # 094: run against its own cases only
                if PAGE_SRC.count(old) != 1: print(f'FAIL mutant "{name}": its text is not in the page once'); real += 1; continue
                PAGE[0] = PAGE_SRC.replace(old, new); fails = 0
                BR = Bridge()
                out = sys.stdout; sys.stdout = open(os.devnull, 'w')
                try:
                    try: acl_cases(b)
                    except Exception: fails += 1
                finally:
                    sys.stdout.close(); sys.stdout = out; BR.stop()
                print(('ok   ' if fails else 'FAIL ') + f'mutant "{name}" fails the check')
                if not fails: real += 1
            for name, old, new in ([] if only and only is not on_cases else ON_MUTANTS):   # 108: run against its own cases only
                if PAGE_SRC.count(old) != 1: print(f'FAIL mutant "{name}": its text is not in the page once'); real += 1; continue
                PAGE[0] = PAGE_SRC.replace(old, new); fails = 0
                BR = Bridge()
                out = sys.stdout; sys.stdout = open(os.devnull, 'w')
                try:
                    try: on_cases(b)
                    except Exception: fails += 1
                finally:
                    sys.stdout.close(); sys.stdout = out; BR.stop()
                print(('ok   ' if fails else 'FAIL ') + f'mutant "{name}" fails the check')
                if not fails: real += 1
            fails = real; PAGE[0] = PAGE_SRC
        b.close()
    print(f'FAILURES: {fails}')
    sys.exit(1 if fails else 0)

if __name__ == '__main__':
    main()
