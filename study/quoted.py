"""Helpers that turn result files into the text printed in the paper. Used to write the paper and by check_numbers.py."""
import json,re,os,numpy as np
from common import table
H=os.path.dirname(os.path.abspath(__file__));J=lambda f:json.load(open(os.path.join(H,f)))
P,W,RR,U=(J('results/rv_%s.json'%x) for x in ('procedure','power','rerun','uncertainty'));S,N,E=(J('results/rv_traces_%s.json'%x) for x in ('security','nano','r2e'));r1,r2,r3,r5=(J('results/rq%d.json'%i) for i in (1,2,3,5));LS=J('../literature/search.json')
pw,pc,sr,nr,US,UC,U4S,U4C,RW,HS=P['worlds'],P['classes'],S['replacement'],N['replacement'],U['unchanged_security'],U['unchanged_coding'],U['rerun_security'],U['rerun_coding'],RR['coding_whole_runs'],W['hidden_summary']
V2,R6=J('results/rv2_procedure.json'),J('results/rv2_runs.json');S2,N2=(J('results/rv2_traces_%s.json'%x) for x in ('security','nano'));T2,O2,O1='margins, T2','found loss, reruns in four','found loss, one stage 20';MA='without the model of A'
C=' calibrated';ST,PO,FP,WR,AN,OU='Stratified trace','Pooled trace','Fingerprint','Whole-run trace','Anchored trace','Outcome';TR=(ST,PO,FP,AN);PL='reruns in 4 only';NE=PL+', no early release';PLS=('reruns in all','reruns split',PL)
p=lambda x:'%.1f'%(100*x);q=lambda x:'%.0f'%(100*x);n=lambda x:'{:,}'.format(x).replace(',','{,}')
ci=lambda d:q(d['lo'])+'--'+q(d['hi']);e=lambda d:p(d['est'])+'\\% ['+ci(d)+']';a=lambda d:'%.2f [%.2f--%.2f]'%(d['auc'],d['lo'],d['hi'])
word=lambda i:'zero one two three four five six seven eight nine ten'.split()[int(i)]
def mind(k,al):T=table(k);return min(i-j for i in range(k+1) for j in range(i) if T[i,j]<=al)/k
def NA(d,c):return (S if d=='security' else N if d=='nano' else E)['natural']['bounds relative to the margin|'+c]
def ntests():return sum(open(os.path.join(H,f)).read().count('def test_') for f in ('test_gates.py','test_common.py'))
SET=(('Qwen3-32B, default','nano-agent-Qwen_Qwen3-32B'),('Qwen3-32B, 0','nano-agent-Qwen_Qwen3-32B-temp0'),('DeepSWE, default','nano-agent-agentica-org_DeepSWE-Preview'),('DeepSWE, 0','nano-agent-agentica-org_DeepSWE-Preview__temp0'),('Devstral-2, default','nano-agent-mistral_devstral-2512'),('Devstral-2, 0','nano-agent-mistral_devstral-2512__temp0'))
def wr():return [round(100*r5['unchanged_whole_run'][c]['whole_run_test']) for _,c in SET]
T=lambda rows:'\n'.join('\t\t'+' & '.join(r)+'\\\\' if isinstance(r,(list,tuple)) else '\t\t'+r for r in rows)
def rk(design,cls,metric,cond='recorded rates'):return V2[cond][cls+'|'+design][metric]['est']
def wd(design,world,metric):return V2['recorded rates'][world+'|'+design][metric]['est']
def H2(D,kind,det,how,lam='0.5'):return D['held out']['%s|%s|%s|%s'%(kind,lam,det,how)]
def _ex():return [(J('results/rq4_%s.json'%x),J('results/rv2_exact_%s.json'%x)) for x in ('security_q2_top4','coding_q8_top50')]
def exdiff():return max(abs(a[k]['alarm']-b[k]['alarm']) for a,b in _ex() for k in b if 'without correction' not in k)
def exmax():return max(b[k]['alarm'] for a,b in _ex() for k in b if '|unchanged|' in k and 'without correction' not in k)
def batch():return T([(l,'%.3f'%r5['batches'][c]['p_trace'],'run %d'%r5['batches'][c]['odd'][0] if r5['batches'][c]['odd'] else 'none','%.3f'%R6[c]['p_order_trace'],q(r5['unchanged_whole_run'][c]['task_test_4v4']),q(r5['unchanged_whole_run'][c]['whole_run_test'])) for l,c in SET])
def cal():
    f=lambda D,d:p(D['unchanged'][d]['nominal']['est'])+', '+p(D['unchanged'][d]['nominal']['worst']) if d in D['unchanged'] else '--'
    g=lambda D,d:p(D['unchanged, model left out'][d]['mean'])+', '+p(D['unchanged, model left out'][d]['worst']) if d in D['unchanged, model left out'] else '--'
    return T([(l,f(S,d),g(S2,d),f(N,d),g(N2,d)) for l,d in ((ST,ST),(PO,PO),(FP,FP),(WR,WR),(AN,AN),('Outcome test',OU))])
def matched():
    o=[]
    for l,d in ((ST,ST),(PO,PO),(FP,FP),(WR,WR),(AN,AN),('Outcome test',OU)):
        r=[l]
        for D,ci_ in ((S2,1),(N2,0)):
            z=D['matched'].get(d)
            if not z:r+=['--']*3;continue
            m=z['same settings'];r+=[p(m['preserved']['est']),p(m['loss']['est']),('%.2f [%.2f--%.2f]'%(z['auc']['est'],z['auc']['lo'],z['auc']['hi']) if ci_ else '%.2f'%z['auc']['est'])]
        o.append(r)
    return T(o)
def stress():
    o=[]
    for l,c in (('Recorded rates','recorded rates'),('Rates moved inward','independent'),('Own run effects 0.5','own run effects 0.5'),('Own run effects 1','own run effects 1'),('Shared run effects 1','shared run effects 1'),('Rates from posterior','rates from posterior'),(None,0),('Candidate shifted $-0.5$','candidate shifted -0.5'),('Candidate shifted $+0.5$','candidate shifted +0.5'),('Both shifted $-0.5$','both shifted -0.5'),(None,0),('$\\delta_g=5$ points','margin average 5'),('$\\delta_g=15$ points','margin average 15'),('$\\delta_\\ell=20$ points','margin scenario 20'),('$\\delta_\\ell=40$ points','margin scenario 40')):
        if l is None:o.append('\\midrule');continue
        a_,u=V2[c]['acceptable|'+T2],V2[c]['unacceptable|'+T2];o.append((l,p(a_['blocked']['est']),p(a_['worst_blocked']),p(u['released']['est']),p(u['worst_released']),p(rk(T2,'all','inconclusive',c)),'%.0f'%rk(T2,'all','runs',c)))
    return T(o)
def natural():
    o=[]
    for i,(d,l,k) in enumerate((('security','Security','($k=5$)'),('nano','Coding, nano-agent','($k=5$)'),('r2e','Coding, R2E-Gym','($k=3$)'))):
        if i:o.append('\\midrule')
        for j,c in enumerate(('acceptable','ambiguous','material')):
            z=NA(d,c);f=lambda x:p(z[x]['est'])+' ['+ci(z[x])+']';o.append(((l,k,'')[j],c,n(z['comparisons']),str(z['pairs']),f(ST),f(ST+C) if d!='r2e' else '--',f(AN+(C if d!='r2e' else '')),f(OU+(C if d!='r2e' else ''))))
    return T(o)
def auc():
    o=[]
    for D,l,L in ((S,'Security',(ST,PO,FP,AN,OU)),(N,'Coding, nano-agent',(ST,WR,AN,OU))):
        o.append(('\\midrule\n\t\t' if o else '')+'\\multicolumn{4}{@{}l}{\\emph{%s}}\\\\'%l)
        for d in L:
            z=D['auc'][d];s=d in (AN,OU);o.append((d,'--' if s else '%.2f'%z['any change']['auc'],'--' if s else a(z['large difference, estimate']),a(z['loss, established'])))
    return T(o)
def temp():
    o=[]
    for l,h,w in zip(('Qwen3-32B','DeepSWE-preview','Devstral-2'),r2['temperature_heldout'],r5['whole_run_test']):
        assert h['a']==w['a'];o.append((l,'$%+.2f$'%(-100*h['drop']),p(h['trace']),p(w['alarm_5v5']),p(h['outcome']),p(h['outcome_reverse'])))
    return T(o)
def sens():
    Lb=[('Reference','reference'),('Loss 5 points','loss 5'),('Loss 15 points','loss 15'),('Loss 20 points','loss 20'),('All pass rates 0.3','baseline 0.3'),('All pass rates 0.5','baseline 0.5'),('All pass rates 0.7','baseline 0.7'),('All pass rates 0.9','baseline 0.9'),('5 scenarios','scenarios 5'),('10 scenarios','scenarios 10'),('20 scenarios','scenarios 20'),('40 scenarios','scenarios 40'),('Loss spread evenly','spread evenly'),('Loss in two','in two scenarios'),('Dependence 0.25','dependence 0.25'),('Dependence 0.5','dependence 0.5'),('Dependence 1','dependence 1'),('Level 1\\%','level 0.01')]
    r=[(l,p(W['power'][k]['power30']),'%.0f'%W['power'][k]['runs80']) for l,k in Lb];m=len(r)//2;return T([x+y for x,y in zip(r[:m],r[m:])])
def release():return T([('%d points'%D if D else 'none',)+tuple(p(W['release']['%d|%d'%(D,k)]['regression'])+'\\,/\\,'+p(W['release']['%d|%d'%(D,k)]['passed']) for k in (5,10,20,30,50)) for D in (0,5,10,15,20,30)])
def holmt():return T([(l,p(W['scenario']['50'][m]['null']),p(W['scenario']['50'][m]['mixed']),p(W['scenario']['20'][m]['power30']),p(W['scenario']['50'][m]['power30'])) for l,m in (('Benjamini--Hochberg','BH'),('Holm','Holm'),('Global first, then Holm','global first, then Holm'),('Split level','split level'))])
def e2e():
    o=[];R0=V2['recorded rates'];f0=lambda x:'%.0f'%x
    for l,d in (('Earlier rule, one stage, 20 runs',O1),('Earlier rule, 10 runs, then 30 in four',O2),('Margins, one stage, 20 runs','margins, one stage 20'),('Margins, one stage, 40 runs','margins, one stage 40'),('Margins, one stage, 60 runs','margins, one stage 60'),('Margins, T1: 10, then 10 or 50','margins, T1'),('Margins, T2: 20, then 40',T2)):
        if d=='margins, one stage 20':o.append('\\midrule')
        a_,u,z=(R0[x+'|'+d] for x in ('acceptable','unacceptable','all'));e_=V2['edge'].get(d);o.append((l,p(a_['blocked']['est']),p(a_['worst_blocked']),p(a_['released']['est']),p(u['released']['est']),p(u['worst_released']),p(u['blocked']['est']),p(z['inconclusive']['est']),f0(a_['runs']['est']),f0(u['runs']['est']),f0(z['runs']['est']),p(e_['released_mean'])+' ('+p(e_['released_worst'])+')' if e_ else '--'))
    o.append('\\midrule')
    for l,d in (('Score','score'),('Score with tolerance','score with tolerance'),('Outcome test against zero','test against zero')):x,y=pc[d+'|acceptable'],pc[d+'|unacceptable'];o.append((l,p(x['blocked']['est']),'--',p(x['released']['est']),p(y['released']['est']),'--',p(y['blocked']['est']),'0.0','240','240','240','--'))
    return T(o)
# ---- third domain, other suites, supplement
TA,SU=J('results/rv3_tau.json'),J('results/rv3_suites.json');EX='experienced '
def ta(kind,det,how='calibrated',lam='0.5'):return TA['replacement'][kind+'|'+lam][det][how]['est']
def matched3():
    o=[]
    for l,d in ((ST,ST),(PO,PO),(FP,FP),(WR,WR),(AN,AN),('Outcome test',OU)):
        r=[l]
        for D,iv in ((S2,1),(N2,0)):
            z=D['matched'].get(d)
            if not z:r+=['--']*3;continue
            m=z['same settings'];r+=[p(m['preserved']['est']),p(m['loss']['est']),('%.2f [%.2f--%.2f]'%(z['auc']['est'],z['auc']['lo'],z['auc']['hi']) if iv else '%.2f'%z['auc']['est'])]
        z=TA['matched'].get(d);r+=[p(z['preserved']),p(z['loss']),'%.2f'%z['auc']['est']] if z else ['--']*3;o.append(r)
    return T(o)
COND_=(('Recorded rates','recorded rates'),('Rates moved inward','independent'),('Own run effects 0.5','own run effects 0.5'),('Own run effects 1','own run effects 1'),('Shared run effects 1','shared run effects 1'),('Rates from posterior','rates from posterior'),(None,0),('Candidate shifted $-0.5$','candidate shifted -0.5'),('Candidate shifted $+0.5$','candidate shifted +0.5'),('Both shifted $-0.5$','both shifted -0.5'))
MARG_=((None,0),('$\\delta_g=5$ points','margin average 5'),('$\\delta_g=15$ points','margin average 15'),('$\\delta_\\ell=20$ points','margin scenario 20'),('$\\delta_\\ell=40$ points','margin scenario 40'))
def stress2(full=False):
    o=[]
    for l,c in COND_+(MARG_ if full else ()):
        if l is None:o.append('\\midrule');continue
        g=lambda k,m,w:[p(V2[c][k+'|'+T2][m]['est']),p(V2[c][k+'|'+T2][w])];r=[l]+g('acceptable','blocked','worst_blocked')+g('unacceptable','released','worst_released')
        r+=(g(EX+'acceptable','blocked','worst_blocked') if full else [])+g(EX+'unacceptable','released','worst_released')+([p(rk(T2,'all','inconclusive',c)),'%.0f'%rk(T2,'all','runs',c)] if full else []);o.append(r)
    return T(o)
def cnt(cls,what,cond='recorded rates'):z=V2[cond][cls+'|'+T2];return n(z['count_'+what])+' of '+n(z['decisions'])
def suites():
    o=[]
    for l,s in (('Coding','coding (nano-agent)'),('Service, airline','customer service, airline'),('Service, retail','customer service, retail'),('Service, telecom','customer service, telecom')):
        r=[l]
        for d in (T2,O2):a_,u,z=(SU[s][k+'|'+d] for k in ('acceptable','unacceptable','all'));r+=[p(a_['blocked']['est']),p(u['released']['est']),p(z['inconclusive']['est']),'%.0f'%z['runs']['est']]
        o.append(r)
    return T(o)
def smax(d,cls,m):return max(SU[s][cls+'|'+d][m] if m.startswith('worst') else SU[s][cls+'|'+d][m]['est'] for s in SU)
def smin(d,cls,m):return min(SU[s][cls+'|'+d][m]['est'] for s in SU)
TM=(('Claude 3.7 Sonnet','claude-3-7-sonnet-20250219'),('GPT-4.1','gpt-4.1-2025-04-14'),('GPT-4.1 mini','gpt-4.1-mini-2025-04-14'),('o4-mini','o4-mini-2025-04-16'))
def taupass():return T([(l,)+tuple(p(TA['pass rates'][c][k]) for k in ('airline','retail','telecom','all','mixed_tasks')) for l,c in TM])
def taualarm():
    o=[]
    for d in (ST,PO,AN,OU):
        z=TA['unchanged'][d];o.append((d if d!=OU else 'Outcome test',p(z['trials']['mean']),p(z['random']['mean']))+tuple(p(ta('same outcome',d,h,l)) for l in ('0.25','0.5','1') for h in ('calibrated','held_out'))+tuple(p(ta('loss',d,'calibrated',l)) for l in ('0.25','0.5','1')))
    return T(o)
def policy():return T([(l,p(v['pass_old']),p(v['pass_new']),'$%.1f$ to $%.1f$'%(100*v['low'],100*v['high']),'%.3f'%v['trace_p'],'$%.1f$'%v['z_loss']) for l,c in TM if c in TA['policy'] for v in (TA['policy'][c],)])
def looks():
    L=V2['look constants'];f=lambda t:'%.4f'%L[t];return T([('T2','average','20 : 40','$\\sqrt{1/3},\\sqrt{2/3}$',f('0.333')),('T2','each scenario','20 : 40','$\\sqrt{1/3},\\sqrt{2/3}$',f('0.333')),('T1','average','10 : 10','$\\sqrt{1/2},\\sqrt{1/2}$',f('0.500')),('T1','each scenario','10 : 50','$\\sqrt{1/6},\\sqrt{5/6}$',f('0.167'))])
WO=json.load(open(os.path.join(H,'results/rv3_worst.json')))
def stab(label):
    """number of a table in the supplement, by order of appearance"""
    s=re.sub(r'\\begin\{figure.*?\\end\{figure\*?\}','',open(os.path.join(H,'../paper/source/S.tex'),encoding='utf-8').read(),flags=re.S);return 1+re.findall(r'\\caption\{.*?\\label\{([^}]*)\}',s).index(label)
