"""Checks for the Mass redesign mockup: python3 -I test_mr.py mock.html  (Playwright with the system Chrome, no network; 1440 and 390 px)."""
import sys, os
from playwright.sync_api import sync_playwright
f = os.path.abspath(sys.argv[1]); fails = []; n = 0
def ok(c, msg):
    global n; n += 1
    if not c: fails.append(msg)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for w, h in [(1440, 900), (390, 844)]:
        for L in ['F', 'E', 'A', 'B', 'C', 'D', 'today']:
            for s in ['setup', 'safe', 'wait', 'slow', 'fast', 'risky', 'strand', 'stuck', 'done']:
                pg = b.new_page(viewport={'width': w, 'height': h}, bypass_csp=True); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.goto('file://' + f); pg.wait_for_function('window.__MKREADY || window.__MKERR', timeout=60000)
                pg.evaluate(f'window.MR_LAYOUT = "{L}"'); pg.evaluate(f'MRscene("{s}")'); pg.wait_for_timeout(300)
                t = f'{w} {L} {s}'
                ok(not errs, f'{t}: page error {errs[:1]}')
                ok(pg.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'{t}: sideways scroll')
                ok(pg.evaluate('(() => { const p = document.querySelector(\'.wh-pop[data-pop="mass"]\'); return p.scrollWidth <= p.clientWidth + 1; })()'), f'{t}: panel scrolls sideways')
                if s in ('safe', 'wait', 'slow', 'fast', 'risky', 'strand'):
                    ok(pg.locator('.wh-pop [data-hm-say]').count() == 4, f'{t}: four answers')
                if L != 'today' and s in ('slow', 'fast', 'risky', 'strand', 'stuck', 'safe'):
                    want = {'safe': 'whlo', 'slow': 'whmid', 'fast': 'whhi', 'risky': 'whhi', 'strand': 'whhi', 'stuck': 'whhi'}[s]
                    sel = '.wh-pop .mr-ban.v-' + {'whlo': 'safe', 'whmid': 'slow', 'whhi': 'risky'}[want] if L == 'C' else f'.wh-pop :is(.mr-card, .mr-opt[aria-pressed="true"]) .it-gtag.{want}'
                    ok(pg.locator(sel).count() == 1, f'{t}: verdict {want}')
                if L == 'F' and s in ('risky', 'strand'):
                    word = 'can close early' if s == 'risky' else 'can strand'
                    ok(word in pg.locator('.wh-pop :is(.mr-card, .mr-opt[aria-pressed="true"]) .it-gtag').first.inner_text().lower(), f'{t}: risk words {word}')
                if L == 'F' and s in ('safe', 'slow', 'risky', 'strand'):
                    ok(pg.locator('.wh-pop .mr-g5').count() == 1 and pg.locator('.wh-pop .hm-ans .nx').count() == 4, f'{t}: gauge on top, next under each answer')
                    ok(pg.locator('.wh-pop .mr-g5 .mk').count() >= 4, f'{t}: ranges as markers')
                    if s in ('risky', 'strand'): ok(pg.locator('.wh-pop .mr-g5 .tr.cl').count() >= 1, f'{t}: gauge shows it can close')
                    if s == 'safe': ok(pg.locator('.wh-pop .mr-g5 .tr.cl').count() == 0, f'{t}: no close on a safe trip')
                if L in ('E', 'F') and s in ('slow', 'fast', 'risky'):   # two ways apart, one in use; picking the other swaps
                    ok(pg.locator('.wh-pop .mr-opt').count() == 2 and pg.locator('.wh-pop .mr-opt[aria-pressed="true"]').count() == 1, f'{t}: two ways, one in use')
                    ok(pg.locator('.wh-pop .mr-opt .mr-alt, .wh-pop .mr-card .mr-alt').count() == 0, f'{t}: nothing nested')
                    before = pg.evaluate('JSON.stringify(hmState().step.g.map(x => [x.i, x.mo.k]))')
                    pg.click('.wh-pop .mr-opt[aria-pressed="false"]'); pg.wait_for_timeout(250)
                    ok(pg.evaluate('JSON.stringify(hmState().step.g.map(x => [x.i, x.mo.k]))') != before, f'{t}: the other way picked')
                if L == 'F' and s in ('safe', 'wait'):   # faster offered whenever it exists: two cards when the step has one
                    has = pg.evaluate('!!(hmState().step && hmState().step.fast)')
                    ok(pg.locator('.wh-pop .mr-opt').count() == (2 if has else 0), f'{t}: faster shown whenever it exists')
                if L == 'B' and s == 'slow':   # the plan picker: Faster then Safe way
                    pg.click('.wh-pop .mr-seg [data-hm="fast"]'); pg.wait_for_timeout(200)
                    ok(pg.locator('.wh-pop .mr-card .it-gtag.whhi').count() == 1, f'{t}: Faster picked shows Risky')
                    pg.click('.wh-pop .mr-seg [data-hm="safe"]'); pg.wait_for_timeout(200)
                    ok(pg.locator('.wh-pop .mr-card .it-gtag.whmid').count() == 1, f'{t}: Safe way again')
                if L in ('A', 'B', 'D') and s == 'risky':   # More… menu → + Finisher opens the add row
                    pg.click('.wh-pop [data-mr="more"]'); pg.wait_for_timeout(200)
                    ok(pg.locator('.ctx-menu button').count() >= 4, f'{t}: More menu')
                    pg.locator('.ctx-menu button', has_text='+ Finisher').click(); pg.wait_for_timeout(200)
                    ok(pg.locator('.wh-pop [aria-label="Add a finisher"]').count() == 1, f'{t}: + Finisher from the menu')
                if L == 'A' and s == 'slow':   # folds
                    pg.click('.wh-pop [data-mr-x="det"]'); pg.wait_for_timeout(150)
                    ok(pg.locator('.wh-pop .mr-det:not([hidden])').count() == 1, f'{t}: Details opens')
                if L == 'B' and s == 'setup':   # segments and start
                    pg.click('.wh-pop [data-mr-set="goal:roll"]'); pg.wait_for_timeout(150)
                    ok(pg.evaluate('hmState().goal') == 'roll', f'{t}: goal segment')
                    pg.click('.wh-pop [data-mr-fin="0"]'); pg.wait_for_timeout(150)
                    ok(pg.evaluate('!!hmState().ships[0].fin'), f'{t}: finisher chip')
                    pg.click('.wh-pop [data-hm="go"]'); pg.wait_for_timeout(300)
                    ok(pg.locator('.wh-pop .mr-card').count() == 1, f'{t}: Show the steps')
                if w == 390 and L != 'today':   # 44 px targets on a phone
                    small = pg.evaluate('[...document.querySelectorAll(\'.wh-pop button:not([disabled])\')].filter(b => b.offsetParent && !b.closest(".wh-poph") && !b.classList.contains("x-close") && b.getBoundingClientRect().height < 43.5).map(b => b.textContent.trim().slice(0, 30))')
                    ok(not small, f'{t}: buttons under 44 px {small[:4]}')
                pg.close()
    b.close()
print(f'{n} checks, {len(fails)} failed'); [print(' -', x) for x in fails[:40]]
