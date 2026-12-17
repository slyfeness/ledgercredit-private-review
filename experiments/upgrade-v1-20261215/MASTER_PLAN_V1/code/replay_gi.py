from gi_adapter import estimate,weights,record_shape
import json, torch, numpy as np
from pathlib import Path
from omegaconf import OmegaConf
from verl import DataProto
from gigpo import core_gigpo
from collections import Counter
home=Path.cwd().parent/'wiring227951/private/GiGPO-2'
rows=sorted([r for p in home.glob("trajectory-*.json") for r in json.loads(p.read_text())["rows"]],key=lambda r:r["batch_row"])
cfg=OmegaConf.load("cases/fast/rmpad-now/GiGPO-4B/attempt-2/RESOLVED_CONFIG.yaml")
assert [r["batch_row"] for r in rows]==list(range(len(rows)))
def batch_tensor(k):return torch.tensor([r["tensors"][k] for r in rows])
def col(k):return np.array([r[k] for r in rows],dtype=object)
t={k:batch_tensor(k) for k in ["prompts","response_mask","attention_mask","step_rewards","token_level_scores","input_ids","responses"]}
meta={"uid":col("uid"),"traj_uid":col("traj_uid"),"anchor_obs":col("anchor_state"),"is_action_valid":np.array([r['action_valid'] for r in rows],dtype=np.int32).reshape(-1,1)}
mask=t["response_mask"].bool()
for i,ok in enumerate(meta["is_action_valid"].flatten()):
 if not ok:
  t["step_rewards"][i]+=.01
  t["token_level_scores"][i,int(mask[i].sum())-1]+=.01
proto=DataProto.from_dict(tensors=t,non_tensors=meta)
batch,metrics=estimate(proto,cfg)
a=batch.batch["advantages"]
delta=(a-batch_tensor("advantages")).abs()
g=core_gigpo.build_step_group(meta['anchor_obs'],meta['uid'],True,.9)
eq=col("anchor_group_uid")
nwrong=sum((g[i]==g[j])!=(eq[i]==eq[j]) for i in range(len(rows)) for j in range(i))
res=dict(rows=len(rows),mask_tokens=int(mask.sum()),advantage_max_abs=float(delta.max()),pair_group_diffs=int(nwrong),
group_comparisons=len(rows)*(len(rows)-1)//2,source="WIRING_DUMP_V1 GiGPO-2",scope="replay after penalty inversion, stored step rewards and stored anchors")
print(res)
Path("staging/master_plan_v1/REPLAY.json").write_text(json.dumps(res,indent=2)+"\n")
