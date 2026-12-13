import hashlib,json,time,difflib,shutil
from pathlib import Path as P
from importlib.metadata import version
base=P('../m3-pilot-04-20261213')
commit='d95df1fec1586f743e4b65787d850aa544cadbf2'
url='https://github.com/slyfeness/ledgercredit-private-review/tree/'+commit+'/experiments/m3-pilot-04-20261213/'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def copy(name):
    target=P(name)
    assert not target.exists()
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(base/name,target)
    assert sha(target)==sha(base/name)
assert version('vllm')=='0.19.1'
assert sha(base/'SHA256SUMS')=='758e7122392ff6588b1ae07122177ae0bf4d847dedcd277abc95cefe9434a26d'
manifest={n:h for h,n in (l.split('  ',1) for l in (base/'SHA256SUMS').read_text().splitlines())}
assert len(manifest)==84 and all(sha(base/n)==h for n,h in manifest.items())
ops=read(base/'SEAL.json')['ops']
for f,h in ops.items():
    assert sha(base/f)==h
    copy(f)
files=['LOCATIONS.json','mapping.py','test_mapping.py','service_backend_m2ind.py']
for f in files:copy(f)
inp=read(P('LOCATIONS.json'))
assert set(inp)=={'new20c_'+k for k in '01 02 05 06 09 13 15 18 19'.split()}
assert sum(v['steps'] for v in inp.values())==91
run=P('RUN_CODEX.md').read_text()
line1='\\--- BEGIN ---\n'
line2='\\--- END ---'
assert run.count(line1)==run.count(line2)==1
block=run.split(line1)[1].split(line2)[0]
assert block.startswith('\n# 第三部分：根据解题过程判定信用事件\n') and block.endswith('不额外生成完整分析报告。\n\n\n\n')
old=(base/'PROMPT_B.md').read_text()
assert old.count('\n\n# 第三部分：')==old.count('\n# 第四部分：')==1
left=old[:old.index('\n\n# 第三部分：')+1]
right=old[old.index('# 第四部分：'):]
new=left+block+right
assert new.split('# 第三部分：')[0]==old.split('# 第三部分：')[0] and new.split('# 第四部分：')[1]==old.split('# 第四部分：')[1]
P('PROMPT_M3.md').write_text(new)
P('PROMPT_DIFF.md').write_text('# Pilot-04 B → Pilot-05\n\n~~~diff\n'+''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='04/PROMPT_B.md',tofile='05/PROMPT_M3.md'))+'~~~\n')
cfg=read(base/'CONFIG.json')
assert cfg['prompts']['B']==sha(base/'PROMPT_B.md')
rs=read(base/'REQUEST_SEAL.json')['sha256']['B']
cost=read(base/'COST.json')['arms']['B']
assert cfg['context']==98304 and cfg['tp']==2 and cfg['replicas']==2 and not cfg['mtp'] and cfg['concurrency_per_replica']==3 and cfg['vllm']=='0.19.1'
audit=['# 输入与控制变量核验','',f'[Pilot-04 固定提交]({url}) 的 84 份文件已逐项核验。基线清单 SHA-256 为 '+sha(base/'SHA256SUMS')+'。','',
'九条 user 消息逐字节对照 B 组原始请求、输入文件和冻结索引。未向模型提供位置索引、终止清单之外的历史日志、旧判定或验收目标。沿用原始输入和原映射程序，原始采集路径与逐步日志存档情况见[前次说明]('+url+'INPUT_AUDIT.md)。','',
'第三部分逐字取执行指令 BEGIN 和 END 两个分隔行之间的正文，含空行。第一、二、四部分和共同要求逐字相同。旧请求除消息和随输入重算的 max_tokens 外全部字段、路由及两副本的调度方式原样复用。','',
'|输入|搜索步数|输入 SHA-256|原 B 请求 SHA-256|','|---|---:|---|---|']
for k,v in inp.items():
    name=f'INPUTS/{k}.md'
    copy(name)
    files.append(name)
    raw=read(base/'RAW/B'/(k+'.json'))
    q=raw['request']
    assert rs[k]==hashlib.sha256(json.dumps(q,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()
    assert q['messages']==[{'role':'system','content':old},{'role':'user','content':P(name).read_text()}]
    assert v['input_sha']==sha(P(name))
    assert cfg['requests'][k]==dict(replica=raw['replica'],fixed={a:b for a,b in q.items() if a not in ['messages','max_tokens']})
    assert q['model']=='Qwen3.8-27B' and q['temperature']==.6 and q['top_p']==.95 and q['thinking_token_budget']==8192 and q['chat_template_kwargs']=={'enable_thinking':True} and 'seed' not in q
    assert q['max_tokens']==98304-cost['requests'][k]['input']
    assert (base/'OUTPUTS/B'/(k+'.md')).read_bytes()==raw['raw_response']['choices'][0]['message']['content'].encode()
    assert read(base/'MAPPED_OUTPUTS/B'/(k+'.json'))['output_sha256']==sha(base/'OUTPUTS/B'/(k+'.md'))
    audit.append(f"|{k}|{v['steps']}|{v['input_sha']}|{rs[k]}|")
P('INPUT_AUDIT.md').write_text('\n'.join(audit)+'\n')
for k in ('prior01','prior01_manifest','prior01_sha','pilot02_sha','pilot03'):cfg.pop(k,None)
cfg.update(baseline=commit,baseline_arm='B',baseline_manifest_sha256=sha(base/'SHA256SUMS'),previous_prompt_sha256=sha(base/'PROMPT_B.md'),prompts={'05':sha(P('PROMPT_M3.md'))},block_sha256=hashlib.sha256(block.encode()).hexdigest(),run_order=['05'],mapping_sha256=sha(P('mapping.py')))
write(P('CONFIG.json'),cfg)
files+=['RUN_CODEX.md','PROMPT_M3.md','PROMPT_DIFF.md','INPUT_AUDIT.md','CONFIG.json','prepare.py','driver.py']
write(P('SEAL.json'),dict(at=time.time(),files={f:sha(P(f)) for f in files},ops=ops))
print('Verified 84/84 files, 9/9 identical input messages, fixed fields, mapping and launch; part III only',cfg['prompts'])

