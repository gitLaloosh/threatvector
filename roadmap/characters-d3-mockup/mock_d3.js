// Delivery 3 mockup: made-up characters ("Mk …"); CCP's login, ESI and the token store stood in (no network, nothing kept). What the
// reader would know (ch.live) is filled by hand: Mk Alpha (selected) online in Jita in a Stratios, Mk Bravo online in a wormhole in an
// Astero (both tracked), Mk Charlie whose login EVE ended, Mk Delta saved and logged off, Mk Echo known only from a Local log.
(function(){
  const A = 91000002, B = 91000003, C = 91000004, D = 91000005, E = 91000006;
  const CO = {ind: 98000001, fl: 98000002}, AL = {co: 99000001};
  const ORG = {['corporation:' + CO.ind]: {name: 'Mk Industries', ticker: 'MKIND'}, ['corporation:' + CO.fl]: {name: 'Mk Frontier Logistics', ticker: 'MKFL'}, ['alliance:' + AL.co]: {name: 'Mk Coalition', ticker: 'MKCO'}};
  const CH = {[A]: ['Mk Alpha', CO.ind], [B]: ['Mk Bravo', CO.ind], [C]: ['Mk Charlie', CO.fl], [D]: ['Mk Delta', CO.fl], [E]: ['Mk Echo', CO.ind]};
  const ALLY = {[CO.ind]: AL.co, [CO.fl]: 0};
  const ALL = [SSO_ON, SSO_LOC, SSO_SHIP, SSO_SC, SSO_SA, SSO_WP];
  const K = {30000142: 'Jita', 30002187: 'Amarr', 30002659: 'Dodixie'};
  const T = whTable(), J = [...T.at.keys()].find(id => whCls(id) === 3) || [...T.at.keys()][50];
  window.mkJ = J;
  const oSys = itSysName; itSysName = (id) => K[id] || oSys(id);
  ssoClientId = () => 'madeUpClientId';
  saAffiliation = async (ids) => ids.filter(id => CH[id]).map(id => ({character_id: id, corporation_id: CH[id][1], alliance_id: ALLY[CH[id][1]] || undefined}));
  saIdsToNames = async (ids) => new Map(ids.map(i => [i, (ORG['corporation:' + i] || ORG['alliance:' + i] || {name: 'Mk ' + i}).name]));
  getOrg = async (kind, id) => { const o = ORG[`${kind}:${id}`]; if(!o) throw new Error('404'); return o; };
  const store = new Map();
  chGet = async (id) => store.get(id) || null; chPut = async (id, o) => { store.set(id, o); }; chDel = async (id) => { store.delete(id); }; chWipe = async () => { store.clear(); };
  chLock = (id, fn) => fn(); ssoRevoke = async () => {}; chCheck = async () => {};
  ssoStart = async () => { ch.note = {text: 'MOCKUP: the page would now go to EVE’s login.'}; renderEveTab(); };
  // the clock: EVE's downtime on demand (mockup only)
  window.mkDowntime = false;
  const oDt = sysDowntime; sysDowntime = (now) => mkDowntime ? {k: 'now', at: now - 120000} : oDt(now);
  it.dir = {entries: async function*(){ }}; it.chars = new Map([[E, {id: E, name: 'Mk Echo', sys: ''}], [A, {id: A, name: 'Mk Alpha', sys: ''}]]);
  window.mkLive = () => { const now = Date.now(); ch.live = new Map([
    [A, {on: true, onAt: now, sys: 30000142, sysAt: now, ship: 11178, shipName: 'Stratios'}],
    [B, {on: true, onAt: now, sys: J, sysAt: now, ship: 33468, shipName: 'Astero'}],
    [D, {on: false, onAt: now, sys: 30002659, sysAt: now - 7200000, ship: 0, shipName: ''}]]); };
  window.mkSeed = async () => {
    mkDowntime = false; store.clear();
    ch.idx = [{id: A, name: 'Mk Alpha', st: 'ok', scp: ALL}, {id: B, name: 'Mk Bravo', st: 'ok', scp: ALL}, {id: C, name: 'Mk Charlie', st: 'login', scp: ALL}, {id: D, name: 'Mk Delta', st: 'ok', scp: ALL}];
    chIdxSave(); for(const c of ch.idx) store.set(c.id, {rt: 'madeUpRefresh' + c.id});
    ch.note = null; ch.ask = ''; ch.for = 0; ch.rm = 0; ch.pick = null;
    sh.track = new Set([A, B]); sh.trk = new Map();
    await sideSetPilotId(A, 'Mk Alpha'); chAdopt(chOf(A)); ssoOn.show = true; ssoOn.st = {id: A, online: true, at: Date.now()};
    mkLive(); renderProfile(); renderEveTab(); chSwPaint();
  };
  mkSeed().then(() => openProfile('eve'));
  window.mkMap = () => {
    closeProfile(false); switchTab('wh');
    setTimeout(() => { whAddSys(J); whSave(); whSelect(J); whS.open = 'sum'; whS.pn = {}; whPaint(true); whPanels(); }, 200);
  };
  const bar = document.createElement('div');
  bar.setAttribute('style', 'position:fixed; left:8px; bottom:8px; z-index:9999; display:flex; flex-wrap:wrap; gap:4px; max-width:calc(100vw - 16px); padding:6px; background:var(--panel); border:1px solid var(--line); border-radius:6px; font:12px var(--sans);');
  bar.innerHTML = '<b style="align-self:center;color:var(--text-dim)">MOCKUP:</b>';
  const cases = [['Characters', () => openProfile('eve')], ['Switcher', () => { closeProfile(false); document.getElementById('profileSw').click(); }],
    ['Mk Bravo logs off', () => { const L = ch.live.get(B); L.on = false; L.onAt = Date.now(); openProfile('eve'); renderEveTab(); chSwPaint(); }],
    ['EVE downtime', () => { mkDowntime = true; openProfile('eve'); renderEveTab(); }],
    ['Wormholes: pilots here', () => mkMap()], ['Reset', () => mkSeed().then(() => openProfile('eve'))]];
  for(const [n, f] of cases){ const x = document.createElement('button'); x.type = 'button'; x.textContent = n; x.className = 'mk-case'; x.style.cssText = 'padding:4px 8px; min-height:0;'; x.onclick = f; bar.appendChild(x); }
  document.body.appendChild(bar);
})();
