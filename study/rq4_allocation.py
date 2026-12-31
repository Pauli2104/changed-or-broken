"""RQ4: can traces choose where to spend extra runs? Two stages, combined with fixed weights."""
import json,sys,itertools,numpy as np,gates as G
rng=np.random.default_rng(44);R={};W=np.sqrt(.5)
def rank(p):return np.lexsort((rng.random(len(p)),-p))
def experiment(X,Y,pairs,sd,k1,top,extra,q,drop,N,paired):
    """candidate = version a, except q scenarios that take the runs of b. World 'busy': b's behaviour everywhere, matched on outcome"""
    o={};per={}
    for a,b in pairs:
        Pa,Pb=Y[a].mean(1),Y[b].mean(1);bad=np.nonzero(Pa-Pb>=drop)[0]
        if len(bad)<q:continue
        sc=G.anchored(X,Y,(a,b));S,n=Y[a].shape;s=np.arange(S)[:,None];cand=[[np.nonzero(Y[b][i]==y)[0] for y in (0,1)] for i in range(S)];has=np.array([[len(c[0])>0,len(c[1])>0] for c in cand]);pick=np.zeros((S,2,64),int)
        for i,c in enumerate(cand):
            for y in (0,1):
                if len(c[y]):pick[i,y]=rng.choice(c[y],64)
        def sample(k,reg,busy):
            i,j=rng.integers(0,n,(S,k)),rng.integers(0,n,(S,k));xa,ya,pa=X[a][s,i],Y[a][s,i],sc[a][s,i];xb,yb,pb=X[a][s,j].copy(),Y[a][s,j].copy(),sc[a][s,j].copy()
            if busy:
                y=yb.astype(int);m=has[s,y]&~reg[:,None];u=pick[s,y,rng.integers(0,64,j.shape)];xb[m]=X[b][s,u][m];pb[m]=sc[b][s,u][m]
            m=np.broadcast_to(reg[:,None],j.shape);u=rng.integers(0,n,j.shape);xb[m]=X[b][s,u][m];yb[m]=Y[b][s,u][m];pb[m]=sc[b][s,u][m];return xa,ya,pa,xb,yb,pb
        seen={k:len(v) for k,v in o.items()}
        for busy in (False,True):
            for changed in (False,True):
                for _ in range(N):
                    reg=np.zeros(S,bool)
                    if changed:reg[rng.choice(bad,q,replace=False)]=1
                    xa,ya,pa,xb,yb,pb=sample(k1,reg,busy);z1=G.cmh_z(ya.sum(1),yb.sum(1),k1);big=sample(extra,reg,busy);d=(ya-yb).mean(1);sh=np.nan_to_num(G.shift_per_scenario(xa,xb,sd[a]));an=np.nan_to_num(np.nanmean(pa,1)-np.nanmean(pb,1))
                    pr={'outcome':d,'trace shift':sh,'anchored trace':an,'outcome, then trace shift':d+1e-3*sh/(sh.max()+1e-9),'outcome, then anchored':d+1e-3*an,'known location':reg*1.}
                    for g,p in pr.items():
                        t=rank(p)[:top];z2=G.cmh_z(big[1][t].sum(1),big[4][t].sum(1),extra);o.setdefault((busy,changed,g),[]).append((W*z1+W*z2>1.645,reg[t].sum()/q if changed else 0))
                        if g=='outcome':  # the same runs, analysed as if the scenarios had not been chosen by their results
                            kk=np.full(S,k1);kk[t]+=extra;ca,cb=ya.sum(1),yb.sum(1);ca[t]+=big[1][t].sum(1);cb[t]+=big[4][t].sum(1);o.setdefault((busy,changed,'outcome, pooled without correction'),[]).append((G.cmh_z(ca,cb,kk)>1.645,0))
                    B=top*extra  # same budget spread evenly
                    if B>=S:
                        e=B//S;z2=G.cmh_z(big[1][:,:e].sum(1),big[4][:,:e].sum(1),e);one=G.cmh_z(ya.sum(1)+big[1][:,:e].sum(1),yb.sum(1)+big[4][:,:e].sum(1),k1+e)
                    else:
                        t=rng.permutation(S)[:B];z2=G.cmh_z(big[1][t,0],big[4][t,0],1)
                        kk=np.full(S,k1);kk[t]+=1;ca,cb=ya.sum(1),yb.sum(1);ca[t]+=big[1][t,0];cb[t]+=big[4][t,0];one=G.cmh_z(ca,cb,kk)
                    o.setdefault((busy,changed,'uniform'),[]).append((W*z1+W*z2>1.645,0));o.setdefault((busy,changed,'uniform, one stage'),[]).append((one>1.645,0))
        for k,v in o.items():per.setdefault(k,[]).append([a,b,float(np.mean([x[0] for x in v[seen.get(k,0):]]))])
    return {'%s|%s|%s'%('busy' if k[0] else 'quiet','changed' if k[1] else 'unchanged',k[2]):dict(alarm=float(np.mean([x[0] for x in v])),found=float(np.mean([x[1] for x in v])),n=len(v),by_pair=per[k]) for k,v in o.items()}
which=sys.argv[1];A=[int(x) for x in sys.argv[2:6]]  # q, top, extra, repetitions; a further word 'exact' uses exact stage p-values
EX=sys.argv[6:]==['exact']
if EX:
    import exact;G.cmh_z=exact.z
if which=='security':
    S=G.security();X={c:v[0] for c,v in S.items()};Y={c:v[1] for c,v in S.items()};sd={c:np.sqrt(X[c].var(1,ddof=1).mean(0)) for c in X}
    R=experiment(X,Y,list(itertools.permutations(X,2)),sd,3,A[1],A[2],A[0],.4,A[3],False)
else:
    ids,O,F=G.coding();L=[c for c in F if c.startswith('nano')];X={c:F[c] for c in L};Y={c:O[c] for c in L};sd={c:np.sqrt(np.nanmean(np.nanvar(X[c],1,ddof=1),0)) for c in L}
    R=experiment(X,Y,list(itertools.permutations(L,2)),sd,1,A[1],A[2],A[0],.5,A[3],True)
json.dump(R,open('results/%s_%s_q%d_top%d.json'%('rv2_exact' if EX else 'rq4',which,A[0],A[1]),'w'),indent=1)
for k,v in R.items():print('%-50s alarm %.3f  regressed scenarios found %.2f  n %d'%(k,v['alarm'],v['found'],v['n']))
