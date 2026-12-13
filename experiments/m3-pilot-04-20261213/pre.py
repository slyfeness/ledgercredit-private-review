from pathlib import Path as P
from service_backend_m2ind import read,write,digest
import json,re,hashlib,time,shlex,difflib,shutil
o=P('../m3-pilot-03-20261213')
assert not P('SEAL.json').exists()
src='2da25571930335e171ee732a737eed73c4a7d822'
origin='f154fe7d2c0c878a2406047e6cf86b1bf13b7ba6'
m=(o/'SHA256SUMS').read_bytes()
assert hashlib.sha1(b'blob %d\0'%len(m)+m).hexdigest()=='c4515ae678d59cc4406a73528b5d5010db33604d'
for line in m.decode().splitlines():
 h,n=line.split('  ')
 if n in ('CONFIG.json','PROMPT_M3.md','INPUT_HASHES.json','COST.json','service_backend_m2ind.py','stops.json') or n.startswith(('INPUTS/','RAW/')):assert digest(o/n)==h
for n in ['service_backend_m2ind.py','batch.sh','serve_sep.sh','smoke_m2ind.py']:assert digest(P(n))==digest(o/n)
assert digest(P('RUN_CODEX.md'))=='972fb7a8fa2de21f71ad4001905cc82084c92ddb413a07ee7ba9805c9c2afba4'
b=P('RUN_CODEX.md').read_text().split('--- BEGIN JUDGE PROMPT ---\n')[1].split('\n--- END JUDGE PROMPT ---')[0]
prev=(o/'PROMPT_M3.md').read_text()
before,mid=b.split('# 第二部分：怎样阅读和分析思维链\n')
after=mid[mid.index('# 第三部分：识别四类信用事件'):]
method=prev[prev.index('# 一、理解搜索 Agent 的解题过程'):prev.index('# 二、根据实际解题过程判别信用事件')]
a=before+method+after
assert prev!=a!=b
for g,s in zip('AB',[a,b]):P(f'PROMPT_{g}.md').write_text(s)
ps={g:digest(P(f'PROMPT_{g}.md')) for g in 'AB'}
assert ps['B']=='0df63583ca74b35603c84d96b9db65d8ee303c20dc81f62eb68d7c72370f0c40'
P('PROMPT_DIFF.md').write_text('# A → B\n\n仅替换第二部分（含节标题）。A 逐字取 Pilot-03 的第 10–138 行，B 取指令分隔行之间。保留两端空行。两组共用第一、三、四部分及共同要求。\n\n~~~diff\n'+''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'A','B'))+'~~~\n')
ids=read(P('log_source.json'))
assert list(ids)==['new20c_'+i for i in '01 02 05 06 09 13 15 18 19'.split()]
cfg=read(o/'CONFIG.json')
old=read(o/'INPUT_HASHES.json')
assert cfg['prompt_sha256']==old['prompt_sha256']==digest(o/'PROMPT_M3.md')
rf=P('../NEW20C-reference-20261213/NEW20C_M2_理想思维链与账本_完整20条参考稿.md')
assert digest(rf)==old['source']=='3778b26c766bd1b07f7b2bd8b9a7eef96d7184952d51ccb5ad01016beed7d4db'
for i in range(2):
 cmd=shlex.split((o/f'runtime/replica-{i}/launch.txt').read_text())
 assert cmd[cmd.index('--tensor-parallel-size'):]==cfg['launch'][i]
cfg.update(previous_prompt_sha256=cfg.pop('prompt_sha256'),prompts=ps,pilot03=src,log_commit=origin,run_order=['A','B'],scheduler='two queues, each concurrency 3, descending stage count, fixed routes from Pilot-03',attempts=1,requests={k:cfg['requests'][k] for k in ids})
write(P('CONFIG.json'),cfg)
P('INPUTS').mkdir(exist_ok=True)
lines=['# 九条输入核对','',f'[Pilot-03](https://github.com/slyfeness/ledgercredit-private-review/tree/{src}/experiments/m3-pilot-03-20261213/) 的 SHA256SUMS Git 对象已核对。逐条比对原始请求、输入文件、冻结摘要和参考稿四列表。参考稿 SHA-256 为 '+digest(rf)+'。',f'[原始日志存档](https://github.com/slyfeness/ledgercredit-private-review/tree/{origin}/experiments/chain-local-e2e-v135-r451-20261130/) 取 NEW20C_INPUTS_V12_NOGOLD 逐步记录和 NEW20C_MANIFEST.json。按归档核对调用、返回后有无生成、正式提交及停止类型。原始采集目录已不在旧路径，使用其冻结日志导出和终止记录，未使用判定或参考标签。行列索引见 LOCATIONS.json。','','A、B 共享同一套 user 字节。A 只沿用旧版阅读段，旧完整提示词、接口与此次不同，两组均重新运行。','','|轨迹|搜索|终止|末条第四列|输入 SHA-256|','|---|---:|---|---|---|']
loc={}
for k,log in ids.items():
 n=log['steps'];stop=log['stop']
 p=P('INPUTS',k+'.md')
 shutil.copyfile(o/p,p)
 r=old['files'][k]
 assert digest(p)==r['input_sha']
 u=p.read_text()
 assert u.split('## 四列思维链')[1].split('## 终局')[0] in rf.read_text()
 assert stop in u and read(o/'stops.json')[k]==[n,stop]
 raw=read(o/'RAW'/(k+'.json'));q=raw['request']
 assert q.pop('messages')==[dict(role='system',content=prev),dict(role='user',content=u)]
 assert q.pop('max_tokens')+raw['raw_response']['usage']['prompt_tokens']==98304
 assert cfg['requests'][k]==dict(fixed=q,replica=raw['replica'])
 md=P('../chain-local-m2ind-20261212/inputs',p.name)
 assert digest(md)==log['md_sha']==r['raw_sha']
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
    elif stop=='CONTEXT_LIMIT_STOP':assert not thought and dest is None
    elif stop=='GENERATION_LENGTH_STOP':assert thought and dest=='S'+str(j+1)
    else:assert dest=='Final' and blk.split('正式交卷:',1)[1].strip()==u.split('正式交卷:',1)[1].strip()
    ix['S'+str(j)]=dict(c1='S'+str(j),c2='S'+str(j),c3='S'+str(j),c4=dest,after_present=bool(thought))
 loc[k]=dict(steps=n,input_sha=digest(p),log_sha=digest(md),stop=stop,rows=ix,tail=dest)
 print(k,n,dest)
 lines.append(f'|{k}|{n}|{stop}|{dest or "无后续生成"}|{digest(p)}|')
write(P('LOCATIONS.json'),loc)
P('INPUT_AUDIT.md').write_text('\n'.join(lines)+'\n')
names='RUN_CODEX.md PROMPT_A.md PROMPT_B.md PROMPT_DIFF.md CONFIG.json LOCATIONS.json INPUT_AUDIT.md log_source.json pre.py driver.py service_backend_m2ind.py'.split()+[str(x) for x in sorted(P('INPUTS').glob('*.md'))]
compile(P('driver.py').read_text(),'driver.py','exec')
write(P('SEAL.json'),dict(at=time.time(),files={n:digest(P(n)) for n in names},ops={n:digest(P(n)) for n in ['batch.sh','serve_sep.sh','smoke_m2ind.py']}))
print('SEALED',ps)

