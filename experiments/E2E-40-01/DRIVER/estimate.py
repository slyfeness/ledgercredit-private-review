import json,random,heapq,statistics as st,sys,os,math
from pathlib import Path as P
sys.path.insert(0,'ledgercredit')
import pipeline as p
old=P(os.environ['e'])/'data'
s=p.read(old/'COST/m2.json')
ua=[x['elapsed'] for x in p.read(P(os.environ['u'])/'STATS.json')['requests'] if x['group']=='U6T-1']
ma={x.stem:p.read(x)['elapsed'] for x in (old/'RAW/U6T-E2E-01').glob('*.json')}
assert len(ma)==20,len(ma)
auto=p.read(P('AUTO_LOCATIONS.json'));fixed=p.read(P('FIXED_LOCATIONS.json'))
col={c:[x['elapsed'] for x in s['requests'] if x['job_id'].endswith(str(c))] for c in range(1,5)}
m={}
for k in auto:
 t=p.m.load_traj(P('inputs'),k)
 m[k]=[c for c in [3,4,1,2] for i in range(1,len(t['stages'])+1) if p.m.fragment(t,c,i)[0] is not None]
def stats(xs):
 a=sorted(xs);r=st.quantiles(a,n=20,method='inclusive')
 return dict(n=len(a),mean=st.mean(a),p05=r[0],median=st.median(a),p95=r[-1],maximum=max(a))
def heap(h,d,ready=0):
 t=max(ready,h[0])+d
 heapq.heapreplace(h,t)
 return t
r=random.Random(246580)
choices=list(ma.values())
def trial(base=340,mtp=137,scale=1):
 u={k:r.choice(ua) for k in m}
 d={k:ma[k] if k in ma else r.choice(choices)*scale for k in [*m,*fixed]}
 h=[[0.]*10 for i in range(2)]
 for i,k in enumerate(d):heap(h[i%2],d[k])
 m3=max(map(max,h))
 m2=est
 stage=mtp+max(u.values())+18+base+7+m2+18+mtp+4+m3
 slots=[0.]*48;release={k:0 for k in fixed}
 for k in sorted(m,key=u.get):
  release[k]=max(heap(slots,r.choice(col[c]),u[k]) for c in m[k])
 end=max(slots)
 fixedh=[0.]*10
 flex=[0.]*10+[end+mtp+18]*10
 for k in sorted(release,key=release.get):
  heap(fixedh,d[k],release[k]);heap(flex,d[k],release[k])
 init=max(base,mtp)+7
 return [m2,m3,stage,init+end,init+max(fixedh),init+max(flex)]
avg={c:st.mean(v) for c,v in col.items()}
counts={c:sum(cs.count(c) for cs in m.values()) for c in col}
est=s['wall']*sum(avg[c]*counts[c] for c in col)/sum(map(sum,col.values()))
print(counts)
result=dict(U6T1=stats(ua),oldM2={c:stats(v) for c,v in col.items()},oldM3=stats(choices),n=counts,oldM2wall=s['wall'],oldM3durations=ma,seed=246580)
for name,args in [('recorded',(340,137,1)),('warm_base',(137,137,1)),('shorter_B',(340,137,.8)),('longer_B',(340,137,1.2))]:
 a=list(zip(*(trial(*args) for _ in range(1000))))
 b=dict(zip(['batchM2','batchM3','batch','flowM2end','static','elastic'],[stats(q) for q in a]))
 print(name,[(k,round(x['median'],1),round(x['p05'],1),round(x['p95'],1)) for k,x in b.items()],round(100*(1-b['elastic']['median']/b['batch']['median']),1))
 result[name]=b
print(result['oldM3'])
p.save(P('SCHEDULE_ESTIMATE.json'),result)
