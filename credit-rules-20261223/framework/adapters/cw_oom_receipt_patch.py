"""Install a failure-only receipt around the frozen loss backward call."""
from pathlib import Path
actor=Path("work/CW-GRPO/verl/workers/actor/dp_actor.py")
text=actor.read_text()
old='''        # Split to make minibatch iterator for updating the actor'''
new='''        # Split to make minibatch iterator for updating the actor'''
select='''        data = data.select(batch_keys=select_keys, non_tensor_batch_keys=non_tensor_select_keys)

        # Split to make minibatch iterator for updating the actor'''
patch='''        if "go2_batch_row" in data.batch.keys():
            select_keys.append("go2_batch_row")
''' + select
assert text.count(select)==1
text=text.replace(select,patch)
old='''                    if self.scaler is not None:
                        self.scaler.scale(loss).backward()
                    else:
                        loss.backward()'''
new='''                    try:
                        if self.scaler is not None:
                            self.scaler.scale(loss).backward()
                        else:
                            loss.backward()
                    except torch.OutOfMemoryError:
                        if os.environ.get("GO2_RMPAD_NOW")=="1":
                            from cw_oom_receipt import record
                            record(model_inputs, self)
                        raise'''
assert text.count(old)==1
text=text.replace(old,new)
compile(text,str(actor),"exec")
path=Path("work/CW-GRPO/verl/trainer/ppo/ray_trainer.py")
before=path.read_text()
old='''                            actor_output = self.actor_rollout_wg.update_actor(batch)'''
new='''                            if os.environ.get("GO2_RMPAD_NOW")=="1":
                                batch.batch["go2_batch_row"]=torch.arange(len(batch),device=batch.batch["input_ids"].device)
''' + old
assert before.count(old)==1
after=before.replace(old,new)
compile(after,str(path),"exec")
actor.write_text(text)
path.write_text(after)
