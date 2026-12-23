"""Install opt-in adapters for the isolated FAST_PIPE_ADD experiments."""
import difflib
from pathlib import Path
parts=[]

def edit(path,old,new):
    p=Path(path)
    assert not p.is_symlink()
    original=p.read_text()
    assert original.count(old)==1,(path,old[:100],original.count(old))
    revised=original.replace(old,new,1)
    if p.suffix==".py":
        compile(revised,str(p),"exec")
    p.write_text(revised)
    parts.extend(difflib.unified_diff(original.splitlines(True),revised.splitlines(True),"a/"+path,"b/"+path))

for repo in ("CW-GRPO","verl-agent"):
    base=f"work/{repo}/verl/workers"
    edit(base+"/fsdp_workers.py",'''            if actor_model_config.model_type == "qwen3_5":
                if use_remove_padding or use_fused_kernels or self.ulysses_sequence_parallel_size != 1:
                    raise ValueError("Qwen3.5 requires separate padded sequences, native forward and SP=1")''','''            if actor_model_config.model_type == "qwen3_5":
                if use_fused_kernels or self.ulysses_sequence_parallel_size != 1:
                    raise ValueError("Qwen3.5 requires native projection and SP=1")
                if use_remove_padding:
                    if os.environ.get("GO2_REMOVE_PADDING")!="1":
                        raise ValueError("Unapproved Qwen3.5 remove-padding path")
                    from fast_packing import install
                    install()''')
    file=base+"/actor/dp_actor.py"
    edit(file,'''            if self.use_remove_padding:
                input_ids_rmpad,''','''            if self.use_remove_padding:
                from fast_pad_ops import index_first_axis, pad_input, rearrange, unpad_input, batch_layout
                input_ids_rmpad,''')
    if repo=="verl-agent":
        edit(file,"input_ids_rmpad, indices, *_ = unpad_input","input_ids_rmpad, indices, cu_seqlens, *_ = unpad_input")
    edit(file,'''                # for compute the log_prob
                input_ids_rmpad_rolled''','''                if multi_modal_inputs or self.use_ulysses_sp:
                    raise ValueError("FAST rmpad adapter accepts text-only SP=1 input")
                layout = batch_layout(attention_mask, position_ids_rmpad, cu_seqlens)
                if os.environ.get("GO2_DYNAMIC_BATCH")!="1" and len(layout.spans)!=1:
                    raise ValueError("GO2_NUMERIC_STOP expected exactly one rmpad sequence")
                # for compute the log_prob
                input_ids_rmpad_rolled''')
    edit(file,'''                    position_ids=position_ids_rmpad,
                    **multi_modal_inputs,''','''                    position_ids=position_ids_rmpad,
                    packed_layout=layout,
                    **multi_modal_inputs,''')
    if repo=="CW-GRPO":
        edit(file,'''                    log_probs = logprobs_from_logits(
                        logits=logits_rmpad,
                        labels=input_ids_rmpad_rolled,
                        inplace_backward=inplace_backward,
                    )

                    # compute entropy
                    if calculate_entropy:
                        if not self.config.entropy_checkpointing:
                            entropy_rmpad = self.compute_entropy_from_logits(logits_rmpad)  # ((total_nnz / sp) + pad)
                        else:
                            entropy_rmpad = torch.utils.checkpoint.checkpoint(
                                self.compute_entropy_from_logits, logits_rmpad
                            )''','''                    from logit_tiles import token_scores
                    entropy_rows, log_prob_rows = token_scores(
                        logits_rmpad.unsqueeze(0), input_ids_rmpad_rolled.unsqueeze(0),
                        calculate_entropy=calculate_entropy,
                        logprob=lambda x,y: logprobs_from_logits(x,y,inplace_backward=False),
                        entropy=self.compute_entropy_from_logits,
                    )
                    log_probs = log_prob_rows[0]
                    if calculate_entropy:
                        entropy_rmpad = entropy_rows[0]''')
    else:
        edit(file,'''                    log_probs = logprobs_from_logits(
                        logits=logits_rmpad,
                        labels=input_ids_rmpad_rolled,
                        inplace_backward=inplace_backward,
                    )

                    # compute entropy
                    if calculate_entropy:
                        entropy_rmpad = self.compute_entropy_from_logits(logits_rmpad)''','''                    from logit_tiles import token_scores
                    entropy_rows, log_prob_rows = token_scores(
                        logits_rmpad.unsqueeze(0), input_ids_rmpad_rolled.unsqueeze(0),
                        calculate_entropy=calculate_entropy,
                        logprob=lambda x,y: logprobs_from_logits(x,y,inplace_backward=False),
                        entropy=self.compute_entropy_from_logits,
                    )
                    log_probs = log_prob_rows[0]
                    if calculate_entropy:
                        entropy_rmpad = entropy_rows[0]''')

edit("code/configure.py","opts.update(updates)",'''if os.environ.get("GO2_FAST_PROFILE"):
    keys=("GO2_FAST_PROFILE","GO2_REMOVE_PADDING","GO2_DYNAMIC_BATCH","GO2_FAST_MTP",
          "GO2_FAST_MEM","GO2_FAST_TP")
    for key in keys:
        updates["+"+ray_prefix+".runtime_env.env_vars."+key]=json.dumps(os.environ.get(key,""))
    if os.environ.get("GO2_REMOVE_PADDING")=="1":
        updates["actor_rollout_ref.model.use_remove_padding"]="true"
        updates["actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu"]="1"
        updates["actor_rollout_ref.rollout.log_prob_micro_batch_size_per_gpu"]="1"
        updates["actor_rollout_ref.ref.log_prob_micro_batch_size_per_gpu"]="1"
    if os.environ.get("GO2_DYNAMIC_BATCH")=="1":
        updates["actor_rollout_ref.actor.use_dynamic_bsz"]="true"
        updates["actor_rollout_ref.rollout.log_prob_use_dynamic_bsz"]="true"
        updates["actor_rollout_ref.ref.log_prob_use_dynamic_bsz"]="true"
        updates["actor_rollout_ref.actor.ppo_max_token_len_per_gpu"]="65536"
        updates["actor_rollout_ref.rollout.log_prob_max_token_len_per_gpu"]="65536"
        updates["actor_rollout_ref.ref.log_prob_max_token_len_per_gpu"]="65536"
    if os.environ.get("GO2_NO_OFFLOAD")=="1":
        updates["actor_rollout_ref.actor.fsdp_config.param_offload"]="false"
        updates["actor_rollout_ref.actor.fsdp_config.optimizer_offload"]="false"
        updates["actor_rollout_ref.ref.fsdp_config.param_offload"]="false"
    if os.environ.get("GO2_FAST_MEM"):
        updates["actor_rollout_ref.rollout.gpu_memory_utilization"]=os.environ["GO2_FAST_MEM"]
    if os.environ.get("GO2_FAST_TP"):
        updates["actor_rollout_ref.rollout.tensor_model_parallel_size"]=os.environ["GO2_FAST_TP"]
    if os.environ.get("GO2_FAST_GRAPH")=="1":
        assert gi and str(opts["actor_rollout_ref.rollout.free_cache_engine"]).lower()=="false"
        updates["actor_rollout_ref.rollout.enforce_eager"]="false"
opts.update(updates)''')
file="work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py"
edit(file,'''            if self.config.multi_turn.max_assistant_new_tokens is not None:
                args["context_length"]''','''            if os.environ.get("GO2_FAST_MTP")=="1":
                from sglang.srt.speculative.eagle_info import TREE_SPEC_KERNEL_AVAILABLE
                if not TREE_SPEC_KERNEL_AVAILABLE:
                    raise RuntimeError("MTP_PRECONDITION_UNAVAILABLE stochastic verify kernel")
                args.update(speculative_algorithm="NEXTN",speculative_num_steps=2,
                            speculative_eagle_topk=1,speculative_num_draft_tokens=3,
                            speculative_accept_threshold_single=1.0,speculative_accept_threshold_acc=1.0)
            if self.config.multi_turn.max_assistant_new_tokens is not None:
                args["context_length"]''')
edit(file,'''                finish_reason_type = FinishReasonTypeEnum.from_str(output["meta_info"]["finish_reason"]["type"])''','''                if os.environ.get("GO2_FAST_MTP")=="1":
                    from json import dumps as dump_spec_metrics
                    from pathlib import Path as SpecLogPath
                    meta=output["meta_info"]
                    fields={name:value for name,value in meta.items() if name.startswith("spec_") or name=="completion_tokens"}
                    if fields:
                        with (SpecLogPath(os.environ["GO2_CASE"])/f"mtp-{dist.get_rank()}.jsonl").open("a") as log:
                            log.write(dump_spec_metrics(fields)+"\\n")
                finish_reason_type = FinishReasonTypeEnum.from_str(output["meta_info"]["finish_reason"]["type"])''')
edit("code/resume.py",'''    directory=ROOT/"cases"
    if gate_only:''','''    directory=ROOT/"cases"
    if os.environ.get("GO2_FAST_PROFILE"):
        directory=directory/"fast"/os.environ["GO2_FAST_PROFILE"]
    if gate_only:''')
edit("code/go2_measure.py",'''    from position_audit import verify
    position=verify(data)''','''    from position_audit import verify
    position=verify(data)
    if os.environ.get("GO2_FAST_MTP")=="1":
        from fast_mtp_snapshot import capture
        capture(data,step)''')
edit("code/retrieve_gpu.py","backend.batch_search=serialized","""if os.environ.get("GO2_FAST_BATCH_RETRIEVAL")=="1":
    from fast_retrieval_batch import RetrievalBatcher
    backend.batch_search=RetrievalBatcher(serialized)
else:
    backend.batch_search=serialized""")
edit("code/resume.py",'    if re.search(r"AF_UNIX|ninja','    if re.search(r"MTP_PRECONDITION_UNAVAILABLE|AF_UNIX|ninja')
Path("proof/FAST_RUNTIME.patch").write_text("".join(parts))
