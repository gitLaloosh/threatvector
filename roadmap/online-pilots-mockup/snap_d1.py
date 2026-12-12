"""Clicks through online_pilots_mockup.html at 1440 and 390 px (Playwright, no network) and saves screenshots.

Usage: python3 -I snap_d1.py online_pilots_mockup.html <shots dir>
"""
import sys, os, pathlib
from playwright.sync_api import sync_playwright
page_path, shots = sys.argv[1], sys.argv[2]
os.makedirs(shots, exist_ok=True)
url = pathlib.Path(page_path).resolve().as_uri()
fails, checks = [], 0
def ok(c, what):
    global checks
    checks += 1
    if not c: fails.append(what)

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1440, 900), (390, 844)):
        ctx = b.new_context(viewport={'width': w, 'height': h}, bypass_csp=True)
        ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_function('window.mkSys && window.mkSys.length === 4', timeout=20000); pg.wait_for_timeout(500)
        S = pg.evaluate('window.mkSys')
        # default: online only
        n0 = pg.evaluate(f'shPilotsAt({S[0]}).length'); n1 = pg.evaluate(f'shPilotsAt({S[1]}).length'); n2 = pg.evaluate(f'shPilotsAt({S[2]}).length')
        ok((n0, n1, n2) == (3, 0, 1), f'{w}: online-only counts {(n0, n1, n2)} != (3, 0, 1)')
        ok(pg.evaluate('localStorage.getItem("tvWhPilAll")') is None, f'{w}: nothing stored before the switch is touched')
        pg.screenshot(path=f'{shots}/{w}_1_map_online_only.png')
        shown = pg.evaluate(f'shPilShow({S[0]}, null)')
        ok(shown, f'{w}: hover list shows')
        txt = pg.locator('.sh-pil').inner_text()
        ok('3 pilots' in txt and 'status unknown' not in txt and 'logged off' not in txt, f'{w}: hover list online only: {txt[:80]!r}')
        pg.screenshot(path=f'{shots}/{w}_2_hover_online_only.png')
        # the switch in Wormholes settings
        pg.evaluate('whPop("set")'); pg.wait_for_timeout(200)
        sw = pg.locator('[data-pop="set"] input[data-wh-sw="pilall"]')
        ok(sw.count() == 1 and not sw.is_checked(), f'{w}: switch present and off')
        ok(pg.locator('[data-pop="set"] .wh-sub', has_text='Pilots').count() == 1, f'{w}: Pilots heading')
        pg.screenshot(path=f'{shots}/{w}_3_settings.png')
        lab = pg.locator('[data-pop="set"] label.wh-lz').bounding_box()
        if w == 390: ok(lab and lab['height'] >= 20, f'{w}: switch row size {lab}')
        sw.click(); pg.wait_for_timeout(200)
        ok(pg.evaluate('localStorage.getItem("tvWhPilAll")') == 'true', f'{w}: switch saved')
        n0 = pg.evaluate(f'shPilotsAt({S[0]}).length'); n1 = pg.evaluate(f'shPilotsAt({S[1]}).length'); n2 = pg.evaluate(f'shPilotsAt({S[2]}).length')
        ok((n0, n1, n2) == (5, 2, 2), f'{w}: all counts {(n0, n1, n2)} != (5, 2, 2)')
        pg.evaluate('whPop("set")'); pg.wait_for_timeout(100)
        pg.evaluate(f'shPilShow({S[0]}, null)')
        txt = pg.locator('.sh-pil').inner_text()
        ok('5 pilots · 3 online' in txt and 'status unknown' in txt and 'logged off' in txt, f'{w}: hover list with offline: {txt[:120]!r}')
        ok(pg.locator('.sh-pil .sh-pr.sh-dim').count() == 2, f'{w}: two dimmed rows')
        order = pg.evaluate("[...document.querySelectorAll('.sh-pil .sh-pr')].map(r => r.classList.contains('sh-dim'))")
        ok(order == sorted(order), f'{w}: online first {order}')
        pg.screenshot(path=f'{shots}/{w}_4_hover_with_offline.png')
        pg.evaluate(f'shPilShow(null, null)')
        pg.evaluate(f'whPnSet("sum"); whSelect({S[0]})'); pg.wait_for_timeout(400)
        sec = pg.locator('#whPnSum .wh-sub', has_text='Pilots here')
        ok(sec.count() >= 1 and '5 pilots · 3 online' in sec.first.inner_text().lower(), f'{w}: Pilots here heading: {sec.first.inner_text() if sec.count() else None!r}')
        sec.first.scroll_into_view_if_needed(); pg.screenshot(path=f'{shots}/{w}_5_system_panel.png')
        ok(pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), f'{w}: no sideways scroll')
        ok(not errs, f'{w}: page errors {errs[:2]}')
        ctx.close()
    b.close()
print(f'{checks} checks, {len(fails)} failed')
for f in fails: print('FAIL', f)
