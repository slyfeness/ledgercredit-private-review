"""CPU check of packed layout routing with per-sequence PyTorch kernels."""
import json
from pathlib import Path
import torch
import fast_packing as pack
from transformers.models.qwen3_5 import Qwen3_5TextConfig
from transformers.models.qwen3_5.modeling_qwen3_5 import Qwen3_5ForCausalLM,torch_chunk_gated_delta_rule

torch.set_num_threads(2)
torch.manual_seed(20261216)
cfg=Qwen3_5TextConfig(vocab_size=101,hidden_size=64,intermediate_size=160,num_hidden_layers=2,
                      num_attention_heads=2,num_key_value_heads=2,head_dim=32,linear_conv_kernel_dim=4,
                      linear_key_head_dim=16,linear_value_head_dim=16,linear_num_key_heads=2,
                      linear_num_value_heads=2,layer_types=["linear_attention","full_attention"],
                      pad_token_id=None,attention_dropout=0.,use_cache=False)
model=Qwen3_5ForCausalLM(cfg).eval()
first=torch.tensor([[13,27,39,51,44,72,22]])
second=torch.tensor([[19,4,7,88,42,22,14,10,51]])
layout=pack.PackedLayout.from_lengths([first.shape[-1],second.shape[-1]],"cpu")
pos=[torch.arange(x.size(-1))[None,:] for x in (first,second)]

def conv_stub(x,w,b,a,layout):
    k=w.shape[-1]
    return torch.cat([torch.nn.functional.silu(torch.nn.functional.conv1d(
        x[:,:,i:j],w,b,padding=k-1,groups=w.shape[0])[:,:,:j-i]) for i,j in layout.spans],dim=-1)

def chunk_stub(q,k,v,g,beta,cu_seqlens=None,cu_seqlens_cpu=None,**kwargs):
    if cu_seqlens is None:
        return torch_chunk_gated_delta_rule(q,k,v,g,beta,**kwargs)
    cu=cu_seqlens_cpu.tolist()
    out=[torch_chunk_gated_delta_rule(q[:,i:j],k[:,i:j],v[:,i:j],g[:,i:j],beta[:,i:j],**kwargs)[0]
         for i,j in zip(cu[:-1],cu[1:])]
    return torch.cat(out,dim=1),None
chunk_stub.__module__="fla.testing"
for layer in model.modules():
    if hasattr(layer,"chunk_gated_delta_rule"):
        layer.chunk_gated_delta_rule=chunk_stub
pack.packed_conv=conv_stub
with torch.inference_mode():
    expected=torch.cat([model(x,position_ids=p,use_cache=False).logits
                        for x,p in zip((first,second),pos)],dim=1)
    pack.install()
    actual=model(torch.cat((first,second),dim=1),
                 position_ids=torch.cat(pos,dim=1)[None,:].expand(3,-1,-1),
                 packed_layout=layout,use_cache=False).logits
    delta=(actual-expected).abs().max().item()
assert delta<=1e-6
res={"layout":layout.cpu_offsets.tolist(),"effective_logit_max_abs":delta,
     "scope":"CPU plumbing uses separate PyTorch kernels at boundaries. FLA real kernel equivalence requires GPU."}
Path("proof/PACK_CPU.json").write_text(json.dumps(res,indent=2)+"\n")
print(res)
