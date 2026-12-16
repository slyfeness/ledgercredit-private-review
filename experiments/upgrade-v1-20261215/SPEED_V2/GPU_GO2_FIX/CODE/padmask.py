"""Apply QWEN35-PADMASK exactly once per distinct installed implementation."""
import ast, hashlib, json, difflib, os, shutil
from pathlib import Path
sha=lambda x:hashlib.sha256(x).hexdigest()
old=b'if attention_mask is not None and attention_mask.shape[1] > 1 and attention_mask.shape[0] > 1:'
new=b'if attention_mask is not None and attention_mask.shape[1] > 1:'
plan={}
for engine in ['cw','gi']:
    check=json.loads(Path(f'proof/{engine}-before/check.json').read_text())
    active=Path(check['source'])
    assert active.name=='modeling_qwen3_5.py' and active.parent.name=='qwen3_5' and sha(active.read_bytes())==check['sha256']
    for path in sorted(active.parent.glob('*.py')):
        src=path.read_bytes()
        defs=[f for f in ast.walk(ast.parse(src)) if isinstance(f,ast.FunctionDef) and f.name=='apply_mask_to_padding_states']
        if not defs:
            if b'apply_mask_to_padding_states' in src: print('Import/call only',path)
            continue
        assert len(defs)==1 and src.count(old)==1 and old in ast.get_source_segment(src.decode(),defs[0]).encode()
        target=src.replace(old,new)
        compile(target,str(path),'exec')
        plan.setdefault(path,(src,target,[]))[2].append(engine)
assert plan
rows=[]; patch=[]
for i,(path,(src,target,engines)) in enumerate(plan.items()):
    tag=f'{i}-{path.name}'
    shutil.copy2(path,Path('patch')/(tag+'.before'))
    tmp=path.with_suffix('.py.padmask-next')
    with tmp.open('xb') as stream: stream.write(target)
    shutil.copymode(path,tmp)
    assert path.read_bytes()==src
    os.replace(tmp,path)
    assert path.read_bytes()==target
    patch.extend(difflib.unified_diff(src.decode().splitlines(True),target.decode().splitlines(True),'a/'+str(path).lstrip('/'),'b/'+str(path).lstrip('/')))
    rows.append(dict(engines=engines,path=str(path),before=sha(src),after=sha(target)))
Path('patch/QWEN35-PADMASK.patch').write_text(''.join(patch))
Path('patch/files.json').write_text(json.dumps(rows,indent=2)+'\n')
print(rows)
