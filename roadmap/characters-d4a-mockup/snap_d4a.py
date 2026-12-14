"""Checks and screenshots for characters_d4a_mockup.html (Playwright, no network), at 1440 and 390 px.

Usage: python3 -I snap_d4a.py characters_d4a_mockup.html <shots dir>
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


def body(pg):
    return pg.evaluate("() => { const p = document.querySelector('.wh-pop[data-pop=\"live\"]'); return p && !p.hidden ? p.innerText : '' }")


def no_side_scroll(pg, tag, what):
    w = pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth]")
    check(w[0] <= w[1], f'{tag}: {what}: no sideways scroll ({w})')


def run(b, w, h, tag):
    errs = []
    phone = w < 600
    pg = b.new_page(viewport={'width': w, 'height': h}, has_touch=phone)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*', lambda r: r.fulfill(status=404, body='') if not r.request.url.startswith('file:') else r.continue_())
    pg.goto('file://' + page_path)
    pg.wait_for_function("() => typeof mkScene === 'function' && document.querySelector('.mk-share')", timeout=15000)
    pg.wait_for_timeout(500)
    # 1. the share card on first visit
    t = body(pg)
    check('What you share on Mk Home chain' in t, f'{tag}: the card asks on first visit')
    names = pg.evaluate("() => [...document.querySelectorAll('.mk-share .ch-n')].map(x => x.textContent)")
    check(names == ['Mk Alpha', 'Mk Bravo', 'Mk Charlie', 'Mk Delta', 'Mk Echo'], f'{tag}: every saved character and the tracked Local-log one, yours first ({names})')
    sws = pg.evaluate("() => [...document.querySelectorAll('.mk-share [data-mk-pick]')].map(x => [x.checked, x.disabled])")
    check(all(not c for c, d in sws), f'{tag}: every switch off at first ({sws})')
    check(sws[3][1] is True and sws[2][1] is False, f'{tag}: the Local-log-only one can’t be switched on; the untracked one can')
    check('Not tracked: on the list only, no position' in t, f'{tag}: the untracked one says it goes without a position')
    who = pg.evaluate("() => shFront().who.map(x => x.name)")
    check(who == ['Mk Alpha', 'Mk Kilo', 'Mk Lima'], f'{tag}: before an answer, only the selected one is on ({who})')
    mine = pg.evaluate("() => shFront().here.map(x => x.name)")
    check('Mk Alpha' not in mine, f'{tag}: nothing of yours shared before an answer ({mine})')
    pg.screenshot(path=f'{shots}/{tag}_1_card.png')
    no_side_scroll(pg, tag, 'card')
    # 2. share Mk Alpha, Mk Bravo, Mk Echo with the logged-off switch on
    for cid in (91000002, 91000003, 91000006):
        pg.evaluate("(c) => document.querySelector('.mk-share [data-mk-pick=\"' + c + '\"]').click()", cid)
    pg.evaluate("() => document.querySelector('.mk-share [data-mk-off]').click()")
    pg.evaluate("() => document.querySelector('[data-mk-share=save]').click()")
    pg.wait_for_timeout(200)
    t = body(pg)
    check('On this map as' in t and 'Mk Bravo (not on this map’s list: left out)' in t, f'{tag}: on this map as, Mk Bravo left out')
    who = pg.evaluate("() => shFront().who.map(x => x.id)")
    check(who == sorted(who) and len(who) == 4, f'{tag}: one entry per listed character switched on, in id order ({who})')
    here = pg.evaluate("() => shFront().here.map(x => [x.name, x.on, x.ship || ''])")
    check(['Mk Echo', False, 'Tengu'] in here and not any(x[0] == 'Mk Bravo' for x in here), f'{tag}: logged-off Mk Echo shown with the switch on, Mk Bravo never ({here})')
    pg.screenshot(path=f'{shots}/{tag}_2_sharing.png')
    no_side_scroll(pg, tag, 'sharing')
    # 3. Change reopens the card with today's picks
    pg.evaluate("() => document.querySelector('[data-mk-share=change]').click()")
    on = pg.evaluate("() => [...document.querySelectorAll('.mk-share [data-mk-pick]')].filter(x => x.checked).length")
    check(on == 3, f'{tag}: Change shows the card with the picks ticked ({on})')
    # 3b. Admin: the card above the access list (selected Mk Charlie, an untracked Admin)
    pg.evaluate("() => mkScene('admin-card')")
    pg.wait_for_timeout(200)
    o = pg.evaluate("() => { const P = document.querySelector('.wh-pop[data-pop=\"live\"]'); const c = P.querySelector('.mk-share'), l = P.querySelector('.sh-mems'); return [shFront().role, !!c, !!l, !!(c && l && (c.compareDocumentPosition(l) & 4))]; }")
    check(o == ['admin', True, True, True], f'{tag}: Admin: the card sits above the access list ({o})')
    pg.screenshot(path=f'{shots}/{tag}_3a_admin_card.png')
    no_side_scroll(pg, tag, 'admin card')
    pg.evaluate("() => mkScene('admin-shared')")
    pg.wait_for_timeout(200)
    o = pg.evaluate("() => { const m = shFront(); return [m.role, m.who.map(x => x.name), m.here.map(x => x.name), !!document.querySelector('.wh-pop[data-pop=\"live\"] .sh-mems')]; }")
    check(o[0] == 'admin' and 'Mk Charlie' in o[1] and 'Mk Charlie' not in o[2] and 'Mk Alpha' in o[2] and o[3], f'{tag}: Admin rights from untracked Mk Charlie: on the members list, no position, access list shown ({o})')
    t = body(pg)
    check('Mk Charlie (no position: not tracked)' in t, f'{tag}: On this map as says Mk Charlie has no position')
    pg.screenshot(path=f'{shots}/{tag}_3b_admin_on.png')
    # 4. refused
    pg.evaluate("() => mkScene('refused')")
    pg.wait_for_timeout(200)
    t = body(pg)
    check('None of the characters you share here' in t and 'Try again' in t, f'{tag}: refused: why, and Try again (no reconnect by itself)')
    pg.screenshot(path=f'{shots}/{tag}_3_refused.png')
    # 5. Send to
    pg.evaluate("() => mkSend(91000002, true)")
    pg.wait_for_timeout(150)
    items = pg.evaluate("() => [...document.querySelectorAll('#mkSend .mk-tol button')].map(b => [b.textContent.trim(), b.disabled])")
    check(len(items) == 5 and items[3][1] is True and 'logged off' in items[3][0], f'{tag}: Send to: four characters (logged off greyed) and All online ({[i[0][:24] for i in items]})')
    pg.screenshot(path=f'{shots}/{tag}_4_sendto.png')
    if phone:
        hs = pg.evaluate("() => [...document.querySelectorAll('#mkSend .mk-tob, #mkSend .it-rp-btns button')].map(b => Math.round(b.getBoundingClientRect().height))")
        check(min(hs) >= 44, f'{tag}: Send to’s buttons 44 px on a phone ({min(hs)})')
    box = pg.evaluate("() => { const r = document.getElementById('mkSend').getBoundingClientRect(); return [r.left, r.right, innerWidth]; }")
    check(box[0] >= 0 and box[1] <= box[2], f'{tag}: the menu fits the screen ({box})')
    pg.evaluate("() => mkSend(91000006, false)")
    tv = pg.evaluate("() => { const b = document.querySelectorAll('#mkSend .it-rp-btns button')[1]; return [b.disabled, b.textContent]; }")
    check(tv[0] is True and 'Rens' in tv[1], f"{tag}: Mk Echo elsewhere: Threat Vector's route off, with why")
    pg.screenshot(path=f'{shots}/{tag}_5_sendto_echo.png')
    pg.evaluate("() => mkSend('all', false)")
    tv = pg.evaluate("() => document.querySelectorAll('#mkSend .it-rp-btns button')[1].disabled")
    check(tv is True, f"{tag}: All online: EVE's route only")
    pg.screenshot(path=f'{shots}/{tag}_6_sendto_all.png')
    check(not errs, f'{tag}: no page errors ({errs[:2]})')
    pg.close()


with sync_playwright() as p:
    b = p.chromium.launch()
    run(b, 1440, 900, 'desktop')
    run(b, 390, 844, 'phone')
    b.close()
print(f'{n[0]} checks, {len(fails)} failed')
sys.exit(1 if fails else 0)
