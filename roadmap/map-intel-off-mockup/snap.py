"""Clicks through map_intel_off_mockup.html at 1440 and 390 px in every state: no page errors, no sideways scroll, the live map drawn,
the greyed buttons (Intel's three filters and Near You; with no system, Jumps from you and Distance too) and their panels, no pin or
"YOU" with no system, the tracked characters in the legend.

Usage: python3 -I snap.py map_intel_off_mockup.html <out dir>
"""
import sys, os, pathlib, itertools
from playwright.sync_api import sync_playwright
src, outd = sys.argv[1], sys.argv[2]; os.makedirs(outd, exist_ok=True)
url = pathlib.Path(src).resolve().as_uri()
fails = []
def ok(c, msg):
    print(('ok   ' if c else 'FAIL ') + msg)
    if not c: fails.append(msg)
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H, tag in [(1440, 900, 'd'), (390, 844, 'p')]:
        pg = b.new_page(viewport={'width': W, 'height': H}, bypass_csp=True)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
        pg.goto(url); pg.wait_for_function('window.mockOff', timeout=30000); pg.wait_for_timeout(1500)
        for loc, trk, ex, br, ready in itertools.product(['eve', 'none'], ['on', 'off'], ['shown', 'closed'], ['chrome', 'none'], ['no', 'yes']):
            st = dict(loc=loc, trk=trk, ex=ex, br=br, ready=ready)
            pg.evaluate("(s) => { Object.assign(mockOff.S, s); mockOff.apply(); }", st); pg.wait_for_timeout(150)
            r = pg.evaluate('''() => { const P = document.querySelector('#intelPanel');
              const dim = [...P.querySelectorAll('.itoff-dim')].map(b => b.dataset.imF || 'ny').sort();
              const leg = P.querySelector('.it-map-leg').textContent;
              return {sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, map: !!P.querySelector('.it-map-box canvas:not([hidden])') && itm.home >= 0,
                dim, leg, you: !itMapNoYou(), me: !P.querySelector('[data-im-z="me"]').hidden, ex: !!P.querySelector('.itx'), mk: P.querySelectorAll('.itx-notes li').length, mkOnMap: !!P.querySelector('.it-map-box .itx-mk, .itoff-top .itx-mk'), foot: (P.querySelector('.itx-foot') || {}).textContent || ''}; }''')
            name = f"{tag}_{loc}_{trk}_{ex}_{br}_{ready}"
            want = sorted(['kills', 'ny', 'paths', 'reports'] + (['jumps', 'near'] if loc == 'none' else []))
            ok(r['map'], f'{name}: the live map drawn')
            ok(r['dim'] == want, f'{name}: greyed {r["dim"]}')
            ok(r['you'] == (loc == 'eve') and r['me'] == (loc == 'eve') and (('you' in r['leg'].split()) == (loc == 'eve')), f'{name}: pin, Center on me and the legend\'s "you" only with a system')
            ok(('your tracked characters' in r['leg']) == (trk == 'on'), f'{name}: tracked characters in the legend')
            ok(r['ex'] == (ex == 'shown') and r['mk'] == (4 if ex == 'shown' else 0) and not r['mkOnMap'] and (ex != 'shown' or 'on the map' in r['foot']), f'{name}: the example: 4 numbered notes, none on the live map, the map line in its foot')
            ok(r['sw'] <= r['cw'], f'{name}: no sideways scroll')
            g = pg.evaluate("(() => { const gr = document.querySelector('#intelPanel .it-gear'); return {amber: gr.classList.contains('itoff-due'), title: gr.title}; })()")
            ok(not pg.evaluate("!!document.querySelector('#intelPanel .it-setup')"), f'{name}: no setup steps on the card')
            line = pg.evaluate("!!document.querySelector('#intelPanel .it-card > .it-why')")
            ok(line == (br == 'chrome' and ready == 'no'), f'{name}: the setup line under the intro only while the gear is amber')
            ok(g['amber'] == (br == 'chrome' and ready == 'no'), f'{name}: the gear amber only while Intel can be set up and is not ({g["title"]})')
        pg.evaluate("(s) => { Object.assign(mockOff.S, s); mockOff.apply(); }", dict(loc='eve', trk='on', ex='shown', br='chrome', ready='no'))
        if W < 600: pg.evaluate("document.querySelector('#intelPanel .it-map-fcur').click()"); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelector('#intelPanel [data-im-f=reports]').click()"); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelector('.itoff-need [data-itoff-go]').click()"); pg.wait_for_timeout(300)
        r = pg.evaluate("(() => { const p = document.querySelector('#intelPanel .it-pop'); return p ? {num: p.querySelector('.it-box .k').textContent, why: !!p.querySelector('.it-why'), log: /Log Chat to File/.test(p.textContent)} : null; })()")
        ok(r and r['num'].startswith('1 ·') and r['why'] and r['log'], f'{tag}: Set up Intel opens the settings, numbered, with its line and Log Chat to File ({r})')
        pg.screenshot(path=f'{outd}/{tag}_setup_pop.png')
        pg.evaluate("(s) => { Object.assign(mockOff.S, s); mockOff.apply(); }", dict(loc='eve', trk='on', ex='shown', br='chrome', ready='yes', perm='prompt'))
        r = pg.evaluate("(() => { const P = document.querySelector('#intelPanel'); return {amber: P.querySelector('.it-gear').classList.contains('itoff-due'), line: (P.querySelector('.it-card > .it-why') || {}).textContent || ''}; })()")
        ok(r['amber'] and 'Allow reading' in r['line'], f'{tag}: set up, folder needs its OK: gear amber, line says Allow reading')
        pg.evaluate("document.querySelector('#intelPanel .it-card > .it-why [data-it-act=gear]').click()"); pg.wait_for_timeout(200)
        ok(pg.evaluate("!!document.querySelector('#intelPanel .it-pop')"), f'{tag}: the line\'s link opens the settings')
        pg.evaluate("(s) => { Object.assign(mockOff.S, s); mockOff.apply(); }", dict(perm='ok', ready='no'))
        for k in ['reports', 'jumps']:
            pg.evaluate("(s) => { Object.assign(mockOff.S, s); mockOff.apply(); }", dict(loc='none', trk='on', ex='shown', br='chrome'))
            if W < 600: pg.evaluate("document.querySelector('#intelPanel .it-map-fcur').click()"); pg.wait_for_timeout(200)
            pg.evaluate(f"document.querySelector('#intelPanel [data-im-f={k}]').click()"); pg.wait_for_timeout(200)
            t = pg.evaluate("(() => { const e = document.querySelector('.itoff-need'); return e && !e.hidden ? e.textContent : ''; })()")
            ok(('Set up Intel' in t) if k == 'reports' else ('EVE settings' in t), f'{tag}: {k} press opens its panel')
            pg.screenshot(path=f'{outd}/{tag}_press_{k}.png')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
            ok(pg.evaluate("document.querySelector('.itoff-need').hidden"), f'{tag}: Escape closes it')
        ok(not errs, f'{tag}: no page errors {errs[:2]}')
        pg.close()
    b.close()
print(len(fails), 'failed')
