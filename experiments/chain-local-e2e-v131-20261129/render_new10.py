"""Fetch only selected train trajectories, render locally, and seal Stage 1."""
from collections import Counter
from hashlib import sha256
from pathlib import Path, PurePosixPath
import re
import subprocess

import sample_stage1 as frozen
from build_exclusions import identity, question_hash, read, save, sha
from prepare_r4 import MARK, NUMBER, PERSON, annotate, answer_policy, plain
from renderer_v11_reference import render
from select_new10 import SEED, exclusion_sets

ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'chain-local-e2e-v13-20261129'
PLAN=ROOT.parent/'chain-e2e-v131-plan-20261129'
TRUTH=ROOT.parent/'chain-e2e-v131-truth-new10-20261129'
PROMPT_SHA='d485e99457a2668b597db7cdd5bbe6e035bc97b30729fe4d9e6420c18fd420ca'
REMOTE='/file_storage01/home/weiyu/lanyi/projects/ledger-grpo-pilot/'+ROOT.name
SFTP=['sftp','-o','BatchMode=yes','-o','ConnectTimeout=10','-o','ProxyCommand=none','-o','ProxyJump=none',
      '-b','-','zhurong-hpc']


def source_batch(selection):
    unmarked=ROOT/'NEW10_INPUTS'
    receipts=ROOT/'SOURCE_TERMINALS'
    unmarked.mkdir(exist_ok=True)
    receipts.mkdir(exist_ok=True)
    rows=[f'lcd "{ROOT.as_posix()}"']
    for alias,r in selection['roster'].items():
        assert re.fullmatch(r'new_(?:0[1-9]|10)',alias)
        g,tid=r['dataset'],r['trajectory_id']
        base=PurePosixPath(frozen.SOURCES[g].as_posix())/tid
        assert re.fullmatch(r'[\w-]+__rep\d+',tid)
        for origin,target,field in (
            ('trajectory.json',f'NEW10_INPUTS/{alias}.json','source_path'),
            ('TERMINAL.json',f'SOURCE_TERMINALS/{alias}.json','terminal_path'),
        ):
            # The paths in frozen.SOURCES are POSIX constants, even on the Windows renderer.
            expected=(base/origin).as_posix()
            assert r[field]==expected, (alias,field)
            rows.append(f'get "{expected}" "{target}"')
    subprocess.run(SFTP,input=('\n'.join(rows)+'\n').encode('utf-8'),check=True,capture_output=True)


def gold_type(value):
    value=plain(value)
    if NUMBER.fullmatch(value):
        return '数字'
    if len(value)<=3 or not re.search(r'[A-Za-z]',value):
        return '短词'
    return '名字'


def full_docs(alias, steps):
    lines=[f'# {alias} 新文档全文','',
           '以下正文与轨迹中所见的文档返回一致。每步只列初次投喂的文档正文。','']
    records=[]
    for step in steps:
        number=step['step']
        lines.extend([f'## 步 {number}',''])
        docs=[d for d in step['docs'] if d['new']]
        if not docs:
            lines.extend(['本步无新文档。',''])
        for doc in docs:
            body=doc.get('text','')
            assert isinstance(body,str) and body
            title=' '.join(doc['title'].split())
            heading=f'### 文档 {doc["doc"]} {title}'
            lines.extend([heading,'',body,''])
            records.append(dict(step=number,docid=doc['doc'],body_sha256=sha256(body.encode('utf-8')).hexdigest(),
                                chars=len(body)))
    return '\n'.join(lines)+'\n',records


def seal_folder(folder, expected):
    assert set(x.name for x in folder.iterdir() if x.name!='SHA256SUMS')==expected
    entries={n:sha(folder/n) for n in sorted(expected)}
    sidecar=folder/'SHA256SUMS'
    sidecar.write_text(''.join(f'{v}  {n}\n' for n,v in entries.items()),encoding='ascii',newline='\n')
    for line in sidecar.read_text(encoding='ascii').splitlines():
        h,n=line.split('  ',1)
        p=folder/n
        assert p.stat().st_size>0 and sha(p)==h
    return sha(sidecar),entries


def main():
    assert sha(PLAN/'PROMPT_V13_R41.json')==PROMPT_SHA
    selection=read(ROOT/'NEW10_SOURCE_SELECTION.json')
    assert selection['seed']==SEED and selection['models_called']==0 and not selection['test_payloads_opened']
    assert len(selection['roster'])==10 and not any(selection['overlap'].values())
    if not (ROOT/'STAGE1_DONE.json').exists():
        source_batch(selection)
    prov=OLD/'PROVENANCE'
    for n,h in selection['source_hashes'].items():
        assert sha(prov/n)==h
    refs={g:read(prov/f'{g}_GENERATION_REFERENCE.json') for g in ('BCP','SAGE')}
    methods=frozen.load_native_functions()
    def source_ids(g,q):
        return methods['identities'](g,q,refs[g][q])
    excluded=exclusion_sets(OLD,source_ids)
    known=read(prov/'NATURAL_COHORT_LOCK.json')
    split={k:set(map(str,v)) for k,v in read(prov/'BCP_SPLIT_INDEX.json').items()}
    sage={Path(r['path']).name:r for r in known['datasets']['SAGE']['provenance']['sources']}
    unmarked=ROOT/'NEW10_INPUTS'
    marked=ROOT/'NEW10_INPUTS_MARKED'
    fulldoc=ROOT/'NEW10_FULLDOCS'
    for folder in (marked,fulldoc):
        folder.mkdir(exist_ok=True)
    meta,roster,markers = {},{},{}
    keys=set()
    for alias,r in selection['roster'].items():
        g,tid,q=r['dataset'],r['trajectory_id'],r['qid']
        raw_path=unmarked/f'{alias}.json'
        terminal_file=ROOT/'SOURCE_TERMINALS'/f'{alias}.json'
        assert sha(raw_path)==r['raw_sha256'] and sha(terminal_file)==r['terminal_sha256']
        raw,terminal,ref=read(raw_path),read(terminal_file),refs[g][q]
        assert frozen.is_clean(raw)
        question=methods['question_from'](g,raw,ref)
        h=question_hash(question)
        assert h==r['question_sha256']
        per_item=identity(g,tid,q,h,source_ids(g,q))
        assert per_item==set(r['keys']) and not per_item&keys
        keys.update(per_item)
        assert frozen.test_partition(g,q,ref,split,known,sage)==r['split_proof']
        steps=methods['convert'](g,tid,raw,terminal,question)
        assert list(range(1,r['steps']+1))==[s['step'] for s in steps]
        gold=ref['answers'][0]
        assert isinstance(gold,str) and isinstance(ref['answers'],list)
        config=raw['metadata'].get('config')
        cond=raw['metadata'].get('task',{}).get('conditions',[])
        if not isinstance(cond,list) or not all(isinstance(c,dict) and {'id','text'}<=c.keys() for c in cond):
            cond=[]
        archive=dict(question=question,conditions=cond,steps=steps,reference_answer=gold,metadata=raw['metadata'],
                     config=config if isinstance(config,dict) else {})
        plain_text,details=render(alias,archive,archive,r['outcome'])
        assert MARK not in plain_text
        category=gold_type(gold)
        aliases,skips=answer_policy(ref['answers'],question)
        if category!='名字':
            aliases=[]
        marked_text,hits=annotate(plain_text,details['steps'],aliases,PERSON.search(question) is not None)
        assert marked_text.count(MARK)==len(hits) and marked_text.replace(MARK,'')==plain_text
        full,docs=full_docs(alias,details['steps'])
        expected_docs=[d for s in details['steps'] for d in s['docs'] if d['new']]
        assert len(docs)==len(expected_docs)
        cursor=0
        for item in expected_docs:
            body=item['text']
            loc=full.index('\n\n'+body+'\n',cursor)
            cursor=loc+len(body)+3
        for folder,text in ((unmarked,plain_text),(marked,marked_text),(fulldoc,full)):
            (folder/f'{alias}.md').write_bytes(text.encode('utf-8'))
        roster[alias]={k:v for k,v in r.items() if k!='keys'}|dict(answer_type=category,
            new_documents=len(docs),markers=len(hits),budget_source=details['budget_source'],
            unmarked_sha256=sha(unmarked/f'{alias}.md'),marked_sha256=sha(marked/f'{alias}.md'),
            fulldocs_sha256=sha(fulldoc/f'{alias}.md'))
        markers[alias]=dict(answer_type=category,matched_documents=hits,gold=ref['answers'],
            aliases_skipped=skips,eligible=bool(aliases),new_document_hashes=docs)
        meta[alias]=details|dict(group=g,dataset=g,qid=q,trajectory_id=tid,question=question,
            conditions=cond,answer_type=category,reference_answer=gold,reference_aliases=ref['answers'],termination=r['stop'])
    intersection={k:len(keys&v) for k,v in excluded.items()}
    intersection.update(BCP_test166=sum(x['dataset']=='BCP' and x['qid'] in split['test'] for x in roster.values()),
                        SAGE_test_eval_source_partition=sum(x['dataset']=='SAGE' and x['split_proof']['original_locator']['file'] not in sage for x in roster.values()),
                        DSW_heldout377=sum(x['dataset']=='DSW' for x in roster.values()))
    assert intersection==selection['overlap'] and not any(intersection.values())
    d=Counter(r['dataset'] for r in roster.values())
    outcome=Counter(r['outcome'] for r in roster.values())
    types=Counter(r['answer_type'] for r in roster.values())
    long_count=sum(r['steps']>=15 for r in roster.values())
    assert d=={'BCP':5,'SAGE':5} and min(outcome[x] for x in 'CWN')>=2 and long_count>=4
    assert len({v['question_sha256'] for v in roster.values()})==10
    save(unmarked/'NEW10_INPUTS_META.json',meta)
    save(ROOT/'GOLD_MARKER_RECEIPT.json',markers)
    files={f'{a}.md' for a in roster}
    folder_shas={}
    for folder,names in ((unmarked,files|{f'{a}.json' for a in roster}|{'NEW10_INPUTS_META.json'}),(marked,files),(fulldoc,files)):
        folder_shas[folder.name]=seal_folder(folder,names)[0]
    manifest=dict(stage=1,seed=SEED,models_called=0,gpu_requests=0,stage2_started=False,test_payloads_opened=False,
                  dataset_counts=dict(d),outcome_counts=dict(outcome),answer_type_counts=dict(types),long_count=long_count,
                  total_steps=sum(x['steps'] for x in roster.values()),overlap=intersection,roster=roster,
                  selection_sha256=sha(ROOT/'NEW10_SOURCE_SELECTION.json'),historical_index_sha256=selection['historical_index_sha256'],
                  excluded_fresh10_sha256=selection['fresh10_manifest_sha256'],source_hashes=selection['source_hashes'],
                  folder_sha256sums=folder_shas,prompt_sha256=PROMPT_SHA,
                  renderer_sha256=sha(ROOT/'renderer_v11_reference.py'),marker_sha256=sha(ROOT/'GOLD_MARKER_RECEIPT.json'),
                  output_location='local',full_documents=sum(x['new_documents'] for x in roster.values()))
    save(ROOT/'NEW10_MANIFEST.json',manifest)
    done=dict(stage=1,status='complete',stage2_started=False,models_called=0,seed=SEED,prompt_sha256=PROMPT_SHA,
        cpu_slurm_job=(ROOT/'STAGE1_CPU_JOB_ID.txt').read_text(encoding='ascii').strip(),
        dataset_counts=dict(d),outcome_counts=dict(outcome),answer_type_counts=dict(types),long_count=long_count,
        total_steps=manifest['total_steps'],full_documents=manifest['full_documents'],zero_overlap=intersection,
        entries=[dict(alias=a,dataset=r['dataset'],steps=r['steps'],outcome=r['outcome'],answer_type=r['answer_type'],
                      raw_sha256=r['raw_sha256'],unmarked_sha256=r['unmarked_sha256'],
                      marked_sha256=r['marked_sha256'],fulldocs_sha256=r['fulldocs_sha256']) for a,r in roster.items()],
        hashes=dict(NEW10_MANIFEST=sha(ROOT/'NEW10_MANIFEST.json'),folder_sha256sums=folder_shas,
                    GOLD_MARKER_RECEIPT=sha(ROOT/'GOLD_MARKER_RECEIPT.json')),
        blind_truth_seal_present=(TRUTH/'SEAL.json').exists())
    save(ROOT/'STAGE1_DONE.json',done)
    print(f'Completed 10 trajectories, {done["total_steps"]} steps, {done["full_documents"]} new full documents; {len(intersection)} zero-overlap checks.')

if __name__=='__main__':
    main()
