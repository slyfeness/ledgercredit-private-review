"""Seal the three local input cohorts and exact Stage 2 request matrix."""
from pathlib import Path
import shutil
from prepare_v12 import digest, read, write

ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'chain-local-e2e-v13-20261129'
ORIG=ROOT.parent/'chain-local-e2e-v12-20traj-20261129'
PLAN=ROOT.parent/'chain-e2e-v131-plan-20261129'
HASH='d485e99457a2668b597db7cdd5bbe6e035bc97b30729fe4d9e6420c18fd420ca'
COHORTS={
 'new10':(ROOT/'NEW10_INPUTS_MARKED',ROOT/'NEW10_INPUTS/NEW10_INPUTS_META.json'),
 'fresh10':(OLD/'FRESH10_INPUTS_MARKED',OLD/'FRESH10_INPUTS/FRESH10_INPUTS_META.json'),
 'orig20':(OLD/'ORIG20_INPUTS_MARKED',ORIG/'INPUTS_20_META.json')}

def main():
    assert digest(PLAN/'PROMPT_V13_R41.json')==HASH
    stage=read(ROOT/'STAGE1_DONE.json')
    assert stage['status']=='complete' and stage['prompt_sha256']==HASH and stage['models_called']==0
    assert digest(ROOT/'NEW10_MANIFEST.json')==stage['hashes']['NEW10_MANIFEST']
    assert digest(ROOT/'NEW10_INPUTS_MARKED/SHA256SUMS')==stage['hashes']['folder_sha256sums']['NEW10_INPUTS_MARKED']
    old=read(OLD/'R4_MATRIX.json')
    expected={'new10':{r['alias']:r['marked_sha256'] for r in stage['entries']},
              'fresh10':{k:v['marked'] for k,v in old['input_sha256']['fresh'].items()},
              'orig20':{k:v['marked'] for k,v in old['input_sha256']['orig'].items()}}
    cases={}
    for cohort,(folder,metadata) in COHORTS.items():
        hashes=dict(x.split('  ',1)[::-1] for x in (folder/'SHA256SUMS').read_text('ascii').splitlines())
        assert hashes=={f'{a}.md':h for a,h in expected[cohort].items()}
        assert all(digest(folder/k)==h for k,h in hashes.items())
        meta=read(metadata)
        assert set(meta)==set(expected[cohort])
        cases[cohort]={a:len(v['steps']) for a,v in meta.items()}
    assert [(len(v),sum(v.values())) for v in cases.values()]==[(10,106),(10,113),(20,222)]
    prompts={'r41':PLAN/'PROMPT_V13_R41.json','r4':OLD/'PROMPT_V13.json'}
    assert digest(prompts['r4'])==old['prompt_sha256']['13']
    flat={}
    for tag,source in prompts.items():
        dest=ROOT/f'PROMPT_{tag.upper()}.json'
        shutil.copyfile(source,dest)
        assert digest(dest)==digest(source)
        flat[tag]=digest(dest)
    matrix=[]
    for cohort,backend,version,passes in [('new10','qwen27b','r41',(1,2)),('new10','qwen27b','r4',(1,)),
            ('fresh10','qwen27b','r41',(1,)),('orig20','qwen27b','r41',(1,))]:
        for index in passes:
            matrix.append(dict(name=f'{cohort}_{backend}_{version}_pass{index}',cohort=cohort,
                               backend=backend,version=version,cases=cases[cohort]))
    assert sum(len(g['cases']) for g in matrix if g['backend']=='qwen27b')==60
    write(ROOT/'R41_MATRIX.json',dict(groups=matrix,input_sha256=expected,prompt_sha256=flat,
                                     stage1_sha256=digest(ROOT/'STAGE1_DONE.json')))
    print('Verified 40 frozen inputs and both prompts. R41 matrix: 60 Qwen requests.')

if __name__=='__main__':
    main()
