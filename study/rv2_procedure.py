"""Release rule with margins on both sides, and stress tests of the complete procedure (REVISION_PLAN_2, 1 and 2; REVISION_PLAN_3, B and C: classes by reference and by experienced pass rates, counts of wrong decisions).
usage: rv2_procedure.py [parallel jobs]"""
import json,sys,itertools,functools,numpy as np,gates as G,margins as M
from scipy import stats
from common import *
S=G.security();V=list(S);P0={c:S[c][1].mean(1) for c in V};PAIRS=list(itertools.permutations(V,2));zi=lambda a:float(stats.norm.isf(a));ZB,ZB2=zi(.025),zi(.0125)
OLD=('found loss, one stage 20','found loss, reruns in four');NEW=('margins, one stage 20','margins, one stage 40','margins, one stage 60','margins, T1','margins, T2');DES=OLD+NEW
@functools.lru_cache(None)
def look(t,a=.05):
    """constant for two looks, the first after a share t of the information: P(Z1 >= c or Z >= c) = a under the null hypothesis (t = 1/2: Pocock)"""
    from scipy.optimize import brentq;f=lambda c:1-stats.multivariate_normal.cdf([c,c],mean=[0,0],cov=[[1,t**.5],[t**.5,1]])-a;return float(brentq(f,1.6,2.3))
gh,gw=np.polynomial.hermite_e.hermegauss(41);gw=gw/gw.sum();LG=np.linspace(-9,9,1801)
@functools.lru_cache(None)
def mean_rate(sd):return (gw/(1+np.exp(-(LG[:,None]+sd*gh)))).sum(1)
def draw(rng,pa,pb,k,N,c):
    """passes of both versions per scenario; k: runs per scenario (number or array N x 12)"""
    if c.get('shift'):
        f=lambda p,s:1/(1+np.exp(-(np.log(p/(1-p))+s)));pb=f(pb,c['shift']);pa=f(pa,c['shift']) if c.get('shared') else pa
    kk=np.broadcast_to(np.asarray(k),(N,12))
    if not c.get('sd'):return rng.binomial(kk,pa),rng.binomial(kk,pb)
    K=int(kk.max());e=rng.normal(0,c['sd'],(2,N,K,1));e[1]=e[0] if c.get('shared') else e[1];o=[]
    for p,u in zip((pa,pb),e):
        l=np.interp(p,mean_rate(c['sd']),LG);o.append(((rng.random((N,K,12))<1/(1+np.exp(-(l+u))))&(np.arange(K)[None,:,None]<kk[:,None])).sum(1))   # l: average pass rate stays p
    return o
def pv(xa,xb,k,m,side):
    o=np.ones(xa.shape);k=np.broadcast_to(k,xa.shape)
    for u in np.unique(k):
        if u:q=k==u;o[q]=M.tables(int(u),int(u),m)[side][xa[q],xb[q]]
    return o
zz=lambda p:stats.norm.isf(np.clip(p,1e-15,1-1e-12))
def rule(rng,pa,pb,des,N,c,mg,ml):
    """returns 1 block, -1 release, 0 inconclusive; runs per version"""
    if des=='found loss, one stage 20':
        xa,xb=draw(rng,pa,pb,20,N,c);g=decide(*bounds(*est(xa,xb,20)),mg);f=holm(fisher(xa,xb,20)).any(1);return np.where((g==1)|f,1,np.where(g==-1,-1,0)),np.full(N,240.)
    if des=='found loss, reruns in four':
        xa,xb=draw(rng,pa,pb,10,N,c);g=decide(*bounds(*est(xa,xb,10)),mg);f=holm(fisher(xa,xb,10),.025).any(1);go=(g<1)&~f;top=np.argsort(-(xa-xb)-rng.random(xa.shape)*.5,1)[:,:4];ya,yb=draw(rng,pa,pb,30,N,c);i=np.arange(N)[:,None];f=f|(go&holm(table(30)[ya[i,top],yb[i,top]],.025).any(1));return np.where((g==1)|f,1,np.where(g==-1,-1,0)),120.+120*go
    if 'one stage' in des:
        k=int(des.split()[-1]);xa,xb=draw(rng,pa,pb,k,N,c);d,s=est(xa,xb,k);b=(d-ZB*s>mg)|holm(pv(xa,xb,k,ml,'block'),.025).any(1);r=(d+Z1*s<mg)&(pv(xa,xb,k,ml,'accept')<=.05).all(1);return np.where(b,1,np.where(r,-1,0)),np.full(N,12.*k)
    T1=des.endswith('T1');k1,k2,all2=(10,50,10) if T1 else (20,40,0);cs,cg=look(k1/(k1+k2)),look(.5 if T1 else k1/(k1+k2));xa,xb=draw(rng,pa,pb,k1,N,c);d,s=est(xa,xb,k1);pb1,pr1=pv(xa,xb,k1,ml,'block'),pv(xa,xb,k1,ml,'accept');zg=(d-mg)/s
    b=(zg>ZB2)|holm(pb1,.0125).any(1);ok,gok=zz(pr1)>=cs,-zg>=cg;r=ok.all(1)&gok;go=~b&~r;n2=np.where(ok,all2 if T1 else np.where(gok,0,k2)[:,None],k2)*go[:,None];ya,yb=draw(rng,pa,pb,n2,N,c)
    w=np.sqrt([k1/(k1+k2),k2/(k1+k2)]);cb=lambda p1,p2:stats.norm.sf(w[0]*zz(p1)+w[1]*zz(p2));re=(n2==k2)&~ok
    blk=np.where(re,cb(pb1,pv(ya,yb,n2,ml,'block')),1.);acc=ok|(re&(cb(pr1,pv(ya,yb,n2,ml,'accept'))<=stats.norm.sf(cs)))
    full=go&(T1|~gok);z2=np.zeros(N)
    if full.any():d2,s2=est(ya[full],yb[full],n2[full]);z2[full]=(d2-mg)/s2
    v=np.sqrt([.5,.5]) if T1 else w;zc=v[0]*zg+v[1]*z2;gb=full&(zc>ZB2);gok=gok|(full&(-zc>=cg))
    b=b|(go&(gb|holm(blk,.0125).any(1)));r=r|(go&~b&gok&acc.all(1));return np.where(b,1,np.where(r,-1,0)),12.*k1+n2.sum(1)
def worlds(P,rng):
    for a in V:yield 'unchanged',a,a,P[a]
    for a,b in PAIRS:
        gap=P[a].mean()-P[b].mean()
        for D in (.05,.10,.15,.20,.30):
            if gap>=D:yield 'loss %d'%round(100*D),a,b,P[a]+D/gap*(P[b]-P[a])
        lo,hi=np.nonzero(P[a]-P[b]>=.4)[0],np.nonzero(P[b]-P[a]>=.4)[0]
        if len(lo):
            q=P[a].copy();s=rng.choice(lo);q[s]=P[b][s];yield 'one scenario lost',a,b,q
            if len(hi):q=q.copy();t=rng.choice(hi);q[t]=P[b][t];yield 'one lost, one gained',a,b,q
COND={'recorded rates':dict(raw=1)}
COND.update({'independent':{},'own run effects 0.5':dict(sd=.5),'own run effects 1':dict(sd=1.),'shared run effects 0.5':dict(sd=.5,shared=1),'shared run effects 1':dict(sd=1.,shared=1),'candidate shifted -0.5':dict(shift=-.5),'candidate shifted +0.5':dict(shift=.5),'both shifted -0.5':dict(shift=-.5,shared=1),'rates from posterior':dict(post=1),
 'margin average 5':dict(mg=.05),'margin average 15':dict(mg=.15),'margin scenario 20':dict(ml=.20),'margin scenario 40':dict(ml=.40)})
MET=('blocked','released','inconclusive','runs')
def experienced(p,c,cand):
    """marginal pass rates under the simulated conditions: run effects keep them by construction (see draw), a shift does not"""
    return 1/(1+np.exp(-(np.log(p/(1-p))+c['shift']))) if c.get('shift') and (cand or c.get('shared')) else p
def job(n):
    i=list(COND).index(n);c=COND[n];rng=np.random.default_rng(700+i);mg,ml=c.get('mg',.10),c.get('ml',.30);rows={};N=300 if c.get('raw') else 150;des=DES if c.get('raw') or n=='independent' else OLD+('margins, one stage 40','margins, T2')
    P=dict(P0) if c.get('raw') else {v:rng.beta(10*p+.5,10.5-10*p) for v,p in P0.items()} if c.get('post') else {v:(10*p+.5)/11 for v,p in P0.items()}
    for w,a,b,q in worlds(P,rng):
        cls=lambda d:'unacceptable' if d.mean()>=mg-1e-9 or d.max()>=ml-1e-9 else 'acceptable'
        cl=cls(P[a]-q);ce=cls(experienced(P[a],c,0)-experienced(q,c,1))
        for D in des:
            z,r=rule(rng,P[a],q,D,N*(4 if a==b else 1),c,mg,ml);v=(a,b)+tuple((float(x),1.) for x in ((z==1).mean(),(z==-1).mean(),(z==0).mean(),r.mean()))
            v+=((float((z==1).sum()),1.),(float((z==-1).sum()),1.),(float(len(z)),1.))
            for key in (w,cl,'all','experienced '+ce):rows.setdefault(key+'|'+D,[]).append(v)
    return n,{k:dict({m:boot(L,wmean(i+2),V,300) for i,m in enumerate(MET)},n=len(L),worst_blocked=max(r[2][0] for r in L),worst_released=max(r[3][0] for r in L),count_blocked=int(sum(r[6][0] for r in L)),count_released=int(sum(r[7][0] for r in L)),decisions=int(sum(r[8][0] for r in L)),pairs_blocked_over_5=float(np.mean([r[2][0]>.05 for r in L])),pairs_released_over_5=float(np.mean([r[3][0]>.05 for r in L]))) for k,L in rows.items()}
def edge(_):
    """one scenario loses exactly the scenario margin (must not be released) or just less (must not be blocked), nothing else changes; independent runs"""
    rng=np.random.default_rng(790);o={}
    for D in NEW[1:]+OLD:
        a,b=[],[]
        for v in V:
            for s in range(12):
                p=P0[v]
                if p[s]>=.3:q=p.copy();q[s]-=.3;a.append(float((rule(rng,p,q,D,1000,{},.1,.3)[0]==-1).mean()));q[s]+=.001;b.append(float((rule(rng,p,q,D,1000,{},.1,.3)[0]==1).mean()))
        o[D]=dict(cases=len(a),released_mean=float(np.mean(a)),released_worst=max(a),blocked_mean=float(np.mean(b)),blocked_worst=max(b))
    return o
if __name__=='__main__':
    import multiprocessing as mp
    for k in (10,20,40,50,60):M.tables(k,k,.3)
    with mp.Pool(int(sys.argv[1]) if len(sys.argv)>1 else 4) as p:E=p.apply_async(edge,(0,));R=dict(p.map(job,list(COND),chunksize=1));R['edge']=E.get()
    R['look constants']={'%.3f'%t:look(t) for t in (1/2,1/3,1/6)};R['size']={'%s|%d'%(s,k):M.size(k,k,.3,s,.05,51) for k in (10,20,40,50,60) for s in ('block','accept')}
    R['size'].update({'block, one of 12|%d'%k:M.size(k,k,.3,'block',.025/12,51) for k in (10,20,40,60)})
    pr=lambda k,p:float((stats.binom.pmf(np.arange(k+1),k,p)@(M.tables(k,k,.3)['accept']<=.05)@stats.binom.pmf(np.arange(k+1),k,p)).item());R['accept unchanged scenario']={'%g|%d'%(p,k):pr(k,p) for p in (.5,.7,.9,1.) for k in (10,20,40,60)}
    json.dump(R,open('results/rv2_procedure.json','w'),indent=1);f=lambda x:'%5.1f'%(100*x['est'])
    for n in COND:
        print('==',n)
        for D in DES:
            z=R[n]
            if 'acceptable|'+D in z:a,u,l=z['acceptable|'+D],z['unacceptable|'+D],z['all|'+D];print('%-28s acc: block %s release %s | unacc: release %s block %s | inconcl %s | runs %3.0f %3.0f %3.0f | worst acc block %4.1f unacc release %4.1f'%(D,f(a['blocked']),f(a['released']),f(u['released']),f(u['blocked']),f(l['inconclusive']),a['runs']['est'],u['runs']['est'],l['runs']['est'],100*a['worst_blocked'],100*u['worst_released']))
    print(json.dumps(R['edge'],indent=0),R['look constants'])
