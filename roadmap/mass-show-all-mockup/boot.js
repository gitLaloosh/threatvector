// Show all mockup (adapted from roadmap/mass-cheat-sheet-mockup/boot.js): seeds a made-up chain (CCP's own wormhole systems picked by class) and made-up saved fits, opens the Wormholes tab and the
// Mass panel, and shows the MOCKUP bar (Layout After | Today x scenes). Home is a C2 (B274 to Rens), a K162 from a C3, a K162 from a C5. Fit names and
// masses are invented. Adapted from roadmap/mass-done-mockup/boot_md.js.
(() => {
  const wait = (f, ms = 30000) => new Promise((res, rej) => { const t0 = Date.now(); const k = () => { let v; try{ v = f(); }catch(e){ v = null; } if(v) res(v); else if(Date.now() - t0 > ms) rej(new Error('timeout')); else setTimeout(k, 100); }; k(); });
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const RENS = 30002510;
  const FITS = {mf1: ['Megathron', 'Higgs roller', 296800, 196800], mf3: ['Onyx', 'Finisher', 130800, 30800, 50]};
  function stubs(){
    const _sn = itSysName; window.itSysName = (id) => id === RENS ? 'Rens' : _sn(id);
    for(const [id, f] of Object.entries(FITS)) if(!myShip.list.some(r => r.id === id)) myShip.list.push({id, shipName: f[0], fitName: f[1], eft: 'mock-' + id, savedAt: '2026-11-24T00:00:00Z'});
    window.hmFitModes = async (rec) => { const f = FITS[rec.id]; return {name: f[0], label: `${f[0]} — ${f[1]}`, est: false, modes: [{k: 'hot', lab: 'MWD on', m: f[2]}, {k: 'cold', lab: 'prop off', m: f[3]}].concat(f[4] ? [{k: 'zpme', lab: 'ZPME on', m: f[4]}] : [])}; };
    window.hmHullModes = async () => ({bad: true});
  }
  const pick = (cls, skip = 0) => { const T = whTable(); let n = 0; for(let i = 0; i < T.ids.length; i++) if(T.cls[i] === cls && /^J\d{6}$/.test(T.names[i]) && n++ === skip) return T.ids[i]; return null; };
  function seed(){   // J100956 (C4: C2 and C5 statics), a hole to a C2 and one to a C5, neither with a type yet
    const T = whTable(), id = (n) => T.ids[T.names.indexOf(n)], A = id('J100956'), C = id('J154735'), E = id('J124046'); window.MDJ = {A, C, E};
    whSeen(A, Date.now() - 3600e3, false); whAddSys(C); whAddSys(E); whAddLink(A, C); whAddLink(A, E);
    const S = whState(); S.mk[A] = {st: 'home', tag: '', lock: true}; whSave(); whMkSave(); whEndSave(); S.drawKey = '';
  }
  const H = () => hmState(), linkOf = (b) => whLinkOf(MDJ.A, b);
  function clean(){ const h = H(); Object.assign(h, {run: null, pl: null, prev: null, ask: null, rs: false, fast: false, addF: null, lostF: null, delAsk: null, runsOpen: undefined, saveErr: false, rx: null}); }
  function setup(link){ whSelect(MDJ.A); whPopClose(); whPop('mass'); clean(); const h = H(); h.tab = 'run'; h.ships = one.map(x => ({...x})); h.goal = 'roll'; h.fin = 'this'; h.link = link ? linkOf(link) : null; h.ty = ''; hmFromLink(MDJ.A); if(!link) h.ty = ''; h.st = 'fresh'; h.tpOpen = undefined; h.tpAll = undefined; hmPaint(); }
  const ready = () => wait(() => H().ships.every(r => { const s = hmShipOf(r); return s && !s.bad; }));
  const one = [{fit: 'mf1'}, {fit: 'mf3', fin: true}], go = (link, tab, all, qt) => async () => { setup(link && MDJ[link]); await ready(); const h = H(); if(tab === 'sheet'){ h.tab = tab; h.qf = h.ty || ''; h.qt = qt || ''; } h.tpAll = all; hmPaint(); };
  const scenes = {sheet: go('', 'sheet'), sheetAll: go('', 'sheet', true), run0: go('', 'run'), run2: go('C', 'run'), run2All: go('C', 'run', true), run5: go('E', 'run'), picked: go('', 'sheet', undefined, 'H900')};
  window.MDscene = async (k) => { switchTab('wh'); await scenes[k](); window.__MDSCENE = k; };
  function bar(){
    const b = document.createElement('div'); b.id = 'mrBar';
    const S = [['sheet', 'Cheat Sheet: off'], ['sheetAll', 'Cheat Sheet: on'], ['run0', 'New Run, no hole: off'], ['run2', 'New Run, to the C2: off'], ['run2All', 'New Run, to the C2: on'], ['run5', 'New Run, to the C5: off'], ['picked', 'A type picked (list folded)']];
    b.innerHTML = '<b>MOCKUP</b><label>Layout <select data-l><option value="after">After</option><option value="today">Today</option></select></label>'
      + S.map(([k, t]) => `<button type="button" data-s="${k}">${t}</button>`).join('') + '<button type="button" class="mr-fold" data-s="fold" aria-label="Fold the bar">⇕</button>';
    b.addEventListener('click', (e) => { const x = e.target.closest('button'); const s = x && x.dataset.s; if(!s) return; if(s === 'fold'){ b.classList.toggle('fold'); return; } MDscene(s); });
    b.addEventListener('change', (e) => { if(e.target.matches('[data-l]')){ window.MD_LAYOUT = e.target.value; MDscene(window.__MDSCENE || 'sheet'); } });
    const css = document.createElement('style');
    css.textContent = '#mrBar{position:fixed; left:8px; bottom:8px; z-index:99; display:flex; flex-wrap:wrap; gap:6px; align-items:center; max-width:min(860px, calc(100% - 16px)); padding:6px 8px; background:#2a1e05; border:1px solid var(--amber); border-radius:6px; font:12px var(--sans); color:var(--amber);} #mrBar button{min-height:28px; padding:2px 8px;} #mrBar.fold > :not(.mr-fold):not(b){display:none;} @media (max-width:700px){#mrBar{top:8px; bottom:auto;}}';
    document.head.appendChild(css); document.body.appendChild(b);
    if(innerWidth < 600) b.classList.add('fold');
  }
  (async () => { try{
    window.MD_LAYOUT = window.MD_LAYOUT || 'after';
    await wait(() => typeof whTable === 'function' && typeof hmState === 'function' && document.readyState !== 'loading');
    stubs(); try{ localStorage.removeItem('tvWhMass'); localStorage.removeItem('tvWhMassRuns'); }catch(e){}
    switchTab('wh'); whMake(); await wait(() => whS && whS.el);
    seed(); bar(); await MDscene('sheet'); await sleep(300); window.__MKREADY = true;
  }catch(e){ window.__MKERR = String(e && e.stack || e); } })();
})();
