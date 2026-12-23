"""Online advantage + WR2 writeback from actual sampled input IDs. Never runs an actor."""
import json,os,math
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import torch
from prepare_wr2 import OUT,ROOT,archive,catalog,decoder
from credit_facts import lines,read,save,write_lines
from credit_runtime import apply
from verl import DataProto
from verl.trainer.ppo.ray_trainer import compute_advantage
from verl.trainer.ppo.core_algos import AdvantageEstimator
from transformers import AutoTokenizer

def test(step,tokenizer,run):
    raw=lines(archive(step))
    os.environ["GO2_CASE"]=str(run)
    for prev in range(max(1,step-13),step):
        name=f"facts-{prev}.json"
        (run/name).symlink_to(OUT/name)
    if step>1:
        name=f"fit-{step-1}.json"
        (run/name).symlink_to(OUT/name)
    saved=None
    if step<=2:
        saved=torch.load(archive(step).parent/f"checkB-{step}.pt",map_location="cpu",weights_only=False)
        archive_rows={r["stats"]["request"]:r for r in raw}
        raw=[archive_rows[a["request_id"]] for a in saved["audit"]]
    write_lines(run/"trajectories.jsonl",[r["stats"] for r in raw])
    B=len(raw)
    T=65536
    P=1024
    prompts=torch.zeros(B,P,dtype=torch.long)
    attention=torch.zeros(B,P+T,dtype=torch.long)
    rewards=torch.zeros(B,T)
    mask=torch.zeros(B,T,dtype=torch.long)
    responses=torch.zeros_like(mask)
    meta={name:[] for name in ("uid","extra_info","messages","sampled_rollout_audit","reward_model")}
    for i,r in enumerate(raw):
        s=r["stats"]
        q=s["qid"]
        ids=r["ids"]
        p=decoder().prompt(ids)
        assert p<=P
        prompts[i,-p:]=torch.tensor(ids[:p])
        responses[i,:len(ids)-p]=torch.tensor(ids[p:])
        attention[i,P-p:P+len(ids)-p]=1
        rewards[i,len(ids)-p-1]=s["reward"]
        for t in r["rounds"]:
            mask[i,t["offset"]:t["offset"]+t["sampled"]]=1
        meta["uid"].append(saved["uid"][i] if saved is not None else f"GRPO:{step}:{q}")
        meta["extra_info"].append(dict(index=q))
        meta["messages"].append(dict(messages=r["messages"]))
        meta["sampled_rollout_audit"].append(dict(request_id=s["request"],rounds=r["rounds"]))
        meta["reward_model"].append(dict(ground_truth=dict(target=catalog()[q]["reference"])))
    data=dict(prompts=prompts,attention_mask=attention,responses=responses,response_mask=mask,
              token_level_scores=rewards,token_level_rewards=rewards.clone())
    if saved is not None:
        assert saved["response_mask"].equal(mask)
        assert saved["token_level_scores"].equal(rewards)
        assert saved["responses"][mask.bool()].equal(responses[mask.bool()])
    batch=DataProto.from_dict(tensors=data,non_tensors={k:np.array(v,dtype=object) for k,v in meta.items()})
    batch=compute_advantage(batch,AdvantageEstimator.GRPO,num_repeat=8,norm_adv_by_std_in_grpo=True)
    if saved is not None: assert saved["advantages"].equal(batch.batch["advantages"])
    result=apply(batch,step,tokenizer)
    matrix=batch.batch["advantages"].numpy()
    expected=np.zeros_like(matrix,dtype=np.float64)
    ref={r["rid"]:r for r in lines(OUT/f"credits-{step}.jsonl")}
    rids=[r["stats"]["request"] for r in raw]
    for i,rid in enumerate(rids):
        for t in ref[rid]["rounds"]:
            expected[i,t["offset"]:t["offset"]+t["n"]]=t["A"]
            for part in t["wasted_queries"]:
                expected[i,part["start"]:part["start"]+part["n"]]=part["A"]
    err=float(np.max(np.abs(expected-matrix)))
    assert err<=1e-6,err
    assert batch.batch["advantages"].equal(batch.batch["returns"])
    assert not np.any(matrix[mask.numpy()==0])
    np.save(OUT/f"entry-{step}.npy",matrix)
    np.save(OUT/f"entry-{step}-mask.npy",mask.numpy().astype(np.uint8))
    save(OUT/f"entry-{step}-requests.json",rids)
    result.update(tokens=int(mask.sum()),max_abs_vs_replay=err,mask_errors=0,
                  source=str(archive(step)),checkB=saved is not None)
    save(OUT/f"entry-{step}.json",result)
    print(result,flush=True)

if __name__=="__main__":
    torch.set_num_threads(1)
    tokenizer=AutoTokenizer.from_pretrained(next((Path(os.environ["b"])/"models").glob("Qwen3.5-4B--*")),local_files_only=True)
    for s in [1,73]:
        with TemporaryDirectory(dir=ROOT/"tmp") as tmp:
            test(s,tokenizer,Path(tmp))
