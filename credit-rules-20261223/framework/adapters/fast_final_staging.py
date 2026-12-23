"""Install FAST_FINAL opt-in arms, instrumentation and audited exports."""
import difflib
from pathlib import Path
changes = {}
def edit(file, old, new):
    path = Path(file)
    before = changes.get(file, (path.read_text(), None))[0]
    current = changes[file][1] if file in changes else before
    assert current.count(old) == 1, (file, old[:90], current.count(old))
    changes[file] = (before, current.replace(old, new))

config = "code/configure.py"
edit(config, 'wire=mode!="speed"', '''fast_final = os.environ.get("GO2_FAST_FINAL") == "1"
wire=mode!="speed" and not fast_final''')
edit(config, '"trainer.n_gpus_per_node":worker_count, "trainer.total_training_steps":"1" if wire else "2",',
     '"trainer.n_gpus_per_node":worker_count, "trainer.total_training_steps":"1" if wire else "2",')
edit(config,'if os.environ.get("GO2_FAST_PROFILE"):\n', '''if fast_final:
    for key in ("GO2_FAST_FINAL","GO2_FAST_EXPORT","GO2_FAST_OFFLOAD"):
        updates["+"+ray_prefix+".runtime_env.env_vars."+key]=json.dumps(os.environ.get(key,""))
    offload = os.environ.get("GO2_FAST_OFFLOAD","baseline")
    if offload != "baseline":
        assert offload in ("none","optimizer")
        updates["actor_rollout_ref.actor.fsdp_config.param_offload"]="false"
        updates["actor_rollout_ref.actor.fsdp_config.optimizer_offload"]=str(offload=="optimizer").lower()
        updates["actor_rollout_ref.ref.fsdp_config.param_offload"]="false"
if os.environ.get("GO2_FAST_PROFILE"):
''')
edit(config, '    if os.environ.get("GO2_FAST_TP"):', '''    if fast_final and gi and os.environ.get("GO2_FAST_MTP")=="1":
        updates["+actor_rollout_ref.rollout.engine_kwargs.vllm.speculative_config"]='{"method":"mtp","num_speculative_tokens":2}'
        updates["actor_rollout_ref.rollout.disable_log_stats"]="false"
    if os.environ.get("GO2_FAST_TP"):''')
resume = "code/resume.py"
edit(resume, 'enough=(dest/"DUMP_DONE.json").exists() if mode!="speed" else (',
     'enough=(dest/"DUMP_DONE.json").exists() if mode!="speed" and os.environ.get("GO2_FAST_FINAL")!="1" else (')
edit(resume, 'r"Insufficient.*cache|resource exhausted|KV cache.*(?:no|cannot)",text,re.I):',
     'r"Insufficient.*cache|resource exhausted|KV cache.*(?:no|cannot)|No available memory for the cache blocks|'
     'maximum model length.*KV cache|free memory on device.*desired GPU memory",text,re.I):')
edit(resume, 'r"Connection refused|Bus error|No space left on device|timed out",text,re.I):',
     'r"Connection refused|Bus error|No space left on device|timed out|MTP_PRECONDITION_UNAVAILABLE",text,re.I):')

cw = "work/CW-GRPO/verl/trainer/ppo/ray_trainer.py"
edit(cw, '                            from verl.trainer.ppo.eg_recipe import reward\n                            reward_tensor,',
     '''                            if os.environ.get("GO2_FAST_FINAL") == "1":
                                from fast_final_hooks import eg_placeholder
                                eg_placeholder(batch, compute_reward(batch, self.reward_fn)[0])
                            from verl.trainer.ppo.eg_recipe import reward
                            reward_tensor,''')
edit(cw, '                            observe_judge()\n',
     '''                            observe_judge()
                            if os.environ.get("GO2_FAST_FINAL") == "1":
                                from fast_final_hooks import set_judge_step
                                set_judge_step(self.global_steps)
''')
edit(cw, '''                    from go2_measure import wire
                    if wire(batch, self.config, timing_raw, self.global_steps, self.tokenizer):
                        return''',
     '''                    if os.environ.get("GO2_FAST_FINAL") == "1":
                        from fast_final_hooks import capture_first_batch
                        with marked_timer("export_probe", timing_raw, color="yellow"):
                            capture_first_batch(batch, self.config, self.global_steps, self.tokenizer)
                    else:
                        from go2_measure import wire
                        if wire(batch, self.config, timing_raw, self.global_steps, self.tokenizer):
                            return''')
edit("code/go2_measure.py", '    if os.environ.get("GO2_FAST_MTP")=="1":\n        from fast_mtp_snapshot import capture',
     '    if os.environ.get("GO2_FAST_MTP")=="1" and os.environ.get("GO2_FAST_FINAL")!="1":\n        from fast_mtp_snapshot import capture')

wire = "code/wire_hook.py"
edit(wire, '    create=api.create\n    def call(*a,**kw):\n        try:', '''    create=api.create
    def call(*a,**kw):
        import time
        start=time.time()
        try:''')
edit(wire, '{"request_exception_type":type(exc).__name__,"status_code":getattr(exc,"status_code",None)}',
     '{"request_exception_type":type(exc).__name__,"status_code":getattr(exc,"status_code",None),"start":start,"seconds":time.time()-start}')
edit(wire, '{"response":ans.model_dump(mode="json")}', '{"response":ans.model_dump(mode="json"),"start":start,"seconds":time.time()-start}')
edit(wire, 'item={"reward_batch_row":row,"round_index":round_idx,',
     '''item={"reward_batch_row":row,"round_index":round_idx,
                          "step":int(os.environ.get("GO2_WIRE_JUDGE_STEP","0")),''')
edit(wire,'    def get_estimator(key):\n','    def get_estimator(key):\n')
edit(wire,'            write_json(outdir()/"cw-advantage-input.json",{k:jsonable(kw[k]) for k in keys if k in kw})',
     '''            if int(os.environ.get("GO2_WIRE_JUDGE_STEP","0")) <= 1:
                write_json(outdir()/"cw-advantage-input.json",{k:jsonable(kw[k]) for k in keys if k in kw})''')
edit(wire, '    groups={}\n    for i in range(n):', '''    groups={}
    eg_rows = m.get("eg_annotation")
    if eg_rows is not None:
        from verl.trainer.ppo.eg_recipe import score
        eg_values = score(eg_rows)
    for i in range(n):''')
edit(wire, '        key=row["traj_uid"] or str(i)', '''        if eg_rows is not None:
            row["eg_evidence_provider"]="PLACEHOLDER"
            row["eg_annotation"]=jsonable(eg_rows[i])
            row["eg_step_scores"]=jsonable(eg_values[i])
        key=row["traj_uid"] or str(i)''')

# Record public vLLM engine counters without changing decoding or sampling.
gi = "work/verl-agent/verl/workers/rollout/vllm_rollout/vllm_rollout_spmd.py"
edit(gi, '            # TODO(sgm): disable logprob when recompute_log_prob is enable',
     '''            if __import__("os").environ.get("GO2_FAST_MTP")=="1":
                from fast_final_hooks import record_vllm_speculative_metrics
                record_vllm_speculative_metrics(self.inference_engine)

            # TODO(sgm): disable logprob when recompute_log_prob is enable''')

patch = []
for file,(before,after) in changes.items():
    compile(after,file,"exec")
    patch.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True), "a/"+file,"b/"+file))
for file,(_,after) in changes.items():
    Path(file).write_text(after)
Path("proof/FAST_FINAL_RUNTIME.patch").write_text("".join(patch))
