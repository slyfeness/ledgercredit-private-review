"""Deploy the staged mode only after EG releases its allocation step. Recheck pinned source."""
import os,runpy,hashlib,json,fcntl,subprocess
from pathlib import Path
root=Path.cwd()
out=Path(os.environ["OUT"])
p=out.parent
src=out/"gi_stage"
def sha(raw):return hashlib.sha256(raw).hexdigest()
with (Path(os.environ['b'])/"reports/SHARED_GPU_RESIDENT/WORKLOAD_227951.lock").open('a') as lk:
    fcntl.flock(lk,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert "OK" in (out/"gi-conf.log").read_text()
    assert "PASS" in (out/"gi-dry.log").read_text()
    assert not (p/'GI_READY').exists()
    recorded=(src/'GI_ENGINE.patch').read_bytes()
    plan=runpy.run_path(str(src/'code/gi_plan.py'))['patch']
    assert (src/'GI_ENGINE.patch').read_bytes()==recorded
    orig={};after={}
    for path,text in plan.items():
        key=str(path.relative_to(root))
        before=path.read_bytes() if path.is_file() else None
        orig[path]=before
        after[key]={'before':sha(before) if before else None,'after':sha(text.encode())}
        if before:
            saved=out/'original'/key
            saved.parent.mkdir(parents=True,exist_ok=True)
            if saved.exists():assert saved.read_bytes()==before
            else:saved.write_bytes(before)
        if path.suffix=='.py':compile(text,str(path),'exec')
        if path.suffix=='.sh':subprocess.run(['bash','-n'],input=text.encode(),check=True)
    try:
        for path,text in plan.items():
            tmp=path.with_suffix('.tmp-gi-4b')
            with tmp.open('x') as f:f.write(text)
            if orig[path]:tmp.chmod(path.stat().st_mode)
            tmp.replace(path)
            assert path.read_bytes()==text.encode()
        runpy.run_path(str(out/'check18.py'))
    except BaseException:
        for path,b in orig.items():
            if b is not None:path.write_bytes(b)
            elif path.is_file() and path.read_text()==plan[path]:path.unlink()
        raise
    (out/'gi_files.json').write_text(json.dumps(after,indent=2)+'\n')
    (out/'GI_ENGINE.patch').write_bytes(recorded)
    (p/'GI_READY').write_text(sha(recorded)+'\n')
    print('GI_READY',len(plan),sha(recorded))
