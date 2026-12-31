"""RQ2: does a trace alarm mean a regression? Natural changes, controlled changes, prompt changes, ranking."""
import json,itertools,numpy as np,gates as G
rng=np.random.default_rng(22);R={}
S=G.security();ids,O,F=G.coding();cs=list(S)
def label(xa,xb,k,m):
    d,se=G.drop_ci(xa,xb,k)
    return ('material' if d>=m and d-1.645*se>0 else 'none' if d+1.645*se<m else 'unclear'),float(d)
# natural changes -------------------------------------------------------------------------------
def natural(X,Y,pairs,k,runs,truth,M,margin,paired,N):
    rows=[]
    for a,b in pairs:
        sc=G.anchored(X,Y,(a,b));t=[]
        for _ in range(N):
            ra,rb=rng.permutation(runs),rng.permutation(runs);ia,ib=ra[:k],rb[:k];ta=[r for r in truth if r not in ia];tb=[r for r in truth if r not in ib];n=min(len(ta),len(tb));ta,tb=ta[:n],tb[:n]
            lab,d=label(Y[a][:,ta].sum(1),Y[b][:,tb].sum(1),n,margin);A,B=X[a][:,ia],X[b][:,ib];tt,p=(G.trace_paired if paired else G.trace_within)(A,B)
            z=float(G.cmh_z(Y[a][:,ia].sum(1),Y[b][:,ib].sum(1),k));t.append((lab,d,p<.05,z>1.645,G.score_z(sc[a][:,ia],sc[b][:,ib],paired)>1.645,tt,z,G.score_z(sc[a][:,ia],sc[b][:,ib],paired),(Y[a][:,ia].mean()-Y[b][:,ib].mean())>1e-12,p<1e-6))
        full=float(Y[a].mean()-Y[b].mean());rows.append(dict(a=a,b=b,drop=full,full_label=label(Y[a].sum(1),Y[b].sum(1),Y[a].shape[1],margin)[0],splits=[list(map(lambda v:v if isinstance(v,str) else float(v),x)) for x in t]))
    return rows
def summary(rows):
    o={}
    for l in ('none','unclear','material'):
        q=[x for r in rows for x in r['splits'] if x[0]==l];pr={(r['a'],r['b']) for r in rows if any(x[0]==l for x in r['splits'])}
        if q:o[l]=dict(splits=len(q),pairs=len(pr),trace=float(np.mean([x[2] for x in q])),trace_p1e6=float(np.mean([x[9] for x in q])),outcome=float(np.mean([x[3] for x in q])),anchored=float(np.mean([x[4] for x in q])),score=float(np.mean([x[8] for x in q])))
    m=lambda r,i:np.mean([x[i] for x in r['splits']]);pos=[r for r in rows if r['full_label']=='material'];neg=[r for r in rows if r['full_label']!='material']
    o['auc']={n:float(G.auc([m(r,i) for r in pos],[m(r,i) for r in neg])) for n,i in (('trace_distance',5),('outcome',6),('anchored',7))};o['n']=[len(pos),len(neg)]
    un=[r for r in rows if r['a']<r['b']];mg=[abs(r['drop']) for r in un];big={(r['a'],r['b']) for r in pos}|{(r['b'],r['a']) for r in pos}
    o['auc_any_direction']=float(G.auc([m(r,5) for r in un if (r['a'],r['b']) in big],[m(r,5) for r in un if (r['a'],r['b']) not in big]));o['n_any']=[sum((r['a'],r['b']) in big for r in un),sum((r['a'],r['b']) not in big for r in un)];return o
Xs={c:v[0] for c,v in S.items()};Ys={c:v[1] for c,v in S.items()}
sec=natural(Xs,Ys,list(itertools.permutations(cs,2)),5,np.arange(10),range(10),None,.10,False,30);R['natural_security']=summary(sec);R['natural_security_rows']=[{k:r[k] for k in('a','b','drop','full_label')} for r in sec]
nano=[c for c in F if c.startswith('nano')];r2e=[c for c in F if c.startswith('r2e')];res={}
for name,L,k,runs,truth in (('nano',nano,5,np.arange(10),range(10)),('r2e',r2e,3,np.arange(3),range(3,10))):
    if len(L)<4:continue
    fx={c:F[c] for c in L};fo={c:O[c] for c in L}
    if name=='r2e':
        fx={c:F[c] for c in L}
    rows=natural(fx,fo,list(itertools.permutations(L,2)),k,runs,truth,None,.03,True,20 if name=='nano' else 1);R['natural_'+name]=summary(rows)
    same=[r for r in rows if r['a'].split('temp0')[0].rstrip('_-')==r['b'].split('temp0')[0].rstrip('_-')];R['temperature_'+name]=[dict(a=r['a'],b=r['b'],drop=r['drop'],trace=float(np.mean([x[2] for x in r['splits']])),outcome=float(np.mean([x[3] for x in r['splits']])),anchored=float(np.mean([x[4] for x in r['splits']])),t2=float(np.median([x[5] for x in r['splits']]))) for r in same]
# held-out runs only (nano runs 4-9 of the settings used in the pilot), five runs per side
R['temperature_heldout']=[]
for a in nano:
    b=[c for c in nano if c!=a and c.split('temp0')[0].rstrip('_-')==a.split('temp0')[0].rstrip('_-')]
    if b and 'temp0' in b[0]:
        b=b[0];pool=np.arange(10) if 'DeepSWE' in a else np.arange(4,10);q=[]
        for _ in range(36):
            ia,ib=rng.permutation(pool)[:5],rng.permutation(pool)[:5];q.append((G.trace_paired(F[a][:,ia],F[b][:,ib])[1]<.05,G.cmh_z(O[a][:,ia].sum(1),O[b][:,ib].sum(1),5)>1.645,G.cmh_z(O[b][:,ib].sum(1),O[a][:,ia].sum(1),5)>1.645))
        aa=[G.trace_paired(F[c][:,q_[:3]],F[c][:,q_[3:6]])[1]<.05 for c in (a,b) for q_ in (rng.permutation(pool) for _ in range(100))]
        q=np.mean(q,0);R['temperature_heldout'].append(dict(a=a,b=b,drop=float(O[a].mean()-O[b].mean()),trace=float(q[0]),outcome=float(q[1]),outcome_reverse=float(q[2]),unchanged_trace_k3=float(np.mean(aa))))
# controlled changes ------------------------------------------------------------------------------
def controlled(X,Y,pairs,k,paired,N,lam=(0,.25,.5,1)):
    o={}
    for a,b in pairs:
        n=Y[a].shape[1];s=np.arange(len(Y[a]))[:,None];gap=Y[a].mean()-Y[b].mean();cand=[[np.nonzero(Y[b][i]==y)[0] for y in (0,1)] for i in range(len(Y[a]))]
        has=np.array([[len(c[0])>0,len(c[1])>0] for c in cand]);pick=np.zeros((len(Y[a]),2,64),int)
        for i,c in enumerate(cand):
            for y in (0,1):
                if len(c[y]):pick[i,y]=rng.choice(c[y],64)
        for l in lam:
            for kind in ('behaviour only','capability drop'):
                if kind=='capability drop' and gap<=0 or kind=='capability drop' and l==0:continue
                for _ in range(N):
                    i,j=rng.integers(0,n,(len(s),k)),rng.integers(0,n,(len(s),k));A,ya=X[a][s,i],Y[a][s,i];B,yb=X[a][s,j].copy(),Y[a][s,j].copy();sw=rng.random(j.shape)<l
                    if kind=='behaviour only':
                        y=yb.astype(int);sw&=has[s,y];q=pick[s,y,rng.integers(0,64,j.shape)];B[sw]=X[b][s,q][sw]
                    else:
                        q=rng.integers(0,n,j.shape);B[sw]=X[b][s,q][sw];yb[sw]=Y[b][s,q][sw]
                    t=(G.trace_paired if paired else G.trace_within)(A,B)[1]<.05;o.setdefault((kind,l),[]).append((t,G.cmh_z(ya.sum(1),yb.sum(1),k)>1.645,gap*l if kind=='capability drop' else 0,sw.mean()))
    return {'%s|%g'%k_:dict(zip(('trace','outcome','true_drop','replaced'),map(float,np.mean(v,0))),n=len(v)) for k_,v in o.items()}
R['controlled_security']=controlled(Xs,Ys,list(itertools.permutations(cs,2)),5,False,20)
if len(nano)>=6:R['controlled_nano']=controlled({c:F[c] for c in nano},{c:O[c] for c in nano},list(itertools.permutations(nano,2)),5,True,6)
# prompt changes: outcomes and number of turns --------------------------------------------------
Q=G.scalars();rows=[]
for g in (range(47,50),range(50,53),range(53,56),range(56,59)):
    for a,b in itertools.permutations(g,2):
        Ya,Yb,Ta,Tb=Q[a][2],Q[b][2],np.log(Q[a][3]),np.log(Q[b][3]);q=[]
        for _ in range(100):
            i,ti=G.draw(rng,12,20,10,2);j,tj=G.draw(rng,12,20,10,2);lab,d=label(G.take(Ya,ti).sum(1),G.take(Yb,tj).sum(1),10,.10)
            q.append((lab,G.trace_within(G.take(Ta,i)[...,None],G.take(Tb,j)[...,None])[1]<.05,G.cmh_z(G.take(Ya,i).sum(1),G.take(Yb,j).sum(1),10)>1.645))
        rows.append(dict(experiment=Q[a][0]['experiment'],a=Q[a][0]['condition'],b=Q[b][0]['condition'],drop=float(Ya.mean()-Yb.mean()),label=label(Ya.sum(1),Yb.sum(1),20,.10)[0],turns_alarm=float(np.mean([x[1] for x in q])),outcome_alarm=float(np.mean([x[2] for x in q])),turns_p_full=float(G.trace_within(Ta[...,None],Tb[...,None])[1]),splits=[[x[0],bool(x[1]),bool(x[2])] for x in q]))
R['prompts']=dict(rows=[{k:v for k,v in r.items() if k!='splits'} for r in rows],by_label={l:dict(n=sum(x[0]==l for r in rows for x in r['splits']),turns=float(np.mean([x[1] for r in rows for x in r['splits'] if x[0]==l] or [np.nan])),outcome=float(np.mean([x[2] for r in rows for x in r['splits'] if x[0]==l] or [np.nan]))) for l in ('none','unclear','material')})
json.dump(R,open('results/rq2.json','w'),indent=1)
for k,v in R.items():
    if k.endswith('_rows'):continue
    print('==',k);print(json.dumps(v,indent=None)[:3800] if not isinstance(v,list) else '\n'.join(map(str,v)))
