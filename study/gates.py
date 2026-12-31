"""Release gates for repeated agent runs, and the loaders for both public datasets."""
import csv,json,os,re,collections as C,numpy as np
from scipy import stats
HERE=os.path.dirname(os.path.abspath(__file__))
SEC=os.environ.get('PRIVESC_DATA') or os.path.join(HERE,'..','..','dataset','privesc-llm-evals')
ALPHA=.05
SEC_F=['calls_per_turn','comp_tok_turn','uniq','cmd_len','out_len','text_turn','sudo','find','cat']
COD_F=['text','act_len','uniq','out_len','s1','s2','s3','s4']
# ---------- loaders
def security():
    """version -> features (scenario, run, feature), success within 20 turns (scenario, run), turns"""
    R=list(csv.DictReader(open(os.path.join(HERE,'data','security_trace_features.csv'),encoding='utf-8')))
    g=C.defaultdict(lambda:C.defaultdict(list))
    for r in R:g[r['cfg']][r['scen']].append(r)
    out={}
    for c,s in sorted(g.items()):
        k=sorted(s);out[c]=(np.array([[[np.log1p(float(r[f])) for f in SEC_F] for r in s[x]] for x in k]),np.array([[int(r['succ20']) for r in s[x]] for x in k],float),np.array([[float(r['turns']) for r in s[x]] for x in k]))
    return out
def scalars():
    root=os.path.join(SEC,'evaluation_artifacts','scalars');co={c['id']:c for c in json.load(open(os.path.join(root,'cohorts.json')))['cohorts']}
    g=C.defaultdict(lambda:C.defaultdict(list))
    for r in csv.DictReader(open(os.path.join(root,'runs.csv'))):g[int(r['cohort'])][r['scenario']].append((int(r['success'])*(int(r['turns'])<=20),int(r['turns'])))
    return {k:(co[k],sorted(s),np.array([[x[0] for x in s[q]] for q in sorted(s)],float),np.array([[x[1] for x in s[q]] for q in sorted(s)],float)) for k,s in g.items()}
def coding(traces=True):
    """setting -> outcomes (task, run); features (task, run, feature) for the runs we have"""
    r=json.load(open(os.path.join(HERE,'data','coding_outcomes.json')));ids=sorted({i for x in r for i in x['resolved']+(x['un'] or [])});ix={t:i for i,t in enumerate(ids)}
    O={}
    for x in r:
        n=int(re.search(r'run_(?:TEMP_0.0_)?(\d+)/',x['path'])[1]);O.setdefault(x['cfg'],np.zeros((len(ids),10)))[[ix[t] for t in x['resolved']],n]=1
    F={}
    if traces:
        p=os.path.join(HERE,'data','coding_trace_features.csv')
        if os.path.exists(p):
            for q in csv.DictReader(open(p)):
                c=q['cfg'];F.setdefault(c,np.full((len(ids),10,len(COD_F)),np.nan))[ix[q['id']],int(q['run'])]=[np.log1p(float(q[f])) for f in COD_F]
    return ids,O,F
# ---------- outcome gates; arrays are passes per scenario, shape (..., scenario), k runs per side
def cmh_z(xa,xb,ka,kb=None,cc=True):
    """positive when the candidate b is worse. ka, kb may be arrays (runs per scenario)"""
    kb=ka if kb is None else kb;n=ka+kb;m=xa+xb;E=m*ka/n;V=ka*kb*m*(n-m)/(n*n*np.maximum(n-1,1));d=(xa-E).sum(-1);v=V.sum(-1)
    if cc:d=np.where(np.abs(d)>.5,d-.5*np.sign(d),0.)
    return np.where(v>0,d/np.sqrt(np.where(v>0,v,1)),0.)
def pooled_z(xa,xb,k):
    N=xa.shape[-1]*k;pa,pb=xa.sum(-1)/N,xb.sum(-1)/N;q=(pa+pb)/2;v=2*q*(1-q)/N
    return np.where(v>0,(pa-pb)/np.sqrt(np.where(v>0,v,1)),0.)
def drop_ci(xa,xb,ka,kb=None):
    """drop of capability and standard error; each scenario variance uses rates shrunk by one pass and one failure"""
    kb=ka if kb is None else kb;S=xa.shape[-1];d=(xa/ka-xb/kb).mean(-1);f=lambda x,k:((x+.5)/(k+1))*(1-(x+.5)/(k+1))/k
    return d,np.sqrt((f(xa,ka)+f(xb,kb)).sum(-1))/S
def verdict(xa,xb,ka,margin,kb=None,z=1.645):
    """1 regression, -1 pass, 0 not enough runs"""
    d,se=drop_ci(xa,xb,ka,kb);r=cmh_z(xa,xb,ka,kb)>z;return np.where(r,1,np.where(d+z*se<margin,-1,0))
# ---------- trace gates; arrays (scenario, run, feature)
def _t2(d,Cv,m,df):
    p=len(d);t=m*d@np.linalg.pinv(np.atleast_2d(Cv))@d;return t,(1-stats.f.cdf(t*(df-p+1)/(df*p),p,df-p+1) if df>=p else 1.)
def trace_within(a,b):
    """Hotelling test on the mean difference, covariance inside scenario and version"""
    S,ka,p=a.shape;kb=b.shape[1];d=(a.mean(1)-b.mean(1)).mean(0);r=np.concatenate([(a-a.mean(1,keepdims=True)).reshape(-1,p),(b-b.mean(1,keepdims=True)).reshape(-1,p)])
    df=S*(ka+kb-2);u=r.std(0)>1e-9;return _t2(d[u],r[:,u].T@r[:,u]/df,S/(1/ka+1/kb),df)
def trace_pooled(a,b,keep=.95):
    """ignores scenarios; projects standardised features on the axes that hold 95% of the variance"""
    p=a.shape[2];A,B=a.reshape(-1,p),b.reshape(-1,p);Z=np.concatenate([A,B]);sd=Z.std(0);u=sd>1e-9;m=Z.mean(0);A,B=(A-m)[:,u]/sd[u],(B-m)[:,u]/sd[u]
    w,v=np.linalg.eigh(np.cov(np.concatenate([A,B]).T));o=np.argsort(w)[::-1];q=np.searchsorted(np.cumsum(w[o])/w.sum(),keep)+1;P=v[:,o[:q]];A,B=A@P,B@P;n,k=len(A),len(B)
    return _t2(A.mean(0)-B.mean(0),((n-1)*np.atleast_2d(np.cov(A.T))+(k-1)*np.atleast_2d(np.cov(B.T)))/(n+k-2),1/(1/n+1/k),n+k-2)
def trace_paired(a,b):
    """one mean difference per task, so runs of one task are not treated as independent"""
    d=np.nanmean(a,1)-np.nanmean(b,1);d=d[~np.isnan(d).any(1)];d=d[:,d.std(0)>1e-9];n=len(d);return _t2(d.mean(0),np.cov(d.T),n,n-1)
def shift_per_scenario(a,b,sd=None):
    """size of the trace change in each scenario, in within-scenario standard deviations"""
    if sd is None: sd=np.sqrt((a.var(1,ddof=1)+b.var(1,ddof=1)).mean(0)/2)
    return np.sqrt((((a.mean(1)-b.mean(1))/np.where(sd>1e-9,sd,1))**2).sum(-1))
# ---------- outcome-anchored trace score
def ridge_logit(X,y,l=1.,it=30):
    w=np.zeros(X.shape[1])
    for _ in range(it):
        p=1/(1+np.exp(-np.clip(X@w,-30,30)));s=np.linalg.solve((X*(p*(1-p))[:,None]).T@X+l*np.eye(len(w)),X.T@(y-p)-l*w);w+=s
        if np.abs(s).max()<1e-7:break
    return w
def anchored(F,Y,pair):
    """predicted success of the two versions in pair; the model is trained on all other versions"""
    tr=[c for c in F if c not in pair];p=F[tr[0]].shape[2];S=F[tr[0]].shape[0]
    ok={c:~np.isnan(F[c]).any(2) for c in F};Z=np.concatenate([F[c][ok[c]] for c in tr]);mu,sd=Z.mean(0),Z.std(0)+1e-9
    base=np.array([np.mean([Y[c][s].mean() for c in tr]) for s in range(S)]);base=np.log((base+.05)/(1.05-base))
    def des(c):
        z=(np.nan_to_num(F[c],nan=0.)-mu)/sd;return np.concatenate([z,np.broadcast_to(base[:,None,None],z.shape[:2]+(1,)),np.ones(z.shape[:2]+(1,))],2)
    w=ridge_logit(np.concatenate([des(c)[ok[c]] for c in tr]),np.concatenate([Y[c][ok[c]] for c in tr]))
    return {c:np.where(ok[c],1/(1+np.exp(-np.clip(des(c)@w,-30,30))),np.nan) for c in pair}
def score_z(a,b,paired):
    """positive when the predicted success of b is lower. a, b: (scenario, run)"""
    d=np.nanmean(a,1)-np.nanmean(b,1);d=d[~np.isnan(d)]
    if paired: se=d.std(ddof=1)/np.sqrt(len(d))
    else: se=np.sqrt((a.var(1,ddof=1)/a.shape[1]+b.var(1,ddof=1)/b.shape[1]).sum())/len(d)
    return d.mean()/se if se>0 else 0.
# ---------- helpers
def draw(rng,S,n,k,m=1):
    """for each scenario, m disjoint groups of k runs out of n"""
    o=np.argsort(rng.random((S,n)),1);return [o[:,i*k:(i+1)*k] for i in range(m)]
def take(M,ix):return np.take_along_axis(M,ix[...,None] if M.ndim==3 else ix,1)
def auc(pos,neg):
    pos,neg=np.asarray(pos),np.asarray(neg)
    if not len(pos) or not len(neg):return np.nan
    r=stats.rankdata(np.concatenate([pos,neg]));return (r[:len(pos)].sum()-len(pos)*(len(pos)+1)/2)/(len(pos)*len(neg))
def bh(p,q=.05):
    p=np.asarray(p);o=np.argsort(p);ok=np.nonzero(p[o]<=q*np.arange(1,len(p)+1)/len(p))[0];r=np.zeros(len(p),bool)
    if len(ok):r[o[:ok.max()+1]]=1
    return r
