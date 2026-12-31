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
        pg.wait_for_function('window.__MKREADY || window.__MKERR', timeout=60000); ok(not E('window.__MKERR || ""'), f'{w} start ' + E('window.__MKERR || ""'))
        shot = lambda t: pg.screenshot(path=f'{D}/{w}_{t}.png'); sc = lambda k: (E(f'() => MKscene.{k}()'), pg.wait_for_timeout(500))
        q = E("() => { const L = esLive(), o = {}; for(const h of L){ const k = h.hub === ES_TH ? 'Thera' : 'Turnur'; o[k] = (o[k] || 0) + 1; o[h.size] = (o[h.size] || 0) + 1; } return [L.length, o, whS.M.P.size]; }"); print(w, q); ok(q[0] == 27 and q[2] == 29, f'{w} 27 holes, 29 systems drawn')
        ownN = "(esFront() ? sh.aside.st : whS.st)"
        for s in ('map', 'maps', 'about', 'off', 'route', 'both', 'exits', 'set'):
            sc(s); shot(s)
            if s == 'off': ok(not E(f'mkPlan(MKJ.K.amarr).hops.some(h => h.l && h.l.es)'), f'{w} off: no EVE-Scout hole'); L0 = E('mkPlan(MKJ.K.amarr).hops.length')
            if s == 'route': r = E('(() => { const p = mkPlan(MKJ.K.amarr); return [p.hops.length, esVia(p), p.runs.length]; })()'); print(w, 'gates', L0, 'by scout', r); ok(r[0] < L0 and len(r[1]) == 2 and r[2] == 2, f'{w} shorter through Thera'); print(E("document.getElementById('mkMenu').innerText").replace('\n', ' | '))
        E("() => { if(it.pop) document.querySelector('[data-it-act=\"gear\"]').click(); }")
        E("() => { ES.size = 'large'; esChange(); }"); ok(not E("mkPlan(MKJ.K.amarr).hops.some(h => h.l && h.l.es && h.l.es.size === 'medium')"), f'{w} battleship: no medium hole'); ok('too small' in E('esUseTxt()'), f'{w} says why'); E("() => { ES.size = 'medium'; esChange(); }")
        ok(not E("esUse().some(h => esLeft(h) < 1)"), f'{w} none under an hour')
        E('() => MKscene.map()'); pg.wait_for_timeout(400); E('() => mkMove(MKJ.START)'); pg.wait_for_timeout(200); seen = []; l0 = E(ownN + '.links.length')
        for k in range(6):
            E('() => MKscene.jump()'); pg.wait_for_timeout(300); seen.append(E('[whName(whS.last), sh.front, whTabNow(), mkPlan(MKJ.K.amarr).hops.length]'))
            if k == 3: shot('in_thera')
        print(w, seen, E(ownN + '.links.length') - l0); ok(any(s[0] == 'Thera' and s[1] == 'es' for s in seen), f'{w} you are followed on their map'); ok(E(ownN + '.links.length') > l0, f'{w} jumps on your own map'); ok(E('esFront() ? whS.st.links.length : 27') == 27, f'{w} their map unchanged')
        E("() => { const h = ES.holes[7]; esAdd(h.far); }"); ok(E(f"{ownN}.links.some(l => l.b === ES.holes[7].far || l.a === ES.holes[7].far)"), f'{w} Add to your map')
        E("async () => { await MKscene.map(); const n = ES.holes[2].far, M = whS.M, p = M.P.get(n); whMenuOpen(n, (p.x + WH_NW - M.cam.x) * M.cam.s + 8, (p.y - M.cam.y) * M.cam.s); }"); pg.wait_for_timeout(300); shot('menu')
        for t in ('late', 'format'): sc('fault'); shot('trouble_' + t)
        ok(E('document.documentElement.scrollWidth <= innerWidth'), f'{w} no sideways scroll'); ok(not errs, f'{w} page errors {errs[:3]}'); ctx.close()
    b.close()
print(n, 'checks,', len(bad), 'failed')
