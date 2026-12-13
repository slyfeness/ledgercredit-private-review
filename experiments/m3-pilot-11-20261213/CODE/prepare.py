from pathlib import Path as P
import json,hashlib,shutil,difflib
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return json.loads(f.read_bytes())
def put(f,val):f.write_text(json.dumps(val,ensure_ascii=False,indent=2)+'\n')
B=P('../m3-pilot-10-20261213')
H='2521805a1330ac34152704bf01dec411a9f6ff0a'
assert not P('SEAL.json').exists() and not P('RAW').exists()
assert sha(B/'SHA256SUMS')=='7c6164f68f93d75640d1873b71476d6ebd31be8ba061f06c9c7fb1768a4ec777'
for row in (B/'SHA256SUMS').read_text().splitlines():
    h,n=row.split('  ')
    assert sha(B/n.removeprefix('CODE/'))==h,n
for f in ['mapping.py','test_mapping.py','split.py','test_split.py','LOCATIONS.json','service_backend_m2ind.py',*read(B/'SEAL.json')['ops']]:
    shutil.copyfile(B/f,f)
for f in ['driver.py','test_queue.py']:
    P(f).write_text((B/f).read_text().replace("'10'","'11'"))
source=(B/'PROMPT_M3.md').read_bytes().decode()
ins=P('RUN_CODEX.md').read_bytes().decode()
opening=ins.split('--- REPLACE BEGIN ---\n\n')[1].split('\n\n--- REPLACE END ---')[0]
final=ins.split('--- BEGIN ---\n\n')[1].split('\n\n--- END ---')[0]
start=source.index('随后按照真实解题顺序逐行阅读思维链。')
end=source.index('## 第一步：阅读第一列和第二列')
cut=source.index('# 5. 输出要求')
assert source[start:end].rstrip().endswith('不要在读完整条轨迹后重新寻找全部标签。')
prompt=source[:start]+opening+'\n\n'+source[end:cut]+final
assert prompt[:start]==source[:start] and prompt.split('## 第一步：')[1].split('# 5. ')[0]==source.split('## 第一步：')[1].split('# 5. ')[0]
P('PROMPT_M3.md').write_bytes(prompt.encode())
def diff(name,x,y):
    delta=''.join(difflib.unified_diff((x.rstrip('\n')+'\n').splitlines(True),(y.rstrip('\n')+'\n').splitlines(True),fromfile='Pilot-10/'+name,tofile='Pilot-11/'+name))
    return '\n'+'~~~diff\n'+delta+'~~~\n'
P('PROMPT_DIFF.md').write_text('# Prompt 差异\n\n第 3 节只替换逐行阅读与记录说明，保留需求成立条件和四个分步骤。原第 5 节至文件末尾替换为指定第 5 至 7 节。'+diff('PROMPT_M3.md',source,prompt))
cfg=read(B/'CONFIG.json')
log=read(P('LOCATIONS.json'))
assert len(log)==20 and sum(r['steps'] for r in log.values())==173
P('INPUTS').mkdir(exist_ok=True)
audit=['# 输入与配置核验','','来源 [Pilot-10](https://github.com/slyfeness/ledgercredit-private-review/commit/'+H+')。20 条共 173 步。逐字节校验冻结用户消息、原始请求与输入文件。系统消息仅更换两处指定段落。','',
'|轨迹|步数|输入 SHA-256|副本|','|---|---:|---|---:|']
for k,v in log.items():
    f=P('INPUTS',k+'.md')
    shutil.copyfile(B/f,f)
    old=read(B/'RAW'/(k+'.json'))
    q=old['request']
    assert q['messages']==[dict(role='system',content=source),dict(role='user',content=f.read_bytes().decode())]
    assert sha(f)==v['input_sha']==sha(B/f)
    assert cfg['requests'][k]==dict(replica=old['replica'],fixed={n:a for n,a in q.items() if n not in ('messages','max_tokens')})
    audit.append(f"|{k}|{v['steps']}|{sha(f)}|{old['replica']}|")
cfg.update(baseline=H,previous_prompt_sha256=sha(B/'PROMPT_M3.md'),prompts={'11':sha(P('PROMPT_M3.md'))},run_order=['11'],block_sha256=sha(P('PROMPT_M3.md')),baseline_manifest_sha256=sha(B/'SHA256SUMS'))
cfg.update(replacement_sha256=[hashlib.sha256(s.encode()).hexdigest() for s in [opening,final]])
put(P('CONFIG.json'),cfg)
P('CONFIG_DIFF.md').write_text('# 配置差异\n\n使用 Pilot-10 的原配置。双 TP2，每副本并发 3，MTP 关。温度 0.6，top_p 0.95，思考开启，无额外思考预算，无 seed。副本、缓存盐、服务参数与调度不变。按新系统消息实测分词后从 98304 扣除输入得到输出余量。改动限于实验编号、来源与提示词指纹，另增逐 Stage 输出的离线解析。\n'+diff('CONFIG.json',(B/'CONFIG.json').read_text(),P('CONFIG.json').read_text()))
audit+=['','系统消息 SHA-256 为 '+cfg['prompts']['11']+'。','位置映射与状态程序 SHA-256 为 '+cfg['mapping_sha256']+' 和 '+cfg['split_sha256']+'。','每条固定字段和副本分配与基准一致。运行前逐副本核对实际启动参数、思考模板末尾、模型上下文及服务元数据。落盘后再次核对请求，见 REPORT.md。']
P('INPUT_AUDIT.md').write_text('\n'.join(audit)+'\n')
print('inputs 20/20; steps 173; system',cfg['prompts']['11'])
