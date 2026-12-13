from pathlib import Path as P
import re,json,hashlib,difflib,shutil,shlex
from service_backend_m2ind import read,write,digest
assert not P('SEAL.json').exists()
rf=P('../NEW20C-reference-20261213/NEW20C_M2_理想思维链与账本_完整20条参考稿.md')
assert digest(rf)=='3778b26c766bd1b07f7b2bd8b9a7eef96d7184952d51ccb5ad01016beed7d4db'
print('RESTORED',rf.stat().st_size,digest(rf))
o=P('../m3-pilot-02-20261213')
o1=P('../m3-pilot-01-20261213')
for path,blob in [(o1,'138b0fc0d9b3c5a76dbdb7fe5dadef650590f383'),(o,'457cdf943a2e099b0cef633f6d93389183059b52')]:
 m=(path/'SHA256SUMS').read_bytes()
 assert hashlib.sha1(b'blob %d\0'%len(m)+m).hexdigest()==blob
 for line in m.decode().splitlines():
    h,n=line.split('  ')
    assert digest(path/n)==h
assert digest(o/'REFERENCE/BEFORE.md')==digest(o1/'REFERENCE/BEFORE.md')
for f in ['batch.sh','serve_sep.sh','smoke_m2ind.py','service_backend_m2ind.py']:assert digest(P(f))==digest(o/f)
for x in ['INPUTS','REFERENCE']:P(x).mkdir(exist_ok=True)
shutil.copyfile(o/'REFERENCE/BEFORE.md','REFERENCE/BEFORE.md')
for i,old in enumerate([o1,o],1):shutil.copyfile(old/'EVALUATION.json',f'REFERENCE/ROUND{i}.json')
req=P('RUN_CODEX.md').read_bytes()
msg=req.split(b'========== BEGIN JUDGE SYSTEM PROMPT ==========\n')[1].split(b'\n========== END JUDGE SYSTEM PROMPT ==========')[0]
P('PROMPT_M3.md').write_bytes(msg)
h=dict(source=digest(rf),prompt_sha256=digest(P('PROMPT_M3.md')),files={})
sub=read(P('submitted.json'))
stops=read(P('stops.json'))
audit=['# 20 条输入核验','',f'完整参考稿 SHA-256 为 {digest(rf)}。只读取题面、需求（去预算列）、四列表及终局。原稿无效交卷保留原终局说明。有交卷时仅保留终止码，并以[冻结轨迹](https://github.com/slyfeness/ledgercredit-private-review/tree/f154fe7d2c0c878a2406047e6cf86b1bf13b7ba6/experiments/chain-local-e2e-v135-r451-20261130/NEW20C_INPUTS_V12_NOGOLD)同名 md 的正式交卷字段替代摘要，保留内部换行。表中标出该字段起始行。原始轨迹逐文件核对来源 SHA256SUMS，停止码来自同提交 NEW20C_MANIFEST.json。16、20 题面空白字符差异按参考稿保留。','', '输入逐条核对需求编号、工具步、证据编号及终止码。系统消息按分隔行之间的 UTF-8 原文取用。无账本、判定、编辑提示、标准答案。旧六条逐字对照两轮 RAW 的 user 字段。','', '|编号|搜索|需求|证据|认知|交卷行|历史一致|输入 SHA-256|','|---|---:|---:|---:|---:|---|---|---|']
cfg=read(o/'CONFIG.json')
cfg.update(baseline='bec749a5ba5b1f4f4324be389a4005596c974e39',prior01=cfg.pop('commit'),prior01_manifest=cfg.pop('manifest_blob'),prior01_sha=cfg.pop('source_sha256'),pilot02_sha=digest(o/'SHA256SUMS'),prompt_sha256=h['prompt_sha256'],scheduler='two independent queues, 3 workers each, longest first, six prior routes fixed')
for i in range(2):
 a=shlex.split((o/f'runtime/replica-{i}/launch.txt').read_text())
 assert cfg['launch'][i]==a[a.index('--tensor-parallel-size'):]
diff=[]
for j,c in enumerate(re.split('(?m)^# NEW20C ',rf.read_text())[1:],1):
 i=c[:2]; assert int(i)==j
 k='new20c_'+i
 t=sub[i]; n,stop=stops[k]
 assert t['steps']==n and stop in c.split('## 终局')[1].split('## 证据')[0]
 a=c[c.index('## 原题\n'):c.index('## 四列思维链')]
 assert a.splitlines()[1].split()==t['question'].split()
 b=c[c.index('## 四列思维链'):c.index('## 终局')]
 end=c.split('## 终局\n')[1].split('## 证据与认知账本')[0].strip()
 if t['final']:end=stop+'\n\n正式交卷:\n'+t['final']
 user=re.sub(r'(?m)^(\| .+? \| .+? \|) [^|\n]+ \|$',r'\1',a)+b+'## 终局\n'+end+'\n'
 def ids(ch,s):return re.findall(r'(?m)^\| ('+ch+r'\d+) \|',s)
 demands=ids('C',a)
 e=ids('E',c); z=ids('J',c)
 assert demands==ids('C',user)==[f'C{x+1}' for x in range(len(demands))] and demands
 assert ids('S',user)==[f'S{x+1}' for x in range(n)]
 assert set(re.findall(r'E\d\d',b))<=set(e) and b in user
 assert all(l.rsplit(' | ',1)[0]+' |' in user for l in a.splitlines() if l.startswith('| C'))
 path=P('INPUTS')/(k+'.md')
 path.write_text(user)
 same=None
 if k in cfg['requests']:
    for old in [o1,o]:
        rr=read(old/'RAW'/(k+'.json'))
        q=rr['request']; oldmsg=q.pop('messages')[1]['content']
        assert q.pop('max_tokens')+rr['raw_response']['usage']['prompt_tokens']==98304
        assert cfg['requests'][k]==dict(fixed=q,replica=rr['replica'])
        assert oldmsg==(o/'INPUTS'/(k+'.md')).read_text()
    same=user==oldmsg
    if not same:
        diff.extend(difflib.unified_diff(oldmsg.splitlines(),user.splitlines(),k+' prior',k+' current',n=0,lineterm=''))
 h['files'][k]=dict(input_sha=digest(path),raw_sha=t['sha'],stop=stop,steps=n,needs=demands,evidence=e,cognition=z,identical=same,submit_line=t['line'])
 audit.append(f"|{i}|{n}|{len(demands)}|{len(e)}|{len(z)}|{t['line'] or '—'}|{same if same!=None else '—'}|{digest(path)}|")
 print(i,n,len(e),len(z),same)
assert [len(h['files']),sum(len(x['evidence']) for x in h['files'].values()),sum(len(x['cognition']) for x in h['files'].values())]==[20,129,128]
for j,k in enumerate(sorted((k for k in h['files'] if k not in cfg['requests']),key=lambda k:-stops[k][0])):
 cfg['requests'][k]=dict(replica=j%2,fixed=dict(cfg['requests']['new20c_01']['fixed'],cache_salt='m3-pilot-01-'+k))
write(P('CONFIG.json'),cfg)
write(P('INPUT_HASHES.json'),h)
P('INPUT_AUDIT.md').write_text('\n'.join(audit)+'\n\n## 与旧轮差异\n\n~~~diff\n'+'\n'.join(diff)+'\n~~~\n')
print('prompt',h['prompt_sha256'])
