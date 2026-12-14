"""Cluster driver for the independent-fragment M2 chain. Lives in the run folder next to Codex's copies of the
M2FULL request/service layer renamed *_m2ind* (see CODEX_INSTRUCTION_M2IND.md section 3.1).

  python -B run_m2ind.py --offline     driver self-test with a dummy relay (no GPU)
  python -B run_m2ind.py               formal run of every request in JOBS.jsonl (skips RAW files already present)
All requests are independent: they are sent at once, longest first, alternating replicas, 16 in flight per replica.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from time import sleep, time
import json
import sys
import threading

from request_m2ind import Job, MODEL, ROOT, Telemetry, b, generate, reasoning_counts, utc
from service_backend_m2ind import digest, read, write

PER_REPLICA = 16


def verify():
    sealed = read(ROOT / 'FROZEN_M2IND.json')
    assert all(digest(ROOT / name) == sha for name, sha in sealed['files'].items())
    assert 'ALL TESTS PASSED' in (ROOT / 'TESTS.log').read_text(encoding='utf-8')
    return sealed


def load_jobs(root=ROOT):
    specs = [json.loads(l) for l in (root / 'JOBS.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(specs) == 1384 and len({s['salt'] for s in specs}) == 1384
    sent = [s for s in specs if not s['skip']]
    assert len(sent) == 1374
    sent.sort(key=lambda s: (-len(s['messages'][1]['content']), s['pass'], s['job_id']))
    return sent


def idle_samples(relay):
    keys = ('num_requests_running', 'num_requests_waiting', 'generation_tokens_total', 'request_success_total')
    samples = []
    for i in range(2):
        snapshots = [relay.request(url + '/metrics', timeout=10) for url in b.ENDPOINTS]
        samples.append([{k: r[k] for k in keys} for r in snapshots])
        if i == 0:
            sleep(4)
    assert samples[0] == samples[1] and all(r['num_requests_running'] == r['num_requests_waiting'] == 0
                                            for r in samples[-1])
    return samples


def run(relay, sent, root=ROOT, log=print):
    todo = [s for s in sent if not (root / 'RAW_M2IND' / s['pass'] / (s['job_id'] + '.json')).exists()]
    rows, lock = [], threading.Lock()

    def one(replica, spec):
        r = generate(relay, replica, Job(spec, None), root)
        with lock:
            rows.append(r)
            if len(rows) % 50 == 0 or not r['valid']:
                log(f"{len(rows)}/{len(todo)} done; last {r['call_id']} valid={r['valid']} retries={r['retries']}")
        return r
    with ThreadPoolExecutor(max_workers=PER_REPLICA) as left, ThreadPoolExecutor(max_workers=PER_REPLICA) as right:
        pools = (left, right)
        futures = [pools[i % 2].submit(one, i % 2, s) for i, s in enumerate(todo)]
        for f in as_completed(futures):
            f.result()
    return rows, len(sent) - len(todo)


def offline():
    from tempfile import TemporaryDirectory
    import shutil

    class Dummy:
        def request(self, url, payload, timeout):
            if url.endswith('/tokenize'):
                return dict(count=1000)
            return dict(choices=[dict(finish_reason='stop', message=dict(content='* 当前认知：x', reasoning_content='t'))],
                        usage=dict(prompt_tokens=1000, completion_tokens=10))
    b.ENDPOINTS[:] = ['http://127.0.0.1:1', 'http://127.0.0.1:2']
    sent = load_jobs()
    with TemporaryDirectory() as path:
        root = Path(path)
        rows, resumed = run(Dummy(), sent, root, log=lambda *a: None)
        assert len(rows) == 1374 and resumed == 0 and all(r['valid'] for r in rows)
        assert all(r['max_tokens'] + r['input_tokens'] == 98304 for r in rows)
        one = json.loads((root / 'RAW_M2IND' / 'pass1' / 'new20c_13' / 'S02_c3.json').read_text(encoding='utf-8'))
        assert one['cache_salt'] == 'ledger-m2ind-20261212-pass1-new20c_13-S02-c3'
        (root / 'RAW_M2IND' / 'pass2' / 'new20c_07' / 'S02_c1.json').unlink()
        rows2, resumed2 = run(Dummy(), sent, root, log=lambda *a: None)
        assert len(rows2) == 1 and resumed2 == 1373, (len(rows2), resumed2)
    print('ALL DRIVER TESTS PASSED', flush=True)


def main():
    if sys.argv[1:] == ['--offline']:
        return offline()
    started = time()
    verify()
    sent = load_jobs()
    ready = b.wait_ready()
    with b.Relay() as relay:
        smoke = relay.request(b.ENDPOINTS[0] + '/v1/chat/completions', dict(model=MODEL,
            messages=[dict(role='user', content='Reply only with OK.')], temperature=.6, top_p=.95,
            max_tokens=64, cache_salt='m2ind-connectivity-smoke', chat_template_kwargs={'enable_thinking': True}),
            timeout=90)
        msg = smoke['choices'][0]
        assert msg['finish_reason'] == 'stop' and msg['message']['content'].strip() == 'OK'
        write(b.READY, dict(ready, service_step=b.SERVICE_STEP, smoke=dict(content='OK', finish_reason='stop',
                                                                            usage=smoke['usage'])))
        write(ROOT / 'IDLE_PREFLIGHT.json', idle_samples(relay))
        with Telemetry(relay) as stats:
            submitted = time()
            print(f'Queued {len(sent)} independent requests, {PER_REPLICA} concurrent per replica.', flush=True)
            rows, resumed = run(relay, sent, log=lambda m: print(m, flush=True))
            finished = time()
        write(ROOT / 'SERVER_METRICS.json', dict(summary=stats.summary(), snapshots=stats.snapshots))
        write(ROOT / 'REASONING_TOKENS.json', reasoning_counts(relay, rows))
        write(ROOT / 'IDLE_AFTER_RUN.json', idle_samples(relay))
    verify()
    write(ROOT / 'RUN_DONE.json', dict(started_utc=utc(started), finished_utc=utc(time()), elapsed_seconds=time() - started,
          formal_wall_seconds=finished - submitted, new_calls=len(rows), resumed_raw_files=resumed,
          invalid=[r['call_id'] for r in rows if not r['valid']], service_step=b.SERVICE_STEP))
    print(f'Done: {len(rows)} new calls, {resumed} already present.', flush=True)


if __name__ == '__main__':
    main()
