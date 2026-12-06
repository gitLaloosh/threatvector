// MOCKUP prototype: the Wormholes tab's Types lookup (Project doc claude/roadmap/wh-types-lookup-plan.md).
// Runs after the real page's script (main 40d6967). Where a type leads and its lifetime and masses are CCP's (IT_WH_TYPE, IT_WH_LIFE, already
// in the page); where it can appear is Wanderer's community list (MOCK_WH_FROM, gen_data_ty.py); "a static in this class" comes from the page's
// own statics list (INTEL_WH_STC) and CCP's classes (INTEL_WH). The chain is made up: CCP's own wormhole systems picked by class, nobody in them.
(function(){
  'use strict';
  const FROM = MOCK_WH_FROM;
  const J6 = ['c1', 'c2', 'c3', 'c4', 'c5', 'c6'];
  // rows (where you are) and columns (where it leads); "other" holds C13, Pochven, Drifter and C729's "?" with their names on the chip
  const ROWS = [...J6, 'th', 'c13', 'dr', 'po', 'hs', 'ls', 'ns', 'any'];
  const COLS = [...J6, 'hs', 'ls', 'ns', 'th', 'oth'];
  const LAB = {any: ['Any C1–C6', 'any class from C1 to C6'], oth: ['Other', 'C13, Pochven, a Drifter system or no fixed place']};
  const lab = (k) => (LAB[k] || IT_WH_DEST[k] || [k, k]);
  const kind = (k) => k === 'hs' ? 'it-sn s6' : k === 'ls' ? 'it-sn s3' : k === 'ns' ? 'it-sn s0' : 'd-' + (WH_BAND[k] || 'x');   // the map key's colours
  const srcOf = (c) => String(FROM[c] || '').split(' ').filter(Boolean);
  const anyJ = (c) => { const s = srcOf(c); return J6.every(k => s.includes(k)); };
  const colOf = (c) => COLS.includes(IT_WH_TYPE[c]) ? IT_WH_TYPE[c] : 'oth';
  let ST = null;   // code -> Set of classes where some system has it as a static (the page's own lists)
  function statIn(){
    if(ST) return ST; ST = {}; const T = whTable();
    T.stc.forEach((codes, i) => { const k = WH_CLS_KEY[T.cls[i]]; if(k) String(codes || '').split(' ').filter(Boolean).forEach(c => (ST[c] = ST[c] || new Set()).add(k)); });
    return ST;
  }
  function inRow(c, r){
    if(r === 'any') return anyJ(c);
    const s = srcOf(c); if(!(s.includes(r) || s.includes(r + 's'))) return false;
    return !(anyJ(c) && J6.includes(r));   // the holes found in every class C1-C6 sit on their own row (as on his chart); Thera and C13 keep theirs
  }
  const shOnly = (c, r) => { const s = srcOf(c); return !s.includes(r) && s.includes(r + 's'); };
  const isStat = (c, r) => r !== 'any' && !!(statIn()[c] && statIn()[c].has(r));
  function codes(r, col){ return Object.keys(IT_WH_TYPE).filter(c => c !== 'K162' && colOf(c) === col && inRow(c, r)).sort(); }
  function chip(c, r, other){
    const st = isStat(c, r), k = whStcKind(c), cls = k[0] === 's' && k !== 'sp' ? 'it-sn ' + k : 'd-' + k;
    const where = itWhDestTxt(c), t = `${c} leads to ${where[1]}${st ? ' · a static in ' + lab(r)[0] : ''}${shOnly(c, r) ? ' · only in shattered ' + lab(r)[0] + ' systems' : ''}${whStcLifeTxt(c)}`;
    return `<button type="button" class="wh-sc${st ? '' : ' wty-wd'} ${cls}" data-wty="${escapeHtml(c)}" data-wty-r="${escapeHtml(r)}" title="${escapeHtml(t)}">${escapeHtml(c)}${other ? ` <b>${escapeHtml(where[0])}</b>` : ''}${shOnly(c, r) ? '<sup>sh</sup>' : ''}</button>`;
  }
  function focusRow(){
    const id = whFocus(); if(id === null) return {r: '', name: ''};
    if(whIsJ(id)) return {r: whCls(id) || '', name: whName(id)};
    const k = whSecKey(id); return {r: k === null ? '' : k >= 5 ? 'hs' : k > 0 ? 'ls' : 'ns', name: whName(id)};
  }
  let pick = null, det = '';   // the phone's From (null: the class in focus) and the code tapped last ("code|row")
  function detHtml(){
    if(!det) return '<span class="wh-note" data-wty-det>Tap a code for its life and mass.</span>';
    const [c, r] = det.split('|'), d = IT_WH_LIFE[c], f = (x) => Number(x).toLocaleString('en-US'), also = srcOf(c).map(x => x.replace(/s$/, '')).filter((x, i, a) => a.indexOf(x) === i && x !== r).map(x => lab(x)[0]);
    const bits = [`<b>${escapeHtml(c)}</b> ${escapeHtml(lab(r)[0])} → ${escapeHtml(itWhDestTxt(c)[0])}`, isStat(c, r) ? `a static in ${lab(r)[0]}` : 'wandering',
      shOnly(c, r) ? `only in shattered ${lab(r)[0]} systems` : '', d ? `up to ${d[0] % 60 ? (d[0] / 60).toFixed(1) : d[0] / 60} h` : '', d ? `${f(d[1])} t in all` : '', d ? `${f(d[2])} t per jump` : '',
      d && d[3] ? `regains ${f(d[3])} t` : '', also.length ? `also from ${also.join(', ')}` : ''].filter(Boolean);
    return `<span class="wty-det" data-wty-det>${bits.map((b, i) => i ? escapeHtml(b) : b).join(' · ')}</span>`;
  }
  function gridHtml(fr){
    const head = `<tr><th scope="col"><span class="wh-note">From ╲ To</span></th>${COLS.map(k => `<th scope="col"><span class="wh-sc ${kind(k)}" title="${escapeHtml('Leads to ' + lab(k)[1])}">${escapeHtml(lab(k)[0])}</span></th>`).join('')}</tr>`;
    const rows = ROWS.map(r => `<tr${r === fr ? ' class="on"' : ''}><th scope="row"><span class="wh-sc ${r === 'any' ? 'd-x' : kind(r)}" title="${escapeHtml('In ' + lab(r)[1])}">${escapeHtml(lab(r)[0])}</span></th>`
      + COLS.map(k => `<td>${codes(r, k).map(c => chip(c, r, k === 'oth')).join('')}</td>`).join('') + '</tr>').join('');
    return `<div class="wty-grid"><table><thead>${head}</thead><tbody>${rows}</tbody></table></div>`;
  }
  function listHtml(fr){
    const r = pick || fr || 'c1';
    const opts = ROWS.map(k => [k, k === fr ? `${lab(k)[0]} (in focus)` : lab(k)[0]]);
    const li = COLS.map(k => { const cs = codes(r, k); return cs.length ? `<div class="wty-li"><span class="wh-sc ${kind(k)}">→ ${escapeHtml(lab(k)[0])}</span><span class="wty-cs">${cs.map(c => chip(c, r, k === 'oth')).join('')}</span></div>` : ''; }).join('');
    return `<div class="wty-list"><label class="wty-from">From <select data-wty-from aria-label="From">${whOptsHtml(opts, r)}</select></label>${li || '<span class="wh-note">No holes from here.</span>'}</div>`;
  }
  function paint(){
    const p = whS.el.querySelector('.wh-pop[data-pop="types"]'); if(!p || p.hidden) return;
    const f = focusRow(), body = p.querySelector('[data-wty-body]');
    body.innerHTML = `<div class="wty-top">${f.r ? `<span class="wh-note">In focus: ${escapeHtml(f.name)} (${escapeHtml(lab(f.r)[0])}).</span>` : ''}${detHtml()}</div>`
      + gridHtml(f.r) + listHtml(f.r)
      + '<span class="wh-note">Filled: a static there · plain: wandering</span>';
    const top0 = body.querySelector('.wty-top').offsetHeight - 10; body.querySelectorAll('.wty-grid thead th').forEach(th => { th.style.top = top0 + 'px'; });   // the column heads stay under the top line
    const on = body.querySelector('.wty-grid tr.on');   // the lit row in view (the grid scrolls inside the pop-up)
    if(on && on.offsetParent){ const top = body.querySelector('.wty-top').offsetHeight; p.scrollTop = Math.max(0, on.getBoundingClientRect().top - p.getBoundingClientRect().top + p.scrollTop - top - 40); }
  }
  const TY_SVG = '<svg width="15" height="15" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="1.5" y="1.5" width="13" height="13" rx="2"/><path d="M1.5 6h13M1.5 10.5h13M6 1.5v13M10.5 1.5v13"/></svg>';
  const css = `
  .wh-pop[data-pop="types"]{width:min(780px, calc(100% - 16px));}
  .wty-grid{overflow:visible;} .wty-grid table{border-collapse:collapse; width:100%;}
  .wty-grid th, .wty-grid td{padding:3px 3px; border-bottom:1px solid var(--line-soft); vertical-align:top; text-align:left;}
  .wty-grid td{display:table-cell;} .wty-grid thead th{position:sticky; z-index:1; background:var(--panel-2);} .wty-grid td > button + button{margin-top:3px;} .wty-grid td > button{display:block;}
  .wty-grid tr.on > *{background:color-mix(in srgb, var(--cyan) 12%, transparent);}
  button.wh-sc{border:0; cursor:pointer; min-height:0; line-height:1.4;} button.wh-sc:hover{background:var(--tag-fill-hover);} button.wh-sc.wty-wd{background:none;}
  button.wh-sc[aria-pressed="true"]{background:var(--tag-on);} .wh-sc sup{font-size:9px; margin-left:1px;}
  .wty-top{position:sticky; top:-10px; z-index:1; margin:-2px -12px 0; padding:4px 12px 6px; display:flex; flex-direction:column; gap:3px; background:var(--panel-2); border-bottom:1px solid var(--line);}
  .wty-det{font-size:12px; color:var(--text);} .wty-det b{color:var(--heading);}
  .wty-list{display:none; flex-direction:column; gap:6px;} .wty-from{display:flex; align-items:center; gap:8px;} .wty-from select{flex:1;}
  .wty-li{display:flex; align-items:flex-start; gap:8px;} .wty-li > .wh-sc{flex:none; min-width:64px;} .wty-cs{display:flex; flex-wrap:wrap; gap:6px;}
  @media (max-width:699px){ .wty-grid{display:none;} .wty-list{display:flex;} }
  @media (max-width:599px){ .wty-list button.wh-sc, .wty-from select{min-height:44px;} .wty-li > .wh-sc{line-height:44px; padding-top:0; padding-bottom:0;} }
  #tyBar{position:fixed; z-index:99999; left:50%; transform:translateX(-50%); top:8px; display:flex; flex-wrap:wrap; gap:6px; align-items:center; max-width:calc(100vw - 24px); box-sizing:border-box;
    padding:8px 10px; border:1px dashed var(--amber); border-radius:6px; background:#12171c; color:var(--text); font:12px var(--sans); box-shadow:0 6px 20px rgba(0,0,0,.6);}
  #tyBar b{color:var(--amber);} #tyBar button{min-height:28px; padding:0 9px; font-size:12px;} #tyBar.fold > :not(.ty-fold){display:none;}
  @media (max-width:599px){ #tyBar{left:8px; right:8px; transform:none; top:auto; bottom:8px;} }
  `;
  // the pop-up's own ⓘ (as Mass has whmap#mass): how to read it and where the data comes from
  CARD_INFO['whmap#types'] = [
    'Which hole types can appear in each kind of system (rows) and where each leads (columns). The row of the system in focus is lit; on a phone, pick From.',
    '[Reading it] Filled: a static in some system of that class. Plain: a wandering hole. sh: only in shattered systems of that class. Any C1–C6: holes that can appear in every class from C1 to C6, not repeated on those six rows. Other: C13, Pochven and Drifter systems. Tap a code for its lifetime and masses.',
    '[Where it comes from] Where a hole leads, its lifetime and masses are CCP’s. Where it can appear comes from a community list (Wanderer), updated with the statics; CCP doesn’t publish it, so it can be wrong.'];
  INFO_TITLE['whmap#types'] = 'How the Types lookup works';
  const stl = document.createElement('style'); stl.textContent = css; document.head.appendChild(stl);

  // ---- the toolbar button (after Mass) and its pop-up, the page's own .wh-tb and .wh-pop
  const oShell = whShellHtml;
  whShellHtml = function(){
    const h = oShell.apply(this, arguments), at = h.indexOf('<button type="button" class="it-map-clr wh-tb" data-wh-pop="share"');
    const btn = `<button type="button" class="it-map-clr wh-tb" data-wh-pop="types" aria-expanded="false" title="Which hole types appear where, and where they lead" aria-label="Hole types">${TY_SVG}<span>Types</span></button>`;
    const pop = `<div class="wh-pop" data-pop="types" role="dialog" aria-label="Hole types" hidden><div class="wh-poph">Hole types: where they appear, where they lead<span class="hm-hr">${infoBtnHtml('whmap#types')}<button type="button" class="x-close" data-wh-popx aria-label="Close" title="Close (Esc)">×</button></span></div><div data-wty-body></div></div>`;
    return at < 0 ? h : h.slice(0, at) + btn + h.slice(at).replace('<div class="wh-pop" data-pop="share"', pop + '<div class="wh-pop" data-pop="share"');
  };
  const oPop = whPop;
  whPop = function(k){ const r = oPop.apply(this, arguments); if(k === 'types'){ pick = null; det = ''; paint(); } return r; };
  const oSel = whSelect;
  whSelect = function(id){ const r = oSel.apply(this, arguments); pick = null; paint(); return r; };   // the lit row follows the focus
  document.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-wty]'); if(!b) return;
    det = det === `${b.dataset.wty}|${b.dataset.wtyR}` ? '' : `${b.dataset.wty}|${b.dataset.wtyR}`;
    const p = b.closest('.wh-pop'); p.querySelector('[data-wty-det]').outerHTML = detHtml();   // the detail line sits in the sticky top, so it shows wherever you tapped
    p.querySelectorAll('[data-wty]').forEach(x => x.setAttribute('aria-pressed', String(`${x.dataset.wty}|${x.dataset.wtyR}` === det)));
  });
  document.addEventListener('change', (e) => { if(e.target.matches && e.target.matches('[data-wty-from]')){ pick = e.target.value; det = ''; paint(); } });

  // ---- made-up chain: CCP's wormhole systems picked by class (C3 home, C2, C5, a highsec exit), nobody in them
  function pickCls(k, n){ const T = whTable(); let seen = 0; for(let i = 0; i < T.ids.length; i++){ if(WH_CLS_KEY[T.cls[i]] === k && /^J\d{6}$/.test(T.names[i]) && seen++ === n) return T.ids[i]; } return null; }
  const P = () => ({c3: pickCls('c3', 40), c2: pickCls('c2', 75), c5: pickCls('c5', 120), hs: 30002187, c6: pickCls('c6', 30)});
  function seed(){
    if(localStorage.getItem('tvWhChain')) return;
    const p = P(), T0 = Date.now() - 2 * 3600e3, path = [p.c3, p.c2, p.c3, p.c5, p.c6, p.c5, p.c3, p.hs];
    path.forEach((id, i) => whSeen(id, T0 + i * 60e3, false));
    const S = whState(); S.mk[p.c3] = {st: 'home', tag: 'HOME', lock: true}; whSave(); whMkSave(); S.drawKey = '';
  }
  function bar(){
    const b = document.createElement('div'); b.id = 'tyBar';
    b.innerHTML = '<b>MOCKUP</b><span>Types:</span><button type="button" data-m="open">Open Types</button><button type="button" data-m="c3">Focus the C3</button><button type="button" data-m="c5">the C5</button>'
      + '<button type="button" data-m="hs">the highsec exit</button><button type="button" data-m="reset">Reset</button><button type="button" class="ty-fold" data-m="fold" aria-label="Fold the bar">⇕</button>';
    b.addEventListener('click', (e) => {
      const m = e.target.closest('button') && e.target.closest('button').dataset.m; if(!m) return;
      if(m === 'fold'){ b.classList.toggle('fold'); return; }
      if(m === 'open'){ const p = whS.el.querySelector('.wh-pop[data-pop="types"]'); if(p.hidden) whPop('types'); return; }
      if(m === 'reset'){ for(const k of ['tvWhChain', 'tvWhMarks', 'tvWhSigs', 'tvWhEnds', 'tvWhSecs', 'tvWhPanels']) localStorage.removeItem(k); location.reload(); return; }
      const id = P()[m]; if(!id) return; whSelect(id); setTimeout(() => { const q = whS.el.querySelector('.wh-pop[data-pop="types"]'); if(q.hidden) whPop('types'); else paint(); }, 50);
    });
    document.body.appendChild(b);
  }
  function start(){
    seed(); bar(); switchTab('wh');
    setTimeout(() => { whSelect(P().c3); whPop('types'); }, 300);
  }
  if(document.readyState === 'complete') setTimeout(start, 50); else window.addEventListener('load', () => setTimeout(start, 50));
})();
