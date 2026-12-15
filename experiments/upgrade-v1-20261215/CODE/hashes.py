import ast,subprocess,hashlib,os,json
from pathlib import Path
w=Path(os.environ['w'])
base=Path(os.environ['base'])/'deliver'
d=w/'deliver'
rows=[]
def sha(data):return hashlib.sha256(data).hexdigest()
def add(label,old,new):
 rows.append((label,sha(old),sha(new)))
 if old!=new:raise RuntimeError(label)
def source(name,path):
 repo=Path(os.environ['src'])/name
 old=subprocess.check_output(['git','-C',repo,'show','HEAD:'+path])
 new=(w/'work'/name/path).read_bytes()
 return old,new
C='CW-GRPO'
G='verl-agent'
def extract(raw,symbol):
 lines=raw.splitlines(keepends=True)
 tree=ast.parse(raw)
 part=symbol.split('/')
 node=next(a for a in tree.body if isinstance(a,ast.FunctionDef) and a.name==part[0] or isinstance(a,ast.Assign) and getattr(a.targets[0],'id',None)==part[0])
 if len(part)>1:
  opt=part[1]
  node=next(x for x in ast.walk(node) if isinstance(x,ast.If) and isinstance(x.test,ast.Compare) and getattr(x.test.comparators[0],'attr',None)==opt)
  return b''.join(lines[node.lineno-1:node.body[-1].end_lineno])
 return b''.join(lines[node.lineno-1:node.end_lineno])
def check(name,path,keys=''):
 before,after=source(name,path)
 if not keys:add(name+' / '+path,before,after)
 else:
  for key in keys.split():
   add(name+' / '+path.split('/')[-1]+' / '+key,extract(before,key),extract(after,key))
check(C,'verl/trainer/ppo/core_algos.py','compute_grpo_outcome_advantage compute_cw_grpo_advantage compute_policy_loss_vanilla agg_loss')
check(C,'verl/trainer/ppo/ray_trainer.py','extract_judge_reward_tensor compute_advantage/GRPO compute_advantage/CW_GRPO')
check(C,'verl/workers/reward_manager/cw_grpo.py')
check(C,'verl/utils/reward_score/search_r1_like_qa_em.py')
check(C,'verl/workers/reward_manager/llm_judge.py','JUDGE_PROMPT _parse_round_response _trace_to_text llm_judge')
add('EG / eg_recipe.py',(base/'CODE/eg_recipe.py').read_bytes(),(w/'work'/C/'verl/trainer/ppo/eg_recipe.py').read_bytes())
check(G,'gigpo/core_gigpo.py')
check(G,'agent_system/reward_manager/episode.py')
check(G,'verl/trainer/ppo/ray_trainer.py','apply_invalid_action_penalty')
directory='agent_system/environments/env_package/search'
paths=sorted(subprocess.check_output(['git','-C',os.environ['g'],'ls-files','--',directory]).decode().splitlines())
after=sorted(str(f.relative_to(w/'work'/G)) for f in (w/'work'/G/directory).rglob('*') if f.is_file())
assert after==paths and paths,(set(paths)-set(after),set(after)-set(paths))
before,now=[],[]
for path in paths:
 a,b=source(G,path)
 before.append(sha(a)+'  '+path+'\n')
 now.append(sha(b)+'  '+path+'\n')
add('GiGPO / search/ (%s)'%len(paths),''.join(before).encode(),''.join(now).encode())
(d/'ENV/search.sha256').write_text(''.join(now))
counts={}
def numbers(obj):
 if type(obj) in [int,float]:return 1
 if type(obj)==dict:return sum(map(numbers,obj.values()))
 if type(obj)==list:return sum(map(numbers,obj))
 return 0
for line in (d/'ENV/31a3512e.sha256').read_text().splitlines():
 digest,path=line.split('  ')
 data=(base/path).read_bytes()
 assert sha(data)==digest,path
 if path.startswith('UNIT_IO/'):
  new=json.loads((d/path.replace('UNIT_IO','UNIT_IO_RERUN')).read_bytes())
  ref=json.loads(data)
  assert json.dumps(new,sort_keys=True)==json.dumps(ref,sort_keys=True),path
  counts[path]=numbers(new)
assert len(counts)==12
report=['# 算法保护核验','','全部 %d 项逐字节相等。12 个固定样例也逐字段一致，共 %d 个 JSON 数字，不含布尔值。'%(len(rows),sum(counts.values())),'',
'上游对照为 CW-GRPO 7c149aef 和 verl-agent 20bd331b 的 Git 对象。EG 和固定样例来自 [31a3512e](https://github.com/slyfeness/ledgercredit-private-review/commit/31a3512e7b167d3524d884ce0c869a92bd15f495)，已重新读取该提交的 13 个文件并核验 [SHA-256](ENV/31a3512e.sha256)。',
'','用 Python AST 定位函数定义至末行，保留签名、原始缩进、注释和换行。分支取 elif 行至该分支最后一条语句，不包含后继分支。常量取完整赋值语句。整文件直接按字节计算。目录先核对完整文件集合，再按路径字典序将每项摘要、两个空格、仓库相对路径和 LF 拼接，见[逐文件清单](ENV/search.sha256)。','','|对象|升级前 SHA-256|升级后 SHA-256|','|---|---|---|']
report+=['|'+x+'|'+a+'|'+b+'|' for x,a,b in rows]
report+=['','|固定样例|数值个数|','|---|---:|']+['|'+k+'|'+str(v)+'|' for k,v in counts.items()]
(d/'HASHES.md').write_text('\n'.join(report)+'\n')
print(len(rows),'HASHES',len(paths),'files',len(counts),'batches',sum(counts.values()),'numbers')
