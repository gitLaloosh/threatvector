"""The Mass panel's Cheat Sheet tab and the hole types lit by your location (build queue 136; roadmap/mass-cheat-sheet-plan.md, mockup
`Claude outputs/mass_plan_mockup.html`; the owner: "just present the user w/ the cheat sheet for the connection type they choose").

  * the numbers, in plain Python, read from the page (HM_SHEET, HM_PASS): on a fresh hole nobody is stuck, in random orders with 1 to 6 ships and at the
    worst masses a hole and every single jump may have; the start never reads "less than 50%" before its last jump; every percentage within 2 points;
    D845 crits every time. Change a count there and this says what the percentages are (roadmap/mass-cheat-sheet-mockup/one_pass_check.py: the exact proof);
  * at 1440, 390 and 360 px: the sheet of every total mass, its counts and words, 44 px and no sideways scroll on a phone, the phone's sheet over the
    page under its top line; K162, an unknown code, a hole that regains mass, 750,000 t and a hole no battleship fits;
  * One pass shown for exactly the masses in HM_PASS, off at first, kept when another type is picked; offered only where it
    crits in fewer jumps or closes more often than the normal list (the owner, on an X877: "the same number of jumps but less efficient/reliable");
  * New Run's setup and an open run unchanged by the sheet; its button (Fresh; the connection kept only when it has that type; an open run only shown);
    the sheet follows New Run's type when that changes; Mass in a connection's menu always opens New Run; the arrow keys go through the three tabs;
  * the types list for a C2, a highsec system, with a connection picked (a K162; no type) and with nothing mapped, worked out here from the data blocks;
    it follows the system in focus; Show all is off at first in both tabs and one switch for both: off, only the possible types and none faded; mutants; no page errors.
"""
import sys, os, re, json, random, tempfile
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

# ---- the numbers (thousands of t): a battleship 200 cold, 300 hot, each within 5; a hole within 10% of its type
C, H, T = 200, 300, 5
def leg(R, M, c, h, nc, nh, k, goal, start, rnd):
    """a set of jumps by k ships in a random order, by the sheet's rules -> (what happened, what's left)"""
    n = nc + nh; trips = n // 2; outs = out = j = 0; early = False
    while j < n:
        low = R < .1 * M; can = outs < trips and out < k and not low and not (start and early)
        if not can and not out: return ('crit' if low else 'early'), R
        go = can and (not out or rnd.random() < .5); last = j == n - 1
        hot = rnd.random() * (nh + nc) < nh
        if nh and not nc: hot = True
        elif nc and not nh: hot = False
        elif not last and start and not hot and nc == 1: hot = True      # the start's last one in goes cold
        elif not last and not start and hot and nh == 1: hot = False     # a roll keeps a hot one for the last in
        if not go and low: hot = goal == 'roll' and out == 1             # less than 10%: in cold, to roll the last one hot
        R -= h if hot else c
        if hot and nh: nh -= 1
        elif not hot and nc: nc -= 1
        elif hot: nc -= 1
        else: nh -= 1
        out += 1 if go else -1; outs += go; j += 1
        if R <= 0: return ('stuck' if out else 'closed'), 0
        if start and j < n and R < .5 * M: early = True
    return ('early' if early else 'crit' if R < .1 * M else 'open'), R
def edges(rnd, n):   # n ships' cold and hot masses: 4 runs in 10 with every ship at the same edge of its tolerance
    a, b = rnd.choice((-T, T)), rnd.choice((-T, T)); e = rnd.random() < .4
    return [C + (a if e else rnd.uniform(-T, T)) for _ in range(n)], [H + (b if e else rnd.uniform(-T, T)) for _ in range(n)]
def worst(g, start, plan, side, goal, one):   # the least left while anyone is still out, each jump at its own worst
    least = 1e9
    for i in range(401):
        M = g * (.9 + .2 * i / 400)
        for ds in (-T, 0, T):
            R0 = M - start[0] * (H + ds) - start[1] * (C + ds)
            if R0 <= 0 or (R0 < .5 * M) != (side == 'yes'): continue
            orders = [['c'] * plan[1] + ['h'] * plan[0]] + ([] if one else [['h'] * plan[0] + ['c'] * plan[1]])
            for o in orders:
                if goal == 'roll' and 'h' in o: o.remove('h'); o.append('h')
                for b in (T, -T):
                    R = R0
                    for x in o[:-1]: R -= (C if R < .1 * M or x == 'c' else H) + b; least = min(least, R)
    return least
def one_pass(g, n, e, goal, rnd):
    M = g * rnd.uniform(.9, 1.1); R = M; c, h = edges(rnd, n); oh = e['start'][0]
    for i in range(n):
        R -= h[i] if i >= n - oh else c[i]
        if R <= 0: return None, 'stuck'
        if i < n - 1 and R < .5 * M: return None, 'early'
    side = 'yes' if R < .5 * M else 'no'; ih = e[goal][side][0]
    for i in range(n):
        last = i == n - 1; hot = (last and goal == 'roll') if R < .1 * M else i >= n - ih
        R -= h[i] if hot else c[i]
        if R <= 0: return side, 'closed' if last else 'stuck'
    return side, 'crit' if R < .1 * M else 'open'
def numbers(sheet, passes, n=16000):
    out, rnd = [], random.Random(136)
    def judge(name, q, goal, got):
        for side in ('yes', 'no'):
            t = got[side]; tot = max(1, sum(t.values())); pc = lambda k: 100 * t.get(k, 0) / tot; w = q[goal][side]
            if goal == 'roll' and abs(pc('closed') - w[2]) > 2: out.append(f'{name} {goal} {side}: closes {pc("closed"):.1f}%, the sheet says {w[2]}%')
            if goal == 'crit' and (abs(pc('crit') - w[2]) > 2 or abs(pc('closed') - w[3]) > 2): out.append(f'{name} {goal} {side}: crits {pc("crit"):.1f}%, closes {pc("closed"):.1f}%; the sheet says {w[2]}% and {w[3]}%')
            if goal == 'roll' and pc('open') > 2: out.append(f'{name} roll {side}: {pc("open"):.1f}% end above 10%, where "else HIC" isn\'t enough')
    lines = [(m, None, e) for m, e in sheet.items() if 'roll' in e] + [(m, k, e) for m, L in passes.items() for k, e in L.items()]
    for m, k, e in lines:
        n0 = sheet[m]   # One pass must gain something: closing more often to roll (fewer battleship jumps there only means more for the HIC), or fewer jumps to crit; the normal D845 list has no roll
        if k and 'roll' in n0 and not any(2 * int(k) < sum(n0['start']) + sum(n0['crit'][s][:2]) or e['roll'][s][2] > n0['roll'][s][2] + 2 for s in ('yes', 'no')):
            out.append(f'{int(m):,} t, one pass, {k} ships: no fewer jumps to crit than the normal list, and it closes no more often')
        g = int(m) // 1000; name = f'{int(m):,} t' + (f', one pass, {k} ships' if k else ''); s = e['start']
        if (sum(s) % 2 and not k) or (k and sum(s) != int(k)): out.append(f'{name}: the start is {s}')
        first = (s[0] - 1 if k else s[0], s[1] if k else s[1] - 1)   # one pass goes cold first, so its last out is hot
        if .9 * g - first[0] * (H + T) - first[1] * (C + T) < .5 * .9 * g: out.append(f'{name}: a fresh hole can say less than 50% before the start is done')
        for goal in ('roll', 'crit'):
            got = {'yes': {}, 'no': {}}
            for side in ('yes', 'no'):
                q = e[goal][side]
                if (sum(q[:2]) % 2 and not k) or (k and sum(q[:2]) != int(k)): out.append(f'{name} {goal} {side}: {q[0]} hot, {q[1]} cold can\'t bring everyone home')
                w = worst(g, s, q[:2], side, goal, bool(k))
                if w <= 0: out.append(f'{name} {goal} {side}: at the worst masses someone gets stuck ({w:.0f}k t left)')
            for _ in range(n):
                if k: side, r = one_pass(g, int(k), e, goal, rnd)
                else:
                    ships = rnd.randint(1, 6); M = g * rnd.uniform(.9, 1.1); (c,), (h,) = edges(rnd, 1)
                    r, R = leg(M, M, c, h, s[1], s[0], ships, goal, True, rnd); side = 'yes' if R < .5 * M else 'no'
                    if r == 'open': r, R = leg(R, M, c, h, e[goal][side][1], e[goal][side][0], ships, goal, False, rnd)
                if r in ('stuck', 'early'): out.append(f'{name} {goal}: a fresh hole ended {r}'); break
                got[side][r] = got[side].get(r, 0) + 1
            else: judge(name, e, goal, got)
    for m, e in sheet.items():   # D845: only hot jumps, then cold round trips until less than 10%
        if 'roll' in e: continue
        g, sh = int(m) // 1000, e['start'][0]
        if e['start'][1] or sh % 2 or .9 * g - 6 * (H + T) < .5 * .9 * g: out.append(f'{int(m):,} t: the start {e["start"]}, or less than 50% in its first 6 jumps')
        for i in range(401):
            for b in (-T, 0, T):
                M = g * (.9 + .2 * i / 400); R = M - (sh - 1) * (H + b); low = R; R -= H + b; trips = 0
                while R >= .1 * M and trips < 9: low = min(low, R - C - b); R -= 2 * (C + b); trips += 1
                if low <= 0 or R <= 0 or trips > 4: out.append(f'{int(m):,} t: {low:.0f}k t left while someone is out, {R:.0f}k at the end, {trips} more trips'); return out
    return out

# ---- what the types list should hold, from the data blocks alone
CLS_KEY = {'1': 'c1', '2': 'c2', '3': 'c3', '4': 'c4', '5': 'c5', '6': 'c6', 's': 'c13', 't': 'th', 'd': 'dr'}
def data(src):
    types = json.loads(re.search(r'const IT_WH_TYPE = (\{.*?\});', src).group(1)); life = json.loads(re.search(r'const IT_WH_LIFE = (\{.*?\});', src).group(1))
    F, _ = page_from(src); W, ids, _, S, _ = page_parts(src); stat, by, cls = {}, {}, {}
    for i, codes in enumerate(decode(S)):
        k = CLS_KEY.get(W['cls'][i]); by[ids[i]] = list(codes); cls[ids[i]] = k or ''
        for c in codes: stat.setdefault(c, set()).add(k)
    return {'type': types, 'life': life, 'from': {c: v.split(' ') for c, v in F['from'].items()}, 'by': by, 'cls': cls, 'stat': stat}
def want_types(D, r, mine, fr='', theirs=(), k162=False, need=305000, all_on=False):
    """[(code, 'out' or 'in', filled, faded)] of the list"""
    has = lambda c, x: x in D['from'].get(c, []) or x + 's' in D['from'].get(c, [])
    how = lambda c, x, own: (c in own, bool(own) and c not in own and x in D['stat'].get(c, ()))
    fit = [c for c, L in D['life'].items() if L[2] >= need and not L[3]]; o, i = {}, {}
    for c in fit:
        if r and not k162 and has(c, r) and (not fr or D['type'][c] == fr): o[c] = how(c, r, mine)
        if r and D['type'][c] == r and (not fr or has(c, fr)): i[c] = how(c, fr, theirs)
    if not all_on: return sorted([(c, 'out', *v) for c, v in o.items() if not v[1]] + [(c, 'in', *v) for c, v in i.items() if not v[1]])
    L = []   # each code once: a type that can be both (from a class to the same class) by the likelier way: a static, then a wandering one, then "not this one"
    for c in fit:
        ways = sorted([(0 if v[0] else 2 if v[1] else 1, n, w, *v) for n, (w, d) in enumerate((('out', o), ('in', i))) if c in d for v in [d[c]]])
        L.append((c, *ways[0][2:]) if ways else (c, 'out', False, bool(r)))
    return sorted(L)
LIST = """() => [...document.querySelectorAll('.hm-pop [data-hm-tp]')].map(b => { const s = getComputedStyle(b).backgroundColor;
  const fill = !(s === 'transparent' || s === 'rgba(0, 0, 0, 0)');   // 141: filled means picked, nothing else; a static says so
  return [b.dataset.hmTp + (fill === (b.getAttribute('aria-pressed') === 'true') ? '' : ' filled wrongly'), b.textContent.includes('←') ? 'in' : 'out', !!b.querySelector('i'), +getComputedStyle(b).opacity < 1]; }).sort((a, b) => a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : a[1] < b[1] ? -1 : 1)"""
SEED = """() => { const T = whTable(), g = itGraphGet(), J = (k, n) => { let s = 0; for(let i = 0; i < T.ids.length; i++) if(WH_CLS_KEY[T.cls[i]] === k && /^J\\d{6}$/.test(T.names[i]) && s++ === n) return T.ids[i]; };
  const p = {c2: J('c2', 60), c5: J('c5', 90), y5: T.ids.find((i, n) => WH_CLS_KEY[T.cls[n]] === 'c5' && !whStcOf(i).codes.includes('H296')), h5: T.ids.find((i, n) => WH_CLS_KEY[T.cls[n]] === 'c5' && whStcOf(i).codes.includes('H296')), c3: J('c3', 30), hs: g.ids.find((id, i) => !itMapPochven(i) && itMapSecT(i) >= 5)}, t0 = Date.now() - 3600e3;
  whSeen(p.c2, t0, false); for(const id of [p.hs, p.c5, p.c3, p.y5, p.h5]) whAddSys(id); whAddLink(p.y5, p.h5); const L = {hs: whAddLink(p.c2, p.hs), c5: whAddLink(p.c2, p.c5), c3: whAddLink(p.c2, p.c3)};
  whEndSet(L.hs, p.c2, 'ABC-123', 'B274'); whEndSet(L.c3, p.c2, 'KKK-162', 'K162'); whEndSet(L.c5, p.c2, 'DEF-456', ''); whSave(); whEndSave(); whState().drawKey = ''; whSelect(p.c2); whPaint(true); return p; }"""
BODY = "() => { const p = document.querySelector('.hm-pop'); return p.innerText.replace(/\\s+/g, ' '); }"
SMALL = """() => [...document.querySelectorAll('.hm-pop button, .hm-pop input:not([role=switch]), .hm-pop .hm-q1 label, .hm-pop .hm-tph label')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.height < 43.5; }).map(e => e.textContent.trim().slice(0, 20) || e.className)"""
WIDE = "() => { const p = document.querySelector('.hm-pop'); return Math.max(document.documentElement.scrollWidth - innerWidth, p.scrollWidth - p.clientWidth, ...[...p.querySelectorAll('.hm-qs *, .hm-tp *')].map(e => Math.round(e.getBoundingClientRect().right - p.getBoundingClientRect().right))); }"
RUN = "() => { const H = hmState(); return JSON.stringify([H.ty, H.st, H.goal, H.ships, H.link && whLinkKey(H.link.a, H.link.b), !!H.pl, H.run && H.run.log.length]); }"
def start(b, html, w, errs, h=900):
    t = w < 600; ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h}, has_touch=t, is_mobile=t)
    ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('file:') else r.continue_())
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + html); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(300); pg.evaluate("switchTab('wh')"); pg.wait_for_timeout(200)
    return ctx, pg
def opened(pg, sheet=True):
    pg.click('[data-wh-pop="mass"]'); pg.wait_for_timeout(150)
    pg.click(f'[data-hm-tab="{"sheet" if sheet else "run"}"]'); pg.wait_for_timeout(100)
def typed(pg, c):
    f = pg.locator('.hm-pop [data-hm-qt]'); f.fill(c); f.dispatch_event('change'); pg.wait_for_timeout(80)
def pick_link(pg, a, o):
    pg.select_option('.hm-pop [data-hm="link"]', pg.evaluate("([a, o]) => whLinkKey(a, o)", [a, o])); pg.wait_for_timeout(120)

def cases(b, html, parts=('numbers', 'scenes', 'pass', 'keep', 'types', 'phone')):
    out, errs = [], []; D = data(open(html, encoding='utf-8').read())
    ctx, pg = start(b, html, 1440, errs); ev = pg.evaluate; Q, P, J = ev("() => [HM_SHEET, HM_PASS, HM_SHEET_J]")
    if 'numbers' in parts: out += numbers(Q, P)
    code = lambda m: next(c for c in sorted(D['life']) if D['life'][c][1] == int(m) and D['life'][c][2] >= J and not D['life'][c][3])
    say = lambda q: ' '.join(f'{n} {w}' for n, w in zip(q, ('hot', 'cold')) if n)
    def goal(e, g, k):
        q = e[g][k]; pc = lambda v: 'every time' if v == 100 else f'{v}%'
        return f'To {g} {say(q)} ' + (f'Crits {pc(q[2])}' + (f', closes {q[3]}%' if q[3] else '') if g == 'crit' else 'Crits, then HIC' if not q[2] else f'Closes {pc(q[2])}' + ('' if q[2] == 100 else ', else HIC'))
    def scene(m, w, k=None):   # the sheet of a total mass, against the constants
        e = P[m][k] if k else Q[m]; t = ev(BODY); where = f'{w} px, {int(m):,} t' + (f', one pass {k}' if k else '')
        want = [f'{code(m)} →', f'{int(m):,} t', (f'Fresh hole: all {k} out ' if k else 'Fresh hole: start with ') + say(e['start'])]
        if 'roll' in e: want += [f'{h} ' + ' '.join(goal(e, g, s) for g in ('roll', 'crit')) for h, s in (('Less than 50%', 'yes'), ('More than 50%', 'no'))] + ['Still less than 50%? Use New Run.']
        else: want += ['Then one ship out and in cold, until it says less than 10%', 'in the first 6 jumps', 'usually in 2 to 4 trips']
        want += ['Coming in: cold first, hot last.'] if k else ['To roll, the last one in always goes hot.', 'Jumps, not trips']
        want += ['Less than 10%: ' + ('the rest come in cold' if k else 'nobody else goes out'), 'out with ZPMEs on, in hot, again until it’s gone', '200,000 t cold, 300,000 t hot', 'Different ships or a used hole: New Run']
        miss = [x for x in want if x not in t]
        if miss: out.append(f'{where}: not on the sheet: {miss[:2]} in {t[:260]!r}')
        if ev(WIDE) > 0: out.append(f'{where}: something runs past the panel\'s right edge by {ev(WIDE)} px')
        if w < 600 and ev(SMALL): out.append(f'{where}: under 44 px: {ev(SMALL)}')
    ids = None
    if 'types' in parts:   # nothing mapped yet: no class to go by
        opened(pg)
        if 'isn’t known, so no types can be picked out' not in ev(BODY): out.append('nothing mapped: the types list should say the class isn\'t known')
        if ev(LIST): out.append('nothing mapped, Show all off: no types')
        pg.click('.hm-pop [data-hm-tpa]'); pg.wait_for_timeout(80)
        if [tuple(x) for x in ev(LIST)] != want_types(D, '', [], all_on=True): out.append('nothing mapped: every type a battleship fits, none faded')
        ev("() => whPopClose()")
    ids = ev(SEED); pg.wait_for_timeout(150)
    if 'scenes' in parts:
        opened(pg)
        for m in Q: typed(pg, code(m)); scene(m, 1440)
        small = next(c for c in sorted(D['life']) if D['life'][c][1] == 750000 and D['life'][c][2] >= J and not D['life'][c][3]); tight = next(c for c in sorted(D['life']) if D['life'][c][2] < J and not D['life'][c][3]); reg = next(c for c in sorted(D['life']) if D['life'][c][3])
        for c, w, go in (('K162', 'K162 is the exit side', 0), ('Q9Z9', '“Q9Z9” isn’t a wormhole type the page knows.', 0), (reg, f'{reg} regains its mass', 0), (small, f'{small} is too small to do safely by a fixed list. Use New Run.', 1), (tight, f'A battleship doesn’t fit through {tight}.', 1)):
            typed(pg, c); t = ev(BODY)
            if w not in t or 'Fresh hole' in t or pg.locator('.hm-pop [data-hm="sheetgo"]').count() != go: out.append(f'{c}: should say {w!r}, with{"" if go else "out"} a New Run button: {t[-160:]!r}')
        heavy = {str(L[1]) for L in D['life'].values() if L[2] >= J and not L[3]} - {'750000'}
        if heavy != set(Q): out.append(f'the masses a battleship fits are {sorted(heavy)}, the sheet has {sorted(Q)}')
        ev("() => whPopClose()")
    if 'pass' in parts:
        if sorted((m, *P[m]) for m in P) != [('3000000', '5'), ('5000000', '9')]: out.append(f'One pass is for 5 ships on 3,000,000 t and 9 on 5,000,000 t: {[(m, *P[m]) for m in P]}')
        opened(pg); sw = pg.locator('.hm-pop [data-hm-qo]')
        typed(pg, 'X877')
        if pg.locator('.hm-pop [data-hm-qo]').count() or 'X877 →' not in ev(BODY): out.append('an X877 should have no One pass')
        for m in Q:
            typed(pg, code(m))
            if sw.count() != (m in P): out.append(f'{int(m):,} t: One pass {"shown" if sw.count() else "missing"}')
            elif sw.count() and sw.is_checked(): out.append('One pass should be off at first')
        m = list(P)[0]; typed(pg, code(m)); sw.click(); pg.wait_for_timeout(100); ks = list(P[m])
        if not sw.is_checked() or not ev("() => document.activeElement.matches('[data-hm-qo]')"): out.append('One pass: a press turns it on and keeps the focus')
        if ev("() => getComputedStyle(document.querySelector('.hm-q1')).borderTopColor") != ev("() => { const e = document.createElement('i'); e.style.color = 'var(--cyan)'; document.body.append(e); const c = getComputedStyle(e).color; e.remove(); return c; }"): out.append('One pass on: a cyan border')
        for k in ks: scene(m, 1440, k)
        if ev("() => hmState().qo") and 'Everyone goes once. Rolling takes about as many jumps as the normal list, counting the HIC’s.' not in ev(BODY): out.append('One pass on 3,000,000 t should say what it costs')
        typed(pg, code(next((x for x in Q if x not in P), list(Q)[0]))); typed(pg, code(m))
        if not sw.is_checked(): out.append('One pass should stay on after another type')
        for x in P:
            typed(pg, code(x)); k = list(P[x])[0]; scene(x, 1440, k)
        ev("() => { hmState().qo = false; whPopClose(); }")
    if 'keep' in parts:
        opened(pg, False); ev("() => { hmState().qf = undefined; }"); pick_link(pg, ids['c2'], ids['hs']); before = ev(RUN); pg.click('[data-hm-tab="sheet"]'); pg.wait_for_timeout(80); val = lambda: ev("() => document.querySelector('.hm-pop [data-hm-qt]').value")
        if val() != 'B274': out.append(f'the sheet should take New Run\'s type: {val()!r}')
        typed(pg, 'H900'); pg.click('[data-hm-tab="run"]'); pg.wait_for_timeout(80)
        if ev(RUN) != before: out.append(f'the sheet\'s type changed New Run: {before} -> {ev(RUN)}')
        pg.click('[data-hm-tab="sheet"]'); pg.wait_for_timeout(80)
        if val() != 'H900': out.append(f'a type picked on the sheet should stay: {val()!r}')
        # New Run's type changes: the sheet follows, once
        pg.click('[data-hm-tab="run"]'); pg.wait_for_timeout(80); ev("() => { const H = hmState(); H.link = null; H.ty = 'D364'; hmPaint(); }"); pg.click('[data-hm-tab="sheet"]'); pg.wait_for_timeout(80)
        if val() != 'D364': out.append(f'the sheet should follow New Run\'s new type: {val()!r}')
        # the button: another type is a hole typed in, fresh; the connection's own type keeps the connection
        typed(pg, 'H900'); pg.click('.hm-pop [data-hm="sheetgo"]'); pg.wait_for_timeout(120); s = ev("() => { const H = hmState(); return [H.tab, H.ty, H.st, !!H.link, document.querySelector('.hm-pop [data-hm=\"ty\"]') && document.querySelector('.hm-pop [data-hm=\"ty\"]').value]; }")
        if s != ['run', 'H900', 'fresh', False, 'H900']: out.append(f'the New Run button with another type: {s}')
        pick_link(pg, ids['c2'], ids['hs']); ev("() => { hmState().st = 'critical'; hmPaint(); }"); pg.click('[data-hm-tab="sheet"]'); pg.wait_for_timeout(80); pg.click('.hm-pop [data-hm="sheetgo"]'); pg.wait_for_timeout(120); s = ev("() => { const H = hmState(); return [H.tab, H.ty, H.st, !!H.link]; }")
        if s != ['run', 'B274', 'critical', True]: out.append(f'the New Run button with the connection\'s own type should keep it and its less than 10%: {s}')
        # an open run: shown, nothing changed
        ev("""() => { const H = hmState(), S = [{n: 0, i: 0, name: 'Made-up', lab: 'Made-up', fin: false, modes: [{k: 'hot', lab: 'MWD on', m: 300000}, {k: 'cold', lab: 'prop off', m: 200000}]}]; H.pl = hmNew(H, S); hmPaint(); }"""); r0 = ev(RUN)
        pg.click('[data-hm-tab="sheet"]'); pg.wait_for_timeout(80); typed(pg, 'H296'); pg.click('.hm-pop [data-hm="sheetgo"]'); pg.wait_for_timeout(120)
        if ev(RUN) != r0 or ev("() => hmState().tab") != 'run' or ev("() => document.querySelector('[data-hm-tab=run]').textContent") != 'This Run': out.append(f'the New Run button with a run open should only show it: {r0} -> {ev(RUN)}')
        ev("() => { hmState().pl = null; hmPaint(); }")
        # a redraw from elsewhere (a wait over, a ship's mass in) leaves a type being typed alone; Enter then takes it
        pg.click('[data-hm-tab="sheet"]'); pg.wait_for_timeout(80); f = pg.locator('.hm-pop [data-hm-qt]'); f.fill('D8'); ev("() => hmPaint()"); pg.keyboard.press('End'); pg.keyboard.type('45'); ev("() => hmPaint()"); pg.keyboard.press('Enter'); pg.wait_for_timeout(120)
        if val() != 'D845' or 'D845 → HS' not in ev(BODY): out.append(f'a redraw while a type is typed: the box holds {val()!r}')
        # a press straight after typing, no Enter: the type is taken and the press works
        for what, sel, ok in (('One pass', '.hm-q1 label', "() => hmState().qo === true"), ('the types list', '[data-hm-tpx]', "() => document.querySelector('[data-hm-tpx]').getAttribute('aria-expanded') === 'true'"), ('New Run', '[data-hm-tab="run"]', "() => hmState().tab === 'run'")):
            typed(pg, 'D845'); f.fill(''); f.press_sequentially('H900'); pg.click(sel); pg.wait_for_timeout(120)
            if ev("() => document.activeElement === document.body"): out.append(f'typing, then a press on {what}: the focus is lost')
            if not ev(ok) or ev("() => hmState().qt") != 'H900': out.append(f'typing H900, then a press on {what}: the press was lost, or the type ({ev("() => hmState().qt")!r})')
        typed_ = pg.click('[data-hm-tab="sheet"]'); typed(pg, 'D845'); f.fill('H900'); pg.click('.hm-pop .hm-head, .hm-pop b >> nth=0'); pg.wait_for_timeout(120); ev("() => { hmState().qo = false; }")
        if 'H900 → C5' not in ev(BODY): out.append('typing H900, then a press beside it: the sheet should show it')
        pg.click('[data-hm-tab="run"]'); pg.wait_for_timeout(80)
        # the keys: through all three and round
        pg.focus('[data-hm-tab="run"]'); seen = []
        for k in ('ArrowRight', 'ArrowRight', 'ArrowRight', 'ArrowLeft', 'ArrowLeft'): pg.keyboard.press(k); pg.wait_for_timeout(80); seen.append(ev("() => [hmState().tab, document.activeElement.dataset.hmTab]"))
        if seen != [[x, x] for x in ('sheet', 'saved', 'run', 'saved', 'sheet')]: out.append(f'the arrow keys through the tabs: {seen}')
        # Mass in a connection's menu, the sheet left open: New Run on that hole
        ev("(o) => { whPopClose(); whS.hmWant = whLinkOf(whFocus(), o); whPop('mass'); }", ids['c5']); pg.wait_for_timeout(120); s = ev("(o) => { const H = hmState(); return [H.tab, !!H.link && whLinkKey(H.link.a, H.link.b) === whLinkKey(whFocus(), o)]; }", ids['c5'])
        if s == ['run', True]:   # and the sheet leaves the type picked before for that hole's
            ev("(o) => { whPopClose(); whS.hmWant = whLinkOf(whFocus(), o); whPop('mass'); }", ids['hs']); typed_ = ev("() => { hmState().tab = 'sheet'; hmPaint(); const v = document.querySelector('.hm-pop [data-hm-qt]').value; hmState().qt = 'H900'; return v; }")
            ev("(o) => { whPopClose(); whS.hmWant = whLinkOf(whFocus(), o); whPop('mass'); hmState().tab = 'sheet'; hmPaint(); }", ids['hs'])
            if [typed_, val()] != ['B274', 'B274']: out.append(f'after a connection\'s menu › Mass the sheet should show that hole\'s type: {typed_!r}, {val()!r}')
        if s != ['run', True]: out.append(f'a connection\'s menu › Mass should open New Run on it: {s}')
        ev("() => { hmState().link = null; hmState().ty = ''; whPopClose(); }")
    if 'types' in parts:
        A, mine = ids['c2'], D['by'][ids['c2']]; got = lambda: [tuple(x) for x in ev(LIST)]
        def same(t, want):
            g = got()
            if g != want: out.append(f'{t}: {len(g)} types shown, {len(want)} expected, e.g. {[x for x in set(g) ^ set(want)][:4]}')
        opened(pg); clear = "() => { const H = hmState(); H.link = null; H.ty = ''; H.tpAll = undefined; H.tpOpen = undefined; hmPaint(); }"; ev(clear)   # opening picks a connection
        tpa = pg.locator('.hm-pop [data-hm-tpa]')
        if tpa.is_checked(): out.append('Show all should be off at first at 1440 px')
        same('a C2', want_types(D, 'c2', mine)); tpa.click(); pg.wait_for_timeout(80); same('a C2, Show all', want_types(D, 'c2', mine, all_on=True))
        if not tpa.is_checked() or not ev("() => document.activeElement.matches('[data-hm-tpa]')"): out.append('Show all: a press turns it on and keeps the focus')
        pg.click('[data-hm-tab="run"]'); pg.wait_for_timeout(80)
        if not tpa.is_checked(): out.append('Show all should be one switch for both tabs')
        tpa.click(); pg.click('[data-hm-tab="sheet"]'); pg.wait_for_timeout(80); same('a C2, Show all off again from New Run', want_types(D, 'c2', mine))
        y = ev("() => ['.hm-tph label', '.hm-tpr'].map(q => document.querySelector('.hm-pop ' + q).getBoundingClientRect().top)")
        if y[0] >= y[1]: out.append('Show all should be above the list')
        if not any(x[2] for x in want_types(D, 'c2', mine)): out.append('the C2 of this check has no static a battleship fits: pick another')
        nm = [ev("(i) => whName(i)", ids[k]) for k in ('c2', 'hs')]
        if f'Types possible in {nm[0]} (C2)' not in ev(BODY): out.append('the types list should name the system in focus')
        ev("(i) => whSelect(i)", ids['hs']); pg.wait_for_timeout(150); same('a highsec system put in focus while the sheet shows', want_types(D, 'hs', []))
        if '(HS)' not in ev(BODY): out.append('the types list should follow the focus by name')
        ev("(i) => whSelect(i)", A); pg.wait_for_timeout(150)
        # a type from a class to the same class: a C5 without H296 may still have one coming in (never faded); with a hole to a C5 whose static it is: filled
        ev("(i) => { hmState().tpAll = true; whSelect(i); }", ids['y5']); pg.wait_for_timeout(150); same('a C5 without the static H296, all types', want_types(D, 'c5', D['by'][ids['y5']], all_on=True))
        if [x[1:] for x in got() if x[0] == 'H296'] != [('in', False, False)]: out.append(f'H296 in a C5 without it: {[x for x in got() if x[0] == "H296"]}')
        pg.click('[data-hm-tab="run"]'); pg.wait_for_timeout(80); pick_link(pg, ids['y5'], ids['h5']); same('New Run, a hole to a C5 with the static H296', want_types(D, 'c5', D['by'][ids['y5']], 'c5', D['by'][ids['h5']], False, 0, True))
        if [x[1:] for x in got() if x[0] == 'H296'] != [('in', True, False)]: out.append(f'H296 toward a C5 that has it: {[x for x in got() if x[0] == "H296"]}')
        # a C3 with a lowsec static and a hole to highsec: no code of this C3 leads there
        ev("([a, o]) => { whAddLink(a, o); hmState().tpAll = false; whSelect(a); hmPaint(); }", [ids['c3'], ids['hs']]); pg.wait_for_timeout(100); pick_link(pg, ids['c3'], ids['hs']); same('New Run, a C3 to highsec', want_types(D, 'c3', D['by'][ids['c3']], 'hs', [], False, 0))
        if 'None expected here.' not in ev(BODY): out.append(f'an empty part of the list should say so: {ev(BODY)[:400]!r}')
        ev("(i) => { whSelect(i); hmPaint(); }", ids['y5']); pg.wait_for_timeout(80); pick_link(pg, ids['y5'], ids['h5'])
        # New Run drawn again with a system in focus that isn't on the picked connection: nothing is said about that connection
        ev("(i) => { hmState().tpAll = true; whSelect(i); hmPaint(); }", ids['hs']); pg.wait_for_timeout(100); same('New Run, the focus not on the connection', want_types(D, 'hs', [], need=0, all_on=True)); ev("(i) => whSelect(i)", A)
        ev(clear); pg.click('[data-hm-tab="sheet"]'); pg.wait_for_timeout(80)
        c = want_types(D, 'c2', mine)[0][0]; pg.click(f'.hm-pop [data-hm-tp="{c}"]'); pg.wait_for_timeout(80); s = ev("() => [hmState().qt, hmState().ty, document.querySelector('[data-hm-tpx]').getAttribute('aria-expanded'), !!document.querySelector('[data-hm-tp]')]")
        if s != [c, '', 'false', False]: out.append(f'a code pressed on the sheet: {s}')
        pg.click('[data-hm-tpx]'); pg.wait_for_timeout(80)
        if not got(): out.append('the types list should unfold on a press')
        # New Run: narrowed by the connection's far side; one that shows K162 only from there
        pg.click('[data-hm-tab="run"]'); pg.wait_for_timeout(80)
        for k, kc, k162 in (('c3', 'c3', True), ('c5', 'c5', False)):
            pick_link(pg, A, ids[k])
            for al in (True, False): ev("(v) => { hmState().tpAll = v; hmPaint(); }", al); same(f'New Run, a hole to a {kc} showing {"K162" if k162 else "no type"}{", all types" if al else ""}', want_types(D, 'c2', mine, kc, D['by'][ids[k]], k162, 0, al))
            D0 = {**D, 'life': {c: [*L[:3], 0] for c, L in D['life'].items()}}; ways = {x[1] for x in want_types(D0, 'c2', mine, kc, D['by'][ids[k]], k162, 0)}; none = len({'in'} | (set() if k162 else {'out'})) - len(ways)
            if ev(BODY).count('None expected here.') != none: out.append(f'New Run, a hole to a {kc}: {none} of its groups should say "None expected here."')
        ev("() => { const S = hmRowShips; window.__rs = S; hmState().tpAll = true; hmRowShips = () => [{r: {}, i: 0, s: {fin: false, modes: [{k: 'cold', m: 200000}, {k: 'hot', m: 300000}]}}]; hmPaint(); }"); same('New Run, a ship of 200,000 t at its lightest', want_types(D, 'c2', mine, 'c5', D['by'][ids['c5']], False, 200000, True)); ev("() => { hmRowShips = window.__rs; hmPaint(); }")
        c = got()[0][0] if got() else ''; pg.click(f'.hm-pop [data-hm-tp="{c}"]'); pg.wait_for_timeout(80)
        if ev("() => hmState().ty") != c: out.append(f'a code pressed on New Run should be its type: {ev("() => hmState().ty")!r}')
    ctx.close()
    for w, h in ((390, 844), (360, 740)) if 'phone' in parts else ():
        ctx, pg = start(b, html, w, errs, h); ev = pg.evaluate; ids = ev(SEED); pg.wait_for_timeout(150); opened(pg); ev("() => { const H = hmState(); H.link = null; H.ty = ''; H.tpOpen = undefined; hmPaint(); }"); pg.mouse.move(2, 2)   # a code under the pointer has its hover fill
        if pg.locator('.hm-pop [data-hm-tpa]').is_checked(): out.append(f'{w} px: Show all should be off at first')
        g = [tuple(x) for x in ev(LIST)]
        if g != want_types(D, 'c2', D['by'][ids['c2']]): out.append(f'{w} px: the C2\'s types: {len(g)} shown, e.g. {[x for x in set(g) ^ set(want_types(D, "c2", D["by"][ids["c2"]]))][:4]}')
        if ev(SMALL) or ev(WIDE) > 0: out.append(f'{w} px, the types list: under 44 px {ev(SMALL)[:3]}, past the edge by {ev(WIDE)} px')
        pg.locator('.hm-pop [data-hm-tpa]').click(); pg.wait_for_timeout(80)
        if len(ev(LIST)) != len(want_types(D, 'c2', D['by'][ids['c2']], all_on=True)) or ev(SMALL) or ev(WIDE) > 0: out.append(f'{w} px, Show all on: {len(ev(LIST))} types, under 44 px {ev(SMALL)[:3]}, past the edge by {ev(WIDE)} px')
        pg.locator('.hm-pop [data-hm-tpa]').click(); pg.wait_for_timeout(80)
        r = ev("() => { const p = document.querySelector('.hm-pop').getBoundingClientRect(), g = document.getElementById('bgGauge').getBoundingClientRect(), i = document.querySelector('[data-hm-qt]'), x = document.querySelector('[data-hm-tpx]'); return [p.left, innerWidth - p.right, innerHeight - p.bottom, p.top - g.bottom, parseFloat(getComputedStyle(i).fontSize), Math.abs(i.getBoundingClientRect().top - x.getBoundingClientRect().top)]; }")
        if any(abs(x) > 1 for x in r[:3]) or not 0 <= r[3] <= 12 or r[4] < 16 or r[5] > 12: out.append(f'{w} px: the sheet fills the screen under the top line, 16 px type, the types button beside it: {r}')
        for m in Q: typed(pg, code(m)); scene(m, w)
        ev("() => { hmState().qo = true; }")
        for m in P:
            for k in P[m]: typed(pg, code(m)); scene(m, w, k)
        pg.click('[data-hm-tab="run"]'); pg.wait_for_timeout(100)
        if ev("() => getComputedStyle(document.querySelector('.hm-pop')).position") == 'fixed': out.append(f'{w} px: New Run should be the panel it was')
        ev("() => { const H = hmState(); H.link = null; H.ty = ''; H.tpOpen = undefined; hmPaint(); }"); r = ev("() => [document.querySelector('.hm-pop').getBoundingClientRect().height, document.querySelector('.wh-box').getBoundingClientRect().height]")
        if r[0] < .8 * r[1] or [x for x in ev(SMALL) if x] or ev(WIDE) > 0: out.append(f'{w} px, New Run\'s types list open: the panel {r[0]:.0f} of {r[1]:.0f} px, under 44 px {ev(SMALL)[:3]}, past the edge by {ev(WIDE)} px')
        ctx.close()
    return out, errs

MUTANTS = [
    ('a count raised in the sheet', '"no": [5, 1, 66]}, "crit": {"yes": [4, 0, 95, 3]', '"no": [7, 1, 66]}, "crit": {"yes": [4, 0, 95, 3]', ('numbers',)),
    ('a count raised in One pass', '"9": {"start": [6, 3], "roll": {"yes": [5, 4, 66]', '"9": {"start": [6, 3], "roll": {"yes": [6, 3, 66]', ('numbers',)),
    ('a percentage changed by hand', '"yes": [3, 3, 56]', '"yes": [3, 3, 61]', ('numbers',)),
    ('One pass where it gains nothing (2,000,000 t)', 'const HM_PASS = {"3000000"', 'const HM_PASS = {"2000000": {"4": {"start": [2, 2], "roll": {"yes": [1, 3, 50], "no": [4, 0, 96]}, "crit": {"yes": [0, 4, 94, 4], "no": [2, 2, 99, 0]}}}, "3000000"', ('numbers',)),
    ('One pass for a mass it isn\'t for', 'const HM_PASS = {"3000000"', 'const HM_PASS = {"1000000": {"2": {"start": [1, 1], "roll": {"yes": [1, 1, 100], "no": [2, 0, 95]}, "crit": {"yes": [0, 2, 93, 5], "no": [1, 1, 99, 0]}}}, "3000000"', ('pass',)),
    ('One pass on 3,000,000 t not saying its cost', "(note ? `<small>${escapeHtml(note)}</small>` : '')", "''", ('pass',)),
    ('One pass not shown for a mass that has it', "+ (P ? hmQPassHtml(on, op, P[on].note) : '')", "+ (P && on === '5' ? hmQPassHtml(on, op, P[on].note) : '')", ('pass',)),
    ('the arrow keys skipping the middle tab', "(ev.key === 'ArrowLeft' ? HM_TABS.length - 1 : 1)) % HM_TABS.length]", "2) % HM_TABS.length]", ('keep',)),
    ("the sheet's type written to New Run", "H.qt = t.value.trim().toUpperCase(); H.tpOpen = undefined;", "H.qt = H.ty = t.value.trim().toUpperCase(); H.tpOpen = undefined;", ('keep',)),
    ("the sheet not following New Run's type", "if(H.qf !== c){ H.qf = c; H.qt = c; H.tpOpen = undefined; }", "if(H.qf === undefined){ H.qf = c; H.qt = c; H.tpOpen = undefined; }", ('keep',)),
    ('the New Run button dropping the connection', "if(H.ty !== H.qt){ H.link = null;", "H.link = null; if(H.ty !== H.qt){", ('keep',)),
    ('the New Run button changing an open run', "  if(!H.pl && !H.prev){ if(H.ty", "  if(true){ H.pl = null; if(H.ty", ('keep',)),
    ("a line's Mass left on the sheet", "if(want){ H.tab = 'run'; H.qf", "if(want){ H.qf", ('keep',)),
    ('a used hole called fresh', "H.st = 'fresh'; } H.pick = false;", "} H.st = 'fresh'; H.pick = false;", ('keep',)),
    ('a redraw wiping a type being typed', "a.value.trim().toUpperCase() !== (H.qt || '')) return;", "false) return;", ('keep',)),
    ("the sheet keeping another hole's type after a line's Mass", "H.tab = 'run'; H.qf = undefined; }", "H.tab = 'run'; }", ('keep',)),
    ('a type that could come in faded', "inn = !!b && (!a || rk(b) < rk(a))", "inn = !!b && !a", ('types',)),
    ("another system's static not faded", "less: own.length > 0 && !own.includes(c) && whTyIsStat(c, r)", "less: false", ('types',)),
    ('not narrowed by the far side', "fr = far === null ? '' : whTyRowOf(far)", "fr = ''", ('types',)),
    ('the far side of a connection the focus is not on', "H.tab !== 'sheet' && H.link && (H.link.a === n || H.link.b === n) ? H.link : null", "H.tab !== 'sheet' ? H.link : null", ('types',)),
    ('the focus lost after typing and a press', "if(f && f.defaultValue !== H.qt) hmPaint();", "hmPaint();", ('keep',)),
    ('the first press after typing lost', "if(hmPop().matches(':active')) document", "if(false) document", ('keep',)),
    ('750,000 t called too tight for a battleship', "fits ? `${c} is too small to do safely", "!fits ? `${c} is too small to do safely", ('scenes',)),
    ("a phone's sheet not filling the screen", ".hm-pop.hm-sheet{position:fixed;", ".hm-pop.hm-sheet{", ('phone',)),
    ('a static not said', "function hmStaticHtml(st){ return st ?", "function hmStaticHtml(st){ return false ?", ('types',)),
    ('a static filled as if picked (141)', "['wh-sc wh-ty-wd',", "[o.st ? 'wh-sc' : 'wh-sc wh-ty-wd',", ('types',)),
    ('a K162 also listing what leads out', "    if(!k162 && whTyHas(c, f.r)", "    if(whTyHas(c, f.r)", ('types',)),
    ('the list not following the focus', "function whTyFollow(){ hmFollow(); const p", "function whTyFollow(){ const p", ('types',)),
    ('types too small for the ships listed', "return (c) => IT_WH_LIFE[c][2] >= need && !IT_WH_LIFE[c][3];", "return (c) => !IT_WH_LIFE[c][3];", ('types',)),
    ('Show all on at first', "return hmState().tpAll === true;", "return hmState().tpAll !== false;", ('types', 'phone')),
    ('types not expected here in the short list', "[...M].filter(x => !x[1].less).map(", "[...M].map(", ('types',)),
    ('an empty group blaming the ships', "'None expected here.'", "`None ${who} can jump through.`", ('types',)),
    ('Show all losing the focus', "H.tpAll = t.checked; keep('hmTpa');", "H.tpAll = t.checked; hmPaint();", ('types',)),
    ('Show all not turning on', "H.tpAll = t.checked; keep('hmTpa');", "keep('hmTpa');", ('types',)),
    ('Show all under 44 px on a phone', ".hm-tph label, .hm-q1 label{min-height:44px;}", ".hm-q1 label{min-height:44px;}", ('phone',)),
    ('codes under 44 px on a phone', ".hm-tp button.wh-sc{min-height:44px; padding:0 6px;}", ".hm-tp button.wh-sc{padding:0 6px;}", ('phone',)),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(); only = '--fast' in sys.argv
        out, errs = cases(b, HTML)
        for o in out: check(False, o)
        check(not out, 'the counts played, every total mass at 1440, 390 and 360 px, the other answers, One pass, New Run left alone, the tabs, the types list')
        check(not errs, f'no page errors {errs[:3]}')
        for name, old, new, parts in [] if only else MUTANTS:
            if PAGE.count(old) != 1: check(False, f'mutant "{name}": its line isn\'t in the page once'); continue
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f:
                f.write(PAGE.replace(old, new)); mp = f.name
            try:
                try: mo, me = cases(b, mp, parts)
                except Exception as e: mo, me = [f'the check stopped: {(str(e) or repr(e)).splitlines()[0]}'], []
                check(bool(mo) or bool(me), f'mutant "{name}" fails ({(mo or me or ["nothing"])[0][:110]})')
            finally: os.unlink(mp)
        b.close()
    print('FAILURES:', fails)
    sys.exit(1 if fails else 0)
