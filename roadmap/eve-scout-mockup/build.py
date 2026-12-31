"""EVE-Scout's Thera and Turnur holes on both maps. The real page with made-up data.
python3 -I build.py <repo>/index.html <out.html>   (mock.js, names.json, route.js, scout.js, boot.js beside this script)
mock.js: roadmap/paths-to-you-mockup/mock.js, unchanged. names.json: names.py."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read()
s = open(sys.argv[1], encoding='utf-8').read()
J = json.loads(re.search(r'const INTEL_JUMPS = (\{.*?\});', s).group(1)); NAMES = json.loads(rd('names.json'))
CORP, ALLI = 98100001, 99100001
data = {'build': J['build'], 'homeName': 'C-J6MT', 'me': {'id': 95000001, 'name': 'Mk Your Main'}, 'names': NAMES,
        'orgs': {str(CORP): ['corporation', 'Mockup Shipyards', 'MKSY', ALLI], str(ALLI): ['alliance', 'Mockup Coalition', 'MKCO', None]},
        'byId': {'95000001': ['Mk Your Main', CORP]}, 'pilots': {'mk your main': 95000001},
        'types': {'22456': ['Sabre', 541]}, 'groups': {'541': 'Interdictor'}, 'seq': 0, 'kills': {},
        'side': {'pilot': {'id': 95000001, 'name': 'Mk Your Main'}, 'corp': {'id': CORP, 'name': 'Mockup Shipyards'}, 'alliance': {'id': ALLI, 'name': 'Mockup Coalition'}, 'friendly': [], 'hostile': [], 'rows': 15},
        'intel': {'channels': ['region.intel'], 'me': 95000001, 'range': 3, 'nearRange': 6, 'mapReach': 12, 'killRange': 10, 'forget': 30, 'sound': False, 'notify': False, 'nearShown': False},
        'reports': []}
s = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', '<meta http-equiv="Content-Security-Policy" content="img-src data: blob:; connect-src \'none\'; font-src data:; media-src data: blob:">', s, count=1)
PATCH = [   # what the routes item changes in place (wh-route-send-plan.md, wh-panels-manual-plan.md): taken as built
    ("else{ if(!M.selMode && whS.open !== 'sum') whPnSet('sum', true); whSelect(d.hit); }", "else whSelect(d.hit);"),
    ("S.sel = id; if(S.M) S.M.last = id; S.pn = {}; whPaint(true); }", "S.sel = id; if(S.M) S.M.last = id; S.pn.sum = null; whPaint(true); }"),
    ("if(moved) itm.pinned.clear(); }", "if(moved){ itm.pinned.delete(itGraphGet().ids[home]); itm.el.querySelector('.it-map-clr').hidden = !itm.pinned.size; } }"),
]
for a, b in PATCH:
    assert s.count(a) == 1, ('not found once', a[:60]); s = s.replace(a, b)
i = s.index('>', s.index('<head')) + 1
s = s[:i] + '<script>' + rd('mock.js').replace('__MKDATA__', json.dumps(data, separators=(',', ':'), ensure_ascii=False)) + '</script>' + s[i:]
s = s.replace('<title>', '<title>MOCKUP · EVE-Scout · ', 1)
j = s.rindex('</body>'); s = s[:j] + ''.join('<script>' + rd(n) + '</script>' for n in ('route.js', 'scout.js', 'boot.js')) + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s); print('built', sys.argv[2], len(s))
