"""Coding: shared effects inside a run, and order of the complete runs (REVISION_PLAN_2, 6). Outcomes for all 12 settings, traces for nano-agent."""
import json,numpy as np,gates as G
from common import holm
rng=np.random.default_rng(901);ids,O,F=G.coding();R={}
for c in O:
    o={};y=O[c].sum(0);t=np.arange(10)-4.5;pm=np.array([rng.permutation(10) for _ in range(9999)]);s=abs(t@y);o['p_order_outcome']=float((1+(abs(y[pm]@t)>=s-1e-9).sum())/10000);o['passes']=[int(x) for x in y]
    sh=lambda:np.take_along_axis(O[c],np.argsort(rng.random(O[c].shape),1),1).sum(0).var(ddof=1);v=np.array([sh() for _ in range(999)]);o['p_shared_outcome']=float((1+(v>=y.var(ddof=1)-1e-9).sum())/1000)
    if c.startswith('nano'):
        X=F[c];X=X[~np.isnan(X).any((1,2))];r=X-X.mean(1,keepdims=True);sd=r.std((0,1));r=r[...,sd>1e-9]/sd[sd>1e-9];m=r.mean(0);C=np.linalg.pinv(np.einsum('trf,trg->fg',r,r)/(r.shape[0]*9));q=lambda w:np.einsum('...f,fg,...g->...',w,C,w);d=q(t@m);z=q(np.einsum('r,nrf->nf',t,m[pm]));o['p_order_trace']=float((1+(z>=d-1e-12).sum())/10000)
        l=lambda m:np.einsum('...rf,fg,...rg->...',m[...,1:,:],C,m[...,:-1,:]);o['p_neighbours_trace']=float((1+(l(m[pm])>=l(m)-1e-12).sum())/10000)
    R[c]=o
for k in ('p_order_outcome','p_order_trace','p_neighbours_trace','p_shared_outcome'):
    n=[c for c in R if k in R[c]];h=holm(np.array([R[c][k] for c in n]));print(k,{c[-45:]:(R[c][k],bool(x)) for c,x in zip(n,h)})
json.dump(R,open('results/rv2_runs.json','w'),indent=1)
