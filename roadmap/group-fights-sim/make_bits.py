# Pulls the stargate table and the fight rule out of the page into page_bits.js. python3 -I make_bits.py <clone>/index.html
import sys
src = open(sys.argv[1], encoding='utf-8').read()
def grab(name):
    i = src.index('function ' + name + '('); j = src.index('{', i); d = 0
    for k in range(j, len(src)):
        if src[k] == '{': d += 1
        elif src[k] == '}':
            d -= 1
            if d == 0: return src[i:k + 1]
line = next(l for l in src.split('\n') if l.startswith('const INTEL_JUMPS = '))
out = [line] + [grab(n) for n in ['itB64', 'itGraphGet', 'itJumps', 'itNeighbours', 'gdFights']]
out += ['const PD_FIGHT_GAP_MS = 3*3600*1000; let itGraph=null;', 'const GD_FIGHT_GAP_MS = 30*60*1000, GD_FIGHT_JOIN_MIN = 3;   // build queue 077',
        'module.exports={itGraphGet,itJumps,itNeighbours,gdFights};']
open('page_bits.js', 'w').write('\n'.join(out))
