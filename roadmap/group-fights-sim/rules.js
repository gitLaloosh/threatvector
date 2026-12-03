// The fight rule with knobs, written to match gdFights when the knobs are off (checked against it in run.js).
const P = require('./page_bits.js');
function near(a, b, maxJ){
  if(maxJ === null) return true;
  if(a === b) return true;
  const j = P.itJumps(a, b);
  return j !== null && j <= maxJ;   // no gate route (wormhole, unknown): same system only
}
// o: {gap: link window ms, maxJ: jumps or null, frac: share of the smaller side's group pilots (0 = off),
//     lossGap, lossJ: the losses-to-the-same-enemies rule's window and jumps}
function fights(kills, losses, o){
  const items = [];
  for(const k of kills) if(k.ids && k.ids.length) items.push({k, gp: k.ids, c: k.mem.length, t: Date.parse(k.killmail_time), s: k.solar_system_id, loss: false});
  for(const l of losses) if(l.victim && l.victim.character_id) items.push({k: l, gp: [l.victim.character_id], c: 1, t: Date.parse(l.killmail_time), s: l.solar_system_id, loss: true});
  const n = items.length, parent = items.map((_, i) => i), find = (i) => { while(parent[i] !== i) i = parent[i] = parent[parent[i]]; return i; };
  const why = [];   // the links made: [i, j, 'pilots' | 'enemies']
  const need = (ci, cj, c) => {
    const m = Math.min(ci, cj);
    if(c < (m <= 2 ? 1 : 2)) return false;
    return !o.frac || c >= Math.ceil(o.frac * m);
  };
  const on = new Map(); items.forEach((it, i) => { for(const c of it.gp){ const l = on.get(c); if(l) l.push(i); else on.set(c, [i]); } });
  const shared = new Map();
  for(const ks of on.values()){
    if(ks.length < 2) continue;
    ks.sort((a, b) => items[a].t - items[b].t);
    for(let x = 0; x < ks.length; x++) for(let y = x + 1; y < ks.length; y++){
      const i = ks[x], j = ks[y];
      if(items[j].t - items[i].t > o.gap) break;
      if(!near(items[i].s, items[j].s, o.maxJ)) continue;
      if(find(i) === find(j)) continue;
      const key = Math.min(i, j) * n + Math.max(i, j), c = (shared.get(key) || 0) + 1;
      shared.set(key, c);
      if(need(items[i].c, items[j].c, c)){ parent[find(i)] = find(j); why.push([i, j, 'pilots']); }
    }
  }
  const L = [];
  items.forEach((it, i) => { if(it.loss) L.push({i, t: it.t, s: it.s, a: new Set((it.k.attackers || []).map(a => a.character_id).filter(Boolean))}); });
  for(let x = 0; x < L.length; x++) for(let y = x + 1; y < L.length; y++){
    if(Math.abs(L[x].t - L[y].t) > o.lossGap || find(L[x].i) === find(L[y].i)) continue;
    if(!near(L[x].s, L[y].s, o.lossJ)) continue;
    let c = 0; for(const a of L[x].a) if(L[y].a.has(a)) c++;
    if(c && c >= (Math.min(L[x].a.size, L[y].a.size) <= 2 ? 1 : 2)){ parent[find(L[x].i)] = find(L[y].i); why.push([L[x].i, L[y].i, 'enemies']); }
  }
  const by = new Map(); items.forEach((it, i) => { const r = find(i); if(!by.has(r)) by.set(r, []); by.get(r).push(it); });
  return {fights: [...by.values()], why, items};
}
module.exports = {fights};
// Anchored: items in time order; an item joins a fight whose last item is within o.gap, whose first system is within o.maxJ
// jumps of the item's, and which it links to by the same pilot rule (or, for a loss, the same-enemies rule). Otherwise it
// starts a fight. o.merge: an item that links to several fights joins them into one.
function anchored(kills, losses, o){
  const items = [];
  for(const k of kills) if(k.ids && k.ids.length) items.push({k, gp: new Set(k.ids), c: k.mem.length, t: Date.parse(k.killmail_time), s: k.solar_system_id, loss: false});
  for(const l of losses) if(l.victim && l.victim.character_id) items.push({k: l, gp: new Set([l.victim.character_id]), c: 1, t: Date.parse(l.killmail_time), s: l.solar_system_id, loss: true,
    a: new Set((l.attackers || []).map(a => a.character_id).filter(Boolean))});
  items.sort((a, b) => a.t - b.t);
  const pilotsLink = (x, y) => { let c = 0; for(const p of x.gp) if(y.gp.has(p)) c++; const m = Math.min(x.c, y.c); return c >= (m <= 2 ? 1 : 2) && (!o.frac || c >= Math.ceil(o.frac * m)); };
  const foesLink = (x, y) => { if(!x.loss || !y.loss) return false; let c = 0; for(const p of x.a) if(y.a.has(p)) c++; return c > 0 && c >= (Math.min(x.a.size, y.a.size) <= 2 ? 1 : 2); };
  let open = [];
  const done = [];
  for(const it of items){
    open = open.filter(f => { if(it.t - f.last > o.gap){ done.push(f); return false; } return true; });
    const near = (f) => f.anchor === it.s || (o.maxJ > 0 && (() => { const j = P.itJumps(f.anchor, it.s); return j !== null && j <= o.maxJ; })());
    const c = open.filter(f => near(f) && f.items.some(y => it.t - y.t <= o.gap && (pilotsLink(it, y) || foesLink(it, y))));
    if(!c.length){ open.push({anchor: it.s, last: it.t, items: [it]}); continue; }
    let f = c[0];
    if(o.merge && c.length > 1){
      c.sort((a, b) => b.items.length - a.items.length); f = c[0];
      const ok = c.slice(1).filter(g => o.merge === 1 || g.anchor === f.anchor || (() => { const j = P.itJumps(g.anchor, f.anchor); return j !== null && j <= o.maxJ; })());
      for(const g of ok) f.items.push(...g.items); open = open.filter(g => !ok.includes(g)); }
    f.items.push(it); f.last = it.t;
  }
  return {fights: [...done, ...open].map(f => f.items)};
}
module.exports.anchored = anchored;
