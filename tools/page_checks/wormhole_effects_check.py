"""The Wormholes tab: a J-space system's effect with its numbers (build queue 062, E1-E3; Project doc roadmap/wormholes-part4-plan.md section 5;
the owner: "we need to add any affects that the hole has", Q12 "Name and numbers (Recommended)"; at the review: "no guessed numbers").

CCP's wormhole systems from the page's own table (INTEL_WH); the numbers from IT_WH_EFF_MOD (tools/gen_wh_table.py); no network. Checks:
  * IT_WH_EFF_MOD against pyfa's copy of CCP's data (PYFA_SRC, the manifest's commit), derived here without the generator's words table: each
    of the 36 beacons "Class 1-6 <effect> Effects" gives the same percent changes (operation 4: (v - 1) x 100; operation 6: v);
  * every effect at every class: whEffLines of a system with that effect and class is the table's row;
  * the System panel: a C1-C6 system's Effect line has one row a line under it (the words and "+58%" / "−29%");
  * a shattered and a Drifter system: with the page's own INTEL_WH.effc (since #72, build 3720952) its beacon's class's numbers; on a table
    without effc (an older page) the effect's name, no numbers, "not in the page's data yet";
  * INTEL_WH.effc (tools/jump_table_update.py): the beacon's own class wins (a shattered system at its beacon's class; a C3 system whose
    beacon says 2 shows class 2); an effc of the wrong length is not used;
  * whEffTxt (the hovers): "Pulsar: Shield HP +58% · …";
  * build queue 093 (Project doc roadmap/wh-effect-colours-plan.md; the owner: "effect values should be green for bufffs and red for debuffs",
    judged from your own ship's side, D1/D2): this check's own table of every line's direction (DIR_LOW / DIR_HIGH, written from the owner's
    rule, not read from the page) covers every line in IT_WH_EFF_MOD and equals the page's WH_EFF_LOW; the System panel's numbers for one
    system of each effect are good (green) when they help and bad (red) when they hurt; the owner's C3 Cataclysmic Variable row by row; the
    computed colours;
  * mutants; no page errors.
"""
import sys, os, re, json, tempfile
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails += 1

def pyfa_rows():   # {letter: {class: sorted percents}} straight from the beacons, no words table
    sys.path.insert(0, os.path.join(REPO, 'tools'))
    from pyfa_sde import types, td, attrs, effs, _en
    L = {'Black Hole': 'b', 'Cataclysmic Variable': 'c', 'Magnetar': 'm', 'Pulsar': 'p', 'Red Giant': 'r', 'Wolf Rayet': 'w'}
    out = {}
    for t, v in types.items():
        m = re.fullmatch(r'Class (\d) (.+) Effects', _en(v.get('typeName')) or '')
        if v.get('groupID') != 920 or not m or m.group(2) not in L: continue
        d = td.get(str(t), {}); vals = {x['attributeID']: x['value'] for x in d.get('dogmaAttributes', [])}; ops = {}
        for e in d.get('dogmaEffects', []):
            for mi in effs[str(e['effectID'])].get('modifierInfo', []): ops[mi['modifyingAttributeID']] = mi['operation']
        res = {}   # the four resonances of one layer are one line: keep one per layer
        rows = []
        for a, op in ops.items():
            nm = attrs[str(a)]['name']; val = vals[a]
            if op == 6:
                layer = 'armor' if nm.startswith('armor') else 'shield'
                if ('r', layer) in res: continue
                res[('r', layer)] = 1; rows.append(int(round(val)))
            else: rows.append(int(round((val - 1) * 100)))
        out.setdefault(L[m.group(2)], {})[m.group(1)] = sorted(rows)
    return out

# 093: the direction of every line, from the owner's rule (D1: your own ship's side; D2: the seven where smaller helps). Not read from the page:
# a line a game update adds or renames fails until someone decides its direction here.
DIR_LOW = {'Inertia (align time)', 'Capacitor recharge time', 'Missile explosion radius', 'Armor damage taken', 'Shield damage taken', 'Signature radius',
           'Overheat damage to modules'}
DIR_HIGH = {'Shield HP', 'Armor HP', 'Ship max speed', 'Targeting range', 'Capacitor capacity', 'Turret, missile, drone and fighter damage',
            'Small turret, light missile and rocket damage', 'Turret and drone tracking', 'Missile velocity', 'Missile explosion velocity',
            'Local armor repair', 'Local shield boost', 'Remote armor repair', 'Remote shield repair', 'Remote capacitor transfer',
            'Neutralizer and nosferatu amount', 'Stasis web strength', 'Target painter strength', 'Smartbomb range', 'Smartbomb and bomb damage',
            'Overheat bonuses'}
def want_cls(w, v): return '' if not v else ('good' if (v > 0) == (w in DIR_HIGH) else 'bad')
# the owner's screenshot, a C3 Cataclysmic Variable (the plan's section 2)
CV3 = [['Capacitor capacity', '+58%', 'good'], ['Capacitor recharge time', '+29%', 'bad'], ['Local armor repair', '−29%', 'bad'],
       ['Local shield boost', '−29%', 'bad'], ['Remote armor repair', '+58%', 'good'], ['Remote shield repair', '+58%', 'good'],
       ['Remote capacitor transfer', '−29%', 'bad']]
ROWSC = "() => { const e = document.querySelector('#whPnSum [data-wh-eff]'); if(!e) return null; const k = [...e.children]; const o = []; for(let i = 0; i + 1 < k.length; i += 2) o.push([k[i].textContent, k[i + 1].textContent, k[i + 1].className, getComputedStyle(k[i + 1]).color]); return o; }"

SEED = """() => { const T = whTable(), pick = (f) => T.ids.find((id, i) => f(i));
  const c3p = pick(i => T.cls[i] === '3' && T.eff[i] === 'p' && /^J\\d{6}$/.test(T.names[i])), sh = pick(i => T.cls[i] === 's' && T.eff[i] !== '-'),
        dr = pick(i => T.cls[i] === 'd' && T.eff[i] !== '-'), none = pick(i => T.cls[i] === '2' && T.eff[i] === '-');
  const t0 = Date.now() - 3600e3; [c3p, sh, dr, none].forEach((id, i) => whSeen(id, t0 + i * 60e3, false)); whSave();
  return {c3p, sh, dr, none}; }"""
OPEN = "(n) => { if(whS.open !== 'sum') whPnSet('sum', true); whSelect(n); }"
ROWS = "() => { const e = document.querySelector('#whPnSum [data-wh-eff]'); if(!e) return null; const k = [...e.children].map(x => x.textContent); const o = []; for(let i = 0; i < k.length; i += 2) o.push([k[i], k[i + 1]]); return o; }"
SETC = """(f) => { const T = whTable(), s = [...T.cls].map((c, i) => f[T.ids[i]] || (/^[1-6]$/.test(c) && T.eff[i] !== '-' ? c : '-')).join(''); INTEL_WH.effc = s; whT = null; whS.pn = {}; whPaint(true); return s.length; }"""

def start(b, html, w, errs, h=900):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h})
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('file:') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + html); pg.evaluate("localStorage.clear()"); pg.reload()
    pg.wait_for_timeout(300); pg.evaluate("switchTab('wh')"); pg.wait_for_timeout(200)
    return ctx, pg

def cases(b, html, parts=('table', 'panel', 'colour', 'none', 'effc')):
    out, errs = [], []
    ctx, pg = start(b, html, 1440, errs); ev = pg.evaluate
    S = ev(SEED)
    if not all(S.values()): out.append(f'the seed needs a C3 Pulsar, a shattered and a Drifter system with an effect, and a C2 without one: {S}')
    if 'table' in parts:
        bad = ev("""() => { const T = whTable(), bad = [];
          for(const [L, e] of Object.entries(IT_WH_EFF_MOD)) for(const c of '123456'){
            const id = T.ids.find((x, i) => T.eff[i] === L && T.cls[i] === c); if(!id) continue;
            const got = JSON.stringify(whEffLines(id)), want = JSON.stringify(e.l.map((w, k) => [w, e.c[c][k]])); if(got !== want) bad.push(L + c + ' ' + got); }
          return bad; }""")
        if bad: out.append(f'whEffLines should be the table\'s row at the system\'s class: {bad[:3]}')
        t = ev("(n) => whEffTxt(n)", S['c3p'])
        if not t.startswith('Pulsar: Shield HP +58% · Armor damage taken +29%') or 'Capacitor recharge time −29%' not in t: out.append(f'whEffTxt for a C3 Pulsar: {t!r}')
        if ev("(n) => whEffTxt(n)", S['none']) != '': out.append('a system with no effect: no effect text')
    if 'panel' in parts:
        ev(OPEN, S['c3p']); pg.wait_for_timeout(120)
        rows = ev(ROWS); want = ev("() => IT_WH_EFF_MOD.p.l.map((w, k) => [w, whEffPct(IT_WH_EFF_MOD.p.c['3'][k])])")
        if rows != want: out.append(f'the panel\'s rows under Effect for a C3 Pulsar: {rows}')
        if not rows or ['Shield HP', '+58%'] not in rows or ['Capacitor recharge time', '−29%'] not in rows: out.append(f'a C3 Pulsar: Shield HP +58%, recharge time −29%: {rows}')
        if ev("() => { const e = document.querySelector('#whPnSum [data-wh-eff]'), p = e && e.previousElementSibling; return !!p && /Effect\\s*Pulsar/.test(p.textContent); }") is not True:
            out.append('the rows sit right under the Effect line')
        ev(OPEN, S['none']); pg.wait_for_timeout(100)
        if ev(ROWS) is not None: out.append('no effect: no rows')
    if 'colour' in parts:
        lines = set(ev("() => Object.values(IT_WH_EFF_MOD).flatMap(e => e.l)"))
        if DIR_LOW & DIR_HIGH or len(DIR_LOW) != 7 or len(DIR_LOW | DIR_HIGH) != 28: out.append('the check\'s own direction table: 7 smaller-is-better and 21 bigger-is-better lines')
        if lines - (DIR_LOW | DIR_HIGH): out.append(f'a line with no direction in this check (decide it with the owner): {sorted(lines - (DIR_LOW | DIR_HIGH))}')
        low = set(ev("() => typeof WH_EFF_LOW === 'undefined' ? [] : [...WH_EFF_LOW]"))
        if low - lines: out.append(f'WH_EFF_LOW names a line IT_WH_EFF_MOD doesn\'t have: {sorted(low - lines)}')
        if low != DIR_LOW: out.append(f'WH_EFF_LOW should be the owner\'s seven smaller-is-better lines: missing {sorted(DIR_LOW - low)}, extra {sorted(low - DIR_LOW)}')
        ids = ev("""() => { const T = whTable(), out = {}; for(const L of Object.keys(IT_WH_EFF_MOD)){ const id = T.ids.find((x, i) => T.eff[i] === L && whEffCls(x) === '3' && /^J\\d{6}$/.test(T.names[i])); if(id) out[L] = id; }
          const t0 = Date.now() - 1800e3; Object.values(out).forEach((id, i) => whSeen(id, t0 + i * 60e3, false)); whSave(); return out; }""")
        if sorted(ids) != sorted(ev("Object.keys(IT_WH_EFF_MOD)")): out.append(f'a C3 system of each effect for the colour case: {ids}')
        good = bad = None
        for L, n in sorted(ids.items()):
            ev(OPEN, n); pg.wait_for_timeout(100)
            rows = ev(ROWSC) or []
            want = [[w, ev("(v) => whEffPct(v)", v), want_cls(w, v)] for w, v in ev("(n) => whEffLines(n)", n)]
            got = [r[:3] for r in rows]
            if not rows or got != want: out.append(f'{L}: each number green when it helps your ship, red when it hurts: {got} (want {want})')
            for r in rows:
                if r[2] == 'good' and good is None: good = r[3]
                if r[2] == 'bad' and bad is None: bad = r[3]
            if L == 'c' and got != CV3: out.append(f'the owner\'s C3 Cataclysmic Variable: {got}')
        if good != 'rgb(63, 185, 80)': out.append(f'a good number is --it-clear, rgb(63, 185, 80): {good}')
        if bad != 'rgb(240, 139, 126)': out.append(f'a bad number is #f08b7e, rgb(240, 139, 126): {bad}')
    if 'none' in parts:
        # 063: the page's INTEL_WH has effc since the Jump table data pull request of build 3720952 (#72): with it, a shattered or Drifter
        # system shows its beacon's own class's numbers (CCP's data, nothing guessed); a table without it (an older page) shows the name alone
        real = ev("""(ks) => { const T = whTable(); if(!T.effc) return null; return ks.map(n => { const i = T.at.get(n), c = T.effc[i], e = IT_WH_EFF_MOD[T.eff[i]];
          return [c, JSON.stringify(whEffLines(n).map(x => x[1])), /^[1-6]$/.test(c) && e && e.c[c] ? JSON.stringify(e.c[c]) : '[]']; }); }""", [S['sh'], S['dr']])
        if real is not None:
            for k, (c, got, want) in zip(('sh', 'dr'), real):
                if got != want: out.append(f'{k}: the page\'s own effc ({c!r}): the beacon\'s class sets the numbers: {got} (want {want})')
        ev("() => { window.__effc = INTEL_WH.effc; delete INTEL_WH.effc; whT = null; whS.pn = {}; }")   # an older table: no effc yet
        for k in ('sh', 'dr'):
            ev(OPEN, S[k]); pg.wait_for_timeout(100)
            rows = ev(ROWS)
            if ev("(n) => whEffLines(n).length", S[k]) or not rows or rows[0][0] != 'Its numbers' or 'not in the page’s data yet' not in rows[0][1]:
                out.append(f'{k}: the name, no numbers until INTEL_WH.effc (the owner: "no guessed numbers"): {rows}')
            if ev("(n) => whEffTxt(n) === whEff(n) && !!whEff(n)", S[k]) is not True: out.append(f'{k}: the hover text is the name alone')
        ev("() => { if(window.__effc !== undefined) INTEL_WH.effc = window.__effc; whT = null; whS.pn = {}; }")
    if 'effc' in parts:
        n = ev(SETC, {str(S['sh']): '6', str(S['c3p']): '2'})
        if n != ev("whTable().ids.length"): out.append('the made-up effc should be one character a system')
        if ev("(n) => JSON.stringify(whEffLines(n).map(x => x[1]))", S['sh']) != ev("(n) => { const T = whTable(); return JSON.stringify(IT_WH_EFF_MOD[T.eff[T.at.get(n)]].c['6']); }", S['sh']):
            out.append('a shattered system with effc: its beacon\'s class (6) sets the numbers')
        if ev("(n) => JSON.stringify(whEffLines(n).map(x => x[1]))", S['c3p']) != json.dumps(ev("IT_WH_EFF_MOD.p.c['2']"), separators=(',', ':')):
            out.append('effc wins over the system\'s class (a C3 whose beacon says 2)')
        if ev("(n) => whEffLines(n).length", S['dr']) != 0: out.append('effc "-" for a system: no numbers')
        ev("() => { INTEL_WH.effc = INTEL_WH.effc.slice(1); whT = null; }")
        if ev("(n) => JSON.stringify(whEffLines(n).map(x => x[1]))", S['c3p']) != json.dumps(ev("IT_WH_EFF_MOD.p.c['3']"), separators=(',', ':')) or ev("(n) => whEffLines(n).length", S['sh']):
            out.append('an effc of the wrong length is not used (back to the class, none for shattered)')
    ctx.close()
    return out, errs

MUTANTS = [
    ('the strength from the system\'s class with effc', "  if(T.effc) return /^[1-6]$/.test(T.effc[i]) ? T.effc[i] : null;\n", "", ('effc',)),
    ('a guess for shattered systems', "  return /^[1-6]$/.test(T.cls[i]) ? T.cls[i] : null;\n}", "  return /^[1-6]$/.test(T.cls[i]) ? T.cls[i] : '6';\n}", ('none',)),
    ('the sign turned', "return `${v > 0 ? '+' : v < 0 ? '−' : ''}${Math.abs(v)}%`;", "return `${v > 0 ? '−' : v < 0 ? '+' : ''}${Math.abs(v)}%`;", ('panel',)),
    ('093: a word dropped from WH_EFF_LOW', "'Armor damage taken', 'Shield damage taken', 'Signature radius', 'Overheat", "'Armor damage taken', 'Shield damage taken', 'Overheat", ('colour',)),
    ('093: good and bad swapped', "(v > 0) !== WH_EFF_LOW.has(w) ? 'good' : 'bad'", "(v > 0) !== WH_EFF_LOW.has(w) ? 'bad' : 'good'", ('colour',)),
    ('093: the red number\'s colour removed', " .wh-kv > b.bad{color:#f08b7e;}", "", ('colour',)),
    ('no rows under Effect', "<b>${escapeHtml(eff || 'none')}</b></div>${whEffKvHtml(n)}`", "<b>${escapeHtml(eff || 'none')}</b></div>`", ('panel',)),
]

if __name__ == '__main__':
    if not os.environ.get('PYFA_SRC'): check(False, 'PYFA_SRC is needed (a pyfa checkout at the manifest\'s commit)')
    else:
        page = re.search(r'const IT_WH_EFF_MOD = (\{.*?\}\}\});', PAGE)
        tab = json.loads(page.group(1)) if page else {}
        derived = pyfa_rows()
        mine = {L: {c: sorted(v) for c, v in e['c'].items()} for L, e in tab.items()}
        check(sum(len(v) for v in derived.values()) == 36 and mine == derived, f'IT_WH_EFF_MOD matches the 36 beacons in pyfa\'s copy of CCP\'s data ({sum(len(v) for v in derived.values())} read)')
    with sync_playwright() as p:
        b = p.chromium.launch()
        out, errs = cases(b, HTML)
        for o in out: check(False, o)
        check(not out, 'Effects: every effect at every class, the panel\'s rows, green / red by the owner\'s rule, shattered and Drifter without numbers, effc')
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
