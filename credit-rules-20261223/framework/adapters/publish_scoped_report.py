import subprocess,os,sys,hashlib,tempfile,io,tarfile,re
from pathlib import Path
env={k:v for k,v in os.environ.items() if not k.lower().endswith('_proxy')}
env.update(GIT_NO_LAZY_FETCH='1',NO_PROXY='*',GIT_TERMINAL_PROMPT='0',GIT_AUTHOR_NAME='Codex',GIT_COMMITTER_NAME='Codex',GIT_AUTHOR_EMAIL='codex@users.noreply.github.com',GIT_COMMITTER_EMAIL='codex@users.noreply.github.com')
url='https://github.com/slyfeness/ledgercredit-private-review.git'
ref='refs/heads/review/upgrade-v1-20261215'
old_prefix='experiments/upgrade-v1-20261215/'
prefix=old_prefix
archive_path, subtree, expected, subject = sys.argv[1:]
roots = (subtree.rstrip("/")+"/",)
def g(*cmd,input=None):
 return subprocess.check_output(['git','-c','http.proxy=','-c','https.proxy=','-c','http.https://github.com.proxy=','-c','http.version=HTTP/1.1','-c','core.autocrlf=false',*cmd],input=input,env=env)

archive=Path(archive_path).read_bytes()
files={}
with tarfile.open(fileobj=io.BytesIO(archive),mode='r:*') as tar:
 for f in tar:
  assert f.isfile() and re.fullmatch(r'[\w./-]+',f.name) and not f.name.startswith('/') and '..' not in f.name and f.size<50_000_000 and f.name not in files
  files[f.name]=tar.extractfile(f).read()
dig=lambda x:hashlib.sha256(x).hexdigest()
assert all(any(n.startswith(d) for d in roots) for n in files)
for d in roots:
 sums={d+n:h for h,n in (x.split('  ',1) for x in files[d+'SHA256SUMS'].decode().splitlines())}
 assert sums=={n:dig(b) for n,b in files.items() if n.startswith(d) and n!=d+'SHA256SUMS'}
assert not any(re.search(rb'(?<![A-Za-z0-9_])(?:sk-|hf_(?!(?:config(?:_path)?|home|hub_offline|datasets_offline)\b)|ghp_|github_pat_|api_key)|Authorization:\s*Bearer',data,re.I) for data in files.values())
print('inputs ok',len(files),[dig(files[d+'SHA256SUMS']) for d in roots],flush=True)
def bare(t):
 g('init','--bare','-q',t)
 return lambda *a,**kw:g('-C',t,*a,**kw)
with tempfile.TemporaryDirectory(dir=Path.cwd()/"staging") as tmp:
 git=bare(tmp)
 git('remote','add','origin',url)
 assert git("ls-remote","origin",ref).decode().split()[0]==expected
 main=git("ls-remote","origin","refs/heads/main").decode().split()[0]
 git('fetch','-q','--no-tags','--depth=1','--filter=blob:none','origin',ref)
 base=git('rev-parse','FETCH_HEAD').decode().strip()
 assert base==expected
 old_entries=git('ls-tree','-r','-z',base+':'+old_prefix.rstrip('/')).split(b'\x00')
 old_blobs=b''.join(entry.split(b'\t',1)[0].split()[2]+b'\n' for entry in old_entries if entry)
 assert old_blobs.strip()
 old=bare(os.path.join(tmp,'prev'))
 old('fetch','-q','--no-tags','--stdin',url,input=old_blobs)
 stream=io.BytesIO(old('cat-file','--batch',input=old_blobs))
 for obj in old_blobs.splitlines():
  key,typ,size=stream.readline().split()
  assert key==obj and typ==b'blob'
  assert git('hash-object','-w','--stdin',input=stream.read(int(size))).strip()==obj
  assert stream.read(1)==b'\n'
 git('read-tree',base)
 assert all(not git('ls-files',prefix+d).strip() for d in roots)
 lines=b''
 for n,b in sorted(files.items()):
  oid=git('hash-object','-w','--stdin',input=b).strip()
  lines+=b'100644 '+oid+b'\t'+(prefix+n+'\n').encode()
 git('update-index','--index-info',input=lines)
 tree=git('write-tree','--missing-ok').decode().strip()
 c=git('commit-tree',tree,'-p',base,'-m',subject).decode().strip()
 assert all(any(n.startswith(prefix+d) for d in roots) for n in git('diff-tree','--no-renames','-r','--no-commit-id','--name-only',base,c).decode().splitlines())
 assert set(git("ls-files",*(prefix+d for d in roots)).decode().splitlines())=={prefix+n for n in files}
 print('base',base,'new',c,flush=True)
 print('FILES',len(files),flush=True)
 git('push','--no-thin','origin',c+':'+ref)
 assert git('ls-remote','origin',ref).decode().split()[0]==c
 print('HEAD_OK',c,flush=True)

with tempfile.TemporaryDirectory(dir=Path.cwd()/"staging") as tmp:
 git=bare(tmp)
 git('remote','add','origin',url)
 git('fetch','-q','--no-tags','--depth=1','--filter=blob:none','origin',ref)
 assert git('rev-parse','FETCH_HEAD').decode().strip()==c
 entries=git('ls-tree','-r','-z',c+':'+prefix.rstrip('/')).decode().split('\x00')
 tree_paths = [(info.split()[2], name) for info,name in (line.split('\t',1) for line in entries if line)]
 names={n:o for o,n in tree_paths if any(n.startswith(d) for d in roots)}
 assert set(names)==set(files)
 ids=sorted(set(names.values()))
 pack=('\n'.join(ids)+'\n').encode()
 for n,o in names.items():
  b=files[n]
  assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==o
 print('REMOTE_TREE_BLOBS_OK',len(names),flush=True)
 git=bare(tmp+'-objects' if False else os.path.join(tmp,'objectsCheck'))
 git('fetch','-q','--no-tags','--stdin',url,input=pack)
 stream=io.BytesIO(git('cat-file','--batch',input=pack))
 remote={}
 for oid in ids:
  key,typ,size=stream.readline().decode().split()
  assert key==oid and typ=='blob'
  remote[oid]=dig(stream.read(int(size)))
  assert stream.read(1)==b'\n'
 assert all(remote[names[n]]==dig(b) for n,b in files.items())
 assert g('ls-remote',url,'refs/heads/main').decode().split()[0]==main
 print('MAIN_UNCHANGED',main,flush=True)
 print('SHA256_VERIFIED',len(names),c,flush=True)
