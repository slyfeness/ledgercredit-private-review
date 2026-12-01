from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from hashlib import sha256
from time import sleep, time
import json
import subprocess
import sys

import narr2
import narr4s
from request_s20 import Job, MODEL, ROOT, Telemetry, b, generate, reasoning_counts, tokenize, utc
from service_backend import digest, read, write

PASSES = ('pass1','pass2')
PROMPTS = {'v2':'PROMPT_NARR_V2.json','v4s':'PROMPT_NARR_V4_SELF_NEEDS.json'}


@dataclass(frozen=True)
class ComparisonJob(Job):
    arm: str = ''

    @property
    def id(self):
        return f'{self.arm}/narr/{self.group}/{self.alias}'

    def payload(self,tokens):
        prefix = {'v2':'n2x20','v4s':'n4s20'}[self.arm]
        return dict(super().payload(tokens),cache_salt=f'ledger-{prefix}-20261201-{self.group}-{self.alias}')


def verify():
    sealed = read(ROOT/'FROZEN_NARR4S20.json')
    reused = read(ROOT/'REUSED.json')
    assert len(sealed['plan'])==10 and len(sealed['inputs'])==20
    assert len(reused['records'])==reused['total']==28 and reused['counts']=={'v2':20,'v4s':8}
    assert all(digest(ROOT/name)==value for name,value in sealed['plan'].items())
    assert all(digest(ROOT/'INPUTS'/name)==value for name,value in sealed['inputs'].items())
    assert all(digest(ROOT/r['destination'])==r['sha256'] for r in reused['records'])
    assert 'ALL TESTS PASSED' in (ROOT/'TESTS.log').read_text(encoding='utf-8').splitlines()
    return sealed['cases'], reused['records']


def message_sets(cases):
    prompts = {arm:read(ROOT/name) for arm,name in PROMPTS.items()}
    inputs = {case:(ROOT/'INPUTS'/f'{case}.md').read_bytes().decode('utf-8') for case in cases}
    return {'v2':{case:narr2.narr_messages(prompts['v2'],text) for case,text in inputs.items()},
            'v4s':{case:narr4s.messages(prompts['v4s'],b.sc.parse_traj(text)) for case,text in inputs.items()}}


def digest_messages(messages):
    return sha256(json.dumps(messages,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def idle_samples(relay):
    keys = ('num_requests_running','num_requests_waiting','generation_tokens_total','request_success_total')
    samples = []
    for i in range(2):
        snapshots = [relay.request(url+'/metrics',timeout=10) for url in b.ENDPOINTS]
        samples.append([{key:snap[key] for key in keys} for snap in snapshots])
        if i==0: sleep(4)
    assert samples[0]==samples[1] and all(r['num_requests_running']==r['num_requests_waiting']==0 for r in samples[-1])
    return samples


def smoke(relay,ready):
    reply = relay.request(b.ENDPOINTS[0]+'/v1/chat/completions',dict(model=MODEL,
        messages=[dict(role='user',content='Reply only with OK.')], temperature=.6, top_p=.95,
        max_tokens=64,cache_salt='narr4s20-connectivity-smoke',
        chat_template_kwargs={'enable_thinking':True}),timeout=60)
    choice=reply['choices'][0]
    assert choice['finish_reason']=='stop' and choice['message']['content'].strip()=='OK'
    write(b.READY,dict(ready,connectivity=dict(content='OK',finish_reason='stop',usage=reply.get('usage'))))


def render(cases):
    codes={}
    for arm,script,raw_subdir,out in [('v4s','narr4s.py','RAW/v4s','V4S_OUT'),('v2','narr2.py','RAW/v2/narr','V2_OUT')]:
        with (ROOT/f'RENDER_{arm}.log').open('wb') as log:
            codes[arm]=subprocess.run([sys.executable,'-B',str(ROOT/script),str(ROOT/'INPUTS'),str(ROOT/raw_subdir),
                str(ROOT/out),','.join(cases)],stdout=log,stderr=subprocess.STDOUT).returncode
        print(f'{arm} frozen checker exit={codes[arm]}',flush=True)
    return codes


def main():
    start=time()
    cases,reused=verify()
    messages=message_sets(cases)
    skipped = {(r['version'],r['pass_id'],r['trajectory']) for r in reused}
    for rec in reused:
        raw = read(ROOT/rec['destination'])
        assert raw['messages_sha256']==digest_messages(messages[rec['version']][rec['trajectory']]), rec['destination']
    assert not (ROOT/'DISPATCH.json').exists()
    targets=[(arm,p,case) for arm in PROMPTS for p in PASSES for case in cases if (arm,p,case) not in skipped]
    assert sum(a=='v2' for a,_,_ in targets)==20 and sum(a=='v4s' for a,_,_ in targets)==32
    if sys.argv[1:]==['--offline']:
        assert ComparisonJob('narr','pass1','new20c_01',[],arm='v2').payload(60000)['max_tokens']==37792
        print('Verified all 28 reused message hashes and the 52 new destinations',flush=True)
        return
    ready=b.wait_ready()
    with b.Relay('speed-mtp/runtime') as relay:
        write(ROOT/'IDLE_PREFLIGHT.json',idle_samples(relay))
        smoke(relay,ready)
        groups=sorted({(arm,case) for arm,p,case in targets})
        with ThreadPoolExecutor(max_workers=12) as pool:
            pending={(arm,case):pool.submit(tokenize,relay,i%2,messages[arm][case]) for i,(arm,case) in enumerate(groups)}
            lengths={key:f.result() for key,f in pending.items()}
        targets.sort(key=lambda key:(-lengths[key[0],key[2]],key[0],key[2],key[1]))
        jobs=[ComparisonJob('narr',p,case,messages[arm][case],lengths[arm,case],arm) for arm,p,case in targets]
        write(ROOT/'DISPATCH.json',dict(per_replica_limit=12,service_step=b.SERVICE_STEP,submissions=[dict(id=j.id,
              version=j.arm,replica=i%2,input_tokens=j.prompt_tokens,max_tokens=j.payload(j.prompt_tokens)['max_tokens'])
              for i,j in enumerate(jobs)]))
        completed=[]
        with Telemetry(relay) as telemetry, ThreadPoolExecutor(max_workers=12) as left, ThreadPoolExecutor(max_workers=12) as right:
            pools=(left,right)
            active=[pools[i%2].submit(generate,relay,i%2,job) for i,job in enumerate(jobs)]
            print('Queued all 52 new calls, 26 per replica; maximum concurrency 12 per replica.',flush=True)
            for future in as_completed(active):
                row=future.result()
                completed.append(row)
                print(f"{len(completed)}/52 {row['call_id']} valid={row['valid']} retries={row['retries']}",flush=True)
        write(ROOT/'SERVER_METRICS.json',dict(summary=telemetry.summary(),snapshots=telemetry.snapshots))
        write(ROOT/'REASONING_TOKENS.json',reasoning_counts(relay,completed))
        write(ROOT/'IDLE_AFTER_RUN.json',idle_samples(relay))
    verify()
    codes=render(cases)
    write(ROOT/'RUN_DONE.json',dict(started_utc=utc(start),finished_utc=utc(time()),elapsed_seconds=time()-start,
        formal_calls=len(completed),service_step=b.SERVICE_STEP,render_exit=codes))
    assert all(code==0 for code in codes.values())


if __name__=='__main__':
    main()
