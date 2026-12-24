"""A map of one long function in index.html, estimateHpAndDps unless --fn names another (build queue 127). It reads the page as it is, so it can't go stale.

    python3 -I tools/engine_map.py                          its sections at the narrowest cuts, and its large blocks
    python3 -I tools/engine_map.py --name shieldHp          one name: where it is declared, given a new value, changed inside, read
    python3 -I tools/engine_map.py --lines 17174-17234      a range: what it takes in, gives a new value, changes inside, hands on
    python3 -I tools/engine_map.py --fn gdDossier           another top-level function (--gap, --block: how far apart cuts are, how long a block)
    python3 -I tools/engine_map.py --self-test              a made-up page, and broken copies of the reader the cases must catch

It prints and never judges: there is no limit on how long the function may be. What it can't see is LIMITS, printed with the map.
The names are read by tools/publish/engine_map.js. Project docs: roadmap/engine-map-plan.md, roadmap/engine-split-research.md.
"""
import sys, os, re, json, shutil, argparse, subprocess, tempfile, textwrap
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PUBLISH = os.path.join(ROOT, 'tools', 'publish')
INSIDE = 'a field or index set or deleted, Object.assign onto it, or push, set, add, sort and the like called on it'
LIMITS = textwrap.fill(f'"Changed inside" means {INSIDE}. It can\'t see a change made through another name for the same thing (x.get(k).push(v) included) or by a function '
                       'the name is passed to, and a nested function counts where it is written, not where it is called. So a count is "at least": it says where to look, '
                       'not that a block is free of side effects.', 120)


class Refused(Exception): pass


def read(page, fn, folder=PUBLISH):
    r = subprocess.run(['node', os.path.join(folder, 'engine_map.js'), fn], input=page.encode('utf-8'), capture_output=True)
    if r.returncode:
        err = r.stderr.decode('utf-8', 'replace'); m = re.search(r'^\w*Error: (.*)$', err, re.M)
        raise Refused(m.group(1) if m else err.strip()[:300])
    return json.loads(r.stdout.decode('utf-8'))


def uses(o): return [i for i, _ in o['reads'] + o['writes']]


def between(M, a, b):
    """Statements a..b -> (taken in, given a new value, changed inside, handed on): sets of names. The middle two were declared before a."""
    hit = lambda pairs: any(a <= i <= b for i, _ in pairs)
    early = [o for o in M['own'] if o['decl'] < a]
    return ({o['name'] for o in early if hit(o['reads'] + o['writes'])}, {o['name'] for o in early if hit(o['writes'])}, {o['name'] for o in early if hit(o['inner'])},
            {o['name'] for o in M['own'] if (a <= o['decl'] <= b or hit(o['writes'])) and max(uses(o), default=-1) > b})


def cuts(M, gap):
    """(names shared across each cut, the statements the sections start at: the narrowest cuts at least `gap` lines apart)"""
    span = [(o['decl'], max(uses(o), default=-1)) for o in M['own']]
    live = [(sum(d < k <= last for d, last in span), k) for k in range(1, len(M['stmts']))]
    picked = []
    for n, k in sorted(live):
        l = M['stmts'][k]['l0']
        if min(l - M['l0'], M['l1'] - l) >= gap / 2 and all(abs(M['stmts'][p]['l0'] - l) >= gap for p in picked): picked.append(k)
    return [n for n, _ in live], [0] + sorted(picked)


def report(M, fn, name=None, lines=None, gap=250, block=40):
    S, out = M['stmts'], []
    at = lambda pairs, none: ', '.join(map(str, sorted({l for _, l in pairs}))) or none
    if name:
        o = next((o for o in M['own'] if o['name'] == name), None)
        if not o: raise Refused(f"{name} is not one of {fn}'s own names (a parameter, or declared by one of its top-level statements)")
        return '\n'.join([f"{name}: {o['kind']}, declared at line {o['line']}", f"  given a new value at: {at(o['writes'], 'never after its declaration')}",
                          f"  changed inside at: {at(o['inner'], 'nowhere this tool can see')}   ({INSIDE})", f"  read at: {at(o['reads'], 'nowhere')}"])
    if lines:
        a, b = lines; ix = [i for i, s in enumerate(S) if s['l1'] >= a and s['l0'] <= b]
        if not ix: raise Refused(f"no statement of {fn} in lines {a}-{b} (it is lines {M['l0']}-{M['l1']})")
        ins, new, inner, on = between(M, ix[0], ix[-1]); names = lambda s: ', '.join(sorted(s)) or 'none'
        return '\n'.join([f"{fn}, lines {S[ix[0]]['l0']}-{S[ix[-1]]['l1']} (whole top-level statements: {len(ix)})", f'  takes in {len(ins)}: {names(ins)}',
                          f'  gives a new value to {len(new)} of those: {names(new)}', f'  changes {len(inner)} of those inside: {names(inner)}', f'  hands on {len(on)}: {names(on)}', '', LIMITS])
    live, start = cuts(M, gap); late = sum(any(i > o['decl'] for i, _ in o['writes']) for o in M['own'])
    out.append(f"{fn}: lines {M['l0']}-{M['l1']} ({M['l1'] - M['l0'] + 1}), {len(S)} top-level statements, {len(M['own'])} names of its own, {late} of them given a new value in a later statement")
    if live: out.append(f'names shared across a cut: {min(live)} to {max(live)}')
    out.append(f'\nSections, cut at the narrowest places at least {gap} lines apart\n  {"lines":<13}{"length":>7}{"takes in":>10}{"hands on":>10}')
    row = lambda a, b: f"  {str(S[a]['l0']) + '-' + str(S[b]['l1']):<13}{S[b]['l1'] - S[a]['l0'] + 1:>7}"
    for a, z in zip(start, start[1:] + [len(S)]):
        if S:
            ins, _, _, on = between(M, a, z - 1); out.append(f'{row(a, z - 1)}{len(ins):>10}{len(on):>10}')
    out.append(f'\nBlocks: single statements of {block} lines or more\n  {"lines":<13}{"length":>7}{"takes in":>10}{"new value":>11}{"inside":>8}')
    for i, s in enumerate(S):
        if s['l1'] - s['l0'] + 1 >= block:
            ins, new, inner, _ = between(M, i, i); out.append(f"{row(i, i)}{len(ins):>10}{len(new):>11}{len(inner):>8}  {s['type']}")
    out.append(f'\nFor the names: --name <name>, or --lines <from>-<to>.\n{LIMITS}')
    return '\n'.join(out)


PAGE = '''<html><script>
const K = 2;
function eng(a, b, {c, d: [e] = []}){
  const x = a + K;
  let total = 0;
  for(const m of b){
    const x2 = m * x;
    total += x2;
  }
  const y = total * 2;
  let z = y, low, high;
  if(z > 3){ z = z - x; }
  const acc = [], box = {n: 0}, bag = {}, gone = {k: 1};
  for(const m of b){ acc.push(m); box.n += 1; }
  Object.assign(bag, {c}); delete gone.k; Object.assign({}, box);
  [low, {high}] = e;
  const same = b.map(total => total + acc.length);
  const {left = y} = bag;
  return {y, z, acc, box, low, high, same, left};
}
</script></html>'''
CASES = [   # (what, arguments of report, what it must say; 'refused: ...' for a refusal)
    ('the head line', {}, ['eng: lines 3-20 (18), 15 top-level statements, 16 names of its own, 4 of them given a new value in a later statement']),
    ('a section', {'gap': 6, 'block': 3}, ['\n  6-12               7         3         4\n', '\n  6-9                4         3          1       0  ForOfStatement\n']),
    ('a name: its own declaration is not a read', {'name': 'total'}, ['total: let, declared at line 5', 'new value at: 8\n', 'inside at: nowhere', 'read at: 10']),
    ('a read on the line that gives a new value', {'name': 'z'}, ['new value at: 12\n', 'read at: 12, 19']),
    ('a parameter in a pattern', {'name': 'e'}, ['e: parameter, declared at line 3', 'read at: 16']),
    ('given a new value through a pattern', {'name': 'high'}, ['new value at: 16\n', 'read at: 19']),
    ('read by a default inside a pattern', {'name': 'y'}, ['read at: 11, 18, 19']),
    ('a name declared in a loop', {'name': 'x2'}, ["refused: x2 is not one of eng's own names"]),
    ('a page-level name', {'name': 'K'}, ["refused: K is not one of eng's own names"]),
    ('changed inside: push', {'name': 'acc'}, ['inside at: 14 ', 'read at: 14, 17, 19']),
    ('changed inside: Object.assign, onto it only', {'name': 'box'}, ['inside at: 14 ']),
    ('changed inside: Object.assign', {'name': 'bag'}, ['inside at: 15 ']),
    ('changed inside: delete', {'name': 'gone'}, ['inside at: 15 ']),
    ('a range', {'lines': (6, 9)}, ['takes in 3: b, total, x\n', 'new value to 1 of those: total\n', 'changes 0 of those inside: none\n', 'hands on 1: total\n']),
    ('a range that changes a name', {'lines': (12, 12)}, ['takes in 2: x, z\n', 'new value to 1 of those: z\n', 'hands on 1: z\n']),
    ('a range that changes two names inside', {'lines': (14, 14)}, ['takes in 3: acc, b, box\n', 'new value to 0 of those: none\n', 'changes 2 of those inside: acc, box\n', 'hands on 0: none\n']),
    ('a range outside it', {'lines': (40, 50)}, ['refused: no statement of eng in lines 40-50 (it is lines 3-20)']),
    ('a function that isn\'t there', {'fn': 'nope'}, ['refused: no top-level function nope']),
]
MUTANTS = [   # (what breaks, file, its text, the broken text)
    ('a declaration counts as a read', 'engine_map.js', "o.line = l; continue; }", "o.line = l; }"),
    ('a shadowing name counts as the function\'s', 'engine_map.js', 'r.b.s !== scope) continue;\n', "!scope.names.has(r.name)) continue; r.b = scope.names.get(r.name);\n"),
    ('Object.assign is not seen', 'engine_map.js', "=== 'assign'", "=== 'assigned'"),
    ('a pattern\'s target counts as a read', 'engine_map.js', "const target = c => { c = pattern(c);", "const target = c => {"),
]


def self_test():
    def wrong(folder):
        bad = []
        for what, kw, want in CASES:
            kw = dict(kw); fn = kw.pop('fn', 'eng')
            try: got = report(read(PAGE, fn, folder), fn, **kw)
            except Refused as e: got = f'refused: {e}'
            miss = [w for w in want if w not in got + '\n']
            if miss: bad.append(f'{what}: wanted {miss} in\n{got}')
        return bad
    bad = wrong(PUBLISH)
    for what, f, a, b in MUTANTS:
        with tempfile.TemporaryDirectory() as d:
            for n in ('acorn.js', 'short_names.js', 'engine_map.js'): shutil.copy(os.path.join(PUBLISH, n), d)
            p = os.path.join(d, f); s = open(p, encoding='utf-8').read()
            if s.count(a) != 1: bad.append(f'mutant "{what}": its line is not in {f} exactly once'); continue
            with open(p, 'w', encoding='utf-8', newline='\n') as h: h.write(s.replace(a, b))
            if not wrong(d): bad.append(f'mutant "{what}": no case caught it')
    for b in bad: print('PROBLEM', b)
    print(f'ENGINE MAP SELF-TEST: {len(CASES)} cases, {len(MUTANTS)} mutants: {len(bad)} problems')
    return 1 if bad else 0


def main(argv):
    if '--self-test' in argv: return self_test()
    def span(t):
        m = re.fullmatch(r'(\d+)-(\d+)', t)
        if not m or int(m.group(1)) > int(m.group(2)): raise argparse.ArgumentTypeError('two line numbers, <from>-<to>')
        return int(m.group(1)), int(m.group(2))
    ap = argparse.ArgumentParser(prog='engine_map.py', description='A map of one long function in index.html.')
    ap.add_argument('page', nargs='?', default=os.path.join(ROOT, 'index.html')); ap.add_argument('--fn', default='estimateHpAndDps'); ap.add_argument('--name'); ap.add_argument('--lines', type=span)
    ap.add_argument('--gap', type=int, default=250); ap.add_argument('--block', type=int, default=40)
    o = ap.parse_args(argv)
    with open(o.page, 'rb') as f: page = f.read().decode('utf-8')
    try: print(report(read(page, o.fn), o.fn, o.name, o.lines, o.gap, o.block))
    except Refused as e: print(e); return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
