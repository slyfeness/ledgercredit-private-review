"""Audit the precise upstream revision without downloading anything."""
import ast,hashlib,json,os,subprocess,difflib
from pathlib import Path
out=Path(os.environ['OUT'])
ref='20bd331bdbc9026a5668e11362178e10ab7400c8'
def upstream(rel):
 return subprocess.check_output(['git','-C',os.environ['OFF'],'show',ref+':agent_system/'+rel],env=dict(os.environ,GIT_NO_LAZY_FETCH='1'))
def live(rel):return (Path(os.environ['G'])/'agent_system'/rel).read_bytes()
def digest(a):return hashlib.sha256(a).hexdigest()
def body(raw,name):
 s=raw.decode()
 obj=next(x for x in ast.walk(ast.parse(s)) if isinstance(x,(ast.ClassDef,ast.FunctionDef)) and x.name==name)
 return ast.get_source_segment(s,obj),[obj.lineno,obj.end_lineno]
checks={}
for name,fns in {'environments/prompts/search.py':[],'environments/env_package/search/projection.py':['search_projection','_postprocess_action'],'memory/memory.py':['SearchMemory'],'environments/env_manager.py':['SearchEnvironmentManager'],'multi_turn_rollout/rollout_loop.py':['preprocess_single_sample'],'environments/env_package/search/third_party/skyrl_gym/tools/search.py':['_passages2string'],'environments/env_package/search/third_party/skyrl_gym/envs/search/env.py':['SearchEnv']}.items():
 a,b=upstream(name),live(name)
 d=checks[name]=dict(upstream=digest(a),live=digest(b),identical=a==b,definitions={})
 for fn in fns:
  x,ra=body(a,fn);y,rb=body(b,fn)
  d['definitions'][fn]=dict(identical=x==y,upstream=ra,live=rb)
  if x!=y:
   print(fn, [line[:88] for line in difflib.unified_diff(x.splitlines(),y.splitlines(),n=0) if line[:1] in '+-'][:9])
 print(name,d['identical'])
old=Path(os.environ['OLD'])
d=checks['original_overflow']=[json.loads(l) for f in old.glob('turns-*.jsonl') for l in f.read_text().splitlines() if '"prompt_overflow"' in l]
print('old',d)
(out/'UPSTREAM.json').write_text(json.dumps(dict(commit=ref,comparisons=checks),indent=2)+'\n')
