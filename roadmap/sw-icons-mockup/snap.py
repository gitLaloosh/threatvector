"""Clicks through sw_icons_mockup.html at 1440 and 390 px: menu fits the window, list scrolls, heading stays, no sideways scroll, no errors.

Usage: python3 -I snap.py sw_icons_mockup.html <out dir>
"""
import sys, os, pathlib
from playwright.sync_api import sync_playwright
src, outd = sys.argv[1], sys.argv[2]; os.makedirs(outd, exist_ok=True)
url = pathlib.Path(src).resolve().as_uri()
fails = []
def ok(c, msg):
    print(('ok   ' if c else 'FAIL ') + msg)
    if not c: fails.append(msg)
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H, tag in [(1440, 900, 'd'), (1440, 600, 'dshort'), (390, 844, 'p')]:
        for n in (3, 11, 20):
            for look in ('new', 'old'):
                pg = b.new_page(viewport={'width': W, 'height': H}, bypass_csp=True)
                errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.goto(url); pg.wait_for_function('window.mockSw', timeout=30000)
                pg.evaluate(f'(() => {{ mockSw.S.n = {n}; mockSw.S.look = "{look}"; mockSw.seed(); mockSw.open(); }})()')
                pg.wait_for_selector('.ctx-menu')
                r = pg.evaluate('''() => { const m = document.querySelector('.ctx-menu'), L = m.querySelector('.it-rp-btns'), mr = m.getBoundingClientRect();
                  const tl = [...m.querySelectorAll('[data-ctx-t]')].map(x => { const q = x.getBoundingClientRect(); return [q.width, q.height, x.title]; });
                  const items = [...L.querySelectorAll('button')].map(x => x.textContent);
                  return {top: mr.top, bottom: mr.bottom, H: innerHeight, sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
                    canScroll: L.scrollHeight > L.clientHeight + 1, tl, items, focus: document.activeElement && document.activeElement.textContent}; }''')
                name = f'{tag}_{n}_{look}'
                pg.screenshot(path=f'{outd}/{name}.png')
                if look == 'new':
                    ok(r['top'] >= 0 and r['bottom'] <= r['H'], f'{name}: menu inside the window ({r["top"]:.0f}-{r["bottom"]:.0f} of {r["H"]})')
                    ok(len(r['items']) == n and not any('character' in t for t in r['items']), f'{name}: list holds the {n} characters only')
                    sz = 44 if W < 600 else 32
                    ok(len(r['tl']) == 2 and all(abs(w - sz) < 1 and abs(h - sz) < 1 for w, h, _ in r['tl']), f'{name}: two {sz} px icons {r["tl"]}')
                    ok(r['focus'] in r['items'], f'{name}: focus on a character ({r["focus"]})')
                    if r['canScroll']:
                        pg.evaluate("document.querySelector('.ctx-menu .it-rp-btns').scrollTop = 9999")
                        st = pg.evaluate("(() => { const h = document.querySelector('.ctx-menu .ctx-mt').getBoundingClientRect(), m = document.querySelector('.ctx-menu').getBoundingClientRect(); return h.top - m.top; })()")
                        ok(st < 8, f'{name}: heading stays while the list scrolls')
                        pg.screenshot(path=f'{outd}/{name}_scrolled.png')
                else:
                    print(f'info {name}: today, menu {r["top"]:.0f}-{r["bottom"]:.0f} of {r["H"]}' + ('  (runs off the window)' if r['bottom'] > r['H'] else ''))
                ok(r['sw'] <= r['cw'], f'{name}: no sideways scroll')
                ok(not errs, f'{name}: no page errors {errs[:2]}')
                pg.close()
    b.close()
print(len(fails), 'failed')
