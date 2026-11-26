"""Isolated CPU smoke, frozen native data and old log probabilities read-only."""
from pathlib import Path
from copy import deepcopy
import gc
import hashlib
import json
import os
import sys
import time
import torch

from smoke_cpu import model_config, make_model, score_record, key, save_json, emit
from ledger_grpo.credit.schema import Group
from ledger_grpo.credit.config import CreditConfig
from ledger_grpo.credit.training import prepare_credit_native_records, credit_token_loss

ROOT=Path(os.environ['V22_ROOT'])
OLD=Path(os.environ['V21_ROOT'])
PRESET=sys.argv[1]
OUT=ROOT/PRESET
OUT.mkdir(exist_ok=True)
started=time.monotonic()
torch.set_num_threads(4)
torch.set_num_interop_threads(1)
bundle_path=OLD/'smoke_bundle.pt'
bundle=torch.load(bundle_path,map_location='cpu',weights_only=False)
groups=deepcopy(bundle['groups'][:6])
trajectories=[t for g in groups for t in g]
assert len(trajectories)==44
native=deepcopy(bundle['native'][:44])
actual=json.loads((ROOT/'native_exec_counts.internal.json').read_bytes())['exec_counts']
paired=json.loads((ROOT/'paired_ledgers.internal.json').read_bytes())
assert set(paired)=={tr.qid for tr in trajectories}
if PRESET == 'C_W':
    for tr in trajectories:
        for field, value in paired[tr.qid].items():
            setattr(tr,field,value)
        assert len(tr.records_b)==len(tr.records) and len(tr.derived_b)==len(tr.derived)
for tr in trajectories:
    for unit in tr.units:
        if unit.kind=='tool':
            # Audit derived these counts via deduplicated native dispatched events.
            unit.tool_names=['search']*actual[tr.qid][str(unit.unit_id)]
    assert {str(k):v for k,v in tr.to_credit_dict()['exec_counts'].items()}==actual[tr.qid]
clone_source={}
special=[]
for success in (True,False):
    index=min((i for i,t in enumerate(trajectories) if bool(t.outcome['Y'])==success),
              key=lambda i:sum(u.generated_tokens for u in trajectories[i].units))
    tr=deepcopy(trajectories[index]);old_id=tr.traj_id
    tr.traj_id+='__empty_group';tr.rollout=100+len(special)
    clone_source[tr.traj_id]=old_id
    nt=deepcopy(native[index]);nt['id']=tr.traj_id;native.append(nt)
    special.append(tr)
special[-1].records=[]
special[-1].derived=[]
special[-1].records_b=None
special[-1].derived_b=None
groups.append(Group('empty-ledger-test',special,allow_mixed_qids=True))
maximum=bundle['max_generated_tokens']
cfg=model_config(os.environ['CREDIT_TOKENIZER'],32)
cached=torch.load(OLD/'frozen_old_probs.pt',map_location='cpu',weights_only=False)
binding=dict(input_sha256=hashlib.sha256(bundle_path.read_bytes()).hexdigest(),
             config_sha256=hashlib.sha256(json.dumps(cfg.to_dict(),sort_keys=True).encode()).hexdigest(),seed=20261125)
assert cached['fingerprint']==binding
cc=CreditConfig.from_preset(PRESET)
prepared=prepare_credit_native_records(native,groups,config=cc,max_generated_tokens=maximum,training_step=0,sampling_seed=20261125)
assert prepared['metrics']['ledger_fallback_groups']==1
assert prepared['metrics']['ledger_fallback_trajectories']==2
def old_values(record):
    tid,left,right=key(record)
    return cached['old_probs'][(clone_source.get(tid,tid),left,right)]
model=make_model(cfg,20261125,32)
# Verify cached probabilities against the same random initial policy before backward.
with torch.no_grad():
    check=min(prepared['records'],key=lambda r:len(r['action_offsets']))
    current,_=score_record(model,check)
    cache_difference=float((current-old_values(check)).abs().max())
    assert cache_difference<=1e-6
manifest=dict(job_id=os.environ['SLURM_ARRAY_JOB_ID'],array_task=os.environ['SLURM_ARRAY_TASK_ID'],preset=PRESET,
    source_trajectories=44,batch_trajectories=46,groups=7,optimizer_steps=1,
    sampling_logprobs_available=False,sampling_policy='Frozen initial tiny policy surrogate; not original 9B sampling logprobs.',
    old_prob_cache_read_only=True,old_prob_cache_binding=binding,old_prob_spot_max_difference=cache_difference,
    random_initialization=True,pretrained_weights_loaded=False,model_class='Qwen3_5ForCausalLM',
    parameters=sum(p.numel() for p in model.parameters()),vocabulary_size=cfg.vocab_size,
    hidden_size=32,torch_version=torch.__version__,online_judge_calls=0,gpus=0,
    source_exec_records=519,source_executions=645,unchanged_native_ids=True,
    source_bundle_sha256=binding['input_sha256'],loss_denominator=prepared['loss_denominator'],
    credit_metrics=prepared['credit_metrics'],metrics=prepared['metrics'])
save_json(OUT/'MANIFEST.json',manifest)
optimizer=torch.optim.AdamW(model.parameters(),lr=1e-6,weight_decay=0.)
optimizer.zero_grad(set_to_none=True)
loss_sum=0.;seen=0;frozen=[r['action_advantages'].clone() for r in prepared['records']]
for i,record in enumerate(prepared['records']):
    current,_=score_record(model,record);old=old_values(record)
    result=credit_token_loss(current,old,record['action_advantages'],record['action_mask'],
        loss_denominator=prepared['loss_denominator'],sampled_logprobs=old,baseline_advantages=record['baseline_advantages'],
        ledger_selected=record['ledger_selected'],masked_nll_mask=record['masked_nll_mask'])
    assert bool(torch.isfinite(result['loss']))
    result['loss'].backward();loss_sum+=float(result['loss'].detach());seen+=int(record['action_mask'].sum())
    if i%5==0 or i+1==len(prepared['records']):emit(dict(preset=PRESET,spans=i+1,total=len(prepared['records']),seconds=time.monotonic()-started))
    del current,result
assert seen==prepared['global_token_count']
finite=all(bool(torch.isfinite(p.grad).all()) for p in model.parameters() if p.grad is not None)
norm=float(torch.nn.utils.clip_grad_norm_(model.parameters(),1.));assert finite and torch.isfinite(torch.tensor(norm))
optimizer.step()
assert all(torch.equal(a,r['action_advantages']) for a,r in zip(frozen,prepared['records']))
receipt=dict(state='completed',job_id=os.environ['SLURM_ARRAY_JOB_ID'],array_task=os.environ['SLURM_ARRAY_TASK_ID'],
    preset=PRESET,loss=loss_sum,gradient_norm=norm,all_finite=finite,optimizer_steps=1,seconds=time.monotonic()-started,
    generated_tokens=seen,native_spans=len(prepared['records']),ledger_fallback_groups=prepared['metrics']['ledger_fallback_groups'],
    ledger_fallback_trajectories=prepared['metrics']['ledger_fallback_trajectories'],no_receiver=prepared['metrics']['no_receiver'],
    route_label_units=prepared['credit_metrics']['credit']['route_units'],
    gated_route_events=prepared['credit_metrics']['credit']['events']['E_route']['count'],
    gate_dropped=prepared['credit_metrics']['credit']['gate_dropped'],
    not_taken_up=prepared['credit_metrics']['credit']['not_taken_up'],online_judge_calls=0,gpus=0)
save_json(OUT/'RESULT.json',receipt);emit(receipt)
