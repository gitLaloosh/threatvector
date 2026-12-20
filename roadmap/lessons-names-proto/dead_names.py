import re, sys, os, subprocess
root = sys.argv[1]
L = open(os.path.join(root, 'LESSONS_LEARNED.md'), encoding='utf-8').read()
files = subprocess.run(['git', '-C', root, 'ls-files'], capture_output=True, text=True).stdout.split('\n')
corpus = []
for f in files:
    if not f or f == 'LESSONS_LEARNED.md' or f.startswith('dscan-tool-history/') or f.startswith('roadmap/') or f.startswith('Claude outputs/'): continue
    if not re.search(r'\.(html|js|mjs|py|md|json|toml|css|yml)$', f): continue
    try: corpus.append(open(os.path.join(root, f), encoding='utf-8', errors='ignore').read())
    except Exception: pass
C = '\n'.join(corpus); paths = set(files); bases = {os.path.basename(p) for p in files}
ent = [(m.start(), int(m.group(1))) for m in re.finditer(r'^## (\d+)\.', L, re.M)]
def entry_of(pos):
    n = None
    for p, k in ent:
        if p <= pos: n = k
    return n
dead = {}
for m in re.finditer(r'`([^`\n]{3,80})`', L):
    tok = m.group(1).strip()
    cands = []
    if re.fullmatch(r'[\w./-]+\.(py|mjs|js|json|md|html|css|toml)', tok): cands = [('file', tok)]
    else:
        for t in re.findall(r'(?<![\w$])([A-Za-z_$][\w$]{3,})(?=\s*\()', tok) or ([tok] if re.fullmatch(r'[#.]?[A-Za-z_$][\w$-]{3,}', tok) else []):
            cands.append(('name', t.lstrip('#.')))
    for kind, t in cands:
        if kind == 'file': ok = t in paths or os.path.basename(t) in bases
        else:
            if not (re.search(r'[a-z][A-Z]|_|^[A-Z]{3,}', t) or tok.startswith(('#', '.'))): continue
            ok = t in C
        if not ok: dead.setdefault((entry_of(m.start()), t), 0); dead[(entry_of(m.start()), t)] += 1
for (n, t), c in sorted(dead.items(), key=lambda x: (x[0][0] or 0, x[0][1])):
    print(f'#{n}\t{t}')
print(len(dead), 'dead names', file=sys.stderr)
