(() => {
  // Threat Vector, Group Analyzer: the fights the open group gives under today's rule and under the proposed one
  // (a fight stays within 1 jump of where it started and ends after 30 minutes with nothing new). Reads only what the tab already read.
  const GAP = 30 * 60e3, MAXJ = 1;
  const kills = gd.st.kills.filter(k => k && k.ids && k.ids.length), losses = gd.st.losses.filter(l => l && l.victim && l.victim.character_id && l.attackers);
  const items = [];
  for(const k of kills) items.push({k, gp: new Set(k.ids), c: k.mem.length, t: Date.parse(k.killmail_time), s: k.solar_system_id, loss: false});
  for(const l of losses) items.push({k: l, gp: new Set([l.victim.character_id]), c: 1, t: Date.parse(l.killmail_time), s: l.solar_system_id, loss: true,
    a: new Set(l.attackers.map(a => a.character_id).filter(Boolean))});
  items.sort((a, b) => a.t - b.t);
  const near = (a, b) => { if(a === b) return true; const j = itJumps(a, b); return j !== null && j <= MAXJ; };
  const pl = (x, y) => { let c = 0; for(const p of x.gp) if(y.gp.has(p)) c++; return c >= (Math.min(x.c, y.c) <= 2 ? 1 : 2); };
  const fo = (x, y) => { if(!x.loss || !y.loss) return false; let c = 0; for(const p of x.a) if(y.a.has(p)) c++; return c > 0 && c >= (Math.min(x.a.size, y.a.size) <= 2 ? 1 : 2); };
  let open = []; const done = [];
  for(const it of items){
    open = open.filter(f => { if(it.t - f.last > GAP){ done.push(f); return false; } return true; });
    const c = open.filter(f => near(f.anchor, it.s) && f.items.some(y => it.t - y.t <= GAP && (pl(it, y) || fo(it, y))));
    if(!c.length){ open.push({anchor: it.s, last: it.t, items: [it]}); continue; }
    c.sort((a, b) => b.items.length - a.items.length);
    const f = c[0], ok = c.slice(1).filter(g => near(g.anchor, f.anchor));
    for(const g of ok) f.items.push(...g.items);
    open = open.filter(g => !ok.includes(g));
    f.items.push(it); f.last = it.t;
  }
  const row = (its) => { const ts = its.map(x => Date.parse(x.k.killmail_time)), m = Math.round((Math.max(...ts) - Math.min(...ts)) / 60e3);
    return {start: new Date(Math.min(...ts)).toLocaleString(), length: `${Math.floor(m / 60)} h ${m % 60} min`, systems: new Set(its.map(x => x.k.solar_system_id)).size,
      kills: its.filter(x => !x.loss).length, losses: its.filter(x => x.loss).length}; };
  const now = gdFights(gd.st.kills.filter(k => k && k.ids), losses).map(f => f.map(x => ({k: x.k, loss: x.loss})));
  const next = [...done, ...open].map(f => f.items);
  const big = (L) => L.map(row).sort((a, b) => b.systems - a.systems || b.kills - a.kills).slice(0, 5);
  console.log(`Today's rule: ${now.length} fights. Proposed: ${next.length} fights.`);
  console.log('Widest 5, today\'s rule:'); console.table(big(now));
  console.log('Widest 5, proposed:'); console.table(big(next));
})();
