"""The tool's name and header (v2026.10.14.60, the rename to EVE Threat Assessment; v2026.11.06.2, to Threat Vector).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/header_check.py [index.html]   -> 'FAILURES: N' (must be 0)

The owner 2026-10-25: "EVE Threat Assessment", tagline A, tab title with "(ETA)", only what users see renamed. Checks, at
1440, 375 and 320 px (v.63):
  * the browser tab title, the header's name and its one-line tagline; the ESI caching sentence is the Refresh item
    data button's hover; the three tabs keep their names; v2026.10.14.62: in the order Pilot, Fit, D-Scan (v2026.10.30.1: Intel, System, Pilot, Fit, opening on Intel), the page
    opening on the Pilot Analyzer;
  * the name doesn't run into the version tag, and nothing scrolls sideways;
  * v2026.10.14.63: the Refresh item data icon sits at the right of the name's row (30 px, 44 px on a phone); a press
    shows its status where the version tag is, and the tag comes back 5 s later;
  * a ship saved before the rename (localStorage "dscanMyShip", the key kept on purpose) is still there after a reload.
v2026.11.06.2 (build queue 013, the owner 2026-11-04): title "Threat Vector · EVE Online threat assessment", the name "Threat Vector",
the footer's source link written in (https://github.com/gitLaloosh/threatvector-source), and the CNAME file at the repository root is exactly "threatvector.space" and a newline.
Build queue 143 (roadmap/map-tabs-layout-plan.md 2a): no tagline; one row at every width; the version and the refresh button beside the budgets, or
in the footer when the row has no room (every width is map_tabs_layout_check's). No page errors.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esi_from_sde import route_all
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(HERE, '..', '..', 'index.html')))
OSPREY = open(os.path.join(HERE, '..', 'independent_checks', 'fits', 'osprey_navy_issue_mine.eft'), encoding='utf-8').read()

fails = 0
def check(ok, msg):
    global fails
    print(('OK   ' if ok else 'FAIL ') + msg); fails += not ok

def run(b, W):
    ctx = b.new_context(bypass_csp=True, viewport={'width': W, 'height': 800}, is_mobile=W < 600, has_touch=W < 600); pg = ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    route_all(pg); pg.goto('file://' + HTML); pg.evaluate("localStorage.removeItem('dscanMyShip')"); pg.reload()
    h = pg.evaluate("""() => { const hero = document.querySelector('header.hero'), b = document.getElementById('refreshCacheBtn');
        return {title: document.title, h1: hero.querySelector('h1').textContent, p: [...hero.querySelectorAll('p')].map(p => p.textContent),
          btn: b.title, tabs: [...document.querySelectorAll('.tab-btn')].filter(t => t.checkVisibility()).map(t => t.textContent.trim())}   /* v.94: the Fleet tab is hidden until a fleet is open */; }""")
    check(h['title'] == 'Threat Vector \u00b7 EVE Online threat assessment' and h['h1'] == 'Threat Vector', f'{W}: tab title "{h["title"]}", header "{h["h1"]}"')
    check(h['p'] == [], f'{W}: no tagline (143) {h["p"]}')
    # v2026.11.06.2: the footer's source link is written in; the address-built span is gone
    ft = pg.evaluate("() => [...document.querySelectorAll('#siteFoot a')].filter(a => a.textContent === 'Source').map(a => a.getAttribute('href'))")
    check(ft == ['https://github.com/gitLaloosh/threatvector-source'], f'{W}: the footer links the source, written in {ft}')
    check('ESI' in h['btn'] and 'week' in h['btn'], f'{W}: the caching sentence is the Refresh button\'s hover ("{h["btn"]}")')
    check(h['tabs'] == (['Intel', 'Wormholes', 'System Analyzer', 'Group Analyzer', 'Pilot Analyzer', 'Fit Analyzer'] if W >= 1400 else ['Intel', 'More']), f'{W}: the tabs keep their names (048: Wormholes after Intel; under 600 px the rest are under More), in the order of use: Intel, System Analyzer (was D-Scan, v.81), Pilot, Fit (v2026.10.30.1) {h["tabs"]}')
    # v2026.10.30.1 (the owner: "Intel, System, Pilot, Fit; open on Intel"): the page opens on Intel (v.62 to v2026.10.29.8: the Pilot Analyzer)
    shown = pg.evaluate("() => [...document.querySelectorAll('.tab-panel')].filter(p => getComputedStyle(p).display !== 'none').map(p => p.id).concat([document.querySelector('.tab-btn.active').id])")
    check(shown == ['tabIntel', 'tabBtnIntel'], f'{W}: opens on Intel {shown}')
    sw = pg.evaluate('document.documentElement.scrollWidth')
    check(sw <= W, f'{W}: nothing scrolls sideways ({sw})')
    rb = pg.evaluate("""() => { const b = document.getElementById('refreshCacheBtn'), r = b.getBoundingClientRect(), t = document.querySelector('.build-tag').getBoundingClientRect(), g = b.querySelector('svg').getBoundingClientRect();   // 143: on a phone the 44 px touch area reaches up, its icon is level with the version
        return {foot: !!b.closest('#siteFoot'), label: b.getAttribute('aria-label'), w: r.width, h: r.height, beside: r.left - t.right, mid: Math.abs((g.top + g.bottom - t.top - t.bottom) / 2), text: b.textContent.trim()}; }""")
    size = (44, 44) if W < 600 else (22, 22) if rb['foot'] else (26, 26)
    check(rb['label'] == 'Refresh item data' and rb['text'] == '' and abs(rb['w'] - size[0]) < 1 and abs(rb['h'] - size[1]) < 1 and 0 < rb['beside'] < 20 and rb['mid'] < 2 and rb['foot'] == (W < 1400),
          f'{W}: the refresh icon right after the version tag, {size} px, in the {"footer" if W < 1400 else "header"} ({rb})')
    if W > 600:
        # pressing it: the status takes the version tag's place, then the tag comes back
        pg.click('#refreshCacheBtn'); pg.wait_for_timeout(300)
        st = pg.evaluate("() => [document.getElementById('cacheStatus').hidden, document.getElementById('cacheStatus').textContent, document.querySelector('.build-tag').hidden]")
        check(st[0] is False and st[1].startswith('Cleared') and st[2] is True, f'{W}: after a press the status shows in the version tag\'s place {st}')
        pg.wait_for_timeout(5300)
        st = pg.evaluate("() => [document.getElementById('cacheStatus').hidden, document.querySelector('.build-tag').hidden]")
        check(st == [True, False], f'{W}: 5 s later the version tag is back {st}')
    if W > 600:
        # a ship saved under the old name's key is still there after a reload
        pg.click('#profileFitL'); pg.fill('#myShipEft', OSPREY); pg.click('#myShipPanel [data-act="save"]'); pg.wait_for_selector('#myShipPanel .mys-tiles'); pg.keyboard.press('Escape')
        pg.reload(); pg.wait_for_timeout(500)
        chip = ' '.join(pg.evaluate("() => document.querySelector('#profile').textContent").split())   # 032: the Fit lamp shows the fit in use (drawn in capitals, so its text, not innerText)
        check(pg.evaluate("() => !!localStorage.getItem('dscanMyShip')") and 'Osprey Navy Issue' in chip, f'{W}: a saved ship survives a reload under the kept key ("{chip}")')
    check(not errs, f'{W}: no page errors {errs}')
    ctx.close()

CNAME = os.path.join(os.path.dirname(HTML), 'CNAME')
check(os.path.isfile(CNAME) and open(CNAME, 'rb').read() == b'threatvector.space\n', f'CNAME at the root is exactly "threatvector.space" + a newline')

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'))
    run(b, 1920); run(b, 375); run(b, 320)
    b.close()
print(f'FAILURES: {fails}')
