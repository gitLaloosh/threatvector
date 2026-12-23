"""Every mutant's line is still on its page (build queue 129; Project doc roadmap/check-split-plan.md, section 3).

A page check proves that it can fail by breaking one line of the page on purpose (a mutant) and running again. When a page edit moves that line, the
check says so, but only when its turn comes: an hour or two into the long run. This reads the same lines out of the checks' code, without running them,
and looks for each on its page, in seconds.

    python3 -I tools/check_mutant_lines.py [index.html]    # ends "MUTANT LINES: N lines of M page checks; 0 problems"
    python3 -I tools/check_mutant_lines.py --self-test

Read: every list named like MUT..., and every list a loop goes through that says "mutant" in what it prints. An entry is (name, old text, new text, ...);
functions and None between the name and the old text are passed over, and [(old, new), ...] in its place is several lines changed at once. The old text
must be on the page exactly once. An entry it can't read is a problem, never passed over: write it in a form above, or name it below with the reason.
What this doesn't see: whether the broken page fails the check (only running it shows that), and a line that is there but no longer means the same.
"""
import ast, glob, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
# Lists with another order: the place of each old text in the entry
PLACES = {
    ('intel_bad_connection_check', 'MUT1'): slice(2, None, 2),   # (name, the case it must fail, old, new, old, new, ...)
    ('admin_page_check', 'MUTANTS'): slice(2, 3),                # (name, which page, old, new, case)
}
# Checks whose mutants can be on another page: the entry's second item says which
PAGES = {'admin_page_check': {'i': 'index.html', 'a': 'admin.html', 'raw': 'admin.html'}}
# Mutants written outside a list: how their old text starts. The whole text is read from the check, so only the start is kept twice
ALONE = {
    'sa_size_check': ('  return rows.sort((a, b) => b.last',),
    'eft_mutation_check': ('if(m.mutated) mutated[moduleId]', 'const lines = eftStripMutations(text)', 'const tag = line0.match('),
}
# Mutants with no line to look for, and why
NO_LINE = {
    ('intel_probe_check', 'the probe table empty'): 'replaces the whole INTEL_PROBES table, found by a pattern',
    ('intel_bad_connection_check', 'the limit far too short'): 'its line is in the copy whose waits the check has shortened, not on the page',
    ('combat_sites_fit_check', 'the chase speed as the orbit speed'): 'changes the data file, not the page',
    ('combat_sites_fit_check', "the Sleepers' missile multipliers left out"): 'changes the data file, not the page',
    ('combat_sites_fit_check', 'gas sites listed only in their first class'): 'changes the data file, not the page',
}
SAYS = re.compile(r'(?<!--no-)\bmutants?\b')   # not the option --no-mutants


class CantRead(Exception): pass


def value(n, names, depth=0):
    """What an expression made of plain texts, lists and the check's own constants is; anything else is None in a list, CantRead on its own."""
    if isinstance(n, ast.Constant): return n.value
    if isinstance(n, (ast.Tuple, ast.List)):
        out = []
        for e in n.elts:
            try: out.append(value(e, names, depth))
            except CantRead: out.append(None)
        return tuple(out)
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
        a, b = value(n.left, names, depth), value(n.right, names, depth)
        if type(a) is type(b) and isinstance(a, (str, tuple)): return a + b
    if isinstance(n, ast.Name) and depth < 9 and len(names.get(n.id, ())) == 1: return value(names[n.id][0], names, depth + 1)
    raise CantRead(ast.unparse(n)[:60])


def is_pair(x): return isinstance(x, tuple) and len(x) >= 2 and isinstance(x[0], str) and isinstance(x[1], str)


def old_texts(entry, place=None):
    """The old texts of one entry: (name, old, new, ...), (name, function, old, new), (name, [(old, new), ...]), (name, (old, new)) or a bare (old, new)."""
    if place is not None: got = entry[place]
    elif is_pair(entry) and len(entry) == 2: got = entry[:1]
    else:
        rest = [x for x in entry[1:] if x is not None]
        first = rest[0] if rest else None
        if isinstance(first, str) and len(rest) > 1 and isinstance(rest[1], str): got = (first,)
        elif is_pair(first) and len(first) == 2: got = first[:1]
        elif isinstance(first, tuple) and first and all(is_pair(p) for p in first): got = tuple(p[0] for p in first)
        else: got = ()
    if not got or not all(isinstance(x, str) and x for x in got): raise CantRead('no old and new text found in it')
    return got


class Check:
    """One page check's code: its lists of mutants, and the places where it speaks of a mutant outside any of them."""
    def __init__(self, name, text, no_line=()):
        self.name, self.tree, self.problems, self.lists = name, ast.parse(text), [], {}
        self.names, self.up, self.no_line = {}, {}, {w for n, w in no_line if n == name}
        for n in ast.walk(self.tree):
            for c in ast.iter_child_nodes(n): self.up[c] = n
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name): self.names.setdefault(n.targets[0].id, []).append(n.value)
        docs = {id(n.body[0].value) for n in ast.walk(self.tree) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr)}
        for k, vs in self.names.items():
            if re.search(r'MUT', k) and any(isinstance(v, (ast.List, ast.Tuple)) for v in vs): self.add(k)
        self.loose = [n for n in ast.walk(self.tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and SAYS.search(n.value) and id(n) not in docs and not self.looped(n)]

    def add(self, k):
        """Read the list k, with what the check does to it afterwards (k[3] = ..., k += [...])."""
        if k in self.lists: return
        self.lists[k] = got = []
        if len(self.names[k]) != 1: self.problems.append(f'{k} is written more than once: give each list its own name'); return
        v = self.names[k][0]
        if not isinstance(v, (ast.List, ast.Tuple)): self.problems.append(f'{k} is not a plain list'); return
        got += v.elts
        for n in ast.walk(self.tree):
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript) and getattr(n.targets[0].value, 'id', '') == k:
                try: got[ast.literal_eval(n.targets[0].slice)] = n.value
                except (ValueError, TypeError, IndexError): self.problems.append(f'{ast.unparse(n.targets[0])} = ... can\'t be followed')
            elif isinstance(n, ast.AugAssign) and getattr(n.target, 'id', '') == k:
                if isinstance(n.value, (ast.List, ast.Tuple)): got += n.value.elts
                else: self.problems.append(f'{ast.unparse(n)[:60]} can\'t be followed')
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and getattr(n.func.value, 'id', '') == k and n.func.attr in ('append', 'extend', 'insert', 'pop', 'remove'):
                self.problems.append(f'{k}.{n.func.attr}(...) can\'t be followed: write the list out')

    def looped(self, n):
        """Is this text inside a loop over mutants? Their list is read then."""
        found = False
        while n in self.up:
            n = self.up[n]
            if not isinstance(n, ast.For): continue
            todo = [n.iter]
            for x in todo:
                if isinstance(x, (ast.IfExp, ast.BinOp, ast.Call)): todo += ast.iter_child_nodes(x)
                elif isinstance(x, ast.Name) and self.names.get(x.id):
                    if x.id not in self.lists and self.mutants(self.names[x.id][0]): self.add(x.id)
                    found |= x.id in self.lists
                elif self.mutants(x): self.lists.setdefault(f'the list in line {x.lineno}', x.elts); found = True
        return found

    def mutants(self, v):
        """Does this list have an entry that reads as a mutant?"""
        if not isinstance(v, (ast.List, ast.Tuple)): return False
        for e in v.elts:
            try:
                x = value(e, self.names)
                if isinstance(x, tuple) and x and (x[0] in self.no_line or old_texts(x)): return True
            except (CantRead, TypeError): pass
        return False

    def entries(self):
        """(list, name, the entry's items) of every mutant."""
        for k, es in self.lists.items():
            for e in es:
                try: v = value(e, self.names)
                except CantRead: v = None
                if not isinstance(v, tuple) or not v: self.problems.append(f'{k}: {ast.unparse(e)[:80]} is no (name, old text, new text)'); continue
                yield k, str(v[0])[:80], v


def problems(checks, pages, places=PLACES, on=PAGES, alone=ALONE, no_line=NO_LINE):
    """checks {name: code}, pages {file: text} -> ([problem], how many lines looked for, in how many checks)."""
    out, lines, some, used = [], 0, 0, set()
    for name, text in sorted(checks.items()):
        if 'MUT' not in text and not SAYS.search(text) and name not in alone: continue
        c = Check(name, text, no_line); before = lines
        def look(what, old, page='index.html'):
            n = pages[page].count(old)
            if n != 1: out.append(f'{name}: mutant "{what}": its line is on {page} {n} times, not once: {old.strip()[:90]!r}')
        for k, what, v in c.entries():
            if (name, what) in no_line: used.add((name, what)); continue
            try: got, page = old_texts(v, places.get((name, k))), on[name].get(v[1]) if name in on else 'index.html'
            except CantRead as e: out.append(f'{name}: {k}: mutant "{what}" can\'t be read: {e}'); continue
            if page not in pages: out.append(f'{name}: mutant "{what}": which page is {v[1]!r}? (PAGES)'); continue
            for old in got: look(what, old, page)
            lines += len(got)
        for head in alone.get(name, ()):
            texts = {n.value for n in ast.walk(c.tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.startswith(head)}
            if len(texts) != 1: out.append(f'{name}: {len(texts)} texts in it start with {head!r}, not one (ALONE)'); continue
            look(head, texts.pop()); lines += 1
        used |= {(name, w) for w in c.no_line for n in c.loose if w in n.value}
        loose = [n for n in c.loose if not any(w in n.value for w in c.no_line)]
        if loose and name not in alone: out.append(f'{name}: line {loose[0].lineno} speaks of a mutant that is in no list this can read: put it in one, or in ALONE')
        out += [f'{name}: {p}' for p in c.problems]; some += lines > before
    out += [f'{n}: named in ALONE, but the check is gone' for n in sorted(set(alone) - set(checks))]
    out += [f'{n}: "{w}" is named in NO_LINE, but it isn\'t there' for n, w in sorted(set(no_line) - used)]
    return out, lines, some


def self_test():
    bad = []
    page = 'one();\ntwo();\ntwo();\nif(a) b();\nlast();\n'; pages = {'index.html': page, 'admin.html': 'admin();\n'}
    def eq(what, code, want, n=None, **o):
        """want: a word of each problem, in order; n: how many lines were looked for."""
        o = {'places': {}, 'on': {}, 'alone': {}, 'no_line': {}, **o}; got, lines, _ = problems({'x_check': code} if isinstance(code, str) else code, pages, **o)
        if len(got) != len(want) or any(w not in g for w, g in zip(want, got)) or n is not None and lines != n: bad.append(what); print(f'PROBLEM {what}: got {got}, {lines} lines; want {want}, {n}')
    loop = "\nfor name, old, new in MUTANTS: print(f'FAIL mutant {name}')"
    eq('a line that is there once', "MUTANTS = [('a', 'one();', '')]" + loop, [], 1)
    eq('a line that is gone', "MUTANTS = [('a', 'one();', ''), ('b', 'gone();', '')]" + loop, ['mutant "b": its line is on index.html 0 times'], 2)
    eq('a line that is there twice', "MUTANTS = [('a', 'two();', '')]" + loop, ['2 times'], 1)
    eq('a line break in it', "MUTANTS = [('a', 'two();\\nif(a)', '')]" + loop, [], 1)
    eq('a function before it', "MUTANTS = [('a', case1, 'gone();', '')]" + loop, ['0 times'], 1)
    eq('several lines at once', "MUTANTS = [('a', [('one();', ''), ('gone();', '')], ('x',))]" + loop, ["'gone();'"], 2)
    eq('texts put together, a constant', "OLD = 'gone' + '();'\nMUTANTS = [('a', OLD, '')]" + loop, ["'gone();'"], 1)
    eq('an entry replaced further down', "MUTANTS = [('a', 'gone();', ''), ('b', 'one();', '')]\nMUTANTS[0] = ('a', 'last();', '')" + loop, [], 2)
    eq('entries added further down', "MUTANTS = [('a', 'one();', '')]\nMUTANTS += [('b', 'gone();', '')]" + loop, ['mutant "b"'], 2)
    eq('an append is not followed: said', "MUTANTS = [('a', 'one();', '')]\nMUTANTS.append(('b', 'gone();', ''))" + loop, ['append'], 1)
    eq('a list written twice: said', "MUTANTS = [('a', 'one();', '')]\nMUTANTS = [('b', 'gone();', '')]" + loop, ['more than once'], 0)
    eq('an old text worked out when it runs: said', "MUTANTS = [('a', find(PAGE), 'x();')]" + loop, ["can't be read"], 0)
    eq('an old text that is empty: said', "MUTANTS = [('a', '', 'x();')]" + loop, ["can't be read"], 0)
    eq('an entry of no known form: said', "MUTANTS = [('a', 'one();', ''), make('b')]" + loop, ['is no (name'], 1)
    eq('a list of another name', "CASES = [('a', fn, [('gone();', '')])]\nfor name, fn, muts in CASES:\n  for a, b in muts: check(x, f'{name}: mutant fails it')", ['0 times'], 1)
    eq('a list in the loop itself', "for a, b in [('gone();', '')]:\n  check(x, 'the mutant fails it')", ['0 times'], 1)
    eq('names and pairs in the loop itself', "A = ('gone();', '')\nfor name, (a, b) in (('first', A), ('second', ('one();', ''))):\n  check(x, 'the mutant fails it')", ['0 times'], 2)
    eq('a list only run when asked', "MUTANTS = [('a', 'gone();', '')]\nfor name, a, b in ([] if quick else MUTANTS): print('mutant')", ['0 times'], 1)
    eq('a mutant in no list: said', "bad = PAGE.replace('one();', '')\ncheck(run(bad), 'the mutant fails it')", ['speaks of a mutant'], 0)
    eq('a mutant in a loop over something else: said', "for w in (390, 1440):\n  check(run(bad, w), 'the mutant fails it')", ['speaks of a mutant'], 0)
    eq('and over a named list of something else: said', "WS = (390, 1440)\nfor w in WS:\n  check(run(bad, w), 'the mutant fails it')", ['speaks of a mutant'], 0)
    eq('only the description speaks of mutants', '"""The mutants are in y_check."""\nrun()', [], 0)
    eq('a comment too', '# no mutant here\nrun()', [], 0)
    A = {'x_check': ('gone',)}
    eq('one named by its start', "bad = PAGE.replace('gone();', '')\ncheck(run(bad), 'the mutant fails it')", ['0 times'], 1, alone=A)
    eq('one named by a start that is not in the check', "check(run(bad), 'the mutant fails it')", ['0 texts in it'], 0, alone=A)
    eq('one named for a check that is gone', {}, ['the check is gone'], 0, alone=A)
    N = {('x_check', 'a'): 'why'}
    eq('one with no line', "MUTANTS = [('a', None, None), ('b', 'one();', '')]" + loop, [], 1, no_line=N)
    eq('one with no line that is not there any more', "MUTANTS = [('b', 'one();', '')]" + loop, ['NO_LINE'], 1, no_line=N)
    eq('one with no line, in no list or in a list of its own', "check(run(other), 'mutant \"a\" fails')\nfor name, d in (('b', DATA),): check(run(d), f'mutant {name} fails')", [], 0, no_line={**N, ('x_check', 'b'): 'why'})
    eq('the option --no-mutants', "if '--no-mutants' not in sys.argv: run()", [], 0)
    W = {'x_check': {'i': 'index.html', 'a': 'admin.html'}}; P = {('x_check', 'MUTANTS'): slice(2, 3)}
    eq('on another page', "MUTANTS = [('a', 'a', 'admin();', ''), ('b', 'i', 'admin();', ''), ('c', 'z', 'one();', '')]" + loop, ['"b": its line is on index.html 0', "which page is 'z'"], 2, on=W, places=P)
    eq('old and new by turns after the case', "MUTANTS = [('a', 'the case', 'one();', '', 'gone();', '')]" + loop, ["'gone();'"], 2, places={('x_check', 'MUTANTS'): slice(2, None, 2)})
    print(f'MUTANT LINES SELF-TEST: {len(bad)} problems'); return 1 if bad else 0


def main(argv):
    if '--self-test' in argv: return self_test()
    html = next((a for a in argv if not a.startswith('--')), os.path.join(ROOT, 'index.html'))
    read = lambda f: open(f, encoding='utf-8').read()
    pages = {'index.html': read(html), 'admin.html': read(os.path.join(os.path.dirname(os.path.abspath(html)), 'admin.html'))}
    out, lines, some = problems({os.path.basename(f)[:-3]: read(f) for f in glob.glob(os.path.join(ROOT, 'tools', 'page_checks', '*_check.py'))}, pages)
    for l in out: print('PROBLEM', l)
    print(f'MUTANT LINES: {lines} lines of {some} page checks; {len(out)} problems')
    return 1 if out else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
