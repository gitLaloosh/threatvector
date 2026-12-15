"""Builds map_intel_off_mockup.html: index.html (main 59c47ec) patched by patch.py, the CSP taken out, mock.js after the page's script.

Usage: python3 -I build.py <patched index.html> mock.js <out.html>
"""
import re, sys
src, mock, out = sys.argv[1:4]
html = open(src, encoding='utf-8').read()
js = open(mock, encoding='utf-8').read()
html, n = re.subn(r'<meta http-equiv="Content-Security-Policy"[^>]*>\s*', '', html, count=1)
assert n == 1, 'CSP meta not found'
html = html.replace('<title>', '<title>MOCKUP · Galaxy map with Intel off · ', 1)
assert html.count('</body>') == 1
html = html.replace('</body>', '<script>\nwindow.addEventListener("load", () => setTimeout(() => {\n' + js + '\n}, 300));\n</script>\n</body>')
open(out, 'w', encoding='utf-8').write(html)
print('wrote', out, len(html), 'bytes')
