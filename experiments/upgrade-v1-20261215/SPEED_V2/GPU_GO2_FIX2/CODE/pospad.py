from pathlib import Path
import os,hashlib,difflib,shutil
root=Path.cwd()
prior=Path(os.environ['f'])
shutil.copytree(prior/'work',root/'work',dirs_exist_ok=True,symlinks=True)
for source in (prior/'code').iterdir():
    target=root/'code'/source.name
    if source.is_file() and not target.exists():
        shutil.copy2(source,target)
for path in ['run_case.sh','services.sh','resume.py']:
    target=root/'code'/path
    target.write_text(target.read_text().replace('gpu-go2-fix','gpu-go2-fix2'))
path=Path('work/CW-GRPO/verl/workers/rollout/sglang_rollout/sglang_rollout.py')
old=path.read_text()
needle='transposed_response_position_ids, batch_first=True, padding_value=0, padding_side="left"'
assert old.count(needle)==1
new=old.replace(needle,needle.replace('"left"','"right"'))
assert not path.is_symlink()
path.write_text(new)
Path('proof/CW-POSPAD.patch').write_text(''.join(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),'a/'+str(path),'b/'+str(path))))
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
Path('proof/POSPAD_SHA.md').write_text(f'## CW-POSPAD\n\n`{path}`\n\n|版本|SHA-256|\n|---|---|\n|补丁前|`{sha(old)}`|\n|补丁后|`{sha(new)}`|\n')
