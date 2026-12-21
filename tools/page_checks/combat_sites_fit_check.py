"""The combat sites guide's fit check and gas sites (build queue 116, delivery 2; roadmap/combat-sites-d2-plan.md, mockup `Claude outputs/
combat_sites_fit_mockup.html`; the owner: "any chance we could let users pick or provide a fit to find out if it will be sufficient for the
site", "add gas sites to the tool as well please").

    PYFA_SRC=/path/to/Pyfa python3 -I tools/page_checks/combat_sites_fit_check.py [index.html]   -> 'FAILURES: N' (must be 0)

The page and the real data file are served from a made-up http origin (as combat_sites_check.py), ESI from pyfa's SDE (esi_from_sde.py). The
expected numbers are worked out here: kill times and armour lost by hand from the data file, the capacitor by pyfa's own eos/capSim.py
(tools/cap_sim_oracle.py, with startingCapacity, reload and t_max set), the cargo crystal's capacitor factor from the SDE (attr 317). Made-up
fits only (three saved My Fits, a Paladin with crystals only in cargo); made-up NPCs where a case needs numbers the data file hasn't.
  1. kill time: a made-up "you" (100 DPS of each type) on a Sleepless Warden alone and with another Warden repairing it, against
     armour / (eff - rep - rr) + hull / eff from the data file;
  2. damage drops in kill order: a made-up wave of two ships: the armour lost is the sum over the two segments;
  3. the capacitor carried: a made-up site of two waves through npcSite: each wave's end level as pyfa's simulator gives it from the
     level the wave before left (a neut that stops when its Sleeper dies: reload on, its clip its cycles until then; R2's refill to the
     wave's end), and the lowest level; a wave that runs dry hands 0 to the next;
  4. drones: a Gila's raw DPS is the estimate's own (drones in); the note names the drones' share; no drones, no drone sentence;
  5. the verdict stops at the first wave that stops you (a later wave's capacitor isn't reported; later waves "not reached"); "can't
     break" when your damage is under a ship's repairs;
  6. ESI refusing (503): a My Fit picked is worked out once (no request after its error), MYSHIP-02 and "Pick it again to retry"; picking
     it again tries once more;
  7. the picker: opens on the fit in use; Your DPS, every My Fit (most recent first, "in use"), Paste; Your DPS brings back the field with
     its kept value; a paste is used, not saved (dscanMyShips unchanged); a bad paste shows FIT-02;
  8. gas sites: C1 the 5 Perimeter ones, C3 those and the 2 Frontier ones, C6 the 2 Frontier and 2 Core ones (the wiki's ranges, written
     here); the Gas row; the guards' timing; "1 wave";
  9. the MWD line: a site with a scram in wave 1, an MWD fit says it, an afterburner fit doesn't;
  10. 1440 and 390 px with a fit open: no sideways scroll, 44 px targets on the phone, the menu inside the window; no page errors;
  11. cargo ammo (D10, R5): the Paladin's guns take the highest cargo guess, named in the box, and their capacitor need grows by its
      capNeedBonus; a fit with a charge loaded says nothing "from cargo";
  12. pulsed modules (D9): the Paladin's smartbombs and MWD are off the guide's capacitor and named in the note; the estimate's own best
      and bestWho unchanged;
  13. one repairer off (D11): a made-up fit with two capacitor repairers and a neut wave: dry with both, holds with one: the wave's line
      and the verdict say so; heavier neuts: dry with one too, "runs dry" kept; an ASB-only fit never retries;
  14. Vast Frontier Reservoir (D8): one wave checked; "Wave 2: ships not reported".
Build queue 121 (what lands on you; roadmap/combat-sites-d3-plan.md section 12, build 1). The expected numbers are a Python port of pyfa's own
hit, missile, web and stacking formulas (graphs/data/fitDamageStats/calc/application.py, eos/calc.py) on CCP's attributes read here from the SDE,
not from the data file's new field:
  15. the share landing on a still battleship, a moving cruiser and a webbed frigate for a Sleeper of each size and a sentry tower (30 km assumed);
      orbit speed, not chase speed; each Sleeper's own missile multipliers; no `a` (an older data file) or no speed: raw;
  16. a dead webber frees you: the armour lost is the sum over the two segments at their own speeds; two webs stack; your web resistance counts;
      an MWD is off (neither its speed nor its signature); a scram takes a scrammable module's signature off;
  17. no fit takes over 1.5% more than raw in any wave of any site, and a fit that moves takes less somewhere;
  18. drugs: a "Name x2" line is taken by the guide as pyfa applies the bare line; one per slot, the first listed; a bare one keeps its slot; a module set
      to "No charge" stays empty and a picked charge isn't aboard; the fit's own estimate and input don't move; the box names them;
  19. "barely hit" against the port, every ship of the site, with the fit's own guns; closer in when you're faster; the smartbombs' sentence; a name is a button;
  20. "about N lands on you" (N the port's), "all of it lands", "armor full", the note.
Mutants (each must fail a case): below, MUTANTS.
"""
import sys, os, re, json, tempfile, subprocess, copy, math
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from esi_from_sde import route_all, run_async
from off_downtime import off_downtime
HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(REPO, 'index.html')))
PAGE = open(HTML, encoding='utf-8').read()
DATA_TEXT = open(os.path.join(REPO, 'data', 'wh-sites.json'), encoding='utf-8').read()
DATA = json.loads(DATA_TEXT)
PYFA = os.environ.get('PYFA_SRC') or sys.exit('FAIL set PYFA_SRC (the manifest\'s pyfa commit)\nFAILURES: 1')
ORIGIN = 'http://tv-sites.test'
fails = 0
def check(ok, msg):
    global fails
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails += 1

def oracle(cases):
    """pyfa's own simulator on the cases (tools/cap_sim_oracle.py)."""
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f: json.dump(cases, f); p = f.name
    try: return {o['id']: o for o in json.loads(subprocess.check_output([sys.executable, '-I', os.path.join(REPO, 'tools', 'cap_sim_oracle.py'), p], env=dict(os.environ, PYFA_SRC=PYFA)))}
    finally: os.unlink(p)
def regen(C, rech, c, sec):
    return (1 + (math.sqrt(max(0, c) / C) - 1) * math.exp(-sec * 5000 / rech)) ** 2 * C

# ---- made-up fits (no real names; the page's own EFT parser and pyfa's SDE through the stand-in)
GILA = "[Gila, C3 passive]\nDrone Damage Amplifier II\nDrone Damage Amplifier II\nDamage Control II\n\nLarge Shield Extender II\nLarge Shield Extender II\nMultispectrum Shield Hardener II\nMultispectrum Shield Hardener II\n10MN Afterburner II\n\nRapid Light Missile Launcher II, Scourge Fury Light Missile\nRapid Light Missile Launcher II, Scourge Fury Light Missile\nRapid Light Missile Launcher II, Scourge Fury Light Missile\nRapid Light Missile Launcher II, Scourge Fury Light Missile\n\nMedium Core Defense Field Purger II\nMedium Core Defense Field Purger II\nMedium Core Defense Field Purger II\n\n\nHammerhead II x2\n"
RATTLE = "[Rattlesnake, C4 sites]\nDrone Damage Amplifier II\nDrone Damage Amplifier II\nDrone Damage Amplifier II\nDamage Control II\n\nLarge Shield Extender II\nLarge Shield Extender II\nMultispectrum Shield Hardener II\nMultispectrum Shield Hardener II\nMultispectrum Shield Hardener II\nLarge Shield Extender II\n500MN Microwarpdrive II\n\nCruise Missile Launcher II, Scourge Fury Cruise Missile\nCruise Missile Launcher II, Scourge Fury Cruise Missile\nCruise Missile Launcher II, Scourge Fury Cruise Missile\nCruise Missile Launcher II, Scourge Fury Cruise Missile\nCruise Missile Launcher II, Scourge Fury Cruise Missile\n\nLarge Core Defense Field Purger II\nLarge Core Defense Field Purger II\nLarge Core Defense Field Purger II\n\n\nGecko x2\n"
VEXOR = "[Vexor, C1 active]\nDamage Control II\nMedium Armor Repairer II\nMedium Armor Repairer II\nEnergized Adaptive Nano Membrane II\nDrone Damage Amplifier II\n\n10MN Afterburner II\nCap Recharger II\nCap Recharger II\n\nHeavy Neutron Blaster II, Void M\nHeavy Neutron Blaster II, Void M\nHeavy Neutron Blaster II, Void M\n\nMedium Auxiliary Nano Pump I\nMedium Auxiliary Nano Pump I\nMedium Capacitor Control Circuit I\n\n\nHammerhead II x5\n"
PALADIN = "[Paladin, cargo crystals]\nLarge Armor Repairer II\nLarge Armor Repairer II\nEnergized Adaptive Nano Membrane II\nDamage Control II\nHeat Sink II\nHeat Sink II\nHeat Sink II\n\n500MN Microwarpdrive II\nCap Recharger II\nCap Recharger II\nCap Recharger II\n\nMega Pulse Laser II\nMega Pulse Laser II\nMega Pulse Laser II\nMega Pulse Laser II\nLarge EMP Smartbomb II\nLarge EMP Smartbomb II\n\nLarge Capacitor Control Circuit I\nLarge Capacitor Control Circuit I\n\n\n\nConflagration L x8\nScorch L x8\n"
BASTION = "[Paladin, still]\nLarge Armor Repairer II\nLarge Armor Repairer II\nEnergized Adaptive Nano Membrane II\nDamage Control II\nHeat Sink II\nHeat Sink II\nHeat Sink II\n\nCap Recharger II\nCap Recharger II\nCap Recharger II\n\nMega Pulse Laser II, Conflagration L\nMega Pulse Laser II, Conflagration L\nMega Pulse Laser II, Conflagration L\nMega Pulse Laser II, Conflagration L\nBastion Module I\nLarge EMP Smartbomb II\nLarge EMP Smartbomb II\n\nLarge Capacitor Control Circuit I\nLarge Capacitor Control Circuit I\n\n\n\nScorch L x8\nAgency 'Hardshell' TB5 Dose II x2\n"
def rec(i, eft, ship, fit, tid, used):
    return {'v': 1, 'id': i, 'eft': eft, 'shipName': ship, 'fitName': fit, 'shipTypeId': tid, 'usedAt': used, 'savedAt': used}
MY = {'v': 2, 'inUse': 'mgila', 'use': False, 'fits': [rec('mgila', GILA, 'Gila', 'C3 passive', 17715, '2026-12-20T08:00:00Z'),
      rec('mrattle', RATTLE, 'Rattlesnake', 'C4 sites', 17918, '2026-12-19T08:00:00Z'), rec('mvexor', VEXOR, 'Vexor', 'C1 active', 626, '2026-12-18T08:00:00Z'),
      rec('mpal', PALADIN, 'Paladin', 'cargo crystals', 28659, '2026-12-17T08:00:00Z')]}

# ---- the wiki's gas groups, written here (not from the data file): Perimeter C1-C4, Frontier C3-C6, Core C5-C6
PERIM = ['Barren Perimeter Reservoir', 'Minor Perimeter Reservoir', 'Ordinary Perimeter Reservoir', 'Sizable Perimeter Reservoir', 'Token Perimeter Reservoir']
FRONT = ['Bountiful Frontier Reservoir', 'Vast Frontier Reservoir']
CORE = ['Instrumental Core Reservoir', 'Vital Core Reservoir']
GAS_WANT = {c: sorted((PERIM if c <= 4 else []) + (FRONT if c >= 3 else []) + (CORE if c >= 5 else [])) for c in range(1, 7)}

S = DATA['ships']; SHIP = {s['n']: s for s in S}
def kill_sec(out, s, rr):
    t = 0.0
    for k in range(3):
        hp, res = s['L'][k]
        if not hp > 0: continue
        eff = sum(o * r for o, r in zip(out, res)); net = eff - ((s['rep'] + rr) if k == 1 else 0)
        if net <= 0: return float('inf')
        t += hp / net
    return t
# ---- 121: pyfa's formulas, ported here by hand, on CCP's attributes read here
sys.path.insert(0, os.path.join(REPO, 'tools'))
import pyfa_sde as SDE
def ccp(tid): return {SDE.aname(x['attributeID']): x['value'] for x in SDE.td[str(tid)]['dogmaAttributes']}
def range_f(o, f, d): return 0.5 ** ((max(0, d - o) / f) ** 2) if f > 0 else float(d <= o)
def turret(o, f, trk, osig, d, va, ra, vt, angle, rt, sig):
    ang = abs(va - vt * math.sin(math.radians(angle))) / (ra + d + rt)
    c = range_f(o, f, d) * 0.5 ** ((ang * osig / (trk * sig)) ** 2); w = min(c, 0.01); n = c - w
    return 3 * w + (n * ((0.01 + c) / 2 + 0.49) if n > 0 else 0)
def missile(rng, er, ev, drf, d, vt, sig): return 0 if d > rng else min([1, sig / er] + ([(ev * sig / (er * vt)) ** drf] if vt > 0 else []))
def stack(mults):   # pyfa's penalised product, all of one sign here
    v = 1.0
    for i, m in enumerate(sorted(mults, key=lambda m: -abs(m - 1))): v *= 1 + (m - 1) * math.exp(-i * i / 7.1289)
    return v
def lands(name, vt, sig, rt, chase=False):
    """What `name` lands by type on a target of that speed, signature and radius, from its orbit, every direction averaged."""
    s = SHIP[name]; a = ccp(s['id']); d = a.get('entityFlyRange', 0) or 30000; va = a.get('maxVelocity' if chase else 'entityCruiseSpeed', 0); ra = SDE.types[str(s['id'])]['radius']
    A = range(0, 360, 30) if vt > 0 else [0]
    g = sum(turret(a['maxRange'], a['falloff'], a['trackingSpeed'], a['optimalSigRadius'], d, va, ra, vt, x, rt, sig) for x in A) / len(A); m = 0
    if s['dt'][2] + s['dt'][3] > 0:
        k = ccp(int(a['entityMissileTypeID'])); u = lambda n: a['missileEntity' + n + 'Multiplier']
        m = missile(k['maxVelocity'] * u('Velocity') * k['explosionDelay'] / 1000 * u('FlightTime'), k['aoeCloudSize'] * u('AoeCloudSize'), k['aoeVelocity'] * u('AoeVelocity'), k['aoeDamageReductionFactor'], d, vt, sig)
    return [s['dt'][0] * g, s['dt'][1] * g, s['dt'][2] * m, s['dt'][3] * m]
# a site with a scram in wave 1, C3-C5 (case 9)
SCRAM_SITE = next((s for s in DATA['sites'] if 3 <= s['c'] <= 5 and s['k'] == 'a' and any(S[i]['scr'] == 2 for _, _, i, _ in s['w'][0])), None)

def start(b, html, w, errs, h=900, esi=True, data=None, my=True):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': h}, is_mobile=w < 700, has_touch=w < 700)
    hits = {'esi': 0}
    base = os.path.dirname(html)
    def route(r):
        u = urlparse(r.request.url)
        path = u.path.lstrip('/')
        if path == 'data/wh-sites.json': return r.fulfill(status=200, content_type='application/json', body=(data or DATA_TEXT).encode('utf-8'))
        f = os.path.join(base, path)
        if os.path.isfile(f) and os.path.dirname(os.path.abspath(f)) == base: return r.fulfill(status=200, content_type='text/html', body=off_downtime(open(f, encoding='utf-8').read())[0].encode('utf-8'))
        return r.fulfill(status=404, body='')
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    if esi: route_all(pg)
    else:
        def down(r):
            if re.search(r'/universe/(ids|types|groups)/', r.request.url): hits['esi'] += 1   # the fit's own lookups (the tab also asks /universe/names/ for itself)
            return r.fulfill(status=503, body='down')
        pg.route(re.compile(r'https://esi\.evetech\.net/.*'), down); pg.route(re.compile(r'https://images\.evetech\.net/.*'), lambda r: r.fulfill(status=404, body=''))
    pg.route(f'{ORIGIN}/**', route)
    pg.goto(f'{ORIGIN}/{os.path.basename(html)}'); pg.evaluate("localStorage.clear()")
    if my: pg.evaluate(f"localStorage.setItem('dscanMyShips', {json.dumps(json.dumps(MY))}); localStorage.setItem('tvWhCsDps', JSON.stringify({{v: 1, c3: 777}}))")
    pg.reload(); pg.wait_for_timeout(400)
    pg.evaluate("switchTab('wh')"); pg.wait_for_timeout(200)
    return ctx, pg, hits

SEED = """(c) => { const T = whTable(); let id = null; for(let i = 0; i < T.ids.length; i++){ if(WH_CLS_KEY[T.cls[i]] === c && /^J\\d{6}$/.test(T.names[i])){ id = T.ids[i]; break; } }
  whSeen(id, Date.now() - 60e3, false); whSave(); whSelect(id); whState().drawKey = ''; return id; }"""
def open_sites(pg): pg.click('[data-wh-pop="sites"]'); pg.wait_for_timeout(300)
def pick(pg, cls, site, view='site'):
    pg.click(f'[data-wh-cs-cls="{cls}"]'); pg.wait_for_timeout(60)
    if pg.locator('[data-wh-cs-back]').is_visible(): pass
    pg.click(f'[data-wh-cs-site="{site}"]'); pg.wait_for_timeout(60)
    if view == 'trig': pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(60)
def wait_fit(pg, t=120000):
    pg.wait_for_function("() => { const y = document.querySelector('.wh-cs-you'); return !y || !y.textContent.includes('Working out'); }", timeout=t)
    pg.wait_for_timeout(100)
YOU = "() => (document.querySelector('.wh-cs-you') || {}).textContent || ''"
def menu_pick(pg, label_start):
    pg.click('[data-wh-cs-fit]'); pg.wait_for_timeout(120)
    items = pg.locator('.ctx-menu [data-ctx-i]').all_inner_texts()
    k = next((i for i, x in enumerate(items) if x.lstrip('✓ ').startswith(label_start)), None)
    if k is None: return items
    pg.click(f'.ctx-menu [data-ctx-i="{k}"]'); pg.wait_for_timeout(150)
    return items

# a made-up "you" in the page (unit cases): out per type, layers [[hp, res, reps]], the capacitor
# 121: o.pt = {v, sig, r, on: {v, sig}, res (web resistance), scr (a scrammable module's signature multiplier)} gives it a speed and a signature
MKYOU = """(o) => { const D = ['em', 'therm', 'kin', 'exp'], res = (a) => Object.fromEntries(D.map((d, i) => [d, a[i]]));
  const L = (o.layers || [[0, [1, 1, 1, 1], []], [o.armor || 1e5, o.ares || [1, 1, 1, 1], o.reps || []], [o.hull || 1e5, [1, 1, 1, 1], []]]);
  const pool = (m) => ({mult: 1, pen: m ? {default: [m]} : {}, forced: null, preInc: 0, postInc: 0}), P = o.pt, va = (v, sig) => ({maxVelocity: {base: v, pool: pool(), scrammed: []},
    signatureRadius: {base: sig, pool: pool(P.scr), scrammed: P.scr ? [{group: 'default', mult: P.scr}] : []}});
  const est = P ? {projectedTarget: {isFit: true, radius: P.r, disallowOffensiveModifiers: false, resist: {2115: P.res === undefined ? 1 : P.res}, variants: {on: P.on ? va(P.on.v, P.on.sig) : null, off: va(P.v, P.sig)}},
    application: Object.assign({weapons: [], drones: [], fighters: [], radius: P.r, lockRange: 2e5, droneControlRange: 6e4}, o.app)} : undefined;
  return {est, cands: o.cands || null, out: res(o.out || [100, 100, 100, 100]), dps: (o.out || [100, 100, 100, 100]).reduce((a, b) => a + b, 0), droneDps: 0, ammo: null, mwd: false, prop: o.prop || null, ewr: 1,
    pulsed: {sb: 0, prop: 0}, si: o.si || null, def: {layers: L.map(([hp, r, reps], k) => ({key: ['shield', 'armor', 'hull'][k], hp, res: res(r), rep: 0, reps, passive: 0})), capSec: Infinity}}; }"""

def unit_cases(pg, parts):
    out = []; ev = pg.evaluate
    ev(f"() => {{ window.__mk = {MKYOU}; }}")
    # 1. kill time
    if 'kill' in parts:
        w = SHIP['Sleepless Warden']; want = (kill_sec([300] * 4, w, 0), kill_sec([300] * 4, w, w['rr']))
        got = ev("() => { const s = whCs.data.ships.find(x => x.n === 'Sleepless Warden'), y = __mk({out: [300, 300, 300, 300]}); return [npcKillSec(y, s, 0), npcKillSec(y, s, s.rr)]; }")
        if not (w['rr'] > 0 and all(x < float('inf') for x in want)) or any(g is None or abs(g - x) > 1e-6 * x for g, x in zip(got, want)): out.append(f'Sleepless Warden kill time {got}, by hand {want} (its remote repair {w["rr"]})')
    # 2. damage drops in kill order
    if 'order' in parts:
        A = {'n': 'A', 'dt': [10, 10, 10, 10], 'L': [[0, [1] * 4], [1000, [1] * 4], [500, [1] * 4]], 'rep': 0, 'rr': 0, 'scr': 0}
        B = {'n': 'B', 'dt': [20, 0, 0, 0], 'L': [[0, [1] * 4], [2000, [1] * 4], [1000, [1] * 4]], 'rep': 0, 'rr': 0, 'scr': 0}
        kA, kB = 1500 / 400, 3000 / 400; want = (40 + 20) * 0.5 * kA + 20 * 0.5 * kB
        got = ev("([A, B]) => { const y = __mk({ares: [0.5, 0.5, 0.5, 0.5]}), r = npcWave(y, [A, B], 0); return [r.clear, (1 - r.low[1]) * 1e5, r.low[0]]; }", [A, B])
        if abs(got[0] - (kA + kB)) > 1e-6 or abs(got[1] - want) > 1e-6 or got[2] != 1: out.append(f'two ships in kill order: clear {got[0]} armour lost {got[1]}, by hand {kA + kB} and {want}')
    # 3. the capacitor carried, against pyfa's own simulator
    if 'cap' in parts:
        C, RECH = 1000.0, 300000
        best = [[10000, 100.0, 0, False, 0, False]]
        N = {'n': 'neut', 'dt': [0, 0, 0, 0], 'L': [[0, [1] * 4], [4000, [1] * 4], [0, [1] * 4]], 'rep': 0, 'rr': 0, 'scr': 0, 'na': 50.0, 'nc': 10000}   # dies at 10 s
        T = {'n': 'tough', 'dt': [0, 0, 0, 0], 'L': [[0, [1] * 4], [20000, [1] * 4], [0, [1] * 4]], 'rep': 0, 'rr': 0, 'scr': 0}               # then 50 s more
        got = ev("""([si, N, T]) => { const y = __mk({si}); const w = [[1, 1, 0, 0], [1, 1, 1, 0]], f = whCsOrder(w)[0][2];
          const R = npcSite(y, [w, w], (i) => i === f ? N : T); return R.map(r => [r.clear, r.cap, r.capLow, r.capEmpty]); }""",
          [{'capacity': C, 'rechargeMs': RECH, 'best': best, 'who': [{}]}, N, T])
        o1 = oracle([{'id': 'w1', 'capacity': C, 'rechargeMs': RECH, 'drains': best + [[10000, 50.0, 1, True, 1e12, False]], 'start': C, 'reload': True, 'tMaxMs': 60000, 'ends': True}])['w1']
        end1 = regen(C, RECH, o1['capEnd'], 60 - o1['capAtMs'] / 1000)
        o2 = oracle([{'id': 'w2', 'capacity': C, 'rechargeMs': RECH, 'drains': best + [[10000, 50.0, 1, True, 1e12, False]], 'start': end1, 'reload': True, 'tMaxMs': 60000, 'ends': True}])['w2']
        end2 = regen(C, RECH, o2['capEnd'], 60 - o2['capAtMs'] / 1000)
        want = [[60, end1, o1['capLow'], None], [60, end2, o2['capLow'], None]]
        if len(got) != 2 or any(abs(g[0] - x[0]) > 1e-6 or abs(g[1] - x[1]) > 1e-6 or abs(g[2] - x[2]) > 1e-6 or g[3] is not None for g, x in zip(got, want)):
            out.append(f'the capacitor over two waves {got}, pyfa {want}')
        dry = ev("""([si, N, T]) => { const y = __mk({si}); const w = [[1, 1, 0, 0], [1, 1, 1, 0]], f = whCsOrder(w)[0][2];
          return npcSite(y, [w, w], (i) => i === f ? N : T).map(r => [r.capEmpty, r.cap]); }""",
          [{'capacity': C, 'rechargeMs': RECH, 'best': [[1000, 300.0, 0, False, 0, False]], 'who': [{}]}, N, T])
        o3 = oracle([{'id': 'w3', 'capacity': C, 'rechargeMs': RECH, 'drains': [[1000, 300.0, 0, False, 0, False], [10000, 50.0, 1, True, 1e12, False]], 'start': 0.0, 'reload': True, 'tMaxMs': 60000, 'ends': True}])['w3']
        if not (dry[0][0] is not None and dry[1][0] is not None and abs(dry[1][0] - o3['timeToEmptySec']) < 1e-6):
            out.append(f'a wave that runs dry hands 0 to the next: {dry}, pyfa from 0 empties at {o3["timeToEmptySec"]}')
    # 5. the verdict stops at the first wave that stops you
    if 'verdict' in parts:
        v = ev("""() => { const you = {si: {capacity: 1000}, mwd: false}, s = {w: [1, 2, 3]};
          const R = [{clear: 90, low: [1, 0.5], capLow: 800, capEmpty: null, scram: false}, {dead: 110, at: 0, low: [2, 0], capLow: 600, capEmpty: null, scram: false},
            {clear: 30, low: [0, 1], capLow: 0, capEmpty: 20, scram: true}];
          const R2 = [R[0], Object.assign({}, R[1], {dead: undefined, stuck: {n: 'Sleepless Warden'}})];
          return [whFcVerdict(s, you, R), whFcYwHtml(R, 2), whFcVerdict(s, you, R2), npcKillSec(__mk({out: [1, 1, 1, 1]}), whCs.data.ships.find(x => x.n === 'Sleepless Warden'), 0)]; }""")
        if not v[0].startswith('Breaks in wave 2 at 1:50.') or 'wave 3' in v[0] or 'lowest about 60%' not in v[0]: out.append(f'the verdict should stop at wave 2: {v[0]!r}')
        if 'not reached' not in v[1]: out.append(f'wave 3 after the stop: {v[1]!r}')
        if not v[2].startswith('Can’t finish wave 2: the Sleepless Warden’s repairs outheal you.'): out.append(f'"can\'t break": {v[2]!r}')
        if v[3] not in (None, float('inf')): out.append(f'4 DPS on a Sleepless Warden should never kill it (Infinity), not {v[3]}')
    # 15. what lands on you
    near = lambda g, w: all(abs(x - y) <= 1e-5 * max(1, y)   # the data file keeps 3 decimals
                             for x, y in zip(g, w))
    if 'lands' in parts:
        BB, CR, FR = {'v': 0, 'sig': 420, 'r': 400}, {'v': 0, 'sig': 145, 'r': 150, 'on': {'v': 627, 'sig': 145}}, {'v': 0, 'sig': 48, 'r': 40, 'on': {'v': 1184, 'sig': 48}}
        web = 1184 * 0.4
        for name in ('Emergent Patroller', 'Awakened Sentinel', 'Sleepless Sentinel', 'Sleepless Escort', 'Vigilant Sentry Tower'):
            for what, pt, others, vt, sig, rt in (('a still battleship', BB, [], 0, 420, 400), ('a moving cruiser', CR, [], 627, 145, 150), ('a webbed frigate', FR, ['Emergent Sentinel'], web, 48, 40)):
                if others == [] and SHIP[name]['web'] and vt: continue   # a webber webs you itself: case 16
                n = len(others) + (SHIP[name]['web'] > 0); v = vt if n < 2 else 1184 * stack([0.4] * 2)
                got = ev("""([n, o, pt]) => { const f = (x) => whCs.data.ships.find(s => s.n === x), y = __mk({pt, prop: 'afterburner'}); return npcLands(y, npcMe(y, [n, ...o].map(f)), f(n)); }""", [name, others, pt])
                w = lands(name, v, sig, rt)
                if not near(got, w): out.append(f'{name} on {what}: {got}, the port {w}')
        a, b_ = lands('Sleepless Sentinel', 0, 420, 400), lands('Sleepless Sentinel', 0, 420, 400, True)
        if not (a[0] > 3 * b_[0]): out.append(f'the case can\'t tell orbit speed from chase speed: {a[0]} and {b_[0]}')
        raw = ev("""([pt]) => { const s = whCs.data.ships.find(x => x.n === 'Sleepless Sentinel'), old = Object.assign({}, s); delete old.a; const y = __mk({pt, prop: 'afterburner'}), z = __mk({});
          return [npcLands(y, npcMe(y, [old]), old), npcLands(z, npcMe(z, [s]), s), s.dt]; }""", [FR])
        if raw[0] != raw[2] or raw[1] != raw[2]: out.append(f'without the new field, or without a speed, their damage stays raw: {raw}')
    # 16. webs, scrams, your MWD
    if 'webs' in parts:
        W, T, sig = 'Emergent Sentinel', 'Sleepless Patroller', 125.0; pt = {'v': 200, 'sig': sig, 'r': 150, 'on': {'v': 900, 'sig': sig}}
        kW = kill_sec([400] * 4, SHIP[W], 0); kT = kill_sec([400] * 4, SHIP[T], SHIP[W]['rr'] * 0)
        want = (sum(lands(W, 360, sig, 150)) + sum(lands(T, 360, sig, 150))) * kW + sum(lands(T, 900, sig, 150)) * kT
        got = ev("""([W, T, pt]) => { const f = (x) => whCs.data.ships.find(s => s.n === x), y = __mk({pt, prop: 'afterburner', out: [400, 400, 400, 400], armor: 1e7}), r = npcWave(y, [f(W), f(T)], 0);
          return [(1 - r.low[1]) * 1e7, r.clear, r.lands, r.raw]; }""", [W, T, pt])
        if abs(got[0] - want) > 1e-5 * want or abs(got[1] - kW - kT) > 1e-6: out.append(f'a dead webber frees you: armour lost {got[0]} in {got[1]} s, by hand {want} in {kW + kT}')
        l0 = sum(lands(W, 360, sig, 150)) + sum(lands(T, 360, sig, 150)); r0 = sum(SHIP[W]['dt']) + sum(SHIP[T]['dt'])
        if abs(got[2] - l0) > 1e-6 * l0 or got[3] != r0: out.append(f'the wave line\'s two numbers {got[2:]}, by hand {[l0, r0]}')
        me = ev("""([pt]) => { const f = (x) => whCs.data.ships.find(s => s.n === x), go = (o, L) => { const m = npcMe(__mk(o), L.map(f)); return [m.speed, m.sig]; }, W = 'Emergent Sentinel';
          const mwd = Object.assign({}, pt, {on: {v: 2000, sig: 900}}), scr = Object.assign({}, pt, {scr: 2.5}), sc = whCs.data.ships.find(s => s.scr === 2).n;
          return {none: go({pt, prop: 'afterburner'}, ['Emergent Patroller']), one: go({pt, prop: 'afterburner'}, [W]), two: go({pt, prop: 'afterburner'}, [W, 'Awakened Sentinel']),
            res: go({pt: Object.assign({}, pt, {res: 0.5}), prop: 'afterburner'}, [W]), mwd: go({pt: mwd, prop: 'mwd'}, ['Emergent Patroller']),
            bloom: go({pt: scr}, ['Emergent Patroller']), scram: go({pt: scr}, [sc])}; }""", [pt])
        wm = {'none': [900, sig], 'one': [360, sig], 'two': [900 * stack([0.4, 0.4]), sig], 'res': [630, sig], 'mwd': [200, sig], 'bloom': [200, sig * 2.5]}
        for k, w in wm.items():
            if not near(me[k], w): out.append(f'your speed and signature, {k}: {me[k]}, by hand {w}')
        if abs(me['scram'][1] - sig) > 1e-6: out.append(f'a scram takes a scrammable module\'s signature off: {me["scram"]}')
    # 19 (made-up guns). closer in when you're faster
    if 'closer' in parts:
        gun = lambda o, f, trk: {'kind': 'turret', 'optimal': o, 'falloff': f, 'tracking': trk, 'optimalSigRadius': 125, 'typeDps': {'em': 100, 'therm': 0, 'kin': 0, 'exp': 0}}
        r = ev("""([g, far]) => { const s = whCs.data.ships.find(x => x.n === 'Sleepless Sentinel'), pt = {v: 50, sig: 125, r: 150, on: {v: 800, sig: 125}}, c = (l) => ({groups: [{options: l.map(aw => ({aw}))}]});
          return [npcBare(__mk({pt, cands: c([g])}), s), npcBare(__mk({pt, prop: 'afterburner', cands: c([g])}), s), npcBare(__mk({pt, cands: c([g, far])}), s), npcBare(__mk({pt, cands: {groups: []}}), s)]; }""",
          [gun(3000, 2000, 100), gun(40000, 10000, 100)])
        if r != [True, False, False, False]: out.append(f'guns of 3 km on a Sleepless Sentinel at 19 km: barely hit when slower, not when faster, not with longer ammo aboard, no guns nothing: {r}')
    # 20. the words
    if 'words' in parts:
        t = ev("() => [whFcLowTxt([1, 1]), whFcLowTxt([0, 1]), whFcLowTxt([1, 0.996]), whFcLowTxt([1, 0.5]), whFcLowTxt([0, 0.7]), whFcPl(['A']), whFcPl(['A', 'B']), whFcPl(['A', 'B', 'C'])]")
        if t != ['armor full', 'shield untouched', 'armor full', 'armor down to 50%', 'shield down to 70%', 'As', 'As and Bs', 'As, Bs and Cs']: out.append(f'the tank\'s words: {t}')
    # 13. one repairer off
    if 'oneoff' in parts:
        C, RECH = 1000.0, 60000   # peak recharge 2.5 x 1000 / 60 = 41.7 GJ/s: both repairers (32) and the neut (12) run it dry, one (16 + 12) holds
        si = {'capacity': C, 'rechargeMs': RECH, 'best': [[10000, 160.0, 0, False, 0, False]] * 2, 'who': [{'tid': 7, 'grp': 'Armor Repair Unit'}] * 2}
        reps = [{'layer': 'armor', 'rate': 140.0, 'qty': 2, 'name': 'Made-up Repairer', 'moduleId': 7}]
        Wv = {'n': 'neuter', 'dt': [25, 25, 25, 25], 'L': [[0, [1] * 4], [240000, [1] * 4], [0, [1] * 4]], 'rep': 0, 'rr': 0, 'scr': 0, 'na': 120.0, 'nc': 10000}   # 600 s
        r = ev("""([si, reps, Wv]) => { const y = __mk({si, reps, armor: 30000, hull: 1}); const w = [[1, 1, 0, 0]];
          const R = npcSite(y, [w], () => Wv); return [R[0].oneOff || null, R[0].dead === undefined && !R[0].stuck, R[0].capEmpty, whFcVerdict({w: [1]}, y, R)]; }""", [si, reps, Wv])
        if r[0] != 'Made-up Repairer' or not r[1] or r[2] is not None or 'Wave 1: turn one repairer off for the neuts: holds' not in r[3]:
            out.append(f'dry with both repairers, holds with one: {r}')
        Wv2 = dict(Wv, na=300.0)
        r2 = ev("([si, reps, Wv]) => { const y = __mk({si, reps, armor: 30000, hull: 1}); return npcSite(y, [[[1, 1, 0, 0]]], () => Wv).map(r => [r.oneOff || null, r.capEmpty]); }", [si, reps, Wv2])
        if r2[0][0] is not None or r2[0][1] is None: out.append(f'dry with one repairer off too: "runs dry" kept {r2}')
        asb = [{'layer': 'armor', 'rate': 140.0, 'qty': 2, 'name': 'Made-up ASB', 'moduleId': 7, 'asb': {'clip': 9, 'cycleSec': 4, 'reloadSec': 60, 'cycles': 1e9}}]
        r3 = ev("([si, reps]) => npcOneOff(__mk({si, reps}))", [si, asb])
        if r3 is not None: out.append('an ASB-only fit should never retry')
    # 14. Vast
    if 'vast' in parts:
        v = ev("""() => { const s = whCs.data.sites.find(x => x.n === 'Vast Frontier Reservoir' && x.c === 3);
          return [s.w.length, s.unk, whFcVerdict(s, {si: null, mwd: false}, [{clear: 120, low: [1, 0.9], capLow: 0, capEmpty: null, scram: false, capNone: true}])]; }""")
        if v[0] != 1 or v[1] != 1 or 'Wave 2: ships not reported.' not in v[2]: out.append(f'Vast Frontier Reservoir: {v}')
    return out

def fit_cases(b, html, parts, errs, data=None):
    out = []
    ctx, pg, hits = start(b, html, 1440, errs, data=data); ev = pg.evaluate
    ev(SEED, 'c3'); pg.wait_for_timeout(150); open_sites(pg)
    out += unit_cases(pg, parts)
    # 8. gas sites
    if 'gas' in parts:
        for c in (1, 3, 6):
            pg.click(f'[data-wh-cs-cls="c{c}"]'); pg.wait_for_timeout(60)
            got = ev("() => { const h = [...document.querySelectorAll('.wh-cs-list > *')]; let on = false; const L = []; for(const x of h){ if(x.matches('.wh-sub')) on = x.textContent === 'Gas sites'; else if(on) L.push(x.dataset.whCsSite); } return L.sort(); }")
            if got != GAS_WANT[c]: out.append(f'C{c} gas sites {got}, the wiki\'s ranges {GAS_WANT[c]}')
        pg.click('[data-wh-cs-cls="c5"]'); pg.wait_for_timeout(60)
        li = ev("() => (document.querySelector('[data-wh-cs-site=\"Vital Core Reservoir\"] span') || {}).textContent || ''")
        if not li.startswith('1 wave ·'): out.append(f'a one-wave site says "1 wave": {li!r}')
        pick(pg, 'c5', 'Vital Core Reservoir')
        det = ev("() => document.querySelector('.wh-cs-det').textContent")
        if 'GasC320 × 2,000 · C540 × 24,000' not in det.replace('\n', ''): out.append(f'the Gas row (C320 × 2,000 · C540 × 24,000): {det[:200]!r}')
        if '15–20 minutes' not in det or 'One wave of Sleepers guarding the gas' not in det: out.append('a gas site: its guards\' timing and "One wave of Sleepers guarding the gas"')
    # 7. the picker
    if 'picker' in parts:
        pick(pg, 'c3', DATA['sites'][[s['c'] for s in DATA['sites']].index(3)]['n'])
        if not ev(YOU).startswith('Gila · C3 passive'): out.append(f'the picker should open on the fit in use: {ev(YOU)[:60]!r}')
        items = menu_pick(pg, 'Your DPS')
        want = ['Your DPS (type it)', '✓ Gila · C3 passive in use', 'Rattlesnake · C4 sites', 'Vexor · C1 active', 'Paladin · cargo crystals', 'Paste a fit…']
        if [x.replace('\n', ' ').strip() for x in items] != want: out.append(f'the picker lists {items}, want {want}')
        if ev("() => (document.querySelector('[data-wh-cs-dps]') || {}).value") != '777': out.append('Your DPS should come back with its kept value (777)')
        before = ev("() => localStorage.getItem('dscanMyShips')")
        menu_pick(pg, 'Paste'); pg.fill('[data-wh-cs-paste]', 'not a fit'); pg.click('[data-wh-cs-use]'); wait_fit(pg)
        if '(FIT-02)' not in ev(YOU): out.append(f'a bad paste should show FIT-02: {ev(YOU)[:120]!r}')
        pg.fill('[data-wh-cs-paste]', VEXOR.replace('[Vexor, C1 active]', '[Vexor, pasted one]')); pg.click('[data-wh-cs-use]'); wait_fit(pg)
        y = ev(YOU)
        if not y.startswith('Vexor · pasted one (pasted)') or 'DPS raw' not in y: out.append(f'a paste is used: {y[:100]!r}')
        if ev("() => localStorage.getItem('dscanMyShips')") != before: out.append('a pasted fit must not be saved (dscanMyShips changed)')
        if 'from cargo' in y: out.append('a fit with charges loaded says nothing "from cargo"')
    # 4. drones
    if 'drones' in parts:
        pick(pg, 'c3', DATA['sites'][[s['c'] for s in DATA['sites']].index(3)]['n'])
        menu_pick(pg, 'Gila'); wait_fit(pg)
        d = ev("() => { const y = whFcYou(), e = y.est, sum = (L) => (L || []).reduce((a, x) => a + x.dps, 0); return [y.dps, e.dpsFixed, y.droneDps, sum(e.application.drones), whFcNoteTxt(y), whFcNoteTxt(Object.assign({}, y, {droneDps: 0}))]; }")
        if abs(d[0] - d[1]) > 1.01: out.append(f'the Gila\'s raw DPS {d[0]} should be the estimate\'s own {d[1]} (drones in)')
        if not (d[2] > 0 and abs(d[2] - d[3]) < 1e-6 and f'Sleepers shoot drones: {round(d[2]):,} of your DPS is drones.' in d[4]): out.append(f'the drone sentence: {d[4]!r} ({d[2]} vs {d[3]})')
        if 'drones' in d[5]: out.append('no drones, no drone sentence')
    # 9. the MWD line
    if 'mwd' in parts and SCRAM_SITE:
        c = 'c' + str(SCRAM_SITE['c'])
        pick(pg, c, SCRAM_SITE['n'])
        menu_pick(pg, 'Rattlesnake'); wait_fit(pg); r = ev(YOU)
        menu_pick(pg, 'Gila'); wait_fit(pg); g = ev(YOU)
        if 'switch your MWD off' not in r or 'MWD' in g: out.append(f'{SCRAM_SITE["n"]} (a scram in wave 1): the MWD fit says so, the afterburner fit not: {r[-160:]!r} / {g[-120:]!r}')
    # 11 and 12. the Paladin: cargo crystals and pulsed modules
    if 'cargo' in parts or 'pulsed' in parts:
        pick(pg, 'c3', DATA['sites'][[s['c'] for s in DATA['sites']].index(3)]['n'])
        menu_pick(pg, 'Paladin'); wait_fit(pg)
        p = ev("""() => { const y = whFcYou(), e = y.est, si = e.capacitor.simInputs, ae = e.ammoEstimates;
          const k = si.bestWho.findIndex(w => w.turret && w.noCharge), j = y.si.who.findIndex(w => w.turret && w.noCharge);
          return {snap: JSON.stringify([si.best, si.bestWho]), top: ae[ae.length - 1], ammo: y.ammo && y.ammo.name, you: (document.querySelector('.wh-cs-you') || {}).textContent,
            est: k >= 0 ? si.best[k][1] : null, mine: j >= 0 ? y.si.best[j][1] : null, sb: si.bestWho.filter(w => w.grp === 'Smart Bomb').length,
            prop: si.bestWho.filter(w => w.grp === 'Propulsion Module').length, left: y.si.who.filter(w => w.grp === 'Smart Bomb' || w.grp === 'Propulsion Module').length,
            n: [si.best.length, y.si.best.length], note: whFcNoteTxt(y)}; }""")
        if 'cargo' in parts:
            tid = next(int(k) for k in SDE.types if SDE.name(k) == p['top']['name'])
            bonus = {SDE.aname(x['attributeID']): x['value'] for x in SDE.td[str(tid)]['dogmaAttributes']}.get('capNeedBonus', 0)
            if p['ammo'] != p['top']['name'] or f"({p['top']['name']} from cargo)" not in (p['you'] or ''): out.append(f'cargo ammo: the highest guess {p["top"]["name"]} named in the box: {p["ammo"]!r}, {(p["you"] or "")[:120]!r}')
            if not (p['est'] and p['mine'] and abs(p['mine'] / p['est'] - (1 + bonus / 100)) < 1e-9 and bonus != 0): out.append(f'the guns\' capacitor need with {p["top"]["name"]} (capNeedBonus {bonus}): {p["mine"]} against the estimate\'s {p["est"]}')
        if 'pulsed' in parts:
            if not (p['sb'] == 2 and p['prop'] == 1 and p['left'] == 0 and p['n'][0] - p['n'][1] == 3): out.append(f'the smartbombs and MWD off the guide\'s capacitor: {p["sb"]} smartbombs, {p["prop"]} prop, {p["left"]} left, {p["n"]}')
            if 'Not counted on the capacitor: 2 smartbombs, your microwarpdrive.' not in p['note']: out.append(f'the note names them: {p["note"]!r}')
            if ev("() => { const si = whFcYou().est.capacitor.simInputs; return JSON.stringify([si.best, si.bestWho]); }") != p['snap']: out.append('the estimate\'s own best and bestWho must be unchanged')
    # 17. never over raw
    if 'cap15' in parts:
        for nm in ('Gila', 'Rattlesnake', 'Vexor', 'Paladin'):
            pick(pg, 'c3', DATA['sites'][[s['c'] for s in DATA['sites']].index(3)]['n']); menu_pick(pg, nm); wait_fit(pg)
            q = ev("""() => { const y = whFcYou(); let hi = 0, lo = 9, at = ''; for(const s of whCs.data.sites) for(const w of s.w){ const L = npcShips(w, whCsShip), l = npcSum(Object.values(npcInc(y, L))) / npcSum(L.map(x => npcSum(x.dt)));
              if(l > hi){ hi = l; at = s.n; } lo = Math.min(lo, l); } return [hi, lo, at]; }""")
            if not (0 < q[1] <= q[0] <= 1.015): out.append(f'{nm}: the share that lands runs {q[1]} to {q[0]} ({q[2]}), at most 1.015 of raw')
            if nm == 'Gila' and not q[1] < 0.8: out.append(f'a Gila on its afterburner should take less than raw somewhere: {q}')
    # 18. drugs in cargo
    if 'drugs' in parts:
        d = run_async(pg, """async ([vex, drug, other, pill, pillB]) => {
          const mk = async (t) => (await buildFitFromEft(t)).f, num = (f) => { const y = npcYou(f, true); return [y.dps, ...y.def.layers.flatMap(l => l.reps.map(r => r.rate)), ...(y.si ? y.si.best.map(b => b[1]) : [])]; };
          const plain = await mk(vex), before = JSON.stringify([num(plain), plain.input.tally]), o = {};
          const c1 = await mk(vex + '\\n' + drug + ' x2\\n' + other + ' x3\\n'), k = JSON.stringify([num(c1), c1.input.tally]), g1 = await whFcReady(c1), bare = await mk(vex.replace('\\n\\n\\nHammer', '\\n\\n' + drug + '\\n\\n\\nHammer'));
          o.names = g1.csDrugs; o.same = [num(g1), num(bare)]; o.plain = num(plain); o.own = JSON.stringify([num(c1), c1.input.tally]) === k && !c1.input.tally.Boosters && !c1.csDrugs;
          const g2 = await whFcReady(await mk(vex.replace('\\n\\n\\nHammer', '\\n\\n' + pill + '\\n\\n\\nHammer') + '\\n' + pillB + ' x1\\n' + drug + ' x1\\n')); o.bare = [g2.csDrugs, Object.keys(g2.input.tally.Boosters).length];
          const gun = plain.input.highSlotByFlag.values().next().value[0].id;   // its guns set to "No charge", then a charge picked that isn't aboard
          const u = await mk(vex.replace('Medium Armor Repairer II', 'Medium Ancillary Armor Repairer, Nanite Repair Paste') + '\\n' + other + ' x2\\nNanite Repair Paste x100\\n'), reps = (f) => npcYou(f, true).def.layers.flatMap(l => l.reps.map(r => [r.name, r.rate, !!r.aar]));
          const lo = Number(Object.keys(u.input.tally['Low slots']).find(k => typeCache.get(Number(k)).name === 'Medium Ancillary Armor Repairer')), full = reps(u);
          u.moduleStates = {[gun]: {active: 0, online: 3, offline: 0}}; u.chargePicks = {[gun]: [0, 0, 0], [lo]: [0, 0]}; await fitApplyChargePicks(u); await recomputeFitWithStates(u);
          const gu = await whFcReady(u); o.off = [reps(u), reps(gu), full, num(u)[0], num(gu)[0], gu.csDrugs.length];
          const id = (await chgCandidates(gun)).find(c => c.dmg && ![...plain.input.highSlotByFlag.values()].flat().some(x => x.id === c.id)).id;
          const q = await mk(vex + '\\n' + drug + ' x2\\n'); q.chargePicks = {[gun]: [id, id, id]}; await fitApplyChargePicks(q); await recomputeFitWithStates(q); const gq = await whFcReady(q);
          o.picked = [gq.csCands.groups.flatMap(x => x.options.map(y => y.chargeTypeId)).includes(id), num(q)[0], num(gq)[0]]; return o; }""",
          [VEXOR, "Agency 'Hardshell' TB5 Dose II", "Agency 'Pyrolancea' DB5 Dose II", 'Strong Blue Pill Booster', 'Strong Mindflood Booster'])
        if d['names'] != ["Agency 'Hardshell' TB5 Dose II"]: out.append(f'two drugs for one slot: the first listed only: {d["names"]}')
        if d['same'][0] != d['same'][1] or d['same'][0] == d['plain']: out.append(f'a drug in cargo should count as the bare line does: {d["same"]}, without it {d["plain"]}')
        if not d['own']: out.append('the fit handed in must not change (the Fit Analyzer stays pyfa\'s)')
        if d['bare'] != [["Agency 'Hardshell' TB5 Dose II"], 2]: out.append(f'a drug on its own line keeps its slot: {d["bare"]}')
        if d['off'][0] != d['off'][1] or d['off'][0] == d['off'][2] or abs(d['off'][3] - d['off'][4]) > 1e-9 or d['off'][5] != 1: out.append(f'modules set to "No charge" (an ancillary repairer, the guns) stay empty with a drug in cargo: {d["off"]}')
        if d['picked'][0] or abs(d['picked'][1] - d['picked'][2]) > 1e-9: out.append(f'a picked charge isn\'t ammo aboard, and it stays loaded: {d["picked"]}')
    # 19 and 20. a Paladin in Bastion with smartbombs, its crystals and a drug in cargo, in a C5 site with frigates; then the Gila's lines
    if 'bare' in parts or 'lines' in parts:
        site = 'Core Stronghold'; S5 = next(s for s in DATA['sites'] if s['n'] == site and s['c'] == 5)
        pick(pg, 'c5', site); menu_pick(pg, 'Paste'); pg.fill('[data-wh-cs-paste]', BASTION); pg.click('[data-wh-cs-use]'); wait_fit(pg)
        q = ev("""() => { const y = whFcYou(), m = npcMe(y, []); return {me: [m.speed, m.sig, m.radius], reach: Math.max(0, ...y.est.application.weapons.filter(w => w.kind === 'smartbomb').map(w => w.maxRange)),
          opts: y.cands.groups.map(g => g.options.map(o => ({n: o.name, o: o.aw.optimal, f: o.aw.falloff, t: o.aw.tracking, s: o.aw.optimalSigRadius, k: o.aw.kind, d: Object.values(o.aw.typeDps).reduce((a, b) => a + (b || 0), 0)}))),
          bare: (document.querySelector('[data-wh-cs-bare]') || {}).textContent || '', btn: [...document.querySelectorAll('[data-wh-cs-bare] button')].map(b => b.textContent), drugs: (document.querySelector('[data-wh-cs-drugs]') || {}).textContent || '',
          note: whFcNoteTxt(y), R: whFcRun(whCsPicked()).map(r => [r.lands, r.raw])}; }""")
        near_, far_ = [], []
        for i in dict.fromkeys(l[2] for w in S5['w'] for l in w):
            s = S[i]; a = ccp(s['id']); d = a.get('entityFlyRange', 0) or 30000; ra = SDE.types[str(s['id'])]['radius']; v = a.get('entityCruiseSpeed', 0)
            got = max(o['d'] * turret(o['o'], o['f'], o['t'], o['s'], d, 0, q['me'][2], v, 90, ra, a['signatureRadius']) for o in q['opts'][0])
            if got <= 0.25 * max(o['d'] for o in q['opts'][0]): (near_ if 0 < a.get('entityFlyRange', 0) <= q['reach'] else far_).append(s['n'])
        pl = lambda L: ', '.join(n + 's' for n in L[:-1]) + (' and ' if len(L) > 1 else '') + L[-1] + 's'
        want = ' '.join(([f'Your guns barely hit the {pl(far_)}.'] if far_ else []) + ([f'Leave the {pl(near_)} to your smartbombs: your guns barely hit them.'] if near_ else []))
        if 'bare' in parts:
            if len(q['opts']) != 1 or len(q['opts'][0]) != 2 or q['me'][0] != 0: out.append(f'the made-up Paladin: one gun group with two crystals, still in Bastion: {q["opts"]}, {q["me"]}')
            if not (near_ and far_): out.append(f'the case needs both sentences: far {far_}, in reach {near_} ({q["reach"]} m)')
            if q['bare'] != want or q['btn'] != [n + 's' for n in far_ + near_]: out.append(f'barely hit: {q["bare"]!r} (buttons {q["btn"]}), the port {want!r}')
            if q['drugs'] != "Drugs from cargo: Agency 'Hardshell' TB5 Dose II.": out.append(f'the box names the drug: {q["drugs"]!r}')
        if 'lines' in parts:
            pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(100)
            L = ev("() => [...document.querySelectorAll('.wh-cs-wh span')].map(x => x.textContent)"); n = len(S5['w'])
            for k, (l, r) in enumerate(q['R']):
                w = sum(sum(lands(S[i]['n'], 0, q['me'][1], q['me'][2])) * hi for _, hi, i, _ in S5['w'][k])
                if abs(l - w) > 1e-6 * w: out.append(f'wave {k + 1} on the Paladin: {l} lands, the port {w}')
                if (', all of it lands' in L[k]) != (w >= 0.97 * r): out.append(f'wave {k + 1}: {L[k]!r}, {w / r:.3f} of raw lands')
            if not any(', all of it lands' in x for x in L[:n]) or any('land' in x for x in L[n:]): out.append(f'a still Paladin takes all of it in some wave, and escalations say nothing: {L}')
            if not q['note'].startswith('Their damage counts signature, speed and range; yours is raw.') or 'you pulse' in q['note']: out.append(f'the note: {q["note"]!r}')
            some = 0
            c3 = next(s for s in DATA['sites'] if s['n'] == 'Solar Cell'); pg.click('[data-wh-cs-view="site"]'); pick(pg, 'c3', 'Solar Cell'); menu_pick(pg, 'Gila'); wait_fit(pg); pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(100)
            g = ev("() => { const y = whFcYou(), m = npcMe(y, []); return [m.speed, m.sig, m.radius, y.prop, [...document.querySelectorAll('.wh-cs-wh span')].map(x => x.textContent)]; }")
            for k, w in enumerate(c3['w']):
                webs = sum(hi for _, hi, i, _ in w if S[i]['web']); v = g[0] * stack([0.4] * webs); x = sum(sum(lands(S[i]['n'], v, g[1], g[2])) * hi for _, hi, i, _ in w)
                raw = sum(sum(S[i]['dt']) * hi for _, hi, i, _ in w)
                if g[3] != 'afterburner' or (', all of it lands · ' if x >= 0.97 * raw else f', about {round(x):,} lands on you · ') not in g[4][k]: out.append(f'Solar Cell wave {k + 1} on a Gila at {v:.0f} m/s: {g[4][k]!r}, the port {x:.1f}')
                some += x < 0.97 * raw
            if not some: out.append('Solar Cell on a Gila should have a wave of which only a part lands')
        if 'bare' in parts:
            if 'lines' not in parts and far_:
                pg.click('[data-wh-cs-bare] button'); pg.wait_for_function("() => npcV.N || npcV.err", timeout=20000); n = ev("() => npcV.N ? npcV.N.n : npcV.err"); pg.keyboard.press('Escape')
                if n != far_[0]: out.append(f'a plural name opens that Sleeper: {n!r}, want {far_[0]!r}')
            pg.click('[data-wh-cs-view="site"]'); pick(pg, 'c5', site); menu_pick(pg, 'Rattlesnake'); wait_fit(pg); r = ev("() => (document.querySelector('[data-wh-cs-bare]') || {}).textContent || ''")
            if not r.startswith('Your missiles barely hit the ') or 'guns' in r: out.append(f'a missile ship\'s line says missiles: {r!r}')
    # 10. 1440 px with a fit open
    if 'layout' in parts:
        sw = ev("() => [document.documentElement.scrollWidth, innerWidth]")
        if sw[0] > sw[1]: out.append(f'1440 px: sideways scroll {sw}')
    ctx.close()
    return out

def phone_case(b, html, errs):
    out = []
    ctx, pg, hits = start(b, html, 390, errs, 844); ev = pg.evaluate
    ev(SEED, 'c3'); pg.wait_for_timeout(150); open_sites(pg)
    pg.click(f'[data-wh-cs-site="{DATA["sites"][[s["c"] for s in DATA["sites"]].index(3)]["n"]}"]'); wait_fit(pg)
    small = ev("() => [...document.querySelectorAll('.wh-pop[data-pop=\"sites\"] button')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 43.5 && !b.matches('.x-close, .info-btn, .info-btn *')).map(b => b.textContent.trim().slice(0, 16))")
    if small: out.append(f'390 px: targets under 44 px: {small[:4]}')
    pg.click('[data-wh-cs-fit]'); pg.wait_for_timeout(150)
    m = ev("() => { const m = document.querySelector('.ctx-menu'); if(!m) return null; const r = m.getBoundingClientRect(); return [r.left, r.right, r.top, r.bottom, innerWidth, innerHeight]; }")
    if not m or m[0] < 0 or m[1] > m[4] + 0.5 or m[2] < 0 or m[3] > m[5] + 0.5: out.append(f'390 px: the menu inside the window {m}')
    pg.click('.ctx-menu [data-ctx-i="1"]'); wait_fit(pg)   # the fit in use again (closes the menu; Escape would shut the pop-up too)
    pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(120)
    if ev("() => document.querySelectorAll('.wh-cs-yw').length") < 1: out.append('390 px: the Triggers view has the You lines')
    sw = ev("() => [document.documentElement.scrollWidth, innerWidth, ...(q => [q.scrollWidth, q.clientWidth])(document.querySelector('.wh-pop[data-pop=\"sites\"]'))]")
    if sw[0] > sw[1] or sw[2] > sw[3] + 1: out.append(f'390 px: sideways scroll {sw}')
    ctx.close()
    return out

def esi_case(b, html, errs):
    out = []
    ctx, pg, hits = start(b, html, 1440, errs, esi=False); ev = pg.evaluate
    ev(SEED, 'c3'); pg.wait_for_timeout(150); open_sites(pg)
    pg.click(f'[data-wh-cs-site="{DATA["sites"][[s["c"] for s in DATA["sites"]].index(3)]["n"]}"]')
    try: wait_fit(pg, 30000)
    except Exception: out.append('ESI refusing: the fit never stopped "Working out"')
    pg.wait_for_timeout(500); n1 = hits['esi']; y = ev(YOU)
    pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(100); pg.click('[data-wh-cs-view="site"]'); pg.wait_for_timeout(3500)   # paints
    n2 = hits['esi']
    if '(MYSHIP-02)' not in y or 'Pick it again to retry' not in y: out.append(f'ESI refusing: MYSHIP-02 and "Pick it again to retry": {y[:160]!r}')
    if n2 != n1 or n1 > 5: out.append(f'ESI refusing: one try a pick: {n1} requests, then {n2} after more paints (at most 5, no more after the error)')
    menu_pick(pg, 'Gila'); wait_fit(pg, 30000); pg.wait_for_timeout(500)
    if not hits['esi'] > n2: out.append(f'picking the fit again should try once more ({hits["esi"]} after {n2})')
    ctx.close()
    return out

PARTS = ('kill', 'order', 'cap', 'verdict', 'oneoff', 'vast', 'gas', 'picker', 'drones', 'mwd', 'cargo', 'pulsed', 'layout',
         'lands', 'webs', 'closer', 'words', 'cap15', 'drugs', 'bare', 'lines')
def cases(b, html, parts=PARTS + ('phone', 'esi'), data=None):
    errs = []
    out = fit_cases(b, html, parts, errs, data) if set(parts) & set(PARTS) else []
    if 'phone' in parts: out += phone_case(b, html, errs)
    if 'esi' in parts: out += esi_case(b, html, errs)
    return out, errs

# 121: a data file with the chase speed as the orbit speed, and one with the missile types' own explosion (no Sleeper multipliers)
CHASE = copy.deepcopy(DATA); PLAIN = copy.deepcopy(DATA)
for _s in CHASE["ships"]: _s["a"][1] = _s["v"]
for _s in PLAIN['ships']:
    if _s.get('a') and _s['a'][4]: _k = ccp(int(ccp(_s['id'])['entityMissileTypeID'])); _s['a'][4][1:3] = [_k['aoeCloudSize'], _k['aoeVelocity']]
# a data file with each gas site only in the first class of its range (the generator's mutant)
GAS_FIRST = copy.deepcopy(DATA); _seen = set()
GAS_FIRST['sites'] = [s for s in GAS_FIRST['sites'] if s['k'] != 'g' or not (s['n'] in _seen or _seen.add(s['n']))]
MUTANTS = [   # (name, [(old, new), ...], parts)
    ('no remote repairs in the kill time', [("net = eff - (k === 1 ? s.rep + rr : 0);", "net = eff - (k === 1 ? s.rep : 0);")], ('kill',)),
    ('damage constant for the whole wave', [("const dead = npcTankRun(def, st, npcInc(you, seg[i].alive),", "const dead = npcTankRun(def, st, npcInc(you, ships),")], ('order',)),
    ('the capacitor restarted full each wave', [("    cap = r.capEmpty !== null ? 0 : r.cap;\n", "    cap = you.si ? you.si.capacity : 0;\n")], ('cap',)),
    ('neuts all wave (reload off)', [("{start, reload: true, ends: true}", "{start, reload: false, ends: true}")], ('cap',)),
    ('drones left out', [("droneDps += d.dps; if(drones) add(d.typeDps);", "droneDps += d.dps;")], ('drones',)),
    ('the verdict reporting a wave after the stop', [("upto = bad < 0 ? R : R.slice(0, bad + 1), out = [];", "upto = R, out = [];")], ('verdict',)),
    ('cargo ammo ignored', [("const ae = est.ammoEstimates || [], ammo", "const ae = [], ammo")], ('cargo',)),
    ('the crystal\'s capacitor need ignored', [("x[1] *= 1 + (ammo.capNeedBonus || 0) / 100;", "x[1] *= 1;")], ('cargo',)),
    ('smartbombs counted', [("const NPC_PULSED = ['Smart Bomb', 'Propulsion Module'];", "const NPC_PULSED = ['Propulsion Module'];")], ('pulsed',)),
    ('no retry with one repairer off', [("if(r.capEmpty !== null && one){", "if(false){")], ('oneoff',)),
    ('a retry with both off', [(": Object.assign({}, r, {rate: r.rate * (r.qty - 1) / r.qty, qty: r.qty - 1})", ": Object.assign({}, r, {rate: 0, qty: 0})")], ('oneoff',)),
    ('a retry on every paint', [("if(!r || whCs.fitBusy || whCs.fitTried === r.id) return;", "if(!r || whCs.fitBusy) return;"),
                                ("if(!whCs.fitBusy && pick !== 'paste' && whCs.fitTried !== pick) whFcLoad();", "if(!whCs.fitBusy && pick !== 'paste') whFcLoad();")], ('esi',)),
    ('Vast\'s wave 2 not said', [("if(s.unk && bad < 0) out.push", "if(false) out.push")], ('vast',)),
    # 121
    ('their webs never lifted', [("const dead = npcTankRun(def, st, npcInc(you, seg[i].alive),", "const dead = npcTankRun(def, st, ((me) => { const o = {em: 0, therm: 0, kin: 0, exp: 0}; for(const s of seg[i].alive) npcLands(you, me, s).forEach((x, j) => { o[DMG[j]] += x; }); return o; })(npcMe(you, ships)),")], ('webs',)),
    ('webs ignored', [("alive.filter(s => s.a && s.a[5] && s.a[2] <= s.a[5])", "alive.filter(s => false)")], ('webs',)),
    ('an MWD counted as on', [("dmgTargetObj(pt, you.prop === 'afterburner', 1)", "dmgTargetObj(pt, !!you.prop, 1)")], ('webs',)),
    ('one direction only', [("angs = me.speed > 0 ? NPC_ANG : [0];", "angs = [90];")], ('lands',)),
    ('a cargo drug applied to the fit itself', [("g = Object.assign({}, f);\n  const slot", "g = f;\n  const slot")], ('drugs',)),
    ('cargo drugs ignored', [("  if(names.length){\n    const take", "  if(false){\n    const take")], ('drugs',)),
    ('a second drug for one slot', [("if(b === null || used.has(b) || PYFA", "if(b === null || PYFA")], ('drugs',)),
    ('modules set to "No charge" forgotten', [("f.droneStates || null, chgEngineOptions(f, x));\n  }\n  g.csDrugs", "f.droneStates || null, {fitSource: x.fitSource || null, mutated: x.mutated || null, fighterStates: f.fighterStates || null});\n  }\n  g.csDrugs")], ('drugs',)),
    ('a picked charge counted as aboard', [("if(f.inputOwn) g.inputOwn = take(f.inputOwn);", "g.inputOwn = null;")], ('drugs',)),
    ('never closer than its orbit', [("if(me.speed > v) for(let n = 1; n < 25; n++)", "if(false) for(let n = 1; n < 25; n++)")], ('closer',)),
    ('smartbomb reach ignored', [("w.kind === 'smartbomb' && w.maxRange >= s.a[2]", "w.kind === 'smartbomb'")], ('bare',)),
    ('the wave line always raw', [("const on = !r ? '' : r.lands >= r.raw * 0.97 ?", "const on = !r ? '' : true ?")], ('lines',)),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        out, errs = cases(b, HTML)
        for o in out: check(False, o)
        check(not out, 'kill times, kill order, the capacitor against pyfa, drones, the verdict, ESI refusing, the picker, gas sites, the MWD line, cargo crystals, pulsed modules, one repairer off, Vast, 1440 and 390 px, what lands on you, webs, drugs in cargo, barely hit, the wave lines')
        check(not errs, f'no page errors {errs[:3]}')
        if SCRAM_SITE is None: check(False, 'no C3-C5 combat site with a scram in wave 1 in the data file (case 9)')
        for name, pairs, parts in MUTANTS:
            src = PAGE
            bad = [o for o, n in pairs if src.count(o) != 1]
            if bad: check(False, f'mutant "{name}": its line isn\'t in the page once: {bad[0][:60]!r}'); continue
            for o, n in pairs: src = src.replace(o, n)
            with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8', dir=os.path.dirname(HTML)) as f:
                f.write(src); mp = f.name
            try:
                try: mo, me = cases(b, mp, parts)
                except Exception as e: mo, me = [f'the check stopped: {str(e).splitlines()[0]}'], []
                check(bool(mo) or bool(me), f'mutant "{name}" fails ({(mo or me or ["nothing"])[0][:90]})')
            finally: os.unlink(mp)
        for name, d in (('the chase speed as the orbit speed', CHASE), ('the Sleepers\' missile multipliers left out', PLAIN)):
            mo, me = cases(b, HTML, ('lands',), data=json.dumps(d))
            check(bool(mo), f'mutant "{name}" (the data file) fails ({(mo or ["nothing"])[0][:90]})')
        mo, me = cases(b, HTML, ('gas',), data=json.dumps(GAS_FIRST))
        check(bool(mo), f'mutant "gas sites listed only in their first class" (the data file) fails ({(mo or ["nothing"])[0][:90]})')
        b.close()
    print('FAILURES:', fails)
    sys.exit(1 if fails else 0)
