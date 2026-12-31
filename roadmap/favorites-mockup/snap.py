"""python3 -I snap.py <mockup> <shots dir>: clicks through the mockup at 1440 and 390 px (Playwright, no network)."""
import os, sys
from playwright.sync_api import sync_playwright
page, out = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); bad = n = 0
def ok(name, v, info=''):
    global bad, n; n += 1
    if not v: bad += 1; print('FAIL', name, info)
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1440, 1000), (390, 844)):
        ph = w < 600; c = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h}, has_touch=ph, is_mobile=ph); c.route('http*://**/*', lambda r: r.abort())
        pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(8000); pg.goto('file://' + page)
        pg.wait_for_function('window.__MKREADY || window.__MKERR', timeout=60000); ok('starts', not pg.evaluate('window.__MKERR || ""'), pg.evaluate('window.__MKERR || ""'))
        def scene(k): pg.evaluate('(k) => MKscene[k]()', k); pg.wait_for_timeout(350); pg.screenshot(path=f'{out}/{k}{w}.png')
        J = pg.evaluate('MKJ'); front = lambda: pg.evaluate('whTabNow()')
        inbox = "() => { const r = document.querySelector('.fv-pop').getBoundingClientRect(), b = document.querySelector('.fv-pop').parentNode.getBoundingClientRect(); return r.left >= b.left && r.right <= b.right && r.bottom <= b.bottom; }"
        wide = lambda: ok(f'{w} no sideways scroll', pg.evaluate('document.documentElement.scrollWidth <= innerWidth'))
        scene('it'); ok('6 rows, 2 groups', pg.locator('.fv-r').count() == 6 and pg.locator('.fv-g').count() == 2); ok('inside the map', pg.evaluate(inbox)); wide()
        ok('one dimmed', pg.locator('.fv-r.off').count() == 1); pg.locator('.fv-r.off .fv-go').click(force=True); ok('dimmed does nothing', pg.locator('.fv-pop').count() == 1 and front() == 'intel')
        pg.click(f'[data-fv-go="{J["B"]}"]'); pg.wait_for_timeout(300); ok('J-space goes to Wormholes in focus', front() == 'wh' and pg.evaluate('whFocus()') == J['B'] and pg.evaluate('whInView(whFocus())')); ok('no panel opened', pg.locator('.wh-pnl:not([hidden])').count() == 0)
        scene('wh'); ok('inside the map', pg.evaluate(inbox)); wide(); pg.click('[data-fv-go="30002813"]'); pg.wait_for_timeout(400)
        ok('k-space goes to Intel, centered', front() == 'intel' and pg.evaluate("() => { const i = itGraphGet().at.get(30002813); return Math.abs(itm.Q[2 * i + 1] - itm.H / 2) < 2 && itRp.sel === i; }")); pg.screenshot(path=f'{out}/tama{w}.png')
        scene('wh'); pg.click(f'[data-fv-st="{J["A"]}"]'); ok('unstarred stays', pg.locator('.fv-r.gone').count() == 1); pg.click(f'[data-fv-st="{J["A"]}"]'); ok('put back', pg.locator('.fv-r.gone').count() == 0)
        pg.click(f'[data-fv-ed="{J["B"]}"]'); pg.screenshot(path=f'{out}/note{w}.png'); ok('note box in view', pg.evaluate("() => { const i = document.querySelector('.fv-f input').getBoundingClientRect(), l = document.querySelector('.fv-list').getBoundingClientRect(); return i.top >= l.top && i.bottom <= l.bottom; }")); pg.fill('.fv-f input', 'x' * 60); pg.keyboard.press('Enter'); ok('note saved, 40 letters', pg.evaluate('(id) => FV.list.find(f => f.id === id).n.length', J['B']) == 40); wide()
        pg.keyboard.press('Escape') if pg.evaluate("document.activeElement.closest && !!document.activeElement.closest('.fv-pop')") else pg.click('.wh-rail .fv-b'); ok('shut', pg.locator('.fv-pop').count() == 0)
        scene('many'); ok('40 scroll inside', pg.evaluate("() => { const l = document.querySelector('.fv-list'); return l.scrollHeight > l.clientHeight && document.querySelectorAll('.fv-r').length === 40; }")); ok('inside the map', pg.evaluate(inbox)); wide()
        scene('none'); ok('empty line', 'No favorites yet' in pg.inner_text('.fv-pop'))
        scene('sys'); pg.click('.wh-smenu [data-wh-m="fav"]'); ok('added from Wormholes', pg.evaluate('(id) => fvHas(id)', J['C']))
        pg.evaluate('(id) => { fvOpen("wh"); }', 0); pg.evaluate('(id) => { whRemoveSys(id); whPaint(true); }', J['C']); pg.wait_for_timeout(200); ok('off the map: dimmed at once', pg.locator('.fv-r.off').count() == 1, pg.inner_text('.fv-pop'))
        scene('srch'); ok('menu from a suggestion', pg.locator('.it-rp-menu [data-fv]').count() == 1); pg.keyboard.press('Escape'); pg.wait_for_timeout(250); ok('Esc: back to the list', pg.evaluate("!document.querySelector('.it-rp-search ul').hidden"))
        v = pg.evaluate('JSON.stringify(itm.view)'); li = pg.locator('.it-rp-search li').first; name = li.locator('.it-sn').inner_text()
        if ph:
            bb = li.bounding_box(); cdp = c.new_cdp_session(pg); pt = [{'x': bb['x'] + 60, 'y': bb['y'] + 20}]; cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': pt}); pg.wait_for_timeout(750); cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); pg.wait_for_timeout(300)
        else: li.click(button='right'); pg.wait_for_timeout(250)
        ok('real right-click / hold: its menu, the map still', pg.locator('.it-rp-menu').count() == 1 and pg.inner_text('.it-rp-menu .it-rp-mh b') == name and pg.evaluate('JSON.stringify(itm.view)') == v); pg.screenshot(path=f'{out}/real{w}.png')
        if pg.locator('.it-rp-menu').count(): pg.click('.it-rp-menu [data-fv]'); ok('added from the search list', pg.evaluate('(n) => FV.list.some(f => fvNm(f.id) === n)', name))
        menu = "document.querySelector('#mkMenu, .it-rp-menu')"; vis = f"() => {{ const m = {menu}, r = m.getBoundingClientRect(), e = document.elementFromPoint(r.left + 40, r.top + 14); return r.left >= 0 && r.right <= innerWidth && (m.contains(e) || r.top + 14 > innerHeight); }}"
        for tab, k in (('it', 'intel'), ('wh', 'wh')):
            scene(tab); g = pg.locator('[data-fv-go="30000142"]')
            if ph:
                bb = g.bounding_box(); cdp = c.new_cdp_session(pg); cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': bb['x'] + 40, 'y': bb['y'] + 20}]}); pg.wait_for_timeout(750); cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); pg.wait_for_timeout(300)
            else: g.click(button='right'); pg.wait_for_timeout(250)
            t = pg.evaluate(f"() => {menu} ? {menu}.innerText : ''"); ok(f'{tab}: a row has its menu, the list stays', 'Jita' in t and t.count('Send destination to EVE') == 2 and 'Remove from Favorites' in t and pg.locator('.fv-pop').count() == 1, t); ok(f'{tab}: menu on top, on screen', pg.evaluate(vis)); pg.screenshot(path=f'{out}/row_{tab}{w}.png'); wide()
            pg.click('#mkMenu [data-mk-go="tv"], .it-rp-menu [data-it-rp-go="tv"]'); pg.wait_for_timeout(500); note = pg.evaluate("() => [...document.querySelectorAll('.it-rp-note')].filter(e => e.offsetParent).map(e => e.innerText).join(' / ')")
            ok(f'{tab}: sent, the note says so', 'Destination set' in note, note); ok(f'{tab}: list and menu gone', pg.locator('.fv-pop, #mkMenu, .it-rp-menu').count() == 0); pg.screenshot(path=f'{out}/sent_{tab}{w}.png'); print(w, tab, '|', t.replace(chr(10), ' ; ')[:330], '|', note.replace(chr(10), ' ; ')[:200])
        pg.evaluate("() => { mkNote(null); itRpNote(null); }"); scene('wh'); pg.locator('.fv-r.off .fv-go').click(button='right', force=True); pg.wait_for_timeout(200); ok('off the map: menu, Send off', pg.locator('#mkMenu [data-mk-go][disabled]').count() == 2 and 'No way there' in pg.inner_text('#mkMenu')); pg.keyboard.press('Escape'); ok('Esc: the menu only', pg.locator('#mkMenu').count() == 0 and pg.locator('.fv-pop').count() == 1)
        scene('you'); ok('in a wormhole', pg.evaluate('whInJ()')); scene('wh'); pg.locator('[data-fv-go="30000142"]').click(button='right'); pg.wait_for_timeout(200); t = pg.inner_text('#mkMenu'); ok('from a wormhole: out through the exit', 'out at' in t, t); print(w, 'hole |', t.replace(chr(10), ' ; ')[:260]); pg.keyboard.press('Escape')
        ok('no page errors', not errs, errs[:2]); c.close()
    b.close()
print(f'{n} checks, {bad} failed')
