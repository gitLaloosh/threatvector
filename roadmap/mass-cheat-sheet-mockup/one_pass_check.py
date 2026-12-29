import json,re,sys
# one pass, every hole size and ship count. Any early "less than 50%" (or 10%) while going out: nobody else goes; those out come in cold (roll: last hot)
import numpy as np
from one_pass import worst
T=5;rng=np.random.default_rng(3)
def draw(g,n,S,u):
    M=g*rng.uniform(.9,1.1,S);e=rng.random(S)<.4
    c=200+np.where(e,rng.choice([-T,T],S),rng.uniform(-T,T,(n,S)));h=300+np.where(e,rng.choice([-T,T],S),rng.uniform(-T,T,(n,S)))
    if u:
        k=M-u>.5*M;M,c,h=M[k],c[:,k],h[:,k]
    return M,c,h
def out(g,n,oH,S,u):
    M,c,h=draw(g,n,S,u);R=M-u;nout=np.zeros(M.size,int);early=np.zeros(M.size,bool);st=early.copy()
    for i,x in enumerate([0]*(n-oH)+[1]*oH):
        go=~early&~st;R=np.where(go,R-(h[i] if x else c[i]),R);nout+=go;st|=go&(R<=0)
        if i<n-1:early|=go&(R<.5*M)
    return M,c,h,R,nout,early,st
def back(o,n,side,iH,goal):
    """side 0 <50, 1 >50, 2 early (cold in). returns n, stuck, closed, crit, open"""
    M,c,h,R0,nout,early,st0=o
    a0=(early if side==2 else ~early&((R0<.5*M)==(side==0)))&~st0
    M,R,no=M[a0],R0[a0],nout[a0];c,h=c[:,a0],h[:,a0];a=np.ones(M.size,bool);s=np.zeros(M.size,bool);cl=s.copy()
    for k in range(n):
        act=a&(k<no);last=k==no-1;hot=np.full(M.size,(side!=2 and k>=n-iH));hot=np.where(R<.1*M,False,hot)
        if goal=='roll':hot=np.where(last,True if side==2 else np.where(R<.1*M,True,hot),hot)
        R=np.where(act,R-np.where(hot,h[k],c[k]),R);z=act&(R<=0);cl|=z&last;s|=z&~last;a&=~z
    return np.array([M.size,s.sum(),cl.sum(),(a&(R<.1*M)).sum(),(a&(R>=.1*M)).sum()],float)
# the page's one-pass counts (HM_PASS in index.html): fresh and used holes, every strand counted, 400,000 runs a line; the exact least mass left
s=open(sys.argv[1],encoding='utf-8').read();OP=json.loads(re.search(r"const (?:HM_PASS|OP) = (\{.*?\});",s).group(1));bad=0
for g,L in OP.items():
  for n,e in L.items():
    n=int(n);G=int(g)//1000;oH=e['start'][0];F=out(G,n,oH,400000,0)
    for goal in('roll','crit'):
      q=[e[goal]['yes'],e[goal]['no']];r=[back(F,n,i,q[i][0],goal) for i in(0,1)];x=back(F,n,2,0,goal);w=worst(G,oH,n-oH,[(a[0],a[1]) for a in q],goal)[0];u=(0,0)
      for f in np.arange(.01,.5,.01):
        U=out(G,n,oH,60000,int(G*f));t=sum(back(U,n,i,([a[0] for a in q]+[0])[i],goal)[1] for i in(0,1,2))+U[6].sum();u=max(u,(round(100*t/max(1,U[0].size),2),int(G*f)))
      st=int(F[6].sum()+x[1]+r[0][1]+r[1][1]);bad+=st>0 or w<45 or u[0]>.6
      print(g,n,goal,'fresh stuck',st,'spare',w,'used worst',u,'|',*['%dH%dC close/crit/open %.0f/%.0f/%.0f'%(*a[:2],*(100*z[2:]/z[0])) for a,z in zip(q,r)],'| early on fresh',int(F[5].sum()))
sys.exit(int(bad>0))
