import tarfile,json,hashlib
from prepare import *
files=['PREPARED.json','TESTS.log','JOBS.jsonl','verify2.py','FREEZE.json','PROMPT_A2_C3.md','prompt_src.md','prepare.py','c3.py','drive.py','request_m2ind.py','run_m2ind.py','service_backend_m2ind.py','m2ind.py','narr44.py','stage_chain.py','assemble2.py','audit2.py','show.py','BUDGETS.json','GPU_IDLE.json','REUSED.json','METRICS.json','CHECKS.json','ANOMALIES.json','REPORT.md','QUALITY.md','pack2.py','post.py','sample2.py','report2.py','ANCHORS.tsv','RECORD_AUDIT.tsv','SPOT_CHECKS.json']
for sub in ['C3','CHAINS','LEDGERS']:
    files += [str(f) for f in Path(sub).rglob('*') if f.is_file()]
assert len(list(Path('C3').rglob('*_c3.json')))==346
for ps in ('pass1','pass2'):
    assert len(list((Path('CHAINS')/ps).glob('*.md')))==20
    assert len(list((Path('LEDGERS')/ps).glob('*.json')))==20
assert len(list(Path('C3').rglob('*.json')))==348
for name in files:
    p=Path(name)
    assert p.is_file() and not p.is_symlink() and p.stat().st_size>0,name
    if name.endswith('.json'):read(p)
for name,h in read(R/'FREEZE.json').items():assert sha(R/name)==h
Path('SHA256SUMS').write_text(''.join(sha(Path(n))+'  '+n+'\n' for n in sorted(files)))
with tarfile.open('DEV.tar','w') as t:
    for n in sorted(files+['SHA256SUMS']):t.add(n)
print('Pack',len(files)+1,Path('DEV.tar').stat().st_size)
