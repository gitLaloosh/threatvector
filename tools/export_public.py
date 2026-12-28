"""The public copy of the source: the files in PUBLIC, checked, for https://github.com/gitLaloosh/threatvector-source (build queue 126;
roadmap/public-repo-plan.md). The footer links there; this repository's plans, history, lessons and checks aren't in it.

    python3 -I tools/export_public.py --out <new folder>        writes the public files there
    python3 -I tools/export_public.py --into <clone of it>      the same, replacing what the clone holds, and commits; the push is by hand
    python3 -I tools/export_public.py --self-test

Run it from the commit being delivered. Refused, with nothing written, when: a listed file is missing or has a change that isn't committed;
check_pii.py finds anything (the names list must be there: tools/pii_terms.local.txt); a file quotes the owner (say what was decided, in
other words); an exported tool imports one that isn't exported; or
the exported folder, building the site by itself, gives anything but the site this repository gives. The commit says the version and nothing
else, by "Threat Vector", its time in UTC, whatever git and this machine are set to: no name, time zone, branch, pull request or private
message goes along.
"""
import ast, bisect, filecmp, os, re, shutil, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))

# The one list. A name ending in "/" is a folder with all git tracks in it; anything not here stays private.
PUBLIC = (
    'index.html', 'admin.html', '404.html', 'favicon.svg', 'favicon-32.png', 'apple-touch-icon.png', 'img/', 'data/',   # the site
    'LICENSE', 'NOTICE.md', 'PYFA_CORE.md', 'DEVIATIONS.md',
    'tools/publish.py', 'tools/csp_hash.py', 'tools/site_build.sh',   # what makes the served page
    'tools/publish/acorn.js', 'tools/publish/acorn-LICENSE', 'tools/publish/strip_js.js', 'tools/publish/short_names.js',
    'tools/gen_cyno_table.py', 'tools/gen_ewar_table.py', 'tools/gen_fighter_ability_icons.py', 'tools/gen_hull_damage_table.py',   # what makes the tables in it
    'tools/gen_implant_table.py', 'tools/gen_intel_tables.py', 'tools/gen_mode_table.py', 'tools/gen_module_state_tables.py',
    'tools/gen_projected_table.py', 'tools/gen_resist_table.py', 'tools/gen_self_active_table.py', 'tools/gen_speed_table.py',
    'tools/gen_sync_table.py', 'tools/gen_weapon_range_table.py', 'tools/gen_wh_sites.py', 'tools/gen_wh_statics.py', 'tools/gen_wh_table.py',
    'tools/jump_table_update.py', 'tools/sde_change_report.py', 'tools/check_game_data_pending.py',
    'tools/pyfa_effects.py', 'tools/pyfa_sde.py', 'tools/pyfa_core_manifest.json', 'tools/check_pyfa_core.mjs',   # what those import or read
    'tools/speed_prop_effects.sha256', 'tools/wh_sites.txt',
    'browser-extension/', 'server/',   # the owner's picks, 2026-12-22
)
NOT_PUBLIC = ('server/test/',)                      # tests and checks stay private
MOVED = {'public/README.md': 'README.md', 'public/gitignore.txt': '.gitignore'}   # written for the public copy: its place here -> its place there
NOT_TABLES = {'tools/gen_errors_md.py'}             # a gen_ tool that makes a private document, not a table in the page
REPO = 'gitLaloosh/threatvector-source'
KILL_NUMBER = re.compile(r'(?:zkb|kill(?:mail)?s?|loss)[^\n0-9]{0,40}(1\d{8})(?!\d)', re.I)   # a real killmail names its pilot, and it may be the owner's
# The owner's own words stay private (the owner, 2026-12-28): what was decided may be said, never quoted from him. Comment lines are joined first.
FOLD = re.compile(r'[ \t]*\r?\n[ \t]*(?://+|\*(?!/)|#+)?[ \t]*')
HIS_WORDS = (re.compile(r'\bthe owner\b(?! of)(?:[^"“`<>{}()]|\([^()"“]{0,60}\)){0,80}(?::|->)\s*\\?["“\'‘]', re.I),            # the owner ...: "..."
             re.compile(r'\("(?:yes|sure|ok|okay|go|fair|agreed|confirmed|both fine)\b[^"]{0,20}"\)', re.I),   # a short answer of his
             re.compile(r'"[^"\\`<>{}=]{0,80}(?<![-\w])(?:please(?! use one| try again)|we should|we need|we want|doesnt|didnt|cant|make sure|could we)(?![-\w])[^"`<>{}=]*"'),
             re.compile(r'\[stated\]|\(Recommended\)"', re.I),                          # the private notes' mark, and an answer picked from a list
             re.compile(r'["“](?:[^"“”\\`<>{}=]{0,80}[ (])?(?:i|i\'m|i\'d|i\'ll|let\'s|can (?:we|you)|dont|wont) [^"“”`<>{}=]{3,}["”]'))   # as he types
WHO = ('Threat Vector', 'noreply@threatvector.space')


class ExportError(Exception):
    pass


def git(args, cwd, env=None):
    r = subprocess.run(['git'] + args, cwd=cwd, capture_output=True, env=env)
    if r.returncode: raise ExportError(f'git {args[0]}: ' + r.stderr.decode('utf-8', 'replace').strip()[:300])
    return r.stdout.decode('utf-8')


def listed(names):
    """{path here: path there} for the public files among these names; a list entry nothing answers to is refused."""
    out = {f: f for f in names if any(f.startswith(x) if x.endswith('/') else f == x for x in PUBLIC) and not f.startswith(NOT_PUBLIC)}
    gone = [x for x in PUBLIC if not any(f.startswith(x) if x.endswith('/') else f == x for f in out)] + [f for f in MOVED if f not in names]
    if gone: raise ExportError('listed, but not here: ' + ', '.join(gone))
    out.update(MOVED)
    return out


def unlisted_tables(names):
    """Generators neither public nor named private: a new one has to be decided on, or the page's tables have no source."""
    return sorted(f for f in names if re.fullmatch(r'tools/gen_\w+\.py', f) and f not in PUBLIC and f not in NOT_TABLES)


def missing_imports(folder):
    """[(tool, the tool of ours it imports that isn't there)]"""
    ours = {f[:-3] for f in os.listdir(HERE) if f.endswith('.py')}
    out, tools = [], os.path.join(folder, 'tools')
    for f in sorted(os.listdir(tools)):
        if not f.endswith('.py'): continue
        with open(os.path.join(tools, f), encoding='utf-8') as h: tree = ast.parse(h.read())
        used = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import): used |= {a.name.split('.')[0] for a in n.names}
            elif isinstance(n, ast.ImportFrom) and n.module: used.add(n.module.split('.')[0])
        out += [(f, m) for m in sorted(used & ours) if not os.path.isfile(os.path.join(tools, m + '.py'))]
    return out


def personal(folder, terms):
    """What check_pii.py refuses in the folder ([]: nothing). No names list is a refusal: the names weren't looked for."""
    env = dict(os.environ, PII_TERMS=terms, PII_REVIEWED=os.path.join(HERE, 'pii_reviewed_images.json'))
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'check_pii.py'), folder], capture_output=True, env=env)
    lines = r.stdout.decode('utf-8', 'replace').splitlines()
    if not lines: return ['check_pii.py did not run: ' + r.stderr.decode('utf-8', 'replace').strip()[-200:]]
    bad = [l for l in lines if l.startswith('PII ')]
    if 'names were not checked' in lines[-1]: bad.append('the names list is not here (tools/pii_terms.local.txt), so no name was looked for')
    if r.returncode and not bad: bad.append(lines[-1])
    for f in sorted(all_files(folder)):
        try:
            with open(os.path.join(folder, f), encoding='utf-8') as h: text = h.read()
        except UnicodeDecodeError: continue
        bad += [f"PII  {f}:{text.count(chr(10), 0, m.start()) + 1}: a killmail's number, which leads to its pilot: {m.group(1)}" for m in KILL_NUMBER.finditer(text)]
    return bad


def quotes(folder):
    """Where a public file quotes the owner ([]: nowhere)."""
    bad = []
    for f in sorted(all_files(folder)):
        try:
            with open(os.path.join(folder, f), encoding='utf-8') as h: raw = h.read()
        except UnicodeDecodeError: continue
        text, ends, cut = FOLD.sub(' ', raw), [], 0
        for m in FOLD.finditer(raw): ends.append(m.start() - cut); cut += len(m.group(0)) - 1   # where each line ends in the joined text
        bad += [f'{f}:{1 + bisect.bisect_left(ends, m.start())}: ...{text[max(0, m.start() - 20):m.end() + 40]}...' for rx in HIS_WORDS for m in rx.finditer(text)]
    return bad


def build(folder, out):
    r = subprocess.run([sys.executable, '-I', os.path.join(folder, 'tools', 'publish.py'), '--out', out], capture_output=True)
    if r.returncode: raise ExportError(f'publish.py in {folder}: ' + r.stdout.decode('utf-8', 'replace').strip()[-300:])


def all_files(folder):
    return {os.path.relpath(os.path.join(d, f), folder).replace(os.sep, '/') for d, dirs, fs in os.walk(folder) if '.git' not in d.split(os.sep) for f in fs}


def differences(a, b):
    """Files of two built sites that differ. CNAME is GitHub Pages' own, and isn't in the public copy."""
    fa, fb = all_files(a) - {'CNAME'}, all_files(b) - {'CNAME'}
    return sorted(fa ^ fb) + sorted(f for f in fa & fb if not filecmp.cmp(os.path.join(a, f), os.path.join(b, f), shallow=False))


def make(folder, terms, committed=True):
    """The public files into an empty folder, checked. Returns the version."""
    names = git(['ls-files', '-z'], ROOT).split('\0')
    files = listed(names)
    if unlisted_tables(names): raise ExportError('a generator neither in PUBLIC nor in NOT_TABLES: ' + ', '.join(unlisted_tables(names)))
    if committed:
        dirty = git(['status', '--porcelain', '--'] + sorted(files) + ['tools/publish'], ROOT)
        if dirty.strip(): raise ExportError('not committed yet: ' + ', '.join(l[3:] for l in dirty.splitlines()[:5]))
    for src, dst in files.items():
        p = os.path.join(folder, dst)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copy(os.path.join(ROOT, src), p)
    bad = missing_imports(folder)
    if bad: raise ExportError('; '.join(f'tools/{t} imports {m}.py, which is not in PUBLIC' for t, m in bad))
    bad = personal(folder, terms)
    if bad: raise ExportError('personal data: ' + ' | '.join(bad[:5]))
    bad = quotes(folder)
    if bad: raise ExportError("the owner's own words: " + ' | '.join(bad[:5]))
    with tempfile.TemporaryDirectory() as d:
        build(ROOT, os.path.join(d, 'here')); build(folder, os.path.join(d, 'there'))
        diff = differences(os.path.join(d, 'here'), os.path.join(d, 'there'))
        if diff: raise ExportError('the public copy does not build the same site: ' + ', '.join(diff[:5]))
    for d, dirs, fs in os.walk(folder):   # what running its tools left behind
        for x in [x for x in dirs if x == '__pycache__']: shutil.rmtree(os.path.join(d, x)); dirs.remove(x)
    with open(os.path.join(folder, 'index.html'), encoding='utf-8') as h: m = re.search(r'<span class="build-tag"[^>]*>(v[\d.]+)</span>', h.read())
    if not m: raise ExportError('no version tag in index.html')
    return m.group(1)


def into(clone, made, version):
    """Replace what the clone holds with the made folder and commit. True: a commit; False: nothing had changed."""
    url = git(['remote', 'get-url', 'origin'], clone).strip()
    if not re.search(r'[/:]' + re.escape(REPO) + r'(\.git)?/?$', url, re.I): raise ExportError(f'{clone} is not a clone of {REPO}')
    if os.path.abspath(git(['rev-parse', '--show-toplevel'], clone).strip()) != os.path.realpath(clone): raise ExportError(f'{clone} is not the top of its clone')
    if git(['status', '--porcelain'], clone).strip(): raise ExportError(f'{clone} has changes of its own')
    for x in os.listdir(clone):
        if x == '.git': continue
        p = os.path.join(clone, x)
        shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
    shutil.copytree(made, clone, dirs_exist_ok=True)
    git(['add', '-A', '-f'], clone)
    if not git(['status', '--porcelain'], clone).strip(): return False
    env = dict(os.environ)
    for k in ('AUTHOR', 'COMMITTER'): (env[f'GIT_{k}_NAME'], env[f'GIT_{k}_EMAIL']), env[f'GIT_{k}_DATE'] = WHO, f'{int(time.time())} +0000'
    git(['-c', 'core.hooksPath=/dev/null', '-c', 'commit.gpgsign=false', 'commit', '-q', '-m', version], clone, env)
    return True


def self_test():
    fails = []
    def refused(what, fn, said):
        try: fn()
        except ExportError as e:
            if said not in str(e): fails.append(f'{what}: refused, but for another reason ({e})')
        else: fails.append(f'{what}: not refused')
    names = git(['ls-files', '-z'], ROOT).split('\0')
    with tempfile.TemporaryDirectory() as d:
        terms = os.path.join(d, 'terms.txt')
        with open(terms, 'w', encoding='utf-8') as h: h.write('Madeup Pilotname\n')
        out = os.path.join(d, 'out'); os.mkdir(out)
        try: version = make(out, terms, committed=False)
        except ExportError as e: print(f'EXPORT SELF-TEST the export: {e}\nEXPORT SELF-TEST: 1 problems'); return 1
        got = all_files(out)
        for f in ('README.md', '.gitignore', 'index.html', 'server/worker.mjs', 'tools/publish.py', 'browser-extension/manifest.json', 'LICENSE'):
            if f not in got: fails.append(f'{f} is not in the copy')
        for f in got:
            if re.match(r'(roadmap|dscan-tool-history|Claude outputs|regression_suite|public|server/test|tools/page_checks|tools/handtest|\.github)/|(CLAUDE|LESSONS_LEARNED|METHODOLOGY|ERRORS)\.md$|CNAME$|.*\.local\.|.*\.pyc$', f): fails.append(f'{f} is in the copy')
        refused('a listed file gone', lambda: listed([f for f in names if f != 'LICENSE']), 'LICENSE')
        refused('no public README', lambda: listed([f for f in names if f != 'public/README.md']), 'public/README.md')
        if unlisted_tables(names + ['tools/gen_new_table.py']) != ['tools/gen_new_table.py']: fails.append('a new generator went unnoticed')
        def spoiled(f, text, check):   # one file changed, checked, put back
            p = os.path.join(out, f)
            with open(p, encoding='utf-8', newline='') as h: was = h.read()
            with open(p, 'w', encoding='utf-8', newline='') as h: h.write(was + text)
            try: return check()
            finally:
                with open(p, 'w', encoding='utf-8', newline='') as h: h.write(was)
        if personal(out, terms): fails.append('a clean copy was refused')
        if not spoiled('server/worker.mjs', '// seen by madeup pilotname\n', lambda: personal(out, terms)): fails.append('a name was let through')
        if not spoiled('README.md', 'write to someone@' + 'mail.test\n', lambda: personal(out, terms)): fails.append('an e-mail address was let through')
        for t in ('// a real Loki killmail (12345' + '6789)\n', '// loki_zkb12345' + '6789\n', 'https://zkillboard.com/kill/12345' + '6789/\n'):
            if not spoiled('server/worker.mjs', t, lambda: personal(out, terms)): fails.append(f'a killmail number was let through: {t.strip()}')
        if not personal(out, os.path.join(d, 'none.txt')): fails.append('a copy whose names were not checked was let through')
        for t in ('// (the owner: "make it blue")\n', '// The owner (2026-12-28): "Blue"\n', '// the owner, 2026-12-28, at the\n// build review: "yes"\n', '# [stated] it is blue\n', '// Q1, "Blue (Recommended)": blue\n',
                  '// later: "ok but i think blue is\n  // nicer"\n', '"why": "The owner: \\"blue\\""\n',
                  '"why": "the owner: \'blue it is\'"\n', '// blue ("sure"): as before\n', '// "please make it blue"\n'):
            if not spoiled('server/worker.mjs', t, lambda: quotes(out)): fails.append(f"the owner's words were let through: {t.strip()}")
        n = open(os.path.join(out, 'server/worker.mjs'), encoding='utf-8').read().count('\n')
        if not (spoiled('server/worker.mjs', '//\n// the owner: "blue"\n', lambda: quotes(out)) or [''])[0].startswith(f'server/worker.mjs:{n + 2}:'): fails.append('a quote was given another line')
        if quotes(out): fails.append('a clean copy was said to quote the owner')
        if spoiled('server/worker.mjs', '// the owner: blue, as "Colour" says; a player types "gate camp here now" (the owner): "Red" stays\n', lambda: quotes(out)): fails.append('a label was taken for his words')
        if spoiled('tools/csp_hash.py', 'import run_checks\n', lambda: missing_imports(out)) != [('csp_hash.py', 'run_checks')]: fails.append('an import of a private tool went unnoticed')
        a, b = os.path.join(d, 'a'), os.path.join(d, 'b')
        for x, t in ((a, 'one'), (b, 'two')):
            os.mkdir(x)
            with open(os.path.join(x, 'p.html'), 'w') as h: h.write(t)
        if differences(a, b) != ['p.html'] or differences(a, a): fails.append('differences misjudged two folders')
        with open(os.path.join(b, 'p.html'), 'w') as h: h.write('one')
        with open(os.path.join(b, 'more.txt'), 'w') as h: h.write('')
        if differences(a, b) != ['more.txt']: fails.append('a file more went unnoticed')
        # make() itself refuses, each time for that reason (the parts above, wired in): each part in turn made to find something
        was = dict(globals())
        def built(folder, to):   # two sites that differ, without building them
            os.makedirs(to)
            with open(os.path.join(to, 'index.html'), 'w') as h: h.write(folder)
        for i, (what, name, fake, said) in enumerate((
                ('personal data', 'personal', lambda *a: ['PII somebody'], 'personal data'),
                ("the owner's words", 'quotes', lambda *a: ['x'], "the owner's own words"),
                ('an import of a private tool', 'missing_imports', lambda *a: [('a.py', 'b')], 'tools/a.py imports b.py'),
                ('an undecided generator', 'unlisted_tables', lambda *a: ['tools/gen_x.py'], 'gen_x.py'),
                ('another site built', 'build', built, 'does not build the same site'),
                ('a change not committed', 'git', lambda args, cwd, env=None: ' M index.html\n' if args[0] == 'status' else was['git'](args, cwd, env), 'not committed yet: index.html'))):
            to = os.path.join(d, f'made{i}'); os.mkdir(to)
            globals()[name] = fake
            try: refused(f'make() with {what}', lambda: make(to, terms, committed=name == 'git'), said)
            finally: globals()[name] = was[name]
        # the commit: its author and words, a second one with nothing new, and the wrong clone
        clone = os.path.join(os.path.realpath(d), 'clone'); os.mkdir(clone)
        git(['init', '-q', '-b', 'main'], clone); git(['config', 'user.name', 'Somebody Else'], clone); git(['config', 'user.email', 'else@example.com'], clone)
        git(['remote', 'add', 'origin', 'https://github.com/gitLaloosh/threatvector'], clone)
        refused('a clone of the private repository', lambda: into(clone, out, version), 'is not a clone of')
        git(['remote', 'set-url', 'origin', f'https://github.com/{REPO}'], clone)
        if not into(clone, out, version): fails.append('no commit was made')
        if re.sub(r'\d{9,}', 'N', git(['log', '--date=raw', '--format=%an|%ae|%ad|%cn|%ce|%cd|%B'], clone).strip()) != '|'.join((*WHO, 'N +0000') * 2) + '|' + version: fails.append('the commit says more or less than it should')
        if set(git(['ls-files', '-z'], clone).split('\0')) - {''} != got: fails.append('the commit does not hold the copy')
        if into(clone, out, version): fails.append('a commit with nothing new')
        os.remove(os.path.join(out, 'NOTICE.md'))
        into(clone, out, version)
        if 'NOTICE.md' in git(['ls-files'], clone).split('\n'): fails.append('a file taken off the list stayed in the clone')
        with open(os.path.join(clone, 'stray.txt'), 'w') as h: h.write('x')
        refused('a clone with changes', lambda: into(clone, out, version), 'changes of its own')
    for f in fails: print('EXPORT SELF-TEST', f)
    print(f'EXPORT SELF-TEST: {len(fails)} problems')
    return 1 if fails else 0


def main(argv):
    if '--self-test' in argv: return self_test()
    where = next((argv[i + 1] for i, a in enumerate(argv[:-1]) if a in ('--out', '--into')), None)
    if not where or ('--out' in argv) == ('--into' in argv): print(__doc__); return 2
    where = os.path.realpath(where)
    try:
        if where == ROOT or where.startswith(ROOT + os.sep) or ROOT.startswith(where + os.sep): raise ExportError('the folder must be outside this repository')
        if '--out' in argv and os.path.exists(where) and (not os.path.isdir(where) or os.listdir(where)): raise ExportError(f'{where} is not empty')
        head = git(['rev-parse', 'HEAD'], ROOT).strip()
        try: main_is = git(['rev-parse', 'origin/main'], ROOT).strip()
        except ExportError: main_is = ''
        print(f'EXPORT: from commit {head[:7]}, ' + ('origin/main' if head == main_is else 'NOT origin/main as last fetched: right only just before its merge'))
        with tempfile.TemporaryDirectory() as d:
            made = os.path.join(d, 'public'); os.mkdir(made)
            version = make(made, os.environ.get('PII_TERMS') or os.path.join(HERE, 'pii_terms.local.txt'))
            n = len(all_files(made))
            if '--out' in argv:
                shutil.copytree(made, where, dirs_exist_ok=True); print(f'EXPORT: {n} files, {version}, into {where}')
            elif into(where, made, version): print(f'EXPORT: {n} files, committed as {version}. Look at it (git show --stat), then: git push origin HEAD:main')
            else: print(f'EXPORT: nothing has changed since the last one ({n} files, {version})')
    except (ExportError, OSError) as e:
        print(f'EXPORT: REFUSED: {e}'); return 1
    print('EXPORT: ok')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
