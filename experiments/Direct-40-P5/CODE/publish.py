from pathlib import Path as P
import collections,hashlib,json,os,re,shutil,zipfile
src=P('../Direct-40-P5').resolve()
base=P('gitdir/experiments').resolve()
dst=base/'Direct-40-P5'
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
rows=[json.loads(s) for s in P('ALL_EVENTS.jsonl').read_text().splitlines()]
links=re.findall(r'\]\(([^)]+)\)',P('INDEX.md').read_text())
assert all(P(u).is_file() for u in links)
assert len(list(P('NEEDS').glob('*.json')))==10
for r in rows:
    assert r['raw']==P(r['source'].split('#')[0]).read_text().splitlines()[r['line']-1]
P('PUBLICATION.md').write_text("""# 公开副本
研究输入、模型原始返回及思考、判断和证据映射、合并表、诊断均保留。仅将运行环境中的账号路径换为 ACCOUNT。ZIP 含完整展开目录，包本身的哈希在提交说明和回执中。展开后可在 Direct-40-P5 下执行 sha256sum -c SHA256SUMS。

文件 | 替换次数
---|---:
"""+''.join(f'{p} | {n}\n' for p,n in redacted.items()))
P('VERIFY/PUBLIC.json').write_text(json.dumps(dict(links_checked=len(links),all_events=len(rows),account_substitutions=redacted,credential_scan_hits=0,byte_comparison=True,zip_method='All entries extracted and compared to published file bytes. ZIP checksum external.'),indent=2))
P('SHA256SUMS').write_text(''.join(h(p)+'  '+str(p)+'\n' for p in files() if p.name!='SHA256SUMS'))
pattern=re.compile(rb'(?i)-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----|(?:AKIA|ASIA)[0-9A-Z]{16}|(?:gh[pousr]_|github_pat_|hf_|(?<![a-zA-Z0-9_])sk-(?:proj-)?|xox[baprs]-)[a-zA-Z0-9_-]{19,}|(?:api[_-]?key|client[_-]?secret|password|passwd|secret[_-]?key|access[_-]?token|refresh[_-]?token|authorization|proxy-authorization|set-cookie|cookie|credential|aws_session_token)\s*["\x27]?\s*[:=]\s*["\x27]?(?:Bearer\s+|Basic\s+)?[a-zA-Z0-9._+=/-]{7,}|https?://[^/\s:]+:[^/\s]+@|ssh-(?:rsa|ed25519)\s+AAAA|/home/(?!ACCOUNT/)[a-zA-Z0-9_-]+/|/Users/\d+/|\beyJ[\w-]{10,}\.eyJ[\w-]{10,}\.')
hits=[str(p) for p in files() if pattern.search(p.read_bytes()) or (b'version https://' + b'git-lfs.github.com/spec/v1') in p.read_bytes()]
assert not hits,hits
for n,v in old.items():
 if n not in redacted:assert h(n)==v,n
z=base/'Direct-40-P5.zip'
with zipfile.ZipFile(z,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as f:
 for p in files():
  zi=zipfile.ZipInfo('Direct-40-P5/'+str(p),(2026,12,28,16,0,0))
  f.writestr(zi,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
print('files',len(files()),'secret hits 0',z.stat().st_size,h(z))
with zipfile.ZipFile(z) as zp:
    assert zp.testzip() is None and len(zp.namelist())==len(files())
    for p in files():assert zp.read(dst.name+'/'+str(p))==p.read_bytes()
