// The send items of claude/roadmap/wh-route-send-plan.md, a shorter copy of claude/roadmap/route-send-mockup/proto.js (its Routes-row button and the
// destination, EXIT and ENTRANCE tags on Intel's map are left out). A route runs from where you are, through your chain's holes; EVE gets its next stretch of gates.
const MKS = {via: new Set(), sent: [], note: null, cache: new Map()};
function mkRuns(hops){ const o = []; let c = null; for(const h of hops){ if(h.kind === 'hole'){ c = null; continue; } if(!c) o.push(c = [h.a]); c.push(h.b); } return o; }
function mkPlan(id){
  const S = whS, me = S.last; if(me === null) return null;
  const key = me + ':' + id + ':' + S.st.links.length; if(MKS.cache.has(key)) return MKS.cache.get(key);
  const R = whRtState(), keep = {pins: R.pins, from: R.from, key: R.key, res: R.res};
  R.pins = [id]; R.from = null; R.key = ''; let row = null;
  try{ row = ((whRtRows() || {}).out || []).find(r => r.kind === 'pin'); }finally{ Object.assign(R, keep); }
  let p = null;
  if(row && row.here) p = {here: true, legs: [], holes: 0, hops: []};
  else if(row && !row.none){ const a = row.hops.findIndex(h => h.kind !== 'hole'); let b = a; while(b >= 0 && b < row.hops.length && row.hops[b].kind !== 'hole') b++;
    const st = a < 0 ? [] : row.hops.slice(a, b); p = {hops: row.hops, holes: a < 0 ? row.hops.length : a, start: st.length ? st[0].a : row.hops[row.hops.length - 1].b, legs: st.map(h => h.b), end: st.length ? st[st.length - 1].b : null, runs: mkRuns(row.hops)}; }
  if(MKS.cache.size > 200) MKS.cache.clear(); MKS.cache.set(key, p); return p;
}
const mkN = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
function mkWay(id, p){
  if(!p) return 'No way there from where you are.';
  if(p.here) return 'You’re here.';
  if(!p.legs.length) return `By wormhole only (${mkN(p.holes, 'hole')}): nothing for EVE to route.`;
  const g = mkN(p.legs.length, 'jump');
  if(p.holes) return `${mkN(p.holes, 'hole')}, out at ${whName(p.start)}, then ${g} by gate${p.end !== id ? ` to ${whName(p.end)}, back into the chain` : ''}`;
  const left = p.hops.length - p.legs.length; return p.end !== id ? `${g} by gate to ${whName(p.end)}, your way into the chain${left > 1 ? `; ${left} more jumps after it` : ''}` : `${g} by gate`;
}
function mkBtns(id, inTip){
  const p = mkPlan(id), ok = !!(p && p.legs.length), tv = ok ? itRpToTvWhy() : '', to = ok && p.end !== id ? ` <span>${escapeHtml('to ' + whName(p.end))}</span>` : '';
  return `${itRpToHtml(inTip)}<div class="it-rp-btns mk-send"><div class="mk-way">${escapeHtml(mkWay(id, p))}</div>`
    + `<button type="button" role="menuitem" class="wh-mi mk-i" data-mk-go="eve" data-mk-id="${Number(id)}"${ok ? '' : ' disabled'}>Send destination to EVE${to} <span>(EVE's route)</span></button>`
    + `<button type="button" role="menuitem" class="wh-mi mk-i" data-mk-go="tv" data-mk-id="${Number(id)}"${ok && !tv ? '' : ' disabled'}>Send destination to EVE${to} <span>(Threat Vector's route)</span>${tv ? `<small>${escapeHtml(tv)}</small>` : ok ? `<small>${escapeHtml(mkN(p.legs.length, 'waypoint') + (p.holes ? ' from ' + whName(p.start) : ''))}</small>` : ''}</button></div>`;
}
{ const h0 = whMenuHtml; whMenuHtml = (n) => { const h = h0(n), k = h.indexOf('<button type="button" class="wh-mi" role="menuitem" data-wh-m="lock"'); return h.slice(0, k) + `<div class="mk-sec">${mkBtns(n, false)}</div>` + h.slice(k); }; }
{ const b0 = itRpBtnsHtml; itRpBtnsHtml = (i, inTip) => { const h = b0(i, inTip); if(!whInJ()) return h;
  const k = h.indexOf('data-it-rp-av'), cut = h.lastIndexOf('<button', k), own = mkBtns(itGraphGet().ids[i], inTip); return own.slice(0, -6) + h.slice(cut); }; }
{ const s0 = itRpHereSys; itRpHereSys = () => whInJ() ? whS.last : s0(); }
{ const n0 = itSysName; itSysName = (id) => whIsJ(id) ? whName(id) : n0(id); }
function mkMenu(id, x, y, opener){
  mkMenuClose(); const m = document.createElement('div'); m.className = 'it-rp-menu ctx-menu'; m.id = 'mkMenu'; m.setAttribute('role', 'menu'); m.setAttribute('aria-label', whName(id)); document.body.appendChild(m);
  m.mkFill = () => { m.innerHTML = `<div class="it-rp-mh"><b>${escapeHtml(whName(id))}</b></div><div class="mk-scroll">${mkBtns(id, false)}${fvExtraHtml(id)}</div>`; m.style.left = Math.max(4, Math.min(innerWidth - m.offsetWidth - 4, x)) + 'px'; m.style.top = Math.max(4, Math.min(innerHeight - m.offsetHeight - 4, y)) + 'px'; }; m.mkFill(); m.mkOp = opener;
  const b = m.querySelector('button:not([disabled])'); if(b) b.focus({preventScroll: true});
}
function mkMenuClose(back){ const m = document.getElementById('mkMenu'); if(!m) return; m.remove(); if(back && m.mkOp && m.mkOp.isConnected) m.mkOp.focus({preventScroll: true}); }
function mkWho(){ const to = itRpToOf(); return to === 'all' ? itRpAllHere().map(c => c.id) : [to || sso.who.id]; }
const mkNm = (id) => (chOf(id) || {}).name || 'Mk Your Main';
function mkGo(mode, id, ids = mkWho()){
  whMenuClose(false); mkMenuClose(); itRpMenuClose(false);
  const p = mkPlan(id); if(!p || !p.legs.length) return;
  const nm = whName(p.end), whose = ids.length > 1 ? ` for ${ids.length} characters` : ids[0] === sso.who.id ? '' : ` for ${mkNm(ids[0])}`;
  if(mode === 'tv'){ const t = whIsJ(id) ? p.end : id; if(t !== p.end) MKS.via.add(t); if(!itm.pinned.has(t)) itMapPin(t); }
  MKS.sent.push(`${nm} → ${ids.map(mkNm).join(', ')}`);
  const L = whInJ() ? [`Leave through ${whName(p.start)}, ${mkN(p.holes, 'hole')} away: EVE shows the route once you’re out.`] : p.end !== id ? [`Your way into the chain. Once you’re in, ${whIsJ(id) ? 'it’s by wormhole from there' : `send ${whName(id)} again for the rest`}.`] : [];
  L.push(mode === 'tv' ? 'Every system is a waypoint; the route is drawn on Intel’s map.' : "EVE plans the route with your game's autopilot settings.");
  mkNote(`Destination set${whose}: ${nm}${mode === 'tv' ? `, ${mkN(p.legs.length, 'jump')}` : ''}`, L);
}
function mkNote(head, lines){ MKS.note = head ? {head, lines} : null; document.querySelectorAll('.mk-note').forEach(e => e.remove()); const n = MKS.note; if(!n) return;
  for(const box of [document.querySelector('.wh-box'), itm.box]){ if(!box) continue; const e = document.createElement('div'); e.className = 'it-rp-note mk-note'; e.setAttribute('role', 'status');
    e.innerHTML = `<b>${escapeHtml(n.head)}</b>${n.lines.map(t => `<br><span class="d">${escapeHtml(t)}</span>`).join('')}<button type="button" class="x-close" data-mk-nx aria-label="Close" title="Close">×</button>`; box.appendChild(e); } }
{ const r0 = itMapRoute; itMapRoute = (i) => { const g = itGraphGet(), id = g.ids[i]; if((!whInJ() && !MKS.via.has(id)) || i === itHoIdx()) return r0(i); const q = mkPlan(id), o = []; for(const run of (q && q.runs) || []) for(let k = 1; k < run.length; k++) o.push([g.at.get(run[k]), g.at.get(run[k - 1])]); return o; };
  const p0 = itRpPath; itRpPath = (i) => { if(!whInJ()) return p0(i); const g = itGraphGet(), p = mkPlan(g.ids[i]); return p && p.legs.length ? [p.start, ...p.legs].map(x => g.at.get(x)) : null; }; }
document.addEventListener('click', (e) => {
  const q = (s) => e.target.closest && e.target.closest(s); let b;
  if((b = q('[data-mk-go]'))){ e.preventDefault(); e.stopPropagation(); if(!b.disabled) mkGo(b.dataset.mkGo, Number(b.dataset.mkId)); return; }
  if((b = q('.wh-smenu [data-it-rp-to], #mkMenu [data-it-rp-to]'))){ e.preventDefault(); e.stopPropagation(); const v = b.dataset.itRpTo; if(v === 'open') itRp.toOpen = !itRp.toOpen; else { itRp.to = v === 'all' ? 'all' : Number(v); itRp.toOpen = false; if(itRp.to === sso.who.id) itRp.to = 0; }
    const m = document.getElementById('mkMenu'); if(m) m.mkFill(); else { const w = document.querySelector('.wh-smenu'), t = w.scrollTop; w.innerHTML = whMenuHtml(whS.menu); w.scrollTop = t; whMenuReplace(w); } return; }
  if(q('[data-mk-nx]')){ e.stopPropagation(); mkNote(null); }
}, true);
document.addEventListener('pointerdown', (e) => { if(!e.target.closest || !e.target.closest('#mkMenu')) mkMenuClose(); }, true);
document.addEventListener('keydown', (e) => { if(e.key === 'Escape' && document.getElementById('mkMenu')){ mkMenuClose(true); e.preventDefault(); e.stopPropagation(); } }, true);
