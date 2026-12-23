from common import *
import collections,bisect,unicodedata,html
def norm(s):
 return ''.join(c for c in unicodedata.normalize('NFKD',html.unescape(s).lower()) if not unicodedata.combining(c)).replace('"','').strip()
def title_trial(engine):
 desc=collections.defaultdict(list)
 selected=load(W/'info.json')
 assert len(selected)==200
 for r in selected:
  for t in r['titles']:desc[t].append(r['qid'])
 present=set(load('cache/matched_titles.json'))
 qs=list(desc)
 q=[engine.encoder.encode(qs[a:a+64],is_query=True) for a in range(0,len(qs),64)]
 def search(k):return np.vstack([engine.search(v,k)[1] for v in q])
 half=search(5)
 half3=search(3)
 print('Half search done',len(qs),flush=True)
 engine.resident(False)
 # pack.py checked every FP32 vector survives the FP16 round trip exactly.
 # Use the identical original vector values with FAISS float32 storage and search.
 stats=engine.resident(True,half=False)
 full=search(3)
 engine.resident(False)
 print('Float search done',stats,flush=True)
 ends=engine.layout['ends']
 cache={}
 for i in range(256):
  ids=np.unique(half[(half>=ends[i])&(half<ends[i+1])])
  if not len(ids):continue
  vals=pq.read_table(docid(i),columns=['title'],use_threads=False).column(0)
  for n in ids:cache[n]=vals[int(n)-ends[i]].as_py()
 result=[]
 for t,row,a,b in zip(qs,half,half3,full):
  tt=[cache[n] for n in row]
  result.append(dict(query=t,questions=desc[t],in_corpus=norm(t) in present,hit=norm(t) in set(map(norm,tt)),titles=tt,ids=row.tolist(),top3_half=a.tolist(),top3_full=b.tolist(),common=len(set(a)&set(b))))
 save('hits.json',result)
 all_hits={norm(r['query']) for r in result if r['hit']}
 perq=[sum(norm(t) in all_hits for t in r['titles']) for r in selected]
 s=dict(unique=len(result),found=sum(r['hit'] for r in result),present=sum(r['in_corpus'] for r in result),with_multiplicity=sum(len(r['questions']) for r in result),hits_with_multiplicity=sum(len(r['questions']) for r in result if r['hit']),questions_all=sum(n==len(r['titles']) for n,r in zip(perq,selected)),questions_any=sum(n>0 for n in perq),examples=[dict(query=r['query'],top1=r['titles'][0]) for r in result if not r['hit']][:5],top1_equal=int((half3[:,0]==full[:,0]).sum()),ordered3_equal=int((half3==full).all(axis=1).sum()),set3_equal=sum(r['common']==3 for r in result),overlap3=sum(r['common'] for r in result),half3_vs5=int((half3==half[:,:3]).all(axis=1).sum()))
 save('RESULT.json',s);print(s,flush=True)
