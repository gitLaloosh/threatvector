"""No script uses a name nothing declares: a misspelt variable in a branch no check happens to run (build queue 128).

    python3 -I tools/check_undeclared.py [index.html]   -> one line per name, 'UNDECLARED NAMES: ...; N problems' last, exit 1 on any
    python3 -I tools/check_undeclared.py --self-test    -> made-up scripts, and broken copies of the reader the cases must catch

A name must be declared in the script, in a scope around its use, or be on a list below. OUTSIDE is exactly what index.html takes from
JavaScript and the browser: a new name there is a new thing the page needs from the browser, added on purpose (does every browser we
support have it?), and one the page stopped using fails until it is taken off. `typeof x` gives no name a pass (the owner, 2026-12-24:
"yes"): a misspelt name there never throws, the answer is just always "undefined".
Also read: admin.html and the browser extension's two scripts, with the names only they have in ALSO.
What it can't see: a property that doesn't exist (obj.mispelt), and a name used before the line that declares it has run.
The names are read by tools/publish/undeclared.js. Project doc: roadmap/undeclared-names-plan.md.
"""
import sys, os, re, json, shutil, subprocess, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PUBLISH = os.path.join(ROOT, 'tools', 'publish')

OUTSIDE = set('''
 Array ArrayBuffer BigInt Boolean DataView Date Error Float64Array Infinity Int16Array Int32Array Int8Array JSON Map Math NaN Number Object Promise
 RegExp Set String Uint16Array Uint8Array WeakMap decodeURIComponent encodeURIComponent isFinite isNaN parseFloat parseInt undefined
 AbortController Blob BroadcastChannel CSS CompressionStream DecompressionStream Event HTMLImageElement Image MutationObserver Node Notification
 ResizeObserver Response TextDecoder TextEncoder URL URLSearchParams WebSocket Worker addEventListener atob btoa cancelAnimationFrame clearInterval
 clearTimeout crypto document fetch getComputedStyle getSelection history indexedDB innerHeight innerWidth localStorage location matchMedia navigator
 performance queueMicrotask requestAnimationFrame scrollX scrollY sessionStorage setInterval setTimeout window
'''.split())
NOT_BROWSER = {'Buffer': "Node's: itB64's fallback for the suites that load the page without a browser"}
ALSO = {   # the other scripts -> the names only they take from outside
    'admin.html': set(),
    'browser-extension/background.js': {'chrome', 'self'},
    'browser-extension/options.js': {'chrome'},
}


def names(src, js=False, folder=PUBLISH):
    """[[name, [lines]]], or a string: why it couldn't be read"""
    r = subprocess.run(['node', os.path.join(folder, 'undeclared.js')] + ['--js'] * js, input=src.encode('utf-8'), capture_output=True)
    if r.returncode:
        err = r.stderr.decode('utf-8', 'replace'); m = re.search(r'^\w*Error: (.*)$', err, re.M)
        return 'could not be read: ' + (m.group(1) if m else err.strip()[:300])
    return json.loads(r.stdout.decode('utf-8'))


def problems(what, found, allowed, exact):
    """exact: the names of `allowed` that must be used"""
    if isinstance(found, str): return [f'{what}: {found}']
    out, used = [], {n for n, _ in found}
    for n, lines in found:
        if n not in allowed:
            out.append(f'{what}:{lines[0]}: {n} is never declared' + (f" (also at line {', '.join(map(str, lines[1:8]))}{', ...' if len(lines) > 8 else ''})" if len(lines) > 1 else '')
                       + ': a misspelling, or a new thing from the browser (then add it to the list in tools/check_undeclared.py)')
    return out + [f'{what}: {n} is on the list and no longer used: take it off' for n in sorted(exact - used)]


def self_test():
    CASES = [   # (what, the script, "name@lines" for each name found)
        ('a clean script', 'const a = 1; let b = a; function f(x){ return x + b; }\nf(a);', ''),
        ('a misspelt name in a function that is never run', 'function total(list){ let sum = 0; for(const v of list) sum += v;\nreturn sums; }', 'sums@2'),
        ('every line, once each', 'nope(); nope();\nnope();', 'nope@1,2'),
        ('a let used outside its block', 'function f(){ if(f){ let inner = 1; }\nreturn inner; }', 'inner@2'),
        ('a var is the whole function\'s', 'function f(){ if(f){ var v = 1; } return v; }', ''),
        ('a function used above its declaration', 'g(); function g(){ }', ''),
        ('destructuring, defaults, rest, catch, arrow parameters', 'const {a, b: [c, ...d], e = 1} = {}; try{ }catch(err){ err; }\nconst h = ({p, q = a}, ...r) => p + q + r.length + c + d.length + e; h({});', ''),
        ('a default that reads a misspelt name', 'const {a = nope} = {}; a;', 'nope@1'),
        ('a property and an object key are not names', 'const o = {missingKey: 1}; o.alsoMissing = 2;\no[notDeclared] = 3;', 'notDeclared@2'),
        ('a shorthand key is one', 'const o = {nope}; o;', 'nope@1'),
        ('typeof gives no pass, nor does what it guards', 'if(typeof Thing !== "undefined")\nThing.call();', 'Thing@1,2'),
        ('an assignment', 'function f(){ leaked = 1; }', 'leaked@1'),
        ('a class and a named function expression know their own names', 'const K = class Inner { m(){ return Inner; } }; const fx = function self(){ return self; };\nself;', 'self@2'),
        ('a switch\'s cases share one block', 'function f(v){ switch(v){ case 1: { let a = 1; a; } case 2: let b = 2; default: return b; } }', ''),
        ('a loop\'s own variable ends with it', 'for(let i = 0; i < 1; i++){ }\ni;', 'i@2'),
        ('a label is not a name', 'a: for(;;){ break a; }', ''),
        ('arguments is a function\'s, not an arrow\'s at the top', 'function f(){ return () => arguments; }\nconst g = () => arguments;', 'arguments@2'),
    ]
    MUTANTS = [   # (what breaks, file, its text, the broken text)
        ('let is the whole function\'s', 'short_names.js', "const t = n.kind === 'var' ? fnOf(s) : s;", 'const t = fnOf(s);'),
        ('typeof gives a pass', 'undeclared.js', 'if(r.b ||', "if(r.b || /typeof $/.test(code.slice(0, r.node.start)) ||"),
        ('arguments passes anywhere', 'undeclared.js', "r.name === 'arguments' && fns.some(f => f.start < r.node.start && r.node.end <= f.end)", "r.name === 'arguments'"),
        ('only the first line is kept', 'undeclared.js', 'out.get(r.name).add(', 'if(!out.get(r.name).size) out.get(r.name).add('),
    ]
    say = lambda got: got if isinstance(got, str) else ' '.join(f"{n}@{','.join(map(str, l))}" for n, l in got)
    wrong = lambda folder: [f'{what}: wanted "{want}", got "{got}"' for what, src, want in CASES for got in [say(names(src, True, folder))] if got != want]
    bad = wrong(PUBLISH)
    def eq(what, got, want):
        if got != want: bad.append(f'{what}: wanted {want!r}, got {got!r}')
    eq('lines in a page count from its top', say(names('<html>\n<script>\nnope;\n</script>')), 'nope@3')
    eq('a page with two scripts is refused', names('<script>a;</script><script src="x.js"></script>'), 'could not be read: one inline <script> expected, 2 script tags found')
    eq('eval is refused', names('eval("1")', True), 'could not be read: eval')
    eq('a listed name', problems('p', [['fetch', [1]]], {'fetch'}, {'fetch'}), [])
    eq('a listed name no longer used', problems('p', [], {'fetch'}, {'fetch'}), ['p: fetch is on the list and no longer used: take it off'])
    eq('a name that is not listed', [x.split(':')[2].strip() for x in problems('p', [['nope', [4, 9]]], {'fetch'}, set())], ['nope is never declared (also at line 9)'])
    eq('a script that can\'t be read is a problem', problems('p', 'could not be read: eval', set(), set()), ['p: could not be read: eval'])
    for what, f, a, b in MUTANTS:
        with tempfile.TemporaryDirectory() as d:
            for n in ('acorn.js', 'short_names.js', 'undeclared.js'): shutil.copy(os.path.join(PUBLISH, n), d)
            p = os.path.join(d, f); s = open(p, encoding='utf-8').read()
            if s.count(a) != 1: bad.append(f'mutant "{what}": its line is not in {f} exactly once'); continue
            with open(p, 'w', encoding='utf-8', newline='\n') as h: h.write(s.replace(a, b))
            if not wrong(d): bad.append(f'mutant "{what}": no case caught it')
    for b in bad: print('PROBLEM', b)
    print(f'UNDECLARED NAMES SELF-TEST: {len(CASES) + 7} cases, {len(MUTANTS)} mutants: {len(bad)} problems')
    return 1 if bad else 0


def main(argv):
    if '--self-test' in argv: return self_test()
    def text(p):
        with open(p, 'rb') as f: return f.read().decode('utf-8')
    page = next((a for a in argv if not a.startswith('--')), os.path.join(ROOT, 'index.html'))
    out = problems('index.html', names(text(page)), OUTSIDE | set(NOT_BROWSER), OUTSIDE | set(NOT_BROWSER))
    for f, extra in ALSO.items(): out += problems(f, names(text(os.path.join(ROOT, *f.split('/'))), f.endswith('.js')), OUTSIDE | extra, extra)
    for l in out: print('PROBLEM', l)
    print(f'UNDECLARED NAMES: index.html takes {len(OUTSIDE)} names from outside it, {len(ALSO)} more scripts read; {len(out)} problem{"" if len(out) == 1 else "s"}')
    return 1 if out else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
