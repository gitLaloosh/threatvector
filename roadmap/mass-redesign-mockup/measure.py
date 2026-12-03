import sys, os, json
from playwright.sync_api import sync_playwright
f = sys.argv[1]
lays = ['today','F','E','A','B','C','D']; scenes = ['safe','slow','fast','risky','strand','stuck','done','setup']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h in [(1440, 900), (390, 844)]:
        pg = b.new_page(viewport={'width': w, 'height': h}, bypass_csp=True); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + os.path.abspath(f)); pg.wait_for_function('window.__MKREADY || window.__MKERR', timeout=60000)
        print(w, 'popup visible height', pg.evaluate("document.querySelector('.wh-pop[data-pop=\"mass\"]').clientHeight"))
        for L in lays:
            row = []
            for s in scenes:
                pg.evaluate(f'window.MR_LAYOUT = "{L}"'); pg.evaluate(f'MRscene("{s}")'); pg.wait_for_timeout(400)
                m = pg.evaluate('''() => { const p = document.querySelector('.wh-pop[data-pop="mass"]'); p.scrollTop = 0; const t = p.getBoundingClientRect().top;
                  const a = [...p.querySelectorAll('.hm-ans button')].pop(); const prim = p.querySelector('.mys-primary');
                  const tgt = a || prim; return {ans: tgt ? Math.round(tgt.getBoundingClientRect().bottom - t) : null, full: p.scrollHeight, sw: document.documentElement.scrollWidth > innerWidth || p.scrollWidth > p.clientWidth}; }''')
                row.append(f"{s}:{m['ans']}/{m['full']}{' SCROLLX' if m['sw'] else ''}")
            print(' ', L.ljust(6), '  '.join(row))
        print('  errors', errs[:3]); pg.close()
    b.close()
