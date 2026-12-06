// Mockup bar for delivery 1: "Today" runs the page's own System Analyzer code; "After" swaps in the planned functions (after_j1.js, made
// from the page's source by the plan's replacements). You: Intel on with a made-up character, in the made-up C3 (the Wormholes map
// holds Hek → home C5 → the C3), so Intel's rule says your system is Hek, the planned Systems rule says the C3.
(() => {
  const MK = window.__MK;
  const TODAY = {saActSystem, saSetHtml, saSetRender, saSetChange};
  const AFTER = {saActSystem: saActSystem_after, saSetHtml: saSetHtml_after, saSetRender: saSetRender_after, saSetChange: saSetChange_after};
  let mode = 'after';
  function use(m){
    mode = m; const F = m === 'after' ? AFTER : TODAY;
    saActSystem = F.saActSystem; saSetHtml = F.saSetHtml; saSetRender = F.saSetRender; saSetChange = F.saSetChange;
    bar();
  }
  function here(){ it.on = true; it.me = {sys: MK.ename}; const S = whState(); S.last = MK.target; S.lastT = Date.now(); }
  async function analyze(){
    here(); switchTab('dscan');
    try{ await itLoadNames(); }catch(e){ }   // a real session with Intel on has the names loaded
    saSet.win = 72;   // the made-up kills are 1-3 days old
    const L = document.getElementById('localInput'); if(L) L.value = 'Mk Ash Deep\nMk Bex Deep\nMk Cole Deep\nMk Ash Night';
    if(typeof runSystemAnalyzer === 'function') await runSystemAnalyzer(false);
  }
  window.__mkJ1 = {
    use, analyze,
    gear: () => { saSetToggle(true); },
    typed: async (text) => {
      saSetToggle(true); const inp = document.querySelector('#saPop input[data-sa-set="typed"]'); if(!inp) return;
      inp.focus(); inp.value = text; inp.dispatchEvent(new Event('input', {bubbles: true}));
    },
    commit: async (text) => { saSetToggle(true); const inp = document.querySelector('#saPop input[data-sa-set="typed"]'); inp.value = text; await saSetChange(inp); }
  };
  function bar(){
    let b = document.getElementById('mkBar');
    if(!b){ document.body.insertAdjacentHTML('beforeend', '<div id="mkBar" style="position:fixed;left:8px;bottom:8px;z-index:9999;max-width:calc(100vw - 16px);display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:6px 8px;background:var(--panel-2);border:1px dashed var(--amber);border-radius:6px;font-size:12px"></div>'); b = document.getElementById('mkBar'); }
    const on = (v) => mode === v ? ' style="border-color:var(--amber);color:var(--amber)"' : '';
    b.innerHTML = `<b style="color:var(--amber)">MOCKUP</b> You're in ${escapeHtml(MK.tname)} (came in through ${escapeHtml(MK.ename)}). Code: <button type="button" data-mk-m="today"${on('today')}>Today</button><button type="button" data-mk-m="after"${on('after')}>After</button> · <button type="button" data-mk-a="analyze">Analyze</button><button type="button" data-mk-a="gear">⚙</button>`;
  }
  document.addEventListener('click', async (ev) => {
    const m = ev.target.closest && ev.target.closest('[data-mk-m]'); if(m){ use(m.dataset.mkM); saSetToggle(false); await analyze(); return; }
    const a = ev.target.closest && ev.target.closest('[data-mk-a]'); if(!a) return;
    if(a.dataset.mkA === 'analyze') await analyze(); else saSetToggle(true);
  });
  const boot = () => { here(); use('after'); analyze(); };
  if(document.readyState === 'complete') setTimeout(boot, 300); else addEventListener('load', () => setTimeout(boot, 300));
})();
