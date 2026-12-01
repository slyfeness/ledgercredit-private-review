from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from time import time
import hashlib,json,os,subprocess,sys
from request_mech43b import Job,MODEL,ROOT,Telemetry,b,generate,reasoning_counts,tokenize,utc
from service_backend import read,write,digest
from stop_mech43b import idle_samples
RUN=ROOT.parent

def verify():
    counts={}
    for root,checksum,label in [(ROOT/'plan','SHA256SUMS','plan'),(RUN,str(ROOT/'STAGE1_SHA256SUMS'),'stage1')]:
        n=0
        for line in (root/checksum).read_text(encoding='utf-8').splitlines():
            if not line.strip():continue
            sha,name=line.split(maxsplit=1);name=name.lstrip('*');assert digest(root/name)==sha,(label,name);n+=1
        counts[label]=n
    assert counts==dict(plan=13,stage1=257)
    assert 'ALL TESTS PASSED' in (ROOT/'TESTS.log').read_text(encoding='utf-8').splitlines()
    manifest=read(ROOT/'manifest.json')
    assert len(manifest)==80 and {x['chain_id'] for x in manifest}=={f'm{i:02}' for i in range(1,81)}
    for x in manifest:
        assert (RUN/x['needs']).is_file()
        if x['parsed']:assert (RUN/x['parsed']).is_file()
    return manifest

def frozen_cli(command,*args):
    with (ROOT/f'{command.upper()}.log').open('wb') as log:
        proc=subprocess.run([sys.executable,'-B',str(ROOT/'plan/mech43b.py'),command,*map(str,args)],cwd=RUN,stdout=log,stderr=subprocess.STDOUT)
    assert proc.returncode==0,(command,proc.returncode)

def smoke(relay,ready):
    out=relay.request(b.ENDPOINTS[0]+'/v1/chat/completions',dict(model=MODEL,messages=[dict(role='user',content='Reply only with OK.')],temperature=.6,top_p=.95,max_tokens=64,cache_salt='mech43b-connectivity-smoke',chat_template_kwargs={'enable_thinking':True}),timeout=60)
    c=out['choices'][0];assert c['finish_reason']=='stop' and c['message']['content'].strip()=='OK'
    write(ROOT/'RESIDENT_READY_MECH43B.json',dict(ready,connectivity=dict(content='OK',finish_reason='stop',usage=out['usage'])))

def phase(relay,stage,ids):
    t=time();step='step1' if stage=='S1' else 'step2';indir=ROOT/('J1' if stage=='S1' else 'J2')
    messages={cid:read(indir/f'{cid}.{step}.json')['messages'] for cid in ids}
    assert not any((ROOT/stage).glob('*.json'))
    with ThreadPoolExecutor(max_workers=12) as pool:
        futures={cid:pool.submit(tokenize,relay,i%2,msg) for i,(cid,msg) in enumerate(messages.items())}
        lengths={cid:f.result() for cid,f in futures.items()}
    jobs=[Job(stage,stage,cid,messages[cid],lengths[cid]) for cid in sorted(ids,key=lambda c:(-lengths[c],c))]
    assert len({j.payload(j.prompt_tokens)['cache_salt'] for j in jobs})==len(jobs)
    write(ROOT/f'DISPATCH_{stage}.json',dict(per_replica_limit=12,submissions=[dict(id=j.id,replica=i%2,input_tokens=j.prompt_tokens,max_tokens=j.payload(j.prompt_tokens)['max_tokens'],messages_sha256=digest(indir/f'{j.alias}.{step}.json')) for i,j in enumerate(jobs)]))
    write(ROOT/'ACTIVE_PHASE.json',dict(phase=stage,started_utc=utc(t),calls=len(jobs)))
    rows=[]
    with Telemetry(relay) as stats,ThreadPoolExecutor(max_workers=12) as left,ThreadPoolExecutor(max_workers=12) as right:
        pools=(left,right);active=[pools[i%2].submit(generate,relay,i%2,j) for i,j in enumerate(jobs)]
        print(f'{stage} queued {len(active)} independent requests, per replica limit12',flush=True)
        for f in as_completed(active):
            r=f.result();rows.append(r);print(f'{stage} {len(rows)}/{len(jobs)} {r["call_id"]} valid={r["valid"]} retries={r["retries"]}',flush=True)
    write(ROOT/f'METRICS_{stage}.json',dict(summary=stats.summary(),snapshots=stats.snapshots))
    write(ROOT/f'REASONING_TOKENS_{stage}.json',reasoning_counts(relay,rows))
    write(ROOT/f'DONE_{stage}.json',dict(calls=len(rows),valid=sum(r['valid'] for r in rows),started_utc=utc(t),finished_utc=utc(time()),elapsed_seconds=time()-t))
    return rows

def main():
    start=time();manifest=verify()
    if sys.argv[1:]==['--offline']:
        for stage in ('S1','S2'):
            j=Job(stage,stage,'m01',[],60000);p=j.payload(60000)
            assert p['max_tokens']==37792 and p['cache_salt']==f'mech43b-20261201-m01-{stage.lower()}'
            assert p['chat_template_kwargs']=={'enable_thinking':True} and p['temperature']==.6 and p['top_p']==.95 and 'response_format' not in p
        assert b.JOB=='207439'
        print('DRIVER TESTS PASSED; sealed request builder, 80 IDs, independent salts, original settings.',flush=True);return
    ready=b.wait_ready()
    try:
        with b.Relay('speed-mtp/runtime') as relay:
            write(ROOT/'IDLE_PREFLIGHT.json',idle_samples(relay));smoke(relay,ready)
            s1=phase(relay,'S1',[x['chain_id'] for x in manifest])
            eligible={r['trajectory'] for r in s1 if r['valid'] and isinstance(r['parsed'],dict)}
            filtered=[m for m in manifest if m['chain_id'] in eligible]
            write(ROOT/'STEP2_MANIFEST.json',filtered);write(ROOT/'SKIPPED_STEP2.json',[m['chain_id'] for m in manifest if m['chain_id'] not in eligible])
            frozen_cli('step2',RUN/'INPUTS',ROOT/'STEP2_MANIFEST.json',ROOT/'S1',ROOT/'J2')
            s2=phase(relay,'S2',[m['chain_id'] for m in filtered]) if filtered else []
            write(ROOT/'IDLE_AFTER_RUN.json',idle_samples(relay))
        verify()
        write(ROOT/'INFERENCE_DONE.json',dict(step1=len(s1),step2=len(s2),service_step=b.SERVICE_STEP,started_utc=utc(start),finished_utc=utc(time())))
    finally:
        import stop_mech43b
        stop_mech43b.main()
    frozen_cli('collect',ROOT/'manifest.json',ROOT/'S1',ROOT/'S2',ROOT/'PREDICTIONS.json')
    assert len(read(ROOT/'PREDICTIONS.json'))==80
    write(ROOT/'RUN_DONE.json',dict(step1=len(s1),step2=len(s2),collected=80,service_step=b.SERVICE_STEP,finished_utc=utc(time())))
    print('MECH43B run complete; model stopped; 80 chains collected.',flush=True)

if __name__=='__main__':main()
