from pathlib import Path
p=Path("replay_frozen_v13.py")
s=p.read_text(encoding="utf-8")
a=s.index("def display_only(")
b=s.index("\ndef answer_same",a)
s=s[:a]+'''def display_only(record,derived):
    # CHAIN displays first-time exclusions recorded by the ledger.
    # The original Q5 proposals remain in STATE.
    steps=[]
    for step,out in zip(record["steps"],derived["steps"],strict=True):
        assert step["step"]==out["step"]
        steps.append({**step,"excluded":out["excluded_now"]})
    return {**record,"steps":steps}

'''+s[b:]
Path("replay_frozen_v13_display.py").write_bytes(s.encode())
