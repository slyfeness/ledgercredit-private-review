import json,shutil,os
from pathlib import Path
checkpoint=Path(os.environ["BASE_RUN"])/"global_step_40"
actor=checkpoint/"actor"
models=list(actor.glob("model_world_size_4_rank_*.pt"))
opt=list(actor.glob("optim_world_size_4_rank_*.pt"))
assert len(models)==len(opt)==4
weight_bytes=sum(p.stat().st_size for p in models)
state_bytes=sum(p.stat().st_size for p in opt+list(actor.glob("extra_state_*"))) +(checkpoint/"data.pt").stat().st_size
peak=10*weight_bytes+2*state_bytes
free=shutil.disk_usage(".").free
assert free>peak
stats=dict(free_bytes=free,weights_per_step_bytes=weight_bytes,state_per_step_bytes=state_bytes,
           peak_bytes_ten_checkpoints_including_rolling_overlap=peak,reference=str(checkpoint))
Path("DISK_WR.json").write_text(json.dumps(stats,indent=2)+"\n")
print(stats)
