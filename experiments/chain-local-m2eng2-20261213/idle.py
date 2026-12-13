from baseline import *
import os,csv,time,subprocess
conf=read(R/'CONFIG.json')
d=R/'runtime'
assert os.environ['SLURM_JOB_ID']==conf['job']=='214928'
devices=os.environ['CUDA_VISIBLE_DEVICES']
assert len(devices.split(','))==4
assert (R/'END.json').is_file() and (R/'STOP_M2IND').exists()
before=list(csv.reader((d/'GPU_BEFORE.csv').read_text().splitlines()))
after=list(csv.reader((d/'GPU_AFTER.csv').read_text().splitlines()))
for n in range(2):
    assert 'Finished server process' in (d/f'replica-{n}'/'server.log').read_text(errors='ignore')
def query(s):
    return subprocess.check_output(['nvidia-smi','--id='+devices,'--query-'+s,'--format=csv,noheader,nounits'],text=True).strip()
samples=[]
for i in range(2):
    if i:time.sleep(3)
    assert not query('compute-apps=pid')
    hardware=list(csv.reader(query('gpu=index,name,memory.total,memory.used').splitlines()))
    assert len(hardware)==4 and [a[:3] for a in hardware]==[a[:3] for a in before] and all(int(a[-1])<=4 for a in hardware)
    samples.append(hardware)
receipt=d/'GPU_IDLE_M2IND_SERVICE.json'
info=dict(allocation='214928',step=conf['step'],before=before,immediate=after,recheck_step=os.environ['SLURM_STEP_ID'],samples=samples,hardware=hardware,compute_apps=0,model_stopped=True,four_idle=True,service_receipt=read(receipt) if receipt.exists() else None)
write(R/'GPU_IDLE.json',info)
print(info)
