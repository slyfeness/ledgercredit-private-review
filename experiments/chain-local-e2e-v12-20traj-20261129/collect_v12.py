"""Transfer only the specified private Qwen artifacts using the direct SSH route."""
import os
import subprocess
import sys

from prepare_v12 import IDS, ROOT, read

REMOTE='/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/'+ROOT.name
SSH=['-o','BatchMode=yes','-o','ConnectTimeout=10','-o','ProxyCommand=none','-o','ProxyJump=none']
ENV={k:v for k,v in os.environ.items() if k.upper() not in {'HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','DEEPSEEK_API_KEY'}}


def main():
    batch=[f'lcd "{ROOT.as_posix()}"',f'cd {REMOTE}',
           *[f'get {p}' for p in ('QWEN27B_DONE.json','GPU_IDLE_AFTER.json','GPU_BEFORE.csv','GPU_AFTER.csv',
                                  'QWEN_CPU_PREFLIGHT.json','qwen-step.log')]]
    groups=[f'qwen27b_v{v}_pass{p}' for v in ('11','12') for p in (1,2)]
    for group in groups:
        (ROOT/'RAW'/group).mkdir(parents=True,exist_ok=True)
        batch.extend(f'get RAW/{group}/{a}.json RAW/{group}/{a}.json' for a in IDS)
    out=subprocess.run(['sftp',*SSH,'-b','-','zhurong-hpc'],input=('\n'.join(batch)+'\n').encode(),
                       env=ENV,capture_output=True,timeout=240)
    if out.returncode:
        sys.stderr.write(out.stderr.decode(errors='replace'))
        out.check_returncode()
    status=read(ROOT/'GPU_IDLE_AFTER.json')
    assert status['four_idle'] and status['model_stopped'] and status['allocation']=='205054' and status['exit_code']==0
    assert read(ROOT/'QWEN27B_DONE.json')['receipts']==80
    assert all(read(ROOT/'RAW'/g/f'{a}.json')['trajectory_id']==a for g in groups for a in IDS)
    print('80 Qwen receipts pulled with 4/4 GPUs idle.')


if __name__=='__main__':
    main()
