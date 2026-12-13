import hashlib,shutil,shlex,json
from pathlib import Path
from service_backend_m2ind import digest,write,read
o=Path('../m3-pilot-01-20261213')
sha='b470194eb7a97a97e7d801126598c1a8e4dc1318'
m=(o/'SHA256SUMS').read_bytes()
blob=hashlib.sha1(b'blob %d\0'%len(m)+m).hexdigest()
assert blob=='138b0fc0d9b3c5a76dbdb7fe5dadef650590f383'
for line in m.decode().splitlines():
    h,n=line.split('  ')
    assert digest(o/n)==h,n
system=Path('RUN_CODEX.md').read_text().split('--- BEGIN JUDGE PROMPT ---\n')[1].split('\n--- END JUDGE PROMPT ---')[0]
assert system.encode()==Path('PROMPT_M3.md').read_bytes()
assert digest(o/'PROMPT_M3.md')=='5987625c7c2f3cbcaf3720d53f4c03cfba959d306fd17017def9571cf08e45e1'
meta=read(o/'INPUT_HASHES.json')
cfg=dict(commit=sha,manifest_blob=blob,replicas=2,tp=2,mtp=False,concurrency_per_replica=3,vllm='0.19.1',context=98304,max_tokens='98304 - actual prompt_tokens',seed=None,requests={},launch=[],source_sha256=digest(o/'SHA256SUMS'))
for i in range(2):
    args=shlex.split((o/f'runtime/replica-{i}/launch.txt').read_text())
    cfg['launch'].append(args[args.index('--tensor-parallel-size'):])
    assert json.loads(args[args.index('--reasoning-config')+1])['reasoning_end_str']=='</think>\n\n'
for f in ['batch.sh','serve_sep.sh','smoke_m2ind.py','service_backend_m2ind.py']:
    assert digest(Path(f))==digest(o/f)
for folder in ['INPUTS','REFERENCE']:Path(folder).mkdir(exist_ok=True)
shutil.copyfile(o/'REFERENCE/BEFORE.md','REFERENCE/BEFORE.md')
meta['prompt_sha256']=digest(Path('PROMPT_M3.md'))
audit=['# 六份输入核对','',f'来源 [{sha}](https://github.com/slyfeness/ledgercredit-private-review/tree/{sha}/experiments/m3-pilot-01-20261213)。对齐提交中的 SHA256SUMS Git 对象及全部 {len(m.splitlines())} 项。保留上一轮封存参考，不向模型提供参考、旧输出或复核。系统文本按两个分隔行之间逐字取用，保留空行，编码 UTF-8、LF。','',f'新系统消息 SHA-256 为 {meta["prompt_sha256"]}。','', '|输入|工具步|终止|与旧 RAW user 逐字相同|SHA-256|','|---|---:|---|---|---|']
for k,v in meta['files'].items():
    p=Path('INPUTS')/(k+'.md')
    a=read(o/'RAW'/(k+'.json'))
    r=a['request']
    assert r.pop('messages')==[dict(role='system',content=(o/'PROMPT_M3.md').read_text()),dict(role='user',content=(o/p).read_text())]
    assert r.pop('max_tokens')==98304-a['raw_response']['usage']['prompt_tokens']
    assert r['thinking_token_budget']==8192 and r['temperature']==.6 and r['top_p']==.95 and r['chat_template_kwargs']==dict(enable_thinking=True)
    assert (o/'OUTPUTS'/(k+'.md')).read_text()==a['raw_response']['choices'][0]['message']['content']
    cfg['requests'][k]=dict(replica=a['replica'],fixed=r)
    shutil.copyfile(o/p,p)
    assert digest(p)==v['input_sha']
    audit.append(f"|{k}|{v['steps']}|{v['stop']}|是|{digest(p)}|")
Path('INPUT_AUDIT.md').write_text('\n'.join(audit)+'\n')
write(Path('CONFIG.json'),cfg)
write(Path('INPUT_HASHES.json'),meta)
