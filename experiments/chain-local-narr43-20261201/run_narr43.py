from concurrent.futures import ThreadPoolExecutor, as_completed
from time import sleep, time
import subprocess
import sys

import narr43
from request_narr43 import Job, MODEL, ROOT, Telemetry, b, generate, reasoning_counts, tokenize, utc
from service_backend import digest, read, write

PASSES = ('pass1','pass2')


def verify():
    sealed=read(ROOT/'FROZEN_NARR43.json')
    assert [len(sealed[k]) for k in ('plan','inputs','needs')]==[39,8,8]
    for root,key in ((ROOT,'plan'),(ROOT/'INPUTS','inputs'),(ROOT,'needs')):
        assert all(digest(root/name)==sha for name,sha in sealed[key].items()),key
    assert (ROOT/'TESTS.log').read_text(encoding='utf-8').splitlines().count('ALL TESTS PASSED')==2
    for r in sealed['reused']:
        assert digest(ROOT/r['target'])==r['sha256']
    return sealed


def messages_for(case,prompt):
    trace=b.sc.parse_traj((ROOT/'INPUTS'/f'{case}.md').read_bytes().decode('utf-8'))
    needs=read(ROOT/'RAW'/'needs'/f'{case}.json')['parsed']
    assert isinstance(needs,dict)
    return narr43.narr_messages(prompt,trace,needs)


def idle_samples(relay):
    keys=('num_requests_running','num_requests_waiting','generation_tokens_total','request_success_total')
    samples=[]
    for i in range(2):
        snapshots=[relay.request(url+'/metrics',timeout=10) for url in b.ENDPOINTS]
        samples.append([{k:r[k] for k in keys} for r in snapshots])
        if i==0: sleep(4)
    assert samples[0]==samples[1] and all(r['num_requests_running']==r['num_requests_waiting']==0 for r in samples[-1])
    return samples


def smoke(relay,ready):
    reply=relay.request(b.ENDPOINTS[0]+'/v1/chat/completions',dict(model=MODEL,
        messages=[dict(role='user',content='Reply only with OK.')],temperature=.6,top_p=.95,
        max_tokens=64,cache_salt='narr43-connectivity-smoke',
        chat_template_kwargs={'enable_thinking':True}),timeout=60)
    choice=reply['choices'][0]
    assert choice['finish_reason']=='stop' and choice['message']['content'].strip()=='OK'
    write(b.READY,dict(ready,connectivity=dict(content='OK',finish_reason='stop',usage=reply.get('usage'))))


def main():
    started=time()
    sealed=verify()
    cases=sealed['cases']
    prompt=read(ROOT/'PROMPT_NARR_V43.json')
    messages={case:messages_for(case,prompt) for case in cases}
    assert len(cases)==len(messages)==8
    assert not (ROOT/'DISPATCH.json').exists() and not any((ROOT/'RAW/narr').rglob('*.*'))
    if sys.argv[1:]==['--offline']:
        job=Job('narr','pass2','new20c_06',messages['new20c_06'],60000,sealed['needs']['RAW/needs/new20c_06.json'])
        assert job.payload(60000)['max_tokens']==37792
        assert job.payload(60000)['cache_salt']=='ledger-n43-20261201-pass2-new20c_06'
        print('Driver preflight passed for all 8 inputs and frozen needs',flush=True)
        return
    ready=b.wait_ready()
    with b.Relay('speed-mtp/runtime') as relay:
        write(ROOT/'IDLE_PREFLIGHT.json',idle_samples(relay))
        smoke(relay,ready)
        with ThreadPoolExecutor(max_workers=12) as pool:
            pending={case:pool.submit(tokenize,relay,i%2,messages[case]) for i,case in enumerate(cases)}
            lengths={case:f.result() for case,f in pending.items()}
        jobs=[Job('narr',p,case,messages[case],lengths[case],sealed['needs'][f'RAW/needs/{case}.json'])
              for case in sorted(cases,key=lambda a:(-lengths[a],a)) for p in PASSES]
        assert len(jobs)==16
        write(ROOT/'DISPATCH.json',dict(per_replica_limit=12,service_step=b.SERVICE_STEP,submissions=[dict(id=j.id,
            replica=i%2,input_tokens=j.prompt_tokens,max_tokens=j.payload(j.prompt_tokens)['max_tokens'],
            needs_sha256=j.needs_sha256) for i,j in enumerate(jobs)]))
        rows=[]
        with Telemetry(relay) as stats, ThreadPoolExecutor(max_workers=12) as left, ThreadPoolExecutor(max_workers=12) as right:
            pools=(left,right)
            active=[pools[i%2].submit(generate,relay,i%2,j) for i,j in enumerate(jobs)]
            print('Queued 16 new calls, 8 per replica, maximum concurrency 12 per replica.',flush=True)
            for future in as_completed(active):
                r=future.result()
                rows.append(r)
                print(f"{len(rows)}/16 {r['call_id']} valid={r['valid']} retries={r['retries']}",flush=True)
        write(ROOT/'SERVER_METRICS.json',dict(summary=stats.summary(),snapshots=stats.snapshots))
        write(ROOT/'REASONING_TOKENS.json',reasoning_counts(relay,rows))
        write(ROOT/'IDLE_AFTER_RUN.json',idle_samples(relay))
    verify()
    with (ROOT/'RENDER.log').open('wb') as log:
        render_code=subprocess.run([sys.executable,'-B',str(ROOT/'narr43.py'),str(ROOT/'INPUTS'),str(ROOT/'RAW'),
             str(ROOT/'OUT'),','.join(cases)],stdout=log,stderr=subprocess.STDOUT).returncode
    assert render_code==0
    with (ROOT/'RENDER_V42.log').open('wb') as log:
        reuse_code=subprocess.run([sys.executable,'-B',str(ROOT/'narr43.py'),str(ROOT/'INPUTS'),str(ROOT/'REUSED/v42'),str(ROOT/'OUT_V42'),','.join(cases)],stdout=log,stderr=subprocess.STDOUT).returncode
    print(f'Frozen checker exit={render_code}, reused v42 exit={reuse_code}',flush=True)
    write(ROOT/'RUN_DONE.json',dict(started_utc=utc(started),finished_utc=utc(time()),elapsed_seconds=time()-started,
          formal_calls=len(rows),render_exit=render_code,reused_render_exit=reuse_code,service_step=b.SERVICE_STEP))
    assert render_code==reuse_code==0


if __name__=='__main__':
    main()
