import hashlib,json,shutil,re,difflib,time
from pathlib import Path as P
from importlib.metadata import version,distribution
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def manifest(folder,expected):
    p=folder/'SHA256SUMS'
    assert sha(p)==expected
    return {n:h for h,n in (s.split('  ',1) for s in p.read_text().splitlines())}
assert not P('SEAL.json').exists()
a=P('../m3-pilot-03-20261213')
b=P('../m3-pilot-08-20261213')
ma=manifest(a,'f1e3b9b10371ad79f478f5731f15aaf9d7acd2c511e71cdb719822c4d720379b')
mb=manifest(b,'e999a3e5700d78df47ba6130b54826c2e37c5f0a15d34a31d0902992bf0fdbd0')
for f in ['CONFIG.json','INPUT_HASHES.json','stops.json']:
    assert sha(a/f)==ma[f]
for f in ['CONFIG.json','LOCATIONS.json','PROMPT_M3.md','SEAL.json','BUDGET_PROBE.json','mapping.py','test_mapping.py','service_backend_m2ind.py']:
    assert sha(b/f)==mb[f]
ops=read(b/'SEAL.json')['ops']
for f,h in ops.items(): assert sha(b/f)==h
for f in list(ops)+['mapping.py','test_mapping.py','service_backend_m2ind.py']:
    shutil.copyfile(b/f,f)
    assert sha(P(f))==sha(b/f)
probe=read(b/'BUDGET_PROBE.json')
assert version('vllm')==probe['vllm']=='0.19.1'
for lib,d in [(P(distribution('vllm').locate_file('vllm')),probe['source_sha256']),(P(__import__('os').environ['MODEL_DIR']),probe['model_sha256'])]:
    for f,h in d.items():assert sha(lib/f)==h,f
p=P('RUN_CODEX.md')
assert sha(p)=='56651b0faa77e7b78d8b45a61c555b1c56e59ebb0385b5e82a01a0e2ae83f55e'
sys=p.read_bytes().split(b'--- BEGIN ---\n\n')[1].split(b'\n\n--- END ---')[0]
prompt=P('PROMPT_M3.md')
prompt.write_bytes(sys)
assert sha(prompt)=='583a0c45b77efddcd0d3d2e8020220123f1bcca14673d895fc87cbccfca873c9'
P('PROMPT_DIFF.md').write_text('# Pilot-08 → Pilot-09\n\n~~~diff\n'+''.join(difflib.unified_diff((b/'PROMPT_M3.md').read_text().splitlines(True),prompt.read_text().splitlines(True),fromfile='08',tofile='09',lineterm='\n'))+'\n~~~\n')
ids=[f'new20c_{i:02d}' for i in range(1,21)]
old=read(a/'INPUT_HASHES.json')['files']
stops=read(a/'stops.json')
ref=read(b/'LOCATIONS.json')
assert set(old)==set(ids)==set(stops)
cfg=read(b/'CONFIG.json')
assert cfg['budget_field_omitted'] and cfg['client_timeout'] is None
assert (cfg['tp'],cfg['replicas'],cfg['context'],cfg['mtp'],cfg['concurrency_per_replica'])==(2,2,98304,False,3)
routes=read(a/'CONFIG.json')['requests']
assert set(routes)==set(ids)
assert len(ref)==9 and set(ref)==set(cfg['requests'])
audit=['# 输入与控制变量核验','',
'固定输入来自 [Pilot-03](https://github.com/slyfeness/ledgercredit-private-review/tree/2da25571930335e171ee732a737eed73c4a7d822/experiments/m3-pilot-03-20261213/INPUTS/)。只读 20 份输入、冻结文件摘要、路由和终止记录。以冻结轨迹逐步日志重新核验 173 行，含每一条的后续生成是否存在和归属。日志摘要对照 INPUT_HASHES.json。','',
'服务和定位程序来自 [Pilot-08](https://github.com/slyfeness/ledgercredit-private-review/tree/f2c544603368125d3cd5a0fc618525a7f5f67cfd/experiments/m3-pilot-08-20261213/)。九条重叠输入和索引逐字段一致，其余 11 条按同一规则构建。前三列指向当前搜索，第四列根据真实生成指向下一步、正式提交、末尾未完成生成或空。','',
'沿用双 TP2、每副本并发 3、原 03 路由与盐、按步数降序、开启思考且无预算字段、无客户端读取超时。部署源码、模板、模型配置及服务脚本对照 08 指纹。只发送系统消息和原输入两条消息。系统消息取两条分界线之间的全文，不含分界空行，SHA-256 为 '+sha(prompt)+'。','',
'|轨迹|搜索|终止|末行第四列|与 08 输入及索引对照|输入 SHA-256|原日志 SHA-256|','|---|---:|---|---|---|---|---|']
loc={}
P('INPUTS').mkdir(exist_ok=True)
for k in ids:
    r=old[k]
    n,stop=stops[k]
    assert r['steps']==n and r['stop']==stop
    p=P('INPUTS',k+'.md')
    shutil.copyfile(a/p,p)
    assert sha(p)==ma[str(p)]==r['input_sha']
    u=p.read_text()
    assert stop in u
    md=P('../chain-local-m2ind-20261212/inputs',p.name)
    assert sha(md)==r['raw_sha']
    chunks=re.split(r'(?m)^## 步 (\d+)\s*$',md.read_text())
    assert list(map(int,chunks[1::2]))==list(range(1,n+1))
    rows=[s for s in u.splitlines() if re.match(r'^\| S\d+ \|',s)]
    assert len(rows)==n
    ix={}
    for j,(row,blk) in enumerate(zip(rows,chunks[2::2]),1):
        assert row.startswith(f'| S{j} |') and '返回:' in blk
        tag=re.search(r'（(S\d+|F|无后续生成)）\s*\|$',row)[1]
        dest={'无后续生成':None,'F':'Final'}.get(tag,tag)
        aft=blk.split('调用后思考:',1)[1]
        thought=re.split('(?m)^(正式交卷:|最终状态:)',aft)[0].strip()
        if j<n:assert dest=='S'+str(j+1) and thought
        elif stop=='CONTEXT_LIMIT_STOP':assert not thought and dest is None,(k,dest,bool(thought))
        elif stop=='GENERATION_LENGTH_STOP':assert thought and dest=='S'+str(j+1)
        else:assert dest=='Final' and blk.split('正式交卷:',1)[1].strip()==u.split('正式交卷:',1)[1].strip()
        ix['S'+str(j)]=dict(c1='S'+str(j),c2='S'+str(j),c3='S'+str(j),c4=dest,after_present=bool(thought))
    loc[k]=dict(steps=n,input_sha=sha(p),log_sha=sha(md),stop=stop,rows=ix,tail=dest)
    f=routes[k]['fixed']
    assert f.pop('thinking_token_budget')==8192
    assert f==dict(model='Qwen3.8-27B',chat_template_kwargs=dict(enable_thinking=True),temperature=.6,top_p=.95,return_token_ids=True,cache_salt='m3-pilot-01-'+k)
    if k in ref:
        assert sha(b/p)==mb[str(p)]==sha(p) and (b/p).read_bytes()==p.read_bytes()
        assert ref[k]==loc[k] and cfg['requests'][k]==routes[k]
    audit.append(f"|{k}|{n}|{stop}|{dest or '无后续生成'}|{'一致' if k in ref else '新增'}|{sha(p)}|{sha(md)}|")
assert sum(x['steps'] for x in loc.values())==173
write(P('LOCATIONS.json'),loc)
P('INPUT_AUDIT.md').write_text('\n'.join(audit)+'\n')
cfg.pop('expected_requests')
cfg.update(baseline='f2c544603368125d3cd5a0fc618525a7f5f67cfd',pilot03='2da25571930335e171ee732a737eed73c4a7d822',baseline_manifest_sha256=sha(b/'SHA256SUMS'),input_manifest_sha256=sha(a/'SHA256SUMS'),requests=routes,previous_prompt_sha256=sha(b/'PROMPT_M3.md'),prompts={'09':sha(prompt)},block_sha256=sha(prompt),run_order=['09'])
write(P('CONFIG.json'),cfg)
print('Verified inputs 20, stages 173, overlap and indices 9, vllm/template/config/ops OK')

