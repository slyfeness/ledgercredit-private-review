from pathlib import Path as P
import json,hashlib,os,time,importlib.metadata
ref=P('/file_storage01/home/ACCOUNT/lanyi/projects/ledger-grpo-pilot/E2E-40-01/RESULT')
m=P('/file_storage01/home/ACCOUNT/lanyi/models/Qwen3.8-27B')
old=json.loads((ref/'ENGINE.json').read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''):h.update(b)
 return h.hexdigest()
t=time.time()
assert old['version']==importlib.metadata.version('vllm')=='0.19.1'
assert P(old['model']).resolve()==m.resolve()
assert old['template']==sha(m/'chat_template.jinja')
names=set(json.loads((m/'model.safetensors.index.json').read_text())['weight_map'].values())
w=json.loads((ref/'WEIGHT_SHA256.json').read_text())
assert names==set(w) and len(names)==18
for f in sorted(names):
 assert sha(m/f)==w[f],f
 print(f,'OK',flush=True)
P('VERIFY/weights.json').write_text(json.dumps(dict(model=str(m),template=old['template'],tokenizer=sha(m/'tokenizer.json'),weights=w,seconds=time.time()-t,version=old['version']),indent=2))
