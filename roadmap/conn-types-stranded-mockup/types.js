// Connection menu mockup, part 1 (build queue 141): page functions wrapped by name to show the look and the words; not the build's code.
// Cut down from the approved connection types mockup: the types, the ID boxes, ship size from the type, the spacing.
(() => {
  const wrap = (nm, f) => { const o = window[nm]; window[nm] = function(...a){ return f(o, ...a); }; };
  const oth = (l, n) => l.a === n ? l.b : l.a, ro = () => { const fm = shFront(); return !!(fm && shRo(fm)); };
  const tyAt = (l, n) => { const e = whEnd(l, n), s = whSide(l, n); return (e && e.type) || (s && s.type) || ''; };
  const real = (l) => [tyAt(l, l.a), tyAt(l, l.b)].find(t => t && t !== 'K162') || '';
  wrap('hmLinkType', (o, l) => { const t = real(l); return {code: t, k162: !t && [l.a, l.b].some(n => tyAt(l, n) === 'K162')}; });
  wrap('whLifeDflt', (o, l) => { const t = real(l), h = t && IT_WH_LIFE[t] ? IT_WH_LIFE[t][0] / 60 : 0; return h ? (WH_LIFE_CODE[h] ? {code: WH_LIFE_CODE[h], why: `${t} lives ${h} h`} : null) : o(l); });
  wrap('whSideTxt', (o, l, n) => o(l, n) || tyAt(l, n));
  const szOf = (t) => { const j = t && IT_WH_LIFE[t] ? IT_WH_LIFE[t][2] : 0; return !j ? '' : j <= 5000 ? 'small' : j <= 62000 ? 'medium' : j < 1000000 ? 'large' : 'xl'; };
  wrap('whSizeOf', (o, l) => { if(l.size) return o(l); const s = szOf(real(l)); return s ? {size: s, dflt: true} : o(l); });
  let judge = false;
  wrap('whSp', (o, d) => d === 'lr' && !judge ? {c: whSnapOn() ? 216 : 225, r: o(d).r} : o(d));
  wrap('whTreeDir', (o, T, phone) => { judge = true; try{ return o(T, phone); } finally { judge = false; } });
  const unk = {C729: 1, O753: 1, R327: 1};
  function codes(l, n){
    const f = whTyRowOf(n), t = whTyRowOf(oth(l, n)), own = whStcOf(n).codes.split(' ').filter(Boolean), cur = tyAt(l, n), out = [];
    if(f && t) for(const c of Object.keys(IT_WH_LIFE)){
      if(unk[c]){ if((c === 'C729' && f === 'po') || (c !== 'C729' && t === 'po' && f !== 'po')) out.push([c, {dim: true}]); continue; }
      if(whTyHas(c, f) && IT_WH_TYPE[c] === t){ const st = own.includes(c); out.push([c, {st, dim: !st && own.length > 0 && whTyIsStat(c, f)}]); } }
    if(cur && cur !== 'K162' && !out.some(x => x[0] === cur)) out.push([cur, {dim: true}]);
    return out;
  }
  const chip = (c, o, l, n) => { const on = tyAt(l, n) === c, k = c === 'K162';
    return `<button type="button" class="${['wh-sc', 'wh-ty-wd', k ? 'd-x' : whTyKind(IT_WH_TYPE[c]), o.dim ? 'dim' : ''].filter(Boolean).join(' ')}" data-ct="${n}:${c}" aria-pressed="${on}" aria-disabled="${ro()}">${c} <b>${k ? 'exit' : '→ ' + escapeHtml(itWhDestTxt(c)[0])}</b>${o.st ? '<i class="ct-st">static</i>' : ''}</button>`; };
  function sideHtml(l, n){
    const e = whEnd(l, n), L = codes(l, n), by = new Map(), rk = (o) => o.st ? 0 : o.dim ? 2 : 1;
    for(const x of L){ const m = IT_WH_LIFE[x[0]][1]; if(!by.has(m)) by.set(m, []); by.get(m).push(x); }
    return `<div class="hm-tp ct-s" role="group" aria-label="Type in ${escapeHtml(whName(n))}"><div class="ct-h"><b>In ${whNameHtml(n)} it shows</b><input type="text" data-ct-sig="${n}" value="${escapeHtml(e && e.sig || '')}" placeholder="Sig ID" aria-label="Signature ID in ${escapeHtml(whName(n))}" maxlength="7" spellcheck="false" autocapitalize="characters"></div>`
      + [...by].sort((a, b) => a[0] - b[0]).map(([m, xs]) => `<div class="hm-tpr"><span>${hmT(m)}</span><span class="wh-stc">${xs.sort((a, b) => rk(a[1]) - rk(b[1]) || a[0].localeCompare(b[0])).map(x => chip(x[0], x[1], l, n)).join('')}</span></div>`).join('')
      + `<div class="hm-tpr"><span>or</span><span class="wh-stc">${chip('K162', {}, l, n)}</span></div></div>`;
  }
  const life = {lt1h: '< 1 h', eol: 'EOL', lt4h5: '< 4.5 h', lt12h: '< 12 h', lt16h: '< 16 h', lt1d: '< 24 h', lt2d: '< 48 h'};
  wrap('whLnMenuHtml', (o, l) => {
    let h = o(l).replace(/<small>[^]*?<\/small>/, ''); const at = h.indexOf('<div class="wh-lnk"'), sz = whSizeOf(l), t = real(l), d = !l.life && whLifeDflt(l);
    h = h.slice(0, at) + `<div class="ct">${sideHtml(l, l.a)}${sideHtml(l, l.b)}</div>` + h.slice(at);
    if(d && t) h = h.replace('<span>Life</span>', `<span>Life · ${escapeHtml(life[d.code])} from ${t}</span>`);
    if(sz.dflt && t) h = h.replace('<span>Ship size</span>', `<span>Ship size · ${WH_SIZE_T[sz.size]} from ${t}</span>`).replace(`data-wh-ln="size:${sz.size}"`, `data-ct-df data-wh-ln="size:${sz.size}"`);
    return h;
  });
  document.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-ct]'); if(!b) return; const l = whS.lnMenu && whLnOf(whS.lnMenu); if(!l || ro()) return;
    const [ns, c] = b.dataset.ct.split(':'), n = Number(ns), x = oth(l, n), on = tyAt(l, n) === c, ot = tyAt(l, x), sg = (q) => { const i = whS.el.querySelector(`[data-ct-sig="${q}"]`); return i ? i.value.trim().toUpperCase() : ''; };
    whEndSet(l, n, sg(n), on ? '' : c); whEndSet(l, x, sg(x), on ? '' : c === 'K162' ? (ot === 'K162' ? '' : ot) : 'K162'); rcRedraw();
  });
  const css = document.createElement('style');
  css.textContent = `.ct{display:flex; flex-direction:column; gap:10px; padding:2px 2px 8px; margin-bottom:4px; border-bottom:1px solid var(--line);} .ct .hm-tp{gap:3px;} .ct-h{display:flex; align-items:center; justify-content:space-between; gap:8px;} .ct-h b{white-space:nowrap; overflow:hidden; text-overflow:ellipsis; font:600 12px var(--sans); color:var(--text); min-width:0;}
    .wh-smenu .ct-h input{flex:none; min-width:0; width:92px !important; min-height:26px; padding:2px 8px; font:12px var(--mono); box-sizing:border-box;} .ct .wh-stc{display:flex; flex-wrap:wrap; gap:2px 6px;} .ct .hm-tpr > span:first-child{white-space:nowrap;}
    .ct button.wh-sc[aria-pressed="true"]{background:var(--tag-on); box-shadow:inset 0 0 0 1px var(--cyan); opacity:1;} .ct-st{font:400 11px var(--sans); color:var(--text-dim); margin-left:5px;}
    [data-ct-df]{box-shadow:inset 0 -2px 0 color-mix(in srgb, var(--cyan) 50%, transparent) !important;}
    @media (max-width:599px){.wh-smenu .ct-h input{min-height:44px; font-size:16px; width:112px !important;} .ct .hm-tpr .wh-stc{gap:0 6px;}}`;
  document.head.appendChild(css);
})();
