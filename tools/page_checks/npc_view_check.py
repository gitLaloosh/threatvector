"""NPC details (build queue 120; roadmap/npc-view-plan.md, mockup `Claude outputs/npc_view_mockup.html`; the owner: "anywhere the npc is named. ... it would be
nice to see each npc name function as a link that opens that npc in a view that show it's details similar to what we'd see in the fit analyzer.").

    PYFA_SRC=/path/to/Pyfa python3 -I tools/page_checks/npc_view_check.py [index.html] [--shots DIR] [--no-mutants]   -> 'FAILURES: N' (must be 0)

The page and the real site file come from a made-up http origin, ESI from CCP's data as pyfa ships it (esi_from_sde.py), the dossiers from
system_dossier_check's stand-ins. The expected numbers are worked out here from CCP's data by attribute NAME and by each effect's own record (its range,
falloff and chance attributes), never from the page's table of ids.
  all      every NPC type with attributes (7,481): damage by type, volley, EHP per layer, its own repairs, each EWAR effect's range, strength and chance
           equal the sums here; a chance of 0 shows no chip (the owner: "leave it out"), none given says so; it draws with no NaN, undefined or error
  sleepers the 33 Sleepers equal data/wh-sites.json, the guide's own file
  words    the chance and drone lines, a disintegrator's ramp, a superweapon, siege, smartbomb and nosferatu chips, CONCORD's jam; no weapons and no stats
           say so; a sentence naming a ship twice is two buttons and reads as before
  guide    1440, 1024 and 390 px: every wave row's name is a button; the escalation line and a player's note naming a Sleeper; a fit's "can't break"
           lines; the panel opens over the guide, inside the window, no sideways scroll; closed by Escape (its info panel first), the close button and a
           press outside, the guide still on its site and view, the focus back on the name (also when the list was redrawn, the same one of two); a phone:
           names 44 px tall without spreading the lines, all cards but Weaknesses closed
  places   Last Kill's attackers and D-Scan's Not ships: the NPCs are buttons, a structure and a player's ship are text; ESI refusing one attacker's
           type leaves its name as text
  dossier  a fight lost to NPCs in the System Dossier: its names open the panel and the row neither opens nor shuts
  esi      refused: one request, the coded sentence, pressed again it asks again; one pressed while another is on its way: only the last is drawn;
           closed before the answer: it stays closed
Mutants (each must fail a case): below, MUTANTS.
"""
import sys, os, re, json, tempfile
from urllib.parse import urlparse
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
os.environ.get('PYFA_SRC') or sys.exit("FAIL set PYFA_SRC (the manifest's pyfa commit)\nFAILURES: 1")
from playwright.sync_api import sync_playwright
from esi_from_sde import route_all
from off_downtime import off_downtime
import pyfa_sde as S
ARGS = sys.argv[1:]; SHOTS = ARGS[ARGS.index('--shots') + 1] if '--shots' in ARGS else ''
HTML = os.path.abspath(next((a for a in ARGS if a.endswith('.html')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
DATA_TEXT = open(os.path.join(REPO, 'data', 'wh-sites.json'), encoding='utf-8').read(); DATA = json.loads(DATA_TEXT)
ORIGIN = 'http://tv-npc.test'; TYPE = r'https://esi\.evetech\.net/.*/universe/types/%s/.*'
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg); fails += not ok

# ---- the expected numbers, from CCP's data by name
AN = {i: a['name'] for i, a in S.attrs.items()}; EN = {i: (e.get('effectName') or e.get('name')) for i, e in S.effs.items()}
def attrs(x): return {AN[str(d['attributeID'])]: d['value'] for d in S.td.get(str(x), {}).get('dogmaAttributes', [])}
def effects(x): return [str(d['effectID']) for d in S.td.get(str(x), {}).get('dogmaEffects', [])]
TYPES = ['em', 'thermal', 'kinetic', 'explosive']
DMG_AT = [t + 'Damage' for t in TYPES]
RES = [[f'shield{t.capitalize()}DamageResonance' for t in TYPES], [f'armor{t.capitalize()}DamageResonance' for t in TYPES], [f'{t}DamageResonance' for t in TYPES]]
HP = ['shieldCapacity', 'armorHP', 'hp']
# effect name -> the chip's name and the strength it needs; range, falloff and chance come from the effect's own record
EW = {'modifyTargetSpeed2': ('Stasis web', 'speedFactor'), 'concordModifyTargetSpeed': ('Stasis web', 'speedFactor'), 'npcBehaviorWebifier': ('Stasis web', 'speedFactor'),
      'warpScrambleForEntity': ('Warp disruptor', 'warpScrambleStrength'), 'concordWarpScramble': ('Warp disruptor', 'warpScrambleStrength'), 'warpDisrupt': ('Warp disruptor', 'warpScrambleStrength'),
      'warpScrambleForStructure': ('Warp disruptor', 'warpScrambleStrength'), 'behaviorWarpDisrupt': ('Warp disruptor', 'behaviorWarpDisruptStrength'),
      'warpScrambleTargetMWDBlockActivationForEntity': ('Warp scrambler', 'warpScrambleStrength'), 'behaviorWarpScramble': ('Warp scrambler', 'behaviorWarpScrambleStrength'),
      'entityEnergyNeutralizerFalloff': ('Energy neutralizer', 'energyNeutralizerAmount'), 'npcBehaviorEnergyNeutralizer': ('Energy neutralizer', 'energyNeutralizerAmount'),
      'npcBehaviorEnergyNosferatu': ('Energy nosferatu', 'powerTransferAmount'),
      'entityTargetPaint': ('Target painter', 'signatureRadiusBonus'), 'behaviorTargetPainter': ('Target painter', 'signatureRadiusBonus'),
      'entitySensorDampen': ('Sensor dampener', 'maxTargetRangeMultiplier'), 'behaviorSensorDampener': ('Sensor dampener', 'maxTargetRangeBonus'),
      'entityECMFalloff': ('ECM', 'scanGravimetricStrengthBonus'), 'behaviorECM': ('ECM', 'scanGravimetricStrengthBonus'), 'NPCRemoteECM': ('ECM', 'scanGravimetricStrengthBonus'), 'concordTargetJam': ('ECM', 'maxLockedTargets'),
      'npcEntityTrackingDisruptor': ('Tracking disruptor', 'maxRangeBonus|trackingSpeedBonus'), 'npcBehaviorTrackingDisruptor': ('Tracking disruptor', 'maxRangeBonus|trackingSpeedBonus'),
      'npcBehaviorGuidanceDisruptor': ('Guidance disruptor', 'missileVelocityBonus|explosionDelayBonus'),
      'NPCRemoteArmorRepair': ('Remote armor repairer', 'npcRemoteArmorRepairAmount'), 'behaviorNpcRemoteArmorRepair': ('Remote armor repairer', 'npcRemoteArmorRepairAmount'), 'npcBehaviorRemoteArmorRepairer': ('Remote armor repairer', 'armorDamageAmount'),
      'NPCRemoteShieldBoost': ('Remote shield booster', 'npcRemoteShieldBoostAmount'), 'npcBehaviorRemoteShieldBooster': ('Remote shield booster', 'shieldBonus')}
def want(x):
    A = attrs(x); E = effects(x); N = {EN[e] for e in E}; dt = [0.0] * 4; vol = 0.0
    if N & {'targetAttack', 'targetDisintegratorAttack', 'EntityChainLightning'} and A.get('speed', 0) > 0:
        v = [A.get('damageMultiplier', 1) * A.get(k, 0) for k in DMG_AT]; vol += sum(v); dt = [a + b / (A['speed'] / 1000) for a, b in zip(dt, v)]
    if 'missileLaunchingForEntity' in N and A.get('entityMissileTypeID', 0) > 0 and A.get('missileLaunchDuration', 0) > 0:
        M = attrs(int(A['entityMissileTypeID'])); v = [A.get('missileDamageMultiplier', 1) * M.get(k, 0) for k in DMG_AT]; vol += sum(v); dt = [a + b / (A['missileLaunchDuration'] / 1000) for a, b in zip(dt, v)]
    avg = [sum(A.get(r, 1) for r in rs) / 4 for rs in RES]; ehp = [A.get(h, 0) / v if v else (float('inf') if A.get(h) else 0) for h, v in zip(HP, avg)]   # 165 layers nothing gets through
    def rep(old, amt, dur, ps, new, namt, ndur):
        r = 0.0
        if any(n.startswith(o) for n in N for o in old): r += A[amt] / (A[dur] / 1000) if A.get(amt) and A.get(dur) else A.get(ps, 0)
        if new in N and A.get(ndur): r += A.get(namt, 0) / (A[ndur] / 1000)
        return r
    ra = rep(('entityArmorRepairing', 'armorRepairForEntities'), 'entityArmorRepairAmount', 'entityArmorRepairDuration', 'entityArmorRepairAmountPerSecond', 'npcBehaviorArmorRepairer', 'behaviorArmorRepairerAmount', 'behaviorArmorRepairerDuration')
    rs = rep(('entityShieldBoosting', 'shieldBoostingForEntities'), 'entityShieldBoostAmount', 'entityShieldBoostDuration', 'entityShieldBoostAmountPerSecond', 'npcBehaviorShieldBooster', 'behaviorShieldBoosterAmount', 'behaviorShieldBoosterDuration')
    ew = []
    for e in E:
        if EN[e] not in EW: continue
        name, need = EW[EN[e]]; R = S.effs[e]; g = lambda k: AN.get(str(R.get(k) or 0))
        if not any(A.get(k) for k in need.split('|')): continue
        if name == 'Stasis web' and A[need] >= 0: continue
        ca = g('npcUsageChanceAttributeID') or g('npcActivationChanceAttributeID'); ch = 1
        if ca:
            ch = A[ca] if ca in A else (S.attrs[str(R.get('npcUsageChanceAttributeID') or R.get('npcActivationChanceAttributeID'))].get('defaultValue') or None)   # None: not given and CCP's default is 0
            if ch == 0: continue
            if ch and ch > 1: ch /= 100
        ew.append([name, round(A.get(g('rangeAttributeID') or '', 0)), ch])
    return dt, vol, ehp, ra, rs, sorted(ew, key=str)

# ---- the page
READ = """async (id) => { const t = await getType(id), g = await getGroup(t.group_id), m = (t.dogma_attributes || []).find(x => x.attribute_id === 507); return npcRead(t, g, m && m.value > 0 ? await getType(m.value) : null); }"""
NPCS = [int(x) for x in S.types if S.cat(x) == 11 and S.td.get(x, {}).get('dogmaAttributes')]
BIG = "[Rifter, small]\n\n\n\n200mm AutoCannon II, EMP S\n"
def start(b, html, w=1440, h=900, tab='wh'):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h}, is_mobile=w < 700, has_touch=w < 700)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); route_all(pg); base = os.path.dirname(html)
    def route(r):
        p = urlparse(r.request.url).path.lstrip('/')
        if p == 'data/wh-sites.json': return r.fulfill(status=200, content_type='application/json', body=DATA_TEXT.encode('utf-8'))
        f = os.path.join(base, p)
        if p.endswith('.html') and os.path.isfile(f): return r.fulfill(status=200, content_type='text/html', body=off_downtime(open(f, encoding='utf-8').read())[0].encode('utf-8'))
        return r.fulfill(status=404, body='')
    pg.route(f'{ORIGIN}/**', route)
    pg.route(re.compile(r'https://esi\.evetech\.net/.*/universe/names/.*'), lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps(
        [{'id': i, 'name': S.name(str(i)) if str(i) in S.types else f'Pilot {i}', 'category': 'inventory_type' if str(i) in S.types else 'character'} for i in json.loads(r.request.post_data)])))
    pg.goto(f'{ORIGIN}/{os.path.basename(html)}'); pg.wait_for_function("() => typeof npcOpen === 'function'"); pg.evaluate('(t) => switchTab(t)', tab); pg.wait_for_timeout(300)
    return ctx, pg, errs
def shot(pg, n):
    if SHOTS: os.makedirs(SHOTS, exist_ok=True); pg.screenshot(path=f'{SHOTS}/{n}.png')
PRESS = """([i, n]) => { let b = document.getElementById('npcT'); if(!b){ b = document.createElement('span'); b.id = 'npcT'; document.body.appendChild(b); } b.innerHTML = npcGoHtml(i, n); b.firstChild.click(); }"""
def press(pg, i): pg.evaluate(PRESS, [i, S.name(str(i))])
def shown(pg): return pg.evaluate("() => npcShown() ? document.querySelector('.npc-v').innerText : ''")
def opened(pg): pg.wait_for_function("() => npcShown() && !!document.querySelector('.npc-cols')", timeout=20000); pg.wait_for_timeout(80)

def same(g, w): return len(g) == len(w) and all(a[0] == c[0] and abs(a[1] - c[1]) <= 1 and (a[2] is None) == (c[2] is None) and abs((a[2] or 0) - (c[2] or 0)) < 1e-6 for a, c in zip(g, w))
def c_all(b, html):
    ctx, pg, errs = start(b, html); out = []
    got = pg.evaluate("""async (L) => { const R = """ + READ + """, o = {}; for(const id of L){ const N = await R(id); npcV.N = N; npcV.id = id; npcV.err = ''; npcV.f = {npc: true, cardOpen: {}}; const d = document.createElement('div'); let bad = '';
        try{ d.innerHTML = npcHeadHtml() + npcBodyHtml(); npcV.f.cardOpen = {weak: false, fp: false, rs: false, nav: false, ewar: false}; const c = document.createElement('div'); c.innerHTML = npcBodyHtml(); d.appendChild(c); d.querySelectorAll('.info-body').forEach(x => x.remove());
          const t = d.textContent + ' ' + [...d.querySelectorAll('[title]')].map(x => x.title).join(' '); if(/NaN|undefined|Infinity|null|(Booster|module) fitted/.test(t)) bad = t.match(/.{0,30}(NaN|undefined|Infinity|null|Booster fitted|module fitted).{0,20}/)[0]; }catch(e){ bad = String(e); }
        const e = npcEst(N); o[id] = [N.dt, N.guns.reduce((a, g) => a + g.v.reduce((x, y) => x + y, 0), 0), [e.shieldHP, e.armorHP, e.hullHP], N.repA, N.repS, N.ew.map(x => [x.name, Math.round(x.rangeM), x.noChance ? null : x.chance || 1]), bad]; } return o; }""", NPCS)
    n = 0
    for x in NPCS:
        g, w = got[str(x)], want(x); near = lambda a, c: abs(a - c) <= 1e-6 * max(1, abs(c))
        why = [k for k, ok in (('damage', all(near(a, c) for a, c in zip(g[0], w[0]))), ('volley', near(g[1], w[1])), ('EHP', all(a == c or abs(a - c) <= .51 for a, c in zip(g[2], w[2]))), ('armour repairs', near(g[3], w[3])),
                                 ('shield repairs', near(g[4], w[4])), (f'EWAR {g[5]} should be {w[5]}', same(sorted(g[5], key=str), w[5])), ('draws: ' + g[6], not g[6])) if not ok]
        if why: n += 1
        if why and n < 4: out.append(f'{x} {S.name(str(x))}: ' + '; '.join(why)[:260])
    if n: out.append(f'{n} of {len(NPCS)} NPCs differ')
    if len(NPCS) < 7000: out.append(f'only {len(NPCS)} NPCs in the data')
    if errs: out.append(f'page errors {errs[:2]}')
    ctx.close(); return out

def c_sleepers(b, html):
    ctx, pg, _ = start(b, html); bad = []
    for s in DATA['ships']:
        r = pg.evaluate(f'async (id) => {{ const N = await ({READ})(id); return [N.dt, N.dps, N.L, N.repA, N.ew.map(x => x.name)]; }}', s['id'])
        if [round(x) for x in r[0]] != s['dt'] or abs(round(r[1]) - s['dps']) > 1 or abs(r[3] - s['rep']) > .6 or [round(l[0]) for l in r[2]] != [l[0] for l in s['L']]: bad.append(s['n'])
        bad += [f"{s['n']}: {k}" for k, v in (('Stasis web', s['web']), ('Energy neutralizer', s['neut']), ('Remote armor repairer', s['rr']), ('Warp scrambler', s['scr'] == 2), ('Warp disruptor', s['scr'] == 1)) if bool(v) != (k in r[4])]
    ctx.close(); return bad

WORDS = [   # type, words its open panel must have, words it must not
    (30196, ['Warp scrambler', '90% a cycle', 'Your highest damage', 'type 30196', 'for a '], ['drones under', 'chance not in']),
    (24130, ['won’t shoot drones under 100 m'], []), (10027, ['won’t shoot drones under 50 m'], []),
    (48086, ['Entropic disintegrator', 'ramps up to'], []), (34495, ['Superweapon', '640,000 damage · 250 km'], []),
    (52964, ['Siege', '3,212 DPS · repairs ×4'], []), (46653, ['Energy nosferatu', 'GJ/cycle', 'Siege'], ['as pyfa']), (50178, ['Smartbomb', '30 km around it · every 10 s'], []),
    (3863, ['breaks every lock'], []), (13536, ['chance not in EVE’s data'], []), (42690, ['Warp disruptor', '150 km'], []), (13635, ['chance not in EVE’s data'], [])]
def c_words(b, html):
    ctx, pg, errs = start(b, html); out = []
    for i, yes, no in WORDS:
        press(pg, i); opened(pg); t = shown(pg)
        out += [f'{S.name(str(i))}: no "{w}"' for w in yes if w not in t] + [f'{S.name(str(i))}: says "{w}"' for w in no if w in t]
        web = re.search(r'Stasis web\n?\s*([^\n]*)', t)
        if i == 30196 and (not web or 'a cycle' in web.group(1)): out.append(f'its web lands every cycle: no chance said ({web and web.group(1)})')
        shot(pg, f'npc_{i}')
    zero = next(x for x in NPCS if attrs(x).get('entityWarpScrambleChance') == 0 and attrs(x).get('warpScrambleStrength') and 'warpScrambleForEntity' in {EN[e] for e in effects(x)})
    press(pg, zero); opened(pg)
    if 'Warp disruptor' in shown(pg): out.append(f'{S.name(str(zero))}: a chance of 0 still shows its disruptor')
    none = next(x for x in NPCS if not sum(want(x)[0]) and sum(want(x)[2]) > 0)
    press(pg, none); opened(pg)
    if 'No weapons in EVE’s data' not in shown(pg): out.append(f'{S.name(str(none))}: no weapons isn’t said')
    if 'no stats' not in pg.evaluate("() => { npcV.N = npcRead({type_id: 1, name: 'X'}, null, null); return npcBodyHtml(); }"): out.append('a type with no stats doesn’t say so')
    z = pg.evaluate("() => { const d = document.createElement('div'), T = 'one on grid brings 6× A <b>, then 4× A <b>, then 2× B.'; d.innerHTML = npcLinkHtml(T, [{n: 'A <b>', id: 1}, {n: 'B', id: 2}, {n: 'A <b>', id: 1}]); return [d.textContent === T, [...d.querySelectorAll('button')].map(b => b.dataset.npc).join()]; }")
    if z != [True, '1,1,2']: out.append(f'a ship named twice in a sentence {z}')
    if errs: out.append(f'page errors {errs[:2]}')
    ctx.close(); return out

GUIDE = "() => { const p = document.querySelector('.wh-pop[data-pop=\"sites\"]'), s = whCsPicked(); return p && !p.hidden ? `${whCs.view} ${s && s.n}` : ''; }"
FOCUS = "() => { const a = document.activeElement; return a && a.dataset.npc ? [Number(a.dataset.npc), [...document.querySelectorAll(`button[data-npc=\"${a.dataset.npc}\"]`)].indexOf(a)] : null; }"
def site(pg, cls, name, view):
    if not pg.evaluate("() => !document.querySelector('.wh-pop[data-pop=\"sites\"]').hidden"): pg.click('[data-wh-pop="sites"]'); pg.wait_for_selector('[data-wh-cs-cls]')
    pg.click(f'[data-wh-cs-cls="{cls}"]'); pg.click(f'[data-wh-cs-site="{name}"]'); pg.click(f'[data-wh-cs-view="{view}"]'); pg.wait_for_timeout(60)
def c_guide(b, html, widths=((1440, 900), (1024, 768), (390, 844))):
    out = []
    for w, h in widths:
        ctx, pg, errs = start(b, html, w, h); bad = lambda ok, m: None if ok else out.append(f'{w}: {m}')
        site(pg, 'c5', 'Core Garrison', 'trig')
        rows = pg.evaluate("() => [...document.querySelectorAll('ol.wh-cs-ol > li')].map(l => [l.querySelectorAll('button[data-npc]').length, /^\\d[\\d–]*× \\S/.test(l.textContent)])")
        bad(len(rows) > 3 and all(r == [1, True] for r in rows), f'every wave row names one button, the count before it {rows[:3]}'); bad('Press a name for its details.' in pg.inner_text('.wh-cs-det'), 'the kill-order line says a name can be pressed')
        shot(pg, f'{w}_waves')
        names = pg.locator('.wh-cs-ol button[data-npc]'); nm = names.first.inner_text(); names.first.click(); opened(pg); shot(pg, f'{w}_open')
        bad('in the overview' not in pg.inner_text('.npc-h'), 'a Sleeper has no overview name of its own (134)'); bad(nm in pg.inner_text('.npc-h') and pg.evaluate(GUIDE) == 'trig Core Garrison', f'{nm} opens over the guide, which stays'); bad(pg.evaluate("() => document.activeElement.matches('[data-npc-x]')"), 'the focus is on the close button')
        bx = pg.evaluate("() => { const v = document.querySelector('.npc-v'), r = v.getBoundingClientRect(); return [r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight, v.scrollWidth - v.clientWidth, document.documentElement.scrollWidth - innerWidth]; }")
        bad(bx[0] and bx[1] <= 0 and bx[2] <= 0, f'inside the window, no sideways scroll {bx}')
        shut = pg.locator('.npc-v .cc-closed').count(); bad(shut == (4 if w < 700 else 0), f'closed cards at the start: {shut}')
        if w < 700:
            while pg.locator('.npc-v .cc-closed .cc-toggle').count(): pg.locator('.npc-v .cc-closed .cc-toggle').first.click()
            bad(pg.evaluate("() => { const v = document.querySelector('.npc-v'); return v.scrollWidth - v.clientWidth; }") <= 0, 'every card open: no sideways scroll')
            if SHOTS: pg.evaluate("() => { document.querySelector('.npc-v').style.maxHeight = 'none'; }"); pg.set_viewport_size({'width': w, 'height': 2300}); shot(pg, f'{w}_all'); pg.set_viewport_size({'width': w, 'height': h}); pg.evaluate("() => { document.querySelector('.npc-v').style.maxHeight = ''; }")
        pg.click('.npc-h summary.info-btn'); pg.wait_for_timeout(60); shot(pg, f'{w}_info')
        ix = pg.evaluate("() => { const b = document.querySelector('.npc-v .info-body').getBoundingClientRect(), x = document.querySelector('.npc-v .info-close').getBoundingClientRect(), t = document.querySelector('.npc-t .ctx'); return [Math.round(b.right - x.right), Math.max(t.scrollWidth - t.clientWidth, t.scrollHeight - t.clientHeight)]; }")
        bad(ix[0] <= 16, f'the info panel’s close button in its corner ({ix[0]} px from it)'); bad(ix[1] <= 0, 'its group and type id are whole'); pg.keyboard.press('Escape'); bad(shown(pg) and not pg.is_visible('.npc-v .info-body'), 'Escape shuts its info panel first')
        pg.keyboard.press('Escape'); bad(not shown(pg) and pg.evaluate(GUIDE) == 'trig Core Garrison' and pg.evaluate(FOCUS), 'Escape then closes only the panel, the focus back on the name')
        # the same Sleeper in two waves, the list redrawn meanwhile: the focus on the same one of the two
        two = pg.evaluate("() => { const L = [...document.querySelectorAll('.wh-cs-ol button[data-npc]')], b = L.find((x, i) => L.findIndex(y => y.dataset.npc === x.dataset.npc) < i); if(!b) return null; b.scrollIntoView({block: 'center'}); b.click(); return [Number(b.dataset.npc), [...document.querySelectorAll(`button[data-npc=\"${b.dataset.npc}\"]`)].indexOf(b)]; }")
        opened(pg); pg.evaluate('() => whCsPaint()'); pg.click('[data-npc-x]'); bad(two and pg.evaluate(FOCUS) == two, f'redrawn under the panel: the focus on the same name {two} {pg.evaluate(FOCUS)}'); bad(not shown(pg), 'the close button closes it')
        names.first.click(); opened(pg); names.nth(1).evaluate('(b) => b.click()'); pg.wait_for_function('(n) => npcV.N && npcV.N.n === n', arg=names.nth(1).inner_text()); bad(names.nth(1).inner_text() in pg.inner_text('.npc-h'), 'another name pressed switches to it')
        pg.locator('.npc-v .fit-summary').first.dispatch_event('pointerdown'); bad(shown(pg), 'a press inside keeps it')
        pg.locator('.wh-cs-h').first.dispatch_event('pointerdown'); bad(not shown(pg) and pg.evaluate(GUIDE) == 'trig Core Garrison', 'a press on the guide closes the panel, not the guide')
        names.first.click(); opened(pg); pg.locator('.npc-h').dispatch_event('pointerdown'); bad(pg.evaluate(GUIDE) == 'trig Core Garrison', 'a press in the panel doesn’t close the guide'); pg.keyboard.press('Escape')
        for i, (ty, who) in enumerate((('Drifter Recon Battleship', 'Hyleus Tyrannos'), ('Drifter Response Battleship', 'Arithmos Tyrannos'))):
            pg.locator('[data-wh-cs-drb] button[data-npc]').nth(i).click(); opened(pg); t = pg.inner_text('.npc-h'); bad(ty in t and f'{who} in the overview' in t, f'the optional Drifter’s name opens it, with its overview name (133, 134) {t!r}'); shot(pg, f'{w}_drifter{i}'); pg.keyboard.press('Escape')
        pg.locator('[data-wh-cs-drb]').scroll_into_view_if_needed(); shot(pg, f'{w}_drifter_rows')
        # the site view: the escalations and the players' notes
        site(pg, 'c5', 'Core Garrison', 'site'); e = pg.evaluate("() => [...document.querySelectorAll('.wh-cs-ul li')].map(l => [l.textContent, [...l.querySelectorAll('button[data-npc]')].map(b => b.textContent), l.getBoundingClientRect().height, (() => { const c = l.cloneNode(false); c.textContent = l.textContent; l.after(c); const h = c.getBoundingClientRect().height; c.remove(); return h; })()]).filter(x => /Leave capitals/.test(x[0]))[0]")
        bad(e and e[1] == ['Upgraded Avenger'] and '3× Upgraded Avenger for each kind of capital' in e[0], f'the escalation line {e}'); pg.locator('.wh-cs-ul').scroll_into_view_if_needed(); shot(pg, f'{w}_site')
        if w < 700:
            tall = pg.evaluate("() => [...document.querySelectorAll('.wh-cs-ul button[data-npc]')].map(b => Math.round(b.getBoundingClientRect().height))"); bad(min(tall) >= 44, f'names in a sentence are 44 px tall {tall}'); bad(e[2] <= e[3] + 1, f'and don’t spread its lines ({e[2]} px, {e[3]} as plain text)')
        site(pg, 'c3', 'Solar Cell', 'site') if any(s['n'] == 'Solar Cell' and s['c'] == 3 for s in DATA['sites']) else None
        site(pg, 'c4', 'Frontier Command Post', 'site'); n = pg.evaluate("() => [...document.querySelectorAll('.wh-cs-ul li')].filter(l => /complete the site/.test(l.textContent)).map(l => [l.textContent, [...l.querySelectorAll('button')].map(b => b.textContent)])")
        bad(n and n[0][1] == ['Awakened Preserver'] and 'Awakened Preservers complete' in n[0][0], f'a note naming a Sleeper {n}')
        if w != 1024:   # a fit that can't break a wave's repairs (a pasted one, made harmless and very hard to kill)
            pg.evaluate("() => { whCs.fit = 'paste'; whCs.paste = true; whCsPaint(); }"); pg.fill('.wh-cs-you textarea', BIG); pg.click('[data-wh-cs-use]'); pg.wait_for_function("() => !!whCs.fitF", timeout=60000)
            r = pg.evaluate("() => { const you = whFcYou(); for(const d of DMG) you.out[d] = 1; for(const l of you.def.layers) l.hp = 1e9; whCs.fitRes = new Map(); for(const s of whCs.data.sites){ whCs.cls = 'c' + s.c; whCs.pick = s.n; const R = whFcRun(s), k = R.findIndex(whFcBad); if(k < 0 || !R[k].stuck) continue; whCs.view = 'site'; whCsPaint(); const p = document.querySelector('[data-wh-cs-res]'); whCs.view = 'trig'; const a = [p.textContent, [...p.querySelectorAll('button')].map(b => b.textContent)]; whCsPaint(); const y = document.querySelector('.wh-cs-yw.bad'); return [R[k].stuck.n, a, [y.textContent, [...y.querySelectorAll('button')].map(b => b.textContent)]]; } return null; }")
            bad(r and r[1][1] == [r[0]] and r[2][1] == [r[0]] and 'outheal you' in r[1][0] and 'can’t finish it' in r[2][0], f'the Sleeper your fit can’t break opens from both lines {r}')
        bad(not errs, f'page errors {errs[:2]}'); ctx.close()
    return out

KM = {'attackers': [{'ship_type_id': 30196, 'damage_done': 9, 'final_blow': True}, {'ship_type_id': 35832, 'damage_done': 5}, {'character_id': 90000001, 'ship_type_id': 587, 'damage_done': 3}, {'ship_type_id': 30215, 'damage_done': 2}]}
def c_places(b, html, widths=(1440, 390)):
    out = []
    for w in widths:
        ctx, pg, errs = start(b, html, w, tab='pilot')
        lk = "async (km) => { let d = document.getElementById('lkT'); if(!d){ d = document.createElement('div'); d.id = 'lkT'; d.className = 'lastkill'; document.querySelector('.wrap, main, body').prepend(d); } await renderOtherAttackers(km, 1, d); d.scrollIntoView(); return [...d.querySelectorAll('.lk-att-ship')].map(x => [x.textContent, !!x.querySelector('button[data-npc]')]); }"
        pg.route(re.compile(TYPE % 30215), lambda r: r.fulfill(status=503, body='{}')); r = pg.evaluate(lk, KM); shot(pg, f'{w}_lastkill')
        if r != [['Sleepless Sentinel', True], ['Astrahus', False], ['Rifter', False], ['Emergent Sentinel', False]]: out.append(f'{w}: Last Kill {r}')
        pg.unroute(re.compile(TYPE % 30215)); r = pg.evaluate(lk, KM)
        if r[3] != ['Emergent Sentinel', True]: out.append(f'{w}: Last Kill, its type answered now {r[3]}')
        pg.evaluate("() => { document.getElementById('lkT').remove(); switchTab('dscan'); }")
        pg.fill('#dscanInput', '30196\tSleepless Sentinel\tSleepless Sentinel\t24 km\n30196\tSleepless Sentinel\tSleepless Sentinel\t30 km\n587\tX\tRifter\t12 km\n30215\tEmergent Sentinel\tEmergent Sentinel\t9 km\n35832\tHome\tAstrahus\t2 AU')
        pg.evaluate('() => { runAnalysis(); }'); pg.wait_for_selector('.sr-foot button[data-npc]', timeout=20000)
        f = pg.evaluate("() => { const e = [...document.querySelectorAll('.sr-foot > div')].find(x => x.textContent.startsWith('Not ships')); return [e.textContent, [...e.querySelectorAll('button[data-npc]')].map(b => b.textContent), Math.round(e.getBoundingClientRect().height)]; }")
        if f[1] != ['Sleepless Sentinel', 'Emergent Sentinel'] or 'Sleepless Sentinel ×2, Emergent Sentinel ×1, Astrahus ×1' not in f[0]: out.append(f'{w}: D-Scan {f}')
        if w < 700 and f[2] > 48: out.append(f'{w}: D-Scan’s line is spread out ({f[2]} px)')
        pg.locator('.sr-foot button[data-npc]').first.scroll_into_view_if_needed(); shot(pg, f'{w}_dscan'); pg.locator('.sr-foot button[data-npc]').first.click(); opened(pg)
        if 'Sleepless Sentinel' not in pg.inner_text('.npc-h'): out.append(f'{w}: D-Scan’s Sleeper doesn’t open')
        if errs: out.append(f'{w}: page errors {errs[:2]}')
        ctx.close()
    return out

def c_dossier(b, html, widths=(1440, 390)):
    import sd_data   # system_dossier_check's stand-ins: made-up kills, EVE's own NPC types
    out = []; standin = open(os.path.join(HERE, 'sd_standin.js'), encoding='utf-8').read()
    for w in widths:
        D = sd_data.data(open(html, encoding='utf-8').read()); ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 900}, has_touch=w < 600, is_mobile=w < 600)
        ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort()); ctx.add_init_script(standin.replace('__SDDATA__', json.dumps(D, separators=(',', ':'))))
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto('file://' + html); pg.wait_for_function('() => typeof sdPaint === "function" && typeof GD_TABS !== "undefined" && !!GD_TABS.dscan', timeout=60000)
        pg.evaluate('(i) => { sdOpen(i); }', D['target']); pg.wait_for_function('() => { const D = GD_TABS.dscan.gd; return !!D.d && !D.older; }', timeout=60000); pg.wait_for_timeout(250)
        pg.evaluate("() => document.querySelector('#sdCard [data-gd-mode=\"npc\"]').click()"); pg.wait_for_timeout(300)
        r = pg.evaluate("""() => { const g = GD_TABS.dscan.gd, rows = [...document.querySelectorAll('#sdCard .gd-frow')], o = {rows: rows.length, npc: 0, txt: 0, bad: []};
          for(const r of rows) for(const h of r.querySelectorAll('.gd-side .h')){ const b = h.querySelector('button[data-npc]'), n = h.textContent.replace(/ ×\\d+$/, ''), id = [...g.d.info].find(([, v]) => v.name === n), is = !!id && id[1].cat === 11; if(b) o.npc++; else o.txt++; if(!!b !== is) o.bad.push(n); } return o; }""")
        if not r['npc'] or r['bad']: out.append(f'{w}: the fights’ names {r}'); ctx.close(); continue
        pg.locator('#sdCard .gd-frow button[data-npc]').first.scroll_into_view_if_needed(); shot(pg, f'{w}_dossier'); n0 = pg.locator('#sdCard .pd-rw.open').count(); pg.locator('#sdCard .gd-frow button[data-npc]').first.click(); pg.wait_for_timeout(300)
        if not shown(pg): out.append(f'{w}: a name in a fight doesn’t open the panel')
        if pg.locator('#sdCard .pd-rw.open').count() != n0: out.append(f'{w}: pressing a name opened its fight')
        if errs: out.append(f'{w}: page errors {errs[:2]}')
        ctx.close()
    return out

def c_esi(b, html):
    ctx, pg, errs = start(b, html); out = []; n = [0]
    def dead(r): n[0] += 1; r.fulfill(status=503, body='{}')
    pg.route(re.compile(TYPE % 30196), dead); press(pg, 30196); pg.wait_for_function("() => /\\(ESI-/.test(document.querySelector('.npc-v').textContent)", timeout=20000); pg.wait_for_timeout(1500); t = shown(pg); shot(pg, 'esi_refused')
    if n[0] != 1 or 'Press its name again to retry.' not in t or '(ESI-02)' not in t: out.append(f'refused: {n[0]} request(s), {t[-160:]!r}')
    pg.unroute(re.compile(TYPE % 30196)); press(pg, 30196)
    try: opened(pg)
    except Exception: out.append('pressed again after a failure: not read')
    held = []; pg.route(re.compile(TYPE % 30199), lambda r: held.append(r)); press(pg, 30199); pg.wait_for_timeout(200)
    if 'Reading it from EVE' not in shown(pg): out.append('no word that it is reading')
    press(pg, 24130); opened(pg); [r.fallback() for r in held]; pg.wait_for_timeout(400)
    if 'Gist Seraphim' not in pg.inner_text('.npc-h') or 'type 24130' not in pg.inner_text('.npc-h'): out.append(f'a late answer replaced the one pressed last: {pg.inner_text(".npc-h")!r}')
    held.clear(); pg.unroute(re.compile(TYPE % 30199)); pg.route(re.compile(TYPE % 30215), lambda r: held.append(r)); press(pg, 30215); pg.wait_for_timeout(200); pg.keyboard.press('Escape'); [r.fallback() for r in held]; pg.wait_for_timeout(400)
    if shown(pg) or pg.evaluate("() => document.querySelector('.npc-v').innerHTML"): out.append('closed before the answer: drawn anyway')
    if errs: out.append(f'page errors {errs[:2]}')
    ctx.close(); return out

CASES = {'all': (c_all, 'every NPC in CCP’s data: damage, EHP, repairs and EWAR as worked out here; all draw'), 'sleepers': (c_sleepers, 'the 33 Sleepers equal the guide’s file'),
         'words': (c_words, 'chances, drones, ramp, superweapon, siege, smartbomb, nosferatu, jam, missing data'), 'guide': (c_guide, 'the Sites guide at 1440, 1024 and 390 px'),
         'places': (c_places, 'Last Kill and D-Scan'), 'dossier': (c_dossier, 'the dossier’s fights lost to NPCs'), 'esi': (c_esi, 'ESI refusing, slow, late')}
MUTANTS = [
    ('the missile’s multiplier left out', 'v: NPC_D.map(i => a(212, 1) * m(i))', 'v: NPC_D.map(i => m(i))', 'sleepers', {}),
    ('the newer armour repairs unread', 'nfx: 6884,', 'nfx: 1,', 'all', {}),
    ('the chance dropped', 'if(ch < 1) o.chance = ch;', '', 'words', {}),
    ('a chance of 0 drawn', 'if(!ch) continue;', '', 'words', {}),
    ('no chance given isn’t said', 'o.noChance = true;', '0;', 'words', {}),
    ('siege left out', "if(has([6885])){", "if(has([1])){", 'words', {}),
    ('a web’s range from the wrong attribute', "'web', 'tackle', 514,", "'web', 'tackle', 513,", 'all', {}),
    ('a press in the panel closes the guide', "closest('.ctx-menu, .npc-v')", "closest('.ctx-menu')", 'guide', {'widths': ((1440, 900),)}),
    ('Escape reaches the guide', 'ev.preventDefault(); ev.stopPropagation(); const d = npcV.el', 'ev.preventDefault(); const d = npcV.el', 'guide', {'widths': ((1440, 900),)}),
    ('the focus on the first of two', 'npcBtns(npcV.id)[npcV.nth]', 'npcBtns(npcV.id)[0]', 'guide', {'widths': ((1440, 900),)}),
    ('only the escalations’ ships in the notes', 'const ships = s.w.concat(s.esc)', 'const ships = s.esc', 'guide', {'widths': ((1440, 900),)}),
    ('a phone’s names spread the lines', 'button.npc-go{margin:-14px 0;}', '', 'guide', {'widths': ((390, 844),)}),
    ('the info panel’s close button beside its title', '.npc-r > button.x-close{margin:0;}', '.npc-r button.x-close{margin:0;}', 'guide', {'widths': ((1440, 900),)}),
    ('no overview name in the panel', "NPC_PILOT[npcV.id] ? `${NPC_PILOT[npcV.id]} in the overview` : ''", "''", 'guide', {'widths': ((1440, 900),)}),
    ('structures linked', 'npcs.has(a.ship_type_id))}</span>', 'true)}</span>', 'places', {'widths': (1440,)}),
    ('a late answer drawn', "mt = m > 0 ? await getType(m) : null;\n    if(gen !== npcV.gen) return;", "mt = m > 0 ? await getType(m) : null;", 'esi', {}),
    ('names replaced one by one', "return t.split(rx).map((x, i) => npcNameHtml(by.get(x), x, i % 2)).join('');", "let h = escapeHtml(t); for(const s of ships) h = h.replace(escapeHtml(s.n), npcGoHtml(s.id, s.n)); return h;", 'words', {}),
]

if __name__ == '__main__':
    only = [a[2:] for a in ARGS if a[2:] in CASES] or list(CASES)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for k in only:
            try: o = CASES[k][0](b, HTML)
            except Exception as e: o = [f'the check stopped: {str(e).splitlines()[0]}']
            for x in o: print('     ', x)
            check(not o, f'{k}: {CASES[k][1]}')
        for name, old, new, k, kw in ([] if '--no-mutants' in ARGS else MUTANTS):
            if k not in only: continue
            if PAGE.count(old) != 1: check(False, f'mutant "{name}": its line isn\'t in the page once'); continue
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f: f.write(PAGE.replace(old, new)); mp = f.name
            try:
                try: o = CASES[k][0](b, mp, **kw)
                except Exception as e: o = [f'the check stopped: {str(e).splitlines()[0]}']
                check(bool(o), f'mutant "{name}" fails ({(o or ["nothing"])[0][:110]})')
            finally: os.unlink(mp)
        b.close()
    print('FAILURES:', fails); sys.exit(1 if fails else 0)
