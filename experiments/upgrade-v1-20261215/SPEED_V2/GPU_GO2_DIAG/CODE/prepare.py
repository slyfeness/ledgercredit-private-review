from pathlib import Path
import os,difflib
here=Path.cwd()
log=[]
def amend(path,edits):
    s=(Path(os.environ['f'])/path).read_text()
    t=s
    for a,b in edits:
        assert t.count(a)==1,(path,a)
        t=t.replace(a,b)
    compile(t,str(path),'exec')
    path.write_text(t)
    log.extend(difflib.unified_diff(s.splitlines(True),t.splitlines(True),'a/'+str(path),'b/'+str(path)))
v=Path('work/CW-GRPO/verl')
amend(v/'trainer/ppo/ray_trainer.py',[('                is_last_step = self.global_steps >= self.total_training_steps',
'''                from infer_diag import inference_only
                return inference_only(self, gen_batch_output)
                is_last_step = self.global_steps >= self.total_training_steps''')])
amend(v/'workers/rollout/sglang_rollout/sglang_rollout.py',[
('            if "CW-GRPO-base-4B/" in os.environ.get("GO2_CASE",""):','            if os.environ.get("GO2_CASE"):'),
('109229559][dist.get_rank()]','109229559][dist.get_rank() + (2 if "/A23" in os.environ["GO2_CASE"] else 0)]')])
amend(v/'workers/fsdp_workers.py',[('                output, entropys = self.actor.compute_log_prob(data=data, calculate_entropy=True)',
'''                from infer_diag import install_probes
                install_probes(self.actor.actor_module)
                output, entropys = self.actor.compute_log_prob(data=data, calculate_entropy=True)''')])
Path('proof/DIAGNOSTIC.patch').write_text(''.join(log))
