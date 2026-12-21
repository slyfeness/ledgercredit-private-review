from sources import *
D=P('RESULT')
sums={}
for k,y in get(D/'ROSTER.json').items():
 if not y['auto']:continue
 f=k+'.json'; x=get(D/'TRAJECTORIES'/f);t=get(D/'inputs'/f)
 assert y['source_sha']==sha(D/'TRAJECTORIES'/f)
 counts=collections.Counter();deviations=[]
 for st in t['stages']:
  rn=st['n'];r=x['rounds'][rn-1]
  assert int(r['round_id'])==rn
  acts=[a for a in x['tool_events'] if int(a['round_id'])==rn and a['tool_name']!='submit_answer']
  ids=[]; docs=[]; qs=[]
  for act in acts:
   a=act.get('arguments',act.get('exact_arguments'))
   if isinstance(a,str):a=json.loads(a)
   qs.append(a['query'] if 'query' in a else 'open '+str(a['doc_id'])+' offset '+str(a.get('offset',0)))
   ret=act.get('observation',act.get('return_text',act.get('exact_result')))
   if isinstance(ret,str):ret=json.loads(ret)
   if ret is None:counts['no_return']+=1;continue
   for d in ret if type(ret)==list else ret.get('results',[ret]):
    ref=str(d.get('docid',d.get('doc_id')))
    ids.append(ref)
    docs.append((ref,d.get('snippet',d.get('text','')),int(act['event_id'])))
  obs=[d['id'].split('@')[0] for d in st['docs']]
  counts.update(stages=1,calls=len(acts),expected_docs=len(ids),docs=len(obs))
  if qs!=st['queries']:deviations.append([rn,'queries',qs,st['queries']])
  if ids!=obs and list(dict.fromkeys(ids))!=obs:deviations.append([rn,'doc_ids',ids,obs])
  hits=[]
  for d in st['docs']:
   ref=d['id'].split('@')[0];text=d['text']
   cand=[(e,raw) for docid,raw,e in docs if docid==ref]
   match=[e for e,raw in cand if ' '.join(raw.split())==' '.join(text.split())]
   if not text:counts['pointer']+=1
   elif not match:deviations.append([rn,'body',ref,len(text),[len(r0) for _,r0 in cand]])
   else:counts['body_ok']+=1
   hits.append(dict(display=d['id'],docid=ref,e_candidates=match or [e for e,raw in cand]))
  if k.startswith('new'):y['stage_map']['S'+str(rn)]['sources']=hits
 sums[k]=dict(counts=counts,exceptions=deviations,stage_map=y['stage_map'])
 if deviations:print(k,len(deviations),collections.Counter(t[1] for t in deviations),str([t for t in deviations if t[1]!='doc_ids'][:1])[:100])
write(D/'ROUND_AUDIT.json',sums)
print(sum((v['counts'] for v in sums.values()),collections.Counter()))
