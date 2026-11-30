"""Seal the inputs, evaluation configuration, prompts and launch code before inference."""
import ast

from prepare_v12 import ROOT, PRIOR, IDS, digest, read, write, revise_prompt
import score_v12
from run_v12 import parse, verify


def seal(name,files):
    (ROOT/name).write_text(''.join(f'{digest(ROOT/p)}  {p}\n' for p in files),encoding='ascii',newline='\n')


def main():
    meta=read(ROOT/'INPUTS_20_META.json')
    assert sum(len(v['steps']) for v in meta.values())==222
    assert sum(v['before_hits'] for v in meta.values())==202
    assert digest(PRIOR/'PROMPT_V11.json')==digest(ROOT/'PROMPT_V11.json')
    assert revise_prompt(read(ROOT/'PROMPT_V11.json'))==read(ROOT/'PROMPT_V12.json')
    assert set(score_v12.COHORTS['合计'])==set(meta)==set(IDS)
    cards=score_v12.parse_cards()
    assert set(a for a,_ in cards)==set(IDS)
    assert all(1<=min(card['anchors'])<=max(card['anchors'])<=len(meta[a]['steps']) for (a,_),card in cards.items())
    assert score_v12.role(['有进展','该交没交'],'18')=='C'
    assert score_v12.role(['有进展','该交没交'],'18',keep_late=True)=='K'
    assert score_v12.role(['自加限定'],'recall_01',sensitive=True)=='R'
    assert parse('```json\n{"steps": []}\n```')=={'steps':[]}
    assert score_v12.unsupported('Old 旧文档（第3步） Alpha Town 2024',dict(after='alpha town',docs=[]))==[dict(kind='数字',token='2024')]
    for path in ROOT.glob('*.py'):
        ast.parse(path.read_text(encoding='utf-8'))
    write(ROOT/'CASE_INDEX.json',{a:dict(steps=len(meta[a]['steps']),group=meta[a]['group']) for a in IDS})
    inference=['PROMPT_V11.json','PROMPT_V12.json','CASE_INDEX.json','RUN_CONFIG.json','prepare_v12.py','run_v12.py',
               'preflight_v12.py','serve_v12.sh',*(f'INPUTS_20/{a}.md' for a in IDS)]
    seal('INFERENCE_SHA256SUMS',inference)
    seal('SHA256SUMS',inference+['INFERENCE_SHA256SUMS','freeze_v12.py','score_v12.py','KEY_TURNS_20.md',
                               'KEY_TURNS_TERMS.tsv','TRUTH_20.internal.json','SOURCE_SHA256.json','INPUTS_20_META.json'])
    verify(ROOT,'SHA256SUMS')
    print(f'Frozen {len(inference)+8} files; 20 cases, 222 steps, {len(cards)} key-turn specifications.')


if __name__=='__main__':
    main()
