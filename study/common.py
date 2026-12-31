"""Shared parts of the revision analyses: bounds, release rule, scenario tests, uncertainty over versions."""
import numpy as np,functools
from scipy import stats
import gates as G
Z1,Z2=1.6449,1.8754                       # one look; two looks (Pocock, one-sided 5%)
def bounds(d,se,z=Z1):return d-z*se,d+z*se
def decide(L,U,m):return np.where(L>m,1,np.where(U<m,-1,0))      # 1 regression, -1 pass, 0 inconclusive
def est(xa,xb,k):
    """global loss and its standard error; k runs per scenario and side (number or array)"""
    k=np.broadcast_to(k,xa.shape);f=lambda x:((x+.5)/(k+1))*(1-(x+.5)/(k+1))/k
    return ((xa-xb)/k).mean(-1),np.sqrt((f(xa)+f(xb)).sum(-1))/xa.shape[-1]
def combine(d1,s1,d2,s2):
    """bounds of two independent stages with fixed equal weights (inverse normal): solve w(d1-t)/s1+w(d2-t)/s2=+-c"""
    w=1/s1+1/s2;m=(d1/s1+d2/s2)/w;return m,np.sqrt(2)/w
@functools.lru_cache(None)
def table(k):
    x=np.arange(k+1);return stats.hypergeom.sf(x[:,None]-1,2*k,x[:,None]+x[None],k)     # Fisher, one-sided: a passes more than b
def fisher(xa,xb,k):return table(int(k))[xa.astype(int),xb.astype(int)]
def holm(p,q=.05):
    o=np.argsort(p,-1);n=p.shape[-1];s=np.take_along_axis(p,o,-1)<=q/(n-np.arange(n));s=np.cumprod(s,-1).astype(bool);r=np.zeros(p.shape,bool);np.put_along_axis(r,o,s,-1);return r
def bh(p,q=.05):
    o=np.argsort(p,-1);n=p.shape[-1];s=np.take_along_axis(p,o,-1)<=q*np.arange(1,n+1)/n;s=np.cumsum(s[...,::-1],-1)[...,::-1]>0;r=np.zeros(p.shape,bool);np.put_along_axis(r,o,s,-1);return r
def boot(rows,f,versions,B=1000,seed=9):
    """rows: list of (a, b, value...). f(rows, weights) -> number. Versions are resampled, a pair has weight n_a*n_b (n_a if a==b).
    returns estimate, 95% interval, leave-one-version-out range"""
    rng=np.random.default_rng(seed);ix={v:i for i,v in enumerate(versions)};a=np.array([ix[r[0]] for r in rows]);b=np.array([ix[r[1]] for r in rows]);n=len(versions);o=[]
    for _ in range(B):
        c=np.bincount(rng.integers(0,n,n),minlength=n);w=np.where(a==b,c[a],c[a]*c[b]).astype(float)
        if w.sum():
            v=f(rows,w)
            if v==v:o.append(v)
    l=[f(rows,((a!=i)&(b!=i)).astype(float)) for i in range(n)];l=[v for v in l if v==v]
    return dict(est=float(f(rows,np.ones(len(rows)))),lo=float(np.percentile(o,2.5)),hi=float(np.percentile(o,97.5)),loo=[float(min(l)),float(max(l))])
def wmean(i):
    """weighted mean of rows[i] = (sum, count)"""
    c={}
    def f(rows,w):
        if id(rows) not in c:c[id(rows)]=np.array([r[i] for r in rows],float)
        M=c[id(rows)];n=w@M[:,1];return w@M[:,0]/n if n else np.nan
    return f
def wauc(pos,neg,wp,wn):
    pos,neg=np.asarray(pos,float),np.asarray(neg,float);m=(pos[:,None]>neg)+.5*(pos[:,None]==neg);W=np.outer(wp,wn);return float((m*W).sum()/W.sum()) if W.sum() else np.nan
