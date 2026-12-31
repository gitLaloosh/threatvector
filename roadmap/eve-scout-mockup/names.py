"""python3 -I names.py <repo> <names.json>: EVE's public system names, collected from the repo's earlier mockups and tools (ESI can't be reached here)."""
import glob, json, re, sys
N = {}
for d in ('roadmap', 'tools', 'Claude outputs'):
    for f in glob.glob(f'{sys.argv[1]}/{d}/**/*', recursive=True):
        try: s = open(f, encoding='utf-8').read()
        except Exception: continue
        for m in re.finditer(r"""['"]?(300\d{5})['"]?\s*:\s*['"]([A-Za-z0-9][A-Za-z0-9 '\-]{2,20})['"]""", s): N.setdefault(int(m[1]), m[2])
N[30002086] = 'Turnur'
json.dump(N, open(sys.argv[2], 'w')); print(len(N), 'names')
