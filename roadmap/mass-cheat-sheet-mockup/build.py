"""Mass cheat sheet mockup: the real page (index.html) with a made-up wormhole chain, made-up saved fits, and proto.js.
git show 31888f2:index.html > page.html; python3 -I build.py page.html <out.html>   (proto.js and boot.js beside this script)
Fit names and ship masses are invented; systems and hole types are EVE's public data (CCP's SDE, as in the page)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(sys.argv[1], encoding='utf-8').read()
CSP = '<meta http-equiv="Content-Security-Policy" content="img-src data: blob:; connect-src \'none\'; font-src data:; media-src data: blob:">'
s, n = re.subn(r'<meta http-equiv="Content-Security-Policy"[^>]*>', CSP, src, count=1)
if n != 1: sys.exit('no CSP meta found')
rd = lambda f: open(os.path.join(HERE, f), encoding='utf-8').read()
s = s.replace('<title>', '<title>MOCKUP · Mass cheat sheet · ', 1)
j = s.rindex('</body>')
s = s[:j] + '<script>' + rd('proto.js') + '</script><script>' + rd('boot.js') + '</script>' + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('built', sys.argv[2], len(s))
