import sys, base64
from playwright.sync_api import sync_playwright
PNG1 = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkqGeoBwADhQGAWjR9awAAAABJRU5ErkJggg==')
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1440, 390):
        ctx = b.new_context(viewport={'width': w, 'height': 1000}, bypass_csp=True)
        ctx.route('https://images.evetech.net/**', lambda r: r.fulfill(status=200, content_type='image/png', body=PNG1))
        pg = ctx.new_page(); pg.goto('file://' + sys.argv[1]); pg.wait_for_function('window.__MKREADY', timeout=60000)
        for L in '6ABCDE':
            pg.click(f'[data-mk-layout="{L}"]')
            h = pg.evaluate("document.querySelector('#groupDossier button.gd-frow').getBoundingClientRect().top - document.querySelector('#groupDossier .pd-head').getBoundingClientRect().bottom")
            print(w, L, round(h))
        if w == 1440:
            pg.click('[data-mk-layout="A"]'); pg.locator('#groupAff').scroll_into_view_if_needed(); pg.locator('#groupAff').screenshot(path='shots/aff.png')
        ctx.close()
    b.close()
