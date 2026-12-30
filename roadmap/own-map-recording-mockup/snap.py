"""Clicks through own_map_recording_mockup.html at 1440 and 390 px. Usage: python3 -I snap.py <mockup> <shots dir>"""
import sys, os, json
from playwright.sync_api import sync_playwright
f, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); html = open(f, encoding='utf-8').read(); bad = []; n = 0
def ok(c, t):
    global n; n += 1
    if not c: bad.append(t); print('FAIL', t)
OWN = "() => { const r = JSON.parse(localStorage.getItem('tvWhChain')); return [Object.keys(r.sys).length, r.links.length]; }"
SHM = "() => [Object.keys(whS.st.sys).length, whS.st.links.length]"
MISS = "() => { const m = document.querySelector('.wh-msg.sh-miss'); return m && m.checkVisibility() ? m.innerText.replace(/\\s+/g, ' ').trim() : ''; }"
WIDE = "() => document.documentElement.scrollWidth <= innerWidth"
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1440, 1000), (390, 844)):
        c = b.new_context(viewport={'width': w, 'height': h}); g = c.new_page(); errs = []
        g.on('pageerror', lambda e: errs.append((e.stack or str(e))[:300]))
        g.route('**/*', lambda r: r.fulfill(body=html, content_type='text/html') if r.request.url.split('#')[0] == 'http://localhost:8000/' else r.abort())
        g.goto('http://localhost:8000/'); g.wait_for_timeout(2500)
        bar = lambda sel: (g.evaluate("(s) => document.querySelector('#mockBar ' + s).click()", sel), g.wait_for_timeout(700))
        tab = lambda t: (g.evaluate("(t) => switchTab(t)", t), g.wait_for_timeout(700))
        shot = lambda k, full=False: (g.evaluate("() => { document.querySelector('#mockBar').style.display = 'none'; }"), g.screenshot(path=f'{out}/{w}_{k}.png', full_page=full), g.evaluate("() => { document.querySelector('#mockBar').style.display = ''; }"))
        own0 = g.evaluate(OWN); s = g.evaluate("() => [itMySys() === mk.K, itMapNoYou(), itNearShown()]")
        ok(s[:3] == [True, False, True], f'{w}: k-space, Intel on: counted from your system, Near You open {s}'); shot('1_kspace')
        tab('wh'); sh0 = g.evaluate(SHM); ok(g.evaluate("() => sh.front === mk.MID"), f'{w}: the shared map is in front')
        for _ in range(4): bar('[data-go="j"]')
        ok(g.evaluate(OWN) == own0, f'{w}: four jumps: your own map unchanged {own0} {g.evaluate(OWN)}')
        ok(g.evaluate(SHM) == [sh0[0] + 2, sh0[1] + 2], f'{w}: the shared map got the two new systems {sh0} {g.evaluate(SHM)}'); ok(g.evaluate(MISS) == '', f'{w}: nothing to say')
        shot('2_shared_after_jumps')
        tab('intel'); s = g.evaluate("""() => ({my: itMySys(), no: itMapNoYou(), cv: !document.querySelector('.it-map-box canvas').hidden && document.querySelector('.it-map-box canvas').clientWidth > 0, msg: document.querySelector('.it-map-msg').hidden,
          near: itNearShown(), feed: document.querySelectorAll('#itFeedList > *').length, rep: itm.rep.size, lamp: document.querySelector('#intelNear .pf-vw').textContent, dis: document.querySelector('[data-it-f="dist"]').disabled,
          grey: [...document.querySelectorAll('#intelPanel [aria-disabled="true"]')].map(x => x.dataset.imF || 'ny').sort().join()})""")
        ok(s['my'] is None and s['no'] and s['cv'] and s['msg'] and not s['near'] and s['feed'] >= 10 and s['rep'] >= 5, f'{w}: Intel on in a wormhole: the galaxy map, reports on it, the Feed full, no Near You {s}')
        ok(s['lamp'] == 'Wormhole' and s['dis'] and s['grey'] == 'jumps,near,ny,paths', f'{w}: the lamp, Distance, the greyed controls {s}')
        shot('3_intel_wormhole', True)
        g.evaluate("() => document.querySelector('[data-it-ny]').click()"); g.wait_for_timeout(300); t = g.evaluate("() => itMpShown() ? itMp.el.innerText.replace(/\\s+/g, ' ') : ''"); ok('a wormhole' in t and 'back in' in t.replace('back by itself once you’re in', 'back in'), f'{w}: pressing the greyed Near You says why {t!r}'); shot('4_near_pressed'); g.keyboard.press('Escape')
        bar('[data-k="intel"][data-v="off"]'); ok(g.evaluate("() => itMapNoYou() && !document.querySelector('.it-map-box canvas').hidden"), f'{w}: Intel off: the same view'); bar('[data-k="intel"][data-v="on"]')
        tab('wh')
        for v, want in (('off', 'is offline'), ('viewer', 'Viewer'), ('notrk', 'isn’t tracked'), ('noton', 'isn’t on')):
            bar(f'[data-k="srv"][data-v="{v}"]'); s1 = g.evaluate(SHM); bar('[data-go="j"]'); t = g.evaluate(MISS)
            ok(want in t and t.startswith('A jump wasn’t saved'), f'{w}: {v}: {t!r}'); ok(g.evaluate(OWN) == own0 and g.evaluate(SHM) == s1, f'{w}: {v}: saved nowhere')
            if v == 'notrk': bar('[data-go="j"]'); ok('2 jumps weren’t saved' in g.evaluate(MISS), f'{w}: counted {g.evaluate(MISS)!r}')
            if v in ('off', 'notrk'): shot(f'5_missed_{v}')
        r = g.evaluate("() => { const m = document.querySelector('.wh-msg.sh-miss').getBoundingClientRect(), x = document.querySelector('[data-sh-miss]').getBoundingClientRect(); return [m.left, m.right, innerWidth, x.width, x.height]; }"); ok(r[0] >= 0 and r[1] <= r[2], f'{w}: the line fits {r}')
        g.evaluate("() => document.querySelector('[data-sh-miss]').click()"); g.wait_for_timeout(200); ok(g.evaluate(MISS) == '', f'{w}: × closes it')
        bar('[data-k="srv"][data-v="live"]'); bar('[data-go="j"]'); ok(g.evaluate(MISS) == '' , f'{w}: live again: saved')
        g.evaluate("() => whPop('set')"); g.wait_for_timeout(300); sw = g.locator('[data-wh-sw="recown"]'); ok(not sw.is_checked(), f'{w}: the switch starts off'); shot('6_settings')
        sw.evaluate('e => e.click()'); g.evaluate("() => whPopClose()"); bar('[data-go="j"]'); o2 = g.evaluate(OWN); ok(o2[0] == own0[0] + 2 and o2[1] == own0[1] + 1, f'{w}: switch on: your own map records too {own0} {o2}')
        g.evaluate("() => whRecSet(false)")
        bar('[data-re]'); g.wait_for_timeout(2500); ok(g.evaluate("() => sh.front === mk.MID && whInJ()"), f'{w}: reloaded: opens on the shared map'); ok(g.evaluate(WIDE), f'{w}: no sideways scroll on Wormholes')
        g.evaluate("() => shSwitch('')"); g.wait_for_timeout(300); g.evaluate("() => whPop('maps')"); g.wait_for_timeout(200); shot('7_own_map'); bar('[data-re]'); g.wait_for_timeout(2500); ok(g.evaluate("() => sh.front === ''"), f'{w}: left on your own map: opens on it')
        tab('intel'); bar('[data-go="k"]'); s = g.evaluate("() => [itMySys() === mk.K, itMapNoYou(), itNearShown(), document.querySelector('#intelNear .pf-vw').textContent]"); ok(s[:3] == [True, False, True] and 'near' in s[3].lower(), f'{w}: back in k-space: everything returns {s}'); ok(g.evaluate(WIDE), f'{w}: no sideways scroll on Intel')
        ok(not errs, f'{w}: page errors {errs}'); c.close()
    b.close()
print(f'{n} checks, {len(bad)} failed')
