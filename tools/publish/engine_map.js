// The reading half of tools/engine_map.py (build queue 127): where one top-level function's own names are declared, given a new value,
// changed inside and read. Beside short_names.js, whose `resolve` says which declaration each name reads, shadowed names included.
//
//     node tools/publish/engine_map.js <function> < index.html
//       -> {"l0", "l1", "stmts": [{"l0", "l1", "type"}], "own": [{"name", "kind", "decl", "line", "reads", "writes", "inner"}]}
//
// stmts: the function's top-level statements. own: its parameters (decl -1) and what those statements declare (decl: which one); reads,
// writes and inner are [statement, line] pairs. A name declared inside a loop or a nested function is theirs, not the function's.
'use strict';
const {resolve} = require('./short_names.js');
// calls that change what they are called on
const CHANGES = new Set(['push', 'pop', 'shift', 'unshift', 'splice', 'sort', 'reverse', 'fill', 'set', 'add', 'delete', 'clear']);

function map(src, fnName){
  const m = /<script>([\s\S]*?)<\/script>/.exec(src); if(!m) throw new Error('no <script> in the page');
  const R = resolve(m[1]), at = m.index + 8;
  const fn = R.ast.body.find(n => n.type === 'FunctionDeclaration' && n.id.name === fnName);
  if(!fn) throw new Error(`no top-level function ${fnName}`);
  const starts = [0]; for(let i = src.indexOf('\n'); i >= 0; i = src.indexOf('\n', i + 1)) starts.push(i + 1);
  const line = p => { let lo = 0, hi = starts.length - 1; p += at; while(lo < hi){ const k = (lo + hi + 1) >> 1; if(starts[k] <= p) lo = k; else hi = k - 1; } return lo + 1; };
  const up = new Map(); (function w(n, p){
    if(!n || typeof n !== 'object') return; if(Array.isArray(n)) return n.forEach(x => w(x, p));
    if(n.type){ up.set(n, p); p = n; } for(const k in n) if(k !== 'type') w(n[k], p);
  })(fn, null);
  const S = fn.body.body, stmt = p => S.findIndex(s => s.start <= p && p < s.end);
  // out through a pattern ({a: x, ...y}, [x], x = default) to the node it stands for
  const pattern = c => { for(let p = up.get(c); p; p = up.get(c)){
    if((p.type === 'Property' && p.value === c && up.get(p).type === 'ObjectPattern') || p.type === 'ObjectPattern' || p.type === 'ArrayPattern' || p.type === 'RestElement' || (p.type === 'AssignmentPattern' && p.left === c)) c = p;
    else break; } return c; };
  const target = c => { c = pattern(c); const p = up.get(c); return (p.type === 'AssignmentExpression' && p.left === c) || p.type === 'UpdateExpression' || ((p.type === 'ForOfStatement' || p.type === 'ForInStatement') && p.left === c); };
  const declares = c => { c = pattern(c); const p = up.get(c); return p.type === 'VariableDeclarator' && p.id === c ? up.get(p).kind : p === fn && fn.params.includes(c) ? 'parameter' : /^(Function|Class)Declaration$/.test(p.type) && p.id === c ? 'function' : ''; };
  const changedInside = c => {
    const id = c; for(let p = up.get(c); p.type === 'MemberExpression' && p.object === c; p = up.get(c)) c = p;
    const p = up.get(c);
    if(p.type === 'CallExpression' && p.arguments[0] === c && p.callee.type === 'MemberExpression' && p.callee.object.name === 'Object' && p.callee.property.name === 'assign') return true;
    if(c === id) return false;
    return target(c) || (p.type === 'UnaryExpression' && p.operator === 'delete') || (p.type === 'CallExpression' && p.callee === c && !c.computed && CHANGES.has(c.property.name));
  };
  const scope = R.scopes.find(s => s.node === fn), own = new Map();
  for(const r of R.ids){
    if(!r.b || r.b.s !== scope) continue;
    const i = stmt(r.node.start), l = line(r.node.start), kind = declares(r.node);
    if(!own.has(r.b)) own.set(r.b, {name: r.name, kind: '', decl: -1, line: 0, reads: [], writes: [], inner: []});
    const o = own.get(r.b);
    if(kind && !o.kind){ o.kind = kind; o.decl = i; o.line = l; continue; }
    if(kind || target(r.node)){ o.writes.push([i, l]); continue; }
    o.reads.push([i, l]); if(changedInside(r.node)) o.inner.push([i, l]);
  }
  return {l0: line(fn.start), l1: line(fn.end - 1), stmts: S.map(s => ({l0: line(s.start), l1: line(s.end - 1), type: s.type})), own: [...own.values()]};
}
module.exports = {map};
if(require.main === module) process.stdout.write(JSON.stringify(map(require('fs').readFileSync(0, 'utf8'), process.argv[2])));
