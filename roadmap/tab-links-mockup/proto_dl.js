// Mockup bar for delivery 3 (a link per tab + Copy link). "Today" is the page as it is; "After" shows what the plan would do: the address
// bar always shows the link of the tab in front (Group: #corp= / #alliance=, Pilot: #pilot=<id>, every other tab: no link) and each dossier's
// head has a Copy link button before its ⓘ. A prototype only: the build does this with one address writer (tabLinkSet) and a link function
// per dossier, not by wrapping functions and watching the DOM as this file does.
(() => {
  const MK = window.__MK;
  let mode = 'after', front = 'intel', copied = '';
  const base = () => String(location.href).split('#')[0];
  const tabLink = (t) => {
    if(t === 'group' && gd.g) return `#${gd.g.kind === 'alliance' ? 'alliance' : 'corp'}=${gd.g.id}`;
    if(t === 'pilot' && pd.charId) return `#pilot=${pd.charId}`;
    return '';
  };
  const RS = history.replaceState.bind(history);
  const write = (h) => { try{ RS(null, '', h || location.pathname + location.search); }catch(e){ } bar(); };
  history.replaceState = function(){ const r = RS(...arguments); if(mode === 'after') setTimeout(sync, 0); else bar(); return r; };
  function sync(){ if(mode !== 'after') return; const h = tabLink(front); if((location.hash || '') !== h) write(h); else bar(); }
  const sw0 = switchTab;
  switchTab = function(t){ sw0(t); front = t; sync(); bar(); };
  const pr0 = pdRender;
  pdRender = function(){ const r = pr0.apply(this, arguments); sync(); heads(); return r; };
  // the Copy link button, before the ⓘ in each dossier head (the build draws it in the head's own HTML)
  function heads(){
    document.body.classList.toggle('mk-after', mode === 'after');
    for(const [card, t] of [['groupDossier', 'group'], ['pilotDossier', 'pilot']]){
      const h = document.querySelector(`#${card} .pd-head`); if(!h) continue;
      let b = h.querySelector('[data-mk-link]');
      if(mode !== 'after'){ if(b) b.remove(); continue; }
      if(b || !tabLink(t)) continue;
      h.querySelector('details.info-pop').insertAdjacentHTML('beforebegin', `<button type="button" data-mk-link="${t}" title="Copy a link to this dossier">Copy link</button>`);
    }
  }
  // the plan's one CSS line: a head's buttons are 44 px tall on a phone (Copy link, and Read older, which is 36 px today)
  document.head.insertAdjacentHTML('beforeend', '<style id="mkCss">@media (max-width: 900px){ body.mk-after .pd-head > button{min-height:44px;} }</style>');
  new MutationObserver(heads).observe(document.body, {childList: true, subtree: true});
  document.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-mk-link]'); if(!b) return;
    const link = base() + tabLink(b.dataset.mkLink);
    try{ await navigator.clipboard.writeText(link); b.textContent = 'Copied!'; }catch(err){ b.textContent = 'Copied!'; }   // a preview may refuse the clipboard: the bar shows the link
    copied = link; bar();
    setTimeout(() => { b.textContent = 'Copy link'; }, 1100);
  });
  function bar(){
    let b = document.getElementById('mkBar');
    if(!b){ document.body.insertAdjacentHTML('beforeend', '<div id="mkBar" style="position:fixed;left:8px;bottom:8px;z-index:9999;max-width:calc(100vw - 16px);display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:6px 8px;background:var(--panel-2);border:1px dashed var(--amber);border-radius:6px;font-size:12px"></div>'); b = document.getElementById('mkBar'); }
    const on = (m) => mode === m ? ' aria-pressed="true" style="background:var(--tag-on)"' : ' aria-pressed="false"';
    b.innerHTML = `<b>Mockup · delivery 3</b><button type="button" data-mk="today"${on('today')}>Today</button><button type="button" data-mk="after"${on('after')}>After</button>`
      + `<button type="button" data-mk="group">Open a group</button><button type="button" data-mk="pilot">Analyze a pilot</button>`
      + `<span>Address: <code data-mk-addr>${escapeHtml(location.hash || '(no link)')}</code></span>`
      + (copied ? `<span>Copied: <code data-mk-copied>${escapeHtml(copied.replace(base(), '…'))}</code></span>` : '');
  }
  document.addEventListener('click', async (e) => {
    const k = e.target.closest('#mkBar [data-mk]'); if(!k) return;
    const w = k.dataset.mk;
    if(w === 'today' || w === 'after'){ mode = w; copied = ''; heads(); if(mode === 'after') sync(); bar(); return; }
    if(w === 'group'){ gdOpen({kind: 'alliance', id: MK.ally, name: MK.orgs[MK.ally][1]}, null); return; }
    if(w === 'pilot'){ switchTab('pilot'); document.getElementById('pilotName').value = MK.pilots[MK.pilot][0]; await runFitCheck(); }
  });
  window.__mkDl = {mode: () => mode, use: (m) => { mode = m; copied = ''; heads(); sync(); bar(); }, tabLink};
  bar();
})();
