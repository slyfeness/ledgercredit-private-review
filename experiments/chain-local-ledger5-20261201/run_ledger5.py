from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from time import time
import hashlib,json,subprocess,sys,traceback
from request_ledger5 import Job,MODEL,ROOT,Telemetry,b,generate,reasoning_counts,tokenize,utc
from service_backend import read,write,digest
from stop_ledger5 import idle_samples

TIDS=['new20c_'+x for x in ('06','09','10','13','15','16','18','19')]
RUNS=[('off','pass1'),('off','pass2'),('on','pass1')]

def verify():
    count=0
    for line in (ROOT/'plan/SHA256SUMS').read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():continue
        sha,name=line.split(maxsplit=1);assert digest(ROOT/'plan'/name.lstrip('*'))==sha,name;count+=1
    assert count==35
    for row in read(ROOT/'PREFLIGHT.json')['inputs']:assert digest(ROOT/row['path'])==row['sha256']
    assert 'ALL TESTS PASSED' in (ROOT/'TESTS.log').read_text(encoding='utf-8')
    assert 'OK' in (ROOT/'DRIVER_TESTS.log').read_text(encoding='utf-8')
    return count

def frozen(command,area,*args,render=False):
    area.mkdir(parents=True,exist_ok=True)
    script=ROOT/'plan'/('narr43.py' if render else 'ledger5.py')
    argv=[sys.executable,'-B',str(script)]+([] if render else [command])+list(map(str,args))
    with (area/(command+'.log')).open('wb') as log:
        proc=subprocess.run(argv,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
    assert proc.returncode==0,(command,area,proc.returncode)

def toggle_smoke(relay,ready):
    records=[]
    for replica,thinking in ((0,False),(1,True)):
        payload=dict(model=MODEL,messages=[dict(role='user',content='What is 17 + 24? Return only a JSON object with key answer.')],temperature=.6,top_p=.95,max_tokens=512,
                     chat_template_kwargs={'enable_thinking':thinking},cache_salt=f'l5-20261201-toggle-{thinking}')
        started=time();res=relay.request(b.ENDPOINTS[replica]+'/v1/chat/completions',payload,timeout=180)
        choice=res['choices'][0];msg=choice['message'];thought=msg.get('reasoning_content') or msg.get('reasoning') or ''
        ok=bool(thought.strip()) if thinking else not thought.strip() and bool((msg.get('content') or '').strip())
        records.append(dict(replica=replica,enable_thinking=thinking,passed=ok,payload=payload,response=res,elapsed=time()-started))
        write(ROOT/'RESIDENT_READY_LEDGER5.json',dict(service=ready,toggle_checks=records,passed=len(records)==2 and all(x['passed'] for x in records)))
        assert ok,'Thinking toggle smoke failed; do not restart with different settings'

def prepare_length(relay,replica,messages,thinking):
    # A failed preflight tokenizer is retried and recorded by generate(), not a phase-wide failure.
    try:return tokenize(relay,replica,messages,thinking)
    except (OSError,TimeoutError):return None

def phase(relay,group,pas,kind,area):
    started=time();indir=area/('J_'+kind.upper());dest=area/kind.upper()
    messages={p.stem:read(p)['messages'] for p in sorted(indir.glob('*.json'))}
    assert not any(dest.glob('*.json')),'Do not overwrite/reissue existing receipts'
    with ThreadPoolExecutor(max_workers=12) as pool:
        futures={cid:pool.submit(prepare_length,relay,i%2,msg,group=='on') for i,(cid,msg) in enumerate(messages.items())}
        lengths={cid:f.result() for cid,f in futures.items()}
    jobs=[Job(kind,group,pas,cid,messages[cid],lengths[cid]) for cid in sorted(messages,key=lambda c:(-(lengths[c] or 0),c))]
    assert len({j.id for j in jobs})==len(jobs)
    write(area/f'DISPATCH_{kind}.json',dict(per_replica_limit=12,tokenize_preflight_failures=[c for c,n in lengths.items() if n is None],submissions=[dict(id=j.id,replica=i%2,input_tokens=j.prompt_tokens,max_tokens=j.payload(j.prompt_tokens)['max_tokens'] if j.prompt_tokens else None) for i,j in enumerate(jobs)]))
    write(ROOT/'ACTIVE_PHASE.json',dict(group=group,pass_id=pas,phase=kind,calls=len(jobs),started_utc=utc(started)))
    rows=[]
    with Telemetry(relay) as stats,ThreadPoolExecutor(max_workers=12) as left,ThreadPoolExecutor(max_workers=12) as right:
        pools=(left,right);active=[pools[i%2].submit(generate,relay,i%2,j) for i,j in enumerate(jobs)]
        print(f'{group}/{pas}/{kind} queued {len(jobs)} requests',flush=True)
        for f in as_completed(active):
            r=f.result();rows.append(r);print(f'{group}/{pas}/{kind} {len(rows)}/{len(jobs)} valid={r["valid"]} retries={r["retries"]}',flush=True)
    write(area/f'METRICS_{kind}.json',dict(summary=stats.summary(),snapshots=stats.snapshots))
    write(area/f'REASONING_TOKENS_{kind}.json',reasoning_counts(relay,rows))
    write(area/f'DONE_{kind}.json',dict(calls=len(rows),valid=sum(r['valid'] for r in rows),started_utc=utc(started),finished_utc=utc(time()),elapsed_seconds=time()-started))
    return len(rows)

def main():
    start=time();counts=[]
    try:
        verify()
        ready=b.wait_ready()
        with b.Relay('speed-mtp/runtime') as relay:
            write(ROOT/'IDLE_PREFLIGHT.json',idle_samples(relay));toggle_smoke(relay,ready)
            for group,pas in RUNS:
                area=ROOT/'L5'/group/pas;area.mkdir(parents=True,exist_ok=True)
                common=(ROOT/'INPUTS',ROOT/'plan/NEEDS_FROZEN',','.join(TIDS))
                frozen('evid-jobs',area,*common,area/'J_EVID');n1=phase(relay,group,pas,'evid',area)
                frozen('stage-jobs',area,*common,area/'EVID',area/'J_STAGE',area/'PROPS');n2=phase(relay,group,pas,'stage',area)
                frozen('claim-jobs',area,*common,area/'PROPS',area/'STAGE',area/'J_CLAIM');n3=phase(relay,group,pas,'claim',area)
                frozen('assemble',area,*common,area/'PROPS',area/'STAGE',area/'CLAIM',ROOT/'L5'/group/'RAWLIKE',pas)
                counts.append(dict(group=group,pass_id=pas,evid=n1,stage=n2,claim=n3));write(ROOT/'COMPLETED_RUNS.json',counts)
                if pas=='pass2' or group=='on':
                    frozen('render',ROOT/'L5'/group,ROOT/'INPUTS',ROOT/'L5'/group/'RAWLIKE',ROOT/'L5'/group/'OUT',','.join(TIDS),render=True)
                verify()
            write(ROOT/'IDLE_AFTER_RUN.json',idle_samples(relay))
        write(ROOT/'INFERENCE_DONE.json',dict(runs=counts,started_utc=utc(start),finished_utc=utc(time()),service_step=b.SERVICE_STEP))
    except Exception:
        (ROOT/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
    finally:
        import stop_ledger5
        stop_ledger5.main()
    write(ROOT/'RUN_DONE.json',dict(runs=counts,service_step=b.SERVICE_STEP,finished_utc=utc(time())))
    print('LEDGER5 completed; models stopped; allocation retained.',flush=True)

if __name__=='__main__':main()
