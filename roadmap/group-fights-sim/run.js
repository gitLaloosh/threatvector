// Compare the fight rule variants over many made-up days. node run.js [days]
const P = require('./page_bits.js'), R = require('./rules.js');
const H = 3600e3, M = 60e3, days = Number(process.argv[2] || 20);
const RULES = {
  'now (3 h, anywhere)':          {gap: 3 * H, maxJ: null, frac: 0, lossGap: 3 * H, lossJ: null},
  'A 30 min, anywhere':           {gap: 30 * M, maxJ: null, frac: 0, lossGap: 30 * M, lossJ: null},
  'B 3 h, <=1 jump':              {gap: 3 * H, maxJ: 1, frac: 0, lossGap: 3 * H, lossJ: 1},
  'C 30 min, <=1 jump':           {gap: 30 * M, maxJ: 1, frac: 0, lossGap: 30 * M, lossJ: 1},
  'D 30 min, <=1 jump, 25%':      {gap: 30 * M, maxJ: 1, frac: 0.25, lossGap: 30 * M, lossJ: 1},
  'E 30 min, same system, 25%':   {gap: 30 * M, maxJ: 0, frac: 0.25, lossGap: 30 * M, lossJ: 0},
  'F 20 min, <=1 jump, 25%':      {gap: 20 * M, maxJ: 1, frac: 0.25, lossGap: 20 * M, lossJ: 1},
  'G anchored 30 min, 1 jump':    {anch: 1, gap: 30 * M, maxJ: 1, frac: 0, merge: 0},
  'H anchored 30 min, 1 j, merge':{anch: 1, gap: 30 * M, maxJ: 1, frac: 0, merge: 1},
  'I anchored 30m 1j 25% merge':  {anch: 1, gap: 30 * M, maxJ: 1, frac: 0.25, merge: 1},
  'K anchored 30m 1j merge near':  {anch: 1, gap: 30 * M, maxJ: 1, frac: 0, merge: 2},
  'J anchored 45m 1j merge':      {anch: 1, gap: 45 * M, maxJ: 1, frac: 0, merge: 1},
};
const tot = {};
let sameAsPage = true;
for(let d = 1; d <= days; d++){
  delete require.cache[require.resolve('./sim.js')];
  process.argv[2] = String(d);
  const S = require('./sim.js');
  // the 'now' variant must give gdFights' own answer
  const page = P.gdFights(S.kills, S.losses).map(f => f.map(it => it.k.killmail_id).sort((a, b) => a - b).join(',')).sort().join('|');
  const mine = R.fights(S.kills, S.losses, RULES['now (3 h, anywhere)']).fights.map(f => f.map(it => it.k.killmail_id).sort((a, b) => a - b).join(',')).sort().join('|');
  if(page !== mine) sameAsPage = false;
  const engs = new Set([...S.truth.values()].map(x => x.eng)).size;
  for(const [name, o] of Object.entries(RULES)){
    const {fights} = o.anch ? R.anchored(S.kills, S.losses, o) : R.fights(S.kills, S.losses, o);
    const t = tot[name] || (tot[name] = {fights: 0, maxSys: 0, maxH: 0, mixed: 0, split: 0, wide: 0, engs: 0});
    t.fights += fights.length; t.engs += engs;
    const engFights = new Map();
    for(const f of fights){
      const tr = f.map(it => S.truth.get(it.k.killmail_id));
      const sys = new Set(tr.map(x => x.sys)).size, ts = tr.map(x => x.t), h = (Math.max(...ts) - Math.min(...ts)) / H;
      t.maxSys = Math.max(t.maxSys, sys); t.maxH = Math.max(t.maxH, h);
      if(new Set(tr.map(x => x.sortie)).size > 1) t.mixed++;   // two different gangs (or a gang and a hunter) in one fight
      const cnt = new Map(); tr.forEach(x => cnt.set(x.sys, (cnt.get(x.sys) || 0) + 1));
      const top = [...cnt].sort((a, b) => b[1] - a[1])[0][0];
      const far = tr.some(x => { const j = P.itJumps(top, x.sys); return j === null || j > 1; });
      if(far) t.wide++;
      for(const x of tr){ if(!engFights.has(x.eng)) engFights.set(x.eng, new Set()); engFights.get(x.eng).add(f); }
    }
    for(const s of engFights.values()) if(s.size > 1) t.split++;   // one real engagement cut into several fights
  }
}
console.log(`days ${days}; variant "now" matches the page's gdFights: ${sameAsPage}`);
console.log('rule'.padEnd(30), 'fights/day', 'engagements/day', 'mixed', '>1 jump', 'split', 'max systems', 'max hours');
for(const [name, t] of Object.entries(tot))
  console.log(name.padEnd(30), (t.fights / days).toFixed(1).padStart(10), (t.engs / days).toFixed(1).padStart(15), String(t.mixed).padStart(5), String(t.wide).padStart(4), String(t.split).padStart(5), String(t.maxSys).padStart(11), t.maxH.toFixed(1).padStart(9));
