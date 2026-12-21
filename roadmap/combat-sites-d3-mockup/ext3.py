"""data/wh-sites.json + what applying signature and speed needs, from CCP's SDE (pyfa's copy). Argument: <repo> <out>"""
import sys, os, json
sys.path.insert(0, os.path.join(sys.argv[1], 'tools'))
import pyfa_sde as S
d = json.load(open(os.path.join(sys.argv[1], 'data', 'wh-sites.json')))
at = lambda t: {S.aname(x['attributeID']): x['value'] for x in S.td[str(t)]['dogmaAttributes']}
for s in d['ships']:
    a = at(s['id']); e = {S.ename(x['effectID']) for x in S.td[str(s['id'])]['dogmaEffects']}
    m = at(int(a['entityMissileTypeID'])) if 'missileLaunchingForEntity' in e else None
    s['A'] = {'r': S.types[str(s['id'])].get('radius', 0), 'cv': a.get('entityCruiseSpeed', 0), 'orb': a.get('entityFlyRange', 0),
      't': [a.get('maxRange', 0), a.get('falloff', 0), a.get('trackingSpeed', 0), a.get('optimalSigRadius', 1000)],
      'm': [m['maxVelocity'] * a.get('missileEntityVelocityMultiplier', 1) * m['explosionDelay'] / 1000 * a.get('missileEntityFlightTimeMultiplier', 1),
            m['aoeCloudSize'] * a.get('missileEntityAoeCloudSizeMultiplier', 1), m['aoeVelocity'] * a.get('missileEntityAoeVelocityMultiplier', 1), m['aoeDamageReductionFactor']] if m else None,
      'web': [a['speedFactor'], a.get('modifyTargetSpeedRange', 0), a.get('modifyTargetSpeedChance', 0)] if 'modifyTargetSpeed2' in e else None,
      'scr': a.get('warpScrambleRange', 0) if s['scr'] else 0, 'nr': a.get('energyNeutralizerRangeOptimal', 0)}
json.dump(d, open(sys.argv[2], 'w'))
for s in d['ships']: print(s['n'], s['A'])
