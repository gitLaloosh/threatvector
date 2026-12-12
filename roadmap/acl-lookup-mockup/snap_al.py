"""Checks and screenshots for acl_lookup_mockup.html (Playwright, no network), at 1440 and 390 px.

Usage: python3 -I snap_al.py acl_lookup_mockup.html <shots dir>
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


def row_sub(pg, name):
    return pg.evaluate("""(n) => { for(const r of document.querySelectorAll('.wh-pop[data-pop="live"] .sh-mem')) if(r.querySelector('.sh-nm').textContent === n) return r.querySelector('.sh-sub').textContent; return null; }""", name)


def typ(pg, text):   # real typing into the Add field, from empty
    pg.fill('[data-sh-add]', ''); pg.click('[data-sh-add]'); pg.keyboard.type(text, delay=20)


def hits(pg):
    return pg.evaluate("() => [...document.querySelectorAll('.sh-hit')].map(b => [b.querySelector('.sh-nm').textContent, b.querySelector('.sh-sub').textContent, b.getAttribute('aria-pressed')])")


def add_on(pg): return pg.evaluate("() => !document.querySelector('[data-sh=\"add\"]').disabled")


def run(b, w, h, tag):
    errs = []
    pg = b.new_page(viewport={'width': w, 'height': h}, has_touch=(w < 600))
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*', lambda r: r.fulfill(status=404, body='') if not r.request.url.startswith('file:') else r.continue_())
    pg.goto('file://' + page_path); pg.wait_for_timeout(1500)
    pg.wait_for_function("() => document.querySelectorAll('.wh-pop[data-pop=\"live\"] .sh-mem').length === 9 && sh.aff.size >= 9 && !sh.affBusy", timeout=8000)
    pg.wait_for_timeout(200)
    # rows
    check(row_sub(pg, 'Mk Alpha') == '[MKIND] Mk Industries <MKCO>', f'{tag}: a character row: [corp] corp name <alliance> ({row_sub(pg, "Mk Alpha")!r})')
    check(row_sub(pg, 'Mk Charlie') == '[MKFL] Mk Frontier Logistics', f'{tag}: a character whose corp has no alliance ({row_sub(pg, "Mk Charlie")!r})')
    check(row_sub(pg, 'Mk Industries') == '[MKIND] <MKCO> Mk Coalition', f'{tag}: a corporation row: [tick] <alliance> alliance name ({row_sub(pg, "Mk Industries")!r})')
    check(row_sub(pg, 'Mk Coalition') == 'Alliance <MKCO>', f'{tag}: an alliance row: Alliance <tick> ({row_sub(pg, "Mk Coalition")!r})')
    t = pg.evaluate("() => [...document.querySelectorAll('.sh-mem .sh-sub')].every(s => s.scrollHeight <= s.clientHeight + 2)")
    check(t, f'{tag}: every second line stays on one line (cut with …)')
    pg.screenshot(path=f'{shots}/{tag}_1_rows.png')
    # search by corp ticker and alliance name
    pg.fill('[data-sh-q]', 'mkfl'); pg.wait_for_timeout(150)
    s1 = pg.evaluate("() => [...document.querySelectorAll('.sh-mem .sh-nm')].map(x => x.textContent).sort()")
    check(s1 == ['Mk Charlie', 'Mk Echo'], f'{tag}: search by a corp ticker finds its members ({s1})')
    pg.fill('[data-sh-q]', 'long name alliance'); pg.wait_for_timeout(150)
    s2 = pg.evaluate("() => [...document.querySelectorAll('.sh-mem .sh-nm')].map(x => x.textContent).sort()")
    check(s2 == ['Mk Delta', 'Mk Rogue'], f'{tag}: search by an alliance name finds its members ({s2})')
    pg.fill('[data-sh-q]', ''); pg.wait_for_timeout(150)
    # Add: nothing before the pause, then one match picked
    pg.click('[data-sh="addm"]'); pg.wait_for_timeout(150)
    check(not add_on(pg), f'{tag}: Add is off with nothing looked up')
    c0 = pg.evaluate('mkCalls.ids')
    typ(pg, 'Mk Scout'); pg.wait_for_timeout(200)
    check(hits(pg) == [] and pg.evaluate('mkCalls.ids') == c0, f'{tag}: no lookup while typing')
    pg.wait_for_function("() => document.querySelectorAll('.sh-hit').length === 1", timeout=4000); pg.wait_for_timeout(100)
    hs = hits(pg)
    check(pg.evaluate('mkCalls.ids') == c0 + 1, f'{tag}: one lookup after typing stops')
    check(hs == [['Mk Scout', 'Character · [MKFL] Mk Frontier Logistics', 'true']] and add_on(pg), f'{tag}: one match shown with its corp, picked; Add on ({hs})')
    pg.screenshot(path=f'{shots}/{tag}_2_one.png')
    pg.press('[data-sh-add]', 'Enter'); pg.wait_for_timeout(300)
    added = pg.evaluate("() => mkMap.acl.some(e => e.id === 91000020 && e.role === 'member')")
    done = pg.evaluate("(document.querySelector('.sh-addp .sh-done') || {}).textContent || ''")
    check(added and 'Added Mk Scout as Member' in done and hits(pg) == [] and not add_on(pg), f'{tag}: Enter adds the one match; preview cleared ({done!r})')
    # two kinds share a name: nothing picked until one is pressed
    typ(pg, 'Mk Twin')
    pg.wait_for_function("() => document.querySelectorAll('.sh-hit').length === 2", timeout=4000); pg.wait_for_timeout(100)
    hs = hits(pg)
    note = pg.evaluate("() => [...document.querySelectorAll('.sh-addp .wh-note')].map(x => x.textContent).join(' | ')")
    check([x[0] for x in hs] == ['Mk Twin', 'Mk Twin'] and hs[0][1].startswith('Character · ') and hs[1][1].startswith('Corporation · ') and all(x[2] == 'false' for x in hs) and not add_on(pg),
          f'{tag}: a character and a corporation with one name: both shown, kind first, none picked, Add off ({hs})')
    check('pick the one' in note, f'{tag}: the line says to pick one ({note!r})')
    pg.screenshot(path=f'{shots}/{tag}_3_two.png')
    pg.press('[data-sh-add]', 'Enter'); pg.wait_for_timeout(250)
    check(not pg.evaluate("() => mkMap.acl.some(e => e.id === 91000021 || e.id === 98000003)"), f'{tag}: Enter with none picked adds nothing')
    pg.click('.sh-hit[data-sh-hit="corp:98000003"]'); pg.wait_for_timeout(100)
    check(add_on(pg) and hits(pg)[1][2] == 'true', f'{tag}: pressing one picks it and turns Add on')
    pg.select_option('[data-sh-addrole]', 'admin'); pg.click('[data-sh="add"]'); pg.wait_for_timeout(200)
    err = pg.evaluate("(document.querySelector('.sh-addp .sh-err') || {}).textContent || ''")
    check('only characters' in err and not pg.evaluate("() => mkMap.acl.some(e => e.id === 98000003)"), f'{tag}: a corporation refused as Admin ({err!r})')
    pg.select_option('[data-sh-addrole]', 'member'); pg.click('[data-sh="add"]'); pg.wait_for_timeout(250)
    check(pg.evaluate("() => mkMap.acl.some(e => e.kind === 'corp' && e.id === 98000003 && e.role === 'member')") and not pg.evaluate("() => mkMap.acl.some(e => e.id === 91000021)"),
          f'{tag}: the picked one (the corporation) is added, not the character')
    # already on the list
    typ(pg, 'Mk Bravo')
    pg.wait_for_function("() => document.querySelectorAll('.sh-hit').length === 1", timeout=4000); pg.wait_for_timeout(100)
    note = pg.evaluate("() => [...document.querySelectorAll('.sh-addp .wh-note')].map(x => x.textContent).join(' | ')")
    ic = pg.evaluate("() => !!document.querySelector('.sh-hit .sh-role.r-member')")
    check('Already on the list as Member' in note and ic, f'{tag}: already on the list: its role icon and a line ({note!r})')
    pg.screenshot(path=f'{shots}/{tag}_4_had.png')
    # no match
    typ(pg, 'Mk Nobody')
    pg.wait_for_function("() => sh.hits && sh.hits.length === 0", timeout=4000); pg.wait_for_timeout(100)
    err = pg.evaluate("(document.querySelector('.sh-addp .sh-err') || {}).textContent || ''")
    check('No character, corporation or alliance is named' in err and 'ticker' in err and not add_on(pg), f'{tag}: no match: said, Add off ({err!r})')
    # Enter right after typing: shows first, adds on the next press
    pg.fill('[data-sh-add]', 'Mk Industries'); pg.press('[data-sh-add]', 'Enter')
    pg.wait_for_function("() => document.querySelectorAll('.sh-hit').length === 1", timeout=4000); pg.wait_for_timeout(100)
    n_corp = pg.evaluate("() => mkMap.acl.filter(e => e.id === 98000001).length")
    check(n_corp == 1 and pg.evaluate("() => mkMap.acl.find(e => e.id === 98000001).role") == 'member', f'{tag}: Enter before the lookup only shows who it is (nothing changed yet)')
    # typing on clears the preview at once
    pg.click('[data-sh-add]'); pg.keyboard.press('End'); pg.keyboard.type('x')
    pg.wait_for_timeout(60)
    check(hits(pg) == [] and not add_on(pg), f'{tag}: typing on clears the preview and turns Add off at once')
    pg.wait_for_timeout(900)
    # layout
    sw = pg.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1")
    check(sw, f'{tag}: no sideways scroll')
    if w < 600:
        typ(pg, 'Mk Twin'); pg.wait_for_function("() => document.querySelectorAll('.sh-hit').length === 2", timeout=4000); pg.wait_for_timeout(100)
        hh = pg.evaluate("() => Math.min(...[...document.querySelectorAll('.sh-hit')].map(b => b.getBoundingClientRect().height))")
        check(hh >= 44, f'{tag}: match rows at least 44 px tall on a phone ({hh})')
        pg.screenshot(path=f'{shots}/{tag}_5_two_phone.png', full_page=False)
    check(not errs, f'{tag}: no page errors {errs[:2]}')
    pg.close()


with sync_playwright() as p:
    b = p.chromium.launch()
    run(b, 1440, 1000, 'desk')
    run(b, 390, 844, 'phone')
    b.close()
print(f'{n[0]} checks, {len(fails)} failed')
sys.exit(1 if fails else 0)
