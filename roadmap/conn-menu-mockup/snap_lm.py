"""Clicks through conn_menu_mockup.html at 1440 and 390 px (Playwright, no network) and saves screenshots.

Usage: python3 -I snap_lm.py conn_menu_mockup.html <shots dir>
"""
import sys, os, pathlib
from playwright.sync_api import sync_playwright
page_path, shots = sys.argv[1], sys.argv[2]
os.makedirs(shots, exist_ok=True)
url = pathlib.Path(page_path).resolve().as_uri()
fails, checks = [], 0
def ok(c, what):
    global checks
    checks += 1
    if not c: fails.append(what)

# screen point of a connection's curve at t (canvas coords) and the canvas's page offset
MID = """([a, b, t]) => { const M = whS.M, ctr = (n) => { const p = M.P.get(n); return {x: p.x + WH_NW / 2, y: p.y + WH_NH / 2}; };
  const q = whCurve(ctr(a), ctr(b))(t), r = whS.el.querySelector('.wh-box canvas').getBoundingClientRect();
  return {x: r.left + (q.x - M.cam.x) * M.cam.s, y: r.top + (q.y - M.cam.y) * M.cam.s}; }"""
LN = "([a, b]) => { const l = whLinkOf(a, b); return l ? {life: l.life || '', mass: l.mass || '', size: l.size || '', dr: !!l.dr} : null; }"

with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h, touch in ((1440, 900, False), (390, 844, True)):
        ctx = br.new_context(viewport={'width': w, 'height': h}, bypass_csp=True, has_touch=touch, is_mobile=touch)
        ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_function('window.mkSys && window.mkSys.length === 6', timeout=30000); pg.wait_for_timeout(600)
        S = pg.evaluate('window.mkSys')
        # fit the chain into view so every line is on screen
        pg.evaluate("() => { const b = whS.el.querySelector('[data-wh-z=\"fit\"]'); if(b) b.click(); }"); pg.wait_for_timeout(300)
        pg.screenshot(path=f'{shots}/{w}_1_lines.png')
        ok(pg.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'{w}: no sideways scroll')
        # every line is found at its middle, boxes win over lines
        for i, j in ((0, 1), (1, 2), (1, 3), (3, 4), (2, 5)):
            q = pg.evaluate(MID, [S[i], S[j], 0.5])
            r = pg.evaluate("([x, y]) => { const c = whS.el.querySelector('.wh-box canvas').getBoundingClientRect(); const l = whLinkAt({x: x - c.left, y: y - c.top + 6}, 8); return l ? whLinkKey(l.a, l.b) : null; }", [q['x'], q['y']])
            ok(r == pg.evaluate('([a, b]) => whLinkKey(a, b)', [S[i], S[j]]), f'{w}: line {i}-{j} found 6 px off its middle ({r})')
        far = pg.evaluate("() => { const c = whS.el.querySelector('.wh-box canvas'); return whLinkAt({x: 2, y: c.clientHeight - 2}, 8); }")
        ok(far is None, f'{w}: nothing found far from every line')
        q = pg.evaluate(MID, [S[1], S[2], 0.5])
        if touch:
            # press and hold on the line: the line's menu
            pg.evaluate("([x, y]) => { const c = whS.el.querySelector('.wh-box canvas'); const o = {pointerId: 7, pointerType: 'touch', clientX: x, clientY: y, button: 0, isPrimary: true, bubbles: true}; c.dispatchEvent(new PointerEvent('pointerdown', o)); }", [q['x'], q['y']])
            pg.wait_for_timeout(750)
            pg.evaluate("([x, y]) => { const c = whS.el.querySelector('.wh-box canvas'); c.dispatchEvent(new PointerEvent('pointerup', {pointerId: 7, pointerType: 'touch', clientX: x, clientY: y, bubbles: true})); }", [q['x'], q['y']])
        else:
            pg.mouse.click(q['x'], q['y'], button='right')
        pg.wait_for_timeout(250)
        ok(pg.evaluate("!whS.el.querySelector('.wh-smenu').hidden && whS.el.querySelector('.wh-smenu').classList.contains('wh-lnm')"), f'{w}: the line menu opens')
        ok(pg.evaluate('([a, b]) => whS.lnMenu === whLinkKey(a, b)', [S[1], S[2]]), f'{w}: the line is marked as being edited (highlight)')
        ok(pg.evaluate("whS.el.querySelectorAll('.wh-smenu .dmg-seg').length") == 4, f'{w}: four rows: life (two), mass, size')
        ok('set 8 h ago as <16h' in pg.evaluate("whS.el.querySelector('.wh-smenu .wh-lnk').textContent"), f'{w}: the life label says when and as what it was set')
        ok(pg.evaluate("[...whS.el.querySelectorAll('.wh-smenu [aria-pressed=\"true\"]')].map(b => b.dataset.whLn).join(',')") == 'life:lt12h,mass:reduced,size:large', f'{w}: the pressed buttons match the line (< 16 h set 8 h ago shows < 12 h)')
        ok('ABC-123' in pg.evaluate("whS.el.querySelector('.wh-smenu .wh-mh').textContent"), f'{w}: the heading names both ends and their IDs')
        r = pg.evaluate("(() => { const m = whS.el.querySelector('.wh-smenu').getBoundingClientRect(); return [m.left, m.right, m.top, m.bottom, innerWidth, innerHeight]; })()")
        ok(r[0] >= 0 and r[1] <= r[4] and r[2] >= 0 and r[3] <= r[5] + 1, f'{w}: the menu fits on screen {r}')
        if touch:
            hs = pg.evaluate("[...whS.el.querySelectorAll('.wh-smenu .dmg-seg button, .wh-smenu button.wh-mi, .wh-smenu .wh-mh button')].map(b => Math.round(b.getBoundingClientRect().height))")
            ok(min(hs) >= 44, f'{w}: every target 44 px or more {hs}')
        pg.screenshot(path=f'{shots}/{w}_2_menu.png')
        # set EOL, critical, XL; each shows at once and is kept
        for sel in ('life:eol', 'mass:critical', 'size:xl'):
            pg.click(f'.wh-smenu [data-wh-ln="{sel}"]'); pg.wait_for_timeout(120)
        ok(pg.evaluate(LN, [S[1], S[2]]) == {'life': 'eol', 'mass': 'critical', 'size': 'xl', 'dr': False}, f'{w}: life, mass, size set')
        ok(pg.evaluate("([a, b]) => { const l = whLinkOf(a, b); return Math.abs(Date.now() - l.lt) < 60e3; }", [S[1], S[2]]), f'{w}: setting life remembers when')
        ok(pg.evaluate("([a, b]) => { const l = whRead().links.find(x => whLinkKey(x.a, x.b) === whLinkKey(a, b)); return !!l && l.life === 'eol' && l.lt > 0; }", [S[1], S[2]]), f'{w}: read back, the life keeps when it was set')
        ok(pg.evaluate("whLifeNow('lt16h', Date.now() - 8 * 3600e3) === 'lt12h' && whLifeNow('lt1d', Date.now() - 19.75 * 3600e3) === 'lt4h5' && whLifeNow('lt1d', Date.now() - 21 * 3600e3) === 'eol' && whLifeNow('eol', Date.now() - 5 * 3600e3) === 'lt1h' && whLifeNow('lt1d', 0) === 'lt1d'"), f'{w}: the count-down steps')
        ok(pg.evaluate("[...whS.el.querySelectorAll('.wh-smenu [aria-pressed=\"true\"]')].map(b => b.dataset.whLn).join(',')") == 'life:eol,mass:critical,size:xl', f'{w}: the menu shows the new choices')
        ok(pg.evaluate("(() => { const v = localStorage.getItem('tvWhChain') || ''; return v.includes('\"eol\"') && v.includes('\"critical\"'); })()"), f'{w}: saved')
        pg.click('.wh-smenu [data-wh-ln="size:xl"]'); pg.wait_for_timeout(120)
        ok(pg.evaluate(LN, [S[1], S[2]])['size'] == '', f'{w}: pressing the chosen size again clears it')
        pg.click('.wh-smenu [data-wh-ln="life:"]'); pg.wait_for_timeout(120)
        ok(pg.evaluate(LN, [S[1], S[2]])['life'] == '', f'{w}: Not set clears life')
        pg.click('.wh-smenu [data-wh-ln="dr"]'); pg.wait_for_timeout(120)
        ok(pg.evaluate(LN, [S[1], S[2]])['dr'] is True, f'{w}: Drifter on')
        pg.screenshot(path=f'{shots}/{w}_3_changed.png')
        # Remove asks first; Cancel keeps it
        pg.click('.wh-smenu [data-wh-ln="rm"]'); pg.wait_for_timeout(150)
        ok(pg.evaluate("!!whS.el.querySelector('.wh-smenu .wh-ask')"), f'{w}: Remove asks first')
        pg.screenshot(path=f'{shots}/{w}_4_remove_ask.png')
        pg.click('.wh-smenu [data-wh-ask="ln-no"]'); pg.wait_for_timeout(150)
        ok(pg.evaluate(LN, [S[1], S[2]]) is not None and pg.evaluate("whS.el.querySelector('.wh-smenu').hidden") and pg.evaluate('whS.lnMenu') is None, f'{w}: Cancel keeps the connection, closes the menu, drops the highlight')
        pg.evaluate("([a, b]) => whLnMenuOpen(whLinkOf(a, b), 40, 40)", [S[1], S[2]]); pg.wait_for_timeout(100)
        ok(pg.evaluate("(() => { const m = whS.el.querySelector('.wh-smenu .wh-mh').getBoundingClientRect(), b = whS.el.querySelector('.wh-smenu [data-wh-ln=\"mass-panel\"]').getBoundingClientRect(), x = whS.el.querySelector('.wh-smenu [data-wh-ln=\"close\"]').getBoundingClientRect(); return b.top < m.bottom && x.top < m.bottom && x.left > b.left && x.right <= m.right + 8; })()"), f'{w}: the Mass icon and the × sit top right in the heading')
        pg.click('.wh-smenu [data-wh-ln="close"]'); pg.wait_for_timeout(120)
        ok(pg.evaluate("whS.el.querySelector('.wh-smenu').hidden") and pg.evaluate('whS.lnMenu') is None, f'{w}: × closes the menu and drops the highlight')
        # Mass… opens the Mass panel on this hole
        if touch:
            pg.evaluate("([a, b]) => { const l = whLinkOf(a, b); whLnMenuOpen(l, 40, 40); }", [S[1], S[3]])
        else:
            q2 = pg.evaluate(MID, [S[1], S[3], 0.5]); pg.mouse.click(q2['x'], q2['y'], button='right')
        pg.wait_for_timeout(200)
        pg.click('.wh-smenu [data-wh-ln="mass-panel"]'); pg.wait_for_timeout(300)
        ok(pg.evaluate("!whS.el.querySelector('.wh-pop[data-pop=\"mass\"]').hidden"), f'{w}: Mass… opens the Mass panel')
        ok(pg.evaluate("([a, b]) => { const H = hmState(); return !!H.link && whLinkKey(H.link.a, H.link.b) === whLinkKey(a, b); }", [S[1], S[3]]), f'{w}: on this hole')
        pg.screenshot(path=f'{shots}/{w}_5_mass.png')
        pg.evaluate("whPop('mass')"); pg.wait_for_timeout(100)
        # Remove for real
        pg.evaluate("([a, b]) => whLnMenuOpen(whLinkOf(a, b), 40, 40)", [S[3], S[4]]); pg.wait_for_timeout(100)
        pg.click('.wh-smenu [data-wh-ln="rm"]'); pg.wait_for_timeout(100); pg.click('.wh-smenu [data-wh-ask="ln-yes"]'); pg.wait_for_timeout(150)
        ok(pg.evaluate(LN, [S[3], S[4]]) is None, f'{w}: Remove deletes the connection')
        ok(pg.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'{w}: no sideways scroll after')
        ok(not errs, f'{w}: page errors {errs}')
        ctx.close()
    br.close()
print(f'{checks} checks, {len(fails)} failed')
for f in fails: print(' -', f)
sys.exit(1 if fails else 0)
