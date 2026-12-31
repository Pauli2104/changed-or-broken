"""How far do the power results depend on the assumptions? Scenario tests under three corrections (REVISION_PLAN 6 and 7)."""
import json,itertools,numpy as np,gates as G
from scipy import stats
from common import *
rng=np.random.default_rng(102);R={};Q=G.scalars();P=[Q[g][2].mean(1) for g in range(1,7)];X50=[Q[g][2].sum(1) for g in range(1,7)];KS=(5,10,15,20,25,30,40,50,60,80,100,150,200,300)
ref=[(a,b) for a,b in itertools.permutations(range(6),2) if P[a].mean()-P[b].mean()>=.10]
def scaled(pa,pb,D):return pa+D/(pa.mean()-pb.mean())*(pb-pa)
def sim(cases,k,N,z=Z1,sig=0,rule='zero',m=.10):
    r=[]
    for pa,pb in cases:
        if sig:  # one shared shift per run index and version, on the logit scale; average rates are kept by matching
            def f(p):
                u=rng.normal(0,sig,(N,k,1));l=np.log(np.clip(p,.002,.998)/(1-np.clip(p,.002,.998)))*np.sqrt(1+.346*sig**2);return (rng.random((N,k,len(p)))<1/(1+np.exp(-l-u))).sum(1)
            xa,xb=f(pa),f(pb)
        else:xa,xb=rng.binomial(k,pa,(N,len(pa))),rng.binomial(k,pb,(N,len(pb)))
        if rule=='zero':r.append(np.mean(G.cmh_z(xa,xb,k)>z))
        else:
            d,s=est(xa,xb,k);r.append([np.mean(d-z*s>m),np.mean(d+z*s<m)])
    return np.mean(r,0)
def curve(name,cases,N=1500,**a):
    c={}
    for k in KS:
        c[k]=float(sim(cases,k,N,**a))
        if c[k]>=.8 and k>=30:break
    ks=sorted(c);h=next((k for k in ks if c[k]>=.8),None);i=ks.index(h) if h else None
    k80=None if h is None else h if i==0 else ks[i-1]+(h-ks[i-1])*(.8-c[ks[i-1]])/(c[h]-c[ks[i-1]])
    R.setdefault('power',{})[name]=dict(power30=c[30],runs80=k80 and float(k80),curve=c,mc_se=float(np.sqrt(.25/(N*len(cases)))))
base=[(P[a],scaled(P[a],P[b],.10)) for a,b in ref]
curve('reference',base,3000)
for D in (.05,.15,.20):curve('loss %d'%round(100*D),[(P[a],scaled(P[a],P[b],D)) for a,b in itertools.permutations(range(6),2) if P[a].mean()-P[b].mean()>=D])
for p in (.3,.5,.7,.9):curve('baseline %g'%p,[(np.full(10,p),np.full(10,p-.10))],4000)
for S in (5,10,20,40):curve('scenarios %d'%S,[(np.full(S,.6),np.full(S,.5))],4000)
def conc(p,m):  # the whole 10-point loss in m scenarios
    q=p.copy();o=np.argsort(-p)[:m];q[o]-=1./m;return q
two=[p for p in P if np.sort(p)[-2]>=.5]
curve('spread evenly',[(p,p-.10) for p in [np.clip(p,.10,1) for p in P]]);curve('in two scenarios',[(p,conc(p,2)) for p in two]);one=[p for p in P if p.max()>=.999];R['concentrated']=dict(two=len(two),one=len(one))
if one:curve('in one scenario',[(p,conc(p,1)) for p in one])
for s in (.25,.5,1.):curve('dependence %g'%s,base,300,sig=s);R.setdefault('false_alarm_dependent',{})[s]=float(sim([(p,p) for p in P],30,1500,sig=s))
R['false_alarm_dependent'][0]=float(sim([(p,p) for p in P],30,3000))
for al in (.01,.10):curve('level %g'%al,base,z=stats.norm.isf(al))
w=[]
for _ in range(400):
    a,b=ref[rng.integers(len(ref))];pa,pb=rng.beta(X50[a]+.5,50.5-X50[a]),rng.beta(X50[b]+.5,50.5-X50[b])
    if pa.mean()-pb.mean()>=.05:w.append(float(sim([(pa,np.clip(scaled(pa,pb,.10),0,1))],30,300)))
R['posterior']=dict(mean=float(np.mean(w)),lo=float(np.percentile(w,2.5)),hi=float(np.percentile(w,97.5)),n=len(w))
R['by_pair']={'%d-%d'%(a,b):float(sim([(P[a],scaled(P[a],P[b],.10))],30,4000)) for a,b in ref}
# release rule: how often is a regression beyond the margin, or a pass, established
allv=[c[1].mean(1) for c in G.security().values()];R['release']={}
for D in (0,.05,.10,.15,.20,.25,.30):
    use=[(p,p) for p in P+allv] if D==0 else [(L[a],scaled(L[a],L[b],D)) for L in (P,allv) for a,b in itertools.permutations(range(len(L)),2) if L[a].mean()-L[b].mean()>=D]
    for k in (5,10,20,30,50):v=sim(use,k,600,rule='margin');R['release']['%g|%d'%(100*D,k)]=dict(regression=float(v[0]),passed=float(v[1]),pairs=len(use))
# scenario tests
def methods(xa,xb,k):
    p=fisher(xa,xb,k);g=G.cmh_z(xa,xb,k);return {'BH':bh(p),'Holm':holm(p),'global first, then Holm':holm(p)&(g>Z1)[...,None],'split level':holm(p,.025)}
R['scenario']={}
for k in (20,30,50):
    o={m:dict(null=[],mixed=[],power30=[],power30_hidden=[]) for m in ('BH','Holm','global first, then Holm','split level')}
    for p in P:
        N=3000;xa,xb=rng.binomial(k,p,(N,10)),rng.binomial(k,p,(N,10))
        for m,r in methods(xa,xb,k).items():o[m]['null'].append(r.any(1).mean())
        for lose,key in ((.5,'mixed'),(.3,'power30'),(.3,'power30_hidden')):
            for s in np.nonzero(p>=lose)[0]:
                q=p.copy();q[s]-=lose
                if key=='mixed':  # three scenarios really lose 50 points; is an unaffected one flagged?
                    z=np.nonzero(p>=.5)[0];z=z[:3];q=p.copy();q[z]-=.5;s_=z
                if key=='power30_hidden':q=np.where(np.arange(10)==s,q,np.minimum(1,p+.3/9+.02))
                xa,xb=rng.binomial(k,p,(1000,10)),rng.binomial(k,q,(1000,10))
                for m,r in methods(xa,xb,k).items():
                    o[m][key].append(np.delete(r,s_,1).any(1).mean() if key=='mixed' else r[:,s].mean())
                if key=='mixed':break
    R['scenario'][k]={m:{a:float(np.mean(b)) for a,b in v.items()}|dict(null_worst=float(max(v['null']))) for m,v in o.items()}
obs=[]
for i,j in itertools.permutations(range(6),2):
    xa,xb=X50[i].astype(int),X50[j].astype(int)
    if xa.mean()<=xb.mean():
        h=np.stack([stats.hypergeom.rvs(100,xa+xb,50,random_state=rng) for _ in range(2000)]);n=methods(h,xa+xb-h,50);r=methods(xa[None],xb[None],50)
        obs.append(dict(a=Q[i+1][0]['condition'],b=Q[j+1][0]['condition'],gain=float((xb-xa).mean()/50),**{m:dict(worse={Q[i+1][1][s]:float((xb[s]-xa[s])/50) for s in np.nonzero(v[0])[0]},null=float(n[m].any(1).mean())) for m,v in r.items()}))
R['hidden']=obs;R['hidden_summary']={m:dict(comparisons=len(obs),found=sum(bool(o[m]['worse']) for o in obs),by_chance=sum(o[m]['null'] for o in obs),losses=sorted(round(x,2) for o in obs for x in o[m]['worse'].values())) for m in ('BH','Holm','global first, then Holm','split level')}
json.dump(R,open('results/rv_power.json','w'),indent=1)
for k,v in R['power'].items():print('%-20s power at 30: %.3f  runs for 80%%: %s'%(k,v['power30'],v['runs80'] and round(v['runs80'],1)))
for k in ('concentrated','false_alarm_dependent','posterior','by_pair','hidden_summary'):print(k,R[k])
for k,v in R['release'].items():print('release',k,v)
for k,v in R['scenario'].items():print(k,json.dumps(v))
