"""python3 -I test_big.py <abs html>: a 3,000-kill battle is summarized (newest 1,000 drawn first), then read whole; a busy k-space system stops at
1,000 kills and shows EVE's NPC kills; long lists stay in their boxes and load as they are scrolled. 1440 and 390 px."""
import sys
from playwright.sync_api import sync_playwright
bad = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (1440, 390):
        c = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 900}, has_touch=w < 600, is_mobile=w < 600); c.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort()); g = c.new_page(); errs = []; g.on('pageerror', lambda e: errs.append(str(e))); E = g.evaluate
        def ok(n, v): print(w, 'ok  ' if v else 'FAIL', n); bad.append((w, n)) if not v else None
        g.goto('file://' + sys.argv[1]); g.wait_for_function('() => !!document.getElementById("mkBar") && GD_TABS.dscan.gd.d', timeout=60000); g.wait_for_timeout(300)
        E("() => { window.__p = __mkShow('battle'); }"); g.wait_for_function("() => GD_TABS.dscan.gd.d && GD_TABS.dscan.gd.older && /finding/.test(document.getElementById('sdStatus').textContent)", timeout=60000)
        ok('the newest 1,000 are drawn while the start is looked for', E("() => GD_TABS.dscan.gd.d.nKills === 1000 && /finding where it began/.test(document.getElementById('sdStatus').textContent) && /since/.test(document.getElementById('sdStrip').textContent)"))
        E("() => window.__p"); g.wait_for_timeout(300)
        ok('one fight, 3,000 kills, 4 hours, from at most 11 pages', E("() => { const D = GD_TABS.dscan.gd, f = D.d.F[0]; return D.d.F.length === 1 && D.d.nKills === 3000 && f.sum && Math.abs(f.t1 - f.t0 - 144e5) < 6e4 && D.st.got.size <= 11; }"))
        ok('it says summary, at least, and no ISK', E("() => { const t = document.querySelector('#sdCard .gd-frow').textContent; return /At least/.test(t) && /summary/.test(t) && !/[0-9]b/.test(t); }"))
        E("() => { document.querySelector('#sdCard .gd-frow').click(); document.querySelector('#sdCard [data-gd-hall]').click(); document.querySelector('#sdCard [data-gd-hg^=\"d\"]').click(); }"); g.wait_for_timeout(200)
        box = lambda k: E(f"() => {{ const x = document.querySelector('#sdCard [data-gd-box={k}]'); return [x.clientHeight, x.scrollHeight, x.querySelectorAll('.gd-l, .gd-pl').length]; }}")
        l0, p0 = box('l'), box('p'); ok(f'both columns stay 420 px with everything open {l0} {p0}', l0[0] <= 420 and p0[0] <= 420 and l0[2] <= 82 * 2)
        E("() => { const x = document.querySelector('#sdCard [data-gd-box=l]'); x.scrollTop = x.querySelector('[data-gd-lz]').offsetTop - 300; }"); g.wait_for_timeout(250); l1 = box('l'); ok(f'rows load as it is scrolled {l1}', l1[2] > l0[2])
        y = E("() => document.querySelector('#sdCard [data-gd-box=l]').scrollTop"); E("() => GD_TABS.dscan.render()"); ok('a redraw keeps the rows and the place', box('l')[2] == l1[2] and abs(E("() => document.querySelector('#sdCard [data-gd-box=l]').scrollTop") - y) < 2)
        for _ in range(60): E("() => { const x = document.querySelector('#sdCard [data-gd-box=l]'); x.scrollTop = x.scrollHeight; }"); g.wait_for_timeout(15)
        E("() => { document.querySelector('[data-sd-whole]').click(); }"); g.wait_for_function("() => !GD_TABS.dscan.gd.st.bats.length", timeout=60000); g.wait_for_timeout(500)
        ok('Read all of it: every kill, the summary gone', E("() => { const f = GD_TABS.dscan.gd.d.F[0]; return f.kills.length === 3000 && !f.sum && !document.querySelector('[data-sd-whole]') && GD_TABS.dscan.gd.open === 0; }"))
        E("() => __mkShow('hub')"); g.wait_for_timeout(800)
        ok('a busy system stops at 1,000 and says since when', E("() => { const D = GD_TABS.dscan.gd; return D.st.pages.length === 5 && D.st.stop === 'pages' && /since/.test(document.getElementById('sdStrip').textContent) && !!document.querySelector('#sdCard [data-gd-older]'); }"))
        ok("EVE's NPC kills in the past hour", E("() => /NPCs killed in the past hour 412/.test(document.getElementById('sdStrip').textContent)"))
        E("() => { const r = document.querySelector('#sdCard [data-gd-rail]'); if(r && r.offsetParent) r.click(); document.querySelector('#sdCard [data-gd-corps=\"1\"]').click(); }"); g.wait_for_timeout(200)
        r = E("() => { const x = document.querySelector('#sdCard [data-gd-box=rwho]'); return [x.clientHeight, x.querySelectorAll('.gd-row').length]; }"); ok(f'Who is here: every group, in a box {r}', r[0] <= 340 and r[1] > 50)
        ok('no sideways scroll', E("() => document.documentElement.scrollWidth <= innerWidth")); ok('no page errors ' + '; '.join(errs)[:200], not errs); c.close()
    b.close()
print(len(bad), 'failed', bad)
