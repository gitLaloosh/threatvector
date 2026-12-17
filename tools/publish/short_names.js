// The served copy's script with its local names shortened (build queue 114; roadmap/page-shrink-plan.md).
//
//     node tools/publish/short_names.js [CONSTANT ...] < stripped.js > served.js
//     node tools/publish/short_names.js --self-test
//
// Runs after strip_js.js, on the same acorn. Three steps:
// - `without`: the constants named (only our tools read them, from the source) are left out; one that is missing, declared twice
//   or read anywhere in the page is refused;
// - `shorten`: names local to a function or a block become one or two letters. Top-level names stay, so page checks, console lines
//   and error traces still name the right function;
// - `squeeze`: inside functions, the spaces and line breaks nobody needs go. Top-level code keeps its spacing.
// Then `same` proves that nothing else changed, on every publish: both scripts have the same syntax tree, and each name reads the
// same variable, one to one, with outside names unchanged. Any difference: exit 1, nothing is published.
// What the proof can't see is code that reads its own text, so `resolve` and `selfReading` refuse it: `with`, `eval`, a parameter's
// default that reads a name its own body declares, a local function's `.name`, a function turned into text. (A function handed on
// under another name first isn't followed: don't write code that reads a function's name or text.)
// A name a tool or a check needs must be top-level. SHORTEN in tools/publish.py switches all of this off.
'use strict';
const acorn = require('./acorn.js');
const OPT = {ecmaVersion: 'latest', sourceType: 'script', allowHashBang: false};
const isFn = n => n.type === 'FunctionDeclaration' || n.type === 'FunctionExpression' || n.type === 'ArrowFunctionExpression';

// Every identifier that names a variable, with the binding it reads: {top, all: [binding], ids: [{node, b|null, name, short}]}
function resolve(src){
  const ast = acorn.parse(src, OPT);
  let seq = 0; const all = [], ids = [], scopes = [];
  const S = (up, fn, node) => { const s = {up, fn, node, names: new Map(), kids: [], refs: []}; if(up) up.kids.push(s); scopes.push(s); return s; };
  const top = S(null, true, ast);
  const decl = (s, name, param) => { if(!s.names.has(name)){ const b = {name, s, n: 0, i: seq++, param: !!param}; s.names.set(name, b); all.push(b); } return s.names.get(name); };
  const fnOf = s => { while(!s.fn) s = s.up; return s; };
  const pats = (p, f) => { if(!p) return; switch(p.type){ case 'Identifier': f(p); break; case 'ObjectPattern': p.properties.forEach(q => pats(q.type === 'RestElement' ? q.argument : q.value, f)); break;
    case 'ArrayPattern': p.elements.forEach(q => pats(q, f)); break; case 'AssignmentPattern': pats(p.left, f); break; case 'RestElement': pats(p.argument, f); break; } };
  const todo = [];
  const kids = (n, f) => { for(const k in n){ if(k === 'type' || k === 'start' || k === 'end') continue; const v = n[k];
    if(Array.isArray(v)) v.forEach(x => x && typeof x.type === 'string' && f(x, k)); else if(v && typeof v.type === 'string') f(v, k); } };
  const ref = (s, node, short) => todo.push({s, node, short});
  function walk(n, s, inBodyOf){
    switch(n.type){
      case 'WithStatement': throw new Error('with');
      case 'Identifier': ref(s, n, false); return;
      case 'MemberExpression': walk(n.object, s); if(n.computed) walk(n.property, s); return;
      case 'Property':
        if(n.computed) walk(n.key, s);
        if(n.shorthand){ const v = n.value; if(v.type === 'AssignmentPattern'){ ref(s, v.left, true); walk(v.right, s); } else ref(s, v, true); return; }
        walk(n.value, s); return;
      case 'MethodDefinition': case 'PropertyDefinition': if(n.computed) walk(n.key, s); if(n.value) walk(n.value, s); return;
      case 'LabeledStatement': walk(n.body, s); return;
      case 'BreakStatement': case 'ContinueStatement': return;
      case 'MetaProperty': return;
      case 'VariableDeclaration': { const t = n.kind === 'var' ? fnOf(s) : s; n.declarations.forEach(d => pats(d.id, i => decl(t, i.name))); kids(n, x => walk(x, s)); return; }
      case 'ClassDeclaration': decl(s, n.id.name); ref(s, n.id, false); if(n.superClass) walk(n.superClass, s); walk(n.body, s); return;
      case 'ClassExpression': { const c = S(s, false, n); if(n.id){ decl(c, n.id.name); ref(c, n.id, false); } if(n.superClass) walk(n.superClass, c); walk(n.body, c); return; }
      case 'FunctionDeclaration': decl(fnOf(s), n.id.name); ref(s, n.id, false); fn(n, s); return;
      case 'FunctionExpression': if(n.id){ const c = S(s, false, n); decl(c, n.id.name); ref(c, n.id, false); fn(n, c); } else fn(n, s); return;
      case 'ArrowFunctionExpression': fn(n, s); return;
      case 'CatchClause': { const c = S(s, false, n); if(n.param){ pats(n.param, i => decl(c, i.name)); walk(n.param, c); } walk(n.body, c, true); return; }
      case 'BlockStatement': case 'ForStatement': case 'ForInStatement': case 'ForOfStatement': case 'SwitchStatement': case 'StaticBlock': { const c = inBodyOf ? s : S(s, n.type === 'StaticBlock', n); kids(n, x => walk(x, c)); return; }
      default: kids(n, x => walk(x, s));
    }
  }
  function fn(n, s){
    const c = S(s, true, n); c.arrow = n.type === 'ArrowFunctionExpression';
    n.params.forEach(p => pats(p, i => decl(c, i.name, true)));
    const mark = todo.length; n.params.forEach(p => walk(p, c)); c.prm = todo.slice(mark);
    walk(n.body, c, n.body.type === 'BlockStatement');
    // a default value that reads a name the body declares would mean two things: refuse rather than guess
    for(const r of c.prm){ const b = c.names.get(r.node.name); if(b && !b.param) throw new Error(`a parameter's default reads a name the function body declares: ${r.node.name}`); }
  }
  ast.body.forEach(n => walk(n, top));
  for(const r of todo){
    let s = r.s, b = null; const path = [];
    while(s){ if(s.names.has(r.node.name)){ b = s.names.get(r.node.name); break; } path.push(s); s = s.up; }
    if(r.node.name === 'eval') throw new Error('eval');
    if(r.node.name === 'arguments') b = null;
    if(b) b.n++;
    ids.push({node: r.node, b, name: r.node.name, short: r.short});
    r.b = b; path.forEach(p => p.refs.push(b || r.node.name)); if(b) b.s.refs.push(b);
  }
  ids.sort((a, b) => a.node.start - b.node.start);
  return {ast, top, all, ids, scopes};
}

const A = 'etnrisouaflchpdvmgybwESxTNCkLAOM_DPHBjFIqRUzWXV$JKQGYZ', D = A + '0123456789';
const nameAt = i => { let s = A[i % 54]; i = Math.floor(i / 54); while(i > 0){ i--; s += D[i % 64]; i = Math.floor(i / 64); } return s; };
const KW = new Set('do if in as is of for let new try var case else enum eval null this true void with await break catch class const false super throw while yield async static get set'.split(' '));

function shorten(src){
  const R = resolve(src);
  for(const s of R.scopes){                                 // outer scopes first (made in that order)
    if(s === R.top) continue;
    const taken = new Set();                                 // names this scope or anything in it still reads from outside
    for(const r of new Set(s.refs)) if(typeof r === 'string') taken.add(r); else if(r.s !== s && !inside(r.s, s)) taken.add(r.to || r.name);
    let i = 0;
    for(const b of [...s.names.values()].sort((x, y) => x.i - y.i)){
      if(b.name === 'arguments') continue;
      let t; do t = nameAt(i++); while(taken.has(t) || KW.has(t));
      b.to = t;
    }
  }
  let out = '', prev = 0;
  for(const r of R.ids){
    const to = r.b && r.b.to; if(!to || (to === r.name)) continue;
    out += src.slice(prev, r.node.start) + (r.short ? `${r.name}:${to}` : to); prev = r.node.end;
  }
  return out + src.slice(prev);
}
function inside(s, a){ while(s){ if(s === a) return true; s = s.up; } return false; }

// The proof: the two scripts have the same tree, and every name reads the same variable.
function same(a, b){
  const x = resolve(a), y = resolve(b);
  if(x.ids.length !== y.ids.length) return `names: ${x.ids.length} before, ${y.ids.length} after`;
  const fwd = new Map(), back = new Map(), idn = new Map();
  for(let i = 0; i < x.ids.length; i++){
    const p = x.ids[i], q = y.ids[i]; idn.set(p.node, q.node);
    const local = p.b && p.b.s !== x.top;
    if(!local){ if(p.name !== q.name || (q.b && q.b.s !== y.top) || !!p.b !== !!q.b) return `name ${i}: ${p.name} -> ${q.name}`; continue; }
    if(!q.b || q.b.s === y.top) return `name ${i}: local ${p.name} now reads ${q.name} from outside`;
    if(!fwd.has(p.b)){ if(back.has(q.b)) return `name ${i}: two variables became one (${q.name})`; fwd.set(p.b, q.b); back.set(q.b, p.b); }
    else if(fwd.get(p.b) !== q.b) return `name ${i}: ${p.name} reads another variable (${q.name})`;
  }
  const eq = (m, n) => {
    if(m === n) return true;
    if(m === null || n === null || typeof m !== typeof n) return false;
    if(typeof m === 'bigint') return m === n;
    if(m instanceof RegExp) return String(m) === String(n);
    if(typeof m !== 'object') return Object.is(m, n);
    if(Array.isArray(m)) return m.length === n.length && m.every((v, i) => eq(v, n[i]));
    if(m.type === 'Identifier' && idn.has(m)) return idn.get(m) === n;
    for(const k of new Set([...Object.keys(m), ...Object.keys(n)])){ if(k === 'start' || k === 'end') continue; if(k === 'shorthand') continue; if(!eq(m[k], n[k])) return false; }
    return true;
  };
  for(let i = 0; i < Math.max(x.ast.body.length, y.ast.body.length); i++) if(!eq(x.ast.body[i], y.ast.body[i])) return `statement ${i} differs`;
  return '';
}

// Spaces and line breaks nobody needs. A line break stays where dropping it could change an automatic semicolon.
function squeeze(src){
  const T = [...acorn.tokenizer(src, OPT)], out = []; let prev = 0, pt = null, k = 0, end = 0;
  const fns = []; const find = n => { for(const x in n){ const v = n[x]; for(const c of Array.isArray(v) ? v : [v]) if(c && typeof c.type === 'string'){ if(isFn(c)) fns.push([c.start, c.end]); else find(c); } } };
  find(acorn.parse(src, OPT));   // the outermost functions, in order
  const w = /[\w$]|[^\x00-\x7f]/, ends = new Set(';,{([:?=&|<>*%^~!.'), nlr = /[\n\r\u{2028}\u{2029}]/u;
  for(const t of T){
    const txt = src.slice(t.start, t.end);
    while(k < fns.length && fns[k][0] < t.start) end = Math.max(end, fns[k++][1]);
    if(pt !== null && t.start > prev && t.start >= end) out.push(src.slice(prev, t.start));
    else if(pt !== null && t.start > prev){
      const a = pt[pt.length - 1], c = txt[0];
      if(nlr.test(src.slice(prev, t.start)) && !ends.has(a)) out.push('\n');
      else if((w.test(a) && w.test(c)) || (a === '+' && c === '+') || (a === '-' && c === '-') || (a === '<' && c === '!') /* never <!-- */ || a === '/' || c === '/' || (/\d/.test(a) && c === '.')) out.push(' ');
    }
    out.push(txt); prev = t.end; if(txt) pt = txt;
  }
  return out.join('') + '\n';
}
// Constants only our tools read (from the source): left out of the served copy, refused if one isn't there or the page reads it.
function without(src, names){
  const R = resolve(src), gone = [];
  for(const n of names){
    const at = R.ast.body.filter(x => x.type === 'VariableDeclaration' && x.declarations.some(d => d.id.name === n));
    const uses = R.ids.filter(i => i.name === n).length - 1;
    if(at.length !== 1 || at[0].declarations.length !== 1) throw new Error(`${n}: to leave it out it must be declared once, on its own (found ${at.length})`);
    if(uses) throw new Error(`${n}: the page reads it (${uses} times), so it can't be left out`);
    gone.push(at[0]);
  }
  return gone.sort((a, b) => b.start - a.start).reduce((t, n) => t.slice(0, n.start) + t.slice(n.end), src);
}

// Code whose result would change with the names or the spacing: a local function's .name, a function read as text.
function selfReading(src){
  const R = resolve(src), of = new Map(R.ids.map(i => [i.node, i.b])), fns = new Set(), found = [];
  const each = (n, f) => { if(!n || typeof n !== 'object') return; if(Array.isArray(n)) return n.forEach(x => each(x, f)); if(typeof n.type === 'string') f(n); for(const k in n) if(k !== 'type') each(n[k], f); };
  const code = n => n && (isFn(n) || n.type === 'ClassExpression');
  each(R.ast.body, n => {
    if(n.type === 'VariableDeclarator' && code(n.init) && n.id.type === 'Identifier') fns.add(of.get(n.id));
    if(n.type === 'FunctionDeclaration' || n.type === 'ClassDeclaration' || ((n.type === 'FunctionExpression' || n.type === 'ClassExpression') && n.id)) fns.add(of.get(n.id));
  });
  const isF = n => n && n.type === 'Identifier' && of.get(n) && fns.has(of.get(n)), say = n => found.push(src.slice(n.start, n.end).slice(0, 80));
  each(R.ast.body, n => {
    if(n.type === 'MemberExpression' && isF(n.object)){
      const k = n.computed ? n.property.value : n.property.name;
      if(k === 'toString' || (k === 'name' && of.get(n.object).s !== R.top)) say(n);
    }
    if(n.type === 'TemplateLiteral') n.expressions.filter(isF).forEach(say);
    if(n.type === 'BinaryExpression' && n.operator === '+' && (isF(n.left) || isF(n.right))) say(n);
    if(n.type === 'CallExpression' && n.callee.type === 'Identifier' && n.callee.name === 'String' && isF(n.arguments[0])) say(n);
  });
  return found;
}

// The whole step: the served script, or an Error saying why not.
function serve(src, names){
  const a = without(src, names), self = selfReading(a);
  if(self.length) throw new Error(`code that reads a function's own name or text: ${self[0]}`);
  const b = squeeze(shorten(a)), why = same(a, b);
  if(why) throw new Error(`not the same program: ${why}`);
  return b;
}
module.exports = {without, resolve, shorten, same, squeeze, selfReading, serve};

// Awkward programs: each must come out the same program, and give the same answer when run. R is what it gives.
const CASES = {
  destructuring: `function f({a, b: {c = 1, ...rest}, d = a}, [x, , y = x] = [1, 2], ...z){ for(const a of [1]){ R.push(a) } return [a, c, rest, d, x, y, z] } R.push(f({a: 5, b: {q: 2}}))`,
  shorthand: `function f(alpha){ let beta; ({alpha, beta = 3} = {alpha: alpha + 1}); return {alpha, beta} } R.push(f(1))`,
  'a default reading an earlier parameter': `function f(a, b = () => a){ a = 3; return b() } R.push(f(1))`,
  catch: `function f(){ try{ throw {m: 1} }catch({m}){ R.push(m) } try{ null.x }catch{ R.push(2) } } f()`,
  labels: `function f(n){ n: for(let i = 0; i < 3; i++){ for(;;){ if(i === 1) break n; continue n } } return n } R.push(f(4))`,
  'a named function expression': `const g = function fact(n){ return n < 2 ? 1 : n * fact(n - 1) }, h = function q(q){ return q }; R.push(g(5), h(5))`,
  'a class': `function f(p){ class A{ #x = p; static s; static { const t = 2; this.s = t + p } get v(){ return this.#x } [p + 'k'](){ return p } } return [new A().v, A.s, new A()[p + 'k']()] } R.push(f(3))`,
  arguments: `function f(a){ arguments[0] = 7; return [a, arguments.length] } R.push(f(1, 2))`,
  'a template literal': 'function f(abc){ return `a ${ abc } b ${ `${ abc } c` }  d` } R.push(f(1))',
  'a loop variable that hides another': `function f(a){ const o = []; for(const a of [1, 2]) R.push(a); for(let i = 0; i < 3; i++) o.push(() => i); return [a, o.map(g => g())] } R.push(f(9))`,
  'automatic semicolons': `function f(a){ let b = a\n++b\nconst c = b\n;[1].forEach(x => R.push(x + c))\nreturn\n1 } R.push(f(1) === undefined)`,
  operators: `function f(a, b){ return [a + +b, a - -b, a + ++b, a / b, /x y/.test('x y'), a < !--b, 1 .toFixed(1), typeof a, 'z' in {}, void 0] } R.push(f(1, 2))`,
  'a regular expression after a bracket': `function f(a){ if(a) /re g/.test('re g') && R.push(1)\nreturn a++ / 2 } R.push(f(4))`,
  'a function in a block': `function f(g){ { function g(){ return 2 } } let h = () => 1; { function k(){ return h() } R.push(k()) } return [g(), typeof k] } R.push(f(() => 1))`,
  'a var declared again in catch': `function f(){ try{ throw 1 }catch(e){ var e = 2; R.push(e) } return e } R.push(f())`,
  'short names outside': `var e = 5, t = 6; function f(aaa, bbb){ return [e, t, aaa, bbb, typeof n, typeof r] } R.push(f(1, 2))`,
  'getters and setters': `function f(v){ return {get v(){ return v }, set v(x){ v = x }, *g(){ yield v }} } const o = f(1); o.v = 4; R.push([o.v, [...o.g()]])`,
  'a top-level name kept': `function keepMe(){ const helper = () => 1; return helper() } R.push(keepMe.name, keepMe())`,
};
// Programs refused: the change can't be proved safe.
const REFUSED = {
  eval: `function f(a){ return eval('a') } f(1)`,
  with: `function f(a){ with(a){ return b } }`,
  "a default reading the body's name": `var q = 1; function f(b = () => q){ var q = 3; return b() }`,
  "a local function's name": `function f(){ const helper = () => 1; return helper.name }`,
  'a function as text': `function f(){ function g(){ return 1 } return \`(\${g})()\` }`,
  "a top-level function's text": `function g(){ return 1 } const s = g.toString();`,
};
// Harmed copies `same` must refuse: [before, after].
const HARMS = {
  'two locals swapped': ['function f(a, b){ return a - b }', 'function f(a, b){ return b - a }'],
  'an inner name capturing an outer one': ['function f(a){ return b => a + b }', 'function f(a){ return a => a + a }'],
  'a local hiding a top-level name': ['const x = 1; function f(a){ return a + x }', 'const x = 1; function f(x){ return x + x }'],
  'a local hiding an outside name': ['function f(a){ return [a, window] }', 'function f(window){ return [window, window] }'],
  'two variables made one': ['function f(a){ { let b = 2; a(b) } let c = 3; return c }', 'function f(a){ { c = 2; a(c) } let c = 3; return c }'],
  'a top-level name changed': ['const long = 1; function f(){ return long }', 'const l = 1; function f(){ return l }'],
  'a string changed': ["function f(){ return 'a  b' }", "function f(){ return 'a b' }"],
  'a number changed': ['function f(){ return 10 }', 'function f(){ return 1 }'],
  'a property changed': ['function f(a){ return a.b }', 'function f(a){ return a.c }'],
  'a regular expression changed': ['function f(a){ return /a/g.test(a) }', 'function f(a){ return /a/.test(a) }'],
  'a statement lost': ['function f(a){ a(); a() }', 'function f(a){ a() }'],
  'a top-level statement lost': ['f(); f()', 'f()'],
  'a line break after return': ['function f(a){ return a }', 'function f(a){ return\na }'],
};

function selfTest(){
  const bad = [], vm = require('vm'), run = s => JSON.stringify(vm.runInNewContext(`const R = [];${s};\nR`));
  for(const [k, s] of Object.entries(CASES)){
    try{ const src = `const R = [];${s}`, b = serve(src, []); const x = run(s), y = JSON.stringify(vm.runInNewContext(`${b};\nR`)); if(x !== y) bad.push(`${k}: gives ${y}, was ${x}`); if(b.length >= src.length && k !== 'short names outside') bad.push(`${k}: nothing got shorter`); }
    catch(e){ bad.push(`${k}: ${e.message}`); }
  }
  for(const [k, s] of Object.entries(REFUSED)){ let ok = false; try{ serve(s, []); }catch{ ok = true; } if(!ok) bad.push(`accepted: ${k}`); }
  for(const [k, [a, b]] of Object.entries(HARMS)) if(!same(a, b)) bad.push(`the proof passed: ${k}`);
  const T = 'const TOOL = {a: 1};\nconst x = 2;\nf(x);';
  if(without(T, ['TOOL']) !== '\nconst x = 2;\nf(x);') bad.push('a constant to leave out stayed');
  for(const [k, s, n] of [['the page reads it', T, 'x'], ["it isn't there", T, 'NOPE'], ['declared beside another', 'const TOOL = 1, y = 2;', 'TOOL'], ['read inside a function', 'const TOOL = 1; function f(){ return TOOL }', 'TOOL']])
    { let ok = false; try{ without(s, [n]); }catch{ ok = true; } if(!ok) bad.push(`left out although ${k}`); }
  for(const b of bad) console.log('SHORT NAMES SELF-TEST', b);
  console.log(`SHORT NAMES SELF-TEST: ${Object.keys(CASES).length} programs, ${Object.keys(REFUSED).length} refusals, ${Object.keys(HARMS).length} harms; ${bad.length} problems`);
  return bad.length ? 1 : 0;
}

if(require.main === module){
  if(process.argv.includes('--self-test')) process.exit(selfTest());
  try{ process.stdout.write(serve(require('fs').readFileSync(0, 'utf8'), process.argv.slice(2))); }
  catch(e){ process.stderr.write(`SHORT NAMES: ${e.message}\n`); process.exitCode = 1; }
}
