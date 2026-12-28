"""Run after recompute.py. Set PAPER_FONT to a local Noto Sans SC font."""
from pathlib import Path
import os
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.ticker import MaxNLocator
import numpy as np,pandas as pd
p=Path(__file__).resolve().parent
F=p/'figures';F.mkdir(exist_ok=True)
D=p/'figure_data';D.mkdir(exist_ok=True)
def get(f,name):
 x=pd.read_csv(p/f,low_memory=False,keep_default_na=False,na_values=[''])
 if name:x.to_csv(D/(name+'.csv'),index=False,float_format='%.9g')
 return x
d=get('data/02_evidence_state.csv',None)
d=d[d.suff.eq(1)&d['sample'].eq('legacy')].copy()
d['group']=d.delay.replace(dict(one='late',two3='late',fourplus='late'))
d[['did','q','delay','lag','group','tailN','tailL','error']].to_csv(D/'fig1_ab.csv',index=False)
b=get('results/bootstrap.csv',None)
b=b[b.weight.eq('unit') & b.test.str.match('^(paired_|drop_|keep_|sources_all)')].copy()
b.to_csv(D/'intervals.csv',index=False)
e=get('results/3A_roots.csv','fig3_roots')
cc=get('results/3B_concentration.csv','figS_concentration')
u=get('results/3B_repeats.csv','fig3_d')
def y(t,k):
 return b[(b.test==t)&(b.metric==k)].iloc[0]
def T(c,en):return c if zh else en
blue,green,ochre,pink,grey,ink,red='#3068A4','#008477','#B46318','#865997','#81919A','#192F42','#B34839'
colors=[blue,ochre,green,grey]
font=os.getenv('PAPER_FONT')
if font:
 import hashlib
 from fontTools.ttLib import TTFont
 from fontTools.varLib.instancer import instantiateVariableFont
 rawfont=TTFont(font)
 if 'fvar' in rawfont:
  font=str(Path(mpl.get_cachedir())/('paper-'+hashlib.sha256(Path(font).read_bytes()).hexdigest()[:16]+'.ttf'))
  instantiateVariableFont(rawfont,{'wght':460},inplace=True)
  rawfont.save(font)
 fm.fontManager.addfont(font)
cn=fm.FontProperties(fname=font).get_name() if font else 'Noto Sans CJK SC'
def config():
 plt.rcParams.update({'font.family':cn if zh else 'DejaVu Sans','font.size':11,'axes.titlesize':13,'axes.labelsize':11,'figure.facecolor':'white','axes.facecolor':'white','xtick.labelsize':10,'ytick.labelsize':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.axisbelow':True,'axes.labelcolor':ink,'text.color':ink,'xtick.color':ink,'ytick.color':ink,'ytick.major.size':0,'xtick.major.size':0,'pdf.fonttype':42,'svg.fonttype':'path','svg.hashsalt':'study-20261228','axes.unicode_minus':False})
def start(n,title,caption,h=8.7):
 global fig
 fig=plt.figure(figsize=(14,h))
 fig.text(.045,.957,n,ha='left',va='center',fontsize=13,color=green,weight='bold')
 fig.text(.152,.957,title,va='center',fontsize=18,weight='bold')
 fig.text(.045,.902,caption,fontsize=11,color='#455E71')
def save(name,caption):
 fig.text(.045,.025,caption,fontsize=10,color='#455E71')
 for suf in ['png','pdf','svg']:
  meta={'CreationDate':None,'ModDate':None} if suf=='pdf'else {'Date':None}if suf=='svg'else {}
  fig.savefig(F/(name+'_'+('zh'if zh else'en')+'.'+suf),dpi=320,metadata=meta)
 plt.close(fig)
def ax(x,y,w,h,grid='x'):
 a=fig.add_axes([x,y,w,h]);a.grid(True,axis=grid,color='#DFE7EA',linewidth=.85)
 return a
def title(x,y,s):fig.text(x,y,s,fontsize=13,weight='bold',va='bottom')
def bars(a,labels,vals,col,lim,fmt,unit):
 a.barh(range(len(vals)),vals,height=.55,color=col);a.set_yticks(range(len(vals)),labels);a.invert_yaxis();a.set_xlim(0,lim);a.set_xlabel(unit);a.xaxis.set_major_locator(MaxNLocator(5,integer=True))
 for j,v in enumerate(vals):a.text(v+.025*lim,j,fmt(v),va='center',fontsize=10)
def dots(a,items,labels,col,unit,scale=1,digits=1,small=False):
 a.axvline(0,color=grey,lw=1,ls='--')
 for j,r in enumerate(items):
  v,lo,hi=np.array([r.delta,r.lo,r.hi])*scale
  a.plot([lo,hi],[j,j],c=col[j],lw=2.4,solid_capstyle='round')
  a.scatter(v,j,color=col[j],s=60,edgecolor='white',zorder=3)
  a.annotate(f'{v:+.{digits}f}' if unit not in ('Recovery (%)','工作恢复率（%）') and not unit.endswith('(%)') else f'{v:.{digits}f}',(v,j),xytext=(0,8),textcoords='offset points',ha='center',fontsize=9.5,color=ink)
 a.set_yticks(range(len(items)),labels);a.set_ylim(len(items)-.50,-.80)
 a.xaxis.set_major_locator(MaxNLocator(4,integer=scale>1 or digits==0))
 a.margins(x=.125);a.set_xlabel(unit,labelpad=6)
def boxes(a,vals,labels,col,unit,log=False):
 for j,x in enumerate(vals):
  a.boxplot(x,positions=[j],widths=.47,vert=False,patch_artist=True,showfliers=False,boxprops=dict(facecolor=col[j],edgecolor=col[j],alpha=.24),medianprops=dict(color=ink,lw=2),whiskerprops=dict(color=col[j]),capprops=dict(color=col[j]))
  a.scatter(x,np.linspace(-.125,.125,len(x))[np.random.default_rng(31).permutation(len(x))]+j,s=14,alpha=.72,color=col[j],lw=0)
 if log:a.set_xscale('log')
 else:a.xaxis.set_major_locator(MaxNLocator(4,integer=True))
 a.set_yticks(range(len(vals)),labels);a.set_ylim(len(vals)-.45,-.55);a.set_xlabel(unit)
def fig1():
 start('FIG. 1',T('从证据可见到实际采用','From visible evidence to use'),T('历史计时样本为 100 项充分证据需求，涉及 88 题。延迟从首次可响应的决策算起。','100 historical needs with sufficient evidence across 88 questions. Lag starts at the first decision opportunity.'))
 title(.045,.834,T('a   采用延迟','a   Time to adoption'))
 labels=T(['当即','1 轮','2–3 轮','≥4 轮','未见采用'],['Immediate','1 round','2–3 rounds','≥4 rounds','Unused'])
 bars(ax(.125,.557,.251,.244),labels,[d.delay.eq(k).sum() for k in ['now','one','two3','fourplus','unused']],[green,ochre,ochre,ochre,red],100,str,T('需求数','Needs'))
 title(.425,.834,T('b   首次机会之后的全后缀','b   Remaining work from the first opportunity'))
 s=[d[d.group.eq(c)]for c in ['now','late','unused']]+[d[d.error.eq('E')]]
 names=[a+'  '+str(len(t))for a,t in zip(T(['当即','延迟','未用','误读*'],['Now','Late','Unused','Misread*']),s)]
 for i,k in enumerate(['tailL','tailN']):
  boxes(ax(.511+.253*i,.557,.193,.244),[t[k]for t in s],names if i==0 else ['']*4,[green,ochre,red,pink],T(['生成词元（对数轴）','检索与打开次数'],['Generated tokens (log)','Search + open calls'])[i],not i)
 title(.045,.425,T('c   同一切点内，采用组减去未采用组','c   Within-cut differences, adopted minus not adopted'))
 views=['legacy','submitted','multi','no_G']
 rows=[a+'  '+str(int(y('paired_'+k,'C').n1))for a,k in zip(T(['全部切点','仅已提交','至少两次调用','无引导'],['All cuts','Submitted','≥2 calls','No guide']),views)]
 for i,k in enumerate(['C','L','T']):
  dots(ax(.164+.285*i,.122,.226,.256),[y('paired_'+v,k)for v in views],rows if i==0 else ['']*4,[blue,grey,grey,grey],T(['正确率差（百分点）','生成词元差','实际工具调用差'],['Accuracy (pp)','Generated tokens','Active tool calls'])[i],[100,1,1][i],[1,0,2][i])
 save('Fig1',T('* 误读与前三组可重叠。箱体为四分位区间。c 为历史行为分组，线为按题重采样的 95% 区间，不能解释为因果效应。','* Misreads overlap timing groups. Boxes show IQR. Panel c compares retrospective labels with 95% question-cluster intervals.'))
def fig2():
 start('FIG. 2',T('搜索前的状态与保留原步骤的收益','Pre-search state and the value of keeping a step'),T('S0 缺证据   /   S1 已获未用   /   S2 已获已用   /   SU 不确定           数字为切点数。b、c 中保留组包含原步骤成本。','S0 missing   /   S1 available, unused   /   S2 adopted   /   SU unknown. Counts are cuts. Retention includes the original step.'),9.4)
 title(.045,.835,T('a   删除后重做或同产物比例','a   Recovery after deletion'))
 title(.520,.835,T('b   保留减删除，正确率与生成','b   Keep minus delete, success and generation'))
 title(.045,.425,T('c   保留减删除，正确率与工具','c   Keep minus delete, success and retrieval'))
 title(.55,.425,T('d   同状态内的恢复率差','d   Within-state recovery contrasts'))
 st=['S0','S1','S2','SU']
 for i,(m,k,n,x,w,h0)in enumerate([('drop','re',T('工作恢复率（%）','Recovery (%)'),.143,.285,.542),('keep','dC',T('正确率差（百分点）','Accuracy (pp)'),.595,.153,.542),('keep','dL',T('生成词元差','Tokens'),.79,.16,.542),('keep','dC',T('正确率差（百分点）','Accuracy (pp)'),.137,.159,.126),('keep','dfetch',T('检索与打开次数差','Search + open'),.341,.16,.126)]):
  vals=[y(m+'_'+v,k)for v in st]
  labs=[v+'   '+str(int(r.n1)) for v,r in zip(st,vals)]
  dots(ax(x,h0,w,.26),vals,labs if i not in (2,4)else ['']*4,colors,n,100 if k in ['re','dC']else 1,0 if k=='dL'else 2 if k=='dfetch'else 1)
 dots(ax(.746,.126,.201,.26),[y('drop_'+k,'re')for k in ['i_v_2','v_v_r']],T(['S2 新目标 − 再确认\n28 / 53','S0 换路 − 重试\n56 / 51'],['S2 new goal − recheck\n28 / 53','S0 reroute − retry\n56 / 51']),[green,blue],T('恢复率差（百分点）','Recovery (pp)'),100,1)
 save('Fig2',T('点为切点等权均值，线为按题聚类的 95% 区间。保留对照仅覆盖第二代 B 类。S1 和 S2 的保留对照各只有 3 道题。','Means weight cuts equally. Lines show 95% question-cluster intervals. Retention covers phase II B only, with 3 questions each in S1 and S2.'))
def fig3():
 start('FIG. 3',T('判断与后续行动的距离','How far do judgments carry?'),T('E 为明确误读，H 为未经核实的前提。先去除同源重述，再区分明确依赖、部分依赖与仅在时间上靠后。','E explicit misread   /   H unverified premise. Repeated statements of one premise count once. Sequence alone does not establish dependence.'))
 title(.045,.837,T('a   后续真实行动的依赖','a   Dependence in later actions'))
 for i,k in enumerate(['E','H']):
  xt='sources_all_kind='+k
  dots(ax(.175+.168*i,.558,.137,.235),[y(xt,m)for m in ['broad','signal','cross','deviation']],T(['含部分依赖','明确依赖','跨阶段','引向错误方向'],['Incl. partial','Clear','Cross-stage','Drift'])if i==0 else ['']*4,[grey,blue,green,red],k+'   n='+str(int(y(xt,'signal').n1))+'   (%)',100)
  plt.gca().set_xlim(-3,70)
 title(.536,.837,T('b   明确依赖的 28 个来源','b   The 28 linked sources'))
 sub=e[e.signal==1]
 for i,(key,labels)in enumerate([('exposed',['1','2','3','4','≥5']),('last_bin',['0','1','2-3','4-6','7+'])]):
  v=sub.exposed.clip(upper=5).astype(str).replace('5','≥5')if not i else sub.last_bin
  vals=[v.eq(k).sum() for k in labels]
  bars(ax(.586+.213*i,.56,.155,.232),labels,vals,blue if not i else green,max(vals)*1.25,str,T(['受影响行动数','最远间隔（轮）'],['Linked actions','Farthest lag (rounds)'])[i])
 title(.045,.43,T('c   词元分布，限观测值大于零','c   Token distributions, positive observations'))
 sel=[e[c][e[c]>0]for c in ['srcL','drift_L','repair_L']]
 names=[a+'  '+str(len(t)) for a,t in zip(T(['原判断','错误方向*','纠错*'],['Judgment','Drift*','Repair*']),sel)]
 boxes(ax(.178,.125,.311,.245),sel,names,[blue,red,green],T('词元（对数轴）','Tokens (log)'),True)
 title(.551,.43,T('d   参数完全重复能识别几次？','d   What does exact repetition catch?'))
 total=int(u[u.scope.eq('ALL')&u.metric.eq('exact')].denom.iloc[0])
 hit=int(u[u.scope.eq('ALL')&u.metric.eq('exact')&u.level.eq(1)].n.sum())
 bars(ax(.71,.133,.215,.217),T(['完全重复','参数不同'],['Exact repeat','Not identical']),[hit,total-hit],[blue,red],total*1.17,str,T('去重后的错误方向调用','Distinct drift calls'))
 save('Fig3',T('* 只计后续单调用轮的整轮词元，不能视为可节省量。a 为按题聚类的 95% 区间。b 横轴为来源数。','* Later single-call round totals, not avoidable tokens. Panel a shows 95% question-cluster intervals. Panel b counts sources.'))
def figS():
 start('SUPP. 1',T('错误方向工作的集中程度','Concentration of drift across questions'),T('同一次调用按行动去重，同一轮词元在各成本类别内只记一次。两栏各自按贡献排序。','Distinct actions and unique later single-call rounds. Questions are ranked separately in each column.'),8.2)
 for i,k in enumerate(['tool','L_envelope']):
  v=cc[(cc.scope=='ALL')&(cc.view=='drift')&(cc.cost==k)].sort_values('x',ascending=False)
  name=T(['错误方向调用','后续轮次词元'],['Drift calls','Later-round tokens'])[i]
  for j in [0,1]:
   w=v.iloc[j:].x.to_numpy();rows=np.arange(1,len(w)+1)
   a=ax(.105+.48*i,.565-.436*j,.357,.22,'y');a.bar(rows,w,facecolor=red if i==0 else blue)
   a.set_xticks(rows);a.set_xlabel(T('题目排名','Question rank'))
   a.set_ylabel(name);lab=T('完整','Full')if j==0 else T('去掉第一题','Drop top')
   title(.05+.48*i,.81-.436*j,lab+T('    前一题 ','    Top 1   ')+f'{w[0]/w.sum():.1%}'+T('     前五题 ','     Top 5   ')+f'{w[:5].sum()/w.sum():.1%}'+f'     n={w.sum():,.0f}')
 save('FigS1',T('排名只覆盖出现错误方向行动的题。无传播来源仍保留在主分析。','Ranks cover questions with observed drift. Zero-propagation sources remain in the main analysis.'))
for zh in (True,False):
 config()
 for method in (fig1,fig2,fig3,figS):method()

