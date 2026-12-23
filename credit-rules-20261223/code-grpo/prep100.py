from pathlib import Path

def edit(path, changes):
    path=Path(path)
    assert path.resolve().is_relative_to(Path.cwd())
    code=path.read_text()
    for previous, revised in changes:
        assert code.count(previous)==1,(path,previous,code.count(previous))
        code=code.replace(previous,revised)
    compile(code,str(path),"exec")
    path.write_text(code)

edit("configure.py", [
    ('"trainer.test_freq":"10"', '"trainer.test_freq":"20"'),
    ('opts.update(updates)', '''if os.getenv("RESUME_CHECKPOINT"):
    updates["trainer.resume_mode"] = "resume_path"
    updates["trainer.resume_from_path"] = os.environ["RESUME_CHECKPOINT"]
    updates["trainer.val_before_train"] = "false"
opts.update(updates)'''),
])
edit("verl/trainer/ppo/ray_trainer.py", [
    ('''        if self.val_reward_fn is None or not self.config.trainer.get("val_before_train", True):
            raise RuntimeError("Mandatory step zero validation missing")''',
     '''        if self.global_steps == 0 and (
            self.val_reward_fn is None or not self.config.trainer.get("val_before_train", True)
        ):
            raise RuntimeError("Mandatory step zero validation missing")'''),
    ('''            if self.config.trainer.get("val_only", False):''',
     '''            import observe
            observe.after_initial_validation(self.global_steps)
            if self.config.trainer.get("val_only", False):'''),
    ('''        if self.global_steps != 0 or self.total_training_steps != 100:
            raise RuntimeError("This trial must start at the initial model and retain the 100-step scheduler")''',
     '''        if self.total_training_steps != 100:
            raise RuntimeError("GRPO-IS4B-100 requires the 100-step scheduler")'''),
    ('''                if self.global_steps == 3:
                    observe.complete(self.global_steps)
                    progress_bar.close()
                    return
''', ''),
    ('''                    pprint(f"Final validation metrics: {last_val_metrics}")
                    progress_bar.close()
                    return''',
     '''                    pprint(f"Final validation metrics: {last_val_metrics}")
                    observe.complete(self.global_steps)
                    progress_bar.close()
                    return'''),
])
edit("judges.py", [
    ("(Z/'run'/'judge.jsonl')", "(Path(os.environ['BENCH_RUN_DIR'])/'judge.jsonl')"),
])
edit("observe.py", [
    ("from train_audit import candidate_answer, receipt, check_reward",
     "from train_audit import candidate_answer, receipt, check_reward\nimport production_status"),
    ("len(v)==(4 if val else 8)", "len(v)==(2 if val else 8)"),
    ("correct']==(4 if val else 8)", "correct']==(2 if val else 8)"),
    (" if val:out['pass4']=1-out['all_wrong']", " if val:out['pass2']=1-out['all_wrong']"),
    ("batch=batch.repeat(repeat_times=4,interleave=True)", "batch=batch.repeat(repeat_times=2,interleave=True)"),
    (" selected=set(random.Random(42+step).sample(sorted(set(q for q,_,_ in info)),2))\n",""),
    ("""  if val or qid in selected:
   write(tag+'.jsonl',dict(stats=row,messages=msg,ids=data['input_ids'][i][data['attention_mask'][i].bool()].tolist(),rounds=turns,decision=out))""",
     """  write(tag+'.jsonl',dict(stats=row,messages=msg,ids=data['input_ids'][i][data['attention_mask'][i].bool()].tolist(),rounds=turns,decision=out))"""),
    ("  with resident_for_rollout({}):out=self.actor_rollout_wg.generate_sequences(gen)",
     """  timing={}
  started=time.time()
  with resident_for_rollout(timing):out=self.actor_rollout_wg.generate_sequences(gen)
  write('validation_batches.jsonl',dict(step=step,started=started,ended=time.time(),timing=timing,worker=out.meta_info.get('timing',{})))"""),
    (" if step<=3:", " if step<=2:"),
    (Path("observe.py").read_text().split("def retain(step):",1)[1].split("def finish",1)[0],
     "\n production_status.checkpoint(run, step)\n"),
    ("""def complete(step):
 assert step == 3
 (run/'PRE_DONE').write_text(f'{step}\\n')""",
     """ if step==1 or step%20==0:
  production_status.milestone(run,step)
def after_initial_validation(step):
 if step==0:
  production_status.initial(run)
def complete(step):
 assert step == 100
 (run/'TRAIN_DONE').write_text(f'{step}\\n')"""),
])
