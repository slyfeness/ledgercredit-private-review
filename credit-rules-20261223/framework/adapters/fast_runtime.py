"""Stage the FAST_PIPE runtime in a separate checkout of the verified POSPAD framework."""
import difflib,shutil,os
from pathlib import Path
root=Path.cwd()
parts=[]
def edit(path,old,new):
    p=Path(path)
    assert p.is_file() and not p.is_symlink()
    before=p.read_text()
    assert before.count(old)==1,(p,old)
    after=before.replace(old,new)
    if p.suffix==".py":compile(after,str(p),"exec")
    p.write_text(after)
    parts.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),'a/'+path,'b/'+path))
edit("code/configure.py","opts.update(updates)",'''if os.environ.get("GO2_FAST_PROFILE"):
    gpu_tp = int(os.environ["GO2_FAST_TP"])
    assert gpu_tp in (1,2) and (size=="9B" or gpu_tp==1)
    updates["actor_rollout_ref.rollout.tensor_model_parallel_size"]=str(gpu_tp)
    updates["actor_rollout_ref.rollout.enable_chunked_prefill"]="true"
    updates["actor_rollout_ref.rollout.max_num_seqs"]="128"
    updates["actor_rollout_ref.rollout.gpu_memory_utilization"]=os.environ["GO2_FAST_MEM"]
    updates["actor_rollout_ref.rollout.enforce_eager"]=("true" if os.environ.get("GO2_FAST_EAGER")=="1" else "false")
    if gi and os.environ.get("GO2_FAST_EAGER")!="1":
        # This vLLM adapter requires CUDA graphs to retain the engine allocation.
        updates["actor_rollout_ref.rollout.free_cache_engine"]="false"
    updates["+"+ray_prefix+".runtime_env.env_vars.GO2_FAST_PROFILE"]=json.dumps(os.environ["GO2_FAST_PROFILE"])
    updates["+"+ray_prefix+".runtime_env.env_vars.GO2_FAST_CW4"]=json.dumps(str(int(size=="4B" and not gi)))
    if os.environ.get("GO2_FAST_OFFLOAD")!="1":
        updates["actor_rollout_ref.actor.fsdp_config.param_offload"]="false"
        updates["actor_rollout_ref.actor.fsdp_config.optimizer_offload"]="false"
opts.update(updates)''')
edit("work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py",'''            if "CW-GRPO-base-4B/" in os.environ.get("GO2_CASE",""):''','''            if os.environ.get("GO2_FAST_PROFILE"):
                args.update(chunked_prefill_size=16384,disable_radix_cache=False,disable_cuda_graph=False)
                if os.environ.get("GO2_FAST_PROFILE","").startswith("mtp-"):
                    args.update(speculative_algorithm="NEXTN",speculative_num_steps=2,
                                speculative_eagle_topk=1,speculative_num_draft_tokens=3)
            if "CW-GRPO-base-4B/" in os.environ.get("GO2_CASE","") or os.environ.get("GO2_FAST_CW4")=="1":''')
edit("code/retrieve_gpu.py","backend.batch_search=serialized","""if os.environ.get("GO2_FAST_PROFILE"):
    from fast_retrieval_batch import RetrievalBatcher
    backend.batch_search=RetrievalBatcher(serialized)
else:
    backend.batch_search=serialized""")
edit("work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py",'''                finish_reason_type = FinishReasonTypeEnum.from_str(output["meta_info"]["finish_reason"]["type"])''','''                if os.environ.get("GO2_FAST_PROFILE","").startswith("mtp-"):
                    from json import dumps as dump_spec_metrics
                    from pathlib import Path as SpecLogPath
                    meta=output["meta_info"]
                    fields={name:value for name,value in meta.items() if name.startswith("spec_")}
                    if fields:
                        with (SpecLogPath(os.environ["GO2_CASE"])/f"mtp-{dist.get_rank()}.jsonl").open("a") as log:
                            log.write(dump_spec_metrics(fields)+"\\n")
                finish_reason_type = FinishReasonTypeEnum.from_str(output["meta_info"]["finish_reason"]["type"])''')
edit("code/services.sh",'driver=retrieve_gpu.py', '''driver=retrieve_gpu.py
    export PYTHONPATH="$root/code${PYTHONPATH:+:$PYTHONPATH}"''')
edit("code/resume.py",'    directory=ROOT/"cases"', '''    directory=ROOT/"cases"
    if os.environ.get("GO2_FAST_PROFILE"):
        directory=directory/"fast"/os.environ["GO2_FAST_PROFILE"]''')
edit("code/resume.py",'''        if status=="memory_environment" and stage<3:''','''        if status=="memory_environment" and os.environ.get("GO2_FAST_PROFILE"):
            return False
        if status=="memory_environment" and stage<3:''')
Path("proof/FAST_RUNTIME.patch").write_text("".join(parts))
