"""Per-step service rendezvous. No access to tokens, rewards or model weights."""
import os,time,json
from pathlib import Path
def sync(stage,step,timings=None):
    path=Path(os.environ['GO2_CASE'])
    assert os.environ["GO2_MODE"] in ("CW-GRPO","EG-GRPO") and any(x.startswith("cycle-") for x in path.parts)
    head=f"turn-{int(step)}-"
    arrival='request' if stage=='start' else 'scored'
    ack='ready' if stage=='start' else 'released'
    t=time.monotonic()
    with (path/(head+arrival)).open('x') as f:f.write(str(time.time()))
    while not (path/(head+ack)).exists():
        if (path/'SERVICE_ERROR').exists():raise RuntimeError('temporary Judge unavailable')
        time.sleep(.4)
    with (path/'judge-switch.jsonl').open('a') as f:
        f.write(json.dumps(dict(step=int(step),stage=stage,seconds=time.monotonic()-t))+'\n')
