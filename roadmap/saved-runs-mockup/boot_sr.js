// Saved runs redesign mockup (adapted from the Mass Done mockup boot_md.js): seeds a made-up chain (CCP's own wormhole systems picked by class), made-up saved fits and hull masses,
// a few made-up saved runs played on that chain by the page's own planner, opens the Wormholes tab and the Mass panel, and shows the MOCKUP
// bar (Layout After | Today x scenes). Home is a C2 (B274 to Rens), a K162 from a C3 whose far side is a D382, a K162 from a C5 whose far side
// is an H296. Fit names, masses and run times are invented. Adapted from roadmap/mass-redesign-mockup/boot_mr.js.
(() => {
  const wait = (f, ms = 30000) => new Promise((res, rej) => { const t0 = Date.now(); const k = () => { let v; try{ v = f(); }catch(e){ v = null; } if(v) res(v); else if(Date.now() - t0 > ms) rej(new Error('timeout')); else setTimeout(k, 100); }; k(); });
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const RENS = 30002510;
  const FITS = {mf1: ['Megathron', 'Higgs roller', 296800, 196800], mf3: ['Thorax', 'Finisher', 16300, 11300]};
  function stubs(){
    const _sn = itSysName; window.itSysName = (id) => id === RENS ? 'Rens' : _sn(id);
    for(const [id, f] of Object.entries(FITS)) if(!myShip.list.some(r => r.id === id)) myShip.list.push({id, shipName: f[0], fitName: f[1], eft: 'mock-' + id, savedAt: '2026-11-24T00:00:00Z'});
    window.hmFitModes = async (rec) => { const f = FITS[rec.id]; return {name: f[0], label: `${f[0]} — ${f[1]}`, est: false, modes: [{k: 'hot', lab: 'MWD on', m: f[2]}, {k: 'cold', lab: 'prop off', m: f[3]}]}; };
    window.hmHullModes = async () => ({bad: true});
  }
  const pick = (cls, skip = 0) => { const T = whTable(); let n = 0; for(let i = 0; i < T.ids.length; i++) if(T.cls[i] === cls && /^J\d{6}$/.test(T.names[i]) && n++ === skip) return T.ids[i]; return null; };
  function seed(){
    const A = pick('2', 3), C = pick('3', 5), E = pick('5', 2); window.MDJ = {A, C, E, RENS};
    const t0 = Date.now() - 50 * 60e3; [RENS, A, C, A, E, A].forEach((id, i) => whSeen(id, t0 + i * 4 * 60e3, false));
    const L = (a, b) => whLinkOf(a, b);
    whEndSet(L(A, RENS), A, 'RZL-429', 'B274'); whEndSet(L(A, RENS), RENS, 'TUV-907', 'K162');
    whEndSet(L(A, C), A, 'ABC-123', 'K162'); whEndSet(L(A, C), C, 'QRS-210', 'D382');
    whEndSet(L(A, E), A, 'MNO-118', 'K162'); whEndSet(L(A, E), E, 'XYZ-311', 'H296');
    const S = whState(); S.mk[A] = {st: 'home', tag: 'HOME', lock: true};
    whSave(); whMkSave(); whEndSave(); S.drawKey = '';
  }
  const H = () => hmState();
  const linkOf = (b) => whLinkOf(MDJ.A, b);
  function clean(){ const h = H(); Object.assign(h, {run: null, pl: null, prev: null, ask: null, rs: false, fast: false, addF: null, lostF: null, delAsk: null, runsOpen: undefined, saveErr: false, rx: null}); }
  function setup(o = {}){
    const h = H(); linkOf(RENS).mass = ''; linkOf(MDJ.C).mass = ''; linkOf(MDJ.E).mass = ''; whSave();
    whSelect(MDJ.A); whPopClose(); whPop('mass'); clean();
    h.ships = (o.ships || [{fit: 'mf1'}, {fit: 'mf1'}, {fit: 'mf3', fin: true}]).map(x => ({...x})); h.goal = o.goal || 'roll'; h.fin = 'this';
    h.link = o.link === null ? null : linkOf(o.link || RENS); hmFromLink(MDJ.A); h.st = o.st || 'fresh'; hmPaint();
  }
  const ready = () => wait(() => H().ships.every(r => { const s = hmShipOf(r); return s && !s.bad; }));
  async function play(M, n = 40){   // answers a real hole of total M would give, until it's done or n steps
    let R = M * ({fresh: 1, stable: 0.8, reduced: 0.45, critical: 0.08}[H().pl.obs] || 1);
    for(let k = 0; k < n; k++){ hmPaint(); const st = H().step; if(!st || st.none || H().pl.done) break; R -= st.m; hmSay(hmSt(M, R)); }
    hmPaint();
  }
  // the made-up saved runs: [link, goal, ships, hole total, answers (null: to the end), days ago, pinned]
  const RUNS = [
    [() => RENS, 'roll', null, 2050000, null, 6, true],
    [() => MDJ.C, 'crit', null, 2000000, null, 5, true],
    [() => RENS, 'roll', [{fit: 'mf1'}, {fit: 'mf3', fin: true}], 1990000, null, 3, true],
    [() => MDJ.E, 'roll', null, 3300000, null, 2, false],
    [() => MDJ.C, 'crit', [{fit: 'mf1'}, {fit: 'mf3', fin: true}], 2000000, 3, 1, false],
  ];
  async function seedRuns(){
    try{ localStorage.removeItem('tvWhMassRuns'); }catch(e){}
    const made = [];
    for(const [lk, goal, ships, M, n, days, pin] of RUNS){
      setup({link: lk(), goal, ships}); await ready(); hmGo(); await play(M, n === null ? 40 : n);
      made.push([H().run.id, days, pin]); clean();
    }
    const runs = hmRunsRead(), now = Date.now();
    for(const [id, days, pin] of made){ const r = runs.find(x => x.id === id); if(!r) continue; r.made = now - days * 864e5 - 40 * 60e3; r.upd = now - days * 864e5; if(pin) r.pin = true; }
    hmRunsWrite(runs);
  }
  window.MD = {H, setup, ready, play, wait, sleep, linkOf, seedRuns};
  const first = () => hmRunsRead().filter(r => r.pin).sort((a, b) => a.code.localeCompare(b.code))[0];
  const scenes = {
    async fold(){ await seedRuns(); setup({link: null}); H().srSel = new Set(); H().runsOpen = false; H().rvTab = 'run'; hmPaint(); },
    async end(){ await seedRuns(); setup({link: MDJ.C, goal: 'crit'}); await ready(); hmGo(); await play(2000000); H().rvTab = 'run'; hmPaint(); },
    async during(){ await seedRuns(); setup({link: RENS, goal: 'roll'}); await ready(); hmGo(); await play(2020000, 3); H().rvTab = 'run'; hmPaint(); },
    async runs(){ await seedRuns(); setup({link: null}); H().srSel = new Set(); H().srAsk = false; H().rvTab = 'saved'; hmPaint(); },
    async unfold(){ await scenes.runs(); const r = first(); if(r){ H().rx = new Set([r.id]); H().srSel = new Set([r.id]); } hmPaint(); },
    async del(){ await scenes.runs(); const rs = hmRunsRead().filter(r => !r.pin); H().srSel = new Set(rs.map(r => r.id)); H().srAsk = true; hmPaint(); },
  };
  window.MDscenes = scenes;
  window.MDscene = async (k) => { switchTab('wh'); await scenes[k](); window.__MDSCENE = k; };
  window.MD_LAYOUTS = [['tabs', 'Tabs'], ['after', 'Heading'], ['today', 'Today']];
  function bar(){
    const b = document.createElement('div'); b.id = 'mrBar';
    const S = [['fold', 'New run / Folded'], ['during', 'A run under way'], ['end', 'A finished run'], ['runs', 'Saved runs'], ['unfold', 'One selected, unfolded'], ['del', 'Two selected, Delete asked']];
    const L = window.MD_LAYOUTS;
    b.innerHTML = '<b>MOCKUP</b>' + `<label>Layout <select data-l>${L.map(([k, t]) => `<option value="${k}">${t}</option>`).join('')}</select></label>`
      + S.map(([k, t]) => `<button type="button" data-s="${k}">${t}</button>`).join('') + '<button type="button" class="mr-fold" data-s="fold" aria-label="Fold the bar">⇕</button>';
    b.addEventListener('click', (e) => { const x = e.target.closest('button'); const s = x && x.dataset.s; if(!s) return; if(s === 'fold'){ b.classList.toggle('fold'); return; } MDscene(s); });
    b.addEventListener('change', (e) => { if(e.target.matches('[data-l]')){ window.MD_LAYOUT = e.target.value; MDscene(window.__MDSCENE || 'runs'); } });
    const css = document.createElement('style');
    css.textContent = '#mrBar{position:fixed; left:8px; bottom:8px; z-index:99; display:flex; flex-wrap:wrap; gap:6px; align-items:center; max-width:min(860px, calc(100% - 16px)); padding:6px 8px; background:#2a1e05; border:1px solid var(--amber); border-radius:6px; font:12px var(--sans); color:var(--amber);} #mrBar button{min-height:28px; padding:2px 8px;} #mrBar.fold > :not(.mr-fold):not(b){display:none;} @media (max-width:700px){#mrBar{top:8px; bottom:auto;}}';
    document.head.appendChild(css); document.body.appendChild(b);
    if(innerWidth < 600) b.classList.add('fold');
  }
  (async () => { try{
    window.MD_LAYOUT = window.MD_LAYOUT || 'tabs';
    await wait(() => typeof whTable === 'function' && typeof hmState === 'function' && document.readyState !== 'loading');
    stubs(); try{ localStorage.removeItem('tvWhMass'); localStorage.removeItem('tvWhMassRuns'); }catch(e){}
    switchTab('wh'); whMake(); await wait(() => whS && whS.el);
    seed(); bar(); await MDscene('runs'); await sleep(300); window.__MKREADY = true;
  }catch(e){ window.__MKERR = String(e && e.stack || e); } })();
})();
