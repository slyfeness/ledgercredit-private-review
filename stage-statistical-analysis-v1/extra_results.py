"""Supplemental denominators, paired history and missingness bounds. No fitting."""
from pathlib import Path
from collections import Counter
import pandas as pd,numpy as np
P=Path(__file__).resolve().parent;R=P/'results'
def rd(n):
 return pd.read_csv(next((P/'data').glob(n+'*.csv')),na_values=[''],keep_default_na=False,low_memory=False)
def save(n,L):pd.DataFrame(L).to_csv(R/(n+'.csv'),index=False,float_format='%.9g')
m,d,s,o,h,g,w=[rd(k)for k in ('01','02','03','04','05','06','08')]
z=pd.read_csv(R/'2A_actions.csv')
k=pd.read_csv(R/'2B_control.csv')
v=rd('interventions')
iv=[]
for _,x in v.iterrows():
 row=x.to_dict()
 for a in 'OZK':
  f=o[(o.sid==x.sid)&(o.arm==a)]
  if f.empty:continue
  t=f[f.valid==1]
  row.update({a+'n':len(t),a+'invalid':len(f)-len(t),**{a+c:t.answer.eq(c).sum()for c in 'CWN'},**{a+c:t[c].mean() for c in ['L','Lmax','search','fetch','tool','actor','P']}})
 iv.append(row)
save('3C_each',iv)
y=rd('historical_natural')
yh=[]
for (a,b,c,j),t in y.groupby(['gen','ds','view','variable']):
 yh.append(dict(gen=a,ds=b,view=c,variable=j,n=len(t),q=t.q.nunique(),left=t.left.sum(),right=t.right.sum(),**{k:t[k].mean()for k in ['deltaR','deltano','deltaT','deltaL']},**{'q_'+k:t.groupby('q')[k].mean().mean()for k in ['deltaR','deltano','deltaT','deltaL']}))
save('2B_historical_views',yh)
# Unconditional and conditional source counts, at-risk denominator, unknowns remain distinct
j=pd.read_csv(R/'3A_roots.csv')
L=[]
for kind,t in j.groupby('kind'):
 for key,b in [('all',t),('follow',t[t.opportunity==1]),('completed',t[t.complete==1]),('later',t[t.follow>0])]:
  for c in ['fix_verified','same_fix','signal','broad','obs_none','cross','deviation','C','N','mix_min','above','above_link']:
   obs=b[b[c].notna()];pos=b[b[c]==1]
   L.append(dict(kind=kind,frame=key,key=c,n=len(b),observed=len(obs),hits=len(pos),q=obs.q.nunique(),q_pos=pos.q.nunique(),p=obs[c].mean(),qmean=obs.groupby('q')[c].mean().mean()))
save('3A_risk',L)
L=[]
for name,t in [('all',j),('E',j[j.kind=='E']),('H',j[j.kind=='H'])]:
 for cond,c in [('all',t),('clear',t[t.signal==1]),('drift',t[t.deviation==1]),('repair',t[t.repair>0])]:
  if c.empty:continue
  for y in ['ratio','srcL','drift_L','repair_L','other_L','exposed','repair','drift','other','fix_gap','first','last','firstS','lastS']:
   h1=c.dropna(subset=[y]);x=h1[y]
   L.append(dict(kind=name,scope=cond,key=y,n=len(c),observed=len(h1),q=h1.q.nunique(),avg=x.mean(),mean_q=h1.groupby('q')[y].mean().mean(),p25=x.quantile(.25),p50=x.median(),p75=x.quantile(.75),p95=x.quantile(.95),maximum=x.max()))
save('3B_detail',L)
L=[]
for a,t in [('A',z),('B',k[k.action==1])]:
 for j in ['state','vote','mapping','op','origin','multi','independent','conflict','peripheral','reroute','repair','gap','global_ready']:
  for v,b in t.groupby(j,dropna=False):
   for c in (['rest3','rest4','best3','best4','win3','win4','joint3','joint4','strict3','strict4','re','C','low','savedN'] if a=='A' else ['dC','dL','dfetch']):
    hits=b[b[c]>0]
    L.append(dict(analysis='2'+a,group=j,key=v,n=len(b),q=b.q.nunique(),metric=c,observed=b[c].count(),positive=len(hits),q_positive=hits.q.nunique(),avg=b[c].mean(),qmean=b.groupby('q')[c].mean().mean()))
save('2A_attribute_detail',L)
L=[]
for l,t in s.groupby('state'):
 x=o[(o.arm=='Z')&o.sid.isin(t.sid)&(o.valid==1)]
 for code in ['full_support','local_support']:
  b=x[x[code].notna()];p=b[b[code]==1]
  L.append(dict(state=l,flag=code,nominal=len(x),n_question=x.q.nunique(),assessable=len(b),q_measured=b.q.nunique(),positive=len(p),q_positive=p.q.nunique(),min_share=len(p)/len(x),max_share=(len(p)+len(x)-len(b))/len(x)))
save('2C_support_bounds',L)
print('qc',Counter(rd('search_eligibility').mapping));print('recovery',Counter(o.recovery.dropna()))
for name,f in [('retrieved',d[d.suff.eq(1)]),('intervention',rd('interventions')),('review',m[m.review.notna()]),('K_search',k[k.action.eq(1)]),('matched',k[k.action.eq(1)&k.review.notna()]),('new',w[w.origin.eq('NEW_REVIEW')])]:
 print(name,len(f),f.traj.nunique(),f.q.nunique())
print('valid',o[o.sid.isin(s.sid)].groupby('arm').valid.agg(['size','sum']))
print('miss',m[m.review.notna()].groupby('align').size())
print('sub',rd('interventions').groupby(['pool','inside','same_boundary']).size())

