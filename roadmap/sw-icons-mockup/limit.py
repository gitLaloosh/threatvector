"""The limit note: 20 saved → Add character shows the note, no EVE login button; 19 saved → the permission list and the button.
Also the switcher's Add icon opens it. Usage: python3 -I limit.py sw_icons_mockup.html <out dir>
"""
import sys, pathlib
from playwright.sync_api import sync_playwright
src, outd = sys.argv[1:3]; url = pathlib.Path(src).resolve().as_uri(); fails = []
def ok(c, m): print(('ok   ' if c else 'FAIL ') + m); fails.append(m) if not c else None
with sync_playwright() as p:
    b = p.chromium.launch()
    for W in (1440, 390):
        for n in (19, 20):
            pg = b.new_page(viewport={'width': W, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.goto(url); pg.wait_for_function('window.mockSw', timeout=30000)
            pg.evaluate(f'(() => {{ mockSw.S.n = {n}; mockSw.seed(); mockSw.open(); }})()')
            pg.click('.ctx-menu [data-ctx-t="0"]')
            pg.wait_for_timeout(400)
            r = pg.evaluate("() => { const t = document.getElementById('eveTab'); return {vis: !!(t && t.offsetParent), note: !!(t && /keeps up to 20 characters/.test(t.textContent)), go: !!(t && t.querySelector('[data-sso=\"add-go\"]')), perms: !!(t && t.querySelector('[data-ch-perm]')), sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth}; }")
            tag = f'{W}px {n} saved'
            ok(r['vis'], f'{tag}: the Add icon opens the Characters tab')
            if n == 20: ok(r['note'] and not r['go'] and not r['perms'], f'{tag}: the note, no permission list, no EVE button')
            else: ok(not r['note'] and r['go'] and r['perms'], f'{tag}: the permission list and the EVE button')
            ok(r['sw'] <= r['cw'], f'{tag}: no sideways scroll'); ok(not errs, f'{tag}: no page errors {errs[:2]}')
            el = pg.query_selector('#eveTab .ch-addp')
            if el: el.screenshot(path=f'{outd}/limit_{W}_{n}.png')
            pg.close()
    b.close()
print(len(fails), 'failed')
