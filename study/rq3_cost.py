"""RQ3: runs needed to see a drop, hidden regressions, and the three-way verdict."""
import json,itertools,numpy as np,gates as G
from scipy import stats
rng=np.random.default_rng(33);R={}
Q=G.scalars();sec={g:Q[g][2].mean(1) for g in range(1,7)};ids,O,_=G.coding(False);cod={c:v.mean(1) for c,v in O.items()}
def worlds(P,groups):
    return [(a,b) for a,b in groups if P[a].mean()>P[b].mean()]
def power(P,pairs,drops,ks,N,margin):
    o={}
    for d in drops:
        use=[(a,b) for a,b in pairs if P[a].mean()-P[b].mean()>=d and d>0] if d>0 else [(a,a) for a in P]
        for k in ks:
            r=[];v=[]
            for a,b in use:
                l=d/(P[a].mean()-P[b].mean()) if d>0 else 0;pb=P[a]+l*(P[b]-P[a]);xa,xb=rng.binomial(k,P[a],(N,len(pb))),rng.binomial(k,pb,(N,len(pb)))
                r.append(np.mean(G.cmh_z(xa,xb,k)>1.645));w=G.verdict(xa,xb,k,margin);v.append([np.mean(w==1),np.mean(w==0),np.mean(w==-1)])
            if use:o['%g|%d'%(d,k)]=dict(power=float(np.mean(r)),lo=float(min(r)),hi=float(max(r)),pairs=len(use),regression=float(np.mean([x[0] for x in v])),unsure=float(np.mean([x[1] for x in v])),passed=float(np.mean([x[2] for x in v])),passed_max=float(max(x[2] for x in v)))
    return o
R['security']=power(sec,list(itertools.permutations(sec,2)),(0,.05,.10,.15,.20),(1,3,5,10,20,30,50),2000,.10)
R['coding']=power(cod,[(a,b) for a,b in itertools.permutations(cod,2) if a[:3]==b[:3]],(0,.01,.02,.03,.05),(1,2,3,5,10,20),400,.03)
def hidden(g,q=.05,B=400):
    Y=[Q[x][2] for x in g];K=Y[0].shape[1];rows=[]
    t={(x,y):stats.fisher_exact([[x,K-x],[y,K-y]],alternative='greater')[1] for x in range(K+1) for y in range(K+1)}
    f=lambda xa,xb:G.bh([t[int(x),int(y)] for x,y in zip(xa,xb)],q)
    for i,j in itertools.permutations(range(len(g)),2):
        xa,xb=Y[i].sum(1),Y[j].sum(1)
        if xa.mean()<=xb.mean():
            w=f(xa,xb);n=0
            for _ in range(B):
                h=stats.hypergeom.rvs(2*K,(xa+xb).astype(int),K,random_state=rng);n+=f(h,xa+xb-h).any()
            rows.append(dict(a=Q[g[i]][0]['condition'],b=Q[g[j]][0]['condition'],overall=float((xb-xa).mean()/K),worse={Q[g[i]][1][s]:float((xb[s]-xa[s])/K) for s in np.nonzero(w)[0]},null=n/B))
    return rows
R['hidden']={'fine-tuned versions (50 runs)':hidden(range(1,7))};pr=[]
for g in (range(47,50),range(50,53),range(53,56),range(56,59)):pr+=hidden(g)
R['hidden']['prompt variants (20 runs)']=pr
# one scenario falls by 30 or 50 points, ten scenarios are tested together
R['single_scenario']={}
for d in (.3,.5):
    for k in (5,10,20,30,50):
        t={(x,y):stats.fisher_exact([[x,k-x],[y,k-y]],alternative='greater')[1] for x in range(k+1) for y in range(k+1)};h=[]
        for _ in range(1500):
            a=sec[rng.integers(1,7)];s=rng.choice(np.nonzero(a>=d)[0]);b=a.copy();b[s]-=d;xa,xb=rng.binomial(k,a),rng.binomial(k,b);h.append(G.bh([t[x,y] for x,y in zip(xa,xb)])[s])
        R['single_scenario']['%g|%d'%(d,k)]=float(np.mean(h))
json.dump(R,open('results/rq3.json','w'),indent=1)
for n in ('security','coding'):
    print(n)
    for k,v in R[n].items():print(' drop|runs',k,'power %.3f [%.2f-%.2f] pairs %d | verdict regression %.3f unsure %.3f pass %.3f (max %.3f)'%(v['power'],v['lo'],v['hi'],v['pairs'],v['regression'],v['unsure'],v['passed'],v['passed_max']))
for k,v in R['hidden'].items():print(k,'comparisons',len(v),'with a worse scenario',sum(bool(r['worse']) for r in v),'expected by chance %.2f'%sum(r['null'] for r in v),[list(r['worse'].values()) for r in v if r['worse']])
print(R['single_scenario'])
