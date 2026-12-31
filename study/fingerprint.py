"""AgentAssay's 14 fingerprint dimensions, written from the published definition (arXiv:2603.02601, Definition 7.1; repository
qualixar/agentassay, commit 7da9a259). No code was copied and the tool itself was not run.
Mapping of our traces: one step per assistant message ('llm') and one per tool call ('tool'); a tool step is an error if its exit code is
not zero or it timed out; output = text of the last assistant message; tokens and time are the trace totals."""
import json,glob,os,sys,csv,math,collections as C,numpy as np
NAMES='tool_entropy tool_count unique_tools_ratio step_count max_chain_depth backtrack_ratio output_length_log has_structured_output sequence_complexity reasoning_depth error_rate recovery_rate tokens_per_step duration_per_step'.split()
def text(m):
    k=m.get('content') or '';return k if isinstance(k,str) else ''.join(str(b.get('text') or '') for b in k if b.get('type')=='text')
def vector(d):
    steps=[];res={m.get('tool_call_id'):m.get('content') for m in d['history'] if m['role']=='tool'};last=''
    for m in d['history']:
        if m['role']!='assistant':continue
        last=text(m);steps.append(('llm',None,len(last),False))
        for t in m.get('tool_calls') or []:
            f=t.get('function',t);c=res.get(t.get('id'));c=c if isinstance(c,str) else ''.join(str(b.get('text') or '') for b in c or [] if isinstance(b,dict))
            try:j=json.loads(c);e=bool(j.get('timed_out')) or j.get('exit_code') not in (0,None)
            except Exception:e=False
            steps.append(('tool',f.get('name'),len(str(f.get('arguments'))),e))
    n=max(1,len(steps));tools=[s[1] for s in steps if s[0]=='tool'];cnt=C.Counter(tools);N=len(tools);h=-sum(v/N*math.log2(v/N) for v in cnt.values()) if N else 0
    run=best=back=0
    for i,s in enumerate(steps):
        run=run+1 if s[0]=='tool' else 0;best=max(best,run);back+=i>0 and s[0]=='tool'==steps[i-1][0] and s[1]==steps[i-1][1]
    err=[i for i,s in enumerate(steps) if s[3]];rec=sum(i+1<len(steps) and not steps[i+1][3] for i in err)/len(err) if err else 0;big=list(zip(tools,tools[1:]))
    t=d['timing'];dur=(t.get('total_llm_ms_raw') or 0)+(t.get('total_tool_ms_raw') or 0);tok=d.get('total_tokens') or 0
    return [h/math.log2(len(cnt)) if len(cnt)>1 else 0,math.log1p(N),len(cnt)/N if N else 0,math.log1p(len(steps)),best/n,back/n,math.log1p(len(last)),0.,len(set(big))/len(big) if big else 0,math.log1p(sum(s[2] for s in steps)/n),len(err)/n,rec,math.log1p(tok/n),math.log1p(dur/n)]
if __name__=='__main__':
    import gates as G
    old=G.C.defaultdict(list);R=[]
    for p in glob.glob(G.SEC+'/*_static_traces/**/*.json',recursive=True):       # same file order as the feature script
        d=json.load(open(p,encoding='utf-8'));R.append([os.path.basename(os.path.dirname(p)),d['scenario'],'_'.join(os.path.basename(p).split('_')[-4:-1]) ,d['turns'],int(bool(d['success']) and d['turns']<=20)]+vector(d))
    w=csv.writer(open(os.path.join(G.HERE,'data','security_fingerprints.csv'),'w',newline=''));w.writerow(['cfg','scen','start','turns','succ20']+NAMES);w.writerows(R)
    q=list(csv.DictReader(open(os.path.join(G.HERE,'data','security_trace_features.csv'),encoding='utf-8')));print(len(R),'same order as the feature file:',all((r[0],r[1],str(r[3]),str(r[4]))==(x['cfg'],x['scen'],x['turns'],x['succ20']) for r,x in zip(R,q)));print(R[0]);print(np.array([r[5:] for r in R]).std(0).round(3))
