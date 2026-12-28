from summarize import *
import zipfile
for phase in 'AB':
    for part in ['COST','OUTPUTS','RAW','REQUESTS','PARSED']:
        assert len(list(P(f'{phase}/{part}').glob('B*.*')))==40
for folder in ['LOCATIONS','TRAJECTORIES','J','EVIDENCE','MAPPING','READ']:
    assert len(list(P(folder).glob('B*.*')))==40
assert len(list(P('NEEDS').glob('*.json')))==10
for path in ('VERIFY','B/VERIFY'):
    assert len(list(P(path).glob('*.start')))==len(list(P(path).glob('*.end')))==40
    assert not list(P(path).glob('*.failure'))
assert not list(P().rglob('*.part'))
def digest(p):return sha(p.read_bytes())
files=sorted(p for p in P().rglob('*') if p.is_file() and p.name not in ('.lock','SHA256SUMS'))
assert not any(p.is_symlink() for p in files)
private=P('../Direct-40-P5.zip')
assert not private.exists()
sums=P('SHA256SUMS')
write(sums,''.join(digest(p)+'  '+str(p)+'\n' for p in files))
with zipfile.ZipFile(private,'x',zipfile.ZIP_DEFLATED) as z:
    for p in files+[sums]:z.write(p,'Direct-40-P5/'+str(p))
with zipfile.ZipFile(private) as z:
    assert not z.testzip()
    for p in files+[sums]:assert digest(p)==sha(z.read('Direct-40-P5/'+str(p)))
write(str(private)+'.sha256',digest(private)+'  '+private.name+'\n')
print('internal archive',len(files)+1,digest(private))
