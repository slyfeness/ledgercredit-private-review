from pathlib import Path
import json,hashlib,re,tarfile,io
from build import keys,groups,read,files
names='REPORT.md STATS.json CONFIG.json INPUT_AUDIT.json MESSAGE_SEAL.json REQUEST_AUDIT.json METRICS/COST.json METRICS/TELEMETRY.json'.split()+list(files)
names+=['CODE/'+n for n in 'build.py driver.py service_backend_m2ind.py analyze.py parse.py test_parse.py stage.py split.py final_stage.py mapping.py test_split.py test_stage.py test_mapping.py test_final_stage.py report.py verify.py pack.py'.split()]
for g in groups:
    names.extend('METRICS/'+g+'/'+n+'.json' for n in ('PRE','POST'))
    for d,suf in [('REQUESTS','.json'),('RAW','.json'),('OUTPUTS','.md'),('PARSED' if g[0]=='B' else 'MAPPED_OUTPUTS','.json')]:
        expected={str(Path(d,g,k+suf)) for k in keys(g)}
        assert expected=={str(z) for z in Path(d,g).iterdir()} and len(expected)==20
        names+=sorted(expected)
retried=sorted(str(p) for p in Path('RAW/RETRIED').glob('*/*.json'))
assert len(retried)==read('STATS.json')['cost']['resends']
names+=retried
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
