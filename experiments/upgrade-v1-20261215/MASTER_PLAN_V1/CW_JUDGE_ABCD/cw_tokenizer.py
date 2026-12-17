from pathlib import Path
import os,json
from transformers import AutoTokenizer
model=Path(os.environ["b"])/'models/Qwen3.8-27B'
cfg=json.loads((model/'tokenizer_config.json').read_bytes())
t=AutoTokenizer.from_pretrained(str(model),local_files_only=True)
info={}
for tag in ('<think>','</think>'):
 i=t.convert_tokens_to_ids(tag)
 reg=cfg['added_tokens_decoder'][str(i)]
 assert reg['content']==tag
 info[tag]=dict(id=i,special_in_config=reg['special'],special_in_live_tokenizer=t.added_tokens_decoder[i].special,
     all_special_ids_member=i in t.all_special_ids,skip_special_tokens_result=t.decode([i],skip_special_tokens=True),
     encodes_alone=t.encode(tag,add_special_tokens=False))
 print(tag,info[tag])
(Path(os.environ["OUT"])/"TOKENIZER.json").write_text(json.dumps(info,indent=2)+'\n')
