const M = require('./hm.js'); const {hmPoss, hmNext, hmApply, hmSt, hmClone, hmPick} = M;
const MEGA = {name: 'Megathron', modes: [{k: 'hot', m: 296800}, {k: 'cold', m: 196800}]};
const ONYX = {name: 'Onyx', modes: [{k: 'hot', m: 130800}, {k: 'cold', m: 30800}, {k: 'zpme', m: 50}]};
function base(M0, goal, nM, fin){ const ships = []; for(let i = 0; i < nM; i++) ships.push({...MEGA, at: 'this', last: {out: 0, back: 0}, fin: false}); ships.push({...ONYX, at: 'this', last: {out: 0, back: 0}, fin});
  return {H: {M0, J: 375000}, M0, goal, fin: 'this', ships, P: hmPoss(M0, 'fresh'), obs: 'fresh', hist: [], done: '', reset: false, free: [], part: null}; }
const ok = (q) => q.done === (q.goal === 'roll' ? 'rolled' : 'crit');
function run(q, Mt, ch){ let R = Mt, now = 1e12; const t0 = now; let risky = 0;
  for(let k = 0; k < 80; k++){ const st = ch(q, now); if(!st || st.none) break; if(st.risk > 0) risky = 1; R -= st.m; const at = Math.max(now, st.wait); now = at + 60e3; hmApply(q, st, hmSt(Mt, R), at); if(q.done) break; }
  return {m: (now - t0) / 60e3, ok: ok(q), risky}; }
const [h, goal, nM, f, nS] = process.argv.slice(2), M0 = +h, n = +(nS || 300), b = base(M0, goal, +nM, f === 'fin');
const res = {}; let maxMs = 0;
for(const [k, ch] of [['today', (q, t) => hmNext(q, t)], ['pick', (q, t) => { const a = Date.now(), s = hmPick(q, t); maxMs = Math.max(maxMs, Date.now() - a); return s; }]]){ const o = res[k] = {w: 0, s: 0, f: 0, r: 0};
  for(let i = 0; i < n; i++){ const Mt = M0 * (0.9 + 0.2 * (i + 0.5) / n), r = run(hmClone(b), Mt, ch); o.w = Math.max(o.w, r.m); o.s += r.m; if(!r.ok) o.f++; o.r += r.risky; } }
const fm = (o) => `worst ${Math.round(o.w)} mean ${(o.s / n).toFixed(2)} fail ${o.f} risky ${o.r}`;
console.log(`${h} ${goal} ${nM}M ${f} | today ${fm(res.today)} | pick ${fm(res.pick)} | maxMs ${maxMs}`);
