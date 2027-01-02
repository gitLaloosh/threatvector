"""Several characters, delivery 2 (build queue 097; Project doc roadmap/characters-d2-plan.md, section 18): saved logins, the Characters
tab, the switcher, the four login bugs, and the shared map's login waiting for the return from EVE (the owner's line on 097's queue file).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/characters_check.py [index.html]   -> 'FAILURES: N' (must be 0)

Never a live login (CLAUDE.md): CCP's login is the shared stand-in (sso_standin.py: keys made per run, made-up "Mk" characters, a revoke
ends the whole grant, renewals counted). Each case runs on the page and on a mutant (the page with that case's rule broken), which must
fail it. Cases:
   1 migration: a login an older tab kept (sessionStorage) is in tvChars and IndexedDB after a load, the sessionStorage keys gone, still
     logged in, nothing asked of CCP, no token in plain text in IndexedDB;
   2 two tabs need a token at once: one renewal (the Web Lock per character);
   3 bug 1: EVE refuses a renewal: the row says "EVE ended this login", nothing revoked;
   4 bug 2: tab A picks Mk Bravo: tab B follows, nothing revoked, no "logged out" line;
   5 bug 3: adding a second character revokes nothing, the first stays selected, "Added Mk Bravo." with Switch to it;
   6 a renewal refused while another tab stored a newer refresh token: once more with that one, not "log in again";
  6b the login check when the tab opens: the other saved characters renewed once (not the selected one, not one already ended), none
     again within the hour, a grant ended elsewhere shows on its row with nothing revoked, CCP down leaves the row as it was;
   7 Add character and Log in: a row's list right under its row, headed with its name, the row's button aside; Add character's list under
     the rows; six ticked; two unticked: the trip asks for four; an ended login's list ticked as its permissions were; a Local-log
     character's all ticked; every row button says Log in; coming back turns no feature switch on;
   8 Remove: the confirm, one revoke with that character's token, Your pilot to the next saved one, its tracking off, another tab hears it;
   9 Revoke all: a revoke per character, the database gone (key and all), tvChars empty, Your pilot cleared;
  10 the switcher: hidden with nothing saved, the characters with the selected ticked (menuitemradio, aria-checked), arrows and Esc, a pick
     switches Your pilot; 44 px items on a phone; since build queue 109 (ridden on 106; roadmap/sw-icons-plan.md, the owner: "add character
     and manage characters are treated like pilot names"): the list holds only the characters, Add character and Manage characters are two
     icons in the heading (32 px, 44 px on a phone), the first focus on a character, Add opens the Characters tab with its box open, Manage
     with it closed;
 10b a long list (20 saved, 1440 x 600 and 390 x 844): the menu inside the window, only the list scrolls, the heading stays at the top;
     scrolling the list (by code and by the wheel) leaves the menu open (its opener didn't move: 076's rule);
 10c the limit said before EVE: 20 saved, Add character (the icon and the tab's + Add character) and an unsaved Local-log character's Log in
     show the note, no permission list, no EVE button, nothing asked of CCP; 19 saved: the list and the button; Log in again on a saved
     character at 20: its list and button;
 10d other menus unchanged: a menu opened as Intel's group chip menu and the shared map's member menu open theirs (no tools) has no tools
     and focuses its first item;
  11 the shared map in front reconnects as the new character when you switch;
  12 a reload: logged in as the selected character with nothing fetched; one whose login ended shows the profile's banner;
  13 no sideways scroll at 390 px, no page errors;
  14 the shared map's login (shAuth) waits for the return from EVE: a map opened meanwhile gets the new login's token, not the old one.
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sa_mocks as M
from sso_standin import StandIn, STORE, DEV_ORIGIN, ALL, MK_A, MK_B, MK_C, MK_D, CHARS
from playwright.sync_api import sync_playwright

HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')),
                            os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
fails = []
def check(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what)
    if not ok: fails.append(what)

SI = StandIn()
ON, LOC, SHIP = 'esi-location.read_online.v1', 'esi-location.read_location.v1', 'esi-location.read_ship_type.v1'

def esi(route):   # the made-up Mk characters' corporation (sa_mocks' Example Corp); everything else to sa_mocks
    u = route.request.url
    if '/characters/affiliation/' in u:
        try: ids = json.loads(route.request.post_data or '[]')
        except Exception: ids = []
        out = [{'character_id': i, 'corporation_id': M.CORP, 'alliance_id': M.ALLIANCE} if i in CHARS else M.aff(i) for i in ids if i in CHARS or i in M.PILOTS]
        return route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps(out))
    return route.fallback()

# Saved characters as a login back from EVE leaves them (the store through the page's own functions), Your pilot the first
SEED = """async ([list, sel]) => {
  for(const c of list){ await chPut(c.id, {rt: c.rt, at: c.at || '', exp: c.exp || 0}); chSet(c.id, {name: c.name, st: c.st || 'ok', scp: c.scp || []}); }
  if(sel){ const c = chOf(sel); side.rec.pilot = {id: sel, name: c.name}; sideWrite(); chAdopt(c); renderSidePanel(); renderProfile(); }
}"""

def run_case(b, name, fn, html=None, w=1440):
    """One case on a fresh browser context; answers its problems (an empty list: the case holds)."""
    page = html or PAGE
    def serve(route):
        u = route.request.url.split('?')[0].split('#')[0]
        return route.fulfill(status=200, content_type='text/html; charset=utf-8', body=page) if u == DEV_ORIGIN + '/' else route.fulfill(status=404, body='')
    c = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 1000}, has_touch=w < 600)
    errs = []
    c.on('page', lambda pg: pg.on('pageerror', lambda e: errs.append(str(e))))
    M.route(c); c.route(re.compile(r'https://esi\.evetech\.net/.*'), esi)
    SI.reset(); SI.route(c)
    c.route(re.compile(r'^http://localhost:8000/.*'), serve)
    out = []
    def need(ok, msg):
        if not ok: out.append(msg)
    def new_page():
        pg = c.new_page(); pg.goto(DEV_ORIGIN + '/'); pg.wait_for_function("typeof chList === 'function'", timeout=10000); pg.wait_for_timeout(300); return pg
    try: fn(new_page, need)
    except Exception as e: out.append(f'error: {str(e).splitlines()[0][:120]}')
    if errs and not html: out.append(f'page errors {errs[:2]}')
    c.close()
    return out

def seed(pg, chars, sel=None):
    lst = []
    for cid, st, scp in chars:
        rt = SI.grant(cid, f'madeUpRefresh{cid}', scp)
        lst.append({'id': cid, 'name': CHARS[cid], 'rt': rt, 'st': st, 'scp': scp})
    pg.evaluate(SEED, [lst, sel])
def prof(pg): pg.evaluate("() => openProfile('eve')"); pg.wait_for_timeout(250)
def rows(pg): return pg.evaluate("() => [...document.querySelectorAll('#eveTab .sh-ch')].map(r => [r.querySelector('.sh-nm').childNodes[0].textContent.trim(), (r.querySelector('.pp-fs') || {}).textContent || '', [...r.querySelectorAll('button')].map(x => x.textContent.trim() || x.getAttribute('aria-label'))])")
def store(pg): return pg.evaluate(STORE)

# ---------------- the cases ----------------
def c1(new_page, need):
    pg = new_page()
    rt = SI.seed(pg, MK_A, [ON])
    k = store(pg); tok = [x for x in SI.LOG if x[0] == '/v2/oauth/token']
    need(k['list'] and [x['id'] for x in k['list']['chars']] == [MK_A], f"tvChars holds the old login ({k['list']})")
    need(len(k['raw']) == 1 and k['raw'][0]['keys'] == ['ct', 'id', 'iv'] and rt not in k['raw'][0]['ct'] and rt not in k['raw'][0]['json'], 'IndexedDB: one encrypted record, no token in plain text')
    need(not any(x in k['ss'] for x in ('tvSsoWho', 'tvSsoRefresh', 'tvSsoTab')), f"the sessionStorage keys gone ({sorted(k['ss'])})")
    need(k['who'] and k['who']['id'] == MK_A and not tok, f"still logged in, nothing asked of CCP ({k['who']}, {len(tok)} token requests)")
    a = pg.evaluate("() => ssoAccess().then(t => typeof t === 'string', e => 'err ' + e.message)")
    need(a is True and SI.renewals.get(MK_A) == 1, f"its token renews from the store ({a}, {SI.renewals})")

def c2(new_page, need):
    A = new_page(); seed(A, [(MK_A, 'ok', [ON])], MK_A); B = new_page()
    need(B.evaluate("() => !!sso.who && sso.who.id") == MK_A, 'the second tab uses the saved login')
    SI.set(hold='refresh_token', hold_n=2)
    for pg in (A, B): pg.evaluate("() => { sso.access = null; sso.exp = 0; window.__a = ssoAccess().then(t => 'ok', e => 'err ' + e.message); }")
    A.wait_for_timeout(800); n = SI.release(); A.wait_for_timeout(800)
    if SI.held: SI.release(); A.wait_for_timeout(600)
    r = [pg.evaluate("() => window.__a") for pg in (A, B)]
    need(r == ['ok', 'ok'] and SI.renewals.get(MK_A) == 1, f"two tabs at once: one renewal ({SI.renewals}, held {n}, {r})")

def c3(new_page, need):
    pg = new_page(); seed(pg, [(MK_A, 'ok', [ON])], MK_A)
    SI.end(MK_A); pg.evaluate("() => { sso.access = null; sso.exp = 0; return ssoAccess().catch(() => 0); }"); pg.wait_for_timeout(300)
    prof(pg); R = rows(pg)
    need(R and R[0][0] == 'Mk Alpha' and R[0][1] == 'EVE ended this login' and 'Log in' in R[0][2], f"the row: EVE ended this login, Log in ({R[:1]})")
    need(not SI.revokes, f'nothing revoked ({SI.revokes})')

def c4(new_page, need):
    A = new_page(); seed(A, [(MK_A, 'ok', []), (MK_B, 'ok', [])], MK_A); B = new_page()
    need(B.evaluate("() => sso.who && sso.who.id") == MK_A, 'tab B starts as Mk Alpha')
    A.evaluate(f"() => chUse({MK_B})"); B.wait_for_timeout(1200)
    s = B.evaluate("() => [sso.who && sso.who.id, side.rec.pilot && side.rec.pilot.id, (sso.note || {}).text || '']")
    need(s[0] == MK_B and s[1] == MK_B and 'logged out' not in s[2], f"tab B follows: Mk Bravo, no logged-out line ({s})")
    need(not SI.revokes, f'nothing revoked ({SI.revokes})')

def c5(new_page, need):
    pg = new_page(); seed(pg, [(MK_A, 'ok', [])], MK_A)
    msg = SI.login(pg, MK_B); prof(pg)
    s = pg.evaluate("() => [side.rec.pilot && side.rec.pilot.id, sso.who && sso.who.id, chList().map(c => c.id), (document.querySelector('#eveTab .sh-done') || {}).textContent || '']")
    need(s[0] == MK_A and s[1] == MK_A and s[2] == [MK_A, MK_B], f'the first stays selected; both saved ({s[:3]})')
    need('Added Mk Bravo.' in s[3] and 'Switch to it' in s[3], f'"Added Mk Bravo." with Switch to it ({s[3]!r})')
    need(not SI.revokes, f'nothing revoked ({SI.revokes})')

def c6(new_page, need):
    pg = new_page(); seed(pg, [(MK_A, 'ok', [ON])], MK_A)
    SI.grants[MK_A]['rts'] = {'madeUpNewerRefresh'}   # CCP knows only the newer token (another tab's renewal stored it)
    SI.set(hold='refresh_token', hold_n=1)
    pg.evaluate("() => { sso.access = null; sso.exp = 0; window.__a = ssoAccess().then(t => 'ok', e => 'err ' + e.message); }"); pg.wait_for_timeout(500)
    pg.evaluate(f"() => chPut({MK_A}, {{rt: 'madeUpNewerRefresh', at: '', exp: 0}})")   # meanwhile, the other tab stores the newer one
    SI.release(); pg.wait_for_timeout(1200)
    tk = [x[2].get('refresh_token') for x in SI.LOG if x[0] == '/v2/oauth/token']
    st = pg.evaluate(f"async () => [await window.__a, (chOf({MK_A}) || {{}}).st, !!sso.who]")
    need(st == ['ok', 'ok', True] and tk == ['madeUpRefresh%d' % MK_A, 'madeUpNewerRefresh'], f'refused, then once more with the newer token; still logged in ({st}, {tk})')

def c6b(new_page, need):
    pg = new_page(); seed(pg, [(MK_A, 'ok', []), (MK_B, 'ok', []), (MK_C, 'login', [])], MK_A)
    prof(pg); pg.wait_for_timeout(1200)
    need(SI.renewals == {MK_B: 1}, f'opening the tab: Mk Bravo renewed once, not the selected one or the ended one ({SI.renewals})')
    pg.evaluate(f"() => {{ closeProfile(false); return chPut({MK_B}, {{rt: 'madeUpRefresh{MK_B}', at: '', exp: 0}}); }}")   # its token used up: only the hour holds it back
    prof(pg); pg.wait_for_timeout(800)
    need(SI.renewals == {MK_B: 1}, f'opened again within the hour: nothing more ({SI.renewals})')
    SI.end(MK_B); pg.evaluate(f"() => {{ for(const c of chList()) c.chk = 0; chIdxSave(); }}"); pg.evaluate("() => closeProfile(false)"); pg.evaluate(f"() => chPut({MK_B}, {{rt: 'madeUpRefresh{MK_B}', at: '', exp: 0}})")
    prof(pg); pg.wait_for_timeout(1200); R = rows(pg)
    rb = [r for r in R if r[0] == 'Mk Bravo']
    need(rb and rb[0][1] == 'EVE ended this login' and not SI.revokes, f'a grant ended elsewhere: its row says so; nothing revoked ({rb}, {SI.revokes})')
    SI.grants[MK_B]['alive'] = True; pg.evaluate(f"() => {{ chSet({MK_B}, {{st: 'ok'}}); for(const c of chList()) c.chk = 0; chIdxSave(); closeProfile(false); }}")
    SI.set(token='html500'); prof(pg); pg.wait_for_timeout(1200)
    need((pg.evaluate(f"() => (chOf({MK_B}) || {{}}).st")) == 'ok', 'CCP down: the row as it was')

def c7(new_page, need):
    pg = new_page()
    pg.evaluate(f"() => {{ it.dir = {{}}; it.chars = new Map([[{MK_D}, {{id: {MK_D}, name: 'Mk Delta', sys: ''}}]]); }}")
    seed(pg, [(MK_A, 'ok', ALL), (MK_C, 'login', [x for x in ALL if x != SHIP])], MK_A)
    prof(pg)
    lbl = pg.evaluate("() => [...document.querySelectorAll('#eveTab .sh-ch [data-sso=\"relog\"], #eveTab .sh-ch [data-sso=\"add\"]')].map(b => b.textContent)")
    need(lbl == ['Log in', 'Log in'], f'every row login button says Log in ({lbl})')
    pg.click(f'#eveTab [data-sso="relog"][data-id="{MK_C}"]'); pg.wait_for_timeout(200)
    s = pg.evaluate("() => { const b = document.querySelector('.ch-addp'), r = b && b.previousElementSibling; return [b ? b.querySelector('.ch-addh').textContent : '', !!(r && r.classList.contains('sh-ch') && r.querySelector('.sh-nm').textContent.startsWith('Mk Charlie') && !r.querySelector('[data-sso=relog]')), Object.fromEntries([...document.querySelectorAll('[data-ch-perm]')].map(c => [c.dataset.chPerm, c.checked]))]; }")
    need(s[0] == 'Log in again: Mk Charlie' and s[1], f"an ended login's list right under its row, headed with its name, the row's button aside ({s[:2]})")
    need(s[2].get(SHIP) is False and all(v for k, v in s[2].items() if k != SHIP), f'ticked as its permissions were ({s[2]})')
    pg.click('#eveTab [data-sso="add-no"]'); pg.wait_for_timeout(100)
    pg.click(f'#eveTab [data-sso="add"][data-id="{MK_D}"]'); pg.wait_for_timeout(200)
    s = pg.evaluate("() => [document.querySelector('.ch-addp .ch-addh').textContent, [...document.querySelectorAll('[data-ch-perm]')].every(c => c.checked)]")
    need(s == ['Log in: Mk Delta', True], f"a Local-log character's list: all ticked ({s})")
    pg.click('#eveTab [data-sso="add-no"]'); pg.wait_for_timeout(100)
    pg.click('#eveTab .ch-bar [data-sso="add"]'); pg.wait_for_timeout(200)
    s = pg.evaluate("() => { const b = document.querySelector('.ch-addp'); return [b.querySelector('.ch-addh').textContent.trim(), !(b.previousElementSibling && b.previousElementSibling.classList.contains('sh-ch')), [...document.querySelectorAll('[data-ch-perm]')].map(c => c.checked)]; }")
    need(s[0] == 'Add a character' and s[1] and s[2] == [True] * 6, f"Add character's list under the rows, six ticked ({s})")
    pg.evaluate("() => { it.set.gameLoc = false; ssoOn.show = false; }")
    want = [x for x in ALL if x not in ('esi-corporations.read_contacts.v1', 'esi-alliances.read_contacts.v1')]
    SI.login(pg, MK_B, want)
    q = (SI.hits('/v2/oauth/authorize') or [(0, 0, {})])[-1][2]
    need(sorted(q.get('scope', '').split()) == sorted(want), f"two unticked: the trip asks for the other four ({q.get('scope')})")
    f = pg.evaluate("() => [!!it.set.gameLoc, !!ssoOn.show]")
    need(f == [False, False], f'coming back turns no feature switch on ({f})')

def c8(new_page, need):
    A = new_page(); seed(A, [(MK_A, 'ok', []), (MK_B, 'ok', [])], MK_A)
    A.evaluate(f"() => shTrackSet({MK_A}, true)"); B = new_page()
    SI.remove(A, MK_A)
    s = A.evaluate(f"() => [side.rec.pilot && side.rec.pilot.id, sso.who && sso.who.id, chList().map(c => c.id), shTrack().has({MK_A})]")
    need(len(SI.revokes) == 1 and SI.revokes[0] == (f'madeUpRefresh{MK_A}', MK_A), f"one revoke with Mk Alpha's token ({SI.revokes})")
    need(s == [MK_B, MK_B, [MK_B], False], f'Your pilot to the next saved one; its tracking off ({s})')
    B.wait_for_timeout(800)
    need(B.evaluate("() => chList().map(c => c.id)") == [MK_B], 'another tab hears it')

def c9(new_page, need):
    pg = new_page(); seed(pg, [(MK_A, 'ok', []), (MK_B, 'ok', []), (MK_C, 'login', [])], MK_A)
    prof(pg); pg.click('#eveTab [data-chc="all"]'); pg.wait_for_timeout(150); pg.click('#eveTab [data-chc="yes"]'); pg.wait_for_timeout(900)
    need(sorted(c for _, c in SI.revokes) == sorted([MK_A, MK_B, MK_C]), f'a revoke per character ({SI.revokes})')
    dbs = pg.evaluate("() => indexedDB.databases().then(l => l.map(d => d.name))")
    s = pg.evaluate("() => [localStorage.getItem('tvChars'), side.rec.pilot, !!sso.who]")
    need('tv-logins' not in dbs, f'the database gone, key and all ({dbs})')
    need(json.loads(s[0] or '{}').get('chars') == [] and s[1] is None and not s[2], f'tvChars empty, Your pilot cleared ({s})')

def c10(new_page, need, phone=False):
    pg = new_page()
    need(pg.evaluate("() => document.getElementById('profileSw').hidden") is True, 'nothing saved: no switcher')
    seed(pg, [(MK_A, 'ok', []), (MK_B, 'ok', []), (MK_C, 'login', [])], MK_A); pg.wait_for_timeout(200)
    sw = pg.query_selector('#profileSw'); bx = sw.bounding_box()
    need(sw.is_visible() and bx['height'] >= 44 and (bx['width'] >= 30 if phone else True), f'the switcher beside the Pilot lamp ({bx})')   # 143: 30 px wide on a phone, so the header keeps one row; still 44 tall
    sw.click(); pg.wait_for_timeout(200)
    first = pg.evaluate("() => document.activeElement && document.activeElement.textContent")
    need(first == '✓ Mk Alpha', f'the first focus on a character, not a tool ({first!r})')
    it_ = pg.evaluate("() => [...document.querySelectorAll('.ctx-menu .it-rp-btns button')].map(b => [b.textContent, b.getAttribute('role'), b.getAttribute('aria-checked'), Math.round(b.getBoundingClientRect().height)])")
    tl = pg.evaluate("() => [...document.querySelectorAll('.ctx-menu .it-rp-mh [data-ctx-t]')].map(b => [b.getAttribute('aria-label'), b.title, Math.round(b.getBoundingClientRect().height), b.classList.contains('sh-ico')])")
    need([x[0] for x in it_][:3] == ['✓ Mk Alpha', 'Mk Bravo', 'Mk Charlie log in again'] and it_[0][1] == 'menuitemradio' and it_[0][2] == 'true' and it_[1][2] == 'false', f'the characters, the selected ticked ({it_[:3]})')
    need(len(it_) == 3, f'the list holds only the characters ({[x[0] for x in it_]})')
    need([x[:2] for x in tl] == [['Add character…', 'Add character…'], ['Manage characters…', 'Manage characters…']] and all(x[3] for x in tl) and all(x[2] >= (44 if phone else 32) for x in tl),
         f'Add character and Manage characters as two icons in the heading, {44 if phone else 32} px ({tl})')
    if phone: need(min(x[3] for x in it_) >= 44, f'44 px items on a phone ({[x[3] for x in it_]})')
    pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(50)
    f = pg.evaluate("() => document.activeElement && document.activeElement.textContent")
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    need(f and pg.evaluate("() => { const m = document.querySelector('.ctx-menu'); return !m || m.hidden || !m.offsetParent; }"), f'arrows move, Esc closes ({f!r})')
    sw.click(); pg.wait_for_timeout(200); pg.click('.ctx-menu .it-rp-btns button:nth-child(2)'); pg.wait_for_timeout(800)
    need(pg.evaluate("() => [side.rec.pilot && side.rec.pilot.id, sso.who && sso.who.id]") == [MK_B, MK_B], 'a pick switches Your pilot')
    for k, want in ((0, True), (1, False)):
        sw.click(); pg.wait_for_timeout(200); pg.click(f'.ctx-menu [data-ctx-t="{k}"]'); pg.wait_for_timeout(300)
        s = pg.evaluate("() => [!!document.querySelector('#profilePanel:not([hidden]) #eveTab'), !!document.querySelector('#eveTab .ch-addp'), !document.querySelector('.ctx-menu')]")
        need(s == [True, want, True], f"{'Add' if k == 0 else 'Manage'} opens the Characters tab with its box {'open' if want else 'closed'}, the menu shut ({s})")
        pg.evaluate("() => closeProfile(false)"); pg.wait_for_timeout(100)

MORE = 'async (n) => { for(let k = 1; k <= n; k++){ const id = 93000000 + k; await chPut(id, {rt: "madeUpRefresh" + id, at: "", exp: 0}); chSet(id, {name: "Mk Extra " + String(k).padStart(2, "0"), st: "ok", scp: []}); } }'

def c10b(new_page, need):
    pg = new_page(); w = pg.viewport_size['width']; pg.set_viewport_size({'width': w, 'height': 600 if w > 600 else 844})   # the plan: 1440 x 600, 390 x 844
    seed(pg, [(MK_A, 'ok', []), (MK_B, 'ok', [])], MK_A); pg.evaluate(MORE, 18); pg.wait_for_timeout(200)
    pg.click('#profileSw'); pg.wait_for_timeout(250)
    m = pg.evaluate("() => { const m = document.querySelector('.ctx-menu'), L = m.querySelector('.it-rp-btns'), hd = m.querySelector('.it-rp-mh'), r = m.getBoundingClientRect();"
                    " const t0 = hd.getBoundingClientRect().top; L.scrollTop = L.scrollHeight; const t1 = hd.getBoundingClientRect().top;"
                    " return [L.children.length, Math.round(r.top), Math.round(r.bottom), innerHeight, L.scrollHeight > L.clientHeight + 1, Math.round(t0), Math.round(t1), Math.round(L.lastElementChild.getBoundingClientRect().bottom)]; }")
    need(m[0] == 20 and m[1] >= 0 and m[2] <= m[3], f'20 characters: the menu inside the window ({m[:4]})')
    need(m[4] and m[5] == m[6] and m[7] <= m[2], f'only the list scrolls; the heading stays at the top when it is scrolled to the end ({m})')
    pg.wait_for_timeout(200)   # the scroll event comes after: scrolling the menu's own list must not close it
    bx = pg.evaluate("() => { const L = document.querySelector('.ctx-menu .it-rp-btns'); L.scrollTop = 0; const r = L.getBoundingClientRect(); return [r.left + 40, r.top + 40]; }")
    pg.wait_for_timeout(150); pg.mouse.move(*bx); pg.mouse.wheel(0, 600); pg.wait_for_timeout(300)
    k = pg.evaluate("() => { const m = document.querySelector('.ctx-menu'); return [!!(m && m.isConnected), m ? Math.round(m.querySelector('.it-rp-btns').scrollTop) : -1]; }")   # a fixed menu has no offsetParent (LESSON #198)
    need(k[0] and k[1] > 0, f'the menu stays open while its list is scrolled (by code and by the wheel) ({k})')

def c10c(new_page, need):
    pg = new_page()
    pg.evaluate(f"() => {{ it.dir = {{}}; it.chars = new Map([[{MK_D}, {{id: {MK_D}, name: 'Mk Delta', sys: ''}}]]); }}")
    seed(pg, [(MK_A, 'ok', []), (MK_C, 'login', [])], MK_A); pg.evaluate(MORE, 17); pg.wait_for_timeout(200)
    box = "() => { const b = document.querySelector('#eveTab .ch-addp'); return b ? [b.querySelector('.ch-addh').textContent.trim(), (b.querySelector('.wh-note') || {}).textContent || '', !!b.querySelector('[data-sso=\"add-go\"]'), document.querySelectorAll('#eveTab [data-ch-perm]').length] : null; }"
    prof(pg); pg.click('#eveTab .ch-bar [data-sso="add"]'); pg.wait_for_timeout(200)
    need(pg.evaluate(box) == ['Add a character', '', True, 6], f'19 saved: the permission list and the EVE button ({pg.evaluate(box)})')
    pg.click('#eveTab [data-sso="add-no"]'); pg.wait_for_timeout(100)
    pg.evaluate(MORE.replace('93000000', '94000000'), 1); pg.evaluate("() => { closeProfile(false); }"); pg.wait_for_timeout(150)
    note = 'This browser keeps up to 20 characters. Remove one to add another.'
    pg.click('#profileSw'); pg.wait_for_timeout(200); pg.click('.ctx-menu [data-ctx-t="0"]'); pg.wait_for_timeout(250)
    need(pg.evaluate(box) == ['Add a character', note, False, 0], f"20 saved, the switcher's Add: the note, no list, no EVE button ({pg.evaluate(box)})")
    pg.click('#eveTab [data-sso="add-no"]'); pg.wait_for_timeout(100); pg.click('#eveTab .ch-bar [data-sso="add"]'); pg.wait_for_timeout(200)
    need(pg.evaluate(box) == ['Add a character', note, False, 0], f"20 saved, the tab's + Add character: the note ({pg.evaluate(box)})")
    pg.click('#eveTab [data-sso="add-no"]'); pg.wait_for_timeout(100); pg.click(f'#eveTab [data-sso="add"][data-id="{MK_D}"]'); pg.wait_for_timeout(200)
    need(pg.evaluate(box) == ['Log in: Mk Delta', note, False, 0], f"20 saved, an unsaved Local-log character's Log in: the note ({pg.evaluate(box)})")
    pg.click('#eveTab [data-sso="add-no"]'); pg.wait_for_timeout(100); pg.click(f'#eveTab [data-sso="relog"][data-id="{MK_C}"]'); pg.wait_for_timeout(200)
    b2 = pg.evaluate(box)
    need(b2 and b2[0] == 'Log in again: Mk Charlie' and b2[2] and b2[3] == 6, f'20 saved, Log in again on a saved character: its list and button ({b2})')
    need(not SI.hits('/v2/oauth/authorize'), 'nothing asked of CCP')

def c10d(new_page, need):
    pg = new_page()
    for what, o in (("Intel's group chip menu", "{opener: document.body, x: 40, y: 40, name: 'Made Up Corp', sub: '[MADE]', items: [{label: 'Show only this corporation in the Feed', act: () => {}}, {label: 'Open in the Group Analyzer', act: () => {}}]}"),
                    ("the shared map's member menu", "{opener: document.body, x: 40, y: 40, name: 'Made up map', sub: 'Admin', items: [{label: 'Leave map', act: () => {}}, {label: 'Delete map…', act: () => {}}]}")):
        s = pg.evaluate(f"() => {{ ctxMenuOpen({o}); const m = document.querySelector('.ctx-menu'); const r = [!!m.querySelector('.ctx-tl, [data-ctx-t]'), m.querySelector('.it-rp-mh').className, (document.activeElement || {{}}).textContent]; ctxMenuClose(false); return r; }}")
        need(s[0] is False and s[1] == 'it-rp-mh' and s[2] in ('Show only this corporation in the Feed', 'Leave map'), f'{what}: no tools, its first item focused ({s})')

def c11(new_page, need):
    pg = new_page(); seed(pg, [(MK_A, 'ok', []), (MK_B, 'ok', [])], MK_A)
    pg.evaluate("() => { window.__c = []; const m = {id: 'madeUpMap', ws: {}, conn: 'on'}; sh.maps.madeUpMap = m; sh.front = 'madeUpMap'; sh.auth = {char: 1}; window.shClose = (x) => { __c.push('close'); x.ws = null; }; window.shConnect = (x) => { __c.push('connect ' + (sso.who && sso.who.id) + ' ' + (sh.auth === null)); }; }")
    pg.evaluate(f"() => chUse({MK_B})"); pg.wait_for_timeout(600)
    c_ = pg.evaluate("() => window.__c")
    need(c_ == ['close', f'connect {MK_B} true'], f'the map in front reconnects as the new character, a new ticket ({c_})')

def c12(new_page, need):
    pg = new_page(); seed(pg, [(MK_A, 'ok', [ON]), (MK_B, 'ok', [])], MK_A)
    SI.LOG.clear(); pg.reload(); pg.wait_for_function("typeof chList === 'function'"); pg.wait_for_timeout(600)
    s = pg.evaluate("() => [sso.who && sso.who.id, sso.lost]")
    need(s == [MK_A, False] and not SI.LOG, f'a reload: logged in as Mk Alpha, nothing fetched ({s}, {[x[0] for x in SI.LOG]})')
    pg.evaluate(f"() => chSet({MK_A}, {{st: 'login'}})"); pg.reload(); pg.wait_for_function("typeof chList === 'function'"); pg.wait_for_timeout(600)
    pg.evaluate("() => openProfile('pilot')"); pg.wait_for_timeout(200)
    bn = pg.evaluate("() => [sso.lost, !sso.who, (document.querySelector('#profilePanel .pp-ban:not([hidden])') || {}).textContent || '']")
    need(bn[0] and bn[1] and 'Your EVE login has ended' in bn[2], f"a login that ended: the profile's banner ({bn})")
    pg.click('#profilePanel .pp-ban [data-sso="relog"]'); pg.wait_for_timeout(250)
    h = pg.evaluate("() => (document.querySelector('#eveTab .ch-addp .ch-addh') || {}).textContent || ''")
    need(h == 'Log in again: Mk Alpha', f"its Log in again opens Mk Alpha's permission list (E9, one flow) ({h!r})")

def c13(new_page, need):
    pg = new_page(); pg.evaluate(f"() => {{ it.dir = {{}}; it.chars = new Map([[{MK_D}, {{id: {MK_D}, name: 'Mk Delta', sys: ''}}]]); }}")
    seed(pg, [(MK_A, 'ok', []), (MK_B, 'ok', []), (MK_C, 'login', [])], MK_A); prof(pg)
    pg.click(f'#eveTab [data-sso="relog"][data-id="{MK_C}"]'); pg.wait_for_timeout(200)
    s = pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth, Math.min(...[...document.querySelectorAll('#eveTab .sh-ch [data-chc=\"rm\"]')].map(b => b.getBoundingClientRect().height))]")
    need(s[0] <= s[1] and (s[1] > 600 or s[2] >= 44), f'no sideways scroll; the trash buttons 44 px on a phone ({s})')
    # the owner's hand test 2026-12-12: long names wrapped Log in onto two lines and cut the Your pilot tag off
    pg.evaluate(f"() => {{ chSet({MK_A}, {{name: 'Mk Alpha Wears A Very Long Made Up Name'}}); it.chars.get({MK_D}).name = 'Mk Delta Wears A Very Long Made Up Name Too'; ch.ask = null; ch.for = 0; renderEveTab(); }}")
    pg.wait_for_timeout(300)
    L = pg.evaluate("""() => {
      const bs = [...document.querySelectorAll('#eveTab .sh-ch > button:not(.wh-lib)')].map(b => [b.textContent.trim(), Math.round(b.getBoundingClientRect().height), b.getClientRects().length, b.scrollWidth <= b.clientWidth + 1]);
      const t = document.querySelector('#eveTab .ch-me .sso-tag'), m = t && t.closest('.sh-mn');
      const tr = t && t.getBoundingClientRect(), mr = m && m.getBoundingClientRect();
      const one = [...document.querySelectorAll('#eveTab .sh-ch > button:not(.wh-lib)')].every(b => { const r = document.createRange(); r.selectNodeContents(b); return new Set([...r.getClientRects()].map(x => Math.round(x.top))).size === 1; });
      return {bs, one, tag: t ? [Math.round(tr.left), Math.round(tr.right), Math.round(mr.right), t.scrollWidth <= t.clientWidth + 1] : null};
    }""")
    need(L['one'] and all(x[3] for x in L['bs']), f"every row button's words on one line with long names ({L['bs']})")
    need(L['tag'] and L['tag'][1] <= L['tag'][2] + 1 and L['tag'][3], f"the Your pilot tag whole beside a long name ({L['tag']})")

def c14(new_page, need):
    pg = new_page(); seed(pg, [(MK_A, 'ok', [])], MK_A)
    pg.evaluate(f"() => chPut({MK_A}, {{rt: 'madeUpRefresh{MK_A}', at: 'madeUpOldAccess', exp: Date.now() + 1200e3}})")
    SI.set(hold='authorization_code', hold_n=1, pick=MK_A)
    prof(pg); pg.click('#eveTab .ch-bar [data-sso="add"]'); pg.wait_for_timeout(100); pg.click('#eveTab [data-sso="add-go"]')
    for _ in range(80):   # the trip: EVE's page, then back; the code's answer held
        if SI.held: break
        pg.wait_for_timeout(100)
    pg.wait_for_timeout(200)
    need(pg.evaluate("() => !!sso.retP"), 'back from EVE, the return still being worked out')
    need(bool(SI.held), 'the return waits for the code (the case tests the race)')
    pg.evaluate("() => { window.__tk = []; shFetch = async (path, body) => { __tk.push([path, body && (body.tokens ? body.tokens[0] : body.token)]);   /* 107: /auth sends {tokens}, the selected one's first */ return {status: 200, body: {ticket: 'madeUpTicket', char: sso.who ? sso.who.id : 0, exp: Date.now() + 100e3}}; }; sh.auth = null; window.__r = shAuth().then(a => 'ok', e => 'err ' + e.message); }")
    pg.wait_for_timeout(400); SI.release(); pg.wait_for_timeout(1500)
    tk = pg.evaluate("() => window.__tk"); r = pg.evaluate("() => window.__r")
    need(r == 'ok' and tk and tk[0][1] != 'madeUpOldAccess' and str(tk[0][1]).startswith('ey'), f"the map's login waited: the new login's token, not the old one ({r}, {[(p, str(t)[:12]) for p, t in tk]})")

CASES = [
    ('1 migration', c1, [("  const ct = await crypto.subtle.encrypt({name: 'AES-GCM', iv}, k, new TextEncoder().encode(", "  const ct = (void k, new TextEncoder().encode(")]),
    ('2 two tabs, one renewal', c2, [("function chLock(id, fn){ const L = ", "function chLock(id, fn){ return fn(); const L = ")]),
    ('3 bug 1: nothing revoked when EVE ends a login', c3, [("  if(who && chOf(who.id)) chSet(who.id, {st: 'login'});", "  if(who && chOf(who.id)){ chSet(who.id, {st: 'login'}); chGet(who.id).then(r => r && ssoRevoke(r.rt)); }")]),
    ('4 bug 2: another tab is followed', c4, [("    chFollow(); renderSideChip(); if(sa.last) saRender();\n  });", "    if(sso.who){ chGet(sso.who.id).then(r => r && ssoRevoke(r.rt)); ssoDrop(); sso.note = {text: 'Your pilot changed in another tab, so this tab is logged out.'}; } renderSideChip(); if(sa.last) saRender();\n  });")]),
    ('5 bug 3: adding a character revokes nothing', c5, [("  await chLock(v.id, () => chPut(v.id, {rt: t.refresh_token, at: t.access_token, exp: v.exp}));", "  if(sso.who && sso.who.id !== v.id) chGet(sso.who.id).then(r => r && ssoRevoke(r.rt));\n  await chLock(v.id, () => chPut(v.id, {rt: t.refresh_token, at: t.access_token, exp: v.exp}));")]),
    ('6 a newer token stored meanwhile', c6, [("if(now && now.rt !== rec.rt){ rec = now; continue; }", "if(false){ rec = now; continue; }")]),
    ('6b the login check', c6b, [("!(now - (c.chk || 0) < CH_CHECK_MS)", "true"), ("    if(x.err === 'grant' && chOf(id)) chSet(id, {st: 'login'});", "    if(x.err === 'grant' && chOf(id)){ chSet(id, {st: 'login'}); ssoRevoke(rec.rt); }")]),
    ('7 Add character and Log in', c7, [("exact ? want || [] :", "false ? want || [] :"), ("Array.isArray(pend.want) && pend.from !== 'add' ?", "Array.isArray(pend.want) ?"), ("if(k === 'login' || k === 'eve-go' || k === 'on-again' || k === 'st-again')", "if(k === 'login' || k === 'eve-go' || k === 'on-again' || k === 'st-again' || k === 'relog')")]),
    ('8 Remove', c8, [("  if(rec) ssoRevoke(rec.rt);\n  await chDel(id);", "  await chDel(id);")]),
    ('9 Revoke all', c9, [("const r = indexedDB.deleteDatabase(CH_DB); r.onsuccess = r.onerror = () => res();", "res();")]),
    ('10 the switcher', c10, [("function ctxMenuOnHtml(it){ return 'on' in it ?", "function ctxMenuOnHtml(it){ return false ?"),
                              ("  const b = m.querySelector('.it-rp-btns button:not([disabled])') || m.querySelector('button'); if(b)", "  const b = m.querySelector('button'); if(b)"),
                              ("  const tools = [{label: 'Add character…', ico: 'addm', act: () => { ch.ask = 'add'; openProfile('eve'); }}, {label: 'Manage characters…', ico: 'list', act: () => { ch.ask = ''; ch.for = 0; openProfile('eve'); }}];   // Manage: the tab with no Add box left open",
                               "  const tools = [{label: 'Add character…', ico: 'addm', act: () => openProfile('eve')}, {label: 'Manage characters…', ico: 'list', act: () => { ch.ask = ''; ch.for = 0; openProfile('eve'); }}];   // Manage: the tab with no Add box left open"),
                              ("act: () => { ch.ask = ''; ch.for = 0; openProfile('eve'); }}];   // Manage", "act: () => openProfile('eve')}];   // Manage")]),
    ('10b a long list', c10b, [(" display:flex; flex-direction:column; max-height:calc(100vh - 8px); max-height:calc(100dvh - 8px);}", "}"),
                               ("  st.away = () => { const r = st.opener", "  st.away = () => { ctxMenuClose(false); const r = st.opener")]),
    ('10c the limit said before EVE', c10c, [("  if((!c || !chOf(c.id)) && chList().length >= CH_MAX) return chFullHtml(c);", "  if(false) return chFullHtml(c);")]),
    ('10d other menus unchanged', c10d, [("function ctxMenuToolsHtml(o){ return o.tools ?", "function ctxMenuToolsHtml(o){ o.tools = o.tools || [{label: 'x', ico: 'list'}]; return o.tools ?")]),
    ('11 the shared map reconnects', c11, [("  try{ const m = shFront(); if(m && (m.ws || m.why === 'login')){ shClose(m); sh.auth = null; shConnect(m); } }catch(e){ }", "")]),
    ('12 a reload', c12, [("if(c && c.st === 'login') sso.lost = true; else if(c){ sso.who", "if(c && c.st === 'login') sso.lost = true; else if(false && c){ sso.who")]),
    ('14 the map login waits for the return', c14, [("  if(sso.retP) await sso.retP.catch(() => {});\n  if(ch.migP) await ch.migP;\n  const key = chList()", "  const key = chList()")]),
]

with sync_playwright() as p:
    b = p.chromium.launch()
    only = [a for a in sys.argv[1:] if a.startswith('--only=')]
    for name, fn, muts in CASES:
        if only and not any(name.startswith(o[7:]) for o in only): continue
        r = run_case(b, name, fn)
        for m in r: print('   ', m)
        check(not r, f'{name}')
        for a, bb in muts:
            if PAGE.count(a) != 1: check(False, f'{name}: mutant text found once in the page ({PAGE.count(a)}): {a[:60]!r}'); continue
            r = run_case(b, name, fn, PAGE.replace(a, bb, 1))
            check(bool(r), f'{name}: mutant fails it ({a[:50]!r} -> {r[:1]})')
    if not only or any(o[7:] == '13' for o in only):
        r = run_case(b, '10 phone', lambda np, nd: c10(np, nd, True), w=390); [print('   ', m) for m in r]; check(not r, '10 the switcher on a phone (390 px)')
        r = run_case(b, '10b phone', c10b, w=390); [print('   ', m) for m in r]; check(not r, '10b a long list on a phone (390 px)')
        for w in (1440, 390):
            r = run_case(b, '13', c13, w=w); [print('   ', m) for m in r]; check(not r, f'13 layout at {w} px')
        for a, bb in [(' .sh-ch > button{flex:none; white-space:nowrap;}', ''), (' .sh-ch .ch-nm{display:flex; align-items:baseline; gap:6px; min-width:0;}', '')]:
            if PAGE.count(a) != 1: check(False, f'13: mutant text found once in the page ({PAGE.count(a)}): {a!r}'); continue
            r = run_case(b, '13', c13, PAGE.replace(a, bb, 1), w=1440); check(bool(r), f'13: mutant fails it ({a!r} -> {r[:1]})')
    b.close()
print(f'\nFAILURES: {len(fails)}')
sys.exit(1 if fails else 0)
