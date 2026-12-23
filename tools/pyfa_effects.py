"""Run pyfa's REAL effect handlers against a recording mock, instead of
reading eos/effects.py with regexes.

WHY (LESSONS_LEARNED.md #1): regex/text parsing of effects.py silently
misses handlers that loop over attribute names (`for attr in ('maxRange',
'falloff')`), pick skill/penalty through variables, or branch on context.
In the weapon-range batch, text matching found 128 relevant handlers; the
recorder found every one, including the Raven (891), Tracking Computer
(4559) and Myrmidon Navy Issue (11061) that text matching missed.

How it works:
  * load_effects() execs effects.py with its 4 eos imports stubbed (no pip).
  * run(effectId, ctx) calls the handler with a fake `fit` whose collections
    (fit.modules, fit.ship, ...) RECORD every call, and a fake source item
    whose getModifiedItemAttr(name) returns a symbol 'a:<name>' (so you see
    exactly which attribute feeds the bonus and any `* level` scaling).
  * Filters: the recorded lambda is evaluated against real SDE items via
    Probe objects. requiresSkill() uses the item's direct requiredSkill1-6,
    exactly like pyfa. group.name is a RecStr so `==` / `in (...)` compares
    are recorded too.
ctx: 'ship' for hull effects, 'module' for modules/rigs/subsystems/scripts,
'skill' for skills. pyfa passes these as `context`.

Example:
    from pyfa_effects import *
    calls, err = run(4559, 'module')   # pass evaluator=... to test filters (see filter_hits)
    for coll, meth, args, kw in calls: print(coll, meth, args, kw)
"""
import re, sys, os, functools, types as pytypes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # run on its own with -I (--self-test)
from pyfa_sde import *

EOS_IMPORT_RX = re.compile(r'^from (eos\.\S+) import (.*)$', re.M)

def load_effects(helpers=True):
    """pyfa's eos/effects.py executed with its eos imports replaced.
    Build queue 102 (pyfa v2.71.0, LESSON #203): pyfa moved the Reactive Armor Hardener's body into
    eos/utils/reactiveHardener.py (`from eos.utils.reactiveHardener import applyReactiveHardener`). This loader stubbed
    every eos import by name, so that name was missing, Effect4928 and the new Effect13096 raised NameError in every
    generator and the oracle, and gen_resist_table still printed "up to date". Now an eos/utils helper that imports
    nothing from eos itself is executed as pyfa wrote it, and a name effects.py imports that is neither run nor stubbed
    stops the loader here instead of failing quietly in each handler. helpers=False is the self-test's mutant."""
    src = open(os.path.join(PYFA_SRC, 'eos', 'effects.py')).read()
    imports = EOS_IMPORT_RX.findall(src)
    src = re.sub(r'^(import eos\.config|from eos\.\S+ import .*)$', r'# \1', src, flags=re.M)
    class _Any:
        def __getattr__(self, k): return _Any()
        def __call__(self, *a, **k): return _Any()
    ns = {'eos': _Any(), 'calculateRangeFactor': lambda *a, **k: 1, 'FittingModuleState': _Any(),
          'FitSystemSecurity': _Any(), 'SpoolType': _Any(), 'SpoolOptions': _Any(),
          'calculateSpoolup': lambda *a, **k: (0, 0, 0), 'resolveSpoolOptions': lambda *a, **k: None}
    wanted = []
    for mod, names in imports:
        names = [n.strip() for n in names.split(',')]
        if any(' ' in n or '(' in n or not n for n in names):
            raise SystemExit(f'pyfa_effects: effects.py imports "{", ".join(names)}" from {mod} in a form this loader does not read')
        wanted += [(mod, n) for n in names]
        path = os.path.join(PYFA_SRC, *mod.split('.')) + '.py'
        if not helpers or not mod.startswith('eos.utils.') or not os.path.exists(path): continue
        hsrc = open(path).read()
        if re.search(r'^\s*(from|import)\s+eos\b', hsrc, re.M): continue   # depends on eos itself: stubbed above (spoolSupport)
        hns = {'__name__': mod}
        exec(compile(hsrc, path, 'exec'), hns)
        for n in names:
            if n not in ns: ns[n] = hns[n]
    missing = [f'{n} (from {m})' for m, n in wanted if n not in ns]
    if missing:
        raise SystemExit(f'pyfa_effects: effects.py imports {", ".join(missing)}, which this loader neither runs nor stubs: '
                         'every handler using it would fail with NameError (LESSON #203). Run the helper or stub it in load_effects().')
    exec(compile(src, 'effects.py', 'exec'), ns)
    return {int(k[6:]): v for k, v in ns.items() if k.startswith('Effect') and k[6:].isdigit()}

EFFECTS = load_effects()

def reactive_hardeners():
    """{effectId: layer} for every pyfa handler that calls eos/utils/reactiveHardener.applyReactiveHardener (build queue 102):
    read from the handler's own code (the name it calls and the one layer string it passes), never typed by hand. pyfa
    v2.71.0: 4928 'armor' (Reactive Armor Hardener), 13096 'shield' (True Sansha Reactive Shield Hardener)."""
    out = {}
    for eid, cls in EFFECTS.items():
        h = getattr(cls, 'handler', None)
        code = getattr(h, '__code__', None) or getattr(getattr(h, '__func__', None), '__code__', None)
        if not code or 'applyReactiveHardener' not in code.co_names: continue
        layers = [c for c in code.co_consts if c in ('shield', 'armor', 'hull')]
        if len(layers) != 1:
            raise AssertionError(f'effect {eid}: calls applyReactiveHardener with layer(s) {layers}: read its handler')
        out[eid] = layers[0]
    return dict(sorted(out.items()))
skillId = {}
for _k, _v in types.items():
    if groups[str(_v['groupID'])]['categoryID'] == 16: skillId.setdefault(name(_k), int(_k))

class Sym:
    """Symbolic number: records how a bonus value is built (e.g. '(a:rangeSkillBonus*LVL)')."""
    def __init__(s, e): s.e = e
    def _b(s, o, op, r=False):
        oe = o.e if isinstance(o, Sym) else repr(o)
        return Sym(f"({oe}{op}{s.e})" if r else f"({s.e}{op}{oe})")
    __mul__ = lambda s, o: s._b(o, '*'); __rmul__ = lambda s, o: s._b(o, '*', True)
    __add__ = lambda s, o: s._b(o, '+'); __radd__ = lambda s, o: s._b(o, '+', True)
    __sub__ = lambda s, o: s._b(o, '-'); __rsub__ = lambda s, o: s._b(o, '-', True)
    __truediv__ = lambda s, o: s._b(o, '/'); __rtruediv__ = lambda s, o: s._b(o, '/', True)
    __neg__ = lambda s: Sym(f"(-{s.e})")
    __bool__ = lambda s: True
    def __float__(s): return 1.0
    def __gt__(s, o): return True
    __lt__ = __ge__ = __le__ = lambda s, o: False
    def __repr__(s): return s.e

class Any:
    def __getattr__(s, k): return Any()
    def __call__(s, *a, **k): return Any()
    def __iter__(s): return iter([])
    def __bool__(s): return False
    def __contains__(s, x): return False

CALLS = []
class Src:
    """The item carrying the effect (ship/module/skill). Self-modifications
    such as module.boostItemAttr(...) (scripts, ammo) are recorded as 'self'."""
    def __init__(s, ctx, carrier=None): s.ctx = ctx; s.level = Sym('LVL'); s.item = SrcItem(); s.carrier = carrier
    def getModifiedItemAttr(s, n, *a, **k): return Sym('a:' + n)
    getModifiedChargeAttr = getModifiedItemAttr
    def __getattr__(s, k):
        if k.endswith('ItemAttr') and not k.startswith('getModified'):
            def f(*a, **kw): CALLS.append(('self', k, a, kw))
            return f
        return Any()

class SrcAttrs:
    """src.item.attributes. v2026.10.14.12: Effect2298 (implants / boosters) boosts each scan strength
    only `if sensorBoost in implant.item.attributes` -- with a plain Any() that test was always False and the
    handler recorded NOTHING (LESSON #28: a silent filter failure looks like "no rows"). Now the test is
    True and recorded as ('cond', 'srcHas', (name,)): the rows are kept, and a caller must check that the
    value's default is neutral (a carrier without the attribute then changes nothing, as in pyfa)."""
    def __contains__(s, k): CALLS.append(('cond', 'srcHas', (k,), {})); return True
    def __getattr__(s, k): return Any()
class SrcItem:
    def __init__(s): s.attributes = SrcAttrs()
    def __getattr__(s, k): return Any()

EVALUATOR = None
class Coll:
    """A fit collection (fit.modules, fit.ship, ...). Every call is recorded.
    If run() was given an evaluator, a filter lambda is evaluated AT CALL TIME
    and the result stored in kwargs['_eval']. This matters: pyfa handlers often
    build lambdas inside a loop (`for skill in (...): ...requiresSkill(skill)`),
    and Python closures see the loop variable's LAST value if evaluated later
    (LESSONS_LEARNED.md #16)."""
    def __init__(s, nm): s.nm = nm
    def __getattr__(s, meth):
        def f(*a, **k):
            if EVALUATOR and a and callable(a[0]):
                k = dict(k); k['_eval'] = EVALUATOR(s.nm, meth, a)
            CALLS.append((s.nm, meth, a, k))
        return f
    def __iter__(s): return iter([])

class Fit:
    def __init__(s, rich=False):
        # extraAttributes: fit-level values such as droneControlRange (added 2026-10-14
        # for the firepower/drone audit; other tools ignore collections they don't read).
        for c in ('modules', 'ship', 'drones', 'fighters', 'character', 'appliedImplants', 'extraAttributes'): setattr(s, c, Coll(c))
        if rich:   # run(..., rich=True): see RichShipItem / RichCharacter (v2026.10.14.8, speed generator)
            s.ship.item = RichShipItem(); s.character = RichCharacter(); s.extraAttributes = RichExtra()
    def __getattr__(s, k): return Any()

class RichShipItem:
    """fit.ship.item for handlers that test the HULL (Effect1616 Capital Ships:
    `if fit.ship.item.requiresSkill('Capital Ships')`). Records ('shipSkill', name) and returns True,
    so the caller turns the check into a condition on the hull's required skills."""
    def requiresSkill(s, n, *a): CALLS.append(('cond', 'shipSkill', (n,), {})); return True
    def __getattr__(s, k): return Any()
class RichExtra:
    """fit.extraAttributes: writes are recorded ('extra', 'set', (key, value)); a read records a
    condition ('cond', 'extra', (key,)) and is True (e.g. Effect8129: only while cloaked)."""
    def __setitem__(s, k, v): CALLS.append(('extra', 'set', (k, v), {}))
    def __getitem__(s, k): CALLS.append(('cond', 'extra', (k,), {})); return True
    def __getattr__(s, k):
        def f(*a, **kw): CALLS.append(('extraAttributes', k, a, kw))
        return f
class RichSkill:
    def __init__(s, n): s.n = n; s.level = Sym('LVL')
    def getModifiedItemAttr(s, a, *x, **k): return Sym(f'k:{s.n}:{a}')
class RichCharacter:
    """fit.character.getSkill(name) (Effect1615 Advanced Spaceship Command on capital hulls): the value
    comes from the SKILL item, recorded as 'k:<skill name>:<attribute>'."""
    def getSkill(s, n): return RichSkill(n)

REC = []
class RecStr(str):
    def __eq__(s, o): REC.append(('eq', str(o))); return str.__eq__(s, o)
    def __hash__(s): return str.__hash__(s)
class ProbeGroup:
    def __init__(s, t): s.name = RecStr(gname(t)); s.ID = types[str(t)]['groupID']
class ProbeItem:
    def __init__(s, t): s.t = t; s.group = ProbeGroup(t); s.name = name(t); s.typeID = t; s.ID = t
    def getAttribute(s, n, *a):
        # v2026.10.14.11 (EWAR generator): filters such as Effect2982's
        # `requiresSkill(...) and mod.item.getAttribute('duration')` test the item's BASE
        # attribute (pyfa Item.getAttribute). Returns the real SDE value and records
        # ('hasattr', n) so a caller can see the filter depends on it.
        REC.append(('hasattr', n))
        return {aname(x['attributeID']): x['value'] for x in td.get(str(s.t), {}).get('dogmaAttributes', [])}.get(n)
    def requiresSkill(s, n, *a):
        # LESSON #19: some skill handlers filter on the skill ITSELF
        # (`requiresSkill(skill)`, e.g. Effect1730 drone damage, 1851 launcher
        # RoF). n is then the Src object, not a name: resolve it through the
        # carrier given to run(); without one, record 'skill?' so callers can
        # see the filter was not evaluated instead of getting a silent [].
        if isinstance(n, Src):
            if n.carrier is None: REC.append(('skill?', 'the carrying skill -- pass carrier= to run()')); return False
            REC.append(('skill', name(n.carrier))); return int(n.carrier) in reqs(s.t)
        REC.append(('skill', n)); return skillId.get(n) in reqs(s.t)
    def __getattr__(s, k): return Any()
class Probe:
    """A fitted module (item) with an optional loaded charge, built from real SDE types."""
    def __init__(s, t, chargeT=None):
        s.item = ProbeItem(t); s.charge = ProbeItem(chargeT) if chargeT else None

def run(eid, ctx, evaluator=None, carrier=None, rich=False):
    """Execute pyfa handler `eid` in context ctx; returns (calls, error).
    evaluator(collection, method, args) -> anything: called immediately for
    every call whose first argument is a filter lambda (see Coll).
    carrier: typeId of the item carrying the effect. Needed for skill
    handlers whose filter is `requiresSkill(skill)` (LESSON #19)."""
    global EVALUATOR
    CALLS.clear(); EVALUATOR = evaluator
    try:
        EFFECTS[eid].handler(Fit(rich), Src(ctx, carrier), (ctx,), None)
    except Exception as ex:
        return None, repr(ex)[:160]
    finally:
        EVALUATOR = None
    return list(CALLS), None

def filter_hits(lam, pool, as_charge=False, launcher=None):
    """Types in `pool` the handler's filter lambda accepts, plus what it checked."""
    REC.clear(); hits = []
    for t in pool:
        p = Probe(launcher, t) if as_charge else Probe(t)
        try:
            if lam(p): hits.append(t)
        except Exception: pass
    return hits, sorted(set(REC))

def module_states():
    """pyfa's FittingModuleState, loaded from its own eos/const.py (build queue 035), never retyped."""
    ns = {}
    exec(compile(open(os.path.join(PYFA_SRC, 'eos', 'const.py')).read(), 'const.py', 'exec'), ns)
    return ns['FittingModuleState']

class _CountProbe:
    """A fitted module seen by a handler that loops over fit.modules (build queue 035: pyfa v2.70.0's Synchronizer rigs
    count matching faction modules). Its attribute reads are recorded and return the symbol 'm:<name>'."""
    def __init__(s, state, seen): s.state = state; s.isEmpty = False; s.seen = seen
    def getModifiedItemAttr(s, n, *a, **k): s.seen.append(n); return Sym('m:' + n)
    def __getattr__(s, k): return Any()
class _ModColl(Coll):
    def __init__(s, probes): Coll.__init__(s, 'modules'); s.probes = probes
    def __iter__(s): return iter(s.probes)

_SYNC_BONUS_RX = re.compile(r'rigSet\w+Bonus')
def sync_effects(pool=None):
    """pyfa v2.70.1's Synchronizer model (build queue 042; pyfa a2c7b8e), found by running every handler in `pool`:
      writers {eid: {'bonus': the rigSet...Bonus attribute raised on other modules, 'value': repr of what it adds,
                     'filter': the filter lambda, 'kw': keywords}}: a faction module's own effect,
                     fit.modules.filteredItemIncrease(<a Rig Synchronizer>, 'rigSet...Bonus', <its rigSet...Module>);
      rigs    {eid: {'bonus': the rigSet...Bonus the rig reads off itself, 'calls': [(coll, method, args, kwargs)]}}:
                     the rig's counting effect, self.increaseItemAttr(attr, +/- <its own rigSet...Bonus>).
    gen_sync_table.py checks every detail; the generic generators skip both (gen_resist_table.py)."""
    writers, rigs = {}, {}
    pool = pool if pool is not None else sorted(EFFECTS)
    for eid in pool:
        calls, err = run(eid, 'module')
        if err or not calls: continue
        for coll, meth, a, kw in calls:
            if coll == 'modules' and meth == 'filteredItemIncrease' and len(a) > 2 and _SYNC_BONUS_RX.fullmatch(str(a[1])):
                writers[eid] = {'bonus': str(a[1]), 'value': repr(a[2]), 'filter': a[0], 'kw': kw}
        reads = {m.group(0) for coll, meth, a, kw in calls if coll == 'self' for x in a[1:] for m in [_SYNC_BONUS_RX.search(repr(x))] if m}
        if reads: rigs[eid] = {'bonus': sorted(reads), 'calls': calls}
    return {'writers': writers, 'rigs': rigs}

def counting_effects(pool=None):
    """Effects whose handler reads an attribute of EVERY fitted module (a sum over fit.modules), as pyfa v2.70.0's
    Synchronizer rigs did (Effect13012 ...; since pyfa v2.70.1, build queue 042, none: the rigs read their own
    rigSet...Bonus, sync_effects. gen_sync_table.py refuses this shape now). Each is run with one probe module in each
    of pyfa's states:
      {eid: {'counter': attribute read off the modules, 'states': [states in which the probe counted],
             'calls': [(coll, method, args, kwargs) with the probe ONLINE]}}
    The generic generators can't express a value counted over the fit (gen_resist_table stopped on effect 13012:
    'unexpected value expression 0'); they skip these, and gen_sync_table.py turns them into SYNC_RIG_EFFECTS."""
    global EVALUATOR
    S = module_states(); out = {}
    pool = pool if pool is not None else sorted(EFFECTS)
    for eid in pool:
        h = EFFECTS[eid].handler; g = h.__globals__; old = g.get('FittingModuleState')
        g['FittingModuleState'] = S
        try:
            per = {}
            for st in S:
                seen = []; CALLS.clear(); EVALUATOR = None
                f = Fit(); f.modules = _ModColl([_CountProbe(st, seen)])
                try: h(f, Src('module'), ('module',), None)
                except Exception: per = None; break
                per[int(st)] = (sorted(set(seen)), list(CALLS))
        finally:
            g['FittingModuleState'] = old
        if not per or not any(seen for seen, _ in per.values()): continue
        names = sorted({n for seen, _ in per.values() for n in seen})
        counted = sorted(st for st, (seen, calls) in per.items()
                         if any(any('m:' in repr(x) for x in c[2]) for c in calls))
        out[eid] = {'counter': names, 'states': counted, 'calls': per[int(S.ONLINE)][1]}
    return out

@functools.cache
def carriers():
    """effectId -> (published typeIds carrying it). Remembered, read-only (pyfa_sde.reqs, build queue 129)."""
    out = {}
    for t, v in types.items():
        if not v.get('published'): continue
        for e in td.get(t, {}).get('dogmaEffects', []): out.setdefault(e['effectID'], []).append(int(t))
    return pytypes.MappingProxyType({e: tuple(ts) for e, ts in out.items()})

def self_test():
    """--self-test (build queue 102, LESSON #203; a fast lint): the loader runs pyfa's helpers, so every reactive hardener
    handler runs and multiplies its own layer's resonances into the ship ('preMul', as pyfa); and its mutant, the loader
    without helpers, must stop at load time instead of letting the handlers fail one by one."""
    problems = []
    rh = reactive_hardeners()
    if not rh: problems.append('no handler calls applyReactiveHardener (pyfa before v2.71.0? then this test has nothing to hold)')
    for eid, layer in rh.items():
        # The recorder's module has no damage pattern, so the handler returns before touching the ship; pyfa's 'disable'
        # branch multiplies the hardener's own resonances into its layer, which shows which layer the handler works on.
        Src.reactiveHardenerPatternOverride = 'disable'
        try: calls, err = run(eid, 'module')
        finally: del Src.reactiveHardenerPatternOverride
        if err: problems.append(f'effect {eid} ({layer}) failed to run: {err}'); continue
        hit = sorted({str(a[0]) for coll, meth, a, kw in calls if coll == 'ship' and meth == 'multiplyItemAttr'
                      and kw.get('penaltyGroup') == 'preMul' and str(a[0]).startswith(layer)})
        want = sorted(f'{layer}{d}DamageResonance' for d in ('Em', 'Thermal', 'Kinetic', 'Explosive'))
        if hit != want: problems.append(f'effect {eid}: multiplies {hit} into the ship, expected {want}')
    # build queue 129: the remembered answers are shared by every caller, so nobody may change one
    for what, change in (('carriers()', lambda: carriers().__setitem__(0, ())), ('a list in carriers()', lambda: next(iter(carriers().values())).append(0)),
                         ('reqs()', lambda: reqs(2456).add(0)), ('pyfa_removed_types()', lambda: pyfa_removed_types().add(0))):
        try: change(); problems.append(f'{what} can be changed by a caller')
        except (TypeError, AttributeError): pass
    try:
        load_effects(helpers=False)
        problems.append('mutant survived: the loader without helpers loaded effects.py')
    except SystemExit as ex:
        if 'applyReactiveHardener' not in str(ex): problems.append(f'mutant stopped for another reason: {ex}')
    print(f'pyfa_effects self-test: reactive hardeners {rh}; ' + ('; '.join(problems) if problems else 'ok'))
    return 1 if problems else 0

if __name__ == '__main__' and '--self-test' in sys.argv:
    sys.exit(self_test())
