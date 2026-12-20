"""A lesson's advice must not name code that is gone (build queue 098; the owner, 2026-12-12: "add it"; LESSON #178).

    PYFA_SRC=<pyfa> python3 -I tools/check_lessons_names.py [repo root]   -> 'LESSONS NAMES: ... 0 problems' (exit 1 otherwise)
    python3 -I tools/check_lessons_names.py --self-test                    -> 'LESSONS NAMES self-test: ok'

Why: the 2026-12-12 review of LESSONS_LEARNED.md found advice naming functions, tools and files that had been renamed or never existed
(`hmSlowHtml` kept alive only by a comment, `run_eft.mjs`, `diffall`, `.pf-hit`). A rename in a delivery that leaves a lesson's advice
naming something gone now fails here, and the lesson is fixed in the same pull request.

What is read (the rest is history and isn't checked):
  * each entry's "Do this instead" bullet (with its sub-lines), the Index and the Checklist; an entry or Index line marked
    "Superseded by #n" (not "Partly") is skipped whole;
  * in those, every `backticked` span: a repo path (has a "/" or a file extension), a CSS selector (`.x`, `#x`, `button.x`), a call
    (`name(`), and every identifier in it that looks like code (a capital inside, an underscore, or ALL CAPS: `hmSlow`, `SSO_SITES`);
    in the Checklist also every plain word or phrase (so a plain-word tool such as `diffall` is caught there).
Where a name counts as still there (the owner at the build review, 2026-12-20: "Code only (Recommended)"): the code alone, with its
comments taken out: index.html, admin.html, tools/, server/, regression_suite/, browser-extension/ and .github/ (JS // and /* */,
Python # and docstrings, HTML <!-- -->, CSS /* */), plus tools' JSON other than the baselines. CLAUDE.md and other prose don't count:
they go stale like the lessons do. A path counts when git tracks it (whole, as a file name, as the end of a path or as a folder) or the code uses it (an address).
pyfa's names and paths are looked up in pyfa itself, PYFA_SRC (the owner: "Look them up in PYFA_SRC (Recommended)"), so a file that
moves in a pyfa update fails here; the tool refuses to run without PYFA_SRC, as the other pyfa checks do (`run_checks.py` always has it).
Names from outside both (zKillboard's, the device tools') are in ALLOW, each with why.
"""
import sys, os, re, io, subprocess, tokenize, tempfile, shutil

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CODE_ROOTS = ('index.html', 'admin.html', 'tools/', 'server/', 'regression_suite/', 'browser-extension/', '.github/')
CODE_EXT = ('.html', '.js', '.mjs', '.py', '.css', '.json', '.yml', '.yaml', '.cmd')
FILE_EXT = r'(py|mjs|js|json|md|html|css|toml|txt|yml|yaml|cmd|svg|png|csv)'
ALLOW = {   # names a lesson's advice may name that live outside this repo and pyfa: each with why
    'sequence.json': "zKillboard's live feed (R2Z2) index file, read over the network",
    'stagedPath': "the device bridge tool's own field (device_stage_files' result)",
    'file_uuid': "the SendUserFile tool's own field",
    'tools/pii_terms.local.txt': "git-ignored on purpose: the names list stays on each computer and in the Project (LESSON #90)",
    'hooksPath': "git's own setting (`git config core.hooksPath tools/git-hooks`)",
    'on_close': "Playwright's socket-route handler, which LESSON #193 says not to set",
}
STRIP = True   # take comments out of the code before looking (the self-test turns it off to prove the comment case depends on it)


# ---------------------------------------------------------------- comments out of the code
def strip_js(s):
    """JS without // and /* */ comments; strings, templates and regex literals kept (their text can hold // or quotes)."""
    out, i, n, stack = [], 0, len(s), []   # stack: '`' while inside a template, '{' for a ${ ... } inside one

    def regex_ok(k):
        j = k - 1
        while j >= 0 and s[j] in ' \t\r\n': j -= 1
        if j < 0 or s[j] in '(,=:[!&|?{};+-*%<>~^': return True
        m = re.search(r'([A-Za-z_$][\w$]*)$', s[max(0, j - 12):j + 1])
        return bool(m and m.group(1) in ('return', 'typeof', 'case', 'do', 'else', 'in', 'of', 'new', 'delete', 'void', 'throw', 'yield', 'await'))
    while i < n:
        c = s[i]
        if stack and stack[-1] == '`':   # inside a template's text
            if c == '\\': out.append(s[i:i + 2]); i += 2; continue
            if c == '`': stack.pop(); out.append(c); i += 1; continue
            if s.startswith('${', i): stack.append('{'); out.append('${'); i += 2; continue
            out.append(c); i += 1; continue
        if s.startswith('//', i):
            j = s.find('\n', i); i = n if j < 0 else j; continue
        if s.startswith('/*', i):
            j = s.find('*/', i + 2); i = n if j < 0 else j + 2; out.append(' '); continue
        if c in '\'"':
            j = i + 1
            while j < n and s[j] != c and s[j] != '\n': j += 2 if s[j] == '\\' else 1
            out.append(s[i:j + 1]); i = j + 1; continue
        if c == '`': stack.append('`'); out.append(c); i += 1; continue
        if c == '{' and stack: stack.append('{')
        if c == '}' and stack and stack[-1] == '{':
            stack.pop()
            if stack and stack[-1] == '`': out.append(c); i += 1; continue
        if c == '/' and regex_ok(i):
            j, cls = i + 1, False
            while j < n and s[j] != '\n':
                if s[j] == '\\': j += 2; continue
                if s[j] == '[': cls = True
                elif s[j] == ']': cls = False
                elif s[j] == '/' and not cls: break
                j += 1
            out.append(s[i:j + 1]); i = j + 1; continue
        out.append(c); i += 1
    return ''.join(out)


def strip_py(s):
    """Python without # comments and docstrings (a string standing alone as a statement); other strings kept."""
    keep, prev = [], tokenize.NEWLINE
    try:
        for t in tokenize.generate_tokens(io.StringIO(s).readline):
            if t.type == tokenize.COMMENT: continue
            if t.type == tokenize.STRING and prev in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.NL): continue
            if t.type not in (tokenize.NL, tokenize.COMMENT): prev = t.type
            keep.append(t.string)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return re.sub(r'(?m)#.*$', '', s)
    return ' '.join(keep)


def strip_css(s): return re.sub(r'/\*.*?\*/', ' ', s, flags=re.S)


def strip_html(s):
    parts, pos = [], 0
    for m in re.finditer(r'<(script|style)\b[^>]*>(.*?)</\1>', s, re.S | re.I):
        parts.append(re.sub(r'<!--.*?-->', ' ', s[pos:m.start()], flags=re.S))
        parts.append(strip_js(m.group(2)) if m.group(1).lower() == 'script' else strip_css(m.group(2)))
        pos = m.end()
    parts.append(re.sub(r'<!--.*?-->', ' ', s[pos:], flags=re.S))
    return '\n'.join(parts)


def strip_code(path, s):
    if not STRIP: return s
    ext = os.path.splitext(path)[1].lower()
    if ext == '.html': return strip_html(s)
    if ext in ('.js', '.mjs'): return strip_js(s)
    if ext == '.py': return strip_py(s)
    if ext == '.css': return strip_css(s)
    if ext in ('.yml', '.yaml'): return re.sub(r'(?m)(^|\s)#.*$', r'\1', s)
    if ext == '.cmd': return re.sub(r'(?im)^\s*(rem\b|::).*$', '', s)
    return s


def code_corpus(files):
    """files: {path: text}. The code's text, comments out, as one string."""
    out = []
    for p, s in files.items():
        if p == 'LESSONS_LEARNED.md' or not p.startswith(CODE_ROOTS) or not p.lower().endswith(CODE_EXT): continue
        if p.endswith('.json') and 'baseline' in os.path.basename(p): continue   # old code text kept for the comparison, not code
        out.append(strip_code(p, s))
    return '\n'.join(out)


# ---------------------------------------------------------------- what the lessons' advice names
def scopes(L):
    """(label, text) for each part read: the Index, the Checklist and each live entry's "Do this instead"."""
    out = []
    m = re.search(r'^## Index \(read this first\)\n(.*?)\n---\n', L, re.M | re.S)
    if m:
        for ln in m.group(1).splitlines():
            if ln.startswith('- #') and '**Superseded by' not in ln: out.append(('Index ' + ln.split(' ', 2)[1], ln))
    m = re.search(r'^## Checklist[^\n]*\n(.*?)(?=^---$|^# )', L, re.M | re.S)
    if m: out.append(('Checklist', m.group(1)))
    heads = list(re.finditer(r'^## (\d+)\. .*$', L, re.M))
    for k, h in enumerate(heads):
        end = heads[k + 1].start() if k + 1 < len(heads) else len(L)
        body = L[h.end():end]
        nxt = re.search(r'^#{1,2} ', body, re.M)
        if nxt: body = body[:nxt.start()]
        if re.match(r'\s*> \*\*Superseded by', body): continue
        for d in re.finditer(r'^- \*\*Do this instead[^\n]*(?:\n(?!- \*\*|\n)[^\n]*)*', body, re.M):
            out.append((f'#{h.group(1)} Do this instead', d.group(0)))
    return out


CODEY = re.compile(r'[a-z][A-Z]|_|^[A-Z][A-Z0-9]{2,}$')
KEYWORDS = {'if', 'for', 'while', 'switch', 'return', 'function', 'catch', 'await', 'typeof', 'new', 'print', 'len', 'str', 'int', 'list'}


def names_in(span, checklist):
    """[(kind, name)] a backticked span names: kind 'path', 'class', 'id', 'name' or 'phrase'."""
    t = span.strip()
    if not t or '<' in t or '#n' in t or re.search(r'\.\.\.|…', t): return []
    if re.fullmatch(r'[\w.@-]+(/[\w.@ -]+)+/?|[\w.@-]+/|[\w.-]+\.' + FILE_EXT, t) and not t.startswith(('http', '/')):
        return [('path', t)]
    if re.fullmatch(r'[a-z]*((\.|#)[A-Za-z][\w-]*)+', t) and re.search(r'[.#]', t):
        return [('class' if p[0] == '.' else 'id', p[1:]) for p in re.findall(r'[.#][A-Za-z][\w-]*', t)]
    out, bare = [], re.sub(r"'[^']*'|\"[^\"]*\"", ' ', t)
    for c in re.findall(r'(?<![\w$.])([A-Za-z_$][\w$]{2,})\s*\(', bare):
        if c not in KEYWORDS: out.append(('name', c))
    for w in re.findall(r'(?<![\w$])[A-Za-z_$][\w$]*', bare):
        if CODEY.search(w) and ('name', w) not in out: out.append(('name', w))
    if checklist and not out and not t.startswith('-'):
        out.append(('phrase', t))
    return out


# ---------------------------------------------------------------- looking them up
class Where:
    def __init__(self, files, pyfa):
        self.paths = set(files)
        self.bases = {os.path.basename(p) for p in files}
        self.dirs = {p.rsplit('/', i)[0] + '/' for p in files for i in range(1, p.count('/') + 1)}
        self.code = code_corpus(files)
        self.pyfa, self._pyfa_files, self._pyfa_code = pyfa, None, None
        self.pyfa_hits = 0

    def _pyfa_load(self):
        if self._pyfa_files is not None: return
        self._pyfa_files, code = set(), []
        for dp, dn, fn in os.walk(self.pyfa):
            dn[:] = [d for d in dn if not d.startswith('.')]
            for f in fn:
                rel = os.path.relpath(os.path.join(dp, f), self.pyfa).replace(os.sep, '/')
                self._pyfa_files.add(rel)
                if f.endswith('.py'):
                    try: code.append(open(os.path.join(dp, f), encoding='utf-8', errors='ignore').read())
                    except OSError: pass
        self._pyfa_code = '\n'.join(code)

    def in_repo(self, kind, x):
        if kind == 'path':
            x = x.rstrip('/')
            return (x in self.paths or x in self.bases or any(p.endswith('/' + x) for p in self.paths) or (x + '/') in self.dirs
                    or x in self.code)   # an address the code uses (ESI's `universe/types`), not a file
        if kind in ('class', 'id'): return bool(re.search(r'(?<![\w-])' + re.escape(x) + r'(?![\w-])', self.code))
        if kind == 'phrase': return bool(re.search(r'(?<![\w-])' + re.escape(x) + r'(?![\w-])', self.code)) or x in self.bases
        return all(re.search(r'(?<![\w$])' + re.escape(p) + r'(?![\w$])', self.code) for p in x.split('.') if p)

    def in_pyfa(self, kind, x):
        self._pyfa_load()
        if kind == 'path':
            x = x.rstrip('/')
            return x in self._pyfa_files or any(p.endswith('/' + x) or p == x or p.startswith(x + '/') for p in self._pyfa_files)
        return all(re.search(r'(?<![\w$])' + re.escape(p) + r'(?![\w$])', self._pyfa_code) for p in x.split('.') if p)

    def found(self, kind, x):
        if x in ALLOW: return True
        if self.in_repo(kind, x): return True
        if self.pyfa and os.path.isdir(self.pyfa):
            if self.in_pyfa(kind, x): self.pyfa_hits += 1; return True
        return False


def check(L, files, pyfa):
    w, problems, n = Where(files, pyfa), [], 0
    for label, text in scopes(L):
        for span in re.findall(r'`([^`]{1,200})`', text):   # a span may wrap onto the next line, as markdown allows
            span = re.sub(r'\s+', ' ', span)
            for kind, x in names_in(span, label == 'Checklist'):
                n += 1
                if not w.found(kind, x):
                    where = 'git' if kind == 'path' else 'the code (comments don\'t count)'
                    problems.append(f'{label}: `{span}` names {kind} "{x}", which is not in {where}' + (' or pyfa' if pyfa else ''))
    return problems, n, w


def repo_files(root):
    ls = subprocess.run(['git', '-C', root, 'ls-files'], capture_output=True, text=True, check=True).stdout.split('\n')
    files = {}
    for p in ls:
        if not p: continue
        if p.startswith(CODE_ROOTS) and p.lower().endswith(CODE_EXT):
            try: files[p] = open(os.path.join(root, p), encoding='utf-8', errors='ignore').read()
            except OSError: files[p] = ''
        else: files[p] = ''
    return files


# ---------------------------------------------------------------- self-test
def self_test():
    global STRIP
    pyfa = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(pyfa, 'eos', 'saveddata'))
        open(os.path.join(pyfa, 'eos', 'saveddata', 'fit.py'), 'w').write('class Fit:\n    def __generateDrain(self): pass\n')
        files = {'index.html': '<script>function livePart(){ return 1; } // goneInComment()\n/* oldName() */ const SSO_SITES = 1;</script>'
                               '<style>.kept-cls{color:red} /* .gone-cls */</style><!-- #goneId --><div id="keptId"></div>',
                 'tools/x_tool.py': '"""docName in a docstring"""\n# pyComment\ndef run(): return "inString"\n',
                 'regression_suite/dump_results.mjs': '', 'CLAUDE.md': 'onlyInDocs() is described here'}

        def lesson(do, happened='x', checklist='1. Run `tools/x_tool.py`.', extra=''):
            return ('## Index (read this first)\n- #1 Title one.\n\n---\n## Checklist (in this order)\n' + checklist + '\n\n---\n'
                    '## 1. Title one\n\n- **What happened:** ' + happened + '\n- **Do this instead:** ' + do + '\n' + extra)
        cases = [   # (what, lessons text, files, pyfa, problems expected)
            ('a live name, path and class pass', lesson('use `livePart()`, `SSO_SITES`, `.kept-cls`, `#keptId` and `tools/x_tool.py`'), files, None, 0),
            ('a missing function in the advice fails', lesson('call `missingFn()`'), files, None, 1),
            ('the same name only in "What happened" passes (history)', lesson('ok', happened='we called `missingFn()`'), files, None, 0),
            ('a name only in a JS comment fails', lesson('use `goneInComment()`'), files, None, 1),
            ('a name only in a block comment fails', lesson('use `oldName()`'), files, None, 1),
            ('a class only in a CSS comment fails', lesson('style `.gone-cls`'), files, None, 1),
            ('an id only in an HTML comment fails', lesson('find `#goneId`'), files, None, 1),
            ('a name only in a Python docstring fails', lesson('use `docName`'), files, None, 1),
            ('a name only in a Python comment fails', lesson('use `pyComment`'), files, None, 1),
            ('a name only in CLAUDE.md fails (prose goes stale too)', lesson('use `onlyInDocs()`'), files, None, 1),
            ('a missing repo file fails', lesson('see `run_eft.mjs`'), files, None, 1),
            ('a span wrapped onto the next line is read', lesson('first `goneWrapped\n  Name` then'), files, None, 1),
            ('a pyfa path found in PYFA_SRC passes', lesson('read `eos/saveddata/fit.py` and `Fit.__generateDrain`'), files, pyfa, 0),
            ('a pyfa path gone from PYFA_SRC fails', lesson('read `eos/utils/gone.py`'), files, pyfa, 1),
            ('an allow-listed outside name passes', lesson('read `sequence.json`'), files, None, 0),
            ('a plain-word tool in the Checklist fails', lesson('ok', checklist='11. Diff the builds (`diffall`).'), files, None, 1),
            ('a plain word in the Checklist that is in the code passes', lesson('ok', checklist='11. Run (`regression_suite/dump_results.mjs`) and `run`.'), files, None, 0),
            ('a fully superseded entry is skipped', lesson('call `missingFn()`').replace('## 1. Title one\n\n', '## 1. Title one\n\n> **Superseded by #2.** x\n\n'), files, None, 0),
            ('a partly superseded entry is still read', lesson('call `missingFn()`').replace('## 1. Title one\n\n', '## 1. Title one\n\n> **Partly superseded by #2.** x\n\n'), files, None, 1),
            ('the advice\'s sub-lines are read too', lesson('first line\n  then `missingFn()` on the next'), files, None, 1),
            ('the next bullet after the advice is not', lesson('ok', extra='- **Again:** `missingFn()`\n'), files, None, 0),
        ]
        bad = []
        for what, L, f, py, want in cases:
            got = len(check(L, f, py)[0])
            if got != want: bad.append(f'{what}: {got} problems, expected {want}')
        STRIP = False   # the mutant: with comments left in, the comment cases must pass, so the cases above depend on stripping
        try:
            for what, L, f, py, want in cases:
                if 'comment' in what or 'docstring' in what:
                    if len(check(L, f, py)[0]) != 0: bad.append(f'mutant (comments left in) not caught by: {what}')
        finally:
            STRIP = True
        for b in bad: print('SELF-TEST', b)
        print(f'LESSONS NAMES self-test ({len(cases)} cases): ' + ('ok' if not bad else f'{len(bad)} failed'))
        return not bad
    finally:
        shutil.rmtree(pyfa, ignore_errors=True)


def main(argv):
    if '--self-test' in argv: return 0 if self_test() else 1
    root = next((a for a in argv if not a.startswith('--')), ROOT)
    L = open(os.path.join(root, 'LESSONS_LEARNED.md'), encoding='utf-8').read()
    pyfa = os.environ.get('PYFA_SRC') or ''
    if not os.path.isdir(os.path.join(pyfa, 'eos')):
        print('LESSONS NAMES: needs PYFA_SRC (a pyfa checkout at tools/pyfa_core_manifest.json\'s commit): not checked; 1 problems')
        return 1
    problems, n, w = check(L, repo_files(root), pyfa)
    for p in problems: print('PROBLEM', p)
    print(f'LESSONS NAMES: {n} names in the advice, Index and Checklist ({w.pyfa_hits} found in pyfa); {len(problems)} problems')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
