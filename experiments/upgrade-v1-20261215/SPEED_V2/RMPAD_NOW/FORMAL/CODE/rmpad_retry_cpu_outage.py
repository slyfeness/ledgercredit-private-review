"""Resume a failed RMPAD attempt after an independently documented search outage."""
from pathlib import Path

path = Path("code/resume.py")
before = path.read_text()
old = '''        elif not tool_failure and previous_status["status"]!="environment_retrieval_timeout":
            return'''
new = '''        elif os.environ.get("GO2_RMPAD_NOW")=="1" and (last/"CANCEL_REASON.json").is_file():
            reason=json.loads((last/"CANCEL_REASON.json").read_text())
            assert reason["read_timeout_log_lines"]>0
            stage=3 if engine=="cw" else 0
        elif not tool_failure and previous_status["status"]!="environment_retrieval_timeout":
            return'''
assert before.count(old)==1
after=before.replace(old,new)
compile(after,str(path),"exec")
path.write_text(after)

path=Path("code/rmpad_measure.py")
before=path.read_text()
old='''                for attempt in range(4):
                    device="gpu" if attempt==0 else "cpu"'''
new='''                cases=root/"cases/fast/rmpad-now"/name
                attempted=sorted(cases.glob("attempt-*/STATUS.json"))
                if attempted and json.loads(attempted[-1].read_text())["status"]=="completed":
                    continue
                for attempt in range(len(attempted),4):
                    # Attempt 2 uses the approved CPU Flat fallback. If a later
                    # retry is needed, recover the fast exact GPU search and
                    # use the smaller authorized train-time log-softmax tiles.
                    device="cpu" if attempt==1 else "gpu"'''
assert before.count(old)==1
after=before.replace(old,new)
old='''                    state=json.loads(prior[-1].read_text())["status"]
                    if state!="memory_environment":
                        raise RuntimeError(f"{name}: {state}; no permitted fix established")'''
new='''                    state=json.loads(prior[-1].read_text())["status"]
                    if state!="memory_environment" and not (prior[-1].parent/"CANCEL_REASON.json").exists():
                        raise RuntimeError(f"{name}: {state}; no permitted fix established")'''
assert after.count(old)==1
after=after.replace(old,new)
compile(after,str(path),"exec")
path.write_text(after)
