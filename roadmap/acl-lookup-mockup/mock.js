// Access list Add preview mockup: a made-up shared map ("Mk Home chain", you its Admin) with made-up members ("Mk …"), corporations and
// alliances; ESI's answers stood in (no network). The bar at the bottom left (mockup only) fills the Add field for each case.
(function(){
  const MID = 'a'.repeat(64), ME = 91000001;
  const C = {ind: 98000001, fl: 98000002, twin: 98000003}, A = {co: 99000001, ln: 99000002};
  const ORG = {['corporation:' + C.ind]: {name: 'Mk Industries', ticker: 'MKIND'}, ['corporation:' + C.fl]: {name: 'Mk Frontier Logistics', ticker: 'MKFL'},
    ['corporation:' + C.twin]: {name: 'Mk Twin', ticker: 'TWIN'}, ['alliance:' + A.co]: {name: 'Mk Coalition', ticker: 'MKCO'},
    ['alliance:' + A.ln]: {name: 'Mk Long Name Alliance of Wanderers', ticker: 'MKLN'}};
  const CORP_ALLY = {[C.ind]: A.co, [C.fl]: 0, [C.twin]: A.ln};
  const CH = {91000001: ['Mk Admin', C.ind], 91000002: ['Mk Alpha', C.ind], 91000003: ['Mk Bravo', C.ind], 91000004: ['Mk Charlie', C.fl],
    91000005: ['Mk Delta', C.twin], 91000006: ['Mk Echo', C.fl], 91000007: ['Mk Rogue', C.twin], 91000020: ['Mk Scout', C.fl], 91000021: ['Mk Twin', C.ind]};
  const NAMES = {};   // what /universe/ids/ knows, by lower-case name
  for(const [id, [n]] of Object.entries(CH)) (NAMES[n.toLowerCase()] = NAMES[n.toLowerCase()] || []).push(['characters', +id, n]);
  for(const [k, o] of Object.entries(ORG)){ const [kind, id] = k.split(':'); (NAMES[o.name.toLowerCase()] = NAMES[o.name.toLowerCase()] || []).push([kind === 'alliance' ? 'alliances' : 'corporations', +id, o.name]); }
  const wait = (ms) => new Promise(r => setTimeout(r, ms));
  window.mkCalls = {ids: 0, aff: 0, corp: 0, org: 0};
  resolveNamesToIds = async (names) => { mkCalls.ids++; await wait(250); const out = {};
    for(const n of names) for(const [k, id, nm] of NAMES[String(n).toLowerCase()] || []) (out[k] = out[k] || []).push({id, name: nm});
    return out; };
  saAffiliation = async (ids) => { mkCalls.aff++; await wait(150); return ids.filter(id => CH[id]).map(id => ({character_id: id, corporation_id: CH[id][1], alliance_id: CORP_ALLY[CH[id][1]] || undefined})); };
  paAffEsi = async (path) => { mkCalls.corp++; await wait(100); const id = +path.split('/')[2]; return {name: (ORG['corporation:' + id] || {}).name, alliance_id: CORP_ALLY[id] || undefined}; };
  getOrg = async (kind, id) => { mkCalls.org++; await wait(50); const o = ORG[`${kind}:${id}`]; if(!o) throw new Error('404'); return o; };
  saIdsToNames = async (ids) => new Map(ids.map(i => [i, CH[i] ? CH[i][0] : (Object.entries(ORG).find(([k]) => +k.split(':')[1] === i) || [0, {name: 'Mk ' + i}])[1].name]));
  // the server, stood in: an access-list change comes straight back
  shSend = (m, msg) => { if(msg.t !== 'acl') return; const a = m.acl.filter(e => !(e.kind === msg.kind && e.id === msg.id)); if(msg.role) a.push({kind: msg.kind, id: msg.id, role: msg.role}); shAclSet(m, a); shPaintPops(); };
  switchTab('wh');
  const m = {id: MID, name: 'Mk Home chain', role: 'admin', conn: 'live', who: [{id: ME, name: 'Mk Admin'}, {id: 91000002, name: 'Mk Alpha'}], here: [], acl: [], pend: []};
  sh.maps[MID] = m; sh.front = MID;
  shAclSet(m, [{kind: 'char', id: ME, role: 'admin'}, {kind: 'char', id: 91000002, role: 'manager'}, {kind: 'char', id: 91000003, role: 'member'},
    {kind: 'char', id: 91000004, role: 'member'}, {kind: 'char', id: 91000005, role: 'member'}, {kind: 'char', id: 91000006, role: 'viewer'},
    {kind: 'char', id: 91000007, role: 'blocked'}, {kind: 'corp', id: C.ind, role: 'member'}, {kind: 'alliance', id: A.co, role: 'viewer'}]);
  shPaintTop();
  const b = whS.el.querySelector('.wh-whob'); if(b) b.click();
  // the mockup's own bar: each case typed into the Add field
  const bar = document.createElement('div');
  bar.setAttribute('style', 'position:fixed; left:8px; bottom:8px; z-index:9999; display:flex; flex-wrap:wrap; gap:4px; max-width:calc(100vw - 16px); padding:6px; background:var(--panel); border:1px solid var(--line); border-radius:6px; font:12px var(--sans);');
  bar.innerHTML = '<b style="align-self:center;color:var(--text-dim)">MOCKUP · type:</b>';
  for(const n of ['Mk Scout', 'Mk Twin', 'Mk Bravo', 'Mk Industries', 'Mk Nobody']){
    const x = document.createElement('button'); x.type = 'button'; x.textContent = n; x.className = 'mk-case'; x.style.cssText = 'padding:4px 8px; min-height:0;';
    x.onclick = () => { if(!sh.addOpen) whS.el.querySelector('[data-sh="addm"]').click(); const i = whS.el.querySelector('[data-sh-add]'); i.value = n; i.dispatchEvent(new Event('input', {bubbles: true})); i.focus(); };
    bar.appendChild(x);
  }
  document.body.appendChild(bar);
  window.mkMap = m;
})();
