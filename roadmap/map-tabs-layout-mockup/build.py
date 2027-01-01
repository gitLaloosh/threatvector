"""Builds map_tabs_mockup.html. python3 -I build.py <repo>/index.html <out.html>  (names.json, layout.css, proto.js, mock.js beside this script)"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda n: open(os.path.join(H, n), encoding='utf-8').read()
s = open(sys.argv[1], encoding='utf-8').read()
s, n = re.subn(r'<meta http-equiv="Content-Security-Policy"[^>]*>', '<meta http-equiv="Content-Security-Policy" content="img-src data: blob: https://images.evetech.net/types/; connect-src \'none\'; font-src data:; media-src data: blob:">', s, count=1); assert n == 1
for a, b in [("const stop = (ny && ny.offsetParent ? ny.getBoundingClientRect().left : rail ? rail.getBoundingClientRect().left : bx.right) - bx.left;", "const stop = bx.width;"),
             ("if(r.width > 0) b = Math.min(b, r.left - bx.left - 4); }", "if(r.width > 0) a = Math.max(a, r.right - bx.left + 4); }"),
             ("innerHeight - top - (phone ? 8 : 12)))", "innerHeight - top - (12 + lyFt())))"),
             ("Math.round(Math.max(phone ? 420 : 520,", "Math.round(Math.max(400,"),
             ("v.ty = itm.H / 2 - itm.P[2 * i + 1] * v.k;", "v.ty = lyMidY() - itm.P[2 * i + 1] * v.k;"),
             ("ty: itm.H / 2 - itm.P[2 * i + 1] * k};   // 052", "ty: lyMidY() - itm.P[2 * i + 1] * k};   // 052")]:
    assert s.count(a) >= 1, a; s = s.replace(a, b)
s = s.replace('<title>', '<title>MOCKUP · Map tabs · ', 1)
j = s.rindex('</body>')
s = s[:j] + '<style>' + rd('layout.css') + '</style><script>' + rd('proto.js') + '\nconst MK_SNAP = ' + json.dumps({k: rd('snap/%s.html' % k) for k in ('dscan','group','pilot','fleet','fit')}).replace('</', '<\\/') + ';' + '\nlet S, mark = () => {};\nwindow.addEventListener("load", () => setTimeout(() => { try{\nconst NAMES = ' + json.dumps(json.loads(rd('names.json')), separators=(',', ':')) + ';\n' + rd('mock.js').replace(', S = {tab', '; S = {tab', 1).replace('function mark(){', 'mark = function(){') + '\nwindow.__MKREADY = true; }catch(e){ window.__MKERR = String(e && e.stack || e); console.error(e); } }, 300));</script>' + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s); print('built', len(s))
