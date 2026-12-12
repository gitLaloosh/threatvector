// Characters mockup (delivery 2): made-up characters ("Mk …"), corporations and alliances; CCP's login, ESI and the token store stood in
// (no network, nothing kept). Three saved characters (Mk Alpha selected and online, Mk Bravo saved, Mk Charlie whose login EVE ended) and
// two known only from a Local log (Mk Delta tracked, Mk Echo). The bar at the bottom left (mockup only) opens each state.
(function(){
  const A = 91000002, B = 91000003, C = 91000004, D = 91000005, E = 91000006, F = 91000007;
  const CO = {ind: 98000001, fl: 98000002}, AL = {co: 99000001};
  const ORG = {['corporation:' + CO.ind]: {name: 'Mk Industries', ticker: 'MKIND'}, ['corporation:' + CO.fl]: {name: 'Mk Frontier Logistics', ticker: 'MKFL'}, ['alliance:' + AL.co]: {name: 'Mk Coalition', ticker: 'MKCO'}};
  const CH = {[A]: ['Mk Alpha', CO.ind], [B]: ['Mk Bravo', CO.ind], [C]: ['Mk Charlie', CO.fl], [D]: ['Mk Delta', CO.fl], [E]: ['Mk Echo', CO.ind], [F]: ['Mk Foxtrot', CO.fl]};
  const ALLY = {[CO.ind]: AL.co, [CO.fl]: 0};
  const ALL = [SSO_ON, SSO_LOC, SSO_SHIP, SSO_SC, SSO_SA, SSO_WP];
  window.mkCalls = {start: [], revoke: 0, aff: 0};
  // stand-ins: ESI, CCP's login, the store
  ssoClientId = () => 'madeUpClientId';
  saAffiliation = async (ids) => { mkCalls.aff++; return ids.filter(id => CH[id]).map(id => ({character_id: id, corporation_id: CH[id][1], alliance_id: ALLY[CH[id][1]] || undefined})); };
  saIdsToNames = async (ids) => new Map(ids.map(i => [i, (ORG['corporation:' + i] || ORG['alliance:' + i] || {name: 'Mk ' + i}).name]));
  getOrg = async (kind, id) => { const o = ORG[`${kind}:${id}`]; if(!o) throw new Error('404'); return o; };
  const store = new Map();
  chGet = async (id) => store.get(id) || null; chPut = async (id, o) => { store.set(id, o); }; chDel = async (id) => { store.delete(id); }; chWipe = async () => { store.clear(); };
  chLock = (id, fn) => fn();
  ssoRevoke = async () => { mkCalls.revoke++; };
  // the login check, stood in: a character in mkDead has had its login ended elsewhere (EVE answers invalid_grant)
  window.mkDead = new Set(); mkCalls.check = [];
  chCheck = async (id) => { mkCalls.check.push(id); await new Promise(r => setTimeout(r, 120)); if(mkDead.has(id)) chSet(id, {st: 'login'}); };
  ssoStart = async (want, from, exact) => { mkCalls.start.push({want: [...want], from, exact: !!exact}); ch.note = {text: `MOCKUP: the page would now go to EVE’s login asking for ${want.length} permission${want.length === 1 ? '' : 's'}.`}; ch.ask = ''; ch.for = 0; renderEveTab(); };
  // EVE's return with a new character (what ssoFinish does after its checks)
  window.mkReturn = async (id) => { const pick = await ssoKeep({refresh_token: 'madeUpRefresh' + id, access_token: 'madeUpAccess'}, {id, name: CH[id][0], scp: ALL, exp: Date.now() + 1.2e6}); if(pick) await sideSetPilotId(id, CH[id][0]); ch.ask = ''; renderEveTab(); renderProfile(); };
  // Intel's chat-log folder: two characters with a Local log and no login
  it.dir = {entries: async function*(){ }}; it.chars = new Map([[D, {id: D, name: 'Mk Delta', sys: ''}], [E, {id: E, name: 'Mk Echo', sys: ''}], [A, {id: A, name: 'Mk Alpha', sys: ''}]]);
  sh.track = new Set([A, D]); sh.trk = new Map();
  // the saved characters (tvChars) and the selected one
  window.mkSeed = async (none) => {
    mkDead.clear(); store.clear(); ch.idx = none ? [] : [{id: A, name: 'Mk Alpha', st: 'ok', scp: ALL}, {id: B, name: 'Mk Bravo', st: 'ok', scp: ALL}, {id: C, name: 'Mk Charlie', st: 'login', scp: ALL.filter(s => s !== SSO_SHIP)}];
    chIdxSave(); for(const c of ch.idx) store.set(c.id, {rt: 'madeUpRefresh' + c.id});
    ch.note = null; ch.ask = ''; ch.for = 0; ch.rm = 0; ch.pick = null;
    if(none){ ssoDrop(); sso.lost = false; await sideSetPilot(''); }
    else { await sideSetPilotId(A, 'Mk Alpha'); chAdopt(chOf(A)); ssoOn.show = true; ssoOn.st = {id: A, online: true, at: Date.now()}; }
    renderProfile(); renderEveTab(); chSwPaint();
  };
  mkSeed(false).then(() => openProfile('eve'));
  // the mockup's own bar
  const bar = document.createElement('div');
  bar.setAttribute('style', 'position:fixed; left:8px; bottom:8px; z-index:9999; display:flex; flex-wrap:wrap; gap:4px; max-width:calc(100vw - 16px); padding:6px; background:var(--panel); border:1px solid var(--line); border-radius:6px; font:12px var(--sans);');
  bar.innerHTML = '<b style="align-self:center;color:var(--text-dim)">MOCKUP:</b>';
  const cases = [['Characters', () => openProfile('eve')], ['Switcher', () => { closeProfile(false); document.getElementById('profileSw').click(); }],
    ['Add character', () => { openProfile('eve'); ch.ask = 'add'; renderEveTab(); }], ['EVE returns: Mk Foxtrot', () => { openProfile('eve'); mkReturn(F); }],
    ['Remove Mk Alpha', () => { openProfile('eve'); ch.rm = A; renderEveTab(); }], ['No characters yet', () => mkSeed(true).then(() => openProfile('eve'))], ['Mk Bravo ended elsewhere', () => { mkDead.add(B); for(const c of chList()) c.chk = 0; chIdxSave(); closeProfile(false); openProfile('eve'); }], ['Reset', () => mkSeed(false).then(() => openProfile('eve'))]];
  for(const [n, f] of cases){ const x = document.createElement('button'); x.type = 'button'; x.textContent = n; x.className = 'mk-case'; x.style.cssText = 'padding:4px 8px; min-height:0;'; x.onclick = f; bar.appendChild(x); }
  document.body.appendChild(bar);
})();
