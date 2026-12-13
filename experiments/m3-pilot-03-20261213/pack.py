from pathlib import Path
import json,hashlib,re,tarfile,io
from service_backend_m2ind import read,write,digest
names='REPORT.md QUALITY.md INPUT_AUDIT.md INPUT_HASHES.json PROMPT_M3.md SEAL.json COST.json GPU_IDLE.json driver.py service_backend_m2ind.py verify.py pack.py evaluate.py EVALUATION.json LABELS.json RUN_CODEX.md COMPARISON.md CONFIG.json REQUEST_SEAL.json pre.py analysis.json make_ref.py stops.json submitted.json'.split()
for folder in ['RAW','INPUTS','OUTPUTS','REFERENCE']:
    names+=sorted(str(x) for x in Path(folder).iterdir() if x.is_file())
pat=re.compile(rb'(?i)(?:\bsk[-][a-z0-9_-]{8,}|\bhf[_][a-z0-9]{8,}|\bgh[pousr][_][a-z0-9_]{8,}|\bgithub[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----)')
def check(n):
    p=Path(n)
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
    for n in sorted(names)+['SHA256SUMS']:
        if n=='SHA256SUMS':
            Path(n).write_text(''.join(h+'  '+k+'\n' for k,h in dig.items()))
        content=check(n)
        dig[n]=hashlib.sha256(content).hexdigest()
        info=tarfile.TarInfo(n)
        info.size=len(content)
        t.addfile(info,io.BytesIO(content))
print('packed',len(dig),'files, secret scan 0, bytes',Path('DEV.tar.gz').stat().st_size)

