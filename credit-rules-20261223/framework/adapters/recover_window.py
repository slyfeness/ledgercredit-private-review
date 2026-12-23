from pathlib import Path
import difflib
p=Path("code/resume.py")
old=p.read_text()
new=old
def edit(a,b):
    global new
    assert new.count(a)==1
    new=new.replace(a,b)
edit('    deadline=time.monotonic()+budget','''    if os.environ.get("GO2_FAST_PROFILE") or os.environ.get("GO2_RECOVER_WINDOW")=="1" or os.environ.get("GO2_RETRIEVAL_DEVICE")=="cpu":
        deadline=None
    else:
        deadline=time.monotonic()+budget''')
edit('        elif not tool_failure and previous_status["status"]!="environment_retrieval_timeout":','''        elif previous_status["status"]=="window_exhausted" and os.environ.get("GO2_RECOVER_WINDOW")=="1":
            stage=json.loads((last/"LAUNCH.json").read_text())["memory_stage"]
        elif not tool_failure and previous_status["status"]!="environment_retrieval_timeout":''')
edit('        remain=deadline-time.monotonic()\n        if remain<60:', '''        remain=None if deadline is None else deadline-time.monotonic()
        if remain is not None and remain<60:''')
compile(new,str(p),"exec")
p.write_text(new)
Path("proof/RECOVER_WINDOW.patch").write_text("".join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),'a/code/resume.py','b/code/resume.py')))
