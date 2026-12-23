"""Continue independent benchmark wheels after exhausting only environmental retries."""
from pathlib import Path
path=Path("code/rmpad_measure.py")
before=path.read_text()
old='''    reason="complete"
    current=None'''
new='''    reason="complete"
    environment_failures=[]
    current=None'''
assert before.count(old)==1
after=before.replace(old,new)
old='''                    if state!="memory_environment" and not (prior[-1].parent/"CANCEL_REASON.json").exists():
                        raise RuntimeError(f"{name}: {state}; no permitted fix established")
                if not passed:
                    raise RuntimeError(f"{name}: exhausted permitted memory recovery attempts")
                runtime.stamp("RMPAD_NOW_GROUP_DONE "+name)'''
new='''                    if state!="memory_environment" and not (prior[-1].parent/"CANCEL_REASON.json").exists():
                        if state=="environment":
                            break
                        raise RuntimeError(f"{name}: {state}; no permitted fix established")
                if not passed:
                    environment_failures.append(name)
                    runtime.stamp("RMPAD_NOW_GROUP_ENVIRONMENT_FAILED "+name)
                    continue
                runtime.stamp("RMPAD_NOW_GROUP_DONE "+name)
            if environment_failures:
                reason="complete_with_environment_failures"'''
assert after.count(old)==1
after=after.replace(old,new)
old='json.dumps({"reason":reason,"job":runtime.state()})'
new='json.dumps({"reason":reason,"environment_failures":environment_failures,"job":runtime.state()})'
assert after.count(old)==1
after=after.replace(old,new)
compile(after,str(path),"exec")
path.write_text(after)
