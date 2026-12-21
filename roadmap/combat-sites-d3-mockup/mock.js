// ---- MOCKUP (build after 116): signature, speed and range both ways, the kill order for your fit, ammo per wave, cargo drugs. Later function
// declarations replace the page's own of the same name; the build writes them in place. No new formula: pyfaApplicationMult, dmgTypedPoint, pyfaProjectedPoint.
const WH_CS_ORD_KEY = 'tvWhCsOrder', NPC_ANG = [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330], NPC_TOWER_M = 30000, NPC_GAIN = 0.9, NPC_LONG = 3600, NPC_BARE = 0.25, NPC_RELOAD_ATTR = 1795;
const npcZero = () => ({em: 0, therm: 0, kin: 0, exp: 0}), npcSum = (o) => DMG.reduce((s, d) => s + o[d], 0), npcEff = (o, res) => DMG.reduce((a, d, i) => a + o[d] * res[i], 0);
function npcMemo(you, k, fn){ const m = you.memo || (you.memo = new Map()); if(!m.has(k)) m.set(k, fn()); return m.get(k); }
// your speed and signature under the living Sleepers' webs and scrams (an afterburner on, an MWD off; Bastion and siege read as still by themselves)
function npcMe(you, alive){
  const webs = alive.filter(s => s.A.web && s.A.orb <= s.A.web[1]).map(s => s.A.web[0]).sort((a, b) => a - b), scr = alive.some(s => s.scr === 2), k = `me|${webs.join()}|${scr}`;
  return npcMemo(you, k, () => {
    const pt = you.est.projectedTarget, me = dmgTargetObj(pt, you.prop === 'afterburner', 1), top = pyfaTargetValue(me, 'maxVelocity', null, false);
    const webMods = webs.map(boost => ({boost, optimal: 1e9, falloff: 0, stackingGroup: 'default', resAttrID: PROJ_TARGET_ATTRS.stasisWebifierResistance}));
    const q = pyfaProjectedPoint({radius: 0, lockRange: 1e9, projected: Object.assign({}, DMG_EMPTY_PROJECTED, {webMods, scramRange: scr ? 1e9 : null})}, me, {distance: 0, tgtSpeed: top});
    return {k, speed: q.tgtSpeed, sig: q.tgtSigRadius, radius: pt.radius};
  });
}
// what one Sleeper lands on you from its own orbit, averaged over every direction you can fly
function npcLands(you, me, s){
  return npcMemo(you, `in|${me.k}|${s.id}`, () => {
    const a = s.A, w = [], o = npcZero(), angs = me.speed > 0 ? NPC_ANG : [0];
    if(s.dt[0] + s.dt[1] > 0) w.push({kind: 'turret', typeDps: {em: s.dt[0], therm: s.dt[1], kin: 0, exp: 0}, optimal: a.t[0], falloff: a.t[1], tracking: a.t[2], optimalSigRadius: a.t[3]});
    if(a.m && s.dt[2] + s.dt[3] > 0) w.push({kind: 'missile', typeDps: {em: 0, therm: 0, kin: s.dt[2], exp: s.dt[3]}, missileMaxRangeData: [a.m[0], a.m[0], 0], aoeCloudSize: a.m[1], aoeVelocity: a.m[2], aoeDamageReductionFactor: a.m[3]});
    for(const x of w){
      const m = angs.reduce((t, g) => t + pyfaApplicationMult(x, {distance: a.orb || NPC_TOWER_M, atkSpeed: a.cv, atkAngle: 90, atkRadius: a.r, tgtSpeed: me.speed, tgtAngle: g, tgtRadius: me.radius, tgtSigRadius: me.sig, ignoreLockRange: true, lockRange: 1e9}), 0) / angs.length;
      for(const d of DMG) o[d] += x.typeDps[d] * m;
    }
    return o;
  });
}
function npcIncAt(you, alive){ const me = npcMe(you, alive), o = npcZero(); for(const s of alive){ const x = npcLands(you, me, s); for(const d of DMG) o[d] += x[d]; } return o; }
// your guns and drones on one Sleeper with `pick` (an option per weapon group; null: that group is reloading); closer than its orbit when you're faster than it
function npcHit(you, me, s, pick, gunsOnly){
  const G = you.cands ? you.cands.groups : [], k = `out|${me.k}|${s.id}|${pick.map(o => o ? o.chargeTypeId : 0).join()}|${gunsOnly ? 1 : 0}`;
  return npcMemo(you, k, () => {
    const app0 = you.est.application, ids = new Set(G.map(g => g.weaponTypeId));
    const app = Object.assign({}, app0, {projected: app0.projected || DMG_EMPTY_PROJECTED, drones: gunsOnly ? [] : app0.drones, fighters: gunsOnly ? [] : app0.fighters,
      weapons: app0.weapons.filter(w => w.kind !== 'smartbomb' && !(ids.has(w.weaponTypeId) && G.some((g, i) => g.weaponTypeId === w.weaponTypeId && g.options.length))).concat(pick.filter(Boolean).map(o => o.aw))});
    const t = {isFit: false, maxVelocity: s.A.cv, signatureRadius: s.sig, radius: s.A.r}, at = (d) => dmgTypedPoint(app, t, {d, ySpeed: s.A.cv, yAngle: 90, tSpeed: 0, tAngle: 0});
    const far = s.A.orb || NPC_TOWER_M; let b = at(far);
    if(me.speed > s.A.cv) for(let n = 1; n <= 24; n++){ const x = at(far * n / 25); if(x.dps > b.dps * 1.02) b = x; }
    return b.typed;
  });
}
function npcPick(you, me, s, sets){   // per weapon group, the option that hurts this Sleeper's armour most
  return npcMemo(you, `pick|${me.k}|${s.id}|${sets.map(l => l.map(o => o.chargeTypeId).join('+')).join()}`, () => sets.map((l, gi) => l.length < 2 ? l[0] || null
    : l.map(o => [npcEff(npcHit(you, me, s, sets.map((_, j) => j === gi ? o : null)), s.L[1][1]), o]).sort((a, b) => b[0] - a[0])[0][1]));
}
function npcBombs(you){
  return npcMemo(you, 'bombs', () => { const o = npcZero(); let reach = 0, n = 0; for(const w of you.est.application.weapons) if(w.kind === 'smartbomb'){ n++; reach = Math.max(reach, w.maxRange); for(const d of DMG) o[d] += (w.typeDps || {})[d] || 0; } return {o, reach, n}; });
}
const npcNear = (you, s) => npcBombs(you).n > 0 && s.A.orb > 0 && s.A.orb <= npcBombs(you).reach;
// the kills, event by event: guns and drones on the first ship out of smartbomb reach, bombs on every ship in reach at once, remote repairs shared by the
// damaged ships. hold: bombs wait until every ship out of their reach is dead (they'd kill the trigger)
function npcFight(you, ships, sets, hold){
  const B = npcBombs(you), S = ships.map(s => ({s, hp: s.L.map(l => l[0]), near: npcNear(you, s), dead: null})), seg = []; let t = 0, cur = null, last = null, busy = 0, busyG = null, b0 = null, b1 = 0, stuck = null;
  for(let guard = 0; guard < 4000; guard++){
    const alive = S.filter(x => x.dead === null); if(!alive.length) break;
    if(!cur || cur.alive.length !== alive.length){ cur = {t, t1: t, alive: alive.map(x => x.s)}; seg.push(cur); }
    const me = npcMe(you, cur.alive), tgt = alive.find(x => !x.near) || alive[0], bomb = B.n > 0 && (!hold || alive.every(x => x.near)), pick = npcPick(you, me, tgt.s, sets);
    if(last && t >= busy){ const ch = pick.map((o, i) => o !== last[i] && you.reload[i] > 0.1); if(ch.some(Boolean)){ busy = t + Math.max(...you.reload.filter((_, i) => ch[i])); busyG = ch; } }
    last = pick;
    const gun = npcHit(you, me, tgt.s, t < busy ? pick.map((o, i) => busyG[i] ? null : o) : pick);
    const lay = (x) => x.hp.findIndex(h => h > 0), raw = alive.map(x => { const r = x.s.L[lay(x)][1]; return (x === tgt ? npcEff(gun, r) : 0) + (x.near && bomb ? npcEff(B.o, r) : 0); });
    const hurt = alive.map((x, i) => lay(x) === 1 && (raw[i] > 0 || x.hp[1] < x.s.L[1][0] - 1e-6));
    let dt = t < busy ? busy - t : Infinity, net = [];
    alive.forEach((x, i) => {
      const k = lay(x); let d = raw[i];
      if(k === 1){ d -= x.s.rep; if(hurt[i]) alive.forEach((y, j) => { if(j !== i && y.s.rr) d -= y.s.rr / Math.max(1, hurt.filter((h, n) => h && n !== j).length); }); }
      if(d < 0 && (k !== 1 || x.hp[1] >= x.s.L[1][0] - 1e-6)) d = 0;
      net.push(d); if(d > 1e-9) dt = Math.min(dt, x.hp[k] / d); else if(d < -1e-9) dt = Math.min(dt, (x.s.L[1][0] - x.hp[1]) / -d);
    });
    if(bomb && b0 === null) b0 = t;
    if(dt === Infinity || t + dt > NPC_LONG){ stuck = tgt.s; cur.t1 = t + NPC_STUCK_LOOK; break; }
    alive.forEach((x, i) => { const k = lay(x); x.hp[k] = Math.min(x.s.L[k][0], x.hp[k] - net[i] * dt); if(x.hp[k] < 1e-6) x.hp[k] = 0; });
    t += dt; cur.t1 = t; for(const x of alive) if(x.hp.every(h => h <= 0)){ x.dead = t; if(x.near) b1 = t; }
  }
  return {seg, S, stuck, end: seg.length ? seg[seg.length - 1].t1 : 0, bomb: b0 === null ? 0 : Math.max(0, (b1 || t) - b0)};
}
function npcWave(you, ships, cap, sets, hold){
  const F = npcFight(you, ships, sets, hold), drains = [], def = you.def;
  for(const x of F.S) if(x.s.na && x.s.nc) drains.push([x.s.nc, x.s.na * you.ewr, Math.max(1, Math.ceil((x.dead === null ? F.end : x.dead) * 1000 / x.s.nc - 1e-9)), true, NPC_NEUT_RELOAD_MS, false]);
  const sm = you.est.capacitor && you.est.capacitor.simInputs;
  if(F.bomb && sm && sm.bestWho) sm.bestWho.forEach((w, i) => { if(w.grp === 'Smart Bomb') drains.push([sm.best[i][0], sm.best[i][1], Math.ceil(F.bomb * 1000 / sm.best[i][0]), true, NPC_NEUT_RELOAD_MS, false]); });
  const c = npcCapRun(you.si, drains, cap, F.end), capSec = c.empty === null ? Infinity : c.empty, st = {k: 0, hp: def.layers.map(l => l.hp), t0: def.layers.map(() => 0), low: [0, 1]};
  const r = {low: st.low, cap: c.empty === null ? c.end : 0, capLow: c.low, capEmpty: c.empty, scram: ships.some(x => x.scr === 2), capNone: !!c.none, lands: npcSum(npcIncAt(you, ships)), raw: npcSum(npcInc(ships)), kills: F.S.filter(x => x.dead !== null).length, end: F.stuck ? 1e6 - F.S.filter(x => x.dead !== null).length : F.end};
  for(let i = 0; i < F.seg.length; i++){ const g = F.seg[i], dead = npcTankRun(def, st, npcIncAt(you, g.alive), g.t, g.t1, capSec); r.low = st.low; if(dead !== null) return Object.assign(r, {dead, at: i}); }
  return F.stuck ? Object.assign(r, {stuck: F.stuck, bare: npcBare(you, F.stuck, sets)}) : Object.assign(r, {clear: F.end});
}
// a quarter or less of your guns and launchers lands on it, whatever they load from `sets`
function npcBare(you, s, sets){
  const G = you.cands ? you.cands.groups : [], raw = G.reduce((a, g) => a + Math.max(0, ...g.options.map(o => npcSum(o.aw.typeDps || npcZero()))), 0), me = npcMe(you, [s]);
  return raw > 0 && npcSum(npcHit(you, me, s, npcPick(you, me, s, sets), true)) < raw * NPC_BARE;
}
// a wave's result: holds (the shorter the better) before can't finish before breaks
function npcRank(r){ return r.dead !== undefined ? [2, -r.dead, r.end] : r.stuck ? [1, -r.kills, 0] : [0, r.clear, 0]; }   // the last: when nothing else tells two apart, the shorter fight
function npcLess(a, b){ const x = npcRank(a), y = npcRank(b); return x[0] < y[0] || (x[0] === y[0] && (x[1] < y[1] - 0.5 || (Math.abs(x[1] - y[1]) <= 0.5 && x[2] < y[2] - 0.5))); }
function npcWorth(a, b){ const x = npcRank(a), y = npcRank(b); return x[0] < y[0] || (x[0] === 0 && y[0] === 0 && x[1] < y[1] * NPC_GAIN); }   // changes the verdict, or over 10% sooner
function npcRunWave(you, one, ships, cap, sets, hold){   // a wave whose capacitor runs dry is tried once more with one repairer off (D11)
  const r = npcWave(you, ships, cap, sets, hold);
  if(r.capEmpty !== null && one){ const r2 = npcWave(one, ships, cap, sets, hold); if(r2.dead === undefined && !r2.stuck && r2.capEmpty === null) return Object.assign(r2, {oneOff: one.off}); }
  return r;
}
// one ammo a wave; a second only when it's worth it (npcWorth), each Sleeper then takes the better of the two; the reload is counted
function npcAmmo(run, sets){
  let S = sets.slice(), best = null;
  sets.forEach((L, g) => {
    if(L.length < 2){ if(!best) best = run(S); return; }
    const go = (l) => { const T = S.slice(); T[g] = l; return {T, r: run(T)}; };
    let a = null; for(const o of L){ const x = go([o]); if(!a || npcLess(x.r, a.r)) a = x; }
    let p = null; for(let i = 0; i < L.length; i++) for(let j = i + 1; j < L.length; j++){ const x = go([L[i], L[j]]); if(!p || npcLess(x.r, p.r)) p = x; }
    const w = p && npcWorth(p.r, a.r) ? p : a; S = w.T; best = w.r;
  });
  return {sets: S, r: best || run(S)};
}
function npcPerms(a){ return a.length < 2 ? [a] : a.flatMap((x, i) => npcPerms([...a.slice(0, i), ...a.slice(i + 1)]).map(p => [x, ...p])); }
function npcRows(rows){ const o = []; for(const [lo, hi, i, tr] of rows){ const l = o[o.length - 1]; if(l && l[2] === i && !l[3]) o[o.length - 1] = [l[0] + lo, l[1] + hi, i, tr]; else o.push([lo, hi, i, tr]); } return o; }
// every order of the wave's lines: scramblers first, one trigger last (every trigger last where players report an early spawn, or where your bombs reach it)
function npcOrders(you, w, rand, whole, ship){
  const std = whCsOrder(w), trg = rand ? [] : std.filter(l => l[3]), rest = rand ? std : std.filter(l => !l[3]), keep = whole || trg.some(l => npcNear(you, ship(l[2])));
  const A = rest.concat(keep ? [] : trg.filter(l => l[1] > 1).map(l => [Math.max(0, l[0] - 1), l[1] - 1, l[2], 0])), Z = keep ? trg : trg.map(l => [1, 1, l[2], l[3]]);
  const ok = (p) => { let seen = false; for(const l of p){ if(!ship(l[2]).scr) seen = true; else if(seen) return false; } return true; };
  return {std, all: npcPerms(A).filter(ok).map(p => npcRows([...p, ...Z]))};
}
function npcSite(you, s, ship, mode){
  let cap = you.si ? you.si.capacity : 0; const one = npcOneOff(you), L = you.cands ? you.cands.groups.map(g => g.options) : [];
  if(one) one.memo = you.memo || (you.memo = new Map());
  return s.w.map((w, k) => {
    const list = (rows) => rows.flatMap(([, hi, i]) => Array(hi).fill(ship(i))), O = npcOrders(you, w, s.rand, (s.whole || []).includes(k), ship);
    const hold = !s.rand && w.some(l => l[3] && npcNear(you, ship(l[2]))) && w.some(l => !npcNear(you, ship(l[2])));
    const plan = (rows) => { const S = list(rows), x = npcAmmo((sets) => npcRunWave(you, one, S, cap, sets, hold), L); return Object.assign(x.r, {rows, sets: x.sets, hold, ships: S, cap0: cap}); };
    let r = plan(O.std);
    if(mode === 'fit' && O.all.length > 1){
      let b = null; for(const rows of O.all){ const x = npcRunWave(you, one, list(rows), cap, L, hold); if(!b || npcLess(x, b.x)) b = {x, rows}; }
      const f = plan(b.rows); if(npcWorth(f, r)) r = Object.assign(f, {std: r});
    }
    cap = r.capEmpty !== null ? 0 : r.cap; return r;
  });
}
// ---- drugs in cargo: one per booster slot the fit hasn't filled, the first listed; the guide only (the Fit Analyzer stays pyfa's)
async function whFcReady(f){
  const x = f.input, tally = x.tally || {}, used = new Set(), add = [];
  for(const id of Object.keys(tally.Boosters || {})) used.add(attrVal((await getType(Number(id))).dogma_attributes || [], BOOSTERNESS_ATTR, null));
  for(const id of x.cargoItemIds || []){ const t = await getType(id), b = attrVal(t.dogma_attributes || [], BOOSTERNESS_ATTR, null); if(b === null || used.has(b) || PYFA_REMOVED_IMPLANT_IDS.includes(Number(id))) continue; used.add(b); add.push(t); }
  let g = f;
  if(add.length){
    const input = Object.assign({}, x, {tally: Object.assign({}, tally, {Boosters: Object.assign({}, tally.Boosters)})}); for(const t of add) input.tally.Boosters[t.type_id] = {lossCount: 1, totalQty: 1};
    g = Object.assign({}, f, {input, inputOwn: null, estimate: await whFcEst(f, input)});
  }
  g.csDrugs = add.map(t => t.name); g.csCands = await wpCandidates(g); return g;
}
function whFcEst(f, x){
  return estimateHpAndDps(x.shipTypeId, x.tally, x.cargoItemIds, x.highSlotByFlag, f.tacticalModes ? (f.activeMode || 'sharpshooter') : 'sharpshooter', x.midSlotByFlag,
    f.moduleStates && Object.keys(f.moduleStates).length ? f.moduleStates : null, f.droneStates || null, {fitSource: x.fitSource || null, mutated: x.mutated || null, fighterStates: f.fighterStates || null});
}
async function whFcLoad(){
  const r = whFcRec(); if(!r || whCs.fitBusy || whCs.fitTried === r.id) return;
  whCs.fitBusy = true; whCs.fitErr = ''; whCs.fitTried = r.id;
  try{ const {f} = await myShipBuild(r), g = await whFcReady(f); if(whCs.fit === r.id) whFcSet(g); }
  catch(e){ if(whCs.fit === r.id){ whCs.fitErr = withCode(`Your fit couldn’t be worked out (${errorCodeOf(e)}: ${e.message}). Pick it again to retry.`, 'MYSHIP-02'); whFcSet(null); } }
  whCs.fitBusy = false; whCsPaint();
}
function whFcPaste(b){
  const ta = b.parentNode.querySelector('[data-wh-cs-paste]'); whCs.pasteText = ta ? ta.value : '';
  whCs.fitBusy = true; whCs.fitErr = ''; whCsPaint();
  buildFitFromEft(whCs.pasteText).then(async ({f, parsed}) => {
    const g = await whFcReady(f); if(whCs.fit !== 'paste') return;
    g.csTitle = `${parsed.shipName}${parsed.fitName ? ' · ' + parsed.fitName : ''} (pasted)`; whFcSet(g); whCs.paste = false;
  }).catch((e) => { if(whCs.fit === 'paste') whCs.fitErr = withCode(e.message, errorCodeOf(e)); }).finally(() => { whCs.fitBusy = false; whCsPaint(); });
}
function whFcYou(){
  if(!whCs.fitYou && whCs.fitF){ const y = whCs.fitYou = npcYou(whCs.fitF, true); y.cands = whCs.fitF.csCands;
    y.reload = (y.cands ? y.cands.groups : []).map(g => attrVal((typeCache.get(g.weaponTypeId) || {}).dogma_attributes || [], NPC_RELOAD_ATTR, 0) / 1000); }
  return whCs.fitYou;
}
function whFcOrd(){ if(whCs.ord === undefined){ let v = null; try{ v = localStorage.getItem(WH_CS_ORD_KEY); }catch(e){} whCs.ord = v === 'std' ? 'std' : 'fit'; } return whCs.ord; }
function whFcRun(s){
  const k = `${s.n}|${s.c}|${whFcOrd()}`; if(!whCs.fitRes) whCs.fitRes = new Map();
  if(!whCs.fitRes.has(k)){ const t0 = performance.now(); whCs.fitRes.set(k, npcSite(whFcYou(), s, whCsShip, whFcOrd())); whCs.ms = performance.now() - t0; setTimeout(() => whFcBring(s, whCs.fitRes.get(k), whCs.fitF), 0); }
  return whCs.fitRes.get(k);
}
// ---- ammo that isn't in the fit: pyfa's list of every charge the gun takes (chgCandidates), cut to those nothing else beats at everything, worked out after the rest is shown
function whFcCut(L){
  const v = (t) => { const a = t.dogma_attributes || [], g = (id, d) => attrVal(a, id, d), sum = [114, 116, 117, 118].reduce((x, id) => x + g(id, 0), 0); return [sum, g(120, 1), g(244, 1), g(517, 1), g(37, 0) * g(281, 0), -g(654, 0), g(653, 0)]; };
  const V = L.map(t => [t, v(t)]);
  return V.filter(([t, x], i) => !V.some(([u, y], j) => j !== i && y.every((n, q) => n >= x[q]) && (y.some((n, q) => n > x[q]) || j < i))).map(([t]) => t);
}
async function whFcMore(f){   // the options with every ammo worth buying in the hold: {gi: [option]}
  if(f.csMore) return f.csMore;
  return f.csMore = (async () => {
    const G = f.csCands ? f.csCands.groups : [], x = f.input, cargo = new Set(x.cargoItemIds || []), tally = Object.assign({}, x.tally, {Cargo: Object.assign({}, (x.tally || {}).Cargo)});
    for(const g of G){ const have = new Set(g.options.map(o => o.chargeTypeId)), L = []; for(const c of await chgCandidates(g.weaponTypeId)) if(c.dmg) L.push(await getType(c.id));
      for(const t of whFcCut(L)) if(!have.has(t.type_id)){ cargo.add(t.type_id); tally.Cargo[t.type_id] = {lossCount: 1, totalQty: 1}; } }
    const c = await wpCandidates(Object.assign({}, f, {inputOwn: null, input: Object.assign({}, x, {tally, cargoItemIds: cargo}), estimate: Object.assign({}, f.estimate)}));
    return G.map(g => { const n = c && c.groups.find(q => q.weaponTypeId === g.weaponTypeId), have = new Set(g.options.map(o => o.chargeTypeId)); return n ? n.options.filter(o => !have.has(o.chargeTypeId)) : []; });
  })();
}
async function whFcBring(s, R, f){
  let M; try{ M = await whFcMore(f); }catch(e){ return; }
  if(whCs.fitF !== f || R.bring) return;
  const you = whFcYou(), one = npcOneOff(you), fits = []; if(one) one.memo = you.memo;
  const t0 = performance.now();
  R.forEach((r, k) => { const L = []; M.forEach((opts, g) => opts.forEach(o => { let b = null; for(const l of [[o], ...you.cands.groups[g].options.map(a => [o, a])]){ const T = r.sets.slice(); T[g] = l; const x = npcRunWave(you, one, r.ships, r.cap0, T, r.hold); if(!b || npcLess(x, b)) b = x; } if(npcWorth(b, r)) L.push([o.name, b]); }));
    if(L.length){ const top = L.reduce((a, x) => npcLess(x[1], a[1]) ? x : a), q = npcRank(top[1]); fits.push([k, L.filter(x => { const y = npcRank(x[1]); return y[0] === q[0] && (q[0] !== 0 || y[1] <= q[1] / NPC_GAIN); })]); } });
  R.bring = {}; let left = fits;
  while(left.length){ const n = new Map(); for(const [, L] of left) for(const [o] of L) n.set(o, (n.get(o) || 0) + 1); const o = [...n].sort((a, b) => b[1] - a[1])[0][0]; left = left.filter(([k, L]) => { const x = L.find(y => y[0] === o); if(x) R.bring[k] = x; return !x; }); }
  whCs.msB = performance.now() - t0; if(Object.keys(R.bring).length) whCsPaint();
}
const whFcMissHtml = (t) => `<div class="wh-cs-yw"><span class="wh-sc d-mid">Not in your fit</span> ${escapeHtml(t)}</div>`;
function whFcBringTxt(r, [name, b]){ const v = npcRank(b)[0], c = v === 0 ? `would finish this wave in about ${ttkClock(b.clear)}` : 'would keep you alive here'; return `${name} ${c}. ${r.stuck ? 'Nothing you brought can.' : r.dead !== undefined ? 'With what you brought, you break.' : `With what you brought: ${ttkClock(r.clear)}.`}`; }
function whFcBringSiteHtml(R){
  const by = new Map(); for(const [k, [n]] of Object.entries(R.bring || {})) by.set(n, [...(by.get(n) || []), Number(k) + 1]);
  return [...by].map(([n, ws]) => whFcMissHtml(`${n} would ${ws.some(k => whFcBad(R[k - 1])) ? 'get you through' : 'speed up'} ${whCsWv(ws)}.`)).join('');
}
// ---- the words
const whFcPl = (a) => a.length < 2 ? a.map(n => n + 's').join('') : `${a.slice(0, -1).map(n => n + 's').join(', ')} and ${a[a.length - 1]}s`;
function whFcAmmoTxt(r, you){
  const G = you.cands ? you.cands.groups : [], out = [];
  G.forEach((g, i) => {
    if(g.options.length < 2) return; const l = r.sets[i], pre = G.filter(x => x.options.length > 1).length > 1 ? `${g.name}: ` : '';
    if(l.length === 1){ out.push(pre + l[0].name); return; }
    const by = new Map(); for(const s of r.ships){ if(npcNear(you, s)) continue; const o = npcPick(you, npcMe(you, [s]), s, r.sets)[i], m = by.get(o.name) || new Map(); m.set(s.n, (m.get(s.n) || 0) + 1); by.set(o.name, m); }
    const L = [...by].sort((a, b) => [...b[1].values()].reduce((x, y) => x + y, 0) - [...a[1].values()].reduce((x, y) => x + y, 0));
    out.push(pre + (L.length < 2 ? L[0][0] : `${L[0][0]}, and ${L[1][0]} for the ${whFcPl([...L[1][1].keys()])}`));
  });
  return out.join('; ');
}
function whFcLowTxt(low){ return low[1] > 0.995 ? (low[0] === 0 ? 'shield untouched' : `${whFcLayer[low[0]]} full`) : `${whFcLayer[low[0]]} down to ${Math.round(low[1] * 100)}%`; }
const whFcBareAt = (s) => s.c === 'f' ? ' once they orbit you (shoot them on the way in, or use light drones)' : s.A.orb ? ` at ${Math.round(s.A.orb / 1000)} km` : '';
function whFcWaveTxt(r, you){
  if(r.dead !== undefined) return `breaks at ${ttkClock(r.dead)}`;
  if(r.stuck) return r.bare ? `can’t finish it: you barely hit the ${r.stuck.n}s${whFcBareAt(r.stuck)}` : `can’t out-damage the repairs on the ${r.stuck.n}`;
  if(r.oneOff) return whFcOffTxt(r, you);
  return `holds (${whFcLowTxt(r.low)}) · clears in ${ttkClock(r.clear)}`;
}
function whFcYwHtml(R, k){
  const r = R && R[k]; if(!r) return ''; const you = whFcYou(), prev = R.slice(0, k).some(whFcBad), bad = !prev && whFcBad(r), L = [];
  const t = prev ? 'You: not reached (an earlier wave stops you)' : `You: ${whFcWaveTxt(r, you)}`;
  L.push(`<div class="${escapeHtml(bad ? 'wh-cs-yw bad' : 'wh-cs-yw')}">${escapeHtml(t)}</div>`);
  if(r.std) L.push(`<div class="wh-cs-yw">${escapeHtml(`Order changed for your fit; in the standard order it ${r.std.dead !== undefined ? `breaks at ${ttkClock(r.std.dead)}` : r.std.stuck ? 'can’t be finished' : `takes ${ttkClock(r.std.clear)}`}.`)}</div>`);
  const a = prev ? '' : whFcAmmoTxt(r, you); if(a) L.push(`<div class="wh-cs-yw"><b>Ammo:</b> ${escapeHtml(a)}</div>`);
  if(r.hold && !prev) L.push('<div class="wh-cs-yw">Hold your smartbombs until the others are dead: they kill the trigger.</div>');
  if(R.bring && R.bring[k]) L.push(whFcMissHtml(whFcBringTxt(r, R.bring[k])));
  return L.join('');
}
function whFcBareTxt(s, you){   // the ships your guns barely hit from here: a quarter or less lands, whatever ammo is aboard
  const L = (you.cands ? you.cands.groups : []).map(g => g.options), seen = new Set(), near = [], far = []; if(!L.some(l => l.length)) return '';
  for(const w of s.w) for(const [, , i] of w){ if(seen.has(i)) continue; seen.add(i); const x = whCsShip(i); if(npcBare(you, x, L)) (npcNear(you, x) ? near : far).push(x.n); }
  const o = []; if(far.length) o.push(`Your guns barely hit the ${whFcPl(far)}.`); if(near.length) o.push(`Leave the ${whFcPl(near)} to your smartbombs: your guns barely hit them.`); return o.join(' ');
}
function whFcNoteTxt(you){
  const n = ['Counts what lands both ways: signature, speed and range.'];
  if(you.droneDps > 0) n.push(`Sleepers shoot drones: ${whCsNum(you.droneDps)} of your DPS is drones.`);
  const p = you.pulsed; if(p.prop) n.push(`Not counted on the capacitor: ${p.prop > 1 ? `your ${p.prop} propulsion modules` : you.prop === 'mwd' ? 'your microwarpdrive' : you.prop === 'afterburner' ? 'your afterburner' : 'your propulsion module'}.`);
  return n.join(' ');
}
function whCsYouHtml(s, F){
  const pick = whFcPick();
  if(!pick || (pick === 'paste' && !whCs.fitF && !whCs.fitBusy)) return `<div class="wh-cs-you">${whFcBtnHtml()}${whFcErrHtml(pick)}${whCsDpsFieldHtml(pick, F)}${whFcPasteHtml()}</div>`;
  if(!whCs.fitF || whCs.fitBusy){
    if(!whCs.fitBusy && pick !== 'paste' && whCs.fitTried !== pick) whFcLoad();
    return `<div class="wh-cs-you">${whFcBtnHtml()}<span class="wh-note">${escapeHtml(whCs.fitErr || 'Working out your fit…')}</span></div>`;
  }
  const you = whFcYou(), R = whFcRun(s), dr = whCs.fitF.csDrugs || [], bare = whFcBareTxt(s, you);
  return `<div class="wh-cs-you">${whFcBtnHtml()}<span class="wh-note">${escapeHtml(`${whCsNum(you.dps)} DPS raw`)}</span>${dr.length ? `<span class="wh-note">${escapeHtml(`Drugs from cargo: ${dr.join(', ')}.`)}</span>` : ''}`
    + `<p class="wh-cs-p" data-wh-cs-res>${escapeHtml(whFcVerdict(s, you, R))}</p>${whFcBringSiteHtml(R)}${bare ? `<p class="wh-cs-p">${escapeHtml(bare)}</p>` : ''}<span class="wh-note">${escapeHtml(whFcNoteTxt(you))}</span></div>`;
}
function whFcOrdBtnHtml([v, l]){ return `<button type="button" data-wh-cs-ord="${escapeHtml(v)}" aria-pressed="${escapeHtml(String(v === whFcOrd()))}">${escapeHtml(l)}</button>`; }
function whFcOrdHtml(){ return `<div class="wh-cs-h wh-cs-ord"><span>Kill order</span><div class="dmg-seg hm-seg" role="group" aria-label="Kill order">${[['fit', 'For your fit'], ['std', 'Standard']].map(whFcOrdBtnHtml).join('')}</div></div>`; }
function whCsRowsHtml(w, rand, r){ return (r ? r.rows : whCsOrder(w)).map(l => whCsRowHtml(l, rand)).join(''); }
function whCsWaveHtml(w, k, F, head, rand, R){
  const x = whCsWave(w), rep = x.brk ? ` · reps need ${whCsNum(x.brk)} DPS` : '', r = R && R[k];
  return `<div class="wh-cs-w"><div class="wh-cs-wh">${escapeHtml(head)}<span>${escapeHtml(`${whCsNum(x.dps)} DPS${r ? (r.lands >= r.raw * 0.97 ? ', all of it lands' : `, about ${whCsNum(r.lands)} lands on you`) : ''} · ${whCsK(x.ehp)} HP${rep}`)}</span></div>${whFcYwHtml(R, k)}<ol class="wh-cs-ol">${whCsRowsHtml(w, rand, r)}</ol></div>`;
}
function whCsTrigHtml(s, F){
  const out = [], R = whCs.fitF && !whCs.fitBusy ? whFcRun(s) : null, fit = R && whFcOrd() === 'fit';
  if(R) out.push(whFcOrdHtml());
  if(s.rand) out.push('<span class="wh-note">Triggers are random here: kill in this order anyway.</span>');
  else if(fit) out.push('<span class="wh-note">The standard order, changed only where another one gets your fit through or saves over 10%. Only the last trigger ship calls the next wave.</span>');
  else out.push('<span class="wh-note">Scram, web and neut first, then remote repairers, then the most damage; the trigger last.</span>');
  s.w.forEach((w, k) => { out.push(whCsWaveHtml(w, k, F, `Wave ${k + 1}`, s.rand, R)); const a = s.act.find(([n]) => n === k); if(a) out.push(`<span class="wh-note">${escapeHtml(`Then: ${a[1]}.`)}</span>`); });
  s.esc.forEach((w, k) => out.push(whCsWaveHtml(w, k, F, `${k ? '2nd' : '1st'} capital escalation`, true)));
  return out.join('');
}
