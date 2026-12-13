from pathlib import Path as P
from importlib.metadata import version,distribution
import shutil,hashlib,json,difflib,time
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def diff(x,y):return '\n'.join(difflib.unified_diff(x.splitlines(),y.splitlines(),fromfile='Pilot-09',tofile='Pilot-10',lineterm=''))
assert not P('SEAL.json').exists()
parent=P('../m3-pilot-09-20261213')
b=parent/'position-replay/bundle'
commit='111b424b1d2989d74f8c2ee784ff8f5affb61adc'
manifest=sha(b/'SHA256SUMS')
assert manifest=='a038b90efe67c0c9e01563a2021cdc9d0da767e7532421b085fea213970303ca'
hashes={n:h for h,n in (s.split('  ',1) for s in (b/'SHA256SUMS').read_text().splitlines())}
assert len(hashes)==143 and all(sha(b/n)==h for n,h in hashes.items())
ops=read(b/'SEAL.json')['ops']
for f,h in ops.items():
    assert sha(parent/f)==h
    shutil.copyfile(parent/f,f)
for f in ('mapping.py','test_mapping.py','service_backend_m2ind.py'):
    shutil.copyfile(b/'CODE'/f,f)
    assert sha(P(f))==hashes['CODE/'+f]
for f in ('driver.py','test_queue.py'):
    P(f).write_text((b/'CODE'/f).read_text().replace("'09'","'10'"))
    assert P(f).read_text().replace("'10'","'09'")== (b/'CODE'/f).read_text()
v=read(P('../m3-pilot-08-20261213/BUDGET_PROBE.json'))
assert version('vllm')==v['vllm']=='0.19.1'
for lib,d in [(P(distribution('vllm').locate_file('vllm')),v['source_sha256']),(P(__import__('os').environ['MODEL_DIR']),v['model_sha256'])]:
    for f,h in d.items():assert sha(lib/f)==h,f
p=P('RUN_CODEX.md')
assert sha(p)=='e1aead0e69e6344a797d7ce2185674d26befc470477383baf5afc25b0bbdf7a4'
sys=p.read_bytes().split(b'--- BEGIN ---\n\n')[1].split(b'\n\n--- END ---')[0]
prompt=P('PROMPT_M3.md')
prompt.write_bytes(sys)
assert sha(prompt)=='777e655c23aed3bc93685aefb78ce58f9f122fc5822aaf92756cf618329c7fc1'
P('PROMPT_DIFF.md').write_text('# Pilot-09 → Pilot-10\n\n~~~diff\n'+diff((b/'PROMPT_M3.md').read_text(),prompt.read_text())+'\n~~~\n')
shutil.copyfile(b/'LOCATIONS.json','LOCATIONS.json')
logs=read(P('LOCATIONS.json'))
assert set(logs)=={f'new20c_{i:02d}' for i in range(1,21)} and sum(x['steps'] for x in logs.values())==173
cfg=read(b/'CONFIG.json')
assert cfg['budget_field_omitted'] and cfg['client_timeout'] is None
assert (cfg['tp'],cfg['replicas'],cfg['context'],cfg['mtp'],cfg['concurrency_per_replica'])==(2,2,98304,False,3)
assert sha(P('mapping.py'))==read(b/'STRUCTURE.json')['position_replay']['mapper_sha256']
cfg.update(baseline=commit,baseline_manifest_sha256=manifest,previous_prompt_sha256=sha(b/'PROMPT_M3.md'),prompts={'10':sha(prompt)},block_sha256=sha(prompt),run_order=['10'],mapping_sha256=sha(P('mapping.py')),split_sha256=sha(P('split.py')))
write(P('CONFIG.json'),cfg)
audit=['# 输入与控制变量核验','',f'[Pilot-09 修复版](https://github.com/slyfeness/ledgercredit-private-review/tree/{commit}/experiments/m3-pilot-09-20261213/) 共 144 个文件核对通过，清单 SHA-256 为 '+manifest+'。','',
'20 份用户输入逐字节对照输入文件及原请求，共 173 次真实交互。位置索引、解析程序、部署脚本和通信模块原样复用。驱动只改运行编号，原客户端无读取超时。提示词直接提取自指令分隔符之间，不含分界空行，SHA-256 为 '+sha(prompt)+'。实际发送前核对摘要和模板长度。历史结果仅用于离线核验与工程对照。','',
'|轨迹|搜索|副本|用户输入 SHA-256|','|---|---:|---:|---|']
P('INPUTS').mkdir(exist_ok=True)
for k,l in logs.items():
    p=P('INPUTS',k+'.md')
    shutil.copyfile(b/p,p)
    old=read(b/'RAW'/(k+'.json'))
    q=old['request']
    assert sha(p)==l['input_sha'] and p.read_bytes()==(b/p).read_bytes()==q['messages'][1]['content'].encode()
    assert cfg['requests'][k]==dict(replica=old['replica'],fixed={n:v for n,v in q.items() if n not in ['messages','max_tokens']})
    assert cfg['requests'][k]['fixed']==dict(model='Qwen3.8-27B',chat_template_kwargs=dict(enable_thinking=True),temperature=.6,top_p=.95,return_token_ids=True,cache_salt='m3-pilot-01-'+k)
    audit.append(f"|{k}|{l['steps']}|{old['replica']}|{sha(p)}|")
P('INPUT_AUDIT.md').write_text('\n'.join(audit)+'\n')
print('Baseline 144/144, inputs 20/20, 173 interactions, prompt and services verified.')

