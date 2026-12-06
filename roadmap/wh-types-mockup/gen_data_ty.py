"""Writes data_ty.js for the Types lookup mockup: where each wormhole type can appear (its "from" classes), from Wanderer's community list.

Usage: python3 -I gen_data_ty.py <wanderer>/priv/repo/data/wormholes.json <repo>/index.html data_ty.js

Source: wanderer-industries/wanderer priv/repo/data/wormholes.json (MIT), the same commit the page's statics pin (4d4a035; unchanged at 9e36a42,
checked 2026-12-05). Only `name` and `src` are read. Wanderer's class names become the page's keys (IT_WH_DEST): thera -> th, pochven -> po,
drifter -> dr, c13 -> c13; c4-shattered / c5-shattered / c6-shattered -> c4s / c5s / c6s (a shattered system of that class); jove is left out
(every type that lists it also lists hs, ls and ns). Only codes the page already knows (IT_WH_TYPE, CCP's) are kept.
"""
import json, re, sys
src, page, out = sys.argv[1:4]
known = set(json.loads(re.search(r'const IT_WH_TYPE = (\{.*?\});', open(page, encoding='utf-8').read()).group(1)))
MAP = {'c1': 'c1', 'c2': 'c2', 'c3': 'c3', 'c4': 'c4', 'c5': 'c5', 'c6': 'c6', 'hs': 'hs', 'ls': 'ls', 'ns': 'ns', 'thera': 'th', 'c13': 'c13',
       'pochven': 'po', 'drifter': 'dr', 'c4-shattered': 'c4s', 'c5-shattered': 'c5s', 'c6-shattered': 'c6s', 'jove': None}
ORDER = list(dict.fromkeys(v for v in MAP.values() if v))
res, skipped = {}, []
for r in json.load(open(src, encoding='utf-8')):
    code = r.get('name')
    if not isinstance(code, str) or not re.fullmatch(r'[A-Z]\d{3}', code) or code == 'K162':
        continue
    if code not in known:
        skipped.append(code); continue
    s = r.get('src') or []
    bad = [x for x in s if x not in MAP]
    assert not bad, f'{code}: unknown class {bad}'
    keys = sorted({MAP[x] for x in s if MAP[x]}, key=ORDER.index)
    if keys:
        res[code] = ' '.join(keys)
missing = sorted(known - set(res) - {'K162'})
open(out, 'w', encoding='utf-8').write('// made by gen_data_ty.py from Wanderer\'s wormholes.json (MIT)\nconst MOCK_WH_FROM = '
                                       + json.dumps(dict(sorted(res.items())), separators=(',', ':')) + ';\n')
print(len(res), 'types;', 'not in the page:', skipped, '; the page knows, Wanderer has no origin:', missing)
