// Connection menu mockup, part 2 (build queue 140): the "stranded" sign (look B), its list and its tab on the map; not the build's code.
// Cut down from the approved mockup (look B only), plus the two lines proposed at the build review.
(() => {
  const RC = window.RC = {mass: false, menu: false}, e = escapeHtml;
  const alive = (l) => whHoleMark(l) !== 'gone';
  function work(l, ref, pilots){
    const G = whRtGraph(), src = G.idx(ref), hs = (x, drop, all) => (G.hole.get(x) || []).filter(q => q[1] !== drop && (all || q[1] === l || alive(q[1])));
    const run = (drop, all) => itRpSearch(G.N, src, (x) => { const a = x < G.n ? G.T.adj[x] : [], h = hs(x, drop, all); return h.length ? a.concat(h.map(q => q[0])) : a; }, () => 1, () => false);
    const A = run(null), B = run(l), Z = run(l, true), o = {cut: [], far: [], away: 0, old: ''};
    const weak = (x) => { const w = new Set(); for(let y = x; y !== src && B.par[y] >= 0; y = B.par[y]){ const q = hs(B.par[y], l).find(k => k[0] === y); if(q) for(const t of [whRtLifeTxt(q[1]), WH_RT_MASS[q[1].mass]]) if(t) w.add(t); } return [...w]; };
    for(const p of pilots){ const x = G.idx(p.sys), a = x === undefined ? -1 : A.len[x], b = x === undefined ? -1 : B.len[x];
      if(whIsJ(p.sys) && x === undefined)continue;   // not on this map: never mentioned (the owner)
      if(!whIsJ(p.sys) && (x === undefined || !hs(x, null).length)){ o.away++; continue; }
      if(a >= 0 && b < 0){ o.cut.push(p); if(!o.old && Z.len[x] >= 0) for(let y = x; y !== src && Z.par[y] >= 0; y = Z.par[y]){ const q = hs(Z.par[y], l, true).find(k => k[0] === y); if(q && !alive(q[1])){ o.old = `${whName(G.idOf(y))} → ${whName(G.idOf(Z.par[y]))}`; break; } } }
      else if(a >= 0 && b > a) o.far.push({...p, jumps: b, weak: weak(x)}); }
    const ord = (p, q) => (q.on === true) - (p.on === true) || whIsJ(q.sys) - whIsJ(p.sys) || p.name.localeCompare(q.name); o.cut.sort(ord); o.far.sort(ord); return o;
  }
  const sideOf = (l, menu) => l.a === whS.last || l.b === whS.last ? whS.last : l.a;
  const row = (p) => `<div class="${e('sh-pr' + (p.on === true ? '' : ' sh-dim'))}">${shAvHtml('char', p.id, p.name)}<span class="sh-pn">${e(p.name + (p.me ? ' (you)' : ''))}</span><span class="sh-pst">${e([p.jumps ? `${p.jumps} jumps` : '', ...(p.weak || []), whName(p.sys) + (whIsJ(p.sys) ? '' : ' (k-space)'), p.on === false ? 'logged off' : p.ship || ''].filter(Boolean).join(' · '))}</span></div>`;
  const PIL = (z) => `<svg width="${z}" height="${z}" viewBox="0 0 12 12" aria-hidden="true" fill="currentColor"><circle cx="6" cy="3.4" r="2.5"/><path d="M1.2 11.2a4.9 4.9 0 0 1 9.6 0z"/></svg>`;
  const SIGN = (z) => `<svg width="${z}" height="${z * .9}" viewBox="0 0 40 36" aria-hidden="true"><path d="M20 3.5 37 33H3z" fill="color-mix(in srgb, currentColor 18%, transparent)" stroke="currentColor" stroke-width="3" stroke-linejoin="round"/><g fill="currentColor"><circle cx="20" cy="17.2" r="3.7"/><path d="M12.8 29a7.3 7.3 0 0 1 14.4 0z"/></g></svg>`;
  function state(l, menu){
    const r = work(l, sideOf(l, menu), shFront().here), c = r.cut, f = RC.forgot && RC.forgot.length ? `${RC.forgot.length} of yours not tracked` : '';
    if(!c.length) return {r, k: 'none', n: 0, t: 'Nobody known would be stranded', s: f};
    const hi = l.mass === 'critical'; return {r, k: hi ? 'hi' : 'mid', n: c.length, t: hi ? 'Stranded if it closes, and it’s under 10%' : 'Stranded if this closes', s: shNames(c.map(p => ({name: p.name + (p.me ? ' (you)' : '')}))), q: f};
  }
  const sign = (l, menu) => { const x = state(l, menu), k = menu ? 'menu' : 'mass', w = x.k !== 'none';
    return `<button type="button" class="rs ${x.k}" data-rc="${k}" aria-expanded="${RC[k]}"><span class="rs-sign">${w ? SIGN(44) : PIL(26)}<i>${x.n}</i></span><span class="rs-t"><b>${e(x.t)}</b>${x.s ? `<small class="rs-s"><span>${e(x.s)}</span>${x.q ? `<span>\u00a0· ${e(x.q)}</span>` : ''}</small>` : ''}</span><span class="rs-c">${IT_CHEV}</span></button>`; };
  const box = (l, menu) => { const {r, k} = state(l, menu), sub = (t) => `<div class="hm-sub">${e(t)}</div>`, ks = r.cut.filter(p => !whIsJ(p.sys)).length, [bk, bt] = {hi: ['hm-v-risky', 'whhi'], mid: ['hm-v-slow', 'whmid'], none: ['rc-none', 'whk']}[k];
    return `<div class="hm-now rc-box ${bk}"><div class="hm-top"><span class="it-gtag ${bt}">${e(r.cut.length ? `${r.cut.length} would be stranded` : 'Nobody known would be stranded')}</span><span>${e(`If this closes, seen from ${whName(sideOf(l, menu))}`)}</span></div>`
      + (r.old ? sub(`⚠ There is another way, but ${r.old} is probably gone.`) : '') + (ks ? sub(`${ks} of them in k-space, locked out`) : '') + (r.cut.length ? `<div class="rc-rows">${r.cut.map(row).join('')}</div>` : '')
      + (!r.cut.length && r.far.length ? sub(`${r.far.length} ha${r.far.length === 1 ? 's' : 've'} a longer way back:`) + `<div class="rc-rows">${r.far.map(row).join('')}</div>` : '')
      + (r.away ? sub(`${r.away} elsewhere in k-space, not counted.`) : '')
      + (RC.wait ? sub(`Tracking ${RC.wait}: no location yet.`) : '')
      + (RC.forgot && RC.forgot.length ? `<div class="rc-fg"><span>${e(`Online, not tracked: ${RC.forgot.join(', ')}`)}</span><button type="button" data-rc-trk>Track</button></div>` : '') + sub('Only pilots sharing their location are checked.') + '</div>'; };
  const _m = whLnMenuHtml; window.whLnMenuHtml = (l) => { const h = _m(l), at = h.indexOf('<div class="ct"'); return h.slice(0, at) + sign(l, true) + (RC.menu ? box(l, true) : '') + h.slice(at); };
  const _p = hmPanelHtml; window.hmPanelHtml = () => { const h = _p(), H = hmState(), l = hmLinkLive(); return H.tab !== 'run' || hmPicking() || !l || H.pl ? h : h.replace(/(<select data-hm="link"[\s\S]*?<\/select><\/label>)/, (x) => x + `<div class="wide">${sign(l)}</div>` + (RC.mass ? `<div class="wide">${box(l)}</div>` : '')); };
  const _d = whDraw; window.whDraw = () => {
    _d(); const S = whS, M = S.M, p = hmPop(), menu = !!S.lnMenu, l = menu ? whLnOf(S.lnMenu) : p && !p.hidden ? hmLinkLive() : null; if(!l || !M || !M.gauges) return;
    const g = M.gauges.find(q => q.l === l), x = g && state(l, menu); if(!g || x.k === 'none') return;
    const cv = S.el.querySelector('.wh-box canvas'), c = cv.getContext('2d'), dpr = window.devicePixelRatio || 1, s = M.cam.s, C = whCols(), f = 1.35;
    c.setTransform(dpr, 0, 0, dpr, 0, 0); c.font = `800 ${11 * f}px ${getComputedStyle(document.body).fontFamily}`; const t = String(x.n), w = 37 * f + c.measureText(t).width, h = 18 * f, X = (g.q.x - M.cam.x) * s - w / 2, Y = (g.q.y - M.cam.y) * s - 13 * Math.max(s, .9) - h - 3, col = x.k === 'hi' ? C.hi : C.mid;
    c.fillStyle = C.bg; c.beginPath(); c.roundRect(X - 2, Y - 2, w + 4, h + 4, 6); c.fill(); c.fillStyle = col; c.beginPath(); c.roundRect(X, Y, w, h, 4); c.fill();
    c.fillStyle = c.strokeStyle = C.bg; c.lineWidth = 1.4 * f; c.lineJoin = 'round'; c.beginPath(); c.moveTo(X + 11 * f, Y + 4.4 * f); c.lineTo(X + 16.4 * f, Y + 13.4 * f); c.lineTo(X + 5.6 * f, Y + 13.4 * f); c.closePath(); c.fill(); c.stroke();
    c.strokeStyle = c.fillStyle = col; c.beginPath(); c.moveTo(X + 11 * f, Y + 7.4 * f); c.lineTo(X + 11 * f, Y + 10 * f); c.stroke(); c.beginPath(); c.arc(X + 11 * f, Y + 12.4 * f, .8 * f, 0, 6.283); c.fill();
    c.fillStyle = C.bg; c.beginPath(); c.arc(X + 25 * f, Y + 6.4 * f, 2.6 * f, 0, 6.283); c.fill(); c.beginPath(); c.arc(X + 25 * f, Y + 15 * f, 4.9 * f, Math.PI * 1.1, Math.PI * 1.9); c.fill(); c.fillText(t, X + 32.5 * f, Y + 13.2 * f);
  };
  window.rcRedraw = () => { whS.drawKey = ''; hmPaint(); whPaint(true); const m = whS.el.querySelector('.wh-smenu'); if(m && !m.hidden && whS.lnMenu){ const y = m.scrollTop; m.innerHTML = whLnMenuHtml(whLnOf(whS.lnMenu)); whMenuPlace(m, Number(m.dataset.ax), Number(m.dataset.ay)); m.scrollTop = y; } };
  document.addEventListener('click', (ev) => { const t = ev.target.closest && ev.target.closest('[data-rc-trk]'), b = ev.target.closest && ev.target.closest('[data-rc]'); if(!t && !b) return; ev.preventDefault(); ev.stopImmediatePropagation();
    if(t){ RC.wait = RC.forgot.join(', '); RC.forgot = []; } else RC[b.dataset.rc] = !RC[b.dataset.rc]; rcRedraw(); }, true);
  const css = document.createElement('style');
  css.textContent = `.rc-rows{display:flex; flex-direction:column; max-height:212px; overflow:auto;} .rc-rows .sh-pn{overflow:hidden; text-overflow:ellipsis; white-space:nowrap; min-width:0;} .rc-rows .sh-pst{margin-left:auto; text-align:right;} .wh-lnm .hm-now{flex:none; margin:2px 2px 8px; padding:8px 10px;} .rc-box.rc-none{--vc:var(--text-dim);}
    .rc-fg{display:flex; align-items:center; justify-content:space-between; gap:10px; margin-top:6px; color:var(--text);} .rc-fg button{flex:none; min-height:28px; padding:2px 12px;}
    .rs{--rs:var(--text-dim);} .rs.mid{--rs:var(--amber);} .rs.hi{--rs:var(--danger);}
    button.rs{display:flex; flex:none; flex-wrap:nowrap !important; align-items:center; gap:10px; width:100%; min-height:0; padding:8px 10px; border:1px solid color-mix(in srgb, var(--rs) 55%, var(--line)); border-radius:6px; background:color-mix(in srgb, var(--rs) 10%, transparent); color:var(--text); font:13px/1.35 var(--sans); text-align:left; cursor:pointer; box-sizing:border-box;}
    .rs .rs-t{flex:1 1 0 !important; min-width:0; display:flex; flex-direction:column;} .rs .rs-t b{color:var(--heading); font-weight:700;} .rs.hi .rs-t b{color:color-mix(in srgb, var(--danger) 70%, var(--heading));} .rs .rs-s{display:flex; min-width:0; font:12px/1.35 var(--sans); color:var(--text-dim);} .rs .rs-s span{flex:none; white-space:nowrap;} .rs .rs-s span:first-child{flex:0 1 auto; min-width:0; overflow:hidden; text-overflow:ellipsis;}
    .rs .rs-c{flex:none; color:var(--text-dim);} .rs .rs-c svg{display:block;} .rs[aria-expanded="true"] .rs-c svg{transform:rotate(180deg);} .rs-sign{flex:none; display:inline-flex; align-items:center; gap:6px; color:var(--rs);} .rs-sign i{font:800 30px/1 var(--sans); font-style:normal;}
    .wh-lnm button.rs{margin:4px 2px 8px; width:calc(100% - 4px);} .wh-smenu.wh-lnm{width:min(330px, calc(100% - 8px));} @media (max-width:599px){button.rs, .rc-fg button{min-height:44px;}}`;
  document.head.appendChild(css);
})();
