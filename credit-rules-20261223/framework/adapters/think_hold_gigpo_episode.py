import importlib.util
import json
import os
from pathlib import Path

import numpy as np
import torch

root=Path(os.environ["j"])
fixture=root.parent/"wiring227951/private/GiGPO-2"
algorithm_path=root/"work/verl-agent/gigpo/core_gigpo.py"
spec=importlib.util.spec_from_file_location("gigpo_algo",algorithm_path)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
rows=sorted((row for path in fixture.glob("trajectory-*.json")
             for row in json.loads(path.read_text())["rows"]),key=lambda r:r["batch_row"])
assert [row["batch_row"] for row in rows] == list(range(128))
config=json.loads((fixture/"CONFIG.json").read_text())["config"]["algorithm"]["gigpo"]
mask=torch.tensor([row["tensors"]["response_mask"] for row in rows],dtype=torch.float32)
rewards=torch.tensor([row["tensors"]["token_level_rewards"] for row in rows],dtype=torch.float32)
stored=torch.tensor([row["tensors"]["advantages"] for row in rows],dtype=torch.float32)
step_scores=torch.tensor([row["tensors"]["step_rewards"] for row in rows],dtype=torch.float32)
def column(name):
    return np.array([row[name] for row in rows],dtype=object)
group=column("uid")
traj=column("traj_uid")
anchor=column("anchor_group_uid")
remove_std=config["mode"]!="mean_std_norm"
weight=config["step_advantage_w"]
epsilon=1e-6
steps=module.step_norm_reward(step_scores,mask,anchor,epsilon,remove_std)
def evaluate(cross):
    episode=module.episode_norm_reward(rewards,mask,group,traj,epsilon,remove_std,
                                      compute_mean_std_cross_steps=cross)
    delta=(episode+weight*steps-stored).abs()
    valid=delta[mask.bool()]
    return {"token_count":valid.numel(),"mean_abs":float(valid.mean()),
            "p95_abs":float(valid.quantile(.95)),"max_abs":float(valid.max()),
            "masked_max_abs":float(delta[~mask.bool()].max()) if (~mask.bool()).any() else 0.0}

all_rows=evaluate(True)
dedup=evaluate(False)
assert all_rows["max_abs"] < 1e-5 and dedup["max_abs"] > all_rows["max_abs"]
result={"source":str(algorithm_path.relative_to(root)),"fixture":"wiring227951/private/GiGPO-2",
        "rows":len(rows),"query_groups":len(set(group)),"trajectory_count":len(set(traj)),
        "config":config,"all_step_rows":all_rows,"first_row_per_trajectory":dedup}
(root/"proof/THINK_HOLD_GIGPO_EPISODE.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result))
