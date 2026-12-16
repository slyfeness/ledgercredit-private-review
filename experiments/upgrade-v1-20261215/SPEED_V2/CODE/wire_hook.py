"""Driver-only capture. Frozen algorithms and reward source stay untouched."""
import hashlib
import json
import os
import threading
import sys
from pathlib import Path

_lock=threading.Lock()
_local=threading.local()
_anchor_groups=None

def jsonable(x):
    if x is None or isinstance(x,(str,bool,int,float)):
        return x
    if isinstance(x,(tuple,list)):
        return [jsonable(i) for i in x]
    if isinstance(x,dict):
        return {str(k):jsonable(v) for k,v in x.items()}
    if hasattr(x,"detach"):
        return x.detach().cpu().tolist()
    if hasattr(x,"tolist"):
        return x.tolist()
    if hasattr(x,"model_dump"):
        return x.model_dump()
    raise TypeError(type(x))

def spans(mask):
    edges=[]
    start=None
    for i,v in enumerate(list(mask)+[0]):
        if v and start is None:
            start=i
        if not v and start is not None:
            edges.append([start,i])
            start=None
    return edges

def outdir():
    return Path(os.environ["WIRE_ATTEMPT"])

def write_json(path,obj):
    tmp=path.with_suffix(path.suffix+".part")
    with tmp.open("w",encoding="utf-8") as f:
        json.dump(obj,f,ensure_ascii=False,allow_nan=False,separators=(",",":"))
        f.write("\n")
    tmp.replace(path)

def capture_gi(meta):
    global _anchor_groups
    from gigpo import core_gigpo
    grp=core_gigpo.build_step_group
    def capture(*a,**kw):
        global _anchor_groups
        v=grp(*a,**kw)
        _anchor_groups=jsonable(v)
        return v
    if not getattr(grp,"wire_capture",False):
        capture.wire_capture=True
        core_gigpo.build_step_group=capture

def observe_judge():
    from concurrent.futures import ThreadPoolExecutor
    from verl.workers.reward_manager import cw_grpo
    manager=cw_grpo
    if getattr(manager,"_wire_observer",False):
        return
    original=manager.llm_judge
    api=original.__globals__["client"].chat.completions
    create=api.create
    def call(*a,**kw):
        try:
            ans=create(*a,**kw)
        except Exception as exc:
            if hasattr(_local,"attempts"):
                _local.attempts.append({"request_exception_type":type(exc).__name__,"status_code":getattr(exc,"status_code",None)})
            raise
        if hasattr(_local,"attempts"):
            _local.attempts.append({"response":ans.model_dump(mode="json")})
        return ans
    api.create=call
    parse=original.__globals__["_parse_round_response"]
    def observed_parse(*args, **kwargs):
        parsed=parse(*args, **kwargs)
        if hasattr(_local,"parses"):
            _local.parses.append(parsed is not None)
        return parsed
    original.__globals__["_parse_round_response"]=observed_parse
    class LoggedExecutor(ThreadPoolExecutor):
        def submit(self,fn,*a,**kw):
            if fn is not original:
                return super().submit(fn,*a,**kw)
            loc=sys._getframe(1).f_locals
            row=int(loc["sample_idx"])
            round_idx=int(loc["task_idx"])
            def run():
                _local.attempts=[]
                _local.parses=[]
                parsed=None
                try:
                    parsed=fn(*a,**kw)
                    return parsed
                finally:
                    item={"reward_batch_row":row,"round_index":round_idx,
                          "trace_sha256":hashlib.sha256(json.dumps(a[0],ensure_ascii=False,sort_keys=True).encode()).hexdigest(),
                          "attempts":_local.attempts,"final_parsed":parsed,
                          "parse_success":_local.parses,
                          "fallback_zero":not any(_local.parses) and parsed is not None}
                    with _lock, (outdir()/"judge-events.jsonl").open("a",encoding="utf-8") as f:
                        f.write(json.dumps(item,ensure_ascii=False,allow_nan=False)+"\n")
                    del _local.attempts
                    del _local.parses
            return super().submit(run)
    manager.ThreadPoolExecutor=LoggedExecutor
    manager._wire_observer=True
    from verl.trainer.ppo import core_algos
    prev=core_algos.get_adv_estimator_fn
    def get_estimator(key):
        fun=prev(key)
        if getattr(key,"value",key)!="cw-grpo":
            return fun
        def captured(*a,**kw):
            keys=("contribution_tensor","eos_mask","outcome_rewards","index")
            write_json(outdir()/"cw-advantage-input.json",{k:jsonable(kw[k]) for k in keys if k in kw})
            return fun(*a,**kw)
        return captured
    core_algos.get_adv_estimator_fn=get_estimator

def pick(m,idx,key):
    return jsonable(m[key][idx]) if key in m else None

def private_snapshot(batch,config):
    """Freeze actual batch tensors plus native EM results without serializing gold text."""
    import numpy as np
    import torch
    from omegaconf import OmegaConf
    from verl import DataProto
    from verl.utils.reward_score import default_compute_score
    meta=batch.non_tensor_batch
    allowed=("messages","uid","request_id","data_source","__num_turns__","metadata","reward_scores")
    snapshot={k:meta[k] for k in allowed if k in meta}
    scores=[]
    for i,item in enumerate(batch):
        row=item.non_tensor_batch
        msg=row["messages"]["messages"][-1]["content"]
        extra=dict(row.get("extra_info",{}))
        extra["num_turns"]=row.get("__num_turns__")
        extra["rollout_reward_scores"]=row.get("reward_scores",{})
        scores.append(default_compute_score(data_source=row["data_source"],solution_str=msg,ground_truth=row["reward_model"]["ground_truth"],extra_info=extra))
    snapshot["reward_model"]=np.array([{"ground_truth":None} for _ in scores],dtype=object)
    data=DataProto(batch=batch.batch.cpu(),non_tensor_batch=snapshot,meta_info={})
    write_json(outdir()/"GPU_CONFIG.json",OmegaConf.to_container(config,resolve=True))
    p=outdir()/"cw-private.pt"
    torch.save({"data":data,"scores":scores},p.with_suffix(".part"))
    p.with_suffix(".part").replace(p)

def capture(batch,config,mode,tokenizer=None):
    from omegaconf import OmegaConf
    t=batch.batch
    m=batch.non_tensor_batch
    output=outdir()
    write_json(output/"CONFIG.json",{"mode":mode,"config":OmegaConf.to_container(config,resolve=True)})
    tensor_keys=("prompts","input_ids","responses","response_mask","attention_mask","loss_mask","position_ids","round_last_token_mask",
                 "step_rewards","token_level_scores","token_level_rewards","advantages","returns","old_log_probs","ref_log_prob","rollout_log_probs","sampled_inference_log_probs")
    n=len(batch)
    groups={}
    for i in range(n):
        vals={k:jsonable(t[k][i]) for k in tensor_keys if k in t}
        q=pick(m,i,"metadata") or {}
        g=mode=="GiGPO"
        qid=pick(m,i,"wire_qid") if g else q.get("id")
        if not qid:
            raise ValueError("Missing MuSiQue ID")
        segments=pick(m,i,"messages")
        if isinstance(segments,dict):
            segments=segments["messages"]
        response_runs=spans(vals["response_mask"])
        last_indices=[j for j,x in enumerate(vals.get("round_last_token_mask",[])) if x]
        if g:
            segments=[{"role":"user","content":pick(m,i,"wire_obs")},{"role":"assistant","content":pick(m,i,"wire_action")}]
            obs=pick(m,i,"wire_next_obs")
            if obs is not None:
                segments.append({"role":"user","source":"environment","content":obs})
        elif not isinstance(segments,list):
            raise ValueError("Missing native message list")
        role_indices=[j for j,x in enumerate(segments) if x.get("role")=="assistant"]
        native_map=[{"message_index":j,"response_slice":sl} for j,sl in zip(role_indices,response_runs)] if len(role_indices)==len(response_runs) else None
        row=dict(batch_row=i,qid=qid,uid=pick(m,i,"uid"),traj_uid=pick(m,i,"traj_uid") or pick(m,i,"request_id"),
                 messages=segments,assistant_mask_runs=response_runs,assistant_spans=native_map,native_round_last_token_indices=last_indices,
                 tensors=vals)
        if g:
            row.update(rollout_round=pick(m,i,"wire_round"),anchor_state=pick(m,i,"anchor_obs"),
                       anchor_group_uid=_anchor_groups[i] if _anchor_groups is not None else None,environment_reward=pick(m,i,"rewards"),
                       episode_reward=pick(m,i,"episode_rewards"),episode_length=pick(m,i,"episode_lengths"),
                       tool_call_count=pick(m,i,"tool_callings"),action_valid=pick(m,i,"is_action_valid"),
                       em_score=pick(m,i,"episode_rewards"),agent_model_input=pick(m,i,"wire_obs"))
        else:
            judged=pick(m,i,"judge_results")
            if judged is not None:
                row["judge_p"]=[j["retrieval_reward"]*j["thinking_reward"] for j in judged]
            row.update(em_score=pick(m,i,"answer_reward") if "answer_reward" in m else float(t["token_level_scores"][i].sum()),
                       judge_results=pick(m,i,"judge_results"))
        key=row["traj_uid"] or str(i)
        groups.setdefault(str(key),[]).append(row)
    for j,(key,rows) in enumerate(groups.items(),1):
        if mode=="GiGPO":
            rows.sort(key=lambda x:x["rollout_round"])
        file=output/f"trajectory-{j:03d}.json"
        write_json(file,{"trajectory_id":key,"token_coordinates":"Half-open slices into full response tensor including masked tokens and padding.", "rows":rows})
        if file.stat().st_size>=50_000_000:
            raise ValueError("Single trajectory exceeds delivery size")
    write_json(output/"DUMP_DONE.json",dict(mode=mode,rows=n,trajectories=len(groups),coordinate="response-column"))
