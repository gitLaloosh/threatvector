import sys, base64
from playwright.sync_api import sync_playwright
PNG1 = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkqGeoBwADhQGAWjR9awAAAABJRU5ErkJggg==')
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1440, 1920, 390):
        ctx = b.new_context(viewport={'width': w, 'height': 1100}, bypass_csp=True)
        ctx.route('https://images.evetech.net/**', lambda r: r.fulfill(status=200, content_type='image/png', body=PNG1))
        pg = ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto('file://' + sys.argv[1]); pg.wait_for_function('window.__MKREADY', timeout=60000)
        for L in 'EFGHI':
            pg.click(f'[data-mk-layout="{L}"]')
            r = pg.evaluate("""(() => { const m = document.querySelector('#tabGroup .pa-main').getBoundingClientRect(), a = document.querySelector('#groupAff').getBoundingClientRect(), d = document.querySelector('#groupDossier').getBoundingClientRect(), f = document.querySelector('#groupDossier button.gd-frow').getBoundingClientRect(); return [Math.round(a.bottom - m.bottom), Math.round(f.top - m.top), Math.round(document.documentElement.scrollWidth - innerWidth)]; })()""")
            print(w, L, 'empty under search', r[0], '· first fight at', r[1], 'below the heading · sideways', r[2], errs[:1])
            pg.evaluate("window.scrollTo(0, document.querySelector('#tabGroup .pa-top').getBoundingClientRect().top + scrollY - 10)")
            pg.screenshot(path=f'shots/G{L}_{w}.png')
        ctx.close()
    b.close()
