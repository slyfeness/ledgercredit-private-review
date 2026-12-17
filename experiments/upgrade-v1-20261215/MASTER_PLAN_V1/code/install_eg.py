"""Apply only the EG branch and temporary service routing. Run from the experiment root."""
from pathlib import Path
from difflib import unified_diff
from shutil import copyfile
import ast
import os
root = Path(os.environ["j"])
work = root/"staging/master_plan_v1"
src = work/"code"
changes={}
def replace(name, a, b):
    path=root/name
    assert path.is_file() and not path.is_symlink()
    x=changes.get(path,path.read_text())
    assert x.count(a)==1,(path,a)
    changes[path]=x.replace(a,b)

trainer='work/CW-GRPO/verl/trainer/ppo/ray_trainer.py'
replace(trainer, '''                    # Balance the number of valid tokens across DP ranks.''',
'''                    if self.config.algorithm.adv_estimator == "eg-grpo":
                        from eg_outcome import adjudicate
                        with marked_timer("eg_outcome_judge", timing_raw, color="yellow"):
                            batch = adjudicate(batch, self.tokenizer, self.global_steps, self.actor_rollout_wg.world_size)
                    # Balance the number of valid tokens across DP ranks.''')
replace(trainer,'''                            if os.environ.get("GO2_FAST_FINAL") == "1":
                                from fast_final_hooks import eg_placeholder
                                eg_placeholder(batch, compute_reward(batch, self.reward_fn)[0])
''','')
replace('code/fast_final_hooks.py','Generate deliberately synthetic support, with native EM kept intact.','Generate only synthetic support. Outcome comes from the local Appendix F judge.')
replace('code/resume.py','        if mode=="CW-GRPO":\n            env.update(CW_JUDGE_URL=', '        if mode in ("CW-GRPO","EG-GRPO"):\n            env.update(CW_JUDGE_URL=')
replace('code/configure.py','    if mode=="CW-GRPO":\n        assert os.environ', '    if mode in ("CW-GRPO","EG-GRPO"):\n        assert os.environ')
replace('code/configure.py','\nif mode=="CW-GRPO":\n    updates["+','\nif mode in ("CW-GRPO","EG-GRPO"):\n    updates["+')
replace(trainer,'from verl.trainer.ppo.eg_recipe import apply','from eg_edges import apply_edge as apply')
replace(trainer,'from verl.trainer.ppo.eg_recipe import reward','from eg_edges import apply_reward as reward')
replace('code/wire_hook.py','from verl.trainer.ppo.eg_recipe import score','from eg_edges import evaluate as score')
replace('code/wire_hook.py','            row["eg_evidence_provider"]="PLACEHOLDER"','''            row.pop("em_score",None)
            row["eg_evidence_provider"]="PLACEHOLDER"''')
replace('code/go2_measure.py','    if "sampled_inference_log_probs" in data.keys():','''    if "eg_annotation" in meta:
        mask=data["eg_sampling_mask"].bool()
    if "sampled_inference_log_probs" in data.keys():''')
replace(trainer,'        from eg_edges import apply_edge as apply','''        data.batch["eg_sampling_mask"]=data.batch["response_mask"].clone()
        from eg_edges import apply_edge as apply''')
rollout='work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py'
replace(rollout,'''                {"request_id": req.request_id, **req.qwen_audit_record} for req in sorted_output_req_list''','''                {"request_id": req.request_id, **req.qwen_audit_record,
                 **({"tool_fault":__import__("eg_edges").failure(req.metrics)} if os.environ.get("GO2_MODE")=="EG-GRPO" else {})}
                for req in sorted_output_req_list''')
actor='work/CW-GRPO/verl/workers/actor/dp_actor.py'
replace(actor,'''                self.actor_optimizer.zero_grad()

                for micro_batch in micro_batches:''','''                self.actor_optimizer.zero_grad()
                if os.environ.get("GO2_MODE")=="EG-GRPO":
                    from eg_edges import local_scale
                    assert self.config.ppo_micro_batch_size_per_gpu==1 and not self.config.use_dynamic_bsz
                    eg_scale=local_scale(mini_batch.batch["response_mask"],get_device_id())
                    if not eg_scale:
                        continue

                for micro_batch in micro_batches:''')
replace(actor,'''                    policy_loss_fn = get_policy_loss_fn(loss_mode)''','''                    policy_loss_fn = get_policy_loss_fn(loss_mode)
                    if os.environ.get("GO2_MODE")=="EG-GRPO":
                        assert loss_mode=="eg-grpo" and not self.config.use_kl_loss and entropy_coeff==0
                        loss_scale_factor=eg_scale
                        if not response_mask.any():
                            def policy_loss_fn(**kw):
                                return kw["log_prob"].sum()*0, {"actor/pg_clipfrac":0.}''')
for name in ('eg_outcome.py','eg_edges.py','fig6.txt'):
    path=root/'code'/name
    assert not path.exists()
    changes[path]=(src/name).read_text()
patch=[]
for path,txt in changes.items():
    if path.suffix=='.py': ast.parse(txt)
    if path.name=='fig6.txt': continue
    rel=str(path.relative_to(root))
    old=path.read_text().splitlines(True) if path.exists() else []
    patch.extend(unified_diff(old,txt.splitlines(True),'a/'+rel if path.exists() else '/dev/null','b/'+rel))
(work/'EG_OUTCOME.patch').write_text(''.join(patch))
if "--install" not in __import__('sys').argv:
    print("staged only")
    raise SystemExit()
for path,txt in changes.items():
    tmp=path.with_suffix('.eg-prepare')
    with tmp.open('x') as f: f.write(txt)
    tmp.replace(path)
print("EG glue files",len(changes))
