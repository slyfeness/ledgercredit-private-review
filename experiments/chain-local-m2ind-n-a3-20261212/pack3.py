import tarfile
from prepare import *
files='PREPARED.json TESTS.log FREEZE.json PROMPT_A2_C3.md prepare.py freeze.py c3.py drive.py request_m2ind.py run_m2ind.py service_backend_m2ind.py m2ind.py narr44.py stage_chain.py assemble3.py audit3.py BUDGETS.json BASE_BUDGETS.json GPU_IDLE.json METRICS.json REPORT.md QUALITY.md pack3.py post.py spot.py report3.py FREEZE.json PROPOSITIONS.json PROTOCOL.md freeze_probes.py targets.txt RUN.json SPOT_PROTOCOL.json SPOTS.json sweep.py emptycheck.py EMPTY_CHECK.json LINE_AUDIT.json SPOT_REVIEW.tsv labels.txt spots.txt JUDGMENTS.tsv'.split()
files=list(dict.fromkeys(files))
for arm in ['Low','Greedy']:
    files.extend(arm+'/'+f for f in ['REUSED.json','CHECKS.json','ANOMALIES.json','JOBS.jsonl','C3/DONE.json','C3/TOKENS.json'])
    for sub,pat,n in [('C3/RAW_M2IND','*/*/*_c3.json',346),('CHAINS','*/*.md',40),('LEDGERS','*/*.json',40)]:
        allfiles=list((Path(arm)/sub).glob(pat))
        assert len(allfiles)==n
        files.extend(map(str,allfiles))
    assert all(len(list((Path(arm)/'CHAINS'/ps).glob('*.md')))==20 for ps in ['pass1','pass2'])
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
