"""Read only anonymous server counters during the isolated 128-client replay."""
import http.client, os, json, re, time
from pathlib import Path
p=Path(os.environ['OUT'])
until=time.monotonic()+3600
with (p/'metrics128.jsonl').open('x') as f:
 while time.monotonic()<until and not (p/'FULL128.json').exists() and 'cleanup' not in (p/'ctl128.log').read_text():
  if 'JUDGE_READY' not in (p/'ctl128.log').read_text():
   time.sleep(2)
   continue
  c=http.client.HTTPConnection('127.0.0.1',18613,timeout=3)
  try:
   c.request('GET','/metrics')
   z=c.getresponse().read().decode()
   vals={k:float(v) for k,v in re.findall(r'^vllm:(num_requests_running|num_requests_waiting|kv_cache_usage_perc|num_preemptions_total|generation_tokens_total|prompt_tokens_total)(?:\{[^\n]*?\})? ([0-9.eE+-]+)',z,re.M)}
   if vals:
    f.write(json.dumps(dict(t=time.monotonic(),**vals))+'\n')
    f.flush()
  except OSError:pass
  finally:c.close()
  time.sleep(5)
