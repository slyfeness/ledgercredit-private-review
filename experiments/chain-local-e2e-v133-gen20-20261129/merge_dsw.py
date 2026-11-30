"""Count each DSW 9B continuation pair once while retaining the separate 4B runs."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json,sys

from build_exclusions import read,save,qid
from scan_empty import retrievals
from merge_scans import summarize
from select_new10 import DSW_PATHS,dsw_catalogue
import sample_stage1 as frozen

def main(previous,output):
    scan=read(previous)
    result=scan['datasets']['DSW']
    old,completed,_=DSW_PATHS
    allowed=dsw_catalogue()
    parse=frozen.load_native_functions()['obj']
    before={tag:result[tag].copy() for tag in ('retrieval','search_only')}
    notes=Counter()
    removals=[]
    for p in sorted(old.iterdir()):
        oldfile=p/'trajectory.json'
        latest=completed/p.name/'trajectory.json'
        if not oldfile.is_file() or not latest.is_file() or qid(p.name) not in allowed:
            continue
        assert oldfile.resolve().is_relative_to(old)
        assert any(latest.resolve().is_relative_to(r) for r in (old,completed))
        if latest.resolve()==oldfile.resolve():
            notes['followed_symlink']+=1
            continue
        raw=oldfile.read_bytes()
        new=latest.read_bytes()
        if sha256(raw).digest()==sha256(new).digest():
            notes['identical_snapshot']+=1
            continue
        old_obj,new_obj=json.loads(raw),json.loads(new)
        old_meta,new_meta=old_obj['metadata'],new_obj['metadata']
        assert old_meta['model']==new_meta['model']
        assert old_meta.get('id',p.name)==new_meta.get('id',p.name)
        assert old_meta.get('seed')==new_meta.get('seed')
        for tag,(stats,_) in summarize(old_obj,parse).items():
            counter=Counter(result[tag])
            counter.subtract(stats)
            assert min(counter.values())>=0
            result[tag]=dict(counter)
            key='examples' if tag=='retrieval' else 'search_only_examples'
            parent=old.relative_to(frozen.BASE).as_posix()
            result[key]=[r for r in result[key] if (r['trajectory_id'],r['pool'])!=(p.name,parent)]
        removals.append(dict(id=p.name,old_status=old_meta.get('terminal_status'),new_status=new_meta.get('terminal_status'),
                             old_rounds=len(old_obj['rounds']),new_rounds=len(new_obj['rounds'])))
    result['continuation_snapshot_audit']=dict(before=before,duplicate_links=dict(notes),
        superseded_records=removals,removed_count=len(removals))
    print('DSW superseded versions:',len(removals),'logical trains:',result['retrieval']['trajectories'],flush=True)
    save(output,scan)

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
