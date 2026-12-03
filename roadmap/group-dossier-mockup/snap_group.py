"""Screenshots of the Group Analyzer mockup. python3 -I snap_group.py <abs page.html> <out dir>"""
import os, sys
from playwright.sync_api import sync_playwright
import base64
# CCP's image server isn't reachable from the sandbox: every ship icon answers with one grey 1x1 PNG (the owner's browser loads the real ones)
PNG1 = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkqGeoBwADhQGAWjR9awAAAABJRU5ErkJggg==')
def icons(ctx): ctx.route('https://images.evetech.net/**', lambda r: r.fulfill(status=200, content_type='image/png', body=PNG1))
page_path, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1440, 1000), (390, 844)):
        ctx = b.new_context(viewport={'width': w, 'height': h}, bypass_csp=True, has_touch=w < 600)
        icons(ctx); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + page_path)
        pg.wait_for_function('window.__MKREADY || window.__MKERR', timeout=60000)
        print(w, 'err:', pg.evaluate('window.__MKERR'))
        pg.screenshot(path=f'{out}/g{w}_top.png', full_page=False)
        pg.click('.gd-fl button >> nth=1')
        pg.click('#groupDossier button.gd-frow >> nth=0')
        pg.click('#groupDossier button.gd-hgb >> nth=0')
        pg.wait_for_timeout(300)
        pg.locator('#groupDossier .pd-rw.open').scroll_into_view_if_needed()
        pg.screenshot(path=f'{out}/g{w}_open.png', full_page=False)
        pg.screenshot(path=f'{out}/g{w}_full.png', full_page=True)
        pg.click('#gdEpBtn'); pg.wait_for_timeout(200)
        pg.locator('#gdEp').scroll_into_view_if_needed()
        pg.screenshot(path=f'{out}/g{w}_ep.png', full_page=False)
        sw = pg.evaluate('document.documentElement.scrollWidth - innerWidth')
        print(w, 'sideways', sw, 'errors', errs[:5])
        ctx.close()
    b.close()
