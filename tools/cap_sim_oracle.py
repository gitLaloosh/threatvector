"""Run pyfa's OWN capacitor simulator (eos/capSim.py, unmodified) on drain lists.

    PYFA_SRC=/path/to/Pyfa python3 -I tools/cap_sim_oracle.py cases.json > results.json

capSim.py needs only the Python standard library, so it is imported straight from
the pyfa checkout -- the reference for the JS port capSimPyfa() in index.html.
Settings copied from pyfa eos/saveddata/fit.py Fit.__runCapSim(): stagger=True,
scale=False, t_max 6 h, reload = fit.factorReload (False by default),
optimize_repeats=True, startingCapacity = full capacitor. The displayed value is
Fit.simulateCap(): capState = (cap_stable_low + cap_stable_high) / (2 x capacity);
stable if > 0, shown as min(100, capState x 100) %, else sim.t / 1000 s.

cases.json: [{"id", "capacity", "rechargeMs", "drains": [[durationMs, capNeed,
clipSize, disableStagger, reloadMs, isInjector], ...]}, ...]

Optional per case (build queue 116, capSimPyfa's o): "start" (sim.startingCapacity, else the full capacitor),
"reload" (sim.reload, else False), "tMaxMs" (sim.t_max, else 6 h) and "ends": then the result also says where the
run stopped, from pyfa's own state: "capLow" (sim.cap_stable_low), "ended" ('stable' when result_optimized_repeats, else 'empty' when the last
recorded change is below 0 at sim.t, else 'tmax' / 'done', which this side can't tell apart: 'tmax|done'), "capAtMs"
and "capEnd". pyfa keeps the level only in saved_changes (each change, clamped at 0) and sim.t (t_last), so: after a
repeat, the level at that wrap (period x (t_last // period + 1)) is the last change regenerated to it with pyfa's own
formula; otherwise the last change at t_last (its unclamped value can't be read back: 'empty' compares as 0).
"""
import sys, os, json, math, importlib.util
PYFA = os.environ.get('PYFA_SRC') or sys.exit('set PYFA_SRC to a pyfa checkout')
spec = importlib.util.spec_from_file_location('capSim', os.path.join(PYFA, 'eos', 'capSim.py'))
capSim = importlib.util.module_from_spec(spec); spec.loader.exec_module(capSim)

out = []
for case in json.load(open(sys.argv[1])):
    drains = [tuple(d) for d in case['drains']]
    if not (case['capacity'] > 0 and case['rechargeMs'] > 0):   # trimmed record without capacitor attributes: pyfa would divide by zero
        out.append({'id': case['id'], 'skipped': 'no capacitor capacity/recharge'}); continue
    start = case.get('start', case['capacity'])
    if not drains:
        r = {'id': case['id'], 'stable': True, 'stablePct': 100, 'timeToEmptySec': None, 'eveStablePct': 100}
        if case.get('ends'): r.update({'ended': 'done', 'capAtMs': 0, 'capEnd': start, 'capLow': start})
        out.append(r); continue
    sim = capSim.CapSimulator()
    sim.init(drains)
    sim.capacitorCapacity = case['capacity']
    sim.capacitorRecharge = case['rechargeMs']
    sim.startingCapacity = start
    sim.stagger = True; sim.scale = False; sim.t_max = case.get('tMaxMs', 6 * 60 * 60 * 1000)
    sim.reload = bool(case.get('reload', False)); sim.optimize_repeats = True
    try:
        sim.run()
    except ValueError as ex:   # pyfa's max() over an empty injector list (see capSimPyfa comment)
        out.append({'id': case['id'], 'error': 'pyfa raised ' + repr(ex)}); continue
    capState = (sim.cap_stable_low + sim.cap_stable_high) / (2 * sim.capacitorCapacity)
    stable = capState > 0
    # Unrounded: compare_cap_sim.mjs rounds these the way pyfa does (Python's round(), ties to even),
    # as the page's pyRound does (LESSON #3, #34).
    r = {'id': case['id'], 'stable': stable,
         'stablePct': min(100, capState * 100) if stable else None,
         'timeToEmptySec': None if stable else sim.t / 1000,
         'eveStablePct': min(100, sim.cap_stable_eve * 100)}
    if case.get('ends'):
        C, tau = sim.capacitorCapacity, sim.capacitorRecharge / 5.0
        regen = lambda c, dt: ((1.0 + (math.sqrt(c / C) - 1.0) * math.exp(-dt / tau)) ** 2) * C   # pyfa's own step, exact over any gap
        past = [(k * 1000, v) for k, v in sim.saved_changes if k * 1000 <= sim.t + 1e-6]   # the level last set at or before t_last (keys are seconds: k * 1000 can land a hair past it)
        t0, c0 = past[-1] if past else (0, start)
        if sim.result_optimized_repeats:
            wrap = sim.period * (sim.t // sim.period + 1)
            r.update({'ended': 'stable', 'capAtMs': wrap, 'capEnd': regen(c0, wrap - t0)})
        elif not stable:
            r.update({'ended': 'empty', 'capAtMs': sim.t, 'capEnd': 0.0})
        else:
            r.update({'ended': 'tmax|done', 'capAtMs': sim.t, 'capEnd': regen(c0, sim.t - t0)})
        r['capLow'] = sim.cap_stable_low   # pyfa: cap_lowest while cap > 0, else 0
    out.append(r)
json.dump(out, sys.stdout)
