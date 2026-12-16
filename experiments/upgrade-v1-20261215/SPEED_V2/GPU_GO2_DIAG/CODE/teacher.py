import os, torch
from exact_tokens import selected,read,emit,folder
async def score(engine,disable):
    tag='B_off' if disable else 'B_on'
    assert bool(engine.server_args.disable_radix_cache)==disable
    for k in selected():
        if (folder/f'{k}.{tag}.pt').exists():continue
        _,ids,pos,prompt,ix=read(k)
        start=prompt-1
        out=await engine.async_generate(prompt=None,input_ids=ids.tolist(),sampling_params=dict(max_new_tokens=0,temperature=1.,top_p=1.,top_k=-1),return_logprob=True,logprob_start_len=start)
        meta=out['meta_info']
        rows=meta['input_token_logprobs']
        assert len(rows)==len(ids)-start and rows[0][0] is None
        assert all(t[1]==int(v) for t,v in zip(rows,ids[start:],strict=True)),(tag,k,'teacher forcing ID mismatch')
        assert not out.get('output_ids')
        vals=torch.tensor([rows[int(u)-start][0] for u in ix],dtype=torch.float32)
        emit(k,tag,ids,ix,vals,dict(prompt=prompt,disabled=disable,logprob_start_len=start,checked_ids=len(rows),cached_tokens=meta.get('cached_tokens'),prompt_tokens=meta.get('prompt_tokens'),completion_tokens=meta.get('completion_tokens')))
