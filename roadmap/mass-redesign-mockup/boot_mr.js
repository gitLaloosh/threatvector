// Mass panel redesign mockup: seeds a made-up chain (CCP's own wormhole systems picked by class), made-up saved fits and hull masses, opens
// the Wormholes tab and the Mass panel, and shows the MOCKUP bar (scenes x layouts). Home is a C2 (B274 to Rens), a K162 from a C3 whose far
// side is a D382, a K162 from a C5 whose far side is an H296. Fit names and masses are invented.
(() => {
  const wait = (f, ms = 30000) => new Promise((res, rej) => { const t0 = Date.now(); const k = () => { let v; try{ v = f(); }catch(e){ v = null; } if(v) res(v); else if(Date.now() - t0 > ms) rej(new Error('timeout')); else setTimeout(k, 100); }; k(); });
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const RENS = 30002510;
  const FITS = {mf1: ['Megathron', 'Higgs roller', 296800, 196800], mf3: ['Thorax', 'Finisher', 16300, 11300]};
  const HULLS = {buzzard: ['Buzzard', 1200], heron: ['Heron', 1150], capsule: ['Capsule', 30], orca: ['Orca', 250000]};
  function stubs(){
    const _sn = itSysName; window.itSysName = (id) => id === RENS ? 'Rens' : _sn(id);
    for(const [id, f] of Object.entries(FITS)) if(!myShip.list.some(r => r.id === id)) myShip.list.push({id, shipName: f[0], fitName: f[1], eft: 'mock-' + id, savedAt: '2026-11-24T00:00:00Z'});
    window.hmFitModes = async (rec) => { const f = FITS[rec.id]; return {name: f[0], label: `${f[0]} — ${f[1]}`, est: false, modes: [{k: 'hot', lab: 'MWD on', m: f[2]}, {k: 'cold', lab: 'prop off', m: f[3]}]}; };
    window.hmHullModes = async (name) => { const h = HULLS[String(name || '').trim().toLowerCase()]; if(!h) return {bad: true}; return {name: h[0], label: h[0], est: true, modes: (h[0] === 'Capsule' ? [] : [{k: 'hot', lab: 'MWD on', m: h[1] + (h[1] > 100000 ? 50000 : 500)}]).concat([{k: 'cold', lab: 'prop off', m: h[1]}])}; };
  }
  const pick = (cls, skip = 0) => { const T = whTable(); let n = 0; for(let i = 0; i < T.ids.length; i++) if(T.cls[i] === cls && /^J\d{6}$/.test(T.names[i]) && n++ === skip) return T.ids[i]; return null; };
  function seed(){
    const A = pick('2', 3), C = pick('3', 5), E = pick('5', 2); window.MRJ = {A, C, E, RENS};
    const t0 = Date.now() - 50 * 60e3; [RENS, A, C, A, E, A].forEach((id, i) => whSeen(id, t0 + i * 4 * 60e3, false));
    const L = (a, b) => whLinkOf(a, b);
    whEndSet(L(A, RENS), A, 'RZL-429', 'B274'); whEndSet(L(A, RENS), RENS, 'TUV-907', 'K162');
    whEndSet(L(A, C), A, 'ABC-123', 'K162'); whEndSet(L(A, C), C, 'QRS-210', 'D382');
    whEndSet(L(A, E), A, 'MNO-118', 'K162'); whEndSet(L(A, E), E, 'XYZ-311', 'H296');
    const S = whState(); S.mk[A] = {st: 'home', tag: 'HOME', lock: true};
    whSave(); whMkSave(); whEndSave(); S.drawKey = '';
  }
  const H = () => hmState();
  const linkOf = (b) => whLinkOf(MRJ.A, b);
  function reset(o = {}){
    try{ localStorage.removeItem('tvWhMassRuns'); }catch(e){}
    const h = H(); linkOf(RENS).mass = ''; linkOf(MRJ.C).mass = ''; linkOf(MRJ.E).mass = ''; whSave();
    whSelect(MRJ.A); whPopClose(); whPop('mass');
    Object.assign(h, {run: null, pl: null, prev: null, ask: null, rs: false, fast: false, addF: null, lostF: null, delAsk: null, runsOpen: undefined, saveErr: false});
    h.ships = (o.ships || [{fit: 'mf1'}, {fit: 'mf1'}, {fit: 'mf3', fin: true}]).map(x => ({...x})); h.goal = o.goal || 'crit'; h.fin = o.fin || 'this'; h.open = o.open !== undefined ? o.open : window.MR_LAYOUT === 'today';
    h.link = linkOf(o.link || MRJ.C); hmFromLink(MRJ.A); h.st = o.st || 'stable'; hmPaint();
  }
  const ready = () => wait(() => H().ships.every(r => { const s = hmShipOf(r); return s && !s.bad; }));
  async function play(M, until, n = 30){   // answers a real hole of total M would give, until `until(step)` or n steps
    let R = M * ({fresh: 1, stable: 0.8, reduced: 0.45, critical: 0.08}[H().pl.obs] || 1);
    for(let k = 0; k < n; k++){ hmPaint(); const st = H().step; if(!st || st.none || H().pl.done || until(st)) break; R -= st.m; hmSay(hmSt(M, R)); }
    hmPaint();
  }
  window.MR = {H, reset, ready, play, wait, sleep, linkOf};
  // the scenes: the same runs for every layout, so they can be compared
  const upto = (n) => { let k = 0; return () => k++ >= n; };   // stop after n answers
  const scenes = {
    async setup(){ reset({st: 'stable'}); await ready(); hmPaint(); },
    async safe(){ reset({st: 'fresh'}); await ready(); hmGo(); await play(2000000, upto(1)); },
    async wait(){ reset({st: 'fresh'}); await ready(); hmGo(); await play(2000000, upto(2)); },
    async slow(){ reset({st: 'stable', ships: [{fit: 'mf1'}, {fit: 'mf3'}]}); await ready(); hmGo(); await play(2000000, upto(4)); },
    async fast(){ await scenes.slow(); const b = document.querySelector('[data-hm="fast"]'); if(b) hmClick(b); },
    async risky(){ reset({st: 'fresh'}); await ready(); hmGo(); await play(2000000, upto(4)); },
    async strand(){ reset({link: MRJ.E, goal: 'roll', st: 'fresh'}); await ready(); hmGo(); await play(3300000, upto(6)); },
    async stuck(){ reset({link: RENS, goal: 'roll', st: 'fresh', ships: [{hull: 'Orca'}, {fit: 'mf3'}]}); await ready(); hmGo(); await play(2050000, upto(20)); },
    async done(){ reset({link: RENS, goal: 'roll', st: 'fresh', ships: [{fit: 'mf1'}, {fit: 'mf3'}]}); await ready(); hmGo(); await play(2050000, () => false, 40); },
  };
  window.MRscenes = scenes;
  window.MRscene = async (k) => { switchTab('wh'); await scenes[k](); window.__MRSCENE = k; if(window.MRafter) window.MRafter(k); };
  function bar(){
    const b = document.createElement('div'); b.id = 'mrBar';
    const S = [['setup', 'Setup'], ['safe', 'Safe step'], ['wait', 'Polarized wait'], ['slow', 'Safe but slow'], ['fast', 'Faster picked'], ['risky', 'Risky: closes early'], ['strand', 'Risky: someone stuck'], ['stuck', 'No safe step left'], ['done', 'Finished']];
    const L = window.MR_LAYOUTS || [];
    b.innerHTML = '<b>MOCKUP</b>' + (L.length ? `<label>Layout <select data-l>${L.map(([k, t]) => `<option value="${k}">${t}</option>`).join('')}</select></label>` : '')
      + S.map(([k, t]) => `<button type="button" data-s="${k}">${t}</button>`).join('') + '<button type="button" class="mr-fold" data-s="fold" aria-label="Fold the bar">⇕</button>';
    b.addEventListener('click', (e) => { const x = e.target.closest('button'); const s = x && x.dataset.s; if(!s) return; if(s === 'fold'){ b.classList.toggle('fold'); return; } MRscene(s); });
    b.addEventListener('change', (e) => { if(e.target.matches('[data-l]')){ window.MR_LAYOUT = e.target.value; MRscene(window.__MRSCENE || 'safe'); } });
    const css = document.createElement('style');
    css.textContent = '#mrBar{position:fixed; left:8px; bottom:8px; z-index:99; display:flex; flex-wrap:wrap; gap:6px; align-items:center; max-width:min(860px, calc(100% - 16px)); padding:6px 8px; background:#2a1e05; border:1px solid var(--amber); border-radius:6px; font:12px var(--sans); color:var(--amber);} #mrBar button{min-height:28px; padding:2px 8px;} #mrBar.fold > :not(.mr-fold):not(b){display:none;} @media (max-width:700px){#mrBar{top:8px; bottom:auto;}}';
    document.head.appendChild(css); document.body.appendChild(b);
    if(innerWidth < 600) b.classList.add('fold');
    if(L.length && window.MR_LAYOUT) b.querySelector('[data-l]').value = window.MR_LAYOUT;
  }
  (async () => { try{
    await wait(() => typeof whTable === 'function' && typeof hmState === 'function' && document.readyState !== 'loading');
    stubs(); try{ localStorage.removeItem('tvWhMass'); localStorage.removeItem('tvWhMassRuns'); }catch(e){}
    switchTab('wh'); whMake(); await wait(() => whS && whS.el);
    seed(); bar(); await MRscene('safe'); await sleep(300); window.__MKREADY = true;
  }catch(e){ window.__MKERR = String(e && e.stack || e); } })();
})();
