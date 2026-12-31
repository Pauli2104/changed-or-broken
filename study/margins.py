"""Exact unconditional tests for the difference of two pass rates against a margin, and the release rule built on them
(REVISION_PLAN_2, 1). d = pA - pB. H0 for 'block': d <= m. H0 for 'accept': d >= m."""
import numpy as np,functools
from scipy import stats
def fm(xa,na,xb,nb,m):
    """score statistic of Farrington and Manning for d = m; positive if the observed loss is larger than m"""
    a,b=xa/na,xb/nb;t=nb/na;A=1+t;B=-(A+a+t*b+m*(t+2));C=m*m+m*(2*a+t+1)+a+t*b;D=-a*m*(1+m)    # restricted estimate of pA = q, pB = q - m
    v=B**3/(27*A**3)-B*C/(6*A*A)+D/(2*A);u=np.sign(v)*np.sqrt(np.maximum(B*B/(9*A*A)-C/(3*A),0));u=np.where(v==0,np.sqrt(np.maximum(B*B/(9*A*A)-C/(3*A),0)),u)
    w=(np.pi+np.arccos(np.clip(v/np.where(np.abs(u)<1e-12,1,u**3),-1,1)))/3;q=np.clip(2*u*np.cos(w)-B/(3*A),m,1);r=q-m;s=np.sqrt(np.maximum(q*(1-q)/na+r*(1-r)/nb,1e-12));return (a-b-m)/s
def pmf(n,p):return stats.binom.pmf(np.arange(n+1)[:,None],n,p)
@functools.lru_cache(None)
def tables(na,nb,m,step=.0002):
    """valid p-values for all outcomes (passes of A, passes of B): 'block' (small if the loss exceeds m), 'accept' (small if it is below m).
    The tail probability is bounded from above in every cell [q, q+step] of the pass rate of A on the boundary pB = pA - m: the tail for
    'block' grows with pA and falls with pB, so it is taken at pA = q+step, pB = q-m; for 'accept' at pA = q, pB = q+step-m.
    This needs monotone regions, which are checked here; the same property puts the maximum over the null region on its boundary."""
    q=np.linspace(m,1,int(np.ceil((1-m)/step-1e-9))+1);A,B=pmf(na,q),pmf(nb,np.clip(q-m,0,1));xa,xb=np.meshgrid(np.arange(na+1),np.arange(nb+1),indexing='ij');T=np.round(fm(xa,na,xb,nb,m),9)
    if (np.diff(T,axis=0)<0).any() or (np.diff(T,axis=1)>0).any():raise ValueError('regions are not monotone: %d, %d, %g'%(na,nb,m))
    t=T.ravel();o=np.argsort(-t,kind='stable');ia,ib=np.divmod(o,nb+1)
    def tail(ia,ib,s,Pa,Pb):   # s: statistic, sorted from extreme to not extreme, as decreasing numbers; ties share the p-value of the last
        c=np.zeros(Pa.shape[1]);m_=np.empty(len(ia))
        for a in range(0,len(ia),256):
            z=np.cumsum(Pa[ia[a:a+256]]*Pb[ib[a:a+256]],0)+c;m_[a:a+256]=z.max(1);c=z[-1]
        return np.minimum(m_[np.searchsorted(-s,-s,side='right')-1]+1e-10,1)
    hi,lo=np.empty(t.size),np.empty(t.size);hi[o]=tail(ia,ib,t[o],A[:,1:],B[:,:-1]);r=o[::-1];lo[r]=tail(ia[::-1],ib[::-1],-t[r],A[:,:-1],B[:,1:]);return dict(block=hi.reshape(T.shape),accept=lo.reshape(T.shape))
def size(na,nb,m,side,level,grid=101):
    """largest rejection probability over the whole null region (not only on the boundary)"""
    R=tables(na,nb,m)[side]<=level;g=np.linspace(0,1,grid);Q=pmf(na,g).T@R@pmf(nb,g);d=g[:,None]-g[None];return float(Q[d<=m+1e-9].max() if side=='block' else Q[d>=m-1e-9].max())
