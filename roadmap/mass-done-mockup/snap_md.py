"""Screenshots of the Mass Done + pinned runs mockup: python3 -I snap_md.py mock.html outdir  (Playwright, system Chrome, 1440 and 390 px)."""
import sys, os
from playwright.sync_api import sync_playwright
f = os.path.abspath(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h in [(1440, 900), (390, 844)]:
        for L in ['after', 'today']:
            for s in ['end', 'menu', 'next', 'runs']:
                pg = b.new_page(viewport={'width': w, 'height': h}, bypass_csp=True); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.goto('file://' + f); pg.wait_for_function('window.__MKREADY || window.__MKERR', timeout=60000)
                e = pg.evaluate('window.__MKERR || ""')
                if e: print('BOOT', e); break
                pg.evaluate(f'window.MD_LAYOUT = "{L}"'); pg.evaluate(f'MDscene("{s}")'); pg.wait_for_timeout(400)
                pop = pg.locator('.wh-pop[data-pop="mass"]')
                pop.screenshot(path=f'{out}/{w}_{L}_{s}.png') if s != 'menu' else pg.screenshot(path=f'{out}/{w}_{L}_{s}.png')
                if errs: print(w, L, s, 'ERR', errs[:2])
                pg.close()
    b.close()
print('done')
