"""Exercise the frozen-slice boundaries and resume through prior run directories."""
from collections import Counter
import math
import os
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

from credit_facts import read, save
from winrate_credit import FROZEN_SEED, history

root=Path(os.environ["W"])
replay=root/"replay"
seed=root/FROZEN_SEED
frozen=read(seed)
prior=read(root/"data"/"seed.json")
assert {r["rid"]:r for r in frozen}=={r["rid"]:r for r in prior}
assert len(frozen)==1712
assert len(Counter(row["uid"] for row in frozen))==214
assert all(len({r["uid"] for r in frozen[i:i+8]})==1 for i in range(0,len(frozen),8))
source=Path(os.environ["S"])/"judge_inputs.json"
uid_to_order={r["uid"]:(r["qid"],int(r["rep"])) for r in read(source)[:3200]}
ds_order=[uid_to_order[r["rid"]] for r in frozen[:816]]
assert ds_order==sorted(ds_order)
assert all([rep for _,rep in ds_order[a:a+8]]==list(range(ds_order[a][1],ds_order[a][1]+8))
           for a in range(0,len(ds_order),8))
assert all(r["uid"].startswith("DS:") for r in frozen[:816])
for step in range(1,8):
    a=816+(step-1)*128
    original=read(replay/f"facts-{step}.json")["rows"]
    # Python's stable sort preserves the original row order within a question.
    assert frozen[a:a+128]==sorted(original,key=lambda r:r["qid"])
expected={1:(1712,0,1),2:(1584,128,1),7:(944,768,1),8:(816,896,1),
          13:(176,1536,1),14:(48,1664,1),15:(0,1664,2),16:(0,1664,3),26:(0,1664,13)}
evidence={}
for step,(frozen_n,current_n,first) in expected.items():
    rows,sources=history(step,seed,replay)
    seed_part=[s for s in sources if s["step"]==0]
    live=[s["step"] for s in sources if s["step"]!=0]
    assert live==list(range(first,step))
    assert sum(s["trajectories"] for s in seed_part)==frozen_n
    assert sum(s["trajectories"] for s in sources if s["step"]!=0)==current_n
    assert len(rows)==frozen_n+current_n and rows[:frozen_n]==frozen[(step-1)*128:][:frozen_n]
    evidence[step]={"frozen":frozen_n,"past":current_n,"past_steps":live}
# Only the latest 13 steps are needed and the newest fit never loads current-step facts.
with TemporaryDirectory(dir=root/"tmp") as tmp:
    d=Path(tmp)
    old,mid,new=(d/name for name in ("old","mid","new"))
    for q in (old,mid,new):
        q.mkdir()
    for previous in range(8,21):
        dest=old if previous<14 else mid if previous<18 else new
        (dest/f"facts-{previous}.json").symlink_to(replay/f"facts-{previous}.json")
    (mid/"RESUMED_FROM").write_text(str(old/"global_step_13"))
    # The on-disk data in old/mid are read through the preceding checkpoint.
    resumed,sources=history(21,seed,new,mid)
    assert [s["step"] for s in sources]==list(range(8,21))
    assert resumed==history(21,seed,replay)[0]
    assert not (new/"facts-21.json").exists()
    (old/"facts-8.json").rename(old/"facts-8-withheld.json")
    try:
        history(21,seed,new,mid)
    except FileNotFoundError as exc:
        assert Path(exc.filename).name=="facts-8.json"
    else:
        raise AssertionError("Missing history should stop startup")
statistics=[read(replay/f"fit-{step}.json")["current_mean_nll"]["U"] for step in range(8,26)]
assert all(math.isfinite(x) for x in statistics)
report={"boundaries":evidence,"resume_chain_verified":True,"missing_facts_rejected":True,
        "u_mean_log_loss_steps_8_25":mean(statistics)}
save(root/"WR_BUFFER_CPU.json",report)
print("Rolling buffer boundaries and resume verified",report)
