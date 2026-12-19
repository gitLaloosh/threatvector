"""System dossier mockup, round 2 (the settled layout): the real page (main dfd5f29) with patch.py's prototype, fed made-up kills in one wormhole
system by mock.js. python3 -I build.py <repo>/index.html out.html. Everyone and every group is invented ("Mk ...", "Mockup ...");
ship types and systems are EVE's public data, from the page's own tables."""
import base64, json, os, re, struct, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from patch import patch
from patch2 import patch2
src = open(sys.argv[1], encoding='utf-8').read()
W = json.loads(re.search(r'const INTEL_WH = (\{.*?\});\n', src).group(1))
raw = base64.b64decode(W['sys']); ids, cur = [], 31000000
for i in range(W['systems']): cur += struct.unpack_from('<H', raw, 2 * i)[0]; ids.append(cur)
names = W['names'].split('|')
def pick(cls, eff=None, skip=0):
    n = 0
    for i, sid in enumerate(ids):
        if W['cls'][i] == cls and (eff is None or W['eff'][i] == eff):
            if n == skip: return sid, names[i]
            n += 1
TARGET, TNAME = pick('3', 'p', 7); HOME, HNAME = pick('5', '-', 11); SIDE, SNAME = pick('2', '-', 23); EXIT, ENAME = 30002053, 'Hek'
ORGS = {99310001: ['alliance', 'Mockup Hole Society', 'MKHS', None], 98310001: ['corporation', 'Mockup Deepwater', 'MKDW', 99310001], 98310002: ['corporation', 'Mockup Lantern Works', 'MKLW', 99310001],
  98320001: ['corporation', 'Mockup Night Hunters', 'MKNH', None], 99330001: ['alliance', 'Mockup Raiders', 'MKRD', None], 98330001: ['corporation', 'Mockup Raider Corp', 'MKRC', 99330001],
  98330002: ['corporation', 'Mockup Iron Wing', 'MKIW', 99330001], 98340001: ['corporation', 'Mockup Explorers', 'MKEX', None], 98350001: ['corporation', 'Mockup Drifters', 'MKDR', None]}
WORDS = ['Ash', 'Bex', 'Cole', 'Dara', 'Eno', 'Fitz', 'Gale', 'Hale', 'Isk', 'Jory', 'Kael', 'Lio', 'Mace', 'Nyx', 'Oren', 'Pax', 'Quin', 'Rook', 'Sable', 'Tarn']
PILOTS = {}
def crew(base, corps, n, last):
    for i in range(n): PILOTS[base + i] = [f'Mk {WORDS[i % 20]} {last}{"" if i < 20 else " II"}', corps[i % len(corps)]]
    return [base + i for i in range(n)]
RES = crew(95310001, [98310001, 98310002], 14, 'Deep'); HUN = crew(95320001, [98320001], 8, 'Night'); RAI = crew(95330001, [98330001, 98330002], 22, 'Raid'); EXP = crew(95340001, [98340001, 98350001], 10, 'Roam')
T = {'Loki': (29990, 963), 'Proteus': (29988, 963), 'Legion': (29986, 963), 'Tengu': (29984, 963), 'Gila': (17715, 26), 'Stratios': (33470, 26), 'Astero': (33468, 25), 'Heron': (605, 25),
     'Procurer': (17480, 463), 'Retriever': (17478, 463), 'Orca': (28606, 941), 'Guardian': (11987, 832), 'Sabre': (22456, 541), 'Hecate': (35683, 1305), 'Muninn': (12015, 358), 'Scimitar': (11978, 832),
     'Capsule': (670, 29), 'Vexor Navy Issue': (17843, 26), 'Cynabal': (17720, 26), 'Astrahus': (35832, 1657), 'Ibis': (601, 237), 'Nereus': (650, 28), 'Vexor': (626, 26), 'Rifter': (587, 25), 'Drake': (24698, 419), 'Awakened Watchman': (30201, 984), 'Sleepless Watchman': (30189, 959)}
GROUPS = {963: 'Strategic Cruiser', 26: 'Cruiser', 25: 'Frigate', 463: 'Mining Barge', 941: 'Industrial Command Ship', 832: 'Logistics', 541: 'Interdictor', 1305: 'Tactical Destroyer', 358: 'Heavy Assault Cruiser',
          29: 'Capsule', 1657: 'Citadel', 237: 'Corvette', 28: 'Hauler', 419: 'Combat Battlecruiser', 984: 'Awakened Sleeper', 959: 'Sleepless Sleeper'}
ops = []   # [seconds ago, system, attackers [[pilot, hull]], victims [[pilot or 0, corp, hull]], minutes between, flags]
now = time.time(); t0 = now - now % 86400
def ago(day, hour, minute=0): return int(now - (t0 - day * 86400 + hour * 3600 + minute * 60))
for day in list(range(1, 88)) + list(range(96, 150, 3)):
    if day % 4 == 1:
        att = [[HUN[(day + j) % 8], ['Loki', 'Proteus', 'Loki', 'Sabre', 'Guardian', 'Legion'][j]] for j in range(3 + day % 4)]
        ops.append([ago(day, 2 + day % 3, 15), TARGET, att, [[RES[(day + j) % 14], 98310001 + j % 2, ['Gila', 'Procurer', 'Retriever', 'Gila'][(day + j) % 4]] for j in range(1 + day % 3)], 4, ''])
    if day % 3 == 0:
        att = [[RES[(day * 3 + j) % 14], ['Loki', 'Tengu', 'Hecate', 'Stratios', 'Loki', 'Vexor Navy Issue'][(day + j) % 6]] for j in range(2 + day % 5)]
        ops.append([ago(day, 18 + day % 4, 40), TARGET, att, [[EXP[(day + j) % 10], 98340001 if j % 2 == 0 else 98350001, ['Astero', 'Heron', 'Stratios', 'Cynabal'][(day + j) % 4]] for j in range(1 + day % 2)], 6, ''])
    if day % 7 == 3: ops.append([ago(day, 20, 5), TARGET, [[RES[(day + j) % 14], ['Loki', 'Legion', 'Hecate', 'Tengu'][j % 4]] for j in range(4)], [[HUN[day % 8], 98320001, 'Proteus']], 3, ''])
for day in (2, 9, 13, 20, 26, 27, 38, 51, 63, 70, 77, 84, 101, 119):   # ratting losses: residents to Sleepers, an explorer now and then
    who = [EXP[day % 10], 98340001, 'Stratios'] if day % 13 == 0 else [RES[day % 14], 98310001 + day % 2, ['Gila', 'Drake', 'Retriever'][day % 3]]
    ops.append([ago(day, 17 + day % 4, 25), TARGET, [[0, 'Awakened Watchman'], [0, 'Sleepless Watchman']], [who], 0, 'npc'])
ev = ago(40, 19)   # the eviction try: ships die first, then the Astrahus, then what was left floating in it
raid = [[p, ['Muninn', 'Muninn', 'Scimitar', 'Muninn', 'Sabre', 'Muninn'][i % 6]] for i, p in enumerate(RAI)]
ops.append([ev + 20 * 60, TARGET, raid, [[RES[j], 98310001 + j % 2, ['Loki', 'Tengu', 'Legion', 'Guardian'][j % 4]] for j in range(5)], 3, ''])
ops.append([ev + 30 * 60, TARGET, [[RES[j], ['Loki', 'Tengu', 'Legion', 'Hecate'][j % 4]] for j in range(10)], [[RAI[j], 98330001 + j % 2, 'Muninn'] for j in range(3)], 4, ''])
ops.append([ev, TARGET, raid, [[0, 98310001, 'Astrahus']], 1, ''])
left = ['Ibis', 'Heron', 'Nereus', 'Vexor', 'Rifter', 'Drake', 'Retriever', 'Ibis', 'Gila', 'Heron']
for j in range(64): ops.append([ev - 120 - j * 11, TARGET, [[RAI[j % 5], 'Muninn']], [[RES[(j // 5) % 14] if j % 4 else 0, 98310001 + (j // 5) % 2, left[j % 10]]], 0, 'empty'])
data = {'target': TARGET, 'tname': TNAME, 'home': HOME, 'hname': HNAME, 'side': SIDE, 'exit': EXIT, 'ename': ENAME, 'orgs': {str(k): v for k, v in ORGS.items()}, 'pilots': {str(k): v for k, v in PILOTS.items()},
        'types': {str(v[0]): [n, v[1]] for n, v in T.items()}, 'groups': {str(k): v for k, v in GROUPS.items()}, 'ops': ops}
s = patch2(patch(src))
CSP = '<meta http-equiv="Content-Security-Policy" content="img-src https://images.evetech.net data: blob:; connect-src \'none\'; font-src data:; media-src data: blob:">'
s = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', CSP, s, count=1)
mock = open(os.path.join(HERE, 'mock.js'), encoding='utf-8').read().replace('__MKDATA__', json.dumps(data, separators=(',', ':')))
i = s.index('>', s.index('<head')) + 1; s = s[:i] + '<script>' + mock + '</script>' + s[i:]
j = s.rindex('</body>'); s = s[:j] + '<script>' + open(os.path.join(HERE, 'bar.js'), encoding='utf-8').read() + '</script>' + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s); print('built', sys.argv[2], TNAME, HNAME, SNAME, sum(len(o[3]) for o in ops), 'kills')
