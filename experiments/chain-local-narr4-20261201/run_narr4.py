from concurrent.futures import ThreadPoolExecutor, as_completed
from time import sleep, time
import subprocess
import sys

import narr4
from request_narr4 import Job, MODEL, ROOT, Telemetry, b, generate, reasoning_counts, tokenize, utc
from service_backend import digest, read, write

PASSES = ('pass1', 'pass2')


def verify():
    sealed = read(ROOT/'FROZEN_NARR4.json')
    assert [len(sealed[key]) for key in ('plan','inputs','needs')] == [12,4,4]
    for key, root in [('plan', ROOT), ('inputs', ROOT/'INPUTS'), ('needs', ROOT)]:
        assert all(digest(root/name) == sha for name, sha in sealed[key].items()), key
    assert 'ALL TESTS PASSED' in (ROOT/'TESTS.log').read_text(encoding='utf-8').splitlines()
    return sealed['cases']


def idle_samples(relay):
    samples = []
    keys = ('num_requests_running','num_requests_waiting','generation_tokens_total','request_success_total')
    for i in range(2):
        snapshots=[relay.request(url+'/metrics',timeout=10) for url in b.ENDPOINTS]
        samples.append([{key: snap[key] for key in keys} for snap in snapshots])
        if i == 0:
            sleep(4)
    assert samples[0] == samples[1]
    assert all(r['num_requests_running']==r['num_requests_waiting']==0 for r in samples[-1])
    return samples


def smoke(relay, ready):
    reply = relay.request(b.ENDPOINTS[0]+'/v1/chat/completions',dict(
        model=MODEL, messages=[dict(role='user',content='Reply only with OK.')],
        temperature=.6, top_p=.95, max_tokens=64, cache_salt='narr4-connectivity-smoke',
        chat_template_kwargs={'enable_thinking':True}),timeout=60)
    choice = reply['choices'][0]
    assert choice['finish_reason']=='stop' and choice['message']['content'].strip()=='OK'
    write(b.READY, dict(ready, step_id=b.SERVICE_STEP, connectivity=dict(finish_reason='stop',content='OK',usage=reply.get('usage'))))


def render(cases):
    with (ROOT/'RENDER.log').open('wb') as log:
        return subprocess.run([sys.executable,'-B',str(ROOT/'narr4.py'),str(ROOT/'INPUTS'),str(ROOT/'RAW'),
                               str(ROOT),','.join(cases)],stdout=log,stderr=subprocess.STDOUT).returncode


def main():
    start = time()
    cases = verify()
    assert not (ROOT/'DISPATCH.json').exists() and not any((ROOT/'RAW'/'narr').rglob('*.*')), 'Run already has output'
    for pass_id in PASSES:
        (ROOT/'RAW'/'narr'/pass_id).mkdir(parents=True, exist_ok=True)
    prompt = read(ROOT/'PROMPT_NARR_V4.json')
    messages = {}
    for case in cases:
        trace = b.sc.parse_traj((ROOT/'INPUTS'/f'{case}.md').read_text(encoding='utf-8'))
        needs = read(ROOT/'RAW'/'needs'/f'{case}.json')
        assert needs['valid'] and needs['needs_valid']
        messages[case] = narr4.narr_messages(prompt,trace,needs['parsed'])
    ready = b.wait_ready()
    assert ready['tp']==2 and len(ready['replicas'])==2
    with b.Relay('speed-mtp/runtime') as relay:
        write(ROOT/'IDLE_PREFLIGHT.json',idle_samples(relay))
        smoke(relay,ready)
        with ThreadPoolExecutor(max_workers=4) as pool:
            tasks = {alias:pool.submit(tokenize,relay,i%2,messages[alias]) for i,alias in enumerate(cases)}
            tokens = {alias:t.result() for alias,t in tasks.items()}
        jobs = [Job('narr',pass_id,case,messages[case],tokens[case])
                for case in sorted(cases,key=lambda case:(-tokens[case],case)) for pass_id in PASSES]
        assert len(jobs)==8 and all(0<j.prompt_tokens<98304-512 for j in jobs)
        completed = []
        write(ROOT/'DISPATCH.json',dict(concurrency_limit_per_replica=12,
            submissions=[dict(id=j.id,replica=i%2,input_tokens=j.prompt_tokens,
                              max_tokens=j.payload(j.prompt_tokens)['max_tokens']) for i,j in enumerate(jobs)]))
        with Telemetry(relay) as stats, ThreadPoolExecutor(max_workers=8) as pool:
            active = [pool.submit(generate,relay,i%2,j) for i,j in enumerate(jobs)]
            print('Dispatched all 8 chain requests',flush=True)
            for future in as_completed(active):
                row = future.result()
                completed.append(row)
                print(f"{len(completed)}/8 {row['call_id']} valid={row['valid']} retries={row['retries']}",flush=True)
        write(ROOT/'SERVER_METRICS.json',dict(summary=stats.summary(),snapshots=stats.snapshots))
        write(ROOT/'REASONING_TOKENS.json',reasoning_counts(relay,completed))
        write(ROOT/'IDLE_AFTER_RUN.json',idle_samples(relay))
    render_status = render(cases)
    write(ROOT/'RUN_DONE.json',dict(started_utc=utc(start), finished_utc=utc(time()), elapsed_seconds=time()-start,
                                   formal_calls=len(completed), render_exit=render_status, service_step=b.SERVICE_STEP))
    assert render_status==0, 'Frozen renderer failed. See RENDER.log.'


if __name__=='__main__':
    main()
