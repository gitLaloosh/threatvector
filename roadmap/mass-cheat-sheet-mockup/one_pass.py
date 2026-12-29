# exact worst case for one pass (every ship out once, in once). vars: M, per ship c_i,h_i within +-5. least left before the last ship is in, over every Show Info path
import numpy as np, itertools
from scipy.optimize import linprog
T=5
def worst(g,oH,oC,plans,goal,fresh=True):
    n=oH+oC;N=1+2*n+1                       # M, c0..,h0.., u used before
    bnds=[(.9*g,1.1*g)]+[(200-T,200+T)]*n+[(300-T,300+T)]*n+[(0,0) if fresh else (0,.6*g)]
    best=[1e9,None]
    def lp(obj,A):
        r=linprog(obj,A_ub=np.array([a for a,_ in A]) if A else None,b_ub=[b for _,b in A] if A else None,bounds=bnds,method='highs')
        return r.fun if r.status==0 else None
    def J(R,i,hot):
        R=R.copy();R[1+(n if hot else 0)+i]-=1;return R
    R=np.zeros(N);R[0]=1;R[-1]=-1
    def frac(R,f,below):                      # R<=f*M  or R>=f*M as A x<=b
        a=R.copy();a[0]-=f;return (a,0) if below else (-a,0)
    def note(R,A,p):
        v=lp(R,A)
        if v is not None and v<best[0]:best[:]=[v,p]
        return v
    A=[frac(R,.5,False)];seq=[0]*oC+[1]*oH
    for i,x in enumerate(seq):
        R=J(R,i,x);note(R,A,'out')
        if i<n-1:A=A+[frac(R,.5,False)]       # else: not fresh, stop
    def rec(R,A,k,pl,p):
        if k==n-1:return
        for low in(1,0):
            A2=A+[frac(R,.1,low)]
            if lp(np.zeros(N),A2) is None:continue
            x=0 if low else pl[k];R2=J(R,k,x);q=p+('c' if not x else 'h')
            v=note(R2,A2,q)
            if v is not None:rec(R2,A2,k+1,pl,q)
    for low,(iH,iC) in((1,plans[0]),(0,plans[1])):
        A2=A+[frac(R,.5,low)]
        if lp(np.zeros(N),A2) is None:continue
        rec(R,A2,0,[0]*iC+[1]*iH,'<' if low else '>')
    return round(best[0],1),best[1]
rng=np.random.default_rng(1)
def mc(g,oH,oC,plans,goal,u=0,S=400000):
    n=oH+oC;M=g*rng.uniform(.9,1.1,S);c=200+rng.uniform(-T,T,(n,S));h=300+rng.uniform(-T,T,(n,S));R=M-u;ok=R>.5*M;nf=np.zeros(S,bool)
    for i,x in enumerate([0]*oC+[1]*oH):
        R=np.where(nf,R,R-(h[i] if x else c[i]))
        if i<n-1:nf|=R<.5*M
    a=ok&~nf;tot=max(1,a.sum());st=a&(R<=0);a&=~st;b=R<.5*M;s0=st.sum();cl=0
    P=[[0]*q[1]+[1]*q[0] for q in plans]
    for k in range(n):
        x=np.where(b,P[0][k],P[1][k]).astype(bool);low=R<.1*M;x=np.where(low,(k==n-1 and goal=='roll'),x)
        R=np.where(a,R-np.where(x,h[k],c[k]),R);z=a&(R<=0)
        if k<n-1:s0+=z.sum()
        else:cl=z.sum()
        a&=~z
    return [round(100*v/tot,2) for v in(s0,cl,(a&(R<.1*M)).sum(),(a&(R>=.1*M)).sum())]
if __name__=='__main__':
    print('ALL HOT 5 on 3M',worst(3000,5,0,[(5,0),(5,0)],'roll'),mc(3000,5,0,[(5,0),(5,0)],'roll'))
    for g,n in((2000,4),(3000,5),(3000,6),(3300,5),(3300,6)):
        for goal in('roll','crit'):
            L=[]
            for oH in range(n+1):
                pick=[]
                for y in range(n+1):
                  for z in range(n+1):
                    r=mc(g,oH,n-oH,[(y,n-y),(z,n-z)],goal,S=6000)
                    if r[0]==0:pick.append((r[1]+.3*r[2] if goal=='roll' else r[2]-r[1],y,z))
                pick.sort(reverse=True)
                for s,y,z in pick[:4]:
                    pl=[(y,n-y),(z,n-z)];w=worst(g,oH,n-oH,pl,goal)
                    if w[0]<=0:continue
                    L.append((s,oH,y,z,w));break
            L.sort(reverse=True)
            for s,oH,y,z,w in L[:3]:
                pl=[(y,n-y),(z,n-z)];nf=max((mc(g,oH,n-oH,pl,goal,u,60000)[0],u) for u in range(25,int(g*.45),25))
                print(g,n,goal,f'out {oH}H{n-oH}C | <50 in {n-y}C{y}H | >50 in {n-z}C{z}H','spare',w,'stuck/close/crit/open',mc(g,oH,n-oH,pl,goal),'used hole worst',nf)
