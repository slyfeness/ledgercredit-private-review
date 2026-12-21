from common import *
from zipfile import ZipFile,ZIP_DEFLATED
from datetime import datetime,timezone
import stat
root=P.cwd()
dst=root.parent/'E2E-40-01.zip'
assert len(get('VERIFY.json'))==len(get('LOCATIONS.json')) and len(get('STATS.json')['per_question'])==40
assert all(get('idle-'+n+'.json')['four_idle'] for n in ['needs','base','mtp'])
for name in ['sources.py','prepare.py','audit_source.py','weights.py','needs.py','bridge.py','common.py','cost.py','check.py','build40.py','pack.py','run.sh','run.log','timing.py','post.sh','hardware.py','estimate.py','continue.log','continue.sh','prepare_m2.py','after_m2.py','length.py','diag_m2.py']:
 write('DRIVER/'+name,(root.parent/name).read_bytes())
for k,v in roster.items():
 p=P('READ',k+'.md');s=text(p)
 assert all('## '+str(i)+'. ' in s for i in range(1,11))
 if k not in get('LOCATIONS.json'):
  assert k=='new20c_11' and not P('OUTPUTS',m,k+'.md').exists()
  continue
 assert text('OUTPUTS/'+m+'/'+k+'.md') in s
 assert text('RENDERED/'+k+'.md') in s
 assert k+'.md' in text('INDEX.md')
 for link in re.findall(r'\]\((\.\./[^) \r\n]+|(?:READ|SIGNALS)/[\w.]+)\)',s):
  if '..' in link[:3] and not (p.parent/link).exists():raise ValueError((k,link))
 if v['auto']:assert digest(P('TRAJECTORIES',k+'.json'))==v['source_sha']
def publishable(p):
 path=p.relative_to(root)
 if path.as_posix() in ('ledgercredit/flow.sh','ledgercredit/paired.sh','SCHEDULE_LOWER_SCENARIO.json','COST/U6T-salt.json'):return False
 if p.is_symlink() or '__pycache__' in path.parts or 'cache' in path.parts:return False
 if path.parts[0].startswith('service-'):
  return p.suffix in ['.json','.csv','.txt','.log'] and not 'cache' in path.parts
 return path.name!='SHA256SUMS.txt' and not path.name.endswith('.part')
files=sorted(p for p in root.rglob('*') if p.is_file() and publishable(p))
assert not any(p.stat().st_size>=50000000 for p in files)
scan=re.compile(rb'(?i)(?<![0-9a-z])(?:s[k]-[A-Za-z0-9_-]{16,}|h[f]_[a-z0-9]{15,}|gh[p]_[a-z0-9]{16,}|github[_]pat_[a-z0-9_]{16,}|api[_]key[\'"]?\s*[:=]\s*[\'"]?[a-z0-9_-]{12,}|authorization:\s*bearer\s+\S{8,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)')
dig={}
for p in files:
 b=p.read_bytes()
 a=scan.search(b)
 if a:raise ValueError(('possible credential',str(p.relative_to(root)),a.start()))
 dig[p.relative_to(root).as_posix()]=hashlib.sha256(b).hexdigest()
write('SHA256SUMS.txt',''.join(h+'  '+n+'\n' for n,h in dig.items()))
dig['SHA256SUMS.txt']=digest(P('SHA256SUMS.txt'))
with ZipFile(dst.with_suffix('.part'),'w',ZIP_DEFLATED,compresslevel=5) as z:
 for p in dig:z.write(root/p,'E2E-40-01/'+p)
with ZipFile(dst.with_suffix('.part')) as z:
 assert len(z.namelist())==len(dig)
 for p,h in dig.items():assert hashlib.sha256(z.read('E2E-40-01/'+p)).hexdigest()==h,p
dst.with_suffix('.part').replace(dst)
res=dict(files=len(dig),sha256=digest(dst),bytes=dst.stat().st_size,credential_hits=0,verified=len(dig),done_utc=datetime.now(timezone.utc).isoformat())
write('../RECEIPT.json',res)
print('PACKED',res)
