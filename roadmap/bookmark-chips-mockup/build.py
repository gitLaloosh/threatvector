"""Builds bookmark_chips_mockup.html: index.html (main f31ae94) with the CSP taken out, the statics row patched to outline a bookmarked static, and mock.js run after load.
Usage: git show f31ae94:index.html > main.html && python3 -I build.py main.html mock.js bookmark_chips_mockup.html"""
import re, sys
src, mock, out = sys.argv[1:4]
html = open(src, encoding='utf-8').read(); js = open(mock, encoding='utf-8').read()
html, n = re.subn(r'<meta http-equiv="Content-Security-Policy"[^>]*>\s*', '', html, count=1); assert n == 1
old = "c.fillStyle = dc; c.fillText(t, sx + 4.5, Y2); sx += tw + 3; }"
assert html.count(old) == 1
html = html.replace(old, "c.fillStyle = dc; c.fillText(t, sx + 4.5, Y2); if(window.BMK && BMK.stcMarked(n, code)){ c.strokeStyle = dc; c.lineWidth = 1.2; c.beginPath(); c.roundRect(sx + 0.6, Y2 - 8.9, tw - 1.2, 11.3, 3); c.stroke(); } sx += tw + 3; }")
old2 = "c.fillStyle = C.dim; c.fillText('→', sx, Y2); sx += 12;"
assert html.count(old2) == 1
html = html.replace(old2, "c.fillStyle = C.dim; if(!(window.BMK && BMK.noArrow)){ c.fillText('→', sx, Y2); sx += 12; }")   # the owner: "do we even need the little arrow to the left of the static badges?"
html = html.replace('<title>', '<title>MOCKUP · Bookmark chips · ', 1)
html = html.replace('</body>', '<script>\nwindow.addEventListener("load", () => setTimeout(() => {\n' + js + '\n}, 300));\n</script>\n</body>')
open(out, 'w', encoding='utf-8').write(html); print('wrote', out, len(html))
