"""Nothing in index.html is left over: every top-level name is reached, every CSS class is named (build queue 114, D4).

    python3 -I tools/check_unused.py [index.html]   -> one line per leftover, 'UNUSED: ...; N problems' last, exit 1 on any
    python3 -I tools/check_unused.py --self-test    -> made-up pages

Project doc roadmap/page-shrink-plan.md. Reads the page through tools/publish/unused.js (which says what "reached" and "named" mean).
What it reports: take it out, with its comment, unless a tool or a check reads it from the source; then it goes on the lists below with
its reason. An entry that is no longer needed fails too. A class whose name is put together in code (`st-${k}`) is on BUILT by the
part written in the code, which must still be there.
"""
import sys, os, re, json, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
READER = os.path.join(ROOT, 'tools', 'publish', 'unused.js')

NAMES = {   # top-level names the page itself never reaches, and who needs them
    'ERROR_CODES': 'tools/gen_errors_md.py writes ERRORS.md from it (left out of the served copy: SOURCE_ONLY in tools/publish.py)',
    'EWAR_GROUPS': 'tools/gen_ewar_table.py; inside a PYFA CORE section',
    'CTX_MAX': 'tools/check_subtext.py',
    'ASSAULT_DAMAGE_CONTROL_EFFECT_ID': 'tools/gen_self_active_table.py',
    'pyfaAppliedDpsProjected': 'a PYFA CORE section; the applied-damage page checks compare with it',
    'IT_MAP_KILL': 'intel_map_stack_check reads the colour',
    'gd': 'the Group tab\'s copy of its dossier (CLAUDE.md, build queue 086); group_analyzer_check',
    'gdOpen': 'the same', 'gdNm': 'the same',
    'itSide': 'sso_standings_check',
}
BUILT = {   # the written part of a class name the code finishes -> the classes it makes (a pattern)
    'fill-': r'fill-(em|therm|kin|exp)',
    'ms-': r'ms-(custom|offline|active|online)',
    'st-': r'st-(home|friendly|looking|warning|target|danger)',
    'k-': r'k-(weapon|bomb|burst|corp|alliance)',
    'r-': r'r-(admin|manager|viewer|blocked)',
    'src-': r'src-(assumed|none)',
    'hm-v-': r'hm-v-(safe|slow)',
    'gd-i-': r'gd-i-(sm|lg)',
    'it-map-fg-': r'it-map-fg-(colour|view|only)',
    'mys-fpart-': r'mys-fpart-(range|you|them)',
    'wh': r'whsp',   # wh${WH_BAND[...]}
    's': r's(10|[0-9])',
    'b': r'b[0-3]',
}


def read(page):
    r = subprocess.run(['node', READER], input=page.encode('utf-8'), capture_output=True)
    if r.returncode: raise SystemExit('UNUSED: the page could not be read: ' + r.stderr.decode('utf-8', 'replace').strip()[:300] + '\nUNUSED: 1 problem')
    return json.loads(r.stdout.decode('utf-8'))


def problems(page, names=NAMES, built=BUILT):
    d = read(page); out = []
    dead = {n for n, _ in d['names']}
    for n, line in d['names']:
        if n not in names: out.append(f'index.html:{line}: {n} is never reached: take it out (or name who needs it in NAMES)')
    for n in names:
        if n not in dead: out.append(f'NAMES: {n} is ' + ('reached by the page now' if re.search(r'(?<![\w$])' + re.escape(n) + r'(?![\w$])', d['script']) else 'not in the page any more') + ': take it off the list')
    used = set()
    for c, line in d['classes']:
        k = next((k for k, rx in built.items() if re.fullmatch(rx, c)), None)
        if k is None: out.append(f'index.html:{line}: the class .{c} is never named: take it out of the CSS')
        else: used.add(k)
    for k in built:
        if k not in used: out.append(f'BUILT: {k} makes no class that needs it: take it off the list')
        elif not re.search(r'(?<![\w-])' + re.escape(k) + r'(\$\{|[\'"]\s*\+)', d['script']): out.append(f'BUILT: {k} is no longer written in the script with something after it: its classes are unused')
    return out, d['total']


def self_test():
    page = lambda css, js, body='<div class="box"></div>': f'<html><head><style>\n{css}\n</style></head><body>{body}\n<script>\n{js}\n</script></body></html>'
    bad = []
    def eq(what, got, want):
        got = [re.sub(r'^index\.html:\d+: ', '', g).split(' ')[0 if not g.startswith(('NAMES', 'BUILT')) and 'class' not in g else (1 if g.startswith(('NAMES', 'BUILT')) else 2)] for g in got]
        if got != want: bad.append(what); print(f'PROBLEM {what}: got {got}, want {want}')
    P = lambda *a, names={}, built={}: problems(page(*a), names, built)[0]
    eq('a clean page', P('.box{a:b}', 'function go(){ return 1 }\ngo();'), [])
    eq('an unused function', P('', 'function go(){ return 1 }\nfunction old(){ return 2 }\ngo();'), ['old'])
    eq('two functions that only call each other', P('', 'function a(){ return b() }\nfunction b(){ return a() }'), ['a', 'b'])
    eq('a variable only written', P('', 'let seen = 0;\nfunction go(){ seen = 2; }\ngo();'), ['seen'])
    eq('a variable written and read', P('', 'let seen = 0;\nfunction go(){ return (seen = 2) }\ngo();'), [])
    eq('a name only in a comment or a string', P('', 'const old = 1;   // old\nalert("old");'), ['old'])
    eq('reached from an event handler', P('', "const f = () => 1;\naddEventListener('x', () => f());"), [])
    eq('an unused class', P('.box{a:b} .gone{a:b} .box .gone2{a:b}', ''), ['.gone', '.gone2'])
    eq('a class named only in a comment', P('.gone{a:b} /* .other{} */', '// gone'), ['.gone'])
    eq('a class after // in a string', P('.snd{a:b}', 'const u = "http://x"; alert(u + "snd");'), [])
    eq('a class used only in :not()', P('.box:not(.gone){a:b}', ''), [])
    eq('a dot in a number, an address or a string', P('.box{margin:.5em; background:url(a.png); content:".no{"} @media (min-width:1.5px){.box{a:b}}', ''), [])
    eq('a class built from a prefix', P('.st-a{a:b}', 'const k = "a"; alert(`st-${k}`);', names={}, built={'st-': 'st-a'}), [])
    eq('a prefix the script no longer writes', P('.st-a{a:b}', '', built={'st-': 'st-a'}), ['st-'])
    eq('a prefix nothing needs', P('.box{a:b}', 'const k = "a"; alert(`st-${k}`);', built={'st-': 'st-a'}), ['st-'])
    eq('a listed name', P('', 'const TOOL = 1;', names={'TOOL': 'x'}), [])
    eq('a listed name the page reads now', P('', 'const TOOL = 1; alert(TOOL);', names={'TOOL': 'x'}), ['TOOL'])
    eq('a listed name that is gone', P('', '', names={'TOOL': 'x'}), ['TOOL'])
    print(f'UNUSED SELF-TEST: {len(bad)} problems')
    return 1 if bad else 0


def main(argv):
    if '--self-test' in argv: return self_test()
    path = next((a for a in argv if not a.startswith('--')), os.path.join(ROOT, 'index.html'))
    out, (n, c) = problems(open(path, 'rb').read().decode('utf-8'))
    for l in out: print('PROBLEM', l)
    print(f'UNUSED: {n:,} top-level names, {c:,} CSS classes; {len(out)} problem{"" if len(out) == 1 else "s"}')
    return 1 if out else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
