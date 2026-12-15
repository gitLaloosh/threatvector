"""Prototype (research session 2026-12-12): the combat sites guide's data file.
Reads the hand-kept site table (wh_sites.txt: waves and triggers from the EVE University wiki's per-site pages, CC BY-SA 4.0)
and CCP's Sleeper stats (pyfa's copy of the SDE, tools/pyfa_sde.py), writes wh-sites.json.
    PYFA_SRC=… python3 -I gen_wh_sites.py <repo> <wh_sites.txt> <out.json>
"""
import sys, re, json
REPO, SRC, OUT = sys.argv[1:4]
sys.path.insert(0, REPO + '/tools')
import pyfa_sde as S

def A(t): return {S.aname(x['attributeID']): x['value'] for x in S.td.get(str(t), {}).get('dogmaAttributes', [])}
def E(t): return {S.ename(x['effectID']) for x in S.td.get(str(t), {}).get('dogmaEffects', [])}
DMG = ('emDamage', 'thermalDamage', 'kineticDamage', 'explosiveDamage')
CLS = {'Frigate': 'f', 'Cruiser': 'c', 'Battleship': 'b'}

def ship(name):
    ts = sorted((k for k in S.types if S.name(k) == name), key=int)
    if not ts: raise SystemExit(f'no CCP type named {name!r}')
    t = ts[0]; a = A(t); e = E(t); g = S.gname(t)
    c = 's' if 'Sentry' in g else 'f' if 'Emergent' in g else 'c' if 'Awakened' in g else 'b'
    tur = mis = 0.0; dt = [0, 0, 0, 0]
    if 'targetAttack' in e and a.get('speed'):
        per = a.get('damageMultiplier', 1) / (a['speed'] / 1000)
        tur = per * sum(a.get(k, 0) for k in DMG); dt = [dt[i] + per * a.get(k, 0) for i, k in enumerate(DMG)]
    if 'missileLaunchingForEntity' in e and a.get('entityMissileTypeID'):
        m = A(int(a['entityMissileTypeID'])); per = a.get('missileDamageMultiplier', 1) / (a['missileLaunchDuration'] / 1000)
        mis = per * sum(m.get(k, 0) for k in DMG); dt = [dt[i] + per * m.get(k, 0) for i, k in enumerate(DMG)]
    res = lambda p: sum(a.get(p + r + 'DamageResonance', 1) for r in ('Em', 'Thermal', 'Kinetic', 'Explosive')) / 4
    ehp = a.get('shieldCapacity', 0) / res('shield') + a.get('armorHP', 0) / res('armor') + a.get('hp', 0) / res('')
    selfrep = (a.get('entityArmorRepairAmount', 0) / (a.get('entityArmorRepairDuration', 1) / 1000)) if any('ArmorRepairing' in x for x in e) else 0
    rr = a.get('npcRemoteArmorRepairAmount', 0) * a.get('npcRemoteArmorRepairChance', 0) / (a.get('npcRemoteArmorRepairDuration', 1) / 1000) if 'NPCRemoteArmorRepair' in e else 0
    neut = a.get('energyNeutralizerAmount', 0) / (a.get('energyNeutralizerDuration', 1) / 1000) if any('Neutralizer' in x for x in e) else 0
    web = -a.get('speedFactor', 0) if 'modifyTargetSpeed2' in e else 0
    scr = 2 if 'warpScrambleTargetMWDBlockActivationForEntity' in e else 1 if 'warpScrambleForEntity' in e else 0
    r = lambda v: int(round(v))
    return {'n': name, 'c': c, 'id': int(t), 'dps': r(tur + mis), 'dt': [r(x) for x in dt], 'ehp': r(ehp), 'arm': round(res('armor'), 3),
            'rep': r(selfrep), 'rr': r(rr), 'neut': r(neut), 'web': r(web), 'scr': scr, 'sig': r(a.get('signatureRadius', 0)),
            'v': r(a.get('maxVelocity', 0)), 'orb': r(a.get('entityFlyRange', 0) / 1000), 'rng': r(a.get('maxRange', 0) / 1000)}

ships, idx = [], {}
def sid(n):
    if n not in idx: idx[n] = len(ships); ships.append(ship(n))
    return idx[n]
def line(s):
    out = []
    for p in s.split(';'):
        m = re.match(r'\s*(\d+)(?:-(\d+))?\s+(.+?)(\*?)\s*$', p)
        lo, hi = int(m.group(1)), int(m.group(2) or m.group(1))
        out.append([lo, hi, sid(m.group(3)), 1 if m.group(4) else 0])
    return out
sites = []
for l in open(SRC, encoding='utf-8'):
    l = l.rstrip('\n')
    if l.startswith('SITE|'):
        _, c, k, n, isk, ed = l.split('|'); sites.append({'c': int(c), 'k': k, 'n': n, 'isk': int(isk), 'ed': ed, 'w': [], 'esc': [], 'act': [], 'note': ''})
    elif l.startswith('W:'): sites[-1]['w'].append(line(l[2:]))
    elif l.startswith('E:'): sites[-1]['esc'] = [line(x) for x in l[2:].split('|')]
    elif l.startswith('T:'): w, txt = l[2:].strip().split(' ', 1); sites[-1]['act'].append([int(w), txt])
    elif l.startswith('R:'): sites[-1]['rand'] = 1
    elif l.startswith('N:'): sites[-1]['note'] = l[2:].strip()
json.dump({'v': 1, 'src': 'EVE University wiki (CC BY-SA 4.0), per-site pages read 2026-12-12; ship stats: CCP SDE via pyfa', 'ships': ships, 'sites': sites},
          open(OUT, 'w'), separators=(',', ':'))
print(len(ships), 'ships,', len(sites), 'sites')
