from pathlib import Path
import json,hashlib,re,tarfile,io
from build import hs,logs,groups,read
names='REPORT.md STATS.json CONFIG.json MESSAGE_SEAL.json REQUEST_AUDIT.json PROMPT_M3_SIMPLE.md LOCATIONS.json TIMEOUT.json RESUME/FROZEN.json RESUME/PRE.json RESUME/POST.json RESUME/DISPATCH.json RESUME/COST.json METRICS/S2/INTERRUPTED.json'.split()
names+=['CODE/'+n for n in 'build.py driver.py mapping.py service_backend_m2ind.py parse_simple.py test_simple.py test_boot.py complete.py summary.py verify_complete.py pack_complete.py partial_cost.py resume.py resume_check.py'.split()]
for n in ['mapping.py','service_backend_m2ind.py']:
    assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==hs['CODE/'+n]
for g in groups:
    names.extend('METRICS/'+g+'/'+n+'.json' for n in ('COST','PRE','POST','TELEMETRY'))
    for d,suf in [('REQUESTS','.json'),('RAW','.json'),('OUTPUTS','.md'),('MAPPED_OUTPUTS','.json'),('OUT/COMPATIBLE','.md')]:
        expected={str(Path(d,g,k+suf)) for k in logs}
        assert expected=={str(z) for z in Path(d,g).iterdir()} and len(expected)==20
        names+=sorted(expected)
    retried=sorted(str(p) for p in Path('RAW/RETRIED',g).glob('*.json'))
    assert len(retried)==0 and read('STATS.json')['costs'][g]['resends']==int(g=='S2')
    names+=retried
names.extend('OUT/SIDE_BY_SIDE/'+k+'.md' for k in logs)
assert len(names)==len(set(names))
pat=re.compile(rb'(?i)(?:sk[-]|hf[_]|ghp[_]|\bsk[-][a-z0-9_-]{8,}|\bhf[_][a-z0-9]{8,}|\bgh[pousr][_][a-z0-9_]{8,}|github[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----)')
def check(n):
    p=Path(n).name if n.startswith('CODE/') else n
    p=Path(p)
    assert p.is_file() and not p.is_symlink() and (p.stat().st_size or n.startswith('OUTPUTS/'))
    b=p.read_bytes()
    b.decode()
    if n.endswith('.json'):json.loads(b)
    if n.endswith('.py'):compile(b,n,'exec')
    if pat.search(b):
        print('STOP secret scan',n)
        raise SystemExit(1)
    assert not re.search(rb'/(?:persist_data|file_storage01)/home/',b),n
    return b
with tarfile.open('DEV.tar.gz','w:gz',compresslevel=1) as t:
    dig={}
    for n in sorted(names)+['SHA256SUMS']:
        if n=='SHA256SUMS':
            Path(n).write_text(''.join(h+'  '+k+'\n' for k,h in dig.items()))
        content=check(n)
        dig[n]=hashlib.sha256(content).hexdigest()
        info=tarfile.TarInfo(n)
        info.size=len(content)
        t.addfile(info,io.BytesIO(content))
print('packed',len(dig),'files, secret scan 0, bytes',Path('DEV.tar.gz').stat().st_size)

