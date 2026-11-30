"""Select only train/dev trajectories and render the blinded Stage 1 bundle."""
from argparse import ArgumentParser
import ast
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import shutil
import unicodedata

from build_exclusions import identity, question_hash, qid, read, save, sha
from renderer_v11_reference import render

SEED=20261129
BASE=Path('/file_storage01/home/weiyu/lanyi')
NATURAL=BASE/'projects/新实验/reports/Natural9B_FOUR_DATASETS_200x8_20261124'
NAMES={'BCP':'BrowseCompPlus','SAGE':'SAGE'}
SOURCES={'BCP':NATURAL/'natural_search/BrowseCompPlus/trajectories',
         'SAGE':NATURAL/'natural_sage_sci/SAGE/trajectories'}
SAGE_ROWS=1800
EXPLICIT_LEAK_KEYS={'api_key','access_token','github_token','private_key','secret_key','client_secret',
                    'first_answer_stage','first_answer_step','answer_appearance_stage','answer_position',
                    'gold_answer_stages','gold_hit_steps','p4_answer_positions'}


def load_native_functions():
    path=Path(__file__).with_name('native_m2_reference.py')
    wanted={'obj','segments','thoughts','return_docs','convert','question_from','identities','safe_path'}
    code=ast.parse(path.read_text(encoding='utf-8'))
    defs=[n for n in code.body if isinstance(n,ast.FunctionDef) and n.name in wanted]
    assert {n.name for n in defs}==wanted
    env=dict(Path=Path,BASE=BASE,NATURAL=NATURAL,DSW=BASE/'projects/deepsearch-world-pilot',
             SOURCES=SOURCES,defaultdict=defaultdict,json=json,re=re,qid_of=qid)
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),env)
    return env


def grade_index(g):
    root=NATURAL/'EVALUATION_ONLY'/NAMES[g]
    grades, sources={},{}
    for pattern in ('PREGRADES*.json','MANUAL_DECISIONS*.jsonl'):
        for p in sorted(root.glob(pattern)):
            sources[str(p)]=sha(p)
            rows=read(p) if p.suffix=='.json' else [json.loads(line) for line in p.read_text(encoding='utf-8').splitlines() if line.strip()]
            for row in rows:
                if row.get('state') in ('C','W','N'):
                    grades[row['run_id']]=(row['state'],str(p))
    assert grades
    return grades,sources


def test_partition(g,q,ref,split,locked,train_files):
    entry=locked['datasets'][NAMES[g]]
    assert q in set(map(str,entry['question_ids'])),(g,q)
    if g=='BCP':
        assert q in split['train'] and q not in split['test'],q
        return dict(split='train/dev',method='frozen BCP664 train membership plus test-index exclusion',
                    original_locator=ref['source_locator'],source_sha256=entry['provenance']['source_sha256'])
    loc=ref['source_locator']
    name=loc['file']
    index=int(loc['row_index'])
    assert name==Path(name).name and name in train_files and name.endswith('_train.parquet')
    assert 0<=index<train_files[name]['num_rows'] and int(q.rsplit('_',1)[-1])==index
    return dict(split='train',method='sealed generation row locator in official SAGE train partition',
                original_locator=loc,source_sha256=train_files[name]['sha256'])


def is_clean(obj):
    todo=[obj]
    while todo:
        item=todo.pop()
        if isinstance(item,dict):
            if any(key.lower() in EXPLICIT_LEAK_KEYS and val for key,val in item.items()):
                return False
            todo.extend(item.values())
        elif isinstance(item,list):
            todo.extend(item)
        elif isinstance(item,str) and re.search(r'-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----|\bgh[pso]_[A-Za-z0-9]{30,}\b|\bsk-[A-Za-z0-9]{30,}\b',item):
            return False
    return True


def row_for(g,path,question_ref,ids,forbidden,grade,methods,split_proof):
    tid=path.name
    original=methods['safe_path'](g,path)
    assert 'DeepSearchWorld' not in original.parts
    terminal_file=original/'TERMINAL.json'
    raw_file=original/'trajectory.json'
    terminal=read(terminal_file)
    status=terminal['status']
    if status=='EMPTY_MODEL_STOP' or re.search(r'ERROR|FAIL|EXCEPTION|TIMEOUT|CANCEL|BROKEN',status,re.I):
        return None
    raw=read(raw_file)
    question=methods['question_from'](g,raw,question_ref)
    assert sha256(question.encode('utf-8')).hexdigest()==question_ref['question_sha256'],tid
    qh=question_hash(question)
    keys=ids|{'question_sha256:'+qh}
    if keys&forbidden or not is_clean(raw):
        return None
    steps=methods['convert'](g,tid,raw,terminal,question)
    if not steps:
        return None
    final=''.join(item['text'] for item in steps[-1].get('answer',[])).strip()
    outcome, grade_file=grade
    if outcome=='W' and not final:
        outcome='N'
    if (outcome=='N')==bool(final):
        return None
    assert question_ref['answers'] and isinstance(question_ref['answers'][0],str)
    metadata=raw['metadata']
    cond=metadata.get('task',{}).get('conditions',[])
    if not isinstance(cond,list) or not all(isinstance(c,dict) and {'id','text'}<=c.keys() for c in cond):
        cond=[]
    config=metadata.get('config')
    archive=dict(question=question,conditions=cond,steps=steps,reference_answer=question_ref['answers'][0],
                 metadata=metadata,config=config if isinstance(config,dict) else {})
    return dict(dataset=g,trajectory_id=tid,qid=qid(tid),question_sha256=qh,keys=sorted(keys),
                stop=status,steps=len(steps),outcome=outcome,grade_source=grade_file,source_path=str(raw_file),
                terminal_path=str(terminal_file),split_proof=split_proof,archive=archive,
                reference_aliases=question_ref['answers'])


def choose(pools):
    rng=random.Random(SEED)
    by_question={}
    for g,pool in pools.items():
        nested=defaultdict(list)
        for row in pool:
            nested[row['qid']].append(row)
        if len(nested)<5:
            return None
        by_question[g]=nested
    for attempt in range(12000):
        picked=[]
        for g,items in by_question.items():
            picked.extend(rng.choice(items[q]) for q in rng.sample(sorted(items),5))
        if len({r['question_sha256'] for r in picked})!=10:
            continue
        outcomes=Counter(r['outcome'] for r in picked)
        if len(outcomes)!=3 or (attempt<6000 and min(outcomes.values())<2) or sum(r['steps']>=15 for r in picked)<4:
            continue
        rng.shuffle(picked)
        return picked
    return None


def main(work):
    provenance=work/'PROVENANCE'
    excluded=read(work/'EXCLUSION_INDEX.json')
    forbidden=set().union(*(set(x['identities']) for x in excluded['sets'].values()))
    split_path=provenance/'BCP_SPLIT_INDEX.json'
    split={name:set(map(str,rows)) for name,rows in read(split_path).items()}
    assert len(split['train'])==664 and len(split['test'])==166 and not split['train']&split['test']
    locked=read(provenance/'NATURAL_COHORT_LOCK.json')
    assert sha(split_path)==locked['datasets']['BrowseCompPlus']['provenance']['source_sha256']
    sage=locked['datasets']['SAGE']['provenance']
    train_files={Path(r['path']).name:r for r in sage['sources']}
    assert sage['split']=='four original official train files' and len(train_files)==4
    assert excluded['dsw_pilot']=={'approved_questions':16,'unseen_questions':0}
    methods=load_native_functions()
    rng=random.Random(SEED)
    queues,pools,graded_sources={}, {},{}
    inspected=Counter()
    prefiltered=Counter()
    defs={}
    for g,path in SOURCES.items():
        refs=read(provenance/f'{g}_GENERATION_REFERENCE.json')
        assert set(refs)==set(map(str,locked['datasets'][NAMES[g]]['question_ids']))
        grades, history=grade_index(g)
        graded_sources.update(history)
        eligible=[]
        for p in sorted(path.iterdir()):
            t,q=p.name,qid(p.name)
            if '__rep' not in t or q not in refs or t not in grades:
                continue
            ids=identity(g,t,q,source_ids=methods['identities'](g,q,refs[q]))
            if ids&forbidden:
                prefiltered[g]+=1
                continue
            proof=test_partition(g,q,refs[q],split,locked,train_files)
            eligible.append((p,refs[q],ids,grades[t],proof))
        rng.shuffle(eligible)
        defs[g]=len(eligible)
        queues[g]=iter(eligible)
        pools[g]=[]
    chosen=None
    for target in (48,96,192,384,10000):
        for g,queue in queues.items():
            while len(pools[g])<target:
                params=next(queue,None)
                if params is None:
                    break
                inspected[g]+=1
                p,ref,ids,grade,proof=params
                row=row_for(g,p,ref,ids,forbidden,grade,methods,proof)
                if row:
                    pools[g].append(row)
        chosen=choose(pools)
        print(f'Train/dev candidates {dict((g,len(p)) for g,p in pools.items())}; admissible sample={chosen is not None}',flush=True)
        if chosen is not None:
            break
    assert chosen is not None,'No sample meets dataset, outcome, length and exclusion constraints.'
    assert [r['trajectory_id'] for r in choose(pools)]==[r['trajectory_id'] for r in chosen]
    selected=set().union(*(set(x['keys']) for x in chosen))
    overlaps={name:len(selected&set(info['identities'])) for name,info in excluded['sets'].items()}
    overlaps['BCP_test166']=sum(r['dataset']=='BCP' and r['qid'] in split['test'] for r in chosen)
    overlaps['SAGE_test_eval_source_partition']=sum(r['dataset']=='SAGE' and r['split_proof']['original_locator']['file'] not in train_files for r in chosen)
    overlaps['DSW_heldout377']=sum(r['dataset']=='DSW' for r in chosen)
    assert all(x==0 for x in overlaps.values())
    output=work/'FRESH10_INPUTS'
    output.mkdir()
    roster,meta={},{}
    for i,r in enumerate(chosen,1):
        alias=f'fresh_{i:02d}'
        archive=r.pop('archive')
        markdown,details=render(alias,archive,archive,r['outcome'])
        assert len(details['steps'])==r['steps']
        assert not re.search(r'(?im)^\s*(?:P4\b|标准答案(?:首次)?出现(?:步号|在哪一步)\s*[:：])',markdown)
        doc=output/f'{alias}.md'
        doc.write_text(markdown,encoding='utf-8',newline='\n')
        raw=output/f'{alias}.json'
        original=Path(r['source_path'])
        shutil.copyfile(original,raw)
        assert sha(raw)==sha(original)
        roster[alias]={k:v for k,v in r.items() if k not in {'keys','reference_aliases'}}|dict(
            raw_sha256=sha(raw),markdown_sha256=sha(doc),terminal_sha256=sha(Path(r['terminal_path'])))
        meta[alias]=details|dict(dataset=r['dataset'],trajectory_id=r['trajectory_id'],qid=r['qid'],
           termination=r['stop'],reference_answer=archive['reference_answer'],reference_aliases=r['reference_aliases'],
           question=archive['question'],conditions=archive['conditions'],
           conditions_source='native_task' if archive['conditions'] else 'no_separate_native_conditions',
           raw_format='byte-identical native trajectory archive')
    meta_path=output/'FRESH10_INPUTS_META.json'
    save(meta_path,meta)
    checks=output/'SHA256SUMS'
    checks.write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(output.iterdir())),encoding='ascii',newline='\n')
    result=dict(stage=1,seed=SEED,stage2_started=False,models_called=0,test_payloads_opened=False,
        test_proof=dict(BCP='sealed split index, positive membership and test-ID disjointness',
           SAGE='pre-existing official train-file and row provenance, no test records or test-text hashes consulted',
           DSW='no selection; all 16 previously approved pilot questions appear in excluded history',
           sage_reference_eval_rows=SAGE_ROWS,dsw_heldout_rows=377),
        overlap=overlaps,exclusion_sets={n:{k:v for k,v in x.items() if k!='identities'} for n,x in excluded['sets'].items()},
        exclusion_index_sha256=sha(work/'EXCLUSION_INDEX.json'),historical_source_sha256=excluded['source_sha256'],
        split_reference_sha256={p.name:sha(p) for p in sorted(provenance.glob('*.json'))},grade_source_sha256=graded_sources,
        renderer_sha256=sha(Path(__file__).with_name('renderer_v11_reference.py')),
        native_converter_sha256=sha(Path(__file__).with_name('native_m2_reference.py')),
        candidate_counts=dict(precleared=defs,excluded_by_identity=dict(prefiltered),opened=dict(inspected),
                              eligible_in_draw={g:len(p) for g,p in pools.items()}),
        dataset_counts=dict(Counter(x['dataset'] for x in chosen)),
        outcome_counts=dict(Counter(x['outcome'] for x in chosen)),long_count=sum(x['steps']>=15 for x in chosen),
        total_steps=sum(x['steps'] for x in chosen),roster=roster,
        input_manifest_sha256=sha(checks),input_metadata_sha256=sha(meta_path))
    save(work/'FRESH10_MANIFEST.json',result)
    print(f'Stage 1 sealed: 10 trajectories, {result["total_steps"]} stages, {result["long_count"]} long, overlap=0, model calls=0.',flush=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path)
    main(p.parse_args().work)
