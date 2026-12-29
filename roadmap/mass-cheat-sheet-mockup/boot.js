// Mass cheat sheet mockup: seeds a made-up chain (CCP's own wormhole systems picked by class) and made-up saved fits, opens the Wormholes tab and the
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
  function seed(){
    const A = pick('2', 3), C = pick('3', 5), E = pick('5', 2); window.MDJ = {A, C, E, RENS};
    const t0 = Date.now() - 50 * 60e3; [RENS, A, C, A, E, A].forEach((id, i) => whSeen(id, t0 + i * 4 * 60e3, false));
    const L = (a, b) => whLinkOf(a, b);
    whEndSet(L(A, RENS), A, 'RZL-429', 'B274'); whEndSet(L(A, RENS), RENS, 'TUV-907', 'K162');
    whEndSet(L(A, C), A, 'ABC-123', 'K162'); whEndSet(L(A, C), C, 'QRS-210', '');
    whEndSet(L(A, E), A, 'MNO-118', 'K162'); whEndSet(L(A, E), E, 'XYZ-311', 'D364');
    const S = whState(); S.mk[A] = {st: 'home', tag: 'HOME', lock: true};
    whSave(); whMkSave(); whEndSave(); S.drawKey = '';
  }
  const H = () => hmState(), linkOf = (b) => whLinkOf(MDJ.A, b);
  function clean(){ const h = H(); Object.assign(h, {run: null, pl: null, prev: null, ask: null, rs: false, fast: false, addF: null, lostF: null, delAsk: null, runsOpen: undefined, saveErr: false, rx: null}); }
  function setup(o = {}){ hmState().tab = 'run';
    const h = H(); linkOf(RENS).mass = ''; linkOf(MDJ.C).mass = ''; linkOf(MDJ.E).mass = ''; whSave();
    whSelect(MDJ.A); whPopClose(); whPop('mass'); clean();
    h.ships = (o.ships || [{fit: 'mf1'}, {fit: 'mf1'}, {fit: 'mf3', fin: true}]).map(x => ({...x})); h.goal = o.goal || 'roll'; h.fin = 'this';
    h.link = o.link === null ? null : linkOf(o.link || RENS); hmFromLink(MDJ.A); h.st = o.st || 'fresh'; hmPaint();
  }
  const ready = () => wait(() => H().ships.every(r => { const s = hmShipOf(r); return s && !s.bad; }));
  const one = [{fit: 'mf1'}, {fit: 'mf3', fin: true}], on = (t, op, n) => async () => { await scenes.sheet0(); Object.assign(H(), {qt: t, qo: !!op}, n ? {qn: n} : {}); hmPaint(); };
  const scenes = {
    async types(){ setup({ships: one}); H().link = null; H().ty = ''; H().tpOpen = undefined; H().tpAll = undefined; await ready(); hmPaint(); },
    async k162(){ setup({ships: one, link: MDJ.C}); H().tpOpen = undefined; H().tpAll = undefined; await ready(); hmPaint(); },
    async sheet0(){ setup({ships: one}); H().link = null; H().ty = ''; await ready(); H().tab = 'sheet'; H().qt = ''; H().qo = false; H().tpOpen = undefined; H().tpAll = undefined; hmPaint(); },
    sheet: on('B274'), sheet33: on('H296'), sheet1: on('D364'), sheet5: on('D845'), sheet3: on('N062'), pass5: on('H900', 1, '5'), pass4: on('B274', 1),
  };
  window.MDscene = async (k) => { switchTab('wh'); await scenes[k](); window.__MDSCENE = k; };
  function bar(){
    const b = document.createElement('div'); b.id = 'mrBar';
    const S = [['sheet0', 'Cheat Sheet: pick a type'], ['sheet1', '1,000,000 t'], ['sheet', '2,000,000 t'], ['sheet3', '3,000,000 t'], ['sheet33', '3,300,000 t'], ['sheet5', '5,000,000 t'], ['pass5', 'One pass: H900'], ['pass4', 'One pass: B274'], ['types', 'New Run: types here'], ['k162', 'New Run: a K162']];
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
