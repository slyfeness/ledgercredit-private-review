    def _reconcile_qwen35(
        self,
        processing_class: PreTrainedTokenizerBase | ProcessorMixin,
        add_generation_prompt: bool,
        include_final_eos: bool = True,
    ) -> None:
        """Reconcile the accumulated token buffer with the stock Qwen3.5 text template."""
        messages = [msg.model_dump(exclude_none=True) for msg in self.messages]
        tools = [tool.model_dump() for tool in self.tool_schemas] if self.tool_schemas else None
        tokenizer = processing_class.tokenizer if isinstance(processing_class, ProcessorMixin) else processing_class
        rendered = tokenizer.apply_chat_template(
            messages, tools=tools, add_generation_prompt=add_generation_prompt, tokenize=False,
            **self.chat_template_kwargs,
        )
        encoding = tokenizer(rendered, add_special_tokens=False, return_offsets_mapping=True)
        ids = encoding["input_ids"]
        marker = "<|im_start|>assistant\n"
        role_end = "<|im_end|>"
        body_start = "<think>\n"
        if self.chat_template_kwargs.get("enable_thinking") is False:
            body_start += "\n</think>\n\n"
        blocks = list(re.finditer(re.escape(marker) + r"(.*?)" + re.escape(role_end), rendered, re.DOTALL))
        assistants = [index for index, message in enumerate(messages) if message["role"] == "assistant"]
        if len(blocks) != len(assistants):
            raise ValueError("Qwen3.5 chat template produced unexpected assistant delimiters")
        generated_ranges = []
        for block, index in zip(blocks, assistants, strict=True):
            if index < self.initial_message_count:
                continue
            body_position = block.start(1)
            if block[1].startswith(body_start):
                body_position += len(body_start)
            block_end = block.end()
            if index == len(messages) - 1 and not include_final_eos:
                block_end -= len(role_end)
            generated_ranges.append((body_position, block_end))

        def common_prefix(left, right):
            for pos, (a, b) in enumerate(zip(left, right)):
                if a != b:
                    return pos
            return min(len(left), len(right))

        prior = self.input_ids[0].tolist()
        shared = common_prefix(prior, ids)
        self.input_ids = torch.cat((self.input_ids[:, :shared], self.input_ids.new_tensor([ids[shared:]])), dim=-1)
        self.attention_mask = self.attention_mask.new_ones(self.input_ids.shape)
        self.position_ids = self._get_position_ids(processing_class, self.input_ids, self.attention_mask, {})
        if self.canonical_initial_ids is None:
            raise ValueError("Missing original Qwen3.5 prompt")
        prompt_end = common_prefix(self.canonical_initial_ids[0].tolist(), ids)
        mask = [
            i >= prompt_end and end > start and any(end > a and start < b for a, b in generated_ranges)
            for i, (start, end) in enumerate(encoding["offset_mapping"])
        ]
        self.loss_mask = self.loss_mask.new_tensor([mask])
        self.prompt_ids = self.input_ids[..., :prompt_end]
        self.prompt_attention_mask = self.attention_mask[..., :prompt_end]
        self.prompt_position_ids = self.position_ids[..., :prompt_end]
        self.prompt_loss_mask = self.loss_mask[..., :prompt_end]

    def _canonical_text(self) -> bool:
        return self.canonical_qwen35 and not any(self.multi_modal_data.values())
