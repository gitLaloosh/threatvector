"""Checks for the Mass Done + pinned runs mockup: python3 -I test_md.py mock.html  (Playwright, system Chrome, no network; 1440 and 390 px)."""
import sys, os, json
from playwright.sync_api import sync_playwright
f = os.path.abspath(sys.argv[1]); fails = []; n = 0
def ok(c, msg):
    global n; n += 1
    if not c: fails.append(msg)
POP = '.wh-pop[data-pop="mass"]'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    def page(w, h, L, s):
        pg = b.new_page(viewport={'width': w, 'height': h}, bypass_csp=True); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + f); pg.wait_for_function('window.__MKREADY || window.__MKERR', timeout=60000)
        boot = pg.evaluate('window.__MKERR || ""'); ok(not boot, f'boot {boot[:200]}')
        pg.evaluate(f'window.MD_LAYOUT = "{L}"'); pg.evaluate(f'MDscene("{s}")'); pg.wait_for_timeout(300)
        return pg, errs
    runs = lambda pg: pg.evaluate('hmRunsRead()')
    for w, h in [(1440, 900), (390, 844)]:
        for L in ['after', 'today']:
            for s in ['end', 'menu', 'next', 'runs']:
                pg, errs = page(w, h, L, s); t = f'{w} {L} {s}'
                ok(pg.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'{t}: sideways scroll')
                ok(pg.evaluate(f'(() => {{ const p = document.querySelector(\'{POP}\'); return p && p.scrollWidth <= p.clientWidth + 1; }})()'), f'{t}: panel scrolls sideways')
                if L == 'after' and s == 'end':
                    ok(pg.locator(f'{POP} button.mys-primary').count() == 1 and pg.locator(f'{POP} button.mys-primary').inner_text() == 'Done', f'{t}: Done is the one main action')
                    ok(pg.locator(f'{POP} .hm-end ~ .wh-acts [data-hm-pin]').count() == 1, f'{t}: Pin on the end card')
                    ok(pg.locator(f'{POP} [data-hm="delcur"]').count() == 1, f'{t}: Delete this run stays')
                    rid = pg.evaluate('hmState().run.id')
                    pg.click(f'{POP} .wh-acts [data-hm-pin]'); pg.wait_for_timeout(150)
                    ok(any(r['id'] == rid and r.get('pin') for r in runs(pg)), f'{t}: end card Pin stores the pin')
                    ok(pg.locator(f'{POP} .wh-acts [data-hm-pin]').inner_text() == 'Unpin', f'{t}: button says Unpin')
                    pg.click(f'{POP} [data-hm="undo"]'); pg.wait_for_timeout(200)   # the run saves again (hmRunSave): the pin stays
                    ok(any(r['id'] == rid and r.get('pin') and not r.get('done') for r in runs(pg)), f'{t}: pin kept when the open run saves')
                if L == 'today' and s == 'end':
                    ok(pg.locator(f'{POP} [data-hm="done"]').count() == 0, f'{t}: today has no Done')
                if s == 'menu':
                    items = pg.evaluate('[...document.querySelectorAll(".ctx-menu button")].map(b => b.textContent.trim())')
                    if L == 'after':
                        ok('Done' in items and 'Start over' not in items, f'{t}: More… says Done {items}')
                        pg.locator('.ctx-menu button', has_text='Done').click(); pg.wait_for_timeout(250)
                        ok(pg.evaluate('!hmState().pl && !hmState().run && !hmState().link'), f'{t}: More… › Done opens the setup')
                    else: ok('Start over' in items, f'{t}: today says Start over')
                if L == 'after' and s == 'next':
                    st = pg.evaluate('(() => { const H = hmState(); return {pl: !!H.pl, run: !!H.run, link: !!H.link, ships: H.ships.length, sel: (document.querySelector(\'.wh-pop [data-hm="link"]\') || {}).value, open: hmRunsOpen()}; })()')
                    ok(not st['pl'] and not st['run'] and not st['link'] and st['sel'] == '-', f'{t}: setup with the Hole picker empty {st}')
                    ok(pg.locator(f'{POP} [data-hm="link"] option:checked').inner_text() == 'Pick a hole' and pg.locator(f'{POP} [data-hm="ty"]').count() == 0, f'{t}: Pick a hole, no Type box')
                    ok(pg.locator(f'{POP} [data-hm="go"]').is_disabled(), f'{t}: Show the steps waits for a hole')
                    ok(st['ships'] == 3, f'{t}: ships kept {st}')
                    rs = runs(pg); ok(len(rs) == 6 and sum(1 for r in rs if r.get('done') == 'rolled') >= 4, f'{t}: the finished run stays saved ({len(rs)})')
                    ok(pg.evaluate("document.activeElement && document.activeElement.dataset.hm === 'link'"), f'{t}: focus on the Hole picker')
                    pg.select_option(f'{POP} [data-hm="link"]', value=''); pg.wait_for_timeout(200)
                    ok(pg.locator(f'{POP} [data-hm="ty"]').count() == 1 and pg.locator(f'{POP} [data-hm="link"] option', has_text='Pick a hole').count() == 0, f'{t}: Another hole shows the Type box')
                    key = pg.evaluate('whLinkKey(MD.linkOf(MDJ.C).a, MD.linkOf(MDJ.C).b)')
                    pg.select_option(f'{POP} [data-hm="link"]', value=key); pg.wait_for_timeout(300)
                    ok(pg.evaluate('hmState().ty') == 'D382' and not pg.locator(f'{POP} [data-hm="go"]').is_disabled(), f'{t}: picking the next hole')
                if L == 'after' and s == 'runs':
                    pin = pg.evaluate('[...document.querySelectorAll(".hm-runs > li")].map(li => li.classList.contains("wh-sub") ? "#" + li.textContent : (li.querySelector("[data-hm-pin]") || {}).getAttribute("data-hm-pin"))')
                    heads = [x for x in pin if x and x.startswith('#')]
                    ok(heads == ['#Pinned (3)', '#Other runs'], f'{t}: groups {heads}')
                    order = pg.evaluate('(() => { const R = hmRunsRead(); return [...document.querySelectorAll(".hm-runs > li [data-hm-pin]")].map(b => R.find(r => r.id === b.dataset.hmPin)).map(r => [r.code, r.upd, !!r.pin]); })()')
                    pins = [o for o in order[:3]]; rest = order[3:]
                    ok(all(o[2] for o in pins) and not any(o[2] for o in rest), f'{t}: pinned first')
                    ok(pins == sorted(pins, key=lambda o: (o[0], -o[1])), f'{t}: pinned by type A-Z then newest {pins}')
                    ok(rest == sorted(rest, key=lambda o: -o[1]), f'{t}: the rest newest first')
                    # the unfolded row: its result and steps, the count matching the run
                    first = pg.evaluate('(() => { const b = document.querySelector(".hm-runs [data-hm-rx][aria-expanded=true]"); const li = b && b.closest("li"); const r = hmRunsRead().find(x => x.id === b.dataset.hmRx); return li ? {steps: li.querySelectorAll(".hm-done li").length, n: r.n, res: (li.querySelector(".hm-rres") || {}).textContent || ""} : null; })()')
                    ok(first and first['steps'] == first['n'] and first['res'].startswith('Rolled'), f'{t}: unfolded row shows its result and steps {first}')
                    # unfold an unpinned unfinished one; fold the first
                    pg.locator(f'{POP} .hm-runs > li:not(.wh-sub) [data-hm-rx]').nth(3).click(); pg.wait_for_timeout(150)
                    ok(pg.locator(f'{POP} .hm-runs [data-hm-rx][aria-expanded=true]').count() == 2, f'{t}: several rows can be unfolded')
                    ok('Not finished' in pg.locator(f'{POP} .hm-runs > li:not(.wh-sub)').nth(3).inner_text(), f'{t}: unfinished run says so')
                    ok(pg.evaluate('!hmState().pl'), f'{t}: unfolding doesn\'t open a run')
                    # pin one from the rest, then unpin it
                    rid = pg.evaluate('(() => { const R = hmRunsRead(); return R.filter(r => !r.pin).sort((a, b) => b.upd - a.upd)[0].id; })()')
                    pg.click(f'{POP} [data-hm-pin="{rid}"]'); pg.wait_for_timeout(150)
                    ok(any(r['id'] == rid and r.get('pin') for r in runs(pg)) and pg.locator(f'{POP} .hm-runs li.wh-sub', has_text='Pinned (4)').count() == 1, f'{t}: Pin moves it to Pinned')
                    ok(pg.evaluate(f'document.activeElement && document.activeElement.dataset.hmPin === "{rid}"'), f'{t}: focus stays on its Pin button')
                    pg.click(f'{POP} [data-hm-pin="{rid}"]'); pg.wait_for_timeout(150)
                    ok(any(r['id'] == rid and not r.get('pin') for r in runs(pg)), f'{t}: Unpin')
                    # delete a pinned one: asks first (the page's own question)
                    pid = pg.evaluate('hmRunsRead().find(r => r.pin).id')
                    pg.click(f'{POP} [data-hm-del="{pid}"]'); pg.wait_for_timeout(150)
                    pg.click(f'{POP} [data-wh-ask="hm-del"]'); pg.wait_for_timeout(150)
                    ok(not any(r['id'] == pid for r in runs(pg)), f'{t}: a pinned run deletes after the question')
                    # Open a pinned run, then go on: its pin survives its saves
                    pid = pg.evaluate('hmRunsRead().find(r => r.pin).id')
                    pg.click(f'{POP} [data-hm-open="{pid}"]'); pg.wait_for_timeout(250)
                    pg.click(f'{POP} [data-hm="undo"]'); pg.wait_for_timeout(250)
                    ok(any(r['id'] == pid and r.get('pin') for r in runs(pg)), f'{t}: opened pinned run keeps its pin')
                if L == 'today' and s == 'runs':   # a revert: today's page with pinned runs stored (as the new page leaves them)
                    pid = pg.evaluate('hmRunsRead().find(r => r.pin).id')
                    pg.click(f'{POP} [data-hm-open="{pid}"]'); pg.wait_for_timeout(250)
                    pg.click(f'{POP} [data-hm="undo"]'); pg.wait_for_timeout(250)
                    ok(any(r['id'] == pid and r.get('pin') for r in runs(pg)) and len(runs(pg)) == 5, f'{t}: an older page keeps runs and pins')
                if w == 390 and L == 'after':
                    small = pg.evaluate(f'[...document.querySelectorAll(\'{POP} button:not([disabled])\')].filter(b => b.offsetParent && !b.closest(".wh-poph") && !b.classList.contains("x-close") && b.getBoundingClientRect().height < 43.5).map(b => b.textContent.trim().slice(0, 30))')
                    ok(not small, f'{t}: buttons under 44 px {small[:4]}')
                ok(not errs, f'{t}: page error {errs[:1]}')
                pg.close()
    b.close()
print(f'{n} checks, {len(fails)} failed'); [print(' -', x) for x in fails[:40]]
