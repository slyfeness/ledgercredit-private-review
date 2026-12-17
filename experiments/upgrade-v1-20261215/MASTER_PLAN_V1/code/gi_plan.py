from pathlib import Path
import textwrap,ast,difflib,shutil
from textwrap import indent
home=Path.cwd()
root=home/"work/CW-GRPO/verl"
stage=home/"staging/master_plan_v1"
code=stage/"code"
patch={}
def change(f,old,new):
 a=patch.get(f,f.read_text())
 assert a.count(old)==1,(f.name,old[:60],a.count(old))
 patch[f]=a.replace(old,new)
def wrap(f,start,end,expr,insert):
 a=patch.get(f,f.read_text())
 i=a.index(start)
 j=a.index(end,i)
 level=len(start)-len(start.lstrip())
 new=indent("if "+expr+":\n"+indent(insert.strip()+"\n","    ")+"else:\n"," "*level)+indent(a[i:j],"    ")
 change(f,a[i:j],new)
flag='__import__("os").environ.get("GO2_MODE")=="GiGPO"'
sg=root/"workers/rollout/sglang_rollout/sglang_rollout.py"
change(sg,"        request_sampling_params.update(kwargs)\n\n        if self._tp_rank == 0:",'''        request_sampling_params.update(kwargs)
        if os.environ.get("GO2_MODE")=="GiGPO":
            from master_stops import dual_stop
            request_sampling_params.update(stop_token_ids=dual_stop(self.processing_class,request_sampling_params),
                                           max_new_tokens=self.config.response_length,n=1)

        if self._tp_rank == 0:''')
change(sg,'''        attention_mask = torch.cat((attention_mask, response_attention_mask), dim=-1)
''','''        if os.environ.get("GO2_MODE")=="GiGPO":
            from gi_adapter import generate_fields
            native,lengths,sample_mask=generate_fields(output,response,rollout_log_probs)
            response_attention_mask=sample_mask.to(attention_mask.dtype)
            rollout_log_probs.masked_fill_(~sample_mask,0.)
        attention_mask = torch.cat((attention_mask, response_attention_mask), dim=-1)
''')
change(sg,'''            batch["rollout_log_probs"] = rollout_log_probs

        return DataProto(batch=batch, non_tensor_batch=non_tensor_batch)''','''            batch["rollout_log_probs"] = rollout_log_probs
        if os.environ.get("GO2_MODE")=="GiGPO":
            batch["native_sample_lengths"]=lengths
            batch["native_sample_ids"]=native
        return DataProto(batch=batch, non_tensor_batch=non_tensor_batch)''')
r=root/"trainer/ppo/ray_trainer.py"
change(r,'                        if not self.async_rollout_mode:\n                            gen_batch_output = self.actor_rollout_wg.generate_sequences(gen_batch_output)', '''                        if os.environ.get("GO2_MODE")=="GiGPO":
                            from gi_adapter import run_env
                            gen_batch_output=run_env(self,gen_batch)
                            gen_batch_output.meta_info["timing"]={}
                        elif not self.async_rollout_mode:
                            gen_batch_output = self.actor_rollout_wg.generate_sequences(gen_batch_output)''')
wrap(r,'                    batch = batch.repeat(repeat_times=self.config.actor_rollout_ref.rollout.n, interleave=True)\n                    batch = batch.union(gen_batch_output)','                    if "response_mask" not in batch.batch.keys():',flag,'batch=gen_batch_output')
change(r,'                        if self.config.algorithm.adv_estimator == "eg-grpo":','''                        if os.environ.get("GO2_MODE")=="GiGPO":
                            from gi_adapter import episode_scores
                            reward_tensor,reward_extra_infos_dict=episode_scores(batch,self.tokenizer),{}
                        elif self.config.algorithm.adv_estimator == "eg-grpo":''')
change(r,'                            if "sampled_inference_log_probs" in batch.batch.keys():','''                            if os.environ.get("GO2_MODE")=="GiGPO":
                                from gi_adapter import check
                                check(batch,self.global_steps)
                            if "sampled_inference_log_probs" in batch.batch.keys():''')
wrap(r,'                        batch = compute_advantage(\n                            batch,','                    if os.environ.get("GO2_FAST_FINAL") == "1":',flag,'''from gi_adapter import estimate
batch,gi_metrics=estimate(batch,self.config)
metrics.update(gi_metrics)''')
a=root/"workers/actor/dp_actor.py"
change(a,"                for micro_batch in micro_batches:\n",'''                if os.environ.get("GO2_MODE")=="GiGPO":
                    from gi_adapter import weights,log_accumulation
                    assert not self.config.use_dynamic_bsz and self.config.ppo_micro_batch_size_per_gpu==1
                    row_scales=weights(mini_batch.batch["response_mask"],self.config.ppo_mini_batch_size)
                    log_accumulation(mini_batch.batch["response_mask"],self.config.ppo_mini_batch_size,batch_idx,row_scales)
                for row_idx,micro_batch in enumerate(micro_batches):
''')
wrap(a,'                    if hasattr(self.config, "use_rollout_log_probs")','                    if self.config.use_dynamic_bsz:\n                        # relative to the dynamic bsz',flag,'''from gi_loss import terms
old_log_prob=model_inputs["old_log_probs"]
loss_scale_factor=row_scales[row_idx]
policy_loss,pg_loss,gi_metrics=terms(log_prob,old_log_prob,advantages,response_mask,model_inputs["ref_log_prob"],self.config,entropy)
micro_batch_metrics.update(gi_metrics)''')

# The two engine versions balance different workload functions. Preserve verl-agent's row order.
change(r,'        global_seqlen_lst = calculate_workload(global_seqlen_lst)', '''        if __import__("os").environ.get("GO2_MODE")=="GiGPO":
            from gi_adapter import balance
            return balance(self,batch,metrics,logging_prefix)
        global_seqlen_lst = calculate_workload(global_seqlen_lst)''')
change(r,'                gen_batch = self._get_gen_batch(batch)\n','''                source_for_env=batch.non_tensor_batch.get("data_source")
                gen_batch = self._get_gen_batch(batch)
                if os.environ.get("GO2_MODE")=="GiGPO":
                    gen_batch.non_tensor_batch["data_source"]=source_for_env
''')
# Keep 16 task inputs and separately validate the 512 step-row mini. Never alter the data sampler.
u=root/'utils/config.py'
change(u,'    actor_config.validate(n_gpus, config.data.train_batch_size, config.actor_rollout_ref.model)', '''    if __import__("os").environ.get("GO2_MODE")=="GiGPO":
        assert config.algorithm.rollout_mode=="gigpo_env" and config.algorithm.adv_estimator=="gigpo"
        assert config.data.train_batch_size==16 and config.env.rollout.n==8 and config.env.max_steps==4
        assert n_gpus==4 and actor_config.ppo_mini_batch_size==512
        actor_config.validate(n_gpus, config.data.train_batch_size*config.env.rollout.n*config.env.max_steps, config.actor_rollout_ref.model)
    else:
        actor_config.validate(n_gpus, config.data.train_batch_size, config.actor_rollout_ref.model)''')
cfg=home/'code/configure.py'
change(cfg,'f"{name}.argv"','("GRPO.argv" if mode=="GiGPO" else f"{name}.argv")')
change(cfg,'opts.update(updates)\n','''opts.update(updates)
if mode=="GiGPO":
    from gi_config import modify
    modify(opts,root,partition,work)
''')
sh=home/'code/run_case.sh'
change(sh,'export WIRE_ATTEMPT=', '''if [[ "$GO2_MODE" == GiGPO ]]; then
    export PYTHONPATH="$GO2_ROOT/code:$GO2_ROOT/work/CW-GRPO:$w/gigym:$GO2_ROOT/work/verl-agent:$PYTHONPATH"
    export PYTHONDONTWRITEBYTECODE=1
fi
export WIRE_ATTEMPT=''')
roll=home/"work/verl-agent/agent_system/multi_turn_rollout/rollout_loop.py"
change(roll,'            next_obs, rewards, dones, infos = envs.step(text_actions)\n','''            next_obs, rewards, dones, infos = envs.step(text_actions)
            if __import__("os").environ.get("GO2_MODE")=="GiGPO":
                batch.non_tensor_batch["wire_obs"]=np.array(obs["text"],dtype=object)
                batch.non_tensor_batch["wire_action"]=np.array(text_actions,dtype=object)
                batch.non_tensor_batch["wire_round"]=np.array([_step+1]*batch_size,dtype=object)
                batch.non_tensor_batch["wire_next_obs"]=np.array(next_obs["text"],dtype=object)
                batch.non_tensor_batch["wire_qid"]=np.array([it["id"] for it in gen_batch.non_tensor_batch["metadata"]],dtype=object)
''')
adapter=(code/'gi_adapter.py').read_text()+'\n'+(code/'gi_extension.py').read_text()+'\n'+(code/'gi_order.py').read_text()
adapter=adapter.replace("cfg.actor_rollout_ref.actor.invalid_action_penalty_coef","cfg.env.invalid_action_penalty_coef")
adapter=adapter.replace("    penalty=official","    from wire_hook import capture_gi\n    capture_gi(batch.non_tensor_batch)\n    penalty=official")
patch[home/'code/gi_adapter.py']=adapter
for name in ('gi_loss.py','gi_config.py'):
    patch[home/'code'/name]=(code/name).read_text()
changes=[]
for path,s in patch.items():
    if path.suffix=='.py':ast.parse(s)
    old=path.read_text() if path.exists() else ''
    rel=str(path.relative_to(home))
    changes.extend(difflib.unified_diff(old.splitlines(True),s.splitlines(True),'a/'+rel if old else '/dev/null','b/'+rel))
(stage/'GI_ENGINE.patch').write_text(''.join(changes))
if "--install" in __import__('sys').argv:
    for path,s in patch.items():
        temp=path.with_suffix('.temp-gigpo')
        with temp.open('x') as f:f.write(s)
        temp.replace(path)
print('GiGPO glue',len(patch))
