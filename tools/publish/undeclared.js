// The reading half of tools/check_undeclared.py (build queue 128): the names a script uses that nothing in it declares, with their lines.
// Beside short_names.js, whose `resolve` says which declaration each name reads (it refuses `eval` and `with`).
//
//     node tools/publish/undeclared.js < index.html     -> [[name, [line, ...]], ...]
//     node tools/publish/undeclared.js --js < file.js   -> the same for a file that is all script
//
// `typeof x` gives no name a pass: a misspelt one there never throws, the question is just always answered "undefined".
'use strict';
const {resolve} = require('./short_names.js');

function outside(src, js){
  let code = src, at = 0;
  if(!js){
    const tags = src.match(/<script\b/g) || [], m = /<script>([\s\S]*?)<\/script>/.exec(src);
    if(tags.length !== 1 || !m) throw new Error(`one inline <script> expected, ${tags.length} script tags found`);
    code = m[1]; at = m.index + 8;
  }
  const R = resolve(code), out = new Map(), starts = [0];
  for(let i = src.indexOf('\n'); i >= 0; i = src.indexOf('\n', i + 1)) starts.push(i + 1);
  const line = p => { let lo = 0, hi = starts.length - 1; while(lo < hi){ const m = (lo + hi + 1) >> 1; if(starts[m] <= p) lo = m; else hi = m - 1; } return lo + 1; };
  const fns = R.scopes.filter(s => /^Function/.test(s.node.type) && s.fn).map(s => s.node);   // `arguments` is every such function's own
  for(const r of R.ids){
    if(r.b || (r.name === 'arguments' && fns.some(f => f.start < r.node.start && r.node.end <= f.end))) continue;
    if(!out.has(r.name)) out.set(r.name, new Set());
    out.get(r.name).add(line(at + r.node.start));
  }
  return [...out].map(([n, l]) => [n, [...l]]);
}
module.exports = {outside};
if(require.main === module) process.stdout.write(JSON.stringify(outside(require('fs').readFileSync(0, 'utf8'), process.argv.includes('--js'))));
