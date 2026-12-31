"""What the two-stage alarm proves, and the choice of reruns with whole recorded runs (REVISION_PLAN 8)."""
import json,itertools,numpy as np,gates as G
from common import *
rng=np.random.default_rng(301);R={};W=np.sqrt(.5);S=G.security();P=[v[1].mean(1) for v in S.values()]
# one scenario loses 50 points and another gains 50: the average is unchanged
o={'two stages':[],'one stage':[]}
for p in P:
    lo,hi=np.nonzero(p>=.5)[0],np.nonzero(p<=.5)[0]
    for s,t in itertools.product(lo,hi):
        if s==t:continue
        q=p.copy();q[s]-=.5;q[t]+=.5;N=200;xa,xb=rng.binomial(3,p,(N,12)),rng.binomial(3,q,(N,12));z1=G.cmh_z(xa,xb,3);top=np.argsort(-(xa-xb)-rng.random(xa.shape)*.5,1)[:,:4];i=np.arange(N)[:,None];z2=G.cmh_z(rng.binomial(6,p[top]),rng.binomial(6,q[top]),6);o['two stages'].append((W*(z1+z2)>1.645).mean());o['one stage'].append((G.cmh_z(rng.binomial(5,p,(N,12)),rng.binomial(5,q,(N,12)),5)>1.645).mean())
R['average_unchanged']={k:dict(alarm=float(np.mean(v)),cases=len(v),se=float(np.sqrt(.25/(200*len(v))))) for k,v in o.items()}
# coding, whole runs: 1 run per task, then 4 in 50 tasks; ten different runs of A and five of B per sample
ids,O,F=G.coding();L=[c for c in F if c.startswith('nano')];X={c:F[c] for c in L};Y={c:O[c] for c in L};sd={c:np.sqrt(np.nanmean(np.nanvar(X[c],1,ddof=1),0)) for c in L};q,top,extra=8,50,4;rows={}
for a,b in itertools.permutations(L,2):
    bad=np.nonzero(Y[a].mean(1)-Y[b].mean(1)>=.5)[0]
    if len(bad)<q:continue
    sc=G.anchored(X,Y,(a,b));res={}
    for busy in (0,1):
        for ch in (0,1):
            for _ in range(40):
                g=np.zeros(500,bool)
                if ch:g[rng.choice(bad,q,replace=False)]=1
                ra,rb=rng.permutation(10),rng.permutation(10)
                def side(ia,ic,ib):
                    xb,yb,pb=X[a][:,ic].copy(),Y[a][:,ic].copy(),sc[a][:,ic].copy();m=np.broadcast_to(g[:,None],yb.shape).copy()
                    if busy:m|=(Y[b][:,ib]==yb)&~g[:,None]
                    xb[m]=X[b][:,ib][m];yb[m]=Y[b][:,ib][m];pb[m]=sc[b][:,ib][m];return X[a][:,ia],Y[a][:,ia],sc[a][:,ia],xb,yb,pb
                x1,y1,p1,u1,v1,w1=side(ra[:1],ra[1:2],rb[:1]);x2,y2,p2,u2,v2,w2=side(ra[2:6],ra[6:],rb[1:5]);z1=G.cmh_z(y1.sum(1),v1.sum(1),1)
                pr={'outcome':(y1-v1).mean(1),'trace shift':np.nan_to_num(G.shift_per_scenario(x1,u1,sd[a])),'anchored trace':np.nan_to_num((p1-w1).mean(1)),'known location':g*1.}
                for n,v in pr.items():
                    t=np.lexsort((rng.random(500),-v))[:top];res.setdefault((busy,ch,n),[]).append(W*(z1+G.cmh_z(y2[t].sum(1),v2[t].sum(1),extra))>1.645)
                t=rng.permutation(500)[:top*extra];kk=np.full(500,1);kk[t]+=1;ca,cb=y1.sum(1),v1.sum(1);ca[t]+=y2[t,0];cb[t]+=v2[t,0];res.setdefault((busy,ch,'uniform, one stage'),[]).append(G.cmh_z(ca,cb,kk)>1.645)
    for k,v in res.items():rows.setdefault('%s|%s|%s'%('busy' if k[0] else 'quiet','changed' if k[1] else 'unchanged',k[2]),[]).append((a,b,(float(np.mean(v)),1.)))
R['coding_whole_runs']={k:dict(boot(v,wmean(2),L),pairs=len(v)) for k,v in rows.items()}
# intervals over versions for the earlier alarm rates of the two-stage rule are not repeated; the pairs of the security setting are listed here
json.dump(R,open('results/rv_rerun.json','w'),indent=1);print(R['average_unchanged'])
for k,v in R['coding_whole_runs'].items():print('%-40s %.1f [%.1f-%.1f] pairs %d'%(k,100*v['est'],100*v['lo'],100*v['hi'],v['pairs']))
