"""Held-out calibration, curves at the same observed false-alarm rate, matched perturbations, results by model (REVISION_PLAN_2, 3, 4, 7).
usage: rv2_traces.py security|nano"""
src=open('rv_traces.py',encoding='utf-8').read().split('# ---- natural changes')[0];exec(src)      # loaders, detectors, null distributions and critical values of rv_traces.py
rng=np.random.default_rng(dict(security=801,nano=802)[which]);R={}
def model(c):
    if not SEC:return 'Qwen3-32B' if 'Qwen3-32B' in c else 'DeepSWE' if 'DeepSWE' in c else 'Devstral-2'
    return 'qwen3-4b' if c.startswith(('qwen3_4b','outcome_cost')) else c.replace('-nonthinking','').replace('-thinking','')
MO={c:model(c) for c in V};R['models']=MO;IX=[i for i,d in enumerate(DET) if crit[i]==crit[i]]
def crit_without(ms):
    k=[j for j,c in enumerate(V) if MO[c] not in ms];return Q[k].max(0) if k else np.full(6,np.nan)
pairs=list(itertools.permutations(V,2));REP=12 if SEC else 8;s=np.arange(nS)[:,None];smp={}
def donors(b,i,j,yb,sw):
    D=j[:,:k].copy()
    if SEC:
        for r in range(nS):
            used=set()
            for c in np.nonzero(sw[r])[0]:
                h=[x for x in j[r] if Y[b][r,x]==yb[r,c] and x not in used]
                if h:D[r,c]=h[0];used.add(h[0])
                else:sw[r,c]=False
    else:sw&=Y[b][s,D]==yb
    return D
def put(cd,b,D,sw,sc):
    B=cells(b,D,sc);o=[None if v is None else v.copy() for v in cd]
    for q in range(4):
        if o[q] is not None:o[q][sw]=B[q][sw]
    return o
# ---- outcomes preserved and capability loss, half of the runs selected (and a quarter), statistics kept
for a,b in pairs:
    sc=G.anchored(X,Y,(a,b));gap=float(Y[a].mean()-Y[b].mean())
    for lam in (.25,.5):
        for kind in ('same outcome','loss'):
            if kind=='loss' and gap<M:continue
            for _ in range(REP):
                i,j=draw(),draw();A=cells(a,i[:,:k],sc);cd=cells(a,i[:,k:2*k],sc);sw=rng.random((nS,k))<lam;D=donors(b,i,j,cd[1],sw) if kind=='same outcome' else j[:,:k]
                smp.setdefault((kind,lam),{}).setdefault((a,b),[]).append(evaluate(*A,*put(cd,b,D,sw,sc))[0])
fa=lambda c,i,t:float((null[c][0][:,i]>t).mean())
R['held out']={}
for key,Z in smp.items():
    for i in IX:
        for nm,ex in (('same settings',lambda a,b:()),('without the model of A',lambda a,b:(MO[a],)),('without both models',lambda a,b:(MO[a],MO[b]))):
            L=[]
            for (a,b),q in Z.items():
                t=crit_without(ex(a,b))[i]
                if t==t:L.append((a,b,(float(np.mean([x[i]>t for x in q])),1.),(fa(a,i,t),1.)))
            if L:R['held out']['%s|%g|%s|%s'%(*key,DET[i],nm)]=dict(alarm=boot(L,wmean(2),V),false_alarm=boot(L,wmean(3),V),worst_false_alarm=max(r[3][0] for r in L),pairs=len(L))
R['unchanged, model left out']={DET[i]:dict(mean=float(np.mean([fa(c,i,crit_without((MO[c],))[i]) for c in V])),worst=float(max(fa(c,i,crit_without((MO[c],))[i]) for c in V))) for i in IX}
# ---- alarm rates against the observed false-alarm rate; one threshold for all versions
R['curves']={}
for i in IX:
    al=np.concatenate([null[c][0][:,i] for c in V]);ts=np.quantile(al,1-np.r_[0:.1001:.0025]);o={'false_alarm':[float(np.mean([fa(c,i,t) for c in V])) for t in ts]}
    for key,Z in smp.items():o['%s|%g'%key]=[float(np.mean([np.mean([x[i]>t for x in q]) for q in Z.values()])) for t in ts]
    f=np.array(o['false_alarm'])
    for key in smp:u=np.interp(np.linspace(0,.1,101),f,o['%s|%g'%key]);o['mean height 0-10%%|%s|%g'%key]=float(u.mean());o['at 5%%|%s|%g'%key]=float(np.interp(.05,f,o['%s|%g'%key]))
    R['curves'][DET[i]]=o
# ---- matched perturbations: same cells, same donor version, exact loss in one arm only
need=round(M*nS*k);arms={};share=[];skipped=0;MR=24 if SEC else 10
for a,b in pairs:
    if Y[a].mean()-Y[b].mean()<M:continue
    sc=G.anchored(X,Y,(a,b));got=[]
    for _ in range(MR*4):
        if len(got)==MR:break
        i,j=draw(),draw();A=cells(a,i[:,:k],sc);cd=cells(a,i[:,k:2*k],sc);sw=rng.random((nS,k))<.5;D=donors(b,i,j,cd[1],sw);E_=D.copy();can=np.zeros_like(sw)
        if SEC:
            for r in range(nS):
                fr=[x for x in j[r] if Y[b][r,x]==0 and x not in set(D[r,sw[r]])]
                for c in np.nonzero(sw[r]&(cd[1][r]==1))[0]:
                    if fr:E_[r,c]=fr.pop();can[r,c]=True
        else:E_=j[:,k:2*k].copy();can=sw&(cd[1]==1)&(Y[b][s,E_]==0)
        h=np.flatnonzero(can)
        if len(h)<need:continue
        h=rng.permutation(h)[:need];m=np.zeros(sw.size,bool);m[h]=True;m=m.reshape(sw.shape);D2=np.where(m,E_,D);B1,B2=put(cd,b,D,sw,sc),put(cd,b,D2,sw,sc);assert (B1[1]==cd[1]).all() and abs((cd[1]-B2[1]).mean()-need/(nS*k))<1e-9
        got.append((evaluate(*A,*B1)[0],evaluate(*A,*B2)[0],sw.mean()))
    if len(got)==MR:arms[a,b]=got
    else:skipped+=1
R['matched']=dict(pairs=len(arms),pairs_without_enough_donors=skipped,replaced=float(np.mean([x[2] for q in arms.values() for x in q])),loss=need/(nS*k),versions=len({v for p in arms for v in p}))
for i in IX:
    o={}
    for nm,ex in (('same settings',lambda a,b:()),('without the model of A',lambda a,b:(MO[a],))):
        L=[]
        for (a,b),q in arms.items():
            t=crit_without(ex(a,b))[i];p1,p2=np.mean([x[0][i]>t for x in q]),np.mean([x[1][i]>t for x in q]);L.append((a,b,(float(p1),1.),(float(p2),1.),(float(p2-p1),1.)))
        o[nm]={m:boot(L,wmean(2+j),V) for j,m in enumerate(('preserved','loss','difference'))}
    rows=[(a,b,[x[0][i] for x in q],[x[1][i] for x in q]) for (a,b),q in arms.items()]
    def auc(rows,w,top=None):
        n=np.concatenate([r[2] for r in rows]);p=np.concatenate([r[3] for r in rows]);W=np.repeat(w,MR).astype(float)
        if not W.sum():return np.nan
        if top is None:return wauc(p,n,W,W)
        o_=np.argsort(-n,kind='stable');x=np.r_[0,np.cumsum(W[o_])/W.sum()];tp=np.r_[0,[W[p>t].sum()/W.sum() for t in n[o_]]];g=np.linspace(0,top,101);return float(np.interp(g,x,tp).mean())
    o['auc']=boot(rows,auc,V,300);o['partial auc 0-10%']=boot(rows,lambda r,w:auc(r,w,.1),V,300);o['auc within pairs']=float(np.mean([wauc(r[3],r[2],np.ones(MR),np.ones(MR)) for r in rows]));R['matched'][DET[i]]=o
# ---- by model
R['by model']={}
for m in sorted(set(MO.values())):
    o=dict(settings=sum(MO[c]==m for c in V))
    for i in IX:o[DET[i]]=dict(unchanged_nominal=float(np.mean([null[c][1][:,i].mean() for c in V if MO[c]==m])),**{'%s|%g'%key:(lambda v:float(np.mean(v)) if v else None)([np.mean([x[i]>crit[i] for x in q]) for (a,b),q in Z.items() if MO[a]==m]) for key,Z in smp.items()},**{'without %s|%g'%key:(lambda v:float(np.mean(v)) if v else None)([np.mean([x[i]>crit[i] for x in q]) for (a,b),q in Z.items() if m not in (MO[a],MO[b])]) for key,Z in smp.items()})
    R['by model'][m]=o
json.dump(R,open('results/rv2_traces_%s.json'%which,'w'),indent=1);sh=lambda x:'%.1f [%.1f-%.1f]'%(100*x['est'],100*x['lo'],100*x['hi'])
for q,v in R['held out'].items():
    if '|0.5|' in q:print(q,'alarm',sh(v['alarm']),'fa',sh(v['false_alarm']),'worst %.1f'%(100*v['worst_false_alarm']),v['pairs'])
print(R['unchanged, model left out'])
for d,v in R['curves'].items():print(d,{x:round(100*y,1) for x,y in v.items() if x.startswith(('at','mean'))})
print({x:y for x,y in R['matched'].items() if not isinstance(y,dict)})
for d,v in R['matched'].items():
    if isinstance(v,dict):print(d,'preserved',sh(v['same settings']['preserved']),'loss',sh(v['same settings']['loss']),'diff',sh(v['same settings']['difference']),'| heldout',sh(v['without the model of A']['preserved']),sh(v['without the model of A']['loss']),'| auc',sh(v['auc']),'within %.2f'%v['auc within pairs'],'pauc',sh(v['partial auc 0-10%']))
if not SEC:print(json.dumps(R['by model'],indent=0)[:3500])
