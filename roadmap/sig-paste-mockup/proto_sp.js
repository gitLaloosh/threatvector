// Signatures without the paste box (mockup layout "After"; "Today" is the page as it is). Replaces whPasteHtml, whSgListHtml, whLActsHtml,
// whSgResHtml and whLAct by name, and adds three document listeners (paste, keydown, copy), each a no-op in layout "Today".
// The owner, 2026-12-10: "can we get rid of the input box and treat the list area like it's the input itself?", "support ctrl+a, ctrl+c, ctrl+v",
// then "go with your recommendations on all 7".
(() => {
  const O = {whPasteHtml, whSgListHtml, whLActsHtml, whSgResHtml, whLAct, whListHtml};
  const after = () => (window.SP_LAYOUT || 'after') === 'after';
  const PASTE_SVG = '<svg viewBox="0 0 12 12" width="12" height="12" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.2" y="2" width="7.6" height="9" rx="1"/><path d="M4.3 2V1.2h3.4V2M4.3 5.6h3.4M4.3 7.8h2.2"/></svg>';
  const PASTE_TIP = 'Paste a scan (Ctrl+V anywhere on this tab)';
  const css = document.createElement('style');
  css.textContent = '.wh-sgdrop{display:flex; flex-direction:column; align-items:center; gap:4px; padding:16px 10px; background:var(--panel-2); border-radius:3px; font:12px/1.5 var(--sans); color:var(--text-dim); text-align:center; cursor:text;}'   // an empty state: the fill, dim text, no dashes (CLAUDE.md UI rules)
    + ' .wh-sgdrop b{color:var(--heading); font-weight:600;} .wh-sgdrop:focus-visible{outline:none; box-shadow:0 0 0 1px var(--cyan), 0 0 0 3px var(--accent-ring);}'   // the paste target takes a text field's focus look
    + ' @media (max-width: 599px){ .wh-lnw, .wh-sgkb{display:none;} } @media (min-width: 600px){ .wh-sgph{display:none;} }';
  document.head.appendChild(css);
  // the bar: Paste is always on; Copy, Edit and Delete stay off until something is selected (the page's own rule)
  window.whLActsHtml = (c) => {
    if(!after() || c.k !== 'sg') return O.whLActsHtml(c);
    return `<button type="button" class="wh-lib" data-wh-la="paste" data-wh-l="sg" title="${escapeHtml(PASTE_TIP)}" aria-label="${escapeHtml(PASTE_TIP)}">${PASTE_SVG}</button>` + O.whLActsHtml(c);
  };
  // a phone: four 44 px icons and "Selected: 0 of 8" don't fit the panel's line, so "Selected:" goes under 600 px ("0 of 8" stays)
  window.whListHtml = (c) => { const h = O.whListHtml(c); return after() && c.k === 'sg' ? h.replace('<span class="wh-ln">Selected: ', '<span class="wh-ln" title="Selected"><span class="wh-lnw">Selected: </span>') : h; };
  // no box: only when the browser refused the clipboard read behind the Paste icon (P.fb), the page's own box comes back as the fallback
  window.whPasteHtml = (n) => {
    if(!after()) return O.whPasteHtml(n);
    const P = whP3(n); if(!P.fb || !P.open){ P.fb = false; return ''; }
    return '<div class="it-whp-bs" role="status">This browser didn’t let the page read the clipboard. Paste the list here, then Read scan.</div>' + O.whPasteHtml(n);
  };
  // an empty system: the list's place is the paste target
  window.whSgListHtml = (n) => {
    if(!after() || whS.sg.sys[n]) return O.whSgListHtml(n);
    return `<div class="wh-lb"><span class="wh-ln">No signatures kept for ${escapeHtml(whName(n))}</span>`
      + `<button type="button" class="wh-lib" data-wh-la="paste" data-wh-l="sg" title="${escapeHtml(PASTE_TIP)}" aria-label="${escapeHtml(PASTE_TIP)}">${PASTE_SVG}</button></div>`
      + `<div class="wh-sgdrop" tabindex="0" data-wh-sgdrop aria-label="${escapeHtml('Signatures of ' + whName(n) + ': press Ctrl+V to paste the Probe Scanner list')}">`
      + '<span><b>Paste the Probe Scanner list</b></span><span>In the game: <b>Ctrl+A</b>, <b>Ctrl+C</b> in the Probe Scanner, then <span class="wh-sgkb"><b>Ctrl+V</b> here.</span><span class="wh-sgph">the paste icon above.</span></span></div>';
  };
  // the result line: the wrong-system warning moves here, after the read (it was shown before Read scan)
  window.whSgResHtml = (n) => {
    const P = whP3(n), r = P.res, h = O.whSgResHtml(n);
    return after() && r && r.away ? `<div class="it-whp-bs" role="status">${escapeHtml(r.away)}</div>` + h : h;
  };
  window.whLAct = (k, a, btn) => {
    if(!after() || a !== 'paste') return O.whLAct(k, a, btn);
    const n = whFocus(); if(n === null) return; const P = whP3(n);
    const fb = () => { P.fb = true; P.open = true; P.res = null; whPnRedraw('[data-wh-ta]'); };
    let pr = null; try{ pr = navigator.clipboard && navigator.clipboard.readText ? navigator.clipboard.readText() : null; }catch(e){ pr = null; }
    if(!pr){ fb(); return; }
    pr.then((t) => { if(!spRead(t, true)) whPnRedraw('[data-wh-la="paste"]'); }, fb);
  };
  // picking rows (the owner, 2026-12-10: "did we add support for shift+click and ctrl+click for selecting ranges and multiples? if not, let's add that
  // as well."), the same rule as 090's access list: a click picks one (a second click on the only one picked lets go); Ctrl+click (Cmd on a Mac)
  // adds or drops one; Shift+click picks the range from the last row clicked, in the list's order as shown (with Ctrl, added to what's picked);
  // a finger's tap and Space or Enter add or drop one, as today. Today's page: Shift+click adds or drops one, like Ctrl.
  const O2 = {whLPick};
  window.whLPick = (ev, r) => {
    if(!after()) return O2.whLPick(ev, r);
    const k = r.dataset.whL, key = r.dataset.whLr, P = whP3(whFocus()), sel = P.sel[k];
    const touch = ev.pointerType === 'touch' || ev.pointerType === 'pen', kb = ev.type === 'keydown';
    const order = [...whS.el.querySelectorAll('#whPnSum [data-wh-lr]')].filter(x => x.dataset.whL === k).map(x => x.dataset.whLr);
    const anc = P.anc && P.anc.k === k && order.includes(P.anc.key) ? P.anc.key : null;
    if(ev.shiftKey && !touch && !kb && anc !== null){
      const a = order.indexOf(anc), b = order.indexOf(key), [lo, hi] = a < b ? [a, b] : [b, a];
      if(!(ev.ctrlKey || ev.metaKey)) sel.clear();
      for(const x of order.slice(lo, hi + 1)) sel.add(x);   // the anchor stays where it was, as in a file list
    } else {
      const add = ev.ctrlKey || ev.metaKey || ev.shiftKey || touch || kb;   // Shift with no anchor yet: adds one, and that row becomes the anchor
      if(add){ if(sel.has(key)) sel.delete(key); else sel.add(key); } else { const only = sel.size === 1 && sel.has(key); sel.clear(); if(!only) sel.add(key); }
      P.anc = {k, key};
    }
    P.edit[k] = null; if(P.ask && P.ask.k === k) P.ask = null;
    whPnRedraw(); whLFocusRow(k, key);
  };
  // Shift+click would also select the page's text between the clicks: a row's mousedown with Shift doesn't start a text selection
  document.addEventListener('mousedown', (ev) => { if(after() && ev.shiftKey && ev.target.closest && ev.target.closest('#whPnSum [data-wh-lr]') && !ev.target.closest('input, select, button, a')) ev.preventDefault(); });
  const EDIT = 'input:not([type="checkbox"]):not([type="radio"]), textarea, select, [contenteditable], [contenteditable] *';
  const shown = () => !!(whS && whS.el && whS.el.offsetParent);
  const region = (t) => t && t.closest ? t.closest('#whPnSum .wh-sec, #whPnSum .wh-cnw') : null;   // the System panel's lists only (088's Saved runs reuses .wh-sec in the Mass panel)
  const kindOf = (t) => { const r = region(t), g = r && r.querySelector('.wh-lt, [data-wh-sgdrop]'); return !g ? null : g.matches('[data-wh-sgdrop], .sg') ? 'sg' : g.classList.contains('cn') ? 'cn' : null; };
  // a paste read into the system in focus; loud: the paste was aimed at Signatures (its section, or the Paste icon), so text that isn't a scan says so
  function spRead(text, loud){
    const n = whFocus(); if(n === null){ whMsg('Pick a system first: a paste goes to the system in focus.'); return true; }
    const S = whS, P = whP3(n), ok = whScanRows(text).rows.length > 0;
    if(!ok && !loud) return false;   // answer 2: elsewhere on the tab, quietly ignored
    const inPanel = S.el.querySelector('#whPnSum').contains(document.activeElement);
    if(S.open !== 'sum') whPnSet('sum', true);
    if(!S.secs.sigs){ S.secs.sigs = true; whSecSave(); }   // answer 6: a folded section opens to show the result
    whScanApply(n, text); P.fb = false;
    if(P.res && P.res.err){ P.res.err = 'Nothing in that looks like the Probe Scanner’s list. In the game: the Probe Scanner, Ctrl+A, Ctrl+C, then Ctrl+V here.'; P.open = false; }
    else if(P.res && S.last !== null && S.last !== n) P.res.away = `Read into ${whName(n)}; you’re in ${whName(S.last)}.`;   // 059 Q2's warning, after the read
    whPnRedraw();
    if(P.lazyAsk) whAskFocus(S.el.querySelector('#whPnSum'));
    else if(inPanel){ const e = S.el.querySelector('#whSec-sigs [data-wh-lr], #whSec-sigs [data-wh-sgdrop], #whSec-sigs [data-wh-la="paste"]'); if(e) e.focus({preventScroll: true}); }
    return true;
  }
  window.spRead = spRead;
  document.addEventListener('paste', (ev) => {
    if(!after() || !shown()) return; const t = ev.target;
    if(t && t.matches && t.matches(EDIT)) return;   // a text field takes its own paste (Share's Import, the edit row, Notes)
    const text = ev.clipboardData ? ev.clipboardData.getData('text/plain') : '';
    const loud = !!(t && t.closest && t.closest('#whPnSum .wh-sec'));
    if(spRead(text, loud)) ev.preventDefault();
  });
  document.addEventListener('keydown', (ev) => {
    if(!after() || !shown() || !(ev.ctrlKey || ev.metaKey) || ev.altKey || ev.shiftKey) return;
    const t = document.activeElement, key = ev.key.toLowerCase();
    if(t && t.matches && t.matches(EDIT)) return;
    if(key === 'a'){ const k = kindOf(t); if(!k || (k === 'sg' && !whS.sg.sys[whFocus()])) return; ev.preventDefault(); whLAll(k, true); return; }   // the select-all box's job
    if(key === 'z' && !ev.repeat){   // answer 5: Undo of the last paste, outside text fields, menus and the Mass and Share panels
      if(t && t.closest && t.closest('.wh-pop, .wh-menu')) return;
      const n = whFocus(); if(n === null || !whP3(n).undo) return;
      ev.preventDefault(); whSgUndo(n); whPnRedraw(); whMsg('Undone: the signatures are back as they were before the last paste.');
    }
  });
  document.addEventListener('copy', (ev) => {
    if(!after() || !shown()) return; const t = ev.target;
    if(t && t.matches && t.matches(EDIT)) return;
    const s = getSelection(); if(s && !s.isCollapsed && String(s).trim()) return;   // text highlighted with the mouse: the browser's own copy
    if(kindOf(t) !== 'sg') return;
    const n = whFocus(), sel = whP3(n).sel.sg, g = whS.sg.sys[n], rows = g ? g.rows.filter(x => sel.has(x.id)) : []; if(!rows.length) return;
    ev.preventDefault();
    ev.clipboardData.setData('text/plain', rows.map(x => [x.id, x.sg || 'Cosmic Signature', x.grp, x.nm, x.pct.toFixed(1) + '%', ''].join('\t')).join('\n'));
    whMsg(`Copied ${rows.length} signature${rows.length === 1 ? '' : 's'} (the game’s own format).`);
  });
  // a click on the empty paste area focuses it, so Ctrl+V lands there
  document.addEventListener('click', (ev) => { const d = after() && ev.target.closest && ev.target.closest('[data-wh-sgdrop]'); if(d) d.focus({preventScroll: true}); });
})();
