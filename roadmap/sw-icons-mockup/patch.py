"""Prototype of the switcher fix, as text swaps on a copy of index.html (main 6d8dfeb).

The shared menu (ctxMenuOpen) gains o.tools: small .sh-ico icon buttons on the right of its heading, and a list that scrolls
under a heading that stays put. The switcher (chSwOpen) moves Add character / Manage characters into those icons.
Every other menu that uses ctxMenuOpen is unchanged (no tools: the heading and list draw as before; the max-height only
matters for a menu taller than the window, which couldn't be reached before anyway).

Usage: python3 -I patch.py <index.html> <out.html>
"""
import sys
src, out = sys.argv[1:3]
h = open(src, encoding='utf-8').read()

def swap(old, new, n=1):
    global h
    c = h.count(old)
    assert c == n, f'expected {n} of {old[:70]!r}, found {c}'
    h = h.replace(old, new)

# CSS: the menu is a column no taller than the window; only its list scrolls; a heading with tools lays them out on the right.
swap("  .it-rp-menu.ctx-menu{position:fixed; z-index:70; max-width:calc(100vw - 8px);}",
     "  .it-rp-menu.ctx-menu{position:fixed; z-index:70; max-width:calc(100vw - 8px); display:flex; flex-direction:column; max-height:calc(100vh - 8px); max-height:calc(100dvh - 8px);}\n"
     "  .ctx-menu .it-rp-btns{min-height:0; overflow-y:auto; overscroll-behavior:contain;}\n"
     "  .ctx-menu .it-rp-mh.ctx-mt{display:flex; align-items:center; gap:6px; padding:0 0 6px 6px;} .ctx-mt .ctx-tl{margin-left:auto; display:inline-flex; gap:4px;}")

# heading: tools after the name (data-ctx-t), the same .sh-ico look as the Maps popover's New / Join and the Access list's Add members
swap("function ctxMenuHeadHtml(o){ return o.name ? `<div class=\"it-rp-mh\"><b>${escapeHtml(o.name)}</b> <span class=\"d\">${escapeHtml(o.sub || '')}</span></div>` : ''; }",
     "function ctxMenuHeadHtml(o){ return o.name ? `<div class=\"${escapeHtml(o.tools ? 'it-rp-mh ctx-mt' : 'it-rp-mh')}\"><b>${escapeHtml(o.name)}</b> <span class=\"d\">${escapeHtml(o.sub || '')}</span>${ctxMenuToolsHtml(o)}</div>` : ''; }\n"
     "function ctxMenuToolsHtml(o){ return o.tools ? `<span class=\"ctx-tl\">${shJoinHtml(o.tools.map((t, k) => ({t, k})), ctxMenuToolHtml)}</span>` : ''; }\n"
     "function ctxMenuToolHtml(x){ return `<button type=\"button\" class=\"sh-ico\" role=\"menuitem\" data-ctx-t=\"${Number(x.k)}\" aria-label=\"${escapeHtml(x.t.label)}\" title=\"${escapeHtml(x.t.label)}\">${ctxToolSvgHtml(x.t.ico)}</button>`; }\n"
     "function ctxToolSvgHtml(k){ return k === 'addm' ? SH_ADDM_SVG : k === 'list' ? CHG_LIST_SVG : ''; }   // the tools' icons: constants only")

# a click on a tool runs it, as a click on an item does
swap("    const b = e.target.closest('button[data-ctx-i]'); if(!b) return;",
     "    const t = e.target.closest('button[data-ctx-t]'); if(t){ const x = (o.tools || [])[Number(t.dataset.ctxT)]; ctxMenuClose(false); if(x && x.act) x.act(); return; }\n"
     "    const b = e.target.closest('button[data-ctx-i]'); if(!b) return;")

# the first focus goes to the first item (a character), not to a tool in the heading; arrows still reach the tools
swap("  const b = m.querySelector('button'); if(b) b.focus({preventScroll: true});",
     "  const b = m.querySelector('.it-rp-btns button') || m.querySelector('button'); if(b) b.focus({preventScroll: true});")

# the switcher: characters only in the list; the two actions as icons in the heading (icons set by the mockup's switches)
swap("  items.push({label: 'Add character…', act: () => { ch.ask = 'add'; openProfile('eve'); }}, {label: 'Manage characters…', act: () => openProfile('eve')});\n"
     "  b.setAttribute('aria-expanded', 'true');\n"
     "  ctxMenuOpen({name: 'Your characters', items, x: r.left, y: r.bottom + 4, opener: b});",
     "  const tools = [{label: 'Add character…', ico: 'addm', act: () => { ch.ask = 'add'; openProfile('eve'); }}, {label: 'Manage characters…', ico: 'list', act: () => openProfile('eve')}];\n"
     "  b.setAttribute('aria-expanded', 'true');\n"
     "  ctxMenuOpen({name: 'Your characters', items, tools, x: r.left, y: r.bottom + 4, opener: b});")

# a list icon without its own size (CHG_LIST_SVG) gets the tools' 15 px
swap("  .ctx-menu .it-rp-btns{min-height:0; overflow-y:auto; overscroll-behavior:contain;}",
     "  .ctx-menu .it-rp-btns{min-height:0; overflow-y:auto; overscroll-behavior:contain;} .ctx-tl svg:not([width]){width:15px; height:15px;}")

# the limit, said before the trip to EVE (the owner: "keep the limit and have the page say so before the trip to EVE"): a new character
# (Add character, or Log in on an unsaved Local-log character's row) while 20 are saved gets a note in place of the permission list and
# the login button. Log in again for a saved character is untouched. SSO-09 stays for a character added in another tab meanwhile.
swap("function chAddBoxHtml(c, n){\n",
     "function chAddBoxHtml(c, n){\n  if((!c || !chOf(c.id)) && chList().length >= CH_MAX) return chFullHtml(c);\n")
swap("function chForBoxHtml(c){",
     "function chFullHtml(c){ return `<div class=\"${escapeHtml('ch-addp' + (c ? ' ch-for' : ''))}\" role=\"group\" aria-label=\"Add a character\"><div class=\"ch-addh\">${escapeHtml(c ? 'Log in:' : 'Add a character')} <b>${escapeHtml(c ? c.name : '')}</b></div><div class=\"wh-note\">${escapeHtml(`This browser keeps up to ${CH_MAX} characters. Remove one to add another.`)}</div><div class=\"ch-go\">${chCancelHtml(1)}</div></div>`; }\nfunction chForBoxHtml(c){")

open(out, 'w', encoding='utf-8').write(h)
print('patched', out)
