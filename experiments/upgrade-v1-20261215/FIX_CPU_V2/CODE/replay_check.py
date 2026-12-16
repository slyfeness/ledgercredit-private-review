"""Verify both published patch paths and unchanged V1 files."""
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

root=Path(os.environ["FIX_ROOT"])
w=Path(os.environ["w"])
for patch_name,source in (("V1_TO_V2.patch",w/"fix-cpu-v1/work"),("UPGRADE_TO_V2.patch",w/"work")):
    patch=root/"patches"/patch_name
    paths=re.findall(r"^\+\+\+ b/(.+)$",patch.read_text(),re.M)
    assert paths and len(paths)==len(set(paths))
    with tempfile.TemporaryDirectory(dir=root) as temp:
        temp=Path(temp)
        for rel in paths:
            target=temp/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            if (source/rel).exists():
                shutil.copyfile(source/rel,target)
        subprocess.run(["git","apply","--check",str(patch)],cwd=temp,check=True)
        subprocess.run(["git","apply",str(patch)],cwd=temp,check=True)
        for rel in paths:
            assert (temp/rel).read_bytes()==(root/"work"/rel).read_bytes(),rel
    print("REPLAY_OK",patch_name,len(paths))
v1=w/"fix-cpu-v1"
accepted=[f for f in sorted((v1/"patches").glob("*.patch")) if not f.name.startswith("03-")]
assert len(accepted)==6 and all((root/"patches"/f.name).read_bytes()==f.read_bytes() for f in accepted)
print("ACCEPTED_V1_PATCHES_BYTE_IDENTICAL",len(accepted))
