"""The mockup loads under its own Content-Security-Policy (no bypass): no page errors, no CSP refusals, the Wormholes tab named.
Added 2026-12-20 after the first mockup (eval in fc.js) stopped the page's script in the owner's browser: snap.py's bypass_csp hid it.
    REPO=<repo> PYFA_SRC=<pyfa> python3 -I csp_load.py <mockup.html>"""
import sys, os
REPO = os.environ.get('REPO', '../threatvector')
sys.path.insert(0, os.path.join(REPO, 'tools', 'page_checks'))
from esi_from_sde import route_all
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(); pg = br.new_context(viewport={'width': 1040, 'height': 800}).new_page(); errs, csp = [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: csp.append(m.text) if 'Content Security Policy' in m.text or 'unsafe-eval' in m.text else None)
    route_all(pg); pg.goto('file://' + os.path.abspath(sys.argv[1])); pg.wait_for_timeout(3000)
    lab = pg.evaluate("() => document.getElementById('tabBtnWh').textContent.trim()")
    print('Wormholes tab label:', repr(lab)); print('page errors:', errs); print('CSP:', csp[:5])
    br.close()
    sys.exit(0 if lab and not errs and not csp else 1)
