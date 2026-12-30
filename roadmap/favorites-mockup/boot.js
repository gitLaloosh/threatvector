// Starts Intel with the made-up logs, seeds a made-up chain and favorites, and adds the MOCKUP bar.
(() => {
  const wait = (f, ms = 40000) => new Promise((res, rej) => { const t0 = Date.now(), k = () => { let v; try{ v = f(); }catch(e){ v = null; } if(v) res(v); else if(Date.now() - t0 > ms) rej(new Error('timeout ' + f)); else setTimeout(k, 80); }; k(); });
  const nap = (ms) => new Promise(r => setTimeout(r, ms)), K = {cj: 30000772, tama: 30002813, rens: 30002510, jita: 30000142};
  const pick = (cls, skip) => { const T = whTable(); let n = 0; for(let i = 0; i < T.ids.length; i++) if(T.cls[i] === cls && /^J\d{6}$/.test(T.names[i]) && n++ === skip) return T.ids[i]; };
  let A, B, C, GONE, few; const ME = 95000001, ALT = 95000002;
  // two made-up logins; EVE's answer to a waypoint is made up too (204: taken), so Send works with nothing sent anywhere
  function login(){
    ssoClientId = () => 'mockup'; sso.who = {id: ME, name: 'Mk Your Main'}; sso.scp = [SSO_WP, SSO_LOC, SSO_ON]; itRpSendSave(true);
    ch.idx = [[ME, 'Mk Your Main'], [ALT, 'Mk Scanner Alt']].map(([id, name]) => ({id, name, st: 'ok', scp: [SSO_WP, SSO_LOC, SSO_ON], chk: Date.now()}));
    const f0 = esiFetch; esiFetch = (u, ...a) => String(u).includes('/ui/autopilot/waypoint') ? Promise.resolve({status: 204, ok: true}) : f0(u, ...a);
  }
  function live(){ ch.live = new Map([[ME, {on: true, sys: whS.last}], [ALT, {on: true, sys: whS.last}]]); }
  window.mkSentPaint = () => {};
  const farOf = (id, n) => { const g = itGraphGet(), d = new Map([[g.at.get(id), 0]]), q = [g.at.get(id)]; for(const x of q){ if(d.get(x) === n) return g.ids[x]; for(const y of g.adj[x]) if(!d.has(y)){ d.set(y, d.get(x) + 1); q.push(y); } } };
  window.mkMove = async (id) => { if(whS.last === id) return; whS.last = id; __MKlocal(whName(id)); await itTick(); await nap(150); if(whS.last !== id) whSeen(id, Date.now(), false); live(); MKS.cache.clear(); itMapRefresh(true); whS.drawKey = ''; if(whTabNow() === 'wh') whPaint(true); where(); };
  function where(){ const e = document.getElementById('mkWhere'); if(e) e.textContent = `you: ${whName(whS.last)} (${whInJ() ? 'wormhole' : 'k-space'})`; }
  const many = () => { const L = few(), g = itGraphGet(); for(const id of it.names.byId.keys()) if(L.length < 25 && g.at.has(id) && !L.some(f => f.id === id)) L.push({id, n: L.length % 4 ? '' : 'Staging'}); for(let k = 0; L.length < 40; k++){ const id = pick(String(1 + k % 6), 40 + k); if(id && !L.some(f => f.id === id)) L.push({id, n: k % 3 ? '' : 'Farm, watch their timers'}); } return L; };
  const shut = () => { fvShut(); itRpMenuClose(false); whMenuClose(false); whPopClose(); itMapTip(-1); }, set = (L) => { FV.list = L; FV.gone.clear(); }, view = (s) => document.querySelector(s).scrollIntoView({block: 'nearest'});
  const intel = async () => { shut(); switchTab('intel'); await nap(200); itMapRefresh(true); itm.box.scrollIntoView({block: 'nearest'}); }, wh = async () => { shut(); switchTab('wh'); await nap(200); view('.wh-box'); };
  const sc = {
    async it(){ set(few()); await intel(); fvOpen('it'); },
    async wh(){ set(few()); await wh(); fvOpen('wh'); },
    async many(){ set(many()); if(whTabNow() === 'wh'){ await wh(); fvOpen('wh'); } else { await intel(); fvOpen('it'); } },
    async none(){ set([]); if(whTabNow() === 'wh'){ await wh(); fvOpen('wh'); } else { await intel(); fvOpen('it'); } },
    async srch(){ await intel(); const f = itm.el.querySelector('.it-rp-search'), inp = f.querySelector('input'); inp.value = 'ta'; inp.focus(); inp.dispatchEvent(new Event('input')); await nap(120); const li = f.querySelector('li[data-sys-pick]'), r = li.getBoundingClientRect(), b = itm.box.getBoundingClientRect(); itRpMenuOpen(itGraphGet().at.get(Number(li.dataset.sysPick)), r.left + 60 - b.left, r.bottom - b.top, inp); },
    async sys(){ await wh(); const M = whS.M, p = M.P.get(C); whMenuOpen(C, (p.x + WH_NW - M.cam.x) * M.cam.s + 8, (p.y - M.cam.y) * M.cam.s); },
    async row(){ set(few()); if(whTabNow() === 'wh'){ await wh(); fvOpen('wh'); } else { await intel(); fvOpen('it'); } const g = document.querySelector(`[data-fv-go="${K.jita}"]`), r = g.getBoundingClientRect(); fvMenu(K.jita, r.left + 90, r.bottom - 6, g); },
    async you(){ shut(); mkNote(null); itRpNote(null); await mkMove(whInJ() ? farOf(K.cj, 6) : A); },
  };
  window.MKscene = sc;
  function bar(){
    const st = document.createElement('style'); st.textContent = `#mkBar{position:fixed; left:8px; bottom:8px; z-index:90; display:flex; flex-wrap:wrap; gap:4px; align-items:center; max-width:calc(100vw - 16px); box-sizing:border-box; padding:5px 8px; background:#2a2140; border:1px solid #7a5fd0; border-radius:6px; font:12px system-ui; color:#e8e0ff}
      #mkBar button{min-height:28px; padding:2px 8px; border:1px solid #7a5fd0; border-radius:4px; background:transparent; color:inherit; font:inherit; cursor:pointer} #mkBar.fold > :not(.mk-f):not(b){display:none} @media (max-width:599px){ #mkBar{bottom:0; left:0} }
      .mk-sec .it-rp-to{font:12px var(--sans)} .mk-sec{padding-bottom:4px; margin-bottom:4px; border-bottom:1px solid var(--line)} .mk-way{padding:2px 8px 4px; font:12px/1.35 var(--sans); color:var(--text-dim)} .it-rp-btns button.mk-i{display:block; min-height:32px; padding:5px 8px; font:600 12px/1.3 var(--sans); color:var(--text)}
      .wh-smenu:has(.mk-sec){width:300px; max-width:calc(100% - 8px)} #mkMenu{width:300px} .mk-scroll{min-height:0; overflow-y:auto} .mk-rb{flex:none; margin-left:auto} .wh-rt-l1 .mk-rb + .wh-rt-n{margin-left:0} .wh-box .mk-note{bottom:8px; left:44px; right:auto; max-width:min(560px, calc(100% - 60px)); z-index:6}
      @media (max-width:599px){ .it-rp-btns button.mk-i{min-height:44px} .wh-box .mk-note{left:8px; right:8px; max-width:none} }`; document.head.appendChild(st);
    const b = document.createElement('div'); b.id = 'mkBar'; b.innerHTML = '<b>MOCKUP</b><button type="button" data-s="it">List on Intel</button><button type="button" data-s="wh">List on Wormholes</button><button type="button" data-s="row">Right-click a favorite</button><button type="button" data-s="many">40 favorites</button><button type="button" data-s="none">Empty list</button><button type="button" data-s="srch">Right-click a search result</button><button type="button" data-s="sys">Right-click a wormhole</button><button type="button" data-s="you">Move: wormhole ⇄ k-space</button><span id="mkWhere"></span><button type="button" class="mk-f" data-s="fold" aria-label="Fold the bar">⇕</button>';
    b.addEventListener('click', (e) => { const x = e.target.closest('button'); if(!x) return; if(x.dataset.s === 'fold') b.classList.toggle('fold'); else sc[x.dataset.s](); }); document.body.appendChild(b); if(innerWidth < 600) b.classList.add('fold');
  }
  (async () => { try{
    (await wait(() => document.querySelector('#tabBtnIntel'))).click(); (await wait(() => document.querySelector('[data-it-act="gear"]'))).click(); (await wait(() => document.querySelector('#intelPanel [data-it-act="folder"]'))).click();
    await wait(() => document.querySelector('#intelSwLabel') && document.querySelector('[data-it-me]:checked')); if(!document.querySelector('#intelSw').checked) document.querySelector('#intelSwLabel').click();
    if(it.pop) document.querySelector('[data-it-act="gear"]').click(); await wait(() => itm.el && itm.el.isConnected && itm.box.clientWidth > 0 && itm.D && itSysNamesReady()); await nap(500);
    A = pick('3', 11); B = pick('5', 21); C = pick('2', 31); GONE = pick('5', 60); window.MKJ = {A, B, C, GONE};
    few = () => [{id: K.jita, n: ''}, {id: K.tama, n: 'Usual gate camp'}, {id: K.rens, n: ''}, {id: A, n: 'Our home'}, {id: B, n: ''}, {id: GONE, n: 'Their C5 home'}];
    const t0 = Date.now() - 40 * 60e3; [K.cj, A, B, K.tama, B, A, C, K.rens, C, A, K.cj].forEach((id, i) => whSeen(id, t0 + i * 180e3, false));
    whS.mk[A] = {st: 'home', tag: 'HOME', lock: true}; whSave(); whMkSave(); switchTab('wh'); whMake(); whPaint(true); login(); live(); fvMount(); whPanels(); await nap(300); whFit(); bar(); await mkMove(farOf(K.cj, 6)); where(); await sc.it(); await nap(300); window.__MKREADY = true;
  }catch(e){ window.__MKERR = String(e && e.stack || e); console.error(e); } })();
})();
