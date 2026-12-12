"""Checks and screenshots for characters_mockup.html (Playwright, no network), at 1440 and 390 px.

Usage: python3 -I snap_ch.py characters_mockup.html <shots dir>
"""
import os, sys
from playwright.sync_api import sync_playwright

page_path, shots = os.path.abspath(sys.argv[1]), sys.argv[2]
os.makedirs(shots, exist_ok=True)
fails, n = [], [0]
A, B, C, D, F = 91000002, 91000003, 91000004, 91000005, 91000007


def check(ok, msg):
    n[0] += 1
    print(('ok   ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)


def rows(pg):
    return pg.evaluate("() => [...document.querySelectorAll('#eveTab .sh-ch')].map(r => [r.querySelector('.sh-nm').childNodes[0].textContent.trim(), (r.querySelector('.pp-fs') || {}).textContent || '', [...r.querySelectorAll('button')].map(b => b.textContent.trim() || b.getAttribute('aria-label'))])")


def run(b, w, h, tag):
    errs = []
    phone = w < 600
    pg = b.new_page(viewport={'width': w, 'height': h}, has_touch=phone)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*', lambda r: r.fulfill(status=404, body='') if not r.request.url.startswith('file:') else r.continue_())
    pg.goto('file://' + page_path)
    pg.wait_for_function("() => typeof mkSeed === 'function' && document.querySelectorAll('#eveTab .sh-ch').length === 5", timeout=10000)
    pg.wait_for_timeout(600)
    # the tab and its rows
    tabs = pg.evaluate("() => [...document.querySelectorAll('.pp-tab .pp-tt')].map(x => x.textContent)")
    check(tabs[0] == 'Characters', f'{tag}: the first tab is Characters ({tabs})')
    R = rows(pg)
    check([r[0] for r in R] == ['Mk Alpha', 'Mk Bravo', 'Mk Charlie', 'Mk Delta', 'Mk Echo'], f'{tag}: saved characters first (selected on top), then Local-log ones ({[r[0] for r in R]})')
    check('Online' in R[0][1] and 'tracked' in R[0][1], f'{tag}: the selected one: online, tracked ({R[0][1]!r})')
    check(R[1][1] == 'Saved in this browser' and 'Select' in R[1][2], f'{tag}: a saved one: its line and Select ({R[1]})')
    check(R[2][1] == 'EVE ended this login' and 'Log in' in R[2][2], f'{tag}: a login EVE ended: amber line and Log in ({R[2]})')
    check(R[3][1].startswith('Local log only') and 'Log in' in R[3][2] and not any('Remove' in x for x in R[3][2]), f'{tag}: Local-log only: Log in, no Remove ({R[3]})')
    tag_me = pg.evaluate("() => document.querySelector('#eveTab .sh-ch.ch-me .sso-tag').textContent")
    check(tag_me == 'Your pilot', f'{tag}: the selected one is tagged Your pilot')
    tk = pg.evaluate("() => document.querySelector('#eveTab .sh-ch .ch-tk').textContent.replace(/\\s+/g, ' ').trim()")
    check(tk == '[MKIND] <MKCO>', f'{tag}: tickers after the name ({tk!r})')
    feat = pg.evaluate("() => [...document.querySelectorAll('#eveTab .pp-sh')].map(x => x.childNodes[0].textContent)")
    check(feat == ['Your characters', 'EVE features'], f'{tag}: the characters, then the EVE features ({feat})')
    dl = pg.evaluate("() => [...document.querySelectorAll('#eveTab .sh-ch [data-chc=\"rm\"]')].map(b => [b.className, !!b.querySelector('svg'), b.textContent.trim()])")
    check(len(dl) == 3 and all(x[0] == 'wh-lib dl' and x[1] and x[2] == '' for x in dl) and not pg.evaluate("() => !!document.querySelector('#eveTab .sh-ch .x-close')"),
          f'{tag}: Remove is the page delete button (trash icon), no close-button look in the rows ({dl})')
    cols = pg.evaluate("() => { const b = document.querySelector('#eveTab .sh-ch [data-chc=rm]'); const a = getComputedStyle(b).color; b.focus(); const f = getComputedStyle(b).color; b.blur(); return [a, f, getComputedStyle(document.querySelector('.pp')).getPropertyValue('--danger')]; }")
    nb = pg.evaluate("() => getComputedStyle(document.querySelector('#eveTab .sh-ch [data-sso=use]')).color")
    check(cols[0] == nb, f'{tag}: the row delete looks like the buttons beside it, no red (red only inside a confirm) ({cols[0]} vs {nb})')
    if phone:
        dh = pg.evaluate("() => Math.min(...[...document.querySelectorAll('#eveTab .sh-ch [data-chc=\"rm\"]')].map(b => b.getBoundingClientRect().height))")
        check(dh >= 44, f'{tag}: the delete buttons are 44 px on a phone ({dh})')
    xs = pg.evaluate("() => [...document.querySelectorAll('#eveTab .sh-ch')].map(r => Math.round(r.querySelector('.sh-tr input').getBoundingClientRect().left))")
    check(len(set(xs)) == 1 or phone, f'{tag}: every Track switch in one column ({xs})')
    pg.screenshot(path=f'{shots}/{tag}_1_tab.png')
    # opening the tab checked the other saved character once (Mk Bravo: not the selected one, not one already ended)
    ck = pg.evaluate("() => mkCalls.check.slice()")
    check(ck == [B], f'{tag}: opening the tab checks the other saved logins once ({ck})')
    pg.evaluate("() => { closeProfile(false); openProfile('eve'); }"); pg.wait_for_timeout(300)
    check(pg.evaluate("() => mkCalls.check.length") == 1, f'{tag}: opened again within the hour: no second check')
    pg.evaluate(f"() => {{ mkDead.add({B}); for(const c of chList()) c.chk = 0; chIdxSave(); closeProfile(false); openProfile('eve'); }}"); pg.wait_for_timeout(500)
    rb = rows(pg)[1]
    check(rb[1] == 'EVE ended this login' and 'Log in' in rb[2] and pg.evaluate('mkCalls.revoke') == 0, f'{tag}: a login ended elsewhere shows on its row after the check; nothing revoked ({rb})')
    pg.screenshot(path=f'{shots}/{tag}_1c_checked.png')
    pg.evaluate("() => mkSeed(false)"); pg.wait_for_timeout(400); pg.evaluate("() => openProfile('eve')"); pg.wait_for_timeout(300)
    # a row's Log in: the permission list first, for that character (the owner, 2026-12-12: one word, one flow)
    pg.click(f'#eveTab [data-sso="relog"][data-id="{C}"]'); pg.wait_for_timeout(200)
    lede = pg.evaluate("() => document.querySelector('.ch-addp .ch-addh').textContent + ' | ' + document.querySelector('.ch-addp .pp-lede').textContent")
    under = pg.evaluate("() => { const b = document.querySelector('.ch-addp'); const r = b.previousElementSibling; return !!(r && r.classList.contains('sh-ch') && r.querySelector('.sh-nm').textContent.startsWith('Mk Charlie') && !r.querySelector('[data-sso=relog]')); }")
    check(under and lede.startswith('Log in again: Mk Charlie'), f'{tag}: the list opens right under Mk Charlie\'s row, headed with its name; the row\'s own button steps aside ({lede!r})')
    pk = pg.evaluate("() => Object.fromEntries([...document.querySelectorAll('[data-ch-perm]')].map(c => [c.parentElement.textContent, c.checked]))")
    check('pick Mk Charlie' in lede and pk['Ship type'] is False and all(v for k, v in pk.items() if k != 'Ship type'), f'{tag}: Log in on a login EVE ended: its list, ticked as it was ({lede!r}, {pk})')
    check(pg.evaluate("() => !!document.querySelector('[data-sso=\"add-no\"]') && document.activeElement === document.querySelector('[data-sso=\"add-go\"]')"), f'{tag}: Cancel there; the focus on EVE\'s button')
    pg.screenshot(path=f'{shots}/{tag}_1b_relog.png')
    pg.click('[data-sso="add-go"]'); pg.wait_for_timeout(150)
    st = pg.evaluate("() => mkCalls.start[mkCalls.start.length - 1]")
    check(st['from'] == 'add' and st['exact'] and len(st['want']) == 5 and 'esi-location.read_ship_type.v1' not in st['want'], f'{tag}: the trip asks for what was ticked ({st["want"]})')
    pg.click(f'#eveTab [data-sso="add"][data-id="{D}"]'); pg.wait_for_timeout(200)
    lede = pg.evaluate("() => document.querySelector('.ch-addp .ch-addh').textContent")
    allon = pg.evaluate("() => [...document.querySelectorAll('[data-ch-perm]')].every(c => c.checked)")
    check(lede == 'Log in: Mk Delta' and allon, f'{tag}: Log in on a Local-log character: its list, all ticked ({lede!r})')
    pg.click('[data-sso="add-no"]'); pg.wait_for_timeout(150)
    lbl = pg.evaluate("() => [...document.querySelectorAll('#eveTab .sh-ch [data-sso=\"relog\"], #eveTab .sh-ch [data-sso=\"add\"]')].map(b => b.textContent)")
    check(lbl and all(x == 'Log in' for x in lbl), f'{tag}: every row login button says Log in ({lbl})')
    # the switcher
    pg.evaluate("() => closeProfile(false)")
    sw = pg.query_selector('#profileSw')
    bx = sw.bounding_box()
    check(sw.is_visible() and (bx['width'] >= 44 if phone else bx['width'] >= 20) and bx['height'] >= 44, f'{tag}: the switcher beside the Pilot lamp ({bx["width"]:.0f} x {bx["height"]:.0f})')
    sw.click(); pg.wait_for_timeout(200)
    items = pg.evaluate("() => [...document.querySelectorAll('.ctx-menu button')].map(b => [b.textContent, b.getAttribute('role'), b.getAttribute('aria-checked')])")
    check([i[0] for i in items][:3] == ['✓ Mk Alpha', 'Mk Bravo', 'Mk Charlie log in again'] and items[0][2] == 'true' and items[0][1] == 'menuitemradio', f'{tag}: switcher: characters, the selected ticked, a state word ({items[:3]})')
    check([i[0] for i in items][3:] == ['Add character…', 'Manage characters…'], f'{tag}: then Add character and Manage characters ({items[3:]})')
    if phone:
        hh = pg.evaluate("() => Math.min(...[...document.querySelectorAll('.ctx-menu button')].map(b => b.getBoundingClientRect().height))")
        check(hh >= 44, f'{tag}: switcher items at least 44 px tall ({hh})')
    pg.screenshot(path=f'{shots}/{tag}_2_switcher.png')
    pg.click('.ctx-menu button:nth-child(2)'); pg.wait_for_timeout(500)
    sel = pg.evaluate("() => [side.rec.pilot && side.rec.pilot.id, sso.who && sso.who.id]")
    check(sel == [B, B], f'{tag}: picking Mk Bravo makes it Your pilot and this tab’s login ({sel})')
    pg.evaluate("() => mkSeed(false)"); pg.wait_for_timeout(400)
    # Add character: every permission ticked; one unticked goes out; the trip asks for these only
    pg.evaluate("() => { openProfile('eve'); }"); pg.click('#eveTab [data-sso="add"]'); pg.wait_for_timeout(200)
    perms = pg.evaluate("() => [...document.querySelectorAll('[data-ch-perm]')].map(c => [c.parentElement.textContent, c.checked])")
    check([p[0] for p in perms] == ['Online status', 'Location', 'Ship type', 'Corporation contacts', 'Alliance contacts', 'Waypoints'] and all(p[1] for p in perms), f'{tag}: Add character: six permissions, all ticked ({perms})')
    note = pg.evaluate("() => document.querySelector('.ch-addp').textContent")
    check('Switch user' in note and 'asks for 6 permissions' in note, f'{tag}: the list says how many and how to add another account')
    if phone:
        lh = pg.evaluate("() => Math.min(...[...document.querySelectorAll('.ch-perms label')].map(l => l.getBoundingClientRect().height))")
        check(lh >= 44, f'{tag}: permission rows at least 44 px tall ({lh})')
    pg.screenshot(path=f'{shots}/{tag}_3_add.png')
    pg.click('[data-ch-perm="esi-corporations.read_contacts.v1"]'); pg.click('[data-ch-perm="esi-alliances.read_contacts.v1"]'); pg.wait_for_timeout(100)
    cnt = pg.evaluate("() => document.querySelector('.ch-addp .sso-sub').textContent")
    check('4 permissions' in cnt, f'{tag}: unticking updates the count ({cnt!r})')
    pg.click('[data-sso="add-go"]'); pg.wait_for_timeout(150)
    st = pg.evaluate("() => mkCalls.start[mkCalls.start.length - 1]")
    check(st['from'] == 'add' and st['exact'] and sorted(st['want']) == sorted(['esi-location.read_online.v1', 'esi-location.read_location.v1', 'esi-location.read_ship_type.v1', 'esi-ui.write_waypoint.v1']),
          f'{tag}: the trip asks for exactly the ticked ones ({st})')
    # EVE returns with a new character: added, not selected
    pg.evaluate(f"() => mkReturn({F})"); pg.wait_for_timeout(500)
    R = rows(pg)
    sel = pg.evaluate("() => side.rec.pilot.id")
    note = pg.evaluate("() => (document.querySelector('#eveTab .sh-done') || {}).textContent || ''")
    check('Mk Foxtrot' in [r[0] for r in R] and sel == A and 'Added Mk Foxtrot.' in note and 'Switch to it' in note, f'{tag}: a new character is added, not selected; a line offers Switch to it ({note!r})')
    pg.screenshot(path=f'{shots}/{tag}_4_added.png')
    # Remove the selected one: confirm, revoke, the next saved one selected
    pg.click(f'#eveTab [data-chc="rm"][data-id="{A}"]'); pg.wait_for_timeout(150)
    cf = pg.evaluate("() => document.querySelector('#eveTab .sh-confirm').textContent")
    check('Remove Mk Alpha?' in cf and 'every device' in cf, f'{tag}: Remove asks first and says it logs out everywhere')
    pg.screenshot(path=f'{shots}/{tag}_5_remove.png')
    r0 = pg.evaluate('mkCalls.revoke')
    pg.click('#eveTab [data-chc="yes"]'); pg.wait_for_timeout(600)
    sel = pg.evaluate("() => [side.rec.pilot && side.rec.pilot.id, sso.who && sso.who.id, chList().map(c => c.id)]")
    check(pg.evaluate('mkCalls.revoke') == r0 + 1 and sel[0] == B and sel[1] == B and A not in sel[2], f'{tag}: removed and revoked; Your pilot moves to the next saved character ({sel})')
    check(not pg.evaluate(f"() => shTrack().has({A})"), f'{tag}: its tracking stopped')
    # nothing saved yet
    pg.evaluate("() => mkSeed(true)"); pg.wait_for_timeout(400); pg.evaluate("() => openProfile('eve')"); pg.wait_for_timeout(200)
    none = pg.evaluate("() => [!!document.querySelector('.ch-addp'), !!document.querySelector('[data-sso=\"add-no\"]'), document.getElementById('profileSw').hidden, !!document.querySelector('[data-chc=\"all\"]')]")
    check(none == [True, False, True, False], f'{tag}: nothing saved: the permission list open, no Cancel, no switcher, no Revoke all ({none})')
    pg.screenshot(path=f'{shots}/{tag}_6_none.png')
    sw = pg.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1")
    check(sw, f'{tag}: no sideways scroll')
    check(not errs, f'{tag}: no page errors {errs[:2]}')
    pg.close()


with sync_playwright() as p:
    b = p.chromium.launch()
    run(b, 1440, 1000, 'desk')
    run(b, 390, 844, 'phone')
    b.close()
print(f'{n[0]} checks, {len(fails)} failed')
sys.exit(1 if fails else 0)
