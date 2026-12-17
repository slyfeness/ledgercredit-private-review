"""CPU control flow test. Never initializes CUDA, submits a request, or loads weights."""
import os,tempfile,json
from pathlib import Path
import torch
from verl import DataProto
from cw_adv_phases import worker_transfers
with tempfile.TemporaryDirectory(dir=os.environ['OUT']) as d:
 os.environ.update(GO2_MODE='GRPO',GO2_FAST_PROFILE='master-v1/bench/test',GO2_CASE=d)
 f=DataProto.to
 worker_transfers()
 assert f is DataProto.to
 os.environ['GO2_MODE']='CW-GRPO'
 worker_transfers()
 one=DataProto.to
 worker_transfers()
 assert one is DataProto.to and f is not one
 batch=DataProto.from_dict(tensors={'x':torch.arange(9).view(3,3)})
 expected=batch.batch['x'].clone()
 assert batch.to('cpu') is batch and not list(Path(d).glob('*.jsonl'))
 for phase in ('generate_sequences','compute_log_prob','compute_ref_log_prob'):
  ns={}
  exec(compile(f'def {phase}(output):\n return output.to("cpu")','fsdp_workers.py','exec'),ns)
  assert ns[phase](batch) is batch and torch.equal(expected,batch.batch['x'])
 notes=[json.loads(z) for z in next(Path(d).glob('*.jsonl')).read_text().splitlines()]
 assert len(notes)==3 and all(z['cuda_bytes']==0 for z in notes)
 print('worker CPU path verified',len(notes))
