"""Seal and run the 120 r4.5.1 model requests, reusing the R45 backend."""
from pathlib import Path
from hashlib import sha256

import run_r45 as base
from prepare_v12 import digest,read,write
from render_r451 import seal_folder

ROOT=Path(__file__).resolve().parent
HOME=ROOT.parent
PRIOR=HOME/'chain-local-e2e-v134-r45-20261129'
NEW_PLAN=HOME/'chain-e2e-v135-plan-20261130'
OLD_PLAN=HOME/'chain-e2e-v134-plan-20261129'
SEALED=HOME/'chain-e2e-v135-review-20261130/PREREG_R451.md'
SEALED_SHA='84470ebcb32e240e0e6163374078a13616d5a23e02019a8f8b36de1b07e00e03'
DESCRIBE_SHA='f732c522b6a0004c5d8d4d3a52bf911e9325d2f39814fc7a7869f19258b202b4'
HASHES={
    'describe':('PROMPT_V13_R451_DESCRIBE.json',DESCRIBE_SHA,NEW_PLAN),
    'locate':(*base.HASHES['locate'],OLD_PLAN),
}
COHORTS={
    'new20c':dict(manifest=ROOT/'NEW20C_MANIFEST.json',v11=ROOT/'NEW20C_INPUTS_V11',
                  meta=ROOT/'NEW20C_INPUTS_V11/NEW20C_INPUTS_META.json',source=ROOT),
    'new20b':dict(base.COHORTS['new20b'],source=PRIOR)
}
INPUTS={
    ('new20c','describe'):ROOT/'NEW20C_INPUTS_V12_NOGOLD',
    ('new20c','locate'):ROOT/'NEW20C_INPUTS_V12',
    ('new20b','describe'):PRIOR/'NEW20B_INPUTS_V12_NOGOLD',
}
GROUPS={('new20c','describe'):'new20c_r451_describe',('new20c','locate'):'new20c_r45_locate',
        ('new20b','describe'):'new20b_r451_describe'}
parse=base.parse
check=base.check
payload_previous=base.build_payload

def fingerprints():
    assert digest(SEALED)==SEALED_SHA
    orig=(OLD_PLAN/'PROMPT_V13_R45_DESCRIBE.json')
    assert digest(orig)==base.HASHES['describe'][1]
    for name,h,path in HASHES.values():
        assert digest(ROOT/name)==digest(path/name)==h
    return dict(preregistration=SEALED_SHA,prior_describe=base.HASHES['describe'][1],
                describe=DESCRIBE_SHA,locate=base.HASHES['locate'][1])

def part_a():
    report=read(ROOT/'A_PART_DONE.json')
    assert report['models_called']==0 and len(report['outputs_sha256'])==4
    assert all(digest(ROOT/name)==h for name,h in report['outputs_sha256'].items())
    return digest(ROOT/'A_PART_DONE.json')

def freeze():
    hashes=fingerprints()
    a_sha=part_a()
    changes=[]
    for key in ('locate','describe'):
        INPUTS['new20c',key].mkdir(exist_ok=True)
    m={c:read(spec['manifest']) for c,spec in COHORTS.items()}
    assert all(len(v['roster'])==20 and not any(v['overlap'].values()) for v in m.values())
    assert not {r['question_sha256'] for r in m['new20b']['roster'].values()} & {
       r['question_sha256'] for r in m['new20c']['roster'].values()}
    prior_meta={x['case']:x for x in read(PRIOR/'INPUT_VALIDATION_R45.json')['per_case'] if x['cohort']=='new20b'}
    previous={path:digest(PRIOR/path) for path in ('NEW20B_INPUTS_V12_NOGOLD/SHA256SUMS','R45_MATRIX.json')}
    for alias,r in m['new20c']['roster'].items():
        name=f'{alias}.md'
        orig=COHORTS['new20c']['v11']/name
        assert digest(orig)==r['unmarked_sha256']
        v12,nogold,n=base.stitch(orig.read_bytes(),r['steps'])
        for k,b in [('locate',v12),('describe',nogold)]:
            (INPUTS['new20c',k]/name).write_bytes(b)
        changes.append(dict(alias=alias,steps=r['steps'],query_labels_changed=n,gold_lines_removed=1,
            v11_sha256=digest(orig),v12_sha256=sha256(v12).hexdigest(),nogold_sha256=sha256(nogold).hexdigest()))
    for k in ('locate','describe'):
        seal_folder(INPUTS['new20c',k],{a+'.md' for a in m['new20c']['roster']})
    for a in m['new20b']['roster']:
        p=INPUTS['new20b','describe']/f'{a}.md'
        assert digest(p)==prior_meta[a]['nogold_sha256']
    groups=[]
    seeds={}
    for (c,k),name in GROUPS.items():
        cases={a:r['steps'] for a,r in m[c]['roster'].items()}
        seeds[name]={a:digest(INPUTS[c,k]/f'{a}.md') for a in cases}
        for i in (1,2):
            groups.append(dict(name=f'{name}_pass{i}',cohort=c,version=k,pass_id=i,
                               folder=str(INPUTS[c,k].resolve()),cases=cases))
    write(ROOT/'R451_INPUT_VALIDATION.json',dict(new20c_cases=len(changes),new20c=changes,
        new20b_reused_cases=len(prior_meta),new20b_source_hashes=previous,byte_mismatches=0))
    write(ROOT/'R451_MATRIX.json',dict(groups=groups,hashes=hashes,part_a_sha256=a_sha,
        cohort_manifest_sha256={c:digest(r['manifest']) for c,r in COHORTS.items()},input_sha256=seeds))

def verify():
    file=read(ROOT/'R451_MATRIX.json')
    assert fingerprints()==file['hashes'] and part_a()==file['part_a_sha256']
    assert all(digest(COHORTS[c]['manifest'])==value for c,value in file['cohort_manifest_sha256'].items())
    for g in file['groups']:
        c,k=g['cohort'],g['version']
        assert Path(g['folder'])==INPUTS[c,k] and set(g['cases'])==set(file['input_sha256'][GROUPS[c,k]])
        assert all(digest(INPUTS[c,k]/f'{a}.md')==h for a,h in file['input_sha256'][GROUPS[c,k]].items())
    assert len(file['groups'])==6 and sum(len(g['cases']) for g in file['groups'])==120
    return file['groups']

def make_messages(version,raw,n):
    prompt=read(ROOT/HASHES[version][0])
    return [dict(role='system',content=prompt['system']),
            dict(role='user',content=prompt['user'].format(expected_steps=n,prompt_text=raw))]

def messages(root,g,case,n):
    path=INPUTS[g['cohort'],g['version']]/f'{case}.md'
    return make_messages(g['version'],path.read_bytes().decode('utf-8'),n)

def build_payload(name,msg,tokens):
    body=payload_previous(name,msg,tokens)
    body['cache_salt']='ledger-e2e-r451-20261130-'+name
    return body

def execute(root,g,case,n,endpoint,key,cache):
    return base.execute(root,g,case,n,endpoint,key,cache)

def use_request(fn):
    base.request=fn
    base.messages=messages
    base.build_payload=build_payload

if __name__=='__main__':
    freeze()
    print('Byte checks passed and 120 requests sealed.',len(verify()))
