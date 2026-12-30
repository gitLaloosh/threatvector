// Connection menu mockup: a made-up chain of CCP's own systems, made-up members ("Mk …") on a stand-in shared map, and the MOCKUP bar.
(() => {
  const wait = (f, ms = 30000) => new Promise((res, rej) => { const t0 = Date.now(); const k = () => { let v; try{ v = f(); }catch(e){ v = null; } if(v) res(v); else if(Date.now() - t0 > ms) rej(new Error('timeout')); else setTimeout(k, 100); }; k(); });
  const sleep = (ms) => new Promise(r => setTimeout(r, ms)), K = {30002187: 'Amarr', 30000142: 'Jita'}; let N;
  const _sn = itSysName; window.itSysName = (id) => K[id] || _sn(id);
  for(const f of ['whSave', 'whMkSave', 'whEndSave', 'shSend', 'shCacheSave']) window[f] = () => {}; window.shConnect = async () => {};
  const P = (n, name, at, ship, x = {}) => ({id: 90000000 + n, name: 'Mk ' + name, sys: N[at] || at, ship, on: true, ...x});
  const crew = () => [P(1, 'Alpha', 'A', 'Megathron', {me: true}), P(2, 'Bravo', 'A', 'Onyx'), P(3, 'Charlie', 'D', 'Buzzard'), P(4, 'Delta', 'C', 'Astero'), P(5, 'Echo', 'J', 'Crane'), P(6, 'Foxtrot', 'D', '', {on: false}), P(8, 'Juliet', 'M', 'Orca')];
  function chain(o = {}){
    const T = whTable(), id = (n) => T.ids[T.names.indexOf(n)], c5 = [...T.ids.keys()].filter(i => T.cls[i] === '5' && /^J\d{6}$/.test(T.names[i])).slice(20, 23).map(i => T.ids[i]);
    N = {A: id('J100956'), C: id('J154735'), E: id('J124046'), D: c5[0], F: c5[1], J: 30000142, M: 30002187}; const S = whState(), now = Date.now(); S.st.sys = {}; S.st.links = []; S.st.pos = {}; S.mk = {}; S.ends = {};
    const L = (a, b, x = {}) => { for(const n of [a, b]) S.st.sys[N[n]] = S.st.sys[N[n]] || {t: now, seen: now}; S.st.links.push({a: N[a], b: N[b], t: now - 36e5, u: now, seen: now, sig: '', type: '', life: '', mass: '', size: '', ...x}); };
    L('A', 'C', {mass: o.mass || ''}); L('A', 'E'); L('C', 'D'); L('C', 'J'); if(o.old) L('D', 'E', {t: now - 60 * 36e5});
    if(!o.blank) S.ends[whLinkKey(N.A, N.C)] = {[N.A]: {sig: 'ABC-123', type: 'N766'}, [N.C]: {sig: 'QRS-210', type: 'K162'}};
    S.mk[N.A] = {st: 'home'}; S.last = N.A; S.sel = N.A; S.drawKey = ''; S.pn = {};
  }
  function shared(here, forgot = []){ const m = sh.maps.mock || (sh.maps.mock = {id: 'mock', acl: null, pend: [], tries: 0, timer: 0, ws: null, seq: 0}); Object.assign(m, {name: 'Mockup Chain', role: 'member', conn: 'live', why: '', here, you: [90000001], who: here.map(x => ({id: x.id, name: x.name}))}); sh.front = 'mock'; RC.forgot = forgot; RC.wait = ''; }
  async function menu(open){ whMenuClose(false); whPopClose(); RC.menu = !!open; if(whS.M) whS.M.cam = null; whS.drawKey = ''; whPaint(true); await sleep(150); const l = whLinkOf(N.A, N.C), M = whS.M, g = M.gauges.find(q => q.l === l), r = whS.el.querySelector('.wh-box').getBoundingClientRect(); whLnMenuOpen(l, innerWidth < 600 ? 4 : (g.q.x - M.cam.x) * M.cam.s + 40, innerWidth < 600 ? 4 : 40); whS.el.querySelector('.wh-smenu').scrollTop = 0; }
  async function mass(){ whMenuClose(false); whPopClose(); RC.mass = false; whS.drawKey = ''; whPaint(true); whPop('mass'); const H = hmState(); Object.assign(H, {run: null, pl: null, prev: null, tab: 'run', pick: false, tpOpen: true, link: whLinkOf(N.A, N.C)}); hmFromLink(N.A); rcRedraw(); hmPop().scrollTop = 0; }
  const S = {
    set: ['Type set', async () => { chain(); shared(crew()); await menu(); }],
    blank: ['Type not set', async () => { chain({blank: true}); shared(crew()); await menu(); }],
    crit: ['Under 10%', async () => { chain({mass: 'critical'}); shared(crew()); await menu(); }],
    zero: ['Nobody', async () => { chain(); shared(crew().filter(p => p.sys === N.A)); await menu(); }],
    open: ['List open', async () => { chain(); shared(crew()); await menu(true); }],
    old: ['Only other way probably gone', async () => { chain({old: true}); shared(crew()); await menu(true); }],
    track: ['Not tracked (press Track)', async () => { chain(); shared(crew(), ['Mk Hotel']); await menu(true); }],
    mass: ['Mass, New Run', async () => { chain(); shared(crew()); await mass(); }],
  };
  window.MDscene = async (k) => { await S[k][1](); };
  function bar(){
    const b = document.createElement('div'); b.id = 'mrBar'; b.innerHTML = '<b>MOCKUP</b>' + Object.entries(S).map(([k, s]) => `<button type="button" data-s="${k}">${s[0]}</button>`).join('') + '<button type="button" class="mr-fold" data-s="fold" aria-label="Fold the bar">⇕</button>';
    b.addEventListener('click', (ev) => { const x = ev.target.closest('button'), s = x && x.dataset.s; if(!s) return; ev.stopPropagation(); if(s === 'fold') b.classList.toggle('fold'); else MDscene(s); });
    const css = document.createElement('style'); css.textContent = '#mrBar{position:fixed; left:8px; top:8px; z-index:99; display:flex; flex-wrap:wrap; gap:6px; align-items:center; max-width:calc(100% - 16px); padding:6px 8px; background:#2a1e05; border:1px solid var(--amber); border-radius:6px; font:12px var(--sans); color:var(--amber);} #mrBar button{min-height:28px; padding:2px 8px;} #mrBar.fold > :not(.mr-fold):not(b){display:none;}';
    document.head.appendChild(css); document.body.appendChild(b); if(innerWidth < 600) b.classList.add('fold');
  }
  (async () => { try{
    await wait(() => typeof whTable === 'function' && typeof hmState === 'function' && itGraphGet() && itMapTable());
    whSnapV = true; switchTab('wh'); whMake(); await wait(() => whS && whS.el); bar(); await MDscene('set'); await sleep(200); await MDscene('set'); whS.el.scrollIntoView(); window.__MKREADY = true;
  }catch(e){ window.__MKERR = String(e && e.stack || e); } })();
})();
