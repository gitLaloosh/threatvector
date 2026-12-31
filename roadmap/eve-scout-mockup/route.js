// The routes item (wh-route-send-plan.md) as it will already be when this is built: cut down from claude/roadmap/route-send-mockup/proto.js.
const MKS = {via: new Set(), sent: [], note: null, cache: new Map()};
function mkRuns(hops){ const o = []; let c = null; for(const h of hops){ if(h.kind === 'hole'){ c = null; continue; } if(!c) o.push(c = [h.a]); c.push(h.b); } return o; }
function mkPlan(id){
  const S = whS, me = S.last; if(me === null) return null;
  const key = [me, id, S.st.links.length, sh.front, ES.on, ES.size, ES.fault].join(':'); if(MKS.cache.has(key)) return MKS.cache.get(key);
  const R = whRtState(), keep = {pins: R.pins, from: R.from, key: R.key, res: R.res};
  R.pins = [id]; R.from = null; R.key = ''; let row = null;
  try{ row = ((whRtRows() || {}).out || []).find(r => r.kind === 'pin'); }finally{ Object.assign(R, keep); }
  let p = null;
  if(row && row.here) p = {here: true, legs: [], holes: 0, hops: [], runs: []};
  else if(row && !row.none){ const a = row.hops.findIndex(h => h.kind !== 'hole'); let b = a; while(b >= 0 && b < row.hops.length && row.hops[b].kind !== 'hole') b++;
    const st = a < 0 ? [] : row.hops.slice(a, b); p = {hops: row.hops, holes: a < 0 ? row.hops.length : a, start: st.length ? st[0].a : row.hops[row.hops.length - 1].b, legs: st.map(h => h.b), end: st.length ? st[st.length - 1].b : null, warn: row.warn, runs: mkRuns(row.hops)}; }
  if(MKS.cache.size > 200) MKS.cache.clear(); MKS.cache.set(key, p); return p;
}
const mkN = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;
function mkBtns(id, inTip){
  const p = mkPlan(id), ok = !!(p && p.legs.length), to = ok && p.end !== id ? ` <span>${escapeHtml('to ' + whName(p.end))}</span>` : '';
  const way = !p ? 'No way there from where you are.' : p.here ? 'You’re here.' : !p.legs.length ? `By wormhole only (${mkN(p.holes, 'hole')}): nothing for EVE to route.`
    : p.holes ? `${mkN(p.holes, 'hole')}, out at ${whName(p.start)}, then ${mkN(p.legs.length, 'jump')} by gate` : p.end !== id ? `${mkN(p.legs.length, 'jump')} by gate to ${whName(p.end)}, then ${mkN(p.hops.length - p.legs.length, 'more jump')}` : `${mkN(p.legs.length, 'jump')} by gate`;
  return `<div class="it-rp-btns mk-send"><div class="mk-way">${escapeHtml(way)}</div>${esViaHtml(p)}`
    + `<button type="button" role="menuitem" class="wh-mi mk-i" data-mk-go="eve" data-mk-id="${id}"${ok ? '' : ' disabled'}>Send destination to EVE${to} <span>(EVE's route)</span></button>`
    + `<button type="button" role="menuitem" class="wh-mi mk-i" data-mk-go="tv" data-mk-id="${id}"${ok ? '' : ' disabled'}>Send destination to EVE${to} <span>(Threat Vector's route)</span>${ok ? `<small>${escapeHtml(mkN(p.legs.length, 'waypoint'))}</small>` : ''}</button></div>`;
}
{ const b0 = itRpBtnsHtml; itRpBtnsHtml = (i, inTip) => { const h = b0(i, inTip); if(!whInJ() && !ES.on) return h; const cut = h.lastIndexOf('<button', h.indexOf('data-it-rp-av')); return mkBtns(itGraphGet().ids[i], inTip).slice(0, -6) + h.slice(cut); }; }
{ const n0 = itSysName; itSysName = (id) => whIsJ(id) ? whName(id) : n0(id); }
const MK_SEND = '<svg width="15" height="15" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 13.5v-3a4 4 0 0 1 4-4h6.5M10 3.2l3.3 3.3L10 9.8"/></svg>';
{ const r0 = whRtRowHtml; whRtRowHtml = (r, k) => { const h = r0(r, k); if(r.none || r.id === undefined || r.here || !r.hops.some(x => x.kind !== 'hole')) return h;
  const b = `<button type="button" class="sh-ico mk-rb" data-mk-row="${r.id}" aria-haspopup="menu" title="Send destination to EVE" aria-label="${escapeHtml('Send destination to EVE: ' + whName(r.id))}">${MK_SEND}</button>`, at = h.indexOf('<b class="wh-rt-n"'); return h.slice(0, at) + b + h.slice(at); }; }
function mkMenu(id, x, y){
  mkMenuClose(); const m = document.createElement('div'); m.className = 'it-rp-menu ctx-menu'; m.id = 'mkMenu'; m.setAttribute('role', 'menu');
  m.innerHTML = `<div class="it-rp-mh"><b>${escapeHtml(whName(id))}</b></div>${mkBtns(id, false)}`; document.body.appendChild(m);
  m.style.left = Math.max(4, Math.min(innerWidth - m.offsetWidth - 4, x)) + 'px'; m.style.top = Math.max(4, Math.min(innerHeight - m.offsetHeight - 4, y)) + 'px';
}
function mkMenuClose(){ const m = document.getElementById('mkMenu'); if(m) m.remove(); }
function mkGo(mode, id){
  whMenuClose(false); mkMenuClose(); itRpMenuClose(false); const p = mkPlan(id); if(!p || !p.legs.length) return;
  const nm = whName(p.end); if(mode === 'tv'){ const t = whIsJ(id) ? p.end : id; MKS.via.add(t); if(!itm.pinned.has(t)) itMapPin(t); }
  MKS.sent.push(nm); mkSentPaint();
  const L = whInJ() ? [`Leave through ${whName(p.start)}, ${mkN(p.holes, 'hole')} away: EVE shows the route once you’re out.`] : p.end !== id ? [...esVia(p), `Once you’re through, send ${whName(id)} again for the rest.`] : [];
  mkNote(`Destination set: ${nm}${mode === 'tv' ? `, ${mkN(p.legs.length, 'jump')}` : ''}`, L);
}
function mkNote(head, lines){ MKS.note = head ? {head, lines} : null; document.querySelectorAll('.mk-note').forEach(e => e.remove()); if(!head) return;
  for(const box of [document.querySelector('.wh-box'), itm.box]){ if(!box) continue; const e = document.createElement('div'); e.className = 'it-rp-note mk-note'; e.setAttribute('role', 'status');
    e.innerHTML = `<b>${escapeHtml(head)}</b>${lines.map(t => `<br><span class="d">${escapeHtml(t)}</span>`).join('')}<button type="button" class="x-close" data-mk-nx aria-label="Close" title="Close">×</button>`; box.appendChild(e); } }
{ const r0 = itMapRoute; itMapRoute = (i) => { const g = itGraphGet(), id = g.ids[i]; if(!whInJ() && !ES.on) return r0(i); const q = mkPlan(id), o = []; for(const run of (q && q.runs) || []) for(let k = 1; k < run.length; k++) o.push([g.at.get(run[k]), g.at.get(run[k - 1])]); return o; };
  const tag = (c, x, y, t, col, fill, below) => { c.font = `700 ${fill ? 11 : 10}px system-ui, sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; const w = c.measureText(t).width + 12, ty = below ? y + 19 : y - 35; c.lineWidth = 2; c.setLineDash([]);
    c.fillStyle = fill ? col : '#0c1014'; c.strokeStyle = fill ? '#0c1014' : col; c.beginPath(); c.roundRect(x - w / 2, ty, w, 16, 3); if(fill){ c.stroke(); c.fill(); } else { c.fill(); c.stroke(); } c.fillStyle = fill ? '#0c1014' : col; c.fillText(t, x, ty + 8); };
  const ring = (c, x, y, r, col, w) => { c.beginPath(); c.arc(x, y, r, 0, 6.283); c.lineWidth = w + 2; c.strokeStyle = '#0c1014'; c.stroke(); c.lineWidth = w; c.strokeStyle = col; c.stroke(); };
  const l0 = itMapLabels; itMapLabels = (c, f, on, ...r) => l0(c, f, new Set([...on].filter(i => !itm.pinned.has(itGraphGet().ids[i]))), ...r);
  const d0 = itMapDraw; itMapDraw = function(){ const v = d0.apply(this, arguments); if(!itm.Q || !itm.cv) return v;
    const g = itGraphGet(), ends = new Map(), c = itm.cv.getContext('2d'), css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim(), col = css('--cyan'), XY = (i) => [itm.Q[2 * i], itm.Q[2 * i + 1]]; c.save(); c.globalAlpha = 1;
    if(itm.home >= 0) for(const id of itm.pinned){ const i = g.at.get(id), rt = itMapRoute(i); if(!rt.length) continue; const q = whInJ() || ES.on ? mkPlan(id) : null, n = q ? q.hops.length : rt.length;
      if(q) q.runs.forEach((run, k) => { const a = g.at.get(run[0]), b = g.at.get(run[run.length - 1]); if(k || q.hops[0].kind === 'hole') ends.set(a, 'EXIT'); const nx = q.runs[k + 1]; if(!nx) return; ends.set(b, 'ENTRANCE');
        const [x0, y0] = XY(b), [x1, y1] = XY(g.at.get(nx[0])); c.strokeStyle = css('--it-wh') || '#b48ee0'; c.globalAlpha = 0.8; c.lineWidth = 2.5; c.lineCap = 'round'; c.setLineDash([0.1, 7]); c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); c.setLineDash([]); c.globalAlpha = 1; });
      const [x, y] = XY(i); ring(c, x, y, 15, col, 2); ring(c, x, y, 10, col, 2); tag(c, x, y, `${whName(id)} · ${n} ${n === 1 ? 'jump' : 'jumps'}`, col, true, false); }
    esMapMarks(c, XY, ends, css); for(const [i, t] of ends){ const [x, y] = XY(i); ring(c, x, y, 14, col, 2); tag(c, x, y, t, col, false, i === itm.home); }
    c.restore(); return v; }; }
document.addEventListener('click', (e) => {
  const q = (s) => e.target.closest && e.target.closest(s); let b;
  if((b = q('[data-mk-go]'))){ e.preventDefault(); e.stopPropagation(); if(!b.disabled) mkGo(b.dataset.mkGo, Number(b.dataset.mkId)); return; }
  if((b = q('[data-mk-row]'))){ e.preventDefault(); e.stopPropagation(); const r = b.getBoundingClientRect(); mkMenu(Number(b.dataset.mkRow), r.left, r.bottom + 4); return; }
  if(q('[data-mk-nx]')){ e.stopPropagation(); mkNote(null); }
}, true);
document.addEventListener('pointerdown', (e) => { if(!e.target.closest || !e.target.closest('#mkMenu')) mkMenuClose(); }, true);
document.addEventListener('keydown', (e) => { if(e.key === 'Escape' && document.getElementById('mkMenu')){ mkMenuClose(); e.stopPropagation(); } }, true);
