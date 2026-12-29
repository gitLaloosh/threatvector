import random
# 5,000,000 t (D845): 14 hot, then one ship out and in cold until less than 10%; 1 to 7 ships, random orders, fresh and used holes
random.seed(5)
def run(k,u,start=14):
    M=5000*random.uniform(.9,1.1);c=random.choice((195,205,200));h=random.choice((295,305,300));R=M-u
    if R<=.5*M:return None
    out=j=outs=0;early=False
    while j<start:
        low=R<.1*M
        canO=outs<start//2 and out<k and not low and not early
        if not canO and not out:break
        go=canO and(not out or random.random()<.5)
        w=h if not low and not early else c
        if go:R-=w;out+=1;outs+=1
        else:
            R-=w;out-=1
            if R<=0:return 'stuck' if out else 'closed'
        if R<=0:return 'stuck'
        j+=1
        if j<=6 and R<.5*M:early=True
    if early:return 'nf'
    while R>=.1*M:
        R-=c
        if R<=0:return 'stuck'
        R-=c
        if R<=0:return 'closed'
    return 'crit'
from collections import Counter
for k in range(1,8):
    f=Counter(run(k,0) for _ in range(100000));w=(0,0)
    for u in range(50,2500,50):
        r=[run(k,u) for _ in range(3000)];r=[x for x in r if x];
        if len(r)>300:w=max(w,(round(100*r.count('stuck')/len(r),1),u))
    print(k,dict(f),'used worst',w)
