(() => {
  // Threat Vector, Group Analyzer check 2: proposed fights that happen at the same time and place (a battle split in two?)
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
  const fs = [...done, ...open].map(f => {
    const ts = f.items.map(x => x.t), gp = new Set(); f.items.forEach(x => x.gp.forEach(p => gp.add(p)));
    return {anchor: f.anchor, t0: Math.min(...ts), t1: Math.max(...ts), k: f.items.filter(x => !x.loss).length, l: f.items.filter(x => x.loss).length, gp};
  });
  const hm = (t) => new Date(t).toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'});
  const rows = [];
  for(let i = 0; i < fs.length; i++) for(let j = i + 1; j < fs.length; j++){
    const a = fs[i], b = fs[j];
    if(a.k + a.l < 3 || b.k + b.l < 3) continue;
    if(a.t0 > b.t1 + GAP || b.t0 > a.t1 + GAP || !near(a.anchor, b.anchor)) continue;
    let sh = 0; for(const p of a.gp) if(b.gp.has(p)) sh++;
    rows.push({A: `${hm(a.t0)}-${hm(a.t1)} ${a.k}k/${a.l}l`, B: `${hm(b.t0)}-${hm(b.t1)} ${b.k}k/${b.l}l`, place: a.anchor === b.anchor ? 'same system' : '1 jump', 'pilots in both': sh});
  }
  console.log(`Fights side by side (same time, same place or 1 jump, 3+ kills/losses each): ${rows.length}`);
  if(rows.length) console.table(rows.slice(0, 15));
})();
