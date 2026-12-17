"""Confirm prompt ids retained by the actual tokenizer and the installed verl processing block."""
from pathlib import Path
import os, tempfile, json, textwrap, yaml
from types import SimpleNamespace as Obj
from transformers import AutoTokenizer
from verl.utils import torch_functional as verl_F
p=Path(os.environ['OUT'])
c=yaml.safe_load((Path(os.environ['RUN'])/'attempt-1/RESOLVED_CONFIG.yaml').read_bytes())
tokenizer=AutoTokenizer.from_pretrained(c['actor_rollout_ref']['model']['path'],local_files_only=True)
self=Obj(tokenizer=tokenizer,config=Obj(data=Obj(**c['data'])))
src=(Path(os.environ['G'])/'agent_system/multi_turn_rollout/rollout_loop.py').read_text()
block=textwrap.dedent(src.split('raw_prompt = prompt_with_chat_template\n')[-1].split('        if is_multi_modal:')[0])
with tempfile.TemporaryDirectory(dir=p) as folder:
    os.environ.update(GO2_CASE=folder,GO2_FAST_PROFILE='master-v1/test')
    for length in (4096,4943,9629,55536,55537):
        raw_prompt=prompt_with_chat_template=' a'*length
        ids=tokenizer.encode(raw_prompt,add_special_tokens=False)
        assert len(ids)==length
        try:exec(block)
        except RuntimeError as e:
            assert length==55537 and 'before rollout' in str(e)
            assert json.loads(next(Path(folder).glob('turns-*')).read_text())['tokens']==length
            print(length,'blocked before sampling')
        else:
            assert length<=55536 and len(input_ids[0])==55536
            assert input_ids[attention_mask.bool()].tolist()==ids==raw_prompt_ids
            print(length,'all prompt IDs preserved')
