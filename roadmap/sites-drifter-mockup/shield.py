"""The Drifter's kill time in the mockup against an independent 0.02-second step simulation, and what lands against pyfa's formula. REPO, PYFA_SRC; shield.py <mockup>"""
import sys, os, math, json
sys.path.insert(0, os.path.join(os.environ['REPO'], 'tools', 'page_checks'))
from esi_from_sde import route_all
from playwright.sync_api import sync_playwright
def sim(L, T, d):
    S = L[0][0]; e = d * sum(L[0][1]) / 4; hp = S; t = 0; dt = .02
    while hp > 0:
        x = hp / S; hp = min(S, hp - e * dt + 10 * S / T * (math.sqrt(x) - x) * dt); t += dt
        if t > 3600: return None
    return t + sum(h / (d * sum(r) / 4) for h, r in L[1:])
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_context(bypass_csp=True).new_page(); route_all(pg); pg.goto('file://' + os.path.abspath(sys.argv[1])); pg.wait_for_timeout(600)
    for n in ('Drifter Recon Battleship', 'Drifter Response Battleship'):
        for d in (170, 200, 400, 800, 1600, 4000):
            g, L, T = pg.evaluate("([n, d]) => { const s = WH_CS_MOCK.ships.find(x => x.n === n), F = npcFight({out: {em: d/4, therm: d/4, kin: d/4, exp: d/4}}, [s], [], {z: 0}); return [F.stuck ? null : F.end, s.L, s.rech]; }", [n, d]); w = sim(L, T, d); w = None if w and w > 3600 else w
            print('ok  ' if (g is None and w is None) or (g and w and abs(g - w) < .01 * w) else 'FAIL', n, d, g, w)
    print(pg.evaluate("() => ({info: [CARD_INFO['whmap#sites'].join(' ').split(/\\s+/).length]})"))
