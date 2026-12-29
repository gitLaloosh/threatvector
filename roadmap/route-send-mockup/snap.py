"""python3 -I snap.py <mockup.html> <shots dir>: clicks through the mockup at 1440 and 390 px (Playwright, no network)."""
import sys, os
from playwright.sync_api import sync_playwright
F, D = os.path.abspath(sys.argv[1]), sys.argv[2]; os.makedirs(D, exist_ok=True); bad = []; n = 0
def ok(c, t):
    global n; n += 1
    if not c: bad.append(t); print('FAIL', t)
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1440, 390):
        ph = w < 600; ctx = b.new_context(viewport={'width': w, 'height': 844 if ph else 900}, has_touch=ph, is_mobile=ph); pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto('file://' + F); E = pg.evaluate
        pg.wait_for_function('window.__MKREADY || window.__MKERR', timeout=60000); ok(not E('window.__MKERR || ""'), f'{w} start {E("window.__MKERR || String()")}')
        shot = lambda t: pg.screenshot(path=f'{D}/{w}_{t}.png'); sc = lambda k: (E(f'() => MKscene.{k}()'), pg.wait_for_timeout(500))
        shot('rows')
        if not ph:
            q = E("() => { const M = whS.M, r = whCv().getBoundingClientRect(), p = M.P.get(MKJ.B); return [r.left + (p.x + WH_NW/2 - M.cam.x) * M.cam.s, r.top + (p.y + WH_NH/2 - M.cam.y) * M.cam.s]; }")
            pg.mouse.click(*q); pg.wait_for_timeout(200); ok(E('[whS.open, whS.sel === MKJ.B]') == ['rt', True], f'{w} a click keeps Routes');
        sc('row'); t = E("document.getElementById('mkMenu').innerText"); print(w, 'ROW', t.replace('\n', ' | ')); shot('row'); ok('out at Tama' in t, f'{w} exit named')
        pg.click('#mkMenu [data-it-rp-to="open"]'); pg.wait_for_timeout(150); shot('row_to'); print(w, 'TO', E("document.getElementById('mkMenu').innerText").replace('\n', ' | ')); pg.click('#mkMenu [data-it-rp-to="all"]')
        ok(E("document.querySelector('#mkMenu [data-mk-go=tv]').disabled"), f'{w} all online: no waypoint route'); pg.click('#mkMenu [data-mk-go="eve"]'); pg.wait_for_timeout(200); shot('sent'); print(w, 'SENT', E("[MKS.sent.slice(-1)[0], document.querySelector('.wh-box .mk-note').innerText]"))
        E('() => { itRp.to = 0; }'); L0 = E('whS.st.links.length'); sc('sys'); ok(E('whS.st.links.length') == L0, f'{w} no false connection'); ok(not E("document.querySelector('.wh-smenu [data-mk-go=eve]').disabled"), f'{w} the way in can be sent'); print(w, 'SYS', E("document.querySelector('.wh-smenu .mk-sec').innerText").replace('\n', ' | ')); shot('sys'); sc('kspace'); print(w, 'KSPACE', E("document.getElementById('mkMenu').innerText").replace('\n', ' | ')); shot('kspace'); ok('your way into the chain' in E("document.getElementById('mkMenu').innerText"), f'{w} row and menu agree')
        sc('intel'); print(w, 'INTEL', E("itRp.menu.innerText").replace('\n', ' | ')); shot('intel'); pg.click('.it-rp-menu [data-mk-go="tv"]'); pg.wait_for_timeout(300); shot('intel_sent'); print(w, 'SENT', E("[MKS.sent.slice(-1)[0], [...itm.pinned].map(whName)]"))
        seen = []
        for k in range(4 if ph else 30):
            sc('jump'); s = E("() => { const p = mkPlan(30000142); return [whName(whS.last), itm.pinned.has(30000142), p.here ? 0 : p.hops.length, itMapRoute(itGraphGet().at.get(30000142)).length]; }"); seen.append(s)
            if k in (1, 3, 4): shot(f'jump{k}')
            if s[2] == 0: break
        print(w, 'JUMPS', seen); L = [s[2] for s in seen]; ok(all(a - 1 == b for a, b in zip(L, L[1:])), f'{w} one jump shorter each time'); ok(all(s[1] for s in seen if s[2]), f'{w} the route stays drawn')
        if not ph: ok(L[-1] == 0 and not seen[-1][1], f'{w} gone on arrival')
        E("async () => { mkNote(null); await MKscene.intel(); itRpMenuClose(false); const id = [...itGraphGet().ids].find(x => itSysName(x) === 'M-CNUD'); itMapPin(id); const g = itGraphGet(), i = g.at.get(id), h = itm.home, v = itm.view; const P = itm.P, dx = Math.abs(P[2*i]-P[2*h]), dy = Math.abs(P[2*i+1]-P[2*h+1]); v.k = Math.min(itm.kMax, 0.6 * Math.min(itm.W / Math.max(dx, 1e-6), itm.H / Math.max(dy, 1e-6))); v.tx = itm.W/2 - (P[2*i]+P[2*h])/2*v.k; v.ty = itm.H/2 - (P[2*i+1]+P[2*h+1])/2*v.k; itMapDraw(); }"); pg.wait_for_timeout(400); shot('dest')
        sc('both'); q = E("() => [mkPlan(30000142).runs.length, itm.pinned.has(30000142), itMapRoute(itGraphGet().at.get(30000142)).length]"); print(w, 'BOTH', q); ok(q[0] == 2 and q[1] and q[2] > 11, f'{w} both parts drawn'); shot('both')
        ok(E('document.documentElement.scrollWidth <= innerWidth'), f'{w} no sideways scroll'); ok(not errs, f'{w} page errors {errs[:3]}'); ctx.close()
    b.close()
print(n, 'checks,', len(bad), 'failed')
