"""Separate completed latency, censored runs and service snapshot measurements."""
import json,os,re,hashlib,statistics,math
from collections import Counter
from pathlib import Path
p=Path(os.environ['OUT'])
audit=json.loads((p/'SOURCE.json').read_text())
assert audit['request_set_sha']==hashlib.sha256((p/'private/requests.json').read_bytes()).hexdigest()
assert (p/'ev_open.py').read_text().replace("'open'","'all128'").replace('max_workers=32','max_workers=128').replace('concurrency=32','concurrency=128').replace('UNCAPPED.json','FULL128.json')==(p/'ev128.py').read_text()
def snapshots(name):
 raw=Path(name).read_text(errors='replace')
 matches=re.findall(r'Avg generation throughput: ([.0-9]+) tokens/s, Running: (\d+) reqs, Waiting: (\d+) reqs, GPU KV cache usage: ([.0-9]+)%',raw)
 assert matches
 return dict(samples=len(matches),kv_peak_pct=max(float(x[3]) for x in matches),running_peak=max(int(x[1]) for x in matches),waiting_peak=max(int(x[2]) for x in matches),nonempty_queue_samples=sum(int(x[2])>0 for x in matches),throughput_peak=max(float(x[0]) for x in matches))
def stat(file):
 obj=json.loads((p/file).read_text())
 rows=obj['rows']
 assert [x['index'] for x in rows]==list(range(128))
 start=min(x['start'] for x in rows)
 end=max(x['end'] for x in rows)
 assert abs(end-start-obj['wall'])<1e-6
 completed=[x for x in rows if x.get('http')==200 and 'completion_tokens' in x]
 n=len(completed)
 s=sorted(x['seconds'] for x in completed)
 generated=sum(x['completion_tokens'] for x in completed)
 peak=max(sum(r['start']<=x['start']<r['end'] for r in rows) for x in rows)
 times=sorted(r['end']-start for r in rows)
 return dict(clients=obj['concurrency'],n=n,wall=end-start,longest_success_s=max(s),p95=s[math.ceil(n*.95)-1],
       median=statistics.median(s),slow=sum(x>180 for x in s),success=sum(x['status']=='ok' for x in rows),
       timeout=sum(x.get('error')=='TimeoutError' for x in rows),status=dict(Counter(x['status'] for x in rows)),
       client_peak=peak,submission_span=max(x['start'] for x in rows)-start,
       input=sum(x['prompt_tokens'] for x in completed),total_gen=generated,throughput=generated/(end-start),
       finish=dict(Counter(x.get('finish') for x in completed)),
       completed_s={str(k):times[k-1] for k in [1,32,64,96,120,127,128]})
data=dict(request_set_sha=audit['request_set_sha'],deadline32=stat('LATENCY.json'),open32=stat('UNCAPPED.json'),
          engine32=snapshots('logs/judge-before-replay-1797495753.raw'))
if (p/'FULL128.json').exists():
 a,b=[json.loads((p/k).read_text())['rows'] for k in ('UNCAPPED.json','FULL128.json')]
 data.update(open128=stat('FULL128.json'),engine128=snapshots('logs/judge.raw'))
 data['same_prompt_token_counts']=sum(x['prompt_tokens']==y.get('prompt_tokens') for x,y in zip(a,b))
 data['same_output_lengths']=sum(x['completion_tokens']==y.get('completion_tokens') for x,y in zip(a,b))
 data['same_fixture']=all(x[k]==y[k] for x,y in zip(a,b) for k in ('index','n_citations','n_claims'))
 data['over_180_indices']={tag:[x['index'] for x in rows if x['seconds']>180 and x.get('http')==200] for tag,rows in zip(('open32','open128'),(a,b))}
 data['timed_out_indices']=[x['index'] for x in json.loads((p/'LATENCY.json').read_text())['rows'] if x.get('error')=='TimeoutError']
 a47=data['timed_out_indices']
 assert len(a47)==47
 matched=[dict(index=i,replay_32_s=a[i]['seconds'],replay_128_s=b[i]['seconds'],status_32=a[i]['status'],status_128=b[i]['status']) for i in a47]
 (p/'TIMEOUT_REPLAY.json').write_text(json.dumps(matched,indent=2)+'\n')
 mon=[json.loads(row) for row in (p/'metrics128.jsonl').read_text().splitlines()]
 data['metrics128']={k:max(x[k] for x in mon if k in x) for k in sorted(set().union(*(x.keys() for x in mon))-{'t'})}
 (p/'CONCURRENCY.json').write_text(json.dumps(data,indent=2)+'\n')
print({k:v for k,v in data.items() if 'indices' not in k})
