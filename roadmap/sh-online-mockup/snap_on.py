"""Checks and screenshots for sh_online_mockup.html (Playwright, no network), at 1440 and 390 px.

Usage: python3 -I snap_on.py sh_online_mockup.html <shots dir>
"""
import os, sys
from playwright.sync_api import sync_playwright

page_path, shots = os.path.abspath(sys.argv[1]), sys.argv[2]
os.makedirs(shots, exist_ok=True)
fails, n = [], [0]


def check(ok, msg):
    n[0] += 1
    print(('ok   ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)


PILL = """() => { const b = document.querySelector('.wh-topl .wh-whob'); if(!b) return null;
  const r = b.getBoundingClientRect(), lab = [...b.querySelectorAll('.mys-use-long, .mys-use-short')].filter(s => s.offsetParent), vis = lab.length ? lab.map(s => s.textContent) : [b.lastElementChild.textContent];
  return {text: vis.join('|'), h: r.height, right: r.right, left: r.left, faces: [...b.querySelectorAll('.sh-av')].map(a => a.classList.contains('sh-avoff') ? 'off' : a.classList.contains('sh-more-n') ? a.textContent : 'on')}; }"""
PANEL = "() => { const p = document.querySelector('.wh-pop[data-pop=\"live\"]'); return p && !p.hidden ? p.innerText : '' }"
MAPS = "() => { const p = document.querySelector('.wh-pop[data-pop=\"maps\"]'); return p && !p.hidden ? p.innerText : '' }"


def no_side_scroll(pg, tag, what):
    w = pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth]")
    check(w[0] <= w[1], f'{tag}: {what}: no sideways scroll ({w})')


def scene(pg, name, pop=None):
    pg.evaluate(f"() => mkScene({name!r}{', ' + repr(pop) if pop else ''})")
    pg.wait_for_timeout(400)


def run(b, w, h, tag):
    errs = []
    phone = w < 600
    pg = b.new_page(viewport={'width': w, 'height': h}, has_touch=phone)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*', lambda r: r.fulfill(status=404, body='') if not r.request.url.startswith('file:') else r.continue_())
    pg.goto('file://' + page_path)
    pg.wait_for_function("() => typeof mkScene === 'function' && document.querySelector('.wh-topl .wh-whob')", timeout=15000)
    pg.wait_for_timeout(500)
    want = {'mixed': ('3 on · 6 off', '3 online, 6 offline'), 'all': ('3 on', '3 online'), 'none': ('0 on · 4 off', '0 online, 4 offline')}
    for sc, (short, full) in want.items():
        scene(pg, sc)
        p = pg.evaluate(PILL)
        check(p and p['text'] == (short if phone else full), f'{tag} {sc}: the pill reads {short if phone else full!r} ({p and p["text"]!r})')
        if sc == 'mixed':
            check(p['faces'] == ['on', 'on', 'on', '+6'], f'{tag} {sc}: the online faces first ({p["faces"]})')
        if sc == 'none':
            check(p['faces'][:3] == ['off', 'off', 'off'], f'{tag} {sc}: nobody online: faces dimmed ({p["faces"]})')
        check(p['right'] <= w and p['left'] >= 0, f'{tag} {sc}: the pill on screen ({p["left"]:.0f}–{p["right"]:.0f})')
        if phone: check(p['h'] >= 44, f'{tag} {sc}: the pill 44 px tall on a phone ({p["h"]:.0f} px)')
        no_side_scroll(pg, tag, sc)
        pg.screenshot(path=f'{shots}/{tag}_{sc}_pill.png')
        scene(pg, sc, 'live')
        t = pg.evaluate(PANEL)
        if sc == 'mixed':
            check('Online\n' in t and 'Offline\n' in t, f'{tag} {sc}: the panel has Online and Offline rows')
            check('Status unknown: Mk Foxtrot, Mk Golf and 2 more' in t, f'{tag} {sc}: the unknown ones named under Offline')
        if sc == 'all': check('Offline' not in t and 'Online\n' in t, f'{tag} {sc}: no Offline row when nobody is offline')
        if sc == 'none': check('Online\n' not in t and 'Offline\n' in t, f'{tag} {sc}: no Online row when nobody is online')
        no_side_scroll(pg, tag, sc + ' panel')
        pg.screenshot(path=f'{shots}/{tag}_{sc}_panel.png')
    scene(pg, 'mixed', 'maps')
    t = pg.evaluate(MAPS)
    check('3 online, 6 offline' in t, f'{tag}: the Maps list row says 3 online, 6 offline')
    no_side_scroll(pg, tag, 'maps')
    pg.screenshot(path=f'{shots}/{tag}_maps.png')
    check(not errs, f'{tag}: no page errors ({errs[:2]})')
    pg.close()


with sync_playwright() as p:
    b = p.chromium.launch()
    run(b, 1440, 900, 'desk')
    run(b, 390, 844, 'phone')
    b.close()
print(f'{n[0]} checks, {len(fails)} failed')
sys.exit(1 if fails else 0)
