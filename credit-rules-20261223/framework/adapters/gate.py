"""Post-recompute audit. Only response_mask tokens contribute."""
import json, os
from pathlib import Path
import torch

def diagnostics(batch, audit, tokenizer, right=None):
    data=batch.batch
    mask=data['response_mask'].bool()
    left=data['sampled_inference_log_probs']
    if right is None:right=data['old_log_probs']
    delta=(left[mask].double()-right[mask].double()).abs()
    assert torch.isfinite(delta).all() and delta.numel()
    mean,p95,maximum=[float(v) for v in (delta.mean(),delta.quantile(.95),delta.max())]
    rows=[]
    coords=mask.nonzero()
    for j in torch.topk(delta,min(20,len(delta))).indices.tolist():
        i,k=coords[j].tolist()
        a=audit[i]
        [(turn,part)]=[(n,part) for n,part in enumerate(a['rounds'],1) if part['offset']<=k<part['offset']+part['sampled']]
        end=max([s['end'] for s in a['tool_segments'] if s['end']<=k],default=None)
        tid=int(data['responses'][i,k])
        rows.append(dict(batch_index=i,request_id=a['request_id'],round=turn,pos=k-part['offset']+1,
                         distance=None if end is None else k-end+1,sglang=float(left[i,k]),training=float(right[i,k]),
                         delta=float(delta[j]),token_id=tid,text=tokenizer.decode([tid],skip_special_tokens=False,clean_up_tokenization_spaces=False),
                         piece=tokenizer.convert_ids_to_tokens(tid) if hasattr(tokenizer,'convert_ids_to_tokens') else None))
    return dict(generated=len(delta),mean=mean,p95=p95,max=maximum,top20=rows,accepted=mean<=.03 and p95<=.15,
                unknown=sum(a.get('unknown',0) for a in audit),named=sum(a.get('named',0) for a in audit))

def check(batch, tokenizer, step):
    dest=Path(os.environ['GO2_CASE'])
    audit=batch.non_tensor_batch['sampled_rollout_audit'].tolist()
    report=diagnostics(batch,audit,tokenizer)
    report['step']=int(step)
    if os.environ.get("GO2_MODE")=="EG-GRPO":
        if 'eg_check_turn' not in batch.batch.keys():
            raise RuntimeError("EG audit missing request boundaries")
        from eg_sampling_shadow import check_values
        before=report
        report=diagnostics(batch,audit,tokenizer,right=batch.batch['eg_check_logp'])
        report['step']=int(step)
        report['raw_diagnostics']=before
        check_values(batch,report)
    name=dest/f'delta-{step}.json'
    tmp=name.with_suffix('.tmp')
    tmp.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    tmp.replace(name)
    if (os.environ.get("GO2_RMPAD_NOW")=="1" or (dest.parent.name=='CW-GRPO-base-4B' and step==1)) and not report['accepted']:
        raise FloatingPointError('PADMASK_NUMERIC_STOP')
