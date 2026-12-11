"""Saved runs redesign mockup: screenshots of each scene x layout at 1440 and 390, plus basic checks (no page errors, no sideways scroll,
row heights). python3 -I snap_sr.py saved_runs_mockup.html <outdir>"""
import os, sys, json
from playwright.sync_api import sync_playwright
src, out = os.path.abspath(sys.argv[1]), sys.argv[2]
os.makedirs(out, exist_ok=True)
fails = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(1440, 900), (390, 844)]:
        pg = b.new_page(viewport={'width': w, 'height': h}, bypass_csp=True)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('http*://**', lambda r: r.abort())
        pg.goto('file://' + src)
        pg.wait_for_function('window.__MKREADY || window.__MKERR', timeout=120000)
        e = pg.evaluate('window.__MKERR')
        if e: print('boot error', e); sys.exit(1)
        for lay in ['tabs', 'after', 'today']:
            for sc in ['fold', 'during', 'end', 'runs', 'unfold', 'del']:
                pg.evaluate(f"(async () => {{ window.MD_LAYOUT = '{lay}'; await MDscene('{sc}'); }})()")
                pg.wait_for_timeout(600)
                m = pg.evaluate("""() => { const ul = document.querySelector('#whMassRuns'); const lis = ul ? [...ul.querySelectorAll(':scope > li:not(.wh-sub)')] : [];
                    const pop = document.querySelector('.wh-pop'); if(pop) pop.scrollTop = 0;
                    return {n: lis.length, hs: lis.map(l => Math.round(l.getBoundingClientRect().height)), list: ul ? Math.round(ul.getBoundingClientRect().height) : 0,
                      side: document.documentElement.scrollWidth > innerWidth + 1,
                      small: [...document.querySelectorAll('#whMassRuns button')].filter(x => x.offsetParent && innerWidth < 600 && x.getBoundingClientRect().height < 43.5).map(x => x.textContent.trim().slice(0, 20))}; }""")
                print(w, lay, sc, json.dumps(m))
                if m['side']: fails.append(f'{w} {lay} {sc}: sideways scroll')
                if lay != 'today' and m['small']: fails.append(f'{w} {lay} {sc}: under 44 px: {m["small"]}')
                el = pg.query_selector('.wh-pop.hm-pop:not([hidden])') or pg.query_selector('.hm-pop')
                (el or pg).screenshot(path=os.path.join(out, f'{sc}_{lay}_{w}.png'))
        if errs: fails.append(f'{w}: page errors {errs[:3]}')
        pg.close()
    b.close()
print('FAILS', fails if fails else 0)
