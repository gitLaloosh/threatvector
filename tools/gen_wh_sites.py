"""Generate data/wh-sites.json (build queue 106): the Wormholes tab's combat sites guide (the header's Sites button).

    PYFA_SRC=/path/to/Pyfa python3 -I tools/gen_wh_sites.py             # diff: is data/wh-sites.json what the two sources make today?
    PYFA_SRC=/path/to/Pyfa python3 -I tools/gen_wh_sites.py --write     # write it
    PYFA_SRC=/path/to/Pyfa python3 -I tools/gen_wh_sites.py --check     # the diff plus the table's and the file's rules (run_checks)
    python3 -I tools/gen_wh_sites.py --self-test                        # bad tables are refused (no pyfa needed)

Two sources, never the JSON edited by hand:
- tools/wh_sites.txt, kept by hand: each C1-C6 combat, data and relic site's waves and triggers as players report them (escalations: CCP's patch notes),
  adapted from the EVE University wiki's per-site pages (CC BY-SA 4.0; the credit heads that file and is in NOTICE.md). CCP doesn't
  publish spawns. Its format is in its own header; this tool refuses an unknown ship, a bad count, a site with no wave, a duplicate site,
  a class outside 1-6, a kind other than a/d/r/g, two triggers in one wave (unless the line is "W2:"), an action trigger after a wave
  that isn't there, and an escalation of more than one wave. Build queue 116 (delivery 2) added gas sites: kind g, a class range
  ("1-4", inside 1-6, only on kind g; one JSON entry per class, so the page's per-class list is unchanged) and a "G:" line (gas type and
  units, CCP type names, only on kind g, required there).
- CCP's Sleeper and sentry stats, from the SDE as pyfa ships it (tools/pyfa_sde.py; the verified commit in tools/pyfa_core_manifest.json).
  A Sleeper name can have two types: an older one (30188-30217, sentry towers 30460-30462) and, for many, a newer twin (97487-97507,
  CCP's newer NPC behaviour effects) with the same numbers, except that the newer Emergent Preserver (97488) has no warp scramble strength
  (the older 30214 has 1). Which one spawns in sites today isn't known (the 106 hand test); the lower type ID is used, so if the newer ones
  turn out to be live, switch here (only the Emergent Preserver's Disrupt tag changes).

Per ship (all from CCP's stats): DPS = turret (damageMultiplier x the four damages / rate of fire) + missile (missileDamageMultiplier x the
missile type's damages / missileLaunchDuration); EHP = each layer over its average resonance (omni); self repair, remote repair
(amount x chance / duration), neut GJ/s, web %, scram (2 scram, 1 disrupt). The page sums waves from these (whCsWave).
Build queue 116 (the fit check, any NPC against your fit): L, each layer's HP and its four resonances (shield, armour, hull; an attribute
the type doesn't carry is the SDE's default, 1.0), and for a ship with a neut na / nc, its GJ a cycle and cycle ms (the chance a cycle lands
isn't used: the owner, "Every cycle").
Build queue 121 (what lands on you): a, how it flies and what its weapons need to hit: [its radius, orbit speed, orbit distance m, [guns' optimal,
falloff, tracking, optimal signature], [missile range, explosion radius, explosion velocity, reduction factor] or null, web range m or null]. The
orbit speed is entityCruiseSpeed ("The speed that entities fly at when not chasing a target"), never maxVelocity, the chase speed (v); the missile's
numbers have the Sleeper's own multipliers in (missileEntity...Multiplier). Sentry towers don't move and have no orbit (0). The web's strength is web.
A new field in the same version: the older page doesn't read it, and the page treats a ship without it as raw damage.
Build queue 122: a site's `whole`, the waves (from 0) whose trigger type all stays last, from the table's "K:" lines; elsewhere only the last one does.
Build queue 133 (the optional Drifter; roadmap/sites-drifter-plan.md): a site's `dr`, two ships from its "D:" line (without a capital, and with the site
escalated), only on a C5/C6 combat site; a ship's `rech`, the seconds its shield takes to recharge, only where it has a shield. The Drifters fire all four
damage types from their guns and carry their neut in another attribute (behaviorEnergyNeutralizerDuration); an Upgraded Avenger repairs by the second
(entityArmorRepairAmountPerSecond). Still version 1: the older page reads neither new field and draws the one escalation.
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
            'Gas sites: per-site pages read 2026-12-20. Capital escalations and the Drifter: CCP\'s patch notes. Ship stats: CCP\'s SDE as pyfa ships it.')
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
            cr = re.fullmatch(r'([1-6])(?:-([1-6]))?', c)
            if not cr: probs.append(f'{where(n)}: class {c!r} is not 1-6 (or, for a gas site, a range such as 1-4)')
            elif cr.group(2) and (k != 'g' or int(cr.group(2)) <= int(cr.group(1))): probs.append(f'{where(n)}: class range {c!r} (only a gas site has one, low to high)')
            if k not in ('a', 'd', 'r', 'g'): probs.append(f'{where(n)}: kind {k!r} is not a, d, r or g')
            if nm in seen: probs.append(f'{where(n)}: {nm!r} twice')
            if not re.fullmatch(r'\d+', isk): probs.append(f'{where(n)}: blue loot {isk!r} is not a number')
            if not re.fullmatch(r'\d{4}-\d\d-\d\d', ed): probs.append(f'{where(n)}: page date {ed!r} is not YYYY-MM-DD')
            seen.add(nm)
            cs = (list(range(int(cr.group(1)), int(cr.group(2) or cr.group(1)) + 1)) or [int(cr.group(1))]) if cr else [0]   # a reversed range is refused above
            sites.append({'c': cs[0], 'cs': cs, 'k': k, 'n': nm, 'isk': int(isk) if isk.isdigit() else 0, 'ed': ed,
                          'w': [], 'esc': [], 'dr': [], 'act': [], 'note': '', '_n': n})
            continue
        if not sites: probs.append(f'{where(n)}: {l[:20]!r} before any SITE line'); continue
        s = sites[-1]
        if l.startswith('W:'): s['w'].append(wave(l[2:], n))
        elif l.startswith('W2:'): s['w'].append(wave(l[3:], n, True))
        elif l.startswith('E:'):
            e = [wave(x, n) for x in l[2:].split('|')]
            if len(e) != 1: probs.append(f'{where(n)}: a capital escalation is one wave, {len(e)} given')   # 133: CCP's 2016 change; what brings it again is the page's words
            s['esc'] = e
        elif l.startswith('D:'):   # 133: the optional Drifter, without a capital | with the site escalated
            d = [wave(x, n) for x in l[2:].split('|')]
            if len(d) != 2 or any(len(w) != 1 or w[0][:2] != [1, 1] or w[0][3] for w in d): probs.append(f'{where(n)}: the Drifter is "1 name | 1 name": without a capital, and with the site escalated')
            if s['k'] != 'a' or s['c'] < 5: probs.append(f'{where(n)}: a D: line is only for a C5 or C6 combat site')
            s['dr'] = [w[0][2] for w in d if w]
        elif l.startswith('T:'):
            m = re.fullmatch(r'T:\s*(\d+)\s+(.+)', l)
            if not m: probs.append(f'{where(n)}: an action trigger is "T: <wave> <text>"'); continue
            s['act'].append([int(m.group(1)), m.group(2).strip()])
        elif l.startswith('G:'):
            if s['k'] != 'g': probs.append(f'{where(n)}: a G: line is only for a gas site (kind g)')
            g = []
            for x in l[2:].split(';'):
                m = re.fullmatch(r'\s*(\S+)\s+(\d+)\s*', x)
                if not m: probs.append(f'{where(n)}: {x.strip()!r} is not "gas units"'); continue
                if not known(m.group(1)): probs.append(f'{where(n)}: no CCP type named {m.group(1)!r}')
                g.append([m.group(1), int(m.group(2))])
            s['gas'] = g
        elif l.startswith('U:'):   # 116 (D8): waves players report after the listed ones whose ships aren't reported
            m = re.fullmatch(r'U:\s*([1-9])\s*', l)
            if not m: probs.append(f'{where(n)}: an unreported-waves line is "U: <count>"'); continue
            s['unk'] = int(m.group(1))
        elif l.startswith('K:'):   # 122 (D16): a wave whose whole trigger type stays last (players report the next one early with one of them left)
            m = re.fullmatch(r'K:\s*(\d+)\s*', l)
            if not m: probs.append(f'{where(n)}: a keep-the-triggers line is "K: <wave>"'); continue
            s.setdefault('whole', []).append(int(m.group(1)))
        elif l.startswith('R:'): s['rand'] = 1
        elif l.startswith('N:'): s['note'] = l[2:].strip()
        else: probs.append(f'{where(n)}: {l[:20]!r} is not SITE, W, W2, E, D, G, T, U, K, R or N')
    for s in sites:
        if not s['w']: probs.append(f'line {s["_n"]}: {s["n"]!r} has no wave')
        if s['k'] == 'g' and not s.get('gas'): probs.append(f'line {s["_n"]}: gas site {s["n"]!r} has no G: line')
        for w, _ in s['act']:
            if not 1 <= w < len(s['w']): probs.append(f'line {s["_n"]}: {s["n"]!r} has an action trigger after wave {w}, which has no wave after it')
        for w in s.get('whole', []):
            if not 1 <= w <= len(s['w']) or not any(l[3] and l[1] > 1 for l in s['w'][w - 1]): probs.append(f'line {s["_n"]}: {s["n"]!r} keeps wave {w}\'s triggers for last, but it has no two of them')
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
    tur = mis = 0.0; dt = [0.0] * 4; m = None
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
    selfrep = a.get('entityArmorRepairAmount', 0) / (a.get('entityArmorRepairDuration', 1) / 1000) + a.get('entityArmorRepairAmountPerSecond', 0) if any('ArmorRepairing' in x for x in e) else 0
    rr = (a.get('npcRemoteArmorRepairAmount', 0) * a.get('npcRemoteArmorRepairChance', 0) / (a.get('npcRemoteArmorRepairDuration', 1) / 1000)
          if 'NPCRemoteArmorRepair' in e else 0)
    nc = a.get('energyNeutralizerDuration') or a.get('behaviorEnergyNeutralizerDuration')   # 133: the Drifters' own
    neut = a.get('energyNeutralizerAmount', 0) / ((nc or 1) / 1000) if any('Neutralizer' in x for x in e) else 0
    web = -a.get('speedFactor', 0) if 'modifyTargetSpeed2' in e else 0
    scr = 2 if 'warpScrambleTargetMWDBlockActivationForEntity' in e else 1 if 'warpScrambleForEntity' in e else 0
    r = lambda v: int(round(v))
    out = {'n': name, 'c': c, 'id': int(t), 'dps': r(tur + mis), 'dt': [r(x) for x in dt], 'ehp': r(ehp), 'arm': round(res('armor'), 3),
           'rep': r(selfrep), 'rr': r(rr), 'neut': r(neut), 'web': r(web), 'scr': scr, 'sig': r(a.get('signatureRadius', 0)),
           'v': r(a.get('maxVelocity', 0)), 'orb': r(a.get('entityFlyRange', 0) / 1000), 'rng': r(a.get('maxRange', 0) / 1000)}
    # 116: each layer and its resonances (hull: emDamageResonance etc., lower case; absent on Sleepers, the SDE default 1.0)
    rs = lambda p: [round(a.get(p + r + 'DamageResonance', 1), 3) for r in (('Em', 'Thermal', 'Kinetic', 'Explosive') if p else ('em', 'thermal', 'kinetic', 'explosive'))]
    out['L'] = [[r(a.get('shieldCapacity', 0)), rs('shield')], [r(a.get('armorHP', 0)), rs('armor')], [r(a.get('hp', 0)), rs('')]]
    f3 = lambda v: round(v, 3) if v != int(v) else int(v)   # 121: a missing attribute reads 0, and ship_rules refuses the 0s a Sleeper can't have
    mul = lambda k: a.get('missileEntity' + k + 'Multiplier', 0)
    out['a'] = [f3(S.types[str(t)].get('radius', 0)), f3(a.get('entityCruiseSpeed', 0)), f3(a.get('entityFlyRange', 0)),
                [f3(a.get(k, 0)) for k in ('maxRange', 'falloff', 'trackingSpeed', 'optimalSigRadius')],
                [f3(m.get('maxVelocity', 0) * mul('Velocity') * m.get('explosionDelay', 0) / 1000 * mul('FlightTime')), f3(m.get('aoeCloudSize', 0) * mul('AoeCloudSize')),
                 f3(m.get('aoeVelocity', 0) * mul('AoeVelocity')), f3(m.get('aoeDamageReductionFactor', 0))] if m else None,
                f3(a.get('modifyTargetSpeedRange', 0)) if web else None]
    if neut: out['na'], out['nc'] = a['energyNeutralizerAmount'], int(nc or 0)   # 0: file_rules refuses it
    if out['L'][0][0]: out['rech'] = f3(a.get('shieldRechargeRate', 0) / 1000)   # 133
    return out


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
        for c in s['cs']:   # 116: a gas site is listed in every class of its range
            o = {'c': c, 'k': s['k'], 'n': s['n'], 'isk': s['isk'], 'ed': s['ed'], 'w': [conv(w) for w in s['w']],
                 'esc': [conv(w) for w in s['esc']], 'act': s['act'], 'note': s['note']}
            if s.get('rand'): o['rand'] = 1
            if s.get('gas'): o['gas'] = s['gas']
            if s.get('unk'): o['unk'] = s['unk']
            if s['dr']: o['dr'] = [ix[nm] for nm in s['dr']]
            if s.get('whole'): o['whole'] = [w - 1 for w in s['whole']]   # the page counts waves from 0
            out.append(o)
    js = json.dumps({'v': 1, 'src': SRC_NOTE, 'ships': ships, 'sites': out}, separators=(',', ':'), ensure_ascii=False) + '\n'
    return js, []


def ship_rules(x):
    """121: a ship's `a`, which the fit check reads: whole, and no 0 where CCP's data has a number (a missing attribute, LESSON #208)."""
    a = x.get('a')
    if not (isinstance(a, list) and len(a) == 6 and isinstance(a[3], list) and len(a[3]) == 4): return [f'{x["n"]}: a is not [radius, orbit speed, orbit, guns, missile, web range]']
    p, tower = [], x['c'] == 's'
    if not a[0] > 0: p.append(f'{x["n"]}: no radius')
    if (a[1] > 0) == tower or (a[2] > 0) == tower: p.append(f'{x["n"]}: orbit speed {a[1]} and distance {a[2]} ({"a sentry tower has neither" if tower else "both are needed"})')
    if x['dt'][0] + x['dt'][1] > 0 and not all(v > 0 for v in a[3]): p.append(f'{x["n"]}: guns with a 0 in {a[3]}')
    if (x['dt'][2] + x['dt'][3] > 0 and not a[4] and not (x.get('rech') and x['dt'][0] == x['dt'][1] == x['dt'][2] == x['dt'][3])) or (a[4] and not x['dt'][2] + x['dt'][3] > 0) or (a[4] and not (len(a[4]) == 4 and all(v > 0 for v in a[4]))): p.append(f'{x["n"]}: missile {a[4]} for {x["dt"]}')   # 133: no missile, a shield and four equal types: a Drifter's guns fire them all (a Sleeper has no shield)
    if (x['web'] > 0) != bool(a[5]): p.append(f'{x["n"]}: web {x["web"]}% with a range of {a[5]}')
    return p


def file_rules(js):
    """Rules on the written file itself (what the page relies on)."""
    p = []
    d = json.loads(js)
    if len(js.encode('utf-8')) > MAX_BYTES: p.append(f'data/wh-sites.json is {len(js.encode("utf-8"))} bytes, over {MAX_BYTES}')
    if d.get('v') != 1: p.append('v is not 1')
    for c in range(1, 7):
        for k in 'adr':
            if not any(s['c'] == c and s['k'] == k for s in d['sites']): p.append(f'no {k} site in C{c}')
    seen = set()
    for s in d['sites']:
        if (s['n'], s['c']) in seen: p.append(f'{s["n"]} twice in C{s["c"]}')
        seen.add((s['n'], s['c']))
        if (s['k'] == 'g') != ('gas' in s): p.append(f'{s["n"]}: a gas line on a site that isn\'t a gas site, or none on one that is')
        if 'dr' in s and not (s['k'] == 'a' and s['c'] >= 5 and len(s['dr']) == 2 and all(0 <= i < len(d['ships']) for i in s['dr'])): p.append(f'{s["n"]}: a Drifter where none comes, or not two of them')
        for w in s['w'] + s['esc']:
            for lo, hi, i, tr in w:
                if not 0 <= i < len(d['ships']): p.append(f'{s["n"]}: ship index {i} out of range')
    for x in d['ships']:   # 116: the fit check reads these
        if not (isinstance(x.get('L'), list) and len(x['L']) == 3 and all(len(l) == 2 and len(l[1]) == 4 for l in x['L'])): p.append(f'{x["n"]}: L is not 3 layers of [HP, 4 resonances]')
        p += ship_rules(x)
        if x.get('neut') and not (x.get('na', 0) > 0 and x.get('nc', 0) > 0): p.append(f'{x["n"]}: a neut without na / nc')
        if (x['L'][0][0] > 0) != (x.get('rech', 0) > 0): p.append(f'{x["n"]}: a shield without its recharge time, or one without a shield')   # 133
    return p


def self_test():
    known = lambda n: n in {'Emergent Escort', 'Awakened Escort', 'Vigilant Sentry Tower', 'Sleepless Guardian', 'Gas', 'Recon', 'Response'}
    good = 'SITE|1|a|A site|100|2023-01-15\nW: 2 Vigilant Sentry Tower; 1 Emergent Escort; 1 Awakened Escort*\nW: 0-1 Awakened Escort\n'
    s, n, p = parse(good, known)
    assert not p and len(s) == 1 and s[0]['w'][1] == [[0, 1, 'Awakened Escort', 0]] and n == ['Vigilant Sentry Tower', 'Emergent Escort', 'Awakened Escort'], (p, s)
    c5 = 'SITE|5|a|C5 site|100|2023-01-15\nW: 1 Emergent Escort\nE: 3 Sleepless Guardian\nD: 1 Recon | 1 Response\n'   # 133
    cs, _, cp = parse(c5, known); assert not cp and cs[0]['dr'] == ['Recon', 'Response'] and len(cs[0]['esc']) == 1, (cp, cs)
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
        'two escalations': good + 'E: 6 Sleepless Guardian | 8 Sleepless Guardian\n',
        'an unknown line': good + 'X: what\n',
        # 116: gas sites
        'a class range on a combat site': good.replace('SITE|1|a|', 'SITE|1-4|a|'),
        'a class range outside 1-6': good + 'SITE|4-7|g|G|1|2026-03-18\nW: 1 Emergent Escort\nG: Gas 10\n',
        'a reversed class range': good + 'SITE|4-1|g|G|1|2026-03-18\nW: 1 Emergent Escort\nG: Gas 10\n',
        'a G: line on a combat site': good + 'G: Gas 10\n',
        'a gas site with no G: line': good + 'SITE|1-4|g|G|1|2026-03-18\nW: 1 Emergent Escort\n',
        'an unknown gas': good + 'SITE|1-4|g|G|1|2026-03-18\nW: 1 Emergent Escort\nG: Made Up Gas 10\n',
        'a gas line without units': good + 'SITE|1-4|g|G|1|2026-03-18\nW: 1 Emergent Escort\nG: Gas\n',
        'a bad unreported-waves line': good + 'U: none\n',
        'a bad keep-the-triggers line': good + 'K: all\n',   # 122
        'keeping the triggers of a wave that has one': good + 'K: 1\n',
        'keeping the triggers of a wave that isn\'t there': good + 'K: 3\n',
        'a Drifter on a C4 site': c5.replace('SITE|5|', 'SITE|4|'),   # 133
        'a Drifter on a data site': c5.replace('|a|C5', '|d|C5'),
        'a Drifter on a gas site': c5.replace('SITE|5|a|', 'SITE|5-6|g|') + 'G: Gas 10\n',
        'one Drifter only': c5.replace(' | 1 Response', ''),
        'two Drifters at once': c5.replace('1 Recon', '2 Recon'),
        'an unknown Drifter': c5.replace('1 Recon', '1 Made Up Drifter'),
    }
    for why, t in bad.items():
        assert parse(t, known)[2], f'not refused: {why}'
    assert not parse(good.replace('W: 2 Vigilant', 'W2: 2 Vigilant').replace('1 Emergent Escort;', '1 Emergent Escort*;'), known)[2], 'W2: refused'
    gs, _, gp = parse(good + 'SITE|3-6|g|G|1|2026-03-18\nW: 1 Emergent Escort\nG: Gas 10; Gas 20\n', known)
    assert not gp and gs[1]['cs'] == [3, 4, 5, 6] and gs[1]['gas'] == [['Gas', 10], ['Gas', 20]], (gp, gs)
    ship = {'n': 'S', 'c': 'b', 'dt': [1, 1, 1, 1], 'web': 60, 'a': [350, 125, 19000, [50000, 25000, 0.04, 400], [148050, 249.15, 103.5, 0.882], 30000]}   # 121
    assert not ship_rules(ship) and not ship_rules(dict(ship, c='s', dt=[1, 1, 0, 0], web=0, a=[45, 0, 0, [250000, 10000, 0.025, 250], None, None])), ship_rules(ship)
    A = ship['a']
    assert not ship_rules(dict(ship, dt=[267] * 4, rech=6500, a=A[:4] + [None, 30000])), 'a Drifter: four equal types from its guns, no missile'   # 133
    for why, a in {'no field': None, 'no orbit speed': [350, 0] + A[2:], 'no orbit': A[:2] + [0] + A[3:], 'no tracking': A[:3] + [[50000, 25000, 0, 400]] + A[4:],
                   'a missile without its multiplier': A[:4] + [[148050, 0, 103.5, 0.882], 30000], 'a web without a range': A[:5] + [None]}.items():
        assert ship_rules(dict(ship, a=a)), f'not refused: {why}'
    assert ship_rules(dict(ship, dt=[1, 1, 2, 2], a=A[:4] + [None, 30000])), 'not refused: no missile'
    assert ship_rules(dict(ship, a=A[:4] + [None, 30000])), 'not refused: four equal types, no missile, no shield'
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
