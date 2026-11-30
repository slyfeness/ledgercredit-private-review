"""Select the new Stage 1 cohort on CPU and emit only source pointers and hashes."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import random
import re
import sys

import sample_stage1 as frozen
from build_exclusions import identity, qid, read, save, sha

SEED = 20261204
FRESH_SHA = 'f7c89384c053598ab189a18488eaeb8dcdb34748e582d5a3c760e68caa66a9ef'
EXCLUSION_SHA = '14ee73f3132283a45b6dea1bb995b4eabc19ae1b0388b0a040418bfc0dafecbd'
NEW10_SHA = '12f4cc8d7d9862a9c763cb8eef04c1623065a4fffb77727a9d6ee6c1f7b40c98'


NEW10B_SHA = '521590c25b715d5908f5334a6cba2b1e9cfa0f16c957444052cdb8e17657657b'
DSW_SHA = '8f6408ab01c5c3f8fe7bb2589e7f08ba494778bb0e31b82d58ffb09ae487f357'
DSW_ROOT = frozen.BASE/'projects/deepsearch-world-pilot'
DSW_PATHS = tuple(DSW_ROOT/f'{name}/trajectories' for name in
                  ('pilot-184141','pilot-184534','pilot-4b-190085'))

def answer_type(value):
    import re
    value=value.strip()
    if re.search(r'(?i)\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d|\d\s+(?:january|february|march|april|may|june|july|august|september|october|november|december)\b|\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b|\b\d{1,2}/\d{1,2}/\d{2,4}\b',value):
        return 'date'
    if re.fullmatch(r'[+-]?[\d,.]+(?:\s*%)?',value):
        return 'numeric'
    if re.search(r'[A-Z][a-z]{2,}',value) and (len(value.split())>1 or value.istitle()):
        return 'name'
    return 'short'

def dsw_catalogue():
    p=DSW_ROOT/'dedup-183955/PILOT_PRIVATE.json'
    assert sha(p)==DSW_SHA
    rows={str(r['id']):r for r in read(p)}
    assert len(rows)==16 and all(Path(r['source_file']).name in {'train.jsonl','train_v1.jsonl'} for r in rows.values())
    return rows

def dsw_clearance(sets, methods):
    rows=dsw_catalogue()
    excluded=set().union(*sets.values())
    verified={q for q,r in rows.items() if identity('DSW','',q,
        source_ids=methods['identities']('DSW',q,r))&excluded or 'question_sha256:'+frozen.question_hash(r['question']) in excluded}
    ids={root.parent.name:{qid(p.name) for p in root.iterdir() if '__rep' in p.name} for root in DSW_PATHS}
    available=set().union(*ids.values())
    eligible=set(rows)&available-verified
    assert not eligible, 'A proven unseen DSW training question is available; select it before running.'
    return dict(verified_training_questions=len(rows),overlap_with_historical_train_questions=len(verified),
                archive_question_counts={k:len(v) for k,v in ids.items()},other_unverified_ids=len(available-set(rows)),
                eligible_unseen_questions=len(eligible),train_index_sha256=DSW_SHA)

def exclusion_sets(old, refs):
    assert sha(old/'FRESH10_MANIFEST.json') == FRESH_SHA
    assert sha(old/'EXCLUSION_INDEX.json') == EXCLUSION_SHA
    index = read(old/'EXCLUSION_INDEX.json')
    assert index['sets']['e2e_used20']['consumed_rows'] == 20
    sets = {}
    for name, record in index['sets'].items():
        ids = record['identities']
        assert sha256(('\n'.join(ids)+'\n').encode('utf-8')).hexdigest() == record['sha256']
        sets[name] = set(ids)
    prior = read(old/'FRESH10_MANIFEST.json')['roster']
    assert len(prior) == 10
    sets['r4_FRESH10'] = set().union(*(identity(r['dataset'],r['trajectory_id'],r['qid'],r['question_sha256'],
        refs(r['dataset'],r['qid'])) for r in prior.values()))
    prior_new=old.parent/'chain-local-e2e-v131-20261129/NEW10_SOURCE_SELECTION.json'
    assert sha(prior_new)==NEW10_SHA
    new=read(prior_new)['roster']
    assert len(new)==10
    sets['r41_NEW10']=set().union(*(set(r['keys']) for r in new.values()))
    prior_b=old.parent/'chain-local-e2e-v132-20261129/NEW10B_SOURCE_SELECTION.json'
    assert sha(prior_b)==NEW10B_SHA
    prev=read(prior_b)['roster']
    assert len(prev)==10
    sets['r42_NEW10B']=set().union(*(set(r['keys']) for r in prev.values()))
    previous=old.parent/'chain-local-e2e-v133-gen20-20261129'
    source=previous/'NEW20_SELECTION_R43.json'
    if not source.is_file():
        source=previous/'NEW20_SOURCE_SELECTION.json'
    assert sha(source)=='0d9dffa3a92ceaf8073b811cfb328a905bd655c7b2e452d17f188abd46f5b9a3'
    rows=read(source)['roster']
    assert len(rows)==20
    sets['r43_NEW20']=set().union(*(set(r['keys']) for r in rows.values()))
    prior_b=old.parent/'chain-local-e2e-v134-r45-20261129/NEW20B_SOURCE_SELECTION.json'
    assert sha(prior_b)=='a52b651fd009e7bbf2fb720ecb584dd04899a6a74ecd9ce424d69db53ae14b80'
    previous_b=read(prior_b)['roster']
    assert len(previous_b)==20
    sets['r45_NEW20B']=set().union(*(set(r['keys']) for r in previous_b.values()))
    return sets


CALC=re.compile(
    r'how many (?:years|months|days|decades|hours) (?:apart|elapsed|passed|between|before|after|older|younger|earlier|later)'
    r'|(?:what|find|calculate|compute|determine) (?:is |was )?(?:the )?(?:difference|sum|product|average|ratio|percentage change|total number)'
    r'|(?:difference in age|year difference|add together|years (?:older|younger) than|as many as|percent(?:age)? (?:increase|decrease))'
    r'|(?:how long|how many (?:years|months|days))\b.{0,90}\b(?:between|elapsed|from|until|since|to the )\b'
    r'|(?:subtract|divid(?:e|ed) by|multipl(?:y|ied) by|sum of|how much more than)',re.I|re.S)

def draw(pools, seed=SEED, minimum_calculation=2):
    rng=random.Random(seed)
    grouped={}
    for g,pool in pools.items():
        rows=defaultdict(list)
        for row in pool:
            rows[row['qid']].append(row)
        if len(rows)<10:
            return None
        grouped[g]=rows
    for _ in range(64000):
        sample=[rng.choice(grouped[g][q]) for g in ('BCP','SAGE') for q in rng.sample(sorted(grouped[g]),10)]
        if len({r['question_sha256'] for r in sample})!=20:
            continue
        counts=Counter(r['outcome'] for r in sample)
        types=Counter(r['answer_type'] for r in sample)
        if min(counts[x] for x in 'CWN')<4 or sum(r['steps']>=15 for r in sample)<7 or 20-types['name']<5:
            continue
        if sum(r['calculation_question_indicator'] for r in sample)<minimum_calculation:
            continue
        rng.shuffle(sample)
        return sample
    return None


def main(old, out):
    provenance=old/'PROVENANCE'
    prior=read(old/'FRESH10_MANIFEST.json')
    split_path=provenance/'BCP_SPLIT_INDEX.json'
    locked=read(provenance/'NATURAL_COHORT_LOCK.json')
    split={k:set(map(str,v)) for k,v in read(split_path).items()}
    assert len(split['train'])==664 and len(split['test'])==166 and not split['train']&split['test']
    assert sha(split_path)==locked['datasets']['BrowseCompPlus']['provenance']['source_sha256']
    sage=locked['datasets']['SAGE']['provenance']
    train={Path(r['path']).name:r for r in sage['sources']}
    assert sage['split']=='four original official train files' and len(train)==4
    methods=frozen.load_native_functions()
    references={}
    for g in ('BCP','SAGE'):
        path=provenance/f'{g}_GENERATION_REFERENCE.json'
        assert sha(path)==prior['split_reference_sha256'][path.name]
        references[g]=read(path)
        assert set(references[g])==set(map(str,locked['datasets'][frozen.NAMES[g]]['question_ids']))
    assert sha(provenance/'NATURAL_COHORT_LOCK.json')==prior['split_reference_sha256']['NATURAL_COHORT_LOCK.json']
    def source_ids(g,q):
        return methods['identities'](g,q,references[g][q])
    sets=exclusion_sets(old,source_ids)
    dsw=dsw_clearance(sets,methods)
    forbidden=set().union(*sets.values())
    rng=random.Random(SEED)
    inspected, filtered, grade_sources=Counter(),Counter(),{}
    queues,pools={},{}
    for g,path in frozen.SOURCES.items():
        grades,sources=frozen.grade_index(g)
        grade_sources.update(sources)
        eligible=[]
        for p in sorted(path.iterdir()):
            tid,q=p.name,qid(p.name)
            if '__rep' not in tid or q not in references[g] or tid not in grades:
                continue
            keys=identity(g,tid,q,source_ids=source_ids(g,q))
            if keys&forbidden:
                filtered[g]+=1
                continue
            ref=references[g][q]
            proof=frozen.test_partition(g,q,ref,split,locked,train)
            eligible.append((p,ref,keys,grades[tid],proof))
        rng.shuffle(eligible)
        queues[g]=iter(eligible)
        pools[g]=[]
    selected=None
    for target in (128,256,768,10000):
        for g,queue in queues.items():
            while len(pools[g])<target:
                args=next(queue,None)
                if args is None:
                    break
                inspected[g]+=1
                p,ref,keys,grade,proof=args
                row=frozen.row_for(g,p,ref,keys,forbidden,grade,methods,proof)
                if row is not None:
                    stages=row['archive']['steps']
                    row.update(answer_type=answer_type(row['archive']['reference_answer']),
                               calculation_question_indicator=bool(CALC.search(row['archive']['question'])),
                               empty_return_steps=[s['step'] for s in stages if not s['docs']],
                               all_returns_empty=all(not s['docs'] for s in stages))
                    pools[g].append(row)
        selected=draw(pools)
        if selected:
            break
    min_calc=2
    if not selected:
        min_calc=1
        selected=draw(pools,minimum_calculation=min_calc)
    if not selected:
        min_calc=0
        selected=draw(pools,minimum_calculation=min_calc)
    assert selected and selected==draw(pools,minimum_calculation=min_calc)
    used=set().union(*(set(x['keys']) for x in selected))
    overlap={name:len(used&x) for name,x in sets.items()}
    overlap.update(BCP_test166=sum(x['dataset']=='BCP' and x['qid'] in split['test'] for x in selected),
                   SAGE_test_eval_source_partition=sum(x['dataset']=='SAGE' and x['split_proof']['original_locator']['file'] not in train for x in selected),
                   DSW_heldout377=sum(x['dataset']=='DSW' for x in selected))
    assert not any(overlap.values())
    roster={}
    for i,row in enumerate(selected,1):
        record={k:v for k,v in row.items() if k not in {'archive','reference_aliases'}}
        record.update(raw_sha256=sha(Path(row['source_path'])),terminal_sha256=sha(Path(row['terminal_path'])))
        roster[f'new20c_{i:02d}']=record
    save(out,dict(seed=SEED,roster=roster,overlap=overlap,historical_index_sha256=EXCLUSION_SHA,
        fresh10_manifest_sha256=FRESH_SHA,new10_source_sha256=NEW10_SHA,new10b_source_sha256=NEW10B_SHA,dsw_availability=dsw,
        source_hashes={k:sha(provenance/k) for k in ('BCP_SPLIT_INDEX.json',
        'NATURAL_COHORT_LOCK.json','BCP_GENERATION_REFERENCE.json','SAGE_GENERATION_REFERENCE.json')},
        grade_sources=grade_sources,inspected=dict(inspected),prefiltered=dict(filtered),
        calculation_selected=sum(x['calculation_question_indicator'] for x in selected),minimum_calculation_used=min_calc,
        eligible={g:len(pool) for g,pool in pools.items()},
        eligible_answer_types={g:dict(Counter(r["answer_type"] for r in pool)) for g,pool in pools.items()},test_payloads_opened=False,models_called=0))
    print(f'Selected {len(roster)} trajectories; {len(overlap)} exclusion checks, zero model calls.',flush=True)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
