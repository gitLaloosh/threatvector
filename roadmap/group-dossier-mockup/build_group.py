"""Group Analyzer mockup: the real page (index.html) plus a prototype Group Analyzer tab, fed one made-up alliance (three
corporations, 36 pilots) whose zKillboard lists answer like the real API (each item the full killmail plus zkb, 200 a page,
/page/N/). The fleets are expanded at load so the file stays small. No network; storage in memory; the page's CSP replaced.
python3 -I build_group.py <repo>/index.html <out.html>   (mock_group.js, proto_group.js, boot_group.js beside this script)"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(sys.argv[1], encoding='utf-8').read()
# Every pilot and group is invented ("Mk ..." / "Mockup ..."); ship types and systems are EVE's public data.
ALLY = 99300001
CW = ['Raider', 'Blade', 'Night', 'Iron', 'Ember', 'Frost', 'Hollow', 'Crimson', 'Silent', 'Grey', 'Storm', 'Ashen', 'Vanta', 'Quill', 'Rust', 'Tide',
      'Lumen', 'Echo', 'Gilded', 'Feral']
CS = ['Corp', 'Works', 'Shift', 'Holdings', 'Wing', 'Collective']
ORGS = {ALLY: ['alliance', 'Mockup Raiders', 'MKRD', None]}
for i in range(40):
    ORGS[98300001 + i] = ['corporation', f'Mockup {CW[i % 20]} {CS[(i * 7 + i // 20) % 6]}', f'MK{chr(65 + i % 26)}{chr(65 + (i * 3 + 7) % 26)}', ALLY]
ORGS.update({98200001: ['corporation', 'Mockup Line Corp', 'MKLC', 99200001], 98200002: ['corporation', 'Mockup Second Wing', 'MKSW', 99200001],
        99200001: ['alliance', 'Mockup Coalition', 'MKCO', None], 98400001: ['corporation', 'Mockup Friends Inc', 'MKFI', 99400001],
        99400001: ['alliance', 'Mockup Friends', 'MKFR', None], 98500001: ['corporation', 'Mockup Haulers', 'MKHL', None]})
WORDS = ['Ash', 'Bex', 'Cole', 'Dara', 'Eno', 'Fitz', 'Gale', 'Hale', 'Isk', 'Jory', 'Kael', 'Lio', 'Mace', 'Nyx', 'Oren', 'Pax', 'Quin', 'Rook',
         'Sable', 'Tarn', 'Ulla', 'Vex', 'Wren', 'Xan', 'Yor', 'Zed', 'Arlo', 'Brin', 'Cass', 'Dex', 'Ember', 'Flint', 'Grey', 'Holt', 'Ivo', 'Jax']
PILOTS = {}
for i in range(120):
    corp = 98300001 + ((i * i + i) % 13 % 12 if i < 60 else 12 + (i - 60) % 28)   # the first 12 corporations hold half the pilots
    PILOTS[95300001 + i] = [f'Mk {WORDS[i % 36]} {["Vale", "Rho", "Kade", "Moss"][i // 36]}', corp]
T = {'Ferox Navy Issue': (72811, 419), 'Typhoon': (644, 27), 'Svipul': (34562, 1305), 'Rupture': (629, 26), 'Osprey Navy Issue': (29340, 26),
     'Retribution': (11393, 324), 'Enyo': (12044, 324), 'Keres': (11174, 893), 'Vulture': (22446, 540), 'Absolution': (22448, 540),
     'Confessor': (34317, 1305), 'Scimitar': (11978, 832), 'Sabre': (22456, 541), 'Stabber': (622, 26), 'Venture': (32880, 1283),
     'Rifter': (587, 25), 'Hurricane': (24702, 419), 'Capsule': (670, 29), 'Caracal': (621, 26), 'Moa': (623, 26), 'Exequror': (634, 26),
     'Badger': (648, 28), 'Hound': (12034, 834), 'Merlin': (603, 25), 'Vexor': (626, 26), 'Ishtar': (12005, 358), 'Muninn': (12015, 358),
     'Cheetah': (11182, 830), 'Ferox': (16227, 419)}
GROUPS = {419: 'Combat Battlecruiser', 27: 'Battleship', 1305: 'Tactical Destroyer', 26: 'Cruiser', 324: 'Assault Frigate', 893: 'Electronic Attack Ship',
          540: 'Command Ship', 832: 'Logistics', 541: 'Interdictor', 1283: 'Expedition Frigate', 25: 'Frigate', 29: 'Capsule', 28: 'Hauler',
          834: 'Stealth Bomber', 358: 'Heavy Assault Cruiser', 830: 'Covert Ops'}
SYS = {30004759: ('1DQ1-A', -0.4), 30004712: ('NOL-M9', -0.5), 30004738: ('T5ZI-S', -0.2), 30001198: ('GE-8JV', -0.3),
       30002086: ('Turnur', 0.3), 30002537: ('Amamake', 0.4), 30003504: ('Niarja', 0.5), 30000142: ('Jita', 0.9), 30002053: ('Hek', 0.5),
       30002813: ('Tama', 0.3)}
NUL, LOW = [30004759, 30004712, 30004738, 30001198], [30002086, 30002537, 30002813]
H, D = 3600, 86400
P = list(PILOTS)
# ops: [ago (s), system, kills, members [[pilot, hull]], third-party pilots, victims, losses (indexes into members)]
ops = []
FEROX = ['Ferox', 'Ferox', 'Ferox', 'Ferox', 'Scimitar', 'Ferox', 'Sabre', 'Vulture', 'Ferox', 'Scimitar', 'Ferox', 'Ferox']
MUN = ['Muninn', 'Muninn', 'Muninn', 'Scimitar', 'Muninn', 'Sabre', 'Muninn', 'Absolution']
def fleet(ago, sysid, kills, n, off, allies, comp, lost):
    ops.append([ago, sysid, kills, [[P[(off + j * 7) % 60], comp[j % len(comp)]] for j in range(n)], allies, ['Caracal', 'Moa', 'Exequror', 'Vexor', 'Ishtar', 'Hurricane', 'Osprey Navy Issue'], lost])
def gang(ago, sysid, kills, members, lost):
    ops.append([ago, sysid, kills, members, 0, ['Rupture', 'Stabber', 'Caracal', 'Vexor', 'Rifter', 'Merlin'], lost])
k, ago = 0, 2 * H
while ago < 60 * D:
    k += 1
    r = k % 9
    if r in (0, 5):
        comp = MUN if k % 4 == 0 else FEROX
        fleet(ago, NUL[k % 4], 8 + k % 17, 16 + k % 15, k * 5, 5 if k % 3 == 0 else 0, comp, [1, 6] if k % 2 else [3])
    elif r in (1, 3, 7):
        b = 60 + (k * 4) % 40
        gang(ago, LOW[k % 3], 2 + k % 4, [[P[b], 'Svipul'], [P[b + 1], 'Svipul'], [P[b + 2], 'Keres'], [P[b + 3], 'Svipul'], [P[b + 4], 'Scimitar']][:3 + k % 3], [0] if k % 4 == 1 else [])
    elif r in (2, 6):
        h = P[100 + k % 12]
        gang(ago, LOW[(k + 1) % 3], 1, [[h, ['Retribution', 'Enyo'][k % 2]]], [])
        gang(ago + 50 * 60, LOW[k % 3], 1, [[h, ['Retribution', 'Enyo'][k % 2]]], [0] if k % 6 == 2 else [])
    elif r == 4:
        h = P[112 + k % 8]
        ops.append([ago, [30003504, 30002053, 30000142][k % 3], 1 + k % 2, [[h, 'Hound']], 0, ['Badger', 'Venture'], []])
    else:
        gang(ago, NUL[k % 4], 0, [[P[(k * 7) % 60], 'Ferox'], [P[(k * 7 + 3) % 60], 'Scimitar']], [0, 1])   # caught: losses only
    ago += int(H * (2.4 + (k % 5) * 1.3))
nk = sum(o[2] for o in ops)
losses = sum(len(o[6]) for o in ops)
FITS = {
 'Ferox': '[Ferox, Mk fleet Ferox]\nDamage Control II\nMagnetic Field Stabilizer II\nMagnetic Field Stabilizer II\nPower Diagnostic System II\n\n50MN Microwarpdrive II\nLarge Shield Extender II\nLarge Shield Extender II\nMultispectrum Shield Hardener II\nEM Shield Hardener II\n\n250mm Railgun II, Spike Compact L\n250mm Railgun II, Spike Compact L\n250mm Railgun II, Spike Compact L\n250mm Railgun II, Spike Compact L\n250mm Railgun II, Spike Compact L\n\nMedium Core Defense Field Extender II\nMedium Core Defense Field Extender II\nMedium Core Defense Field Extender II',
 'Scimitar': '[Scimitar, Mk fleet logi]\nDamage Control II\nPower Diagnostic System II\n\n50MN Microwarpdrive II\nLarge Shield Extender II\nMultispectrum Shield Hardener II\nEM Shield Hardener II\n\nLarge Remote Shield Booster II\nLarge Remote Shield Booster II\nLarge Remote Shield Booster II\nLarge Remote Shield Booster II',
 'Sabre': '[Sabre, Mk bubble]\nNanofiber Internal Structure II\nNanofiber Internal Structure II\n\n5MN Microwarpdrive II\nMedium Shield Extender II\nWarp Disruptor II\n\nInterdiction Sphere Launcher I\n200mm AutoCannon II, Republic Fleet EMP S\n200mm AutoCannon II, Republic Fleet EMP S',
 'Svipul': '[Svipul, Mk gang Svipul]\nGyrostabilizer II\nGyrostabilizer II\n\n5MN Microwarpdrive II\nWarp Scrambler II\nStasis Webifier II\n\n250mm Light Artillery Cannon II, Republic Fleet Phased Plasma S\n250mm Light Artillery Cannon II, Republic Fleet Phased Plasma S\n250mm Light Artillery Cannon II, Republic Fleet Phased Plasma S',
 'Keres': '[Keres, Mk gang damp]\nDamage Control II\nNanofiber Internal Structure II\n\n5MN Microwarpdrive II\nRemote Sensor Dampener II\nRemote Sensor Dampener II\nWarp Disruptor II',
 'Retribution': '[Retribution, Mk solo]\nHeat Sink II\nHeat Sink II\nDamage Control II\n\n1MN Afterburner II\nWarp Scrambler II\n\nSmall Pulse Laser II, Scorch S\nSmall Pulse Laser II, Scorch S\nSmall Pulse Laser II, Scorch S',
 'Enyo': '[Enyo, Mk solo]\nMagnetic Field Stabilizer II\nDamage Control II\n\n1MN Afterburner II\nWarp Scrambler II\n\nLight Ion Blaster II, Null S\nLight Ion Blaster II, Null S\nLight Ion Blaster II, Null S',
 'Muninn': '[Muninn, Mk fleet Muninn]\nDamage Control II\nGyrostabilizer II\nGyrostabilizer II\n\n50MN Microwarpdrive II\nLarge Shield Extender II\nMultispectrum Shield Hardener II\n\n720mm Howitzer Artillery II, Republic Fleet Phased Plasma M\n720mm Howitzer Artillery II, Republic Fleet Phased Plasma M',
 'Hound': '[Hound, Mk hauler hunter]\nBallistic Control System II\n\n5MN Microwarpdrive II\nWarp Disruptor II\n\nCovert Ops Cloaking Device II\nTorpedo Launcher II, Nova Rage Torpedo\nTorpedo Launcher II, Nova Rage Torpedo'}
data = {'ally': ALLY, 'orgs': {str(k): v for k, v in ORGS.items()}, 'pilots': {str(k): v for k, v in PILOTS.items()},
        'types': {str(v[0]): [k, v[1]] for k, v in T.items()}, 'groups': {str(k): v for k, v in GROUPS.items()},
        'sys': {str(k): v for k, v in SYS.items()}, 'ops': ops, 'fits': FITS}
CSP = '<meta http-equiv="Content-Security-Policy" content="img-src https://images.evetech.net data: blob:; connect-src \'none\'; font-src data:; media-src data: blob:">'   # ship icons from CCP's public image server, as the page loads them
s = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', CSP, src, count=1)
mock = open(os.path.join(HERE, 'mock_group.js'), encoding='utf-8').read().replace('__MKDATA__', json.dumps(data, separators=(',', ':'), ensure_ascii=False))
i = s.index('>', s.index('<head')) + 1
s = s[:i] + '<script>' + mock + '</script>' + s[i:]
j = s.rindex('</body>')
s = s[:j] + ''.join('<script>' + open(os.path.join(HERE, f), encoding='utf-8').read() + '</script>' for f in ('proto_group.js', 'boot_group.js')) + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('built', sys.argv[2], nk, 'kills in', len(ops), 'ops,', losses, 'losses')
