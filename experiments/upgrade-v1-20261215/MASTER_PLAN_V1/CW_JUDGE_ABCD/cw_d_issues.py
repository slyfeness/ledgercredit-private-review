"""Report format observations for D failures, without publishing completions."""
from cw_abcd_stats import *
bad=[]
for r in map(json.loads,(out/'D.jsonl').open()):
 for n,at in enumerate(r['attempts'],1):
  if at['direct'] is not None:continue
  ch=at['response']['choices'][0]
  ids=ch['token_ids']
  if ids[-1] in eos:ids=ids[:-1]
  raw=decode(ids)
  body=raw.rpartition('</think>')[2]
  m=re.search(r"```json(.*)```",body,re.DOTALL)
  err='no_fence'
  if m:
   try:json.loads(m[1].strip())
   except json.JSONDecodeError as e:err='invalid_json_'+e.msg
   else:err='valid_json'
  obj=None
  try:obj=json.loads(body)
  except ValueError:pass
  bad.append(dict(index=len(bad)+1,attempt=n,ultimately_failed=r['zero_fallback'],finish=ch['finish_reason'],size=len(ids),
    close_ids=ids.count(cl),raw_json_openings=raw.count('```json'),type=err,starts_analysis=bool(m and m[1].strip().startswith('"analysis"')),
    starts_tool=body.lstrip().startswith('<tool_call>'),contains_tool='<tool_call>' in body,body_blank=not body.strip(),
    unfenced_object=isinstance(obj,dict),body_has_keys=all(k in body for k in ('retrieval_reward','thinking_reward','analysis')),
    all_fences=body.count('```')))
print(Counter((x['ultimately_failed'],x['type'],x['starts_analysis'],x['starts_tool'],x['unfenced_object'],x['body_has_keys']) for x in bad))
(dest/'D_FAILURES.json').write_text(json.dumps(bad,indent=2)+'\n')
