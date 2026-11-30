"""Merge traceable completed continuation snapshots into the same logical train IDs."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re,sys,time

from build_exclusions import qid,read,save
from scan_empty import record,retrievals
import sample_stage1 as frozen

def summarize(raw,parse):
    stage=retrievals(raw,parse)
    tracks={}
    for field in ('retrieval','search_only'):
        view=stage if field=='retrieval' else {n:r for n,c in stage.items()
                 if (r:=[item for item in c if item[0]=='search'])}
        stat,refs=Counter(),[]
        record({'id':'','pool':''},view,stat,refs)
        tracks[field]=(stat,refs)
    return tracks

def main(original,output):
    for _ in range(60):
        if original.is_file():
            try:
                scan=read(original)
                break
            except json.JSONDecodeError:
                pass
        time.sleep(5)
    else:
        raise TimeoutError('Main scan not found.')
    bcp_root=frozen.NATURAL/'bcp_recovery/bcp-full-final-v3'
    bcp_archive=bcp_root/'natural_search/BrowseCompPlus/trajectories'
    sage_root=frozen.NATURAL/'sage_pause_recovery'
    sage_archive=sage_root/'CPU_TERMINALS_V2/SAGE/trajectories'
    training_root=frozen.BASE/'projects/ledger-grpo-pilot/chain-local-e2e-v13-20261129/PROVENANCE'
    expected={
        'BCP':set(map(str,read(training_root/'BCP_SPLIT_INDEX.json')['train'])),
        'SAGE':set(read(training_root/'SAGE_GENERATION_REFERENCE.json')),
    }
    parse=frozen.load_native_functions()['obj']
    for group,rows,archive,id_key,hash_key,loc_key in [
        ('BCP',read(bcp_root/'COMPLETE.json'),bcp_archive,'run_id','recovery_trajectory_sha256','recovery_folder'),
        ('SAGE',read(sage_root/'CPU_TERMINALS_ACCEPTED.json')['records'],sage_archive,'id','trajectory_sha256','path'),
    ]:
        result=scan['datasets'][group]
        notes=Counter()
        before={tag:result[tag].copy() for tag in ('retrieval','search_only')}
        replaced=set()
        for row in rows:
            tid=row[id_key]
            p=archive/tid
            assert Path(row[loc_key])==p and qid(tid) in expected[group]
            assert p.resolve(strict=True).is_relative_to(archive)
            old=frozen.SOURCES[group]/tid/'trajectory.json'
            if old.is_file() and old.resolve()==(p/'trajectory.json').resolve():
                notes['already_in_canonical_archive']+=1
                continue
            data=(p/'trajectory.json').read_bytes()
            assert sha256(data).hexdigest()==row[hash_key],tid
            replacement=summarize(json.loads(data),parse)
            if old.is_file():
                original_data=old.read_bytes()
                if group=='BCP':
                    assert sha256(original_data).hexdigest()==row['source_trajectory_sha256'],tid
                if original_data==data:
                    notes['byte_identical_copy']+=1
                    continue
                prior=summarize(json.loads(original_data),parse)
                notes['replaced_incomplete_snapshot']+=1
            else:
                prior={}
                notes['added_proven_training_trace']+=1
            for tag,(current,refs) in replacement.items():
                stat=Counter(result[tag])
                stat.subtract(prior.get(tag,({},[]))[0])
                stat.update(current)
                assert min(stat.values())>=0
                result[tag]=dict(stat)
                example_key='examples' if tag=='retrieval' else 'search_only_examples'
                result[example_key]=[x for x in result[example_key] if x['trajectory_id']!=tid]
                if refs and len(result[example_key])<5:
                    result[example_key].append(refs[0]|dict(trajectory_id=tid,pool=archive.relative_to(frozen.BASE).as_posix()))
            replaced.add(tid)
        result['continuation_snapshot_audit']=dict(before=before,decisions=dict(notes),
            replacement_count=len(replaced),source=archive.relative_to(frozen.BASE).as_posix())
        print(group,dict(notes),result['retrieval'],flush=True)
    scan['basis']+=' Verified continuation snapshots replace incomplete originals for the same logical trajectory ID.'
    save(output,scan)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
