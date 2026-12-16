"""Attach run accounting and wiring capture to the verified THINK10K sources."""
import difflib
import os
import shutil
from pathlib import Path

work=Path(os.environ["w"])
root=work/"gpu-go2"
original=work/"think10k-cpu/work"
dest=root/"work"
if not dest.exists():
    shutil.copytree(original,dest,symlinks=True,ignore=shutil.ignore_patterns("outputs","__pycache__"))
changes=[]
def patch(rel, edits):
    old=(original/rel).read_text()
    new=old
    for a,b in edits:
        assert new.count(a)==1,(rel,a,new.count(a))
        new=new.replace(a,b)
    out=dest/rel
    if out.is_symlink():
        out.unlink()
    compile(new,str(out),"exec")
    out.write_text(new)
    changes.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),"a/"+rel,"b/"+rel))

for side in ("CW-GRPO","verl-agent"):
    rel=f"{side}/verl/single_controller/base/worker.py"
    # Read the precise NVIDIA compatibility hunk from the previously applied wiring glue.
    location='        rocr_val = os.environ.get("ROCR_VISIBLE_DEVICES", None)\n'
    patch(rel,[(location,
        "        import torch\n"
        "        if torch.version.cuda and torch.version.hip is None:\n"
        "            os.environ.pop('ROCR_VISIBLE_DEVICES', None)\n"
        "            os.environ.pop('HIP_VISIBLE_DEVICES', None)\n"
        +location)])

patch("CW-GRPO/verl/trainer/ppo/ray_trainer.py",[
    ('                    with marked_timer("reward", timing_raw, color="yellow"):\n',
     '                    with marked_timer("reward", timing_raw, color="yellow"):\n'
     '                        if os.environ["GO2_MODE"] == "CW-GRPO":\n'
     '                            from wire_hook import observe_judge\n'
     '                            observe_judge()\n'),
    ('                    # update critic\n',
     '                    from go2_measure import wire\n'
     '                    if wire(batch, self.config, timing_raw, self.global_steps, self.tokenizer):\n'
     '                        return\n\n'
     '                    # update critic\n'),
    ('                logger.log(data=metrics, step=self.global_steps)\n',
     '                from go2_measure import collect\n'
     '                collect(batch, timing_raw, self.global_steps)\n'
     '                logger.log(data=metrics, step=self.global_steps)\n'),
])
patch("verl-agent/verl/trainer/ppo/ray_trainer.py",[
    ('                logger.log(data=metrics, step=self.global_steps)\n',
     '                from go2_measure import collect\n'
     '                collect(batch, timing_raw, self.global_steps)\n'
     '                logger.log(data=metrics, step=self.global_steps)\n'),
])
patch("CW-GRPO/verl/workers/fsdp_workers.py",[
    ('            loop.run_until_complete(self.rollout_mode())\n',
     '            from time import perf_counter\n'
     '            from measure import sync\n'
     '            sync_begin = perf_counter()\n'
     '            loop.run_until_complete(self.rollout_mode())\n'
     '            sync(sync_begin, "load")\n'),
    ('        if self._is_actor:\n            loop.run_until_complete(self.trainer_mode())\n',
     '        if self._is_actor:\n'
     '            sync_begin = perf_counter()\n'
     '            loop.run_until_complete(self.trainer_mode())\n'
     '            sync(sync_begin, "offload")\n'),
])
patch("verl-agent/verl/workers/sharding_manager/fsdp_vllm.py",[
    ('            self.inference_engine.sync_model_weights(params, load_format=load_format)\n',
     '            from time import perf_counter\n            from measure import sync\n'
     '            sync_begin = perf_counter()\n'
     '            self.inference_engine.sync_model_weights(params, load_format=load_format)\n'
     '            sync(sync_begin, "load")\n'),
    ('            self.update_params(params, peft_config=peft_config)\n',
     '            from time import perf_counter\n            from measure import sync\n'
     '            sync_begin = perf_counter()\n'
     '            self.update_params(params, peft_config=peft_config)\n'
     '            sync(sync_begin, "load")\n'),
])
patch("verl-agent/verl/workers/rollout/vllm_rollout/vllm_rollout_spmd.py",[
    ('            response = []\n            rollout_log_probs = []\n',
     '            response = []\n            rollout_log_probs = []\n            native_id_rows = []\n'),
    ('                    response.append(response_ids)\n', '                    response.append(response_ids)\n'
     '                    native_id_rows.append(tuple(response_ids))\n'),
    ('        response_attention_mask = get_response_mask(response_id=response, eos_token=eos_token_id, dtype=attention_mask.dtype)\n',
     '        native_lengths = torch.tensor([len(ids) for ids in native_id_rows], device=response.device)\n'
     '        native_ids = pad_2d_list_to_length(native_id_rows, self.pad_token_id,\n'
     '                                           max_length=self.config.response_length).to(response.device)\n'
     '        # Ground response padding in engine-returned lengths, including stops without EOS.\n'
     '        response_attention_mask = (torch.arange(response_length, device=response.device)[None,:]\n'
     '                                   < native_lengths[:,None]).to(attention_mask.dtype)\n'),
    ('                "responses": response,\n',
     '                "responses": response,\n'
     '                "native_sample_ids": native_ids,\n'
     '                "native_sample_lengths": native_lengths,\n'),
])
(root/"staging/GO2_RUNTIME.patch").write_text("".join(changes))
print("RUNTIME_OVERLAY_OK")
