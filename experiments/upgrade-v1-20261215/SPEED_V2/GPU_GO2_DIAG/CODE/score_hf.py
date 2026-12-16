import sys,os,json
if sys.argv[1:]==['D']:
    # Native HF PyTorch path for the fp32 reference. Do not allow optional low-precision kernels.
    sys.path[:]=[p for p in sys.path if '/fla_overlay_20261211/' not in p]
    os.environ['TRITON_F32_DEFAULT']='ieee'
    os.environ['NVIDIA_TF32_OVERRIDE']='0'
import torch
from pathlib import Path
from exact_tokens import read,selected,emit,folder
from transformers import AutoModelForImageTextToText
def protected(key):
    return key.endswith(('A_log','dt_bias')) or ('norm' in key.lower() and key.endswith('weight'))
@torch.inference_mode()
def main(tag):
    assert tag in ['D','E'] and torch.cuda.device_count()==1
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    torch.set_float32_matmul_precision('highest')
    if tag=='D':
        # HF repeat_kv + native efficient SDPA avoids a full L x L float matrix in GQA math.
        import transformers.integrations.sdpa_attention as sdpa
        sdpa.use_gqa_in_sdpa=lambda attention_mask,key: False
        torch.backends.cuda.enable_math_sdp(False)
    model_path=next((Path(os.environ['b'])/'models').glob('Qwen3.5-4B--*'))
    model=AutoModelForImageTextToText.from_pretrained(model_path,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa').eval()
    if tag=='E':
        for key,p in model.named_parameters():
            if not protected(key):
                p.data=p.data.bfloat16()
    model.to('cuda')
    params={key:str(p.dtype) for key,p in model.named_parameters()}
    assert all(dtype==('torch.float32' if tag=='D' or protected(key) else 'torch.bfloat16') for key,dtype in params.items())
    assert any(key.endswith('A_log') for key in params)
    (folder/(tag+'-dtypes.json')).write_text(json.dumps(params,indent=2)+'\n')
    layer=next(m for m in model.modules() if hasattr(m,'chunk_gated_delta_rule') and hasattr(m,'A_log'))
    print('BACKEND',layer.chunk_gated_delta_rule.__module__,layer.chunk_gated_delta_rule.__name__,layer.A_log.dtype,layer.norm.weight.dtype,flush=True)
    for k in selected():
        if (folder/f'{k}.{tag}.pt').exists():continue
        _,ids,pos,prompt,ix=read(k)
        n=ids.numel()
        # D/E use native unpadded sequence coordinates. C retains the rollout tensor unchanged.
        assert pos.shape[-1]==n
        inputs=ids[None].to('cuda')
        # One full unpadded forward, project only rows immediately preceding sampled tokens.
        hidden=model.model(input_ids=inputs,position_ids=torch.arange(n,device='cuda')[None],attention_mask=None,use_cache=False,return_dict=True).last_hidden_state
        assert hidden.dtype==(torch.float32 if tag=='D' else torch.bfloat16)
        scores=[]
        for sub in ix.to('cuda').split(256):
            logits=model.lm_head(hidden[0,sub-1]).float()
            scores.append(logits.log_softmax(-1).gather(1,inputs[0,sub,None]).squeeze(1).cpu())
            del logits
        del hidden
        emit(k,tag,ids,ix,torch.cat(scores),dict(prompt=prompt,tf32=False,sdpa=True,padding=0))
if __name__=='__main__':
    main(sys.argv[1])
