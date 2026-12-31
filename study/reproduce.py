"""Runs every analysis again in a separate folder and compares the results with the stored ones. Nothing in this folder is changed.
usage: python reproduce.py <empty or new work folder> [parallel jobs, default 4]
The coding features are taken from data/coding_trace_features.csv; stream_coding_traces.py makes that file from the public traces."""
import sys,os,shutil,subprocess,time,json,hashlib,concurrent.futures as cf
H=os.path.dirname(os.path.abspath(__file__));W=os.path.abspath(sys.argv[1]);J=int(sys.argv[2]) if len(sys.argv)>2 else 4
if os.path.exists(W) and os.listdir(W):sys.exit('the work folder is not empty')
S=os.path.join(W,'study');shutil.copytree(H,S,ignore=shutil.ignore_patterns('__pycache__','data_tau2'));shutil.copytree(os.path.join(H,'..','literature'),os.path.join(W,'literature'));shutil.copytree(os.path.join(H,'..','pilot'),os.path.join(W,'pilot'));os.makedirs(os.path.join(W,'paper','figures'))
PAPER=os.path.isfile(os.path.join(H,'..','paper','paper.tex'))   # the public repository has no manuscript: then the numbers in the text are not checked
if PAPER:[shutil.copy(os.path.join(H,'..','paper',f),os.path.join(W,'paper')) for f in ('paper.tex','supplement.tex','paper.aux','supplement.aux')];shutil.copytree(os.path.join(H,'..','paper','source'),os.path.join(W,'paper','source'))
import importlib.util;D=os.path.abspath(os.environ.get('PRIVESC_DATA') or os.path.join(H,'..','..','dataset','privesc-llm-evals'))
if not os.path.isdir(D):sys.exit('security data not found, see README: set PRIVESC_DATA')
TD=os.path.abspath(os.environ.get('TAU2_DATA') or os.path.join(H,'data_tau2'));RAW=os.path.isdir(TD)   # without the raw customer-service files (fetch_tau2.py) the stored features are used
env=dict(os.environ,PRIVESC_DATA=D,TAU2_DATA=TD,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONUTF8='1')
for f in os.listdir(os.path.join(S,'results')):os.remove(os.path.join(S,'results',f))     # in the copy only: every result must be made again
os.remove(os.path.join(S,'data','security_fingerprints.csv'));os.remove(os.path.join(S,'data','security_trace_features.csv'))
if RAW:os.remove(os.path.join(S,'data','tau_trace_features.csv'))
def run(c):
    t=time.time();r=subprocess.run([sys.executable,'-W','ignore']+c.split('~'),cwd=S,env=env,capture_output=True,text=True,encoding='utf-8');print('%-55s exit %d  %4.0f s'%(c.replace('~',' ').replace(D,'<data>'),r.returncode,time.time()-t),flush=True)
    if r.returncode:print(r.stderr[-1500:])
    return c,r
def stage(L):
    with cf.ThreadPoolExecutor(J) as ex:
        o=list(ex.map(run,L))
    if any(r.returncode for _,r in o):sys.exit('stopped')
    return o
stage(['../pilot/extract_security_features.py~'+D+'~data/security_trace_features.csv']+(['tau_features.py'] if RAW else []));stage(['fingerprint.py'])
stage(['rv2_procedure.py~2','rv3_tau.py','rv3_suites.py~2','rv3_worst.py~2','rv2_traces.py~security','rv2_traces.py~nano','rv2_runs.py','rq4_allocation.py~security~2~4~6~60~exact','rq4_allocation.py~coding~8~50~5~100~exact','rv_procedure.py','rv_traces.py~security','rv_traces.py~nano','rq4_allocation.py~coding~15~50~5~100','rq4_allocation.py~coding~8~50~5~100','rq4_allocation.py~coding~8~25~10~100','rq2_meaning.py','rq1_unchanged.py','rq5_batches.py','rq3_cost.py','rv_power.py','rv_rerun.py','rv_traces.py~r2e']+['rq4_allocation.py~security~'+x for x in ('2~4~6~60','1~4~6~60','3~4~6~60','2~2~12~60','2~6~4~60')])
stage(['rv_uncertainty.py']);o=stage(['make_figures.py','test_gates.py','test_common.py']+(['check_numbers.py'] if PAPER else []))
for c,r in o:print(c,'->',(r.stdout+r.stderr).strip().split('\n')[-1 if 'test' in c else 0])
def diff(a,b,p=''):
    """differences between two results; keys that exist only in the new result are allowed"""
    if isinstance(a,dict):return [d for k in a for d in (diff(a[k],b[k],p+'/'+k) if k in b else [p+'/'+k+' missing'])]
    if isinstance(a,list):return [p+' length'] if len(a)!=len(b) else [d for i,(x,y) in enumerate(zip(a,b)) for d in diff(x,y,p+'/%d'%i)]
    if isinstance(a,float) and isinstance(b,(int,float)):return [] if abs(a-b)<=1e-9*max(1,abs(a)) or (a!=a and b!=b) else ['%s %r %r'%(p,a,b)]
    return [] if a==b else ['%s %r %r'%(p,a,b)]
n=0
for f in sorted(os.listdir(os.path.join(H,'results'))):
    if f.endswith('.json'):
        d=diff(json.load(open(os.path.join(H,'results',f))),json.load(open(os.path.join(S,'results',f))));n+=bool(d);print('%-32s %s'%(f,'identical' if not d else '%d differences, first: %s'%(len(d),d[0])))
for f in ('security_trace_features.csv','security_fingerprints.csv','tau_trace_features.csv'):
    x=[open(os.path.join(q,'data',f),encoding='utf-8').read() for q in (H,S)];n+=x[0]!=x[1];print('%-32s %s'%(f,'identical' if x[0]==x[1] else 'DIFFERENT'))
print('all results reproduced' if not n else '%d files differ'%n);sys.exit(bool(n))
