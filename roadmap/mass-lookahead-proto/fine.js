// today vs pick on a 3,000,000 t hole, roll, 4 Megathrons + Onyx (no finisher), every 25 t over ±10%: a hole mass where today rolls and the pick doesn't is a new strand
const M = require('./hm.js'); const {hmPoss, hmNext, hmApply, hmSt, hmClone, hmPick, HM_PICK} = M; HM_PICK.cache = 1e7;
const MEGA = {name: 'Megathron', modes: [{k: 'hot', m: 296800}, {k: 'cold', m: 196800}]}, ONYX = {name: 'Onyx', modes: [{k: 'hot', m: 130800}, {k: 'cold', m: 30800}, {k: 'zpme', m: 50}]};
const M0 = 3e6, ships = [MEGA, MEGA, MEGA, MEGA, ONYX].map(s => ({...s, at: 'this', last: {out: 0, back: 0}, fin: false}));
const b = {H: {M0, J: 375000}, M0, goal: 'roll', fin: 'this', ships, P: hmPoss(M0, 'fresh'), obs: 'fresh', hist: [], done: '', reset: false, free: [], part: null};
function run(q, Mt, ch){ let R = Mt, now = 1e12; for(let k = 0; k < 80; k++){ const st = ch(q, now); if(!st || st.none) break; R -= st.m; const at = Math.max(now, st.wait); now = at + 60e3; hmApply(q, st, hmSt(Mt, R), at); if(q.done) break; } return q.done === 'rolled'; }
let n = 0, tOk = 0, pOk = 0, newStrand = [], fixed = 0; const T = Date.now();
for(let Mt = 2.7e6; Mt <= 3.3e6; Mt += 25){ n++; const a = run(hmClone(b), Mt, hmNext), p = run(hmClone(b), Mt, hmPick); if(a) tOk++; if(p) pOk++; if(a && !p) newStrand.push(Mt); if(!a && p) fixed++; }
console.log(`3,000,000 t roll 4M+Onyx every 25 t: ${n} holes; today rolls ${tOk}, pick rolls ${pOk}; new strands ${newStrand.length}${newStrand.length ? ' e.g. ' + newStrand.slice(0, 5).join(', ') : ''}; today's failures the pick avoids ${fixed}; ${Math.round((Date.now() - T) / 1000)} s`);
