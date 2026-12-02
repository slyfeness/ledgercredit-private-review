from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from time import time
import hashlib
import json
import subprocess
import sys

from request_ref20d import Job, MODEL, ROOT, Telemetry, b, generate, reasoning_counts, tokenize, utc
from service_backend import read, write
from stop_ref20d import idle_samples, main as stop


def load_jobs(stage):
    for line in (ROOT/'plan/SHA256SUMS').read_text(encoding='utf-8-sig').splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            assert hashlib.sha256((ROOT/'plan'/name.lstrip('*')).read_bytes()).hexdigest() == digest, name
    assert 'ALL TESTS PASSED' in (ROOT/'TESTS.log').read_text(encoding='utf-8').splitlines()
    actual_count = len([line for line in (ROOT/'plan/SHA256SUMS').read_text(encoding='utf-8-sig').splitlines() if line.strip()])
    assert actual_count == 40
    inputs = ROOT.parents[1]/'chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD'
    for name, digest in read(ROOT/'PREFLIGHT.json')['inputs'].items():
        assert hashlib.sha256((inputs/name).read_bytes()).hexdigest() == digest, name
    files = {f.stem: read(f) for f in sorted((ROOT/(stage+'_JOBS')).glob('*.json'))}
    if stage == 'S1':
        assert set(files) == {f'new20c_{i:02}__s1-raw' for i in range(1,21)}
    else:
        assert stage in ('FULL','POINT','PACKET')
        union = read(ROOT/'UNION.json')
        expected = {}
        for tid, candidates in union.items():
            assert len({c['cid'] for c in candidates}) == len(candidates)
            for start in range(0,len(candidates),10):
                expected[f'{tid}__{stage.lower()}__p{1+start//10}'] = [c['cid'] for c in candidates[start:start+10]]
        assert set(files) == set(expected)
        assert all(row['meta']['cids'] == expected[name] for name,row in files.items())
    for name,row in files.items():
        tid, arm, *_ = name.split('__')
        assert (row['meta']['tid'],row['meta']['arm']) == (tid,arm)
        assert row['meta']['enable_thinking'] is True
    return files


def smoke(relay, ready):
    checks = []
    for replica, thinking in ((0, True),):
        payload = dict(model=MODEL, messages=[dict(role='user', content='What is 17 + 24? Return only a JSON object with key answer.')],
                       temperature=.6, top_p=.95, max_tokens=512, chat_template_kwargs=dict(enable_thinking=thinking),
                       cache_salt=f'ref20d-toggle-{thinking}')
        res = relay.request(b.ENDPOINTS[replica]+'/v1/chat/completions', payload, timeout=180)
        msg = res['choices'][0]['message']
        thought = msg.get('reasoning_content') or msg.get('reasoning') or ''
        ok = bool(thought.strip()) if thinking else not thought.strip() and bool((msg.get('content') or '').strip())
        checks.append(dict(replica=replica, enable_thinking=thinking, passed=ok, payload=payload, response=res))
        write(ROOT/'RESIDENT_READY_REF20D.json', dict(service=ready, toggle_checks=checks, passed=len(checks)==1 and all(x['passed'] for x in checks)))
        assert ok, 'Per-request thinking toggle failed'


def dispatch(relay, stage, files):
    started = time()
    destinations = {result_kind(name).upper() for name in files}
    for kind in destinations:
        assert not any((ROOT/(kind+'_RESULTS')).glob('*.json')), 'Existing receipts: do not repeat calls'
        (ROOT/(kind+'_RESULTS')).mkdir(exist_ok=True)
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
    jobs = [Job(result_kind(name), 'on' if files[name]['meta']['enable_thinking'] else 'off', 'once',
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


def result_kind(name):
    arm = name.split('__')[1]
    return 's1' if arm == 's1-raw' else arm


def frozen_cli(module, command, *args, label=None):
    proc = subprocess.run([sys.executable,'-B',str(ROOT/'plan'/module),command,*map(str,args)],
                          cwd=ROOT.parent, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    # Keep completion status in the logs when frozen collect prints positive counts.
    log = ROOT/((label or command.upper().replace('-','_'))+'.log')
    content = f'Exit {proc.returncode}\n'.encode() if command == 'collect' else proc.stdout
    log.write_bytes(content + proc.stderr)
    proc.check_returncode()


def main():
    inputs = ROOT.parents[1]/'chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD'
    needs = ROOT/'plan/NEEDS_FROZEN'
    union = ROOT/'UNION.json'
    raw = ROOT/'CHAINS_RAWID'
    packets = ROOT/'PACKETS'
    try:
        s1 = load_jobs('S1')
        ready = b.wait_ready()
        with b.Relay('speed-mtp/runtime') as relay:
            write(ROOT/'IDLE_PREFLIGHT.json',idle_samples(relay))
            smoke(relay,ready)
            print('Thinking-enabled smoke passed',flush=True)
            dispatch(relay,'S1',s1)
            frozen_cli('ref20c.py','s1-collect',ROOT/'S1_JOBS',ROOT/'S1_RESULTS',inputs,needs,ROOT/'S1_PREDICTIONS.json')
            frozen_cli('ref20c.py','union',ROOT/'S1_PREDICTIONS.json',union)
            for kind in ('full','point'):
                frozen_cli('ref20d.py',kind+'-jobs',union,raw,ROOT/(kind.upper()+'_JOBS'))
                (ROOT/(kind.upper()+'_RESULTS')).mkdir(exist_ok=True)
            full,point = load_jobs('FULL'),load_jobs('POINT')
            assert not full.keys() & point.keys()
            print('Union candidates:',sum(map(len,read(union).values())), '| FULL/POINT requests:',len(full),len(point),flush=True)
            dispatch(relay,'FULL_POINT',full|point)
            frozen_cli('ref20d.py','packets',union,ROOT/'POINT_JOBS',ROOT/'POINT_RESULTS',inputs,needs,packets)
            frozen_cli('ref20d.py','packet-jobs',union,packets,ROOT/'PACKET_JOBS')
            packet = load_jobs('PACKET')
            (ROOT/'PACKET_RESULTS').mkdir(exist_ok=True)
            dispatch(relay,'PACKET',packet)
            write(ROOT/'IDLE_AFTER_RUN.json',idle_samples(relay))
    finally:
        stop()
    frozen_cli('ref20d.py','collect',ROOT/'FULL_JOBS',ROOT/'FULL_RESULTS',inputs,needs,union,'-',ROOT/'S2_FULL.json',label='COLLECT_FULL')
    frozen_cli('ref20d.py','collect',ROOT/'PACKET_JOBS',ROOT/'PACKET_RESULTS',inputs,needs,union,packets,ROOT/'S2_PACKET.json',label='COLLECT_PACKET')
    f = read(ROOT/'S2_FULL.json')
    p = read(ROOT/'S2_PACKET.json')
    assert not f.keys() & p.keys()
    write(ROOT/'S2_PREDICTIONS.json',f|p)
    assert len(read(ROOT/'S1_PREDICTIONS.json')) == 20
    write(ROOT/'RUN_DONE.json',dict(s1_calls=len(s1),full_calls=len(full),point_calls=len(point),packet_calls=len(packet),
                                   service_step=b.SERVICE_STEP,finished_utc=utc(time())))


if __name__ == '__main__':
    main()
