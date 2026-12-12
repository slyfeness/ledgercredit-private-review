from concurrent.futures import ThreadPoolExecutor, as_completed
from time import sleep, time
import subprocess
import sys

import json
from request_m2full import Job, MODEL, ROOT, Telemetry, b, generate, reasoning_counts, tokenize, utc
from service_backend_m2full import digest, read, write

PASSES = ('pass1','pass2')


CASES=tuple(f'new20c_{i:02d}' for i in range(1,21))
INPUTS=ROOT/'inputs'
def verify():
    sealed=read(ROOT/'FROZEN_M2FULL.json')
    assert all(digest(ROOT/name)==sha for name,sha in sealed['files'].items())
    assert 'ALL TESTS PASSED' in (ROOT/'TESTS.log').read_text(encoding='utf-8')
    return sealed

def planned_jobs(sealed):
    specs=[json.loads(line) for line in (ROOT/'JOBS.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(specs)==40 and len({j['salt'] for j in specs})==40
    views={ps:{} for ps in PASSES}
    for j in specs:
        assert j['config']=='M2FULL' and j['tid']==j['job_id'] and j['tid'] in CASES
        assert j['salt']==f"ledger-m2full-20261212-{j['pass']}-{j['tid']}"
        views[j['pass']][j['tid']]=j['messages']
    assert views['pass1']==views['pass2'] and set(views['pass1'])==set(CASES)
    return specs

def idle_samples(relay):
    keys=('num_requests_running','num_requests_waiting','generation_tokens_total','request_success_total')
    samples=[]
    for i in range(2):
        snapshots=[relay.request(url+'/metrics',timeout=10) for url in b.ENDPOINTS]
        samples.append([{k:r[k] for k in keys} for r in snapshots])
        if i==0: sleep(4)
    assert samples[0]==samples[1] and all(r['num_requests_running']==r['num_requests_waiting']==0 for r in samples[-1])
    return samples


def main():
    started=time()
    sealed=verify()
    specs=planned_jobs(sealed)
    assert not (ROOT/'DISPATCH.json').exists() and not any((ROOT/'RAW_M2FULL').rglob('*.json'))
    if sys.argv[1:]==['--offline']:
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from urllib.error import HTTPError
        def response(content='| Markdown |',finish='stop',thinking='text'):
            return dict(choices=[dict(finish_reason=finish,message=dict(content=content,reasoning_content=thinking))])
        class Dummy:
            def __init__(self,replies):
                self.replies=iter(replies)
            def request(self,url,payload,timeout):
                value=next(self.replies)
                if isinstance(value,Exception):
                    raise value
                return value
        b.ENDPOINTS[:] = ['http://127.0.0.1:1', 'http://127.0.0.1:2']
        jobs=[Job(spec,19000) for spec in specs]
        job=jobs[0]
        assert job.payload(job.prompt_tokens)['max_tokens']+job.prompt_tokens==98304
        assert all(j.payload(j.prompt_tokens)['messages'] is j.spec['messages'] for j in jobs)
        for values,success,retries in [
            ([response()],True,0),
            
            ([response(thinking=''),response(thinking='')],True,1),
            ([response(' '),response(finish='length'),HTTPError('',503,'',None,None),response()],True,3),
            ([response(finish='length') for _ in range(4)],False,3),
        ]:
            with TemporaryDirectory() as path:
                item=generate(Dummy(values),0,job,Path(path))
                assert item['valid']==success and item['retries']==retries
                assert item['rows']==job.spec['rows'] and item['config']==job.spec['config']
                assert (Path(path)/'RAW_M2FULL'/(job.id+'.json')).is_file()
        print('ALL DRIVER TESTS PASSED',flush=True)
        return
    ready=b.wait_ready()
    with b.Relay() as relay:
        smoke=relay.request(b.ENDPOINTS[0]+'/v1/chat/completions',dict(model=MODEL,
            messages=[dict(role='user',content='Reply only with OK.')],temperature=.6,top_p=.95,
            max_tokens=64,cache_salt='m2full-connectivity-smoke',
            chat_template_kwargs={'enable_thinking':True}),timeout=90)
        msg=smoke['choices'][0]
        assert msg['finish_reason']=='stop' and msg['message']['content'].strip()=='OK'
        write(b.READY,dict(ready,service_step=b.SERVICE_STEP,smoke=dict(content='OK',finish_reason='stop',usage=smoke['usage'])))
        write(ROOT/'IDLE_PREFLIGHT.json',idle_samples(relay))
        with ThreadPoolExecutor(max_workers=12) as pool:
            counts=list(pool.map(lambda v:tokenize(relay,v[0]%2,v[1]['messages']),enumerate(specs)))
        jobs=[Job(spec,n) for spec,n in sorted(zip(specs,counts),key=lambda v:(-v[1],v[0]['job_id'],v[0]['pass']))]
        assert len(jobs)==40
        write(ROOT/'DISPATCH.json',dict(per_replica_limit=12,service_step=b.SERVICE_STEP,
           submissions=[dict(id=j.id,replica=i%2,input_tokens=j.prompt_tokens,
                             max_tokens=j.payload(j.prompt_tokens)['max_tokens'],cache_salt=j.spec['salt'])
                        for i,j in enumerate(jobs)]))
        rows=[]
        with Telemetry(relay) as stats, ThreadPoolExecutor(max_workers=12) as left, ThreadPoolExecutor(max_workers=12) as right:
            submitted=time()
            pools=(left,right)
            active=[pools[i%2].submit(generate,relay,i%2,j) for i,j in enumerate(jobs)]
            print(f'Queued {len(jobs)} frozen jobs, 12 concurrent per replica.',flush=True)
            for f in as_completed(active):
                r=f.result()
                rows.append(r)
                print(f"{len(rows)}/{len(jobs)} {r['call_id']} valid={r['valid']} retries={r['retries']}",flush=True)
            generation_finished=time()
        write(ROOT/'SERVER_METRICS.json',dict(summary=stats.summary(),snapshots=stats.snapshots))
        write(ROOT/'REASONING_TOKENS.json',reasoning_counts(relay,rows))
        write(ROOT/'IDLE_AFTER_RUN.json',idle_samples(relay))
    verify()
    with (ROOT/'RENDER.log').open('wb') as log:
        render=subprocess.run([sys.executable,'-B',str(ROOT/'m2full.py'),'check',str(INPUTS),
              str(ROOT/'NEEDS_REF'),str(ROOT/'JOBS.jsonl'),str(ROOT/'RAW_M2FULL'),str(ROOT/'OUT')],
              stdout=log,stderr=subprocess.STDOUT).returncode
    write(ROOT/'RUN_DONE.json',dict(started_utc=utc(started),finished_utc=utc(time()),elapsed_seconds=time()-started,
          formal_wall_seconds=generation_finished-submitted,formal_calls=len(rows),render_exit=render,service_step=b.SERVICE_STEP))
    print(f'Frozen check and render exit={render}',flush=True)
    assert render==0


if __name__=='__main__':
    main()
