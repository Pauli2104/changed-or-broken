"""RQ1: alarm rates when a version is compared with itself (two disjoint groups of its own runs)."""
import json,numpy as np,gates as G
rng=np.random.default_rng(11);out={'security':{},'security_scalars':{},'coding':{}}
def outcome(Ya,Yb,k,tol):
    xa,xb=Ya.sum(1),Yb.sum(1);d=(xa-xb).mean()/k
    return dict(score=d>1e-12,tolerance=d>=tol-1e-12,new_failure=bool(((xa==k)&(xb<k)).any()),pooled=G.pooled_z(xa,xb,k)>1.645,stratified=G.cmh_z(xa,xb,k)>1.645)
def add(D,key,r):
    q=D.setdefault(key,{})
    for g,v in r.items():q.setdefault(g,[]).append(float(v))
S=G.security()
for k in (1,3,5):
    for c,(X,Y,T) in S.items():
        for _ in range(400):
            i,j=G.draw(rng,12,10,k,2);r=outcome(G.take(Y,i),G.take(Y,j),k,.05);a,b=G.take(X,i),G.take(X,j)
            if k>1:r['trace_within']=G.trace_within(a,b)[1]<.05
            r['trace_pooled']=G.trace_pooled(a,b)[1]<.05;add(out['security'],'%d|%s'%(k,c),r)
for g,(co,s,Y,T) in G.scalars().items():
    n=Y.shape[1]
    for k in (5,10):
        if n>=2*k:
            for _ in range(300):
                i,j=G.draw(rng,len(Y),n,k,2);r=outcome(G.take(Y,i),G.take(Y,j),k,.05);r['turns']=G.trace_within(np.log(G.take(T,i))[...,None],np.log(G.take(T,j))[...,None])[1]<.05;add(out['security_scalars'],'%d|%d'%(k,g),r)
ids,O,F=G.coding()
for c in O:
    runs=np.arange(10)
    for k in (1,3,5):
        tr=np.nonzero(~np.isnan(F[c]).all((0,2)))[0] if c in F else []
        for _ in range(150):
            q=rng.permutation(10);r=outcome(O[c][:,q[:k]],O[c][:,q[k:2*k]],k,.02);r['newly_failing']=int(((O[c][:,q[:k]].mean(1)>=.5)&(O[c][:,q[k:2*k]].mean(1)<.5)).sum())
            if len(tr)>=2*k:
                q=rng.permutation(tr);a,b=F[c][:,q[:k]],F[c][:,q[k:2*k]];r['trace_paired']=G.trace_paired(a,b)[1]<.05
                r['trace_pooled']=G.trace_pooled(np.nan_to_num(a.mean(1,keepdims=True),nan=0),np.nan_to_num(b.mean(1,keepdims=True),nan=0))[1]<.05 if k==1 else G.trace_pooled(np.nan_to_num(a),np.nan_to_num(b))[1]<.05
            add(out['coding'],'%d|%s'%(k,c),r)
res={d:{key:{g:float(np.mean(v)) for g,v in q.items()} for key,q in D.items()} for d,D in out.items()}
res['summary']={}
for d in ('security','security_scalars','coding'):
    for k in (1,3,5,10):
        ks=[x for x in res[d] if x.startswith('%d|'%k)]
        if ks:
            res['summary']['%s k=%d'%(d,k)]={g:dict(mean=float(np.mean([res[d][x][g] for x in ks if g in res[d][x]])),lo=float(min(res[d][x][g] for x in ks if g in res[d][x])),hi=float(max(res[d][x][g] for x in ks if g in res[d][x])),versions=sum(g in res[d][x] for x in ks)) for g in sorted({g for x in ks for g in res[d][x]})}
json.dump(res,open('results/rq1.json','w'),indent=1)
for k,v in res['summary'].items():print(k,{g:'%.3f [%.3f-%.3f] n%d'%(x['mean'],x['lo'],x['hi'],x['versions']) for g,x in v.items()})
