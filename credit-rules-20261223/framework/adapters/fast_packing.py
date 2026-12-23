"""Add explicit sequence boundaries to Qwen3.5 training-only packed forwards."""
import inspect
from dataclasses import dataclass
from textwrap import dedent

import torch
from transformers.models.qwen3_5 import modeling_qwen3_5 as qwen


@dataclass(frozen=True)
class PackedLayout:
    spans: tuple
    offsets: torch.Tensor
    cpu_offsets: torch.Tensor

    @classmethod
    def from_lengths(cls,lengths,device):
        endpoints=[0]
        for length in lengths:
            if length<1:
                raise ValueError("Packed sequences must contain tokens")
            endpoints.append(endpoints[-1]+length)
        spans=tuple(zip(endpoints[:-1],endpoints[1:]))
        host=torch.tensor(endpoints,dtype=torch.int32)
        return cls(spans,host.to(device),host)


def packed_conv(projected,weight,bias,activation,layout):
    from fla.modules.causal_conv1d import causal_conv1d
    convolved,_=causal_conv1d(
        x=projected.transpose(1,2).contiguous(),weight=weight.squeeze(1),bias=bias,
        activation=activation,cu_seqlens=layout.offsets,cu_seqlens_cpu=layout.cpu_offsets,
    )
    return convolved.transpose(1,2)


def packed_sdpa(module,query,key,value,mask,layout,**kwargs):
    from transformers.integrations.sdpa_attention import sdpa_attention_forward
    if query.size(0)!=1 or query.size(2)!=layout.spans[-1][1] or mask is not None:
        raise ValueError("Unexpected axes or padding mask in packed attention")
    outputs=[]
    for begin,end in layout.spans:
        result,_=sdpa_attention_forward(
            module,query[:,:,begin:end],key[:,:,begin:end],value[:,:,begin:end],
            attention_mask=None,**kwargs,
        )
        outputs.append(result)
    return torch.cat(outputs,dim=1),None


def rewrite(cls,replacements):
    original=inspect.getsource(inspect.unwrap(cls.forward))
    code=dedent(original)
    start=code.index("def forward(")
    code=code[start:]
    for old,new in replacements:
        if code.count(old)!=1:
            raise ValueError(f"Packed adapter source guard failed for {cls.__name__}: {old!r} appears {code.count(old)} times")
        code=code.replace(old,new,1)
    ns=dict(vars(qwen),packed_conv=packed_conv,packed_sdpa=packed_sdpa)
    exec(compile(code,inspect.getfile(cls),"exec"),ns)
    # Preserve the original normal path and the explicit packing marker.
    return cls.forward,ns["forward"]


def install():
    """Only installed in the equivalence process or an explicitly selected FAST worker."""
    if getattr(qwen.Qwen3_5GatedDeltaNet.forward,"_go2_packed",False):
        return
    linear,linear_packed=rewrite(qwen.Qwen3_5GatedDeltaNet,[
        ('attention_mask: torch.Tensor | None = None,\n',
         'attention_mask: torch.Tensor | None = None,\n        packed_layout=None,\n'),
        ('if self.causal_conv1d_fn is not None:', '''if packed_layout is not None:
            if cache_params is not None or self.chunk_gated_delta_rule.__module__.split(".")[0]!="fla":
                raise ValueError("Packed linear attention needs FLA and a cache-free forward")
            if self.causal_conv1d_fn is None:
                mixed_qkv=torch.cat([
                    F.silu(self.conv1d(mixed_qkv[:,:,i:j])[:,:,:j-i])
                    for i,j in packed_layout.spans
                ],dim=-1)
            else:
                mixed_qkv=packed_conv(mixed_qkv,self.conv1d.weight,self.conv1d.bias,self.activation,packed_layout)
        elif self.causal_conv1d_fn is not None:'''),
        ('initial_state=None,\n            output_final_state=cache_params is not None,\n            use_qk_l2norm_in_kernel=True,',
         '''initial_state=None,
            output_final_state=cache_params is not None,
            use_qk_l2norm_in_kernel=True,
            **({} if packed_layout is None else {
                "cu_seqlens":packed_layout.offsets, "cu_seqlens_cpu":packed_layout.cpu_offsets,
            }),'''),
    ])
    full,full_packed=rewrite(qwen.Qwen3_5Attention,[
        ('attn_output, attn_weights = attention_interface(', '''layout=kwargs.pop("packed_layout")
    def attend(*args,**options):
        return packed_sdpa(*args,layout=layout,**options)
    attn_output, attn_weights = attend('''),
    ])
    decoder,decoder_packed=rewrite(qwen.Qwen3_5DecoderLayer,[
        ('cache_params=past_key_values,\n            attention_mask=attention_mask,',
         'cache_params=past_key_values,\n            attention_mask=attention_mask,\n            packed_layout=kwargs["packed_layout"],'),
    ])
    # Use the existing model forward (including its input normalization and layer kwargs).
    def select(normal,packed):
        def forward(self,*args,**kwargs):
            return (packed if kwargs.get("packed_layout") is not None else normal)(self,*args,**kwargs)
        forward._go2_packed=True
        return forward
    qwen.Qwen3_5GatedDeltaNet.forward=select(linear,linear_packed)
    qwen.Qwen3_5Attention.forward=select(full,full_packed)
    qwen.Qwen3_5DecoderLayer.forward=select(decoder,decoder_packed)
