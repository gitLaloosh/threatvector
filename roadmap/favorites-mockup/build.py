"""Favorite systems on both maps, and a right-click in Intel's search list. The real page with made-up data.
python3 -I build.py <repo>/index.html <out.html>   (mock.js, names.json, route.js, proto.js, boot.js beside this script)
route.js: claude/roadmap/route-send-mockup/proto.js, shortened.
mock.js: roadmap/paths-to-you-mockup/mock.js, unchanged. names.json: names.py."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read()
s = open(sys.argv[1], encoding='utf-8').read()
J = json.loads(re.search(r'const INTEL_JUMPS = (\{.*?\});', s).group(1)); NAMES = json.loads(rd('names.json'))
CORP, ALLI, HC1, HALLI = 98100001, 99100001, 98100002, 99100002
ORGS = {CORP: ['corporation', 'Mockup Shipyards', 'MKSY', ALLI], ALLI: ['alliance', 'Mockup Coalition', 'MKCO', None],
        HC1: ['corporation', 'Mockup Raider Corp', 'MKRC', HALLI], HALLI: ['alliance', 'Mockup Raiders', 'MKRD', None]}
PIL = {95000001: ('Mk Your Main', CORP), 95000002: ('Mk Scanner Alt', CORP), 95000011: ('Mk Raider One', HC1)}
data = {'build': J['build'], 'homeName': 'C-J6MT', 'me': {'id': 95000001, 'name': 'Mk Your Main'}, 'names': NAMES,
        'orgs': {str(k): v for k, v in ORGS.items()}, 'byId': {str(k): list(v) for k, v in PIL.items()}, 'pilots': {v[0].lower(): k for k, v in PIL.items()},
        'types': {'22456': ['Sabre', 541]}, 'groups': {'541': 'Interdictor'}, 'seq': 0, 'kills': {},
        'side': {'pilot': {'id': 95000001, 'name': 'Mk Your Main'}, 'corp': {'id': CORP, 'name': 'Mockup Shipyards'}, 'alliance': {'id': ALLI, 'name': 'Mockup Coalition'},
                 'friendly': [], 'hostile': [{'id': HALLI, 'name': 'Mockup Raiders', 'kind': 'alliance'}], 'rows': 15},
        'intel': {'channels': ['region.intel'], 'me': 95000001, 'range': 3, 'nearRange': 6, 'mapReach': 12, 'killRange': 10, 'forget': 30, 'sound': False, 'notify': False, 'nearShown': False},
        'reports': [(120, 'Mk Scout', 'RERZ-L Mk Raider One Sabre')]}
s = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', '<meta http-equiv="Content-Security-Policy" content="img-src data: blob:; connect-src \'none\'; font-src data:; media-src data: blob:">', s, count=1)
PATCH = [   # what the build changes in place; each found exactly once
    ("else{ if(!M.selMode && whS.open !== 'sum') whPnSet('sum', true); whSelect(d.hit); }", "else whSelect(d.hit);"),   # the panels plan: a click opens no panel
    ("ul.addEventListener('mousedown', (e) => { const li", "ul.addEventListener('mousedown', (e) => { if(e.button !== 0 || e.ctrlKey){ e.preventDefault(); return; } const li"),   # R5: only the main button picks
    ("if(moved) itm.pinned.clear(); }", "if(moved){ itm.pinned.delete(itGraphGet().ids[home]); itm.el.querySelector('.it-map-clr').hidden = !itm.pinned.size; } }"),   # the routes plan: drawn routes follow you
]
for a, b in PATCH:
    assert s.count(a) == 1, ('not found once', a[:60]); s = s.replace(a, b)
i = s.index('>', s.index('<head')) + 1
s = s[:i] + '<script>' + rd('mock.js').replace('__MKDATA__', json.dumps(data, separators=(',', ':'), ensure_ascii=False)) + '</script>' + s[i:]
s = s.replace('<title>', '<title>MOCKUP · Favorites · ', 1)
j = s.rindex('</body>'); s = s[:j] + '<script>' + rd('route.js') + '</script><script>' + rd('proto.js') + '</script><script>' + rd('boot.js') + '</script>' + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s); print('built', sys.argv[2], len(s))
