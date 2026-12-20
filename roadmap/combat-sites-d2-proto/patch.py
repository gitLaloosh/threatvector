"""Puts delivery 2's prototype into a copy of the real page (main bed82aa), with the extended site file inline (mockup only).
    python3 -I patch.py <repo>/index.html wh-sites2.json fc.js fc.css out.html"""
import sys, json
page, data, js, css, out = sys.argv[1:6]
h = open(page, encoding='utf-8').read()
A_CSS = '  /* 083: the Types lookup'
A_JS = '// ==== combat sites guide end ====\n'
A_LOAD = "    const r = await fetch(WH_CS_URL); if(!r.ok) throw new Error(String(r.status));\n    const d = await r.json();"
for a in (A_CSS, A_JS, A_LOAD): assert h.count(a) == 1, a
h = h.replace(A_CSS, open(css, encoding='utf-8').read() + A_CSS)
import re
src = re.search(r'function capSimPyfa\(capacity, rechargeMs, drains, tMaxMs = CAP_SIM_PYFA_T_MAX_MS\)\{.*?\n\}\n', h, re.S).group(0)
for a, b in (('function capSimPyfa(capacity, rechargeMs, drains, tMaxMs = CAP_SIM_PYFA_T_MAX_MS){', 'function npcCapSim(capacity, rechargeMs, drains, tMaxMs, start){'),
             ('let capWrap = capacity, capLowest = capacity, capLowestPre = capacity, cap = capacity;', 'let capWrap = start, capLowest = start, capLowestPre = start, cap = start;'),
             ('return {\n    stable,', 'return {capEnd: cap, tEnd: tLast,\n    stable,')):
    assert src.count(a) == 1, a; src = src.replace(a, b)
h = h.replace(A_JS, A_JS + open(js, encoding='utf-8').read().replace('/*NPC_CAP_SIM*/', src))
h = h.replace(A_LOAD, "    const d = WH_CS_MOCK;   // mockup only: the build fetches data/wh-sites.json")
h = h.replace(A_JS, A_JS + 'const WH_CS_MOCK = ' + open(data, encoding='utf-8').read() + ';\n')
A_SEED = "const MY_SHIP_KEY = 'dscanMyShip';"
assert h.count(A_SEED) == 1
if len(sys.argv) > 6:   # mockup only: three example My Fits when this browser has none for the mockup's own address
    h = h.replace(A_SEED, "try{ if(!localStorage.getItem('dscanMyShips')) localStorage.setItem('dscanMyShips', " + json.dumps(open(sys.argv[6], encoding='utf-8').read()) + "); }catch(e){}\n" + A_SEED)
open(out, 'w', encoding='utf-8').write(h)
print(out, len(h))
