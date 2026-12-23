"""Let a later recovery invocation select CPU Flat after a GPU memory error."""
import difflib
from pathlib import Path
p=Path("code/resume.py")
old=p.read_text()
a='            start_service("retrieve","gpu")\n            health('
b='''            retrieval_device=os.environ.get("GO2_RETRIEVAL_DEVICE","gpu")
            assert retrieval_device in ("cpu","gpu")
            stamp(f"RETRIEVAL_INDEX_DEVICE {retrieval_device}")
            start_service("retrieve",retrieval_device)
            health('''
assert old.count(a)==1
new=old.replace(a,b)
a='            (LOGS/"retrieve.raw").rename(LOGS/"retrieve-gpu-speed.raw")'
b='            (LOGS/"retrieve.raw").rename(LOGS/f"retrieve-{retrieval_device}-speed.raw")'
assert new.count(a)==1
new=new.replace(a,b)
a='''        dest.mkdir(parents=True)
        if mode=="CW-GRPO":'''
b='''        dest.mkdir(parents=True)
        (dest/"RETRIEVAL_DEVICE.txt").write_text(
            ("cpu" if mode!="speed" else os.environ.get("GO2_RETRIEVAL_DEVICE","gpu"))+"\\n")
        if mode=="CW-GRPO":'''
assert new.count(a)==1
new=new.replace(a,b)
compile(new,str(p),"exec")
p.write_text(new)
Path("proof/RETRY_CPU_FLAT.patch").write_text("".join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),'a/code/resume.py','b/code/resume.py')))
