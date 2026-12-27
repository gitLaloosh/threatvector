"""The Drifter mockup (roadmap/sites-drifter-plan.md): edits a copy of the real page in place, as the build would, with the new data inline.
    PYFA_SRC=<Pyfa> python3 -I patch.py <repo> <out.html>      then: python3 -I <repo>/tools/csp_hash.py --write <out.html>   (made against main 792d0ef)"""
import sys, os, json
R, out = os.path.abspath(sys.argv[1]), sys.argv[2]
sys.path.insert(0, os.path.join(R, 'tools'))
import gen_wh_sites as G, pyfa_sde as S
h = open(os.path.join(R, 'index.html'), encoding='utf-8').read()
def sub(a, b, n=1):
    global h
    assert h.count(a) == n, (h.count(a), a[:110]); h = h.replace(a, b)
# ---- the data: the three ships, one escalation wave, the Drifter on the C5/C6 combat sites
D = json.load(open(os.path.join(R, 'data', 'wh-sites.json'), encoding='utf-8'))
def drifter(name):
    a = S.A(name); t = S.T(name); per = a.get('damageMultiplier', 1) / (a['speed'] / 1000); rs = lambda p: [round(a.get(p + x + 'DamageResonance', 1), 3) for x in ('Em', 'Thermal', 'Kinetic', 'Explosive')]
    L = [[int(a['shieldCapacity']), rs('shield')], [int(a['armorHP']), rs('armor')], [int(a['hp']), [1, 1, 1, 1]]]
    dt = [round(per * a[k]) for k in G.DMG]
    return {'n': name, 'c': 'b', 'id': int(t), 'dps': round(per * sum(a[k] for k in G.DMG)), 'dt': dt, 'ehp': round(sum(x[0] / (sum(x[1]) / 4) for x in L)), 'arm': round(sum(L[1][1]) / 4, 3), 'rep': 0, 'rr': 0,
            'neut': round(a['energyNeutralizerAmount'] / (a['behaviorEnergyNeutralizerDuration'] / 1000)), 'web': -int(a['speedFactor']), 'scr': 2, 'sig': int(a['signatureRadius']), 'v': int(a['maxVelocity']),
            'orb': int(a['entityFlyRange'] / 1000), 'rng': int(a['maxRange'] / 1000), 'L': L, 'rech': a['shieldRechargeRate'] / 1000,
            'a': [S.types[t]['radius'], a['entityCruiseSpeed'], a['entityFlyRange'], [a[k] for k in ('maxRange', 'falloff', 'trackingSpeed', 'optimalSigRadius')], None, a['modifyTargetSpeedRange']],
            'na': a['energyNeutralizerAmount'], 'nc': int(a['behaviorEnergyNeutralizerDuration'])}
av = G.ship_stats('Upgraded Avenger'); av['rep'] = round(S.A('Upgraded Avenger')['entityArmorRepairAmountPerSecond'])
n0 = len(D['ships']); D['ships'] += [drifter('Drifter Recon Battleship'), drifter('Drifter Response Battleship'), av]
for s in D['sites']:
    if s['esc'] or s['n'] == 'Strange Energy Readings': k = 3 if s['c'] == 5 else 4; s['esc'] = [[[k, k, n0 + 2, 0]]]
    if s['n'] == 'Strange Energy Readings': s['note'] = ''
    if s['c'] >= 5 and s['k'] == 'a': s['dr'] = [n0, n0 + 1]
sub("    const r = await fetch(WH_CS_URL); if(!r.ok) throw new Error(String(r.status));\n    const d = await r.json();", "    const d = WH_CS_MOCK;   // mockup only")
# ---- the core
sub("const base = {layer: r.layer, rate: r.rate, name: r.name, qty: r.qty};", "const base = {layer: r.layer, rate: r.rate, name: r.name, qty: r.qty, moduleId: r.moduleId};")
sub("return s.dt.map((x, i) => x * (i < 2 ? gun : mis));", "return s.dt.map((x, i) => x * (i < 2 || !m ? gun : mis));")
sub("    : l.map(o => [npcEff(npcHit(you, me, s, sets.map((x, j) => j === g ? o : null)), s.L[1][1]), o])", "    : l.map(o => { const t = npcHit(you, me, s, sets.map((x, j) => j === g ? o : null)); return [s.L[0][0] > 0 ? 1 / npcSum(s.L.map(([hp, r]) => hp / Math.max(1e-9, npcEff(t, r)))) : npcEff(t, s.L[1][1]), o]; })")
sub("      const k = lay(x); let d = raw[i];\n", """      const k = lay(x); let d = raw[i];
      if(k === 0 && x.s.rech){   // a shield that recharges, a twentieth of it at a time
        const T = x.s.L[0][0], h = x.hp[0] / T, q = Math.ceil(h * 20 - 1e-9), mid = (q - 0.5) / 20; d -= 10 * T / x.s.rech * (Math.sqrt(mid) - mid);
        if(d > 1e-9) dt = Math.min(dt, (h - (q - 1) / 20) * T / d); else d = 0;
        return d;
      }
""")
sub("// ---- the guide's side (whFc*)", """// the optional Drifter: one wave of its own from a full tank and capacitor; a capacitor that runs dry stops a fit that needs it (guns, hardeners, repairers)
function npcDrifter(you, s){
  const need = !!you.si && you.si.best.some(d => d[1] > 0), L = you.cands ? you.cands.groups.map(g => g.options) : [], one = npcOneOff(you);
  return npcAmmo((sets) => {
    const r = npcRunWave(you, one, [s], you.si ? you.si.capacity : 0, sets, {hold: false, z: 0});
    if(need && r.capEmpty !== null && (r.dead === undefined || r.capEmpty < r.dead)) Object.assign(r, {dry: true, dead: r.capEmpty});
    return r;
  }, L).r;
}
// ---- the guide's side (whFc*)""")
CAP = sorted(int(g) for g, v in S.groups.items() if S._en(v['groupName']) in ('Dreadnought', 'Lancer Dreadnought', 'Carrier', 'Supercarrier', 'Force Auxiliary', 'Titan') and v['categoryID'] == 6)
assert len(CAP) == 6, CAP
sub("  g.csDrugs = names; g.csCands", f"  g.csCap = {CAP}.includes((await getType(own.shipTypeId)).group_id);\n  g.csDrugs = names; g.csCands")
# ---- the guide
sub("// D4: one verdict by the first wave", """function whFcDrShip(s){ return whCsShip(s.dr[whCs.fitF.csCap ? 1 : 0]); }
function whFcDrRun(s){ const you = whFcYou(), x = whFcDrShip(s); if(!you.dr) you.dr = new Map(); if(!you.dr.has(x.id)) you.dr.set(x.id, npcDrifter(you, x)); return you.dr.get(x.id); }
function whFcDrTxt(s){
  const r = whFcDrRun(s), you = whFcYou(), x = whFcDrShip(s);
  if(r.dry) return `don’t attack the relay: your capacitor runs dry at ${ttkClock(r.capEmpty)}`;
  if(r.dead !== undefined) return `don’t attack the relay: you break at ${ttkClock(r.dead)}`;
  if(r.stuck) return r.bare ? `you barely hit it at ${x.orb} km` : 'you can’t kill it: too little damage for its HP and its shield recharge';
  const t = `about ${Math.max(1, Math.round(r.clear / 60))} min of shooting`;
  return (r.oneOff ? `holds with one repairer off for its neuts (${whFcLowTxt(r.low)})` : `holds (${whFcLowTxt(r.low)})`) + ` · ${t}` + (r.capNone ? '' : ` · capacitor lowest ${whFcCapPct(r, you)}%`);
}
function whFcDrHtml(s){   // its own answer, whether or not the fit holds the site alone (the owner: "separate from whether the fit holds the site")
  if(!s.dr) return '';
  return `<p class="wh-cs-p" data-wh-cs-dr><b>Optional, the Drifter:</b> ${npcLinkHtml(`${whFcDrShip(s).n}: ${whFcDrTxt(s)}.`, [whFcDrShip(s)])}</p>`;
}
// D4: one verdict by the first wave""")
sub("whFcNames(R.filter(r => r.stuck).map(r => r.stuck)))}</p>${whFcBringSiteHtml(R)}", "whFcNames(R.filter(r => r.stuck).map(r => r.stuck)))}</p>${whFcDrHtml(s)}${whFcBringSiteHtml(R)}")
sub("  const esc = s.esc.length ? `, plus ${s.esc.length} capital escalations` : '';", "  const esc = (s.dr ? ', then an optional Drifter' : '') + (s.esc.length ? '; more Sleepers if you bring a capital' : '');")
sub("const ships = s.w.concat(s.esc).flat().map(([, , i]) => whCsShip(i)); return li", "const ships = s.w.concat(s.esc).flat().map(([, , i]) => whCsShip(i)).concat((s.dr || []).map(whCsShip)); return li")
a = h.index("  if(s.esc.length) li.push(`Leave capitals home"); b = h.index('\n', a)
h = h[:a] + """  if(s.dr) li.push(whCsDrTxt(s));
  if(s.esc.length) li.push(whCsEscTxt(s));""" + h[b:]
sub("function whCsHowHtml(s, F){", """function whCsDrTxt(s){
  const [a, b] = s.dr.map(whCsShip), f = (x) => `${whCsNum(x.dps)} DPS, ${whCsK(x.ehp)} HP, neuts ${x.neut} GJ/s`;
  return `Optional: when the last wave is dead, a Decloaked Transmission Relay appears. Attack it and a ${a.n} comes (${f(a)}). Its scram reaches 100 km: you can’t warp off. If a capital has the site escalated, it’s the ${b.n} (${f(b)}).`;
}
function whCsEscTxt(s){
  const w = `${s.esc[0][0][1]}× ${whCsShip(s.esc[0][0][2]).n} (as players report)`;
  return s.k === 'a' ? `Leave capitals home unless you want more. One within 100 km of the warp-in before wave 2 spawns escalates the site: ${w}. Once wave 2 is there, it ends when no capital is within 100 km. A Rorqual doesn’t count.`
    : `Leave capitals home unless you want more. The first time one is within 100 km of the warp-in it brings ${w}, once per site. They leave when no capital is within 100 km. A Rorqual doesn’t count.`;
}
function whCsDrRowHtml(i, k){ const x = whCsShip(i); return `<li>${npcGoHtml(x.id, x.n)} <span>${escapeHtml(`${k ? 'site escalated by a capital' : 'no capital'} · ${whCsNum(x.dps)} DPS · ${whCsK(x.ehp)} HP`)}</span>${whCsTagsHtml(x)}</li>`; }
function whCsDrBlockHtml(s, R){
  if(!s.dr) return '';
  const t = R ? `You: ${whFcDrTxt(s)}` : '', no = R && whFcBad(whFcDrRun(s));
  return `<div class="wh-cs-w" data-wh-cs-drb><div class="wh-cs-wh">Optional: the Drifter<span>one of these, if you attack the relay</span></div>${t ? `<div class="${escapeHtml(no ? 'wh-cs-yw bad' : 'wh-cs-yw')}">${escapeHtml(t)}</div>` : ''}<ul class="wh-cs-ol">${s.dr.map(whCsDrRowHtml).join('')}</ul><span class="wh-note">Players report it leaves when its armor gets low, unless you hold it: 4 points of warp scramble.</span></div>`;
}
function whCsHowHtml(s, F){""")
sub("  s.esc.forEach((w, k) => out.push(whCsWaveHtml(w, k, F, `${k ? '2nd' : '1st'} capital escalation`, true)));", "  out.push(whCsDrBlockHtml(s, R));\n  s.esc.forEach((w, k) => out.push(whCsWaveHtml(w, k, F, 'Capital escalation', true)));")
# ---- info text (the cap: 210 words)
sub("Ships and triggers come from players (EVE University wiki), not CCP, so they can be out of date.", "Ships, triggers and how many a capital brings come from players (EVE University wiki), not CCP, so they can be out of date.")
sub("Shield and armor start full each wave; the capacitor carries over, without your propulsion module.", "Shield and armor start full each wave; the capacitor carries over, without your propulsion module. The Drifter is separate: full tank, full capacitor.")
sub("Each wormhole class’s combat, data, relic and gas sites: what spawns, what it takes and how to run it. Opens on the class of the system in focus.", "Each wormhole class’s sites: what spawns, what it takes, how to run it. Opens on the class of the system in focus.")
# ---- made-up My Fits (mockup only)
P = "[Paladin, %s]\nCore X-Type Large Armor Repairer\nCore X-Type Large Armor Repairer\nDamage Control II\nImperial Navy Multispectrum Energized Membrane\nImperial Navy Heat Sink\nImperial Navy Heat Sink\nImperial Navy Heat Sink\n\n%s\n\nMega Pulse Laser II\nMega Pulse Laser II\nMega Pulse Laser II\nMega Pulse Laser II\nBastion Module I\nImperial Navy Large EMP Smartbomb\nImperial Navy Large EMP Smartbomb\nHeavy Energy Nosferatu II\n\nLarge Capacitor Control Circuit II\nLarge Capacitor Control Circuit II\n\n\n\nConflagration L x8\nImperial Navy Multifrequency L x4\nScorch L x8\n"
FITS = [('mpal', P % ('made-up, 3 batteries', 'Republic Fleet Large Cap Battery\n' * 3 + 'True Sansha Cap Recharger'), 'Paladin', 'made-up, 3 batteries'),
        ('mpal2', P % ('made-up, no battery', 'True Sansha Cap Recharger\n' * 3 + 'True Sansha Cap Recharger'), 'Paladin', 'made-up, no battery'),
        ('mrev', "[Revelation, made-up dread]\nCapital Armor Repairer II\nCapital Armor Repairer II\nDamage Control II\nMultispectrum Energized Membrane II\nMultispectrum Energized Membrane II\nHeat Sink II\nHeat Sink II\n\nCapital Cap Battery II\nCap Recharger II\nCap Recharger II\nCap Recharger II\n\nDual Giga Pulse Laser II, Scorch XL\nDual Giga Pulse Laser II, Scorch XL\nDual Giga Pulse Laser II, Scorch XL\nSiege Module II\n\nCapital Capacitor Control Circuit I\nCapital Capacitor Control Circuit I\n", 'Revelation', 'made-up dread')]
seed = json.dumps({'v': 2, 'inUse': 'mpal', 'use': False, 'fits': [{'v': 1, 'id': i, 'eft': e, 'shipName': s, 'fitName': f, 'shipTypeId': int(S.T(s)), 'usedAt': f'2026-12-2{9 - k}T08:00:00Z', 'savedAt': '2026-12-20T08:00:00Z'} for k, (i, e, s, f) in enumerate(FITS)]})
M = "const MY_SHIP_KEY = 'dscanMyShip';"
sub(M, "try{ if(!localStorage.getItem('dscanMyShips')) localStorage.setItem('dscanMyShips', " + json.dumps(seed) + "); }catch(e){}   // mockup only\n" + M)
sub('// ==== combat sites guide end ====\n', '// ==== combat sites guide end ====\nconst WH_CS_MOCK = ' + json.dumps(D, separators=(',', ':'), ensure_ascii=False) + ';   // mockup only\n')
open(out, 'w', encoding='utf-8', newline='\n').write(h); print(out, len(h), 'data', len(json.dumps(D, separators=(',', ':'), ensure_ascii=False).encode()))
