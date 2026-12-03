// Made-up day of a big null-sec alliance, to test the Group Analyzer's fight rule (gdFights) against variants.
// Everything here is invented: pilots are numbers, groups are numbers. Run: node sim.js [seed]
const P = require('./page_bits.js');
let seed = Number(process.argv[2] || 1);
const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const ri = (a, b) => a + Math.floor(rnd() * (b - a + 1));
const pick = (a) => a[Math.floor(rnd() * a.length)];
const sample = (a, n) => { const c = a.slice(), o = []; while(o.length < n && c.length) o.push(c.splice(Math.floor(rnd() * c.length), 1)[0]); return o; };

// a null-sec patch: systems within 5 jumps of a hub
const g = P.itGraphGet();
const HUB = 30001900;
const region = g.ids.filter(s => { const j = P.itJumps(HUB, s); return j !== null && j <= 5; });
const T0 = Date.parse('2026-12-02T12:00:00Z'), MIN = 60000;

const members = Array.from({length: 600}, (_, i) => 1e6 + i);
const hostiles = Array.from({length: 500}, (_, i) => 2e6 + i);   // two big hostile groups: 2e6..2e6+299, 2e6+300..
const kills = [], losses = [], truth = new Map();   // killmail_id -> {eng, sortie}
let kmId = 1, engId = 0;
const iso = (t) => new Date(t).toISOString();
function kill(t, sys, onMail, eng, sortie){
  const id = kmId++, ids = [...new Set(onMail)].sort((a, b) => a - b);
  kills.push({killmail_id: id, killmail_time: iso(t), solar_system_id: sys, ids: ids.slice(0, 100), mem: ids.map(c => [c, 0, 0]), n: ids.length + ri(0, 3)});
  truth.set(id, {eng, sortie, t, sys, loss: false});
}
function loss(t, sys, victim, att, eng, sortie){
  const id = kmId++;
  losses.push({killmail_id: id, killmail_time: iso(t), solar_system_id: sys, victim: {character_id: victim}, attackers: att.slice(0, 20).map(c => ({character_id: c}))});
  truth.set(id, {eng, sortie, t, sys, loss: true});
}
// one engagement: a few kills and losses in one system over a few minutes
function engage(t, sys, gang, foe, nk, nl, len, sortie){
  const e = engId++;
  // 3 in 10 engagements spill across a gate: some of their kills land in a neighbouring system
  const nb = P.itNeighbours(sys), spill = nk + nl > 2 && nb.length && rnd() < 0.3 ? pick(nb) : 0, at = () => spill && rnd() < 0.35 ? spill : sys;
  for(let i = 0; i < nk; i++) kill(t + rnd() * len, at(), sample(gang, Math.max(1, Math.round(gang.length * (0.4 + rnd() * 0.6)))), e, sortie);
  for(let i = 0; i < nl; i++) loss(t + rnd() * len, at(), pick(gang), sample(foe, Math.max(1, Math.round(foe.length * (0.3 + rnd() * 0.6)))), e, sortie);
}
// gangs: roam a random walk, an engagement every 15-45 min, 1-2 jumps between them; some pilots reship into another gang
let pool = members.slice(), sortie = 0;
const used = [];
for(let s = 0; s < 9; s++){
  const size = pick([6, 10, 15, 25, 40, 60]);
  const gang = sample(pool, size);
  if(used.length) for(const c of sample(used, Math.round(size * 0.12))) gang.push(c);   // reshipped pilots from earlier gangs
  used.push(...gang);
  const foeBase = rnd() < 0.5 ? 0 : 300;
  let t = T0 + ri(0, 7 * 60) * MIN, sys = pick(region);
  const end = t + ri(60, 240) * MIN;
  while(t < end){
    const foe = hostiles.slice(foeBase, foeBase + 300).slice(ri(0, 200), ri(210, 300));
    const fsz = sample(foe, Math.min(foe.length, pick([3, 8, 20, 40])));
    engage(t, sys, gang, fsz, ri(1, 6), rnd() < 0.5 ? ri(1, 3) : 0, ri(2, 20) * MIN, sortie);
    t += ri(15, 45) * MIN;
    for(let h = ri(1, 2); h > 0; h--){ const nb = P.itNeighbours(sys).filter(x => region.includes(x)); if(nb.length) sys = pick(nb); }
  }
  sortie++;
}
// one big brawl: 150 members, 90 minutes, one system
{ const gang = sample(members, 150), foe = hostiles.slice(0, 250), sys = pick(region), t = T0 + 3 * 60 * MIN;
  engage(t, sys, gang, foe, 40, 30, 90 * MIN, sortie++); }
// hunters: solo or duo members killing alone all day, anywhere
for(let h = 0; h < 15; h++){
  const me = sample(members, ri(1, 2)), s = sortie++;
  for(let k = ri(2, 6); k > 0; k--) engage(T0 + ri(0, 9 * 60) * MIN, pick(region), me, [], 1, 0, 1, s);
}
// ratters: members dying alone to one roaming hostile fleet over hours (losses to the same enemies)
for(let r = 0; r < 2; r++){
  const foe = sample(hostiles.slice(r * 300, r * 300 + 200), 25), s = sortie++;
  let t = T0 + ri(0, 4 * 60) * MIN, sys = pick(region);
  for(let k = 0; k < 8; k++){ engage(t, sys, [pick(members)], foe, 0, 1, 1, s); t += ri(10, 35) * MIN; const nb = P.itNeighbours(sys).filter(x => region.includes(x)); if(nb.length) sys = pick(nb); }
}
module.exports = {kills, losses, truth, region, seed0: Number(process.argv[2] || 1)};
