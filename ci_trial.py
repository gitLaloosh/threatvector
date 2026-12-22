"""GitHub trial (never merged): run one share of the page checks, write each result and its time as it finishes.
    python3 ci_trial.py --list N            the shares, as JSON for the matrix
    python3 ci_trial.py --share I N JOBS    run share I of N, JOBS at a time -> results-I.jsonl
    python3 ci_trial.py --sum FILES...      one table of every result; exit 1 when a check is missing or failed"""
import sys, os, json, time, subprocess, importlib.util, threading
from concurrent.futures import ThreadPoolExecutor
ROOT = os.environ.get('REPO', os.getcwd())
def runner():
    s = importlib.util.spec_from_file_location('rc', os.path.join(ROOT, 'tools', 'run_checks.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def limit(m, n): return m.limits()['page'].get(n, m.PAGE_TIMEOUT)
def shares(m, n):
    """Longest limits first, each to the share with the least so far: every check in exactly one share."""
    out = [[] for _ in range(n)]; load = [0] * n
    for c in sorted(m.AREAS, key=lambda c: (-limit(m, c), c)):
        i = load.index(min(load)); out[i].append(c); load[i] += limit(m, c)
    return out
def main(a):
    if a[0] == '--sum':
        rows = {}
        for f in a[1:]:
            for l in open(f): r = json.loads(l); rows.setdefault(r['name'], []).append(r)
        m = runner(); missing = sorted(set(m.AREAS) - set(rows)); last = {n: v[-1] for n, v in rows.items()}
        print('| Check | Seconds | Tries | Result |\n|---|---|---|---|')
        for n, r in sorted(last.items(), key=lambda x: -x[1]['secs']): print(f"| {n} | {r['secs']:.0f} | {len(rows[n])} | {r['last'][:90]} |")
        bad = sorted(n for n, r in last.items() if not r['good'])
        flaky = sorted(n for n, v in rows.items() if v[-1]['good'] and len(v) > 1)
        print(f"\n{len(last)} of {len(m.AREAS)} checks; {sum(r['secs'] for v in rows.values() for r in v) / 60:.0f} check minutes; failed: {bad or 'none'}; passed on a second go: {flaky or 'none'}; missing: {missing or 'none'}")
        return 1 if bad or missing else 0
    if a[0] == '--list': print(json.dumps(list(range(int(a[1]))))); return 0
    m = runner(); i, n, jobs = int(a[1]), int(a[2]), int(a[3]); mine = shares(m, n)[i]; lock = threading.Lock(); out = open(f'results-{i}.jsonl', 'a')
    def one(c):
        o, dt = m.sh(f'{sys.executable} -I tools/page_checks/{c}.py index.html', 2 * limit(m, c))
        r = {'name': c, 'good': m.verdict(o)[0], 'secs': round(dt, 1), 'last': m.last(o)}
        with lock:
            out.write(json.dumps(r) + '\n'); out.flush(); print(('OK   ' if r['good'] else 'FAIL ') + f"{c} ({r['secs']:.0f} s): {r['last'][:150]}", flush=True)
            if not r['good']: print('\n'.join('     ' + x[:200] for x in o.splitlines() if x.startswith('FAIL') or 'Error' in x)[:3000], flush=True)
        return r
    with ThreadPoolExecutor(jobs) as ex: again = [r['name'] for r in ex.map(one, mine) if not r['good']]
    bad = [c for c in again if not one(c)['good']]
    print(f'share {i}: {len(mine)} checks, {len(bad)} failed twice'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
