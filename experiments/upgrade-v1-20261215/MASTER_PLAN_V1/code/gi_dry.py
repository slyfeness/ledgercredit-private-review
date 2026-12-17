"""CPU-only dry run. No generation or calls to a retrieval service."""
from pathlib import Path
from types import SimpleNamespace
import os,sys,torch,numpy as np,json
from omegaconf import OmegaConf
from transformers import AutoTokenizer
from verl import DataProto
from position_audit import verify
root=Path.cwd()
p=root/'staging/master_plan_v1'
os.environ.update(GO2_CASE=str(p/'test-tmp'),GO2_MODE="GiGPO",GO2_FAST_PROFILE="master-v1/dryrun")
(p/"test-tmp").mkdir(exist_ok=True)
import agent_system.multi_turn_rollout.rollout_loop as loop
import gi_adapter as gi
import runpy
plan=runpy.run_path(str(p/'code/gi_plan.py'))['patch']
src=root/'work/verl-agent/agent_system/multi_turn_rollout/rollout_loop.py'
exec(compile(plan[src],str(src),'exec'),vars(loop))
src=root/'code/gi_adapter.py'
exec(compile(plan[src],str(src),'exec'),vars(gi))
cfg=OmegaConf.load(p/"GI_RESOLVED_CPU.yaml")
torch.set_num_threads(1)
tok=AutoTokenizer.from_pretrained(cfg.actor_rollout_ref.model.path,local_files_only=True)
def make():
    n=16
    fields={"data_source":['nq']*n,"env_kwargs":[dict(question='synthetic question '+str(k),ground_truth={'target':['alpha']},data_source='nq') for k in range(n)],
            "metadata":[dict(id=f'synthetic-{k}') for k in range(n)],'raw_prompt':[[dict(role='user',content="test")]]*n}
    return DataProto.from_dict(tensors=dict(input_ids=torch.ones(n,1,dtype=torch.long)),non_tensors={k:np.array(v,dtype=object) for k,v in fields.items()})
class Mock:
    world_size=4
    count=0
    def generate_sequences(self,b):
        n=len(b)
        ids=b.batch['input_ids']
        m=b.batch['attention_mask']
        a=self.count
        self.count+=1
        out=['abc</think>\n<answer>'+('alpha' if k%2 else 'beta')+'</answer><|im_end|>' if k or a else 'incomplete' for k in range(n)]
        x=[tok.encode(s,add_special_tokens=False) for s in out]
        length=10000
        y=torch.tensor([j+[tok.pad_token_id]*(length-len(j)) for j in x])
        lp=torch.zeros_like(y,dtype=torch.float32)
        raw=[dict(output_ids=j,meta_info=dict(output_token_logprobs=[(0.,k,None) for k in j])) for j in x]
        native,num,mask=gi.generate_fields(raw,y,lp)
        am=torch.cat([m,mask],dim=-1)
        result=dict(prompts=ids,responses=y,input_ids=torch.cat([ids,y],dim=-1),attention_mask=am,position_ids=am.cumsum(-1)-1,rollout_log_probs=lp,native_sample_lengths=num,native_sample_ids=native)
        return DataProto.from_dict(tensors=result)
t=SimpleNamespace(config=cfg,tokenizer=tok,actor_rollout_wg=Mock(),global_steps=1,total_training_steps=1)
b=gi.run_env(t,make())
L=int(b.batch['responses'].size(-1))
b.batch['response_mask']=b.batch['attention_mask'][:,-L:]
gi.balance(t,b,{},'global_seqlen')
print("rows",len(b),"checked",verify(b.batch),flush=True)
b.batch["token_level_scores"]=gi.episode_scores(b,tok)
b1,meas=gi.estimate(b,cfg)
assert len(b1)==132 and torch.isfinite(b1.batch["advantages"]).all() and len(b1.non_tensor_batch['wire_qid'])==132
assert len(set(b1.non_tensor_batch['wire_qid']))==16
print('PASS',meas)
