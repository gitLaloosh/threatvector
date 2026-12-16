"""Clicks through bookmark_chips_mockup.html at 1440 and 390 px, screenshots, checks. Usage: python3 -I snap.py <mockup.html> <shots dir>"""
import sys, os, json
from playwright.sync_api import sync_playwright
src, out = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True)
fails = []; n = 0
def ok(c, what):
    global n; n += 1
    if not c: fails.append(what)
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in [(1440, 900), (390, 844)]:
        for scene in ['Pasted', 'Map only', 'GIM on the map', 'Ctrl+V', 'Three statics']:
            ctx = b.new_context(viewport={'width': w, 'height': h}, bypass_csp=True); pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
            pg.goto('file://' + src); pg.wait_for_function('window.bmReady === true', timeout=20000); pg.wait_for_timeout(400)
            if scene == 'Ctrl+V': pg.evaluate("() => { BM_SCENES['Map only'](); BMK.by.clear(); whSgPaste(BM_PASTE, true); }")
            else: pg.evaluate(f'BM_SCENES[{json.dumps(scene)}]()')
            pg.wait_for_timeout(500)
            st = pg.evaluate('''() => { const v = BMK.view(bmSys.c2); return {stc: v ? v.stc.size : -1, extra: v ? v.extra.map(r => r.sig) : null,
              pn: (document.querySelector('#whPnSum') || {}).innerText || '', sw: document.documentElement.scrollWidth}; }''')
            tag = f'{w} {scene}'
            ok(not errs, f'{tag}: page errors {errs[:2]}'); ok(st['sw'] <= w, f'{tag}: sideways scroll {st["sw"]}')
            if scene == 'Three statics':
                s3 = pg.evaluate('() => { const v = BMK.view(bmSys.c2x); return {stc: v.stc.size, extra: v.extra.map(r => r.sig)}; }')
                ok(s3['stc'] == 3 and s3['extra'] == ['OPI', 'PEW', 'RAX'], f'{tag}: 3 statics + 3 others {s3}')
                for look in ('hover', 'tab'):   # the hover card over the 3-static system, with each look
                    pg.evaluate(f"() => {{ BMK.look = '{look}'; whS.drawKey = ''; whPaint(true); }}"); pg.wait_for_timeout(150)
                    q = pg.evaluate('() => { const M = whS.M, p = M.P.get(bmSys.c2x), rc = whCv().getBoundingClientRect(); return {x: (p.x + 40 - M.cam.x) * M.cam.s + rc.left, y: (p.y + 14 - M.cam.y) * M.cam.s + rc.top}; }')
                    if w > 600:
                        pg.mouse.move(q['x'], q['y']); pg.wait_for_timeout(400)
                        txt = pg.evaluate("() => [...document.querySelectorAll('.sh-pil')].filter(e => e.offsetParent).map(e => e.innerText).join('|')")
                        ok('Static bookmarks' in txt and 'Other holes' in txt, f'{tag}: hover card lists bookmarks ({look}) {txt[:120]!r}')
                        pg.screenshot(path=os.path.join(out, f'{w}_three_{look}_hover.png')); pg.mouse.move(5, 5); pg.wait_for_timeout(200)
                for look in ('card', 'tab', 'chip'):
                    pg.evaluate(f"() => {{ BMK.look = '{look}'; whS.drawKey = ''; whPaint(true); }}"); pg.wait_for_timeout(200)
                    pg.screenshot(path=os.path.join(out, f'{w}_three_{look}.png'))
                ok(not errs, f'{tag}: errors {errs[:2]}'); ctx.close(); continue
            ok(st['stc'] == 2, f'{tag}: 2 statics bookmarked, got {st["stc"]}')
            if scene == 'GIM on the map': ok(st['extra'] == ['DUV', 'FAY', 'HOP'], f'{tag}: chip {st["extra"]}'); ok('→ J' in st['pn'], f'{tag}: panel shows where GIM goes')
            else: ok(st['extra'] == ['DUV', 'FAY', 'GIM', 'HOP'], f'{tag}: chip {st["extra"]}')
            if scene in ('Pasted', 'GIM on the map'): ok('BOOKMARKS' in st['pn'].upper() and 'static' in st['pn'], f'{tag}: panel block')
            pg.screenshot(path=os.path.join(out, f'{w}_{scene.split()[0]}.png'))
            if scene in ('Map only', 'GIM on the map'):
                pg.evaluate("() => { BMK.look = 'chip'; whS.drawKey = ''; whPaint(true); }"); pg.wait_for_timeout(200)
                pg.screenshot(path=os.path.join(out, f'{w}_{scene.split()[0]}_chip.png'))
                pg.evaluate("() => { BMK.look = 'card'; whS.drawKey = ''; whPaint(true); }"); pg.wait_for_timeout(200)
                ok(not errs, f'{tag}: errors after switching looks {errs[:2]}')
            if scene in ('Pasted', 'GIM on the map'):
                pg.evaluate("() => { const e = [...document.querySelectorAll('#whPnSum .wh-sub')].find(x => /Bookmarks/i.test(x.textContent)); if(e) e.scrollIntoView({block: 'center'}); }"); pg.wait_for_timeout(200)
                pg.screenshot(path=os.path.join(out, f'{w}_{scene.split()[0]}_panel.png'))
            ctx.close()
    b.close()
print(f'{n} checks, {len(fails)} failed'); [print(' -', f) for f in fails]
