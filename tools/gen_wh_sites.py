"""Generate data/wh-sites.json (build queue 106): the Wormholes tab's combat sites guide (the header's Sites button).

    PYFA_SRC=/path/to/Pyfa python3 -I tools/gen_wh_sites.py             # diff: is data/wh-sites.json what the two sources make today?
    PYFA_SRC=/path/to/Pyfa python3 -I tools/gen_wh_sites.py --write     # write it
    PYFA_SRC=/path/to/Pyfa python3 -I tools/gen_wh_sites.py --check     # the diff plus the table's and the file's rules (run_checks)
    python3 -I tools/gen_wh_sites.py --self-test                        # bad tables are refused (no pyfa needed)

Two sources, never the JSON edited by hand:
- tools/wh_sites.txt, kept by hand: each C1-C6 combat, data and relic site's waves, triggers and escalations as players report them,
  adapted from the EVE University wiki's per-site pages (CC BY-SA 4.0; the credit heads that file and is in NOTICE.md). CCP doesn't
  publish spawns. Its format is in its own header; this tool refuses an unknown ship, a bad count, a site with no wave, a duplicate site,
  a class outside 1-6, a kind other than a/d/r, two triggers in one wave (unless the line is "W2:"), an action trigger after a wave
  that isn't there, and escalations other than exactly two.
- CCP's Sleeper and sentry stats, from the SDE as pyfa ships it (tools/pyfa_sde.py; the verified commit in tools/pyfa_core_manifest.json).
  A Sleeper name can have two types: an older one (30188-30217, sentry towers 30460-30462) and, for many, a newer twin (97487-97507,
  CCP's newer NPC behaviour effects) with the same numbers, except that the newer Emergent Preserver (97488) has no warp scramble strength
  (the older 30214 has 1). Which one spawns in sites today isn't known (the 106 hand test); the lower type ID is used, so if the newer ones
  turn out to be live, switch here (only the Emergent Preserver's Disrupt tag changes).

Per ship (all from CCP's stats): DPS = turret (damageMultiplier x the four damages / rate of fire) + missile (missileDamageMultiplier x the
missile type's damages / missileLaunchDuration); EHP = each layer over its average resonance (omni); self repair, remote repair
(amount x chance / duration), neut GJ/s, web %, scram (2 scram, 1 disrupt). The page sums waves from these (whCsWave).
Re-run when pyfa's data changes: tools/pyfa_update_check.py --run has it.
"""
import sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TABLE = os.path.join(HERE, 'wh_sites.txt')
OUT = os.path.join(ROOT, 'data', 'wh-sites.json')
MAX_BYTES = 40000
SRC_NOTE = ('Waves and triggers: adapted from the EVE University wiki (wiki.eveuniversity.org), CC BY-SA 4.0 '
            '(https://creativecommons.org/licenses/by-sa/4.0/), per-site pages read 2026-12-12 (tools/wh_sites.txt). '
            'Ship stats: CCP\'s SDE as pyfa ships it.')
DMG = ('emDamage', 'thermalDamage', 'kineticDamage', 'explosiveDamage')
LINE_RX = re.compile(r'\s*(\d+)(?:-(\d+))?\s+([^*;|]+?)(\*?)\s*$')


def parse(text, known):
    """The hand-kept table -> (sites, ship names in first-use order, problems). `known` says whether a ship name is a CCP type."""
    sites, names, probs, seen = [], [], [], set()
    def where(n): return f'line {n}'
    def wave(s, n, two=False):
        out, trig = [], 0
        for p in s.split(';'):
            m = LINE_RX.match(p)
            if not m: probs.append(f'{where(n)}: {p.strip()!r} is not "count name" or "lo-hi name"'); continue
            lo, hi, nm = int(m.group(1)), int(m.group(2) or m.group(1)), m.group(3).strip()
            if lo > hi or hi < 1 or hi > 30: probs.append(f'{where(n)}: bad count {m.group(1)}{"-" + m.group(2) if m.group(2) else ""} for {nm}')
            if not known(nm): probs.append(f'{where(n)}: no CCP type named {nm!r}')
            if nm not in names: names.append(nm)
            trig += bool(m.group(4))
            out.append([lo, hi, nm, 1 if m.group(4) else 0])
        if trig > 1 and not two: probs.append(f'{where(n)}: {trig} triggers in one wave (write "W2:" if the site really has two)')
        return out
    for n, l in enumerate(text.splitlines(), 1):
        if not l.strip() or l.startswith('#'): continue
        if l.startswith('SITE|'):
            f = l.split('|')
            if len(f) != 6: probs.append(f'{where(n)}: a SITE line has 6 fields'); continue
            _, c, k, nm, isk, ed = f
            if c not in '123456' or len(c) != 1: probs.append(f'{where(n)}: class {c!r} is not 1-6')
            if k not in ('a', 'd', 'r'): probs.append(f'{where(n)}: kind {k!r} is not a, d or r')
            if nm in seen: probs.append(f'{where(n)}: {nm!r} twice')
            if not re.fullmatch(r'\d+', isk): probs.append(f'{where(n)}: blue loot {isk!r} is not a number')
            if not re.fullmatch(r'\d{4}-\d\d-\d\d', ed): probs.append(f'{where(n)}: page date {ed!r} is not YYYY-MM-DD')
            seen.add(nm)
            sites.append({'c': int(c) if c.isdigit() else 0, 'k': k, 'n': nm, 'isk': int(isk) if isk.isdigit() else 0, 'ed': ed,
                          'w': [], 'esc': [], 'act': [], 'note': '', '_n': n})
            continue
        if not sites: probs.append(f'{where(n)}: {l[:20]!r} before any SITE line'); continue
        s = sites[-1]
        if l.startswith('W:'): s['w'].append(wave(l[2:], n))
        elif l.startswith('W2:'): s['w'].append(wave(l[3:], n, True))
        elif l.startswith('E:'):
            e = [wave(x, n) for x in l[2:].split('|')]
            if len(e) != 2: probs.append(f'{where(n)}: escalations are the 1st | 2nd, {len(e)} given')
            s['esc'] = e
        elif l.startswith('T:'):
            m = re.fullmatch(r'T:\s*(\d+)\s+(.+)', l)
            if not m: probs.append(f'{where(n)}: an action trigger is "T: <wave> <text>"'); continue
            s['act'].append([int(m.group(1)), m.group(2).strip()])
        elif l.startswith('R:'): s['rand'] = 1
        elif l.startswith('N:'): s['note'] = l[2:].strip()
        else: probs.append(f'{where(n)}: {l[:20]!r} is not SITE, W, W2, E, T, R or N')
    for s in sites:
        if not s['w']: probs.append(f'line {s["_n"]}: {s["n"]!r} has no wave')
        for w, _ in s['act']:
            if not 1 <= w < len(s['w']): probs.append(f'line {s["_n"]}: {s["n"]!r} has an action trigger after wave {w}, which has no wave after it')
        del s['_n']
    return sites, names, probs


def ship_stats(name):
    import pyfa_sde as S
    ts = sorted((k for k in S.types if S.name(k) == name), key=int)
    t = ts[0]   # the lower type ID (the docstring: the older twin)
    a = {S.aname(x['attributeID']): x['value'] for x in S.td.get(str(t), {}).get('dogmaAttributes', [])}
    e = {S.ename(x['effectID']) for x in S.td.get(str(t), {}).get('dogmaEffects', [])}
    g = S.gname(t)
    c = 's' if 'Sentry' in g else 'f' if 'Emergent' in g else 'c' if 'Awakened' in g else 'b'
    tur = mis = 0.0; dt = [0.0] * 4
    if 'targetAttack' in e and a.get('speed'):
        per = a.get('damageMultiplier', 1) / (a['speed'] / 1000)
        tur = per * sum(a.get(k, 0) for k in DMG); dt = [dt[i] + per * a.get(k, 0) for i, k in enumerate(DMG)]
    if 'missileLaunchingForEntity' in e and a.get('entityMissileTypeID'):
        mt = int(a['entityMissileTypeID'])
        m = {S.aname(x['attributeID']): x['value'] for x in S.td.get(str(mt), {}).get('dogmaAttributes', [])}
        per = a.get('missileDamageMultiplier', 1) / (a['missileLaunchDuration'] / 1000)
        mis = per * sum(m.get(k, 0) for k in DMG); dt = [dt[i] + per * m.get(k, 0) for i, k in enumerate(DMG)]
    res = lambda p: sum(a.get(p + r + 'DamageResonance', 1) for r in ('Em', 'Thermal', 'Kinetic', 'Explosive')) / 4
    ehp = a.get('shieldCapacity', 0) / res('shield') + a.get('armorHP', 0) / res('armor') + a.get('hp', 0) / res('')
    selfrep = a.get('entityArmorRepairAmount', 0) / (a.get('entityArmorRepairDuration', 1) / 1000) if any('ArmorRepairing' in x for x in e) else 0
    rr = (a.get('npcRemoteArmorRepairAmount', 0) * a.get('npcRemoteArmorRepairChance', 0) / (a.get('npcRemoteArmorRepairDuration', 1) / 1000)
          if 'NPCRemoteArmorRepair' in e else 0)
    neut = a.get('energyNeutralizerAmount', 0) / (a.get('energyNeutralizerDuration', 1) / 1000) if any('Neutralizer' in x for x in e) else 0
    web = -a.get('speedFactor', 0) if 'modifyTargetSpeed2' in e else 0
    scr = 2 if 'warpScrambleTargetMWDBlockActivationForEntity' in e else 1 if 'warpScrambleForEntity' in e else 0
    r = lambda v: int(round(v))
    return {'n': name, 'c': c, 'id': int(t), 'dps': r(tur + mis), 'dt': [r(x) for x in dt], 'ehp': r(ehp), 'arm': round(res('armor'), 3),
            'rep': r(selfrep), 'rr': r(rr), 'neut': r(neut), 'web': r(web), 'scr': scr, 'sig': r(a.get('signatureRadius', 0)),
            'v': r(a.get('maxVelocity', 0)), 'orb': r(a.get('entityFlyRange', 0) / 1000), 'rng': r(a.get('maxRange', 0) / 1000)}


def build(text):
    """The JSON text the table and the SDE make today, and the table's problems."""
    sys.path.insert(0, HERE)
    import pyfa_sde as S
    names_all = {S.name(k) for k in S.types}
    sites, names, probs = parse(text, lambda n: n in names_all)
    if probs: return None, probs
    ix = {n: i for i, n in enumerate(names)}
    ships = [ship_stats(n) for n in names]
    def conv(w): return [[lo, hi, ix[nm], tr] for lo, hi, nm, tr in w]
    out = []
    for s in sites:
        o = {'c': s['c'], 'k': s['k'], 'n': s['n'], 'isk': s['isk'], 'ed': s['ed'], 'w': [conv(w) for w in s['w']],
             'esc': [conv(w) for w in s['esc']], 'act': s['act'], 'note': s['note']}
        if s.get('rand'): o['rand'] = 1
        out.append(o)
    js = json.dumps({'v': 1, 'src': SRC_NOTE, 'ships': ships, 'sites': out}, separators=(',', ':'), ensure_ascii=False) + '\n'
    return js, []


def file_rules(js):
    """Rules on the written file itself (what the page relies on)."""
    p = []
    d = json.loads(js)
    if len(js.encode('utf-8')) > MAX_BYTES: p.append(f'data/wh-sites.json is {len(js.encode("utf-8"))} bytes, over {MAX_BYTES}')
    if d.get('v') != 1: p.append('v is not 1')
    for c in range(1, 7):
        for k in 'adr':
            if not any(s['c'] == c and s['k'] == k for s in d['sites']): p.append(f'no {k} site in C{c}')
    for s in d['sites']:
        for w in s['w'] + s['esc']:
            for lo, hi, i, tr in w:
                if not 0 <= i < len(d['ships']): p.append(f'{s["n"]}: ship index {i} out of range')
    return p


def self_test():
    known = lambda n: n in {'Emergent Escort', 'Awakened Escort', 'Vigilant Sentry Tower', 'Sleepless Guardian'}
    good = 'SITE|1|a|A site|100|2023-01-15\nW: 2 Vigilant Sentry Tower; 1 Emergent Escort; 1 Awakened Escort*\nW: 0-1 Awakened Escort\n'
    s, n, p = parse(good, known)
    assert not p and len(s) == 1 and s[0]['w'][1] == [[0, 1, 'Awakened Escort', 0]] and n == ['Vigilant Sentry Tower', 'Emergent Escort', 'Awakened Escort'], (p, s)
    bad = {
        'an unknown ship': good + 'SITE|2|a|B|1|2023-01-15\nW: 1 Made Up Sleeper\n',
        'a bad count': good.replace('0-1 Awakened', '3-1 Awakened'),
        'a zero count': good.replace('0-1 Awakened', '0 Awakened'),
        'a site with no wave': good + 'SITE|2|d|B|1|2023-01-15\nN: nothing\n',
        'a duplicate site': good + good,
        'a class outside 1-6': good.replace('SITE|1|', 'SITE|7|'),
        'a kind other than a/d/r': good.replace('|a|', '|x|'),
        'two triggers in a wave': good.replace('1 Emergent Escort;', '1 Emergent Escort*;'),
        'an action trigger after the last wave': good + 'T: 2 hacking starts wave 3\n',
        'one escalation': good + 'E: 6 Sleepless Guardian\n',
        'an unknown line': good + 'X: what\n',
    }
    for why, t in bad.items():
        assert parse(t, known)[2], f'not refused: {why}'
    assert not parse(good.replace('W: 2 Vigilant', 'W2: 2 Vigilant').replace('1 Emergent Escort;', '1 Emergent Escort*;'), known)[2], 'W2: refused'
    print(f'gen_wh_sites self-test ({len(bad)} bad tables refused): ok')


if __name__ == '__main__':
    if '--self-test' in sys.argv: self_test(); sys.exit(0)
    js, probs = build(open(TABLE, encoding='utf-8').read())
    if probs:
        for x in probs: print('PROBLEM tools/wh_sites.txt:', x)
        print(f'WH SITES: {len(probs)} problems'); sys.exit(1)
    d = json.loads(js)
    have = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else None
    same = have == js
    if '--write' in sys.argv:
        if not same: open(OUT, 'w', encoding='utf-8', newline='\n').write(js)
        print(f'data/wh-sites.json {"unchanged" if same else "written"}: {len(d["ships"])} ships, {len(d["sites"])} sites, {len(js.encode())} bytes')
    elif '--check' in sys.argv:
        p = ([] if same else ['data/wh-sites.json is not what tools/wh_sites.txt and this SDE make (run with --write)']) + file_rules(js)
        for x in p: print('PROBLEM', x)
        print(f'WH SITES: {len(d["ships"])} ships, {len(d["sites"])} sites; {len(p)} problems')
    else:
        print('data/wh-sites.json is up to date with this SDE.' if same else 'vs data/wh-sites.json: CHANGED (run with --write)')
