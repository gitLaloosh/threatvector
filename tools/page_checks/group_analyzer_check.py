"""The Group Analyzer (build queue 075; Project doc roadmap/group-analyzer-plan.md, its sections 4 and 11, B1 and B2 of the build review).

    PYFA_SRC=/path/to/pyfa python3 -I tools/page_checks/group_analyzer_check.py [index.html] [--no-mutants]   -> 'FAILURES: N' (must be 0)

The owner, 2026-12-02: "I'd like to add something similar to the pilot dossier but applied to a corp or alliance", then "rather than a
list of hulls, should we be looking at a list of fleets? or maybe a list of "fights"". The real page, its ESI answered here and from
esi_from_sde.py (types and groups from pyfa's SDE copy), zKillboard's group lists answered the way zKillboard answers (each item the
whole killmail plus its zkb object, 200 a page, newest first, /page/N/). Every pilot, corporation and alliance is made up ("Mk ...",
"Mockup ..."); killmail ids grow with time (LESSON #129). The expected numbers are worked out here from the made-up ops:
  * an alliance of 8 corporations (Mockup Raiders), 60 pilots; its kills newest first:
      F1 a Ferox fleet (20 pilots: 12 Ferox, 4 Scimitar, 2 Sabre, 2 Vulture), 10 kills in 30 min with a third party (Mockup Friends) on
         each, a pod kill after the first, and 2 of its pilots lost there to Mockup Coalition (a loss joins its pilot's fight);
      F2 a Svipul gang (3 Svipul, 1 Scimitar), 3 kills, 5 h before F1;
      F3 a solo roam: one pilot's 2 kills 50 min apart, Amamake then Turnur (077: over 30 min and 7 jumps apart, two fights);
      F4 two of theirs lost 20 min apart to the same 3 enemies, no kill (losses to the same enemies join);
      F5/F6 one pilot pair's kills 4 h apart (3 h+ apart: two fights);
      F7/F8 two kills an hour apart with no shared pilot but the same victim (victims never link kills);
      F9 a gang of 3 Scimitar and 2 Ferox (Scimitar the most, but logistics is never the main hull: a Ferox gang);
      then 130 Hurricane gangs of 5 kills each (filler), so 3 pages of 200 kills are full and page 4 has the rest: the read no
      longer stops at 15 fights (077, the owner: "3 pages or a year"): it reads 3 pages ("stopped at 3 pages"), 15 rows still
      shown first, Read older reads page 4 (short: "all their kills");
  * the lists are trimmed as they arrive (B1): kept under 't:' + the address, no attackers list, a kill with 1,500 attackers small;
  * Count capsules: off by default (F1 10 kills), on: 11, remembered over a reload; fights the same either way;
  * filters: a fleet, a class, a hull, a size; AND; Intel's Feed chips with × and Clear all; reset on another group; the read's buttons;
  * a fight opens: hull groups closed (one hull: open), Open all; a pilot → the Pilot Analyzer with the name and hull; Fit › → the Fit
    Analyzer with that loss's fit (its modules) analyzed; Open in the Fleet tab → its killmails read from ESI (B2), its kills as picks,
    the heading names the group, Close comes back;
  * corporations: the busiest 6, Show 2 more; a corporation's dossier names its alliance in its strip, which opens it with "‹ Back to" (112, D21); #corp= / #alliance=;
  * search: a full name, a zKillboard link, a name nobody has (GRP-01);
  * Hulls view: Who flew it, Show all;
  * phone (390): Filters · N folds the column; 44 px; no sideways scroll; no page errors at either width.
  * the fight rule itself (build queue 077, roadmap/group-fights-anchored-plan.md D1-D4; the owner: "One place, one burst", "30 min quiet,
    1 jump", "Yes, 3+ each"), gdFights called on made-up trimmed items in real neighbouring systems (itNeighbours) and wormhole systems: a
    roam walking 4 systems in a line never reaches past 1 jump of a fight's first system; a 4-hour brawl in one system, a kill every 10
    min, is one fight; the same gang 40 min apart is two; one pilot's 2 kills 20 min apart next door are one; a loss joins its pilot's
    fight; losses to the same enemies 20 min apart join; two fleets with no pilot in common in one system at once join with 3+ kills each,
    not with 2, not in neighbouring systems; an item linking two nearby fights joins them; wormholes: two systems two fights, one system
    one; 800 kills and 200 losses in one system build fast;
  * the strip's zKillboard stats (build queue 079, roadmap/zkb-stats-fix-plan.md; LESSON #189): asked at /api/stats/<type>/<id>/kills/,
    never the bare address (its 302 reaches the browser without zKillboard's permission header); an answer the browser can't read (the
    route aborted, as a CORS failure looks to the page) shows "zKillboard stats unavailable (ZKB-05)", why on hover, the page's pause
    doesn't start and the next group's lists are asked; a 429 shows ZKB-01 and starts the pause (D3); the same group opened again with
    the pause running: its lists from the hour's copy, the stats lookup sends nothing (ZKB-01);
  * mutants, each must fail: the loss-victim join removed; the capsule filter removed; filters not reset; whole killmails kept (the trim
    skipped); the anchor test removed; the window back to 3 h; the last pass removed; the last pass without its minimum of 3; (079) the
    bare stats address back; o.alone ignored; a refusal on stats failing alone.
  * losses to NPCs (build queue 104, roadmap/group-analyzer-fixes-plan.md; zKillboard's own isNPC rule): a second made-up alliance's losses to
    players, to NPCs inside a fight and alone, to a player structure with no pilot, to an NPC character and with its only player ranked 25th:
    the NPC ones are left out of every count, the hover says how many, the kept losses carry the flag;
  * Count capsules pressed while Read older reads (104 D3), the name lookups held and answered out of order both ways: the newest build wins
    (as many kills and fights as the plain run), and an overtaken build draws nothing while the newer one runs;
  * (104) mutants: no NPC filter; the trim dropping the flag; any character a player; a pilotless player structure taken for NPCs; the
    overtaken build kept; an overtaken Read older drawing.
v2026.11.26.3 fails (no Group Analyzer). v2026.12.18.1 fails the 104 cases (NPC losses counted; the overtaken build kept). v2026.12.03.4 fails the stats cases (the bare address; an unreadable answer pausing the page).
"""
import sys, os, re, json, time, hashlib, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
from playwright.sync_api import sync_playwright
from esi_from_sde import handle as esi_sde, byname as B
from pyfa_sde import types as SDE_TYPES, _en

HTML = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(HERE, '..', '..', 'index.html')))
NO_MUT = '--no-mutants' in sys.argv
fails = 0
def check(ok, msg):
    global fails
    print(('OK   ' if ok else 'FAIL ') + msg); fails += not ok
NOW = time.time(); H = 3600; DAY = 86400
def iso(t): return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))

# ---- made-up groups and pilots ----
ALLY, ENEMY, FRIEND = 99300001, 99200001, 99400001
CORPS = [98300001 + i for i in range(8)]
ORGS = {ALLY: ('alliance', 'Mockup Raiders', 'MKRD', None), ENEMY: ('alliance', 'Mockup Coalition', 'MKCO', None), FRIEND: ('alliance', 'Mockup Friends', 'MKFR', None),
        98200001: ('corporation', 'Mockup Line Corp', 'MKLC', ENEMY), 98400001: ('corporation', 'Mockup Friends Inc', 'MKFI', FRIEND)}
for i, c in enumerate(CORPS): ORGS[c] = ('corporation', f'Mockup Wing {chr(65 + i)}', f'MKW{chr(65 + i)}', ALLY)
WORDS = ['Ash', 'Bex', 'Cole', 'Dara', 'Eno', 'Fitz', 'Gale', 'Hale', 'Isk', 'Jory', 'Kael', 'Lio', 'Mace', 'Nyx', 'Oren', 'Pax', 'Quin', 'Rook', 'Sable', 'Tarn']
PILOTS = {}   # id: (name, corp)
for i in range(60): PILOTS[95300001 + i] = (f'Mk {WORDS[i % 20]} {["Vale", "Rho", "Kade"][i // 20]}', CORPS[(i * 3) % 8] if i >= 8 else CORPS[0])
for i in range(40): PILOTS[95200001 + i] = (f'Mk Coal {i}', 98200001)
for i in range(6): PILOTS[95400001 + i] = (f'Mk Friend {i}', 98400001)
P = list(k for k in PILOTS if 95300001 <= k < 95300061)
EN = [k for k in PILOTS if 95200001 <= k < 95200041]
FR = [k for k in PILOTS if 95400001 <= k < 95400007]
NAME_ID = {v[0].lower(): k for k, v in PILOTS.items()}
def org_of(cid): c = PILOTS[cid][1]; return c, ORGS[c][3]
SYS = {30004759: '1DQ1-A', 30004712: 'NOL-M9', 30002086: 'Turnur', 30002537: 'Amamake', 30002053: 'Hek', 30000142: 'Jita'}
SY = list(SYS)
POD = B['Capsule']
FIT_ITEMS = [(B['Damage Control II'], 11), (B['50MN Microwarpdrive II'], 19), (B['Large Shield Extender II'], 20)]

EVENTS = []   # (t, kind 'k'|'l', attackers [(cid, hull)], victim (cid, corp, alliance, hull), sys, isk, items)
def kill(t, mem, sys_, victim_hull='Caracal', victim=None, extra=()):
    v = victim or EN[int(t) % 40]
    EVENTS.append((t, 'k', [(c, h) for c, h in mem] + list(extra), (v, *org_of(v), B[victim_hull]), sys_, 40e6))
def loss(t, cid, hull, killers, sys_):
    EVENTS.append((t, 'l', [(c, 'Muninn') for c in killers], (cid, *org_of(cid), B[hull]), sys_, 120e6))
# F1: a Ferox fleet, 20 pilots, 10 kills in 30 min with a third party; a pod after the first; 2 of theirs lost
F1T = NOW - 2 * H
F1 = [(P[i], 'Ferox') for i in range(12)] + [(P[12 + i], 'Scimitar') for i in range(4)] + [(P[16], 'Sabre'), (P[17], 'Sabre'), (P[18], 'Vulture'), (P[19], 'Vulture')]
for i in range(10): kill(F1T + i * 180, F1, SY[0], extra=[(FR[0], 'Ferox'), (FR[1], 'Ferox')])
POD_VICTIM = EN[int(F1T) % 40]
EVENTS.append((F1T + 30, 'k', F1[:6], (POD_VICTIM, *org_of(POD_VICTIM), POD), SY[0], 2e4))
loss(F1T + 600, P[3], 'Ferox', EN[:5], SY[0]); loss(F1T + 900, P[13], 'Scimitar', EN[:5], SY[0])
# F2: a Svipul gang, 5 h before
F2T = F1T - 5 * H
for i in range(3): kill(F2T + i * 300, [(P[20], 'Svipul'), (P[21], 'Svipul'), (P[22], 'Svipul'), (P[23], 'Scimitar')], SY[2])
# F3: a solo roam, 2 kills 50 min apart
F3T = F2T - 5 * H
kill(F3T, [(P[24], 'Retribution')], SY[3], 'Rifter'); kill(F3T + 50 * 60, [(P[24], 'Retribution')], SY[2], 'Rifter')
# F4: two losses to the same 3 enemies, 20 min apart, no kill
F4T = F3T - 5 * H
loss(F4T, P[25], 'Ferox', EN[10:13], SY[1]); loss(F4T + 20 * 60, P[26], 'Ferox', EN[10:13], SY[1])
# F5/F6: one pair's kills 4 h apart
F5T = F4T - 6 * H
kill(F5T, [(P[27], 'Svipul'), (P[28], 'Svipul')], SY[2]); kill(F5T - 4 * H, [(P[27], 'Svipul'), (P[28], 'Svipul')], SY[2])
# F7/F8: same victim, no shared pilot, an hour apart
F7T = F5T - 10 * H
kill(F7T, [(P[29], 'Enyo')], SY[3], 'Rifter', victim=EN[20]); kill(F7T - H, [(P[30], 'Enyo')], SY[3], 'Rifter', victim=EN[20])
# F9: 3 Scimitar + 2 Ferox
F9T = F7T - 6 * H
for i in range(2): kill(F9T + i * 300, [(P[31], 'Scimitar'), (P[32], 'Scimitar'), (P[33], 'Scimitar'), (P[34], 'Ferox'), (P[35], 'Ferox')], SY[1])
# a kill with 1,500 attackers (a structure: the trim keeps it small)
BIGT = F9T - 6 * H
BIG_ATT = [(P[36], 'Hurricane'), (P[37], 'Hurricane')] + [(96000000 + i, 'Typhoon') for i in range(1498)]
kill(BIGT, BIG_ATT, SY[1], 'Raven')
# filler: 130 Hurricane gangs of 5 kills, 6 h apart (3 full pages, page 4 the rest)
for g in range(130):
    t = BIGT - (g + 1) * 6 * H
    for i in range(5): kill(t + i * 240, [(P[38 + g % 20], 'Hurricane'), (P[38 + (g + 1) % 20], 'Hurricane')], SY[4])
EVENTS.sort(key=lambda e: e[0])
KM, KLIST, LLIST, H_OF = {}, [], [], {}
kid = 131000000
for t, kind, att, v, sys_, isk in EVENTS:
    kid += 1
    attackers = []
    for j, (c, hull) in enumerate(att):
        if c in PILOTS: corp, al = org_of(c); a = {'character_id': c, 'corporation_id': corp, 'ship_type_id': B[hull], 'weapon_type_id': B[hull], 'damage_done': 900, 'final_blow': j == 0, 'security_status': 0}
        else: a = {'character_id': c, 'corporation_id': 98200001, 'alliance_id': ENEMY, 'ship_type_id': B[hull], 'damage_done': 1, 'final_blow': False, 'security_status': 0}; al = None
        if c in PILOTS and al: a['alliance_id'] = al
        attackers.append(a)
    vc, vcorp, val, vhull = v
    victim = {'character_id': vc, 'corporation_id': vcorp, 'ship_type_id': vhull, 'damage_taken': 9000, 'position': {'x': 0, 'y': 0, 'z': 0},
              'items': [{'item_type_id': it, 'flag': fl, 'quantity_destroyed': 1, 'singleton': 0} for it, fl in FIT_ITEMS] if kind == 'l' else []}
    if val: victim['alliance_id'] = val
    km = {'killmail_id': kid, 'killmail_time': iso(t), 'solar_system_id': sys_, 'victim': victim, 'attackers': attackers}
    KM[kid] = km; H_OF[kid] = hashlib.sha1(str(kid).encode()).hexdigest()
    (LLIST if kind == 'l' else KLIST).append((kid, isk))
KLIST.reverse(); LLIST.reverse()   # newest first, as zKillboard lists them
# 104: Mockup Wardens, whose losses test leaving out losses to NPCs (zKillboard's own rule, cron/3.queueProcess.php isNPC): a fight of 3 kills
# with one loss to players (B) and one to NPCs (C, which would join it); an NPC loss alone (D, which would make its own fight); a loss to a player
# structure with no pilot, flag not sent (E: counts); one to an NPC character (id 3,000,000-3,999,999), flag not sent (F: NPC); one where the only
# player ranks 25th, under 24 NPCs, zKillboard's flag false (G: counts, though the kept top 20 are all NPCs). Its own ids: the first list is unchanged.
ALLY2, CORP2 = 99500001, 98500001
ORGS[ALLY2] = ('alliance', 'Mockup Wardens', 'MKWD', None); ORGS[CORP2] = ('corporation', 'Mockup Sentinels', 'MKSN', ALLY2)
W = [95500001 + i for i in range(8)]
for i, c in enumerate(W): PILOTS[c] = (f'Mk Ward {WORDS[i]}', CORP2)
NAME_ID.update({PILOTS[c][0].lower(): c for c in W})
NPCF = {}   # killmail id: zKillboard's npc flag, or 'absent' (not sent)
N2T = NOW - 3 * H
NPC_CORP, NPC_CHAR = 1000127, 3019500
def npc_att(n=1, dmg=5000): return [{'corporation_id': NPC_CORP, 'ship_type_id': B['Gila'], 'damage_done': dmg, 'final_blow': j == 0, 'security_status': 0} for j in range(n)]
def ply_att(cids, dmg=900, fb=True): return [{'character_id': c, 'corporation_id': 98200001, 'alliance_id': ENEMY, 'ship_type_id': B['Muninn'], 'damage_done': dmg, 'final_blow': fb and j == 0, 'security_status': 0} for j, c in enumerate(cids)]
W_EV = []   # (t, 'k'|'l', attackers, victim id, victim hull, sys, flag)
for i in range(3): W_EV.append((N2T + i * 120, 'k', [{'character_id': W[j], 'corporation_id': CORP2, 'alliance_id': ALLY2, 'ship_type_id': B['Ferox'], 'weapon_type_id': B['Ferox'], 'damage_done': 900, 'final_blow': j == 0, 'security_status': 0} for j in range(3)], EN[30 + i], 'Caracal', SY[1], False))
W_EV.append((N2T + 60, 'l', ply_att(EN[30:33]), W[1], 'Ferox', SY[1], False))                                    # B
W_EV.append((N2T + 180, 'l', npc_att(3), W[2], 'Ishtar', SY[1], True))                                           # C
W_EV.append((N2T - 2 * H, 'l', npc_att(2), W[3], 'Gila', SY[2], True))                                           # D
W_EV.append((N2T - 4 * H, 'l', [{'corporation_id': 98200001, 'alliance_id': ENEMY, 'ship_type_id': B['Raven'], 'damage_done': 9000, 'final_blow': True, 'security_status': 0}], W[4], 'Ferox', SY[3], 'absent'))   # E
W_EV.append((N2T - 6 * H, 'l', [{'character_id': NPC_CHAR, 'corporation_id': 1000125, 'ship_type_id': B['Gila'], 'damage_done': 9000, 'final_blow': True, 'security_status': 0}], W[5], 'Ferox', SY[4], 'absent'))   # F
W_EV.append((N2T - 8 * H, 'l', npc_att(24, 1000) + ply_att([EN[33]], 1, False), W[6], 'Ferox', SY[0], False))          # G
W_EV.sort(key=lambda e: e[0])
W_K, W_L = [], []
wid = 133000000
for t, kind, att, vc, vh, sys_, flag in W_EV:
    wid += 1
    corp, al = (CORP2, ALLY2) if vc in W else org_of(vc)
    victim = {'character_id': vc, 'corporation_id': corp, 'ship_type_id': B[vh], 'damage_taken': 9000, 'position': {'x': 0, 'y': 0, 'z': 0},
              'items': [{'item_type_id': it, 'flag': fl, 'quantity_destroyed': 1, 'singleton': 0} for it, fl in FIT_ITEMS] if kind == 'l' else []}
    if al: victim['alliance_id'] = al
    KM[wid] = {'killmail_id': wid, 'killmail_time': iso(t), 'solar_system_id': sys_, 'victim': victim, 'attackers': att}
    H_OF[wid] = hashlib.sha1(str(wid).encode()).hexdigest(); NPCF[wid] = flag
    (W_L if kind == 'l' else W_K).append((wid, 40e6 if kind == 'k' else 120e6))
KLIST += W_K[::-1]; LLIST += W_L[::-1]   # each group's list filtered from these, newest first
def item(kid, isk):
    z = {'hash': H_OF[kid], 'totalValue': isk, 'npc': NPCF.get(kid, False), 'solo': False, 'awox': False, 'labels': []}
    if z['npc'] == 'absent': del z['npc']
    return dict(KM[kid], zkb=z)
def member(km, kind, gid):
    return any(a.get('character_id') in PILOTS and (a.get('alliance_id') if kind == 'allianceID' else a.get('corporation_id')) == gid for a in km['attackers'])
def lost_by(km, kind, gid): v = km['victim']; return (v.get('alliance_id') if kind == 'allianceID' else v.get('corporation_id')) == gid
CALLS, ESI_KM, STATS_URLS = [], [], []
HOLD = {'p4': False, 'names': False}; HELD_P4, HELD_N, LET = [], [], set()   # 104's race: answers held back, then let go in a chosen order
def let_go(r, fn): LET.add(id(r)); fn(r)
def zkb(route):
    url = route.request.url
    if HOLD['p4'] and id(route) not in LET and re.search(rf'/kills/allianceID/{ALLY}/page/4/$', url): HELD_P4.append(route); return
    cors = {'access-control-allow-origin': '*'}
    out = lambda body: route.fulfill(status=200, content_type='application/json', headers=cors, body=json.dumps(body, separators=(',', ':')))
    m = re.search(r'/(kills|losses)/(allianceID|corporationID)/(\d+)/(?:page/(\d+)/)?$', url)
    if m:
        kind, gk, gid, page = m.group(1), m.group(2), int(m.group(3)), int(m.group(4) or 1)
        CALLS.append((kind, gk, gid, page))
        src = KLIST if kind == 'kills' else LLIST
        lst = [(k, isk) for k, isk in src if (member(KM[k], gk, gid) if kind == 'kills' else lost_by(KM[k], gk, gid))]
        return out([item(k, isk) for k, isk in lst[(page - 1) * 200: page * 200]])
    m = re.search(r'/stats/(allianceID|corporationID)/(\d+)/', url)
    if m:
        CALLS.append(('stats', m.group(1), int(m.group(2)), 1)); STATS_URLS.append(url)
        return out({'type': m.group(1), 'id': int(m.group(2)), 'shipsDestroyed': 41250, 'shipsLost': 9870, 'iskDestroyed': 2.9e12, 'dangerRatio': 81, 'gangRatio': 88, 'avgGangSize': 14.2})
    if re.search(r'/(kills|losses)/characterID/', url): return out([])
    if '/stats/characterID/' in url: return out({'info': {}})
    return out([])
def esi(route):
    url, body = route.request.url, route.request.post_data or ''
    j = lambda o, st=200: route.fulfill(status=st, content_type='application/json', body=json.dumps(o))
    m = re.search(r'/killmails/(\d+)/([^/]+)/', url)
    if m:
        k = int(m.group(1)); ESI_KM.append(k)
        return j(KM[k]) if k in KM and H_OF[k] == m.group(2) else j({'error': 'Invalid killmail_id and/or killmail_hash'}, 422)
    if '/universe/ids/' in url:
        names = json.loads(body); res = {}
        for n in names:
            l = n.lower()
            for oid, o in ORGS.items():
                if o[1].lower() == l: res.setdefault('alliances' if o[0] == 'alliance' else 'corporations', []).append({'id': oid, 'name': o[1]})
            if l in NAME_ID: res.setdefault('characters', []).append({'id': NAME_ID[l], 'name': PILOTS[NAME_ID[l]][0]})
        if res or not any(n in B for n in names): return j(res)
        return esi_sde(route)
    if '/universe/names/' in url:
        ids = json.loads(body); res = []
        if HOLD['names'] and id(route) not in LET and len(ids) > 20 and P[0] in ids: HELD_N.append(route); return   # a gdBuild's names
        for i in ids:
            if i in ORGS: res.append({'id': i, 'name': ORGS[i][1], 'category': ORGS[i][0]})
            elif i in PILOTS: res.append({'id': i, 'name': PILOTS[i][0], 'category': 'character'})
            elif i in SYS: res.append({'id': i, 'name': SYS[i], 'category': 'solar_system'})
            elif 96000000 <= i < 96002000: res.append({'id': i, 'name': f'Mk Blob {i - 96000000}', 'category': 'character'})
            elif str(i) in SDE_TYPES: res.append({'id': i, 'name': _en(SDE_TYPES[str(i)].get('typeName') or SDE_TYPES[str(i)].get('name')), 'category': 'inventory_type'})
            else: return j({'error': 'Ensure all IDs are valid before resolving.'}, 404)
        return j(res)
    if '/characters/affiliation/' in url:
        return j([dict({'character_id': i, 'corporation_id': PILOTS[i][1] if i in PILOTS else 98200001}, **({'alliance_id': org_of(i)[1]} if i in PILOTS and org_of(i)[1] else {})) for i in json.loads(body)])
    m = re.search(r'/alliances/(\d+)/corporations/', url)
    if m: return j([c for c, o in ORGS.items() if o[3] == int(m.group(1))])
    m = re.search(r'/(alliances|corporations)/(\d+)/\?', url)
    if m:
        i = int(m.group(2))
        if i not in ORGS: return j({'error': 'not found'}, 404)
        o = ORGS[i]
        return j(dict({'name': o[1], 'ticker': o[2], 'date_founded': '2020-08-03T10:00:00Z'}, **({'member_count': 30 + i % 50} if o[0] == 'corporation' else {}), **({'alliance_id': o[3]} if o[3] else {})))
    m = re.search(r'/characters/(\d+)/(corporationhistory/)?\?', url)
    if m:
        i = int(m.group(1))
        if i not in PILOTS: return j({'error': 'Character not found'}, 404)
        if m.group(2): return j([{'corporation_id': PILOTS[i][1], 'record_id': 1, 'start_date': '2025-03-04T10:00:00Z'}])
        c, a = org_of(i); return j(dict({'name': PILOTS[i][0], 'corporation_id': c, 'birthday': '2019-04-12T08:00:00Z', 'security_status': -1.0}, **({'alliance_id': a} if a else {})))
    m = re.search(r'/universe/systems/(\d+)/', url)
    if m and int(m.group(1)) in SYS: return j({'system_id': int(m.group(1)), 'name': SYS[int(m.group(1))], 'security_status': 0.4})
    return esi_sde(route)
def img(route): return route.fulfill(status=404, body='')
def routes(ctx):
    ctx.route('https://api.eve-scout.com/**', lambda r: r.abort())
    ctx.route(re.compile(r'https://zkillboard\.com/.*'), zkb)
    ctx.route(re.compile(r'https://esi\.evetech\.net/.*'), esi)
    ctx.route(re.compile(r'https://images\.evetech\.net/.*'), img)
    ctx.route(re.compile(r'https://(login\.eveonline\.com|r2z2\.zkillboard\.com)/.*'), lambda r: r.fulfill(status=404, body=''))

def new_ctx(b, errs, w=1440):
    ctx = b.new_context(bypass_csp=True, viewport={'width': w, 'height': 1000}, has_touch=w < 600, is_mobile=w < 600)
    ctx.on('page', lambda pg: pg.on('pageerror', lambda e: errs.append(str(e)))); routes(ctx); return ctx
def ready(pg): pg.wait_for_function("() => typeof gd !== 'undefined' && gd.d && !document.querySelector('#groupDossier').hidden && (!gd.facts || gd.facts.zk.state !== 'wait')", timeout=120000); pg.wait_for_timeout(200)
def open_link(pg, frag):
    CALLS.clear(); ESI_KM.clear()
    pg.goto('file://' + HTML + frag); ready(pg)
FIGHTS = """() => gd.d.F.map(f => ({t0: f.t0, t1: f.t1, k: f.kills.length, l: f.losses.length, p: f.pilots.size, type: f.type, main: f.main && gdNm(f.main), sys: [...f.sys.keys()]}))"""
def col(pg):   # a phone's filter column, opened when folded
    if pg.is_visible('.gd-rtog') and not pg.is_visible('.gd-rin'): pg.click('[data-gd-rail]')
def fight_at(fs, t, slack=60):
    for f in fs:
        if f['t0'] / 1000 - slack <= t <= f['t1'] / 1000 + slack: return f
    return None
def ms(s): return int(s * 1000)

def s_main(b, html, w):
    """The alliance by link: the read, trim, fights, capsules, filters, the read's buttons, a fight's parts and handoffs, corporations."""
    out, errs = [], []
    ctx = new_ctx(b, errs, w); pg = ctx.new_page()
    open_link(pg, f'#alliance={ALLY}')
    rows = pg.locator('#groupDossier .pd-rw').count()
    if rows != 15: out.append(f'15 fight rows first, got {rows}')
    tip = pg.get_attribute('#groupDossier .pd-head .ctx', 'title') or ''
    if 'stopped at 3 pages' not in tip or 'fights,' in tip.split(':')[0]: out.append(f'the heading says it stopped at 3 pages, no fight count: {tip!r}')
    kp = sorted(p for k, gk, gid, p in CALLS if k == 'kills')
    if kp != [1, 2, 3]: out.append(f'kill pages read on open: {kp} (want [1, 2, 3]: no 15-fight stop)')
    if len([c for c in CALLS if c[0] == 'losses']) != 1: out.append('losses: one page')
    if pg.evaluate('location.hash') != f'#alliance={ALLY}': out.append(f'the address shows the alliance: {pg.evaluate("location.hash")}')
    if pg.inner_text('#groupTitle') != 'Group Analyzer' or not pg.is_visible('#tabGroup'): out.append('the tab and its heading')
    # B1: the lists trimmed as they arrive
    tr = pg.evaluate(f"""() => {{ const e = zkbPilotMem.get(`${{ZKB}}/kills/allianceID/{ALLY}/`); if(!e) return null;
        return {{n: e.data.length, tg: e.data.every(x => x.tg && !x.attackers && !kmWhole(x)), big: Math.max(...e.data.map(x => JSON.stringify(x).length))}}; }}""")
    if not tr or not tr['tg']: out.append(f'the kill list kept trimmed (tg, no attackers): {tr}')
    elif tr['big'] > 4000: out.append(f'a 1,500-attacker kill kept small: {tr["big"]} bytes')
    ls = pg.evaluate(f"() => {{ const e = zkbPilotMem.get(`${{ZKB}}/losses/allianceID/{ALLY}/`); return e ? e.data.every(x => x.tl && x.attackers.length <= PD_LOSS_ATT) : null; }}")
    if not ls: out.append(f'the loss list kept as pdTrimLoss keeps it: {ls}')
    # fights
    fs = pg.evaluate(FIGHTS)
    f1 = fight_at(fs, F1T + 300)
    if not f1 or (f1['k'], f1['l'], f1['p']) != (10, 2, 20): out.append(f'F1: 10 kills (the pod not counted), 2 losses joined, 20 pilots: {f1}')
    elif f1['main'] != 'Ferox' or not f1['type'].endswith(':fleet'): out.append(f'F1 is a Ferox fleet: {f1}')
    f2 = fight_at(fs, F2T + 60)
    if not f2 or (f2['k'], f2['l']) != (3, 0) or f2 is f1: out.append(f'F2: its own fight of 3 kills: {f2}')
    f3, f3b = fight_at(fs, F3T, 5), fight_at(fs, F3T + 50 * 60, 5)
    if not f3 or not f3b or f3 == f3b or f3['k'] != 1 or f3b['k'] != 1: out.append(f'F3: one pilot\'s 2 kills 50 min and 7 jumps apart are two fights: {f3} {f3b}')
    f4 = fight_at(fs, F4T + 60)
    if not f4 or (f4['k'], f4['l']) != (0, 2): out.append(f'F4: two losses to the same enemies 20 min apart are one fight: {f4}')
    f5, f6 = fight_at(fs, F5T, 5), fight_at(fs, F5T - 4 * H, 5)
    if not f5 or not f6 or f5 == f6 or f5['k'] != 1 or f6['k'] != 1: out.append(f'F5/F6: kills 4 h apart are two fights: {f5} {f6}')
    f7, f8 = fight_at(fs, F7T, 5), fight_at(fs, F7T - H, 5)
    if not f7 or not f8 or f7 == f8: out.append(f'F7/F8: the same victim doesn\'t link kills: {f7} {f8}')
    f9 = fight_at(fs, F9T + 60)
    if not f9 or f9['main'] != 'Ferox': out.append(f'F9: logistics never the main hull (3 Scimitar, 2 Ferox → Ferox): {f9}')
    # phone: the column folds behind Filters · N (checked here, then opened for the rest)
    if w < 600:
        if pg.is_visible('.gd-rin'): out.append('phone: the filter column starts folded')
        col(pg)
        if not pg.is_visible('.gd-rin'): out.append('phone: Filters opens the column')
        bad = pg.evaluate("() => [...document.querySelectorAll('#groupDossier button.gd-row, #groupDossier .gd-rtog')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 44).length")
        if bad: out.append(f'phone: {bad} filter buttons under 44 px')
    # capsules: off by default, on adds F1's pod kill, remembered over a reload
    if pg.is_checked('[data-gd-pods]'): out.append('Count capsules starts off')
    n0 = len(fs)
    pg.click('[data-gd-pods]'); pg.wait_for_function("() => gd.d && gd.pods && document.querySelector('[data-gd-pods]').checked", timeout=30000); pg.wait_for_timeout(500)
    if not pg.evaluate("() => gd.d.F.some(f => f.kills.length === 11)"): out.append('Count capsules on: F1 counts its pod kill (11)')
    if len(pg.evaluate(FIGHTS)) != n0: out.append('Count capsules changes no fight')
    pg.reload(); ready(pg); col(pg)
    if not pg.is_checked('[data-gd-pods]') or not pg.evaluate("() => gd.d.F.some(f => f.kills.length === 11)"): out.append('Count capsules remembered over a reload')
    pg.click('[data-gd-pods]'); pg.wait_for_function("() => gd.d && !gd.pods && !document.querySelector('[data-gd-pods]').checked", timeout=30000); pg.wait_for_timeout(500)
    # filters
    pg.click('#groupDossier .gd-rail [data-gd-type] >> nth=0')
    key = pg.evaluate('gd.fleet')
    bad = pg.evaluate("() => [...document.querySelectorAll('#groupDossier div.gd-frow')].filter(b => gd.d.F[Number(b.dataset.gdF)].type !== gd.fleet).length")
    if not key or bad: out.append(f'a fleet filter shows only its fights ({key}, {bad} others)')
    cls = pg.get_attribute('#groupDossier .gd-rail [data-gd-vc] >> nth=0', 'data-gd-vc')
    pg.click('#groupDossier .gd-rail [data-gd-vc] >> nth=0')
    bad = pg.evaluate("() => [...document.querySelectorAll('#groupDossier div.gd-frow')].filter(b => { const f = gd.d.F[Number(b.dataset.gdF)]; return f.type !== gd.fleet || !f.kills.some(k => k.vcls === gd.vclass); }).length")
    if bad: out.append(f'fleet AND class: {bad} rows break one of them')
    if pg.locator('#groupDossier .it-fchips .it-fc').count() != 2 or not pg.is_visible('#groupDossier .it-fc-all'): out.append('the filters in force as two Feed chips with Clear all')
    pg.click('#groupDossier .it-fc-x >> nth=0')
    if pg.locator('#groupDossier .it-fc').count() != 1: out.append('× removes one chip')
    pg.click('#groupDossier .gd-rail [data-gd-mode="solo"]')
    bad = pg.evaluate("() => [...document.querySelectorAll('#groupDossier div.gd-frow')].filter(b => gd.d.F[Number(b.dataset.gdF)].size !== 'solo').length")
    if bad: out.append(f'Solo shows only solo fights ({bad} others)')
    pg.click('#groupDossier .it-fc-all')
    if pg.evaluate("[gd.mode, gd.fleet, gd.vclass, gd.vhull].join()") != 'all,,,': out.append('Clear all clears every filter')
    if pg.locator('#groupDossier p.gd-read [data-gd-type]').count():
        pg.click('#groupDossier p.gd-read [data-gd-type] >> nth=0')
        if not pg.evaluate('gd.fleet'): out.append("the read's fleet button filters")
        pg.click('#groupDossier .it-fc-x >> nth=0')
    else: out.append('the read names a fleet')
    # a hull filter: open a class, press a hull
    pg.click('#groupDossier [data-gd-vkx] >> nth=0'); pg.click('#groupDossier .gd-hl [data-gd-vh] >> nth=0')
    hid = pg.evaluate('gd.vhull')
    bad = pg.evaluate("() => [...document.querySelectorAll('#groupDossier div.gd-frow')].filter(b => !gd.d.F[Number(b.dataset.gdF)].kills.some(k => k.victim.ship_type_id === gd.vhull)).length")
    if not hid or bad: out.append(f'a victim hull shows only fights with that hull killed ({hid}, {bad})')
    pg.click('#groupDossier .it-fc-x >> nth=0')
    # a fight opens: hull groups closed, Open all; F2 (Svipul + Scimitar) has two hulls; F3 one hull, open
    i1 = pg.evaluate(f"() => gd.d.F.findIndex(f => f.t0 <= {ms(F1T + 300)} && f.t1 >= {ms(F1T + 300)})")
    pg.click(f'#groupDossier div.gd-frow[data-gd-f="{i1}"]')
    hg = pg.locator('#groupDossier .gd-hgb')
    if hg.count() != 4 or pg.locator('#groupDossier .gd-hgl').count(): out.append(f'F1 open: 4 hull groups, all closed ({hg.count()})')
    pg.click(f'#groupDossier [data-gd-hall="{i1}"]')
    if pg.locator('#groupDossier .gd-hgl').count() != 4: out.append('Open all opens every hull group')
    if pg.locator('#groupDossier .gd-x .gd-l').count() != 2: out.append('F1: its 2 losses with Fit ›')
    sw = pg.evaluate('document.documentElement.scrollWidth - innerWidth')
    if sw > 0: out.append(f'no sideways scroll with a fight open ({sw})')
    i3 = pg.evaluate(f"() => gd.d.F.findIndex(f => f.t0 <= {ms(F3T)} && f.t1 >= {ms(F3T)})")
    if 0 <= i3 < 15:
        pg.click(f'#groupDossier div.gd-frow[data-gd-f="{i3}"]')
        if pg.locator('#groupDossier .gd-hgl').count() != 1: out.append('a one-hull fight opens with its hull group open')
    ctx.close()
    if errs: out.append(f'page errors: {errs[:3]}')
    return out

def s_handoffs(b, html):
    """A pilot → Pilot Analyzer on that hull; Fit › → Fit Analyzer analyzes that loss's fit; Open in the Fleet tab (B2) and back."""
    out, errs = [], []
    ctx = new_ctx(b, errs); pg = ctx.new_page()
    open_link(pg, f'#alliance={ALLY}')
    i1 = pg.evaluate(f"() => gd.d.F.findIndex(f => f.t0 <= {ms(F1T + 300)} && f.t1 >= {ms(F1T + 300)})")
    pg.click(f'#groupDossier div.gd-frow[data-gd-f="{i1}"]')
    # Fit ›: the newest loss of F1 (P[13] in a Scimitar)
    pg.click('#groupDossier .gd-x .gd-l button.gd-fit >> nth=0')
    pg.wait_for_function("() => document.querySelector('#fitAnalyzerInput').value.startsWith('[') && /Group Dossier/.test(document.querySelector('#fitAnalyzerStatus').textContent)", timeout=60000)
    txt = pg.input_value('#fitAnalyzerInput'); st = pg.inner_text('#fitAnalyzerStatus')
    if not pg.is_visible('#tabFit') or not txt.startswith('[Scimitar, Mk ') or 'Damage Control II' not in txt or '50MN Microwarpdrive II' not in txt: out.append(f'Fit › puts that loss\'s fit in the Fit Analyzer: {txt[:120]!r}')
    if 'Mockup Raiders' not in st: out.append(f'the Fit Analyzer says whose loss: {st!r}')
    if not pg.evaluate("() => document.querySelector('#fitAnalyzerResults').innerHTML.length > 200"): out.append('the fit analyzed')
    # a pilot → Pilot Analyzer, name and hull
    pg.eval_on_selector('#tabBtnGroup', 'b => b.click()')
    pg.click('#groupDossier .gd-x .gd-hgb >> nth=0')
    name = pg.inner_text('#groupDossier .gd-x .gd-hgl button.gd-pl >> nth=0')
    pg.click('#groupDossier .gd-x .gd-hgl button.gd-pl >> nth=0')
    if not pg.is_visible('#tabPilot') or pg.input_value('#pilotName') != name or pg.input_value('#manualShip') != 'Ferox': out.append(f'a pilot opens the Pilot Analyzer on that hull: {pg.input_value("#pilotName")!r} {pg.input_value("#manualShip")!r}')
    # Open in the Fleet tab: its 10 killmails read from ESI, the kills as picks, the heading names the group; Close comes back
    pg.eval_on_selector('#tabBtnGroup', 'b => b.click()'); ESI_KM.clear()
    pg.click(f'#groupDossier [data-gd-fleet="{i1}"]')
    pg.wait_for_function("() => typeof fk !== 'undefined' && fk.km && document.querySelector('#tabFleet').style.display === 'block'", timeout=60000)
    pg.wait_for_timeout(500)
    kms = set(ESI_KM)   # the first kill page's newest kill is kept whole as it arrives (zkbPilotList), so it needs no read
    picks = pg.evaluate("() => (fk.picks || []).map(p => p.id)")
    if len(picks) != 10 or not kms or not kms <= set(picks) or len(kms) < 9: out.append(f'B2: F1\'s 10 kills (the pod only with Count capsules on) as picks, read from ESI first: {len(picks)} picks, {len(kms)} read')
    sub, ph = pg.text_content('#fleetPanel .fk-sub'), pg.text_content('#fleetPanel .fk-pk-h')
    if "From Mockup Raiders's Group Dossier" not in sub or 'in this fight' not in ph or '1 fleet by shared pilots' not in ph: out.append(f'the Fleet tab names the group and sorts the kills into fleets: {sub[:80]!r} {ph!r}')
    pg.evaluate('fkClose()')
    if not pg.is_visible('#tabGroup'): out.append('Close comes back to the Group Analyzer')
    ctx.close()
    if errs: out.append(f'page errors: {errs[:3]}')
    return out

def s_corps(b, html):
    """Corporations: 6 + Show 2 more; a corporation's dossier, the crumb back; filters reset; #corp=; search by name, link, unknown."""
    out, errs = [], []
    ctx = new_ctx(b, errs); pg = ctx.new_page()
    open_link(pg, f'#alliance={ALLY}')
    n = pg.locator('#groupDossier [data-gd-corp]').count()
    if n != 6: out.append(f'the busiest 6 corporations first: {n}')
    pg.click('#groupDossier [data-gd-corps="1"]')
    if pg.locator('#groupDossier [data-gd-corp]').count() != 8: out.append('Show 2 more corporations')
    pg.click('#groupDossier .gd-rail [data-gd-type] >> nth=0')
    cid = int(pg.get_attribute('#groupDossier [data-gd-corp] >> nth=0', 'data-gd-corp'))
    pg.click('#groupDossier [data-gd-corp] >> nth=0')
    pg.wait_for_function(f"() => gd.g && gd.g.id === {cid} && gd.d", timeout=60000); pg.wait_for_timeout(200)
    if pg.evaluate('gd.fleet') is not None: out.append('filters reset when another group opens')
    if not pg.is_hidden('#gdCrumb'): out.append('112 (D21): a corporation opened from its alliance has no crumb (its alliance is in its strip)')
    if 'Mockup Raiders' not in pg.inner_text('#gdStrip .gd-orgs'): out.append("112 (D21): the corporation's strip names its alliance")
    if pg.evaluate('location.hash') != f'#corp={cid}': out.append(f'the address shows the corporation: {pg.evaluate("location.hash")}')
    if pg.locator('#groupDossier [data-gd-corp]').count(): out.append('a corporation has no Corporations section')
    pg.click('#gdStrip .gd-orgs [data-gd-go]')   # 112: the way back is the alliance in the strip
    pg.wait_for_function(f"() => gd.g && gd.g.id === {ALLY} && gd.d", timeout=60000)
    if 'Back to' not in pg.inner_text('#gdCrumb'): out.append("112: the alliance opened from its corporation's strip has ‹ Back to the corporation")
    # search: a full name, a zKillboard link, a name nobody has
    pg.fill('#groupName', 'Mockup Wing C'); pg.click('#groupBtn')
    pg.wait_for_function(f"() => gd.g && gd.g.id === {CORPS[2]} && gd.d", timeout=60000)
    pg.fill('#groupName', f'https://zkillboard.com/alliance/{ALLY}/'); pg.click('#groupBtn')
    pg.wait_for_function(f"() => gd.g && gd.g.id === {ALLY} && gd.d", timeout=60000)
    pg.fill('#groupName', 'Nobody By This Name'); pg.click('#groupBtn')
    pg.wait_for_function("() => /GRP-01/.test(document.querySelector('#groupStatus').textContent)", timeout=30000)
    # Hulls view: Who flew it, Show all; Read older: page 2, short ("all their kills")
    pg.click('#groupDossier [data-gd-view="hulls"]')
    if pg.locator('#groupDossier button.pd-row').count() < 5: out.append('the Hulls view lists hulls')
    pg.click('#groupDossier button.pd-row >> nth=0')
    if pg.locator('#groupDossier .gd-x .gd-p').count() == 0: out.append('Who flew it')
    CALLS.clear(); pg.click('#groupDossier [data-gd-older]')
    pg.wait_for_function("() => gd.d && !gd.older && gd.d.stop === 'all'", timeout=60000)
    if [p for k, gk, gid, p in CALLS if k == 'kills'] != [4]: out.append(f'Read older reads page 4: {CALLS}')
    ctx.close()
    if errs: out.append(f'page errors: {errs[:3]}')
    return out

# The fight rule (077 D1-D4) on made-up trimmed items, gdFights called directly. Systems come from the page's own stargate table: a line
# A-B-C-D (each the next one's neighbour, none next to the one two along), a neighbour B of A; J1, J2 not in the table (wormholes).
RULE_JS = r"""() => {
  const g = itGraphGet(), nb = (s) => new Set(itNeighbours(s));
  let line = null;
  for(const A of g.ids){
    for(const B of itNeighbours(A)){ for(const C of itNeighbours(B)){ if(C === A || nb(A).has(C)) continue;
      for(const D of itNeighbours(C)){ if(D === B || D === A || nb(B).has(D) || nb(A).has(D)) continue; line = [A, B, C, D]; break; } if(line) break; } if(line) break; }
    if(line) break;
  }
  const J = [31000005, 31000006].filter(s => !g.at.has(s));
  const [A, B, C, D] = line, M = 60000, T0 = Date.UTC(2026, 10, 20, 12);
  let kid = 1;
  const kill = (t, pilots, sys) => ({killmail_id: kid++, killmail_time: new Date(T0 + t * M).toISOString(), solar_system_id: sys, ids: [...pilots].sort((a, b) => a - b),
    mem: pilots.map(p => [p, 1, 1]), victim: {character_id: 900000 + kid}, n: pilots.length + 1});
  const loss = (t, pilot, foes, sys) => ({killmail_id: kid++, killmail_time: new Date(T0 + t * M).toISOString(), solar_system_id: sys, victim: {character_id: pilot},
    attackers: foes.map(f => ({character_id: f}))});
  const gang = (a, n) => Array.from({length: n}, (_, i) => a + i);
  const sh = (fs) => fs.map(f => ({n: f.length, sys: [...new Set(f.map(i => i.k.solar_system_id))], first: f.reduce((a, b) => a.t <= b.t ? a : b).k.solar_system_id}))
    .sort((a, b) => b.n - a.n);
  const run = (k, l) => sh(gdFights(k, l || []));
  const G = gang(100, 5), H = gang(200, 5), R = {line, J};
  R.walk = run([kill(0, G, A), kill(15, G, B), kill(30, G, C), kill(45, G, D)]);
  R.walkFar = R.walk.filter(f => f.sys.some(s => s !== f.first && !nb(f.first).has(s))).length;
  R.brawl = run(Array.from({length: 25}, (_, i) => kill(i * 10, G, A)));
  R.quiet = run([kill(0, G, A), kill(40, G, A)]);
  R.nextDoor = run([kill(0, [300], A), kill(20, [300], B)]);
  R.lossJoin = run([kill(0, G, A)], [loss(10, G[0], [700, 701, 702], A)]);
  R.sameFoes = run([], [loss(0, 400, [700, 701, 702], A), loss(20, 401, [700, 701, 702], A)]);
  R.pass3 = run([kill(0, G, A), kill(5, G, A), kill(10, G, A), kill(2, H, A), kill(7, H, A), kill(12, H, A)]);
  R.pass2 = run([kill(0, G, A), kill(5, G, A), kill(10, G, A), kill(2, H, A), kill(7, H, A)]);
  R.passNb = run([kill(0, G, A), kill(5, G, A), kill(10, G, A), kill(2, H, B), kill(7, H, B), kill(12, H, B)]);
  R.bridge = run([kill(0, G, A), kill(5, G, A), kill(1, H, B), kill(6, H, B), kill(10, [...G, ...H], A)]);
  R.whTwo = J.length === 2 ? run([kill(0, G, J[0]), kill(10, G, J[1])]) : null;
  R.whOne = J.length === 2 ? run([kill(0, G, J[0]), kill(10, G, J[0])]) : null;
  // the worst case: 800 kills and 200 losses in one system, gangs of 20 from a pool of 100, a kill every 30 s
  const K = Array.from({length: 800}, (_, i) => kill(i / 2, gang(1000 + (i * 7) % 80, 20), A));
  const L = Array.from({length: 200}, (_, i) => loss(i * 2, 1000 + (i * 13) % 100, gang(5000 + (i % 10) * 3, 6), A));
  let best = Infinity; for(let r = 0; r < 3; r++){ const t = performance.now(); gdFights(K, L); best = Math.min(best, performance.now() - t); }
  R.ms = best;
  return R;
}"""
def s_rule(b, html, w=1440):
    """The fight rule (077 D1-D4), gdFights on made-up items."""
    out, errs = [], []
    ctx = new_ctx(b, errs); pg = ctx.new_page()
    pg.goto('file://' + html); pg.wait_for_function("() => typeof gdFights === 'function' && typeof itNeighbours === 'function'", timeout=60000)
    R = pg.evaluate(RULE_JS)
    ctx.close()
    if not R.get('line'): return ['no line of 4 systems found in the stargate table']
    n = lambda k: len(R[k]) if R.get(k) is not None else None
    if n('walk') < 2 or R['walkFar']: out.append(f'a roam walking 4 systems: 2+ fights, none past 1 jump of its first system: {R["walk"]}')
    if n('brawl') != 1: out.append(f'a 4-hour brawl in one system, a kill every 10 min: one fight: {R["brawl"]}')
    if n('quiet') != 2: out.append(f'the same gang 40 min apart: two fights: {R["quiet"]}')
    if n('nextDoor') != 1: out.append(f'one pilot\'s 2 kills 20 min apart next door: one fight: {R["nextDoor"]}')
    if n('lossJoin') != 1: out.append(f'a loss joins its pilot\'s fight: {R["lossJoin"]}')
    if n('sameFoes') != 1: out.append(f'losses to the same enemies 20 min apart: one fight: {R["sameFoes"]}')
    if n('pass3') != 1: out.append(f'two fleets in one system at once, 3 kills each: one fight: {R["pass3"]}')
    if n('pass2') != 2: out.append(f'the same with one side at 2 kills: two fights: {R["pass2"]}')
    if n('passNb') != 2: out.append(f'the same in neighbouring systems: two fights: {R["passNb"]}')
    if n('bridge') != 1: out.append(f'a kill linking two nearby fights joins them: {R["bridge"]}')
    if R.get('whTwo') is None: out.append(f'no wormhole system outside the stargate table: {R["J"]}')
    elif n('whTwo') != 2 or n('whOne') != 1: out.append(f'wormholes: two systems two fights, one system one: {R["whTwo"]} {R["whOne"]}')
    if R['ms'] > 150: out.append(f'800 kills and 200 losses in one system: {R["ms"]:.0f} ms (want under 150)')
    print(f'     (rule: line {R["line"]}, worst case {R["ms"]:.1f} ms)')
    if errs: out.append(f'page errors: {errs[:3]}')
    return out

STRIP = "() => { const e = [...document.querySelectorAll('#gdStrip .pd-dim')].find(x => /zKillboard stats/.test(x.textContent)); return e ? [e.textContent, e.title || ''] : null; }"
PAUSED = "() => zkbUnavailableUntil > Date.now()"
def stats_done(pg): pg.wait_for_function("() => gd.facts && gd.facts.zk.state !== 'wait' && gd.facts.zk.state !== 'load'", timeout=120000); pg.wait_for_timeout(200)
def s_stats(b, html):
    """079: the strip's stats asked at /kills/; a failure that isn't a refusal fails alone; a refusal still pauses; the pause holds it back."""
    out, errs = [], []
    ctx = new_ctx(b, errs); pg = ctx.new_page()
    STATS_URLS.clear(); open_link(pg, f'#alliance={ALLY}'); stats_done(pg)
    want = f'https://zkillboard.com/api/stats/allianceID/{ALLY}/kills/'
    if STATS_URLS != [want]: out.append(f'the stats asked once, at /kills/, never the bare address: {STATS_URLS}')
    if pg.evaluate('gd.facts.zk.state') != 'ok' or 'All time' not in pg.inner_text('#gdStrip'): out.append(f'the strip\'s all-time figures: {pg.evaluate("gd.facts.zk")}')
    ctx.close()
    # an answer the browser can't read: ZKB-05 in the strip, no pause, the next group's lists still asked
    ctx = new_ctx(b, errs); ctx.route(re.compile(r'https://zkillboard\.com/api/stats/.*'), lambda rt: rt.abort()); pg = ctx.new_page()
    open_link(pg, f'#alliance={ALLY}'); stats_done(pg)
    st = pg.evaluate(STRIP)
    if not st or st[0] != 'zKillboard stats unavailable (ZKB-05)' or 'no answer the browser could read' not in st[1]: out.append(f'an unreadable stats answer: ZKB-05, why on hover: {st}')
    if pg.evaluate(PAUSED): out.append('an unreadable stats answer started the page\'s pause')
    CALLS.clear(); pg.evaluate(f"() => gdOpen({{kind: 'corporation', id: {CORPS[1]}}}, null)")
    pg.wait_for_function(f"() => gd.g && gd.g.id === {CORPS[1]} && gd.d", timeout=60000)
    if not [c for c in CALLS if c[:3] == ('kills', 'corporationID', CORPS[1])]: out.append(f'after it, the next group\'s lists are asked: {CALLS}')
    ctx.close()
    # D3: a 429 on stats is ZKB-01 and starts the pause; the same group again: its lists from the hour's copy, no stats request sent
    sent = []
    ctx = new_ctx(b, errs); ctx.on('request', lambda rq: sent.append(rq.url) if '/api/stats/' in rq.url else None)
    ctx.route(re.compile(r'https://zkillboard\.com/api/stats/.*'), lambda rt: rt.fulfill(status=429, body='', headers={'access-control-allow-origin': '*'})); pg = ctx.new_page()
    open_link(pg, f'#alliance={ALLY}'); stats_done(pg)
    st = pg.evaluate(STRIP)
    if not st or st[0] != 'zKillboard stats unavailable (ZKB-01)': out.append(f'a 429 on stats: ZKB-01: {st}')
    if not pg.evaluate(PAUSED): out.append('a 429 on stats started no pause (D3)')
    sent.clear(); pg.evaluate(f"() => gdOpen({{kind: 'alliance', id: {ALLY}}}, null)")
    pg.wait_for_function(f"() => gd.g && gd.g.id === {ALLY} && gd.d", timeout=60000); stats_done(pg)
    st = pg.evaluate(STRIP)
    if sent or not st or st[0] != 'zKillboard stats unavailable (ZKB-01)': out.append(f'with the pause running the stats lookup sends nothing: sent {sent}, {st}')
    ctx.close()
    if errs: out.append(f'page errors: {errs[:3]}')
    return out

# ---- 086: one state per dossier (roadmap/group-dossier-state-plan.md D1-D3) ----
SCRATCH = """() => { const w = document.getElementById('tabWh'), s = document.createElement('section'); s.className = 'panel'; s.id = 'gdTPanel';
  s.innerHTML = '<h2 id="gdTTitle"></h2><div class="row"><input type="text" id="gdTName"><button type="button" id="gdTBtn">Analyze</button></div>'
    + '<div class="status" id="gdTStatus"></div><div class="gd-crumb" id="gdTCrumb" hidden></div><div class="gd-strip-w" id="gdTStrip" hidden></div>'
    + '<div class="card pd-card gd-card" id="gdTCard" hidden></div>';
  w.appendChild(s);
  GD_TABS.t = gdDossier({tab: 'wh', ids: {panel: 'gdTPanel', name: 'gdTName', btn: 'gdTBtn', status: 'gdTStatus', title: 'gdTTitle', crumb: 'gdTCrumb',
    strip: 'gdTStrip', card: 'gdTCard'}, keys: {pods: 'tvGdTestPods', fold: 'tvGdTestFold'}, card: 'gdossier', linkOf: null});
  GD_TABS.t.init(); }"""
T = 'GD_TABS.t.gd'
def t_ready(pg, gid): pg.wait_for_function(f"() => {T}.g && {T}.g.id === {gid} && {T}.d && !document.querySelector('#gdTCard').hidden && (!{T}.facts || {T}.facts.zk.state !== 'wait')", timeout=120000)
def g_ready(pg, gid): pg.wait_for_function(f"() => gd.g && gd.g.id === {gid} && gd.d && !document.querySelector('#groupDossier').hidden && (!gd.facts || gd.facts.zk.state !== 'wait')", timeout=120000)

def s_lint(b, html):
    """The state stays inside gdDossier: no gd. elsewhere in the block, no GD_TABS inside it, its elements through gdEl (D1)."""
    out = []
    L = open(html, encoding='utf-8').read().split('\n')
    s0 = next(i for i, l in enumerate(L) if l.startswith('// ==== GROUP ANALYZER'))
    s1 = next(i for i in range(s0, len(L)) if L[i].startswith('// ---- INTEL TABLES'))
    n = next((i for i in range(s0, s1) if L[i].startswith('function gdDossier(cfg){')), None)
    if n is None: return ['no gdDossier(cfg) in the block']
    e = next(i for i in range(n, s1) if L[i] == '}')
    for i in range(s0, s1):
        l = L[i]
        if n <= i <= e:
            if 'GD_TABS' in l: out.append(f'GD_TABS inside the builder, line {i + 1}')
            if "getElementById('" in l and "getElementById('fitAnalyzer" not in l: out.append(f'an element by its id inside the builder (use gdEl), line {i + 1}')
        elif re.search(r'(?<![\w.$])gd\.', l) and not l.startswith('const gd = GD_TABS.group.gd;'): out.append(f'gd. outside the builder, line {i + 1}')
    return out

def s_two(b, html):
    """Two copies: each its own group, read, filters and gen; an ⓘ panel open in one doesn't hold the other; one address; ways in mean the Group tab."""
    out, errs = [], []
    ctx = new_ctx(b, errs); pg = ctx.new_page()
    open_link(pg, f'#corp={CORPS[1]}')
    pg.evaluate(SCRATCH)
    # both read at once (zkbFetch spaces them, so their lookups interleave); a third group in the scratch copy straight after its first
    pg.evaluate(f"() => {{ gdOpen({{kind: 'alliance', id: {ALLY}}}, null); GD_TABS.t.open({{kind: 'corporation', id: {CORPS[0]}}}, null); GD_TABS.t.open({{kind: 'corporation', id: {CORPS[2]}}}, null); }}")
    try: g_ready(pg, ALLY)
    except Exception: out.append('the Group tab\'s read finished while the other copy opened two groups (one gen each)')
    try: t_ready(pg, CORPS[2])
    except Exception: out.append('the scratch copy\'s read finished')
    st = pg.evaluate(f"() => ({{a: gd.g.id, b: {T}.g.id, ad: gd.d && gd.d.F.length, bd: {T}.d && {T}.d.F.length, same: gd === {T}, sd: gd.d === {T}.d,"
                     f" az: gd.facts && gd.facts.zk && gd.facts.zk.state, bz: {T}.facts && {T}.facts.zk && {T}.facts.zk.state}})")
    if st['same'] or st['sd'] or st['a'] != ALLY or st['b'] != CORPS[2] or not st['ad'] or not st['bd'] or st['ad'] == st['bd']: out.append(f'each copy its own group and dossier: {st}')
    if pg.locator('#groupDossier .pd-rw').count() == 0 or pg.locator('#gdTCard .pd-rw').count() == 0: out.append('each card drawn in its own element')
    # 087 (roadmap/tab-links-plan.md): the address follows the tab in front: the scratch copy's (the Wormholes tab) has no link; the Group tab's again
    if pg.evaluate('location.hash') != '': out.append(f'the scratch copy\'s tab in front: no link (it has none): {pg.evaluate("location.hash")}')
    pg.evaluate("() => switchTab('group')")
    if pg.evaluate('location.hash') != f'#alliance={ALLY}': out.append(f'the Group tab in front: its own link again: {pg.evaluate("location.hash")}')
    pg.evaluate("() => switchTab('wh')")
    # filters: the scratch copy's own; an ⓘ panel open in the Group tab doesn't hold the scratch copy's redraw
    if not pg.evaluate("() => { const d = document.querySelector('#groupDossier details.info-pop'); if(d) d.open = true; return !!d; }"): out.append('the Group tab\'s card has its ⓘ panel')
    md = pg.evaluate("() => { const b = document.querySelector('#gdTCard .gd-rail [data-gd-mode]:not([data-gd-mode=\"all\"])'); if(!b) return null; b.click(); return b.dataset.gdMode; }")
    pg.wait_for_timeout(300)
    if not md or pg.evaluate(f"() => [gd.mode, {T}.mode].join()") != f'all,{md}': out.append(f'filters per copy ({md}): {pg.evaluate(f"() => [gd.mode, {T}.mode].join()")}')
    if pg.locator('#gdTCard .it-fchips .it-fc').count() != 1: out.append('the scratch copy redraws while the Group tab\'s ⓘ panel is open')
    if pg.locator('#groupDossier .it-fchips .it-fc').count(): out.append('the Group tab shows no filter chip')
    pg.evaluate("() => { const d = document.querySelector('#groupDossier details.info-pop'); if(d) d.open = false; }")
    # an ⓘ panel open in the scratch copy: its own redraw waits, then comes once it shuts (its own gdRender)
    if not pg.evaluate("() => { const d = document.querySelector('#gdTCard details.info-pop'), x = document.querySelector('#gdTCard .it-fc-x'); if(!d || !x) return false; d.open = true; x.click(); return true; }"): out.append('the scratch copy\'s card has its ⓘ panel and its chip')
    pg.wait_for_timeout(200)
    pg.evaluate("() => { const d = document.querySelector('#gdTCard details.info-pop'); if(d) d.open = false; }")
    pg.wait_for_timeout(1200)
    if pg.locator('#gdTCard .it-fchips .it-fc').count(): out.append('a redraw held by the scratch copy\'s ⓘ panel comes once it shuts')
    # a group name outside both (gdGoBtnHtml): opens in the Group tab, the scratch copy keeps its group
    pg.evaluate(f"() => {{ const d = document.createElement('div'); d.id = 'gdTGo'; d.innerHTML = gdGoBtnHtml('corporation', {CORPS[3]}, 'Mockup Wing D'); document.body.appendChild(d); }}")
    pg.click('#gdTGo button')
    try: g_ready(pg, CORPS[3])
    except Exception: out.append('a data-gd-go press opened its group in the Group tab')
    if not pg.is_visible('#tabGroup') or pg.evaluate(f"{T}.g.id") != CORPS[2]: out.append(f'a way in means the Group tab; the scratch copy keeps {CORPS[2]}: {pg.evaluate(f"{T}.g.id")}')
    ctx.close()
    if errs: out.append(f'page errors: {errs[:3]}')
    return out

def s_fleet_back(b, html):
    """Open in the Fleet tab comes back to the dossier's own tab, also after another kill is picked in the Fleet list (D2)."""
    out, errs = [], []
    ctx = new_ctx(b, errs); pg = ctx.new_page()
    open_link(pg, f'#corp={CORPS[1]}')
    pg.evaluate(SCRATCH)
    pg.evaluate(f"() => GD_TABS.t.open({{kind: 'alliance', id: {ALLY}}}, null)"); t_ready(pg, ALLY)
    for where, card, tab in (('the scratch copy', '#gdTCard', '#tabWh'), ('the Group tab', '#groupDossier', '#tabGroup')):
        if where == 'the Group tab': pg.eval_on_selector('#tabBtnGroup', 'b => b.click()'); pg.evaluate(f"() => gdOpen({{kind: 'alliance', id: {ALLY}}}, null)"); g_ready(pg, ALLY)
        st = 'gd' if where == 'the Group tab' else T
        i1 = pg.evaluate(f"() => {st}.d.F.findIndex(f => f.t0 <= {ms(F1T + 300)} && f.t1 >= {ms(F1T + 300)})")
        pg.evaluate(f"() => document.querySelector('{card} div.gd-frow[data-gd-f=\"{i1}\"]').click()")
        pg.evaluate(f"() => document.querySelector('{card} [data-gd-fleet=\"{i1}\"]').click()")
        pg.wait_for_function("() => typeof fk !== 'undefined' && fk.km && fk.picks && document.querySelector('#tabFleet').style.display === 'block'", timeout=60000)
        sub = pg.text_content('#fleetPanel .fk-sub') or ''
        if "From Mockup Raiders's Group Dossier" not in sub: out.append(f'{where}: the origin line names the group\'s Group Dossier: {sub[:80]!r}')
        k0 = pg.evaluate('fk.killId')
        pg.evaluate("() => { const b = [...document.querySelectorAll('#fleetPanel [data-fk-pick]')].find(x => Number(fk.picks[Number(x.dataset.fkPick)].id) !== fk.killId); b.click(); }")
        pg.wait_for_function(f"() => fk.killId !== {k0} && fk.km", timeout=60000)
        sub = pg.text_content('#fleetPanel .fk-sub') or ''
        if "From Mockup Raiders's Group Dossier" not in sub: out.append(f'{where}: after another kill the origin line still names the group: {sub[:80]!r}')
        pg.evaluate('fkClose()')
        if not pg.is_visible(tab): out.append(f'{where}: Close after another kill comes back to {tab}')
    ctx.close()
    if errs: out.append(f'page errors: {errs[:3]}')
    return out

def s_npc(b, html):
    """104: losses to NPCs left out of every count, by zKillboard's rule; the hover says how many; the trim keeps the flag from every attacker."""
    out, errs = [], []
    ctx = new_ctx(b, errs); pg = ctx.new_page()
    open_link(pg, f'#alliance={ALLY2}')
    d = pg.evaluate("""() => ({nL: gd.d.nLosses, nK: gd.d.nKills, npc: gd.d.nNpc, iskL: gd.d.F.reduce((n, f) => n + f.iskL, 0),
        F: gd.d.F.map(f => [f.kills.length, f.losses.length, f.t0]), hulls: gd.d.hulls.map(h => h.name),
        lost: gd.d.F.flatMap(f => f.losses.map(l => l.pilot)), tip: document.querySelector('#groupDossier .pd-head .ctx').title})""")
    if (d['nK'], d['nL']) != (3, 3): out.append(f'3 kills and 3 losses counted (B, E, G; not C, D, F): {d["nK"]}, {d["nL"]}')
    if sorted(d['lost']) != sorted([W[1], W[4], W[6]]): out.append(f'the losses counted are B (to players), E (a player structure) and G (a player 25th): {d["lost"]}')
    if sorted(f[:2] for f in d['F']) != [[0, 1], [0, 1], [3, 1]]: out.append(f'3 fights: the kills with B only (not C), E alone, G alone; D and F make none: {d["F"]}')
    if d['iskL'] != 360e6: out.append(f'ISK lost from the 3 counted only: {d["iskL"]}')
    if 'Ishtar' in d['hulls'] or 'Gila' in d['hulls']: out.append(f'the Hulls view without the NPC losses\' hulls: {d["hulls"]}')
    if d['npc'] != 3 or ', 3 to NPCs left out.' not in d['tip']: out.append(f'the heading\'s hover: ", 3 to NPCs left out" (D1): {d["npc"]} {d["tip"]!r}')
    tr = pg.evaluate(f"() => {{ const e = zkbPilotMem.get(`${{ZKB}}/losses/allianceID/{ALLY2}/`); return e ? e.data.map(x => [x.victim.character_id, x.zkb.npc, x.attackers.length]) : null; }}")
    want = {W[1]: False, W[2]: True, W[3]: True, W[4]: False, W[5]: True, W[6]: False}
    g20 = pg.evaluate(f"() => {{ const e = zkbPilotMem.get(`${{ZKB}}/losses/allianceID/{ALLY2}/`); const g = e && e.data.find(x => x.victim.character_id === {W[6]}); return g ? [g.attackers.length, g.attackers.some(a => a.character_id), kmNpc(g)] : null; }}")
    if g20 != [20, False, True]: out.append(f'G as kept: 20 attackers, its player not among them, so the rule on what was kept says NPC (zKillboard\'s flag decides): {g20}')
    if not tr or any(want.get(v) is not n for v, n, _ in tr) or not any(v == W[6] and a == 20 for v, _, a in tr):
        out.append(f'the kept losses carry npc (zKillboard\'s, else from every attacker: G\'s player is past the kept 20): {tr}')
    u = pg.evaluate(f"""() => [kmNpcOf({{tl: 1, victim: {{character_id: {W[0]}, corporation_id: {CORP2}}}, attackers: [{{corporation_id: 1000127}}], zkb: {{hash: 'x', totalValue: 1}}}}),
        kmNpcOf({{tl: 1, victim: {{character_id: {W[0]}, corporation_id: {CORP2}}}, attackers: [{{corporation_id: 1000127}}], zkb: {{hash: 'x', totalValue: 1, npc: false}}}}),
        kmNpc({{victim: {{corporation_id: 1000125}}, attackers: [{{character_id: {EN[0]}, corporation_id: 98200001}}]}}),
        kmNpc({{victim: {{character_id: {W[0]}, corporation_id: {CORP2}}}, attackers: [{{character_id: 4000000}}]}}), kmNpc({{victim: {{character_id: {W[0]}}}, attackers: [{{character_id: 3999999, corporation_id: 1999999}}]}})]""")
    if u != [True, False, True, False, True]: out.append(f'the rule: a copy without the flag by the rule, the flag wins, an NPC victim, 4,000,000 a player, 3,999,999 / 1,999,999 not: {u}')
    ctx.close()
    if errs: out.append(f'page errors: {errs[:3]}')
    return out

def s_race(b, html):
    """104 (D3): Count capsules pressed while Read older reads, the name lookups answering out of order: the newest build wins, and an overtaken
    build doesn't draw (no Read older button back while the newer one runs). The numbers are the plain run's: capsules on, every page read."""
    out, errs = [], []
    def wait_n(pg, lst, n, what):
        for _ in range(300):
            if len(lst) >= n: return True
            pg.wait_for_timeout(100)
        out.append(f'{what}: {len(lst)} held, wanted {n}'); return False
    def state(pg): return pg.evaluate("() => ({k: gd.d.nKills, f: gd.d.F.length, stop: gd.d.stop, st: gd.st.stop, pods: gd.pods, older: gd.older, btn: !!document.querySelector('#groupDossier [data-gd-older]:not([disabled])'), tip: document.querySelector('#groupDossier .pd-head .ctx').title})")
    # the plain run: capsules on, Read older
    ctx = new_ctx(b, errs); pg = ctx.new_page(); open_link(pg, f'#alliance={ALLY}')
    pg.click('[data-gd-pods]'); pg.wait_for_function("() => gd.d && gd.pods", timeout=30000); pg.wait_for_timeout(500)
    pg.click('#groupDossier [data-gd-older]'); pg.wait_for_function("() => !gd.older && gd.d.stop === 'all'", timeout=60000); pg.wait_for_timeout(300)
    ref = state(pg); ctx.close()
    if ref['stop'] != 'all' or ref['btn']: out.append(f'the plain run reads every page: {ref}')
    for order in ('capsules answer last', 'Read older overtaken'):
        HELD_P4.clear(); HELD_N.clear(); HOLD['p4'] = True; HOLD['names'] = False
        ctx = new_ctx(b, errs); pg = ctx.new_page(); open_link(pg, f'#alliance={ALLY}')
        pg.click('#groupDossier [data-gd-older]')
        if not wait_n(pg, HELD_P4, 1, f'{order}: page 4'): ctx.close(); continue
        HOLD['names'] = True
        if order == 'capsules answer last':   # the plan's reproduction: capsules during "Reading…", then page 4; the capsule build answers last
            pg.click('[data-gd-pods]'); wait_n(pg, HELD_N, 1, f'{order}: the capsule build\'s names')
            let_go(HELD_P4[0], zkb); wait_n(pg, HELD_N, 2, f'{order}: Read older\'s names')
            let_go(HELD_N[1], esi); pg.wait_for_timeout(800); let_go(HELD_N[0], esi)
        else:   # Read older's build first, then capsules: Read older's answers first, while the capsule build still runs
            let_go(HELD_P4[0], zkb); wait_n(pg, HELD_N, 1, f'{order}: Read older\'s names')
            pg.click('[data-gd-pods]'); wait_n(pg, HELD_N, 2, f'{order}: the capsule build\'s names')
            let_go(HELD_N[0], esi); pg.wait_for_timeout(800)
            mid = state(pg)
            if mid['btn'] or 'stopped at 3 pages' in mid['tip']: out.append(f'{order}: no Read older button or old heading while the newer build runs: {mid}')
            let_go(HELD_N[1], esi)
        HOLD['p4'] = HOLD['names'] = False
        pg.wait_for_function("() => !gd.older && gd.pods", timeout=60000); pg.wait_for_timeout(1500)
        e = state(pg)
        if (e['k'], e['f'], e['stop'], e['st'], e['btn']) != (ref['k'], ref['f'], 'all', 'all', False):
            out.append(f'{order}: the newest build kept, {ref["k"]} kills, {ref["f"]} fights, every page, no Read older: {e}')
        ctx.close()
    if errs: out.append(f'page errors: {errs[:3]}')
    return out

MUTANTS = [
    ('the loss-victim join removed', "gp: new Set([l.victim.character_id]), c: 1,", "gp: new Set(), c: 1,", s_main),
    ('the capsule filter removed', "const count = (k) => (gd.pods || !isPod(k)) && (gd.emptyOn || !isEmpty(k));", "const count = (k) => (true) && (gd.emptyOn || !isEmpty(k));", s_main),
    ('filters not reset on another group', "    gdFiltersReset();\n    tabLinkSet(cfg.tab,", "    tabLinkSet(cfg.tab,", s_corps),   # 086: inside gdDossier; 087: tabLinkSet
    ('whole killmails kept', "trim: kind === 'kills' ? (x) => gdTrimKill(x, g) : pdTrimLoss", "trim: kind === 'kills' ? (x) => Object.assign(gdTrimKill(x, g), {attackers: x.attackers}) : pdTrimLoss", s_main),
    ('the anchor test removed (077 D1)', "const c = open.filter(f => near(f.anchor, it.s) && links(f, it));", "const c = open.filter(f => links(f, it));", s_rule),
    ('the window back to 3 h (077 D1)', "const GD_FIGHT_GAP_MS = 30 * 60 * 1000,", "const GD_FIGHT_GAP_MS = 3 * 3600 * 1000,", s_rule),
    ('the last pass removed (077 D4)', "    let again = fs.length > 1;", "    let again = false;", s_rule),
    ('the last pass without its minimum (077 D4)', "GD_FIGHT_JOIN_MIN = 3;", "GD_FIGHT_JOIN_MIN = 0;", s_rule),
    ('the bare stats address back (079)', "`${ZKB}/stats/${zkbGroupPath(g)}/kills/`", "`${ZKB}/stats/${zkbGroupPath(g)}/`", s_stats),
    ('o.alone ignored (079)', "    if(o.alone) throw Object.assign(", "    if(false) throw Object.assign(", s_stats),
    ('a refusal on stats failing alone (079 D3)', "  if(res.status === 429 || res.status === 420", "  if(!o.alone && res.status === 429 || res.status === 420", s_stats),
    # 086 (D1-D3)
    ('one state shared by every copy (086)', "  const gd = {g: null,", "  const gd = GD_TABS.group ? GD_TABS.group.gd : {g: null,", s_two),
    ('gdRender back to the Group tab\'s ids (086)', "const strip = gdEl('strip'), card = gdEl('card'), crumb = gdEl('crumb');",
     "const strip = document.getElementById('gdStrip'), card = document.getElementById('groupDossier'), crumb = document.getElementById('gdCrumb');", s_two),
    ('the ⓘ wait bound to the Group tab (086)', "return setTimeout(gdRender, 400);", "return setTimeout(GD_TABS.group.render, 400);", s_two),
    ('one gen for every copy (086)', "const gen = ++gd.gen, st = gdEl('status');\n    g = {kind:", "const gen = ++gd.gen, st = gdEl('status'); for(const k in GD_TABS) GD_TABS[k].gd.gen = gen;\n    g = {kind:", s_two),   # 112: gdOpenSys has the same first line
    ('the Fleet tab back to the Group tab whatever the dossier (086 D2)', "{from: 'group', back: cfg.tab, card: cfg.card,", "{from: 'group', back: 'group', card: cfg.card,", s_fleet_back),
    ('the re-pick without its way back (086 D2)', "{from: fk.from, back: fk.back, card: fk.fromCard,", "{from: fk.from, card: fk.fromCard,", s_fleet_back),
    # 104
    ('NPC losses not left out (104)', "const lossesRead = inSpanL.filter(k => !kmNpcOf(k));", "const lossesRead = inSpanL;", s_npc),
    ("the trim drops zKillboard's npc (104)", ", npc: kmNpcOf(x)}};", "}};", s_npc),
    ('any character counts as a player (104 review)', "if(a.character_id > 3999999 || a.corporation_id > 1999999) return false;", "if(a.character_id || a.corporation_id > 1999999) return false;", s_npc),
    ('a pilotless player structure taken for NPCs (104)', "if(a.character_id > 3999999 || a.corporation_id > 1999999) return false;", "if(a.character_id > 3999999) return false;", s_npc),
    ('the overtaken build kept (104 D3)', "    if(gen !== gd.gen) return false;\n    if(mk !== gd.mk) return gd.mkDone === gd.mk;\n    d.old = cut.old;", "    if(gen !== gd.gen) return false;\n    d.old = cut.old;", s_race),
    ('an overtaken Read older still draws (104 review)', "    if(cur) gdRender();   // 104: overtaken by a newer build still running, whose caller draws", "    gdRender();", s_race),
    ('a stray gd. outside the builder (086)', "if(Number(id) > 0) gdOpenLink(", "if(Number(id) > 0 && !gd.fkBusy) gdOpenLink(", s_lint),
]

def run(case, *a):   # a case that stops (a wait that never comes) counts as failed, with the first line of why
    try: return case(*a)
    except Exception as e: return [f'stopped: {str(e).splitlines()[0][:160]}']

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in (1440, 390):
            r = run(s_main, b, HTML, w); check(not r, f'[{w}] the alliance by link: read, trim, fights, capsules, filters, a fight' + (f': {r}' if r else ''))
        r = run(s_rule, b, HTML); check(not r, 'the fight rule: one place, one burst (077)' + (f': {r}' if r else ''))
        r = run(s_handoffs, b, HTML); check(not r, 'handoffs: Fit ›, a pilot, Open in the Fleet tab and back' + (f': {r}' if r else ''))
        r = run(s_corps, b, HTML); check(not r, 'corporations, the crumb, #corp=, search, Hulls view, Read older' + (f': {r}' if r else ''))
        r = run(s_stats, b, HTML); check(not r, 'the strip\'s stats: /kills/, a failure fails alone, a refusal still pauses (079)' + (f': {r}' if r else ''))
        if '// ==== GROUP ANALYZER' in open(HTML, encoding='utf-8').read():   # a lint of the source's text: the served copy has no comments to find it by (114)
            r = s_lint(b, HTML); check(not r, 'the state stays inside gdDossier (086 D1)' + (f': {r}' if r else ''))
        r = run(s_two, b, HTML); check(not r, 'two copies: own group, read, filters, gen and ⓘ wait; one address; ways in mean the Group tab (086)' + (f': {r}' if r else ''))
        r = run(s_fleet_back, b, HTML); check(not r, 'Open in the Fleet tab comes back to the dossier\'s tab, after a re-pick too (086 D2)' + (f': {r}' if r else ''))
        r = run(s_npc, b, HTML); check(not r, 'losses to NPCs left out by zKillboard\'s rule, the hover\'s count, the flag kept (104)' + (f': {r}' if r else ''))
        r = run(s_race, b, HTML); check(not r, 'Count capsules during Read older: the newest build wins, an overtaken one doesn\'t draw (104)' + (f': {r}' if r else ''))
        if not NO_MUT:
            src = open(HTML, encoding='utf-8').read()
            for name, old, new, case in MUTANTS:
                if src.count(old) != 1: check(False, f'mutant "{name}": its text is in the page once ({src.count(old)})'); continue
                d = tempfile.mkdtemp(); f = os.path.join(d, 'index.html')
                open(f, 'w', encoding='utf-8').write(src.replace(old, new))
                globals()['HTML'] = f
                r = run(case, b, f, 1440) if case in (s_main, s_rule) else (case(b, f) if case is s_lint else run(case, b, f))
                check(bool(r), f'mutant caught: {name}' + (f' ({r[0][:90]})' if r else ''))
            globals()['HTML'] = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(HERE, '..', '..', 'index.html')))
        b.close()
    print(f'FAILURES: {fails}')
    sys.exit(1 if fails else 0)
