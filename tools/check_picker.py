"""Pick the checks a change needs from what changed (page unchanged, v2026.10.31.7; the owner's "yes please" to the review's
"choose the level from the changed files, not by hand"). Used by run_checks.py --auto; on its own:

    python3 -I tools/check_picker.py [--since OLD_COPY_OF_THE_REPO]   -> the tier, the areas, and why

What changed: with a .git folder, everything that differs from where this branch left main (`git merge-base HEAD origin/main`;
origin/main itself when the clone is too shallow for that), committed or not, plus new files; or every file that differs from
--since (a copy of main). Since 2026-11-08 (it used to be `git diff HEAD`: once a branch's work was committed it saw nothing and
picked "fast", 026). The CSP meta's script hash changes with every edit to the page, so a line that differs only in that hash
counts as nothing; a change to the policy itself counts as every page check. Git-ignored local files (*.local.*, _site/) never count. index.html is one big file, so its changed LINES are mapped, not the file:
  * inside a PYFA CORE section, or in the engine's code and tables -> the calculation chain (tier calc) and the calc page checks;
  * in a function or table of one area (its name's prefix: it* Intel, sa* System Analyzer, pd* the dossier, ...) -> that area;
  * otherwise the area of the section it sits in (REGIONS, in file order); shared code (escapeHtml, the cards, the analyzers'
    common drawing) -> everything;
  * CSS: by its class names (.it-* Intel, ...); a class no area owns -> every page check, but not the chain (CSS can't change a
    number); a width or container rule on its own line, or a brace more or less -> every page check; comments and blank lines -> nothing.
  * code and tables the calculation chain tests against pyfa or CCP's data, whatever area shows them -> that chain too (CHAIN_NAMES and the
    prefixes; build queue 123: an edit to the damage chart or to Intel's ship names skipped the step that tests it). --self-test finds the
    names the chain's tools use and fails on one that isn't mapped to it.
Other files: the calculation's inputs (regression_suite/, the pyfa core manifest, the table generators, tools/independent_checks/,
the pyfa tools) -> tier calc; a page check -> its areas and the checks that build on it; docs and the lints -> the fast lints only;
anything not listed -> everything. Every 5th delivery (four ledger rows since the last full run) -> everything.
"""
import os, re, sys, subprocess, difflib, fnmatch

ALL, PAGES, CHAIN = 'all', 'pages', 'chain'   # everything; every page check (no chain); the calculation chain (tier calc)

# A top-level name's prefix -> areas. Only prefixes that mean one thing everywhere in the file (case matters: DMG_* are engine
# constants, dmg* the damage chart).
PREFIX = {
    'hd': ['layout', 'intel'], 'HD': ['layout', 'intel'], 'tm': ['layout', 'intel'], 'TM': ['layout', 'intel'], 'pl': ['intel', 'layout'], 'PL': ['intel', 'layout'], 'map': ['intel', 'layout'], 'maps': ['intel', 'layout'], 'leg': ['intel', 'layout'],   # 143: the header's row, the note's plate, both maps' place, the legend's button
    'evs': ['intel', 'layout'], 'EVS': ['intel', 'layout'],   # 138: EVE-Scout's holes on both maps
    'it': ['intel'], 'IT': ['intel'], 'INTEL': ['intel'], 'rs': ['intel'], 'RS': ['intel'],   # v2026.11.02.4: the range steppers (Intel's settings and map)
    'sa': ['system'], 'SA': ['system'], 'side': ['system'], 'SIDE': ['system'], 'stand': ['system'], 'STAND': ['system'],
    'std': ['system'], 'org': ['system', 'pilot', 'intel'],
    'scan': ['system'], 'SCAN': ['system'], 'CYNO': ['system'],   # v2026.11.02.2: the Ships on Scan rail
    'pd': ['pilot'], 'PD': ['pilot'], 'lk': ['pilot'], 'LK': ['pilot'], 'pa': ['pilot'], 'PA': ['pilot'],
    'gd': ['group', 'pilot'], 'GD': ['group', 'pilot'],   # 075: the Group Analyzer
    'zkb': ['pilot', 'intel'], 'ZKB': ['pilot', 'intel'],
    'fk': ['pilot', 'system', 'intel'], 'FK': ['pilot', 'system', 'intel'], 'fleet': ['pilot', 'system', 'intel'], 'FLEET': ['pilot', 'system', 'intel'],
    'my': ['myship'], 'MY': ['myship'], 'mys': ['myship'], 'MYS': ['myship'],
    'dmg': [CHAIN, 'myship', 'calc'], 'ttk': [CHAIN, 'myship', 'calc'], 'TTK': [CHAIN, 'myship', 'calc'], 'wp': [CHAIN, 'myship', 'calc'], 'WP': [CHAIN, 'myship', 'calc'],
    'chg': [CHAIN, 'fit'], 'CHG': [CHAIN, 'fit'],
    'pyfa': [CHAIN, 'calc'], 'PYFA': [CHAIN, 'calc'], 'MAX': [CHAIN, 'calc'],
}
# Top-level names of an area that a step of the calculation chain tests too (generated tables, what its compare tools call)
CHAIN_NAMES = {'CYNO_FIT', 'INTEL_JUMPS', 'INTEL_MAP', 'INTEL_PROBES', 'INTEL_SHIPS', 'INTEL_SOV', 'INTEL_WH', 'IT_WH_TYPE', 'IT_WH_LIFE', 'IT_WH_EFF_MOD', 'SOV_GROUPS', 'WH_EFF', 'mysFight', 'mysMatchup', 'recomputeFitWithStates'}
# Regions of index.html's script, in file order: a line takes the areas of the last region start above it. A start is a section
# banner or a top-level name (a name keeps working when lines move).
REGIONS = [
    (r'^const ESI\b', [ALL]),                                   # shared: card names and info, the zKillboard gate, error codes
    (r'^const DMG\b', [CHAIN, 'calc']),                         # the engine's constants and effect tables
    (r'^// ==== BUSY INDICATOR', [ALL]),                         # the analyzers' shared code: parsing, lookups, the cards
    (r'^// ==== PILOT DOSSIER', ['pilot']),
    (r'^async function speculateShip\b', [ALL]),                      # loss tallies, EFT parsing, the Fit Analyzer's run
    (r'^const SHIP_SENSOR_ATTR_EFFECTS\b', [CHAIN, 'calc']),    # the engine: module states, estimateHpAndDps
    (r'^function capWeakGaugeHtml\b', [ALL]),                   # cards shared by the Pilot and Fit Analyzers
    (r'^// ==== FIT LAYOUT TABLE', ['fit', 'pilot', 'layout']),  # the Fit card: ring, racks, bays, module states
    (r'^// ==== THEIR DAMAGE ON YOU', [CHAIN, 'myship', 'calc']),
    (r'^// ==== MATCHUP STRIP', [CHAIN, 'myship', 'calc']),
    (r'^// ==== WEAKNESS PICKS', [CHAIN, 'myship', 'calc']),
    (r'^// ==== ASSUMED CHARGES', [CHAIN, 'fit', 'calc']),
    (r'^// ==== MY SHIP', ['myship']),
    (r'^// ==== FIGHT STRIP', ['myship', 'calc']),
    (r'^// ==== SYSTEM ANALYZER', ['system']),
    (r'^// ---- PILOT AFFILIATION', ['pilot', 'system']),
    (r'^// ==== FLEET FROM A KILL', ['pilot', 'system', 'intel']),
    (r'^// ==== GROUP ANALYZER', ['group', 'pilot']),          # 075: a corporation's or alliance's dossier
    (r'^// ---- INTEL TABLES', ['intel']),
    (r'^// ---- WORMHOLE TABLE', ['intel']),                      # 048: INTEL_WH (tools/jump_table_update.py)
    (r'^// ==== INTEL ', ['intel']),
    (r'^// ==== WORMHOLES TAB', ['intel', 'layout']),            # 048: the Wormholes tab and the phone's More menu (the tab row)
]
# CSS / markup class and id prefixes -> areas (the first part of the name, before - or _ or a capital)
CSS = {
    'hd': ['layout', 'intel'], 'pl': ['intel', 'layout'], 'hero': ['layout', 'intel'], 'sf': ['layout', 'intel'],   # 143
    'it': ['intel'], 'pt': ['intel'], 'nb': ['intel'], 'nbx': ['intel'], 'fe': ['intel'], 'fj': ['intel'], 'fsys': ['intel'], 'ftg': ['intel'],
    'sh': ['intel', 'wh'],   # 090: shared wormhole maps (sh*)
    'wh': ['intel'], 'whPanel': ['intel'], 'tabWh': ['intel'], 'tabBtnWh': ['intel'], 'tm': ['intel', 'layout'], 'tab': ['intel', 'layout'],   # 048
    'hm': ['intel', 'layout'], 'hg': ['intel', 'layout'],   # 070: the Wormholes tab's Mass panel; 078: its gauge (.hg-*)
    'intel': ['intel'], 'intelPanel': ['intel'], 'intelSw': ['intel'], 'tabIntel': ['intel'],
    'sa': ['system'], 'side': ['system'], 'std': ['system'], 'vs': ['system', 'myship'], 'ds': ['system'], 'contacts': ['system'],
    'candidate': ['system'], 'candidates': ['system'], 'saResults': ['system'], 'tabDscan': ['system'],
    'sr': ['system'], 'scanRail': ['system'], 'scanCard': ['system'],
    'gd': ['group', 'pilot'], 'group': ['group'], 'groupPanel': ['group'], 'tabGroup': ['group'], 'tabBtnGroup': ['group', 'layout'],   # 075
    'pd': ['pilot'], 'pdk': ['pilot'], 'fsz': ['pilot', 'intel'], 'lk': ['pilot'], 'lastkill': ['pilot'], 'pa': ['pilot'],
    'zk': ['pilot', 'intel'], 'zkb': ['pilot'], 'attacker': ['pilot'], 'finalblow': ['pilot'], 'lossrow': ['pilot'], 'tabPilot': ['pilot'],
    'pilotSideTag': ['pilot'], 'lastKillInfo': ['pilot'], 'lkPivotBtn': ['pilot'],
    'fk': ['pilot', 'system', 'intel'],
    'mys': ['myship'], 'dmg': ['myship'], 'wp': ['myship'], 'weak': ['myship', 'fit', 'pilot'], 'wk': ['myship', 'fit', 'pilot'],
    'ttk': ['myship'], 'fs': ['myship'], 'mt': ['myship'],
    'chg': ['fit'], 'fit': ['fit', 'pilot'], 'fititem': ['fit'], 'fitgroup': ['fit'], 'ring': ['fit'], 'rack': ['fit'], 'bay': ['fit'],
    'ms': ['fit'], 'td': ['fit'], 'fl': ['fit', 'layout'], 'fitResults': ['fit'], 'fitCandidates': ['fit'], 'fitAnalyzerResults': ['fit'],
    'resistance': ['fit', 'pilot'], 'repairs': ['fit', 'pilot'], 'ewar': ['fit', 'pilot'], 'cap': ['fit', 'pilot'],
    'firepower': ['fit', 'pilot'], 'nav': ['fit', 'pilot'], 'rec': ['fit', 'pilot', 'myship'], 'drone': ['fit', 'pilot'],
}
# Keyed text tables (card names, info panels, error codes): a changed entry belongs to its key's area (text can't change a number)
TABLES = re.compile(r'^const (CARD_NAMES|CARD_INFO|ERROR_CODES)\b')
KEYS = {
    'whmap': ['intel'],
    'intel': ['intel'], 'itnear': ['intel'], 'itfeed': ['intel'], 'INTEL': ['intel'],
    'sysan': ['system'], 'side': ['system'], 'hostile': ['system', 'intel'], 'neutral': ['system', 'intel'], 'friendly': ['system', 'intel'],
    'onscan': ['system'], 'pilots': ['system'], 'vs': ['system', 'myship'], 'SA': ['system'], 'SIDE': ['system'], 'DSCAN': ['system'],
    'group': ['group'], 'gdossier': ['group'], 'GRP': ['group'],   # 075
    'aff': ['pilot'], 'dossier': ['pilot'], 'lastkill': ['pilot'], 'ZKB': ['pilot', 'intel'], 'SHARE': ['pilot', 'extension'],
    'fleet': ['pilot', 'system', 'intel'], 'fksum': ['pilot', 'system', 'intel'], 'fkvictim': ['pilot', 'system', 'intel'],
    'fkpilots': ['pilot', 'system', 'intel'], 'fkvs': ['pilot', 'system', 'intel'], 'FK': ['pilot', 'system', 'intel'],
    'dmg': ['myship'], 'board': ['myship'], 'perspective': ['myship'], 'myshippage': ['myship'], 'MYSHIP': ['myship'],
    'weak': ['fit', 'pilot', 'myship'], 'ewar': ['fit', 'pilot'], 'fp': ['fit', 'pilot'], 'rs': ['fit', 'pilot'], 'nav': ['fit', 'pilot'],
    'cp': ['fit', 'pilot'], 'fit': ['fit', 'pilot'], 'tdmode': ['fit', 'pilot'], 'FIT': ['fit'], 'EFT': ['fit'],
    'ESI': ['pilot', 'system', 'fit'],
}
SKIP_LINE = re.compile(r'class="build-tag"')   # the version tag changes every delivery

# Files other than index.html: (glob, areas), first match wins
FILES = [
    ('index.html', None),
    ('admin.html', ['wh']),   # build queue 096: the map server's usage page; admin_page_check is one of the Wormholes area's
    ('tools/page_checks/*', 'pagecheck'),
    ('regression_suite/*', [CHAIN, 'calc']),
    # build queue 035 (found in 034): the patch-day report and its check are tools only (the page never reads them); the check is a
    # fast lint since 034, so a change to either runs the lints, not every page check
    ('tools/sde_change_report.py', []), ('tools/independent_checks/check_sde_change_report.py', []),
    ('tools/independent_checks/*', [CHAIN, 'calc']),
    ('tools/pyfa_*', [CHAIN, 'calc']), ('tools/cap_sim_oracle.py', [CHAIN, 'calc']), ('tools/audit_*', [CHAIN, 'calc']),
    ('tools/gen_intel_tables.py', ['intel']), ('tools/jump_table_update.py', ['intel']), ('tools/gen_wh_statics.py', ['intel']),   # 061: the community list's statics, not a calculation input
    ('tools/gen_errors_md.py', []), ('tools/gen_*', [CHAIN, 'calc']),
    ('tools/check_pyfa_core.mjs', [CHAIN, 'calc']), ('tools/check_py_round.mjs', [CHAIN, 'calc']), ('tools/dump_*', [CHAIN, 'calc']),
    ('tools/speed_prop_effects.sha256', [CHAIN, 'calc']), ('tools/select_class_presets.py', [CHAIN, 'calc']),
    ('tools/refresh_golden_fixtures.py', [CHAIN, 'calc']),
    ('tools/check_*', []), ('tools/engine_map.py', []), ('tools/run_checks.py', []), ('tools/README.md', []), ('tools/pii_*', []),
    ('tools/git-hooks/*', []),
    ('tools/handtest/*', []),   # the owner's hand test helpers (never served, nothing on the page reads them): the fast lints only
    # 2026-11-08 (the owner: "these deliveries have been taking forever"; a replay of 12 deliveries found these picking everything):
    ('tools/html_sinks_baseline.json', []), ('tools/csp_hash.py', []), ('tools/publish.py', []), ('tools/publish/*', []),   # lints and the publish step (its own self-test; --served)
    ('tools/render_icons.py', ['layout']), ('favicon*', ['layout']), ('apple-touch-icon.png', ['layout']), ('CNAME', ['layout']), ('LICENSE', []),
    ('404.html', []), ('tools/export_public.py', []), ('tools/site_build.sh', []),   # 126: no page check opens them; publish.py and the export test themselves
    ('browser-extension/*', ['extension']),
    ('img/*', ['layout']),
    ('*.md', []), ('dscan-tool-history/*', []), ('roadmap/*', []), ('Claude outputs/*', []), ('todo-inbox/*', []),
    ('.github/*', []), ('.gitignore', []), ('.gitattributes', []), ('*.local.txt', []),
    # build queue 089: the shared maps server (Cloudflare Worker); never served, its own tests and mutants are fast lints in run_checks
    ('server/*', []),
]
IGNORE_DIRS = {'.git', '__pycache__', 'node_modules', '_site'}
LOCAL_FILE = re.compile(r'(^|/)[^/]*\.local\.[^/]*$')   # tools/pii_terms.local.txt and the like: git-ignored, never delivered


def _line_info(lines):
    """Per line: (kind, areas) where kind is 'skip' (blank, comment, version tag) or 'code'."""
    out, mode, in_cmt, region, sym_areas, core, last_sel, table, key_areas = [], 'html', False, [ALL], None, False, '', False, [PAGES]
    for l in lines:
        s = l.strip()
        if re.search(r'<style\b', l): mode = 'css'
        elif re.search(r'<script\b', l) and 'src=' not in l: mode = 'js'
        info = ('skip', [])
        if mode == 'js':
            for rx, areas in REGIONS:
                if re.match(rx, l): region = areas
            m = re.match(r'(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)|(?:const|let|var|class)\s+([A-Za-z_$][\w$]*)', l)
            if m:
                name = m.group(1) or m.group(2)
                p = re.match(r'[a-z]+|[A-Z][A-Z0-9]*(?=_|$)|[A-Z][a-z]+', name)
                sym_areas = PREFIX.get(p.group(0)) if p else None
                if name in CHAIN_NAMES: sym_areas = [CHAIN, *(sym_areas or region)]
                table = bool(TABLES.match(l)); key_areas = [PAGES]
            if table:
                k = re.match(r'^ "([^"]+)"\s*:', l)
                if k: key_areas = KEYS.get(re.split(r'[#.\-]', k.group(1))[0], [PAGES])
            if 'PYFA CORE BEGIN' in l: core = True
            cmt = in_cmt or s.startswith('//') or s.startswith('/*') and not s.partition('*/')[2].strip() or s.startswith('*')   # /* a note */ code() is code
            if s.startswith('/*') and '*/' not in s: in_cmt = True
            if in_cmt and '*/' in s: in_cmt = False
            if s and not cmt: info = ('code', [CHAIN, 'calc'] if core else key_areas if table else (sym_areas or region))
            if 'PYFA CORE END' in l: core = False
        elif mode == 'css':
            was = in_cmt
            if '/*' in s and '*/' not in s.split('/*', 1)[1]: in_cmt = True
            if in_cmt and '*/' in s: in_cmt = False
            code = re.sub(r'/\*.*?\*/', '', s).strip()
            sel = last_sel
            if '{' in code:
                head, rest = code.split('{', 1)
                if head.lstrip().startswith('@'):   # @media (...){ .it-x{...} }: the rule inside, if any
                    sel = rest.split('{')[0] if '{' in rest else None
                else: sel = head
                if sel is not None: last_sel = sel
            if code.startswith('@') and sel is None: info = ('code', [PAGES])   # @media (max-width: 599px){ on its own line: every rule in it
            elif code and not was and sel is not None and not re.fullmatch(r'[{}\s]*', code) and not code.startswith('<'):
                info = ('code', _css_areas(sel))
        else:   # markup
            if s and not SKIP_LINE.search(l) and not s.startswith('<!--'):
                toks = re.findall(r'(?:id|class)="([^"]+)"', l)
                info = ('code', _css_areas(' '.join('.' + t for t in ' '.join(toks).split())) if toks else [PAGES])
        if SKIP_LINE.search(l): info = ('skip', [])
        out.append(info)
        if '</style>' in l or '</script>' in l: mode = 'html'
    return out


def _css_open(text):
    """How many braces the page's CSS leaves open: one lost closes or opens the rules after it, on a line that names no class."""
    css = re.sub(r'/\*.*?\*/', '', ''.join(re.findall(r'<style\b[^>]*>(.*?)</style>', text, re.S)), flags=re.S)
    return css.count('{') - css.count('}')


def _css_areas(sel):
    areas = set()
    for t in re.findall(r'[.#]([A-Za-z][\w-]*)', sel):
        for key in (t, re.split(r'[-_]|(?<=[a-z])(?=[A-Z])', t)[0]):
            if key in CSS: areas.update(CSS[key]); break
    return sorted(areas) or [PAGES]


CSP_HASH = re.compile(r"(<meta http-equiv=\"Content-Security-Policy\"[^>]*script-src 'sha256-)[A-Za-z0-9+/=]+(')")


def map_html(old, new):
    """Areas for the lines that differ between two versions of index.html, and a few examples of why."""
    old, new = CSP_HASH.sub(r'\1HASH\2', old), CSP_HASH.sub(r'\1HASH\2', new)   # the hash follows every edit: not a change of its own
    a, b = old.split('\n'), new.split('\n')
    ia, ib = _line_info(a), _line_info(b)
    areas, why = set(), {}
    if _css_open(old) != _css_open(new): areas.add(PAGES); why[PAGES] = 'index.html: a brace more or less in the CSS'
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal': continue
        for info, lines, rng in ((ia, a, range(i1, i2)), (ib, b, range(j1, j2))):
            for i in rng:
                kind, ar = info[i]
                if kind != 'code': continue
                areas.update(ar)
                for x in ar: why.setdefault(x, f'index.html line {i + 1}: {lines[i].strip()[:70]}')
    return areas, why


def _page_check_areas(root, stem, AREAS):
    areas = set(AREAS.get(stem, []))
    pc = os.path.join(root, 'tools', 'page_checks')
    for f in os.listdir(pc):   # the checks that build on this one (they read its source or import it)
        if f.endswith('_check.py') and f[:-3] != stem and stem in open(os.path.join(pc, f), encoding='utf-8', errors='replace').read():
            areas.update(AREAS.get(f[:-3], []))
    return areas or {PAGES}


def changed_files(root, since=None):
    """[(path, old_text_or_None, new_text_or_None)] relative to the repo root."""
    out = []
    def rd(p):
        try: return open(p, encoding='utf-8', errors='replace').read()
        except (FileNotFoundError, IsADirectoryError): return None
    if since:
        def walk(base):
            r = set()
            for d, ds, fs in os.walk(base):
                ds[:] = [x for x in ds if x not in IGNORE_DIRS]
                for f in fs: r.add(os.path.relpath(os.path.join(d, f), base).replace(os.sep, '/'))
            return r
        for p in sorted(walk(root) | walk(since)):
            o, n = os.path.join(since, p), os.path.join(root, p)
            ob = open(o, 'rb').read() if os.path.isfile(o) else None
            nb = open(n, 'rb').read() if os.path.isfile(n) else None
            if ob != nb and not LOCAL_FILE.search(p): out.append((p, rd(o), rd(n)))
        return out
    if not os.path.exists(os.path.join(root, '.git')):   # a folder, or a file in a worktree
        raise SystemExit('check_picker: no .git folder here; give --since <a copy of the repo as last delivered>')
    g = lambda *a: subprocess.run(['git', '-C', root, *a], capture_output=True, text=True)
    base = git_base(root)
    # -z: one name per NUL, never split at a space (059: 'Claude outputs/x.html' read as 'Claude' and 'outputs/x.html' picked `all`)
    names = {n for n in g('diff', '--name-only', '-z', base).stdout.split('\0') + g('ls-files', '--others', '--exclude-standard', '-z').stdout.split('\0') if n}
    for p in sorted(names):
        if LOCAL_FILE.search(p): continue
        old = g('show', f'{base}:{p}')
        out.append((p, old.stdout if old.returncode == 0 else None, rd(os.path.join(root, p))))
    return out


BASE_NOTE = []   # what git_base chose, for the report
def git_base(root):
    """(LESSON #149) Where this branch left main: the merge base with origin/main; origin/main itself in a shallow clone; HEAD (with a warning)
    only when there is no origin/main at all."""
    g = lambda *a: subprocess.run(['git', '-C', root, *a], capture_output=True, text=True)
    if g('rev-parse', '--verify', '-q', 'origin/main').returncode != 0:
        BASE_NOTE[:] = ['WARNING: no origin/main here (git fetch origin): compared with the last commit, which misses committed work']
        return 'HEAD'
    mb = g('merge-base', 'HEAD', 'origin/main')
    if mb.returncode == 0 and mb.stdout.strip():
        BASE_NOTE[:] = [f'compared with where this branch left main ({mb.stdout.strip()[:7]})']
        return mb.stdout.strip()
    BASE_NOTE[:] = ['compared with origin/main (a shallow clone has no merge base; anything newer on main counts as changed too)']
    return 'origin/main'


def deliveries_since_full(root):
    try: rows = [l for l in open(os.path.join(root, 'tools', 'check_ledger.md'), encoding='utf-8') if re.match(r'\| \d{4}-\d\d-\d\d \|', l)]
    except FileNotFoundError: return 0
    n = 0
    for r in reversed(rows):
        run = r.split('|')[3].strip()
        if re.match(r'(auto: )?all\b', run): break
        n += 1
    return n


def pick(root, since=None, AREAS=None, names=None):
    """-> (tier, areas, reasons)"""
    areas, why = set(), {}
    for p, old, new in changed_files(root, since):
        rule = next((r for g, r in FILES if fnmatch.fnmatch(p, g)), [ALL])
        if p == 'index.html':
            if old is None or new is None: got, w = {ALL}, {ALL: 'index.html added or removed'}
            else: got, w = map_html(old, new)
            areas |= got
            for k, v in w.items(): why.setdefault(k, v)
            continue
        got = _page_check_areas(root, os.path.basename(p)[:-3], AREAS) if rule == 'pagecheck' and p.endswith('.py') else set(rule if rule != 'pagecheck' else [PAGES])
        areas |= got
        for x in got: why.setdefault(x, p)
        if not got: why.setdefault('fast', p)
    n = deliveries_since_full(root)
    if ALL in areas: tier = 'all'
    elif n >= 4: tier = 'all'; why[ALL] = f'every 5th delivery: {n} ledger rows since the last full run'
    elif CHAIN in areas: tier = 'calc'
    elif areas: tier = 'area'
    else: tier = 'fast'
    if tier == 'all': return tier, [], why
    if PAGES in areas: areas = set(names or [])
    return tier, sorted(areas - {ALL, CHAIN, PAGES}), why


def chain_tested(root, names):
    """The page's top-level names the chain's own tools use in code (its generators and compare tools; not the lints, nor short or plain-word
    names, which are the tools' own variables)."""
    got = {}
    for d in ('tools', 'tools/independent_checks'):
        for f in sorted(os.listdir(os.path.join(root, d))):
            if not f.endswith(('.py', '.mjs')) or d == 'tools' and not re.match(r'gen_(?!errors|wh_statics)|audit_|dump_|select_class', f): continue
            t = re.sub(r'^\s*"""[\s\S]*?"""', '', open(os.path.join(root, d, f), encoding='utf-8').read(), count=1)
            t = re.sub(r'(^|\s)(#|//) .*', '', t)
            for w in set(re.findall(r'[A-Za-z_$][\w$]*', t)) & names:
                if len(w) > 5 and re.search(r'[a-z][A-Z]|_', w): got.setdefault(w, f)
    return got


def self_test(root):
    """Made-up one-line edits of the real index.html, each with the areas it must map to; every region start found once."""
    html = open(os.path.join(root, 'index.html'), encoding='utf-8').read(); L = html.split('\n'); problems = []
    for rx, _ in REGIONS:
        n = sum(1 for l in L if re.match(rx, l))
        if n != 1: problems.append(f'region start {rx!r} matches {n} lines (rename it here when the section moves)')
    def at(rx, after=None, skip=0):
        start = next((i for i, l in enumerate(L) if after and re.search(after, l)), 0) if after else 0
        hits = [i for i, l in enumerate(L) if i >= start and re.search(rx, l)]
        return hits[skip] if len(hits) > skip else None
    cases = [   # (what, where: (regex, after), expected areas or ALL / nothing)
        ('an Intel function', (r'^function itAnalyzeHtml\b', None), {'intel'}),
        ('a pyfa core line', (r'pyfaPenalizedProduct', r'PYFA CORE BEGIN stacking-penalty'), {CHAIN, 'calc'}),
        ('the engine', (r'^async function estimateHpAndDps\b', None), {CHAIN, 'calc'}),
        ('a System Analyzer function', (r'^function sa[A-Z]', None), {'system'}),
        ('the dossier', (r'^function pdHtml\b', None), {'pilot'}),
        ('shared code', (r'^function escapeHtml\b', None), {ALL}),
        ('Intel CSS', (r'^\s*\.it-nb\.dd\{', None), {'intel'}),
        ('a shared CSS token', (r'--tag-fill:', None), {PAGES}),
        ('the Intel info text', (r'^ "intel": \[', r'^const CARD_INFO\b'), {'intel'}),
        ('a comment', (r'^// ==== INTEL ', None), set()),
        ('the version tag', (r'class="build-tag"', None), set()),
        # build queue 123: what the chain tests, whatever shows it; rules on lines that name no class
        ('the damage chart', (r'^function dmgPoint\b', None), {CHAIN, 'myship', 'calc'}), ('the charges list', (r'^async function chgBuild\b', None), {CHAIN, 'fit'}),
        ("Intel's ship names", (r'^const INTEL_SHIPS\b', None), {CHAIN, 'intel'}), ('the cyno table', (r'^const CYNO_FIT\b', None), {CHAIN, 'system'}), ('wormhole lifetimes', (r'^const IT_WH_LIFE\b', None), {CHAIN, 'intel'}),
        ('a phone width on its own line', (r'^\s*@media \(max-width: ?\d+px\)\{\s*$', None), {PAGES}), ('a lost CSS brace', (r'^\s*\}\s*$', r'<style\b'), {PAGES}),
        ('the CSP hash only', (r'Content-Security-Policy', None), set()),
        ('the CSP policy', (r'Content-Security-Policy', None), {PAGES}),
    ]
    for what, (rx, after), want in cases:
        i = at(rx, after)
        if i is None: problems.append(f'{what}: no line matches {rx!r}'); continue
        j = i + 1 if what == 'the Intel info text' else i   # the entry's text, not its key
        if what == 'the CSP hash only': new = L[:j] + [re.sub(r"'sha256-[A-Za-z0-9+/=]+'", "'sha256-" + 'Z' * 43 + "='", L[j])] + L[j + 1:]
        elif what == 'a lost CSS brace': new = L[:j] + [''] + L[j + 1:]
        elif what == 'a phone width on its own line': new = L[:j] + [re.sub(r'\d+px', '59px', L[j])] + L[j + 1:]
        elif what == 'the CSP policy': new = L[:j] + [L[j].replace("object-src 'none'", "object-src 'self'")] + L[j + 1:]
        else: new = L[:j] + [L[j] + ' /*x*/ 1'] + L[j + 1:] if what not in ('a comment', 'the version tag') else L[:j] + [L[j] + ' x'] + L[j + 1:]
        got, _ = map_html(html, '\n'.join(new))
        if got != want: problems.append(f'{what} (line {j + 1}): {sorted(got)}, expected {sorted(want)}')
    info, tops = _line_info(L), {}
    for i, l in enumerate(L):
        m = re.match(r'(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)|(?:const|let|var|class)\s+([A-Za-z_$][\w$]*)', l)
        if m and info[i][0] == 'code': tops[m.group(1) or m.group(2)] = info[i][1]
    tested = chain_tested(root, set(tops))
    for n, f in sorted(tested.items()):
        if not {CHAIN, ALL} & set(tops[n]): problems.append(f'{n} ({", ".join(tops[n])}): the chain tests it ({f}), so an edit to it must run the chain: add it to CHAIN_NAMES')
    if len(tested) < 60: problems.append(f'only {len(tested)} names found that the chain tests: chain_tested has stopped finding them')
    for what, line, want in (('code after a note', '/* a note */ go();', 'code'), ('a note alone', '/* a note */', 'skip')):
        got = _line_info(['<script>', line])[1][0]
        if got != want: problems.append(f'{what}: {got}, expected {want}')
    file_cases = [   # (a changed file, the rule it must get) -- build queue 035
        ('tools/sde_change_report.py', []), ('tools/independent_checks/check_sde_change_report.py', []),
        ('tools/independent_checks/check_resist.py', [CHAIN, 'calc']), ('tools/gen_resist_table.py', [CHAIN, 'calc']),
        ('tools/jump_table_update.py', ['intel']), ('tools/something_new.py', [ALL]),
        ('admin.html', ['wh']),   # 096
        ('server/worker.mjs', []), ('server/core/room.mjs', []), ('server/test/worker.test.mjs', []),   # 089
        ('tools/handtest/handtest.cmd', []), ('tools/handtest/handtest.html', []), ('tools/handtest/README.md', []),   # the hand test helpers
    ]
    for f, want in file_cases:
        got = next((r for g, r in FILES if fnmatch.fnmatch(f, g)), [ALL])
        if got != want: problems.append(f'file {f}: {got}, expected {want}')
    cases += file_cases
    for p in problems: print('PROBLEM', p)
    print(f'CHECK PICKER: {len(REGIONS)} regions, {len(cases)} made-up edits; {len(problems)} problems')
    return 1 if problems else 0


if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from run_checks import AREAS, NAMES
    argv = sys.argv[1:]
    if '--self-test' in argv: sys.exit(self_test(root))
    since = argv[argv.index('--since') + 1] if '--since' in argv else None
    tier, areas, why = pick(root, since, AREAS, NAMES)
    print(f'PICKED: tier {tier}' + (f' --area {",".join(areas)}' if areas else ''))
    for n in BASE_NOTE: print('  ' + n)
    for k, v in sorted(why.items()): print(f'  {k}: {v}')
