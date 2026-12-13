from pathlib import Path
import json,hashlib,re,tarfile,io
from service_backend_m2ind import read,write,digest
names='REPORT.md INPUT_AUDIT.md LOCATIONS.json PROMPT_A.md PROMPT_B.md PROMPT_DIFF.md SEAL.json COST.json GPU_IDLE.json RUN_CODEX.md CONFIG.json REQUEST_SEAL.json STRUCTURE.json TESTS.txt'.split()
code='prepare.py driver.py service_backend_m2ind.py verify.py pack.py mapping.py test_mapping.py convert.py test_convert.py adapter.py test_adapter.py replay.py'.split()
names+=['CODE/'+n for n in code]
ids=list(read(Path('LOCATIONS.json')))
names+=['INPUTS/'+k+'.md' for k in ids]
for folder,suffix in [('RAW','.json'),('OUTPUTS','.md'),('MAPPED_OUTPUTS','.json')]:
    for g in 'AB':
        expected={str(Path(folder,g,k+suffix)) for k in ids}
        assert {str(x) for x in Path(folder,g).iterdir()}==expected
        names+=sorted(expected)
for folder in ['PARSED_FACTS','GENERATED_EVENTS','GENERATED_STATES','COMPATIBLE_OUTPUTS','CONVERSION_LOGS']:
    expected={folder+'/'+k+('.md' if folder=='COMPATIBLE_OUTPUTS' else '.json') for k in ids}
    assert {str(x) for x in Path(folder).iterdir()}==expected
    names+=sorted(expected)
assert len(names)==len(set(names))==134
pat=re.compile(rb'(?i)(?:\bsk[-][a-z0-9_-]{8,}|\bhf[_][a-z0-9]{8,}|\bgh[pousr][_][a-z0-9_]{8,}|\bgithub[_]pat[_]|api[_]key|authorization\s*[:]\s*bearer|-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----)')
def check(n):
    p=Path(n.removeprefix("CODE/"))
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

