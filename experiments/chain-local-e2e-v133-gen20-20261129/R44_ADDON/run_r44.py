from hashlib import sha256
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
PRIOR=ROOT.parent
PLAN=PRIOR.parent/'chain-e2e-v133-plan-20261129'
PRIOR_SHA='193c3f2d97a0f7a79b5ff241f6d98b744a5fe403f6776dc423130608e018e84b'
PROMPT_SHA='b81db50092ed2091d8328d86a57c4af50ce1ab08dbb9ce969515ad8ab6616ded'
PROMPT=ROOT/'PROMPT_V13_R44.json'
INPUT=PRIOR/'NEW20_INPUTS'
COHORTS={'new20':(INPUT,INPUT/'NEW20_INPUTS_META.json')}

sys.path.append(str(PRIOR))
from prepare_v12 import read, write, digest
from run_r4 import check_r4 as check_r43

def audit_baseline():
    seal=PRIOR/'SHA256SUMS'
    expected={}
    for line in seal.read_text(encoding='ascii').splitlines():
        h,n=line.split('  ',1)
        p=PRIOR/n
        assert p.resolve().is_relative_to(PRIOR) and digest(p)==h,n
        expected[n]=h
    roster=read(PRIOR/'NEW20_MANIFEST.json')['roster']
    receipts=[n for n in expected if n.startswith('RAW/') and n.endswith('.json')]
    assert (len(receipts),len(roster))==(40,20)
    assert all(read(PRIOR/n)['parsed'] is not None for n in receipts)
    assert digest(PRIOR/'PROMPT_V13_R43.json')==digest(PLAN/'PROMPT_V13_R43.json')==PRIOR_SHA
    return dict(r43_files=len(expected),r43_sha256sums=digest(seal),r43_raw_receipts=len(receipts),
                r43_raw_receipts_sha256=sha256(''.join(expected[n] for n in sorted(receipts)).encode('ascii')).hexdigest())

def freeze():
    base=audit_baseline()
    assert digest(PROMPT)==digest(PLAN/'PROMPT_V13_R44.json')==PROMPT_SHA
    manifest=read(PRIOR/'NEW20_MANIFEST.json')
    assert len(manifest['roster'])==20 and not any(manifest['overlap'].values())
    cases={a:r['steps'] for a,r in manifest['roster'].items()}
    groups=[dict(name=f'new20_qwen27b_r44_pass{i}',backend='qwen27b',version='r44',
                 cohort='new20',cases=cases) for i in (1,2)]
    write(ROOT/'R44_MATRIX.json',dict(groups=groups,baseline=base,prompt_sha256=PROMPT_SHA,
        r43_manifest_sha256=digest(PRIOR/'NEW20_MANIFEST.json'),input_sha256={a:digest(INPUT/f'{a}.md') for a in cases}))

def verify():
    cfg=read(ROOT/'R44_MATRIX.json')
    assert digest(PROMPT)==cfg['prompt_sha256']==PROMPT_SHA
    assert digest(PRIOR/'PROMPT_V13_R43.json')==PRIOR_SHA
    assert digest(PRIOR/'NEW20_MANIFEST.json')==cfg['r43_manifest_sha256']
    assert digest(PRIOR/'SHA256SUMS')==cfg['baseline']['r43_sha256sums']
    assert len(cfg['input_sha256'])==20
    assert all(digest(INPUT/f'{a}.md')==d for a,d in cfg['input_sha256'].items())
    return cfg['groups']

def messages(root,group,case,n):
    prompt=read(PROMPT)
    original=(INPUT/f'{case}.md').read_bytes().decode('utf-8')
    return [dict(role='system',content=prompt['system']),
            dict(role='user',content=prompt['user'].format(expected_steps=n,prompt_text=original))]

def check_r44(raw,n):
    errors=check_r43(raw,n)
    if not isinstance(raw,dict):
        return errors
    directions=raw.get('directions')
    if not isinstance(directions,list):
        return [*errors,'directions: missing list']
    for i,row in enumerate(directions,1):
        if not isinstance(row,dict) or not isinstance(row.get('what'),str) or not row['what'].strip() \
            or row.get('kind') not in ('候选','方向','限定') or row.get('is_gold') not in ('是','否','不适用') \
            or type(row.get('from_step')) is not int or type(row.get('to_step')) is not int \
            or not 1<=row['from_step']<=row['to_step']<=n or not isinstance(row.get('yield'),str):
            errors.append(f'directions[{i}]: invalid fields')
    return errors

if __name__=='__main__':
    freeze()
    print(f'Baseline and both prompt hashes verified. Prepared {sum(len(g["cases"]) for g in verify())} r4.4 requests.')
