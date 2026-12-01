from collections import deque
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from time import sleep, time
from pathlib import Path
import subprocess
import sys

from request_narr3 import Job, MODEL, ROOT, Telemetry, b, generate, narr3, reasoning_counts, tokenize, utc
from service_backend import digest, read, write

FIRST = ('new20c_05', 'new20c_14')
PASSES = ('pass1', 'pass2')
LIMIT = 12


def verify():
    frozen = read(ROOT / 'FROZEN_NARR3.json')
    assert len(frozen['plan']) == 9 and len(frozen['inputs']) == 10
    assert all(digest(ROOT / name) == expected for name, expected in frozen['plan'].items())
    assert all(digest(ROOT / 'INPUTS' / name) == expected for name, expected in frozen['inputs'].items())
    assert 'ALL TESTS PASSED' in (ROOT / 'TESTS.log').read_text(encoding='utf-8').splitlines()
    return frozen['cases']


def idle_samples(relay):
    samples = []
    keys = ('num_requests_running', 'num_requests_waiting', 'generation_tokens_total', 'request_success_total')
    for i in range(2):
        snapshots = [relay.request(url + '/metrics', timeout=10) for url in b.ENDPOINTS]
        samples.append([{key: snap[key] for key in keys} for snap in snapshots])
        if i == 0:
            sleep(4)
    assert samples[0] == samples[1] and all(
        r['num_requests_running'] == r['num_requests_waiting'] == 0 for r in samples[-1]
    ), 'Service has ongoing work'
    return samples


def smoke(relay, ready):
    reply = relay.request(b.ENDPOINTS[0] + '/v1/chat/completions', dict(
        model=MODEL, messages=[dict(role='user', content='Reply only with OK.')],
        temperature=.6, top_p=.95, max_tokens=128, cache_salt='narr3-connectivity-smoke',
        chat_template_kwargs={'enable_thinking': True}), timeout=60)
    choice = reply['choices'][0]
    assert choice['finish_reason'] == 'stop' and choice['message']['content'].strip() == 'OK'
    write(b.READY, dict(ready, connectivity=dict(finish_reason='stop', content='OK', usage=reply.get('usage'))))


def run_batch(relay, names, traces, prompts, batch):
    jobs = [Job('needs', 'shared', name, narr3.needs_messages(prompts['needs'], traces[name]['question'])) for name in names]
    with ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        token_tasks = [pool.submit(tokenize, relay, i % 2, job.messages) for i, job in enumerate(jobs)]
        jobs = [Job(job.kind, job.group, job.alias, job.messages, future.result()) for job, future in zip(jobs, token_tasks)]
    jobs.sort(key=lambda job: (-job.prompt_tokens, job.alias))
    active, plan, completed = {}, [], []
    pending = deque()
    load = [0, 0]
    turn = 0
    with ThreadPoolExecutor(max_workers=2 * LIMIT) as pool:
        def submit(job):
            nonlocal turn
            replica = turn if load[turn] < LIMIT else 1 - turn
            assert load[replica] < LIMIT
            load[replica] += 1
            turn = 1 - replica
            active[pool.submit(generate, relay, replica, job)] = job, replica
            plan.append(dict(id=job.id, replica=replica, submitted_at=time()))

        for job in jobs:
            submit(job)
        while active:
            done, _ = wait(active, return_when=FIRST_COMPLETED)
            for future in sorted(done, key=lambda item: item.result()['completed_at']):
                job, replica = active.pop(future)
                load[replica] -= 1
                result = future.result()
                completed.append(result)
                if job.kind == 'needs':
                    try:
                        check = narr3.check_needs(traces[job.alias]['question'], result['parsed'])
                        needs_valid = result['valid'] and check['valid']
                    except (TypeError, ValueError, AttributeError, KeyError):
                        needs_valid = False
                    result['needs_valid'] = needs_valid
                    write(ROOT / 'RAW' / (job.id + '.json'), result)
                    if needs_valid:
                        messages = narr3.narr_messages(prompts['narr'], traces[job.alias], result['parsed'])
                        pending.extend(Job('narr', pass_id, job.alias, messages) for pass_id in PASSES)
                print(f'{batch} {len(completed)} {job.id} valid={result.get("needs_valid", result["valid"])} retries={result["retries"]}', flush=True)
                while pending and min(load) < LIMIT:
                    submit(pending.popleft())
    assert not pending
    write(ROOT / f'DISPATCH_{batch}.json', dict(per_replica_limit=LIMIT, submissions=plan))
    return completed


def render(names, destination, log_path):
    with log_path.open('wb') as log:
        result = subprocess.run([sys.executable, '-B', str(ROOT / 'narr3.py'), str(ROOT / 'INPUTS'),
                                str(ROOT / 'RAW'), str(destination), ','.join(names)],
                                stdout=log, stderr=subprocess.STDOUT)
    return result.returncode


def gate(first, returncode, totals):
    needs = {r['trajectory']: r.get('needs_valid', False) for r in first if r['stage'] == 'needs'}
    chains = {r['call_id']: r['valid'] for r in first if r['stage'] == 'narr'}
    expected_ids = {f'narr/{p}/{name}' for name in FIRST for p in PASSES}
    counts = {p: dict(coverage=totals.get(p, {}).get('coverage_ok_trajs'),
                      duplicates=totals.get(p, {}).get('duplicate_calls')) for p in PASSES}
    criteria = dict(needs_valid=set(needs) == set(FIRST) and all(needs.values()),
                    narr_json_valid=set(chains) == expected_ids and all(chains.values()),
                    coverage=all(c['coverage'] == 2 for c in counts.values()),
                    no_duplicate_calls=all(c['duplicates'] == 0 for c in counts.values()),
                    render_ok=returncode == 0)
    return dict(passed=all(criteria.values()), criteria=criteria, checks=counts,
                needs=needs, narr=chains, missing_narr=sorted(expected_ids - chains.keys()), render_exit=returncode)


def main():
    started = time()
    cases = verify()
    assert not (ROOT / 'RAW').exists(), 'Run output already exists'
    for group in PASSES:
        (ROOT / 'RAW' / 'narr' / group).mkdir(parents=True)
    traces = {name: b.sc.parse_traj((ROOT / 'INPUTS' / f'{name}.md').read_text(encoding='utf-8')) for name in cases}
    prompts = {kind: read(ROOT / file) for kind, file in [('needs', 'PROMPT_NEEDS_V1.json'), ('narr', 'PROMPT_NARR_V3.json')]}
    ready = b.wait_ready()
    completed = []
    with b.Relay('speed-mtp/runtime') as relay:
        write(ROOT / 'IDLE_PREFLIGHT.json', idle_samples(relay))
        smoke(relay, ready)
        print('Connectivity OK; pilot 05 and 14 only', flush=True)
        with Telemetry(relay) as telemetry:
            first = run_batch(relay, FIRST, traces, prompts, 'GATE')
            completed.extend(first)
            render_code = render(FIRST, ROOT / 'GATE_OUTPUT', ROOT / 'GATE_RENDER.log')
            checks_path = ROOT / 'GATE_OUTPUT' / 'NARR3_CHECKS.json'
            totals = read(checks_path)['per_pass_totals'] if render_code == 0 else {}
            decision = gate(first, render_code, totals)
            write(ROOT / 'GATE_NARR3.json', decision)
            print(f'Gate passed={decision["passed"]} criteria={decision["criteria"]}', flush=True)
            if decision['passed']:
                completed.extend(run_batch(relay, [name for name in cases if name not in FIRST], traces, prompts, 'MAIN'))
        write(ROOT / 'SERVER_METRICS.json', dict(summary=telemetry.summary(), snapshots=telemetry.snapshots))
        write(ROOT / 'REASONING_TOKENS.json', reasoning_counts(relay, completed))
        write(ROOT / 'IDLE_AFTER_RUN.json', idle_samples(relay))
    if decision['passed']:
        render_code = render(cases, ROOT, ROOT / 'RENDER.log')
    write(ROOT / 'RUN_DONE.json', dict(started_utc=utc(started), finished_utc=utc(time()),
        elapsed_seconds=time()-started, gate_passed=decision['passed'], formal_calls=len(completed), render_exit=render_code))
    print(f'Model requests complete: {len(completed)} formal calls; render returncode {render_code}', flush=True)


if __name__ == '__main__':
    main()
