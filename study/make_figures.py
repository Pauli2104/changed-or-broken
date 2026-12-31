"""Draws every data figure of the paper from results/*.json."""
import json,os,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__));R=lambda n:json.load(open(os.path.join(H,'results',n+'.json')));OUT=os.path.join(H,'..','paper','figures')
INK,SEC,GRID,AX='#191919','#666666','#e7e7e7','#c2c2c2';BLUE,ORANGE,AQUA='#257de0','#f47230','#00b894'
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Helvetica','DejaVu Sans'],'font.size':7.5,'axes.edgecolor':AX,'axes.linewidth':.6,'axes.labelcolor':INK,'xtick.color':SEC,'ytick.color':SEC,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':7.5,'axes.titleweight':'bold','xtick.major.size':2,'ytick.major.size':0,'pdf.fonttype':42,'legend.frameon':False,'legend.fontsize':7})
def save(f,n):f.savefig(os.path.join(OUT,n+'.pdf'),bbox_inches='tight',pad_inches=.02);f.savefig(os.path.join(OUT,n+'.png'),dpi=200,bbox_inches='tight',pad_inches=.02);plt.close(f)
# 1 unchanged versions: mean and range over versions
r=R('rq1')['summary'];G=[('score','Score'),('tolerance','Score with tolerance'),('new_failure','Any new failure'),('pooled','Pooled outcome'),('stratified','Stratified outcome'),('trace_pooled','Pooled trace'),('t','Stratified trace')]
f,ax=plt.subplots(1,2,figsize=(3.5,1.95),sharey=True,layout='constrained')
for a,(k,t,tr) in zip(ax,(('security k=5','Security (12 versions)','trace_within'),('coding k=5','Coding (12 settings)','trace_paired'))):
    for i,(g,_) in enumerate(G):
        v=r[k][tr if g=='t' else g];c=ORANGE if g in('t','trace_pooled') else BLUE;a.plot([100*v['lo'],100*v['hi']],[-i,-i],color=c,lw=1.6,alpha=.45,solid_capstyle='round');a.plot(100*v['mean'],-i,'o',color=c,ms=5,mec='white',mew=.8)
    a.axvline(5,color=INK,lw=.7,ls=(0,(3,2)));a.set_title(t,loc='left');a.set_xlim(-3,103);a.set_xticks([0,50,100]);a.set_xticklabels(['0','50','100%']);a.set_axisbelow(True);a.grid(axis='x',color=GRID,lw=.5)
ax[0].set_yticks([-i for i in range(len(G))]);ax[0].set_yticklabels([n for _,n in G],color=INK);f.supxlabel('False alarms on an unchanged version',fontsize=7.5);save(f,'unchanged')
# 2 replacement at equal false-alarm rates (critical values: at most 5% alarms for every unchanged version)
from matplotlib.lines import Line2D;from matplotlib.patches import Patch
f,ax=plt.subplots(2,3,figsize=(3.5,2.75),sharex=True,sharey=True,layout='constrained');tau=R('rv3_tau')
def point(d,k,l,det):
    """share replaced, alarm rate, interval (none for customer service: four models)"""
    if d=='tau':
        if l==0:v=tau['unchanged'][det]['random']['calibrated'];return 0,v,v,v
        z=tau['replacement']['%s|%g'%(k,l)];v=z[det]['calibrated']['est'];return 100*z['replaced'],v,v,v
    z=R('rv_traces_'+d)['replacement'];q=z['%s|%g'%(k if l else 'same outcome',l)][det+' calibrated'];return 100*(0 if l==0 else z['%s|%g'%(k,l)]['replaced']['est']),q['est'],q['lo'],q['hi']
for i,(d,nm,tr) in enumerate((('security','Security','Stratified trace'),('nano','Coding','Whole-run trace'),('tau','Service','Stratified trace'))):
    for j,(k,h) in enumerate((('same outcome','kept'),('loss','loss'))):
        a=ax[j,i];a.set_title('%s: %s'%(nm,h),fontsize=7.2,fontweight='bold',loc='left',color=INK)
        for det,c,m in ((tr,ORANGE,'s'),('Anchored trace',AQUA,'D'),('Outcome',BLUE,'o')):
            P=[point(d,k,l,det) for l in (0,.25,.5,1)];x=[p[0] for p in P];a.fill_between(x,[100*p[2] for p in P],[100*p[3] for p in P],color=c,alpha=.13,lw=0);a.plot(x,[100*p[1] for p in P],color=c,marker=m,ms=3.6,lw=1.5,mec='white',mew=.5,clip_on=False,zorder=3)
        a.axhline(5,color=INK,lw=.7,ls=(0,(2,2)));a.set_ylim(0,103);a.set_xlim(0,100);a.set_yticks([0,50,100],['0','50','100%']);a.set_xticks([0,40,80]);a.grid(axis='y',color=GRID,lw=.6);a.set_axisbelow(True);a.spines[['top','right']].set_visible(False)
f.supxlabel('Runs actually replaced (%)',fontsize=7.5,color=INK);f.supylabel('Alarm rate',fontsize=7.5,color=INK)
f.legend(handles=[Line2D([],[],color=c,marker=m,ms=4,lw=1.6,mec='white',label=l) for c,m,l in ((ORANGE,'s','Trace test'),(AQUA,'D','Anchored trace'),(BLUE,'o','Outcome test'))],loc='outside upper center',ncol=3,frameon=False,fontsize=7.2,handlelength=1.8,columnspacing=1.2);save(f,'controlled')
# 2b complete procedure: verdicts by true change
z=R('rv2_procedure')['recorded rates'];Wd=[('unchanged','No change'),('loss 5','5 points lost, spread'),('loss 10','10 points lost, spread'),('loss 15','15 points lost, spread'),('loss 20','20 points lost, spread'),('one scenario lost','One scenario lost'),('one lost, one gained','One lost, one gained')];D=[('found loss, one stage 20','Loss found, one stage'),('found loss, reruns in four','Loss found, two stages'),('margins, T2','Margins, two stages')]
f,ax=plt.subplots(1,3,figsize=(7.16,1.95),sharey=True,layout='constrained')
for a,(d,nm) in zip(ax,D):
    a.set_title(nm,fontsize=7.6,fontweight='bold',loc='left',color=INK)
    for y,(w,l) in enumerate(Wd):
        x=0
        for m,c,tc in (('released','#7fc8b4',INK),('inconclusive','#e4e4e4',INK),('blocked','#4a4a4a','white')):
            v=100*z[w+'|'+d][m]['est'];a.barh(y,v,left=x,height=.68,color=c,edgecolor='white',lw=1)
            if v>=8:a.text(x+v/2,y,'%.0f'%v,ha='center',va='center',fontsize=6.6,color=tc)
            x+=v
    a.set_xlim(0,100);a.set_xticks([0,50,100],['0','50','100%']);a.set_yticks(range(len(Wd)),[l for _,l in Wd]);a.tick_params(length=0);a.spines[['top','right','left']].set_visible(False);a.axhline(1.5,color=INK,lw=.7,ls=(0,(2,2)))
ax[0].invert_yaxis()
for l in ax[0].get_yticklabels():l.set_color(INK)
f.legend(handles=[Patch(fc=c,label=l) for c,l in (('#7fc8b4','released'),('#e4e4e4','inconclusive'),('#4a4a4a','blocked'))],loc='outside upper center',ncol=3,frameon=False,fontsize=7.2,handlelength=1.1);save(f,'procedure')
# 2c alarm rates at the same observed false-alarm rate
f,ax=plt.subplots(1,2,figsize=(3.5,1.95),sharey=True,layout='constrained')
for a,(d,nm,tr) in zip(ax,(('security','Security','Stratified trace'),('nano','Coding','Whole-run trace'))):
    z=R('rv2_traces_'+d)['curves']
    for det,c in ((tr,ORANGE),('Anchored trace',AQUA),('Outcome',BLUE)):
        x=[100*v for v in z[det]['false_alarm']]
        for k,ls in (('loss|0.5','-'),('same outcome|0.5',(0,(3,1.6)))):a.plot(x,[100*v for v in z[det][k]],color=c,lw=1.6,ls=ls,clip_on=False)
    a.set_title(nm,loc='left');a.set_xlim(0,10);a.set_ylim(0,103);a.set_xticks([0,5,10],['0','5','10%']);a.set_yticks([0,50,100],['0','50','100%']);a.grid(axis='y',color=GRID,lw=.5);a.set_axisbelow(True)
ax[0].set_ylabel('Alarm rate');f.supxlabel('Observed false alarms on unchanged versions',fontsize=7.5)
f.legend(handles=[Line2D([],[],color=c,lw=1.6,label=l) for c,l in ((ORANGE,'Trace test'),(AQUA,'Anchored trace'),(BLUE,'Outcome test'))]+[Line2D([],[],color=SEC,lw=1.4,label='capability loss'),Line2D([],[],color=SEC,lw=1.4,ls=(0,(3,1.6)),label='outcomes preserved')],loc='outside upper center',ncol=3,fontsize=6.8,handlelength=1.8,columnspacing=1.1);save(f,'curves')
# 3 power by number of runs
q=R('rq3');f,ax=plt.subplots(1,2,figsize=(3.5,2.15),sharey=True,layout='constrained');ramp=['#84b9f3','#519ced','#2370cd','#0f4a96']
for a,d,D,K,t in ((ax[0],'security',(.05,.10,.15,.20),(1,3,5,10,20,30,50),'Security (10 scenarios)'),(ax[1],'coding',(.01,.02,.03,.05),(1,2,3,5,10,20),'Coding (500 tasks)')):
    for c,x in zip(ramp,D):
        y=[100*q[d]['%g|%d'%(x,k)]['power'] for k in K];a.plot(K,y,color=c,lw=1.6,marker='o',ms=3.5,mec='white',mew=.5)
    a.set_xscale('log');a.set_xticks(K);a.set_xticklabels([str(k) if k!=30 else '' for k in K]);a.minorticks_off();a.axhline(80,color=INK,lw=.6,ls=(0,(3,2)));a.grid(axis='y',color=GRID,lw=.5);a.set_axisbelow(True);a.set_title(t,loc='left');a.set_ylim(0,103);a.set_yticks([0,50,80,100]);a.set_yticklabels(['0','50','80','100%'])
    from matplotlib.lines import Line2D
    h=a.legend([Line2D([],[],color=c,lw=1.6) for c in ramp],['%g'%(100*x) for x in D],loc='lower left',bbox_to_anchor=(-.02,1.15),ncol=4,fontsize=6.5,handlelength=.9,handletextpad=.3,columnspacing=.7,borderaxespad=0,title='True drop (points)',title_fontsize=6.5,alignment='left')
ax[0].set_ylabel('Detected drops');f.supxlabel('Runs per scenario and version (log scale)',fontsize=7.5);save(f,'power')
# 4 where to rerun
f,ax=plt.subplots(1,2,figsize=(3.5,1.85),sharey=True,layout='constrained');N=[('known location','True location (limit)'),('outcome','Outcome drop'),('anchored trace','Anchored trace'),('trace shift','Trace shift'),('uniform, one stage','No ranking (even)')]
for a,(n,t) in zip(ax,(('rq4_security_q2_top4','Security'),('rq4_coding_q8_top50','Coding'))):
    w=R(n)
    for i,(g,_) in enumerate(N):
        u,v=100*w['quiet|changed|'+g]['alarm'],100*w['busy|changed|'+g]['alarm'];a.plot([u,v],[-i+.13,-i-.13],color=AX,lw=1.4,zorder=1);a.plot(u,-i+.13,'o',color=BLUE,ms=5.5,mec='white',mew=.8,label='only the regression' if i==0 else None);a.plot(v,-i-.13,'D',color=ORANGE,ms=4.4,mec='white',mew=.8,label='behavior changed everywhere' if i==0 else None)
    a.set_title(t,loc='left');a.set_xlim(0,104);a.set_xticks([0,50,100]);a.set_xticklabels(['0','50','100%']);a.grid(axis='x',color=GRID,lw=.5);a.set_axisbelow(True);a.set_ylim(-4.5,.5)
ax[0].set_yticks([-i for i in range(5)]);ax[0].set_yticklabels([n for _,n in N],color=INK);h,l=ax[0].get_legend_handles_labels();f.legend(h,l,loc='outside upper center',ncol=2,handletextpad=.2,columnspacing=1);f.supxlabel('Regressions detected',fontsize=7.5);save(f,'allocation')
