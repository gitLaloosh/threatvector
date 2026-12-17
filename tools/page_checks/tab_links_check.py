"""A link for each tab, plus Copy link (build queue 087, System dossier delivery 3; Project doc roadmap/tab-links-plan.md, section 9).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/tab_links_check.py [index.html] [--no-mutants]   -> 'FAILURES: N' (must be 0)

The owner, 2026-12-06: "Per-tab links + Copy link (Recommended)": each tab keeps its own link and the address bar shows the link of the
tab in front (tabLinkSet, the one writer; switchTab shows the tab's own); 2026-12-09: Back still leaves the site, the pilot's link is the
pilot only, the Fleet tab keeps only the link it was opened from, "Copy link" in each dossier's head. zKillboard and ESI are the killmail
stand-ins of killmail_mocks.py (Test Pilot, his Loki and Vedmak losses), the groups made up (Mockup ...). Each case on a fresh page:
  1. the lingering #corp= fixed: a corporation open (#corp=), then a pilot analysed: the address is #pilot=<id>, no #corp=;
  2. each tab keeps its own link: Group #corp=, Pilot #pilot=, Intel, Wormholes and Fit none; history.length unchanged; switching tabs
     asks zKillboard and ESI nothing (the Wormholes tab's own /universe/names/ on each showing, as on main, left out);
  3. a late answer lands on its own tab only: a #zkill= link with zKillboard held back, the Group tab in front meanwhile: the address
     stays the Group tab's when zKillboard answers; the Pilot tab then shows #kill=<id>/<hash>;
  4. old links, on load and on hashchange: #fleet=, #zkill= (then #kill=), #kill=, #pilot=, #pilotname= (a pilot: then #pilot=<id>; a
     corporation's name: the Group tab, and the Pilot tab's link cleared), #corp=, #alliance=, #wh= (cleaned); a failing link stays
     (SHARE-02, an unknown pilot, and (build review R1) a #pilot= whose analysis fails inside runFitCheck); ?query kept; an unclaimed
     #intel survives start-up;
  5. (R2) a fleet opened from a Group dossier: no #fleet= written and no link while the Fleet tab is in front; Close: #corp= again;
  6. Copy link: in both dossiers' heads just before the ⓘ; copies the page's address plus the dossier's link (clipboard granted); 44 px
     tall at 390 px; a press while another tab is in front copies the same;
  7. the source: history.replaceState only in tabLinkWrite and SSO_RET; no pushState anywhere.
Mutants, each must fail: switchTab writes nothing (2); tabLinkSet writes for any tab (3); the reader doesn't store the incoming link first
(4); Copy link copies the address bar (6); a run a link started clears its link up front (4, R1).
v2026.12.09.1 fails every case (no TL, no Copy link, five replaceState calls).
"""
import sys, os, re, json, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
from playwright.sync_api import sync_playwright
import killmail_mocks as KMM
from killmail_mocks import H, esi, zkb

HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(HERE, '..', '..', 'index.html')))
NO_MUT = '--no-mutants' in sys.argv
fails = 0
def check(ok, msg):
    global fails
    print(('OK   ' if ok else 'FAIL ') + msg); fails += not ok

PILOT, GHOST, UNKNOWN = 90000001, 90000002, 90000099
CORP, ALLY = 98300001, 99300001
KMM.NAME[GHOST] = 'Mk Ghost Pilot'; KMM.CHARACTERS.add(GHOST)   # ESI names him, /universe/ids/ doesn't: the analysis fails (PILOT-01)
GIDS = {'Mockup Deep Core': {'corporations': [{'id': CORP, 'name': 'Mockup Deep Core'}]}}
KILL = f'#kill=9100001/{H[9100001]}'

def gids(route):
    body = route.request.post_data or ''
    for k, v in GIDS.items():
        if f'"{k}"' in body: return route.fulfill(status=200, content_type='application/json', body=json.dumps(v))
    return route.fallback()

def page(b, html, url='', w=1440, h=1000, mobile=False, hold=None):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h}, is_mobile=mobile, has_touch=mobile)
    try: ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    except Exception: pass
    pg = ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    reqs = []; pg.on('request', lambda r: reqs.append(r.url) if re.match(r'https://(esi\.evetech\.net|zkillboard\.com)/', r.url) else None)
    pg.route(re.compile(r'https://esi\.evetech\.net/.*'), esi)
    pg.route(re.compile(r'https://esi\.evetech\.net/.*universe/ids/.*'), gids)
    def zk(route):
        if hold is not None and '/killID/' in route.request.url: hold.append(route); return
        return zkb(route)
    pg.route(re.compile(r'https://zkillboard\.com/.*'), zk)
    pg.route(re.compile(r'https://(images\.evetech\.net|fonts\.).*'), lambda r: r.fulfill(status=404, body=''))
    pg.goto('file://' + html + url)
    return ctx, pg, errs, reqs

def idle(pg, ms=90000):
    try: pg.wait_for_function("() => document.querySelector('#pilotBusy').hidden", timeout=ms)
    except Exception: pass
    pg.wait_for_timeout(300)
def front(pg): return pg.evaluate("() => TL.front")
def addr(pg): return pg.evaluate("() => location.hash")
def tab(pg, k): pg.evaluate(f"() => document.getElementById('tabBtn{k}').click()"); pg.wait_for_timeout(120)
def group_wait(pg, kind, gid):
    try: pg.wait_for_function(f"() => gd.g && gd.g.kind === '{kind}' && gd.g.id === {gid}", timeout=30000)
    except Exception: pass
    pg.wait_for_timeout(300)
def analyse(pg, name='Test Pilot'):
    tab(pg, 'Pilot'); pg.fill('#pilotName', name); pg.fill('#manualShip', ''); pg.click('#fitBtn'); idle(pg)
def settle(pg, want, ms=60000):
    try: pg.wait_for_function(f"() => location.hash === {json.dumps(want)}", timeout=ms)
    except Exception: pass
    pg.wait_for_timeout(200); return addr(pg)

# ---- the cases: each returns a list of what went wrong ----
def case1_2(b, html):
    out = []
    ctx, pg, errs, reqs = page(b, html, f'#corp={CORP}')
    group_wait(pg, 'corporation', CORP)
    if addr(pg) != f'#corp={CORP}' or front(pg) != 'group': out.append(f'1: a #corp= link opens the Group tab with its link ({front(pg)}, {addr(pg)})')
    hl = pg.evaluate('history.length')
    analyse(pg)
    a = addr(pg)
    if a != f'#pilot={PILOT}': out.append(f'1: after a pilot analysis the address is #pilot=<id>, no #corp= ({a})')
    pg.wait_for_timeout(3000); seen = {}; per = {}
    for k, want in [('Group', f'#corp={CORP}'), ('Pilot', f'#pilot={PILOT}'), ('Intel', ''), ('Wh', ''), ('Fit', ''), ('Group', f'#corp={CORP}')]:
        m = len(reqs); tab(pg, k); pg.wait_for_timeout(400); seen[k] = addr(pg); per[k] = reqs[m:]
        if seen[k] != want: out.append(f'2: {k} in front shows {want or "no link"} ({seen[k]!r})')
    # the Wormholes tab asks ESI's /universe/names/ each time it is shown, on main too (its own draw, not the link): left out of the count
    asked = {k: [u for u in v if not (k == 'Wh' and '/universe/names/' in u)] for k, v in per.items()}
    if pg.evaluate('history.length') != hl: out.append(f'2: history.length unchanged ({hl} -> {pg.evaluate("history.length")})')
    if any(asked.values()): out.append(f'2: switching tabs asks zKillboard and ESI nothing ({ {k: v[:2] for k, v in asked.items() if v} })')
    if errs: out.append(f'1-2: page errors {errs[:2]}')
    ctx.close(); return out

def case3(b, html):
    out = []; hold = []
    ctx, pg, errs, reqs = page(b, html, '#zkill=9100001', hold=hold)
    try: pg.wait_for_function("() => TL.front === 'pilot'", timeout=20000)
    except Exception: pass
    for _ in range(100):
        if hold: break
        pg.wait_for_timeout(100)
    if not hold: out.append('3: the zKillboard lookup was held back'); ctx.close(); return out
    pg.evaluate(f"() => gdOpenLink('corporation', {CORP})"); group_wait(pg, 'corporation', CORP)
    if addr(pg) != f'#corp={CORP}': out.append(f'3: the Group tab in front shows its link while the kill waits ({addr(pg)})')
    for r in hold: zkb(r)
    try: pg.wait_for_function("() => (TL.links.pilot || '').startsWith('#kill=')", timeout=30000)
    except Exception: pass
    idle(pg)
    if addr(pg) != f'#corp={CORP}': out.append(f'3: zKillboard\'s late answer leaves the Group tab\'s address alone ({addr(pg)})')
    tab(pg, 'Pilot')
    if addr(pg) != KILL: out.append(f'3: the Pilot tab then shows the kill\'s link ({addr(pg)})')
    if errs: out.append(f'3: page errors {errs[:2]}')
    ctx.close(); return out

def case4(b, html):
    out = []
    def load(url, want, tabw, why):
        ctx, pg, errs, reqs = page(b, html, url)
        pg.wait_for_timeout(500)
        a = settle(pg, want); idle(pg); a = addr(pg); f = front(pg)
        if a != want or (tabw and f != tabw): out.append(f'4: {why}: {tabw or "the tab"} with {want or "no link"} ({f}, {a!r})')
        if errs: out.append(f'4: {why}: page errors {errs[:2]}')
        return ctx, pg
    for url, want, tw, why in [
        (f'#fleet=9100001/{H[9100001]}', f'#fleet=9100001/{H[9100001]}', 'fleet', 'a #fleet= link'),
        ('#zkill=9100001', KILL, 'pilot', 'a #zkill= link, then its #kill= link'),
        (KILL, KILL, 'pilot', 'a #kill= link'),
        (f'#pilot={PILOT}', f'#pilot={PILOT}', 'pilot', 'a #pilot= link'),
        ('#pilotname=Test%20Pilot', f'#pilot={PILOT}', 'pilot', 'a #pilotname= link, then the pilot\'s #pilot= link'),
        (f'#alliance={ALLY}', f'#alliance={ALLY}', 'group', 'an #alliance= link'),
        ('#wh=AAAA', '', 'wh', 'a #wh= link, cleaned'),
        ('#kill=9100001', '#kill=9100001', 'pilot', 'a link cut short (SHARE-02) stays'),
        (f'#pilot={UNKNOWN}', f'#pilot={UNKNOWN}', 'pilot', 'an unknown pilot (SHARE-03) stays'),
        (f'#pilot={GHOST}', f'#pilot={GHOST}', 'pilot', '(R1) a #pilot= whose analysis fails stays'),
        ('#intel', '#intel', 'intel', 'an unclaimed #intel survives start-up')]:
        ctx, pg = load(url, want, tw, why); ctx.close()
    # a name that is a corporation: the Group tab; the Pilot tab's link cleared
    ctx, pg = load('#pilotname=Mockup%20Deep%20Core', f'#corp={CORP}', 'group', 'a #pilotname= that is a corporation')
    tab(pg, 'Pilot')
    if addr(pg) != '': out.append(f'4: then the Pilot tab has no link ({addr(pg)!r})')
    ctx.close()
    # ?query kept; hashchange on an open page
    ctx, pg = load(f'?q=1#pilot={PILOT}', f'#pilot={PILOT}', 'pilot', '?q=1 with a #pilot= link')
    tab(pg, 'Intel')
    if pg.evaluate('location.search') != '?q=1' or addr(pg) != '': out.append(f'4: ?query kept with no link ({pg.evaluate("location.search")!r}, {addr(pg)!r})')
    pg.evaluate(f"() => {{ location.hash = '#corp={CORP}'; }}"); group_wait(pg, 'corporation', CORP)
    if addr(pg) != f'#corp={CORP}' or front(pg) != 'group': out.append(f'4: a #corp= typed into the open page (hashchange) ({front(pg)}, {addr(pg)})')
    pg.evaluate("() => { location.hash = '#pilotname=Test%20Pilot'; }")
    a = settle(pg, f'#pilot={PILOT}'); idle(pg); a = addr(pg)
    if a != f'#pilot={PILOT}' or front(pg) != 'pilot': out.append(f'4: a #pilotname= typed into the open page (hashchange) ({front(pg)}, {a})')
    tab(pg, 'Group')
    if addr(pg) != f'#corp={CORP}': out.append(f'4: the Group tab kept its link ({addr(pg)})')
    if pg.evaluate('location.search') != '?q=1': out.append('4: ?query kept throughout')
    ctx.close(); return out

def case5(b, html):
    out = []
    ctx, pg, errs, reqs = page(b, html, f'#corp={CORP}')
    group_wait(pg, 'corporation', CORP)
    pg.evaluate(f"() => fkOpen(9100001, {json.dumps(H[9100001])}, null, null, {{from: 'group', back: 'group', card: 'gdossier'}})")
    try: pg.wait_for_function("() => fk.km", timeout=30000)
    except Exception: pass
    pg.wait_for_timeout(300)
    if front(pg) != 'fleet' or addr(pg) != '': out.append(f'5: the Fleet tab opened from a Group dossier: no link, no #fleet= ({front(pg)}, {addr(pg)!r})')
    pg.evaluate("() => document.querySelector('[data-fk-close]').click()"); pg.wait_for_timeout(300)
    if front(pg) != 'group' or addr(pg) != f'#corp={CORP}': out.append(f'5: Close: back on the Group tab with #corp= ({front(pg)}, {addr(pg)})')
    if errs: out.append(f'5: page errors {errs[:2]}')
    ctx.close(); return out

BTN = """(card) => { const h = document.querySelector(`#${card} .pd-head`); if(!h) return null; const b = h.querySelector('button[data-copy-link]');
  if(!b) return {btn: false}; const n = b.nextElementSibling; const r = b.getBoundingClientRect();
  return {btn: true, label: b.textContent.trim(), beforeInfo: !!(n && n.matches('details.info-pop')), h: Math.round(r.height), w: Math.round(r.width)}; }"""
def press(pg, card):
    pg.wait_for_timeout(1250)   # Copied! holds the button (disabled) 1100 ms
    pg.evaluate("() => navigator.clipboard.writeText('')")
    pg.evaluate(f"() => document.querySelector('#{card} .pd-head button[data-copy-link]').click()"); pg.wait_for_timeout(300)
    return pg.evaluate('navigator.clipboard.readText()')
def case6(b, html):
    out = []
    base = 'file://' + html
    for w, h, mob in [(1440, 1000, False), (390, 844, True)]:
        ctx, pg, errs, reqs = page(b, html, f'#corp={CORP}', w, h, mob)
        group_wait(pg, 'corporation', CORP)
        try: pg.wait_for_selector('#groupDossier .pd-head button[data-copy-link]', timeout=60000)
        except Exception: pass
        g = pg.evaluate(BTN, 'groupDossier')
        analyse(pg)
        try: pg.wait_for_selector('#pilotDossier .pd-head button[data-copy-link]', timeout=60000)
        except Exception: pass
        p = pg.evaluate(BTN, 'pilotDossier')
        for nm, x in [('Group', g), ('Pilot', p)]:
            if not x or not x['btn'] or x['label'] != 'Copy link' or not x['beforeInfo']: out.append(f'6 ({w}): the {nm} dossier\'s head has Copy link just before its ⓘ ({x})')
            elif w == 390 and x['h'] < 44: out.append(f'6 (390): the {nm} dossier\'s Copy link is 44 px tall ({x["h"]})')
        if w == 390:
            sw = pg.evaluate('document.documentElement.scrollWidth')
            if sw > 390: out.append(f'6 (390): no sideways scroll ({sw})')
        else:
            c = press(pg, 'pilotDossier')
            if c != base + f'#pilot={PILOT}': out.append(f'6: the Pilot dossier\'s Copy link copies its link ({c[-40:]!r})')
            tab(pg, 'Group')
            c = press(pg, 'groupDossier')
            if c != base + f'#corp={CORP}': out.append(f'6: the Group dossier\'s Copy link copies its link ({c[-40:]!r})')
            c = press(pg, 'pilotDossier')   # the Group tab in front: the Pilot dossier's link all the same
            if c != base + f'#pilot={PILOT}': out.append(f'6: a press with another tab in front copies the dossier\'s own link ({c[-40:]!r})')
            pg.wait_for_timeout(100)
            lbl = pg.evaluate("() => document.querySelector('#pilotDossier .pd-head button[data-copy-link]').textContent")
            if lbl != 'Copied!': out.append(f'6: the button reads Copied! ({lbl!r})')
        if errs: out.append(f'6 ({w}): page errors {errs[:2]}')
        ctx.close()
    return out

def case7(src):
    out = []
    n = len(re.findall(r'history\.replaceState\(', src))
    if n != 2 or 'function tabLinkWrite(hash){\n  if(typeof location' not in src: out.append(f'7: history.replaceState only in tabLinkWrite and SSO_RET ({n} calls)')
    if 'pushState' in src: out.append('7: no pushState in index.html')
    return out

src = open(HTML, encoding='utf-8').read()
MUTANTS = [
    ('switchTab writes nothing', 'TL.front = tab; tabLinkWrite(TL.links[tab]);', 'TL.front = tab;', case1_2),
    ('tabLinkSet writes for any tab', '  if(TL.front === tab) tabLinkWrite(hash);', '  tabLinkWrite(hash);', case3),
    ('the reader doesn\'t store the incoming link first', "if(m){ tabLinkSet('pilot', h); runPilotFromLink({id: Number(m[1])}); return; }", "if(m){ runPilotFromLink({id: Number(m[1])}); return; }", case4),
    ('Copy link copies the address bar', 'if(link) copyLinkPress(b, toolLinkBase() + link);', 'if(link) copyLinkPress(b, location.href);', case6),
    ('(R1) a link-started run clears its link up front', "if(!(opts && opts.keepHash === true)) tabLinkSet('pilot', null);", "tabLinkSet('pilot', null);", case4)]

with sync_playwright() as pw:
    b = pw.chromium.launch()
    for name, fn in [('1-2', case1_2), ('3', case3), ('4', case4), ('5', case5), ('6', case6)]:
        try: r = fn(b, HTML)
        except Exception as e: r = [f'{name}: {type(e).__name__}: {e}']
        check(not r, f'case {name}' + (f': {r}' if r else ''))
    if re.search(r'^// ', src, re.M): r = case7(src); check(not r, 'case 7 (the source)' + (f': {r}' if r else ''))   # 114: not the served copy's text
    if not NO_MUT:
        for name, old, new, fn in MUTANTS:
            if src.count(old) != 1: check(False, f'mutant "{name}": its text is in index.html once ({src.count(old)})'); continue
            with tempfile.NamedTemporaryFile('w', suffix='.html', dir=os.path.dirname(HTML), delete=False, encoding='utf-8') as t: t.write(src.replace(old, new)); mp = t.name
            try: r = fn(b, mp)
            except Exception as e: r = [f'{type(e).__name__}: {e}']
            finally: os.unlink(mp)
            check(bool(r), f'mutant "{name}" fails' + (f' ({r[0][:120]})' if r else ' (it passed)'))
    b.close()
print(f'FAILURES: {fails}')
sys.exit(1 if fails else 0)
