# 位置张量的构造和使用

下列行号来自本次诊断使用的 CW 工作副本。B 的配置分支在 rollout 中多占两行，A/C 运行时该处以下的行号减 2。

## work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py

SHA-256 `2ffc03ad2828e1b1b2840efe545466b9e1141ea3fbfd2a30aa5da11179a8ebce`

```
 1322              padding_side="left",
 1323          )
 1324          if prompt_ids.shape[-1] < self.config.prompt_length:
```

```
 1335          if prompt_attention_mask.shape[-1] < self.config.prompt_length:
 1336              prompt_attention_mask = pad_sequence_to_length(
 1337                  prompt_attention_mask, self.config.prompt_length, 0, left_pad=True
```

```
 1357              prompt_position_ids = pad_sequence_to_length(
 1358                  prompt_position_ids, self.config.prompt_length, 0, left_pad=True
 1359              )
 1360  
 1361          # padding response_position_ids
 1362          if response_position_ids[0].dim() == 2:
 1363              # if response_position_ids is a 2D tensor
 1364              # e.g. from qwen2vl, response_position_ids.shape = (3, seq_len)
 1365              transposed_response_position_ids = [p.transpose(0, 1) for p in response_position_ids]
 1366              response_position_ids = pad_sequence(
 1367                  transposed_response_position_ids, batch_first=True, padding_value=0, padding_side="left"
 1368              )
 1369              response_position_ids = response_position_ids.transpose(1, 2)
 1370          else:
 1371              response_position_ids = pad_sequence(response_position_ids, batch_first=True, padding_value=0)
 1372          if response_position_ids.shape[-1] < self.config.response_length:
 1373              response_position_ids = pad_sequence_to_length(response_position_ids, self.config.response_length, 0)
```

## work/CW-GRPO/verl/workers/actor/dp_actor.py

SHA-256 `3bc73882c7aa035ce02e12efa3ca7768a36f9fd40f19bc8c8d2503570568b1de`

```
  110              input_ids = micro_batch["input_ids"]
  111              batch_size, seqlen = input_ids.shape
  112              attention_mask = micro_batch["attention_mask"]
  113              position_ids = micro_batch["position_ids"]
  114              entropy = None
  115              if position_ids.dim() == 3:  # qwen2vl mrope
  116                  position_ids = position_ids.transpose(0, 1)  # (bsz, 4, seqlen) -> (4, bsz, seqlen)
```

```
  250              else:  # not using rmpad and no ulysses sp
  251                  extra_args = {}
  252                  if self.use_fused_kernels:
  253                      extra_args["temperature"] = temperature
  254                      extra_args["return_dict"] = True
  255  
  256                  output = self.actor_module(
  257                      input_ids=input_ids,
  258                      attention_mask=attention_mask,
  259                      position_ids=position_ids,
  260                      **multi_modal_inputs,
  261                      use_cache=False,
  262                      **extra_args,
  263                  )  # prevent model thinks we are generating
```

