import hashlib,json,time,difflib,shutil
from pathlib import Path as P
from importlib.metadata import version
base=P('../m3-pilot-05-20261213')
commit='7ee9054f8b9c1431a6533e910f720249eaabb7c0'
url='https://github.com/slyfeness/ledgercredit-private-review/tree/'+commit+'/experiments/m3-pilot-05-20261213/'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def copy(name):
    target=P(name)
    assert not P('RAW').exists()
    if target.exists():
        assert sha(target)==sha(base/name)
        return
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(base/name,target)
    assert sha(target)==sha(base/name)
assert version('vllm')=='0.19.1'
assert sha(base/'SHA256SUMS')=='a69b04a3919edb2b17be84025aafe80273e1246e1249bfcacba1b78503f1a00b'
manifest={n:h for h,n in (l.split('  ',1) for l in (base/'SHA256SUMS').read_text().splitlines())}
assert len(manifest)==55 and all(sha(base/n)==h for n,h in manifest.items())
ops=read(base/'SEAL.json')['ops']
for f,h in ops.items():
    assert sha(base/f)==h
    copy(f)
files=['LOCATIONS.json','mapping.py','test_mapping.py','service_backend_m2ind.py']
for f in files:copy(f)
inp=read(P('LOCATIONS.json'))
assert set(inp)=={'new20c_'+k for k in '01 02 05 06 09 13 15 18 19'.split()}
assert sum(v['steps'] for v in inp.values())==91
assert sha(P('RUN_CODEX.md'))=='c367e93b5a63ac22d6566bb3c330f65a1a84e11308897b0dea335fb66973a7d3'
run=P('RUN_CODEX.md').read_text()
assert run.count('--- BEGIN ---')==run.count('--- END ---')==1
block=run.split('--- BEGIN ---\n')[1].split('--- END ---')[0]
old=(base/'PROMPT_M3.md').read_text()
left,rest=old.split('# 第二部分：')
reading,third=rest.split('# 第三部分：')
examples=[x for x in reading.split('\n\n') if x.startswith(('例如，','如果 Agent 计划寻找1990年代'))]
assert len(examples)==5
for ex in examples:reading=reading.replace(ex+'\n\n','')
shared=left+'# 第二部分：'+reading
a=shared+'# 第三部分：'+third
b=shared[:-1]+block+old[old.index('# 共同要求'):]
assert a.split('# 第三部分：')[0]==b.split('# 第三部分：')[0]
assert a.split('# 共同要求')[1]==b.split('# 共同要求')[1]
assert a.split('# 第三部分：')[1]==old.split('# 第三部分：')[1]
assert b.endswith(block+old[old.index('# 共同要求'):])
def diff(x,y,i,j):return '## '+i+' → '+j+'\n\n~~~diff\n'+''.join(difflib.unified_diff(x.splitlines(True),y.splitlines(True),fromfile=i,tofile=j))+'~~~\n\n'
P('PROMPT_A.md').write_text(a)
P('PROMPT_B.md').write_text(b)
P('PROMPT_DIFF.md').write_text('# 对照差异\n\n'+diff(old,a,'Pilot05','A')+diff(a,b,'A','B')+diff(old,b,'Pilot05','B'))
cfg=read(base/'CONFIG.json')
assert cfg['prompts']['05']==sha(base/'PROMPT_M3.md')
rs=read(base/'REQUEST_SEAL.json')['sha256']['05']
cost=read(base/'COST.json')['arms']['05']
assert cfg['context']==98304 and cfg['tp']==2 and cfg['replicas']==2 and not cfg['mtp'] and cfg['concurrency_per_replica']==3 and cfg['vllm']=='0.19.1'
audit=['# 输入与控制变量核验','',f'[Pilot-05 固定提交]({url}) 的 55 份文件已逐项核验。基线清单 SHA-256 为 '+sha(base/'SHA256SUMS')+'。','',
'九条 user 消息逐字节对照 Pilot-05 原始请求、输入文件和冻结索引。未向模型提供位置索引、终止清单之外的历史日志、旧判定或验收目标。沿用原始输入和原映射程序，原始采集路径与逐步日志存档情况见[前次说明]('+url+'INPUT_AUDIT.md)。','',
'第二部分共同删除 4 段“例如”及一段具体年代查询示例。A 沿用第三、四部分，B 第三、四部分逐字取指令分隔行之间的内容。第一部分和共同要求不变。旧请求除消息和随输入重算的 max_tokens 外全部字段、路由及两副本的调度方式原样复用。','',
'|输入|搜索步数|输入 SHA-256|原 05 请求 SHA-256|','|---|---:|---|---|']
for k,v in inp.items():
    name=f'INPUTS/{k}.md'
    copy(name)
    files.append(name)
    raw=read(base/'RAW'/(k+'.json'))
    q=raw['request']
    assert rs[k]==hashlib.sha256(json.dumps(q,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()
    assert q['messages']==[{'role':'system','content':old},{'role':'user','content':P(name).read_text()}]
    assert v['input_sha']==sha(P(name))
    assert cfg['requests'][k]==dict(replica=raw['replica'],fixed={a:b for a,b in q.items() if a not in ['messages','max_tokens']})
    assert q['model']=='Qwen3.8-27B' and q['temperature']==.6 and q['top_p']==.95 and q['thinking_token_budget']==8192 and q['chat_template_kwargs']=={'enable_thinking':True} and 'seed' not in q
    assert q['max_tokens']==98304-cost['requests'][k]['input']
    assert (base/'OUTPUTS'/(k+'.md')).read_bytes()==raw['raw_response']['choices'][0]['message']['content'].encode()
    assert read(base/'MAPPED_OUTPUTS'/(k+'.json'))['output_sha256']==sha(base/'OUTPUTS'/(k+'.md'))
    audit.append(f"|{k}|{v['steps']}|{v['input_sha']}|{rs[k]}|")
P('INPUT_AUDIT.md').write_text('\n'.join(audit)+'\n')
for k in ('prior01','prior01_manifest','prior01_sha','pilot02_sha','pilot03'):cfg.pop(k,None)
cfg.update(baseline=commit,baseline_manifest_sha256=sha(base/'SHA256SUMS'),previous_prompt_sha256=sha(base/'PROMPT_M3.md'),prompts={g:sha(P('PROMPT_'+g+'.md')) for g in 'AB'},block_sha256=hashlib.sha256(block.encode()).hexdigest(),run_order=['A','B'],mapping_sha256=sha(P('mapping.py')))
write(P('CONFIG.json'),cfg)
files+=['convert.py','test_convert.py','RUN_CODEX.md','PROMPT_A.md','PROMPT_B.md','PROMPT_DIFF.md','INPUT_AUDIT.md','CONFIG.json','prepare.py','driver.py']
write(P('SEAL.json'),dict(at=time.time(),files={f:sha(P(f)) for f in files},ops=ops))
print('Verified 55/55 files, 9/9 identical input messages, fixed fields, mapping and launch; prompt differences sealed',cfg['prompts'])

