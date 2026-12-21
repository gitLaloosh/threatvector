"""The mockup: pictures and checks at 1440 and 390 px, the real presses. REPO=<repo> PYFA_SRC=<Pyfa> python3 snap.py <mockup.html> <outdir> <fit.eft ...>"""
import sys, os
REPO = os.environ['REPO']; sys.path.insert(0, os.path.join(REPO, 'tools', 'page_checks'))
from esi_from_sde import route_all
from playwright.sync_api import sync_playwright
M, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(OUT, exist_ok=True); fails = []
def ok(c, msg):
    print(('ok   ' if c else 'FAIL ') + msg)
    if not c: fails.append(msg)
READY = "() => !whCs.fitBusy && !(document.querySelector('.wh-cs-you') || {textContent: ''}).textContent.includes('Working out')"
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for W, H in ((1440, 900), (390, 844)):
        ctx = br.new_context(viewport={'width': W, 'height': H}, bypass_csp=True, is_mobile=W < 700, has_touch=W < 700); pg = ctx.new_page(); errs = []; t = str(W)
        pg.on('pageerror', lambda e: errs.append(str(e))); route_all(pg); pg.goto('file://' + M); pg.wait_for_timeout(800)
        pg.evaluate("() => switchTab('wh')"); pg.wait_for_timeout(500); pg.click('[data-wh-pop="sites"]'); pg.wait_for_timeout(300)
        for n, path in enumerate(sys.argv[3:]):
            pg.click('[data-wh-cs-cls="c5"]'); pg.click('[data-wh-cs-site="Core Stronghold"]'); pg.wait_for_function(READY, timeout=120000)
            pg.click('[data-wh-cs-fit]'); pg.wait_for_timeout(150); pg.locator('.ctx-menu [data-ctx-i]').last.click(); pg.wait_for_timeout(150)
            pg.fill('[data-wh-cs-paste]', open(path).read()); pg.click('[data-wh-cs-use]'); pg.wait_for_function(READY, timeout=120000); pg.wait_for_timeout(1500)
            you = pg.inner_text('.wh-cs-you'); print(n, W, you.replace('\n', ' | ')[:700])
            pg.screenshot(path=f'{OUT}/{t}_{n}_site.png')
            pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(300)
            ok(pg.locator('[data-wh-cs-ord][aria-pressed="true"]').inner_text() == 'For your fit', f'{t}: starts on For your fit')
            pg.screenshot(path=f'{OUT}/{t}_{n}_trig.png')
            a = pg.inner_text('.wh-cs-det'); pg.click('[data-wh-cs-ord="std"]'); pg.wait_for_timeout(300); b = pg.inner_text('.wh-cs-det'); print('   order changes the page:', a != b)
            pg.screenshot(path=f'{OUT}/{t}_{n}_std.png'); pg.click('[data-wh-cs-ord="fit"]')
            sw = pg.evaluate("() => { const p = document.querySelector('.wh-pop[data-pop=sites]'); return [p.scrollWidth - p.clientWidth, document.documentElement.scrollWidth - innerWidth]; }"); ok(max(sw) <= 0, f'{t}: no sideways scroll {sw}')
            if W < 700: sm = pg.evaluate("() => [...document.querySelectorAll('.wh-cs-det button')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 44).map(b => b.textContent)"); ok(not sm, f'{t}: 44 px targets {sm}'); pg.click('[data-wh-cs-back]')
        ok(not errs, f'{t}: page errors {errs[:3]}'); ctx.close()
    br.close()
print('FAILED' if fails else 'all passed', *fails, sep='\n  ')
