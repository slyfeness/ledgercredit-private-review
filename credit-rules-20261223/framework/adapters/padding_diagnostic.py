"""Check whether the installed Qwen3.5 computes the same valid-token logits under left padding."""
import inspect
import json
import os
from pathlib import Path
import torch
from safetensors import safe_open
from transformers.models.qwen3_5 import Qwen3_5TextConfig
from transformers.models.qwen3_5 import modeling_qwen3_5 as impl

torch.manual_seed(20261216)
torch.set_num_threads(2)
model_root=next((Path(os.environ["b"])/"models").glob("Qwen3.5-4B--*"))
index=json.loads((model_root/"model.safetensors.index.json").read_text())["weight_map"]
embedding=next(key for key in index if key.endswith("embed_tokens.weight"))
pad=248044
with safe_open(model_root/index[embedding],framework="pt",device="cpu") as weights:
    actual=weights.get_slice(embedding)[pad:pad+1]
norm=actual.float().norm().item()
assert norm>0
cfg=Qwen3_5TextConfig(vocab_size=101,hidden_size=64,intermediate_size=160,num_hidden_layers=2,
                      num_attention_heads=2,num_key_value_heads=2,head_dim=32,linear_conv_kernel_dim=4,
                      linear_key_head_dim=16,linear_value_head_dim=16,linear_num_key_heads=2,
                      linear_num_value_heads=2,layer_types=["linear_attention","full_attention"],
                      pad_token_id=None,attention_dropout=0.,use_cache=False)
model=impl.Qwen3_5ForCausalLM(cfg).eval()
tokens=torch.tensor([[31,48,29,8,25,21,33,72,89]])
left=torch.nn.functional.pad(tokens,(19,0),value=0)
mask=left.ne(0).long()
pos=(mask.cumsum(1)-1).clamp_min(0)
shortpos=torch.arange(tokens.shape[-1])[None,:]
with torch.no_grad():
    unpadded=model(tokens,attention_mask=torch.ones_like(tokens),position_ids=shortpos,use_cache=False).logits
    padded=model(left,attention_mask=mask,position_ids=pos,use_cache=False).logits[:,-tokens.shape[-1]:]
    padded_twice=model(left.repeat(2,1),attention_mask=mask.repeat(2,1),
                       position_ids=pos.repeat(2,1),use_cache=False).logits[:1,-tokens.shape[-1]:]
    default=impl.apply_mask_to_padding_states(torch.ones(1,28,64),mask)
    two=impl.apply_mask_to_padding_states(torch.ones(2,28,64),mask.repeat(2,1))
    diff=(unpadded-padded).abs()
    diff2=(unpadded-padded_twice).abs()
    a=unpadded.log_softmax(-1).gather(-1,tokens[...,None]).squeeze(-1)
    b=padded.log_softmax(-1).gather(-1,tokens[...,None]).squeeze(-1)
row={"transformers_file":str(Path(inspect.getfile(impl))),
     "mask_source_line":inspect.getsourcelines(impl.apply_mask_to_padding_states)[1],
     "actual_4b_pad_embedding_norm":norm,"fixture_left_padding":19,"fixture_valid_tokens":9,
     "batch_one_masked_embed_remains_nonzero":bool(default[:,:19].abs().sum()>0),
     "batch_two_masked_embed_is_zero":bool(two[:,:19].abs().sum()==0),
     "batch_one_valid_logits_max_abs_delta":diff.max().item(),
     "batch_one_valid_logprob_mean_abs_delta":(a-b).abs().mean().item(),
     "batch_one_valid_logprob_max_abs_delta":(a-b).abs().max().item(),
     "batch_two_valid_logits_max_abs_delta":diff2.max().item()}
(root:=Path(os.environ["GO2_ROOT"])/"staging/PADDING_DIAGNOSTIC.json").write_text(json.dumps(row,indent=2)+"\n")
print(json.dumps(row,indent=2))
