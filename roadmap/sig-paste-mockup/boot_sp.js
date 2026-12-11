// Signatures without the paste box: mockup boot. Seeds a made-up chain on CCP's own wormhole systems (picked by class, as the Saved runs mockup),
// made-up signature IDs, opens the Wormholes tab with the System panel, and shows the MOCKUP bar (Layout After | Today, scenes, and buttons that
// put a made-up Probe Scanner list on the clipboard so Ctrl+V can be tried). Every ID and signal below is invented.
(() => {
  const wait = (f, ms = 30000) => new Promise((res, rej) => { const t0 = Date.now(); const k = () => { let v; try{ v = f(); }catch(e){ v = null; } if(v) res(v); else if(Date.now() - t0 > ms) rej(new Error('timeout')); else setTimeout(k, 100); }; k(); });
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const RENS = 30002510;
  const L = (id, grp, nm, pct, sg) => [id, sg || 'Cosmic Signature', grp, nm, pct.toFixed(1) + '%', (1 + (id.charCodeAt(0) % 9) * 1.7).toFixed(2) + ' AU'].join('\t');
  const BASE = [L('RZL-429', 'Wormhole', 'Unstable Wormhole', 100), L('ABC-123', 'Wormhole', 'Unstable Wormhole', 100), L('MNO-118', 'Wormhole', 'Unstable Wormhole', 100),
    L('PJD-659', 'Data Site', 'Unsecured Frontier Database', 100), L('TIH-343', 'Relic Site', 'Forgotten Perimeter Habitation Coils', 100),
    L('FZW-512', 'Gas Site', 'Barren Perimeter Reservoir', 100), L('KLM-552', '', '', 12.4), L('DSL-130', '', '', 0)];
  const NEW2 = [L('QWE-771', 'Wormhole', 'Unstable Wormhole', 100), L('VBN-208', '', '', 31.5)];
  const SAMPLES = {
    more: [...BASE.slice(0, 6), L('KLM-552', 'Combat Site', 'Sansha Forsaken Hub', 100), BASE[7], ...NEW2].join('\n'),   // everything, 2 new, 1 now scanned
    fewer: [BASE[0], BASE[1], BASE[3], BASE[4], BASE[5], BASE[6]].join('\n'),   // 2 gone (with Lazy update on, it asks)
    junk: 'Fleet up in 5, bring cap boosters'};
  window.SP_SAMPLES = SAMPLES;
  const pick = (cls, skip = 0) => { const T = whTable(); let n = 0; for(let i = 0; i < T.ids.length; i++) if(T.cls[i] === cls && /^J\d{6}$/.test(T.names[i]) && n++ === skip) return T.ids[i]; return null; };
  function seed(){
    const A = pick('2', 3), C = pick('3', 5), E = pick('5', 2); window.SPJ = {A, C, E, RENS};
    const t0 = Date.now() - 9 * 864e5; [RENS, A, C, A, E, A].forEach((id, i) => whSeen(id, t0 + i * 4 * 60e3, false));
    const lk = (a, b) => whLinkOf(a, b);
    whEndSet(lk(A, RENS), A, 'RZL-429', 'B274'); whEndSet(lk(A, C), A, 'ABC-123', 'K162'); whEndSet(lk(A, E), A, 'MNO-118', 'K162');
    const S = whState(); S.mk[A] = {st: 'home', tag: 'HOME', lock: true};
    whSave(); whMkSave(); whEndSave(); S.drawKey = '';
  }
  function base(lazy = true){   // A with its 8 signatures, the System panel open on A, Signatures open, you in A
    const S = whS; S.sg.sys = {}; S.sg.lazy = lazy; S.secs.sigs = true; whSecSave();
    S.p3 = whP3Blank(-1); whScanApply(SPJ.A, BASE.join('\n')); const g = S.sg.sys[SPJ.A];
    g.rows.forEach((x, i) => { x.f = Date.now() - (9 + (i % 3) * 3) * 864e5; x.t = Date.now() - 9 * 864e5; }); g.t = Date.now() - 9 * 864e5;
    whSgSave(); S.p3 = whP3Blank(-1); S.last = SPJ.A; whSelect(SPJ.A); whPnSet('sum', true); whPnRedraw();
  }
  const P = () => whP3(whFocus());
  const scenes = {
    list(){ base(); },
    empty(){ base(); whSelect(SPJ.C); whPnRedraw(); },
    pasted(){ base(); spRead(SAMPLES.more, true); },
    lazy(){ base(); spRead(SAMPLES.fewer, true); },
    away(){ base(); whS.last = SPJ.C; whSelect(SPJ.A); spRead(SAMPLES.more, true); },
    all(){ base(); whLAll('sg', true); },
    junk(){ base(); const e = whS.el.querySelector('#whSec-sigs [data-wh-lr]'); if(e) e.focus(); spRead(SAMPLES.junk, true); },
    fb(){ base(); const p = P(); p.fb = true; p.open = true; whPnRedraw(); },
    folded(){ base(); whS.secs.sigs = false; whSecSave(); whPnRedraw(); },
  };
  // "Today" uses the page's own code for the same states (the paste goes through its box and Read scan)
  const today = {
    pasted(){ base(); whScanApply(SPJ.A, SAMPLES.more); whPnRedraw(); },
    lazy(){ base(); whScanApply(SPJ.A, SAMPLES.fewer); whPnRedraw(); },
    away(){ base(); whS.last = SPJ.C; whSelect(SPJ.A); const p = P(); p.open = true; p.text = SAMPLES.more; whPnRedraw(); },
    junk(){ base(); whScanApply(SPJ.A, SAMPLES.junk); whPnRedraw(); },
    fb(){ base(); const p = P(); p.open = true; whPnRedraw(); },
  };
  window.SPscene = async (k) => {
    switchTab('wh'); await sleep(50);
    if((window.SP_LAYOUT || 'after') === 'today' && today[k]) today[k](); else scenes[k]();
    window.__SPSCENE = k; await sleep(50);
  };
  async function copySample(k){
    const t = SAMPLES[k]; let ok = false;
    try{ await navigator.clipboard.writeText(t); ok = true; }catch(e){
      const ta = document.createElement('textarea'); ta.value = t; ta.style.cssText = 'position:fixed;left:-9999px'; document.body.appendChild(ta); ta.select();
      try{ ok = document.execCommand('copy'); }catch(e2){ ok = false; } ta.remove(); }
    whMsg(ok ? 'Mockup: a made-up scan is on the clipboard. Press Ctrl+V on the Wormholes tab.' : 'Mockup: this browser wouldn’t let the page copy.');
  }
  function bar(){
    const b = document.createElement('div'); b.id = 'spBar';
    const S = [['list', 'Signatures'], ['empty', 'Empty system'], ['pasted', 'After a paste'], ['lazy', 'Lazy update asks'], ['away', 'Another system'], ['all', 'Ctrl+A'], ['junk', 'Not a scan'], ['fb', 'Phone fallback'], ['folded', 'Folded']];
    b.innerHTML = '<b>MOCKUP</b><label>Layout <select data-l><option value="after">After</option><option value="today">Today</option></select></label>'
      + S.map(([k, t]) => `<button type="button" data-s="${k}">${t}</button>`).join('')
      + '<span>Clipboard:</span><button type="button" data-c="more">Scan, 2 new</button><button type="button" data-c="fewer">Scan, 2 missing</button><button type="button" data-c="junk">Not a scan</button>'
      + '<button type="button" class="sp-fold" data-s="fold" aria-label="Fold the bar">⇕</button>';
    b.addEventListener('click', (e) => { const x = e.target.closest('button'); if(!x) return; if(x.dataset.c){ copySample(x.dataset.c); return; } const s = x.dataset.s; if(!s) return; if(s === 'fold'){ b.classList.toggle('fold'); return; } SPscene(s); });
    b.addEventListener('change', (e) => { if(e.target.matches('[data-l]')){ window.SP_LAYOUT = e.target.value; SPscene(window.__SPSCENE || 'list'); } });
    const css = document.createElement('style');
    css.textContent = '#spBar{position:fixed; left:8px; bottom:8px; z-index:99; display:flex; flex-wrap:wrap; gap:6px; align-items:center; max-width:min(900px, calc(100% - 16px)); padding:6px 8px; background:#2a1e05; border:1px solid var(--amber); border-radius:6px; font:12px var(--sans); color:var(--amber);} #spBar button{min-height:28px; padding:2px 8px;} #spBar.fold > :not(.sp-fold):not(b){display:none;} @media (max-width:700px){#spBar{top:8px; bottom:auto;}}';
    document.head.appendChild(css); document.body.appendChild(b);
    if(innerWidth < 600) b.classList.add('fold');
  }
  function stubs(){ const _sn = itSysName; window.itSysName = (id) => id === RENS ? 'Rens' : _sn(id); }
  (async () => { try{
    window.SP_LAYOUT = window.SP_LAYOUT || 'after';
    await wait(() => typeof whTable === 'function' && typeof whScanApply === 'function' && document.readyState !== 'loading');
    try{ for(const k of Object.keys(localStorage)) if(/^tvWh/.test(k)) localStorage.removeItem(k); }catch(e){}
    switchTab('wh'); whMake(); await wait(() => whS && whS.el);
    stubs(); seed(); bar(); await SPscene('list'); await sleep(300); window.__MKREADY = true;
  }catch(e){ window.__MKERR = String(e && e.stack || e); } })();
})();
