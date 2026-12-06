"""Builds wh_types_mockup.html: the real index.html with data_ty.js and proto_ty.js after its own script.

Usage: python3 -I build_ty.py <repo>/index.html data_ty.js proto_ty.js <out.html>
data_ty.js comes from gen_data_ty.py (Wanderer's origins). The page's CSP is taken out; tests use bypass_csp too.
"""
import re, sys
src, data, proto, out = sys.argv[1:5]
html = open(src, encoding='utf-8').read()
js = open(data, encoding='utf-8').read() + '\n' + open(proto, encoding='utf-8').read()
html, n = re.subn(r'<meta http-equiv="Content-Security-Policy"[^>]*>\s*', '', html, count=1)
assert n == 1, 'CSP meta not found'
html = html.replace('<title>', '<title>MOCKUP · Types lookup · ', 1)
assert html.count('</body>') == 1
html = html.replace('</body>', '<script>\n' + js + '\n</script>\n</body>')
open(out, 'w', encoding='utf-8').write(html)
print('wrote', out, len(html), 'bytes')
