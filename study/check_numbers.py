"""Checks the numbers printed in the paper.
1. quoted_numbers.json: every number that was filled in from a result file is computed again and must stand in its place in the text.
2. Statements written by hand are compared with the results or the data.
3. Every other number with a decimal point is listed as 'not covered', so that a person can look at it."""
import json,os,re,sys,csv,collections as K,numpy as np
H=os.path.dirname(os.path.abspath(__file__));os.chdir(H);sys.path.insert(0,H);import quoted as Q,gates as G
R=lambda n:json.load(open(os.path.join(H,'results',n+'.json')))
norm=lambda t:re.sub(r'\s+',' ',t)
RD=lambda f:norm('\n'.join(l for l in open(os.path.join(H,'..','paper',f),encoding='utf-8').read().split('\n') if not l.lstrip().startswith('%')))
T0,T1=RD('paper.tex'),RD('supplement.tex');T=T0+' '+T1;cov=np.zeros(len(T),bool);bad=[];n=0
def mark(s,name,once=False):
    i=T.find(s);
    if i<0:bad.append((name,s));return
    while i>=0:cov[i:i+len(s)]=True;i=-1 if once else T.find(s,i+1)
for u in json.load(open('quoted_numbers.json')):
    v=str(eval(u['expr'],vars(Q)));n+=max(1,len(re.findall(r'\d+(?:\{,\}\d+)*(?:\.\d+)?',v)))
    if v!=u['text']:bad.append((u['expr'],'was '+u['text']+' now '+v))
    c=norm(u['context']).strip();assert norm(v).strip() in c,u;mark(c,u['expr'])
def ck(name,vals,text,d=1):
    global n;vals=vals if isinstance(vals,(list,tuple)) else [vals];n+=len(vals);mark(text.format(*['%.*f'%(d,v+1e-9) if isinstance(v,float) else str(v) for v in vals]),name)
def ok(name,c):
    global n;n+=1
    if not c:bad.append((name,'condition is false'))
p=lambda x:100*x;P,W,RR,S,N,E,r1,r2,r3,r5=Q.P,Q.W,Q.RR,Q.S,Q.N,Q.E,Q.r1,Q.r2,Q.r3,Q.r5
Z=G.security();c=[p(v[1].mean()) for v in Z.values()];ck('capability',[min(c),max(c)],'ranges from {}\\% to {}\\%',0)
D=K.defaultdict(list)
for r in csv.DictReader(open(os.path.join(H,'data','coding_trace_features.csv'))):D[r['cfg'],int(r['run'])].append(float(r['turns']))
nt=sum(map(len,D.values()));ok('traces',nt==39000 and nt+sum(v[1].size for v in Z.values())+5360==45800 and 'on 45,800 recorded traces' in T);k1,k2=Q.SET[4][1],Q.SET[5][1];mt=lambda c,r:float(np.mean(D[c,r]))
ck('turns',[mt(k1,5),mt(k2,9)],'means of {} and {} against');ck('turns2',[min(mt(k1,r) for r in range(10) if r!=5),min(mt(k2,r) for r in range(10) if r!=9)],'at least {} and {} in the other')
ok('new failure coding',r1['summary']['coding k=5']['new_failure']['lo']==1)
sm=[k for k,v in S['order'].items() if v['p_trace']==min(x['p_trace'] for x in S['order'].values())][0];ok('same version sets the critical value',S['critical'][Q.ST]['version']==sm)
o=sorted((v['p_outcome'] for v in S['order'].values() if v['p_outcome'] is not None));ok('order',len(o)==11 and o[0]*11>.05 and 12*S['order'][sm]['p_trace']<.05)
for d,x in (('security',S),('nano',N)):
    ch=x['natural']
    for rule in ('bounds relative to the margin','old rule','estimate only'):
        for cl in ('acceptable','ambiguous','material'):
            z=ch.get(rule+'|'+cl)
            if z and d=='security':ok('security: all alarms',all(z[t+s]['est']==1 for t in (Q.ST,Q.PO,Q.FP) for s in ('',Q.C)))
a,o_=[Q.NA('security',c) for c in ('material','acceptable')];ok('anchored',a[Q.AN+Q.C]['est']<a[Q.OU+Q.C]['est'] and o_[Q.AN+Q.C]['est']>o_[Q.OU+Q.C]['est'])
ok('AUC intervals include one half',all(v['lo']<.5<v['hi'] for v in (S['auc'][Q.ST]['large difference, estimate'],N['auc'][Q.ST]['large difference, estimate'],S['auc'][Q.ST]['loss, established'],N['auc'][Q.WR]['loss, established'],E['auc'][Q.ST]['loss, established'])))
t=r2['temperature_nano'];h=r2['temperature_heldout'];ck('E2',float(p(np.mean([r['outcome'] for r in t]))),'alarmed in {}\\% of comparisons, above');ck('E2 table',float(p(np.mean([r['outcome'] for r in t]))),'outcome alarms {}\\% on average');ck('E2 held out',float(np.mean([p(r[g]) for r in h for g in ('outcome','outcome_reverse')])),'average was {}\\%');ok('E2 trace',.545<=min(r['trace'] for r in t)<.56);ck('E2 min',[],'at least 55\\% in all six')
ck('temperature size',max(abs(p(r['drop'])) for r in h),'pass rate by {} points or less');ck('whole-run p',[x['p_all_runs'] for x in r5['whole_run_test']],'($p={}$, {} and {})',3)
O,_,_=G.coding()[1],0,0;names=list(O);f=[(x,y) for x in names for y in names if y==x+'__temp0' or y==x+'-temp0' or y==x+'_temp0'];dr=[(float(O[x].mean()-O[y].mean()),x,y) for x,y in f if x.startswith('r2e')];d,x,y=max(dr);A,B=O[x],O[y]
se=np.sqrt((A.var(1,ddof=1)/10+B.var(1,ddof=1)/10).sum())/500;ok('DeepSWE pair','DeepSWE' in x);ck('r2e loss',p(d),'pass rate by {} points. The outcome');ck('r2e bounds',[float(p(d-1.6449*se)),float(p(d+1.6449*se))],'bounds ({} to {} points)')
pr=r2['prompts'];ck('prompts',[p(pr['by_label']['none']['turns']),p(pr['by_label']['none']['outcome'])],'turns alarmed in {}\\% and the outcome test in {}\\%');ok('24 pairs',len(pr['rows'])==24);dd=sorted(p(r['drop']) for r in pr['rows'])[-2:];ck('prompt losses',dd,'lost {} and {} points')
u=lambda d,x,k,g='power':p(r3[d]['%g|%d'%(x,k)][g]);ck('power',[u('security',.1,5),u('security',.1,20),u('security',.1,30)],'in {}\\% of cases with five runs per scenario, {}\\% with 20 and {}\\% with 30');ck('power c',[u('coding',.02,5),u('coding',.03,5)],'2-point loss in {}\\% and a 3-point loss in {}\\%')
ck('pairs',[r3['security']['%g|5'%x]['pairs'] for x in (.05,.1,.15,.2)],'{}, {}, {} and {} pairs for security');ck('pairs c',[r3['coding']['%g|5'%x]['pairs'] for x in (.01,.02,.03,.05)],'{}, {}, {} and {} for coding')
l=W['hidden_summary'];L=[-p(v) for v in l['Holm']['losses']];ck('hidden',[min(L),max(L)],'losses of {} to {} points',0);ok('hidden BH',l['BH']['found']==l['Holm']['found']==6 and l['BH']['losses']==l['Holm']['losses'] and l['global first, then Holm']['found']==0)
F=[R('rq4_security_q2_top4'),R('rq4_coding_q8_top50')];x=[p(f['busy|changed|trace shift']['alarm']) for f in F];y=[p(f['busy|changed|outcome']['alarm']) for f in F];ck('E4',[x[0],y[0],x[1],y[1]],'Security {}\\% vs.\\ {}\\%; coding {}\\% vs.\\ {}\\%')
ok('rerun intervals belong to the same rates',all(abs(Q.U4S[k]['est']-F[0][k]['alarm'])<5e-4 for k in Q.U4S if '|changed|' in k) and all(abs(Q.U4C[k]['est']-F[1][k]['alarm'])<5e-4 for k in Q.U4C if '|changed|' in k))
M=[p(f['%s|unchanged|%s'%(w,g)]['alarm']) for f in F for w in ('quiet','busy') for g in ('outcome','trace shift','anchored trace','known location','uniform, one stage')];ck('false alarms',max(M),'at or below {}\\% for every rule')
V15=R('rq4_coding_q15_top50');ck('15 tasks',[p(V15['busy|changed|outcome']['alarm']),p(V15['busy|changed|trace shift']['alarm'])],'outcome detected {}\\% there and trace shift {}\\%')
for f in os.listdir('results'):
    if f.startswith('rq4_') and f.endswith('.json'):v=R(f[:-5]);ok(f,v['busy|changed|outcome']['alarm']>=v['busy|changed|trace shift']['alarm'])
q=r2;A=[q['natural_'+d]['auc']['trace_distance']+1e-9 for d in ('security','nano','r2e')];ck('E3',A,'AUC {}, {} and {}',2);s=r1['summary'];ck('E1',[p(s['security k=5']['stratified']['mean']),p(s['coding k=5']['stratified']['mean']),p(s['security k=5']['trace_within']['mean']),p(s['coding k=5']['trace_paired']['mean'])],'Outcome test {}\\% and {}\\%; trace test {}\\% (security) but {}\\% (coding)')
ok('E3 now above the limit',N['auc'][Q.ST]['loss, established']['auc']>.70)
g=P['trace_gate'];ok('trace gate',g[[k for k in g if k!='unchanged'][0]]['est']==1);ok('30 points always blocked',all(P['worlds']['loss 30|'+d]['blocked']['est']>.995 for d in ('one stage',Q.PL,Q.NE)));ok('coding unchanged never blocked',P['coding']['recorded unchanged|5']['blocked']['est']==0==P['coding']['recorded unchanged|2+3']['blocked']['est'])
ok('fewest false releases',min(P['classes'],key=lambda k:P['classes'][k]['released']['est'] if k.endswith('|unacceptable') else 9)==Q.NE+'|unacceptable')
rel=W['release'];ok('exactly at the margin',max(rel['10|%d'%k]['regression'] for k in (5,10,20,30,50))<.05);z3=W['scenario']['50'];ok('30-point local loss needs more than 50 runs',z3['Holm']['power30']<.8)
import hashlib
h=lambda b:hashlib.sha256(b).hexdigest();a1=open('ANALYSIS_PLAN.md','rb').read();s_=[l.split()[0] for l in open('ANALYSIS_PLAN.sha256')];cut=a1.index(b'\n## Addendum, same day')
ok('first plan, with and without its addendum',s_==[h(a1[:cut]),h(a1)]);ok('second plan',open('REVISION_PLAN.sha256').read().split()[0]==h(open('REVISION_PLAN.md','rb').read()));ok('third plan',open('REVISION_PLAN_2.sha256').read().split()[0]==h(open('REVISION_PLAN_2.md','rb').read()))
# third domain, other suites, supplement
for f in ('REVISION_PLAN_3','REVISION_PLAN_3_ADDENDUM'):ok(f,open(f+'.sha256').read().split()[0]==h(open(f+'.md','rb').read()))
TA,SU,V_=Q.TA,Q.SU,Q.V2;tr=list(csv.DictReader(open('data/tau_trace_features.csv',encoding='utf-8')));ok('customer service runs',len(tr)==5360 and '5{,}360 in 6 settings' in T and len({(r['cfg'],r['set']=='telecom-workflow') for r in tr})==6 and sum(TA['tasks'].values())==278 and sum(TA['tasks left out'].values())==0)
ok('V1',max(TA['unchanged']['Outcome'][k]['mean'] for k in ('trials','random'))<=.05);ok('V2',Q.ta('same outcome',Q.ST)>=.5 and Q.ta('same outcome',Q.OU)<=.1 and Q.ta('same outcome',Q.ST,'held_out')==Q.ta('same outcome',Q.ST));ok('V3',all(.4<=TA['matched'][d]['auc']['est']<=.6 for d in (Q.ST,Q.PO)) and TA['matched'][Q.OU]['auc']['est']>.8 and TA['matched']['pairs']==12);ok('V4',all(v['trace_p']==.001 and v['high']<0 for v in TA['policy'].values()) and len(TA['policy'])==2);ok('V5',max(Q.smax(Q.T2,c,m) for c,m in (('acceptable','blocked'),('unacceptable','released')))<=.05)
ok('mean errors under run effects',all(V_[c][k+'|'+Q.T2][m]['est']<.01 for c in V_ if 'run effects' in c for k,m in (('acceptable','blocked'),('unacceptable','released'))));ok('experienced classes keep the level',all(V_[c][Q.EX+k+'|'+Q.T2][m]['est']<.01 for c in V_ if 'shifted' in c for k,m in (('acceptable','blocked'),('unacceptable','released'))))
ok('zero blocks: 95% limit',1-.05**(1/V_['recorded rates']['acceptable|'+Q.T2]['decisions'])<1e-4 and V_['recorded rates']['acceptable|'+Q.T2]['count_blocked']==0);ok('worst pair again',all(Q.WO[c]['reference']['first_worst']==V_[c]['unacceptable|'+Q.T2]['worst_released'] for c in Q.WO) and Q.WO['recorded rates']['reference']['worst']<.05<Q.WO['own run effects 1']['reference']['worst'] and '25 highest again with 6{,}000 fresh' in T);ok('devstral p',all(r5['batches'][c]['p_trace']<=.0011 for _,c in Q.SET[4:]))
ok('two times the runs',all(1.9<SU[s]['all|'+Q.T2]['runs']['est']/SU[s]['all|'+Q.O2]['runs']['est']<2.4 for s in SU));ok('eligible pairs','48 of 58 security pairs and 4 of 10 coding pairs' in T0)
aux=open('../paper/supplement.aux',encoding='utf-8').read();LB=dict(re.findall(r'newlabel\{([^}]*)\}\{\{(S\d+)\}',aux));ok('numbers of the supplement',LB['s:stress']=='S%d'%Q.stab('s:stress') and LB['tab:expect']=='S%d'%Q.stab('tab:expect') and LB['fig:curves']=='S1')
for s_,l_ in (('S1','s:exact'),('S2','s:unchanged'),('S3','s:meaning'),('S5','s:cost'),('S6','s:reruns')):ok('section '+s_,LB[l_]==s_ and 'Section~'+s_ in T0)
ax=open('../paper/paper.aux',encoding='utf-8').read();LP=dict(re.findall(r'newlabel\{([^}]*)\}\{\{([^}]*)\}',ax));ok('paper numbers named in the supplement',(LP['fig:unchanged'],LP['fig:power'],LP['prop:two'],LP['eq:cmh'],LP['eq:rule'],LP['tab:suites'],LP['sec:cal'].split('-')[-1])==('2','4','1','2','3','VII','D'))
# release rule with margins, held-out calibration, matched samples, stress tests
V,S2,N2,R6=Q.V2,Q.S2,Q.N2,Q.R6;T2=Q.T2;ST_,WR_,AN_,OU_=Q.ST,Q.WR,Q.AN,Q.OU
ck('look constant',[V['look constants']['0.333']],'constant for two looks ({} for',3);ck('look constant, table',[V['look constants']['0.333']],'$Z\\ge {}$',3);ck('two equal looks',[V['look constants']['0.500'],V['look constants']['0.333']],'{} for equal stages, {} if the first look',3)
ok('five designs of the margin rule',sum(k.startswith('all|margins') for k in V['recorded rates'])==5)
pt=sorted(R6[c]['p_order_trace'] for _,c in Q.SET);ok('drift in traces',sum(x<.05 for x in pt)==3 and pt[0]*6>=.05);po=sorted(v['p_order_outcome'] for v in R6.values());ok('drift in outcomes',len(po)==12 and po[0]*12>=.05)
ok('order of the detectors over the whole range',all(min(a-b for a,b in zip(D['curves'][x]['same outcome|0.5'],D['curves'][y]['same outcome|0.5']))>=0 for D,x in ((S2,ST_),(N2,WR_)) for y in (AN_,OU_)) and all(min(a-b for a,b in zip(D['curves'][AN_]['same outcome|0.5'],D['curves'][OU_]['same outcome|0.5']))>=0 for D in (S2,N2)))
ok('devstral has the held-out failure',N2['by model']['Devstral-2'][ST_]['unchanged_nominal']>.5);ok('coding matched arms at 100%',all(N2['matched'][d]['same settings'][m]['est']==1 for d in (ST_,WR_,AN_) for m in ('preserved','loss')))
ok('matched trace AUC near one half',all(abs(D['matched'][d]['auc']['est']-.5)<.03 for D in (S2,N2) for d in (ST_,Q.PO,WR_) if d in D['matched']));ok('claim not withdrawn',min(Q.H2(S2,'same outcome',ST_,Q.MA)['alarm']['est'],Q.H2(N2,'same outcome',WR_,Q.MA)['alarm']['est'])>.2)
ok('scenario tests keep their level',max(v for k,v in V['size'].items() if 'one of' not in k)<=.05+1e-9);ok('risks low if assumptions change moderately',all(V[c][k+'|'+T2][m]['est']<.01 for c in ('independent','own run effects 0.5','own run effects 1','shared run effects 1','both shifted -0.5','rates from posterior','margin average 5','margin average 15','margin scenario 20','margin scenario 40') for k,m in (('acceptable','blocked'),('unacceptable','released'))))
ok('simple rules always decide',all(abs(P['classes'][d+'|'+c]['blocked']['est']+P['classes'][d+'|'+c]['released']['est']-1)<1e-9 for d in ('score','score with tolerance','test against zero') for c in ('acceptable','unacceptable')))
ok('30 points blocked by the margin rule',all(V['recorded rates']['loss 30|'+d]['blocked']['est']>.995 for d in (T2,Q.O1,Q.O2)));ok('same classes in both simulations',all(P['classes']['one stage|'+c]['n']==V['recorded rates'][c+'|'+T2]['n'] for c in ('acceptable','unacceptable')))
mark('AUC 0.55, 0.69 and 0.53, as planned','E3 row')
b,e=T.find('\\begin{abstract}'),T.find('\\section*{Data Availability}');left=[(m.group(),T[max(0,m.start()-45):m.end()+20]) for m in re.finditer(r'(?<![\w.{\-])\d+\.\d+(?![\w.]*(?:\\columnwidth|\\textwidth|mm|pt))',T) if (b<m.start()<e or m.start()>len(T0)) and not cov[m.start()]]
print(n,'numbers and statements checked;',len(bad),'problems');[print('  ',x) for x in bad]
if '-v' in sys.argv or left:print(len(left),'decimal numbers not covered by a check:');[print('  ',x) for x in left]
