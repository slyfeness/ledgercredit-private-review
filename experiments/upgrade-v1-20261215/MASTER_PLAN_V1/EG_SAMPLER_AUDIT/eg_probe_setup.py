import os,sys,shutil,difflib
from pathlib import Path
j=Path.cwd(); q=Path(os.environ['Q']); t=Path(os.environ['T'])
def stage(path,fn):
 a=j/path;b=q/path
 src=a.read_text()
 new=fn(src)
 assert src!=new
 if b.is_symlink():b.unlink()
 if b.suffix=='.py':compile(new,str(b),'exec')
 b.write_text(new)
 (t/(b.name+'.patch')).write_text(''.join(difflib.unified_diff(src.splitlines(True),new.splitlines(True),'a/'+path,'b/'+path)))
def mirror(folder,dirs):
 dst=q/folder
 dst.mkdir(exist_ok=True,parents=True)
 for a in (j/folder).iterdir():
  b=dst/a.name
  if a.name in dirs:mirror(folder+'/'+a.name,dirs[a.name])
  elif not b.is_symlink() and not b.exists() and a.name!='__pycache__':b.symlink_to(a)
mirror('code',{})
mirror('work/CW-GRPO',{'verl':{'trainer':{'ppo':{}},'workers':{'actor':{}}}})
stage('code/run_case.sh',lambda s:s.replace('GO2_ROOT="$w/gpu-go2-fix2"','GO2_ROOT="$w/gpu-go2-fix2/staging/master_plan_v1/eg_probe_v1"'))
stage('code/configure.py',lambda s:s.replace('opts.update(updates)', '''assert mode=='EG-GRPO' and preflight
if os.environ["GO2_FAST_PROFILE"].endswith("neutral"):
    updates.update({"actor_rollout_ref.rollout.top_p":"1.0","actor_rollout_ref.rollout.top_k":"-1","+actor_rollout_ref.rollout.presence_penalty":"0.0"})
opts.update(updates)'''))
def gate(s):
 a=s.index('                    if self.config.algorithm.adv_estimator == "eg-grpo":\n                        from eg_outcome')
 b=s.index('                    # Balance the number',a)
 s=s[:a]+'''                    assert os.environ.get("GO2_GATE_ONLY")=="1" and self.config.algorithm.adv_estimator=="eg-grpo"
                    assert len(batch)==8 and "sampled_inference_log_probs" in batch.batch
'''+s[b:]
 a=s.index('                    with marked_timer("reward", timing_raw, color="yellow"):',a)
 b=s.index('                    from go2_measure import save_rollout_receipt',a)
 s=s[:a]+s[b:]
 a=s.index('                    if self.use_reference_policy:',s.index('CW_POSPAD_PREFLIGHT_PASS_NO_UPDATE'))
 s=s[:a]+'''                    raise RuntimeError("No optimizer step permitted in the EG sampling probe")
'''+s[a:]
 return s
stage('work/CW-GRPO/verl/trainer/ppo/ray_trainer.py',gate)
print('EG diagnostic only')
