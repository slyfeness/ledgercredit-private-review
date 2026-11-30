"""Freeze and verify the two R43 passes before a resident service is started."""
from pathlib import Path
from prepare_v12 import read, write, digest
from render_new20 import PROMPT_SHA, seal_folder

ROOT = Path(__file__).resolve().parent
INPUT = ROOT/'NEW20_INPUTS'
COHORTS = {'new20': (INPUT, INPUT/'NEW20_INPUTS_META.json')}
PROMPT = ROOT/'PROMPT_V13_R43.json'

def freeze():
    manifest = read(ROOT/'NEW20_MANIFEST.json')
    assert manifest['prompt_sha256']==digest(PROMPT)==PROMPT_SHA
    assert len(manifest['roster'])==20 and not any(manifest['overlap'].values())
    for folder, h in manifest['folder_sha256sums'].items():
        base=ROOT/folder
        side=base/'SHA256SUMS'
        assert digest(side)==h
        for line in side.read_text(encoding='ascii').splitlines():
            expected,name=line.split('  ',1)
            assert digest(base/name)==expected
    cases={alias:row['steps'] for alias,row in manifest['roster'].items()}
    groups=[dict(name=f'new20_qwen27b_r43_pass{turn}',backend='qwen27b',version='r43',
        cohort='new20',cases=cases) for turn in (1,2)]
    write(ROOT/'R43_MATRIX.json',dict(groups=groups,manifest_sha256=digest(ROOT/'NEW20_MANIFEST.json'),
                                      input_sha256={a:digest(INPUT/f'{a}.md') for a in cases},prompt_sha256=PROMPT_SHA))

def verify():
    cfg=read(ROOT/'R43_MATRIX.json')
    assert digest(PROMPT)==cfg['prompt_sha256']==PROMPT_SHA
    assert digest(ROOT/'NEW20_MANIFEST.json')==cfg['manifest_sha256']
    assert all(digest(INPUT/f'{a}.md')==h for a,h in cfg['input_sha256'].items())
    assert len(cfg['input_sha256'])==20
    return cfg['groups']

def messages(root, group, case, n):
    prompt=read(PROMPT)
    original=(INPUT/f'{case}.md').read_bytes().decode('utf-8')
    return [dict(role='system',content=prompt['system']),
            dict(role='user',content=prompt['user'].format(expected_steps=n,prompt_text=original))]

if __name__=='__main__':
    freeze()
    verify()
