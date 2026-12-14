"""Research mockup checks + pictures. python3 -I snap_cs.py <mockup.html> <outdir>"""
import sys, os, json
from playwright.sync_api import sync_playwright
M, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(OUT, exist_ok=True)
fails = []
def ok(c, msg):
    if not c: fails.append(msg)
SEED = """() => { const T = whTable(); let id = null; for(const [k, i] of T.at){ if(WH_CLS_KEY[T.cls[i]] === 'c4'){ id = k; break; } }
  localStorage.setItem('tvWhChain', JSON.stringify({v: 1, sys: {[id]: {cls: null, statics: '', t: Date.now(), u: Date.now()}}, links: []})); return id; }"""
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for W, H in ((1440, 900), (390, 844)):
        ctx = br.new_context(viewport={'width': W, 'height': H}, bypass_csp=True, device_scale_factor=1)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        pg.goto('file://' + M); pg.wait_for_timeout(800)
        sid = pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(800)
        pg.evaluate("() => switchTab('wh')"); pg.wait_for_timeout(600)
        pg.click('[data-wh-pop="sites"]'); pg.wait_for_timeout(300)
        t = f'{W}'
        ok(pg.locator('[data-wh-cs-cls="c4"][aria-pressed="true"]').count() == 1, f'{t}: opens on the focused system class (C4)')
        ok(pg.locator('.wh-cs-li').count() == 8, f'{t}: 8 C4 sites listed')
        pg.screenshot(path=f'{OUT}/{t}_list.png')
        pg.click('[data-wh-cs-site="Integrated Terminus"]'); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/{t}_site.png')
        txt = pg.inner_text('.wh-cs-det')
        ok('DPS' in txt and 'how to run it' in txt.lower(), f'{t}: site view')
        pg.fill('[data-wh-cs-dps]', '1200'); pg.wait_for_timeout(100)
        ok(json.loads(pg.evaluate("() => localStorage.getItem('tvWhCsDps')"))['c4'] == 1200, f'{t}: Your DPS kept per class')
        pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/{t}_trig.png', full_page=False)
        ok(pg.locator('.wh-cs-w').count() == 3, f'{t}: 3 waves in Triggers')
        # the last row of each wave with a trigger is the trigger
        last = pg.evaluate("() => [...document.querySelectorAll('.wh-cs-ol')].map(o => { const l = [...o.children]; const k = l.findIndex(x => x.textContent.includes('Trigger')); return k < 0 || k === l.length - 1; })")
        ok(all(last), f'{t}: trigger last in its wave')
        pg.click('[data-wh-cs-cls="c5"]'); pg.click('[data-wh-cs-site="Core Garrison"]'); pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/{t}_c5trig.png')
        ok(pg.locator('.wh-cs-w').count() == 6, f'{t}: Core Garrison 4 waves + 2 escalations')
        sw = pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth]")
        ok(sw[0] <= sw[1], f'{t}: no sideways scroll {sw}')
        if W < 700:
            ok(pg.locator('.wh-cs-list').is_hidden(), f'{t}: list hidden while a site is open')
            pg.click('[data-wh-cs-back]'); ok(pg.locator('.wh-cs-list').is_visible(), f'{t}: back to the list')
            small = pg.evaluate("() => [...document.querySelectorAll('.wh-pop[data-pop=sites] button')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 44 && !b.classList.contains('x-close') && !b.classList.contains('info-btn')).map(b => b.textContent.trim().slice(0, 20))")
            ok(not small, f'{t}: 44 px targets: {small}')
        ok(not errs, f'{t}: page errors {errs}')
        ctx.close()
    br.close()
print('FAILED:' if fails else 'all passed', *fails, sep='\n  ')
