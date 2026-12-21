// ==== NPC details (mockup, research session 2026-12-20; plan: Project claude/roadmap/npc-view-plan.md) ====
// A name that opens an NPC (npcGoHtml, any type of category 11) -> one panel over the page (npcOpen), read from EVE's own type answer through
// getType / getGroup (kept as every type is), drawn with the Fit Analyzer's card builders from an estimate-shaped object (npcEst).
const NPC_CAT = 11, NPC_D = [114, 118, 117, 116];   // DMG's order: EM, thermal, kinetic, explosive
const NPC_REP = {   // local repair effects -> layer, amount attributes (a cycle), duration, amount a second
  a: {fx: [2195, 2196, 2197, 878, 5370], amt: 631, dur: 630, ps: 1892, nfx: 6884, namt: 2635, ndur: 2633},
  s: {fx: [2192, 2193, 2194, 876, 5371], amt: 637, dur: 636, ps: 1893, nfx: 6990, namt: 2723, ndur: 2725}};
// EWAR effects: [effects, name, kind, badge, range, falloff, chance, strengths {estimate field: [attribute, factor]}, cycle]
const NPC_EW = [
  [[575, 3714], 'Stasis web', 'web', 'tackle', 514, 0, 512, {speedBonusPct: 20}], [[6743], 'Stasis web', 'web', 'tackle', 2500, 2501, 0, {speedBonusPct: 20}],
  [[563, 3713], 'Warp disruptor', 'scram', 'tackle', 103, 0, 504, {scramStrength: 105}], [[6744], 'Warp disruptor', 'scram', 'tackle', 2504, 0, 0, {scramStrength: 2510}],
  [[5928], 'Warp scrambler', 'scram', 'tackle', 103, 0, 504, {scramStrength: 105}], [[6745], 'Warp scrambler', 'scram', 'tackle', 2507, 0, 0, {scramStrength: 2509}],
  [[6691], 'Energy neutralizer', 'neut', 'drain', 98, 2452, 931, {capPerCycle: 97}, 942], [[6756], 'Energy neutralizer', 'neut', 'drain', 2520, 2521, 0, {capPerCycle: 97}, 2519],
  [[6882], 'Energy nosferatu', 'nos', 'drain', 2632, 0, 0, {capPerCycle: 90}, 2630],
  [[1879], 'Target painter', 'paint', 'disrupt', 941, 954, 935, {sigRadiusBonusPct: 554}], [[6754], 'Target painter', 'paint', 'disrupt', 2524, 2525, 0, {sigRadiusBonusPct: 554}],
  [[1878], 'Sensor dampener', 'damp', 'disrupt', 938, 950, 932, {targetingRangeMult: 237, scanResolutionMult: 565}], [[6755], 'Sensor dampener', 'damp', 'disrupt', 2528, 2529, 0, {targetingRangeBonusPct: 309, scanResolutionBonusPct: 566}],
  [[6695], 'ECM', 'ecm', 'disrupt', 936, 0, 930, {jamStrength: 238}], [[6757], 'ECM', 'ecm', 'disrupt', 2532, 2533, 0, {jamStrength: 238}],
  [[3710], 'ECM', 'npcjam', 'disrupt', 936, 953, 930, {jam: 192}],
  [[6846], 'Tracking disruptor', 'trackingDisruptor', 'disrupt', 2516, 0, 933, {opticalBonusPct: 351, trackingSpeedBonusPct: 767}], [[6747], 'Tracking disruptor', 'trackingDisruptor', 'disrupt', 2516, 2517, 0, {opticalBonusPct: 351, trackingSpeedBonusPct: 767}],
  [[6746], 'Guidance disruptor', 'guidanceDisruptor', 'disrupt', 2512, 2513, 0, {missileVelocityBonusPct: 547, flightTimeBonusPct: 596}],
  [[3852, 6165], 'Remote armor repairer', 'npcrep', 'boost', 0, 0, 1453, {hpPerCycle: 1455}, 1454], [[6741], 'Remote armor repairer', 'npcrep', 'boost', 2492, 2493, 0, {hpPerCycle: 84}, 2491],
  [[3855], 'Remote shield booster', 'npcrep', 'boost', 0, 0, 1459, {hpPerCycle: 1460}, 1458], [[6742], 'Remote shield booster', 'npcrep', 'boost', 2496, 2497, 0, {hpPerCycle: 68}, 2495]];
function npcMap(L, k){ return new Map((L || []).map(x => [x[k], x.value])); }
function npcRead(type, group, mt){
  const A = npcMap(type.dogma_attributes, 'attribute_id'), F = new Set((type.dogma_effects || []).map(x => x.effect_id)), M = npcMap(mt && mt.dogma_attributes, 'attribute_id');
  const a = (i, d = 0) => A.has(i) ? A.get(i) : d, m = (i) => M.get(i) || 0, has = (L) => L.some(i => F.has(i)), sum = (v) => v.reduce((x, y) => x + y, 0);
  const guns = [];
  if(has([10, 6995, 8088]) && a(51) > 0){ const v = NPC_D.map(i => a(64, 1) * a(i)); if(sum(v) > 0) guns.push({k: 't', name: F.has(6995) ? 'Entropic disintegrator' : F.has(8088) ? 'Chain lightning' : 'Guns', cyc: a(51) / 1000, v, opt: a(54), fall: a(158), trk: a(160), sr: a(620), ramp: F.has(6995) ? a(2734) : 0}); }
  if(has([569]) && mt && a(506) > 0){ const v = NPC_D.map(i => a(212, 1) * m(i)); if(sum(v) > 0) guns.push({k: 'm', name: mt.name, id: mt.type_id, cyc: a(506) / 1000, v, rng: m(37) * a(645, 1) * m(281) / 1000 * a(646, 1), er: m(654) * a(858, 1), ev: m(653) * a(859, 1), drf: m(1353)}); }
  const dt = NPC_D.map((_, i) => sum(guns.map(g => g.v[i] / g.cyc))), rs = (L) => L.map(i => a(i, 1));
  const L = [[a(263), rs([271, 274, 273, 272])], [a(265), rs([267, 270, 269, 268])], [a(9), rs([113, 110, 109, 111])]];
  const rep = (R) => (has(R.fx) ? (a(R.amt) && a(R.dur) ? a(R.amt) / (a(R.dur) / 1000) : a(R.ps)) : 0) + (F.has(R.nfx) && a(R.ndur) ? a(R.namt) / (a(R.ndur) / 1000) : 0);
  const ew = [];
  for(const [fx, name, kind, category, r, f, c, S, cy] of NPC_EW){
    if(!has(fx)) continue;
    const o = {name, kind, category, qty: 1, rangeM: a(r), falloffM: a(f)}; let ch = c ? a(c, 1) : 1; if(ch > 1) ch /= 100;   // a few types write 50 for 50%
    for(const [k, i] of Object.entries(S)) o[k] = a(i);
    if(o.targetingRangeMult) Object.assign(o, {targetingRangeBonusPct: (o.targetingRangeMult - 1) * 100, scanResolutionBonusPct: (o.scanResolutionMult - 1) * 100});
    if(kind === 'web' && !(o.speedBonusPct < 0)) continue;
    if(!Object.keys(S).some(k => o[k])) continue;
    if(cy) o.capPerSec = o.capPerCycle / (a(cy) / 1000), o.sec = a(cy) / 1000;
    if(kind === 'ecm') o.ecmType = 'multispectral';
    if(ch > 0 && ch < 1) o.chance = ch;
    ew.push(o);
  }
  const misc = [], sw = has([6042, 11716]) ? sum([2010, 2012, 2011, 2013].map(i => a(i))) : 0;
  if(sw) misc.push({name: 'Superweapon', severity: 'danger', qty: 1, short: `${sw.toLocaleString('en-US')} damage · ${kmText(a(2046) || a(54))} km`, note: `${sw.toLocaleString('en-US')} damage in one hit, out to ${kmText(a(2046) || a(54))} km; not in the DPS below`});
  return {id: type.type_id, n: type.name, cls: group ? group.name : '', guns, dt, dps: sum(dt), L, repA: rep(NPC_REP.a), repS: rep(NPC_REP.s), rech: a(479), ew, misc, sig: a(552), v: a(37), vo: a(508), orb: a(416) || a(2786), res: a(564), lk: a(192), nodr: a(1855), sen: Math.max(a(208), a(209), a(210), a(211))};
}
// what the page's own card builders read (estimateHpAndDps's names)
function npcEst(N){
  const avg = (r) => r.reduce((x, y) => x + y, 0) / 4, ehp = ([hp, r]) => Math.round(hp / avg(r)), pct = (r) => Object.fromEntries(DMG.map((d, i) => [d, Math.round((1 - r[i]) * 100)]));
  const [s, ar, h] = N.L, e = N.L.map(ehp), dr = (x, r) => Math.round(x / avg(r));
  const pas = s[0] && N.rech ? dr(2.5 * s[0] / (N.rech / 1000), s[1]) : 0, act = s[0] && N.repS ? dr(N.repS, s[1]) : 0;
  return {rawShieldHP: s[0], rawArmorHP: ar[0], rawHullHP: h[0], shieldHP: e[0], armorHP: e[1], hullHP: e[2], totalHP: e[0] + e[1] + e[2], shieldResPct: pct(s[1]), armorResPct: pct(ar[1]), hullResPct: pct(h[1]),
    tankStyle: {shield: s[0] ? {passiveDps: pas, activeDps: act || null, breakPointDps: pas + act} : null, armor: N.repA ? {sustainedDps: dr(N.repA, ar[1])} : null}, ewarModules: N.ew, miscTraits: N.misc};
}
// ---- the cards that aren't a ship's
function npcTileHtml(k, v, sub, full, cls){ return `<div class="estimate-stat"><span class="estimate-label${escapeHtml(cls || '')}">${escapeHtml(k)}</span><span class="estimate-value">${escapeHtml(v)}</span>${sub ? ctxHtml(sub, 'estimate-sub', full || '') : ''}</div>`; }
const npcNum = (x) => Math.round(x).toLocaleString('en-US');
function npcCardHtml(f, key, sum, body){ return !cardIsOpen(f, key) ? collapsedCardHtml(key, sum) : `<div class="fit-summary"><div class="card-head">${cardLabelHtml(key)}</div>${body}</div>`; }
function npcWeakHtml(f, N){   // the page's own rule: resists weighted by HP over the layers; types within a point of each other count as one
  const T = N.L.reduce((x, l) => x + l[0], 0) || 1, w = Object.fromEntries(DMG.map((d, i) => [d, N.L.reduce((x, l) => x + l[0] * l[1][i], 0) / T]));
  const top = Math.max(...Object.values(w)), best = DMG.filter(d => top - w[d] < 0.0101), res = Math.round((1 - top) * 100), weak = DMG.reduce((x, y) => w[y] > w[x] ? y : x), sec = secondWeakestOf(w, weak);
  const even = best.length === 4, sz = sizeClassFromSignature(N.sig, N.cls), dr = droneRecommendation(weak, sz.droneSizes), t = buildTurretRecs(weak, sec);
  for(const k of ['laser', 'hybrid', 'projectile']) if(!t[k] || t[k].fallbackTo) t[k] = best.map(d => TURRET_RECS[d][k]).find(Boolean) || t[k];   // tied types: any of them is a direct answer
  const badges = even ? '<b class="npc-even">No weak spot</b>' : best.map(d => `<span class="dmg-badge lg ${escapeHtml(d)}">${escapeHtml(DMG_FULL[d])}</span>`).join('');
  const sub = even ? `${res}% resist overall to all four damage types` : best.length > 1 ? `${res}% resist` : `least resisted overall (${res}% resist)`;
  const tile = (k, v, s, full) => `<div class="rec-stat"><span class="rec-label">${escapeHtml(k)}</span><span class="rec-value" title="${escapeHtml(v)}">${escapeHtml(v)}</span>${s ? ctxHtml(s, 'rec-sub', full || '') : ''}</div>`;
  const size = N.sig > 0 ? `for a ${npcNum(N.sig)} m signature` : '', dSub = N.nodr > 0 ? `won’t shoot drones under ${npcNum(N.nodr)} m` : size, dFull = N.nodr > 0 ? `It won’t shoot drones whose signature is under ${npcNum(N.nodr)} m (EVE’s data). Drone size ${size || 'by its group'}.` : '';
  const tiles = even ? tile('Drones', `${sz.droneSizes[0].charAt(0).toUpperCase() + sz.droneSizes[0].slice(1)}`, dSub, dFull) + tile('Ammo', 'Your highest damage', 'the damage type makes no difference')
    : tile('Drone', `${dr.primary.name} (${dr.primary.size})`, dSub, dFull) + tile('Missile', best.map(d => RECS[d].missile.replace(/ \(.*/, '')).join(' or ')) + turretRecTileHtml('Laser', t.laser, weak, sec) + turretRecTileHtml('Hybrid', t.hybrid, weak, sec) + turretRecTileHtml('Projectile', t.projectile, weak, sec);
  return npcCardHtml(f, 'weak', even ? `No weak spot (${res}% to all four)` : `${best.map(d => DMG_FULL[d]).join(', ')} (${res}% resist)`,
    `<div class="weakness-highlight"><div class="weakness-badge-row">${badges}<span class="weak-least">${ctxHtml(sub)}</span></div><div class="rec-grid">${tiles}</div></div>`);
}
function npcGunHtml(g){
  const d = g.v.reduce((x, y) => x + y, 0) / g.cyc;
  const r = g.k === 'm' ? {kind: 'missile', travelDistanceM: g.rng} : {kind: 'turret', optimalM: g.opt, falloffM: g.fall}, T = weaponRangeText(r);
  const ex = g.k === 'm' ? `explosion ${npcNum(g.er)} m, ${npcNum(g.ev)} m/s` : g.trk ? `tracking ${+g.trk.toFixed(3)}` : '';
  const cyc = `every ${+g.cyc.toFixed(1)} s`, line = [T.short, cyc, ex].filter(Boolean).join(' · ');
  return `<div class="firepower-row">${g.id ? eveTypeIconHtml(g.id, g.name, 'fp-eve-icon', firepowerIconSvg('weapon')) : firepowerIconSvg('weapon')}<span class="fp-name"><span class="fp-name-t">${escapeHtml(g.name)}</span>${ctxHtml(line, 'fp-sub', `${T.full} · ${cyc}${ex ? ` · ${ex}` : ''}`)}</span><span class="fp-dps">${escapeHtml(npcNum(d))}</span></div>`;
}
function npcFpHtml(f, N){
  if(!N.guns.length) return npcCardHtml(f, 'fp', 'no damage in EVE’s data', '<p class="wh-cs-p">No weapons in EVE’s data for this one.</p>');
  const vol = N.guns.reduce((x, g) => x + g.v.reduce((y, z) => y + z, 0), 0), ramp = N.guns.find(g => g.ramp), top = ramp ? N.dps + ramp.v.reduce((x, y) => x + y, 0) / ramp.cyc * ramp.ramp : 0;
  const far = Math.max(...N.guns.map(g => g.k === 'm' ? g.rng : g.opt + g.fall));
  return npcCardHtml(f, 'fp', `${npcNum(N.dps)} DPS · ${npcNum(vol)} volley`,
    `<div class="estimate-box">${npcTileHtml('Total DPS', npcNum(N.dps), ramp ? `ramps up to ${npcNum(top)}` : 'raw, all of it landing')}${npcTileHtml('Volley', npcNum(vol), 'all at once')}${npcTileHtml('Reaches', `${kmText(far)} km`, 'its longest range', 'Its longest reach: missile flight range, or a gun’s optimal plus one falloff')}</div>`
    + `<div class="npc-dt" role="img" aria-label="${escapeHtml(DMG.map((d, i) => `${DMG_FULL[d]} ${npcNum(N.dt[i])}`).join(', '))}">${DMG.map((d, i) => `<span><i class="fill-${escapeHtml(d)}" style="width:${Number((N.dt[i] / Math.max(...N.dt) * 100).toFixed(0))}%"></i><em>${escapeHtml(DMG_LABEL[d])}</em><b>${escapeHtml(npcNum(N.dt[i]))}</b></span>`).join('')}</div>`
    + `<div class="firepower-strip">${N.guns.slice().sort((x, y) => y.v.reduce((p, q) => p + q, 0) / y.cyc - x.v.reduce((p, q) => p + q, 0) / x.cyc).map(npcGunHtml).join('')}</div>`);
}
function npcNavHtml(f, N){
  const still = !(N.v > 0);
  return npcCardHtml(f, 'nav', `${still ? 'doesn’t move' : `${npcNum(N.v)} m/s`} · ${npcNum(N.sig)} m signature`,
    `<div class="estimate-box">${npcTileHtml('Speed', still ? '—' : `${npcNum(N.v)} m/s`, still ? 'it doesn’t move' : N.vo ? `${npcNum(N.vo)} m/s in orbit` : '', N.vo ? 'Full speed while it closes in; the slower one when it isn’t chasing' : '')}${npcTileHtml('Orbit', !still && N.orb ? `${kmText(N.orb)} km` : '—', still ? '' : 'the distance it keeps')}${npcTileHtml('Signature', N.sig > 0 ? `${npcNum(N.sig)} m` : '—')}</div>`
    + `<div class="estimate-box">${npcTileHtml('Scan resolution', N.res ? `${npcNum(N.res)} mm` : '—')}${npcTileHtml('Locks', N.lk ? `${npcNum(N.lk)} target${N.lk === 1 ? '' : 's'}` : '—')}${npcTileHtml('Sensor strength', N.sen ? npcNum(N.sen) : '—', 'against your ECM')}</div>`);
}
// ---- the panel
var npcV = {el: null, id: 0, N: null, err: '', gen: 0, from: null, f: {npc: true, cardOpen: undefined}};
function npcGoHtml(id, name){ return `<button type="button" class="gd-go npc-go" data-npc="${Number(id)}" title="${escapeHtml(`${name}: damage, EWAR, HP, speed`)}">${escapeHtml(name)}</button>`; }
function npcLinkTxt(t, ships){   // a sentence naming ships: one pass, so a name twice is two buttons and never matched inside a button's own HTML
  if(!ships.length) return escapeHtml(t);
  const by = new Map(ships.map(s => [s.n, s.id])), rx = new RegExp('(' + [...by.keys()].map(n => n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).sort((a, b) => b.length - a.length).join('|') + ')');
  return t.split(rx).map((x, i) => i % 2 ? npcGoHtml(by.get(x), x) : escapeHtml(x)).join('');
}
function npcHeadHtml(){
  const N = npcV.N;
  return `<div class="npc-h"><span class="npc-ico"><img src="https://images.evetech.net/types/${Number(npcV.id)}/render?size=64" alt="" data-imgfail="remove"></span><span class="npc-t"><b>${escapeHtml(N ? N.n : npcV.name)}</b>${N ? ctxHtml(`${N.cls} · type ${N.id}`) : ''}</span><span class="npc-r">${infoBtnHtml('npc')}<button type="button" class="x-close" data-npc-x aria-label="Close" title="Close (Esc)">×</button></span></div>`;
}
function npcBodyHtml(){
  const N = npcV.N, f = npcV.f;
  if(!N) return `<div class="npc-b"><p class="wh-cs-p">${npcV.err ? escapeHtml(npcV.err) : '<span class="busy-spin" aria-hidden="true"></span> Reading it from EVE…'}</p></div>`;
  if(!(N.L[0][0] + N.L[1][0] + N.L[2][0] > 0)) return '<div class="npc-b"><p class="wh-cs-p">EVE’s data has no stats for this one.</p></div>';
  const e = npcEst(N);
  return `<div class="npc-b npc-cols"><div>${npcWeakHtml(f, N)}${ewarCardHtml(f, e)}${npcNavHtml(f, N)}</div><div>${npcFpHtml(f, N)}${resistanceCardHtml(f, e)}</div></div>`;
}
function npcPaint(){
  const el = npcV.el; if(!el || el.hidden) return;
  el.setAttribute('aria-label', `${npcV.N ? npcV.N.n : npcV.name} details`);
  el.innerHTML = npcHeadHtml() + npcBodyHtml();
  wireCardToggles(el, npcV.f, npcPaint);
}
async function npcOpen(id, b){
  if(!npcV.el){ const d = document.createElement('div'); d.className = 'npc-v'; d.setAttribute('role', 'dialog'); d.hidden = true; document.body.appendChild(d); npcV.el = d; }
  const gen = ++npcV.gen; Object.assign(npcV, {id, name: b ? b.textContent.trim() : '', N: null, err: '', from: b || null}); npcV.el.hidden = false; npcPaint(); npcV.el.scrollTop = 0;
  npcV.el.querySelector('[data-npc-x]').focus({preventScroll: true});
  try{
    const t = await getType(id), g = await getGroup(t.group_id), m = (t.dogma_attributes || []).find(x => x.attribute_id === 507), mt = m && m.value > 0 ? await getType(m.value) : null;
    if(gen !== npcV.gen) return; npcV.N = npcRead(t, g, mt);
  }catch(e){ if(gen !== npcV.gen) return; npcV.err = withCode(`Its details couldn’t be read (${e.message}). Press its name again to retry.`, errorCodeOf(e)); }
  const had = npcV.el.contains(document.activeElement); npcPaint(); if(had) npcV.el.querySelector('[data-npc-x]').focus({preventScroll: true});
}
function npcClose(back){
  if(!npcV.el || npcV.el.hidden) return false;
  npcV.gen++; npcV.el.hidden = true; npcV.el.innerHTML = '';
  if(back){ let b = npcV.from; if(b && !b.isConnected) b = [...document.querySelectorAll(`button[data-npc="${Number(npcV.id)}"]`)].find(x => x.offsetParent) || null; if(b) b.focus({preventScroll: true}); }
  return true;
}
(function npcInit(){
  if(typeof document === 'undefined' || !document.addEventListener || typeof window === 'undefined' || !window.addEventListener) return;   // LESSON #36: stub DOM
  document.addEventListener('click', (ev) => { const t = ev.target.closest && ev.target.closest('button[data-npc], [data-npc-x]'); if(!t) return; if(t.dataset.npc) npcOpen(Number(t.dataset.npc), t); else npcClose(true); });
  document.addEventListener('pointerdown', (ev) => { if(npcV.el && !npcV.el.hidden && !npcV.el.contains(ev.target) && !(ev.target.closest && ev.target.closest('button[data-npc]'))) npcClose(false); }, true);
  window.addEventListener('keydown', (ev) => {   // before the tabs' own Escape (document, capture): this panel is on top
    if(ev.key !== 'Escape' || !npcV.el || npcV.el.hidden) return;
    ev.preventDefault(); ev.stopPropagation(); const d = npcV.el.querySelector('details.info-pop[open]'); if(d){ d.open = false; d.querySelector('summary').focus(); } else npcClose(true);
  }, true);
})();
// ==== NPC details end ====
