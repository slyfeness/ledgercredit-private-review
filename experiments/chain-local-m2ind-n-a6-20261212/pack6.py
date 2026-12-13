from prepare import *
import tarfile
from cost6 import arms
files=list(read(R/'FREEZE.json'))
files+='FREEZE.json FREEZE_pre.json CONFIG_pre.json COMBINATION.json REUSED_C12.json CALL_MAP.json ASSEMBLY.json ISSUES.json GPU_IDLE.json audit6.py edge6.py anomalies6.py REASONING_REPEATS.json cost6.py COST.json mini6.py read6.py refs.py score6.py SCORES.json LABELS.json SPOT_LABELS.json SPOT_REVIEW.tsv C3_REVIEW.tsv C4_REVIEW.tsv report6.py REPORT.md QUALITY.md FINDINGS.md assemble6.py SUMMARY.json pack6.py'.split()
for arm in arms()+['M0','COMBINED']:
    files.extend(str(p) for p in Path(arm).rglob('*') if p.is_file())
assert len(set(files))==len(files)
assert sum('/RAW_M2IND/' in x for x in files)==2082
assert all(sum(x.startswith(f"COMBINED/{k}/{p}/") for x in files)==20 for k in ('LEDGERS','CHAINS') for p in ('pass1','pass2'))
for n in files:
    p=Path(n)
    assert p.is_file() and not p.is_symlink() and p.stat().st_size>0,n
    if n.endswith('.json'):read(p)
    if n.endswith('.py'):compile(p.read_text(),n,'exec')
    assert p.suffix in {'.tsv','.json','.md','.py'},n
for n,h in read(R/'FREEZE.json').items():assert sha(R/n)==h,n
for n,h in read(R/'FREEZE_pre.json').items():assert sha(R/('CONFIG_pre.json' if n=='CONFIG.json' else n))==h,n
import io
def data(n):
    b=Path(n).read_bytes()
    if n in ('seal.py','seal_sep.py'):
        b=re.sub(rb"template=Path\('[^']+/chat_template.jinja'\)",b"import os\ntemplate=Path(os.environ['QWEN_MODEL_DIR'])/'chat_template.jinja'",b)
        compile(b,n,'exec')
    assert not re.search(rb'/(file_storage01|persist_data)/home/',b),n
    return b
with tarfile.open('DEV.tar.gz','w:gz',compresslevel=1) as t:
    dig={}
    for n in sorted(files)+['SHA256SUMS']:
        if n=='SHA256SUMS':
            Path(n).write_text(''.join(h+'  '+k+'\n' for k,h in dig.items()))
        b=data(n)
        dig[n]=hashlib.sha256(b).hexdigest()
        info=tarfile.TarInfo(n)
        info.size=len(b)
        t.addfile(info,io.BytesIO(b))
print('Pack',len(files)+1,Path('DEV.tar.gz').stat().st_size)
