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
Build queue 122 (yours on them, the kill order, ammo; the plan's section 12, build 2). Times by hand, the capacitor by pyfa's simulator:
  21. your damage on one Sleeper at its orbit is the port's, with each crystal aboard; closer in when you're faster; each crystal's capacitor need;
  22. smartbombs: ships in their reach die together, none out of reach is touched; the capacitor carries them only while one is there; the last trigger ship
      dies after the rest; a trigger in reach: the bombs wait; remote repairs are shared out;
  23. the kill order: one trigger ship last, all of them in The Line's wave 2 and where bombs reach them; scramblers first; Standard is whCsOrder; the shorter search
      of a long wave finds the full one's result; the setting survives a reload; a changed wave says so and is worth it, and a wave that isn't changed doesn't;
  24. ammo: a wave's result equals a run with exactly the ammo named, the capacitor counting it; a second only by the 10% rule, the swap's time counted; one kind: no line;
  25. "Not in your fit": a Paladin without Scorch L is told of it, the verdict and times the same before and after, never one that's aboard; the cut keeps each missile
      damage type; ESI refusing: WH-08 once, the rest not asked, nothing more on later paints; ESI down: nothing asked;
  26. the kills, event by event, equal an independent 0.02-second step simulation within 1% (or 0.3 s) in every wave of every site, for two fits.
Build queue 133 (the optional Drifter; roadmap/sites-drifter-plan.md section 11). Its numbers from CCP's attributes, read here:
  27. "one repairer off" through a real estimate: a Paladin's EFT with two repairers (case 13's made-up repairer had the id the page's own entries lacked: LESSON
      #213): every repairer carries its module's id, and Core Garrison's wave 2 holds with one off;
  28. what each Drifter lands is the port's turret formula on all four types (it has no missile); the ammo that is through shield and armor first, not armor alone;
  29. its time to kill with the shield's recharge against a 0.02-second step simulation written here, at five damage levels on both; too weak: "can't kill it";
  30. the site's results, order and verdict are the same with and without the Drifter, asked before or after; its answer shows on a site the fit doesn't hold;
  31. a dry capacitor, its time by pyfa's own simulator from a full one: guns or hardeners need it: "don't attack"; only a web does: it fights on and says so;
  32. the Recon for a Paladin and a Rorqual, the Response for a dreadnought; the capital groups by CCP's own names.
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
    if not a.get('entityMissileTypeID'): m = g   # 133: a Drifter fires all four types from its guns
    elif s['dt'][2] + s['dt'][3] > 0:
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
    pg.route('https://api.eve-scout.com/**', lambda r: r.abort()); pg.route(f'{ORIGIN}/**', route)
    pg.goto(f'{ORIGIN}/{os.path.basename(html)}'); pg.evaluate("localStorage.clear()")
    if my: pg.evaluate(f"localStorage.setItem('dscanMyShips', {json.dumps(json.dumps(MY))}); localStorage.setItem('tvWhCsDps', JSON.stringify({{v: 1, c3: 777}}))")
    pg.reload(); pg.wait_for_timeout(400)
    pg.evaluate("switchTab('wh')"); pg.wait_for_timeout(200)
    return ctx, pg, hits

# 122: a made-up launcher whose every volley lands (range and explosion past any ship), DPS by type; a bomb; one ammo of a weapon group
MKGUN = """window.__gun = (d) => ({kind: 'missile', typeDps: Object.fromEntries(['em', 'therm', 'kin', 'exp'].map((k, i) => [k, d[i]])), missileMaxRangeData: [1e9, 1e9, 0], aoeCloudSize: 1, aoeVelocity: 1e9, aoeDamageReductionFactor: 1, weaponTypeId: 1});
  window.__bomb = (dps, m) => ({kind: 'smartbomb', maxRange: m, typeDps: {em: dps, therm: 0, kin: 0, exp: 0}, weaponTypeId: 2});
  window.__ammo = (id, d, capNeed) => ({chargeTypeId: id, name: 'Ammo ' + id, aw: __gun(d), capNeed: capNeed || null});"""
def npc(n, hp, orb, i=0, **k): return dict({'n': n, 'id': 900 + i, 'c': 'b', 'dt': [0] * 4, 'L': [[0, [1] * 4], [hp, [1] * 4], [0, [1] * 4]], 'rep': 0, 'rr': 0, 'scr': 0, 'web': 0, 'neut': 0, 'dps': 0, 'sig': 100, 'a': [100, 100, orb, [1, 1, 1, 1], None, None]}, **k)
STILL = {'v': 0, 'sig': 400, 'r': 300}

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
    pulsed: {sb: o.sb || [], prop: 0}, reload: o.reload || [], si: o.si || null, def: {layers: L.map(([hp, r, reps], k) => ({key: ['shield', 'armor', 'hull'][k], hp, res: res(r), rep: 0, reps, passive: 0})), capSec: Infinity}}; }"""

def unit_cases(pg, parts):
    out = []; ev = pg.evaluate
    ev(f"() => {{ window.__mk = {MKYOU}; {MKGUN} }}")
    # 1. kill time
    if 'kill' in parts:
        w = SHIP['Sleepless Warden']; want = (kill_sec([300] * 4, w, 0), kill_sec([300] * 4, w, w['rr']))
        got = ev("() => { const s = whCs.data.ships.find(x => x.n === 'Sleepless Warden'), y = __mk({out: [300, 300, 300, 300]}); const st = npcFight(y, [s], [], {z: 0}), two = npcFight(y, [s, s], [], {z: 0}); return [st.end, two.S[0].dead]; }")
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
          const R = npcSite(y, {w: [w, w]}, (i) => i === f ? N : T, 'std'); return R.map(r => [r.clear, r.cap, r.capLow, r.capEmpty]); }""",
          [{'capacity': C, 'rechargeMs': RECH, 'best': best, 'who': [{}]}, N, T])
        o1 = oracle([{'id': 'w1', 'capacity': C, 'rechargeMs': RECH, 'drains': best + [[10000, 50.0, 1, True, 1e12, False]], 'start': C, 'reload': True, 'tMaxMs': 60000, 'ends': True}])['w1']
        end1 = regen(C, RECH, o1['capEnd'], 60 - o1['capAtMs'] / 1000)
        o2 = oracle([{'id': 'w2', 'capacity': C, 'rechargeMs': RECH, 'drains': best + [[10000, 50.0, 1, True, 1e12, False]], 'start': end1, 'reload': True, 'tMaxMs': 60000, 'ends': True}])['w2']
        end2 = regen(C, RECH, o2['capEnd'], 60 - o2['capAtMs'] / 1000)
        want = [[60, end1, o1['capLow'], None], [60, end2, o2['capLow'], None]]
        if len(got) != 2 or any(abs(g[0] - x[0]) > 1e-6 or abs(g[1] - x[1]) > 1e-6 or abs(g[2] - x[2]) > 1e-6 or g[3] is not None for g, x in zip(got, want)):
            out.append(f'the capacitor over two waves {got}, pyfa {want}')
        dry = ev("""([si, N, T]) => { const y = __mk({si}); const w = [[1, 1, 0, 0], [1, 1, 1, 0]], f = whCsOrder(w)[0][2];
          return npcSite(y, {w: [w, w]}, (i) => i === f ? N : T, 'std').map(r => [r.capEmpty, r.cap]); }""",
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
          return [whFcVerdict(s, you, R), whFcYwHtml(R, 2), whFcVerdict(s, you, R2), !!npcFight(__mk({out: [1, 1, 1, 1]}), [whCs.data.ships.find(x => x.n === 'Sleepless Warden')], [], {z: 0}).stuck]; }""")
        if not v[0].startswith('Breaks in wave 2 at 1:50.') or 'wave 3' in v[0] or 'lowest about 60%' not in v[0]: out.append(f'the verdict should stop at wave 2: {v[0]!r}')
        if 'not reached' not in v[1]: out.append(f'wave 3 after the stop: {v[1]!r}')
        if not v[2].startswith('Can’t finish wave 2: the repairs on the Sleepless Warden outheal you.'): out.append(f'"can\'t break": {v[2]!r}')
        if v[3] is not True: out.append('4 DPS on a Sleepless Warden should never kill it')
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
        got = ev("""([W, T, pt]) => { const f = (x) => whCs.data.ships.find(s => s.n === x), y = __mk({pt, prop: 'afterburner', armor: 1e7, app: {weapons: [__gun([400, 400, 400, 400])]}}), r = npcSite(y, {w: [[[1, 1, 0, 0], [1, 1, 1, 1]]]}, (i) => f([W, T][i]), 'std')[0];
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
          const R = npcSite(y, {w: [w]}, () => Wv, 'std'); return [R[0].oneOff || null, R[0].dead === undefined && !R[0].stuck, R[0].capEmpty, whFcVerdict({w: [1]}, y, R)]; }""", [si, reps, Wv])
        if r[0] != 'Made-up Repairer' or not r[1] or r[2] is not None or 'Wave 1: turn one repairer off for the neuts: holds' not in r[3]:
            out.append(f'dry with both repairers, holds with one: {r}')
        Wv2 = dict(Wv, na=300.0)
        r2 = ev("([si, reps, Wv]) => { const y = __mk({si, reps, armor: 30000, hull: 1}); return npcSite(y, {w: [[[1, 1, 0, 0]]]}, () => Wv, 'std').map(r => [r.oneOff || null, r.capEmpty]); }", [si, reps, Wv2])
        if r2[0][0] is not None or r2[0][1] is None: out.append(f'dry with one repairer off too: "runs dry" kept {r2}')
        asb = [{'layer': 'armor', 'rate': 140.0, 'qty': 2, 'name': 'Made-up ASB', 'moduleId': 7, 'asb': {'clip': 9, 'cycleSec': 4, 'reloadSec': 60, 'cycles': 1e9}}]
        r3 = ev("([si, reps]) => npcOneOff(__mk({si, reps}))", [si, asb])
        if r3 is not None: out.append('an ASB-only fit should never retry')
    # 14. Vast
    if 'vast' in parts:
        v = ev("""() => { const s = whCs.data.sites.find(x => x.n === 'Vast Frontier Reservoir' && x.c === 3);
          return [s.w.length, s.unk, whFcVerdict(s, {si: null, mwd: false}, [{clear: 120, low: [1, 0.9], capLow: 0, capEmpty: null, scram: false, capNone: true}])]; }""")
        if v[0] != 1 or v[1] != 1 or 'Wave 2: ships not reported.' not in v[2]: out.append(f'Vast Frontier Reservoir: {v}')
    # 22. smartbombs, the trigger, shared repairs
    if 'bombs' in parts:
        A, B, C1, C2 = npc('A', 1000, 5000, 1), npc('B', 500, 5000, 2), npc('C', 3000, 20000, 3), npc('D', 1000, 20000, 4)
        go = """([L, o]) => { const y = __mk({pt: STILL_, app: {weapons: [__gun([100, 0, 0, 0]), __bomb(50, 7000)]}}); const F = npcFight(y, L, [], o); return [F.S.map(x => x.dead), F.bomb, F.end]; }""".replace('STILL_', json.dumps(STILL))
        near2 = lambda g, w: all(abs(x - y) < 1e-6 for x, y in zip(g, w))
        r = ev(go, [[C1, A, B, C2], {'z': 1}])   # guns: C 30 s, then A (in reach, 1000 - 50 x 30 < 0: dead at 20 s), D last; bombs: B 10 s, A 20 s
        if not near2(r[0], [30, 20, 10, 40]) or abs(r[1] - 20) > 1e-6: out.append(f'bombs hit both ships in reach at once and nothing else, and stop with the last of them: {r}')
        r = ev(go, [[A, C2], {'z': 1}])   # nothing else out of reach: the guns help on A before the trigger
        if not near2(r[0], [1000 / 150, 1000 / 150 + 10]): out.append(f'the last trigger ship after everything else: {r}')
        r = ev(go, [[C2, A, B], {'z': 1, 'hold': True}])   # held until D is dead at 10 s; then the guns on A too, and on B for its last HP
        tA = 1000 / 150; tB = tA + (500 - 50 * tA) / 150
        if not near2(r[0], [10, 10 + tA, 10 + tB]) or abs(r[1] - tB) > 1e-6: out.append(f'bombs held while the trigger is in reach: {r}')
        R3 = [npc('R1', 1000, 5000, 5), npc('R2', 1000, 5000, 6), npc('R', 4000, 20000, 7, rr=20)]   # one repairer over two hurt ships: 10 each
        r = ev(go, [R3, {'z': 1}])
        t2 = 1000 / 140   # guns on R1 (150 - 10); R2 has lost 40 a second, then takes 150 - 20 alone
        if not near2(r[0][:2], [t2, t2 + (1000 - 40 * t2) / 130]): out.append(f'remote repairs shared by the two hurt ships: {r}')
        cap = {'capacity': 1000.0, 'rechargeMs': 300000, 'best': [], 'who': []}
        q = ev("""([si, L1, L2]) => { const mk = () => __mk({pt: STILL_, si, sb: [[5000, 60]], app: {weapons: [__gun([100, 0, 0, 0]), __bomb(50, 7000)]}}); return [L1, L2].map(L => { const r = npcWave(mk(), L, 1000, [], {z: 0}); return [r.capLow, r.clear]; }); }""".replace('STILL_', json.dumps(STILL)), [cap, [C1, A, B], [C1, C2]])
        o = oracle([{'id': 'b', 'capacity': 1000.0, 'rechargeMs': 300000, 'drains': [[5000, 60.0, 4, True, 1e12, False]], 'start': 1000.0, 'reload': True, 'tMaxMs': 30000, 'ends': True}])['b']
        if abs(q[0][0] - o['capLow']) > 1e-6 or q[1][0] != 1000: out.append(f'the capacitor with bombs for 20 s ({o["capLow"]} in pyfa), and untouched with nothing in reach: {q}')
    # 23. the kill order
    if 'orders' in parts:
        r = ev("""() => { const y = __mk({}), b = __mk({pt: STILL_, app: {weapons: [__bomb(50, 7500)]}}), L = [], T = {}; let std = true;
          for(const s of whCs.data.sites) s.w.forEach((w, k) => { const O = npcLines(y, w, s.rand, (s.whole || []).includes(k), whCsShip), n = (l) => l.reduce((a, x) => a + x[1], 0); if(JSON.stringify(O.std) !== JSON.stringify(whCsOrder(w))) std = false;
            if(n(O.move) + n(O.last) !== n(w)) L.push(s.n); T[`${s.n}|${s.c}|${k + 1}`] = [n(O.last), n(w.filter(l => l[3]))]; });
          const cs = whCs.data.sites.find(s => s.n === 'Core Garrison'), g = npcLines(b, cs.w[1], 0, false, whCsShip); return [std, L, T, [g.last, cs.w[1].filter(l => l[3])]]; }""".replace('STILL_', json.dumps(STILL)))
        if not r[0] or r[1]: out.append(f'the standard order is whCsOrder and no ship is lost: {r[0]}, {r[1]}')
        rand = {(s['n'], s['c']) for s in DATA['sites'] if s.get('rand')}
        for k, (last, tr) in r[2].items():
            n, c, w = k.split('|'); lines = sum(1 for l in next(s for s in DATA['sites'] if s['n'] == n and str(s['c']) == c)['w'][int(w) - 1] if l[3])
            want = 0 if (n, int(c)) in rand else tr if (n, w) == ('The Line', '2') else lines
            if last != want: out.append(f'{n} wave {w}: {last} trigger ships last, want {want} of {tr}')
        if r[3][0] != r[3][1]: out.append(f'bombs that reach the trigger keep all of it last: {r[3]}')
        # each ship its own wave line; scramblers first; a wave of 7 lines: the shorter search against every order
        r = ev("""() => { const y = __mk({pt: STILL_, app: {weapons: [__gun([300, 300, 300, 300])]}, armor: 5e4}), o = [];
          for(const s of whCs.data.sites) s.w.forEach((w, k) => { const O = npcLines(y, w, s.rand, false, whCsShip); if(O.move.length < 6) return; const run = (rows) => npcWave(y, npcList(rows, whCsShip), 0, [], {z: 1}); let all = null, n = 0;
            for(const p of npcPerms(O.move)){ if(p.some((l, i) => i && whCsShip(l[2]).scr && !whCsShip(p[i - 1][2]).scr)) continue; n++; const x = run(npcRows([...p, ...O.last])); if(!all || npcLess(x, all)) all = x; }
            let m = 0; const b = npcBestOrder(O.move, O.last, whCsShip, (rows) => { m++; return run(rows); }); o.push([s.n, k + 1, n, m, npcRank(all), npcRank(b.x), b.rows.findIndex(l => !whCsShip(l[2]).scr) >= b.rows.filter(l => whCsShip(l[2]).scr && !l[3]).length]); }); return o; }""".replace('STILL_', json.dumps(STILL)))
        if len(r) < 3 or any(abs(x[4][1] - x[5][1]) > 0.5 or x[4][0] != x[5][0] or not x[6] for x in r) or max(x[3] for x in r) > 150: out.append(f'the shorter search (6 or more lines) finds the best order, scramblers first, in under 150 runs: {r}')
        # a repairer first ends it sooner than the standard order (a neut first); a difference under 10% changes nothing
        r = ev("""([N, R, T]) => [T, Object.assign({}, R, {rr: 8})].map((x, i) => { const y = __mk({pt: STILL_, app: {weapons: [__gun([100, 0, 0, 0])]}}), S = i ? [N, x, T] : [N, R, T], old = whCs.data; whCs.data = {ships: S}; const q = npcSite(y, {w: [[[1, 1, 0, 0], [1, 1, 1, 0], [1, 1, 2, 1]]]}, (k) => S[k], 'fit')[0]; whCs.data = old;
          return [q.rows.map(l => l[2]), q.clear, q.std ? q.std.clear : null]; })""".replace('STILL_', json.dumps(STILL)), [npc('N', 1000, 20000, 1, neut=5), npc('R', 1000, 20000, 2, rr=60), npc('T', 1000, 20000, 3)])
        if r[0] != [[1, 0, 2], 30, 45] or r[1][0] != [0, 1, 2] or r[1][2] is not None: out.append(f'the repairer first (30 s, 45 in the standard order); not for under 10%: {r}')
    # 24. ammo
    if 'ammo' in parts:
        X, Y, Z = npc('X', 1000, 20000, 1), npc('Y', 1000, 20000, 2), npc('Z', 1000, 20000, 3); X['L'][1][1] = [1, 1, 0, 0]; Y['L'][1][1] = [0, 0, 1, 1]; Z['L'][1][1] = [1, 1, 0.8, 0.8]
        r = ev("""([X, Y, Z]) => { const E = __ammo(11, [100, 0, 0, 0], 20), K = __ammo(12, [0, 0, 100, 0], 10), K2 = __ammo(13, [0, 0, 96, 0], 10); const mk = (l, reload) => __mk({pt: STILL_, reload: [reload], cands: {groups: [{weaponTypeId: 1, name: 'G', options: l}]}, si: {capacity: 1e4, rechargeMs: 1e6, best: [[1000, 15, 0, false, 0, false], [1000, 1, 0, false, 0, false]], who: [{tid: 1}, {tid: 5}]}, app: {weapons: [__gun([9, 9, 9, 9])]}});
          const go = (l, S, reload) => { const q = npcSite(mk(l, reload), {w: [S.map((s, i) => [1, 1, i, i === S.length - 1 ? 1 : 0])]}, (k) => S[k], 'std')[0]; return [q.sets[0].map(o => o.chargeTypeId), q.clear === undefined ? null : q.clear]; };
          const y = mk([E, K], 0); return [go([E, K], [X, Y], 0), go([E, K], [X, Y], 10), go([E, K], [Z, Z], 0), go([K, K2], [Y, Y], 0), npcGunSi(y, [[E]]).best.map(d => d[1]), npcGunSi(y, [[K]]).best.map(d => d[1]), npcGunSi(y, [[E, K]]).best.map(d => d[1])]; }""".replace('STILL_', json.dumps(STILL)), [X, Y, Z])
        if r[:4] != [[[11, 12], 20], [[11, 12], 30], [[11], 20], [[12], 20]]: out.append(f'two ammos only where one can\'t do it, the swap\'s 10 s counted; else the best one: {r[:4]}')
        if r[4:] != [[20, 1], [10, 1], [20, 1]]: out.append(f'the capacitor takes the named ammo\'s need (of two the higher), other drains as they were: {r[4:]}')
        c = ev("""() => { const m = (id, em, th, ki, ex, o) => ({type_id: id, dogma_attributes: Object.entries(Object.assign({114: em, 118: th, 117: ki, 116: ex}, o)).map(([a, v]) => ({attribute_id: Number(a), value: v}))}), M = {654: 40, 653: 100, 37: 5000, 281: 5000};
          return [whFcCut([m(1, 100, 0, 0, 0, M), m(2, 0, 0, 100, 0, M), m(3, 0, 0, 90, 0, M), m(4, 0, 100, 0, 0, M)]).map(t => t.type_id), whFcCut([m(5, 50, 20, 0, 0, {120: 1}), m(6, 40, 20, 0, 0, {120: 1}), m(7, 30, 20, 0, 0, {120: 1.5}), m(8, 20, 50, 0, 0, {120: 1})]).map(t => t.type_id)]; }""")
        if c != [[1, 2, 4], [5, 7]]: out.append(f'the cut keeps each missile damage type, and of the guns\' ammo the ones nothing beats: {c}')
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
            n: [si.best.length, y.si.best.length], sbs: y.pulsed.sb.filter(x => x[0] > 0 && x[1] > 0).length, note: whFcNoteTxt(y)}; }""")
        if 'cargo' in parts:
            tid = next(int(k) for k in SDE.types if SDE.name(k) == p['top']['name'])
            bonus = {SDE.aname(x['attributeID']): x['value'] for x in SDE.td[str(tid)]['dogmaAttributes']}.get('capNeedBonus', 0)
            if p['ammo'] != p['top']['name'] or f"({p['top']['name']} from cargo)" not in (p['you'] or ''): out.append(f'cargo ammo: the highest guess {p["top"]["name"]} named in the box: {p["ammo"]!r}, {(p["you"] or "")[:120]!r}')
            if not (p['est'] and p['mine'] and abs(p['mine'] / p['est'] - (1 + bonus / 100)) < 1e-9 and bonus != 0): out.append(f'the guns\' capacitor need with {p["top"]["name"]} (capNeedBonus {bonus}): {p["mine"]} against the estimate\'s {p["est"]}')
        if 'pulsed' in parts:
            if not (p['sb'] == 2 and p['prop'] == 1 and p['left'] == 0 and p['n'][0] - p['n'][1] == 3): out.append(f'the smartbombs and MWD off the guide\'s capacitor: {p["sb"]} smartbombs, {p["prop"]} prop, {p["left"]} left, {p["n"]}')
            if 'Not counted on the capacitor: your microwarpdrive.' not in p['note'] or p['sbs'] != 2: out.append(f'the note names them: {p["note"]!r}')
            if ev("() => { const si = whFcYou().est.capacitor.simInputs; return JSON.stringify([si.best, si.bestWho]); }") != p['snap']: out.append('the estimate\'s own best and bestWho must be unchanged')
    # 17. never over raw
    if 'cap15' in parts:
        for nm in ('Gila', 'Rattlesnake', 'Vexor', 'Paladin'):
            pick(pg, 'c3', DATA['sites'][[s['c'] for s in DATA['sites']].index(3)]['n']); menu_pick(pg, nm); wait_fit(pg)
            q = ev("""() => { const y = whFcYou(); let hi = 0, lo = 9, at = ''; for(const s of whCs.data.sites) for(const w of s.w){ const L = npcList(w, whCsShip), l = npcSum(Object.values(npcInc(y, L))) / npcSum(L.map(x => npcSum(x.dt)));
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
            if not q['note'].startswith('Counts what lands both ways: signature, speed and range.') or 'you pulse' in q['note']: out.append(f'the note: {q["note"]!r}')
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
    # 21, 23 to 26. a Paladin in Bastion with three crystals: the page's own presses
    if set(parts) & {'yours', 'lineup', 'step', 'more'}:
        out += yours_cases(pg, parts)
    # 27 to 32. the optional Drifter (133)
    if set(parts) & set(DR_PARTS): out += drifter_cases(pg, parts)
    # 10. 1440 px with a fit open
    if 'layout' in parts:
        sw = ev("() => [document.documentElement.scrollWidth, innerWidth]")
        if sw[0] > sw[1]: out.append(f'1440 px: sideways scroll {sw}')
    ctx.close()
    return out

# 133: two repairers and three batteries (or none); a dreadnought; a Rorqual
def two_reps(name, mids): return f"[Paladin, {name}]\nCore X-Type Large Armor Repairer\nCore X-Type Large Armor Repairer\nDamage Control II\nImperial Navy Multispectrum Energized Membrane\nImperial Navy Heat Sink\nImperial Navy Heat Sink\nImperial Navy Heat Sink\n\n{mids}\nMega Pulse Laser II\nMega Pulse Laser II\nMega Pulse Laser II\nMega Pulse Laser II\nBastion Module I\nImperial Navy Large EMP Smartbomb\nImperial Navy Large EMP Smartbomb\nHeavy Energy Nosferatu II\n\nLarge Capacitor Control Circuit II\nLarge Capacitor Control Circuit II\n\n\n\nConflagration L x8\nImperial Navy Multifrequency L x4\nScorch L x8\n"
BATT = two_reps('three batteries', 'Republic Fleet Large Cap Battery\n' * 3 + 'True Sansha Cap Recharger\n'); NOBATT = two_reps('no battery', 'True Sansha Cap Recharger\n' * 4)
DREAD = "[Revelation, made-up]\nCapital Armor Repairer II\nDamage Control II\n\nCap Recharger II\n\nDual Giga Pulse Laser II, Scorch XL\nSiege Module II\n"
RORQ = "[Rorqual, made-up]\nDamage Control II\n\nCap Recharger II\n"
DRIFTERS = {'Drifter Recon Battleship': 86498, 'Drifter Response Battleship': 37473}
def drifter_kill(name, dps, dt=0.02):   # small steps, CCP's attributes, EVE's recharge curve; None: not in an hour
    a = ccp(DRIFTERS[name]); res = lambda p: sum(a[p + x + 'DamageResonance'] for x in ('Em', 'Thermal', 'Kinetic', 'Explosive')) / 4
    C, T, h, t = a['shieldCapacity'], a['shieldRechargeRate'] / 1000, a['shieldCapacity'], 0.0
    while h > 0:
        x = h / C; h += (10 * C / T * (math.sqrt(x) - x) - dps * res('shield')) * dt; t += dt
        if t > 3600: return None
    t += a['armorHP'] / (dps * res('armor')) + a['hp'] / dps
    return t if t < 3600 else None
def drifter_cases(pg, parts):
    out = []; ev = pg.evaluate
    ev(f"() => {{ window.__mk = {MKYOU}; {MKGUN} window.__sh = (n) => whCs.data.ships.find(s => s.n === n); }}")
    if 'realoff' in parts:   # 27
        run_async(pg, "async (eft) => { whFcSet(await whFcReady((await buildFitFromEft(eft)).f)); }", BATT)
        nm = 'Core X-Type Large Armor Repairer'; tid = next(int(k) for k in SDE.types if SDE.name(k) == nm)
        r = ev("() => { const y = whFcYou(), o = npcOneOff(y), s = whCs.data.sites.find(x => x.n === 'Core Garrison'), R = npcSite(y, s, whCsShip, 'fit'); return [y.est.exact.localReps.map(r => [r.name, r.qty, r.moduleId]), o && o.off, R.map(r => r.oneOff || null), whFcVerdict(s, y, R)]; }")
        if r[0] != [[nm, 2, tid]] or r[1] != nm: out.append(f'a real fit\'s two repairers, with their module\'s id: {r[:2]}')
        if r[2] != [None, nm, None, None] or not r[3].startswith('Holds every wave;') or 'Wave 2: turn one repairer off for the neuts: holds' not in r[3]: out.append(f'Core Garrison on it: wave 2 holds with one repairer off: {r[2:]}')
    if 'drlands' in parts:   # 28
        for name, tid in DRIFTERS.items():
            a = ccp(tid); per = a['damageMultiplier'] / (a['speed'] / 1000)
            if SHIP[name]['id'] != tid or any(abs(x - per * a[k + 'Damage']) > 0.5 for x, k in zip(SHIP[name]['dt'], ('em', 'thermal', 'kinetic', 'explosive'))): out.append(f'{name} in the data file: {SHIP[name]["dt"]}')
            for pt, vt, sig, rt in (({'v': 0, 'sig': 420, 'r': 400}, 0, 420, 400), ({'v': 300, 'sig': 30, 'r': 40}, 300 * (1 + a['speedFactor'] / 100), 30, 40)):
                g = ev("([n, pt]) => { const y = __mk({pt}), s = __sh(n); return npcLands(y, npcMe(y, [s]), s); }", [name, pt]); w = lands(name, vt, sig, rt)
                if min(g) <= 0 or any(abs(x - y) > 1e-5 * max(1, y) for x, y in zip(g, w)): out.append(f'{name} on {pt}: {g}, the port {w}')
        if SHIP['Upgraded Avenger']['rep'] != ccp(37472)['entityArmorRepairAmountPerSecond']: out.append(f'an Upgraded Avenger\'s own repair: {SHIP["Upgraded Avenger"]["rep"]}')
        p = ev("(pt) => { const y = __mk({pt, cands: {groups: [{weaponTypeId: 1, options: []}]}, app: {weapons: []}}), s = __sh('Drifter Recon Battleship'); return npcPick(y, npcMe(y, [s]), s, [[__ammo(1, [0, 0, 0, 105]), __ammo(2, [0, 100, 0, 0])]]).map(o => o.chargeTypeId); }", STILL)
        if p != [2]: out.append(f'thermal is through its shield and armor sooner, though explosive does more to the armor: picked {p}')
    if 'recharge' in parts:   # 29
        for name in DRIFTERS:
            for dps in (500, 800, 1200, 2500, 6000):
                g = ev("([n, d]) => { const F = npcFight(__mk({out: [d / 4, d / 4, d / 4, d / 4]}), [__sh(n)], [], {z: 0}); return F.stuck ? null : F.end; }", [name, dps]); w = drifter_kill(name, dps)
                if (g is None) != (w is None) or (w and abs(g - w) > 0.002 * w): out.append(f'{name} at {dps} DPS: {g}, a step simulation {w}')
        t = ev("() => { whCs.fitF = {csCap: false}; whCs.fitYou = __mk({out: [40, 40, 40, 40], armor: 1e9}); const s = whCs.data.sites.find(x => x.n === 'Core Garrison'), t = whFcDrTxt(s); whFcSet(null); return t; }")
        if t != 'you can’t kill it: too little damage for its HP and its shield recharge': out.append(f'160 DPS: {t!r}')
        t = ev("""(pt) => { const g = {kind: 'turret', optimal: 3000, falloff: 2000, tracking: 100, optimalSigRadius: 100, typeDps: {em: 900, therm: 900, kin: 0, exp: 0}, weaponTypeId: 1}; whCs.fitF = {csCap: false};
          whCs.fitYou = __mk({pt, armor: 1e9, app: {weapons: [g]}, cands: {groups: [{name: 'Gun', weaponTypeId: 1, options: [{chargeTypeId: 1, name: 'A', aw: g}]}]}, reload: [0]}); const t = whFcDrTxt(whCs.data.sites.find(x => x.n === 'Core Garrison')); whFcSet(null); return t; }""", STILL)
        if t != 'you barely hit it at 40 km': out.append(f'guns of 3 km: {t!r}')
    if 'drapart' in parts:   # 30
        q = run_async(pg, """async (eft) => { const go = async (first) => { whFcSet(await whFcReady((await buildFitFromEft(eft)).f)); const y = whFcYou(), o = []; for(const s of whCs.data.sites.filter(s => s.dr)){ if(first) whFcDrRun(s);
            const R = npcSite(y, s, whCsShip, 'fit'), bare = Object.assign({}, s); delete bare.dr; o.push([s.n, whFcVerdict(s, y, R), R.map(r => [r.clear, r.dead, r.cap, r.capLow, r.rows, r.low]), whFcVerdict(bare, y, R)]); if(!first) whFcDrRun(s); } return o; };
          return [JSON.stringify(await go(false)), JSON.stringify(await go(true))]; }""", NOBATT)
        A = json.loads(q[0])
        if q[0] != q[1] or len(A) != 8 or any(a[1] != a[3] or 'Drifter' in a[1] for a in A): out.append('the Drifter changes a site\'s own answer')
        pick(pg, 'c5', 'Core Stronghold'); paste(pg, NOBATT); T = lambda q: ev(f"() => (document.querySelector('{q}') || {{}}).textContent || ''"); a = [T('[data-wh-cs-res]'), T('[data-wh-cs-dr]')]
        pick(pg, 'c5', 'Core Garrison'); a += [T('[data-wh-cs-res]'), T('[data-wh-cs-dr]')]; pick(pg, 'c5', 'Unsecured Frontier Server Bank'); a.append(T('[data-wh-cs-dr]'))
        if not (a[0].startswith('Holds every wave') and a[1].startswith('Optional, the Drifter: Drifter Recon Battleship: don’t attack the relay: your capacitor runs dry at ') and a[2].startswith('Breaks in wave ') and a[3] == a[1] and a[4] == ''): out.append(f'a site held with a Drifter that isn\'t, one not held, a data site: {a}')
        pick(pg, 'c5', 'Core Garrison', 'trig'); y = T('[data-wh-cs-drb] .wh-cs-yw.bad'); am = T('[data-wh-cs-drb] .wh-cs-yw:not(.bad)'); pg.click('[data-wh-cs-view="site"]')
        w = ev("() => { const y = whFcYou(), r = whFcDrRun(whCsPicked()), x = whFcDrShip(whCsPicked()); return [npcPick(y, npcMe(y, [x]), x, r.sets)[0].name, r.sets[0].length, y.cands.groups[0].options.length]; }")
        if w[2] != 3 or w[1] > 2 or am != 'Ammo: ' + w[0]: out.append(f'the ammo it is worked out with, by name: {am!r}, {w}')
        if y != 'You: ' + a[3].split('Battleship: ')[1].rstrip('.'): out.append(f'the Triggers view\'s line is the same answer: {y!r}')
    if 'drdry' in parts:   # 31
        C, RECH, best = 6000.0, 600000, [[10000, 20.0, 0, False, 0, False]]; a = ccp(86498)
        n = 200   # more cycles than it lives
        o = oracle([{'id': 'd', 'capacity': C, 'rechargeMs': RECH, 'drains': best + [[int(a['behaviorEnergyNeutralizerDuration']), a['energyNeutralizerAmount'], n, True, 1e12, False]], 'start': C, 'reload': True, 'tMaxMs': 1500000, 'ends': True}])['d']
        for who, need in (({'turret': True, 'grp': 'Energy Weapon'}, True), ({'grp': 'Shield Hardener'}, True), ({'grp': 'Armor Repair Unit'}, True), ({'grp': 'Stasis Web'}, False), ({'grp': 'Sensor Booster'}, False)):
            r = ev("""([si, who]) => { whCs.fitF = {csCap: false}; whCs.fitYou = __mk({out: [300, 300, 300, 300], armor: 1e9, si: Object.assign({}, si, {who: [Object.assign({tid: 1}, who)]})}); const s = whCs.data.sites.find(x => x.n === 'Core Garrison');
              const r = whFcDrRun(s), t = whFcDrTxt(s); whFcSet(null); return [r.dead === undefined ? null : r.dead, r.clear || null, r.capEmpty, t]; }""", [{'capacity': C, 'rechargeMs': RECH, 'best': best}, who])
            if r[2] is None or abs(r[2] - o['timeToEmptySec']) > 1e-6 or (r[0] == r[2]) != need or (r[0] is None) == need: out.append(f'{who["grp"]}: dry at {r[2]} (pyfa {o["timeToEmptySec"]}), stops it {need}: {r}')
            if need != r[3].startswith('don’t attack the relay: your capacitor runs dry at ') or (not need and not (r[3].startswith('holds (armor ') and r[3].endswith(' · capacitor runs dry, which doesn’t stop you'))): out.append(f'{who["grp"]}: its words {r[3]!r}')
    if 'drwhich' in parts:   # 32
        for eft, want in ((BATT, 'Drifter Recon Battleship'), (DREAD, 'Drifter Response Battleship'), (RORQ, 'Drifter Recon Battleship')):
            g = run_async(pg, "async (eft) => { whFcSet(await whFcReady((await buildFitFromEft(eft)).f)); return whFcDrShip(whCs.data.sites.find(x => x.dr)).n; }", eft)
            if g != want: out.append(f'{eft[:12]}: {g}, want {want}')
        caps = sorted(int(k) for k, x in SDE.groups.items() if x['categoryID'] == 6 and SDE._en(x['groupName']) in ('Dreadnought', 'Lancer Dreadnought', 'Carrier', 'Supercarrier', 'Force Auxiliary', 'Titan'))
        if len(caps) != 6 or ev('() => WH_CS_CAPS.slice().sort((a, b) => a - b)') != caps: out.append(f'the capital groups, by CCP\'s names {caps}')
    return out

CRYSTALS = "[Paladin, three crystals]\nLarge Armor Repairer II\nLarge Armor Repairer II\nMultispectrum Energized Membrane II\nMultispectrum Energized Membrane II\nHeat Sink II\nCapacitor Power Relay II\nCapacitor Power Relay II\n\nCap Recharger II\nCap Recharger II\nCap Recharger II\nCap Recharger II\n\nMega Pulse Laser II, Conflagration L\nMega Pulse Laser II, Conflagration L\nMega Pulse Laser II, Conflagration L\nMega Pulse Laser II, Conflagration L\nBastion Module I\nImperial Navy Large EMP Smartbomb\nImperial Navy Large EMP Smartbomb\n\nLarge Capacitor Control Circuit II\nLarge Capacitor Control Circuit II\n\n\nHammerhead II x5\n\nScorch L x4\nImperial Navy Multifrequency L x4\n"
def paste(pg, eft):
    menu_pick(pg, 'Paste'); pg.fill('[data-wh-cs-paste]', eft); pg.click('[data-wh-cs-use]'); wait_fit(pg)
TRIG = "() => [...document.querySelectorAll('.wh-cs-w')].map(w => ({t: w.textContent, rows: [...w.querySelectorAll('li')].map(l => l.textContent)}))"
STEP = """(dt) => { const you = whFcYou(), bad = []; let n = 0;   // written apart from npcFight: small steps, plain loops
  for(const s of whCs.data.sites) npcSite(you, s, whCsShip, 'fit').forEach((r, k) => { const L = npcList(r.rows, whCsShip), F = npcFight(you, L, r.sets, r); n++;
    const S = L.map((x, j) => ({s: x, hp: x.L.map(l => l[0]), b: npcBombOn(you, x), last: j >= L.length - r.z, dead: null})); let t = 0, prev = null, free = [], end = Infinity;
    while(t < 3600){ const A = S.filter(x => x.dead === null); if(!A.length){ end = t; break; } const me = npcMe(you, A.map(x => x.s)); let g = null; for(const x of A) if(!x.b && !x.last){ g = x; break; } if(!g) for(const x of A) if(x.b){ g = x; break; } if(!g) g = A[0];
      const on = A.some(x => x.b) && (!r.hold || !A.some(x => !x.b)), p = npcPick(you, me, g.s, r.sets); if(!prev) free = p.map(() => 0); else p.forEach((o, i) => { if(o !== prev[i] && you.reload[i] > 0.1) free[i] = t + you.reload[i]; }); prev = p;
      const d = npcHit(you, me, g.s, p.map((o, i) => t < free[i] - 1e-9 ? null : o)), lay = (x) => x.hp[0] > 0 ? 0 : x.hp[1] > 0 ? 1 : 2;
      for(const x of A){ const q = x.s.L[lay(x)][1]; let v = 0; DMG.forEach((e, i) => { if(x === g) v += d[e] * q[i]; if(on && x.b) v += x.b[e] * q[i]; }); x.hp[lay(x)] -= v * dt; }
      const H = A.filter(x => x.hp[0] <= 0 && x.hp[1] > 0 && x.hp[1] < x.s.L[1][0]); for(const x of H) x.hp[1] += x.s.rep * dt; for(const y of A) if(y.s.rr){ const h = H.filter(x => x !== y); for(const x of h) x.hp[1] += y.s.rr / h.length * dt; } for(const x of H) x.hp[1] = Math.min(x.hp[1], x.s.L[1][0]);
      t += dt; for(const x of A) if(x.hp[2] <= 0) x.dead = t; }
    const e = F.stuck ? Infinity : F.end; if(e !== end && !(Math.abs(e - end) <= Math.max(0.3, end * 0.01))) bad.push([s.n, k + 1, e, end]); }); return [n, bad.slice(0, 4)]; }"""
def yours_cases(pg, parts):
    out = []; ev = pg.evaluate
    site = 'Core Garrison'; S5 = next(s for s in DATA['sites'] if s['n'] == site and s['c'] == 5)
    pick(pg, 'c5', site); paste(pg, CRYSTALS)
    if 'yours' in parts:
        q = ev("""() => { const y = whFcYou(), me = npcMe(y, []), G = y.cands.groups[0].options, nd = Object.assign({}, y, {memo: new Map(), est: Object.assign({}, y.est, {application: Object.assign({}, y.est.application, {drones: []})})});
          return {r: me.radius, v: me.speed, o: G.map(o => ({n: o.name, w: [o.aw.optimal, o.aw.falloff, o.aw.tracking, o.aw.optimalSigRadius], d: DMG.map(d => o.aw.typeDps[d] || 0), cap: o.capNeed})), hit: whCs.data.ships.map(s => G.map(o => DMG.map(d => npcHit(nd, me, s, [o])[d])))}; }""")
        if len(q['o']) != 3 or q['v'] != 0: out.append(f'the made-up Paladin: three crystals, still in Bastion: {q["o"]}')
        bon = {o['n']: ccp(next(int(k) for k in SDE.types if SDE.name(k) == o['n'])).get('capNeedBonus', 0) for o in q['o']}; base = [o['cap'] / (1 + bon[o['n']] / 100) for o in q['o']]
        if max(base) - min(base) > 1e-9 * max(base) or len(set(bon.values())) < 2: out.append(f'each crystal\'s capacitor need is one shot times its own capNeedBonus {bon}: {[o["cap"] for o in q["o"]]}')
        for s, H in zip(S, q['hit']):
            a = ccp(s['id']); d = a.get('entityFlyRange', 0) or 30000
            for o, g in zip(q['o'], H):
                m = turret(*o['w'], d, 0, q['r'], a.get('entityCruiseSpeed', 0), 90, SDE.types[str(s['id'])]['radius'], a['signatureRadius'])
                if any(abs(x - y * m) > 1e-5 * max(1, y * m) for x, y in zip(g, o['d'])): out.append(f'{o["n"]} on {s["n"]}: {g}, the port {[y * m for y in o["d"]]}'); break
        r = ev("""([s]) => { const g = {kind: 'turret', optimal: 3000, falloff: 2000, tracking: 100, optimalSigRadius: 100, typeDps: {em: 100, therm: 0, kin: 0, exp: 0}, weaponTypeId: 1}, f = (o) => { const y = __mk(Object.assign({app: {weapons: [g]}}, o)); return npcHit(y, npcMe(y, [s]), s, []).em; };
          return [f({pt: {v: 50, sig: 125, r: 150}}), f({pt: {v: 50, sig: 125, r: 150, on: {v: 800, sig: 125}}, prop: 'afterburner'})]; }""", [npc('far', 1000, 19000, 1)])
        if not (r[0] < 1 and r[1] > 95): out.append(f'3 km guns on a ship at 19 km: nothing when slower, all when faster: {r}')
        pick(pg, 'c5', site, 'trig'); T = ev(TRIG); R = ev("() => whFcRun(whCsPicked()).map(r => ({hold: r.hold, rows: r.rows, std: r.std ? [r.std.clear || null] : null, sets: r.sets[0].map(o => o.name), clear: r.clear === undefined ? null : r.clear}))")
        for k, (t, r) in enumerate(zip(T, R)):
            if ('Hold your smartbombs until the others are dead: they kill the trigger.' in t['t']) != r['hold'] or r['hold'] != (k == 1): out.append(f'wave {k + 1}: the bombs held only in wave 2, whose trigger they reach: {r["hold"]}')
            if f'Ammo: {r["sets"][0]}' not in t['t'] and not (len(r['sets']) == 2 and f'Ammo: {r["sets"][1]}, and {r["sets"][0]} for the ' in t['t']): out.append(f'wave {k + 1}: its ammo {r["sets"]}: {t["t"][:260]!r}')
            if len(t['rows']) != len(r['rows']): out.append(f'wave {k + 1}: the rows are the order\'s')
        if not any(len(r['sets']) == 2 for r in R[:4]): out.append(f'the case needs a wave with two ammos: {[r["sets"] for r in R]}')
        x = ev("""() => { const you = whFcYou(), s = whCsPicked(); let cap = you.si.capacity; const one = npcOneOff(you); return whFcRun(s).map(r => { const q = npcRunWave(you, one, npcList(r.rows, whCsShip), cap, r.sets, r), o = [q.clear === r.clear, q.capLow === r.capLow]; cap = r.capEmpty !== null ? 0 : r.cap; return o; }); }""")
        if not all(all(y) for y in x): out.append(f'each wave\'s result is a run with exactly the ammo and order named: {x}')
        if ev("() => [...document.querySelectorAll('.wh-cs-w')].some(w => /Ammo:/.test(w.textContent) && /Capital escalation/.test(w.textContent))"): out.append('escalations get no ammo line')
    if 'lineup' in parts:   # the setting, its words, a reload
        pick(pg, 'c5', 'Core Stronghold', 'trig'); on = "() => [...document.querySelectorAll('[data-wh-cs-ord]')].filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.whCsOrd).join()"
        a = [ev(on), ev(TRIG), ev("() => whFcRun(whCsPicked()).map(r => r.std ? [r.clear, r.std.clear] : null)")]
        w = next((k for k, x in enumerate(a[2]) if x), None)
        if a[0] != 'fit' or w is None: out.append(f'starts on For your fit, with a wave changed: {a[0]}, {a[2]}')
        else:
            c, s_ = a[2][w]; m = f'Order changed for your fit; in the standard order it takes {int(round(s_)) // 60}:{int(round(s_)) % 60:02d}.'
            if m not in a[1][w]['t'] or not c < 0.9 * s_: out.append(f'the changed wave says so and is over 10% sooner ({c}, {s_}): {a[1][w]["t"][:200]!r}')
        if any(('Order changed' in x['t']) != bool(y) for x, y in zip(a[1], a[2])): out.append('only a changed wave says so')
        pg.click('[data-wh-cs-ord="std"]'); pg.wait_for_timeout(150); b_ = [ev(on), ev(TRIG)]
        want = ev("() => whCsPicked().w.map(w => whCsOrder(w).map(l => whCsShip(l[2]).n))")
        if b_[0] != 'std' or any('Order changed' in x['t'] for x in b_[1]) or any([n in r for n, r in zip(ns, x['rows'])] != [True] * len(ns) or len(ns) != len(x['rows']) for ns, x in zip(want, b_[1])): out.append(f'Standard is today\'s order: {[x["rows"] for x in b_[1]][:2]}')
        if ev("() => localStorage.getItem('tvWhCsOrder')") != '{"v":1,"ord":"std"}': out.append(f'the setting is kept: {ev("() => localStorage.getItem(`tvWhCsOrder`)")}')
        ev("() => { whCs.ord = null; whCsPaint(); }"); k1 = ev(on); ev("() => { localStorage.setItem('tvWhCsOrder', '[7'); whCs.ord = null; whCsPaint(); }"); k2 = ev(on)
        if [k1, k2] != ['std', 'fit']: out.append(f'read back from the browser, unreadable: For your fit: {k1}, {k2}')
        ev("() => localStorage.removeItem('tvWhCsOrder')"); menu_pick(pg, 'Your DPS') if pg.locator('[data-wh-cs-fit]').count() else (pg.click('[data-wh-cs-view="site"]'), menu_pick(pg, 'Your DPS'))
        pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(100)
        if pg.locator('[data-wh-cs-ord]').count() or not ev("() => document.querySelector('.wh-cs-det').textContent").count('Kill order: scram, web and neut first'): out.append('with Your DPS: no setting, the standard order\'s line')
        pg.click('[data-wh-cs-view="site"]'); paste(pg, CRYSTALS)
    if 'step' in parts:
        for eft in (CRYSTALS, RATTLE.replace('Scourge Fury Cruise Missile\n\nLarge', 'Scourge Fury Cruise Missile\n\nLarge') + '\nScourge Precision Cruise Missile x100\n'):
            paste(pg, eft); n, bad = ev(STEP, 0.02)
            if n < 150 or bad: out.append(f'the kills against a 0.02 s step simulation ({n} waves): {bad}')
        paste(pg, CRYSTALS)
    if 'more' in parts:
        pick(pg, 'c5', site); paste(pg, CRYSTALS.replace('Scorch L x4\n', ''))
        V = "() => JSON.stringify([document.querySelector('[data-wh-cs-res]').textContent, whFcRun(whCsPicked()).map(r => [r.clear, r.dead, r.cap, r.sets.map(l => l.map(o => o.name))])])"
        v0 = ev("() => { const p = whCsPicked(), R = npcSite(whFcYou(), p, whCsShip, 'fit'); return JSON.stringify([whFcVerdict(p, whFcYou(), R), R.map(r => [r.clear, r.dead, r.cap, r.sets.map(l => l.map(o => o.name))])]); }")
        pg.wait_for_function("() => whFcRun(whCsPicked()).bring", timeout=60000); pg.wait_for_timeout(200)
        m = ev("() => [...document.querySelectorAll('.wh-cs-you .wh-cs-yw')].map(x => x.textContent)"); tag = ev("() => [...document.querySelectorAll('.wh-cs-you .wh-cs-yw .wh-sc')].map(x => x.className)")
        if m != ['Not in your fitScorch L would get you through wave 4.'] or tag != ['wh-sc d-mid']: out.append(f'the Site view names the ammo that isn\'t aboard, amber: {m}, {tag}')
        if ev(V) != v0: out.append(f'the verdict and times don\'t count on it: {v0[:200]} / {ev(V)[:200]}')
        pg.click('[data-wh-cs-view="trig"]'); t = ev(TRIG)[3]['t']; c = ev("() => { const R = whFcRun(whCsPicked()); return [R[3].bring === undefined, R.bring[3][1].clear, whFcYou().cands.groups[0].options.map(o => o.name).includes('Scorch L')]; }")
        if f'Not in your fitScorch L would finish this wave in about {int(round(c[1])) // 60}:{int(round(c[1])) % 60:02d}. Nothing you brought can.' not in t or c[2] or 'Ammo: Scorch' in t: out.append(f'wave 4: the line, apart from "Ammo:": {t[:330]!r}')
        if 'you barely hit the Sleepless Keepers at 65 km' not in t: out.append(f'why wave 4 can\'t be finished: {t[:200]!r}')
        pg.click('[data-wh-cs-view="site"]'); paste(pg, CRYSTALS); pg.wait_for_function("() => whFcRun(whCsPicked()).bring", timeout=60000)
        if ev("() => Object.values(whFcRun(whCsPicked()).bring).some(x => whFcYou().cands.groups[0].options.some(o => o.name === x[0]))"): out.append('never ammo that\'s aboard')
    return out

def refused_case(b, html, errs):   # 25: ESI refuses the ammo lookups of a fit already worked out; then ESI down
    out = []; ctx, pg, hits = start(b, html, 1440, errs); ev = pg.evaluate
    ev(SEED, 'c5'); pg.wait_for_timeout(150); open_sites(pg); pick(pg, 'c5', 'Core Garrison'); menu_pick(pg, 'Your DPS')
    ready = "async ([eft, name]) => { window[name] = await whFcReady((await buildFitFromEft(eft)).f); }"; run_async(pg, ready, [CRYSTALS, '__f1']); run_async(pg, ready, [CRYSTALS, '__f2'])
    n = {'t': 0}
    def no(r): n['t'] += 1; r.fulfill(status=500, headers={'access-control-allow-origin': '*'}, body='{"error":"no"}')
    pg.route(re.compile(r'https://esi\.evetech\.net/.*/universe/(types|groups)/.*'), no)
    show = "(name) => { whCs.fit = 'paste'; whFcSet(window[name]); whCsPaint(); }"; note = "() => [...document.querySelectorAll('[data-wh-cs-more]')].map(x => x.textContent).join('|')"
    ev(show, '__f1'); pg.wait_for_function("() => whFcRun(whCsPicked()).bring", timeout=20000); pg.wait_for_timeout(300); a, t = n['t'], ev(note)
    if not 1 <= a <= 8 or t.count('(WH-08)') != 1 or 'Pick your fit again to retry.' not in t: out.append(f'ESI refusing: the first refusal stops the rest (at most the 8 in the air) and says WH-08 once: {a} requests, {t!r}')
    if 'Holds every wave' not in ev(YOU): out.append(f'the verdict stands without it: {ev(YOU)[:160]!r}')
    pg.click('[data-wh-cs-view="trig"]'); pg.click('[data-wh-cs-ord="std"]'); pg.wait_for_timeout(200); pg.click('[data-wh-cs-view="site"]'); pick(pg, 'c5', 'Core Stronghold'); pg.wait_for_timeout(500)
    if n['t'] != a: out.append(f'no second try on later paints, orders or sites: {a}, then {n["t"]}')
    ev("() => { esiDown.on = true; }"); ev(show, '__f2'); pg.wait_for_function("() => whFcRun(whCsPicked()).bring", timeout=20000); pg.wait_for_timeout(300)
    if n['t'] != a or 'ESI is down' not in ev(note): out.append(f'ESI down: nothing asked, and said: {n["t"] - a} requests, {ev(note)!r}')
    ctx.close(); return out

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
    tall = ev("() => [...document.querySelectorAll('[data-wh-cs-ord]')].map(b => b.getBoundingClientRect().height)")   # 122
    if len(tall) != 2 or min(tall) < 43.5: out.append(f'390 px: the kill order\'s buttons {tall}')
    if ev("() => document.querySelectorAll('.wh-cs-yw').length") < 1: out.append('390 px: the Triggers view has the You lines')
    sw = ev("() => [document.documentElement.scrollWidth, innerWidth, ...(q => [q.scrollWidth, q.clientWidth])(document.querySelector('.wh-pop[data-pop=\"sites\"]'))]")
    if sw[0] > sw[1] or sw[2] > sw[3] + 1: out.append(f'390 px: sideways scroll {sw}')
    pg.click('[data-wh-cs-back]'); pg.click('[data-wh-cs-cls="c5"]'); pg.click('[data-wh-cs-site="Core Garrison"]'); wait_fit(pg); pg.wait_for_timeout(100)   # 133: the Drifter's block, still in the Triggers view
    if pg.locator('[data-wh-cs-view="trig"][aria-pressed="false"]').count(): pg.click('[data-wh-cs-view="trig"]'); pg.wait_for_timeout(100)
    tall = ev("() => [...document.querySelectorAll('[data-wh-cs-drb] button[data-npc]')].map(b => b.getBoundingClientRect().height)"); sw = ev("() => (q => [q.scrollWidth, q.clientWidth])(document.querySelector('.wh-pop[data-pop=\"sites\"]'))")
    if len(tall) != 2 or min(tall) < 43.5 or sw[0] > sw[1] + 1: out.append(f'390 px: the Drifter\'s two names {tall}, sideways {sw}')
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

DR_PARTS = ('realoff', 'drlands', 'recharge', 'drapart', 'drdry', 'drwhich')   # 133
PARTS = DR_PARTS + ('kill', 'order', 'cap', 'verdict', 'oneoff', 'vast', 'gas', 'picker', 'drones', 'mwd', 'cargo', 'pulsed', 'layout',
         'lands', 'webs', 'closer', 'words', 'cap15', 'drugs', 'bare', 'lines', 'bombs', 'orders', 'ammo', 'yours', 'lineup', 'step', 'more')
def cases(b, html, parts=PARTS + ('phone', 'esi', 'refused'), data=None):
    errs = []
    out = fit_cases(b, html, parts, errs, data) if set(parts) & set(PARTS) else []
    if 'phone' in parts: out += phone_case(b, html, errs)
    if 'esi' in parts: out += esi_case(b, html, errs)
    if 'refused' in parts: out += refused_case(b, html, errs)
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
    ('no remote repairs in the kill time', [("d -= x.s.rep; if(hurt[i]) alive", "d -= x.s.rep; if(false) alive")], ('kill',)),
    ('damage constant for the whole wave', [("dead = npcTankRun(def, st, npcInc(you, g.alive),", "dead = npcTankRun(def, st, npcInc(you, ships),")], ('order',)),
    ('the capacitor restarted full each wave', [("    cap = r.capEmpty !== null ? 0 : r.cap; return r;\n", "    cap = you.si ? you.si.capacity : 0; return r;\n")], ('cap',)),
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
    ('their webs never lifted', [("dead = npcTankRun(def, st, npcInc(you, g.alive),", "dead = npcTankRun(def, st, ((me) => { const o = {em: 0, therm: 0, kin: 0, exp: 0}; for(const s of g.alive) npcLands(you, me, s).forEach((x, j) => { o[DMG[j]] += x; }); return o; })(npcMe(you, ships)),")], ('webs',)),
    ('webs ignored', [("alive.filter(s => s.a && s.a[5] && s.a[2] <= s.a[5])", "alive.filter(s => false)")], ('webs',)),
    ('an MWD counted as on', [("dmgTargetObj(pt, you.prop === 'afterburner', 1)", "dmgTargetObj(pt, !!you.prop, 1)")], ('webs',)),
    ('one direction only', [("angs = me.speed > 0 ? NPC_ANG : [0];", "angs = [90];")], ('lands',)),
    ('a cargo drug applied to the fit itself', [("g = Object.assign({}, f);\n  const slot", "g = f;\n  const slot")], ('drugs',)),
    ('cargo drugs ignored', [("  if(names.length){\n    const take", "  if(false){\n    const take")], ('drugs',)),
    ('a second drug for one slot', [("if(b === null || used.has(b) || PYFA", "if(b === null || PYFA")], ('drugs',)),
    ('modules set to "No charge" forgotten', [("f.droneStates || null, chgEngineOptions(f, x));\n  }\n  g.csDrugs", "f.droneStates || null, {fitSource: x.fitSource || null, mutated: x.mutated || null, fighterStates: f.fighterStates || null});\n  }\n  g.csDrugs")], ('drugs',)),
    ('a picked charge counted as aboard', [("if(f.inputOwn) g.inputOwn = take(f.inputOwn);", "g.inputOwn = null;")], ('drugs',)),
    ('never closer than its orbit', [("if(me.speed > v) for(let n = 1; n < 25; n++) if(at(", "if(false) for(let n = 1; n < 25; n++) if(at(")], ('closer',)),
    ('smartbomb reach ignored', [("w.kind === 'smartbomb' && w.maxRange >= s.a[2]", "w.kind === 'smartbomb'")], ('bombs',)),
    # 122
    ('your damage raw', [("  if(!me || !s.a) return you.out;\n", "  return you.out;\n")], ('yours',)),
    ('your guns never closer', [("if(me.speed > v) for(let n = 1; n < 25; n++){ const x", "if(false) for(let n = 1; n < 25; n++){ const x")], ('yours',)),
    ('bombs on one ship at a time', [("(x.bomb && on ? npcEff(x.bomb, r) : 0)", "(x.bomb && on && x === alive.find(y => y.bomb) ? npcEff(x.bomb, r) : 0)")], ('bombs',)),
    ('bombs at once with the trigger in reach', [("on = alive.some(x => x.bomb) && (!o.hold || alive.every(x => x.bomb))", "on = alive.some(x => x.bomb)")], ('bombs',)),
    ('bombs draining with nothing in reach', [("on = alive.some(x => x.bomb) && (!o.hold", "on = (!o.hold")], ('bombs',)),
    ('the trigger shot before the ships in reach', [("alive.find(x => !x.bomb && !x.z) ||", "alive.find(x => !x.bomb) ||")], ('bombs',)),
    ('each hurt ship gets every repair', [("d -= y.s.rr / hurt.filter((q, m) => q && m !== j).length;", "d -= y.s.rr;")], ('bombs',)),
    ('the whole trigger type held back everywhere', [("keep = whole || trg.some", "keep = true || trg.some")], ('orders',)),
    ('one trigger last where the next wave comes early', [("keep = whole || trg.some", "keep = trg.some")], ('orders',)),
    ('scramblers anywhere in the order', [("const ok = (p) => p.every(", "const ok = (p) => true || p.every(")], ('orders',)),
    ('any better order taken', [("npcWorth(f, r)) r = Object.assign(f, {std: r}); }", "npcLess(f, r)) r = Object.assign(f, {std: r}); }")], ('orders',)),
    ('no second pass in the shorter search', [("for(let more = true; more;){ more = false;", "for(let more = false; more;){ more = false;")], ('orders',)),
    ('the setting not kept', [("whPut(WH_CS_ORD_KEY, {v: 1, ord: whCs.ord});", "")], ('lineup',)),
    ('"Order changed" with nothing changed', [("return (o ? `<div class=\"wh-cs-yw\">", "return (o || (o = r) ? `<div class=\"wh-cs-yw\">")], ('lineup',)),
    ('an ammo swap takes no time', [("swap[g] = t + you.reload[g]; });", "swap[g] = 0; });")], ('ammo',)),
    ('always two ammos', [("w = npcWorth(p.r, a.r) ? p : a;", "w = p;")], ('ammo',)),
    ('the loaded ammo\'s capacitor for every ammo', [("return need.size ? Object.assign({}, you.si,", "return false ? Object.assign({}, you.si,")], ('ammo',)),
    ('missiles cut by their total damage', [("(g(654, 0) > 0 ? dm : [npcSum(dm)])", "[npcSum(dm)]")], ('ammo',)),
    ('ammo that isn\'t aboard counted in the verdict', [("  if(Object.keys(R.bring).length) whCsPaint();", "  for(const [k, x] of Object.entries(R.bring)) Object.assign(R[k], {stuck: undefined, dead: undefined}, x[1]); if(Object.keys(R.bring).length) whCsPaint();")], ('more',)),
    ('every lookup asked after a refusal', [("if(bad || cache.has(id)) return;", "if(cache.has(id)) return;"), ("if(!bad) await get(id);", "await get(id);")], ('refused',)),
    ('lookups while ESI is down', [("(esiDownNow() || bgEsiUse().wait > 0)", "false")], ('refused',)),
    ('a failed lookup says nothing', [("R.bring = {}; R.bringErr = err;", "R.bring = {}; R.bringErr = '';")], ('refused',)),
    # 133
    ('a repairer without its module\'s id', [("qty: r.qty, moduleId: r.moduleId};", "qty: r.qty};")], ('realoff',)),
    ('a Drifter\'s kinetic and explosive dropped', [("(i < 2 || !m ? gun : mis)", "(i < 2 ? gun : mis)")], ('drlands',)),
    ('its ammo by the armor alone', [("return [s.L[0][0] > 0 ? 1 /", "return [false ? 1 /")], ('drlands',)),
    ('no shield recharge', [("if(k === 0 && x.s.rech){", "if(false){")], ('recharge',)),
    ('the Drifter counted in the site\'s verdict', [("const bad = R.findIndex(whFcBad), upto", "const bad = s.dr && whFcBad(whFcDrRun(s)) ? 0 : R.findIndex(whFcBad), upto")], ('drapart',)),
    ('its ammo not said', [("+ (a ? `<div class=\"wh-cs-yw\"><b>Ammo:</b> ${escapeHtml(a)}</div>` : '');", ";")], ('drapart',)),
    ('half a capacitor at the start', [("[s], you.si ? you.si.capacity : 0, sets", "[s], you.si ? you.si.capacity / 2 : 0, sets")], ('drdry',)),
    ('a dry capacitor ignored', [("if(need && r.capEmpty !== null &&", "if(false && r.capEmpty !== null &&")], ('drdry',)),
    ('any module needs the capacitor', [("(you.si.who[k].turret || NPC_NEEDS_CAP.includes(you.si.who[k].grp))", "true")], ('drdry',)),
    ('always the Recon', [("s.dr[whCs.fitF.csCap ? 1 : 0]", "s.dr[0]")], ('drwhich',)),
    ('the wave line always raw', [("const on = !r ? '' : r.lands >= r.raw * 0.97 ?", "const on = !r ? '' : true ?")], ('lines',)),
]

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        out, errs = cases(b, HTML)
        for o in out: check(False, o)
        check(not out, 'kill times, kill order, the capacitor against pyfa, drones, the verdict, ESI refusing, the picker, gas sites, the MWD line, cargo crystals, pulsed modules, one repairer off, Vast, 1440 and 390 px, what lands on you, webs, drugs in cargo, barely hit, the wave lines, one repairer off on a real fit, the optional Drifter')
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
