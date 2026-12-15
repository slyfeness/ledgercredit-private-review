"""Only the requested smoke exceptions. These functions never start a model."""
import os,types,hashlib
from pathlib import Path

def empty_eg():
    path=Path(os.environ['base'])/'deliver/CODE/eg_recipe.py'
    sha=next(x.split()[0] for x in (path.parents[1]/'SHA256SUMS').read_text().splitlines() if x.endswith('  CODE/eg_recipe.py'))
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    src=path.read_text()
    for old,new in [('if K<=0 or','if K<0 or'),('r.append(len(delta[-1])/K)','r.append(len(delta[-1])/K if K else 0.)')]:
        assert src.count(old)==1
        src=src.replace(old,new)
    obj=types.ModuleType('smoke_only_eg')
    exec(compile(src,'smoke_only_eg','exec'),obj.__dict__)
    return obj

def deep_reward(correct,format_ok,retrieval_count):
    """Appendix C.5, use number of actual retrieval actions, not text occurrences."""
    if type(retrieval_count)!=int or retrieval_count<0:raise ValueError('actual search count required')
    if type(correct)!=bool or type(format_ok)!=bool:raise ValueError('boolean scoring fields required')
    if correct:return 1-.1*min(5,retrieval_count)
    return .1 if format_ok else 0.

def deep_on_cw(batch,verified):
    """Replace only the terminal reward in CW GRPO, before its standard advantage estimator."""
    import torch
    mask=batch.batch['response_mask'].bool()
    if len(verified)!=len(mask):raise ValueError('score binding')
    rewards=torch.zeros_like(mask,dtype=torch.float32)
    for i,score in enumerate(verified):
        if score['uid']!=batch.non_tensor_batch['uid'][i] or score['row']!=i:raise ValueError('score binding')
        rewards[i,torch.where(mask[i])[0][-1]]=deep_reward(score['correct'],score['format_ok'],score['retrieval_count'])
    return rewards,{}

def cw_request(system,trace,model):
    return dict(model=model,messages=[dict(role='system',content=system),dict(role='user',content='Here is the trace:\n'+trace)],temperature=0.,chat_template_kwargs=dict(enable_thinking=False))
