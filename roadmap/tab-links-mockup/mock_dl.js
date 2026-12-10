// Mockup runtime (adapted from the system dossier mockup's mock_sd.js): made-up kills answered as zKillboard's API answers (whole killmails
// plus zkb, 200 a page, newest first) for corporations, alliances and pilots, ESI's killmails, names, types, groups, systems and groups' facts.
// No network; storage in memory.
(() => {
  const MK = window.__MK = __MKDATA__;
  const now = Date.now(), memStore = () => { const m = new Map(); return {getItem: (k) => m.has(k) ? m.get(k) : null, setItem: (k, v) => { m.set(k, String(v)); }, removeItem: (k) => { m.delete(k); }, clear: () => m.clear(), key: (i) => [...m.keys()][i] || null, get length(){ return m.size; }}; };
  try{ Object.defineProperty(window, 'localStorage', {value: memStore(), configurable: true});
       Object.defineProperty(window, 'sessionStorage', {value: memStore(), configurable: true}); }catch(e){ }
  try{ Object.defineProperty(window, 'indexedDB', {value: undefined, configurable: true}); }catch(e){ }
  const iso = (ago) => new Date(now - ago * 1000).toISOString().replace(/\.\d+Z$/, 'Z');
  const ty = (n) => Number(Object.keys(MK.types).find(id => MK.types[id][0] === n));
  const org = (cid) => { const o = MK.orgs[cid]; return o && o[3] ? {corporation_id: Number(cid), alliance_id: o[3]} : {corporation_id: Number(cid)}; };
  const ISK = {Loki: 900e6, Proteus: 850e6, Legion: 800e6, Tengu: 820e6, Gila: 420e6, Stratios: 300e6, Astero: 90e6, Heron: 4e6, Procurer: 35e6, Retriever: 40e6,
    Guardian: 260e6, Sabre: 70e6, Hecate: 60e6, Capsule: 1e4, 'Vexor Navy Issue': 160e6, Cynabal: 330e6};
  const KL = []; let vi = 0;
  for(const [ago, sys, att, vic, gap] of MK.ops){
    vic.forEach(([pil, corp, hull], i) => {
      vi++;
      const a = att.map(([cid, h], j) => Object.assign({character_id: cid}, org(MK.pilots[cid][1]), {ship_type_id: ty(h), weapon_type_id: ty(h), final_blow: j === vi % att.length, damage_done: 900 + j * 40, security_status: -2}));
      const v = Object.assign({character_id: pil}, org(corp), {ship_type_id: ty(hull), damage_taken: 9000, items: [], position: {x: 0, y: 0, z: 0}});
      KL.push({killmail_id: 0, killmail_time: iso(ago - i * gap * 60), solar_system_id: sys, victim: v, attackers: a, _isk: ISK[hull] || 50e6});
    });
  }
  KL.sort((a, b) => Date.parse(b.killmail_time) - Date.parse(a.killmail_time));
  KL.forEach((k, i) => { k.killmail_id = 132000000 - i; k.zkb = {locationID: 40000000, hash: k.killmail_id.toString(16).padStart(40, '0'), fittedValue: k._isk * 0.6, droppedValue: k._isk * 0.3, destroyedValue: k._isk * 0.7, totalValue: k._isk, points: 1, npc: false, solo: k.attackers.length === 1, awox: false, labels: ['pvp']}; delete k._isk; });
  MK.KL = KL;
  const json = (o, status = 200) => new Response(JSON.stringify(o), {status, headers: {'content-type': 'application/json'}});
  const sysName = (id) => MK.sys[id] || null;
  window.fetch = async (input, init) => {
    const url = typeof input === 'string' ? input : input.url, raw = init && init.body, body = typeof raw === 'string' ? (() => { try{ return JSON.parse(raw); }catch(e){ return null; } })() : null;
    let m;
    if(/esi\.evetech\.net/.test(url)){
      if(/\/universe\/names\//.test(url)) return json((body || []).map(id => sysName(id) ? {id, name: sysName(id), category: 'solar_system'} : MK.orgs[id] ? {id, name: MK.orgs[id][1], category: MK.orgs[id][0]} : MK.pilots[id] ? {id, name: MK.pilots[id][0], category: 'character'} : MK.types[id] ? {id, name: MK.types[id][0], category: 'inventory_type'} : {id, name: `Mk ${id}`, category: 'character'}));
      if(/\/universe\/ids\//.test(url)){
        const out = {};
        for(const n of body || []){ const l = String(n).toLowerCase();
          for(const [id, o] of Object.entries(MK.orgs)) if(o[1].toLowerCase() === l){ const key = o[0] === 'alliance' ? 'alliances' : 'corporations'; (out[key] = out[key] || []).push({id: Number(id), name: o[1]}); }
          for(const [id, p] of Object.entries(MK.pilots)) if(p[0].toLowerCase() === l) (out.characters = out.characters || []).push({id: Number(id), name: p[0]});
          for(const [id, t] of Object.entries(MK.types)) if(t[0].toLowerCase() === l) (out.inventory_types = out.inventory_types || []).push({id: Number(id), name: t[0]}); }
        return json(out);
      }
      if((m = /\/killmails\/(\d+)\/([0-9a-f]+)\//.exec(url))){ const k = KL.find(x => x.killmail_id === Number(m[1])); if(!k) return json({error: 'not found'}, 404); const c = Object.assign({}, k); delete c.zkb; return json(c); }
      if(/\/characters\/affiliation\//.test(url)) return json((body || []).map(id => Object.assign({character_id: id}, MK.pilots[id] ? org(MK.pilots[id][1]) : {corporation_id: 98340001})));
      if((m = /\/alliances\/(\d+)\/corporations\/?(\?|$)/.exec(url))) return json(Object.keys(MK.orgs).filter(id => MK.orgs[id][3] === Number(m[1])).map(Number));
      if((m = /\/corporations\/(\d+)\/?(\?|$)/.exec(url))){ const o = MK.orgs[m[1]]; return o ? json(Object.assign({name: o[1], ticker: o[2], member_count: 12 + Number(m[1]) % 40, date_founded: '2021-04-12T10:00:00Z'}, o[3] ? {alliance_id: o[3]} : {})) : json({error: 'not found'}, 404); }
      if((m = /\/alliances\/(\d+)\/?(\?|$)/.exec(url))){ const o = MK.orgs[m[1]]; return o ? json({name: o[1], ticker: o[2], date_founded: '2022-08-03T10:00:00Z'}) : json({error: 'not found'}, 404); }
      if((m = /\/characters\/(\d+)\/?(\?|$)/.exec(url))){ const p = MK.pilots[m[1]]; return p ? json(Object.assign({name: p[0], birthday: '2018-03-01T00:00:00Z', security_status: -1}, org(p[1]))) : json({error: 'not found'}, 404); }
      if((m = /\/universe\/systems\/(\d+)\/?(\?|$)/.exec(url))) return json({system_id: Number(m[1]), name: sysName(Number(m[1])) || 'N' + m[1], security_status: 0.5});
      if((m = /\/universe\/types\/(\d+)\/?(\?|$)/.exec(url))){ const t = MK.types[m[1]]; return json(t ? {type_id: Number(m[1]), name: t[0], group_id: t[1], published: true, dogma_attributes: [], dogma_effects: []} : {type_id: Number(m[1]), name: `Mockup item ${m[1]}`, group_id: 1, published: true, dogma_attributes: [], dogma_effects: []}); }   // an item the made-up data doesn't name (a charge the page assumes)
      if((m = /\/universe\/groups\/(\d+)\/?(\?|$)/.exec(url))){ const g = MK.groups[m[1]]; return json({group_id: Number(m[1]), name: g || 'Mockup items', category_id: g ? 6 : 8, published: true, types: []}); }
      if(/\/status\//.test(url)) return json({players: 1, server_version: '1', start_time: new Date(now - 86400e3).toISOString()});
      return json({error: 'not in the mockup'}, 404);
    }
    if(/zkillboard\.com/.test(url)){
      const page = Number((/\/page\/(\d+)\//.exec(url) || [])[1] || 1), slice = (l) => l.slice((page - 1) * 200, page * 200);
      if((m = /\/stats\/(allianceID|corporationID|characterID)\/(\d+)\//.exec(url))) return json({type: m[1], id: Number(m[2]), shipsDestroyed: 640, shipsLost: 210, iskDestroyed: 9.1e10, dangerRatio: 70, gangRatio: 85, avgGangSize: 4.1});
      const key = {allianceID: 'alliance_id', corporationID: 'corporation_id', characterID: 'character_id'};
      const ship = (k) => { const s = /\/shipTypeID\/(\d+)\//.exec(url); return !s || k.victim.ship_type_id === Number(s[1]); };
      if((m = /\/kills\/(allianceID|corporationID|characterID)\/(\d+)\//.exec(url))) return json(slice(KL.filter(k => k.attackers.some(a => a[key[m[1]]] === Number(m[2])))));
      if((m = /\/losses\/(allianceID|corporationID|characterID)\/(\d+)\//.exec(url))) return json(slice(KL.filter(k => k.victim[key[m[1]]] === Number(m[2]) && ship(k))));
      if((m = /\/killID\/(\d+)\//.exec(url))) return json(KL.filter(k => k.killmail_id === Number(m[1])));
      return json([]);
    }
    throw new TypeError('the mockup makes no requests');
  };
})();
