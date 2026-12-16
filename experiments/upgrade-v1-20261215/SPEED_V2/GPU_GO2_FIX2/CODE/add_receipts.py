from pathlib import Path
import difflib
diff=[]
def edit(file,old,new):
    p=Path(file)
    original=p.read_text()
    assert original.count(old)==1,(p,old)
    assert not p.is_symlink()
    changed=original.replace(old,new,1)
    if p.suffix==".py":
        compile(changed,str(p),"exec")
    p.write_text(changed)
    diff.extend(difflib.unified_diff(original.splitlines(True),changed.splitlines(True),"a/"+file,"b/"+file))
edit("code/go2_measure.py",'    total=int(mask.sum())\n    if "sampled_rollout_audit"',"""    from position_audit import verify
    position=verify(data)
    total=int(mask.sum())
    if "sampled_rollout_audit" """.replace(' " \n',' "\n').rstrip())
edit("code/go2_measure.py",'"calls":calls,"at_generation_cap":cap,"trajectories":trajectories})','"calls":calls,"at_generation_cap":cap,"trajectories":trajectories,"position":position})')
edit("work/CW-GRPO/verl/trainer/ppo/ray_trainer.py","                                check(batch, self.tokenizer, self.global_steps)","""                                check(batch, self.tokenizer, self.global_steps)
                                if os.environ.get("GO2_GATE_ONLY") == "1":
                                    print("CW_POSPAD_PREFLIGHT_PASS_NO_UPDATE", flush=True)
                                    return""")
edit("work/verl-agent/verl/trainer/ppo/ray_trainer.py",'''                        batch = batch.union(old_log_prob)

                        if "rollout_log_probs" in batch.batch.keys():''','''                        batch = batch.union(old_log_prob)
                        from go2_measure import masked_stats, jappend
                        sampled_mask = batch.batch["response_mask"].bool()
                        policy_delta = masked_stats(
                            (batch.batch["rollout_log_probs"][sampled_mask].double()
                            - batch.batch["old_log_probs"][sampled_mask].double()).abs()
                        )
                        jappend("delta-pre-update.jsonl", {"step": int(self.global_steps), **policy_delta})

                        if "rollout_log_probs" in batch.batch.keys():''')
edit("code/configure.py","if mode==\"CW-GRPO\":\n    updates[","""if os.environ.get("GO2_GATE_ONLY") == "1":
    updates["+"+ray_prefix+".runtime_env.env_vars.GO2_GATE_ONLY"] = json.dumps("1")
if mode=="CW-GRPO":
    updates[""")
edit("code/resume.py",'def measure(name,engine,mode,size,pair,baseline,budget=75*60):','def measure(name,engine,mode,size,pair,baseline,budget=75*60,gate_only=False):')
edit("code/resume.py",'    previous=sorted((ROOT/"cases"/name).glob("attempt-*"))','''    directory=ROOT/"cases"
    if gate_only:
        directory=directory/"gate"
    previous=sorted((directory/name).glob("attempt-*"))''')
edit("code/resume.py",'        dest=ROOT/"cases"/name/f"attempt-{attempt}"','        dest=directory/name/f"attempt-{attempt}"')
edit("code/resume.py",'        env=dict(os.environ)\n        if stage==3','''        env=dict(os.environ)
        if gate_only:
            env["GO2_GATE_ONLY"]="1"
        if stage==3''')
edit("code/resume.py",'        status="completed" if code==0 and enough', '''        if gate_only:
            enough="CW_POSPAD_PREFLIGHT_PASS_NO_UPDATE" in text
        status="completed" if code==0 and enough''')
edit("code/resume.py",'''        if status=="algorithm_or_numeric":''','''        if status in ("algorithm_or_numeric","unclassified"):''')
edit("code/resume.py",'''        if status=="memory_environment" and stage<3:''','''        if status=="completed":
            return True
        if status=="memory_environment" and stage<3:''')
edit("code/resume.py",'if previous_status["status"]=="completed":\n            return','if previous_status["status"]=="completed":\n            return True')
edit("code/resume.py",'(?:loss|grad|logprob|advantage)',r'GO2_NUMERIC_STOP|(?:loss|grad|logprob|advantage)')
edit("code/resume.py",'''            baseline=gpu_memory()
            for name''','''            baseline=gpu_memory()
            if not measure("CW-GRPO-base-4B","cw","speed","4B","four",baseline,gate_only=True):
                raise RuntimeError("CW POSPAD pre-update gate did not finish")
            for name''')
Path('proof/AUDIT.patch').write_text(''.join(diff))
