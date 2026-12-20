"""Numbers: npcSite for fits x sites on the patched page (ESI from pyfa's SDE)."""
import sys, os, json
REPO = os.environ.get('REPO', '../threatvector')   # a clone of the repo (main bed82aa)
sys.path.insert(0, os.path.join(REPO, 'tools', 'page_checks')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esi_from_sde import route_all, run_async
from playwright.sync_api import sync_playwright
from fits import GILA, RATTLE, VEXOR
ONI = open(os.path.join(REPO, 'tools', 'independent_checks', 'fits', 'osprey_navy_issue_mine.eft')).read()
SITES = [(1, 'Perimeter Ambush Point'), (1, 'The Line'), (2, 'Perimeter Checkpoint'), (3, 'Fortification Frontier Stronghold'), (3, 'Solar Cell'), (4, 'Integrated Terminus'),
         (4, 'Frontier Barracks'), (3, 'Bountiful Frontier Reservoir'), (3, 'Vast Frontier Reservoir'), (5, 'Vital Core Reservoir'), (1, 'Barren Perimeter Reservoir')]
JS = """async ([t, sites]) => {
  whCs.data = WH_CS_MOCK; const {f} = await buildFitFromEft(t); const you = npcYou(f, true);
  const o = {fit: f.estimate && (t.split('\\\\n')[0]), dps: Math.round(you.dps), drones: Math.round(you.droneDps), mwd: you.mwd, cap: you.si && Math.round(you.si.capacity), layers: you.def.layers.map(l => [l.key, Math.round(l.hp), l.reps.length, Math.round(l.passive)]), sites: []};
  for(const [c, n] of sites){ const s = whCs.data.sites.find(x => x.n === n && x.c === c); const R = npcSite(you, s.w, whCsShip);
    o.sites.push([n, whFcVerdict(s, you, R), R.map(whFcWaveTxt)]); }
  return o; }"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(bypass_csp=True).new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    route_all(pg); pg.goto('file://' + os.path.abspath(sys.argv[1]))
    for t in (ONI, VEXOR, GILA, RATTLE):
        o = run_async(pg, JS, [t, SITES])
        print('\n==', o['fit'], 'DPS', o['dps'], 'drones', o['drones'], 'MWD', o['mwd'], 'cap', o['cap'], o['layers'])
        for n, v, w in o['sites']: print(f'  {n}: {v}\n     ' + ' | '.join(w))
    print('page errors:', errs)
    b.close()
