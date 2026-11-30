"""Count empty retrieval stages in allowlisted training archives, without models."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import sample_stage1 as frozen
from build_exclusions import qid, read, save
from select_new10 import DSW_PATHS, dsw_catalogue

OLD_CANDIDATES = {
    'BCP': ('run-184002/9B', 'run-184003/4B', 'four-184080/9B', 'four-184081/9B', 'four-184081/4B'),
    'SAGE': ('sage-four-184176/9B', 'sage-four-184176/4B'),
}

def payload(event, parse):
    raw=event.get('raw_mcp_response')
    if isinstance(raw,dict) and raw:
        if raw.get('isError'):
            return {}, 'error'
        blocks=raw.get('content') or []
        if blocks:
            parsed=parse(blocks[0].get('text'))
            return parsed or {}, 'parsed'
        return {}, 'empty'
    raw=event.get('observation') or event.get('exact_result')
    if isinstance(raw,str) and raw.strip() and not raw.lstrip().startswith(('{','[')):
        return {}, 'non_json_status'
    parsed=parse(raw)
    return parsed or {}, 'parsed' if parsed else 'no_payload'

def retrievals(raw, parse):
    stages=defaultdict(list)
    for event in raw['tool_events']:
        args=parse(event.get('exact_arguments'))
        name=event.get('tool_name','').casefold().rsplit('-',1)[-1]
        if not isinstance(args,dict):
            continue
        if name=='search' or isinstance(args.get('query'),str) and args['query'].strip():
            kind='search'
        elif name=='open':
            kind='open'
        else:
            continue
        p,status=payload(event,parse)
        if kind=='open':
            found=isinstance(p,dict) and isinstance(p.get('text'),str) and bool(p['text'].strip())
        else:
            rows=p if isinstance(p,list) else p.get('results',[]) if isinstance(p,dict) else []
            found=any(isinstance(row,dict) and (row.get('docid',row.get('doc_id',row.get('id'))) is not None
                      or any(row.get(k) for k in ('text','snippet','caption'))) for row in (rows or []))
        stages[event['round_id']].append((kind,found,status))
    return stages

def record(entry, stages, count, examples):
    count['trajectories']+=1
    if not stages:
        count['without_recorded_retrieval']+=1
        return
    empty=[]
    for i,(round_id,calls) in enumerate(sorted(stages.items()),1):
        count['stages']+=1
        count['retrieval_calls']+=len(calls)
        count['tool_error_or_status_calls']+=sum(s in ('error','non_json_status','no_payload') for _,_,s in calls)
        if not any(found for _,found,_ in calls):
            count['empty_stages']+=1
            empty.append((i,round_id))
    if empty:
        count['any_empty']+=1
        if len(examples)<5:
            examples.append(dict(trajectory_id=entry['id'],pool=entry['pool'],
                                 stage=empty[0][0],original_round_id=empty[0][1]))
    if len(empty)==len(stages):
        count['all_empty']+=1

def main(old,out):
    prov=old/'PROVENANCE'
    pf=read(prov/'BCP_SPLIT_INDEX.json')
    allowed_bcp=set(map(str,pf['train']))
    assert not allowed_bcp&set(map(str,pf['test'])) and len(allowed_bcp)==664
    locked=read(prov/'NATURAL_COHORT_LOCK.json')
    sage_train={Path(x['path']).name:x for x in locked['datasets']['SAGE']['provenance']['sources']}
    sage_refs=read(prov/'SAGE_GENERATION_REFERENCE.json')
    for q,r in sage_refs.items():
        frozen.test_partition('SAGE',q,r,{},locked,sage_train)
    allowed_sage=set(sage_refs)
    allowed_dsw=set(dsw_catalogue())
    parse=frozen.load_native_functions()['obj']
    base=frozen.BASE/'projects/offline-4b-9b-pilot'
    extras={g:[base/r for r in roots] for g,roots in OLD_CANDIDATES.items()}
    scanned={}
    for g,positive,main_paths in (
            ('BCP',allowed_bcp,(frozen.SOURCES['BCP'],)),
            ('SAGE',allowed_sage,(frozen.SOURCES['SAGE'],)),
            ('DSW',allowed_dsw,DSW_PATHS)):
        counts,search,diagnostics=Counter(),Counter(),Counter()
        examples,search_examples=[],[]
        seen=set(); pools={}
        for path in (*main_paths,*extras.get(g,[])):
            if not path.is_dir():
                continue
            hist=path not in main_paths
            if hist:
                roots=[p for p in (path/'trajectories',*(p/'trajectories' for p in sorted(path.glob('actor[0-9]')))) if p.is_dir()]
            else:
                roots=[path]
            stats=Counter()
            for root in roots:
                for p in sorted(root.iterdir()):
                    if not p.is_dir() or '__rep' not in p.name:
                        continue
                    question=qid(p.name)
                    if question not in positive:
                        stats['not_in_verified_train_id_index']+=1
                        continue
                    resolved=p.resolve(strict=True)
                    if not hist and g in frozen.SOURCES:
                        resolved=frozen.load_native_functions()['safe_path'](g,p)
                    elif g=='DSW':
                        assert any(resolved.is_relative_to(r) for r in DSW_PATHS)
                    else:
                        assert resolved.is_relative_to(root)
                    assert 'DeepSearchWorld' not in resolved.parts
                    raw_path=resolved/'trajectory.json'
                    if not raw_path.is_file():
                        stats['missing_native_trajectory']+=1
                        continue
                    data=raw_path.read_bytes()
                    h=sha256(data).hexdigest()
                    if h in seen:
                        stats['byte_identical_duplicate']+=1
                        continue
                    seen.add(h)
                    raw=json.loads(data)
                    if not isinstance(raw.get('tool_events'),list):
                        stats['unsupported_log_schema']+=1
                        continue
                    r=retrievals(raw,parse)
                    meta=raw.get('metadata') or {}
                    if g=='SAGE' and hist:
                        # Historical actors need independent row evidence beyond the natural sample ID.
                        locator=meta.get('source_locator') or (meta.get('task') or {}).get('source_locator')
                        if locator!=sage_refs[question]['source_locator']:
                            stats['historical_train_row_unproved']+=1
                            continue
                    if re.search(r'ERROR|FAIL|EXCEPTION|TIMEOUT|CANCEL|BROKEN',str(meta.get('terminal_status','')),re.I):
                        stats['infrastructure_terminal']+=1
                    stats['retained']+=1
                    item=dict(id=p.name,pool=path.relative_to(frozen.BASE).as_posix())
                    record(item,r,counts,examples)
                    subset={k:[x for x in calls if x[0]=='search'] for k,calls in r.items()}
                    record(item,{k:v for k,v in subset.items() if v},search,search_examples)
            pools[path.relative_to(frozen.BASE).as_posix()]=dict(stats)
            diagnostics.update(stats)
        scanned[g]=dict(retrieval=dict(counts),search_only=dict(search),examples=examples,
                        search_only_examples=search_examples,pools=pools,pool_diagnostics=dict(diagnostics))
        print(g,dict(counts),dict(diagnostics),flush=True)
    save(out,dict(datasets=scanned,model_calls=0,test_payloads_opened=False,
         basis='Unique native trajectory bytes, positive training-ID provenance, parallel retrievals grouped by round. Rounds with both open and search are empty only if neither returned a document. Empty-track numerator requires a recorded retrieval; no-retrieval tracks separately counted.'))

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
