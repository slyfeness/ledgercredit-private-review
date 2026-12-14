from baseline import *
import io,tarfile,re
ns=read(R/'END.json')['groups']
files=list(read(R/'FREEZE.json')['files'])+['REPORT.md','GPU_IDLE.json','FREEZE.json','STRUCTURE.json','DECISION.json','END.json','report.py','structure.py','pack.py','idle.py','audit.py','precheck.py']
if (R/'SKIPPED.json').exists():files.append('SKIPPED.json')
for k in ns:
    raw=sorted((R/k/'RAW_M2IND/pass1').glob('*/*.json'))
    assert len(raw)==687
    files.extend(str(x.relative_to(R)) for x in raw)
    files.extend(k+'/'+n+'.json' for n in ['ORDER','SAMPLES','METRICS'])
assert len(files)==len(set(files))
pat=re.compile(rb'(?i)(?:\bsk[-][a-z0-9_-]{8,}|\bhf[_][a-z0-9]{8,}|\bgh[pousr][_][a-z0-9_]{8,}|\bgithub[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----)')
def check(n):
    p=R/n
    assert p.is_file() and not p.is_symlink() and p.stat().st_size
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
    for n in sorted(files)+['SHA256SUMS']:
        if n=='SHA256SUMS':
            (R/n).write_text(''.join(h+'  '+k+'\n' for k,h in dig.items()))
        content=check(n)
        dig[n]=hashlib.sha256(content).hexdigest()
        info=tarfile.TarInfo(n)
        info.size=len(content)
        t.addfile(info,io.BytesIO(content))
print('packed',len(dig),'files, secret scan 0, bytes',Path('DEV.tar.gz').stat().st_size)

