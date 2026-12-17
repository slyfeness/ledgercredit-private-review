import os,sys,shutil,hashlib,json,subprocess
from pathlib import Path
out=Path(os.environ['OUT'])
j=Path(os.environ['j'])
w=Path(os.environ['w'])
base=out/'private'/('weight_restore'+sys.argv[1])
base.mkdir(mode=0o700)
def overlay(src,dst,selected):
    dst.mkdir(exist_ok=True)
    for ch in src.iterdir():
        if ch.name=='__pycache__':continue
        sel=[s for s in selected if s.split('/')[0]==ch.name]
        sub=dst/ch.name
        if not sel:sub.symlink_to(ch)
        elif ch.is_dir():overlay(ch,sub,[s.split('/',1)[1] for s in sel])
        else:shutil.copyfile(ch,sub)
def edit(path,old,new):
    f=base/path
    assert not f.is_symlink() and f.resolve().is_relative_to(base.resolve())
    txt=f.read_text();assert txt.count(old)==1,(path,old,txt.count(old))
    txt=txt.replace(old,new)
    compile(txt,str(f),'exec');f.write_text(txt)
def insert(path,old,add):edit(path,old,old+'\n'+add)
sg='srt/managers/scheduler.py'
mx='srt/managers/scheduler_update_weights_mixin.py'
sa='workers/rollout/sglang_rollout/sglang_rollout.py'
wk='workers/fsdp_workers.py'
tr='trainer/ppo/ray_trainer.py'
overlay(w/'cwsite/sglang',base/'sglang',[sg,mx])
overlay(j/'work/CW-GRPO/verl',base/'verl',[sa,wk,tr])
shutil.copyfile(out.parent/'code/waudit.py',base/'waudit.py')
src=base/'verl'/sa
pairs=json.loads((out/'SAMPLER.json').read_bytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(src)==pairs['before']
subprocess.run(['patch','-s','--batch',str(src),str(out/'sampler.patch')],check=True)
assert digest(src)==pairs['after']
insert('sglang/'+sg,'        self.draft_worker = DraftWorkerClass(**draft_worker_kwargs)','        from wfix import save_draft\n        save_draft(self)')
insert('sglang/'+mx,'            self.memory_saver_adapter.resume(GPU_MEMORY_TYPE_WEIGHTS)','            from wfix import restore_draft\n            restore_draft(self)')
insert('sglang/'+mx,'            self.memory_saver_adapter.resume(GPU_MEMORY_TYPE_KV_CACHE)','            from wfix import check_draft\n            check_draft(self,"after_sync")')
insert('sglang/'+mx,'            worker = self.draft_worker or self.tp_worker\n        success, message = worker.update_weights_from_tensor(recv_req)','        self._probe_updates=getattr(self,"_probe_updates",0)+1')
insert('verl/'+wk,'        log_gpu_memory_usage("Before offload_fsdp_model_to_cpu", logger=logger)\n        if self._is_offload_param:\n            offload_fsdp_model_to_cpu(self.actor_module_fsdp)\n        log_gpu_memory_usage("After offload_fsdp_model_to_cpu", logger=logger)\n\n        set_expandable_segments(False)','        from waudit import actor_names\n        actor_names(self,params)')
shutil.copyfile(out.parent/'code/wfix.py',base/'wfix.py')
shutil.copyfile(out/'private/weight_audit1/disk.json',base/'disk.json')
