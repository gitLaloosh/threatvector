"""Signatures without the paste box: screenshots of each scene x layout at 1440 and 390, basic checks (no page errors, no sideways scroll,
44 px on a phone), and behaviour tests of Ctrl+V / Ctrl+A / Ctrl+C / Ctrl+Z and the Paste icon with the real keyboard and clipboard.
python3 -I snap_sp.py sig_paste_mockup.html <outdir>   (serves the file on localhost so the clipboard can be granted)"""
import os, sys, json, threading, http.server, functools
from playwright.sync_api import sync_playwright
src, out = os.path.abspath(sys.argv[1]), sys.argv[2]
os.makedirs(out, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.dirname(src))
class Q(H.func):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=os.path.dirname(src)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
ORIGIN = f'http://127.0.0.1:{srv.server_address[1]}'
URL = ORIGIN + '/' + os.path.basename(src)
fails, n_ok = [], 0
def check(name, cond, info=''):
    global n_ok
    if cond: n_ok += 1
    else: fails.append(f'{name} {info}')
    print(('ok  ' if cond else 'FAIL'), name, info)
SCENES = ['list', 'empty', 'pasted', 'lazy', 'away', 'all', 'junk', 'fb', 'folded']
def page(b, w, h, grant=True):
    ctx = b.new_context(viewport={'width': w, 'height': h}, bypass_csp=True)
    if grant: ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=ORIGIN)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('https://**', lambda r: r.abort())
    pg.goto(URL); pg.wait_for_function('window.__MKREADY || window.__MKERR', timeout=120000)
    e = pg.evaluate('window.__MKERR')
    if e: print('boot error', e); sys.exit(1)
    return ctx, pg, errs
def scene(pg, k, lay='after'):
    pg.evaluate(f"(async () => {{ window.SP_LAYOUT = '{lay}'; await SPscene('{k}'); }})()"); pg.wait_for_timeout(250)
def mapclick(pg):
    x, y = pg.evaluate("""() => { const c = whS.el.querySelector('canvas').getBoundingClientRect(), p = document.querySelector('#whPnSum').getBoundingClientRect();
      const pv = !document.querySelector('#whPnSum').hidden; let x = c.left + 40; if(pv && x >= p.left && x <= p.right) x = p.left > c.left + 60 ? c.left + 20 : p.right + 20; return [x + (pv ? 0 : c.width / 2 - 40), c.top + c.height / 2]; }""")
    pg.mouse.click(x, y)
def clip(pg, t): pg.evaluate('(t) => navigator.clipboard.writeText(t)', t)
def rows(pg): return pg.evaluate("() => (whS.sg.sys[whFocus()] || {rows: []}).rows.length")
def res(pg): return pg.evaluate("() => { const e = document.querySelector('#whSec-sigs [role=status]'); return e ? e.textContent : ''; }")
with sync_playwright() as p:
    b = p.chromium.launch()
    # 1. screenshots and layout checks
    for w, h in [(1440, 900), (390, 844)]:
        ctx, pg, errs = page(b, w, h)
        for lay in ['after', 'today']:
            for sc in SCENES:
                scene(pg, sc, lay)
                m = pg.evaluate("""() => { const p = document.querySelector('#whPnSum');
                  return {side: document.documentElement.scrollWidth > innerWidth + 1, ta: !!document.querySelector('#whPnSum [data-wh-ta]'),
                    small: [...p.querySelectorAll('#whSec-sigs button, #whSec-sigs [data-wh-sgdrop]')].filter(x => x.offsetParent && innerWidth < 600 && x.getBoundingClientRect().height < 43.5).map(x => (x.getAttribute('aria-label') || x.textContent).trim().slice(0, 24))}; }""")
                check(f'{w} {lay} {sc}: no sideways scroll', not m['side'])
                if lay == 'after':
                    check(f'{w} {lay} {sc}: 44 px on a phone', not m['small'], str(m['small']))
                    check(f'{w} {lay} {sc}: box only in the fallback', m['ta'] == (sc == 'fb'))
                    one = pg.evaluate("() => { const b = document.querySelector('#whSec-sigs .wh-lb'); if(!b) return true; const r = [...b.querySelectorAll('.wh-ln, button.wh-lib')].map(e => e.getBoundingClientRect()); const c = r.map(x => (x.top + x.bottom) / 2); return Math.max(...c) - Math.min(...c) < 4; }")
                    check(f'{w} {lay} {sc}: the bar on one line', one)
                el = pg.query_selector('#whPnSum')
                pg.evaluate("() => { const s = document.querySelector('#whPnSum .wh-pnb') || document.querySelector('#whPnSum'); const g = document.querySelector('#whSec-sigs'); if(g) g.scrollIntoView({block: 'start'}); }")
                (el or pg).screenshot(path=os.path.join(out, f'{sc}_{lay}_{w}.png'))
        check(f'{w}: no page errors', not errs, str(errs[:3])); ctx.close()
    # 2. behaviour (After), the real keyboard and clipboard
    ctx, pg, errs = page(b, 1440, 900)
    S = pg.evaluate('SP_SAMPLES')
    scene(pg, 'list'); pg.evaluate("() => whS.sg.lazy = false"); clip(pg, S['more'])
    pg.focus('#whSec-sigs [data-wh-lr]'); pg.keyboard.press('Control+v'); pg.wait_for_timeout(200)
    check('Ctrl+V on a row reads the scan at once', rows(pg) == 10 and 'added 2' in res(pg), f'{rows(pg)} {res(pg)!r}')
    check('focus stays in the list after the read', pg.evaluate("() => !!document.activeElement.closest('#whSec-sigs')"))
    scene(pg, 'list'); pg.evaluate("() => whS.sg.lazy = false"); clip(pg, S['more'])
    pg.evaluate("() => document.activeElement && document.activeElement.blur()"); pg.keyboard.press('Control+v'); pg.wait_for_timeout(200)
    check('Ctrl+V with nothing focused (anywhere on the tab) reads it', rows(pg) == 10)
    scene(pg, 'list'); pg.evaluate("() => { whS.sg.lazy = false; whPnSet('', false); }"); clip(pg, S['more'])
    mapclick(pg); pg.keyboard.press('Control+v'); pg.wait_for_timeout(200)
    check('Ctrl+V on the map opens the System panel with the result', rows(pg) == 10 and pg.evaluate("() => whS.open === 'sum' && !!document.querySelector('#whSec-sigs [role=status]')"))
    scene(pg, 'lazy'); check('Lazy update still asks first (2 missing)', 'would remove 2' in pg.evaluate("() => document.querySelector('#whSec-sigs').textContent"))
    scene(pg, 'list'); clip(pg, S['junk'])
    pg.focus('#whSec-sigs [data-wh-lr]'); pg.keyboard.press('Control+v'); pg.wait_for_timeout(200)
    check('not a scan, in Signatures: the error', 'Nothing in that looks like' in res(pg) and rows(pg) == 8, res(pg))
    scene(pg, 'list'); clip(pg, S['junk']); mapclick(pg); pg.keyboard.press('Control+v'); pg.wait_for_timeout(200)
    check('not a scan, elsewhere on the tab: ignored quietly', res(pg) == '' and rows(pg) == 8, res(pg))
    scene(pg, 'list'); pg.evaluate("() => whS.sg.lazy = false"); clip(pg, S['more'])
    pg.evaluate("""() => { const i = document.createElement('input'); i.id = 'spT'; document.querySelector('#whPnSum .wh-pnb').prepend(i); }""")
    pg.focus('#spT'); pg.keyboard.press('Control+v'); pg.wait_for_timeout(200)
    check('Ctrl+V in a text field is the field\'s own', rows(pg) == 8 and pg.input_value('#spT') != '')
    scene(pg, 'folded'); pg.evaluate("() => whS.sg.lazy = false"); clip(pg, S['more'])
    pg.focus('[data-wh-sec="sigs"]'); pg.keyboard.press('Control+v'); pg.wait_for_timeout(200)
    check('a folded Signatures section opens to show the result', pg.evaluate("() => whS.secs.sigs") and rows(pg) == 10 and 'added 2' in res(pg))
    scene(pg, 'away'); check('another system: the warning after the read', 'you’re in' in res(pg), res(pg))
    scene(pg, 'list'); pg.focus('#whSec-sigs [data-wh-lr]'); pg.keyboard.press('Control+a'); pg.wait_for_timeout(150)
    check('Ctrl+A selects every signature', pg.evaluate("() => whP3(whFocus()).sel.sg.size") == 8)
    check('Ctrl+A doesn\'t select the page\'s text', pg.evaluate("() => getSelection().isCollapsed"))
    pg.keyboard.press('Control+c'); pg.wait_for_timeout(150)
    c = pg.evaluate('navigator.clipboard.readText()')
    check('Ctrl+C copies them in the game\'s format', len(c.split('\n')) == 8 and c.startswith(('RZL-429', 'ABC-', 'DSL-', 'FZW-', 'KLM-', 'MNO-', 'PJD-', 'TIH-')) and '\tCosmic Signature\t' in c, repr(c[:40]))
    # Shift+click ranges and Ctrl+click (the owner, 2026-12-10)
    def ids(pg): return pg.evaluate("() => [...document.querySelectorAll('#whSec-sigs [data-wh-lr]')].map(r => r.dataset.whLr)")
    def sel(pg, k='sg'): return set(pg.evaluate(f"() => [...whP3(whFocus()).sel.{k}]"))
    def rc(pg, key, mods=None, k='sg'): pg.click(f'#whPnSum [data-wh-l="{k}"][data-wh-lr="{key}"] .nm', modifiers=mods or []); pg.wait_for_timeout(80)
    scene(pg, 'list'); L = ids(pg)
    rc(pg, L[1]); check('a click picks one', sel(pg) == {L[1]})
    rc(pg, L[4], ['Shift']); check('Shift+click picks the range from the last click', sel(pg) == set(L[1:5]), str(sel(pg)))
    check('Shift+click selects no page text', pg.evaluate("() => getSelection().isCollapsed || !String(getSelection()).trim()"))
    rc(pg, L[2], ['Shift']); check('a second Shift+click re-ranges from the same anchor', sel(pg) == set(L[1:3]), str(sel(pg)))
    rc(pg, L[6], ['Control']); check('Ctrl+click adds one', sel(pg) == set(L[1:3]) | {L[6]})
    rc(pg, L[1], ['Control']); check('Ctrl+click drops one (and becomes the anchor)', sel(pg) == {L[2], L[6]})
    rc(pg, L[7], ['Control', 'Shift']); check('Ctrl+Shift+click adds a range to what is picked', sel(pg) == {L[2]} | set(L[1:8]), str(sel(pg)))
    rc(pg, L[3]); check('a plain click goes back to one', sel(pg) == {L[3]})
    rc(pg, L[0], ['Shift']); check('Shift+click upwards', sel(pg) == set(L[0:4]), str(sel(pg)))
    scene(pg, 'list'); L = ids(pg); rc(pg, L[5], ['Shift']); check('Shift+click with no anchor picks that one', sel(pg) == {L[5]})
    pg.click('#whSec-sigs [data-wh-ls="pct"]'); pg.wait_for_timeout(120); L2 = ids(pg)
    rc(pg, L2[0]); rc(pg, L2[2], ['Shift']); check('the range follows the list as sorted', sel(pg) == set(L2[0:3]), str(sel(pg)))
    pg.click('#whSec-sigs [data-wh-ls="pct"]'); pg.wait_for_timeout(60); pg.click('#whSec-sigs [data-wh-ls="ty"]'); pg.wait_for_timeout(60)
    scene(pg, 'list'); C = pg.evaluate("() => [...document.querySelectorAll('.wh-cnw [data-wh-lr]')].map(r => r.dataset.whLr)")
    rc(pg, C[0], k='cn'); rc(pg, C[2], ['Shift'], k='cn'); check('Shift+click range in Connections', sel(pg, 'cn') == set(C[0:3]))
    scene(pg, 'list'); L = ids(pg); rc(pg, L[1]); pg.keyboard.press('Shift+ArrowDown')
    pg.focus(f'#whSec-sigs [data-wh-lr="{L[3]}"]'); pg.keyboard.press('Space'); pg.wait_for_timeout(80)
    check('Space adds one, as today', sel(pg) == {L[1], L[3]})
    scene(pg, 'list'); clip(pg, 'untouched'); pg.focus('#whSec-sigs [data-wh-lr]'); pg.keyboard.press('Control+c'); pg.wait_for_timeout(150)
    check('Ctrl+C with nothing selected leaves the clipboard', pg.evaluate('navigator.clipboard.readText()') == 'untouched')
    scene(pg, 'list'); pg.focus('.wh-cnw [data-wh-lr]'); pg.keyboard.press('Control+a'); pg.wait_for_timeout(150)
    check('Ctrl+A in Connections selects every connection', pg.evaluate("() => whP3(whFocus()).sel.cn.size") == 3)
    scene(pg, 'empty'); pg.focus('[data-wh-sgdrop]'); pg.keyboard.press('Control+a'); pg.wait_for_timeout(100)
    check('Ctrl+A on the empty area: nothing happens', pg.evaluate("() => whP3(whFocus()).sel.sg.size") == 0)
    clip(pg, S['more']); pg.focus('[data-wh-sgdrop]'); pg.keyboard.press('Control+v'); pg.wait_for_timeout(200)
    check('an empty system: Ctrl+V on the paste area fills it', rows(pg) == 10)
    scene(pg, 'list'); pg.evaluate("() => whS.sg.lazy = false"); clip(pg, S['more'])
    pg.focus('#whSec-sigs [data-wh-lr]'); pg.keyboard.press('Control+v'); pg.wait_for_timeout(200); pg.keyboard.press('Control+z'); pg.wait_for_timeout(200)
    check('Ctrl+Z undoes the last paste', rows(pg) == 8)
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(100); check('a second Ctrl+Z does nothing more', rows(pg) == 8)
    scene(pg, 'list'); pg.evaluate("() => whS.sg.lazy = false"); clip(pg, S['more'])
    pg.click('#whSec-sigs [data-wh-la="paste"]'); pg.wait_for_timeout(300)
    check('the Paste icon reads the clipboard (allowed)', rows(pg) == 10)
    pg.evaluate("() => switchTab('intel')"); clip(pg, S['more']); pg.evaluate("() => document.activeElement && document.activeElement.blur()")
    pg.keyboard.press('Control+v'); pg.wait_for_timeout(200); pg.evaluate("() => switchTab('wh')"); pg.wait_for_timeout(200)
    check('another tab: Ctrl+V doesn\'t touch Signatures', rows(pg) == 10)
    scene(pg, 'list', 'today'); clip(pg, S['more']); pg.focus('#whSec-sigs [data-wh-lr]'); pg.keyboard.press('Control+v'); pg.wait_for_timeout(200)
    check('Today: Ctrl+V on a row does nothing (the box is needed)', rows(pg) == 8)
    check('no page errors (behaviour)', not errs, str(errs[:3])); ctx.close()
    ctx, pg, errs = page(b, 390, 844, grant=False)
    scene(pg, 'list'); pg.click('#whSec-sigs [data-wh-la="paste"]'); pg.wait_for_timeout(400)
    check('Paste icon refused: the box opens as the fallback', pg.evaluate("() => !!document.querySelector('#whPnSum [data-wh-ta]')") and 'didn’t let the page read' in pg.evaluate("() => document.querySelector('#whSec-sigs').textContent"))
    pg.fill('#whPnSum [data-wh-ta]', S['more']); pg.evaluate("() => whS.sg.lazy = false"); pg.click('#whPnSum [data-wh-read]'); pg.wait_for_timeout(200)
    check('fallback: Read scan reads it and the box goes', rows(pg) == 10 and not pg.evaluate("() => !!document.querySelector('#whPnSum [data-wh-ta]')"))
    scene(pg, 'list'); L = pg.evaluate("() => [...document.querySelectorAll('#whSec-sigs [data-wh-lr]')].map(r => r.dataset.whLr)")
    pg.evaluate("""(ks) => { for(const k of ks){ const r = document.querySelector(`#whSec-sigs [data-wh-lr="${k}"]`); whLPick({pointerType: 'touch', type: 'pointerup', shiftKey: false, ctrlKey: false, metaKey: false}, r); } }""", [L[0], L[2]])
    check('a tap adds one (two taps, two picked)', set(pg.evaluate("() => [...whP3(whFocus()).sel.sg]")) == {L[0], L[2]})
    check('no page errors (phone, refused)', not errs, str(errs[:3])); ctx.close()
    b.close()
srv.shutdown()
print('CHECKS', n_ok + len(fails), 'FAILED', len(fails)); [print(' ', f) for f in fails]
