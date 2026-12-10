"""Mockup: System dossier delivery 3 (a link per tab + Copy link). The real page (index.html) plus a stand-in for zKillboard and ESI
(mock_dl.js, in its head) and a prototype layer (proto_dl.js, after its script): the mockup bar, Today | After, the address it would show,
and the Copy link button in the Pilot and Group dossier heads. No network; storage in memory; the page's CSP replaced.
python3 -I build_dl.py <repo>/index.html <out.html>
Every pilot and group is invented ("Mk ...", "Mockup ..."); ship types and systems are EVE's public data."""
import json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(sys.argv[1], encoding='utf-8').read()

SYS = {30002053: 'Hek', 30002187: 'Amarr', 30002659: 'Dodixie', 30002510: 'Rens'}
ORGS = {
  99310001: ['alliance', 'Mockup Hole Society', 'MKHS', None],
  98310001: ['corporation', 'Mockup Deepwater', 'MKDW', 99310001], 98310002: ['corporation', 'Mockup Lantern Works', 'MKLW', 99310001],
  98320001: ['corporation', 'Mockup Night Hunters', 'MKNH', None],
  98340001: ['corporation', 'Mockup Explorers', 'MKEX', None], 98350001: ['corporation', 'Mockup Drifters', 'MKDR', None],
}
WORDS = ['Ash', 'Bex', 'Cole', 'Dara', 'Eno', 'Fitz', 'Gale', 'Hale', 'Isk', 'Jory', 'Kael', 'Lio', 'Mace', 'Nyx', 'Oren', 'Pax']
PILOTS = {}
def crew(base, corps, n, last):
    out = []
    for i in range(n):
        pid = base + i; PILOTS[pid] = [f'Mk {WORDS[i % 16]} {last}', corps[i % len(corps)]]; out.append(pid)
    return out
RES = crew(95310001, [98310001, 98310002], 12, 'Deep')
HUN = crew(95320001, [98320001], 9, 'Night')   # HUN[8] attacks but is never caught: the pilot the mockup analyzes (no losses, so no fit lookups)
EXP = crew(95340001, [98340001, 98350001], 10, 'Roam')
T = {'Loki': (29990, 963), 'Proteus': (29988, 963), 'Legion': (29986, 963), 'Tengu': (29984, 963), 'Gila': (17715, 26), 'Stratios': (33470, 26),
     'Astero': (33468, 25), 'Heron': (605, 25), 'Procurer': (17480, 463), 'Retriever': (17478, 463), 'Guardian': (11987, 832),
     'Sabre': (22456, 541), 'Hecate': (35683, 1305), 'Capsule': (670, 29), 'Vexor Navy Issue': (17843, 26), 'Cynabal': (17720, 26)}
GROUPS = {963: 'Strategic Cruiser', 26: 'Cruiser', 25: 'Frigate', 463: 'Mining Barge', 832: 'Logistics', 541: 'Interdictor',
          1305: 'Tactical Destroyer', 29: 'Capsule'}
H, D = 3600, 86400
now = time.time()
def ago(day, hour, minute=0):
    t0 = now - now % D - day * D + hour * H + minute * 60
    return int(now - t0) if t0 < now else int(now - t0 + D)
S = list(SYS)
ops = []   # [ago_s, system, attackers [[pilot, hull]], victims [[pilot, corp, hull]], minutes between kills]
for day in range(1, 40):
    if day % 3 == 1:
        att = [[HUN[(day + j) % 9], ['Loki', 'Proteus', 'Loki', 'Sabre', 'Guardian', 'Legion'][j]] for j in range(3 + day % 4)]
        vic = [[RES[(day + j) % 12], 98310001 + j % 2, ['Gila', 'Procurer', 'Retriever', 'Gila'][(day + j) % 4]] for j in range(1 + day % 3)]
        ops.append([ago(day, 2 + day % 3, 15), S[day % 4], att, vic, 4])
    if day % 2 == 0:
        att = [[RES[(day * 3 + j) % 12], ['Loki', 'Tengu', 'Hecate', 'Stratios', 'Loki', 'Vexor Navy Issue'][(day + j) % 6]] for j in range(2 + day % 5)]
        vic = [[EXP[(day + j) % 10], 98340001 if j % 2 == 0 else 98350001, ['Astero', 'Heron', 'Stratios', 'Cynabal'][(day + j) % 4]] for j in range(1 + day % 2)]
        ops.append([ago(day, 18 + day % 4, 40), S[(day + 1) % 4], att, vic, 6])
    if day % 5 == 3:
        att = [[RES[(day + j) % 12], ['Loki', 'Legion', 'Hecate', 'Tengu'][j % 4]] for j in range(4)]
        ops.append([ago(day, 20, 5), S[day % 4], att, [[HUN[day % 8], 98320001, 'Proteus']], 3])
data = {'sys': {str(k): v for k, v in SYS.items()}, 'ally': 99310001, 'pilot': HUN[8],
        'orgs': {str(k): v for k, v in ORGS.items()}, 'pilots': {str(k): v for k, v in PILOTS.items()},
        'types': {str(v[0]): [n, v[1]] for n, v in T.items()}, 'groups': {str(k): v for k, v in GROUPS.items()}, 'ops': ops}
CSP = '<meta http-equiv="Content-Security-Policy" content="img-src https://images.evetech.net data: blob:; connect-src \'none\'; font-src data:; media-src data: blob:">'
s = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', CSP, src, count=1)
mock = open(os.path.join(HERE, 'mock_dl.js'), encoding='utf-8').read().replace('__MKDATA__', json.dumps(data, separators=(',', ':')))
i = s.index('>', s.index('<head')) + 1
s = s[:i] + '<script>' + mock + '</script>' + s[i:]
j = s.rindex('</body>')
s = s[:j] + '<script>' + open(os.path.join(HERE, 'proto_dl.js'), encoding='utf-8').read() + '</script>' + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('built', sys.argv[2], sum(len(o[3]) for o in ops), 'kills in', len(ops), 'ops; pilot', PILOTS[HUN[8]][0])
