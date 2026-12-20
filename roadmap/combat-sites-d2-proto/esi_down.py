"""Opening a site with ESI refused: the fit's failure must show once, not retry in a loop. python3 -I esi_down.py <mockup.html>
Added 2026-12-20: the second mockup retried myShipBuild on every paint after a failure (323 ESI requests in 4 s, the page froze in the
owner's preview). Now: one try per pick, the coded error shown, "Pick it again to retry" (3 requests in 4 s)."""
import sys, os
from playwright.sync_api import sync_playwright
SEED = """() => { const T = whTable(); let id = null; for(const [k, i] of T.at){ if(WH_CLS_KEY[T.cls[i]] === 'c3'){ id = k; break; } }
  localStorage.setItem('tvWhChain', JSON.stringify({v: 1, sys: {[id]: {cls: null, statics: '', t: Date.now(), u: Date.now()}}, links: []})); }"""
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_context(viewport={'width': 1040, 'height': 800}).new_page(); errs = []; n = [0]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    def esi(r): n[0] += 1; r.fulfill(status=503, body='')
    pg.route('https://esi.evetech.net/**', esi); pg.route('https://images.evetech.net/**', lambda r: r.abort())
    pg.goto('file://' + os.path.abspath(sys.argv[1])); pg.wait_for_timeout(800); pg.evaluate(SEED); pg.reload(); pg.wait_for_timeout(800)
    pg.evaluate("() => switchTab('wh')"); pg.wait_for_timeout(300); pg.click('[data-wh-pop="sites"]'); pg.wait_for_timeout(300)
    n0 = n[0]; pg.click('[data-wh-cs-site="Fortification Frontier Stronghold"]'); pg.wait_for_timeout(4000)
    print('ESI requests in 4 s after opening a site:', n[0] - n0); print('box:', repr(pg.inner_text('.wh-cs-you')[:160])); print('errors:', errs[:3])
    br.close()
    sys.exit(0 if n[0] - n0 <= 5 and not errs else 1)
