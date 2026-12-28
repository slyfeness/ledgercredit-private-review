"""Independent standard-library audit of derived point estimates. Run after unpacking."""
import csv,math,statistics,hashlib,sys
from pathlib import Path
from collections import Counter,defaultdict
base=Path(__file__).resolve().parent
def rd(n):return list(csv.DictReader((base/n).open(encoding='utf8',newline='')))
def data(i):return rd(next((base/'data').glob(i+'*.csv')))
def res(n):return rd('results/'+n+'.csv')
def by(rows,k):
 t=defaultdict(list)
 for x in rows:t[x[k]].append(x)
 return t
def uniq(rows,k):return len({x[k]for x in rows})
def compare(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-6,abs_tol=1e-6),(a,b)
def check(label):print('OK',label)
mean=statistics.mean
m,d,s,a,j,g,q,w,missing=[data('0'+str(i))for i in range(1,10)]
M={x['sid']:x for x in m}
assert len(m)==len(M)==2717 and uniq(m,'q')==253 and uniq(m,'traj')==550
assert Counter(x['gen']for x in m)=={'I':1493,'II':1224}
rev=[x for x in m if x['review']]
assert (len(rev),uniq(rev,'q'),uniq(rev,'traj'))==(1959,207,436)
assert Counter(t['align'] for t in rev)==dict(map=1169,audit=213,both=522,window=55)
assert Counter(t['review']for t in rev)==dict(E=76,H=173,O=4,Q=771,T=562,P=60,M=83,R=230)
assert {v['sid']for v in data('search_eligibility')}=={x['sid'] for x in m if x['ds']!='SciCode'}
assert len(s)==1736 and len(q)==441
assert {x['origin']for x in w}=={'EXISTING_STRUCTURED','EXISTING_TEXT','NEW_REVIEW','COMPUTED','UNKNOWN'}
assert not set(s[0]).intersection(['original','answer','control','C','legacy','guide','group','recovery','L'])
for nm,fs in by(missing,'table').items():
 raw=rd('data/'+nm+'.csv')
 for col in fs:assert sum(x[col['field']]==''for x in raw)==int(col['blank'])
check('keys, overlaps, provenance, missingness')
ar=defaultdict(lambda:defaultdict(list));valid=Counter()
for x in a:
 i=x['sid'];side=x['arm'];assert x['q']==M[i]['q']and x['traj']==M[i]['traj']
 ar[i][side].append(x)
 if x['valid']=='1':
  valid[side]+=1;assert x['answer']in ['C','W','N']
  if x['fetch']:assert int(x['fetch'])==int(x['search'])+int(x['opened'])
  if side=='K':assert x['mode']=='includes_U'
assert valid==dict(Z=10831,K=2092,O=2717)
for i,rows in ar.items():
 assert sorted(x['rep']for x in rows['Z'])==list('1234')
 assert len(rows['O'])==1 and rows['O'][0]['answer']==M[i]['original']
 assert len(rows['K'])==4*int(M[i]['control'])
def good(i,c):return [x for x in ar[i][c]if x['valid']=='1']
def number(x,c):
 if c in ['C','N']:return int(x['answer']==c)
 return float(x[c])
def av(items,c):return mean(number(x,c)for x in items)
b={(x['test'],x['metric'],x['weight']):x for x in res('bootstrap')}
def chk(test,c,pairs):
 for k in ['unit','question']:
  v=defaultdict(list)
  for t,x in pairs:v[t].append(x)
  r=b[test,c,k];assert len(pairs)==int(float(r['n1'])) and int(r['q1'])==len(v)
  compare(r['delta'],mean([x for t,x in pairs]) if k=='unit'else mean(mean(xs)for xs in v.values()))
  if r['lo']:assert float(r['lo'])<=float(r['hi'])
assert len(d)==uniq(d,'did')==136
L=[x for x in d if x['sample']=='legacy' and x['suff']=='1']
assert Counter(x['delay']for x in L)==dict(now=87,one=3,two3=5,fourplus=2,unused=3)
assert sum(int(x['reget_search']) for x in L)==2 and sum(int(x['reget_L']) for x in L)==157
for x in d:
 if x['lag']:assert int(x['lag'])==int(x['use'])-int(x['opp']) and int(x['opp'])>int(x['ret'])
chk('delay_legacy','miss',[(x['q'],int(x['delay']!='now'))for x in L])
Q=defaultdict(list)
for i,mi in M.items():
 if mi['gen']!='I' or mi['ds']!='BrowseCompPlus':continue
 v=good(i,'Z');f=by(v,'adopt_legacy')
 if len(v)!=4 or not f['0']or not f['1']:continue
 for c in ['C','N','L','T']:
  k='active_legacy'if c=='T'else c
  Q[c].append((mi['q'],av(f['1'],k)-av(f['0'],k)))
assert len(Q['C'])==122
for c,z in Q.items():chk('paired_legacy',c,z)
check('acquisition clock, repeat costs, same-cut means')
act={x['sid']:x for x in res('2A_actions')}
S=defaultdict(list);B=defaultdict(list);repl=Counter()
for i,mi in M.items():
 o=ar[i]['O'][0];z=good(i,'Z')
 def win(x,g=0):return x['answer']=='C' and int(x['L'])+(int(x['g_tokens'])if g else 0)<int(o['L']) and int(x['fetch'])<int(o['fetch'])
 if mi['legacy']:repl[mi['legacy']]+=int(sum(win(x,1)for x in z)>=3)
 if i not in act:continue
 t=act[i];rec=[int(x['recovery']in ('F','S'))for x in z if x['recovery']not in ('','U')]
 if rec:
  compare(t['re'],mean(rec));S[t['state']].append((mi['q'],mean(rec)))
 for h in [3,4]:
  for k,nn in [('win',sum(win(x)for x in z)),('rest',sum(rec)),('skip',sum(x['answer']=='C'and x['recovery']=='N'for x in z)),('joint',sum(win(x) and x['recovery']=='N'for x in z)),('strict',sum(win(x) and x['recovery']=='N' and x['full_support']=='1'for x in z))]:
   assert int(t[k+str(h)])==int(nn>=h)
 if mi['control']=='1':
  for c in ['C','N','L','actor','P','fetch']:
   B[c].append((mi['q'],av(good(i,'K'),c)-av(z,c)))
for n1,z in S.items():chk('drop_'+n1,'re',z)
for c,z in B.items():chk('keep','d'+c,z)
assert repl==dict(adopt=8,recheck=15,open_gap=90,reconfirm=14)
assert len(B['C'])==401
assert sum(mi['review']!='' and mi['control']=='1'and mi['action']=='1'for mi in m)==376
for t,hf in by(res('2C_heldout_predictions'),'response').items():
 assert all(uniq(v,'fold')==1 for v in by(hf,'q').values())
 for row in res('2C_scores'):
  if row['y']==t:compare(row['MAE'],mean(abs(float(x['value'])-float(x[row['features']]))for x in hf))
check('valid branches, joint criteria, 345 replication, 401 controls, held-out results')
assert len(j)==241 and uniq(j,'root')==240 and uniq(j,'q')==117
assert len(g)==1152 and len({(x['eid'],x['jid'])for x in g})==len(g)
assert all(x['align']in ('both','audit','map')for x in j)
assert all(int(x['r'])>=int(x['source_round']) for x in g)
edges=by(g,'root');Drift=set();srcs=[]
for x in j:
 if x['jid']!=x['root']:continue
 z=edges[x['root']];real=[v for v in z if v['strength']=='clear']
 assert len(real)==int(x['exposed'])
 for var in ['drift','repair']:
  sel=[v for v in real if v[var]=='1']
  total=sum({v['rid']:int(v['cost_envelope'])for v in sel if int(v['rd'])>0 and v['mixed_call']=='0'}.values())
  assert int(x[var+'_L'])==total and int(x[var])==len(sel)
  if var=='drift':
   assert all(v['exact']=='0'for v in sel);Drift.update(v['eid']for v in sel)
 srcs.append(x)
assert len(Drift)==38 and sum(int(x['srcL']!='')for x in srcs)==108
for k,t in by(srcs,'kind').items():chk('sources_all_kind='+k,'signal',[(x['q'],int(int(x['exposed'])>0))for x in t])
iv=data('interventions')
assert (len(iv),sum(int(x['inputs'])for x in iv),sum(int(x['runs'])for x in iv),sum(int(x['control'])for x in iv))==(24,60,0,11)
check('judgments, unique action and token accounting, static designs')
if (base/'figures').exists():
 for stem in ('Fig1','Fig2','Fig3','FigS1'):
  for lang in ('en','zh'):
   for ext in ['png','svg','pdf']:
    buf=(base/'figures'/(stem+'_'+lang+'.'+ext)).read_bytes()
    assert len(buf)>10000
    if ext=='png':assert int.from_bytes(buf[16:20],'big')>=4200
    if ext=='svg':assert b'<svg' in buf
    if ext=='pdf':assert buf.startswith(b'%PDF-')
 assert len(rd('figure_data/fig1_ab.csv'))==100
 assert len(rd('figure_data/fig3_roots.csv'))==240
 for x in rd('figure_data/intervals.csv'):compare(x['delta'],b[x['test'],x['metric'],'unit']['delta'])
 check('figures, support data and interval values')

