// system_dossier_check.py's stand-in (build queue 112; from the approved mockup's mock.js, roadmap/system-dossier-mockup-2/): made-up kills answered as
// zKillboard and ESI answer them, no network, storage in memory, a made-up chain on the Wormholes map. __SDDATA__ is sd_data.py's. Every pilot and group is invented.
(() => {
  const MK = window.__MK = __SDDATA__; MK.calls = [];
  const now = Date.now(), memStore = (seed) => { const m = new Map(Object.entries(seed || {})); return {getItem: (k) => m.has(k) ? m.get(k) : null, setItem: (k, v) => { m.set(k, String(v)); }, removeItem: (k) => { m.delete(k); }, clear: () => m.clear(), key: (i) => [...m.keys()][i] || null, get length(){ return m.size; }}; };
  const chain = {v: 1, sys: {}, links: [], pos: {}};
  [MK.exit, MK.home, MK.target, MK.side].forEach((id, i) => { chain.sys[String(id)] = {cls: null, statics: '', who: '', notes: '', t: now - 9e5 + i, u: now, src: 'you'}; });
  [[MK.exit, MK.home], [MK.home, MK.target], [MK.home, MK.side]].forEach(([a, b]) => chain.links.push({a, b, t: now, u: now, seen: now, sig: '', type: '', life: '', mass: '', size: ''}));
  try{ Object.defineProperty(window, 'localStorage', {value: memStore({tvWhChain: JSON.stringify(chain), tvWhMarks: JSON.stringify({v: 1, sys: {[MK.home]: {st: "home"}}})}), configurable: true});
       Object.defineProperty(window, 'sessionStorage', {value: memStore(), configurable: true}); }catch(e){ }
  try{ Object.defineProperty(window, 'indexedDB', {value: undefined, configurable: true}); }catch(e){ }
  const iso = (ago) => new Date(now - ago * 1000).toISOString().replace(/\.\d+Z$/, 'Z');
  const ty = (n) => Number(Object.keys(MK.types).find(id => MK.types[id][0] === n));
  const org = (cid) => { const o = MK.orgs[cid]; return o && o[3] ? {corporation_id: Number(cid), alliance_id: o[3]} : {corporation_id: Number(cid)}; };
  const ISK = {Loki: 900e6, Proteus: 850e6, Legion: 800e6, Tengu: 820e6, Gila: 420e6, Stratios: 300e6, Astero: 90e6, Heron: 4e6, Procurer: 35e6, Retriever: 40e6, Guardian: 260e6, Sabre: 70e6, Hecate: 60e6, Muninn: 290e6,
    Scimitar: 270e6, Capsule: 1e4, 'Vexor Navy Issue': 160e6, Cynabal: 330e6, Astrahus: 2.4e9, Ibis: 1e4, Nereus: 2e6, Vexor: 22e6, Rifter: 2e6, Drake: 75e6};
  const KL = []; let vi = 0;
  for(const [ago, sys, att, vic, gap, fl] of MK.ops) vic.forEach(([pil, corp, hull], i) => {
    vi++;
    const a = att.map(([cid, h], j) => Object.assign(cid ? Object.assign({character_id: cid}, org(MK.pilots[cid][1])) : {faction_id: 500005}, {ship_type_id: ty(h), weapon_type_id: ty(h), final_blow: j === vi % att.length, damage_done: 900 + j * 40, security_status: -2}));
    const v = Object.assign(pil ? {character_id: pil} : {}, org(corp), {ship_type_id: ty(hull), damage_taken: 9000, items: []}), t = ago - i * gap * 60;
    KL.push({killmail_time: iso(t), solar_system_id: sys, victim: v, attackers: a, _l: [hull === 'Astrahus' ? 'cat:65' : 'cat:6', fl === 'npc' ? 'npc' : fl && vi % 3 === 0 ? 'padding' : 'pvp'], _isk: ISK[hull] || 5e7});
    if(pil && !fl && vi % 3 !== 0) KL.push({killmail_time: iso(t - 30), solar_system_id: sys, victim: Object.assign({}, v, {ship_type_id: ty('Capsule')}), attackers: a.slice(0, 3), _l: ['cat:6', 'pvp'], _isk: 1e4});
  });
  KL.sort((a, b) => Date.parse(b.killmail_time) - Date.parse(a.killmail_time));
  KL.forEach((k, i) => { k.killmail_id = 132000000 - i; k.zkb = {locationID: 4e7, hash: k.killmail_id.toString(16).padStart(40, '0'), totalValue: k._isk, points: 1, npc: k._l.includes('npc'), solo: k.attackers.length === 1, awox: false, labels: k._l}; if(k._l.includes('npc') && i % 3 === 0) delete k.zkb.npc; delete k._isk; delete k._l; });
  MK.KL = KL;
  // two more systems, made on demand: a 3,000-kill battle over 4 hours (two invented sides of 600), and a trade hub's steady trickle
  MK.hubB = 30000144; const big = {}, BT = Object.keys(MK.types).map(Number).filter(t => ![670, 35832, 601, 30201, 30189].includes(t)), SH = (r) => BT[Math.floor(r * r * BT.length)];
  MK.bigKills = (sys) => { if(big[sys]) return big[sys]; let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647, out = [], hub = sys === MK.exit || sys === MK.hubB, N = hub ? (sys === MK.hubB ? 3000 : 6000) : 3000, t0 = now - 5 * 864e5;
    for(let i = 0; i < N; i++){ const s = i % 2, A = hub ? 3 : 40, st = Math.floor(rnd() * 600), at = [], pid = (z, n) => hub ? 97000000 + Math.floor(rnd() * 90000) : 96000000 + z * 10000 + n;
      for(let j = 0; j < A; j++) at.push({character_id: pid(s, (st + j) % 600), ...(hub ? {corporation_id: 98500001 + Math.floor(rnd() * rnd() * 140)} : {corporation_id: s ? 98330001 : 98310001, alliance_id: s ? 99330001 : 99310001}), ship_type_id: SH(((st + j) % 600 * 7919 % 600) / 600), weapon_type_id: 1, damage_done: 9, final_blow: !j, security_status: 0});
      const t = hub ? now - i * 432e3 : t0 + 144e5 - i * 144e5 / N;
      out.push({killmail_id: 131000000 - i, killmail_time: new Date(t).toISOString().replace(/\.\d+Z$/, 'Z'), solar_system_id: sys, victim: {character_id: pid(1 - s, Math.floor(rnd() * 600)), corporation_id: s ? 98310001 : 98330001, alliance_id: s ? 99310001 : 99330001, ship_type_id: SH(rnd()), damage_taken: 1, items: []}, attackers: at, zkb: {hash: 'x' + i, totalValue: 2e8, npc: false, labels: ['cat:6', 'pvp']}}); }
    if(sys === MK.hubB) for(let i = 850; i < 1050; i++){ const a = out[i].attackers; for(let j = 0; j < 10; j++) a[j] = {character_id: 95900000 + (i * 7 + j * 13) % 60, corporation_id: 98320001, ship_type_id: a[0].ship_type_id, weapon_type_id: 1, damage_done: 9, final_blow: j === 0}; a.length = 10; }   // 112 part 2: a 200-kill fight by one crew of 60, in steady traffic
    return big[sys] = out; };
  // 112 part 2: zKillboard's battle report, as its RelatedReport.php / Related.php keep it (summary.team*.kills, each killmail in zKillboard's own form:
  // involved with the victim first, the time as a stored date). MK.rep: 'false' (not ready: a giant's answer, the default) or 'whole'
  MK.rep = 'false';
  const toZ = (k) => ({killID: k.killmail_id, dttm: {$date: {$numberLong: String(Date.parse(k.killmail_time))}}, system: {solarSystemID: k.solar_system_id, security: -1},
    involved: [{characterID: k.victim.character_id, corporationID: k.victim.corporation_id, allianceID: k.victim.alliance_id, shipTypeID: k.victim.ship_type_id, isVictim: true},
      ...k.attackers.map(a => ({characterID: a.character_id, corporationID: a.corporation_id, allianceID: a.alliance_id, shipTypeID: a.ship_type_id, isVictim: false, ...(a.final_blow ? {finalBlow: true} : {})}))],
    zkb: {hash: k.zkb.hash, totalValue: k.zkb.totalValue, points: 1}, npc: !!k.zkb.npc, labels: k.zkb.labels || []});
  MK.report = (sys, stamp) => {
    if(MK.rep !== 'whole') return {complete: false};
    const H = Date.UTC(+stamp.slice(0, 4), +stamp.slice(4, 6) - 1, +stamp.slice(6, 8), +stamp.slice(8, 10)), lo = H - 36e5, hi = H + 72e5;
    const all = sys === MK.side || sys === MK.exit || sys === MK.hubB ? MK.bigKills(sys) : KL.filter(k => k.solar_system_id === sys), A = {}, B = {};
    for(const k of all){ const t = Date.parse(k.killmail_time); if(t >= lo && t < hi) (k.victim.alliance_id === 99310001 ? A : B)[k.killmail_id] = toZ(k); }
    return {summary: {teamA: {list: [], kills: A, totals: {}, entities: {}}, teamB: {list: [], kills: B, totals: {}, entities: {}}, excluded: []}, systemID: sys, complete: true}; };
  const json = (o, status = 200) => new Response(JSON.stringify(o), {status, headers: {'content-type': 'application/json'}});
  const sysName = (id) => id >= 31000000 && id < 32000000 && typeof whName === 'function' ? whName(id) : id === MK.exit ? MK.ename : (typeof IT_EXAMPLE !== 'undefined' && IT_EXAMPLE.sys && IT_EXAMPLE.sys[id]) || (id >= 30000000 && id < 31000000 ? `Mksys ${id}` : null);
  window.fetch = async (input, init) => {
    const url = typeof input === 'string' ? input : input.url, raw = init && init.body, body = typeof raw === 'string' ? (() => { try{ return JSON.parse(raw); }catch(e){ return null; } })() : null; let m;
    if(/esi\.evetech\.net/.test(url)){
      if((m = /\/killmails\/(\d+)\//.exec(url))){ const k = KL.find(x => x.killmail_id === Number(m[1])); if(!k) return json({error: 'x'}, 404); const {zkb, ...km} = k; return json(km); }
      if(/\/universe\/names\//.test(url)) return json((body || []).map(id => sysName(id) ? {id, name: sysName(id), category: 'solar_system'} : MK.orgs[id] ? {id, name: MK.orgs[id][1], category: MK.orgs[id][0]} : MK.pilots[id] ? {id, name: MK.pilots[id][0], category: 'character'} : MK.types[id] ? {id, name: MK.types[id][0], category: 'inventory_type'} : {id, name: `Mk ${id}`, category: 'character'}));
      if(/\/universe\/ids\//.test(url)){ const out = {}; for(const n of body || []){ const l = String(n).toLowerCase(); for(const [id, o] of Object.entries(MK.orgs)) if(o[1].toLowerCase() === l){ const key = o[0] === 'alliance' ? 'alliances' : 'corporations'; (out[key] = out[key] || []).push({id: Number(id), name: o[1]}); } for(const [id, p] of Object.entries(MK.pilots)) if(p[0].toLowerCase() === l) (out.characters = out.characters || []).push({id: Number(id), name: p[0]}); } return json(out); }
      if(/\/characters\/affiliation\//.test(url)) return json((body || []).map(id => Object.assign({character_id: id}, MK.pilots[id] ? org(MK.pilots[id][1]) : {corporation_id: 98340001})));
      if((m = /\/alliances\/(\d+)\/corporations\/?(\?|$)/.exec(url))) return json(Object.keys(MK.orgs).filter(id => MK.orgs[id][3] === Number(m[1])).map(Number));
      if((m = /\/corporations\/(\d+)\/?(\?|$)/.exec(url))){ const o = MK.orgs[m[1]]; return o ? json(Object.assign({name: o[1], ticker: o[2], member_count: 12 + Number(m[1]) % 40, date_founded: '2021-04-12T10:00:00Z'}, o[3] ? {alliance_id: o[3]} : {})) : json({error: 'x'}, 404); }
      if((m = /\/alliances\/(\d+)\/?(\?|$)/.exec(url))){ const o = MK.orgs[m[1]]; return o ? json({name: o[1], ticker: o[2], date_founded: '2022-08-03T10:00:00Z'}) : json({error: 'x'}, 404); }
      if((m = /\/characters\/(\d+)\/?(\?|$)/.exec(url))){ const p = MK.pilots[m[1]]; return p ? json(Object.assign({name: p[0], birthday: '2018-03-01T00:00:00Z', security_status: -1}, org(p[1]))) : json({error: 'x'}, 404); }
      if((m = /\/universe\/systems\/(\d+)\/?(\?|$)/.exec(url))) return json({system_id: Number(m[1]), name: sysName(Number(m[1])) || 'N' + m[1], security_status: Number(m[1]) >= 31000000 ? -0.99 : 0.5});
      if((m = /\/universe\/types\/(\d+)\/?(\?|$)/.exec(url))){ const t = MK.types[m[1]]; return t ? json({type_id: Number(m[1]), name: t[0], group_id: t[1], published: true, dogma_attributes: [], dogma_effects: []}) : json({error: 'x'}, 404); }
      if((m = /\/universe\/groups\/(\d+)\/?(\?|$)/.exec(url))){ const g = MK.groups[m[1]]; return g ? json({group_id: Number(m[1]), name: g, category_id: Number(m[1]) === 1657 ? 65 : g.includes('Sleeper') ? 11 : 6, published: true, types: []}) : json({error: 'x'}, 404); }
      if(/\/universe\/system_kills\//.test(url)) return new Response(JSON.stringify([{system_id: MK.exit, ship_kills: 3, pod_kills: 1, npc_kills: 412}]), {status: 200, headers: {'content-type': 'application/json', expires: new Date(now + 36e5).toUTCString(), 'last-modified': new Date(now).toUTCString()}});
      if(/\/status\//.test(url)) return json({players: 1, server_version: '1', start_time: new Date(now - 864e5).toISOString()});
      return json({error: 'not in the mockup'}, 404);
    }
    if(/zkillboard\.com/.test(url)){
      MK.calls.push(url);
      const page = Number((/\/page\/(\d+)\//.exec(url) || [])[1] || 1), slice = (l) => l.slice((page - 1) * 200, page * 200), past = Number((/\/pastSeconds\/(\d+)\//.exec(url) || [])[1] || 0), inP = (k) => !past || now - Date.parse(k.killmail_time) <= past * 1000;
      if((m = /\/stats\/(allianceID|corporationID)\/(\d+)\//.exec(url))) return json({type: m[1], id: Number(m[2]), shipsDestroyed: 640, shipsLost: 210, iskDestroyed: 9.1e10, dangerRatio: 70, gangRatio: 85, avgGangSize: 4.1});
      if((m = /\/related\/(\d+)\/(\d{12})\//.exec(url))) return json(MK.report(Number(m[1]), m[2]));
      if((m = /\/kills\/systemID\/(\d+)\//.exec(url))) return json(slice(Number(m[1]) === MK.side || Number(m[1]) === MK.exit || Number(m[1]) === MK.hubB ? MK.bigKills(Number(m[1])).filter(inP) : KL.filter(k => k.solar_system_id === Number(m[1]) && inP(k))));
      const of = (o, kind) => kind === 'allianceID' ? o.alliance_id : o.corporation_id;
      if((m = /\/(kills|losses)\/(allianceID|corporationID)\/(\d+)\//.exec(url)) && MK.grpBattle){ const L = [...KL, ...MK.bigKills(MK.side)].sort((a, b) => Date.parse(b.killmail_time) - Date.parse(a.killmail_time));   // 112 part 2: the battle in the groups' lists
        return json(slice(L.filter(k => inP(k) && (m[1] === 'kills' ? k.attackers.some(a => of(a, m[2]) === Number(m[3])) : of(k.victim, m[2]) === Number(m[3]))))); }
      if((m = /\/(kills|losses)\/(allianceID|corporationID)\/(\d+)\//.exec(url))) return json(slice(KL.filter(k => inP(k) && (m[1] === 'kills' ? k.attackers.some(a => of(a, m[2]) === Number(m[3])) : of(k.victim, m[2]) === Number(m[3])))));
      return json([]);
    }
    throw new TypeError('the stand-in makes no other requests');
  };
})();
