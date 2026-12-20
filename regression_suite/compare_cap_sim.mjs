// Compare index.html's capSimPyfa() with pyfa's own eos/capSim.py on every golden fit.
//   node regression_suite/compare_cap_sim.mjs index.html            (needs PYFA_SRC, python3)
// For each fit the engine's capacitor.simInputs (best case, ASB out of charges,
// without boosts) go to tools/cap_sim_oracle.py; the JS results must match exactly
// (stable flag; stable %, time to empty and EVE value after rounding pyfa's raw values to 0.1 with Python's
// round, as pyfa does; the unrounded time to empty, timeToEmptyExactSec, to 1e-9).
import fs from 'fs'; import vm from 'vm'; import path from 'path'; import os from 'os';
import { execFileSync } from 'child_process';
import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const htmlPath = process.argv[2] || path.join(here, '..', 'index.html');
const golden = JSON.parse(fs.readFileSync(path.join(here, 'golden_fits.json'), 'utf8'));
// shared_types.json (v2026.10.14.73): the types every fit fetches whatever it flies (the generic Fighter tile's
// fighters and bombs), written by tools/refresh_golden_fixtures.py. A fit's own record wins; this is the fallback.
const SHARED = JSON.parse(fs.readFileSync(path.join(here, 'shared_types.json'), 'utf8'));
const code = fs.readFileSync(htmlPath, 'utf8').match(/<script>([\s\S]*)<\/script>/)[1];
const cases = [], jsResults = {};
let pyRoundRef = null; // index.html's pyRound (fuzzed against Python round by tools/check_py_round.mjs)
for (const [fid, fit] of Object.entries(golden)) {
  const fakeFetch = async (url) => { const tm = url.match(/\/universe\/types\/(\d+)\//), gm = url.match(/\/universe\/groups\/(\d+)\//);
    const r = tm ? (fit.types[tm[1]] || SHARED.types[tm[1]]) : gm ? (fit.groups[gm[1]] || SHARED.groups[gm[1]]) : null;
    if (r) return { ok: true, json: async () => r };
    return { ok: false, status: 404 }; };
  const fakeEl = () => ({ addEventListener() {}, get style() { return {}; }, querySelectorAll() { return []; }, appendChild() {}, get innerHTML() { return ''; }, set innerHTML(v) {} });
  const sb = { fetch: fakeFetch, document: { getElementById() { return fakeEl(); }, createElement() { return fakeEl(); } }, console, Promise, Map, Set, Infinity, Math, JSON, Object, Array, Number, String };
  vm.createContext(sb); vm.runInContext(code, sb);
  pyRoundRef = pyRoundRef || sb.pyRound;
  let tally, cargo, hs, ms;
  if (fit.killmail) ({ tally, cargoItemIds: cargo, highSlotByFlag: hs, midSlotByFlag: ms } = sb.buildLossTally(fit.killmail));
  else { tally = fit.tally; cargo = new Set(Object.keys(tally['Cargo'] || {}).map(Number)); hs = new Map(Object.entries(fit.highSlotByFlag || {}).map(([k, v]) => [Number(k), v])); ms = new Map(Object.entries(fit.midSlotByFlag || {}).map(([k, v]) => [Number(k), v])); }
  const r = await sb.estimateHpAndDps(fit.shipTypeId, tally, cargo, hs, fit.tacticalMode || 'sharpshooter', ms, fit.moduleStates || null, fit.droneStates || null, (fit.fitSource || fit.mutated) ? {fitSource: fit.fitSource || null, mutated: fit.mutated || null} : null);
  const si = r.capacitor && r.capacitor.simInputs;
  if (!si) continue;
  for (const v of ['best', 'asbDry', 'withoutBoosts']) {
    const id = `${fid}:${v}`;
    cases.push({ id, capacity: si.capacity, rechargeMs: si.rechargeMs, drains: si[v] });
    jsResults[id] = sb.capSimPyfa(si.capacity, si.rechargeMs, si[v]);
  }
  // build queue 116 (the combat sites guide's fit check): pyfa's startingCapacity, reload and t_max, and where the run
  // stopped (capEnd, capAtMs, ended). Each fit's best case from part-full, then with clipped incoming drains (a Sleeper's
  // neut runs out when it dies: its clip is its cycles until then, its reload longer than the run), identical ones both
  // staggered and not, so pyfa's stagger with reload on is held too.
  if (si.capacity > 0 && si.rechargeMs > 0) {
    const C = si.capacity, nA = [10000, C * 0.06, 7, true, 1e12, false], nB = [10000, C * 0.09, 13, true, 1e12, false];
    const extra = [
      { k: 'half', start: C * 0.5 },
      { k: 'low5m', start: C * 0.2, tMaxMs: 300000 },
      { k: 'neuts', start: C * 0.7, tMaxMs: 240000, reload: true, add: [nA, nB] },
      { k: 'neutsStag', start: C, tMaxMs: 240000, reload: true, add: [[10000, C * 0.05, 9, false, 1e12, false], [10000, C * 0.05, 9, false, 1e12, false]] },
      { k: 'neutsOff', start: C * 0.4, tMaxMs: 180000, reload: false, add: [nA] },
    ];
    for (const e of extra) {
      const id = `${fid}:best:${e.k}`, drains = [...si.best, ...(e.add || [])];
      const c = { id, capacity: C, rechargeMs: si.rechargeMs, drains, start: e.start, reload: !!e.reload, ends: true };
      if (e.tMaxMs) c.tMaxMs = e.tMaxMs;
      cases.push(c);
      jsResults[id] = sb.capSimPyfa(C, si.rechargeMs, drains, e.tMaxMs || sb.CAP_SIM_PYFA_T_MAX_MS, { start: e.start, reload: !!e.reload, ends: true });
    }
  }
}
const tmp = path.join(os.tmpdir(), 'cap_sim_cases.json');
fs.writeFileSync(tmp, JSON.stringify(cases));
const oracle = JSON.parse(execFileSync('python3', ['-I', path.join(here, '..', 'tools', 'cap_sim_oracle.py'), tmp], { maxBuffer: 1 << 26 }).toString());
let mismatches = 0, errors = 0, unstable = 0, ends = 0;
for (const o of oracle) {
  const j = jsResults[o.id];
  if (o.skipped) continue;
  if (o.error) { errors++; console.log('  PYFA ERROR', o.id, o.error, '| JS', JSON.stringify(j)); continue; }
  if (!o.stable) unstable++;
  // The oracle returns unrounded values. Since v2026.10.14.22 the tool rounds like Python (pyRound: ties to even,
  // as pyfa's round() / "%.1f"), so the reference is rounded the same way; the exact time to empty must match too.
  const r1 = v => (v === null || v === undefined) ? null : pyRoundRef(v, 1);
  const exactOk = (j.timeToEmptyExactSec ?? null) === null ? o.timeToEmptySec === null || o.timeToEmptySec === undefined
    : Math.abs(j.timeToEmptyExactSec - o.timeToEmptySec) <= 1e-9 * Math.max(1, o.timeToEmptySec);
  let same = j.stable === o.stable && j.stablePct === r1(o.stablePct) && j.timeToEmptySec === r1(o.timeToEmptySec) && j.eveStablePct === r1(o.eveStablePct) && exactOk;
  if (o.ended !== undefined) {   // build queue 116: where the run stopped (cap_sim_oracle.py rebuilds it from pyfa's saved_changes and t)
    const endOk = o.ended === 'tmax|done' ? (j.ended === 'tmax' || j.ended === 'done') : j.ended === o.ended;
    const capEnd = j.ended === 'empty' ? Math.max(0, j.capEnd) : j.capEnd;
    same = same && endOk && j.capAtMs === o.capAtMs && Math.abs(capEnd - o.capEnd) <= 1e-9 * Math.max(1, o.capEnd)
      && Math.abs(j.capLow - o.capLow) <= 1e-9 * Math.max(1, o.capLow);
    ends++;
  }
  if (!same) { mismatches++; console.log('  MISMATCH', o.id, 'JS', JSON.stringify(j), 'pyfa', JSON.stringify(o)); }
}
console.log(`${oracle.length} simulations (${unstable} unstable; ${ends} with a starting level, reload or t_max and their end), ${mismatches} mismatches, ${errors} pyfa errors`);
process.exit(mismatches ? 1 : 0);
