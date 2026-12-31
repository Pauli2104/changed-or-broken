"""How high is the false-release rate of the worst simulated change really? The highest of many estimates from 150 repetitions is too high by selection.
This script repeats the simulation of rv2_procedure.py for design T2 with the same random numbers, takes the 25 changes with the highest estimated
false-release rate, and simulates each of them again with 6,000 fresh repetitions. Added after the results of rv2_procedure.py had been seen.
usage: rv3_worst.py [parallel jobs]"""
import json,sys,numpy as np,rv2_procedure as R
C=('recorded rates','independent','own run effects 0.5','own run effects 1','shared run effects 1','rates from posterior','candidate shifted -0.5','candidate shifted +0.5','both shifted -0.5')
def job(n):
    i=list(R.COND).index(n);c=R.COND[n];rng=np.random.default_rng(700+i);N=300 if c.get('raw') else 150;des=R.DES if c.get('raw') or n=='independent' else R.OLD+('margins, one stage 40','margins, T2');L=[]
    P=dict(R.P0) if c.get('raw') else {v:rng.beta(10*p+.5,10.5-10*p) for v,p in R.P0.items()} if c.get('post') else {v:(10*p+.5)/11 for v,p in R.P0.items()}
    bad=lambda d:bool(d.mean()>=.1-1e-9 or d.max()>=.3-1e-9)
    for w,a,b,q in R.worlds(P,rng):
        for D in des:
            z,_=R.rule(rng,P[a],q,D,N*(4 if a==b else 1),c,.1,.3)
            if D=='margins, T2':L.append((float((z==-1).mean()),w,a,b,q.copy(),bad(P[a]-q),bad(R.experienced(P[a],c,0)-R.experienced(q,c,1))))
    o={};new=np.random.default_rng(9000+i)
    for j,k in ((5,'reference'),(6,'experienced')):
        S=sorted((x for x in L if x[j]),key=lambda x:-x[0]);f=[]
        for x in S[:25]:z,_=R.rule(new,P[x[2]],x[4],'margins, T2',6000,c,.1,.3);f.append(float((z==-1).mean()))
        m=int(np.argmax(f));o[k]=dict(changes=len(S),first_worst=S[0][0],first_worst_again=f[0],worst=f[m],world=S[m][1],over_5=int(sum(v>.05 for v in f)),selected_from=S[min(24,len(S)-1)][0])
    return n,o
if __name__=='__main__':
    import multiprocessing as mp
    for k in (20,40):R.M.tables(k,k,.3)
    with mp.Pool(int(sys.argv[1]) if len(sys.argv)>1 else 4) as p:O=dict(p.map(job,C,chunksize=1))
    json.dump(O,open('results/rv3_worst.json','w'),indent=1)
    B=json.load(open('results/rv2_procedure.json'))
    for n,o in O.items():
        assert abs(o['reference']['first_worst']-B[n]['unacceptable|margins, T2']['worst_released'])<1e-12,n
        for k,v in o.items():print('%-24s %-11s'%(n,k),{a:(round(100*b,2) if isinstance(b,float) else b) for a,b in v.items()})
