"""Screenshots and checks of the delivery 1 mockup: python3 -I snap_j1.py <abs mockup.html> <out dir>
Each case on a fresh page; prints the kills line, the ⚙ location label, the suggestions, page errors and sideways scroll."""
import os, sys
from playwright.sync_api import sync_playwright
HTML, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
fails = 0
def check(ok, msg):
    global fails
    print(('OK   ' if ok else 'FAIL ') + msg); fails += not ok
SUM = "() => { const e = document.getElementById('saAct'); return e && !e.hidden ? e.innerText.replace(/\\s+/g, ' ').trim() : null; }"
with sync_playwright() as p:
    b = p.chromium.launch()
    def page(w, h=1000):
        ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h}, has_touch=w < 600, is_mobile=w < 600)
        ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + HTML); pg.wait_for_function('() => !!document.getElementById("mkBar")', timeout=60000)
        return ctx, pg, errs
    def settle(pg):
        pg.wait_for_function("() => { const e = document.getElementById('saAct'); return e && !e.hidden && !e.querySelector('.busy-spin'); }", timeout=60000); pg.wait_for_timeout(300)
    for w in (1440, 390):
        for mode in ('today', 'after'):
            ctx, pg, errs = page(w)
            pg.evaluate(f"async () => {{ __mkJ1.use('{mode}'); await __mkJ1.analyze(); }}"); settle(pg)
            S = pg.evaluate(SUM)
            pg.evaluate("() => __mkJ1.gear()"); pg.wait_for_timeout(200)
            me = pg.evaluate("() => (document.querySelector('#saPop input[value=me]') || {}).parentElement.innerText")
            hint = pg.evaluate("() => [...document.querySelectorAll('#saPop .c')].map(e => e.innerText).join(' | ')")
            pg.evaluate("() => document.getElementById('mkBar').style.display = 'none'")
            pg.screenshot(path=os.path.join(OUT, f'{mode}_location_{w}.png'), full_page=False)
            print(f'[{mode} {w}] line: {S!r}\n   ⚙: {me!r}\n   hint: {hint!r}')
            if mode == 'today': check(S and 'Hek (your location)' in S, f'today: the line names the entry system as your location ({w})')
            else: check(S and f'{pg.evaluate("() => __MK.tname")} (your location)' in S and 'no kills' not in S, f'after: the line names the hole you are in, with its kills ({w})')
            # typing a wormhole name: the suggestions
            pg.evaluate("() => document.getElementById('mkBar').style.display = ''")
            pg.evaluate("() => __mkJ1.typed('J1')"); pg.wait_for_timeout(400)
            sug = pg.evaluate("() => [...document.querySelectorAll('#saSysSug li')].map(e => e.innerText.replace(/\\s+/g, ' ').trim()).slice(0, 4)")
            pg.evaluate("() => document.getElementById('mkBar').style.display = 'none'")
            pg.screenshot(path=os.path.join(OUT, f'{mode}_typing_{w}.png'), full_page=False)
            print(f'   suggestions for "J1": {sug}')
            if mode == 'after': check(len(sug) > 0 and all(s.startswith('J1') for s in sug), f'after: wormhole names are suggested ({w})')
            else: check(len(sug) == 0 or not any(s.startswith('J1') and s[1:7].isdigit() for s in sug), f'today: no wormhole names suggested ({w})')
            # committing a wormhole name, and an unknown name
            tn = pg.evaluate("() => __MK.sname")
            pg.evaluate(f"async () => {{ await __mkJ1.commit('{tn}'); }}"); pg.wait_for_timeout(300)
            msg = pg.evaluate("() => (document.querySelector('#saPop .c.err') || {}).innerText || ''")
            kept = pg.evaluate("() => saSet.typed")
            print(f'   typed {tn}: kept {kept!r}, message {msg!r}')
            if mode == 'after': check(kept == tn and not msg, f'after: a typed wormhole name is kept ({w})')
            else: check('SYS-03' in msg, f'today: a typed wormhole name is refused with SYS-03 ({w})')
            pg.evaluate("async () => { await __mkJ1.commit('Not A System'); }"); pg.wait_for_timeout(300)
            msg = pg.evaluate("() => (document.querySelector('#saPop .c.err') || {}).innerText || ''")
            print(f'   unknown name: {msg!r}')
            pg.evaluate("() => document.getElementById('mkBar').style.display = 'none'")
            pg.screenshot(path=os.path.join(OUT, f'{mode}_unknown_{w}.png'), full_page=False)
            side = pg.evaluate('() => document.documentElement.scrollWidth > innerWidth')
            check(not errs and not side, f'{mode} {w}: no page errors {errs[:2]}, no sideways scroll ({side})')
            ctx.close()
    b.close()
print('FAILURES:', fails)
