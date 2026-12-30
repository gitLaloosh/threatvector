"""Subtext rule (v2026.10.14.48, roadmap/subtext-plan.md). In the update-check chain.

    python3 -I tools/check_subtext.py [index.html]          # must end with "0 problems"

The owner (2026-10-24): "the subtext in the tool is a little overwhelming and distracts from important values ... address
it as a site wide design choice"; decided: "works as written. info icon opens a panel over the page. the 40 character
limit is fine." The rule, enforced here as far as a static read can:
  1. one line of context under a value: every ctxHtml(...) whose text is written in the code is <= CTX_MAX (40)
     characters (a template's ${...} parts count as one character each; live values are cut with an ellipsis);
  2. how a card works lives behind its info button: CARD_INFO keys are card keys (CARD_NAMES), or "<key>#<variant>"
     for a variant of a card's text (v2026.10.14.49), every infoBtnHtml(key) has a CARD_INFO entry, every CARD_INFO
     entry is used, and every {card:key} in the text is a CARD_NAMES key; and (build queue 036, the owner: "Cap in
     check_subtext (Recommended)") a panel is short: at most INFO_OPEN_MAX (85) words in its open part (the paragraphs
     not folded under a "[Heading]") and INFO_ALL_MAX (210) in all, words counted after {card:key} is filled; Intel at
     most 600 in all (410 until 047; the owner: "for now, let's allow it to go beyond the 350 cap"); `fleet` and `vs` exempt while
     their cards are hidden (INFO_CAP_EXEMPT);
  4. (nothing moves) is checked in the page: tools/page_checks/no_shift_check.py.
  6. (since v2026.10.14.50) no text coloured --text-faint (below 4.5:1 contrast on the cards), except a disabled
     control marked "faint: disabled" on its line.
"""
import sys, os, re, json

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
html = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(ROOT, 'index.html'))
src = open(html, encoding='utf-8').read()
problems = []
def line_of(pos): return src.count('\n', 0, pos) + 1

def grab(name):
    m = re.search(r'const ' + name + r' = (\{.*?\n\});', src, re.S)
    if not m: sys.exit(f'{name} not found in {html}')
    return json.loads(m.group(1))
NAMES, INFO = grab('CARD_NAMES'), grab('CARD_INFO')
m = re.search(r'const CTX_MAX = (\d+);', src)
CTX_MAX = int(m.group(1)) if m else 40
if CTX_MAX != 40: problems.append(f'CTX_MAX is {CTX_MAX}; the owner settled on 40 ("the 40 character limit is fine")')

# 2. info panels
for k, paras in INFO.items():
    # v2026.10.14.49: "<card key>#<variant>" is a variant of a card's text (the Anhinga's Mode: "tdmode#primary")
    if k.split('#')[0] not in NAMES: problems.append(f'CARD_INFO["{k}"]: not a card key in CARD_NAMES (a variant is "<card key>#<variant>")')
    if not isinstance(paras, list) or not paras or not all(isinstance(p, str) and p.strip() for p in paras):
        problems.append(f'CARD_INFO["{k}"]: must be a list of non-empty paragraphs')
        continue
    # v2026.10.30.2: "[Heading] text" folds under its heading, "**Lead:** text" starts in bold (infoParaHtml): neither empty
    for p in paras:
        if p.startswith('[') and not re.match(r'^\[[^\]]+\]\s+\S', p): problems.append(f'CARD_INFO["{k}"]: a folded section is "[Heading] text": {p[:40]!r}')
        if p.startswith('**') and not re.match(r'^\*\*[^*]+\*\*\s*\S', p): problems.append(f'CARD_INFO["{k}"]: a bold lead is "**Lead:** text": {p[:40]!r}')
    # other cards are named as {card:key} (infoBtnHtml fills the name in), so a rename stays one edit
    for p in paras:
        for ck in re.findall(r'\{card:([^}]*)\}', p):
            if ck not in NAMES: problems.append(f'CARD_INFO["{k}"]: {{card:{ck}}} is not a key in CARD_NAMES')
# build queue 036: the length cap (Project doc roadmap/info-panels-plan.md, item 4)
INFO_OPEN_MAX, INFO_ALL_MAX = 85, 210
INFO_ALL_MAX_BY_KEY = {'intel': 776, 'whmap': 527, 'whmap#mass': 297}   # the owner, 2026-11-11: "for now, let's allow it to go beyond the 350 cap"; 2026-11-13 (047): "push the cap to 600 and add what you need to"; 2026-11-15 (052, the plan's Q3): "raise it"; 2026-11-16 (041 and 057): "Raise to 670 (Recommended)"; whmap 320, 2026-11-17 (build queue 059, the plan's Q9): "your recommendation works"; whmap 340, 2026-11-19 (build queue 061, the plan's Q7): "Raise the limit to 340 (Recommended)"; intel 675 and whmap 400, 2026-11-20 (build queue 062, the plan's Q15): "Raise the caps (Recommended)"; intel 716, 2026-11-20 (build queue 065, the plan's Q7): "Raise cap ~40, mockup yes (Recommended)", set from the final count; whmap 410, 2026-11-23 (build queue 070, the plan's Q10): "Raise to ~410 (Recommended)", set from the final count; 2026-11-23 (071, Home on the map): "Raise to ~738 (Recommended)", set from the final count (741); 2026-11-24 (build queue 067, Distance in light years, the build review): "Raise to ~754 (Recommended)", set from the final count (754); 2026-11-25 (build queue 068, Sov hubs, the plan's Q6): "Every 2 min, raise cap (Recommended)", set from the final count (765); 2026-11-21 (build queue 069, Activity (past hour), the plan's Q4/Q5): "Mockup yes, raise cap (Recommended)", set from the final count (776); whmap 420, 2026-12-05 (build queue 083, the plan's Q7): "Raise ~10 words, name Types (Recommended)", set from the final count (420); whmap 492, 2026-12-12 (build queue 095, the plan's D12): "Raise to ~480 (Recommended)", set from the final count with the snapping line added at the build review; whmap 501, 2026-12-14 (build queue 106, the combat sites guide, the plan's section 8): "Raise to ~500 (Recommended)", set from the final count; whmap 526, 2026-12-15 (build queue 111, a system's bookmarks, the plan's Q1): "Raise the cap ~25 (Recommended)", set from the final count; whmap 527, 2026-12-20 (build queue 116, gas sites, the build review's R4): "Raise the cap to 527 (Recommended)", set from the final count; whmap#mass 265, 2026-12-28 (build queue 136, the plan's section 7): "yes", set from the final count; whmap#mass 297, 2026-12-30 (build queue 140, who is stranded if a hole closes, the plan's section 6): "raise it", set from the final count
INFO_CAP_EXEMPT = {}   # build queue 038: the hidden 'fleet' and 'vs' panels were taken out with their cards
def _name(ck):
    v = NAMES.get(ck, ck)
    return v if isinstance(v, str) else str(v.get('name', ck)) if isinstance(v, dict) else str(v)
def _words(p): return len(re.sub(r'\{card:([^}]*)\}', lambda m: _name(m.group(1)), p).split())
for k, paras in INFO.items():
    if k in INFO_CAP_EXEMPT or not isinstance(paras, list): continue
    op = sum(_words(p) for p in paras if isinstance(p, str) and not p.startswith('['))
    al = sum(_words(p) for p in paras if isinstance(p, str))
    cap = INFO_ALL_MAX_BY_KEY.get(k, INFO_ALL_MAX)
    if op > INFO_OPEN_MAX: problems.append(f'CARD_INFO["{k}"]: {op} words before the folds (max {INFO_OPEN_MAX}); fold the rest under a [Heading] or move how it is built to METHODOLOGY.md')
    if al > cap: problems.append(f'CARD_INFO["{k}"]: {al} words in all (max {cap}); move how it is built to METHODOLOGY.md')
for k in INFO_CAP_EXEMPT:
    if k not in INFO: problems.append(f'INFO_CAP_EXEMPT names "{k}", which has no CARD_INFO entry: take it out')
used = set()
for mm in re.finditer(r'infoBtnHtml\(\s*([\'"`])([^\'"`]+)\1\s*\)', src):
    k = mm.group(2); used.add(k)
    if k not in INFO: problems.append(f'line {line_of(mm.start())}: infoBtnHtml("{k}") has no CARD_INFO entry')
for mm in re.finditer(r'infoBtnHtml\(\s*(?![\'"`])', src):
    if 'function infoBtnHtml' not in src[max(0, mm.start() - 9):mm.start() + 12]:
        problems.append(f'line {line_of(mm.start())}: infoBtnHtml(...) with a computed key; write the key as a literal so it can be checked')
for k in INFO:
    if k not in used: problems.append(f'CARD_INFO["{k}"] is never shown (no infoBtnHtml("{k}"))')

# 1. context lines written in the code
ctx_n = 0
for mm in re.finditer(r'ctxHtml\(\s*([\'"`])', src):
    if src[max(0, mm.start() - 9):mm.start()].endswith('function '): continue
    q = mm.group(1); i = mm.end(); depth = 0; buf = ''
    while i < len(src):
        c = src[i]
        if c == '\\': buf += src[i:i + 2]; i += 2; continue
        if q == '`' and src.startswith('${', i) and depth == 0:
            depth = 1; buf += '\x00'; i += 2; continue
        if depth:
            depth += {'{': 1, '}': -1}.get(c, 0); i += 1; continue
        if c == q: break
        buf += c; i += 1
    ctx_n += 1
    if len(buf) > CTX_MAX:
        problems.append(f'line {line_of(mm.start())}: context line of {len(buf)} characters (max {CTX_MAX}): {buf.replace(chr(0), "${…}")[:70]!r}')

# 6. context text uses --text-dim (v2026.10.14.50, phase S3: a failure now). --text-faint (#4d5960) is under 4.5:1 on
# the cards, so text may use it only on a disabled control (exempt from the contrast rule), marked on its line with
# "faint: disabled". Borders (border-color) don't count.
faint_ok = 0
for mm in re.finditer(r'(?<![-\w])color\s*:\s*var\(--text-faint\)', src):
    ln = src[src.rfind('\n', 0, mm.start()) + 1:src.find('\n', mm.end())]
    if 'faint: disabled' in ln: faint_ok += 1; continue
    problems.append(f'line {line_of(mm.start())}: text coloured --text-faint (too faint to read; use --text-dim, or mark a disabled control "faint: disabled"): {ln.strip()[:80]!r}')
print(f'{faint_ok} disabled controls keep --text-faint')
for p in problems: print('PROBLEM:', p)
print(f'{len(INFO)} info panels ({", ".join(sorted(used))}), {ctx_n} context lines in the code; {len(problems)} problems')
sys.exit(1 if problems else 0)
