// MOCKUP data and switches: Intel in a wormhole, and own-map recording off while a shared map is in front. Made-up characters and map;
// the intel lines are the page's own example (IT_EXAMPLE). The map server is a stand-in: nothing is sent anywhere. Runs after the page's script.
(() => {
  const ME = 2119000001, ALT = 2119000002, MID = 'a1f0'.repeat(16), MAP = 'Mockup Corp chain', X = IT_EXAMPLE;
  const S = {intel: 'on', srv: 'live'};
  const T = whTable(), pick = (k, n) => { let c = 0; for(let i = 0; i < T.ids.length; i++) if(WH_CLS_KEY[T.cls[i]] === k && /^J\d{6}$/.test(T.names[i]) && c++ === n) return T.ids[i]; };
  const HOME = pick('c3', 40), A = pick('c2', 75), B = pick('c5', 120), C = pick('c4', 60), D = pick('c1', 90), OWN = pick('c3', 140), K = X.home, NEXT = [pick('c5', 33), pick('c2', 12), pick('c6', 20), pick('c4', 150), pick('c3', 222), pick('c5', 201)];
  let step = Number(sessionStorage.getItem('mkStep') || 0), clock = Date.now() - 600000;
  const tick = () => { clock = Math.max(clock + 1000, Date.now()); return clock; };
  // ---- stand-ins: no server, no EVE
  chTrkPump = () => {}; chTrkInit = () => {}; esiDownNow = () => false; itFeedDown = () => null; itFeedBehind = () => null; shAuth = async () => { throw new Error('MOCKUP'); };
  shConnect = (m) => { if(!m) return; m.conn = S.srv === 'off' ? 'off' : 'live'; m.why = ''; m.role = S.srv === 'viewer' ? 'viewer' : 'member'; m.you = S.srv === 'noton' ? [ALT] : [ME, ALT]; people(m); shPaint(); };
  shClose = (m) => { m.conn = 'off'; }; shSend = () => {}; shMine = async () => {};
  shQueue = (m, ops) => { for(const op of ops){ const c = shCheck(op); if(c) shApply(m.base, c); } m.seq++; m.shown = shToWire(shTake()); };
  function people(m){ const L = whState().last; m.who = [{id: ME, name: 'Mira Vanthe'}, {id: ALT, name: 'Korvin Ash'}, {id: 2119000009, name: 'Tessaly Rook'}];
    m.here = [{id: 2119000009, name: 'Tessaly Rook', sys: B, on: true}, {id: ALT, name: 'Korvin Ash', sys: HOME, on: true}].concat(L && S.srv !== 'notrk' && S.srv !== 'noton' && S.srv !== 'off' ? [{id: ME, name: 'Mira Vanthe', sys: L, on: true}] : []); }
  // ---- seed
  ch.idx = [{id: ME, name: 'Mira Vanthe', st: 'ok', scp: [], chk: 0}, {id: ALT, name: 'Korvin Ash', st: 'ok', scp: [], chk: 0}];
  sso.who = {id: ME, name: 'Mira Vanthe'}; sh.track = new Set([ME, ALT]);
  const link = (a, b, o) => ({[whLinkKey(a, b)]: {...o}});
  const m = shMap(MID, MAP);
  if(!m.base){ m.base = shWireRead({sys: {[HOME]: {st: 'home', tag: 'HOME'}, [A]: {}, [B]: {st: 'occupied'}, [C]: {}, [K]: {}}, links: {...link(HOME, A, {type: 'D382'}), ...link(HOME, B, {type: 'H900'}), ...link(B, C, {mass: 'reduced'}), ...link(A, K, {type: 'A239'})}, sigs: {}, ends: {}, pos: {}, bms: {}}); m.seq = 1; m.page = shFromWire(m.base, null); }
  { const L = shList(); if(!L.maps.some(x => x.id === MID)){ L.maps.push({id: MID, name: MAP}); shListSave(); } }
  shShareSet(MID, [ME, ALT], false);
  if(!localStorage.getItem('tvWhChain')){ const s = whState(); whAddSys(OWN, clock); whAddSys(D, clock); whAddLink(OWN, D, clock); s.mk[OWN] = {st: 'home', tag: 'HOME', lock: true}; whSave(); whMkSave(); }
  const byLower = new Map(), byId = new Map(); for(const [id, n] of Object.entries(X.sys)){ byLower.set(n.toLowerCase(), Number(id)); byId.set(Number(id), n); }
  const names = () => { it.names = {byLower, byId, list: [...byLower.keys()], heads: new Map()}; }; names();
  itMapNames = () => {}; itLoadNames = async () => it.names;
  // Intel's rows: the page's own made-up example, built by the page's own code, kept as if they had been read just now
  const org = new Map(X.orgs.map(([id, kind, name, ticker, al, c, l]) => [id, {kind, name, ticker, alliance: al, logo: itExEmblem(c, l)}])), corpOf = new Map(X.pilots.map(([id, , c]) => [id, c]));
  itExOrg = org; itEx.gone = true; it.dir = {name: 'Chatlogs'}; it.dirName = 'Chatlogs'; it.perm = 'granted'; it.supported = true; it.loaded = true;
  it.set = {...itDefaults(), range: X.range, nearRange: X.nearRange, forget: 60, channels: ['example'], hideFriendly: false, nearShown: true};
  it.aff = new Map(X.pilots.map(([id, , c]) => [id, {corp: c, alliance: org.get(c).alliance}])); it.pilots = new Map(X.pilots.map(([id, n]) => [n.toLowerCase(), {id, name: n}])); it.charNames = new Map(X.pilots.map(([id, n]) => [id, n]));
  side.rec = {...(side.rec || sideEmpty()), pilot: {id: ME, name: 'Mira Vanthe'}, corp: {id: X.you.corp, name: org.get(X.you.corp).name, kind: 'corporation'}, alliance: {id: X.you.alliance, name: org.get(X.you.alliance).name, kind: 'alliance'}, friendly: [], hostile: X.hostile.map(id => ({kind: 'alliance', id, name: org.get(id).name}))};
  it.me = {id: ME, name: 'Mira Vanthe', sys: X.sys[K], logAt: 0};
  it.alerted = it.alerted || new Map(); it.feed = []; it.near = new Map(); it.fl = it.fl || [];
  { const now = Date.now(), nm = (id) => it.charNames.get(id), ships = itShips(), ev = [];
    for(const [ago, who, msg] of X.lines) ev.push({t: now - ago * 1000, line: {t: now - ago * 1000, who: nm(who), chan: '', msg, history: true}});
    X.kills.forEach(([ago, sys, [vid, vs], att, isk], k) => { const o = (id, s) => ({character_id: id, corporation_id: corpOf.get(id), alliance_id: org.get(corpOf.get(id)).alliance || undefined, ship_type_id: (ships.get(s.toLowerCase()) || {}).id});
      ev.push({t: now - ago * 1000, kill: {km: {killmail_id: -501 - k, solar_system_id: sys, victim: o(vid, vs), attackers: att.map(([id, s], i) => ({...o(id, s), final_blow: i === 0, damage_done: 1000 - i * 100}))}, z: {totalValue: isk, attackerCount: att.length, hash: 'example'}, t: now - ago * 1000, history: true}}); });
    ev.sort((a, b) => a.t - b.t);
    for(const x of ev){ if(x.kill){ itAddKill(x.kill); continue; } let pr = itParse(x.line.msg, K); const f = itForce(pr, K); if(f.size) pr = itParse(x.line.msg, K, f); if(pr.sys.length){ itPlace(pr, K); itAddReport(x.line, pr, itPilotsOf(pr)); } } }
  // ---- moving about, through the page's own readers
  function go(id){ const p = whState().last, t = tick(); it.me.sys = whName(id) || X.sys[id]; it.me.logAt = t; whSeen(id, t, false, ME); if(p && p !== id && S.srv !== 'notrk' && (whIsJ(p) || whIsJ(id))) shTrkJump(p, id, t, ME); sessionStorage.setItem('mkAt', id); paint(); }
  function paint(){
    it.on = S.intel === 'on'; it.lastLine = Date.now() - 40000; it.kf = {seq: 1, head: true, lastGot: Date.now() - 4000, seen: new Set(), waitUntil: Infinity, recent: []};
    const f = shFront(); if(f) shConnect(f);
    if(S.srv === 'notrk') sh.track.delete(ME); else sh.track.add(ME);
    itm.key = null; it.lastHtml = null; itRender(true); itMapRefresh(true); itHeaderSync(); try{ renderProfile(); }catch(e){ } if(whS.el){ whS.drawKey = ''; whPaint(true); } mark();
  }
  // ---- the bar
  const bar = document.createElement('div'); bar.id = 'mockBar';
  const g = (label, k, o) => `<span class="g">${label} ${o.map(([v, t]) => `<button data-k="${k}" data-v="${v}">${t}</button>`).join('')}</span>`;
  bar.innerHTML = `<style>
    #mockBar{position:fixed; left:8px; bottom:8px; z-index:90; display:flex; flex-wrap:wrap; gap:6px 14px; align-items:center; max-width:calc(100vw - 16px); box-sizing:border-box; padding:8px 10px; border:1px dashed #e0a030; border-radius:6px; background:var(--panel); font:400 12px/1.3 var(--sans); color:var(--text);}
    #mockBar b{color:#e0a030;} #mockBar .g{display:inline-flex; flex-wrap:wrap; gap:4px; align-items:center;} #mockBar button{min-height:28px; padding:2px 8px;}
    #mockBar button[aria-pressed="true"]{background:var(--tag-on); color:var(--heading);}
    @media (max-width:599px){ #mockBar{gap:4px 8px; padding:6px;} #mockBar button{min-height:32px;} }
  </style><button data-hide title="Hide or show the switches"><b>MOCKUP</b></button><span class="sw" style="display:contents">
  <span class="g">You <button data-go="j">Jump a hole</button><button data-go="k">Back to k-space</button></span>
  ${g('Intel', 'intel', [['on', 'On'], ['off', 'Off']])}
  ${g('Shared map', 'srv', [['live', 'Live'], ['off', 'Offline'], ['viewer', 'You’re a Viewer'], ['notrk', 'You’re not tracked'], ['noton', 'You’re not on it']])}
  <span class="g"><button data-re>Reload the page</button><button data-reset>Start over</button></span></span>`;
  document.body.appendChild(bar);
  function mark(){ bar.querySelectorAll('button[data-k]').forEach(x => x.setAttribute('aria-pressed', String(S[x.dataset.k] === x.dataset.v))); bar.querySelector('[data-go="k"]').disabled = !whInJ(); }
  bar.addEventListener('pointerdown', (e) => e.stopPropagation(), true);
  bar.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if(!b) return;
    if(b.dataset.hide !== undefined){ const w = bar.querySelector('.sw'); w.style.display = w.style.display === 'none' ? 'contents' : 'none'; return; }
    if(b.dataset.re !== undefined){ location.reload(); return; }
    if(b.dataset.reset !== undefined){ for(const k of Object.keys(localStorage)) if(/^tvWh/.test(k)) localStorage.removeItem(k); sessionStorage.clear(); location.reload(); return; }
    if(b.dataset.go === 'j'){ const at = whState().last; if(!whInJ()) go(A); else if(at === A) go(HOME); else { go(NEXT[step % NEXT.length]); step++; sessionStorage.setItem('mkStep', step); } return; }
    if(b.dataset.go === 'k'){ go(K); return; }
    S[b.dataset.k] = b.dataset.v; if(b.dataset.k === 'srv') shMissOff(); paint();
  });
  whSeen(Number(sessionStorage.getItem('mkAt')) || K, tick(), true, ME); if(whS.last) it.me.sys = whName(whS.last) || X.sys[K];
  const first = !localStorage.getItem('tvWhFront');
  shFrontOpen(); if(first){ switchTab('wh'); shOpen(MID, MAP); }
  switchTab(first ? 'intel' : 'wh'); paint();
  window.mk = {S, go, paint, K, A, HOME, OWN, MID, NEXT};
})();
