// Starts Intel with the made-up logs, seeds a made-up chain with three k-space ends, logs three made-up characters in, and adds the MOCKUP bar.
(() => {
  const wait = (f, ms = 40000) => new Promise((res, rej) => { const t0 = Date.now(), k = () => { let v; try{ v = f(); }catch(e){ v = null; } if(v) res(v); else if(Date.now() - t0 > ms) rej(new Error('timeout ' + f)); else setTimeout(k, 80); }; k(); });
  const nap = (ms) => new Promise(r => setTimeout(r, ms));
  const K = {cj: 30000772, tama: 30002813, rens: 30002510, jita: 30000142}, ME = 95000001, ALT = 95000002, HAUL = 95000003;
  const pick = (cls, skip) => { const T = whTable(); let n = 0; for(let i = 0; i < T.ids.length; i++) if(T.cls[i] === cls && /^J\d{6}$/.test(T.names[i]) && n++ === skip) return T.ids[i]; };
  let A, B, C;
  function login(){
    ssoClientId = () => 'mockup'; sso.who = {id: ME, name: 'Mk Your Main'}; sso.scp = [SSO_WP, SSO_LOC, SSO_ON]; itRpSendSave(true);
    ch.idx = [[ME, 'Mk Your Main'], [ALT, 'Mk Scanner Alt'], [HAUL, 'Mk Hauler']].map(([id, name]) => ({id, name, st: 'ok', scp: [SSO_WP, SSO_LOC, SSO_ON], chk: Date.now()}));
  }
  function live(){ const at = whS.last; ch.live = new Map([[ME, {on: true, sys: at}], [ALT, {on: true, sys: at}], [HAUL, {on: false, sys: K.jita}]]); }
  // the pilot moves: the Local log's own line, as in the game (one log, the page's own reader)
  window.mkMove = async (id) => {
    const was = whS.last; if(was === id) return; const inJ = whInJ(); if(!whLinkOf(was, id) && !itGraphGet().adj[itGraphGet().at.get(was)]?.includes(itGraphGet().at.get(id))) whS.last = id;   // a scene change isn't a jump: no connection
    __MKlocal(whName(id)); await itTick(); await wait(() => whS.last === id, 6000).catch(() => whSeen(id, Date.now(), false)); live(); MKS.cache.clear();
    itMapRefresh(true); whS.drawKey = ''; whS.pn = {}; if(whTabNow() === 'wh'){ whPaint(true); }
    if(inJ && !whInJ() && MKS.wait){ const w = MKS.wait; MKS.wait = null; mkGo(w.mode, w.id, w.ids); }
    else if(MKS.note && !MKS.wait) mkNote(null);
    where();
  };
  function where(){ const e = document.getElementById('mkWhere'); if(e) e.textContent = 'you: ' + whName(whS.last); }
  window.mkSentPaint = () => { const e = document.getElementById('mkSent'); if(e) e.textContent = MKS.sent.length ? 'sent: ' + MKS.sent[MKS.sent.length - 1] : 'sent: nothing yet'; };
  const zoomFit = () => { const p = mkPlan(K.jita), g = itGraphGet(); if(!p || !p.legs.length || !itm.P) return; const L = [p.start, ...p.legs].map(x => g.at.get(x)), xs = L.map(i => itm.P[2 * i]), ys = L.map(i => itm.P[2 * i + 1]), v = itm.view;
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys); v.k = Math.max(itm.kMin, Math.min(itm.kMax, 0.62 * Math.min(itm.W / Math.max(1e-6, x1 - x0), itm.H / Math.max(1e-6, y1 - y0)))); v.tx = itm.W / 2 - (x0 + x1) / 2 * v.k; v.ty = itm.H / 2 - (y0 + y1) / 2 * v.k; itMapDraw(); };
  const farOf = (id, n) => { const g = itGraphGet(), d = new Map([[g.at.get(id), 0]]), q = [g.at.get(id)]; for(const x of q){ if(d.get(x) === n) return g.ids[x]; for(const y of g.adj[x]) if(!d.has(y)){ d.set(y, d.get(x) + 1); q.push(y); } } };
  const shut = () => { mkMenuClose(); itRpMenuClose(false); whMenuClose(false); };
  const sc = {
    async rows(){ shut(); await mkMove(A); switchTab('wh'); whPnSet('rt'); document.querySelector('.wh-box').scrollIntoView({block: 'nearest'}); },
    async row(){ await sc.rows(); await nap(150); const b = [...document.querySelectorAll('[data-mk-row]')].find(x => Number(x.dataset.mkRow) === K.jita), r = b.getBoundingClientRect(); mkMenu(K.jita, r.left, r.bottom + 4, b); },
    async kspace(){ shut(); await mkMove(farOf(K.cj, 6)); switchTab('wh'); whPnSet('rt'); await nap(150); const x = [...document.querySelectorAll('[data-mk-row]')].find(x => Number(x.dataset.mkRow) === K.jita), r = x.getBoundingClientRect(); mkMenu(K.jita, r.left, r.bottom + 4, x); },
    async sys(){ shut(); await mkMove(farOf(K.cj, 6)); switchTab('wh'); await nap(150); const M = whS.M, p = M.P.get(B); whMenuOpen(B, (p.x + WH_NW - M.cam.x) * M.cam.s + 8, (p.y - M.cam.y) * M.cam.s); },
    async both(){ shut(); await mkMove(farOf(K.cj, 6)); itm.pinned.clear(); MKS.via.clear(); switchTab('wh'); whPnSet('rt'); mkGo('tv', K.jita); switchTab('intel'); await nap(300); itMapRefresh(true); itm.box.scrollIntoView({block: 'start'}); const g = itGraphGet(), L = mkPlan(K.jita).runs.flat().map(x => g.at.get(x)), xs = L.map(i => itm.P[2 * i]), ys = L.map(i => itm.P[2 * i + 1]), v = itm.view, x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys); v.k = Math.max(itm.kMin, 0.7 * Math.min(itm.W / (x1 - x0), itm.H / (y1 - y0))); v.tx = itm.W / 2 - (x0 + x1) / 2 * v.k; v.ty = itm.H / 2 - (y0 + y1) / 2 * v.k; itMapDraw(); },
    async intel(){ shut(); await mkMove(A); switchTab('intel'); await nap(300); if(!itm.pinned.has(K.jita)) itMapPin(K.jita); itMapRefresh(true); zoomFit(); itm.box.scrollIntoView({block: 'start'}); await nap(60); const i = itGraphGet().at.get(K.jita); itRpMenuOpen(i, itm.Q[2 * i] + 12, itm.Q[2 * i + 1] + 12); },
    async jump(){ shut(); const p = mkPlan(K.jita); if(!p || p.here){ await mkMove(A); if(!itm.pinned.has(K.jita)) itMapPin(K.jita); } else await mkMove(p.hops[0].b); if(whTabNow() === 'intel'){ await nap(60); zoomFit(); } },
  };
  window.MKscene = sc;
  function bar(){
    const st = document.createElement('style'); st.textContent = `#mkBar{position:fixed; left:8px; bottom:8px; z-index:90; display:flex; flex-wrap:wrap; gap:4px; align-items:center; max-width:calc(100vw - 16px); box-sizing:border-box; padding:5px 8px; background:#2a2140; border:1px solid #7a5fd0; border-radius:6px; font:12px system-ui; color:#e8e0ff}
      #mkBar button{min-height:28px; padding:2px 8px; border:1px solid #7a5fd0; border-radius:4px; background:transparent; color:inherit; font:inherit; cursor:pointer} #mkBar button[aria-pressed="true"]{background:#7a5fd0} #mkBar.fold > :not(.mk-f):not(b){display:none}
      .mk-sec .it-rp-to{font:12px var(--sans)} .mk-sec{padding-bottom:4px; margin-bottom:4px; border-bottom:1px solid var(--line)} .mk-way{padding:2px 8px 4px; font:12px/1.35 var(--sans); color:var(--text-dim)} .it-rp-btns button.mk-i{display:block; min-height:32px; padding:5px 8px; font:600 12px/1.3 var(--sans); color:var(--text)}
      .wh-smenu:has(.mk-sec){width:300px; max-width:calc(100% - 8px)} .mk-rb{flex:none; margin-left:auto} .wh-rt-l1 .mk-rb + .wh-rt-n{margin-left:0} .wh-box .mk-note{bottom:8px; left:44px; right:auto; max-width:min(560px, calc(100% - 60px)); z-index:6} .wh-box:has(.wh-pnl:not([hidden])) .mk-note{left:392px}
      @media (max-width:599px){ .it-rp-btns button.mk-i{min-height:44px} .mk-rb{width:44px; height:44px} .wh-box .mk-note, .wh-box:has(.wh-pnl:not([hidden])) .mk-note{left:8px; right:8px; max-width:none} #mkBar{bottom:0; left:0} }`; document.head.appendChild(st);
    const b = document.createElement('div'); b.id = 'mkBar'; b.innerHTML = '<b>MOCKUP</b><button type="button" data-s="rows">In a wormhole</button><button type="button" data-s="row">Send from Routes</button><button type="button" data-s="sys">Right-click a wormhole</button><button type="button" data-s="kspace">From k-space, through the chain</button><button type="button" data-s="both">Both parts drawn</button><button type="button" data-s="intel">Intel map</button><button type="button" data-s="jump">Jump one ›</button><span id="mkWhere"></span><span id="mkSent"></span><button type="button" class="mk-f" data-s="fold" aria-label="Fold the bar">⇕</button>';
    b.addEventListener('click', (e) => { const x = e.target.closest('button'); if(!x) return; if(x.dataset.s === 'fold'){ b.classList.toggle('fold'); return; } sc[x.dataset.s](); }); document.body.appendChild(b); if(innerWidth < 600) b.classList.add('fold'); mkSentPaint();
  }
  (async () => { try{
    (await wait(() => document.querySelector('#tabBtnIntel'))).click(); (await wait(() => document.querySelector('[data-it-act="gear"]'))).click(); (await wait(() => document.querySelector('#intelPanel [data-it-act="folder"]'))).click();
    await wait(() => document.querySelector('#intelSwLabel') && document.querySelector('[data-it-me]:checked')); if(!document.querySelector('#intelSw').checked) document.querySelector('#intelSwLabel').click();
    if(it.pop) document.querySelector('[data-it-act="gear"]').click(); await wait(() => itm.el && itm.el.isConnected && itm.box.clientWidth > 0 && itm.D && itSysNamesReady()); await nap(500);
    login(); A = pick('3', 11); B = pick('5', 21); C = pick('2', 31); window.MKJ = {A, B, C};
    const t0 = Date.now() - 40 * 60e3; [K.cj, A, B, K.tama, B, A, C, K.rens, C, A].forEach((id, i) => whSeen(id, t0 + i * 180e3, false));
    whEndSet(whLinkOf(A, B), A, 'MNO-118', 'H296'); whEndSet(whLinkOf(B, K.tama), B, 'TUV-907', 'K162'); whS.mk[A] = {st: 'home', tag: 'HOME', lock: true}; whSave(); whMkSave(); whEndSave();
    whRtState().pins = [K.jita, 30002187, C]; whRtState().key = ''; live(); bar(); await sc.rows(); where(); await nap(400); window.__MKREADY = true;
  }catch(e){ window.__MKERR = String(e && e.stack || e); console.error(e); } })();
})();
