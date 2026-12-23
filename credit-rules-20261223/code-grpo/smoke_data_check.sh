source env.sh
export CUDA_VISIBLE_DEVICES=''
source "$w/deliver/ENV/activate.sh" cw
export PYTHONPATH="$W:$G/code:$G/work/CW-GRPO:$PYTHONPATH"
"$X" -u - <<'PY'
import os
from pathlib import Path
from types import SimpleNamespace
import json
import torch
from transformers import AutoTokenizer
from position_audit import verify
from checkpoint_smoke import make_batch
tokenizer=AutoTokenizer.from_pretrained(next((Path(os.environ['b'])/'models').glob('Qwen3.5-4B--*')),local_files_only=True)
batch,q,labels=make_batch(tokenizer)
summary=verify(batch.batch)
assert batch.batch["advantages"][batch.batch["response_mask"].bool()].abs().max()>0
assert summary["rows"]==4 and not summary["misaligned_tokens"]
print("Prepared 4 real trajectories",q,labels,batch.meta_info["global_token_num"],summary)
PY
