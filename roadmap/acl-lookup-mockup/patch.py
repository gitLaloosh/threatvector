"""The proposed page changes for the access list's Add preview and the members' corp/alliance line, on a copy of index.html
(main c517008, v2026.12.11.3). Each replacement must match exactly once.

Usage: python3 -I patch.py <index.html> <patched.html>
"""
import sys

src, out = sys.argv[1:3]
h = open(src, encoding='utf-8').read()


def rep(old, new):
    global h
    n = h.count(old)
    assert n == 1, f'{n} matches for: {old[:90]!r}'
    h = h.replace(old, new)


def rep_between(start, end, new):   # replaces start ... end (both included)
    global h
    i = h.index(start)
    assert h.count(start) == 1, start[:60]
    j = h.index(end, i) + len(end)
    h = h[:i] + new + h[j:]


# ---- CSS: the hits reuse the member row's look (one rule for both), a one-line second line
rep('.sh-mem{display:flex; align-items:center; gap:8px; padding:5px 8px; background:var(--panel-2); border-radius:4px; cursor:pointer; font:13px var(--sans);}',
    '.sh-mem, .sh-hit{display:flex; align-items:center; gap:8px; padding:5px 8px; background:var(--panel-2); border-radius:4px; cursor:pointer; font:13px var(--sans);}'
    ' .sh-hit{width:100%; border:0; text-align:left; color:var(--text);} .sh-hits{display:flex; flex-direction:column; gap:4px;}'
    ' .sh-sub{overflow:hidden; text-overflow:ellipsis; white-space:nowrap;}')
rep('.sh-mem.on{background', '.sh-mem.on, .sh-hit.on{background')
rep('button.sh-gh{min-height:44px;} .sh-mem{min-height:44px;}', 'button.sh-gh{min-height:44px;} .sh-mem, .sh-hit{min-height:44px;}')

# ---- state
rep("addDone: null, names: new Map(), dr: null};",
    "addDone: null, names: new Map(), dr: null,\n"
    "  hits: null, hitFor: '', pick: '', look: '', lookGen: 0, lookT: 0, aff: new Map(), org: new Map(), affBusy: false};")

# ---- the list's corp/alliance lookups start with its names
rep("async function shAclNames(m){\n",
    "async function shAclNames(m){\n  shAclAff(m);   // who each member belongs to (their own requests, beside the names)\n")

# ---- new helpers, after shNm
rep("const shNm = (e) => sh.names.get(e.id) || `${{char: 'Character', corp: 'Corporation', alliance: 'Alliance'}[e.kind]} ${e.id}`;\n",
    "const SH_KIND = {char: 'Character', corp: 'Corporation', alliance: 'Alliance'};\n"
    "const shNm = (e) => sh.names.get(e.id) || `${SH_KIND[e.kind]} ${e.id}`;\n"
    r"""// who a character, corporation or alliance belongs to (backlog "Add members: ... the right player/corp/alliance"): a character's corporation and
// alliance from ESI's /characters/affiliation/ (saAffiliation, 1000 a request), a corporation's alliance from its record (paAffEsi, kept an hour,
// the Group Analyzer's key), names and tickers by getOrg (kept a week). Looked up live, kept in memory for the page's life; never sent to the server.
async function shAffFill(es){
  const ch = [...new Set(es.filter(e => e.kind === 'char' && !sh.aff.has(shAk(e))).map(e => e.id))], co = es.filter(e => e.kind === 'corp' && !sh.aff.has(shAk(e)));
  if(ch.length) for(const a of await saAffiliation(ch)) sh.aff.set('char:' + a.character_id, {corp: a.corporation_id || 0, ally: a.alliance_id || 0});
  await analyzeChunks(co, async (e) => { try{ const r = await paAffEsi(`/corporations/${e.id}/`, `corporationinfo:${e.id}`, 'orgs'); sh.aff.set(shAk(e), {corp: e.id, ally: r.alliance_id || 0}); }catch(x){ /* the kind word stays */ } }, 6);
  for(const e of es) if(e.kind === 'alliance') sh.aff.set(shAk(e), {corp: 0, ally: e.id});
  const need = new Set();
  for(const e of es){ const a = sh.aff.get(shAk(e)); if(a){ if(a.corp) need.add('corporation:' + a.corp); if(a.ally) need.add('alliance:' + a.ally); } }
  await analyzeChunks([...need].filter(k => !sh.org.has(k)), async (k) => { const [kind, id] = k.split(':'); try{ sh.org.set(k, await getOrg(kind, Number(id))); }catch(x){ /* left out */ } }, 6);
}
async function shAclAff(m){
  const want = (m.acl || []).filter(e => !sh.aff.has(shAk(e)));
  if(!want.length || sh.affBusy) return; sh.affBusy = true;
  try{ await shAffFill(want); }catch(e){ /* rows keep their kind word */ }
  finally{ sh.affBusy = false; }
  shPaintPops();
}
function shOrgTk(kind, id){ const o = id && sh.org.get(`${kind}:${id}`); return o && o.ticker ? (kind === 'alliance' ? `<${o.ticker}>` : `[${o.ticker}]`) : ''; }
function shOrgNm(kind, id){ const o = id && sh.org.get(`${kind}:${id}`); return o ? o.name || '' : ''; }
// a row's second line: character [CORP] Corp name <ALLY>; corporation [TICK] <ALLY> Alliance name; alliance: Alliance <TICK>. The kind word until known.
function shSubText(e, kind){
  const a = sh.aff.get(shAk(e)), K = SH_KIND[e.kind];
  if(!a) return K;
  const s = e.kind === 'char' ? [shOrgTk('corporation', a.corp), shOrgNm('corporation', a.corp), shOrgTk('alliance', a.ally)]
    : e.kind === 'corp' ? [shOrgTk('corporation', e.id), a.ally ? shOrgTk('alliance', a.ally) : '', a.ally ? shOrgNm('alliance', a.ally) : 'No alliance']
    : ['Alliance', shOrgTk('alliance', e.id)];
  const t = s.filter(Boolean).join(' ') || K;
  return kind && e.kind !== 'alliance' ? `${K} · ${t}` : t;
}
function shFindText(e){ const a = sh.aff.get(shAk(e)) || {}; return [shNm(e), shSubText(e), shOrgNm('corporation', a.corp), shOrgNm('alliance', a.ally)].join(' ').toLowerCase(); }
// the Add field's lookup (answers 2026-12-11: after typing stops; who it is shown before it's added; same-name matches each shown, one picked by hand)
const SH_LOOK_MS = 500, shHitMemo = new Map();
function shAddReset(){ clearTimeout(sh.lookT); sh.lookGen++; sh.hits = null; sh.hitFor = ''; sh.pick = ''; sh.look = ''; }
function shAddKey(v){ return String(v || '').replace(/\s+/g, ' ').trim().toLowerCase(); }
function shAddType(v){
  sh.addName = v; sh.addErr = ''; sh.addDone = null; const k = shAddKey(v);
  if(k !== sh.hitFor) shAddReset();
  if(k && k !== sh.hitFor) sh.lookT = setTimeout(() => shAddLook(v), SH_LOOK_MS);
  shPaintPops();
}
async function shAddLook(v){
  const key = shAddKey(v); if(!key) return null;
  if(sh.hitFor === key && sh.hits) return sh.hits;
  clearTimeout(sh.lookT); const gen = ++sh.lookGen; sh.hitFor = key; sh.look = 'busy'; shPaintPops();
  let hits;
  try{ hits = shHitMemo.get(key) || await shHitsFor(v); shHitMemo.set(key, hits); }
  catch(e){ if(gen === sh.lookGen){ sh.look = ''; sh.hitFor = ''; sh.addErr = e.message; shPaintPops(); } return null; }
  if(gen !== sh.lookGen) return null;
  sh.hits = hits; sh.look = ''; sh.pick = hits.length === 1 ? shAk(hits[0]) : '';
  shPaintPops(); return hits;
}
async function shHitsFor(v){   // every exact, case-blind match (ESI also answers near ones), a character before a corporation before an alliance
  const t = String(v).replace(/\s+/g, ' ').trim(), lo = t.toLowerCase(), ids = await resolveNamesToIds([t]), out = [];
  for(const [a, kind] of [['characters', 'char'], ['corporations', 'corp'], ['alliances', 'alliance']]) for(const x of ids[a] || []) if(String(x.name).toLowerCase() === lo) out.push({kind, id: x.id, name: x.name});
  try{ await shAffFill(out); }catch(e){ /* shown without it */ }
  for(const e of out) sh.names.set(e.id, e.name);
  return out;
}
function shHitsHtml(m){
  if(sh.look === 'busy') return `<div class="wh-note">${escapeHtml('Looking up…')}</div>`;
  if(!sh.hits) return '';
  if(!sh.hits.length) return '';
  const one = (e) => { const k = shAk(e), on = sh.pick === k, had = shAclAt(m, k);
    return `<button type="button" class="${escapeHtml('sh-hit' + (on ? ' on' : ''))}" data-sh-hit="${escapeHtml(k)}" aria-pressed="${gdTfHtml(on)}">${shAvHtml(e.kind, e.id, e.name)}`
      + `<span class="sh-mn"><span class="sh-nm">${escapeHtml(e.name)}</span><span class="wh-note sh-sub">${escapeHtml(shSubText(e, true))}</span></span>`
      + (had ? `<span class="${escapeHtml('sh-role r-' + had.role)}" role="img" aria-label="${escapeHtml('On the list as ' + SH_ROLE[had.role])}" title="${escapeHtml('On the list as ' + SH_ROLE[had.role])}">${shRIconHtml(had.role)}</span>` : '') + '</button>'; };
  return `<div class="sh-hits" role="group" aria-label="Who to add">${shJoinHtml(sh.hits, one)}</div>`;
}
function shAddNoteHtml(m, ad){   // the line under the field: what to do next
  const hit = sh.hits && sh.hits.find(e => shAk(e) === sh.pick), had = hit && shAclAt(m, shAk(hit));
  const t = sh.look === 'busy' ? '' : sh.hits && !sh.hits.length ? `No character, corporation or alliance is named “${sh.addName.trim()}”. Names must match exactly; a ticker isn’t a name.`
    : sh.hits && sh.hits.length > 1 && !hit ? `${sh.hits.length} share this name: pick the one to add.`
    : had ? `Already on the list as ${SH_ROLE[had.role]}: Add gives the role picked.`
    : hit ? '' : 'Type the exact name: who it is shows here before it’s added.' + (ad ? ' Admin and Manager are for characters only.' : '');
  return t ? `<div class="${escapeHtml(sh.hits && !sh.hits.length ? 'wh-note sh-err' : 'wh-note')}"${sh.hits && !sh.hits.length ? ' role="alert"' : ''}>${escapeHtml(t)}</div>` : '';
}
""")

# ---- rows: the second line
rep("<span class=\"wh-note\">${escapeHtml({char: 'Character', corp: 'Corporation', alliance: 'Alliance'}[e.kind])}</span></span>`",
    "<span class=\"wh-note sh-sub\" title=\"${escapeHtml(SH_KIND[e.kind])}\">${escapeHtml(shSubText(e))}</span></span>`")
# ---- the search: names, corps and alliances
rep("hit: q ? all.filter(e => shNm(e).toLowerCase().includes(q)) : all", "hit: q ? all.filter(e => shFindText(e).includes(q)) : all")
rep("'No name on the list has “' + sh.q.trim() + '”.'", "'No member’s name, corporation or alliance has “' + sh.q.trim() + '”.'")
rep('placeholder="Find a member by name" aria-label="Find a member by name"', 'placeholder="Find by name, corp or alliance" aria-label="Find a member by name, corporation or alliance"')

# ---- the Add field: Add on only with someone picked; the preview and the line under it
rep_between('<button type="button" class="mys-primary" data-sh="add">Add</button></div>`',
            "characters only.' : ''))}</div>`) + '</div>';",
            '<button type="button" class="mys-primary" data-sh="add"${shDisHtml(!sh.pick)} title="${escapeHtml(sh.pick ? \'Add them with the role picked\' : \'Shows who it is first\')}">Add</button></div>`\n'
            "    + shHitsHtml(m) + (sh.addErr ? `<div class=\"wh-note sh-err\" role=\"alert\">${escapeHtml(sh.addErr)}</div>` : done ? `<div class=\"wh-note sh-done\" role=\"status\">${shRIconHtml(done.role)}${escapeHtml(sh.addDone.text + (sh.sel.has(sh.addDone.k) ? ' It’s picked: press a role to change it.' : ''))}</div>`\n"
            "      : shAddNoteHtml(m, ad)) + '</div>';")
rep('placeholder="Exact name of a character, corporation or alliance"', 'placeholder="Exact name: character, corporation or alliance"')

# ---- adding: the picked match only; Enter before the lookup shows who it is first
rep_between('async function shAclAdd(m){', "if(n) n.focus();   // the field stays, for the next name\n}",
            r"""async function shAclAdd(m){
  const inp = whS.el.querySelector('[data-sh-add]'), rs = whS.el.querySelector('[data-sh-addrole]'), v = (inp && inp.value || '').replace(/\s+/g, ' ').trim(), r = rs ? rs.value : 'member';
  if(!v){ if(inp) inp.focus(); return; }
  sh.addRole = r; sh.addName = v; sh.addErr = ''; sh.addDone = null;
  if(sh.hitFor !== shAddKey(v) || !sh.hits){ await shAddLook(v); return; }   // pressed before the lookup: who it is shows first, a second press adds
  const hit = sh.hits.find(e => shAk(e) === sh.pick);
  if(!hit){ shPaintPops(); return; }
  if(hit.kind !== 'char' && (r === 'admin' || r === 'manager')){ sh.addErr = `${hit.name} is ${hit.kind === 'corp' ? 'a corporation' : 'an alliance'}: only characters can be ${SH_ROLES_PL[r]}. Pick another role.`; shPaintPops(); return; }
  sh.names.set(hit.id, hit.name);
  const k = `${hit.kind}:${hit.id}`, had = shAclAt(m, k); shAclSend(m, {kind: hit.kind, id: hit.id}, r);
  sh.addName = ''; shAddReset(); sh.q = ''; sh.col.delete(r); sh.sel = new Set([k]); sh.anc = k;
  sh.addDone = {k, text: had ? `${hit.name} was on the list already: now ${SH_ROLE[r]}.` : `Added ${hit.name} as ${SH_ROLE[r]}.`};
  shPaintPops(); const n = whS.el.querySelector('[data-sh-add]'); if(n) n.focus();   // the field stays, for the next name
}""")

# ---- the field's typing, a hit's press, the + icon resets
rep("el.addEventListener('input', (e) => { if(e.target.matches && e.target.matches('[data-sh-q]')){ sh.q = e.target.value; shPaintPops(); } });",
    "el.addEventListener('input', (e) => { if(e.target.matches && e.target.matches('[data-sh-q]')){ sh.q = e.target.value; shPaintPops(); } else if(e.target.matches && e.target.matches('[data-sh-add]')) shAddType(e.target.value); });\n"
    "  el.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('[data-sh-hit]'); if(!b) return; sh.pick = b.dataset.shHit; sh.addErr = ''; shPaintPops(); const a = whS.el.querySelector('[data-sh=\"add\"]'); if(a) a.focus(); });")
rep("if(a === 'addm'){ sh.addOpen = !sh.addOpen; sh.addErr = ''; sh.addDone = null;", "if(a === 'addm'){ sh.addOpen = !sh.addOpen; sh.addErr = ''; sh.addDone = null; sh.addName = ''; shAddReset();")

open(out, 'w', encoding='utf-8').write(h)
print('patched', out)
