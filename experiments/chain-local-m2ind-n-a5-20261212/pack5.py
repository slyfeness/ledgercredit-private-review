import tarfile
from prepare import *
files='INSTRUCTION.md PREPARED.json TESTS.log FREEZE.json PROMPT_C1.md PROMPT_C2.md PROMPT_C4.md prepare.py test5.py drive.py request_m2ind.py run_m2ind.py service_backend_m2ind.py m2ind.py narr44.py stage_chain.py assemble5.py audit5.py GPU_IDLE.json REPORT.md QUALITY.md pack5.py parse5.py attach.py report5.py PROBES.json PROTOCOL.md SEAL.json rd.py labels1.txt labels4.txt b2.txt C2.txt C14_REVIEW.tsv C2_REVIEW.tsv REUSED_C3.json CHECKS.json COST.json cost5.py targets.txt freeze.py verify5.py SCORES.json CALL_MAP.json ISSUES.json ASSEMBLY.json'.split()
for a,cl in arms.items():
    files.extend(a+'/'+n for n in ['BUDGETS.json','JOBS.jsonl','DONE.json','TOKENS.json'])
    raws=sorted(Path(a,'RAW_M2IND').glob('*/*/*.json'))
    assert len(raws)==(346 if cl!=4 else 336)
    files.extend(map(str,raws))
for version in ('A5-N','A5-T'):
    for sub,ext in [('CHAINS','md'),('LEDGERS','json')]:
        for p in ['pass1','pass2']:
            f=list(Path(version,sub,p).glob('*.'+ext))
            assert len(f)==20
            files.extend(map(str,f))
assert len(set(files))==len(files)
for name in files:
    p=Path(name)
    assert p.is_file() and not p.is_symlink() and p.stat().st_size>0,name
    if name.endswith('.json'):read(p)
    if name.endswith('.py'):compile(p.read_text(),name,'exec')
    if name.endswith('.jsonl'):assert len([json.loads(l) for l in p.read_text().splitlines()])==346
for name,h in read(R/'FREEZE.json').items():assert sha(R/name)==h
Path('SHA256SUMS').write_text(''.join(sha(Path(n))+'  '+n+'\n' for n in sorted(files)))
with tarfile.open('DEV.tar','w') as t:
    for n in sorted(files+['SHA256SUMS']):t.add(n)
print('Pack',len(files)+1,Path('DEV.tar').stat().st_size)
