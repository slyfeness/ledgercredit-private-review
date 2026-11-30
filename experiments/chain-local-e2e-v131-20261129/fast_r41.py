"""R41 speed smoke and a dynamic 12+12-worker, single-queue model driver."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from queue import Empty, Queue
from threading import Event, Lock, Thread
from time import monotonic
import argparse
from datetime import datetime, timezone

import run_r4 as frozen
from client_relay_r41 import Relay
from freeze_r41 import ROOT
from prepare_v12 import read,write
from run_r41 import messages,verify
from run_v12 import parse,summarize_response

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


def smoke_case(relay,group,a,expected,endpoint,path):
    msg=messages(ROOT,group,a,expected)
    count=tokenizer(relay.request,endpoint,msg)
    payload=frozen.build_payload('qwen27b',group['name'],msg,count)
    tick=monotonic()
    row=dict(case=a,expected_steps=expected,prompt_tokens=count,parsed=None)
    try:
        ans=relay.request(endpoint+'/v1/chat/completions',payload,timeout=3600)
        row.update(summarize_response(ans))
        row['parsed']=parse(row.get('content'))
    except (OSError,ValueError,TypeError,KeyError) as error:
        row['error']=type(error).__name__
    row['elapsed']=round(monotonic()-tick,3)
    if row.get('reasoning_content') and row.get('reasoning_tokens') is None:
        row['reasoning_tokens']=relay.request(endpoint+'/tokenize',dict(model=MODEL,
            prompt=row['reasoning_content'],add_special_tokens=False),timeout=120)['count']
        row['reasoning_token_source']='retokenized_text_no_special_tokens'
    steps=(row['parsed'] or {}).get('steps')
    ids=[x.get('step') if isinstance(x,dict) else None for x in steps] if isinstance(steps,list) else []
    row['steps_complete']=len(ids)==expected and all(type(x) is int for x in ids) and sorted(ids)==list(range(1,expected+1))
    write(path/f'{a}.json',row)
    return row


def smoke(groups,mode,relay):
    g=next(x for x in groups if x['cohort']=='fresh10')
    roster=sorted(g['cases'].items(),key=lambda x:(x[1],x[0]))
    chosen=[roster[i] for i in (0,len(roster)//2,len(roster)-1)]
    group=dict(g,name=f'fresh10_qwen27b_smoke_{mode}',prompt='r41',version='13')
    path=ROOT/'MTP_SMOKE'/mode
    path.mkdir(parents=True,exist_ok=False)
    tick=monotonic()
    rows=[]
    with Sampler(relay) as sample, ThreadPoolExecutor(max_workers=3) as workers:
        jobs=[workers.submit(smoke_case,relay,group,a,n,ENDPOINTS[i%2],path) for i,(a,n) in enumerate(chosen)]
        for f in as_completed(jobs):
            row=f.result()
            rows.append(row)
            print(f'{mode} smoke {row["case"]}: JSON={row["parsed"] is not None} steps={row["steps_complete"]}',flush=True)
    report=sample.summary()|dict(seconds=round(monotonic()-tick,3),
           cases={x['case']:{k:x.get(k) for k in ('elapsed','finish_reason','steps_complete','reasoning_tokens','usage','error')}|
                  dict(valid_json=x['parsed'] is not None) for x in rows})
    write(path/'SUMMARY.json',report)
    return report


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
    assert queue.qsize()==60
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
                print(f'{len(out)}/60 [{replica}] {g["name"]}/{case} JSON={row["parsed"] is not None} '
                      f'retry={row["retries"]} elapsed={row["elapsed"]}',flush=True)

    decode_start=monotonic()
    with Sampler(relay) as sampler, ThreadPoolExecutor(max_workers=24) as work:
        threads=[work.submit(worker,r) for r in range(2) for _ in range(12)]
        for f in as_completed(threads):
            f.result()
    decode_seconds=monotonic()-decode_start
    wall=monotonic()-start
    assert len(out)==60
    output=sum((a.get('usage') or {}).get('completion_tokens') or 0 for r in out for a in r['attempts'])
    result=sampler.summary()|dict(mode=mode,receipts=60,attempts=sum(len(r['attempts']) for r in out),
        valid_json=sum(r['parsed'] is not None for r in out),wall_seconds=round(wall,3),
        decode_seconds=round(decode_seconds,3),throughput_cases_per_hour=60/wall*3600,
        generation_tokens_per_second=output/decode_seconds,output_tokens_all_attempts=output,
        global_workers=24,workers_per_replica=12)
    write(ROOT/'QWEN27B_DONE_R41.json',result)
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('phase',choices=('smoke','production'))
    cli.add_argument('mode',choices=('base','mtp','fallback'))
    arg=cli.parse_args()
    matrix=verify()
    assert len(matrix)==5 and sum(len(g['cases']) for g in matrix)==60
    with Relay(f'speed-{arg.mode}/runtime') as transport:
        (smoke if arg.phase=='smoke' else production)(matrix,arg.mode,transport)

