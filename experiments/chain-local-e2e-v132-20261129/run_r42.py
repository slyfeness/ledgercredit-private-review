"""R41 runner using the frozen R4 receipt and retry implementation."""

from freeze_r42 import ROOT,COHORTS,PROMPT_SHA
from prepare_v12 import read,write,digest


def verify():
    cfg=read(ROOT/'R42_MATRIX.json')
    assert digest(ROOT/'PROMPT_R42.json')==PROMPT_SHA==cfg['prompt_sha256']['r42']
    assert digest(ROOT/'PROMPT_R41.json')==cfg['prompt_sha256']['r41']
    assert digest(ROOT/'NEW10B_RENDER_DONE.json')==cfg['stage1_sha256']
    for cohort,group in cfg['input_sha256'].items():
        assert all(digest(COHORTS[cohort][0]/f'{a}.md')==h for a,h in group.items())
    return cfg['groups']


def messages(root,group,case,n):
    prompt=read(root/f'PROMPT_{group["prompt"].upper()}.json')
    original=(COHORTS[group['cohort']][0]/f'{case}.md').read_bytes().decode('utf-8')
    return [dict(role='system',content=prompt['system']),
            dict(role='user',content=prompt['user'].format(expected_steps=n,prompt_text=original))]

