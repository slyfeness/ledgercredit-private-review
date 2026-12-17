from cw_db import *
from collections import Counter
tasks=prepare()
tot=Counter()
for key,sub in tasks.items():
 turns=[t.get('content','') for t in sub if t.get("role")=='assistant']
 wire=ns['_trace_to_text'](sub)
 tot['prefixes']+=1
 tot['assistant_turns_counted_per_prefix']+=len(turns)
 tot['paired_turns']+=sum(t.startswith('<think>') and '</think>' in t for t in turns)
 tot['prefixes_mention_open']+='<think>' in wire
 tot['prefixes_mention_close']+='</think>' in wire
 tot['last_assistant_open']+=turns[-1].lstrip().startswith('<think>')
 tot['last_assistant_closed']+='</think>' in turns[-1]
early=list(map(json.loads,(d.parent/'attempt-2/judge-events.jsonl').open()))[:174]
prefixes={e['trace_sha256'] for e in events}
tot['prior_174_traces_matching_186']=sum(q['trace_sha256'] in prefixes for q in early)
tot['prior_26_calls_with_matching_trace']=sum(q['trace_sha256'] in prefixes and (attempt_parse(a['response']['choices'][0]['message'].get('content')) is None) for q in early for a in q['attempts'])
print(tot)
(Path(os.environ['OUT'])/'TRACES.json').write_text(json.dumps(tot,indent=2)+'\n')
