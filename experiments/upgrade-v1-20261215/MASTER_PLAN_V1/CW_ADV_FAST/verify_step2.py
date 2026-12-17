"""Offline verification of a newly captured second-step estimator input."""
import sys
from pathlib import Path
import json,time,statistics
import torch,numpy as np
from bench_cw import ref,fast,match
kw=torch.load(Path(sys.argv[1]),map_location="cpu",weights_only=True)
kw["index"]=np.array(kw["index"],dtype=object)
t=time.perf_counter()
answers=ref(**kw)
baseline=time.perf_counter()-t
times=[]
for _ in range(3):
 t=time.perf_counter()
 candidate=fast(**kw)
 times.append(time.perf_counter()-t)
 assert all(match(answers,candidate))
print(json.dumps(dict(reference_s=baseline,fast_s=times,fast_median_s=statistics.median(times),torch_equal=[torch.equal(a,b) for a,b in zip(answers,candidate)],byte_equal=match(answers,candidate))))
