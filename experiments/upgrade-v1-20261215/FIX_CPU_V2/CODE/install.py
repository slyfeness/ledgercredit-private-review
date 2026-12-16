"""Build V2 from the verified V1 isolated rollout tree. The historical patch files remain byte-identical."""
import difflib
import os
import shutil
from pathlib import Path

root=Path(os.environ["FIX_ROOT"])
v1=Path(os.environ["w"])/"fix-cpu-v1"
work=root/"work"
if not work.exists():
    shutil.copytree(v1/"work",work,symlinks=True,ignore=shutil.ignore_patterns("outputs","__pycache__"))
for source in sorted((v1/"patches").glob("*.patch")):
    if not source.name.startswith("03-"):
        shutil.copyfile(source,root/"patches"/source.name)

def write(rel,data):
    path=work/rel
    if path.is_symlink():
        path.unlink()
    path.write_text(data)
    if path.suffix==".py":
        compile(data,str(path),"exec")

def replace(source,pairs):
    for old,new in pairs:
        if source.count(old)!=1:
            raise ValueError(f"Patch anchor requires one match: {old[:125]!r}")
        source=source.replace(old,new)
    return source

cw="CW-GRPO/verl/"
schema_rel=cw+"workers/rollout/schemas.py"
rollout_rel=cw+"workers/rollout/sglang_rollout/sglang_rollout.py"
train_rel=cw+"trainer/ppo/ray_trainer.py"
audit_rel=cw+"workers/rollout/sampled_rollout_audit.py"

schema=(v1/"work"/schema_rel).read_text()
s=schema.index("    def _reconcile_qwen35(")
e=schema.index("    def get_generation_prompt_ids(",s)
schema=schema[:s]+(root/"code/qwen_tokens.inc").read_text()+schema[e:]
schema=replace(schema,[
    ("import re\n",""),
    ("    canonical_initial_ids: Optional[torch.Tensor] = None\n    initial_message_count: int = 0\n",
     "    qwen_pending_prompt_width: int = 0\n    qwen_tool_block_open: bool = False\n"
     "    qwen_audit: bool = False\n"
     "    sampled_turns: list[tuple[int, tuple[int, ...], tuple[float, ...] | None]] = Field(default_factory=list)\n"
     "    qwen_tool_ranges: list[tuple[int, int]] = Field(default_factory=list)\n"
     "    qwen_audit_record: dict = Field(default_factory=dict)\n"
     "    qwen_inference_logprobs: Optional[torch.Tensor] = None\n"),
    ('        values["initial_message_count"] = len(messages)\n',''),
    ('        if (\n            values.get("input_ids") is None',
     '        canonical = values.get("canonical_qwen35") and not any(multi_modal_data.values())\n'
     '        if (\n            canonical or values.get("input_ids") is None'),
    ('                add_generation_prompt=True,\n                tokenize=True,\n                return_dict=True,\n                chat_template_kwargs=chat_kwargs,',
     '                add_generation_prompt=not canonical,\n                tokenize=True,\n'
     '                return_dict=True,\n                chat_template_kwargs=chat_kwargs,'),
    ('        if values.get("canonical_qwen35") and not any(multi_modal_data.values()):\n'
     '            values["canonical_initial_ids"] = values["input_ids"].clone()\n',''),
    ("            self._reconcile_qwen35(processing_class, add_generation_prompt=True)\n            return self.input_ids.squeeze(0).tolist()", 
     "            return self._qwen_generation_ids(processing_class)"),
    ('        self.messages.append(Message(role="user", content=content))\n'
     '        if self._canonical_text():\n            self._reconcile_qwen35(processing_class, add_generation_prompt=False)\n            return\n',
     '        if self._canonical_text():\n            raise ValueError("Qwen3.5 search rollout does not allow a new user message")\n'
     '        self.messages.append(Message(role="user", content=content))\n'),
    ('        tool_calls: Optional[list[OpenAIFunctionToolCall]] = None,\n    ) -> None:\n'
     '        self.messages.append(Message(role="assistant", content=content, tool_calls=tool_calls))\n'
     '        if self._canonical_text():\n            self._reconcile_qwen35(processing_class, add_generation_prompt=False)\n            return\n',
     '        tool_calls: Optional[list[OpenAIFunctionToolCall]] = None,\n'
     '        sampled_logprobs: Optional[tuple[float, ...]] = None,\n    ) -> None:\n'
     '        message = Message(role="assistant", content=content, tool_calls=tool_calls)\n'
     '        if self._canonical_text():\n'
     '            if content_ids is None or content_ids.ndim != 2 or content_ids.shape[0] != 1:\n'
     '                raise ValueError("Qwen3.5 requires original SGLang sampled token IDs")\n'
     '            if not self.qwen_pending_prompt_width:\n'
     '                raise ValueError("Sampled Qwen3.5 IDs require an active generation prompt")\n'
     '            ids = tuple(content_ids[0].tolist())\n'
     '            start = self.input_ids.shape[-1]\n'
     '            if start + len(ids) > self.qwen_token_limit():\n'
     '                raise ValueError("Qwen3.5 engine returned IDs beyond the request budget")\n'
     '            self._update_input_ids(processing_class, content_ids.to(self.input_ids), attention_mask=True, loss_mask=True)\n'
     '            self.sampled_turns.append((start, ids, sampled_logprobs))\n'
     '            self.qwen_pending_prompt_width = 0\n'
     '            self.messages.append(message)\n'
     '            return\n'
     '        self.messages.append(message)\n'),
    ('        # We also handle the case when tool returns image',
     '        if self._canonical_text():\n'
     '            if self.qwen_pending_prompt_width or any(item.image or item.video for item in contents):\n'
     '                raise ValueError("Qwen3.5 text rollout got tool output during generation or non-text output")\n'
     '            self._qwen_append_tools(processing_class, [Message(role="tool", content=item.text or "") for item in contents])\n'
     '            return\n\n'
     '        # We also handle the case when tool returns image'),
    ('        if self._canonical_text():\n            self._reconcile_qwen35(processing_class, add_generation_prompt=False)\n'
     '            return\n\n        # We just passed',
     '        # We just passed'),
    ('        if self._canonical_text():\n            self._reconcile_qwen35(processing_class, add_generation_prompt=False,\n'
     '                                    include_final_eos=finish_reason_type != FinishReasonTypeEnum.LENGTH)\n'
     '        else:\n            self._remove_generation_prompt_ids_if_present()',
     '        if self._canonical_text():\n'
     '            self._qwen_drop_unused_prompt()\n'
     '            if self.qwen_tool_block_open:\n'
     '                self._update_input_ids(processing_class, self._qwen_boundary(processing_class), True, False)\n'
     '                self.qwen_tool_block_open = False\n'
     '            elif self.sampled_turns and finish_reason_type == FinishReasonTypeEnum.STOP and self.messages[-1].role == "assistant":\n'
     '                self._qwen_close_assistant(processing_class)\n'
     '            end = self.qwen_token_limit()\n'
     '            if self.prompt_ids.shape[-1] > end:\n'
     '                raise ValueError("Qwen3.5 initial prompt exceeds the model context")\n'
     '            if self.loss_mask[..., end:].any():\n'
     '                raise ValueError("Qwen3.5 finalization would truncate sampled IDs")\n'
     '            for field in ("input_ids", "attention_mask", "position_ids", "loss_mask"):\n'
     '                setattr(self, field, getattr(self, field)[..., :end])\n'
     '        else:\n            self._remove_generation_prompt_ids_if_present()'),
    ("        if self.tokenization_sanity_check_mode != TokenizationSanityCheckModeEnum.DISABLE:",
     "        if not self._canonical_text() and self.tokenization_sanity_check_mode != TokenizationSanityCheckModeEnum.DISABLE:"),
    ("        self.truncate_output_ids(processing_class)\n", 
     "        self.truncate_output_ids(processing_class)\n"
     "        if self._canonical_text():\n"
     "            self.qwen_audit_record, self.qwen_inference_logprobs = self.qwen_rollout_evidence()\n"),
])
write(schema_rel,schema)

rollout=(v1/"work"/rollout_rel).read_text()
rollout=replace(rollout,[
    ("                if prompt_length + 1 >= self.config.max_model_len:",
     "                token_limit = self.config.max_model_len\n"
     "                if _req._canonical_text():\n"
     "                    token_limit = min(token_limit, _req.qwen_token_limit())\n"
     "                if prompt_length + 1 >= token_limit:"),
    ('                output = await self._handle_engine_call(_req, request_sampling_params, image_data=image_data)\n'
     '                if self.config.skip_tokenizer_init:',
     '                output = await self._handle_engine_call(_req, request_sampling_params, image_data=image_data)\n'
     '                sampled_kwargs = {}\n'
     '                if _req.qwen_audit:\n'
     '                    from verl.workers.rollout.sampled_rollout_audit import read_sampled_logprobs\n'
     '                    sampled_kwargs["sampled_logprobs"] = read_sampled_logprobs(output, output["output_ids"])\n'
     '                if self.config.skip_tokenizer_init or _req._canonical_text():'),
    ("                        _req.add_assistant_message(\n                            self.processing_class,\n"
     "                            content=content,\n                            content_ids=content_ids,\n",
     "                        _req.add_assistant_message(\n                            self.processing_class,\n"
     "                            content=content,\n                            content_ids=content_ids,\n"
     "                            **sampled_kwargs,\n"),
    ("                                # since the content is updated, we just pass the content not content_ids\n"
     "                                self.processing_class,\n                                content=normed_content,\n"
     "                                tool_calls=parsed_tool_calls,\n",
     "                                self.processing_class,\n                                content=normed_content,\n"
     "                                tool_calls=parsed_tool_calls,\n"
     "                                content_ids=content_ids if _req._canonical_text() else None,\n"
     "                                **sampled_kwargs,\n"),
    ("        return await self._handle_engine_generate(generation_prompt_ids, sampling_params, image_data)\n", 
     "        if _req._canonical_text():\n"
     "            sampling_params = dict(sampling_params, logprobs=_req.qwen_audit or sampling_params.get(\"logprobs\", False))\n"
     "            max_total = _req.qwen_token_limit()\n"
     "            return await self._handle_engine_generate(generation_prompt_ids, sampling_params, image_data, max_total)\n"
     "        return await self._handle_engine_generate(generation_prompt_ids, sampling_params, image_data)\n"),
    ("        self, generation_prompt_ids: list[int], sampling_params: dict, image_data: Optional[list[Any]] = None\n    ) -> dict:\n"
     "        max_new_tokens = min(self.config.response_length, self.config.max_model_len - len(generation_prompt_ids) - 1)",
     "        self, generation_prompt_ids: list[int], sampling_params: dict, image_data: Optional[list[Any]] = None,\n"
     "        max_total_tokens: Optional[int] = None,\n    ) -> dict:\n"
     "        token_limit = min(self.config.max_model_len, max_total_tokens) if max_total_tokens is not None else self.config.max_model_len\n"
     "        max_new_tokens = min(self.config.response_length, token_limit - len(generation_prompt_ids) - 1)"),
    ('        return DataProto(\n            batch=batch,\n            non_tensor_batch=non_tensor_batch,\n        )',
     '        if any(req.qwen_audit for req in sorted_output_req_list):\n'
     '            if not all(req.qwen_audit for req in sorted_output_req_list):\n'
     '                raise ValueError("Expected one Qwen3.5 audit setting for the entire rollout batch")\n'
     '            values = [req.qwen_inference_logprobs.squeeze(0) for req in sorted_output_req_list]\n'
     '            padded = pad_sequence(values, batch_first=True, padding_value=0.)\n'
     '            batch["sampled_inference_log_probs"] = pad_sequence_to_length(\n'
     '                padded, pad_token_id=0., max_seq_len=response_ids.shape[-1]\n'
     '            ).to(tgt_device)\n'
     '            non_tensor_batch["sampled_rollout_audit"] = np.array([\n'
     '                {"request_id": req.request_id, **req.qwen_audit_record} for req in sorted_output_req_list\n'
     '            ], dtype=object)\n\n'
     '        return DataProto(\n            batch=batch,\n            non_tensor_batch=non_tensor_batch,\n        )'),
    ('        padding_req.rollout_log_probs = None\n',
     '        padding_req.rollout_log_probs = None\n'
     '        if padding_req.qwen_audit:\n'
     '            padding_req.qwen_audit_record = {"rounds": [], "tool_segments": []}\n'
     '            padding_req.qwen_inference_logprobs = torch.zeros_like(padding_response_ids, dtype=torch.float32)\n'),
    ('                canonical_qwen35=getattr(self.model_config.hf_config, "model_type", None) == "qwen3_5",\n',
     '                canonical_qwen35=getattr(self.model_config.hf_config, "model_type", None) == "qwen3_5",\n'
     '                qwen_audit=(os.environ.get("LEDGER_ROLLOUT_AUDIT", "1") == "1"\n'
     '                            and not prompts.meta_info.get("validate", False)\n'
     '                            and prompts.meta_info.get("do_sample", True)\n'
     '                            and self.model_config.hf_config.model_type == "qwen3_5"\n'
     '                            and not any((multi_modal_data or {}).values())),\n'),
])
anchor='_req.add_assistant_message(self.processing_class, content=content, content_ids=content_ids)'
assert rollout.count(anchor)==2
rollout=rollout.replace(anchor,'_req.add_assistant_message(self.processing_class, content=content, content_ids=content_ids, **sampled_kwargs)')
write(rollout_rel,rollout)
trainer=(v1/"work"/train_rel).read_text()
trainer=replace(trainer,[
    ('                    if bypass_recomputing_logprobs:  # Use `rollout_log_probs`',
     '                    if bypass_recomputing_logprobs and "sampled_inference_log_probs" in batch.batch.keys():\n'
     '                        raise ValueError("Sampled rollout audit requires independently recomputed training logprobs")\n'
     '                    if bypass_recomputing_logprobs:  # Use `rollout_log_probs`'),
    ('                            batch = batch.union(old_log_prob)\n                            if "rollout_log_probs"',
     '                            batch = batch.union(old_log_prob)\n'
     '                            if "sampled_inference_log_probs" in batch.batch.keys():\n'
     '                                from verl.workers.rollout.sampled_rollout_audit import logprob_diagnostics\n'
     '                                metrics.update(logprob_diagnostics(batch))\n'
     '                            if "rollout_log_probs"'),
])
write(train_rel,trainer)
write(audit_rel,(root/"code/sampled_rollout_audit.py").read_text())
paths=[schema_rel,rollout_rel,train_rel,audit_rel]
def diff(old_root,paths):
    output=[]
    for rel in paths:
        old=old_root/rel
        src=old.read_text().splitlines(True) if old.exists() else []
        output.extend(difflib.unified_diff(src,(work/rel).read_text().splitlines(True),
                        "a/"+rel if old.exists() else "/dev/null","b/"+rel,n=3))
    return "".join(output)
(root/"patches/V1_TO_V2.patch").write_text(diff(v1/"work",paths))
upgrade=Path(os.environ["w"])/"work"
changed_paths=paths+[
    cw+"workers/config/rollout.py",cw+"trainer/config/rollout/rollout.yaml",
    "verl-agent/verl/utils/dataset/rl_dataset.py",
]
(root/"patches/UPGRADE_TO_V2.patch").write_text(diff(upgrade,changed_paths))
print("V2_OVERLAY_PATCH",len(paths),"files; 6 accepted V1 patches copied verbatim")
