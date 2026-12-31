// Starts Intel with the made-up logs, a small made-up chain of your own, 27 made-up EVE-Scout holes (as many of each kind as the real list had on 2026-12-29), and the MOCKUP bar.
(() => {
  const wait = (f, ms = 40000) => new Promise((res, rej) => { const t0 = Date.now(), k = () => { let v; try{ v = f(); }catch(e){ v = null; } if(v) res(v); else if(Date.now() - t0 > ms) rej(new Error('timeout ' + f)); else setTimeout(k, 80); }; k(); });
  const nap = (ms) => new Promise(r => setTimeout(r, ms)), ME = 95000001, K = {cj: 30000772, amarr: 30002187, jita: 30000142, rens: 30002510, dod: 30002659};
  let seed = 11; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
  const pickJ = (cls, skip) => { const T = whTable(); let n = 0; for(let i = 0; i < T.ids.length; i++) if(T.cls[i] === cls && /^J\d{6}$/.test(T.names[i]) && n++ === skip) return T.ids[i]; };
  const farOf = (id, n, band, used) => { const g = itGraphGet(), T = itMapTable(), s = g.at.get(id), d = new Map([[s, 0]]), q = [s]; for(const x of q){ if(d.get(x) >= n && (band === undefined || itRpBand(T, x) === band) && !(used && used.has(g.ids[x]))) return g.ids[x]; for(const y of g.adj[x]) if(!d.has(y)){ d.set(y, d.get(x) + 1); q.push(y); } } };
  let START, H1;
  function holes(){
    const g = itGraphGet(), T = itMapTable(), used = new Set([ES_TU]), L = [], abc = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', sig = () => [0, 0, 0].map(() => abc[Math.floor(rnd() * 26)]).join('') + '-' + String(100 + Math.floor(rnd() * 900));
    const rk = (band) => { for(;;){ const i = Math.floor(rnd() * T.n), id = g.ids[i]; if(g.adj[i].length && itRpBand(T, i) === band && !used.has(id) && it.names.byId.has(id)) return id; } };
    const add = (hub, far, ty, out, size, h) => { used.add(far); L.push({hub, far, hs: sig(), fs: sig(), ty, out, size, exp: Date.now() + h * 3.6e6}); };
    START = farOf(K.cj, 4, 0); used.add(START); const near = farOf(START, 3, 0, used);
    add(ES_TH, near, 'E587', true, 'xl', 11.4); add(ES_TH, farOf(K.amarr, 3, 2, used), 'Q063', true, 'medium', 9.2); add(ES_TH, farOf(K.amarr, 6, 1, used), 'V898', true, 'large', 13.6);
    const T1 = [[2, 'Q063', true, 'medium', 3], [1, 'V898', true, 'large', 4], [1, 'M164', false, 'xl', 3], [0, 'E587', true, 'xl', 3], [0, 'L031', false, 'xl', 1]];
    for(const [b, ty, o, sz, n] of T1) for(let k = 0; k < n; k++) add(ES_TH, rk(b), ty, o, sz, 1.5 + rnd() * 14);
    [['3', 41], ['3', 77], ['4', 90], ['5', 33], ['5', 120]].forEach(([c, s], k) => add(ES_TH, pickJ(c, s), 'F135', false, k > 2 ? 'cap' : 'xl', 2 + rnd() * 12));
    add(ES_TU, rk(2), 'B274', true, 'medium', 6.3); [['1', 15], ['1', 60], ['2', 44], ['3', 160]].forEach(([c, s], k) => add(ES_TU, pickJ(c, s), ['E004', 'E004', 'L005', 'C247'][k], true, 'medium', k === 0 ? 0.6 : 2.5 + rnd() * 10));
    ES.holes = L; ES.at = Date.now() - 3 * 60000;
  }
  window.mkMove = async (id) => {
    const was = whS.last; if(was === id) return; const g = itGraphGet(), own = esFront() ? sh.aside.st.links : whS.st.links, k = whLinkKey(was, id);
    if(!own.some(l => whLinkKey(l.a, l.b) === k) && !(g.adj[g.at.get(was)] || []).includes(g.at.get(id)) && !ES.holes.some(h => whLinkKey(h.hub, h.far) === k)) whS.last = id;   // a scene change isn't a jump
    __MKlocal(whName(id)); await itTick(); await wait(() => whS.last === id, 6000).catch(() => whSeen(id, Date.now(), false)); MKS.cache.clear();
    itMapRefresh(true); whS.drawKey = ''; whS.pn = {}; if(whTabNow() === 'wh') whPaint(true); if(MKS.note) mkNote(null); where();
  };
  const where = () => { const e = document.getElementById('mkWhere'); if(e) e.textContent = 'you: ' + whName(whS.last); };
  window.mkSentPaint = () => { const e = document.getElementById('mkSent'); if(e) e.textContent = MKS.sent.length ? 'sent: ' + MKS.sent[MKS.sent.length - 1] : ''; };
  const fit = (id) => { const p = mkPlan(id), g = itGraphGet(); if(!p || !p.runs.length || !itm.P) return; const L = p.runs.flat().map(x => g.at.get(x)), xs = L.map(i => itm.P[2 * i]), ys = L.map(i => itm.P[2 * i + 1]), v = itm.view, x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    v.k = Math.max(itm.kMin, Math.min(itm.kMax, 0.72 * Math.min(itm.W / Math.max(1e-6, x1 - x0), itm.H / Math.max(1e-6, y1 - y0)))); v.tx = itm.W / 2 - (x0 + x1) / 2 * v.k; v.ty = itm.H / 2 - (y0 + y1) / 2 * v.k; itMapDraw(); };
  const shut = () => { mkMenuClose(); itRpMenuClose(false); whMenuClose(false); whPopClose(); }, own = () => { if(sh.front) shSwitch(''); }, on = (v) => { if(ES.on !== v){ ES.on = v; esChange(); } }, pop = (k) => { const b = document.querySelector(`.wh-topl [data-wh-pop="${k}"]`); if(b && b.getAttribute('aria-expanded') !== 'true') b.click(); };
  const wh = async () => { switchTab('wh'); await nap(150); document.querySelector('.wh-box').scrollIntoView({block: 'nearest'}); };
  const sc = {
    async off(){ shut(); mkNote(null); own(); on(false); await mkMove(START); await wh(); whPnSet('rt'); if(whS.open !== 'rt') whPnSet('rt'); },
    async maps(){ shut(); await wh(); if(whS.open) whPnSet(whS.open); pop('maps'); },
    async map(){ shut(); await wh(); if(!esFront()) esOpen(); if(whS.open) whPnSet(whS.open); await nap(100); whFit(); },
    async about(){ await sc.map(); on(true); pop('live'); },
    async route(){ await sc.off(); on(true); await nap(100); const b = [...document.querySelectorAll('[data-mk-row]')].find(x => Number(x.dataset.mkRow) === K.amarr), r = b.getBoundingClientRect(); mkMenu(K.amarr, r.left, r.bottom + 4); },
    async both(){ await sc.off(); on(true); MKS.via.clear(); itm.pinned.clear(); mkGo('tv', K.amarr); switchTab('intel'); await nap(350); itMapRefresh(true); itm.box.scrollIntoView({block: 'start'}); fit(K.amarr); },
    async exits(){ shut(); own(); on(true); await mkMove(START); switchTab('intel'); await nap(300); mkNote(null); itm.pinned.clear(); itm.el.querySelector('.it-map-clr').hidden = true; itMapRefresh(true); itm.box.scrollIntoView({block: 'start'}); const v = itm.view, P = itm.P, g = itGraphGet(); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for(let i = 0; i < g.ids.length; i++){ x0 = Math.min(x0, P[2 * i]); x1 = Math.max(x1, P[2 * i]); y0 = Math.min(y0, P[2 * i + 1]); y1 = Math.max(y1, P[2 * i + 1]); } v.k = Math.max(itm.kMin, 0.94 * Math.min(itm.W / (x1 - x0), itm.H / (y1 - y0))); v.tx = itm.W / 2 - (x0 + x1) / 2 * v.k; v.ty = itm.H / 2 - (y0 + y1) / 2 * v.k; itMapDraw(); },
    async set(){ shut(); switchTab('intel'); await nap(150); if(!it.pop) document.querySelector('[data-it-act="gear"]').click(); await nap(250); const b = document.querySelector('[data-it-rp-box]'); if(b) b.scrollIntoView({block: 'center'}); },
    async jump(){ shut(); on(true); const p = mkPlan(K.amarr); if(!p || p.here) await mkMove(START); else { const t = whTabNow(); await mkMove(p.hops[0].b); if(whTabNow() !== t){ switchTab(t); await nap(120); } } if(whTabNow() === 'intel'){ if(!itm.pinned.has(K.amarr)) itMapPin(K.amarr); await nap(60); fit(K.amarr); } else whPaint(true); },
    async fault(){ ES.fault = ES.fault === '' ? 'late' : ES.fault === 'late' ? 'format' : ''; ES.at = Date.now() - (ES.fault ? 26 : 3) * 60000; await sc.map(); esChange(); pop('live'); },
  };
  window.MKscene = sc;
  function bar(){
    const st = document.createElement('style'); st.textContent = `#mkBar{position:fixed; left:8px; top:4px; z-index:90; display:flex; flex-wrap:wrap; gap:4px; align-items:center; max-width:calc(100vw - 16px); box-sizing:border-box; padding:5px 8px; background:#2a2140; border:1px solid #7a5fd0; border-radius:6px; font:12px system-ui; color:#e8e0ff}
      #mkBar button{min-height:28px; padding:2px 8px; border:1px solid #7a5fd0; border-radius:4px; background:transparent; color:inherit; font:inherit; cursor:pointer} #mkBar.fold > :not(.mk-f):not(b){display:none}
      .mk-sec{padding-bottom:4px; margin-bottom:4px; border-bottom:1px solid var(--line)} .mk-way{padding:2px 8px 4px; font:12px/1.4 var(--sans); color:var(--text-dim)} .es-via b{color:var(--it-wh)} .es-via{color:var(--text)} .it-rp-btns button.mk-i{display:block; min-height:32px; padding:5px 8px; font:600 12px/1.3 var(--sans); color:var(--text)}
      .wh-smenu:has(.mk-sec){width:320px; max-width:calc(100% - 8px)} #mkMenu{max-width:min(400px, calc(100vw - 8px))} .mk-rb{flex:none; margin-left:auto} .wh-rt-l1 .mk-rb + .wh-rt-n{margin-left:0} .wh-box .mk-note{bottom:8px; left:44px; right:auto; max-width:min(560px, calc(100% - 60px)); z-index:6} .wh-box:has(.wh-pnl:not([hidden])) .mk-note{left:392px}
      .wh-topl .es-pill{padding:0 10px} .es-pop [data-sh="link"], .es-pop [data-sh="more"], .es-pop [data-info]{display:none} .es-pop .sh-sec{display:flex; flex-direction:column; gap:8px; align-items:flex-start} .es-ship{display:inline-flex; align-items:center; gap:8px; font:12px var(--sans); color:var(--text)} .es-ship select{min-height:28px} .es-tl{color:var(--it-wh)}
      .es-row{display:flex; flex-wrap:wrap; align-items:center; gap:4px 12px; margin:6px 0} .it-rp-box .es-ship{margin:4px 0 2px 22px}
      @media (max-width:599px){ .it-rp-btns button.mk-i, .es-ship select{min-height:44px} .mk-rb{width:44px; height:44px} .wh-box .mk-note, .wh-box:has(.wh-pnl:not([hidden])) .mk-note{left:8px; right:8px; max-width:none} #mkBar{top:0; left:0} }`; document.head.appendChild(st);
    const b = document.createElement('div'); b.id = 'mkBar'; b.innerHTML = '<b>MOCKUP</b>' + [['maps', 'Maps list'], ['map', 'EVE-Scout map'], ['about', 'About and settings'], ['off', 'Routes, off'], ['route', 'Routes, on'], ['both', 'Intel: both parts'], ['exits', 'Intel: all exits'], ['set', 'Intel settings'], ['jump', 'Jump one ›'], ['fault', 'Trouble ›']].map(([k, t]) => `<button type="button" data-s="${k}">${t}</button>`).join('') + '<span id="mkWhere"></span><span id="mkSent"></span><button type="button" class="mk-f" data-s="fold" aria-label="Fold the bar">⇕</button>';
    b.addEventListener('click', (e) => { const x = e.target.closest('button'); if(!x) return; if(x.dataset.s === 'fold'){ b.classList.toggle('fold'); return; } sc[x.dataset.s](); }); document.body.appendChild(b); if(innerWidth < 600) b.classList.add('fold');
  }
  (async () => { try{
    (await wait(() => document.querySelector('#tabBtnIntel'))).click(); (await wait(() => document.querySelector('[data-it-act="gear"]'))).click(); (await wait(() => document.querySelector('#intelPanel [data-it-act="folder"]'))).click();
    await wait(() => document.querySelector('#intelSwLabel') && document.querySelector('[data-it-me]:checked')); if(!document.querySelector('#intelSw').checked) document.querySelector('#intelSwLabel').click();
    if(it.pop) document.querySelector('[data-it-act="gear"]').click(); await wait(() => itm.el && itm.el.isConnected && itm.box.clientWidth > 0 && itm.D && itSysNamesReady()); await nap(500);
    ssoClientId = () => 'mockup'; sso.who = {id: ME, name: 'Mk Your Main'}; sso.scp = [SSO_WP, SSO_LOC, SSO_ON]; itRpSendSave(true); ch.idx = [{id: ME, name: 'Mk Your Main', st: 'ok', scp: [SSO_WP, SSO_LOC, SSO_ON], chk: Date.now()}];
    const A = pickJ('4', 11), B = pickJ('5', 21), C = pickJ('2', 31); holes(); window.MKJ = {A, B, C, START, K};
    const t0 = Date.now() - 40 * 60e3; [A, B, A, C, K.rens].forEach((id, i) => whSeen(id, t0 + i * 180e3, false)); whS.mk[A] = {st: 'home', tag: 'HOME', lock: true}; whSave(); whMkSave();
    whRtState().pins = [K.amarr, K.jita]; whRtState().key = ''; bar(); await sc.map(); where(); await nap(400); window.__MKREADY = true;
  }catch(e){ window.__MKERR = String(e && e.stack || e); console.error(e); } })();
})();
