// Mockup runtime: the real page fed one made-up alliance's zKillboard lists (each item the full killmail plus zkb, as zKillboard's API
// answers, 200 a page), its stats, ESI names, groups, types and systems. No network; storage in memory. Counts zKillboard requests
// (window.__MKC.zkb) for the mockup bar.
(() => {
  const MK = window.__MK = __MKDATA__;
  const C = window.__MKC = {zkb: 0, esiKm: 0};
  const memStore = () => { const m = new Map(); return {getItem: (k) => m.has(k) ? m.get(k) : null, setItem: (k, v) => { m.set(k, String(v)); }, removeItem: (k) => { m.delete(k); }, clear: () => m.clear(), key: (i) => [...m.keys()][i] ?? null, get length(){ return m.size; }}; };
  try{ Object.defineProperty(window, 'localStorage', {value: memStore(), configurable: true}); Object.defineProperty(window, 'sessionStorage', {value: memStore(), configurable: true}); }catch(e){ }
  try{ Object.defineProperty(window, 'indexedDB', {value: undefined, configurable: true}); }catch(e){ }
  const NOW = Date.now(), iso = (ago) => new Date(NOW - ago * 1000).toISOString().replace(/\.\d+Z$/, 'Z');
  const ty = (n) => Number(Object.keys(MK.types).find(id => MK.types[id][0] === n));
  const ALLY = MK.ally, orgOfPilot = (id) => { const c = MK.pilots[id][1]; return {corporation_id: c, alliance_id: MK.orgs[c][3]}; };
  const zkb = (id, isk, n) => ({locationID: 40000000 + id % 1000, hash: id.toString(16).padStart(40, '0'), fittedValue: isk * 0.6, droppedValue: isk * 0.3,
    destroyedValue: isk * 0.7, totalValue: isk, points: 1, npc: false, solo: n === 1, awox: false, labels: ['pvp']});
  const KL = [], LL = [];
  let vi = 0;
  for(const [ago, sys, kills, members, allies, vict] of MK.ops){
    for(let i = 0; i < kills; i++){
      vi++;
      const att = members.map(([cid, hull], j) => Object.assign({character_id: cid}, orgOfPilot(cid), {ship_type_id: ty(hull), weapon_type_id: ty(hull), final_blow: j === (vi % members.length), damage_done: 900 + j * 40}));
      for(let j = 0; j < allies; j++) att.push({character_id: 95400001 + j, corporation_id: 98400001, alliance_id: 99400001, ship_type_id: ty(['Ferox', 'Scimitar'][j % 2]), final_blow: false, damage_done: 300});
      const hauler = vict.includes('Badger');
      const v = hauler ? {character_id: 95500000 + vi % 40, corporation_id: 98500001} : {character_id: 95200000 + vi % 300, corporation_id: 98200001 + vi % 2, alliance_id: 99200001};
      Object.assign(v, {ship_type_id: ty(vict[vi % vict.length]), damage_taken: 9000, items: []});
      KL.push({killmail_id: 0, killmail_time: iso(ago + i * 240), solar_system_id: sys, victim: v, attackers: att, _isk: [8e6, 42e6, 96e6, 310e6, 21e6][vi % 5]});
      if(vi % 2 === 0 && !hauler) KL.push({killmail_id: 0, killmail_time: iso(ago + i * 240 - 40), solar_system_id: sys, victim: Object.assign({}, v, {ship_type_id: ty('Capsule')}), attackers: att.slice(0, Math.min(att.length, 6)), _isk: [2e4, 6e6, 45e6][vi % 3]});   // the pod after the ship
    }
  }
  KL.sort((a, b) => Date.parse(b.killmail_time) - Date.parse(a.killmail_time));
  KL.forEach((k, i) => { k.killmail_id = 131000000 - i; k.zkb = zkb(k.killmail_id, k._isk, k.attackers.length); delete k._isk; });
  let li = 0, oi = 0;
  for(const [ago, sys, kills, members, allies, vict, lost] of MK.ops){
    oi++;
    for(const ix of lost || []){
      const [pil, hull] = members[ix], id = 121000000 - li++, n = 3 + (li * 5) % 12, att = [];
      for(let j = 0; j < n; j++) att.push({character_id: 95200100 + (oi * 7 + j) % 300, corporation_id: 98200001 + j % 2, alliance_id: 99200001, ship_type_id: ty(['Sabre', 'Muninn', 'Cheetah', 'Hurricane', 'Ishtar'][j % 5]), final_blow: j === 0, damage_done: 1500});
      LL.push({killmail_id: id, killmail_time: iso(ago + 300 + ix * 60), solar_system_id: sys, victim: Object.assign({character_id: pil}, orgOfPilot(pil), {ship_type_id: ty(hull), damage_taken: 8000, items: []}),
        attackers: att, zkb: zkb(id, [55e6, 70e6, 120e6, 260e6][li % 4], n)});
      if(li % 2 === 0){ const pid = 120500000 - li; LL.push({killmail_id: pid, killmail_time: iso(ago + 300 + ix * 60 - 30), solar_system_id: sys, victim: Object.assign({character_id: pil}, orgOfPilot(pil), {ship_type_id: ty('Capsule'), damage_taken: 400, items: []}), attackers: att.slice(0, 3), zkb: zkb(pid, [2e4, 30e6][li % 2], 3)}); }
    }
  }
  LL.sort((a, b) => Date.parse(b.killmail_time) - Date.parse(a.killmail_time));
  MK.KL = KL; MK.LL = LL;
  const nameOf = (id) => {
    if(MK.pilots[id]) return MK.pilots[id][0];
    if(id >= 95200000 && id < 95300000) return `Mk Coalition ${id - 95200000}`;
    if(id >= 95400000 && id < 95500000) return `Mk Friend ${id - 95400000}`;
    if(id >= 95500000 && id < 95600000) return `Mk Hauler ${id - 95500000}`;
    return null;
  };
  const charOrg = (id) => MK.pilots[id] ? orgOfPilot(id) : id >= 95400000 && id < 95500000 ? {corporation_id: 98400001, alliance_id: 99400001} : id >= 95500000 ? {corporation_id: 98500001} : {corporation_id: 98200001, alliance_id: 99200001};
  const json = (o, status = 200) => new Response(JSON.stringify(o), {status, headers: {'content-type': 'application/json'}});
  const mine = (km, kind, id) => km.attackers.some(a => a.character_id && (kind === 'allianceID' ? a.alliance_id : a.corporation_id) === id);
  const lost = (km, kind, id) => (kind === 'allianceID' ? km.victim.alliance_id : km.victim.corporation_id) === id;
  window.fetch = async (input, init) => {
    const url = typeof input === 'string' ? input : input.url, raw = init && init.body, body = typeof raw === 'string' ? (() => { try{ return JSON.parse(raw); }catch(e){ return null; } })() : null;
    let m;
    if(/esi\.evetech\.net/.test(url)){
      if(/\/universe\/names\//.test(url)) return json((body || []).map(id => MK.sys[id] ? {id, name: MK.sys[id][0], category: 'solar_system'} : MK.orgs[id] ? {id, name: MK.orgs[id][1], category: MK.orgs[id][0]} : nameOf(id) ? {id, name: nameOf(id), category: 'character'} : MK.types[id] ? {id, name: MK.types[id][0], category: 'inventory_type'} : null).filter(Boolean));
      if(/\/universe\/ids\//.test(url)){
        const out = {};
        for(const n of body || []){
          const l = String(n).toLowerCase();
          for(const [id, o] of Object.entries(MK.orgs)) if(o[1].toLowerCase() === l) (out[o[0] === 'alliance' ? 'alliances' : 'corporations'] = out[o[0] === 'alliance' ? 'alliances' : 'corporations'] || []).push({id: Number(id), name: o[1]});
          for(const [id, p] of Object.entries(MK.pilots)) if(p[0].toLowerCase() === l) (out.characters = out.characters || []).push({id: Number(id), name: p[0]});
        }
        return json(out);
      }
      if(/\/characters\/affiliation\//.test(url)) return json((body || []).map(id => Object.assign({character_id: id}, charOrg(id))));
      if((m = /\/alliances\/(\d+)\/corporations\/?(\?|$)/.exec(url))) return json(Object.keys(MK.orgs).filter(id => MK.orgs[id][3] === Number(m[1])).map(Number));
      if((m = /\/corporations\/(\d+)\/?(\?|$)/.exec(url))){ const o = MK.orgs[m[1]]; return o ? json(Object.assign({name: o[1], ticker: o[2], member_count: 8 + (Number(m[1]) * 37) % 140, date_founded: '2019-04-12T10:00:00Z'}, o[3] ? {alliance_id: o[3]} : {})) : json({error: 'not found'}, 404); }
      if((m = /\/alliances\/(\d+)\/?(\?|$)/.exec(url))){ const o = MK.orgs[m[1]]; return o ? json({name: o[1], ticker: o[2], date_founded: '2020-08-03T10:00:00Z', executor_corporation_id: 98300001}) : json({error: 'not found'}, 404); }
      if((m = /\/characters\/(\d+)\/?(\?|$)/.exec(url))){ const n = nameOf(Number(m[1])); return n ? json(Object.assign({name: n, birthday: '2017-03-01T00:00:00Z', security_status: -3}, charOrg(Number(m[1])))) : json({error: 'not found'}, 404); }
      if((m = /\/universe\/systems\/(\d+)\/?(\?|$)/.exec(url))){ const s = MK.sys[m[1]]; return json({system_id: Number(m[1]), name: s ? s[0] : 'N' + m[1], security_status: s ? s[1] : -0.3}); }
      if((m = /\/universe\/types\/(\d+)\/?(\?|$)/.exec(url))){ const t = MK.types[m[1]]; return t ? json({type_id: Number(m[1]), name: t[0], group_id: t[1], published: true, dogma_attributes: [], dogma_effects: []}) : json({error: 'not found'}, 404); }
      if((m = /\/universe\/groups\/(\d+)\/?(\?|$)/.exec(url))){ const g = MK.groups[m[1]]; return g ? json({group_id: Number(m[1]), name: g, category_id: 6, published: true, types: []}) : json({error: 'not found'}, 404); }
      if(/\/status\//.test(url)) return json({players: 1, server_version: '1', start_time: new Date(NOW - 86400e3).toISOString()});
      return json({error: 'not in the mockup'}, 404);
    }
    if(/zkillboard\.com/.test(url)){
      C.zkb++;
      const page = Number((/\/page\/(\d+)\//.exec(url) || [])[1] || 1), slice = (l) => l.slice((page - 1) * 200, page * 200);
      if((m = /\/stats\/(allianceID|corporationID)\/(\d+)\//.exec(url))){
        const id = Number(m[2]), al = m[1] === 'allianceID', f = al ? 1 : 0.02 + (id % 40) / 400;
        return json({type: al ? 'allianceID' : 'corporationID', id, shipsDestroyed: Math.round(41250 * f), shipsLost: Math.round(9870 * f), iskDestroyed: Math.round(2.9e12 * f), dangerRatio: 81, gangRatio: 88, avgGangSize: 14.2});
      }
      if((m = /\/kills\/(allianceID|corporationID)\/(\d+)\//.exec(url))) return json(slice(KL.filter(k => mine(k, m[1], Number(m[2])))));
      if((m = /\/losses\/(allianceID|corporationID)\/(\d+)\//.exec(url))) return json(slice(LL.filter(k => lost(k, m[1], Number(m[2])))));
      if((m = /\/kills\/characterID\/(\d+)\//.exec(url))) return json(slice(KL.filter(k => k.attackers.some(a => a.character_id === Number(m[1])))));
      if((m = /\/losses\/characterID\/(\d+)\//.exec(url))) return json(slice(LL.filter(k => k.victim.character_id === Number(m[1]))));
      return json([]);
    }
    throw new TypeError('the mockup makes no requests');
  };
})();
