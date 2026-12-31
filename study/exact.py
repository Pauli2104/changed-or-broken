"""Exact conditional p-value of the stratified outcome test: the passes of A given all margins are a sum of hypergeometric numbers
(REVISION_PLAN_2, 5). Valid if runs are independent and no scenario became worse."""
import numpy as np,functools
from scipy import stats
@functools.lru_cache(None)
def power(m,ka,kb,c):
    if c==1:lo,hi=max(0,m-kb),min(m,ka);return lo,stats.hypergeom.pmf(np.arange(lo,hi+1),ka+kb,m,ka)
    h=c//2;a,b=power(m,ka,kb,h),power(m,ka,kb,c-h);return a[0]+b[0],np.convolve(a[1],b[1])
def p_value(xa,xb,ka,kb=None):
    xa,xb=np.asarray(xa,int),np.asarray(xb,int);ka=np.broadcast_to(np.asarray(ka,int),xa.shape);kb=ka if kb is None else np.broadcast_to(np.asarray(kb,int),xa.shape);m=xa+xb;u=(m>0)&(m<ka+kb)
    if not u.any():return 1.
    q,n=np.unique(np.stack([m[u],ka[u],kb[u]],1),axis=0,return_counts=True);lo,f=0,np.ones(1)
    for r,c in zip(q,n):l,g=power(int(r[0]),int(r[1]),int(r[2]),int(c));lo+=l;f=np.convolve(f,g)
    return float(min(1,f[max(0,int(xa[u].sum())-lo):].sum()))
def z(xa,xb,ka,kb=None,cc=True):return float(stats.norm.isf(np.clip(p_value(xa,xb,ka,kb),1e-300,1-1e-12)))
