import tempfile,os,importlib.util,json
from pathlib import Path
import numpy as np, torch
from transformers import AutoTokenizer
from verl import DataProto
from eg_outcome import adjudicate,final_body
from eg_edges import apply_edge as apply,apply_reward as reward
root=Path(os.environ['b'])/'models'
for m in (next(root.glob('Qwen3.5-4B--*')),root/'Qwen3.5-9B'):
    tok=AutoTokenizer.from_pretrained(m,local_files_only=True)
    original='private dummy</think>\n\n<answer>visible</answer><|im_end|>'
    ids=tok.encode(original,add_special_tokens=False)
    n=len(ids)
    def make(k):
        other={'extra_info':[{'question':'Q'+str(i)} for i in range(k)],
               'reward_model':[{'ground_truth':{'target':['CANON','ALIAS']}}]*k,
               'uid':['G']*k,'sampled_rollout_audit':[{'rounds':[{'offset':0,'sampled':1},{'offset':2,'sampled':n}],'tool_segments':[{'end':2}]}]*k}
        return DataProto.from_dict(tensors={'responses':torch.tensor([[7,8]+ids]*k),'response_mask':torch.tensor([[1,0]+[1]*n]*k)},non_tensors={key:np.array(values,dtype=object) for key,values in other.items()})
    def judge(p):
        assert 'private dummy' not in p and '<|im_end|>' not in p and '<answer>visible</answer>' in p
        if '[question]: Q0' in p or '[question]: Q2' in p:return 'bad'
        return 'correct: yes' if '[question]: Q1' in p else 'correct: no'
    with tempfile.TemporaryDirectory() as d:
        os.environ['GO2_CASE']=d
        batch=make(8)
        out=adjudicate(batch,tok,1,2,judge)
        assert len(out)==8
        assert reward(out)[0].sum(-1).tolist()==[0,1,0,0,0,0,0,0]
        apply(out)
        assert not out.batch["response_mask"][[0,2]].any()
        assert not out.batch['advantages'][:,1].any()
        print(m.name,'DataProto PASS. kept:',len(out),'excluded:',json.loads((Path(d)/'eg-outcome-1.json').read_text())['excluded'])
