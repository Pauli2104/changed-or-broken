"""The release procedure on other suites (REVISION_PLAN_3, V5): 40 random suites of 12 tasks from each source, recorded pass rates as truth.
usage: rv3_suites.py [parallel jobs]"""
import csv,json,sys,itertools,numpy as np
def sources():
    import gates as G;_,O,_=G.coding(False);o={'coding (nano-agent)':{c:v.mean(1) for c,v in O.items() if c.startswith('nano')}};g={}
    for r in csv.DictReader(open('data/tau_trace_features.csv',encoding='utf-8')):
        if r['success']!='' and r['set'] in ('airline','retail','telecom'):g.setdefault(r['set'],{}).setdefault(r['cfg'],{}).setdefault(r['task'],[]).append(int(r['success']))
    for s,q in sorted(g.items()):
        T=sorted(t for t in set.intersection(*(set(x) for x in q.values())) if all(len(x[t])==4 for x in q.values()));o['customer service, '+s]={c:np.array([np.mean(x[t]) for t in T]) for c,x in sorted(q.items())}
    return o
DES=('margins, T2','found loss, reruns in four')
def job(a):
    import rv2_procedure as P;src,part=a;W=sources()[src];n=len(next(iter(W.values())));o={}
    for u in part:
        rng=np.random.default_rng([950,sorted(sources()).index(src),u]);ix=rng.permutation(n)[:12];P.V=list(W);P.PAIRS=list(itertools.permutations(P.V,2));q0={c:v[ix] for c,v in W.items()}
        for w,x,y,q in P.worlds(q0,rng):
            d=q0[x]-q;cl='unacceptable' if d.mean()>=.1-1e-9 or d.max()>=.3-1e-9 else 'acceptable'
            for D in DES:
                z,r=P.rule(rng,q0[x],q,D,100,{},.10,.30)
                for k in (cl,'all',w):o.setdefault(k+'|'+D,[]).append((u,(z==1).mean(),(z==-1).mean(),(z==0).mean(),r.mean()))
    return src,o
if __name__=='__main__':
    import multiprocessing as mp;J=[(s,list(range(i,40,5))) for s in sources() for i in range(5)];R={}
    with mp.Pool(int(sys.argv[1]) if len(sys.argv)>1 else 4) as p:
        for s,o in p.map(job,J,chunksize=1):
            for k,v in o.items():R.setdefault(s,{}).setdefault(k,[]).extend(v)
    def summ(v):
        a=np.array(v,float);U=np.unique(a[:,0]);rng=np.random.default_rng(9);m=np.array([a[a[:,0]==u][:,1:].sum(0) for u in U]);c=np.array([(a[:,0]==u).sum() for u in U]);b=[]
        for _ in range(500):h=rng.integers(0,len(U),len(U));b.append(m[h].sum(0)/c[h].sum())
        e=a[:,1:].mean(0);l,h=np.percentile(b,[2.5,97.5],axis=0);return dict({k:dict(est=float(e[i]),lo=float(l[i]),hi=float(h[i])) for i,k in enumerate(('blocked','released','inconclusive','runs'))},candidates=len(a),suites=len(U),worst_blocked=float(a[:,1].max()),worst_released=float(a[:,2].max()))
    R={s:{k:summ(v) for k,v in sorted(q.items())} for s,q in sorted(R.items())};json.dump(R,open('results/rv3_suites.json','w'),indent=1);f=lambda x:'%.1f [%.1f-%.1f]'%(100*x['est'],100*x['lo'],100*x['hi'])
    for s,q in R.items():
        for D in DES:a,u,l=q['acceptable|'+D],q['unacceptable|'+D],q['all|'+D];print('%-28s %-27s FB %s (worst %.0f) FR %s (worst %.0f) rel|acc %s block|unacc %s inc %s runs %.0f  n %d/%d'%(s,D,f(a['blocked']),100*a['worst_blocked'],f(u['released']),100*u['worst_released'],f(a['released']),f(u['blocked']),f(l['inconclusive']),l['runs']['est'],a['candidates'],u['candidates']))
