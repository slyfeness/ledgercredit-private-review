"""Summarize only retained fields. Missing pre-parser information always stays unknown."""
from cw_db import *
from collections import Counter
dest=Path(os.environ['OUT'])
def tags(s):return [s.count('<think>'),s.count('</think>')]
def main():
 p=d.parent/'attempt-2'
 rows=list(map(json.loads,(p/'judge-events.jsonl').open()))[:174]
 success=Counter()
 records=[]
 def audit():
  for i,r in enumerate(rows,1):
   for n,a in enumerate(r['attempts'],1):
    ch=a['response']['choices'][0]
    m=ch['message']
    assert not ch.get('token_ids') and not ch.get('logprobs')
    s=m.get('content') or ''
    reason=m.get('reasoning') or m.get('reasoning_content') or ''
    v=attempt_parse(s)
    if v is not None:
     g=tags(v['reason'])
     success.update(calls=1,any_tag=int(any(g)),both_tags=int(all(g)),open_tag=int(g[0]>0),close_tag=int(g[1]>0),total_open=g[0],total_close=g[1],body_with_any_tag=int(any(tags(s))),reason_with_any_tag=int(any(tags(reason))))
     continue
    block=re.search(r"```json(.*)```",s,re.S)
    category='empty' if not s else 'no_fence' if not block else 'invalid'
    if block and block.group(1).strip().startswith('"analysis"'):category='missing_lbrace'
    rec=dict(completion_order=i,attempt=n,reasoning_tags=tags(reason),content_tags=tags(s),
      source_tags=None,source_analysis_tags=None,stop=ch['finish_reason'],category=category)
    if any(tags(s)):
     rec['literal_after_analysis_key']=all('"analysis"' in s[:x.start()] for x in re.finditer(r'</?think>',s))
     rec['in_json_fence']=bool(block and all(block.start(1)<=x.start()<block.end(1) for x in re.finditer(r'</?think>',s)))
     rec['tool_prefix']=s.lstrip().startswith('<tool_call>')
     for start in re.finditer(r'\{',s):
      try:obj,end=json.JSONDecoder().raw_decode(s[start.start():])
      except ValueError:continue
      if not isinstance(obj,dict) or not all(k in obj for k in ['analysis','thinking_reward','retrieval_reward']):continue
      rec['surviving_unfenced_analysis_tags']=tags(obj['analysis'])
      rec['all_tags_before_this_object']=all(x.start()<start.start() for x in re.finditer(r'</?think>',s))
    records.append(rec)
 audit()
 assert len(records)==26 and success['calls']==170
 stats={'source':'01-projection/CW-GRPO-4B/attempt-2/judge-events.jsonl, first 174 scores','sample':174,'successful':success,'failed_calls':records}
 print(success,Counter((v['category'],*v['reasoning_tags'],*v['content_tags']) for v in records))
 print([v for v in records if any(v['content_tags'])])
 (dest/'FIRST26.json').write_text(json.dumps(stats,indent=2)+'\n')
if __name__=='__main__':main()
