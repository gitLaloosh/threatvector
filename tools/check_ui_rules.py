"""The UI rules (v2026.10.29.7, CLAUDE.md "UI rules"). In the update-check chain.

    python3 -I tools/check_ui_rules.py [index.html]          # must end with "0 problems"

The owner approved the controls mockup on 2026-10-29 ("all of your recommendations seem good", then "looks good" on the
text-field mockup): one tag, one switch, one slider, one text field across the site. Checked in the page's <style> as
far as a static read can (the look itself: tools/page_checks/ui_rules_check.py):
  1. tags, not pills: a rule whose selector names a chip, pill or tag has corners of at most 4px (never round) and no
     dashed border (empty states are a faint fill with dim text);
  2. one switch: the switch classes (dmg-sw, mys-sw) are 36x20 with 3px corners, on = #1f6f80; an off state styled on its own
     only for #intelSw (v2026.10.30.2, the owner's one named exception), whose motion stops under prefers-reduced-motion;
  3. one slider: the one global input[type=range] style (a 4px track filled to --p) and rangeFillSet in the script;
     no other rule restyles a slider's track or handle;
  4. one text field: every kind (text, search, select, textarea) has a rest rule with the --bg fill (047); a :focus rule on a text field, select or textarea sets the cyan border and the ring, never amber;
     a field rule's corners are 4px;
  5. one close button (v2026.11.01.3, the owner: "all info and settings panels need to have their own close button in the top
     right"): every panel the script marks role="dialog" has the shared button.x-close near where it is built; no close button
     of its own kind (a bare info-close / chg-close / lk-close class); no rule hides .x-close, except on a hover's tip
     (.ttk-why[role="tooltip"]). (The My Fit picker is a menu on a wide window: its head, with the button, shows on a phone only.)
  6. one chevron for a list's expand / collapse (v2026.11.01.6): Intel's rows, the dossier's hull rows and "Show N more hulls", the
     Fleet tab's fleet headings carry IT_CHEV and no arrow glyph (the cards' CC_CHEV waits for the expand/collapse bug).
Build queue 052 (Project doc roadmap/intel-layout-sov-plan.md section 6; the owner: "sure", "Site panel style", "cyan tick, dark box"):
  7. (rule A) a button vs a map control: the controls on a map (zoom, the rail, the filter column, its panel buttons, the phone's
     filter button, Hide all routes, Paths to you's zoom) are neutral: no amber colour, border or fill in their rules, except the count
     badge that means your alert range (.it-ny-badge.al); the rail's buttons in the zoom buttons' fill and edge;
  8. (rule B) panels over the map: the Wormholes list (.it-whp) and Near You's panel use --panel and a --line border; Near You's rows
     --panel-2;
  9. (rule C) one checkbox and one radio: the global rule (switches excepted) with appearance none, the --bg fill and --field-border,
     checked a cyan border; no other rule sets appearance, a fill or accent-color on a checkbox or radio.
"""
import sys, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
html = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(ROOT, 'index.html'))
src = open(html, encoding='utf-8').read()
problems = []
m = re.search(r'<style>(.*?)</style>', src, re.S)
if not m: sys.exit('no <style> block')
css_start, css = m.start(1), m.group(1)
def line_of(pos): return src.count('\n', 0, css_start + pos) + 1

rules = []   # (selector, body, line)
clean = re.sub(r'/\*.*?\*/', lambda x: ' ' * len(x.group(0)), css, flags=re.S)
for r in re.finditer(r'([^{}]+)\{([^{}]*)\}', clean):
    sel = ' '.join(r.group(1).split())
    if sel.startswith('@'): continue
    rules.append((sel, r.group(2), line_of(r.start(1) + len(r.group(1)) - len(r.group(1).lstrip()))))
def prop(body, name):
    v = None
    for mm in re.finditer(r'(?:^|;)\s*' + re.escape(name) + r'\s*:\s*([^;]+)', body): v = mm.group(1).strip()
    return v
def px(v):
    mm = re.match(r'^(\d+(?:\.\d+)?)px', v or '')
    return float(mm.group(1)) if mm else (999 if v and ('%' in v or v.startswith('999')) else None)

# 1. tags
TAG = re.compile(r'\.[\w-]*(chip|pill|tag)[\w-]*', re.I)
NOT_TAG = ('build-tag', 'mk-tag')   # the version label in the header; mockup-only
for sel, body, ln in rules:
    names = [t.group(0) for t in TAG.finditer(sel)]
    if not names or all(any(n.endswith(x) for x in NOT_TAG) for n in names): continue
    r = px(prop(body, 'border-radius'))
    if r is not None and r > 4: problems.append(f'line {ln}: {sel}: border-radius {prop(body, "border-radius")} (tags have 3-4px corners, never round)')
    if re.search(r'\bdashed\b', body): problems.append(f'line {ln}: {sel}: a dashed border (empty states are a faint fill with dim text)')

# 2. switches
seen_sw = set()
for sel, body, ln in rules:
    for part in sel.split(','):
        p = part.strip()
        if p in ('.dmg-sw', 'input.mys-sw'):
            seen_sw.add(p)
            got = (prop(body, 'width'), prop(body, 'height'), prop(body, 'border-radius'))
            if got != ('36px', '20px', '3px'): problems.append(f'line {ln}: {p}: {got} (one switch: 36px x 20px, 3px corners)')
        if p in ('.dmg-sw:checked', 'input.mys-sw:checked'):
            if (prop(body, 'background') or '').lower() != '#1f6f80': problems.append(f'line {ln}: {p}: on is #1f6f80')
for p in ('.dmg-sw', 'input.mys-sw'):
    if p not in seen_sw: problems.append(f'{p}: no base rule found')
# v2026.10.30.2: the Intel switch's off state is the one exception; no other switch gets an off state, glow or motion of its own
SW = re.compile(r'(mys-sw|dmg-sw|#intelSw|#myShipUse)')
for sel, body, ln in rules:
    for part in (x.strip() for x in sel.split(',')):
        if not SW.search(part): continue
        if (':not(:checked)' in part or re.search(r'(?:^|;)\s*animation\s*:', body)) and not part.startswith('#intelSw'):
            problems.append(f'line {ln}: {part}: an off state or motion of its own (only #intelSw has one, CLAUDE.md "UI rules")')
moving = [ln for s, b, ln in rules if s.startswith('#intelSw') and re.search(r'animation\s*:\s*(?!none)', b)]
if moving and not re.search(r'@media\s*\(prefers-reduced-motion:\s*reduce\)\s*\{\s*#intelSw[^{]*\{animation:none', clean):
    problems.append(f'line {moving[0]}: #intelSw moves, with no prefers-reduced-motion rule that stops it')

# 3. sliders
glob = [b for s, b, _ in rules if s == 'input[type=range]::-webkit-slider-runnable-track']
if len(glob) != 1 or 'var(--p)' not in glob[0]: problems.append('the global slider track (input[type=range]::-webkit-slider-runnable-track, filled to var(--p)) is missing')
for sel, body, ln in rules:
    if re.search(r'(slider-runnable-track|slider-thumb|range-track|range-thumb|range-progress)', sel) and not sel.startswith('input[type=range]'):
        problems.append(f'line {ln}: {sel}: a slider restyled locally (one slider: the global input[type=range] rules)')
if not re.search(r'^function rangeFillSet\(', src, re.M): problems.append('rangeFillSet (fills a slider to its handle) is missing from the script')

# 4. text fields
FIELD = re.compile(r'(input\[type=(text|search)\]|(?<![\w-])select|textarea|\.it-fbar input|\.it-box select)')
for sel, body, ln in rules:
    for part in (x.strip() for x in sel.split(',')):
        if not FIELD.search(part) or 'range' in part: continue
        if part.endswith(':focus') or part.endswith(':focus-visible'):
            bc = prop(body, 'border-color') or ''
            if 'amber' in bc: problems.append(f'line {ln}: {part}: an amber focus border (one text field: cyan border and ring)')
            elif bc and bc != 'var(--cyan)': problems.append(f'line {ln}: {part}: focus border {bc} (one text field: var(--cyan))')
        r = prop(body, 'border-radius')
        if r and r not in ('4px',) and not re.search(r'\b(option|optgroup)\b', part): problems.append(f'line {ln}: {part}: border-radius {r} (text fields have 4px corners)')
# 047 (the owner's hand test: "search box is white, should match the background color, no?"): every kind of text field has a rest rule
# with the --bg fill; without one the browser draws its own (white)
for n in ('input[type=text]', 'input[type=search]', 'select', 'textarea'):
    if not any(n in [x.strip() for x in s_.split(',')] and prop(b, 'background') == 'var(--bg)' for s_, b, _ in rules):
        problems.append(f'{n}: no rule at rest with the --bg fill (the browser would draw its own field)')
need = ['input[type=search]:focus', '.it-fbar select:focus', '.it-box select:focus', 'textarea:focus']
for n in need:
    if not any(n in [x.strip() for x in s.split(',')] and 'var(--accent-ring)' in b for s, b, _ in rules):
        problems.append(f'{n}: no focus rule with the cyan ring')

# 5. one close button
for m_ in re.finditer(r'''role="dialog"|setAttribute\('role', '?[^)]*'dialog''', src):
    if css_start <= m_.start() <= css_start + len(css): continue   # the stylesheet itself
    ln = src.count('\n', 0, m_.start()) + 1
    near = src[max(0, m_.start() - 3000): m_.start() + 3000]
    if 'id="profilePanel"' in src[m_.start() - 200: m_.start() + 200]: near = 'x-close' if re.search(r'class="x-close pp-x"', src) else ''   # the profile's head is drawn by renderProfile
    if 'x-close' not in near: problems.append(f'line {ln}: a panel (role="dialog") with no button.x-close where it is built')
for m_ in re.finditer(r'class="(info|chg|lk)-close"', src):
    problems.append(f'line {src.count(chr(10), 0, m_.start()) + 1}: a close button of its own kind ({m_.group(1)}-close without x-close)')
for sel, body, ln in rules:
    for part in sel.split(','):
        if 'x-close' in part and re.search(r'display\s*:\s*none', body) and not re.search(r'ttk-why\[role="tooltip"\]', part):
            problems.append(f'line {ln}: {part.strip()}: hides the close button')

# 6. one chevron for a list's expand / collapse (v2026.11.01.6, the kill picker's fleets; the open bug "expand/collapse looks and works
#    differently" keeps the cards' own CC_CHEV for now): the list expanders built since v2026.10.31.6 (Intel's rows, the dossier's
#    hull rows and "Show N more hulls", the kill picker's fleet headings) carry Intel's chevron, IT_CHEV, and no arrow glyph
CHEV_BTN = re.compile(r'<button[^>]*?(?:class="(?:it-rawt|pd-exp|fk-kg-h|it-whp-xb)"|data-pd-allhulls=|data-sso="st-list")')   # 046: the wormhole list's Export / Import; 104: EVE standings
n_chev = 0
for m_ in CHEV_BTN.finditer(src):
    if css_start <= m_.start() <= css_start + len(css): continue
    end = src.find('</button>', m_.start()); body = src[m_.start(): end if end > 0 else m_.start() + 600]
    ln = src.count('\n', 0, m_.start()) + 1; n_chev += 1
    if '${IT_CHEV}' not in body: problems.append(f'line {ln}: a list expander without Intel\'s chevron (IT_CHEV)')
    if re.search('[\u25b6\u25bc\u25be\u25b8\u25ba]', body): problems.append(f'line {ln}: a list expander with an arrow glyph (use IT_CHEV)')
if n_chev < 7: problems.append(f'only {n_chev} list expanders found (Intel rows x2, dossier rows, Show N more hulls x2, fleet headings, EVE standings): update rule 6')

# 7. rule A (052): map controls are neutral (never amber, except the alert-range count badge)
MAPCTL = re.compile(r'\.it-map-zoom|\.it-map-rail|\.wh-rail|\.it-map-pb|\.it-map-fbtns|\.it-map-fcur|\.it-map-clr|\.pt-z\b')   # 056: .wh-rail
n_ctl = 0
for sel, body, ln in rules:
    for part in sel.split(','):
        if not MAPCTL.search(part) or '.it-ny-badge.al' in part: continue
        n_ctl += 1
        if re.search(r'amber|#d99a3c|#e8a33d', body, re.I): problems.append(f'line {ln}: {part.strip()}: amber in a map control (rule A: map controls are neutral)')
if n_ctl < 8: problems.append(f'only {n_ctl} map-control rules found: update rule 7')
rail = [b for s_, b, _ in rules if s_.strip() == '.it-map-rail button']
if not rail or 'rgba(18,23,28,.9)' not in rail[0] or 'var(--line)' not in rail[0]: problems.append('.it-map-rail button: not in the zoom buttons\' fill and edge (rule A)')
# 8. rule B (052): panels over the map
for want, fill in (('.it-whp', 'var(--panel)'), ('.it-top .it-nearcol', 'var(--panel)'), ('.it-nearcol .it-nb', 'var(--panel-2)'), ('.wh-pnl', 'var(--panel)')):   # 056: the Wormholes tab's System panel
    hit = [b for s_, b, _ in rules if want in [x.strip() for x in s_.split(',')] and prop(b, 'background') == fill]
    if not hit: problems.append(f'{want}: no rule with the {fill} fill (rule B: panels over the map)')
    elif fill == 'var(--panel)' and 'var(--line)' not in (prop(hit[0], 'border') or ''): problems.append(f'{want}: no --line border (rule B)')
# 9. rule C (052): one checkbox and one radio
CK = 'input[type=checkbox]:not(.mys-sw):not(.dmg-sw):not([role=switch])'
g = [b for s_, b, _ in rules if s_.split(',')[0].strip() == CK]
if not g or prop(g[0], 'appearance') != 'none' or prop(g[0], 'background') != 'var(--bg)' or 'var(--field-border)' not in (prop(g[0], 'border') or ''):
    problems.append(f'{CK}: no global rule with appearance none, the --bg fill and --field-border (rule C)')
if not any(':checked' in s_ and prop(b, 'border-color') == 'var(--cyan)' for s_, b, _ in rules if CK in s_): problems.append('checkbox: no checked rule with a cyan border (rule C)')
for sel, body, ln in rules:
    for part in sel.split(','):
        part = part.strip()
        if not re.search(r'\[type=["\']?(checkbox|radio)', part) or part.startswith(CK) or part.startswith('input[type=radio]'): continue
        if re.search(r'(^|;)\s*(-webkit-)?appearance\s*:|(^|;)\s*background(-color)?\s*:|accent-color', body): problems.append(f'line {ln}: {part}: styles a checkbox or radio outside the one rule (rule C)')

# 10. one look for removing (build queue 097, E10/E14; the owner: "can we try to stick to a pattern?", then "should we even do red at all?"):
#     × (button.x-close) only closes a panel, so its label starts with "Close"; removing an item is the trash button (button.wh-lib.dl,
#     WH_LI.del), drawn like the buttons beside it: no rule colours .wh-lib with --danger (red only on a confirm's .mys-danger)
n_x = 0
for m_ in re.finditer(r'<button\b[^>]*\bclass="[^"]*\bx-close\b[^"]*"[^>]*>', src):
    n_x += 1
    lab = re.search(r'aria-label="([^"]*)"', m_.group(0))
    if not lab or not lab.group(1).startswith('Close'):
        problems.append(f'line {src.count(chr(10), 0, m_.start()) + 1}: a × button (x-close) whose label doesn\'t start with "Close": × only closes a panel; removing is the trash button (button.wh-lib.dl)')
if n_x < 20: problems.append(f'only {n_x} close buttons found: update rule 10')
for sel, body, ln in rules:
    if '.wh-lib' in sel and re.search(r'var\(--danger\)', body): problems.append(f'line {ln}: {sel.strip()}: --danger on the trash button (red only on a confirm\'s .mys-danger)')

# 11. the font list names only fonts the page has (build queue 104; the owner: "Drop it from the font list (Recommended)"): a font the page
#     never loads (no @font-face) stands first only if it is a system font everyone may have, Segoe UI or Arial, as the browser then draws
m_ = re.search(r'--sans:\s*([^;]+);', css)
if not m_: problems.append('the --sans font list is missing: update rule 11')
else:
    faces = set(re.findall(r'@font-face\s*\{[^}]*font-family:\s*[\'"]?([^;\'"]+)', css))
    for f in [x.strip().strip('\'"') for x in m_.group(1).split(',')]:
        if f not in faces and f not in ('Segoe UI', 'Arial', 'sans-serif', 'system-ui', 'Helvetica', 'Helvetica Neue'):
            problems.append(f'--sans names {f!r}, which the page never loads (no @font-face): drop it (build queue 104)')

for p in problems: print('PROBLEM', p)
print(f'UI RULES: {len(problems)} problems')
sys.exit(1 if problems else 0)
