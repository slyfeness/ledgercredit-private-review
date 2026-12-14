from pathlib import Path
import json,hashlib,re,tarfile,io
from service_backend_m2ind import read,write,digest
names='RUN_CODEX.md PROMPT_M3.md PROMPT_DIFF.md CONFIG.json INPUT_AUDIT.md LOCATIONS.json COST.json REPORT.md GPU_IDLE.json SEAL.json REQUEST_SEAL.json STRUCTURE.json STAGE_CHECK.json ROW_AUDIT.json CONFIG_DIFF.md'.split()
names+=['CODE/'+n for n in 'split.py test_split.py test_queue.py mapping.py test_mapping.py service_backend_m2ind.py prepare.py driver.py seal.py verify.py pack.py stage.py test_stage.py final_stage.py test_final_stage.py row_audit.py'.split()]
ids=list(read(Path('LOCATIONS.json')))
names+=['INPUTS/'+k+'.md' for k in ids]
for folder,suffix in [('STAGE_ANALYSIS','.json'),('STATE_HISTORY','.json'),('COMPATIBLE_OUTPUTS','.md'),('CONVERSION_LOGS','.json'),('RAW','.json'),('OUTPUTS','.md'),('MAPPED_OUTPUTS','.json')]:
    expected={str(Path(folder,k+suffix)) for k in ids}
    assert {str(x) for x in Path(folder).iterdir()}==expected
    names+=sorted(expected)
assert len(names)==len(set(names))==191
pat=re.compile(rb'(?i)(?:sk[-]|hf[_]|ghp[_]|\bsk[-][a-z0-9_-]{8,}|\bhf[_][a-z0-9]{8,}|\bgh[pousr][_][a-z0-9_]{8,}|\bgithub[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----)')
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

