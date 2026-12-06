// Mockup runtime (delivery 1, J-space fixes; from the system dossier mockup's mock_sd.js, + ESI's /killmails/ for the kills line): made-up kills in one wormhole system, answered as zKillboard's API answers (each item the whole killmail plus zkb, 200 a page,
// newest first), its stats, and the ESI names, types, groups, systems and groups' facts the page asks for. No network; storage in memory, with a
// made-up Wormholes chain (exit, home, the target hole, one more) already on the map.
(() => {
  const MK = window.__MK = __MKDATA__;
  const now = Date.now(), memStore = (seed) => { const m = new Map(Object.entries(seed || {})); return {getItem: (k) => m.has(k) ? m.get(k) : null, setItem: (k, v) => { m.set(k, String(v)); }, removeItem: (k) => { m.delete(k); }, clear: () => m.clear(), key: (i) => [...m.keys()][i] || null, get length(){ return m.size; }}; };
  const chain = {v: 1, sys: {}, links: [], pos: {}};
  [MK.exit, MK.home, MK.target, MK.side].forEach((id, i) => { chain.sys[String(id)] = {cls: null, statics: '', who: '', notes: '', t: now - 9e5 + i, u: now, src: 'you'}; });
  [[MK.exit, MK.home], [MK.home, MK.target], [MK.home, MK.side]].forEach(([a, b]) => chain.links.push({a, b, t: now, u: now, seen: now, sig: '', type: '', life: '', mass: '', size: ''}));
  try{ Object.defineProperty(window, 'localStorage', {value: memStore({tvWhChain: JSON.stringify(chain), tvWhMarks: JSON.stringify({[MK.home]: {st: 'home'}})}), configurable: true});
       Object.defineProperty(window, 'sessionStorage', {value: memStore(), configurable: true}); }catch(e){ }
  try{ Object.defineProperty(window, 'indexedDB', {value: undefined, configurable: true}); }catch(e){ }
  const iso = (ago) => new Date(now - ago * 1000).toISOString().replace(/\.\d+Z$/, 'Z');
  const ty = (n) => Number(Object.keys(MK.types).find(id => MK.types[id][0] === n));
  const org = (cid) => { const o = MK.orgs[cid]; return o && o[3] ? {corporation_id: Number(cid), alliance_id: o[3]} : {corporation_id: Number(cid)}; };
  const ISK = {Loki: 900e6, Proteus: 850e6, Legion: 800e6, Tengu: 820e6, Gila: 420e6, Stratios: 300e6, Astero: 90e6, Heron: 4e6, Procurer: 35e6, Retriever: 40e6,
    Guardian: 260e6, Sabre: 70e6, Hecate: 60e6, Muninn: 290e6, Scimitar: 270e6, Capsule: 1e4, 'Vexor Navy Issue': 160e6, Cynabal: 330e6, Astrahus: 2.4e9};
  const KL = []; let vi = 0;
  for(const [ago, sys, att, vic, gap] of MK.ops){
    vic.forEach(([pil, corp, hull], i) => {
      vi++;
      const a = att.map(([cid, h], j) => Object.assign({character_id: cid}, org(MK.pilots[cid][1]), {ship_type_id: ty(h), weapon_type_id: ty(h), final_blow: j === vi % att.length, damage_done: 900 + j * 40, security_status: -2}));
      const v = Object.assign(pil ? {character_id: pil} : {}, org(corp), {ship_type_id: ty(hull), damage_taken: 9000, items: []});
      const t = ago - i * gap * 60;
      KL.push({killmail_id: 0, killmail_time: iso(t), solar_system_id: sys, victim: v, attackers: a, _isk: ISK[hull] || 50e6});
      if(pil && hull !== 'Astrahus' && vi % 3 !== 0) KL.push({killmail_id: 0, killmail_time: iso(t - 30), solar_system_id: sys, victim: Object.assign({}, v, {ship_type_id: ty('Capsule')}), attackers: a.slice(0, 3), _isk: 1e4});
    });
  }
  KL.sort((a, b) => Date.parse(b.killmail_time) - Date.parse(a.killmail_time));
  KL.forEach((k, i) => { k.killmail_id = 132000000 - i; k.zkb = {locationID: 40000000, hash: k.killmail_id.toString(16).padStart(40, '0'), fittedValue: k._isk * 0.6, droppedValue: k._isk * 0.3, destroyedValue: k._isk * 0.7, totalValue: k._isk, points: 1, npc: false, solo: k.attackers.length === 1, awox: false, labels: ['pvp']}; delete k._isk; });
  MK.KL = KL;
  const nameOf = (id) => MK.pilots[id] ? MK.pilots[id][0] : MK.orgs[id] ? MK.orgs[id][1] : null;
  const json = (o, status = 200) => new Response(JSON.stringify(o), {status, headers: {'content-type': 'application/json'}});
  const sysName = (id) => id >= 31000000 && id < 32000000 && typeof whName === 'function' ? whName(id) : id === MK.exit ? MK.ename : null;
  window.fetch = async (input, init) => {
    const url = typeof input === 'string' ? input : input.url, raw = init && init.body, body = typeof raw === 'string' ? (() => { try{ return JSON.parse(raw); }catch(e){ return null; } })() : null;
    let m;
    if(/esi\.evetech\.net/.test(url)){
      if(/\/universe\/names\//.test(url)) return json((body || []).map(id => sysName(id) ? {id, name: sysName(id), category: 'solar_system'} : MK.orgs[id] ? {id, name: MK.orgs[id][1], category: MK.orgs[id][0]} : MK.pilots[id] ? {id, name: MK.pilots[id][0], category: 'character'} : MK.types[id] ? {id, name: MK.types[id][0], category: 'inventory_type'} : {id, name: `Mk ${id}`, category: 'character'}));
      if(/\/universe\/ids\//.test(url)){
        const out = {};
        for(const n of body || []){ const l = String(n).toLowerCase();
          for(const [id, o] of Object.entries(MK.orgs)) if(o[1].toLowerCase() === l){ const key = o[0] === 'alliance' ? 'alliances' : 'corporations'; (out[key] = out[key] || []).push({id: Number(id), name: o[1]}); }
          for(const [id, p] of Object.entries(MK.pilots)) if(p[0].toLowerCase() === l) (out.characters = out.characters || []).push({id: Number(id), name: p[0]}); }
        return json(out);
      }
      if(/\/characters\/affiliation\//.test(url)) return json((body || []).map(id => Object.assign({character_id: id}, MK.pilots[id] ? org(MK.pilots[id][1]) : {corporation_id: 98340001})));
      if((m = /\/alliances\/(\d+)\/corporations\/?(\?|$)/.exec(url))) return json(Object.keys(MK.orgs).filter(id => MK.orgs[id][3] === Number(m[1])).map(Number));
      if((m = /\/corporations\/(\d+)\/?(\?|$)/.exec(url))){ const o = MK.orgs[m[1]]; return o ? json(Object.assign({name: o[1], ticker: o[2], member_count: 12 + Number(m[1]) % 40, date_founded: '2021-04-12T10:00:00Z'}, o[3] ? {alliance_id: o[3]} : {})) : json({error: 'not found'}, 404); }
      if((m = /\/alliances\/(\d+)\/?(\?|$)/.exec(url))){ const o = MK.orgs[m[1]]; return o ? json({name: o[1], ticker: o[2], date_founded: '2022-08-03T10:00:00Z'}) : json({error: 'not found'}, 404); }
      if((m = /\/characters\/(\d+)\/?(\?|$)/.exec(url))){ const p = MK.pilots[m[1]]; return p ? json(Object.assign({name: p[0], birthday: '2018-03-01T00:00:00Z', security_status: -1}, org(p[1]))) : json({error: 'not found'}, 404); }
      if((m = /\/universe\/systems\/(\d+)\/?(\?|$)/.exec(url))) return json({system_id: Number(m[1]), name: sysName(Number(m[1])) || 'N' + m[1], security_status: Number(m[1]) >= 31000000 ? -0.99 : 0.5});
      if((m = /\/universe\/types\/(\d+)\/?(\?|$)/.exec(url))){ const t = MK.types[m[1]]; return t ? json({type_id: Number(m[1]), name: t[0], group_id: t[1], published: true, dogma_attributes: [], dogma_effects: []}) : json({error: 'not found'}, 404); }
      if((m = /\/universe\/groups\/(\d+)\/?(\?|$)/.exec(url))){ const g = MK.groups[m[1]]; return g ? json({group_id: Number(m[1]), name: g, category_id: Number(m[1]) === 1657 ? 65 : 6, published: true, types: []}) : json({error: 'not found'}, 404); }
      if((m = /\/killmails\/(\d+)\/[0-9a-f]+\//.exec(url))){ const k = MK.KL.find(x => x.killmail_id === Number(m[1])); if(!k) return json({error: 'not found'}, 404); const o = Object.assign({}, k); delete o.zkb; return json(o); }
      if(/\/status\//.test(url)) return json({players: 1, server_version: '1', start_time: new Date(now - 86400e3).toISOString()});
      return json({error: 'not in the mockup'}, 404);
    }
    if(/zkillboard\.com/.test(url)){
      const page = Number((/\/page\/(\d+)\//.exec(url) || [])[1] || 1), slice = (l) => l.slice((page - 1) * 200, page * 200);
      if(/\/stats\/solarSystemID\//.test(url)) return json({type: 'solarSystemID', id: MK.target, shipsDestroyed: 1864, shipsLost: 0, iskDestroyed: 3.1e11, dangerRatio: 64, gangRatio: 91, avgGangSize: 4.6});
      if((m = /\/stats\/(allianceID|corporationID)\/(\d+)\//.exec(url))) return json({type: m[1], id: Number(m[2]), shipsDestroyed: 640, shipsLost: 210, iskDestroyed: 9.1e10, dangerRatio: 70, gangRatio: 85, avgGangSize: 4.1});
      if((m = /\/kills\/systemID\/(\d+)\//.exec(url))) return json(slice(KL.filter(k => k.solar_system_id === Number(m[1]))));
      const mine = (km, kind, id) => km.attackers.some(a => (kind === 'allianceID' ? a.alliance_id : a.corporation_id) === id);
      const lost = (km, kind, id) => (kind === 'allianceID' ? km.victim.alliance_id : km.victim.corporation_id) === id;
      if((m = /\/kills\/(allianceID|corporationID)\/(\d+)\//.exec(url))) return json(slice(KL.filter(k => mine(k, m[1], Number(m[2])))));
      if((m = /\/losses\/(allianceID|corporationID)\/(\d+)\//.exec(url))) return json(slice(KL.filter(k => lost(k, m[1], Number(m[2])))));
      return json([]);
    }
    throw new TypeError('the mockup makes no requests');
  };
})();
