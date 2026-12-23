"""Time weight transfer calls without changing them."""
import json
import os
from pathlib import Path
import time

def sync(start, phase):
    import torch.distributed as dist
    rank=dist.get_rank() if dist.is_initialized() else 0
    row={"epoch":time.time(),"seconds":time.perf_counter()-start,"phase":phase,"rank":rank}
    with (Path(os.environ["GO2_CASE"])/f"sync-{rank}.jsonl").open("a") as f:
        f.write(json.dumps(row)+"\n")
