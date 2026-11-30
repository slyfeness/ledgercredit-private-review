"""Verify and bind the four unmarked cohorts to the exact r42 inputs."""
from pathlib import Path
import shutil
from prepare_r4 import MARK
from prepare_v12 import digest,read,write

ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'chain-local-e2e-v13-20261129'
PRIOR=ROOT.parent/'chain-local-e2e-v131-20261129'
ORIG=ROOT.parent/'chain-local-e2e-v12-20traj-20261129'
PLAN=ROOT.parent/'chain-e2e-v132-plan-20261129'
PROMPT_SHA='8ed5ee1d5b464322cae5cd786c936e1f759ae9c577d2ec1e1278476696b23f27'
R41_SHA='d485e99457a2668b597db7cdd5bbe6e035bc97b30729fe4d9e6420c18fd420ca'
COHORTS={
    'new10b':(ROOT/'NEW10B_INPUTS',ROOT/'NEW10B_INPUTS/NEW10B_INPUTS_META.json'),
    'new10':(PRIOR/'NEW10_INPUTS',PRIOR/'NEW10_INPUTS/NEW10_INPUTS_META.json'),
    'fresh10':(OLD/'FRESH10_INPUTS',OLD/'FRESH10_INPUTS/FRESH10_INPUTS_META.json'),
    'orig20':(ORIG/'INPUTS_20',ORIG/'INPUTS_20_META.json'),
}

def main():
    plan=PLAN/'PROMPT_V13_R42.json'
    r41=ROOT.parent/'chain-e2e-v131-plan-20261129/PROMPT_V13_R41.json'
    assert digest(plan)==PROMPT_SHA and digest(r41)==R41_SHA
    new=read(ROOT/'NEW10B_RENDER_DONE.json')
    prior=read(PRIOR/'STAGE1_DONE.json')
    fresh=read(OLD/'FRESH10_MANIFEST.json')
    old=read(OLD/'R4_MATRIX.json')
    legacy=read(PRIOR/'MTP_SMOKE_GATE.json')
    assert legacy['passed'] and len(legacy['base']['cases'])==len(legacy['mtp']['cases'])==3
    assert digest(ROOT/'NEW10B_MANIFEST.json')==new['hashes']['NEW10B_MANIFEST']
    assert digest(PRIOR/'NEW10_MANIFEST.json')==prior['hashes']['NEW10_MANIFEST']
    assert new['models_called']==0 and not any(new['zero_overlap'].values())
    assert len(new['zero_overlap'])==20
    expected={'new10b':{r['alias']:r['unmarked_sha256'] for r in new['entries']},
              'new10':{r['alias']:r['unmarked_sha256'] for r in prior['entries']},
              'fresh10':{a:r['markdown_sha256'] for a,r in fresh['roster'].items()},
              'orig20':{a:r['unmarked'] for a,r in old['input_sha256']['orig'].items()}}
    sizes={}
    for cohort,(folder,meta) in COHORTS.items():
        m=read(meta)
        assert set(m)==set(expected[cohort])
        sizes[cohort]={a:len(r['steps']) for a,r in m.items()}
        for alias,h in expected[cohort].items():
            path=folder/f'{alias}.md'
            assert digest(path)==h and MARK not in path.read_text(encoding='utf-8')
            if cohort=='orig20':
                marked=OLD/'ORIG20_INPUTS_MARKED'/path.name
                assert digest(marked)==old['input_sha256']['orig'][alias]['marked']
                assert marked.read_bytes().decode('utf-8').replace(MARK,'').encode('utf-8')==path.read_bytes()
    assert [len(v) for v in sizes.values()]==[10,10,10,20]
    assert [sum(sizes[k].values()) for k in ('new10','fresh10','orig20')]==[106,113,222]
    for version,source in [('R42',plan),('R41',r41)]:
        path=ROOT/f'PROMPT_{version}.json'
        shutil.copyfile(source,path)
        assert digest(path)==digest(source)
    groups=[]
    for cohort,version,passes in [('new10b','r42',(1,2)),('new10b','r41',(1,)),('new10','r42',(1,)),
                                   ('fresh10','r42',(1,)),('orig20','r42',(1,))]:
        for run in passes:
            groups.append(dict(name=f'{cohort}_qwen27b_{version}_pass{run}',cohort=cohort,backend='qwen27b',
                               version=version,cases=sizes[cohort]))
    assert len(groups)==6 and sum(len(g['cases']) for g in groups)==70
    write(ROOT/'R42_MATRIX.json',dict(groups=groups,input_sha256=expected,prompt_sha256={'r42':PROMPT_SHA,'r41':R41_SHA},
                                      stage1_sha256=digest(ROOT/'NEW10B_RENDER_DONE.json'),
                                      previous_mtp_smoke_sha256=digest(PRIOR/'MTP_SMOKE_GATE.json')))
    print('Frozen 50 unmarked inputs, exact prompts and all 70 requests.')

if __name__=='__main__':
    main()
