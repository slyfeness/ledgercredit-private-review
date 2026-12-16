# GiGPO 位置路径排查

冻结启动配置选择 vLLM。纯文本观测在 rollout_loop.py 中按 attention_mask 建立从 0 开始的位置，补齐在 prompt 左侧。vLLM 的响应 ID 和原生长度掩码由左到右填入，位置张量从末尾 prompt 位置连续加 1。有效位置与响应对齐。三轴分支仅扩展同一增量。保留 GiGPO 源码。

```
153             )  # (3, seq_length)
154             valid_mask = attention_mask[0].bool()
155             text_position_ids = torch.ones((1, len(input_ids[0])), dtype=torch.long)
156             text_position_ids[0, valid_mask] = torch.arange(valid_mask.sum().item())
157             position_ids = [torch.cat((text_position_ids, vision_position_ids), dim=0)]  # (1, 4, seq_length)
158         else:
159             position_ids = compute_position_id_with_mask(attention_mask)
160 
161         raw_prompt_ids = self.tokenizer.encode(raw_prompt, add_special_tokens=False)
```

```
361         delta_position_id = torch.arange(1, response_length + 1, device=position_ids.device)
362         delta_position_id = delta_position_id.unsqueeze(0).expand(batch_size, -1)
363         if position_ids.dim() == 3:  # qwen2vl mrope (batch size, 4, seq len)
364             delta_position_id = delta_position_id.view(batch_size, 1, -1).expand(batch_size, position_ids.size(1), -1)
365 
366         # TODO(sgm): fix position_ids on right_pad
367         # prompt: left pad + response: right pad
368         # attention_mask: [0,0,0,0,1,1,1,1, | 1,1,1,0,0,0,0,0]
369         # position_ids:   [0,0,0,0,0,1,2,3, | 4,5,6,7,8,9,10,11]
370         response_position_ids = position_ids[..., -1:] + delta_position_id
371         position_ids = torch.cat([position_ids, response_position_ids], dim=-1)
372         native_lengths = torch.tensor([len(ids) for ids in native_id_rows], device=response.device)
373         native_ids = pad_2d_list_to_length(native_id_rows, self.pad_token_id,
374                                            max_length=self.config.response_length).to(response.device)
375         # Ground response padding in engine-returned lengths, including stops without EOS.
376         response_attention_mask = (torch.arange(response_length, device=response.device)[None,:]
377                                    < native_lengths[:,None]).to(attention_mask.dtype)
378         attention_mask = torch.cat((attention_mask, response_attention_mask), dim=-1)
```

