// Online / offline mockup (research session, 2026-12-14): the shared map's pill, its panel's Online and Offline rows, and the Maps list,
// counting only pilots EVE says are online. Made-up characters ("Mk …"); CCP's login, ESI and the map server stood in: no network, nothing kept.
(function(){
  const MAP = 'b'.repeat(64), ids = [91000101, 91000102, 91000103, 91000104, 91000105, 91000106, 91000107, 91000108, 91000109];
  const NM = ['Mk Alpha', 'Mk Bravo', 'Mk Charlie', 'Mk Delta', 'Mk Echo', 'Mk Foxtrot', 'Mk Golf', 'Mk Hotel', 'Mk India'];
  const ALL = [SSO_ON, SSO_LOC, SSO_SHIP, SSO_SC, SSO_SA, SSO_WP];
  const store = new Map();
  chGet = async (id) => store.get(id) || null; chPut = async (id, o) => { store.set(id, o); }; chDel = async (id) => { store.delete(id); }; chWipe = async () => { store.clear(); };
  chLock = (id, fn) => fn(); ssoRevoke = async () => {}; chCheck = async () => {}; ssoClientId = () => 'madeUpClientId';
  saAffiliation = async (a) => a.map(id => ({character_id: id, corporation_id: 98000001}));
  getOrg = async () => ({name: 'Mk Industries', ticker: 'MKIND'});
  saIdsToNames = async (a) => new Map(a.map(i => [i, 'Mk Industries']));
  shHost = () => 'https://maps.mock.invalid'; shMine = async () => {};
  it.dir = {entries: async function*(){ }}; sh.track = new Set([ids[0]]); sh.trk = new Map();
  shShareSet(MAP, [ids[0]], true); sh.list = {maps: [{id: MAP, name: 'Mk Home chain'}], left: []};
  const T = whTable(), J = []; for(const id of T.at.keys()){ if(J.length >= 3) break; J.push(id); }
  // who: everyone sharing on the map from an open page; here: the pilots with a place, with EVE's online state (on missing = unknown)
  let scene = 'mixed';
  function serve(m){
    m.conn = 'live'; m.why = ''; m.role = 'admin'; m.you = [ids[0]]; m.acl = ids.slice(0, 4).map((id, i) => ({kind: 'char', id, role: i ? 'member' : 'admin'}));
    for(let i = 0; i < ids.length; i++) sh.names.set(ids[i], NM[i]);
    const P = (i, sys, on) => ({id: ids[i], name: NM[i], sys: J[sys], ...(on === undefined ? {} : {on})});
    const W = (n) => ids.slice(0, n).map((id, i) => ({id, name: NM[i]}));
    if(scene === 'mixed'){ m.who = W(9); m.here = [P(0, 0, true), P(1, 0, true), P(2, 1, true), P(3, 1, false), P(4, 2, false), P(5, 2)]; }   // 6, 7, 8: no place shared
    if(scene === 'all'){ m.who = W(3); m.here = [P(0, 0, true), P(1, 0, true), P(2, 1, true)]; }
    if(scene === 'none'){ m.who = W(4); m.here = [P(0, 0, false), P(1, 1, false)]; }
    m.here.sort((a, b) => a.id - b.id);
  }
  shConnect = (m) => { if(!m || sh.front !== m.id) return; serve(m); shPaint(); if(whS && whS.el){ whS.drawKey = ''; whPaint(true); } };
  window.mkSeed = async () => {
    store.clear(); ch.idx = [{id: ids[0], name: NM[0], st: 'ok', scp: ALL}]; chIdxSave(); store.set(ids[0], {rt: 'madeUpRefresh'});
    await sideSetPilotId(ids[0], NM[0]); chAdopt(chOf(ids[0]));
  };
  window.mkScene = async (n, pop) => {
    scene = n; await mkSeed(); switchTab('wh');
    if(!shFront()){ shMap(MAP, 'Mk Home chain'); shOpen(MAP, 'Mk Home chain'); const t = Date.now(); for(const id of J) whAddSys(id, t); whAddLink(J[0], J[1], t); whAddLink(J[1], J[2], t); whSave(); }
    serve(shFront()); whS.drawKey = ''; whPaint(true); shPaint();
    for(const p of whS.el.querySelectorAll('.wh-pop')) p.hidden = true;
    if(pop){ whPop(pop); shPaintPops(); }
  };
  const bar = document.createElement('div');
  bar.id = 'mkBar';
  bar.setAttribute('style', 'position:fixed; left:8px; ' + (innerWidth < 600 ? 'top:8px;' : 'bottom:8px;') + ' z-index:9999; display:flex; flex-wrap:wrap; gap:4px; max-width:calc(100vw - 16px); padding:6px; background:var(--panel); border:1px solid var(--line); border-radius:6px; font:12px var(--sans);');
  bar.innerHTML = '<b style="align-self:center;color:var(--text-dim)">MOCKUP:</b>';
  for(const [n, f] of [['3 online, 6 offline', () => mkScene('mixed')], ['Panel', () => mkScene('mixed', 'live')], ['Maps list', () => mkScene('mixed', 'maps')],
    ['All online', () => mkScene('all')], ['All online: panel', () => mkScene('all', 'live')], ['Nobody online', () => mkScene('none')], ['Nobody online: panel', () => mkScene('none', 'live')]]){
    const x = document.createElement('button'); x.type = 'button'; x.textContent = n; x.className = 'mk-case'; x.style.cssText = 'padding:4px 8px; min-height:0;'; x.onclick = f; bar.appendChild(x); }
  document.body.appendChild(bar);
  mkScene('mixed');
})();
