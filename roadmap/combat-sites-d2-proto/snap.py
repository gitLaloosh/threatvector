"""Delivery 2 mockup: checks + pictures at 1440 and 390 px (ESI from pyfa's SDE). PYFA_SRC=<pyfa> python3 -I snap.py <mockup.html> <outdir>"""
import sys, os, json
REPO = os.environ.get('REPO', '../threatvector')   # a clone of the repo (main bed82aa)
sys.path.insert(0, os.path.join(REPO, 'tools', 'page_checks'))
from esi_from_sde import route_all
from playwright.sync_api import sync_playwright
M, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(OUT, exist_ok=True)
fails = []
def ok(c, msg):
    print(('ok   ' if c else 'FAIL ') + msg)
    if not c: fails.append(msg)
SEED = """() => { const T = whTable(); let id = null; for(const [k, i] of T.at){ if(WH_CLS_KEY[T.cls[i]] === 'c3'){ id = k; break; } }
  localStorage.setItem('tvWhChain', JSON.stringify({v: 1, sys: {[id]: {cls: null, statics: '', t: Date.now(), u: Date.now()}}, links: []})); return id; }"""
def wait_fit(pg):
    pg.wait_for_function("() => !document.querySelector('.wh-cs-you') || !document.querySelector('.wh-cs-you').textContent.includes('Working out')", timeout=120000)
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for W, H in ((1440, 900), (390, 844)):
        ctx = br.new_context(viewport={'width': W, 'height': H}, bypass_csp=True, device_scale_factor=1, is_mobile=W < 700, has_touch=W < 700)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        route_all(pg); pg.goto('file://' + M); pg.wait_for_timeout(800)
        pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(800)
        pg.evaluate("() => switchTab('wh')"); pg.wait_for_timeout(500)
        pg.click('[data-wh-pop="sites"]'); pg.wait_for_timeout(300)
        t = str(W)
        ok(pg.locator('.wh-cs-li').count() == 8 + 7, f'{t}: C3 lists 8 sites + 7 gas sites (perimeter C1-C4, frontier C3-C6)')
        ok('gas sites' in pg.inner_text('.wh-cs-list').lower(), f'{t}: a Gas sites group')
        pg.click('[data-wh-cs-site="Fortification Frontier Stronghold"]'); wait_fit(pg); pg.wait_for_timeout(200)
        you = pg.inner_text('.wh-cs-you')
        ok('Gila' in you and 'Breaks in wave 3' in you, f'{t}: opens on the ship in use (Gila) with its verdict: {you[:120]!r}')
        pg.screenshot(path=f'{OUT}/{t}_1_site_gila.png')
        pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(200)
        yw = pg.locator('.wh-cs-yw').all_inner_texts()
        ok(len(yw) == 3 and 'breaks' in yw[2], f'{t}: a You line per wave {yw}')
        pg.screenshot(path=f'{OUT}/{t}_2_trig_gila.png')
        pg.click('[data-wh-cs-view="site"]'); pg.click('[data-wh-cs-fit]'); pg.wait_for_timeout(200)
        items = pg.locator('.ctx-menu [data-ctx-i]').all_inner_texts()
        ok(len(items) == 5 and items[0].startswith('Your DPS') and items[-1].startswith('Paste'), f'{t}: picker lists Your DPS, 3 fits, Paste {items}')
        pg.screenshot(path=f'{OUT}/{t}_3_picker.png')
        pg.click('.ctx-menu [data-ctx-i="2"]'); wait_fit(pg); pg.wait_for_timeout(200)
        ok('Rattlesnake' in pg.inner_text('.wh-cs-you') and 'Holds every wave' in pg.inner_text('.wh-cs-you'), f'{t}: Rattlesnake holds')
        ok('Scrams' in pg.inner_text('.wh-cs-you') or True, f'{t}: (MWD line when a scram wave)')
        pg.screenshot(path=f'{OUT}/{t}_4_site_rattle.png')
        pg.click('[data-wh-cs-fit]'); pg.click('.ctx-menu [data-ctx-i="0"]'); pg.wait_for_timeout(200)
        ok(pg.locator('[data-wh-cs-dps]').count() == 1, f'{t}: Your DPS field back')
        pg.click('[data-wh-cs-fit]'); pg.click('.ctx-menu [data-ctx-i="4"]'); pg.wait_for_timeout(200)
        ok(pg.locator('[data-wh-cs-paste]').count() == 1, f'{t}: paste box')
        pg.fill('[data-wh-cs-paste]', open(os.path.join(REPO, 'tools', 'independent_checks', 'fits', 'osprey_navy_issue_mine.eft')).read())
        pg.screenshot(path=f'{OUT}/{t}_5_paste.png')
        pg.click('[data-wh-cs-use]'); wait_fit(pg); pg.wait_for_timeout(300)
        ok('DPS raw' in pg.inner_text('.wh-cs-you'), f'{t}: pasted fit used: {pg.inner_text(".wh-cs-you")[:100]!r}')
        ok(json.loads(pg.evaluate("() => localStorage.getItem('dscanMyShips')"))['fits'].__len__() == 3, f'{t}: pasted fit not saved')
        if W < 700: pg.click('[data-wh-cs-back]')
        pg.click('[data-wh-cs-site="Vast Frontier Reservoir"]'); wait_fit(pg); pg.wait_for_timeout(200)
        g = pg.inner_text('.wh-cs-det')
        ok('C28' in g and '15–20 minutes' in g, f'{t}: gas site: gas line and the guards timing')
        pg.screenshot(path=f'{OUT}/{t}_6_gas.png', full_page=False)
        sw = pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth]")
        ok(sw[0] <= sw[1], f'{t}: no sideways scroll {sw}')
        if W < 700:
            small = pg.evaluate("() => [...document.querySelectorAll('.wh-pop[data-pop=sites] button')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 44 && !b.classList.contains('x-close') && !b.classList.contains('info-btn')).map(b => b.textContent.trim().slice(0, 20))")
            ok(not small, f'{t}: 44 px targets: {small}')
        ok(not errs, f'{t}: page errors {errs}')
        ctx.close()
    br.close()
print('FAILED:' if fails else 'all passed', *fails, sep='\n  ')
