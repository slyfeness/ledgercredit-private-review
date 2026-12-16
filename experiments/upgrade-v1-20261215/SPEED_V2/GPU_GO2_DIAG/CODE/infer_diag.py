import json,os,random,torch,hashlib
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np
case=Path(os.environ['GO2_CASE'])
root=case.parents[1]
data=root/'data'
def write(path,obj):
    tmp=path.with_suffix('.part')
    tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    tmp.replace(path)
def store(path,obj):
    tmp=path.with_suffix('.part')
    torch.save(obj,tmp)
    tmp.replace(path)
def install_probes(module):
    rank=torch.distributed.get_rank()
    probes={}
    def name(fn):
        return None if fn is None else getattr(fn,'__module__','')+'.'+getattr(fn,'__name__',type(fn).__name__)
    def observe(m,inputs):
        if id(m) in probes: return
        probes[id(m)]={'class':type(m).__name__,'chunk':name(m.chunk_gated_delta_rule),
            'conv1d':name(m.causal_conv1d_fn),'A_log':str(m.A_log.dtype),'dt_bias':str(m.dt_bias.dtype),
            'norm':str(m.norm.weight.dtype),'grad_enabled':torch.is_grad_enabled()}
        write(case/f'runtime-rank{rank}.json',list(probes.values()))
    for m in module.modules():
        if hasattr(m,'A_log') and hasattr(m,'chunk_gated_delta_rule'):
            m.register_forward_pre_hook(observe)
def inference_only(trainer, inputs):
    from verl import DataProto
    from verl.trainer.ppo.ray_trainer import RayPPOTrainer
    assert len(inputs)==128 and trainer.global_steps==1 and trainer.actor_rollout_wg.world_size==2
    dig=hashlib.sha256(inputs.batch['input_ids'].cpu().contiguous().numpy().tobytes()).hexdigest()
    write(case/'input-check.json',{'input_sha256':dig})
    if case.name.startswith('A'):
        start={'A01':0,'A23':64}[case.name]
        out=trainer.actor_rollout_wg.generate_sequences(inputs.slice(start,start+64))
        assert len(out)==64
        keys=['responses','input_ids','attention_mask','position_ids','response_mask','sampled_inference_log_probs']
        block={k:out.batch[k].detach().cpu().contiguous() for k in keys}
        audit=out.non_tensor_batch['sampled_rollout_audit'].tolist()
        assert sum(t['matched'] for a in audit for t in a['rounds'])==int(block['response_mask'].sum())==sum(t['sampled'] for a in audit for t in a['rounds'])
        assert torch.isfinite(block['sampled_inference_log_probs'][block['response_mask'].bool()]).all()
        write(data/(case.name+'.json'),audit)
        store(data/(case.name+'.pt'),block)
        print('SAMPLING_DONE',case.name,int(block['response_mask'].sum()),flush=True)
        return
    if case.name=='B':
        trainer.actor_rollout_wg.generate_sequences(inputs.slice(0,2))
        for k in json.loads((data/'selection.json').read_text())['selected']:
            assert all((data/f'{k}.B_{state}.pt').exists() for state in ['on','off'])
        print("B_DONE",flush=True)
        return
    assert case.name=='C' 
    for phase in ['A01','A23']:
        assert json.loads((case.parent/phase/'input-check.json').read_text())['input_sha256']==dig
    parts=[torch.load(data/(k+'.pt'),map_location='cpu',weights_only=True) for k in ['A01','A23']]
    audit=sum([json.loads((data/(k+'.json')).read_text()) for k in ['A01','A23']],[])
    batch=DataProto.from_dict(tensors={k:torch.cat([p[k] for p in parts]) for k in parts[0]},non_tensors={'raw_index':np.arange(128)})
    del parts
    assert trainer.config.trainer.balance_batch
    RayPPOTrainer._balance_batch(NS(actor_rollout_wg=NS(world_size=4)),batch,metrics={})
    order=batch.non_tensor_batch['raw_index'].tolist()
    seed=20261216
    ids=[84,108,52,112]
    ids+=random.Random(seed).sample([i for i in range(128) if i not in ids],4)
    write(data/'selection.json',dict(order=order,selected=ids,seed=seed))
    chosen=batch.select_idxs(np.array(ids,dtype=np.int64))
    for i,k in enumerate(ids):
        write(data/f'{k}.audit.json',audit[order[k]])
    for j in range(0,8,2):
        ab=chosen.slice(j,j+2)
        ab.meta_info['global_token_num']=ab.batch['attention_mask'].sum(-1).tolist()
        result=trainer.actor_rollout_wg.compute_log_prob(ab)
        for i in (0,1):
            k=ids[j+i]
            record={field:arr[i].cpu().clone() for field,arr in ab.batch.items()}
            record['old_log_probs']=result.batch['old_log_probs'][i].cpu().clone()
            assert torch.isfinite(record['old_log_probs'][record['response_mask'].bool()]).all()
            store(data/f'{k}.pt',record)
            print('C_SCORED',k,flush=True)
    print('C_DONE',flush=True)
