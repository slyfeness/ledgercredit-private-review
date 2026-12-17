"""Recover V1 response mask behavior on the archived padded rows using V1's mask helper."""
import json,torch,os,ast,hashlib
from pathlib import Path
from typing import Union,List
from transformers import AutoConfig,GenerationConfig
from tokenizers import Tokenizer
w=Path(os.environ['w'])
p=w/'wiring227951/private/GiGPO-2'
o=w/'wiring227951/work/verl-agent/verl'
f=o/'utils/torch_functional.py'
fn=next(n for n in ast.parse(f.read_text()).body if getattr(n,'name',None)=='get_response_mask')
exec(compile(ast.Module(body=[fn],type_ignores=[]),str(f),'exec'))
model=Path(json.loads((p/'CONFIG.json').read_bytes())['config']['actor_rollout_ref']['model']['path'])
tk=Tokenizer.from_file(str(model/'tokenizer.json'))
tc=json.loads((model/'tokenizer_config.json').read_bytes())
tok_eos=tk.token_to_id(tc['eos_token'])
pad=tk.token_to_id(tc['pad_token'])
try:gen=GenerationConfig.from_pretrained(model,local_files_only=True)
except OSError:gen=GenerationConfig.from_model_config(AutoConfig.from_pretrained(model,local_files_only=True))
data=[r for file in sorted(p.glob('trajectory-*.json')) for r in json.loads(file.read_bytes())['rows']]
def t(k):return torch.tensor([r['tensors'][k] for r in data])
resp=t('responses')
saved=t('response_mask').bool()
lp=t('rollout_log_probs')
bad=(lp==-1)&saved
out=dict(tokenizer_eos=tok_eos,config_eos=gen.eos_token_id,pad=pad,rows=len(data),saved_targets=int(saved.sum()),v1_function_sha=hashlib.sha256(ast.get_source_segment(f.read_text(),fn).encode()).hexdigest())
for label,ids in [('model',gen.eos_token_id),('tokenizer',tok_eos),('both',[pad,tok_eos])]:
    mask=get_response_mask(resp,ids).bool()
    out[label]=dict(mask_differences=int((mask^saved).sum()),extra_minus1=int((mask&(lp==-1)).sum()),targets=int(mask.sum()),diff_xor_old_bad=int(((mask^saved)^bad).sum()))
out['nonzero_masked_advantage']=int(t('advantages')[bad].count_nonzero())
out['nonzero_reward_on_filler']=int(t('token_level_rewards')[bad].count_nonzero())
out['unique_affected_turns']=len({(r['traj_uid'],r['rollout_round']) for r,b in zip(data,bad.any(1)) if b})
(Path(os.environ['OUT'])/'OLD_REPLAY.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
