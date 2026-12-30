// Favorites and the search list's menu, laid over the page. Prototype, not the build's code. Kept in memory only (the build: tvFavs).
const FV = {list: [], gone: new Set(), edit: 0, box: null, key: '', MAX: 200, NOTE: 40};   // list: [{id, n}]; gone: unstarred while the list is open
const FV_PATH = 'M8 1.9l1.85 3.85 4.2.55-3.08 2.92.78 4.18L8 11.35 4.25 13.4l.78-4.18L1.95 6.3l4.2-.55z';
function fvStar(on, s = 16){ return `<svg width="${Number(s)}" height="${Number(s)}" viewBox="0 0 16 16" aria-hidden="true"><path d="${FV_PATH}" fill="${on ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg>`; }
const FV_PEN = '<svg width="15" height="15" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"><path d="M3 13l.7-3L10.600 3.100l2.300 2.300L6 12.300z"/><path d="M9 4.700l2.300 2.300"/></svg>';
function fvHas(id){ return FV.list.some(f => f.id === Number(id)); }
function fvNm(id){ return whIsJ(id) ? whName(id) : itSysName(id); }
function fvSet(id, on){ id = Number(id); if(on === fvHas(id)) return; if(on){ if(FV.list.length < FV.MAX) FV.list.push({id, n: ''}); } else FV.list = FV.list.filter(f => f.id !== id); fvPaint(true); }
function fvTxt(id){ return fvHas(id) ? 'Remove from Favorites' : 'Add to Favorites'; }
// ---- the list
function fvRowHtml(f){
  const j = whIsJ(f.id), off = j && !whState().st.sys[f.id], gone = FV.gone.has(f.id), nm = fvNm(f.id), i = j ? -1 : itGraphGet().at.get(f.id), d = i >= 0 && itm.D ? itm.D[i] : -1, tag = j && !off ? whMk(f.id).tag : '';
  const about = j ? [whClsName(whCls(f.id)), off ? 'not on map' : ''] : [sysRegion(f.id), d === 0 ? 'you' : d > 0 ? `${d} j` : ''];
  if(FV.edit === f.id) return `<form class="fv-r fv-f" data-fv-form="${Number(f.id)}"><span>${j ? whNameHtml(f.id) : sysNameHtmlFv(f.id)}</span><input type="text" maxlength="${FV.NOTE}" value="${escapeHtml(f.n)}" placeholder="Note, e.g. their C5 home" aria-label="Note for ${escapeHtml(nm)}" autocomplete="off" spellcheck="false"><button type="submit">Save</button></form>`;
  return `<div class="fv-r${off ? ' off' : ''}${gone ? ' gone' : ''}"><button type="button" class="fv-go" data-fv-go="${Number(f.id)}"${off ? ' aria-disabled="true"' : ''} title="${escapeHtml(off ? `${nm} isn’t on this map` : `Show ${nm} on the ${j ? 'Wormholes' : 'Intel'} map`)}">`
    + `<span class="fv-l">${j ? whNameHtml(f.id) : sysNameHtmlFv(f.id)}${tag ? `<span class="fv-tag">${escapeHtml(tag)}</span>` : ''}<span class="d">${escapeHtml(about.filter(Boolean).join(' · '))}</span></span>${f.n ? `<span class="fv-n">${escapeHtml(f.n)}</span>` : ''}</button>`
    + `<button type="button" class="fv-i" data-fv-ed="${Number(f.id)}" title="${f.n ? 'Edit the note' : 'Add a note'}" aria-label="${f.n ? 'Edit' : 'Add'} the note for ${escapeHtml(nm)}">${FV_PEN}</button>`
    + `<button type="button" class="fv-i fv-s" data-fv-st="${Number(f.id)}" aria-pressed="${!gone}" title="${gone ? 'Put it back' : 'Remove from Favorites'}" aria-label="${escapeHtml(nm)}: favorite">${fvStar(!gone)}</button></div>`;
}
function sysNameHtmlFv(id){ return `<span class="it-sn ${escapeHtml(itSecClass(id))}">${escapeHtml(itSysName(id))}</span>`; }
function fvHtml(){
  const by = (a, b) => fvNm(a.id).localeCompare(fvNm(b.id), 'en', {numeric: true}), k = FV.list.filter(f => !whIsJ(f.id)).sort(by), j = FV.list.filter(f => whIsJ(f.id)).sort(by);
  const g = (t, L) => L.length ? `<div class="fv-g">${t} <span>${L.length}</span></div>${L.map(fvRowHtml).join('')}` : '';
  return `<h3>Favorites</h3><div class="fv-list">${g('K-space', k)}${g('J-space', j)}${FV.list.length ? '' : `<div class="fv-e">No favorites yet. ${itMapPhone() ? (FV.box && FV.box.k === 'wh' ? 'Press and hold a system on the map' : 'Press a system on the map') : 'Right-click a system on either map'}, then Add to Favorites.</div>`}</div>`;
}
function fvPaint(force){
  document.querySelectorAll('.fv-b').forEach(b => { const on = !!(FV.box && FV.box.btn === b); b.setAttribute('aria-expanded', String(on)); });
  if(!FV.box) return; const h = fvHtml(); if(!force && h === FV.key) return; const L = FV.box.el.querySelector('.fv-list'), t = L ? L.scrollTop : 0;
  FV.key = h; FV.box.el.innerHTML = h; FV.box.el.querySelector('.fv-list').scrollTop = t;
  const inp = FV.box.el.querySelector('.fv-f input'); if(inp){ inp.focus({preventScroll: true}); inp.select(); const l = FV.box.el.querySelector('.fv-list'), q = inp.closest('.fv-f'), end = q.offsetTop + q.offsetHeight; if(end > l.scrollTop + l.clientHeight) l.scrollTop = end - l.clientHeight; }
}
function fvShut(back){ const b = FV.box; if(!b) return; FV.list = FV.list.filter(f => !FV.gone.has(f.id)); FV.gone.clear(); FV.edit = 0; FV.box = null; FV.key = ''; b.el.remove(); document.removeEventListener('pointerdown', b.out, true); fvPaint(); if(back) b.btn.focus({preventScroll: true}); }
function fvOpen(k){
  fvShut(); whPopSafe(); const host = k === 'wh' ? whS.el.querySelector('.wh-box') : itm.box, btn = host.querySelector('.fv-b'), el = document.createElement('div');
  if(k === 'it') itMapTip(-1);
  el.className = `fv-pop fv-${k}`; el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', 'Favorites'); host.appendChild(el);
  FV.box = {k, el, btn, out: (e) => { if(!el.contains(e.target) && !btn.contains(e.target) && !e.target.closest('#mkBar, #mkMenu, .it-rp-menu')) fvShut(); }}; fvRowMenus(el); document.addEventListener('pointerdown', FV.box.out, true);
  el.addEventListener('click', (e) => {
    const go = e.target.closest('[data-fv-go]'), st = e.target.closest('[data-fv-st]'), ed = e.target.closest('[data-fv-ed]');
    if(st){ const id = Number(st.dataset.fvSt); FV.gone.has(id) ? FV.gone.delete(id) : FV.gone.add(id); fvPaint(true); FV.box.el.querySelector(`[data-fv-st="${id}"]`).focus({preventScroll: true}); }
    else if(ed){ FV.edit = Number(ed.dataset.fvEd); fvPaint(true); }
    else if(go && go.getAttribute('aria-disabled') !== 'true') fvGo(Number(go.dataset.fvGo));
  });
  el.addEventListener('submit', (e) => { e.preventDefault(); const id = Number(e.target.dataset.fvForm), f = FV.list.find(x => x.id === id); if(f) f.n = e.target.querySelector('input').value.trim(); FV.edit = 0; fvPaint(true); });
  el.addEventListener('keydown', (e) => { if(e.key !== 'Escape') return; e.preventDefault(); e.stopPropagation(); if(FV.edit){ FV.edit = 0; fvPaint(true); } else fvShut(true); });
  fvPaint(true); const f = el.querySelector('button'); if(f) f.focus({preventScroll: true});
}
function whPopSafe(){ if(whS && whS.el){ whPopClose(); whMenuClose(false); whHereClose(); } itRpMenuClose(false); }
function fvGo(id){
  fvShut();
  if(!whIsJ(id)){ switchTab('intel'); itMapRefresh(true); itRpPick(id); return; }
  if(!whState().st.sys[id]) return; switchTab('wh'); whMake(); whPaint(true); whSelect(id); whCenter(id); whDraw();
}
// ---- a right-click (hold on a phone) on a row: the menu that system has on the map of the tab in front
function fvExtraHtml(id){   // after the send items (route.js's menu): the rest of the map menu's
  const b = (a, t) => `<button type="button" role="menuitem" class="it-rp-av" data-fv-x="${a}" data-fv-id="${Number(id)}">${escapeHtml(t)}</button>`, k = !whIsJ(id);
  return `<div class="it-rp-btns">${k ? b('av', itRpSet().list.includes(id) ? 'Stop avoiding' : 'Avoid this system') + b('ho', 'Set as Home') : ''}${b('fv', fvTxt(id))}${b('sd', `Open in the ${cardName('sysan')}`)}</div>`;
}
function fvMenu(id, x, y, opener){
  if(FV.box.k === 'it' && !whIsJ(id)){ const r = itm.box.getBoundingClientRect(); itRpMenuOpen(itGraphGet().at.get(id), x - r.left, y - r.top, opener); }   // Intel's own menu
  else mkMenu(id, x, y, opener);
}
document.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('[data-fv-x]'); if(!b) return; const id = Number(b.dataset.fvId), a = b.dataset.fvX; mkMenuClose(); if(a === 'fv') fvSet(id, !fvHas(id)); else if(a === 'av') itRpAvoid(id); else if(a === 'ho') itHoAct('set', id); else { fvShut(); sdOpen(id); } }, true);
document.addEventListener('click', (e) => { if(e.target.closest && e.target.closest('[data-mk-go], .it-rp-menu [data-it-rp-go], .it-rp-menu [data-sd-open]')) fvShut(); }, true);   // sent: the list goes, the note shows
function fvRowMenus(el){
  let t = 0, held = false, at = null; const row = (e) => { const r = e.target.closest('.fv-r:not(.fv-f)'); return r && r.querySelector('.fv-go'); };
  el.addEventListener('contextmenu', (e) => { const g = row(e); if(!g) return; e.preventDefault(); if(held) return; const r = g.getBoundingClientRect(), key = !e.clientX && !e.clientY; fvMenu(Number(g.dataset.fvGo), key ? r.left + 20 : e.clientX, key ? r.bottom : e.clientY, g); });
  el.addEventListener('touchstart', (e) => { const g = row(e), p = e.touches[0]; held = false; clearTimeout(t); if(!g) return; at = [p.clientX, p.clientY]; t = setTimeout(() => { held = true; fvMenu(Number(g.dataset.fvGo), ...at, g); }, 550); }, {passive: true});
  el.addEventListener('touchmove', (e) => { const p = e.touches[0]; if(at && Math.hypot(p.clientX - at[0], p.clientY - at[1]) > 8) clearTimeout(t); }, {passive: true});
  el.addEventListener('touchend', (e) => { clearTimeout(t); if(held){ e.preventDefault(); setTimeout(() => { held = false; }, 50); } });
}
// ---- the button on each map
function fvBtn(){ const b = document.createElement('button'); b.type = 'button'; b.className = 'fv-b'; b.title = 'Favorites'; b.setAttribute('aria-label', 'Favorites'); b.setAttribute('aria-haspopup', 'dialog'); b.innerHTML = fvStar(false, 17); return b; }
function fvMount(){
  if(itm.box && !itm.box.querySelector('.fv-b')){ const b = fvBtn(); b.addEventListener('click', () => FV.box && FV.box.k === 'it' ? fvShut(true) : fvOpen('it')); itm.box.querySelector('.it-rp-search').after(b); fvSearch(); }
  if(whS && whS.el && !whS.el.querySelector('.fv-b')){ const b = fvBtn(); b.addEventListener('click', () => FV.box && FV.box.k === 'wh' ? fvShut(true) : fvOpen('wh')); whS.el.querySelector('.wh-rail').prepend(b); }
}
const fvWhPanels0 = whPanels; whPanels = function(){ fvWhPanels0(); if(!whS.el) return; const r = whS.el.querySelector('.wh-rail'), e = !Object.keys(whS.st.sys).length; r.hidden = false; r.querySelectorAll('[data-wh-rp]').forEach(b => { b.hidden = e; b.style.display = e ? 'none' : ''; }); fvPaint(); };
// ---- the menus
const fvHo0 = itHoBtnsHtml; itHoBtnsHtml = function(i, inTip){ const id = itGraphGet().ids[i]; return fvHo0(i, inTip) + `<button type="button"${itRpRoleHtml(inTip)} class="it-rp-av" data-fv="${Number(id)}">${fvTxt(id)}</button>`; };
document.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('[data-fv]'); if(!b) return; const id = Number(b.dataset.fv); fvSet(id, !fvHas(id)); itRpMenuClose(false); if(itm.tipAt && !itm.tip.hidden) itMapTip(...itm.tipAt); }, true);
const fvWm0 = whMenuHtml; whMenuHtml = function(n){ const a = '>Routes from here</button>'; return fvWm0(n).replace(a, `${a}<button type="button" class="wh-mi" role="menuitem" data-wh-m="fav">${fvTxt(n)}</button>`); };
const fvWa0 = whMenuAct; whMenuAct = function(act){ if(act !== 'fav') return fvWa0(act); const n = whS.menu, on = !fvHas(n); fvSet(n, on); whMenuClose(true); whMsg(`${whName(n)} ${on ? 'added to' : 'removed from'} Favorites.`); };
// ---- the search list: the map's own menu on a suggestion (right-click, Shift+F10 or the Menu key, press and hold)
function fvSearch(){
  const f = itm.el.querySelector('.it-rp-search'), inp = f.querySelector('input'), ul = f.querySelector('ul'); let t = 0, held = false, at = null;
  const open = (li, x, y) => { const r = itm.box.getBoundingClientRect(); itRpMenuOpen(itGraphGet().at.get(Number(li.dataset.sysPick)), x - r.left, y - r.top, inp); };
  ul.addEventListener('contextmenu', (e) => { e.preventDefault(); const li = e.target.closest('[data-sys-pick]'); if(li && !held && !itRp.menu) open(li, e.clientX, e.clientY); });
  inp.addEventListener('keydown', (e) => { const li = !ul.hidden && ul.querySelector('li.on[data-sys-pick]'); if(li && (e.key === 'ContextMenu' || (e.key === 'F10' && e.shiftKey))){ e.preventDefault(); e.stopImmediatePropagation(); const r = li.getBoundingClientRect(); open(li, r.left + 20, r.bottom); } }, true);
  ul.addEventListener('touchstart', (e) => { const li = e.target.closest('[data-sys-pick]'), p = e.touches[0]; held = false; clearTimeout(t); if(!li) return; at = [p.clientX, p.clientY]; t = setTimeout(() => { held = true; open(li, ...at); }, 550); }, {passive: true});
  ul.addEventListener('touchmove', (e) => { const p = e.touches[0]; if(at && Math.hypot(p.clientX - at[0], p.clientY - at[1]) > 8) clearTimeout(t); }, {passive: true});
  ul.addEventListener('touchend', (e) => { clearTimeout(t); if(held){ e.preventDefault(); setTimeout(() => { held = false; }, 50); } });
}
{ const st = document.createElement('style'); st.textContent = `
  button.fv-b{display:flex; align-items:center; justify-content:center; width:30px; height:30px; min-height:30px; margin:0; padding:0; box-sizing:border-box; border:1px solid var(--line); border-radius:4px; background:rgba(18,23,28,.9); color:var(--text); cursor:pointer}
  button.fv-b:hover{border-color:color-mix(in srgb, var(--cyan) 55%, transparent)} button.fv-b[aria-expanded="true"]{border-color:var(--cyan); color:var(--cyan); background:var(--tag-on)}
  .it-map-box > button.fv-b{position:absolute; left:222px; top:8px; width:32px; height:32px; z-index:4} .it-map.pt-on button.fv-b, .it-map-box.nomap button.fv-b{display:none}
  .fv-pop{position:absolute; z-index:7; width:340px; max-width:calc(100% - 16px); box-sizing:border-box; display:flex; flex-direction:column; gap:8px; max-height:60%; padding:10px 6px 8px 12px; background:var(--panel); border:1px solid var(--line); border-radius:6px; box-shadow:0 8px 24px rgba(0,0,0,.5); font:12px/1.35 var(--sans); color:var(--text)}
  .it-map-box > .it-rp-menu{z-index:8} .fv-pop h3{margin:0; flex:none; font:700 14px var(--sans); color:var(--heading)} .fv-it{left:222px; top:44px} .fv-wh{left:44px; top:46px}
  .fv-list{position:relative; min-height:0; overflow-y:auto; scrollbar-width:thin; padding-right:6px; display:flex; flex-direction:column; gap:2px}
  .fv-g{position:sticky; top:0; z-index:1; flex:none; padding:4px 0; background:var(--panel); font:600 11px var(--sans); color:var(--text-dim)} .fv-g span{font-weight:400}
  .fv-r{flex:none; display:flex; align-items:stretch; background:var(--panel-2); border-radius:4px}
  button.fv-go{flex:1; min-width:0; min-height:32px; padding:5px 8px; border:0; border-radius:4px; background:transparent; text-align:left; font:inherit; color:var(--text); letter-spacing:0; cursor:pointer} button.fv-go:hover:not([aria-disabled="true"]), button.fv-go:focus-visible{background:#1d2731; outline:1px solid var(--cyan); outline-offset:-1px}
  .fv-l{display:flex; align-items:baseline; gap:6px; white-space:nowrap} .fv-l .it-sn, .fv-l > :first-child{font-weight:600} .fv-l .d{color:var(--text-dim); overflow:hidden; text-overflow:ellipsis}
  .fv-tag{padding:0 5px; border-radius:3px; background:var(--tag-fill); font-size:11px} .fv-n{display:block; margin-top:1px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap}
  .fv-r.off .fv-go{opacity:.45; cursor:default} .fv-r.gone .fv-go{opacity:.45; text-decoration:line-through}
  button.fv-i{flex:none; display:inline-flex; align-items:center; justify-content:center; width:30px; min-height:32px; margin:0; padding:0; border:0; border-radius:4px; background:transparent; color:var(--text-dim); cursor:pointer} button.fv-i:hover, button.fv-i:focus-visible{color:var(--cyan)} button.fv-s[aria-pressed="true"]{color:var(--text)}
  .fv-f{flex-wrap:wrap; align-items:center; gap:6px; padding:5px 8px} .fv-f > span{width:100%; font-weight:600} .fv-f input{flex:1; min-width:0} .fv-e{padding:4px 0 6px; color:var(--text-dim)}
  @media (max-width:899px){ .fv-wh{top:90px} }
  @media (max-width:599px){ button.fv-b, .it-map-box > button.fv-b{width:44px; height:44px; min-height:44px} .it-map-box > button.fv-b{left:auto; right:8px; top:60px} .it-map-box .it-rp-search{right:56px}
    .fv-pop{width:auto; right:8px; max-width:none; max-height:70%} .fv-it{left:8px; top:108px} .fv-wh{left:60px; top:var(--whCtlB, 60px)} button.fv-go, button.fv-i{min-height:44px} button.fv-i{width:40px} .fv-f input, .fv-f button{min-height:44px} }`; document.head.appendChild(st); }
