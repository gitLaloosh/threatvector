"""python3 -I snap.py <abs html> <out dir>: each view on a fresh page at 1440 and 390 px; page errors and sideways scroll."""
import os, sys
from playwright.sync_api import sync_playwright
HTML, OUT = sys.argv[1], sys.argv[2]; only = sys.argv[3:] ; os.makedirs(OUT, exist_ok=True); bad = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1440, 1000), (390, 844)):
        for v in ('start', 'map', 'open', 'fight', 'npc', 'empty', 'paste', 'group'):
            if only and v not in only: continue
            c = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h}, has_touch=w < 600, is_mobile=w < 600)
            c.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
            g = c.new_page(); errs = []; g.on('pageerror', lambda e: errs.append(str(e))); g.goto('file://' + HTML)
            g.wait_for_function('() => !!document.getElementById("mkBar") && GD_TABS.dscan.gd.d', timeout=60000); g.wait_for_timeout(500)
            if v in ('start', 'map', 'paste', 'group'): g.evaluate(f"() => __mkShow('{v}')"); g.wait_for_timeout(2500)
            if v == 'fight': g.evaluate("() => { const r = [...document.querySelectorAll('#sdCard button.gd-frow')]; const i = GD_TABS.dscan.gd.d.F.findIndex(f => f.nEmpty); GD_TABS.dscan.gd.shownF = 99; GD_TABS.dscan.gd.open = i; GD_TABS.dscan.render(); document.querySelector('#sdCard .pd-rw.open').scrollIntoView(); }"); g.wait_for_timeout(300)
            if v == 'npc': g.evaluate("() => { const D = GD_TABS.dscan; document.querySelector('#sdCard [data-gd-mode=\"npc\"]').click(); D.gd.open = D.gd.d.F.findIndex(f => f.size === 'npc'); D.render(); }"); g.wait_for_timeout(300)
            if v == 'empty': g.evaluate("() => { document.querySelector('#sdCard [data-gd-empty]').click(); }"); g.wait_for_timeout(1200)
            g.evaluate("() => { document.getElementById('mkBar').style.display = 'none'; }"); full = v not in ('map', 'fight')
            if full: g.evaluate('() => scrollTo(0, 0)')
            g.screenshot(path=os.path.join(OUT, f'{v}_{w}.png'), full_page=full)
            side = g.evaluate('() => document.documentElement.scrollWidth - innerWidth'); bad += bool(errs) + (side > 0)
            print(v, w, 'errors', errs[:3], 'sideways', side, g.evaluate("() => { const d = GD_TABS.dscan.gd.d; return d && [d.F.length, d.nKills, d.nEmpty, d.who.map(r => [r.gk, r.f, r.l]).slice(0, 4)]; }")); c.close()
    b.close()
print('bad', bad)
