"""Mockup for delivery 1 of the System dossier (J-space fixes for the Systems tab): the real page (index.html) with the planned changes
as a prototype, beside today's code, switched by the mockup bar ("Today" | "After").
python3 -I build_j1.py <repo>/index.html <out.html> [<system-dossier-mockup folder>]
The "After" functions are made from the page's own source by the exact replacements the plan lists (REPL below), so the mockup shows
the planned code, not a lookalike. Made-up kills in one C3 wormhole (mock_j1.js, every pilot and group invented); you are in that hole,
come in through Hek (a made-up chain on the Wormholes map); Intel is "on" with a made-up character, as the page's checks set it."""
import base64, json, os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SD = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', 'system-dossier-mockup')   # the system dossier mockup's data maker (its folder)
INP, OUT = sys.argv[1], sys.argv[2]
src = open(INP, encoding='utf-8').read()

def fn(name):   # a top-level function's source, from "function name(" / "async function name(" to its closing "}" at column 0
    m = re.search(r'^(async )?function ' + name + r'\(', src, re.M)
    end = src.index('\n}\n', m.start()) + 2
    return src[m.start():end]

REPL = {   # function -> [(today's text, the plan's text)]
  'saActSystem': [
    ("name: itSysName(sa.intel.sys), from: 'intel'", "name: whName(sa.intel.sys), from: 'intel'"),
    ("const id = itMySys();\n    return id ? {id, name: itSysName(id), from: 'me'} : {none: itNoSysJ() || 'Your location isn’t known yet (Intel reads it from your Local log)'};",
     "const id = saMySys();\n    return id ? {id, name: whName(id), from: 'me'} : {none: 'Your location isn’t known yet (Intel reads it from your Local log)'};"),
    ("const id = sysFindId(t, 'k');", "const id = sysFindId(t, 'all');"),
    ("return id ? {id, name: itSysName(id), from: 'typed'} : {err: codedError('SYS-03', `“${t}” isn't a system with stargates that the page knows`)};",
     "return id ? {id, name: whName(id), from: 'typed'} : {err: codedError('SYS-03', `“${t}” isn’t a wormhole system or a system with stargates that the page knows`)};"),
  ],
  'saSetHtml': [
    ("(itMySys() ? `: ${escapeHtml(itSysName(itMySys()))}` : ' (not known yet)')", "(saMySys() ? `: ${escapeHtml(whName(saMySys()))}` : ' (not known yet)')"),
    ("`An Intel Assess uses its own system (now ${escapeHtml(itSysName(sa.intel.sys))}).`", "`An Intel Assess uses its own system (now ${escapeHtml(whName(sa.intel.sys))}).`"),
    ("'An Intel Assess always uses the system it sends.'} Systems with stargates only.</div>", "'An Intel Assess always uses the system it sends.'} Wormhole systems too.</div>"),
  ],
  'saSetRender': [
    ("sysSuggest(inp.value, 8, 'k')", "sysSuggest(inp.value, 8, 'all')"),
    ("pick: (id) => { inp.value = itSysName(id); saSetChange(inp); }", "pick: (id) => { inp.value = whName(id); saSetChange(inp); }"),
  ],
  'saSetChange': [
    ("const r = sysFind(v, 'k'), id = typeof r === 'number' ? r : null;", "const r = sysFind(v, 'all'), id = typeof r === 'number' ? r : null;"),
    ("sa.setMsg = withCode(`“${v}” isn't a system with stargates that the page knows`, 'SYS-03');", "sa.setMsg = withCode(`“${v}” isn’t a wormhole system or a system with stargates that the page knows`, 'SYS-03');"),
    ("saSet.typed = itSysName(id);", "saSet.typed = whName(id);"),
  ],
}
after = ["// The planned new helper (D3): on the Systems tab, \"your location\" in a wormhole is the hole itself; elsewhere Intel's own (itMySys).",
         "function saMySys(){ return typeof whInJ === 'function' && whInJ() ? whState().last : itMySys(); }"]
for name, pairs in REPL.items():
    t = fn(name)
    for a, b in pairs:
        assert t.count(a) == 1, (name, a)
        t = t.replace(a, b)
    after.append(t.replace(f'function {name}(', f'function {name}_after(', 1))
open(os.path.join(HERE, 'after_j1.js'), 'w', encoding='utf-8').write('\n'.join(after) + '\n')

# made-up data: the system dossier mockup's, with you in its C3
sys.argv = [sys.argv[0], INP, '/dev/null']
ns = {'__file__': os.path.join(SD, 'build_sd.py'), '__name__': 'sd'}
code = open(os.path.join(SD, 'build_sd.py'), encoding='utf-8').read().split("CSP = ")[0]   # its data part only
exec(compile(code, 'build_sd.py', 'exec'), ns)
data = ns['data']
CSP = '<meta http-equiv="Content-Security-Policy" content="img-src https://images.evetech.net data: blob:; connect-src \'none\'; font-src data:; media-src data: blob:">'
s = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>', CSP, src, count=1)
mock = open(os.path.join(HERE, 'mock_j1.js'), encoding='utf-8').read().replace('__MKDATA__', json.dumps(data, separators=(',', ':')))
i = s.index('>', s.index('<head')) + 1
s = s[:i] + '<script>' + mock + '</script>' + s[i:]
j = s.rindex('</body>')
proto = open(os.path.join(HERE, 'after_j1.js'), encoding='utf-8').read() + open(os.path.join(HERE, 'proto_j1.js'), encoding='utf-8').read()
s = s[:j] + '<script>' + proto + '</script>' + s[j:]
open(OUT, 'w', encoding='utf-8').write(s)
print('built', OUT)
