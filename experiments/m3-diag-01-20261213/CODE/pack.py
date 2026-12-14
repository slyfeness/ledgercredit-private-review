from pathlib import Path
import json,hashlib,re,tarfile,io
from build import hs,COMMIT,logs,groups,name
names='REPORT.md STATS.json CONFIG.json B_PREFIX_AUDIT.json MESSAGE_SEAL.json MESSAGE_HASHES.json ORDER.json PROMPT_M3.md LOCATIONS.json'.split()
names+=['CODE/'+n for n in 'build.py driver.py final_stage.py split.py mapping.py service_backend_m2ind.py statistics_diag.py test_diag.py verify_stats.py report.py pack.py'.split()]
for n in ['final_stage.py','split.py','mapping.py','service_backend_m2ind.py']:
    assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==hs['CODE/'+n]
for g in groups:
    names.extend('METRICS/'+g+'/'+n+'.json' for n in ('COST','PRE','POST','TELEMETRY'))
    names+=['OUT/SIGNALS/'+g+'.json']
    for d,suf in [('REQUESTS','.json'),('RAW','.json'),('OUTPUTS','.md')]:
        expected={str(Path(d,g,name(k,i)+suf)) for k,v in logs.items() for i in range(1,v['steps']+1)}
        assert expected=={str(z) for z in Path(d,g).iterdir()} and len(expected)==173
        names+=sorted(expected)
    for d,suf in [('MAPPED_OUTPUTS','.json'),('OUT/PARSE','.json'),('OUT/COMPATIBLE','.md'),('OUT/ASSEMBLED','.md')]:
        names.extend(d+'/'+g+'/'+k+suf for k in logs)
names+=['OUT/EVENTS/'+g+'.json' for g in ('A0',*groups)]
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

