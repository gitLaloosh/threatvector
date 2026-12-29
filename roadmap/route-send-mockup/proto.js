// Prototype laid over the page (the build uses the page's own pieces). One rule: a route runs from where you are, through your chain's
// holes when you're in one; what goes to EVE is its next stretch of gates.
const MKS = {drops: false, wait: null, via: new Set(), sent: [], note: null, cache: new Map()};
function mkRuns(hops){ const o = []; let c = null; for(const h of hops){ if(h.kind === 'hole'){ c = null; continue; } if(!c) o.push(c = [h.a]); c.push(h.b); } return o; }   // every stretch of gates on the way
function mkPlan(id){   // {hops, holes, exit, legs, end, me}: exit = where the holes let you out; legs = the gate stretch's systems; null: no way
  const S = whS, me = S.last; if(me === null) return null;
  const key = me + ':' + id + ':' + S.st.links.length; if(MKS.cache.has(key)) return MKS.cache.get(key);
  const R = whRtState(), keep = {pins: R.pins, from: R.from, key: R.key, res: R.res};
  R.pins = [id]; R.from = null; R.key = ''; let row = null;
  try{ row = ((whRtRows() || {}).out || []).find(r => r.kind === 'pin'); }finally{ Object.assign(R, keep); }
  let p = null;
  if(row && row.here) p = {here: true, legs: [], holes: 0, hops: []};
  else if(row && !row.none){ const a = row.hops.findIndex(h => h.kind !== 'hole'); let b = a; while(b >= 0 && b < row.hops.length && row.hops[b].kind !== 'hole') b++;
    const st = a < 0 ? [] : row.hops.slice(a, b); p = {hops: row.hops, holes: a < 0 ? row.hops.length : a, start: st.length ? st[0].a : row.hops[row.hops.length - 1].b, legs: st.map(h => h.b), end: st.length ? st[st.length - 1].b : null, warn: row.warn, runs: mkRuns(row.hops)}; }
  if(MKS.cache.size > 200) MKS.cache.clear(); MKS.cache.set(key, p); return p;
}
const mkN = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
function mkWay(id, p){   // one line: the way, in words
  if(!p) return 'No way there from where you are.';
  if(p.here) return 'You’re here.';
  if(!p.legs.length) return `By wormhole only (${mkN(p.holes, 'hole')}): nothing for EVE to route.`;
  const g = mkN(p.legs.length, 'jump');
  if(p.holes) return `${mkN(p.holes, 'hole')}, out at ${whName(p.start)}, then ${g} by gate${p.end !== id ? ` to ${whName(p.end)}, back into the chain` : ''}`;
  const left = p.hops.length - p.legs.length; return p.end !== id ? `${g} by gate to ${whName(p.end)}, your way into the chain${left > 1 ? `; ${left} more jumps after it` : ''}` : `${g} by gate`;
}
function mkBtns(id, inTip){   // the page's Send to list and its two items, for any system on either map
  const p = mkPlan(id), ok = !!(p && p.legs.length), tv = ok ? itRpToTvWhy() : '', to = ok && p.end !== id ? ` <span>${escapeHtml('to ' + whName(p.end))}</span>` : '';
  return `${itRpToHtml(inTip)}<div class="it-rp-btns mk-send"><div class="mk-way">${escapeHtml(mkWay(id, p))}</div>`
    + `<button type="button" role="menuitem" class="wh-mi mk-i" data-mk-go="eve" data-mk-id="${id}"${ok ? '' : ' disabled'}>Send destination to EVE${to} <span>(EVE's route)</span></button>`
    + `<button type="button" role="menuitem" class="wh-mi mk-i" data-mk-go="tv" data-mk-id="${id}"${ok && !tv ? '' : ' disabled'}>Send destination to EVE${to} <span>(Threat Vector's route)</span>${tv ? `<small>${escapeHtml(tv)}</small>` : ok ? `<small>${escapeHtml(mkN(p.legs.length, 'waypoint') + (p.holes ? ' from ' + whName(p.start) : ''))}</small>` : ''}</button></div>`;
}
// ---- where they show: the Wormholes system menu, a Routes row, and Intel's map menu while you're in a wormhole
{ const h0 = whMenuHtml; whMenuHtml = (n) => { const h = h0(n), k = h.indexOf('<button type="button" class="wh-mi" role="menuitem" data-wh-m="lock"'); return h.slice(0, k) + `<div class="mk-sec">${mkBtns(n, false)}</div>` + h.slice(k); }; }
{ const b0 = itRpBtnsHtml; itRpBtnsHtml = (i, inTip) => { const h = b0(i, inTip); if(!whInJ()) return h;
  const k = h.indexOf('data-it-rp-av') , cut = h.lastIndexOf('<button', k), own = mkBtns(itGraphGet().ids[i], inTip); return own.slice(0, -6) + h.slice(cut); }; }
{ const s0 = itRpHereSys; itRpHereSys = () => whInJ() ? whS.last : s0(); }
{ const n0 = itSysName; itSysName = (id) => whIsJ(id) ? whName(id) : n0(id); }
const MK_SEND = '<svg width="15" height="15" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 13.5v-3a4 4 0 0 1 4-4h6.5M10 3.2l3.3 3.3L10 9.8"/></svg>';
{ const r0 = whRtRowHtml; whRtRowHtml = (r, k) => { const h = r0(r, k); if(r.none || r.id === undefined || r.here || !r.hops.some(x => x.kind !== 'hole')) return h;
  const b = `<button type="button" class="sh-ico mk-rb" data-mk-row="${r.id}" aria-haspopup="menu" title="Send destination to EVE" aria-label="${escapeHtml('Send destination to EVE: ' + whName(r.id))}">${MK_SEND}</button>`; const at = h.indexOf('<b class="wh-rt-n"'); return h.slice(0, at) + b + h.slice(at).replace('', ''); }; }
function mkMenu(id, x, y, opener){   // a Routes row's menu: the page's shared menu look
  mkMenuClose(); const m = document.createElement('div'); m.className = 'it-rp-menu ctx-menu'; m.id = 'mkMenu'; m.setAttribute('role', 'menu'); m.dataset.id = id;
  const fill = () => { m.innerHTML = `<div class="it-rp-mh"><b>${escapeHtml(whName(id))}</b></div>${mkBtns(id, false)}`; };  document.body.appendChild(m);
  m.mkFill = () => { fill(); m.style.left = Math.max(4, Math.min(innerWidth - m.offsetWidth - 4, x)) + 'px'; m.style.top = Math.max(4, Math.min(innerHeight - m.offsetHeight - 4, y)) + 'px'; }; m.mkFill(); m.mkOp = opener;
  const b = m.querySelector('.mk-i:not([disabled])'); if(b) b.focus({preventScroll: true});
}
function mkMenuClose(){ const m = document.getElementById('mkMenu'); if(m) m.remove(); }
// ---- sending
function mkWho(){ const sel = sso.who.id, to = itRpToOf(); return to === 'all' ? itRpAllHere().map(c => c.id) : [to || sel]; }
const mkNm = (id) => (chOf(id) || {}).name || 'Mk Your Main';
function mkPost(ids, name, n, mode){ MKS.sent.push(`${mode === 'tv' ? mkN(n, 'waypoint') + ' to ' : ''}${name} → ${ids.map(mkNm).join(', ')}`); mkSentPaint(); }
function mkGo(mode, id, ids = mkWho()){
  whMenuClose(false); mkMenuClose(); itRpMenuClose(false);
  const p = mkPlan(id); if(!p || !p.legs.length) return;
  const nm = whName(p.end), whose = ids.length > 1 ? ` for ${ids.length} characters` : ids[0] === sso.who.id ? '' : ` for ${mkNm(ids[0])}`, inJ = whInJ();
  if(mode === 'tv'){ const t = whIsJ(id) ? p.end : id; if(t !== p.end) MKS.via.add(t); if(!itm.pinned.has(t)) itMapPin(t); }   // through the chain: the whole way is drawn, not only the part to the entrance
  if(inJ && MKS.drops){ MKS.wait = {mode, id: p.end, ids}; mkNote(`Waiting to send${whose}: ${nm}`, [`EVE can’t route from a wormhole. It’s sent when you’re out: leave through ${whName(p.start)}, ${mkN(p.holes, 'hole')} away.`], true); return; }
  mkPost(ids, nm, p.legs.length, mode);
  const L = inJ ? [`Leave through ${whName(p.start)}, ${mkN(p.holes, 'hole')} away: EVE shows the route once you’re out.`] : p.end !== id ? [`Your way into the chain. Once you’re in, ${whIsJ(id) ? 'it’s by wormhole from there' : `send ${whName(id)} again for the rest`}.`] : [];
  L.push(mode === 'tv' ? 'Every system is a waypoint; the route is drawn on Intel’s map.' : "EVE plans the route with your game's autopilot settings.");
  mkNote(`Destination set${whose}: ${nm}${mode === 'tv' ? `, ${mkN(p.legs.length, 'jump')}` : ''}`, L);
}
function mkNote(head, lines, wait){ MKS.note = head ? {head, lines, wait} : null; mkNotePaint(); }
function mkNotePaint(){
  document.querySelectorAll('.mk-note').forEach(e => e.remove()); const n = MKS.note; if(!n) return;
  for(const box of [document.querySelector('.wh-box'), itm.box]){ if(!box) continue; const e = document.createElement('div'); e.className = 'it-rp-note mk-note' + (n.wait ? ' warn' : ''); e.setAttribute('role', 'status');
    e.innerHTML = `<b>${escapeHtml(n.head)}</b>${n.lines.map(t => `<br><span class="d">${escapeHtml(t)}</span>`).join('')}${n.wait ? '<div class="it-rp-nb"><button type="button" data-mk-cancel>Don’t send</button></div>' : ''}<button type="button" class="x-close" data-mk-nx aria-label="Close" title="Close">×</button>`; box.appendChild(e); }
}
// ---- drawn routes on Intel's map: while you're in a wormhole they start at the exit
{ const r0 = itMapRoute; itMapRoute = (i) => { const g = itGraphGet(), id = g.ids[i]; if((!whInJ() && !MKS.via.has(id)) || i === (typeof itHoIdx === 'function' ? itHoIdx() : -1)) return r0(i); const q = mkPlan(id), o = []; for(const run of (q && q.runs) || []) for(let k = 1; k < run.length; k++) o.push([g.at.get(run[k]), g.at.get(run[k - 1])]); return o; };
  const p0 = itRpPath; itRpPath = (i) => { if(!whInJ()) return p0(i); const g = itGraphGet(), p = mkPlan(g.ids[i]); return p && p.legs.length ? [p.start, ...p.legs].map(x => g.at.get(x)) : null; };
  // the two ends of a drawn route: EXIT (outlined; under the system when your own pin is there) and the destination (a filled tag with its name and the jumps left, a double ring)
  const tag = (c, x, y, t, col, fill, below) => { c.font = `700 ${fill ? 11 : 10}px system-ui, sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; const w = c.measureText(t).width + 12, ty = below ? y + 19 : y - 35; c.lineWidth = 2; c.setLineDash([]);
    c.fillStyle = fill ? col : '#0c1014'; c.strokeStyle = fill ? '#0c1014' : col; c.beginPath(); c.roundRect(x - w / 2, ty, w, 16, 3); if(fill){ c.stroke(); c.fill(); } else { c.fill(); c.stroke(); } c.fillStyle = fill ? '#0c1014' : col; c.fillText(t, x, ty + 8); };
  const ring = (c, x, y, r, col, w) => { c.beginPath(); c.arc(x, y, r, 0, 6.283); c.lineWidth = w + 2; c.strokeStyle = '#0c1014'; c.stroke(); c.lineWidth = w; c.strokeStyle = col; c.stroke(); };
  const l0 = itMapLabels; itMapLabels = (c, f, on, ...r) => l0(c, f, new Set([...on].filter(i => !itm.pinned.has(itGraphGet().ids[i]))), ...r);   // the tag names the destination: no second name under it
  const d0 = itMapDraw; itMapDraw = function(){ const v = d0.apply(this, arguments); if(!itm.Q || !itm.cv || !itm.pinned.size || itm.home < 0) return v;
    const g = itGraphGet(), inJ = whInJ(), ends = new Map(), c = itm.cv.getContext('2d'), css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim(), col = css('--cyan'), XY = (i) => [itm.Q[2 * i], itm.Q[2 * i + 1]]; c.save(); c.globalAlpha = 1;
    for(const id of itm.pinned){ const i = g.at.get(id), rt = itMapRoute(i); if(!rt.length) continue; const q = inJ || MKS.via.has(id) ? mkPlan(id) : null, n = q ? q.hops.length : rt.length;
      if(q) q.runs.forEach((run, k) => { const a = g.at.get(run[0]), b = g.at.get(run[run.length - 1]); if(k || q.hops[0].kind === 'hole') ends.set(a, 'EXIT'); const nx = q.runs[k + 1]; if(!nx) return; ends.set(b, 'ENTRANCE');
        const [x0, y0] = XY(b), [x1, y1] = XY(g.at.get(nx[0])); c.strokeStyle = css('--it-wh') || '#b48ee0'; c.globalAlpha = 0.75; c.lineWidth = 2; c.lineCap = 'round'; c.setLineDash([0.1, 7]); c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); c.setLineDash([]); c.globalAlpha = 1; });   // the chain between them: dots in the wormhole colour
      const [x, y] = XY(i); ring(c, x, y, 15, col, 2); ring(c, x, y, 10, col, 2); tag(c, x, y, `${whName(id)} · ${n} ${n === 1 ? 'jump' : 'jumps'}`, col, true, false); }
    for(const [i, t] of ends){ const [x, y] = XY(i); ring(c, x, y, 14, col, 2); tag(c, x, y, t, col, false, i === itm.home); }
    c.restore(); return v; }; }
document.addEventListener('click', (e) => {
  const q = (s) => e.target.closest && e.target.closest(s); let b;
  if((b = q('[data-mk-go]'))){ e.preventDefault(); e.stopPropagation(); if(!b.disabled) mkGo(b.dataset.mkGo, Number(b.dataset.mkId)); return; }
  if((b = q('[data-mk-row]'))){ e.preventDefault(); e.stopPropagation(); const r = b.getBoundingClientRect(); mkMenu(Number(b.dataset.mkRow), r.left, r.bottom + 4, b); return; }
  if((b = q('.wh-smenu [data-it-rp-to], #mkMenu [data-it-rp-to]'))){ e.preventDefault(); e.stopPropagation(); const v = b.dataset.itRpTo; if(v === 'open') itRp.toOpen = !itRp.toOpen; else { itRp.to = v === 'all' ? 'all' : Number(v); itRp.toOpen = false; if(itRp.to === sso.who.id) itRp.to = 0; }
    const m = document.getElementById('mkMenu'); if(m) m.mkFill(); else { const w = document.querySelector('.wh-smenu'), t = w.scrollTop; w.innerHTML = whMenuHtml(whS.menu); w.scrollTop = t; whMenuReplace(w); } return; }
  if(q('[data-mk-nx]')){ e.stopPropagation(); mkNote(null); return; }
  if(q('[data-mk-cancel]')){ e.stopPropagation(); MKS.wait = null; mkNote(null); return; }
}, true);
document.addEventListener('pointerdown', (e) => { if(!e.target.closest || !e.target.closest('#mkMenu')) mkMenuClose(); }, true);
document.addEventListener('keydown', (e) => { if(e.key === 'Escape' && document.getElementById('mkMenu')){ mkMenuClose(); e.stopPropagation(); } }, true);
document.addEventListener('contextmenu', (e) => { const r = e.target.closest && e.target.closest('.wh-rt-row'), b = r && r.querySelector('[data-mk-row]'); if(!b) return; e.preventDefault(); mkMenu(Number(b.dataset.mkRow), e.clientX, e.clientY, b); });
