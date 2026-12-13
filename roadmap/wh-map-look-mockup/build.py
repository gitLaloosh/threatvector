"""Builds the Wormholes map look mockup: a copy of index.html, the CSP taken out, data.js and looks.js after the page's script.
Usage: python3 -I build.py <index.html> <out.html> data.js looks.js"""
import re, sys
src, out, *js = sys.argv[1:]
html = open(src, encoding='utf-8').read()
html, n = re.subn(r'<meta http-equiv="Content-Security-Policy"[^>]*>\s*', '', html, count=1); assert n == 1
html = html.replace('<title>', '<title>MOCKUP · Wormholes map look · ', 1)
body = '\n'.join(open(f, encoding='utf-8').read() for f in js)
html = html.replace('</body>', '<script>\nwindow.addEventListener("load", () => setTimeout(() => {\n' + body + '\n}, 300));\n</script>\n</body>', 1)
open(out, 'w', encoding='utf-8').write(html); print('wrote', out, len(html))
