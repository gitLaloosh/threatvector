"""The copy of the site that is served: the files in SERVED, index.html without comments (build queue 027) and with its
script's local names shortened (build queue 114).

    python3 -I tools/publish.py [--out _site]   -> writes the folder; 'PUBLISH: ok' and both gzipped sizes, or exits 1
    python3 -I tools/publish.py --size          -> only the two gzipped sizes (index.html made and checked in memory; nothing written)
    python3 -I tools/publish.py --self-test     -> made-up pages with comments in awkward places, and the checks catching harm

Project doc roadmap/page-publish-plan.md; the owner, 2026-11-08: "GitHub Actions deploys it (Recommended)", and the 800 KB
ceiling applies to the served copy ("confirmed"). The repo keeps the commented source; nothing is ever edited in the output by
hand. tools/site_build.sh (Cloudflare Pages, build queue 126) and, until the site has moved there, .github/workflows/pages.yml run this
on every merge to main and publish the folder.

What is served: the files and folders in SERVED, nothing else (126). index.html, stripped:
- the one inline script: tools/publish/strip_js.js (acorn, a copy kept in tools/publish/) drops comments and the spaces
  around tokens, copies every token's text as is, and checks the tokens are the source's one for one;
- CSS comments inside <style> and HTML comments elsewhere: a small scanner (strings and url(...) skipped); a comment alone on
  its line takes its line with it;
- then (114, roadmap/page-shrink-plan.md) tools/publish/short_names.js: names local to a function become one or two letters, the spaces
  nobody needs inside functions go, and the constants in SOURCE_ONLY are left out. Top-level names stay. It proves on every
  publish that the result is the same program, name for name. SHORTEN = False switches all three off: if the live page ever
  misbehaves, set it, merge, and the copy without comments alone is served again;
- the CSP meta's script hash rewritten for the script served (csp_hash.write), then checked.
Checks before anything is written (any failure: exit 1, nothing published): node --check on the script; csp_hash's problems;
outside the script, the output is the source with exactly the comment spans removed, each span a whole comment; the same ids,
data-* attribute names and tags; and the size line. Owner's ceiling: 800 KB gzipped for the served copy; with SHORTEN off,
past it is only a warning (the owner, 2026-12-16, to "have the 800,000 limit only warn while the off switch is used": "yes"), so
the switch always works.
"""
import sys, os, re, json, shutil, subprocess, gzip, tempfile
from html.parser import HTMLParser
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)   # -I leaves this folder off the path; csp_hash lives here
import csp_hash

ROOT = os.path.abspath(os.path.join(HERE, '..'))
STRIP_JS = os.path.join(HERE, 'publish', 'strip_js.js')
SHORT_JS = os.path.join(HERE, 'publish', 'short_names.js')
SHORTEN = True   # False: the served script keeps its names, spaces and SOURCE_ONLY (114; for an emergency)
SOURCE_ONLY = ['ERROR_CODES']   # constants only our tools read, from the source; refused if one is missing or the page reads it
CEILING = 800_000   # the owner, 2026-11-03: "At 800 KB"; since 027 it applies to the served copy
SCRIPT_RX = re.compile(r'<script>(.*?)</script>', re.S)


class PublishError(Exception):
    pass


def css_comment_spans(css, base):
    """Spans (start, end) of /* ... */ in CSS text, skipping strings and unquoted url(...)."""
    spans, i, n = [], 0, len(css)
    while i < n:
        c = css[i]
        if c in '"\'':
            j = i + 1
            while j < n and css[j] != c:
                if css[j] == '\\': j += 1
                j += 1
            i = j + 1
        elif css.startswith('url(', i) and not css[i + 4:i + 5] in ('"', "'"):
            j = css.find(')', i)
            if j < 0: raise PublishError('CSS: url( without )')
            i = j + 1
        elif css.startswith('/*', i):
            j = css.find('*/', i + 2)
            if j < 0: raise PublishError('CSS: a comment never closed')
            spans.append((base + i, base + j + 2)); i = j + 2
        else:
            i += 1
    return spans


def html_comment_spans(html, script_span):
    """Comment spans outside the script: CSS comments inside <style>, HTML comments elsewhere."""
    spans = []
    s0, s1 = script_span
    for seg_start, seg_end in ((0, s0), (s1, len(html))):
        seg = html[seg_start:seg_end]
        styles = [(m.start(1) + seg_start, m.end(1) + seg_start) for m in re.finditer(r'<style>(.*?)</style>', seg, re.S)]
        for a, b in styles: spans += css_comment_spans(html[a:b], a)
        i = seg_start
        while True:
            j = html.find('<!--', i, seg_end)
            if j < 0: break
            if any(a <= j < b for a, b in styles): i = j + 4; continue
            k = html.find('-->', j + 4, seg_end)
            if k < 0: raise PublishError('HTML: a comment never closed')
            spans.append((j, k + 3)); i = k + 3
    return sorted(spans)


def widen(html, spans):
    """A comment alone on its line(s) takes the line with it, so no blank lines are left."""
    out = []
    for a, b in spans:
        ls = html.rfind('\n', 0, a) + 1
        le = html.find('\n', b); le = len(html) if le < 0 else le
        if html[ls:a].strip() == '' and html[b:le].strip() == '' and le < len(html): a, b = ls, le + 1
        out.append((a, b))
    return out


def cut(text, spans):
    parts, prev = [], 0
    for a, b in spans:
        if a < prev: raise PublishError('overlapping comments')
        parts.append(text[prev:a]); prev = b
    parts.append(text[prev:])
    return ''.join(parts)


def strip_js(js):
    r = subprocess.run(['node', STRIP_JS], input=js.encode('utf-8'), capture_output=True)
    if r.returncode: raise PublishError(r.stderr.decode('utf-8', 'replace').strip() or 'strip_js failed')
    return r.stdout.decode('utf-8')


def short_js(js, leave_out):
    r = subprocess.run(['node', SHORT_JS] + leave_out, input=js.encode('utf-8'), capture_output=True)
    if r.returncode: raise PublishError(r.stderr.decode('utf-8', 'replace').strip() or 'short_names failed')
    return r.stdout.decode('utf-8')


def names(html):
    return (sorted(re.findall(r'\bid="([^"$]*)"', html)), sorted(set(re.findall(r'\s(data-[a-z0-9-]+)=', html))),
            sorted(re.findall(r'<([a-zA-Z][a-zA-Z0-9-]*)[\s>]', html)))


def strip_page(src):
    """index.html's source -> the served copy (str). Raises PublishError on anything but comments going."""
    ms = list(SCRIPT_RX.finditer(src))
    if len(re.findall(r'<script\b', src)) != 1 or len(ms) != 1: raise PublishError('expected exactly one plain <script> in the page')
    m = ms[0]
    spans = widen(src, html_comment_spans(src, (m.start(), m.end())))
    for a, b in spans:
        t = src[a:b].strip()
        if not ((t.startswith('/*') and t.endswith('*/') and '*/' not in t[2:-2]) or (t.startswith('<!--') and t.endswith('-->') and '-->' not in t[4:-3])):
            raise PublishError(f'a cut that is not one whole comment: {t[:60]!r}')
    pre_spans = [s for s in spans if s[1] <= m.start(1)]
    post_spans = [(a - m.end(1), b - m.end(1)) for a, b in spans if a >= m.end(1)]
    js = strip_js(m.group(1))
    out = cut(src[:m.start(1)], pre_spans) + js + cut(src[m.end(1):], post_spans)
    out, _ = csp_hash.write(out)
    check(src, out)
    return out


HTML_IN_JS = re.compile(r'<!--|-->|</?script', re.I)   # what the browser's HTML reader looks for inside a script


def shorten_page(page, leave_out=None):
    """The page without comments -> with its script's local names shortened (short_names.js proves it's the same program)."""
    m = SCRIPT_RX.search(page)
    js = short_js(m.group(1), SOURCE_ONLY if leave_out is None else leave_out)
    if len(HTML_IN_JS.findall(js)) > len(HTML_IN_JS.findall(m.group(1))): raise PublishError('shortening wrote an HTML comment or tag into the script')
    out, _ = csp_hash.write(page[:m.start(1)] + js + page[m.end(1):])
    check_runs(out)
    return out


def served_page(src):
    """index.html's source -> what the site serves."""
    page = strip_page(src)
    return shorten_page(page) if SHORTEN else page


def check_runs(out):
    """One script, which parses, named by the CSP."""
    ms = list(SCRIPT_RX.finditer(out))
    if len(ms) != 1: raise PublishError('the served copy has no single <script>')
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write(ms[0].group(1)); p = f.name
    try:
        r = subprocess.run(['node', '--check', p], capture_output=True)
        if r.returncode: raise PublishError('node --check: ' + r.stderr.decode('utf-8', 'replace').strip()[:300])
    finally: os.unlink(p)
    ps = csp_hash.problems(out)
    if ps: raise PublishError('CSP: ' + '; '.join(ps))


def check(src, out):
    """The checks of the copy without comments (also run by the self-test against harmed copies)."""
    check_runs(out)
    a, b = SCRIPT_RX.search(src), SCRIPT_RX.search(out)
    # The source's names, with comments found by a second, naive reading (a cross-check on the scanner above):
    # HTML comments, and /* */ inside <style>.
    rest = re.sub(r'<!--.*?-->', '', src[:a.start()] + src[a.end():], flags=re.S)
    rest = re.sub(r'<style>.*?</style>', lambda mm: re.sub(r'/\*.*?\*/', '', mm.group(0), flags=re.S), rest, flags=re.S)
    na, nb = names(rest), names(out[:b.start()] + out[b.end():])
    for what, x, y in zip(('ids', 'data-* attributes', 'tags'), na, nb):
        if x != y:
            lost = sorted(set(x) - set(y)) or sorted(set(y) - set(x))
            raise PublishError(f'{what} differ outside the script: {lost[:5]}')
    ta, tb = js_tokens(a.group(1)), js_tokens(b.group(1))
    if ta != tb:
        i = next((i for i, (x, y) in enumerate(zip(ta, tb)) if x != y), min(len(ta), len(tb)))
        raise PublishError(f'the script\'s tokens differ from the source\'s at token {i} ({len(ta)} before, {len(tb)} after)')


def js_tokens(js):
    """The script's tokens, each its own text, as acorn reads them (the same reader strip_js uses)."""
    r = subprocess.run(['node', '-e', 'process.stdout.write(JSON.stringify(require(process.argv[1]).tokens(require("fs").readFileSync(0, "utf8")).list))', STRIP_JS],
                       input=js.encode('utf-8'), capture_output=True)
    if r.returncode: raise PublishError('the script does not parse: ' + r.stderr.decode('utf-8', 'replace').strip()[:300])
    return json.loads(r.stdout.decode('utf-8'))


def gz(data):
    try:
        r = subprocess.run(['gzip', '-9', '-c'], input=data, capture_output=True, check=True)
        return len(r.stdout)
    except (OSError, subprocess.CalledProcessError):
        return len(gzip.compress(data, 9))


# What the site serves, and nothing else (build queue 126; before it everything but four folders was served, 1,087 files with the plans and
# history notes). A name ending in "/" is a folder with all that is in it, so a new picture or data file needs no line here; a new page does.
# Why the rest stays out: a mockup would share the site's browser storage and could pass for the real page (2026-11-08); the browser extension
# is loaded unpacked, never from the site (097); server/ runs on its own Worker (089).
SERVED = ('index.html', 'admin.html', '404.html', 'favicon.svg', 'favicon-32.png', 'apple-touch-icon.png', 'img/', 'data/', 'LICENSE', 'NOTICE.md', 'CNAME')
MAY_BE_MISSING = ('CNAME',)   # only GitHub Pages reads it; it goes when the site has moved to Cloudflare

# 097, bug 4: a served page other than index.html that runs script would run on the same site as the saved logins (IndexedDB tv-logins)
# and every setting the page keeps. So nothing else served may: no <script>, no on...= attribute, no javascript: address. Read as HTML
# (tags and attributes), never as text, so a history note quoting `onmouseover="..."` in its words passes. One page is excepted, by its own
# rule (build queue 096; the owner, 2026-12-17, asked to let admin.html alone run script on these terms: "yes"): admin.html, the map server's
# usage page, only while admin_problems finds nothing: one inline script, named by hash in exactly csp_hash.EXPECTED_ADMIN, no handler or
# javascript: address, and a script that never names this browser's saved data or turns text into code or HTML. Another page needs its own OK.
ADMIN_PAGE = 'admin.html'
ADMIN_NEVER = re.compile(r'localStorage|sessionStorage|indexedDB|\bcookie|\bcaches\b|serviceWorker|\beval\b|\bFunction\b|\bimport\b|innerHTML|outerHTML|insertAdjacentHTML|srcdoc|document\.write|\bopener\b')
SCRIPT_EXT = ('.html', '.htm', '.xhtml', '.svg')


class _ScriptFinder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.why = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == 'script': self.why.append('<script>')
        for k, v in attrs:
            if k.lower().startswith('on'): self.why.append(f'{k}= on <{tag}>')
            elif v and re.match(r'[\s\x00-\x1f]*javascript:', v, re.I): self.why.append(f'javascript: in {k} of <{tag}>')

    handle_startendtag = handle_starttag


def runs_script(text):
    """What in this page would run script (empty: nothing)."""
    f = _ScriptFinder()
    f.feed(text); f.close()
    return f.why


def admin_problems(text):
    """Why admin.html may not be served (empty: it may)."""
    out = csp_hash.problems(text, csp_hash.EXPECTED_ADMIN)
    out += [w for w in runs_script(text) if w != '<script>']
    for m in SCRIPT_RX.finditer(text): out += [f'its script names {w}' for w in sorted(set(ADMIN_NEVER.findall(m.group(1))))]
    return out


def script_pages(files):
    """Served pages other than index.html that would run script (admin.html: outside its rule): [(path, [why])]."""
    out = []
    for f in files:
        if f == 'index.html' or not f.lower().endswith(SCRIPT_EXT): continue
        text = open(os.path.join(ROOT, f), 'rb').read().decode('utf-8', 'replace')
        why = admin_problems(text) if f == ADMIN_PAGE else runs_script(text)
        if why: out.append((f, why))
    return out


def is_served(f):
    """Whether the site serves this path (from the repo's root, with /)."""
    return not any(part.startswith('.') for part in f.split('/')) and any(f.startswith(x) if x.endswith('/') else f == x for x in SERVED)


def in_git():
    """Every file git tracks here, or [] where git can't say (no git, not a clone, or this folder untracked inside another repo)."""
    try: r = subprocess.run(['git', 'ls-files', '-z'], cwd=ROOT, capture_output=True)
    except OSError: return []
    out = r.stdout.decode('utf-8').split('\0') if r.returncode == 0 else []
    return out if 'index.html' in out else []


def in_folder():
    """The same without git: the files in the folder, only under what is served."""
    out = [x for x in SERVED if not x.endswith('/') and os.path.isfile(os.path.join(ROOT, x))]
    for top in (x for x in SERVED if x.endswith('/')):
        for d, dirs, fs in os.walk(os.path.join(ROOT, top)):
            dirs.sort()
            out += [os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/') for f in sorted(fs)]
    return out


def served_files(names=None):
    """The files the site serves, sorted. Raises PublishError when one of SERVED isn't there: a site without its icons or data isn't published."""
    out = sorted(f for f in (names if names is not None else in_git() or in_folder()) if is_served(f))
    gone = [x for x in SERVED if x not in MAY_BE_MISSING and not any(f.startswith(x) if x.endswith('/') else f == x for f in out)]
    if gone: raise PublishError('to be served, but not here: ' + ', '.join(gone))
    return out


ADDRESS = re.compile(r"""(?:href|src)="([^"#$]+)"|window\.open\('([^'$]+)'|['"`]((?:img|data)/[^'"`$]*)""")


def addresses(text):
    """The site's own addresses a page names: in its tags, a window it opens, a picture or data file its script asks for (up to a ${...})."""
    out = {next(g for g in m.groups() if g) for m in ADDRESS.finditer(text)}
    return sorted(a for a in out if not re.match(r'[a-z][a-z0-9+.-]*:|//', a, re.I))


def unserved_addresses(text, files):
    """Those the site wouldn't answer. An address cut at a ${...} is a folder: something in it must be served."""
    def ok(a):
        a = re.sub(r'^\.?/', '', a)
        return a == '' or a in files or (a.endswith('/') and any(f.startswith(a) for f in files))
    return [a for a in addresses(text) if not ok(a)]


def sizes():
    """(source, served) gzipped sizes of index.html: the served copy made and checked in memory, nothing copied (2026-11-08: a
    planning session wanted the number, and --out copies the whole site, 560+ files)."""
    src = open(os.path.join(ROOT, 'index.html'), 'rb').read().decode('utf-8')
    return gz(src.encode('utf-8')), gz(served_page(src).encode('utf-8'))


def past_ceiling(g_out):
    """Past the owner's ceiling: True stops the publish; with SHORTEN off it is said and goes through."""
    if g_out <= CEILING: return False
    if SHORTEN: return True
    print(f'PUBLISH: WARNING: the served copy is past 800 KB ({g_out:,} bytes); published anyway, SHORTEN is off')
    return False


def size_line(g_src, g_out):
    return f'PUBLISH: index.html {g_src:,} bytes gzipped in the source, {g_out:,} served (gzip -9); ceiling {CEILING:,} for the served copy'


def publish(out_dir):
    out_dir = os.path.abspath(out_dir)
    if out_dir == ROOT or ROOT.startswith(out_dir + os.sep): raise PublishError('the output folder must not hold the repo')
    src = open(os.path.join(ROOT, 'index.html'), 'rb').read().decode('utf-8')
    page = served_page(src)
    files = served_files()
    bad = script_pages(files)
    if bad: raise PublishError('a served page other than index.html runs script (097): ' + '; '.join(f'{f} ({", ".join(w[:3])})' for f, w in bad))
    if os.path.isdir(out_dir): shutil.rmtree(out_dir)
    for f in files:
        dst = os.path.join(out_dir, f)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if f == 'index.html': open(dst, 'wb').write(page.encode('utf-8'))
        else: shutil.copy2(os.path.join(ROOT, f), dst)
    g_src, g_out = gz(src.encode('utf-8')), gz(page.encode('utf-8'))
    print(f'PUBLISH: {len(files)} files into {os.path.relpath(out_dir, ROOT) if out_dir.startswith(ROOT) else out_dir}')
    print(size_line(g_src, g_out))
    if past_ceiling(g_out): raise PublishError(f'the served copy is past 800 KB ({g_out:,} bytes): stop and ask the owner')
    print('PUBLISH: ok')


def self_test():
    """Comments in awkward places must go; everything else must stay; the checks must refuse harmed copies."""
    page = '''<!DOCTYPE html>
<html lang="en"><head>
<!-- a comment before the CSP meta -->
<meta http-equiv="Content-Security-Policy" content="CSP">
<meta name="referrer" content="no-referrer">
<style>
  /* a whole-line CSS comment */
  .a::before{content:"/* not a comment */"; background:url(http://x.test/*y*/z.png);}  /* trailing */
  .b{content:'it\\'s /* still text */';}
  .c::after{content:"<!-- not an HTML comment -->";}
</style></head>
<body><div id="one" data-k="v">text <!-- inline html comment --> more</div>
<script>
// a whole-line comment
const s1 = "http://not-a-comment";  // trailing
const s2 = 'a /* not a comment */ b';
const re = /\\/\\/[^/]*\\/\\*/g;
const t = `line one // kept
  /* kept too */ ${1 /* inside a substitution: goes */ + 2}`;
const h = "<!-- kept in a string -->";
/* a block
   over lines */
let a = 1
let b = a
++b
function f(){ return /* the value is on the next line:
  it stays there */
  1 }
const div = 4 / 2 / 1;
</script>
</body></html>
'''
    page = page.replace('content="CSP"', 'content="' + csp_hash.EXPECTED.replace('{hash}', 'x') + '"')
    out = strip_page(page)
    fails = []
    keep = ['"http://not-a-comment"', "'a /* not a comment */ b'", '/\\/\\/[^/]*\\/\\*/g', '`line one // kept\n  /* kept too */ ${', '"<!-- kept in a string -->"',
            'content:"/* not a comment */"', 'url(http://x.test/*y*/z.png)', "'it\\'s /* still text */'", 'content:"<!-- not an HTML comment -->"', 'id="one"', 'data-k="v"', 'let a = 1\nlet b = a\n++b', 'return\n1', '4 / 2 / 1']
    gone = ['a comment before the CSP meta', 'whole-line CSS comment', 'trailing */', 'inline html comment', 'a whole-line comment', '// trailing', 'a block', 'inside a substitution']
    for k in keep:
        if k not in out: fails.append(f'kept text lost: {k!r}')
    for g in gone:
        if g in out: fails.append(f'comment kept: {g!r}')
    if csp_hash.problems(out): fails.append('CSP problems in the output: ' + '; '.join(csp_hash.problems(out)))
    if '\n\n' in out.split('<script>')[0]: fails.append('a blank line left where a whole-line comment was')
    # the checks refuse a harmed copy (each must raise)
    harms = {
        'the CSP hash not rewritten': lambda o: o.replace(csp_hash.script_hash(o), 'A' * 43 + '='),
        'a string holding // cut': lambda o: o.replace('"http://not-a-comment"', '"http:"'),
        'an id lost': lambda o: o.replace('id="one" ', ''),
        'a line break lost (the return then gives back its value)': lambda o: o.replace('return\n1', 'return 1'),
        'a script that no longer parses': lambda o: o.replace('const div = 4 / 2 / 1;', 'const div = 4 / ;'),
    }
    for name, harm in harms.items():
        bad = harm(out)
        if name != 'the CSP hash not rewritten': bad, _ = csp_hash.write(bad)
        try:
            check(page, bad); fails.append(f'the checks passed a harmed copy: {name}')
        except PublishError:
            pass
    for name, bad in {'a comment that never closes': page.replace('-->', '', 1), 'two scripts': page.replace('</body>', '<script>1</script></body>')}.items():
        try:
            strip_page(bad); fails.append(f'strip_page accepted: {name}')
        except PublishError:
            pass
    # 114: the names shortened after that; the switch; the ceiling; a constant left out
    r = subprocess.run(['node', SHORT_JS, '--self-test'], capture_output=True)
    said = r.stdout.decode('utf-8', 'replace').strip()
    print(said)
    if r.returncode or not said.endswith('; 0 problems'): fails.append('short_names.js: its self-test failed ' + r.stderr.decode('utf-8', 'replace').strip()[:200])
    one = page.replace('const div =', 'const ONLY_TOOLS = {"X-1": "said in the source"};\nfunction topName(longName){ /* goes */ return  longName + 1 }\nconst div =')
    short = shorten_page(strip_page(one), ['ONLY_TOOLS'])
    if 'ONLY_TOOLS' in short or 'longName' in short or 'topName' not in short or 'const div = 4 / 2 / 1;' not in short: fails.append('the shortened page is not as it should be')
    if csp_hash.problems(short): fails.append('CSP problems in the shortened page')
    if short.split('<script>')[0].replace(csp_hash.script_hash(short), '') != strip_page(one).split('<script>')[0].replace(csp_hash.script_hash(strip_page(one)), ''): fails.append('shortening changed something outside the script')
    for what, leave in {'a constant the page reads': ['s1b'], "a constant that isn't there": ['NOPE']}.items():
        try:
            shorten_page(strip_page(one.replace('const div =', 'const s1b = 1;\nfunction g(){ return s1b }\nconst div =')), leave); fails.append(f'left out: {what}')
        except PublishError:
            pass
    global SHORTEN, CEILING
    was = SHORTEN, CEILING
    import io, contextlib
    try:
        with contextlib.redirect_stdout(io.StringIO()) as said:
            SHORTEN, CEILING = True, 10
            if not past_ceiling(11) or past_ceiling(10): fails.append('the ceiling does not stop a publish')
            SHORTEN = False
            if past_ceiling(11) or 'WARNING' not in said.getvalue(): fails.append('with SHORTEN off the ceiling stops the publish, or says nothing')
            if served_page(page) != out: fails.append('SHORTEN off does not serve the copy without comments alone')
    finally: SHORTEN, CEILING = was
    # 126: only what is listed is served, with git and without it
    files = served_files()
    if in_git() and in_folder() and sorted(f for f in in_folder() if is_served(f)) != files: fails.append('the list read from the folder is not the one git gives (a file not committed yet?)')
    for f in ('CLAUDE.md', 'x/evil.html', 'evil.html', 'tools/publish.py', 'server/worker.mjs', 'browser-extension/options.html', 'Claude outputs/a.html', 'img/.hidden', '.github/a.yml', 'index.html/x', 'my-index.html', 'data.html'):
        if is_served(f): fails.append(f'{f} would be served')
    for f in ('index.html', '404.html', 'img/a/b.png', 'data/map.0123456789ab.json'):
        if not is_served(f): fails.append(f'{f} would not be served')
    for gone in ('404.html', 'data/'):
        try:
            served_files([f for f in files if not f.startswith(gone)]); fails.append(f'a site without {gone} was accepted')
        except PublishError:
            pass
    for f in ('index.html', ADMIN_PAGE, '404.html'):
        for a in unserved_addresses(open(os.path.join(ROOT, f), encoding='utf-8').read(), files): fails.append(f'{f} asks for {a}, which is not served')
    if unserved_addresses('<img src="img/x/${n}.png"><a href="https://a.test/">a</a><a href="/">b</a>', ['img/x/1.png']): fails.append('unserved_addresses refused a good page')
    for t in ('<a href="CLAUDE.md">a</a>', "fetch('data/gone.json')", '`img/gone/${n}.png`', "window.open('evil.html', '_blank')"):
        if not unserved_addresses(t, files): fails.append(f'unserved_addresses missed {t}')
    # 097, bug 4: no served page but index.html runs script; the finder reads tags, not words
    for f, why in script_pages(files): fails.append(f'a served page runs script: {f} ({", ".join(why[:3])})')
    for name, t in {'a script tag': '<p>x</p><script src="a.js"></script>', 'an inline handler': '<img src="a.png" onerror="go()">',
                    'a javascript: link': '<a href=" JaVaScript:go()">x</a>', 'a handler in SVG': '<svg><circle onload="go()"/></svg>',
                    'a handler in capitals': '<body ONLOAD="go()">'}.items():
        if not runs_script(t): fails.append(f'runs_script missed {name}')
    for name, t in {'words quoting a handler': '<p>A fit named <code>Brawl" onmouseover="..." x="</code> broke the page.</p>',
                    'an escaped script tag': '<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>', 'a plain link': '<a href="https://example.test/">x</a>'}.items():
        if runs_script(t): fails.append(f'runs_script refused {name}')
    # 096: admin.html passes as it is, and each way out of its rule is refused
    adm = open(os.path.join(ROOT, ADMIN_PAGE), encoding='utf-8').read()
    if admin_problems(adm): fails.append('admin.html is refused: ' + '; '.join(admin_problems(adm)[:3]))
    again = lambda t: csp_hash.write(t, csp_hash.EXPECTED_ADMIN)[0]   # an edit with its hash made right, so only the rule can refuse it
    for name, t in {'an edit without a new hash': adm.replace("'use strict';", "'use strict'; let x1 = 1;", 1),
                    'a script reading the saved logins': again(adm.replace("'use strict';", "'use strict'; indexedDB.open('tv-logins');", 1)),
                    'a script writing HTML': again(adm.replace("'use strict';", "'use strict'; document.body.innerHTML = 'x';", 1)),
                    'a wider policy': adm.replace('connect-src https:', 'connect-src * https:', 1),
                    'an inline handler': adm.replace('<main class="ad">', '<main class="ad" onclick="go()">', 1),
                    'a second script': adm.replace('</body>', '<script src="a.js"></script></body>', 1)}.items():
        if t == adm or not admin_problems(t): fails.append(f'admin.html accepted with {name}')
    if [f for f, _ in script_pages([ADMIN_PAGE])]: fails.append('admin.html would not be served')
    # a failure exits 1 (here: an output folder that would hold the repo is refused before anything is deleted)
    with contextlib.redirect_stdout(io.StringIO()):
        if main(['--out', ROOT]) != 1: fails.append('publish exited 0 on a failure')
    for f in fails: print('PUBLISH SELF-TEST', f)
    print(f'PUBLISH SELF-TEST: {len(fails)} problems')
    return 1 if fails else 0


def main(argv):
    if '--self-test' in argv: return self_test()
    if '--size' in argv:
        try:
            g_src, g_out = sizes()
        except (PublishError, subprocess.CalledProcessError, OSError) as e:
            print(f'PUBLISH: FAILED: {e}'); return 1
        print(size_line(g_src, g_out))
        if past_ceiling(g_out): print('PUBLISH: past 800 KB served: stop and ask the owner'); return 1
        return 0
    out = argv[argv.index('--out') + 1] if '--out' in argv and argv.index('--out') + 1 < len(argv) else os.path.join(ROOT, '_site')
    try:
        publish(out)
    except (PublishError, subprocess.CalledProcessError, OSError) as e:
        print(f'PUBLISH: FAILED: {e}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
