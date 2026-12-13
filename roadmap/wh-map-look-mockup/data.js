// Wormholes map look mockup data: CCP's own system names, a made-up chain. No players anywhere.
window.mkReady = (async function(){
  // system names from ESI aren't reachable here: the few k-space systems the mockup shows, by CCP's ids (security checked below)
  const KN = {30002187: 'Amarr', 30002813: 'Tama', 30001161: 'HED-GP', 30002659: 'Dodixie'}, byLower = new Map(), byId = new Map();
  for(const [id, n] of Object.entries(KN)){ byLower.set(n.toLowerCase(), Number(id)); byId.set(Number(id), n); }
  it.names = {byLower, byId, list: [...byLower.keys()], heads: new Map()};
  const T = whTable(), pick = (cls, eff, skip = 0) => { for(const id of T.at.keys()){ if(whClsData(id) === cls && (eff === undefined || whEff(id) === eff) && /^J\d{6}$/.test(whName(id)) && !(skip-- > 0)) return id; } return null; };
  const kid = (name) => it.names.byLower.get(name.toLowerCase());
  const S = {
    home: pick('c4', ''), c2: pick('c2', ''), c3w: pick('c3', 'Wolf-Rayet'), c5p: pick('c5', 'Pulsar'), c6b: pick('c6', 'Black Hole'),
    c13: pick('c13'), c1: pick('c1', 'Red Giant'), c2b: pick('c2', 'Magnetar'),
    hs: kid('Amarr'), ls: kid('Tama'), ns: kid('HED-GP'), khome: kid('Dodixie'), th: pick('th')
  };
  switchTab('wh');
  const t = Date.now(), H = 3600e3;
  for(const id of Object.values(S)) if(id) whAddSys(id, t);
  const L = [
    ['home', 'c2', {size: 'large', life: 'lt16h', lt: t - 2 * H}],
    ['home', 'c5p', {size: 'xl', mass: 'reduced'}, t - 3 * H],   // default from its type (H296 at home's end)
    ['home', 'c13', {size: 'small', life: 'lt4h5', lt: t - 0.5 * H}],
    ['c2', 'hs', {size: 'medium'}, t - 6 * H],   // default from its type (B274 at the C2's end)
    ['c2', 'c3w', {size: 'large', mass: 'critical'}],
    ['c3w', 'ls', {size: 'large'}, t - 2 * H],   // default from the two classes (every C3-lowsec hole lives 24 h)
    ['c3w', 'ns', {size: 'large'}, t - 30 * H],
    ['c5p', 'c6b', {size: 'xl', life: 'lt2d', lt: t - 1 * H}],
    ['c2', 'c1', {size: 'medium', mass: 'reduced'}],
    ['c1', 'c2b', {size: 'medium', life: 'lt1h', lt: t - 2.5 * H}],   // past its time
    ['hs', 'th', {size: 'xl', dr: false}],
    ['c5p', 'c2b', {size: 'large', dr: true}],
  ];
  for(const [a, b, p, t0] of L) if(S[a] && S[b]) Object.assign(whAddLink(S[a], S[b], t0 || t), p);
  const e = (a, b, sa, ta, sb, tb) => { const l = whLinkOf(S[a], S[b]); if(!l) return; if(sa) whEndSet(l, S[a], sa, ta); if(sb) whEndSet(l, S[b], sb, tb); };
  e('home', 'c2', 'QRT-482', '', 'KLM-913', 'K162'); e('home', 'c5p', 'BNV-330', 'H296', 'WEX-118', 'K162'); e('c2', 'hs', 'ZZA-601', 'B274', '', '');
  whS.mk[S.home] = {st: 'home', tag: 'HOME', lock: true}; whS.mk[S.c5p] = {st: 'danger', tag: 'HICS'}; whS.mk[S.c6b] = {st: 'target'};
  whS.mk[S.c3w] = {st: 'looking'}; whS.mk[S.khome] = {st: 'friendly', tag: 'STAGE', lock: true}; whS.mk[S.c13] = {st: 'warning'};
  whS.st.pos[S.khome] = [-260, 260];
  whMkSave(); whSave(); whEndSave();
  whS.last = S.c3w;   // you are here
  window.shPilotsAt = (id) => id === S.home ? [{on: true}, {on: true}, {on: true}] : id === S.c3w ? [{on: true}] : [];
  whS.drawKey = ''; whPaint(true); whFit(); whPaint(true);
  window.mkSys = S; console.log('sec', ['hs','ls','ns','khome'].map(k => whSecTxt(S[k])).join(' | '), JSON.stringify(Object.fromEntries(Object.entries(S).map(([k, v]) => [k, v && whName(v)]))));
  return S;
})();
