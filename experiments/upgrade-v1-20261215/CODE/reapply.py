import os,subprocess,hashlib,ast,tempfile,re,json,shutil
from pathlib import Path
w=Path(os.environ['w'])
a=Path(os.environ['a'])
d=w/'deliver'
result={}
with tempfile.TemporaryDirectory(dir=w/'tmp') as scratch:
 for repo in ['CW-GRPO','verl-agent']:
  dest=Path(scratch)/repo
  changed=set()
  for patch in sorted((d/'PATCHES').glob(repo+'-*.patch')):
   b=patch.read_bytes()
   path=re.findall(r'^--- a/(\S+)$',b.decode(),re.M)
   assert len(path)==1
   path=path[0]
   assert '..' not in path and not path.startswith('/')
   t=dest/path
   if not t.exists():
    t.parent.mkdir(parents=True,exist_ok=True)
    if t.suffix=='.sh':
     shutil.copyfile(a.parent/'integrated'/repo/path,t)
    else:t.write_bytes(subprocess.check_output(['git','-C',Path(os.environ['src'])/repo,'show','HEAD:'+path]))
   subprocess.run(['git','apply','--unidiff-zero','--whitespace=error','-'],input=b,cwd=dest,check=True)
   result[patch.name]=dict(path=path,sha256_after_patch=hashlib.sha256(t.read_bytes()).hexdigest())
   changed.add(path)
  for path in changed:
   t=dest/path
   assert t.read_bytes()==(w/'work'/repo/path).read_bytes(),path
   if path.endswith('.py'):compile(t.read_bytes(),path,'exec')
   else:subprocess.run(['bash','-n',t],check=True)
print('REAPPLIED',len(result))
(d/'ENV/patch-check.json').write_text(json.dumps(result,indent=2)+'\n')
