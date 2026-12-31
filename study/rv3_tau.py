"""Third domain, customer service (REVISION_PLAN_3, part D, V1 to V4, with its addendum for V3). Two runs per task and side; four versions."""
import csv,json,itertools,numpy as np,gates as G
from scipy import stats
from common import *
from tau_features import F as NAMES
def t2(d,Cv,m,df):
    p=len(d);t=m*d@np.linalg.pinv(np.atleast_2d(Cv))@d;return t,(-stats.f.logsf(t*(df-p+1)/(df*p),p,df-p+1)/np.log(10) if df>=p else 0.)
G._t2=t2;N05=-np.log10(.05);rng=np.random.default_rng(901);R={};SETS=('airline','retail','telecom');K=2;M=.05
g={}
for r in csv.DictReader(open('data/tau_trace_features.csv',encoding='utf-8')):g.setdefault((r['cfg'],r['set']),{}).setdefault(r['task'],{})[int(r['trial'])]=r
CF=sorted({c for c,_ in g});full=lambda q:len(q)==4 and all(x['success']!='' for x in q.values())
TASKS=[(s,t) for s in SETS for t in sorted(set.union(*(set(g[c,s]) for c in CF))) if all(full(g[c,s].get(t,{})) for c in CF)];R['tasks']={s:sum(a==s for a,_ in TASKS) for s in SETS};R['tasks left out']={s:len(set.union(*(set(g[c,s]) for c in CF)))-R['tasks'][s] for s in SETS}
use=[f for f in NAMES if all(r[f]!='' for q in g.values() for t in q.values() for r in t.values())];R['features']=use
fx=lambda q:[[np.log1p(float(q[j][f])) for f in use] for j in range(4)]
X={c:np.array([fx(g[c,s][t]) for s,t in TASKS]) for c in CF};Y={c:np.array([[float(g[c,s][t][j]['success']) for j in range(4)] for s,t in TASKS]) for c in CF};n=len(TASKS);sx=np.arange(n)[:,None]
R['pass rates']={c:dict(all=float(Y[c].mean()),**{s:float(Y[c][[a==s for a,_ in TASKS]].mean()) for s in SETS},trials=Y[c].mean(0).tolist(),mixed_tasks=float(((Y[c].mean(1)>0)&(Y[c].mean(1)<1)).mean())) for c in CF}
DET=['Stratified trace','Pooled trace','Anchored trace','Outcome']
def ev(xa,ya,sa,xb,yb,sb):
    t,l=G.trace_paired(xa,xb);p=G.trace_pooled(xa,xb)[1];an=G.score_z(sa,sb,True);z=float(G.cmh_z(ya.sum(1),yb.sum(1),K));return [t,p,an,z],[l>N05,p>N05,an>Z1,z>Z1]
cell=lambda c,i,sc:(X[c][sx,i],Y[c][sx,i],sc[c][sx,i]);same=lambda i:np.broadcast_to(np.array(i),(n,len(i)))
# ---- V1 and calibration
null={}
for c in CF:
    sc=G.anchored(X,Y,(c,c));w=[ev(*cell(c,same(u),sc),*cell(c,same([x for x in range(4) if x not in u]),sc)) for u in itertools.combinations(range(4),2)];q=[]
    for _ in range(200):
        i=np.argsort(rng.random((n,4)),1);q.append(ev(*cell(c,i[:,:2],sc),*cell(c,i[:,2:],sc)))
    null[c]={k:(np.array([x[0] for x in v]),np.array([x[1] for x in v],float)) for k,v in (('trials',w),('random',q))}
Q=np.array([np.maximum(*(np.quantile(null[c][k][0],.95,axis=0) for k in ('trials','random'))) for c in CF]);crit=Q.max(0);R['critical']=dict(zip(DET,crit.tolist()))
R['unchanged']={d:{k:dict(mean=float(np.mean([null[c][k][1][:,i].mean() for c in CF])),worst=float(max(null[c][k][1][:,i].mean() for c in CF)),calibrated=float(np.mean([(null[c][k][0][:,i]>crit[i]).mean() for c in CF]))) for k in ('trials','random')} for i,d in enumerate(DET)}
# ---- V2 preserved outcomes and loss; V3 matched arms
REP=30;need=round(M*n*K);same_,loss_,arm={},{},{};pairs=list(itertools.permutations(CF,2));tr=lambda:rng.permutation(4);R['donors missing']=0
def put(cd,b,D,sw,sc):
    B=cell(b,D,sc);o=[v.copy() for v in cd]
    for q in range(3):o[q][sw]=B[q][sw]
    return o
for a,b in pairs:
    sc=G.anchored(X,Y,(a,b));gap=Y[a].mean()-Y[b].mean()
    for lam in (.25,.5,1.):
        for _ in range(REP):
            i,j=same(tr()),same(tr());A=cell(a,i[:,:2],sc);cd=cell(a,i[:,2:],sc);s0=rng.random((n,K))<lam;D=j[:,:2];sw=s0&(Y[b][sx,D]==cd[1]);B=put(cd,b,D,sw,sc);assert (B[1]==cd[1]).all();same_.setdefault(lam,{}).setdefault((a,b),[]).append((*ev(*A,*B),sw.mean()))
            if gap>=M:loss_.setdefault(lam,{}).setdefault((a,b),[]).append((*ev(*A,*put(cd,b,D,s0,sc)),s0.mean()))
    got=[]
    for _ in range(400):
        if len(got)==REP:break
        i,j=same(tr()),same(tr());A=cell(a,i[:,:2],sc);cd=cell(a,i[:,2:],sc);D=j[:,:2];E=D.copy();sw=(rng.random((n,K))<.5)&(Y[b][sx,D]==cd[1]);can=np.zeros_like(sw)
        for r in range(n):
            fr=[x for x in rng.permutation(4) if Y[b][r,x]==0 and x not in set(D[r,sw[r]])]
            for q in rng.permutation(np.flatnonzero(sw[r]&(cd[1][r]==1))):
                if fr:E[r,q]=fr.pop();can[r,q]=True
        h=np.flatnonzero(can)
        if len(h)<need:continue
        m=np.zeros(sw.size,bool);m[rng.permutation(h)[:need]]=True;m=m.reshape(sw.shape);B1,B2=put(cd,b,D,sw,sc),put(cd,b,np.where(m,E,D),sw,sc);assert (B1[1]==cd[1]).all() and abs((cd[1]-B2[1]).sum()-need)<1e-9;got.append((ev(*A,*B1)[0],ev(*A,*B2)[0],sw.mean()))
    if len(got)==REP:arm[a,b]=got
    else:R['donors missing']+=1
def table_(Z,i,t):return [(a,b,(float(np.mean([x[0][i]>t(a) for x in q])),1.)) for (a,b),q in Z.items()]
wo=lambda i:(lambda a:max(Q[j,i] for j,c in enumerate(CF) if c!=a));R['replacement']={}
for nm,Z in (('same outcome',same_),('loss',loss_)):
    for lam,q in Z.items():R['replacement']['%s|%g'%(nm,lam)]=dict(pairs=len(q),replaced=float(np.mean([x[2] for v in q.values() for x in v])),**{d:dict(calibrated=boot(table_(q,i,lambda a:crit[i]),wmean(2),CF),held_out=boot(table_(q,i,wo(i)),wmean(2),CF),nominal=float(np.mean([x[1][i] for v in q.values() for x in v]))) for i,d in enumerate(DET)})
R['held-out false alarms']={d:{c:float(np.mean(np.r_[null[c]['random'][0][:,i]>wo(i)(c)])) for c in CF} for i,d in enumerate(DET)}
R['matched']=dict(pairs=len(arm),names=[list(p) for p in arm],replaced=float(np.mean([x[2] for q in arm.values() for x in q])),loss=need/(n*K))
for i,d in enumerate(DET):
    rows=[(a,b,[x[0][i] for x in q],[x[1][i] for x in q]) for (a,b),q in arm.items()];f=lambda rows,w:wauc(np.concatenate([r[3] for r in rows]),np.concatenate([r[2] for r in rows]),np.repeat(np.asarray(w,float),REP),np.repeat(np.asarray(w,float),REP)) if np.sum(w) else np.nan
    R['matched'][d]=dict(preserved=float(np.mean([np.mean(np.array(r[2])>crit[i]) for r in rows])),loss=float(np.mean([np.mean(np.array(r[3])>crit[i]) for r in rows])),auc=boot(rows,f,CF,300),planned_pairs_auc=f([r for r in rows if Y[r[0]].mean()-Y[r[1]].mean()>=M],np.ones(sum(Y[r[0]].mean()-Y[r[1]].mean()>=M for r in rows),int)),within=float(np.mean([wauc(r[3],r[2],np.ones(REP),np.ones(REP)) for r in rows])))
# ---- V4 policy document rewritten, telecom, four against four runs
R['policy']={}
for c in CF:
    if (c,'telecom-workflow') not in g:continue
    T=[t for t in sorted(g[c,'telecom']) if full(g[c,'telecom'][t]) and full(g[c,'telecom-workflow'].get(t,{}))];xa,xb=(np.array([fx(g[c,s][t]) for t in T]) for s in ('telecom','telecom-workflow'));ya,yb=(np.array([[float(g[c,s][t][j]['success']) for j in range(4)] for t in T]) for s in ('telecom','telecom-workflow'));Z=np.concatenate([xa,xb],1);W=np.concatenate([ya,yb],1);t0=G.trace_paired(xa,xb)[0];z0=float(G.cmh_z(ya.sum(1),yb.sum(1),4));cnt=0
    for _ in range(999):
        h=np.argsort(rng.random((len(T),8)),1);z=Z[np.arange(len(T))[:,None],h];cnt+=G.trace_paired(z[:,:4],z[:,4:])[0]>=t0-1e-9
    dd,se=G.drop_ci(ya.sum(1),yb.sum(1),4);R['policy'][c]=dict(tasks=len(T),trace_p=(1+cnt)/1000,trace_T2=float(t0),pass_old=float(ya.mean()),pass_new=float(yb.mean()),loss=float(dd),low=float(dd-Z1*se),high=float(dd+Z1*se),z_loss=z0,z_gain=float(G.cmh_z(yb.sum(1),ya.sum(1),4)))
json.dump(R,open('results/rv3_tau.json','w'),indent=1)
if __name__=='__main__':
    p=lambda x:'%.1f'%(100*x);b=lambda x:'%.1f [%.1f-%.1f]'%(100*x['est'],100*x['lo'],100*x['hi']);print(R['tasks'],R['tasks left out'],use,'\n',json.dumps(R['pass rates'],indent=0))
    for d in DET:print(d,'unchanged',R['unchanged'][d],'heldout fa',R['held-out false alarms'][d])
    for k,v in R['replacement'].items():print(k,v['pairs'],'replaced',p(v['replaced']),{d:(b(v[d]['calibrated']),'held',b(v[d]['held_out']),'nom',p(v[d]['nominal'])) for d in DET})
    print({k:v for k,v in R['matched'].items() if k not in DET},R['donors missing']);[print(d,{k:(b(x) if isinstance(x,dict) else round(x,3)) for k,x in R['matched'][d].items()}) for d in DET];print(json.dumps(R['policy'],indent=0))
