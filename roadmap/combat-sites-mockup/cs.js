// ==== combat sites guide (research mockup 2026-12-12; the owner: "provides information on combat sites by wh class > site name. would include
// dps/tank required. summarizing what the site entails and how best to approach it. add a "triggers" view ..."). Data: data/wh-sites.json, made by
// tools/gen_wh_sites.py from the hand-kept tools/wh_sites.txt (waves and triggers players reported, EVE University wiki) and CCP's Sleeper stats.
// Loaded the first time the pop-up opens (the owner: "Separate file, on first open (Recommended)").
const WH_CS_SVG = WH_SG_ICON['Combat Site'];   // the header button: the Signatures list's combat site icon
const WH_CS_URL = 'data/wh-sites.json', WH_CS_CLS = ['c1', 'c2', 'c3', 'c4', 'c5', 'c6'], WH_CS_KEY = 'tvWhCsDps';
const WH_CS_KIND = {a: ['Combat sites', 'Combat site'], d: ['Data sites', 'Data site'], r: ['Relic sites', 'Relic site']};
const WH_CS_SZ = {f: 'frigate', c: 'cruiser', b: 'battleship', s: 'sentry tower'};
const WH_CS_DPS0 = {c1: 150, c2: 300, c3: 500, c4: 800, c5: 1500, c6: 2500};   // Your DPS before you type one (per class)
var whCs = {data: null, busy: false, err: '', cls: '', pick: '', view: 'site', dps: null};
function whCsPop(){ return whS && whS.el ? whS.el.querySelector('.wh-pop[data-pop="sites"]') : null; }
function whCsHeadHtml(){ return `<div class="wh-poph">Combat sites: what’s in them, how to run them<span class="hm-hr">${infoBtnHtml('whmap#sites')}<button type="button" class="x-close" data-wh-popx aria-label="Close" title="Close (Esc)">×</button></span></div>`; }
function whCsOpen(){
  const f = whCsFocus(); whCs.cls = f || whCs.cls || 'c1'; whCs.pick = ''; whCs.view = 'site';
  if(!whCs.data && !whCs.busy) whCsLoad();
  whCsPaint();
}
async function whCsLoad(){
  whCs.busy = true; whCs.err = '';
  try{
    const d = typeof WH_CS_MOCK !== 'undefined' ? WH_CS_MOCK : await (await fetch(WH_CS_URL)).json();
    if(!d || d.v !== 1 || !Array.isArray(d.ships) || !Array.isArray(d.sites)) throw new Error('bad file');
    whCs.data = d;
  }catch(e){ whCs.err = 'The site list didn’t load. Close this and open it again to retry.'; }
  whCs.busy = false; whCsPaint();
}
function whCsFocus(){ const id = whFocus(); if(id === null || id === undefined || !whIsJ(id)) return ''; const c = whCls(id); return WH_CS_CLS.includes(c) ? c : ''; }
function whCsDps(){   // per class, kept in this browser (tvWhCsDps {v: 1, c1: 400, …}; a new key)
  if(whCs.dps === null){ const o = whJson(WH_CS_KEY) || {}; whCs.dps = {}; for(const c of WH_CS_CLS) if(Number.isInteger(o[c]) && o[c] > 0 && o[c] < 1e6) whCs.dps[c] = o[c]; }
  return whCs.dps[whCs.cls] || WH_CS_DPS0[whCs.cls];
}
// ---- the figures (all from CCP's stats; a range "0-2" counts as its top: the worst case)
function whCsShip(i){ return whCs.data.ships[i]; }
function whCsWave(w){
  let dps = 0, ehp = 0, neut = 0, scr = 0, web = false, rrAll = 0;
  for(const [, n, i] of w){ const s = whCsShip(i); dps += n * s.dps; ehp += n * s.ehp; neut += n * s.neut; scr = Math.max(scr, s.scr); web = web || s.web > 0; rrAll += n * s.rr; }
  let brk = 0, who = -1;   // the most raw DPS one ship needs to die: its own repair plus every other repairer in the wave, over its armour resonance
  for(const [, , i] of w){ const s = whCsShip(i); if(s.c === 's') continue; const need = (s.rep + rrAll - s.rr) / s.arm; if(need > brk){ brk = need; who = i; } }
  return {dps, ehp, neut, scr, web, rr: rrAll > 0, brk: Math.round(brk), who};
}
function whCsSite(s){
  const W = s.w.map(whCsWave); let pk = 0;
  W.forEach((x, k) => { if(x.dps > W[pk].dps) pk = k; });
  const at = (f) => W.map((x, k) => f(x) ? k + 1 : 0).filter(Boolean);
  return {W, pk, peak: W[pk].dps, ehp: W.reduce((a, x) => a + x.ehp, 0), brk: Math.max(...W.map(x => x.brk)), brkAt: W.reduce((b, x, k) => x.brk > W[b].brk ? k : b, 0),
    neut: Math.max(...W.map(x => x.neut)), neutAt: at(x => x.neut > 0), scrAt: at(x => x.scr === 2), disAt: at(x => x.scr === 1), webAt: at(x => x.web), rrAt: at(x => x.rr)};
}
// the kill order (the owner: "A rule from CCP data (Recommended)": scram, web, neut first, then repairers, then the biggest damage; the trigger last)
function whCsOrder(w){
  const g = (s) => s.scr || s.web || s.neut ? 0 : s.rr ? 1 : 2;
  return w.map((l, k) => [l, k]).sort(([a], [b]) => {
    const A = whCsShip(a[2]), B = whCsShip(b[2]);
    return a[3] - b[3] || g(A) - g(B) || B.scr - A.scr || B.neut - A.neut || B.dps - A.dps;
  }).map(([l]) => l);
}
function whCsShipLine(F){   // a rule of thumb from the peak wave's damage (this page's wording, not the wiki's)
  const p = F.peak;
  return p < 250 ? 'a T1 cruiser' : p < 450 ? 'a T1 battlecruiser' : p < 600 ? 'a battlecruiser or a T3 cruiser' : p < 1700 ? 'a battleship or T3 cruiser with a strong tank; two make it easy'
    : p < 3500 ? 'a small fleet: battleships or T3 cruisers with logistics' : 'a fleet with logistics (capitals bring more Sleepers)';
}
// ---- drawing
const whCsK = (n) => n >= 1e6 ? (n / 1e6).toFixed(n >= 1e7 ? 0 : 1) + ' M' : n >= 1e3 ? Math.round(n / 1e3) + 'k' : String(Math.round(n));
const whCsNum = (n) => Math.round(n).toLocaleString('en-US');
const whCsWv = (a) => !a.length ? '' : a.length === 1 ? `wave ${a[0]}` : `waves ${a.slice(0, -1).join(', ')} and ${a[a.length - 1]}`;
function whCsN(lo, hi){ return lo === hi ? String(hi) : `${lo}–${hi}`; }
function whCsClsBtnHtml(c){ return `<button type="button" data-wh-cs-cls="${escapeHtml(c)}" aria-pressed="${escapeHtml(String(c === whCs.cls))}">${escapeHtml(c.toUpperCase())}</button>`; }
function whCsClsBtnsHtml(){ return WH_CS_CLS.map(whCsClsBtnHtml).join(''); }
function whCsFocusHtml(){ const f = whCsFocus(); return f ? `<span class="wh-note">In focus: ${escapeHtml(whName(whFocus()))} (${escapeHtml(f.toUpperCase())}).</span>` : ''; }
function whCsTopHtml(){ return `<div class="wh-ty-top"><div class="dmg-seg hm-seg" role="group" aria-label="Wormhole class">${whCsClsBtnsHtml()}</div>${whCsFocusHtml()}</div>`; }
function whCsLiHtml(s){ return `<button type="button" class="wh-cs-li" data-wh-cs-site="${escapeHtml(s.n)}" aria-pressed="${escapeHtml(String(s.n === whCs.pick))}">${escapeHtml(s.n)}<span>${escapeHtml(`${s.w.length} waves · up to ${whCsNum(whCsSite(s).peak)} DPS`)}</span></button>`; }
function whCsKindHtml(k){
  const L = whCs.data.sites.filter(s => s.c === Number(whCs.cls.slice(1)) && s.k === k);
  return L.length ? `<div class="wh-sub">${escapeHtml(WH_CS_KIND[k][0])}</div>` + L.map(whCsLiHtml).join('') : '';
}
function whCsKindsHtml(){ return ['a', 'd', 'r'].map(whCsKindHtml).join(''); }
function whCsListHtml(){ return `<div class="wh-cs-list">${whCsKindsHtml()}</div>`; }
function whCsYouHtml(s, F){
  const d = whCsDps(), min = F.ehp / d / 60, held = F.W.map((x, k) => x.brk > d ? k + 1 : 0).filter(Boolean);
  const t = `Clears in about ${min < 1 ? 'a minute' : Math.round(min) + ' min'} of shooting`;
  const r = held.length ? ` · their repairs hold ${whCsWv(held)} until about ${whCsNum(Math.max(...held.map(k => F.W[k - 1].brk)))} DPS` : ' · beats every wave’s repairs';
  return `<div class="wh-cs-you"><label>Your DPS <input type="text" inputmode="numeric" maxlength="6" spellcheck="false" data-wh-cs-dps value="${escapeHtml(String(d))}" aria-label="Your DPS"></label><span class="wh-note" data-wh-cs-res>${escapeHtml(t + r)}</span></div>`;
}
function whCsSumHtml(s, F){
  const esc = s.esc.length ? `, plus ${s.esc.length} capital escalations` : '';
  const kind = s.k === 'a' ? '' : s.k === 'd' ? ' guarding the data cans' : ' guarding the relic cans';
  const ew = [F.neutAt.length ? `Neuts in ${whCsWv(F.neutAt)} (up to ${whCsNum(F.neut)} GJ/s together).` : '',
    F.scrAt.length ? `Scrams in ${whCsWv(F.scrAt)}: no MWD and no warping out.` : F.disAt.length ? `Warp disruption in ${whCsWv(F.disAt)}.` : '',
    F.webAt.length ? `Webs in ${whCsWv(F.webAt)}.` : '', F.rrAt.length ? `Remote repairs in ${whCsWv(F.rrAt)}.` : ''].filter(Boolean).join(' ');
  return `<p class="wh-cs-p">${escapeHtml(`${s.w.length} waves of Sleepers${kind}${esc}. Hardest wave: ${F.pk + 1}, ${whCsNum(F.peak)} DPS. About ${whCsK(F.ehp)} HP to shoot through in all. ${ew}`)}</p>`;
}
function whCsLisHtml(li){ return li.map(x => `<li>${escapeHtml(x)}</li>`).join(''); }
function whCsHowHtml(s, F){
  const li = [`Ship: ${whCsShipLine(F)}.`, 'Tank all four damage types: Sleepers mix EM and thermal (guns) with kinetic and explosive (missiles), about half each.'];
  if(F.neutAt.length) li.push(F.neut >= 20 ? 'Neuts: a passive or cap-stable tank.' : 'Some neut pressure: keep an eye on your capacitor.');
  if(F.scrAt.length) li.push(`Kill the scramblers first in ${whCsWv(F.scrAt)}; until they die you can’t warp off.`);
  li.push(s.rand ? 'Triggers are random: the next wave can come at any kill.' : 'In each wave, shoot the trigger last: the next wave comes when it dies.');
  for(const [w, t] of s.act) li.push(`Wave ${w + 1}: ${t}.`);
  if(s.esc.length) li.push(`Leave capitals home unless you want more: one on grid brings ${s.esc.map(e => e.map(([, n, i]) => `${n}× ${whCsShip(i).n}`).join(', ')).join(', then ')}.`);
  if(s.note) li.push(s.note.charAt(0).toUpperCase() + s.note.slice(1) + '.');
  return `<ul class="wh-cs-ul">${whCsLisHtml(li)}</ul>`;
}
function whCsSrcHtml(s){
  const u = 'https://wiki.eveuniversity.org/' + encodeURIComponent(s.n.replace(/ /g, '_'));
  return `<span class="wh-note">Waves and triggers as players report them (<a href="${escapeHtml(u)}">EVE University wiki ↗</a>, page edited ${escapeHtml(s.ed)}); damage, HP and EWAR from EVE’s game data.</span>`;
}
function whCsTagsHtml(s){
  const t = [];
  if(s.scr === 2) t.push(['d-hi', 'Scram']); else if(s.scr === 1) t.push(['d-hi', 'Disrupt']);
  if(s.web) t.push(['d-mid', 'Web']); if(s.neut) t.push(['d-mid', 'Neut']); if(s.rr) t.push(['d-lo', 'Remote reps']);
  return t.map(([c, x]) => `<span class="wh-sc ${escapeHtml(c)}">${escapeHtml(x)}</span>`).join('');
}
function whCsTrgHtml(tr, rand){ return tr && !rand ? '<span class="wh-sc d-sp">Trigger: last</span>' : ''; }
function whCsRowHtml([lo, hi, i, tr], rand){
  const s = whCsShip(i);
  return `<li>${escapeHtml(`${whCsN(lo, hi)}× ${s.n}`)} <span>${escapeHtml(`${WH_CS_SZ[s.c]} · ${whCsNum(s.dps)} DPS · ${whCsK(s.ehp)} HP each`)}</span>${whCsTagsHtml(s)}${whCsTrgHtml(tr, rand)}</li>`;
}
function whCsRowsHtml(w, rand){ return whCsOrder(w).map(l => whCsRowHtml(l, rand)).join(''); }
function whCsWaveHtml(w, k, F, head, rand){
  const x = whCsWave(w), rep = x.brk ? ` · reps need ${whCsNum(x.brk)} DPS` : '';
  return `<div class="wh-cs-w"><div class="wh-cs-wh">${escapeHtml(head)}<span>${escapeHtml(`${whCsNum(x.dps)} DPS · ${whCsK(x.ehp)} HP${rep}`)}</span></div><ol class="wh-cs-ol">${whCsRowsHtml(w, rand)}</ol></div>`;
}
function whCsTrigHtml(s, F){
  const out = [];
  if(s.rand) out.push('<span class="wh-note">Triggers are random here: kill in this order anyway.</span>');
  else out.push('<span class="wh-note">Kill order: scram, web and neut first, then remote repairers, then the most damage; the trigger last.</span>');
  s.w.forEach((w, k) => { out.push(whCsWaveHtml(w, k, F, `Wave ${k + 1}`, s.rand)); const a = s.act.find(([n]) => n === k); if(a) out.push(`<span class="wh-note">${escapeHtml(`Then: ${a[1]}.`)}</span>`); });
  s.esc.forEach((w, k) => out.push(whCsWaveHtml(w, k, F, `${k ? '2nd' : '1st'} capital escalation`, true)));
  return out.join('');
}
function whCsViewBtnHtml([v, l]){ return `<button type="button" data-wh-cs-view="${escapeHtml(v)}" aria-pressed="${escapeHtml(String(v === whCs.view))}">${escapeHtml(l)}</button>`; }
function whCsViewsHtml(){ return [['site', 'Site'], ['trig', 'Triggers']].map(whCsViewBtnHtml).join(''); }
function whCsBackHtml(){ return `<button type="button" class="wh-cs-back" data-wh-cs-back>‹ All ${escapeHtml(whCs.cls.toUpperCase())} sites</button>`; }
function whCsDetHeadHtml(s){ return `<div class="wh-cs-h">${escapeHtml(s.n)}<span class="wh-sc d-x">${escapeHtml(WH_CS_KIND[s.k][1])}</span><div class="dmg-seg hm-seg" role="group" aria-label="View">${whCsViewsHtml()}</div></div>`; }
function whCsBrkHtml(F){ return F.brk ? `<b>${escapeHtml(whCsNum(F.brk))} DPS</b> on one ship (${escapeHtml(`wave ${F.brkAt + 1}`)})` : 'no repairs worth breaking'; }
function whCsKeyHtml(s, F){
  return `<dl class="wh-cs-k"><dt>Hardest wave</dt><dd><b>${escapeHtml(whCsNum(F.peak))} DPS</b> (${escapeHtml(`wave ${F.pk + 1}`)}), all four damage types</dd>`
    + `<dt>To break reps</dt><dd>${whCsBrkHtml(F)}</dd><dt>HP in all</dt><dd>${escapeHtml(whCsK(F.ehp))}</dd><dt>Blue loot</dt><dd>${escapeHtml(whCsK(s.isk))} ISK</dd></dl>`;
}
function whCsSiteHtml(s, F){ return whCsKeyHtml(s, F) + whCsYouHtml(s, F) + whCsSumHtml(s, F) + '<div class="wh-sub">How to run it</div>' + whCsHowHtml(s, F); }
function whCsBodyHtml(s, F){ return whCs.view === 'trig' ? whCsTrigHtml(s, F) : whCsSiteHtml(s, F); }
function whCsDetHtml(){
  const s = whCs.data.sites.find(x => x.n === whCs.pick);
  if(!s) return '<div class="wh-cs-det"><span class="wh-note">Pick a site for its waves, what it takes and how to run it.</span></div>';
  const F = whCsSite(s);
  return `<div class="wh-cs-det">${whCsBackHtml()}${whCsDetHeadHtml(s)}${whCsBodyHtml(s, F)}${whCsSrcHtml(s)}</div>`;
}
function whCsPaint(){
  const p = whCsPop(); if(!p || p.hidden) return;
  const b = p.querySelector('[data-wh-cs-body]');
  if(!whCs.data){ b.innerHTML = `<span class="wh-note">${escapeHtml(whCs.err || 'Loading the site list…')}</span>`; return; }
  b.innerHTML = whCsTopHtml() + `<div class="${escapeHtml(whCs.pick ? 'wh-cs has' : 'wh-cs')}">${whCsListHtml()}${whCsDetHtml()}</div>`;
}
function whCsClick(b){
  const d = b.dataset;
  if(d.whCsCls){ whCs.cls = d.whCsCls; whCs.pick = ''; whCs.view = 'site'; whCsPaint(); return true; }
  if(d.whCsSite){ whCs.pick = d.whCsSite; whCsPaint(); return true; }
  if(d.whCsView){ whCs.view = d.whCsView; whCsPaint(); return true; }
  if(d.whCsBack !== undefined){ whCs.pick = ''; whCsPaint(); return true; }
  return false;
}
function whCsInput(f){
  const v = Math.round(Number(f.value)); if(!(v > 0)) return;
  whCsDps(); whCs.dps[whCs.cls] = Math.min(v, 999999); whPut(WH_CS_KEY, Object.assign({v: 1}, whCs.dps));
  const s = whCs.data.sites.find(x => x.n === whCs.pick), o = f.closest('.wh-cs-you'); if(!s || !o) return;
  const n = document.createElement('div'); n.innerHTML = whCsYouHtml(s, whCsSite(s)); o.querySelector('[data-wh-cs-res]').replaceWith(n.querySelector('[data-wh-cs-res]'));
}
// ==== combat sites guide end ====
