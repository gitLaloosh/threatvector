"""086's one-off before/after (plan section 6, case 4): the same scripted run on main and on the branch, the outputs compared.

    PYFA_SRC=... python3 before_after.py <main index.html> <branch index.html>

Uses group_analyzer_check.py's stand-ins (made-up groups and kills) and serves every image as a 1x1 PNG (an image's load or failure is
timing, not code). Both runs use the real clock, seconds apart: with Playwright's clock fixed (BA_CLOCK=1) the read stops at "a year"
instead of 3 pages and Read older isn't drawn, since the check's kill times are worked out from its own start time.
"""
import sys, os, json, runpy, difflib, re
CHK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools', 'page_checks', 'group_analyzer_check.py')
sys.argv = [sys.argv[0], '--no-mutants'] + sys.argv[1:]
A, B = sys.argv[2], sys.argv[3]
sys.path.insert(0, os.path.dirname(CHK))
g = runpy.run_path(CHK, run_name='ba')
from playwright.sync_api import sync_playwright
T0 = int(g['NOW'] * 1000)
import base64
PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==')
SNAP = """() => ({tab: [...document.querySelectorAll('.tab-panel')].filter(p => p.style.display === 'block').map(p => p.id).join(),
  hash: location.hash, group: document.querySelector('#tabGroup').outerHTML.replace(/ style="--p:[^"]*"/g, '').replace(/ style="visibility: hidden;"/g, ''),
  fleet: (document.querySelector('#fleetPanel .fk-sub') || {}).textContent || '',
  keys: Object.keys(localStorage).filter(k => /^tvGroup/.test(k)).sort().map(k => k + '=' + localStorage.getItem(k)).join('|')})"""

def run(b, html):
    g['HTML'] = os.path.abspath(html)
    errs, snaps = [], []
    ctx = g['new_ctx'](b, errs)
    ctx.route(re.compile(r'https://images\.evetech\.net/.*'), lambda r: r.fulfill(status=200, content_type='image/png', body=PNG))   # no image fails: its timing isn't the code's
    pg = ctx.new_page()
    if os.environ.get('BA_CLOCK'): pg.clock.install(time=T0)
    shot = lambda name: snaps.append((name, pg.evaluate(SNAP)))
    ALLY, CORPS = g['ALLY'], g['CORPS']
    g['open_link'](pg, f'#alliance={ALLY}'); shot('the alliance by link')
    st = pg.evaluate("() => gd.d && gd.d.stop"); snaps.append(('the read stopped by', {'stop': str(st)}))
    if pg.locator('#groupDossier [data-gd-older]').count():
        pg.click('#groupDossier [data-gd-older]'); pg.wait_for_function("() => gd.d && !gd.older", timeout=120000); pg.wait_for_timeout(500); shot('Read older')
    pg.evaluate(f"() => gdOpen({{kind: 'corporation', id: {CORPS[0]}}}, null)"); g['ready'](pg); pg.wait_for_function(f"() => gd.g.id === {CORPS[0]}"); shot('a corporation by its id')
    pg.evaluate(f"() => gdOpen({{kind: 'alliance', id: {ALLY}}}, null)"); g['ready'](pg); pg.wait_for_function(f"() => gd.g.id === {ALLY}"); shot('back to the alliance')
    pg.click('#groupDossier [data-gd-corp] >> nth=0'); pg.wait_for_function("() => gd.g && gd.g.kind === 'corporation' && gd.d && gd.parent", timeout=120000); pg.wait_for_timeout(500); shot('a member corporation (the crumb)')
    pg.click('#gdCrumb button >> nth=0'); g['ready'](pg); pg.wait_for_function(f"() => gd.g.id === {ALLY}"); shot('the crumb back')
    pg.click('#groupDossier .gd-rail [data-gd-mode="solo"]'); pg.wait_for_timeout(300); shot('a filter')
    pg.click('#groupDossier .it-fc-x >> nth=0'); pg.wait_for_timeout(300)
    pg.click('[data-gd-pods]'); pg.wait_for_function("() => gd.d && gd.pods", timeout=60000); pg.wait_for_timeout(500); shot('Count capsules on')
    pg.click('[data-gd-pods]'); pg.wait_for_function("() => gd.d && !gd.pods", timeout=60000); pg.wait_for_timeout(500)
    i1 = pg.evaluate(f"() => gd.d.F.findIndex(f => f.t0 <= {g['ms'](g['F1T'] + 300)} && f.t1 >= {g['ms'](g['F1T'] + 300)})")
    pg.click(f'#groupDossier button.gd-frow[data-gd-f="{i1}"]'); shot('a fight open')
    pg.click(f'#groupDossier [data-gd-fleet="{i1}"]')
    pg.wait_for_function("() => typeof fk !== 'undefined' && fk.km && document.querySelector('#tabFleet').style.display === 'block'", timeout=60000); pg.wait_for_timeout(500); shot('Open in the Fleet tab')
    k0 = pg.evaluate('fk.killId')
    pg.evaluate("() => { const b = [...document.querySelectorAll('#fleetPanel [data-fk-pick]')].find(x => Number(fk.picks[Number(x.dataset.fkPick)].id) !== fk.killId); b.click(); }")
    pg.wait_for_function(f"() => fk.killId !== {k0} && fk.km", timeout=60000); pg.wait_for_timeout(500); shot('another kill picked')
    pg.evaluate('fkClose()'); pg.wait_for_timeout(300); shot('Close')
    ctx.close()
    return snaps, errs

with sync_playwright() as p:
    b = p.chromium.launch()
    ra, ea = run(b, A); rb, eb = run(b, B)
    b.close()
diffs = 0
for (n1, s1), (n2, s2) in zip(ra, rb):
    for k in s1:
        if s1[k] != s2[k]:
            diffs += 1
            print(f'DIFF at "{n1}", {k}:')
            for l in list(difflib.unified_diff(re.split(r'(?=<)', s1[k]), re.split(r'(?=<)', s2[k]), lineterm='', n=0))[:12]: print('   ', l[:200])
print('steps run:', [n for n, _ in ra]); print('stop:', [s for n, s in ra if n == 'the read stopped by'])
print(f'steps: {len(ra)} / {len(rb)}; page errors: main {ea[:2]}, branch {eb[:2]}')
print('RESULT:', 'identical' if not diffs and len(ra) == len(rb) else f'{diffs} differences')
