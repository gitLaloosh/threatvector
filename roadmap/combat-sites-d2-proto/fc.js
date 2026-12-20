// ==== combat sites guide, delivery 2: will my fit do it? (PROTOTYPE, research session 2026-12-20; plan claude/roadmap/combat-sites-d2-plan.md)
// The owner 2026-12-20: "Picker in Your DPS", "Kill order", "HP full, cap carries", "Your ship in use", "Count them + a line",
// "Yes, any NPC's stats", "Every cycle"; 2026-12-12: "My Fits + paste", "Keep it for no-fit use", "Raw damage + a note". Gas sites:
// "add gas sites to the tool as well please" (2026-12-20).
// ---- the core: any NPC against your fit (npc*; E6). An NPC: {n, dt [em, th, ki, ex] DPS, L [[hp, [4 resonances]] x shield, armour, hull],
// rep (own armour HP/s), rr (remote armour HP/s it gives), na/nc (neut GJ a cycle, cycle ms)}. Raw damage both ways (no signature or speed).
function npcYou(f, drones){
  const est = f.estimate, app = est.application || {weapons: []}, out = {em: 0, therm: 0, kin: 0, exp: 0};
  const add = (t) => { for(const d of DMG) out[d] += (t || {})[d] || 0; };
  let droneDps = 0;
  for(const w of app.weapons || []) add(w.typeDps);
  for(const x of app.fighters || []) add(x.typeDps);
  for(const d of app.drones || []){ droneDps += d.dps; if(drones) add(d.typeDps); }
  // guns with no charge loaded (crystals only in cargo): the Fit Analyzer's own cargo guess (est.ammoEstimates, totals sorted low to high);
  // the guide takes the highest (Q6) and spreads its gun damage evenly over the four types (Sleeper armour is near omni: within ~1%)
  const ae = est.ammoEstimates || [], ammo = ae.length ? ae[ae.length - 1] : null;
  if(ammo){ const extra = Math.max(0, ammo.dps - (est.dpsFixed || 0)); for(const d of DMG) out[d] += extra / 4; }
  const pt = est.projectedTarget, r = pt && pt.resist ? pt.resist[PROJ_TARGET_ATTRS.energyWarfareResistance] : undefined;
  return {est, out, ammo: ammo && ammo.name, dps: DMG.reduce((s, d) => s + out[d], 0), droneDps, mwd: !!(pt && pt.variants && pt.variants.propKind === 'mwd'),
    ewr: r === undefined ? 1 : r, si: est.capacitor && est.capacitor.simInputs, def: ttkDefense(est, Infinity)};
}
function npcInc(L){ const o = {em: 0, therm: 0, kin: 0, exp: 0}; for(const s of L) DMG.forEach((d, i) => { o[d] += s.dt[i]; }); return o; }
// how long you take to kill one NPC while its own repairer and the others' remote repairs work on its armour (an upper bound, as 106's)
function npcKillSec(you, s, rr){
  let t = 0;
  for(let k = 0; k < 3; k++){
    const [hp, res] = s.L[k]; if(!(hp > 0)) continue;
    const eff = DMG.reduce((a, d, i) => a + you.out[d] * res[i], 0), net = eff - (k === 1 ? s.rep + rr : 0);
    if(!(net > 0)) return Infinity;
    t += hp / net;
  }
  return t;
}
// PROTOTYPE ONLY: pyfa's cap simulation from a starting level (pyfa CapSimulator.startingCapacity, eos/capSim.py) and the level it ends at.
// The build adds both to capSimPyfa itself (PYFA CORE "cap-sim", plan section 4.3); here patch.py copies the page's own function with the change.
// (patch.py writes npcCapSim here: a copy of capSimPyfa that starts from a level; no eval, which the page's CSP refuses)
/*NPC_CAP_SIM*/
function npcCapRun(si, drains, start, sec){   // {empty: s into the segment or null, end: GJ at its end, low}
  if(!si || !(si.capacity > 0) || !(si.rechargeMs > 0)) return {empty: null, end: 0, low: 0, none: true};
  const all = [...si.best, ...drains], C = si.capacity, tau = si.rechargeMs / 5000;
  const regen = (c, dt) => Math.pow(1 + (Math.sqrt(Math.max(0, c) / C) - 1) * Math.exp(-dt / tau), 2) * C;
  if(!all.length) return {empty: null, end: regen(start, sec), low: start};
  const r = npcCapSim(C, si.rechargeMs, all, Math.max(1, Math.round(sec * 1000)), start);
  if(!r.stable) return {empty: r.timeToEmptyExactSec, end: 0, low: 0};
  return {empty: null, end: regen(r.capEnd, Math.max(0, sec - r.tEnd / 1000)), low: Math.min(start, r.capEnd)};
}
// one layer from hp at t to t1 under constant incoming (ttkLayerEnd's own steps, with a start and an end)
function npcLayerRun(l, hp, incoming, t, t1, capSec, t0){
  for(let g = 0; g < 20000; g++){
    let rep = 0, next = Infinity;
    for(const r of l.reps || []){
      if(r.aar){ const capOn = t < capSec - 1e-9, st = ttkAsbState(r.aar, t - t0); if(capOn) rep += st.mode === 'on' ? r.rate * r.aar.mult : st.mode === 'spent' ? r.rate : 0; next = Math.min(next, capOn ? Math.min(capSec, t0 + st.next) : Infinity); continue; }
      const st = r.asb ? ttkAsbState(r.asb, t) : {mode: 'cap'};
      let on, nx;
      if(st.mode === 'cap'){ on = t < capSec - 1e-9; nx = on ? capSec : Infinity; } else { on = st.mode === 'on'; nx = st.next; }
      if(on) rep += r.rate;
      next = Math.min(next, nx);
    }
    const net = incoming - rep - l.passive, stop = Math.min(next, t1), dt = Math.max(stop - t, 1e-9);
    if(net > 0 && hp / net <= dt) return {t: t + hp / net, hp: 0};
    hp = Math.min(l.hp, hp - net * dt); t += dt;
    if(t >= t1 - 1e-9) return {t: t1, hp};
  }
  return {t: t1, hp};
}
function npcTankRun(def, st, typed, t, t1, capSec){   // st {k, hp[], t0[], low: [layer, fraction]}; returns the time hull went, or null
  while(st.k < def.layers.length){
    const l = def.layers[st.k];
    if(!(l.hp > 0) || st.hp[st.k] <= 0){ st.k++; if(st.k < def.layers.length) st.t0[st.k] = t; continue; }
    const inc = DMG.reduce((s, d) => s + (typed[d] || 0) * (l.res[d] === undefined ? 1 : l.res[d]), 0);
    const r = npcLayerRun(l, st.hp[st.k], inc, t, t1, capSec, st.t0[st.k]);
    st.hp[st.k] = r.hp; t = r.t;
    const fr = r.hp / l.hp; if(st.k > st.low[0] || (st.k === st.low[0] && fr < st.low[1])) st.low = [st.k, fr];
    if(r.hp > 0) return null;
    if(st.k === def.layers.length - 1) return t;
  }
  return t;
}
const NPC_STUCK_LOOK = 600;   // a wave you can't finish: does your tank hold the next 10 minutes?
// one wave in kill order (whCsOrder; a range counts its top); HP full at its start, capacitor from the wave before (E3)
function npcWave(you, ships, cap){
  const def = you.def, st = {k: 0, hp: def.layers.map(l => l.hp), t0: def.layers.map(() => 0), low: [0, 1]};
  // 1. the kill times (your damage doesn't depend on the capacitor in this model)
  const seg = []; let t = 0, stuck = null, scram = false;
  for(let j = 0; j < ships.length; j++){
    const alive = ships.slice(j), tgt = alive[0], rr = alive.slice(1).reduce((s, x) => s + x.rr, 0);
    scram = scram || alive.some(x => x.scr === 2);
    const dur = npcKillSec(you, tgt, rr), t1 = t + (dur === Infinity ? NPC_STUCK_LOOK : dur);
    seg.push({t, t1, alive}); if(dur === Infinity){ stuck = tgt; break; } t = t1;
  }
  const end = seg.length ? seg[seg.length - 1].t1 : 0;
  // 2. ONE cap simulation for the wave (pyfa's own module model): a Sleeper's neut is a drain whose clip runs out when it dies
  //    (clipSize = its cycles until then, reloadTime longer than the wave), so your modules keep their own cycle all wave.
  const drains = [];
  ships.forEach((x, j) => { if(!x.na) return; const die = j < seg.length && !(stuck && j === seg.length - 1) ? seg[j].t1 : end;
    const n = Math.max(1, Math.ceil(die * 1000 / x.nc)); drains.push([x.nc, x.na * you.ewr, n, false, 1e12, false]); });   // every cycle lands (E7)
  const c = npcCapRun(you.si, drains, cap, end), capEmpty = c.empty;   // seconds into the wave, or null
  const capSec = capEmpty === null ? Infinity : capEmpty;
  // 3. the tank, segment by segment, with the capacitor's own empty time
  for(let i = 0; i < seg.length; i++){
    const dead = npcTankRun(def, st, npcInc(seg[i].alive), seg[i].t, seg[i].t1, capSec);
    if(dead !== null) return {dead, at: i, low: st.low, cap: capEmpty === null ? c.end : 0, capEmpty, scram};
  }
  if(stuck) return {stuck, at: seg.length - 1, low: st.low, cap: capEmpty === null ? c.end : 0, capEmpty, scram};
  return {clear: end, low: st.low, cap: capEmpty === null ? c.end : 0, capEmpty, scram};
}
function npcShips(w, ship){ const L = []; for(const [, hi, i] of whCsOrder(w)) for(let n = 0; n < hi; n++) L.push(ship(i)); return L; }
function npcSite(you, waves, ship){   // every wave; the capacitor carries over (E3)
  let cap = you.si && you.si.capacity > 0 ? you.si.capacity : 0;
  return waves.map(w => { const r = npcWave(you, npcShips(w, ship), cap); cap = r.capEmpty !== null ? 0 : r.cap; return r; });
}
// ---- the guide's side
WH_CS_KIND.g = ['Gas sites', 'Gas site'];
Object.assign(whCs, {fit: undefined, fitF: null, fitBusy: false, fitErr: '', fitTried: null, paste: false, pasteText: ''});   // fitTried: the pick last worked out (one try per pick)
function whFcPick(){ if(whCs.fit === undefined) whCs.fit = myShip.rec ? myShip.rec.id : ''; return whCs.fit; }   // E4: the ship in use, else Your DPS
function whFcRec(){ const id = whFcPick(); return id && id !== 'paste' ? myShip.list.find(r => r.id === id) || null : null; }
function whFcLabel(){ const r = whFcRec(); return whCs.fit === 'paste' && whCs.fitF ? (whCs.fitF.fitTitle || 'Pasted fit') : r ? (r.fitName ? `${r.shipName} · ${r.fitName}` : r.shipName) : 'Your DPS'; }
async function whFcLoad(){
  const r = whFcRec(); if(!r || whCs.fitBusy || whCs.fitTried === r.id) return;   // a failure is said once; picking the fit again tries again (never a retry loop)
  whCs.fitBusy = true; whCs.fitErr = ''; whCs.fitTried = r.id;
  try{ const {f} = await myShipBuild(r); if(whCs.fit === r.id) whCs.fitF = f; }catch(e){ if(whCs.fit === r.id){ whCs.fitErr = withCode(`Your fit couldn’t be worked out (${errorCodeOf(e)}: ${e.message}). Pick it again to retry.`, 'MYSHIP-02'); whCs.fitF = null; } }
  whCs.fitBusy = false; whCsPaint();
}
function whFcYou(){ return whCs.fitF ? npcYou(whCs.fitF, true) : null; }
function whFcRun(s, you){ return npcSite(you, s.w, whCsShip); }
const whFcLayer = ['shield', 'armor', 'hull'];
function whFcLowTxt(low){ return low[0] === 0 && low[1] > 0.995 ? 'shield untouched' : `${whFcLayer[low[0]]} down to ${Math.round(low[1] * 100)}%`; }
function whFcWaveTxt(r){
  if(r.dead !== undefined) return `breaks at ${ttkClock(r.dead)}`;
  if(r.stuck) return `can’t break the ${r.stuck.n}’s repairs`;
  return `holds (${whFcLowTxt(r.low)}) · clears in ${ttkClock(r.clear)}`;
}
function whFcVerdict(s, you, R){
  const bad = R.findIndex(r => r.dead !== undefined || r.stuck), upto = bad < 0 ? R : R.slice(0, bad + 1), cap = upto.findIndex(r => r.capEmpty !== null);   // nothing after the wave that stops you
  const tot = R.reduce((a, r) => a + (r.clear || 0), 0), out = [];
  if(bad < 0) out.push(`Holds every wave; about ${Math.max(1, Math.round(tot / 60))} min of shooting.`);
  else if(R[bad].stuck) out.push(`Can’t finish wave ${bad + 1}: the ${R[bad].stuck.n}’s repairs outheal you.`);
  else out.push(`Breaks in wave ${bad + 1} at ${ttkClock(R[bad].dead)}.`);
  if(cap >= 0) out.push(`Capacitor runs dry in wave ${cap + 1} at ${ttkClock(R[cap].capEmpty)}.`);
  else if(you.si && you.si.capacity > 0){ const lo = Math.min(...upto.map(r => r.cap)) / you.si.capacity; if(lo < 0.995) out.push(`Capacitor lowest about ${Math.round(lo * 100)}%.`); }
  const sw = upto.map((r, k) => r.scram ? k + 1 : 0).filter(Boolean);
  if(you.mwd && sw.length) out.push(`Scrams in ${whCsWv(sw)} switch your MWD off.`);
  return out.join(' ');
}
function whFcNoteTxt(you){
  const n = ['Raw damage both ways: big guns do less to Sleeper frigates than this says.'];
  if(you.droneDps > 0) n.push(`Sleepers shoot drones: ${whCsNum(you.droneDps)} of your DPS is drones.`);
  return n.join(' ');
}
function whFcBtnHtml(){ return `<button type="button" class="wh-mapb" data-wh-cs-fit aria-haspopup="menu" aria-expanded="false" title="Check a saved fit or a pasted one against these Sleepers"><span>${escapeHtml(whFcLabel())}</span>${SH_CHEV}</button>`; }   // the map switcher's look (.wh-mapb): a pick, not an action
function whFcPasteHtml(){
  return whCs.paste ? `<div class="wh-cs-paste"><textarea rows="4" spellcheck="false" data-wh-cs-paste placeholder="Paste a fit from EVE’s Fitting window or pyfa (EFT). Used here, not saved.">${escapeHtml(whCs.pasteText)}</textarea><button type="button" data-wh-cs-use>Use this fit</button></div>` : '';
}
whCsYouHtml = function(s, F){
  const pick = whFcPick();
  if(!pick || (pick === 'paste' && !whCs.fitF)){
    const d = whCsDps(), min = F.ehp / d / 60, held = F.W.map((x, k) => x.brk > d ? k + 1 : 0).filter(Boolean);
    const t = `Clears in about ${min < 1 ? 'a minute' : Math.round(min) + ' min'} of shooting`;
    const r = held.length ? ` · their repairs hold ${whCsWv(held)} until about ${whCsNum(Math.max(...held.map(k => F.W[k - 1].brk)))} DPS` : ' · beats every wave’s repairs';
    return `<div class="wh-cs-you">${whFcBtnHtml()}<label>DPS <input type="text" inputmode="numeric" maxlength="6" spellcheck="false" data-wh-cs-dps value="${escapeHtml(String(d))}" aria-label="Your DPS"></label><span class="wh-note" data-wh-cs-res>${escapeHtml(t + r)}</span>${whFcPasteHtml()}</div>`;
  }
  if(!whCs.fitF || whCs.fitBusy){ if(!whCs.fitBusy && pick !== 'paste' && whCs.fitTried !== pick) whFcLoad(); return `<div class="wh-cs-you">${whFcBtnHtml()}<span class="wh-note">${escapeHtml(whCs.fitErr || 'Working out your fit…')}</span></div>`; }
  const you = whFcYou(), R = whFcRun(s, you);
  return `<div class="wh-cs-you">${whFcBtnHtml()}<span class="wh-note">${escapeHtml(`${whCsNum(you.dps)} DPS raw${you.ammo ? ` (${you.ammo} from cargo)` : ''}`)}</span><p class="wh-cs-p" data-wh-cs-res>${escapeHtml(whFcVerdict(s, you, R))}</p><span class="wh-note">${escapeHtml(whFcNoteTxt(you))}</span></div>`;
};
const whCsWaveHtml0 = whCsWaveHtml;
whCsWaveHtml = function(w, k, F, head, rand){
  const h = whCsWaveHtml0(w, k, F, head, rand);
  if(!whCs.fitF || head.indexOf('Wave') !== 0) return h;
  const s = whCs.data.sites.find(x => x.n === whCs.pick && x.c === Number(whCs.cls.slice(1))), R = whFcRun(s, whFcYou()), r = R[k];
  if(!r) return h;
  const bad = r.dead !== undefined || !!r.stuck, prev = R.slice(0, k).some(x => x.dead !== undefined || x.stuck);
  const line = prev ? 'You: not reached (an earlier wave stops you)' : `You: ${whFcWaveTxt(r)}`;
  return h.replace('</div><ol', `</div><div class="${escapeHtml(bad ? 'wh-cs-yw bad' : 'wh-cs-yw')}">${escapeHtml(line)}</div><ol`);
};
// gas sites (kind g): the group, the gas, the guards' timing
whCsKindsHtml = function(){ return ['a', 'd', 'r', 'g'].map(whCsKindHtml).join(''); };
const whCsSumHtml0 = whCsSumHtml, whCsHowHtml0 = whCsHowHtml, whCsKeyHtml0 = whCsKeyHtml;
whCsSumHtml = function(s, F){
  if(s.k !== 'g') return whCsSumHtml0(s, F);
  const h = whCsSumHtml0(s, F).replace(/^<p class="wh-cs-p">\d+ waves? of Sleepers( guarding the relic cans)?/, '<p class="wh-cs-p">' + (s.w.length === 1 ? 'One wave' : s.w.length + ' waves') + ' of Sleepers guarding the gas');
  return h;
};
whCsHowHtml = function(s, F){
  if(s.k !== 'g') return whCsHowHtml0(s, F);
  const li = ['Empty when you land: players report the guards arriving about 15–20 minutes after the site is first warped to (what starts the timer isn’t certain). Harvest and leave before then, or bring a ship for them.',
    `To fight them: ${whCsShipLine(F)}.`];
  if(F.neutAt.length) li.push(F.neut >= 20 ? 'Neuts: a passive or cap-stable tank.' : 'Some neut pressure: keep an eye on your capacitor.');
  if(F.webAt.length) li.push('Webs: a harvester can’t run from them once they’re on grid.');
  if(s.note) li.push(s.note.charAt(0).toUpperCase() + s.note.slice(1) + '.');
  return `<ul class="wh-cs-ul">${whCsLisHtml(li)}</ul>`;
};
whCsKeyHtml = function(s, F){
  const h = whCsKeyHtml0(s, F);
  if(s.k !== 'g') return h;
  return h.replace('<dt>Hardest wave</dt>', `<dt>Gas</dt><dd>${escapeHtml(s.gas.map(([n, u]) => `${n.replace('Fullerite-', '')} × ${whCsNum(u)}`).join(' · '))}</dd><dt>Hardest wave</dt>`);
};
// the site list: a site in several classes is one entry per class in the file; whCsDetHtml finds by name AND class
whCsDetHtml = function(){
  const s = whCs.data.sites.find(x => x.n === whCs.pick && x.c === Number(whCs.cls.slice(1)));
  if(!s) return '<div class="wh-cs-det"><span class="wh-note">Pick a site for its waves, what it takes and how to run it.</span></div>';
  const F = whCsSite(s);
  return `<div class="wh-cs-det">${whCsBackHtml()}${whCsDetHeadHtml(s)}${whCsBodyHtml(s, F)}${whCsSrcHtml(s)}</div>`;
};
// clicks: the picker (the shared menu, ctxMenuOpen), Paste, Use
const whCsClick0 = whCsClick;
whCsClick = function(b){
  const d = b.dataset;
  if(d.whCsFit !== undefined){
    const r = b.getBoundingClientRect(), cur = whFcPick();
    const items = [{label: 'Your DPS (type it)', on: !cur, act: () => { whCs.fit = ''; whCs.paste = false; whCsPaint(); }}]
      .concat(myShipSorted().map(x => ({label: x.fitName ? `${x.shipName} · ${x.fitName}` : x.shipName, sub: myShip.rec && myShip.rec.id === x.id ? 'in use' : '', on: cur === x.id,
        act: () => { whCs.fit = x.id; whCs.fitF = null; whCs.fitErr = ''; whCs.fitTried = null; whCs.paste = false; whCsPaint(); }})))
      .concat([{label: 'Paste a fit…', on: cur === 'paste', act: () => { whCs.fit = 'paste'; whCs.fitF = null; whCs.paste = true; whCsPaint(); }}]);
    b.setAttribute('aria-expanded', 'true');
    ctxMenuOpen({name: 'Check a fit', sub: 'against these Sleepers', items, x: r.left, y: r.bottom + 4, opener: b});
    return true;
  }
  if(d.whCsUse !== undefined){
    const ta = b.parentNode.querySelector('[data-wh-cs-paste]'); whCs.pasteText = ta ? ta.value : '';
    whCs.fitBusy = true; whCsPaint();
    whCs.fitErr = ''; buildFitFromEft(whCs.pasteText).then(({f, parsed}) => { whCs.fitF = f; f.fitTitle = `${parsed.shipName}${parsed.fitName ? ' · ' + parsed.fitName : ''} (pasted)`; whCs.paste = false; }, (e) => { whCs.fitErr = e.message; }).finally(() => { whCs.fitBusy = false; whCsPaint(); });
    return true;
  }
  if(d.whCsSite){ whCs.pick = d.whCsSite; whCsPaint(); return true; }
  return whCsClick0(b);
};
// ==== delivery 2 prototype end ====
// "1 wave" (gas sites have one; every combat, data and relic site has 2+)
whCsLiHtml = function(s){ return `<button type="button" class="wh-cs-li" data-wh-cs-site="${escapeHtml(s.n)}" aria-pressed="${escapeHtml(String(s.n === whCs.pick))}">${escapeHtml(s.n)}<span>${escapeHtml(`${s.w.length} wave${s.w.length === 1 ? '' : 's'} · up to ${whCsNum(whCsSite(s).peak)} DPS`)}</span></button>`; };
