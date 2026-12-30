"""python3 -I snap.py <mockup.html> <shots dir>: every scene at 1440 and 390 px; the sign's number, order, height, sideways scroll, page errors."""
import os, sys
from playwright.sync_api import sync_playwright
f, out = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); bad = n = 0
def ok(c, t):
    global bad, n; n += 1
    if not c: bad += 1; print('FAIL', t)
W = {'set': ('mid', '4'), 'blank': ('mid', '4'), 'crit': ('hi', '4'), 'zero': ('none', '0'), 'open': ('mid', '4'), 'old': ('mid', '4'), 'track': ('mid', '4'), 'mass': ('mid', '4')}
SAY = {'old': 'is probably gone', 'track': 'Online, not tracked: Mk Hotel', 'open': '1 of them in k-space, locked out'}
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1440, 1000), (390, 844)):
        c = b.new_context(viewport={'width': w, 'height': h}, bypass_csp=True, has_touch=w < 600, device_scale_factor=2); c.route('http*://**', lambda r: r.abort()); g = c.new_page(); errs = []; g.on('pageerror', lambda e: errs.append(str(e)))
        g.goto('file://' + f); g.wait_for_function('window.__MKREADY || window.__MKERR', timeout=60000); ok(not g.evaluate('window.__MKERR'), g.evaluate('window.__MKERR'))
        for k, (cls, num) in W.items():
            g.evaluate(f"MDscene('{k}')"); g.wait_for_timeout(350); r = g.locator('button.rs:visible'); ok(r.count() == 1, f'{w} {k}: {r.count()} signs')
            if r.count() == 1: ok(cls in r.get_attribute('class').split() and r.locator('.rs-sign').inner_text().strip() == num, f'{w} {k}: {r.inner_text()!r}')
            ok(r.evaluate("e => { const q = e.getBoundingClientRect(), a = [...e.children].map(x => x.getBoundingClientRect()); return a.every(x => x.top >= q.top && x.bottom <= q.bottom && x.right <= q.right + 1) && a[2].left >= a[1].right - 1; }"), f'{w} {k}: the sign is squashed or wraps')
            ok(g.evaluate("(c => { const v = document.querySelector('.wh-box canvas'), l = whS.lnMenu ? whLnOf(whS.lnMenu) : hmLinkLive(), q = whS.M.gauges.find(z => z.l === l).q, m = whS.M.cam, d = devicePixelRatio; const p = v.getContext('2d').getImageData(((q.x - m.x) * m.s + 20) * d, ((q.y - m.y) * m.s - 13 * Math.max(m.s, .9) - 26) * d, 1, 1).data; return p[0] > 150; })()") == (cls != 'none'), f'{w} {k}: the tab on the map')
            if k in SAY: ok(SAY[k] in g.locator('.rc-box:visible').inner_text(), f"{w} {k}: words: {g.locator('.rc-box:visible').inner_text()!r}")
            ok(g.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'{w} {k}: sideways'); ok(g.evaluate("[...document.querySelectorAll('.wh-smenu:not([hidden]), .rc-box')].every(e => e.scrollWidth <= e.clientWidth + 1)"), f'{w} {k}: a box scrolls sideways')
            m = g.evaluate("(() => { const m = document.querySelector('.wh-smenu:not([hidden])'); if(!m) return null; const y = (q) => { const x = m.querySelector(q); return x ? Math.round(x.getBoundingClientRect().top - m.getBoundingClientRect().top + m.scrollTop) : null; }; return {shown: m.clientHeight, all: m.scrollHeight, types: y('.ct'), life: y('.wh-lnk'), rm: y('[data-wh-ln=rm]')}; })()")
            print(w, k, m); g.screenshot(path=f'{out}/{w}_{k}.png')
        g.evaluate("MDscene('track')"); g.wait_for_timeout(300); g.locator('[data-rc-trk]').click(); g.wait_for_timeout(150); ok('Tracking Mk Hotel: no location yet.' in g.locator('.rc-box:visible').inner_text(), f'{w}: after Track')
        g.evaluate("MDscene('blank')"); g.wait_for_timeout(300); g.locator('[data-ct$=":N766"]').click(); g.wait_for_timeout(150); ok(g.locator('.ct [aria-pressed=true]').count() == 2, f'{w}: one press sets both sides')
        ok(not errs, f'{w} errors {errs[:3]}')
    b.close()
print(n, 'checks,', bad, 'failed')
