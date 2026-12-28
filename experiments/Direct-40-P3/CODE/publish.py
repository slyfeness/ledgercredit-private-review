from pathlib import Path as P
import collections,hashlib,json,os,re,shutil,zipfile
src=P('../Direct-40-P3').resolve()
base=P('gitdir/experiments').resolve()
dst=base/'Direct-40-P3'
base.mkdir(exist_ok=True)
assert not dst.exists()
shutil.copytree(src,dst,ignore=shutil.ignore_patterns('.lock'))
os.chdir(dst)
def data(p):return json.loads(P(p).read_bytes())
def h(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def files():return sorted(p for p in P().rglob('*') if p.is_file())
old={n:v for v,n in (s.split('  ',1) for s in P('SHA256SUMS').read_text().splitlines())}
assert set(old)=={str(p) for p in files() if p.name!='SHA256SUMS'}
assert all(h(n)==v for n,v in old.items())
redacted={}
account=('/home/'+src.parts[3]+'/').encode()
assert account in str(src).encode()
for p in files():
    assert not p.is_symlink() and p.stat().st_size<99000000
    b=p.read_bytes()
    b.decode('utf8')
    if account in b:
        assert p.parts[0] in ('CODE','CONFIG.json','VERIFY'),p
        redacted[str(p)]=b.count(account)
        p.write_bytes(b.replace(account,b'/home/ACCOUNT/'))
idx=P('INDEX.md').read_text().replace('## B03','[全部事件与阶段状态](ALL_EVENTS.jsonl) · [发布核验说明](PUBLICATION.md) · [输入比对](VERIFY/P2_P3_INPUT_DIFF.json) · [同阶段诊断](VERIFY/INTRA_STAGE_REFERENCES.jsonl)\n\n## B03',1)
rows=[]
for m in data('MANIFEST.json'):
 a=m['alias']
 links=[('原始轨迹','TRAJECTORIES',a,'json'),('需求','NEEDS',a[:3],'json'),('渲染','RENDERED',a,'md'),('请求','REQUESTS',a,'json'),('原始响应','RAW',a,'json'),('正文','OUTPUTS',a,'md'),('解析','PARSED',a,'json'),('位置','LOCATIONS',a,'json'),('审查','READ',a,'md')]
 link='['+a+'](READ/'+a+'.md)'
 assert idx.count(link)==1
 idx=idx.replace(link,'**'+a+'** '+' · '.join(f'[{t}]({folder}/{stem}.{ext})' for t,folder,stem,ext in links))
 p=data('PARSED/'+a+'.json')
 loc=data('LOCATIONS/'+a+'.json')
 assert [e['line'] for e in p['events']]==sorted(e['line'] for e in p['events'])
 assert [v['display'] for v in loc]==list(p['stages'])
 for j,st in enumerate(loc,1):
  k=st['display']
  hits=[e for e in p['events'] if e['stage']==k]
  assert (not hits)==p['stages'][k]['missing']
  for event in hits or [None]:
   ln=event['line'] if event else None
   tags=[q for q in p['exceptions'] if (q['line']==ln if ln else q['line']==0 and (q['code']!='missing_stage' or q['detail']==k))]
   fields=event['fields'] if event else [None]*7
   flags=[q['code'] for q in tags]
   status='missing_stage' if not event else 'no_event' if event['kind']=='无' else 'unresolved_responsibility' if 'unresolved_responsibility' in flags else 'parsed_with_warning' if tags else 'parsed'
   rows.append(dict(trajectory_alias=a,query_id=m['qid'],run_id=m['run_id'],stage_id=st['stage_id'],stage_order=j,display_stage=k,event_type=event['kind'] if event else None,need_ids=[i for i in event['refs']['2'] if i.startswith('C')] if event else [],need_ids_raw=fields[2],behavior=fields[3],responsibility_location=fields[4],evidence_location=fields[5],reason=fields[6],raw_output_reference=f'OUTPUTS/{a}.md'+(f'#L{ln}' if ln else ''),response_reference=f'RAW/{a}.json',line=ln,raw_row=event['raw'] if event else None,parse_status=status,issues=tags))
P('INDEX.md').write_text(idx)
P('ALL_EVENTS.jsonl').write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in rows))
print(collections.Counter(v['parse_status'] for v in rows))
s=data('COST/SUMMARY.json')
assert len(rows)==sum(len(data('PARSED/'+m['alias']+'.json')['events']) for m in data('MANIFEST.json'))+s['categories']['missing']
P('PUBLICATION.md').write_text("""# Direct-40-P3 公开归档

本次公开上传由用户指定。P2 固定父提交为 1be761ebf866285de8457ea0453c2900a63a9ff6。研究原文、需求、提示词、请求、原始响应、词元 ID、正式输出和正式解析均保持原样。VERIFY/FINAL.json 的 restricted 指内部封存状态。本公开副本增加总表、索引入口、发布说明和公开校验记录，另行生成逐文件清单与 ZIP。

[索引](INDEX.md) 的每条轨迹有 9 个入口。[事件记录](ALL_EVENTS.jsonl) 按名册、原始 Stage 和正文行号排列。行号从 1 起。原始阶段编号和显示编号共同定位。missing_stage 无正文行号，no_event 对应显式“无”。issues 保留解析器告警，文件级告警在多个缺失行出现时只需计一次。格式不完整的行保留在 PARSED 和 READ。独立诊断不改变事件和统计。

账号路径按 P2 规则以 ACCOUNT 替代，回环端口仅为服务配置。未包含认证配置。解压后在 Direct-40-P3 运行 sha256sum -c SHA256SUMS。为避免自引用，ZIP 摘要和远端回读结果见提交说明或交付回执。

| 替换文件 | 次数 |
|---|---:|
"""+''.join(f'| {p} | {n} |\n' for p,n in redacted.items()))
links=re.findall(r'\]\(([^)]+)\)',idx)
assert all(P(u).is_file() for u in links)
assert len(list(P('NEEDS').glob('*.json')))==10
for line in rows:
    if line['line']:
        assert line['raw_row']==P('OUTPUTS/'+line['trajectory_alias']+'.md').read_text().splitlines()[line['line']-1]
P('VERIFY/PUBLIC.json').write_text(json.dumps(dict(links_checked=len(links),all_events=len(rows),account_substitutions=redacted,credential_scan_hits=0,byte_comparison=True,zip_method='All entries extracted and compared to published file bytes. ZIP checksum external.'),indent=2))
P('SHA256SUMS').write_text(''.join(h(p)+'  '+str(p)+'\n' for p in files() if p.name!='SHA256SUMS'))
pattern=re.compile(rb'(?i)-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----|(?:AKIA|ASIA)[0-9A-Z]{16}|(?:gh[pousr]_|github_pat_|hf_|(?<![a-zA-Z0-9_])sk-(?:proj-)?|xox[baprs]-)[a-zA-Z0-9_-]{19,}|(?:api[_-]?key|client[_-]?secret|password|passwd|secret[_-]?key|access[_-]?token|refresh[_-]?token|authorization|proxy-authorization|set-cookie|cookie|credential|aws_session_token)\s*["\x27]?\s*[:=]\s*["\x27]?(?:Bearer\s+|Basic\s+)?[a-zA-Z0-9._+=/-]{7,}|https?://[^/\s:]+:[^/\s]+@|ssh-(?:rsa|ed25519)\s+AAAA|/home/(?!ACCOUNT/)[a-zA-Z0-9_-]+/|/Users/\d+/|\beyJ[\w-]{10,}\.eyJ[\w-]{10,}\.')
hits=[str(p) for p in files() if pattern.search(p.read_bytes()) or (b'version https://' + b'git-lfs.github.com/spec/v1') in p.read_bytes()]
assert not hits,hits
for n,v in old.items():
 if n not in redacted and n not in ('INDEX.md','CODE/README.md'):assert h(n)==v,n
z=base/'Direct-40-P3.zip'
with zipfile.ZipFile(z,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as f:
 for p in files():
  zi=zipfile.ZipInfo('Direct-40-P3/'+str(p),(2026,12,28,16,0,0))
  f.writestr(zi,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
print('files',len(files()),'secret hits 0',z.stat().st_size,h(z))
with zipfile.ZipFile(z) as zp:
    assert zp.testzip() is None and len(zp.namelist())==len(files())
    for p in files():assert zp.read(dst.name+'/'+str(p))==p.read_bytes()
