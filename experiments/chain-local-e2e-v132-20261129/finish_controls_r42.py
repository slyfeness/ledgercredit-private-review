"""Finish the added controls and certify the second temporary service shutdown."""
from time import monotonic,sleep
import subprocess
import sys

from drive_r42 import ROOT,active,stop,status,epoch
from prepare_v12 import read,write
from run_controls_r42 import bind


def main():
    bind()
    limit=monotonic()+2400
    path=ROOT/'RESIDENT_READY_R42_CONTROLS.json'
    while not path.exists() and monotonic()<limit:
        sleep(6)
    if not path.exists():
        raise TimeoutError('Control service readiness did not materialize.')
    ready=read(path)
    assert ready['job']+'.'+str(ready['step']) in active()
    status('running_controls',mode='mtp',step=ready['step'])
    begin=monotonic()
    time_start=epoch()
    frozen_idle=ROOT/'GPU_IDLE_AFTER_R42_PRIMARY.json'
    original_idle=read(ROOT/'GPU_IDLE_AFTER_R42.json')
    assert original_idle['four_idle']
    if not frozen_idle.exists():
        write(frozen_idle,original_idle)
    try:
        subprocess.run([sys.executable,'-B',str(ROOT/'run_controls_r42.py')],cwd=ROOT,check=True)
    finally:
        final_idle=stop('controls',ready)
        write(ROOT/'GPU_IDLE_AFTER_R42.json',final_idle)
    result=read(ROOT/'QWEN27B_CONTROLS_DONE_R42.json')
    write(ROOT/'R42_CONTROLS_SPEED_RECEIPT.json',dict(started_utc=time_start,completed_utc=epoch(),
          controller_seconds=round(monotonic()-begin,3),production=result,step=ready['step'],external_calls=0))
    status('completed_all',mode='mtp',receipts=result['receipts']+70,gpu_idle=True)


if __name__=='__main__':
    main()

