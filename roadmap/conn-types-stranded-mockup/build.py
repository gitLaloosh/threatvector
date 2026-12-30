"""Connection menu mockup (build queue 140 + 141): the real page with a made-up chain and members.
python3 -I build.py <index.html> <out.html>   (types.js, stranded.js, boot.js beside this script; made on main 4ac9992)"""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); s = open(sys.argv[1], encoding='utf-8').read()
s, n = re.subn(r'<meta http-equiv="Content-Security-Policy"[^>]*>', '<meta http-equiv="Content-Security-Policy" content="img-src data: blob:; connect-src \'none\'; font-src data:">', s, count=1)
if n != 1: sys.exit('no CSP meta found')
s = s.replace('<title>', '<title>MOCKUP · Connection menu · ', 1); j = s.rindex('</body>')
s = s[:j] + ''.join('<script>' + open(os.path.join(H, f), encoding='utf-8').read() + '</script>' for f in ('types.js', 'stranded.js', 'boot.js')) + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s); print('built', len(s))
