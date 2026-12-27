"""Presses, checks and pictures of the Drifter mockup at 1440 and 390 px. REPO=<repo> PYFA_SRC=<Pyfa> python3 -I snap.py <mockup.html> <outdir>"""
import sys, os
sys.path.insert(0, os.path.join(os.environ['REPO'], 'tools', 'page_checks'))
from esi_from_sde import route_all
from playwright.sync_api import sync_playwright
M, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(OUT, exist_ok=True); fails = []
def ok(c, m):
    print(('ok   ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
READY = "() => !whCs.fitBusy && !(document.querySelector('.wh-cs-you') || {textContent: ''}).textContent.includes('Working out')"
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for W, H in ((1440, 1000), (390, 844)):
        ctx = br.new_context(viewport={'width': W, 'height': H}, bypass_csp=True, is_mobile=W < 700, has_touch=W < 700); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); route_all(pg); pg.goto('file://' + M); pg.wait_for_timeout(800)
        pg.evaluate("() => switchTab('wh')"); pg.wait_for_timeout(400); pg.click('[data-wh-pop="sites"]'); pg.wait_for_timeout(300)
        def site(c, n):
            if W < 700 and pg.locator('[data-wh-cs-back]').is_visible(): pg.click('[data-wh-cs-back]')
            pg.click(f'[data-wh-cs-cls="{c}"]'); pg.click(f'[data-wh-cs-site="{n}"]'); pg.wait_for_function(READY, timeout=150000); pg.wait_for_timeout(300)
        def fit(t):
            pg.click('[data-wh-cs-fit]'); pg.wait_for_timeout(150); pg.locator('.ctx-menu [data-ctx-i]', has_text=t).first.click(); pg.wait_for_function(READY, timeout=150000); pg.wait_for_timeout(1500)
        def view(v): pg.click(f'[data-wh-cs-view="{v}"]'); pg.wait_for_timeout(200)
        def fine(t):
            sw = pg.evaluate("() => { const p = document.querySelector('.wh-pop[data-pop=sites]'); return [p.scrollWidth - p.clientWidth, document.documentElement.scrollWidth - innerWidth]; }"); ok(max(sw) <= 0, f'{W} {t}: no sideways scroll {sw}')
            if W < 700:
                sm = pg.evaluate("() => [...document.querySelectorAll('.wh-cs-det button')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 44).map(b => b.textContent + ' ' + b.getBoundingClientRect().height)"); ok(not sm, f'{W} {t}: 44 px {sm[:4]}')
        for f in ('3 batteries', 'no battery', 'dread'):
            site('c5', 'Core Garrison'); fit(f); print(f'-- {W} {f}:', pg.inner_text('.wh-cs-you').replace('\n', ' | ')[:900]); fine(f + ' site'); pg.screenshot(path=f'{OUT}/{W}_{f.replace(" ", "_")}_site.png')
            view('trig'); fine(f + ' triggers'); print('   ', pg.inner_text('[data-wh-cs-drb]').replace('\n', ' | ')); pg.locator('[data-wh-cs-drb]').scroll_into_view_if_needed(); pg.evaluate("() => { const p = document.querySelector('.wh-pop[data-pop=sites]'); p.scrollTop = p.scrollHeight; }"); pg.wait_for_timeout(100)
            pg.screenshot(path=f'{OUT}/{W}_{f.replace(" ", "_")}_trig.png'); view('site')
        fit('3 batteries'); view('trig'); b = pg.locator('[data-wh-cs-drb] button').first; b.click(); pg.wait_for_timeout(700); ok(pg.evaluate("() => npcShown() && npcV.el.textContent.includes('Drifter Recon')"), f'{W}: its name opens its details'); pg.screenshot(path=f'{OUT}/{W}_details.png'); pg.evaluate("() => npcClose()"); view('site')
        for c, n in (('c6', 'Strange Energy Readings'), ('c5', 'Unsecured Frontier Server Bank'), ('c4', 'Frontier Barracks'), ('c5', 'Forgotten Core Information Pen')):
            site(c, n); how = pg.inner_text('.wh-cs-ul'); ok(('Relay appears' in how) == (n == 'Strange Energy Readings') and ('Upgraded Avenger' in how) == (n in ('Strange Energy Readings', 'Unsecured Frontier Server Bank')), f'{W} {n}: the right lines'); fine(n)
            if W > 700: print('   ', [l for l in how.split('\n') if 'capital' in l.lower()])
        ok(not errs, f'{W}: page errors {errs[:3]}'); ctx.close()
    br.close()
print('FAILED' if fails else 'all passed', *fails, sep='\n  ')
