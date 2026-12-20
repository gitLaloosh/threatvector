"""Prototype (research 2026-12-20): data/wh-sites.json + delivery 2's fields.
Per ship: L = [[hp, [em, th, ki, ex] resonance]] for shield, armour, hull (any NPC; E6); na / nc = neut GJ per cycle and cycle ms.
Gas sites (kind 'g'), from the EVE University wiki's per-site pages read 2026-12-20; one entry per class in its group's range
(Wormhole_sites: Perimeter (C1-C4), Frontier (C3-C6), Core (C5, C6, and Shattered systems only)).
    PYFA_SRC=<pyfa> python3 -I ext.py <repo> out.json"""
import sys, os, json
REPO, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(REPO, 'tools'))
import pyfa_sde as S
d = json.load(open(os.path.join(REPO, 'data', 'wh-sites.json')))
GAS = [  # name, group classes, isk, page edited, waves [[count, ship]], gas [[type, units]], note
 ('Barren Perimeter Reservoir', range(1, 5), 2000000, '2026-03-18', [[[3, 'Emergent Patroller'], [2, 'Emergent Watchman']]], [['Fullerite-C60', 6000], ['Fullerite-C50', 12000]], ''),
 ('Token Perimeter Reservoir', range(1, 5), 1800000, '2026-03-18', [[[2, 'Emergent Escort'], [1, 'Awakened Watchman']]], [['Fullerite-C70', 6000], ['Fullerite-C60', 12000]], ''),
 ('Minor Perimeter Reservoir', range(1, 5), 2000000, '2026-05-21', [[[2, 'Awakened Patroller']]], [['Fullerite-C72', 6000], ['Fullerite-C70', 12000]], ''),
 ('Ordinary Perimeter Reservoir', range(1, 5), 2400000, '2026-06-10', [[[3, 'Emergent Patroller'], [3, 'Emergent Watchman']]], [['Fullerite-C84', 6000], ['Fullerite-C72', 12000]], ''),
 ('Sizable Perimeter Reservoir', range(1, 5), 2400000, '2026-03-18', [[[3, 'Emergent Patroller'], [3, 'Emergent Watchman']]], [['Fullerite-C50', 6000], ['Fullerite-C84', 12000]], ''),
 ('Bountiful Frontier Reservoir', range(3, 7), 20000000, '2026-03-18', [[[3, 'Emergent Defender'], [2, 'Awakened Defender']], [[3, 'Emergent Defender'], [2, 'Awakened Defender']]], [['Fullerite-C32', 4000], ['Fullerite-C28', 20000]], 'lots of webs: watch your speed'),
 ('Vast Frontier Reservoir', range(3, 7), 23200000, '2026-03-18', [[[4, 'Awakened Defender'], [4, 'Awakened Upholder']]], [['Fullerite-C28', 4000], ['Fullerite-C32', 20000]], 'a second wave is reported about 10 minutes after the first; its ships aren\'t listed'),
 ('Vital Core Reservoir', (5, 6), 74800000, '2026-03-18', [[[4, 'Emergent Keeper'], [4, 'Sleepless Keeper']]], [['Fullerite-C320', 2000], ['Fullerite-C540', 24000]], ''),
 ('Instrumental Core Reservoir', (5, 6), 63600000, '2026-03-18', [[[4, 'Sleepless Sentinel']]], [['Fullerite-C320', 24000], ['Fullerite-C540', 2000]], ''),
]
for s in d['ships']:
    a = {S.aname(x['attributeID']): x['value'] for x in S.td.get(str(s['id']), {}).get('dogmaAttributes', [])}
    s['L'] = [[int(a.get(hp, 0)), [round(a.get(p + r + 'DamageResonance', 1), 3) for r in ('Em', 'Thermal', 'Kinetic', 'Explosive')]]
              for p, hp in (('shield', 'shieldCapacity'), ('armor', 'armorHP'), ('', 'hp'))]
    if s['neut']: s['na'], s['nc'] = a['energyNeutralizerAmount'], int(a['energyNeutralizerDuration'])
ix = {s['n']: i for i, s in enumerate(d['ships'])}
for n, cls, isk, ed, waves, gas, note in GAS:
    for c in cls:
        d['sites'].append({'c': c, 'k': 'g', 'n': n, 'isk': isk, 'ed': ed, 'w': [[[k, k, ix[nm], 0] for k, nm in w] for w in waves],
                           'esc': [], 'act': [], 'note': note, 'gas': gas})
json.dump(d, open(OUT, 'w'), separators=(',', ':'))
print(OUT, os.path.getsize(OUT), 'bytes', len(d['sites']), 'sites')
