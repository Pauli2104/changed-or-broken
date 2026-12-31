"""Exploratory (added after the held-out traces were opened): are identical runs exchangeable, and does a test on whole runs fix the alarms?"""
import json,itertools,numpy as np,gates as G
rng=np.random.default_rng(55);R={'batches':{},'whole_run_test':[],'unchanged_whole_run':{},'without_odd_batches':[]}
ids,O,F=G.coding();NP=999
def runs_of(c):return np.nonzero(~np.isnan(F[c]).all((0,2)))[0]
def spread(X):  # between-run statistic on task-centred features; X (task, run, feature)
    r=X-X.mean(1,keepdims=True);u=r.std((0,1))>1e-9;r=r[...,u];C=np.einsum('trf,trg->fg',r,r)/(r.shape[0]*(r.shape[1]-1));m=r.mean(0);return np.einsum('rf,fg,rg->r',m,np.linalg.pinv(C),m)*r.shape[0]
def shuffle(X):
    o=np.argsort(rng.random(X.shape[:2]),1);return np.take_along_axis(X,o.reshape(o.shape+(1,)*(X.ndim-2)),1)
for c in F:
    q=runs_of(c);X=F[c][:,q];X=X[~np.isnan(X).any((1,2))];s=spread(X);z=np.array([spread(shuffle(X)) for _ in range(NP)]);y=O[c];v=lambda y:y.sum(0).var(ddof=1);vz=[v(shuffle(y)) for _ in range(NP)]
    mx=z.max(1);R['batches'][c]=dict(runs=len(q),p_trace=float((1+(z.sum(1)>=s.sum()).sum())/(NP+1)),odd=[int(q[i]) for i in range(len(q)) if (1+(mx>=s[i]).sum())/(NP+1)<.01],p_outcome=float((1+(np.array(vz)>=v(y)).sum())/(NP+1)),variance_ratio=float(v(y)/np.mean(vz)),passes=[int(x) for x in y.sum(0)])
# whole runs are the unit: permute run labels between the two versions
def whole(A,B,full=False):
    X=np.concatenate([A,B],1);X=X[~np.isnan(X).any((1,2))];k=A.shape[1];n=X.shape[1];r=X-X.mean(1,keepdims=True);sd=r.std((0,1));r=r[...,sd>1e-9]/sd[sd>1e-9];m=r.mean(0);C=np.atleast_2d(np.cov(r.reshape(-1,r.shape[2]).T));P=np.linalg.pinv(C)
    f=lambda g:(lambda d:d@P@d)(m[list(g)].mean(0)-m[[i for i in range(n) if i not in g]].mean(0));s=f(range(k));L=list(itertools.combinations(range(n),k)) if n<=10 else [tuple(rng.permutation(n)[:k]) for _ in range(NP)]
    w=np.array([f(g) for g in L]);return float((w>=s-1e-12).mean() if n<=10 else (1+(w>=s-1e-12).sum())/(NP+1))
nano=[c for c in F if c.startswith('nano')];odd={c:R['batches'][c]['odd'] for c in nano}
for c in nano:
    a=[];b=[];good=[r for r in range(10) if r not in odd[c]]
    for _ in range(100):
        q=rng.permutation(10);a.append(whole(F[c][:,q[:5]],F[c][:,q[5:]])<.05)
        g=rng.permutation(good)[:8];b.append(G.trace_paired(F[c][:,g[:4]],F[c][:,g[4:]])[1]<.05)
    q8=[];
    for _ in range(100):
        g=rng.permutation(10)[:8];q8.append(G.trace_paired(F[c][:,g[:4]],F[c][:,g[4:]])[1]<.05)
    R['unchanged_whole_run'][c]=dict(whole_run_test=float(np.mean(a)),task_test_4v4=float(np.mean(q8)),task_test_4v4_without_odd=float(np.mean(b)),odd=odd[c])
for a in nano:
    for b in nano:
        if a!=b and a.split('temp0')[0].rstrip('_-')==b.split('temp0')[0].rstrip('_-') and 'temp0' in b:
            ga=[r for r in range(10) if r not in odd[a]];gb=[r for r in range(10) if r not in odd[b]];w5=[whole(F[a][:,rng.permutation(10)[:5]],F[b][:,rng.permutation(10)[:5]])<.05 for _ in range(60)]
            t=[G.trace_paired(F[a][:,rng.permutation(ga)[:5]],F[b][:,rng.permutation(gb)[:5]])[1]<.05 for _ in range(100)]
            R['whole_run_test'].append(dict(a=a,b=b,drop=float(O[a].mean()-O[b].mean()),p_all_runs=whole(F[a],F[b]),alarm_5v5=float(np.mean(w5)),task_test_5v5_without_odd=float(np.mean(t)),p_without_odd=whole(F[a][:,ga],F[b][:,gb])))
json.dump(R,open('results/rq5.json','w'),indent=1)
for k,v in R['batches'].items():print(k,v)
for k,v in R['unchanged_whole_run'].items():print(k,v)
for v in R['whole_run_test']:print(v)
