import json,os,re,sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,"code")
from judge_d import tokenizer
tok=tokenizer()
def reason(c):
 ids=c['token_ids']
 if c['finish_reason']!='stop':return 'not_stop'
 cuts=[i for i,t in enumerate(ids) if t==tok.token_to_id('</think>')]
 if not cuts:return 'no_end'
 failures=set()
 for i in cuts:
    part=tok.decode(ids[i+1:],skip_special_tokens=False)
    m=re.search(r"```json(.*)```",part,re.DOTALL)
    if not m:continue
    try:q=json.loads(m.group(1).strip())
    except ValueError:
        failures.add('invalid_json')
        continue
    if isinstance(q,dict) and all(k in q for k in ("retrieval_reward","thinking_reward","analysis")):return 'conflict'
    failures.add('schema')
 return '+'.join(sorted(failures)) if failures else 'no_fenced_json'
def summary(f):
 rows=[json.loads(x) for x in f.read_text().splitlines() if x.endswith('}')]
 out=[]
 for i in sorted(set(x['step'] for x in rows)):
    group=[x for x in rows if x['step']==i]
    problems=Counter()
    fallback=[]
    for x in group:
        failed=[reason(a['response']['choices'][0]) for a in x['attempts'] if a['D']['status']!='ok']
        problems.update(failed)
        if x['fallback_zero']:fallback.append(dict(row=x['reward_batch_row'],turn=x['round_index'],errors=failed))
    out.append(dict(step=i,total=len(group),failed_attempts=problems,fallback=fallback))
 return out
if __name__=='__main__':print(json.dumps(summary(Path(sys.argv[1])/'judge-events.jsonl')))
