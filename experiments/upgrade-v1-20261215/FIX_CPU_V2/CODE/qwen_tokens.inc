    def _canonical_text(self) -> bool:
        return self.canonical_qwen35 and not any(self.multi_modal_data.values())

    def _qwen_template_ids(self, processing_class, messages, add_generation_prompt=False):
        # These canonical IDs are used for template deltas only. They never replace sampled IDs.
        tools = [tool.model_dump() for tool in self.tool_schemas] if self.tool_schemas else None
        return self._handle_apply_chat_template(
            processing_class, messages, multi_modal_data={}, tools=tools,
            add_generation_prompt=add_generation_prompt, tokenize=True,
            chat_template_kwargs=self.chat_template_kwargs,
        )

    def _qwen_delta(self, before, after, label):
        width = before.shape[-1]
        if not torch.equal(before, after[..., :width]):
            raise ValueError(f"Qwen3.5 template changes the {label} prefix; cannot append safely")
        return after[..., width:].to(self.input_ids)

    def _qwen_boundary(self, processing_class):
        tokenizer = getattr(processing_class, "tokenizer", processing_class)
        return self.input_ids.new_tensor([tokenizer.encode("<|im_end|>\n", add_special_tokens=False)])

    def _qwen_without_boundary(self, ids, boundary):
        width = boundary.shape[-1]
        if not torch.equal(ids[..., -width:], boundary.to(ids)):
            raise ValueError("Expected Qwen3.5 turn boundary at the end of the template")
        return ids[..., :-width]

    def _qwen_close_assistant(self, processing_class):
        if not self.sampled_turns:
            raise ValueError("Qwen3.5 assistant turn has no sampled IDs")
        boundary = self._qwen_boundary(processing_class)
        sampled = self.sampled_turns[-1][1]
        boundary_ids = tuple(boundary[0].tolist())
        # An EOS actually sampled by SGLang already belongs to the generated span.
        shared = next((n for n in range(len(boundary_ids), 0, -1) if sampled[-n:] == boundary_ids[:n]), 0)
        tail = boundary[..., shared:]
        if tail.numel():
            self._update_input_ids(processing_class, tail, attention_mask=True, loss_mask=False)

    def _qwen_append_tools(self, processing_class, new_messages):
        before = self._qwen_template_ids(processing_class, self.messages)
        after = self._qwen_template_ids(processing_class, self.messages + new_messages)
        boundary = self._qwen_boundary(processing_class)
        assistant_is_open = self.messages[-1].role == "assistant"
        if self.qwen_tool_block_open:
            before = self._qwen_without_boundary(before, boundary)
        after = self._qwen_without_boundary(after, boundary)
        add = self._qwen_delta(before, after, "tool return")
        # Verify the delta before writing any IDs or changing messages.
        if assistant_is_open:
            self._qwen_without_boundary(before, boundary)
            self._qwen_close_assistant(processing_class)
        self._update_input_ids(processing_class, add, attention_mask=True, loss_mask=False)
        self.messages.extend(new_messages)
        self.qwen_tool_block_open = True
        self.qwen_tool_ranges.append((self.input_ids.shape[-1] - add.shape[-1], self.input_ids.shape[-1]))

    def _qwen_generation_ids(self, processing_class):
        if not self.qwen_pending_prompt_width:
            if self.messages[-1].role == "assistant":
                raise ValueError("Qwen3.5 requires a tool return before another generation")
            before = self._qwen_template_ids(processing_class, self.messages)
            after = self._qwen_template_ids(processing_class, self.messages, add_generation_prompt=True)
            if self.qwen_tool_block_open:
                before = self._qwen_without_boundary(before, self._qwen_boundary(processing_class))
            add = self._qwen_delta(before, after, "generation prompt")
            if not add.numel():
                raise ValueError("Qwen3.5 generation prompt was empty")
            if self.qwen_tool_block_open:
                # Keep the closed tool block even if the generation prompt has no room to run.
                boundary = self._qwen_boundary(processing_class)
                if not torch.equal(add[..., :boundary.shape[-1]], boundary):
                    raise ValueError("Qwen3.5 tool block did not close before generation")
                self._update_input_ids(processing_class, boundary, attention_mask=True, loss_mask=False)
                add = add[..., boundary.shape[-1]:]
                self.qwen_tool_block_open = False
            self._update_input_ids(processing_class, add, attention_mask=True, loss_mask=False)
            self.qwen_pending_prompt_width = add.shape[-1]
            if not self.sampled_turns:
                self.prompt_ids = self.input_ids
                self.prompt_attention_mask = self.attention_mask
                self.prompt_position_ids = self.position_ids
                self.prompt_loss_mask = self.loss_mask
        return self.input_ids.squeeze(0).tolist()

    def _qwen_drop_unused_prompt(self):
        if self.qwen_pending_prompt_width and self.sampled_turns:
            end = self.input_ids.shape[-1] - self.qwen_pending_prompt_width
            if self.loss_mask[..., end:].any():
                raise ValueError("Qwen3.5 unused prompt overlaps sampled IDs")
            for field in ("input_ids", "attention_mask", "position_ids", "loss_mask"):
                setattr(self, field, getattr(self, field)[..., :end])
        self.qwen_pending_prompt_width = 0

    def qwen_token_limit(self):
        return min(self.max_model_len, self.prompt_ids.shape[-1] + self.max_response_len)

    def qwen_rollout_evidence(self):
        """Verify the actual training response against all native engine ID spans."""
        expected_mask = torch.zeros_like(self.response_loss_mask, dtype=torch.bool)
        inference = self.response_ids.new_zeros(self.response_ids.shape, dtype=torch.float32)
        prompt_width = self.prompt_ids.shape[-1]
        rounds = []
        for start, ids, logprobs in self.sampled_turns:
            offset = start - prompt_width
            end = offset + len(ids)
            if offset < 0 or end > self.response_ids.shape[-1]:
                raise ValueError("Qwen3.5 training response lost sampled IDs")
            restored = tuple(self.response_ids[0, offset:end].tolist())
            if restored != ids or expected_mask[..., offset:end].any():
                raise ValueError("Qwen3.5 training response differs from SGLang sampled IDs")
            expected_mask[..., offset:end] = True
            if self.qwen_audit:
                if logprobs is None or len(logprobs) != len(ids):
                    raise ValueError("Qwen3.5 is missing sampled inference logprobs")
                inference[0, offset:end] = inference.new_tensor(logprobs)
            rounds.append({"sampled": len(ids), "matched": len(ids)})
        if not torch.equal(expected_mask, self.response_loss_mask.bool()):
            raise ValueError("Qwen3.5 response loss mask differs from sampled token spans")
        retained_end = prompt_width + self.response_ids.shape[-1]
        return {
            "rounds": rounds,
            "tool_segments": [
                {"rendered": end - start, "retained": max(0, min(end, retained_end) - start)}
                for start, end in self.qwen_tool_ranges
            ],
        }, inference
