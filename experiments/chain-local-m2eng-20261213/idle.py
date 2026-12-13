from baseline import *
import csv,subprocess,os,time
def mem(n):return list(csv.reader((R/'runtime'/n).read_text().splitlines()))
old=mem('GPU_BEFORE.csv')
initial=mem('GPU_AFTER.csv')
assert os.environ['SLURM_JOB_ID']=='214928' and (R/'END.json').exists()
devices=os.environ['CUDA_VISIBLE_DEVICES']
assert len(devices.split(','))==4
def query(s):
    return subprocess.check_output(['nvidia-smi','--id='+devices,'--query-'+s,'--format=csv,noheader,nounits'],text=True).strip()
for i in range(2):assert 'Finished server process' in (R/f'runtime/replica-{i}/server.log').read_text(errors='ignore')
samples=[]
for i in range(2):
    if i:time.sleep(3)
    assert not query('compute-apps=pid')
    cards=list(csv.reader(query('gpu=index,name,memory.total,memory.used').splitlines()))
    assert [a[:3] for a in cards]==[a[:3] for a in old] and all(int(a[-1])<=4 for a in cards)
    samples.append(cards)
info=dict(allocation='214928',step='486',initial_exit_code=1,reason='Immediate used MiB differed from pre-launch, idle confirmed by separate inspection',before=old,immediate=initial,recheck_step=os.environ['SLURM_STEP_ID'],samples=samples,hardware=cards,compute_apps=0,model_stopped=True,four_idle=True)
write(R/'GPU_IDLE.json',info)
print(info)

