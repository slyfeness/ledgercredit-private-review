"""M7 bridge to the existing native HF pilot's real optimizer loop.

The historical pilot loss is unchanged. This path injects an actual sampled-old
PPO ratio, with no TIS multiplier and no reference-policy/old-policy conflation.
"""
from functools import partial
import hashlib
import importlib.util
import json
from pathlib import Path

import torch


def ppo_loss(current, sampled, advantages, mask, *, global_token_count, world_size,
             loss_denominator=None, epsilon=.2, reference_logprobs=None, kl_coefficient=0.):
    if current.ndim!=1 or not current.is_floating_point():raise ValueError('one-dimensional logprob tensor required')
    if any(v.shape!=current.shape for v in (sampled,advantages,mask)):raise ValueError('shape mismatch')
    if not bool(((mask==0)|(mask==1)).all()):raise ValueError('binary generation mask required')
    mask=mask.bool();count=int(mask.sum());denom=loss_denominator or global_token_count
    if type(denom) is not int or denom<=0 or count>global_token_count or world_size<1:raise ValueError('invalid fixed global denominator')
    if not 0<=epsilon<=1 or kl_coefficient<0:raise ValueError('invalid objective configuration')
    c=current[mask];old=sampled.detach().to(current)[mask];a=advantages.detach().to(current)[mask]
    if not bool(torch.isfinite(c).all() & torch.isfinite(old).all() & torch.isfinite(a).all()):raise ValueError('nonfinite active values')
    difference=c-old;ratio=difference.exp()
    if not bool(torch.isfinite(ratio).all()):raise ValueError('nonfinite importance ratio')
    numerator=-torch.minimum(ratio*a,ratio.clamp(1-epsilon,1+epsilon)*a).sum()
    kl=torch.zeros((),device=current.device,dtype=current.dtype)
    if kl_coefficient:
        if reference_logprobs is None or reference_logprobs.shape!=current.shape:raise ValueError('independent reference required for KL')
        d=reference_logprobs.detach().to(current)[mask]-c
        kl=(d.exp()-d-1).sum()
        if not bool(torch.isfinite(kl)):raise ValueError('nonfinite reference KL')
        numerator=numerator+kl_coefficient*kl
    # Compatibility metrics consumed by the existing run_update; no extra TIS.
    return dict(loss=numerator*world_size/denom,loss_numerator=numerator,
                sampling_logprob_difference=difference.detach(),tis_weights=torch.ones_like(c),
                tis_clipped=torch.zeros_like(c,dtype=torch.bool),
                ratio=ratio.detach(),reference_kl=kl.detach(),
                diagnostics={'old_logprob_source':'native_sampled_policy','reference_policy_distinct':True})


class LocalCollective:
    rank=0;world=1;device=torch.device('cpu')
    def __init__(self,device='cpu'):self.device=torch.device(device)
    def sum(self,value):return torch.as_tensor(value)
    def maximum(self,value):return torch.as_tensor(value)
    def barrier(self):pass


def native_records(traces,scores,denominator):
    from .core import native_binding,build_trace
    if scores.get('trajectory_ids')!=[t['id'] for t in traces] or scores.get('input_binding')!=native_binding(traces):
        raise ValueError('score receipt does not bind this ordered native batch')
    records=[];count=0
    for trace,axis in zip(traces,scores['token_advantages']):
        rebuilt=build_trace(trace['query_id'],trace['id'],trace['rounds'],outcome=trace['outcome'],
                            policy_id=trace['policy_id'],horizon=scores['config']['horizon'],question=trace.get('question'))
        if trace['layout']!=rebuilt['layout'] or trace['stages']!=rebuilt['stages']:
            raise ValueError('cached token coordinates, logprobs or stages disagree with original native rounds')
        if len(axis)!=len(trace['layout']['response_mask']):raise ValueError('native credit axis mismatch')
        for span in trace['layout']['spans']:
            offsets=span['action_offsets'];count+=len(offsets)
            records.append(dict(span,trajectory_id=trace['id'],query_id=trace['query_id'],
                action_advantages=torch.tensor([axis[span['axis_start']+i] for i in offsets],dtype=torch.float32),
                action_mask=torch.ones(len(offsets),dtype=torch.bool)))
    if count!=sum(s['n_gen'] for t in traces for s in t['stages']):raise ValueError('native action count mismatch')
    return dict(records=records,global_token_count=count,loss_denominator=denominator)


def load_pilot(path=None):
    path=Path(path) if path else Path(__file__).resolve().parents[3]/'scripts'/'hf_pilot_train.py'
    spec=importlib.util.spec_from_file_location('ledger_framework_existing_pilot',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def state_digest(model):
    h=hashlib.sha256()
    for name,t in sorted(model.state_dict().items()):
        h.update(name.encode());h.update(str(t.dtype).encode());h.update(str(tuple(t.shape)).encode())
        h.update(t.detach().cpu().contiguous().view(torch.uint8).numpy().tobytes())
    return h.hexdigest()


def update(traces,scores,model,optimizer,cfg,*,output,policy_id,update_index=1,collective=None,pilot_path=None):
    """Only caller-bound sampled policy records are trainable. Saves full state.

    Historical text-only traces must be replayed via score-only mode. A caller
    loading external native traces must bind policy_id to its loaded checkpoint.
    """
    if any(t['policy_id']!=policy_id for t in traces):raise ValueError('sampled policy identity mismatch')
    if any(t.get('on_policy') is not True for t in traces):raise ValueError('historical replay is not on-policy training')
    if collective is not None and collective.world!=1:
        raise ValueError('this checkpoint bridge is single-rank; use a reviewed sharded-save adapter for FSDP')
    before=state_digest(model)
    if any(t.get('policy_state_sha256')!=before for t in traces):
        raise ValueError('loaded parameter state differs from the recorded sampling snapshot')
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    model.eval()  # disable dropout; gradients stay enabled
    prepared=native_records(traces,scores,cfg.loss_denominator)
    binding=hashlib.sha256(json.dumps(traces,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    pilot=load_pilot(pilot_path)
    result=pilot.run_update(prepared,model,optimizer,collective or LocalCollective(next(model.parameters()).device),batch_identity=binding,
               update_index=update_index,loss_function=partial(ppo_loss,epsilon=cfg.epsilon))
    after=state_digest(model)
    result.update(old_probability='native_sampled_policy',ppo_ratio_is_stability_metric=True,
                  tis_cap=None,tis_clip_fraction=0.,tis_weight_mean=1.,reference_policy='disabled: kl_coefficient=0',
                  learning_rate=optimizer.param_groups[0]['lr'],policy_id=policy_id,policy_before_sha256=before,
                  policy_after_sha256=after,full_parameter_state_changed=before!=after,batch_sha256=binding,
                  objective='sampled_old_ppo_clip',semantic_gradients=False)
    if result['optimizer_steps_this_batch']:
        # No model/optimizer checkpoint is included in the public delivery allowlist.
        torch.save(dict(model=model.state_dict(),optimizer=optimizer.state_dict(),rng=torch.get_rng_state(),
                        consumed_batches=sorted(optimizer._ledger_consumed_batches),policy_id=policy_id),output/'checkpoint.pt')
        result['state']='checkpoint_persisted';result['persisted_optimizer_steps']=update_index
        result['checkpoint_bytes']=(output/'checkpoint.pt').stat().st_size
    (output/'UPDATE.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    return result
