"""Downloads the 14 result files of tau2-bench used in REVISION_PLAN_3 (part D) at a fixed commit and records their hashes. Data only."""
import os,hashlib,urllib.request as u,concurrent.futures as cf
C='9826b62bc1ef4d00e70339c0d84a083d7e35ec79';B='https://raw.githubusercontent.com/sierra-research/tau2-bench/%s/data/tau2/results/final/'%C;D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data_tau2');os.makedirs(D,exist_ok=True)
M={'claude-3-7-sonnet-20250219':'default','gpt-4.1-2025-04-14':'default','gpt-4.1-mini-2025-04-14':'base','o4-mini-2025-04-16':'default'}
F=['%s_%s_%s_gpt-4.1-2025-04-14_4trials.json'%(m,t,a) for m,a in M.items() for t in ('airline','retail','telecom')]+['%s_telecom-workflow_default_gpt-4.1-2025-04-14_4trials.json'%m for m in ('gpt-4.1-2025-04-14','o4-mini-2025-04-16')]
def get(f):
    p=os.path.join(D,f)
    if not os.path.exists(p):
        u.urlretrieve(B+f,p+'.part');os.replace(p+'.part',p)
    return f,os.path.getsize(p),hashlib.sha256(open(p,'rb').read()).hexdigest()
if __name__=='__main__':
    with cf.ThreadPoolExecutor(5) as e:R=list(e.map(get,F))
    open(os.path.join(D,'SOURCE.txt'),'w').write('Source: github.com/sierra-research/tau2-bench, commit %s, data/tau2/results/final, MIT licence\n'%C+''.join('%s  %d  %s\n'%(h,s,f) for f,s,h in R));print(open(os.path.join(D,'SOURCE.txt')).read())
