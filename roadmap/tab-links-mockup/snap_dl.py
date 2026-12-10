"""Checks and screenshots for the delivery 3 mockup: Today and After at 1440 and 390 px, each case on a fresh page.
python3 -I snap_dl.py <copy_link_mockup.html> <shots dir>
After: the address follows the tab in front (group #alliance=, pilot #pilot=, Intel none), Copy link in both dossier heads, before the ⓘ,
44 px tall on a phone, the copied link is the base address plus the tab's link. Today: no button, and #alliance= stays on the Pilot tab."""
import os, sys
from playwright.sync_api import sync_playwright
page_file, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
fails, n = [], 0
def check(ok, what):
    global n; n += 1
    if not ok: fails.append(what)
    print(('ok   ' if ok else 'FAIL ') + what)
def run(pw, w, mode):
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={'width': w, 'height': 900}, bypass_csp=True)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + page_file); pg.wait_for_timeout(1200)
    pg.evaluate(f"__mkDl.use('{mode}')")
    tag = f'{mode} {w}px'
    h = lambda: pg.evaluate('location.hash')
    pg.click('#mkBar [data-mk=group]'); pg.wait_for_function("document.querySelector('#groupDossier .pd-rw')", timeout=60000); pg.wait_for_timeout(600)
    check(h() == '#alliance=99310001', f'{tag}: a group opened, the address is its link ({h()})')
    btn = pg.locator('#groupDossier .pd-head [data-mk-link]')
    if mode == 'after':
        check(btn.count() == 1, f'{tag}: Copy link in the Group dossier head')
        check(pg.evaluate("(() => { const b = document.querySelector('#groupDossier .pd-head [data-mk-link]'); return !!b && b.nextElementSibling && b.nextElementSibling.matches('details.info-pop'); })()"), f'{tag}: Group: the button sits just before the ⓘ')
        if w < 600:
            bh = btn.bounding_box()['height']; check(bh >= 44, f'{tag}: Group: the button is {bh:.0f} px tall (44 px on a phone)')
        pg.locator('#groupDossier .pd-head').screenshot(path=f'{out}/{mode}_{w}_group_head.png')
        btn.click(); pg.wait_for_timeout(200)
        clip = pg.evaluate('navigator.clipboard.readText()')
        check(clip.endswith('#alliance=99310001') and clip.startswith('file://'), f'{tag}: Copy link copies the base address + the group link ({clip[-30:]})')
    else:
        check(btn.count() == 0, f'{tag}: no Copy link today')
    pg.click('#mkBar [data-mk=pilot]'); pg.wait_for_function("!document.getElementById('pilotDossier').hidden && document.querySelector('#pilotDossier .pd-head')", timeout=90000); pg.wait_for_timeout(800)
    if mode == 'after':
        check(h() == '#pilot=95320009', f'{tag}: a pilot analysed, the address is the pilot link ({h()})')
        pb = pg.locator('#pilotDossier .pd-head [data-mk-link]')
        check(pb.count() == 1, f'{tag}: Copy link in the Pilot dossier head')
        if w < 600:
            bh = pb.bounding_box()['height']; check(bh >= 44, f'{tag}: Pilot: the button is {bh:.0f} px tall (44 px on a phone)')
        pg.locator('#pilotDossier .pd-head').screenshot(path=f'{out}/{mode}_{w}_pilot_head.png')
        pg.evaluate("switchTab('group')"); check(h() == '#alliance=99310001', f'{tag}: back to the Group tab, its link again ({h()})')
        pg.evaluate("switchTab('pilot')"); check(h() == '#pilot=95320009', f'{tag}: back to the Pilot tab, its link again ({h()})')
        pg.evaluate("switchTab('intel')"); check(h() == '', f'{tag}: Intel in front, no link ({h()!r})')
        pg.evaluate("switchTab('wh')"); check(h() == '', f'{tag}: Wormholes in front, no link ({h()!r})')
    else:
        check(h() == '#alliance=99310001', f'{tag}: today the group link stays while the Pilot tab is in front ({h()})')
        check(pg.locator('#pilotDossier .pd-head [data-mk-link]').count() == 0, f'{tag}: no Copy link today (Pilot)')
        pg.locator('#pilotDossier .pd-head').screenshot(path=f'{out}/{mode}_{w}_pilot_head.png')
    pg.evaluate("switchTab('pilot')"); pg.wait_for_timeout(200)
    pg.screenshot(path=f'{out}/{mode}_{w}_pilot_page.png')
    sx = pg.evaluate('document.documentElement.scrollWidth > window.innerWidth')
    check(not sx, f'{tag}: no sideways scroll')
    check(not errs, f'{tag}: no page errors {errs[:2]}')
    b.close()
with sync_playwright() as pw:
    for w in (1440, 390):
        for mode in ('after', 'today'):
            run(pw, w, mode)
print(f'{n} checks, {len(fails)} failed')
sys.exit(1 if fails else 0)
