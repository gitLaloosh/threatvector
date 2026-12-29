// Mass panel mockup: a Cheat Sheet tab (fresh hole, battleships) and Types possible here, in both tabs.
(() => {
  const after = () => window.MD_LAYOUT !== 'today';
  // ---- Types here: the hole types that can be in the focused system (Types' data and focus: whTyFocus, whTySrc, whTyIn), by total mass, press to use
  const sheet = () => hmState().tab === 'sheet', cur = () => sheet() ? hmState().qt || '' : hmState().ty;
  const _box = hmTypeBoxHtml;
  const fromHas = (c, r) => { const x = whTySrc(c); return x.includes(r) || x.includes(r + 's'); };
  const heavy = () => { if(sheet()) return 305000; const S = hmRowShips().map(x => x.s), m = S.filter(x => !x.fin); return (m.length ? m : S).reduce((a, x) => Math.max(a, Math.min(...x.modes.map(y => y.m))), 0); };
  const clsRow = (id) => whIsJ(id) ? whCls(id) || '' : (() => { const i = whSec(id); if(i === null) return ''; if(itMapPochven(i)) return 'po'; const k = itMapSecClass(i); return k >= 5 ? 'hs' : k > 0 ? 'ls' : 'ns'; })();
  const codes = (v) => String(v || '').split(' ').filter(Boolean);
  function sets(){   // code -> {st: this system's own static, less: a static of other systems of the class}
    const H = hmState(), n = whFocus(), f = whTyFocus(), l = sheet() ? null : H.link, far = l ? (l.a === n ? l.b : l.a) : null, fr = far !== null ? clsRow(far) : '', lt = l ? hmLinkType(l, n) : null;
    const mine = codes(whStcOf(n).codes), theirs = far !== null ? codes(whStcOf(far).codes) : [], out = new Map(), inn = new Map();
    const less = (c, r, own) => own.length > 0 && !own.includes(c) && whTyIsStat(c, r);
    if(f.r) for(const c of Object.keys(IT_WH_TYPE)){ if(c === 'K162' || !IT_WH_LIFE[c]) continue;
      if(fromHas(c, f.r) && (!fr || IT_WH_TYPE[c] === fr)) out.set(c, {st: mine.includes(c), less: less(c, f.r, mine)});
      if(IT_WH_TYPE[c] === f.r && (!fr || fromHas(c, fr))) inn.set(c, {fr, st: theirs.includes(c), less: !!fr && less(c, fr, theirs)}); }
    return {f, fr, far, out: lt && lt.k162 ? new Map() : out, inn, k162: !!(lt && lt.k162)};
  }
  const KS = {hs: 'HS', ls: 'LS', ns: 'NS'}, short = (k) => KS[k] || whTyLab(k)[0];
  const kindCls = (k) => k === 'hs' ? 'it-sn s6' : k === 'ls' ? 'it-sn s3' : k === 'ns' ? 'it-sn s0' : 'd-' + (WH_BAND[k] || 'x');
  function chip(c, way, o){
    const all = whTySrc(c).map(x => /^c\ds$/.test(x) ? x.slice(0, 2) : x).filter((x, i, a) => a.indexOf(x) === i), src = o.fr ? [o.fr] : all, any = !o.fr && whTyAny(c), k = way === 'in' ? (src.length === 1 ? src[0] : 'x') : IT_WH_TYPE[c];
    const lab = way === 'in' ? (any ? 'any' : src.map(short).join('/')) : KS[IT_WH_TYPE[c]] || itWhDestTxt(c)[0], t = `${c}: ${any ? 'any class' : all.map(short).join(', ')} → ${itWhDestTxt(c)[0]}${o.st ? ' · a static of this connection’s system' : ''}${o.less ? ' · a static of other systems of this class, not this one' : ''}${whStcLifeTxt(c)}`;
    return `<button type="button" class="wh-sc ${o.st ? '' : 'wh-ty-wd '}${escapeHtml(kindCls(k))}${o.dim ? ' tp-dim' : ''}" data-tp="${escapeHtml(c)}" aria-pressed="${cur() === c}" title="${escapeHtml(t)}">${escapeHtml(c)} <b>${way === 'in' ? '← ' : '→ '}${escapeHtml(lab)}</b></button>`;
  }
  function rows(list){   // [code, way, o] by total mass, statics first, unlikely ones last
    const g = new Map(); for(const x of list){ const m = IT_WH_LIFE[x[0]][1]; if(!g.has(m)) g.set(m, []); g.get(m).push(x); }
    const rk = (o) => o.no ? 3 : o.st ? 0 : o.less ? 2 : 1;
    return [...g].sort((a, b) => a[0] - b[0]).map(([m, xs]) => `<div class="tp-r"><span>${escapeHtml(hmT(m))}</span><span class="wh-stc">${xs.sort((a, b) => rk(a[2]) - rk(b[2]) || a[0].localeCompare(b[0])).map(x => chip(...x)).join('')}</span></div>`).join('');
  }
  function grp(title, M, way){
    const hv = heavy(), L = [...M].map(([c, o]) => [c, way, {...o, dim: o.less}]), ok = L.filter(x => IT_WH_LIFE[x[0]][2] >= hv && !IT_WH_LIFE[x[0]][3]), n = L.length - ok.length;
    return `<div class="tp-g"><div class="tp-h">${title}</div>${ok.length ? rows(ok) : `<span class="wh-note">${sheet() ? 'None a battleship fits through.' : 'None these ships fit through.'}</span>`}${n ? `<span class="wh-note">${n} more too small for ${sheet() ? 'a battleship' : 'these ships'}, or regaining mass.</span>` : ''}</div>`;
  }
  function allHtml(S){
    const hv = heavy(), L = Object.keys(IT_WH_LIFE).filter(c => IT_WH_LIFE[c][2] >= hv && !IT_WH_LIFE[c][3]).map(c => { const o = S.out.get(c) || S.inn.get(c); return [c, S.out.has(c) || !S.inn.has(c) ? 'out' : 'in', o ? {...o, dim: o.less} : {dim: true, no: true}]; });
    return `<div class="tp-g">${rows(L)}</div>`;
  }
  const small = () => innerWidth < 700, allOn = () => hmState().tpAll === undefined ? !small() : hmState().tpAll;
  function typesHtml(){
    const H = hmState(), S = sets(), op = H.tpOpen === undefined ? !hmHole(cur()) : H.tpOpen, cl = S.f.r ? whTyLab(S.f.r)[0] : '';
    const nm = escapeHtml(S.f.name), here = `${nm} (${escapeHtml(cl)})`, far = S.far !== null ? `${escapeHtml(whName(S.far))}${S.fr ? ` (${escapeHtml(whTyLab(S.fr)[0])})` : ''}` : '';
    let b = '';
    if(op && !S.f.r) b = '<span class="wh-note">This system’s class isn’t known, so no types can be picked out.</span>';
    else if(op) b = (allOn() ? allHtml(S) : (S.k162 ? '' : grp(far ? `It shows a code: ${nm} → ${far}` : 'It shows a code: leads out of here', S.out, 'out')) + grp(far ? `It shows K162: comes from ${far}` : 'It shows K162: what it is on the far side', S.inn, 'in'))
      + `<div class="tp-f"><button type="button" class="dmg-chip" data-tp-all aria-pressed="${allOn()}">All types</button><span class="wh-note">Filled: a static of the system it leads from · faded: ${allOn() ? 'not expected here' : 'a static of other systems of that class'}</span></div>`;
    return `<div class="tp wide"><button type="button" class="it-whp-xb wh-sect" data-tp-x aria-expanded="${op}">${IT_CHEV}${S.f.r ? `${allOn() ? 'Hole types, lit if possible in' : 'Types possible in'} ${here}` : 'Hole types'}</button>${b}</div>`;
  }
  window.hmTypeBoxHtml = (n, l, lt, o) => { const h = _box(n, l, lt, o); return !after() || !h ? h : h + typesHtml(); };
  document.addEventListener('click', (e) => { const t = e.target.closest && e.target.closest('[data-tp], [data-tp-x], [data-tp-all]'); if(!t || !after()) return; e.stopPropagation(); const H = hmState(), d = t.dataset; let q;
    if(d.tp !== undefined){ if(sheet()) H.qt = d.tp; else { H.ty = d.tp; H.prev = null; H.pl = null; } H.tpOpen = false; q = '[data-tp-x]'; } else if(d.tpAll !== undefined){ H.tpAll = !allOn(); q = '[data-tp-all]'; } else { H.tpOpen = t.getAttribute('aria-expanded') !== 'true'; q = '[data-tp-x]'; }
    hmPaint(); const b = document.querySelector('.wh-pop[data-pop="mass"] ' + q); if(b) b.focus({preventScroll: true}); }, true);
  // ---- the cheat sheet: a tab of its own. Jumps by the type's total mass, [hot, cold, closes or crits %, closes %]
  const QS = {"1000000": {"start": [1, 1], "roll": {"yes": [1, 1, 100], "no": [2, 0, 95]}, "crit": {"yes": [0, 2, 93, 5], "no": [1, 1, 99, 0]}}, "2000000": {"start": [2, 2], "roll": {"yes": [2, 2, 100], "no": [4, 0, 95]}, "crit": {"yes": [0, 4, 93, 5], "no": [2, 2, 99, 0]}}, "3000000": {"start": [3, 3], "roll": {"yes": [2, 4, 66], "no": [5, 1, 66]}, "crit": {"yes": [4, 0, 95, 3], "no": [4, 2, 100, 0]}}, "3300000": {"start": [4, 2], "roll": {"yes": [3, 3, 56], "no": [6, 0, 47]}, "crit": {"yes": [2, 4, 100, 0], "no": [5, 1, 99, 0]}}, "5000000": {"start": [14, 0]}};
  // one pass: every ship out once, then in once, by total mass and number of ships
  const OP = {"2000000": {"4": {"start": [2, 2], "roll": {"yes": [1, 3, 50], "no": [4, 0, 96]}, "crit": {"yes": [0, 4, 94, 4], "no": [2, 2, 99, 0]}}}, "3000000": {"5": {"start": [5, 0], "roll": {"yes": [3, 2, 33], "no": [5, 0, 0]}, "crit": {"yes": [2, 3, 96, 3], "no": [5, 0, 99, 0]}}, "6": {"start": [3, 3], "roll": {"yes": [1, 5, 34], "no": [5, 1, 67]}, "crit": {"yes": [0, 6, 94, 4], "no": [4, 2, 100, 0]}}}, "3300000": {"6": {"start": [4, 2], "roll": {"yes": [3, 3, 57], "no": [6, 0, 47]}, "crit": {"yes": [1, 5, 100, 0], "no": [5, 1, 99, 0]}}}, "5000000": {"9": {"start": [6, 3], "roll": {"yes": [5, 4, 66], "no": [9, 0, 43]}, "crit": {"yes": [2, 7, 100, 0], "no": [8, 1, 97, 2]}}}};
  const jl = (q) => `<div class="qs-j">${q[0] ? `<span><b>${q[0]}</b> <i class="h">hot</i></span>` : ''}${q[1] ? `<span><b>${q[1]}</b> <i class="c">cold</i></span>` : ''}</div>`;
  const pct = (v) => v === 100 ? 'every time' : v + '%';
  const goalHtml = (e, goal, b) => { const q = e[goal][b]; return `<div><h5>${goal === 'roll' ? 'To roll' : 'To crit'}</h5>${jl(q)}<p>${goal === 'roll' ? !q[2] ? 'Crits, then HIC' : `Closes ${pct(q[2])}${q[2] < 100 ? ', else HIC' : ''}` : `Crits ${pct(q[2])}${q[3] ? `, closes ${q[3]}%` : ''}`}</p></div>`; };
  const colHtml = (e, b, k) => `<div class="qs-c hm-c ${WH_MASS_CM[k]}"><h4>${escapeHtml(WH_MASS_SAYS[k])}</h4>${goalHtml(e, 'roll', b)}${goalHtml(e, 'crit', b)}</div>`;
  function sheetHtml(){
    const H = hmState(), c = H.qt || '', h = hmHole(c), fits = h && !h.regen && h.J >= 305000, e = fits ? QS[h.M0] : null, os = e && OP[h.M0], ns = Object.keys(os || {}), op = !!(os && H.qo), on = ns.includes(H.qn) ? H.qn : ns[0]; let b = '';
    const flip = os ? `<div class="qs-f${op ? ' on' : ''}"><label><span><b>One pass</b><small>${ns.join(' or ')} ships, each out once, then in once</small></span><input type="checkbox" class="dmg-sw" role="switch" data-qs-op${op ? ' checked' : ''}></label>${op && ns.length > 1 ? `<div class="qs-n">${ns.map(x => `<button type="button" class="dmg-chip" data-qs-n="${x}" aria-pressed="${x === on}">${x} ships</button>`).join('')}</div>` : ''}</div>` : '';
    if(c && !h) b = `<div class="wh-note">${escapeHtml(c === 'K162' ? 'K162 is the exit side. Pick what it is on the far side.' : `“${c}” isn’t a wormhole type the page knows.`)}</div>`;
    else if(h && !e) b = `<div class="wh-note">${escapeHtml(h.regen ? `${c} regains its mass, so rolling it isn’t practical.` : fits ? `${c} is too small to do safely by a fixed list. Use New Run.` : `A battleship doesn’t fit through ${c}. Use New Run with smaller ships.`)}</div>` + (h.regen ? '' : '<div class="wh-acts"><button type="button" data-qs-go>New Run</button></div>');
    else if(e && !op) b = `<div class="qs"><div class="qs-h"><b>${escapeHtml(c)}</b> → ${escapeHtml(h.to)}<span>${escapeHtml(hmT(h.M0))}</span></div>${flip}<div class="qs-s"><h5>Fresh hole: start with</h5>${jl(e.start)}<p>${e.roll ? 'Last one in goes cold.' : 'Then one ship out and in cold, until it says less than 10%.'} Less than 50% ${e.roll ? 'before these are done' : 'in the first 6 jumps'}? It wasn’t fresh: use New Run.</p></div>`
      + (e.roll ? `<h5>Everyone home, Show Info says</h5><div class="qs-g">${colHtml(e, 'yes', 'reduced')}${colHtml(e, 'no', 'stable')}</div>` : '<div>Crits every time. To roll, the HIC finishes it.</div>')
      + `<div class="qs-w"><b>To roll, the last one in always goes hot.</b> Otherwise any order, any number of ships.</div><div class="qs-w"><b>Less than 10%:</b> nobody else goes out. Ships still out come in cold; to roll, the last one comes in hot. If it’s still there, the HIC finishes: out with ZPMEs on, in hot.</div>`
      + '<div class="wh-note">Jumps, not trips: out is one, in is one. For battleships of about 200,000 t cold, 300,000 t hot.</div><div class="wh-acts"><button type="button" data-qs-go>Different ships or a used hole: New Run</button></div></div>';
    else if(e){ const p = os[on];
      b = `<div class="qs"><div class="qs-h"><b>${escapeHtml(c)}</b> → ${escapeHtml(h.to)}<span>${escapeHtml(hmT(h.M0))}</span></div>${flip}<div class="qs-s"><h5>Fresh hole: all ${on} out</h5>${jl(p.start)}<p>${p.start[1] ? 'Cold first. ' : ''}Less than 50% before the last one is out? It wasn’t fresh: nobody else goes. Come in cold; to roll, the last one in goes hot.</p></div>`
        + `<h5>All ${on} out, Show Info says</h5><div class="qs-g">${colHtml(p, 'yes', 'reduced')}${colHtml(p, 'no', 'stable')}</div><div class="qs-w"><b>Coming in: cold first, hot last.</b></div><div class="qs-w"><b>Less than 10%:</b> the rest come in cold; to roll, the last one comes in hot. If it’s still there, the HIC finishes: out with ZPMEs on, in hot.</div>`
        + '<div class="wh-note">For battleships of about 200,000 t cold, 300,000 t hot.</div><div class="wh-acts"><button type="button" data-qs-go>Different ships or a used hole: New Run</button></div></div>'; }
    return `<div class="wh-addf hm-f"><label class="wh-lnk wide">Type <input type="text" data-qs value="${escapeHtml(c)}" placeholder="e.g. B274" aria-label="Type" maxlength="4" spellcheck="false" autocapitalize="characters"></label>${typesHtml()}</div>${b}`;
  }
  const _tabs = hmTabsHtml, _panel = hmPanelHtml;
  window.hmTabsHtml = () => { if(!after()) return _tabs(); const H = hmState(), t = ['saved', 'sheet'].includes(H.tab) ? H.tab : 'run';
    return '<div class="subtabs-list hm-tabs" role="tablist" aria-label="Crit or roll a hole">' + hmTabHtml('run', H.pl || H.prev ? 'This Run' : 'New Run', 0, t) + hmTabHtml('sheet', 'Cheat Sheet', 0, t) + hmTabHtml('saved', 'Saved Runs', hmRunsRead().length, t) + '</div>'; };
  window.hmPanelHtml = () => after() && sheet() ? hmHeadHtml() + hmTabsHtml() + sheetHtml() : _panel();
  document.addEventListener('click', (e) => { const t = e.target.closest && e.target.closest('[data-hm-tab], [data-qs-go]'); if(!t || !after()) return; const H = hmState(); e.stopPropagation();
    if(t.dataset.qsGo !== undefined){ if(!H.pl){ H.link = null; H.pick = false; H.ty = H.qt; H.st = 'fresh'; } H.tab = 'run'; } else { const k = t.dataset.hmTab; if(k === 'sheet' && !H.qt) H.qt = H.pl ? H.pl.H.code : H.ty || ''; H.tab = k; }
    H.tpOpen = undefined; hmPaint(); const b = document.querySelector('.hm-tabs [aria-selected="true"]'); if(b) b.focus({preventScroll: true}); }, true);
  document.addEventListener('click', (e) => { const t = e.target.closest && e.target.closest('[data-qs-n]'); if(!t || !after()) return; e.stopPropagation(); hmState().qn = t.dataset.qsN;
    hmPaint(); const b = document.querySelector(`[data-qs-n="${t.dataset.qsN}"]`); if(b) b.focus({preventScroll: true}); }, true);
  document.addEventListener('change', (e) => { if(!e.target.matches || !e.target.matches('[data-qs-op]') || !after()) return; e.stopPropagation(); hmState().qo = e.target.checked; hmPaint(); const b = document.querySelector('[data-qs-op]'); if(b) b.focus({preventScroll: true}); }, true);
  document.addEventListener('change', (e) => { if(!e.target.matches || !e.target.matches('[data-qs]')) return; e.stopPropagation(); hmState().qt = e.target.value.trim().toUpperCase(); hmState().tpOpen = undefined; hmPaint(); }, true);
  const css = document.createElement('style');
  css.textContent = `.qs{display:flex; flex-direction:column; gap:10px; font:13px/1.45 var(--sans); color:var(--text);} .qs h4, .qs h5, .qs p{margin:0;} .qs h5{font:600 12px var(--sans); color:var(--text-dim);}
    .qs-h{font-size:18px; color:var(--heading); display:flex; gap:8px; align-items:baseline;} .qs-h span{margin-left:auto; font:13px var(--mono); color:var(--text-dim);} .qs-s, .qs-c{background:var(--panel); border:1px solid var(--line); border-radius:6px; padding:10px 12px;}
    .qs-f{display:flex; flex-direction:column; gap:8px; padding:10px 12px; background:var(--panel); border:1px solid var(--line); border-radius:6px;} .qs-f.on{border-color:var(--cyan);} .qs-f label{display:flex; align-items:center; justify-content:space-between; gap:12px; cursor:pointer;} .qs-f label span{display:flex; flex-direction:column;} .qs-f label b{font-size:15px; color:var(--heading);} .qs-f small{font-size:12px; color:var(--text-dim);} .qs-n{display:grid; grid-auto-flow:column; grid-auto-columns:1fr; gap:6px;} .qs-n .dmg-chip{min-height:32px;} .qs-g{display:grid; grid-template-columns:1fr 1fr; gap:8px;} .qs-c{border-top:3px solid var(--lc);} .qs-c h4{font:600 15px var(--sans); color:var(--lc);} .qs-c h5{margin-top:12px;} .qs-s p, .qs-c p{font-size:12px; color:var(--text-dim); margin-top:4px;}
    .qs-j{display:flex; flex-direction:column; margin-top:4px; font-size:17px; line-height:1.4;} .qs-j b{display:inline-block; min-width:26px; color:var(--heading);} .qs-j i{font-style:normal; font-weight:600;} .qs-j .h{color:var(--cap-warn);} .qs-j .c{color:var(--cyan);} .qs-w{border-left:3px solid var(--danger); padding:2px 0 2px 10px;} .qs-w b{color:var(--heading);}
    .tp{display:flex; flex-direction:column; gap:8px;} .tp-g{display:flex; flex-direction:column; gap:5px;} .tp-h{font:600 12px var(--sans); color:var(--text);} .tp-r{display:grid; grid-template-columns:84px minmax(0,1fr); gap:8px; align-items:start; font:12px/1.7 var(--mono); color:var(--text-dim);} .tp-r .wh-stc{display:flex; flex-wrap:wrap; gap:4px;}
    .tp .wh-sc b{font-weight:400; font-size:11px;} .tp .tp-dim{opacity:.5;} .tp .tp-dim:hover, .tp .tp-dim:focus-visible{opacity:1;} .tp-f{display:flex; align-items:center; gap:8px;} .tp-f .dmg-chip{flex:none; min-height:32px;}
    @media(max-width:699px){.wh-pop.hm-pop:has([data-qs]){position:fixed; inset:56px 0 0 0; max-height:none; z-index:60;} .wh-pop.hm-pop:has(.tp-g):not(:has([data-qs])){max-height:90%;}
      .tp-r{grid-template-columns:76px minmax(0,1fr); gap:4px;} .tp-r > span:first-child{line-height:44px; font-size:11px; white-space:nowrap;} .tp-g{gap:0;} .tp-g + .tp-g{margin-top:6px;} .tp-r .wh-stc{gap:0 4px;} .tp button.wh-sc{min-height:44px; padding:0 6px;} .tp > button, .tp-f .dmg-chip{min-height:44px;}
      .hm-f:has([data-qs]){display:grid; grid-template-columns:104px minmax(0,1fr); gap:4px 12px; align-items:center;} .wh-pop .hm-f:has([data-qs]) > label.wh-lnk.wide{grid-column:1; font-size:0; gap:0; min-width:0;} .hm-f:has([data-qs]) > .tp > button{grid-column:2; text-align:left;} .wh-pop .hm-f label.wh-lnk.wide input[data-qs]{font-size:16px; min-height:44px; width:100%; min-width:0; box-sizing:border-box;} .hm-f:has([data-qs]) > .tp{display:contents;} .hm-f:has([data-qs]) > .tp > :not(button){grid-column:1/-1;}
      .qs-j{flex-direction:row; gap:16px; margin-top:2px;} .qs-j b{min-width:0; margin-right:2px;} .qs-s p, .qs-c p{margin-top:2px;} .qs-f{padding:4px 12px;} .qs-n{padding-bottom:6px;}
      .qs-n .dmg-chip{min-height:44px;} .qs-f label{min-height:44px;} .qs{gap:8px;} .qs-g{grid-template-columns:minmax(0,1fr);} .qs-c{display:grid; grid-template-columns:1fr 1fr; gap:0 12px; padding:8px 10px;} .qs-c h4{grid-column:1/-1;} .qs-c h5{margin-top:4px;} .qs-s{padding:6px 10px;} .qs .qs-c{padding:6px 10px;}}`;
  document.head.appendChild(css);
})();
