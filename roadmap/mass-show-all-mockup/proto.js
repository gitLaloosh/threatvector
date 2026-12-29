// Show all mockup: one switch at the top of the hole types list, in both tabs, off at first. Off: only the types possible here (nothing faded). On: every type, the rest faded.
(() => {
  const after = () => window.MD_LAYOUT !== 'today', all0 = hmTypesAll, html0 = hmTypesHtml, list0 = hmTypeListHtml, sets0 = hmTypeSets;
  window.hmTypesAll = () => after() ? hmState().tpAll === true : all0();
  // off: a static of other systems of this class (not this one) isn't possible here, so it goes too
  window.hmTypeSets = () => { const S = sets0(); if(after() && !hmTypesAll()) for(const M of [S.out, S.inn]) for(const [c, o] of [...M]) if(o.less) M.delete(c); return S; };
  window.hmTypeListHtml = (S, all) => { const h = list0(S, all); if(!after()) return h; const i = h.lastIndexOf('<div class="hm-tpf">');
    return h.slice(0, i) + (S.f.r ? `<span class="wh-note">Filled: a static of the system it leads from${all ? ' · faded: not expected here' : ''}</span>` : ''); };
  window.hmTypesHtml = () => { const h = html0(); if(!after()) return h; const i = h.indexOf('<button'), j = h.indexOf('</button>') + 9, op = h.slice(i, j).includes('aria-expanded="true"');
    return h.slice(0, i) + '<div class="tph">' + h.slice(i, j) + (op ? `<label class="tpsw">Show all <input type="checkbox" class="dmg-sw" role="switch" data-sa${hmTypesAll() ? ' checked' : ''}></label>` : '') + '</div>' + h.slice(j); };
  document.addEventListener('change', (e) => { if(!e.target.matches || !e.target.matches('[data-sa]')) return; e.stopPropagation(); hmState().tpAll = e.target.checked; hmPaint(); const b = document.querySelector('[data-sa]'); if(b) b.focus({preventScroll: true}); }, true);
  const css = document.createElement('style');
  css.textContent = `.tph{display:flex; align-items:center; justify-content:space-between; gap:4px 12px;} .tph > button{text-align:left;} .tpsw{display:flex; align-items:center; gap:8px; flex:none; font:12.5px var(--sans); color:var(--text); cursor:pointer;}
    @media (max-width:599px){.tpsw{min-height:44px;} .hm-sheet .hm-tp > .tph{display:contents;} .hm-sheet .tph > button{grid-column:2; text-align:left;} .hm-sheet .tph > .tpsw{grid-column:1/-1; justify-content:space-between;}}`;
  document.head.appendChild(css);
})();
