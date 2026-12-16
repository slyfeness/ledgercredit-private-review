"""Check independent replay against the unmodified upgrade and the tested overlay."""
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

root=Path(os.environ["FIX_ROOT"])
original=Path(os.environ["w"])/"work"
patches=sorted((root/"patches").glob("*.patch"))
paths={p for patch in patches for p in re.findall(r"^--- a/(.+)$",patch.read_text(),re.MULTILINE)}
with tempfile.TemporaryDirectory(dir=root) as temp:
    temp=Path(temp)
    for path in paths:
        target=temp/path
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(original/path,target)
    for patch in patches:
        subprocess.run(["git","apply","--unidiff-zero",str(patch)],cwd=temp,check=True)
    for path in paths:
        assert (temp/path).read_bytes()==(root/"work"/path).read_bytes(),path
print("PATCH_REPLAY_OK",len(patches),len(paths))
