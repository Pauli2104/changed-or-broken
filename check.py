"""Quick check of this repository: hashes of the analysis plans and all unit tests, in parallel. No agent, no API key, no download.
usage: python check.py [parallel jobs]"""
import concurrent.futures as cf,hashlib,os,re,subprocess,sys
R=os.path.dirname(os.path.abspath(__file__));J=int(sys.argv[1]) if len(sys.argv)>1 else max(1,min(6,(os.cpu_count() or 2)-1));bad=0
S=os.path.join(R,'study');P=sorted(f[:-7] for f in os.listdir(S) if f.endswith('.sha256'))
for p in P:
    last=[l.split()[0] for l in open(os.path.join(S,p+'.sha256'),encoding='utf-8') if l.strip()][-1]      # the last line belongs to the final version of a plan
    ok=hashlib.sha256(open(os.path.join(S,p+'.md'),'rb').read()).hexdigest()==last;bad+=not ok;print('%-28s %s'%(p,'hash ok' if ok else 'HASH DIFFERS'))
E=os.path.join(R,'experiment','code');T=[];c=None
for l in open(os.path.join(E,'tests','test_offline.py'),encoding='utf-8'):      # every test of the experiment in its own process
    m=re.match(r'class (\w+)',l);c=m[1] if m else c;m=re.match(r'    (?:async )?def (test_\w+)',l)
    if m:T.append((E,['-m','unittest','test_offline.%s.%s'%(c,m[1])],m[1]))
T=[(S,[f],f) for f in ('test_gates.py','test_common.py')]+T
def run(t):
    env=dict(os.environ,PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=os.path.join(E,'tests'))
    r=subprocess.run([sys.executable,'-W','ignore']+t[1],cwd=t[0],env=env,capture_output=True,text=True,encoding='utf-8');n=re.search(r'Ran (\d+) test',r.stderr);s=re.search(r'skipped=(\d+)',r.stderr);return t[2],r,int(n[1]) if n else 0,int(s[1]) if s else 0
n=k=0
with cf.ThreadPoolExecutor(J) as ex:
    for name,r,a,s in ex.map(run,T):
        n+=a;k+=s;f=r.returncode!=0 or a==0;bad+=f
        if f:print('FAILED',name);print(r.stderr[-1500:])
print('%d unit tests, %d skipped (public data not found)'%(n,k) if k else '%d unit tests'%n)
print('all checks passed' if not bad else '%d problems'%bad);sys.exit(bool(bad))
