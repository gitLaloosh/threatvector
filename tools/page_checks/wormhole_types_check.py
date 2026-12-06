"""The Wormholes tab's Types lookup (build queue 083; Project doc roadmap/wh-types-lookup-plan.md, mockup `Claude outputs/wh_types_mockup.html`;
the owner: "i just want this as a quick lookup available as a button or something. doesn't have to look exactly the same, use the site's theme").

What every cell should hold is worked out here, in Python, from the page's own data blocks (IT_WH_TYPE: CCP's, where a type leads; IT_WH_FROM:
Wanderer's, where it can appear; INTEL_WH and INTEL_WH_STC: CCP's classes and the statics list), not from the page's functions; no network. Checks,
at 1440 and 390 px:
  * the Types button sits right after Mass; it opens the pop-up; Esc, x and opening Mass close it;
  * wide: every cell holds exactly the codes that lead to its column (Other: C13, Pochven, Drifter, "?") and can appear on its row (D7: the
    types found in every class C1-C6 only on the Any row among C1-C6, still on Thera, C13 and NS where listed); Other's chips name their place;
  * a static is filled and a wandering hole plain on each row (D8: some system of that class has it among its statics); sh marks D9's types;
  * one lit row, the class in focus: a C3, then a highsec system (HS), then a Pochven system (Pochven, D16); nothing lit with no system;
  * a tap shows the code's details (CCP's lifetime and masses, a static in / wandering, only in shattered) in the sticky top; again clears it;
  * a phone: no grid, From starts at the class in focus ("(in focus)"), changing it lists that row; codes and the select at least 44 px tall;
    no sideways scroll on the page or in the pop-up; the toolbar stays inside the map;
  * mutants; no page errors.
"""
import sys, os, re, json, tempfile
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools'))
from gen_wh_statics import page_parts, page_from, decode
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails += 1

# ---- what the lookup should show, from the data blocks alone
J6 = ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']
ROWS = J6 + ['th', 'c13', 'dr', 'po', 'hs', 'ls', 'ns', 'any']
COLS = J6 + ['hs', 'ls', 'ns', 'th', 'oth']
CLS_KEY = {'1': 'c1', '2': 'c2', '3': 'c3', '4': 'c4', '5': 'c5', '6': 'c6', 's': 'c13', 't': 'th', 'd': 'dr'}   # the page's WH_CLS_KEY
def expected(src):
    types = json.loads(re.search(r'const IT_WH_TYPE = (\{.*?\});', src).group(1))
    life = json.loads(re.search(r'const IT_WH_LIFE = (\{.*?\});', src).group(1))
    F, _ = page_from(src); fr = {c: v.split(' ') for c, v in F['from'].items()}
    W, ids, _, S, _ = page_parts(src)
    stat = {}
    for i, codes in enumerate(decode(S)):
        k = CLS_KEY.get(W['cls'][i])
        if k:
            for c in codes: stat.setdefault(c, set()).add(k)
    cells = {}
    for c, d in types.items():
        if c == 'K162': continue
        s = fr.get(c, []); any6 = all(k in s for k in J6); col = d if d in COLS else 'oth'
        for r in ROWS:
            on = any6 if r == 'any' else ((r in s or r + 's' in s) and not (any6 and r in J6))
            if on: cells.setdefault((r, col), []).append(c)
    return {k: sorted(v) for k, v in cells.items()}, stat, fr, life

SEED = """() => { const T = whTable(), pick = (k, n) => { let s = 0; for(let i = 0; i < T.ids.length; i++){ if(WH_CLS_KEY[T.cls[i]] === k && /^J\\d{6}$/.test(T.names[i]) && s++ === n) return T.ids[i]; } return null; };
  const g = itGraphGet(), po = g.ids.find((id, i) => itMapPochven(i)), hs = g.ids.find((id, i) => !itMapPochven(i) && itMapSecT(i) >= 5);
  const p = {c3: pick('c3', 40), c2: pick('c2', 75), c5: pick('c5', 120), hs, po};
  const t0 = Date.now() - 2 * 3600e3; [p.c3, p.c2, p.c3, p.c5].forEach((id, i) => whSeen(id, t0 + i * 60e3, false));
  whAddSys(hs); whAddLink(p.c3, hs); whAddSys(po); whAddLink(p.c5, po); whSave(); whState().drawKey = ''; return p; }"""
GRID = """() => { const p = document.querySelector('.wh-pop[data-pop="types"]'), out = {cells: {}, lit: [], chips: []};
  p.querySelectorAll('.wh-ty-grid tbody tr').forEach(tr => { if(tr.classList.contains('on')) out.lit.push(tr.dataset.whTyRow);
    tr.querySelectorAll('td').forEach(td => { out.cells[tr.dataset.whTyRow + '|' + td.dataset.whTyCol] = [...td.querySelectorAll('[data-wh-ty]')].map(b => b.dataset.whTy).sort(); }); });
  p.querySelectorAll('.wh-ty-grid [data-wh-ty]').forEach(b => { const cs = getComputedStyle(b); out.chips.push({c: b.dataset.whTy, r: b.dataset.whTyR, col: b.closest('td').dataset.whTyCol,
    filled: cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent', sh: !!b.querySelector('sup'), place: (b.querySelector('b') || {}).textContent || '', border: cs.borderTopWidth}); });
  return out; }"""
POP = "() => { const p = document.querySelector('.wh-pop[data-pop=\"types\"]'); return p && !p.hidden; }"

def start(b, html, w, errs, h=900):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h})
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('file:') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + html); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(300)
    pg.evaluate("switchTab('wh')"); pg.wait_for_timeout(200)
    return ctx, pg

def focus(pg, id_):
    pg.evaluate("(id) => whSelect(id)", id_); pg.wait_for_timeout(120)

def cases(b, html, parts=('open', 'cells', 'lit', 'tap', 'phone')):
    out, errs = [], []
    src = open(html, encoding='utf-8').read()
    cells, stat, fr, life = expected(src)
    ctx, pg = start(b, html, 1440, errs); ev = pg.evaluate
    # nothing mapped: no row lit, no focus line
    if 'lit' in parts:
        ev("() => whPop('types')"); pg.wait_for_timeout(150); g = ev(GRID)
        if g['lit']: out.append(f'nothing mapped: no row should be lit: {g["lit"]}')
        if 'In focus' in ev("() => document.querySelector('.wh-ty-top').textContent"): out.append('nothing mapped: no "In focus" line')
        ev("() => whPopClose()")
    p = ev(SEED); ev("switchTab('wh')"); pg.wait_for_timeout(200); focus(pg, p['c3'])
    if 'open' in parts:
        order = ev("() => [...document.querySelectorAll('.wh-ctl [data-wh-pop]')].map(b => b.dataset.whPop)")
        if 'mass' not in order or order.index('types') != order.index('mass') + 1: out.append(f'Types should sit right after Mass: {order}')
        pg.click('[data-wh-pop="types"]'); pg.wait_for_timeout(150)
        if not ev(POP): out.append('the Types button should open its pop-up')
        if ev("() => document.querySelector('[data-wh-pop=\"types\"]').getAttribute('aria-expanded')") != 'true': out.append('aria-expanded should be true while open')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
        if ev(POP): out.append('Esc should close it')
        pg.click('[data-wh-pop="types"]'); pg.wait_for_timeout(120); pg.click('.wh-pop[data-pop="types"] [data-wh-popx]'); pg.wait_for_timeout(100)
        if ev(POP): out.append('x should close it')
        pg.click('[data-wh-pop="types"]'); pg.wait_for_timeout(120); pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(120)
        if ev(POP): out.append('opening Mass should close it')
        ev("() => whPopClose()")
    pg.click('[data-wh-pop="types"]'); pg.wait_for_timeout(200)
    g = ev(GRID)
    if 'cells' in parts:
        got = {tuple(k.split('|')): v for k, v in g['cells'].items() if v}
        if got != cells:
            bad = sorted(set(got) ^ set(cells)) + sorted(k for k in set(got) & set(cells) if got[k] != cells[k])
            out.append(f'cells differ from the data ({len(bad)}), e.g. {[(k, got.get(k), cells.get(k)) for k in bad[:3]]}')
        for ch in g['chips']:
            want = ch['r'] != 'any' and ch['r'] in stat.get(ch['c'], set())
            if ch['filled'] != want: out.append(f'{ch["c"]} on {ch["r"]}: {"filled" if ch["filled"] else "plain"}, should be {"filled (a static)" if want else "plain (wandering)"}'); break
            s = fr.get(ch['c'], [])
            if ch['sh'] != (ch['r'] not in s and ch['r'] + 's' in s): out.append(f'{ch["c"]} on {ch["r"]}: sh mark {ch["sh"]}'); break
            if (ch['col'] == 'oth') != bool(ch['place']): out.append(f'{ch["c"]} in {ch["col"]}: only Other\'s chips name their place ({ch["place"]!r})'); break
            if ch['border'] not in ('0px', ''): out.append(f'{ch["c"]}: a tag has no border ({ch["border"]})'); break
        # today's data, as a sanity check that the derivation isn't empty (the plan's examples)
        if 'H296' in cells.get(('c5', 'c5'), []) and not any(c['c'] == 'H296' and c['r'] == 'c5' and c['filled'] for c in g['chips']): out.append('H296 on C5 should be filled (a static)')
        if 'N968' in cells.get(('c3', 'c3'), []) and any(c['c'] == 'N968' and c['r'] == 'c3' and c['filled'] for c in g['chips']): out.append('N968 on C3 should be plain (wandering)')
        if len(cells) < 40: out.append(f'the data gives only {len(cells)} filled cells')
    if 'lit' in parts:
        if g['lit'] != ['c3']: out.append(f'a C3 in focus should light C3 alone: {g["lit"]}')
        if '(C3)' not in ev("() => document.querySelector('.wh-ty-top').textContent"): out.append('the top should say "In focus: <name> (C3)."')
        for k, want in (('hs', 'hs'), ('po', 'po')):
            focus(pg, p[k]); pg.wait_for_timeout(80); lit = ev(GRID)['lit']
            if lit != [want]: out.append(f'a {k} system in focus should light {want} (the pop-up open while the focus moves): {lit}')
        focus(pg, p['c3'])
    if 'tap' in parts:
        b0 = pg.locator('.wh-pop[data-pop="types"] .wh-ty-grid tr[data-wh-ty-row="c4"] [data-wh-ty="D845"]')
        if b0.count() != 1: out.append('D845 should be on the C4 row (shattered C4 systems)')
        else:
            b0.click(); pg.wait_for_timeout(80); t = ev("() => document.querySelector('[data-wh-ty-det]').textContent")
            L = life['D845']; f = lambda x: f'{x:,}'
            for w in [f'D845 C4 → HS', f'{f(L[1])} t in all', f'{f(L[2])} t per jump', 'only in shattered C4 systems', f'up to {L[0] // 60} h']:
                if w not in t: out.append(f'the details should say {w!r}: {t!r}')
            if ('a static in C4' in t) != ('c4' in stat.get('D845', set())) or ('wandering' in t) == ('c4' in stat.get('D845', set())): out.append(f'static or wandering wrong: {t!r}')
            if b0.get_attribute('aria-pressed') != 'true': out.append('the tapped code should be pressed')
            b0.click(); pg.wait_for_timeout(80)
            if 'D845' in ev("() => document.querySelector('[data-wh-ty-det]').textContent"): out.append('a second tap should clear the details')
    ctx.close()
    if 'phone' in parts:
        ctx, pg = start(b, html, 390, errs, 844); ev = pg.evaluate
        p = ev(SEED); ev("switchTab('wh')"); pg.wait_for_timeout(200); focus(pg, p['c3'])
        pg.click('[data-wh-pop="types"]'); pg.wait_for_timeout(200)
        if ev("() => !!document.querySelector('.wh-ty-grid').offsetParent"): out.append('a phone shows no grid')
        sel = pg.locator('[data-wh-ty-from]')
        if sel.input_value() != 'c3' or '(in focus)' not in ev("() => document.querySelector('[data-wh-ty-from]').selectedOptions[0].textContent"): out.append('From should start at the class in focus')
        def listed(): return {x: sorted(y) for x, y in ev("() => [...document.querySelectorAll('.wh-ty-li')].map(l => [l.dataset.whTyCol, [...l.querySelectorAll('[data-wh-ty]')].map(b => b.dataset.whTy)])")}
        want = lambda r: {k[1]: v for k, v in cells.items() if k[0] == r}
        if listed() != want('c3'): out.append(f'the C3 list differs from the data: {listed()} vs {want("c3")}')
        sel.select_option('ns'); pg.wait_for_timeout(150)
        if listed() != want('ns'): out.append(f'From NS should list the NS row: {listed()} vs {want("ns")}')
        small = ev("() => [...document.querySelectorAll('.wh-ty-list [data-wh-ty], [data-wh-ty-from]')].filter(e => e.getBoundingClientRect().height < 43.5).length")
        if small: out.append(f'{small} code(s) or the select under 44 px on a phone')
        sw = ev("() => [document.documentElement.scrollWidth, innerWidth, ...(q => [q.scrollWidth, q.clientWidth])(document.querySelector('.wh-pop[data-pop=\"types\"]'))]")
        if sw[0] > sw[1] or sw[2] > sw[3] + 1: out.append(f'sideways scroll at 390 px: {sw}')
        ib = ev("() => { const b = document.querySelector('.wh-box').getBoundingClientRect(); return [...document.querySelectorAll('.wh-ctl > *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.left < b.left - 0.5 || r.right > b.right + 0.5); }).length; }")
        if ib: out.append(f'{ib} toolbar item(s) outside the map at 390 px')
        ctx.close()
    return out, errs

MUTANTS = [
    ('the any-row holes repeated on C1-C6 (D7)', "  return !(whTyAny(c) && WH_TY_J6.includes(r));", "  return true;", ('cells',)),
    ('the wrong row lit', "if(itMapPochven(i)) return {r: 'po', name: whName(id)};", "if(itMapPochven(i)) return {r: 'ns', name: whName(id)};", ('lit',)),
    ('a code in another column', "function whTyCol(c){ return WH_TY_COLS.includes(IT_WH_TYPE[c]) ? IT_WH_TYPE[c] : 'oth'; }", "function whTyCol(c){ return WH_TY_COLS.includes(IT_WH_TYPE[c]) && IT_WH_TYPE[c] !== 'ls' ? IT_WH_TYPE[c] : 'oth'; }", ('cells',)),
    ('every hole filled', "function whTyIsStat(c, r){ const st = whTyStat()[c]; return r !== 'any' && !!(st && st.has(r)); }", "function whTyIsStat(c, r){ return true; }", ('cells',)),
    ('no shattered rows (D9)', "  const s = whTySrc(c); if(!(s.includes(r) || s.includes(r + 's'))) return false;", "  const s = whTySrc(c); if(!s.includes(r)) return false;", ('cells',)),
    ('the lit row not following the focus', "function whTyFollow(){ const p = whTyPop(); if(!p || p.hidden) return;", "function whTyFollow(){ return;", ('lit',)),
    ('no lifetime in the details', "  return `<span class=\"wh-note\" data-wh-ty-det><b>${escapeHtml(c)}</b> ${escapeHtml(whTyLab(r)[0])} → ${escapeHtml(itWhDestTxt(c)[0])} · ${escapeHtml(t + whStcLifeTxt(c)",
     "  return `<span class=\"wh-note\" data-wh-ty-det><b>${escapeHtml(c)}</b> ${escapeHtml(whTyLab(r)[0])} → ${escapeHtml(itWhDestTxt(c)[0])} · ${escapeHtml(t + ''", ('tap',)),
    ('From not starting at the focus', "  const r = whTy.pick || fr || 'c1',", "  const r = whTy.pick || 'c1',", ('phone',)),
    ('phone codes under 44 px', ".wh-ty-list button.wh-sc, .wh-ty-list select{min-height:44px;}", ".wh-ty-list select{min-height:44px;}", ('phone',)),
    ('Types not in the toolbar', 'data-wh-pop="types" aria-expanded="false"', 'data-wh-pop="typesx" aria-expanded="false"', ('open',)),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        out, errs = cases(b, HTML)
        for o in out: check(False, o)
        check(not out, 'the Types button and pop-up, every cell against the data, static and wandering, the lit row (C3, HS, Pochven), the details, a phone')
        check(not errs, f'no page errors {errs[:3]}')
        for name, old, new, parts in MUTANTS:
            if PAGE.count(old) != 1: check(False, f'mutant "{name}": its line isn\'t in the page once'); continue
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f:
                f.write(PAGE.replace(old, new)); mp = f.name
            try:
                try: mo, me = cases(b, mp, parts)
                except Exception as e: mo, me = [f'the check stopped: {str(e).splitlines()[0]}'], []
                check(bool(mo) or bool(me), f'mutant "{name}" fails ({(mo or me or ["nothing"])[0][:90]})')
            finally: os.unlink(mp)
        b.close()
    print('FAILURES:', fails)
    sys.exit(1 if fails else 0)
