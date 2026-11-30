"""Pull exactly the 90 R4 Qwen receipts over the existing direct SFTP route."""
from pathlib import Path
import subprocess

from prepare_v12 import digest, read, write
from prepare_r4 import ROOT

REMOTE='/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/'+ROOT.name
SFTP=['sftp','-o','BatchMode=yes','-o','ConnectTimeout=10',
      '-o','ProxyCommand=none','-o','ProxyJump=none','-b','-','zhurong-hpc']


def gather():
    matrix=read(ROOT/'R4_MATRIX.json')['matrix']
    groups=[g for g in matrix if g['backend']=='qwen27b']
    names=['QWEN27B_DONE_R4.json','GPU_IDLE_AFTER.json','GPU_BEFORE.csv','GPU_AFTER.csv',
           'QWEN_CPU_PREFLIGHT_R4.json','qwen-r4-step.log','r4-preflight-205405.log']
    for g in groups:
        path=ROOT/'RAW'/g['name']
        path.mkdir(parents=True,exist_ok=True)
        names.extend(f'RAW/{g["name"]}/{case}.json' for case in g['cases'])
    expected=sum(len(g['cases']) for g in groups)
    assert expected==90
    cmd=f'lcd "{ROOT.as_posix()}"\ncd {REMOTE}\n'+''.join(f'get {n} {n}\n' for n in names)
    subprocess.run(SFTP,input=cmd,text=True,check=True,capture_output=True)
    assert read(ROOT/'QWEN27B_DONE_R4.json')['receipts']==90
    gpu=read(ROOT/'GPU_IDLE_AFTER.json')
    assert gpu['four_idle'] and gpu['model_stopped'] and len(gpu['hardware'])==4
    assert all(int(r[-1])==0 for r in gpu['hardware'])
    for g in groups:
        for case,steps in g['cases'].items():
            r=read(ROOT/'RAW'/g['name']/f'{case}.json')
            assert (r['group'],r['trajectory_id'],r['expected_steps'])==(g['name'],case,steps)
    write(ROOT/'COLLECT_R4_RECEIPT.json',dict(verified_receipts=expected,sha256={n:digest(ROOT/n) for n in names}))
    print(f'Validated 90 Qwen receipts and 4/4 idle cards (Slurm allocation {gpu["allocation"]}).')


if __name__=='__main__':
    gather()
