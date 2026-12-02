from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from time import time
import hashlib
import json
import subprocess
import sys

from request_ref20 import Job, MODEL, ROOT, Telemetry, b, generate, reasoning_counts, tokenize, utc
from service_backend import read, write
from stop_ref20 import idle_samples, main as stop


def load_jobs():
    for line in (ROOT/'plan/SHA256SUMS').read_text(encoding='utf-8-sig').splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            assert hashlib.sha256((ROOT/'plan'/name.lstrip('*')).read_bytes()).hexdigest() == digest, name
    assert 'ALL TESTS PASSED' in (ROOT/'TESTS.log').read_text(encoding='utf-8').splitlines()
    files = {f.stem: read(f) for f in sorted((ROOT/'JOBS').glob('*.json'))}
    expected = {f'new20c_{i:02}__{arm}__{mode}' for i in range(1, 21)
                for arm in ('read', 'scan') for mode in ('think', 'nothink')}
    assert set(files) == expected
    for name, row in files.items():
        tid, arm, mode = name.split('__')
        meta = row['meta']
        assert (meta['tid'], meta['arm'], meta['run']) == (tid, arm, mode)
        assert meta['enable_thinking'] is (mode == 'think')
    return files


def smoke(relay, ready):
    checks = []
    for replica, thinking in ((0, False), (1, True)):
        payload = dict(model=MODEL, messages=[dict(role='user', content='What is 17 + 24? Return only a JSON object with key answer.')],
                       temperature=.6, top_p=.95, max_tokens=512, chat_template_kwargs=dict(enable_thinking=thinking),
                       cache_salt=f'ref20-toggle-{thinking}')
        res = relay.request(b.ENDPOINTS[replica]+'/v1/chat/completions', payload, timeout=180)
        msg = res['choices'][0]['message']
        thought = msg.get('reasoning_content') or msg.get('reasoning') or ''
        ok = bool(thought.strip()) if thinking else not thought.strip() and bool((msg.get('content') or '').strip())
        checks.append(dict(replica=replica, enable_thinking=thinking, passed=ok, payload=payload, response=res))
        write(ROOT/'RESIDENT_READY_REF20.json', dict(service=ready, toggle_checks=checks, passed=len(checks)==2 and all(x['passed'] for x in checks)))
        assert ok, 'Per-request thinking toggle failed'


def dispatch(relay, files):
    started = time()
    assert not any((ROOT/'RESULTS').glob('*.json')), 'Existing receipts: do not repeat calls'
    with ThreadPoolExecutor(max_workers=12) as pool:
        lengths = {name: pool.submit(tokenize, relay, i % 2, row['messages'], row['meta']['enable_thinking'])
                   for i, (name, row) in enumerate(files.items())}
        lengths = {name: future.result() for name, future in lengths.items()}
    jobs = [Job('discover', 'on' if files[name]['meta']['enable_thinking'] else 'off', 'once',
                name, files[name]['messages'], lengths[name])
            for name in sorted(files, key=lambda name: (-lengths[name], name))]
    payloads = [job.payload(job.prompt_tokens) for job in jobs]
    assert len({p['cache_salt'] for p in payloads}) == 80
    write(ROOT/'DISPATCH.json', dict(calls=80, per_replica_limit=12, started_utc=utc(started),
          jobs=[dict(id=j.id, replica=i%2, input_tokens=j.prompt_tokens, max_tokens=p['max_tokens'],
                     enable_thinking=p['chat_template_kwargs']['enable_thinking'], cache_salt=p['cache_salt'])
                for i, (j,p) in enumerate(zip(jobs,payloads))]))
    rows = []
    with Telemetry(relay) as stats, ThreadPoolExecutor(max_workers=12) as left, ThreadPoolExecutor(max_workers=12) as right:
        pools = left, right
        pending = [pools[i%2].submit(generate, relay, i%2, job) for i, job in enumerate(jobs)]
        print('80 independent requests queued across both replicas', flush=True)
        for future in as_completed(pending):
            row = future.result()
            rows.append(row)
            print(f'{len(rows)}/80 {row["call_id"]} valid={row["valid"]} retries={row["retries"]}', flush=True)
    write(ROOT/'SERVER_METRICS.json', dict(summary=stats.summary(), snapshots=stats.snapshots))
    write(ROOT/'REASONING_TOKENS.json', reasoning_counts(relay, rows))
    assert len(rows) == 80


def main():
    try:
        files = load_jobs()
        ready = b.wait_ready()
        with b.Relay('speed-mtp/runtime') as relay:
            write(ROOT/'IDLE_PREFLIGHT.json', idle_samples(relay))
            smoke(relay, ready)
            print('Thinking toggle checks both passed', flush=True)
            dispatch(relay, files)
            write(ROOT/'IDLE_AFTER_RUN.json', idle_samples(relay))
    finally:
        stop()
    with (ROOT/'COLLECT.log').open('wb') as log:
        subprocess.run([sys.executable, '-B', str(ROOT/'plan/ref20.py'), 'collect', str(ROOT/'JOBS'),
                        str(ROOT/'RESULTS'), str(ROOT/'PREDICTIONS_REF20.json')], cwd=ROOT.parent,
                       check=True, stdout=log, stderr=subprocess.STDOUT)
    assert len(read(ROOT/'PREDICTIONS_REF20.json')) == 80
    write(ROOT/'RUN_DONE.json', dict(calls=80, service_step=b.SERVICE_STEP, finished_utc=utc(time())))


if __name__ == '__main__':
    main()
