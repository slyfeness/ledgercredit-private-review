from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from time import time
import hashlib
import json
import subprocess
import sys

from request_ref20c import Job, MODEL, ROOT, Telemetry, b, generate, reasoning_counts, tokenize, utc
from service_backend import read, write
from stop_ref20c import idle_samples, main as stop


def load_jobs(stage):
    for line in (ROOT/'plan/SHA256SUMS').read_text(encoding='utf-8-sig').splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            assert hashlib.sha256((ROOT/'plan'/name.lstrip('*')).read_bytes()).hexdigest() == digest, name
    assert 'ALL TESTS PASSED' in (ROOT/'TESTS.log').read_text(encoding='utf-8').splitlines()
    actual_count = len([line for line in (ROOT/'plan/SHA256SUMS').read_text(encoding='utf-8-sig').splitlines() if line.strip()])
    assert actual_count == 41
    inputs = ROOT.parents[1]/'chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD'
    for name, digest in read(ROOT/'PREFLIGHT.json')['inputs'].items():
        assert hashlib.sha256((inputs/name).read_bytes()).hexdigest() == digest, name
    files = {f.stem: read(f) for f in sorted((ROOT/(stage+'_JOBS')).glob('*.json'))}
    if stage == 'S1':
        expected = {f'new20c_{i:02}__{arm}' for i in range(1,21) for arm in ('s1-raw','s1-chain')}
        assert set(files) == expected
    else:
        union = read(ROOT/'UNION.json')
        expected = {}
        for tid, candidates in union.items():
            assert len({c['cid'] for c in candidates}) == len(candidates)
            for start in range(0,len(candidates),10):
                for arm in ('s2-raw','s2-chain'):
                    expected[f'{tid}__{arm}__p{1+start//10}'] = [c['cid'] for c in candidates[start:start+10]]
        assert set(files) == set(expected)
        assert all(row['meta']['cids'] == expected[name] for name, row in files.items())
    for name, row in files.items():
        tid, arm, *_ = name.split('__')
        meta = row['meta']
        assert (meta['tid'], meta['arm']) == (tid, arm)
        assert meta['enable_thinking'] is True
    return files


def smoke(relay, ready):
    checks = []
    for replica, thinking in ((0, True),):
        payload = dict(model=MODEL, messages=[dict(role='user', content='What is 17 + 24? Return only a JSON object with key answer.')],
                       temperature=.6, top_p=.95, max_tokens=512, chat_template_kwargs=dict(enable_thinking=thinking),
                       cache_salt=f'ref20c-toggle-{thinking}')
        res = relay.request(b.ENDPOINTS[replica]+'/v1/chat/completions', payload, timeout=180)
        msg = res['choices'][0]['message']
        thought = msg.get('reasoning_content') or msg.get('reasoning') or ''
        ok = bool(thought.strip()) if thinking else not thought.strip() and bool((msg.get('content') or '').strip())
        checks.append(dict(replica=replica, enable_thinking=thinking, passed=ok, payload=payload, response=res))
        write(ROOT/'RESIDENT_READY_REF20C.json', dict(service=ready, toggle_checks=checks, passed=len(checks)==1 and all(x['passed'] for x in checks)))
        assert ok, 'Per-request thinking toggle failed'


def dispatch(relay, stage, files):
    started = time()
    assert not any((ROOT/(stage+'_RESULTS')).glob('*.json')), 'Existing receipts: do not repeat calls'
    write(ROOT/'ACTIVE_PHASE.json',dict(stage=stage,calls=len(files),started_utc=utc(started)))
    with ThreadPoolExecutor(max_workers=12) as pool:
        lengths = {name: pool.submit(tokenize, relay, i % 2, row['messages'], row['meta']['enable_thinking'])
                   for i, (name, row) in enumerate(files.items())}
        measured = {}
        for name, future in lengths.items():
            try:
                tokens = future.result()
            except Exception as exc:
                write(ROOT/'INPUT_GATE_STOP.json', dict(stage=stage, request=name, error_type=type(exc).__name__,
                      http_status=getattr(exc,'code',None), formal_requests_sent=0))
                raise
            measured[name] = tokens
        lengths = measured
    too_long = {name:n for name,n in lengths.items() if not 0 < n < 98304-512}
    if too_long:
        write(ROOT/'INPUT_GATE_STOP.json', dict(stage=stage, context=98304, headroom=512, rejected=too_long, formal_requests_sent=0))
        raise RuntimeError('Input cannot fit the sealed context and headroom')
    jobs = [Job(stage.lower(), 'on' if files[name]['meta']['enable_thinking'] else 'off', 'once',
                name, files[name]['messages'], lengths[name])
            for name in sorted(files, key=lambda name: (-lengths[name], name))]
    payloads = [job.payload(job.prompt_tokens) for job in jobs]
    assert len({p['cache_salt'] for p in payloads}) == len(files)
    write(ROOT/(stage+'_DISPATCH.json'), dict(calls=len(files), per_replica_limit=12, started_utc=utc(started),
          jobs=[dict(id=j.id, replica=i%2, input_tokens=j.prompt_tokens, max_tokens=p['max_tokens'],
                     enable_thinking=p['chat_template_kwargs']['enable_thinking'], cache_salt=p['cache_salt'])
                for i, (j,p) in enumerate(zip(jobs,payloads))]))
    rows = []
    with Telemetry(relay) as stats, ThreadPoolExecutor(max_workers=12) as left, ThreadPoolExecutor(max_workers=12) as right:
        pools = left, right
        pending = [pools[i%2].submit(generate, relay, i%2, job) for i, job in enumerate(jobs)]
        print(f'{stage} queued {len(jobs)} independent requests', flush=True)
        for future in as_completed(pending):
            row = future.result()
            rows.append(row)
            print(f'{stage} {len(rows)}/{len(jobs)} {row["call_id"]} valid={row["valid"]} retries={row["retries"]}', flush=True)
    write(ROOT/(stage+'_SERVER_METRICS.json'), dict(summary=stats.summary(), snapshots=stats.snapshots))
    write(ROOT/(stage+'_REASONING_TOKENS.json'), reasoning_counts(relay, rows))
    assert len(rows) == len(files)


def frozen_cli(command, *args):
    proc = subprocess.run([sys.executable, '-B', str(ROOT/'plan/ref20c.py'), command, *map(str,args)],
                          cwd=ROOT.parent, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    # The frozen s2 collector prints positive-verdict counts to stdout.
    # Preserve only the completion receipt in the execution log.
    log = ROOT/(command.upper().replace('-','_')+'.log')
    content = (f'Exit {proc.returncode}\n'.encode() if command == 's2-collect' else proc.stdout)
    log.write_bytes(content + proc.stderr)
    proc.check_returncode()


def main():
    inputs = ROOT.parents[1]/'chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD'
    needs = ROOT/'plan/NEEDS_FROZEN'
    try:
        s1 = load_jobs('S1')
        ready = b.wait_ready()
        with b.Relay('speed-mtp/runtime') as relay:
            write(ROOT/'IDLE_PREFLIGHT.json', idle_samples(relay))
            smoke(relay, ready)
            print('Thinking-enabled smoke passed', flush=True)
            dispatch(relay,'S1',s1)
            frozen_cli('s1-collect', ROOT/'S1_JOBS',ROOT/'S1_RESULTS',inputs,needs,ROOT/'S1_PREDICTIONS.json')
            frozen_cli('union', ROOT/'S1_PREDICTIONS.json',ROOT/'UNION.json')
            frozen_cli('s2-jobs', ROOT/'UNION.json',ROOT/'CHAINS_RAWID',ROOT/'CHAINS_ORIG',ROOT/'S2_JOBS')
            s2 = load_jobs('S2')
            print('Union candidates:',sum(map(len,read(ROOT/'UNION.json').values())), '| S2 requests:',len(s2),flush=True)
            (ROOT/'S2_RESULTS').mkdir(exist_ok=True)
            dispatch(relay,'S2',s2)
            write(ROOT/'IDLE_AFTER_RUN.json', idle_samples(relay))
    finally:
        stop()
    frozen_cli('s2-collect', ROOT/'S2_JOBS',ROOT/'S2_RESULTS',inputs,needs,ROOT/'UNION.json',ROOT/'S2_PREDICTIONS.json')
    assert len(read(ROOT/'S1_PREDICTIONS.json')) == 40
    write(ROOT/'RUN_DONE.json', dict(s1_calls=len(s1),s2_calls=len(s2),service_step=b.SERVICE_STEP,finished_utc=utc(time())))


if __name__ == '__main__':
    main()
