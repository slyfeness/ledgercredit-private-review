"""Optional memory-only tiling in the validated, non-packed rollout actor path."""
import difflib
import os
from pathlib import Path
import re

root=Path(os.environ["w"])/"gpu-go2"
delta=[]
for repo in ("CW-GRPO","verl-agent"):
    rel=f"{repo}/verl/workers/actor/dp_actor.py"
    f=root/"work"/rel
    # Both runtime trees are tied to the same THINK10K actor sources.
    orig=(root.parent/"think10k-cpu/work"/rel).read_text()
    assert orig.count('                    log_probs = logprobs_from_logits(logits, micro_batch["responses"])\n')==1
    a='                    log_probs = logprobs_from_logits(logits, micro_batch["responses"])\n'
    b=('                    if __import__("os").environ.get("GO2_LOGIT_CHUNK_ROWS", "0") != "0":\n'
       '                        from logit_tiles import token_scores\n'
       '                        return token_scores(logits, micro_batch["responses"],\n'
       '                            calculate_entropy=calculate_entropy, logprob=logprobs_from_logits,\n'
       '                            entropy=verl_F.entropy_from_logits)\n'
       +a)
    new=orig.replace(a,b)
    compile(new,str(f),"exec")
    tmp=f.with_suffix(".py.go2")
    tmp.write_text(new)
    tmp.replace(f)
    delta.extend(difflib.unified_diff(orig.splitlines(True),new.splitlines(True),"a/"+rel,"b/"+rel))
(root/"staging/GO2_LOGIT_TILES.patch").write_text("".join(delta))
print("GO2_LOGIT_TILES_PATCH_READY")
