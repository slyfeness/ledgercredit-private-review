"""Stage additive monitoring for EG only. Output columns never replace old_log_probs."""
import os,sys,difflib,shutil
from pathlib import Path
root=Path.cwd()
q=Path(os.environ["Q"])
t=Path(os.environ["T"])
common='work/CW-GRPO/verl/'
targets={}
def change(name,src,dst):
    text=targets.get(name,(root/name).read_text())
    assert text.count(src)==1,(name,src,text.count(src))
    targets[name]=text.replace(src,dst)
trainer=common+'trainer/ppo/ray_trainer.py'
actor=common+'workers/actor/dp_actor.py'
worker=common+'workers/fsdp_workers.py'
change(trainer,'                            old_log_prob = self.actor_rollout_wg.compute_log_prob(batch)','''                            if self.config.algorithm.adv_estimator == "eg-grpo":
                                from eg_sampling_shadow import attach_turns
                                attach_turns(batch, self.config)
                            old_log_prob = self.actor_rollout_wg.compute_log_prob(batch)''')
change(actor,'        select_keys = ["responses", "input_ids", "attention_mask", "position_ids"]','''        select_keys = ["responses", "input_ids", "attention_mask", "position_ids"]
        self.eg_shadow_rows = []
        if "eg_check_turn" in data.batch.keys():
            assert micro_batch_size == 1 and not use_dynamic_bsz and self.use_remove_padding
            select_keys.append("eg_check_turn")''')
change(actor,'''            with torch.no_grad():
                entropy, log_probs = self._forward_micro_batch(''','''            from contextlib import nullcontext
            observer = nullcontext()
            if "eg_check_turn" in model_inputs:
                from eg_sampling_shadow import observe
                observer = observe(model_inputs, self.eg_shadow_rows)
            with torch.no_grad(), observer:
                entropy, log_probs = self._forward_micro_batch(''')
change(worker,'''            output = DataProto.from_dict(
                tensors={"old_log_probs": output, "entropys": entropys},''','''            fields = {"old_log_probs": output, "entropys": entropys}
            if "eg_check_turn" in data.batch.keys():
                fields["eg_check_logp"] = torch.cat(self.actor.eg_shadow_rows)
                self.actor.eg_shadow_rows = []
            output = DataProto.from_dict(
                tensors=fields,''')
change('code/head_adapter.py','        logits.div_(temp)','''        if not torch.is_grad_enabled() and os.environ.get("GO2_MODE") == "EG-GRPO":
            from eg_sampling_shadow import observe_logits
            observe_logits(logits,y)
        logits.div_(temp)''')
change('code/gate.py','def diagnostics(batch, audit, tokenizer):','def diagnostics(batch, audit, tokenizer, right=None):')
change('code/gate.py',"    right=data['old_log_probs']","    if right is None:right=data['old_log_probs']")
change('code/go2_measure.py','    jappend("metrics.jsonl",dict(step=int(step),epoch=time.time(),timings={k:float(v) for k,v in timings.items()},','''    extra={}
    if os.environ.get("GO2_MODE")=="EG-GRPO":
        gate=json.loads((Path(os.environ["GO2_CASE"])/f"delta-{step}.json").read_text())
        extra=dict(raw_logprob=stats,comparison=gate['comparison'])
        stats=gate['eg_comparison']['all']['aligned']
    jappend("metrics.jsonl",dict(step=int(step),epoch=time.time(),timings={k:float(v) for k,v in timings.items()},**extra,''')
change('code/gate.py',"    report['step']=int(step)",'''    report['step']=int(step)
    if os.environ.get("GO2_MODE")=="EG-GRPO":
        if 'eg_check_turn' not in batch.batch.keys():
            raise RuntimeError("EG audit missing request boundaries")
        from eg_sampling_shadow import check_values
        before=report
        report=diagnostics(batch,audit,tokenizer,right=batch.batch['eg_check_logp'])
        report['step']=int(step)
        report['raw_diagnostics']=before
        check_values(batch,report)''')
patch=[]
for name,after in targets.items():
    before=(root/name).read_text()
    compile(after,name,'exec')
    patch+=list(difflib.unified_diff(before.splitlines(True),after.splitlines(True),'a/'+name,'b/'+name))
    if name==trainer:
        probe=(q/name).read_text()
        cut='                            old_log_prob = self.actor_rollout_wg.compute_log_prob(batch)'
        assert probe.count(cut)==1
        after=probe.replace(cut,after[after.index('                            if self.config.algorithm.adv_estimator == "eg-grpo":\n                                from eg_sampling_shadow'):after.index(cut)]+cut)
    assert (q/name).is_symlink() or name==trainer
    if (q/name).is_symlink():(q/name).unlink()
    (q/name).write_text(after)
    compile(after,name,'exec')
shutil.copy2(root/'staging/master_plan_v1/code/eg_sampling_shadow.py',q/'code/eg_sampling_shadow.py')
(t/'EG_AUDIT.patch').write_text(''.join(patch))
print('staged',len(targets))
