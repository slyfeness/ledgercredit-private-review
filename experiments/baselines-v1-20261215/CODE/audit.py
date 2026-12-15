"""Read only pinned code, compare all synthetic answers, emit non-data receipts."""
import json,os,hashlib,ast,re,subprocess,math
from pathlib import Path
from integrate import scripts,root,pins,C,G,D,w
from unit_io import run
def sha(data):return hashlib.sha256(data).hexdigest()
def check():
 assert os.environ.get('SLURM_JOB_ID') and not os.environ.get('CUDA_VISIBLE_DEVICES')
 out={'job':os.environ['SLURM_JOB_ID'],'files_verified':{},'batches':{}}
 for name in pins:
  repo=root(name)
  # Sparse files only. Never open non-source fixtures or evaluation data.
  versions=subprocess.check_output(['git','-C',repo,'ls-tree','-r','-z','HEAD']).split(b'\0')
  count=0
  for line in versions:
   if not line:continue
   info,f=line.split(b'\t',1)
   p=repo/f.decode()
   if p.suffix not in ('.py','.sh','.yaml','.toml') or not p.is_file() or p.is_symlink():continue
   if re.search(r'reference|review|adjudication|RULINGS|ERRATA|(^|/)(test|tests|data|dataset|datasets|eval|evaluation|dev)(/|$)',str(p),re.I):continue
   data=p.read_bytes()
   assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==info.split()[-1].decode(),p
   count+=1
  out['files_verified'][name]={'commit':pins[name],'regular_code_files':count}
 judge=(root(C)/'verl/workers/reward_manager/llm_judge.py').read_bytes()
 literal=next(ast.literal_eval(x.value) for x in ast.parse(judge).body if isinstance(x,ast.Assign) and getattr(x.targets[0],'id','')=='JUDGE_PROMPT')
 out['judge']={'source_sha256':sha(judge),'literal_utf8_sha256':sha(literal.encode()),'characters':len(literal)}
 for key,rows in run():
  t=json.loads((Path('UNIT_IO')/(key+'.json')).read_bytes())['trajectories']
  assert len(t)==8 and t==json.loads(json.dumps(rows,allow_nan=False))
  assert all(len(r['advantages'])==r['turns'] and all(math.isfinite(x) for x in r['advantages']) for r in t)
  assert [r['correct'] for r in t]==[key.endswith('success') or key.endswith('mixed') and i%2==0 for i in range(8)]
  out['batches'][key]=dict(rows=8,turns=sum(r['turns'] for r in t))
 assert len(out['batches'])==15
 Path('CHECKS/replay.json').write_text(json.dumps(out,indent=2)+'\n')
 def active(s):
  tab={}
  for i,v in enumerate(s.splitlines(),1):
   m=re.match(r'^\s*(?:export +)?(\+?[\w.]+)=(.+)',v)
   if m:
    k=m[1]
    val=m[2].split(' #')[0].rstrip(' \\').replace('|','&#124;')
    tab.setdefault(k,[]).append(f'{i} · '+val)
  return tab
 allcols=[(n,p,active((root(n)/p).read_text())) for n in (C,G,D) for p in scripts[n]]
 allcols.append(('integrated/CW-GRPO','eg_recipe.sh',active((w/'integrated/CW-GRPO/eg_recipe.sh').read_text())))
 doc=['# 源脚本逐行参数索引','','前四列是修改前的入口，EG 是生成的独立入口。数字为行号。空格表示脚本未显式赋值，默认值另见 SETTINGS_DIFF。路径只作源码索引，不代表读取过相应数据。','']
 for n,p,_ in allcols:doc.append('- '+n+' / '+p)
 doc+=['','|参数|GRPO|CW-GRPO|GiGPO|DeepRAG-RL|EG-GRPO|','|---|---|---|---|---|---|']
 for key in sorted(set.union(*(set(x) for _,_,x in allcols))):
  doc.append('|'+key+'|'+'|'.join('<br>'.join(x.get(key,[])) for _,_,x in allcols)+'|')
 Path('SCRIPT_DEFAULTS.md').write_text('\n'.join(doc)+'\n')
 print('REPLAY_OK',len(out['batches']),out['judge'])
if __name__=='__main__':check()
