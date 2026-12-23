"""Render cumulative BCP metrics with no model dependencies or dataset reads."""
import json,sys
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter, MaxNLocator
run=Path(sys.argv[1])
end=int(sys.argv[2])
cache={v['step']:v for v in map(json.loads,(run/'monitor.jsonl').read_text().splitlines())}
allrows=[cache[i] for i in sorted(cache) if i<=end]
train=[r for r in allrows if r.get('train')]
valid=[r for r in allrows if r.get('validation')]
blue,orange,green,grey='#2959aa','#c35920','#008172','#8193a5'
mpl.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.edgecolor':'#c9d5dd','axes.titlelocation':'left','axes.titleweight':'bold',
                     'axes.titlecolor':'#19344c','text.color':'#203b50','axes.axisbelow':True,
                     'xtick.color':'#52677c','ytick.color':'#52677c','legend.frameon':False})
fig=plt.figure(figsize=(16,14),facecolor='#f5f8fb')
fig.text(.05,.963,'MuSiQue   /   GRPO      ·      Training monitor',fontsize=21,weight='bold')
fig.text(.05,.939,f'Steps 1–{end}     |     Validation every 10 steps incl. step 0     |     Cost per question includes all 8 training or 4 validation samples',fontsize=11)
gs=fig.add_gridspec(5,3,left=.05,right=.98,top=.895,bottom=.085,hspace=.66,wspace=.26,height_ratios=[1,1,1,1,1.32])
def panel(k,title):
    ax=fig.add_subplot(gs[k//3,k%3] if k<12 else gs[4,:])
    ax.set_title(title,pad=9,fontsize=11)
    ax.set_xlim(-.2,end+.25)
    ax.xaxis.set_major_locator(MaxNLocator(6,integer=True))
    ax.grid(axis='y',color='#e3eaf0',linewidth=.8)
    return ax
def line(ax,rows,fn,label,color,**kw):
    ax.plot([r['step'] for r in rows],[fn(r) for r in rows],label=label,color=color,
            marker='o' if len(rows)<=12 else None,markersize=3,linewidth=1.65,**kw)
def pct(ax):
    ax.yaxis.set_major_formatter(PercentFormatter(1,0))
    ax.set_ylim(0,1.05)
def key(ax):
    ax.legend(loc='upper left',ncols=3,fontsize=8,bbox_to_anchor=(0,-.14),borderaxespad=0)
a=panel(0,'Validation accuracy')
for name,label,c in [('accuracy','Accuracy',blue),('pass4','Pass@4',green)]:
    line(a,valid,lambda r:r['validation'][name],label,c)
pct(a);key(a)
a=panel(1,'Training reward')
line(a,train,lambda r:r['train']['reward'],'Raw',grey)
line(a,train,lambda r:r['reward_ma10'],'10-step mean',blue)
pct(a);key(a)
a=panel(2,'Training submissions')
line(a,train,lambda r:r['train']['submission_rate'],'Submitted / total',blue)
line(a,train,lambda r:r['train']['correct_if_submitted'],'Correct / submitted',orange)
pct(a);key(a)
for k,name,title in [(3,'search_calls','Search calls per question'),(4,'gen','Generated tokens per question'),
                     (5,'think','Thinking tokens per question')]:
    a=panel(k,title)
    line(a,train,lambda r:r['train']['cost_per_question'][name],'Train',blue)
    line(a,valid,lambda r:r['validation']['cost_per_question'][name],'Validation',green)
    key(a)
for k,name,title in [(6,'entropy','Policy entropy'),(7,'ppo_kl','KL divergence'),(8,'pg_clipfrac','PPO clip fraction'),(9,'grad_norm','Gradient norm')]:
    a=panel(k,title)
    line(a,train,lambda r:r['optimization'][name],'Old policy' if k==7 else title,blue)
    if k==7:
        line(a,train,lambda r:r['optimization']['kl_loss'],'Reference',orange)
        key(a)
    if k==8:a.yaxis.set_major_formatter(PercentFormatter(1))
a=panel(10,'Absolute log-probability difference')
for name,c in [('mean',blue),('p95',green),('max',orange)]:
    line(a,train,lambda r:r['delta_logp'][name],name,c)
a.set_yscale('symlog',linthresh=.01);key(a)
a=panel(11,'Training outcomes · trajectories')
for name,c in [('correct',green),('wrong',orange),('missing',grey)]:
    line(a,train,lambda r:r['train'][name],name,c)
key(a)
a=panel(12,'Step time by stage · seconds')
xs=[r['step'] for r in train]
bottom=[0]*len(xs)
for (name,label),color in zip([('gen','Sampling'),('retrieval_move','Retrieval swaps'),('reward','Scoring'),('old_log_prob','Old policy'),
                               ('ref','Reference'),('adv','Advantage'),('update_actor','Update'),('validation','Validation'),
                               ('save_checkpoint','Checkpoint'),('other','Other')],
                              [blue,'#94bdeb',orange,'#86b8a1',green,'#eac17e','#785c9f','#a694cd','#ca7898',grey]):
    ys=[r['stage_s'][name] for r in train]
    a.bar(xs,ys,width=.82,bottom=bottom,color=color,label=label)
    bottom=[x+y for x,y in zip(bottom,ys)]
a.set_xlim(.3,end+.7)
a.legend(loc='upper center',ncols=10,bbox_to_anchor=(.5,-.16),fontsize=9)
fig.text(.05,.012,'Horizontal axis: training step. Missing values stay blank. The moving average starts at step 10.',fontsize=9)
dest=run/f'summary_{end:03d}.png'
tmp=dest.with_suffix('.tmp')
fig.savefig(tmp,format='png',dpi=140)
mpl.rcParams['svg.fonttype']='none'
svg=dest.with_suffix('.svg')
svgtmp=dest.with_suffix('.svg.tmp')
fig.savefig(svgtmp,format='svg')
svgtmp.replace(svg)
plt.close(fig)
tmp.replace(dest)
