"""Research mockup (2026-12-12): the combat sites guide on the real page. python3 -I patch_cs.py <index.html> <wh-sites.json> <out.html>"""
import sys, os
D = os.path.dirname(os.path.abspath(__file__))
src, data, out = sys.argv[1:4]
p = open(src, encoding='utf-8').read()
def rep(old, new, n=1):
    global p
    if p.count(old) != n: raise SystemExit(f'anchor found {p.count(old)} times, wanted {n}: {old[:70]!r}')
    p = p.replace(old, new)
css = open(os.path.join(D, 'cs.css'), encoding='utf-8').read()
js = open(os.path.join(D, 'cs.js'), encoding='utf-8').read()
rep('  /* 083: the Types lookup.', css + '  /* 083: the Types lookup.')
btn = """`<button type="button" class="it-map-clr wh-tb" data-wh-pop="types" """
i = p.index(btn); j = p.index('\n', i)
p = p[:j] + """\n    + `<button type="button" class="it-map-clr wh-tb" data-wh-pop="sites" aria-expanded="false" title="Combat sites by class: waves, triggers, what they take" aria-label="Combat sites">${WH_CS_SVG}<span>Sites</span></button>`   // combat sites guide""" + p[j:]
rep("""    + `<div class="wh-pop" data-pop="types" role="dialog" aria-label="Hole types" hidden>${whTyHeadHtml()}<div data-wh-ty-body></div></div>`""",
    """    + `<div class="wh-pop" data-pop="types" role="dialog" aria-label="Hole types" hidden>${whTyHeadHtml()}<div data-wh-ty-body></div></div>`
    + `<div class="wh-pop" data-pop="sites" role="dialog" aria-label="Combat sites" hidden>${whCsHeadHtml()}<div data-wh-cs-body></div></div>`""")
rep("""  if(k === 'types' && open){ whTy.pick = null; whTy.det = ''; whTyPaint(true); }   // 083""",
    """  if(k === 'types' && open){ whTy.pick = null; whTy.det = ''; whTyPaint(true); }   // 083
  if(k === 'sites' && open) whCsOpen();""")
rep('// ==== 083 end ====', '// ==== 083 end ====\n' + js)
rep("""    if(d.whTy){ whTyTap(b); return; }   // 083: a code in the Types lookup""",
    """    if(d.whTy){ whTyTap(b); return; }   // 083: a code in the Types lookup
    if(b.closest('.wh-pop[data-pop="sites"]') && whCsClick(b)) return;""")
rep("""    if(f.dataset.whTa !== undefined) whP3(whFocus()).text = f.value;""",
    """    if(f.dataset.whTa !== undefined) whP3(whFocus()).text = f.value;
    if(f.dataset.whCsDps !== undefined) whCsInput(f);""")
rep(' "whmap#mass": [', ''' "whmap#sites": [
  "Each wormhole class’s combat, data and relic sites: what spawns, what it takes and how to run it. Opens on the class of the system in focus.",
  "[The numbers] Damage, HP, repairs and EWAR are worked out from EVE’s game data. A wave counts its largest spawn. To break reps: the damage one Sleeper needs to die while its own and its wave’s remote repairs work on it.",
  "[Triggers] Which ships come in each wave and which kill starts the next come from players (EVE University wiki); CCP doesn’t publish them, so they can be out of date. Kill order: scram, web and neut first, then remote repairers, then the most damage; the trigger last.",
  "[Your DPS] Kept in this browser per class. Clear time counts shooting only, not their reps or travel."
 ],
 "whmap#mass": [''')
rep("'whmap#types': 'How the Types lookup works',", "'whmap#types': 'How the Types lookup works', 'whmap#sites': 'How the combat sites guide works',")
rep('// ==== 083 end ====\n', '// ==== 083 end ====\nconst WH_CS_MOCK = ' + open(data, encoding='utf-8').read() + ';   // the mockup only: the build fetches data/wh-sites.json\n')
open(out, 'w', encoding='utf-8').write(p)
print('wrote', out)
