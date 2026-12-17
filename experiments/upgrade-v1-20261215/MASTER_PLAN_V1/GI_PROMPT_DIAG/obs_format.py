"""Verify the actual GiGPO formatter, then compare the same documents under alternate renderings offline."""
from pathlib import Path
import os,ast,subprocess,json,yaml,re,hashlib
from tokenizers import Tokenizer
p=Path(os.environ['OUT'])
s=Path(os.environ['src'])
g=Path(os.environ['G'])
c=Path(os.environ['j'])/'work/CW-GRPO'
tok=Tokenizer.from_file(str(Path(yaml.safe_load((p/'replay1/RESOLVED_CONFIG.yaml').read_text())['actor_rollout_ref']['model']['path'])/'tokenizer.json'))
def nt(x):return len(tok.encode(x,add_special_tokens=False).ids)
def inspect(base,commit,live,path,expr):
 raw=subprocess.check_output(['git','-C',str(base),'show',commit+':'+path],env=dict(os.environ,GIT_NO_LAZY_FETCH='1'))
 current=(live/path).read_bytes()
 assert raw.decode().splitlines()==current.decode().splitlines()
 source=raw.decode()
 assert expr in source
 func=next(n for n in ast.parse(source).body if getattr(n,'name','')=='_passages2string')
 ns={}
 exec(ast.get_source_segment(source,func),ns)
 sha=lambda b:hashlib.sha256(b).hexdigest()
 return ns['_passages2string'],dict(path=path,commit=commit,official_sha256=sha(raw),installed_sha256=sha(current),
    byte_identical=current==raw,same_lines=True,formatter_lines=[func.lineno,func.end_lineno])
gi,gmeta=inspect(s/'verl-agent','20bd331bdbc9026a5668e11362178e10ab7400c8',g,'agent_system/environments/env_package/search/third_party/skyrl_gym/tools/search.py','result_text = json.dumps({"result": final_result})')
cw,cmeta=inspect(s/'CW-GRPO','7c149aefbec844f5a374f6d0b3a0e09ac6b92994',c,'verl/tools/utils/search_r1_like_utils.py','result_text = json.dumps({"result": final_result}, ensure_ascii=False)')
rows=json.loads((p/'replay1/private_rows.json').read_text())
checked=0
for x in rows:
 o=x['information']
 if not o:continue
 text=json.loads(o[o.index('{'):o.rindex('}')+1])['result']
 docs=[d.rstrip('\n') for d in re.split(r'(?:^|\n)Doc [1-3]: ',text)[1:]]
 hits=[{'document':{'contents':d}} for d in docs]
 assert gi(hits)==text and '<information>'+json.dumps({'result':gi(hits)})+'</information>'==o
 checked+=1
 if x['index']==127:
  payload=json.dumps({'result':cw(hits)},ensure_ascii=False)
  result=dict(gi_standalone=nt(o),gi_json_only=nt(json.dumps({'result':text})),cw_json_only=nt(payload),
    gi_unescaped_json_only=nt(json.dumps({'result':text},ensure_ascii=False)))
assert checked==75
data=dict(rows=checked,gi=gmeta,cw=cmeta,same_documents_128=result)
print(data)
(p/'FORMAT_CHECK.json').write_text(json.dumps(data,indent=2)+'\n')
