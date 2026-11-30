"""R44 dynamic 12+12-worker, single-queue model driver."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from queue import Empty, Queue
from threading import Event, Lock, Thread
from time import monotonic
import argparse

import run_r4 as frozen
from client_relay_r44 import Relay
from run_r44 import ROOT
from prepare_v12 import read,write
from run_r44 import messages,verify

ENDPOINTS=['http://127.0.0.1:1','http://127.0.0.1:2']
MODEL='Qwen3.5-27B'


def metrics(relay):
    return [relay.request(e+'/metrics',timeout=8) for e in ENDPOINTS]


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


def tokenizer(req,endpoint,msg):
    return req(endpoint+'/tokenize',dict(model=MODEL,messages=msg,add_generation_prompt=True,
        chat_template_kwargs={'enable_thinking':True}),timeout=180)['count']


def precompute(groups,relay):
    calls,counts={},{}
    with ThreadPoolExecutor(max_workers=24) as work:
        for group in groups:
            for a,n in group['cases'].items():
                key=group['cohort'],group['prompt'],a
                if key not in calls:
                    endpoint=ENDPOINTS[len(calls)%2]
                    msg=messages(ROOT,group,a,n)
                    calls[key]=work.submit(tokenizer,relay.request,endpoint,msg)
        for key,f in calls.items():
            tokens=f.result()
            assert 0<tokens<98304-512
            counts[key]=tokens
    return {g['name']:{a:counts[g['cohort'],g['prompt'],a] for a in g['cases']} for g in groups}


def production(groups,mode,relay):
    groups=[dict(g,prompt=g['version'],version='13') for g in groups]
    start=monotonic()
    table=precompute(groups,relay)
    frozen.messages_for=messages
    from run_r44 import check_r44
    frozen.check_r4=check_r44
    frozen.request=relay.request
    queue=Queue()
    # Interleave groups in one queue so early finishes can immediately take any group's next case.
    cases=[iter([(g,a,n) for a,n in g['cases'].items()]) for g in groups]
    active=True
    while active:
        active=False
        for stream in cases:
            job=next(stream,None)
            if job is not None:
                queue.put(job)
                active=True
    assert queue.qsize()==40
    out=[]
    lock=Lock()
    for g in groups:
        (ROOT/'RAW'/g['name']).mkdir(parents=True,exist_ok=True)

    def worker(replica):
        while True:
            try:
                g,case,n=queue.get_nowait()
            except Empty:
                return
            path=ROOT/'RAW'/g['name']/f'{case}.json'
            if path.exists():
                row=read(path)
                assert (row['group'],row['trajectory_id'],row['expected_steps'])==(g['name'],case,n)
            else:
                row=frozen.execute(ROOT,g,case,n,ENDPOINTS[replica],None,table)
            with lock:
                out.append(row)
                print(f'{len(out)}/40 [{replica}] {g["name"]}/{case} JSON={row["parsed"] is not None} '
                      f'retry={row["retries"]} elapsed={row["elapsed"]}',flush=True)

    decode_start=monotonic()
    with Sampler(relay) as sampler, ThreadPoolExecutor(max_workers=24) as work:
        threads=[work.submit(worker,r) for r in range(2) for _ in range(12)]
        for f in as_completed(threads):
            f.result()
    decode_seconds=monotonic()-decode_start
    wall=monotonic()-start
    assert len(out)==40
    output=sum((a.get('usage') or {}).get('completion_tokens') or 0 for r in out for a in r['attempts'])
    result=sampler.summary()|dict(mode=mode,receipts=40,attempts=sum(len(r['attempts']) for r in out),
        valid_json=sum(r['parsed'] is not None for r in out),wall_seconds=round(wall,3),
        decode_seconds=round(decode_seconds,3),throughput_cases_per_hour=40/wall*3600,
        generation_tokens_per_second=output/decode_seconds,output_tokens_all_attempts=output,
        global_workers=24,workers_per_replica=12)
    write(ROOT/'QWEN27B_DONE_R44.json',result)
    return result


if __name__=='__main__':
    groups=verify()
    assert len(groups)==2 and sum(len(g['cases']) for g in groups)==40
    ready=read(ROOT/'RESIDENT_READY_R44.json')
    assert ready['job']=='205054' and len(ready['replicas'])==2 and ready['mtp_enabled']
    assert all(r['context']==98304 and r['finish_reason']=='stop' for r in ready['replicas'])
    with Relay('speed-mtp/runtime') as transport:
        production(groups,'mtp',transport)
