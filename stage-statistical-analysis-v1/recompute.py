"""Recreate descriptive estimates and question-cluster bootstrap. Run with Python 3.11+."""
from pathlib import Path
from collections import Counter
import pandas as pd,numpy as np,os

P=Path(__file__).resolve().parent
R=P/'results';R.mkdir(exist_ok=True)
seed=20261228;B=10000;gen=np.random.default_rng(seed)
def read(k):return pd.read_csv((P/'data'/k if k.endswith('.csv') else next((P/'data').glob(k+'*.csv'))),keep_default_na=False,na_values=[''],low_memory=False)
def out(f,t):
 if not isinstance(t,pd.DataFrame):t=pd.DataFrame(t)
 t.to_csv(R/(f+'.csv'),index=False,float_format='%.8g')
m=read('01');d=read('02');s=read('03');a=read('04');e=read('05');g=read('06');audit=read('recheck.csv')
def split(x,ks):
 yield 'ALL',x
 for k in ks:
  for v,y in x.groupby(k.split('+'),dropna=False,observed=True):
   yield k+'='+':'.join(map(str,v if isinstance(v,tuple) else [v])),y
def star(x):return dict(n=len(x),q=x.q.nunique(),traj=x.traj.nunique())
def dist(y):
 y=y.dropna().to_numpy(float)
 if not len(y):return dict(n_obs=0)
 return dict(n_obs=len(y),total=y.sum(),avg=y.mean(),p25=np.percentile(y,25),p50=np.median(y),p75=np.percentile(y,75),p90=np.percentile(y,90),p95=np.percentile(y,95),hi=y.max())
def measure(f,x,groups,cols):
 L=[]
 for label,y in split(x,groups):
  for c in cols.split():
   t=y[y[c].notna()];L.append(dict(scope=label,metric=c,**star(y),q_obs=t.q.nunique(),q_equal=t.groupby('q')[c].mean().mean(),**dist(y[c])))
 out(f,L)
def props(f,x,groups,fields):
 L=[]
 for label,y in split(x,groups):
  for col in fields.split():
   for k,t in y.groupby(col,dropna=False):L.append(dict(scope=label,metric=col,level=k,denom=len(y),q_denom=y.q.nunique(),**star(t),share=len(t)/len(y)))
 out(f,L)
def bdiff(x,arms,cols):
 # numerator and count within cluster for each arm, one common draw for both
 x=x.loc[arms.notna()].assign(k=arms)
 if not len(x):return []
 qs=pd.Index(x.q.unique());n=len(qs);cs=cols.split()
 Z=[]
 for k in (0,1):
  y=x.loc[x.k==k];agg=y.groupby('q')[cs]
  z=agg.sum().reindex(qs,fill_value=0).to_numpy(float);N=agg.count().reindex(qs,fill_value=0).to_numpy(float)
  Z.append((z,N))
 if not len(x[x.k==1]):return []
 no0=not len(x[x.k==0]);rst=[]
 with np.errstate(all='ignore'):
  def estimate(w,equal):
   a,b=Z[1];c,u=Z[0]
   if equal:
    a,b=np.nan_to_num(a/b),(b>0).astype(float)
    c,u=np.nan_to_num(c/u),(u>0).astype(float)
   return (w@a)/(w@b)-(0 if no0 else (w@c)/(w@u))
  for equal in [0,1]:
   val=estimate(np.ones(n),equal);boot=[]
   for i in range(0,B,500):
    w=gen.multinomial(n,np.ones(n)/n,500).astype(float)
    boot.append(estimate(w,equal))
   boot=np.vstack(boot)
   for j,c in enumerate(cs):
    if not np.isfinite(val[j]):continue
    s0,n0=Z[0][0][:,j],Z[0][1][:,j];s1,n1=Z[1][0][:,j],Z[1][1][:,j];b=boot[:,j];b=b[np.isfinite(b)]
    row=dict(metric=c,weight='question'if equal else'unit',q=n,n1=n1.sum(),q1=(n1>0).sum(),sum1=s1.sum(),n0=n0.sum(),q0=(n0>0).sum(),sum0=s0.sum(),q_overlap=((n1>0)&(n0>0)).sum(),delta=val[j],finite=len(b))
    if len(b)>=5000 and row['q1']>1 and (no0 or row['q0']>1):row.update(lo=np.percentile(b,2.5),hi=np.percentile(b,97.5))
    rst.append(row)
 return rst
CONF=[]
def compare(x,name,cols,test=None):
 if test is None:test=pd.Series(1,index=x.index)
 for v in bdiff(x,test,cols):CONF.append(dict(test=name,**v))
def two(x,name,cols,k,g1,g0):
 y=x[x[k].isin([g0,g1])]
 if y[k].nunique()==2:compare(y,name,cols,y[k].eq(g1).astype(int))
sg=['gen+ds'];a['C']=a.answer.eq('C').astype(int);a['N']=a.answer.eq('N').astype(int)
props('coverage',m,sg,'group align review original control action')
props('branches',a,['gen+ds+arm','arm'],'answer valid mode guide')
d['C']=d.outcome.eq('C').astype(int);d['N']=d.outcome.eq('N').astype(int)
d['miss']=d.delay.ne('now').astype(int);d['reacq']=d.reget_search.gt(0).astype(int)
d['class']=d.delay.replace(dict(one='late',two3='late',fourplus='late'))
d['exclusive']=d['class'].mask(d.error.isin(['E','H']),d.error)
obs=d[d.suff.eq(1)].copy();dd=obs[obs['sample']=='legacy'];L=['sample','sample+gen+ds','sample+role']
props('1A_ledger',d,L,'delay error')
props('1A_adoption',obs,L,'delay error outcome')
measure('1A_lags',obs,L+['sample+class','sample+error'],'lag waitL waitN related other_goal reget_L reget_search linkL linkN')
measure('1B_cost',obs,['sample','sample+class','sample+exclusive','gen+ds+sample+class','sample+error'],'tailL tailN tailR C N w1L w1N w2L w2N w3L w3N reget_L reget_search linkL linkN')
measure('1B_window_complete',obs[obs.w2R==2],['sample+class'],'w2L w2N')
compare(dd,'delay_legacy','miss reacq')
compare(obs,'delay_extension','miss')
for title,f in [('all',dd),('without_H',dd[dd.error.fillna('-')!='H']),('equal_exposure',dd[dd.w2R==2])]:
 compare(f,'nonprompt_v_now_'+title,'tailL tailN tailR C N w2L w2N',f.miss)
two(dd,'late_v_now','tailL tailN C N w2L w2N','class','late','now')
legacy=a[(a.ds=='BrowseCompPlus')&(a.gen=='I')&(a.arm=='Z')].copy()
legacy=legacy[legacy.groupby('sid').valid.transform('sum')==4]
legacy['label']=legacy.adopt_legacy;legacy['T']=legacy.active_legacy
cols=['C','N','L','T']
def both(t,name):
 t=t[t.label.isin([0,1])]
 y=t.groupby(['q','traj','sid','label'])[cols].mean().unstack('label').dropna()
 if not len(y)or 0 not in t.label.values or 1 not in t.label.values:return
 y=y.dropna()
 vv=(y.xs(1,axis=1,level=1)-y.xs(0,axis=1,level=1)).reset_index()
 tt=t[t.sid.isin(vv.sid)].groupby(['sid','label'])[cols].sum()
 for l in [0,1]:
  z=t[t.sid.isin(vv.sid)&(t.label==l)]
  for f in cols:vv[f+str(l)]=vv.sid.map(y[f,l].droplevel(['q','traj']))
  vv['n'+str(l)]=vv.sid.map(z.groupby('sid').size())
  vv['hit'+str(l)]=vv.sid.map(z.groupby('sid').C.sum())
  vv['abs'+str(l)]=vv.sid.map(z.groupby('sid').N.sum())
 vv['view']=name;cut.append(vv);compare(vv,'paired_'+name,'C N L T')
cut=[]
for v,t in [('legacy',legacy),('submitted',legacy[legacy.N==0]),('active',legacy[legacy['T']>=1]),('multi',legacy[legacy['T']>=2]),('clear',legacy[legacy.clear==1]),('no_G',legacy[legacy.guide=='none']),('no_G_active',legacy[(legacy.guide=='none')&(legacy['T']>=1)])]:both(t,v)
fw=read('first_window');fw['label']=pd.to_numeric(fw.flag,errors='coerce');fw['T']=fw.tool;fw['C']=fw.answer.eq('C').astype(int);fw['N']=fw.answer.eq('N').astype(int);both(fw[fw.valid==1],'first_decision')
uu=pd.concat(cut);out('1B_cuts',uu);measure('1B_within',uu,['view'],'C N L T C1 C0 L1 L0 T1 T0 n1 n0 hit1 hit0 abs1 abs0')
print('e1',uu.groupby('view').C.agg(['size','mean']))
o=a[a.arm=='O'].set_index('sid');z=a[(a.arm=='Z')&(a.valid==1)].copy()
for c in ['L','Lmax','P','fetch','tool','search','C','N','actor']:z['o'+c]=z.sid.map(o[c])
z['low']=z.oL-z.L;z['high']=z.oLmax-z.L;z['lowG']=z.low-z.g_tokens;z['savedN']=z.ofetch-z.fetch
z['win']=((z.C==1)&(z.low>0)&(z.savedN>0)).astype(int)
z['winG']=((z.C==1)&(z.lowG>0)&(z.savedN>0)).astype(int)
z['winS']=((z.C==1)&(z.low>0)&(z.osearch>z.search)).astype(int)
z['winUpper']=((z.C==1)&(z.high>0)&(z.savedN>0)).astype(int)
z['re']=z.recovery.isin(['S','F']).astype(float)
z.loc[z.recovery.isna()|z.recovery.eq('U'),'re']=np.nan
z['joint']=z.win*z.recovery.eq('N');z['skip']=z.C*z.recovery.eq('N')
z['different']=z.win*z.recovery.eq('D')
z['strict']=z.joint*z.full_support.eq(1);z['known']=z.re.notna().astype(int)
z['n']=1;z['rest']=z.re.fillna(0);z['best']=z.re.fillna(1);z['lossC']=z.oC-z.C
def bystage(z):
 c1=['n','rest','skip','joint','win','winG','winS','winUpper','different','strict','known','best']
 b=z.groupby('sid')[c1].sum()
 t=z.groupby('sid')[['low','high','lowG','savedN','re','C','N','lossC','rest','best','L','fetch','local_support','full_support']].mean()
 for c in c1:
  for k in (3,4):t[c+str(k)]=(b[c]>=k).astype(int)
 t['nv']=b.n;t['nr']=b.known;t['guide']=z.groupby('sid').guide.first()
 for c in ['original','align','gen','ds','q','traj','legacy','group','stage','control']:t[c]=t.index.map(m.set_index('sid')[c])
 return t.reset_index()
st=bystage(z);out('2_history',st[st.legacy.notna()]);measure('2_replication',st[st.legacy.notna()],['legacy'],'winG3 win3 winS3 winUpper3 win4')
zs=z.merge(s[['sid','state','vote','origin','op','multi']],on='sid')
ss=st.merge(s.drop(columns=['q','gen','ds','traj']),on='sid')
print('s',ss.groupby('state').agg({'sid':'size','q':'nunique','re':'mean','C':'mean','low':'mean','win3':'sum','joint3':'sum','strict3':'sum'}))
props('2A_restore',zs,['state','gen+state','gen+ds+state','vote','state+op','state+origin','state+multi'],'recovery answer local_support full_support')
measure('2A_cost',zs,['state','gen+ds+state'],'L fetch actor P g_tokens low high lowG savedN')
stcol='rest3 rest4 best3 best4 skip3 skip4 win3 win4 joint3 joint4 strict3 strict4 different3 different4 winG3 winS3 winUpper3 C N re rest best low lowG high savedN lossC local_support full_support'
measure('2A_stage',ss,['state','gen+ds+state','vote','conflict','peripheral','independent','repair','exact','newgoal','op+state','multi+state','gen+state','state+legacy'],stcol)
out('2A_actions',ss)
# comparisons between valid arm means at the same cut, never between repeat indices
KK=a[(a.valid==1)&a.arm.isin(['Z','K'])&a.sid.isin(m[m.control==1].sid)].copy()
KK['n']=1
kk=KK.groupby(['sid','arm'])[['C','N','L','P','fetch','tool','actor','g_tokens']].mean().unstack('arm')
cs=m[m.control==1].merge(s.drop(columns=['q','gen','ds','traj']),how='left',on='sid').set_index('sid')
for c in ['C','N','L','P','fetch','tool','actor','g_tokens']:
 cs['K'+c]=kk[c,'K'];cs['Z'+c]=kk[c,'Z'];cs['d'+c]=cs['K'+c]-cs['Z'+c]
for arm in 'KZ':
 b=KK[KK.arm==arm].groupby('sid')
 cs[arm+'n']=b.size();cs[arm+'correct']=b.C.sum()
cs['guide']=cs.index.map(st.set_index('sid').guide);cs['dLG']=cs.dL+cs.dg_tokens
cs['tie']=np.select([cs.dC!=0,cs.KC==1,cs.KC==0],['different','allC','allFail'],'someC')
for c in ['L','fetch','tool']:
 cs['cell'+c]=[('?'if pd.isna(l)or not l or pd.isna(p)else ('up' if p>0 else 'flat' if p==0 else'down')+('_costlier'if l>0 else'_cheaper'))for l,p in zip(cs['d'+c],cs.dC)]
cs=cs.reset_index();out('2B_control',cs);bs=cs[cs.action==1].copy()
props('2B_sign',bs,['ds','state','ds+state','original'],'cellL cellfetch tie')
measure('2B_values',bs,['ds','state','ds+state','vote','align','tie','guide'],'dC dN dL dLG dfetch dP dactor KC ZC KL ZL Kfetch Zfetch Kn Zn Kcorrect Zcorrect')
print('k',bs.groupby('state').agg({'sid':'size','q':'nunique','dC':'mean','dL':'mean','dfetch':'mean'}))
# natural actions, observational only
nat=[]
for v,t in [('I',z[(z.gen=='I')&(z.ds!='SciCode')]),('II',z[(z.gen=='II')&(z.ds!='SciCode')])]:
 t=t.copy();t['T']=t.fetch;t['label']=np.where(t.answer.eq('N')&t.fetch.eq(0),-1,t.fetch.gt(0).astype(int))
 for ds,b in t.groupby('ds'):both(b,'natural_'+v+ds)
out('2B_natural',pd.concat([x for x in cut if x.view.iloc[0].startswith('natural')]))
inter=read('interventions');inter=a.merge(inter.drop(columns=['q','gen','ds','traj']),on='sid')
out('3C_history',inter)
measure('3C_summary',inter[inter.valid==1],['pool+arm','pool+ds+arm','control+pool+arm'],'C N L fetch')

bad=audit[(audit.agree==0)&audit.aspect.isin(['pre','rec'])].sid
def slices(y):
 yield 'all',y
 for col in ['gen','guide','original','origin','ds','op']:
  for k,f in y.groupby(col):yield col+'_'+str(k),f
 for name,mask in [('exact_window',y['align'].isin(['map','audit','both'])),('strict',y['align'].isin(['map','audit'])),('clean_guide',y.guide.isin(['none','neutral','first_clear'])),('no_disputed',~y.sid.isin(bad)),('single',y.multi==0),('no_lower',y.mapping=='mapped')]:yield name,y[mask]
 if 'low'in y:
  yield 'four_valid',y[y.nv==4];yield 'known4',y[y.nr==4];top=y.groupby('q').low.apply(lambda v:v.abs().sum()).idxmax()
 else:
  yield 'four_valid',y[(y.Kn==4)&(y.Zn==4)];top=y.groupby('q').dL.apply(lambda v:v.abs().sum()).idxmax()
 yield 'trim_top',y[y.q!=top]
def differences(x,name,cols):
 for key,l,r in [('state','S1','S0'),('state','S2','S1'),('state','S2','S0'),('vote','i','2'),('vote','v','r')]:
  lab=name+'_'+l+'_v_'+r
  two(x,lab,cols,key,l,r)
  b=x[x[key].isin([r,l])]
  if b.empty:continue
  for how in ['question','position','both']:
   ks=['q'] if how=='question'else['ds','gen','op','posbin','toolbin']+(['q']if how=='both'else[])
   ys=[]
   for _,t in b.groupby(ks):
    if t[key].nunique()==2:
     if how=='position':
      t=t.copy();t['scale']=t.groupby(key).sid.transform('size');t['scale']=1/t['scale']
     ys.append(t)
   if not ys:continue
   f=pd.concat(ys);px=f.groupby(ks+[key])[cols.split()].mean().unstack(key)
   if how=='position':
    # point estimate with equal matched cells. Separate eligible-sample intervals below.
    for c in cols.split():
     tt=f.dropna(subset=[c]).copy()
     if tt.empty:continue
     tt=tt[tt.groupby(ks)[key].transform('nunique')==2]
     if tt.empty:continue
     p=tt.groupby(ks+[key])[c].mean().unstack(key)
     cell=(p[l]-p[r])
     MATCH.append(dict(test=lab,mode=how,metric=c,cells=len(p),n=len(tt),q=tt.q.nunique(),diff=cell.mean()))
    two(f,lab+'_eligible_pos',cols,key,l,r)
   else:
    pp=(px.xs(l,axis=1,level=1)-px.xs(r,axis=1,level=1)).reset_index()
    compare(pp,lab+'_'+how,cols)
MATCH=[];rob=[]
for name,x,metrics in [('drop',ss,'C lossC re low savedN win3 rest3 joint3 local_support full_support'),('keep',bs,'dC dL dfetch dN dP dactor')]:
 x=x.copy();x['posbin']=x.r.floordiv(3);x['toolbin']=x.prior.floordiv(3)
 for scope,v in slices(x):
  for state,t in v.groupby('state'):
   for c in metrics.split():rob.append(dict(arm=name,scope=scope,state=state,metric=c,**star(t),complete=t[c].count(),q_complete=t.dropna(subset=[c]).q.nunique(),mean=t[c].mean(),question=t.groupby('q')[c].mean().mean()))
 compare(x,name,metrics)
 for k,y in x.groupby('state'):compare(y,name+'_'+k,metrics)
 differences(x,name,metrics)
 for k,y in x.groupby('ds'):
  compare(y,name+'_'+k,metrics)
 for k,y in x.groupby('gen'):
  two(y,name+'_'+k+'_S2v0',metrics,'state','S2','S0')
 for scope,v in slices(x):
  if scope in ['no_disputed','strict','clean_guide','exact_window','trim_top','four_valid','single','known4']:two(v,name+'_'+scope+'_S2v0',metrics,'state','S2','S0')
out('sensitivity',rob);out('matched_cells',MATCH)
# target-risk partition by original question
from sklearn.model_selection import GroupKFold
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge
pred=[];score=[]
for name,x,targets in [('delete',ss,['re','low','savedN']),('keep',bs,['dC','dL','dfetch'])]:
 for y in targets:
  b=x[x.state!='SU'].dropna(subset=[y]).reset_index(drop=True)
  if b.q.nunique()<40:continue
  b['got']=b.state.isin(['S1','S2']).astype(int);b['adopted']=b.state.eq('S2').astype(int)
  b['target']=b.vote.astype(str).replace({'1':'base','0':'base','2':'base'})
  b['need']=b.newgoal.fillna(-1)
  cols=['ds','gen','op'];raw=['r','earlier_S','prior','exact']
  features={'position':(['r'],cols),'history':(['earlier_S','prior'],cols),'repeat':(['exact'],cols),'position_history_repeat':(raw,cols),'acquisition':(raw+['got'],cols),'adoption':(raw+['got','adopted'],cols),'need':(raw+['got','adopted','need','multi'],cols+['target'])}
  folds=list(GroupKFold(n_splits=5).split(b,groups=b.q));pt=b[['sid','q']].copy();pt['response']=y;pt['arm']=name;pt['value']=b[y]
  for k,(a1,a2)in features.items():
   for fold,(tr,te)in enumerate(folds):
    assert not (set(b.q[tr])&set(b.q[te]))
    mod=make_pipeline(ColumnTransformer([('numeric',StandardScaler(),a1),('levels',OneHotEncoder(handle_unknown='ignore',sparse_output=False),a2)]),Ridge(alpha=10))
    mod.fit(b.iloc[tr],b[y].iloc[tr]);p=mod.predict(b.iloc[te]);pt.loc[te,'fold']=fold
    if y=='re':p=p.clip(0,1)
    pt.loc[te,k]=p
   err=(pt[k]-pt.value).abs()
   score.append(dict(arm=name,y=y,features=k,n=len(pt),q=pt.q.nunique(),MAE=err.mean(),qMAE=err.groupby(pt.q).mean().mean(),RMSE=np.sqrt((err**2).mean())))
  for l,r in [('acquisition','position_history_repeat'),('adoption','acquisition'),('need','adoption'),('need','position_history_repeat')]:
   pt['loss_diff']=(pt[l]-pt.value).abs()-(pt[r]-pt.value).abs()
   compare(pt,'cv_'+name+'_'+y+'_'+l+'_v_'+r,'loss_diff')
  pred.append(pt.drop(columns='loss_diff'))
out('2C_heldout_predictions',pd.concat(pred));out('2C_scores',score)
print('model',len(score))
# keep all origin rows. Collapse only same source restatement, union its action identifiers
roots=e[e.root==e.jid].copy()
root_g=g.sort_values(['drift','repair'],ascending=False).drop_duplicates(['root','eid'])
for i,t in root_g.groupby('root'):
 if (e.root==i).sum()>1:
  ix=roots.root==i;roots.loc[ix,'wide']=t.strength.isin(['clear','partial']).sum();roots.loc[ix,'partial']=t.strength.eq('partial').sum()
  assert t.strength.ne('clear').all()
roots['signal']=roots.exposed.gt(0).astype(int);roots['broad']=roots.wide.gt(0).astype(int)
roots['deviation']=roots.drift.gt(0).astype(int)
roots['obs_none']=((roots.broad==0)&(roots.opportunity==1)).astype(int)
roots['C']=roots.outcome.eq('C').astype(int);roots['N']=roots.outcome.eq('N').astype(int)
roots['ratio']=roots.drift_L/roots.srcL
roots['above']=roots.ratio.gt(1).astype(float).where(roots.ratio.notna())
roots['affected']=roots.drift_L+roots.repair_L
roots['above_link']=roots.affected.gt(roots.srcL).astype(float).where(roots.srcL.notna())
roots['mix_min']=roots.mixed_progress.fillna(0)
gg=['kind','gen+ds+kind','align+kind','outcome+kind']
props('3A_sources',e,['gen+ds','kind'],'kind align outcome')
props('3A_distances',roots,gg,'first_bin last_bin firstS_bin lastS_bin fix_gap_bin exposed impact')
cl=root_g[root_g.strength=='clear'].copy()
cl['mode']=np.select([(cl.rd==0)&(cl.sd==0),(cl.rd>0)&(cl.sd==0),(cl.rd==0)&(cl.sd>0),cl.sd>0],['same','later_round_same_stage','same_round_new_stage','later_stage'],'unmapped')
props('3A_steps',cl,['kind','gen+ds+kind'],'dr ds_gap role mode')
cols='signal broad deviation obs_none no_chance opportunity cross cross_drift fix_verified fix_possible same_fix C N mix_min exposed drift repair exact srcL drift_L repair_L other_L ratio above above_link first last firstS lastS'
measure('3A_main',roots,gg,cols)
measure('3B_linked',roots[roots.signal==1],gg,cols)
measure('3B_dist',roots[roots.deviation==1],['last_bin','kind','gen+ds+kind'],'drift_L srcL ratio drift repair_L')
dr=g[g.drift==1].drop_duplicates('eid');rp=g[g.repair==1].drop_duplicates('eid')
props('3B_repeats',dr,['kind','gen+ds+kind'],'exact mixed_call')
agg=[]
for view,y in [('drift',dr),('repair',rp),('clear',cl.drop_duplicates('eid'))]:
 for lab,v in split(y,['kind','gen+ds+kind']):
  counts=v.groupby('q').size();env=v[(v.rd>0)&(v.mixed_call==0)].drop_duplicates('rid').groupby('q').cost_envelope.sum().reindex(counts.index,fill_value=0)
  for k,z1 in [('tool',counts),('L_envelope',env)]:
   for q,c in z1.items():agg.append(dict(view=view,scope=lab,cost=k,q=q,x=c,total=z1.sum(),share=c/z1.sum()if z1.sum()>0 else None))
out('3B_concentration',agg);f=pd.DataFrame(agg);sub=f[(f.view=='drift')&(f.scope=='ALL')&(f.cost=='tool')].sort_values('x',ascending=False);top=sub.q.iloc[0]
for n,y in [('all',roots),('trim_tool',roots[roots.q!=top]),('trim_L',roots[roots.q!=f[(f.view=='drift')&(f.scope=='ALL')&(f.cost=='L_envelope')].sort_values('x',ascending=False).q.iloc[0]]),('complete',roots[roots.complete==1]),('follow',roots[roots.opportunity==1]),('later',roots[roots.follow>0]),('strict',roots[roots['align'].isin(['audit','map'])]),('clear_only',roots[roots.signal==1]),('no_dispute',roots[~roots.sid.isin(audit[(audit.aspect=='src')&(audit.agree==0)].sid)])]:
 measure('3B_'+n,y,gg,cols)
 for k,t in split(y,['kind']):
  if len(t):compare(t,'sources_'+n+'_'+k,'signal broad deviation cross drift repair drift_L repair_L above')
two(roots,'E_minus_H','signal broad deviation cross drift repair drift_L repair_L','kind','E','H')
out('3A_roots',roots)
print('e3',roots.groupby('kind').agg({'jid':'size','q':'nunique','signal':'sum','deviation':'sum','cross':'sum','fix_verified':'sum','no_chance':'sum','broad':'sum'}))
# Additional splits with exact support counts. Never include non-search cases in the retrieval denominator.
measure('2A_legacy_state',ss[ss.legacy.notna()],['state','legacy+state','legacy+vote'],stcol)
for k,y in ss.groupby('gen'):
 for v,t in y.groupby('state'):compare(t,'drop_'+k+'_'+v,'C re low savedN')
for name,t in [('adjudicated',roots[roots.signal==1]),('drift',roots[roots.deviation==1])]:
 measure('3B_only_'+name,t,['kind','gen+ds+kind'],cols)
props('3A_tail',roots,gg,'complete outcome fix_stage_bin fix_verified fix_gap_bin')
measure('3A_quant',roots,gg,'first last firstS lastS fix_gap fix_stage')
for k,y in roots.groupby('kind'):
 compare(y,'all_coverage_'+k,'fix_verified same_fix obs_none no_chance C N mix_min')
for k in ('fix_verified','fix_possible'):
 roots.loc[roots[k]==1].to_csv(R/(k+'.csv'),index=False)
# selection frames and workload
progress=read('08')
props('workload',progress,['exp+field','exp+field+ds+gen','exp+field+origin'],'origin scope unresolved')
x=m[m.ds!='SciCode'].copy()
x['trajectory_clock']=x.traj.isin(d.traj).astype(int)
x['trajectory_timed']=x.traj.isin(obs.traj).astype(int)
out('1A_search_frame',x)
props('1A_frame_summary',x,['gen+ds','action'],'trajectory_clock trajectory_timed review')
props('2A_overlap',m,['gen+ds','action','control'],'align')
out('bootstrap',CONF)
props('QA',audit,['aspect','aspect+ds','aspect+y1'],'agree coarse')
audit_extra=read('recheck_ext')
props('QA_extra',audit_extra,['aspect','aspect+ds','aspect+y1'],'agree')
print('Done',len(CONF))

