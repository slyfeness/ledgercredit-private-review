import json
import os
from pathlib import Path
import yaml

root=Path.cwd()
orig=Path(os.environ["BASE_RUN"])
before=yaml.safe_load((orig/"RESOLVED_CONFIG.yaml").read_bytes())
after=yaml.safe_load((root/"tmp/config/RESOLVED_CONFIG.yaml").read_bytes())
changed={}

def compare(before,after,prefix=""):
    if isinstance(before,dict) and isinstance(after,dict):
        for key in sorted(before.keys()|after.keys()):
            compare(before.get(key),after.get(key),prefix+key+".")
    elif before!=after:
        changed[prefix[:-1]]=[before,after]

compare(before,after)
assert after["trainer"]["save_freq"]==10 and after["trainer"]["test_freq"]==20
allowed={"trainer.save_freq","actor_rollout_ref.rollout.multi_turn.tool_config_path","data.train_files","data.val_files",
         "data.tool_config_path","trainer.default_local_dir","trainer.val_before_train",
         "ray_kwargs.ray_init._temp_dir"}
allowed.update("ray_kwargs.ray_init.runtime_env.env_vars."+key for key in
    ("GO2_CASE","TEMP","TMP","TMPDIR","TRITON_CACHE_DIR","TORCHINDUCTOR_CACHE_DIR",
     "CREDIT_RULE","WR_BUFFER_STEPS","V4_LABELS","V4_WASTE","V4_SUBMIT","V4_SCALE","V4_BRANCH",
     "GRPO_COMPARE_RUN","GRPO_CONTINUATION","RESUME_CHECKPOINT"))
assert set(changed)<=allowed, changed
assert after["actor_rollout_ref"]["actor"]==before["actor_rollout_ref"]["actor"]
assert after["algorithm"]==before["algorithm"]
assert after["actor_rollout_ref"]["actor"]["loss_agg_mode"]=="token-mean"
assert after["ray_kwargs"]["ray_init"]["runtime_env"]["env_vars"]["CREDIT_RULE"] in ("winrate","v4")
(root/"CONFIG_DIFF.json").write_text(json.dumps(changed,ensure_ascii=False,indent=2)+"\n")
print("Hydra config equality passed except allowed paths, credit env, validation and save cadence",len(changed))
