from datetime import datetime, timezone
from hashlib import sha256
from inspect import getsource
from pathlib import Path
from shutil import copy2
import json

import narr45
import run_narr45 as run
from service_backend_narr45 import read, write

ROOT=run.ROOT


def verify_gpu_idle():
    b=run.b
    assert b.SERVICE_STEP=='207439.27' and b.SERVICE_STEP not in b.active_steps()
    alloc=b.remote("squeue -h -j 207439 -o '%i|%T|%N|%e'").stdout
    assert any(x.startswith('207439|RUNNING|') for x in alloc.splitlines())
    sacct=b.remote("sacct -j 207439.27 -n -P -o JobID,State,ExitCode").stdout
    assert any(x.startswith('207439.27|CANCELLED|') for x in sacct.splitlines())
    before=b.remote(f'cat {b.LOCATION}/runtime/GPU_BEFORE.csv').stdout.splitlines()
    expected={int(row.split(',')[0]):int(row.split(',')[-1]) for row in before}
    assert len(expected)==4
    ids=','.join(map(str,expected))
    command=f'srun --jobid=207439 --overlap --exact --gres=none -N1 -n1 -c2 nvidia-smi --id={ids}'
    rows=b.remote(command+' --query-gpu=index,name,memory.total,memory.used --format=csv,noheader,nounits').stdout.splitlines()
    readouts={int(row.split(',')[0]):int(row.split(',')[-1]) for row in rows}
    assert readouts==expected
    apps=b.remote(command+' --query-compute-apps=pid --format=csv,noheader,nounits').stdout.strip()
    assert not apps
    write(ROOT/'GPU_IDLE_AFTER_NARR45.json',dict(model_stopped=True,matches_idle_baseline=True,allocation_id='207439',
         service_step=b.SERVICE_STEP,prior_mib=expected,after_mib=readouts,gpu_compute_processes=0,
         service_sacct=sacct.strip(),allocation_live=alloc.strip(),verification='independent NVML readings on allocated node'))


def main():
    sealed=run.verify()
    verify_gpu_idle()
    execution=read(ROOT/'RUN_DONE.json')
    assert execution['formal_calls']==102 and execution['render_exit']==1
    assert 'IndexError: list index out of range' in (ROOT/'RENDER.log').read_text(encoding='utf-8')
    copy2(ROOT/'RUN_DONE.json',ROOT/'RUN_DONE_ORIGINAL.json')
    source=getsource(narr45.render45)
    anchor='    for i, ln in enumerate(lines):\n'
    new=anchor+"        if ln == '## 终局':\n            break\n"
    assert source.count(anchor)==1
    namespace=dict(vars(narr45))
    exec(compile(source.replace(anchor,new,1),str(ROOT/'narr45.py')+' (presentation guard)','exec'),namespace)
    previous={
        p.relative_to(ROOT/'OUT').as_posix():sha256(p.read_bytes()).hexdigest()
        for p in (ROOT/'OUT').rglob('*') if p.is_file()
    }
    assert previous
    narr45.render45=namespace['render45']
    output=ROOT/'OUT'
    report=narr45.merge(str(run.INPUTS),str(run.MANIFEST),str(ROOT/'NEEDS_REF'),str(ROOT/'JOBS.jsonl'),
                        str(ROOT/'RAW45'),str(output))
    assert all(sha256((output/path).read_bytes()).hexdigest()==value for path,value in previous.items())
    for sub,ext in [('NORMALISED','json'),('LEDGERS','json'),('CHAINS_FOR_CLAUDE','md')]:
        assert len(list((output/sub).glob(f'*/*.{ext}')))==40
    assert sum(r['calls'] for r in report['per_pass_merge'].values())==102
    assert all(r['calls_ok']==51 for r in report['per_pass_merge'].values())
    assert run.verify()==sealed
    correction=dict(original_render_exit=1,missing_after_first_render=40-len([p for p in previous if p.startswith('CHAINS_FOR_CLAUDE/')]),
        adapter_render_exit=0,existing_files_reproduced_byte_for_byte=len(previous),
        change='Limit enrichment of the search table to the part before the terminal section.',
        raw_and_frozen_file_hashes_untouched=True,verified=datetime.now(timezone.utc).isoformat())
    write(ROOT/'RENDER_RECOVERY.json',correction)
    write(ROOT/'RUN_DONE.json',dict(execution,render_exit=0,original_render_exit=1,render_recovery=correction))
    print(json.dumps(correction,ensure_ascii=False))


if __name__=='__main__':
    main()
