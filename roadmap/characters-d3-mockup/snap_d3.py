"""Checks and screenshots for characters_d3_mockup.html (Playwright, no network), at 1440 and 390 px.

Usage: python3 -I snap_d3.py characters_d3_mockup.html <shots dir>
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


def rows(pg):
    return pg.evaluate("() => [...document.querySelectorAll('#eveTab .sh-ch')].map(r => [r.querySelector('.ch-n').textContent.trim(), (r.querySelector('.pp-fs') || {}).textContent || '', (r.querySelector('.pp-fs') || {dataset: {}}).dataset.l || '', [...r.querySelectorAll('button')].map(b => b.textContent.trim() || b.getAttribute('aria-label'))])")


def case(pg, name):
    pg.evaluate("(n) => [...document.querySelectorAll('.mk-case')].find(b => b.textContent === n).click()", name)
    pg.wait_for_timeout(400)


def run(b, w, h, tag):
    errs = []
    phone = w < 600
    pg = b.new_page(viewport={'width': w, 'height': h}, has_touch=phone)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*', lambda r: r.fulfill(status=404, body='') if not r.request.url.startswith('file:') else r.continue_())
    pg.goto('file://' + page_path)
    pg.wait_for_function("() => typeof mkSeed === 'function' && document.querySelectorAll('#eveTab .sh-ch').length === 5", timeout=15000)
    pg.wait_for_timeout(700)
    R = rows(pg)
    check([r[0] for r in R] == ['Mk Alpha', 'Mk Bravo', 'Mk Charlie', 'Mk Delta', 'Mk Echo'], f'{tag}: row order ({[r[0] for r in R]})')
    check(R[0][1] == 'Online · Jita · Stratios · tracked' and R[0][2] == 'good', f'{tag}: selected: online, system, ship, tracked, green ({R[0][:3]})')
    check(R[1][1].startswith('Online · ') and 'Astero' in R[1][1] and R[1][1].endswith('· tracked') and 'Select' in R[1][3], f'{tag}: another saved one now shows online, its system and ship, with Select ({R[1]})')
    check(R[2][1] == 'EVE ended this login' and R[2][2] == 'warn', f'{tag}: an ended login unchanged ({R[2][:3]})')
    check(R[3][1] == 'Logged off · last seen in Dodixie' and R[3][2] == 'dim', f'{tag}: logged off, dim, last seen ({R[3][:3]})')
    check(R[4][1].startswith('Local log only'), f'{tag}: Local-log row unchanged ({R[4][1]!r})')
    sub = pg.evaluate("() => document.querySelector('#eveTab .pp-sh .pp-sub').textContent")
    check(sub == '4 saved · 2 online · 2 tracked', f'{tag}: heading count ({sub!r})')
    sw = pg.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth")
    check(sw, f'{tag}: no sideways scroll on the tab')
    pg.screenshot(path=f'{shots}/{tag}_1_tab.png', full_page=False)
    # the switcher: online first, where they are
    case(pg, 'Switcher')
    items = pg.evaluate("() => [...document.querySelectorAll('[role=menu] [role=menuitemradio]')].map(x => x.textContent.replace(/\\s+/g, ' ').trim())")
    check(len(items) == 4 and items[0].lstrip('✓ ').startswith('Mk Alpha') and 'online · Jita' in items[0] and items[1].startswith('Mk Bravo') and 'online' in items[1], f'{tag}: switcher online first with where ({items})')
    check(items[-1].startswith('Mk Delta') or items[-1].startswith('Mk Charlie'), f'{tag}: offline ones after ({items})')
    if phone:
        hs = pg.evaluate("() => Math.min(...[...document.querySelectorAll('[role=menu] [role=menuitemradio]')].map(x => x.getBoundingClientRect().height))")
        check(hs >= 44, f'{tag}: switcher items 44 px ({hs})')
    pg.screenshot(path=f'{shots}/{tag}_2_switcher.png')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    # Mk Bravo logs off: its row dims, the switcher puts it after
    case(pg, 'Mk Bravo logs off')
    R = rows(pg)
    check(R[1][1].startswith('Logged off · last seen in') and R[1][2] == 'dim', f'{tag}: Bravo logged off ({R[1][:3]})')
    sub = pg.evaluate("() => document.querySelector('#eveTab .pp-sh .pp-sub').textContent")
    check(sub == '4 saved · 1 online · 2 tracked', f'{tag}: count follows ({sub!r})')
    # downtime
    case(pg, 'EVE downtime')
    R = rows(pg)
    check(all(R[i][1].startswith('Status unknown (EVE downtime)') for i in (0, 1, 3)), f'{tag}: downtime: every read row says status unknown ({[r[1] for r in R]})')
    check(R[2][1] == 'EVE ended this login', f'{tag}: downtime leaves the ended login as it is')
    pg.screenshot(path=f'{shots}/{tag}_3_downtime.png')
    # the wormhole map: Pilots here with the ship
    case(pg, 'Reset')
    case(pg, 'Wormholes: pilots here')
    pg.wait_for_timeout(800)
    pil = pg.evaluate("() => [...document.querySelectorAll('.sh-pils .sh-pr')].map(r => r.textContent.replace(/\\s+/g, ' ').trim())")
    check(len(pil) == 1 and pil[0].endswith('Mk BravoAstero'), f'{tag}: own map Pilots here: Mk Bravo with its ship ({pil})')
    pg.screenshot(path=f'{shots}/{tag}_4_map.png')
    out = pg.evaluate("() => shHereOut()")
    check(all(set(x.keys()) <= {'id', 'name', 'sys', 'on', 'at'} for x in out) and any(x['id'] == 91000003 for x in out), f'{tag}: what goes to a shared map has no ship, and includes Bravo from EVE ({out})')
    check(not errs, f'{tag}: no page errors ({errs[:3]})')
    pg.close()


with sync_playwright() as p:
    b = p.chromium.launch()
    run(b, 1440, 900, 'desk')
    run(b, 390, 844, 'phone')
    b.close()
print(f'{n[0]} checks, {len(fails)} failed')
sys.exit(1 if fails else 0)
