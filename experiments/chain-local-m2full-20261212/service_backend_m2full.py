from pathlib import Path
from threading import Event, Thread
from time import sleep
from urllib.request import Request, build_opener, ProxyHandler
from urllib.parse import urlsplit
import hashlib,json,os,re

ROOT=Path(__file__).resolve().parent
root=ROOT/'runtime'
READY=ROOT/'RESIDENT_READY_M2FULL.json'
SERVICE_STEP=os.getenv('SLURM_JOB_ID','offline')
ENDPOINTS=[]
kv_gib=[]
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_bytes())
def write(p,obj):
    tmp=p.with_suffix(p.suffix+'.part')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(p)

def wait_ready():
    for _ in range(360):
        p=root/'READY_MODELS_M2FULL.json'
        if p.is_file():
            d=read(p)
            assert d['job']==SERVICE_STEP
            ENDPOINTS.extend(x['url'].removesuffix('/v1') for x in d['replicas'])
            assert len(ENDPOINTS)==2 and all(urlsplit(u).hostname=='127.0.0.1' for u in ENDPOINTS)
            for i in range(2):
                matches=re.findall(r'Available KV cache memory:\s*([0-9.]+)\s*GiB',(root/f'replica-{i}'/'server.log').read_text(errors='replace'),re.I)
                kv_gib.append(float(matches[-1]) if matches else None)
            return d
        sleep(2)
    raise TimeoutError('Model service readiness timed out')

class Relay:
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def request(self,url,payload=None,timeout=60):
        assert any(url.startswith(a+'/') for a in ENDPOINTS)
        req=Request(url,data=None if payload is None else json.dumps(payload,ensure_ascii=False).encode(),
                    headers={'Content-Type':'application/json'})
        with build_opener(ProxyHandler({})).open(req,timeout=timeout) as response:
            if not url.endswith('/metrics'): return json.load(response)
            rows=response.read().decode().splitlines()
        values={}
        for key in METRICS:
            items=[float(row.split()[-1]) for row in rows if
                   row.startswith('vllm:'+key+'{') or row.startswith('vllm:'+key+' ')]
            if items:
                values[key]=max(items) if 'usage_perc' in key else sum(items)
        values['kv_capacity_gib_per_gpu']=kv_gib[ENDPOINTS.index(url.removesuffix('/metrics'))]
        return values
METRICS=('kv_cache_usage_perc','gpu_cache_usage_perc','spec_decode_num_draft_tokens_total',
         'spec_decode_num_accepted_tokens_total','spec_decode_num_drafts_total','generation_tokens_total','num_requests_running','num_requests_waiting','request_success_total')

def metrics(relay):
    return [relay.request(u+"/metrics",timeout=10) for u in ENDPOINTS]

class Sampler:
    def __init__(self,relay):
        self.relay=relay
        self.peak=[None,None]
        self.samples=0
        self.failures=0
        self.stop=Event()

    def observe(self,snapshot):
        for i,row in enumerate(snapshot):
            value=row.get('kv_cache_usage_perc',row.get('gpu_cache_usage_perc'))
            if value is not None:
                self.peak[i]=value if self.peak[i] is None else max(self.peak[i],value)
        self.samples+=1

    def __enter__(self):
        self.before=metrics(self.relay)
        self.observe(self.before)
        self.thread=Thread(target=self.loop,daemon=True)
        self.thread.start()
        return self

    def loop(self):
        while not self.stop.wait(2):
            try:
                self.observe(metrics(self.relay))
            except (OSError,TimeoutError):
                self.failures+=1

    def __exit__(self,*args):
        self.stop.set()
        self.thread.join()
        self.after=metrics(self.relay)
        self.observe(self.after)

    def summary(self):
        keys=('spec_decode_num_draft_tokens_total','spec_decode_num_accepted_tokens_total',
              'spec_decode_num_drafts_total','generation_tokens_total')
        delta={key:[r.get(key,0)-p.get(key,0) for p,r in zip(self.before,self.after)] for key in keys}
        draft=sum(delta[keys[0]])
        accepted=sum(delta[keys[1]])
        peak_gib=[p*c if p is not None and c is not None else None
                  for p,r in zip(self.peak,self.after) for c in [r.get('kv_capacity_gib_per_gpu')]]
        return dict(sampling_seconds=2,peak_kv_fraction=self.peak,estimated_peak_kv_gib_per_gpu=peak_gib,
                    kv_capacity_gib_per_gpu=[r.get('kv_capacity_gib_per_gpu') for r in self.after],
                    telemetry_samples=self.samples,telemetry_failures=self.failures,
                    counter_deltas_by_replica=delta,mtp_draft_tokens=draft,mtp_accepted_tokens=accepted,
                    mtp_acceptance_rate=accepted/draft if draft else None)


def summarize_response(raw):
    choice=(raw.get('choices') or [{}])[0]
    message=choice.get('message') or {}
    canonical=message.get('reasoning_content')
    reasoning=canonical if canonical is not None else message.get('reasoning')
    usage=raw.get('usage') or {}
    count=(usage.get('completion_tokens_details') or {}).get('reasoning_tokens')
    return dict(response_model=raw.get('model'),system_fingerprint=raw.get('system_fingerprint'),
                response_id=raw.get('id'),usage=usage,finish_reason=choice.get('finish_reason'),
                reasoning_content=reasoning,reasoning_source='reasoning_content' if canonical is not None else 'reasoning' if reasoning is not None else None,
                content=message.get('content'),reasoning_tokens=count,reasoning_token_source='provider' if count is not None else None)


