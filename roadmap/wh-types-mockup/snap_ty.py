"""Playwright checks and shots of wh_types_mockup.html at 1440 and 390 px (no network).
Usage: python3 -I snap_ty.py wh_types_mockup.html <shots dir>"""
import sys, os, pathlib
from playwright.sync_api import sync_playwright
page_path, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
url = pathlib.Path(page_path).resolve().as_uri(); fails = []
def ok(c, m): print(('ok   ' if c else 'FAIL ') + m); (None if c else fails.append(m))
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1440, 900), (390, 844)):
        ctx = b.new_context(viewport={'width': w, 'height': h}, bypass_csp=True, has_touch=w < 600, is_mobile=w < 600)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        pg.goto(url); pg.wait_for_timeout(2500)
        pop = pg.locator('.wh-pop[data-pop="types"]')
        ok(pop.is_visible(), f'{w}: Types pop-up open')
        ok(pg.locator('[data-wh-pop="types"]').is_visible(), f'{w}: Types button shows')
        sw = pg.evaluate('document.documentElement.scrollWidth'); ok(sw <= w, f'{w}: no sideways scroll ({sw})')
        tb = pg.evaluate('''(() => { const c = document.querySelector('.wh-ctl'); const r = c.getBoundingClientRect(); return [r.left, r.right, c.scrollWidth, c.clientWidth]; })()''')
        ok(tb[0] >= 0 and tb[1] <= w and tb[2] <= tb[3] + 1, f'{w}: toolbar fits {tb}')
        if w > 600:
            ok(pg.locator('.wty-grid tr.on').count() == 1, f'{w}: one lit row')
            ok('C3' in pg.locator('.wty-grid tr.on th').inner_text(), f'{w}: lit row is the C3')
            ok(pg.locator('.wty-grid tr.on td [data-wty]').count() > 5, f'{w}: C3 row has codes')
            pw = pg.evaluate('''(() => { const p = document.querySelector('.wh-pop[data-pop="types"]'); return [p.scrollWidth, p.clientWidth]; })()''')
            ok(pw[0] <= pw[1] + 1, f'{w}: grid fits the pop-up {pw}')
            pg.screenshot(path=f'{out}/ty_{w}_c3.png')
            pg.locator('.wty-grid tr.on [data-wty="N968"]').click(); pg.wait_for_timeout(100)
            d = pg.locator('[data-wty-det]').inner_text(); ok('N968' in d and '2,000,000' in d, f'{w}: detail: {d}')
            pg.locator('#tyBar [data-m="hs"]').click(); pg.wait_for_timeout(300)
            ok('HS' in pg.locator('.wty-grid tr.on th').inner_text(), f'{w}: focus on highsec lights HS')
            pg.screenshot(path=f'{out}/ty_{w}_hs.png')
        else:
            ok(pg.locator('.wty-list').is_visible() and not pg.locator('.wty-grid').is_visible(), f'{w}: list, not grid')
            ok(pg.locator('[data-wty-from]').input_value() == 'c3', f'{w}: From defaults to the C3 in focus')
            small = pg.evaluate('''[...document.querySelectorAll('.wty-list [data-wty], [data-wty-from]')].filter(e => e.getBoundingClientRect().height < 44).length''')
            ok(small == 0, f'{w}: tap targets 44 px ({small} small)')
            pg.screenshot(path=f'{out}/ty_{w}_c3.png')
            pg.select_option('[data-wty-from]', 'c5'); pg.wait_for_timeout(100)
            ok(pg.locator('.wty-list [data-wty="H296"]').count() == 1, f'{w}: C5 list has H296')
            pg.locator('.wty-list [data-wty="H296"]').tap(); pg.wait_for_timeout(100)
            d = pg.locator('[data-wty-det]').inner_text(); ok('H296' in d and 'static' in d, f'{w}: detail: {d}')
            pg.screenshot(path=f'{out}/ty_{w}_c5.png', full_page=False)
            pp = pg.evaluate('''(() => { const p = document.querySelector('.wh-pop[data-pop="types"]'); return [p.scrollWidth, p.clientWidth]; })()''')
            ok(pp[0] <= pp[1] + 1, f'{w}: no sideways scroll in the sheet {pp}')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(100); ok(not pop.is_visible(), f'{w}: Esc closes it')
        ok(not errs, f'{w}: no page errors {errs[:2]}')
        ctx.close()
    b.close()
print(len(fails), 'failed')
