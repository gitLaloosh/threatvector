"""The NPC view's mockup: puts npc.js / npc.css into a copy of the real page and turns the NPC names into buttons where the build will.
    python3 -I patch.py <repo> <out.html>"""
import sys, os, json, re
R, out = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: open(p, encoding='utf-8').read()
h = rd(os.path.join(R, 'index.html'))
def sub(a, b, n=1):
    global h
    assert h.count(a) == n, (h.count(a), a[:90]); h = h.replace(a, b)
sub('  /* 083: the Types lookup', rd(os.path.join(H, 'npc.css')) + '  /* 083: the Types lookup')
sub('// ==== combat sites guide end ====\n', '// ==== combat sites guide end ====\n' + rd(os.path.join(H, 'npc.js')) + 'const WH_CS_MOCK = ' + rd(os.path.join(R, 'data/wh-sites.json')).strip() + ';\n')
sub("    const r = await fetch(WH_CS_URL); if(!r.ok) throw new Error(String(r.status));\n    const d = await r.json();", "    const d = WH_CS_MOCK;   // mockup only")
# names -> buttons: the guide
sub("return `<li>${escapeHtml(`${whCsN(lo, hi)}× ${s.n}`)} <span>", "return `<li>${escapeHtml(`${whCsN(lo, hi)}× `)}${npcGoHtml(s.id, s.n)} <span>")
sub("function whCsLisHtml(li){ return li.map(x => `<li>${escapeHtml(x)}</li>`).join(''); }", "function whCsLisHtml(li, ships){ return li.map(x => `<li>${npcLinkTxt(x, ships || [])}</li>`).join(''); }")
sub("  return `<ul class=\"wh-cs-ul\">${whCsLisHtml(li)}</ul>`;\n}\nfunction whCsGasHowHtml", "  return `<ul class=\"wh-cs-ul\">${whCsLisHtml(li, s.esc.flat().map(([, , i]) => whCsShip(i)))}</ul>`;\n}\nfunction whCsGasHowHtml")
sub("${escapeHtml(t)}</div>`;\n}\n// D4:", "${npcLinkTxt(t, r.stuck ? [r.stuck] : [])}</div>`;\n}\n// D4:")
sub("data-wh-cs-res>${escapeHtml(whFcVerdict(s, you, R))}</p>", "data-wh-cs-res>${npcLinkTxt(whFcVerdict(s, you, R), R.filter(r => r.stuck).slice(0, 1).map(r => r.stuck))}</p>")
sub("then the most damage; the trigger last.</span>'", "then the most damage; the trigger last. Press a name for its details.</span>'")
sub("&& !ev.target.closest('.ctx-menu')) whPopClose();", "&& !ev.target.closest('.ctx-menu') && !ev.target.closest('.npc-v')) whPopClose();")
# the dossiers, Last Kill, D-Scan
sub("h += `<span class=\"h\">${escapeHtml(`${gdNm(t)}${c > 1 ? ` ×${c}` : ''}`)}</span>`; return h; }", "h += `<span class=\"h\">${(gd.d.info.get(t) || {}).cat === NPC_CAT ? npcGoHtml(t, gdNm(t)) : escapeHtml(gdNm(t))}${escapeHtml(c > 1 ? ` ×${c}` : '')}</span>`; return h; }")
sub("  const totalAttackers = (km.attackers || []).length - 1;", "  const npcs = new Set(); await analyzeChunks([...new Set(others.filter(a => !a.character_id && a.ship_type_id).map(a => a.ship_type_id))], async (id) => { const g = await getGroup((await getType(id)).group_id); if(g.category_id === NPC_CAT) npcs.add(id); }, 4);\n  const totalAttackers = (km.attackers || []).length - 1;")
sub('<span class="lk-att-ship" role="cell"${hullClassTitleAttr(a.ship_type_id)}>${escapeHtml(ship)}</span>', '<span class="lk-att-ship" role="cell"${hullClassTitleAttr(a.ship_type_id)}>${npcs.has(a.ship_type_id) ? npcGoHtml(a.ship_type_id, ship) : escapeHtml(ship)}</span>')
sub(".map(t => [t.name, {n: typeCounts.get(t.name) || 1, g: t.group.name}])),", ".map(t => [t.name, {n: typeCounts.get(t.name) || 1, g: t.group.name, npc: t.group.category_id === NPC_CAT ? t.typeId : 0}])),")
sub('<span title="${escapeHtml(o.g)}">${escapeHtml(k)} ×${o.n}</span>`).join(\', \')', '<span title="${escapeHtml(o.g)}">${o.npc ? npcGoHtml(o.npc, k) : escapeHtml(k)} ×${o.n}</span>`).join(\', \')')
# the shared card builders: an NPC's EWAR chance, its remote repairs; no ship info button or module count on an NPC's cards
sub("function ewarEffectText(m){\n", "function ewarEffectText(m){\n  if(m.kind === 'npcrep') return `${ewarR1(m.hpPerCycle)} HP/cycle (${ewarR1(m.hpPerCycle / m.sec)} HP/s)`;\n  if(m.kind === 'npcjam') return 'breaks every lock';\n")
sub("ewarRangeText(m), ewarEffectText(m)].filter(Boolean).join(' · ');", "ewarRangeText(m), ewarEffectText(m), m.chance ? `${Math.round(m.chance * 100)}% a cycle` : ''].filter(Boolean).join(' · ');")
sub("""<span class="card-tools"><span class="ewar-card-count">${countText}${typeCount > 1 ? `, ${typeCount} types` : ''}</span>${infoBtnHtml('ewar')}</span>""", """${f.npc ? '' : `<span class="card-tools"><span class="ewar-card-count">${countText}${typeCount > 1 ? `, ${typeCount} types` : ''}</span>${infoBtnHtml('ewar')}</span>`}""")
m = re.search(r"\n        <span class=\"card-tools\"><span class=\"resistance-total\">.*", h); l = m.group(0); assert "${infoBtnHtml('rs')}" in l, l[-200:]
h = h.replace(l, l.replace("${infoBtnHtml('rs')}", "${f.npc ? '' : infoBtnHtml('rs')}"))
sub("bpTitle = `No repair module fitted on this layer — pure buffer, no sustained regen to race against`;", "bpTitle = f.npc ? 'It doesn’t repair this layer' : `No repair module fitted on this layer — pure buffer, no sustained regen to race against`;")
sub("bpTitle = `${l.rep.activeDps.toLocaleString()} DPS active (Shield Booster) + ${l.rep.passiveDps.toLocaleString()} DPS passive regen`;", "bpTitle = `${l.rep.activeDps.toLocaleString()} DPS active${f.npc ? '' : ' (Shield Booster)'} + ${l.rep.passiveDps.toLocaleString()} DPS passive regen`;")
sub("bpTitle = `Passive regen only (no Shield Booster fitted) — this is the curve's peak, reached only near 25% shield HP`;", "bpTitle = `Passive regen only${f.npc ? '' : ' (no Shield Booster fitted)'} — this is the curve's peak, reached only near 25% shield HP`;")
# the name and the info text
sub(' "itmap": "Map"\n};', ' "itmap": "Map",\n "npc": "NPC Details"\n};')
sub(' "whmap#sites": [', ' "npc": [\n  "One NPC as EVE’s own game data describes it: what it does to you, and what it takes to kill it.",\n  "[The numbers] Damage is raw: every gun and missile in range and landing in full. Repairs count every cycle. EWAR shows its chance a cycle where EVE’s data gives one. Weaknesses averages its resists over its HP, as for a ship.",\n  "[Not in EVE’s data] Who it shoots first, when it switches targets, and where it spawns."\n ],\n "whmap#sites": [')
seed = os.path.join(R, 'roadmap/combat-sites-d2-proto/seed.json'); A = "const MY_SHIP_KEY = 'dscanMyShip';"
sub(A, "try{ if(!localStorage.getItem('dscanMyShips')) localStorage.setItem('dscanMyShips', " + json.dumps(rd(seed)) + "); }catch(e){}   // mockup only\n" + A)
open(out, 'w', encoding='utf-8').write(h); print(out, len(h))
