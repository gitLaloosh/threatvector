"""Round 7: Redo. python3 -I test_redo.py saved_runs_mockup.html"""
import os, sys
from playwright.sync_api import sync_playwright
fails = []
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1440, 'height': 900}, bypass_csp=True)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('http*://**', lambda r: r.abort()); pg.goto('file://' + os.path.abspath(sys.argv[1]))
    pg.wait_for_function('window.__MKREADY || window.__MKERR', timeout=120000)
    pg.evaluate("(async () => { window.MD_LAYOUT = 'tabs'; await MDscene('during'); })()"); pg.wait_for_timeout(800)
    st = lambda: pg.evaluate("() => { const H = hmState(); const r = H.run; const sv = hmRunsRead().find(x => x.id === r.id); return {n: r.log.length, saved: sv.log.length, hist: H.pl.hist.length, redo: !document.querySelector('[data-rv-redo]').disabled, undo: !document.querySelector('[data-hm=\"undo\"]').disabled}; }")
    click = lambda sel: (pg.click(sel), pg.wait_for_timeout(300))
    a = st()
    if a['redo']: fails.append('redo on before any undo')
    click('[data-hm="undo"]'); click('[data-hm="undo"]'); b2 = st()
    if b2['n'] != a['n'] - 2 or not b2['redo']: fails.append(f'two undos: {b2}')
    click('[data-rv-redo]'); c = st()
    if c['n'] != a['n'] - 1 or not c['redo'] or c['saved'] != c['n']: fails.append(f'one redo: {c}')
    click('[data-rv-redo]'); d = st()
    if d['n'] != a['n'] or d['redo'] or d['hist'] != a['hist'] or d['saved'] != d['n']: fails.append(f'two redos: {d} vs {a}')
    click('[data-hm="undo"]'); e = st()
    if not e['redo']: fails.append('redo off after an undo')
    pg.evaluate("() => { const st = hmState().step; const k = Object.keys(WH_MASS_SAYS)[0]; hmSay(k); hmPaint(); }"); pg.wait_for_timeout(300); f = st()
    if f['redo']: fails.append(f'redo still on after a new answer: {f}')
    print(a, b2, c, d, e, f)
    if errs: fails.append(f'page errors {errs[:2]}')
    b.close()
print('FAILS', fails or 0)
