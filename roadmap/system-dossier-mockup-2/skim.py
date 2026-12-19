"""How many extra requests a skim needs to find where a big battle starts, after the first 5 pages (200 kills a page, at most page 100).
Doubles outward until a page is past the battle, then halves back. Every page read inside the battle is also a sample."""
import math
def skim(kills, after=3000, P=200, first=5, cap=100):
    total = math.ceil((kills + after) / P); inside = lambda p: (p - 1) * P < kills; crosses = lambda p: inside(p) and p * P >= kills
    reads, lo, hi, p = [], first, None, first
    while hi is None:
        p = min(cap, p * 2); reads.append(p)
        if p > total or not inside(p): hi = p
        else:
            lo = p
            if crosses(p) or p == cap: return reads, lo
    while hi - lo > 1:
        m = (lo + hi) // 2; reads.append(m)
        if inside(m):
            lo = m
            if crosses(m): break
        else: hi = m
    return reads, lo
print('kills  whole  skim  sampled')
for k in (1200, 1500, 2000, 3000, 4600, 6000, 9000, 14000, 19000):
    r, _ = skim(k); ins = sum(1 for p in r if (p - 1) * 200 < k); print(f'{k:6} {math.ceil(k/200)-5:5} {len(r):5}  {min(k, (5+ins)*200):6} ({min(100, round(100*(5+ins)*200/k))}%)')
