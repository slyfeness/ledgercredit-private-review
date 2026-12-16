"""Torch gather/scatter for the existing rmpad path when flash-attn is unavailable."""
import torch
from einops import rearrange


def index_first_axis(tensor,indices):
    return tensor.index_select(0,indices)


def unpad_input(tensor,attention_mask):
    keep=attention_mask.bool()
    lengths=keep.sum(dim=-1,dtype=torch.int32)
    indices=keep.flatten().nonzero().flatten()
    cumulative=torch.nn.functional.pad(lengths.cumsum(0,dtype=torch.int32),(1,0))
    packed=tensor.reshape(-1,*tensor.shape[2:]).index_select(0,indices)
    return packed,indices,cumulative,int(lengths.max()),lengths


def pad_input(hidden_states,indices,batch,seqlen):
    dense=hidden_states.new_zeros((batch*seqlen,*hidden_states.shape[1:]))
    return dense.index_copy(0,indices,hidden_states).reshape(batch,seqlen,*hidden_states.shape[1:])


def pack_positions(positions,indices):
    if positions.ndim==3:
        return index_first_axis(rearrange(positions,"c b s -> (b s) c"),indices).transpose(0,1).unsqueeze(1)
    return index_first_axis(positions.flatten(),indices)[None,:]


def batch_layout(attention_mask,positions,cu_seqlens):
    from fast_packing import PackedLayout
    lengths=attention_mask.sum(dim=-1,dtype=torch.int64).tolist()
    result=PackedLayout.from_lengths(lengths,positions.device)
    assert torch.equal(cu_seqlens,result.offsets),"wrong packed sequence boundaries"
    for begin,end in result.spans:
        expected=torch.arange(end-begin,device=positions.device)
        if not torch.equal(positions[...,begin:end],expected.expand_as(positions[...,begin:end])):
            raise ValueError("GO2_NUMERIC_STOP mRoPE packed positions fail sequential check")
    return result
