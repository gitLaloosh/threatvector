"""Signatures without the paste box: mockup. The real page (index.html) with a made-up chain and signatures, proto_sp.js and boot_sp.js.
python3 -I build_sp.py <repo>/index.html <out.html>   (proto_sp.js and boot_sp.js beside this script)
Systems are EVE's public data (CCP's SDE, as in the page); signature IDs, names' order and signals are invented."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(sys.argv[1], encoding='utf-8').read()
CSP = '<meta http-equiv="Content-Security-Policy" content="img-src data: blob:; connect-src \'none\'; font-src data:; media-src data: blob:">'
s, n = re.subn(r'<meta http-equiv="Content-Security-Policy"[^>]*>', CSP, src, count=1)
if n != 1: sys.exit('no CSP meta found')
rd = lambda f: open(os.path.join(HERE, f), encoding='utf-8').read()
s = s.replace('<title>', '<title>MOCKUP · Signatures without the paste box · ', 1)
j = s.rindex('</body>')
s = s[:j] + '<script>' + rd('proto_sp.js') + '</script><script>' + rd('boot_sp.js') + '</script>' + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s)
print('built', sys.argv[2], len(s))
