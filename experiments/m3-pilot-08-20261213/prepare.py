import hashlib,json,time,difflib,shutil
from pathlib import Path as P
from importlib.metadata import version
base=P('../m3-pilot-07-20261213')
commit='60077006afc5b343b3f1259f309a4c84d06fbf0b'
url='https://github.com/slyfeness/ledgercredit-private-review/tree/'+commit+'/experiments/m3-pilot-07-20261213/'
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
assert sha(base/'SHA256SUMS')=='99d9bdddfb9b57a91be8f8d5bcbc1198d33d6b360db79f9e6e7e453d54385e38'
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
copy('PROMPT_M3.md')
old=(base/'PROMPT_M3.md').read_text()
assert sha(P('PROMPT_M3.md'))=='7b35715a4dc568e20badde0ddd7909b896e6fd3953286fb590efded9a6b2ea22'
probe=read(P('BUDGET_PROBE.json'))
assert set(probe['probe'])==set(inp)
expected={}
cfg=read(base/'CONFIG.json')
assert cfg['prompts']['07']==sha(base/'PROMPT_M3.md')
rs=read(base/'REQUEST_SEAL.json')['sha256']['07']
cost=read(base/'COST.json')['arms']['07']
assert cfg['context']==98304 and cfg['tp']==2 and cfg['replicas']==2 and not cfg['mtp'] and cfg['concurrency_per_replica']==3 and cfg['vllm']=='0.19.1'
audit=['# 输入与控制变量核验','',f'[Pilot-07 固定提交]({url}) 的 55 份文件已逐项核验。基线清单 SHA-256 为 '+sha(base/'SHA256SUMS')+'。','',
'九条 user 消息逐字节对照 Pilot-07 原始请求、输入文件和冻结索引。未向模型提供位置索引、终止清单之外的历史日志、旧判定或验收目标。沿用原始输入和原映射程序，原始采集路径与逐步日志存档情况见[前次说明]('+url+'INPUT_AUDIT.md)。','',
'系统消息从原件复制。按每条基线原请求仅删除 thinking_token_budget 后生成预期摘要。实际模板分词、max_tokens、全部消息、缓存盐和其余参数必须匹配该摘要才允许发送。','',
'|输入|搜索步数|输入 SHA-256|原 07 请求 SHA-256|','|---|---:|---|---|']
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
    assert q.pop('thinking_token_budget')==8192
    assert cfg['requests'][k]['fixed'].pop('thinking_token_budget')==8192
    expected[k]=hashlib.sha256(json.dumps(q,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()
    assert probe['probe'][k]['logits_unchanged'] and probe['probe'][k]['max_tokens']==q['max_tokens']
    audit.append(f"|{k}|{v['steps']}|{v['input_sha']}|{rs[k]}|")
P('INPUT_AUDIT.md').write_text('\n'.join(audit)+'\n')
cfg.pop('baseline_arm',None)
cfg.update(baseline=commit,baseline_manifest_sha256=sha(base/'SHA256SUMS'),previous_prompt_sha256=sha(base/'PROMPT_M3.md'),prompts={'08':sha(P('PROMPT_M3.md'))},run_order=['08'],expected_requests=expected,budget_field_omitted=True,client_timeout=None)
write(P('CONFIG.json'),cfg)
P('CONFIG_DIFF.md').write_text('# Pilot-07 → Pilot-08\n\n唯一请求差异为九条分别删除 thinking_token_budget，旧值 8192。下方对比实际生成与调度字段，不含实验编号与来源元数据。新请求逐条在分词后验证完整摘要。为允许耗尽上下文，客户端移除原 1800 秒读取超时，不传入模型，也不改变服务参数。\n\n~~~diff\n'+''.join(difflib.unified_diff(*[json.dumps({k:x[k] for k in ('requests','replicas','tp','mtp','concurrency_per_replica','vllm','context','max_tokens','seed','launch','scheduler')},ensure_ascii=False,indent=2).splitlines(True) for x in (read(base/'CONFIG.json'),cfg)],fromfile='07',tofile='08'))+'\n~~~\n')
files+=['RUN_CODEX.md','PROMPT_M3.md','CONFIG_DIFF.md','INPUT_AUDIT.md','CONFIG.json','prepare.py','driver.py','budget_probe.py','BUDGET_PROBE.json']
write(P('SEAL.json'),dict(at=time.time(),files={f:sha(P(f)) for f in files},ops=ops))
print('Verified 55/55, 9 inputs, prompt, offline probes, expected requests')

