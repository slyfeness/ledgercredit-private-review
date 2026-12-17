import os,textwrap,json,tempfile
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock
import gi_config
j=Path(os.environ['j'])
w=Path(os.environ['w'])
ro=j/'work/verl-agent/agent_system/multi_turn_rollout/rollout_loop.py'
opts={}
gi_config.modify(opts,j,w/'speed227951',w)
lim=int(opts['data.max_prompt_length'])
print('configuration',lim,opts['data.truncation'])
assert lim==65536-10000 and opts['data.truncation']=='error'
src=ro.read_text().split('raw_prompt = prompt_with_chat_template\n')[-1].split('        if is_multi_modal:')[0]
assert 'tokenize_and_postprocess_data' in src and 'raw_prompt_ids =' in src
with tempfile.TemporaryDirectory(dir=os.environ['OUT']) as path:
    os.environ.update(GO2_FAST_PROFILE='master-v1/test',GO2_CASE=path)
    for n in [4096,4943,9629,55536,55537]:
        tok=NS(encode=lambda *a,**k:range(n),pad_token_id=0)
        self=NS(tokenizer=tok,config=NS(data=NS(max_prompt_length=lim,truncation='error')))
        f=Mock(return_value=(None,None))
        try:
            exec(textwrap.dedent(src),dict(self=self,raw_prompt='',prompt_with_chat_template='',verl_F=NS(tokenize_and_postprocess_data=f)))
        except RuntimeError as e:
            assert n>lim and str(n) in str(e) and not f.called
            assert json.loads(next(Path(path).glob('turns-*')).read_text())['tokens']==n
        else:
            assert n<=lim and f.call_count==1 and f.call_args.kwargs['truncation']=='error'
        print('prompt',n,'sent to preprocessing',f.called)
