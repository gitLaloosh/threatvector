// The reading half of tools/check_unused.py (build queue 114): what index.html declares at the top level and never reaches, and the
// CSS classes it never names. Beside short_names.js, whose `resolve` says which variable each name reads.
//
//     node tools/publish/unused.js < index.html   -> {"names": [[name, line]], "classes": [[class, line]], "total": [names, classes], "script": "..."}
//
// A name is reached when code that runs as the page loads reads it, or a reached name's own code does: two functions that only call
// each other aren't. A statement that only writes a variable (x = ...;) isn't a read. A class is named when its word stands anywhere in
// the script (comments aside: strip_js.js) or the page's HTML; one named only inside :not(...) in the CSS isn't asked about.
'use strict';
const {resolve} = require('./short_names.js'), {strip} = require('./strip_js.js');

function unused(src){
  const at = src.indexOf('<script>'), js = /<script>([\s\S]*?)<\/script>/.exec(src)[1];
  const cssAt = src.indexOf('<style>') + 7, blank = t => t.replace(/[^\n]/g, ' ');
  const css = /<style>([\s\S]*?)<\/style>/.exec(src)[1].replace(/\/\*[\s\S]*?\*\//g, blank).replace(/:not\([^)]*\)/g, blank).replace(/"[^"\n]*"|'[^'\n]*'/g, blank);
  const html = src.replace(/<script>[\s\S]*?<\/script>|<style>[\s\S]*?<\/style>|<!--[\s\S]*?-->/g, '');
  const line = p => src.slice(0, p).split('\n').length, R = resolve(js), own = [];   // own: each top-level declaration, in order
  for(const n of R.ast.body){
    if(n.type === 'FunctionDeclaration' || n.type === 'ClassDeclaration') own.push({a: n.start, z: n.end, name: n.id.name, id: n.id.start});
    if(n.type === 'VariableDeclaration') for(const d of n.declarations) if(d.id.type === 'Identifier') own.push({a: d.start, z: d.end, name: d.id.name, id: d.id.start});
  }
  const writes = new Set(); (function w(n){
    if(!n || typeof n !== 'object') return; if(Array.isArray(n)) return n.forEach(w);
    if(n.type === 'ExpressionStatement' && n.expression.type === 'AssignmentExpression' && n.expression.operator === '=' && n.expression.left.type === 'Identifier') writes.add(n.expression.left.start);
    for(const k in n) if(k !== 'type') w(n[k]);
  })(R.ast.body);
  const inside = p => { let lo = 0, hi = own.length - 1, b = -1; while(lo <= hi){ const m = (lo + hi) >> 1; if(own[m].a <= p){ b = m; lo = m + 1; } else hi = m - 1; } return b >= 0 && own[b].z > p ? b : -1; };
  const idx = new Map(own.map((o, i) => [o.name, i])), reads = own.map(() => new Set()), live = new Set(), todo = [];
  for(const r of R.ids){
    if(!r.b || r.b.s !== R.top || writes.has(r.node.start)) continue;
    const t = idx.get(r.name); if(t === undefined || r.node.start === own[t].id) continue;
    const o = inside(r.node.start); if(o < 0) todo.push(t); else if(o !== t) reads[o].add(t);
  }
  while(todo.length){ const i = todo.pop(); if(live.has(i)) continue; live.add(i); todo.push(...reads[i]); }
  const script = strip(js), words = new Set((script + html).match(/[A-Za-z_][\w-]*/g)), cls = new Map();
  for(const m of css.matchAll(/([^{};]+)\{/g)) if(!m[1].trim().startsWith('@')) for(const c of m[1].matchAll(/\.(-?[A-Za-z_][\w-]*)/g)) if(!cls.has(c[1])) cls.set(c[1], cssAt + m.index + c.index);
  return {names: own.filter((o, i) => !live.has(i)).map(o => [o.name, line(at + 8 + o.a)]),
          classes: [...cls].filter(([c]) => !words.has(c)).map(([c, p]) => [c, line(p)]), total: [own.length, cls.size], script};
}
module.exports = {unused};
if(require.main === module) process.stdout.write(JSON.stringify(unused(require('fs').readFileSync(0, 'utf8'))));
