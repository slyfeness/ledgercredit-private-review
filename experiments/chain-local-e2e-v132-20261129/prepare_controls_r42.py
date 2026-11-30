"""Prepare the added R42 controls and prove the blind A inputs in bytes."""
from pathlib import Path
from freeze_r42 import ROOT,COHORTS,PLAN
from prepare_v12 import digest,read,write
import shutil

PROMPTS={
 'PROMPT_V13_R42.json':'8ed5ee1d5b464322cae5cd786c936e1f759ae9c577d2ec1e1278476696b23f27',
 'PROMPT_TWOPASS_A_BLIND.json':'66aed5f721e3f401fa816316a10bdeb34d36ea9608d3ca497cb74beae092d6b6',
 'PROMPT_TWOPASS_B_JUDGE.json':'8d769c4f402fc9d6b570c0da56e1a436586157ac62ab92cb58e23acb50df2eca'}
NOGOLD={k:ROOT/f'{k.upper()}_INPUTS_NOGOLD' for k in ('new10b','new10')}
LABEL='标准答案: '.encode('utf-8')


def remove_gold(raw):
    lines=raw.splitlines(keepends=True)
    idx=next(i for i,line in enumerate(lines) if line.startswith('## 步 '.encode('utf-8')))
    offsets=[i for i,line in enumerate(lines[:idx]) if line.startswith(LABEL)]
    assert len(offsets)==1
    index=offsets[0]
    kept=b''.join(lines[:index]+lines[index+1:])
    split=sum(len(x) for x in lines[:index])
    assert raw==kept[:split]+lines[index]+kept[split:]
    for token in ('正式交卷:'.encode('utf-8'),'最终状态:'.encode('utf-8')):
        assert raw.count(token)==kept.count(token)
    return kept,lines[index][len(LABEL):].decode('utf-8').strip(),index+1


def main():
    for name,h in PROMPTS.items():
        assert digest(PLAN/name)==h
        target=ROOT/name
        if target.exists():
            assert digest(target)==h
        else:
            shutil.copyfile(PLAN/name,target)
        assert digest(target)==h
    assert digest(ROOT/'PROMPT_R42.json')==PROMPTS['PROMPT_V13_R42.json']
    base=read(ROOT/'R42_MATRIX.json')
    cases={}
    proof={}
    for cohort,dst in NOGOLD.items():
        source=COHORTS[cohort][0]
        dst.mkdir(exist_ok=True)
        cases[cohort]=next(g['cases'] for g in base['groups'] if g['cohort']==cohort)
        proof[cohort]={}
        hashes={}
        for alias in cases[cohort]:
            origin=source/f'{alias}.md'
            assert digest(origin)==base['input_sha256'][cohort][alias]
            raw=origin.read_bytes()
            content,_,line=remove_gold(raw)
            dest=dst/origin.name
            dest.write_bytes(content)
            assert dest.read_bytes()==content
            proof[cohort][alias]=dict(full_sha256=digest(origin),blind_sha256=digest(dest),removed_header_line=line,
                                       identical_except_gold_line=True)
            hashes[dest.name]=digest(dest)
        (dst/'SHA256SUMS').write_text(''.join(f'{h}  {name}\n' for name,h in sorted(hashes.items())),
                                       encoding='ascii',newline='\n')
    groups=[]
    for cohort in ('new10b','new10'):
        groups.append(dict(name=f'{cohort}_qwen27b_twopass',cohort=cohort,kind='two',cases=cases[cohort]))
    groups.append(dict(name='new10b_qwen27b_r42_nothink',cohort='new10b',kind='nothink',cases=cases['new10b']))
    write(ROOT/'R42_CONTROLS_MATRIX.json',dict(groups=groups,prompt_sha256=PROMPTS,input_proof=proof,
                 main_matrix_sha256=digest(ROOT/'R42_MATRIX.json'),production_calls_planned=50))
    print('Three prompt hashes and 20 byte-identical-except-gold inputs verified.')
if __name__=='__main__':
    main()

