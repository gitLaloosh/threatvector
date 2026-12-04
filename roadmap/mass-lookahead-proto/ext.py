import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
def fn(name):
    i = s.find('function ' + name + '('); assert i >= 0, name; j = s.find('{', i); d = 0; k = j
    while True:
        c = s[k]
        if c == '{': d += 1
        elif c == '}':
            d -= 1
            if d == 0: break
        k += 1
    return s[i:k + 1]
const = lambda n: re.search(r'const ' + n + r'\s*=\s*[^;]+;', s).group(0)
src = '\n'.join([const('WH_MASS_POL_MS'), const('WH_MASS_STEP_MS'), const('HM_BANDS'), const('HM_PICK'), const('hmPickMem'), re.search(r'const hmCmp = [^\n]+', s).group(0)]
                + [fn(n) for n in ['hmSt', 'hmLo', 'hmLe', 'hmShare', 'hmPoss', 'hmBoxSays', 'hmNext', 'hmApply', 'hmClone', 'hmPickT', 'hmPickKey', 'hmPickGKey', 'hmPickCands', 'hmPickRun', 'hmPick']])
src += '\nfunction hmShortTxt(){return "";}\nmodule.exports={hmPoss,hmNext,hmApply,hmSt,hmClone,hmPick,hmPickT,hmPickCands,HM_PICK,hmPickMem};\n'
open(sys.argv[2], 'w').write(src)
