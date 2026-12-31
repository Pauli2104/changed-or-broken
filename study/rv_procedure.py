"""Release rule with one margin, and the complete procedure from start to end (REVISION_PLAN 1 and 2)."""
import json,itertools,numpy as np,gates as G
from common import *
rng=np.random.default_rng(101);R={};S=G.security();V=list(S);P={c:S[c][1].mean(1) for c in V};X={c:S[c][0] for c in V};Y={c:S[c][1] for c in V};PM,PL=.10,.30
def unb(xa,xb,k):   # unbiased variance, for many tasks and few runs
    f=lambda x:(x/k)*(1-x/k)/(k-1);return ((xa-xb)/k).mean(-1),np.sqrt((f(xa)+f(xb)).sum(-1))/xa.shape[-1]
def bins(p,k,N):return rng.binomial(k,np.broadcast_to(p,(N,len(p))))
# ---- coverage of the bounds when the true loss equals the margin
def coverage(P,pairs,m,ks,N,e):
    o={}
    for k in ks:
        r=[]
        for a,b in pairs:
            l=m/(P[a].mean()-P[b].mean());q=P[a]+l*(P[b]-P[a]);d,s=e(bins(P[a],k,N),bins(q,k,N),k);L,U=bounds(d,s);r.append([np.mean(L>m),np.mean(U<m)])
        o[k]=dict(false_regression=float(np.mean(r,0)[0]),false_pass=float(np.mean(r,0)[1]),worst=[float(x) for x in np.max(r,0)],pairs=len(r))
    return o
far=lambda P,m,L:[(a,b) for a,b in L if P[a].mean()-P[b].mean()>=m]
allp=list(itertools.permutations(V,2));R['coverage_security']=coverage(P,far(P,PM,allp),PM,(5,10,20,30),2000,est)
ids,O,_=G.coding(False);C={c:v.mean(1) for c,v in O.items()};cp=[(a,b) for a,b in itertools.permutations(C,2) if a[:3]==b[:3]]
R['coverage_coding']=coverage(C,far(C,.03,cp),.03,(2,3,5,10),2000,unb)
# ---- worlds
def worlds():
    for a in V:yield 'unchanged',a,a,P[a]
    for a,b in allp:
        gap=P[a].mean()-P[b].mean()
        for D in (.05,.10,.15,.20,.30):
            if gap>=D:yield 'loss %d'%round(100*D),a,b,P[a]+D/gap*(P[b]-P[a])
        lo,hi=np.nonzero(P[a]-P[b]>=.4)[0],np.nonzero(P[b]-P[a]>=.4)[0]
        if len(lo):
            q=P[a].copy();s=rng.choice(lo);q[s]=P[b][s];yield 'one scenario lost',a,b,q
            if len(hi):q=q.copy();t=rng.choice(hi);q[t]=P[b][t];yield 'one lost, one gained',a,b,q
def local(p,q=.05):return holm(p,q)
def procedure(pa,pb,design,N):
    """returns decision (1 block, -1 release, 0 inconclusive), runs per version, scenarios flagged, blocked by the global rule"""
    S_=len(pa);late=design.endswith(', no early release');design=design.replace(', no early release','')   # late: added after the planned designs had been seen
    if design=='one stage':
        xa,xb=bins(pa,20,N),bins(pb,20,N);g=decide(*bounds(*est(xa,xb,20)),PM);f=local(fisher(xa,xb,20));runs=np.full(N,20.*S_)
    else:
        xa,xb=bins(pa,10,N),bins(pb,10,N);d1,s1=est(xa,xb,10);tgt=design=='reruns in 4 only';g=decide(*bounds(d1,s1,Z1 if tgt else Z2),PM);f=local(fisher(xa,xb,10),.025);go=((g<1) if late else (g==0))&~f.any(1);runs=np.where(go,20.,10.)*S_
        if design=='reruns in all':
            ya,yb=bins(pa,10,N),bins(pb,10,N);d,s=combine(d1,s1,*est(ya,yb,10));g2=decide(*bounds(d,s,Z2),PM);f2=local(fisher(xa+ya,xb+yb,20),.025)
        else:
            K=5 if design=='reruns split' else 0;k=30 if tgt else 20;top=np.argsort(-(xa-xb)-rng.random(xa.shape)*.5,1)[:,:4];ya,yb=bins(pa,k,N),bins(pb,k,N);i=np.arange(N)[:,None];f2=np.zeros(f.shape,bool);f2[i,top]=local(table(k)[ya[i,top],yb[i,top]],.025);g2=g
            if K:
                n=np.full(xa.shape,K);n[i,top]=k;za,zb=bins(pa,K,N),bins(pb,K,N);za[i,top]=ya[i,top];zb[i,top]=yb[i,top];d,s=combine(d1,s1,*est(za,zb,n));g2=decide(*bounds(d,s,Z2),PM)
        g=np.where(go,g2,g);f=np.where(go[:,None],f2,f)
    blk=(g==1)|f.any(1);return np.where(blk,1,np.where(g==-1,-1,0)),runs,f,g==1
DES=('one stage','reruns in all','reruns split','reruns in 4 only','reruns split, no early release','reruns in 4 only, no early release');rows={};cls={}
for w,a,b,q in worlds():
    D,T=float((P[a]-q).mean()),float((P[a]-q).max());bad=D>=PM-1e-9 or T>=PL-1e-9;hit=P[a]-q>=PL-1e-9;N=1000 if a==b else 300
    for d in DES:
        z,n,f,g=procedure(P[a],q,d,N);v=[(z==1).mean(),(z==-1).mean(),(z==0).mean(),n.mean(),f[:,hit].mean() if hit.any() else np.nan,g.mean(),f.any(1).mean(),f[:,P[a]-q<=1e-9].any(1).mean()]
        rows.setdefault((w,d),[]).append((a,b)+tuple((float(x),1.) if x==x else (0.,0.) for x in v));cls.setdefault((d,'unacceptable' if bad else 'acceptable'),[]).append((a,b)+tuple((float(x),1.) if x==x else (0.,0.) for x in v))
    # simple rules on one stage of 20
    xa,xb=bins(P[a],20,N),bins(q,20,N);sc=(xa-xb).mean(1)/20
    for d,v in (('score',(sc>1e-9).mean()),('score with tolerance',(sc>=.05-1e-9).mean()),('test against zero',(G.cmh_z(xa,xb,20)>Z1).mean())):
        r=(a,b,(float(v),1.),(1-float(v),1.),(0.,1.),(240.,1.))+((0.,0.),)*4;rows.setdefault((w,d),[]).append(r);cls.setdefault((d,'unacceptable' if bad else 'acceptable'),[]).append(r)
    rows.setdefault((w,'truth'),[]).append((a,b,(D,1.),(T,1.),(float(bad),1.)))
M=('blocked','released','inconclusive','runs','found','blocked_global','any_scenario_flagged','wrong_scenario_flagged')
def pack(L):return dict({m:boot(L,wmean(i+2),V,300) for i,m in enumerate(M) if any(r[i+2][1] for r in L)},n=len(L))
R['worlds']={'%s|%s'%k:pack(L) for k,L in rows.items() if k[1]!='truth'};R['truth']={k[0]:dict(global_loss=[float(np.min([r[2][0] for r in L])),float(np.mean([r[2][0] for r in L])),float(np.max([r[2][0] for r in L]))],local_loss=float(np.mean([r[3][0] for r in L])),unacceptable=float(np.mean([r[4][0] for r in L])),n=len(L)) for k,L in rows.items() if k[1]=='truth'}
R['classes']={'%s|%s'%k:pack(L) for k,L in cls.items()}
# ---- behavior change with the same outcomes: the outcome rules are unaffected by design, the trace gate is not
s=np.arange(12)[:,None];tr={'unchanged':[],'behavior only':[]}
for a,b in allp:
    cand=[[np.nonzero(Y[b][i]==y)[0] for y in (0,1)] for i in range(12)]
    for w in tr:
        if w=='unchanged' and b!=V[0] and not (a==V[0] and b==V[1]):continue
        v=[]
        for _ in range(100 if w=='unchanged' else 10):
            i,j=rng.integers(0,10,(12,20)),rng.integers(0,10,(12,20));A,B=X[a][s,i],X[a][s,j].copy()
            if w!='unchanged':
                for q in range(12):
                    for y in (0,1):
                        h=Y[a][q,j[q]]==y
                        if len(cand[q][y]) and h.any():B[q,h]=X[b][q,rng.choice(cand[q][y],h.sum())]
            v.append(G.trace_within(A,B)[1]<.05)
        tr[w].append((a,a if w=='unchanged' else b,(float(np.mean(v)),1.)))
R['trace_gate']={k:boot(L,wmean(2),V,300) for k,L in tr.items()}
# ---- coding: the global question only
def coding(pa,pb,N,two):
    if not two:return decide(*bounds(*unb(bins(pa,5,N),bins(pb,5,N),5)),.03),np.full(N,5.)
    e1=unb(bins(pa,2,N),bins(pb,2,N),2);g=decide(*bounds(*e1,Z2),.03);g2=decide(*bounds(*combine(*e1,*unb(bins(pa,3,N),bins(pb,3,N),3)),Z2),.03);return np.where(g==0,g2,g),np.where(g==0,5.,2.)
cr={}
for D in (0,.01,.02,.03,.05,.08):
    for a,b in ([(c,c) for c in C] if D==0 else far(C,D,cp)):
        q=C[a] if D==0 else C[a]+D/(C[a].mean()-C[b].mean())*(C[b]-C[a])
        for two in (0,1):
            z,n=coding(C[a],q,300,two);cr.setdefault('loss %g|%s'%(100*D,'2+3' if two else '5'),[]).append((a,b,(float((z==1).mean()),1.),(float((z==-1).mean()),1.),(float((z==0).mean()),1.),(float(n.mean()),1.)))
for c in O:   # recorded runs of an unchanged setting
    v={0:[],1:[]}
    for _ in range(200):
        q=rng.permutation(10);f=lambda i:O[c][:,q[i]].sum(1);one=int(decide(*bounds(*unb(f(range(5)),f(range(5,10)),5)),.03));e1=unb(f([0,1]),f([5,6]),2);g=int(decide(*bounds(*e1,Z2),.03));v[0].append((one,5))
        v[1].append((g,2) if g else (int(decide(*bounds(*combine(*e1,*unb(f([2,3,4]),f([7,8,9]),3)),Z2),.03)),5))
    for t in v:z=np.array(v[t]);cr.setdefault('recorded unchanged|%s'%('2+3' if t else '5'),[]).append((c,c)+tuple((float(x),1.) for x in ((z[:,0]==1).mean(),(z[:,0]==-1).mean(),(z[:,0]==0).mean(),z[:,1].mean())))
R['coding']={k:dict({m:boot(L,wmean(i+2),list(C),300) for i,m in enumerate(M[:4])},n=len(L),worst_blocked=max(r[2][0] for r in L)) for k,L in cr.items()}
json.dump(R,open('results/rv_procedure.json','w'),indent=1)
for k in ('coverage_security','coverage_coding'):print(k,R[k])
sh=lambda x:'%.1f [%.1f-%.1f]'%tuple(100*x[i] for i in ('est','lo','hi'))
for k,v in R['truth'].items():print(k,v)
for part in ('worlds','classes'):
    for k,v in R[part].items():print('%-44s n%-4d block %s rel %s inc %s runs %.0f found %s glob %.1f wrongscen %s'%(k,v['n'],sh(v['blocked']),sh(v['released']),sh(v['inconclusive']),v['runs']['est'],sh(v['found']) if 'found' in v else '-',100*v['blocked_global']['est'] if 'blocked_global' in v else -1,sh(v['wrong_scenario_flagged']) if 'wrong_scenario_flagged' in v else '-'))
print({k:sh(v) for k,v in R['trace_gate'].items()})
for k,v in R['coding'].items():print('%-26s n%-3d block %s rel %s inc %s runs %.2f'%(k,v['n'],sh(v['blocked']),sh(v['released']),sh(v['inconclusive']),v['runs']['est']))
